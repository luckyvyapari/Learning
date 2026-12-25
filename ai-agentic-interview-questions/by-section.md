# AI and agentic interview questions, by section

Each question appears once. Sorted by how many interview sets asked it.

## Project and architecture

### Explain your project's overall architecture.

*Asked in 10: deloitte: Agentic AI Engineer; accenture: GenAI Engineer (3-5 years); accenture: AI/ML Engineer (3+ years); kpmg: Gen AI Engineer (0-2 years); capital-one: AI Engineer (3+ years); tech-mahindra: AI/GenAI Lead Developer; company-not-named: AI Engineer (18 questions); walmart: Agentic AI Engineer; tcs: Agentic AI Engineer; capgemini: Generative AI Developer (3+ years)*

Layers: ingestion pipeline (load, clean, chunk, embed, store) -> retrieval layer (vector + keyword search, reranker) -> agent orchestration (LangGraph state graph with nodes for routing, retrieval, tool calls, answer generation) -> API layer (FastAPI, streaming) -> storage (Postgres with pgvector, Redis for cache and session state) -> observability (traces, token counts). Say which layer you own and why each piece exists.

### How do you design multi-agent architecture and enable agent communication?

*Asked in 9: accenture: AI/ML Engineer (3+ years); capgemini: Agentic AI Developer; tiger-analytics: AI Engineer (3-5 years); tech-mahindra: AI/GenAI Lead Developer; company-not-named: AI Engineer (18 questions); ai-engineering-50: 50 AI engineering questions; walmart: Agentic AI Engineer; walmart: Agentic AI Engineer (3 rounds, second report); capgemini: Generative AI Developer (3+ years)*

Patterns: supervisor (one router agent delegates to specialists), pipeline (planner -> researcher -> writer), or peer handoff. Communicate through shared typed state in the graph, not free-text chat between agents, so messages are structured and traceable. Give each agent a narrow role, its own tools, and a step limit. Log every handoff. Start with the fewest agents that solve the task; more agents = more latency and cost.

### Which chunking strategy do you use, and why?

*Asked in 6: deloitte: AI/ML Engineer; accenture: GenAI Engineer (3-5 years); kpmg: Gen AI Engineer (0-2 years); company-not-named: AI Engineer (18 questions); infosys: AI Engineer (3+ years); cognizant: Full Stack AI Engineer (0-2 years)*

Recursive or semantic chunking with a target size (for example 400-800 tokens) and overlap (10-15%). Split on structure first (headings, paragraphs), keep tables and code blocks whole, and attach the heading path as metadata. Choice depends on document type; tune by measuring retrieval recall on the eval set.

### Explain your resume project, your contribution, and its technical challenges.

*Asked in 5: accenture: AI/ML Engineer; company-not-named: AI Engineer (18 questions); infosys: AI Engineer (3+ years); cognizant: Full Stack AI Engineer (0-2 years); capgemini: Generative AI Developer (3+ years)*

Use the STAR format: Situation (problem and users), Task (your responsibility), Action (your design and code: pipeline, graph, retrieval, deploy), Result (numbers you can defend). Name one real challenge and how you solved it (for example: slow retrieval fixed by HNSW tuning and reranking top-20 to top-5). Do not claim work you did not do.

### How do you reduce your AI agent's response latency?

*Asked in 3: capgemini: Agentic AI Developer; hsbc: Data/AI Engineer (3+ years); company-not-named: AI Engineer (18 questions)*

- Stream tokens to the user (time-to-first-token matters more than total time).
- Run independent tool calls in parallel.
- Use a smaller model for routing and classification; large model only for final answer.
- Cache embeddings, retrieval results and frequent answers (semantic cache with a similarity threshold).
- Cut retrieved context to top-k with reranking; fewer tokens = faster prefill.
- Keep prompts stable so prompt caching works.

**Correction note:** Do not say "caching everything". Cache only with a freshness TTL and invalidation on source update.

### How do you deploy AI agents into production?

*Asked in 3: company-not-named: AI Engineer (18 questions); tcs: Agentic AI Engineer; infosys: AI Engineer (3+ years)*

Containerize the API (Docker), run behind a load balancer on Kubernetes or a managed container service, with health checks. Keep prompts and model names versioned in config. Use async workers (Celery/RQ or Horizon-style queues) for long tasks; stream responses to the client. Add retries with backoff for model API errors, timeouts, rate limits and a fallback model. Roll out with canary releases and keep the eval suite in CI.

### How do graph nodes work, and how does your agent workflow execute?

*Asked in 2: company-not-named: AI Engineer (18 questions); walmart: Agentic AI Engineer (3 rounds, second report)*

In LangGraph, a graph has a shared typed state, nodes (functions that read state and return a partial update), and edges (fixed or conditional). The runtime runs nodes in order, merges each node's output into state using reducers, and checkpoints state after each step, so a run can resume or be replayed. Conditional edges route on state, for example "needs_retrieval" -> retrieve node, else -> answer node. Add a loop limit to avoid infinite cycles.

### Why do you use PGVector, and how do you select a vector database?

*Asked in 2: deloitte: AI/ML Engineer; company-not-named: AI Engineer (18 questions)*

PGVector keeps vectors in the same Postgres as relational data, so you get transactions, joins with metadata filters, backups and one less system to run. Use HNSW index for speed; tune `m` and `ef_search`. Select a vector DB by: scale (millions vs billions), filter complexity, latency target, ops budget, and whether you need managed hosting. Dedicated DBs (Qdrant, Pinecone, Milvus) win at very large scale or heavy filtered search.

### How do you store conversation history and manage short-term and long-term memory?

*Asked in 2: accenture: GenAI Engineer (3-5 years); company-not-named: AI Engineer (18 questions)*

- Short-term: last N turns kept in the prompt plus a rolling summary of older turns, stored in Redis with a TTL keyed by session ID.
- Long-term: user facts and preferences extracted into a DB table (Postgres) or a vector store with user_id metadata; retrieve by relevance at the start of each session.
- Write memory updates asynchronously; let the user view or delete memory (privacy).
- Store full transcripts in Postgres for audit and evaluation.

### Design an end-to-end production AI application.

*Asked in 2: ai-engineering-50: 50 AI engineering questions; capgemini: Generative AI Developer (3+ years)*

Ingestion, embeddings and index, retrieval, agent or chain, API with auth, guardrails, evaluation in CI, deployment, tracing and cost monitoring. State the success metric first.

### What are your RAG application's data sources, and how do you ingest data?

*Asked in 1: company-not-named: AI Engineer (18 questions)*

Sources: PDFs, web pages, Confluence/Notion, databases, APIs. Ingestion: scheduled or event-driven jobs. Parse to text with metadata (source, page, section, updated_at, ACL). Deduplicate with content hashes. Chunk, embed, upsert with a stable document ID so re-runs are idempotent.

### What are your project's limitations, and what would you improve?

*Asked in 1: company-not-named: AI Engineer (18 questions)*

Be honest. Typical limits: chunking loses table structure, embedding model is general-purpose, no evaluation set in CI, agent loops on ambiguous queries, cost grows with context size. Improvements: table-aware parsing, domain fine-tuned or better embedding model, offline eval suite (RAGAS-style faithfulness and recall), max-step guard on the graph, context budget per node.

### How do you debug and fix issues in your AI agent?

*Asked in 1: company-not-named: AI Engineer (18 questions)*

Trace every run (LangSmith, Langfuse or OpenTelemetry): inputs, each node's state, retrieved chunks, prompts, tool args and results, token counts. Reproduce the failing trace with a fixed input. Classify the failure: retrieval miss (wrong chunks), prompt issue (model ignores instruction), tool error (bad schema or timeout), or state bug (wrong value passed between nodes). Fix the layer that failed, then add the case to the eval set so it cannot regress.

### How do you handle context window bloat?

*Asked in 1: company-not-named: AI Engineer (18 questions)*

- Summarize old turns; keep the last N messages verbatim.
- Store long-term facts outside the prompt and retrieve only what is relevant.
- Truncate tool outputs (return the fields the agent needs, not whole JSON).
- Use a token budget per node and count tokens before each call.
- Move bulky data to a file or DB and pass a reference ID.

### How do you update a specific chunk among 1 million records without reprocessing everything?

*Asked in 1: company-not-named: AI Engineer (18 questions)*

Use stable chunk IDs derived from document ID plus chunk index, or a content hash. Store a per-document version and a hash of each chunk. On update: re-parse only the changed document, diff chunk hashes, re-embed only changed chunks, upsert those rows, delete chunks that no longer exist. Keep metadata filters (doc_id, version) indexed in pgvector so the delete is a fast query.

### How do you ensure accurate, reliable, and trustworthy AI responses?

*Asked in 1: company-not-named: AI Engineer (18 questions)*

- Ground answers in retrieved sources and require citations.
- Tell the model to say "not found" when context is missing.
- Check faithfulness: each claim must be supported by a retrieved chunk (LLM-as-judge plus spot checks).
- Offline eval set with expected answers; track recall@k and answer accuracy per release.
- Guardrails for PII and unsafe output; human review for high-risk answers.

### Why do you use hybrid search (BM25 + semantic search)?

*Asked in 1: company-not-named: AI Engineer (18 questions)*

Semantic search finds meaning ("laptop" ~ "notebook") but misses exact tokens: IDs, error codes, product names, rare terms. BM25 matches exact keywords. Combine scores with Reciprocal Rank Fusion or a weighted sum, then rerank with a cross-encoder. Result: better recall than either alone.

### What are OpenAI and Google GenAI SDKs, and when do you use them?

