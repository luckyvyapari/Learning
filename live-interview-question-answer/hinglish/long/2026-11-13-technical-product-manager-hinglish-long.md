# Technical Product Management Interview (Hinglish): Long Guide

English version: [long](../../2026-11-13-technical-product-manager/long/2026-11-13-technical-product-manager-long.md) | Quick: [hinglish quick](../quick/2026-11-13-technical-product-manager-hinglish-quick.md)

Tags: product-management, ai-llm-agents, system-design

## Main Question

> **Tum ek chhoti team ke akele product manager ho. Batao product kaise chalate ho: requirements tum tak kaise aate hain, prioritize kaise karte ho, client-specific aur generic kaam ke beech kaise decide karte ho, measure kaise karte ho, aur technical integration ke liye requirements document kaise likhte ho.**
> Interviewer technical depth bhi test karta hai: ML vs LLM, analytics tools, APIs vs message queues, retries.

**Matlab (easy):** Technical PM ko (1) tay karna hai kya banana hai aur kis order mein, (2) engineers ko document mein saaf samjhana hai, aur (3) itni technology samajhni hai ki achhe sawal pooch sake aur trade-offs judge kar sake.

**Short answer (pattern):**
1. Kai sources se input lo (tickets, interviews, analytics, sales, leadership).
2. Framework se score karo aur prioritize karo, goal se jodo.
3. **Generic core** banao, client-specific hisse ko **configurable** rakho (feature flags).
4. Aisa PRD likho jisme koi sawal khula na rahe: problem, goals, requirements, edge cases, metrics.
5. Events, funnels aur experiments se measure karo.

---

## Cross Questions

### Cross Question 1: Background aur change ki wajah

**Candidate ne kya jawab diya:** Usne kaha ki 6 saal corporate mein: 5 saal product management aur 1 saal engineering ka dava, pehli company mein pehla tech employee, doosri mein integrations aur returns detection, ab "product manager aur engineer dono" kyunki team lean hai. Badalne ki wajah: wahi sabse senior hai, seekhna thoda ruk gaya, kisi senior product insaan se guidance aur feedback chahiye.


**Matlab:** Apni story batao, aur move karne ki wajah aisi do jo shikayat jaisi na lage.

**Answer (easy):** Bolo kya kiya, phir bolo ki grow karna hai, senior logon se seekhna hai aur bada scope lena hai.

**Answer (technical):** "Mere 6 saal hain: 1 engineering mein, 5 product mein. Main ek chhote startup mein pehla tech hire tha aur phir akela PM bana. Main senior product leaders aur bade problems ke saath kaam karna chahta hoon taaki tezi se grow karun." Positive raho: "mentor se seekhna" strong wajah hai. "Meri learning ruk gayi hai" negative lag sakta hai, isliye ise growth ke roop mein frame karo.


**Farq / kya jodna hai:** Role ko jaisa hai waisa batao (lead engineer jo product kaam bhi karta hai), "5 saal PM" jaisa dava mat karo. Wajah forward-looking rakho, "stagnant" nahi.

---

### Cross Question 2: "Tum akele PM ho. Requirements tum tak kaise aate hain aur prioritize kaise karte ho?"

**Candidate ne kya jawab diya:** Requirements support tickets, user interviews, event tracking, founders ki new customers se baat aur sales team se aati hain. Prioritization: impact aur intensity dekhna, product ke saath roadmap.


**Matlab:** Apna intake process aur saaf method dikhao, gut feeling nahi.

**Answer (easy):** Kai sources ek list mein jaate hain. Phir list ko simple method se score karo aur zyadatar ko "nahi" bolo.

**Answer (technical):**
- **Sources:**
  - Support tickets (bugs aur feature requests)
  - User interviews (kaun si friction mehsoos karte hain)
  - Product analytics (pages aur components par events)
  - Sales aur customer success (kya deals rokta hai)
  - Founders aur leadership (strategy)
- **Ek backlog:** sab kuch ek jagah, source, customer aur type se tag kiya hua.
- **Score karo:** **RICE** = (Reach x Impact x Confidence) / Effort. Ya speed ke liye Impact vs Effort.
- **Goal se jodo:** har quarter ke ek ya do goals (jaise "ek session mein research time kam karo"). Jo items goal ko nahi hilate woh wait karte hain.
- **Capacity split:** jaise 60% roadmap, 20% bugs aur debt, 20% customer asks.
- **Communicate karo:** dikhta hua roadmap, aur wajah ke saath saaf "nahi".


