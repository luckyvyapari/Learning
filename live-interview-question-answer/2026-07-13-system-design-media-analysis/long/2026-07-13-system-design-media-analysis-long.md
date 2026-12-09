# System Design: Media Analysis Dashboard: Long Guide

Interview date: 2026-07-13. A 60-minute system design round. The task: **a dashboard where clients upload media files, three AI models analyze them, and the user sees status and results.** About 70 percent backend, 30 percent UI (boxes only). Using AI tools for the UI was encouraged.

Tags: system-design, ai-llm-agents, caching-queues-search

Quick version for revision: [2026-07-13-system-design-media-analysis-quick.md](../quick/2026-07-13-system-design-media-analysis-quick.md)

How to read this guide: every question has **What it really asks** (easy words), **A strong answer** (technical), and **What the candidate said / what to add**.

---

## The problem as given

- Clients **upload media files** (images, audio, video, zip files).
- **Three AI analysis services** (mock): for example video, audio, multimodal. Different size, different weight, **different processing time**. Treat each as an API that returns JSON.
- User sees a **dashboard**: upload, **status of analysis**, **results**.
- **Storage policy:** last 6 months **highly available**; older data **on demand** (cold).
- Scale given when the candidate asked: **100 to 500 users, 1 to 2 files per user per day, about 2 MB per file.**
- The interviewers asked the candidate to **drive**: ask questions, define scope, be exhaustive.

Words you need:

| Word | Easy meaning |
|---|---|
| **Functional requirement** | What the system must do (upload, see status) |
| **Non-functional requirement** | How well it must do it (fast, always up, scalable) |
| **Presigned URL** | A temporary link that lets the browser upload straight to S3, so the file never passes through your server |
| **Queue / event queue** | A line of jobs. The producer adds, workers take |
| **DLQ (dead letter queue)** | A side queue for jobs that keep failing, kept for a human to look at |
| **Idempotency** | Doing the same request twice has the same effect as doing it once |
| **Fan-out / fan-in** | Send one job to many workers, then wait for all results |
| **Hot / cold data** | Hot = recent, fast access. Cold = old, cheap, slow to get |

---

## Main Question

> Design a dashboard where clients upload media files, analyzed by three AI services, and see status and results. Last 6 months of data highly available, older data on demand.

**What it really asks:** "Can you take a vague product statement, ask the right questions, size it, and design a system that handles slow, uneven, failing background work, without drowning in tools?"

**A strong answer follows a fixed order. Say the order first, so the interviewer knows you have a plan:**

1. Requirements (functional, then non-functional).
2. Size it with numbers.
3. Data model.
4. API.
5. High-level design (one diagram).
6. Deep dives: upload path, job pipeline, status updates, failures, storage tiers.
7. Scale and multi-region.

The candidate used almost this order, which scored well. What was weaker: the **numbers were never calculated**, and the **tool choices (Kafka) did not match the size.**

### Step 1: Requirements

**Functional (what it does):**
- Upload one or many files (also zip). Allowed types, max size.
- List my files, open one, **delete** one. (Updating a media file is rarely needed. Say "replace = upload new version".)
- Each file triggers **three analyses**. The user sees **status per file** and, if wanted, per model.
- View **results** (JSON from each model, shown in the UI).
- **Cancel** a running job.
- Find old files (older than 6 months) on demand.

**Non-functional (how well):**
- **Scalable:** 500 users now, 5,000 later, no redesign.
- **Available:** upload and dashboard stay up even if an AI service is down.
- **Responsive:** the user must **never wait** for the analysis. Upload returns at once, analysis runs in the background.
- **Reliable:** no lost file, no stuck job, no duplicate analysis.
- **Cost:** old data moves to cheap storage.
- **Security:** each user sees only their own files (state it, then park it).

**Questions worth asking (interviewers wanted these):** file size limit and types? Is a result needed in seconds or minutes? Can one model be optional? Are results stored forever? Any privacy or region rules?

### Step 2: Size it (the candidate skipped this)

Do the arithmetic aloud. It shows what you really need.

