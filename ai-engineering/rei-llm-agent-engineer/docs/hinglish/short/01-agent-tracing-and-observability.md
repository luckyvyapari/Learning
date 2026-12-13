# 01. Agent Tracing & Observability (Hinglish Short)

- **Goal:** Yeh record rakhna ki agent ne *kyun* yeh output diya, aur har step ki latency/cost track karna.
- **Kaise:** Har request ko ek `trace_id` do aur **OpenTelemetry**, **MLflow Tracing**, ya **LangSmith** se retrieval, LLM calls, aur tool steps log karo.
- **Real-world use case:** Kisi finance/tax agent ne invoice kyun flag kiya — `trace_id` se exact docs, prompt, aur tool output audit karna.
