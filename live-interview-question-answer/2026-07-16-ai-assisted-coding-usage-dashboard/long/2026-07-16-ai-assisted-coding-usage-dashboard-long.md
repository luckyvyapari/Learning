# AI-Assisted Coding Round: Usage Dashboard for AI Coding Tools: Long Guide

Interview date: 2026-07-16. A 60-minute **AI-assisted coding round**. The candidate may (and is expected to) use an AI coding tool. The task: **build a web dashboard that shows how an engineering company uses AI coding tools**, then explain the data flow and fix what the AI got wrong.

Tags: engineering-practices, react-nextjs-frontend, databases-sql, ai-llm-agents

Quick version for revision: [2026-07-16-ai-assisted-coding-usage-dashboard-quick.md](../quick/2026-07-16-ai-assisted-coding-usage-dashboard-quick.md)

How to read this guide: every section has **What it really asks** (easy words), **A strong answer** (technical), and **What the candidate did / what to add**.

---

## The task as given

- A company has **two AI coding tools** (for example two different assistants). Some employees use them.
- The **head of engineering (admin)** wants **visibility**: who uses what, how much, at what cost.
- Build a **dashboard**. You choose the features. **Create dummy data** (a JSON file is fine) in a format you decide.
- **No login needed** for the interview. No GitHub repository needed.
- Later in the session the interviewer added: "Assume you are a **third party** building this for the company. You can call each tool's **usage API**, which returns users and their usage, broken down by model. How does the data flow end to end?"

What the interviewer is testing:
1. Can you **scope** a vague product in minutes?
2. Can you **drive an AI tool** (plan, phases, review), not only type prompts?
3. Do you **understand the data** the AI produced, and the **data model** behind it?
4. Can you design the **real data pipeline** behind a mock?

Words you need:

| Word | Easy meaning |
|---|---|
| **Tool vs model vs provider** | **Tool** = the product used by the developer (an editor assistant, a command-line agent). **Model** = the AI inside (several per tool). **Provider** = the company running the model |
| **Usage API** | A web service that returns how much a user used (requests, tokens, cost) |
| **Token** | A piece of text that the model reads or writes. Cost is counted per token |
| **Cron / scheduled sync** | A job that runs on a timer and copies data from a source into your database |
| **Upsert** | Insert a row, or update it if it already exists |
| **Time series** | Data points with a time, like usage per day |
| **Watermark** | A saved marker of how far you have synced, so the next run starts from there |
| **Spec-driven** | Write the plan first, then let the AI build from it in phases |

---

## Part 1: Scoping (the first 12 minutes)

### What the candidate did (good)

- Restated the goal in one line: "admin can see the entire usage history and which employee contributes most".
- Asked: **authentication?** (no), **static or live data?** (static, JSON file), **how many employees?** (about 10), **department fields?** (no, flat), **GitHub repo?** (no), **mobile?** (desktop first), **how to compute cost?** (hard-coded price per token).
- Chose a **small feature set**: overview with time ranges (7, 30, 60 days), sidebar, employees page, employee detail page, bar charts with legends, a model or tool breakdown.
- Chose a stack: **Next.js, Recharts, Tailwind with a component library, unit tests for data utilities.**
- Asked the AI tool to **ask clarifying questions first** and to **write a phased plan** (the "grill me" step).

These are the right moves. Asking five or six sharp questions beats starting to code.

### What to add: a requirements checklist you can verify

Write the requirements as a **short checklist the AI and you can both check at the end**. The candidate had the idea, but when the app came up the **time-range filter, the charts and the model split were wrong**, and the first review at minute 35 re-listed requirements from memory. A written checklist makes the review fast:

```
[ ] Overview: total tokens, total cost, requests, active users, top tool
[ ] Time range selector (7 / 30 / 60 days) changes EVERY widget on the page
[ ] Bar chart: tokens per day, stacked by tool, with a legend
[ ] Donut or bar: share of usage by model
[ ] Employees page: table with tokens, cost, last active
[ ] Employee detail: breakdown by tool and model, recent activity
[ ] Data loaded from JSON files only
[ ] Unit tests for the aggregation functions
```

### Clarify the words "tool" and "model"

The interviewer had to correct the candidate: the product is about **AI coding tools** (assistants and agents), not only **AI models**. A tool can call **several models**. So the data needs **both**:

```
tools    (id, name)                -- e.g. "assistant A", "assistant B"
models   (id, name, provider)      -- e.g. "model X"
usage rows reference tool_id AND model_id
```

Say this out loud in the first minutes. A wrong picture of the domain produces a wrong data model.

---

## Part 2: Driving the AI tool

### What a strong process looks like (60 minutes)

| Minutes | Step |
|---|---|
| 0 to 8 | Scope with questions. Write the checklist |
| 8 to 12 | Ask the AI for a **plan in phases** and a **data model**. Read both. Fix them |
| 12 to 22 | **Phase 1 only:** project, dummy data generator, one overview page with real numbers. **Run it** |
| 22 to 35 | Phase 2: charts, time range, employee pages. Run and **click through** after each phase |
| 35 to 45 | Fix bugs found against the checklist. Add tests for aggregation |
| 45 to 55 | Explain the real data flow (Part 3). Show the schema |
| Last 5 | Questions |

