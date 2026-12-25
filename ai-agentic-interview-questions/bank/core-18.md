# Core 18 questions and model answers


### Section 1: Project Architecture & RAG

**1. Explain your project's overall architecture.**
Layers: ingestion pipeline (load, clean, chunk, embed, store) -> retrieval layer (vector + keyword search, reranker) -> agent orchestration (LangGraph state graph with nodes for routing, retrieval, tool calls, answer generation) -> API layer (FastAPI, streaming) -> storage (Postgres with pgvector, Redis for cache and session state) -> observability (traces, token counts). Say which layer you own and why each piece exists.

**2. What are your RAG application's data sources, and how do you ingest data?**
Sources: PDFs, web pages, Confluence/Notion, databases, APIs. Ingestion: scheduled or event-driven jobs. Parse to text with metadata (source, page, section, updated_at, ACL). Deduplicate with content hashes. Chunk, embed, upsert with a stable document ID so re-runs are idempotent.

**3. How do you reduce your AI agent's response latency?**
- Stream tokens to the user (time-to-first-token matters more than total time).
- Run independent tool calls in parallel.
- Use a smaller model for routing and classification; large model only for final answer.
- Cache embeddings, retrieval results and frequent answers (semantic cache with a similarity threshold).
- Cut retrieved context to top-k with reranking; fewer tokens = faster prefill.
- Keep prompts stable so prompt caching works.

**Correction note:** Do not say "caching everything". Cache only with a freshness TTL and invalidation on source update.

### Section 2: Troubleshooting & Optimization

**4. What are your project's limitations, and what would you improve?**
Be honest. Typical limits: chunking loses table structure, embedding model is general-purpose, no evaluation set in CI, agent loops on ambiguous queries, cost grows with context size. Improvements: table-aware parsing, domain fine-tuned or better embedding model, offline eval suite (RAGAS-style faithfulness and recall), max-step guard on the graph, context budget per node.

**5. How do you debug and fix issues in your AI agent?**
Trace every run (LangSmith, Langfuse or OpenTelemetry): inputs, each node's state, retrieved chunks, prompts, tool args and results, token counts. Reproduce the failing trace with a fixed input. Classify the failure: retrieval miss (wrong chunks), prompt issue (model ignores instruction), tool error (bad schema or timeout), or state bug (wrong value passed between nodes). Fix the layer that failed, then add the case to the eval set so it cannot regress.

**6. How do you handle context window bloat?**
- Summarize old turns; keep the last N messages verbatim.
- Store long-term facts outside the prompt and retrieve only what is relevant.
- Truncate tool outputs (return the fields the agent needs, not whole JSON).
- Use a token budget per node and count tokens before each call.
- Move bulky data to a file or DB and pass a reference ID.

**7. How do graph nodes work, and how does your agent workflow execute?**
In LangGraph, a graph has a shared typed state, nodes (functions that read state and return a partial update), and edges (fixed or conditional). The runtime runs nodes in order, merges each node's output into state using reducers, and checkpoints state after each step, so a run can resume or be replayed. Conditional edges route on state, for example "needs_retrieval" -> retrieve node, else -> answer node. Add a loop limit to avoid infinite cycles.

### Section 3: RAG

**8. How do you update a specific chunk among 1 million records without reprocessing everything?**
Use stable chunk IDs derived from document ID plus chunk index, or a content hash. Store a per-document version and a hash of each chunk. On update: re-parse only the changed document, diff chunk hashes, re-embed only changed chunks, upsert those rows, delete chunks that no longer exist. Keep metadata filters (doc_id, version) indexed in pgvector so the delete is a fast query.

**9. How do you ensure accurate, reliable, and trustworthy AI responses?**
- Ground answers in retrieved sources and require citations.
- Tell the model to say "not found" when context is missing.
- Check faithfulness: each claim must be supported by a retrieved chunk (LLM-as-judge plus spot checks).
- Offline eval set with expected answers; track recall@k and answer accuracy per release.
- Guardrails for PII and unsafe output; human review for high-risk answers.

