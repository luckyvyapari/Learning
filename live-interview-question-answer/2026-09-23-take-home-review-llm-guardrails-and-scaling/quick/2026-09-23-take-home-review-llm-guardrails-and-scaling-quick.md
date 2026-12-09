# Take-Home Review: LLM at the Edges, Free-Text Rules and 10,000 Users: Quick Guide

Interview date: 2026-09-23. Fast revision. Full explanation: [2026-09-23-take-home-review-llm-guardrails-and-scaling-long.md](../long/2026-09-23-take-home-review-llm-guardrails-and-scaling-long.md). Same app as the later walkthrough: [quick guide](../../2026-09-25-take-home-walkthrough-portfolio-allocation/quick/2026-09-25-take-home-walkthrough-portfolio-allocation-quick.md).

Tags: ai-llm-agents, system-design, databases-sql

## Main question
Demo your recommendation app, explain choices, then design: free-text rules with an LLM, 10,000 concurrent users, language choice, load testing. Then explain how weights and funds were chosen.

**Answer in one line:** versioned deterministic core, **LLM only at the edges** with schema, tags and "restrict only" rules, **cache vendor data** with stampede protection, **measure with k6** before scaling.

## Flow to know
Two scores (capacity, tolerance) become bands, **final band is the lower**, caps apply, policy table gives group weights, groups split into sleeves, filter, rank, size, save with three versions.

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | Why questions from the backend? | Versioned data. Store questionnaire, scoring and allocation versions per result, so any result can be reproduced |
| 2 | Where is the LLM used? | Edges: read free text, write narrative, guardrails. Not in weights or fund picking |
| 3 | High capacity, low tolerance? | Lower of the two wins. Moderate band, not aggressive |
| 4 | Free text: "no tobacco, max 10 percent semis"? | Small LLM **parses to JSON schema**. Instruments **tagged once** with fixed tags. **Code** filters and caps. LLM can only restrict. Show and confirm. Keyword fallback |
| 5 | No instrument file? | Need a maintained **universe** from a vendor. LLM may suggest, must be verified (can invent tickers). Prices come after |
| 6 | What breaks first at 10,000 users? | **Third-party price API**, then DB connections, CPU, LLM calls |
| 7 | Fixes? | Background refresh plus cache, last good snapshot, pool plus pooler, queue writes, read replicas, cache by input hash, rate limit |
| 8 | Cache expires at midnight? | **Cache stampede**. Jitter on TTL, refresh before expiry, **single-flight lock**, stale-while-revalidate |
| 9 | Python, Node or Rust? | Work is I/O. Async framework is fine. No right language, only cost. Measure first |
| 10 | Find the limit? | Container with fixed CPU and RAM, **k6** scripts of real flows, ramp users, watch **P95**, errors, DB connections. Scale by containers |

## What went wrong in the interview
- No LLM in the app, free text ignored.
- Could not explain weights and ranking without reading code (sent away for five minutes).
- Never load tested.
- Domain words new. Homework: one page in own words.

## Words in 10 seconds
- **Intent parsing:** LLM turns text into structured fields.
- **Tag:** fixed label on an instrument.
- **Stampede:** many requests hit the database after a cache expires.
- **Single-flight:** one request refetches, others wait.
- **P95:** time that 95 percent of requests beat.
- **Suitability:** is this product right for this client.

## Say-it-aloud rules
1. Say what uses AI and what does not.
2. LLM may restrict, never loosen.
3. Never call a vendor API per user request.
4. Number first: 10,000 users is about 1,000 requests a second.
5. Measure, then scale.
6. Prepare the one-page flow.

## Mistakes to avoid
- LLM in the decision core.
- Trusting LLM tickers.
- One TTL for everyone.
- Technology before measurement.
- Averaging capacity and tolerance.
- No load test numbers.
