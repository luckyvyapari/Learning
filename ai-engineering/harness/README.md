# Agent Harness

> **Core equation:** `Agent = Model + Harness`
>
> The **model** only reads text and writes text. The **harness** is all the software around the model that connects it to tools, files, memory, permissions, sandboxes, verification, and limits.

A stronger harness often improves reliability, safety, and cost more than switching to a larger model.

---

## Inside This Folder

| File | What It Covers |
|---|---|
| [01-harness-architecture-and-loop.md](./01-harness-architecture-and-loop.md) | Complete breakdown of harness components, the turn-by-turn execution loop, Harness vs Sandbox, context compaction, memory, hooks, sub-agents, and Agent vs Eval vs Test harnesses |
| [02-coding-agent-and-production-patterns.md](./02-coding-agent-and-production-patterns.md) | Production blueprints: Coding-Agent CLI design, precise patch edits, verification-and-retry loops, hallucination defense layers, and tool-level security against jailbreaks |
| [code/](./code/) | Runnable Python agent harness example with ASD-STE100 Simplified Technical English comments |
| [interview/](./interview/) | Real interview Q&As, what interviewers actually look for, and lessons distilled from `live-interview-question-answer/` |

---

## Quick Mental Model

| Layer | Car Analogy | AI Equivalent |
|---|---|---|
| **Model** | Engine (generates power) | LLM (generates text / tool requests) |
| **Harness** | Body, steering, brakes, fuel line | Loop, tools, schemas, permissions, context, retries, logs |
| **Sandbox** | Crash cage / speed limiter | Isolated container/filesystem/network boundary inside the harness |
| **Instructions** | Road signs & map | System prompt, project rules, user prompt |