| | Today | Growth |
|---|---|---|
| Users | 500 | 5,000 |
| Uploads per day | 500 x 2 = **1,000** | **10,000** |
| Average rate | 1,000 / 86,400 = **0.012 per second** | 0.12 per second |
| Peak (say 10x) | about 0.1 per second | about 1 per second |
| Data per day | 1,000 x 2 MB = **2 GB** | 20 GB |
| 6 months hot | about **360 GB** | about 3.6 TB |
| Analysis jobs per day | 3 x 1,000 = **3,000** | 30,000 |

**What the numbers say:** this is a **small-traffic, slow-job system**. The hard part is **long, uneven background jobs and failures**, not requests per second. One small database and a managed queue are enough. Kafka is far more than needed. Say: "I would start simple and show what I would change at 10x."

### Step 3: Data model

Three tables are enough. The key idea: **one file has three analysis tasks**, so the file's status is **calculated from its tasks**, not guessed.

```sql
users            (id PK, email, name, created_at)

media_files      (id PK, user_id FK, name, content_type, size_bytes,
                  storage_key,          -- the S3 object key, not a full URL
                  status,               -- uploading | queued | processing | completed | partial | failed
                  storage_tier,         -- hot | cold
                  created_at, completed_at,
                  INDEX (user_id, created_at DESC))

analysis_tasks   (id PK, media_id FK, model,            -- 'video' | 'audio' | 'multimodal'
                  status,               -- pending | running | done | failed
                  attempts, error, result_json,
                  started_at, finished_at,
                  UNIQUE (media_id, model))             -- stops duplicate tasks
```

- **Store the S3 key, not the URL.** URLs are made when needed (signed, short life).
- `UNIQUE (media_id, model)` is the **idempotency guard** at the database level.
- Big results go to S3 and the table stores a pointer. Small JSON stays in the column.
- **Database choice:** Postgres (or MySQL). Structured data, joins, strong consistency, easy indexes. The candidate said Postgres. Good.

### Step 4: API

```
POST   /v1/uploads                -> create file record, return presigned URL(s)
POST   /v1/uploads/{id}/complete  -> client says "upload finished", starts analysis
GET    /v1/media?cursor=...       -> list my files (paginated)
GET    /v1/media/{id}             -> file + status of each of the 3 tasks
GET    /v1/media/{id}/results     -> results JSON
DELETE /v1/media/{id}             -> delete file and results
POST   /v1/media/{id}/cancel      -> cancel running analysis
```

Notes to say aloud: versioned path (`/v1`), pagination with a cursor, auth on every call, **user id comes from the token, never from the URL**. The candidate wanted to expose "jobs" separately. Either works, but a file with a list of tasks is simpler for the UI.

### Step 5: High-level design

```
Browser --1. create upload--> API server --> DB (file: uploading)
Browser <--presigned URL------ API server
Browser --2. PUT file directly--> S3
Browser --3. "complete"-------> API server --> DB (file: queued, 3 task rows)
                                    |
                                    +--> Queue (one message per task) --> Worker pool A (video model)
                                                                      --> Worker pool B (audio model)
                                                                      --> Worker pool C (multimodal model)
Workers: read file from S3, call the AI service, write result + status to DB
Browser <--poll or SSE-- API server <-- DB / Redis (status)
```

---

## Cross Questions

### Cross Question 1: Upload path. "Does the file go through your server?"

**What it really asks:** "Do you know why a server should not carry big files?"

**Easy picture:** if every file walks through your server, the server is a bottleneck and you pay for the traffic twice. Let the browser hand the file straight to S3, with a temporary pass.

**A strong answer: presigned upload (the candidate named it, but only as a later optimization).**
1. Client asks the API: "I want to upload `a.mp4`, 80 MB."
2. API checks the user, size and type, creates a `media_files` row (status `uploading`), and returns a **presigned URL** (short life, for example 15 minutes, limited to that key and size).
3. Browser uploads **directly to S3**. Large files use **multipart upload** (parallel parts, resume on failure).
4. Browser calls "complete". Or S3 sends an **event notification** to your system. The server then creates the 3 task rows and queues them.
5. A clean-up job deletes rows stuck in `uploading` for more than a day.

For 500 users either way works. **Pick presigned from the start** because it costs almost nothing extra and removes the server from the data path. Laravel: `Storage::temporaryUploadUrl()` or the S3 SDK.

**What the candidate said:** direct client to server to S3 first, then said at 10,000 to 20,000 users presigned URLs would be needed, and described "a small Redis where URLs keep getting pushed through a cron". That part is **wrong**: presigned URLs are made **on request**, not pre-made and pushed around.

