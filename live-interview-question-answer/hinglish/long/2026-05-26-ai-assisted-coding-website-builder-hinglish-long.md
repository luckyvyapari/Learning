# AI-Assisted Full-Stack Round (Hinglish): Website Builder: Long Guide

English version: [long](../../2026-05-26-ai-assisted-coding-website-builder/long/2026-05-26-ai-assisted-coding-website-builder-long.md) | Quick: [hinglish quick](../quick/2026-05-26-ai-assisted-coding-website-builder-hinglish-quick.md)

Interview date: 2026-05-26. Lamba (lagbhag 90 minute) **AI-assisted full-stack coding round**. Interviewer (ek front-end lead jo design system aur "agentic repositories" par kaam karta hai) ne ek product problem di: **website builder banao** jahan users components drag and drop karke site banate aur publish karte hain. AI zyadatar code likhta hai. Candidate use **direct** karta hai. Phir interviewer ne **schema change, safe rollout aur AI-written code ke guardrails** par poochha.

Tags: engineering-practices, ai-llm-agents, react-nextjs-frontend

## Guide kaise padhein
Har sawal mein teen hisse hain: **Candidate ne kya jawab diya** (asli interview se), **Ek strong answer** (jo bolna chahiye), aur **Farq / kya jodna hai** (dono ke beech ka gap). Isse tum dekh sakte ho tumne kya kaha aur behtar jawab kaisa hota.

---

## Diya gaya task

> **Website builder** banao: components jinhe drag and drop karke website banti hai, phir publish. Aisa product socho jisme **waqt ke saath bahut features** aayenge, isliye **har feature jodna aasaan** hona chahiye. Koi bhi libraries use karo, **har ek ki wajah ke saath**. Front end aur back end. **Iteratively** final state tak jao: site banao aur publish karo, locally theek hai.

Interviewer kya test kar raha hai:
1. **Scoping** aur **extensible design**, ek-baar ka demo nahi.
2. Har tool choice ki **wajah**.
3. **AI tool ko kaise steer karte ho** (spec, phases, review).
4. **Production soch:** jab asli sites pehle se hon to schema badalna, rollout, testing.
5. AI-written code ke liye **team guardrails**.

Words jo chahiye:

| Word | Easy matlab |
|---|---|
| **Block / component model** | Page blocks ki list hai (heading, paragraph, image, button). Har block ka type aur properties hain |
| **Drag and drop (dnd)** | Mouse se blocks ko page par rakhna |
| **ORM** | Library jo database tables ko code objects ki tarah use karne deti hai (Drizzle ek hai) |
| **Sanitize** | User HTML saaf karna taaki harmful scripts (XSS) na chal sakein |
| **Feature flag** | Switch jo feature sirf kuch users ke liye on karta hai |
| **Canary release** | Naye version par pehle asli traffic ka chhota hissa (jaise 5 percent) bhejna |
| **E2E test** | Test jo asli app ko browser mein user ki taraf se chalata hai |
| **Schema versioning** | Stored data ke saath version number save karna taaki purana aur naya shape dono sambhale ja sakein |
| **Skill / agent / sub-agent** | Reusable instructions / tools ke saath kaam karne wala model / ek sub-task diya gaya helper agent jiska apna context hai |

---

## Part 1: Scoping aur plan (pehle 25 minute)

### Candidate ne kya jawab diya (kya kiya)

- Poochha: **users kaun hain?** (B2C, koi portfolio bana raha hai), **landing page?** (skip), **templates?** (skip, khali se shuru), **end to end ya step by step?** (iterative).
- Chhota **product statement** aur **feature list** likhi: banayi gayi sites ka dashboard, builder page jisme left mein component palette aur right mein canvas, **save**, **public link copy**, **published page dekhna**.
- Routes tay kiye: `/dashboard`, `/builder/new`, `/builder/[id]` (published ya edit view).
- Wajahon ke saath stack chuna: **Next.js** (front aur back ek jagah), **Tailwind**, **SQLite** (koi setup nahi, migration aasaan) ek **ORM** ke saath (Drizzle, "tez aur simple"), **drag-and-drop library**, unit tests ke liye **Vitest**, safety ke liye **sanitize-html**.
- **Spec-driven:** AI se markdown spec mein **phased plan** (scaffold, API, dashboard, builder, publish, polish) maanga, aur **ek samay mein ek phase** chalaya, har result padhte hue.
- Dekha ki lambi chat bhaari ho rahi thi ("context limit se upar, hallucinate kar sakta hai") aur agle task ke liye **nayi chat shuru** ki.
- Lagbhag 40 minute par **kaam karti** site dikhayi: create, edit, save, publish, link copy, view.

