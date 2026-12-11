"""Step 6: publish new auto-generated guides to GitHub (the Learning repo), safely.

  python 06_publish.py            # copy new guide folders into ../live-interview-question-answer, commit, push
  python 06_publish.py --dry-run  # show what would happen, change nothing

Rules (so nothing bad goes public):
 - only NEW folders from study-guides/ (hand-written ones already there are never touched)
 - a folder is held back, not pushed, if any file contains a word from data/blocklist.txt (real names / companies)
 - only paths under live-interview-question-answer/ are staged. Other files in the repo are never committed
 - plain fast-forward push, never force. Any git problem stops the step with an error and nothing is lost
"""
import json, re, shutil, subprocess, sys
from config import *

REPO = ROOT.parent
SRC = ROOT / "study-guides"
DEST = REPO / "live-interview-question-answer"
BLOCK = DATA / "blocklist.txt"
DRY = "--dry-run" in sys.argv

def git(*a, check=True):
    return subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, text=True, check=check)

def blocked_words(folder):
    words = [w.strip().lower() for w in BLOCK.read_text().splitlines() if w.strip() and not w.startswith("#")] if BLOCK.exists() else []
    text = " ".join(p.read_text(errors="ignore").lower() for p in folder.rglob("*.md"))
    return [w for w in words if re.search(rf"\b{re.escape(w)}\b", text)]

HAND = DATA / "handwritten_done.json"
def handwritten_ids():
    return set(json.loads(HAND.read_text())["ids"]) if HAND.exists() else set()

def main():
    # never re-publish an auto draft for an interview that already has a hand-written guide
    hw = handwritten_ids()
    new = [p for p in sorted(SRC.iterdir()) if p.is_dir() and not p.name.startswith(".") and not (DEST / p.name).exists()
           and p.name[-11:] not in hw]
    if not new:
        pending = git("status", "--porcelain", "--", "live-interview-question-answer", check=False).stdout
        # ignore ._ files, deletions, and anything for an interview that is already hand-written
        pending = [l for l in pending.splitlines() if "/._" not in l and not l.lstrip().startswith("D")
                   and not any(i in l for i in hw)]
        if not pending:
            print("[publish] nothing new"); return
        # earlier run copied folders but the commit/push failed: finish it (never lose a publish)
        if DRY:
            print("[publish] would commit leftover changes:", len(pending), "paths"); return
        git("add", "--", *[l[3:].strip().strip('"') for l in pending])
        git("commit", "-m", "docs: add auto-generated interview guide(s) (retry of an unfinished publish)")
        r = git("push", "origin", "main", check=False)
        if r.returncode:
            print("[publish] push failed:", r.stderr.strip()[-300:]); sys.exit(5)
        print("[publish] pushed leftover changes"); return
    ok = []
    for p in new:
        hits = blocked_words(p)
        if hits:
            print(f"[publish] HELD BACK {p.name}: contains blocked words {hits}. Edit the guide, then run again.")
        else:
            ok.append(p)
    if not ok:
        sys.exit(3)
    if DRY:
        print("[publish] would publish:", [p.name for p in ok]); return
    git("fetch", "origin")
    if git("merge-base", "--is-ancestor", "HEAD", "origin/main", check=False).returncode != 0 and \
       git("pull", "--ff-only", "origin", "main", check=False).returncode != 0:
        print("[publish] local repo is not in sync with GitHub (not a fast-forward); stopping"); sys.exit(4)
    git("pull", "--ff-only", "origin", "main", check=False)
    readme = DEST / "README.md"
    for p in ok:
        shutil.copytree(p, DEST / p.name, ignore=shutil.ignore_patterns("._*"))
        title = re.sub(r"-[A-Za-z0-9_-]{11}$", "", p.name)
        row = (f"| 00 | [{p.name}]({p.name}) | Auto-generated draft: {title} | Auto | "
               f"[long]({p.name}/long/{p.name}-long.md), [quick]({p.name}/quick/{p.name}-quick.md) |")
        lines = readme.read_text().split("\n")
        i = next((k for k, l in enumerate(lines) if re.match(r"\| \d\d \|", l)), None)
        if i is not None:
            lines.insert(i, row)
            n = 0
            for k, l in enumerate(lines):
                if re.match(r"\| \d\d \|", l):
                    n += 1; lines[k] = re.sub(r"^\| \d\d \|", f"| {n:02d} |", l)
            readme.write_text("\n".join(lines))
    # tag the new guides and rebuild the by-topic index (never blocks a publish)
    bt = DEST / "by-topic" / "build_topics.py"
    if bt.exists():
        r = subprocess.run([sys.executable, str(bt), "--write-tags"], capture_output=True, text=True)
        print("[publish] by-topic:", (r.stdout.strip().splitlines() or [r.stderr.strip()[-200:]])[0])
    git("add", "--", "live-interview-question-answer")
    names = ", ".join(p.name for p in ok)
    git("commit", "-m", f"docs: add auto-generated interview guide(s): {names}")
    r = git("push", "origin", "main", check=False)
    if r.returncode:
        print("[publish] push failed:", r.stderr.strip()[-300:]); sys.exit(5)
    print(f"[publish] pushed: {names}")

if __name__ == "__main__":
    main()
