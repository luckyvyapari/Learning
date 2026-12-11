# Screening Round (Hinglish): Project Deep Dive, Search Engine, Events aur Delivery Risk: Long Guide

English version: [long](../../2026-06-12-screening-project-deep-dive-search-and-events/long/2026-06-12-screening-project-deep-dive-search-and-events-long.md) | Quick: [hinglish quick](../quick/2026-06-12-screening-project-deep-dive-search-and-events-hinglish-quick.md)

Interview date: 2026-06-12. Ek bade product company mein full-stack role ke liye 45 minute ki **pehli technical screening**. Do interviewers. Candidate **ek project** (serverless functions aur search database par alerts system) samjhata hai, aur interviewers **architecture ownership, database choice, notifications, event-driven design aur delivery risk** par sawal poochhte hain.

Tags: caching-queues-search, databases-sql, system-design

## Guide kaise padhein
Har section mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer** (technical), aur **Candidate ne kya kaha / kya jodna chahiye**. Same project wali related guide: [2026-09-18-screening-alert-latency-and-architecture](../../2026-09-18-screening-alert-latency-and-architecture/long/2026-09-18-screening-alert-latency-and-architecture-long.md).

---

## Words jo chahiye

| Word | Easy matlab |
|---|---|
| **Microservice / micro front end** | Chhoti alag back-end services, ya web UI ke chhote alag deploy hone wale hisse |
| **Search engine database** | Tez text search aur counting ke liye bana database (inverted index) |
| **Inverted index** | Har word se un documents ki list jinme woh hai |
| **Aggregation** | Database ke andar grouping aur counting |
| **Shard / replica** | Data ka ek tukda / ek tukde ki copy |
| **SSE** | Server-sent events: server ek HTTP connection par updates push karta hai |
| **WebSocket** | Do-tarfa live connection |
| **Event-driven** | Services queue ya log ke zariye events bhejkar baat karti hain |
| **DLQ** | Dead-letter queue: baar baar fail hone ke baad messages yahan jaate hain |
| **CI/CD** | Automatic test aur deploy pipeline |

---

## Part 1: Apne project ko samjhao

### Cross Question: "Screen share karo. Haal ka project, tumhara role, kaise plan aur deliver kiya samjhao."

**Yeh asal mein kya poochta hai:** "Kya tum poora system samajhte ho aur tumne khud kya own kiya?"

**Ek strong answer (follow karne layak structure, lagbhag 4 minute):**
1. **Product ek sentence mein:** "Alerts jo investors ko batate hain ki stock strong-buy ya weak-sell zone mein hai."
2. **Requirements kisne diye:** clients ne suggest kiya, founders ne brief kiya, maine plan aur execute kiya (product manager nahi tha, isliye product kaam bhi kiya).
3. **Teams:** data team pipelines aur ML models banati hai. Platform team (meri) products banati hai. Data team apne models ko services ke roop mein deploy karti hai, aur hum unhe **consume** karte hain.
4. **Architecture, left se right:** dashboard, serverless functions par API, search database, third-party price API, relational database mein user config, delivery (abhi email, baad mein push).
5. **Alert function ka input:** ticker, start date, end date, price-enabled flag.
6. **Steps:** search database query karo, data packet lo, function mein **filter aur calculate** karo, optionally price API call karo, signal return karo.
7. **Tumhari ownership:** code kahan rehta hai, services ek-doosre ko kaise call karti hain, buckets, filtering aur calculation, deployment, CI/CD. **Teen phases aur nau se das mahine** mein lagbhag 80 se 85 percent tumne likha, baad mein teen aur engineers jude, aur launch ke baad **performance fixes**.
8. **Numbers ke saath result.**

**Candidate ne kya kaha:** yeh sab, lekin pehla jawab lamba tha aur layers mix kar diye. Interviewers ko "requirement kisne diya" aur "models kisne banaye" poochhna pada tasveer samajhne ke liye. **Pehle tasveer batao**, phir details.

### Cross Question: "Kahan deploy karte ho, aur bahut saari concurrent requests mein stable kaise rehta hai?"

