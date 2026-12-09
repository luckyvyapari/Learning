# Architecture Round: LLM Pipelines, Python Concurrency and a 1,000-Documents-Per-Second Design: Long Guide

Interview date: 2026-06-19. A 45-minute **technical round** (one interviewer) for a **software architect / senior full-stack AI** role. Topics: a sentiment-analysis platform architecture, the hardest production issue, LangChain vs LangGraph, hallucination and evaluation, **Python concurrency and the GIL**, FastAPI vs Flask, a **document pipeline design (1,000 uploads per second)**, database read and write load, Kafka vs RabbitMQ, duplicates, and debugging a stuck multi-file upload UI.

Tags: python, ai-llm-agents, system-design, caching-queues-search

Quick version for revision: [2026-06-19-architecture-round-llm-pipelines-python-concurrency-document-pipeline-quick.md](../quick/2026-06-19-architecture-round-llm-pipelines-python-concurrency-document-pipeline-quick.md)

How to read this guide: each section has **What it really asks** (easy words), **A strong answer**, and **What the candidate said / what to add**.

---

## Words you need

| Word | Easy meaning |
|---|---|
| **GIL** | Global interpreter lock: in standard CPython only one thread runs Python code at a time |
| **ASGI / WSGI** | Async / sync interface between a Python web framework and its server |
| **Event queue** | A buffer between a producer and workers, so bursts do not crush the workers |
| **DLQ** | Dead-letter queue: where messages that keep failing are parked |
| **Idempotency** | Doing the same request twice has the same effect as doing it once |
| **Read replica** | Database copy that serves reads |
| **Eventual consistency** | A replica may briefly show old data |
| **Conditional edge** | In LangGraph, a link whose next step is chosen by a function reading the state |
| **Presigned URL** | A temporary link that lets a client upload straight to object storage |

---

## Part 1: Project and AI questions

### Cross Question 1: "Walk me through your platform's architecture."

**A strong answer (draw it left to right):**
1. **Sources:** social media and news feeds.
2. **Ingestion:** workers pull data, **ML models extract entities and sentiment**, documents go into a **search database** (the primary store).
3. **Two teams:** the **data team** owns the pipeline. The **platform team** owns what users see: dashboards (including a white-label one), **public APIs** and a research page (documents fetched, sources, sentiment, correlation of buzz with price).
4. **Scale detail:** one view can return 10,000 to 20,000 documents for a time range, so **pagination, aggregation and caching** matter.

The candidate gave this clearly. **Add one number about latency or volume per stage.**

### Cross Question 2: "Hardest production issue?"

**What it really asks:** "Do you reason about correctness and edge cases, not only crashes?"

**A strong answer (a story with edge cases):** the candidate described a **buy or sell signal feature**: a separate architecture with serverless functions, the search database, third-party price calls and a cache. Why it was hard: **a wrong alert damages trust**. Edge cases he named: **low-volume stocks** (1 document yesterday, 3 today is "300 percent up" but means nothing), so use **minimum volume, smoothing or a statistical threshold**; **market closed, half days, time ranges**; **price API timing**.

**What to add:** how you **found** a wrong signal (backtests, replay of history, alert audit log), and the **fix and guard** (volume floor, feature flag, monitoring on alert rate). Interviewers want **cause, fix, prevention**.

### Cross Question 3: "What kind of data is stock data? Time series?"

**A strong answer:** there are **two kinds here**: **document data** (text events, one at a time) and **time series** (prices, counts per interval). A signal needs both. The candidate said "not time series, it is documents". **Better:** "the input is documents; the signal is computed over time-bucketed counts and joined with price time series."

### Cross Question 4: "LangChain or LangGraph, and why?"

**A strong answer:**
- **LangChain chains** are mostly **linear pipelines** (prompt, model, parser). Simple and fine for fixed flows.
- **LangGraph** models the flow as a **graph with shared state**: **nodes** (steps), **edges** (links), **conditional edges** (a function reads the state and returns the next node name), **loops** (retry, ask a tool again) and **checkpoints** (save and resume, human approval).
- **Choose LangGraph** when you need **branching, loops, retries, multi-agent flow or human-in-the-loop**.

```python
def route(state):                # conditional edge
    return "summarize" if state["buzz"] > 0.3 else "skip"

graph.add_conditional_edges("analyze", route,
                            {"summarize": "summarize", "skip": END})
```

The candidate explained the branching idea but described LangChain as "a train" and could not define a **conditional edge** until prompted. Know the one-line definition: **an edge whose destination is decided at run time from the state.**

### Cross Question 5: "How do you handle hallucination?"

