# 03. RAG & Hybrid Search

**RAG (Retrieval-Augmented Generation)** grounds an LLM on external, private, or up-to-date data by retrieving relevant chunks at query time and passing them into the prompt.

## Ingestion Pipeline

1. **Parse & Clean:** Extract text, tables, and headings cleanly from PDFs, HTML, Markdown, or code. Bad parsing ruins retrieval more than model choice.
2. **Chunking:**
   - **Fixed-size with overlap** (e.g., 400–800 tokens, 10–15% overlap) as a baseline.
   - **Structure-aware chunking** (split by Markdown headings, functions/classes, or paragraphs) preserves semantic boundaries.
   - Store **metadata** (`doc_id`, `title`, `url`, `section`, `updated_at`, `tenant_id`, `acl`) alongside each chunk.
3. **Embed & Index:** Generate vector embeddings and index both vectors and full-text keywords.

## Retrieval: Why Hybrid Search Beats Vector-Only

| Search Type | Strengths | Weaknesses |
|---|---|---|
| **Dense Vector Search** | Understands synonyms, paraphrases, semantic intent | Misses exact IDs, error codes, SKUs, acronyms |
| **Sparse / Keyword (BM25)** | Exact match for names, codes, flags, rare terms | Misses semantic phrasing if exact words differ |
| **Hybrid (Vector + BM25)** | Combines semantic recall + exact precision | Slightly more infra; needs score fusion (e.g., **RRF**) |

## Precision Boosters

- **Metadata Filtering (Pre-filtering):** Filter by `tenant_id`, permissions/ACL, date range, or document type **before** or during retrieval. Security boundaries must be enforced at retrieval time, never in the prompt.
- **Cross-Encoder Reranker:** Retrieve top-K (e.g., 30–50) fast candidates with hybrid search, then run a cross-encoder reranker to pick the top 5–8 highest-signal chunks for the LLM.
- **Query Rewriting / HyDE:** Rewrite ambiguous follow-up queries using conversation history before searching.

## Grounding & Citations

- Include chunk IDs in the prompt and instruct the model to cite `[chunk_id]` for every claim.
- If retrieval returns low-relevance results, return a graceful fallback ("Not found in available docs") instead of letting the LLM hallucinate.
