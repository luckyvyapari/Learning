# Lead Engineer (Hinglish): Project Deep Dive aur Backend Fundamentals: Long Guide

English version: [long](../../2026-06-09-lead-engineer-backend-fundamentals/long/2026-06-09-lead-engineer-backend-fundamentals-long.md) | Quick: [hinglish quick](../quick/2026-06-09-lead-engineer-backend-fundamentals-hinglish-quick.md)

Interview date: 2026-06-09. **Lead engineer** role ke liye 35 minute ka shaam ka round. Interviewer ne pehle **sabse technically challenging project** poochha, phir **serverless, databases, scaling aur CAP** par gaya. Pehla aadha hissa project story hai. Doosra aadha fundamentals hai jahan candidate ke marks kate.

Tags: databases-sql, system-design, node-backend-api

## Guide kaise padhein
Har sawal mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer** (technical), aur **Candidate ne kya kaha / kya jodna chahiye**.

Same project ki zyada depth wali related guide: [2026-07-16-system-design-alert-system](../../2026-07-16-system-design-alert-system/long/2026-07-16-system-design-alert-system-long.md).

---

## Words jo chahiye

| Word | Easy matlab |
|---|---|
| **Lambda (serverless)** | Function upload karo, cloud use bulane par chalata hai aur har run ka bill leta hai |
| **Cold start** | Idle ke baad pehli call slow hoti hai jab nayi copy start hoti hai |
| **Concurrency (Lambda)** | Function ki kitni copies ek hi pal mein chal rahi hain |
| **Replica / standby** | Doosra database jo pehle ki copy karta hai |
| **Failover** | Main database mar jaaye to copy par switch karna |
| **Partitioning** | Ek bade table ko tukdon mein kaatna (aksar usi database server ke andar) |
| **Sharding** | Data ke tukde **alag servers** par bantna, key se chune hue |
| **CAP theorem** | Network toot jaaye to system ko consistency ya availability chunni padti hai |
| **ACID / BASE** | Strict transaction rules (SQL) / relaxed rules jo baad mein settle hote hain (kai NoSQL) |

---

## Part 1: Project story

### Main Question: "Jo sabse interesting ya technically challenging cheez tumne banai wo batao."

**Yeh asal mein kya poochta hai:** "Ek cheez chuno aur depth dikhao: problem, choices, mushkil, fix."

**2 minute mein ek strong answer (phir interviewer khodta hai):**
1. **Problem ek line mein.** "Traders ko stock buzz aur sentiment ke alerts chahiye the, har 15 minute mein refresh."
2. **Numbers ke saath constraints.** 70 se 100 stocks, 80+ client companies, kuch second mein results, sahi time windows.
3. **Design ek saans mein.** Browser -> backend -> Lambda -> Elasticsearch aur price API -> Redis cache.
4. **Mushkil aur numbers.** "30 second par timeouts. Teen buckets mein pagination plus behtar Elasticsearch aggregation ne ise 10 second tak laya. 15 minute ke time to live wale Redis ne repeat requests tez kar di."
5. **Agla kya badlunga.**

Candidate ne pehle jawab mein yeh achhe se kiya, **pehle aur baad ke numbers (30 s se 10 s)** ke saath. Yahi sahi style hai. Rakho.

### Cross Question 1: "Kaun se alerts kis user ko bhejne hain yeh kaise tay karte ho?"

**Candidate ne kya jawab diya:** Candidate ne teen baar alag shabdon mein bataya ki default alerts common hain ("hum bas phenk dete hain"), aur dashboard har 15 minute poll karta hai jahan JWT se user-specific rules filter hote hain (push notification nahi).

**Yeh asal mein kya poochta hai:** "Kya yeh alert system hai jo push karta hai, ya page jo dikhata hai? Alerts har user tak kaise pahunchte hain?" Interviewer ne yeh chaar baar alag shabdon mein poochha, kyunki pehle jawab nahi lage.