**A strong answer (layers):**
1. **Ground the model:** RAG with the right documents, and "answer only from these sources".
2. **Constrain the output:** a schema (**Pydantic or JSON Schema**) and validate. Reject or retry on failure.
3. **Tools** for facts (a database or price API) instead of the model's memory.
4. **Citations and checks:** make the answer cite the passage, then verify the quote exists.
5. **Lower temperature**, "say I do not know" instructions.
6. **Evaluate and monitor** (below), and **human review** for high-risk output.

### Cross Question 6: "How do you evaluate your LLM system?"

**A strong answer:**
- Build a **test set** of real inputs with expected results (a **golden set**), including **hard and edge cases**.
- **Automatic metrics** (exact match for structured fields, retrieval hit rate, groundedness) plus an **LLM judge** with a clear rubric (calibrated against human labels).
- **Human review** of samples. Run **offline evals in CI** before a prompt or model change, and **online monitoring** (user feedback, drift, cost, latency).
- **Compare** versions on the same set. Track **regressions**.

The candidate said human in the loop, a benchmark setup and eval frameworks, correctly but briefly. **Add the golden set, the judge and the CI gate.**

---

## Part 2: Python concurrency

### Cross Question: "Multithreading, multiprocessing, asyncio: what is the difference? Is Python single-threaded? What is the GIL?"

**What it really asks:** "Do you understand why Python threads do not speed up CPU work, and what to use instead?"

**A strong answer (this is the one the candidate struggled with):**
- **Python does have real operating-system threads.** The **GIL** lets **only one thread run Python bytecode at a time** in standard CPython. So the right statement is: *"Python can run many threads, but only one executes Python code at any instant."* Python is **not "single-threaded"**, and threads are **not parallel for CPU work**.
- **The GIL is released during I/O** (network, disk, sleep) and in many C libraries (NumPy). So **threads help I/O-bound work**.

| Tool | How it works | Use for |
|---|---|---|
| **threading** | Many threads, one process, shared memory, GIL | I/O-bound work with blocking libraries |
| **multiprocessing** | Many processes, own memory and own GIL | **CPU-bound** work (parsing, OCR, math) |
| **asyncio** | One thread, an event loop, tasks that `await` | **Many** concurrent I/O tasks (thousands of sockets) |

- **Caveat:** a CPU-heavy call inside asyncio **blocks the loop**; push it to a process pool.
- Newer Python versions offer an optional **free-threaded build** without the GIL, but most production code still assumes the GIL.

The interviewer pressed three times ("then Python is single-threaded, right?"). The candidate said "it can run multiple threads" and "I could be wrong". The correct and short answer above settles it. He also said he used **Python 3.7**, which prompted a joke. **Say the version you know and what changed since.**

### Cross Question: "Why FastAPI over Flask?"

**A strong answer:** FastAPI runs on **ASGI** and supports **`async def`** natively, so many slow I/O calls overlap. Flask is **WSGI** (synchronous by default). FastAPI also gives **type hints with Pydantic validation, automatic docs, dependency injection** out of the box. Pick **Flask** for small sync apps and **FastAPI** for APIs with high concurrency or heavy validation. The candidate's answer was correct once he settled.

---

## Part 3: System design: 1,000 documents per second

> Thousand requests per second, each with documents. Process in the background (OCR and so on), save to **Postgres**. Back end in FastAPI, front end in React. Give the workflow and components.

### A strong design

```
Client/automation -> API (FastAPI)
   -> raw file to object storage (S3), via presigned URL
   -> metadata row in Postgres (status = pending, file URL, idempotency key)
   -> event to Kafka (document id, file URL)
Kafka -> worker pool (OCR, parse) -> results to Postgres -> status = done
          \-> failures retried, then to a DLQ
Client reads status: cache, then read replica
```

Steps and reasons:
1. **Do not process inside the request.** Accept, store, enqueue, return **`202` with a document ID**.
2. **Files go to object storage**, not the database. **Presigned URLs** let clients upload straight to storage, so the API is not the bottleneck.
3. **Metadata and status in Postgres**, written **before** publishing (or use an **outbox** table so the database write and the message are never out of step).
4. **Queue:** Kafka for **high throughput, replay, many consumers**. Partition by document ID or tenant.
5. **Workers:** stateless, **scaled by queue lag**. Use **multiprocessing** inside a worker for CPU-heavy OCR.
6. **Back pressure:** limit in-flight work, rate limit senders, size the partitions.
7. **Status API and UI polling** (or server push) by document ID.

The candidate got the core right: object storage plus metadata, queue, producer and consumers, workers, Postgres, presigned links only if sharing.

### Cross Question: "Heavy writes and reads on one table: locking and latency?"

