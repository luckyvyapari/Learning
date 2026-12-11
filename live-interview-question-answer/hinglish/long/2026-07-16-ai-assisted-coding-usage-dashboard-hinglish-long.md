# AI-Assisted Coding Round (Hinglish): AI Coding Tools ka Usage Dashboard: Long Guide

English version: [long](../../2026-07-16-ai-assisted-coding-usage-dashboard/long/2026-07-16-ai-assisted-coding-usage-dashboard-long.md) | Quick: [hinglish quick](../quick/2026-07-16-ai-assisted-coding-usage-dashboard-hinglish-quick.md)

Interview date: 2026-07-16. 60 minute ka **AI-assisted coding round**. Candidate AI coding tool use kar sakta hai (aur use karna expected hai). Task: **ek web dashboard banao jo dikhaye ki engineering company AI coding tools kaise use karti hai**, phir data flow samjhao aur AI ne jo galat kiya use theek karo.

Tags: engineering-practices, react-nextjs-frontend, databases-sql, ai-llm-agents

## Guide kaise padhein
Har section mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer** (technical), aur **Candidate ne kya kiya / kya jodna chahiye**.

---

## Diya gaya task

- Company ke paas **do AI coding tools** hain (jaise do alag assistants). Kuch employees unhe use karte hain.
- **Head of engineering (admin)** ko **visibility** chahiye: kaun kya use karta hai, kitna, kis cost par.
- **Dashboard** banao. Features tum chunte ho. **Dummy data banao** (JSON file theek hai) jis format ko tum decide karo.
- Interview ke liye **login nahi chahiye**. GitHub repository nahi chahiye.
- Session mein baad mein interviewer ne jodा: "Maan lo tum company ke liye yeh banane wale **third party** ho. Tum har tool ki **usage API** call kar sakte ho, jo users aur unka usage model ke hisaab se tod kar return karti hai. Data end to end kaise flow karta hai?"

Interviewer kya test kar raha hai:
1. Kya tum kuch minutes mein **vague product ko scope** kar sakte ho?
2. Kya tum **AI tool ko drive** kar sakte ho (plan, phases, review), sirf prompts type nahi?
3. Kya tum AI ke banaye **data ko samajhte ho**, aur uske peeche ka **data model**?
4. Kya tum mock ke peeche ka **asli data pipeline** design kar sakte ho?

Words jo chahiye:

| Word | Easy matlab |
|---|---|
| **Tool vs model vs provider** | **Tool** = developer ka use kiya product (editor assistant, command-line agent). **Model** = uske andar ka AI (har tool mein kai). **Provider** = model chalane wali company |
| **Usage API** | Web service jo batati hai user ne kitna use kiya (requests, tokens, cost) |
| **Token** | Text ka tukda jo model padhta ya likhta hai. Cost har token par ginti hai |
| **Cron / scheduled sync** | Timer par chalne wala job jo source se data tumhare database mein copy karta hai |
| **Upsert** | Row insert karo, ya agar pehle se hai to update karo |
| **Time series** | Time ke saath data points, jaise roz ka usage |
| **Watermark** | Saved marker ki sync kitni door tak pahunchi, taaki agla run wahin se shuru ho |
| **Spec-driven** | Pehle plan likho, phir AI ko phases mein usse banane do |

---

## Part 1: Scoping (pehle 12 minute)

### Candidate ne kya kiya (achha)

- Goal ek line mein dohraya: "admin poori usage history aur kaun sa employee sabse zyada contribute karta hai dekh sake".
- Poochha: **authentication?** (nahi), **static ya live data?** (static, JSON file), **kitne employees?** (lagbhag 10), **department fields?** (nahi, flat), **GitHub repo?** (nahi), **mobile?** (pehle desktop), **cost kaise compute?** (har token ka hard-coded price).
- **Chhota feature set** chuna: time ranges (7, 30, 60 din) ke saath overview, sidebar, employees page, employee detail page, legends ke saath bar charts, model ya tool breakdown.
- Stack chuna: **Next.js, Recharts, component library ke saath Tailwind, data utilities ke liye unit tests.**
- AI tool se kaha ki **pehle clarifying questions poochhe** aur **phased plan likhe** ("grill me" step).

