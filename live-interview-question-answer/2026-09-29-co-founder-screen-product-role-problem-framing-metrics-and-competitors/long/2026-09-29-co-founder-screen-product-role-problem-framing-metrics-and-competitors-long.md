# Co-Founder Screen for a Founding Product Role: Problem Framing, Accuracy Claims and Competitors: Long Guide

Interview date: 2026-09-29. A **15-minute first conversation** with a **co-founder** of an early-stage startup building **long-running autonomous agents** for a **regulated profession** (the legal industry). The role: a **founding product person** who is a builder: talks to customers, studies how they work, reads support conversations, learns what competitors do well, and runs feedback loops. The job description stressed **"a builder first, high taste, low tolerance for confusing product experiences"**, and listed who the role is **not** for (people whose strength is writing requirement documents, managing a backlog or running ceremonies). The call **ended early**: the co-founder said they were looking for someone with more direct product-management experience. This guide turns the questions that sank the call into a plan you can use.

Tags: product-management, behavioral-hr

Quick version for revision: [2026-09-29-co-founder-screen-product-role-problem-framing-metrics-and-competitors-quick.md](../quick/2026-09-29-co-founder-screen-product-role-problem-framing-metrics-and-competitors-quick.md)

How to read this guide: each section has **What it really asks** (easy words), **A strong answer**, and **What the candidate did / what to add**.

---

## Words you need

| Word | Easy meaning |
|---|---|
| **Problem statement** | One or two sentences: who has what problem, how bad, and how you know |
| **Job to be done** | The real task the user is trying to finish |
| **Accuracy / hit rate** | How often a prediction or alert turned out right |
| **Precision / recall** | Of alerts raised, how many were right / of real events, how many were caught |
| **Back-test** | Run the method on past data to see how it would have done |
| **Out-of-sample** | Data the method did not see while it was tuned |
| **Baseline** | The simple alternative you must beat |
| **Positioning** | Who the product is for, against which alternatives, and why it is better |
| **Advisory vs execution** | Giving guidance vs placing trades for the user |

---

## Part 1: "What problem did you solve in the last year or two?"

### What it really asks

"Can you describe a problem from **discovery to delivery** in terms a stranger understands?" The co-founder said it directly: "**what was the problem statement you faced?**" and "**I really did not get the problem.**"

### What the candidate said

He first described the **company** ("a sentiment platform, zero to a thousand users, 150 enterprise clients"). The interviewer cut in: that is the company, not a **problem**. He then described an **alerting system** and said investors had **too much data** and research took **20 to 25 minutes** per stock. The interviewer still did not see the problem, because it sounded like "we tell people which stock to buy".

### A strong answer (a fill-in-the-blanks frame)

> "**[Type of user]** had to **[do this job]**, and it cost them **[time, money or errors]** because **[cause]**. I found this by **[interviews, support tickets, usage data]**. I proposed **[solution]** and we measured **[metric before] to [metric after]**. The result was **[outcome]**, and I learned **[lesson]**."

**Applied to the alerting story:**

> "Active traders were spending **20 to 25 minutes per stock** reading many dashboards before they could decide whether a stock deserved attention. In client calls I heard that the **morning routine** was the pain. We built **ranked alerts** with the **reason** for each, so a trader reads **a short list in the morning** and opens details only for the few that matter. We tracked **time to first decision**, **alert click-through**, and **repeat weekly use**. Research time per stock fell to about **X minutes** and weekly use rose by **Y percent**."

Notice: **user, job, cost, evidence, solution, metric, result.** No platform description.

---

## Part 2: "What does 95 percent accuracy mean?"

### What it really asks

"Do you understand **what you are measuring**? A vague accuracy number in finance is a red flag."

### What the candidate said

The alerts depend on **three factors** (social buzz, sentiment, price), combined with **default weights**; "**95 percent of the time it was correct** over a month". The interviewer pushed: "**if it were that good, you would be the best trading company in the world.**" The candidate answered that the company is an **advisory SaaS** product and **trading adds compliance burden**.

### A strong answer

