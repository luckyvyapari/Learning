# Product Manager Screen (Hinglish): Trading Domain, PRDs, Prioritization aur AI Output Quality: Long Guide

English version: [long](../../2026-08-19-product-manager-screen-trading-domain-prd-and-prioritization/long/2026-08-19-product-manager-screen-trading-domain-prd-and-prioritization-long.md) | Quick: [hinglish quick](../quick/2026-08-19-product-manager-screen-trading-domain-prd-and-prioritization-hinglish-quick.md)

Interview date: 2026-08-19. Ek trading-charts platform (lagbhag 3 million, zyadatar Indian retail users, haal hi mein investor-backed, team badha rahe hain) ke **head of product** ke saath 27 minute ka **pehle round ka screen**. Role: **back-end-heavy kaam ke liye product manager**: market-data integrations, broker connections, data quality, payments. Interviewer ne **trading-domain knowledge** test kiya ("agar nahi pata to bolo, andaza mat lagao"), phir **product process** aur **product mein aur apne kaam mein AI**. Candidate ne **company ki research nahi ki thi** aur baad mein yeh bataya. Yeh guide round ke chahe hue **domain answers** aur **product-manager answers** sikhata hai.

Tags: product-management, behavioral-hr

## Guide kaise padhein
Har section mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer**, aur **Candidate ne kya kaha / kya jodna chahiye**.

---

## Words jo chahiye

| Word | Easy matlab |
|---|---|
| **Market order** | **Abhi** best available price par kharido ya becho |
| **Limit order** | **Sirf tumhare price ya behtar** par kharido ya becho |
| **Stop order** | Price trigger tak pahunchne par order ban jaata hai |
| **Order book / depth** | Har price par intezaar karte buy aur sell orders ki list |
| **Level 1 data** | Best bid, best ask, last price, volume |
| **Level 2 data** | Order book: size ke saath kai price levels |
| **Tick data** | Har ek trade ya quote update |
| **OHLC / candle** | Ek time period ke liye open, high, low, close |
| **Broker integration** | Platform ko jodna taaki users apne broker se trade kar sakein |
| **PRD** | Product requirements document |
| **RICE** | Scoring method: reach, impact, confidence, effort |
| **Guardrail metric** | Doosre ko behtar karte hue jo number bachate ho (error rate, latency) |

---

## Part 1: Background sawal

### Cross Question 1: "Chaar-paanch minute mein apna background batao."

**Candidate ne kya jawab diya:** Candidate ne khud ko "full-stack AI product manager" bataya jo full-stack engineer ke roop mein shuru hua, phir e-commerce returns aur sentiment platforms par PM kaam, sprint setup, AI agents/MCPs aur saath mein full-stack/mobile coding bhi sambhali.

**Yeh asal mein kya poochta hai:** "Kya tum khud ko product manager ke roop mein present kar rahe ho?"

**Product role ke liye ek strong answer (60 se 90 second):**
1. **Identity:** "Main engineering background wala AI product manager hoon." (Candidate ko baad mein "full-stack engineer" se shuru karne ka afsos hua. Pehla sentence tay karta hai tumhe kaise judge kiya jaayega.)
2. **Tum kya own karte ho:** product, users, numbers (team size, clients, release cadence).
3. **Ek result:** ek decision jo tumne liya aur usne kya badla.
4. **Yeh role kyun.**

**Farq / kya jodna hai:** Content achha tha, lekin baar-baar "maine code bhi kiya" bolne se engineer-doing-product lagta hai; product role ke liye decisions aur business outcomes se shuru karna chahiye.

### Cross Question 2: "Kya yeh trading platform hai? Kya users ismein trades execute karte hain?"

**Candidate ne kya jawab diya:** Candidate ne saaf kaha ki yeh trading execution platform nahi hai balki investment research/signals platform hai, aur compliance/broker processes ki wajah se direct trading nahi rakhi.