**Farq / kya jodna hai:** Ek framework ka naam lo (RICE) aur ek real example se batao ek request ko kaise ranked kiya.

---

### Cross Question 3: "Sales ki request ek client ki problem solve karti hai. Us client ke liye banaoge ya generic?"

**Candidate ne kya jawab diya:** Usne kaha dono tareeke hote hain: kabhi sirf ek client ke liye (feature flag dashboard se enable ya disable), kabhi generic. North star metric: ek research session mein lagne wala samay.


**Matlab:** Custom kaam aur scalable product ke beech classic trade-off.

**Answer (easy):** Common hissa sabke liye banao. Client-specific hissa ek switch ke peeche rakho.

**Answer (technical):**
- **Pehle poochho:** ek client hai ya pattern? Kitne doosron ne maanga? Kitna revenue juda hai? Product vision mein fit hota hai?
- **Thumb rule:** **generic** banao agar 2 ya zyada clients ko chahiye, ya strategy ko hilata hai. **Client-specific** sirf strategic client ke liye banao, aur use **isolated** rakho.
- **Client-specific bina gandagi ke kaise:** **feature flags** aur per-tenant configuration. Dashboard tay karta hai kise feature milega. White-label branding wahi idea hai.
- **Custom kaam ki cost:** zyada code paths, mushkil testing, dheema roadmap. Ise debt ki tarah track karo.
- **Contract ka nazariya:** customization ke liye charge karo ya commitment maango.


**Farq / kya jodna hai:** Saaf rule do: jab 2 ya zyada clients ko wahi chahiye ya core metric hilta hai to generic; warna flag ke peeche client-specific, aur time-box.

---

### Cross Question 4: "Tum news alerts bhej rahe ho ya stock alerts?" / "News aur social data kaise laate ho?"

**Candidate ne kya jawab diya:** Stock alerts hain, news alerts nahi. Noise kam karna: news, Reddit, Bluesky, Google Trends sab jagah se data laate hain. News ke liye third-party APIs, social ke liye workers, entity tagging (NER) aur ML se enrich. Pehle Twitter bhi use hota tha.


**Matlab:** Kya tum apne product ka data flow samajhte ho?

**Answer (easy):** Product ka promise ek sentence mein, phir data path teen steps mein.

**Answer (technical):** Product ka promise: "Users ko news sites, forums aur social networks par jaana nahi padta. Hum signals ko ek jagah laate hain aur unki summary dete hain." Data path: **third-party news APIs aur social sources** (Reddit, ek social network, search trends) background **workers** ke through backend mein jaate hain, **tag** hote hain (stock, sentiment, source) aur store hote hain, phir **summarize** hote hain aur dikhaye jaate hain. Bolo ki alag sources ke data ki quality alag hoti hai aur use score kiya jaata hai.


**Farq / kya jodna hai:** Achha jawab. Jodo: data quality aur duplicates kaise sambhalte ho, aur ye sab kitni der mein refresh hota hai.

---

### Cross Question 5: "ML ya generative AI? LLMs mein kyun move kiya?" / "Bas bada pre-trained model kyun nahi?"

**Candidate ne kya jawab diya:** Pehle purely ML tha (apne GPUs), ab multi-agent summarization engine banaya jiski efficacy achhi nikli, evals se model chuna. Ab in-house ML se LLMs par ja rahe hain kyunki ML costly hai. RAG aur trust layer (source attribution, confidence scoring, hallucination guardrails) bhi zaroori.


**Matlab:** Kya tum classic ML aur LLMs ke trade-offs samajhte ho?

**Answer (easy):** Classic ML ek narrow task ke liye achha hai jo naapa ja sake. LLMs language ke liye achhe hain, lekin cheezein gadh sakte hain.

**Answer (technical):**

| | Classic ML | LLM |
|---|---|---|
| Kis mein achha | Narrow, repeatable tasks (sentiment classify, predict) | Summaries, language, flexible tasks |
| Data chahiye | Tumhara labelled data | Thoda, prompts ke saath |
| Cost | Tumhare GPUs aur maintain karne ki team | Per-token API cost |
| Risk | Retraining chahiye | Hallucination, badalta behavior |
| Control | Zyada | Kam |

