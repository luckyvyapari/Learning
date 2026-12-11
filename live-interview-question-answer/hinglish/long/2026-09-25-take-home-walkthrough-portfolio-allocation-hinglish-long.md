# Take-Home Walkthrough (Hinglish): AI-Built Portfolio Allocation App: Long Guide

English version: [long](../../2026-09-25-take-home-walkthrough-portfolio-allocation/long/2026-09-25-take-home-walkthrough-portfolio-allocation-long.md) | Quick: [hinglish quick](../quick/2026-09-25-take-home-walkthrough-portfolio-allocation-hinglish-quick.md)

Interview date: 2026-09-25. Final-round **take-home review** (lagbhag 85 minute, teen interviewers). Candidate ne pehle ek **wealth-management recommendation app** banayi thi, zyadatar ek AI coding tool se. Call mein use **product samjhana, code live trace karna, debug karna, aur aise design ka bachav karna jo use poora samajh nahi aaya** padha. **AI ke likhe code ko own karne** ka achha sabak hai.

Tags: product-management, ai-llm-agents, python

## Guide kaise padhein
Har section mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer** (technical), aur **Candidate ne kya kaha / kya jodna chahiye**.

---

## Product (assignment kya tha)

User ek questionnaire bharta hai. App ek **recommended portfolio** deti hai: har asset class mein kitna, aur kaun se funds kharidne hain.

| Word | Easy matlab |
|---|---|
| **Wealth management** | Goals ke liye bade paise ka kya karna hai yeh tay karna |
| **Risk band** | Investor ka style: very conservative, conservative, balanced, growth, aggressive |
| **Asset group** | Bada bucket: equity, fixed income, cash, real estate, crypto |
| **Sleeve** | Group ke andar ka sub-bucket (jaise equity ke andar "US large-cap"). Har sleeve ka target weight hota hai |
| **Instrument universe** | Funds ki list jinme se app chun sakti hai (yahan kuch sau, asli mein hazaaron) |
| **ETF** | Ek fund jo basket rakhta hai aur index follow karta hai. Share ki tarah exchange par kharida-becha jaata hai |
| **Constraint / screen** | Woh rule jo options hataata hai (crypto nahi, religious-compliance screen) |
| **Deterministic** | Same input hamesha same output deta hai |
| **Guardrail** | Hard rule jo limit karta hai model kya kar sakta hai |
| **Immutable, versioned report** | Ek baar save hua to kabhi edit nahi. Naya rules version naya report banata hai |

---

## Part 1: System ko non-expert ko samjhao

**Yeh asal mein kya poochta hai:** "Kya tum jo banaya woh aise samjha sakte ho ki domain na jaanne wala insaan samjhe?"

**Ek strong answer (order mein saaf walkthrough):**

1. **Questionnaire:** umar, amount, goals, time horizon, risk ke sawal.
2. **Rules engine (AI nahi):** jawabon ko score karta hai aur user ko **risk band** mein daalta hai. Pure code, isliye result **repeatable aur explainable** hai.
3. **Optional free text:** user apne baare mein likh sakta hai. **LLM use padhta hai** aur band adjust kar sakta hai.
4. **LLM par guardrail:** woh band ko sirf **ek step kam risk ki taraf** hila sakta hai. Risk kabhi badha nahi sakta aur kai steps ek saath nahi kood sakta. "Mujhe jua pasand hai" jaisa text kisi ko chupke se "aggressive" mein nahi dhakel sakta.
5. **Groups, phir sleeves:** band group weights deta hai (jaise 58 percent equity), aur har group weights ki table se sleeves mein bante hai.
6. **Constraints:** jo instruments user ne exclude kiye (crypto, religious screens) hata do.
7. **Instrument selection:** har sleeve ke liye candidates filter karo, **score aur rank** karo, top chuno, har ek ko weight do.
8. **Clean-up:** **minimum size** (jaise 2 percent) se chhote positions hatao aur unka weight **redistribute** karo taaki total phir bhi 100 percent rahe.
9. **Market data:** data provider se prices aur metrics lo (cached).
10. **Report:** result ko **immutable, versioned record** ke roop mein save karo (rules version, inputs, outputs). Baad mein questionnaire ya rules badle to purane reports jaise the waise rehte hain, aur tum kisi bhi recommendation ko **replay aur audit** kar sakte ho.
11. Rules aur guardrail ke aas-paas **tests**.