**Ek strong answer:** exact raho: "Yeh **research aur signals** hai; **trades place nahi karta**. Humne execution **nahi** banane ka faisla kiya kyunki isse **regulation, broker integrations, risk aur support** aata hai." **Kyun nahi** samajhna strong hai.

**Farq / kya jodna hai:** Bilkul sahi aur honest jawab; "kyun nahi banaya" (regulation, broker risk) batana strong product judgement dikhata hai.

---

## Part 2: Domain sawal (is round ka dil)

Interviewer ne poocha: **limit order versus market order**, aur **level 1 versus level 2 aur tick-by-tick data**. Candidate ne har ek par "pakka nahi" kaha. Honest jawab sahi behavior hai ("andaza mat lagao"), lekin **trading company ke product manager ko yeh basics aane chahiye**. Seekho.

### Limit order vs market order

| | Market order | Limit order |
|---|---|---|
| Matlab | **Abhi** best available price par execute | **Sirf limit price ya behtar** par execute |
| Price certainty | **Kam** (slippage, khaaskar patle markets mein) | **Zyada** |
| Execution certainty | **Zyada** | **Kam** (kabhi fill na ho) |
| Kab use karein | Speed matter kare | Price matter kare |

Related: **stop order** (trigger price lagne par market ya limit order ban jaata hai), **stop-limit**, **time in force** (day, good till cancelled, immediate or cancel), **partial fills**.

### Level 1 vs level 2 vs tick data

| Feed | Kya hai | Aam use | Cost aur volume |
|---|---|---|---|
| **Level 1** | Best bid aur ask, last trade, volume | Quotes, simple charts | Kam |
| **Level 2 (depth)** | Size ke saath **order book** ke kai price levels | Support aur resistance judge karne wale active traders | Zyada |
| **Tick-by-tick** | **Har** trade aur quote change | Backtesting, high-precision charts, analytics | Sabse zyada data volume |

Charts har time frame ke liye **ticks ko candles (OHLC) mein aggregate** karke bante hain.

### PM ko parwah kyun karni chahiye (product thinking)

- **Data quality hi product hai**: galat, der se aaye ya missing ticks bharosa tod dete hain.
- **Latency aur cost** feed ke hisaab se alag; **exchange licensing** aur **per-user data fees** pricing tay karti hain.
- **Integrations** (exchanges, brokers) **naya jodne ki speed** aur **monitoring** ki problem hain, jo role ko chahiye: "nayi connections tezi se integrate karo aur quality ke liye monitor karo".

**Jab nahi pata to kaise bolein (achha form):** "Maine order books ke saath seedha kaam nahi kiya. Jo main samajhta hoon: level 2 depth dikhata hai. Main ise pehle do hafton mein support ko shadow karke aur demo account se trading karke seekhunga." Chhota, honest, plan ke saath.

---

## Part 3: Product process ke sawal

### Cross Question 1: "Bade feature ke liye apna process batao."

**Candidate ne kya jawab diya:** Candidate ne founders ke saath planning, prioritization list, scoring method, tracker tickets aur engineers ke end-to-end ownership ke saath architecture mein madad karne ka process bataya.

**Ek strong answer (dobara use hone wala flow):**
1. **Discover:** interviews, support tickets, usage data se user problems.
2. **Frame aur prioritize:** chhota problem statement, options **score** karo (RICE ya similar), leadership ke saath sahmati.
3. **PRD likho:** problem, users, goals aur **non-goals**, requirements, success metrics, risks, open questions.
4. **Plan:** **chhote pehle release** ke saath phases mein baanto, tracker mein tickets.
5. **Engineers ke saath build:** "kaise" unka, "kya aur kyun" tumhara.
6. **Release aur measure:** beta, feature flags, **goal ke khilaf metrics**, phir iterate.

**Farq / kya jodna hai:** Process achha tha; bas discovery (user interviews/data), non-goals, aur release ke baad metrics measure karke iterate karne ka step jodna chahiye.

### Cross Question 2: "Achha PRD kaisa hota hai? Kya chhodte ho?"

