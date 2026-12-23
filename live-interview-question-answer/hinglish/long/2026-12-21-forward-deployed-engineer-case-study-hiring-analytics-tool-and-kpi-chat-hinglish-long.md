# Forward Deployed Engineer Case Study (Hinglish): Hiring Analytics Tool, Data Quality, Multi-Tenant Design aur Chat With Data: Long Guide

Interview date: 2026-12-21. Lagbhag 95 minute ka **case study round** **forward deployed engineer** role ke liye. Case: ek capability center ka offer-to-join ratio gir raha hai; do hafte ke andar ek analytics tool design karo jo bahut customers ko bik sake. Transcript mein speaker labels har jagah saaf nahi, isliye candidate ke jawab saar mein likhe hain.

Quick revision: [2026-12-21-forward-deployed-engineer-case-study-hiring-analytics-tool-and-kpi-chat-hinglish-quick.md](../quick/2026-12-21-forward-deployed-engineer-case-study-hiring-analytics-tool-and-kpi-chat-hinglish-quick.md) | English: [long](../../2026-12-21-forward-deployed-engineer-case-study-hiring-analytics-tool-and-kpi-chat/long/2026-12-21-forward-deployed-engineer-case-study-hiring-analytics-tool-and-kpi-chat-long.md)

Tags: system-design, product-management, ai-llm-agents, databases-sql

---

## Zaroori words

| Word | Aasaan matlab |
|---|---|
| **Forward deployed engineer** | Customer ke saath baith kar jaldi working solution dene wala engineer |
| **Offer-to-join ratio** | Released offers mein se kitne log sach mein join karte hain |
| **Cohort** | Ek hi period ke offers, saath track kiye |
| **Canonical schema** | Ek fix shape jismein har customer ka data map hota hai |
| **Multi-tenant** | Ek system, bahut customers, data alag alag |
| **Bronze, silver, gold** | Raw data, saaf data, report ke liye tayyar data |
| **KPI registry** | Metrics ki list, har ek ke intent words aur tested query |
| **RAG** | Pehle sahi documents lao, phir model unse jawab de |

---

## Part 1: Problem ko frame karo

### Cross Question 1: "Is case se kya samjhe, aur kya expected hai?"

**Matlab:** Kya tum vague problem ko dobara bol sakte ho aur bata sakte ho ki kya banaoge, kya nahi?

**Candidate ne kya jawab diya:** Facts dobara bole: capability center, offer-to-join ratio Q1 mein 65% se Q3 mein 51%, joining lag 16 se 24 din, aur 118 declines mein se sirf 66 ka reason. Kaha ki yeh analytics system hai, hiring process badalne wala nahi.

**Ek strong answer:** Chaar line mein bolo: **problem** (offers joins mein kam badal rahe), **evidence** (ratio, lag, missing reasons), **product** (decision-support tool, khud decide nahi karta), **do hafte ka goal** (working slice jis par customer react kare). Phir poocho user kaun hai aur kya decision leta hai.

**Farq / kya jodna hai:** Restatement achha tha. User aur uska decision jodo, aur shuru mein bolo ki tool pichhle quarters ko badal nahi sakta.

### Cross Question 2: "Customers alag systems use karte hain, kuch sirf Excel. Jo input control nahi, use kaise sambhaloge?"

**Matlab:** Kya tum customer ko badalne par majboor kiye bina gande data ke liye design kar sakte ho?

**Candidate ne kya jawab diya:** ATS se tiers mein data kheenchne aur decline reason ko ATS mein required field banane ka idea diya.

**Ek strong answer:** Customer ka process badalne ko mat bolo. **Push ya pull** dono lo: pehle CSV ya Excel upload, baad mein connectors. Har source ko ek **canonical schema** mein map karo (tenant, offer, role, dates, status, reason). Raw file rakho. Missing field ko report karo, reject mat karo.

**Farq / kya jodna hai:** Required field tabhi chalta hai jab ATS tumhara ho. Interviewer ne roka: sau customers par cheezein thop nahi sakte.

## Part 2: Asli value dhoondo

### Cross Question 3: "Declines mein counter-offer bada hissa hai. Customer ko bologe ki yahi main problem hai?"

**Matlab:** Kya adhoore data se bada daava karte ho?

**Candidate ne kya jawab diya:** Kaha ki abhi decision nahi le sakte. Jodha ki Q2 se Q3 ka drop noise ho sakta hai kyunki offers ki sankhya alag hai, par recovery bhi nahi hai.

**Ek strong answer:** Bolo **abhi nahi**. 118 mein se sirf 66 declines ka reason hai, yaani 44% unknown. Reason split **unknown bucket ke saath**, har quarter ka sample size aur confidence note dikhao. Pehle reason capture karwane ki salah do.

