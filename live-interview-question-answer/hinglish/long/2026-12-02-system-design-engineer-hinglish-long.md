# System Design Interview (Hinglish): Task Orchestration System: Long Guide

English version (poora code, tables aur migrations yahan hain): [long](../../2026-12-02-system-design-engineer/long/2026-12-02-system-design-engineer-long.md) | Quick: [hinglish quick](../quick/2026-12-02-system-design-engineer-hinglish-quick.md)

Interview date: 2026-12-02. Yeh guide **do recordings** par based hai: ek **introductory round** (past kaam, product sawal) aur ek **system design round** (lagbhag 70 minute). Code blocks aur migrations English guide mein hain; yahan **sawal, candidate ka jawab, strong answer aur farq** hain.

Tags: system-design, php-laravel, caching-queues-search, node-backend-api, devops-cloud

## Guide kaise padhein
Har cross question mein teen hisse: **Candidate ne kya jawab diya** (asli call se), **Ek strong answer**, aur **Farq / kya jodna hai**. Jo sawal call mein poochha nahi gaya (sirf practice ke liye) wahan yeh saaf likha hai.

---

## Main question

> **Ek task orchestration system design karo.** User (UI ya API) ko simple, tez flow dikhe. Piche kai slow steps kai microservices aur serverless functions par chalte hain. System alag workflows (branches ke saath) sambhale, jaise e-commerce checkout (inventory reserve, payment reserve, charge) ya media pipeline (video transcode, images compress, metadata update, CDN push).

**Easy matlab:** ek button dabao aur turant "request mil gayi" ka jawab aaye. Piche kai steps sahi order mein chalein, aur system kisi job ko kabhi na bhoole.

**Pehle yeh bolo (short answer):** "Client request bhejta hai. Main **unique ID ke saath job save** karta hoon, kaam **queue** par daalta hoon, aur turant **`202 Accepted` plus ID** return karta hoon. Workers steps chalate hain aur job state update karte hain. Client **`GET /jobs/{id}`** se result dekhta hai."

**Yaad rakhne wali picture (restaurant):**
- Order counter = **API Gateway + Workflow Service**
- Token number = **`jobId`**
- Ticket rail = **Queue**
- Cooks = **Workers**
- Status board = **DB (truth) + Redis (tez copy)**
- Token se board dekhna = **`GET /jobs/{jobId}`**

```text
Client
  | POST /checkout  (+ Idempotency-Key)
  v
API Gateway   (auth, rate limit, validate, route)
  v
Workflow Service
  1. check Idempotency-Key in Redis
  2. ONE DB transaction: save job (PENDING) + outbox message
  3. reply 202 + jobId
  v
Outbox relay --> Queue (Kafka / SQS, one topic per workflow)
                   v
                 Workers (containers or serverless)
                   - read the step list
                   - call the microservice (with jobId)
                   - save state in DB, refresh Redis
                   - publish next step, or undo on failure

Client polls:  GET /jobs/{jobId}  -->  Redis (hit) or DB (miss)
```

---

## Words jo chahiye

| Word | Easy matlab |
|---|---|
| **Idempotent** | Wahi request dobara bhejne par bhi end result wahi, koi double kaam nahi |
| **Outbox pattern** | "Queue mein daalo" message ko job ke saath DB transaction mein save karo, taaki job save ho aur queue na ho aisa kabhi na ho |
| **Saga / compensation** | Koi step fail ho to pehle ho chuke steps ko ulte order mein undo karo |
| **At-least-once delivery** | Message do baar aa sakta hai, isliye steps repeat par safe hone chahiye |
| **Polling** | Client baar baar status poochta hai |
| **API Gateway** | Front door: auth, rate limit, validation, routing |
| **Dead-letter queue** | Jo messages bahut baar fail hue unke liye alag queue |
| **Choreography vs orchestration** | Services khud ek doosre ko trigger karein vs ek centre sab control kare |

---

## Part 1: Introductory round (past kaam aur product sawal)

Pehle recording mein ek introductory round tha jisme interviewer ne past kaam, product soch aur AI tools ke baare mein poochha.

### Cross Question A: "Introduction do aur batao kaun sa hissa tumne banaya."

