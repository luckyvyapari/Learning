# Capital One

## AI Engineer (3+ years)

Posted on LinkedIn by Ketan Sagare, Rutuja Bankar.

### Round 1: Python, ML and GenAI

**1. Current AI/ML project and architecture**

Layers: ingestion pipeline (load, clean, chunk, embed, store) -> retrieval layer (vector + keyword search, reranker) -> agent orchestration (LangGraph state graph with nodes for routing, retrieval, tool calls, answer generation) -> API layer (FastAPI, streaming) -> storage (Postgres with pgvector, Redis for cache and session state) -> observability (traces, token counts). Say which layer you own and why each piece exists.

**2. Classification vs regression vs clustering**

Predict a category, predict a number, or group unlabelled data.

**3. Transformer architecture and self-attention**

Tokens become embeddings plus position information. Self-attention lets each token weigh the others, followed by feed-forward layers with residuals and normalization. Attention captures long-range context and runs in parallel. Encoder-only (BERT), decoder-only (GPT), encoder-decoder (T5).

**4. What is RAG and how it improves responses**

Retrieve relevant passages at query time and put them in the prompt. Flow: ingest, chunk, embed, store; then embed query, retrieve, rerank, generate with citations. It adds private or fresh knowledge and reduces hallucination, but does not remove it.

**5. Embeddings and cosine similarity**

A model maps text to a vector. Cosine similarity is the dot product of two vectors divided by their lengths, so it compares direction.

**6. DSA question on arrays**

Posts name the round but not the problem. Practise hash map, two pointers, sliding window and sorting, and state time and space complexity.

**7. Imbalanced datasets in fraud detection**

Right metric, class weights, resampling or SMOTE on the training split only, threshold tuning.

**8. Precision, recall and F1**

Precision = TP/(TP+FP). Recall = TP/(TP+FN). F1 = harmonic mean of both. ROC-AUC = ranking quality across thresholds; prefer PR-AUC when positives are rare.

### Round 2: GenAI, RAG and system design

**1. RAG application for financial documents**

Table-aware parsing, metadata for entity, period and version, hybrid search for tickers and account codes, reranking, per-user access filters, citations, numbers computed by code rather than the model, audit log.

**2. Hybrid search and reranking**

Run BM25 and vector search with the same filters, fuse with RRF, send the top 20-50 to a cross-encoder reranker, pass the best few to the model.

**3. Reduce hallucinations in a financial chatbot**

Causes: missing or wrong context, ambiguous prompt, model filling gaps from training data. Fixes: better retrieval, "answer only from context, else say not found", citations, lower temperature for factual tasks, a faithfulness check before returning high-risk answers.

**4. Evaluate RAG with RAGAS**

Retrieval: Recall@k, Precision@k, MRR, nDCG. Answer: faithfulness, answer relevance, correctness against a reference. Also latency and cost. Use RAGAS or a custom LLM judge, calibrated against human labels.

**5. Agent that uses financial APIs**

Read tools first. Strict schemas, amounts validated in code, idempotency keys, human approval for money movement, full audit log.

**6. Authentication and authorization in AI apps**

OAuth2 or JWT authentication, role-based authorization, input validation with Pydantic, rate and token limits, CORS, HTTPS, secrets outside code, audit logs.

**7. Monitor LLM performance in production**

Trace each request with model, tokens, latency and cost. Dashboard p95 latency, error rate and cost per task. Sample answers for automated and human scoring. Alert on drift.

**8. Optimize inference cost and latency**

Trim context, summarize history, cache prompt prefixes and answers, route easy tasks to small models, limit output, batch offline work. Prove quality held with the eval set.
