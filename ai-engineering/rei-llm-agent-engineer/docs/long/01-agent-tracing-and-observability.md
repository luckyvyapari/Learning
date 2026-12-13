# 01. Agent Tracing & Observability (Long)

## Why It Matters
In enterprise AI (especially finance, tax, and compliance), returning an answer is not enough—you must **prove why the agent produced each result**, debug multi-step failures, and track token cost and latency per step.

## Core Architecture
1. **Trace & Span Model:** Every user request gets a unique `trace_id`. Each step inside the agent loop—prompt build, retrieval, LLM call, tool execution, Pydantic validation—is recorded as a child **span** with `start_time`, `latency_ms`, `model`, `tokens_in`, `tokens_out`, and `status`.
2. **Tools Used in Production:**
   - **OpenTelemetry (OTel):** Vendor-neutral standard for exporting traces to Grafana Tempo, Datadog, or Jaeger.
   - **LangSmith / MLflow Tracing:** Purpose-built UIs to inspect prompts, retrieved chunks, tool arguments, and step-by-step agent state.
3. **Explainability & Audit Trail:** Store `{trace_id, user_id, prompt_version, retrieved_doc_ids, tool_calls, final_output, cost_usd}` so compliance or client teams can audit any decision.

## Real-World Use Case
When an Indirect Tax agent flags an invoice exception, an engineer or auditor opens the `trace_id` in MLflow/LangSmith to see the exact GST rule retrieved, the LLM prompt/response, and the tool validation step that triggered the flag.