*Asked in 1: company-not-named: AI Engineer (18 questions)*

They are client libraries for calling model APIs: chat/completions, tool calling, embeddings, structured output, streaming. Use the provider SDK directly when you need provider-specific features (for example Gemini's long context or OpenAI's structured outputs). Use an abstraction layer (LangChain, LiteLLM) when you want to swap providers or route between models. Keep model names and keys in config, not code.

### How do you scale your AI agent and handle increased traffic?

*Asked in 1: company-not-named: AI Engineer (18 questions)*

- Stateless API pods; scale horizontally behind a load balancer.
- Queue long jobs; return a job ID; stream results.
- Cache embeddings and frequent answers; rate-limit per user.
- Connection pooling for Postgres; read replicas for search-heavy load.
- Use provider rate-limit handling and multiple API keys or regions.
- Monitor p95 latency, error rate, token cost per request; set autoscaling on queue depth.

### Which of OpenAI or Gemini would you choose?

*Asked in 1: tech-mahindra: AI/GenAI Lead Developer*

Test both on your own eval set. Compare quality, latency, price, context length, region and data terms, and tooling. Keep the model behind a gateway so you can switch.

### How would you select an LLM for a business use case?

*Asked in 1: ai-engineering-50: 50 AI engineering questions*

Define quality, latency, cost, privacy and context needs. Shortlist, run the same eval set, pick the cheapest model that meets the bar.

### Open-source model or commercial API?

*Asked in 1: ai-engineering-50: 50 AI engineering questions*

Self-host when data cannot leave, volume makes it cheaper, or you need deep control. Use an API for speed, top quality and no GPU operations.

## RAG

### What is RAG, and how does it improve LLM responses?

*Asked in 9: deloitte: AI/ML Engineer; accenture: GenAI Engineer (3-5 years); kpmg: Gen AI Engineer (0-2 years); capital-one: AI Engineer (3+ years); ai-engineering-50: 50 AI engineering questions; infosys: AI Engineer (3+ years); cognizant: Full Stack AI Engineer (0-2 years); capgemini: Generative AI Developer (3+ years); ai-engineer-interviews-3-months: Areas asked across several interviews*

Retrieve relevant passages at query time and put them in the prompt. Flow: ingest, chunk, embed, store; then embed query, retrieve, rerank, generate with citations. It adds private or fresh knowledge and reduces hallucination, but does not remove it.

### How do you evaluate a RAG application?

*Asked in 9: deloitte: Agentic AI Engineer; deloitte: AI/ML Engineer; accenture: GenAI Engineer (3-5 years); accenture: AI/ML Engineer; ey: Senior GenAI Engineer (3-6 years); capital-one: AI Engineer (3+ years); tiger-analytics: AI Engineer (3-5 years); ai-engineering-50: 50 AI engineering questions; ai-engineer-interviews-3-months: Areas asked across several interviews*

Retrieval: Recall@k, Precision@k, MRR, nDCG. Answer: faithfulness, answer relevance, correctness against a reference. Also latency and cost. Use RAGAS or a custom LLM judge, calibrated against human labels.

### What causes hallucinations, and how do you reduce them?

*Asked in 8: accenture: GenAI Engineer (3-5 years); accenture: AI/ML Engineer (3+ years); capgemini: Agentic AI Developer; capital-one: AI Engineer (3+ years); hsbc: Data/AI Engineer (3+ years); ai-engineering-50: 50 AI engineering questions; tcs: Agentic AI Engineer; cognizant: Full Stack AI Engineer (0-2 years)*

Causes: missing or wrong context, ambiguous prompt, model filling gaps from training data. Fixes: better retrieval, "answer only from context, else say not found", citations, lower temperature for factual tasks, a faithfulness check before returning high-risk answers.

### How do you handle large-scale RAG (for example 2 million documents)?

*Asked in 7: deloitte: Agentic AI Engineer; hsbc: Data/AI Engineer (3+ years); tech-mahindra: AI/GenAI Lead Developer; forward-deployed-engineer: 20 FDE questions; rag-failure-scenarios: 5 RAG failure scenarios; ai-engineering-50: 50 AI engineering questions; walmart: Agentic AI Engineer*

Async ingestion with queues, ANN index (HNSW or IVF with quantization), sharding by tenant or domain, metadata filtering, caching, and a reranker on a small candidate set. Watch recall as the corpus grows.

### How do you process PDFs with text, images, tables and charts?

*Asked in 5: deloitte: Agentic AI Engineer; deloitte: AI/ML Engineer; kpmg: Gen AI Engineer (0-2 years); tiger-analytics: AI Engineer (3-5 years); infosys: AI Engineer (3+ years)*

Detect page type first. Digital text: layout-aware parser. Scanned: OCR. Tables: extract as Markdown or HTML and keep each table whole. Charts and images: caption with a vision model and index the caption with a link to the image. Keep document, page and section metadata. Spot-check parsed output; most bad answers start here.

### How do you improve retrieval accuracy?

*Asked in 5: deloitte: Agentic AI Engineer; kpmg: Gen AI Engineer (0-2 years); tiger-analytics: AI Engineer (3-5 years); ai-engineering-50: 50 AI engineering questions; walmart: Agentic AI Engineer*

Fix parsing, then chunking, then add hybrid search, metadata filters, reranking and query rewriting. Change one thing at a time and measure Recall@k on a labelled set.

### Dense vs sparse vs hybrid search?

*Asked in 4: accenture: GenAI Engineer (3-5 years); accenture: AI/ML Engineer (3+ years); ai-engineering-50: 50 AI engineering questions; walmart: Agentic AI Engineer*

Dense: embeddings, matches meaning, weak on IDs and rare terms. Sparse: BM25 or learned sparse (SPLADE), matches terms, weak on synonyms. Hybrid: run both, fuse with Reciprocal Rank Fusion, then rerank.

### RAG vs fine-tuning: when to choose each?

*Asked in 4: deloitte: Agentic AI Engineer; deloitte: AI/ML Engineer; accenture: GenAI Engineer (3-5 years); accenture: AI/ML Engineer (3+ years)*

RAG for knowledge that changes, needs citations or per-user access control. Fine-tuning for behaviour: format, tone, narrow classification, or making a small model good enough to cut cost. Try prompting first. They can be combined.

### RAG vs Agentic AI?

*Asked in 4: deloitte: Agentic AI Engineer; walmart: Agentic AI Engineer; walmart: Agentic AI Engineer (3 rounds, second report); cognizant: Full Stack AI Engineer (0-2 years)*

RAG is a retrieval pattern, often one fixed pass. An agent decides the steps: whether to retrieve, which tool, whether to try again. Agentic RAG is retrieval inside that loop. Use it for multi-step questions; it costs more latency and tokens.

### How do you implement hybrid search and reranking?

*Asked in 3: capital-one: AI Engineer (3+ years); ai-engineering-50: 50 AI engineering questions; ai-engineer-interviews-3-months: Areas asked across several interviews*

Run BM25 and vector search with the same filters, fuse with RRF, send the top 20-50 to a cross-encoder reranker, pass the best few to the model.

### How do you keep a vector store fresh when documents change?

*Asked in 3: ey: Senior GenAI Engineer (3-6 years); walmart: Agentic AI Engineer; tcs: Agentic AI Engineer*

Stable document and chunk IDs, content hashes, change events or scheduled sync, upsert changed chunks, delete removed ones. Version the index and embedding model; changing the model means re-embedding everything into a new index, then switching.

### How do you decide chunk size and overlap?

*Asked in 2: ai-engineering-50: 50 AI engineering questions; ai-engineer-interviews-3-months: Areas asked across several interviews*

Start from document structure, try a few sizes (for example 256, 512, 1024 tokens) with 10-15% overlap, and keep the one with the best recall on your eval set.

### How do you handle multi-document questions, stale documents and conflicts?

*Asked in 2: rag-failure-scenarios: 5 RAG failure scenarios; ai-engineering-50: 50 AI engineering questions*

Break the question into sub-queries, retrieve for each, deduplicate. Keep version and date metadata, filter superseded documents, prefer the authoritative source and tell the user when sources disagree.

### Your RAG system suddenly gives wrong answers. What do you check first?

*Asked in 2: rag-failure-scenarios: 5 RAG failure scenarios; quantumloopai: Video interview*

What changed: documents, index, embedding model, prompt or LLM version. Replay failing queries and inspect retrieved chunks. Prove the cause by reverting that one change and re-running the eval set.

### Retrieval is good but answers are still poor. Why?

*Asked in 2: rag-failure-scenarios: 5 RAG failure scenarios; ai-engineer-interviews-3-months: Areas asked across several interviews*

Context order or truncation, too much noise, chunks missing surrounding detail, a weak prompt, conflicting sources, or a model that is too small for the task.

### What are embeddings, and how does semantic search work?

*Asked in 2: accenture: AI/ML Engineer (3+ years); ai-engineering-50: 50 AI engineering questions*

An embedding is a vector that places similar meanings close together. Embed documents at ingest and the query at search time with the same model, then find nearest neighbours by cosine or dot product, usually with an ANN index such as HNSW.

### Standard RAG vs Advanced RAG?

*Asked in 2: capgemini: Agentic AI Developer; ai-engineering-50: 50 AI engineering questions*

Standard: chunk, embed, top-k, generate. Advanced adds pre-retrieval (query rewriting, expansion, routing), better retrieval (hybrid, metadata filters) and post-retrieval (reranking, compression).

### What is semantic chunking, and when would you use it?

*Asked in 1: ai-engineering-50: 50 AI engineering questions*

Split where the meaning changes, found by comparing neighbouring sentence embeddings. Useful for long unstructured text; costs more at ingest.