**Rules that score well:**
1. **Small prompts, one phase at a time.** A giant "build everything" prompt gives code you cannot explain.
2. **Run the app after every phase.** Do not wait until the end.
3. **Review the diff and the generated data.** You are responsible for what the AI wrote.
4. **Keep your own checklist** and tick items yourself.
5. **Narrate:** "I am asking the tool to X because Y". The interviewer scores your judgment.
6. **Say what the AI got wrong and how you caught it.** That is a strength, not a weakness.
7. **Have the tool ready before the call.** The candidate's editor subscription had expired and he had to switch laptops and tools at the start. Test your setup the day before.

### What went wrong in this session

- The **plan took about 17 minutes** and the build started late. The first working app appeared at about **32 minutes**.
- On first look: **the filters did not respond**, **a time-period selector did not change the data**, "users over time" was unclear, and the **model distribution needed a chart**. The candidate then re-read the original requirements and asked the AI to fix them. The fix was not finished before time ended.
- The interviewer asked **"What is `usage.json`? Is it a time series?"** and **"Is this how you would store it?"**. The candidate said he had not worked with time series and was unsure what the AI-generated file contained. This was the **most costly moment**: the data format was generated by the AI and **not understood or reviewed**.

**Lesson:** the **data model is yours**. Define it first (the schema below), give it to the AI, and check the generated JSON against it. Never accept a file you cannot explain.

---

## Part 3: The real data flow (the interviewer's deep dive)

### Cross Question 1: "You are a third party with access to each tool's usage API. Describe end to end how data gets from those APIs to the dashboard."

**What it really asks:** "Beyond the mock, can you design the ingestion, storage and read path?"

**A strong answer:**

```
Tool A usage API --\
                    >-- Scheduled sync job (hourly) --> normalize --> upsert --> Postgres --> API --> Dashboard
Tool B usage API --/                                       |
                                                    sync_runs log + alerts
```

1. **Per-tool connector.** One small adapter per tool that knows its API and returns a **common record**: `(employee_email, tool, model, date, requests, input_tokens, output_tokens, cost)`. Adding a third tool means adding an adapter, nothing else.
2. **Scheduled sync** (cron, a queue-driven worker, or a managed scheduler). **Hourly or daily** is enough for an admin dashboard. Keep a **watermark** per tool and per day, so each run asks only for new data.
3. **Normalize** names: map each tool's user identity to **your employee** (by **email**), each model name to your `models` table.
4. **Upsert** into a **daily usage table** with a unique key `(employee_id, tool_id, model_id, date)`. Re-running the same day updates the row instead of duplicating it. This makes retries and **backfills** safe.
5. **Store raw responses** (optional, in object storage) so you can re-process if the mapping was wrong.
6. **Read path:** the dashboard API runs **SQL aggregations** on the daily table. At 10 to 1,000 employees this is fast. Add indexes and caching later.
7. **Operations:** log every run in `sync_runs` (start, end, rows, errors). **Alert** if a tool has had no successful sync for 24 hours. Respect **rate limits** (backoff). Keep **API keys** in a secrets manager and never in the front end.

### Cross Question 2: "Why a scheduled sync and not calling the tool APIs live when the admin opens the page?"

**A strong answer (trade-off table):**

| | Scheduled sync into your database | Live calls on page load |
|---|---|---|
| Speed | **Fast** (your own database) | Slow (waits for external APIs) |
| Reliability | One tool being down does not break the page | One failing or rate-limited tool leaves a hole or an error |
| Rate limits | Controlled, one caller | Every page view calls the vendor |
| Cost | Predictable | Grows with page views |
| Freshness | Delayed by the interval (1 hour, say) | Instant |
| History | **Kept** (you can chart 6 months) | Often limited by the vendor's window |
| Comparing tools | Same schema, easy joins | Different formats on every call |

For an **admin dashboard**, "up to an hour old" is fine. Offer an optional **"Refresh now"** button that triggers one sync. The candidate gave a good reason (rate limits and one tool failing), and mentioned latency and an hourly job. Add **history retention** and **a single normalized schema**.

### Cross Question 3: "How does the vendor's data map into your data model?"

**What it really asks:** "Do you know the identity-mapping problem?"

**A strong answer:**
- Vendors return **their own user ids or emails**, and **their own model names**. Your system needs **your** employee id.
- Table `external_accounts (employee_id FK, tool_id FK, external_user_id, email)` links a person to each tool. **Match by email**, and keep a manual override for mismatches.
- **New people:** the sync also calls the tool's **members or seats API** (if any) and **creates missing employees or flags them** for the admin, so nobody is forgotten. The interviewer pressed on this: "If the admin forgets to add an employee, how do they get the subscription id?" Answer: **sync the member list automatically**, then review unmatched users.
- Store `model` as a normalized id. Keep the vendor's original name in a column for debugging.
- **Cost:** if the vendor gives cost, store it. If only tokens, compute from a `model_prices (model_id, input_per_1k, output_per_1k, valid_from)` table, so price changes do not rewrite history.

