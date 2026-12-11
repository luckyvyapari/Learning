# System Design (Hinglish): Media Analysis Dashboard: Quick Guide

Interview date: 2026-07-13. Tez revision. Poori explanation, schema aur tables: [hinglish long](../long/2026-07-13-system-design-media-analysis-hinglish-long.md) | English: [quick](../../2026-07-13-system-design-media-analysis/quick/2026-07-13-system-design-media-analysis-quick.md)

Tags: system-design, ai-llm-agents, caching-queues-search

## Main question
Dashboard: users **media files upload** karte hain, **teen AI models** (alag speeds) unhe analyze karte hain, user **status aur results** dekhta hai. Pichhle **6 mahine hot**, purana **on demand**. Scale: **100 se 500 users, roz 1 se 2 files, lagbhag 2 MB**.

**Ek line mein jawab:** presigned URL se seedha S3 par upload, **teen parallel tasks** queue karo, workers results database mein likhte hain, browser status poll karta hai, purani files cold storage mein jaati hain.

## Bolne ka order
Requirements, numbers, data model, API, diagram, deep dives (upload, jobs, status, failures, storage), scale aur regions.

## Numbers (zor se karo)
- 500 users x 2 = **din mein 1,000 uploads** = **0.012 per second**. Peak lagbhag 0.1.
- 2 MB x 1,000 = **din mein 2 GB**. 6 mahine hot = **lagbhag 360 GB**.
- 3 models = **din mein 3,000 jobs**. Chhota. Kafka nahi chahiye.

## Data model (3 tables)
- `users`
- `media_files` (id, user_id, name, size, **storage_key**, status, storage_tier, created_at)
- `analysis_tasks` (media_id, model, status, attempts, error, result_json, **UNIQUE (media_id, model)**)
- File status apne teen tasks se **derive** hota hai: completed, partial, failed, processing.

## Cross questions, point to point

| # | Sawal | Chhota jawab |
|---|---|---|
| 1 | File server se guzarti hai? | **Nahi.** API **presigned URL** banata hai, browser S3 par upload karta hai (bade files ke liye multipart), phir "complete" call karta hai. URLs per request bante hain, pehle se nahi |
| 2 | Queue kyun, Kafka kyun? | Jobs slow aur uneven hain, isliye queue. Din mein 3,000 jobs par **SQS ya Laravel queues**. Kafka sirf replay ya kai consumers ke liye. **Har model ki ek queue**, apne workers |
| 3 | Teen models, alag speed? | **Parallel chalao** (fan-out). Teen task rows. File status derive. **Partial results** allowed, sirf failed task retry |
| 4 | Failures? | Timeout, backoff ke saath retry, phir **DLQ**. Idempotent worker plus unique key. Double clicks ke liye **idempotency key**. Circuit breaker. Unfixable errors retry nahi |
| 5 | User status kaise dekhta hai? | Har 3 se 5 s **poll**. Baad mein SSE. **Webhooks doosre servers ke liye hain**, browsers ke liye nahi |
| 6 | Redis? | Is size par **zaroori nahi**. Baad mein: cache-aside, chhota TTL, update par key delete. Status ke liye write-through se bacho |
| 7 | 6 mahine hot, baaki on demand? | 180 din ke baad Glacier ke liye S3 **lifecycle rule**. Metadata database mein rakho. UI "restoring" dikhata hai |
| 8 | Single points of failure? | API: kai instances plus load balancer. DB: managed Multi-AZ plus read replica. Workers: stateless, **queue length par autoscale**. AI service: timeout aur circuit breaker |
| 9 | India aur US? | **Home-region silos**: har user ek region mein, do alag stacks, global router. Global database sirf majboori mein. AI services data ke paas. Front end ke liye CDN |
| 10 | AI tools se banao? | **Pehle spec**, phases, ek baar mein ek phase, plan phir code, tests, har diff review. Pehle teen AI services mock karo |

## 10 second mein words
- **Presigned URL:** seedha S3 par upload karne ka temporary pass.
- **DLQ:** baar baar fail hote jobs ki side queue.
- **Idempotent:** same request do baar, same result.
- **Fan-out:** ek job parallel tasks mein baanta.
- **Lifecycle rule:** S3 purane objects ko khud sasti storage mein le jaata hai.

## Zor se bolne ke rules
1. Tools se pehle numbers.
2. Pehle apne jawab ka order bolo.
3. Sabse simple cheez chuno jo 10x survive kare, aur upgrade ka naam lo.
4. Har failure ke liye fix batao.
5. Jo nahi kiya wo bolo, phir design do.

## Mistakes jo avoid karni hain
- Din mein 3,000 jobs ke liye Kafka.
- Parallel tasks ki jagah services ki chain.
- Files web server se guzarna.
- Key ki jagah poora S3 URL store karna.
- Browsers ke liye webhooks.
- Bina problem ke cache.
- Idempotency nahi.
- Silos kaafi hon tab do regions sync karna.

## Candidate ne kya kaha (call se) aur farq

| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| 1. File server se guzarti hai? | Pehle client -> server -> S3 bola, phir 10k-20k users par presigned URL aur cron se Redis mein URLs push karna kaha. | Presigned URL Day-1 default rakho; URL per-request banta hai, cron se push nahi hota. |
| 2. Queue kyun, Kafka kyun? | "High volume", "distributed ledger" aur "DLQ hai" bolkar Kafka chuna. | Pehle numbers (3,000 jobs/day) calculate karke SQS/managed queue chuno; Kafka tab jab replay chahiye. |
| 3. Teen models, alag speed? | `service 1 -> 2 -> 3` chain aur status enum bataya. | Chain ke bajay 3 parallel tasks (fan-out), derived file status, aur partial retry design karo. |
| 4. Failures? | Timeouts, rate limit, cold start, double-click ID, retries aur DLQ list kiye. | Structured failure->fix pairs, `UNIQUE (media_id, model)`, circuit breaker aur non-retryable fast-fail jodo. |
| 5. User status kaise dekhta hai? | AI service webhooks se server ko callback karti hai kaha. | Browser ke liye polling (3-5s) ya SSE batao; workers seedha DB likh sakte hain. |
| 6. Redis? | Redis mein write-through aur AI update par invalidation kaha. | Is scale par cache skip karo; baad mein short-TTL cache-aside + delete on update use karo. |
| 7. 6 mahine hot, baaki on demand? | Glacier ke saath S3 lifecycle policy batayi. | DB mein `storage_tier` aur metadata rakhna, aur cold restore par `restoring` state jodo. |
| 8. Single points of failure? | Autoscaling (EKS), indexing, read replica, multi-queue aur worker health pings bole. | Managed Multi-AZ DB + SQS, queue-depth autoscaling aur AI circuit breaker jodo. |
| 9. India aur US? | Replication, eventual consistency, CDN aur "maine yeh nahi kiya" kaha. | Home-region silos + per-region AI workers aur cross-region sync ke trade-offs do. |
| 10. AI tools se banao? | Spec-driven phases, Next.js + Python repos aur "grill me" step bataya. | Har phase mein tests, diff review aur pehle 3 mock AI services banana jodo. |
