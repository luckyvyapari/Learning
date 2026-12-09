# Full Stack / AI Engineering Interview: Quick Guide

Full explanation: [2026-10-17-ai-engineer-long.md](../long/2026-10-17-ai-engineer-long.md)

Tags: ai-llm-agents, caching-queues-search, databases-sql

## Main question
Explain your multi-agent document pipeline and the AI basics around it: chunking, retrieval, embeddings, search, cache, evals, agents, enterprise security.

## Pipeline in one line
Lambda extracts {stock, dates}, Redis cache check, Elasticsearch fetch, filter agent, parallel summarizers (10 docs each), validator, scoring agent, save to S3 + cache.

```
question -> extract -> cache? -> Elasticsearch -> filter -> summarize (parallel)
         -> validate -> score (threshold) -> S3 + Redis -> answer
```
Rule: use an LLM only where you need language understanding. Fetching is plain code.

## RAG basics
- **Chunking:** 300 to 800 tokens, 10 to 20% overlap, split at sentence boundaries.
- **Embedding:** text to a vector. Similar meaning = close vectors.
- **Search:** cosine similarity, HNSW index.
- **Store:** pgvector, Pinecone, Chroma, Weaviate, Elasticsearch dense_vector.
- **Embedding model** = numbers (cheap). **GPT model** = text (expensive).
- **Why embed:** search by meaning, not exact words.

## Elasticsearch
- Text ranking: **BM25**.
- `filter` for exact conditions (cached, no score).
- **Aggregations** for averages and counts inside the DB.
- Hybrid = BM25 + vector.

## Ingestion
Data team ingests (APIs, Kafka or Airflow), normalizes, indexes into Elasticsearch. The app reads. No scraping.

## Speed-up 1.5s to 0.5s
1. One aggregation query instead of many.
2. Batch 70 stocks in one call.
3. Do the maths in Elasticsearch.
4. Redis cache.
5. Parallel independent calls.
Always say how you measured (p50, p95).

## Cache cold start
Pre-warm with cron before TTL, stale-while-revalidate, single-flight lock, TTL jitter.

## RAG over SQL ("revenue for 2 years")
1. Give relevant schema + examples.
2. LLM writes SQL.
3. Validate: SELECT only, tables and columns exist, EXPLAIN, LIMIT, timeout.
4. Run with a **read-only** DB user.
5. Answer from the rows. LLM only formats.
6. One retry on error, else say "could not answer".
Numbers come from the DB, not model memory.

## Evals
- Golden set (100+).
- SQL: execution accuracy. Summary: faithfulness + coverage. Retrieval: recall@k.
- LLM-as-judge + human sample.
- Run in CI, block release on a drop.
- Be honest about what exists.

## Agent harness
Everything around the LLM: loop, tool calling, memory, state, retries, guardrails, logging.

## Agentic platform
Agent = instructions + tools + model + memory. Planner picks the agent. Shared state with checkpoints. Guardrails, human approval, limits, tracing.

## Enterprise security
- Classify data first.
- SaaS with tenant isolation, VPC, or on-premise.
- Private model endpoints (no training on data) or self-hosted.
- Row-level security, per-tenant indexes.
- Mask personal data.
- RBAC, SSO, audit logs.
- GDPR, SOC 2, HIPAA, data residency.
- Encrypt in transit and at rest.

## Mistakes to avoid
- "Not sure about the algorithm" (say BM25, cosine, HNSW).
- Claiming tools or evals you did not build.
- Model producing numbers instead of SQL.
