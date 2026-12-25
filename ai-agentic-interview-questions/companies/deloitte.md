# Deloitte

## Agentic AI Engineer

Posted on LinkedIn by Chandra Sekhar.
Linked page: https://www.aidemy.co.in/blogs/deloitte-agentic-ai-engineer-interview-experience

### Round 1: Technical

**1. Explain your end-to-end GenAI project architecture**

Layers: ingestion pipeline (load, clean, chunk, embed, store) -> retrieval layer (vector + keyword search, reranker) -> agent orchestration (LangGraph state graph with nodes for routing, retrieval, tool calls, answer generation) -> API layer (FastAPI, streaming) -> storage (Postgres with pgvector, Redis for cache and session state) -> observability (traces, token counts). Say which layer you own and why each piece exists.

**2. RAG vs Agentic AI**

RAG is a retrieval pattern, often one fixed pass. An agent decides the steps: whether to retrieve, which tool, whether to try again. Agentic RAG is retrieval inside that loop. Use it for multi-step questions; it costs more latency and tokens.

**3. LangChain vs LangGraph: when to use each**

LangChain: model, tool and retriever integrations, and a standard agent. LangGraph: explicit state graph with branches, loops, checkpoints and human approval. Current LangChain agents run on LangGraph.

**4. What is MCP and how does it work internally**

Model Context Protocol is an open standard for connecting AI apps to tools and data. A host runs clients; each client talks to a server over JSON-RPC. Servers expose tools, resources and prompts. Transports: stdio for local, Streamable HTTP for remote (the older HTTP+SSE transport is deprecated).

**5. Processing PDFs with images, tables and charts**

Detect page type first. Digital text: layout-aware parser. Scanned: OCR. Tables: extract as Markdown or HTML and keep each table whole. Charts and images: caption with a vision model and index the caption with a link to the image. Keep document, page and section metadata. Spot-check parsed output; most bad answers start here.

**6. Improving retrieval quality in a RAG pipeline**

Fix parsing, then chunking, then add hybrid search, metadata filters, reranking and query rewriting. Change one thing at a time and measure Recall@k on a labelled set.

**7. RBAC in an enterprise RAG application**

Store ACL metadata on every chunk. Filter inside the retrieval query using the authenticated user's groups, never after generation and never by asking the model. Sync permission changes from the source. Cache keys must include the permission scope. Test that a user cannot retrieve another tenant's chunk.

**8. Securing FastAPI endpoints**

OAuth2 or JWT authentication, role-based authorization, input validation with Pydantic, rate and token limits, CORS, HTTPS, secrets outside code, audit logs.

### Round 2: Advanced technical and coding

**1. How multiple agents communicate and share memory**

Shared typed state or a store, structured handoff messages, a supervisor that routes. Scope memory per user and per agent, and log every write.

**2. Why multiple agents instead of a single agent**

Only for a concrete reason: separate tool sets or permissions, context isolation, parallel work, or different models. Otherwise one agent is simpler. Give your own measured reason.

**3. Handling large-scale RAG applications**

Async ingestion with queues, ANN index (HNSW or IVF with quantization), sharding by tenant or domain, metadata filtering, caching, and a reranker on a small candidate set. Watch recall as the corpus grows.

**4. Evaluating RAG responses and reducing hallucinations**

Retrieval: Recall@k, Precision@k, MRR, nDCG. Answer: faithfulness, answer relevance, correctness against a reference. Also latency and cost. Use RAGAS or a custom LLM judge, calibrated against human labels.

**5. RAG vs fine-tuning**

RAG for knowledge that changes, needs citations or per-user access control. Fine-tuning for behaviour: format, tone, narrow classification, or making a small model good enough to cut cost. Try prompting first. They can be combined.

**6. Transformer architecture and self-attention**

Tokens become embeddings plus position information. Self-attention lets each token weigh the others, followed by feed-forward layers with residuals and normalization. Attention captures long-range context and runs in parallel. Encoder-only (BERT), decoder-only (GPT), encoder-decoder (T5).

**7. Deploying GenAI apps with Docker and Kubernetes**

Multi-stage image, config and secrets outside the image, Deployment plus Service and Ingress, readiness and liveness probes, resource requests, autoscale on requests or queue depth (CPU is a poor signal for GPU inference), rolling or canary release.

**8. Optimizing token consumption in a production agentic system**

Trim context, summarize history, cache prompt prefixes and answers, route easy tasks to small models, limit output, batch offline work. Prove quality held with the eval set.

