# AI Startup Intro Call: Agentic Alerts, Evals, RAG, Memory and the Agent Harness: Quick Guide

Interview date: 2026-09-03. Fast revision. Full explanation: [2026-09-03-ai-startup-intro-call-agentic-alerts-evals-rag-and-agent-harness-long.md](../long/2026-09-03-ai-startup-intro-call-agentic-alerts-evals-rag-and-agent-harness-long.md).

Tags: ai-llm-agents, system-design

## Main question
"Tell me your deepest project. Is it truly agentic? Have you built a full agent stack (harness, memory, orchestration)? Why change?"

**Answer in one line:** **tell one story with a number, name the level honestly (wrapper, workflow or agent), describe the harness parts, show evals, and give a plan for what you have not built.**

## Harness in short
Orchestrator, agent loop (model, tool, result), typed tools, short and long memory, step and cost limits, state store, traces, evals, sandboxed runs with scoped credentials.

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | Deepest project? | Alerts for 30 then 100 stocks: over 10 s latency, fixed with search tuning, cache, parallel calls. End with a number |
| 2 | Truly agentic? | Model plus orchestration plus tools plus citations. Closer to a guided workflow, on purpose for traceability |
| 3 | Wrapper vs agent? | Wrapper: one call. Workflow: fixed steps. Agent: model picks steps in a loop |
| 4 | Memory? | Short-term per session, long-term across sessions. Decide what to forget |
| 5 | Controls on an agent? | Max steps, cost and time budget, validation, human approval for risky actions |
| 6 | Isolation? | Per-run sandbox, least privilege, no shared secrets |
| 7 | How do you pick models? | Eval set comparing cost and quality |
| 8 | RAG not built? | Chunk, embed, store, retrieve, rerank, cite. Plan to start with alert reasons |
| 9 | Why change? | Pull: AI-native work, new learning curve, stay hands-on. Never blame |
| 10 | Next round? | Whiteboard design from a use case, pseudo-code, first principles. No coding task |

## What went wrong
- "It is an LLM only."
- No final number for the project.
- "Yet to learn RAG" with no plan.
- No from-scratch agent to mention.

## Words in 10 seconds
- **Harness:** code around the model.
- **Orchestration:** which step runs next.
- **Eval:** repeatable quality test.
- **Citation:** claim linked to source.
- **Sandbox:** isolated run.

## Say-it-aloud rules
1. One story, one number.
2. Honest label, then the trade-off.
3. Limits on every loop.
4. Evals before release.
5. "Not yet, here is my plan."
6. Positive reasons for leaving.

## Mistakes to avoid
- Wrapper called agent.
- Unlimited agent loops.
- Memory with no forgetting.
- No citations on financial claims.
- Broad agent credentials.
