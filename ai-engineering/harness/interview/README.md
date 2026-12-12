# Agent Harness Interview Prep

This folder distills real interview questions, strong answers, and candidate gaps from [`live-interview-question-answer/`](../../../live-interview-question-answer/README.md).

## What Interviewers Actually Test

1. **Precision over buzzwords:** Don't call a 1-step LangChain prompt a "fully autonomous agent." Clearly distinguish **prompt wrapper**, **guided workflow**, and **looping agent**—and explain *why* you chose the simpler one when traceability matters.
2. **Knowing the whole harness, not just the model:** Explain the loop, tool schemas, permissions, sandbox, context compaction, verification, observability, and evals.
3. **Clear boundaries (Harness vs Sandbox):** Harness = control plane around the model; Sandbox = isolated execution environment inside it.
4. **Honesty about guarantees:** Never claim "100% no hallucination" or "prompt filters stop all jailbreaks." Explain layered validation, **numbers computed by code**, abstain/fallback paths, and **tool-level access control**.
5. **Closing the loop:** For coding agents, don't stop at CLI UX (slash commands, MCP)—explain how **edits are patched**, how **tests/linters verify** changes, and what **step/cost limits** stop runaway loops.

## Files

- [harness-interview-qa.md](./harness-interview-qa.md) — Top cross-questions with strong answers, candidate mistakes, and links to full interview guides.
