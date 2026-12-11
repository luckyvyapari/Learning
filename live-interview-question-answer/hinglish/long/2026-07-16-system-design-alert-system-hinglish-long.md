# System Design (Hinglish): Apna Banaya System Samjhao (Serverless Alert System): Long Guide

English version: [long](../../2026-07-16-system-design-alert-system/long/2026-07-16-system-design-alert-system-long.md) | Quick: [hinglish quick](../quick/2026-07-16-system-design-alert-system-hinglish-quick.md)

Interview date: 2026-07-16. Ek startup mein full-stack role ke liye 60 minute ka round, jo bade companies ko bechta hai aur aksar **apna software customer ke apne cloud ke andar (on-prem) install karta hai**. Interviewer ne candidate se **pichhla project present karne** ko kaha (serverless, event-driven stock-alert system), phir scale, failures, serverless aur delivery par cross-question kiya.

Tags: system-design, caching-queues-search, databases-sql

## Guide kaise padhein
Har sawal mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer** (technical), aur **Candidate ne kya kaha / kya jodna chahiye**.

---

## Candidate ne jo project present kiya

- Product: market sentiment ke liye research dashboard. Users ko **alerts** milte hain: buy, sell, strong buy, strong sell, har stock ke liye.
- **Scheduled alerts:** sabke liye har **15 minute** mein compute (general alerts).
- **On-demand alerts:** user date range badalta hai, system us date ke liye compute karta hai.
- **Portfolio alerts:** user ek ya zyada portfolios (stocks ki lists) rakhta hai, sirf unke alerts dekhta hai.
- **Custom parameters:** user rules set karta hai, jaise "agar social buzz 20 percent badhe to alert".
- **Request path:** client -> gateway -> auth service -> billing/plan check -> server -> **alert Lambda** (compute karta hai) -> Elasticsearch aur price API -> Postgres -> Redis cache.
- Diya gaya scale: **100+ client teams, lagbhag 500 users**, har user din mein **30 se 300+ API calls** karta hai. Lagbhag **100+ stocks**.
- Pehle solve ki gayi problems: **Lambda timeouts (20 se 30 second)**, pagination se, phir kai parallel calls ki jagah Elasticsearch **aggregation** se, phir **Redis cache** se fix.

Words jo chahiye:

| Word | Easy matlab |
|---|---|
| **Serverless (Lambda)** | Function upload karo, cloud use demand par chalata hai aur har run ka bill banata hai. Manage karne ke liye server nahi |
| **Cold start** | Idle ke baad pehla run slow hota hai, kyunki cloud ko nayi copy shuru karni padti hai |
| **CAP theorem** | Distributed system mein jab network split ho, tumhe consistent rehne ya available rehne mein se chunna padta hai |
| **TTL** | Time to live: cached value kitni der rakhi jaati hai |
| **Write-through / cache-aside** | Cache aur database ko sync rakhne ke do tareeke |
| **Fan-out** | Ek event kai chhote jobs ban jaata hai (har user ke liye ek) |
| **On-prem** | Customer tumhara software apne servers ya cloud account mein chalata hai |
| **IaC (infrastructure as code)** | Servers aur networks ko files (Terraform jaisi) mein describe karna taaki kahin bhi dobara ban sakein |

---

## Main Question

> Hamein ek system samjhao jo tumne design aur build kiya: problem, requirements, data model, API, architecture, jo problems aayi aur trade-offs.

**Yeh asal mein kya poochta hai:** "Kya tum apna kaam organized tareeke se, numbers ke saath samjha sakte ho, aur har choice ka bachav kar sakte ho?"

**Ek strong structure (candidate ne zyadatar yahi kiya, lekin bina break ke lagbhag 25 minute chala):**
1. **Ek-line problem aur user.** "Traders ko market khulne se pehle alerts chahiye, minute tak accurate."
2. **Requirements:** functional, phir **numbers** ke saath non-functional.
3. **Data model** (3 se 4 tables).
4. **API** (chhoti list).
5. **Architecture** (ek diagram, left se right).
6. **Problems aur fixes, order mein**, har ek ke before aur after numbers ke saath.
7. **Aage kya karunga.**

