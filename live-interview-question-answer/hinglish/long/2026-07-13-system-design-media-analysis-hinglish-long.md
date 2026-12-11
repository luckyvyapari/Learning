# System Design (Hinglish): Media Analysis Dashboard: Long Guide

English version: [long](../../2026-07-13-system-design-media-analysis/long/2026-07-13-system-design-media-analysis-long.md) | Quick: [hinglish quick](../quick/2026-07-13-system-design-media-analysis-hinglish-quick.md)

Interview date: 2026-07-13. 60 minute ka system design round. Task: **ek dashboard jahan clients media files upload karte hain, teen AI models unhe analyze karte hain, aur user status aur results dekhta hai.** Lagbhag 70 percent backend, 30 percent UI (sirf boxes). UI ke liye AI tools use karne ko protsahit kiya gaya.

Tags: system-design, ai-llm-agents, caching-queues-search

## Guide kaise padhein
Har sawal mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer** (technical), aur **Candidate ne kya kaha / kya jodna chahiye**.

---

## Diya gaya problem

- Clients **media files upload** karte hain (images, audio, video, zip files).
- **Teen AI analysis services** (mock): jaise video, audio, multimodal. Alag size, alag weight, **alag processing time**. Har ek ko ek API maano jo JSON return karti hai.
- User ko **dashboard** dikhta hai: upload, **analysis ka status**, **results**.
- **Storage policy:** pichhle 6 mahine **highly available**; purana data **on demand** (cold).
- Candidate ke poochhne par diya gaya scale: **100 se 500 users, har user ke liye roz 1 se 2 files, har file lagbhag 2 MB.**
- Interviewers ne candidate se **drive** karne ko kaha: sawal poochho, scope define karo, exhaustive raho.

Words jo chahiye:

| Word | Easy matlab |
|---|---|
| **Functional requirement** | System ko kya karna hai (upload, status dekhna) |
| **Non-functional requirement** | Kitna achha karna hai (tez, hamesha up, scalable) |
| **Presigned URL** | Temporary link jo browser ko seedha S3 par upload karne deta hai, taaki file tumhare server se na guzre |
| **Queue / event queue** | Jobs ki line. Producer jodta hai, workers lete hain |
| **DLQ (dead letter queue)** | Jobs ke liye side queue jo baar baar fail hote hain, insaan ke dekhne ke liye rakhi jaati hai |
| **Idempotency** | Same request do baar karna ek baar karne jaisa asar rakhta hai |
| **Fan-out / fan-in** | Ek job ko kai workers ko bhejo, phir sab results ka intezaar karo |
| **Hot / cold data** | Hot = recent, tez access. Cold = purana, sasta, paane mein slow |

---

## Main Question

> Aisa dashboard design karo jahan clients media files upload karte hain, teen AI services analyze karti hain, aur status aur results dikhte hain. Pichhle 6 mahine ka data highly available, purana data on demand.

**Yeh asal mein kya poochta hai:** "Kya tum vague product statement leke sahi sawal pooch sakte ho, use size kar sakte ho, aur aisa system design kar sakte ho jo slow, uneven, fail hote background kaam ko sambhale, bina tools mein doobe?"

**Ek strong answer ek fixed order follow karta hai. Pehle order bolo, taaki interviewer ko pata chale tumhare paas plan hai:**

1. Requirements (pehle functional, phir non-functional).
2. Numbers se size karo.
3. Data model.
4. API.
5. High-level design (ek diagram).
6. Deep dives: upload path, job pipeline, status updates, failures, storage tiers.
7. Scale aur multi-region.

Candidate ne lagbhag yahi order use kiya, jisse achha score mila. Jo kamzor tha: **numbers kabhi calculate nahi hue**, aur **tool choices (Kafka) size se match nahi karte the.**

### Step 1: Requirements

