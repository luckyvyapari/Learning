# Full-Stack and AI Fundamentals Round: Node, React, Work Distribution, MCP: Long Guide

Interview date: 2026-08-11. A 45-minute **technical screening** for a senior full-stack and AI role on an **observability team** (the team stores metrics, traces and logs and is building AI agents that find the root cause of performance problems). One interviewer. A long list of **fundamentals questions**: Node.js, React, Python, an AI project, MCP, Kubernetes, Docker. One **scenario design question** (split work across pods) is the main system question.

Tags: javascript-typescript, react-nextjs-frontend, ai-llm-agents, devops-cloud, engineering-leadership

Quick version for revision: [2026-08-11-node-react-ai-fundamentals-and-work-distribution-quick.md](../quick/2026-08-11-node-react-ai-fundamentals-and-work-distribution-quick.md)

How to read this guide: every section has **What it really asks** (easy words), **A strong answer** (technical), and **What the candidate said / what to add**.

---

## Words you need

| Word | Easy meaning |
|---|---|
| **Event loop** | The loop that lets one JavaScript thread run many tasks by never waiting on slow work |
| **libuv** | The C library under Node.js that does the event loop, the thread pool and file or network work |
| **Starvation** | Something keeps the loop busy so other tasks never get their turn |
| **Memory leak** | Memory that is no longer needed but is still referenced, so it is never freed |
| **Stream** | Data processed in small chunks, not all at once |
| **Fiber** | React's work scheduler: it splits rendering into small units that can pause and resume |
| **Memoization** | Remember the result of a calculation for the same inputs |
| **Coroutine** | A function that can pause and resume (Python `async def`) |
| **MCP** | Model Context Protocol: a standard way for an AI agent to call tools and data sources |
| **Pod** | The smallest running unit in Kubernetes (one or more containers) |
| **StatefulSet** | A Kubernetes controller for pods that need stable identity and storage |
| **Multi-stage build** | A Docker build that uses one image to build and a small one to run |

---

## Part 1: The system question. Split work across pods with no duplicates

### The scenario

> A REST API returns data for **1,000 devices** (each with a unique device ID). It returns **at most 200 IDs per call** (pagination). Your application can process **200 at a time**. You scale **horizontally** to **5 pods**. There is **no load balancer** because **you pull the data**. How do you distribute device IDs across pods with **no duplicates**?

**What it really asks:** "How do you divide pulled work among identical workers, without a coordinator becoming a single point of failure?"

### A strong answer (options, then a pick)

**Option A: Deterministic partitioning by hash (simplest, no shared state).**
- Give each pod an **index** `i` out of `N` total (a Kubernetes **StatefulSet** gives pods stable ordinals `0..N-1`, and `N` comes from config).
- Every pod fetches the **same ID list** (or its own pages), and processes only IDs where `hash(deviceId) % N == i`.
- **No duplicates by construction. No coordination.** Same device always goes to the same pod (good for caching and ordering).
- **Weakness:** changing `N` reshuffles most IDs. Use **consistent hashing** or a **fixed number of virtual partitions** (for example 64 partitions, each pod owns a range of partitions) so scaling moves only a few.

**Option B: One scheduler publishes work to a queue (Kafka, SQS, or a Redis stream). Pods consume.**
- A small **producer** pulls the 1,000 IDs, splits them into batches of 200 (or per-device messages), and publishes.
- In **Kafka**, partition by `deviceId` (**key**) and put the pods in **one consumer group**: each partition is read by **exactly one consumer in the group**, so no duplicates between pods, and the same device keeps its order. This is the "sharding" idea the interviewer meant.
- With a plain queue (SQS), a message is delivered to one consumer at a time, but **at-least-once delivery** means rare duplicates, so processing must be **idempotent** (`deviceId + timestamp` as a key, upsert).

**Option C: Claim work with a lease (Redis or database).**
- Each pod **claims** a batch with an atomic operation: `SET batch:7 pod-3 NX EX 60` (set only if not set, expire in 60 seconds). The owner works, then marks done. If a pod dies, the lease expires and another pod takes over.
- Use this when work items are uneven and you want **dynamic balancing**.

**Pick:** For a steady pull job, **Option A (hash partitions with stable pod IDs)** is the least infrastructure. For bursty or uneven work, **Option B (a queue with keyed partitions)**. Always add **idempotent processing** as a safety net, plus **monitoring of lag**.

**Also mention:**
- **Leader election** if only one pod should do the pulling (Kubernetes lease).
- **Dedup in the store:** a unique key on `(deviceId, readingTime)` so a duplicate cannot create a second row.
- **Rate limits** of the upstream API (do not let 5 pods fetch the same page).
- **Failure:** what if a pod crashes mid-batch? (Lease expiry, or consumer-group rebalance and replay.)

