# CTO Screening: AI Projects, Data Quality, a Client Escalation and the Senior Engineer's Role in the AI Era: Long Guide

Interview date: 2026-08-31. A 30-minute **first conversation with the CTO** of a small AI startup (a voice agent that answers calls and handles bookings for hotels). They had a small tech team abroad, were opening a new office, and needed **a senior engineer**. The CTO said: "I am going to grill you about many things." It was a **conversation about judgment**, not a coding test.

Tags: engineering-leadership, ai-llm-agents, behavioral-hr

Quick version for revision: [2026-08-31-cto-screen-ai-projects-incident-lessons-and-senior-role-in-ai-era-quick.md](../quick/2026-08-31-cto-screen-ai-projects-incident-lessons-and-senior-role-in-ai-era-quick.md)

How to read this guide: each section has **What it really asks** (easy words), **A strong answer**, and **What the candidate said / what to add**.

---

## Words you need

| Word | Easy meaning |
|---|---|
| **Ingestion** | Pulling data in from sources and storing it |
| **Data quality weighting** | Giving more weight to trustworthy sources and less to noisy ones |
| **Citation** | A link from each claim back to its source |
| **POC** | Proof of concept: a quick version to test an idea |
| **Escalation** | A customer reporting a serious problem upward |
| **Normalization** | Putting numbers on a comparable scale |
| **Spec-driven development** | Writing a clear spec first, then letting people or AI build from it |
| **Guardrail** | A rule or check that stops bad changes from shipping |

---

## Part 1: Opening

### Cross Question 1: "Tell me about yourself. What do you like about early-stage startups?"

**A strong answer (60 seconds):** years of experience, current role and team size, the product in one sentence, then **one reason you like small teams**, backed by something you did. The candidate: six years, a lead engineer with a team of three, a sentiment product for traders. He likes **touching both product and technology and owning the result**, and AI makes him **faster at wrapping things up**. **Add one concrete example of owning something end to end.**

### Cross Question 2: "What is analysed in your product, and what did *you* build?"

**A strong answer:** (1) sources and ingestion (social, news and trend data for 100+ companies), (2) models score sentiment, (3) a search database stores documents, (4) **your team built the dashboards, white-label products and APIs on top**. The interviewer restated it: "so you built the data pipelines and the UI, pumping documents into the sentiment system and aggregating". **Be precise about what you own versus what the data team owns**, since it changes how they judge you.

---

## Part 2: The AI project and authenticity

### Cross Question 1: "Where did you use agents? What was the use case?"

The candidate described an **open-source civic-data app**: profiles for several thousand elected representatives, built with an agent pipeline that **pulls data from official election sites, news and government open data** and maps it to each person.

### Cross Question 2: "How do you handle **authenticity** of that data?"

**What it really asks:** "Do you know models make things up, and what did you do about it?"

**A strong answer:** the candidate found the agent **generated data that was not in any source**, so the team moved to **a structure where every field carries a citation to its source**. **Add the full control list:**
1. **Every claim has a source URL and a quote**, and a check that the quote exists on the page.
2. **Prefer official sources** (a priority order by trust).
3. **Schema validation** (Pydantic) so fields have the right type.
4. **Cross-check** two sources for important fields, and flag conflicts for review.
5. **A correction path** (open-source contributors can fix data by a pull request).
6. **Timestamps** to show how fresh each field is.

### Cross Question 3: "Have you built anything conversational, where the AI must reason and the path is ambiguous?"