**Functional (yeh kya karta hai):**
- Ek ya kai files upload (zip bhi). Allowed types, max size.
- Meri files list karo, ek kholo, ek **delete** karo. (Media file update shayad hi chahiye. Bolo "replace = nayi version upload".)
- Har file **teen analyses** trigger karti hai. User ko **har file ka status** aur chaho to har model ka status dikhta hai.
- **Results** dekho (har model ka JSON, UI mein dikhaya).
- Chalte hue job ko **cancel** karo.
- Purani files (6 mahine se purani) on demand dhoondho.

**Non-functional (kitna achha):**
- **Scalable:** abhi 500 users, baad mein 5,000, redesign nahi.
- **Available:** ek AI service down ho tab bhi upload aur dashboard up rahein.
- **Responsive:** user ko analysis ka **kabhi intezaar nahi** karna chahiye. Upload turant return hota hai, analysis background mein chalta hai.
- **Reliable:** koi file kho nahi, koi job atka nahi, koi duplicate analysis nahi.
- **Cost:** purana data sasti storage mein jaata hai.
- **Security:** har user sirf apni files dekhe (bolo, phir park karo).

**Poochhne layak sawal (interviewers yahi chahte the):** file size limit aur types? Result seconds mein chahiye ya minutes mein? Kya ek model optional ho sakta hai? Kya results hamesha store hote hain? Koi privacy ya region rules?

### Step 2: Size karo (candidate ne yeh chhoda)

Arithmetic zor se karo. Yeh dikhata hai tumhe asal mein kya chahiye.

| | Aaj | Growth |
|---|---|---|
| Users | 500 | 5,000 |
| Din mein uploads | 500 x 2 = **1,000** | **10,000** |
| Average rate | 1,000 / 86,400 = **0.012 per second** | 0.12 per second |
| Peak (maan lo 10x) | lagbhag 0.1 per second | lagbhag 1 per second |
| Din ka data | 1,000 x 2 MB = **2 GB** | 20 GB |
| 6 mahine hot | lagbhag **360 GB** | lagbhag 3.6 TB |
| Din mein analysis jobs | 3 x 1,000 = **3,000** | **30,000** |

**Numbers kya kehte hain:** yeh **kam-traffic, slow-job system** hai. Mushkil hissa **lambe, uneven background jobs aur failures** hain, requests per second nahi. Ek chhota database aur managed queue kaafi hain. Kafka zaroorat se bahut zyada hai. Bolo: "Main simple se shuru karunga aur dikhaunga 10x par kya badlunga."

### Step 3: Data model

Teen tables kaafi hain. Key idea: **ek file ke teen analysis tasks hain**, isliye file ka status **uske tasks se calculate** hota hai, andaza nahi.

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

- **S3 key store karo, URL nahi.** URLs zaroorat par bante hain (signed, chhoti zindagi).
- `UNIQUE (media_id, model)` database level par **idempotency guard** hai.
- Bade results S3 mein jaate hain aur table pointer rakhti hai. Chhota JSON column mein rehta hai.
- **Database choice:** Postgres (ya MySQL). Structured data, joins, strong consistency, aasaan indexes. Candidate ne Postgres kaha. Achha.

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

Zor se bolne ke notes: versioned path (`/v1`), cursor ke saath pagination, har call par auth, **user id token se aata hai, URL se kabhi nahi**. Candidate "jobs" ko alag expose karna chahta tha. Dono chalte hain, lekin tasks ki list wali file UI ke liye simple hai.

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

### Cross Question 1: Upload path. "Kya file tumhare server se guzarti hai?"

**Yeh asal mein kya poochta hai:** "Kya tum jaante ho server ko bade files kyun nahi le jaane chahiye?"

**Easy picture:** agar har file tumhare server se guzre to server bottleneck ban jaata hai aur traffic ka paisa do baar dete ho. Browser ko file seedha S3 ko temporary pass ke saath dene do.

**Ek strong answer: presigned upload (candidate ne naam liya, lekin sirf baad ke optimization ke roop mein).**
1. Client API se poochta hai: "Mujhe `a.mp4`, 80 MB upload karni hai."
2. API user, size aur type check karta hai, ek `media_files` row banata hai (status `uploading`), aur **presigned URL** return karta hai (chhoti zindagi, jaise 15 minute, us key aur size tak limited).
3. Browser **seedha S3 par** upload karta hai. Bade files **multipart upload** use karte hain (parallel parts, fail par resume).
4. Browser "complete" call karta hai. Ya S3 tumhare system ko **event notification** bhejta hai. Server phir 3 task rows banata hai aur queue karta hai.
5. Clean-up job ek din se zyada `uploading` mein atki rows delete karta hai.

