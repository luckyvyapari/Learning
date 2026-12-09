# Machine-Coding Extension Round: Multi-Window Rate Limiter: Long Guide

Interview date: 2026-05-20. A 55-minute **machine-coding extension round** at a large payments company (engineering manager as interviewer) for a **lead engineer** role. Before the call, the candidate solved an online test: a **sliding-window rate limiter for one user and one limit**. In the call the problem was **extended**: **many users, many limits per user, all limits checked together**. Then came the scale questions: complexity, 100x growth, distributed design.

Tags: coding-dsa, javascript-typescript, node-backend-api, system-design

Quick version for revision: [2026-05-20-machine-coding-extension-multi-window-rate-limiter-quick.md](../quick/2026-05-20-machine-coding-extension-multi-window-rate-limiter-quick.md)

How to read this guide: every section has **What it really asks** (easy words), **A strong answer** (technical, with code), and **What the candidate said / what to add**.

---

## The task as given

> Implement a rate limiter that supports **multiple rate limits per user**, enforced together. A request is allowed **only if every limit passes** (AND, not OR).
> **Sliding window:** for a request at time `t` and window size `w` seconds, the window covers `[t - w + 1, t]` (both ends included). Count the user's earlier allowed requests inside it. If the count is already `max`, reject.
> Example for one user: **10 requests per 15 seconds** and **20 requests per 30 seconds** both apply.

**The interviewer's stated grading:** **extensibility**. How little code changes when a rule is added or the algorithm changes (SOLID: open for extension, closed for modification). Then **scale**.

Words you need:

| Word | Easy meaning |
|---|---|
| **Rate limiter** | Stops a user from sending too many requests in a time period |
| **Sliding window log** | Remember the timestamp of each recent request. Count those inside the moving window |
| **Fixed window** | Count per clock bucket (for example per minute). Cheap but allows bursts at the edge |
| **Token bucket** | A bucket refills at a steady rate. Each request takes a token. Allows small bursts |
| **TPS** | Transactions per second |
| **Amortized O(1)** | Occasionally slower, but the average cost per operation is constant |
| **Atomic** | Happens fully or not at all, with no other change in between |
| **SOLID / strategy pattern** | Design rules for code that can be extended without editing old code |

---

## Part 1: A strong solution to the extension

### Design (say this before typing)

1. A **rule** is `{ maxRequests, windowSeconds }`. A user has **a list of rules**.
2. **Per user, per rule, keep a queue of timestamps** (allowed requests only).
3. On a request `(userId, t)`:
   - For **each rule**: **evict** timestamps older than `t - w + 1` from the front, then check `queue.length < max`.
   - If **any** rule fails, **reject and record nothing**.
   - If **all** pass, **record `t` in every rule's queue** and allow.
4. **Why check all first, then record:** if you record while checking, a rejected request would still consume quota in the earlier rules (a **partial update bug**). The two-pass shape (check all, then commit all) keeps it correct.
5. Use a **queue with O(1) removal from the front** (a deque or a circular buffer), not an array with `shift()`.

### Code (JavaScript, extensible)

```js
// Strategy: one limiter per rule. Adding a new algorithm = a new class, no edits elsewhere.
class SlidingWindowRule {
  constructor(maxRequests, windowSeconds) {
    this.max = maxRequests;
    this.w = windowSeconds;
    this.q = [];        // timestamps of allowed requests (non-decreasing)
    this.head = 0;      // index of the oldest live timestamp (avoids O(n) shift)
  }
  _evict(t) {
    const start = t - this.w + 1;                  // window = [t-w+1, t]
    while (this.head < this.q.length && this.q[this.head] < start) this.head++;
    // occasionally compact so memory does not grow forever
    if (this.head > 1024 && this.head * 2 > this.q.length) {
      this.q = this.q.slice(this.head); this.head = 0;
    }
  }
  canAllow(t) { this._evict(t); return this.q.length - this.head < this.max; }
  record(t)   { this.q.push(t); }
}

class RateLimiter {
  constructor(ruleFactory) {           // how to build rules for a user
    this.ruleFactory = ruleFactory;    // (userId) => [Rule, Rule, ...]
    this.users = new Map();            // userId -> rules
  }
  allow(userId, t) {
    let rules = this.users.get(userId);
    if (!rules) { rules = this.ruleFactory(userId); this.users.set(userId, rules); }

    for (const r of rules) if (!r.canAllow(t)) return false;   // pass 1: check all
    for (const r of rules) r.record(t);                        // pass 2: commit all
    return true;
  }
}

// Usage: 10 per 15 s AND 20 per 30 s
const limiter = new RateLimiter(() => [
  new SlidingWindowRule(10, 15),
  new SlidingWindowRule(20, 30),
]);
limiter.allow('u1', 100); // true or false
```

