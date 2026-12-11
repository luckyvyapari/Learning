# CTO Screening (Hinglish): AI Projects, Data Quality, Client Escalation aur AI Era Mein Senior Engineer Ka Role: Long Guide

English version: [long](../../2026-08-31-cto-screen-ai-projects-incident-lessons-and-senior-role-in-ai-era/long/2026-08-31-cto-screen-ai-projects-incident-lessons-and-senior-role-in-ai-era-long.md) | Quick: [hinglish quick](../quick/2026-08-31-cto-screen-ai-projects-incident-lessons-and-senior-role-in-ai-era-hinglish-quick.md)

Interview date: 2026-08-31. Ek chhote AI startup (hotels ke liye calls uthane aur bookings sambhalne wala voice agent) ke **CTO ke saath 30 minute ki pehli baatcheet**. Unki videsh mein chhoti tech team thi, naya office khol rahe the, aur unhe **ek senior engineer** chahiye tha. CTO ne kaha: "Main tumse bahut cheezon par sawal karunga." Yeh **judgment ki baatcheet** thi, coding test nahi.

Tags: engineering-leadership, ai-llm-agents, behavioral-hr

## Guide kaise padhein
Har section mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer**, aur **Candidate ne kya kaha / kya jodna chahiye**.

---

## Words jo chahiye

| Word | Easy matlab |
|---|---|
| **Ingestion** | Sources se data khinch kar store karna |
| **Data quality weighting** | Bharosemand sources ko zyada weight, shor wale ko kam |
| **Citation** | Har claim se uske source ka link |
| **POC** | Proof of concept: idea test karne ka tez version |
| **Escalation** | Customer ka kisi gambhir problem ko upar report karna |
| **Normalization** | Numbers ko comparable scale par rakhna |
| **Spec-driven development** | Pehle saaf spec likho, phir logon ya AI se uspar build karwao |
| **Guardrail** | Rule ya check jo kharab badlav ko ship hone se rokta hai |

---

## Part 1: Opening

### Cross Question 1: "Apne baare mein batao. Early-stage startups mein kya pasand hai?"

**Candidate ne kya jawab diya:** Candidate ne 6 saal ka experience, 3 engineers ki team lead karna, aur sentiment product bataya; early-stage startups mein tech aur product dono ko chhoona, ownership lena, aur AI ki madad se jaldi wrap karna pasand bataya.

**Ek strong answer (60 second):** experience ke saal, current role aur team size, product ek sentence mein, phir **chhoti teams pasand karne ki ek wajah**, kisi kiye hue kaam se support karke.

**Farq / kya jodna hai:** Motivation achhi thi, lekin sirf general liking ke bajaye end-to-end ownership aur result ka ek concrete example jodna chahiye tha.

### Cross Question 2: "Tumhare product mein kya analyse hota hai, aur *tumne* kya banaya?"

**Candidate ne kya jawab diya:** Candidate ne social/news/trends ingestion se sentiment models aur search DB tak bataya, aur interviewer ke "to tumne data pipelines aur UI banaye?" poochhne par haan kaha (apna hissa vs data team alag-alag nahi kiya).

**Ek strong answer:** (1) sources aur ingestion (100+ companies ke social, news aur trend data), (2) models sentiment score karte hain, (3) search database documents store karta hai, (4) **tumhari team ne upar dashboards, white-label products aur APIs banaye**.

**Farq / kya jodna hai:** Data team (pipelines) aur apni platform team (dashboards, white-label, APIs) ki boundary saaf bolni chahiye, taaki interviewer tumhe sahi hisse par judge kare.

---

## Part 2: AI project aur authenticity

### Cross Question 1: "Agents kahan use kiye? Use case kya tha?"

**Candidate ne kya jawab diya:** Candidate ne apni open-source civic-data app batayi jahan agents official election sites, news aur govt open data se elected representatives ke profiles nikal kar map karte hain.

**Ek strong answer:** Use case ke saath pipeline ke inputs, extraction structure, aur user decision mein kaise madad karta hai ek line mein jodo.

**Farq / kya jodna hai:** Use case clear tha; bas agent orchestration aur predefined schema extraction ka structure ek line mein aur crisp bolo.

### Cross Question 2: "Us data ki **authenticity** kaise sambhalte ho?"

**Candidate ne kya jawab diya:** Candidate ne bataya ki shuru mein agent bina source ke data generate kar deta tha, isliye har field ke saath source citation label karna shuru kiya.

**Yeh asal mein kya poochta hai:** "Kya tum jaante ho ki models cheezein gadh dete hain, aur tumne kya kiya?"

**Ek strong answer:** **Poori control list jodo:**
1. **Har claim ke saath source URL aur ek quote**, aur check ki quote page par maujood hai.
2. **Official sources ko prefer karo** (trust ke hisaab se priority order).
3. **Schema validation** (Pydantic) taaki fields ka type sahi ho.
4. Important fields ke liye **do sources se cross-check**, aur conflicts ko review ke liye flag karo.
5. **Correction path** (open-source contributors pull request se data fix kar sakte hain).
6. Har field kitni fresh hai yeh dikhane ke liye **timestamps**.

