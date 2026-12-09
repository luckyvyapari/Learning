# Screening Round: Alert Latency, Lambda and Monolith vs Microservices: Long Guide

Interview date: 2026-09-18. A 55-minute **first-round technical and product screening** for a full-stack engineer at an early-stage wealth-technology startup. Two interviewers (a principal engineer and a product lead). Style: **"tell me about decisions you made"**, not coding. This is the round that comes **before** the take-home in the other two guides in this series.

Tags: system-design, caching-queues-search, behavioral-hr

Quick version for revision: [2026-09-18-screening-alert-latency-and-architecture-quick.md](../quick/2026-09-18-screening-alert-latency-and-architecture-quick.md)

How to read this guide: every section has **What it really asks** (easy words), **A strong answer** (technical), and **What the candidate said / what to add**.

---

## Words you need

| Word | Easy meaning |
|---|---|
| **Ingestion** | Pulling raw data from many sources into your database |
| **Signal** | A simple result computed from data (strong buy, weak sell) |
| **Rule book** | Fixed rules that turn numbers into a signal. No AI |
| **TTL** | How long a cached value is kept before it expires |
| **Aggregation query** | One query that groups and counts many records at once |
| **Chunking / pagination** | Splitting a big list into small groups |
| **N+1 problem** | One query to get a list, then one more query per item |
| **Race condition** | Two things change the same data at once and the result depends on timing |
| **Monolith** | One deployable application |
| **Microservice** | A small separate service that scales and deploys on its own |
| **Observability** | Logs, metrics and traces that show what the system is doing |

---

## Part 1: The system the candidate described (alerts product)

**The question:** "Tell me about the most important technical decisions in the last two years. Problem, options, choice."

**The candidate's story, with the architecture made clear:**

1. **Data team** runs workers that **ingest** from social sites, news and search trends for a **fixed universe of stocks** (30 at first, then about 120). Targeting a list, not "everything", keeps cost and volume low.
2. A separate **machine-learning** step scores **sentiment** per document. Counts and scores are stored as numbers in **Elasticsearch**.
3. **Prices** come from a **market data provider**, pulled by a separate service.
4. A **platform service** reads the numbers and applies a **rule book** (for example "mentions up more than 50 percent from yesterday and sentiment above a threshold gives strong buy") to produce a **signal** (strong buy, weak buy, weak sell, strong sell) with **citations** (last 90 days, how it was calculated).
5. **Per-user configuration:** users can switch sources off or change thresholds (a small-cap investor may want "buy" at a 20 percent rise). So **signals are computed per user preference from shared numbers**, not stored one-size-fits-all.
6. **Delivery:** dashboard (pull) and **pre-market email alerts** (push, through a **queue**).
7. **No AI in the signal path:** a wrong signal could lead to a wrong investment, so the rules are deterministic and auditable. AI is used in a **separate research assistant**.

**What it really asks:** "Do you understand your own system end to end, and why it was built that way?" The interviewers drew it back to a clear picture: *universe, sources, store, rules, per-user match, delivery.* Practise drawing this on one page.

### Cross Question: "Where was the biggest latency, and how did you fix it?"

**A strong answer (the three fixes in order, with numbers):**

| Step | Problem | Fix | Effect |
|---|---|---|---|
| 1 | **One query per stock** (30 stocks means 30 calls, the N+1 pattern), plus a third-party price call per stock | **One aggregation query for the whole list**, price data fetched in one batch | From tens of seconds toward about 5 seconds |
| 2 | 100 stocks in one request is heavy | **Chunk** the list (for example 3 pages of about 33), run the **chunks in parallel**, let the front end render as each returns | Lower tail latency, partial results sooner |
| 3 | Still computed at request time | **Precompute on a schedule** (every 15 minutes), store in **Redis** with a **15-minute TTL**, replace the old version when the new one is ready | About **1.5 seconds** per request |

**What the candidate said:** exactly these (aggregation pipeline fix, chunking into parallel pages, cron plus Redis with a 15-minute TTL). Good, concrete and measurable.

**Add:** say the **pattern names** (N+1, batching, pagination, precompute, cache-aside) and the **trade-off**: data can be up to 15 minutes old, so the screen shows **"updated at"**.

### Cross Question: "Redis with a 15-minute TTL. Any race conditions?"

**What it really asks:** "Do you know what can go wrong with a cache?"

**The candidate said** no, "it is fairly linear". That is the weak spot. A strong answer lists real cases:
- **Stampede:** the key expires and many requests rebuild it together. Fix: **refresh before expiry** (the cron already helps), jitter, **lock so one request rebuilds**, serve **stale while refreshing**.
- **Torn update:** a refresh writes keys one by one, so a user sees half old and half new data. Fix: **write a new versioned key, then switch a pointer** (atomic swap).
- **Per-user data in a shared key:** never put personal results in the shared cache key, or **include the user and config version in the key**.
- **Source failure:** if the refresh fails, keep serving the **last good copy** and alert.
- **Two refresh jobs at once:** use a **lock** or run one scheduler.

### Cross Question: "Are you allowed to use that price source commercially?"

**What it really asks:** "Do you think about licensing and vendor risk?"

The candidate had switched provider after a previous agreement ended, and said there is a key and a licence. A strong answer: **check the terms** (many free public price feeds are for personal use only), prefer a **licensed vendor** for a paid product, keep the data behind **one adapter** so a vendor can be swapped (as they did), and **store what you are allowed to store**.

---

## Part 2: Lambda choice

### Cross Question: "Why Lambda? Why not for everything? Why not cron on Lambda?"