### Cross Question 2: "Why a queue? Why Kafka?"

**What it really asks:** "Do you pick tools by need, or by habit?"

**A strong answer:**
- A queue is needed because analysis is **slow (seconds to minutes)** and **uneven**. The web request must not wait. The queue also **absorbs bursts** and lets you **retry**.
- At **about 3,000 jobs a day**, a **managed queue (SQS)** or a **Postgres job table** is enough. Laravel developers know this as **Laravel queues with SQS or Redis (Horizon)**.
- **Kafka** gives replay, ordering and huge throughput. At 0.1 jobs per second that is **over-engineering**: more servers, more operations, no benefit.
- **Rule to say aloud:** "I choose the simplest thing that survives 10x. I would move to Kafka if I needed replay or many independent consumers of the same events."
- **One queue per model** (or one topic per model). Each model has its own workers, so a slow model does not block a fast one, and each scales on its own.

**Queue features that matter more than the brand:**
- **Visibility timeout / acknowledgement:** a job taken by a worker but not finished comes back to the queue.
- **At-least-once delivery**, so workers must be **idempotent** (CQ4).
- **Retries with backoff**, then **DLQ**.
- **Message holds the id only** (`media_id`, `model`), not the file.

**What the candidate said:** chose Kafka because "high volume", "distributed ledger" and "it has a DLQ". Honest but mismatched: the interviewer gave 500 users. Correct the numbers first, then choose.

### Cross Question 3: "Three models with different speeds. How do the three analyses and the status work?"

**What it really asks:** "Can you design fan-out and fan-in, and a status that makes sense?"

**A strong answer:**
- **Run the three in parallel** (fan-out), not as a chain one after another. A chain makes total time the sum; parallel makes it the slowest one. The three are independent.
- On "complete", create **3 task rows** and **3 queue messages**.
- Each worker: marks its task `running`, calls the model API, saves `result_json`, marks `done` or `failed`.
- **File status is derived** from its tasks:
  - all `done` -> `completed`
  - some `done`, some `failed` -> `partial` (show what we have, offer "retry failed")
  - any `running` -> `processing`
  - all `failed` -> `failed`
- **Fan-in without a coordinator:** after each task finishes, run `UPDATE ... WHERE all tasks done` (a small atomic check), or compute the status when the dashboard asks. No extra "aggregator" service needed.
- Order of steps is not needed. If model B needs model A's output, then chain those two only.

**What the candidate said:** a chain `service 1 -> 2 -> 3` with each service passing to the next, and a status enum. It works but is slow and fragile (one failure blocks the rest, no partial results). Parallel tasks are better.

### Cross Question 4: "Failures. A file is too large, a service times out, a user clicks twice."

**What it really asks:** "Name the failure modes and what each fix is."

**A strong answer (a table is the best way to say it):**

| Failure | Fix |
|---|---|
| Model call hangs | **Timeout** on every call. Mark task failed with a reason |
| Model down or slow | **Retry with exponential backoff** (for example 1 min, 5 min, 30 min, max 3 to 5 tries), then **DLQ** |
| Worker crashes mid-job | Queue **visibility timeout** puts the job back. Task row stays `running` until a **heartbeat** or **stuck-job sweeper** resets it |
| Duplicate message (at-least-once) | **Idempotent worker:** check task status first, `UNIQUE (media_id, model)`, skip if `done` |
| User double-clicks "upload" or retries | **Idempotency key** header on create calls. Same key returns the same result |
| Same file uploaded twice | Optional **content hash** (SHA-256) to detect and reuse |
| Too many requests hit a fragile model | **Rate limit** and **concurrency limit** per worker pool. **Circuit breaker**: stop sending for a while after repeated failures |
| Poison message (always fails) | Max attempts, then **DLQ**, plus an alert |
| One of three models fails | **Partial result**, retry just that task, user sees which model failed |

Also say: **do not retry errors that retrying cannot fix** (bad file format, file too large). Fail fast with a clear message.

**What the candidate said:** timeouts, rate limiting, cold start, double-click ID, retries, DLQ. Good list. It was a bit unordered. A table like the one above scores higher.

### Cross Question 5: "How does the user see status? Webhooks?"

**What it really asks:** "How does the browser find out that a background job finished?"