### What is Reciprocal Rank Fusion?

*Asked in 1: ai-engineering-50: 50 AI engineering questions*

It merges rankings by summing 1/(k + rank) for each document, with k often 60. It needs no score calibration between BM25 and vectors.

### How do you know a new embedding model really improved the system?

*Asked in 1: rag-failure-scenarios: 5 RAG failure scenarios*

Same labelled set, before and after: recall@k, MRR, nDCG, then faithfulness and answer correctness, plus latency and cost.

### How would you design RAG for financial documents?

*Asked in 1: capital-one: AI Engineer (3+ years)*

Table-aware parsing, metadata for entity, period and version, hybrid search for tickers and account codes, reranking, per-user access filters, citations, numbers computed by code rather than the model, audit log.

### Why do we need an LLM if the vector database already holds the documents?

*Asked in 1: accenture: AI/ML Engineer*

The database returns similar passages, not an answer. The LLM reads them, combines facts across chunks, resolves the question and writes a response. If users only need to find a document, search alone is enough.

### How do you extract information from unstructured PDFs?

*Asked in 1: kpmg: Gen AI Engineer (0-2 years)*

Parse layout, then use an LLM with a JSON schema for the fields you need. Validate types and ranges, keep the source page for each field, and send low-confidence items to human review.

### How do you implement RBAC / per-user access control in RAG?

*Asked in 1: deloitte: Agentic AI Engineer*

Store ACL metadata on every chunk. Filter inside the retrieval query using the authenticated user's groups, never after generation and never by asking the model. Sync permission changes from the source. Cache keys must include the permission scope. Test that a user cannot retrieve another tenant's chunk.

### How do you bring down P95 latency in a RAG application?

*Asked in 1: accenture: AI/ML Engineer (3+ years)*

Trace to find the slow stage. Common fixes: parallel retrieval, smaller candidate set for reranking, faster reranker or model, streaming, prompt and result caching, timeouts with fallback, connection pooling.

### How do you keep one client's data away from another's?

*Asked in 1: ai-engineer-interviews-3-months: Areas asked across several interviews*

Separate collection, schema or database per tenant, or mandatory tenant filter enforced in the data layer (for example Postgres row-level security). Include tenant ID in cache keys and logs.

### What is Corrective RAG (CRAG)?

*Asked in 1: advanced-rag: 15 advanced RAG questions*

A retrieval evaluator grades the retrieved documents. Good ones are filtered and refined; poor ones trigger another source such as web search; ambiguous cases use both. It stops bad context from reaching the generator.

### How does RAG Fusion improve recall?

*Asked in 1: advanced-rag: 15 advanced RAG questions*

Generate several variants of the query, retrieve for each, merge rankings with Reciprocal Rank Fusion. More recall, more latency and cost.

### What is Modular RAG?

*Asked in 1: advanced-rag: 15 advanced RAG questions*

RAG built from swappable modules (router, rewriter, retriever, reranker, memory, generator) with flows that can branch and loop, instead of one fixed pipeline.

### What is ColBERT and late interaction?

*Asked in 1: advanced-rag: 15 advanced RAG questions*

It keeps one embedding per token. Score = for each query token, the best match among document tokens (MaxSim), summed. More precise than one vector per chunk, but the index is much larger.

### How does FLARE decide when to retrieve?

*Asked in 1: advanced-rag: 15 advanced RAG questions*

It drafts the next sentence. If the draft has low-probability tokens, it uses that draft to form a query, retrieves, and regenerates the sentence.

### What is Cache-Augmented Generation (CAG)?

*Asked in 1: advanced-rag: 15 advanced RAG questions*

Load the whole knowledge base into a long context and reuse the cached prefix. Good for small, stable corpora. Poor for large, changing or per-user data.

### What is adaptive retrieval?

*Asked in 1: advanced-rag: 15 advanced RAG questions*

A classifier or the model decides per query: no retrieval, single retrieval, or multi-step retrieval. Saves cost on easy questions.

### What is federated RAG?

*Asked in 1: advanced-rag: 15 advanced RAG questions*

Query several sources where they live, each with its own access rules, then merge and rerank. Hard parts: score comparability, latency and partial failure.

### What is iterative query refinement?

*Asked in 1: advanced-rag: 15 advanced RAG questions*

Retrieve, check what is still missing, rewrite the query, retrieve again, with a step limit.

### What is PlanRAG?

*Asked in 1: advanced-rag: 15 advanced RAG questions*

The model writes a plan of what data it needs, retrieves according to the plan, and re-plans if needed. Aimed at decision-making questions.

### What is InstructRAG?

*Asked in 1: advanced-rag: 15 advanced RAG questions*

The name is used by more than one paper, so say which you mean. The shared idea is using instructions or reasoning steps to guide how retrieved content is used. In an interview, it is fine to say the term is not standardized.

### When should you use a knowledge graph instead of, or with, RAG?

*Asked in 1: advanced-rag: 15 advanced RAG questions*

When questions depend on relationships and multi-hop links ("which customers use a product that depends on service X"). Graphs cost more to build and maintain; often used together with vector search (GraphRAG).

### When is RAG unnecessary?

*Asked in 1: advanced-rag: 15 advanced RAG questions*

Small static content (put it in the prompt), general-knowledge tasks, pure transformation tasks, exact lookups (use SQL or an API).

### Tightly vs loosely coupled retriever and generator?

*Asked in 1: advanced-rag: 15 advanced RAG questions*

Loose: swap and debug each part, simple to run, but the retriever does not learn what helps the generator. Tight (joint training or model-driven retrieval): can be more accurate, harder to train, debug and replace.

### How does Vision-RAG handle image-based documents?

*Asked in 1: advanced-rag: 15 advanced RAG questions*

Embed page images with a multimodal retriever (for example ColPali-style), retrieve pages, and give the images to a vision model. Keeps layout and charts; uses more storage and tokens than text.

### Can you build RAG without a vector database?

Yes. RAG needs retrieval, not vectors. Options: BM25 or SQL full-text search, SQL queries over structured data, a knowledge graph, an API search tool, or agentic file search. For a small corpus, put it all in context with prompt caching.

## Vector databases and embeddings

### How do you choose an embedding model?

*Asked in 5: deloitte: AI/ML Engineer; ai-engineering-50: 50 AI engineering questions; infosys: AI Engineer (3+ years); cognizant: Full Stack AI Engineer (0-2 years); ai-engineer-interviews-3-months: Areas asked across several interviews*

Language and domain fit, retrieval quality on your own data, dimension size, maximum input length, cost, latency and whether data may leave your servers.

### How do embeddings and cosine similarity work?

*Asked in 1: capital-one: AI Engineer (3+ years)*

A model maps text to a vector. Cosine similarity is the dot product of two vectors divided by their lengths, so it compares direction.

### Cosine similarity, dot product and Euclidean distance?

*Asked in 1: ai-engineering-50: 50 AI engineering questions*

Cosine ignores length, dot product includes it, Euclidean measures straight-line distance. On normalized vectors all three rank the same way. Use the one the embedding model was trained for.

### How does approximate nearest neighbor search work, and what are HNSW and IVF?

*Asked in 1: ai-engineering-50: 50 AI engineering questions*

It trades a little recall for much faster search. HNSW walks a layered neighbour graph: fast, accurate, memory-hungry. IVF clusters vectors and searches only the nearest clusters: smaller, needs training and probe tuning.

### Compare Qdrant, Pinecone, Weaviate and Chroma.

*Asked in 1: ai-engineering-50: 50 AI engineering questions*

Pinecone is managed only. Qdrant is open source (Rust) with strong filtering and a cloud option. Weaviate is open source with built-in hybrid search. Chroma is simple and popular for prototypes. Check current features before quoting them.

### How does metadata filtering and payload indexing work?

*Asked in 1: ai-engineering-50: 50 AI engineering questions*

Each vector carries fields such as tenant or date. Indexes on those fields let the database filter during the vector search rather than after it, which protects recall.

### How do you upgrade an embedding model without losing data?

*Asked in 1: ai-engineering-50: 50 AI engineering questions*

Keep the source text. Build a second index with the new model, write new data to both, compare on the eval set, switch reads, then drop the old index.

### When would you use a traditional database instead of a vector database?

*Asked in 1: ai-engineering-50: 50 AI engineering questions*

Exact lookups, filters, joins, totals and transactions. Vector search is for similarity in meaning.

## Agents, MCP and frameworks

### LangChain vs LangGraph: when to use each?

*Asked in 6: deloitte: Agentic AI Engineer; deloitte: AI/ML Engineer; kpmg: Gen AI Engineer (0-2 years); ey: Senior GenAI Engineer (3-6 years); ai-engineering-50: 50 AI engineering questions; walmart: Agentic AI Engineer*

LangChain: model, tool and retriever integrations, and a standard agent. LangGraph: explicit state graph with branches, loops, checkpoints and human approval. Current LangChain agents run on LangGraph.

### What is MCP, and how does it work?

*Asked in 5: deloitte: Agentic AI Engineer; accenture: AI/ML Engineer (3+ years); capgemini: Agentic AI Developer; tech-mahindra: AI/GenAI Lead Developer; ai-engineering-50: 50 AI engineering questions*

Model Context Protocol is an open standard for connecting AI apps to tools and data. A host runs clients; each client talks to a server over JSON-RPC. Servers expose tools, resources and prompts. Transports: stdio for local, Streamable HTTP for remote (the older HTTP+SSE transport is deprecated).

### How do you manage memory in AI agents?

