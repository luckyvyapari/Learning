# Screening Round (Hinglish): Alert Latency, Lambda aur Monolith vs Microservices: Long Guide

English version: [long](../../2026-09-18-screening-alert-latency-and-architecture/long/2026-09-18-screening-alert-latency-and-architecture-long.md) | Quick: [hinglish quick](../quick/2026-09-18-screening-alert-latency-and-architecture-hinglish-quick.md)

Interview date: 2026-09-18. Ek early-stage wealth-technology startup mein full-stack engineer ke liye 55 minute ka **pehle round ka technical aur product screening**. Do interviewers (ek principal engineer aur ek product lead). Style: **"jo decisions liye unke baare mein batao"**, coding nahi. Yeh woh round hai jo is series ke baaki do guides ke take-home se **pehle** aata hai.

Tags: system-design, caching-queues-search, behavioral-hr

## Guide kaise padhein
Har section mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer** (technical), aur **Candidate ne kya kaha / kya jodna chahiye**.

---

## Words jo chahiye

| Word | Easy matlab |
|---|---|
| **Ingestion** | Kai sources se raw data apne database mein khinchna |
| **Signal** | Data se nikla simple result (strong buy, weak sell) |
| **Rule book** | Fixed rules jo numbers ko signal mein badalte hain. AI nahi |
| **TTL** | Cached value expire hone se pehle kitni der rakhi jaati hai |
| **Aggregation query** | Ek query jo ek saath bahut saare records ko group aur count karti hai |
| **Chunking / pagination** | Badi list ko chhote groups mein todna |
| **N+1 problem** | List lene ke liye ek query, phir har item ke liye ek aur query |
| **Race condition** | Do cheezein ek saath same data badalti hain aur result timing par depend karta hai |
| **Monolith** | Ek deployable application |
| **Microservice** | Chhoti alag service jo khud scale aur deploy hoti hai |
| **Observability** | Logs, metrics aur traces jo dikhate hain system kya kar raha hai |

---

## Part 1: Candidate ne jo system describe kiya (alerts product)

**Sawal:** "Pichhle do saal ke sabse zaroori technical decisions batao. Problem, options, choice."

**Candidate ki story, architecture saaf karke:**

1. **Data team** workers chalati hai jo **stocks ke fixed universe** (shuru mein 30, phir lagbhag 120) ke liye social sites, news aur search trends se **ingest** karte hain. "Sab kuch" ki jagah ek list ko target karna cost aur volume kam rakhta hai.
2. Alag **machine-learning** step har document ka **sentiment** score karta hai. Counts aur scores numbers ke roop mein **Elasticsearch** mein store hote hain.
3. **Prices** ek **market data provider** se aate hain, alag service se khinche jaate hain.
4. Ek **platform service** numbers padhti hai aur ek **rule book** lagati hai (jaise "mentions kal se 50 percent se zyada upar aur sentiment threshold se upar to strong buy") taaki **signal** bane (strong buy, weak buy, weak sell, strong sell) **citations** ke saath (pichhle 90 din, kaise calculate hua).
5. **Per-user configuration:** users sources band kar sakte hain ya thresholds badal sakte hain (small-cap investor "buy" 20 percent rise par chahe). To **signals shared numbers se user ki preference ke hisaab se compute** hote hain, sabke liye ek jaise store nahi.
6. **Delivery:** dashboard (pull) aur **pre-market email alerts** (push, **queue** ke zariye).
7. **Signal path mein AI nahi:** galat signal galat investment karwa sakta hai, isliye rules deterministic aur auditable hain. AI ek **alag research assistant** mein use hota hai.

**Yeh asal mein kya poochta hai:** "Kya tum apna system end to end samajhte ho, aur yeh aise kyun bana?" Interviewers ne ise saaf picture mein wapas khincha: *universe, sources, store, rules, per-user match, delivery.* Ise ek page par draw karne ki practice karo.

### Cross Question: "Sabse badi latency kahan thi, aur kaise theek ki?"

