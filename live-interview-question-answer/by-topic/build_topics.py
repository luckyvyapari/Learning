#!/usr/bin/env python3
"""Build the by-topic index for the interview guides.

  python3 build_topics.py               # rebuild every topic page + README.md (safe to run any time)
  python3 build_topics.py --write-tags  # also add a `Tags:` line to guides that do not have one yet
  python3 build_topics.py --stats       # rebuild and print tag statistics
  python3 build_topics.py --check       # only report problems (unknown tags, untagged guides, dead links in topics.json)

How tagging works (details in TAGGING.md):
  1. Every guide has a `Tags: slug, slug` line near the top (long and quick file). That is the guide-level tag.
  2. Every question is tagged by keywords (topics.json) found in the question + its short answer.
     If no keyword matches, the question inherits the guide's first tag.
  3. Each topic page lists all its questions, newest first, with links to the guide section and reference links.

Also writes questions.json (one record per question with tags) and guides.json for analysis by Python or an AI.
Manual fixes: put {"<question id>": ["tag", ...]} in tag_overrides.json; they win over keywords.

Reads only the guide folders next to this script's parent. Writes only inside by-topic/.
"""
import json, math, re, sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent                      # live-interview-question-answer/
CFG = json.loads((HERE / "topics.json").read_text())
TOPICS = CFG["topics"]
SLUGS = [t["slug"] for t in TOPICS]
BY_SLUG = {t["slug"]: t for t in TOPICS}
STOP = set("""the and for with that this from what when your have about into are was were how why does did you not but can will
 use used using one two then than they them their there which would should could also more most only just very each other some any all
 out over per via its has had get got let make made need needs like same keep give gives take once many much few""".split())


def kw_regex(words):
    parts = sorted({re.escape(w) for w in words}, key=len, reverse=True)
    return re.compile(r"(?<![\w])(?:" + "|".join(parts) + r")(?![\w])", re.I)

for t in TOPICS:
    t["_re"] = kw_regex(t["keywords"])


def topic_scores(text):
    out = {}
    for t in TOPICS:
        hits = t["_re"].findall(text)
        if hits:
            out[t["slug"]] = len(set(h.lower() for h in hits)) + 0.25 * len(hits)
    return out


def slugify_anchor(h):
    h = re.sub(r"[`*_]", "", h.strip().lower())
    h = re.sub(r"[^\w\s-]", "", h)
    return re.sub(r"\s", "-", h)


def read(p):
    return Path(p).read_text(encoding="utf-8")


def md_cell(s, n=None):
    s = re.sub(r"\s+", " ", s.strip()).replace("|", "\\|")
    if n and len(s) > n:
        s = s[: n - 1].rsplit(" ", 1)[0] + "…"
    return s


def clean_inline(s):
    return re.sub(r"\*\*|__", "", s).strip().strip('"“”')


_ov = HERE / "tag_overrides.json"
OVERRIDES = {k: v for k, v in json.loads(_ov.read_text()).items() if not k.startswith("_")} if _ov.exists() else {}


def load_guides():
    guides = []
    for d in sorted(ROOT.iterdir(), reverse=True):
        if not d.is_dir() or d.name.startswith((".", "by-topic", "hinglish")):
            continue
        longs = [p for p in (d / "long").glob("*-long.md") if not p.name.startswith("._")]   # skip macOS AppleDouble files
        quicks = [p for p in (d / "quick").glob("*-quick.md") if not p.name.startswith("._")]
        if not longs or not quicks:
            continue
        guides.append(dict(dir=d, name=d.name, date=d.name[:10], long=longs[0], quick=quicks[0]))
    return guides


def tags_line(text):
    m = re.search(r"^Tags:\s*(.+)$", text, re.M)
    return [t.strip().strip("`") for t in m.group(1).split(",") if t.strip()] if m else None


