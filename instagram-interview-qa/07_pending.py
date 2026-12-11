"""Step 7: list interviews that still need a hand-written guide. Writes data/pending_handwrite.json.

The pipeline no longer generates or publishes study notes by itself (05_guides.py and 06_publish.py are
not run by sync.py). New interviews wait here until Claude writes the long and quick guides by hand.
"""
import json
from config import *

def main():
    done = set(json.loads((DATA / "handwritten_done.json").read_text())["ids"]) if (DATA / "handwritten_done.json").exists() else set()
    cls = json.loads((DATA / "classification.json").read_text())
    items = cls.items() if isinstance(cls, dict) else [(c.get("id") or c.get("shortcode"), c) for c in cls]
    pending = sorted(i for i, c in items if c.get("is_interview") and i not in done)
    (DATA / "pending_handwrite.json").write_text(json.dumps({"pending": pending}, indent=1))
    print(f"[pending] {len(pending)} interview(s) waiting for a hand-written guide: {pending}")

if __name__ == "__main__":
    main()