**Candidate ne kya jawab diya:** Candidate ne bataya ki har stock ke liye alag query aur pricing API call se latency aati thi, jisse aggregation pipeline fix karke, parallel pages mein chunk karke, aur cron + 15-minute TTL Redis cache se ~1.5 second tak laya gaya.

**Ek strong answer (teen fixes order mein, numbers ke saath):**

| Step | Problem | Fix | Asar |
|---|---|---|---|
| 1 | **Har stock ke liye ek query** (30 stocks matlab 30 calls, N+1 pattern), plus har stock ke liye third-party price call | **Poori list ke liye ek aggregation query**, price data ek batch mein | Kuch dus second se lagbhag 5 second tak |
| 2 | Ek request mein 100 stocks bhaari hai | List ko **chunk** karo (jaise lagbhag 33 ke 3 pages), **chunks parallel** chalao, har ek ke wapas aate hi front end render kare | Kam tail latency, partial results jaldi |
| 3 | Abhi bhi request time par compute hota hai | **Schedule par precompute** (har 15 minute), **Redis** mein **15-minute TTL** ke saath store, naya taiyaar hote hi purana replace | Har request lagbhag **1.5 second** |

**Farq / kya jodna hai:** Fixes aur numbers achhe the; bas pattern ke naam (N+1, batching, pagination, precompute, cache-aside) aur freshness trade-off ("updated at" timestamp) bolna chahiye tha.

### Cross Question: "15-minute TTL wala Redis. Koi race conditions?"

**Candidate ne kya jawab diya:** Candidate ne kaha ki is scale par koi race condition nahi aati kyunki flow "kaafi linear hai", aur per-user configuration ke liye alag worker data pull karta hai.

**Yeh asal mein kya poochta hai:** "Kya tum jaante ho cache mein kya galat ho sakta hai?"

**Ek strong answer:** asli cases ginata hai:
- **Stampede:** key expire hoti hai aur kai requests ek saath use rebuild karti hain. Fix: **expiry se pehle refresh** (cron pehle se madad karta hai), jitter, **lock taaki ek request rebuild kare**, refresh ke dauran **stale serve**.
- **Torn update:** refresh keys ek ek karke likhta hai, to user ko aadha purana aur aadha naya data dikhta hai. Fix: **naya versioned key likho, phir pointer switch karo** (atomic swap).
- **Shared key mein per-user data:** personal results ko kabhi shared cache key mein mat daalo, ya key mein **user aur config version shamil karo**.
- **Source failure:** refresh fail ho to **last good copy** serve karte raho aur alert karo.
- **Ek saath do refresh jobs:** **lock** use karo ya ek hi scheduler chalao.

**Farq / kya jodna hai:** "Koi race condition nahi" bolna kamzor tha; cache stampede, torn updates (versioned key swap), per-user key isolation aur failed-refresh fallback ginana chahiye.

### Cross Question: "Kya tum us price source ko commercially use kar sakte ho?"

**Candidate ne kya jawab diya:** Candidate ne bataya ki pichhla agreement khatam hone ke baad unhone provider badal diya tha aur ab unke paas valid API key aur commercial licence hai.

**Yeh asal mein kya poochta hai:** "Kya tum licensing aur vendor risk ke baare mein sochte ho?"

Strong answer: **terms check karo** (kai free public price feeds sirf personal use ke liye hote hain), paid product ke liye **licensed vendor** pasand karo, data ko **ek adapter** ke peeche rakho taaki vendor badla ja sake (jaise unhone kiya), aur **jo store karne ki ijazat hai wahi store karo**.

**Farq / kya jodna hai:** Provider swap karne ka example achha tha; adapter layer ke peeche vendor rakhne aur storage/redistribution rights check karne ki baat aur saaf jodni chahiye.

---

## Part 2: Lambda ka choice

### Cross Question: "Lambda kyun? Sab kuch ke liye kyun nahi? Lambda par cron kyun nahi?"

