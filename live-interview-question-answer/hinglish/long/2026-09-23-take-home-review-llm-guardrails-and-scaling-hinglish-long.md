# Take-Home Review (Hinglish): LLM at the Edges, Free-Text Rules aur 10,000 Users: Long Guide

English version: [long](../../2026-09-23-take-home-review-llm-guardrails-and-scaling/long/2026-09-23-take-home-review-llm-guardrails-and-scaling-long.md) | Quick: [hinglish quick](../quick/2026-09-23-take-home-review-llm-guardrails-and-scaling-hinglish-quick.md)

Interview date: 2026-09-23. Ek full-stack **take-home review** (lagbhag 90 minute, teen interviewers). Yeh usi tarah ki wealth-recommendation app ka **pehla review** hai jo baad ke walkthrough mein aata hai ([2026-09-25-take-home-walkthrough-portfolio-allocation](../../2026-09-25-take-home-walkthrough-portfolio-allocation/long/2026-09-25-take-home-walkthrough-portfolio-allocation-long.md)). Yahan focus hai **demo, design choices, LLM ke saath free-text rules, 10,000 concurrent users tak scaling, load testing,** aur core algorithm samjhane mein ek **honest gap**.

Tags: ai-llm-agents, system-design, databases-sql

## Guide kaise padhein
Har section mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer** (technical), aur **Candidate ne kya kaha / kya jodna chahiye**.

---

## Round ka format

1. Chalti hui app ka **demo** (interviewers ne README se bhi chalayi).
2. **Kaise banayi:** decisions aur challenges.
3. **Brief ke ek case se test** (aisa client jiski capacity high lekin tolerance low hai aur jo "20 percent girne par sab bech deta hai").
4. **Design sawal:** free text, scaling, language choice, load testing.
5. **Deep dive:** "weights aur instruments kaise chune gaye?" (candidate ne time maanga aur code padhne ke liye paanch minute ke liye bheja gaya).
6. **Homework:** allocation logic ka **apne words mein** ek-page explanation likho.

Jo words chahiye:

| Word | Easy matlab |
|---|---|
| **Risk capacity** | Insaan kitna nuksan afford kar sakta hai (paisa, horizon, income) |
| **Risk tolerance** | Insaan emotionally kitna nuksan sah sakta hai |
| **Final band** | Capacity aur tolerance ko milane ke baad ka result. Dono mein se kam wala jeetta hai |
| **Instrument universe** | Funds ki allowed list jisme se app chunti hai |
| **Intent parsing** | Chhote LLM se free text ko structured fields mein badalna |
| **Tag / enum** | Har instrument par laga fixed label jaise `tobacco`, `betting`, `esg_high` |
| **Cache stampede** | Jab ek popular cache entry expire hoti hai aur hazaaron requests ek saath database par girti hain |
| **P95** | Woh response time jise 95 percent requests beat karti hain |
| **Load test** | Bahut saare nakli users bhejna taaki pata chale system kahan tootta hai |

---

## Part 1: Demo mein design choices

### 1. "Questions backend se kyun aate hain, front end mein hard-code kyun nahi?"

**Ek strong answer (candidate ne jo kaha, saaf kiya hua):** Questionnaire **versioned data** hai. Har saved result **questionnaire version, scoring version aur allocation-policy version** store karta hai. To tum koi bhi purani recommendation **reproduce** kar sakte ho, versions compare kar sakte ho, aur pata laga sakte ho ki kharab result ek version par sabko affect karta hai ya nahi. Front-end constant yeh history kho deta.

### 2. "LLM kahan use karte ho?"

**Ek strong answer:** **Sirf edges par.** Core (score, band, group weights, instrument pick) **deterministic code** hai, to same answers hamesha same result dete hain. LLM in kaamon ke liye hai: **free text** padhna, **narrative** likhna, aur **guardrails**. Weights tay karne ke liye kabhi nahi.

**Candidate ne kya kaha:** bilkul yahi idea ("LLM edges par taaki same answers par alag output na de"). Lekin **abhi koi LLM integrate nahi hua tha**, aur interviewer ne free text test karke yeh pakda (Part 2 dekho).

### 3. Brief padhna: capacity versus tolerance

Brief ka test case: **high capacity, low tolerance, stable income, 20-saal horizon, bada emergency fund, 20 percent girne par sab bech dega.**

**Sahi reasoning:** insaan risk afford kar sakta hai lekin **ghabra jaayega**. 22 percent girne wala portfolio uske liye manzoor nahi bhale woh survive kar sake. To **final band tolerance se capped hai** (dono mein kam wala), aur result **moderate** hona chahiye, aggressive nahi. App ne lagbhag **35 percent equity** di, jise interviewers ne reasonable kaha.