**Candidate ne kya jawab diya:** Candidate ne kaha ki PRD batata hai "kya banana hai aur kya chhodna hai" aur phases mein grow hota hai (baad mein maana ki zyada formal PRDs nahi likhe the).

**Ek strong answer:**
- **Andar:** problem aur kiski hai, **goals aur success metrics**, **scope aur non-goals**, user flows, **acceptance criteria** ke saath requirements, dependencies, risks, rollout plan, open questions.
- **Bahar:** implementation details (team chunti hai), lambe solution essays, bina owner ke nice-to-haves.
- **Sabse achhe PRDs batate hain kya nahi banaoge.**

**Farq / kya jodna hai:** Non-goals ka point sahi tha; success metrics, acceptance criteria aur ek concrete PRD example taiyaar rakhna chahiye.

### Cross Question 3: "Ek mushkil prioritization decision?"

**Candidate ne kya jawab diya:** Candidate ne bataya ki clients ko galat alerts milne aur trust/revenue risk par unhone features ki jagah client-reported bugs aur reliability ko prioritize kiya (~40% feature kaam aur baaki bugs/reliability).

**Ek strong answer (structure: situation, options, criteria, decision, result):**
- **Situation:** financial data use karne wale clients ne **galat alerts** report kiye, aur **kuch ne contracts khatam kiye**.
- **Criteria:** **pehle trust aur revenue risk**; financial data ke liye **bugs features se upar**.
- **Decision:** sprint **lagbhag 40 percent feature kaam** (bade items specs ke roop mein) aur **baaki client-reported bugs aur reliability ke liye reserved**.
- **Result:** ek number do (kam escalations, har 15 din mein bug rate hafte ki jagah).

**Farq / kya jodna hai:** Decision aur criteria strong the; bas end mein ek concrete metric (jaise escalations kitne kam hue) aur kis cheez par "nahi" kaha woh jodna chahiye.

### Cross Question 4: "AI output sahi hai ya nahi kaise assess karte ho?"

**Candidate ne kya jawab diya:** Candidate ne kaha ki woh outputs ko khule internet ki jagah apne stored data se ground karte hain aur har summary/insight par direct source citations dikhate hain.

**Yeh asal mein kya poochta hai:** "Bharosa kam kiye bina AI ship kaise karte ho?"

**Ek strong answer (layers):**
1. **Output ko apne data mein ground karo** (khule internet mein nahi), taaki alerts aur summaries **stored, known inputs** se aayein.
2. **Citations:** har summary ya insight **source documents** se link hota hai.
3. **Evaluation set:** labelled test set, **har release se pehle** chalao, correctness aur faithfulness ke metrics ke saath.
4. **Guardrails aur thresholds:** alert uthane se pehle minimum data volume, confidence indicators, critical cases ke liye human review.
5. **Monitoring:** alert rate, user feedback ("kya yeh kaam ka tha?"), error reports, aur **rollback**.

**Farq / kya jodna hai:** Grounding aur citations sahi core the; interviewer ke "test karte waqt kaise check karte ho?" par pre-release evaluation set, thresholds, monitoring aur rollback jodna chahiye.

### Cross Question 5: "Apne product kaam mein AI kaise use karte ho?"

**Candidate ne kya jawab diya:** Candidate ne spec-driven design ("grill me" aur "to issues" skills), PRD drafting aur user research synthesis mein AI use karna bataya.

**Ek strong answer:** fayde ke saath specific uses:
- **Spec-driven development:** idea ko **"grill me" style questioning skill** se spec mein badlo jo pehle saare sawal poochta hai, phir spec ko **independent tasks** mein todo jo koi bhi utha sake.
- Reusable skill se **PRD drafting**, phir **tum** edit karo aur decide karo.
- **Research synthesis:** user interviews aur support tickets transcribe karo, themes cluster karo, **hamesha raw quotes se check karo**.
- User stories, ticket descriptions ke tracker upkeep ke liye **agents**.
- **Batao kahan use nahi karte:** final decisions, priorities, aur review ke bina customer-facing kuch bhi.