Yeh sahi moves hain. Paanch ya chhe tez sawal poochhna coding shuru karne se behtar hai.

### Kya jodein: requirements checklist jise tum verify kar sako

Requirements ko **chhoti checklist** ke roop mein likho jise AI aur tum dono end mein check kar sako. Candidate ke paas idea tha, lekin jab app khula to **time-range filter, charts aur model split galat the**, aur minute 35 par pehla review requirements memory se dobara ginwa raha tha. Likhi hui checklist review tez banati hai:

```
[ ] Overview: total tokens, total cost, requests, active users, top tool
[ ] Time range selector (7 / 30 / 60 days) changes EVERY widget on the page
[ ] Bar chart: tokens per day, stacked by tool, with a legend
[ ] Donut or bar: share of usage by model
[ ] Employees page: table with tokens, cost, last active
[ ] Employee detail: breakdown by tool and model, recent activity
[ ] Data loaded from JSON files only
[ ] Unit tests for the aggregation functions
```

### "Tool" aur "model" words saaf karo

Interviewer ko candidate ko theek karna pada: product **AI coding tools** (assistants aur agents) ke baare mein hai, sirf **AI models** nahi. Ek tool **kai models** call kar sakta hai. Isliye data mein **dono** chahiye:

```
tools    (id, name)                -- e.g. "assistant A", "assistant B"
models   (id, name, provider)      -- e.g. "model X"
usage rows reference tool_id AND model_id
```

Yeh pehle kuch minutes mein zor se bolo. Domain ki galat picture galat data model banati hai.

---

## Part 2: AI tool ko drive karna

### Strong process kaisa dikhta hai (60 minute)

| Minutes | Step |
|---|---|
| 0 se 8 | Sawalon se scope. Checklist likho |
| 8 se 12 | AI se **phases mein plan** aur **data model** maango. Dono padho. Theek karo |
| 12 se 22 | **Sirf Phase 1:** project, dummy data generator, asli numbers ke saath ek overview page. **Chalao** |
| 22 se 35 | Phase 2: charts, time range, employee pages. Har phase ke baad chalao aur **click karke dekho** |
| 35 se 45 | Checklist ke khilaf mile bugs fix karo. Aggregation ke tests jodo |
| 45 se 55 | Asli data flow samjhao (Part 3). Schema dikhao |
| Aakhri 5 | Sawal |

**Rules jo achha score karte hain:**
1. **Chhote prompts, ek baar mein ek phase.** Bada "sab kuch banao" prompt aisa code deta hai jo tum samjha nahi sakte.
2. **Har phase ke baad app chalao.** End tak intezaar mat karo.
3. **Diff aur generated data review karo.** AI ne jo likha uske liye tum zimmedar ho.
4. **Apni checklist rakho** aur items khud tick karo.
5. **Narrate karo:** "Main tool se X isliye maang raha hoon kyunki Y". Interviewer tumhara judgment score karta hai.
6. **Batao AI ne kya galat kiya aur tumne kaise pakda.** Yeh kamzori nahi, taakat hai.
7. **Call se pehle tool taiyaar rakho.** Candidate ka editor subscription expire ho gaya tha aur use shuru mein laptops aur tools badalne pade. Setup ek din pehle test karo.

### Is session mein kya galat gaya

- **Plan mein lagbhag 17 minute** gaye aur build der se shuru hua. Pehla kaam karne wala app lagbhag **32 minute** par aaya.
- Pehli nazar mein: **filters respond nahi kar rahe the**, **time-period selector data nahi badal raha tha**, "users over time" unclear tha, aur **model distribution ko chart chahiye tha**. Candidate ne phir original requirements dobara padhi aur AI se fix karwaya. Time khatam hone se pehle fix poora nahi hua.
- Interviewer ne poochha **"`usage.json` kya hai? Kya yeh time series hai?"** aur **"Kya tum ise aise store karoge?"**. Candidate ne kaha usne time series ke saath kaam nahi kiya aur pakka nahi tha ki AI-generated file mein kya hai. Yeh **sabse mehnga pal** tha: data format AI ne generate kiya aur **samjha ya review nahi kiya gaya**.

