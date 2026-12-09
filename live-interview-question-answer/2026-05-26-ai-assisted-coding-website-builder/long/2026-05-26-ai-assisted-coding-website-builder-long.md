# AI-Assisted Full-Stack Round: Website Builder: Long Guide

Interview date: 2026-05-26. A long (about 90 minutes) **AI-assisted full-stack coding round**. The interviewer (a front-end lead who works on a design system and "agentic repositories") gave one product problem: **build a website builder** where users drag and drop components and publish a site. The AI writes most of the code. The candidate **directs** it. Then the interviewer probed **schema change, safe rollout, and guardrails for AI-written code**.

Tags: engineering-practices, ai-llm-agents, react-nextjs-frontend

Quick version for revision: [2026-05-26-ai-assisted-coding-website-builder-quick.md](../quick/2026-05-26-ai-assisted-coding-website-builder-quick.md)

How to read this guide: every section has **What it really asks** (easy words), **A strong answer** (technical), and **What the candidate did / what to add**.

---

## The task as given

> Build a **website builder**: components you can drag and drop to create a website, then publish it. Think of a product that will get **many features over time**, so **every feature must be easy to add**. Use any libraries, **with a reason for each**. Front end and back end. Work **iteratively** toward a final state: build a site and publish it, locally is fine.

What the interviewer is testing:
1. **Scoping** and **extensible design**, not a one-off demo.
2. **Reasons** for every tool choice.
3. **How you steer an AI tool** (spec, phases, review).
4. **Production thinking:** changing a schema when real sites already exist, rollout, testing.
5. **Team guardrails** for AI-generated code.

Words you need:

| Word | Easy meaning |
|---|---|
| **Block / component model** | A page is a list of blocks (heading, paragraph, image, button). Each block has a type and properties |
| **Drag and drop (dnd)** | Moving blocks with the mouse onto the page |
| **ORM** | A library that lets you use database tables as code objects (Drizzle is one) |
| **Sanitize** | Clean user HTML so it cannot carry harmful scripts (XSS) |
| **Feature flag** | A switch that turns a feature on for some users only |
| **Canary release** | Send a small share of real traffic (for example 5 percent) to the new version first |
| **E2E test** | A test that drives the real app in a browser, from the user's side |
| **Schema versioning** | Saving a version number with stored data so old and new shapes can both be handled |
| **Skill / agent / sub-agent** | Reusable instructions / a model that acts with tools / a helper agent given one sub-task with its own context |

---

## Part 1: Scoping and plan (first 25 minutes)

### What the candidate did (good)

- Asked: **who are the users?** (B2C, someone building a portfolio), **landing page?** (skip), **templates?** (skip, start blank), **end to end or step by step?** (iterative).
- Wrote a short **product statement** and **feature list**: a dashboard of created sites, a builder page with a component palette on the left and a canvas on the right, **save**, **copy public link**, **view the published page**.
- Decided routes: `/dashboard`, `/builder/new`, `/builder/[id]` (the published or edit view).
- Chose stack with reasons: **Next.js** (front and back in one), **Tailwind**, **SQLite** (no setup, easy migration) with an **ORM** (Drizzle, "fast and simple"), **drag-and-drop library**, **Vitest** for unit tests, **sanitize-html** for safety.
- **Spec-driven:** asked the AI for a **phased plan** (scaffold, API, dashboard, builder, publish, polish) written in a markdown spec, and ran **one phase at a time**, reading each result.
- Spotted that a long chat was getting heavy ("over the context limit, it might hallucinate") and **started a new chat** for the next task. That is good practice.
- At about minute 40, showed a **working** site: create, edit, save, publish, copy link, view.

### A strong answer for "extensible from day one"

The interviewer's key line: "every feature should be easy to add." The design that answers it:

- **Store a page as a document of blocks** (JSON), not as raw HTML:

```json
{
  "schemaVersion": 1,
  "blocks": [
    { "id": "b1", "type": "heading",   "props": { "text": "My blog", "level": 1 } },
    { "id": "b2", "type": "paragraph", "props": { "text": "Hello" } },
    { "id": "b3", "type": "button",    "props": { "label": "Read", "href": "/blog" } }
  ]
}
```