**Why this is extensible:**
- **New rule:** add it to the factory list. No change in `RateLimiter`. (Open for extension, closed for modification.)
- **New algorithm** (token bucket, fixed window): add a class with `canAllow` and `record`. `RateLimiter` depends on that **interface**, not the class (dependency inversion).
- **Per-user or per-plan rules:** the factory looks up the user's plan from config.
- **Clock injection:** pass `t` in (as here) or inject a clock, so tests do not depend on real time.
- **Single responsibility:** `RateLimiter` orchestrates. A rule only counts.

### Tests to say aloud
- One rule, max 5 per 10 s: requests at t = 1 to 5 allowed, t = 6 rejected, t = 11 allowed again (the t = 1 request left the window `[2, 11]`).
- Two rules: the second rule rejects after 20 in 30 s even if the first rule is fine.
- **Rejected requests do not count.**
- Boundary: a request exactly `w` seconds after another is allowed (window is `t-w+1`, inclusive both ends).
- Unknown user gets a fresh state. Two users do not affect each other.

### What the candidate did

- Read the problem carefully and restated the window formula correctly.
- Designed **user to limits to a queue of timestamps**, with **evict old, check, then record**, and "allow only if all limits pass". The core idea was right.
- **Implementation was long and winding**: a map of maps, a **string key built from `max-window`** per rule, repeated key creation, and a few bugs found by running (`set is not a function`, then `push`). It passed the test after fixes.
- Explained the solution clearly when asked.
- **Weak spot:** he did not discuss extensibility or design patterns until the scale questions. The interviewer's stated grading was extensibility, so he should have said "rules are independent objects" at the start.

---

## Part 2: Complexity and scale (where the round was decided)

### Cross Question 1: "What is the time complexity?"

**What it really asks:** "Do you know what your own code costs?"

**A strong answer:**
- For one request with **M rules**: for each rule, evicting costs the number of removed items, and the check is O(1). Over a long run each timestamp is **added once and removed once**, so eviction is **amortized O(1) per request per rule**. Total per request: **O(M)** amortized.
- **Memory:** O(number of live timestamps) = up to `max` per rule per user. With 10 and 20 limits, that is 30 numbers per user.
- **The candidate's version:** he used `Array.shift()` in a loop. `shift()` moves every element (O(n) each), so he said **O(M x N) and "worst case O(n squared)"**. His reasoning was right for his code. The fix is a **head pointer or a deque** (as above), making eviction O(1) per element. (Note: modern JavaScript engines optimize small `shift()`, but you should not rely on that. State it correctly: array shift is O(n).)

**What he said when pushed:** first "use a queue" but did not write it (he got stuck on how to avoid shifting), then suggested `slice` (also O(n), and it allocates). The interviewer then redirected to **concurrency**, which was **not the answer**. The right fix was the **head index or deque**, and a **better data structure for memory** (below).

### Cross Question 2: "100x scale: 10,000 requests per second, millions of users. Will this hold?"

**A strong answer:**
1. **Single process in-memory fails** for three reasons: **memory** (millions of users times timestamps), **no sharing** (many app servers each see only part of the traffic, so limits are wrong), **restarts lose state**.
2. **Move the state to a shared fast store (Redis)** and make the check **atomic**:
   - **Sliding window log in Redis:** a **sorted set** per user and rule (`ZADD` with the timestamp as the score, `ZREMRANGEBYSCORE` to evict, `ZCARD` to count). Run the check-and-record in a **Lua script** so it is one atomic step (no race between two servers).
   - **Cheaper memory:** **sliding window counter**: keep two fixed-window counters (current and previous) and estimate `prev * overlap + current`. Constant memory per rule, small error. Or **token bucket** (two numbers per rule: tokens and last refill time), also constant memory and O(1).