Aur: "Kya tum derivatives aur leverage samajhte ho?" ka jawab **sophistication** ka sawal hai. Kai regulated markets mein advisor **novice ko complex products nahi bech sakta**, **baatcheet record karni hoti hai** aur baad mein **suitability justify karni hoti hai**. Yeh **compliance** input hai, risk score nahi.

---

## Part 2: Free text aur LLM

### Cross Question: "User likhta hai: 'Koi Vanguard funds nahi', 'semiconductors mein max 10 percent', 'tobacco ya betting kuch nahi'. Maujooda app ise ignore karti hai. Iska design kaise karoge?"

**Candidate ne kya jawab diya:** Candidate ne ek intent-parsing agent, stocks ko fixed enum tags dene wala agent, phir deterministic exclusion filter aur aam cases ke liye keyword fallback suggest kiya (kyunki app mein abhi LLM integrate nahi tha).

**Yeh asal mein kya poochta hai:** "Kya tum soft input ke liye LLM use karte hue hard rules ko hard rakh sakte ho?"

**Ek strong answer (do-step design):**

1. **Chhote, tez LLM se intent parse karo** **structured output** mein (JSON jo schema se match kare):

```json
{
  "exclude_issuers": ["<issuer name>"],
  "exclude_themes": ["tobacco", "betting"],
  "max_exposure": [{ "sector": "semiconductors", "pct": 10 }],
  "prefer_themes": ["low_carbon"],
  "unparsed": []
}
```

2. **Result ko plain code mein apply karo**, model mein kabhi nahi:
   - **Har instrument ko ek baar tag karo** (offline, batch mein) **tags ki fixed vocabulary** se (`tobacco_free`, `no_betting`, `esg_high`, issuer, sector exposure). Review step ya rules check tags validate karta hai.
   - **Exclusion filter:** jinke tags ya issuer match karein unhe hatao. Yeh deterministic query hai.
   - **Exposure caps:** unhe allocation step mein **constraints** ki tarah jodo (sector weight max 10 percent).
3. **LLM ke aas-paas guardrails:**
   - Output ko **schema** se validate karo. Unknown fields drop.
   - Model sirf **restrict** kar sakta hai (exclude, cap, risk kam). Hard rule **dheela** nahi kar sakta ya risk nahi badha sakta.
   - **User ko dikhao kya samjha** ("Hum exclude karenge: X, Y") aur confirm karne do.
   - Raw text, parsed result aur version **log** karo.
   - Jo parse na ho woh `unparsed` mein jaata hai aur dikhaya jaata hai, chupke se ignore nahi hota.
4. **Sasta fallback:** aam cases ke liye free text par keyword aur synonym match (LLM nahi).

**Farq / kya jodna hai:** Core design sahi tha; bas JSON schema validation, user confirmation step ("hum yeh exclude karenge"), aur "LLM sirf restrict kar sakta hai, dheela nahi" guardrail jodna chahiye.

### Cross Question: "Agar instrument list file bilkul hi nahi hoti, to system funds kaise dhoondhta?"

**Candidate ne kya jawab diya:** Candidate ne kaha ki base ke roop mein list chahiye hogi aur tickers propose karne ke liye ek agent use kiya ja sakta hai.

**Yeh asal mein kya poochta hai:** "Kya tum dekhte ho ki data supply design ka asli hissa hai?"

**Ek strong answer:** Price API sirf **known ticker ka data** deta hai. Phir bhi tumhe **maintained instrument universe** chahiye: ek database table jo **official data source ya vendor** se bhari jaye (fund lists jinme type, issuer, fees, size, region, tags), schedule par refresh aur review ho. LLM candidates **suggest** kar sakta hai, lekin insaan ya rules ko unhe **verify** karna hoga, kyunki **LLM ticker gadh sakta hai**. Phir known universe ke liye prices aur metrics fetch hote hain.

**Farq / kya jodna hai:** Agent suggestion sahi idea tha; lekin official vendor universe aur human/rule verification zaroori hai kyunki LLM tickers hallucinate kar sakta hai.

---

## Part 3: 10,000 concurrent users tak scale

### Cross Question: "10,000 concurrent users par sabse pehle kya tootega?"

**Candidate ne kya jawab diya:** Candidate ne third-party data fetch aur caching ko pehla failure point bataya (midnight cache expiry par sab DB par girne ka cache stampede example diya), aur pre-loading, cron refresh, read replicas aur multi-region Kubernetes suggest kiya.

