# AI-Assisted Coding Round (Hinglish): Per-Tenant Feature Flags: Long Guide

English version: [long](../../2026-05-22-ai-assisted-coding-feature-flags/long/2026-05-22-ai-assisted-coding-feature-flags-long.md) | Quick: [hinglish quick](../quick/2026-05-22-ai-assisted-coding-feature-flags-hinglish-quick.md)

Interview date: 2026-05-22. Senior engineer ke liye 75 minute ka **AI-assisted coding round**. Do interviewers, jisme se ek AI-first team chalata hai. Candidate ko chhota starter project mila (FastAPI backend, Vite ke saath React frontend, Docker) aur **AI coding tool se ek feature banana** tha. Round feature se zyada **AI ke saath kaam kaise karte ho** test karta hai: planning, documents, tests, review.

Tags: engineering-practices, node-backend-api, ai-llm-agents

## Guide kaise padhein
Har sawal mein teen hisse: **Candidate ne kya jawab diya** (asli interview se), **Ek strong answer**, aur **Farq / kya jodna hai**.

---

## Diya gaya task

> **Multi-tenant B2B SaaS platform** kai client companies (tenants) ko serve karta hai. Aisa tareeka banao jo control kare har tenant ke liye kaun se **features** on hain.
> - **Feature flag** simple on/off value hai (jaise `dark_mode`).
> - Har flag ka ek **default state** hai. Tenant use **override** kar sakta hai. Jis tenant ne chhua nahi wo default use karta hai.
> - **Backend:** flag banane (name, description, default), saare flags list karne, **ek tenant ke** flags lene (effective state aur customized hai ya nahi ke saath), aur tenant ki value **set** karne ke APIs.
> - **Frontend:** tenants list, tenant par click karke uske flags dekho, flag toggle karo (API call), aur **dikhao kaun se flags default hain aur kaun se customized** (gray vs bold).
> - Seed data memory mein hai. Static HTML file idea dikhati hai, uska look match karna zaroori nahi. AI tools use karo. Sab khatam karna zaroori nahi.

Words jo chahiye:

| Word | Easy matlab |
|---|---|
| **Tenant** | Ek client company jiska apna account aur data hai |
| **Multi-tenant** | Ek system kai tenants ko serve karta hai, alag rakhe hue |
| **Feature flag** | Switch jo bina naye release ke feature on ya off karta hai |
| **Default vs override** | Value jo sabko milti hai, vs ek tenant ke liye set ki gayi value |
| **Effective value** | Asal mein use hone wali value: override ho to wo, warna default |
| **Spec-driven development** | Pehle kya banana hai (document) likho, phir banao |
| **TDD** | Pehle test likho, phir code |
| **BDD** | Behavior user ke shabdon mein batao ("jab main X click karun, Y hota hai") aur use test karo |
| **Context engineering** | Tay karna ki AI ko kaun si jankari dikhe, aur use chhota aur saaf rakhna |
| **Sub-agent** | Ek task ke liye apne context wala helper AI session |

---

## Part 1: Feature khud (strong solution kaisa dikhta hai)

### Data model

Do chhote tables (ya is exercise ke liye memory maps). Default ko har tenant mein **copy mat karo**. Sirf **overrides** store karo:

```
tenants        (id, name)
feature_flags  (id, name UNIQUE, description, default_enabled, created_at)
tenant_flags   (tenant_id, flag_id, enabled, updated_at,  PRIMARY KEY (tenant_id, flag_id))
```

**Effective value** = row ho to override, warna `default_enabled`. Sirf overrides kyun: agar default baad mein badle to har tenant jisne customize nahi kiya **apne aap naya default follow karta hai**. Copy karte to hazaaron rows update karni padti, aur "customized" ko "kabhi chhua nahi" se alag nahi bata paate.

### API

| Method aur path | Kaam |
|---|---|
| `POST /flags` | Flag banao (name, description, default). Validate: name unique aur safe format. `201` return |
| `GET /flags` | Saare flags list |
| `GET /tenants` | Tenants list |
| `GET /tenants/{id}/flags` | Har flag `effective_enabled`, `default_enabled`, `is_customized` ke saath |
| `PUT /tenants/{id}/flags/{flagId}` | Override set karo `{ "enabled": true }` (idempotent) |
| `DELETE /tenants/{id}/flags/{flagId}` | **Default par reset** (override hatao). Achha extra |