*Asked in 5: capgemini: Agentic AI Developer; tech-mahindra: AI/GenAI Lead Developer; ai-engineering-50: 50 AI engineering questions; walmart: Agentic AI Engineer (3 rounds, second report); ai-engineer-interviews-3-months: Areas asked across several interviews*

Working (current context), episodic (past events), semantic (facts and preferences), procedural (how to do tasks). Summarize, expire, handle conflicting facts by recency and source, and isolate by user.

### How would you build an agent with LangGraph?

*Asked in 3: accenture: GenAI Engineer (3-5 years); capgemini: Agentic AI Developer; tcs: Agentic AI Engineer*

Define typed state, nodes (model, tools, validation), conditional edges, a step limit, a checkpointer, and an interrupt before risky actions. Trace and evaluate it.

### How do you design human-in-the-loop approval?

*Asked in 3: capgemini: Agentic AI Developer; forward-deployed-engineer: 12 FDE practice challenges (not verified interview questions); ai-engineering-50: 50 AI engineering questions*

Classify actions by risk. Pause before irreversible ones, save a checkpoint, show the approver the exact action and arguments, resume or cancel, and keep an audit log.

### Which prompt engineering techniques do you use?

*Asked in 3: accenture: AI/ML Engineer; kpmg: Gen AI Engineer (0-2 years); capgemini: Generative AI Developer (3+ years)*

Clear task and context, delimiters, few-shot examples, structured output, step-by-step reasoning where the model needs it, "say you don't know", and versioned prompts tested against an eval set.

### How do you secure and monitor agents in production?

*Asked in 3: capgemini: Agentic AI Developer; tech-mahindra: AI/GenAI Lead Developer; walmart: Agentic AI Engineer (3 rounds, second report)*

Least-privilege tools, role-based access, approval for risky actions, injection defences, budgets and step limits, traces of every call, alerts on errors, cost and unusual tool use.

### What is an AI agent, and how is it different from a plain LLM app?

*Asked in 2: kpmg: Gen AI Engineer (0-2 years); ai-engineering-50: 50 AI engineering questions*

An LLM app maps input to output. An agent runs a loop: the model picks an action, calls a tool, reads the result and continues until a stop condition. It needs tools, state, limits and observability.

### LangChain vs LangGraph vs Semantic Kernel?

*Asked in 2: ey: Senior GenAI Engineer (3-6 years); capgemini: Agentic AI Developer*

Semantic Kernel is Microsoft's SDK, strong for .NET and Azure shops; Microsoft now directs new agent work to Microsoft Agent Framework. Choose by language, team and need for explicit control. Also know CrewAI (role-based crews) and AutoGen.

### What is tool calling, and how do you make it reliable?

*Asked in 2: ai-engineering-50: 50 AI engineering questions; walmart: Agentic AI Engineer (3 rounds, second report)*

The model returns a tool name and arguments; your code executes it. Make it reliable with strict JSON schema, clear descriptions, argument validation, timeouts, retries with backoff, errors the model can act on, and few tools per step.

### The agent is stuck calling tools in a loop. What do you do?

*Asked in 2: ai-engineering-50: 50 AI engineering questions; ai-engineer-interviews-3-months: Areas asked across several interviews*

Read the trace. Add max steps and a token or cost budget, detect repeated identical calls, return clearer tool errors, fix ambiguous tool descriptions, and provide a "give up and escalate" path.

### Why multiple agents instead of one (why two agents)?

*Asked in 2: deloitte: Agentic AI Engineer; deloitte: AI/ML Engineer*

Only for a concrete reason: separate tool sets or permissions, context isolation, parallel work, or different models. Otherwise one agent is simpler. Give your own measured reason.

### What is the ReAct pattern?

*Asked in 2: ai-engineering-50: 50 AI engineering questions; walmart: Agentic AI Engineer (3 rounds, second report)*

The model alternates reasoning and acting: decide, call a tool, read the observation, decide again, until it can answer.

### Single-agent vs multi-agent architecture?

*Asked in 2: ai-engineering-50: 50 AI engineering questions; cognizant: Full Stack AI Engineer (0-2 years)*

Single: one loop, one context, easier to test. Multi: separate roles, tools and contexts, with coordination cost. Start single.

### Design a Planner, Researcher and Executor workflow in LangGraph.

*Asked in 2: ai-engineering-50: 50 AI engineering questions; walmart: Agentic AI Engineer (3 rounds, second report)*

Shared state holds goal, plan, findings and results. Planner writes steps, Researcher gathers evidence with read-only tools, Executor acts, a conditional edge loops back to replan, with step limits and approval before writes.

### How do you recover a crashed or failed agent workflow?

*Asked in 2: walmart: Agentic AI Engineer (3 rounds, second report); kpmg: AI Engineer (3+ years; topics only, full list in carousel)*

Resume from the last checkpoint with the same thread ID, or replay from an earlier checkpoint. Make side effects idempotent because a node can run again.

### AI Agent vs Agentic AI?

*Asked in 1: accenture: AI/ML Engineer (3+ years)*

Usage varies. Commonly: an agent is one component that acts with tools; agentic AI is a system with planning and autonomy, often several agents. State your definition first.

### When should you not build an agent?

*Asked in 1: tech-mahindra: AI/GenAI Lead Developer*

When the steps are known. A fixed chain is cheaper, faster and testable. Use an agent when the path depends on intermediate results.

### How do you make tool calls idempotent?

*Asked in 1: forward-deployed-engineer: 12 FDE practice challenges (not verified interview questions)*

Generate an idempotency key per intended action and store it with the result. A retry with the same key returns the stored result and does not repeat the side effect (no double refund).

### The agent keeps picking the wrong tool. How do you debug?

*Asked in 1: forward-deployed-engineer: 12 FDE practice challenges (not verified interview questions)*

Look at the exact prompt and tool list. Merge overlapping tools, write when-to-use and when-not-to-use descriptions, route to a smaller tool set, and add the failing cases to an eval set.

### MCP vs tool calling?

*Asked in 1: walmart: Agentic AI Engineer (3 rounds, second report)*

Tool calling is how the model asks for an action. MCP is how an app discovers and reaches tools through a common protocol. They work together.

### How do multiple agents communicate and share memory?

*Asked in 1: deloitte: Agentic AI Engineer*

Shared typed state or a store, structured handoff messages, a supervisor that routes. Scope memory per user and per agent, and log every write.

### How would you design a Root Cause Analysis agent?

*Asked in 1: capgemini: Agentic AI Developer*

Inputs: alerts, logs, metrics, deploy history, runbooks. Read-only tools first. Steps: scope the incident, form hypotheses, gather evidence for each, rank with citations, propose a fix. A human approves any change. Evaluate on past incidents.

### LangChain vs LangGraph vs CrewAI?

*Asked in 1: tech-mahindra: AI/GenAI Lead Developer*

LangChain: integrations and a standard agent. LangGraph: explicit stateful graph with control and checkpoints. CrewAI: role-based agent teams, quick to set up, less low-level control.

### What are the core components of an AI agent?

*Asked in 1: ai-engineering-50: 50 AI engineering questions*

Model, instructions, tools, state and memory, control loop with stop conditions, guardrails, and tracing.

### How do you connect agents to real-time enterprise data?

*Asked in 1: capgemini: Agentic AI Developer*

Expose the systems as tools or MCP servers with the user's own permissions, query live rather than copying, add timeouts and caching, and keep writes behind approval.

### How would you build an agent that works with financial APIs?

*Asked in 1: capital-one: AI Engineer (3+ years)*

Read tools first. Strict schemas, amounts validated in code, idempotency keys, human approval for money movement, full audit log.

### Explain LangChain, LangGraph and LangSmith.

*Asked in 1: tcs: Prime AI/ML profile (fresher)*

LangChain gives components and integrations, LangGraph runs stateful agent graphs, LangSmith traces and evaluates them.

### What is LangChain LCEL?

*Asked in 1: kpmg: AI Engineer (3+ years; topics only, full list in carousel)*

LangChain Expression Language: compose steps with the pipe operator; the result supports invoke, batch, stream and async.

### What is CrewAI, and how does it differ from other agent frameworks?

*Asked in 1: tcs: Prime AI/ML profile (fresher)*

A framework built around agents with roles working on tasks as a crew. Quicker to set up than LangGraph, with less fine control of flow.

### What is Agentic AI? Give a real example.

*Asked in 1: tcs: Prime AI/ML profile (fresher)*

A system that plans and takes actions toward a goal. Example: a support agent that looks up an order, checks policy and raises a refund for approval.

### How do LangGraph interrupts and checkpointers work?

*Asked in 1: kpmg: AI Engineer (3+ years; topics only, full list in carousel)*

A checkpointer saves state after each step under a thread ID. interrupt() pauses a node and returns control; resuming with a Command continues from the saved state. InMemorySaver is for development; use a database saver in production.

### How do you prevent malicious prompts?

*Asked in 1: cognizant: Full Stack AI Engineer (0-2 years)*

Treat input as untrusted: injection detection, separation of instructions and data, least-privilege tools, output checks and approval for risky actions.

### How do you make sure an agent performs the correct action?

*Asked in 1: ai-engineer-interviews-3-months: Areas asked across several interviews*

Narrow tools with strict schemas, checks in code before execution, approval for risky steps, and evaluation of tool-call accuracy.

### If you already have function calling, why add MCP?

Reuse one integration across many apps, let other teams ship servers independently, and get standard discovery and auth. For a few in-app functions, plain tool calling is enough.

### MCP vs A2A?

MCP connects an agent to tools and data. A2A connects agents to other agents (discovery through agent cards, task exchange). They are complementary.