**Kya achha tha:** sawal, wajah ke saath stack, spec aur phases, nayi chat. Yeh sab sahi tareeka hai.

### Ek strong answer: "shuru se extensible" ke liye

Interviewer ki key line: "har feature jodna aasaan hona chahiye." Jo design iska jawab deta hai:

- **Page ko blocks ke document** (JSON) ki tarah store karo, raw HTML ki tarah nahi:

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

- **Block registry**: har block type ki ek entry `{ type, defaultProps, Editor component, Renderer component, validate(props) }`. **Block jodna = ek entry jodna.** Aur kuch nahi badalta.
- **Wahi renderer** editor preview aur published page dono banata hai (jo dikhta hai wahi publish hota hai).
- Save par props ko **schema** (jaise Zod schema) se validate karo, taaki kharab data database tak na pahunche.
- Text ya HTML ko save karne se pehle aur render se pehle **sanitize** karo (tags ki allow-list).
- **Har concern ka ek module:** `blocks/`, `editor/`, `publish/`, `api/`. Naya feature apne folder mein.
- **Database:** `users`, `websites (id, owner_id, title, document_json, schema_version, status, created_at, updated_at, published_at)`. Demo ke liye SQLite, production mein Postgres (ORM se switch chhota hota hai, jaisa candidate ne kaha).

### Farq / kya jodna hai

Candidate ne websites table JSON content ke saath, "Notion blocks jaisa", aur ORM bataya taaki SQLite se hosted database mein jana aasaan ho. Achha. Extra points hain: **block registry** ko zor se bolna aur **schemaVersion** (Part 3 dekho).

### 90 minute ke round mein kaisa time split rakho

| Minute | Step |
|---|---|
| 0 se 10 | Scope sawal, product statement, feature list |
| 10 se 20 | Wajahon ke saath stack, spec, phased plan |
| 20 se 50 | Phases 1 se 4: scaffold, API, dashboard, builder, publish. **Har ek ke baad chalao** |
| 50 se 65 | Interviewer feature jodta hai (yahan: login taaki editor private ho, public page sabke liye khula) |
| 65 se 90 | Discussion: schema change, rollout, guardrails, sawal |

Candidate lagbhag is par raha aur interviewer ki login request lagbhag 12 minute mein jodi, naye `users` table, `author_id` column aur password hashing ke saath.

---

## Part 2: Jo feature interviewer ne maanga (authentication)

> "Bahut basic authentication (username aur password) jodo. Mujhe edit karne ke liye meri apni sites dikhni chahiye; public link private window mein kholne par **published** site dikhni chahiye."

### Candidate ne kya jawab diya (kya banaya)

Naya `users` table, websites par `author_id` column, password hashing, aur login ke baad hi editor navigation dikhana. Usne dekha ki login se pehle banayi sites ke liye `author_id` khali hoga. Lagbhag 12 minute mein kaam karne laga.

### Ek strong implementation plan (saaf kiya hua)

- `users (id, username UNIQUE, password_hash)`. **bcrypt ya argon2 se hash.** Plain password kabhi store nahi. Fast hash kabhi nahi.
- **Session cookie:** `HttpOnly`, `Secure`, `SameSite=Lax`. `localStorage` nahi (koi bhi script padh sakti hai).
- `websites.author_id` har site ko uske owner se jodta hai. **Maujooda rows** (accounts se pehle bani) ko **backfill** chahiye ya claim hone tak chhupi rahengi. Candidate ne yeh dekha.
- **Ek hi URL ke do views:** page check karta hai "kya visitor logged in **aur** is site ka author hai?" Tabhi editor navigation dikhao. Baaki sabko **sirf published page**.
- **API par authorization:** har update ya delete `author_id = current user` check karta hai. UI check sirf dikhne ke liye hai.
- Basic extras: username validate, login attempts par **rate limit**, generic error message ("username ya password galat"), cookie sessions ke liye **CSRF** protection.
- Demo mein email verification ya reset flows mat jodo, lekin bolo ki woh agle hain.

### Farq

Candidate ne sahi cheezein banayi. Jo kam bola: session cookie ke flags, **server par ownership check** (sirf UI nahi), login par rate limit aur CSRF. Interview mein inhe ek line mein bolna kaafi hai.

---

## Part 3: Production sawal (deep dive)

### Cross Question 1: "Kaun se features pehle jodoge, aur productionize karne ke liye minimum kya hai?"

**Yeh asal mein kya poochta hai:** "Kya tum product-minded engineer ki tarah prioritize kar sakte ho?"

