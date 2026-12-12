# 04. AI Agents & Agent Harness

An **Agent** is an LLM running inside a **control loop** that can observe state, decide which tool to call, execute the tool, and iterate until a goal is met.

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