**Ek strong answer:**
- **Serverless functions par APIs** (auto scale), **virtual machines par containers mein front end**, managed cluster par search database, Redis cache.
- **Honest scale:** business-to-business product, lagbhag 100 users, teen clusters, abhi tak koi crash nahi. Problems **client support tickets** (lag) ke roop mein dikhi, aur analysis ke baad fix hui.
- **Behtar:** tickets aane se pehle **monitoring aur alerts** jodo (error rate, latency, CPU), **load test**, aur **agle 10 guna growth ka plan** (kya apne aap scale hota hai, kya badalna padega).

Candidate ne lagbhag yahi kaha. **Monitoring aur load-test point jodo**, kyunki "abhi tak problem nahi" stability plan nahi hai.

### Cross Question: "Cloud kisne chuna? AWS kyun?"

**Ek strong answer:** agar choice inherit ki hai to honest raho, phir wo wajahen do jinse tum sehmat ho: broad managed services, auto scaling functions, startup credits, hiring. Bolo tum kya check karoge (cost, lock-in, region, compliance). Candidate ne kaha yeh inherit hua tha aur credits aur scalability ka naam liya. Theek hai.

---

## Part 2: Databases

### Cross Question 1: "Tumhare lagbhag 100 customers hain. Search database kyun?"

**Yeh asal mein kya poochta hai:** "Kya yeh choice justified hai, ya fashion thi?"

**Ek strong answer:**
- Workload: pipelines dwara dale gaye **documents ki bahut badi volume** (social posts, news), aur **read-heavy queries** jo time ranges par **filter, group aur count** karti hain (ek window mein millions of documents). Pipelines chalne par writes bursts mein aate hain.
- Search engine fit hai: **tez aggregations**, **full-text aur fuzzy search**, shards aur replicas ke saath **horizontal scale**, flexible schema.
- Document database data rakh sakta tha, lekin millions of records par bade aggregations ko zyada clusters aur tuning chahiye hoti. Relational database **structured** data jaise users aur configuration ke liye fit hai.
- **Honest note:** 100 customers wajah nahi hai. **Data volume aur query shape** wajah hain. Candidate ne yeh kaha aur yeh bhi kaha ki choice uske join karne se pehle ho chuki thi.

**Search engine features jinke naam le sako:** **inverted index**, relevance scoring ke saath **full-text search**, **fuzzy matching** (typos), **autocomplete**, **aggregations** (time par counts, averages, histograms), **filters**, **shards aur replicas**, **near real-time indexing**.

**Limits jo batao:** transactions ka system of record nahi, eventual consistency, bahut memory use, mapping aur index design mein savdhani, joins mushkil.

### Cross Question 2: "SQL versus NoSQL: fayde aur nuksan?"

**Ek strong answer:**

| | Relational (Postgres, MySQL) | NoSQL (document, search, key-value) |
|---|---|---|
| Data shape | Structured, kai relations | Flexible, nested, badalta |
| Transactions aur joins | Strong | Limited ya per document |
| Scaling | Pehle vertical, phir replicas aur sharding | Horizontal scale ke liye bana |
| Consistency | Default mein strong | Aksar eventual ya tunable |
| Best for | Users, billing, orders, configuration | Events, logs, search, bade documents, caches |

Candidate ne wahi kaha (structured vs unstructured, vertical vs horizontal) aur **product thinking** angle jodha: data kaise padha jaata hai uske hisaab se chuno, aadat se nahi. **Transactions aur joins** wali row jodo aur "zyadatar real systems **dono** use karte hain", jo uska system karta hai (users aur config ke liye relational, pipeline data ke liye search engine, cache ke liye Redis).

### Cross Question 3: "Micro front end kya hai, aur tumne kyun use kiya?"

**Ek strong answer:** micro front end bade web UI ko **alag banaye aur deploy kiye gaye tukdon** mein todta hai, ek shell mein compose. **Unhone kyun use kiya:** kai dashboards (kuch clients ke liye **white-labeled**, kuch internal) mein ek hi feature kai jagah badalna pad raha tha. Unhone **shared components aur libraries** ko ek code base mein le gaye jise sab dashboards reuse karte hain. **Trade-offs batao:** shared design system versioning, bundle size, runtime composition, aur saaf contracts ki zaroorat. (Shared component library aksar kaafi hoti hai. Sachche micro front ends tab use karo jab alag teams ko independently deploy karna ho.)

