# System Design: Serverless Alert System: Quick Guide

Interview date: 2026-07-16. Fast revision. Full explanation, tables and SQL: [2026-07-16-system-design-alert-system-long.md](../long/2026-07-16-system-design-alert-system-long.md).

Tags: system-design, caching-queues-search, databases-sql

## Main question
"Walk us through a system you built": a **stock-alert system** (alerts every 15 minutes, on demand by date, per portfolio, with custom rules), built on **Lambda, Elasticsearch, Postgres, Redis**. Then deep cross questions.

**Answer in one line:** problem, requirements with numbers, data model, API, one diagram, problems with before and after, next steps. Pause every 5 minutes.

## Numbers (do them aloud)
- 500 users x 30 to 100 calls = about **50,000 calls a day**, about 0.6 a second, **peak about 6 a second** at market open.
- 100 stocks x 4 runs an hour x 24 = **9,600 alerts a day** (the candidate said 960: a slip).

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | Size it | Low traffic, spiky at market open. Correctness and timing are the real problem |
| 2 | CAP? | **Partition tolerance is not optional.** Choose per feature: alerts = **availability** (slightly old is fine), billing and plans = **consistency** |
| 3 | Lambda vs ECS vs EC2? | Lambda: small team, spiky, independent, per-customer. Containers: steady load, long jobs, DB connection pools, **portable to on-prem and other clouds** |
| 4 | Cold start? | Keep-warm ping is a hack. Use **provisioned concurrency**, smaller package, or **serve from cache** and keep Lambda off the hot path |
| 5 | 500 users, 5 PM delivery? | **Fan-out with a queue**: scheduler, planner finds who needs what, batches on SQS or Bull, parallel workers, rate limit, retry, DLQ, **idempotent deliveries table**, deadline alert. No sequential loop |
| 6 | Runtime vs pre-computed? | Today's general alerts pre-computed to Redis (under 1 s). Past dates in Postgres. Old dates computed once on demand (3 to 4 s). Custom rules = **filter stored data**, not recompute. Lock against cache stampede |
| 7 | Lambda timeouts? | Pagination, then **one Elasticsearch aggregation** instead of parallel calls, then Redis. Long term: **async** (202 plus job id), timeouts on every external call |
| 8 | "Alert me when the price hits X" | Notify only, no trading. Store rules, **evaluate on each price update** using an index on `(ticker, operator, threshold)`, enqueue notifications, mark fired or cooldown |
| 9 | Single points of failure? | Redis down: fall back to DB with a lock. Postgres: Multi-AZ, replica, RDS Proxy. Cron crash: resumable, idempotent, **alert if not done by the deadline**. Price API: timeout and cached last price |

## Data model in short
`users`, `portfolios`, **`portfolio_items (portfolio_id, ticker)`** (a join table, not an array), `alerts (ticker, signal, window_start, window_end, params_hash)`, `user_alert_rules`. General alerts are computed **once for everyone**.

## About this kind of role
B2B enterprise, **on-prem and private cloud installs**, infrastructure as code, several clouds, agents, an ML platform. Prepare: containers, Terraform, queues, observability, software that runs in any cloud.

## Words in 10 seconds
- **CAP:** when the network splits, choose consistent or available.
- **Cold start:** first run after idle is slow.
- **Provisioned concurrency:** paid warm copies of a function.
- **Fan-out:** one event becomes many small jobs.
- **Idempotent:** a retry does not repeat the effect.
- **TTL:** how long a cached value lives.

## Say-it-aloud rules
1. Numbers first, and check the arithmetic.
2. Ask "do you mean sending or computing?" when a question is unclear.
3. Name the trade-off for each choice (Lambda vs containers).
4. For any long job: return 202, queue it, poll.
5. Say "notify only" when a feature would need regulation or trading.

## Mistakes to avoid
- "Partition tolerance is not needed because users are in one country."
- A cron plus a `for` loop to notify users.
- A keep-warm ping as the only cold-start plan.
- Ticker arrays inside a row.
- Computing general alerts per user.
- A cache that expires at peak traffic.
- A long monologue with no pause.
