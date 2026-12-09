# AI-Enabled API Task: Dynamic Ticket Pricing in an Existing Codebase: Long Guide

Interview date: 2026-09-08. A 60-minute **online assessment** in a hosted coding platform for an **insurance-workflow startup** (document automation for insurance agencies). The task: in an **existing Node and Express codebase** (events, venues, sections, orders, tickets, payments), **implement a dynamic pricing API**. The interviewer also **enabled an AI assistant** in the platform. Part 2 (the last 8 minutes) was the candidate's questions about the company's products.

Tags: node-backend-api, python, engineering-practices

Quick version for revision: [2026-09-08-ai-assisted-api-task-dynamic-ticket-pricing-quick.md](../quick/2026-09-08-ai-assisted-api-task-dynamic-ticket-pricing-quick.md)

How to read this guide: each section has **What it really asks** (easy words), **A strong answer**, and **What the candidate did / what to add**.

---

## Words you need

| Word | Easy meaning |
|---|---|
| **Dynamic pricing** | The price changes with demand, timing and quantity |
| **Sell-through** | The share of capacity already sold or held |
| **Demand tier** | A price multiplier chosen by sell-through |
| **Urgency multiplier** | A price multiplier chosen by how close the event date is |
| **Bulk discount** | A discount when the buyer takes many tickets |
| **Soft delete** | A record is marked deleted but kept |
| **Route order** | Express matches routes in the order they are registered |
| **Integration test** | A test that calls the real HTTP routes |
| **Spec-driven** | Write a clear spec first, then build or let an AI build from it |

---

## Part 1: Reading the task and the codebase

### The task (summarized)

- **Existing project** with auth routes, venues, events, orders, refunds, a data model (user, venue, event, section, order, ticket, payment) and **many integration tests**. Some routes and services are **marked "not implemented"**.
- **Build a demand-based pricing endpoint** (for example `GET` dynamic pricing for an event section):
  - **Demand-based:** as more seats in a section sell, the **price rises**.
  - **Urgency-based:** the **closer the event date**, the higher the price.
  - **Bulk discount** for larger quantities.
  - A **detailed response**: pricing tiers, calculation breakdown (unit price, subtotal, fees, discount, total).
  - **Validation and errors:** missing section ID gives **400**, event not found gives **404**, section not in that event gives **404**, invalid quantity gives **400**.
- **Hints in the repository:** a helper script folder, API documentation, **a pricing service that already has helper functions** (pricing tier, refund tier, dynamic pricing tier, order total, processing fee), and **tests that describe the expected behavior**.

### How the candidate began

He read the requirements, the architecture notes and the **list of implemented and missing routes**, then **ran the tests** to see failures (for example "returns 400, section is missing"). The interviewer coached: **"Do not start from the tests. Start from the feature requirements, as you would at work. The tests should pass as a result."** A good lesson.

---

## Part 2: How to approach it (a strong method)

1. **Read the spec and the existing code first.** Find what is **already implemented** (models, helper functions, auth, services) and what is **missing**. Do not rewrite helpers that exist.
2. **List the behavior** as a table: inputs, outputs, errors. Include **validation order**.
3. **Plan before coding** (or use the AI to draft a plan and ask you questions, then write a short spec file).
4. **Build in thin layers:** route, then controller, then service, then pricing calculation. After each, run the related tests.
5. **Use tests as a check**, not a guide.
6. **Review everything the AI writes**, and run the full test suite at the end.

### Validation order (very common point)

```text
1. Authenticate the request                         -> 401 if missing
2. Validate required inputs (sectionId, quantity)   -> 400 if missing or invalid
3. Load the event (not soft-deleted)                -> 404 "event not found"
4. Load the section scoped to that event            -> 404 "section not found"
5. Compute availability and price                   -> 200
```

**Why this order:** cheap checks first, and **404 means the resource does not exist** while **400 means the request is malformed**. The candidate's early failures were exactly about **where 400 versus 404 comes from** (the first event check returned 400 instead of 404).

### Route order trap (the candidate noticed the hint)

In Express, a route like `/events/:id` **matches `/events/upcoming` or `/events/schedule`** if it is registered **before** the static route. **Register static routes before parameterized ones**, or the wrong handler runs.

---

## Part 3: A pricing design that fits the spec

All money in **integer cents** (never floating point). Round **once**, at defined points.

