# AI-Assisted Coding Round: Per-Tenant Feature Flags: Long Guide

Interview date: 2026-05-22. A 75-minute **AI-assisted coding round** for a senior engineer. Two interviewers, one of whom runs an AI-first team. The candidate was given a small starter project (FastAPI backend, React with Vite frontend, Docker) and had to **build a feature with an AI coding tool**. The round tests **how you work with the AI** more than the feature itself: planning, documents, tests, review.

Tags: engineering-practices, node-backend-api, ai-llm-agents

Quick version for revision: [2026-05-22-ai-assisted-coding-feature-flags-quick.md](../quick/2026-05-22-ai-assisted-coding-feature-flags-quick.md)

How to read this guide: every section has **What it really asks** (easy words), **A strong answer** (technical), and **What the candidate did / what to add**.

---

## The task as given

> A **multi-tenant B2B SaaS platform** serves many client companies (tenants). Build a way to control which **features** are turned on for each tenant.
> - A **feature flag** is a simple on/off value (for example `dark_mode`).
> - Each flag has a **default state**. A tenant can **override** it. A tenant that has not touched it uses the default.
> - **Backend:** APIs to create a flag (name, description, default), list all flags, get the flags **for one tenant** (with the effective state and whether it is customized), and **set** a tenant's value.
> - **Frontend:** list tenants, click a tenant to see its flags, toggle a flag (calls the API), and **show which flags use the default and which are customized** (gray versus bold).
> - Seed data is in memory. A static HTML file shows the idea, and you do not have to match its look. Use AI tools. You do not have to finish everything.

Words you need:

| Word | Easy meaning |
|---|---|
| **Tenant** | One client company with its own account and data |
| **Multi-tenant** | One system serving many tenants, kept separate |
| **Feature flag** | A switch that turns a feature on or off without a new release |
| **Default vs override** | The value everyone gets, versus a value set for one tenant |
| **Effective value** | The value actually used: the override if it exists, else the default |
| **Spec-driven development** | Write what to build first (a document), then build |
| **TDD** | Write the test first, then the code |
| **BDD** | Describe behavior in user words ("when I click X, Y happens") and test that |
| **Context engineering** | Choosing what information the AI sees, and keeping it small and clear |
| **Sub-agent** | A helper AI session with its own context for one task |

---

## Part 1: The feature itself (what a strong solution looks like)

### Data model

Two small tables (or in-memory maps for this exercise). Do **not** copy the default into every tenant. Store **only overrides**:

```
tenants        (id, name)
feature_flags  (id, name UNIQUE, description, default_enabled, created_at)
tenant_flags   (tenant_id, flag_id, enabled, updated_at,  PRIMARY KEY (tenant_id, flag_id))
```

**Effective value** = override if a row exists, otherwise `default_enabled`. Why store only overrides: if the default changes later, every tenant that never customized it **follows the new default automatically**. If you had copied it, you would have to update thousands of rows, and you could not tell "customized" from "never touched".

### API

| Method and path | Purpose |
|---|---|
| `POST /flags` | Create a flag (name, description, default). Validate: name unique and a safe format. Return `201` |
| `GET /flags` | List all flags |
| `GET /tenants` | List tenants |
| `GET /tenants/{id}/flags` | Each flag with `effective_enabled`, `default_enabled`, `is_customized` |
| `PUT /tenants/{id}/flags/{flagId}` | Set an override `{ "enabled": true }` (idempotent) |
| `DELETE /tenants/{id}/flags/{flagId}` | **Reset to default** (remove the override). A good extra |

Details that earn points:
- **404** for unknown tenant or flag. **409** for a duplicate name. **422** for invalid input (FastAPI and its Pydantic models do this).
- `PUT` is **idempotent**: sending the same value twice gives the same result.
- Return `is_customized` from the server so the UI does not guess.
- Keep the layers apart: **routes**, **service logic** (effective value), **storage** (in-memory now, a database later). Models in their own files, not all in `main.py` (the candidate noted refactoring for later).
- Think ahead: **audit log** (who changed what and when), **caching** reads, **permissions** (who may toggle), **rollout percentage** and **targeting** (not needed now).

