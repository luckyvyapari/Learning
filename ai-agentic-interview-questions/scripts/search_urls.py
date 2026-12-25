#!/usr/bin/env python3
"""Print LinkedIn post-search URLs from data/queries.tsv. It only builds links; it does not fetch anything.

Usage: search_urls.py                      all saved queries
       search_urls.py ID [ID ...]          chosen queries
       search_urls.py --try 'KEYWORDS' [past-24h|past-week|past-month] [documents|images]
       search_urls.py --patterns [past-24h|past-week|past-month]
           every signal with every topic from data/keywords.json, then company groups
"""
import csv
import json
import sys
from pathlib import Path
from urllib.parse import quote

QUERIES = Path(__file__).resolve().parent.parent / "data" / "queries.tsv"


def patterns():
    words = json.loads((QUERIES.parent / "keywords.json").read_text(encoding="utf-8"))
    for signal in words["signals"]:
        for topic in words["topics"]:
            yield f"{signal} {topic}"
    names = words["companies"]
    for start in range(0, len(names), 4):
        yield f'"interview experience" AI ({" OR ".join(names[start:start + 4])})'


def url(keywords, date="past-week", sort="-", content="-"):
    link = "https://www.linkedin.com/search/results/content/?keywords=" + quote(keywords, safe="")
    if date != "-":
        link += f"&datePosted=%22{date}%22"
    if sort != "-":
        link += f"&sortBy=%22{sort}%22"
    if content != "-":
        link += f"&contentType=%22{content}%22"
    return link


def main(args):
    if args and args[0] == "--try":
        if len(args) < 2:
            sys.exit(__doc__)
        print(url(args[1], args[2] if len(args) > 2 else "past-week", "date_posted",
                  args[3] if len(args) > 3 else "-"))
        return
    if args and args[0] == "--patterns":
        for keywords in patterns():
            print(url(keywords, args[1] if len(args) > 1 else "past-week", "date_posted"))
        return
    with QUERIES.open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE))
    unknown = set(args) - {r["id"] for r in rows}
    if unknown:
        sys.exit(f"Unknown query id: {', '.join(sorted(unknown))}")
    for row in rows:
        if not args or row["id"] in args:
            print(f"{row['id']} [yield {row['yield']}]\n{url(row['keywords'], row['date'], row['sort'])}\n")


if __name__ == "__main__":
    main(sys.argv[1:])
