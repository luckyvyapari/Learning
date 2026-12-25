# Tcs

## Agentic AI Engineer

Posted on LinkedIn by LastMinutePrep.

### Round 1: Technical

**1. LLM inference microservice and optimization**

Continuous batching, KV and prefix caching, quantization, speculative decoding, shorter prompts, smaller or distilled models. Name the ones you measured and the effect.

**2. How KV caching works and how to manage it**

Keys and values of earlier tokens are stored so each new token is cheap. Manage it with paged allocation, prefix caching for shared prompts, limits on sequence length and batch, and eviction or preemption when memory is full.

**3. Serving parameters: max sequences, batched tokens**

In vLLM: maximum running sequences, maximum tokens per batch step, maximum context length and GPU memory fraction. Higher values raise throughput but can raise latency and cause preemption. Tune with a load test.

**4. Horizontal Pod Autoscaling for an LLM service**

Expose metrics such as waiting requests or KV-cache usage, scale on them through custom metrics, set minimum replicas for cold starts and a slow scale-down.

**5. LLM-as-a-Judge and choosing examples**

A rubric with clear scores, examples sampled from real traffic by type plus known failures and edge cases, human labels to check agreement, pinned judge model.

**6. Distillation and quantization**

Distillation trains a smaller model to copy a larger one: fast and cheap to run, needs training and data. Quantization stores weights in fewer bits: easy to apply, may lose some quality.

**7. Why LLMs repeat text**

Greedy decoding and weak or looping context. Use sampling, repetition or frequency penalties, stop sequences, maximum length and a better prompt.

**8. Identify and handle hallucinations**

Causes: missing or wrong context, ambiguous prompt, model filling gaps from training data. Fixes: better retrieval, "answer only from context, else say not found", citations, lower temperature for factual tasks, a faithfulness check before returning high-risk answers.

**9. Document version changes in RAG**

Stable document and chunk IDs, content hashes, change events or scheduled sync, upsert changed chunks, delete removed ones. Version the index and embedding model; changing the model means re-embedding everything into a new index, then switching.

**10. Large tables across PDF pages**

Detect the continuation, stitch the parts, repeat the header on each chunk and keep page numbers. For big tables, load rows into a database and query them.

**11. Parsing and ingesting tables**

Use a table-aware parser, keep structure as Markdown or HTML, add a short summary for retrieval, or store as structured data for SQL.

**12. Imbalanced datasets**

Right metric, class weights, resampling or SMOTE on the training split only, threshold tuning.

**13. Micro F1 vs macro F1**

Micro pools all predictions, so large classes dominate. Macro averages F1 per class, so rare classes count equally.

### Round 2: Technical and project

**1. Project walk-through and architecture**

Layers: ingestion pipeline (load, clean, chunk, embed, store) -> retrieval layer (vector + keyword search, reranker) -> agent orchestration (LangGraph state graph with nodes for routing, retrieval, tool calls, answer generation) -> API layer (FastAPI, streaming) -> storage (Postgres with pgvector, Redis for cache and session state) -> observability (traces, token counts). Say which layer you own and why each piece exists.

**2. Latency metrics you measured**

Time to first token for perceived speed, time per output token, end-to-end p50/p95/p99 and time per pipeline stage.

**3. Deployment frameworks and why**

Containerize the API (Docker), run behind a load balancer on Kubernetes or a managed container service, with health checks. Keep prompts and model names versioned in config. Use async workers (Celery/RQ or Horizon-style queues) for long tasks; stream responses to the client. Add retries with backoff for model API errors, timeouts, rate limits and a fallback model. Roll out with canary releases and keep the eval suite in CI.

**4. Write a summarizer agent with LangGraph**

Define typed state, nodes (model, tools, validation), conditional edges, a step limit, a checkpointer, and an interrupt before risky actions. Trace and evaluate it.

## Prime AI/ML profile (fresher)

Posted on LinkedIn by Chandra Sekhar, Priyanka Todkar.

### Round 2: Technical

**1. LangChain, LangGraph and LangSmith**

LangChain gives components and integrations, LangGraph runs stateful agent graphs, LangSmith traces and evaluates them.

**2. Agentic AI with an example**

A system that plans and takes actions toward a goal. Example: a support agent that looks up an order, checks policy and raises a refund for approval.

**3. What is FastAPI and why you chose it**

A Python web framework with async support, type-based validation through Pydantic and automatic API docs. Good for model APIs and streaming.

**4. CrewAI and how it differs**

A framework built around agents with roles working on tasks as a crew. Quicker to set up than LangGraph, with less fine control of flow.

**5. One month of revenue data: grow revenue with AI**

Ask about the goal first. One month limits forecasting, so look at product mix, bundles, stock-outs and peak hours, propose a small test and measure the lift.

**6. Problem behind a code snippet**

Read it aloud: inputs, output, purpose, then edge cases and complexity.

**7. Why join TCS**

Name something specific about the company's work and connect it to what you have done.

**8. Would you accept a lower profile**

Answer honestly, and ask what the path to the higher profile is.
