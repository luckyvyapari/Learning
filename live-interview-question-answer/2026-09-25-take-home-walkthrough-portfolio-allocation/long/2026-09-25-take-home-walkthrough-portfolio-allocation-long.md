# Take-Home Walkthrough: AI-Built Portfolio Allocation App: Long Guide

Interview date: 2026-09-25. A final-round **take-home review** (about 85 minutes, three interviewers). The candidate had built a **wealth-management recommendation app** earlier, mostly with an AI coding tool. In the call they had to **explain the product, trace the code live, debug it, and defend a design they did not fully understand**. It is a good lesson on **owning AI-written code**.

Tags: product-management, ai-llm-agents, python

Quick version for revision: [2026-09-25-take-home-walkthrough-portfolio-allocation-quick.md](../quick/2026-09-25-take-home-walkthrough-portfolio-allocation-quick.md)

How to read this guide: every section has **What it really asks** (easy words), **A strong answer** (technical), and **What the candidate said / what to add**.

---

## The product (what the assignment was)

A user answers a questionnaire. The app gives a **recommended portfolio**: how much in each asset class, and which funds to buy.

| Word | Easy meaning |
|---|---|
| **Wealth management** | Deciding what to do with a large sum of money to meet goals |
| **Risk band** | The investor's style: very conservative, conservative, balanced, growth, aggressive |
| **Asset group** | A big bucket: equity, fixed income, cash, real estate, crypto |
| **Sleeve** | A sub-bucket inside a group (for example "US large-cap" inside equity). Each sleeve has a target weight |
| **Instrument universe** | The list of funds the app is allowed to pick from (here a few hundred, in real life tens of thousands) |
| **ETF** | A fund that holds a basket and follows an index. Bought and sold on an exchange like a share |
| **Constraint / screen** | A rule that removes options (no crypto, religious-compliance screen) |
| **Deterministic** | Same input always gives the same output |
| **Guardrail** | A hard rule that limits what a model can do |
| **Immutable, versioned report** | Once saved, never edited. A new rules version creates a new report |

---

## Part 1: Explain the system to a non-expert

**What it really asks:** "Can you explain what you built so a person who does not know the domain understands it?"

**A strong answer (a clear walkthrough in order):**

1. **Questionnaire:** age, amount, goals, time horizon, risk questions.
2. **Rules engine (no AI):** scores the answers and puts the user in a **risk band**. Pure code, so the result is **repeatable and explainable**.
3. **Optional free text:** the user can describe themselves. An **LLM reads it** and may adjust the band.
4. **Guardrail on the LLM:** it can only move the band **one step toward less risk**. It can never raise risk and can never jump several steps. A text like "I like to gamble" cannot silently push a person to "aggressive".
5. **Groups, then sleeves:** the band gives group weights (for example 58 percent equity), and each group is split into sleeves by a table of weights.
6. **Constraints:** remove instruments the user excluded (crypto, religious screens).
7. **Instrument selection:** for each sleeve, filter candidates, **score and rank** them, pick the top ones, give each a weight.
8. **Clean-up:** drop positions below a **minimum size** (for example 2 percent) and **redistribute** their weight so the total is still 100 percent.
9. **Market data:** pull prices and metrics from a data provider (cached).
10. **Report:** save the result as an **immutable, versioned record** (rules version, inputs, outputs). If the questionnaire or rules change later, old reports stay as they were, and you can **replay and audit** any recommendation.
11. **Tests** around the rules and the guardrail.

**What the candidate said:** this flow, accurately, including the deterministic core, the one-step guardrail and the versioned report. That part was strong.

**Add:** say **why** the core is deterministic: money advice must be **auditable and repeatable**. Use the LLM only for soft input (reading free text), with hard limits.

---

## Part 2: Domain questions (ETFs)

### "What is an ETF? What is inside one?"