**Asli design (candidate ka matlab):**
- **Default alerts** **sabke liye same** hain. Har 15 minute mein ek baar compute hote hain aur cache hote hain. Per-user storage nahi.
- Dashboard **poll** karta hai: har 15 minute (ya page khulne par) browser API call karta hai, jo cache padhta hai.
- **User-specific alerts** (portfolios, custom thresholds) **jab user API call karta hai** tab compute hote hain. Server **JWT** se user padhta hai, unki saved configuration load karta hai, aur stored general alerts ko **filter** karta hai.
- 8:30 baje pre-market **email** jodi ja rahi thi.
- Yeh **sirf salah** deta hai. Trade nahi karta.

**Saaf shabdon mein ek strong answer:**
> "Do tarah ke hain. General alerts har run mein ek baar compute hote hain aur shared hain, isliye main unhe per user store nahi karta. Personal alerts bhi store nahi hote: jab user dashboard kholta hai, API unke saved rules padhta hai aur shared set ko filter karta hai. Isliye cost users ki sankhya ke saath nahi badhti, sirf stocks ki sankhya ke saath."

**Interviewer ko satisfy karne ke liye kya jodna hai:**
- **Per user store kyun nahi** batao: 80 clients x kai users x 70 stocks x din mein 96 runs, wahi jankari ke liye bahut saari rows.
- **Kamzori** batao: polling 15 minute tak late hoti hai aur calls waste karti hai. Improvements: **ETag** bhejo (kuch nahi badla to `304 Not Modified`), pushes ke liye **Server-Sent Events** use karo, ya **pre-market email ko queue se** bhejo.
- Agar interviewer "jab X ho to mujhe batao" chahta hai, to **har data update par evaluate hone wali rules table** describe karo (doosri guide dekho).

**Farq / kya jodna hai:** Pehli koshish mein hi do-tarah ki summary ("general shared aur personal filtered") se shuru karna chahiye tha, aur polling ki jagah ETag / SSE / pre-market email queue jodne ki baat bolni chahiye thi.

---

## Part 2: Fundamentals

### Cross Question 2: "Lambda ke nuksan kya hain?"

**Candidate ne kya jawab diya:** Candidate ne lambe tasks aur stateless nature sahi bataye, lekin yeh keh diya ki "cron ke liye alag virtual machine honi chahiye" (jo galat hai).

**Yeh asal mein kya poochta hai:** "Kya tum jaante ho serverless kahan dukhta hai?"

**List ke roop mein ek strong answer:**
- **Time limit:** run **15 minute** par ruk jaata hai. Lambe jobs nahi.
- **Cold starts:** idle ke baad pehli call slow hoti hai (hundreds of milliseconds se seconds, bade packages ya kuch runtimes ke saath zyada).
- **Stateless:** calls ke beech kuch yaad nahi rehta. State database, cache ya S3 mein jaati hai. (Candidate ne yeh kaha.)
- **Database connections:** kai copies kai connections kholti hain aur database ko exhaust kar sakti hain. Fix: connection proxy (RDS Proxy).
- **Cost:** spiky ke liye sasta, **din bhar busy rehne par mehnga**. Steady high load par containers sasti padti hain.
- **Limits:** payload size (seedhe call ke liye lagbhag 6 MB), temporary disk space, account concurrency limit.
- **Debugging aur local testing** mushkil. Ek cloud se **vendor lock-in**.
- **Lambe chalne wale connections nahi** (WebSockets ko extra services chahiye).
- **Scheduled kaam:** Lambda schedule par chal sakta hai (EventBridge), isliye "cron ko VM chahiye" **bilkul sahi nahi**. 15 minute se lamba chalne wala ya state chahne wala cron problem hai.

**Farq / kya jodna hai:** Cron wala statement galat tha — EventBridge Lambda ko schedule par trigger kar sakta hai (limit 15 min aur state na hona hai); saath hi DB connection exhaustion (RDS Proxy) aur steady high load cost jodo.