**Candidate ne kya jawab diya:** lagbhag saade chhe saal ka full-stack engineer, abhi teen engineers ki team lead karta hai ek sentiment-analysis product par. Stack: React, Node, Next, Python (Django, Flask, FastAPI), LangChain aur graph se AI kaam, kuch Go open-source kaam. Dashboard (core product) par sabse zyada kaam: UI, backend microservices aur DevOps bhi, kyunki dedicated DevOps person nahi hai.

**Ek strong answer:** scope plain words mein batao aur **product ka angle jodo**: "Main product manager aur founders ke saath baith kar tay karta hoon kya banana hai."

**Farq / kya jodna hai:** jawab theek tha. Product-angle line jodo, kyunki yeh round product-sochne wale logon ke liye tha.

### Cross Question B: "Ek feature batao jiska target goal tha. Kaise pakka kiya ki goal mila?"

**Candidate ne kya jawab diya:** alerting feature banaya jo strong signals dikhata hai taaki users har stock ki research na karein. Pehle frontend aur backend architecture sochi, serverless functions (Lambda) chune, Elasticsearch primary database, kuch enterprise customers par test kiya, phir user settings jode. Dashboard 0.5 second mein dikhana tha aur har 15 minute par notifications push karni thi, isliye Redis caching layer lagayi. Goal ke measurement ka koi saaf metric nahi bataya.

**Ek strong answer:** **Goal, Build, Launch, Measure, Learn**: goal (kam research mein strong signals), metric (alert click-through, action tak pahunche alerts, har session mein bacha samay, alerts use karne walon ka retention), pehle patla version ek signal type ke liye, flag ke saath chhote group ko, phir sabko. "Product manager ke saath maine **code se pehle** tay kiya ki kaun sa result success maana jayega."

**Farq / kya jodna hai:** architecture ki baat achhi thi, lekin **measurement missing** tha. Metric aur before/after comparison jodo.

### Cross Question C: "Pricing model kya hai?" aur "E-commerce returns kam karne ka core logic kya hai?"

**Candidate ne kya jawab diya:** B2B product hai jo sales aur marketing team ke zariye bikta hai (pricing public nahi). Pichhla product B2B2C tha. Returns ka logic: merchant ko sale par paisa milta hai, return par jaata hai. Dashboard, widget (shopper return, exchange ya credit chun sakta hai) aur ML flags jo bataate hain kaun sa order return hone ki sambhavna rakhta hai; merchant ko flag dikhta hai.

**Ek strong answer:** pricing models (per seat, usage-based, tiered, platform fee plus usage) ek table mein batao, sales-led vs self-serve ka farq, aur poochho: kaun pay karta hai, kaun use karta hai, value metric kya hai, competitors kitna charge karte hain. Returns ka logic: problem (refund, dono taraf shipping, handling, khoyi sale), phir levers (dashboard, widget, rules per merchant).

**Farq / kya jodna hai:** returns ka explanation achha tha. Pricing par "closed product" kehkar rukna kam tha; options aur sawal jodo.

### Cross Question D: "Returns kam hone ki metric kaise track karte ho? Paise mein value kaise dikhate ho?"

**Candidate ne kya jawab diya:** return count track kiya (100 se 60, yaani 40% kami). Dollars mein exact number nahi bata paya, "tech team ne yeh track nahi kiya", aur kaha ki alag merchants mein alag hoga.

**Ek strong answer:** same type ke orders compare karo, behtar: **control group ya A/B test**, phir formula: **bachi hui paisa = bache returns x ek return ki average cost** (refund, dono taraf shipping, handling, resale loss). Merchant ko dashboard par "Is mahine aapne $X bachaye" dikhao. Agar paisa track nahi kiya to honestly bolo aur formula do.

**Farq / kya jodna hai:** interviewer ne kaha "sab paise ka part dekhte hain". Candidate ne count diya lekin **paise ka formula nahi**. Yeh jodo.

### Cross Question E: "Conversion 20% par do quarter se atka hai. Kaise badhaoge?"

**Candidate ne kya jawab diya:** pehle poochha tech sawal hai ya product sawal. Phir bola: market expand karo (naye interview-prep areas), freemium model, upsell, metrics dekho, feature flags ke saath A/B tests. Metrics: primary = kitne users kitna samay content par dete hain, guardrail = subscription mein percentage drop. Activation pehle din par taaki user wapas aaye.

**Ek strong answer:** **structure**: clarify karo, **funnel todo** (visit se payment tak), sabse bada drop dhundo, segment karo, hypotheses (trust, clarity, friction, pricing, urgency), RICE se prioritize karke A/B test, phir retention aur referrals.