500 users ke liye dono tareeke chalte hain. **Shuru se presigned chuno** kyunki isme lagbhag koi extra cost nahi aur server data path se hat jaata hai. Laravel: `Storage::temporaryUploadUrl()` ya S3 SDK.

**Candidate ne kya kaha:** pehle client se server se S3 seedha, phir bola 10,000 se 20,000 users par presigned URLs chahiye honge, aur "ek chhota Redis jahan URLs cron ke zariye push hote rehte hain" describe kiya. Woh hissa **galat** hai: presigned URLs **request par** bante hain, pehle se bane aur idhar-udhar push nahi hote.

**Farq / kya jodna hai:** Presigned URL ko scale optimization ke bajay Day-1 default rakho aur saaf bolo ki URL per-request banta hai, cron se Redis mein pre-generate nahi hota; multipart upload aur stuck `uploading` cleanup job bhi jodo.

### Cross Question 2: "Queue kyun? Kafka kyun?"

**Yeh asal mein kya poochta hai:** "Kya tum tools zaroorat se chunte ho ya aadat se?"

**Ek strong answer:**
- Queue isliye chahiye kyunki analysis **slow (seconds se minutes)** aur **uneven** hai. Web request ko intezaar nahi karna chahiye. Queue **bursts absorb** karti hai aur **retry** karne deti hai.
- **Din mein lagbhag 3,000 jobs** par **managed queue (SQS)** ya **Postgres job table** kaafi hai. Laravel developers ise **SQS ya Redis (Horizon) ke saath Laravel queues** ke roop mein jaante hain.
- **Kafka** replay, ordering aur bahut bada throughput deta hai. 0.1 jobs per second par yeh **over-engineering** hai: zyada servers, zyada operations, koi fayda nahi.
- **Zor se bolne ka rule:** "Main sabse simple cheez chunta hoon jo 10x survive kare. Agar replay ya same events ke kai independent consumers chahiye to main Kafka par jaunga."
- **Har model ke liye ek queue** (ya har model ka ek topic). Har model ke apne workers, taaki slow model fast model ko block na kare, aur har ek apne aap scale ho.

**Queue features jo brand se zyada matter karte hain:**
- **Visibility timeout / acknowledgement:** worker ne liya lekin khatam nahi hua job queue mein wapas aata hai.
- **At-least-once delivery**, isliye workers **idempotent** hone chahiye (CQ4).
- **Backoff ke saath retries**, phir **DLQ**.
- **Message mein sirf id** (`media_id`, `model`), file nahi.

**Candidate ne kya kaha:** Kafka chuna kyunki "high volume", "distributed ledger" aur "isme DLQ hai". Honest lekin mismatched: interviewer ne 500 users diye the. Pehle numbers theek karo, phir chuno.

**Farq / kya jodna hai:** Pehle arithmetic karo (500 users x 2 files x 3 models = ~3,000 jobs/day, ~0.035/s), phir SQS ya managed queue chuno aur trigger batao ki Kafka tabhi loge jab replay ya multiple independent consumers chahiye hon.

### Cross Question 3: "Alag speeds ke teen models. Teen analyses aur status kaise kaam karte hain?"

**Yeh asal mein kya poochta hai:** "Kya tum fan-out aur fan-in aur aisa status design kar sakte ho jo matlab banaye?"

**Ek strong answer:**
- **Teeno ko parallel mein chalao** (fan-out), ek ke baad ek chain mein nahi. Chain total time ko sum banata hai; parallel use sabse slow wale jitna banata hai. Teeno independent hain.
- "Complete" par **3 task rows** aur **3 queue messages** banao.
- Har worker: apna task `running` mark karta hai, model API call karta hai, `result_json` save karta hai, `done` ya `failed` mark karta hai.
- **File status tasks se derive** hota hai:
  - sab `done` -> `completed`
  - kuch `done`, kuch `failed` -> `partial` (jo hai wo dikhao, "retry failed" offer karo)
  - koi `running` -> `processing`
  - sab `failed` -> `failed`