**Candidate ne kya jawab diya:** order diya: **reorder** (blocks ko drag karke rearrange), **layout**, **auth**, aur baaki baad ke ke roop mein ginaye. **Rate limiting** (ek client server ko gira na sake) aur **Notion jaisi version history** ka bhi naam liya.

**Ek strong answer, wajahon ke saath:**
1. **Blocks reorder** (drag karke rearrange). Iske bina builder shayad hi use hota hai.
2. **Layout** (side-by-side blocks, columns, grid). Sab kuch ek ke upar ek ho to page "feeka" lagta hai.
3. **Authentication aur ownership.** Asli product ko accounts chahiye.
4. Phir: **styling** (fonts, colors, mini design system), **links aur navigation**, har site ka **SEO metadata**, **asset upload** (images ko storage chahiye), **landing page**, **custom domains**, **rate limiting**, **version history**, **preview mode**, **user-made components**, **one-click deploy**.
5. **Rule:** pehle user ke core kaam par impact (achha page banao aur publish karo), phir safety (auth, rate limit), phir growth features.

**Farq / kya jodna hai:** order sahi tha. Sirf "kyun" ek line mein jodo (core job, phir safety, phir growth), taaki yeh sochi-samjhi priority lage.

### Cross Question 2: "Layouts jodne ke liye schema mein kya badlega?"

**Yeh asal mein kya poochta hai:** "Nesting kaise model karte ho?"

**Candidate ne kya jawab diya:** usne `parentId` aur `order` wala flat approach describe kiya (blocks ko ek-doosre ke andar rakhne ke liye).

**Ek strong answer:**
- Aaj document **flat list** hai. Layout ko **tree** chahiye: ek **container** block (flex ya grid) jiske **children** hain.
- Do tareeke:
  1. Block ke andar **nested children**: `{ type: "row", props: {...}, children: [ ... ] }`. Render karne ke liye natural, section copy karna aasaan.
  2. `parentId` aur `order` ke saath **flat list**: chhote updates se blocks ko parents ke beech move karna aasaan. Candidate ne yeh wala describe kiya.
- Dono ko **recursive rendering** (block apne children render karta hai) aur **layout props** (direction, gap, columns, alignment) chahiye.
- Maujooda **flat list valid rakho**: **jis block ka parent nahi wo root par hai.** Isliye purane documents **bina badlav** ke chalte hain (agle sawal ki key yahi hai).

**Farq / kya jodna hai:** candidate ka `parentId` tareeka sahi hai. Jo missing tha: yeh bolna ki **parent-less block = root**, kyunki yahi purani sites ko bachata hai.

### Cross Question 3: "Maujooda customers ki sites purane shape mein hain. Layout feature bina unhe toote kaise ship karoge?"

**Yeh asal mein kya poochta hai:** "Kya tum backward-compatible data changes jaante ho? Interviewer ko yahan tak pahunchne mein kai koshishen lagin, kyunki candidate pehle rollout aur testing ki baat karta raha."

**Candidate ne kya jawab diya:**
- **A/B test aur feature flag**, 5 se 10 percent par.
- **e2e tests**, aur alag-alag tarah ki sample websites ke saath **smoke tests**.
- "Production mein toote to **hotfix**."
- "**Naya schema purane ko override kar dega.**" Interviewer ne yeh challenge kiya: purana data database mein **purane shape mein hi rehta hai**.

**Ek strong answer: do alag cheezein, data change aur release.**

**A. Data change ko backward compatible banao**
- **Sirf additive:** naya optional field jodo (`parentId`, `children`). Purane fields **hatao ya rename mat karo**. `parentId` ke bina purani rows bas **root level blocks** hain.
- **Document ko version do:** purane ke liye `schemaVersion: 1`, naye ke liye `2`. Missing matlab 1.
- **Renderer dono support kare**: `if (version === 1) flat list ko root children maano`. Ya **read par upcast**: `migrateV1toV2(doc)` function purana document load hote hi memory mein chalta hai, taaki baaki code sirf naya shape jaane.
- **Aalas se wapas likho:** user edit karke save kare to version 2 store karo. Jo purani sites chhui nahi gayi woh jaisi hain waisi rahengi, aur phir bhi render hongi.
- Baad mein **optional batch migration**, chhote batches mein, backup ke saath, jab pakka ho jaye.
- **Expand then contract** (safe pattern): (1) expand: naya field jodo, code dono padhe; (2) data migrate; (3) contract: purana support tabhi hatao jab saara data move ho gaya aur shaant period beet gaya.
- **Interviewer ka real-world note:** bade organization mein purane schemas **deprecated hote hain, hatate nahi**, aur **dono versions chalte rehte hain** (`document.v1` aur `document.v2` side by side).