**Farq / kya jodna hai:** ideas theek the lekin funnel breakdown nahi tha. Pehle sabse bada drop dhundo.

### Cross Question F: "AI coding agents ke saath kaise kaam karte ho? Vague problem se delivery tak flow batao."

**Candidate ne kya jawab diya:** Claude Code, GitHub Copilot (code review), Cursor, research ke liye Claude aur Gemini. Flow: founders ya sales se badi problem, product managers ke saath prioritize, PRD, architecture document (AI se, har step par human check), phir spec-driven design, specs Jira par, chhota model se build, CI aur integrated tests, review, production.

**Ek strong answer:** wahi flow, aur **review rule** ek line mein: "AI draft karta hai, main decide aur review karta hoon; tests aur code review safety net hain."

**Farq / kya jodna hai:** flow achha tha. Review rule jodo.

---

## Part 2: System design round

### Cross Question 1: "Async workflows ki state kaise manage karoge? 'State management' ka kya matlab hai?"

**Yeh asal mein kya poochta hai:** "Kya tum samajhte ho ki piche kai services ek graph mein chalti hain, aur kisi bhi pal batana padta hai ki job kahan hai?"

**Candidate ne kya jawab diya:** state management ka matlab kisi bhi task ka step track karna (checkout, inventory, payment ya media mein video, metadata, image compression). Frontend backend ko call karta hai, backend sab sambhalta hai. Interviewer ne kaha ki yeh sirf ek hissa hai: ek root node hai jisse kai parallel (leaf) steps nikalte hain, ya serial steps; jaise upload ke saath hi validation parallel chal sakti hai.

**Ek strong answer:** "State matlab **har job aur har step ka status**: PENDING, RUNNING, SUCCEEDED, FAILED, COMPENSATED. Job ek **graph** hai: kuch steps serial, kuch parallel. Source of truth **DB** hai; Redis sirf tez copy."

**Farq / kya jodna hai:** candidate ne linear flow socha; graph aur parallel steps jodo.

### Cross Question 2: "Minimum requirements kya hain? Diagram banao."

**Candidate ne kya jawab diya:** functional: external APIs ko internal microservices ke saath coordinate karna, diverse branching workflows, har API ke liye retry with backoff. Non-functional: idempotency, durability, high availability, scalability with burst handling. Excalidraw par diagram share kiya (screen share mein beech mein dikkat aayi, dobara share karna pada).

**Ek strong answer:** functional (workflow start karo, state track karo, steps chalao, fail par undo, status do) aur non-functional (durability, availability, burst handling, observability) alag likho, phir ek simple system se shuru karo.

**Farq / kya jodna hai:** interviewer ne kaha pehle sirf functional par dhyaan do. Screen-share pehle test karo.

### Cross Question 3: "Idempotency to REST ka hissa hai. Isko requirement kyun likha?"

**Candidate ne kya jawab diya:** usne kaha ki wo isko miss nahi karna chahta. Interviewer ne samjhaya ki REST service mein yeh standard ka hissa hai; RPC mein alag baat hoti. Candidate ne phir high availability aur durability par shift kiya.

**Ek strong answer:** "REST sirf **vaada** karta hai (GET, PUT, DELETE idempotent). **POST nahi hai**, aur checkout double charge kar sakta hai. Isliye mera code **Idempotency-Key header** use karta hai." Yeh dikhata hai ki tumhe pata hai REST kitna deta hai aur kitna tumhe khud karna hai.

**Farq / kya jodna hai:** candidate ne point chhod diya. Behtar hota ki wo POST ka example deta.

### Cross Question 4: "Scalability ka koi number socha hai?"

**Candidate ne kya jawab diya:** koi number nahi diya, "scalability baad mein karenge" jaisa bola.

**Ek strong answer:** "100 jobs per second, har job mein 5 steps, har step 2 second: lagbhag **1,000 workers** ek saath. Lagbhag 8.6 million jobs din mein, lagbhag 60 GB din mein, lagbhag 1,000 status reads per second (Redis se)." Numbers ko "assumption" bolkar do.

**Farq / kya jodna hai:** **ek number jodo**, chahe andaza ho.

### Cross Question 5: "Caching aur idempotency ka kya sambandh hai?"

