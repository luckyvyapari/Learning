# Intelligence Platform Intro Call: Micro-Frontends, Elasticsearch and Capacity Planning: Quick Guide

Interview date: 2026-08-07. Fast revision. Full explanation and the worked math: [2026-08-07-intelligence-platform-intro-call-micro-frontends-elasticsearch-and-capacity-planning-long.md](../long/2026-08-07-intelligence-platform-intro-call-micro-frontends-elasticsearch-and-capacity-planning-long.md).

Tags: system-design, react-nextjs-frontend, caching-queues-search

## Main question
"What problems have you solved? What is a micro-frontend? How does your platform work? How have you used Elasticsearch?" Then the interviewer explained their challenge: **capacity**.

**Answer in one line:** **state the problem in one sentence, name the architecture and its trade-offs, know search basics (inverted index, BM25, fuzzy, kNN, hybrid), and do capacity math as multiplication plus levers.**

## Capacity math in short
10,000 sources/s x 5,000 tokens x 0.9 new = 45M tokens/s, about 3.9 trillion per day, against a 50 billion per day cap: about 78 times more. Levers: tiering, de-duplication, cheap filters, smaller models, batching, caching, per-stage scaling.

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | Notable problem? | One-sentence problem, then decision, then result with a number |
| 2 | What is a micro-frontend? | Independent front-end apps from separate teams, composed into one site. Front-end microservices |
| 3 | How to build one? | Module federation, single-spa, web components, iframes, edge composition |
| 4 | Drawbacks? | Duplicate libraries, shared state and styling, harder testing |
| 5 | When avoid? | Small team or small product |
| 6 | Elasticsearch fits when? | Fast text search and aggregations over many documents. Not for transactions |
| 7 | Exact vs fuzzy? | Term and match queries, `fuzziness`, analyzers |
| 8 | By meaning? | Dense vectors, kNN, hybrid with BM25 |
| 9 | Alternatives? | Vector database, Postgres full-text and pgvector, ClickHouse for analytics |
| 10 | Same name, different thing? | Contextual relevance model or reranker, plus entity disambiguation |

## What went wrong
- Problem statement came late.
- Vague micro-frontend answer.
- Inherited Elasticsearch, little depth.
- Switch reason looked backward.

## Words in 10 seconds
- **Micro-frontend:** many front-end apps, one site.
- **Inverted index:** word to documents.
- **BM25:** keyword relevance score.
- **Hybrid search:** keywords plus vectors.
- **Capacity planning:** load to machines.

## Say-it-aloud rules
1. Problem first, solution second.
2. Every architecture has a cost list.
3. Search quality is relevance, not only speed.
4. Reduce work before adding machines.
5. Show the arithmetic.
6. Future-facing reasons for moving.

## Mistakes to avoid
- Tools instead of problems.
- Elasticsearch as the ledger.
- Ignoring duplicates in estimates.
- Scaling blindly.
- No freshness monitoring.