**Farq / kya jodna hai:** Caution achhi thi. Unknown share ko number mein bolo aur batao kis cheez se confidence aayega.

### Cross Question 4: "Customer ko ratio, lag aur counter-offer pehle se pata hai. Tumhara tool kyun khareede?"

**Matlab:** Yeh main product sawal hai: Excel se zyada naya kya hai?

**Candidate ne kya jawab diya:** Atke. Kaha ki tool changes suggest karega, do hafte hypothesis test karega, zyada insight dega, aur baad mein market data ke saath agentic layer jodega.

**Ek strong answer:** Excel jo nahi deta woh bolo: **live offer-level tracking** jismein har status change rahe, drop hone wale offers ka **early warning** (age, contact nahi, lamba notice), **data-quality score**, **pipeline cover** (open roles ke muqable active offers), role aur location ka **benchmark**, aur **action tracking** uske asar ke saath. Phir week two ke liye **ek** chuno.

**Farq / kya jodna hai:** Round ki sabse badi kami. Interviewer ne do baar kaha: yeh toh main Excel mein kar leta.

### Cross Question 5: "Aadhe records mein usable reason nahi. Tool kya kare?"

**Matlab:** Data quality tumhare product ka feature hai ya baad ka kaam?

**Candidate ne kya jawab diya:** Pehle kaha ki process par zyada kuch nahi kar sakte, improvement suggest kar sakte hain ya ATS se aur data maang sakte hain.

**Ek strong answer:** Analysis se pehle **data-quality gate** lagao. Har field aur tenant ki completeness dikhao. Tay limit se neeche (interviewer ne kaha zyada se zyada lagbhag **10% missing**) root-cause daava mat karo. Safe facts phir bhi dikhao, kya missing hai aur kaun bharega woh list karo, data aane par dobara chalao.

**Farq / kya jodna hai:** Threshold tak interviewer ko le jaana pada. Yeh khud bolo.

## Part 3: Do hafte ka build aur metrics

### Cross Question 6: "Pehle hafte customer se kya maangoge? ATS ka access?"

**Matlab:** Production access maangne se pehle trust kaise kamana hai, pata hai?

**Candidate ne kya jawab diya:** Pehle ATS read access likha tha. Challenge hone par kaha ki first version pichhle teen quarters ke export se banega.

**Ek strong answer:** Pichhle teen quarters ka **export** maango. Canonical format banao, do hafte mein working demo dikhao, phir **read-only, chhote scope** ka API access maango aur batao ki manual export se galti hoti hai.

**Farq / kya jodna hai:** Pushback ke baad theek kiya. Agli baar export se shuru karo.

### Cross Question 7: "Talent acquisition head ka 30 minute weekly review kyun?"

**Matlab:** Kya plan ki har cheez ko user ke action se justify kar sakte ho?

**Candidate ne kya jawab diya:** Kaha ki leader har hafte dekhega kya sudhar raha aur kya peeche hai.

**Ek strong answer:** Meeting ko calendar se nahi, **action** se jodo. Weekly: risk wale offers aur unke owner. Monthly: cohort ke hisaab se ratio aur reasons, kyunki offers hafton mein resolve hote hain aur weekly ratio shor deta hai.

**Farq / kya jodna hai:** Interviewer ne dikhaya ki weekly ratio galat tasveer deta hai.

### Cross Question 8: "60 din ka outcome window kyun? Leader ko pehle din kya dikhega?"

**Matlab:** Live numbers chhupaye bina cohort metric samajhte ho?

**Candidate ne kya jawab diya:** Offer ko judge karne se pehle 60 din ka window diya, phir saaf kiya ki yeh cohort outcome ke liye hai, candidate ke liye nahi.

**Ek strong answer:** **Do views** dikhao. Live: released, accepted, joined, rejected, yet to join, har event par update. Cohort: final ratio sirf unka jo resolve hone layak purane hain, saaf label ke saath. Open offers 60 din mat chhupao.

**Farq / kya jodna hai:** Reporting window aur visibility mila di. Leader ko pehle din se live pipeline chahiye.

### Cross Question 9: "Open positions aur chal rahe offers ke baare mein leader ko kya pata chalna chahiye?"

**Matlab:** Kya pata hai ki offers openings se zyada rakhne padte hain?

**Candidate ne kya jawab diya:** Openings se zyada active offers rakhne wali baat socha hi nahi tha.

**Ek strong answer:** **Offer pipeline cover** = active offers / open roles track karo, target pichhle join rate se. Girne par alert do, **offer aging** dikhao, aur batao kaun follow up kare.

**Farq / kya jodna hai:** Khud maana ki yeh case socha nahi tha. Case round se pehle domain ratio seekh lo.

## Part 4: Architecture aur data model

### Cross Question 10: "System kaise banaoge?"

