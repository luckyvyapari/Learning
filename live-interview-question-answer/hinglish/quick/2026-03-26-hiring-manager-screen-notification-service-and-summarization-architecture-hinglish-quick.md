# Hiring-Manager Screen (Hinglish): Notification Service Speed-Up aur Summarization Pipeline: Quick Guide

Interview date: 2026-03-26. Tez revision. Poori explanation: [hinglish long](../long/2026-03-26-hiring-manager-screen-notification-service-and-summarization-architecture-hinglish-long.md) | English: [quick](../../2026-03-26-hiring-manager-screen-notification-service-and-summarization-architecture/quick/2026-03-26-hiring-manager-screen-notification-service-and-summarization-architecture-quick.md)

Tags: system-design, ai-llm-agents, caching-queues-search

## Main question
"Page 30 second kyun leta tha, aur 30,000 documents ke liye summarizer kaise banaoge? Kya isko agents chahiye?"

**Ek line mein jawab:** **data ko is hisaab se classify karo ki woh kitna tez badalta hai**, stable hissa precompute aur cache karo, external calls bound karo; **map-reduce plus cache key aur job lock** se summarize karo; **plain pipeline chuno jab tak agla step model decision na maange**.

## Yaad rakhne wala feedback
**"Kyun" poochhne par technology par mat kooda.** Problem dohrao, do sawal poochho (data kitni baar badalta hai, kitna scale, failure ki cost), phir propose karo.

## Cross questions: candidate ne kya kaha aur behtar jawab

| # | Sawal | Candidate ne kya kaha | Behtar / strong jawab |
|---|---|---|---|
| 1 | Kyun chhod rahe ho? | Teen saal baad naya pace aur problems, AI wave ke baad ki speed | Naya pace aur problems. Do sentences mein, kya chahiye batao |
| 2 | 30 second kyun? | 70 fan-out reads plus har ticker ke external price calls, cache cold | Wahi. Samay har hop par naapo |
| 3 | 1 second kaise? | Tuning, pagination, caching, parallel workers ginaye | Schedule par precompute, TTL ke saath cache, price calls batch, bounded pool, pagination |
| 4 | Stable vs live? | Interviewer ne point uthaya, candidate ne fixes ginaye | Pre-market aur long-term alerts stable. Immediate sentiment aur prices live |
| 5 | AI kahan? | Seedha kaha: is feature mein nahi | Wahi. Data aur performance problem |
| 6 | 30,000 documents summarize? | Batches agent flow se, manager aur workers, cache aur guard | Rank, 100 se 200 ke batches, summarize, summaries ko summarize |
| 7 | Duplicate jobs? | In-memory guard, cache | Cache key aur Redis lock. Chalte job se attach karo |
| 8 | Agent chahiye? | Framework memory aur tools deta hai, "na deal breaker na deal maker" (dabaav ke baad) | Nahi: fixed pipeline. Agents tabhi jab agla step model decide kare. Pehle simple batao |
| 9 | Failures? | "Flow drop ho jaata hai" | Timeouts, malformed output, duplicates, stale cache, hallucination, cost, chupchaap drops. Job table aur retries |
| 10 | Cost control? | Report mein nahi | Batches ke liye sasta model, final ke liye strong, sampling, caching |

## Kya galat gaya
- "Kyun" par tools par kooda.
- Company nahi jaanta tha.
- Fixed pipeline ke liye agents propose kiye.
- High-level jawab, failure handling nahi.

## 10 second mein words
- **TTL:** cache entry kitni der rehti hai.
- **Map-reduce:** hisse summarize, phir combine.
- **Idempotent:** do baar barabar ek baar.
- **Fan-out:** ek request se kai parallel calls.
- **Agentic:** model agla step chunta hai.

## Zor se bolne ke rules
1. Pehle problem, tools baad mein.
2. Poochho data kitni tez badalta hai.
3. Sabse simple design pehle.
4. Failure handling ka naam lo.
5. Pehle company ki research.
6. Saaf bolo kahan AI use nahi hua.

## Mistakes jo avoid karni hain
- External API par unbounded parallel calls.
- Invalidation ke bina cache.
- Ek bada prompt.
- Fixed steps ke liye agents.
- Chupchaap job failures.
