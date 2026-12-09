# System Design: Notification Service (HLD round): Long Guide

Interview date: 2026-05-26. A high-level-design round (low-level design "if time permits", and it was not reached). The task: **design a notification system** used by internal and external clients. About 45 minutes of discussion.

Tags: system-design, caching-queues-search, node-backend-api

Quick version for revision: [2026-05-26-system-design-notification-service-quick.md](../quick/2026-05-26-system-design-notification-service-quick.md)

**A note on this guide's source.** The audio of this interview is poor and much of the Hindi is not recognised, so some of the interviewers' follow-up questions are only partly readable. Where a follow-up is **inferred from the context and the candidate's reply**, it is marked **(reconstructed)**. The problem statement, the candidate's design and the main topics (scale, Kafka, database connections, priority, rate limiting, template rendering) are clear.

How to read this guide: every question has **What it really asks** (easy words), **A strong answer** (technical), and **What the candidate said / what to add**.

---

## The problem as given

> Design a notification system. It should accept requests from **internal and external** callers. It can accept a **template** or a **raw message**. It supports several **channels** (email, SMS, WhatsApp and so on), **priorities**, and per-user channel settings (**opt in or opt out**). Callers can ask for the **status** of a notification.

The interviewer let the candidate simplify: **focus on external companies calling the service** (a multi-tenant service). Scale was not given, and the candidate had to ask for it. The answer: **about 500 requests at peak, from several services**.

Words you need:

| Word | Easy meaning |
|---|---|
| **Producer / consumer** | The part that puts a job on a queue / the part that takes it off and does it |
| **Channel** | The way a message is delivered: email, SMS, push, WhatsApp, in-app |
| **Template** | A message with blanks, like "Hi {name}, your code is {otp}" |
| **Idempotency key** | A label on a request so a repeat of it is not done twice |
| **Rate limit** | A cap on how many requests are allowed in a time window |
| **DLQ** | Dead letter queue: jobs that kept failing, kept aside |
| **Connection pool** | A small set of ready database connections shared by many requests |
| **Multi-tenant** | Many customer companies use the same system, kept separate |

---

## Main Question

> Design a notification system that internal and external clients can use, with templates, priorities and several channels.

**What it really asks:** "Can you build a reliable system that accepts requests fast, delivers slowly and unevenly through other companies' services, and never sends the wrong thing twice?"

**A strong order to follow:**
1. Requirements (functional, non-functional) and **ask for the scale**.
2. Size it.
3. Data model.
4. API.
5. High-level design.
6. Deep dives: queue and workers, priority, rate limiting, templates, status and retries, database load.
7. Scale and failures.

The candidate followed an order like this. He did the functional list, data model and API first, and only reached scale after the interviewer raised it. **Ask for scale in the first five minutes**, because it decides every tool choice.

### Step 1: Requirements

**Functional:**
- Accept a **send request** from a client: recipient, channel(s), either `template_id` plus variables, or a raw message, a priority.
- **Templates:** create, read, update, delete, with variables and versions.
- **Channels:** email, SMS, push, WhatsApp, in-app. Easy to add new ones.
- **Preferences:** a user can opt out of a channel or type; the system must respect it.
- **Status:** the caller can ask "what happened to notification X": pending, sent, delivered, failed.
- **Priority:** urgent (login codes) must not wait behind bulk marketing.
- **Authentication:** each external client has a key and limits.

**Non-functional:**
- **Fast accept:** the API answers in milliseconds. Delivery happens later.
- **Reliable:** no lost notification. No duplicates.
- **Scalable** to bursts (a campaign sends a million at once).
- **Isolated:** one client's burst must not delay another's.
- **Observable:** know the delay and failure rate per channel and per client.
- Respect **provider limits** and **user preferences**.

### Step 2: Size it (do this once the scale is known)

Given: **about 500 requests per second at peak** (the interviewer said 500). Say what this means:

| Item | Number |
|---|---|
| Peak requests | 500 per second |
| Average (say 10 percent of peak) | 50 per second, about **4 million a day** |
| If one request can mean many recipients | Count recipients, not requests. A campaign of 1 million recipients is 1 million messages even if it is one request |
| Message size | about 1 KB with metadata. 4 million a day = **about 4 GB a day** of records |
| 90 days of records | **about 360 GB**. Plan to **partition by date and expire** |

