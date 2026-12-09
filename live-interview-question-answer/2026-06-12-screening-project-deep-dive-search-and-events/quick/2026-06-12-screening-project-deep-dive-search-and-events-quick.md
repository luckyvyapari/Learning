# Screening Round: Project Deep Dive, Search Engine, Events and Delivery Risk: Quick Guide

Interview date: 2026-06-12. Fast revision. Full explanation: [2026-06-12-screening-project-deep-dive-search-and-events-long.md](../long/2026-06-12-screening-project-deep-dive-search-and-events-long.md).

Tags: caching-queues-search, databases-sql, system-design

## Main question
Walk through your recent project (alerts on serverless functions plus a search database), then database choice, real-time alerts, events, CI/CD, and delivery risk.

**Answer in one line:** lead with a left-to-right picture and your ownership, choose databases by **data volume and query shape**, split alerts into **get data, decide, deliver**, make events **idempotent with retries and a DLQ**, and tell stakeholders **early** when delivery slips.

## Project story shape
Product in one line, who asked, teams (data builds models, platform consumes), picture (dashboard, functions, search DB, price API, config DB, delivery), your part, phases and months, performance fixes, number.

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | Stable under many requests? | Auto scaling functions, clusters. Add monitoring, load test, growth plan. "No crash yet" is not a plan |
| 2 | Why a search database with 100 customers? | Data volume and read-heavy aggregations over millions of documents, full-text and fuzzy search, shards and replicas. Not the customer count |
| 3 | SQL vs NoSQL? | Relational for structured data, joins, transactions. NoSQL for flexible, huge, search and events. Use both |
| 4 | Micro front end? | Separately deployed UI pieces. Used to share components across white-label and internal dashboards. A shared library may be enough |
| 5 | Real-time alerts? | Get data (batch, cache, stream), decide (per-user rules), deliver (email, then SSE, WebSocket or push). Dedupe |
| 6 | SSE vs WebSocket? | SSE for one-way alerts, simple. WebSocket if you need two-way |
| 7 | Code to cloud? | Actions run tests, preview environment per pull request, merge to dev, auto pull request to production, deploy |
| 8 | Undelivered messages? | At-least-once, idempotent consumers, backoff retries, **DLQ**, ack after success, outbox, watch queue depth |
| 9 | Delivery day, work pending? | Communicate early, cut to smallest useful release, phase behind a flag, reset expectations, fix the cause |
| 10 | Caching? | Redis. Say what, TTL, invalidation, what happens if it is down |

## What went wrong in the interview
- First answer was long and mixed layers.
- "100 customers" question answered by history, not reasons.
- Real-time feed answered vaguely.
- Event-driven answer ended at DLQ.

## Words in 10 seconds
- **Inverted index:** word to documents list.
- **Aggregation:** group and count in the database.
- **SSE:** server pushes over one HTTP connection.
- **DLQ:** parking place for failed messages.
- **Idempotent:** same message twice, same result.

## Say-it-aloud rules
1. Picture first, details after.
2. Reason from the access pattern.
3. Name the three jobs: get, decide, deliver.
4. Never end an event answer at "DLQ".
5. Report delays before delivery day.
6. Test audio, speak slowly.

## Mistakes to avoid
- Database by fashion.
- No monitoring.
- Polling per user.
- WebSocket by default.
- Non-idempotent consumers.
- Late bad news.