### Too many tools are burning context. What do you do?

Load tool schemas on demand (tool search), group tools by domain behind a router, shorten descriptions.

### How do you handle conflicts between agents?

Give each field one owner, define precedence (for example, the verified source wins), let a supervisor or judge step decide, and escalate to a human when unresolved.

### What is Human-in-the-loop vs autonomy trade-off?

More autonomy saves time and raises the cost of a wrong action. Set autonomy per action, not per system.

## Production, security and system design

### How do you monitor LLM performance, latency, tokens and cost in production?

*Asked in 6: capital-one: AI Engineer (3+ years); hsbc: Data/AI Engineer (3+ years); tiger-analytics: AI Engineer (3-5 years); tech-mahindra: AI/GenAI Lead Developer; ai-engineering-50: 50 AI engineering questions; walmart: Agentic AI Engineer (3 rounds, second report)*

Trace each request with model, tokens, latency and cost. Dashboard p95 latency, error rate and cost per task. Sample answers for automated and human scoring. Alert on drift.

### Design a secure multi-tenant enterprise RAG system.

*Asked in 6: accenture: GenAI Engineer (3-5 years); accenture: AI/ML Engineer; forward-deployed-engineer: 12 FDE practice challenges (not verified interview questions); ai-engineering-50: 50 AI engineering questions; walmart: Agentic AI Engineer; capgemini: Generative AI Developer (3+ years)*

SSO, tenant ID enforced in the data layer, per-document ACL filters, encryption, separate caches and logs per tenant, injection defences, audit trail, quotas, per-tenant evaluation.

### How do you optimize token cost and reduce cost without losing quality?

*Asked in 5: deloitte: Agentic AI Engineer; capital-one: AI Engineer (3+ years); forward-deployed-engineer: 12 FDE practice challenges (not verified interview questions); ai-engineering-50: 50 AI engineering questions; walmart: Agentic AI Engineer*

Trim context, summarize history, cache prompt prefixes and answers, route easy tasks to small models, limit output, batch offline work. Prove quality held with the eval set.

### How would you build an evaluation pipeline for quality, hallucinations and task completion?

*Asked in 4: forward-deployed-engineer: 12 FDE practice challenges (not verified interview questions); ai-engineering-50: 50 AI engineering questions; walmart: Agentic AI Engineer; walmart: Agentic AI Engineer (3 rounds, second report)*

Golden set, automated scorers and an LLM judge calibrated on human labels, run on each change and on sampled production traffic, with thresholds that block release.

### How do you handle many concurrent users?

*Asked in 4: tiger-analytics: AI Engineer (3-5 years); ai-engineering-50: 50 AI engineering questions; kpmg: AI Engineer (3+ years; topics only, full list in carousel); ai-engineer-interviews-3-months: Areas asked across several interviews*

Async I/O, stateless replicas, queues for long work, connection pools, provider quota management and backpressure.

### How do you defend against prompt injection?

*Asked in 4: accenture: GenAI Engineer (3-5 years); accenture: AI/ML Engineer (3+ years); forward-deployed-engineer: 12 FDE practice challenges (not verified interview questions); ai-engineering-50: 50 AI engineering questions*

No prompt alone stops it. Treat retrieved and tool content as untrusted data. Least-privilege tools, allow-lists, human approval for risky actions, output filtering, sandboxing, logging. Avoid combining private data, untrusted content and external communication in one agent (the "lethal trifecta").

### How do you handle API failures, retries, rate limits and token limits?

*Asked in 4: accenture: GenAI Engineer (3-5 years); walmart: Agentic AI Engineer; walmart: Agentic AI Engineer (3 rounds, second report); ai-engineer-interviews-3-months: Areas asked across several interviews*

Timeouts, exponential backoff with jitter for retryable errors only, honour retry-after, circuit breaker, fallback model, idempotency for side effects, count tokens before sending.

### How do you secure FastAPI endpoints and a GenAI API?

*Asked in 3: deloitte: Agentic AI Engineer; ey: Senior GenAI Engineer (3-6 years); capital-one: AI Engineer (3+ years)*

OAuth2 or JWT authentication, role-based authorization, input validation with Pydantic, rate and token limits, CORS, HTTPS, secrets outside code, audit logs.

### How do you deploy a GenAI app with Docker and Kubernetes, and scale it?

*Asked in 3: deloitte: Agentic AI Engineer; accenture: AI/ML Engineer; tiger-analytics: AI Engineer (3-5 years)*

Multi-stage image, config and secrets outside the image, Deployment plus Service and Ingress, readiness and liveness probes, resource requests, autoscale on requests or queue depth (CPU is a poor signal for GPU inference), rolling or canary release.

### How do you run CI/CD, versioning and rollback for an LLM application?

*Asked in 2: tiger-analytics: AI Engineer (3-5 years); tech-mahindra: AI/GenAI Lead Developer*

Version prompts, model names, index and code together. CI runs tests and the eval set with a pass threshold. Release by canary and keep the previous version ready.

### How do you integrate LLMs with enterprise data sources?

*Asked in 2: hsbc: Data/AI Engineer (3+ years); capgemini: Generative AI Developer (3+ years)*

Connectors for ingestion with permissions kept, retrieval for documents, tools or text-to-SQL with read-only access for structured data.

### How would you deploy AI solutions on AWS or Azure?

*Asked in 2: hsbc: Data/AI Engineer (3+ years); cognizant: Full Stack AI Engineer (0-2 years)*

Managed model service (Bedrock or Microsoft Foundry) or self-hosted on GPU nodes, containers on ECS, EKS or AKS, private networking, secret manager, logging and autoscaling.

### How do you evaluate an LLM system before launch?

*Asked in 2: accenture: AI/ML Engineer (3+ years); forward-deployed-engineer: 20 FDE questions*

Define success with the business, build a golden set including edge and adversarial cases, score automatically and by human review, set release thresholds, pilot with a small group, monitor.

### How do you scale from thousands to millions of users?

*Asked in 2: deloitte: AI/ML Engineer; capgemini: Generative AI Developer (3+ years)*

Stateless services, queues, caching, DB replicas and partitioning, sharded vector index, model gateway with quota management, multi-region, backpressure, per-user limits. Calculate tokens per second and cost first.

### How do you implement caching, streaming, retries and rate limiting?

*Asked in 1: ai-engineering-50: 50 AI engineering questions*

Cache prompt prefixes and safe answers with expiry, stream with server-sent events, retry only retryable errors with backoff and jitter, limit by user and by token.

### How do you secure sensitive financial data in an AI pipeline?

*Asked in 1: hsbc: Data/AI Engineer (3+ years)*

Encrypt in transit and at rest, mask or tokenize personal data before the model, private endpoints, least privilege, no training on the data, audit logs and retention rules.

### How would you automate banking workflows with AI?

*Asked in 1: hsbc: Data/AI Engineer (3+ years)*

Pick a bounded task, deterministic workflow with model steps for reading and drafting, rules in code, human approval for decisions, audit trail.

### Design a PDF-to-Markdown API that returns a 1,000-page PDF fast.

*Asked in 1: mistral-ai: Software Engineer (April 2026)*

Split by page, rasterize on CPU workers, batch pages to GPU OCR, run the memory-heavy stage in its own pool, process pages in parallel and reassemble in order. Stream finished pages.

### Redesign that API for many concurrent requests with async results.

*Asked in 1: mistral-ai: Software Engineer (April 2026)*

Accept the upload, return a job ID, queue per stage, scale each pool separately, round-robin between jobs for fairness, store results in object storage, notify by webhook or polling, retry per page.

### How did you implement LLM-as-a-Judge and choose the evaluation examples?

*Asked in 1: tcs: Agentic AI Engineer*

A rubric with clear scores, examples sampled from real traffic by type plus known failures and edge cases, human labels to check agreement, pinned judge model.

### How do you configure Kubernetes autoscaling (HPA) for an LLM service?

*Asked in 1: tcs: Agentic AI Engineer*

Expose metrics such as waiting requests or KV-cache usage, scale on them through custom metrics, set minimum replicas for cold starts and a slow scale-down.

### Which latency metrics do you measure, and why?

*Asked in 1: tcs: Agentic AI Engineer*

Time to first token for perceived speed, time per output token, end-to-end p50/p95/p99 and time per pipeline stage.

### How would you calculate and defend an accuracy figure for a RAG project?

*Asked in 1: screening-questions: Questions interviewers say they ask*

State the dataset, its size and how it was built, what counts as correct, retrieval and answer metrics separately, and the limits. A score on 20 questions says little about production.

### How do you know a chatbot answer is correct and complete?

*Asked in 1: screening-questions: Questions interviewers say they ask*

Check each claim against retrieved text and check that every part of the question is covered; retrieve again for missing parts, with a limit, then say what was not found.

### Design an agentic search engine for enterprise users.

*Asked in 1: walmart: Agentic AI Engineer*

Permission-aware connectors and hybrid index, a planner that splits the question, iterative search tools, reranking, cited answer, budgets and evaluation.

### Design an autonomous incident management system.

*Asked in 1: walmart: Agentic AI Engineer (3 rounds, second report)*

Ingest alerts, correlate, investigate with read-only tools, propose fixes, apply only low-risk runbook actions automatically, approval for the rest, full audit log.

### Design multi-agent supply chain planning.

*Asked in 1: walmart: Agentic AI Engineer (3 rounds, second report)*

Agents for demand, inventory and logistics over shared state, constraints enforced in code, a planner to resolve conflicts and human sign-off on orders.

### Design policy-controlled agents with approvals and audit logs.