def sections(long_text):
    """[(heading_text, anchor, body)] for every ##/### heading."""
    out, cur = [], None
    for line in long_text.split("\n"):
        m = re.match(r"^(#{2,4})\s+(.+?)\s*$", line)
        if m:
            cur = [m.group(2), slugify_anchor(m.group(2)), []]
            out.append(cur)
        elif cur is not None:
            cur[2].append(line)
    return [(h, a, " ".join(b)) for h, a, b in out]


def tokens(s):
    return [w for w in re.findall(r"[a-z0-9+]{3,}", s.lower()) if w not in STOP]


def best_anchor(question, answer, secs):
    """Pick the long-guide section that best matches the question. Return anchor or ''."""
    if not secs:
        return ""
    q = set(tokens(question + " " + answer))
    if not q:
        return ""
    df = Counter()
    sec_tokens = []
    for h, a, b in secs:
        tk = set(tokens(h + " " + h + " " + b))
        sec_tokens.append(tk)
        df.update(tk)
    n = len(secs)
    best, best_score, second = "", 0.0, 0.0
    for (h, a, b), tk in zip(secs, sec_tokens):
        score = sum(math.log(1 + n / df[w]) for w in q & tk)
        htk = set(tokens(h))
        score += 1.5 * sum(math.log(1 + n / df[w]) for w in q & htk)
        if score > best_score:
            best, second, best_score = a, best_score, score
        elif score > second:
            second = score
    return best if best_score >= 4.0 and best_score > 1.15 * second else ""


def parse_guide(g):
    long_t, quick_t = read(g["long"]), read(g["quick"])
    g["title"] = re.sub(r":?\s*Long Guide\s*$", "", re.match(r"#\s+(.+)", long_t).group(1)).strip()
    g["tags"] = tags_line(long_t) or tags_line(quick_t)
    secs = sections(long_t)
    g["secs"] = secs
    rel_long = f"../{g['name']}/long/{g['long'].name}"
    rel_quick = f"../{g['name']}/quick/{g['quick'].name}"
    g["rel_long"], g["rel_quick"] = rel_long, rel_quick

    # main question: quick guide first, long guide as fallback
    m = re.search(r"^##\s+Main question\s*\n+(.+?)(?:\n\s*\n|\n\*\*Answer)", quick_t, re.M | re.I | re.S) or \
        re.search(r"^##\s+Main question\s*\n+(.+?)(?:\n\s*\n|\n#)", long_t, re.M | re.I | re.S)
    main_q = clean_inline(m.group(1)) if m else g["title"]
    one = re.search(r"\*\*Answer in one line:\*\*\s*(.+)", quick_t) or re.search(r"^##\s+One-line answer\s*\n+(.+)", quick_t, re.M)
    main_a = clean_inline(one.group(1)) if one else ""

    entries = [dict(kind="main", q=main_q, a=main_a, anchor=best_anchor(main_q, main_a, secs) if False else "")]

    rows = []
    for line in quick_t.split("\n"):
        r = re.match(r"^\|\s*\d+\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*$", line)
        if r and r.group(1).lower() != "question":
            rows.append((clean_inline(r.group(1)), clean_inline(r.group(2))))
    if rows:
        for q, a in rows:
            entries.append(dict(kind="cross", q=q, a=a, anchor=best_anchor(q, a, secs)))
    else:  # older guides: take the long guide's Cross Question headings
        for h, a, _ in secs:
            m = re.match(r"Cross Question\s*\d+\s*[:.\-]\s*(.+)", h)
            if m:
                entries.append(dict(kind="cross", q=clean_inline(m.group(1)), a="", anchor=a))
    for n, e in enumerate(entries):
        e["id"] = f"{g['name']}#{n:02d}"
    g["entries"] = entries
    g["_text"] = " ".join([g["title"], main_q, main_a] + [e["q"] + " " + e["a"] for e in entries])
    return g


def guide_tags_auto(g):
    sc = topic_scores(g["_text"])
    if not sc:
        return ["engineering-practices"]
    ranked = sorted(sc, key=lambda s: (-sc[s], SLUGS.index(s)))
    top = sc[ranked[0]]
    return [s for s in ranked if sc[s] >= 0.4 * top][:4]


