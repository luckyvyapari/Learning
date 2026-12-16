# Python Live Interview Questions & Answers (Topic-Wise)

Extracted from real technical interviews in [`live-interview-question-answer/`](../live-interview-question-answer/README.md) (see also [`by-topic/python.md`](../live-interview-question-answer/by-topic/python.md)). Organized **topic-wise** with strong answers and real-world use cases.

## Topics

1. [Python Internals & Execution Model](#1-python-internals--execution-model)
2. [Concurrency, Parallelism & the GIL](#2-concurrency-parallelism--the-gil)
3. [FastAPI, Flask & Pydantic](#3-fastapi-flask--pydantic)
4. [Language Choice & Architecture Trade-offs](#4-language-choice--architecture-trade-offs)
5. [Profiling, Lag Debugging & Reliability](#5-profiling-lag-debugging--reliability)
6. [AI/LLM Services & High-Throughput Pipelines](#6-aillm-services--high-throughput-pipelines)
7. [Live Coding & Algorithmic Tasks](#7-live-coding--algorithmic-tasks)

---

## 1. Python Internals & Execution Model

### Q1. "Is Python compiled or interpreted? What happens when you run it?"
- **Source:** [2026-11-30 Full-Stack Engineer](../live-interview-question-answer/2026-11-30-full-stack-engineer/long/2026-11-30-full-stack-engineer-long.md#cross-question-7-is-python-compiled-or-interpreted-what-happens-when-you-run-it-what-about-javascript)
- **Strong Answer:**
  - "Compiled vs interpreted" describes an **implementation**, not the language itself.
  - Standard **CPython** does **both**: source `.py` -> **compiled to bytecode** (`.pyc` cached in `__pycache__`) -> executed by the **Python Virtual Machine (PVM)**. There is no separate native machine-code binary.
  - You can inspect the bytecode directly using `dis.dis(fn)`.
- **Real-world use case:** Understanding why first-time imports are slightly slower (compiling `.py` to `.pyc`), why Docker images pre-compile or ship `__pycache__`, and why CPU-heavy loops in pure Python are slower than C-backed libraries like NumPy.

---

## 2. Concurrency, Parallelism & the GIL

### Q2. "Multithreading, multiprocessing, `asyncio`: what is the difference? Is Python single-threaded? What is the GIL?"
- **Source:** [2026-06-19 Architecture Round](../live-interview-question-answer/2026-06-19-architecture-round-llm-pipelines-python-concurrency-document-pipeline/long/2026-06-19-architecture-round-llm-pipelines-python-concurrency-document-pipeline-long.md#cross-question-multithreading-multiprocessing-asyncio-what-is-the-difference-is-python-single-threaded-what-is-the-gil)
- **Strong Answer:**
  - **Python is NOT single-threaded**—it has real OS threads. However, in standard CPython, the **GIL (Global Interpreter Lock)** allows **only one thread to execute Python bytecode at a time**.
  - **The GIL is released during I/O** (network, disk, `sleep`) and inside many C extensions (e.g., NumPy), so threads *do* help I/O-bound work.
  - **When to use each:**
    - **`threading`:** I/O-bound work using blocking libraries (shared memory, subject to GIL).
    - **`multiprocessing`:** **CPU-bound** work (OCR, PDF parsing, heavy math)—separate processes, each with its own memory and GIL.
    - **`asyncio`:** High-concurrency I/O (thousands of sockets/HTTP calls) in **one thread** via an event loop and `await`.
  - **Key caveat:** A CPU-heavy call inside `asyncio` blocks the entire event loop—offload it to a process pool (`ProcessPoolExecutor`).
- **Real-world use case:** Using `asyncio` in FastAPI for concurrent DB/LLM API calls, while offloading PDF OCR or image processing to `multiprocessing` / Celery workers.

### Q3. "Without threads, how do you pause a huge task, let others run, and resume later?"
- **Source:** [2026-11-30 Full-Stack Engineer](../live-interview-question-answer/2026-11-30-full-stack-engineer/long/2026-11-30-full-stack-engineer-long.md#cross-question-16-without-threads-how-do-you-pause-a-huge-task-let-others-run-and-resume-later)
- **Strong Answer:**
  - **Cooperative multitasking:** Break the huge task into small chunks and explicitly **yield control** back to the scheduler/event loop between chunks (`await asyncio.sleep(0)` in `asyncio`, or Python generators with `yield`).
  - Unlike OS threads (preemptive multitasking), single-threaded event loops only switch tasks at `await` / `yield` boundaries.
- **Real-world use case:** Processing a 100k-item batch inside an async service or yielding progress chunks without starving health-check endpoints or other user requests.

---

## 3. FastAPI, Flask & Pydantic

### Q4. "Why FastAPI over Flask?"
- **Source:** [2026-06-19 Architecture Round](../live-interview-question-answer/2026-06-19-architecture-round-llm-pipelines-python-concurrency-document-pipeline/long/2026-06-19-architecture-round-llm-pipelines-python-concurrency-document-pipeline-long.md#cross-question-why-fastapi-over-flask)
- **Strong Answer:**
  - **FastAPI** runs on **ASGI** and supports `async def` natively, overlapping slow I/O calls cleanly. It provides **type-hint + Pydantic validation**, **automatic OpenAPI docs**, and **dependency injection** (`Depends`) out of the box.
  - **Flask** is **WSGI** (synchronous by default) and minimal—great for small sync apps, while FastAPI shines for high-concurrency APIs, AI services, and strict request/response validation.
- **Real-world use case:** Serving an AI/RAG API that concurrently awaits Postgres, Redis, and external LLM endpoints while validating strict JSON schemas.

### Q5. "How does FastAPI validate request data? (Live coding: `POST /orders`)"
- **Source:** [2026-07-25 Backend Screen](../live-interview-question-answer/2026-07-25-backend-screen-fastapi-order-api-event-queue-sql-top-customers-and-auth/long/2026-07-25-backend-screen-fastapi-order-api-event-queue-sql-top-customers-and-auth-long.md#a-strong-solution-about-50-lines)
- **Strong Answer:**
  - FastAPI uses **Pydantic `BaseModel`** classes with `Field(...)` constraints (e.g., `gt=0`, `min_length=1`).
  - Invalid payloads automatically return **`422 Unprocessable Entity`** with field-level error details before your route handler even executes.
  - Combined with `Depends()` (e.g., `HTTPBearer` JWT auth) and `HTTPException` (`401`/`400`), you get clean separation of auth, validation, and business logic.
- **Real-world use case:** Order creation APIs, CRUD services with soft delete & audit trails ([2026-07-21 Screen](../live-interview-question-answer/2026-07-21-ai-assisted-coding-crud-soft-delete-audit-rate-limit/long/2026-07-21-ai-assisted-coding-crud-soft-delete-audit-rate-limit-long.md)), and per-tenant feature-flag APIs ([2026-05-22 Screen](../live-interview-question-answer/2026-05-22-ai-assisted-coding-feature-flags/long/2026-05-22-ai-assisted-coding-feature-flags-long.md)).

---

## 4. Language Choice & Architecture Trade-offs

### Q6. "How do you choose between Node.js and FastAPI?"
- **Source:** [2026-07-21 AI-Assisted Coding](../live-interview-question-answer/2026-07-21-ai-assisted-coding-crud-soft-delete-audit-rate-limit/long/2026-07-21-ai-assisted-coding-crud-soft-delete-audit-rate-limit-long.md#cross-question-3-how-do-you-choose-between-node-and-fastapi-how-do-the-services-authenticate-to-each-other)
- **Strong Answer:**
  - **Node.js:** Great for general I/O APIs, BFFs, cron jobs, and sharing TypeScript types with a React/Next.js frontend.
  - **FastAPI (Python):** Best for **AI, LLM, and agent services** because of Python's ecosystem (LangGraph, PyTorch, NumPy, pandas) and Pydantic schema validation.
- **Real-world use case:** Running a Next.js/Node web app for user-facing CRUD while delegating document extraction and agent workflows to a FastAPI service (authenticating via JWT/HMAC/mTLS).

### Q7. "Is Python the right language at high scale, or should you use Rust / Node?"
- **Source:** [2026-09-23 Take-Home Review](../live-interview-question-answer/2026-09-23-take-home-review-llm-guardrails-and-scaling/long/2026-09-23-take-home-review-llm-guardrails-and-scaling-long.md#cross-question-is-python-the-right-language-at-this-scale-rust-node)
- **Strong Answer:**
  - If the workload is mostly **waiting on I/O** (DB, external APIs, LLMs), an async Python framework (FastAPI) handles it well.
  - There is no "right" or "wrong" language—only **cost vs engineering speed**. A slower language just costs more compute/servers; **measure first** (load test) before rewriting in Rust/Go.
  - If a specific CPU-heavy function becomes a bottleneck, precompute it or move just that hot path to C/Rust/a separate worker.
- **Real-world use case:** Scaling a FastAPI startup backend to thousands of req/min before ever needing to rewrite hot-path scoring/parsing in Rust.

---

## 5. Profiling, Lag Debugging & Reliability

### Q8. "How do you find where the lag is in a slow Python service?"
- **Source:** [2026-06-24 Full-Stack AI Round](../live-interview-question-answer/2026-06-24-full-stack-ai-python-react-nextjs-fundamentals/long/2026-06-24-full-stack-ai-python-react-nextjs-fundamentals-long.md#cross-question-4-how-do-you-find-where-the-lag-is-and-how-in-python)
- **Strong Answer:**
  - **Distributed tracing:** OpenTelemetry (Datadog / Grafana Tempo) to break down latency per hop (API handler, Redis, Postgres, LLM call).
  - **Request timing middleware:** Log start-to-end duration per endpoint.
  - **Python profilers:** **`cProfile`** (deterministic function-level timing) and **`py-spy`** (low-overhead sampling profiler you can attach to a running production PID).
  - **Database:** Slow query logs + `EXPLAIN ANALYZE`.
- **Real-world use case:** Diagnosing whether a 4-second `/summarize` endpoint is blocked on a missing SQL index, an un-awaited sync HTTP call in `asyncio`, or heavy JSON parsing.

### Q9. "Write a retry utility. How are retries, errors, and delays handled?"
- **Source:** [2026-11-30 Full-Stack Engineer](../live-interview-question-answer/2026-11-30-full-stack-engineer/long/2026-11-30-full-stack-engineer-long.md#cross-question-8-write-a-retry-utility-for-client-synchronization-how-are-retries-errors-and-delays-handled)
- **Strong Answer:**
  - **Retriable errors:** Network errors, timeouts, `5xx`, `429` (rate limited).
  - **Non-retriable errors:** Client errors (`400`, `401`, `403`, `404`)—fail immediately.
  - **Backoff:** **Exponential backoff + jitter** (`base * 2^attempt + random_jitter`) up to `max_attempts` so clients don't create a thundering herd.
  - Track `last_error` and re-raise it if all attempts fail.
- **Real-world use case:** Calling flaky third-party payment webhooks or rate-limited LLM APIs from background workers.

---

## 6. AI/LLM Services & High-Throughput Pipelines

### Q10. "Design a 1,000-documents-per-second pipeline (FastAPI + Postgres + background processing)."
- **Source:** [2026-06-19 Architecture Round](../live-interview-question-answer/2026-06-19-architecture-round-llm-pipelines-python-concurrency-document-pipeline/long/2026-06-19-architecture-round-llm-pipelines-python-concurrency-document-pipeline-long.md#part-3-system-design-1000-documents-per-second)
- **Strong Answer:**
  - Never process heavy docs inline in FastAPI: accept upload -> store raw file in **object storage (S3)** -> write `PENDING` status in **Postgres** -> enqueue job (Kafka/SQS/Celery) -> return **`202 Accepted`**.
  - Scale Python worker pools by **queue lag**; make every step **idempotent** (dedupe by job/doc key) and route poison pills to a **Dead-Letter Queue (DLQ)**.
- **Real-world use case:** High-volume invoice OCR, PDF ingestion for RAG, or compliance document scanning.

### Q11. "Why use AI + Pydantic instead of plain web scraping? How do you structure an LLM service?"
- **Sources:** [2026-08-12 EM Screen](../live-interview-question-answer/2026-08-12-engineering-manager-screen-ai-observability-rca-agents/long/2026-08-12-engineering-manager-screen-ai-observability-rca-agents-long.md#cross-question-1-have-you-built-agents-why-use-ai-instead-of-plain-scraping) · [2026-06-24 Full-Stack AI](../live-interview-question-answer/2026-06-24-full-stack-ai-python-react-nextjs-fundamentals/long/2026-06-24-full-stack-ai-python-react-nextjs-fundamentals-long.md#cross-question-5-design-a-content-generation-summarization-service-using-an-llm)
- **Strong Answer:**
  - Plain scraping breaks when HTML layouts vary across sites or when you need summaries/classification rather than fixed CSS selectors.
  - Flow: `FastAPI gateway -> prompt builder -> LLM -> Pydantic validator (retry/repair on failure) -> DB (audit + cost) -> response` (with queues + map-reduce chunking for long PDFs).
- **Real-world use case:** Extracting structured vendor/product metadata from heterogeneous web pages into guaranteed typed records.

---

## 7. Live Coding & Algorithmic Tasks

### Q12. "Portfolio allocation: how do you fill target weights (e.g., 58%) under constraints?"
- **Source:** [2026-09-25 Take-Home Walkthrough](../live-interview-question-answer/2026-09-25-take-home-walkthrough-portfolio-allocation/long/2026-09-25-take-home-walkthrough-portfolio-allocation-long.md#part-3-trace-the-code-live-where-the-candidate-struggled)
- **Strong Answer:**
  - Filter candidates by sleeve & constraints -> score by weighted ranks -> sort & pick top $N$ -> clamp min/max position sizes -> drop positions below minimum -> redistribute leftover weight -> assert final sum equals target.
- **Real-world use case:** Fintech portfolio rebalancing and constrained resource allocation in Python.

### Q13. "How do you handle 1,000 device IDs from a stream / API without overloading downstream?"
- **Source:** [2026-08-11 Node/React/AI Fundamentals](../live-interview-question-answer/2026-08-11-node-react-ai-fundamentals-and-work-distribution/long/2026-08-11-node-react-ai-fundamentals-and-work-distribution-long.md)
- **Strong Answer:**
  - Deduplicate with a `set`, batch into chunks (e.g., 50–100 per batch), and bound concurrency with `asyncio.Semaphore` (or a worker queue) with per-batch timeouts and partial-failure handling.
- **Real-world use case:** IoT telemetry fan-out, bulk notification dispatch, and batch embedding generation.

### Q14. "Why might a FastAPI app freeze under heavy traffic when calling a third-party payment gateway? What is `httpx.AsyncClient`?"
- **Source:** [2026-12-16 Full-Stack Screen](../live-interview-question-answer/2026-12-16-full-stack-js-react-python-fastapi-and-coding/long/2026-12-16-full-stack-js-react-python-fastapi-and-coding-long.md#q18-why-might-a-fastapi-application-freeze-under-heavy-traffic-when-calling-a-third-party-payment-gateway)
- **Strong Answer:**
  - Calling a **blocking sync HTTP client** (`requests.post` or `time.sleep`) inside an `async def` FastAPI route blocks the **single asyncio event loop thread**, freezing all concurrent requests on that worker.
  - **Fix:** Use **`httpx.AsyncClient`** (`await client.post(...)`) with timeouts and `asyncio.Semaphore` concurrency bounds, or use a sync `def` route (FastAPI runs it in a threadpool), or offload to a background queue.
- **Real-world use case:** Calling Stripe/Razorpay or external LLM APIs from high-concurrency FastAPI endpoints without stalling health checks or other users.

### Q15. "Separate even/odd numbers & aggregate values from a list of dictionaries."
- **Source:** [2026-12-16 Full-Stack Screen](../live-interview-question-answer/2026-12-16-full-stack-js-react-python-fastapi-and-coding/long/2026-12-16-full-stack-js-react-python-fastapi-and-coding-long.md#4-coding-questions)
- **Strong Answer:** Use list comprehensions (`[n for n in nums if n % 2 == 0]`) for even/odd, and `collections.defaultdict(int)` to sum dictionary keys in $O(n)$ time (`[{'x': 30}, {'y': 70}, {'z': 20}]`).
