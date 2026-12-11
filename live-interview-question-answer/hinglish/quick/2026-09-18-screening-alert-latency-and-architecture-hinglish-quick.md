# Screening Round (Hinglish): Alert Latency, Lambda aur Monolith vs Microservices: Quick Guide

Interview date: 2026-09-18. Tez revision. Poori explanation: [hinglish long](../long/2026-09-18-screening-alert-latency-and-architecture-hinglish-long.md) | English: [quick](../../2026-09-18-screening-alert-latency-and-architecture/quick/2026-09-18-screening-alert-latency-and-architecture-quick.md)

Tags: system-design, caching-queues-search, behavioral-hr

## Main question
"Apne sabse zaroori technical decisions batao: problem, options, choice." Phir Lambda, monolith vs microservices, product-thinking story, career fit.

**Ek line mein jawab:** ek deterministic **rule-book alert pipeline** jiski latency kuch dus second se lagbhag 1.5 second tak aayi **queries batch karke, parallel chunk karke, aur Redis mein precompute karke**, Lambda par, **pehle monolith, evidence milne par services**.

## System jo draw karna hai
Fixed stock universe, sources ingest, ML sentiment, Elasticsearch mein numbers, price service, **rule book** signals banati hai, **per-user config** read time par lagti hai, dashboard plus queue se email. **Signal path mein AI nahi.**

## Latency fixes order mein
1. **N+1 queries** se **ek aggregation query**, batched price call.
2. List **chunk** karo (har page lagbhag 33), **parallel** chalao, har ek ke aate hi render.
3. **Har 15 min cron** se **Redis mein, TTL 15 min**. Lagbhag **1.5 s**.

## Cross questions, point to point

| # | Sawal | Chhota jawab |
|---|---|---|
| 1 | Sabse badi latency? | Per-item queries aur third-party price calls. Batch, chunk, precompute, cache |
| 2 | Cache mein race conditions? | **Stampede**, **torn update** (versioned key swap), shared keys mein per-user data, failed refresh (last good copy), do refresh jobs (lock) |
| 3 | Alerts mein AI kyun nahi? | Galat signal matlab galat investment. Rules exact aur auditable. AI sirf alag assistant mein |
| 4 | Per-user thresholds? | Shared numbers store. Signal compute karte waqt har user ka config lagao. Cache keys mein config version |
| 5 | Data source licence? | Commercial terms check. Licensed vendor. Ek adapter taaki swap ho sake |
| 6 | Lambda kyun? | Servers nahi, auto scale, use ke hisaab se payment, independent jobs ke liye. Limits: 15-minute max, cold starts, DB connections, trigger chahiye |
| 7 | Lambda par cron? | **Scheduler Lambda ko trigger** karta hai (EventBridge). Woh chalta nahi rehta. Lambe ya steady jobs ke liye containers |
| 8 | Monolith ya microservices? | **Pehle modular monolith.** Independent scaling, isolation, alag team ya runtime ke liye extract, observability se dikhe |
| 9 | Non-technical wajahen? | Team size aur skills, business model, time to market, compliance, hiring |
| 10 | Product story? | Dashboard par pehle alerts. Clutter kaato. 10,000 documents ke liye summariser. Number jodo |

## Interview mein kya galat gaya
- "Race conditions nahi" aur "cron Lambda mein nahi chal sakta" dono bahut absolute the.
- Equities ke alawa asset classes par kamzor.
- Product story mein numbers nahi.

## 10 second mein words
- **N+1:** sabke liye ek ki jagah har item ke liye ek query.
- **TTL:** cache ki umr.
- **Stampede:** key expire hone par bahut saare rebuilds.
- **Rule book:** fixed rules, model nahi.
- **Modular monolith:** ek deploy, andar saaf modules.

## Zor se bolne ke rules
1. Pehle ek page par system draw karo.
2. Pehle aur baad ke numbers do.
3. Pattern aur trade-off ka naam lo.
4. Kabhi "koi problem nahi" mat bolo: jo cases check kiye woh ginwao.
5. Pehle 90 din ke baare mein poochho.

## Mistakes jo avoid karni hain
- Har request par bhaari calculation.
- Failure plan ke bina cache.
- Jahan exactness chahiye wahan AI.
- Bahut jaldi microservices.
- Bina licence ka data feed.


## Candidate ne kya kaha (call se) aur farq
| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| 1. Sabse badi latency? | Aggregation query fix, parallel chunking aur cron + 15-min Redis TTL se ~1.5s bataya | N+1/cache-aside patterns ka naam aur "updated at" freshness trade-off jodo |
| 2. Cache mein race conditions? | Kaha "flow kaafi linear hai, koi race condition nahi aati" | Cache stampede, torn updates (versioned key swap), per-user keys aur fallback jodo |
| 3. Alerts mein AI kyun nahi? | Saaf kaha galat signal se galat investment ho sakta hai, isliye deterministic rule book hai | Bilkul sahi; AI sirf alag research assistant mein rakhne ka decision strong tha |
| 4. Per-user thresholds? | Shared numbers DB mein rakhkar user config ke hisaab se signal compute karna bataya | Cache keys mein user aur config version shamil karne ka point jodo |
| 5. Data source licence? | Provider badalne ke baad valid key aur commercial licence hone ki baat ki | Vendor ko adapter ke peeche rakhne aur storage terms verify karne ka point jodo |
| 6. Lambda kyun? | Server cost/maintenance bachane aur independent ~30s jobs ke liye Lambda bataya | 15-min limit, cold starts aur DB connection pooling trade-offs bhi bolo |
| 7. Lambda par cron? | Galat kaha ki "cron Lambda mein nahi chal sakta" | EventBridge scheduler Lambda trigger kar sakta hai; bas persistent process nahi rehta |
| 8. Monolith ya microservices? | Monolith-first, latency/DB bottlenecks par extract aur auth microservice bataya | Distributed debugging aur data consistency ke early-split risks bhi jodo |
| 9. Non-technical wajahen? | Team size aur operational load ka zikr kiya | Business model, compliance isolation, time-to-market aur hiring bhi jodo |
| 10. Product story? | Alerts-first dashboard aur ~10k docs ke liye multi-agent summariser prototype bataya | Before/after numbers (jaise 20 min se 2 min aur adoption) jodna baaki tha |
