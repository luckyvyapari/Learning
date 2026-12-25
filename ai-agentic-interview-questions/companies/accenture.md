# Accenture

## GenAI Engineer (3-5 years)

Posted on LinkedIn by Chandra Sekhar, Akash Melkunde.

### Round 1: Python, ML and GenAI

**1. Traditional ML vs deep learning**

ML uses hand-made features and suits tabular, smaller data. Deep learning learns features and suits text, images, audio with more data and compute.

**2. Types of ML algorithms**

Linear and logistic regression, trees, forests and boosting for tabular data; neural networks are layers of weighted sums with non-linear activations, trained by backpropagation.

**3. How Transformers work and why attention matters**

Tokens become embeddings plus position information. Self-attention lets each token weigh the others, followed by feed-forward layers with residuals and normalization. Attention captures long-range context and runs in parallel. Encoder-only (BERT), decoder-only (GPT), encoder-decoder (T5).

**4. Fine-tuning vs RAG**

RAG for knowledge that changes, needs citations or per-user access control. Fine-tuning for behaviour: format, tone, narrow classification, or making a small model good enough to cut cost. Try prompting first. They can be combined.

**5. Complete lifecycle of a RAG pipeline**

Retrieve relevant passages at query time and put them in the prompt. Flow: ingest, chunk, embed, store; then embed query, retrieve, rerank, generate with citations. It adds private or fresh knowledge and reduces hallucination, but does not remove it.

**6. Document chunking and embedding generation**

Recursive or semantic chunking with a target size (for example 400-800 tokens) and overlap (10-15%). Split on structure first (headings, paragraphs), keep tables and code blocks whole, and attach the heading path as metadata. Choice depends on document type; tune by measuring retrieval recall on the eval set.

**7. A GenAI project implemented end-to-end**

Layers: ingestion pipeline (load, clean, chunk, embed, store) -> retrieval layer (vector + keyword search, reranker) -> agent orchestration (LangGraph state graph with nodes for routing, retrieval, tool calls, answer generation) -> API layer (FastAPI, streaming) -> storage (Postgres with pgvector, Redis for cache and session state) -> observability (traces, token counts). Say which layer you own and why each piece exists.

### Round 2: Advanced GenAI and system design

**1. Design an enterprise-grade RAG application**

SSO, tenant ID enforced in the data layer, per-document ACL filters, encryption, separate caches and logs per tenant, injection defences, audit trail, quotas, per-tenant evaluation.

**2. Vector vs keyword vs hybrid search**

Dense: embeddings, matches meaning, weak on IDs and rare terms. Sparse: BM25 or learned sparse (SPLADE), matches terms, weak on synonyms. Hybrid: run both, fuse with Reciprocal Rank Fusion, then rerank.

**3. Evaluating RAG performance**

Retrieval: Recall@k, Precision@k, MRR, nDCG. Answer: faithfulness, answer relevance, correctness against a reference. Also latency and cost. Use RAGAS or a custom LLM judge, calibrated against human labels.

**4. Causes of hallucinations and how to reduce them**

Causes: missing or wrong context, ambiguous prompt, model filling gaps from training data. Fixes: better retrieval, "answer only from context, else say not found", citations, lower temperature for factual tasks, a faithfulness check before returning high-risk answers.

**5. Conversational memory in an LLM application**

- Short-term: last N turns kept in the prompt plus a rolling summary of older turns, stored in Redis with a TTL keyed by session ID.
- Long-term: user facts and preferences extracted into a DB table (Postgres) or a vector store with user_id metadata; retrieve by relevance at the start of each session.
- Write memory updates asynchronously; let the user view or delete memory (privacy).
- Store full transcripts in Postgres for audit and evaluation.

**6. Build an AI agent with LangGraph**

Define typed state, nodes (model, tools, validation), conditional edges, a step limit, a checkpointer, and an interrupt before risky actions. Trace and evaluate it.

**7. API failures, retries, latency and token limits**

Timeouts, exponential backoff with jitter for retryable errors only, honour retry-after, circuit breaker, fallback model, idempotency for side effects, count tokens before sending.

**8. Protect against prompt injection**

No prompt alone stops it. Treat retrieved and tool content as untrusted data. Least-privilege tools, allow-lists, human approval for risky actions, output filtering, sandboxing, logging. Avoid combining private data, untrusted content and external communication in one agent (the "lethal trifecta").

### Round 3: Managerial and HR

**1. A challenging AI project**

STAR format with your own facts and one number you can defend.

**2. How you debug complex technical problems**

Reproduce, narrow by layer, one hypothesis at a time, prove the fix, add a test.

**3. Why Accenture**

Name something specific about the company's work and connect it to what you have done.

**4. Short-term and long-term career goals**

Honest and tied to the role.

**5. Current CTC and salary expectations**

State your own facts. Research the range first.

**6. Notice period and earliest joining date**

State your own facts. Research the range first.

## AI/ML Engineer (3+ years)

Posted on LinkedIn by vaibhav sable.

### Round 1: GenAI and Python

**1. Walk through your GenAI project and architecture**

Layers: ingestion pipeline (load, clean, chunk, embed, store) -> retrieval layer (vector + keyword search, reranker) -> agent orchestration (LangGraph state graph with nodes for routing, retrieval, tool calls, answer generation) -> API layer (FastAPI, streaming) -> storage (Postgres with pgvector, Redis for cache and session state) -> observability (traces, token counts). Say which layer you own and why each piece exists.

**2. RAG, and when over fine-tuning**

RAG for knowledge that changes, needs citations or per-user access control. Fine-tuning for behaviour: format, tone, narrow classification, or making a small model good enough to cut cost. Try prompting first. They can be combined.

**3. Embeddings and semantic search**