```js
function priceQuote({ basePriceCents, capacity, sold, held, eventDate, now, quantity }) {
  if (!Number.isInteger(quantity) || quantity < 1) throw new AppError(400, "Invalid quantity");

  const sellThrough = (sold + held) / capacity;                 // demand signal
  const demandMultiplier =
    sellThrough >= 0.90 ? 1.50 :
    sellThrough >= 0.75 ? 1.30 :
    sellThrough >= 0.50 ? 1.15 : 1.00;

  const daysLeft = Math.ceil((eventDate - now) / 86_400_000);   // urgency signal
  const urgencyMultiplier =
    daysLeft <= 1  ? 1.40 :
    daysLeft <= 7  ? 1.20 :
    daysLeft <= 14 ? 1.10 : 1.00;

  const unit = Math.round(basePriceCents * demandMultiplier * urgencyMultiplier);

  const discountRate = quantity >= 10 ? 0.10 : quantity >= 5 ? 0.05 : 0;
  const subtotal = unit * quantity;
  const discount = Math.round(subtotal * discountRate);
  const fees = Math.round((subtotal - discount) * SERVICE_FEE_RATE);
  const available = capacity - sold - held;
  if (quantity > available) throw new AppError(409, "Not enough seats");

  return { unit, demandMultiplier, urgencyMultiplier, quantity,
           subtotal, discount, fees, total: subtotal - discount + fees,
           availableSeats: available, sellThrough };
}
```

**The thresholds above are examples; use the numbers in the task's spec.** What matters:
- **Pure function** for the math (easy to test with many cases), with the controller doing validation and the service doing lookups.
- **Inputs from the database**: sold and held counts come from **ticket statuses** (available, held, sold); **ignore soft-deleted** sections and events and **scope the section to the event**.
- **Response shape** includes the **breakdown** so the client can show why the price is what it is.
- **Edge cases:** capacity zero, sold above capacity (data error), event in the past (reject or base price), quantity above availability, **held tickets** that may expire.

### Testing it

- **Unit tests** for `priceQuote` (boundaries at 50, 75 and 90 percent, urgency at 1, 7 and 14 days, bulk at 4, 5 and 10).
- **Integration tests** for the route: 401, 400 (missing section, bad quantity), 404 (event, section), 200 with the expected breakdown.
- **Property check:** price never decreases when sold count increases (with everything else equal).

---

## Part 4: Working with the AI assistant (what the interviewer cared about)

The platform enabled an assistant, and **using it was allowed**. The candidate's flow: **inspect first, then plan and ask the AI to write specs** (asking clarifying questions about where urgency tiers live, how to treat invalid quantity, whether the route needs auth), **save the plan to a file**, **implement**, **run the tests**, **review what changed**. The AI asked sensible questions (where should the new table live, how should an invalid quantity be handled, how should the controller surface errors), and the candidate **reviewed the result file by file** ("section lookup with soft delete and event scoping", "availability and sell-through", "fee breakdown", "controller validation").

**Good habits to copy:**
- **Give the AI the context:** the spec, the route and service files, the helper functions to reuse.
- **Ask it to plan and to ask questions first.**
- **Reuse existing helpers** (the candidate noticed most helpers already existed and only a few were new).
- **Run the tests after each change** and read the diff.
- **Explain the code** to the interviewer in your own words.

**What to avoid:** pasting the failing test and accepting any change that turns it green; letting the AI duplicate helpers that exist; skipping the review.

The candidate ran out of time (over by a few minutes), but **all tests passed**. The interviewer said they were **still deciding how to evaluate AI use**, because **manual coding had not worked well as a signal**. **Expect companies to be unsure; show your process clearly.**

---

## Part 5: The candidate's questions and what he learned about the company

Good questions asked: **what the company builds, whether it is B2B or B2C, the tech stack, how workflows run (cron jobs or durable workflows), whether they use Kafka or a workflow engine**, and **how AI fits the roadmap**. The answers: a **B2B insurance-operations platform**; a **back end in Go**, a **Next.js front end**, **some Python services**, **queue service (not Kafka)**; the current system **logs into carrier portals on a schedule, downloads documents and triggers workflows per agency**; the new project is to make this **fully automated with agent systems**; **hard problems: understanding exact customer requirements, scaling fast, support load, and making many products feel like one cohesive platform**.

**Add one more question:** "How do you evaluate agent reliability on documents, and what does a human review step look like?"

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| Started from failing tests | Start from the requirements, let tests confirm |
| Validation order wrong (400 vs 404) | Use the five-step order above |
| Time ran out | Plan for 10 minutes, build in layers, run tests often |
| Looked for existing helpers late | Search the service and helper folders first |
| Money math | Integer cents, round at defined points |
| Not sure how AI use is scored | Narrate your plan, your review and your checks |

## Common mistakes

- Floating-point money.
- Route order: `/:id` before static routes.
- Looking up a section without scoping it to the event.
- Ignoring soft-deleted records.
- Counting only sold tickets and forgetting held ones.
- Rewriting helpers that already exist.
- Accepting AI output without running the full suite.

## Practice questions (cover the answers, say them aloud)

1. You get a codebase and a feature spec. What are your first five steps?
2. Order the validation checks and give each status code.
3. Why is `/events/:id` before `/events/upcoming` a bug?
4. Design demand and urgency multipliers. Where do the numbers come from?
5. Why integer cents?
6. How do you count availability when tickets can be held?
7. What tests prove the price never falls as sales grow?
8. How do you brief an AI assistant for this task?
9. How do you review AI-written code under time pressure?
10. What do you ask a startup about their workflow system?