**Sabak:** **data model tumhara hai**. Use pehle define karo (neeche ka schema), AI ko do, aur generated JSON ko usse check karo. Aisi file kabhi accept mat karo jise samjha na sako.

---

## Part 3: Asli data flow (interviewer ka deep dive)

### Cross Question 1: "Tum third party ho aur har tool ki usage API tak access hai. End to end batao data un APIs se dashboard tak kaise pahunchta hai."

**Candidate ne kya jawab diya:** Candidate ne bataya ki admin ko employee add karna hoga aur phir periodic sync API / organization API se har tool ka usage pull karke store karenge, lekin normalization, watermark aur upsert key jaise pipeline steps clear nahi kiye.

**Yeh asal mein kya poochta hai:** "Mock ke aage, kya tum ingestion, storage aur read path design kar sakte ho?"

**Ek strong answer:**

```
Tool A usage API --\
                    >-- Scheduled sync job (hourly) --> normalize --> upsert --> Postgres --> API --> Dashboard
Tool B usage API --/                                       |
                                                    sync_runs log + alerts
```

1. **Har tool ka connector.** Har tool ke liye ek chhota adapter jo uski API jaanta hai aur **common record** return karta hai: `(employee_email, tool, model, date, requests, input_tokens, output_tokens, cost)`. Teesra tool jodna matlab ek adapter jodna, kuch aur nahi.
2. **Scheduled sync** (cron, queue-driven worker, ya managed scheduler). Admin dashboard ke liye **hourly ya daily** kaafi hai. Har tool aur har din ke liye **watermark** rakho, taaki har run sirf naya data maange.
3. Names **normalize** karo: har tool ki user identity ko **tumhare employee** se (**email** se), har model name ko tumhari `models` table se map karo.
4. **Daily usage table** mein unique key `(employee_id, tool_id, model_id, date)` ke saath **upsert** karo. Same din dobara chalane se row duplicate nahi hoti, update hoti hai. Isse retries aur **backfills** safe hote hain.
5. **Raw responses store karo** (optional, object storage mein) taaki mapping galat thi to re-process kar sako.
6. **Read path:** dashboard API daily table par **SQL aggregations** chalati hai. 10 se 1,000 employees par yeh tez hai. Indexes aur caching baad mein jodo.
7. **Operations:** har run `sync_runs` mein log karo (start, end, rows, errors). Agar kisi tool ka 24 ghante se successful sync na ho to **alert**. **Rate limits** ka dhyan rakho (backoff). **API keys** secrets manager mein rakho, kabhi front end mein nahi.

**Farq / kya jodna hai:** Periodic sync ka idea sahi tha; 5-step pipeline — connector adapter, watermarked scheduled sync, email/model normalization, unique-key upsert aur `sync_runs` monitoring — structure mein bolna chahiye tha.

### Cross Question 2: "Scheduled sync kyun, admin page kholte hi tool APIs live call kyun nahi?"

**Candidate ne kya jawab diya:** Candidate ne rate limits aur ek external tool fail hone ke risk ka zikr kiya, aur latency bachane ke liye hourly sync job suggest kiya.

**Ek strong answer (trade-off table):**

| | Tumhare database mein scheduled sync | Page load par live calls |
|---|---|---|
| Speed | **Tez** (tumhara apna database) | Slow (external APIs ka intezaar) |
| Reliability | Ek tool down ho to page nahi tootta | Ek failing ya rate-limited tool hole ya error chhodta hai |
| Rate limits | Controlled, ek caller | Har page view vendor ko call karta hai |
| Cost | Predictable | Page views ke saath badhti hai |
| Freshness | Interval se delayed (jaise 1 ghanta) | Turant |
| History | **Rakhi jaati hai** (6 mahine chart kar sakte ho) | Aksar vendor ki window se limited |
| Tools compare karna | Same schema, aasaan joins | Har call par alag formats |

**Farq / kya jodna hai:** Rate limits aur reliability sahi wajahen thin; history retention (6 mahine chart karna), ek normalized schema aur "Refresh now" option jodna chahiye.

### Cross Question 3: "Vendor ka data tumhare data model mein kaise map hota hai?"

**Candidate ne kya jawab diya:** Candidate ne pehle kaha ki admin ko employee add karna padega, phir pushback par bola ki vendor ki organization/members API se periodic sync karke users aur unki IDs pull kar sakte hain.