**Tip:** har 5 minute mein ruko aur poochho "ab tak koi sawal?". Phir interviewer tumhe steer karta hai. Candidate ne yeh minute 25 par ek baar kiya. Jaldi karo.

### Requirements, saaf bole gaye

**Functional:**
- Har 15 minute refresh hote scheduled alerts dekhna.
- On demand kisi bhi pichhli date ke alerts dekhna.
- User parameters se alerts banana (jaise buzz change threshold se upar).
- Portfolio ke stocks ke alerts follow karna.

**Non-functional (wajah ke saath):**
- **Accuracy:** galat alert der se aaye alert se zyada bura hai. Date aur time frame logic ko **market hours, weekends, holidays aur half days** sambhalne chahiye.
- **Timeliness:** alerts **market khulne se pehle** ready hone chahiye (jaise 9:30 open ke liye 8:30 tak).
- **Latency:** aam views ke liye 1 se 2 second mein results.
- **Availability:** market hours mein dashboard kaam karna chahiye.
- **Security aur plans:** sirf logged-in, paying users pro features dekhein.

### Drawn data model se behtar

Candidate ne users, alerts aur portfolios draw kiye, ticker list portfolio ke andar store ki. Saaf version:

```sql
users        (id PK, team_id FK, email, plan)
portfolios   (id PK, user_id FK, name)
portfolio_items (portfolio_id FK, ticker, PRIMARY KEY (portfolio_id, ticker))
alerts       (id PK, ticker, signal,          -- buy | sell | strong_buy | strong_sell
              window_start, window_end,       -- the time frame this alert covers
              generated_at, params_hash,      -- which rule set produced it
              INDEX (ticker, window_end DESC))
user_alert_rules (id PK, user_id FK, ticker NULL, metric, operator, threshold, active)
```

- **Join table** (`portfolio_items`) ticker array se behtar hai: ek indexed query se "AAPL kaun rakhta hai?" pooch sakte ho. Yahi sawal **fan-out** (CQ4) ke liye chahiye.
- `params_hash` tumhe same rules se compute hua alert dobara compute karne ki jagah **reuse** karne deta hai.
- General alerts **sabke liye same** hain, isliye ek baar compute hote hain, har user ke liye nahi. Yeh ek key achha decision tha.

### API (chhoti)

```
GET  /v1/alerts?date=YYYY-MM-DD&page=1      -> general alerts (cached)
GET  /v1/portfolios/{id}/alerts?date=...    -> only my stocks (filter of the general set)
POST /v1/alerts/custom                      -> body: rules, returns alerts for those rules
POST /v1/rules                              -> save a rule to be watched (future feature)
```

---

## Cross Questions

### Cross Question 1: "Kitne users, kitni requests? Size karo."

**Candidate ne kya jawab diya:** Candidate ne 500 users aur 30 se 300 calls/day + har 15 min cron bataya, lekin 100 stocks x 4 runs/hr x 24 hrs ko galti se 960 alerts/day calculate kiya (asli 9,600 hai).

**Yeh asal mein kya poochta hai:** "Kya tumhare numbers tikte hain?"

**Ek strong answer:**

| Item | Number |
|---|---|
| Users | lagbhag 500 (100+ client teams) |
| API calls | 500 x 30 = **din mein 15,000**; heavy users 300+, to shayad **din mein 50,000** |
| Average rate | 50,000 / 86,400 = **lagbhag 0.6 per second**. Peak (market open) 10x = **lagbhag 6 per second** |
| Scheduled run | har 15 minute = **din mein 96 runs** |
| Stocks | har run mein 100 = **din mein 9,600 alert rows** (saal mein lagbhag 3.5 million) |
| Per user personal alerts | sirf custom rules wale pro users ke liye |

