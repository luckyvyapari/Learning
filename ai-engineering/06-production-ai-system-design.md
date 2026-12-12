# 06. Production AI System Design

## Prompting vs RAG vs Fine-Tuning

| Approach | Best For | Avoid When |
|---|---|---|
| **Prompting** | Task framing, reasoning, formatting, quick iteration | Knowledge changes frequently or exceeds context |
| **RAG** | Fresh, private, or large knowledge bases; citations needed | You mainly need a new output style or domain syntax |
| **Fine-Tuning** | Consistent format/style, specialized classification, distilling a large model to a small fast one | You want to inject frequently changing facts (RAG is better) |

## Core Architecture Patterns

1. **Streaming UX (SSE):** Stream tokens from the backend to the browser via Server-Sent Events so users see progress immediately.
2. **Async Background Jobs:** For slow multi-step pipelines (document analysis, batch evals, video/audio processing), return a `job_id` immediately, enqueue work (SQS / Redis / Postgres queue), and let the client poll or subscribe via SSE.
3. **Model Routing & Fallbacks:**
   - Route easy queries to fast/cheap models and hard queries to frontier models.
   - Configure provider/model fallbacks (`primary -> secondary`) with timeouts and circuit breakers for 429/5xx outages.
4. **Caching:**
   - **Exact Cache:** Hash `(model, system_prompt, input)` in Redis for deterministic extraction/classification calls.
   - **Semantic Cache:** Cache answers by embedding similarity for high-volume repetitive FAQs (careful with personalization/ACLs!).
   - **Provider Prefix Caching:** Keep static system prompts and tool schemas at the top of prompts.

## Production Readiness Checklist

- [ ] Structured outputs validated with Pydantic/Zod + bounded retries
- [ ] Timeouts, exponential backoff on 429/5xx, and fallback model configured
- [ ] Per-tenant rate limits, token budgets, and `max_tokens` set
- [ ] Golden eval suite passing for prompt/model version
- [ ] Full trace logging (tokens, latency, cost, tool calls) with PII redaction
- [ ] Retrieval ACLs enforced in the database/vector query, not in the prompt
