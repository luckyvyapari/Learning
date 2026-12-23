"""Download the official sample documents listed in samples/sources.json into data/docs/."""

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent


def main() -> None:
    target = ROOT / "data" / "docs"
    target.mkdir(parents=True, exist_ok=True)
    for source in json.loads((ROOT / "samples" / "sources.json").read_text()):
        path = target / source["file"]
        if not path.exists():
            part = path.with_suffix(".part")
            subprocess.run(["curl", "-fsSL", "--max-time", "180", "-o", str(part), source["url"]], check=True)
            if not part.read_bytes().startswith(b"%PDF"):
                raise SystemExit(f"{source['url']} did not return a PDF")
            part.rename(path)
        print(f"{path.name}: {path.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
