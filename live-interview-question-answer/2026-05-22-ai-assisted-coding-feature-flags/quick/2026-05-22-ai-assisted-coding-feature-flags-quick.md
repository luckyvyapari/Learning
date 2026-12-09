# AI-Assisted Coding Round: Per-Tenant Feature Flags: Quick Guide

Interview date: 2026-05-22. Fast revision. Full explanation: [2026-05-22-ai-assisted-coding-feature-flags-long.md](../long/2026-05-22-ai-assisted-coding-feature-flags-long.md).

Tags: engineering-practices, node-backend-api, ai-llm-agents

## Main question
Build **per-tenant feature flags** (FastAPI plus React) with an AI tool: create and list flags, get a tenant's flags, set a tenant's value, and show default versus customized. Interviewers watch **how you work with the AI**.

**Answer in one line:** store **only overrides**, effective value = override or default, build from a **reviewed plan file**, tests in the plan, one phase at a time.

## Design in short
- Tables: `tenants`, `feature_flags (default_enabled)`, `tenant_flags (tenant_id, flag_id, enabled)`.
- API: `POST /flags`, `GET /flags`, `GET /tenants/{id}/flags` (effective, default, **is_customized**), `PUT /tenants/{id}/flags/{flagId}`, `DELETE` to reset.
- Codes: `201`, `404`, `409`, `422`. PUT is idempotent.
- UI: tenant list, flag cards, **optimistic toggle with rollback**, gray default, bold plus "customized" tag.

## AI workflow to say
Read the brief, plan mode, AI reads the code and writes a plan file (understanding, status, tasks), review it, build one phase at a time, run and check, small chats.

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | Why a plan file? | Context is the skill. Small chats, written handoff, teammates or new sessions continue from the next unchecked task |
| 2 | TDD with AI? | Tests are an executable spec and the AI loops until green. Too-early low-level tests break when design moves. Write **high-level behavior tests first**, unit tests for stable shared pieces |
| 3 | BDD and Gherkin? | Behavior in user words: Given, When, Then. Can be written as code with `describe` and `it` |
| 4 | Front-end structure? | Plan pages, containers, common components and props first. A checklist is not a plan |
| 5 | What makes a good plan? | **Research, approach, an alternative with why not, then tasks.** Same session for research and plan. Commit it with the ticket |
| 6 | Reviewing big AI changes? | Review the **plan** first, then the code. Check every diff line maps to the plan. AI reviewer first pass, human second |
| 7 | New bottlenecks? | Product detail and design upstream, merge request review downstream, estimation, loss of code control |

## What went wrong in the interview
- No tests in the plan until asked.
- A to-do list instead of a research-and-plan document.
- No front-end structure defined.
- Did not know BDD and Gherkin.
- Refactoring left for later.

## Words in 10 seconds
- **Override:** a tenant-specific value.
- **Effective value:** override if present, else default.
- **Optimistic update:** change UI first, roll back on failure.
- **Context engineering:** controlling what the AI sees.
- **Plan mode:** AI plans, does not edit.

## Say-it-aloud rules
1. Read the brief and repeat the requirements.
2. Plan first, with tests and structure.
3. Review the plan before code.
4. Small prompts, small chats, run after each phase.
5. Store overrides, not copies.
6. Say how you verify.

## Mistakes to avoid
- Copying defaults into every tenant.
- One long chat.
- Code before plan review.
- Tests that mirror the code.
- No rollback on failed toggle.
- Huge diff, no plan to check it against.
