# System Design Interview (Hinglish): Task Orchestration System: Quick Guide

Interview date: 2026-12-02. Tez revision. Poori explanation: [hinglish long](../long/2026-12-02-system-design-engineer-hinglish-long.md) | English (poora code aur tables): [quick](../../2026-12-02-system-design-engineer/quick/2026-12-02-system-design-engineer-quick.md)

Tags: system-design, php-laravel, caching-queues-search, node-backend-api, devops-cloud

## Main question
Aisa system design karo jo user ko **simple, tez reply** de, jabki piche kai **slow async steps** microservices aur serverless functions par chalte hain (checkout, media pipeline).

## Ek line mein jawab
Client request bhejta hai, system unique ID ke saath job save karke work queue karta hai, turant `202 + jobId` reply karta hai. Workers steps chalate hain aur state update karte hain. Client `GET /jobs/{id}` poll karta hai.

## Flow (8 steps)
1. Request **gateway** par: auth, rate limit, validation.
2. `Idempotency-Key` check (unique column), repeat par wahi job.
3. **Ek DB transaction:** `workflow_jobs` row, step rows aur `outbox` row.
4. `202 Accepted` plus `jobId`.
5. Scheduled command unsent `outbox` rows ko **queue** mein daalta hai.
6. **Worker** ek step chalata hai, result save, agla step queue.
7. Failure: retry, phir undo ya baad mein retry.
8. Client `GET /jobs/{id}` **poll** karta hai.

## Cross questions: candidate ne kya kaha aur behtar jawab

| # | Sawal | Candidate ne kya kaha | Behtar / strong jawab |
|---|---|---|---|
| 1 | State management? | Har task ka step track karna, linear socha. Interviewer: graph, parallel steps | Har job aur step ka status. DB truth, Redis copy |
| 2 | Requirements? | Functional: coordinate, branching workflows, retry with backoff. Non-functional: idempotency, durability, availability | Pehle functional, phir non-functional. Simple system se shuru |
| 3 | Idempotency requirement kyun? | "Miss nahi karna chahta", interviewer: REST mein standard hai | REST sirf vaada karta hai. POST nahi, isliye Idempotency-Key |
| 4 | Scalability number? | Koi number nahi | 100 jobs/s x 5 steps x 2 s, lagbhag 1,000 workers |
| 5 | Cache aur idempotency? | Sambandh nahi. Cache status reads ke liye | Sahi. Redis idempotency check bhi tez karta hai, truth DB |
| 6 | Workflow chalao? | Media example, `/content`, transcode, metadata, CDN | Apna sabse paas ka example (checkout), 8 steps |
| 7 | Sahi workflow kaise? | Alag endpoints `/checkout`, `/content` | Wahi, shuru mein hi bolo |
| 8 | Steps hardcoded ya configurable? | POC mein hardcoded, baad mein configuration | Recipe table, job banate waqt copy |
| 9 | Chaar calls alag kaise? | Endpoints aur routes ki baat (asal point nahi) | Har call ko alag jobId, duplicate ke liye Idempotency-Key |
| 10 | Call ke baad? | Configuration, route, validation | Idempotency, transaction, 202. Validation microservices par |
| 11 | DB, Redis, queue? | Cache pehle, DB baad mein batches mein. Naam bhoola | DB pehle, outbox, relay se queue. Cache baad mein |
| 12 | Workers kya? | Node.js service, serverless checkout ke liye | Stateless consumers: containers ya Lambda |
| 13 | Workers microservices hain? | Alag codebase, always-on | Nahi, adapters hain. Asli services ko call karte hain |
| 14 | Reconcile? | Topics, "next" config, cache plus batch DB | Idempotency key, status check, compensation |
| 15 | Client ko result? | Notification ya webhook | Pehle GET `/jobs/{id}` |
| 16 | Webhook kyun? | Interviewer ne GET suggest kiya | Polling pehle, webhook sirf zaroorat par |
| 17 | Gateway kyun? | Auth, routing, rate limit, caching | Auth, rate limit, validation, routing. LB traffic baantta, WAF attacks rokta |
| 18 | Redis kya? | Status cache, DB load kam | Status cache, idempotency, rate-limit. Truth nahi |
| 19 | CRUD endpoints? | POST, GET, GET all (admin), PATCH (ID payload mein), DELETE | `/users/{id}`, PUT bhi jodo |
| 20 | POST? | Server par resource banata hai, body ke saath | Plus `201` aur `Location` |
| 21 | POST vs PATCH URL? | Same URL bola, phir ID payload mein | POST `/users`, PATCH `/users/42` |
| 22 | PATCH vs PUT? | PUT poora replace, PATCH ek hissa | Sahi |
| 23 | Idempotent kaun? | POST idempotent, DELETE nahi (galat) | GET, PUT, DELETE haan. POST nahi. PATCH shayad |
| 24 | 10,000 users? | Call mein nahi poochha | Queue, cache, replicas, pooling, rate limit |
| 25 | `Promise.race()` | Jo pehle resolve ho, ya reject par error | Pehle **settle** hone wala jeetta hai |
| 26 | `Promise.all()` | Sab succeed to array | Pehli failure par fail. `allSettled` kabhi reject nahi |
| 27 | AI aur vague problem? | Candidate ne interviewer se poochha | AI draft karta hai, insaan decide. Sawal, spec, thin slice, metric |

## Failure handling
| Step ki kism | 3 tries ke baad fail | Job ka ant |
|---|---|---|
| **Mandatory** | Undo ulte order mein | `COMPENSATED` |
| **Optional** | Aage badho, baad mein retry | `SUCCEEDED_WITH_WARNINGS` |
| Undo fail | Admin alert | `NEEDS_ATTENTION` |

## Interview mein kya galat gaya
- POST ko idempotent bola.
- ID ko payload mein rakha.
- Cache-first design, DB baad mein.
- Reconcile ka jawab general.
- Scale ka koi number nahi.
- Gateway mein caching jodi jab zaroorat nahi thi.

## 10 second mein words
- **Idempotent:** dobara bhejne par same end result.
- **Outbox:** queue message DB mein job ke saath.
- **Saga:** fail par ulte order mein undo.
- **At-least-once:** message do baar aa sakta hai.
- **Polling:** client baar baar status poochta hai.

## Zor se bolne ke 10 lines
1. Tez reply, kaam baad mein: `202 + jobId`, queue, workers, poll.
2. State DB mein, cache Redis mein.
3. POST idempotent nahi: idempotency key.
4. Outbox: job save ho aur queue na ho aisa kabhi nahi.
5. Saga: step fail ho to ulte order mein undo.
6. Gateway = auth, rate limit, routing.
7. Idempotent: GET, PUT, DELETE. POST nahi. PATCH shayad.
8. 10,000 users: queue, cache, replicas, pooling, rate limit.
9. `Promise.race` = pehle settle. `Promise.all` = sab ya fail.
10. Tools ke naam lo: Temporal, Step Functions, SQS, Kafka, Redis.

## Mistakes jo avoid karni hain
- ID payload mein.
- Cache ko truth banana.
- Webhook jab GET kaafi hai.
- Scale ke numbers na dena.
- Failure handling chhodna.