**B. Safely release karo**
- **Purane data se test:** **har purane version ke fixture documents** rakho aur unhe tests mein renderer se chalao (golden-file ya snapshot tests). Fail hone wala fixture merge rokta hai.
- Asli flows par **E2E tests** (purani site kholo, edit, save).
- **Feature flag:** layout blocks sirf kuch users ko dikhein (5 se 10 percent, ya sirf nayi sites). Error logs dekho. Dheere chaudha karo. Candidate "A/B test" yahi kehna chahta tha, aur interviewer ne naam sudhara: yeh **feature flag** hai, A/B test yeh naapne ke liye hai ki kaun sa version behtar hai.
- **Canary release:** nayi build par lagbhag 5 percent traffic kuch ghante bhejo aur **error rates** dekho (jaise error tracker mein). Errors badhein to rollback.
- **Rollback plan:** change additive hai, to kya purana code naye documents padh sakta hai? Hamesha nahi: **v2 document padhta purana code crash ho sakta hai.** Isliye is order mein release: pehle **reader** deploy karo jo v2 samajhta hai, **phir** editor ko v2 likhne do.

**Farq / kya jodna hai:** candidate ne release aur testing sahi batayi, lekin **asli sawal** ka jawab chhut gaya: dono shapes kaise kaam karte hain. Jo missing hai wo part A hai: **additive change, version number, dono padho, aalas se upgrade.** Aur "naya override karega" galat hai: purana data purane shape mein rehta hai. Pehle part A bolo, phir part B.

### Cross Question 4: "Naye engineers join karte hain aur AI bahut use karte hain. Kaun se guardrails code quality rakhte hain?"

**Yeh asal mein kya poochta hai:** "Jab code tez, kai logon aur tools se bane tab quality kaise rakhte ho?"

**Candidate ne kya jawab diya:** usne **linting, unused code ki pruning, git actions (CI), code-review model, tests, aur repo-specific agents ya skills jo naye code ke saath tests likhte hain** ginaye.

**Ek strong answer, layers ke roop mein:**

| Layer | Kya | Kyun |
|---|---|---|
| **Repo mein instructions** | Chhoti `AGENTS.md` ya aisi file: architecture rules, folder structure, naming, tests kaise chalayein, kya kabhi nahi karna | Har AI tool aur har naye insaan ko wahi rules milte hain |
| **Static checks** | **Lint, type check, formatter, import-boundary rules**, dead-code aur unused-export detection (**pruning**) | Problems turant aur sasti pakadta hai. AI rewrite ke baad aksar unused code chhod deta hai |
| **Tests** | Logic ke liye unit tests, **key flows ke liye E2E**, har schema version ke fixtures | "Test ke bina naya function nahi" jaisa rule |
| **CI gate** | Upar ka sab har pull request par chalta hai. Red matlab merge nahi | Sirf insaan akela gate nahi ho sakte |
| **Automated review** | AI review bot jo har pull request par tumhari guidelines se comment karta hai. **Humans phir bhi approve karte hain** | Tez pehla pass, consistent |
| **Chhote pull requests** | Ek samay mein ek change, padhna aasaan | Bade AI diffs bugs chhupa dete hain |
| **Rollout safety** | Feature flags, canary, error monitoring | Jo bug nikal jaye woh chhota aur jaldi palatne layak ho |
| **Ownership** | Har area ka ek insaan maalik (CODEOWNERS) | Koi accountable hai |

**Farq / kya jodna hai:** candidate ki coverage achhi thi. Jodo: **AGENTS.md** (repo mein shared rules), **chhote PRs** aur **CODEOWNERS**, kyunki yeh batate hain ki AI ke bavjood zimmedari insaan ki hai.

### Cross Question 5: "Skills vs agents vs sub-agents."

**Yeh asal mein kya poochta hai:** "Kya tum AI coding tools ki vocabulary samajhte ho?" (Tools ke beech matlab thoda badalta hai. Yeh common wale hain.)

**Candidate ne kya jawab diya:** "Agent brain hai, skill ek tool jaise React ya Redux hai, sub-agents parallel hisse delegate karte hain." Interviewer ne do baar poochha, "skill vs agent kab?"