def entry_tags(e, g):
    """Return (tags, source, scores). source: override | keyword | inherited."""
    ov = OVERRIDES.get(e["id"])
    if ov:
        return [t for t in ov if t in BY_SLUG], "override", {}
    sc = topic_scores(e["q"] + " " + e["a"])
    for s in g["tags"]:
        if s in sc:
            sc[s] += 0.6
    if not sc:
        return [g["tags"][0]], "inherited", {}
    ranked = sorted(sc, key=lambda s: (-sc[s], SLUGS.index(s)))
    top = sc[ranked[0]]
    out = [s for s in ranked if sc[s] >= 0.5 * top][:3]
    return out, "keyword", {s: round(sc[s], 2) for s in out}


def entry_refs(topic, e):
    text = e["q"] + " " + e["a"]
    refs = []
    for r in topic["refs"]:
        if r.get("match") and re.search(r["match"], text, re.I):
            refs.append(r)
    return refs[:2]


def write_tags_into(g):
    for key in ("long", "quick"):
        p = g[key]
        t = read(p)
        if tags_line(t) is not None:
            continue
        lines = t.split("\n")
        # after H1, skip blanks, then the first paragraph line
        i = next(k for k, l in enumerate(lines) if l.startswith("# "))
        j = i + 1
        while lines[j].strip() == "":
            j += 1
        lines[j + 1:j + 1] = ["", "Tags: " + ", ".join(g["tags_auto"])]
        p.write_text("\n".join(lines), encoding="utf-8")