### What the candidate said

- A **Redis** store holding the device IDs so they are not duplicated, and pods that pull batches of 200 (close to Option C, but without the atomic claim detail).
- A **central producer pushing into Kafka and pods as consumers**, with **Redis for deduplication**. This is close to Option B.
- On **sharding**, he said it means "splitting a big table by column" and that he knew it only for SQL, so he could not connect it. **This is wrong.** **Sharding is splitting data by rows** across servers using a key (**horizontal partitioning**). Splitting by columns is **vertical partitioning**. In Kafka, the partition is the shard. In this problem, the shard key is `deviceId`. This misunderstanding cost the most in the round.

---

## Part 2: Node.js

### Cross Question 1: "Explain the event loop. Why do we need it? Worker threads and libuv?"

**A strong answer:**
- JavaScript runs your code on **one thread**. If it waited for a file or a network reply, nothing else could run. The **event loop** solves this: slow work (I/O) is handed to the system or to **libuv**, your code keeps going, and when the work finishes, its **callback** is queued and the loop runs it when the stack is empty.
- **Phases of the loop:** timers, pending callbacks, poll (I/O), check (`setImmediate`), close callbacks. Between them, the **microtask queue** (promises, `process.nextTick`) runs first.
- **libuv thread pool** (default 4 threads) does **file system, DNS, crypto, zlib**. Network sockets use the OS (epoll and similar), not the pool.
- **Worker threads** are for **CPU-heavy JavaScript** (image processing, parsing, hashing) that would otherwise block the loop. Each worker has its own loop and memory, and talks by messages.
- **Advantage:** handles many connections with few threads, ideal for I/O-heavy servers. **Weakness:** one CPU-heavy task blocks everyone.

**What the candidate said:** single thread, blocking vs non-blocking, libuv as C++ extension, thread pool delegating async work and resolving by callback. Right idea. Add the **phases, microtasks, the pool size and what uses it**, and that **worker threads are for CPU work**, not I/O.

### Cross Question 2: "What is event loop starvation?"

**A strong answer:** The loop is kept busy so other callbacks wait. Causes: **synchronous CPU work** (a huge `JSON.parse`, a tight loop, regex backtracking, `fs.readFileSync`), or **endless microtasks** (a promise that keeps scheduling another promise, or recursive `process.nextTick`) that **never lets the loop reach the next phase**. Symptoms: slow responses, timers firing late, health checks failing. Fixes: **move CPU work to worker threads or another service**, **split big jobs into chunks and yield** (`setImmediate`), use **streaming**, and **measure event loop lag** (`perf_hooks.monitorEventLoopDelay`).

The candidate gave the `readFileSync` example, which is a correct example of blocking.

### Cross Question 3: "A Node app slowly uses more memory. What are the causes and how do you troubleshoot, step by step?"

**What it really asks:** "Do you have a real debugging method?"

