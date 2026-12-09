# Full-Stack and AI Fundamentals Round: Node, React, Work Distribution, MCP: Quick Guide

Interview date: 2026-08-11. Fast revision. Full explanation: [2026-08-11-node-react-ai-fundamentals-and-work-distribution-long.md](../long/2026-08-11-node-react-ai-fundamentals-and-work-distribution-long.md).

Tags: javascript-typescript, react-nextjs-frontend, ai-llm-agents, devops-cloud, engineering-leadership

## Main question
Many fundamentals (Node, React, Python, Docker, Kubernetes, AI, MCP) plus one scenario: **1,000 device IDs from an API (200 per call), 5 pods, no load balancer, no duplicates. How do you distribute?**

**Answer in one line:** **hash the device ID to a partition** with stable pod ordinals (StatefulSet), or **publish to Kafka keyed by device ID in one consumer group**, or **claim batches with a Redis lease**, and make processing **idempotent**.

## Distribution options
- **A:** `hash(id) % N == podIndex`. No coordination. Use fixed virtual partitions so scaling moves little.
- **B:** producer to **Kafka**, key = device ID, **one consumer group**. One consumer per partition.
- **C:** `SET batch NX EX` lease in Redis. Dead pod's lease expires.
- Always: unique key `(deviceId, time)` and idempotent writes.

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | What is sharding? | Split **rows** across servers by a key (horizontal). Columns split is vertical partitioning. A Kafka partition is a shard |
| 2 | Event loop? | One thread, slow work handed to libuv or the OS, callbacks queued. Phases plus microtasks first. Pool of 4 for files, DNS, crypto |
| 3 | Worker threads? | For CPU-heavy JS. Not for I/O |
| 4 | Event loop starvation? | Sync CPU work or endless microtasks keep the loop busy. Fix: workers, chunk and yield, streams, measure loop lag |
| 5 | Memory leak steps? | Watch rising heap floor, reproduce under load, **heap snapshots** (baseline, load, compare, retainers), fix, regression test, alert |
| 6 | Leak causes? | Unbounded caches, listeners, timers, closures, globals, growing queues, unconsumed streams |
| 7 | Big PDF, small memory? | **Streams** with `pipeline` and backpressure, chunked, worker for CPU |
| 8 | Cluster? | Forks processes per core sharing one port. In Kubernetes prefer one process per pod |
| 9 | React Fiber? | Splits rendering into small pausable units so urgent updates go first |
| 10 | useMemo vs useCallback? | Cache a value vs a function reference. Use when expensive or passed to memoized children. Measure first |
| 11 | Coroutine? | `async def` function that pauses at `await` in an event loop. For I/O work |
| 12 | MCP guardrails? | Scoped auth, read-only default, rate and size limits, schema validation, human confirm for writes, treat tool output as untrusted (prompt injection), audit log |
| 13 | Deployment vs StatefulSet? | Interchangeable pods vs stable names, own disks, ordered. StatefulSet for databases, Kafka |
| 14 | Docker image steps? | Base image, copy package files first, install, copy code, multi-stage, non-root, `.dockerignore`, push |

## What went wrong in the interview
- Said sharding is splitting by columns.
- No debugging method for a memory leak.
- Did not know Fiber, coroutine, StatefulSet.
- Vague answer to the distribution scenario at first.

## Words in 10 seconds
- **Starvation:** loop busy, others wait.
- **Backpressure:** slow consumer tells the source to pause.
- **Idempotent:** same message twice, same result.
- **Indirect prompt injection:** instructions hidden in data the AI reads.
- **Lease:** a claim that expires.

## Say-it-aloud rules
1. Offer three options, then pick.
2. Say the method, then the tool.
3. Streams for big data.
4. Idempotent consumers always.
5. Unknown topic: "not used it, here is how I would reason".
6. Treat tool output as untrusted.

## Mistakes to avoid
- Worker threads for I/O.
- Sync calls on the request path.
- Unbounded caches.
- Index as React key.
- Exactly-once assumed.
- Broad write access for an AI agent.
