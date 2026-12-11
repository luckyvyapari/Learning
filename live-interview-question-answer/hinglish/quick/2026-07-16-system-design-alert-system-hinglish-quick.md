# System Design (Hinglish): Serverless Alert System: Quick Guide

Interview date: 2026-07-16. Tez revision. Poori explanation, tables aur SQL: [hinglish long](../long/2026-07-16-system-design-alert-system-hinglish-long.md) | English: [quick](../../2026-07-16-system-design-alert-system/quick/2026-07-16-system-design-alert-system-quick.md)

Tags: system-design, caching-queues-search, databases-sql

## Main question
"Hamein ek system samjhao jo tumne banaya": **stock-alert system** (har 15 minute alerts, date ke hisaab se on demand, har portfolio ke liye, custom rules ke saath), **Lambda, Elasticsearch, Postgres, Redis** par bana. Phir gehre cross questions.

**Ek line mein jawab:** problem, numbers ke saath requirements, data model, API, ek diagram, before aur after ke saath problems, aage ke steps. Har 5 minute mein ruko.

## Numbers (zor se karo)
- 500 users x 30 se 100 calls = lagbhag **din mein 50,000 calls**, lagbhag 0.6 per second, market open par **peak lagbhag 6 per second**.
- 100 stocks x ghante mein 4 runs x 24 = **din mein 9,600 alerts** (candidate ne 960 kaha: slip).

## Cross questions, point to point

| # | Sawal | Chhota jawab |
|---|---|---|
| 1 | Size karo | Kam traffic, market open par spiky. Correctness aur timing asli problem |
| 2 | CAP? | **Partition tolerance optional nahi.** Har feature ke liye chuno: alerts = **availability** (thoda purana theek), billing aur plans = **consistency** |
| 3 | Lambda vs ECS vs EC2? | Lambda: chhoti team, spiky, independent, per-customer. Containers: steady load, lambe jobs, DB connection pools, **on-prem aur doosre clouds mein portable** |
| 4 | Cold start? | Keep-warm ping hack hai. **Provisioned concurrency**, chhota package, ya **cache se serve** aur Lambda hot path se door |
| 5 | 500 users, 5 PM delivery? | **Queue ke saath fan-out**: scheduler, planner dhoondhta hai kise kya, SQS ya Bull par batches, parallel workers, rate limit, retry, DLQ, **idempotent deliveries table**, deadline alert. Sequential loop nahi |
| 6 | Runtime vs pre-computed? | Aaj ke general alerts Redis mein pre-computed (1 s se kam). Pichhli dates Postgres mein. Purani dates on demand ek baar compute (3 se 4 s). Custom rules = **stored data filter**, recompute nahi. Cache stampede ke khilaf lock |
| 7 | Lambda timeouts? | Pagination, phir parallel calls ki jagah **ek Elasticsearch aggregation**, phir Redis. Long term: **async** (202 plus job id), har external call par timeouts |
| 8 | "Price X hit kare to alert do" | Sirf notify, trading nahi. Rules store, `(ticker, operator, threshold)` par index se **har price update par evaluate**, notifications enqueue, fired mark ya cooldown |
| 9 | Single points of failure? | Redis down: lock ke saath DB par fallback. Postgres: Multi-AZ, replica, RDS Proxy. Cron crash: resumable, idempotent, **deadline tak na ho to alert**. Price API: timeout aur cached aakhri price |

## Data model chhote mein
`users`, `portfolios`, **`portfolio_items (portfolio_id, ticker)`** (join table, array nahi), `alerts (ticker, signal, window_start, window_end, params_hash)`, `user_alert_rules`. General alerts **sabke liye ek baar** compute hote hain.

## Aise role ke baare mein
B2B enterprise, **on-prem aur private cloud installs**, infrastructure as code, kai clouds, agents, ML platform. Taiyaar karo: containers, Terraform, queues, observability, aisa software jo kisi bhi cloud mein chale.

## 10 second mein words
- **CAP:** network split ho to consistent ya available chuno.
- **Cold start:** idle ke baad pehla run slow.
- **Provisioned concurrency:** function ki paid warm copies.
- **Fan-out:** ek event kai chhote jobs.
- **Idempotent:** retry asar dohrata nahi.
- **TTL:** cached value kitni der jeeti hai.

## Zor se bolne ke rules
1. Pehle numbers, aur arithmetic check karo.
2. Sawal saaf na ho to poochho "bhejne ka matlab ya compute karne ka?"
3. Har choice ka trade-off batao (Lambda vs containers).
4. Kisi bhi lambe job ke liye: 202 return, queue, poll.
5. Jab feature ko regulation ya trading chahiye to "sirf notify" bolo.

## Mistakes jo avoid karni hain
- "Users ek desh mein hain isliye partition tolerance nahi chahiye."
- Users ko notify karne ke liye cron plus `for` loop.
- Cold-start ke ek-matra plan ke roop mein keep-warm ping.
- Row ke andar ticker arrays.
- General alerts har user ke liye compute karna.
- Peak traffic par expire hone wala cache.
- Bina pause ke lamba monologue.


## Candidate ne kya kaha (call se) aur farq
| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| 1. Size karo | 500 users, 30-300 calls/day bataye par `100 * 4 * 24` ko galti se 960 alerts/day bola | Arithmetic check karo (9,600/day) aur low-traffic spiky nature highlight karo |
| 2. CAP? | Bola "partition tolerance nahi chahiye kyunki clients US mein hain" | Partition tolerance network split ke liye hai; alerts = AP, billing = CP bolo |
| 3. Lambda vs ECS vs EC2? | Chhoti team aur no-server-management ke liye Lambda chuna, ECS next step kaha | Steady load cost, DB connection pooling aur on-prem portability points jodo |
| 4. Cold start? | Health endpoint ping karne wala keep-warm cron aur partial cache bataya | Ping hack hai (burst par fail); provisioned concurrency aur cache-only hot path bolo |
| 5. 500 users, 5 PM delivery? | Pehle sawal misread kiya, phir sequential Node cron worker bataya (queue planned) | Queue-based fan-out (batches, parallel workers, rate limit, DLQ, idempotency) bolo |
| 6. Runtime vs pre-computed? | 15-min TTL + write-through cache, general cached aur personal on-demand bataya | Stampede lock (single-flight) aur filter-not-recompute point jodo |
| 7. Lambda timeouts? | 20-30s timeouts ko pagination, single ES aggregation aur Redis cache se fix bataya | Long-term async (`202` + job ID) aur external price API timeouts jodo |
| 8. "Price X hit kare to alert do" | Saaf kaha trading nahi sirf notify; vendor rules ya webhook ka planned idea diya | `(ticker, operator, threshold)` index par evaluate-on-price-update + cooldown jodo |
| 9. Single points of failure? | Redis, Postgres, Lambda scaling aur cron crash ginaye | Pre-market deadline heartbeat alert, Multi-AZ aur RDS Proxy jodo |