- **Coordinator ke bina fan-in:** har task khatam hone ke baad `UPDATE ... WHERE all tasks done` chalao (chhota atomic check), ya dashboard poochhe tab status compute karo. Extra "aggregator" service ki zaroorat nahi.
- Steps ka order zaroori nahi. Agar model B ko model A ka output chahiye, to sirf un do ko chain karo.

**Candidate ne kya kaha:** chain `service 1 -> 2 -> 3` jahan har service agle ko pass karti hai, aur status enum. Kaam karta hai lekin slow aur fragile hai (ek failure baaki ko block karta hai, partial results nahi). Parallel tasks behtar hain.

**Farq / kya jodna hai:** Sequential chain ke bajay fan-out (3 parallel task rows + 3 queues), task-derived file status (`completed`, `partial`, `processing`, `failed`), aur per-failed-task retry explain karo.

### Cross Question 4: "Failures. File bahut badi hai, service timeout ho gayi, user ne do baar click kiya."

**Yeh asal mein kya poochta hai:** "Failure modes ka naam lo aur har ek ka fix batao."

**Ek strong answer (table sabse achha tareeka hai):**

| Failure | Fix |
|---|---|
| Model call atak gayi | Har call par **timeout**. Task ko wajah ke saath failed mark karo |
| Model down ya slow | **Exponential backoff ke saath retry** (jaise 1 min, 5 min, 30 min, max 3 se 5 tries), phir **DLQ** |
| Worker job ke beech crash | Queue ka **visibility timeout** job wapas daalta hai. Task row `running` rehti hai jab tak **heartbeat** ya **stuck-job sweeper** use reset na kare |
| Duplicate message (at-least-once) | **Idempotent worker:** pehle task status check, `UNIQUE (media_id, model)`, `done` ho to skip |
| User "upload" par double-click ya retry | Create calls par **idempotency key** header. Same key same result deta hai |
| Same file do baar upload | Optional **content hash** (SHA-256) detect aur reuse karne ke liye |
| Bahut zyada requests fragile model par | Har worker pool par **rate limit** aur **concurrency limit**. **Circuit breaker**: baar baar failures ke baad kuch der ke liye bhejna band |
| Poison message (hamesha fail) | Max attempts, phir **DLQ**, plus alert |
| Teen mein se ek model fail | **Partial result**, sirf wahi task retry, user dekhta hai kaun sa model fail hua |

Yeh bhi bolo: **un errors ko retry mat karo jo retry se theek nahi ho sakte** (kharab file format, file bahut badi). Saaf message ke saath jaldi fail karo.

**Candidate ne kya kaha:** timeouts, rate limiting, cold start, double-click ID, retries, DLQ. Achhi list. Thodi unordered thi. Upar jaisi table zyada score karti hai.

**Farq / kya jodna hai:** Har failure ko structured pair mein bolo (failure -> fix), `UNIQUE (media_id, model)` + idempotency key, circuit breaker, aur non-retryable errors (bad format / oversized file) par fast-fail add karo.

### Cross Question 5: "User status kaise dekhta hai? Webhooks?"

**Yeh asal mein kya poochta hai:** "Browser ko kaise pata chalta hai ki background job khatam hua?"

**Options, simple se complex:**

| Option | Kaise | Kab use karein |
|---|---|---|
| **Polling** | Browser status `processing` rehte hue har 3 se 5 second `GET /media/{id}` call karta hai | Chhota scale, sabse simple. **Yahan achha jawab** |
| **SSE** | Server ek HTTP connection par updates push karta hai | Kai users, turant updates chahiye |
| **WebSocket** | Do-tarfa | Sirf agar do-tarfa chahiye (yahan nahi) |
| **Webhook** | Server doosre **server** ke URL ko call karta hai | **Doosre systems** ke liye, browsers ke liye nahi |

