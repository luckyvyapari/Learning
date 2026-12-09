# System Design: Explain a System You Built (Serverless Alert System): Long Guide

Interview date: 2026-07-16. A 60-minute round for a full-stack role at a startup that sells to large companies and often **installs its software inside the customer's own cloud (on-prem)**. The interviewer asked the candidate to **present a past project** (a serverless, event-driven stock-alert system), then cross-questioned it on scale, failures, serverless and delivery.

Tags: system-design, caching-queues-search, databases-sql

Quick version for revision: [2026-07-16-system-design-alert-system-quick.md](../quick/2026-07-16-system-design-alert-system-quick.md)

How to read this guide: every question has **What it really asks** (easy words), **A strong answer** (technical), and **What the candidate said / what to add**.

---

## The project the candidate presented

- Product: a research dashboard for market sentiment. Users get **alerts**: buy, sell, strong buy, strong sell, per stock.
- **Scheduled alerts:** computed every **15 minutes** for everyone (general alerts).
- **On-demand alerts:** user changes the date range, the system computes for that date.
- **Portfolio alerts:** a user keeps one or more portfolios (lists of stocks), sees only alerts for those.
- **Custom parameters:** user sets rules, for example "alert if social buzz rises 20 percent".
- **Request path:** client -> gateway -> auth service -> billing/plan check -> server -> **alert Lambda** (computes) -> Elasticsearch and a price API -> Postgres -> Redis cache.
- Scale given: **100+ client teams, about 500 users**, each user makes **30 to 300+ API calls a day**. About **100+ stocks**.
- Problems solved before: **Lambda timeouts (20 to 30 seconds)**, fixed with pagination and then an Elasticsearch **aggregation** instead of many parallel calls, then a **Redis cache**.

Words you need:

| Word | Easy meaning |
|---|---|
| **Serverless (Lambda)** | You upload a function, the cloud runs it on demand and bills per run. No server to manage |
| **Cold start** | The first run after idle is slow, because the cloud must start a fresh copy |
| **CAP theorem** | In a distributed system, when the network splits, you must choose between staying consistent or staying available |
| **TTL** | Time to live: how long a cached value is kept |
| **Write-through / cache-aside** | Two ways to keep a cache and database in step |
| **Fan-out** | One event becomes many small jobs (one per user) |
| **On-prem** | The customer runs your software in their own servers or cloud account |
| **IaC (infrastructure as code)** | Describing servers and networks in files (Terraform and similar) so they can be created again anywhere |

---

## Main Question

> Walk us through a system you designed and built: the problem, requirements, data model, API, architecture, the problems you hit and the trade-offs.

**What it really asks:** "Can you explain your own work in an organized way, with numbers, and defend each choice?"

**A strong structure (the candidate mostly did this, but it ran about 25 minutes without a break):**
1. **One-line problem and user.** "Traders need alerts before the market opens, accurate to the minute."
2. **Requirements:** functional, then non-functional with **numbers**.
3. **Data model** (3 to 4 tables).
4. **API** (a short list).
5. **Architecture** (one diagram, left to right).
6. **Problems and fixes, in order**, each with before and after numbers.
7. **What I would do next.**

**Tip:** stop every 5 minutes and ask "any questions so far?". The interviewer then steers you. The candidate did this once at minute 25. Do it earlier.

### Requirements, said cleanly

**Functional:**
- See scheduled alerts, refreshed every 15 minutes.
- See alerts for any past date on demand.
- Create alerts from user parameters (for example buzz change above a threshold).
- Follow alerts for stocks in a portfolio.

**Non-functional (with reasons):**
- **Accuracy:** a wrong alert is worse than a late one. Date and time frame logic must handle **market hours, weekends, holidays and half days**.
- **Timeliness:** alerts must be ready **before the market opens** (for example by 8:30 for a 9:30 open).
- **Latency:** results in 1 to 2 seconds for common views.
- **Availability:** the dashboard must work during market hours.
- **Security and plans:** only logged-in, paying users see the pro features.

### A better data model than the one drawn

