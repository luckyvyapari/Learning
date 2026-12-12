# Agent Harness

## What Is a Harness?

A **harness** is the software that wraps around an AI model so it can do real work safely.

```text
Agent = Model + Harness
```

- **Model** = the thinking part (reads text and writes text).
- **Harness** = everything else around the model (tools, files, memory, permissions, sandbox, verification, and limits).

A stronger harness often improves reliability, safety, and cost more than a larger model.

## Simple Analogy

Think of a **car**:
- The **model** is the **engine**. It makes power, but an engine alone cannot drive.
- The **harness** is the **rest of the car**: the steering wheel, brakes, fuel line, and dashboard. It connects the engine to the road and keeps the driver safe.

## Why a Model Needs a Harness

An AI model can only read text and write text. By itself, a model **cannot**:
- open or edit files,
- run commands or tests,
- remember past sessions, or
- stop itself from making unsafe changes.

The harness does all of these jobs for the model.

## What a Harness Does (in 6 Steps)

1. **Builds the prompt:** Packs your task, rules, history, and tool list into one message.
2. **Calls the model:** Sends the prompt and reads the reply from the model.
3. **Checks permissions:** Decides if an action is allowed, needs your approval, or is blocked.
4. **Runs tools in a sandbox:** Executes safe actions (such as reading a file inside a locked folder).
5. **Verifies and compacts:** Runs checks (such as tests) and cuts old messages when the context grows too large.
6. **Loops with limits:** Sends the tool result back to the model and repeats until the task finishes, or until a step, token, or cost limit stops it.

---

## Inside This Folder

| File | What It Covers |
|---|---|
| [01-harness-architecture-and-loop.md](./01-harness-architecture-and-loop.md) | Complete breakdown of harness components, the turn-by-turn execution loop, Harness vs Sandbox, context compaction, memory, hooks, sub-agents, and Agent vs Eval vs Test harnesses |
| [02-coding-agent-and-production-patterns.md](./02-coding-agent-and-production-patterns.md) | Production blueprints: Coding-Agent CLI design, precise patch edits, verification-and-retry loops, hallucination defense layers, and tool-level security against jailbreaks |
| [code/](./code/) | Runnable Python and LangGraph/LangChain harness examples (core demos + real-world support refund examples) with ASD-STE100 comments |
| [interview/](./interview/) | Real interview Q&As, what interviewers actually look for, and lessons distilled from `live-interview-question-answer/` |

## Real-World Example: Customer Support Refund Agent

Imagine an online store support bot. A customer asks: *"Please refund my order."*

The **model** reads the ticket and writes replies. The **harness** protects the company money:
1. **Lookup tool (`allow`):** Reads the order amount and date from the database.
2. **Policy rule in code:** Blocks refunds when the order is older than 30 days (not by prompt alone).
3. **Permission gate (`ask`):** Asks a human to approve refunds over \$50.
4. **Audit log:** Records every refund action for review.

See both working code versions in [`code/real_world_simple.py`](./code/real_world_simple.py) (simple Python) and [`code/real_world_langchain.py`](./code/real_world_langchain.py) (LangChain + LangGraph).

---

## Quick Mental Model

| Layer | Car Analogy | AI Equivalent |
|---|---|---|
| **Model** | Engine (generates power) | LLM (generates text / tool requests) |
| **Harness** | Body, steering, brakes, fuel line | Loop, tools, schemas, permissions, context, retries, logs |
| **Sandbox** | Crash cage / speed limiter | Isolated container/filesystem/network boundary inside the harness |
| **Instructions** | Road signs & map | System prompt, project rules, user prompt |
