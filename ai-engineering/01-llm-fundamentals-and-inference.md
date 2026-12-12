# 01. LLM Fundamentals & Inference

## Core Concepts

- **Tokens:** Text is split into subword units (~3–4 characters or ~0.75 words in English). Both cost and context limits are measured in tokens, not characters.
- **Context Window:** Maximum tokens a model can process in one call (`input tokens + output tokens`). Filling a huge context increases latency, cost, and "lost in the middle" attention degradation.
- **KV Cache:** During autoregressive generation, keys and values for previous tokens are cached so the model doesn't recompute attention over the whole prompt for every output token. Keeping static prefixes (system prompt, tool definitions) at the **start** of the prompt maximizes **prompt cache hits**.

## Sampling & Decoding Parameters

| Parameter | What It Controls | Typical Setting |
|---|---|---|
| `temperature` | Randomness of next-token selection (`0` = deterministic/greedy) | `0.0–0.2` for extraction/coding; `0.7+` for creative |
| `top_p` | Nucleus sampling: keep smallest set of tokens whose probabilities sum to `p` | `0.9–1.0` (usually tune `temperature` OR `top_p`, not both) |
| `max_tokens` | Hard cap on generated output tokens | Always set explicitly to prevent runaway cost |
| `stop` | Stop sequences that halt generation early | Useful for delimiters / custom formats |

## Structured Outputs

- Never rely on regex/string parsing of free-form prose for production pipelines.
- Use **JSON Schema / Structured Outputs** (constrained decoding) when supported by the provider, combined with **Pydantic / Zod** validation + automatic retry with error feedback on schema mismatch.

## Inference Latency Metrics

- **TTFT (Time To First Token):** How long the user waits before streaming starts. Driven by **prefill** (input token count, prompt caching) and queue time.
- **TPOT (Time Per Output Token) / ITL (Inter-Token Latency):** Speed of token generation during **decode** (memory-bandwidth bound).
- **Total Latency:** `TTFT + (TPOT * output_tokens)`.
- **How to reduce latency:**
  1. Stream responses via **SSE** so perceived latency equals TTFT.
  2. Keep prompts lean; move static instructions first for **prefix caching**.
  3. Route simple tasks (classification, extraction, routing) to **small/fast models** and reserve frontier models for complex reasoning.
  4. Use **parallel tool/LLM calls** instead of sequential chains where steps are independent.