**Candidate ne kya kaha:** yahi flow, sahi tareeke se, deterministic core, ek-step guardrail aur versioned report samet. Yeh hissa strong tha.

**Jodo:** bolo core **deterministic kyun** hai: paise ki salah **auditable aur repeatable** honi chahiye. LLM sirf soft input (free text padhna) ke liye, hard limits ke saath.

---

## Part 2: Domain sawal (ETFs)

### "ETF kya hai? Uske andar kya hota hai?"

**Ek strong answer:**
- **ETF (exchange-traded fund)** assets ka basket hai (stocks, bonds, gold, kabhi real estate ya commodities) jo tum **ek unit** ki tarah kharidte ho, exchange par poora din trade hota hai.
- Zyadatar ETFs **passive** hain: woh **index follow** karte hain aur uske holdings ko usi anupaat mein copy karte hain. Andar index ke stocks (ya bonds) milte hain, kisi manager ki picks nahi.
- **Mutual fund vs ETF:**

| | Mutual fund (active) | ETF (aam taur par passive) |
|---|---|---|
| Holdings kaun tay karta hai | Fund manager, jo unhe badalta rehta hai | Index ka rule |
| Fees | Zyada (aksar saal ka 1 se 3 percent plus doosre charges) | Bahut kam (saal ka lagbhag 0.05 se 0.2 percent) |
| Trading | Din mein ek baar price | Exchange par poora din price |
| Performance | Zyadatar active managers lambe samay mein index ko nahi harate | Index ke barabar minus chhoti fee |

- **Exchange vs index:** **exchange** woh bazaar hai jahan companies list hoti hain. **Index** ek alag company ki banayi list hai jo stocks ko rule se group karti hai (jaise market value mein sabse bade 50). ETF index follow karta hai. ETF ka price basket ka scaled aggregate hota hai.
- **Index types:** large-cap, mid-cap, small-cap, sector (technology), theme.

**Candidate ne kya kaha:** "stocks ka group, SIPs ya mutual funds jaisa", pakka nahi tha andar kya hai, aur index ko exchange se confuse kiya. Interviewer ne live sikhaya. **Agar kisi domain mein product banate ho, to pehle 10 core words seekho.** Interviewer ne kaha ki domain ke prati curiosity ki kami thi.

---

## Part 3: Code live trace karo (jahan candidate ko dikkat hui)

Interviewer ne lagbhag 30 minute ek hi sawal dohraya: **"Weights tay hone ke baad (58 percent US equity), 58 percent bharne ke liye specific instruments kaise chunte ho?"**

Asli answer, step by step, woh hai jo tumhe dena aana chahiye:

1. **Har sleeve ke targets** constants table se aate hain (har band ke sleeve weights).
2. **Sleeves resolve karo:** ek **tolerance** lagao. Agar kisi sleeve ka weight chhote threshold (jaise 2 percent) se neeche hai to use merge ya drop karo.
3. **Candidate filter:** har sleeve ke liye woh instruments rakho jo **us sleeve ke hain** aur **constraints paas karte hain**.
4. Har candidate ko kai metrics ke **rank positions** par weighted formula se **score karo**: **cost** (kam fee behtar), **fund size** (bada zyada safe), **tracking quality / fit**, aur **volatility** (conservative bands ke liye kam behtar). Aam weights jaise 0.4, 0.25, aur aise hi, config mein rakhe.
5. Candidates ko score se **sort** karo.
6. Har sleeve ke **top N chuno**. Har ek ko barabar ya score-based weight do, **min aur max position size** ke andar (jaise 2 se 12 percent).
7. **Sub-scale positions hatao** (minimum se neeche) aur unka weight bache hue positions mein **redistribute** karo.
8. **Sum check karo** ki sleeve target ke tolerance ke andar hai, phir final holdings mein badlo aur report banao.