- **Mix kyun:** move evaluation sets se tay hua jinhone dikhaya kaun sa model fit hai.
- **Sirf "GPT" kyun nahi:** use **tumhare users ka private data** (uploaded documents) nahi pata, aur woh galat ho sakta hai. To **RAG** banao (pehle apna data retrieve karo) plus **trust layer**: guardrails, **source citation**, aur **confidence scores**.


**Farq / kya jodna hai:** Jawab achha tha. Cost ke numbers ya ek eval result jodo (kitna sasta ya kitna better).

---

### Cross Question 6: "Architecture change (ML se LLM/RAG) kaun decide karta hai: tum ya engineering?"

**Candidate ne kya jawab diya:** Usne kaha ki ye faisla woh aur founders milkar karte hain, prioritization ke saath, bugs aur features ke beech.


**Matlab:** Kya tum decision ownership samajhte ho?

**Answer (easy):** PM "kya aur kyun" own karta hai. Engineering "kaise" own karti hai. Bade choices saath mein hote hain.

**Answer (technical):** "Product decision (kaun si problem, kaun sa outcome, kaun sa risk) founders ke saath mera hai. Technical design (models, infrastructure) engineering se aata hai, cost, quality aur timeline par mere input ke saath. Main options aur trade-offs laata hoon, aur hum saath mein decide karte hain." Yeh claim mat karo ki akele tum architecture decide karte ho.


**Farq / kya jodna hai:** Spasht bolo: product "kya aur kyun" decide karta hai, engineering "kaise" aur feasibility. Trade-off dono milkar tay karte hain.

---

### Cross Question 7: "Kaun sa analytics tool aur kaun se events track karte ho? Google Analytics se PostHog kyun?"

**Candidate ne kya jawab diya:** Abhi Google Analytics, PostHog par jaane ka plan hai (A/B testing, feature flags, session replay, analytics ek jagah, sasta). Primary metric research session ka samay jo kam hua. PostHog implement nahi kiya, sirf plan hai. Interviewer ne bataya ki PostHog mein har event ka tag nahi lagana padta (autocapture).


**Matlab:** Kya tum tools wajah se chunte ho?

**Answer (easy):** Google Analytics web traffic ke liye hai. PostHog product behavior aur experiments ke liye.

**Answer (technical):**
- **Kya track karna hai:** key events (sign up, search, report generated, signal viewed), **ek research session ka time**, **har signal par feedback** (useful: haan ya nahi), activation, retention, funnels.
- **PostHog kyun:** event-based **product analytics** (funnels, retention, cohorts), **feature flags**, **A/B tests**, **session replay**, aur kuch AI-observability features, sab ek tool mein. Data privacy ke liye **self-host** ka option.
- **GA par kyun nahi:** woh traffic aur marketing ke around bana hai, isliye product ke sawalon ke liye workarounds lagte hain, aur flags aur replays ke liye alag tools jodne padte.
- **Switch ki cost:** events dobara instrument karo, history ke liye purana data rakho.


**Farq / kya jodna hai:** Honest raha ("implement nahi kiya"). Events ki ek list taiyaar rakho (signup, alert click, report open, retention).

---

### Cross Question 8: "Tum code bhi karte ho. Kaun sa stack? Khud code likhte ho ya LLMs?"

**Candidate ne kya jawab diya:** Stack: JavaScript (Next, React, Node, Express), Python (FastAPI, Flask, kabhi Django), Golang open-source projects. Coding apne aap aur LLM ki madad se, office aur personal kaam do hisson mein.


**Matlab:** Depth, aur AI tools kaise use karte ho.

**Answer (easy):** Stack ka naam lo, aur AI madad ke baare mein honest raho.

**Answer (technical):** "JavaScript (Next.js, React, Express ke saath Node), Python (FastAPI, Flask, Django), thoda Go. Main boilerplate, tests aur exploration ke liye AI assistants use karta hoon, aur sab kuch review karta hoon. Core logic main khud likhta hoon aur security khud check karta hoon." Strong point: "Main pull requests padh sakta hoon aur team se banwane se pehle ideas ko prototype karke test kar sakta hoon."


**Farq / kya jodna hai:** Jawab mein saaf bolo kitna code khud likhta hai aur AI par kya chhodta hai, aur review rule.

---

### Cross Question 9: "Tumhare API / MCP ke clients kaun hain? Woh use kaise karte hain?"