**10. Which chunking strategy do you use, and why?**
Recursive or semantic chunking with a target size (for example 400-800 tokens) and overlap (10-15%). Split on structure first (headings, paragraphs), keep tables and code blocks whole, and attach the heading path as metadata. Choice depends on document type; tune by measuring retrieval recall on the eval set.

**11. Why do you use hybrid search (BM25 + semantic search)?**
Semantic search finds meaning ("laptop" ~ "notebook") but misses exact tokens: IDs, error codes, product names, rare terms. BM25 matches exact keywords. Combine scores with Reciprocal Rank Fusion or a weighted sum, then rerank with a cross-encoder. Result: better recall than either alone.

### Section 4: LLM & Multi-Agent Architecture

**12. What are OpenAI and Google GenAI SDKs, and when do you use them?**
They are client libraries for calling model APIs: chat/completions, tool calling, embeddings, structured output, streaming. Use the provider SDK directly when you need provider-specific features (for example Gemini's long context or OpenAI's structured outputs). Use an abstraction layer (LangChain, LiteLLM) when you want to swap providers or route between models. Keep model names and keys in config, not code.

**13. How do you design multi-agent architecture and enable agent communication?**
Patterns: supervisor (one router agent delegates to specialists), pipeline (planner -> researcher -> writer), or peer handoff. Communicate through shared typed state in the graph, not free-text chat between agents, so messages are structured and traceable. Give each agent a narrow role, its own tools, and a step limit. Log every handoff. Start with the fewest agents that solve the task; more agents = more latency and cost.

### Section 5: Vector Database & Deployment

**14. Why do you use PGVector, and how do you select a vector database?**
PGVector keeps vectors in the same Postgres as relational data, so you get transactions, joins with metadata filters, backups and one less system to run. Use HNSW index for speed; tune `m` and `ef_search`. Select a vector DB by: scale (millions vs billions), filter complexity, latency target, ops budget, and whether you need managed hosting. Dedicated DBs (Qdrant, Pinecone, Milvus) win at very large scale or heavy filtered search.

**15. How do you deploy AI agents into production?**
Containerize the API (Docker), run behind a load balancer on Kubernetes or a managed container service, with health checks. Keep prompts and model names versioned in config. Use async workers (Celery/RQ or Horizon-style queues) for long tasks; stream responses to the client. Add retries with backoff for model API errors, timeouts, rate limits and a fallback model. Roll out with canary releases and keep the eval suite in CI.

### Section 6: Production & Scalability

**16. Explain your resume project, your contribution, and its technical challenges.**
Use the STAR format: Situation (problem and users), Task (your responsibility), Action (your design and code: pipeline, graph, retrieval, deploy), Result (numbers you can defend). Name one real challenge and how you solved it (for example: slow retrieval fixed by HNSW tuning and reranking top-20 to top-5). Do not claim work you did not do.

**17. How do you scale your AI agent and handle increased traffic?**
- Stateless API pods; scale horizontally behind a load balancer.
- Queue long jobs; return a job ID; stream results.
- Cache embeddings and frequent answers; rate-limit per user.
- Connection pooling for Postgres; read replicas for search-heavy load.
- Use provider rate-limit handling and multiple API keys or regions.
- Monitor p95 latency, error rate, token cost per request; set autoscaling on queue depth.

### Section 7: Conversation Memory

**18. How do you store conversation history and manage short-term and long-term memory?**
- Short-term: last N turns kept in the prompt plus a rolling summary of older turns, stored in Redis with a TTL keyed by session ID.
- Long-term: user facts and preferences extracted into a DB table (Postgres) or a vector store with user_id metadata; retrieve by relevance at the start of each session.
- Write memory updates asynchronously; let the user view or delete memory (privacy).
- Store full transcripts in Postgres for audit and evaluation.