### Cross Question 3: "Cold start kya hai? Kaise bachte ho?"

**Candidate ne kya jawab diya:** Candidate ne keep-warm ping solution bataya aur use khud "hacky" kaha, lekin yeh bhi bola ki Lambda lagbhag 15 minute baad band ho jaata hai (max run time se confuse hokar).

**Yeh asal mein kya poochta hai:** "Cause aur sahi fix jaano."

**Ek strong answer:**
- **Cause:** jab function ki koi copy ready nahi hoti, cloud ko **nayi execution environment start** karni padti hai, tumhara code aur libraries load karni padti hain, aur start-up code chalana padta hai. Call ke baad environment kuch der rehta hai (time **fixed nahi** hota, minutes se ghanto tak badalta hai) aur reuse hota hai. Phir hata diya jaata hai.
- **"15 minute" nahi.** Candidate ne kaha lagbhag 15 minute baad band ho jaata hai. Yeh maximum run time ke saath mix up hai.
- **Fixes, best pehle:**
  1. **Provisioned concurrency:** N environments hamesha ready rakhne ke liye paisa do.
  2. **Chhote packages**, sirf zaroori load karo, heavy start-up kaam se bacho, tez runtime chuno.
  3. Schedule par **keep-warm ping**: sasta, lekin sirf **ek** environment warm rakhta hai. Users ka burst phir bhi cold wale se takraega.
  4. **Cache ya database se serve karo** taaki user path ko cold function na chahiye.
  5. Hot path ko **containers** mein le jao.
- **Pay-as-you-go point (interviewer ka follow-up):** har kuch minute ping ki cost lagbhag kuch nahi, isliye cost ka fayda nahi jaata. Provisioned concurrency idle rehte hue bhi paisa leti hai.

**Farq / kya jodna hai:** Idle time fixed 15 min nahi hota (15 min max run time hai); aur ping sirf ek copy warm rakhta hai, isliye burst ke liye **provisioned concurrency** aur cache-only hot path jodna chahiye.

### Cross Question 4: "Lambda mein concurrency jaante ho?"

**Candidate ne kya jawab diya:** Candidate ne kaha "Concurrency samajhta hoon lekin Lambda ke terms mein nahi", aur topic aage badh gaya.

**Yeh asal mein kya poochta hai:** "Kya tum jaante ho Lambda scale kaise hota hai?"

**Ek strong answer:**
- **Concurrency = ek samay mein chal rahi function copies ki sankhya.** Har copy par ek samay mein ek request.
- Agar 100 requests ek saath aati hain, Lambda 100 tak copies start karta hai (har ek cold start ho sakti hai).
- **Account limit** hoti hai (regional default, request par badh sakti hai).
- **Reserved concurrency:** ek function ke liye ek sankhya alag rakhta hai. Capacity **guarantee** karta hai aur **cap** bhi, isliye ek shorgul wala function poora account na kha le, aur function uske peeche ke database ko overwhelm na kare.
- **Provisioned concurrency:** copies ko **pehle se start** rakhta hai (cold starts hatata hai). Idle mein bhi paisa lagta hai.
- Zaroori capacity ka andaza: **requests per second x seconds mein average duration**. Example: 50 requests a second x 0.5 s = **25 concurrent**.
- Limits hit hone par calls **throttle** hoti hain aur retry.

**Farq / kya jodna hai:** Parallel copies ki sankhya = `rate x duration`, **reserved concurrency** (guarantee + cap) aur **provisioned concurrency** (pre-warmed) — yeh teen points bolne chahiye the.

### Cross Question 5: "MySQL (SQL) aur NoSQL mein kaise chunte ho? Side effects kya hain?"

**Candidate ne kya jawab diya:** Candidate ne structured vs unstructured, SQL mein horizontal scaling aur joins mushkil, aur NoSQL mein independent documents bataye, lekin NoSQL scale kaise hota hai poochhne par ruk gaya ("joining ke baare mein pakka nahi").

