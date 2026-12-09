# Lead Engineer: Project Deep Dive and Backend Fundamentals: Long Guide

Interview date: 2026-06-09. A 35-minute evening round for a **lead engineer** role. The interviewer first asked for the **most technically challenging project**, then moved to **serverless, databases, scaling and CAP**. The first half is a project story. The second half is fundamentals where the candidate lost marks.

Tags: databases-sql, system-design, node-backend-api

Quick version for revision: [2026-06-09-lead-engineer-backend-fundamentals-quick.md](../quick/2026-06-09-lead-engineer-backend-fundamentals-quick.md)

How to read this guide: every question has **What it really asks** (easy words), **A strong answer** (technical), and **What the candidate said / what to add**.

Related guide with the same project in more depth: [2026-07-16-system-design-alert-system](../../2026-07-16-system-design-alert-system/long/2026-07-16-system-design-alert-system-long.md).

---

## Words you need

| Word | Easy meaning |
|---|---|
| **Lambda (serverless)** | Upload a function, the cloud runs it when called and bills per run |
| **Cold start** | The first call after idle is slow while a new copy starts |
| **Concurrency (Lambda)** | How many copies of the function run at the same moment |
| **Replica / standby** | A second database that copies the first one |
| **Failover** | Switching to the copy when the main database dies |
| **Partitioning** | Cutting one big table into pieces (usually inside the same database server) |
| **Sharding** | Spreading pieces of the data across **different servers**, chosen by a key |
| **CAP theorem** | When the network splits, a system must choose consistency or availability |
| **ACID / BASE** | Strict transaction rules (SQL) / relaxed rules that settle later (many NoSQL) |

---

## Part 1: The project story

### Main Question: "Tell me the most interesting or technically challenging thing you built."

**What it really asks:** "Pick one thing and show your depth: the problem, the choices, the trouble, the fix."

**A strong answer, in 2 minutes (then the interviewer digs):**
1. **Problem in one line.** "Traders needed alerts about stock buzz and sentiment, refreshed every 15 minutes."
2. **Constraints with numbers.** 70 to 100 stocks, 80+ client companies, results in a few seconds, correct time windows.
3. **Design in one breath.** Browser -> backend -> Lambda -> Elasticsearch and a price API -> Redis cache.
4. **Trouble and numbers.** "Timeouts at 30 seconds. Pagination in three buckets plus a better Elasticsearch aggregation brought it to 10 seconds. Redis with a 15-minute time to live made repeat requests fast."
5. **What I would change next.**

The candidate did this well in his first answer, including **before and after numbers (30 s to 10 s)**. That is the right style. Keep it.

### Cross Question 1: "How do you decide which alerts to send to which user?"

**What it really asks:** "Is this an alert system that pushes, or a page that shows? How do alerts reach each user?" The interviewer asked this four times in different words, because the first answers did not land.

**The real design (what the candidate meant):**
- **Default alerts** are the **same for everyone**. They are computed once every 15 minutes and cached. No per-user storage.
- The dashboard **polls**: every 15 minutes (or on page open) the browser calls the API, which reads the cache.
- **User-specific alerts** (portfolios, custom thresholds) are computed **when the user calls the API**. The server reads the user from the **JWT**, loads their saved configuration, and **filters** the stored general alerts.
- A pre-market **email** at 8:30 was being added.
- It **advises only**. It does not trade.

**A strong answer, said in clear words:**
> "There are two kinds. General alerts are computed once per run and shared, so I do not store them per user. Personal alerts are not stored either: when a user opens the dashboard, the API reads their saved rules and filters the shared set. So the cost does not grow with the number of users, only with the number of stocks."

**What to add so the interviewer is satisfied:**
- Say **why not store per user**: 80 clients x many users x 70 stocks x 96 runs a day is a lot of rows for the same information.
- Say the **weakness**: polling is delayed up to 15 minutes and wastes calls. Improvements: send an **ETag** (`304 Not Modified` if nothing changed), use **Server-Sent Events** for pushes, or send the **pre-market email through a queue**.
- If the interviewer wants "notify me when X happens", describe the **rules table evaluated on each data update** (see the other guide).