### Cross Question 4: "What does your data model look like? Is `usage.json` a time series? Would you store it like that?"

**What it really asks:** "Do you understand what you generated, and can you design the real tables?"

**A strong answer: three layers.**

```sql
employees        (id PK, name, email UNIQUE, active)
tools            (id PK, name)
models           (id PK, name, provider)
external_accounts(employee_id FK, tool_id FK, external_user_id, UNIQUE (tool_id, external_user_id))

usage_daily      (employee_id FK, tool_id FK, model_id FK, date,
                  requests, input_tokens, output_tokens, cost_usd,
                  PRIMARY KEY (employee_id, tool_id, model_id, date))   -- also the upsert key
model_prices     (model_id FK, input_per_1k, output_per_1k, valid_from)
sync_runs        (id PK, tool_id, started_at, finished_at, status, rows_written, error)
```

- **Yes, `usage_daily` is a time series**: one row per entity per day. A **time-series database** is not needed at this size. Plain Postgres with the primary key above is enough. Consider a time-series extension only at very large volume.
- **Why daily and not per request:** the dashboard asks daily totals. Per-request rows would be millions with no benefit. Keep **raw events** only if the vendor provides them and you need drill-down.
- **Write once, read often** is why SQL fits (the candidate said this).
- **Dashboard queries:**
  - Tokens per day, stacked by tool: `GROUP BY date, tool_id`.
  - Top employees: `GROUP BY employee_id ORDER BY SUM(cost_usd) DESC LIMIT 10`.
  - Time range: `WHERE date >= :from AND date < :to`, one parameter used by **every** widget.
- **Rollups:** if the table grows, add a monthly summary table.

**What the candidate said:** one tool vs LLM `type` field, subscription arrays on the employee, and "I would store service id". It did arrive at the idea that a tool and a model are different (a tool uses several models), but it came late and unclearly. The table above is a complete answer.

### Cross Question 5: "How would you test and verify the dashboard?"

(Not asked directly, but expected in an AI-assisted round.)

- **Unit tests for aggregation functions** (sum by day, by tool, top-N, time-range edges). These are pure functions, so tests are quick and the AI can write them.
- **Seeded, deterministic dummy data** (a fixed random seed), so numbers are the same on each run and you can check totals by hand.
- **One time-range state** (in the URL, for example `?range=30d`) feeding all widgets. This prevents the bug seen here, where the selector changed nothing.
- **Smoke check by clicking:** each selector, each page, each chart with an empty range.
- Ask the AI to **explain its code** for one component, as a check that you understand it.

---

## About the company (what the interviewers said)

Shown here only to help you prepare for similar startups:
- It builds **AI-content detection** (deepfakes, manipulated media) and a **brand protection** product for companies (finding scams and impersonation across the web, attaching evidence and policy labels, producing reports).
- Two tracks run in parallel: **core models** (long term) and **enterprise applications** on top. Developers build **lean applications and orchestration** around the models, for example **routing an image to a high or low resolution model**.
- They want someone who adds **unique value**: **maker-checker layers, architecture at scale, production readiness**, not only features.
- Team: a small founding group, the role gets guidance from senior engineers.

## Behavioural notes

- The candidate asked good closing questions (the next two years, the real challenges of the role). The answers were useful and long. Ask one question, then listen.
- He acknowledged "I have not worked with time series databases". Honest, but follow it with the structured answer above.

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| Tool subscription expired at the start | Test your editor, tool and screen sharing the day before |
| 17 minutes of planning | Plan for 8, build a running slice by 20 |
| Tool vs model confusion | Say "tools use models" and model both in the data |
| Requirements only in the head | Write a checklist and tick it |
| App not run between phases | Run after every phase. Click everything |
| Time-range filter broke | One range value in the URL, shared by all widgets |
| Did not understand the generated JSON | Define the schema first, check the AI output against it |
| Did not know if it was a time series | Name it: daily usage rows, one per employee, tool, model, day |
| Pipeline answer was scattered | Connector, normalize, upsert, aggregate, monitor. Five steps |

## Common mistakes

- Starting to prompt before the data model is decided.
- Accepting AI-generated data or code you cannot explain.
- Not running the app until most of the time is gone.
- Treating "tool" and "model" as the same thing.
- Calling vendor APIs live from the dashboard.
- No unique key, so a re-run duplicates data.
- Forgetting how a vendor's user maps to your employee.
- Selectors that change one chart only.
- No tests for the aggregation.

## Practice questions (cover the answers, say them aloud)

1. What do you ask in the first five minutes of a "build a dashboard" task?
2. What is the difference between a tool, a model and a provider, and how does it change the schema?
3. How do you split the 60 minutes with an AI tool?
4. Describe the data flow from a vendor's usage API to a chart.
5. Why sync on a schedule and not call the vendor live?
6. What is the upsert key for the daily usage table, and why?
7. How do you match a vendor's user to your employee?
8. Is this data a time series, and do you need a time-series database?
9. How do you make one time-range selector control every widget?
10. How do you check that AI-written code and data are correct?
