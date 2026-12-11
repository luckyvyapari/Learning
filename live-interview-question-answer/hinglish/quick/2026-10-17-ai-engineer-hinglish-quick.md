# Full Stack / AI Engineering Interview (Hinglish): Quick Guide

Poori explanation: [hinglish long](../long/2026-10-17-ai-engineer-hinglish-long.md) | English: [quick](../../2026-10-17-ai-engineer/quick/2026-10-17-ai-engineer-quick.md)

Tags: ai-llm-agents, caching-queues-search, databases-sql

## Main question
Apni multi-agent document pipeline samjhao aur uske aas-paas ke AI basics: chunking, retrieval, embeddings, search, cache, evals, agents, enterprise security.

## Pipeline ek line mein
Lambda {stock, dates} nikalta hai, Redis cache check, Elasticsearch fetch, filter agent, parallel summarizers (har ek 10 docs), validator, scoring agent, S3 + cache mein save.

```
question -> extract -> cache? -> Elasticsearch -> filter -> summarize (parallel)
         -> validate -> score (threshold) -> S3 + Redis -> answer
```
Rule: LLM sirf wahan jahan language understanding chahiye. Fetch plain code hai.

## RAG basics
- **Chunking:** 300 se 800 tokens, 10 se 20% overlap, sentence boundaries par split.
- **Embedding:** text se vector. Milta julta matlab = paas ke vectors.
- **Search:** cosine similarity, HNSW index.
- **Store:** pgvector, Pinecone, Chroma, Weaviate, Elasticsearch dense_vector.
- **Embedding model** = numbers (sasta). **GPT model** = text (mehnga).
- **Embed kyun:** matlab se search, exact words se nahi.

## Elasticsearch
- Text ranking: **BM25**.
- Exact conditions ke liye `filter` (cached, score nahi).
- DB ke andar averages aur counts ke liye **Aggregations**.
- Hybrid = BM25 + vector.

## Ingestion
Data team ingest karti hai (APIs, Kafka ya Airflow), normalize, Elasticsearch mein index. App padhti hai. Scraping nahi.

## Speed-up 1.5s se 0.5s
1. Bahut queries ki jagah ek aggregation query.
2. Ek call mein 70 stocks batch.
3. Maths Elasticsearch mein.
4. Redis cache.
5. Independent calls parallel.
Hamesha bolo kaise naapa (p50, p95).

## Cache cold start
TTL se pehle cron se pre-warm, stale-while-revalidate, single-flight lock, TTL jitter.

## SQL par RAG ("2 saal ka revenue")
1. Relevant schema + examples do.
2. LLM SQL likhta hai.
3. Validate: sirf SELECT, tables aur columns maujood, EXPLAIN, LIMIT, timeout.
4. **Read-only** DB user se chalao.
5. Rows se jawab do. LLM sirf format karta hai.
6. Error par ek retry, warna "could not answer".
Numbers DB se, model ki memory se nahi.

## Evals
- Golden set (100+).
- SQL: execution accuracy. Summary: faithfulness + coverage. Retrieval: recall@k.
- LLM-as-judge + human sample.
- CI mein chalao, score girne par release roko.
- Jo hai usi ke baare mein honest raho.

## Agent harness
LLM ke aas-paas sab kuch: loop, tool calling, memory, state, retries, guardrails, logging.

## Agentic platform
Agent = instructions + tools + model + memory. Planner agent chunta hai. Checkpoints ke saath shared state. Guardrails, human approval, limits, tracing.

## Enterprise security
- Pehle data classify karo.
- Tenant isolation wala SaaS, VPC, ya on-premise.
- Private model endpoints (data par training nahi) ya self-hosted.
- Row-level security, per-tenant indexes.
- Personal data mask karo.
- RBAC, SSO, audit logs.
- GDPR, SOC 2, HIPAA, data residency.
- Transit aur rest mein encrypt.

## Mistakes jo avoid karni hain
- "Algorithm ka pakka nahi pata" (BM25, cosine, HNSW bolo).
- Aise tools ya evals ka claim jo banaye nahi.
- SQL ki jagah model se numbers banwana.
