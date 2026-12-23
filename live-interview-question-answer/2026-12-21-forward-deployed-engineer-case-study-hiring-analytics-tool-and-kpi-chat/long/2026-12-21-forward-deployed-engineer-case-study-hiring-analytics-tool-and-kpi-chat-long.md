# Forward Deployed Engineer Case Study: Hiring Analytics Tool, Data Quality, Multi-Tenant Design and Chat With Data: Long Guide

Interview date: 2026-12-21. A roughly 95-minute **case study round** for a **forward deployed engineer** role. The case: a capability center's offer-to-join ratio is falling; design an analytics tool in two weeks that can be sold to many customers. Speaker labels in the recording are not always clear, so the candidate's answers are summarized.

Quick version for revision: [2026-12-21-forward-deployed-engineer-case-study-hiring-analytics-tool-and-kpi-chat-quick.md](../quick/2026-12-21-forward-deployed-engineer-case-study-hiring-analytics-tool-and-kpi-chat-quick.md)

Tags: system-design, product-management, ai-llm-agents, databases-sql

---

## Words you need

| Word | Easy meaning |
|---|---|
| **Forward deployed engineer** | An engineer who sits with a customer and ships a working solution fast |
| **Offer-to-join ratio** | Share of released offers where the person actually joins |
| **Cohort** | Offers released in the same period, followed together |
| **Canonical schema** | One fixed shape that every customer's data is mapped to |
| **Multi-tenant** | One system serving many customers with data kept apart |
| **Bronze, silver, gold** | Raw data, cleaned data, ready-to-report data |
| **KPI registry** | A list of metrics, each with its intent words and tested query |
| **RAG** | Fetch relevant documents first, then let the model answer from them |

---

## Part 1: Frame the problem

### Cross Question 1: "What do you understand from this case, and what is expected?"

**What it really asks:** Can you restate a vague problem and name what you will and will not build?

**What the candidate said:** Restated the facts: a capability center, offer-to-join ratio down from 65% in Q1 to 51% in Q3, joining lag up from 16 to 24 days, and only 66 of 118 declines with a recorded reason. Said it is an analytics system that tracks metrics, not a change to the hiring process itself.

**A strong answer:** Say it in four lines: **problem** (fewer offers turn into joins), **evidence** (ratio, lag, missing reasons), **product** (a decision-support tool, it does not decide or change history), **two-week goal** (a working slice the customer reacts to). Then ask who the user is and what decision they take.

**What to add:** Good restatement. Add the user and the decision, and say early that the tool supports decisions and cannot fix past quarters.

### Cross Question 2: "Customers use different systems, some only Excel. How do you handle inputs you cannot control?"

**What it really asks:** Can you design for messy data without forcing the customer to change?

**What the candidate said:** Proposed pulling from the ATS in tiers and making decline reason a required field in the ATS.

**A strong answer:** Never require the customer to change their process. Accept **push or pull**: CSV or Excel upload first, connectors later. Map every source to one **canonical schema** (tenant, offer, role, dates, status, reason). Keep the raw file. Treat missing fields as data to report, not as errors to reject.

**What to add:** A required field only works where you own the ATS. The interviewer pushed back: you cannot mandate things on hundreds of customers.

## Part 2: Find real value

### Cross Question 3: "Counter-offer is a large share of declines. Would you tell the customer it is the main problem?"

**What it really asks:** Do you over-claim from incomplete data?

**What the candidate said:** Said no decision can be made yet. Added that the Q2 to Q3 drop might be noise because offer counts differ, though it is not a recovery.

**A strong answer:** Say **not yet**. Only 66 of 118 declines have a reason, so 44% are unknown. Show the reason split **with the unknown bucket**, sample size per quarter and a confidence note. Recommend capturing reasons before acting.

**What to add:** Good caution. Give the unknown share as a number and say what would make you confident.

### Cross Question 4: "The customer already knows the ratio, lag and counter-offers. Why buy your tool?"

**What it really asks:** This is the core product question: what is new beyond Excel?

**What the candidate said:** Struggled. Said it would suggest changes, run hypothesis tests for two weeks, give more insight, and later add an agentic layer with market data.

**A strong answer:** Name things Excel does not give: **live offer-level tracking** with every status change kept, **early warning** on offers likely to drop (age, no contact, notice length), **data-quality score**, **pipeline cover** (active offers against open roles), **benchmark** by role and location, and **action tracking** with its later effect. Then pick **one** for week two.

**What to add:** The biggest miss of the round. The interviewer said twice: you have shown what I can do with Excel.

### Cross Question 5: "Half the records have no usable reason. What should the tool do?"

**What it really asks:** Is data quality a feature of your product, or an afterthought?

**What the candidate said:** First said you cannot do much about process and can suggest improvements, or ask for more ATS data.

**A strong answer:** Put a **data-quality gate** before analysis. Show completeness per field and tenant. Below an agreed threshold (the interviewer suggested at most about **10% missing**), do not give a root-cause claim. Still show safe facts, list what is missing and who must fill it, and re-run when it arrives.

**What to add:** The interviewer had to lead the candidate to the threshold. Bring it up yourself.

## Part 3: Two-week build and metrics

### Cross Question 6: "What do you ask the customer for in week one? Is it access to their ATS?"

**What it really asks:** Do you know how to earn trust before asking for production access?

**What the candidate said:** Had listed ATS read access first. When challenged, said the first version would use an export of the last three quarters.

