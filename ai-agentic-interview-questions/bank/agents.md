# Agents, MCP, memory and frameworks: questions and answers

**What is an AI agent, and how is it different from a plain LLM app?**
An LLM app maps input to output. An agent runs a loop: the model picks an action, calls a tool, reads the result and continues until a stop condition. It needs tools, state, limits and observability.

**AI Agent vs Agentic AI?**
Usage varies. Commonly: an agent is one component that acts with tools; agentic AI is a system with planning and autonomy, often several agents. State your definition first.

**When should you not build an agent?**
When the steps are known. A fixed chain is cheaper, faster and testable. Use an agent when the path depends on intermediate results.

**LangChain vs LangGraph: when to use each?**
LangChain: model, tool and retriever integrations, and a standard agent. LangGraph: explicit state graph with branches, loops, checkpoints and human approval. Current LangChain agents run on LangGraph.

**LangChain vs LangGraph vs Semantic Kernel?**
Semantic Kernel is Microsoft's SDK, strong for .NET and Azure shops; Microsoft now directs new agent work to Microsoft Agent Framework. Choose by language, team and need for explicit control. Also know CrewAI (role-based crews) and AutoGen.

**How would you build an agent with LangGraph?**
Define typed state, nodes (model, tools, validation), conditional edges, a step limit, a checkpointer, and an interrupt before risky actions. Trace and evaluate it.

**What is tool calling, and how do you make it reliable?**
The model returns a tool name and arguments; your code executes it. Make it reliable with strict JSON schema, clear descriptions, argument validation, timeouts, retries with backoff, errors the model can act on, and few tools per step.

**How do you make tool calls idempotent?**
Generate an idempotency key per intended action and store it with the result. A retry with the same key returns the stored result and does not repeat the side effect (no double refund).

**The agent is stuck calling tools in a loop. What do you do?**
Read the trace. Add max steps and a token or cost budget, detect repeated identical calls, return clearer tool errors, fix ambiguous tool descriptions, and provide a "give up and escalate" path.

**The agent keeps picking the wrong tool. How do you debug?**
Look at the exact prompt and tool list. Merge overlapping tools, write when-to-use and when-not-to-use descriptions, route to a smaller tool set, and add the failing cases to an eval set.

**What is MCP, and how does it work?**
Model Context Protocol is an open standard for connecting AI apps to tools and data. A host runs clients; each client talks to a server over JSON-RPC. Servers expose tools, resources and prompts. Transports: stdio for local, Streamable HTTP for remote (the older HTTP+SSE transport is deprecated).

**MCP vs tool calling?**
Tool calling is how the model asks for an action. MCP is how an app discovers and reaches tools through a common protocol. They work together.

**If you already have function calling, why add MCP?**
Reuse one integration across many apps, let other teams ship servers independently, and get standard discovery and auth. For a few in-app functions, plain tool calling is enough.

**MCP vs A2A?**
MCP connects an agent to tools and data. A2A connects agents to other agents (discovery through agent cards, task exchange). They are complementary.

**Too many tools are burning context. What do you do?**
Load tool schemas on demand (tool search), group tools by domain behind a router, shorten descriptions.

**Why multiple agents instead of one (why two agents)?**
Only for a concrete reason: separate tool sets or permissions, context isolation, parallel work, or different models. Otherwise one agent is simpler. Give your own measured reason.

**How do multiple agents communicate and share memory?**
Shared typed state or a store, structured handoff messages, a supervisor that routes. Scope memory per user and per agent, and log every write.

**How do you handle conflicts between agents?**
Give each field one owner, define precedence (for example, the verified source wins), let a supervisor or judge step decide, and escalate to a human when unresolved.

**How do you manage memory in AI agents?**
Working (current context), episodic (past events), semantic (facts and preferences), procedural (how to do tasks). Summarize, expire, handle conflicting facts by recency and source, and isolate by user.

**How do you design human-in-the-loop approval?**
Classify actions by risk. Pause before irreversible ones, save a checkpoint, show the approver the exact action and arguments, resume or cancel, and keep an audit log.

**How would you design a Root Cause Analysis agent?**
Inputs: alerts, logs, metrics, deploy history, runbooks. Read-only tools first. Steps: scope the incident, form hypotheses, gather evidence for each, rank with citations, propose a fix. A human approves any change. Evaluate on past incidents.

**Which prompt engineering techniques do you use?**
Clear task and context, delimiters, few-shot examples, structured output, step-by-step reasoning where the model needs it, "say you don't know", and versioned prompts tested against an eval set.

**What is Human-in-the-loop vs autonomy trade-off?**
More autonomy saves time and raises the cost of a wrong action. Set autonomy per action, not per system.