**Candidate ne kya jawab diya:** Candidate ne kaha ki server cost aur maintenance se bachne ke liye aur independent tasks ke liye Lambda use kiya (~30s job), lekin yeh bhi keh diya ki "cron Lambda mein nahi chal sakta".

**Ek strong answer:**
- **Yahan Lambda kyun:** servers manage nahi karne, **auto scale**, use ke hisaab se payment, AWS SAM jaise framework se aasaan deploy, **independent, event-style jobs** ke liye achha (data fetch, chart banana, alerts compute).
- **Limits:**
  - **Time limit** (15 minute), to lambe chalne wale jobs nahi. Candidate ka alert job lagbhag 30 second ka tha, jo theek hai lekin dhyan chahiye.
  - **Cold starts** pehli call par latency jodte hain.
  - Databases aur Redis ke **connection management** mushkil (bahut saare chhote-umr ke instances).
  - **Built-in clock nahi:** Lambda khud nahi chalta. Use **trigger** chahiye: ek **scheduler** (EventBridge rule), ek queue, ya HTTP call. Candidate ne kaha "cron Lambda mein nahi chal sakta", jo **bilkul sahi nahi** hai: **scheduled event Lambda ko trigger kar sakta hai**. Sahi kathan hai "Lambda mein koi process jinda nahi rehta, isliye trigger chahiye, aur lambe jobs ko doosri service".
  - Local testing aur observability ke liye extra setup.
- **Servers ya containers kab use karein:** lambe chalne wala kaam, steady high traffic (har request sasti), websockets, bhaari start-up, bahut saare database connections.

(Alert-system aur backend-fundamentals guides mein Lambda ki lambi chaarcha bhi dekho.)

**Farq / kya jodna hai:** "Cron Lambda mein nahi chal sakta" kehna galat tha — EventBridge scheduler Lambda ko trigger kar sakta hai; bas Lambda mein persistent process nahi rehta aur 15-minute limit hoti hai.

---

## Part 3: Monolith, microservices ya SOA?

### Cross Question: "Shuru se banate hue kaise decide karte ho? Koi non-technical wajahen?"

**Candidate ne kya jawab diya:** Candidate ne bataya ki pehle monolith se shuru karte hain, latency ya DB load dikhne par extract karte hain (auth pehle se microservice aur Lambda functions alag), aur team size bhi matter karta hai.

**Ek strong answer:**
1. Jab team chhoti ho, requirements tezi se badalti hon aur traffic kam ho tab **modular monolith se shuru** karo. Ek deploy, simple debugging, simple transactions.
2. **Evidence ho tab service nikalo**: kisi hisse ko **independent scaling**, alag **release speed**, alag **language ya runtime**, strict **isolation** (payments, auth), ya **alag team** chahiye. Evidence **observability** se aata hai (latency, database load).
3. **Non-technical wajahen:**
   - **Team ka size aur skills.** Paanch engineers barah services achhe se nahi chala sakte. Yeh **"jo banao wahi chalao"** ki cost hai.
   - **Business model.** Manual contracts wale kuch enterprise customers ko self-service payment microservice nahi chahiye.
   - **Compliance aur ownership**, aur **time to market**.
   - **Hiring:** aisa stack jo log seekh sakein.
4. **Bahut jaldi microservices ke khatre ke nishaan:** distributed debugging, network failures, data consistency, product se zyada infrastructure.

**Farq / kya jodna hai:** Monolith-first aur team-size logic bilkul solid tha; business model, compliance/isolation aur hiring/skillset jaise non-technical factors bhi ek line mein jodne chahiye.

---

## Part 4: Product thinking story

**Sawal:** "Aisi story batao jisme tumne technology nahi, user ke baare mein socha."

