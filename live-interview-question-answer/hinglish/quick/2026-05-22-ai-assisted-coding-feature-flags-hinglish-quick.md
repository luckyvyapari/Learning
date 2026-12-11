# AI-Assisted Coding Round (Hinglish): Per-Tenant Feature Flags: Quick Guide

Interview date: 2026-05-22. Tez revision. Poori explanation: [hinglish long](../long/2026-05-22-ai-assisted-coding-feature-flags-hinglish-long.md) | English: [quick](../../2026-05-22-ai-assisted-coding-feature-flags/quick/2026-05-22-ai-assisted-coding-feature-flags-quick.md)

Tags: engineering-practices, node-backend-api, ai-llm-agents

## Main question
AI tool se **per-tenant feature flags** (FastAPI plus React) banao: flags create aur list, tenant ke flags lo, tenant ki value set karo, aur default vs customized dikhao. Interviewers dekhte hain **AI ke saath kaise kaam karte ho**.

**Ek line mein jawab:** **sirf overrides** store, effective value = override ya default, **review kiye plan file** se build, plan mein tests, ek samay mein ek phase.

## Design chhote mein
- Tables: `tenants`, `feature_flags (default_enabled)`, `tenant_flags (tenant_id, flag_id, enabled)`.
- API: `POST /flags`, `GET /flags`, `GET /tenants/{id}/flags` (effective, default, **is_customized**), `PUT /tenants/{id}/flags/{flagId}`, reset ke liye `DELETE`.
- Codes: `201`, `404`, `409`, `422`. PUT idempotent.
- UI: tenant list, flag cards, **rollback ke saath optimistic toggle**, default gray, customized bold plus "customized" tag.

## Bolne ke liye AI workflow
Brief padho, plan mode, AI code padhta hai aur plan file likhta hai (understanding, status, tasks), review karo, ek samay mein ek phase build, chalao aur check, chhoti chats.

## Cross questions: candidate ne kya kaha aur behtar jawab

| # | Sawal | Candidate ne kya kaha | Behtar / strong jawab |
|---|---|---|---|
| 1 | Plan file kyun? | Ek chat mein bahut prompts nahi. Apne open-source app mein numbered tasks se contributors ko kaam diya | Context main skill hai. Chhoti chats, likha handoff, teammates ya nayi sessions agle unchecked task se jaari rakhte hain. Plan review karo |
| 2 | AI ke saath TDD? | Fayde: agent ki boundaries, retry loop. Nuksan: product badalta hai to tests badalte hain. E2E flows plus atomic shared tests pasand. TDD practice nahi kiya | Tests executable spec hain, AI green tak loop karta hai. Jaldi low-level tests design hilne par tootte hain. **Pehle high-level behavior tests**, stable shared pieces ke liye unit tests |
| 3 | BDD aur Gherkin? | Gherkin shabd nahi jaana | User ke shabdon mein behavior: Given, When, Then. `describe` aur `it` ke saath code mein bhi likh sakte hain |
| 4 | Front-end structure? | Sirf to-do checklist. Maana ki checklist plan nahi | Coding se pehle pages, containers, common components aur props plan karo. Checklist plan nahi hai |
| 5 | Achha plan kaisa? | Interviewers ne sikhaya, candidate ne sunkar maana | **Research, approach, alternative aur kyun nahi, phir tasks.** Research aur plan ek hi session mein. Ticket ke saath commit |
| 6 | Bade AI changes ka review? | Har pull request par AI reviewer, phir human | Pehle **plan** review, phir code. Har diff line plan se map ho. AI reviewer pehle, human doosre |
| 7 | Naye bottlenecks? | Interviewers ne bataye | Upstream product detail aur design, downstream merge request review, estimation, code par control kho dena |

## Interview mein kya galat gaya
- Poochhne tak plan mein tests nahi.
- Research-aur-plan document ki jagah to-do list.
- Front-end structure define nahi.
- BDD aur Gherkin nahi jaante the.
- Refactoring baad ke liye chhodi.

## 10 second mein words
- **Override:** tenant-specific value.
- **Effective value:** override ho to wo, warna default.
- **Optimistic update:** pehle UI badlo, fail par rollback.
- **Context engineering:** AI ko kya dikhe control karna.
- **Plan mode:** AI plan karta hai, edit nahi.

## Zor se bolne ke rules
1. Brief padho aur requirements dohrao.
2. Pehle plan, tests aur structure ke saath.
3. Code se pehle plan review.
4. Chhote prompts, chhoti chats, har phase ke baad chalao.
5. Overrides store karo, copies nahi.
6. Bolo kaise verify karoge.

## Mistakes jo avoid karni hain
- Defaults ko har tenant mein copy karna.
- Ek lambi chat.
- Plan review se pehle code.
- Aise tests jo code ki copy hain.
- Failed toggle par rollback nahi.
- Bada diff, jiske against check karne ka plan nahi.