**Options, simple to complex:**

| Option | How | Use when |
|---|---|---|
| **Polling** | Browser calls `GET /media/{id}` every 3 to 5 seconds while status is `processing` | Small scale, simplest. **Good answer here** |
| **SSE** | Server pushes updates over one HTTP connection | Many users, want instant updates |
| **WebSocket** | Two-way | Only if two-way is needed (not here) |
| **Webhook** | Server calls another **server's** URL | For **other systems**, not for browsers |

Webhooks are the wrong tool for a browser. Use them only if a client's backend wants a callback.

At 500 users, **polling with a small interval and back-off** (3s, then 5s, then 10s) is enough. Add SSE later.

**What the candidate said:** the AI service calls back the server through webhooks, then updates the user. Internal callbacks are fine, but "workers write straight to the database" is simpler than workers calling a webhook on the server.

### Cross Question 6: "Where does Redis fit? Cache or not?"

**What it really asks:** "Is the cache solving a real problem?"

**A strong answer:**
- At 1,000 uploads a day the **database handles everything**. A cache is **not needed on day one**. Say so.
- Where a cache helps later: **hot status reads** (many users refreshing), **rate limiting**, **short-lived upload sessions**. Pattern: **cache-aside** (read cache, else read database, then store), with a short TTL (a few seconds) for status.
- Do **not** write to Redis and Postgres in a "write-through" for status in this design. Two places to update means two places to get out of sync. If used, **invalidate on every task update** (delete the key) and let the next read refill.
- Redis can also be the **queue backend** (Laravel with Redis queues). Say it if the team uses it.

**What the candidate said:** write-through to Redis plus invalidation when AI services update status. This adds complexity the size does not need. Use cache only after the numbers ask for it.

### Cross Question 7: "Six months hot, older on demand."

**What it really asks:** "Do you know object lifecycle policies?"

**A strong answer:**
- Keep everything in **S3 Standard** for the first 6 months.
- A **lifecycle rule** moves objects older than 180 days to a cold class: **S3 Glacier Instant Retrieval** (milliseconds, cheaper) or **Glacier Flexible Retrieval** (minutes to hours, cheapest).
- Database: set `storage_tier = cold` (by a nightly job). **Keep the metadata and result summary in the database** so the user still sees the file in the list.
- Opening a cold file: UI shows "restoring, ready in about X". An API call starts the restore, status moves to `restoring`, then `hot` again for a few days.
- Results JSON is small. It can stay in the database or standard storage even when the media moves cold.
- Cost point: 360 GB hot is tiny. The policy matters at terabytes, but the rule is cheap to add now.

**What the candidate said:** S3 lifecycle with Glacier. Correct and brief.

### Cross Question 8: "How do you keep the system up? What are single points of failure?"

**What it really asks:** "Go through each box and say how it survives."

**A strong answer, box by box:**

| Part | Risk | Fix |
|---|---|---|
| API server | One server dies | **2 or more instances** behind a **load balancer**, health checks, auto scaling (containers or autoscaling group) |
| Database | Primary dies | **Managed Postgres** (RDS) with **Multi-AZ failover**. **Read replicas** for the dashboard reads. Backups with point-in-time restore |
| Queue | Down | **Managed queue** (SQS) is already replicated. Producers retry |
| Workers | Crash | **Stateless**, many copies, queue returns the job. **Autoscale on queue length** |
| AI service | Down or slow | Timeout, retry, circuit breaker, **partial results** (CQ4) |
| S3 | Rare outage | Very durable. Keep keys in DB. Cross-region copy only if required |

Autoscale **workers by queue depth**, not by CPU. Idle workers cost nothing when the queue is empty.

**What the candidate said:** autoscaling (EKS), indexing, read replica, multiple queue instances, worker health pings. Good coverage. Say "managed services remove half of these" to show judgment.

### Cross Question 9: "Two regions, India and the US. What goes wrong?"

**What it really asks:** "Do you understand latency and consistency across regions?"

