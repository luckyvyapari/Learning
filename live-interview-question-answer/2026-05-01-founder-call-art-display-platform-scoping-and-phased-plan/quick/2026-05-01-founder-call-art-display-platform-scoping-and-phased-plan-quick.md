# Founder Call: Scoping an Art-Display Platform and Writing a Phased Plan: Quick Guide

Interview date: 2026-05-01. Fast revision. Full explanation and sample plan: [2026-05-01-founder-call-art-display-platform-scoping-and-phased-plan-long.md](../long/2026-05-01-founder-call-art-display-platform-scoping-and-phased-plan-long.md).

Tags: product-management, system-design

## Main question
A founder describes a new platform (artists subscribe, upload art, art shows on public screens). "How would you execute it? What ideas would you add?" Follow-up: a written phased plan.

**Answer in one line:** **ask first** (goal, budget, first venue), **name the risks** (moderation, screen reliability, proving value), then give a **phased plan with demos and time ranges** and a few **product ideas**.

## Phases in short
0. Discovery (1 week). 1. Sign-up, billing, upload (2 to 3). 2. Moderation (1 to 2). 3. Template and QR (1). 4. Admin and scheduling (2 to 3). 5. Screen player pilot (2). 6. Analytics (1 to 2). 7. Hardening and launch (1 to 2). 8. Mobile later.

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | What does end to end mean? | Design, front end, back end, database, deploy, payments, analytics, and business tasks |
| 2 | Who pays and why? | Artists subscribe for exposure. QR is informational |
| 3 | Is there PMF? | No. Start from scratch, so pilot and measure |
| 4 | Biggest risk? | Content moderation. One bad image ends the business |
| 5 | Stack? | Next.js, TypeScript, Postgres, object storage and CDN, payment provider with webhooks, API in FastAPI or Node |
| 6 | Screens offline? | Player pulls playlist, caches it, sends heartbeat |
| 7 | Count QR scans? | Tracked redirect link, then forward to the artist site |
| 8 | Ideas to add? | Artist dashboard, smart scheduling, themed playlists, template auto-layout, artist page |
| 9 | Plan promised when? | Take time. Founder wants quality, not speed |

## What went wrong
- Called it "a simple landing page in one prompt".
- Talked tools before user value.
- Moderation raised late.
- No time estimates yet.

## Words in 10 seconds
- **PMF:** people really want and pay.
- **MVP:** smallest proof.
- **Moderation:** checking uploads.
- **Webhook:** service calls your server.
- **CDN:** fast image delivery.

## Say-it-aloud rules
1. Ask before you propose.
2. Never shrink the founder's idea.
3. Raise moderation first.
4. Every phase ends in a demo.
5. Ranges and assumptions, not promises.
6. Value first, stack second.

## Mistakes to avoid
- Storing card data.
- No offline mode for screens.
- One giant phase.
- Skipping budget and goal questions.
- Tools instead of outcomes.
