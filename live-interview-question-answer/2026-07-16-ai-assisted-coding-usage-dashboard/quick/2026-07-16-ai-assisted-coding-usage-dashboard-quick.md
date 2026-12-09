# AI-Assisted Coding Round: Usage Dashboard: Quick Guide

Interview date: 2026-07-16. Fast revision. Full explanation, schema and tables: [2026-07-16-ai-assisted-coding-usage-dashboard-long.md](../long/2026-07-16-ai-assisted-coding-usage-dashboard-long.md).

Tags: engineering-practices, react-nextjs-frontend, databases-sql, ai-llm-agents

## Main question
Build a **web dashboard** for the head of engineering showing **usage of AI coding tools** (two tools, several employees, dummy JSON data), using an AI coding tool. Then: "how does the real data flow from the tools' usage APIs?"

**Answer in one line:** scope with questions, write a checklist and data model first, build in phases with the AI, run after each phase, then explain connector, sync, upsert, aggregate.

## What the interviewer tests
Scoping, **driving the AI** (plan, phases, review), **understanding the data**, and the **real pipeline**.

## 60-minute plan
0 to 8 scope and checklist. 8 to 12 plan and data model. 12 to 22 phase 1 running. 22 to 35 charts and pages. 35 to 45 fix and test. 45 to 55 explain the data flow. Last 5 questions.

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | Data flow end to end? | **Connector per tool** returns a common record. **Hourly or daily sync** with a watermark. Normalize. **Upsert** into a daily table. SQL aggregates for the dashboard. Log runs and alert on stale data. Secrets on the server |
| 2 | Scheduled sync vs live API calls? | Sync: fast, one failing tool does not break the page, controlled rate limits, **keeps history**, one schema. Live: freshest but slow and rate-limited. Add a "Refresh now" button |
| 3 | Map vendor data to your model? | `external_accounts` table, **match by email**, manual override. Sync the **members list** so missed employees are flagged. Normalize model names. Prices in a `model_prices` table |
| 4 | Data model? Is it a time series? | Yes: **`usage_daily`**, one row per employee, tool, model, day. Key `(employee_id, tool_id, model_id, date)` is also the upsert key. Plain Postgres is enough. **Tool is not model**: a tool uses several models |
| 5 | Testing? | Unit tests for aggregations. Seeded data. **One time-range value in the URL** for all widgets. Click through every page. Make the AI explain its code |

## Schema in short
`employees`, `tools`, `models`, `external_accounts`, **`usage_daily`**, `model_prices`, `sync_runs`.

## What went wrong in the interview
- Subscription of the usual editor expired, switched tools at the start.
- 17 minutes of planning, first app at minute 32.
- Filters and time ranges did not work, and no checklist to review against.
- Did not understand the AI-generated `usage.json`.

## Words in 10 seconds
- **Tool / model / provider:** product / AI inside / company running it.
- **Upsert:** insert, or update if it exists.
- **Watermark:** how far the sync has got.
- **Time series:** a row per thing per time period.
- **Spec-driven:** plan first, build in phases.

## Say-it-aloud rules
1. Five sharp questions first.
2. Write the checklist and schema before prompting.
3. Small prompts, run after every phase.
4. Own the data model. Explain every generated file.
5. Narrate why you ask the AI for each step.
6. Test your tools the day before.

## Mistakes to avoid
- Planning for 17 minutes.
- Accepting code or data you cannot explain.
- Mixing up tool and model.
- Live vendor calls from the page.
- No unique key, so duplicates.
- A selector that changes one chart only.
- No tests.