---

## Part 3: Real-time alerts aur notifications

### Cross Question: "Jab prices har kuch second mein badalte hain to real-time alerts kaise bhejte ho?"

**Yeh asal mein kya poochta hai:** "Data user tak tezi se kaise pahunchta hai, aur zyada kaam karne se kaise bachte ho?"

**Ek strong answer:**
- **Teen kaam alag karo:** (1) **data lo** (price feed aur signals), (2) **tay karo** (kya koi rule fire hota hai?), (3) **deliver karo** (email, push, in-app).
- **Data lo:** price API bottleneck hai, isliye **sirf zaroorat par pull karo** (yahan sirf jab alert price use karta hai), **tickers batch karo**, aur **cache karo**. Sachche real-time ke liye baar baar polling nahi, **streaming** vendor feed use karo.
- **Tay karo:** naya data aane par **har user ke rules** evaluate karo (jaise "sentiment 50 percent se zyada upar aur buzz badh raha hai"), har user ke liye timer par nahi. Defaults har user ke liye badle ja sakte hain aur relational database mein store hote hain.
- **Deliver:**
  - Pehle phase ke liye **email** (simple, offline bhi kaam karta hai).
  - Agla **in-app live updates**: **SSE** (ek-tarfa, simple, proxies ke through chalta hai), **WebSocket** (do-tarfa, zyada infrastructure), ya **managed push service** (mobile aur web push ke liye Firebase). Candidate ne yeh options plan ke roop mein ginaye. Achha rule: **ek-tarfa alerts ke liye SSE**, WebSocket sirf jab do-tarfa messages chahiye.
  - Email ko hamesha fallback rakho, aur **deduplicate** karo taaki wahi alert do baar na jaye.

**Candidate ne kya kaha:** price flag, user-configurable rule (sentiment, buzz), abhi emails, WebSocket ya SSE ya Firebase planned. Interviewers ko **feed aur decision** zyada saaf samjhana tha.

---

## Part 4: Delivery, events aur AI

### Cross Question: "Developer se cloud tak code kaise jaata hai?"

**Ek strong answer:** push, **GitHub Actions** tests chalaate hain, har pull request ka **apna preview environment** hota hai jise koi bhi test kar sakta hai, development branch mein merge, development se production tak automatic pull request, merge par AWS mein deploy. Candidate ne yeh khud banaya. Jodo: **gates ke roop mein tests**, **rollback**, **environment secrets**, **infrastructure as code**.

### Cross Question: "Kya event-driven architecture use kiya hai? Message deliver na ho to kya hota hai?"

**Ek strong answer:**
- **Events kyun:** slow ya optional kaam (email bhejna, OTP, analytics update) ko request se **decouple** karo taaki main service tez aur independent rahe.
- **Failure handling:**
  - **At-least-once delivery** ka matlab duplicates possible hain, isliye consumers **idempotent** hone chahiye (same message do baar, same result).
  - **Exponential backoff aur jitter ke saath retries.**
  - N failures ke baad inspection aur replay ke liye **dead-letter queue** mein move karo.
  - **Success ke baad hi acknowledge karo.**
  - **Outbox pattern** taaki database change aur uska event ek-doosre se alag kabhi kho na jaye.
  - **Queue depth aur age monitor karo.**
- **Kafka vs simple queue:** Kafka high volume aur kai consumers ke liye **replayable log** hai. Managed queue (SQS, BullMQ) zyadatar task aur email jobs ke liye kaafi hai. Candidate ne kaha Kafka "enterprise grade" hai aur zyada use nahi hua, lekin **DLQ aur manual inspection** sahi describe kiya. **Numbers par based choice** batao.

### Cross Question: "Generative AI ya LangChain use kiya hai? Caching?"

**AI hisse ke liye ek strong answer:** use batao, agent framework ki wajah, aur **guardrails**: structured output, source citation, stored data ka human review, rate limits aur cost. Candidate ne ek open-source civic-information app describe ki jo agents se public pages se elected representatives ke baare mein **public data collect** karke store karti hai. Jodo ki tum **accuracy kaise check** karte ho (sources, validation, manual review).