**Farq / kya jodna hai:** Citations jodne ka kadam bilkul sahi tha; saath mein quote verification, official source priority, Pydantic schema validation aur PR correction path bhi bolna chahiye.

### Cross Question 3: "Kya kuch conversational banaya hai jahan AI ko reason karna ho aur raasta ambiguous ho?"

**Candidate ne kya jawab diya:** Candidate ne ek insurance client ke liye chatbot POC bataya jisne user intent pakadkar backend APIs se plans compare kiye aur payment-provider tokens se chat ke andar purchase poora kiya.

**Ek strong answer:** **Kya mazboot karoge jodo:** kisi bhi na-ulatne wale step se pehle **confirmation**, **human ko fallback**, **conversation state saved**, logs mein **PII masking**, **intent aur slot validation**, aur **scripted conversations ke saath tests**.

**Farq / kya jodna hai:** Flow achha tha; payment/irreversible actions se pehle explicit user confirmation, human fallback, PII masking aur scripted evals jodne chahiye.

---

## Part 3: Reliability aur client escalation

### Cross Question 1: "Kaise pakka karte ho ki koi badlav tumhari data pipeline ko nahi todega?"

**Candidate ne kya jawab diya:** Candidate ne source weights (low-reputation vs trusted sources, user-adjustable weights) aur per-source workers bataye — jo data quality ka jawab tha, change safety ka nahi.

**Yeh asal mein kya poochta hai:** "Kya tumhare paas process hai, ya sirf achhe irade?"

**Ek strong answer (layers):**
- **Tests:** calculations ke liye unit tests, APIs ke liye **contract tests**, aur **replay tests** jo purana data naye code se chalakar outputs ka diff karte hain.
- **Data checks:** schema aur range checks, row counts, freshness, key metrics par **anomaly alerts**.
- **Release safety:** CI, **feature flags**, staged rollout, aasaan rollback.
- **Monitoring:** sirf errors nahi, **business metrics** par dashboards aur alerts.

**Farq / kya jodna hai:** Data quality weights sahi the, lekin change safety missing thi — replay tests, schema/anomaly checks, feature flags, staged rollout aur rollback jodne chahiye.

### Cross Question 2: "Customer escalation ke baare mein batao. Bug kya tha?"

**Candidate ne kya jawab diya:** Candidate ne bataya ki client ne suspicious alerts report kiye kyunki low-volume stocks (1 se 2 docs par "100% upar") par percentage change trigger ho raha tha, aur fix mein minimum volume threshold aur normalization bataya.

**Ek strong answer (structure: symptom, cause, fix, prevention):**
- **Symptom:** ek client ne suspicious alerts report kiye.
- **Cause:** alert document counts ke **percentage change** par chalta tha. **Low-volume stocks** ke liye, kal ek document aur aaj do matlab "100 percent upar", jo **shor** hai. Jabki **popular stock** ke ek din mein 20,000 documents ho sakte hain.
- **Fix:** **minimum volume threshold** jodo, **stock ki apni history ya market ke against normalize** karo, phir percentage rule lagao.
- **Kyun matter karta hai:** galat "strong sell" bharosa tod deta hai.

```text
alert if:  volume_today >= max(MIN_VOLUME, 0.2 * median_volume_30d)
       and zscore(change, history) >= threshold
```

**Farq / kya jodna hai:** Symptom, cause aur volume-floor fix achhe the; bas isse prevention (monitoring aur normalization rules) ke saath aur crisp wrap karo.

### Cross Question 3: "*Client* ne kyun pakda, QA ne nahi? Tum kya badlte?"

**Candidate ne kya jawab diya:** Candidate ne kaha ki yeh data issue tha (functional bug nahi), aur 30 se 70 stocks badhane par naye low-volume stocks test nahi hue; aage ke liye abnormal changes wala dummy dataset suggest kiya.

### Cross Question 3: "*Client* ne kyun pakda, QA ne nahi? Tum kya badlte?"

**Yeh asal mein kya poochta hai:** "Kya tum process failures se seekhte ho?"

**Ek strong answer:**
- **Ise own karo.** Candidate ne kaha yeh "data issue tha, functional bug nahi, isliye QA ne nahi pakda", aur system **30 stocks se 70** hua aur kisi ne **naye, low-volume** members ko dobara test nahi kiya. Honest, lekin "QA nahi" kamzor bachav hai.
- **Prevention:** **synthetic aur edge-case datasets** (bahut chhote volumes, bade spikes, market band), release se pehle **asli history ko naye rules se replay**, **canary** (naya rule chupchaap parallel chalao aur compare karo), **alert-rate monitoring** (alerts mein achanak uchhal matlab bug), **naya stock set onboard karte waqt checklist**, aur **customers se tez feedback path** taaki issues escalate hone se pehle pakde jaayein.
**Farq / kya jodna hai:** "QA ne nahi pakda kyunki data issue tha" kamzor bachav laga; ownership lekar historical replay, canary rollout, alert-rate spike monitoring aur onboarding checklist jodo.

