# Tech Mahindra

## AI/GenAI Lead Developer

Posted on LinkedIn by Akhila (image post; answers in caption, not read).

### Round 1: Technical and project

**1. End-to-end GenAI application architecture**

Layers: ingestion pipeline (load, clean, chunk, embed, store) -> retrieval layer (vector + keyword search, reranker) -> agent orchestration (LangGraph state graph with nodes for routing, retrieval, tool calls, answer generation) -> API layer (FastAPI, streaming) -> storage (Postgres with pgvector, Redis for cache and session state) -> observability (traces, token counts). Say which layer you own and why each piece exists.

**2. Gemini vs OpenAI**

Test both on your own eval set. Compare quality, latency, price, context length, region and data terms, and tooling. Keep the model behind a gateway so you can switch.

**3. Google Vertex AI and its capabilities**

Google Cloud's AI platform for models, pipelines and deployment; Google has been renaming parts of it, so check current product names. For RAG use its managed RAG and search services, or your own chunking with Vertex embeddings, Vector Search and Gemini.

**4. RAG using Vertex AI**

Google Cloud's AI platform for models, pipelines and deployment; Google has been renaming parts of it, so check current product names. For RAG use its managed RAG and search services, or your own chunking with Vertex embeddings, Vector Search and Gemini.

**5. LangChain vs LangGraph vs CrewAI**

LangChain: integrations and a standard agent. LangGraph: explicit stateful graph with control and checkpoints. CrewAI: role-based agent teams, quick to set up, less low-level control.

**6. MCP-based tool integrations**

Model Context Protocol is an open standard for connecting AI apps to tools and data. A host runs clients; each client talks to a server over JSON-RPC. Servers expose tools, resources and prompts. Transports: stdio for local, Streamable HTTP for remote (the older HTTP+SSE transport is deprecated).

### Round 2: System design

**1. Enterprise multi-agent architecture**

Patterns: supervisor (one router agent delegates to specialists), pipeline (planner -> researcher -> writer), or peer handoff. Communicate through shared typed state in the graph, not free-text chat between agents, so messages are structured and traceable. Give each agent a narrow role, its own tools, and a step limit. Log every handoff. Start with the fewest agents that solve the task; more agents = more latency and cost.

**2. Millions of documents in a RAG pipeline**

Async ingestion with queues, ANN index (HNSW or IVF with quantization), sharding by tenant or domain, metadata filtering, caching, and a reranker on a small candidate set. Watch recall as the corpus grows.

**3. Agent memory and state management**

Working (current context), episodic (past events), semantic (facts and preferences), procedural (how to do tasks). Summarize, expire, handle conflicting facts by recency and source, and isolate by user.

**4. Secure enterprise agents with RBAC**

Least-privilege tools, role-based access, approval for risky actions, injection defences, budgets and step limits, traces of every call, alerts on errors, cost and unusual tool use.

**5. Monitor LLM performance, latency and tokens**

Trace each request with model, tokens, latency and cost. Dashboard p95 latency, error rate and cost per task. Sample answers for automated and human scoring. Alert on drift.

**6. CI/CD and MLOps for GenAI**

Version prompts, model names, index and code together. CI runs tests and the eval set with a pass threshold. Release by canary and keep the previous version ready.

**7. Agent failures and fallback**

A gateway routes to a tested second model, degraded mode (cached answers or search only), queue non-urgent work, tell the user. Test the fallback prompts in advance.

### Round 3: Managerial

**1. Leading a team on several GenAI solutions**

Shared platform pieces, clear owners, one evaluation standard, prioritise by value and risk. Use a real example.

**2. Deciding whether a problem needs agentic AI**

When the steps are known. A fixed chain is cheaper, faster and testable. Use an agent when the path depends on intermediate results.

**3. Technical disagreements in a team**

Agree the decision criteria, test cheaply, decide, record why, and support the outcome.

**4. GenAI POC to production**

Access control, failure handling, evaluation, cost limits, latency targets, monitoring, data privacy, versioning and rollback, an owner on call.

**5. Explaining architecture to business stakeholders**

Two or three options with cost, time, risk and quality; recommend one; say what would change your choice.