**Candidate ne kya jawab diya:** Kuch clients dashboard nahi chahte the, unhe API chahiye the, isliye API platform banaya. Ab MCP layer de rahe hain taaki client apna LLM (Claude, Gemini) jod kar apna agent system bana sake.


**Matlab:** Kya tum apne integration customers ko samajhte ho?

**Answer (easy):** Kuch customers API se data chahte hain, kuch apna AI tumhare product mein plug karna chahte hain.

**Answer (technical):** "Shuruaati clients dashboard ki jagah APIs chahte the, to humne API platform banaya. AI agents popular hone ke baad, unhone in-house agent systems banane ko kaha. Isliye hamara ab ka approach: **hum apna data aur actions MCP server aur APIs ke through expose karte hain, aur client apna LLM connect karta hai**." Jodo: auth (API keys ya OAuth), rate limits, usage metering, versioning, documentation.


**Farq / kya jodna hai:** Achha. Jodo: kaun se clients, kitne, aur MCP ka kaunsa data expose hota hai (auth aur rate limit).

---

### Cross Question 10: "Ek integration ka PRD likho: dealership system se appointment data roz manufacturer (OEM) ko jaata hai."

**Candidate ne kya jawab diya:** Assignment mein dealership se manufacturer (OEM) ko appointment data bhejna tha. Usne PRD ka structure bataya: problem ya objective, core requirements (functional, non-functional), data payload ya schema, SLAs, user stories (REST API aur webhook, dealer users), acceptance criteria, out of scope, success metrics, reliability aur breaking areas.


**Matlab:** "Solve karo" nahi, ek aise document ka **structure** dikhao jo engineers ke saath aage-peeche rokta hai.

**Answer (easy):** PRD yeh batata hai: kyun, kiske liye, exactly kya, fail hua to kya, kaise pata chale ki kaam kiya.

**Answer (technical):** PRD outline:

1. **Overview:** chhota summary aur date.
2. **Problem statement:** OEM ko analytics ke liye roz appointment data chahiye. Aaj yeh manual hai ya missing.
3. **Goals aur non-goals:** goal = automatic daily delivery. Non-goal = real-time streaming, OEM par data edit karna.
4. **Users aur stakeholders:** dealership staff, OEM analytics team, integration engineers, support.
5. **Scope:** kaun se fields (appointment id, vehicle, service type, time, dealership id), kaun si dealerships, history backfill?
6. **Functional requirements:**
   - Tay time par pichhle din ke appointments extract karo.
   - OEM format mein transform karo (field mapping table).
   - Agreed channel (API ya file drop) se bhejo.
   - Cancelled aur rescheduled appointments handle karo (updates, duplicates nahi).
   - **Authentication** (OAuth2 ya JWT, key rotation).
   - Idempotent delivery (repeat se duplicate nahi).
7. **Non-functional requirements:**
   - **Latency:** p95 request par 1 second se kam (API ke liye), ya job tay window mein khatam.
   - **Reliability:** 99.9% delivery success.
   - **Scalability:** dealerships ki sankhya aur roz ke records.
   - **Security:** transit aur rest mein encryption, personal data mask, access logs.
   - **Compliance:** data-sharing consent.
8. **Edge cases aur error handling:** schema mismatch, khali din, partial failure, duplicate record, time zones, retries aur dead-letter handling, dealership ko kya dikhta hai.
9. **Success metrics** (agle sawal mein).
10. **Rollout:** 2 dealerships ke saath pilot, phir expand. Rollback plan.
11. **Dependencies aur risks:** OEM API changes, dealership system downtime.
12. **Open questions aur owners.**
13. **Appendix:** field mapping, sample payloads, sequence diagram.


**Farq / kya jodna hai:** Structure bahut achha. Jodo: dependencies, rollout plan, risks aur open questions.

---

### Cross Question 11: "API integration ke success metrics kya hain?" (metric, number nahi)

**Candidate ne kya jawab diya:** Pehle "5% se kam errors" jaise number bola; interviewer ne kaha number nahi metric chahiye. Phir bola daily reported error percentage.


**Matlab:** Health ke measurable signals chuno.

**Answer (easy):** Data pahuncha, sahi tha, aur time par tha?

**Answer (technical):**