def main():
    args = set(sys.argv[1:])
    guides = [parse_guide(g) for g in load_guides()]
    problems = []
    for g in guides:
        g["tags_auto"] = guide_tags_auto(g)
        if g["tags"] is None:
            if "--write-tags" in args:
                write_tags_into(g)
                g["tags"] = g["tags_auto"]
            else:
                g["tags"] = g["tags_auto"]
                problems.append(f"no Tags line: {g['name']} (auto would use: {', '.join(g['tags_auto'])})")
        bad = [t for t in g["tags"] if t not in BY_SLUG]
        if bad:
            problems.append(f"unknown tag {bad} in {g['name']}")
            g["tags"] = [t for t in g["tags"] if t in BY_SLUG] or g["tags_auto"]

    if "--check" in args:
        print("\n".join(problems) or "ok: all guides tagged, all tags known")
        return

    pages = defaultdict(list)
    records = []
    for g in guides:
        for e in g["entries"]:
            tags, source, scores = entry_tags(e, g)
            e["_tags"] = tags
            for k, s in enumerate(tags):
                pages[s].append((g, e, [x for x in tags if x != s]))
            anchor = ("#" + e["anchor"]) if e["anchor"] else ""
            records.append({
                "id": e["id"], "date": g["date"], "guide": g["name"], "guide_title": g["title"],
                "kind": e["kind"], "question": e["q"], "short_answer": e["a"],
                "tags": tags, "primary_tag": tags[0], "tag_source": source, "needs_review": source == "inherited", "tag_scores": scores,
                "guide_tags": g["tags"],
                "refs": [{"title": r["title"], "url": r["url"]} for t in TOPICS if t["slug"] in tags for r in entry_refs(t, e)],
                "long": f"{g['name']}/long/{g['long'].name}{anchor}", "quick": f"{g['name']}/quick/{g['quick'].name}",
            })
    (HERE / "questions.json").write_text(json.dumps(records, indent=1, ensure_ascii=False), encoding="utf-8")
    (HERE / "guides.json").write_text(json.dumps([
        {"guide": g["name"], "date": g["date"], "title": g["title"], "tags": g["tags"], "questions": len(g["entries"]),
         "long": f"{g['name']}/long/{g['long'].name}", "quick": f"{g['name']}/quick/{g['quick'].name}"} for g in guides],
        indent=1, ensure_ascii=False), encoding="utf-8")
    if "--stats" in args:
        src = Counter(r["tag_source"] for r in records)
        print("tag source:", dict(src))
        print("rows per primary tag:", dict(Counter(r["primary_tag"] for r in records).most_common()))
        pair = Counter(tuple(sorted(r["tags"][:2])) for r in records if len(r["tags"]) > 1)
        print("top tag pairs:", pair.most_common(5))

    for t in TOPICS:
        rows = pages.get(t["slug"], [])
        guides_in = {id(g) for g, _, _ in rows}
        lines = [f"# {t['title']}", "",
                 f"Tag: `{t['slug']}`. **{len(rows)} questions** from **{len(guides_in)} interviews**, newest first. "
                 "Auto-built by [build_topics.py](build_topics.py). Do not edit by hand: change [topics.json](topics.json) or a guide's `Tags:` line, then rebuild.", "",
                 "[All topics](README.md) · [How tagging works](TAGGING.md)", ""]
        lines += ["## Reference links", ""] + [f"- [{r['title']}]({r['url']})" for r in t["refs"]]
        for loc in t.get("local", []):
            lines.append(f"- Your own notes: [{loc['title']}]({loc['path']})")
        full = [g for g in guides if t["slug"] in g["tags"]]
        lines += ["", f"## Full guides tagged `{t['slug']}` ({len(full)})", "",
                  "| Date | Guide | Read |", "|---|---|---|"]
        for g in full:
            lines.append(f"| {g['date']} | {md_cell(g['title'], 100)} | [long]({g['rel_long']}) · [quick]({g['rel_quick']}) |")
        lines += ["", "## Questions", "",
                  "| Date | Question | Short answer | Also tagged | Read | Reference |",
                  "|---|---|---|---|---|---|"]
        for g, e, other in rows:
            q = md_cell(("**Main:** " if e["kind"] == "main" else "") + e["q"], 140)
            a = md_cell(e["a"], 170)
            also = ", ".join(f"[`{o}`]({o}.md)" for o in other)
            long_link = f"[long]({g['rel_long']}{'#' + e['anchor'] if e['anchor'] else ''})"
            quick_link = f"[quick]({g['rel_quick']})"
            refs = "<br>".join(f"[{md_cell(r['title'])}]({r['url']})" for r in entry_refs(t, e))
            lines.append(f"| {g['date']} | {q} | {a} | {also} | {long_link} · {quick_link} | {refs} |")
        lines.append("")
        (HERE / f"{t['slug']}.md").write_text("\n".join(lines), encoding="utf-8")

    # index
    idx = ["# Interview questions by topic", "",
           "Same guides as the main list, sorted by technology. Pick a topic to see every question about it, with the answer in one line, a link to the full guide section, and reference links.", "",
           "| Topic | Questions | Interviews | Reference links |", "|---|---|---|---|"]
    for t in TOPICS:
        rows = pages.get(t["slug"], [])
        n_g = len({id(g) for g, _, _ in rows})
        idx.append(f"| [{t['title']}]({t['slug']}.md) | {len(rows)} | {n_g} | {len(t['refs'])} |")
    idx += ["", "## Guides and their tags", "", "| Date | Guide | Tags |", "|---|---|---|"]
    for g in guides:
        tag_links = ", ".join(f"[`{s}`]({s}.md)" for s in g["tags"])
        idx.append(f"| {g['date']} | [{md_cell(g['title'], 90)}]({g['rel_long']}) | {tag_links} |")
    idx += ["", "## Add a new guide to this index", "",
            "1. Put a `Tags: slug, slug` line under the first paragraph of the long and quick file (slugs are in [topics.json](topics.json)).",
            "2. Run `python3 build_topics.py`.",
            "3. Commit the guide and the rebuilt `by-topic/` together.", "",
            "Rules and examples: [TAGGING.md](TAGGING.md)", ""]
    (HERE / "README.md").write_text("\n".join(idx), encoding="utf-8")

    total = sum(len(v) for v in pages.values())
    print(f"built {len(TOPICS)} topic pages, {total} tagged rows, {len(guides)} guides")
    for p in problems:
        print("note:", p)


if __name__ == "__main__":
    main()
