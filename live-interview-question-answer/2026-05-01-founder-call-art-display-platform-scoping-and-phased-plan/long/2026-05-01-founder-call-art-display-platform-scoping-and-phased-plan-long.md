# Founder Call: Scoping an Art-Display Platform and Writing a Phased Plan: Long Guide

Interview date: 2026-05-01. A 18-minute **first call with a non-technical founder** hiring a **lead full-stack engineer** for a **new platform**. Artists subscribe and upload artworks; the platform shows them on screens in public venues; the founder wants **ideas, not just execution**. There was **no coding**. The follow-up task: **write a phased execution plan with time estimates and suggestions**, then a second call, then a call with a partner.

Tags: product-management, system-design

Quick version for revision: [2026-05-01-founder-call-art-display-platform-scoping-and-phased-plan-quick.md](../quick/2026-05-01-founder-call-art-display-platform-scoping-and-phased-plan-quick.md)

How to read this guide: each section has **What it really asks** (easy words), **A strong answer**, and **What the candidate did / what to add**. The guide ends with a **sample phased plan** you can reuse.

---

## Words you need

| Word | Easy meaning |
|---|---|
| **PMF** | Product-market fit: people really want it and pay |
| **MVP** | The smallest version that proves the idea |
| **Content moderation** | Checking uploads for banned or low-quality content |
| **Digital signage / DOOH** | Screens in public places showing scheduled content |
| **Subscription / MRR** | Monthly payments / monthly recurring revenue |
| **Observability** | Logs, metrics and traces to see how the system behaves |
| **CDN** | Servers near users that deliver images and files quickly |
| **Webhook** | A call a service sends to your server when something happens (such as a payment) |

---

## Part 1: Introductions and background questions

### Cross Question 1: "What startup did you run? What do you do now? What does 'end to end' include?"

**What it really asks:** "Can you show proof, and do you understand business as well as code?"

**A strong answer:**
- Tell **one startup story in four sentences**: the problem, what you built, how you sold it, what happened.
- Define **end to end**: **design, front end, back end, database, deployment, cloud, payments, analytics, and (as a founder) sales and marketing**.
- **Offer proof:** a code repository and live products. The interviewer asked for **examples by email**. Have **three links ready**: one live product, one repository, one write-up.

**What the candidate said:** a college startup that sold study material (PDFs and printed copies) to students, closed and no longer online, a current lead role on a sentiment product, and many personal projects since 2021. **Honest about having no live link for the first one. Good.**

---

## Part 2: Understanding the product (the best part of the call)

### The product (as the founder explained)