**A strong answer:**
- An **ETF (exchange-traded fund)** is a basket of assets (stocks, bonds, gold, sometimes real estate or commodities) that you buy as **one unit**, traded all day on an exchange.
- Most ETFs are **passive**: they **follow an index** and copy its holdings in the same proportions. Inside you find the index's stocks (or bonds), not a manager's picks.
- **Mutual fund vs ETF:**

| | Mutual fund (active) | ETF (usually passive) |
|---|---|---|
| Who decides holdings | A fund manager, who changes them | The index rule |
| Fees | Higher (often 1 to 3 percent a year plus other charges) | Very low (about 0.05 to 0.2 percent a year) |
| Trading | Priced once a day | Priced all day on the exchange |
| Performance | Most active managers fail to beat the index over long periods | Matches the index minus a small fee |

- **Exchange vs index:** an **exchange** is the marketplace where companies are listed. An **index** is a list made by a separate company that groups stocks by a rule (for example the 50 largest by market value). An ETF follows an index. The ETF price is a scaled aggregate of the basket.
- **Index types:** large-cap, mid-cap, small-cap, sector (technology), theme.

**What the candidate said:** "a group of stocks, like SIPs or mutual funds", unsure what is inside, and confused an index with an exchange. The interviewer taught it live. **If you build a product in a domain, learn the 10 core words first.** The interviewer said that curiosity about the domain was missing.

---

## Part 3: Trace the code live (where the candidate struggled)

The interviewer repeated one question for about 30 minutes: **"After the weights are decided (58 percent US equity), how do you pick specific instruments to fill 58 percent?"**

The real answer, step by step, is the one you should be able to give:

1. **Targets per sleeve** come from a constants table (sleeve weights per band).
2. **Resolve sleeves:** apply a **tolerance**. If a sleeve's weight is under a small threshold (for example 2 percent) it is merged down or dropped.
3. **Candidate filter:** for each sleeve, keep instruments that **belong to that sleeve** and **pass the constraints**.
4. **Score each candidate** with a weighted formula over **rank positions** of several metrics: **cost** (lower fee is better), **fund size** (bigger is safer), **tracking quality / fit**, and **volatility** (lower is better for conservative bands). Typical weights such as 0.4, 0.25, and so on, kept in config.
5. **Sort** candidates by score.
6. **Pick top N** per sleeve. Give each an equal or score-based weight, within a **min and max position size** (for example 2 to 12 percent).
7. **Drop sub-scale positions** (below the minimum) and **redistribute** their weight across the kept ones.
8. **Check the sum** is the sleeve target within tolerance, then convert to final holdings and build the report.