**A strong answer:**
- Postgres uses **MVCC**: **readers do not block writers and writers do not block readers** for normal row updates. The interviewer's picture of "the whole table locks per transaction" is **not how Postgres works**; row locks only block other writers of the **same row**. Say this politely, then still address load.
- Real limits: **write throughput on one primary, index maintenance cost, hot rows, connection counts, vacuum**.
- Fixes: **batch inserts**, fewer indexes, **partition** the table (by time or tenant), **connection pooling** (PgBouncer), **move status out of hot rows** or into an append-only events table, **read replicas** for reads.
- **Replica trade-off:** **replication lag gives stale reads** (eventual consistency). Send **read-your-own-write** and critical reads to the primary, serve dashboards from replicas or **cache**.

The candidate answered with replicas, primary for critical reads, eventual consistency and caching. Good. **Add MVCC and partitioning.**

### Cross Question: "Kafka or RabbitMQ?"

| | Kafka | RabbitMQ |
|---|---|---|
| Model | Distributed **log**, consumers track offsets | **Broker** pushes messages to queues |
| Strength | Very high throughput, **replay**, many independent consumers, ordering per partition | **Routing** (exchanges), per-message acknowledgement, priorities, simple task queues |
| Use for | Event streams, pipelines, analytics | Background tasks, request routing, moderate volume |

The candidate's answer was right in spirit (Kafka for throughput and streaming, RabbitMQ for task and routing). **Drop "low operational intensity"** (a guess), and say **replay and ordering**.

### Cross Question: "If you use Kafka, do you still store status in the database?"

**A strong answer:** **Kafka is a transport and a log, not a status database.** You can know "a message exists" but not "is this document pending or failed" for a user query. Keep **status in the database** (queryable by document ID) and use Kafka for work delivery. Use a **DLQ** (a topic) for messages that fail after retries, and update the status to `failed` with the reason. The interviewer leaned toward "do you need the status table?"; the strong answer is **yes, for queries, with consumers updating it idempotently.**

### Cross Question: "How do you avoid processing the same document twice?"

**A strong answer:** **Idempotency.** Kafka gives **at-least-once**, so duplicates happen. Use an **idempotency key** (document ID or **content hash**) with a **unique constraint**. A worker does `INSERT ... ON CONFLICT DO NOTHING`, or checks status `done` and skips, and writes results with an **upsert**. The candidate said exactly this (a payment-style idempotency key plus a file hash).

---

## Part 4: Front-end debugging

### Cross Question: "Multi-file upload: progress bars stuck, page frozen, reload fixes it. Debug it."

**A strong answer (a method):**
1. **Reproduce** with several large files. Watch **DevTools**: **Network** (are requests pending, failed, throttled? browsers limit about six connections per host), **Performance** (long tasks block the main thread), **Console** (errors, unhandled promise rejections).
2. **Likely causes:** **state updated on every progress event** causing thousands of re-renders (the whole list re-renders); **reading entire files into memory** (`FileReader`, base64) freezing the main thread; **too many parallel uploads**; **no timeout, retry or abort**, so one stalled request blocks a queue; **a state update after unmount**; **a missing `await` or a swallowed error leaving a "pending" state forever**.
3. **Fixes:** **throttle progress updates**, `memo` list items with stable keys, **upload with `fetch` or XHR streaming** (not base64), **limit concurrency to 3**, add **retries with backoff and timeouts**, **chunked or resumable uploads**, show **per-file error and retry**.

The candidate gave a good start (DevTools, check API calls, re-renders) and then explained `memo`, `useMemo`, `useCallback` and `useRef` (correct: memo caches a component, `useMemo` a value, `useCallback` a function). **Add the network and memory causes**, which are more likely than re-renders for uploads.

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| "Python is multi-threaded" vs "GIL, so single" | Say: real threads, one runs Python at a time, great for I/O, processes for CPU |
| Conditional edge undefined | One line: "destination chosen from state at run time" |
| Table-locking misconception not corrected | Explain MVCC, then discuss real limits |
| Signal story lacked cause, fix, prevention | Add detection, guard and monitoring |
| Hallucination and evaluation answers short | Use the layered lists and a golden set |
| Upload debug guessed re-renders first | Check network, memory and concurrency first |

## Common mistakes

- Doing OCR inside the request.
- Files stored in the database.
- Publishing a message before the database row exists (or the reverse) with no outbox.
- Assuming exactly-once delivery.
- Using threads for CPU work.
- Blocking the asyncio loop with CPU code.
- Treating the queue as the status store.
- No DLQ and no retry limit.

## Practice questions (cover the answers, say them aloud)

1. Draw your platform from source to user with numbers.
2. Tell a production issue: cause, fix, prevention.
3. LangChain vs LangGraph: when each, and what is a conditional edge?
4. Five layers of hallucination control.
5. How do you evaluate an LLM pipeline before shipping a prompt change?
6. Threads vs processes vs asyncio, and what the GIL does.
7. Design a pipeline for 1,000 documents per second.
8. Kafka vs RabbitMQ: pick for this case.
9. How do you stop duplicate processing?
10. Debug a multi-file upload that freezes the page.