**A strong answer:** Ask for an **export** of the last three quarters. Build a canonical format, show a working demo in two weeks, then ask for **read-only, narrow-scope** API access, explaining that manual exports cause errors.

**What to add:** Fixed after the pushback. Lead with the export next time.

### Cross Question 7: "Why a 30-minute weekly review by the head of talent acquisition?"

**What it really asks:** Can you defend every item in your plan with a user action?

**What the candidate said:** Said the leader would see what improves and what lags each week.

**A strong answer:** Tie the meeting to **actions**, not to a calendar. Weekly: offers at risk and owners. Monthly: ratio and reasons by cohort, because weekly ratios are noisy when offers take weeks to resolve.

**What to add:** The interviewer showed that a weekly ratio gives a false picture.

### Cross Question 8: "Why a 60-day outcome window? What does the leader see on day one?"

**What it really asks:** Do you understand cohort metrics without hiding live numbers?

**What the candidate said:** Proposed a 60-day window before judging an offer, then clarified it is for the cohort outcome, not the candidate.

**A strong answer:** Show **two views**. Live: released, accepted, joined, rejected, yet to join, updated on each event. Cohort: final ratio only for offers old enough to have resolved, clearly labelled. Never hide open offers for 60 days.

**What to add:** Mixed up the reporting window with visibility. A leader needs the live pipeline from day one.

### Cross Question 9: "What should the leader learn about open positions and offers in flight?"

**What it really asks:** Do you know the business reality that offers must exceed openings?

**What the candidate said:** Had not considered keeping more active offers than openings.

**A strong answer:** Track **offer pipeline cover** = active offers / open roles, with a target from past join rate. Alert when it falls, show **offer aging**, and name who should follow up.

**What to add:** Said openly this case was not thought about. Learn the domain ratio before the case round.

## Part 4: Architecture and data model

### Cross Question 10: "How would you build the system?"

**What it really asks:** Can you give a small, clear architecture with a data model?

**What the candidate said:** Bronze, silver and gold data layers with row-level security, FastAPI, Postgres, an offer table keyed by tenant and offer, and a separate status-history table. Excel for the pilot, agents later.

**A strong answer:** Flow: **upload or connector, bronze (raw), silver (cleaned, canonical), gold (metrics per tenant and cohort), API, dashboard**. Tables: `tenant`, `offer`, `offer_status_event` (append-only), `decline_reason`, `kpi_definition`. Row-level security on `tenant_id`.

**What to add:** The strongest answer of the call. Say which parts ship in two weeks.

### Cross Question 11: "Later features need data you did not collect. What do you do at the start?"

**What it really asks:** Is your design evolutionary: built small, but ready to grow?

**What the candidate said:** Suggested deriving history from current data with scripts, then agreed to set up the data model first.

**A strong answer:** **Collect now, use later.** Keep raw data in bronze so pipelines can be re-run. Create the event and reason tables on day one even if no screen uses them. Plan versions for weeks 2, 4, 6 and 10. Backfill only what is truly derivable and mark it.

**What to add:** History cannot be recreated by scripts if it was never recorded.

## Part 5: AI layer

### Cross Question 12: "A leader types a question in plain English. How does the system pick the right data?"

**What it really asks:** Do you know how to make chat-with-data reliable with many tables?

**What the candidate said:** Said an agent would turn the question into SQL with a tool call to Postgres and a registry of agents and tables. Had not built this before.

**A strong answer:** Do not let the model write free SQL over 500 tables. Keep a **KPI registry**: intent, keywords and embeddings, a tested SQL function, allowed filters and time period. Flow: **intent classifier, pick KPI, time parser (default latest), dimension filters, run SQL, explain result**. Unknown intent means say you cannot answer.

**What to add:** The interviewer taught this pattern. It is worth learning well.

### Cross Question 13: "Where does AI add value beyond the numbers?"

**What it really asks:** Can you separate facts (SQL) from explanation (model) and advice (retrieval)?

**What the candidate said:** Mentioned a RAG system over the hiring knowledge base and an agentic layer pulling market data.

**A strong answer:** **SQL gives the numbers. RAG gives the context** (market bands by industry, role level and location). **Skills** run how and why analysis on top of a KPI. The tool only **recommends**; a person decides.

**What to add:** Say what each layer may not do, for example the model never computes the ratio.

## Part 6: Many tenants and your questions

### Cross Question 14: "You show four decline reasons. A new tenant needs two more. How do you add them without code changes each time?"

**What it really asks:** Is multi-tenant variation configuration or code?

**What the candidate said:** Said it should not be a schema change. Keep reasons in a separate table, label them, and keep free text when no reason fits.

**A strong answer:** Reasons are **data**: a `decline_reason` table with `tenant_id`. Add them through an admin **config flow**: staging, test questions for chat queries and recommendations, then publish. Keep free text and classify it in a background job. No source code deploy.

**What to add:** Good direction. Add testing and a dev to production path for configuration.

### Cross Question 15: "Do you have any questions for us?"

**What it really asks:** Will you use this to understand the job?

**What the candidate said:** Asked what the first 90 days look like and where AI fits in daily work.

**A strong answer:** Ask about the **first 90 days**, how forward-deployed work moves into the production codebase, how success is measured, and how the team uses AI. Then add one thing you would do differently in the case.

**What to add:** Good questions. The interviewers said they would reply in about a week.

---

## Lessons to carry

- For every feature ask first: **what does this give that Excel cannot?**
- Data quality is part of the product.
- Build small, but shape the data model for later.
- Numbers from SQL, explanation from the model, decisions from a person.
