# Harness Code Examples

This folder holds Python examples of an agent harness. All code comments use ASD-STE100 Simplified Technical English.

## Files

### Core Learning Demos
- [`agent_harness.py`](./agent_harness.py) — Minimal zero-dependency agent harness with a core loop, tool registry, permission check, sandbox path check, context compaction, and step/token limits.
- [`langgraph_harness.py`](./langgraph_harness.py) — LangGraph + LangChain Core version using `StateGraph`, `@tool`, `ToolMessage`, permission checks, sandbox path check, and a `verify` node.

### Real-World Customer Support Refund Examples
- [`real_world_simple.py`](./real_world_simple.py) — Simple pure Python harness for a customer support refund workflow (reads order, checks 30-day policy in code, asks human approval for refunds over \$50, logs refunds).
- [`real_world_langchain.py`](./real_world_langchain.py) — LangChain + LangGraph version of the same customer support refund workflow with an `audit` node.

## Run the Demos

Simple Python examples:

```bash
python3 agent_harness.py
python3 real_world_simple.py
```

LangChain + LangGraph examples (with `uv`, no global install needed):

```bash
uv run --with langgraph --with langchain-core python3 langgraph_harness.py
uv run --with langgraph --with langchain-core python3 real_world_langchain.py
```

Or install with `pip`:

```bash
pip install langgraph langchain-core
python3 langgraph_harness.py
python3 real_world_langchain.py
```

All scripts use mock models, so they run locally without an API key.
