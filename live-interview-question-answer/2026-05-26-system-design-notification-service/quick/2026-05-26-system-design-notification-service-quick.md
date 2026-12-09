# System Design: Notification Service: Quick Guide

Interview date: 2026-05-26. Fast revision. Full explanation, schema and tables: [2026-05-26-system-design-notification-service-long.md](../long/2026-05-26-system-design-notification-service-long.md).

Tags: system-design, caching-queues-search, node-backend-api

Note: the audio of this interview is poor, so some follow-ups are reconstructed. The design and topics are reliable.

## Main question
Design a **notification service** for internal and external clients: **templates or raw messages**, **channels** (email, SMS, WhatsApp, push), **priorities**, user opt in or out, **status**. Scale (asked for): **about 500 requests a second at peak**.

**Answer in one line:** accept fast with `202`, queue per channel and priority, workers render and send through providers, status comes back by webhook, with idempotency, retries and three layers of rate limiting.

## Order to say it
Requirements, **ask scale first**, numbers, data model, API, diagram, deep dives (queue, priority, rate limit, templates, retries, DB).

## Numbers
- 500 per second peak, about 50 average = **about 4 million a day**. Count recipients, not requests.
- Records: about 4 GB a day, **about 360 GB for 90 days**. Partition by date and expire.
- DB connections: **500 x 0.01 s = about 5 busy**. Use a pool and a pooler.

## Data model
`clients`, `templates` (versioned), `notifications` (**UNIQUE (client_id, idempotency_key)**), **`deliveries`** (one row per channel, provider message id, status, attempts), `user_prefs`.

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | Why Kafka? | Choose from the numbers. 500 a second: **SQS or BullMQ** is enough. Kafka for replay, many consumers, huge volume. Need acks, delay, DLQ, priority |
| 2 | Database connections? | Rate x query time = about 5 busy. Pool plus PgBouncer or RDS Proxy. Cache templates. Partition by date |
| 3 | Priority? | **Separate queues and worker pools** per channel and priority. Throttle bulk. **Drop stale critical** messages (old codes) |
| 4 | Where to render templates? | **Validate in the API** (fail fast), **render in the worker** (small messages, per-channel format). Pin the version. Escape variables |
| 5 | Rate limiting? | **Per client** (inbound, token bucket in Redis, `429`), **per recipient** (anti-fatigue), **per provider** (outbound, shared limiter) |
| 6 | Failures? | At-least-once, so idempotent delivery. Backoff with jitter, then DLQ. No retry on unfixable errors. **Two providers** plus circuit breaker. **Provider webhooks** give "delivered". Outbox pattern so nothing is lost |
| 7 | Opt-outs and annoyance? | Check preferences at accept and at send. Dedupe, digests, per-user caps. Measure opt-out rate |

## Words in 10 seconds
- **202 Accepted:** received, not yet delivered.
- **Idempotency key:** repeat request, same result.
- **Token bucket:** allows small bursts, steady average.
- **Outbox pattern:** save data and the "to send" event in one transaction.
- **Circuit breaker:** stop calling a service that keeps failing.

## Say-it-aloud rules
1. Ask for scale in the first five minutes.
2. Numbers before tools.
3. Say the trade-off for the queue choice.
4. Name all three rate-limit layers.
5. Narrow the scope with permission ("external clients only, fine?").

## Mistakes to avoid
- Kafka for a load SQS handles.
- Sending inside the web request.
- One shared queue for urgent and bulk.
- No idempotency key.
- Forgetting the provider's own rate limit.
- Assuming "sent" means "delivered".
- No number for DB connections.