**Yeh asal mein kya poochta hai (interviewer ka chhupa test):** "Jab nahi pata, to kya karte ho?" Interviewers ne teen baar hints diye:
- "Kuch second maangna theek hai."
- "Isse **developer** ki tarah nahi, **debugger** ki tarah dekho."
- "Logs jodo aur chalao."

### Cross Question: "Weights sahi dikhte hain, lekin conservative investor ke liye chune hue instruments kharab hain. Debug kaise karoge?"

**Candidate ne kya jawab diya:** Candidate ne logs aur debugger lagane, rank map ke tests dekhne, aur scoring code padhne ki baat ki, lekin code ko pehle step-by-step na chalane ki wajah se trace karne mein kaafi time ganwaya.

**Ek strong answer (debugging recipe jo zor se bol sako):**
1. **Ek fixed input** se reproduce karo (conservative profile). Use **test fixture** ke roop mein save karo.
2. **Pipeline ko bisect karo.** Har stage ka output check karo: band ke baad, group weights ke baad, sleeves ke baad, candidate filter ke baad, scoring ke baad, pick ke baad, redistribution ke baad. Jis pehle stage ka output galat hai bug wahin hai.
3. Candidate list ko har metric aur har score ke saath **log ya print** karo. Dhoondho: koi metric missing ya null, koi metric galat direction mein sort ("higher is better" volatility ke liye galat set), galat jagah hard-coded weight, provider se unrealistic data value.
4. Teen instruments ke liye **hand calculation se compare** karo. Kya code wahi score deta hai?
5. "conservative band instrument X nahi chun sakta" bolne wala **failing test** likho, fix karo, test rakho.
6. **Sahi layer par fix** karo (data, config weights, ya scoring code), ek case ke liye `if` laga kar nahi.

**Farq / kya jodna hai:** Logs aur debugger ka idea sahi tha; bas fixed test fixture se stages bisect karna, sort direction/nulls check karna aur 3 instruments ka hand calculation compare karna pehle se prepare karke bolna chahiye tha.

**Kisi bhi take-home ke liye aise taiyaari karo:** app ko debugger ke saath ek baar chalao, ek case ke liye har stage print karo, aur us run ke **asli numbers ke saath ek-page flow** likho.

---

## Part 4: AI-likhe code ka bachav

### Cross Question 1: "Sab kuch AI ne ek hi shot mein banaya. Developers ko apna approach kaise badalna chahiye?"

**Candidate ne kya jawab diya:** Candidate ne kaha ki fintech mein AI par end-to-end bharosa nahi karna chahiye, PRD likho, sub-tasks aur slices mein baanto aur planning skills se step-by-step banao (lekin yeh apna code na jaanne ke bahane jaisa sunai diya).

**Yeh asal mein kya poochta hai:** "Jab AI code likhe to kya tum control mein rehte ho?"

**Interviewer ki key line (yaad rakhne layak):** *Tum kabhi code ki ek line ka bachav nahi karte. Tum apne **choices, design aur algorithms** ka bachav karte ho.* Problem code quality nahi thi. Problem yeh thi ki candidate ko **pata nahi tha AI ne kaun se decisions liye** (scoring weights, minimum position, redistribution rule, tolerance).

**Ek strong answer:**
- AI **speed** ke liye use karo, aise **decisions** ke liye nahi jinhe tum samjha nahi sakte.
- **Pehle plan:** jab tak tum aur tool problem par sahmat na ho, AI se ask mode mein baat karo. Phir ek **plan** maango aur padho. Jis par asahmat ho badlo.
- **Structure dikhwao:** data ke liye pehle **tables aur relations** maango. APIs ke liye **endpoints**.
- **Chhote slices mein kaam karo:** ek module ek baar mein (allocation, phir recommendation). Har step mein kam code, to tum use sach mein padh sakte ho.
- **Decisions likh lo** (har module ka chhota design note: formula, thresholds, kyun).
- **Verify karo:** user stories maango, haath se chalao, jo galat hai report karo, aur **tests** jodo.
- **Apna code debug karne ko taiyaar raho:** logs daalo, critical path ke generated functions padho (product ka dil), boilerplate nahi.
- **Critical systems (paisa, health):** core logic ko landing page se zyada insaani padhai milti hai.

