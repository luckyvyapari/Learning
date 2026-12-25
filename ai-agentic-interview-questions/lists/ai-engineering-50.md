# Ai Engineering 50

## 50 AI engineering questions

Posted on LinkedIn by Sanchit Raj.

### Generative AI and LLM fundamentals

**1. How LLMs work; Transformer architecture**

Tokens become embeddings plus position information. Self-attention lets each token weigh the others, followed by feed-forward layers with residuals and normalization. Attention captures long-range context and runs in parallel. Encoder-only (BERT), decoder-only (GPT), encoder-decoder (T5).

**2. GPT vs BERT vs encoder-decoder**

GPT is decoder-only and generates left to right. BERT is encoder-only and reads both directions for understanding. Encoder-decoder (T5) maps one sequence to another.

**3. Tokens, embeddings, context windows, attention**

Tokens are text pieces the model reads. Embeddings are their vectors. The context window is the most tokens it can use at once. Attention weighs which tokens matter to each other.

**4. Prompt engineering vs fine-tuning vs RAG**

Prompting first. RAG if the gap is knowledge. Fine-tune if the gap is behaviour and an eval set proves prompting is not enough.

**5. Temperature, top-k, top-p**

Temperature scales randomness. Top-k samples from the k most likely tokens. Top-p samples from the smallest set whose probability reaches p. Use low values for factual tasks.

**6. Hallucinations and how to reduce them**

Causes: missing or wrong context, ambiguous prompt, model filling gaps from training data. Fixes: better retrieval, "answer only from context, else say not found", citations, lower temperature for factual tasks, a faithfulness check before returning high-risk answers.

**7. Select an LLM for a business use case**

Define quality, latency, cost, privacy and context needs. Shortlist, run the same eval set, pick the cheapest model that meets the bar.

**8. Quantization and performance**

About a quarter of fp16 memory and often faster; some quality loss that depends on method and task. Evaluate on your own data.

**9. Reduce token use without losing quality**

Trim context, summarize history, cache prompt prefixes and answers, route easy tasks to small models, limit output, batch offline work. Prove quality held with the eval set.

**10. Open-source model or commercial API**

Self-host when data cannot leave, volume makes it cheaper, or you need deep control. Use an API for speed, top quality and no GPU operations.

### RAG

**1. Complete RAG architecture**

Retrieve relevant passages at query time and put them in the prompt. Flow: ingest, chunk, embed, store; then embed query, retrieve, rerank, generate with citations. It adds private or fresh knowledge and reduces hallucination, but does not remove it.

**2. Traditional vs advanced RAG**

Standard: chunk, embed, top-k, generate. Advanced adds pre-retrieval (query rewriting, expansion, routing), better retrieval (hybrid, metadata filters) and post-retrieval (reranking, compression).

**3. Chunk size and overlap**

Start from document structure, try a few sizes (for example 256, 512, 1024 tokens) with 10-15% overlap, and keep the one with the best recall on your eval set.

**4. Semantic chunking**

Split where the meaning changes, found by comparing neighbouring sentence embeddings. Useful for long unstructured text; costs more at ingest.

**5. Dense vs sparse retrieval**

Dense: embeddings, matches meaning, weak on IDs and rare terms. Sparse: BM25 or learned sparse (SPLADE), matches terms, weak on synonyms. Hybrid: run both, fuse with Reciprocal Rank Fusion, then rerank.

**6. Hybrid search with BM25 and vectors**

Run BM25 and vector search with the same filters, fuse with RRF, send the top 20-50 to a cross-encoder reranker, pass the best few to the model.

**7. Reciprocal Rank Fusion**

It merges rankings by summing 1/(k + rank) for each document, with k often 60. It needs no score calibration between BM25 and vectors.

**8. Irrelevant chunks: debug and improve**

Fix parsing, then chunking, then add hybrid search, metadata filters, reranking and query rewriting. Change one thing at a time and measure Recall@k on a labelled set.

**9. Recall@K, Precision@K and faithfulness**

Retrieval: Recall@k, Precision@k, MRR, nDCG. Answer: faithfulness, answer relevance, correctness against a reference. Also latency and cost. Use RAGAS or a custom LLM judge, calibrated against human labels.

**10. Multi-document, stale and conflicting information**

Break the question into sub-queries, retrieve for each, deduplicate. Keep version and date metadata, filter superseded documents, prefer the authoritative source and tell the user when sources disagree.

### Vector databases and embeddings

**1. What embeddings are**

An embedding is a vector that places similar meanings close together. Embed documents at ingest and the query at search time with the same model, then find nearest neighbours by cosine or dot product, usually with an ANN index such as HNSW.

**2. Cosine, dot product, Euclidean**

Cosine ignores length, dot product includes it, Euclidean measures straight-line distance. On normalized vectors all three rank the same way. Use the one the embedding model was trained for.

**3. Approximate nearest neighbor**

It trades a little recall for much faster search. HNSW walks a layered neighbour graph: fast, accurate, memory-hungry. IVF clusters vectors and searches only the nearest clusters: smaller, needs training and probe tuning.

**4. HNSW and IVF**

It trades a little recall for much faster search. HNSW walks a layered neighbour graph: fast, accurate, memory-hungry. IVF clusters vectors and searches only the nearest clusters: smaller, needs training and probe tuning.

