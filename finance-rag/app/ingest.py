"""PDF to a tree: document, then page, then chunk. Table rows are rebuilt from word positions."""

import re
from dataclasses import dataclass, field
from pathlib import Path

import pymupdf

from app.tables import facts

CHUNK_CHARS = 900
OVERLAP_ROWS = 3


@dataclass
class Page:
    doc: str
    number: int
    title: str
    chunks: list[str] = field(default_factory=list)


def rows_of(page: pymupdf.Page) -> list[str]:
    """Words on the same visual line, left to right. Plain text order loses table rows."""
    words = sorted(page.get_text("words"), key=lambda w: ((w[1] + w[3]) / 2, w[0]))
    rows: list[tuple[float, list[tuple[float, str]]]] = []
    for x0, y0, _x1, y1, word, *_ in words:
        middle = (y0 + y1) / 2
        if rows and abs(middle - rows[-1][0]) <= 3:
            rows[-1][1].append((x0, word))
        else:
            rows.append((middle, [(x0, word)]))
    lines = (" ".join(word for _, word in sorted(cells)) for _, cells in rows)
    # Hindi text in these files comes out garbled (old font encoding), so only English is indexed.
    cleaned = (" ".join(re.sub(r"[\u0900-\u097F]+", " ", line).split()) for line in lines)
    return [line for line in cleaned if line]


def title_of(rows: list[str]) -> str:
    """First line that is mostly English words."""
    for row in rows:
        words = re.findall(r"[A-Za-z]{3,}", row)
        if len(words) >= 2 and sum(map(len, words)) > len(row) * 0.35:
            return " ".join(words)[:80]
    return "Untitled page"


def chunks_of(rows: list[str], heading: str) -> list[str]:
    chunks: list[str] = []
    current: list[str] = []
    for row in rows:
        current.append(row)
        if sum(map(len, current)) >= CHUNK_CHARS:
            chunks.append("\n".join([heading, *current]))
            current = current[-OVERLAP_ROWS:]
    if current and (not chunks or len(current) > OVERLAP_ROWS):
        chunks.append("\n".join([heading, *current]))
    return chunks


def read_document(path: Path) -> list[Page]:
    pages = []
    with pymupdf.open(path) as document:
        for number, page in enumerate(document, start=1):
            rows = rows_of(page)
            if not rows:
                continue  # a picture only page needs OCR, which this app does not do
            title = title_of(rows)
            heading = f"[{path.stem.replace('_', ' ')} | page {number} | {title}]"
            unit = " (amounts in rupees crore)" if re.search(r"(₹|`)\s*(in\s+)?crore", " ".join(rows), re.I) else ""
            leaves = [f"{heading}\n{fact}{unit}" for fact in facts(rows)]
            pages.append(Page(path.name, number, title, chunks_of(rows, heading) + leaves))
    return pages
