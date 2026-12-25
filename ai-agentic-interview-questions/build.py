#!/usr/bin/env python3
"""Rebuild companies/, lists/, by-section.md and README.md from bank/ and data/sets.txt."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FILE_SECTION = {
    "core-18.md": "Project and architecture",
    "rag.md": "RAG",
    "agents.md": "Agents, MCP and frameworks",
    "production-security.md": "Production, security and system design",
    "fde-behavioral.md": "FDE and behavioural",
}
HEADING_SECTION = {
    "Transformers and serving": "LLM internals",
    "ML basics": "ML basics",
    "Python, APIs, data": "Python, SQL and data",
}
ORDER = [
    "Project and architecture", "RAG", "Vector databases and embeddings",
    "Agents, MCP and frameworks", "Production, security and system design",
    "LLM internals", "ML basics", "Python, SQL and data", "FDE and behavioural",
]


def read_bank():
    bank = []
    for path in sorted(p for p in (ROOT / "bank").glob("*.md") if not p.name.startswith("._")):
        section = FILE_SECTION.get(path.name)
        entry, fenced = None, False
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("```"):
                fenced = not fenced
            if not fenced and line.startswith("#"):
                title = line.lstrip("#").strip()
                if path.name == "extra.md" and line.startswith("## "):
                    section = title
                elif path.name == "llm-ml-python.md":
                    section = HEADING_SECTION.get(title, section)
                entry = None
                continue
            match = None if fenced else re.match(r"\*\*(.+?)\*\*\s*(.*)", line)
            if match and not match.group(1).startswith("Correction note"):
                entry = {
                    "q": re.sub(r"^\d+\.\s*", "", match.group(1)),
                    "a": [match.group(2)] if match.group(2) else [],
                    "section": section,
                    "asked": [],
                }
                bank.append(entry)
            elif entry is not None:
                entry["a"].append(line)
    for entry in bank:
        entry["a"] = "\n".join(entry["a"]).strip()
    return bank


def find(bank, key):
    hits = [e for e in bank if key.lower() in e["q"].lower()]
    exact = [e for e in hits if e["q"].lower() == key.lower()]
    hits = exact or hits
    return hits[0] if len(hits) == 1 else hits


def read_sets(bank):
    sets, errors, current = [], [], None
    for number, raw in enumerate((ROOT / "data" / "sets.txt").read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("# "):
            continue
        if line.startswith("=== "):
            path, title, author, link = [p.strip() for p in line[4:].split(" | ")]
            current = {"path": path, "title": title, "author": author, "link": link, "rounds": []}
            sets.append(current)
        elif line.startswith("## "):
            current["rounds"].append((line[3:], []))
        else:
            asked, key = [p.strip() for p in line.rsplit(" | ", 1)]
            entry = find(bank, key)
            if isinstance(entry, list):
                errors.append(f"sets.txt:{number}: '{key}' matches {len(entry)} bank questions")
                continue
            label = f"{Path(current['path']).name}: {current['title']}"
            if label not in entry["asked"]:
                entry["asked"].append(label)
            current["rounds"][-1][1].append((asked, entry))
    return sets, errors


def pretty(slug):
    special = {"ey": "EY", "hsbc": "HSBC", "kpmg": "KPMG", "mistral-ai": "Mistral AI"}
    return special.get(slug, slug.replace("-", " ").title())


def write_sets(sets):
    files = {}
    for item in sets:
        files.setdefault(item["path"], []).append(item)
    for path, items in files.items():
        out = [f"# {pretty(Path(path).name)}", ""]
        for item in items:
            out += [f"## {item['title']}", "", f"Posted on LinkedIn by {item['author']}."]
            if item["link"] != "-":
                out.append(f"Linked page: {item['link']}")
            out.append("")
            for name, questions in item["rounds"]:
                out += [f"### {name}", ""]
                for index, (asked, entry) in enumerate(questions, 1):
                    out += [f"**{index}. {asked}**", "", entry["a"], ""]
        target = ROOT / f"{path}.md"
        target.parent.mkdir(exist_ok=True)
        target.write_text("\n".join(out), encoding="utf-8")
    return files


def write_by_section(bank):
    out = ["# AI and agentic interview questions, by section", "",
           "Each question appears once. Sorted by how many interview sets asked it.", ""]
    for section in ORDER:
        rows = sorted((e for e in bank if e["section"] == section), key=lambda e: -len(e["asked"]))
        if not rows:
            continue
        out += [f"## {section}", ""]
        for entry in rows:
            out += [f"### {entry['q']}", ""]
            if entry["asked"]:
                out += [f"*Asked in {len(entry['asked'])}: {'; '.join(entry['asked'])}*", ""]
            out += [entry["a"], ""]
    (ROOT / "by-section.md").write_text("\n".join(out), encoding="utf-8")


def write_readme(bank, sets, files):
    out = ["# AI and agentic interview questions", "",
           f"{len(bank)} unique questions with answers. All sorted by section: [by-section.md](by-section.md).", "",
           "Collected from LinkedIn posts. Company reports are second-hand and not verified. "
           "Answers were written or summarised for study and are not checked against official docs.", ""]
    for folder, heading in (("companies", "By company"), ("lists", "Question lists")):
        out += [f"## {heading}", "", "| File | Roles | Questions |", "|---|---|---|"]
        for path, items in sorted(files.items()):
            if not path.startswith(folder + "/"):
                continue
            count = sum(len(q) for item in items for _, q in item["rounds"])
            roles = "; ".join(item["title"] for item in items)
            out.append(f"| [{pretty(Path(path).name)}]({path}.md) | {roles} | {count} |")
        out.append("")
    out += ["## Add more", "",
            "Run `/ai-interview-collect` in Claude Code. By hand: add a block to `data/sets.txt`, "
            "add any new answer to `bank/extra.md`, then run `python3 build.py`.", "",
            "Do not edit `companies/`, `lists/`, `by-section.md` or this file by hand. The script overwrites them.", ""]
    out += ["## For agents", "",
            "- [SEARCH.md](SEARCH.md): how to find new questions and which searches work.",
            "- [skills/](skills/): the collector and mock-interview skills; `sh skills/install.sh` installs them.",
            "- [scripts/search_urls.py](scripts/search_urls.py): builds the search links.", ""]
    (ROOT / "README.md").write_text("\n".join(out), encoding="utf-8")


def main():
    bank = read_bank()
    sets, errors = read_sets(bank)
    if errors:
        sys.exit("\n".join(errors))
    missing = [e["q"] for e in bank if not e["a"] or e["section"] not in ORDER]
    if missing:
        sys.exit("Bank entries without answer or section:\n" + "\n".join(missing))
    files = write_sets(sets)
    write_by_section(bank)
    write_readme(bank, sets, files)
    asked = sum(len(q) for item in sets for _, q in item["rounds"])
    print(f"{len(bank)} unique questions, {asked} asked in {len(sets)} sets, {len(files)} files")


if __name__ == "__main__":
    main()
