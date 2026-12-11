# CTO Screening (Hinglish): AI Projects, Data Quality, Client Escalation aur AI Era Mein Senior Engineer Ka Role: Quick Guide

Interview date: 2026-08-31. Tez revision. Poori explanation: [hinglish long](../long/2026-08-31-cto-screen-ai-projects-incident-lessons-and-senior-role-in-ai-era-hinglish-long.md) | English: [quick](../../2026-08-31-cto-screen-ai-projects-incident-lessons-and-senior-role-in-ai-era/quick/2026-08-31-cto-screen-ai-projects-incident-lessons-and-senior-role-in-ai-era-quick.md)

Tags: engineering-leadership, ai-llm-agents, behavioral-hr

## Main question
"Jab AI code likhta hai aur AI wale juniors itna output dete hain to senior engineer kyun hire karein?"

**Ek line mein jawab:** senior **kya banana hai tay karta hai (spec)**, **guardrails (tests, CI, human review, rollback)** lagata hai, **ulatne mushkil architecture** own karta hai, **AI, team aur stakeholders ke beech communicate** karta hai, **risk** judge karta hai, aur **doosron ko grow** karta hai.

## Cross questions, point to point

| # | Sawal | Chhota jawab |
|---|---|---|
| 1 | Kya banaya? | Data team ki pipeline ke upar dashboards, white-label products, APIs. Precise raho |
| 2 | Agent data ki authenticity? | Har field par citation, pehle official sources, quote check, schema validation, cross-check, correction path |
| 3 | Conversational AI use case? | Insurance chatbot: intent, details, API comparison, chat mein payment tokens. Human fallback, confirmations, PII masking jodo |
| 4 | Pipeline data quality? | Trust ke hisaab se source weights, user-adjustable. Plus anomaly aur freshness checks |
| 5 | Change safety? | Tests, purana data replay, feature flags, staged rollout, rollback, business-metric alerts |
| 6 | Escalation bug? | Chhote counts par percent change. Fix: minimum volume, history se normalize |
| 7 | Client ne kyun pakda? | Own karo. Replay, canary, alert-rate monitor, naye stock ki checklist |
| 8 | AI era mein senior ka role? | Spec, guardrails, architecture, communication, risk judgment, mentoring |
| 9 | QA role nahi? | Har pull request preview environment par doosre insaan se tested |
| 10 | Poochhne ke sawal? | Sabse badi challenge, 90-din success, on-call, priority rules |

## Kya galat gaya
- Data quality ka jawab diya lekin change safety ka nahi.
- "QA nahi" ko wajah banaya.
- Senior-role answer mein numbers nahi.
- 90-din success ke baare mein nahi poochha.

## 10 second mein words
- **Citation:** source se jura claim.
- **Normalization:** numbers ko ek scale par rakhna.
- **Canary:** naya rule purane ke saath chupchaap chalana.
- **Guardrail:** kharab badlav rokne wala check.
- **POC:** idea ka tez proof.

## Zor se bolne ke rules
1. Symptom, cause, fix, prevention.
2. Har AI claim ka source.
3. Percent change ko volume floor chahiye.
4. Code sasta ho to review zyada matter karta hai.
5. Har story mein numbers.
6. 90 din ke baare mein hamesha poochho.

## Mistakes jo avoid karni hain
- Fix ke bina "model ne hallucinate kiya".
- Chhote counts par percent change.
- AI review human review ki jagah.
- Staged rollout nahi.
- End mein koi sawal nahi.


## Candidate ne kya kaha (call se) aur farq
| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| 1. Kya banaya? | Ingestion se sentiment DB aur UI tak bataya, par data team vs apna hissa alag nahi kiya | Data team (pipelines) vs platform team (dashboards, white-label, APIs) saaf bolo |
| 2. Agent data ki authenticity? | Bina source data aane par har field mein source citation label karna shuru kiya | Quote verification, official source priority, Pydantic validation aur PR correction path jodo |
| 3. Conversational AI use case? | Insurance chatbot POC: intent, backend plan comparison aur chat mein payment tokens | Irreversible step se pehle confirmation, human fallback, PII masking aur tests jodo |
| 4. Pipeline data quality? | Source reputation weights (user-adjustable) aur per-source workers bataye | Data quality ke saath anomaly checks aur freshness alerts bhi jodo |
| 5. Change safety? | Data quality ka jawab diya, change safety processes nahi bataye | Replay tests, contract tests, feature flags, staged rollout aur rollback jodo |
| 6. Escalation bug? | Low-volume stocks par percent-change noise aur minimum volume/normalization fix bataya | Symptom -> cause -> fix -> prevention structure mein aur crisp bolo |
| 7. Client ne kyun pakda? | Bola data issue tha (functional nahi) aur 30->70 stocks par test nahi hua; dummy dataset suggest kiya | Ownership lo aur historical replay, canary, alert-rate spike monitor jodo |
| 8. AI era mein senior ka role? | "Zoom out", spec-driven ("grill me"), CI/lint guardrails aur finance mein AI par caution bataya | Before/after numbers (review time, escaped bugs) aur mentoring ek line mein jodo |
| 9. QA role nahi? | Bataya ki har PR preview environment par doosre insaan se test hoti hai | Achha review culture dikha; automated regression suite aur canary bhi jodo |
| 10. Poochhne ke sawal? | Team ki sabse badi challenge aur role ke baare mein poochha | 90-din success metrics, on-call aur short-vs-long term priorities bhi poochho |