- Artists **subscribe monthly**, then **upload up to 10 artworks** (one by one or in bulk) with details and **their own link**.
- The link becomes a **QR code**. Info goes into a **display template**: image, artist name, artwork name, price and QR code.
- Templates are **scheduled from the cloud** to **screens in public venues** (the founder's partners can place screens). Each artwork shows for **30 seconds** in rotation.
- **Analytics on views.** QR codes are **informational only**: no sales on the platform. Revenue is the **subscription**.
- **Content rules:** reject **bad-quality images, explicit, sexual or politically motivated content**.
- **Two sites** (artist side and admin side), **web first, simple mobile later**. No product-market fit yet; **starting from scratch**.

### Cross Question: "Briefly, who uses it? B2B? How will you make money? Is there PMF?"

**What the candidate did well:** asked **who the users are, how the company earns, whether there is PMF, whether payment is involved** (the QR code), and **which cloud**. He then **restated the system as two interfaces: artists and admins**. Excellent discovery habits.

### Cross Question: "How would you execute this?"

**A strong answer (what the founder wanted: a plan and creativity):**

1. **Clarify first:** the **goal in the first 90 days**, the **first venue and number of screens**, the **budget**, what exists (a design deck), who decides.
2. **Name the riskiest parts:** (a) **content moderation**, one bad image in a public place can end the business; (b) **screen management** (reliable remote playback, offline behavior, updates); (c) **proving value to artists** (views and scans); (d) **venue relationships**.
3. **Propose a phased plan** (below), each phase ending in something **demonstrable**.
4. **Offer ideas** (the founder asked for creativity).

### What the candidate said

- First reaction: "it looks like a simple landing page, one prompt". Then: **use a rapid prototype tool for a beta, export to a repository, build properly on Next.js, TypeScript and Tailwind** with the founder's design system (**Figma**, with its tooling linked to code).
- For the second question (ideas): Google Analytics for tracking, **MongoDB or Supabase** for the first phase, **FastAPI** for the back end, **LangChain** agents with a **vector database** for personalization, and **observability bundled with the hosting platform**.
- He then agreed to **send a written plan in 30 minutes**, and used an AI assistant to help draft it (with a good brief: user, platforms, deployment, observability, phases, time per task).

**What to add:** the founder asked for **creativity about the product**, not only the tools. Speak about **user value** first (artist dashboard, view counts, QR scans, curation) and **risks** (moderation), then the stack. "A landing page in one prompt" **understates the scope** (screen playback, scheduling, moderation, billing). Never reduce a founder's idea to "simple".

---

## Part 3: A sample phased plan (reuse this shape)

| Phase | Weeks | Goal | Deliverable |
|---|---|---|---|
| **0. Discovery** | 1 | Requirements, risks, success measures, design review | Written scope, architecture sketch, risk list |
| **1. Artist sign-up and upload** | 2 to 3 | Accounts, **subscription billing**, upload up to 10 artworks, validation | Working sign-up with test payments, image storage |
| **2. Moderation pipeline** | 1 to 2 | Automatic checks (image quality, explicit content detection) plus **human review queue** | Approve or reject flow, audit log |
| **3. Template and QR** | 1 | Display template, QR code from the artist's link | Preview of how an artwork will look on a screen |
| **4. Admin and scheduling** | 2 to 3 | Admin site: approve, schedule per screen, rotation rules | Schedule that plays on a test screen |
| **5. Screen player** | 2 | A reliable player app or a signage service integration, **offline cache**, heartbeat | Pilot at one venue |
| **6. Analytics** | 1 to 2 | Impressions, QR scans (tracked redirect link), artist dashboard | Reports artists can see |
| **7. Hardening and launch** | 1 to 2 | Security, backups, monitoring, load test, support flow | Launch checklist done |
| **8. Mobile (later)** | after launch | Simple mobile view | Based on feedback |

**Total: about 12 to 16 weeks for a small team, with the pilot at about week 8 to 10.** Always **state assumptions** (team size, design provided, third-party signage software used).

### Architecture sketch (to include in the plan)

```text
Artist site (Next.js) --> API (FastAPI or Node) --> PostgreSQL
        |                      |-> Object storage + CDN (artwork images)
        |                      |-> Payments (subscription + webhooks)
        |                      |-> Moderation queue (auto checks, human review)
Admin site ---> Scheduler ---> Screen player (pulls playlist, caches, reports plays)
QR link ---> tracked redirect (counts scans) ---> artist's own site
Logs, metrics, alerts (observability)
```

**Key decisions to explain:**
- **Postgres** for accounts, subscriptions, schedules and audit logs (relational data and money).
- **Object storage and a CDN** for images (fast, cheap, resizes).
- **Payments through a provider with webhooks** (never store cards).
- **Screens pull a playlist** and **cache it**, so a network drop does not blank the screen.
- **A tracked QR link** (your short URL redirecting to the artist link) gives the **scan counts the founder wants**, while still being "informational".
- **Moderation is a product feature**, not an afterthought: automatic checks first, **human approval before anything reaches a public screen**.

### Ideas to suggest (the founder asked for these)

- **Artist dashboard:** views per screen and venue, QR scans, best time slots.
- **Smart scheduling:** rotate fairly; premium slots at busy hours as an upsell.
- **Curation tools:** tags, themes, venue-specific playlists (an airport mood vs a lounge).
- **Auto-generate templates** with consistent layout, colour matching and accessibility.
- **A short "about the artist" page** reached from the QR code (if the artist has no website).
- **An assistant on the site** to help artists write titles and descriptions (with human control).
- **A pilot metric:** artists retained after 3 months, scans per 1,000 views.

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| "Simple landing page in one prompt" | Never shrink the founder's idea. List the real parts first |
| Tools before value | Start with user value and risks, then the stack |
| No mention of content moderation until the plan | Raise it in the call: it is the biggest business risk |
| Plan promised in 30 minutes | Take a day. The founder said she wanted quality, not speed |
| No live proof of the first startup | Keep a short write-up with numbers |
| Time estimates not yet given | Give ranges and state assumptions |

## Common mistakes

- Skipping questions about goal, budget and first venue.
- Treating moderation as optional.
- Storing card data.
- One big phase with no demo.
- No offline behavior for screens.
- Promising a date without assumptions.
- Pitching tools instead of outcomes.

## Practice questions (cover the answers, say them aloud)

1. What do you ask a non-technical founder in the first call?
2. What are the three biggest risks of this platform?
3. Sketch the architecture on one slide.
4. How do you keep unsafe content off a public screen?
5. How would you count QR scans while keeping the QR "informational"?
6. How should screens behave when the network drops?
7. Give a phased plan with weeks and assumptions.
8. Give five product ideas that help artists renew.
9. What would you build first and why?
10. How do you show progress to the founder every week?
