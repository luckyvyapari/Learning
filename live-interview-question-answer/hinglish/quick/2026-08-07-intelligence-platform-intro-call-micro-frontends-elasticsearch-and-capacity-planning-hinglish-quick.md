# Intelligence Platform Intro Call (Hinglish): Micro-Frontends, Elasticsearch aur Capacity Planning: Quick Guide

Interview date: 2026-08-07. Tez revision. Poori explanation aur worked math: [hinglish long](../long/2026-08-07-intelligence-platform-intro-call-micro-frontends-elasticsearch-and-capacity-planning-hinglish-long.md) | English: [quick](../../2026-08-07-intelligence-platform-intro-call-micro-frontends-elasticsearch-and-capacity-planning/quick/2026-08-07-intelligence-platform-intro-call-micro-frontends-elasticsearch-and-capacity-planning-quick.md)

Tags: system-design, react-nextjs-frontend, caching-queues-search

## Main question
"Tumne kaun si problems solve ki? Micro-frontend kya hai? Tumhara platform kaise kaam karta hai? Elasticsearch kaise use kiya?" Phir interviewer ne apni challenge samjhayi: **capacity**.

**Ek line mein jawab:** **problem ek sentence mein batao, architecture aur uske trade-offs ka naam lo, search basics jaano (inverted index, BM25, fuzzy, kNN, hybrid), aur capacity math ko multiplication plus levers ki tarah karo.**

## Capacity math chhote mein
10,000 sources/s x 5,000 tokens x 0.9 naye = 45M tokens/s, lagbhag 3.9 trillion per day, 50 billion per day cap ke khilaf: lagbhag 78 guna zyada. Levers: tiering, de-duplication, sasti filters, chhote models, batching, caching, har stage ka scaling.

## Cross questions, point to point

| # | Sawal | Chhota jawab |
|---|---|---|
| 1 | Koi khaas problem? | Ek-sentence problem, phir decision, phir number ke saath result |
| 2 | Micro-frontend kya hai? | Alag teams ke independent front-end apps, ek site mein compose. Front-end microservices |
| 3 | Kaise banate hain? | Module federation, single-spa, web components, iframes, edge composition |
| 4 | Nuksan? | Duplicate libraries, shared state aur styling, mushkil testing |
| 5 | Kab avoid? | Chhoti team ya chhota product |
| 6 | Elasticsearch kab fit? | Kai documents par tez text search aur aggregations. Transactions ke liye nahi |
| 7 | Exact vs fuzzy? | Term aur match queries, `fuzziness`, analyzers |
| 8 | Matlab se? | Dense vectors, kNN, BM25 ke saath hybrid |
| 9 | Alternatives? | Vector database, Postgres full-text aur pgvector, analytics ke liye ClickHouse |
| 10 | Same naam, alag cheez? | Contextual relevance model ya reranker, plus entity disambiguation |

## Kya galat gaya
- Problem statement der se aaya.
- Micro-frontend jawab dhundhla.
- Inherited Elasticsearch, gehrai kam.
- Switch ki wajah peeche dekhti lagi.

## 10 second mein words
- **Micro-frontend:** kai front-end apps, ek site.
- **Inverted index:** word se documents.
- **BM25:** keyword relevance score.
- **Hybrid search:** keywords plus vectors.
- **Capacity planning:** load se machines.

## Zor se bolne ke rules
1. Pehle problem, phir solution.
2. Har architecture ki cost list hoti hai.
3. Search quality relevance hai, sirf speed nahi.
4. Machines jodne se pehle kaam kam karo.
5. Arithmetic dikhao.
6. Move karne ki wajah bhavishya ki taraf.

## Mistakes jo avoid karni hain
- Problems ki jagah tools.
- Elasticsearch ko ledger banana.
- Estimates mein duplicates ignore karna.
- Andhadhund scaling.
- Freshness monitoring nahi.
