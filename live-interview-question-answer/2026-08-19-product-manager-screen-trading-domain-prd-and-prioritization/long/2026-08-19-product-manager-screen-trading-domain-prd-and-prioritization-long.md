# Product Manager Screen: Trading Domain, PRDs, Prioritization and AI Output Quality: Long Guide

Interview date: 2026-08-19. A 27-minute **first-round screen** with the **head of product** at a trading-charts platform (about 3 million mostly Indian retail users, recently investor-backed, growing the team). The role: a **product manager for back-end-heavy work**: market-data integrations, broker connections, data quality, payments. The interviewer tested **trading-domain knowledge** ("if you do not know, say so, do not guess"), then **product process** and **AI in the product and in your own work**. The candidate had **not researched the company** and said so afterwards. This guide teaches the **domain answers** and the **product-manager answers** the round wanted.

Tags: product-management, behavioral-hr

Quick version for revision: [2026-08-19-product-manager-screen-trading-domain-prd-and-prioritization-quick.md](../quick/2026-08-19-product-manager-screen-trading-domain-prd-and-prioritization-quick.md)

How to read this guide: each section has **What it really asks** (easy words), **A strong answer**, and **What the candidate said / what to add**.

---

## Words you need

| Word | Easy meaning |
|---|---|
| **Market order** | Buy or sell **now** at the best available price |
| **Limit order** | Buy or sell **only at your price or better** |
| **Stop order** | Becomes an order when the price reaches a trigger |
| **Order book / depth** | The list of waiting buy and sell orders at each price |
| **Level 1 data** | Best bid, best ask, last price, volume |
| **Level 2 data** | The order book: many price levels with sizes |
| **Tick data** | Every individual trade or quote update |
| **OHLC / candle** | Open, high, low, close for a time period |
| **Broker integration** | Connecting a platform so users can trade through their broker |
| **PRD** | Product requirements document |
| **RICE** | A scoring method: reach, impact, confidence, effort |
| **Guardrail metric** | A number you protect while improving another (error rate, latency) |

---

## Part 1: Background questions

### Cross Question 1: "Tell me about your background in four or five minutes."

**What it really asks:** "Are you presenting yourself as a product manager?"

**A strong answer for a product role (60 to 90 seconds):**
1. **Identity:** "I am an AI product manager with an engineering background." (The candidate later regretted opening with "full-stack engineer". The first sentence sets how you are judged.)
2. **What you own:** the product, the users, the numbers (team size, clients, release cadence).
3. **A result:** one decision you made and what it changed.
4. **Why this role.**

**What the candidate said:** he started as a full-stack engineer, then product manager at small companies: a returns-management product on an online-store platform, and a sentiment platform for traders where he was the **first product manager** and **set up the sprint process**. He also built **AI agents, chatbots and MCP servers**, acted like a **forward-deployed engineer** in client meetings, and handled some **full-stack and mobile work** because the team was small. Good content, **but the repeated "I also coded" can read as an engineer who does product**, not a product leader. For a product role, **lead with decisions and outcomes**.

### Cross Question 2: "Is it a trading platform? Do users execute trades through it?"

**A strong answer:** be exact: "It is **research and signals**; it **does not place trades**. We chose **not to** build execution because it brings **regulation, broker integrations, risk and support**." Showing you understand **why not** is strong. The candidate said exactly this.

---

## Part 2: Domain questions (the heart of this round)

The interviewer asked: **limit order versus market order**, and **level 1 versus level 2 and tick-by-tick data**. The candidate answered "not sure" to each. Honest answers are correct behavior ("do not guess"), but **a product manager at a trading company must know these basics**. Learn them.

### Limit order vs market order

| | Market order | Limit order |
|---|---|---|
| Meaning | Execute **now** at the best available price | Execute **only at the limit price or better** |
| Price certainty | **Low** (slippage, especially in thin markets) | **High** |
| Execution certainty | **High** | **Low** (may never fill) |
| Use when | Speed matters | Price matters |

Related: **stop order** (becomes a market or limit order when a trigger price is hit), **stop-limit**, **time in force** (day, good till cancelled, immediate or cancel), **partial fills**.

### Level 1 vs level 2 vs tick data

| Feed | Contains | Typical use | Cost and volume |
|---|---|---|---|
| **Level 1** | Best bid and ask, last trade, volume | Quotes, simple charts | Low |
| **Level 2 (depth)** | Several price levels of the **order book** with sizes | Active traders judging support and resistance | Higher |
| **Tick-by-tick** | **Every** trade and quote change | Backtesting, high-precision charts, analytics | Highest data volume |

Charts are built by **aggregating ticks into candles (OHLC)** for each time frame.

### Why a PM should care (the product thinking)

- **Data quality** is the product: wrong, delayed or missing ticks destroy trust.
- **Latency and cost** differ by feed; **exchange licensing** and **per-user data fees** shape pricing.
- **Integrations** (exchanges, brokers) are a **speed-to-add** and **monitoring** problem, which is exactly what the role needs: "integrate new connections faster and monitor them for quality".

**How to answer when you do not know (good form):** "I have not worked with order books directly. Here is what I understand: level 2 shows depth. I would learn it by shadowing support and trading with a demo account in the first two weeks." Short, honest, with a plan.

---

## Part 3: Product process questions

### Cross Question 1: "Tell me about your process for a big feature."

**A strong answer (a flow you can reuse):**
1. **Discover:** user problems from interviews, support tickets, usage data.
2. **Frame and prioritize:** a short problem statement, **score** options (RICE or similar), agree with leadership.
3. **Write the PRD:** problem, users, goals and **non-goals**, requirements, success metrics, risks, open questions.
4. **Plan:** slice into phases with a **small first release**, tickets in the tracker.
5. **Build with engineers:** they own the "how", you own the "what and why".
6. **Release and measure:** beta, feature flags, **metrics against the goal**, then iterate.