The interviewer's point (reconstructed): **the scale decides the tools.** "If you only need 10 notifications a day, a simple script works." At 500 per second you need a queue and workers. Say both ends.

### Step 3: Data model

```sql
clients        (id PK, name, api_key_hash, rate_limit_per_sec, status)
templates      (id PK, client_id, name, channel, body, variables_json,
                version, active, created_at)
notifications  (id PK, client_id, idempotency_key,
                template_id NULL, template_version NULL,
                raw_body NULL, variables_json,
                recipient_id, channels, priority,        -- low | medium | high | critical
                status,            -- accepted | queued | sent | delivered | failed
                created_at, updated_at,
                UNIQUE (client_id, idempotency_key),
                INDEX (client_id, created_at DESC))
deliveries     (id PK, notification_id FK, channel, provider, provider_msg_id,
                status, attempts, error, sent_at, delivered_at)
user_prefs     (user_id, channel, notification_type, opted_in, PRIMARY KEY (user_id, channel, notification_type))
```

Reasons:
- **One notification can go to several channels**, so a separate `deliveries` table holds the status **per channel**. The notification status is then derived (the candidate used one status field on the notification only).
- Either `template_id` or `raw_body` (the candidate noted that one can be null, and that the **application layer must validate** that exactly one is given).
- `UNIQUE (client_id, idempotency_key)` blocks duplicates at the database.
- **Save the template version used**, so you can later explain what was sent even if the template changed.
- Never store full secrets. Store the **hash** of an API key.
- **Database choice:** Postgres or MySQL for the metadata. For very high volume of delivery records, a wide-column store or partitioned tables with fast expiry.

### Step 4: API

```
POST   /v1/notifications            -> send (returns 202 + notification id)
GET    /v1/notifications/{id}       -> status per channel
POST   /v1/templates                -> create
GET    /v1/templates/{id}
PUT    /v1/templates/{id}           -> new version
DELETE /v1/templates/{id}
PUT    /v1/users/{id}/preferences   -> opt in or out
```

- Send request body: `client_ref` or `Idempotency-Key` header, recipients, channels, priority, `template_id` and `variables` **or** `body`.
- **Return `202 Accepted`**, not `200`: it is accepted, not delivered.
- **Validate at the edge:** unknown channel, missing variables, unknown template, over-size, opted-out recipient. Reject with `400` or mark skipped.
- **Auth:** API key per client (or OAuth for internal services), rate limits per client.

### Step 5: High-level design

```
Clients --> API gateway (auth, rate limit) --> Notification API
                                                  |  validate, check prefs, save, dedupe
                                                  v
                                              Database (notifications)
                                                  |
                                                  v
                      Queues, one per channel and priority:
                      email-critical, email-bulk, sms-critical, sms-bulk, push, whatsapp ...
                                                  |
                                      Channel workers (render template, call provider)
                                                  |
                                   Providers (email, SMS, push services)
                                                  |
                       Provider webhooks (delivered, bounced) --> update deliveries
```

---

## Cross Questions

### Cross Question 1: "Why Kafka? Did you choose it for the scale?" (reconstructed)

**What it really asks:** "Do you choose tools by the numbers?"

**A strong answer:**
- Decide from the **scale and needs**, not from habit.
  - A **few notifications a day**: a table plus a cron script. Nothing more.
  - **Hundreds to thousands a second**, retries, priorities, separate worker pools: a **real queue**.
- **Queue options:**
  - **SQS / RabbitMQ / BullMQ (Redis):** simple, built-in retries, delays, priorities, dead letter queues. **Good fit up to many thousands a second.** The candidate had used BullMQ, which is a fair choice.
  - **Kafka:** very high throughput, ordering per key, **replay**, many independent consumers. More to run. A good fit when notifications are **one event feeding many consumers** (analytics, audit, several channels) or throughput is huge.
- **At 500 per second peak**, a managed queue (SQS) or BullMQ is enough. Kafka is not wrong, but it is more than needed. Say: "I would start with SQS and move to Kafka if I needed replay or millions per second."
- Features that matter more than the brand: **acknowledgement and redelivery**, **delayed messages** (retry later), **dead letter queue**, **priority**, **per-queue concurrency**.

