# AI Product Management Interview (Hinglish): Quick Guide

Poori explanation: [hinglish long](../long/2026-10-16-ai-product-manager-hinglish-long.md) | English: [quick](../../2026-10-16-ai-product-manager/quick/2026-10-16-ai-product-manager-quick.md)

Tags: product-management, ai-llm-agents

## Main question
1. AI summarization feature ke peeche ke product decisions samjhao.
2. Case solve karo: roz 40 slots wali clinic lagbhag 25% no-shows mein khoti hai. Ops WhatsApp chatbot chahta hai. Tum kya karoge?

## Product case pattern (har baar use karo)
**Clarify, quantify, wajah dhoondho, goal, options, chuno, naapo.**

## Intro (60 second)
Present (role), Proof (number ke saath ek result), Pivot (yeh role kyun).

## "X kyun banaya?"
**Problem, Evidence, Options, Decision, Result.**
- Problem: sessions 20 se 25 minute lete the (information overload).
- Options: single prompt, phir filtering, phir multi-agent.
- Ek cheez batao jo NAHI banayi.

## "Ship karne ke liye kaafi achha?"
- Threshold wala scoring step (80% se neeche mat dikhao).
- Naapo: faithfulness, coverage, latency, user feedback, hallucination rate.
- Ship: internal, chhota beta, sabko, off switch ke saath.

## "Eval system nahi?"
Maan lo. Phir plan do:
1. Golden set (100 se 200 cases).
2. Automated faithfulness + coverage checks.
3. Weekly human sample.
4. Ship se pehle regression gate.
5. Production feedback monitoring.

## User discovery (door ke users)
- Har hafte 3 se 5 interviews, unke time zone mein.
- Analytics, tickets, session recordings.
- Sales aur support sync.
- Beta group.
- "Regular rhythm" bolo, "ad hoc" nahi.

## Clinic case
- **Numbers:** 40 slots x 25% = **har clinic par roz 10 khali slots**.
- **Poochhne ke sawal:**
  - Sab clinics mein same loss, ya outliers?
  - No-show vs late cancel? Kaun se din?
  - Booking journey aur drop-off? Payment step?
  - Current reminders? Cancelled slot ka kya hota hai?
  - Operational wajahen (wait time, doori, price)?
- **Non-product wajahen:** lambe wait, treatment ki value nahi, pahunchna mushkil, cancel policy saaf nahi, front desk busy.
- **Problem:** ~25% slots lost.
- **Objective:** 3 mahine mein 25% se 12%.
- **Metrics:** no-show rate, slot fill rate, revenue per slot, confirmation rate.
- **Guardrails:** booking conversion, patient satisfaction.

## RICE se prioritize
RICE = (Reach x Impact x Confidence) / Effort.

| Feature | Verdict |
|---|---|
| 1. Two-way WhatsApp reminder | **Chuno** (sasta, proven) |
| 2. Waitlist backfill | **Chuno** (cancel ko revenue banata hai) |
| 3. Risk score | Baad mein (data chahiye) |
| 4. Deposit | Savdhani (bookings kam kar sakta hai), sirf high-risk ke liye try |
| 5. Dashboard | Hata do (dikhata hai, theek nahi karta) |

Plan: 3 clinics mein 4-hafte ka pilot vs 3 control clinics.

## Alternative nazariya
- Sirf dashboard bekaar.
- Risk score + waitlist backfill: aksar cancel karne walon ko flag karo, unke slots pehle refill.
- Deposit sirf high-risk patients ke liye.
- Phases: reminders, phir backfill, phir risk score.

## Mistakes jo avoid karni hain
- Wajah se pehle chatbot par kood jaana.
- Numbers galat padhna (40 slots EK clinic mein).
- Plan ki jagah "hum lean hain".
- Scores ke bina framework ka naam.
- Success ya guardrail metric nahi.

## Candidate ne kya kaha (call se) aur farq

| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| CQ 1 | Usne kaha ki woh chhe saal se tech aur product mein hai, zyadatar early startups mein, 0 se 1 ka safar dekha, kabhi bade company mein nahi raha, end-to-end ownership li, aur abhi sentiment-analysis product par "lead" hai. Role ko ek jagah "lead product manager" bhi bola, jabki asal mein woh lead engineer hai jo product ka kaam bhi karta hai. | Role ko jaisa hai waisa batao (lead engineer jo product kaam bhi karta hai). Role ko badha kar bolna baad mein pakda ja sakta hai. Intro ko 30 second aur ek metric tak rakho. |
| CQ 2 | Usne bataya ki users ka research session har stock par 20 se 25 minute leta tha (analytics se), isliye summarization engine banaya. Pehle ek chhota summarizer tha jo saare documents nahi sambhal paya aur slow tha, phir LangChain aur LangGraph par multi-agent system banaya: ek filter agent (data quality DQ se), summarizer workers (har worker 10 documents, sasta model), validator agent, scoring agent (alerts ke saath match), phir report email. Run mein 1 se 4 minute lagte hain, isliye BullMQ queue aur Redis cache jode. | Technical detail achhi thi. Jo interviewer ne poochha tha wo missing tha: **kaun se simpler options socha aur kyun chhode**, aur **kya nahi banaya**. Product-sawal mein trade-off aur "kya chhoda" bolna zaroori hai. |
| CQ 3 | Usne kaha ki scoring agent ka threshold hai: score 80% se kam ho to woh data report mein nahi jaata, kyunki hallucination se poori team ko nuksan ho sakta hai. Naapa: text summary, deterministic data (social buzz, social sentiment, data quality), aur DQ se sources (Reddit, news) ki priority. | Quality gate achha tha, lekin **asli users ne kaun si failures dekhi** yeh nahi bataya. Ek concrete failure aur uska fix jodo. |
| CQ 4 | Interviewer ne poochha ki kya production mein koi eval system hai. Usne seedha kaha "nahi", team lean hai isliye sab nahi kar paaye. | Honest jawab sahi tha, lekin ek **eval plan** bhi do (chhota test set, spot checks, kab banayenge). Sirf "lean team" kehna kamzor lagta hai. |
| CQ 5 | Usne kaha ki discovery user interviews (kuch individual aur enterprise clients), tickets, analytics (PostHog aur Amplitude), observability (Grafana) aur founders aur sales team ke feedback se hoti hai. | Tools ki list di lekin **India se US retail traders tak kaise pahunche, kitni baar baat ki, kya poochha** yeh nahi bataya. Ek concrete discovery ka example do. |
| CQ 6 | Usne seedha pooch liya ki mamla 40 clinics mein sab mein hai ya kuch mein. Phir funnel (booking ke baad ya pehle), paywall ka asar, aur operations ki bottlenecks (wait time) ke baare mein socha. Ek Zomato jaisa example diya. | Sawal achhe the, lekin **numbers se sizing** nahi ki (ek clinic mein roz kitne slots khali, kitna paisa). Pehle numbers nikalo. |
| CQ 7 | Usne pehle pucha ki yeh sab clinics mein hai ya kuch outliers, ek clinic par financial impact kya hai, drop-off funnel mein kahan hota hai (booking se pehle ya baad), aur kya operations mein bottleneck hai. | Discovery sawal sahi disha mein the. **Clinic managers ke skepticism** (woh phone calls pasand karte hain) par kam dhyan gaya. Unse seedha poochho kyun nahi apnayenge. |
| CQ 8 | Usne kaha ki problem product ki na ho to operational ho sakti hai: lamba wait time, therapy smooth nahi, ya franchise model ki dikkat. | Theek, lekin 3 se 4 alag wajahen ginao (reminder nahi, cancellation policy nahi, wait time, no-show ka koi kharcha nahi) aur har ek ko kaise test karoge. |
| CQ 9 | Business objective: weekly drop-off rate mein percentage kami. Problem: 40 clinics mein 20 se 25% revenue ja raha hai. Opportunity: WhatsApp bot se activation point (slot book hona) tez karna aur drop-off kam karna. Opportunity par 30 second soch kar jawab diya. | Objective measurable tha. Opportunity jawab thoda uljha tha; ek saaf sentence mein bolo: "Bina naye patients ke har clinic par roz khali slots wapas lo." |
| CQ 10 | Usne RICE (ya ICE) framework use kiya aur do features chune: pehle WhatsApp one-click confirm ya cancel reminders, phir deposit (cover charge, jo bill mein adjust ho). Dashboard ko chhoda kyunki effort zyada. Auto waitlist ko "good to have" kaha. Numbers nahi gine. "Backfill" ka matlab pehle samajh nahi aaya, poocha. | Framework sahi tha, lekin **numbers ke bina RICE sirf naam** hai. Har feature ko Reach, Impact, Confidence, Effort ka ek chhota score do. Naye shabd ka matlab poochna theek hai. |
| CQ 11 | Interviewer ne apna nazariya diya: no-show risk score plus automatic waitlist backfill sabse bada fayda dega, kyunki same-day cancel par naya patient dhundhna mushkil hai, lekin 2 din pehle cancel ho to bharna aasaan. Deposit se booking girne ka risk. Candidate ne maana ki yeh achha point hai. | Candidate ne baad mein kaha ki product background na hone se kuch point miss hue. Seekh: pehle **timing** (kitni pehle cancel) par sochna, sirf feature gin kar nahi. |
