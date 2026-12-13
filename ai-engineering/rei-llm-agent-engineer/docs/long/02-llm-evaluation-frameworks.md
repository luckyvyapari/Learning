# 02. LLM Evaluation Frameworks (Long)

## Why Manual Review Fails
Manual "vibe checks" break as soon as you change a prompt, swap a model, or update chunking. Production agents require **automated, repeatable evaluations** on every release.

## Layered Evaluation Strategy
1. **Golden Dataset:** Curated set of 50–200 real inputs with expected structured outputs, reference facts, or tool-call trajectories.
2. **Deterministic Checks (Fast & Cheap):** Schema validity (Pydantic), exact match on numbers/IDs/GSTINs, regex format, and latency/cost budgets.
3. **LLM-as-a-Judge & Frameworks:**
   - **Ragas:** Measures RAG-specific metrics—*faithfulness* (no hallucination beyond context), *answer relevance*, and *context precision/recall*.
   - **DeepEval / MLflow Evaluate:** Runs unit-test-style assertions (`assert_test`) in CI/CD before merging prompt or model changes.

## Real-World Use Case
Before upgrading an agent from a 70B model to a faster 8B model, run the CI eval suite on 150 historical invoices to verify extraction accuracy stays ≥ 95% while cutting latency by 60%.