**5. Qdrant, Pinecone, Weaviate, Chroma**

Pinecone is managed only. Qdrant is open source (Rust) with strong filtering and a cloud option. Weaviate is open source with built-in hybrid search. Chroma is simple and popular for prototypes. Check current features before quoting them.

**6. Choosing an embedding model**

Language and domain fit, retrieval quality on your own data, dimension size, maximum input length, cost, latency and whether data may leave your servers.

**7. Metadata filtering and payload indexing**

Each vector carries fields such as tenant or date. Indexes on those fields let the database filter during the vector search rather than after it, which protects recall.

**8. Embedding model upgrades**

Keep the source text. Build a second index with the new model, write new data to both, compare on the eval set, switch reads, then drop the old index.

**9. Scaling vector search to millions**

Async ingestion with queues, ANN index (HNSW or IVF with quantization), sharding by tenant or domain, metadata filtering, caching, and a reranker on a small candidate set. Watch recall as the corpus grows.

**10. Traditional database over vector database**

Exact lookups, filters, joins, totals and transactions. Vector search is for similarity in meaning.

### Agentic AI, LangGraph and MCP

**1. Agentic AI vs traditional LLM application**

An LLM app maps input to output. An agent runs a loop: the model picks an action, calls a tool, reads the result and continues until a stop condition. It needs tools, state, limits and observability.

**2. Core components of an agent**

Model, instructions, tools, state and memory, control loop with stop conditions, guardrails, and tracing.

**3. LangChain vs LangGraph**

LangChain: model, tool and retriever integrations, and a standard agent. LangGraph: explicit state graph with branches, loops, checkpoints and human approval. Current LangChain agents run on LangGraph.

**4. ReAct pattern**

The model alternates reasoning and acting: decide, call a tool, read the observation, decide again, until it can answer.

**5. How tool calling works**

The model returns a tool name and arguments; your code executes it. Make it reliable with strict JSON schema, clear descriptions, argument validation, timeouts, retries with backoff, errors the model can act on, and few tools per step.

**6. Single-agent vs multi-agent**

Single: one loop, one context, easier to test. Multi: separate roles, tools and contexts, with coordination cost. Start single.

**7. Short-term, long-term memory and state**

Working (current context), episodic (past events), semantic (facts and preferences), procedural (how to do tasks). Summarize, expire, handle conflicting facts by recency and source, and isolate by user.

**8. MCP and external tools**

Model Context Protocol is an open standard for connecting AI apps to tools and data. A host runs clients; each client talks to a server over JSON-RPC. Servers expose tools, resources and prompts. Transports: stdio for local, Streamable HTTP for remote (the older HTTP+SSE transport is deprecated).

**9. Infinite loops and unauthorized actions**

Read the trace. Add max steps and a token or cost budget, detect repeated identical calls, return clearer tool errors, fix ambiguous tool descriptions, and provide a "give up and escalate" path.

**10. Planner, Researcher, Executor in LangGraph**

Shared state holds goal, plan, findings and results. Planner writes steps, Researcher gathers evidence with read-only tools, Executor acts, a conditional edge loops back to replan, with step limits and approval before writes.

### System design and production

**1. Enterprise knowledge assistant with RAG**

SSO, tenant ID enforced in the data layer, per-document ACL filters, encryption, separate caches and logs per tenant, injection defences, audit trail, quotas, per-tenant evaluation.

**2. Multi-agent system calling external APIs**

Patterns: supervisor (one router agent delegates to specialists), pipeline (planner -> researcher -> writer), or peer handoff. Communicate through shared typed state in the graph, not free-text chat between agents, so messages are structured and traceable. Give each agent a narrow role, its own tools, and a step limit. Log every handoff. Start with the fewest agents that solve the task; more agents = more latency and cost.

**3. High latency and rising API cost**

Trim context, summarize history, cache prompt prefixes and answers, route easy tasks to small models, limit output, batch offline work. Prove quality held with the eval set.

**4. Caching, streaming, retries, rate limits**

Cache prompt prefixes and safe answers with expiry, stream with server-sent events, retry only retryable errors with backoff and jitter, limit by user and by token.

**5. Monitor and trace LLM calls and agents**

Trace each request with model, tokens, latency and cost. Dashboard p95 latency, error rate and cost per task. Sample answers for automated and human scoring. Alert on drift.

**6. Prompt injection and data leakage**

No prompt alone stops it. Treat retrieved and tool content as untrusted data. Least-privilege tools, allow-lists, human approval for risky actions, output filtering, sandboxing, logging. Avoid combining private data, untrusted content and external communication in one agent (the "lethal trifecta").

**7. Human approval for sensitive actions**

Classify actions by risk. Pause before irreversible ones, save a checkpoint, show the approver the exact action and arguments, resume or cancel, and keep an audit log.

**8. Concurrency for thousands of users**

Async I/O, stateless replicas, queues for long work, connection pools, provider quota management and backpressure.

**9. Evaluation pipeline**

Golden set, automated scorers and an LLM judge calibrated on human labels, run on each change and on sampled production traffic, with thresholds that block release.

**10. End-to-end production AI application**

Ingestion, embeddings and index, retrieval, agent or chain, API with auth, guardrails, evaluation in CI, deployment, tracing and cost monitoring. State the success metric first.
