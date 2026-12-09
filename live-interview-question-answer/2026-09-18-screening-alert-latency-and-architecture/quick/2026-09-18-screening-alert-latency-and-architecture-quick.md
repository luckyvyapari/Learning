# Screening Round: Alert Latency, Lambda and Monolith vs Microservices: Quick Guide

Interview date: 2026-09-18. Fast revision. Full explanation: [2026-09-18-screening-alert-latency-and-architecture-long.md](../long/2026-09-18-screening-alert-latency-and-architecture-long.md).

Tags: system-design, caching-queues-search, behavioral-hr

## Main question
"Tell me about your most important technical decisions: problem, options, choice." Then Lambda, monolith vs microservices, a product-thinking story, career fit.

**Answer in one line:** a deterministic **rule-book alert pipeline** whose latency fell from tens of seconds to about 1.5 seconds by **batching queries, chunking in parallel, and precomputing into Redis**, on Lambda, built **monolith first, services when evidence says so**.

## System to draw
Fixed stock universe, ingest sources, ML sentiment, numbers in Elasticsearch, price service, **rule book** makes signals, **per-user config** applied at read time, dashboard plus email via queue. **No AI in the signal path.**

## Latency fixes in order
1. **N+1 queries** to **one aggregation query**, batched price call.
2. **Chunk** the list (about 33 per page), run in **parallel**, render as each returns.
3. **Cron every 15 min** into **Redis, TTL 15 min**. About **1.5 s**.

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | Biggest latency? | Per-item queries and third-party price calls. Batch, chunk, precompute, cache |
| 2 | Race conditions in the cache? | **Stampede**, **torn update** (swap a versioned key), per-user data in shared keys, failed refresh (serve last good copy), two refresh jobs (lock) |
| 3 | Why no AI in alerts? | A wrong signal means a wrong investment. Rules are exact and auditable. AI only in a separate assistant |
| 4 | Per-user thresholds? | Store shared numbers. Apply each user's config when computing the signal. Include config version in cache keys |
| 5 | Data source licence? | Check commercial terms. Use a licensed vendor. Keep one adapter so you can swap |
| 6 | Why Lambda? | No servers, auto scale, pay per use, good for independent jobs. Limits: 15-minute max, cold starts, DB connections, needs a trigger |
| 7 | Cron on Lambda? | A **scheduler triggers** Lambda (EventBridge). It cannot stay running. Long or steady jobs use containers |
| 8 | Monolith or microservices? | **Modular monolith first.** Extract for independent scaling, isolation, different team or runtime, shown by observability |
| 9 | Non-technical reasons? | Team size and skills, business model, time to market, compliance, hiring |
| 10 | Product story? | Alerts first on the dashboard. Cut clutter. Summariser for 10,000 documents. Add a number |

## What went wrong in the interview
- "No race conditions" and "cron cannot run in Lambda" were both too absolute.
- Weak on asset classes beyond equities.
- Product story had no numbers.

## Words in 10 seconds
- **N+1:** one query per item instead of one for all.
- **TTL:** cache lifetime.
- **Stampede:** many rebuilds when a key expires.
- **Rule book:** fixed rules, no model.
- **Modular monolith:** one deploy, clean internal modules.

## Say-it-aloud rules
1. Draw the system on one page first.
2. Give numbers for before and after.
3. Name the pattern and the trade-off.
4. Never say "no problems": list the cases you checked.
5. Ask about the first 90 days.

## Mistakes to avoid
- Heavy calculation on every request.
- Cache without failure plan.
- AI where exactness matters.
- Microservices too early.
- Unlicensed data feed.
