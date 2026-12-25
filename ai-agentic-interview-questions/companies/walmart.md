# Walmart

## Agentic AI Engineer

Posted on LinkedIn by Chandra Sekhar.
Linked page: https://lnkd.in/e6D5htrp

### Round 1: Technical and project

**1. Architecture of an agentic application you built**

Layers: ingestion pipeline (load, clean, chunk, embed, store) -> retrieval layer (vector + keyword search, reranker) -> agent orchestration (LangGraph state graph with nodes for routing, retrieval, tool calls, answer generation) -> API layer (FastAPI, streaming) -> storage (Postgres with pgvector, Redis for cache and session state) -> observability (traces, token counts). Say which layer you own and why each piece exists.

**2. Agentic AI vs traditional RAG**

RAG is a retrieval pattern, often one fixed pass. An agent decides the steps: whether to retrieve, which tool, whether to try again. Agentic RAG is retrieval inside that loop. Use it for multi-step questions; it costs more latency and tokens.

**3. LangChain vs LangGraph**

LangChain: model, tool and retriever integrations, and a standard agent. LangGraph: explicit state graph with branches, loops, checkpoints and human approval. Current LangChain agents run on LangGraph.

**4. Enterprise document-based RAG system**

SSO, tenant ID enforced in the data layer, per-document ACL filters, encryption, separate caches and logs per tenant, injection defences, audit trail, quotas, per-tenant evaluation.

**5. Vector search vs hybrid search**

Dense: embeddings, matches meaning, weak on IDs and rare terms. Sparse: BM25 or learned sparse (SPLADE), matches terms, weak on synonyms. Hybrid: run both, fuse with Reciprocal Rank Fusion, then rerank.

**6. Retrieval accuracy and hallucinations**

Fix parsing, then chunking, then add hybrid search, metadata filters, reranking and query rewriting. Change one thing at a time and measure Recall@k on a labelled set.

**7. Document updates in a vector database**

Stable document and chunk IDs, content hashes, change events or scheduled sync, upsert changed chunks, delete removed ones. Version the index and embedding model; changing the model means re-embedding everything into a new index, then switching.

### Round 2: System design and coding

**1. Agentic search engine for enterprise users**

Permission-aware connectors and hybrid index, a planner that splits the question, iterative search tools, reranking, cited answer, budgets and evaluation.

**2. Multi-agent architecture for complex workflows**

Patterns: supervisor (one router agent delegates to specialists), pipeline (planner -> researcher -> writer), or peer handoff. Communicate through shared typed state in the graph, not free-text chat between agents, so messages are structured and traceable. Give each agent a narrow role, its own tools, and a step limit. Log every handoff. Start with the fewest agents that solve the task; more agents = more latency and cost.

**3. Millions of documents and concurrent users**

Async ingestion with queues, ANN index (HNSW or IVF with quantization), sharding by tenant or domain, metadata filtering, caching, and a reranker on a small candidate set. Watch recall as the corpus grows.

**4. LLM latency and inference cost**

Trim context, summarize history, cache prompt prefixes and answers, route easy tasks to small models, limit output, batch offline work. Prove quality held with the eval set.

**5. Monitoring and evaluating agents**

Golden set, automated scorers and an LLM judge calibrated on human labels, run on each change and on sampled production traffic, with thresholds that block release.

**6. Failures in external tools and LLM APIs**

Timeouts, exponential backoff with jitter for retryable errors only, honour retry-after, circuit breaker, fallback model, idempotency for side effects, count tokens before sending.

**7. Two pointers, LCA, hash map problems**

Two pointers: move from both ends or at two speeds. LCA: recurse; a node whose two subtrees each find a target is the answer. Hash map: trade memory for O(1) lookup.

## Agentic AI Engineer (3 rounds, second report)

Posted on LinkedIn by vaibhav sable.

### Round 1: Agentic AI and LLM engineering

**1. Agent reasoning, planning, tools, observation**

The model alternates reasoning and acting: decide, call a tool, read the observation, decide again, until it can answer.

**2. Traditional RAG vs agentic RAG**

RAG is a retrieval pattern, often one fixed pass. An agent decides the steps: whether to retrieve, which tool, whether to try again. Agentic RAG is retrieval inside that loop. Use it for multi-step questions; it costs more latency and tokens.

**3. Designing multi-agent systems**

Patterns: supervisor (one router agent delegates to specialists), pipeline (planner -> researcher -> writer), or peer handoff. Communicate through shared typed state in the graph, not free-text chat between agents, so messages are structured and traceable. Give each agent a narrow role, its own tools, and a step limit. Log every handoff. Start with the fewest agents that solve the task; more agents = more latency and cost.

**4. LangGraph state, conditional edges, checkpoints**

In LangGraph, a graph has a shared typed state, nodes (functions that read state and return a partial update), and edges (fixed or conditional). The runtime runs nodes in order, merges each node's output into state using reducers, and checkpoints state after each step, so a run can resume or be replayed. Conditional edges route on state, for example "needs_retrieval" -> retrieve node, else -> answer node. Add a loop limit to avoid infinite cycles.

**5. Function calling and MCP**

Tool calling is how the model asks for an action. MCP is how an app discovers and reaches tools through a common protocol. They work together.

**6. Preventing unauthorized agent actions**

Least-privilege tools, role-based access, approval for risky actions, injection defences, budgets and step limits, traces of every call, alerts on errors, cost and unusual tool use.

### Round 2: Coding and implementation

**1. Python agent that calls tools and picks next action**

The model returns a tool name and arguments; your code executes it. Make it reliable with strict JSON schema, clear descriptions, argument validation, timeouts, retries with backoff, errors the model can act on, and few tools per step.

**2. Planner, researcher, executor workflow**

Shared state holds goal, plan, findings and results. Planner writes steps, Researcher gathers evidence with read-only tools, Executor acts, a conditional edge loops back to replan, with step limits and approval before writes.

**3. State, long-term memory and context windows**

Working (current context), episodic (past events), semantic (facts and preferences), procedural (how to do tasks). Summarize, expire, handle conflicting facts by recency and source, and isolate by user.

**4. Retries, timeouts and error recovery**

Timeouts, exponential backoff with jitter for retryable errors only, honour retry-after, circuit breaker, fallback model, idempotency for side effects, count tokens before sending.

**5. Evaluating agents beyond LLM accuracy**

Golden set, automated scorers and an LLM judge calibrated on human labels, run on each change and on sampled production traffic, with thresholds that block release.

### Round 3: System design and production

**1. Autonomous incident management system**

Ingest alerts, correlate, investigate with read-only tools, propose fixes, apply only low-risk runbook actions automatically, approval for the rest, full audit log.

**2. Policy-controlled agents, approvals, audit logs**

A policy check in code before every tool call, risk tiers, approval queue, immutable log of who approved what.

**3. Multi-agent supply chain planning**

Agents for demand, inventory and logistics over shared state, constraints enforced in code, a planner to resolve conflicts and human sign-off on orders.

**4. Reliable long-running workflows**

Resume from the last checkpoint with the same thread ID, or replay from an earlier checkpoint. Make side effects idempotent because a node can run again.

**5. Monitoring cost, latency, failures, completion**

Trace each request with model, tokens, latency and cost. Dashboard p95 latency, error rate and cost per task. Sample answers for automated and human scoring. Alert on drift.

**6. When traditional ML should replace an agent**

When the task is a stable prediction on structured data, needs low latency and cost, and must be explainable.
