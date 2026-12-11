# Screening Round (Hinglish): Project Deep Dive, Search Engine, Events aur Delivery Risk: Quick Guide

Interview date: 2026-06-12. Tez revision. Poori explanation: [hinglish long](../long/2026-06-12-screening-project-deep-dive-search-and-events-hinglish-long.md) | English: [quick](../../2026-06-12-screening-project-deep-dive-search-and-events/quick/2026-06-12-screening-project-deep-dive-search-and-events-quick.md)

Tags: caching-queues-search, databases-sql, system-design

## Main question
Apna haal ka project samjhao (serverless functions plus search database par alerts), phir database choice, real-time alerts, events, CI/CD, aur delivery risk.

**Ek line mein jawab:** left-to-right tasveer aur apni ownership se shuru karo, databases ko **data volume aur query shape** se chuno, alerts ko **data lo, tay karo, deliver karo** mein todo, events ko **idempotent, retries aur DLQ** ke saath banao, aur delivery slip ho to stakeholders ko **jaldi** batao.

## Project story ka shape
Ek line mein product, kisne maanga, teams (data models banati hai, platform consume karti hai), tasveer (dashboard, functions, search DB, price API, config DB, delivery), tumhara hissa, phases aur mahine, performance fixes, number.

## Cross questions, point to point

| # | Sawal | Chhota jawab |
|---|---|---|
| 1 | Kai requests mein stable? | Auto scaling functions, clusters. Monitoring, load test, growth plan jodo. "Abhi tak crash nahi" plan nahi hai |
| 2 | 100 customers ke saath search database kyun? | Data volume aur millions of documents par read-heavy aggregations, full-text aur fuzzy search, shards aur replicas. Customer count nahi |
| 3 | SQL vs NoSQL? | Structured data, joins, transactions ke liye relational. Flexible, bade, search aur events ke liye NoSQL. Dono use karo |
| 4 | Micro front end? | Alag deploy hone wale UI pieces. White-label aur internal dashboards mein components share karne ke liye use hua. Shared library kaafi ho sakti hai |
| 5 | Real-time alerts? | Data lo (batch, cache, stream), tay karo (per-user rules), deliver (email, phir SSE, WebSocket ya push). Dedupe |
| 6 | SSE vs WebSocket? | Ek-tarfa alerts ke liye SSE, simple. Do-tarfa chahiye to WebSocket |
| 7 | Code se cloud? | Actions tests chalaate, har pull request ka preview environment, dev mein merge, production ke liye auto pull request, deploy |
| 8 | Undelivered messages? | At-least-once, idempotent consumers, backoff retries, **DLQ**, success ke baad ack, outbox, queue depth dekho |
| 9 | Delivery ka din, kaam pending? | Jaldi communicate, sabse chhote useful release tak kaato, flag ke peeche phases, expectations reset, cause fix |
| 10 | Caching? | Redis. Kya, TTL, invalidation, down ho to kya |

## Interview mein kya galat gaya
- Pehla jawab lamba aur layers mixed.
- "100 customers" sawal ka jawab history se, reasons se nahi.
- Real-time feed ka vague jawab.
- Event-driven jawab DLQ par khatam.

## 10 second mein words
- **Inverted index:** word se documents ki list.
- **Aggregation:** database mein group aur count.
- **SSE:** server ek HTTP connection par push karta hai.
- **DLQ:** fail hue messages ki parking jagah.
- **Idempotent:** same message do baar, same result.

## Zor se bolne ke rules
1. Pehle tasveer, baad mein details.
2. Access pattern se reason karo.
3. Teen kaam batao: lo, tay karo, deliver.
4. Event jawab kabhi "DLQ" par khatam mat karo.
5. Delay ki report delivery din se pehle.
6. Audio test, dheere bolo.

## Mistakes jo avoid karni hain
- Fashion se database.
- Monitoring nahi.
- Har user ke liye polling.
- Default mein WebSocket.
- Non-idempotent consumers.
- Der se buri khabar.


## Candidate ne kya kaha (call se) aur farq
| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| 1. Kai requests mein stable? | Auto-scaling functions, Docker Swarm, Redis bataya aur kaha "abhi tak crash nahi hua" | Monitoring/alerts, load testing aur 10x growth plan jodo |
| 2. 100 customers ke saath search database kyun? | Choice inherited thi par data volume aur keyword/aggregation use bataya | Inverted index, fuzzy search, shards aur transactions/joins ki limits jodo |
| 3. SQL vs NoSQL? | Structured vs unstructured, vertical vs horizontal aur product-thinking angle diya | Transactions/joins row aur "dono saath use hote hain" jodo |
| 4. Micro front end? | White-label/internal dashboards mein shared components reuse ke liye bataya | Versioning, bundle size trade-offs aur kab shared library kaafi hai bolo |
| 5. Real-time alerts? | Price flag, user rules, abhi emails aur WebSocket/SSE/Firebase plan bataya | Data lo (batch/cache/stream), tay karo aur deliver ko alag-alag samjhao |
| 6. SSE vs WebSocket? | WebSocket/SSE/Firebase options ginaye par SSE vs WebSocket choice crisp nahi ki | One-way alerts ke liye SSE (simple), two-way ke liye WebSocket bolo |
| 7. Code se cloud? | Push -> GitHub Actions tests -> PR preview env -> auto PR to prod -> AWS deploy | Test gates, rollback, env secrets aur IaC ek line mein jodo |
| 8. Undelivered messages? | Kafka "enterprise grade" kaha aur DLQ + manual inspection bataya | At-least-once, idempotent consumers, backoff retries aur outbox jodo |
| 9. Delivery ka din, kaam pending? | Jaldi communicate, re-scope aur feature-flag phases bataye | Expectations reset (naya date) aur root-cause process fix jodo |
| 10. Caching? | Distributed cache ke liye Redis instance bataya | Kya cache hota hai, TTL, invalidation aur Redis down fallback jodo |