1. **Define the claim:** "Of all alerts we raised in the test window, **95 percent matched the stated outcome**, for example **the stock moved in the alert direction within N days**."
2. **State the window and size:** "Over **one month**, across **N alerts**." One month is **short**; say so.
3. **Name the baseline:** "A random or momentum-only rule gets **X percent**; we beat it by **Y points**."
4. **Show the weak spots:** **precision and recall** (an alert system that raises only the obvious ones can be "accurate" and useless), **drawdowns**, and **different market conditions**.
5. **Use back-tests carefully:** use **out-of-sample** data, no **look-ahead** (using future information), and no tuning to the test set.
6. **Be modest:** "This is a **decision aid**, not a guarantee. We are not a trading firm because **advice and execution have different risks and regulation**, and our value is **saving research time and giving reasons**."

**Rule:** in a regulated or financial product, **never present an unmeasured number as a feature**. Interviewers use that number to test your thinking.

---

## Part 3: "Who are your competitors? Are you a product manager or an engineer?"

### What it really asks

"Do you **know the market** you are building in, and **how do you describe your own role**?"

### What happened

The candidate could not name direct competitors in the US market (he mentioned large banks' in-house tools and said the space is crowded). The interviewer asked about **competitor analysis**, then asked: "**are you a product manager or an engineer?**" The reply "**both**" opened a line of questions about what product management is. The co-founder said his own approach is to **find the most meaningful problem you can solve in the most immediate way**, learn from **the best companies in the market**, see **what users are most happy with** and **what they lack**, and then build. He ended the call gently.

### A strong answer: competitors

Prepare a **one-page map before any product call**:

| Question | Example answer shape |
|---|---|
| Who else solves this job? | 3 direct tools, 2 substitutes (spreadsheets, manual research), 1 "do nothing" |
| What do users like about them? | "Fast charts, broad coverage" |
| Where do they fall short? | "No reasons, no personal weighting, expensive" |
| What is our edge? | "Reasons with citations, adjustable weights, daily brief" |
| What is our risk? | "Big players can copy; data cost" |

If you truly do not know the competitors, **say so and show method**: "I would list the **tools my users already use**, read **their reviews**, and **talk to five users** about what they would switch for." That answer shows a product mind. **Do not** say "we have no competitor" or "we are our own competitor".

### A strong answer: "PM or engineer?"

**Describe your role as it was.** Example: "I am an **engineer who owned product decisions** in a small team: I ran **client calls**, wrote **specs**, **prioritized** the roadmap with the founders, and **shipped** it. I have **not held a formal product manager title**. For this role, the **builder** part is my strength and I am **actively building the discovery habit** (user interviews, competitor teardown)." This is **honest and strong**. The reverse (claiming a title or years that your answers cannot support) is **found out within minutes** by a product co-founder and **costs more than the gap itself**.

---

## Part 4: What the job description told you (and how to use it)

The posting was **clear**: it described a **builder**, an **opinionated person with high taste**, someone who will **speak to customers, read support conversations, study competitors, build feedback loops**, and it listed **anti-profiles**. A clear posting is **a free interview guide**:

1. **Turn every line into a question** you may be asked ("how do you run discovery?").
2. **Match each to one story** with a metric.
3. **Spend the evening before the call using the product** (here, a product launched the day before) and **write three observations and one suggestion**.
4. **Check the company's work style** (in person, long hours, weekends) and **decide honestly** whether it suits you before you spend their time.

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| Described the company, not the problem | Use the fill-in-the-blanks frame |
| "95 percent accuracy" undefined | Define the outcome, window, baseline, sample size and limits |
| No competitors named | One-page market map before every call |
| "Both" as an answer to PM or engineer | State your real role and the gap, with a plan |
| JD read just before the call | Read it a day earlier; map lines to stories |
| Short call, no recovery | Ask a closing question: "What would a strong candidate show you?" |

## Common mistakes

- Starting with the company instead of the problem.
- Quoting accuracy with no definition.
- Claiming a title or years you cannot support in detail.
- Saying "no competitors".
- Not using the product before the call.
- Defending instead of asking a question when challenged.

## Practice questions (cover the answers, say them aloud)

1. Tell one problem story in the fill-in-the-blanks frame.
2. What exactly does "95 percent" mean in your product?
3. Why are you not a trading company?
4. Name three competitors and one thing users like about each.
5. What do users lack that you can offer?
6. Are you a product manager or an engineer? Answer in two honest sentences.
7. How do you run discovery with five users in a week?
8. What do you measure after you ship a feature?
9. What would you say to "I did not understand the problem"?
10. What would you ask the co-founder at the end?
