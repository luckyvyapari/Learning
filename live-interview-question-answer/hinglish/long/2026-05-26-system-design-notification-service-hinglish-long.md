# System Design (Hinglish): Notification Service (HLD round): Long Guide

English version: [long](../../2026-05-26-system-design-notification-service/long/2026-05-26-system-design-notification-service-long.md) | Quick: [hinglish quick](../quick/2026-05-26-system-design-notification-service-hinglish-quick.md)

Interview date: 2026-05-26. High-level-design round (low-level design "agar time bacha", jo nahi pahuncha). Task: internal aur external clients ke liye use hone wala **notification system design karo**. Lagbhag 45 minute ki baatcheet.

Tags: system-design, caching-queues-search, node-backend-api

**Is guide ke source par note.** Is interview ka audio kharab hai aur kaafi Hindi pehchani nahi gayi, isliye interviewers ke kuch follow-up sawal sirf aanshik roop se readable hain. Jahan follow-up **context aur candidate ke jawab se anumaan** kiya gaya hai wahan **(reconstructed)** likha hai. Problem statement, candidate ka design aur main topics (scale, Kafka, database connections, priority, rate limiting, template rendering) saaf hain.

## Guide kaise padhein
Har sawal mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer** (technical), aur **Candidate ne kya kaha / kya jodna chahiye**.

---

## Diya gaya problem

> Notification system design karo. Yeh **internal aur external** callers se requests accept kare. Yeh **template** ya **raw message** accept kar sakta hai. Kai **channels** (email, SMS, WhatsApp waghera), **priorities**, aur har user ki channel settings (**opt in ya opt out**) support kare. Callers notification ka **status** pooch sakein.

Interviewer ne candidate ko simplify karne diya: **service ko call karne wali external companies par focus karo** (multi-tenant service). Scale diya nahi gaya tha, aur candidate ko poochna pada. Jawab: **peak par lagbhag 500 requests, kai services se**.

Words jo chahiye:

| Word | Easy matlab |
|---|---|
| **Producer / consumer** | Jo queue par job daalta hai / jo use utha kar karta hai |
| **Channel** | Message deliver karne ka tareeka: email, SMS, push, WhatsApp, in-app |
| **Template** | Khali jagah wala message, jaise "Hi {name}, aapka code {otp} hai" |
| **Idempotency key** | Request par label taaki uski dohrai request do baar na ho |
| **Rate limit** | Time window mein kitni requests allowed hain uski cap |
| **DLQ** | Dead letter queue: jo jobs baar baar fail hue, alag rakhe gaye |
| **Connection pool** | Kai requests ke beech share hone wale taiyaar database connections ka chhota set |
| **Multi-tenant** | Kai customer companies wahi system use karti hain, alag rakhe gaye |

---

## Main Question

> Aisa notification system design karo jo internal aur external clients use kar sakein, templates, priorities aur kai channels ke saath.

**Yeh asal mein kya poochta hai:** "Kya tum aisa reliable system bana sakte ho jo requests tezi se accept kare, doosri companies ki services ke zariye dheere aur asamaan tareeke se deliver kare, aur galat cheez kabhi do baar na bheje?"

**Follow karne layak strong order:**
1. Requirements (functional, non-functional) aur **scale poochho**.
2. Size karo.
3. Data model.
4. API.
5. High-level design.
6. Deep dives: queue aur workers, priority, rate limiting, templates, status aur retries, database load.
7. Scale aur failures.

Candidate ne aisa hi order follow kiya. Usne functional list, data model aur API pehle kiye, aur scale tab pahuncha jab interviewer ne uthaya. **Pehle paanch minute mein scale poochho**, kyunki yeh har tool choice tay karta hai.

### Step 1: Requirements

**Functional:**
- Client se **send request** accept karo: recipient, channel(s), ya to `template_id` plus variables, ya raw message, ek priority.
- **Templates:** create, read, update, delete, variables aur versions ke saath.
- **Channels:** email, SMS, push, WhatsApp, in-app. Naye jodna aasaan.
- **Preferences:** user kisi channel ya type se opt out kar sakta hai; system ko maanna chahiye.
- **Status:** caller poochh sakta hai "notification X ka kya hua": pending, sent, delivered, failed.
- **Priority:** urgent (login codes) bulk marketing ke peeche nahi rukne chahiye.
- **Authentication:** har external client ke paas key aur limits hain.

**Non-functional:**
- **Tez accept:** API milliseconds mein jawab deta hai. Delivery baad mein.
- **Reliable:** koi notification kho nahi. Duplicate nahi.
- Bursts ke liye **scalable** (campaign ek saath million bhejta hai).
- **Isolated:** ek client ka burst doosre ko delay na kare.
- **Observable:** har channel aur har client ka delay aur failure rate jaano.
- **Provider limits** aur **user preferences** ka dhyan.

