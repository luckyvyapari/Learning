# Hiring-Manager Screen (Hinglish): Notification Service Speed-Up aur Summarization Pipeline: Long Guide

English version: [long](../../2026-03-26-hiring-manager-screen-notification-service-and-summarization-architecture/long/2026-03-26-hiring-manager-screen-notification-service-and-summarization-architecture-long.md) | Quick: [hinglish quick](../quick/2026-03-26-hiring-manager-screen-notification-service-and-summarization-architecture-hinglish-quick.md)

Interview date: 2026-03-26. Ek private-equity firm ki nayi AI lab (energy sector) mein **product aur engineering leader** ke saath 28 minute ki **pehle-round baatcheet**. Role: **AI aur retrieval experience wala full-stack engineer**. Ant mein interviewer ka feedback: **"jab maine kyun poochha, tum technology par kood gaye. Pehle problem ko probe karo."** Yeh feedback main sabak hai.

Tags: system-design, ai-llm-agents, caching-queues-search

## Guide kaise padhein
Har sawal mein teen hisse: **Candidate ne kya jawab diya** (asli call se), **Ek strong answer**, aur **Farq / kya jodna hai**.

---

## Words jo chahiye

| Word | Easy matlab |
|---|---|
| **Latency** | Request mein kitna samay lagta hai |
| **Timeout** | Service kitni der tak chal sakti hai uske baad roki jaati hai (serverless function ka hota hai) |
| **Pagination** | Data ek saath ki jagah pages mein return karna |
| **Cache** | Saved results jo kaam dobara kiye bina tezi se return hote hain |
| **TTL** | Cached item kitni der valid rehta hai |
| **Map-reduce summarization** | Chunks ko summarize karo, phir summaries ko summarize karo |
| **Orchestrator / manager agent** | Component jo tay karta hai agla step ya worker kaun chalega |
| **Idempotent job** | Wahi job do baar chalane par same result aur koi duplicate kaam nahi |
| **RAG** | Retrieval-augmented generation |

---

## Part 1: Opening

### Cross Question 1: "Kyun chhod rahe ho? Kya badla hai?"

**Candidate ne kya jawab diya:** teen saal baad naya pace aur nayi problems chahiye. Jab woh juda tha tab AI wave se pehle tha. Ab release speed aur expectations badal gaye, aur woh seekhna chahta hai ki intent ke saath kaise banate hain: product goal samjho aur chalte hue banao. Thode shabdon mein kaha.

**Ek strong answer:** **tum kya chahte ho** uske baare mein bolo: "Teen saal baad mujhe naya pace aur nayi problems chahiye. Jab maine join kiya tab hum AI wave se pehle the. Ab release speed aur expectations badle hain, aur main seekhna chahta hoon ki intent ke saath kaise build karte hain: product goal samjho aur chalte hue banao."

**Farq / kya jodna hai:** **do sentences mein chhota karo, aur batao agla kya chahiye, kya galat hai nahi.**

### Cross Question 2: "Hamare baare mein kya jaante ho?"

**Candidate ne kya jawab diya:** woh jaanta tha ki yeh venture firm hai aur zyada nahi padha tha, kyunki woh **pehle non-technical round ke baad research** karta hai. Interviewer ne yeh note kiya.

**Ek strong answer:** **Har pehli call se pehle 15 minute lagao**: company kya karti hai, AI lab kyun hai, uske baare mein ek smart sawal.

**Farq / kya jodna hai:** na jaanna sabse aasaani se bach sakne wala point-loss hai.

---

## Part 2: Garv wala project: notification service ko tez banana

### Kahani

- **Signals page** jisme teen alert groups (pre-market, short-term, long-term), har row mein ek stock aur ek value: **strong buy, weak buy, weak sell, strong sell**.
- Load time **30 second se zyada** tha (serverless timeout se zyada). **Database tuning**, **pagination** aur **caching layer** ke baad **lagbhag 10 second, phir lagbhag 1 second** hua.
- Slow kyun tha: **70 tickers**, har ek search database se, **plus har ticker ke liye external finance APIs se price lookup**, phir ek decision. Workers **parallel** chalte the, lekin cache shuru mein **missing** tha.

### Cross Question: "30 second kyun lagega? Data to ek hi index se hai."

**Yeh asal mein kya poochta hai:** "Kya tum *kyun* aur *kya badalta hai* par reason kar sakte ho, sirf fixes ginwana nahi?"

**Candidate ne kya jawab diya:** usne jo kiya wo ginaya (tuning, pagination, caching, parallel workers).

