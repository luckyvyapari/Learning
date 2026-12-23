# Forward Deployed Engineer Case Study: Hiring Analytics Tool, Data Quality, Multi-Tenant Design and Chat With Data: Quick Guide

Interview date: 2026-12-21. Fast revision. Full explanation: [long guide](../long/2026-12-21-forward-deployed-engineer-case-study-hiring-analytics-tool-and-kpi-chat-long.md).

Tags: system-design, product-management, ai-llm-agents, databases-sql

## Main question

"Offer-to-join ratio is falling. What do you build in two weeks, and why would a customer buy it?"

**One-line answer:** **call it a decision-support tool: start from an export, gate on data quality, show a live offer pipeline with early warnings, then add chat over a KPI registry.**

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | What do you understand from this case, and what is expected? | Restate problem, evidence, who decides, and the two-week slice |
| 2 | Customers use different systems, some only Excel. How do you handle inputs you cannot control? | Canonical schema, Excel first, connectors later, never force the customer |
| 3 | Counter-offer is a large share of declines. Would you tell the customer it is the main problem? | Not yet: 44% of declines have no reason, show unknown |
| 4 | The customer already knows the ratio, lag and counter-offers. Why buy your tool? | Early warning, pipeline cover, data quality, benchmarks, action tracking |
| 5 | Half the records have no usable reason. What should the tool do? | A quality gate with a threshold; safe facts only, list what is missing |
| 6 | What do you ask the customer for in week one? Is it access to their ATS? | Export first, demo, then narrow read-only access |
| 7 | Why a 30-minute weekly review by the head of talent acquisition? | Weekly for at-risk actions, monthly for ratios |
| 8 | Why a 60-day outcome window? What does the leader see on day one? | Live pipeline now, final cohort ratio later |
| 9 | What should the leader learn about open positions and offers in flight? | Pipeline cover (active offers / open roles) plus aging |
| 10 | How would you build the system? | Raw to canonical to metrics, append-only status events, tenant security |
| 11 | Later features need data you did not collect. What do you do at the start? | Store raw and events from day one; re-run later |
| 12 | A leader types a question in plain English. How does the system pick the right data? | KPI registry with tested SQL, intent and time parsing; no free SQL |
| 13 | Where does AI add value beyond the numbers? | SQL for numbers, RAG for market context, skills for why |
| 14 | You show four decline reasons. A new tenant needs two more. How do you add them without code changes each time? | Reasons as per-tenant data, tested in staging, then published |
| 15 | Do you have any questions for us? | First 90 days, path to production, success measure, AI use |

## What went wrong

- The value beyond Excel was never stated clearly.
- The interviewer had to raise the data-quality threshold.
- Mixed up the 60-day window with live visibility.
- No reliable design for chat with data.