**Yeh asal mein kya poochta hai:** "Kya tum identity-mapping problem jaante ho?"

**Ek strong answer:**
- Vendors **apne user ids ya emails** aur **apne model names** return karte hain. Tumhare system ko **tumhara** employee id chahiye.
- Table `external_accounts (employee_id FK, tool_id FK, external_user_id, email)` har tool mein insaan ko link karti hai. **Email se match** karo, aur mismatches ke liye manual override rakho.
- **Naye log:** sync tool ki **members ya seats API** bhi call karta hai (agar ho) aur **missing employees banata hai ya admin ke liye flag** karta hai, taaki koi bhoola na jaaye. Interviewer ne isi par dabaya: "Agar admin ek employee ko add karna bhool jaaye to subscription id kaise milega?" Jawab: **member list automatically sync karo**, phir unmatched users review karo.
- `model` ko normalized id ke roop mein store karo. Vendor ka original name debugging ke liye ek column mein rakho.
- **Cost:** agar vendor cost deta hai to store karo. Agar sirf tokens hain to `model_prices (model_id, input_per_1k, output_per_1k, valid_from)` table se compute karo, taaki price badlav history ko rewrite na kare.

**Farq / kya jodna hai:** Members API sync sahi tha; `external_accounts` mapping table (email match + manual override), normalized `model_id` aur `model_prices` history table jodna chahiye.

### Cross Question 4: "Tumhara data model kaisa dikhta hai? Kya `usage.json` time series hai? Kya tum ise aise store karoge?"

**Candidate ne kya jawab diya:** Candidate ne maana ki usne time-series databases par kaam nahi kiya aur AI-generated `usage.json` ko poori tarah samajh nahi paya tha; phir tool vs model `type` aur SQL fit hone ki baat ki.

**Yeh asal mein kya poochta hai:** "Kya tum samajhte ho tumne kya generate kiya, aur asli tables design kar sakte ho?"

**Ek strong answer: teen layers.**

```sql
employees        (id PK, name, email UNIQUE, active)
tools            (id PK, name)
models           (id PK, name, provider)
external_accounts(employee_id FK, tool_id FK, external_user_id, UNIQUE (tool_id, external_user_id))

usage_daily      (employee_id FK, tool_id FK, model_id FK, date,
                  requests, input_tokens, output_tokens, cost_usd,
                  PRIMARY KEY (employee_id, tool_id, model_id, date))   -- also the upsert key
model_prices     (model_id FK, input_per_1k, output_per_1k, valid_from)
sync_runs        (id PK, tool_id, started_at, finished_at, status, rows_written, error)
```

- **Haan, `usage_daily` time series hai**: har entity ke liye har din ek row. Is size par **time-series database** ki zaroorat nahi. Upar ki primary key ke saath plain Postgres kaafi hai. Time-series extension sirf bahut bade volume par socho.
- **Daily kyun, per request nahi:** dashboard daily totals maangta hai. Per-request rows millions hote bina fayde ke. **Raw events** tabhi rakho jab vendor deta ho aur drill-down chahiye.
- **Ek baar likho, aksar padho** isliye SQL fit hota hai (candidate ne yeh kaha).
- **Dashboard queries:**
  - Tool se stacked roz ke tokens: `GROUP BY date, tool_id`.
  - Top employees: `GROUP BY employee_id ORDER BY SUM(cost_usd) DESC LIMIT 10`.
  - Time range: `WHERE date >= :from AND date < :to`, ek parameter jo **har** widget use karta hai.
- **Rollups:** table badhe to monthly summary table jodo.

**Farq / kya jodna hai:** AI-generated JSON ko bina review kiye accept karna sabse bada gap tha; seedhe bolo ki `usage_daily` ek daily time-series table hai aur `(employee_id, tool_id, model_id, date)` upsert key ke saath plain Postgres kaafi hai.

### Cross Question 5: "Dashboard ko kaise test aur verify karoge?"

**Candidate ne kya jawab diya:** Yeh sawal call par seedha nahi poochha gaya (call mein time khatam ho gaya aur filters/time-range bugs poore fix nahi ho paye the).

