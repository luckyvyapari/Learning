# Capgemini

## Agentic AI Developer

Posted on LinkedIn by Vaishnavi Bhagat, Priyanka Todkar.

### Round 1: Technical

**1. Standard RAG vs Advanced RAG**

Standard: chunk, embed, top-k, generate. Advanced adds pre-retrieval (query rewriting, expansion, routing), better retrieval (hybrid, metadata filters) and post-retrieval (reranking, compression).

**2. Hybrid search and Azure AI Search**

One index with text and vector fields; a query runs BM25 and vector search, fuses with RRF and can apply semantic ranking and security filters.

**3. LangChain vs LangGraph vs Semantic Kernel**

Semantic Kernel is Microsoft's SDK, strong for .NET and Azure shops; Microsoft now directs new agent work to Microsoft Agent Framework. Choose by language, team and need for explicit control. Also know CrewAI (role-based crews) and AutoGen.

**4. Memory management in AI agents**

Working (current context), episodic (past events), semantic (facts and preferences), procedural (how to do tasks). Summarize, expire, handle conflicting facts by recency and source, and isolate by user.

**5. Reducing hallucinations**

Causes: missing or wrong context, ambiguous prompt, model filling gaps from training data. Fixes: better retrieval, "answer only from context, else say not found", citations, lower temperature for factual tasks, a faithfulness check before returning high-risk answers.

**6. Reducing LLM response time**

- Stream tokens to the user (time-to-first-token matters more than total time).
- Run independent tool calls in parallel.
- Use a smaller model for routing and classification; large model only for final answer.
- Cache embeddings, retrieval results and frequent answers (semantic cache with a similarity threshold).
- Cut retrieved context to top-k with reranking; fewer tokens = faster prefill.
- Keep prompts stable so prompt caching works.

**Correction note:** Do not say "caching everything". Cache only with a freshness TTL and invalidation on source update.

**7. Azure AI Foundry and its features**

Microsoft's platform for models, agents, evaluation and safety, now called Microsoft Foundry.

### Round 2: Agentic AI and system design

**1. Designing multi-agent systems**

Patterns: supervisor (one router agent delegates to specialists), pipeline (planner -> researcher -> writer), or peer handoff. Communicate through shared typed state in the graph, not free-text chat between agents, so messages are structured and traceable. Give each agent a narrow role, its own tools, and a step limit. Log every handoff. Start with the fewest agents that solve the task; more agents = more latency and cost.

**2. Agent orchestration with LangGraph**

Define typed state, nodes (model, tools, validation), conditional edges, a step limit, a checkpointer, and an interrupt before risky actions. Trace and evaluate it.

**3. MCP and enterprise integrations**

Model Context Protocol is an open standard for connecting AI apps to tools and data. A host runs clients; each client talks to a server over JSON-RPC. Servers expose tools, resources and prompts. Transports: stdio for local, Streamable HTTP for remote (the older HTTP+SSE transport is deprecated).

**4. Building a Root Cause Analysis agent**

Inputs: alerts, logs, metrics, deploy history, runbooks. Read-only tools first. Steps: scope the incident, form hypotheses, gather evidence for each, rank with citations, propose a fix. A human approves any change. Evaluate on past incidents.

**5. Human-in-the-loop approval workflows**

Classify actions by risk. Pause before irreversible ones, save a checkpoint, show the approver the exact action and arguments, resume or cancel, and keep an audit log.

**6. Connecting agents to real-time enterprise data**

Expose the systems as tools or MCP servers with the user's own permissions, query live rather than copying, add timeouts and caching, and keep writes behind approval.

**7. Security and monitoring of agents in production**

Least-privilege tools, role-based access, approval for risky actions, injection defences, budgets and step limits, traces of every call, alerts on errors, cost and unusual tool use.
