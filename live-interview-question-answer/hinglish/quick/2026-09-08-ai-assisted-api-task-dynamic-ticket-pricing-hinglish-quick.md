# AI-Enabled API Task (Hinglish): Maujooda Codebase Mein Dynamic Ticket Pricing: Quick Guide

Interview date: 2026-09-08. Tez revision. Poori explanation aur code: [hinglish long](../long/2026-09-08-ai-assisted-api-task-dynamic-ticket-pricing-hinglish-long.md) | English: [quick](../../2026-09-08-ai-assisted-api-task-dynamic-ticket-pricing/quick/2026-09-08-ai-assisted-api-task-dynamic-ticket-pricing-quick.md)

Tags: node-backend-api, python, engineering-practices

## Main question
Tests wale maujooda Express codebase mein **dynamic pricing endpoint** banao: demand-based, urgency-based, bulk discount, poora breakdown, sahi errors.

**Ek line mein jawab:** **spec aur code padho, helpers reuse karo, pehle plan, order mein validate, paisa integer cents mein, layers mein build, har layer ke baad tests, AI ka har badlav review.**

## Validation order
Authenticate (401), required inputs aur quantity (400), event nahi mila (404), section us event ka nahi (404), compute (200). Availability se zyada quantity par 409.

## Cross questions, point to point

| # | Sawal | Chhota jawab |
|---|---|---|
| 1 | Tests se shuru ya spec se? | Pehle spec. Tests confirm karte hain |
| 2 | 400 vs 404? | 400 kharab request. 404 resource missing |
| 3 | Route order trap? | `/events/:id` ka `/events/upcoming` se pehle hona use nigal jaata hai. Static routes pehle |
| 4 | Demand pricing? | Sell-through (sold plus held guna capacity) se multiplier |
| 5 | Urgency pricing? | Event tak ke dino se multiplier |
| 6 | Bulk discount? | Quantity band se rate, subtotal par |
| 7 | Money handling? | Integer cents, tay jagahon par round |
| 8 | Availability? | Capacity minus sold minus held. Soft-deleted records ignore |
| 9 | Yahan AI use? | Plan, sawal, spec save, implement, tests, diff review |
| 10 | Kya test karein? | Tier edges par boundaries, 401, 400, 404, 200 breakdown, sales badhne par price kabhi nahi girta |

## Kya galat gaya
- Failing tests ke peeche bhaage.
- Jahan 404 chahiye tha wahan 400.
- Kuch minute time se upar.
- Helpers the lekin der se mile.

## 10 second mein words
- **Sell-through:** bhari hui seats ka hissa.
- **Soft delete:** deleted mark, rakha hua.
- **Scoped lookup:** is event ke andar ka section.
- **Integration test:** asli routes call karta hai.
- **Spec-driven:** pehle spec, phir build.

## Zor se bolne ke rules
1. Tests se pehle requirements.
2. Pehle maujooda helpers dhoondho.
3. Pehle sasti checks, phir lookups.
4. Cents, floats nahi.
5. Har layer ke baad tests.
6. AI ke code ko apne words mein samjhao.

## Mistakes jo avoid karni hain
- Floating-point money.
- Unscoped section lookup.
- Held tickets bhool jaana.
- Duplicate helpers.
- Green tests ko aankh band karke maan lena.


## Candidate ne kya kaha (call se) aur farq
| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| 1. Tests se shuru ya spec se? | Tests chalakar failing cases (400 section missing) se shuru kiya | Interviewer ne toka: pehle feature requirements/spec padho, tests baad mein |
| 2. 400 vs 404? | Shuru mein 404 ki jagah 400 return ho raha tha | 5-step order: auth (401), inputs (400), event (404), scoped section (404) |
| 3. Route order trap? | Hint dekhkar `/events/schedule` ko `/:id` se pehle rakha | Static routes hamesha parameterized routes se pehle register karo |
| 4. Demand pricing? | Existing `pricingService` helpers aur `sellThrough` reuse kiya | Helpers pehle hi search kar lene chahiye the |
| 5. Urgency pricing? | Event start date ke hisaab se urgency multiplier add kiya | Boundary tests (1, 7, 14 din) aur spec thresholds verify karo |
| 6. Bulk discount? | Quantity ke hisaab se bulk discount aur fee breakdown add kiya | Pure function mein alag rakhkar unit tests likhna |
| 7. Money handling? | Existing `roundMoney` helper reuse kiya | Integer cents aur fixed rounding points par dhyan rakho |
| 8. Availability? | Soft delete aur event scoping ke saath section lookup aur seats check kiye | Capacity 0 aur expired held tickets jaise edge cases check karo |
| 9. Yahan AI use? | AI se plan aur clarifying sawal poochhe, phir file-by-file diff review kiya | Time thoda upar gaya; 10 min plan, layers mein build aur tez review |
| 10. Kya test karein? | Integration tests chalaye aur ant mein sab pass hue | Monotonicity check (sales badhne par price na gire) aur unit tests jodo |
