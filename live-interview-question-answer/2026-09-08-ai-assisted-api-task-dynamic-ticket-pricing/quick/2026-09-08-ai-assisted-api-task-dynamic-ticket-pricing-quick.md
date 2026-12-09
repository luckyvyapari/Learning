# AI-Enabled API Task: Dynamic Ticket Pricing in an Existing Codebase: Quick Guide

Interview date: 2026-09-08. Fast revision. Full explanation and code: [2026-09-08-ai-assisted-api-task-dynamic-ticket-pricing-long.md](../long/2026-09-08-ai-assisted-api-task-dynamic-ticket-pricing-long.md).

Tags: node-backend-api, python, engineering-practices

## Main question
In an existing Express codebase with tests, build a **dynamic pricing endpoint**: demand-based, urgency-based, bulk discount, full breakdown, correct errors.

**Answer in one line:** **read the spec and the code, reuse helpers, plan first, validate in order, compute money in integer cents, build in layers, run tests after each layer, review every AI change.**

## Validation order
Authenticate (401), required inputs and quantity (400), event not found (404), section not in that event (404), compute (200). Quantity above availability gives 409.

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | Start from tests or spec? | Spec first. Tests confirm |
| 2 | 400 vs 404? | 400 malformed request. 404 resource missing |
| 3 | Route order trap? | `/events/:id` before `/events/upcoming` swallows it. Static routes first |
| 4 | Demand pricing? | Multiplier from sell-through (sold plus held over capacity) |
| 5 | Urgency pricing? | Multiplier by days to the event |
| 6 | Bulk discount? | Rate by quantity band, applied to subtotal |
| 7 | Money handling? | Integer cents, round at defined points |
| 8 | Availability? | Capacity minus sold minus held. Ignore soft-deleted records |
| 9 | Use of AI here? | Plan, ask questions, save a spec, implement, run tests, review the diff |
| 10 | What to test? | Boundaries at tier edges, 401, 400, 404, 200 breakdown, price never falls as sales rise |

## What went wrong
- Started by chasing failing tests.
- 400 returned where 404 was expected.
- Went a few minutes over time.
- Helpers existed but were found late.

## Words in 10 seconds
- **Sell-through:** share of seats taken.
- **Soft delete:** marked deleted, kept.
- **Scoped lookup:** section within this event.
- **Integration test:** calls real routes.
- **Spec-driven:** spec first, then build.

## Say-it-aloud rules
1. Requirements before tests.
2. Search for existing helpers first.
3. Cheap checks first, then lookups.
4. Cents, not floats.
5. Run tests after each layer.
6. Explain the AI's code in your words.

## Mistakes to avoid
- Floating-point money.
- Unscoped section lookup.
- Forgetting held tickets.
- Duplicate helpers.
- Green tests accepted blindly.
