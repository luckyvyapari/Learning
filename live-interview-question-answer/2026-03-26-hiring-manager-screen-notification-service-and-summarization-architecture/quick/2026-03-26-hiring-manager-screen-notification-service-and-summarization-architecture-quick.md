# Hiring-Manager Screen: Notification Service Speed-Up and a Summarization Pipeline: Quick Guide

Interview date: 2026-03-26. Fast revision. Full explanation: [2026-03-26-hiring-manager-screen-notification-service-and-summarization-architecture-long.md](../long/2026-03-26-hiring-manager-screen-notification-service-and-summarization-architecture-long.md).

Tags: system-design, ai-llm-agents, caching-queues-search

## Main question
"Why did the page take 30 seconds, and how would you build a summarizer for 30,000 documents? Does it need agents?"

**Answer in one line:** **classify data by how fast it changes**, precompute and cache the stable part, bound the external calls; summarize with **map-reduce plus a cache key and job lock**; **choose a plain pipeline unless the next step needs a model decision**.

## Feedback to remember
**When asked "why", do not jump to technology.** Restate the problem, ask two questions (how often does data change, what scale, what does failure cost), then propose.

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | Why leave? | New pace and problems after three years. Say what you want |
| 2 | Why was it 30 seconds? | 70 fan-out reads plus per-ticker external price calls, cache cold |
| 3 | How to make it 1 second? | Precompute on a schedule, cache with TTL, batch price calls, bounded pool, pagination |
| 4 | What is stable vs live? | Pre-market and long-term alerts stable. Immediate sentiment and prices live |
| 5 | Where is AI here? | None. Data and performance problem |
| 6 | Summarize 30,000 documents? | Rank, batch 100 to 200, summarize, summarize the summaries |
| 7 | Avoid duplicate jobs? | Cache key and Redis lock. Attach to a running job |
| 8 | Needs an agent? | No: fixed pipeline. Agents only when the model decides the next step |
| 9 | Failures? | Timeouts, malformed output, duplicates, stale cache, hallucination, cost, silent drops |
| 10 | Cost control? | Cheap model for batches, strong model for final, sampling, caching |

## What went wrong
- Jumped to tools when asked why.
- Did not know the company.
- Proposed agents for a fixed pipeline.
- High-level answers, no failure handling.

## Words in 10 seconds
- **TTL:** how long a cache entry lives.
- **Map-reduce:** summarize parts, then combine.
- **Idempotent:** twice equals once.
- **Fan-out:** many parallel calls from one request.
- **Agentic:** model chooses the next step.

## Say-it-aloud rules
1. Problem first, tools second.
2. Ask how fast data changes.
3. Simplest design first.
4. Name failure handling.
5. Research the company first.
6. Say plainly where AI is not used.

## Mistakes to avoid
- Unbounded parallel calls to an external API.
- Cache without invalidation.
- One huge prompt.
- Agents for fixed steps.
- Silent job failures.
