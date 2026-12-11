# Intelligence Platform Intro Call (Hinglish): Micro-Frontends, Elasticsearch aur Capacity Planning: Long Guide

English version: [long](../../2026-08-07-intelligence-platform-intro-call-micro-frontends-elasticsearch-and-capacity-planning/long/2026-08-07-intelligence-platform-intro-call-micro-frontends-elasticsearch-and-capacity-planning-long.md) | Quick: [hinglish quick](../quick/2026-08-07-intelligence-platform-intro-call-micro-frontends-elasticsearch-and-capacity-planning-hinglish-quick.md)

Interview date: 2026-08-07. Ek **consumer-intelligence platform** (social media, video aur web se public data collect karta hai, models se analyze karta hai, aur bade consumer brands ke liye organize karta hai) ke senior engineer ke saath 25 minute ki **pehli call**. Interviewer jaanna chahta tha ki candidate ne **kaun si problems solve ki**, phir poochha **micro-frontend kya hai**, **candidate ka main platform kaise kaam karta hai**, **kyun switch**, aur **Elasticsearch gehrai mein** (exact vs fuzzy search, custom embeddings, alternatives). Candidate ke apne sawal "chhe mahine mein challenge kya hai" ko interviewer se **bahut achha capacity-planning jawab** mila, jise yeh guide worked example banata hai.

Tags: system-design, react-nextjs-frontend, caching-queues-search

## Guide kaise padhein
Har section mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer**, aur **Candidate ne kya kiya / kya jodna chahiye**.

---

## Words jo chahiye

| Word | Easy matlab |
|---|---|
| **Micro-frontend** | Alag se bane aur deploy hue front-end hisson se bana web app |
| **Module federation** | Build feature jo runtime par doosre apps ke hisse load karta hai |
| **Inverted index** | Har word se un documents tak ka map jinme woh hai |
| **BM25** | Standard keyword relevance score |
| **Fuzzy search** | Chhote spelling farq wale words ko match karna |
| **Dense vector / kNN** | Embeddings se matlab ke hisaab se search |
| **Hybrid search** | Keyword score plus vector score ek saath |
| **Contextual relevance** | Kya yeh result us cheez ke baare mein hai jo maine socha, ya sirf wahi word? |
| **Capacity planning** | Expected load ke liye zaroori machines ka hisaab |

---

## Part 1: "Tumne kaun si problems solve ki hain?"

### Yeh asal mein kya poochta hai

"Kya tum **problem statement** saaf describe kar sakte ho, sirf technology list nahi?"

### Ek strong answer (problem, cause, decision, result)

**Candidate ki pichhli job se example (B2B2C returns product):**
- **Problem:** har business client **badlav** chahta tha (theme, flows). Product managers calls mein aate aur cheezein **haath se edit** karte. **Kai repositories** the aur code idhar-udhar bikhra tha. End customers bhi returns ke liye app use karte.
- **Decision:** **micro-frontend** architecture aur **shared component library**, taaki har client ki screens shared parts se **runtime par assemble** hon.
- **Result:** ek number do (client onboarding dino se ghanton mein).

**Current job se example:** **alerting system**: services data pull karti hain, ek model step alerts banata hai, aur users unhe dashboard par aur **email** se **har 15 minute** dekhte hain. End to end banaya: UI design, front end, **serverless functions**, market data ke liye Node microservice, ek FastAPI service, **cron jobs**, aur **Kafka** jodne ka plan.

**Tip:** interviewer ne dabaya "**wahan problem statement kya hai?**" Solution describe karne se pehle problem **ek sentence mein** taiyaar rakho.

---

## Part 2: "Micro-frontend kya hai?"

### Yeh asal mein kya poochta hai

"Kya tum us architecture ko samajhte ho jo tumne banane ka claim kiya?"

### Ek strong answer

**Definition:** **micro-frontend** bade web app ko **chhote front-end apps** mein todta hai jinke **alag teams** maalik hain, jo **alag se build aur deploy** hote hain, aur user ke liye **ek page ya ek site** mein **compose** hote hain. Yeh **microservices ka front-end version** hai.

```text
Shell / host app (routing, auth, layout, shared design system)
   |-- loads "catalog" app   (team A, own repo and deploy)
   |-- loads "checkout" app  (team B, own repo and deploy)
   |-- loads "returns" app   (team C, own repo and deploy)
```

**Banane ke tareeke:**

| Tareeka | Kaise | Note |
|---|---|---|
| **Module federation** (Webpack ya similar) | Remote modules runtime par load | Libraries share karta hai, React mein sabse aam |
| **single-spa** ya orchestrator | Route ke hisaab se apps mount aur unmount | Candidate ko yaad aaya "orchestrator" |
| **Web components** | Framework-neutral custom elements | Frameworks mix karne ke liye achha |
| **iframes** | Poora isolation | Simple lekin bhaari aur awkward |
| **Server-side ya edge composition** | Server ya CDN par HTML assemble | SEO aur speed ke liye achha |

