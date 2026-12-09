# Architecture Round: LLM Pipelines, Python Concurrency and a 1,000-Documents-Per-Second Design: Quick Guide

Interview date: 2026-06-19. Fast revision. Full explanation: [2026-06-19-architecture-round-llm-pipelines-python-concurrency-document-pipeline-long.md](../long/2026-06-19-architecture-round-llm-pipelines-python-concurrency-document-pipeline-long.md).

Tags: python, ai-llm-agents, system-design, caching-queues-search

## Main question
Design a pipeline for **1,000 document uploads per second** (React, FastAPI, background processing, Postgres). Plus LangGraph, hallucination, evaluation, the GIL, Kafka vs RabbitMQ, duplicates.

**Answer in one line:** **accept, store in object storage, write status, enqueue, return `202`**; scale workers by queue lag; keep status in Postgres; make every step **idempotent**; use a **DLQ** for failures.

## Design in short
- Presigned upload to S3. Metadata and status in Postgres (outbox if needed).
- Kafka, partitioned. Stateless workers (processes for CPU like OCR).
- Retries, then DLQ. Status API with cache and replicas.

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | Hardest production issue? | Wrong alerts hurt trust. Low-volume spikes, market hours. Cause, fix, prevention |
| 2 | LangChain vs LangGraph? | Linear chain vs graph with state, branches, loops, checkpoints |
| 3 | Conditional edge? | Edge whose next node is chosen from the state at run time |
| 4 | Hallucination? | Ground (RAG), schema validate, tools, citations, low temperature, evals, human review |
| 5 | Evaluate LLM system? | Golden set, metrics plus LLM judge, human sample, CI gate, online monitoring |
| 6 | Threads, processes, asyncio? | Threads: I/O, one runs Python at a time. Processes: CPU. asyncio: many I/O tasks in one thread |
| 7 | GIL? | One thread runs Python bytecode at a time. Released on I/O. Python is not single-threaded |
| 8 | FastAPI vs Flask? | ASGI and async native, Pydantic, auto docs. Flask is WSGI sync |
| 9 | Reads and writes on one table? | MVCC: readers do not block writers. Real limits: write rate, indexes, hot rows. Batch, partition, replicas, cache |
| 10 | Replica downside? | Lag gives stale reads. Critical and own-write reads go to primary |
| 11 | Kafka vs RabbitMQ? | Kafka: log, throughput, replay, ordering. RabbitMQ: routing, task queues, acks |
| 12 | Status in DB with Kafka? | Yes. Kafka is transport, DB answers "where is my document" |
| 13 | Duplicates? | At-least-once delivery. Idempotency key or hash, unique constraint, upsert |
| 14 | Upload UI stuck? | DevTools: network, memory, long tasks. Throttle progress, limit concurrency, retries, chunked upload |

## What went wrong
- GIL answer wobbly ("Python is multi-threaded" then "could be wrong").
- Could not define a conditional edge.
- Did not correct the table-lock idea.
- Used Python 3.7 only.

## Words in 10 seconds
- **Idempotent:** twice equals once.
- **DLQ:** parking for failing messages.
- **MVCC:** readers and writers do not block each other.
- **Presigned URL:** direct upload link.
- **Back pressure:** slow down senders when full.

## Say-it-aloud rules
1. Never process inside the request.
2. Threads for I/O, processes for CPU.
3. Idempotency on every consumer.
4. Status lives in the database.
5. Evals before every prompt change.
6. Check network and memory before re-renders.

## Mistakes to avoid
- Files in the database.
- Exactly-once assumed.
- CPU work in the event loop.
- No retry limit or DLQ.
- Queue used as status store.