### Frontend

- **Components:** `TenantList`, `TenantSelector`, `FlagCard`, `Toggle`, `Badge`. A common layer (button, tabs, container, text), then feature components, then pages.
- **State:** selected tenant, flags for that tenant, loading and error. Fetch on tenant change.
- **Toggle:** **optimistic update** (change the UI at once, call the API, **roll back and show an error** if it fails), or disable the control while the call runs.
- **Visual difference:** default flags gray, customized flags bold with a tag "customized" (do not rely on color alone, add text). Offer a **Reset to default** action.
- **Tests:** component tests that match what the user sees (React Testing Library with Vitest), and a few **end-to-end** flows (Playwright).

**What the candidate did:** read the README carefully and repeated the requirements, asked whether the UI had to match the HTML (no), got the backend running, and used the AI for the code. Backend (all four routes, in memory) and the frontend were built, mostly in the time given.

---

## Part 2: How to work with the AI (the real test)

### What the candidate did, in order

1. **Read the brief and the reference page** himself before prompting.
2. **Started in plan mode:** asked the AI to read the README and the code style of both apps, then write a **`todo.md`** with three parts: product understanding, current status, and to-do items, so work can continue "via separate agents".
3. Reviewed the plan (data model in memory, API list, front-end expectations, styling in plain CSS, how Docker and the proxy work), then ran **one phase at a time**, checking the API in the auto-generated docs page.
4. Asked by the interviewer about **tests**: he had not planned any. The AI added some by default. He then asked the AI to **re-plan the front end with a TDD loop** (write one small behavior test, then minimal code, then refactor, repeated per component), added a test harness (Vitest with a browser-like test environment), and built **common UI primitives first**, then feature components, then app wiring.

### Cross Question 1: "Walk me through your AI workflow. Why a plan file?"

**What it really asks:** "Do you control the AI, or does it control you?"

**A strong answer:**
- **Context is the main skill.** A long chat with many prompts fills the AI's memory, quality drops, and it forgets earlier decisions. So: **small chats, one task each**, and a **written plan** that any new chat (or teammate) can load.
- **Three stages: understand, research and plan, implement** (and then verify). First align on the problem (ask mode). Then have the AI **read the code and write a plan**. Review the plan yourself. Only then let it write code.
- **The plan file is a handoff:** product understanding, a checklist of small tasks, current status. A teammate or a new AI session reads it, sees which boxes are ticked, and continues from the next. Large work becomes **independent slices** several people can take.
- **Ticket systems** (Jira, Linear) can hold the plan and sub-tasks, and agents can post progress as comments, so the **shared memory** survives.
- **Throw away or archive the plan** when the work is done. Keep **durable knowledge** (architecture notes) in the repo, not the to-do list.

**What the candidate said:** this approach and the "do not give many prompts in one chat" lesson, plus how he used it on his own open-source app to bring tests into a project that had none, letting several contributors pick up numbered tasks. Good. Say clearly that you **review the plan**, not just run it.

### Cross Question 2: "Do you use TDD? Pros and cons?"

**What it really asks:** "Do you know why tests matter more when AI writes the code?"

**A strong answer:**
- **Pros with AI:** tests are an **executable spec**. The AI keeps trying until they pass, so you define the boundary once and trust the loop. They also **protect behavior** when later changes would silently break a button or a rule.
- **Cons:** tests written **too early** at too low a level (specific function calls) break when the design changes, so you do the work twice. In an early product, the shape is still moving.
- **A balanced position (what the interviewers endorsed):** write **high-level behavior tests first** ("when the user clicks this tenant, its flags appear"), and unit tests at the small level only when a piece is stable or critical (a shared button, a rule engine). Unit tests written **after** the code by the AI are **hard to review** (they mirror the code). **Behavior tests written before** can be read and approved by a human.
- **BDD and Gherkin:** a style where the behavior is written as plain sentences (*Given* a tenant with the default flag, *When* I toggle it, *Then* it shows as customized). Good for product and QA to read. Many teams write the same idea in code with `describe` and `it`, which is what the candidate does with Playwright.