**Candidate ne kya jawab diya:** usne kaha ki sambandh nahi hai. Idempotency duplicate rokne ka tareeka hai; caching speed ke liye hai. Cache isliye kyunki client status baar baar maangta hai, aur DB par load nahi dalna.

**Ek strong answer:** wahi, aur ek jod: **Redis idempotency check ko bhi tez** kar sakta hai (key dekhne ke liye), lekin truth DB ka unique index hai.

**Farq / kya jodna hai:** jawab sahi tha. Jod sirf ek line ka hai.

### Cross Question 6: "Ek workflow shuru se ant tak chalao."

**Candidate ne kya jawab diya:** media example liya: `/content` par POST, payload ID generate, gateway, workflow service, payload validate, phir video transcode lambda, metadata API, image compression API, CDN lambda. Candidate ne pehle bola ki media par zyada kaam nahi kiya, aur interviewer ne kaha jo example tumhare kareeb ho wahi lo.

**Ek strong answer:** apna sabse paas ka example (checkout) chuno aur 8 steps bolo (request, idempotency, transaction, 202, outbox, worker, failure, polling).

**Farq / kya jodna hai:** jo example tumhe aata hai wahi chuno, aur step-by-step bolo.

### Cross Question 7: "System sahi workflow kaise chunta hai (media vs payment)?"

**Candidate ne kya jawab diya:** do alag endpoints: `/checkout` aur `/content`; route ke hisaab se workflow chuna jaata hai.

**Ek strong answer:** wahi: **alag endpoints** (ya workflow type field), gateway route karta hai. Interviewer ne jo example diya (Canva ki tarah, UI mein simple, piche 100 services) usse jodo: bahar simple, andar complex.

**Farq / kya jodna hai:** sahi jawab, lekin shuru mein interviewer ko samjhana pada. Pehle hi bolo ki endpoints workflow ke hisaab se alag hain.

### Cross Question 8: "Service ko steps kaise pata hain? Hardcoded ya configurable?"

**Candidate ne kya jawab diya:** POC ke liye hardcoded, lekin zyada workflows hon to configuration, workflow service ke andar.

**Ek strong answer:** **configurable recipe table** (`workflow_steps`: position, name, service, required, compensate_action). Job banate waqt recipe **copy** karo, taaki baad mein recipe badalne par chalte jobs na bigdein.

**Farq / kya jodna hai:** jawab sahi disha mein tha. "Recipe table" aur "job ke liye copy" jodo.

### Cross Question 9: "Ek hi media workflow ke liye chaar calls aayi. Kaise alag karoge?"

**Candidate ne kya jawab diya:** usne endpoints aur routes ki baat ki (content aur checkout) jo workflow ki kism chunte hain. **Yeh sawal ka asal point nahi tha.**

**Ek strong answer:** "Har call ko **alag `jobId`** milta hai (UUID) aur DB mein alag row. Dono chaar calls ek hi workflow type ki hain lekin alag jobs hain. Duplicate bhejna ho to **Idempotency-Key** use hoti hai."

**Farq / kya jodna hai:** **jobId aur idempotency key** jodo. Yeh sawal ka seedha jawab hai.

### Cross Question 10: "Call ke baad workflow kya karta hai?"

**Candidate ne kya jawab diya:** configuration dekhta hai, request route karta hai, validation (alag services ke liye alag validators). Interviewer ne kaha validators to microservices mein pehle se hain; abhi tak DB, Redis, queue aur workers kahin dikhe hi nahi.

**Ek strong answer:** "Workflow service: idempotency check, **ek transaction** mein job, steps aur outbox row save, **202 return**." Validation microservices par chhodo.

**Farq / kya jodna hai:** validation par samay mat lagao. DB, Redis aur queue ka role jaldi batao.

### Cross Question 11: "DB, Redis, queue aur workers kahan fit hote hain? 'Save and publish safely' ka koi naam hai?"

**Candidate ne kya jawab diya:** turant user ko jawab do (workflow start ho gaya), data pehle **cache mein store** karo, phir **asynchronously DB mein batches mein**. Naam bhool gaya, baad mein "write back" kaha (write through bhi). Interviewer ne kaha yeh caching techniques hain, process nahi. Phir Kafka queue, topics `content` aur `checkout`, workers Node.js service mein.