**What it really asks (the interviewer's hidden test):** "When you do not know, what do you do?" The interviewers gave hints three times:
- "It is fine to say you need a few seconds."
- "Do not approach this as a developer, **approach it as a debugger**."
- "Add logs and run it."

### Cross Question: "The weights look right, but the chosen instruments are poor for a conservative investor. How do you debug?"

**A strong answer (a debugging recipe you can say aloud):**
1. **Reproduce** with one fixed input (a conservative profile). Save it as a **test fixture**.
2. **Bisect the pipeline.** Check the output of each stage: after band, after group weights, after sleeves, after candidate filter, after scoring, after pick, after redistribution. The first stage with a wrong output holds the bug.
3. **Log or print** the candidate list with each metric and each score. Look for: a metric that is missing or null, a metric that is sorted in the wrong direction ("higher is better" set wrong for volatility), a hard-coded weight in the wrong place, an unrealistic data value from the provider.
4. **Compare with a hand calculation** for three instruments. Does the code give the same score?
5. **Write a failing test** that says "a conservative band must not select instrument X", fix, keep the test.
6. **Fix at the right layer** (data, config weights, or scoring code), not with an `if` for one case.

**What the candidate said:** logs and a debugger, tests for the rank map, and he started to read the scoring code. Right idea. He lost time because he had **never run the code step by step** before the call.

**Prepare this way for any take-home:** run the app with a debugger once, print every stage for one case, and write a **one-page flow with the real numbers** from that run.

---

## Part 4: Defending AI-written code

### Cross Question 1: "Everything was built by AI in one shot. How should developers change their approach?"

**What it really asks:** "Do you stay in control when AI writes the code?"

**The interviewer's key line (worth remembering):** *You never defend a line of code. You defend your **choices, design and algorithms**.* The problem was not code quality. It was that the candidate **did not know which decisions the AI had made** (scoring weights, minimum position, redistribution rule, tolerance).

**A strong answer:**
- Use AI for **speed**, not for **decisions** you cannot explain.
- **Plan first:** talk with the AI in ask mode until you and the tool agree on the problem. Then ask for a **plan** and read it. Change what you disagree with.
- **Make it show the structure:** for data, ask for the **tables and relations** first. For APIs, ask for the **endpoints**.
- **Work in small slices:** one module at a time (allocation, then recommendation). Less code per step means you can actually read it.
- **Write the decisions down** (a short design note per module: formula, thresholds, why).
- **Verify:** ask for user stories, walk through them by hand, report what is wrong, and add **tests**.
- **Be ready to debug your own code**: put in logs, read the generated functions on the critical path (the heart of the product), not the boilerplate.
- **Critical systems (money, health):** the core logic gets more human reading than a landing page does.

**What the candidate said:** do not rely on AI end to end in fintech, write a PRD, split into sub-tasks and slices, use planning skills, build step by step. Good answer, but it came as an excuse for not knowing the code. Present it as a **process you already follow**, and show that you followed it on **this** assignment.

### Cross Question 2 (from the candidate): "How does the team balance AI and hand-written code?"

What the interviewers said (useful for how modern teams work):
- Almost **no hand-written code**. Time goes into **planning and verification**.
- Flow: new branch, short problem statement, **ask mode** to align, **plan mode** to draft a plan, review and edit the plan, AI builds, then **test with user stories** and give feedback.
- A real example: they generated a large instrument database in three days, then found wrong data, found a **root cause** upstream, and had to refactor. Lesson: **work in smaller chunks and check the data early**.
- **Accountability:** "the name on the commit is mine", so the author goes into the code and traces the data flow when asked.
- The concern ("I no longer know where each function sits") **existed before AI** too: large teams, code written by others. The answer is the same: **know the system conceptually, know how to find things, have good docs and tests.**

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| Could not say how instruments were picked | Before any review, run the app and write the stage-by-stage flow with real numbers |
| Unsure what is inside an ETF, mixed up index and exchange | Learn the 10 domain words of the product you submit |
| Said "I do not know" late, kept guessing out loud | Say: "give me a minute to read this function", then read, then answer |
| Hints given three times (debug, logs) | Act on the first hint. Add a log and run |
| "AI built it in one shot" admitted late | Say early: what AI built, which parts you reviewed, which decisions you own |
| Domain understanding called "not great" | Interviewers wanted product curiosity: what exactly are we allocating and why |

## Common mistakes

- Submitting a take-home you cannot trace without reading it for the first time.
- Explaining code line by line instead of the **algorithm and why**.
- Not knowing the formula for the **core scoring**.
- One huge prompt for a whole module, then a 1000-line file nobody read.
- Letting an LLM change a risk decision with no guardrail.
- Sorting direction bugs ("higher is better" on a metric where lower is better).
- No tests on the core rules.

## Practice questions (cover the answers, say them aloud)

1. Explain a wealth-management recommender to someone who knows nothing about finance.
2. Why is the core deterministic and the LLM limited?
3. What is the guardrail on the LLM and why is it one step only?
4. ETF vs mutual fund vs index vs exchange?
5. Walk from "58 percent US equity" to a final list of funds.
6. How are candidates scored, and what could go wrong in the score?
7. Why drop positions under a minimum, and what happens to their weight?
8. Weights are right but the funds are poor: your debugging steps?
9. Why store reports as immutable and versioned?
10. AI wrote the code. What do you defend, and how do you keep control?
