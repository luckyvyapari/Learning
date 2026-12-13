# 01. Agent Tracing & Observability (Short)

- **Goal:** Record *why* an agent produced each output and pinpoint latency/cost per step.
- **How:** Assign a `trace_id` per request and log child spans for retrieval, LLM calls, tool execution, and validation using **OpenTelemetry**, **MLflow Tracing**, or **LangSmith**.
- **Real-world use case:** Auditing why a finance/tax agent flagged an invoice by inspecting the exact retrieved docs, tool inputs, and model output for that `trace_id`.