**Ek strong answer (pehle method, phir jawab):**

1. **Request path draw karo** aur slow ya shared hisse mark karo: browser, API, database, **third-party price API**, optional LLM.
2. **Load estimate karo.** Maan lo 10,000 concurrent users har 10 second mein ek request karte hain, to lagbhag **1,000 requests per second**. Questionnaire saves **writes** hain; recommendations **reads plus compute**.
3. **Pehla bottleneck dhoondho:**
   - **Third-party data API** (rate limits, latency, official source nahi): sabse pehle tootega. **Ise kabhi har user request par call mat karo.**
   - **Database connections** (kuch darjan connections ka pool hazaaron requests ke use mein).
   - **CPU** ranking aur scoring code ke liye, agar har request par ho.
   - **LLM calls**, agar jodi jaayein (slow, rate limited, mehngi).
4. **Fixes:**

| Problem | Fix |
|---|---|
| Per-request vendor calls | **Background job** prices aur metrics refresh karta hai (har kuch minute ya daily), DB aur **cache** mein stored |
| Vendor outage | "as of" time ke saath **last good snapshot** serve karo. Pre-loaded history rakho |
| Ek hi pal par cache expiry | **TTLs stagger** karo (random jitter), **expiry se pehle refresh**, **single-flight lock** taaki sirf ek request refetch kare, refresh ke dauran stale serve |
| Connection exhaustion | Connection **pool** plus pooler (PgBouncer ya cloud proxy), chhoti transactions |
| Bahut saari writes | Writes ko **queue** ya batch karo, indexes sirf zaroorat par, reads ke liye **read replicas**, writes ke liye primary |
| Pure compute | **Input hash** se cache (same answers same result), **load balancer** ke peeche API instances scale |
| Global users | Static files ke liye CDN, region-local read replicas, har region ka cache |
| Overload | **Rate limit**, backpressure, graceful errors |

**Farq / kya jodna hai:** Cache stampede example bahut achha tha, lekin multi-region Kubernetes pehla kadam nahi hai; pehle TTL jitter, single-flight lock, stale-while-revalidate, writes queue aur input-hash cache jodo.

### Cross Question: "Is scale par Python sahi language hai? Rust? Node?"

**Candidate ne kya jawab diya:** Candidate ne kaha ki I/O ke liye Rust ki jagah Node/FastAPI (async) kaafi hai, aur maana ki usne kabhi load testing nahi ki hai.

**Ek strong answer:**
- Kaam zyadatar **I/O ka intezaar** hai (database, vendor API). **Async framework** (FastAPI, Node) ise achhe se sambhalta hai. Synchronous worker model ko zyada processes chahiye.
- Shuru karne ke liye **Rust** ki zaroorat nahi. Yeh cost-benefit choice hai, zaroorat nahi.
- Interviewer ka point: **koi sahi ya galat language nahi, sirf "kya yeh us paise ke liye sahi hai jo hum kharch kar sakte hain."** Slow language zyada servers ki cost deti hai, failure nahi. **Pehle naapo.**
- Agar CPU-heavy scoring bottleneck ban jaaye to **precompute** karo ya us function ko tez implementation mein le jao.

**Farq / kya jodna hai:** Async I/O reasoning sahi thi; bas yeh bolna chahiye ki koi bhi language pehle measure karke (cost-benefit) chuni jaati hai, aur load testing (k6) karke bottleneck check karte hain.

### Cross Question: "Kaise pata chalega ki tumhari app kitna sambhal sakti hai?"

**Candidate ne kya jawab diya:** Candidate ne maana ki usne pehle kabhi load testing nahi ki hai, isliye interviewer ne khud container + k6 recipe samjhayi.

**Ek strong answer (interviewer ki recipe, yaad karne layak):**
1. App ko **fixed limits wale container** mein chalao (jaise 1 vCPU aur 1 GB RAM).
2. **k6** jaisa load tool use karo (open source, scriptable, Docker mein chalta hai). Aisi script likho jo **asli user flows mimic** kare (questions lo, answers submit karo, recommendation maango).
3. **Users badhao** aur **P95 latency, error rate, CPU, memory, DB connections** dekho.
4. Woh point dhoondho jahan P95 ya errors kood jaate hain. Maan lo yeh **har container par 500 users** hai. To 10,000 users ko lagbhag 20 containers plus headroom chahiye, **agar database aur doosre shared hisse bhi scale hon**.
5. **App tier** aur **database tier** alag karo aur har ek test karo. Sabse bada bottleneck fix karo, phir test karo.
6. Cost yaad rakho: "paisa daal kar tum hamesha problem hata sakte ho."

