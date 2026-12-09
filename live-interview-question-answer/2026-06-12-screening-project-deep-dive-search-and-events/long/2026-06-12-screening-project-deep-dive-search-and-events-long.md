# Screening Round: Project Deep Dive, Search Engine, Events and Delivery Risk: Long Guide

Interview date: 2026-06-12. A 45-minute **first technical screening** for a full-stack role at a large product company. Two interviewers. The candidate talks through **one project** (an alerts system on serverless functions and a search database), and the interviewers probe **architecture ownership, database choice, notifications, event-driven design and delivery risk**.

Tags: caching-queues-search, databases-sql, system-design

Quick version for revision: [2026-06-12-screening-project-deep-dive-search-and-events-quick.md](../quick/2026-06-12-screening-project-deep-dive-search-and-events-quick.md)

How to read this guide: every section has **What it really asks** (easy words), **A strong answer** (technical), and **What the candidate said / what to add**. Related guide with the same project: [2026-09-18-screening-alert-latency-and-architecture](../../2026-09-18-screening-alert-latency-and-architecture/long/2026-09-18-screening-alert-latency-and-architecture-long.md).

---

## Words you need

| Word | Easy meaning |
|---|---|
| **Microservice / micro front end** | Small separate back-end services, or small separately deployed pieces of a web UI |
| **Search engine database** | A database built for fast text search and counting (inverted index) |
| **Inverted index** | A list from each word to the documents that contain it |
| **Aggregation** | Grouping and counting inside the database |
| **Shard / replica** | A slice of data / a copy of a slice |
| **SSE** | Server-sent events: the server pushes updates over one HTTP connection |
| **WebSocket** | A two-way live connection |
| **Event-driven** | Services talk by sending events through a queue or log |
| **DLQ** | Dead-letter queue: where messages go after repeated failure |
| **CI/CD** | Automatic test and deploy pipeline |

---

## Part 1: Walk through your project

### Cross Question: "Share your screen. Explain the recent project, your role, how you planned and delivered it."

**What it really asks:** "Do you understand the whole system and what you personally owned?"

**A strong answer (structure to follow, about 4 minutes):**
1. **One sentence of product:** "Alerts that tell investors a stock is in a strong-buy or weak-sell zone."
2. **Who gives requirements:** clients suggested it, founders briefed me, I planned and executed (no product manager, so I also did product work).
3. **Teams:** data team builds pipelines and ML models. Platform team (mine) builds the products. The data team deploys its own models as services, and we **consume** them.
4. **Architecture, left to right:** dashboard, API on serverless functions, the search database, third-party price API, user config in a relational database, delivery (email now, push later).
5. **Input of the alert function:** ticker, start date, end date, price-enabled flag.
6. **Steps:** query the search database, get the data packet, **filter and calculate** in the function, optionally call the price API, return the signal.
7. **Your ownership:** where code lives, how services call each other, buckets, filtering and calculation, deployment, CI/CD. About 80 to 85 percent written by you over **three phases and nine to ten months**, with three more engineers joining later and **performance fixes** after launch.
8. **Result with numbers.**

**What the candidate said:** all of this, but the first answer was long and mixed layers. The interviewers had to ask "who gave the requirement" and "who built the models" to get the picture. **Lead with the picture**, then details.

### Cross Question: "Where do you deploy, and how does it stay stable under many concurrent requests?"

**A strong answer:**
- **APIs on serverless functions** (auto scale), **front end in containers on virtual machines**, search database on a managed cluster, Redis cache.
- **Honest scale:** a business-to-business product with about 100 users, three clusters, no crash so far. Problems showed up as **client support tickets** (lag), and were fixed after analysis.
- **Better:** add **monitoring and alerts** before tickets arrive (error rate, latency, CPU), a **load test**, and a **plan for the next 10 times growth** (what scales automatically, what must be changed).

The candidate said roughly this. **Add the monitoring and load-test point**, because "no problems yet" is not a stability plan.

### Cross Question: "Who decided the cloud? Why AWS?"

**A strong answer:** Be honest if you inherited a choice, then give reasons that you agree with: broad managed services, auto scaling functions, startup credits, hiring. Say what you would check (cost, lock-in, region, compliance). The candidate said it was inherited and named credits and scalability. Fine.

---

## Part 2: Databases

### Cross Question 1: "You have about 100 customers. Why a search database?"

