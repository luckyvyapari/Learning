# Agent design: tool calling, retrieval, multi-step

| Term | Meaning |
|---|---|
| Tool calling | The model returns a tool name and arguments; your code runs it |
| Retrieval | Find relevant text first and give it to the model (RAG) |
| Multi-step | The model sees a result and chooses the next step |

Code: [tool loop](tool_loop.py) · [retrieval](retrieval.py) · [LangGraph with approval](graph_approval.py) · checked guardrails: [agent builder](../07-agent-builder/README.md)

## Choose the simplest design

1. One prompt, if one answer is enough.
2. A fixed chain, if steps are always the same.
3. An agent loop, only if the steps depend on results.
4. Several agents, only if roles really differ. More agents cost more and are harder to debug.

## Questions

**Basic**
- *Agent or chain?* A chain has a fixed path. An agent chooses its path.
- *How does the model know the tools?* Name, description and argument schema are sent with the request.

**Moderate**
- *Bad tool arguments?* Validate; return the error to the model; limit retries.
- *Endless loop?* Step limit, time limit, repeated-call check.
- *RAG steps?* Parse, chunk, embed, store, retrieve, rerank, answer with citations.
- *Keyword or vector search?* Keyword for exact IDs, vector for meaning, hybrid for both.

**Advanced**
- *Bad retrieval, how to find the cause?* Check separately: was the right chunk stored, was it retrieved, did the model use it?
- *Memory?* Short: current state. Long: stored facts, retrieved when needed, with a way to delete.
- *Tool that changes data?* Human approval, idempotency key, least permission.
- *MCP?* A standard way for an app to offer tools and data to AI clients.