**Fayde:** independent releases, team autonomy, **mixed technologies**, chhota blast radius. **Costs:** **duplicate libraries aur bade bundles**, **shared state aur styling** mushkil, **consistent design** ko shared component library chahiye, **mushkil testing aur debugging**, aur **zyada infrastructure**. **Kab nahi use karein:** chhoti team ya chhota product.

**Candidate ne kya kaha:** kai apps aur components milkar ek experience banate hain; independent teams ek flow own karti hain; ek **orchestrator** tha; repositories alag the lekin ek site mein serve hue; pieces **independently deploy** hote hain. **Sahi idea.** Module federation naam se, shared dependencies aur trade-off list jodo.

---

## Part 3: "Tumhara main platform kaise kaam karta hai?"

### Ek strong answer (flow jo draw kar sako)

```text
sources: social platforms, search-trend data, news API
   -> collectors (scheduled functions / workers)
   -> sentiment and buzz models (in-house, moving toward LLMs)
   -> search database (documents, aggregates)
   -> product features: alerts, charts, reports, summaries
   -> dashboards and email for the client
```

Candidate ne har stock ke liye **10,000 se 20,000 documents summarize** karna bhi bataya, ek **asynchronous process** jo **clients ke liye report** par khatam hoti hai. **Key engineering points jodo:** idempotent collectors, source APIs ke rate limits, **de-duplication**, backfills, aur **data freshness ki monitoring**.

---

## Part 4: Elasticsearch gehrai mein

### Cross Question 1: "Yeh kis kaam mein achha hai, aur tumne ispar kya banaya?"

**Candidate ne kya jawab diya:** Candidate ne kaha ki unki company mein sab kuch Elasticsearch par hi bana hai kyunki woh isse primary database ki tarah use karte hain; keyword search aur complex nested aggregations ke liye tez hai, lekin base layer banane mein kam comfortable hai (queries optimize kar sakta hai).

**Ek strong answer:**
- Elasticsearch **inverted indexes** par bana **distributed search aur analytics engine** hai. Yeh bade document sets par **full-text search**, **filters**, aur **aggregations** (time ke saath counts aur trends) mein mazboot hai.
- **Tab use karo jab:** tumhe **kai text documents tezi se dhoondhne aur aggregate** karne ho (jaise "pichhle 24 ghante mein is company ka zikr karne wale saare documents, ghante aur source ke hisaab se grouped").
- **Fit nahi jab:** tumhe **strong transactional consistency**, kai **joins** chahiye, ya tum paise ka system of record ho. Uske liye relational database use karo, aur Elasticsearch ko usse fed **search index** maano.

**Farq / kya jodna hai:** Honest jawab tha; lekin inverted index, sharding, aur yeh clear karna ki Elasticsearch transactional primary DB ki jagah search index ke roop mein best fit hota hai, jodna chahiye tha.

### Cross Question 2: "Exact search ya fuzzy search? Koi custom embeddings?"

**Candidate ne kya jawab diya:** Candidate ne bataya ki woh fuzzy aur full-text search use karte hain, lekin custom embeddings use nahi kiye kyunki setup pehle se inherited tha.

**Ek strong answer:**
- **Exact aur structured:** `term` aur `match` queries, date aur source se filters.
- **Fuzzy:** `fuzziness` setting chhote spelling farq sambhalti hai. **Analyzers** (tokenizing, lower-casing, stemming, synonyms) tay karte hain "match" kya hota hai.
- **Matlab ke hisaab se:** Elasticsearch **dense vectors aur kNN** support karta hai, isliye tum **embeddings** store kar sakte ho aur behtar relevance ke liye keyword scoring ke saath mila sakte ho (**hybrid search**).
- **Relevance:** keyword scoring **BM25** hai; boosts, filters aur **reranking** models se tune karo.

**Farq / kya jodna hai:** Inherited hone ki wajah batana theek tha; aage bolna chahiye ki contextual matching ke liye dense vectors/kNN aur BM25 ke saath hybrid search kaise jodoge aur labelled set par measure karoge.

### Cross Question 3: "Agar Elasticsearch nahi, to kya use karoge?"

**Candidate ne kya jawab diya:** Candidate ne bataya ki long-format news aur social data ke liye vector DB se alag Elasticsearch keyword/aggregation ke liye use hota hai, aur inherited choice hone ki wajah se alternatives par deep comparison nahi diya.

**Ek strong answer:** kaam par depend karta hai.
- **Sirf vector similarity:** vector database (ya apne database ke andar vector index).
- **Relational database ke andar halka search:** Postgres full-text search (aur `pgvector`).
- **Bade event data par analytics:** ClickHouse jaisa column store.
- **Managed search:** hosted search service jab clusters chalana nahi chahte.

**Farq / kya jodna hai:** Use case ke hisaab se alternatives (vector similarity ke liye vector DB/pgvector, light search ke liye Postgres FTS, analytics ke liye ClickHouse) saaf bolna chahiye.

---

## Part 5: Capacity sawal (is call ki sabse achhi seekh)

