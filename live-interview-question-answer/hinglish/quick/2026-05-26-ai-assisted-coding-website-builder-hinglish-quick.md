# AI-Assisted Full-Stack Round (Hinglish): Website Builder: Quick Guide

Interview date: 2026-05-26. Tez revision. Poori explanation: [hinglish long](../long/2026-05-26-ai-assisted-coding-website-builder-hinglish-long.md) | English: [quick](../../2026-05-26-ai-assisted-coding-website-builder/quick/2026-05-26-ai-assisted-coding-website-builder-quick.md)

Tags: engineering-practices, ai-llm-agents, react-nextjs-frontend

## Main question
AI coding tool ke saath **website builder** banao: components drag and drop, save, publish. Har future feature jodna aasaan ho. Har library ki wajah do. Phir: layouts ke liye schema badlo, safely ship karo, AI code ki quality rakho.

**Ek line mein jawab:** sawalon se scope, pages ko **versioned block document** mein store, blocks ko **registry** se jodo, phases mein build aur har ke baad chalao, data changes **additive aur schema version ke saath**, release **flags, canary aur tests** se.

## Interviewer kya test karta hai
Scoping, extensible design, **AI ko steer karna** (spec, phases, review), **backward-compatible data change**, AI code ke liye **guardrails**.

## 90-minute plan
0 se 10 scope. 10 se 20 stack aur phased spec. 20 se 50 build aur har phase chalao. 50 se 65 auth jodo. 65 se 90 discussion.

## Design chhote mein
- Page = JSON `{ schemaVersion, blocks: [{ id, type, props }] }`, raw HTML nahi.
- **Block registry:** naya block = ek entry (defaults, editor, renderer, validate).
- Editor aur published page ke liye wahi renderer.
- Schema se validate, content **sanitize**.
- Tables: `users`, `websites (owner_id, document_json, schema_version, status)`.

## Cross questions: candidate ne kya kaha aur behtar jawab

| # | Sawal | Candidate ne kya kaha | Behtar / strong jawab |
|---|---|---|---|
| 1 | Pehle features? | Reorder, layout, auth, baaki baad mein. Rate limiting, version history ka naam | Reorder, layout, auth, phir styling, assets, SEO, custom domain, rate limit, version history. Pehle core job, phir safety |
| 2 | Private edit, public view ka auth? | `users` table, `author_id`, password hash, login ke baad hi editor nav | **bcrypt ya argon2**, **HttpOnly session cookie**, **server par owner check**, purani rows backfill, login rate limit, CSRF |
| 3 | Layouts ke liye schema? | `parentId` aur order wala flat approach | Flat list **tree** banti hai: `children` ya `parentId` plus order. **Parent nahi = root**, isliye purane docs chalte hain |
| 4 | Purani sites change ke baad? | "Naya schema purane ko override karega" (galat) | **Sirf additive**, `schemaVersion`, dono padho ya **read par upcast**, **save par upgrade**, expand then contract. Purana data purane shape mein rehta hai |
| 5 | Safe release? | A/B test aur feature flag 5 se 10 percent, e2e, smoke tests, hotfix | **Har version ke fixtures**, **E2E**, **feature flag**, **canary** 5 percent errors dekhte hue, rollback. Writer se pehle reader deploy |
| 6 | AI code ke guardrails? | Linting, pruning, git actions, review model, tests, repo agents | `AGENTS.md` rules, lint aur types, dead code pruning, tests, CI gate, AI review bot plus human approval, chhote PRs, code owners |
| 7 | Skill vs agent vs sub-agent? | "Agent brain, skill React ya Redux jaisa tool, sub-agent parallel" | **Skill:** zaroorat par load hone wala how-to. **Agent:** tools ke saath loop, decide aur act. **Sub-agent:** apna context, parallel, summary return |

## Is interview se behtar karne ke points
- "Naya schema purane ko override" galat. Purana data rehta hai. Version plus dono padho.
- Feature flag A/B test nahi hai.
- Pehle exact sawal ka jawab, phir rollout.
- Skill "React jaisa" nahi. Yeh load hone wala how-to hai.
- "Registry" zor se bolo.
- Sanitize, server auth aur rate limits jaldi batao.

## 10 second mein words
- **Feature flag:** kuch users ko feature dikhane ka switch.
- **Canary:** nayi build par traffic ka chhota hissa.
- **Upcast:** padhte samay purane data shape ko memory mein naya banana.
- **Expand then contract:** naya jodo, migrate, purana sabse aakhir mein hatao.
- **ORM:** tables code objects ki tarah.
- **Sanitize:** harmful HTML hatana.

## Zor se bolne ke rules
1. Pehle paanch sharp sawal.
2. Prompt karne se pehle spec aur phases likho.
3. Har phase ke baad chalao. Context lamba ho to nayi chat.
4. Har library ki wajah do.
5. Schema change: additive, versioned, dono padhe ja sakein.
6. Guardrail layers ke naam lo.