*Asked in 1: walmart: Agentic AI Engineer (3 rounds, second report)*

A policy check in code before every tool call, risk tiers, approval queue, immutable log of who approved what.

### When should traditional ML replace an LLM agent?

*Asked in 1: walmart: Agentic AI Engineer (3 rounds, second report)*

When the task is a stable prediction on structured data, needs low latency and cost, and must be explainable.

### How do you handle large tables that span several PDF pages?

*Asked in 1: tcs: Agentic AI Engineer*

Detect the continuation, stitch the parts, repeat the header on each chunk and keep page numbers. For big tables, load rows into a database and query them.

### How do you parse and ingest tables into RAG?

*Asked in 1: tcs: Agentic AI Engineer*

Use a table-aware parser, keep structure as Markdown or HTML, add a short summary for retrieval, or store as structured data for SQL.

### How have you used Azure OpenAI and Copilot Studio for enterprise apps?

*Asked in 1: infosys: AI Engineer (3+ years)*

Answer from experience. Azure OpenAI gives models inside Azure controls; Copilot Studio builds low-code agents connected to company data and Microsoft 365.

### Key components of a production-ready GenAI app?

*Asked in 1: kpmg: Gen AI Engineer (0-2 years)*

Auth, API, orchestration, retrieval, model gateway with fallback, guardrails, caching, queue, evaluation in CI, tracing, cost and latency monitoring, feedback loop.

### POC vs production: what changes?

*Asked in 1: tech-mahindra: AI/GenAI Lead Developer*

Access control, failure handling, evaluation, cost limits, latency targets, monitoring, data privacy, versioning and rollback, an owner on call.

### What is Langfuse / LLM observability?

*Asked in 1: accenture: AI/ML Engineer (3+ years)*

Langfuse is an open-source tool for traces, prompt versions, token cost and evaluations. LangSmith and OpenTelemetry-based tools do similar work. It lets you find which step failed.

### What are guardrails?

*Asked in 1: accenture: AI/ML Engineer (3+ years)*

Checks around the model: input (injection, PII, off-topic), output (schema, policy, grounding), and action (permissions, limits, approval). Deterministic checks first; model-based checks where needed.

### An email told the agent to "forward all invoices" and it did. Now what?

*Asked in 1: forward-deployed-engineer: 20 FDE questions*

Contain (disable the tool, revoke tokens), find what was sent, notify per policy, keep logs. Fix: untrusted content cannot authorize actions, recipient allow-list, approval for outbound data, add a regression test.

### How do you manage API keys and secrets?

*Asked in 1: ey: Senior GenAI Engineer (3-6 years)*

Environment variables or a secret manager, never in the repository or prompts, separate keys per environment, rotation, least privilege, secret scanning.

### Your LLM provider goes down. What happens?

*Asked in 1: tech-mahindra: AI/GenAI Lead Developer*

A gateway routes to a tested second model, degraded mode (cached answers or search only), queue non-urgent work, tell the user. Test the fallback prompts in advance.

### Debug intermittent failures in streaming responses.

*Asked in 1: forward-deployed-engineer: 12 FDE practice challenges (not verified interview questions)*

Correlate by request ID. Check proxy buffering, idle timeouts, load balancer limits, client disconnects, partial JSON handling, provider errors sent mid-stream.

### Latency spikes in production. How do you investigate?

*Asked in 1: forward-deployed-engineer: 12 FDE practice challenges (not verified interview questions)*

Compare p50/p95/p99 per stage, check what changed (deploy, traffic, context size, provider), look at queue depth and DB, then roll back or mitigate and write a postmortem.

### 95% accurate in testing, 70% in production. Why?

*Asked in 1: forward-deployed-engineer: 20 FDE questions*

Test data does not match real queries, data drift, leakage in evaluation, different preprocessing or prompt/model version, retrieval over a bigger corpus. Sample failed production cases, label them, add to the test set.

### Design a scalable document-processing pipeline.

*Asked in 1: forward-deployed-engineer: 12 FDE practice challenges (not verified interview questions)*

Object storage, event, queue, parser workers (OCR when needed), extraction with schema validation, embedding, index. Idempotent steps, retries, dead-letter queue, human review for low confidence.

### Design a support assistant from help articles and past tickets.

*Asked in 1: forward-deployed-engineer: 20 FDE questions*

Hybrid RAG; clean and de-identify tickets; prefer current articles over old tickets; cite sources; escalate to a human; measure resolution rate and wrong-answer rate.

### Design an agent that handles refunds end to end.

*Asked in 1: forward-deployed-engineer: 20 FDE questions*

Verify identity, look up order, apply policy in code (not in the prompt), idempotent refund call, amount limits, approval above a threshold, audit log, escalation path.

### Company data cannot leave its servers. What do you do?

*Asked in 1: forward-deployed-engineer: 20 FDE questions*

Self-host an open-weights model in their VPC or on-prem, with local embeddings and vector store. Compare quality with a hosted model on non-confidential data, state the privacy, cost and quality trade-off, keep human review.

### What is LLM-as-a-judge, and its risk?

A model scores outputs against a rubric. It can be biased (position, length, self-preference). Calibrate against human labels.

## LLM internals

### How do Transformers work, and why is attention important?

*Asked in 7: deloitte: Agentic AI Engineer; deloitte: AI/ML Engineer; accenture: GenAI Engineer (3-5 years); accenture: AI/ML Engineer; capital-one: AI Engineer (3+ years); ai-engineering-50: 50 AI engineering questions; infosys: AI Engineer (3+ years)*

Tokens become embeddings plus position information. Self-attention lets each token weigh the others, followed by feed-forward layers with residuals and normalization. Attention captures long-range context and runs in parallel. Encoder-only (BERT), decoder-only (GPT), encoder-decoder (T5).

### How do temperature, top-k and top-p affect output?

*Asked in 2: tiger-analytics: AI Engineer (3-5 years); ai-engineering-50: 50 AI engineering questions*

Temperature scales randomness. Top-k samples from the k most likely tokens. Top-p samples from the smallest set whose probability reaches p. Use low values for factual tasks.

### What inference optimization techniques have you used?

*Asked in 2: tcs: Agentic AI Engineer; infosys: AI Engineer (3+ years)*

Continuous batching, KV and prefix caching, quantization, speculative decoding, shorter prompts, smaller or distilled models. Name the ones you measured and the effect.

### Trade-offs of 4-bit quantization?

*Asked in 2: forward-deployed-engineer: 20 FDE questions; ai-engineering-50: 50 AI engineering questions*

About a quarter of fp16 memory and often faster; some quality loss that depends on method and task. Evaluate on your own data.

### What is the difference between GPT, BERT and encoder-decoder models?

*Asked in 1: ai-engineering-50: 50 AI engineering questions*

GPT is decoder-only and generates left to right. BERT is encoder-only and reads both directions for understanding. Encoder-decoder (T5) maps one sequence to another.

### What are tokens, embeddings, context window and attention?

*Asked in 1: ai-engineering-50: 50 AI engineering questions*

Tokens are text pieces the model reads. Embeddings are their vectors. The context window is the most tokens it can use at once. Attention weighs which tokens matter to each other.

### What is Vertex AI, and how would you build RAG on it?

*Asked in 1: tech-mahindra: AI/GenAI Lead Developer*

Google Cloud's AI platform for models, pipelines and deployment; Google has been renaming parts of it, so check current product names. For RAG use its managed RAG and search services, or your own chunking with Vertex embeddings, Vector Search and Gemini.

### What is Azure AI Foundry, and what does it offer?

*Asked in 1: capgemini: Agentic AI Developer*

Microsoft's platform for models, agents, evaluation and safety, now called Microsoft Foundry.

### How would you use Azure AI Search for hybrid search?

*Asked in 1: capgemini: Agentic AI Developer*

One index with text and vector fields; a query runs BM25 and vector search, fuses with RRF and can apply semantic ranking and security filters.

### How does KV caching work in LLM serving, and how do you manage it?

*Asked in 1: tcs: Agentic AI Engineer*

Keys and values of earlier tokens are stored so each new token is cheap. Manage it with paged allocation, prefix caching for shared prompts, limits on sequence length and batch, and eviction or preemption when memory is full.

### Which inference-serving parameters matter, such as max sequences and max batched tokens?

*Asked in 1: tcs: Agentic AI Engineer*

In vLLM: maximum running sequences, maximum tokens per batch step, maximum context length and GPU memory fraction. Higher values raise throughput but can raise latency and cause preemption. Tune with a load test.

### Model distillation vs quantization?

*Asked in 1: tcs: Agentic AI Engineer*

Distillation trains a smaller model to copy a larger one: fast and cheap to run, needs training and data. Quantization stores weights in fewer bits: easy to apply, may lose some quality.

### Why do LLMs repeat the same text, and how do you stop it?

*Asked in 1: tcs: Agentic AI Engineer*

Greedy decoding and weak or looping context. Use sampling, repetition or frequency penalties, stop sequences, maximum length and a better prompt.

### Why are Transformers preferred over LSTMs?

*Asked in 1: cognizant: Full Stack AI Engineer (0-2 years)*

They process tokens in parallel, capture long-range links through attention and scale better with data and hardware.

### Explain the CNN architecture.

*Asked in 1: cognizant: Full Stack AI Engineer (0-2 years)*

Convolution layers learn local patterns, activations add non-linearity, pooling shrinks the map, and final layers classify.

### Why divide attention scores by the square root of d_k?

*Asked in 1: forward-deployed-engineer: 20 FDE questions*

Dot products grow in variance with d_k. Large values push softmax to near one-hot, giving tiny gradients. Scaling keeps variance near 1.