**Farq / kya jodna hai:** Scale estimate sahi direction mein tha, lekin arithmetic slip (960 vs 9,600) avoid karna chahiye aur saaf bolna chahiye ki yeh low-traffic spiky system hai jahan volume se zyada correctness/timing matter karti hai.

### Cross Question 2: "CAP theorem. Tumne kya chuna?"

**Candidate ne kya jawab diya:** Candidate ne kaha ki "partition tolerance ki zaroorat nahi thi kyunki hamare clients US mein hain."

**Yeh asal mein kya poochta hai:** "Kya tum CAP samajhte ho, ya sirf words?"

**Easy picture:** agar do data centers ek doosre se contact kho dein, to har ek ya to jawab dena jaari rakh sakta hai (aur shayad purana ho) ya jawab dena band kar sakta hai (aur sahi rahe). Dono nahi ho sakte. Yeh tabhi matter karta hai jab network **split** ho.

**Ek strong answer:**
- Distributed system mein **partition tolerance optional nahi hai**. Network kabhi kabhi fail hoga. Isliye asli choice **partition ke dauraan consistency vs availability** hai.
- **Dashboard par dikhaye alerts** ke liye: **eventual consistency** ke saath **availability** chuno (aakhri achhe alerts dikhao, kuch minute purane). 15-minute purana alert acceptable hai; khali page nahi.
- **Billing, plan limits aur user data** ke liye: **consistency** chuno.
- **Single region aur single primary database** ke saath tum replicas ke beech partitions se asal mein exposed nahi ho, isliye CAP kam matter karta hai. Yeh saaf bolo.

**Farq / kya jodna hai:** Partition tolerance users ki location se nahi balki components ke beech network split se hota hai; alerts ke liye availability (eventual consistency) aur billing/plans ke liye consistency chunna bolna chahiye.

### Cross Question 3: "Lambda kyun, EC2 ya ECS kyun nahi?"

**Candidate ne kya jawab diya:** Candidate ne chhoti team aur servers manage na karne ki wajah se Lambda chuna bataya, aur kaha ki aage ke liye ECS achha agla kadam lagta hai.

**Yeh asal mein kya poochta hai:** "Kya tum serverless ko justify kar sakte ho, aur jaante ho kahan dard hota hai?"

**Ek strong answer (trade-off table):**

| | Lambda | ECS / containers | EC2 |
|---|---|---|---|
| Ops kaam | Sabse kam | Medium | Sabse zyada (patching, scaling) |
| Kam ya spiky use par cost | **Sabse sasta** (har run ka payment) | Idle ka payment | Idle ka payment |
| Steady high use par cost | Mehnga hota hai | Sasta | Sasta |
| Time limit | Har run 15 minute | Koi nahi | Koi nahi |
| Cold start | Haan | Nahi | Nahi |
| Lambe jobs, WebSockets fit | Nahi | Haan | Haan |
| On-prem ya doosre clouds | **Mushkil** (sirf AWS) | **Aasaan** (containers kahin bhi chalte hain) | Medium |

- **Yahan Lambda ke achhe kaaran:** chhoti team (3 engineers plus data team), independent pieces, spiky load, bina server dekhbhal ke per-customer (white-label) deployments, CloudWatch mein simple monitoring.
- **Containers (ECS/Fargate) par jaane ke kaaran:** steady load, 15-minute limit ke kareeb jobs, database ke liye connection pools ki zaroorat (Lambda kai connections kholta hai, isliye **RDS Proxy** use karo), aur **on-prem chahne wale customers** (is interviewer ki company customer ke cloud mein install karti hai, jahan sirf-AWS Lambda travel nahi karta).
- Bolo: "Spiky, independent tasks ke liye Lambda. Steady load ya portability matter karne par core API ke liye containers."

**Farq / kya jodna hai:** Chhoti team aur ops bachane ki wajah sahi thi; bas containers (ECS) par jaane ke points — steady load par cost, DB connection pooling aur on-prem portability — jodne chahiye.

