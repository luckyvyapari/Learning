"""Step 5: turn every extracted interview into a study guide (long + quick), automatically.

Output (one unique folder per interview, same layout as the hand-written guides):
  study-guides/<yyyy-mm-dd>-<role>-<industry>-<shortcode>/long/<folder>-long.md
  study-guides/<yyyy-mm-dd>-<role>-<industry>-<shortcode>/quick/<folder>-quick.md
Skips interviews that already have a folder. Real person/company names are never put in the guide or the folder name.
"""
import json, re, sys, requests
from config import *

GUIDES = ROOT / "study-guides"
MAX_CHARS = 14000

PROMPT = """You turn interview notes into a study guide for a learner. Notes below are question/answer pairs from a real interview.
Rules: NEVER include any real person name or company/product/brand name (say "the company", "a client"). Plain, easy words first, then the technical answer.
Return JSON only with this shape:
{{"role": "2-4 words, e.g. full stack engineer",
 "industry": "1-3 generic words, e.g. management consulting, fintech, retail",
 "main_question": "the single main question that opened the technical part, in easy words",
 "items": [{{"question": "...", "easy_explanation": "what this question really asks, 1-2 simple sentences",
            "technical_answer": "a correct, complete, technical answer, 3-8 sentences. Fix mistakes from the notes instead of copying them.",
            "quick": "one short revision line"}}]}}
Keep at most 25 of the most useful distinct questions, merge duplicates, drop small talk.

NOTES:
{notes}"""

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "interview"

def ollama(prompt):
    r = requests.post(f"{OLLAMA_URL}/api/chat", timeout=1800, json={
        "model": EXTRACT_MODEL, "stream": False, "format": "json",
        "options": {"temperature": 0.2, "num_ctx": 16384},
        "messages": [{"role": "user", "content": prompt}]})
    r.raise_for_status()
    return json.loads(r.json()["message"]["content"])

def render(g, d, folder):
    title = g["role"].title()
    head = f"# {title}: {g['industry'].title()} interview ({d['date'][:10]})\n\n"
    long = head + f"> Auto-generated study guide. Quick version: [{folder}-quick](../quick/{folder}-quick.md)\n\n"
    long += f"## Main Question\n\n{g['main_question']}\n\n## Cross Questions\n\n"
    for i, it in enumerate(g["items"], 1):
        long += f"### {i}. {it['question']}\n\n**In easy words:** {it['easy_explanation']}\n\n**Technical answer:** {it['technical_answer']}\n\n"
    quick = head + f"> Quick revision. Full version: [{folder}-long](../long/{folder}-long.md)\n\n"
    quick += f"**Main question:** {g['main_question']}\n\n"
    quick += "\n".join(f"{i}. **{it['question']}**: {it['quick']}" for i, it in enumerate(g["items"], 1)) + "\n"
    return long, quick

def main():
    GUIDES.mkdir(exist_ok=True)
    DONE = DATA / "guides_done.json"   # shortcodes already covered (the 8 hand-written guides are pre-seeded)
    done = set(json.loads(DONE.read_text())) if DONE.exists() else set()
    made = []
    for f in sorted(p for p in QA.glob("*.json") if not p.name.startswith("._")):
        d = json.loads(f.read_text())
        code = d["shortcode"]
        if code in done or not d.get("qa"):
            continue
        notes = ""
        for q in d["qa"]:
            a = q.get("ideal_answer") or q.get("answer") or ""
            piece = f"Q: {q['question']}\nA: {a}\n\n"
            if len(notes) + len(piece) > MAX_CHARS:
                break
            notes += piece
        try:
            g = ollama(PROMPT.format(notes=notes))
            assert g.get("items") and g.get("role")
        except Exception as e:
            print(f"[guide] {code} failed: {e}"); continue
        folder = f"{d['date'][:10]}-{slug(g['role'])}-{slug(g['industry'])}-{code}"
        base = GUIDES / folder
        (base / "long").mkdir(parents=True, exist_ok=True); (base / "quick").mkdir(parents=True, exist_ok=True)
        long, quick = render(g, d, folder)
        (base / "long" / f"{folder}-long.md").write_text(long)
        (base / "quick" / f"{folder}-quick.md").write_text(quick)
        print(f"[guide] {code} -> study-guides/{folder}"); made.append(folder)
        done.add(code); DONE.write_text(json.dumps(sorted(done), indent=1))
    print(f"{len(made)} new guide(s)")

if __name__ == "__main__":
    main()