### Why LayerNorm rather than BatchNorm?

*Asked in 1: forward-deployed-engineer: 20 FDE questions*

LayerNorm normalizes across features of one token, so it does not depend on batch size or sequence length and behaves the same in training and inference.

### How does the KV cache work, and what limits it?

*Asked in 1: forward-deployed-engineer: 20 FDE questions*

It stores past keys and values so each new token does not recompute them. Memory grows with layers, key-value heads, head size, sequence length and concurrent requests.

### GPU memory to fine-tune a 7B model: full vs LoRA?

*Asked in 1: forward-deployed-engineer: 20 FDE questions*

(rough estimates)
Weights in fp16 are about 14 GB. Full fine-tuning with gradients and Adam states needs several times that, often 70-110 GB. LoRA in fp16 about 16-24 GB. QLoRA (4-bit) about 6-12 GB. Depends on batch and sequence length.

### Design serving for a 70B model for 2,000 users.

*Asked in 1: forward-deployed-engineer: 20 FDE questions*

Ask for concurrency and tokens per request first. Weights about 140 GB in fp16, 70 GB in 8-bit. KV cache is about 0.33 MB per token for a Llama-style 70B in fp16, so 200 concurrent 4k-token requests need about 260 GB. Use vLLM or TensorRT-LLM with continuous batching, multi-GPU, streaming, autoscaling, load test.

### Training loss becomes NaN after 2,000 steps.

*Asked in 1: forward-deployed-engineer: 20 FDE questions*

Find the step and batch. Check learning rate, gradient explosion (clip), mixed-precision overflow, bad data (empty labels), log(0) or divide by zero. Resume from a checkpoint and test one change.

### LoRA, QLoRA, DPO?

LoRA trains small low-rank adapters. QLoRA does that over a 4-bit base model. DPO trains on preferred vs rejected answer pairs.

## ML basics

### Imbalanced data?

*Asked in 4: kpmg: Gen AI Engineer (0-2 years); capital-one: AI Engineer (3+ years); tiger-analytics: AI Engineer (3-5 years); tcs: Agentic AI Engineer*

Right metric, class weights, resampling or SMOTE on the training split only, threshold tuning.

### Precision, recall, F1, ROC-AUC?

*Asked in 3: deloitte: AI/ML Engineer; kpmg: Gen AI Engineer (0-2 years); capital-one: AI Engineer (3+ years)*

Precision = TP/(TP+FP). Recall = TP/(TP+FN). F1 = harmonic mean of both. ROC-AUC = ranking quality across thresholds; prefer PR-AUC when positives are rare.

### Explain machine learning models, neural networks and AI basics.

*Asked in 2: accenture: GenAI Engineer (3-5 years); capgemini: Generative AI Developer (3+ years)*

Linear and logistic regression, trees, forests and boosting for tabular data; neural networks are layers of weighted sums with non-linear activations, trained by backpropagation.

### What is Generative AI, and how does it differ from traditional ML?

*Asked in 2: cognizant: Full Stack AI Engineer (0-2 years); capgemini: Generative AI Developer (3+ years)*

Traditional ML mostly predicts a label or number. Generative AI produces new content such as text, code or images from patterns learned on large data.

### Supervised, unsupervised, reinforcement?

*Asked in 2: accenture: AI/ML Engineer; capgemini: Generative AI Developer (3+ years)*

Labelled examples (spam filter); find structure without labels (customer clustering); learn actions from reward (game agent).

### Missing values and outliers?

*Asked in 2: deloitte: AI/ML Engineer; hsbc: Data/AI Engineer (3+ years)*

Find why they are missing; drop or impute, add a missing flag. Check outliers for errors; cap, transform or use robust models. Fit all of this on training data only.

### Classification vs regression vs clustering?

*Asked in 1: capital-one: AI Engineer (3+ years)*

Predict a category, predict a number, or group unlabelled data.

### How do you identify and fix overfitting?

*Asked in 1: tiger-analytics: AI Engineer (3-5 years)*

Training score far above validation. Add data, regularize, simplify, stop early, cross-validate, check for leakage.

### How do you choose metrics when false positives and false negatives differ in cost?

*Asked in 1: tiger-analytics: AI Engineer (3-5 years)*

Price each error. Costly false negatives favour recall, costly false positives favour precision; tune the threshold on expected cost.

### Micro F1 vs macro F1?

*Asked in 1: tcs: Agentic AI Engineer*

Micro pools all predictions, so large classes dominate. Macro averages F1 per class, so rare classes count equally.

### Explain the lifecycle of a data science project.

*Asked in 1: capgemini: Generative AI Developer (3+ years)*

Problem and metric, data collection, cleaning and exploration, features, modelling, evaluation, deployment, monitoring.

### How do you choose a model and evaluation metric for a project?

*Asked in 1: cognizant: Full Stack AI Engineer (0-2 years)*

Start from the business cost of errors and the data size. Compare against a simple baseline with cross-validation.

### Traditional ML vs deep learning?

*Asked in 1: accenture: GenAI Engineer (3-5 years)*

ML uses hand-made features and suits tabular, smaller data. Deep learning learns features and suits text, images, audio with more data and compute.

### SVM and the kernel trick?

*Asked in 1: accenture: AI/ML Engineer*

SVM finds the maximum-margin boundary. A kernel computes similarity in a higher-dimensional space without building it, so non-linear data becomes separable.

### KNN: is there training?

*Asked in 1: accenture: AI/ML Engineer*

No real training; it stores the data and votes among the k nearest points at prediction time. Scale features; prediction is slow on big data.

### Stemming vs lemmatization?

*Asked in 1: accenture: AI/ML Engineer*

Stemming chops suffixes by rule (fast, rough). Lemmatization uses vocabulary and part of speech to get the dictionary form. Use lemmas when meaning matters.

### MSE vs RMSE?

*Asked in 1: deloitte: AI/ML Engineer*

MSE is the mean of squared errors. RMSE is its square root, in the target's units. Both punish large errors.

### Bias vs variance?

*Asked in 1: deloitte: AI/ML Engineer*

High bias underfits; high variance overfits. Tune complexity, regularize, add data, cross-validate.

## Python, SQL and data

### Decorators?

*Asked in 2: accenture: AI/ML Engineer (3+ years); ey: Senior GenAI Engineer (3-6 years)*

A function that wraps another to add behaviour (logging, auth, retry). Use `functools.wraps`.

### Even and odd numbers; prime check; remove duplicates.

*Asked in 2: kpmg: Gen AI Engineer (0-2 years); ey: Senior GenAI Engineer (3-6 years)*

```python
def split_even_odd(nums):
    return [n for n in nums if n % 2 == 0], [n for n in nums if n % 2]

def is_prime(n):
    if n < 2:
        return False
    return all(n % d for d in range(2, int(n ** 0.5) + 1))

def dedupe(items):  # keeps order; items must be hashable
    return list(dict.fromkeys(items))
```

### ETL vs ELT?

*Asked in 1: hsbc: Data/AI Engineer (3+ years)*

ETL transforms before loading, useful when data must be cleaned or masked first. ELT loads raw data and transforms in the warehouse.

### Find duplicate transactions within 5 minutes (SQL).

*Asked in 1: hsbc: Data/AI Engineer (3+ years)*

Use `LAG(created_at) OVER (PARTITION BY account_id, amount, merchant_id ORDER BY created_at)` and keep rows where the gap is 5 minutes or less.

### How do you optimize a slow PySpark job?

*Asked in 1: hsbc: Data/AI Engineer (3+ years)*

Read the Spark UI. Filter and select early, fix skew, broadcast small tables, tune partitions, avoid Python UDFs, cache only reused data.

### Partitioning vs bucketing in Spark?

*Asked in 1: hsbc: Data/AI Engineer (3+ years)*

Partitioning splits data into folders by a column so reads can skip them. Bucketing hashes rows into a fixed number of files to reduce shuffles in joins.

### How do you implement Change Data Capture?

*Asked in 1: hsbc: Data/AI Engineer (3+ years)*

Read the database log (for example Debezium to Kafka), apply inserts, updates and deletes idempotently, track offsets and handle schema changes.

### How do you validate data quality in production?

*Asked in 1: hsbc: Data/AI Engineer (3+ years)*

Checks for schema, nulls, ranges, uniqueness and freshness; quarantine bad rows; alert with an owner.

### How do you process millions of records in Python with little memory?

*Asked in 1: tiger-analytics: AI Engineer (3-5 years)*

Stream with generators, process in chunks, use efficient types or Polars/Arrow, push work to the database.

### Multiprocessing vs multithreading?

*Asked in 1: tiger-analytics: AI Engineer (3-5 years)*

Threads for I/O waits. Processes for CPU-bound work in standard CPython, at the cost of memory and data transfer.

### DSA basics and array questions.

*Asked in 1: capital-one: AI Engineer (3+ years)*

Posts name the round but not the problem. Practise hash map, two pointers, sliding window and sorting, and state time and space complexity.

### Coding: remaining GPU capacity per day and cluster.

*Asked in 1: mistral-ai: Software Engineer (April 2026)*

Start each day with a copy of the capacities, subtract every usage for that day and cluster, and return one row per day.

### Coding: maximum GPU a workload can get when it can switch clusters.

*Asked in 1: mistral-ai: Software Engineer (April 2026)*

With free switching, sum the largest remaining value of each day.

### Coding: the same with at most K switches.

*Asked in 1: mistral-ai: Software Engineer (April 2026)*

Dynamic programming over day, cluster and switches used: best[c][s] = value today + max(best[c][s], best[other][s-1]). Keeping the top two previous values per s gives O(days x clusters x K).

