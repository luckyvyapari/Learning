# Instagram Interview Q&A Pipeline

> Folder in git: code only. `data/`, `models/`, `logs/`, transcripts and drafts stay local (see `.gitignore`).
> Study notes are **hand-written** (long, quick and Hinglish) and live in `../live-interview-question-answer/`. `sync.py` downloads, transcribes and extracts Q&A, then `07_pending.py` lists interviews still waiting for a hand-written guide. It no longer auto-generates or auto-publishes notes (`05_guides.py` and `06_publish.py` are kept for reference).

Downloads every video from an Instagram profile, transcribes the speech, detects which videos are real
interviews, and turns them into clean **Interview Question + Answer** notes. 100% local: no paid API.

Target profile: set `username` in `local_settings.json` (copy `local_settings.example.json`; the file is not in git) or the `IG_USERNAME` environment variable.

```
Instagram profile ──01──> data/videos/*.mp4
                  ──02──> data/transcripts/*.json|txt   (faster-whisper, local)
                  ──03──> data/classification.json      (interview or not, Ollama)
                        > data/qa/*.json                (Q&A per interview, Ollama)
                        > INTERVIEW_QA.md + data/all_qa.json   <- final output
```

## Quick start (human)

Needs: macOS/Linux, Python 3.10+, `ffmpeg` (`brew install ffmpeg`), [Ollama](https://ollama.com) running.

```bash
cd /Volumes/SSD/WORK/LEARNING/instagram-interview-qa
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
ollama pull gemma3:4b && ollama pull gemma4:latest   # or any models set in config.py
./run_all.sh --limit 5        # test on 5 videos first
./run_all.sh                  # everything (resumable, safe to re-run / Ctrl-C)
```

Read results in `INTERVIEW_QA.md`.

Run steps individually: `.venv/bin/python 01_download.py` / `02_transcribe.py` / `03_extract_qa.py`.

## How interview detection works

1. **Duration gate** (step 2): videos shorter than `MIN_INTERVIEW_SECONDS` (default 180) are skipped before
   transcription. Interviews are long; offer-letter/motivation reels are short.
2. **LLM check** (step 3): Ollama (`CLASSIFY_MODEL`) reads the transcript start and answers: how many
   speakers, how many questions asked to a candidate. Counted as interview only if
   `speakers >= 2` and `questions >= 3`. Result saved in `data/classification.json` (edit by hand to override,
   then delete `data/qa/<code>.json` and re-run step 3).
3. **Q&A extraction**: transcript split in `CHUNK_CHARS` chunks, `EXTRACT_MODEL` returns
   question/answer (+ `ideal_answer` when candidate was weak) in clean English.

## Config (`config.py`)

| Setting | Meaning |
|---|---|
| `USERNAME` | Instagram profile |
| `MIN_INTERVIEW_SECONDS` | length gate, lower it if real interviews are shorter |
| `WHISPER_MODEL` | `small` fast / `medium`, `large-v3` better Hindi-Hinglish |
| `WHISPER_LANG` | `None` auto, or `"en"`/`"hi"` |
| `CLASSIFY_MODEL`, `EXTRACT_MODEL` | any model from `ollama list` |

## Notes / gotchas

- Anonymous Instagram listing works but can rate-limit. Script sleeps 2-5s per video. If blocked: run
  `.venv/bin/instaloader -l YOUR_IG_USER` once, then `01_download.py --login YOUR_IG_USER`. Use a throwaway account.
- faster-whisper is fed audio via ffmpeg (PyAV on Python 3.14 breaks `decode_audio`).
- Everything is resumable: each step skips files whose output already exists. Delete an output file to redo it.
- Hindi speech with `small` model gives garbled Devanagari; use `medium`/`large-v3`.
- Ollama must be running (`ollama serve`); step 3 exits with a message if not.
- `data/videos/` and `.venv/` are git-ignored.

## For AI agents

- Entry point: `run_all.sh`. State lives only in `data/` (files = checkpoints), no DB.
- To add a stage: read `data/transcripts/<code>.json` (`text`, `segments[{start,end,text}]`, `duration`,
  `language`; or `skipped: "too_short"`), write to a new folder under `data/`.
- Metadata per video (`url`, `date`, `caption`, `duration`) in `data/posts.json`, keyed by shortcode.
- LLM calls go through `ollama()` in `03_extract_qa.py` (Ollama `/api/chat`, `format: json`).
- Final schema (`data/all_qa.json`): `[{shortcode, topic, url, date, qa: [{question, answer, ideal_answer?}]}]`.
- Do not hardcode secrets; none needed.

---

## Automatic sync (new reels picked up by themselves)

Nothing to run by hand. A scheduler checks the Instagram profile **every 3 hours**, downloads any reel we do not have, and runs the whole pipeline on it:

```
download -> transcribe -> speakers -> Q&A -> study guides   (INTERVIEW_QA.md is rebuilt at the end)
(English translation, `04_translate_en.py`, is optional and NOT in the automatic sync: it is slow and nothing else needs it. Run it by hand if you want English transcripts.)
```

Short reels (under 3 minutes) are skipped. Each step only does missing work, so re-running is always safe.

| Thing | What it is |
|---|---|
| `sync.py` | The one command. `python sync.py` = check profile + process everything new. A lock file stops two runs overlapping. Starts Ollama if it is off. |
| `server.py` | Local endpoint on `http://127.0.0.1:5055`. `GET /sync` starts a sync now. `GET /status` shows the last run and every video's stage. |
| `launchd/*.plist` | Mac launch agents (copies of what is installed in `~/Library/LaunchAgents/`). `reelsync` = every 3 hours. `reelserver` = keeps the endpoint running. |
| `data/sync_state.json` | Result of the last run: running or not, current step, new reels found, error. |
| `logs/sync.log` | Full output of every sync run. |

### Everyday use

```bash
curl 127.0.0.1:5055/sync      # sync now
curl 127.0.0.1:5055/status    # what is done / missing
python status.py              # same table in the terminal
tail -f logs/sync.log         # watch a run
```

### Turn it off / on

```bash
launchctl bootout gui/$(id -u)/com.luckyvyapari.reelsync      # stop the 3-hour schedule
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.luckyvyapari.reelsync.plist   # start it again
```

Change the interval: edit `StartInterval` (seconds) in the plist, then bootout and bootstrap again.

### If something looks wrong

- Needs the **SSD mounted** at `/Volumes/SSD`; if it is not, the run just fails quietly and tries again 3 hours later.
- `error` in `data/sync_state.json` or `/status` says which step failed. Details are in `logs/sync.log`.
- Instagram blocking anonymous access shows up as a failed `download` step.
- New interviews then appear in `INTERVIEW_QA.md` and `data/qa/<shortcode>.json`. Study guides in `study-guides/` are written by hand and are **not** updated automatically.

### Auto study guides

The last sync step (`05_guides.py`) writes a **long** and a **quick** guide for every new interview into `study-guides/<date>-<role>-<industry>-<shortcode>/{long,quick}/`. Folder name is unique (date + role + generic industry + shortcode, so the newest sorts last). Real person and company names are not used. Guides are drafted by the local model, so **read them before trusting them**; the 8 hand-written ones in `study-guides/` are better quality. Already-covered reels are listed in `data/guides_done.json`. Guides are generated locally only, never pushed to GitHub automatically.

### How long does one new interview take?

Measured on this Mac (Apple Silicon, all local, no cloud) for a **~75 minute** interview. Times scale with video length.

| Step | Time | Notes |
|---|---|---|
| Check profile + download | about 1 minute | 600 MB video, depends on internet |
| Transcribe (faster-whisper `medium`, CPU) | about 30 minutes | the slow part, roughly 0.4x of the video length |
| Speaker split (sherpa-onnx) | about 3 minutes | |
| Interview check + Q&A extraction (Ollama) | about 9 minutes | grows with transcript length |
| Study guide (long + quick) | about 5 to 10 minutes | local model, estimate |
| **Total** | **about 45 to 60 minutes** | for one full interview |

- Short reels (under 3 minutes) are skipped in about a minute, so most 3-hourly runs are fast.
- The Mac must be awake and the SSD mounted. If a run is cut off, the next one continues from the step that is missing.
- Two interviews posted in one day = about 2 hours of work, still finished before the next day.

### Auto publish to GitHub

The last sync step (`06_publish.py`) copies each **new** auto-generated guide into `live-interview-question-answer/`, adds a row to its README (marked "Auto-generated draft"), commits as Lucky Vyapari and pushes to GitHub. Safety rules:

- **Blocklist:** `data/blocklist.txt` lists real names and companies (one word per line). A guide containing any of them is **held back**, not pushed, and the sync shows an error. Edit the guide (or the list) and the next run publishes it. Add new names to the list whenever you notice one.
- Only new folders are published. The hand-written guides are never touched or overwritten.
- Only `live-interview-question-answer/` is committed. Other files in the repo are never staged.
- Normal push only, never force. If the local repo is out of sync with GitHub, the step stops with an error and nothing is lost.
- Preview without changing anything: `.venv/bin/python 06_publish.py --dry-run`.
- Auto guides come from the local model, so they are drafts. Read them, fix them, and replace the draft banner when you are happy.
