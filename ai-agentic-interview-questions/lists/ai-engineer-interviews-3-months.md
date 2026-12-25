# Ai Engineer Interviews 3 Months

## Areas asked across several interviews

Posted on LinkedIn by Rishav Kishore.

### RAG and evaluation

**1. How RAG works from ingestion to response**

Retrieve relevant passages at query time and put them in the prompt. Flow: ingest, chunk, embed, store; then embed query, retrieve, rerank, generate with citations. It adds private or fresh knowledge and reduces hallucination, but does not remove it.

**2. Chunk size and overlap**

Start from document structure, try a few sizes (for example 256, 512, 1024 tokens) with 10-15% overlap, and keep the one with the best recall on your eval set.

**3. Choosing embedding model and vector database**

Language and domain fit, retrieval quality on your own data, dimension size, maximum input length, cost, latency and whether data may leave your servers.

**4. Irrelevant retrievals and hallucinations**

Context order or truncation, too much noise, chunks missing surrounding detail, a weak prompt, conflicting sources, or a model that is too small for the task.

**5. When to introduce reranking**

Run BM25 and vector search with the same filters, fuse with RRF, send the top 20-50 to a cross-encoder reranker, pass the best few to the model.

**6. Separate retrieval and generation quality**

Retrieval: Recall@k, Precision@k, MRR, nDCG. Answer: faithfulness, answer relevance, correctness against a reference. Also latency and cost. Use RAGAS or a custom LLM judge, calibrated against human labels.

### System design and agents

**1. Concurrent requests**

Async I/O, stateless replicas, queues for long work, connection pools, provider quota management and backpressure.

**2. Authentication, authorization, data isolation**

Separate collection, schema or database per tenant, or mandatory tenant filter enforced in the data layer (for example Postgres row-level security). Include tenant ID in cache keys and logs.

**3. Failures, retries, rate limits**

Timeouts, exponential backoff with jitter for retryable errors only, honour retry-after, circuit breaker, fallback model, idempotency for side effects, count tokens before sending.

**4. State and memory**

Working (current context), episodic (past events), semantic (facts and preferences), procedural (how to do tasks). Summarize, expire, handle conflicting facts by recency and source, and isolate by user.

**5. Infinite loops**

Read the trace. Add max steps and a token or cost budget, detect repeated identical calls, return clearer tool errors, fix ambiguous tool descriptions, and provide a "give up and escalate" path.

**6. Correct action**

Narrow tools with strict schemas, checks in code before execution, approval for risky steps, and evaluation of tool-call accuracy.