Points jo marks dilate hain:
- Unknown tenant ya flag ke liye **404**. Duplicate name ke liye **409**. Invalid input ke liye **422** (FastAPI aur uske Pydantic models yeh karte hain).
- `PUT` **idempotent** hai: same value do baar bhejne par same result.
- Server se `is_customized` return karo taaki UI andaza na lagaye.
- Layers alag rakho: **routes**, **service logic** (effective value), **storage** (abhi memory, baad mein database). Models apni files mein, sab `main.py` mein nahi (candidate ne baad mein refactor ka note kiya).
- Aage socho: **audit log** (kisne kya kab badla), reads ka **caching**, **permissions** (kaun toggle kar sakta hai), **rollout percentage** aur **targeting** (abhi zaroorat nahi).

### Frontend

- **Components:** `TenantList`, `TenantSelector`, `FlagCard`, `Toggle`, `Badge`. Common layer (button, tabs, container, text), phir feature components, phir pages.
- **State:** selected tenant, us tenant ke flags, loading aur error. Tenant badalne par fetch.
- **Toggle:** **optimistic update** (UI turant badlo, API call karo, fail ho to **rollback karo aur error dikhao**), ya call chalte samay control disable karo.
- **Visual farq:** default flags gray, customized bold aur "customized" tag ke saath (sirf color par bharosa mat karo, text bhi). **Reset to default** action do.
- **Tests:** component tests jo user ko jo dikhta hai usse match karein (Vitest ke saath React Testing Library), aur kuch **end-to-end** flows (Playwright).

### Candidate ne kya jawab diya (kya kiya)

README dhyaan se padha aur requirements dohraye, poochha ki UI HTML se match karna zaroori hai kya (nahi), backend chalaya, aur code ke liye AI use kiya. Backend (chaaron routes, memory mein) aur frontend bane, zyadatar diye hue time mein.

**Farq / kya jodna hai:** kaam kiya, lekin design points jodo: **sirf overrides store**, server se **`is_customized`**, **reset to default**, status codes (404, 409, 422), aur toggle par **optimistic update with rollback**.

---

## Part 2: AI ke saath kaam kaise karein (asli test)

### Candidate ne kya jawab diya (order mein kya kiya)

1. Prompt karne se pehle khud **brief aur reference page padhi**.
2. **Plan mode** mein shuru kiya: AI se README aur dono apps ki code style padhwayi, phir teen hisson wala **`todo.md`** likhwaya: product understanding, current status aur to-do items, taaki kaam "alag agents ke zariye" jaari rahe.
3. Plan review kiya (data model memory mein, API list, front-end expectations, plain CSS mein styling, Docker aur proxy kaise kaam karte hain), phir **ek samay mein ek phase** chalaya, auto-generated docs page mein API check karte hue.
4. Interviewer ne **tests** ke baare mein poochha: usne koi plan nahi kiya tha. AI ne default mein kuch jode. Phir usne AI se **front end ko TDD loop ke saath re-plan** karwaya (ek chhota behavior test likho, phir minimal code, phir refactor, har component ke liye), test harness jodha (browser-jaise test environment ke saath Vitest), aur pehle **common UI primitives** banaye, phir feature components, phir app wiring.

### Cross Question 1: "Apna AI workflow samjhao. Plan file kyun?"

**Yeh asal mein kya poochta hai:** "Tum AI ko control karte ho, ya AI tumhe?"

**Candidate ne kya jawab diya:** yahi approach batayi aur "ek chat mein bahut saare prompts mat do" ka sabak kaha, saath mein apne open-source app mein ise kaise use kiya jahan tests the hi nahi, aur kai contributors numbered tasks utha sakte the.