**Ek strong answer (diagram mein sochke):**
1. **Samay kahan jaata hai?** Har hop naapo: search query, **external price calls (slow, rate-limited)**, computation, response.
2. **Kya kitni tez badalta hai?** **Pre-market aur long-term alerts dheere badalte hain**, isliye **schedule par precompute aur cache** ho sakte hain. Sirf **immediate sentiment** aksar badalta hai.
3. **Asar ke order mein fix:**
   - Alert buckets ko **scheduled job** mein **precompute** karo aur results store karo (page ek record padhta hai).
   - Price data ko chhote TTL ke saath **cache** karo, price calls **batch** karo (kai tickers ke liye ek request), aur provider slow ho to **last known price par fall back** karo.
   - **Fan-out limit karo**: 70 parallel calls rate limits tod deti hain. Bounded pool use karo.
   - **Partial results jaldi return** karo aur baaki baad mein bharo.
   - Lambi lists ke liye **pagination**.
4. **Result:** user request **cache read** ban jaati hai, lagbhag ek second.

**Interviewer ka point:** "Yeh sab cache ho sakte hain kyunki kuch nahi badalta. Jo asal mein badalta hai wo immediate sentiment aur kuch price signals hain."

**Farq / kya jodna hai:** candidate ke jawab ne fixes ginaye, lekin interviewer ko **reasoning chahiye thi ki kaun sa data stable hai aur kaun sa live**. **Yeh aadat seekho: design chunne se pehle data ko is hisaab se classify karo ki woh kitni tez badalta hai.**

### Cross Question: "Is feature mein AI kahan hai?"

**Candidate ne kya jawab diya:** usne seedha kaha ki **is feature mein AI nahi hai**, yeh data aur performance problem tha; AI summary feature mein hai.

**Ek strong answer:** seedhe bolo: **"Is feature mein nahi. Yeh data aur performance problem thi. AI summary feature mein hai."**

**Farq / kya jodna hai:** bilkul sahi jawab. AI ko aisi jagah mat kheencho jahan uski zaroorat nahi.

---

## Part 3: AI project: summarization engine

### Kahani

Research page par hazaaron documents ek stock ka zikr karte hain. Sentiment se sort karne par negatives page 100 par dub jaate hain. Isliye team ne **summarization engine** banaya: user **ticker, period aur filters** chunta hai, system **documents summarize karta hai aur result email karta hai**, kyunki isme **minutes** lagte hain. **LangChain agents**, **manager agent plus workers**, **ek ही task ke liye duplicate agent runs rokne ke liye in-memory guard**, results **vector database mein store** aur **cache** hue, taaki kal wahi request dobara na chale. Models: **OpenAI models** (pehle mini model, phir naye).

### Cross Question: "30,000 documents kaise summarize karte ho?"

**Candidate ne kya jawab diya:** documents ko batches mein agent flow se bheja, manager agent aur workers ke saath, cache aur guard ke saath.

**Ek strong answer (map-reduce, quality control ke saath):**

```text
request (ticker, period)  -> check cache; if present, return
                          -> check "job already running" lock; if running, attach to it
fetch documents (paged)   -> rank by data quality (source trust, reach) and sentiment balance
chunk into batches of 100-200 -> summarize each batch (parallel, bounded)
repeat on the summaries   -> until one final summary
store result + cache key  -> email the user; show job status in the UI
```

- **Ek bada prompt kyun nahi:** context limits, cost, bahut lambe input par quality girti hai.
- **Selection matter karta hai:** tumhe saare documents nahi chahiye. **Sample ya rank** karo (pehle trusted sources, positive aur negative dono views rakho).
- **Idempotency:** **cache key** (ticker, period, filters, version) aur **job lock** (Redis mein) taaki do clicks do jobs na chalaayein.
- **Failures:** ek batch fail ho to **sirf wo batch retry** karo aur progress save (checkpoints).
- **Cost control:** batch summaries ke liye sasta model, final ke liye strong model.
- **Trust:** summary **documents cite** kare, aur quality check use sample se compare kare.
- **Multilingual:** language detect karo, translate karo ya multilingual model use karo.

**Farq / kya jodna hai:** candidate ka design chal jaata hai, lekin missing hain: ranking aur selection, cache key aur lock, retry per batch, aur citations.

### Cross Question: "Aaj karte to kaise? Mujhe chat nahi chahiye. Sirf summarization."

**Yeh asal mein kya poochta hai:** "Kya tum kaafi hone par simpler tool chunte ho?"