**Yeh asal mein kya poochta hai:** "Slogans se nahi, access pattern aur consistency zaroorat se chuno."

**Ek strong answer:**

| Sawal | SQL (Postgres, MySQL) | NoSQL (document ya key-value) |
|---|---|---|
| Data shape | Related tables, jaane-pehchane columns | Flexible documents, badalta shape |
| Relationships aur joins | **Strong** | Kamzor. Iski jagah duplicate (denormalize) ya embed karo |
| Rows ke across transactions | **Strong (ACID)** | Limited ya per document (kuch ab zyada support karte hain) |
| Scale | Pehle scale up. Reads replicas se. Writes ko sharding chahiye (mushkil) | Kai servers par **key se failaane** ke liye bana |
| Access pattern | Kai alag queries (reports, filters) | Jaane-pehchane patterns, zyadatar key se lookups |
| Fit | Paisa, orders, users, jahan rules hain | Logs, events, catalogs, sessions, bahut zyada writes |

- **"Structured vs unstructured" kamzor jawab hai.** Postgres JSON bhi store karta hai. MongoDB schema enforce kar sakta hai. **Queries, transactions aur scale** par decide karo.
- **NoSQL ke side effects:** joins nahi matlab sync mein rakhne ke liye **duplicated data**. Kamzor guarantees (kuch setups mein eventual consistency). Ad-hoc queries mushkil.
- **SQL ke side effects:** horizontal write scaling mushkil. Schema changes ko migrations chahiye.
- **Default advice:** Postgres se shuru karo. Jab specific zaroorat aaye (bahut high write rate, key-based access, flexible documents) tab NoSQL jodo.

**Farq / kya jodna hai:** "Structured vs unstructured" se aage badhkar queries, ACID transactions aur scale par decide karna bolo, aur NoSQL nodes mein key se partition + denormalization se joins avoid karta hai yeh samjhao.

### Cross Question 6: "Partitioning vs sharding."

**Candidate ne kya jawab diya:** Candidate ne kaha ki partitioning rows todta hai aur sharding "column wise" hota hai, saath mein user ID ya geography se shard karne ki baat ki (dono ko mix kar diya).

**Yeh asal mein kya poochta hai:** "Kya tum asli farq jaante ho?"

**Ek strong answer:**
- **Partitioning:** **ek table** ko **rule se** (date range, id ka hash, values ki list) chhote hisson mein todna. Aksar **ek database server ke andar**. Fayde: tez queries (database sirf zaroori hissa scan karta hai, jise **partition pruning** kehte hain), purana data hatana aasaan (partition drop karo), chhote indexes.
- **Sharding:** data ko **kai database servers** mein baantna. Har server (shard) **rows ka ek subset** rakhta hai, **shard key** (jaise user id ya region) se chuna hua. Fayda: **write aur storage scale ek machine se aage**.
- **Horizontal vs vertical:**
  - **Horizontal** = alag **rows** alag jagah (partitioning aur sharding dono aksar yahi matlab rakhte hain).
  - **Vertical** = alag **columns** alag jagah (shayad hi).
- **Sharding ki costs:** shard key savdhani se chuno (kharab key ek **hot shard** banati hai), cross-shard queries aur joins mushkil, shards ke across transactions mushkil, re-sharding dardnaak.
- **Aasaan line:** "Partitioning table todta hai. Sharding database ko servers mein todta hai."

**Farq / kya jodna hai:** Sharding column-wise nahi hota — dono horizontal (rows) hain; saaf line bolo: "Partitioning ek table ko server ke andar todta hai, sharding data ko multiple servers par shard key se baantta hai."

### Cross Question 7: "Failover database design karo."

**Candidate ne kya jawab diya:** Candidate ne primary aur replicas, primary par writes, replicas se reads, eventual consistency aur primary fail hone par replica promote karna bataya.