**What the candidate said:** because the service is used in many places, Kafka is a good option; distributed ledger; high throughput; he had used BullMQ himself. The interviewer said the architecture depends on scale. Correct the answer by **starting from the number**.

### Cross Question 2: "500 requests at peak. How many database connections? Will Postgres cope?" (reconstructed)

**What it really asks:** "Did you think about the database as the bottleneck?"

**A strong answer:**
- **Estimate it.** 500 requests per second, each doing about 2 short database writes (about 5 ms each). **Connections needed = rate x time per query = 500 x 0.01 s = about 5 busy connections.** That is small.
- **Do not open a connection per request.** Use a **connection pool** (for example 20 to 50 connections per app instance) and a **pooler** (PgBouncer, RDS Proxy) when there are many instances.
- **Reads:** template lookups hit a **cache** (templates change rarely) and not the database every time. The candidate said this: one template is read once and used for many recipients.
- **Writes:** insert the notification, then write status updates **in batches** if volume grows.
- If still too slow: **read replicas** for status queries, **partition** the notifications table by date, **separate** the hot "queue" table from long-term history.
- **The candidate said:** "500 requests does not mean 500 database calls; 1 template is read once, 500 users is one request." True in part, but he had **not estimated the connection count**. Give a number.

### Cross Question 3: "Where does the system break first? Priority." 

**What it really asks:** "A login code and a marketing blast share the system. How does the code get through fast?"

**A strong answer:**
- **Separate queues by priority** (critical, high, normal, bulk), and **separate worker pools** for critical. A flood of bulk messages can never delay a one-time password.
- Per channel and priority queues: `email-critical`, `email-bulk`, `sms-critical`, and so on. Workers for critical have **reserved capacity**.
- **Do not use one queue with a priority number** if bulk volume is huge: it can still starve or slow down. Separate queues are safer.
- **Bulk campaigns** are **throttled**: spread over time, with a per-client sending rate, so they do not harm others.
- **Quiet hours** and **expiry:** a one-time code that is 10 minutes old should be **dropped**, not sent.
- **Critical** messages get **provider failover** (CQ6).

**What the candidate said:** separate worker setups for critical channels, standalone workers for critical services. Right idea. Add separate queues and the expiry rule.

### Cross Question 4: "Where is the template rendered, and why?" (reconstructed)

**What it really asks:** "Render before the queue, or in the worker?"

**A strong answer:**

| | Render before queueing (in the API) | Render in the worker |
|---|---|---|
| Message in queue | Large (full text) | **Small** (id and variables) |
| Template change after queueing | Old text is already fixed | Uses the latest version unless you pin it |
| Errors | Found **immediately**, caller gets `400` | Found later, only as a failed delivery |
| Load | Spiky on the API | Spread on workers |
| Personalization per channel | Harder | **Easy** (email HTML vs SMS short text) |

- **Common choice:** **validate in the API** (template exists, all variables present, so bad requests fail fast), but **render in the worker**, by `template_id + version + variables`. This keeps messages small and lets each channel format differently. Pin the **version** so what was sent is explainable.
- Use a **safe template engine** (no code execution) and **escape** variables to avoid injection into HTML or SMS links.
- Cache compiled templates in memory.

**What the candidate said:** he first said application-layer rendering before pushing to the worker, and discussed the cost of a wrong template reaching the worker. Both are valid; show the table of trade-offs and the hybrid.

### Cross Question 5: "Where is rate limiting decided?"

**What it really asks:** "Rate limiting has several layers. Which ones do you need?"

**A strong answer: three different limits, each for a different reason.**

| Layer | Protects | How |
|---|---|---|
| **Per client (inbound)** | The system from one noisy client | API gateway or a Redis counter (token bucket or sliding window) per API key. Return `429` with `Retry-After` |
| **Per recipient** | The user from spam and **notification fatigue** | Cap messages per user per hour and per day by type. Merge or drop extras |
| **Per provider (outbound)** | The provider's own limit (messages per second) | A **limiter in the channel worker**, shared across workers (Redis). Workers slow down instead of failing |

- Use a **token bucket** (allows small bursts, steady average) kept in **Redis** so all servers share it.
- **Outbound** limiting is the one people forget. Providers return errors or block you when you exceed their rate.
- Return clear error codes so clients can back off.