**A strong answer (steps you can say aloud):**
1. **Confirm and measure:** watch **RSS and heap used** over time (Grafana or the platform's metrics). A **sawtooth** pattern that returns to a baseline is normal garbage collection. A **rising floor** is a leak. Note when it started (which release).
2. **Reproduce** with load in a staging copy. Run Node with `--inspect`, or `--max-old-space-size` to make it fail sooner.
3. **Take heap snapshots** (Chrome DevTools attached to the Node process, or `v8.writeHeapSnapshot()`): one at baseline, one after load, one after more load. Use the **comparison view** to see **which object types grow**, and the **retainers** tree to see **what holds them**.
4. Other tools: `clinic doctor` and `clinic heapprofiler`, `heapdump`, allocation timeline, and `--heap-prof`.
5. **Fix** the reference, **add a regression check** (a soak test that watches heap), and **add an alert** on memory growth rate.

**Common root causes:**
- **Unbounded caches or maps** (a global object that only grows). Fix: LRU with a max size and TTL.
- **Event listeners added and never removed** (`emitter.on` in a request handler).
- **Timers and intervals never cleared**, **closures** that capture big objects.
- **Global variables** and module-level arrays.
- **Unresolved promises** or **queues that grow** because the consumer is slower than the producer (no backpressure).
- **Buffers** and large strings kept in memory, **streams not consumed**, **connections not closed**.
- Third-party library leaks, **request-scoped data stored globally**.

**What the candidate said:** the causes (closures, timers, global variables, listeners) were good. For **troubleshooting he gave only general monitoring** ("see which API takes time in Grafana or Datadog") and "ask AI". That is not a method for a memory problem. **Learn the heap-snapshot steps above.**

### Cross Question 4: "Process a very large PDF with limited memory."

**A strong answer:** use **streams** so you never hold the whole file: `fs.createReadStream` into a **parser or transform stream** that handles one chunk or page at a time, then a **write stream** for output, with `pipeline()` (handles errors and cleanup) and **backpressure** (the stream pauses the source when the consumer is slow). Keep **per-page memory** small, and for CPU-heavy parsing run it in a **worker thread** or a separate process. For uploads, stream from the request to storage without buffering.

The candidate answered streams, types (readable, writable, duplex, transform), and chunked processing. Good. Add **backpressure and `pipeline`**.

### Cross Question 5: "Cluster module?"

**A strong answer:** Node runs one thread, so one process uses one CPU core. The **`cluster` module forks several worker processes** (usually one per core) that **share the same server port**, and the primary process distributes incoming connections among them. Each worker has **its own memory**, so shared state needs Redis or a database. In containers and Kubernetes, people usually run **one process per container and scale pods** instead of using `cluster`, or use PM2.

The candidate had not used it but described it as multiple processes across cores. That is correct in spirit.

### Cross Question 6: "What is a Promise?"

**A strong answer:** An object that stands for a **future value**, with three states: **pending**, **fulfilled**, **rejected**. It can settle **once**. It solves **callback hell** with **chaining** (`.then`, `.catch`, `.finally`) and **`async/await`** syntax. Handlers run as **microtasks**, before timers. Know `Promise.all` (all succeed or one fails), `allSettled`, `race`, `any`. The candidate explained states and callback hell well.

---

## Part 3: React

| Question | A strong answer | What the candidate said |
|---|---|---|
| **React Fiber** | React's rendering engine (since v16). It splits render work into **small units (fibers)** that can be **paused, resumed, prioritized or abandoned**, so urgent updates (typing) are not blocked by large ones. It is **cooperative scheduling on one thread** (the base for concurrent features such as transitions). Each fiber is a node in the component tree holding state and work info | Could not recall. Tried to link it to reconciliation and performance. Learn this one sentence |
| **Reconciliation and keys** | React compares the new virtual tree with the old to compute the minimum DOM updates. **Keys** identify list items, so React can **match, reorder and reuse** them. Use **stable unique IDs**, not array index (breaks on reorder and loses input state) | Correct: keys identify components during diffing |
| **`useMemo` and `useCallback`** | `useMemo` caches a **computed value** until dependencies change. `useCallback` caches a **function reference**. Use them when the value is **expensive** or is passed to a **memoized child** (`React.memo`) or a dependency array. **Do not use everywhere**: they cost memory and add noise | Correct, with the caching idea. Add "only when it helps; measure first" |

---

## Part 4: Python

### "What is a coroutine? How do you do async in Python?"

**A strong answer:** A **coroutine** is a function defined with `async def`. Calling it returns a coroutine object. It runs inside an **event loop** (`asyncio`), and `await` pauses it while waiting for I/O so other coroutines run. `asyncio.gather` runs many together. It helps **I/O-bound** work, not CPU-bound work (use processes). FastAPI supports `async def` endpoints (with an ASGI server). Flask is synchronous by default, run with multiple worker processes.

The candidate did not know the word "coroutine", but said FastAPI uses `async` and Flask is mostly synchronous. Correct, just incomplete.

---

## Part 5: AI project, LangChain and MCP

### Cross Question 1: "Explain your AI project's architecture and design."

**A strong answer (what the candidate described, structured):**
- **Goal:** collect public information about elected representatives from official and third-party sources and store it for citizens.
- **Pipeline:** a CLI starts it. For each person, **several independent sub-tasks (agents)** collect different data groups (personal, education, background, assets and so on). A linear flow with no branching, so **LangChain** is enough. If decisions and loops appear (retry on a condition, human approval), move to **LangGraph** (a state graph).
- **Quality controls:** **schema validation** of agent output (Pydantic), **retry twice** on a JSON error, **source citation**.
- **Vector store (Chroma):** collections hold documents plus metadata, queried by **similarity (cosine)**. Not used in this project, but understood.
- Add: **rate limits and politeness** when collecting, **deduplication**, **audit of sources**, and **human review** for sensitive data.

### Cross Question 2: "How does MCP work?"

**A strong answer:** MCP is an **open standard so an AI application (client) can use tools and data from an external server**. A server exposes **tools** (actions), **resources** (data) and **prompts**. The model chooses a tool, the client calls the server, and the result goes back into the model's context. Example: a monitoring server lets the model query logs and metrics directly instead of a human pasting them. Transport: local process (stdio) or remote (HTTP).

### Cross Question 3: "How do you put guardrails on an MCP server?"

**A strong answer (layers):**
1. **Authentication and authorization:** scoped tokens per user, **least privilege**, **read-only tools by default**, separate write tools with approval.
2. **Rate limits and quotas** per user and per tool, and **token or size limits** on responses (truncate large outputs).
3. **Input validation:** schemas for every tool argument, allow-lists (which hosts, queries, tables), **no raw command or raw SQL** from the model.
4. **Human confirmation** for destructive or costly actions.
5. **Output handling against prompt injection:** treat tool output (logs, tickets, web pages) as **untrusted data**, never as instructions. Strip or flag instruction-like text, do not let content from a log trigger actions.
6. **Audit logging** of every tool call and who triggered it, and **monitoring and kill switch**.
7. **Sandboxing** (network egress limits, resource limits).

The candidate listed **rate limiting, limiting context size, API keys and usage tracking** and then described an **injection example**: an attacker plants a crafted error message in a public error-tracking log, and an AI assistant told to "investigate this link and fix it" reads the instruction inside the log and edits code. That is **indirect prompt injection** and the lesson is exactly point 5. Good, current awareness.

---

## Part 6: Kubernetes and Docker

### "Deployment versus StatefulSet?"

The candidate did not know. **A strong answer:**

| | Deployment | StatefulSet |
|---|---|---|
| Pod identity | Interchangeable, random names | **Stable name and ordinal** (`app-0`, `app-1`) |
| Storage | Shared or none | **Each pod has its own persistent volume** that follows it |
| Start and stop order | Parallel, any order | **Ordered** (0, then 1, then 2) |
| Network | Behind one service | **Stable DNS per pod** (headless service) |
| Use for | Stateless web and API servers, workers | Databases, Kafka, Elasticsearch, anything that needs identity or its own disk |

Link back to Part 1: a StatefulSet's **stable ordinals** are the easy way to give each worker its **partition index**.

### "Steps to create a Docker image?"

**A strong answer:** write a `Dockerfile`: choose a **base image** (`node:20-alpine`), set `WORKDIR`, **copy `package*.json` first and run `npm ci`** (so the dependency layer is **cached** when only code changes), copy the code, build, set a **non-root user**, `EXPOSE`, `CMD`. Use a **multi-stage build**: stage one has the full toolchain to compile, stage two copies only the output and production dependencies, so the **final image is small and has fewer vulnerabilities**. Add a `.dockerignore`. Then `docker build -t name:tag .`, scan, tag, **push to a registry**. The candidate described multi-stage builds and reducing image size correctly.

---

## About the role (what the interviewer said)

The team handles **telemetry (metrics, traces, logs, profiles)**, stores it, and builds an **AI solution that produces root-cause analysis** using agents. A senior engineer guides the team, codes, and gets exposure to many tools.

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| Defined sharding as splitting by columns | Sharding = split rows across servers by a key. Columns = vertical partitioning |
| No method for the memory-leak question | Heap snapshots: baseline, load, compare, retainers, fix, regression test |
| React Fiber unknown | One sentence: "splits rendering into small, pausable units so urgent updates go first" |
| Coroutine and Kubernetes StatefulSet unknown | Learn both. Say "I have not used it, but here is how I would reason" and give a real attempt |
| Distribution question answered with a vague pull idea | Offer two or three options with a trade-off, then pick |
| Said "ask AI" for debugging | Say the human method first, then AI as a helper |
| Docker and Python fundamentals rusty | A weekly 30-minute refresh of the basics for your interview stack |

## Common mistakes

- Using worker threads for I/O (they are for CPU work).
- Sync file calls or big JSON parsing on the request path.
- Unbounded in-memory caches.
- Event listeners and timers never removed.
- Splitting work across pods with a random choice and no dedup.
- Assuming the queue delivers exactly once.
- Index as a React key.
- `useMemo` on everything.
- Giving an MCP server broad write access with no confirmation.
- Trusting tool output as instructions.

## Practice questions (cover the answers, say them aloud)

1. Explain the event loop with phases and microtasks. What does libuv do?
2. Worker threads versus cluster versus more pods?
3. What is starvation? Give two causes and two fixes.
4. A Node service leaks memory. List your steps and tools.
5. How do you process a 2 GB file in 200 MB of memory?
6. Five pods, 1,000 device IDs, no duplicates, no load balancer. Give three designs and pick one.
7. What is sharding? How is it different from vertical partitioning?
8. What is React Fiber? What are keys for? When do you use `useMemo`?
9. What is MCP? Name five guardrails for an MCP server.
10. Deployment versus StatefulSet. When do you pick each?