**What the candidate said:** plan with founders, a prioritization list, a scoring method, tickets in a tracker, engineers pick their work with end-to-end ownership, and he helps with architecture because of his technical background. Good.

### Cross Question 2: "What makes a good PRD? What do you leave out?"

**A strong answer:**
- **In:** the problem and who has it, **goals and success metrics**, **scope and non-goals**, user flows, requirements with **acceptance criteria**, dependencies, risks, rollout plan, open questions.
- **Out:** implementation details (the team chooses), long solution essays, nice-to-haves with no owner.
- **The best PRDs say what you will not build.**

The candidate said a PRD is "what we need to build and what should be left out", and that it is built in **phases** (a basic alerting feature that grew over one and a half years). Correct. **Add the success metric and non-goals explicitly.** Later he admitted he had not written many formal PRDs. **Be honest, but prepare one example PRD to talk through.**

### Cross Question 3: "A hard prioritization decision?"

**A strong answer (structure: situation, options, criteria, decision, result):**
- **Situation:** clients using financial data reported **wrong alerts**, and **some ended contracts**.
- **Criteria:** **trust and revenue risk first**; for financial data, **bugs outrank features**.
- **Decision:** the sprint is **about 40 percent feature work** (big items written as specs) and **the rest reserved for client-reported bugs and reliability**.
- **Result:** state a number (fewer escalations, bug rate every 15 days instead of weekly).

The candidate's answer matched this. **Add the metric and what you said no to.**

### Cross Question 4: "How do you assess whether the AI output is right?"

**What it really asks:** "How do you ship AI without eroding trust?"

**A strong answer (layers):**
1. **Ground the output in your own data** (not the open internet), so alerts and summaries come from **stored, known inputs**.
2. **Citations:** every summary or insight links to the **source documents** used.
3. **Evaluation set:** a labelled test set, run **before each release**, with metrics for correctness and faithfulness.
4. **Guardrails and thresholds:** minimum data volume before an alert is raised, confidence indicators, human review for critical cases.
5. **Monitoring:** alert rate, user feedback ("was this useful?"), error reports, and **a rollback**.

The candidate said: **outputs bound to existing data, and direct citations**. Good, but the interviewer pressed ("as you are testing, how do you check it makes sense?"), and the answer needed the **evaluation set and the pre-release checks**. **Prepare those.**

### Cross Question 5: "How do you use AI in your own product work?"

**A strong answer:** specific uses with benefits:
- **Spec-driven development:** turn an idea into a spec with a **"grill me" style questioning skill** that asks all the questions first, then split the spec into **independent tasks** anyone can pick up.
- **PRD drafting** with a reusable skill, then **you** edit and decide.
- **Research synthesis:** transcribe user interviews and support tickets, cluster themes, **always check against the raw quotes**.
- **Agents for tracker upkeep** (user stories, ticket descriptions).
- **Say where you do not use it:** final decisions, priorities, and anything customer-facing without review.

The candidate gave the first three. **Good, concrete.**

---

## Part 4: Motivation and the company

### "What do you know about us?"

The candidate said "a charting platform, not sure how it serves customers". The interviewer then explained (a **B2C proprietary charting and analysis site**, about 3 million users, strong in India, planning growth in the US). **After the call, the candidate said he should have studied it and noticed that the company even has its own scripting language for traders.**

**Lesson:** a **thirty-minute check** of the **website, pricing page, careers page, product demo and one competitor** would have changed this round. **For a product role, use the product first.** Open a demo account and take notes: three things you like, three you would change.

### "Why leave? Why this role?"

**A strong answer:** two sentences about **what you want**: "I want to work on **actions, not only insights**: products where users trade and where **data integrity and integrations** matter. In my current company the **pace** is slower than the market now allows." The candidate said speed and a wish to learn the exchange-integrated side. **Tie it to the role's actual projects (integrations, brokers, quality monitoring).**

### The candidate's questions

He asked about the **role**, the **team's biggest challenge** and the **six-month roadmap**. The answers: they need help with **data integrations (exchanges in India and the US)**, **broker connections**, **monitoring for quality**, **payments**, **moving to more brokers in the US**, and **architecture cleanup**; "founder-led, changes every five minutes". **Strong follow-up questions** would be: "How do you measure data quality today? What is the cost per exchange feed? Which broker integration was hardest and why?"

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| Opened as "full stack" | Open with the role you want: product manager, outcomes first |
| Did not research the company | Thirty minutes with the product before every first call |
| No limit vs market order, no level 1 vs level 2 | Learn the trading basics table above |
| Limited PRD practice | Prepare one PRD example with goals, non-goals and metrics |
| Evaluation of AI output stayed at "citations" | Add an evaluation set, thresholds, monitoring and rollback |
| "I also coded" repeated | Describe decisions and outcomes, mention coding once |

## Common mistakes

- Guessing at domain terms instead of saying you do not know.
- Not using the product before the interview.
- A PRD with no non-goals or metrics.
- Prioritizing features over reliability in a trust-critical product.
- Describing AI quality as "it looks right".
- Presenting as an engineer for a product role.

## Practice questions (cover the answers, say them aloud)

1. Explain limit vs market order and when each fails.
2. Explain level 1, level 2 and tick data in one sentence each.
3. Walk through your process for a big feature, from idea to metric.
4. What belongs in a PRD, and what stays out?
5. Tell a prioritization story with criteria and a result.
6. How do you measure the quality of an AI feature before and after launch?
7. How do you use AI in your own product work, and where not?
8. What did you notice using our product for 30 minutes?
9. Why do you want this role, in two sentences?
10. What would you ask the head of product about data quality?