**What it really asks:** "Is this choice justified, or was it fashion?"

**A strong answer:**
- The workload: **huge volumes of documents** (social posts, news) dumped by pipelines, and **read-heavy queries** that **filter, group and count** over time ranges (millions of documents in a window). Writes come in bursts when pipelines run.
- A search engine fits: **fast aggregations**, **full-text and fuzzy search**, **horizontal scale** with shards and replicas, flexible schema.
- A document database could hold the data, but large aggregations over millions of records would need more clusters and tuning. A relational database fits **structured** data such as users and configuration.
- **Honest note:** 100 customers is not the reason. **Data volume and query shape** are the reasons. The candidate said this and also said the choice was made before he joined.

**Search engine features to be able to name:** **inverted index**, **full-text search** with relevance scoring, **fuzzy matching** (typos), **autocomplete**, **aggregations** (counts, averages, histograms over time), **filters**, **shards and replicas**, **near real-time indexing**.

**Limits to mention:** not a system of record for transactions, eventual consistency, heavy memory use, careful mapping and index design, harder joins.

### Cross Question 2: "SQL versus NoSQL: advantages and disadvantages?"

**A strong answer:**

| | Relational (Postgres, MySQL) | NoSQL (document, search, key-value) |
|---|---|---|
| Data shape | Structured, many relations | Flexible, nested, changing |
| Transactions and joins | Strong | Limited or per document |
| Scaling | Vertical first, then replicas and sharding | Built for horizontal scale |
| Consistency | Strong by default | Often eventual or tunable |
| Best for | Users, billing, orders, configuration | Events, logs, search, huge documents, caches |

The candidate said the same (structured versus unstructured, vertical versus horizontal) and added the **product thinking** angle: choose by how the data is read, not by habit. Add the **transactions and joins** row and "most real systems use **both**", which is what his system does (relational for users and config, search engine for pipeline data, Redis for cache).

### Cross Question 3: "What is a micro front end, and why did you use it?"

**A strong answer:** A micro front end splits a large web UI into **pieces built and deployed separately**, composed in one shell. **Why they used it:** several dashboards (some **white-labeled** for clients, some internal) were being changed in several places for the same feature. They moved the **shared components and libraries** to one code base that all dashboards reuse. **Trade-offs to state:** shared design system versioning, bundle size, runtime composition, and a need for clear contracts. (A shared component library is often enough. Use true micro front ends when separate teams must deploy independently.)

---

## Part 3: Real-time alerts and notifications

### Cross Question: "How do you send real-time alerts when prices change every few seconds?"

**What it really asks:** "How does data reach the user fast, and how do you avoid doing too much work?"

**A strong answer:**
- **Separate the three jobs:** (1) **get data** (price feed and signals), (2) **decide** (does a rule fire?), (3) **deliver** (email, push, in-app).
- **Get data:** the price API is the bottleneck, so **pull only when needed** (here only when the alert uses price), **batch tickers**, and **cache**. For true real-time, use a **streaming** vendor feed, not repeated polling.
- **Decide:** evaluate **rules per user** (for example "sentiment up more than 50 percent and buzz rising") when new data arrives, not on a timer for every user. Defaults can be changed per user and are stored in the relational database.
- **Deliver:**
  - **Email** for the first phase (simple, works offline).
  - **In-app live updates** next: **SSE** (one-way, simple, works through proxies), **WebSocket** (two-way, more infrastructure), or a **managed push service** (Firebase for mobile and web push). The candidate listed these options as the plan. A good rule: **SSE for one-way alerts**, WebSocket only if you need two-way messages.
  - Always keep email as a fallback, and **deduplicate** so the same alert is not sent twice.

**What the candidate said:** price flag, user-configurable rule (sentiment, buzz), emails now, WebSocket or SSE or Firebase planned. The interviewers wanted the **feed and the decision** explained more clearly.

---

## Part 4: Delivery, events and AI

### Cross Question: "How does code go from a developer to the cloud?"

**A strong answer:** Push, **GitHub Actions** run tests, each pull request gets its **own preview environment** that anyone can test, merge to the development branch, an automatic pull request from development to production, deploy to AWS on merge. The candidate built this himself. Add: **tests as gates**, **rollback**, **environment secrets**, **infrastructure as code**.

### Cross Question: "Have you used event-driven architecture? What happens when a message is not delivered?"

