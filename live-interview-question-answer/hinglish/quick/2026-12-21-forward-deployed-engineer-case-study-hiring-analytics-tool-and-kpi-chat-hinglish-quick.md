# Forward Deployed Engineer Case Study (Hinglish): Hiring Analytics Tool, Data Quality, Multi-Tenant Design aur Chat With Data: Quick Guide

Interview date: 2026-12-21. Fast revision. Poori explanation: [hinglish long](../long/2026-12-21-forward-deployed-engineer-case-study-hiring-analytics-tool-and-kpi-chat-hinglish-long.md) | English: [quick](../../2026-12-21-forward-deployed-engineer-case-study-hiring-analytics-tool-and-kpi-chat/quick/2026-12-21-forward-deployed-engineer-case-study-hiring-analytics-tool-and-kpi-chat-quick.md).

Tags: system-design, product-management, ai-llm-agents, databases-sql

## Main question

"Offer-to-join ratio gir raha hai. Do hafte mein kya banaoge, aur customer use kyun khareede?"

**Ek line mein answer:** **bolo ki yeh decision-support tool hai: export se shuru, data quality gate, live offer pipeline aur early warning, phir KPI registry wala chat.**

## Cross questions, point to point

| # | Sawal | Chhota answer |
|---|---|---|
| 1 | Is case se kya samjhe, aur kya expected hai? | Problem, evidence, decision lene wala aur do hafte ka slice bolo |
| 2 | Customers alag systems use karte hain, kuch sirf Excel. Jo input control nahi, use kaise sambhaloge? | Canonical schema, pehle Excel, connectors baad mein, customer par zabardasti nahi |
| 3 | Declines mein counter-offer bada hissa hai. Customer ko bologe ki yahi main problem hai? | Abhi nahi: 44% declines ka reason nahi, unknown dikhao |
| 4 | Customer ko ratio, lag aur counter-offer pehle se pata hai. Tumhara tool kyun khareede? | Early warning, pipeline cover, data quality, benchmark, action tracking |
| 5 | Aadhe records mein usable reason nahi. Tool kya kare? | Threshold wala quality gate; sirf safe facts, missing list |
| 6 | Pehle hafte customer se kya maangoge? ATS ka access? | Pehle export, demo, phir chhota read-only access |
| 7 | Talent acquisition head ka 30 minute weekly review kyun? | Weekly risk action, monthly ratio |
| 8 | 60 din ka outcome window kyun? Leader ko pehle din kya dikhega? | Live pipeline abhi, final cohort ratio baad mein |
| 9 | Open positions aur chal rahe offers ke baare mein leader ko kya pata chalna chahiye? | Pipeline cover (active offers / open roles) aur aging |
| 10 | System kaise banaoge? | Raw se canonical se metrics, append-only status events, tenant security |
| 11 | Baad ke features ko woh data chahiye jo jama nahi kiya. Shuru mein kya karoge? | Raw aur events pehle din se rakho; baad mein dobara chalao |
| 12 | Leader saade English mein sawal likhta hai. System sahi data kaise chunega? | KPI registry, tested SQL, intent aur time parsing; free SQL nahi |
| 13 | Numbers ke aage AI kahan value deta hai? | Numbers SQL, market context RAG, why ke liye skills |
| 14 | Chaar decline reasons dikhte hain. Naye tenant ko do aur chahiye. Har baar code badle bina kaise jodoge? | Reasons per-tenant data, staging mein test, phir publish |
| 15 | Humse koi sawal? | Pehle 90 din, production raasta, success measure, AI use |

## Kya galat gaya

- Excel se aage ki value saaf nahi boli.
- Data-quality threshold interviewer ko laana pada.
- 60 din window aur live visibility mila di.
- Chat-with-data ka reliable design pata nahi tha.

## Candidate ne kya kaha (call se) aur farq

| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| Is case se kya samjhe, aur kya expected hai? | Facts dobara bole: capability center, offer-to-join ratio Q1 mein 65% se Q3 mein 51%, joining lag 16 se 24 din, aur 118 declines mein se sirf 66 ka reason. Kaha ki yeh analytics system hai, hiring process badalne wala nahi. | Restatement achha tha. User aur uska decision jodo, aur shuru mein bolo ki tool pichhle quarters ko badal nahi sakta. |
| Customers alag systems use karte hain, kuch sirf Excel. Jo input control nahi, use kaise sambhaloge? | ATS se tiers mein data kheenchne aur decline reason ko ATS mein required field banane ka idea diya. | Required field tabhi chalta hai jab ATS tumhara ho. Interviewer ne roka: sau customers par cheezein thop nahi sakte. |
| Declines mein counter-offer bada hissa hai. Customer ko bologe ki yahi main problem hai? | Kaha ki abhi decision nahi le sakte. Jodha ki Q2 se Q3 ka drop noise ho sakta hai kyunki offers ki sankhya alag hai, par recovery bhi nahi hai. | Caution achhi thi. Unknown share ko number mein bolo aur batao kis cheez se confidence aayega. |
| Customer ko ratio, lag aur counter-offer pehle se pata hai. Tumhara tool kyun khareede? | Atke. Kaha ki tool changes suggest karega, do hafte hypothesis test karega, zyada insight dega, aur baad mein market data ke saath agentic layer jodega. | Round ki sabse badi kami. Interviewer ne do baar kaha: yeh toh main Excel mein kar leta. |
| Aadhe records mein usable reason nahi. Tool kya kare? | Pehle kaha ki process par zyada kuch nahi kar sakte, improvement suggest kar sakte hain ya ATS se aur data maang sakte hain. | Threshold tak interviewer ko le jaana pada. Yeh khud bolo. |
| Pehle hafte customer se kya maangoge? ATS ka access? | Pehle ATS read access likha tha. Challenge hone par kaha ki first version pichhle teen quarters ke export se banega. | Pushback ke baad theek kiya. Agli baar export se shuru karo. |
| Talent acquisition head ka 30 minute weekly review kyun? | Kaha ki leader har hafte dekhega kya sudhar raha aur kya peeche hai. | Interviewer ne dikhaya ki weekly ratio galat tasveer deta hai. |
| 60 din ka outcome window kyun? Leader ko pehle din kya dikhega? | Offer ko judge karne se pehle 60 din ka window diya, phir saaf kiya ki yeh cohort outcome ke liye hai, candidate ke liye nahi. | Reporting window aur visibility mila di. Leader ko pehle din se live pipeline chahiye. |
| Open positions aur chal rahe offers ke baare mein leader ko kya pata chalna chahiye? | Openings se zyada active offers rakhne wali baat socha hi nahi tha. | Khud maana ki yeh case socha nahi tha. Case round se pehle domain ratio seekh lo. |
| System kaise banaoge? | Row-level security ke saath bronze, silver, gold layers, FastAPI, Postgres, tenant aur offer wali offer table, aur alag status-history table. Pilot Excel se, agents baad mein. | Call ka sabse majboot jawab. Batao do hafte mein kaunsa hissa jayega. |
| Baad ke features ko woh data chahiye jo jama nahi kiya. Shuru mein kya karoge? | Current data se scripts chalakar history nikaalne ka idea diya, phir maana ki data model pehle banana chahiye. | Jo record hi nahi hua, woh script se wapas nahi banta. |
| Leader saade English mein sawal likhta hai. System sahi data kaise chunega? | Kaha ki agent sawal ko SQL banayega, Postgres par tool call aur agents aur tables ki registry ke saath. Pehle banaya nahi tha. | Yeh pattern interviewer ne sikhaya. Achhe se seekhne layak hai. |
| Numbers ke aage AI kahan value deta hai? | Hiring knowledge base par RAG aur market data lene wali agentic layer ka zikr kiya. | Har layer kya nahi karegi yeh bolo, jaise ratio model kabhi nahi nikaalega. |
| Chaar decline reasons dikhte hain. Naye tenant ko do aur chahiye. Har baar code badle bina kaise jodoge? | Kaha ki schema change nahi hona chahiye. Reasons alag table mein, label karo, aur reason na mile toh free text rakho. | Direction sahi thi. Testing aur config ka dev se production raasta jodo. |
| Humse koi sawal? | Poocha ki pehle 90 din kaise honge aur roz ke kaam mein AI kahan hai. | Sawal achhe the. Interviewers ne kaha lagbhag ek hafte mein batayenge. |
