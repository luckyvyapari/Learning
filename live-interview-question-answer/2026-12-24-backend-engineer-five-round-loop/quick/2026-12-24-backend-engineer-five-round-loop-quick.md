# Backend Engineer: Full Five-Round Loop: Quick Guide

Added: 2026-12-24. Fast revision. Full explanation: [2026-12-24-backend-engineer-five-round-loop-long.md](../long/2026-12-24-backend-engineer-five-round-loop-long.md).

Tags: node-backend-api, system-design, caching-queues-search, coding-dsa, behavioral-hr

Works for any backend language. Source: a public list of questions (no recording). Answers are standard practice.

## Main question
Architect a video platform covering ingestion, storage and retrieval.

**Answer in one line:** pre-signed multipart upload straight to object storage, a queue with parallel transcoding workers, metadata in SQL, playback as HLS/DASH segments through a CDN.

## Rounds
1. Coding + Kafka, SQL joins, Redis
2. Rate limiter + memory, latency, load, SQL tuning, circuit breaker, resume
3. On-site: concurrency, database decisions, Strategy pattern
4. On-site: HTTP codes, video platform design
5. On-site: hiring manager

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | Balanced parentheses? | Algorithm: stack of **expected closing** brackets. O(n) time and space. One bracket type: a counter, O(1) space |
| 2 | Kafka consumer: can and cannot? | Can pull, replay, commit by hand. In a classic group, one partition has one consumer, so consumers beyond the partition count are idle. Order only inside a partition. At-least-once, so idempotent handler |
| 3 | SQL join types and performance? | INNER, LEFT, FULL, CROSS decide the rows. Optimizer picks nested loop (small + index), hash (large, equality) or merge (sorted). Index join columns, read `EXPLAIN` |
| 4 | Redis internals? | In memory, one command thread, event loop, so commands are atomic and one slow command blocks all. RDB snapshots, AOF log. Cluster has 16,384 slots. Async replication |
| 5 | Build and improve a rate limiter? | Sliding log is exact but uses memory. Token bucket: two numbers, O(1). Lock per user, evict idle users, Redis + Lua across servers, `429` |
| 6 | Memory leak: when to take a heap dump? | When the heap floor **after GC** keeps rising: baseline, later dump, compare what grew. A dump pauses the app, so take it out of traffic first |
| 7 | Slow service with minimal traffic? | Not load. Cold start, closed idle connections, expired cache, slow query, slow downstream, CPU throttling. Open one trace |
| 8 | Heavy load? | Protect, then scale: throttle, shed load, cache, queue, scale out stateless instances, then fix the database |
| 9 | SQL query tuning? | Sort by total time, `EXPLAIN ANALYZE`, composite index (equality first, then range), no function on the column, keyset pagination, remove N+1 |
| 10 | Circuit breaker? | Closed, open (fail fast), half-open (test calls). Always with timeout, bulkhead and limited retries |
| 11 | Resume walk-through? | Two minutes: now, two projects with numbers, why this role |
| 12 | Concurrency and multithreading? | Atomicity, visibility, ordering. Bounded thread pools, same lock order against deadlock. Async or threads for I/O, more cores for CPU work. Across servers use the database, not a lock |
| 13 | Why this database design? | Need, options, choice, cost. Start from the main query |
| 14 | Strategy pattern for dynamic pricing? | One class per rule behind an interface. Pick it from a map by type. Decimal, not float, for money. Ordered list when rules combine |
| 15 | HTTP status codes? | 2xx success, 4xx client, 5xx server. `401` not logged in, `403` not allowed, `409` conflict, `429` slow down, `503` retry later |
| 16 | Why change jobs? | Career motivation: what you go towards (harder scale, ownership). One calm line on the past, no complaints |
| 17 | Earlier project highlights? | Career story: problem, my part, hard decision, number, lesson |
| 18 | Unclear requirements? | Ask for the goal, write assumptions, smallest version early, choose what is easy to undo |
| 19 | Team disagreement? | Behavioral, STAR: listened, agreed how to decide, supported the decision, relationship after |

## Video platform in 6 lines
- **Ask:** size, uploads per day, live or on-demand, regions.
- **Upload:** pre-signed multipart, resumable, never through the app server.
- **Process:** queue, split into segments, transcode in parallel, idempotent jobs, dead-letter queue.
- **Store:** object storage for files, SQL for metadata, search index, event stream for views.
- **Watch:** HLS/DASH, CDN, signed URLs for private videos.
- **Trade-off:** all qualities now (cost) or rare ones on demand (delay).

## Mistakes to avoid
- "Kafka is exactly-once" with no limits named.
- "Add servers" for a low-traffic service.
- Circuit breaker without a timeout.
- Thinking `count++` is safe between threads.
- Heap dump on a live instance without taking it out of traffic.
- Behavioral answers with no real example.