The candidate drew users, alerts and portfolios, storing the ticker list inside the portfolio. Cleaner version:

```sql
users        (id PK, team_id FK, email, plan)
portfolios   (id PK, user_id FK, name)
portfolio_items (portfolio_id FK, ticker, PRIMARY KEY (portfolio_id, ticker))
alerts       (id PK, ticker, signal,          -- buy | sell | strong_buy | strong_sell
              window_start, window_end,       -- the time frame this alert covers
              generated_at, params_hash,      -- which rule set produced it
              INDEX (ticker, window_end DESC))
user_alert_rules (id PK, user_id FK, ticker NULL, metric, operator, threshold, active)
```

- A **join table** (`portfolio_items`) beats a ticker array: you can ask "who holds AAPL?" with one indexed query. That question is exactly what you need for **fan-out** (CQ4).
- `params_hash` lets you **reuse** an alert computed with the same rules instead of computing again.
- General alerts are the **same for everyone**, so they are computed once, not per user. This was a key good decision.

### API (short)

```
GET  /v1/alerts?date=YYYY-MM-DD&page=1      -> general alerts (cached)
GET  /v1/portfolios/{id}/alerts?date=...    -> only my stocks (filter of the general set)
POST /v1/alerts/custom                      -> body: rules, returns alerts for those rules
POST /v1/rules                              -> save a rule to be watched (future feature)
```

---

## Cross Questions

### Cross Question 1: "How many users, how many requests? Size it."

**What it really asks:** "Do your numbers hold up?"

**A strong answer:**

| Item | Number |
|---|---|
| Users | about 500 (100+ client teams) |
| API calls | 500 x 30 = **15,000 a day**; heavy users 300+, so maybe **50,000 a day** |
| Average rate | 50,000 / 86,400 = **about 0.6 per second**. Peak (market open) 10x = **about 6 per second** |
| Scheduled run | every 15 minutes = **96 runs a day** |
| Stocks | 100 per run = **9,600 alert rows a day** (about 3.5 million a year) |
| Per user personal alerts | only for pro users with custom rules |

**What the candidate said:** 500 users, 30 to 300 calls, a cron every 15 minutes. He then computed alerts as "400 an hour, 960 a day". **That is wrong:** 100 stocks x 4 runs x 24 hours = **9,600**, not 960. Always re-check arithmetic aloud. It is a small slip, but interviewers notice.

**Conclusion to say:** this is a **low-traffic, spiky** system (spike at market open). A single Postgres and a cache handle it. The challenge is **correctness and timing**, not volume.

### Cross Question 2: "CAP theorem. What did you choose?"

**What it really asks:** "Do you understand CAP, or only the words?"

**Easy picture:** if two data centers lose contact with each other, each can either keep answering (and maybe be out of date) or stop answering (and stay correct). You cannot have both. This only matters when the network **splits**.

**A strong answer:**
- **Partition tolerance is not optional** in a distributed system. The network will fail sometimes. So the real choice is **consistency vs availability during a partition**.
- For **alerts shown on a dashboard**: choose **availability** (show the last good alerts, a few minutes old) with **eventual consistency**. A 15-minute-old alert is acceptable; a blank page is not.
- For **billing, plan limits and user data**: choose **consistency**.
- With a **single region and a single primary database**, you are not really exposed to partitions between replicas, so CAP matters less. Say that clearly.

**What the candidate said:** "Partition tolerance was not needed because our clients are in the US." This is the common mistake. Partition tolerance is not about where users are; it is about the network failing between your own components. Correct it as above.

### Cross Question 3: "Why Lambda and not EC2 or ECS?"

**What it really asks:** "Can you justify serverless, and do you know where it hurts?"

**A strong answer (trade-off table):**

| | Lambda | ECS / containers | EC2 |
|---|---|---|---|
| Ops work | Lowest | Medium | Highest (patching, scaling) |
| Cost at low or spiky use | **Cheapest** (pay per run) | Pays for idle | Pays for idle |
| Cost at steady high use | Gets expensive | Cheaper | Cheaper |
| Time limit | 15 minutes per run | None | None |
| Cold start | Yes | No | No |
| Fits long jobs, WebSockets | No | Yes | Yes |
| On-prem or other clouds | **Hard** (AWS-only) | **Easy** (containers run anywhere) | Medium |