**Ek strong answer:** "**Pehle DB mein save, cache baad mein.** Job aur outbox ek hi transaction mein. **Outbox relay** unsent rows queue mein daalta hai. Is pattern ka naam **outbox pattern** hai." Cache-first khatarnak hai: cache gir jaye to job kho jaata hai.

**Farq / kya jodna hai:** **candidate ka cache-first design risky tha.** DB ko truth banao, aur **outbox** ka naam lo.

### Cross Question 12: "Workers kya hain? Kahan chalte hain?"

**Candidate ne kya jawab diya:** Node.js runtime mein worker service jo queue sunti hai; content ke liye workers zyada chahiye; checkout ke liye serverless (Lambda) alag codebase mein. Interviewer ne poochha: yeh kis par chalte hain? Workflow service EC2 jaisa lagta hai, workers samajh nahi aaye.

**Ek strong answer:** "Workers **stateless consumers** hain. **Containers** (ECS) ya **serverless** (Lambda). Queue se message uthate hain, ek step chalate hain, state save karte hain, agla step queue karte hain. Zaroorat par workers ki sankhya badhao."

**Farq / kya jodna hai:** "worker kis par chalta hai" saaf bolo (container ya Lambda).

### Cross Question 13: "Kya workers aur serverless functions asli microservices hain?"

**Candidate ne kya jawab diya:** workflow service ek, worker service doosri (alag codebase), always-on instances.

**Ek strong answer:** "Nahi. Workers **beech ke adapters** hain. Asli microservices (inventory, payment) purani ho sakti hain aur unhe queue ka pata nahi. Worker unhe **HTTP ya gRPC se call** karta hai aur apna state DB mein rakhta hai."

**Farq / kya jodna hai:** interviewer ka point tha ki purani microservices ko naye system ka koi pata nahi. Adapter wali baat jodo.

### Cross Question 14: "Purani microservices ke saath state kaise reconcile karoge?"

**Candidate ne kya jawab diya:** topics se tay hota hai kaun sa worker kya uthaye; serial steps ke liye "next" configuration; cache mein state rakhna aur DB mein batch mein; kaha ki beech ki state user ko dene ki zaroorat product ki nazar se nahi.

**Ek strong answer:** "Worker call karte waqt **jobId aur step name ko idempotency key** bhejta hai. Timeout ho to **service ka status check** karta hai (kaam hua ya nahi) undo se pehle. Jo step fail ho use **retry**, mandatory ho to **compensate**. DB mein job aur step ki state hamesha sahi rehti hai."

**Farq / kya jodna hai:** **reconcile ka asli jawab missing tha** (idempotency key, status check, compensation).

### Cross Question 15: "Tum turant reply dete ho. Client ko final state kaise pata chalega?"

**Candidate ne kya jawab diya:** worker cache mein status update karta hai; client ko server-side notification ya webhook se batao. Interviewer ne poochha: GET endpoint kyun nahi? Candidate ne maana ki notification system pehle se hona chahiye lekin GET kaafi ho sakta hai.

**Ek strong answer:** "**`GET /jobs/{id}`** se polling. Simple, sasta, aur kaafi. Webhook ya notification baad mein, jab zaroorat ho."

**Farq / kya jodna hai:** **sabse simple option pehle** batao, jyada complicated nahi.

### Cross Question 16: "Webhooks aur notification systems kyun? Kya simple hai?"

**Candidate ne kya jawab diya:** (CQ15 mein hi aaya.) Interviewer ne kaha GET sab kuch solve karta hai, webhook aur notification ki cost hai.

**Ek strong answer:** polling pehle; **webhooks** sirf jab client ko turant push chahiye aur server-to-server ho.

**Farq / kya jodna hai:** same.

### Cross Question 17: "Gateway kyun chahiye? Load balancer ya WAF kyun nahi?"

**Candidate ne kya jawab diya:** authentication, routing, rate limiting, validation; saath hi response caching (same payload par). Interviewer ne kaha abhi caching ki zaroorat nahi, sirf authentication (aur rate limiting).

**Ek strong answer:** "**Load balancer traffic baantta hai, WAF attacks rokta hai, gateway auth, rate limit, validation aur routing karta hai.** Teeno saath mein use hote hain."

**Farq / kya jodna hai:** "caching" mat jodo jab us problem tak pahunche hi nahi ho.

### Cross Question 18: "Redis yahan kya cache karta hai? Kisliye?"