**What the candidate said:** pros (boundaries for the agent, retry loop), cons (changing product means changing tests, not for early stage everywhere), prefers E2E for flows plus atomic tests for shared components. Honest that he had not practised TDD. Good answer. He did not know the word **Gherkin**: now you do.

### Cross Question 3: "Did you decide the front-end structure (common components, props)?"

**A strong answer:** No plan is complete without the **structure**: pages, containers (layouts), common components with their **props**, and what is reusable versus custom. Ask the AI for this **before** coding, and review it. The candidate had only a to-do checklist and agreed that **a checklist is not a plan**: a real plan has research (what exists), approach (how), then tasks (specific).

### Cross Question 4: What the interviewers taught about plans (worth copying)

- **Research and plan in one step**, in the same AI session, so the planning uses what the research just learned.
- For each plan, force an **alternative plan** and a note on **why the chosen one is better** (trade-offs).
- Then **implement one item at a time**, each with its own small plan, then a **security** pass and a **verification** step.
- The plan is **committed with the ticket** and attached to the **code review**, because with AI the code is too big to review line by line: **most review happens on the plan**, then on the code.
- Missing piece they want: an automatic check that **every line of the diff is accounted for in the plan** (AI is told to build "no more and no less than the plan").
- The team keeps its **wiki inside the repository** as text files, because it is now written for agents as much as for people. Plans live there with a ticket number and a short slug in the name.

---

## Part 3: Where teams struggle now (what the interviewers said)

- **Code is fast, so bottlenecks move.** Upstream: product managers must write enough detail, design, and prioritize. Downstream: **many large merge requests** need human review.
- **Estimation** is harder, because speed varies wildly.
- **Loss of control over quality and maintainability**: "unknown unknowns" later. The answer is plans, tests, review, and docs for agents.
- **Tests:** they want **BDD first** so humans can review intent. Today tests are often written after the code.
- **Candidate's view on review:** use an **AI reviewer** on every pull request (Copilot or a Claude-based reviewer) as a first pass, then a human second look. Not perfect, but it removes many small issues.

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| No test plan until asked | Put tests in the first plan. Say how you will verify before you start |
| Checklist called a plan | Plan = research, approach, alternatives, then tasks |
| No front-end structure planned | Ask the AI for pages, containers, common components and props, and review them |
| Did not know BDD and Gherkin | Learn the terms. BDD = behavior in user words |
| Refactoring "later" | Split models and routes at the start. It is cheap now |
| Several minutes spent on setup (Docker) | Run the app first and check it works. Use the simplest way to run |
| Only forward flow | Add **reset to default** and error handling on toggles |

## Common mistakes

- Copying the default value into every tenant row.
- Returning only the boolean, not whether it is customized.
- One long chat with many prompts.
- Letting the AI write code before you read the plan.
- A to-do list in place of research and design.
- Writing low-level tests before the design settles.
- Unit tests that just copy the code, so nothing is really checked.
- No optimistic-update rollback on failed toggles.
- Merging a huge AI diff without a plan to review it against.

## Practice questions (cover the answers, say them aloud)

1. Design the data model for per-tenant flags. Why store only overrides?
2. List the five API endpoints and the status codes they return.
3. How does the UI know a flag is customized?
4. How do you build the toggle so it feels instant but stays correct?
5. Describe your AI workflow from blank page to merged code.
6. What goes in the plan file, and who can use it?
7. TDD with AI: pros, cons, and what you would do?
8. What is BDD, and what does Gherkin look like?
9. How do you review a very large AI-generated change?
10. What new bottlenecks appear when code writing gets fast?