**Caching:** distributed cache ke roop mein ek **Redis** instance. Jodo kya cache karte ho, TTL, invalidation aur Redis down ho to kya hota hai.

---

## Part 5: Behavioural

### Cross Question: "Delivery ke din bahut kuch pending hai aur requirements poore nahi hue. Kya karte ho?"

**Yeh asal mein kya poochta hai:** "Kya tum risk ko jaldi aur honestly manage karte ho?"

**Ek strong answer (candidate ne teen points diye, yahan zyada ke saath):**
1. **Jaldi aur saaf communicate karo:** kya hua, kya pending, blockers, risks. Koi surprise nahi.
2. **Stakeholder ke saath re-scope:** **sabse chhote useful release** tak kaato (must-have vs nice-to-have).
3. **Phases mein deliver:** pieces ko **feature flag** ke peeche incrementally release karo, taaki integration aur infrastructure issues jaldi dikhein.
4. **Expectations reset:** naya date aur saaf status.
5. **Baad mein:** pata lagao kyun slip hua (estimate, requirement change, dependency) aur process fix karo.

### Doosre chhote sawal

| Sawal | Strong answer ka shape |
|---|---|
| Frontend vs backend role split, khud ko rate karo | Ek split aur har ek mein sabse mushkil problem ka example do. Sirf "10 mein se 8" se bacho |
| Hobbies | Ek asli project, kya seekha, ek non-tech interest |
| Nayi technology ko kaise follow karte ho? | Blogs, communities, phir **mahine mein ek cheez try karo** aur dekho product mein fit hoti hai ya nahi |
| Management mein kitne involved ho? | Time split: code, review, planning. Kisi ko unblock karne ka example do |
| Unse tumhare sawal | Roz ki challenges, tools (AI coding tools, cloud services), roadmap cadence (quarterly), team size aur sites |

**Unhone kya kaha:** quarterly plans, product roadmap, AWS managed services, AI coding tools technology mein naye engineers ko madad karte hain, aur kai shehron mein bada engineering organisation.

---

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| Lamba, mixed pehla project jawab | Ek-sentence product, phir left-to-right tasveer, phir tumhara hissa |
| "100 customers, search database kyun?" | Data volume aur query shape se reason karo, customer count se nahi |
| Stability ka jawab "hum crash nahi hue" | Monitoring, load tests, aur growth plan jodo |
| Real-time feed sawal ka vague jawab | Split karo: data lo, tay karo, deliver. Feed, rule evaluation aur channel ka naam lo |
| Event-driven jawab DLQ par ruka | Idempotency, backoff ke saath retries, outbox, queue metrics jodo |
| Hobby aur trend sawal patle jawab | Har ek ke liye chhota, asli jawab taiyaar rakho |
| Kharab connection par communication slow | Audio test karo, dheere bolo, jawab se pehle sawal dohrao |

## Common mistakes

- Project explanation tasveer ki jagah details se shuru karna.
- Database ko access pattern ki jagah naam se chunna.
- Monitoring ke bina "koi issue nahi" kehna.
- Har user ke liye vendor API poll karna, batch aur cache karne ki jagah.
- SSE kaafi ho wahan WebSocket use karna.
- Event handlers jo idempotent nahi.
- Delay ke baare mein team ko sirf delivery ke din batana.

## Practice questions (jawab dhako, zor se bolo)

1. Apna latest project chaar minute mein, left to right samjhao.
2. Data team aur platform team ke beech kaun kya own karta hai?
3. Is data ke liye search database kyun? Uski limits kya hain?
4. Table mein SQL vs NoSQL, apne system ke example ke saath.
5. Micro front end kya hai aur shared library kab kaafi hai?
6. Real-time stock alerts end to end kaise deliver karoge?
7. SSE, WebSocket ya Firebase: kaun sa aur kyun?
8. Retries aur dead-letter queue wala event-driven flow describe karo.
9. Tumhari team mein pull request production tak kaise pahunchti hai?
10. Delivery ka din hai aur aadha kaam pending hai. Kya kahoge aur karoge?