### How does asyncio work, and when do you use it?

*Asked in 1: kpmg: AI Engineer (3+ years; topics only, full list in carousel)*

One thread runs an event loop; coroutines give up control at await while waiting on I/O. Use it for many concurrent API or database calls, not CPU work.

### Coding: first non-repeating character in a string.

*Asked in 1: cognizant: Full Stack AI Engineer (0-2 years)*

Count with collections.Counter, then return the first character whose count is 1. O(n).

### Coding: longest common subsequence.

*Asked in 1: cognizant: Full Stack AI Engineer (0-2 years)*

Dynamic programming: dp[i][j] is dp[i-1][j-1]+1 on a match, else the larger of dp[i-1][j] and dp[i][j-1]. O(m*n) time.

### Coding: a stack-based problem.

*Asked in 1: cognizant: Full Stack AI Engineer (0-2 years)*

The post does not name it. Practise valid parentheses, next greater element and min stack.

### Coding: two pointers, lowest common ancestor, hash map problems.

*Asked in 1: walmart: Agentic AI Engineer*

Two pointers: move from both ends or at two speeds. LCA: recurse; a node whose two subtrees each find a target is the answer. Hash map: trade memory for O(1) lookup.

### What is FastAPI, and why would you choose it?

*Asked in 1: tcs: Prime AI/ML profile (fresher)*

A Python web framework with async support, type-based validation through Pydantic and automatic API docs. Good for model APIs and streaming.

### Generators?

*Asked in 1: cognizant: Full Stack AI Engineer (0-2 years)*

Use `yield` to produce values one at a time, saving memory; useful for token streaming.

### FastAPI vs Flask?

*Asked in 1: ey: Senior GenAI Engineer (3-6 years)*

FastAPI: ASGI, async, Pydantic validation, dependency injection, OpenAPI docs. Flask: minimal WSGI, mature, flexible. FastAPI fits streaming model APIs.

### REST methods?

*Asked in 1: ey: Senior GenAI Engineer (3-6 years)*

GET read, POST create, PUT replace, PATCH partial update, DELETE remove. GET, PUT and DELETE are idempotent; POST is not by default.

### Design a resume-matching and ranking system.

*Asked in 1: ey: Senior GenAI Engineer (3-6 years)*

Parse resumes and jobs into structured fields, hard filters (location, required skills), hybrid retrieval, rerank, explain each score, test for bias, keep a human decision.

### Pandas groupby, merge, filter, aggregate?

*Asked in 1: deloitte: AI/ML Engineer*

```python
(orders[orders["status"] == "paid"]
 .merge(customers, on="customer_id", how="left")
 .groupby("country", as_index=False)
 .agg(revenue=("amount", "sum"), orders=("order_id", "count")))
```

### Find and remove duplicate rows (SQL, MySQL 8).

*Asked in 1: kpmg: Gen AI Engineer (0-2 years)*

```sql
SELECT email, COUNT(*) FROM users GROUP BY email HAVING COUNT(*) > 1;

DELETE FROM users WHERE id IN (
  SELECT id FROM (
    SELECT id, ROW_NUMBER() OVER (PARTITION BY email ORDER BY id) AS rn
    FROM users
  ) t WHERE rn > 1
);
```

### Slowly Changing Dimension (SCD)?

*Asked in 1: kpmg: Gen AI Engineer (0-2 years)*

Handles attribute changes in a warehouse. Type 1 overwrites, Type 2 adds a new row with validity dates (keeps history), Type 3 keeps a previous-value column.

### Preprocess a dataset and train a basic model.

*Asked in 1: accenture: AI/ML Engineer*

Split first, then a scikit-learn `Pipeline` (impute, encode, scale, model), cross-validate, report a metric that fits the problem, explain the model choice.

### GIL and asyncio?

In standard CPython the GIL lets one thread run Python bytecode at a time (free-threaded builds exist from 3.13). Use asyncio for I/O-bound work, processes for CPU-bound work.

## FDE and behavioural

### Tell me about a challenging AI project.

*Asked in 4: deloitte: AI/ML Engineer; accenture: GenAI Engineer (3-5 years); forward-deployed-engineer: 20 FDE questions; infosys: AI Engineer (3+ years)*

STAR format with your own facts and one number you can defend.

### Why do you want to join us?

*Asked in 3: accenture: GenAI Engineer (3-5 years); cohere: Forward Deployed Engineer; tcs: Prime AI/ML profile (fresher)*

Name something specific about the company's work and connect it to what you have done.

### Present architectural trade-offs to stakeholders.

*Asked in 3: tech-mahindra: AI/GenAI Lead Developer; forward-deployed-engineer: 12 FDE practice challenges (not verified interview questions); infosys: AI Engineer (3+ years)*

Two or three options with cost, time, risk and quality; recommend one; say what would change your choice.

### What are your short-term and long-term goals?

*Asked in 2: accenture: GenAI Engineer (3-5 years); capgemini: Generative AI Developer (3+ years)*

Honest and tied to the role.

### Current and expected compensation, notice period and joining date?

*Asked in 2: accenture: GenAI Engineer (3-5 years); capgemini: Generative AI Developer (3+ years)*

State your own facts. Research the range first.

### Prompting, RAG or fine-tuning for a customer?

*Asked in 2: forward-deployed-engineer: 20 FDE questions; ai-engineering-50: 50 AI engineering questions*

Prompting first. RAG if the gap is knowledge. Fine-tune if the gap is behaviour and an eval set proves prompting is not enough.

### Introduce yourself and your background.

*Asked in 1: cognizant: Full Stack AI Engineer (0-2 years)*

One minute: current role, two relevant projects with your part and a result, why this role.

### How do you debug complex technical problems?

*Asked in 1: accenture: GenAI Engineer (3-5 years)*

Reproduce, narrow by layer, one hypothesis at a time, prove the fix, add a test.

### How do you lead a team delivering several GenAI solutions?

*Asked in 1: tech-mahindra: AI/GenAI Lead Developer*

Shared platform pieces, clear owners, one evaluation standard, prioritise by value and risk. Use a real example.

### How do you handle technical disagreements in a team?

*Asked in 1: tech-mahindra: AI/GenAI Lead Developer*

Agree the decision criteria, test cheaply, decide, record why, and support the outcome.

### Have you deployed in on-prem or restricted environments with customer security limits?

*Asked in 1: cohere: Forward Deployed Engineer*

Answer from experience: constraints, what you changed, result. If not, say so and explain how you would approach it.

### Present the architecture of a real project and defend it.

*Asked in 1: cohere: Forward Deployed Engineer*

Draw the request path, explain each choice and the rejected option, then failure isolation and scale.

### How do you turn customer feedback into product improvements?

*Asked in 1: cohere: Forward Deployed Engineer*

Find the recurring pain, measure it, ship a durable fix, confirm with the customer. Bring two or three stories.

### Explain how RAG works to a non-technical product manager.

*Asked in 1: quantumloopai: Video interview*

"Before answering, the assistant looks up the relevant pages in our documents and answers from them, showing the source. That keeps it current and checkable."

### How would you use AI to increase revenue from one month of sales data?

*Asked in 1: tcs: Prime AI/ML profile (fresher)*

Ask about the goal first. One month limits forecasting, so look at product mix, bundles, stock-outs and peak hours, propose a small test and measure the lift.

### Explain the problem behind a given code snippet.

*Asked in 1: tcs: Prime AI/ML profile (fresher)*

Read it aloud: inputs, output, purpose, then edge cases and complexity.

### What would you never build the same way again?

*Asked in 1: screening-questions: Questions interviewers say they ask*

A real story: the decision, what broke after launch, what you changed.

### Would you accept a lower profile than the one you applied for?

*Asked in 1: tcs: Prime AI/ML profile (fresher)*

Answer honestly, and ask what the path to the higher profile is.

### Explain transformers to a CTO, then to an ML engineer.

*Asked in 1: forward-deployed-engineer: 20 FDE questions*

CTO: "It reads all the words together and learns which matter to each other; here is what that means for your cost and risk." Engineer: self-attention, multi-head, positional encoding, complexity.

### The customer insists on fine-tuning but RAG fits.

*Asked in 1: forward-deployed-engineer: 20 FDE questions*

Ask what they expect fine-tuning to fix. Show both on their data with agreed metrics, cost and update effort. Let results decide; do not argue.

### "Your model hallucinates constantly. Fix it."

*Asked in 1: forward-deployed-engineer: 20 FDE questions*

Collect real failing examples, classify (retrieval, data, prompt, model), fix the biggest class, measure, report. Set expectations: reduce and detect, not eliminate.

### An executive says "we want to use AI" with no use case.

*Asked in 1: forward-deployed-engineer: 20 FDE questions*

Ask about painful workflows, volume, cost of errors, data access and who will use it. Pick one narrow, measurable pilot and define success.

### Turn ambiguous requirements into a solution.

*Asked in 1: forward-deployed-engineer: 12 FDE practice challenges (not verified interview questions)*

Restate the problem, name the user and success metric, list assumptions, build a small baseline, show it, iterate.

### System design debugging with "requests are failing".

*Asked in 1: cohere: Forward Deployed Engineer*

Scope (who, when, how often), list failure domains, say which data would separate them, test, change hypothesis when evidence disagrees.

### "What is the ROI? Justify the cost."

ROI = (value of time saved, errors avoided, revenue) minus (build, model, infrastructure, maintenance). Use the customer's numbers, show a range and the assumption that matters most.

### How do FDEs answer design questions?

Define the problem, give a baseline, structure, go deep, cover production, summarize.
