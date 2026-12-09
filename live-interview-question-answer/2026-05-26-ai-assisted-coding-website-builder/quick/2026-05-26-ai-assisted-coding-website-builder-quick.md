# AI-Assisted Full-Stack Round: Website Builder: Quick Guide

Interview date: 2026-05-26. Fast revision. Full explanation: [2026-05-26-ai-assisted-coding-website-builder-long.md](../long/2026-05-26-ai-assisted-coding-website-builder-long.md).

Tags: engineering-practices, ai-llm-agents, react-nextjs-frontend

## Main question
Build a **website builder** with an AI coding tool: drag and drop components, save, publish. Every future feature must be easy to add. Give a reason for each library. Then: change the schema for layouts, ship it safely, keep AI code high quality.

**Answer in one line:** scope with questions, store pages as a **versioned block document**, add blocks through a **registry**, build in phases and run after each, make data changes **additive with a schema version**, release with **flags, canary and tests**.

## What the interviewer tests
Scoping, extensible design, **steering the AI** (spec, phases, review), **backward-compatible data change**, **guardrails** for AI code.

## 90-minute plan
0 to 10 scope. 10 to 20 stack and phased spec. 20 to 50 build and run each phase. 50 to 65 add auth. 65 to 90 discussion.

## Design in short
- Page = JSON `{ schemaVersion, blocks: [{ id, type, props }] }`, not raw HTML.
- **Block registry:** new block = one entry (defaults, editor, renderer, validate).
- Same renderer for editor and published page.
- Validate with a schema, **sanitize** content.
- Tables: `users`, `websites (owner_id, document_json, schema_version, status)`.

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | First features? | Reorder, layout, auth, then styling, assets, SEO, custom domain, rate limit, version history. Core user job first, then safety |
| 2 | Auth for private edit, public view? | `users` with **bcrypt or argon2**, **HttpOnly session cookie**, `author_id` on sites, **server checks owner**, backfill old rows, rate limit login, CSRF |
| 3 | Schema for layouts? | Flat list becomes a **tree**: container block with `children`, or `parentId` plus order. No parent = root |
| 4 | Old sites after the change? | **Additive only**, `schemaVersion`, renderer reads both or **upcasts on read**, **upgrade on save**, expand then contract. Old data stays in old shape |
| 5 | Safe release? | **Fixtures of every version** in tests, **E2E**, **feature flag** at 5 to 10 percent, **canary** 5 percent watching errors, rollback. Deploy the reader before the writer |
| 6 | Guardrails for AI code? | `AGENTS.md` rules, lint and types, dead code pruning, tests, CI gate, AI review bot plus human approval, small PRs, flags, code owners |
| 7 | Skill vs agent vs sub-agent? | **Skill:** reusable how-to loaded on demand. **Agent:** model in a loop with tools that decides and acts. **Sub-agent:** own context for a sub-task, parallel, returns a summary |

## What to improve from this interview
- "New schema overrides old": wrong. Old data stays. Use version plus read both.
- Feature flag is not an A/B test.
- Answer the exact question first, then add rollout.
- A skill is not "like React". It is a loaded how-to.
- Say "registry" out loud.
- Mention sanitize, server auth and rate limits early.

## Words in 10 seconds
- **Feature flag:** switch to show a feature to some users.
- **Canary:** small share of traffic on the new build.
- **Upcast:** convert old data shape to new in memory when read.
- **Expand then contract:** add new, migrate, remove old last.
- **ORM:** tables as code objects.
- **Sanitize:** strip harmful HTML.

## Say-it-aloud rules
1. Five sharp questions first.
2. Write a spec and phases before prompting.
3. Run after every phase. New chat when context gets long.
4. Give a reason for every library.
5. Schema change: additive, versioned, both readable.
6. Name the guardrail layers.

## Mistakes to avoid
- Pages stored as raw HTML.
- Data shape changed in place, no version.
- Permission checks only in the UI.
- Weak password hash, token in `localStorage`.
- No tests on old data.
- Mixing up flag, A/B test, canary.
- Merging AI code without CI and review.