**What the candidate said:** "The default alerts are common, we just throw them; the user API pulls and also handles user-specific ones using the JWT." Correct but repeated three times in different words. Lead with the two-kinds summary on the first try.

---

## Part 2: Fundamentals

### Cross Question 2: "What are the drawbacks of Lambda?"

**What it really asks:** "Do you know where serverless hurts?"

**A strong answer, as a list:**
- **Time limit:** a run stops at **15 minutes**. No long jobs.
- **Cold starts:** first call after idle is slow (hundreds of milliseconds to seconds, longer with big packages or some runtimes).
- **Stateless:** nothing remembered between calls. State goes in a database, cache or S3. (The candidate said this.)
- **Database connections:** many copies open many connections and can exhaust the database. Fix: a connection proxy (RDS Proxy).
- **Cost:** cheap when spiky, **expensive when busy all day**. At steady high load containers cost less.
- **Limits:** payload size (about 6 MB for a direct call), temporary disk space, account concurrency limit.
- **Debugging and local testing** are harder. **Vendor lock-in** to one cloud.
- **No long-lived connections** (WebSockets need extra services).
- **Scheduled work:** Lambda can run on a schedule (EventBridge), so "cron needs a VM" is **not quite right**. A cron that runs longer than 15 minutes or needs state is the problem.

**What the candidate said:** long tasks, stateless, "a cron should be a separate virtual machine". The first two are right. The cron statement is wrong. Lambda can run on a schedule. The limit is the 15 minutes and the state.

### Cross Question 3: "What is a cold start? How do you avoid it?"

**What it really asks:** "Know the cause and the proper fix."

**A strong answer:**
- **Cause:** when no copy of the function is ready, the cloud must **start a new execution environment**, load your code and libraries, and run your start-up code. After a call, the environment stays for a while (the time is **not fixed**, it varies from minutes up to hours) and is reused. Then it is removed.
- **Not "15 minutes".** The candidate said it shuts down after about 15 minutes. That mixes it up with the maximum run time.
- **Fixes, best first:**
  1. **Provisioned concurrency:** pay to keep N environments always ready.
  2. **Smaller packages**, load only what you need, avoid heavy start-up work, pick a fast runtime.
  3. **Keep-warm ping** on a schedule: cheap, but it only keeps **one** environment warm. A burst of users still hits cold ones.
  4. **Serve from cache or database** so the user path does not need a cold function.
  5. Move the hot path to **containers**.