**A strong answer (the candidate's story, improved):** a **chatbot proof of concept for an insurance client** that found the user's intent, collected details, called back-end APIs to compare plans and **completed purchase inside the chat using payment-provider tokens** (no raw card data touches your servers). **Add what you would harden:** **confirmation before any irreversible step**, a **fallback to a human**, **conversation state saved**, **PII masking in logs**, **intent and slot validation**, and **tests with scripted conversations**.

---

## Part 3: Reliability and a client escalation

### Cross Question 1: "How do you make sure a change does not break your data pipeline?"

**What it really asks:** "Do you have process, or just good intentions?"

**A strong answer (layers):**
- **Tests:** unit tests for calculations, **contract tests** for APIs, **replay tests** that run old data through new code and diff the outputs.
- **Data checks:** schema and range checks, row counts, freshness, **anomaly alerts** on key metrics.
- **Release safety:** CI, **feature flags**, staged rollout, easy rollback.
- **Monitoring:** dashboards and alerts on **business metrics**, not only errors.

**What the candidate said:** quality is handled by **weights per source** (an account with little reputation counts less than a trusted one; users can reweight sources such as search trends versus a forum), and **workers per source** feed the pipeline. That answers **data quality**, not **change safety**. **Name both.**

### Cross Question 2: "Tell me about a customer escalation. What was the bug?"

**A strong answer (structure: symptom, cause, fix, prevention):**
- **Symptom:** a client reported suspicious alerts.
- **Cause:** the alert used **percentage change** in document counts. For **low-volume stocks**, one document yesterday and two today is "up 100 percent", which is **noise**. Meanwhile a **popular stock** can have 20,000 documents in a day.
- **Fix:** add a **minimum volume threshold**, **normalize against the stock's own history or the market**, then apply the percentage rule.
- **Why it matters:** a wrong "strong sell" damages trust.

```text
alert if:  volume_today >= max(MIN_VOLUME, 0.2 * median_volume_30d)
       and zscore(change, history) >= threshold
```

### Cross Question 3: "Why did the *client* find it, not QA? What would you change?"

**What it really asks:** "Do you learn from process failures?"

**A strong answer:**
- **Own it.** The candidate said it was "a data issue, not a functional bug, so QA did not catch it", and that the system grew from **30 stocks to 70** and nobody re-tested the **new, low-volume** members. Honest, but "no QA" is a weak defence.
- **Prevention:** **synthetic and edge-case datasets** (tiny volumes, huge spikes, market closed), **replay of real history through new rules before release**, **a canary** (run the new rule silently in parallel and compare), **alert-rate monitoring** (a sudden jump in alerts means a bug), **a checklist when onboarding a new stock set**, and **a quick feedback path to customers** so issues are found before they escalate.
- The candidate suggested building a **dummy dataset with abnormal changes** and said normalization should have been done early, but it was a POC pushed to sell quickly. **Add the alert-rate monitor and the canary.**

---

## Part 4: The big question: the senior engineer in the AI era

> "AI solves data-structure problems instantly. A junior engineer can now output a lot. For the same money I could hire two or three juniors with AI. Why hire a senior?"

### What it really asks

"Where does a senior add value that AI and juniors cannot?"

### A strong answer (say it in this order)

1. **Deciding what to build and why:** turning vague business needs into a **clear spec**, with trade-offs and a smaller first version.
2. **Quality and safety:** setting the **guardrails** (CI, tests, linting, code review, staging, security review, rollback) so fast output does not become fast outages. **Review matters more** when code is cheap to produce.
3. **Architecture and long-term cost:** the choices that are **hard to undo** (data model, boundaries, vendors), and managing **tech debt**.
4. **Communication:** between the AI, the team, and stakeholders. Asking the right questions. Writing specs people can build from.
5. **Judgment in risky domains:** money, health, security. Knowing where **not to trust AI output**.
6. **Growing others:** mentoring juniors to use AI well.
7. **Incident leadership:** debugging production, cause analysis, prevention.

### What the candidate said

- The role becomes a **"zoom out"**: seeing the **bigger picture** (how users will use it), writing **specs** (using a "grill me" style skill that asks all questions before writing the spec), planning, then letting AI write code.
- A feature that took **two months** might now take **three days**.
- Needs **guardrails**: linting, tests, **CI**, and **human code review** even after an AI reviewer. His team has **no QA** role, so each pull request is **tested by another person on a preview environment** before release.
- He does not fully trust AI testing in **finance**.
- He wants to sit at the **intersection of product and engineering**, and has been learning AI product management, but has no product-manager experience yet.

**Good:** specific, honest, and it shows a **review culture**. **Add:** one **number** (review time, escaped bugs before and after) and a sentence about **mentoring**.

---

## Part 5: The candidate's questions and the process

**Questions the candidate asked (good):** "What is the biggest challenge the team faces? What is this role about?"

**The CTO's answers (useful pattern for any startup):** **client onboarding takes too long** (each hotel needs facts, procedures and tool integrations, so automation work is in progress), and **short-term versus long-term tension** (small team, constant urgent work, long-term investments in velocity and tech debt get delayed). **Follow-up questions you could ask:** "What would success look like in 90 days? What is the on-call model? How are priorities set when short and long term conflict?"

**Process described:** an **online assessment or take-home**, a **technical review of that assignment plus an architecture whiteboard**, a **final round with the CEO**, then an offer.

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| Data quality answer, but no answer for change safety | Name both: data checks and release guardrails |
| "No QA" as the reason a bug escaped | Own it, then list the prevention (replay, canary, alert-rate monitor) |
| Reasons for loving startups were general | Give one end-to-end example with a result |
| Senior-role answer had no numbers | Add before and after metrics |
| Did not ask about success in 90 days | Ask it |

## Common mistakes

- Saying "the model hallucinated" with no mitigation.
- Percent change on tiny counts.
- No staged rollout for new rules.
- Letting AI review replace human review.
- Hiding that you have no direct experience in an adjacent field.
- No questions for the CTO.

## Practice questions (cover the answers, say them aloud)

1. Explain your product and your part in 60 seconds.
2. How do you stop an agent from inventing facts?
3. How do you design a chatbot that completes a purchase safely?
4. How do you test a data pipeline change before it ships?
5. Tell the story of a customer escalation: symptom, cause, fix, prevention.
6. How do you protect alerts against low-volume noise?
7. Why hire a senior engineer when AI writes code?
8. What guardrails do you set when code gets cheap to produce?
9. What do you ask a CTO about their biggest challenge?
10. What would you do in your first 90 days?
