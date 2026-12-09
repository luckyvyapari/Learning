# Founder Second Call: Art-Display Platform, Product Demo, AI Tool Stack and Build Timeline: Long Guide

Interview date: 2026-05-15. A 15-minute **second call** with the same **non-technical founder** as the first call (see the earlier guide for the product idea and a sample phased plan: [2026-05-01-founder-call-art-display-platform-scoping-and-phased-plan-long.md](../../2026-05-01-founder-call-art-display-platform-scoping-and-phased-plan/long/2026-05-01-founder-call-art-display-platform-scoping-and-phased-plan-long.md)). This call is **different content**: the founder asked to **see the candidate's product work**, **which AI tools he uses**, **a walkthrough of the written plan**, **how long and what monthly cost**, and **how to control screens in remote public venues**. The final round is with a business partner and is about **communication, not technology**.

Tags: product-management, ai-llm-agents

Quick version for revision: [2026-05-15-founder-second-call-art-display-platform-demo-ai-tool-stack-and-build-timeline-quick.md](../quick/2026-05-15-founder-second-call-art-display-platform-demo-ai-tool-stack-and-build-timeline-quick.md)

How to read this guide: each section has **What it really asks** (easy words), **A strong answer**, and **What the candidate did / what to add**.

---

## Words you need

| Word | Easy meaning |
|---|---|
| **Beta launch** | A first limited release to real users |
| **Digital signage** | Screens in public places that show scheduled content |
| **Player app** | A small app on the screen device that fetches and plays content |
| **Playlist / schedule** | The list of items and times a screen should show |
| **Heartbeat** | A regular "I am alive" signal from a device |
| **Proof of play** | A log that shows what was displayed, where and when |
| **Moderation** | Checking content before it is shown to the public |
| **Session replay** | A recording of how a user moved through a page |

---

## Part 1: Showing past work

### Cross Question 1: "Tell me what you have built. Can you show me?"

**What it really asks:** "Can you explain a product to a **non-technical person**, and is there proof?"

