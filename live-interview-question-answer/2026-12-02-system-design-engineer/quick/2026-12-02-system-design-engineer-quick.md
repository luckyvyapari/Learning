# Task Orchestration System Design: Quick Guide

Fast revision. For the full explanation, code and tables see [2026-12-02-system-design-engineer-long.md](../long/2026-12-02-system-design-engineer-long.md).

Tags: system-design, php-laravel, caching-queues-search, node-backend-api, devops-cloud

## Main question
Design a system that gives the user a **simple, fast reply**, while many **slow async steps** run across microservices and serverless functions (checkout, media pipeline).

## One-line answer
Client sends request, system saves a job with a unique ID and queues the work, replies `202 + jobId` at once. Workers run the steps and update the job state. Client polls `GET /jobs/{id}`.

## The flow (8 steps)
1. Request hits the **gateway**: auth, rate limit, validation.
2. Check `Idempotency-Key` (unique column) so a repeat returns the same job.
3. **One DB transaction:** save `workflow_jobs` row + step rows + `outbox` row.
4. Reply `202 Accepted` + `jobId`.
5. Scheduled command moves unsent `outbox` rows to the **queue**.
6. **Worker** runs one step, saves the result, queues the next.
7. Failure: retry, then undo or retry later (see below).
8. Client **polls** `GET /jobs/{id}`.

## Parts and their job
| Part | Job |
|---|---|
| API Gateway | Auth, rate limit, validate, route |
| Workflow Service | Create job, save state, return `202` |
| DB (Postgres/MySQL) | Source of truth for job state |
| Redis | Cache status reads, rate limits (not the truth) |
| Queue (SQS/Kafka/Redis) | Buffer work, retries, spread load |
| Workers | Stateless consumers. Run the step, call the service |
| Outbox table | "To queue" list, saved in the same transaction |

## Key terms
- **Idempotent:** repeating gives the same end result.
- **Outbox pattern:** save the "to queue" message in the DB with the job. Never lose a message.
- **Saga / compensation:** undo finished steps in reverse order when a later one fails.
- **At-least-once delivery:** a message may arrive twice. Make steps safe to repeat.
- **Polling:** client asks status again and again.

## REST and idempotency
- GET, PUT, DELETE: idempotent by the HTTP rules.
- **POST: not idempotent.** `POST /checkout` can double-charge. Fix: `Idempotency-Key` header.
- PATCH: not guaranteed.
- DELETE is idempotent: 1st call deletes, 2nd finds nothing, same end state.
- REST only **promises**. Your code must make it true.

## CRUD for `users`
| Action | Request | Code |
|---|---|---|
| Create | `POST /users` | `201` |
| List | `GET /users` | `200` |
| Read | `GET /users/42` | `200` / `404` |
| Replace | `PUT /users/42` | `200` / `204` |
| Partial | `PATCH /users/42` | `200` |
| Delete | `DELETE /users/42` | `204` |

## Failure handling
| Step type | Fails after 3 tries | Job ends as |
|---|---|---|
| **Mandatory** (charge, reserve stock) | Stop, undo earlier steps in reverse | `COMPENSATED` |
| **Optional** (email, analytics) | Continue, retry later (10, 20, 30 min...) | `SUCCEEDED_WITH_WARNINGS` |
| Undo fails | Alert admin | `NEEDS_ATTENTION` |
- Retry temporary errors (timeout). Do **not** retry permanent ones (card declined).
- Put the hardest-to-undo step as late as possible.

## How the admin knows
- Admin page: jobs in `NEEDS_ATTENTION` / `SUCCEEDED_WITH_WARNINGS`, last error, Retry button.
- Slack or email alert.
- Horizon + `failed_jobs`.
- AWS: dead-letter queue + CloudWatch alarm.

## Tables (4)
| Table | Purpose |
|---|---|
| `workflow_steps` | Recipe: steps per workflow, `required`, undo action |
| `workflow_jobs` | One row per request. `id` = `jobId`, `status`, `idempotency_key` (unique) |
| `workflow_job_steps` | One row per step per job: `status`, `attempts`, `retry_rounds`, `next_retry_at`, `last_error` |
| `outbox` | `workflow_job_id`, `step_name`, `sent_at` (NULL = not queued yet) |

(Do not name a table `jobs`: Laravel uses it for its own queue.)

## Edge cases (one line each)
- Double click: unique `idempotency_key`.
- Same key, different body: `request_hash`, return `422`.
- Crash after save, before queue: outbox.
- Duplicate queue message: skip step already `SUCCEEDED`.
- Queue down: job stays `PENDING`, outbox sends later.
- DB down: `503`, client retries with same key.
- Worker crash: queue retries, watchdog finds stuck steps.
- Slow service: timeout + backoff + circuit breaker.
- Timeout but work done: idempotency key to the service, check status before undo.
- Poison message: after max tries to `failed_jobs`, alert.
- Oversell stock: atomic `UPDATE ... WHERE qty > 0` in the inventory service.
- User cancels: `cancel_requested`, checked before each step.
- Other user reads job: filter by `user_id`, return `404`.
- Deploy mid-job: steps copied per job, `queue:restart` is graceful.
- Table growth: delete or archive after 30 to 90 days.

## Gateway vs load balancer vs WAF
- Load balancer: spreads traffic.
- WAF: blocks attacks.
- **Gateway:** auth, rate limit, validation, routing. Use together.

## Redis use
Status cache, idempotency speed-up, rate-limit counters. Never the source of truth.

## Scaling 10,000 users at once
Queue absorbs spikes, cache reads in Redis, connection pooling, read replicas, batch writes, indexes + partitioning, shard by `jobId`, autoscale stateless parts, rate limit with `429`.

## Capacity example
100 jobs/s x 5 steps x 2 s = **~1,000 workers** at once. ~8.6M jobs/day, ~60 GB/day. ~1,000 status reads/s (Redis).

## Trade-offs
- Orchestration vs choreography: orchestration is easier to see and undo.
- Polling vs webhooks: start with polling.
- Own code vs Temporal / Step Functions: use an engine for long or complex flows.
- SQS vs Kafka: Kafka for replay and huge throughput.

## JavaScript
- `Promise.race()`: first to **settle** wins (success or failure). Use for timeouts.
- `Promise.all()`: all succeed, or fails at the first failure. `allSettled` never rejects.

## Other answers
- **AI and work culture:** AI speeds up boilerplate, tests, docs. Humans still decide and review. Keep code review and tests.
- **Vague problem to feature:** ask questions, write assumptions, pick one success metric, one-page spec, ship a thin slice behind a flag, measure, iterate.

## Say these 10 lines in the interview
1. Reply fast, work later: `202 + jobId`, queue, workers, poll.
2. State in the DB, cache in Redis.
3. POST is not idempotent: use an idempotency key.
4. Outbox so a job is never saved but not queued.
5. Saga: undo in reverse when a step fails.
6. Gateway = auth, rate limit, routing.
7. Idempotent: GET, PUT, DELETE. Not POST. PATCH maybe.
8. 10,000 users: queue + cache + replicas + pooling + rate limit.
9. Promise.race = first settled. Promise.all = all or fail.
10. Name the tools: Temporal, Step Functions, SQS, Kafka, Redis.