**Candidate ne kya jawab diya:** client status ke liye baar baar GET karta hai; cache se serve karke DB par load kam karte hain. Interviewer ne poocha ki yeh to simple DB call hai, kya solve kar rahe ho; candidate ne phir bhi yehi kaha ki cache ke liye kaafi cheezein ho rahi hain sirf status ke liye.

**Ek strong answer:** "Redis **status cache**, **idempotency speed-up** aur **rate-limit counters** ke liye. **Source of truth nahi.** Jab polling zyada ho, tab fayda hota hai."

**Farq / kya jodna hai:** bolo ki yeh **jab polling zyada ho tab** fayda deta hai, aur DB hamesha truth hai.

### Cross Question 19: "Kisi REST resource ke saare CRUD endpoints likho."

**Candidate ne kya jawab diya:** `user` liya: POST user (create), GET user (ID ke saath), GET all users (sirf admin ke liye), PATCH user (payload ke saath), DELETE user.

**Ek strong answer:**

| Action | Request | Code |
|---|---|---|
| Create | `POST /users` | `201` |
| List | `GET /users` | `200` |
| Read | `GET /users/42` | `200` / `404` |
| Replace | `PUT /users/42` | `200` / `204` |
| Partial | `PATCH /users/42` | `200` |
| Delete | `DELETE /users/42` | `204` |

**Farq / kya jodna hai:** ID URL mein hona chahiye (`/users/42`), payload mein nahi. PUT bhi jodo.

### Cross Question 20: "POST kya karta hai?"

**Candidate ne kya jawab diya:** server par resource banata hai (database mein), body ke saath.

**Ek strong answer:** wahi, plus `201 Created` aur `Location` header.

**Farq / kya jodna hai:** theek.

### Cross Question 21: "POST aur PATCH mein kya farq? Kya URL same hoga?"

**Candidate ne kya jawab diya:** pehle kaha URL same ho sakta hai, method alag. Interviewer ne poochha "are you sure". Phir candidate ne kaha user ID payload mein de sakte ho, aur "main payload hi use karunga".

**Ek strong answer:** **POST `/users`** (collection), **PATCH `/users/42`** (ek item). URL alag, kyunki PATCH ko batana padta hai kaun sa item.

**Farq / kya jodna hai:** **yeh galti thi.** ID URL mein rakho.

### Cross Question 22: "PATCH aur PUT mein farq?"

**Candidate ne kya jawab diya:** PUT poora resource replace karta hai, PATCH sirf ek hissa update karta hai.

**Ek strong answer:** wahi sahi hai. Jodo: PUT idempotent hai; PATCH guaranteed nahi.

**Farq / kya jodna hai:** jawab sahi tha.

### Cross Question 23: "In mein se kaun se methods idempotent hain?"

**Candidate ne kya jawab diya:** pehle kaha POST idempotent hai (nayi cheez dobara na bane isliye), phir kaha PATCH idempotent nahi, DELETE idempotent nahi (dusri baar error aayega). Idempotency ki definition di "same endpoint, same data, same response".

**Ek strong answer:** **GET, PUT, DELETE idempotent hain** (HTTP rules ke hisaab se). **POST nahi hai.** PATCH ki guarantee nahi. DELETE ka pehla call delete karta hai, doosra kuch nahi paata, lekin **end state same** hai. Idempotency "same end result" hai, "same response" nahi.

**Farq / kya jodna hai:** **POST aur DELETE dono galat the.** Yeh yaad karo: GET, PUT, DELETE haan; POST nahi; PATCH shayad.

### Cross Question 24: "10,000 users ek saath aaye aur DB hammer ho jaaye to?" (call mein nahi poochha, practice ke liye)

**Candidate ne kya jawab diya:** yeh sawal call mein nahi aaya.

**Ek strong answer:** **queue spikes absorb karta hai**, Redis mein reads cache, connection pooling, read replicas, batch writes, indexes aur partitioning, `jobId` par shard, stateless parts autoscale, aur `429` se rate limit.

**Farq / kya jodna hai:** practice ke liye taiyaar rakho.

### Cross Question 25 aur 26: "`Promise.race()` aur `Promise.all()` kya karte hain?"

**Candidate ne kya jawab diya:** race ke baare mein kaha usne use nahi kiya lekin jaanta hai: kai promises ko race karata hai, jo pehle resolve hota hai wahi return hota hai, ya koi reject ho jaye to error. `Promise.all`: sab succeed hone par resolved values ka array return karta hai.

