"""Hybrid search over the tree: keyword (BM25) and meaning (embeddings), pages first, then chunks."""

import hashlib
import json
import math
import re
from dataclasses import dataclass
from pathlib import Path

from langchain_core.embeddings import Embeddings
from rank_bm25 import BM25Okapi

from app.ingest import Page, read_document

STOPWORDS = set("a an and are as at be by for from in is it its of on or the to was what which with how much many".split())


@dataclass(frozen=True)
class Chunk:
    doc: str
    page: int
    text: str


def tokens(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z]+|\d[\d,.-]*\d|\d", text.lower()) if t not in STOPWORDS]


def cosine(a: list[float], b: list[float]) -> float:
    norm = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(x * x for x in b))
    return sum(x * y for x, y in zip(a, b)) / norm if norm else 0.0


def fuse(*rankings: list[int]) -> list[int]:
    """Reciprocal rank fusion: an item that is high in any list comes up."""
    score: dict[int, float] = {}
    for ranking in rankings:
        for place, item in enumerate(ranking):
            score[item] = score.get(item, 0.0) + 1 / (60 + place)
    return sorted(score, key=score.__getitem__, reverse=True)


class Index:
    def __init__(self, embeddings: Embeddings, cache: Path) -> None:
        self.embeddings = embeddings
        self.cache = cache
        self.pages: list[Page] = []
        self.chunks: list[Chunk] = []
        self.vectors: list[list[float]] = []

    def add(self, path: Path) -> int:
        pages = read_document(path)
        chunks = [Chunk(p.doc, p.number, text) for p in pages for text in p.chunks]
        vectors = self._embed([c.text for c in chunks])
        keep = [i for i, c in enumerate(self.chunks) if c.doc != path.name]
        self.chunks = [self.chunks[i] for i in keep] + chunks
        self.vectors = [self.vectors[i] for i in keep] + vectors
        self.pages = [p for p in self.pages if p.doc != path.name] + pages
        self._bm25 = BM25Okapi([tokens(c.text) for c in self.chunks])
        return len(chunks)

    def _embed(self, texts: list[str]) -> list[list[float]]:
        self.cache.mkdir(parents=True, exist_ok=True)
        key = hashlib.sha256(json.dumps([getattr(self.embeddings, "model", ""), texts]).encode()).hexdigest()
        file = self.cache / f"{key}.json"
        if file.exists():
            return json.loads(file.read_text())
        vectors = self.embeddings.embed_documents([f"search_document: {t}" for t in texts]) if texts else []
        file.write_text(json.dumps(vectors))
        return vectors

    def search(self, question: str, k: int = 5) -> list[Chunk]:
        if not self.chunks:
            return []
        words = self._bm25.get_scores(tokens(question))
        query = self.embeddings.embed_query(f"search_query: {question}")
        meaning = [cosine(query, v) for v in self.vectors]
        everything = range(len(self.chunks))
        by_words = sorted(everything, key=lambda i: words[i], reverse=True)
        by_meaning = sorted(everything, key=lambda i: meaning[i], reverse=True)

        # Tree step: rank pages by their best chunk, then favour chunks inside the best pages.
        best_pages: list[tuple[str, int]] = []
        for i in fuse(by_words[:30], by_meaning[:30]):
            page = (self.chunks[i].doc, self.chunks[i].page)
            if page not in best_pages:
                best_pages.append(page)
        top = set(best_pages[:4])
        inside = [i for i in by_words if (self.chunks[i].doc, self.chunks[i].page) in top]
        ranked = fuse(by_words[:30], by_meaning[:30], inside[:30])
        named = self._named_rows(question, words)[:3]  # table rows asked for by name go first
        return [self.chunks[i] for i in [*named, *(i for i in ranked if i not in named)][:k]]

    def _named_rows(self, question: str, score) -> list[int]:
        """Labelled rows whose whole name is in the question, longest name first."""
        asked = set(tokens(question))
        found = []
        for i, chunk in enumerate(self.chunks):
            match = re.match(r"\[[^\n]*\]\n([^\n:]+): 20\d\d-\d\d ", chunk.text)
            name = set(tokens(match.group(1))) if match else set()
            if name and name <= asked:
                found.append((len(name), score[i], i))
        return [i for *_, i in sorted(found, reverse=True)]

    def tree(self) -> list[dict]:
        docs: dict[str, list[dict]] = {}
        for page in self.pages:
            docs.setdefault(page.doc, []).append({"page": page.number, "title": page.title, "chunks": len(page.chunks)})
        return [{"doc": doc, "pages": pages} for doc, pages in sorted(docs.items())]
