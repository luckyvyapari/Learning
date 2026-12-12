# 05. Evals, Observability & Guardrails

"If you don't have evals, you're just guessing when you change a prompt or model."

## Evaluation (Evals)

### Build a Golden Dataset
- Collect 30–100+ real, representative inputs (including edge cases and past production failures) with expected outputs or grading criteria.
- Run evals automatically in CI/CD before shipping prompt, chunking, or model changes.

### Types of Evaluators
1. **Deterministic / Code Checks (Fastest & Cheapest):** Valid JSON, schema compliance, regex, exact/fuzzy match, latency, token budget, tool-call correctness.
2. **Retrieval Metrics (for RAG):** Recall@K, MRR, NDCG — measure whether the right chunk was retrieved *before* blaming the LLM.
3. **LLM-as-a-Judge:** Use a strong model with a clear rubric to score faithfulness (groundedness), relevance, completeness, and tone. Calibrate against human labels.

## Observability

Log every LLM/agent trace with structured spans:
- `trace_id`, `user_id` / `tenant_id`, `prompt_version`, `model`
- Input/output tokens, **TTFT**, total latency, estimated cost
- Retrieved chunk IDs & scores (for RAG)
- Tool calls, arguments, latencies, and errors (for Agents)
- User feedback signals (thumbs up/down, edits, retries, abandonment)

## Guardrails

| Risk | Mitigation |
|---|---|
| **Hallucination** | Strict grounding prompt, citation checks, NLI/judge faithfulness check, "I don't know" fallback |
| **Jailbreak / Prompt Injection** | Input/output classifiers, instruction-data separation, least-privilege tools |
| **PII / Secret Leakage** | Redact PII/API keys before logging or sending to external LLM APIs; scan outputs |
| **Abuse / Cost Spikes** | Per-user rate limits, token quotas, `max_tokens` caps, circuit breakers |
