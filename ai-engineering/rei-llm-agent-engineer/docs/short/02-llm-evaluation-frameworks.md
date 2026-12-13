# 02. LLM Evaluation Frameworks (Short)

- **Goal:** Measure LLM/agent quality objectively on every release instead of relying on manual spot checks.
- **How:** Maintain a **golden dataset** and run deterministic checks (Pydantic schema, exact IDs/numbers) + **Ragas / DeepEval / MLflow** metrics (faithfulness, context recall) in CI.
- **Real-world use case:** Verifying a prompt or model change doesn't regress invoice-extraction accuracy before deploying to production.
