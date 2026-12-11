# Full-Stack aur AI Fundamentals Round (Hinglish): Node, React, Work Distribution, MCP: Quick Guide

Interview date: 2026-08-11. Tez revision. Poori explanation: [hinglish long](../long/2026-08-11-node-react-ai-fundamentals-and-work-distribution-hinglish-long.md) | English: [quick](../../2026-08-11-node-react-ai-fundamentals-and-work-distribution/quick/2026-08-11-node-react-ai-fundamentals-and-work-distribution-quick.md)

Tags: javascript-typescript, react-nextjs-frontend, ai-llm-agents, devops-cloud, engineering-leadership

## Main question
Kai fundamentals (Node, React, Python, Docker, Kubernetes, AI, MCP) plus ek scenario: **API se 1,000 device IDs (ek call mein 200), 5 pods, load balancer nahi, duplicates nahi. Kaise baantoge?**

**Ek line mein jawab:** **device ID ko partition mein hash karo** stable pod ordinals (StatefulSet) ke saath, ya **device ID se keyed Kafka mein ek consumer group ke saath publish karo**, ya **Redis lease se batches claim karo**, aur processing **idempotent** rakho.

## Distribution options
- **A:** `hash(id) % N == podIndex`. Coordination nahi. Fixed virtual partitions use karo taaki scaling mein kam move ho.
- **B:** producer se **Kafka**, key = device ID, **ek consumer group**. Ek partition ka ek consumer.
- **C:** Redis mein `SET batch NX EX` lease. Mare pod ki lease expire.
- Hamesha: unique key `(deviceId, time)` aur idempotent writes.

## Cross questions, point to point

| # | Sawal | Chhota jawab |
|---|---|---|
| 1 | Sharding kya hai? | **Rows** ko key se servers mein baantna (horizontal). Columns todna vertical partitioning hai. Kafka partition ek shard hai |
| 2 | Event loop? | Ek thread, slow kaam libuv ya OS ko, callbacks queue. Phases plus microtasks pehle. Files, DNS, crypto ke liye 4 ka pool |
| 3 | Worker threads? | CPU-heavy JS ke liye. I/O ke liye nahi |
| 4 | Event loop starvation? | Sync CPU kaam ya endless microtasks loop ko busy rakhte hain. Fix: workers, chunk aur yield, streams, loop lag naapo |
| 5 | Memory leak steps? | Badhta heap floor dekho, load mein reproduce, **heap snapshots** (baseline, load, compare, retainers), fix, regression test, alert |
| 6 | Leak ke kaaran? | Unbounded caches, listeners, timers, closures, globals, badhti queues, consume nahi hue streams |
| 7 | Bada PDF, kam memory? | **Streams** `pipeline` aur backpressure ke saath, chunked, CPU ke liye worker |
| 8 | Cluster? | Har core ke liye process fork, ek port share. Kubernetes mein ek pod ek process prefer |
| 9 | React Fiber? | Rendering ko chhote pausable units mein todta hai taaki urgent updates pehle jaayein |
| 10 | useMemo vs useCallback? | Value cache vs function reference cache. Expensive ya memoized children ko diya jaaye tab. Pehle naapo |
| 11 | Coroutine? | `async def` function jo event loop mein `await` par pause hota hai. I/O kaam ke liye |
| 12 | MCP guardrails? | Scoped auth, default read-only, rate aur size limits, schema validation, writes ke liye human confirm, tool output ko untrusted maano (prompt injection), audit log |
| 13 | Deployment vs StatefulSet? | Badalne layak pods vs stable naam, apni disks, ordered. Databases, Kafka ke liye StatefulSet |
| 14 | Docker image steps? | Base image, pehle package files copy, install, code copy, multi-stage, non-root, `.dockerignore`, push |

## Interview mein kya galat gaya
- Sharding ko columns se todna bataya.
- Memory leak ke liye debugging method nahi.
- Fiber, coroutine, StatefulSet nahi pata.
- Distribution scenario ka pehla jawab dhundhla.

## 10 second mein words
- **Starvation:** loop busy, doosre intezaar.
- **Backpressure:** dheema consumer source ko pause bolta hai.
- **Idempotent:** same message do baar, same result.
- **Indirect prompt injection:** AI jo data padhta hai usme chhupi instructions.
- **Lease:** claim jo expire hota hai.

## Zor se bolne ke rules
1. Teen options do, phir chuno.
2. Pehle method, phir tool.
3. Bade data ke liye streams.
4. Hamesha idempotent consumers.
5. Anjaana topic: "use nahi kiya, aise sochta".
6. Tool output ko untrusted maano.

## Mistakes jo avoid karni hain
- I/O ke liye worker threads.
- Request path par sync calls.
- Unbounded caches.
- React key ke roop mein index.
- Exactly-once maan lena.
- AI agent ko broad write access.


## Candidate ne kya kaha (call se) aur farq
| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| 1. Sharding kya hai? | Galat kaha: "bade table ko columns se todna" (sirf SQL mein suna tha) | Sharding = rows ko key se baantna (horizontal); Kafka partition ek shard hai |
| 2. Event loop? | Single thread, blocking vs non-blocking, libuv C++ extension aur thread pool bataya | Phases, microtasks priority, 4-thread pool (fs/DNS/crypto) saaf bolo |
| 3. Worker threads? | Thread pool ko async I/O delegate karne se joda | Worker threads CPU-heavy JS ke liye hain, I/O ke liye nahi |
| 4. Event loop starvation? | `fs.readFileSync` blocking ka sahi example diya | Endless microtasks ka kaaran aur `setImmediate`/workers/lag monitoring fixes jodo |
| 5-6. Memory leak steps / kaaran? | Closures/timers/globals/listeners bataye par debug mein "Grafana + AI se poochho" kaha | Method bolo: heap snapshots (baseline, load, compare, retainers), `clinic`, soak test |
| 7. Bada PDF, kam memory? | Streams (readable, writable, duplex, transform) aur chunked processing bataya | `pipeline()` error cleanup aur backpressure jodo |
| 8. Cluster? | Use nahi kiya par cores ke across multi-process ke roop mein sahi samjhaya | Har worker ki alag memory (Redis/DB shared state) aur K8s 1-process-per-pod jodo |
| 9. React Fiber? | Yaad nahi aaya; reconciliation aur performance se jodne ki koshish ki | 1 line yaad rakho: render ko pausable units mein todta hai taaki urgent updates pehle jaayein |
| 10. useMemo vs useCallback? | Caching idea ke saath sahi bataya | "Pehle naapo, har jagah mat lagao" trade-off jodo |
| 11. Coroutine? | Word nahi pata tha, par bola FastAPI `async` aur Flask sync hai | `async def` coroutine `await` par pause hokar I/O overlap karta hai |
| 12. MCP guardrails? | Rate limits, context size, API keys, usage tracking aur indirect prompt injection example | Default read-only tools, human confirmation aur sandboxing jodo |
| 13. Deployment vs StatefulSet? | Nahi pata tha | StatefulSet stable ordinals (`app-0`), apni disk aur ordered start deta hai |
| 14. Docker image steps? | Multi-stage builds aur image size kam karna sahi samjhaya | Layer caching (`package*.json` pehle), non-root user aur `.dockerignore` jodo |