### Cross Question 4: "Cold starts. Kya users ko lag mehsoos nahi hota?"

**Candidate ne kya jawab diya:** Candidate ne bataya ki cold start fix karne ke liye unhone health endpoint ko ping karne wala keep-warm cron lagaya aur kuch paths ko cache se serve kiya.

**Yeh asal mein kya poochta hai:** "Kya tum sahi fixes jaante ho?"

**Ek strong answer, simple se strong tak:**
1. **Keep-warm ping** (candidate ka cron health endpoint call karta hai). Chhote scale par kaam karta hai lekin hack hai: sirf ek copy warm rakhta hai, aur 50 users ka burst phir bhi cold copies par girta hai.
2. **Provisioned concurrency:** hamesha taiyaar N copies rakhne ka payment. User-facing functions ke liye yeh **sahi fix** hai.
3. **Chhota package, lazy imports, tez runtime** (load karne ko kam, isliye cold start chhota).
4. **Hot path par Lambda call hi mat karo:** **cache** (Redis) ya database se serve karo aur Lambda sirf use **bharne** ke liye chalao. Candidate ne ise aanshik roop mein kiya.
5. **Hot API ko container service mein move karo.**

**Farq / kya jodna hai:** Keep-warm ping sirf ek copy warm rakhta hai (burst par fail hota hai); user-facing functions ke liye **provisioned concurrency** aur hot path se Lambda hatakar cache se serve karna bolo.

### Cross Question 5: "500 users, 5 PM cron alerts ek ek karke bhejta hai. Lag dikhta hai?"

**Candidate ne kya jawab diya:** Candidate ne pehle sawal galat samjha (general alerts vs personal), phir kaha ki cron Node server par sequential worker mein emails bhejta hai aur "urgent ho to event queue use karunga".

**Yeh asal mein kya poochta hai:** "Bina slow loop ke bahut saari notifications reliably kaise bhejoge?" (Yeh interview ka main design sawal hai. Candidate ne pehle sawal galat samjha.)

**Scenario:** alerts stored hain. Fixed time par job ko un stocks ko follow karne wale har user ko **deliver** (email, push) karna hai. 500 users aur shayad 500,000 stored alerts ke liye.

**Easy picture:** ek worker ko 500 users ki line mein mat chalao. Kaam ko chhote jobs mein kaato aur kai workers ko lene do.

**Ek strong answer: queue ke saath fan-out.**
1. **Scheduler** (EventBridge ya cron) har run mein ek baar trigger karta hai. Woh **ek sasta kaam** karta hai: "window X ke liye `deliver_alerts` chalao".
2. **Planner** dhoondhta hai kise kya chahiye: `(user, alerts)` groups paane ke liye `portfolio_items` aur `alerts` join karo. Users ko **batch** karo (jaise har message mein 50).
3. **Har batch ke liye ek message** **queue** par daalo (SQS, ya agar team Redis pehle se chalati hai to Redis par Bull/BullMQ, jaisa interviewer ne zikr kiya).
4. **Workers ka pool** messages ko parallel mein leta hai. Har worker har user ka message banata hai aur email ya push provider ko call karta hai.
5. Outgoing calls ko **rate limit** karo (providers tumhe limit karte hain). **Backoff ke saath retry**, phir **DLQ**.
6. **Idempotency:** `deliveries (user_id, window_id, channel, status)` table **unique key** ke saath. Retry kabhi do baar nahi bhejta.
7. **Time-to-deliver check:** job likhta hai har batch mein kitna time laga. Agar deadline miss hone wali ho to alert (jaise 8:30 pre-market email).
8. **Ek baar pre-compute:** kyunki 80 percent alerts sabke liye same hain, **email body har segment ke liye ek baar** banao aur sirf chhote hisse personalize karo.