**Matlab:** Chhota, saaf architecture aur data model de sakte ho?

**Candidate ne kya jawab diya:** Row-level security ke saath bronze, silver, gold layers, FastAPI, Postgres, tenant aur offer wali offer table, aur alag status-history table. Pilot Excel se, agents baad mein.

**Ek strong answer:** Flow: **upload ya connector, bronze (raw), silver (saaf, canonical), gold (tenant aur cohort ke metrics), API, dashboard**. Tables: `tenant`, `offer`, `offer_status_event` (append-only), `decline_reason`, `kpi_definition`. `tenant_id` par row-level security.

**Farq / kya jodna hai:** Call ka sabse majboot jawab. Batao do hafte mein kaunsa hissa jayega.

### Cross Question 11: "Baad ke features ko woh data chahiye jo jama nahi kiya. Shuru mein kya karoge?"

**Matlab:** Design evolutionary hai: chhota bana, par badhne ko tayyar?

**Candidate ne kya jawab diya:** Current data se scripts chalakar history nikaalne ka idea diya, phir maana ki data model pehle banana chahiye.

**Ek strong answer:** **Abhi jama karo, baad mein use karo.** Raw data bronze mein rakho taaki pipeline dobara chale. Event aur reason tables pehle din banao chahe koi screen use na kare. Week 2, 4, 6, 10 ka plan rakho. Sirf wahi backfill karo jo sach mein nikal sake, aur mark karo.

**Farq / kya jodna hai:** Jo record hi nahi hua, woh script se wapas nahi banta.

## Part 5: AI layer

### Cross Question 12: "Leader saade English mein sawal likhta hai. System sahi data kaise chunega?"

**Matlab:** Bahut tables mein chat-with-data ko reliable banana aata hai?

**Candidate ne kya jawab diya:** Kaha ki agent sawal ko SQL banayega, Postgres par tool call aur agents aur tables ki registry ke saath. Pehle banaya nahi tha.

**Ek strong answer:** 500 tables par model ko free SQL mat likhne do. **KPI registry** rakho: intent, keywords aur embeddings, tested SQL function, allowed filters, time period. Flow: **intent classifier, KPI chuno, time parser (default latest), filters, SQL chalao, result samjhao**. Intent na mile toh bolo jawab nahi de sakte.

**Farq / kya jodna hai:** Yeh pattern interviewer ne sikhaya. Achhe se seekhne layak hai.

### Cross Question 13: "Numbers ke aage AI kahan value deta hai?"

**Matlab:** Facts (SQL), explanation (model) aur advice (retrieval) alag kar sakte ho?

**Candidate ne kya jawab diya:** Hiring knowledge base par RAG aur market data lene wali agentic layer ka zikr kiya.

**Ek strong answer:** **Numbers SQL dega. Context RAG dega** (industry, role level, location ke market band). **Skills** KPI ke upar how aur why analysis chalayenge. Tool sirf **recommend** kare; decision insaan ka.

**Farq / kya jodna hai:** Har layer kya nahi karegi yeh bolo, jaise ratio model kabhi nahi nikaalega.

## Part 6: Bahut tenants aur tumhare sawal

### Cross Question 14: "Chaar decline reasons dikhte hain. Naye tenant ko do aur chahiye. Har baar code badle bina kaise jodoge?"

**Matlab:** Tenant ka fark configuration hai ya code?

**Candidate ne kya jawab diya:** Kaha ki schema change nahi hona chahiye. Reasons alag table mein, label karo, aur reason na mile toh free text rakho.

**Ek strong answer:** Reasons **data** hain: `tenant_id` wali `decline_reason` table. Admin **config flow** se jodo: staging, chat queries aur recommendations ke test, phir publish. Free text rakho aur background job se classify karo. Source code deploy nahi.

**Farq / kya jodna hai:** Direction sahi thi. Testing aur config ka dev se production raasta jodo.

### Cross Question 15: "Humse koi sawal?"

**Matlab:** Kya isse job samajhne ke liye use karoge?

**Candidate ne kya jawab diya:** Poocha ki pehle 90 din kaise honge aur roz ke kaam mein AI kahan hai.

**Ek strong answer:** **Pehle 90 din**, forward-deployed kaam production codebase mein kaise jata hai, success kaise naapte hain, aur team AI kaise use karti hai, yeh poocho. Phir ek cheez bolo jo case mein alag karte.

**Farq / kya jodna hai:** Sawal achhe the. Interviewers ne kaha lagbhag ek hafte mein batayenge.

---

## Yaad rakhne wali baatein

- Har feature ke liye pehle poocho: **Excel isse better kya nahi deta?**
- Data quality product ka hissa hai.
- Chhota banao, par data model aage ke hisaab se rakho.
- Numbers SQL se, explanation model se, decision insaan se.
