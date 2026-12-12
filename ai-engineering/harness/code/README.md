# Harness Code Examples

This folder holds Python examples of an agent harness. All code comments use ASD-STE100 Simplified Technical English.

## Files

- [`agent_harness.py`](./agent_harness.py) — Minimal zero-dependency agent harness with a core loop, tool registry, permission check, sandbox path check, context compaction, and step/token limits.
- [`langgraph_harness.py`](./langgraph_harness.py) — LangGraph + LangChain Core version using `StateGraph`, `@tool`, `ToolMessage`, permission checks, sandbox path check, and a `verify` node.

## Run the Demos

Pure Python example:

```bash
python3 agent_harness.py
```

LangGraph example (with `uv`, no global install needed):

```bash
uv run --with langgraph --with langchain-core python3 langgraph_harness.py
```

Or install with `pip`:

```bash
pip install langgraph langchain-core
python3 langgraph_harness.py
```

Both scripts use mock chat models, so they run locally without an API key.