## AI/ML Engineer

Posted on LinkedIn by Meena Mudliar, Chandil Kumar Arava.

### Round 1: Engineering manager

**1. Why two agents instead of a single agent**

Only for a concrete reason: separate tool sets or permissions, context isolation, parallel work, or different models. Otherwise one agent is simpler. Give your own measured reason.

**2. Why LangGraph over LangChain**

LangChain: model, tool and retriever integrations, and a standard agent. LangGraph: explicit state graph with branches, loops, checkpoints and human approval. Current LangChain agents run on LangGraph.

**3. Explain RAG in simple terms**

Retrieve relevant passages at query time and put them in the prompt. Flow: ingest, chunk, embed, store; then embed query, retrieve, rerank, generate with citations. It adds private or fresh knowledge and reduces hallucination, but does not remove it.

**4. Process images, charts and graphs in documents**

Detect page type first. Digital text: layout-aware parser. Scanned: OCR. Tables: extract as Markdown or HTML and keep each table whole. Charts and images: caption with a vision model and index the caption with a link to the image. Keep document, page and section metadata. Spot-check parsed output; most bad answers start here.

**5. Hands-on Pandas and data analysis task**

```python
(orders[orders["status"] == "paid"]
 .merge(customers, on="customer_id", how="left")
 .groupby("country", as_index=False)
 .agg(revenue=("amount", "sum"), orders=("order_id", "count")))
```

### Round 2: Director

**1. MSE vs RMSE, with a hands-on question**

MSE is the mean of squared errors. RMSE is its square root, in the target's units. Both punish large errors.

**2. Chunking techniques and when to use each**

Recursive or semantic chunking with a target size (for example 400-800 tokens) and overlap (10-15%). Split on structure first (headings, paragraphs), keep tables and code blocks whole, and attach the heading path as metadata. Choice depends on document type; tune by measuring retrieval recall on the eval set.

**3. Transformers: encoder-decoder and self-attention**

Tokens become embeddings plus position information. Self-attention lets each token weigh the others, followed by feed-forward layers with residuals and normalization. Attention captures long-range context and runs in parallel. Encoder-only (BERT), decoder-only (GPT), encoder-decoder (T5).

**4. How to choose an embedding model and a vector database**

Language and domain fit, retrieval quality on your own data, dimension size, maximum input length, cost, latency and whether data may leave your servers.

**5. Choosing a vector database**

PGVector keeps vectors in the same Postgres as relational data, so you get transactions, joins with metadata filters, backups and one less system to run. Use HNSW index for speed; tune `m` and `ef_search`. Select a vector DB by: scale (millions vs billions), filter complexity, latency target, ops budget, and whether you need managed hosting. Dedicated DBs (Qdrant, Pinecone, Milvus) win at very large scale or heavy filtered search.

**6. Evaluate RAG and reduce hallucinations**

Retrieval: Recall@k, Precision@k, MRR, nDCG. Answer: faithfulness, answer relevance, correctness against a reference. Also latency and cost. Use RAGAS or a custom LLM judge, calibrated against human labels.

**7. RAG vs fine-tuning**

RAG for knowledge that changes, needs citations or per-user access control. Fine-tuning for behaviour: format, tone, narrow classification, or making a small model good enough to cut cost. Try prompting first. They can be combined.

**8. Bias vs variance**

High bias underfits; high variance overfits. Tune complexity, regularize, add data, cross-validate.

**9. Precision, recall, F1 and ROC-AUC**

Precision = TP/(TP+FP). Recall = TP/(TP+FN). F1 = harmonic mean of both. ROC-AUC = ranking quality across thresholds; prefer PR-AUC when positives are rare.

**10. Missing values, outliers and imbalanced data**

Find why they are missing; drop or impute, add a missing flag. Check outliers for errors; cap, transform or use robust models. Fit all of this on training data only.

**11. Pandas groupby, merge, filtering, aggregation**

```python
(orders[orders["status"] == "paid"]
 .merge(customers, on="customer_id", how="left")
 .groupby("country", as_index=False)
 .agg(revenue=("amount", "sum"), orders=("order_id", "count")))
```

**12. Deployment, and scaling from thousands to millions of users**

Stateless services, queues, caching, DB replicas and partitioning, sharded vector index, model gateway with quota management, multi-region, backpressure, per-user limits. Calculate tokens per second and cost first.

**13. Biggest technical challenge and how you solved it**

STAR format with your own facts and one number you can defend.