**Ek strong answer:** `Promise.race()`: **jo pehle settle ho** (success ya failure) wahi jeet jaata hai. Timeout ke liye use hota hai. `Promise.all()`: sab succeed ho to array, **pehli failure par fail**. `allSettled` kabhi reject nahi karta.

**Farq / kya jodna hai:** race mein "resolve" ki jagah "settle" bolo, aur `allSettled` jodo.

### Cross Question 27: "AI work culture kaise badal raha hai, aur vague problem se feature kaise ship karte ho?"

**Candidate ne kya jawab diya:** candidate ne **yeh sawal interviewer se poochha**. Interviewer ne bataya ki AI tools ka overall positive impact hai, lekin AI agents kaafi issues report karte hain jinhe sambhalna padta hai; vague problems ke liye product design team ke saath tab tak kaam karte hain jab tak clear outcomes na mil jayein.

**Ek strong answer (jab tumse yeh poochha jaye):** AI boilerplate, tests, docs ko tez karta hai, lekin **decide aur review insaan karta hai.** Vague problem: sawal poochho, assumptions likho, ek success metric, ek page ka spec, patla slice flag ke peeche ship, measure, iterate.

**Farq / kya jodna hai:** candidate ne achha sawal poochha. Taiyaar rakho ki wahi sawal tumse bhi poochha ja sakta hai.

---

## Failure handling aur tables (chhote mein)

| Step ki kism | 3 tries ke baad fail | Job ka ant |
|---|---|---|
| **Mandatory** (charge, reserve stock) | Ruko, pehle ke steps ko ulte order mein undo karo | `COMPENSATED` |
| **Optional** (email, analytics) | Aage badho, baad mein retry (10, 20, 30 min) | `SUCCEEDED_WITH_WARNINGS` |
| Undo khud fail | Admin ko alert | `NEEDS_ATTENTION` |

- Temporary errors (timeout) retry karo, permanent (card declined) nahi.
- Sabse mushkil-se-undo hone wala step jitna ho sake aakhir mein rakho.

**4 tables:** `workflow_steps` (recipe), `workflow_jobs` (har request ek row, `idempotency_key` unique), `workflow_job_steps` (har job ka har step), `outbox` (`sent_at = NULL` matlab queue mein nahi gaya). Table `jobs` naam mat do, Laravel apni queue ke liye use karta hai. Poore migrations aur code ke liye English guide dekho.

---

## Kya behtar karein (is interview se)

| Pal | Candidate ne kya kiya | Behtar kadam |
|---|---|---|
| Idempotency | Requirement likha, interviewer ne challenge kiya | POST ka example do, "Idempotency-Key" bolo |
| Jawab ka design | Cache pehle, DB baad mein | DB pehle (truth), outbox, cache baad mein |
| Client ko result | Webhook ya notification | Pehle simple `GET /jobs/{id}` |
| Gateway | Caching bhi jodi | Auth, rate limit, routing, validation |
| Reconcile | General rakha | Idempotency key, status check, compensation |
| REST basics | ID payload mein, POST idempotent | `/users/{id}`, POST nahi, GET/PUT/DELETE haan |
| Scale | Koi number nahi | Ek andaza (100 jobs/s, ~1,000 workers) |
| Screen share | Dikkat | Call se pehle test |

## Common mistakes

- Pehle tools, baad mein problem.
- Cache ko source of truth banana.
- Webhook jab GET kaafi hai.
- POST ko idempotent samajhna.
- ID ko URL ke bajaye payload mein bhejna.
- Reconcile ke bina purani services ko call karna.
- Failure handling bilkul na batana.

## Practice questions (jawab dhako, zor se bolo)

1. Ek task orchestration system 8 steps mein samjhao.
2. Outbox pattern kya hai aur kyun chahiye?
3. POST idempotent kyun nahi aur kaise sahi karte ho?
4. Ek step fail ho to kya hota hai (mandatory vs optional)?
5. Client ko final result kaise milta hai?
6. Gateway, load balancer aur WAF mein farq?
7. Redis yahan kya karta hai aur kya nahi karta?
8. `users` ke saare CRUD endpoints likho.
9. GET, PUT, PATCH, POST, DELETE mein kaun idempotent?
10. 10,000 users ek saath aaye to DB ko kaise bachaoge?
