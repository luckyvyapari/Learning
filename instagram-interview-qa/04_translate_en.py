"""Step 4: full English transcript (Hinglish/Hindi -> English) via the local Ollama model.
Keeps speaker labels + timestamps. Output: data/transcripts_en/<code>.md"""
import json, sys, requests
from config import *
from common import ts, load_turns

PROMPT = """Translate this interview transcript chunk into clear natural English. The source is Hindi/Hinglish speech-to-text with errors; fix obvious mishearings.
Keep every line's [timestamp] and SPEAKER label exactly. Do not summarise, skip or add anything. Output only the translated lines.

{text}"""

def llm(prompt):
    try:
        r = requests.post(f"{OLLAMA_URL}/api/chat", timeout=1800, json={
            "model": TRANSLATE_MODEL, "stream": False, "options": {"temperature": 0.1, "num_ctx": 8192},
            "messages": [{"role": "user", "content": prompt}]})
        r.raise_for_status()
    except requests.ConnectionError:
        sys.exit("Ollama not running. Start it: `ollama serve`")
    return r.json()["message"]["content"].strip()

def lines_for(code, t):
    turns = load_turns(code)
    if turns:
        return [f"[{ts(x['start'])}] {x['speaker']}: {x['text']}" for x in turns]
    return [f"[{ts(s['start'])}] {s['text']}" for s in t["segments"]]

def main():
    for tj in jfiles(TRANSCRIPTS):
        if tj.name.endswith(".speakers.json"):
            continue
        code = tj.stem
        if ONLY and code != ONLY:
            continue
        out = TRANSCRIPTS_EN / f"{code}.md"
        t = json.loads(tj.read_text())
        if out.exists() or t.get("skipped") or not t.get("segments"):
            continue
        lines, parts, buf = lines_for(code, t), [], []
        for ln in lines:                      # ~4000-char batches
            buf.append(ln)
            if sum(map(len, buf)) > 4000:
                parts.append(llm(PROMPT.format(text="\n".join(buf)))); buf = []
        if buf:
            parts.append(llm(PROMPT.format(text="\n".join(buf))))
        out.write_text("\n\n".join(parts))
        print(f"[ok] {code} english transcript", flush=True)

if __name__ == "__main__":
    main()