**Ek strong answer:**
- **Context main skill hai.** Bahut prompts wali lambi chat AI ki memory bhar deti hai, quality girti hai aur woh pehle ke decisions bhool jaata hai. Isliye: **chhoti chats, har ek mein ek task**, aur **likha hua plan** jo koi bhi nayi chat (ya teammate) load kar sake.
- **Teen stages: samjho, research aur plan, implement** (phir verify). Pehle problem par align (ask mode). Phir AI se **code padhwao aur plan likhwao**. Plan khud review karo. Tabhi code likhne do.
- **Plan file handoff hai:** product understanding, chhote tasks ki checklist, current status. Teammate ya nayi AI session padhti hai, dekhti hai kaun se boxes tick hain, aur agle se jaari rakhti hai. Bada kaam **independent slices** ban jaata hai jo kai log utha sakte hain.
- **Ticket systems** (Jira, Linear) plan aur sub-tasks rakh sakte hain, aur agents progress comments mein post kar sakte hain, isliye **shared memory** bachi rehti hai.
- Kaam khatam hone par plan **phenko ya archive karo**. **Tikau knowledge** (architecture notes) repo mein rakho, to-do list mein nahi.

**Farq / kya jodna hai:** candidate ka approach sahi tha. Saaf bolo ki tum **plan review karte ho**, sirf chalate nahi.

### Cross Question 2: "Kya TDD use karte ho? Fayde aur nuksan?"

**Yeh asal mein kya poochta hai:** "Kya tum jaante ho jab AI code likhta hai to tests zyada kyun matter karte hain?"

**Candidate ne kya jawab diya:**
- Fayde: agent ke liye boundaries, retry loop.
- Nuksan: product badalta hai to tests badalne padte hain, har early stage mein nahi.
- Pasand: flows ke liye E2E plus shared components ke liye atomic tests.
- Honest tha ki usne TDD practice nahi kiya tha. Usne **Gherkin** shabd nahi jaana.

**Ek strong answer:**
- **AI ke saath fayde:** tests **executable spec** hain. AI tab tak koshish karta hai jab tak pass na ho, to tum boundary ek baar tay karo aur loop par bharosa karo. Yeh **behavior ki hifazat** bhi karte hain jab baad ke badlav chupke se kisi button ya rule ko tod dein.
- **Nuksan:** **bahut jaldi** bahut low level par (specific function calls) likhe tests design badalne par tootte hain, to kaam do baar hota hai. Early product mein shape abhi hil raha hota hai.
- **Santulit position (jise interviewers ne samarthan diya):** pehle **high-level behavior tests** likho ("jab user is tenant par click kare, uske flags dikhein"), aur chhote level ke unit tests sirf tab jab piece stable ya critical ho (shared button, rule engine). Code ke **baad** AI ke likhe unit tests **review mushkil** hote hain (woh code ki copy hote hain). **Pehle** likhe behavior tests insaan padh aur approve kar sakta hai.
- **BDD aur Gherkin:** style jahan behavior saade sentences mein likha jaata hai (*Given* default flag wala tenant, *When* main use toggle karun, *Then* woh customized dikhe). Product aur QA ke padhne ke liye achha. Kai teams wahi idea code mein `describe` aur `it` se likhti hain, jo candidate Playwright ke saath karta hai.

**Farq / kya jodna hai:** candidate ka jawab achha tha. Gap: **Gherkin** naam aur yeh bolna ki "behavior tests pehle, unit tests stable hone par". Aur plan mein tests shuru se rakho.

### Cross Question 3: "Kya tumne front-end structure (common components, props) tay kiya?"

**Candidate ne kya jawab diya:** uske paas sirf to-do checklist thi. Usne maana ki **checklist plan nahi hai**.

**Ek strong answer:** koi plan **structure** ke bina poora nahi: pages, containers (layouts), apne **props** ke saath common components, aur kya reusable hai vs custom. Coding se **pehle** AI se yeh maango aur review karo. Asli plan mein research (kya maujood hai), approach (kaise), phir tasks (specific) hote hain.

**Farq / kya jodna hai:** checklist se plan tak jaane ke liye research aur approach jodo, aur AI se pages, containers, common components aur props ka structure pehle banwao.

### Cross Question 4: Interviewers ne plans ke baare mein kya sikhaya (copy karne layak)

**Candidate ne kya jawab diya:** yeh hissa mostly interviewers ki teaching thi. Candidate ne sunkar maana ki uska checklist plan nahi tha.

