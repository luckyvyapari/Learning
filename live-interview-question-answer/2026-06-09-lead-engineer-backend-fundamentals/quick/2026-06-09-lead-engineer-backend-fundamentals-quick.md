# Lead Engineer: Backend Fundamentals: Quick Guide

Interview date: 2026-06-09. Fast revision. Full explanation: [2026-06-09-lead-engineer-backend-fundamentals-long.md](../long/2026-06-09-lead-engineer-backend-fundamentals-long.md).

Tags: databases-sql, system-design, node-backend-api

## Main question
"Most challenging thing you built?" (a stock alert system on Lambda, Elasticsearch, Redis), then **fundamentals**: Lambda, SQL vs NoSQL, sharding, failover, CAP.

**Answer in one line:** project in 5 steps with before and after numbers, then precise one-line definitions for each fundamental.

## Project story (5 steps)
Problem, numbers, design, trouble and fix (**30 s to 10 s** with pagination and one aggregation, then a Redis cache), next step.

**Alerts reach users:** general alerts computed **once** and shared via cache. Personal alerts = **filter** the shared set using the user's saved rules from the JWT. Browser **polls** (use ETag or SSE to improve).

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | Lambda drawbacks? | 15-minute limit, cold starts, stateless, DB connection exhaustion (use RDS Proxy), costly at steady high load, size limits, lock-in. Lambda **can** run on a schedule |
| 2 | Cold start? | New environment must start. Idle time varies (**15 min is the max run time, not the idle time**). Fix: **provisioned concurrency**, small package, cache on the hot path, keep-warm ping (keeps only one warm) |
| 3 | Lambda concurrency? | Copies running at once. **Reserved** = guarantee and cap. **Provisioned** = pre-warmed. Needed = **rate x duration** (50 per s x 0.5 s = 25) |
| 4 | SQL or NoSQL? | Decide on queries, transactions and scale, not "structured vs unstructured". SQL: relations, ACID. NoSQL: key access, huge writes, flexible shape. Start with Postgres |
| 5 | How does NoSQL scale without joins? | **Partition by key** across nodes. Store related data together (denormalize or embed) |
| 6 | Partitioning vs sharding? | **Partitioning splits a table** (one server, by range or hash). **Sharding splits data across servers** by a shard key. Both usually horizontal. Sharding is **not** column-wise |
| 7 | Failover database? | Primary plus standby (synchronous, another zone). Health checks, **promote**, move the endpoint, **fence the old primary** (no split brain), rebuild a standby, test it. **RPO** = data lost, **RTO** = downtime |
| 8 | CAP? | Partitions will happen. **During a partition choose consistency or availability.** Not "any two always" |
| 9 | MongoDB in CAP? | Default **CP**: one primary per replica set, needs a majority, steps down if cut off. Tunable (read and write concerns) |

## Words in 10 seconds
- **Provisioned concurrency:** paid warm copies of a function.
- **Shard key:** the field that decides which server holds a row.
- **Split brain:** two primaries at once. Fence the old one.
- **RPO / RTO:** data you may lose / time you may be down.
- **ACID / BASE:** strict / settles later.

## Say-it-aloud rules
1. Two kinds first, details second (general vs personal alerts).
2. For every fundamental give the one-line definition, then one example.
3. When unsure: "I have not used that, here is how I would reason", then reason.
4. Quote a number for each project fix.
5. Keep the project story to 5 minutes. Leave time for fundamentals.

## Mistakes to avoid
- CAP as "pick any two".
- Sharding as column splitting.
- MongoDB as AP.
- "Cron needs a VM, not Lambda."
- Cold start "after 15 minutes".
- A failover plan with no fencing and no test.
- Saying "not sure" and stopping.