**Ek strong answer:**
- **Agent:** ek model jo **loop** mein **tools** (files padhna, edit, commands chalana) ke saath chalta hai aur agla step tay karta hai jab tak task poora na ho. Uska role ya persona aur instructions hote hain.
- **Skill:** **ek repeatable task** ke liye **instructions ka packaged set** (kabhi scripts ya templates bhi), **zaroorat par load** hota hai. Example: "is repo mein unit test kaise likhte hain". Yeh know-how hai, decision-maker nahi.
- **Sub-agent:** **alag agent** jise main agent ek **sub-task** deta hai. Woh **apne context window** ke saath chalta hai, kaam karta hai, aur **summary return** karta hai. **Parallel** kaam (repo A aur repo B ek saath padhna) aur **main context chhota rakhne** ke liye achha.
- **Kab kaun sa:** **repeatable procedure** = **skill**. **Decide aur act karne wala role** = **agent**. **Bada kaam jo baanta ja sake ya context bhar dega** = **sub-agents**.
- Example: "unit tests likho" sabse achha **skill** hai jise agent call karta hai. "Security review karo" **sub-agent** ho sakta hai jiske paas read-only toolset ho.

**Farq / kya jodna hai:** "brain" aur "parallel hisse" theek hain. **React/Redux ki tulna galat hai**: skill library nahi, balki **reusable how-to** hai jo agent load karta hai. Upar wala rule ("repeatable = skill, decide = agent, bada = sub-agent") taiyaar rakho.

---

## Interviewer ki team ke baare mein (jo kaha gaya)

- Zyadatar teams ab **AI-first workflows** chalaati hain: humans **orchestrators** ki tarah **architecture aur system design** par focus karte hain; **execution zyadatar AI agents karte hain**.
- Woh har codebase ka internal **"AI score"** track karte hain (context, tests aur E2E coverage kitna achha hai).
- Unki **release layers:** merge se pehle unit aur E2E tests, kuch ghante **5 percent canary** jab error rates dekhe jaate hain, aur shared documents ke liye **purane aur naye schemas dono support** (deprecate, delete nahi).
- Woh guardrails ke saath **automated pull-request reviews** jod rahe hain, "self-maintained" repositories ki taraf.

**Aise round ki taiyaari:** spec aur phased plan likhne ki practice, apni checklist rakho, block ya tree document model seekho, aur schema migration aur feature flags saaf shabdon mein samjha sako.

---

## Kya behtar karein (is interview se)

| Pal | Candidate ne kya kiya | Behtar kadam |
|---|---|---|
| Schema change | "Naya schema purane ko override karega" | Purane documents database mein rehte hain. Additive change, `schemaVersion`, dono padho, save par upgrade |
| Rollout | "A/B test" kaha | **Feature flag** exposure limit karta hai. A/B test naapta hai kaun jeeta |
| Sawal ka jawab | Rollout aur testing mein jawab bitaya | Pehle **exact** sawal ka jawab do (dono shapes kaise chalte hain), phir rollout jodo |
| Skill | "React aur Redux jaisa" | Skill zaroorat par load hone wala reusable how-to hai. Agent decide aur act karta hai. Sub-agent ka apna context |
| Database library | Pakka nahi tha kya hai | Bolna theek hai, phir AI ke saath doc padho ("yeh ORM hai, tez aur simple") |
| Registry | Idea implicit tha | Zor se bolo: "block type jodna matlab ek registry entry jodna" |
| Security | Rate limiting aur security der se aaye | Pehle batao: sanitize, server par auth checks, rate limits |

## Common mistakes

- Pages ko typed block document ki jagah raw HTML mein store karna.
- Version number ke bina data shape jagah par badalna.
- Maanna ki purani rows "bas override ho jayengi".
- Permissions sirf UI mein check karna.
- Passwords fast hash ya plain text mein, ya tokens `localStorage` mein.
- User content ka sanitization skip karna.
- AI ke saath ek bahut lambi chat jab tak woh track na kho de.
- Lint, tests aur review ke bina AI code merge karna.
- Feature flag, A/B test aur canary mix karna.
- Skills, agents aur sub-agents confuse karna.

## Practice questions (jawab dhako, zor se bolo)

1. "Website builder banao" sunkar pehle kya poochte ho?
2. Page kaise store hota hai, aur naya block type kaise jodte hain?
3. Demo ke liye SQLite aur ORM kyun, aur production mein kya badlega?
4. Private edit aur public view ek URL par safely share karne wala login kaise banate ho?
5. Pehle paanch features order mein, wajahon ke saath ginao.
6. Layouts ke liye schema kaise badalta hai?
7. Us change ke baad purani sites kaise chalti rehti hain? (version, additive, dono padho, save par upgrade)
8. Feature flag, A/B test, canary: har ek kis liye?
9. Team mein AI-written code ko safe rakhne wale guardrails kaun se hain?
10. Skill vs agent vs sub-agent: kab kaun sa?