**Farq / kya jodna hai:** Concrete aur achha jawab tha; bas yeh ek line jodna ki final priorities aur customer-facing decisions par AI use nahi karte.

---

## Part 4: Motivation aur company

### "Hamare baare mein kya jaante ho?"

Candidate ne kaha "ek charting platform, pakka nahi customers ko kaise serve karta hai". Interviewer ne phir samjhaya (**B2C proprietary charting aur analysis site**, lagbhag 3 million users, India mein mazboot, US mein growth ka plan). **Call ke baad candidate ne kaha usse ise padhna chahiye tha aur dekhna chahiye tha ki company ki traders ke liye apni scripting language bhi hai.**

**Sabak:** **website, pricing page, careers page, product demo aur ek competitor** ki **tees minute ki jaanch** is round ko badal deti. **Product role ke liye pehle product use karo.** Demo account kholo aur notes lo: teen cheezein jo pasand, teen jo badlonge.

### "Kyun chhod rahe ho? Yeh role kyun?"

**Ek strong answer:** **tum kya chahte ho** ke baare mein do sentences: "Main **sirf insights nahi, actions** par kaam karna chahta hoon: aise products jahan users trade karte hain aur jahan **data integrity aur integrations** matter karte hain. Mere current company mein **raftaar** market ke hisaab se dheemi hai." Candidate ne speed aur exchange-integrated side seekhne ki chahat batayi. **Ise role ke asli projects (integrations, brokers, quality monitoring) se jodo.**

### Candidate ke sawal

Usne **role**, **team ki sabse badi challenge** aur **chhe-mahine ka roadmap** poochha. Jawab: unhe **data integrations (India aur US ke exchanges)**, **broker connections**, **quality ke liye monitoring**, **payments**, **US mein zyada brokers par jaana**, aur **architecture cleanup** mein madad chahiye; "founder-led, har paanch minute mein badalta hai". **Strong follow-up sawal** hote: "Aaj data quality kaise naapte ho? Har exchange feed ki cost kya hai? Kaun si broker integration sabse mushkil thi aur kyun?"

---

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| "Full stack" se shuru kiya | Jo role chahiye usse shuru karo: product manager, pehle outcomes |
| Company ki research nahi ki | Har pehli call se pehle product ke saath tees minute |
| Limit vs market order, level 1 vs level 2 nahi aaya | Upar ki trading basics table seekho |
| PRD ki practice kam | Goals, non-goals aur metrics ke saath ek PRD example taiyaar karo |
| AI output ka evaluation "citations" par ruka | Evaluation set, thresholds, monitoring aur rollback jodo |
| "Maine code bhi kiya" baar baar | Decisions aur outcomes batao, coding ka ek baar zikr |

## Common mistakes

- Nahi pata kehne ki jagah domain terms ka andaza lagana.
- Interview se pehle product use na karna.
- Non-goals ya metrics ke bina PRD.
- Trust-critical product mein reliability se pehle features.
- AI quality ko "sahi dikhta hai" kehkar describe karna.
- Product role ke liye engineer ki tarah present karna.

## Practice questions (jawab dhako, zor se bolo)

1. Limit vs market order samjhao aur har ek kab fail hota hai.
2. Level 1, level 2 aur tick data ek-ek sentence mein samjhao.
3. Bade feature ke liye apna process batao, idea se metric tak.
4. PRD mein kya aata hai, aur kya bahar rehta hai?
5. Criteria aur result ke saath ek prioritization story batao.
6. Launch se pehle aur baad AI feature ki quality kaise naapte ho?
7. Apne product kaam mein AI kaise use karte ho, aur kahan nahi?
8. Hamare product ko 30 minute use karke tumne kya dekha?
9. Yeh role kyun chahiye, do sentences mein?
10. Head of product se data quality ke baare mein kya poochhoge?