**Yeh asal mein kya poochta hai:** "Main database mar jaaye to system kaam karta rehta hai kaise?"

**Ek strong answer:**
1. **Primary** writes sambhalta hai. Ek ya zyada **replicas** uske changes copy karte hain.
2. **Do tarah ki copy:**
   - **Failover ke liye standby** (aksar doosre availability zone mein). **Synchronous** replication ke saath koi committed write kho nahi jaata. Writes thode slow. (Managed example: RDS Multi-AZ.)
   - **Read replicas** (asynchronous). Reads serve karti hain aur **thodi peeche** ho sakti hain (replication lag). Promote bhi ho sakti hain, lekin aakhri writes kho sakti hain.
3. **Detect:** har kuch second mein health checks. **Monitor** (managed service, ya Postgres ke liye etcd ke saath Patroni) tay karta hai primary mar gaya.
4. **Promote:** standby primary ban jaata hai. Application endpoint **move** hota hai (DNS name ya proxy naye primary par switch). Applications fail hue connections **retry** karti hain.
5. **Split brain se bacho:** pakka karo ki **purana primary lautne par writes accept na kare** (isse **fencing** kehte hain). Ek saath do primaries data kharab karti hain.
6. **Quote karne layak numbers:** **RPO** (kitna data khoya ja sakta hai: synchronous mein zero, asynchronous mein kuch second) aur **RTO** (outage kitni der: managed failover ke liye aam taur par 30 se 120 second).
7. **Test karo:** failover drills chalao. Kabhi test na hua failover andaza hai.
8. Failover ke baad **naya standby banao** taaki phir se protected raho.

**Farq / kya jodna hai:** Base design achha tha; health-check detection aur promotion mechanics, sync vs async replication, split-brain fencing, aur RPO/RTO numbers jodna chahiye.

### Cross Question 8: "CAP theorem kya hai? MongoDB kahan aata hai?"

**Candidate ne kya jawab diya:** Candidate ne CAP ko "koi bhi distributed system ek samay mein sirf do rakh sakta hai" bataya, MongoDB ko AP (eventual consistency + BASE) kaha, aur replica-set topology par "pakka nahi" bola.

**Yeh asal mein kya poochta hai:** "Kya tum CAP ko precisely bol sakte ho aur asli database par laagu kar sakte ho?"

**Ek strong answer:**
- **Consistency:** har read latest write dekhta hai.
- **Availability:** kaam karte node ko har request ka jawab milta hai.
- **Partition tolerance:** nodes ke beech network toot jaaye tab bhi system kaam karta hai.
- **CAP kya kehta hai (precisely):** distributed system mein **partitions hongi hi**, isliye P chhod nahi sakte. **Jab partition hoti hai**, tumhe chunna padta hai: **consistent raho** (kuch requests refuse karo) ya **available raho** (jawab do, shayad stale data ke saath). Jab **koi** partition nahi hai to dono mil sakte hain. Yeh "har samay teen mein se koi do chuno" **nahi** hai.
- **CP** (availability se zyada consistency): partition mein refuse ya wait. **AP** (consistency se zyada availability): jawab do, baad mein reconcile.
- **MongoDB:** default mein **CP** jaisa behave karta hai. Replica set mein **ek primary** writes leta hai. Agar primary nodes ki **majority** se kat jaaye to woh step down karta hai aur naya primary elect hone tak **writes ruk jaate hain**. Secondaries se reads **read preference** aur **read concern** ke hisaab se stale ho sakte hain, aur writes **write concern** par nirbhar. Isliye yeh **tunable** hai, lekin default CP hai, AP nahi.
- **Examples:** Cassandra aur DynamoDB (default settings) tunable consistency ke saath **AP** ki taraf. Traditional single-primary Postgres **CP** ki taraf (primary chala jaaye to writes nahi).
- **Ek aur naam jaanne layak:** **PACELC** jodta hai "warna, jab partition nahi, latency vs consistency".
- **ACID vs BASE:** ACID = Atomicity, Consistency, Isolation, Durability (strict, SQL). BASE = Basically Available, Soft state, Eventually consistent (relaxed, kai NoSQL). Candidate ne dono ka zikr kiya.