- A **block registry**: one entry per block type with `{ type, defaultProps, Editor component, Renderer component, validate(props) }`. **Adding a block = adding one entry.** Nothing else changes.
- The **same renderer** draws the editor preview and the published page (so what you see is what is published).
- Validate props with a **schema** (for example a Zod schema) on save, so bad data never reaches the database.
- **Sanitize** any text or HTML before saving and again before rendering (allow-list of tags).
- **One module per concern:** `blocks/`, `editor/`, `publish/`, `api/`. A new feature goes in its own folder.
- **Database:** `users`, `websites (id, owner_id, title, document_json, schema_version, status, created_at, updated_at, published_at)`. SQLite for a demo, Postgres in production (an ORM makes the switch small, as the candidate said).

**What the candidate said:** websites table with a JSON content, "like Notion blocks", an ORM so moving from SQLite to a hosted database is easy. Good. The explicit **block registry** and **schemaVersion** are the extra points (see Part 3).

### The time split to aim for in a 90-minute round

| Minutes | Step |
|---|---|
| 0 to 10 | Scope questions, product statement, feature list |
| 10 to 20 | Stack with reasons, spec, phased plan |
| 20 to 50 | Phases 1 to 4: scaffold, API, dashboard, builder, publish. **Run after each** |
| 50 to 65 | Interviewer adds a feature (here: login so the editor is private, public page open to all) |
| 65 to 90 | Discussion: schema change, rollout, guardrails, questions |

The candidate stayed close to this and added the interviewer's login request in about 12 minutes, with a new `users` table, an `author_id` column and password hashing.

---

## Part 2: The feature the interviewer asked for (authentication)

> "Add very basic authentication (username and password). I should see my own sites to edit; opening the public link in a private window must show the **published** site."

**A strong implementation plan (what the candidate built, tidied):**
- `users (id, username UNIQUE, password_hash)`. **Hash with bcrypt or argon2.** Never store a plain password. Never a fast hash.
- **Session cookie:** `HttpOnly`, `Secure`, `SameSite=Lax`. Not `localStorage` (readable by any script).
- `websites.author_id` links each site to its owner. **Existing rows** (made before accounts) need a **backfill** or are hidden until claimed. The candidate noticed this.
- **Two views of the same URL:** the page checks "is the visitor logged in **and** the author of this site?" Only then show the editor navigation. Everyone else gets the **published page only**.
- **Authorization on the API:** every update or delete checks `author_id = current user`. The UI check is only for looks.
- Basic extras: validate the username, **rate limit** login attempts, generic error message ("wrong username or password"), **CSRF** protection for cookie sessions.
- Do not add email verification or reset flows in a demo, but say they are next.

---

## Part 3: Production questions (the deep dive)

### Cross Question 1: "Which features would you add first, and what is the minimum to productionize?"

**What it really asks:** "Can you prioritize like a product-minded engineer?"

**A strong answer, with reasons:**
1. **Reorder blocks** (drag to rearrange). Without it the builder is barely usable.
2. **Layout** (side by side blocks, columns, grid). The page looks "bland" if everything stacks.
3. **Authentication and ownership.** A real product needs accounts.
4. Then: **styling** (fonts, colors, a mini design system), **links and navigation**, **SEO metadata** per site, **asset upload** (images need storage), **landing page**, **custom domains**, **rate limiting**, **version history**, **preview mode**, **user-made components**, **one-click deploy**.
5. **Rule:** impact on the user's core job first (build and publish a good page), then safety (auth, rate limit), then growth features.

The candidate gave this order (reorder, layout, auth) and listed the rest as later. Good. He also named **rate limiting** (stop one client from taking the server down), and **version history like Notion**.

### Cross Question 2: "To add layouts, what changes in the schema?"

**What it really asks:** "How do you model nesting?"

**A strong answer:**
- Today the document is a **flat list**. Layout needs a **tree**: a **container** block (flex or grid) that has **children**.
- Two ways:
  1. **Nested children** inside the block: `{ type: "row", props: {...}, children: [ ... ] }`. Natural for rendering, easy to copy a section.
  2. **Flat list with `parentId`** and an `order`: easy to move blocks between parents with small updates. The candidate described this one.