**A strong answer:**
- **One sentence, plain words:** "a platform that collects noise from social sites and news and shows investors **how people feel** about a stock."
- **Show a public demo** (the candidate's was a dashboard of large-company stocks with a **social buzz** score, a **sentiment** score, a chat helper and market views). Say what **you** built.
- **Keep the screen share ready**: tabs open, a public example loaded, a backup if a page fails (the old chat helper did not load, and the candidate moved on calmly).

### Cross Question 2: "How long did it take?"

**A strong answer:** give **time with context**. The candidate said the dashboard took **about three weeks** and the market features **about a month**, mostly back-end work, and that it was before AI tools made it faster. **Explain why a simple-looking product takes time:** **many API calls**, data cleaning, edge cases and testing. Non-technical founders **respect honest reasons**.

---

## Part 2: "Which AI products do you use to build?"

### What it really asks

"Do you work **fast and modern**, and do you know **which tool is for which job**?"

### A strong answer: a tool per stage

| Stage | Kind of tool | What you do with it |
|---|---|---|
| Idea and market check | A research assistant with sources | Competitors, pricing, audience |
| Pitch and requirement documents | A writing assistant | Product requirement doc, user stories |
| Landing page and first screens | A prompt-to-app builder | A working draft in hours |
| Real application | An AI coding editor or agent | Build on top of the draft, in your own repository |
| Code review | An automated reviewer | Catch bugs before merge |
| Marketing content | A content generator | Posts, copy, images |

**The rule to say:** "**AI drafts, I decide.** I review everything it writes, run tests, and keep the code in **my** control." The candidate described such a flow. **Add the review rule**, because non-technical founders worry about quality and ownership.

---

## Part 3: Walking through the written plan

### What the candidate presented

- **Partners:** use an **existing screen network** instead of building screens.
- **Beta scope:** **one partner, one city, 20 paying artists**.
- **Stack:** **Next.js, TypeScript and Tailwind** for the artist app and the admin, **FastAPI and Postgres** for the back end, **object storage** for artwork files, **front-end hosting** plus **cloud hosting** for the API.
- **Payments:** **subscriptions** through a payment provider (or a subscription billing service).
- **Analytics:** a **free session-replay tool** and **web analytics** from day one.

### Cross Question 3: "How long will it take, and what is the extra monthly cost?"

**What it really asks:** "Can you give **dates and a budget** a business person can plan with?"

**Timeline the candidate gave (a good shape):**
- **Week 1:** landing page, **beta signup**, both apps in first form, QR and payment setup, **manual ad scheduling with human moderation**.
- **Weeks 2 to 3:** analytics and visibility for artists, **automation** with agent systems, then **self-onboarding**.
- **Risk named:** **obscene or political content** must never reach a public screen, so **human moderation first**, automation later.
- **Ideas added:** **B2B brand slots**, **location-based curation**, **hotel and corporate lobby** outreach.

**What was missing: the monthly cost.** The founder asked it directly and the answer focused on time only. **A strong cost answer uses a table:**

| Cost group | What it covers | How it grows |
|---|---|---|
| Hosting | Front end, API, database | Small and flat at first, grows with traffic |
| Storage and delivery | Artwork files, image variants, CDN | With number of artworks and views |
| Payments | Provider fee per transaction | A percentage of revenue |
| AI and moderation | Image checks, summaries | Per item processed |
| Tools | Analytics, error tracking, email | Often free or low at the start |
| People | Human moderation hours | With volume of uploads |

**Say:** "Platform running cost for the beta is **small** and mostly **per-use**; the cost that **grows** is **moderation and payments**, and I would **track cost per artist** from week one." **Offer to send exact figures after checking current prices.** Do not guess numbers on the call.

---

## Part 4: "How do we control screens in remote airports?"

### What it really asks

"Can you think through **device control and reliability** for hardware you do not own?"

### What the candidate said

The screen partner would have **some API or streaming interface** and the team would connect to it. The founder clarified: **partners place the screens, but the platform must handle remote control of them**. The answer stayed general ("we need an interface").

### A stronger answer

```text
Artist uploads art -> moderation -> approved library
Scheduler builds a playlist per screen (time slots, location, rules)
Screen player app (or the network's player) polls: GET /screens/{id}/playlist
   - receives items as signed, expiring URLs; pre-downloads and caches them (works offline)
   - plays on schedule; sends a heartbeat every minute
   - sends proof of play: item, start, end, errors
Control plane shows: online or offline, last heartbeat, current item, errors
Operations: remote refresh, emergency "blank screen" switch, content takedown within minutes
```

**Options to present:**
1. **Use the partner network's API** (fastest to start): you submit approved creatives and schedules; they play them. Ask for their **playback reports**.
2. **Own a lightweight player** (a web page in kiosk mode or a small app) that **pulls** its playlist: **better control and data**, more work.
3. **Hybrid:** start with 1, build 2 once volume justifies it.

**Key points:** devices **pull** (no inbound ports), **offline cache**, **content signing**, **heartbeat and alerts**, **proof of play** (artists and brands will ask for it), and an **emergency stop**.

---

## Part 5: Closing and the next round

- The founder asked for **public samples of work**, quickly, to decide soon. **Say yes and send the same day** with a short note on what **you** built in each. The candidate prepared several public apps and planned to make a private one public.
- The next round is with the **business partner** and is **not technical**: it checks **communication**, because she is not from the same country and language background.
- Good question to ask: "**What does the decision timeline look like, and what would the first month of work be?**" The candidate asked about hiring timeline. Fine; keep it polite and short.

### Lessons the candidate shared (useful for non-technical rounds)

- **These rounds are about trust and clarity,** not algorithms. You **cannot back out of a wrong statement** as you can change an approach in a coding problem. **Say less, say it clearly, and only what you can stand behind.**
- **Avoid rambling.** A structured, short answer shows you can lead a team.
- **The person is looking for someone who can handle the whole product end to end**, and who can **explain it simply**. Pitch exactly that.
- Keep **public samples ready**, and make the founder's follow-up easy.

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| Monthly cost not answered | Use the cost-group table and offer exact figures later |
| Remote screen control stayed general | Give the pull-based player, heartbeat and proof-of-play design |
| Old demo did not load | Test every link just before the call |
| Tool list without a rule | Add "AI drafts, I review and decide" |
| Samples sent late | Have a public portfolio page ready before the call |
| Long spoken answers | Short, structured, and stop |

## Common mistakes

- Giving a timeline but no cost.
- Guessing prices without checking.
- Technical jargon with a non-technical founder.
- Promising automation before moderation is safe.
- No offline plan for devices in the field.
- Not keeping a public portfolio.

## Practice questions (cover the answers, say them aloud)

1. Explain your best product in one plain sentence.
2. Why does a simple-looking app take weeks to build?
3. Which tool do you use at each stage of building, and what is your review rule?
4. How long will a beta take, and what are the weekly milestones?
5. What does the monthly platform cost consist of, and what grows fastest?
6. How do you stop harmful content from reaching a public screen?
7. How does a screen in an airport get its content and report that it played it?
8. What happens when a screen loses internet?
9. What do you send a founder who asks for samples today?
10. How do you answer when you are unsure, in a non-technical round?