- **Pay-as-you-go point (the interviewer's follow-up):** a ping every few minutes costs almost nothing, so you do not lose the cost benefit. Provisioned concurrency does cost money while idle.

**What the candidate said:** the ping solution, called "hacky". Honest, and correct as a first answer. Add provisioned concurrency.

### Cross Question 4: "Do you know concurrency in Lambda?"

**What it really asks:** "Do you know how Lambda scales?"

**A strong answer:**
- **Concurrency = the number of function copies running at the same time.** One request at a time per copy.
- If 100 requests arrive together, Lambda starts up to 100 copies (each may be a cold start).
- There is an **account limit** (a regional default, raisable by request).
- **Reserved concurrency:** sets aside a number for one function. It **guarantees** capacity and also **caps** it, so one noisy function cannot eat the whole account, and a function cannot overwhelm a database behind it.
- **Provisioned concurrency:** keeps copies **pre-started** (removes cold starts). Costs while idle.
- Needed capacity estimate: **requests per second x average duration in seconds**. Example: 50 requests a second x 0.5 s = **25 concurrent**.
- If limits are hit, calls are **throttled** and retried.

**What the candidate said:** "I understand concurrency but not in terms of Lambda." This is a gap. The formula and the two types above are enough for a good answer.

### Cross Question 5: "How do you choose between MySQL (SQL) and NoSQL? What are the side effects?"

**What it really asks:** "Choose by access pattern and consistency needs, not by slogans."

**A strong answer:**

| Question | SQL (Postgres, MySQL) | NoSQL (document or key-value) |
|---|---|---|
| Data shape | Related tables, known columns | Flexible documents, changing shape |
| Relationships and joins | **Strong** | Weak. Duplicate (denormalize) or embed instead |
| Transactions across rows | **Strong (ACID)** | Limited or per document (some now support more) |
| Scale | Scale up first. Reads with replicas. Writes need sharding (hard) | Built to **spread by key** across many servers |
| Access pattern | Many different queries (reports, filters) | Known patterns, mostly lookups by key |
| Fit | Money, orders, users, anything with rules | Logs, events, catalogs, sessions, huge writes |

- **"Structured vs unstructured" is a weak answer.** Postgres stores JSON too. MongoDB can enforce a schema. Decide on **queries, transactions and scale**.
- **Side effects of NoSQL:** no joins means **duplicated data** to keep in step. Weaker guarantees (eventual consistency in some setups). Harder ad-hoc queries.
- **Side effects of SQL:** horizontal write scaling is hard. Schema changes need migrations.
- **Default advice:** start with Postgres. Add NoSQL when a specific need appears (very high write rate, key-based access, flexible documents).

**What the candidate said:** structured vs unstructured, horizontal scaling and joins across instances are hard in SQL, NoSQL has independent documents and scales easily. Right idea, but he stopped when asked how NoSQL scales ("not sure about joining"). The answer is: **it partitions data by a key across nodes, and avoids joins by storing related data together.**

### Cross Question 6: "Partitioning vs sharding."

**What it really asks:** "Do you know the real difference?"

**A strong answer:**
- **Partitioning:** split **one table** into smaller parts **by a rule** (by date range, by hash of id, by list of values). Usually **inside one database server**. Benefits: faster queries (the database scans only the needed part, called **partition pruning**), easier deleting of old data (drop a partition), smaller indexes.
- **Sharding:** split the data across **many database servers**. Each server (shard) holds a **subset of rows**, chosen by a **shard key** (for example user id or region). Benefit: **write and storage scale beyond one machine**.
- **Horizontal vs vertical:**
  - **Horizontal** = different **rows** in different places (this is what both partitioning and sharding usually mean).
  - **Vertical** = different **columns** in different places (rare).
- **Sharding costs:** choose the shard key carefully (a bad key makes one **hot shard**), cross-shard queries and joins are hard, transactions across shards are hard, re-sharding is painful.
- **Easy line:** "Partitioning splits a table. Sharding splits a database across servers."

**What the candidate said:** partitioning = splitting rows, sharding = "column wise", plus "you shard by user id or geography". This **mixes them up**: sharding is **not** column-wise. It is horizontal across servers. Say the one-line version above.

### Cross Question 7: "Design a failover database."

**What it really asks:** "How does the system keep working when the main database dies?"

**A strong answer:**
1. **Primary** handles writes. One or more **replicas** copy its changes.
2. **Two kinds of copy:**
   - **Standby for failover** (often in another availability zone). With **synchronous** replication, no committed write is lost. Slightly slower writes. (Managed example: RDS Multi-AZ.)
   - **Read replicas** (asynchronous). They serve reads and may be **a little behind** (replication lag). They can also be promoted, but may lose the last writes.
3. **Detect:** health checks every few seconds. A **monitor** (managed service, or Patroni with etcd for Postgres) decides the primary is dead.
4. **Promote:** the standby becomes the primary. The application endpoint **moves** (DNS name or proxy switches to the new primary). Applications **retry** failed connections.
5. **Avoid split brain:** make sure the **old primary cannot accept writes** when it returns (called **fencing**). Two primaries at once corrupts data.
6. **Numbers to quote:** **RPO** (how much data may be lost: zero with synchronous, some seconds with asynchronous) and **RTO** (how long the outage lasts: typically 30 to 120 seconds for managed failover).
7. **Test it:** run failover drills. A failover never tested is a guess.
8. After failover, **rebuild a new standby** so you are protected again.

**What the candidate said:** primary and replicas, writes to primary, reads from replicas, eventual consistency, a replica promoted if the primary fails. A good base. Missing: detection and promotion mechanics, synchronous vs asynchronous, split brain, RPO and RTO.

### Cross Question 8: "What is the CAP theorem? Where does MongoDB lie?"

**What it really asks:** "Can you state CAP precisely and apply it to a real database?"

**A strong answer:**
- **Consistency:** every read sees the latest write.
- **Availability:** every request to a working node gets an answer.
- **Partition tolerance:** the system keeps working when the network between nodes breaks.
- **What CAP says (precisely):** in a distributed system **partitions will happen**, so you cannot give up P. **When a partition happens**, you must choose: **stay consistent** (refuse some requests) or **stay available** (answer, maybe with stale data). When there is **no** partition, you can have both. It is **not** "you may pick any two of three at all times."
- **CP** (consistency over availability): refuse or wait during a partition. **AP** (availability over consistency): answer, reconcile later.
- **MongoDB:** by default it behaves as **CP**. A replica set has **one primary** taking writes. If the primary is cut off from the **majority** of nodes, it steps down and **writes stop** until a new primary is elected. Reads from secondaries can be stale depending on **read preference** and **read concern**, and writes depend on **write concern**. So it is **tunable**, but the default is CP, not AP.
- **Examples:** Cassandra and DynamoDB (default settings) lean **AP** with tunable consistency. Traditional single-primary Postgres leans **CP** (no writes if the primary is gone).
- **One more name worth knowing:** **PACELC** adds "else, when there is no partition, latency vs consistency".
- **ACID vs BASE:** ACID = Atomicity, Consistency, Isolation, Durability (strict, SQL). BASE = Basically Available, Soft state, Eventually consistent (relaxed, many NoSQL). The candidate mentioned both.

**What the candidate said:** the three letters, "any distributed system can have only two at a time", then said MongoDB is **AP** with eventual consistency and BASE. When asked **how** it is partitioned (replica set topology), he said he was not sure. Two errors: the "pick two" line, and the MongoDB placement (default CP). The follow-up answer is: a replica set has a primary and secondaries, writes go to the primary, elections need a majority.

---

## About the role (what the interviewer said)

- A **lead** role: you get a **requirement from the product manager**, **break it into technical specs**, **discuss with the team**, and **design the core architecture**, giving the rest to junior engineers.
- Prepare for: spec writing, task breakdown, delegation, code review, and the architecture of the central part.

## Behavioural notes

- The introduction was clear: years, stack, ownership, team of three.
- The candidate asked the interviewer to **repeat or define terms** (failover database, MongoDB's place in CAP). That is fine, and it buys time. Follow it with a **structured guess** instead of "not sure".
- The first half took 20 minutes and the fundamentals only 15, so the fundamentals were rushed. Keep the project story to 5 minutes.
- Every "I am not sure" ended the topic. Better: "I have not worked with that. I would reason like this..." and give an answer.

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| Repeating the same alert explanation | Open with "two kinds: general (shared) and personal (filtered)" |
| "Cron needs a VM, not Lambda" | Lambda can be scheduled. The limits are 15 minutes and no state |
| Cold start shutdown "after 15 minutes" | Idle time varies. 15 minutes is the maximum run time |
| "Not sure about Lambda concurrency" | Number of parallel copies. Reserved (guarantee and cap), provisioned (warm). Needed = rate x duration |
| Partitioning vs sharding | Partitioning splits a table. Sharding splits data across servers by a key. Both usually horizontal |
| SQL vs NoSQL as structured vs unstructured | Decide on queries, transactions and scale |
| MongoDB as AP | Default is CP. Tunable with read and write concerns |
| Failover without mechanics | Detect, promote, move the endpoint, fence the old primary. RPO and RTO |

## Common mistakes

- Defining CAP as "pick any two".
- Saying P is optional because users are in one region.
- Confusing sharding with column splitting.
- Choosing a database by "structured vs unstructured" only.
- A failover plan with no health checks, no fencing and no test.
- Believing a keep-warm ping fixes cold starts under load.
- Forgetting database connection limits when using Lambda.
- Ending a topic with "not sure" and no reasoning.

## Practice questions (cover the answers, say them aloud)

1. Tell your hardest project in five steps, with before and after numbers.
2. How do general and personal alerts reach users in your design?
3. Give five drawbacks of Lambda.
4. What causes a cold start, and name three ways to reduce it.
5. What is Lambda concurrency? Calculate it for 50 requests a second at 0.5 seconds each.
6. SQL or NoSQL for orders? For event logs? Why?
7. Partitioning vs sharding in two sentences.
8. Design a database failover. What are RPO and RTO?
9. State CAP exactly. Where does MongoDB sit by default?
10. How does a lead engineer turn a product request into tasks?