**Farq / kya jodna hai:** Process theory achhi thi, lekin isse pehle se follow ki hui aadat ke roop mein dikhana tha aur critical scoring/weights decisions ka khud bachav karna tha.

### Cross Question 2 (candidate ki taraf se): "Team AI aur haath se likhe code ka balance kaise rakhti hai?"

**Candidate ne kya jawab diya:** Yeh sawal candidate ne khud interviewers se poochha; interviewers ne bataya ki woh lagbhag haath se code nahi likhte balki ask mode -> plan mode -> plan review -> build -> user-story testing karte hain aur author code trace karne ke liye accountable rehta hai.

Interviewers ne kya kaha (aaj ki teams kaise kaam karti hain yeh jaanne ke liye):
- Lagbhag **haath se code nahi**. Time **planning aur verification** mein jaata hai.
- Flow: nayi branch, chhota problem statement, align karne ke liye **ask mode**, plan likhne ke liye **plan mode**, plan review aur edit, AI banata hai, phir **user stories se test** aur feedback.
- Ek asli example: unhone teen din mein bada instrument database generate kiya, phir galat data mila, upstream mein **root cause** mila, aur refactor karna pada. Sabak: **chhote chunks mein kaam karo aur data ko jaldi check karo**.
- **Accountability:** "commit par naam mera hai", isliye poochhe jaane par author code mein jaakar data flow trace karta hai.
- Chinta ("mujhe ab nahi pata har function kahan baitha hai") **AI se pehle** bhi thi: bade teams, doosron ka likha code. Jawab wahi hai: **system ko conceptually jaano, cheezein dhoondhna jaano, achhe docs aur tests rakho.**

**Farq / kya jodna hai:** Achha sawal poochha; sabak yahi hai ki commit par naam tumhara hai isliye review se pehle core data flow khud trace karke aao.

---

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| Nahi bata paya instruments kaise chune gaye | Kisi bhi review se pehle app chalao aur asli numbers ke saath stage-by-stage flow likho |
| ETF ke andar kya hai pakka nahi, index aur exchange mix kiye | Jo product submit karte ho uske 10 domain words seekho |
| "Mujhe nahi pata" der se kaha, zor se andaza lagata raha | Bolo: "mujhe ek minute dijiye yeh function padhne ke liye", phir padho, phir jawab do |
| Teen baar hints diye (debug, logs) | Pehle hint par amal karo. Log jodo aur chalao |
| "AI ne ek shot mein banaya" der se maana | Jaldi bolo: AI ne kya banaya, tumne kaun se hisse review kiye, kaun se decisions tumhare |
| Domain understanding "achhi nahi" kahi gayi | Interviewers ko product curiosity chahiye thi: hum exactly kya allocate kar rahe hain aur kyun |

## Common mistakes

- Aisa take-home submit karna jo pehli baar padhe bina trace nahi kar sakte.
- **Algorithm aur kyun** ki jagah code ko line by line samjhana.
- **Core scoring** ka formula na jaanna.
- Poore module ke liye ek bada prompt, phir 1000-line file jo kisi ne nahi padhi.
- LLM ko bina guardrail risk decision badalne dena.
- Sorting direction bugs (jis metric mein kam behtar hai wahan "higher is better").
- Core rules par tests nahi.

## Practice questions (jawab dhako, zor se bolo)

1. Wealth-management recommender ko aise insaan ko samjhao jo finance nahi jaanta.
2. Core deterministic kyun aur LLM limited kyun?
3. LLM par guardrail kya hai aur sirf ek step kyun?
4. ETF vs mutual fund vs index vs exchange?
5. "58 percent US equity" se funds ki final list tak chalo.
6. Candidates kaise score hote hain, aur score mein kya galat ho sakta hai?
7. Minimum se neeche positions kyun hatate ho, aur unke weight ka kya hota hai?
8. Weights sahi hain lekin funds kharab: tumhare debugging steps?
9. Reports ko immutable aur versioned kyun store karte ho?
10. AI ne code likha. Tum kiska bachav karte ho, aur control kaise rakhte ho?