Numbers: 500 users x 1 email = 500 messages. 20 per second par yeh 25 second hai. 200 ms har send wala ek loop 100 second leta aur, bura, **bina restart point ke beech mein crash** hota. Queue ise restartable banati hai.

**Farq / kya jodna hai:** Sequential loop memory crash par restart nahi ho sakta; queue-based fan-out (batches, parallel workers, rate limit, retries + DLQ, `deliveries` idempotency table aur deadline alert) bolna chahiye.

### Cross Question 6: "Runtime alerts vs pre-computed alerts. Lambda kab chalta hai?"

**Candidate ne kya jawab diya:** Candidate ne 15-minute TTL aur write-through ke saath Redis cache, general alerts pre-computed, personal alerts request par, aur purani dates ke liye 3-4 second Lambda run bataya.

**Yeh asal mein kya poochta hai:** "Kya pehle se compute hota hai, kya request par, aur latencies kya hain?"

**Ek strong answer:**

| Path | Kab | Latency | Source |
|---|---|---|---|
| **Hot general alerts** (aaj) | Har 15 min pre-computed | 1 second se kam | Redis, phir Postgres |
| **Pehle se stored pichhli dates** (ek saal tak) | Pre-filled | lagbhag 1 second | Postgres |
| **Kabhi compute nahi hui purani date** | On demand | 3 se 4 second | Lambda, phir stored |
| **Custom rules wale personal alerts** | Har user ke liye on demand | seconds | User ke rules se stored general set filter karo (poora recompute nahi) |

- **Key idea:** custom rules aksar **stored data par filter** hain, recompute nahi. Filter SQL ya chhote function mein karo.
- **Cache keys** mein date aur rule hash hota hai: `alerts:{date}:{params_hash}`.
- **Schedule se aligned TTL:** 15-minute TTL 15-minute job se match karta hai, lekin agar TTL aur job drift karein to users khali cache dekhte hain. Behtar: job compute karne ke baad **naya value cache mein likhe** (job se write-through) aur TTL 15 minute se thoda lamba safety net ho.
- **Stampede:** jab key expire ho aur 500 users 9:30 par app kholein, sab Lambda call karte hain. **Lock (single flight)** use karo ya expiry se pehle refresh karo.

**Farq / kya jodna hai:** Cache aur pre-computation breakdown sahi tha; bas cache stampede lock (single-flight) aur yeh ki custom rules stored general data par filter hain (poora recompute nahi), jodna chahiye.

### Cross Question 7: "Lambda timeouts aur slow responses. Kaise fix kiye?"

**Candidate ne kya jawab diya:** Candidate ne 20-30 second Lambda timeouts ko pehle pagination (10 stocks per page), phir Elasticsearch single aggregation query aur Redis cache se fix karna bataya (baad mein merge logic server par move kiya).

**Yeh asal mein kya poochta hai:** "Optimization story numbers ke saath chalo."

**Ek strong answer, order mein (candidate ki story, saaf ki hui):**

| Step | Problem | Fix | Quote karne layak asar |
|---|---|---|---|
| 1 | 30 stocks ki ek call 20 se 30 s leti thi (kai price aur document calls) | **Pagination**: har call 10 stocks, teen pages, front end merge karta hai | Koi call timeout se upar nahi |
| 2 | Har page par das parallel Elasticsearch calls | Same time frame mein saare tickers ke liye **ek aggregation** query (ticker se `terms` aggregation, time ke liye `date_histogram`) | Kam round trips, kam load |
| 3 | Baar baar same requests | **Redis cache** | Zyadatar requests 1 second se kam mein jawab |
| Baad mein | Page-merge logic browser mein tha | Server par move kiya | Simple client |

**Jodo:** lambe kaam ka behtar long-term fix **asynchronous** hai: job id ke saath `202 Accepted` return karo, background mein compute (queue, ya Step Functions workflow), aur browser poll kare ya push paaye. Phir Lambda timeouts matter nahi karte.

Saath mein: **har external call par timeout lagao** (price API) aur vendor se fetch kiya **price data cache** karo taaki har alert ke liye call na karna pade.

