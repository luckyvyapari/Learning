# System Design (Hinglish): Notification Service: Quick Guide

Interview date: 2026-05-26. Tez revision. Poori explanation, schema aur tables: [hinglish long](../long/2026-05-26-system-design-notification-service-hinglish-long.md) | English: [quick](../../2026-05-26-system-design-notification-service/quick/2026-05-26-system-design-notification-service-quick.md)

Tags: system-design, caching-queues-search, node-backend-api

Note: is interview ka audio kharab hai, isliye kuch follow-ups reconstructed hain. Design aur topics reliable hain.

## Main question
Internal aur external clients ke liye **notification service** design karo: **templates ya raw messages**, **channels** (email, SMS, WhatsApp, push), **priorities**, user opt in ya out, **status**. Scale (poochha gaya): **peak par lagbhag 500 requests a second**.

**Ek line mein jawab:** `202` ke saath tez accept, har channel aur priority ki queue, workers render karke providers se bhejte hain, status webhook se wapas aata hai, idempotency, retries aur rate limiting ki teen layers ke saath.

## Bolne ka order
Requirements, **pehle scale poochho**, numbers, data model, API, diagram, deep dives (queue, priority, rate limit, templates, retries, DB).

## Numbers
- Peak par 500 per second, average lagbhag 50 = **lagbhag din mein 4 million**. Requests nahi, recipients ginao.
- Records: lagbhag 4 GB din, **90 din ke liye lagbhag 360 GB**. Date se partition aur expire.
- DB connections: **500 x 0.01 s = lagbhag 5 busy**. Pool aur pooler use karo.

## Data model
`clients`, `templates` (versioned), `notifications` (**UNIQUE (client_id, idempotency_key)**), **`deliveries`** (har channel ki ek row, provider message id, status, attempts), `user_prefs`.

## Cross questions, point to point

| # | Sawal | Chhota jawab |
|---|---|---|
| 1 | Kafka kyun? | Numbers se chuno. 500 a second: **SQS ya BullMQ** kaafi. Kafka replay, kai consumers, bahut bade volume ke liye. Acks, delay, DLQ, priority chahiye |
| 2 | Database connections? | Rate x query time = lagbhag 5 busy. Pool plus PgBouncer ya RDS Proxy. Templates cache. Date se partition |
| 3 | Priority? | Har channel aur priority ke **alag queues aur worker pools**. Bulk throttle. **Purane critical** messages (old codes) drop |
| 4 | Template kahan render? | **API mein validate** (jaldi fail), **worker mein render** (chhote messages, har channel ka format). Version pin. Variables escape |
| 5 | Rate limiting? | **Per client** (inbound, Redis mein token bucket, `429`), **per recipient** (anti-fatigue), **per provider** (outbound, shared limiter) |
| 6 | Failures? | At-least-once, isliye idempotent delivery. Jitter ke saath backoff, phir DLQ. Na-sudhre errors par retry nahi. **Do providers** plus circuit breaker. **Provider webhooks** "delivered" batate hain. Kuch kho na jaye isliye outbox pattern |
| 7 | Opt-outs aur annoyance? | Accept aur send par preferences check. Dedupe, digests, per-user caps. Opt-out rate naapo |

## 10 second mein words
- **202 Accepted:** mil gaya, abhi deliver nahi.
- **Idempotency key:** repeat request, same result.
- **Token bucket:** chhote bursts allow, steady average.
- **Outbox pattern:** data aur "bhejna hai" event ek transaction mein save.
- **Circuit breaker:** baar baar fail hoti service ko call karna band.

## Zor se bolne ke rules
1. Pehle paanch minute mein scale poochho.
2. Tools se pehle numbers.
3. Queue choice ka trade-off batao.
4. Teeno rate-limit layers ke naam lo.
5. Permission ke saath scope ghatao ("sirf external clients, theek?").

## Mistakes jo avoid karni hain
- SQS sambhal le us load ke liye Kafka.
- Web request ke andar bhejna.
- Urgent aur bulk ke liye ek shared queue.
- Idempotency key nahi.
- Provider ki apni rate limit bhoolna.
- "Sent" ko "delivered" samajhna.
- DB connections ke liye number nahi.


## Candidate ne kya kaha (call se) aur farq
| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| 1. Kafka kyun? | Distributed ledger/high throughput bola aur khud BullMQ use kiya bataya | 500 req/s par SQS/BullMQ kaafi hai; Kafka kab chunein yeh numbers se bolo |
| 2. Database connections? | Bola 1 template ek baar padhkar 500 users ko jaata hai, connection count nahi diya | `500 x 0.01s = ~5` busy connections estimate, PgBouncer pool aur partitioning jodo |
| 3. Priority? | Critical channels ke liye standalone workers suggest kiye | Channel + priority alag queues (`email-critical` vs `bulk`), throttling aur OTP expiry jodo |
| 4. Template kahan render? | App layer rendering aur galat template worker tak jaane ki cost batayi | Hybrid pattern (API mein validate, worker mein render + version pin) aur table jodo |
| 5. Rate limiting? | Vague jawab diya ("poori process mein") | Teeno layers bolo: per client (inbound `429`), per recipient (fatigue), per provider (outbound) |
| 6. Failures? | Audio unclear tha; queue workers aur retries par general baat hui | Idempotent delivery, backoff+DLQ, 2 providers + circuit breaker, webhooks aur outbox jodo |
| 7. Opt-outs aur annoyance? | Data model mein user channel config rakha; baad ka audio unclear tha | Accept + send dono par opt-out check, dedupe, digests aur opt-out rate monitoring jodo |