### Step 2: Size karo (scale pata chalne par karo)

Diya gaya: **peak par lagbhag 500 requests per second** (interviewer ne 500 kaha). Batao iska matlab:

| Item | Number |
|---|---|
| Peak requests | 500 per second |
| Average (peak ka 10 percent maano) | 50 per second, lagbhag **din mein 4 million** |
| Agar ek request ka matlab kai recipients | Requests nahi, recipients ginao. 1 million recipients ka campaign ek request hone par bhi 1 million messages |
| Message size | metadata ke saath lagbhag 1 KB. Din mein 4 million = **lagbhag 4 GB din ke records** |
| 90 din ke records | **lagbhag 360 GB**. **Date se partition aur expire** plan karo |

Interviewer ka point (reconstructed): **scale tools tay karta hai.** "Agar din mein sirf 10 notifications chahiye to simple script kaafi hai." 500 per second par queue aur workers chahiye. Dono ends batao.

### Step 3: Data model

```sql
clients        (id PK, name, api_key_hash, rate_limit_per_sec, status)
templates      (id PK, client_id, name, channel, body, variables_json,
                version, active, created_at)
notifications  (id PK, client_id, idempotency_key,
                template_id NULL, template_version NULL,
                raw_body NULL, variables_json,
                recipient_id, channels, priority,        -- low | medium | high | critical
                status,            -- accepted | queued | sent | delivered | failed
                created_at, updated_at,
                UNIQUE (client_id, idempotency_key),
                INDEX (client_id, created_at DESC))
deliveries     (id PK, notification_id FK, channel, provider, provider_msg_id,
                status, attempts, error, sent_at, delivered_at)
user_prefs     (user_id, channel, notification_type, opted_in, PRIMARY KEY (user_id, channel, notification_type))
```

Wajahen:
- **Ek notification kai channels par ja sakti hai**, isliye alag `deliveries` table **har channel ka status** rakhti hai. Notification ka status phir derive hota hai (candidate ne sirf notification par ek status field use kiya).
- Ya to `template_id` ya `raw_body` (candidate ne dekha ki ek null ho sakta hai, aur **application layer ko validate karna hoga** ki bilkul ek diya gaya hai).
- `UNIQUE (client_id, idempotency_key)` database par duplicates rokta hai.
- **Use hua template version save karo**, taaki template badalne ke baad bhi baad mein samjha sako kya bheja gaya.
- Poore secrets kabhi store mat karo. API key ka **hash** store karo.
- **Database choice:** metadata ke liye Postgres ya MySQL. Delivery records ki bahut zyada volume ke liye wide-column store ya tez expiry wali partitioned tables.

### Step 4: API

```
POST   /v1/notifications            -> send (returns 202 + notification id)
GET    /v1/notifications/{id}       -> status per channel
POST   /v1/templates                -> create
GET    /v1/templates/{id}
PUT    /v1/templates/{id}           -> new version
DELETE /v1/templates/{id}
PUT    /v1/users/{id}/preferences   -> opt in or out
```

- Send request body: `client_ref` ya `Idempotency-Key` header, recipients, channels, priority, `template_id` aur `variables` **ya** `body`.
- **`202 Accepted` return karo**, `200` nahi: accepted hai, delivered nahi.
- **Edge par validate karo:** unknown channel, missing variables, unknown template, over-size, opted-out recipient. `400` se reject karo ya skipped mark karo.
- **Auth:** har client ke liye API key (ya internal services ke liye OAuth), har client ke rate limits.

### Step 5: High-level design

```
Clients --> API gateway (auth, rate limit) --> Notification API
                                                  |  validate, check prefs, save, dedupe
                                                  v
                                              Database (notifications)
                                                  |
                                                  v
                      Queues, one per channel and priority:
                      email-critical, email-bulk, sms-critical, sms-bulk, push, whatsapp ...
                                                  |
                                      Channel workers (render template, call provider)
                                                  |
                                   Providers (email, SMS, push services)
                                                  |
                       Provider webhooks (delivered, bounced) --> update deliveries
```

---

## Cross Questions

### Cross Question 1: "Kafka kyun? Scale ke liye chuna?" (reconstructed)

**Candidate ne kya jawab diya:** Candidate ne kaha ki kyunki service kai jagah use hoti hai isliye Kafka achha option hai (distributed ledger / high throughput bataya), aur yeh bhi kaha ki usne khud BullMQ use kiya tha.

