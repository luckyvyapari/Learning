# Backend Engineer: Full Five-Round Loop: Long Guide

Added: 2026-12-24. A five-round hiring loop for a **backend software engineer** role: two technical rounds, then three on-site rounds (multithreading, architecture, hiring manager).

Tags: node-backend-api, system-design, caching-queues-search, coding-dsa, behavioral-hr

Quick version for revision: [2026-12-24-backend-engineer-five-round-loop-quick.md](../quick/2026-12-24-backend-engineer-five-round-loop-quick.md)

**Any language:** the ideas work in Python, PHP, Node, Java or Go. Code is in Python. The original role used Java and Spring Boot, so the [last table](#the-same-ideas-in-your-language) shows the matching tool in each language.

**Source:** a public post that lists only the questions. There is no recording, so there is no "what the candidate said" part. The answers here are standard engineering practice, not the answers given in the interview.

---

## The five rounds

| Round | Focus | Questions |
|---|---|---|
| 1 | Coding + core backend | Balanced parentheses, Kafka internals and limits, SQL joins and performance, Redis internals |
| 2 | Coding + system fundamentals + profile | Rate limiter and its optimization, memory leaks and heap dumps, latency at low traffic, heavy load, SQL tuning, circuit breakers, resume |
| 3 (on-site) | Coding + multithreading | Concurrency, database design decisions, Strategy pattern for dynamic pricing |
| 4 (on-site) | Architecture | HTTP status codes, design a video platform |
| 5 (on-site) | Hiring manager | Why change, past projects, unclear requirements, team disagreement |

**Pattern to notice:** coding is only part of rounds 1 to 3. Most questions ask "what happens in production, and how do you find it?"

---

## Round 1: Coding and core backend

### Cross Question 1: Check whether a parentheses sequence is balanced

**What it really asks:** Do you see that the last opened bracket must close first (a stack), and do you handle edge cases?

```python
def is_balanced(s: str) -> bool:
    closing = {"(": ")", "[": "]", "{": "}"}
    expected = []
    for c in s:
        if c in closing:
            expected.append(closing[c])
        elif c in ")]}":
            if not expected or expected.pop() != c:
                return False
    return not expected
```

- Time O(n), space O(n). Pushing the **expected closing** bracket keeps the check short.
- Edge cases: `""` is balanced, `")("` fails on the first character, `"(("` fails at the end.
- **Follow-up:** only one bracket type? Use a counter: O(1) space. Fail if it goes below 0, or is not 0 at the end.

### Cross Question 2: Kafka under the hood: what can a consumer do, and what can it not do?

**What it really asks:** Do you know partitions, offsets and groups, not just "Kafka is a queue"?

**How it works:** a topic is split into **partitions**. Each partition is an append-only log on disk, copied to follower brokers. Consumers **pull** and remember their place with an **offset**. In a consumer group, each partition goes to one consumer.

| A consumer can | A consumer cannot |
|---|---|
| Read at its own speed (pull) | Share one partition with another member of the same classic group |
| Replay old data by moving the offset | Get ordering across partitions, only inside one |
| Read the same topic as other groups, independently | Usefully scale past the partition count: extra consumers sit idle |
| Commit offsets by hand, after the work is done | Delete or acknowledge one single message: it commits a position |

**Limits to say aloud:**
- **Duplicates:** default practice is at-least-once. Commit after processing, and make the handler **idempotent**. Exactly-once covers Kafka-to-Kafka work, not your database or an email.
- **Rebalance:** when members join or leave, partitions move. If processing takes longer than `max.poll.interval.ms`, the consumer is removed from the group. Fix: smaller `max.poll.records`, or faster handling.
- **Poison message:** one bad record blocks its partition. Retry a few times, then send it to a dead-letter topic.
- **Hot partition:** a skewed key overloads one consumer.
- Watch **consumer lag** as the main health number.

### Cross Question 3: Compare SQL join types and their performance

**Logical joins (what rows you get):**

| Join | Returns |
|---|---|
| `INNER` | Only matching rows |
| `LEFT` / `RIGHT` | All rows of one side, `NULL` where there is no match |
| `FULL OUTER` | All rows of both sides (MySQL does not have it) |
| `CROSS` | Every combination: rows x rows |

**Physical joins (how the database does it). This is the performance part:**

| Algorithm | Good when | Rough cost |
|---|---|---|
| Nested loop | Small outer side, **index** on the inner join column | outer rows x index lookup |
| Hash join | Large inputs, equality join, no useful index | read both sides once, needs memory |
| Merge join | Both sides already sorted on the join key | read both sides once |

**A strong answer:** "The join keyword decides the result. The **optimizer** picks the algorithm from indexes and statistics. So I index the join columns, filter early, and read the plan with `EXPLAIN`."

**Trap:** a `WHERE` condition on the right table of a `LEFT JOIN` silently turns it into an inner join. Put that condition in `ON`.

### Cross Question 4: Redis internal architecture

- **In memory**, with one main thread that runs commands one at a time through an **event loop** (epoll). So each command is atomic and needs no locks. Newer versions can use extra threads for network I/O, but commands still run on the main thread.
- **Why fast:** RAM, no lock fighting, compact data structures (hash table, skip list for sorted sets, listpack for small collections).
- **Weak point:** one slow command (`KEYS *`, a big `DEL`, a long Lua script) blocks everybody. Use `SCAN` and `UNLINK`.
- **Persistence:** **RDB** = snapshots, small and quick to load, can lose minutes. **AOF** = log of writes, with `everysec` loses about 1 second. Many teams use both.
- **Expiry and eviction:** expired keys are removed on access and by a background sample. At `maxmemory`, the policy decides (for example `allkeys-lru`).
- **Scale:** replicas for reads, Sentinel for failover, Cluster for sharding over **16,384 hash slots**. Replication is asynchronous, so a failover can lose the last writes.

---

## Round 2: Coding, system fundamentals and profile

### Cross Question 5: Build a rate limiter, then make it more efficient

**Step 1, sliding-window log:** keep the timestamps for each user, drop old ones, count. Exact, but memory grows with the number of requests.

**Step 2, token bucket:** store two numbers per user. O(1) time and memory, allows a small burst.

```python
import threading, time

class TokenBucket:
    def __init__(self, capacity, refill_per_second, clock=time.monotonic):
        self.capacity = capacity
        self.refill = refill_per_second
        self.clock = clock
        self.tokens = capacity
        self.last = clock()
        self.lock = threading.Lock()

    def try_acquire(self) -> bool:
        with self.lock:
            now = self.clock()
            self.tokens = min(self.capacity, self.tokens + (now - self.last) * self.refill)
            self.last = now
            if self.tokens < 1:
                return False
            self.tokens -= 1
            return True

class RateLimiter:
    def __init__(self, capacity=10, refill_per_second=5):
        self.args = (capacity, refill_per_second)
        self.buckets = {}
        self.lock = threading.Lock()

    def allow(self, user_id) -> bool:
        with self.lock:   # short: only finds or creates the bucket
            bucket = self.buckets.get(user_id)
            if bucket is None:
                bucket = self.buckets[user_id] = TokenBucket(*self.args)
        return bucket.try_acquire()
```

**Say these improvements:**
- The counting lock is **per user**. The shared lock is held only to find the bucket.
- Use a **monotonic** clock: the wall clock can jump. Passing the clock in also makes it easy to test.
- The map grows forever. **Evict idle users** (a cache with a time limit). Otherwise the limiter itself is a memory leak, which is the next question.
- Many servers: keep the state in **Redis** and do check-and-update in one **Lua script**, so it is atomic. Return `429` with `Retry-After`.
- Decide what happens when Redis is down: fail open (allow) or fail closed (block).

Deeper version with many windows per user: [multi-window rate limiter guide](../../2026-05-20-machine-coding-extension-multi-window-rate-limiter/long/2026-05-20-machine-coding-extension-multi-window-rate-limiter-long.md).

### Cross Question 6: How do you find a memory leak, and when do you take a heap dump?

**A leak** in a garbage-collected language means objects you no longer need are still **referenced**, so they cannot be removed. A **heap dump** (or snapshot) is a picture of all objects in memory and who holds them.

**Sign:** the memory level **after garbage collection** keeps rising. A saw-tooth that returns to the same floor is normal.

**When to capture:**
1. One dump soon after warm-up (the baseline).
2. One or two later, when the floor has clearly grown. **Compare** them.
3. Automatically at an out-of-memory crash, if your runtime supports it.

**Warning:** a dump usually **pauses the application**, and the file can be as big as the live heap. Take the instance out of the load balancer first. The file contains user data and secrets, so store it safely.

| Language | How to look |
|---|---|
| Java | `jcmd <pid> GC.heap_dump app.hprof`, `-XX:+HeapDumpOnOutOfMemoryError`, open in Eclipse MAT |
| Node | `node --inspect` or `v8.writeHeapSnapshot()`, compare in Chrome DevTools |
| Python | `tracemalloc` snapshots and `compare_to`, `objgraph` |
| Go | `pprof` heap profile |
| PHP | Normal requests free memory at the end. Leaks matter in **queue workers** and Octane: log `memory_get_usage()`, restart workers with `--max-jobs` |

**Usual causes:** global maps and caches without a limit, listeners never removed, unclosed connections, data kept per thread or per request.

**If the heap is flat but the process grows:** look outside the heap (native libraries, buffers, threads).

**A strong answer:** "First I prove it is a leak: memory after garbage collection keeps growing. I take one instance out of traffic, capture a baseline and a later dump, compare which type grew, and follow the references to the owner. Then I fix it, repeat the load test, and add an alert."

### Cross Question 7: A service gets very little traffic but is slow. Why?

**What it really asks:** Can you debug without blaming load? Low traffic **removes** load as a cause and points to **cold** things and **waiting**.

| Suspect | How to check | Fix |
|---|---|---|
| Cold start, scale to zero, runtime not warm | First request slow, next ones fast | Minimum 1 instance, warm-up requests |
| Idle connections closed, so new TCP/TLS/DB handshakes | Trace shows time in "connect" | Keep-alive, minimum idle connections in the pool |
| Cache expired between requests | Low hit rate | Longer TTL, background refresh |
| Slow query or missing index | Slow query log, `EXPLAIN` | Index, fix the query |
| Slow downstream service or DNS | Trace spans | Timeout, cache, parallel calls |
| Lock wait or long GC pause | Thread dump, GC log | Shorter transactions, tune the heap |
| CPU throttling from a low container limit | Throttled-time metric | Raise the CPU limit |

**A strong answer:** "First I check whether every request is slow, or only the first after a quiet time. Then I open one distributed trace and see where the time goes. I do not guess." With little traffic, percentiles come from few samples, so read single traces.

### Cross Question 8: How do you handle heavy load?

Say it in this order: **protect, then scale**.
1. **Throttle** at the gateway: limits per client, `429` with `Retry-After`.
2. **Shed load:** bounded queues. Reject early instead of letting everything become slow. Drop less important work first.
3. **Cache** hot reads (CDN, Redis).
4. **Move slow work to a queue** and answer `202 Accepted`.
5. **Scale out** stateless instances. Scale on requests or queue length, not only CPU.
6. **Fix the database,** the usual real limit: pooling, indexes, read replicas, then sharding.

**Trap:** adding app instances can make it worse, because each one opens more database connections.

### Cross Question 9: How do you tune a slow SQL query?

1. Find it: slow query log or `pg_stat_statements`. Sort by **total time**, not by the single slowest.
2. Read the plan: `EXPLAIN ANALYZE`. Look for full scans on big tables and for estimated rows far from actual rows.
3. Fix, cheapest first:
   - Composite index with **equality columns first, then the range or sort column**.
   - Do not wrap the column in a function. Use `created_at >= '2026-01-01'`, not `YEAR(created_at) = 2026`.
   - Select only the columns you need. A covering index can then avoid the table.
   - Replace `OFFSET 100000` with keyset pagination (`WHERE id > ? ORDER BY id LIMIT 50`).
   - Remove **N+1** queries: load the related rows in one query (`with()` in Laravel, `selectinload` in SQLAlchemy, `JOIN FETCH` in JPA).
   - Refresh statistics.
4. Measure again. Remember that every index makes writes slower.

More: [all database and SQL questions](../../by-topic/databases-sql.md).

### Cross Question 10: How does a circuit breaker contain a cascading failure?

**The problem:** service B is slow. Threads in A wait for B, A's pool fills up, A stops answering, and then A's callers fail too.

**The breaker has three states:**
- **Closed:** calls pass, failures are counted.
- **Open:** too many failures, so calls fail **at once** without touching B.
- **Half-open:** after a wait, a few test calls. Success closes it, failure opens it again.

```python
import time

class CircuitOpen(Exception):
    pass

class CircuitBreaker:
    def __init__(self, max_failures=5, wait_seconds=30, clock=time.monotonic):
        self.max_failures, self.wait, self.clock = max_failures, wait_seconds, clock
        self.failures = 0
        self.opened_at = None          # None means closed

    def call(self, fn, *args):
        if self.opened_at is not None and self.clock() - self.opened_at < self.wait:
            raise CircuitOpen()        # fail fast, do not touch the service
        try:
            result = fn(*args)         # closed, or a half-open test call
        except Exception:
            self.failures += 1
            if self.opened_at is not None or self.failures >= self.max_failures:
                self.opened_at = self.clock()
            raise
        self.failures, self.opened_at = 0, None
        return result
```

- This sketch is for one thread. In production use a library: Resilience4j (Java), opossum (Node), pybreaker (Python).
- **A breaker is not enough alone.** Use it with a **timeout** (most important), a **bulkhead** (separate pool per dependency), and retries with backoff and jitter. Retries without limits make the outage worse.
- Count slow calls as failures too, and do not count `4xx` errors.
- The fallback must be honest: an old price may be fine to show, but not to charge.

More, with a breaker from scratch: [system design notes, section 16](../../../system-design/01-fundamentals-and-scalability.md#16-circuit-breakers--resilience).

### Cross Question 11: Walk me through your resume and experience

**What it really asks:** Can you explain your work clearly, and is it really yours?

**A strong answer (example, use your own facts):**
> "I am a backend engineer with [X] years of experience, mostly in [stack]. Two projects matter most for this role. First, [project]: I owned [part], and response time went from [before] to [after] because I [action]. Second, [project]: I built [part], which now handles [number] per day. I want this role because the next problems I want are [scale or domain], and that is what your team does."

**Prepare for each project:** your own part, the hardest bug, one decision you would change, numbers before and after. Do not list a technology you cannot discuss for five minutes.

---

## Round 3 (on-site): Coding and multithreading

### Cross Question 12: Concurrency and multithreading

**Concurrency** = many tasks in progress. **Parallelism** = many tasks running at the same instant on different cores.

**Three problems to name first:**
- **Atomicity:** `count = count + 1` is read, add, write. Two threads can lose an update.
- **Visibility:** one thread may not see another thread's write yet.
- **Ordering:** the compiler or CPU can reorder instructions.

| Tool | Use for |
|---|---|
| Lock / mutex | One thread at a time in a critical section |
| Atomic counter | Simple counts without a lock |
| Thread-safe queue | Passing work between threads. Often the **safest** design: share by messages |
| Thread pool | Reuse threads and limit how many run |
| Semaphore | At most N at once, for example 10 calls to one API |
| Async / event loop | Very many waiting I/O tasks on few threads |

**How to choose:** I/O work (network, database) gains from async or many threads. CPU work needs real cores: threads in Java or Go, processes in standard Python (the GIL), worker threads in Node.

**Points that impress:**
- Give every pool a **bounded queue**. An unbounded queue hides overload until memory ends.
- **Deadlock:** two threads take two locks in opposite order. Fix: always the same lock order, or a lock timeout. Find it with a thread dump.
- "Check, then act" is a race even on a thread-safe map. Use one atomic operation.
- Locks work inside **one process**. Across servers use a database constraint, a row lock (`SELECT ... FOR UPDATE`) or an atomic `UPDATE stock SET qty = qty - 1 WHERE id = ? AND qty > 0`.

**Common coding task, a bounded blocking queue:**

```python
import threading
from collections import deque

class BoundedQueue:
    def __init__(self, capacity):
        self.items, self.capacity = deque(), capacity
        self.cond = threading.Condition()

    def put(self, item):
        with self.cond:
            while len(self.items) == self.capacity:
                self.cond.wait()
            self.items.append(item)
            self.cond.notify_all()

    def take(self):
        with self.cond:
            while not self.items:
                self.cond.wait()
            item = self.items.popleft()
            self.cond.notify_all()
            return item
```

Use `while`, not `if`: a thread can wake up when the condition is still false. In real code use the ready one (`queue.Queue(maxsize=n)`).

**If they ask about Java:** `volatile` gives visibility but not atomic `count++` (use `AtomicInteger`). `synchronized` gives both. `ReentrantLock` adds `tryLock` and timeouts. `ConcurrentHashMap` has atomic `merge` and `computeIfAbsent`. `Executors.newFixedThreadPool` has an unbounded queue. Virtual threads (Java 21+) help I/O work, not CPU work.

### Cross Question 13: Why did you design the database this way?

**What it really asks:** Did you choose, or did you copy? Give **need, options, choice, cost**.

> "Orders need transactions and joins, so I took PostgreSQL. The main read is 'latest orders of one customer', so I indexed `(customer_id, created_at)`. I copied the price into the order line on purpose, because an old order must not change when the price changes. The cost is some repeated data."

Be ready for: SQL or NoSQL, normalize or denormalize, primary key type (random UUIDs make indexes larger and inserts slower, UUIDv7 is time-ordered), which constraints live in the database, and what breaks at 10 times the data.

### Cross Question 14: Use the Strategy pattern for dynamic pricing

**Idea:** each pricing rule is its own class behind one interface. Add a rule without editing the old ones (open/closed principle).

```python
from decimal import Decimal, ROUND_HALF_UP
from typing import Protocol

class PricingStrategy(Protocol):
    def price(self, base: Decimal, ctx: dict) -> Decimal: ...

class RegularPricing:
    def price(self, base, ctx):
        return base

class SurgePricing:
    def price(self, base, ctx):
        return (base * ctx["demand_factor"]).quantize(Decimal("0.01"), ROUND_HALF_UP)

STRATEGIES: dict[str, PricingStrategy] = {
    "regular": RegularPricing(),
    "surge": SurgePricing(),
}

def get_price(kind: str, base: Decimal, ctx: dict) -> Decimal:
    if kind not in STRATEGIES:
        raise ValueError(f"No pricing strategy: {kind}")
    return STRATEGIES[kind].price(base, ctx)
```

- Money is a **decimal** type (or whole cents), never a float.
- In Spring, Laravel or NestJS, the dependency injection container can collect all strategies for you.
- **Follow-up, several rules together** (surge, then member discount, then a cap)? Apply an **ordered list** of rules. The order changes the result, so make it explicit.
- Save the final price and the rule used with the order, for audits.
- **When not to use it:** two fixed rules that never change. An `if` is fine.

---

## Round 4 (on-site): Architecture

### Cross Question 15: Which HTTP status codes do you use?

| Group | Codes to know |
|---|---|
| **2xx success** | `200` OK, `201` Created (with `Location`), `202` Accepted (work continues later), `204` No Content |
| **4xx client's fault** | `400` bad request, `401` not logged in, `403` logged in but not allowed, `404` not found, `409` conflict, `422` valid format but fails a rule, `429` too many requests |
| **5xx server's fault** | `500` unexpected error, `502` bad answer from upstream, `503` overloaded or down, `504` upstream timeout |

**What matters:** the code tells the client **whether to retry**. Do not repeat most `4xx` unchanged (`429` after waiting is the exception). `502`, `503`, `504` can be retried with backoff if the call is **idempotent**. Never return `200` with an error inside. Map exceptions to codes in **one place** (a global exception handler), not in every controller.

### Main design: a video platform (ingestion, storage, retrieval)

**Ask first:** maximum video size, uploads per day, live or on-demand only, which regions, how soon after upload must it play?

**Example numbers:** 100,000 uploads a day x 500 MB = **50 TB a day** of originals. Reads are far more than writes. So: cheap object storage and a strong CDN.

```
UPLOAD   client -> API (create video, status=UPLOADING) -> pre-signed URLs
         client -> object storage (parts, resumable)
PROCESS  upload complete -> queue -> workers: check, split, transcode
         (240p..1080p), thumbnails -> object storage -> status=READY
WATCH    client -> API (metadata + signed manifest URL) -> CDN -> object storage
```

**1. Ingestion**
- The video goes **directly to object storage** with pre-signed multipart URLs, not through your API server. A failed part is retried alone.
- "Upload complete" puts a message on a queue. Workers scale on queue length.
- Split the video into segments and transcode them **in parallel**. Make jobs idempotent (key = video + segment + quality), because messages can repeat. Failures go to a dead-letter queue.

**2. Storage**
- Video files: object storage. Move old, rarely watched files to a cheaper class.
- Metadata (owner, title, status, visibility): a relational database.
- Search: a search index filled from events. View counts: event stream plus batch updates, not one `UPDATE` per view.

**3. Retrieval**
- **Adaptive streaming (HLS or DASH):** short segments in several qualities, and the player switches with the network speed.
- The **CDN** serves nearly all bytes. Segments never change, so cache them for a long time.
- Private videos: short-lived signed URLs or cookies.

**Trade-offs to offer:**
- Transcode all qualities at once (fast playback, more cost), or only the common ones and the rest on demand.
- Newly uploaded video: publish the low quality first, so it plays sooner.
- The metadata may be a few seconds old. That is fine for view counts, not for "make private".

**Failures:** a worker dies (the message comes back), an upload is abandoned (lifecycle rule deletes the parts), the CDN misses on a viral video (origin shield).

A related design: [media analysis pipeline](../../2026-07-13-system-design-media-analysis/long/2026-07-13-system-design-media-analysis-long.md).

---

## Round 5 (on-site): Hiring manager

The sample answers below are **invented examples** that show the shape. Replace every fact with your own true story, because the manager will ask for details.

### Cross Question 16: Why do you want to change jobs?

**What it really asks:** Will you stay, and are you running away from something?

**Sample answer:**
> "I have learned a lot in my current role, mainly how to run a service in production from start to end. The product is now stable, and most of my work is small changes. I want harder problems of scale, and a team where I can own a service and also learn from stronger engineers. This role has both, which is why I applied."

**Why it works:** it is about where you go **to**. One honest line about the present, no complaints, then a link to this job. If you were laid off, say so in one calm sentence and move on.

### Cross Question 17: What are the highlights of your earlier projects?

**What it really asks:** What was *your* part, and did it matter?

**Sample answer:**
> "Our order report took 30 seconds, and support used it all day. I owned the fix. I read the query plan and found a full scan and an N+1 query. I added a composite index, loaded related rows in one query and cached the daily totals. It went down to under 2 seconds. The hard decision was the cache: we accepted totals up to five minutes old, and I agreed that with the support lead first. I learned to measure before I change anything."

**Shape:** problem, my part, action, number, trade-off, lesson. Say "I" for your work and "we" for the team's.

### Cross Question 18: How do you handle unclear requirements?

**What it really asks:** Do you freeze, guess silently, or make it clear?

**Method:** ask for the **goal**, write down assumptions, build the smallest version early, prefer decisions that are easy to undo.

**Sample answer:**
> "I was asked to 'add export' to a dashboard, with no more detail. I asked two users what they do with the file. They needed a weekly list for finance, not a full export. I wrote a half-page note with my assumptions: CSV only, last 7 days, these six columns. The product manager confirmed it the same day. I shipped that in two days, and we added a date filter later because users asked for it. Asking about the goal saved us from building a big export tool nobody needed."

### Cross Question 19: Tell me about a disagreement in your team

**What it really asks:** Can you disagree with respect, and support a decision that is not yours?

**Sample answer (STAR):**
> "**Situation:** a colleague wanted to split our application into microservices, and I thought it was too early. **Task:** we had to agree before the next quarter's plan. **Action:** I first asked what problem they wanted to solve. It was slow deploys, which was a real problem. I repeated their point back to be sure I had it right. Then we wrote both options on one page with cost and risk, and agreed to test one thing: move only the notification part out and measure. **Result:** that part deployed faster, but running it took more work than we expected. We kept that one service and left the rest together. Their point about deploys was right, so we also fixed the build pipeline. We still review each other's designs."

**Why it works:** you listened, you agreed on **how to decide**, nobody is the villain, and you admit where the other person was right. Avoid "we never disagree".

---

## The same ideas in your language

| Idea | Java | Python | PHP | Node |
|---|---|---|---|---|
| Web framework | Spring Boot | FastAPI, Django | Laravel | Express, NestJS |
| Many I/O tasks | Virtual threads, `CompletableFuture` | `asyncio` | Queue workers, Octane | Event loop, `Promise.all` |
| CPU-heavy work | Thread pool | `multiprocessing` | Queue workers | Worker threads |
| Circuit breaker | Resilience4j | pybreaker | Ganesha | opossum |
| Exact money | `BigDecimal` | `Decimal` | whole cents, BCMath | whole cents, decimal.js |
| Avoid N+1 | `JOIN FETCH` | `selectinload` | `with()` | ORM include or DataLoader |

---

## Common Mistakes

- Saying "exactly-once" for Kafka without naming the limits.
- Comparing joins only by result, and not mentioning indexes or the plan.
- Calling Redis "single-threaded" and not knowing what a slow command does.
- A rate limiter whose map never forgets a user.
- Taking a heap dump on a live instance without saying that it pauses.
- Answering "add servers" for a service with almost no traffic.
- A circuit breaker without a timeout.
- Thinking `count++` is safe between threads.
- Sending video bytes through the application server.
- Behavioral answers with no real example.
