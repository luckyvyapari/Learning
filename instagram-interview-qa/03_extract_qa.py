"""Step 3 (all local via Ollama):
  a) classify each transcript: real interview or not (duration + LLM check)
  b) extract Q&A from interviews, chunk by chunk
  c) merge everything into INTERVIEW_QA.md + data/all_qa.json
"""
import json, sys, requests
from config import *
from common import labeled_text

def ollama(model, prompt, json_mode=True):
    try:
        r = requests.post(f"{OLLAMA_URL}/api/chat", timeout=900, json={
            "model": model, "stream": False, "options": {"temperature": 0.1, "num_ctx": 8192},
            **({"format": "json"} if json_mode else {}),
            "messages": [{"role": "user", "content": prompt}]})
        r.raise_for_status()
    except requests.ConnectionError:
        sys.exit("Ollama not running. Start it: `ollama serve` (or open the Ollama app)")
    return r.json()["message"]["content"]

def parse(raw):
    return json.loads(raw[raw.index("{"): raw.rindex("}") + 1])

CLASSIFY = """Speech-to-text transcript (Hindi/Hinglish/English, may have errors) of a {dur:.0f}s video from a job-interview channel.
Classify it. REAL INTERVIEW = TWO different people: an interviewer who asks several separate technical/HR questions, and a candidate who answers them.
NOT an interview = one person talking alone: offer-letter celebration, story of their own interview journey, motivation, advice, promo, vlog.
Caption: {caption}
Transcript start:
{text}

Reply JSON only: {{"speakers": <1 or 2>, "questions_asked_to_candidate": <number>, "is_interview": true|false, "confidence": 0-1, "reason": "<10 words>"}}"""

EXTRACT = """Transcript chunk of a job interview (Hindi/Hinglish/English, speech-to-text, may contain errors). Lines may be labelled SPEAKER_n: work out who is the interviewer(s) and who is the candidate from context; there can be several interviewers.
Extract every interviewer question with the candidate's answer. Write each in clear, correct English; fix obvious transcription errors; never invent facts; keep technical terms exact.
If the candidate's answer is wrong/weak, still record it and add "ideal_answer" (short, correct).
If a question is cut off at the chunk edge, skip it.

Transcript:
{text}

Reply JSON only: {{"topic": "<role / tech area>", "qa": [{{"question": "...", "answer": "...", "ideal_answer": "(optional)"}}]}}"""

def sample(text, n=1500):
    """Start + middle + end slices: videos often open with a solo intro before the interviewer joins."""
    if len(text) <= 3 * n:
        return text
    m = len(text) // 2
    return text[:n] + "\n[...]\n" + text[m:m + n] + "\n[...]\n" + text[-n:]

def chunks(text, n=CHUNK_CHARS, overlap=400):
    i = 0
    while i < len(text):
        yield text[i:i + n]
        i += n - overlap

def main():
    posts = json.loads(POSTS_JSON.read_text()) if POSTS_JSON.exists() else {}
    cls = json.loads(CLASSIFY_JSON.read_text()) if CLASSIFY_JSON.exists() else {}
    for tj in jfiles(TRANSCRIPTS):
        if tj.name.endswith(".speakers.json"):
            continue
        code = tj.stem
        if ONLY and code != ONLY:
            continue
        out = QA / tj.name
        if out.exists():
            continue
        t = json.loads(tj.read_text())
        meta = posts.get(code, {})
        if t.get("skipped") or len(t["text"]) < 200:
            cls[code] = {"is_interview": False, "reason": t.get("skipped") or "no speech"}
            continue
        if code not in cls:
            try:
                cls[code] = parse(ollama(CLASSIFY_MODEL, CLASSIFY.format(
                    dur=t["duration"], caption=meta.get("caption", "")[:400], text=sample(labeled_text(code, t["text"])))))
            except Exception as e:
                print(f"[fail-classify] {code}: {e}"); continue
        CLASSIFY_JSON.write_text(json.dumps(cls, indent=1, ensure_ascii=False))
        c = cls[code]
        # small model's question count is unreliable (said 0 for real interviews) -> trust is_interview + duration gate only
        c["is_interview"] = bool(c.get("is_interview")) and t["duration"] >= MIN_INTERVIEW_SECONDS
        print(f"[classify] {code} interview={c['is_interview']} speakers={c.get('speakers')} "
              f"questions={c.get('questions_asked_to_candidate')} {c.get('reason','')}", flush=True)
        if not c["is_interview"]:
            continue
        qa, topic = [], ""
        for ch in chunks(labeled_text(code, t["text"])):
            try:
                d = parse(ollama(EXTRACT_MODEL, EXTRACT.format(text=ch)))
                topic = topic or d.get("topic", "")
                qa += [q for q in d.get("qa", []) if q.get("question") and q.get("answer")]
            except Exception as e:
                print(f"[fail-extract] {code}: {e}")
        out.write_text(json.dumps({"shortcode": code, "topic": topic, "url": meta.get("url", ""),
                                   "date": meta.get("date", ""), "qa": qa}, ensure_ascii=False, indent=1))
        print(f"[ok] {code} {len(qa)} Q&A", flush=True)
    CLASSIFY_JSON.write_text(json.dumps(cls, indent=1, ensure_ascii=False))

    allqa, md = [], ["# Interview Questions & Answers\n"]
    docs = [json.loads(f.read_text()) for f in jfiles(QA)]
    for d in sorted(docs, key=lambda d: d.get("date", ""), reverse=True):
        if not d["qa"]:
            continue
        allqa.append(d)
        md.append(f"\n## {d.get('topic') or d['shortcode']}\n{d['url']}\n")
        for i, q in enumerate(d["qa"], 1):
            md.append(f"**Q{i}. {q['question']}**\n\n{q['answer']}\n")
            if q.get("ideal_answer"):
                md.append(f"> Ideal: {q['ideal_answer']}\n")
    (DATA / "all_qa.json").write_text(json.dumps(allqa, ensure_ascii=False, indent=1))
    (ROOT / "INTERVIEW_QA.md").write_text("\n".join(md))
    print(f"combined {len(allqa)} interviews -> INTERVIEW_QA.md")

if __name__ == "__main__":
    main()