**A strong answer:**
- **Why:** users near a region get lower latency, and some laws require data to **stay in a country** (data residency).
- **Easiest model: regional silos.** Each user belongs to a **home region**. Their files, results and metadata live only there. Two separate stacks, no cross-region database sync. A **global router** (DNS or a gateway) sends each user to their region.
- **If one global view is needed:** keep **one writer region** for users and metadata, with read replicas elsewhere, or use a **global database** (for example Aurora Global, DynamoDB global tables). That means **eventual consistency** and replication lag.
- **Files:** upload to the **nearest region's bucket** (the presigned URL points there). Cross-region replication only if needed.
- **AI services:** deploy them in each region next to the data. Moving big media across regions is slow and costly.
- **Static front end:** **CDN** worldwide.
- **Cost of sync:** conflicts, ordering and double the operations. So **avoid syncing unless a requirement forces it.**

**What the candidate said:** replication, eventual consistency, edge servers, CDN, "I have not done this". Correct ideas. Missing the simple **home-region silo** answer, which is the one most teams use.

### Cross Question 10: "If you built this for real, what tools and steps? How do you use AI coding agents?"

**What it really asks:** "Can you turn a design into a plan, and do you use AI tools with discipline?"

**A strong answer:**
1. **Plan before code.** Turn requirements into a short written **spec**: scope, data model, API, phases.
2. **Phases:** (1) upload and storage, (2) one model end to end with the queue, (3) all three models in parallel, (4) failures and retries, (5) dashboard polish, (6) cold storage and scale.
3. **Stack with reasons:** a single backend (the candidate: Next.js full stack) for the dashboard and API, Python workers for the AI calls (the model code is usually Python), managed Postgres, managed queue, S3.
4. **AI agent workflow:** give the agent the spec and **one phase at a time**, ask it to propose a plan first, review the plan, then let it write code with **tests**. Keep each task small enough to **review the diff**. Commit after every working step. Ask the agent to **question you** about gaps before coding (the candidate's "grill me" step).
5. **Guardrails:** you own architecture and review. The agent writes boilerplate, tests and UI. Run tests and lint in CI. Never paste secrets into prompts.
6. **Mock the three AI services first** (a small fake that sleeps and sometimes fails). It lets you test retries and partial results without real models.

**What the candidate said:** start with AI to restate the problem, list requirements, pick the database, then two repos (Next.js, Python for AI services), and a spec-driven flow in phases with a questioning step. Very good answer. Add "review every diff and write tests with the agent" to finish.

---

## Behavioural and process notes

- The interviewers said at the start: **be exhaustive, ask questions, drive the session.** The candidate did ask what "mock" means, the scale, and what the UI part meant. Keep that habit.
- Interviewers prompted twice to **stop and show the design**, then asked questions. Pause at a good point and walk through the diagram.
- Introductions were short. Say team size and stack in one breath, then stop.

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| Kafka chosen for 500 users | Compute the load first (about 3,000 jobs a day). Then pick a managed queue and say when you would upgrade |
| Chain of three services | Fan out in parallel. Derive file status from three task rows. Support partial results |
| Presigned URL "pre-made by a cron" | They are created per request, short lived, scoped to one key |
| Webhooks for the browser | Poll first, SSE later. Webhooks are for other servers |
| Redis write-through | Skip the cache at this scale. If added, cache-aside with short TTL and delete on update |
| Multi-region answer was "I have not done it" | Give the home-region silo design, then the global database option, then trade-offs |
| No numbers anywhere | One slide of math: users, uploads, rate, data size, 6-month hot size |

## Common mistakes

- Picking Kafka, Kubernetes or microservices before doing the arithmetic.
- Chaining independent tasks instead of running them in parallel.
- Letting big files pass through the web server.
- Storing a full S3 URL instead of the object key.
- No idempotency, so a retry or double-click does the work twice.
- Using webhooks to talk to a browser.
- One status field with no per-task detail, so a partial failure looks like all-or-nothing.
- Syncing two regions when two separate regional stacks would do.
- Retrying errors that can never succeed.

## Practice questions (cover the answers, say them aloud)

1. What are your functional and non-functional requirements?
2. How many jobs per day and how much data per 6 months?
3. Why does the file not go through your server, and how is that done?
4. Why a queue, and which one at this size? When would you use Kafka?
5. How do three models of different speed run, and how is file status computed?
6. List five failure modes and the fix for each.
7. How does the dashboard learn that analysis finished?
8. How do you keep old files cheap but findable?
9. Name the single points of failure and fix each.
10. How would you design for India and the US?
11. How would you build this with an AI coding agent?