**A strong answer:**
- **Why Lambda here:** no servers to manage, **auto scale**, pay per use, easy deploy with a framework such as AWS SAM, good for **independent, event-style jobs** (fetch data, build a chart, compute alerts).
- **Limits:**
  - **Time limit** (15 minutes), so no long-running jobs. The candidate's alert job took about 30 seconds, which is fine but needs care.
  - **Cold starts** add latency on the first call.
  - **Connection management** to databases and Redis is harder (many short-lived instances).
  - **No built-in clock:** Lambda does not run by itself. It needs a **trigger**: a **scheduler** (EventBridge rule), a queue, or an HTTP call. The candidate said "cron cannot run in Lambda", which is **not quite right**: a **scheduled event can trigger a Lambda**. The correct statement is "Lambda has no process that stays alive, so you need a trigger, and long jobs need another service".
  - Local testing and observability need extra setup.
- **Use servers or containers when:** long-running work, steady high traffic (cheaper per request), websockets, heavy start-up, many database connections.

(See also the longer Lambda discussion in the alert-system and backend-fundamentals guides.)

---

## Part 3: Monolith, microservices or SOA?

### Cross Question: "Starting from scratch, how do you decide? Any non-technical reasons?"

**A strong answer:**
1. **Start with a modular monolith** when the team is small, requirements change fast and traffic is low. One deploy, simple debugging, simple transactions.
2. **Extract a service when you have evidence**: a part needs **independent scaling**, a different **release speed**, a different **language or runtime**, strict **isolation** (payments, auth), or a **separate team** owns it. Evidence comes from **observability** (latency, database load).
3. **Non-technical reasons:**
   - **Team size and skills.** Five engineers cannot run twelve services well. This is the **"you build it, you run it"** cost.
   - **Business model.** Few enterprise customers with manual contracts do not need a self-service payment microservice.
   - **Compliance and ownership**, and **time to market**.
   - **Hiring:** a stack that people can learn.
4. **Danger signs of too early microservices:** distributed debugging, network failures, data consistency, more infrastructure than product.

**What the candidate said:** monolith first, extract on observed latency or database issues, team size matters, authentication already a microservice, Lambda functions separate. Solid.

---

## Part 4: Product thinking story

**The question:** "Tell a story where you thought about the user, not the technology."

**A strong answer structure (STAR: situation, task, action, result):**
- **Situation:** new clients struggled at onboarding, and the dashboard showed too much (pop-ups, graphs).
- **Task:** decide what the user came for.
- **Action:** the main job is **"see the alerts"**. Rebuild the dashboard so **alerts come first**, then supporting documents. Cut what does not help that job. Then found that for one stock there were **10,000 documents** to read in a 20 to 30 minute research session, so proposed a **summarising multi-agent assistant**, prototyped it, **presented it to the founders**. Because summaries are slow, results are **sent by email** and cached.
- **Result:** the feature became popular with customers.

**Add the number** (how many users, how much time saved, how onboarding completion changed). Interviewers like "from 20 minutes to 2 minutes".

---

## Part 5: Career and fit questions (short answers that work)

| Question | A strong answer shape |
|---|---|
| Biggest strength? | "Figuring things out, and thinking about the user, so I choose the simplest solution." Then give the story above |
| What next in your career? | Be honest: more ownership, product and tech together, small company. Avoid sounding bored by coding |
| Leadership? | Ownership culture produces leadership. Show you can lead without the title |
| Learning plan? | Name concrete topics (operating systems, networking, security, AI product work) and how you study |
| Engineer vs product-manager pull? | "Complementary: I decide the right problem, then build it." Keep the engineering role first for an engineering job |
| Domain knowledge (assets beyond shares)? | The candidate said "not much, I will read". Better: "Equities mostly. I have read about bonds, funds and ETFs and will study the rest before the next round" |

**Questions to ask at the end (good ones used here):** what the **first 90 days** look like, ownership level, team structure, how decisions are made.

**What the interviewers described (useful to know):** a flat company, individual contributor ownership of one product vertical end to end, no "MVP glitches" (robust and reliable), weekly results, a **small take-home** next (about one week window), then a review round, then a founder round.

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| "No race conditions" | List stampede, torn update, per-user keys, failed refresh |
| "Cron cannot run in Lambda" | A scheduler triggers Lambda. Say what Lambda cannot do instead: stay alive, run past 15 minutes |
| Weak domain answer (asset classes) | Prepare a one-line answer: equities, bonds, funds, ETFs, cash, real estate, alternatives |
| Product story without numbers | Add users, time saved, before and after |
| Unclear on the licence of the data source | Know the terms of every data source you use |
| Long answers with several topics | Answer first in one sentence, then detail |

## Common mistakes

- One query per item in a list.
- Doing the heavy calculation on every request instead of ahead of time.
- Cache with no failure plan and no "updated at".
- Saying "no race conditions" without checking.
- AI in the part of the product that must be exact.
- Microservices before the team and traffic need them.
- Using a data feed whose licence does not allow commercial use.

## Practice questions (cover the answers, say them aloud)

1. Draw your alert system end to end in one minute.
2. Why is there no AI in the signal path?
3. How do you compute a signal when each user has different thresholds?
4. Walk through three steps that cut latency from many seconds to 1.5.
5. What is the N+1 problem and how did you remove it?
6. What can go wrong with a Redis cache and a 15-minute TTL?
7. Why Lambda? When would you leave Lambda?
8. How do you run something on a schedule with Lambda?
9. Monolith or microservices for a new product? Name two non-technical reasons.
10. Tell a product story with a number.
