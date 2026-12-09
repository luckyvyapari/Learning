# System Design: Media Analysis Dashboard: Quick Guide

Interview date: 2026-07-13. Fast revision. Full explanation, schema and tables: [2026-07-13-system-design-media-analysis-long.md](../long/2026-07-13-system-design-media-analysis-long.md).

Tags: system-design, ai-llm-agents, caching-queues-search

## Main question
Dashboard: users **upload media files**, **three AI models** (different speeds) analyze them, user sees **status and results**. Last **6 months hot**, older **on demand**. Scale: **100 to 500 users, 1 to 2 files a day, about 2 MB**.

**Answer in one line:** upload straight to S3 with a presigned URL, queue **three parallel tasks**, workers write results to the database, the browser polls status, old files move to cold storage.

## Order to say it
Requirements, numbers, data model, API, diagram, deep dives (upload, jobs, status, failures, storage), scale and regions.

## Numbers (do them aloud)
- 500 users x 2 = **1,000 uploads a day** = **0.012 a second**. Peak about 0.1.
- 2 MB x 1,000 = **2 GB a day**. 6 months hot = **about 360 GB**.
- 3 models = **3,000 jobs a day**. Tiny. No Kafka needed.

## Data model (3 tables)
- `users`
- `media_files` (id, user_id, name, size, **storage_key**, status, storage_tier, created_at)
- `analysis_tasks` (media_id, model, status, attempts, error, result_json, **UNIQUE (media_id, model)**)
- File status is **derived** from its three tasks: completed, partial, failed, processing.

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | File goes through server? | **No.** API makes a **presigned URL**, browser uploads to S3 (multipart for big files), then calls "complete". URLs are made per request, not pre-made |
| 2 | Why a queue, why Kafka? | Jobs are slow and uneven, so queue them. At 3,000 jobs a day use **SQS or Laravel queues**. Kafka only for replay or many consumers. **One queue per model**, own workers |
| 3 | Three models, different speed? | **Run in parallel** (fan-out). Three task rows. File status derived. **Partial results** allowed, retry only the failed task |
| 4 | Failures? | Timeout, retry with backoff, then **DLQ**. Idempotent worker plus the unique key. **Idempotency key** for double clicks. Circuit breaker. Do not retry unfixable errors |
| 5 | How does the user see status? | **Poll** every 3 to 5 s. SSE later. **Webhooks are for other servers**, not browsers |
| 6 | Redis? | **Not needed** at this size. Later: cache-aside, short TTL, delete key on update. Avoid write-through for status |
| 7 | 6 months hot, rest on demand? | S3 **lifecycle rule** to Glacier after 180 days. Keep metadata in the database. UI shows "restoring" |
| 8 | Single points of failure? | API: many instances plus load balancer. DB: managed Multi-AZ plus read replica. Workers: stateless, **autoscale on queue length**. AI service: timeout and circuit breaker |
| 9 | India and US? | **Home-region silos**: each user lives in one region, two separate stacks, a global router. Global database only if forced. AI services next to the data. CDN for the front end |
| 10 | Build it with AI tools? | **Spec first**, phases, one phase at a time, plan then code, tests, review every diff. Mock the three AI services first |

## Words in 10 seconds
- **Presigned URL:** temporary pass to upload straight to S3.
- **DLQ:** side queue for jobs that keep failing.
- **Idempotent:** same request twice, same result.
- **Fan-out:** one job split into parallel tasks.
- **Lifecycle rule:** S3 moves old objects to cheaper storage on its own.

## Say-it-aloud rules
1. Numbers before tools.
2. Say the order of your answer first.
3. Pick the simplest thing that survives 10x, and name the upgrade.
4. For each failure, say the fix.
5. When you have not done it, say so, then give a design.

## Mistakes to avoid
- Kafka for 3,000 jobs a day.
- A chain of services instead of parallel tasks.
- Files passing through the web server.
- Storing a full S3 URL instead of the key.
- Webhooks for browsers.
- A cache with no problem to solve.
- No idempotency.
- Syncing two regions when silos would do.
