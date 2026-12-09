# HR Screen for a Subscription-Commerce Startup: Career Story, Short Tenures and Impact Project: Long Guide

Interview date: 2026-04-22. A 10-minute **HR screening call** for a **full-stack role** at a startup that lets online stores offer **subscriptions** (a **B2B2C** product: the business customer is the store, and the end customer is the store's shopper). The recruiter had a **resume and a professional-profile page that did not match**, asked **why switch**, **whether the candidate works on his own projects while employed**, **why earlier stints were short**, **how the current company is doing**, **what kind of company he wants**, **how his skills evolved**, and **one product with large impact**. The result: "I will share feedback; if you move forward, we will send the next test."

Tags: behavioral-hr, product-management

Quick version for revision: [2026-04-22-hr-screen-subscription-commerce-startup-career-story-and-impact-project-quick.md](../quick/2026-04-22-hr-screen-subscription-commerce-startup-career-story-and-impact-project-quick.md)

How to read this guide: each section has **What it really asks** (easy words), **A strong answer**, and **What the candidate did / what to add**. Compensation and personal talk from the recording are left out on purpose.

---

## Words you need

| Word | Easy meaning |
|---|---|
| **B2B2C** | A business sells to another business, which sells to its own customers |
| **Churn** | Customers who stop paying or using the product |
| **PMF** | Product-market fit: enough customers truly need the product |
| **Tenure** | How long you stayed in a job |
| **Moonlighting clause** | A contract rule about work outside your job |
| **Impact story** | A short story with a problem, your action and a measured result |

---

## Part 1: The HR screen is a consistency check

HR screens check four things in ten minutes: **are your documents consistent, are your reasons for moving believable, is your history explainable, and can you tell one good story clearly.** Prepare each.

---

## Part 2: The questions

### Cross Question 1: "Introduce yourself briefly, with your major experience."

**A strong answer (45 seconds):** "I am a **full-stack engineer with about six years' experience**. I have built **products end to end in React, Node and Python (Django, Flask, FastAPI)**. At one company I built an **e-commerce returns-management platform in a B2B2C setting**; now I **lead three engineers** on a **sentiment-analysis product** and add **agent systems** to it." **Link to the role in the last sentence:** "A subscription product for stores is the same two-sided problem I know."

### Cross Question 2: "Why are you looking to switch?"

**What it really asks:** "Will you stay, and are you running from something?"

**A strong answer:** "**Growth.** I joined as an early engineer and the product matured; I now want **a bigger scope in product and team leadership**, in a place where **engineering and product work closely**." The candidate gave the same reason: better career growth in product and how teams work. **Keep it forward-looking and short.**

### Cross Question 3: "Your professional-profile page looks different from your resume. Have you not updated it?"

**What it really asks:** "Are your records **consistent and honest**?"

**What the candidate said:** the page is **an accumulation of professional work and a company he runs** (a side venture), so it lists more than the resume.

**A strong answer, and the fix:**
- **Explain once, clearly:** "The profile lists my **side venture** as well; the resume lists **employment only**."
- **Make them consistent before any application:** **same companies, titles and dates** on both. Put the side venture under **projects** or **founder (part-time)**, clearly separate from employment.
- **Mismatches in dates or titles are a red flag** and can fail a background check later.

### Cross Question 4: "Do you get time to work on your own things while employed?"

**What it really asks:** "Is there a **conflict of interest** or a **loss of focus**?"

**A strong answer:**
- "**Yes, on weekends and in my own time**, with **my own equipment**, and **no overlap** with my employer's product or customers."
- Add: "I **read my employment agreement** and kept it **non-competing**; I will **disclose it to a new employer** and follow their policy."
- The candidate said he plans work and uses **AI to do part of it** and works **asynchronously on weekends**, as **an experimentation place** where he built agent features that real users use. **Good content**; the **conflict-of-interest and disclosure lines** are what HR listens for.

### Cross Question 5: "Two earlier stints were about a year. What happened?"

**What it really asks:** "Is there a **pattern** of leaving?"

**A strong answer (facts, no blame, one lesson):**
- **First company:** a remote role during a hard period; **I was the first engineer**. The company **shut down** because it could not generate enough revenue.
- **Second company:** **cash problems**; when I heard about a possible **layoff**, I **planned my exit** early.
- **Pattern answer:** "**Both exits were company events, not performance.** Since then I stayed **three-plus years** and grew from engineer to lead." **That last sentence is the proof**; always add it.

### Cross Question 6: "How is your current company doing financially?"

**A strong answer:** **brief and truthful, no confidential numbers**: "We have **paying clients and product-market fit**, and we are **raising funds** to grow." Do not share revenue or investor details.

### Cross Question 7: "What kind of company are you looking for?"

**A strong answer:** "A **SaaS company where I can lead**, working **between technology and product**. **B2B2C suits me** because I have built in one. I am **learning product management** in my free time, and I want a **leadership path** that keeps **product and engineering together**."

### Cross Question 8: "How have your technical skills evolved?"

**A strong answer (a timeline):** "I started in the **modern JavaScript stack**, moved into **Python (Django, then Flask, then FastAPI)**, and in the last year built **agent systems**. **Databases:** MongoDB, then Postgres, then Elasticsearch. **Cloud:** hands-on in very early-stage teams, **not at very large scale**, but I have **owned production systems that earn revenue**." The candidate said this. **Honest scope** ("not at very large scale") is good; **add one real number** to show scale.

### Cross Question 9: "Tell me about one product with big scope or impact (two to three minutes)."

**A strong answer (problem, constraint, action, result):**
- **Product:** an **alerting feature** for traders and investors: show **which stocks are in strong or weak zones**, **in real time**, **refreshed every 15 minutes**.
- **Challenges:** **many components and third-party services**, **latency**, **caching**.
- **Actions:** **batched data calls**, **a caching layer with scheduled refresh**, **aggregation tuning**.
- **Result:** add the number from your own record (**time to load from 30 seconds to under a second**, **number of clients using it**, **weekly active use**).

The candidate gave the story in short form without the final numbers. **Always end with the number.**

---

## Part 3: What a B2B2C product asks of you (useful context for this role)

The company serves **two customers at once**: the **store** (the business paying you) and the **shopper** (the store's customer). Be ready to explain what that means for engineering:
- **Two sets of requirements:** the store wants **configuration, branding, reports and control**; the shopper wants **simple, trustworthy purchase and cancel flows**.
- **Embedding:** the product lives **inside the store's site** (widgets, scripts, integrations), so **performance, compatibility and security** matter.
- **Support load doubles:** problems reach you from **both sides**, with the store blaming you for a shopper's issue.
- **Billing complexity:** recurring payments, failed payments, retries, pausing, skipping, cancelling; **churn** and **recovery** are core metrics.
- **Good questions to ask:** "How do you handle **failed payment recovery**?", "What is your **churn** and how do you reduce it?", "How do you give stores **configuration** without custom code?"

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| Profile page and resume inconsistent | Make dates, titles and companies match; keep side ventures separate |
| Side-project answer lacked the conflict-of-interest line | Own time, own equipment, no overlap, will disclose |
| Short tenures explained without the proof | Add "since then, three-plus years and a promotion" |
| Impact story without the number | End with measured results |
| Few questions back | Ask about churn, failed payments, configuration |
| Company finance question | Keep it brief, no confidential figures |

## Common mistakes

- Resume and profile that disagree.
- Blaming former employers.
- Hiding a side venture, or hiding it from HR but listing it publicly.
- Vague "growth" with no example.
- No numbers in the impact story.
- Sharing confidential company information.

## Practice questions (cover the answers, say them aloud)

1. Introduce yourself in 45 seconds and link it to the role.
2. Why switch, in two forward-looking sentences?
3. Why do your resume and profile differ, and how did you fix it?
4. How do you handle side projects and conflict of interest?
5. Explain your two short stints in a calm, factual way.
6. What is your answer to "how is your company doing"?
7. What kind of company do you want and why?
8. Describe your skill timeline in 30 seconds.
9. Tell your impact story with a number.
10. What are two things a B2B2C product must get right?