Webhooks browser ke liye galat tool hain. Sirf tab use karo jab client ka backend callback chahta ho.

500 users par **chhote interval aur back-off ke saath polling** (3s, phir 5s, phir 10s) kaafi hai. SSE baad mein jodo.

**Candidate ne kya kaha:** AI service webhooks se server ko call back karti hai, phir user ko update karta hai. Internal callbacks theek hain, lekin "workers seedha database mein likhte hain" server par webhook call karne wale workers se simple hai.

**Farq / kya jodna hai:** Browser tak update pahunchane ka path missing tha — 500 users ke liye short-interval polling (3-5s with backoff) aur baad mein SSE bolo; webhooks sirf external server callbacks ke liye hote hain.

### Cross Question 6: "Redis kahan fit hota hai? Cache ya nahi?"

**Yeh asal mein kya poochta hai:** "Kya cache asli problem solve kar raha hai?"

**Ek strong answer:**
- Din mein 1,000 uploads par **database sab sambhal leta hai**. Cache pehle din **zaroori nahi**. Yeh bolo.
- Baad mein cache kahan madad karta hai: **hot status reads** (kai users refresh kar rahe hain), **rate limiting**, **chhote-time upload sessions**. Pattern: **cache-aside** (cache padho, nahi to database padho, phir store karo), status ke liye chhote TTL (kuch seconds) ke saath.
- Is design mein status ke liye Redis aur Postgres mein "write-through" **mat** karo. Update karne ki do jagah matlab sync se bahar hone ki do jagah. Agar use karo, to **har task update par invalidate karo** (key delete) aur agle read ko refill karne do.
- Redis **queue backend** bhi ho sakta hai (Redis queues ke saath Laravel). Agar team use karti hai to bolo.

**Candidate ne kya kaha:** Redis mein write-through plus AI services status update karein tab invalidation. Yeh complexity jodta hai jo size ko chahiye nahi. Cache tabhi use karo jab numbers maangein.

**Farq / kya jodna hai:** Is scale (~1,000 uploads/day) par cache skip karna aur baad mein zaroorat padne par write-through ke bajay short-TTL cache-aside + update par key delete bolna missing tha.

### Cross Question 7: "Chhe mahine hot, purana on demand."

**Yeh asal mein kya poochta hai:** "Kya tum object lifecycle policies jaante ho?"

**Ek strong answer:**
- Pehle 6 mahine sab kuch **S3 Standard** mein rakho.
- **Lifecycle rule** 180 din se purane objects ko cold class mein move karta hai: **S3 Glacier Instant Retrieval** (milliseconds, sasta) ya **Glacier Flexible Retrieval** (minutes se ghante, sabse sasta).
- Database: `storage_tier = cold` set karo (nightly job se). **Metadata aur result summary database mein rakho** taaki user ko list mein file abhi bhi dikhe.
- Cold file kholna: UI "restoring, lagbhag X mein ready" dikhata hai. API call restore shuru karta hai, status `restoring` par jaata hai, phir kuch din ke liye dobara `hot`.
- Results JSON chhota hota hai. Media cold hone par bhi woh database ya standard storage mein reh sakta hai.
- Cost point: 360 GB hot bahut chhota hai. Policy terabytes par matter karti hai, lekin rule abhi jodna sasta hai.

**Candidate ne kya kaha:** Glacier ke saath S3 lifecycle. Sahi aur chhota.

**Farq / kya jodna hai:** DB mein `storage_tier` aur metadata/results hamesha rakhna, aur cold object kholne par `restoring` UI state + Glacier retrieval tier (Instant vs Flexible) ka farq jodo.

### Cross Question 8: "System ko up kaise rakhte ho? Single points of failure kya hain?"

**Yeh asal mein kya poochta hai:** "Har box se guzaro aur batao woh kaise survive karta hai."

**Ek strong answer, box ke hisaab se:**