**Farq / kya jodna hai:** Optimization steps aur numbers achhe the; lambe jobs ke liye async (`202 Accepted` + job ID + queue/Step Functions) aur external price API timeouts jodna chahiye.

### Cross Question 8: "User chahta hai: price level par pahunche to alert do (ya becho). Support karte ho?"

**Candidate ne kya jawab diya:** Candidate ne saaf kaha ki woh broker/trading platform nahi hain balki sirf inform karte hain; future ke liye condition ke saath user alert store karne aur price vendor ke rule/webhook use karne ka idea diya.

**Yeh asal mein kya poochta hai:** "Kya tum **watch** system (lookup ka ulta) design kar sakte ho?"

**Pehle scope:** platform salah deta hai, trades place nahi karta. Isliye: **sirf notify**. Trade execute karne ko broker connection, regulation aur consent chahiye. Yeh bolo aur aage badho.

**Ek strong answer:**
- Rules store karo: `user_alert_rules (user_id, ticker, operator, threshold, active, last_triggered_at)`.
- **Har price update par evaluate karo**, har minute saare rules scan karke nahi:
  1. Price feed ya poller har ticker ka naya price likhta hai.
  2. Us ticker ke liye sirf uske rules query karo: `WHERE ticker = ? AND active AND ((operator='>' AND ? > threshold) OR (operator='<' AND ? < threshold))` `(ticker, operator, threshold)` par index ke saath.
  3. Har matching rule ke liye **notification enqueue** karo (CQ5 wali hi queue).
  4. **Rule fired mark karo** (ya cooldown set karo) taaki user ko har minute na mile.
- **Prices kahan se:** vendor ka alert ya webhook feature agar ho (sabse sasta), warna fixed interval par apna poller. **Delay** ke baare mein honest raho: bolo "alerts utne fresh hain jitna hamara price feed".
- **Scale soch:** har ticker ke rules kam hain. Index check ko sasta banata hai. Agar rules millions tak badhein to **har ticker ki in-memory sorted list** rakho.
- Dedupe, quiet hours, aur har user ke rules ki sankhya par limits.

**Farq / kya jodna hai:** Scope ("sirf notify, trade nahi") bilkul sahi tha; bas `(ticker, operator, threshold)` index par evaluate-on-price-update aur cooldown/dedupe mechanism jodo.

### Cross Question 9: "Single points of failure."

**Candidate ne kya jawab diya:** Candidate ne Redis, Postgres, Lambda scaling aur cron crash ke single points of failure aur unke fallbacks ginaye.

**Yeh asal mein kya poochta hai:** "Har box se guzaro."

**Ek strong answer:**

| Hissa | Risk | Fix |
|---|---|---|
| Auth, gateway | Down | Managed gateway, kai zones |
| Lambda | Cold start, timeouts, throttling | Provisioned concurrency, timeouts, reserved concurrency |
| Redis | Down ya full | Failover ke saath cluster ya replica. **Database par fallback**, lekin lock se bachao taaki flood na ho |
| Postgres | Primary fail ya slow | Multi-AZ failover, dashboards ke liye read replica, `(ticker, window_end)` par indexes, connection pooling (RDS Proxy) |
| Cron job | Crash (memory) | Managed scheduled task ke roop mein chalao, jobs **resumable aur idempotent** banao, deadline tak khatam na ho to alert |
| Price API | Slow ya down | Timeout, aakhri achha price cache, "data delayed" dikhao |

**Farq / kya jodna hai:** Core SPOFs sahi pakde; bas pre-market job ke liye deadline monitoring/heartbeat alert (jaise 8:15 AM tak na ho to page kare) aur Multi-AZ/RDS Proxy jodo.

---

## Role ke baare mein (interviewer ne kya kaha)