**Yeh asal mein kya poochta hai:** "Kya tum numbers se tools chunte ho?"

**Ek strong answer:**
- **Scale aur zarooraton** se decide karo, aadat se nahi.
  - **Din mein kuch notifications:** table plus cron script. Aur kuch nahi.
  - **Second mein hundreds se thousands**, retries, priorities, alag worker pools: **asli queue**.
- **Queue options:**
  - **SQS / RabbitMQ / BullMQ (Redis):** simple, built-in retries, delays, priorities, dead letter queues. **Second mein kai hazaar tak achhi fit.** Candidate ne BullMQ use kiya tha, jo theek choice hai.
  - **Kafka:** bahut high throughput, har key par ordering, **replay**, kai independent consumers. Chalane mein zyada. Achhi fit jab notifications **ek event hai jo kai consumers ko feed kare** (analytics, audit, kai channels) ya throughput bahut bada ho.
- **Peak par 500 per second** par managed queue (SQS) ya BullMQ kaafi hai. Kafka galat nahi, lekin zaroorat se zyada hai. Bolo: "Main SQS se shuru karunga aur replay ya second mein millions chahiye to Kafka par jaunga."
- Brand se zyada matter karne wale features: **acknowledgement aur redelivery**, **delayed messages** (baad mein retry), **dead letter queue**, **priority**, **per-queue concurrency**.

**Farq / kya jodna hai:** Scale number (500 req/s par SQS/BullMQ kaafi) se shuru karke batana chahiye tha ki Kafka tabhi chunte hain jab replay, multiple consumers ya millions/sec volume chahiye.

### Cross Question 2: "Peak par 500 requests. Kitne database connections? Kya Postgres sambhal lega?" (reconstructed)

**Candidate ne kya jawab diya:** Candidate ne kaha ki 500 requests ka matlab 500 DB calls nahi kyunki ek template ek baar padhkar kai users ke liye use hota hai, lekin zaroori DB connections ka count estimate nahi kiya.

**Yeh asal mein kya poochta hai:** "Kya tumne database ko bottleneck ke roop mein socha?"

**Ek strong answer:**
- **Andaza lagao.** 500 requests per second, har ek lagbhag 2 chhote database writes (har ek lagbhag 5 ms). **Zaroori connections = rate x har query ka time = 500 x 0.01 s = lagbhag 5 busy connections.** Yeh chhota hai.
- **Har request ke liye connection mat kholo.** **Connection pool** use karo (jaise har app instance par 20 se 50 connections) aur kai instances hon to **pooler** (PgBouncer, RDS Proxy).
- **Reads:** template lookups har baar database nahi, **cache** par jaate hain (templates kam badalte hain). Candidate ne yeh kaha: ek template ek baar padha aur kai recipients ke liye use hua.
- **Writes:** notification insert karo, phir volume badhe to status updates **batches mein** likho.
- Phir bhi slow ho to: status queries ke liye **read replicas**, notifications table ko date se **partition**, hot "queue" table ko long-term history se **alag** karo.
**Farq / kya jodna hai:** Template caching ka point sahi tha; bas `rate x query time` (`500 * 0.01s = ~5 busy connections`), connection pooling (PgBouncer/RDS Proxy) aur partitioning jodna baaki tha.

### Cross Question 3: "System pehle kahan tootta hai? Priority."

**Candidate ne kya jawab diya:** Candidate ne critical channels aur critical services ke liye alag/standalone worker setups suggest kiye.

**Yeh asal mein kya poochta hai:** "Login code aur marketing blast system share karte hain. Code tez kaise nikalta hai?"

**Ek strong answer:**
- **Priority se queues alag karo** (critical, high, normal, bulk), aur critical ke liye **alag worker pools**. Bulk messages ki baadh kabhi one-time password ko delay nahi kar sakti.
- Har channel aur priority ki queues: `email-critical`, `email-bulk`, `sms-critical`, waghera. Critical ke workers ke paas **reserved capacity** hai.
- Agar bulk volume bahut badi hai to **priority number wali ek queue mat use karo**: yeh phir bhi bhookhi ya slow ho sakti hai. Alag queues zyada safe hain.
- **Bulk campaigns** **throttle** hote hain: samay par failaye, har client ke sending rate ke saath, taaki doosron ko nuksan na ho.
- **Quiet hours** aur **expiry:** 10 minute purana one-time code **drop** hona chahiye, bheja nahi.
- **Critical** messages ko **provider failover** milta hai (CQ6).

**Farq / kya jodna hai:** Standalone workers sahi idea tha; har channel + priority ke liye alag queues (`email-critical` vs `email-bulk`), bulk throttling aur critical OTP expiry rule jodna chahiye.

