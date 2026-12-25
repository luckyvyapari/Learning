# RAG: questions and answers

Core 18-question answers for RAG (ingestion, chunk updates, chunking, hybrid search) are in `core-18.md`.

## Basics

**What is RAG, and how does it improve LLM responses?**
Retrieve relevant passages at query time and put them in the prompt. Flow: ingest, chunk, embed, store; then embed query, retrieve, rerank, generate with citations. It adds private or fresh knowledge and reduces hallucination, but does not remove it.

**Why do we need an LLM if the vector database already holds the documents?**
The database returns similar passages, not an answer. The LLM reads them, combines facts across chunks, resolves the question and writes a response. If users only need to find a document, search alone is enough.

**What are embeddings, and how does semantic search work?**
An embedding is a vector that places similar meanings close together. Embed documents at ingest and the query at search time with the same model, then find nearest neighbours by cosine or dot product, usually with an ANN index such as HNSW.

**Dense vs sparse vs hybrid search?**
Dense: embeddings, matches meaning, weak on IDs and rare terms. Sparse: BM25 or learned sparse (SPLADE), matches terms, weak on synonyms. Hybrid: run both, fuse with Reciprocal Rank Fusion, then rerank.

**RAG vs fine-tuning: when to choose each?**
RAG for knowledge that changes, needs citations or per-user access control. Fine-tuning for behaviour: format, tone, narrow classification, or making a small model good enough to cut cost. Try prompting first. They can be combined.

**RAG vs Agentic AI?**
RAG is a retrieval pattern, often one fixed pass. An agent decides the steps: whether to retrieve, which tool, whether to try again. Agentic RAG is retrieval inside that loop. Use it for multi-step questions; it costs more latency and tokens.

**Standard RAG vs Advanced RAG?**
Standard: chunk, embed, top-k, generate. Advanced adds pre-retrieval (query rewriting, expansion, routing), better retrieval (hybrid, metadata filters) and post-retrieval (reranking, compression).

**Can you build RAG without a vector database?**
Yes. RAG needs retrieval, not vectors. Options: BM25 or SQL full-text search, SQL queries over structured data, a knowledge graph, an API search tool, or agentic file search. For a small corpus, put it all in context with prompt caching.

## Ingestion and documents

**How do you process PDFs with text, images, tables and charts?**
Detect page type first. Digital text: layout-aware parser. Scanned: OCR. Tables: extract as Markdown or HTML and keep each table whole. Charts and images: caption with a vision model and index the caption with a link to the image. Keep document, page and section metadata. Spot-check parsed output; most bad answers start here.

**How do you extract information from unstructured PDFs?**
Parse layout, then use an LLM with a JSON schema for the fields you need. Validate types and ranges, keep the source page for each field, and send low-confidence items to human review.

**How do you keep a vector store fresh when documents change?**
Stable document and chunk IDs, content hashes, change events or scheduled sync, upsert changed chunks, delete removed ones. Version the index and embedding model; changing the model means re-embedding everything into a new index, then switching.

## Quality and scale

**How do you improve retrieval accuracy?**
Fix parsing, then chunking, then add hybrid search, metadata filters, reranking and query rewriting. Change one thing at a time and measure Recall@k on a labelled set.

**How do you evaluate a RAG application?**
Retrieval: Recall@k, Precision@k, MRR, nDCG. Answer: faithfulness, answer relevance, correctness against a reference. Also latency and cost. Use RAGAS or a custom LLM judge, calibrated against human labels.

**What causes hallucinations, and how do you reduce them?**
Causes: missing or wrong context, ambiguous prompt, model filling gaps from training data. Fixes: better retrieval, "answer only from context, else say not found", citations, lower temperature for factual tasks, a faithfulness check before returning high-risk answers.

**How do you handle large-scale RAG (for example 2 million documents)?**
Async ingestion with queues, ANN index (HNSW or IVF with quantization), sharding by tenant or domain, metadata filtering, caching, and a reranker on a small candidate set. Watch recall as the corpus grows.

**How do you implement RBAC / per-user access control in RAG?**
Store ACL metadata on every chunk. Filter inside the retrieval query using the authenticated user's groups, never after generation and never by asking the model. Sync permission changes from the source. Cache keys must include the permission scope. Test that a user cannot retrieve another tenant's chunk.

**How do you bring down P95 latency in a RAG application?**
Trace to find the slow stage. Common fixes: parallel retrieval, smaller candidate set for reranking, faster reranker or model, streaming, prompt and result caching, timeouts with fallback, connection pooling.

**How do you keep one client's data away from another's?**
Separate collection, schema or database per tenant, or mandatory tenant filter enforced in the data layer (for example Postgres row-level security). Include tenant ID in cache keys and logs.

## Advanced patterns

**What is Corrective RAG (CRAG)?**
A retrieval evaluator grades the retrieved documents. Good ones are filtered and refined; poor ones trigger another source such as web search; ambiguous cases use both. It stops bad context from reaching the generator.

**How does RAG Fusion improve recall?**
Generate several variants of the query, retrieve for each, merge rankings with Reciprocal Rank Fusion. More recall, more latency and cost.

**What is Modular RAG?**
RAG built from swappable modules (router, rewriter, retriever, reranker, memory, generator) with flows that can branch and loop, instead of one fixed pipeline.

**What is ColBERT and late interaction?**
It keeps one embedding per token. Score = for each query token, the best match among document tokens (MaxSim), summed. More precise than one vector per chunk, but the index is much larger.

**How does FLARE decide when to retrieve?**
It drafts the next sentence. If the draft has low-probability tokens, it uses that draft to form a query, retrieves, and regenerates the sentence.

**What is Cache-Augmented Generation (CAG)?**
Load the whole knowledge base into a long context and reuse the cached prefix. Good for small, stable corpora. Poor for large, changing or per-user data.

**What is adaptive retrieval?**
A classifier or the model decides per query: no retrieval, single retrieval, or multi-step retrieval. Saves cost on easy questions.

**What is federated RAG?**
Query several sources where they live, each with its own access rules, then merge and rerank. Hard parts: score comparability, latency and partial failure.

**What is iterative query refinement?**
Retrieve, check what is still missing, rewrite the query, retrieve again, with a step limit.

**What is PlanRAG?**
The model writes a plan of what data it needs, retrieves according to the plan, and re-plans if needed. Aimed at decision-making questions.

**What is InstructRAG?**
The name is used by more than one paper, so say which you mean. The shared idea is using instructions or reasoning steps to guide how retrieved content is used. In an interview, it is fine to say the term is not standardized.

**When should you use a knowledge graph instead of, or with, RAG?**
When questions depend on relationships and multi-hop links ("which customers use a product that depends on service X"). Graphs cost more to build and maintain; often used together with vector search (GraphRAG).

**When is RAG unnecessary?**
Small static content (put it in the prompt), general-knowledge tasks, pure transformation tasks, exact lookups (use SQL or an API).

**Tightly vs loosely coupled retriever and generator?**
Loose: swap and debug each part, simple to run, but the retriever does not learn what helps the generator. Tight (joint training or model-driven retrieval): can be more accurate, harder to train, debug and replace.

**How does Vision-RAG handle image-based documents?**
Embed page images with a multimodal retriever (for example ColPali-style), retrieve pages, and give the images to a vision model. Keeps layout and charts; uses more storage and tokens than text.