- **Good reasons for Lambda here:** small team (3 engineers plus a data team), independent pieces, spiky load, per-customer (white-label) deployments with no server to look after, simple monitoring in CloudWatch.
- **Reasons to move to containers (ECS/Fargate):** steady load, jobs near the 15-minute limit, need for connection pools to the database (Lambda opens many connections, so use **RDS Proxy**), and **customers who want on-prem** (this interviewer's company installs in the customer's cloud, where AWS-only Lambda does not travel).
- Say: "Lambda for spiky, independent tasks. Containers for the core API when load is steady or portability matters."

**What the candidate said:** small team, don't want to manage servers, ECS sounds like a good next step. Fine. Add the portability and cost-at-scale points.

### Cross Question 4: "Cold starts. Don't users feel the lag?"

**What it really asks:** "Do you know the proper fixes?"

**A strong answer, from simple to strong:**
1. **Keep-warm ping** (the candidate's cron calling a health endpoint). It works at small scale but is a hack: it keeps only one copy warm, and a burst of 50 users still hits cold copies.
2. **Provisioned concurrency:** pay to keep N copies always ready. This is the **proper fix** for user-facing functions.
3. **Smaller package, lazy imports, faster runtime** (less to load, so the cold start is shorter).
4. **Do not call Lambda on the hot path at all:** serve from the **cache** (Redis) or database and run Lambda only to **fill** it. The candidate partly did this.
5. **Move the hot API to a container service.**

### Cross Question 5: "500 users, the 5 PM cron sends alerts one by one. Do you see lag?"

**What it really asks:** "How do you send many notifications reliably, without a slow loop?" (This is the main design question of the interview. The candidate misunderstood the question at first.)

**The scenario:** alerts are stored. At a fixed time a job must **deliver** (email, push) to each user who follows those stocks. For 500 users and maybe 500,000 stored alerts.

**Easy picture:** do not have one worker walk through 500 users in a line. Cut the work into small jobs and let many workers take them.

**A strong answer: fan-out with a queue.**
1. **Scheduler** (EventBridge or cron) triggers once per run. It does **one cheap thing**: "run `deliver_alerts` for window X".
2. A **planner** finds who needs what: join `portfolio_items` and `alerts` to get `(user, alerts)` groups. **Batch** the users (for example 50 per message).
3. Put **one message per batch** on a **queue** (SQS, or Bull/BullMQ on Redis if the team already runs Redis, which the interviewer mentioned).
4. A **pool of workers** takes messages in parallel. Each worker builds the message for each user and calls the email or push provider.
5. **Rate limit** the outgoing calls (providers limit you). **Retry with backoff**, then **DLQ**.
6. **Idempotency:** a table `deliveries (user_id, window_id, channel, status)` with a **unique key**. A retry never sends twice.
7. **Time-to-deliver check:** the job writes how long each batch took. Alert if it will miss the deadline (for example the 8:30 pre-market email).
8. **Pre-compute once:** since 80 percent of alerts are the same for everyone, build the **email body once per segment** and personalize only the small parts.

Numbers: 500 users x 1 email = 500 messages. At 20 per second that is 25 seconds. A single loop with 200 ms per send would take 100 seconds and, worse, **crash halfway with no restart point**. The queue makes it restartable.

**What the candidate said:** the cron runs on a Node server, sends emails in one sequential worker at 6 PM, "if urgent I would use an event queue", and mentioned an email service is planned. Correct direction. The earlier crash from a memory issue is exactly the reason a queue is better: a restarted worker continues from the queue instead of starting over.

### Cross Question 6: "Runtime alerts vs pre-computed alerts. When does the Lambda run?"

**What it really asks:** "What is computed ahead, what on request, and what are the latencies?"

**A strong answer:**

| Path | When | Latency | Source |
|---|---|---|---|
| **Hot general alerts** (today) | Pre-computed every 15 min | under 1 second | Redis, then Postgres |
| **Past dates already stored** (up to one year back) | Pre-filled | about 1 second | Postgres |
| **Old date never computed** | On demand | 3 to 4 seconds | Lambda, then stored |
| **Personal alerts with custom rules** | On demand per user | seconds | Filter the stored general set with the user's rules (no full recompute) |

- **Key idea:** custom rules are usually a **filter on stored data**, not a recompute. Do the filter in SQL or in a small function.
- **Cache keys** include the date and the rule hash: `alerts:{date}:{params_hash}`.
- **TTL aligned to the schedule:** a 15-minute TTL matches a 15-minute job, but if the TTL and the job drift, users see an empty cache. Better: the job **writes the new value to the cache after computing it** (write-through from the job) and the TTL is a safety net a little longer than 15 minutes.
- **Stampede:** when the key expires and 500 users open the app at 9:30, all call Lambda. Use a **lock (single flight)** or refresh before expiry.

**What the candidate said:** cache with a 15-minute TTL and write-through, general alerts cached, personal ones computed on request, 3 to 4 seconds for old dates. Reasonable. Add the stampede protection and the filter-not-recompute point.

### Cross Question 7: "Lambda timeouts and slow responses. How did you fix them?"

**What it really asks:** "Walk the optimization story with numbers."

**A strong answer, in order (the candidate's story, tidied):**

| Step | Problem | Fix | Effect to quote |
|---|---|---|---|
| 1 | One call for 30 stocks took 20 to 30 s (many price and document calls) | **Pagination**: 10 stocks per call, three pages, front end merges | No call over the timeout |
| 2 | Ten parallel Elasticsearch calls per page | **One aggregation** query for all tickers in the same time frame (`terms` aggregation by ticker, `date_histogram` for time) | Fewer round trips, lower load |
| 3 | Repeated identical requests | **Redis cache** | Most requests answered in under a second |
| Later | The page-merge logic lived in the browser | Moved to the server | Simpler client |

**Add:** the better long-term fix for long work is **asynchronous**: return `202 Accepted` with a job id, compute in the background (a queue, or a Step Functions workflow), and let the browser poll or get a push. Lambda timeouts then stop mattering.

Also: **set a timeout on every external call** (price API) and **cache the price data** you fetch from the vendor so you do not call it for each alert.

### Cross Question 8: "A user wants: when price hits a level, alert me (or sell). Do you support it?"

**What it really asks:** "Can you design a **watch** system (the reverse of a lookup)?"

**First, scope:** the platform advises, it does not place trades. So: **notify only**. Executing a trade needs a broker connection, regulation and consent. Say that and move on.

**A strong answer:**
- Store rules: `user_alert_rules (user_id, ticker, operator, threshold, active, last_triggered_at)`.
- **Evaluate on each price update**, not by scanning all rules every minute:
  1. A price feed or a poller writes the new price per ticker.
  2. For that ticker, query only its rules: `WHERE ticker = ? AND active AND ((operator='>' AND ? > threshold) OR (operator='<' AND ? < threshold))` with an index on `(ticker, operator, threshold)`.
  3. For each matching rule, **enqueue a notification** (same queue as CQ5).
  4. **Mark the rule fired** (or set a cooldown) so the user does not get it every minute.
- **Where prices come from:** a vendor's alert or webhook feature if it exists (cheapest), otherwise your own poller at a fixed interval. Be honest about **delay**: say "alerts are as fresh as our price feed".
- **Scale thought:** rules per ticker are few. The index makes the check cheap. Keep an **in-memory sorted list per ticker** if rules grow to millions.
- Dedupe, quiet hours, and per-user limits on the number of rules.

**What the candidate said:** "That is what a broker app does. We only inform. Planned: store a user alert with a condition, either create the rule at the price vendor or use a webhook." Correct and honest. The evaluation detail above is what makes it a complete answer.

### Cross Question 9: "Single points of failure."

**What it really asks:** "Go through each box."

**A strong answer:**

| Part | Risk | Fix |
|---|---|---|
| Auth, gateway | Down | Managed gateway, multiple zones |
| Lambda | Cold start, timeouts, throttling | Provisioned concurrency, timeouts, reserved concurrency |
| Redis | Down or full | Cluster or replica with failover. **Fallback to database**, but protect it with a lock so it is not flooded |
| Postgres | Primary fails or slow | Multi-AZ failover, read replica for dashboards, indexes on `(ticker, window_end)`, connection pooling (RDS Proxy) |
| Cron job | Crashes (memory) | Run as a managed scheduled task, make jobs **resumable and idempotent**, alert if it did not finish by a deadline |
| Price API | Slow or down | Timeout, cache last good price, show "data delayed" |

The candidate named Redis, Postgres, Lambda scaling and the cron crash. Good. Add the **deadline monitoring** (a heartbeat that pages someone at 8:15 if the pre-market job is not done).

---

## About the role (what the interviewer said)

This is useful for choosing what to emphasize in similar interviews:
- The product is **B2B enterprise**, with **confidential data**, so many customers want **on-prem or private-cloud installs**.
- That makes the job heavier on **platform work**: deployments, patches, bug fixes, **infrastructure as code**, support for **several clouds** (so no cloud-specific features).
- It also has **agents everywhere** and a platform for **machine learning engineers** (change, deploy and evaluate models).
- The backend has many **customer-specific integrations** (sensors, logs) and **workflows and pipelines**.
- The front end is less than the job post said.

**What to prepare for such roles:** containers, Kubernetes basics, Terraform, queues, observability, and how to design software that **runs in any cloud**.

## Behavioural notes

- The candidate described a good team picture: 3 engineers plus a 6-person data team. Say "I own X" with one number.
- He asked what the role would look like, but the interviewer's reply showed the job differs from the post. **Ask early** whether the job is front-end heavy or platform heavy.
- He mentioned **learning product management for 3 to 4 months** and wanting to apply it. This is fine, but in an engineering-first startup, give one example before you ask for it.
- Language slipped between English and Hindi in the interviewer's lines. Keep technical sentences short and in English.

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| Long monologue (about 25 minutes) | Pause every 5 minutes with "any questions?" |
| 100 x 4 x 24 computed as 960 | Say each step: 100 stocks, 4 runs, 24 hours, 9,600 |
| "Partition tolerance not needed" | CAP says partitions will happen. Choose consistency or availability per feature |
| Keep-warm cron for cold starts | Provisioned concurrency, or serve from the cache and keep Lambda off the hot path |
| Misread the delivery question | Ask "do you mean sending or computing?" then give the queue and fan-out design |
| Sequential email loop | Queue, batches, parallel workers, idempotent deliveries, deadline alert |
| Webhook idea for trigger prices | Show the evaluate-on-price-update design with an index |
| No mention of long jobs | Use async: return 202 with a job id, compute in background |

## Common mistakes

- Treating CAP as "pick two of three" without saying a partition forces the choice.
- Using a cron plus a `for` loop to notify many users.
- Keeping a Lambda warm with a ping instead of provisioned concurrency.
- Storing a list of tickers inside a row, then needing "who follows X".
- Computing the same general alert once per user.
- Letting a 15-minute TTL expire at the exact moment of peak traffic.
- Promising automatic trading when the product only advises.
- No deadline monitoring for a job that must finish before the market opens.
- Arithmetic slips stated with confidence.

## Practice questions (cover the answers, say them aloud)

1. Present a system you built in 7 steps, with numbers.
2. What is CAP, and what did you choose for alerts and for billing?
3. Lambda vs containers: when each, and why would an on-prem customer matter?
4. Three ways to reduce cold starts, best first.
5. Design sending alerts to 500 users at 8:30 sharp, safely.
6. What is pre-computed and what is computed on request in your system?
7. How would you stop a cache expiry from flooding the compute at market open?
8. Design "alert me when the price crosses X".
9. Walk your system and name each single point of failure and its fix.
10. How would you redesign this to run inside a customer's own cloud?
