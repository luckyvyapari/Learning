# Machine-Coding Extension Round: Multi-Window Rate Limiter: Quick Guide

Interview date: 2026-05-20. Fast revision. Full explanation and code: [2026-05-20-machine-coding-extension-multi-window-rate-limiter-long.md](../long/2026-05-20-machine-coding-extension-multi-window-rate-limiter-long.md).

Tags: coding-dsa, javascript-typescript, node-backend-api, system-design

## Main question
Extend a one-user sliding-window limiter to **many users and many rules per user** (for example 10 per 15 s AND 20 per 30 s). Allow only if **all rules pass**. Graded on **extensibility**, then **scale**.

**Answer in one line:** a `Rule` object per limit with `canAllow` and `record`, a `RateLimiter` that **checks all rules, then records in all**, and a **Redis sorted set plus Lua script** (or token bucket) for scale.

## Design in short
- Window = `[t-w+1, t]`, both ends included.
- Per user, per rule: **queue of timestamps** (allowed requests only).
- Evict from the front, check `count < max`.
- **Check all first, record only if all pass.** Rejected requests cost nothing.
- Use a **head index or deque**, not `shift()`.
- New algorithm = new class with the same interface (strategy pattern).

## Complexity
Per request **O(M) amortized** for M rules. Memory up to `max` timestamps per rule per user. Array `shift()` is O(n), so a naive version is O(M x N).

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | Why check all before recording? | Otherwise a rejected request still uses quota in earlier rules |
| 2 | How is it extensible? | Rules are separate objects behind one interface. Add a rule or algorithm without editing the limiter. Inject clock and rules |
| 3 | Time complexity? | Amortized O(1) per rule per request with a head pointer. Each timestamp is added once and removed once |
| 4 | Will in-memory scale to 10,000 TPS, millions of users? | No: memory, many servers see partial traffic, restarts lose state |
| 5 | Distributed design? | **Redis sorted set** per user and rule, evict by score, count, all in one **Lua script** (atomic). Shard by user. TTL on keys |
| 6 | Less memory? | **Sliding window counter** (two buckets) or **token bucket** (two numbers) |
| 7 | Concurrency? | Check and record must be atomic. In JS one process is already serial. Across servers use a Lua script or lock. Combine rule checks in one script |
| 8 | Limiter is down? | **Fail-open** with alerts for most endpoints. Fail-closed for abuse-prone ones like login |
| 9 | What to return? | `429` with `Retry-After` and which rule fired |

## What went wrong in the interview
- Long winding implementation with string keys and maps of maps, fixed by running it.
- Extensibility not discussed until the end.
- `shift()` O(n), then proposed `slice` (also O(n)).
- Redis named without sorted set, Lua or atomicity.

## Words in 10 seconds
- **Sliding window log:** store each timestamp.
- **Token bucket:** steady refill, small bursts allowed.
- **Amortized O(1):** average constant over many operations.
- **Atomic:** all or nothing, nothing in between.
- **Fail-open:** allow when the limiter fails.

## Say-it-aloud rules
1. Restate the window formula.
2. Name the objects and interface first.
3. Say "extensible" and "SOLID" early.
4. Narrate and run after each step.
5. Know the algorithm table.
6. Scale answer: shared store, atomic script, shard, TTL, fail-open or closed.

## Mistakes to avoid
- Recording before all checks pass.
- `shift()` called constant time.
- Off by one in the window.
- One in-memory map for many servers.
- Two network calls for check then record.
- Algorithm hard-coded into the orchestration.