(Seedha nahi poochha gaya, lekin AI-assisted round mein expected.)

- **Aggregation functions ke unit tests** (din se sum, tool se, top-N, time-range edges). Yeh pure functions hain, isliye tests tez hain aur AI likh sakta hai.
- **Seeded, deterministic dummy data** (fixed random seed), taaki har run par numbers same hon aur totals haath se check kar sako.
- **Ek time-range state** (URL mein, jaise `?range=30d`) jo saare widgets ko feed kare. Yeh yahan dikhe bug ko rokta hai, jahan selector kuch nahi badal raha tha.
- **Click karke smoke check:** har selector, har page, khali range ke saath har chart.
- Ek component ke liye AI se **apna code samjhane** ko kaho, check ke roop mein ki tum use samajhte ho.

**Farq / kya jodna hai:** Aggregations ke unit tests, deterministic seeded data, shared URL time-range state (`?range=30d`), aur har phase ke baad click-through verification se filters tootne se bach sakte the.

---

## Company ke baare mein (interviewers ne kya kaha)

Sirf milte-julte startups ki taiyaari mein madad ke liye dikhaya:
- Yeh **AI-content detection** (deepfakes, manipulated media) aur companies ke liye **brand protection** product banati hai (web par scams aur impersonation dhoondhna, evidence aur policy labels lagana, reports banana).
- Do tracks parallel chalte hain: **core models** (long term) aur unke upar **enterprise applications**. Developers models ke aas-paas **lean applications aur orchestration** banate hain, jaise **image ko high ya low resolution model par route karna**.
- Woh aisa insaan chahte hain jo **unique value** jodta hai: **maker-checker layers, scale par architecture, production readiness**, sirf features nahi.
- Team: chhota founding group, role ko senior engineers se guidance milti hai.

## Behavioural notes

- Candidate ne achhe closing sawal poochhe (agle do saal, role ki asli challenges). Jawab useful aur lambe the. Ek sawal poochho, phir suno.
- Usne maana "maine time series databases ke saath kaam nahi kiya". Honest, lekin iske baad upar ka structured jawab do.

---

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| Shuru mein tool subscription expire | Editor, tool aur screen sharing ek din pehle test karo |
| 17 minute ka planning | 8 ke liye plan karo, 20 tak chalta slice banao |
| Tool vs model confusion | "Tools models use karte hain" bolo aur data mein dono model karo |
| Requirements sirf dimaag mein | Checklist likho aur tick karo |
| Phases ke beech app nahi chalaya | Har phase ke baad chalao. Sab kuch click karo |
| Time-range filter toota | URL mein ek range value, saare widgets mein shared |
| Generated JSON samjha nahi | Schema pehle define karo, AI output ko usse check karo |
| Pata nahi tha time series hai ya nahi | Naam do: daily usage rows, har employee, tool, model, din ke liye ek |
| Pipeline jawab bikhra tha | Connector, normalize, upsert, aggregate, monitor. Paanch steps |

## Common mistakes

- Data model decide hone se pehle prompting shuru karna.
- AI-generated data ya code accept karna jo samjha nahi sakte.
- Zyadatar time jaane tak app na chalana.
- "Tool" aur "model" ko ek cheez maanna.
- Dashboard se vendor APIs live call karna.
- Unique key nahi, isliye re-run data duplicate karta hai.
- Bhoolna ki vendor ka user tumhare employee se kaise map hota hai.
- Selectors jo sirf ek chart badalte hain.
- Aggregation ke tests nahi.

## Practice questions (jawab dhako, zor se bolo)

1. "Dashboard banao" task ke pehle paanch minute mein kya poochte ho?
2. Tool, model aur provider mein kya farq hai, aur yeh schema kaise badalta hai?
3. AI tool ke saath 60 minute kaise baantoge?
4. Vendor ki usage API se chart tak data flow describe karo.
5. Schedule par sync kyun, vendor ko live call kyun nahi?
6. Daily usage table ki upsert key kya hai, aur kyun?
7. Vendor ke user ko apne employee se kaise match karte ho?
8. Kya yeh data time series hai, aur kya time-series database chahiye?
9. Ek time-range selector se har widget ko kaise control karte ho?
10. AI-likhe code aur data ko sahi kaise check karte ho?