- Both need **recursive rendering** (a block renders its children) and **layout props** (direction, gap, columns, alignment).
- Keep the existing **flat list valid**: **a block with no parent is at the root.** So old documents still work with **no change** (this is the key to the next question).

### Cross Question 3: "Existing customers already have sites in the old shape. How do you ship the layout feature without breaking them?"

**What it really asks:** "Do you know backward-compatible data changes? This took the interviewer several tries to get to, because the candidate talked about rollout and testing first."

**A strong answer: two separate things, the data change and the release.**

**A. Make the data change backward compatible**
- **Additive only:** add the new optional field (`parentId`, `children`). **Do not remove or rename** old fields. Old rows with no `parentId` are simply **root level blocks**.
- **Version the document:** `schemaVersion: 1` for old, `2` for new. Missing means 1.
- **Renderer supports both**: `if (version === 1) treat flat list as root children`. Or **upcast on read:** a function `migrateV1toV2(doc)` runs in memory when an old document is loaded, so the rest of the code only knows the new shape.
- **Write back lazily:** when a user edits and saves, store as version 2. Old sites never touched stay as they are, and still render.
- **Optional batch migration** later, run in small batches, with a backup, after you are sure.
- **Expand then contract** (the safe pattern): (1) expand: add the new field, code reads both; (2) migrate data; (3) contract: remove old support only after all data is moved and a quiet period has passed.
- **The interviewer's real-world note:** in a large organization, old schemas are **deprecated, not removed**, and **both versions keep working** (`document.v1` and `document.v2` side by side).

**B. Release it safely**
- **Test with old data:** keep **fixture documents of every past version** and run them through the renderer in tests (golden-file or snapshot tests). A failing fixture blocks the merge.
- **E2E tests** on real flows (open an old site, edit, save).
- **Feature flag:** layout blocks are visible only to a share of users (5 to 10 percent, or new sites only). Watch error logs. Widen slowly. This is what the candidate meant by "A/B test", and the interviewer corrected the name: it is a **feature flag**, an A/B test is for measuring which version is better.
- **Canary release:** send about 5 percent of traffic to the new build for a few hours and watch **error rates** (for example in an error tracker). Roll back if errors rise.
- **Rollback plan:** because the change is additive, the old code can still read the new documents? Not always: **old code reading a v2 document may crash.** So release in order: first deploy the **reader** that understands v2, **then** let the editor write v2.

**What the candidate said:** A/B test and feature flag at 5 to 10 percent, e2e tests, smoke tests with sample websites of different kinds, "hotfix if it breaks in production", and "the new schema will override the old one" (which the interviewer challenged: the old data **stays in the database in the old shape**). The missing answer is part A: **additive change, version number, read both, lazy upgrade.**

### Cross Question 4: "A new engineers join and use AI heavily. What guardrails keep code quality?"

**What it really asks:** "How do you keep quality when code is produced fast by many people and by tools?"

**A strong answer, as layers:**

| Layer | What | Why |
|---|---|---|
| **Instructions in the repo** | A short `AGENTS.md` or similar file: architecture rules, folder structure, naming, how to run tests, what never to do | Every AI tool and every new person gets the same rules |
| **Static checks** | **Lint, type check, formatter, import-boundary rules**, dead-code and unused-export detection (**pruning**) | Catches problems instantly and cheaply. AI often leaves unused code after a rewrite |
| **Tests** | Unit tests for logic, **E2E for key flows**, fixtures for every schema version | A rule like "no new function without a test" |
| **CI gate** | All of the above run on every pull request. Red means no merge | Humans cannot be the only gate |
| **Automated review** | An AI review bot that comments on each pull request using your guidelines. **Humans still approve** | Fast first pass, consistent |
| **Small pull requests** | One change at a time, easy to read | Large AI diffs hide bugs |
| **Rollout safety** | Feature flags, canary, error monitoring | A bug that escapes should be small and quick to reverse |
| **Ownership** | A human owns each area (CODEOWNERS) | Someone is accountable |