**What the candidate said:** he answered vaguely ("in the whole process"). The three layers above are the answer.

### Cross Question 6: "Delivery, retries and failures."

**What it really asks:** "What if the provider is down, or a message fails?"

**A strong answer:**
- **At-least-once delivery** from the queue, so **make delivery idempotent**: a unique `(notification_id, channel)` in `deliveries`, and ask providers for an idempotency key if they support it.
- **Retries** with **exponential backoff and jitter** (for example 30 s, 2 min, 10 min, up to a limit), then **DLQ** and an alert.
- **Do not retry unfixable errors** (invalid address, opted-out number). Mark `failed` with the reason.
- **Provider failover:** two email providers (or two SMS routes). If the first fails or times out, send through the second. **Circuit breaker** to stop calling a provider that keeps failing.
- **Status from providers:** most providers call you back (a **webhook**) with delivered, bounced or complained. Update `deliveries` from those, and **verify the webhook signature**.
- **Visibility:** dashboards for queue depth, age of the oldest message, delivery rate, failure rate per channel and per client. Alert on **oldest message age**.
- **Never lose** a request: write to the database **before** acknowledging (or use the **outbox pattern**: save the notification and the "to send" event in one transaction, a relay pushes it to the queue).

### Cross Question 7: "Opt-outs, duplicates, and not annoying users." 

**What it really asks:** "Product sense. Volume is a risk."

**A strong answer:**
- **Check preferences at accept time and again at send time.** The user may opt out between the two.
- **Legal channel rules:** unsubscribe links on marketing email, "STOP" handling for SMS, consent records.
- **De-duplication:** the same event must not notify twice (idempotency key). Collapse near-duplicates (for example "5 new comments" instead of 5 messages).
- **Digest and batching** for low-priority items.
- **Frequency caps per user** (CQ5), with critical types exempt.
- **Measure:** open rate, click rate, opt-out rate. A rising opt-out rate means too many messages.
- The interviewer ended on a product point (reconstructed): at large scale, **sending more is not always better**, because users switch notifications off. A system that **limits and merges** has more value than one that only sends.

---

## Behavioural and process notes

- The interviewers said at the start that the **HLD** matters most and the **LLD only if time permits**. In HLD, **boxes, queues and trade-offs** matter more than code.
- The candidate asked **"should I take external companies only?"** and got a yes. Good: narrowing scope with permission is a skill.
- He wrote requirements first, then the data model, then the API. Good order. The one miss was **asking for scale at the start**.
- The interviewer's closing guidance, from the candidate's own notes after the call: the question was not very hard; **expect the next round to be the last technical round**, then a final round.

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| Scale asked late | Ask in the first 5 minutes. "How many requests a second, how many recipients per request?" |
| Kafka by habit | Compute the load, then pick SQS or BullMQ, and say when Kafka would win |
| No connection estimate | Rate x query time = busy connections. Use a pool and a pooler |
| One status field | Add a `deliveries` table, one row per channel, and derive the status |
| Vague on rate limiting | Three layers: per client, per recipient, per provider |
| Template rendering | Validate in the API, render in the worker, pin the version |
| Priority only as a label | Separate queues and workers, expiry for stale critical messages |
| No provider failover | Two providers, circuit breaker |

## Common mistakes

- Choosing Kafka for a load a simple queue handles.
- Sending notifications from the web request instead of through a queue.
- One shared queue where bulk delays critical messages.
- No idempotency key, so a retry sends twice.
- Rendering a template with unescaped user data.
- Forgetting the provider's own rate limit.
- Treating "delivered" as known at send time (it arrives later by webhook).
- Not checking opt-out again at send time.
- Not giving any number for database connections.

## Practice questions (cover the answers, say them aloud)

1. What do you ask first, and why is scale the first question?
2. How many messages a day is 500 requests a second at peak?
3. Which queue would you choose for this load, and when would you choose Kafka?
4. Estimate the database connections needed.
5. How do critical messages avoid waiting behind bulk ones?
6. Where do you render templates, and why?
7. Name the three rate-limit layers.
8. What happens when the email provider is down?
9. How do you know a message was delivered?
10. How do you stop users from being over-notified?