Jab candidate ne poochha "yeh role chhe mahine mein kaun si challenge solve karega?", interviewer ne jawab diya:

- **Compute aur data capacity.** Model inference aaj **lagbhag 50 billion tokens per day** par capped hai.
- **Target:** **10,000 sources per second** track karna (URLs aur social handles).
- **Average input:** har source par lagbhag **5,000 tokens**, naye aur purane views ke beech lagbhag **10 percent overlap**.
- **Sawal:** pipeline ke **har hisse** ko kaise scale karoge, aur sources se machines tak ka **math** kya hai?
- **Doosri mushkil problems:** **video understanding**, aur **contextual relevance model** (company naam ki search nadi ya jungle bhi laati hai jiska wahi naam ho; **sarcasm** ise badtar karta hai jab caption, video aur on-screen text asehmat hon).
- **Summary:** "yeh sab **capacity** ke baare mein hai: ek region se das tak scale karna."

### Worked example (taaki interview mein kar sako)

```text
New tokens per second   = 10,000 sources/s x 5,000 tokens x 0.90 (new content) = 45,000,000 tokens/s
New tokens per day      = 45,000,000 x 86,400 s                                  = about 3.9 trillion tokens/day
Current cap             = 50 billion tokens/day
Gap                     = 3.9 trillion / 50 billion                              = about 78 times today's capacity
```

**Is number ke saath kya karte ho:**
1. **Pehle target ko challenge karo.** Kya har source **har second** chahiye? **Priority tiers** use karo: hot sources aksar, baaki ghante mein ek baar.
2. **Model se pehle tokens kam karo:** de-duplicate, unchanged content skip (hash), mehnge model se pehle **sasti filters** (language, relevance, spam), **truncate** ya summarize.
3. Pehle pass ke liye **chhote ya distilled models**, mushkil cases ke liye hi bada model.
4. Inference **batch aur cache** karo; models **quantize** karo; **spot ya reserved capacity** use karo.
5. **Har stage ko uske bottleneck se scale karo:** crawlers (network), parsers (CPU), inference (GPU), storage (disk aur index), search (memory).
6. **Naapo:** har machine par tokens per second, har million tokens ki cost, queue depth, end-to-end latency.
7. **Regions:** stages replicate karo aur data source ki location se route karo.

Yeh "capacity" ko chinta se **multiplications ki chain aur levers ki list** mein badal deta hai. Iski practice karo.

---

## Part 6: Motivation aur fit

### "Switch kyun?"

**Ek strong answer:** "Maine jaldi join kiya aur bahut seekha. Ab mujhe **tez decisions aur tez priorities** chahiye, aur **un mushkil technical problems zyada** jaise aapne describe ki. Main wahan kaam karna chahta hoon jahan **har engineer product engineer hai**." (Candidate ne kaha company ki raftaar dheemi ho gayi thi aur priorities hamesha sahi nahi thi. **Ise bhavishya ke baare mein rakho**, beete kal ke nahi.)

### "Aage kya chahiye?"

Candidate **technology aur product ka intersection** chahta hai: client ki zaroorat samajhna aur fit product banana, saath mein **AI product management** seekhna. Interviewer ne jawab diya: **product manager role nahi hai; har engineer product engineer hai**, jo use suit karta hai. **Achha fit statement:** "Main bilkul aise hi kaam karna pasand karta hoon."

---

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| Problem statement der se aaya | Solution se pehle problem ke liye ek sentence |
| Micro-frontend jawab dhundhla | Module federation, shared libraries, trade-offs ka naam lo |
| Elasticsearch inherited | Analyzers, BM25, fuzziness, kNN aur hybrid search seekho |
| Capacity math nahi | Token aur machine arithmetic ki practice |
| Switch ki wajah dheemi raftaar | Bhavishya ki taraf dekhti wajah |
| Jawabon mein kai tukde | Structure use karo: problem, cause, decision, result |

## Common mistakes

- Problem ki jagah tools describe karna.
- Elasticsearch ko transactions ka primary database maanna.
- Sirf speed dekhna, relevance quality ignore karna.
- Kaam kam karne se pehle machines se scale karna.
- Token estimates mein overlap aur duplicates bhoolna.
- Data freshness ki monitoring nahi.

## Practice questions (jawab dhako, zor se bolo)

1. Problem story batao: problem ka ek sentence, decision ka ek, result ka ek.
2. Micro-frontend kya hai, aur kab avoid karoge?
3. Ise banane ke do tareeke batao aur har ek ka ek nuksan.
4. Elasticsearch kab sahi choice hai, aur kab nahi?
5. BM25 kya hai, aur hybrid search kya hai?
6. Results mein "Amazon the company" aur "Amazon the forest" kaise alag karoge?
7. 10,000 sources per second, har ek 5,000 tokens ka capacity math karo.
8. Model se pehle tokens kam karne ke paanch levers batao.
9. Ek region se das tak kaise scale karoge?
10. Search results ko fresh aur de-duplicated kaise rakhoge?