| Hissa | Risk | Fix |
|---|---|---|
| API server | Ek server mar jaaye | Load balancer ke peeche **2 ya zyada instances**, health checks, auto scaling (containers ya autoscaling group) |
| Database | Primary mar jaaye | **Multi-AZ failover** ke saath **managed Postgres** (RDS). Dashboard reads ke liye **read replicas**. Point-in-time restore ke saath backups |
| Queue | Down | **Managed queue** (SQS) pehle se replicated. Producers retry karte hain |
| Workers | Crash | **Stateless**, kai copies, queue job wapas deti hai. **Queue length par autoscale** |
| AI service | Down ya slow | Timeout, retry, circuit breaker, **partial results** (CQ4) |
| S3 | Rare outage | Bahut durable. Keys DB mein rakho. Cross-region copy sirf zaroorat par |

**Workers ko queue depth se autoscale karo**, CPU se nahi. Queue khali ho to idle workers kuch kharch nahi karte.

**Candidate ne kya kaha:** autoscaling (EKS), indexing, read replica, kai queue instances, worker health pings. Achhi coverage. Judgment dikhane ke liye bolo "managed services inme se aadhe hata dete hain."

**Farq / kya jodna hai:** Managed Multi-AZ RDS + SQS se operational burden kam karna, workers ko CPU ke bajay queue depth se autoscale karna, aur AI service failure par circuit breaker jodo.

### Cross Question 9: "Do regions, India aur US. Kya galat ho sakta hai?"

**Yeh asal mein kya poochta hai:** "Kya tum regions ke across latency aur consistency samajhte ho?"

**Ek strong answer:**
- **Kyun:** region ke paas ke users ko kam latency milti hai, aur kuch kanoon maangte hain ki data **ek desh mein rahe** (data residency).
- **Sabse aasaan model: regional silos.** Har user ka ek **home region** hai. Unki files, results aur metadata sirf wahin rehte hain. Do alag stacks, cross-region database sync nahi. **Global router** (DNS ya gateway) har user ko unke region bhejta hai.
- **Agar ek global view chahiye:** users aur metadata ke liye **ek writer region** rakho, doosri jagah read replicas, ya **global database** use karo (jaise Aurora Global, DynamoDB global tables). Matlab **eventual consistency** aur replication lag.
- **Files:** **sabse nazdeeki region ke bucket** mein upload (presigned URL wahin point karta hai). Cross-region replication sirf zaroorat par.
- **AI services:** har region mein data ke paas deploy karo. Bada media regions ke across move karna slow aur mehnga hai.
- **Static front end:** poori duniya mein **CDN**.
- **Sync ki cost:** conflicts, ordering aur double operations. Isliye **jab tak requirement majboor na kare sync se bacho.**

**Candidate ne kya kaha:** replication, eventual consistency, edge servers, CDN, "maine yeh nahi kiya". Sahi ideas. Simple **home-region silo** jawab missing tha, jo zyadatar teams use karti hain.

**Farq / kya jodna hai:** "Maine nahi kiya" ke baad seedha home-region silos (per-user region, no cross-region DB sync) propose karo, AI services ko har region mein data ke paas rakho, aur cross-region sync ke trade-offs (conflict/lag) batao.

### Cross Question 10: "Agar asli mein banate to kaun se tools aur steps? AI coding agents kaise use karte ho?"

**Yeh asal mein kya poochta hai:** "Kya tum design ko plan mein badal sakte ho, aur kya tum AI tools discipline ke saath use karte ho?"

**Ek strong answer:**
1. **Code se pehle plan.** Requirements ko chhote likhe **spec** mein badlo: scope, data model, API, phases.
2. **Phases:** (1) upload aur storage, (2) queue ke saath ek model end to end, (3) teeno models parallel mein, (4) failures aur retries, (5) dashboard polish, (6) cold storage aur scale.
3. **Wajah ke saath stack:** dashboard aur API ke liye ek backend (candidate: Next.js full stack), AI calls ke liye Python workers (model code aksar Python mein hota hai), managed Postgres, managed queue, S3.
4. **AI agent workflow:** agent ko spec aur **ek baar mein ek phase** do, pehle plan propose karne ko kaho, plan review karo, phir **tests** ke saath code likhne do. Har task itna chhota rakho ki **diff review** ho sake. Har kaam karte step ke baad commit. Agent se coding se pehle gaps ke baare mein **tumse sawal** poochhne ko kaho (candidate ka "grill me" step).
5. **Guardrails:** architecture aur review tumhara. Agent boilerplate, tests aur UI likhta hai. CI mein tests aur lint chalao. Prompts mein secrets kabhi mat paste karo.
6. **Pehle teen AI services ko mock karo** (chhota fake jo sota hai aur kabhi kabhi fail hota hai). Isse asli models ke bina retries aur partial results test hote hain.

