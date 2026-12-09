# Full-Stack AI Engineer: Quick Guide

Interview date: 2026-12-03. Fast revision. Full explanation, code and tables: [2026-12-03-full-stack-ai-engineer-long.md](../long/2026-12-03-full-stack-ai-engineer-long.md).

Tags: ai-llm-agents, python, security-auth, node-backend-api

## Main question
5 to 6 AI agents (finance, hiring, HR...), role-based UI. **Multi-zone micro-frontends from day one, or one app first and split later?**

**Answer in one line:** start with **one modular app**, but draw **domain borders now** so splitting later is moving folders, not a rewrite.

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | Keep discipline while moving fast? | Lint rule: domain A cannot import domain B. Shared package for UI and auth. Each domain has its own API client. CI fails on a break. |
| 2 | Redux does not cross multi-zone apps. Now what? | Shared truth lives on the **server**: cookie for session or JWT, BFF for data, **URL** for small shared state. Redux only for local UI state. No tokens in `localStorage`. |
| 3 | CEO dashboard with widgets from 5 zones? | **Widget registry**: each zone registers `widgetId, component, endpoints, permission`. Saved dashboard stores ids only. Shared component library renders. Lifecycle `initialize, fetch, render`. JWT rights checked. iframe = auth and UX pain. RSC = base app knows too much. |
| 4 | WebSocket or SSE for LLM streaming? | **SSE**: one-way, plain HTTP, normal auth headers, built-in reconnect with `Last-Event-ID`. WebSocket only for true two-way. |
| 5 | Stream breaks at chunk 25 of 100? | Stream id + chunk sequence. Client sends last id. Server must have stored chunks 26 onward. |
| 6 | Reconnect hits a different BFF container, or old one crashed? | **LLM worker writes chunks to Redis Stream or Kafka. Any BFF reads from the offset.** LLM never tied to the connection. Sticky sessions fail on a crash. Expire the stream after ~10 min. |
| 7 | Stop hallucination in a quality agent? | Ground in database facts, **citations**, confidence score with a threshold (below 60 percent is dropped), check numbers with code, log everything. |
| 8 | How do you know retrieval was right? | Measure retrieval separately: **golden set**, recall@k, precision. Source trust ranking. Do not answer if relevance is low. |
| 9 | No citation, what now? | Route, do not error: **rewrite query (broaden or narrow), retry 2 times, then flag or drop.** Huge volume: drop but count it and sample for review. HIL does not scale. |
| 10 | Tables split across chunks? | **Structure-aware chunking**: parse first, keep a table as one unit, repeat header in every piece, parent and child chunks, metadata, check totals. |

## Behavioural
- **About me:** 6 years, ownership, team of 3, stack, one result, honest gap (no RAG in production) plus offer of a proof of concept.
- **Why change:** growth, not complaint. Want a senior reviewer for architecture, security and product.
- **Next round:** in-person case study or work sample (how you think and present).

## Words in 10 seconds
- **MFE:** many small apps instead of one big one.
- **BFF:** small backend that shapes data for the screen.
- **SSE:** server pushes a text stream over HTTP.
- **Producer and consumer log:** worker writes, reader reads from an offset.
- **Golden set:** questions with known right answers, used to test.

## Say-it-aloud rules
1. Options, then choice, then trade-off.
2. Not done in production? Say so, then show how you would.
3. Ask for a shorter version of a long question. It buys thinking time.
4. Never stop at "I don't know". Give a structured guess.

## Mistakes to avoid
- Tokens in `localStorage`.
- Sticky sessions as a crash fix.
- LLM inside the web container.
- Checking the answer but not the documents.
- Chunking financial tables by character count.