Yeh milte-julte interviews mein kya emphasize karna hai chunne ke liye useful hai:
- Product **B2B enterprise** hai, **confidential data** ke saath, isliye kai customers **on-prem ya private-cloud installs** chahte hain.
- Isse job **platform kaam** par bhaari ho jaati hai: deployments, patches, bug fixes, **infrastructure as code**, **kai clouds** ke liye support (isliye cloud-specific features nahi).
- Yahan **har jagah agents** hain aur **machine learning engineers** ke liye platform (models badlo, deploy karo aur evaluate karo).
- Backend mein kai **customer-specific integrations** (sensors, logs) aur **workflows aur pipelines** hain.
- Front end job post ke mukable kam hai.

**Aise roles ke liye kya taiyaar karein:** containers, Kubernetes basics, Terraform, queues, observability, aur aisa software design karna jo **kisi bhi cloud mein chale**.

## Behavioural notes

- Candidate ne achhi team picture di: 3 engineers plus 6-log data team. "Main X own karta hoon" ek number ke saath bolo.
- Usne poochha role kaisa dikhega, lekin interviewer ke jawab se dikha ki job post se alag hai. **Jaldi poochho** ki job front-end heavy hai ya platform heavy.
- Usne **3 se 4 mahine product management seekhne** aur ise apply karne ki ichha ka zikr kiya. Theek hai, lekin engineering-first startup mein maangne se pehle ek example do.
- Interviewer ki lines mein bhasha English aur Hindi ke beech phisli. Technical sentences chhote aur English mein rakho.

---

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| Lamba monologue (lagbhag 25 minute) | Har 5 minute "koi sawal?" ke saath ruko |
| 100 x 4 x 24 ko 960 compute kiya | Har step bolo: 100 stocks, 4 runs, 24 ghante, 9,600 |
| "Partition tolerance ki zaroorat nahi" | CAP kehta hai partitions honge. Har feature ke liye consistency ya availability chuno |
| Cold starts ke liye keep-warm cron | Provisioned concurrency, ya cache se serve karo aur Lambda ko hot path se door rakho |
| Delivery sawal galat samjha | Poochho "bhejne ka matlab ya compute karne ka?" phir queue aur fan-out design do |
| Sequential email loop | Queue, batches, parallel workers, idempotent deliveries, deadline alert |
| Trigger prices ke liye webhook idea | Index ke saath evaluate-on-price-update design dikhao |
| Lambe jobs ka zikr nahi | Async use karo: job id ke saath 202 return, background mein compute |

## Common mistakes

- CAP ko "teen mein se do chuno" maanna bina yeh bole ki partition choice majboor karta hai.
- Bahut users ko notify karne ke liye cron plus `for` loop.
- Provisioned concurrency ki jagah ping se Lambda ko warm rakhna.
- Row ke andar tickers ki list store karna, phir "X kaun follow karta hai" chahiye.
- Same general alert har user ke liye ek baar compute karna.
- 15-minute TTL ko peak traffic ke theek pal expire hone dena.
- Jab product sirf salah deta hai tab automatic trading ka vaada.
- Market khulne se pehle khatam hone wale job ki deadline monitoring nahi.
- Arithmetic slips ko bharose ke saath bolna.

## Practice questions (jawab dhako, zor se bolo)

1. Apna banaya system numbers ke saath 7 steps mein present karo.
2. CAP kya hai, aur alerts aur billing ke liye tumne kya chuna?
3. Lambda vs containers: kab kaun sa, aur on-prem customer kyun matter karta hai?
4. Cold starts kam karne ke teen tareeke, sabse achha pehle.
5. 8:30 sharp par 500 users ko alerts bhejne ka design safely karo.
6. Tumhare system mein kya pre-computed hai aur kya request par compute hota hai?
7. Market open par cache expiry compute ko flood na kare, kaise rokoge?
8. "Price X cross kare to alert do" design karo.
9. Apne system ko chalo aur har single point of failure aur uska fix batao.
10. Ise customer ke apne cloud ke andar chalane ke liye kaise redesign karoge?