An embedding is a vector that places similar meanings close together. Embed documents at ingest and the query at search time with the same model, then find nearest neighbours by cosine or dot product, usually with an ANN index such as HNSW.

**4. AI agent vs Agentic AI**

Usage varies. Commonly: an agent is one component that acts with tools; agentic AI is a system with planning and autonomy, often several agents. State your definition first.

**5. Decorators and generators in Python**

A function that wraps another to add behaviour (logging, auth, retry). Use `functools.wraps`.

**6. Reduce hallucinations in RAG**

Causes: missing or wrong context, ambiguous prompt, model filling gaps from training data. Fixes: better retrieval, "answer only from context, else say not found", citations, lower temperature for factual tasks, a faithfulness check before returning high-risk answers.

### Round 2: Advanced RAG and agentic AI

**1. Dense vs sparse vs hybrid search**

Dense: embeddings, matches meaning, weak on IDs and rare terms. Sparse: BM25 or learned sparse (SPLADE), matches terms, weak on synonyms. Hybrid: run both, fuse with Reciprocal Rank Fusion, then rerank.

**2. Evaluate an LLM-powered application**

Define success with the business, build a golden set including edge and adversarial cases, score automatically and by human review, set release thresholds, pilot with a small group, monitor.

**3. Guardrails and how to implement them**

Checks around the model: input (injection, PII, off-topic), output (schema, policy, grounding), and action (permissions, limits, approval). Deterministic checks first; model-based checks where needed.

**4. Langfuse and LLM observability**

Langfuse is an open-source tool for traces, prompt versions, token cost and evaluations. LangSmith and OpenTelemetry-based tools do similar work. It lets you find which step failed.

**5. MCP and connecting agents to tools**

Model Context Protocol is an open standard for connecting AI apps to tools and data. A host runs clients; each client talks to a server over JSON-RPC. Servers expose tools, resources and prompts. Transports: stdio for local, Streamable HTTP for remote (the older HTTP+SSE transport is deprecated).

**6. Defend enterprise RAG against prompt injection**

No prompt alone stops it. Treat retrieved and tool content as untrusted data. Least-privilege tools, allow-lists, human approval for risky actions, output filtering, sandboxing, logging. Avoid combining private data, untrusted content and external communication in one agent (the "lethal trifecta").

**7. Multi-agent system for an enterprise use case**

Patterns: supervisor (one router agent delegates to specialists), pipeline (planner -> researcher -> writer), or peer handoff. Communicate through shared typed state in the graph, not free-text chat between agents, so messages are structured and traceable. Give each agent a narrow role, its own tools, and a step limit. Log every handoff. Start with the fewest agents that solve the task; more agents = more latency and cost.

**8. Bring down P95 latency in RAG**

Trace to find the slow stage. Common fixes: parallel retrieval, smaller candidate set for reranking, faster reranker or model, streaming, prompt and result caching, timeouts with fallback, connection pooling.

## AI/ML Engineer

Posted on LinkedIn by Akhila G.
Linked page: https://www.aidemy.co.in/blogs/accenture-ai-ml-engineer-interview-experience

### Round 1: Technical

**1. Supervised, unsupervised and reinforcement learning**

Labelled examples (spam filter); find structure without labels (customer clustering); learn actions from reward (game agent).

**2. How SVM works and the kernel trick**

SVM finds the maximum-margin boundary. A kernel computes similarity in a higher-dimensional space without building it, so non-linear data becomes separable.

**3. KNN and whether it has a training phase**

No real training; it stores the data and votes among the k nearest points at prediction time. Scale features; prediction is slow on big data.

**4. Stemming vs lemmatization**

Stemming chops suffixes by rule (fast, rough). Lemmatization uses vocabulary and part of speech to get the dictionary form. Use lemmas when meaning matters.

**5. Transformer architecture and self-attention**

Tokens become embeddings plus position information. Self-attention lets each token weigh the others, followed by feed-forward layers with residuals and normalization. Attention captures long-range context and runs in parallel. Encoder-only (BERT), decoder-only (GPT), encoder-decoder (T5).

**6. Why an LLM if a vector database has the documents**

The database returns similar passages, not an answer. The LLM reads them, combines facts across chunks, resolves the question and writes a response. If users only need to find a document, search alone is enough.

**7. Prompting techniques and improving responses**

Clear task and context, delimiters, few-shot examples, structured output, step-by-step reasoning where the model needs it, "say you don't know", and versioned prompts tested against an eval set.

**8. Evaluating a RAG application and metrics**

Retrieval: Recall@k, Precision@k, MRR, nDCG. Answer: faithfulness, answer relevance, correctness against a reference. Also latency and cost. Use RAGAS or a custom LLM judge, calibrated against human labels.

### Round 2: Technical and project

**1. Most recent project and your contribution**

Use the STAR format: Situation (problem and users), Task (your responsibility), Action (your design and code: pipeline, graph, retrieval, deploy), Result (numbers you can defend). Name one real challenge and how you solved it (for example: slow retrieval fixed by HNSW tuning and reranking top-20 to top-5). Do not claim work you did not do.

**2. Design an enterprise GenAI app with LangChain and a vector database**

SSO, tenant ID enforced in the data layer, per-document ACL filters, encryption, separate caches and logs per tenant, injection defences, audit trail, quotas, per-tenant evaluation.

**3. Containerize with Docker, deploy on Kubernetes, scale pods**

Multi-stage image, config and secrets outside the image, Deployment plus Service and Ingress, readiness and liveness probes, resource requests, autoscale on requests or queue depth (CPU is a poor signal for GPU inference), rolling or canary release.

**4. Python: preprocess data and train a model**

Split first, then a scikit-learn `Pipeline` (impute, encode, scale, model), cross-validate, report a metric that fits the problem, explain the model choice.