**Farq / kya jodna hai:** Honest rehna achha tha; ab apni app ko fixed container limits par k6 se test karke P95 latency, errors aur DB connections ke numbers nikalna seekho.

---

## Part 4: Core-logic deep dive (gap)

Interviewers ne do baar poocha: **(1) answers asset-class weights kaise bane, (2) har weight ke liye instruments kaise chune gaye?**

Candidate ko code padhne ke paanch minute mile, aur usne apne notes se yeh flow dobara banaya:
- Answers se do independent scores (**capacity** aur **tolerance**), har ek 0 se 100, **paanch bands** mein kata hua.
- **Final band = dono mein kam**, phir **hard constraints** use aur cap kar sakte hain (jaise "20 percent girne par bech dega"). Optional free-text signals sirf kam kar sakte hain.
- Final band **woh akeli cheez hai jo allocation step dekh sakta hai** (scoring aur allocation ke beech saaf seema).
- **Allocation:** policy table (version 1) har band ke liye **group targets** deti hai (band 1 mostly bonds aur cash, band 5 mostly equity), phir har group **sleeves mein baanta** jaata hai; bahut chhote sleeves bade mein **fold** ho jaate hain.
- **Selection:** eligible instruments, constraints se filtered, har sleeve ke liye candidate list, **ranking**, positions enforce, narrative text likha, metrics fetch.

**Interviewer ka feedback (honest aur kaam ka):**
- App achhe se kaam karti hai aur **bade private banks** ke use jaisi dikhti hai. Ek raat ke build ke liye achhi quality.
- **Gap domain depth hai.** "Product ka dil yeh hai ki tum questionnaire ko weights mein, phir weights ko funds mein kaise badalte ho." Yeh samjha paana chahiye.
- Koi har line yaad rakhne ki ummeed nahi karta, lekin tumhe **logic aur design aana chahiye**, kyunki AI ne code likha.
- **Homework:** **apne words mein ek-page note**: (1) questionnaire score se allocation tak, (2) instruments kaise chune gaye, aur kaun se doosre tareeke hain aur kaun sa use hua.

**Yeh one-pager kaise taiyaar karein (template):**
1. Inputs aur do scores.
2. Band rule (dono mein kam, caps).
3. Policy table (band se group weights), sleeve split, fold rule.
4. Eligibility aur constraints.
5. Ranking (metrics, directions, weights).
6. Sizing (min, max, redistribute).
7. Save hue versions. Known limits aur next steps.

---

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| Demo mein free-text exclusion ignore hua | Kam se kam simple parse-and-filter banao, ya saaf bolo ki nahi bana aur design dikhao |
| "Abhi LLM nahi" der se bataya | Pehle hi bolo kaun se hisse AI use karte hain aur kaun se nahi |
| Weights aur ranking jaldi samjha nahi paya | Review se pehle ek-page flow taiyaar rakho |
| Kabhi load test nahi kiya | Apni app par ek baar k6 chalao aur numbers quote karo |
| Cache stampede sirf kahani se pakda | Pattern aur uske fixes ka naam lo (jitter, single-flight, stale-while-revalidate) |
| Domain words naye (sleeve, ETF) | Raat se pehle product ki vocabulary seekho |

## Common mistakes

- LLM ko edges ki jagah decision core mein rakhna.
- Model output ko hard rules badalne dena, ya risk badhane dena.
- LLM par ticker gadhne ka bharosa karna.
- Har user request par vendor API call karna.
- Sabke liye ek hi cache expiry time.
- Naapne se pehle technology jodkar scale karna.
- Kabhi load test na chalana, phir numbers ka andaza.
- Capacity aur tolerance ka average lena, kam wala lene ki jagah.

## Practice questions (jawab dhako, zor se bolo)

1. Har result ke saath questionnaire, scoring aur allocation versions kyun store karte ho?
2. Recommendation product mein LLM kahan fit hota hai, aur kahan nahi?
3. Capacity high hai, tolerance low hai. Final band kya hai aur kyun?
4. Free-text exclusions ka design karo ("no tobacco, ek sector mein max 10 percent").
5. Asli duniya mein system ko instrument universe kaise milta hai?
6. 10,000 concurrent users par sabse pehle kya tootta hai? Teen fixes batao.
7. Cache stampede samjhao aur teen fixes.
8. Yahan Python, Node ya Rust? Kya tay karta hai?
9. k6 ke saath load test ko step by step describe karo.
10. Ek minute mein questionnaire score se funds ki list tak chalo.