### Cross Question 4: "Template kahan render hota hai, aur kyun?" (reconstructed)

**Candidate ne kya jawab diya:** Candidate ne worker ko push karne se pehle application-layer rendering kaha, aur galat template worker tak pahunchne ki cost discuss ki.

**Yeh asal mein kya poochta hai:** "Queue se pehle render ya worker mein?"

**Ek strong answer:**

| | Queue se pehle render (API mein) | Worker mein render |
|---|---|---|
| Queue mein message | Bada (poora text) | **Chhota** (id aur variables) |
| Queue ke baad template badle | Purana text pehle se fix | Pin na karo to latest version use hota hai |
| Errors | **Turant** mil jaate hain, caller ko `400` | Baad mein, sirf failed delivery ke roop mein |
| Load | API par spiky | Workers par failaya hua |
| Har channel ke liye personalization | Mushkil | **Aasaan** (email HTML vs SMS chhota text) |

- **Aam choice:** **API mein validate karo** (template maujood hai, saare variables hain, taaki kharab requests jaldi fail hon), lekin **worker mein render karo**, `template_id + version + variables` se. Isse messages chhote rehte hain aur har channel alag format kar sakta hai. **Version** pin karo taaki jo bheja gaya woh samjhaya ja sake.
- **Safe template engine** use karo (code execution nahi) aur HTML ya SMS links mein injection se bachne ke liye variables **escape** karo.
- Compiled templates memory mein cache karo.

**Farq / kya jodna hai:** Dono options ke trade-offs (queue payload size, early validation, per-channel formatting) aur hybrid pattern (API mein validate, worker mein render + version pin) bolna chahiye.

### Cross Question 5: "Rate limiting kahan tay hoti hai?"

**Candidate ne kya jawab diya:** Candidate ne vague jawab diya ("poori process mein") aur alag-alag layers nahi batayin.

**Yeh asal mein kya poochta hai:** "Rate limiting ki kai layers hain. Tumhe kaun si chahiye?"

**Ek strong answer: teen alag limits, har ek ki alag wajah.**

| Layer | Kise bachata hai | Kaise |
|---|---|---|
| **Per client (inbound)** | System ko ek shorgul wale client se | API gateway ya har API key par Redis counter (token bucket ya sliding window). `Retry-After` ke saath `429` return |
| **Per recipient** | User ko spam aur **notification fatigue** se | Har user ke liye type ke hisaab se per hour aur per day messages cap. Extra merge ya drop |
| **Per provider (outbound)** | Provider ki apni limit (messages per second) | Channel worker mein **limiter**, workers ke beech shared (Redis). Workers fail hone ki jagah slow hote hain |

- **Token bucket** use karo (chhote bursts allow, steady average) jo **Redis** mein rakha ho taaki saare servers share karein.
- **Outbound** limiting wahi hai jo log bhool jaate hain. Providers unki rate paar karne par errors dete hain ya block karte hain.
- Saaf error codes return karo taaki clients back off kar sakein.

**Farq / kya jodna hai:** Vague jawab ki jagah teeno layers — per client (inbound `429`), per recipient (anti-fatigue), aur per provider (outbound shared Redis limiter) — saaf bolni chahiye.

### Cross Question 6: "Delivery, retries aur failures."

**Candidate ne kya jawab diya:** Transcript ka yeh hissa audio distortion ki wajah se unclear tha, isliye exact details verify nahi ho sakin (overall design mein retries aur queue workers par baat hui).

**Yeh asal mein kya poochta hai:** "Provider down ho ya message fail ho to?"

**Ek strong answer:**
- Queue se **at-least-once delivery**, isliye **delivery ko idempotent banao**: `deliveries` mein unique `(notification_id, channel)`, aur providers ko idempotency key maango agar support karte hon.
- **Exponential backoff aur jitter** ke saath **retries** (jaise 30 s, 2 min, 10 min, ek limit tak), phir **DLQ** aur alert.
- **Na-sudhre jaa sakne wale errors retry mat karo** (invalid address, opted-out number). Wajah ke saath `failed` mark karo.
- **Provider failover:** do email providers (ya do SMS routes). Pehla fail ya timeout ho to doosre se bhejo. Jo provider baar baar fail ho use call karna rokne ke liye **circuit breaker**.
- **Providers se status:** zyadatar providers tumhe callback (**webhook**) karte hain delivered, bounced ya complained ke saath. Unse `deliveries` update karo, aur **webhook signature verify karo**.
- **Visibility:** queue depth, sabse purane message ki age, delivery rate, har channel aur har client ka failure rate ke dashboards. **Sabse purane message ki age** par alert.
- Request **kabhi mat khoo**: acknowledge karne se **pehle** database mein likho (ya **outbox pattern**: notification aur "bhejna hai" event ek transaction mein save, relay use queue mein push karta hai).

