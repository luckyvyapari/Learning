# AI-Assisted Coding Round (Hinglish): Usage Dashboard: Quick Guide

Interview date: 2026-07-16. Tez revision. Poori explanation, schema aur tables: [hinglish long](../long/2026-07-16-ai-assisted-coding-usage-dashboard-hinglish-long.md) | English: [quick](../../2026-07-16-ai-assisted-coding-usage-dashboard/quick/2026-07-16-ai-assisted-coding-usage-dashboard-quick.md)

Tags: engineering-practices, react-nextjs-frontend, databases-sql, ai-llm-agents

## Main question
Head of engineering ke liye **AI coding tools ke usage** (do tools, kai employees, dummy JSON data) ka **web dashboard** banao, AI coding tool use karke. Phir: "tools ki usage APIs se asli data kaise flow karta hai?"

**Ek line mein jawab:** sawalon se scope, pehle checklist aur data model likho, AI ke saath phases mein build, har phase ke baad chalao, phir connector, sync, upsert, aggregate samjhao.

## Interviewer kya test karta hai
Scoping, **AI ko drive karna** (plan, phases, review), **data samajhna**, aur **asli pipeline**.

## 60-minute plan
0 se 8 scope aur checklist. 8 se 12 plan aur data model. 12 se 22 phase 1 chalta hua. 22 se 35 charts aur pages. 35 se 45 fix aur test. 45 se 55 data flow samjhao. Aakhri 5 sawal.

## Cross questions, point to point

| # | Sawal | Chhota jawab |
|---|---|---|
| 1 | End to end data flow? | **Har tool ka connector** common record return karta hai. Watermark ke saath **hourly ya daily sync**. Normalize. Daily table mein **upsert**. Dashboard ke liye SQL aggregates. Runs log aur stale data par alert. Secrets server par |
| 2 | Scheduled sync vs live API calls? | Sync: tez, ek failing tool page nahi todta, controlled rate limits, **history rakhta hai**, ek schema. Live: sabse fresh lekin slow aur rate-limited. "Refresh now" button jodo |
| 3 | Vendor data apne model mein map? | `external_accounts` table, **email se match**, manual override. **Members list** sync taaki chhute employees flag hon. Model names normalize. Prices `model_prices` table mein |
| 4 | Data model? Kya time series hai? | Haan: **`usage_daily`**, har employee, tool, model, din ke liye ek row. Key `(employee_id, tool_id, model_id, date)` upsert key bhi hai. Plain Postgres kaafi. **Tool model nahi hai**: tool kai models use karta hai |
| 5 | Testing? | Aggregations ke unit tests. Seeded data. Saare widgets ke liye **URL mein ek time-range value**. Har page click karo. AI se apna code samjhane ko kaho |

## Schema chhote mein
`employees`, `tools`, `models`, `external_accounts`, **`usage_daily`**, `model_prices`, `sync_runs`.

## Interview mein kya galat gaya
- Usual editor ka subscription expire, shuru mein tools badle.
- 17 minute planning, pehla app minute 32 par.
- Filters aur time ranges kaam nahi kiye, aur review ke liye checklist nahi.
- AI-generated `usage.json` samjha nahi.

## 10 second mein words
- **Tool / model / provider:** product / andar ka AI / chalane wali company.
- **Upsert:** insert, ya hai to update.
- **Watermark:** sync kitna aage pahunchi.
- **Time series:** har cheez ke liye har time period ek row.
- **Spec-driven:** pehle plan, phases mein build.

## Zor se bolne ke rules
1. Pehle paanch tez sawal.
2. Prompting se pehle checklist aur schema likho.
3. Chhote prompts, har phase ke baad chalao.
4. Data model tumhara. Har generated file samjhao.
5. Narrate karo AI se har step kyun maangte ho.
6. Tools ek din pehle test karo.

## Mistakes jo avoid karni hain
- 17 minute planning.
- Aisa code ya data accept karna jo samjha nahi sakte.
- Tool aur model mix karna.
- Page se live vendor calls.
- Unique key nahi, isliye duplicates.
- Selector jo sirf ek chart badalta hai.
- Tests nahi.


## Candidate ne kya kaha (call se) aur farq
| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| 1. End to end data flow? | Admin add kare aur periodic sync / org API se usage pull karne ko kaha | 5-step pipeline (connector, watermark sync, normalize, upsert, `sync_runs` monitor) saaf bolo |
| 2. Scheduled sync vs live API calls? | Rate limits, tool failure risk aur hourly sync job bataya | History retention (6 mahine charts), normalized schema aur "Refresh now" jodo |
| 3. Vendor data apne model mein map? | Pehle manual admin add kaha, phir org/members API se sync bataya | `external_accounts` mapping table (email match), normalized models aur `model_prices` jodo |
| 4. Data model? Kya time series hai? | Maana time-series DB nahi kiya; AI-generated `usage.json` samjha nahi tha | Apna schema pehle define karo: `usage_daily` table + `(employee_id, tool_id, model_id, date)` key |
| 5. Testing? | Call par seedha nahi poochha gaya; app mein time-range filter aur charts toote the | Aggregation unit tests, seeded data, shared URL `?range=` state aur har phase ke baad run/click |
