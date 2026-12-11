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