**Farq / kya jodna hai:** Do galtiyan thin: (1) CAP "pick two" nahi balki partition ke dauran C vs A choice hai; (2) MongoDB default **CP** hai (primary majority se katne par writes rukte hain).

---

## Role ke baare mein (interviewer ne kya kaha)

- **Lead** role: tumhe **product manager se requirement** milti hai, tum use **technical specs mein todte ho**, **team ke saath discuss** karte ho, aur **core architecture design** karte ho, baaki junior engineers ko dekar.
- Taiyaari: spec writing, task breakdown, delegation, code review, aur central hisse ki architecture.

## Behavioural notes

- Introduction saaf tha: saal, stack, ownership, teen logon ki team.
- Candidate ne interviewer se **terms dohrane ya define** karne ko kaha (failover database, CAP mein MongoDB ki jagah). Theek hai, aur time deta hai. Iske baad "pakka nahi" ki jagah **structured andaza** do.
- Pehle aadhe hisse mein 20 minute gaye aur fundamentals mein sirf 15, isliye fundamentals jaldi mein hue. Project story 5 minute tak rakho.
- Har "pakka nahi" ne topic khatam kar diya. Behtar: "Maine isse kaam nahi kiya. Main aise reason karunga..." aur jawab do.

---

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| Same alert explanation dohrana | "Do tarah: general (shared) aur personal (filtered)" se shuru karo |
| "Cron ko VM chahiye, Lambda nahi" | Lambda schedule ho sakta hai. Limits 15 minute aur state nahi |
| Cold start "15 minute baad" band | Idle time badalta hai. 15 minute maximum run time hai |
| "Lambda concurrency pakka nahi" | Parallel copies ki sankhya. Reserved (guarantee aur cap), provisioned (warm). Zaroori = rate x duration |
| Partitioning vs sharding | Partitioning table todta hai. Sharding data ko servers mein key se todta hai. Dono aksar horizontal |
| SQL vs NoSQL structured vs unstructured ke roop mein | Queries, transactions aur scale par decide karo |
| MongoDB AP ke roop mein | Default CP hai. Read aur write concerns se tunable |
| Mechanics ke bina failover | Detect, promote, endpoint move, purane primary ko fence. RPO aur RTO |

## Common mistakes

- CAP ko "koi bhi do chuno" kehna.
- P optional kehna kyunki users ek region mein hain.
- Sharding ko column splitting se confuse karna.
- Database ko sirf "structured vs unstructured" se chunna.
- Health checks, fencing aur test ke bina failover plan.
- Maanna ki keep-warm ping load ke dauran cold starts theek karti hai.
- Lambda use karte hue database connection limits bhoolna.
- "Pakka nahi" par topic khatam aur koi reasoning nahi.

## Practice questions (jawab dhako, zor se bolo)

1. Apna sabse mushkil project paanch steps mein, pehle aur baad ke numbers ke saath batao.
2. Tumhare design mein general aur personal alerts users tak kaise pahunchte hain?
3. Lambda ke paanch nuksan do.
4. Cold start ka cause kya hai, aur kam karne ke teen tareeke batao.
5. Lambda concurrency kya hai? 50 requests a second, har ek 0.5 second ke liye calculate karo.
6. Orders ke liye SQL ya NoSQL? Event logs ke liye? Kyun?
7. Partitioning vs sharding do sentences mein.
8. Database failover design karo. RPO aur RTO kya hain?
9. CAP precisely batao. MongoDB default mein kahan baithta hai?
10. Lead engineer product request ko tasks mein kaise badalta hai?
