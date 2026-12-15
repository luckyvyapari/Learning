# 04. AI Agents & Agent Harness

An **Agent** is an LLM running inside a **control loop** that can observe state, decide which tool to call, execute the tool, and iterate until a goal is met.

## Generative AI vs AI Agents vs Agentic AI

### 1. Generative AI
- **What it does:** Generates fresh text, images, code, audio, or video from a prompt. ([IBM](https://www.ibm.com/think/topics/agentic-ai-vs-generative-ai), [YouTube Short](https://www.youtube.com/shorts/QAQgVssGa8s))
- **How it works:** Mostly reactive—you ask, it answers or drafts, and it waits for your next prompt. ([Databricks](https://www.databricks.com/blog/agentic-ai-vs-generative-ai), [IIT KGP](https://online.iitkgp.ac.in/blog/generative-ai-vs-agentic-ai))
- **Best for:** Brainstorming, writing drafts, summarizing notes, and generating visuals or code snippets. ([Coursera](https://www.coursera.org/articles/generative-ai-vs-agentic-ai), [Databricks](https://www.databricks.com/blog/agentic-ai-vs-generative-ai))

### 2. AI Agents
- **What it does:** Executes concrete tasks by connecting to external tools, APIs, calendars, or databases.
- **How it works:** Follows instructions, checks real-time info, makes bounded decisions, and completes a defined job (like checking flight prices or looking up a customer order).
- **Best for:** Task-specific automation where the AI needs to pull live data or trigger a specific action. ([GeeksforGeeks](https://www.geeksforgeeks.org/artificial-intelligence/gen-ai-vs-ai-agents-vs-agentic-ai/), [YouTube](https://www.youtube.com/shorts/iUHV6doTmVM))

### 3. Agentic AI
- **What it does:** Pursues a broader goal end-to-end by breaking it into steps, choosing tools, checking results, and adjusting when plans change. ([Red Hat](https://www.redhat.com/en/topics/ai/agentic-ai-vs-generative-ai))
- **How it works:** Acts as an orchestration layer—often coordinating multiple AI agents, memory, and feedback loops with minimal hand-holding. ([DPU](https://dypsst.dpu.edu.in/blogs/generative-ai-vs-ai-agents-vs-agentic-ai), [Databricks](https://www.databricks.com/blog/agentic-ai-vs-generative-ai), [Red Hat](https://www.redhat.com/en/topics/ai/agentic-ai-vs-generative-ai))
- **Best for:** Multi-step workflows across systems, like rebooking a delayed trip within budget or triaging IT incidents.

| Aspect | Generative AI | AI Agent | Agentic AI |
|---|---|---|---|
| **Scope** | Single-turn content generation | A **single autonomous unit** (1 LLM + loop + tools + memory) handling a scoped task | The **overall system/paradigm** where multiple agents, workflows, and tools collaborate toward a broad goal |
| **Autonomy** | Reactive (prompt -> response) | Executes a task within defined tool & step limits | Plans, decomposes goals, delegates across sub-agents, reflects, and adapts over longer horizons |
| **Architecture** | `Prompt -> LLM -> Output` | `Prompt -> LLM -> Tool -> Observe -> Repeat` | Multi-agent orchestration (planner, executor, verifier/evaluator, memory, HITL gates) |
| **Example** | Summarizing an invoice PDF | An invoice-extraction agent that reads a PDF, validates GSTIN, and flags mismatches | An end-to-end finance ops platform where extraction, reconciliation, and approval/alert agents coordinate |

- **Interview 1-Liner:** *"Generative AI creates content reactively; an **AI Agent** is a single LLM-in-a-loop with tools solving a specific task; **Agentic AI** is the broader multi-step/multi-agent system design—planning, tool orchestration, memory, reflection, and guardrails—that lets AI achieve complex end-to-end outcomes."*
- **Simple Hinglish:** **Generative AI** = prompt pe content banana; **AI Agent** = ek single worker (model + tools + loop) jo ek kaam karta hai; **Agentic AI** = poori autonomous team/system design jahan planning, reflection, aur multiple agents milkar bada goal complete karte hain.

## Workflow vs Agent

- **Workflow (Deterministic):** Fixed code paths (`step A -> step B -> step C`) with LLM calls at specific nodes. Predictable, cheap, easy to test. **Prefer this when steps are known.**
- **Agent (Dynamic):** The LLM chooses which tools to call and how many steps to take. Use when the path depends on runtime discoveries (coding, investigation, open-ended research).

## What is an Agent Harness?

The **harness** is the non-LLM software wrapping the model that makes it reliable and safe:
- **Tool Registry & Schemas:** Clear tool names, typed JSON parameters, concise descriptions.
- **Execution Loop:** Calls LLM -> parses tool call -> runs tool -> appends result -> repeats with **max-step / budget caps**.
- **Sandboxing & Permissions:** Isolated filesystem/container/network; approval gates before destructive or external writes.
- **State & Memory:** Conversation history, scratchpads, compaction when context grows too large.
- **Error Recovery:** Catching malformed tool arguments or tool timeouts and returning actionable error messages so the model can self-correct.

## Model Context Protocol (MCP)

- **MCP** standardizes how AI applications connect to external tools, resources, and prompts over a uniform client-server protocol—avoiding custom N×M integrations for every tool and agent.

## Production Guardrails for Agents

1. **Always bound loops:** Set `max_iterations`, `max_tokens`, and wall-clock timeouts.
2. **Idempotent tools:** Retrying a tool call after a network blip should not double-charge or duplicate records.
3. **Human-in-the-loop (HITL):** Require explicit confirmation for irreversible actions (sending emails, deleting data, payments, production deploys).
4. **Keep it single-agent first:** Add subagents only when context isolation or parallel independent work genuinely requires it.