**Farq / kya jodna hai:** Idempotent delivery, jittered backoff retries + DLQ, do providers ke saath circuit breaker, webhook signature verification aur outbox pattern saaf bolne chahiye.

### Cross Question 7: "Opt-outs, duplicates, aur users ko pareshaan na karna."

**Candidate ne kya jawab diya:** Candidate ne user channel config (opt-in/opt-out) data model mein rakha; aakhri product discussion audio distortion ke kaaran unclear tha.

**Yeh asal mein kya poochta hai:** "Product sense. Volume ek risk hai."

**Ek strong answer:**
- **Accept time par aur send time par dobara preferences check karo.** User dono ke beech opt out kar sakta hai.
- **Legal channel rules:** marketing email par unsubscribe links, SMS ke liye "STOP" handling, consent records.
- **De-duplication:** wahi event do baar notify nahi karna chahiye (idempotency key). Near-duplicates ko collapse karo (jaise 5 messages ki jagah "5 naye comments").
- Low-priority items ke liye **digest aur batching**.
- **Har user ke frequency caps** (CQ5), critical types ko chhoot.
- **Naapo:** open rate, click rate, opt-out rate. Badhta opt-out rate matlab bahut zyada messages.
- Interviewer ne product point par khatam kiya (reconstructed): bade scale par **zyada bhejna hamesha behtar nahi**, kyunki users notifications band kar dete hain. Jo system **limit aur merge** karta hai uski value sirf bhejne wale se zyada hai.

**Farq / kya jodna hai:** Accept aur send dono par opt-out check, idempotency key deduplication, digest batching aur opt-out rate monitoring jodna chahiye.

---

## Behavioural aur process notes

- Interviewers ne shuru mein kaha ki **HLD** sabse zyada matter karta hai aur **LLD sirf time bache to**. HLD mein **boxes, queues aur trade-offs** code se zyada matter karte hain.
- Candidate ne poochha **"kya main sirf external companies loon?"** aur haan mila. Achha: permission ke saath scope ghatana ek skill hai.
- Usne pehle requirements, phir data model, phir API likhi. Achha order. Ek miss tha **shuru mein scale poochhna**.
- Interviewer ki closing guidance, call ke baad candidate ke apne notes se: sawal bahut mushkil nahi tha; **agla round last technical round hone ki ummeed rakho**, phir final round.

---

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| Scale der se poochha | Pehle 5 minute mein poochho. "Second mein kitni requests, har request mein kitne recipients?" |
| Aadat se Kafka | Load compute karo, phir SQS ya BullMQ chuno, aur bolo Kafka kab jeetega |
| Connection estimate nahi | Rate x query time = busy connections. Pool aur pooler use karo |
| Ek status field | `deliveries` table jodo, har channel ki ek row, aur status derive karo |
| Rate limiting par vague | Teen layers: per client, per recipient, per provider |
| Template rendering | API mein validate, worker mein render, version pin |
| Priority sirf label ke roop mein | Alag queues aur workers, purane critical messages ke liye expiry |
| Provider failover nahi | Do providers, circuit breaker |

## Common mistakes

- Aise load ke liye Kafka chunna jo simple queue sambhal leti hai.
- Queue ke bajaye web request se notifications bhejna.
- Ek shared queue jahan bulk critical ko delay karta hai.
- Idempotency key nahi, isliye retry do baar bhejta hai.
- Unescaped user data ke saath template render karna.
- Provider ki apni rate limit bhoolna.
- "Delivered" ko send time par jaana hua maanna (woh baad mein webhook se aata hai).
- Send time par opt-out dobara check nahi karna.
- Database connections ke liye koi number nahi dena.

## Practice questions (jawab dhako, zor se bolo)

1. Pehle kya poochte ho, aur scale pehla sawal kyun hai?
2. Peak par 500 requests per second ka matlab din mein kitne messages?
3. Is load ke liye kaun si queue chunoge, aur Kafka kab chunoge?
4. Zaroori database connections ka andaza lagao.
5. Critical messages bulk ke peeche kaise nahi rukte?
6. Templates kahan render karte ho, aur kyun?
7. Teen rate-limit layers ke naam lo.
8. Email provider down ho to kya hota hai?
9. Kaise pata chalta hai message deliver hua?
10. Users ko zyada notify hone se kaise bachate ho?