**Strong practices:**
- **Research aur plan ek hi step mein**, ek hi AI session mein, taaki planning wahi use kare jo research ne abhi seekha.
- Har plan ke liye ek **alternative plan** aur **chuna hua behtar kyun** ka note (trade-offs) zaroor banwao.
- Phir **ek samay mein ek item implement** karo, har ek ka apna chhota plan, phir **security** pass aur **verification** step.
- Plan **ticket ke saath commit** hota hai aur **code review** se attach, kyunki AI ke saath code line-by-line review karne ke liye bahut bada hota hai: **zyadatar review plan par hota hai**, phir code par.
- Jo missing piece unhe chahiye: automatic check ki **diff ki har line plan mein accounted hai** (AI ko kaha jaata hai "plan se na zyada na kam").
- Team apna **wiki repository ke andar** text files mein rakhti hai, kyunki ab yeh logon jitna agents ke liye likha jaata hai. Plans wahan ticket number aur chhote slug ke naam ke saath rehte hain.

**Farq / kya jodna hai:** candidate ke paas yeh process nahi tha. Seekho: **alternative plan**, **ticket ke saath commit**, aur "plan par review pehle".

---

## Part 3: Teams aaj kahan struggle karti hain (interviewers ne kya kaha)

- **Code tez hai, isliye bottlenecks khisakte hain.** Upstream: product managers ko kaafi detail likhni, design aur prioritize karna padta hai. Downstream: **bahut saare bade merge requests** ko human review chahiye.
- **Estimation** mushkil hai, kyunki speed bahut badalti hai.
- **Quality aur maintainability par control khona**: baad mein "unknown unknowns". Jawab: plans, tests, review, aur agents ke liye docs.
- **Tests:** woh **BDD pehle** chahte hain taaki humans intent review kar sakein. Aaj tests aksar code ke baad likhe jaate hain.
- **Candidate ka review par view:** har pull request par **AI reviewer** (Copilot ya Claude-based reviewer) pehle pass ke roop mein, phir human ki doosri nazar. Perfect nahi, lekin kai chhote issues hata deta hai.

---

## Kya behtar karein (is interview se)

| Pal | Candidate ne kya kiya | Behtar kadam |
|---|---|---|
| Tests | Poochhne tak test plan nahi tha | Pehle plan mein tests rakho. Shuru se pehle bolo kaise verify karoge |
| Plan | Checklist ko plan kaha | Plan = research, approach, alternatives, phir tasks |
| Front-end structure | Plan nahi kiya | AI se pages, containers, common components aur props maango aur review karo |
| BDD | BDD aur Gherkin nahi jaante the | Terms seekho. BDD = behavior user ke shabdon mein |
| Refactor | "Baad mein" | Models aur routes shuru mein alag karo. Abhi sasta hai |
| Setup (Docker) | Kai minute setup mein gaye | Pehle app chalao aur check karo. Sabse simple tareeka use karo |
| Flow | Sirf aage ka flow | Toggles par **reset to default** aur error handling jodo |

## Common mistakes

- Default value ko har tenant row mein copy karna.
- Sirf boolean return karna, customized hai ya nahi nahi.
- Bahut prompts wali ek lambi chat.
- Plan padhne se pehle AI ko code likhne dena.
- Research aur design ki jagah to-do list.
- Design settle hone se pehle low-level tests likhna.
- Aise unit tests jo bas code ki copy hain, isliye kuch check nahi hota.
- Failed toggles par optimistic-update rollback nahi.
- Plan ke bina bada AI diff merge karna.

## Practice questions (jawab dhako, zor se bolo)

1. Per-tenant flags ka data model design karo. Sirf overrides kyun store karte hain?
2. Paanch API endpoints aur unke status codes ginao.
3. UI ko kaise pata chalta hai ki flag customized hai?
4. Toggle ko turant lagne wala aur sahi kaise banate ho?
5. Khali page se merged code tak apna AI workflow batao.
6. Plan file mein kya jaata hai, aur kaun use kar sakta hai?
7. AI ke saath TDD: fayde, nuksan, aur tum kya karoge?
8. BDD kya hai, aur Gherkin kaisa dikhta hai?
9. Bahut bade AI-generated change ko kaise review karte ho?
10. Code likhna tez hone par naye bottlenecks kaun se aate hain?
