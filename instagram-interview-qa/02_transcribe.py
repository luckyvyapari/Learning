"""Step 2: speech -> text with faster-whisper (local, resumable).
Skips videos shorter than MIN_INTERVIEW_SECONDS (not interviews)."""
import json, subprocess
import numpy as np
from faster_whisper import WhisperModel
from config import *

def duration(path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return float(r.stdout.strip() or 0)

def load_audio(path) -> np.ndarray:
    """ffmpeg -> 16kHz mono float32 (avoids PyAV version issues)."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1",
                          "-ar", "16000", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)

def main():
    posts = json.loads(POSTS_JSON.read_text()) if POSTS_JSON.exists() else {}
    model = None
    for vid in jfiles(VIDEOS, "*.mp4"):
        if ONLY and vid.stem != ONLY:
            continue
        out = TRANSCRIPTS / f"{vid.stem}.json"
        if out.exists():
            continue
        dur = duration(vid)
        posts.setdefault(vid.stem, {})["duration"] = dur
        if dur < MIN_INTERVIEW_SECONDS:
            out.write_text(json.dumps({"shortcode": vid.stem, "duration": dur, "skipped": "too_short", "text": ""}))
            print(f"[skip] {vid.stem} {dur:.0f}s < {MIN_INTERVIEW_SECONDS}s", flush=True)
            continue
        if model is None:
            try:
                model = WhisperModel(WHISPER_MODEL, device=WHISPER_DEVICE, compute_type=WHISPER_COMPUTE)
            except Exception as e:
                print(f"[warn] {WHISPER_DEVICE} unavailable ({e}); using cpu", flush=True)
                model = WhisperModel(WHISPER_MODEL, device="cpu", compute_type="int8")
        segs, info = model.transcribe(load_audio(vid), language=WHISPER_LANG, vad_filter=True, beam_size=WHISPER_BEAM,
                                      initial_prompt="Namaste, aaj hum interview ke questions aur answers discuss karenge. Java, Python, React, database.")
        segments = [{"start": round(s.start, 1), "end": round(s.end, 1), "text": s.text.strip()} for s in segs]
        text = " ".join(s["text"] for s in segments)
        out.write_text(json.dumps({"shortcode": vid.stem, "duration": dur, "language": info.language,
                                   "text": text, "segments": segments}, ensure_ascii=False, indent=1))
        (TRANSCRIPTS / f"{vid.stem}.txt").write_text(text)
        print(f"[ok] {vid.stem} {dur:.0f}s lang={info.language} chars={len(text)}", flush=True)
    POSTS_JSON.write_text(json.dumps(posts, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    main()
