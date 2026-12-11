"""Show every known video and which pipeline stage is missing. `python status.py`"""
import json
from config import *

posts = json.loads(POSTS_JSON.read_text()) if POSTS_JSON.exists() else {}
cls = json.loads(CLASSIFY_JSON.read_text()) if CLASSIFY_JSON.exists() else {}
codes = sorted(set(posts) | {p.stem for p in jfiles(VIDEOS, "*.mp4")}, key=lambda c: posts.get(c, {}).get("date", ""), reverse=True)
print(f"{'video':<14}{'date':<11}{'dl':<4}{'text':<7}{'spk':<5}{'class':<7}{'qa':<5} caption")
todo = 0
for c in codes:
    dl = (VIDEOS / f"{c}.mp4").exists()
    tj = TRANSCRIPTS / f"{c}.json"
    t = json.loads(tj.read_text()) if tj.exists() else None
    short = bool(t and t.get("skipped"))
    txt = "skip" if short else ("yes" if t else "NO")
    spk = "-" if short else ("yes" if (TRANSCRIPTS / f"{c}.speakers.json").exists() else "NO")
    cl = "-" if short else ("int" if cls.get(c, {}).get("is_interview") else ("not" if c in cls else "NO"))
    qa = "-" if cl in ("-", "not") else ("yes" if (QA / f"{c}.json").exists() else "NO")
    todo += (not dl) or txt == "NO" or spk == "NO" or cl == "NO" or qa == "NO"
    print(f"{c:<14}{posts.get(c, {}).get('date', '')[:10]:<11}{'yes' if dl else 'NO':<4}{txt:<7}{spk:<5}{cl:<7}{qa:<5} {posts.get(c, {}).get('caption', '')[:45].replace(chr(10), ' ')}")
print(f"\n{todo} video(s) have missing steps -> run ./run_all.sh (it fills only the gaps)")