**Candidate ne kya kaha:** AI se problem dobara kehna, requirements list karna, database chunna, phir do repos (Next.js, AI services ke liye Python), aur sawal poochhne wale step ke saath phases mein spec-driven flow. Bahut achha jawab. Khatam karne ke liye "har diff review karo aur agent ke saath tests likho" jodo.

**Farq / kya jodna hai:** Phase-wise spec flow bahut strong tha; bas har phase ke saath automated tests, diff review, aur pehle teen mock AI services (sleep + controlled failure) banana explicit jodo.

---

## Behavioural aur process notes

- Interviewers ne shuru mein kaha: **exhaustive raho, sawal poochho, session drive karo.** Candidate ne poochha "mock" ka matlab kya hai, scale, aur UI part ka matlab kya hai. Yeh aadat rakho.
- Interviewers ne do baar design **rokkar dikhane** ko kaha, phir sawal poochhe. Achhe point par ruko aur diagram walk-through karo.
- Introductions chhote the. Team size aur stack ek saans mein bolo, phir ruk jao.

---

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| 500 users ke liye Kafka chuna | Pehle load compute karo (din mein lagbhag 3,000 jobs). Phir managed queue chuno aur bolo kab upgrade karoge |
| Teen services ki chain | Parallel mein fan out. Teen task rows se file status derive. Partial results support |
| Presigned URL "cron se pehle bana" | Woh har request par bante hain, chhoti zindagi, ek key tak scoped |
| Browser ke liye webhooks | Pehle poll, baad mein SSE. Webhooks doosre servers ke liye hain |
| Redis write-through | Is scale par cache skip karo. Jodo to chhote TTL ke saath cache-aside aur update par delete |
| Multi-region jawab tha "maine nahi kiya" | Home-region silo design do, phir global database option, phir trade-offs |
| Kahin numbers nahi | Math ki ek slide: users, uploads, rate, data size, 6-mahine hot size |

## Common mistakes

- Arithmetic se pehle Kafka, Kubernetes ya microservices chunna.
- Independent tasks ko parallel ki jagah chain karna.
- Bade files ko web server se guzarne dena.
- Object key ki jagah poora S3 URL store karna.
- Idempotency nahi, isliye retry ya double-click kaam do baar karta hai.
- Browser se baat karne ke liye webhooks use karna.
- Ek status field jisme per-task detail nahi, isliye partial failure sab-ya-kuch-nahi dikhta hai.
- Do alag regional stacks kaafi hon tab do regions sync karna.
- Aise errors retry karna jo kabhi succeed nahi ho sakte.

## Practice questions (jawab dhako, zor se bolo)

1. Tumhare functional aur non-functional requirements kya hain?
2. Din mein kitne jobs aur 6 mahine mein kitna data?
3. File tumhare server se kyun nahi guzarti, aur yeh kaise hota hai?
4. Queue kyun, aur is size par kaun si? Kafka kab use karoge?
5. Alag speed ke teen models kaise chalte hain, aur file status kaise compute hota hai?
6. Paanch failure modes aur har ek ka fix batao.
7. Dashboard ko kaise pata chalta hai ki analysis khatam hua?
8. Purani files ko sasta lekin dhoondhne layak kaise rakhte ho?
9. Single points of failure ke naam lo aur har ek fix karo.
10. India aur US ke liye kaise design karoge?
11. Ise AI coding agent ke saath kaise banaoge?
