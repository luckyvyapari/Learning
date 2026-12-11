# Take-Home Review (Hinglish): LLM at the Edges, Free-Text Rules aur 10,000 Users: Quick Guide

Interview date: 2026-09-23. Tez revision. Poori explanation: [hinglish long](../long/2026-09-23-take-home-review-llm-guardrails-and-scaling-hinglish-long.md) | English: [quick](../../2026-09-23-take-home-review-llm-guardrails-and-scaling/quick/2026-09-23-take-home-review-llm-guardrails-and-scaling-quick.md). Wahi app jo baad ke walkthrough mein hai: [hinglish quick](../quick/2026-09-25-take-home-walkthrough-portfolio-allocation-hinglish-quick.md).

Tags: ai-llm-agents, system-design, databases-sql

## Main question
Apni recommendation app ka demo do, choices samjhao, phir design karo: LLM ke saath free-text rules, 10,000 concurrent users, language choice, load testing. Phir batao weights aur funds kaise chune gaye.

**Ek line mein jawab:** versioned deterministic core, **LLM sirf edges par** schema, tags aur "sirf restrict" rules ke saath, **vendor data cache** karo stampede protection ke saath, scale karne se pehle **k6 se naapo**.

## Jaanne wala flow
Do scores (capacity, tolerance) bands bante hain, **final band kam wala**, caps lagte hain, policy table group weights deti hai, groups sleeves mein baante jaate hain, filter, rank, size, teen versions ke saath save.

## Cross questions, point to point

| # | Sawal | Chhota jawab |
|---|---|---|
| 1 | Questions backend se kyun? | Versioned data. Har result ke saath questionnaire, scoring aur allocation versions store, taaki koi bhi result reproduce ho |
| 2 | LLM kahan use hota hai? | Edges: free text padhna, narrative likhna, guardrails. Weights ya fund picking mein nahi |
| 3 | High capacity, low tolerance? | Dono mein kam jeetta hai. Moderate band, aggressive nahi |
| 4 | Free text: "no tobacco, max 10 percent semis"? | Chhota LLM **JSON schema mein parse**. Instruments **ek baar tag** fixed tags se. **Code** filter aur cap karta hai. LLM sirf restrict. Dikhao aur confirm. Keyword fallback |
| 5 | Instrument file nahi? | Vendor se maintained **universe** chahiye. LLM suggest kar sakta hai, verify zaroori (tickers gadh sakta hai). Prices baad mein |
| 6 | 10,000 users par pehle kya tootta hai? | **Third-party price API**, phir DB connections, CPU, LLM calls |
| 7 | Fixes? | Background refresh plus cache, last good snapshot, pool plus pooler, writes queue, read replicas, input hash se cache, rate limit |
| 8 | Midnight par cache expire? | **Cache stampede**. TTL par jitter, expiry se pehle refresh, **single-flight lock**, stale-while-revalidate |
| 9 | Python, Node ya Rust? | Kaam I/O ka hai. Async framework theek. Koi sahi language nahi, sirf cost. Pehle naapo |
| 10 | Limit kaise dhoondho? | Fixed CPU aur RAM ka container, asli flows ki **k6** scripts, users badhao, **P95**, errors, DB connections dekho. Containers se scale |

## Interview mein kya galat gaya
- App mein LLM nahi tha, free text ignore.
- Code padhe bina weights aur ranking nahi samjha paya (paanch minute ke liye bheja gaya).
- Kabhi load test nahi kiya.
- Domain words naye. Homework: apne words mein ek page.

## 10 second mein words
- **Intent parsing:** LLM text ko structured fields mein badalta hai.
- **Tag:** instrument par fixed label.
- **Stampede:** cache expire hone ke baad bahut saari requests database par girti hain.
- **Single-flight:** ek request refetch karti hai, baaki wait karti hain.
- **P95:** woh time jise 95 percent requests beat karti hain.
- **Suitability:** kya yeh product is client ke liye sahi hai.

## Zor se bolne ke rules
1. Batao kaun AI use karta hai aur kaun nahi.
2. LLM restrict kar sakta hai, dheela kabhi nahi.
3. Har user request par vendor API kabhi call mat karo.
4. Pehle number: 10,000 users lagbhag 1,000 requests per second.
5. Naapo, phir scale.
6. Ek-page flow taiyaar rakho.

## Mistakes jo avoid karni hain
- LLM decision core mein.
- LLM ke tickers par bharosa.
- Sabke liye ek TTL.
- Naapne se pehle technology.
- Capacity aur tolerance ka average.
- Load test ke numbers nahi.


## Candidate ne kya kaha (call se) aur farq
| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| 1. Questions backend se kyun? | Questionnaire versioned data hai aur LLM integration ke liye backend se laaya bataya | Reproducibility (questionnaire + scoring + policy versions) aur crisp bola ja sakta tha |
| 2. LLM kahan use hota hai? | Bola "LLM sirf edges par" taaki deterministic core same output de; par app mein LLM nahi tha | Pehle hi batao kya implemented hai aur kya planned hai |
| 3. High capacity, low tolerance? | Test case mein ~35% equity (moderate) aayi; derivatives compliance par naya seekha | Suitability aur regulatory constraint (dono mein kam wala jeetta hai) saaf bolo |
| 4. Free text: "no tobacco, max 10 percent semis"? | Intent-parsing agent, fixed enum tags, exclusion filter aur keyword fallback bataya | Schema validation, user confirm step aur "LLM sirf restrict kar sakta hai" jodo |
| 5. Instrument file nahi? | Base list ki zaroorat aur ticker propose karne ke liye agent suggest kiya | Official vendor universe aur human/rule verification jodo (LLM ticker gadh sakta hai) |
| 6-7. 10,000 users / Fixes? | Third-party API aur cache ko pehla bottleneck bataya, par multi-region K8s jaldi bola | Pehle vendor cache, DB pool, writes queue aur input-hash cache bolo |
| 8. Midnight par cache expire? | Midnight expiry par sab DB par girne ka cache stampede example sahi diya | Pattern ka naam aur TTL jitter, single-flight lock, stale-while-revalidate jodo |
| 9. Python, Node ya Rust? | I/O ke liye Node/FastAPI async sahi bataya; maana load testing nahi ki | Cost-benefit measurement aur CPU bottleneck par precompute ka zikr jodo |
| 10. Limit kaise dhoondho? | Honest raha ki kabhi load testing nahi ki | Fixed container + k6 user flows + P95/error/DB connection metrics recipe seekho |