The candidate named: **linting, pruning of unused code, git actions (CI), a code-review model, tests, and repo-specific agents or skills that write tests next to new code.** Good coverage.

### Cross Question 5: "Skills vs agents vs sub-agents."

**What it really asks:** "Do you understand the vocabulary of AI coding tools?" (Meanings vary a little between tools. These are the common ones.)

**A strong answer:**
- **Agent:** a model running in a **loop** with **tools** (read files, edit, run commands) that decides the next step until the task is done. It has a role or persona and instructions.
- **Skill:** a **packaged set of instructions** (and sometimes scripts or templates) for **one repeatable task**, loaded **on demand**. Example: "how we write a unit test in this repo". It is know-how, not a decision-maker.
- **Sub-agent:** a **separate agent** that the main agent hands a **sub-task**. It runs with **its own context window**, does the work, and **returns a summary**. Good for **parallel** work (read repo A and repo B at once) and to **keep the main context small**.
- **When to use which:** a **repeatable procedure** = **skill**. A **role that decides and acts** = **agent**. A **big job that can be split or that would flood the context** = **sub-agents**.
- Example: "write unit tests" is best as a **skill** the agent calls. "Review security" can be a **sub-agent** with a read-only toolset.

**What the candidate said:** "An agent is the brain, a skill is a tool like React or Redux, sub-agents delegate parallel parts." The brain and parallel parts are fine. The **React/Redux comparison is wrong**: a skill is closer to a **reusable how-to** the agent loads, not a library. And the interviewer asked twice, "when skill vs agent?", so have the rule above ready.

---

## About the interviewer's team (what was said)

- Most teams now run **AI-first workflows**: humans act as **orchestrators** and focus on **architecture and system design**; **execution is mostly done by AI agents**.
- They track an internal **"AI score"** per codebase (how good the context, tests and E2E coverage are).
- Their **release layers:** unit and E2E tests before merge, **canary at 5 percent for a few hours** while watching error rates, and, for shared documents, **keeping both old and new schemas supported** (deprecate, do not delete).
- They are adding **automated pull-request reviews with guardrails**, aiming at "self-maintained" repositories.

**To prepare for a similar round:** practice writing a spec and a phased plan, keep your own checklist, learn a block or tree document model, and be able to explain schema migration and feature flags in plain words.

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| "New schema overrides the old" | Old documents stay in the database. Make the change additive, add `schemaVersion`, read both, upgrade on save |
| Called the feature rollout an "A/B test" | A **feature flag** limits exposure. An A/B test measures which version wins |
| Spent the answer on rollout and testing | Answer the **exact** question first (how both shapes work), then add rollout |
| Skill explained as "React and Redux" | A skill is a reusable how-to loaded on demand. An agent decides and acts. A sub-agent has its own context |
| Not sure what a database library was | Fine to say so, then read the doc together with the AI ("it is an ORM, fast and simple") |
| Registry idea implicit | Say it: "adding a block type is adding one registry entry" |
| Rate limiting and security mentioned late | List security early: sanitize, auth checks on the server, rate limits |

## Common mistakes

- Storing pages as raw HTML instead of a typed block document.
- Changing the data shape in place with no version number.
- Assuming old rows will "just be overridden".
- Checking permissions only in the UI.
- Saving passwords with a fast hash or in plain text, or tokens in `localStorage`.
- Skipping sanitization of user content.
- One very long chat with the AI until it loses track.
- Merging AI code without lint, tests and review.
- Mixing up feature flag, A/B test and canary.
- Confusing skills, agents and sub-agents.

## Practice questions (cover the answers, say them aloud)

1. What do you ask first when told "build a website builder"?
2. How is a page stored, and how does a new block type get added?
3. Why SQLite and an ORM for the demo, and what changes in production?
4. How do you build login so private edit and public view share one URL safely?
5. List the first five features in order, with reasons.
6. How does the schema change to support layouts?
7. How do old sites keep working after that change? (version, additive, read both, upgrade on save)
8. Feature flag, A/B test, canary: what is each for?
9. Which guardrails keep AI-written code safe in a team?
10. Skill vs agent vs sub-agent: when to use each?