| Metric | Kya batata hai |
|---|---|
| **Delivery success rate** (delivered records / expected records) | Headline number |
| **Error rate** (failed requests / total) | Health, threshold se upar alerts ke saath |
| **Data freshness** (event se delivery tak ka time) | Time par hai? |
| **Completeness** (required fields bhare hue) | Quality |
| **Duplicate rate** | Kya idempotency kaam kar rahi hai? |
| **Reconciliation mismatch** (source vs destination ki counts) | Chupa hua data loss |
| **Latency p95 / p99** | Performance |
| **Retry count aur dead-letter volume** | Chhupi pareshani |
| **Naye dealership ko onboard karne ka time** | Business scale |

Ek **primary** metric (delivery success rate) aur kuch **guardrail** metrics bolo. Kamzor answer sirf "error percentage" hai.


**Farq / kya jodna hai:** Metrics: **API success rate, error rate, P95 latency, data delivery delay, retry success rate.** Pehle metric naam, phir target.

---

### Cross Question 12: "Integration mein authentication?"

**Candidate ne kya jawab diya:** Interviewer ne poocha authentication details ke baare mein. Usne kaha functional requirement mein authentication (session ya JWT), non-functional mein P95 latency (95% requests 1 second se kam).


**Matlab:** Security mat bhoolo.

**Answer (easy):** Do systems ko ek doosre ko prove karna hota hai ki woh kaun hain.

**Answer (technical):** Ise functional requirements ke neeche rakho: **OAuth2 client credentials** ya **JWT** (service-to-service), ya simple cases ke liye **API keys**, high security ke liye **mTLS**. Token expiry, key rotation, least privilege (sirf zaroori data padho), IP allow-listing, aur audit logs jodo. **p95 latency** aur availability non-functional requirements ke neeche rakho.


**Farq / kya jodna hai:** System-to-system integration ke liye **API key ya OAuth client credentials aur mutual TLS** bolo, sirf session ya JWT nahi.

---

### Cross Question 13: "RabbitMQ ya Kafka ke saath retry mechanism banaoge? Kyun?"

**Candidate ne kya jawab diya:** Usne kaha Kafka use nahi kiya, BullMQ kiya hai, aur retry khud nahi banaya. Interviewer ne poocha queue mein retry kyun chahiye; usne kaha downstream schema mismatch ya DB spike se event lost ho sakta hai, isliye retry ya DLQ.


**Matlab:** Message fail ho to kya hota hai?

**Answer (easy):** Haan. Retries ke bina, ek chhoti problem (database spike, schema mismatch) server up hote hue bhi event kho sakti hai.

**Answer (technical):**
- **Retry kyun:** temporary failures hoti hain (downstream slow, database spike, deployment).
- **Kaise:** **exponential backoff** ke saath retry (1s, 5s, 30s wait), **max tries**, phir manual ya baad ke handling ke liye **dead-letter queue (DLQ)**, plus alert.
- Permanent errors (kharab data) **retry mat karo**. Seedha DLQ mein bhejo.
- **Consumers idempotent hone chahiye**, kyunki retries aur at-least-once delivery duplicates banate hain.
- **RabbitMQ vs Kafka:** RabbitMQ classic broker hai (queues, routing, per-message ack, dead-letter exchanges). Kafka ek log hai (high throughput, replay, retention, consumer groups, retries tum retry topics se banate ho). Honestly bolna theek hai ki tumne kaun sa use kiya hai.


**Farq / kya jodna hai:** Behtar: queue message ko rakhti hai lekin **consumer fail ho to retry with backoff aur dead-letter queue** chahiye, aur consumer idempotent rakho.

---

### Cross Question 14: "API vs queue-based messaging: fayde aur nuksan?"

**Candidate ne kya jawab diya:** API vs queue: API synchronous request-response hai; queue asynchronous, jaise OTP ya email jahan response ka intezaar nahi karna.


**Matlab:** Kab direct calls, kab queue.

**Answer (easy):** API call phone call hai: tum jawab ka intezaar karte ho. Queue letter box hai: message daalo aur aage badho.

**Answer (technical):**

| | Direct API (synchronous) | Queue (asynchronous) |
|---|---|---|
| Response | Turant | Baad mein |
| Coupling | Tight (dono up hone chahiye) | Loose |
| Failure | Caller ko error turant dikhta hai | Message wait karta hai aur retry hota hai |
| Spikes | Receiver overload ho sakta hai | Queue load absorb karti hai |
| Complexity | Simple | Zyada parts, debugging mushkil |
| Ordering aur exactly-once | Samajhna aasaan | Dhyan chahiye (idempotency, ordering) |
| Best for | User jawab ka wait kare, quick reads | Background jobs, integrations, fan-out, spikes |