**A strong answer:**
- **Why events:** **decouple** slow or optional work from the request (send an email, an OTP, update analytics) so the main service stays fast and independent.
- **Failure handling:**
  - **At-least-once delivery** means duplicates are possible, so consumers must be **idempotent** (same message twice gives the same result).
  - **Retries with exponential backoff and jitter.**
  - After N failures, move to a **dead-letter queue** for inspection and replay.
  - **Acknowledge only after success.**
  - **Outbox pattern** so a database change and its event are never lost apart from each other.
  - **Monitor queue depth and age.**
- **Kafka vs a simple queue:** Kafka is a **replayable log** for high volume and many consumers. A managed queue (SQS, BullMQ) is enough for most task and email jobs. The candidate said Kafka was "enterprise grade" and not used much, but described the **DLQ and manual inspection** correctly. Say the **numbers-based choice**.

### Cross Question: "Have you used generative AI or LangChain? Caching?"

**A strong answer for the AI part:** name the use, the reason for an agent framework, and the **guardrails**: structured output, source citation, human review of stored data, rate limits and cost. The candidate described an open-source civic-information app that uses agents to **collect public data** about elected representatives from public pages and store it. Add how you **check accuracy** (sources, validation, manual review).

**Caching:** a single **Redis** instance as a distributed cache. Add what you cache, TTL, invalidation and what happens when Redis is down.

---

## Part 5: Behavioural

### Cross Question: "On delivery day, much is still pending and requirements are not met. What do you do?"

**What it really asks:** "Do you manage risk early and honestly?"

**A strong answer (the candidate gave three points, here with more):**
1. **Communicate early and clearly:** what is done, what is pending, blockers, risks. No surprises.
2. **Re-scope with the stakeholder:** cut to the **smallest useful release** (must-have versus nice-to-have).
3. **Deliver in phases:** release pieces incrementally behind a **feature flag**, so integration and infrastructure issues appear early.
4. **Reset expectations:** a revised date and a clear status.
5. **Afterwards:** find why it slipped (estimate, change in requirement, dependency) and fix the process.

### Other short questions

| Question | A strong answer shape |
|---|---|
| Role split frontend vs backend, rate yourself | Give a split and an example of the hardest problem in each. Avoid only "8 out of 10" |
| Hobbies | A real project, what you learned, one non-tech interest |
| How do you follow new technology? | Blogs, communities, then **try one thing a month** and judge if it fits the product |
| How involved are you in management? | Split time: code, review, planning. Give an example of unblocking someone |
| Your questions for them | Daily challenges, tools (AI coding tools, cloud services), roadmap cadence (quarterly), team size and sites |

**What they said:** quarterly plans, a product roadmap, AWS managed services, AI coding tools help engineers who are new to a technology, and a large engineering organisation across several cities.

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| Long, mixed first project answer | One-sentence product, then a left-to-right picture, then your part |
| "100 customers, why a search database?" | Reason from data volume and query shape, not customer count |
| Stability answered by "we have not crashed" | Add monitoring, load tests, and the growth plan |
| Real-time feed question answered vaguely | Split: get data, decide, deliver. Name the feed, the rule evaluation and the channel |
| Event-driven answer stopped at DLQ | Add idempotency, retries with backoff, outbox, queue metrics |
| Hobby and trend questions answered thinly | Prepare a short, real answer for each |
| Communication lagged on a poor connection | Test audio, speak slower, repeat the question before answering |

## Common mistakes

- Starting a project explanation with details instead of the picture.
- Choosing a database by name instead of by access pattern.
- Saying "no issues" without monitoring.
- Polling a vendor API for every user instead of batching and caching.
- Using WebSocket where SSE is enough.
- Event handlers that are not idempotent.
- Telling a team about a delay only on delivery day.

## Practice questions (cover the answers, say them aloud)

1. Explain your latest project in four minutes, left to right.
2. Who owns what between a data team and a platform team?
3. Why a search database for this data? What are its limits?
4. SQL versus NoSQL in a table, with an example from your system.
5. What is a micro front end and when is a shared library enough?
6. How would you deliver real-time stock alerts end to end?
7. SSE, WebSocket or Firebase: which and why?
8. Describe an event-driven flow with retries and a dead-letter queue.
9. How does a pull request reach production in your team?
10. It is delivery day and half is pending. What do you say and do?