3. **Shard by user ID** across Redis nodes (consistent hashing), so one user's data lives on one node.
4. **Keep the hot path cheap:** a small **local cache** or **local pre-check** for obvious rejections, with the shared store as truth. **Pipeline** or batch calls.
5. **Failure mode:** decide **fail-open** (allow if the limiter is down, protects availability) or **fail-closed** (block, protects the backend). For payments, usually **fail-open with alerting**, but choose per endpoint (login brute force should fail closed).
6. **Observability:** counters for allowed and rejected per rule, latency, and rejected-by-which-rule in the `429` response (`Retry-After` header).
7. **Place it at the edge**: API gateway or sidecar, so the application does not pay for it.
8. **TTL on keys** (window length) so idle users disappear.

**Rough numbers to quote:** 10,000 requests per second with 5 rules is 50,000 Redis operations per second, easy for one Redis node and trivial for a small cluster. Sorted-set memory: about 50 to 100 bytes per entry, so 10 live entries per rule times 5 rules times 1 million active users is about 2.5 to 5 GB, which is why you switch to **counters or token buckets** at that size.

**What the candidate said:** in-memory will not scale and could crash, Redis as a distributed cache would handle it with map lookups at constant time, and more instances are needed. **Right direction**, but he did not name the **atomicity** problem, the data structure in Redis, or the memory trade-off, and he first argued that "concurrency helps" and "limits are few, so it is fine" (the interviewer was hinting at the data structure and the scale).

### Cross Question 3 (hinted): "Concurrency?"

**A strong answer:** the interviewer meant "different rules can be evaluated in parallel, and many requests arrive at once." Inside one process JavaScript runs one request at a time, so the check-and-record is already atomic. **In other languages or across servers you need a lock or an atomic script** so two requests do not both see `count = max - 1` and both pass. Checking M rules in parallel helps only when each check is a network call (Redis), and then you **combine them in one Lua script** to avoid M round trips.

---

## Part 3: Other algorithms to compare (be ready to name them)

| Algorithm | How | Pros | Cons |
|---|---|---|---|
| **Fixed window counter** | Count per clock bucket | Simplest, O(1) memory | Burst of 2x at the edge of two windows |
| **Sliding window log** (this problem) | Store each timestamp | Exact | Memory grows with the limit |
| **Sliding window counter** | Two buckets weighted | O(1) memory, smooth | Approximate |
| **Token bucket** | Refill rate plus capacity | O(1), allows bursts, easy to explain | Needs refill time math |
| **Leaky bucket** | Queue drained at a fixed rate | Smooth output | Adds delay, queue management |

---

## About the role (what the interviewer said)

- Lead engineers act as **architects** with high ambiguity: find what already exists, reuse it, design new parts. Over 900 microservices. Pods of 4 to 6. The lead holds the technical thread, mentors, and removes blockers.
- This round measures **extensible code** (SOLID) and **scale thinking** (10,000 TPS style numbers).

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| Started coding with maps of maps and string keys | Say the object model first: `Rule`, `RateLimiter`, interface with `canAllow` and `record` |
| Extensibility not mentioned until the end | The grading was extensibility. Name SOLID and the strategy idea in the first two minutes |
| `shift()` in a loop, O(n) | Use a head index or deque. Say "amortized O(1)" |
| Stuck when asked for a better structure | Know the table of algorithms. Token bucket or sliding window counter in constant memory |
| "Concurrency will not help" | Explain atomic check-and-record, and parallel network calls versus one Lua script |
| Redis mentioned without details | Name the sorted set, the Lua script, sharding by user, TTL, fail-open or closed |
| Long silent coding | Narrate while typing. Run after each small step |
| Did not discuss tests | List the five test cases before coding |

## Common mistakes

- Recording a request in some rules before another rule rejects it.
- Using an array `shift()` in a hot loop and calling it constant time.
- Keeping timestamps for every user forever (no eviction, no TTL).
- Window off by one (`t - w` instead of `t - w + 1`).
- Giving the limiter one global in-memory map when there are many servers.
- Check-then-record done as two network calls (race condition).
- Not deciding fail-open or fail-closed.
- Hard-coding the algorithm inside the orchestration code.

## Practice questions (cover the answers, say them aloud)

1. Explain a sliding-window limiter and the window formula `[t-w+1, t]`.
2. Why check all rules before recording any?
3. Write the limiter with two rules and one user. Add many users.
4. What is the time and memory cost per request and per user?
5. How do you remove old timestamps in O(1)?
6. How do you add a token-bucket rule without changing the limiter?
7. Why does in-memory fail at 10,000 TPS and millions of users?
8. Design the Redis version. Why a Lua script?
9. Sliding window log versus sliding window counter versus token bucket?
10. Fail-open or fail-closed for a payments endpoint? Why?