Rule: **jab caller ko abhi jawab chahiye to API. Jab kaam baad mein ho sakta hai ya failures se bachna chahiye to queue.** Kai systems dono use karte hain: API request leti hai aur job queue mein daalti hai (dekho [2026-12-02-system-design-engineer](../../2026-12-02-system-design-engineer/long/2026-12-02-system-design-engineer-long.md)).


**Farq / kya jodna hai:** Table do: API (tez response, tight coupling) vs queue (decoupled, retries, load smoothing, lekin eventual consistency).

---

### Cross Question 15: "Tumhari team integrations automate karne ke liye AI agents kaise apna rahi hai? PMs ki kaise madad?"

**Candidate ne kya jawab diya:** Usne interviewer se unke AI automation studio ke baare mein poochha (adoption, efficacy, PMs ko kaise madad). Jawab: PRD aur kickoff kam hue aur zyada integrations jaldi deliver hote hain. Candidate ne kaha ki uski company mein bhi zyadatar PRDs AI likhta hai.


**Matlab:** Kya tum AI tooling ke baare mein practically baat kar sakte ho?

**Answer (easy):** Bolo kaun sa workflow badla, kisko fayda, aur kaise naapa.

**Answer (technical):** **Problem, change, result** use karo:
- **Problem:** dealership staff ko customer, vehicle aur service details lane ke liye bahut manual calls karni padti thi.
- **Change:** ek agent systems ko call karta hai aur ek hi jawab return karta hai.
- **Result aur measures:** har task ka time, manual steps ki sankhya, error rate, user adoption.
- **PMs ke liye:** tez prototypes, tez integration setup, har integration par kam engineering time.
- **Risks jinka naam lena hai:** accuracy, access permissions, cost, zaroori actions ke liye human in the loop.


**Farq / kya jodna hai:** Achha sawal. Jodo ek follow-up: "adoption ka kaunsa metric dekhte ho?"

---

### Cross Question 16: "PM interviews mein candidate ko kaun se sawal expect karne chahiye?"

**Candidate ne kya jawab diya:** Ye call ke baad ki commentary hai: usne kaha PM interviews kisi ek agenda tak nahi hote, open-ended hote hain (jaise kisi product ka user base kaise badhaoge), aur technical hona madad karta hai.


**Matlab:** Interviewer batata hai interviews aam taur par kaise hote hain.

**Answer (easy):** Past work, kabhi kabhi system design ya basic data structures, aur open-ended case sawal.

**Answer (technical):** Expect karo:
- **Past work deep-dive:** decisions, trade-offs, metrics, galtiyan.
- **Product sense:** "Product X improve karo", "Bada company problem Y ko kaise approach karegi?"
- **Execution:** prioritization, metrics, PRD, launch plan.
- **Technical:** APIs, databases, queues, AI basics, kabhi kabhi system design.
- **Behavioral:** conflict, failure, bina authority ke influence.
**Situation, Task, Action, Result** form mein 3 stories taiyaar rakho (ek launch, ek failure, ek conflict).


**Farq / kya jodna hai:** PM prep: product sense, metrics, prioritization aur PRD likhna, har ek ke 2 se 3 example taiyaar rakho.

---

## Frameworks jo yaad rakhne hain

| Zaroorat | Kya use karein |
|---|---|
| Prioritize | RICE, ya Impact vs Effort |
| Client-specific request | Pattern check, generic core, feature flag |
| PRD likhna | Problem, goals, scope, requirements (functional, non-functional), edge cases, metrics, rollout, risks |
| Integration health | Delivery success, error rate, freshness, completeness, duplicates, reconciliation |
| Retries | Backoff, max tries, DLQ, idempotent consumers |
| API vs queue | Jawab abhi chahiye = API. Wait kar sakta hai ya failure se bachna hai = queue |

## Common Mistakes
- "Main gut se prioritize karta hoon" ya koi framework nahi.
- Ek client ke liye bina isolation ke custom kaam.
- Bina edge cases ya metrics ka PRD.
- Sirf ek metric ("error percentage").
- Security bhoolna (authentication, personal data).
- Aise tools ka claim jo use nahi kiye.