**Strong answer ka structure (STAR: situation, task, action, result):**
- **Situation:** naye clients onboarding mein pareshan the, aur dashboard bahut zyada dikhata tha (pop-ups, graphs).
- **Task:** tay karo user kis liye aaya.
- **Action:** main kaam hai **"alerts dekhna"**. Dashboard dobara banao taaki **pehle alerts**, phir supporting documents. Jo us kaam mein madad nahi karta use kaato. Phir paaya ki ek stock ke liye 20 se 30 minute ke research session mein padhne ko **10,000 documents** the, to ek **summarising multi-agent assistant** propose kiya, prototype banaya, **founders ko present kiya**. Summaries slow hain, isliye results **email se bheje** jaate hain aur cache hote hain.
- **Result:** feature customers mein popular ho gaya.

**Number jodo** (kitne users, kitna time bacha, onboarding completion kaise badla). Interviewers ko "20 minute se 2 minute" pasand aata hai.

---

## Part 5: Career aur fit ke sawal (chhote jawab jo kaam karte hain)

| Sawal | Strong answer ka shape |
|---|---|
| Sabse badi taakat? | "Cheezein figure out karna, aur user ke baare mein sochna, isliye main sabse simple solution chunta hoon." Phir upar wali story do |
| Career mein aage kya? | Honest raho: zyada ownership, product aur tech saath mein, chhoti company. Aisa mat lagao ki coding se bore ho |
| Leadership? | Ownership culture leadership banata hai. Dikhao ki bina title ke lead kar sakte ho |
| Learning plan? | Concrete topics ke naam lo (operating systems, networking, security, AI product work) aur kaise padhte ho |
| Engineer vs product-manager kheench? | "Ek doosre ke poorak: main sahi problem tay karta hoon, phir banata hoon." Engineering job ke liye engineering role pehle rakho |
| Domain knowledge (shares ke alawa assets)? | Candidate ne kaha "zyada nahi, padh lunga". Behtar: "Mostly equities. Maine bonds, funds aur ETFs ke baare mein padha hai aur agle round se pehle baaki seekh lunga" |

**End mein poochhne ke sawal (yahan use hue achhe sawal):** **pehle 90 din** kaise dikhte hain, ownership level, team structure, decisions kaise liye jaate hain.

**Interviewers ne kya bataya (jaanne layak):** flat company, ek product vertical ki individual contributor ownership end to end, "MVP glitches" nahi (robust aur reliable), weekly results, agla **chhota take-home** (lagbhag ek hafte ki window), phir review round, phir founder round.

---

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| "Race conditions nahi" | Stampede, torn update, per-user keys, failed refresh ginwao |
| "Cron Lambda mein nahi chal sakta" | Scheduler Lambda ko trigger karta hai. Bolo Lambda kya nahi kar sakta: jinda rehna, 15 minute se zyada chalna |
| Kamzor domain answer (asset classes) | Ek-line answer taiyaar: equities, bonds, funds, ETFs, cash, real estate, alternatives |
| Bina numbers ki product story | Users, bacha time, pehle aur baad jodo |
| Data source ke licence par saaf nahi | Jo bhi data source use karo uske terms jaano |
| Kai topics wale lambe jawab | Pehle ek sentence mein jawab, phir detail |

## Common mistakes

- List ke har item ke liye ek query.
- Bhaari calculation har request par, pehle se nahi.
- Failure plan aur "updated at" ke bina cache.
- Check kiye bina "race conditions nahi" bolna.
- Product ke us hisse mein AI jo exact hona chahiye.
- Team aur traffic ko zaroorat hone se pehle microservices.
- Aisa data feed jiska licence commercial use ki ijazat nahi deta.

## Practice questions (jawab dhako, zor se bolo)

1. Ek minute mein apna alert system end to end draw karo.
2. Signal path mein AI kyun nahi?
3. Jab har user ke thresholds alag hon to signal kaise compute karte ho?
4. Latency ko kai second se 1.5 tak lane wale teen steps batao.
5. N+1 problem kya hai aur tumne use kaise hataya?
6. 15-minute TTL wale Redis cache mein kya galat ho sakta hai?
7. Lambda kyun? Lambda kab chhodoge?
8. Lambda ke saath schedule par kuch kaise chalate ho?
9. Naye product ke liye monolith ya microservices? Do non-technical wajahen batao.
10. Number ke saath ek product story batao.
