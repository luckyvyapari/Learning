"""Smallest retrieval example: word-overlap score. Real systems use embeddings or BM25."""

import math
import re
from collections import Counter

DOCS = {
    "gst": "CGST and SGST apply to sales within one state. IGST applies between states.",
    "leave": "Earned leave can be encashed at the end of employment.",
    "trace": "A trace records every step of one request.",
}


def vector(text):
    return Counter(re.findall(r"[a-z]+", text.lower()))


def cosine(a, b):
    top = sum(a[w] * b[w] for w in a)
    size = math.sqrt(sum(v * v for v in a.values())) * math.sqrt(sum(v * v for v in b.values()))
    return top / size if size else 0


def search(question, top=1):
    ranked = sorted(DOCS, key=lambda k: cosine(vector(question), vector(DOCS[k])), reverse=True)
    return ranked[:top]


print(search("Which tax applies between states?"))