---

## Part 4: Bada sawal: AI era mein senior engineer

> "AI data-structure problems turant solve kar deta hai. Junior engineer ab bahut output de sakta hai. Usi paise mein do ya teen juniors AI ke saath hire kar sakta hoon. Senior kyun hire karoon?"

### Yeh asal mein kya poochta hai

"Senior kahan value jodta hai jo AI aur juniors nahi kar sakte?"

### Ek strong answer (is order mein bolo)

1. **Kya banana hai aur kyun tay karna:** vague business needs ko **saaf spec** mein badalna, trade-offs aur chhote pehle version ke saath.
2. **Quality aur safety:** **guardrails** lagana (CI, tests, linting, code review, staging, security review, rollback) taaki tez output tez outages na ban jaaye. Jab code banana sasta ho to **review zyada matter karta hai**.
3. **Architecture aur lambi cost:** woh choices jo **ulatna mushkil** hain (data model, boundaries, vendors), aur **tech debt** sambhalna.
4. **Communication:** AI, team aur stakeholders ke beech. Sahi sawal poochhna. Aisi specs likhna jinse log build kar sakein.
5. **Risky domains mein judgment:** paisa, health, security. Jaanna **AI output par kahan bharosa nahi karna**.
6. **Doosron ko grow karna:** juniors ko AI achhe se use karna sikhana.
7. **Incident leadership:** production debug, cause analysis, prevention.

### Candidate ne kya kaha

- Role **"zoom out"** ban jaata hai: **bada picture** dekhna (users ise kaise use karenge), **specs** likhna (aise "grill me" style skill se jo spec likhne se pehle saare sawal poochta hai), planning, phir AI se code likhwana.
- Jis feature mein **do mahine** lagte the ab **teen din** lag sakte hain.
- **Guardrails** chahiye: linting, tests, **CI**, aur AI reviewer ke baad bhi **human code review**. Uski team mein **QA role nahi** hai, isliye har pull request release se pehle **preview environment par doosre insaan se tested** hoti hai.
- Woh **finance** mein AI testing par poora bharosa nahi karta.
- Woh **product aur engineering ke intersection** par baithna chahta hai, aur AI product management seekh raha hai, lekin abhi product-manager experience nahi hai.

**Achha:** specific, honest, aur **review culture** dikhata hai. **Jodo:** ek **number** (review time, pehle aur baad escaped bugs) aur **mentoring** ke baare mein ek sentence.

---

## Part 5: Candidate ke sawal aur process

**Candidate ne jo sawal poochhe (achhe):** "Team ki sabse badi challenge kya hai? Yeh role kis baare mein hai?"

**CTO ke jawab (kisi bhi startup ke liye kaam ka pattern):** **client onboarding mein bahut time lagta hai** (har hotel ko facts, procedures aur tool integrations chahiye, isliye automation kaam chal raha hai), aur **short-term versus long-term tension** (chhoti team, lagataar urgent kaam, velocity aur tech debt mein lambe nivesh der se hote hain). **Follow-up sawal jo pooch sakte ho:** "90 din mein success kaisi dikhegi? On-call model kya hai? Short aur long term takrayein to priorities kaise tay hoti hain?"

**Process describe hua:** **online assessment ya take-home**, **us assignment ka technical review plus architecture whiteboard**, **CEO ke saath final round**, phir offer.

---

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| Data quality ka jawab diya, change safety ka nahi | Dono ka naam lo: data checks aur release guardrails |
| Bug nikalne ki wajah "QA nahi" | Own karo, phir prevention ginwao (replay, canary, alert-rate monitor) |
| Startups pasand karne ki wajahen general thi | Result ke saath ek end-to-end example do |
| Senior-role answer mein numbers nahi | Pehle aur baad ke metrics jodo |
| 90 din mein success ke baare mein nahi poochha | Poochho |

## Common mistakes

- Bina mitigation ke "model ne hallucinate kiya" bolna.
- Chhote counts par percent change.
- Naye rules ke liye staged rollout nahi.
- AI review ko human review ki jagah dena.
- Padosi field mein direct experience na hone ki baat chhupana.
- CTO ke liye koi sawal nahi.

## Practice questions (jawab dhako, zor se bolo)

1. 60 second mein apna product aur apna hissa samjhao.
2. Agent ko tathya gadhne se kaise rokte ho?
3. Aisa chatbot kaise design karoge jo safely purchase poora kare?
4. Data pipeline ke badlav ko ship hone se pehle kaise test karte ho?
5. Customer escalation ki story batao: symptom, cause, fix, prevention.
6. Alerts ko low-volume noise se kaise bachate ho?
7. Jab AI code likhta hai to senior engineer kyun hire karein?
8. Jab code banana sasta ho jaaye to kaun se guardrails lagate ho?
9. CTO se unki sabse badi challenge ke baare mein kya poochte ho?
10. Pehle 90 din mein kya karoge?