**Candidate ne kya jawab diya:** usne manager aur translator agent wala agent system propose kiya, aur interviewer ne poochha: **"Isme agent kyun chahiye? Kya yeh agentic hona zaroori hai?"** Candidate ne jawab diya ki framework memory aur tool support deta hai, "na deal breaker na deal maker", aur wahi model ko seedha call karke bhi ho sakta hai. **Sahi idea, lekin dabaav ke baad bola.**

**Ek strong answer:** **simple rakho.** **Scheduled ya on-demand job**, **pehle cache**, duplicate runs rokne ke liye **lock**, **map-reduce summarization**, **result store**, **notify**. "**Nahi, isme agents nahi chahiye.** Yeh **fixed pipeline** hai: fetch, batch, summarize, combine. Plain workflow (ya chhote orchestrator ke saath seedha model call) **sasta, test karne mein aasaan aur debug karne mein aasaan** hai. **Agents tabhi use karo jab agla step model ke decision par nirbhar ho** (jaise tools chunna ya goal milne tak loop)."

**Farq / kya jodna hai:** **pehle simple design batao.** Agents ko tabhi justify karo jab zaroori ho.

### Cross Question: "Major failure kahan dikhta hai?"

**Candidate ne kya jawab diya:** usne kaha "flow bas drop ho jaata hai."

**Ek strong answer (list):** model timeout ya rate-limit hota hai, batch **malformed output** return karta hai (schema se validate karo), **duplicate jobs**, **stale cache**, **hallucinated claims** (citations maango), popular tickers par **cost spikes**, **status ke bina drop hua job** (job table aur retries chahiye), aur **email kabhi nahi aata** (retry aur in-app inbox).

**Farq / kya jodna hai:** **status table aur retries jodo.** Sirf "flow drop hota hai" kehna kaafi nahi.

---

## Part 4: Process aur feedback

- **Pay, notice aur doosre offers ke sawal** poochhe gaye aur chhote mein jawab diye gaye (numbers public notes mein mat rakho). **Honesty point:** batao doosra option kya hai aur tum kitne serious ho.
- **Candidate ka sawal** AI team ke baare mein (size, hiring plan) achha tha. Jawab: abhi saat se aath ki team plus partners, lagbhag 15 se 20 tak badhegi.
- **Interviewer ka feedback (sabse keemti hissa):**
  - Jab "**kyun**" poochha gaya (yeh design kyun, yeh tool kyun), candidate **technology par kood gaya**.
  - **Pehle probe karo**: poochho user ko kya chahiye, data kitni baar badalta hai, kitna scale, failure ki cost kya, phir design. Architecture discussion mein **problem aur trade-offs se shuru karo, tools se nahi.**

---

## Kya behtar karein (is interview se)

| Pal | Candidate ne kya kiya | Behtar kadam |
|---|---|---|
| "Kyun" poochne par | Technology par kooda | Problem dohrao, do sawal poochho, phir propose karo |
| Company | Nahi jaanta tha | Call se pehle 15 minute research |
| Fixes | Kya badalta hai bataye bina ginaye | Data ko is hisaab se classify karo ki kitna tez badalta hai, phir class ke hisaab se cache |
| Fixed pipeline | Agents tak pahuncha | Pehle sabse simple design batao, agents sirf zaroorat par justify |
| Jawab | High-level | Flow draw karo aur failure handling ka naam lo |
| Pay aur offers | Dheela jawab | Ek saaf, honest jawab taiyaar rakho |

## Common mistakes

- Problem ki jagah tools se shuru karna.
- External API par bina limit ke fan-out calls.
- TTL ya invalidation plan ke bina caching.
- Hazaaron documents ke liye ek bada prompt.
- Jahan pipeline kaafi hai wahan agents.
- Job table nahi, isliye failures chupchaap.
- Jahan AI use nahi hua wahan AI kehna.

## Practice questions (jawab dhako, zor se bolo)

1. Pehle aur baad ke numbers ke saath performance fix ki kahani batao.
2. Page ka kaun sa data precompute ho sakta hai, aur kaun sa live hona chahiye?
3. Slow ya rate-limited external APIs ke liye kaise design karte ho?
4. Caching aur retries ke saath 30,000 documents ke liye summarizer design karo.
5. Wahi request ke liye duplicate jobs kaise rokte ho?
6. Kya isko agent chahiye? Dono taraf se tark do, phir decide karo.
7. Yeh pipeline kahan fail hota hai, aur har case kaise sambhalte ho?
8. LLM pipeline mein cost kaise control karte ho?
9. Design se pehle interviewer se kya poochte ho?
10. Pehli call se pehle kya research karte ho?
