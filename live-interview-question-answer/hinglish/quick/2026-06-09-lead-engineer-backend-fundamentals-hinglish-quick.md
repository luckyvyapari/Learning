# Lead Engineer (Hinglish): Backend Fundamentals: Quick Guide

Interview date: 2026-06-09. Tez revision. Poori explanation: [hinglish long](../long/2026-06-09-lead-engineer-backend-fundamentals-hinglish-long.md) | English: [quick](../../2026-06-09-lead-engineer-backend-fundamentals/quick/2026-06-09-lead-engineer-backend-fundamentals-quick.md)

Tags: databases-sql, system-design, node-backend-api

## Main question
"Sabse challenging cheez jo banai?" (Lambda, Elasticsearch, Redis par stock alert system), phir **fundamentals**: Lambda, SQL vs NoSQL, sharding, failover, CAP.

**Ek line mein jawab:** project 5 steps mein pehle aur baad ke numbers ke saath, phir har fundamental ke liye precise one-line definitions.

## Project story (5 steps)
Problem, numbers, design, mushkil aur fix (pagination aur ek aggregation se **30 s se 10 s**, phir Redis cache), agla step.

**Alerts users tak kaise pahunchte hain:** general alerts **ek baar** compute hote hain aur cache se shared. Personal alerts = JWT se user ke saved rules ke saath shared set ko **filter**. Browser **poll** karta hai (behtar karne ke liye ETag ya SSE).

## Cross questions, point to point

| # | Sawal | Chhota jawab |
|---|---|---|
| 1 | Lambda ke nuksan? | 15-minute limit, cold starts, stateless, DB connection exhaustion (RDS Proxy), steady high load par mehnga, size limits, lock-in. Lambda schedule par **chal sakta hai** |
| 2 | Cold start? | Nayi environment start honi padti hai. Idle time badalta hai (**15 min maximum run time hai, idle time nahi**). Fix: **provisioned concurrency**, chhota package, hot path par cache, keep-warm ping (sirf ek warm) |
| 3 | Lambda concurrency? | Ek saath chalti copies. **Reserved** = guarantee aur cap. **Provisioned** = pre-warmed. Zaroori = **rate x duration** (50 per s x 0.5 s = 25) |
| 4 | SQL ya NoSQL? | Queries, transactions aur scale par decide, "structured vs unstructured" nahi. SQL: relations, ACID. NoSQL: key access, bahut writes, flexible shape. Postgres se shuru |
| 5 | NoSQL joins ke bina scale kaise? | Nodes mein **key se partition**. Related data ek saath store (denormalize ya embed) |
| 6 | Partitioning vs sharding? | **Partitioning table todta hai** (ek server, range ya hash se). **Sharding data ko servers mein** shard key se todta hai. Dono aksar horizontal. Sharding column-wise **nahi** |
| 7 | Failover database? | Primary plus standby (synchronous, doosra zone). Health checks, **promote**, endpoint move, **purane primary ko fence** (split brain nahi), standby rebuild, test. **RPO** = data loss, **RTO** = downtime |
| 8 | CAP? | Partitions hongi hi. **Partition ke dauran consistency ya availability chuno.** "Hamesha koi do" nahi |
| 9 | CAP mein MongoDB? | Default **CP**: replica set mein ek primary, majority chahiye, kat jaaye to step down. Tunable (read aur write concerns) |

## 10 second mein words
- **Provisioned concurrency:** function ki paid warm copies.
- **Shard key:** field jo tay karti hai row kaun se server par hai.
- **Split brain:** ek saath do primaries. Purane ko fence karo.
- **RPO / RTO:** data jo kho sakta hai / time jitna down ho sakte ho.
- **ACID / BASE:** strict / baad mein settle.

## Zor se bolne ke rules
1. Pehle do tarah, phir details (general vs personal alerts).
2. Har fundamental ke liye one-line definition, phir ek example.
3. Pakka na ho: "Maine use nahi kiya, main aise reason karunga", phir reason karo.
4. Har project fix ke liye ek number batao.
5. Project story 5 minute tak. Fundamentals ke liye time chhodo.

## Mistakes jo avoid karni hain
- CAP "koi bhi do chuno" ke roop mein.
- Sharding ko column splitting kehna.
- MongoDB ko AP kehna.
- "Cron ko VM chahiye, Lambda nahi."
- Cold start "15 minute baad".
- Fencing aur test ke bina failover plan.
- "Pakka nahi" kehkar ruk jaana.
