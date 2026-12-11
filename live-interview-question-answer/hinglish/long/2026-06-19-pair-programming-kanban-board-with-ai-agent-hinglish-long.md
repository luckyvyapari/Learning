# Pair-Programming Round (Hinglish): AI Agent ke saath Kanban Board banana: Long Guide

English version: [long](../../2026-06-19-pair-programming-kanban-board-with-ai-agent/long/2026-06-19-pair-programming-kanban-board-with-ai-agent-long.md) | Quick: [hinglish quick](../quick/2026-06-19-pair-programming-kanban-board-with-ai-agent-hinglish-quick.md)

Interview date: 2026-06-19. Ek chhoti legal-technology company ke founder-level interviewer ke saath 75 minute ka **live pair-programming round**. Candidate ne **boilerplate** (Next.js, Mongoose ke saath MongoDB, Docker, health endpoint) taiyaar kiya aur **AI coding agent** use kiya. Task: **Kanban board system** banao jahan users boards, columns aur tasks banate hain, tasks ko columns ke beech move karte hain, unhe **reorder** karte hain, aur sab kuch saved rehta hai. Interviewer ne saaf kaha: **achha approach aur design khatam karne se zyada matter karta hai.**

Tags: engineering-practices, coding-dsa, databases-sql, ai-llm-agents

## Guide kaise padhein
Har section mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer**, aur **Candidate ne kya kiya / kya jodna chahiye**. Recording ka aakhri ek-tihai hissa zyadatar unclear audio hai, isliye yeh guide saaf pehla ghanta aur closing feedback cover karti hai.

---

## Words jo chahiye

| Word | Easy matlab |
|---|---|
| **Pair programming** | Do log saath banate hain; interviewer dekhta hai tum kaise sochte aur bolte ho |
| **Boilerplate** | Pehle se taiyaar starting project (framework, database, Docker) |
| **Spec file** | Likha hua plan (requirements, schema, tasks) jise log aur AI agents follow karte hain |
| **Kanban** | Columns (to do, doing, done) wala board jisme cards hote hain |
| **Compound index** | Kai fields par ek index, jaise (board, column, order) |
| **Fractional index** | Do padosiyon ke beech ki ordering value, taaki move se ek row update ho |
| **N+1 query** | Ek query, phir har item ke liye ek aur query |
| **Populate** | Mongoose ka referenced documents load karne ka tareeka |

---

## Part 1: Setup aur screen share

Pehle das minute **screen-sharing problem** mein gaye (call ke browser version ne screen share nahi kiya). Interviewer ne kaha **screen sharing critical hai** aur desktop app suggest ki. **Sabak: screen share, camera, microphone, editor aur AI tool ko exact call app mein, ek din pehle test karo.** Pehle das minute ki failure design ke liye zaroori time kha jaati hai.

---

## Part 2: Requirements ki baatcheet

### Interviewer ne kya maanga

- **Boards** (kai), **columns** (create, rename, delete), **tasks** jinme **title, description, requester, assignee, due date, status, priority**.
- Teen columns (not started, in progress, completed) wala **default board** taaki users jaldi shuru karein.
- Tasks ko **create, edit, delete aur move** karna. **Columns ke beech aur ek column ke andar drag and drop** (optional nahi, required banaya gaya, kyunki reordering ko chahiye).
- Refresh ke baad **sab kuch persistent**.
- **Baad ki layer:** search aur sort.

### Candidate ne kya achha kiya

- **Pehle clarify kiya:** "request ka matlab task?", **user flow** likha (app kholo, empty state, board banao, default columns dekho, tasks jodo), aur bataya kya optional hai.
- **Coding se pehle spec file likhi:** **methods, schema aur to-do items ki list** wala knowledge base, taaki kaam **ek-ek task** uthaya ja sake, aur **koi bhi (human ya agent) jaari rakh sake**. Usne samjhaya: "yeh sabke liye common knowledge base ki tarah kaam karta hai."
- **Folder structure** dikhaya (API routes, components, services aur models ke liye shared library, state store), **private repository banayi** aur **har phase ke baad commit** kiya (pehle types aur services, phir CRUD, phir UI).
- AI ke proposed model ko accept karne ki jagah **review** kiya.

**Copy karne layak strong practice:** *requirements, user flow, spec file, schema review, phased build, har phase par commit.*

---

## Part 3: Design question: order kaise store karein

AI ne **`columnId` aur numeric `order` field wale tasks** propose kiye. Interviewer ne poochha: **"Agar main task C ko B se pehle move karun to kya hota hai? Deletes ka kya?"**

### Yeh asal mein kya poochta hai

"Kya tum ordering problem samajhte ho, aur kya jaanbujhkar data model chun sakte ho?"

### Options (strong answer unhe ginata hai aur ek chunta hai)

| Option | Kaise kaam karta hai | Ek card move | Problems |
|---|---|---|---|
| **A. Integer `order`, renumber** | Cards ke 0, 1, 2... hote hain. Move matlab us jagah ke baad sabko shift | **Kai rows update** | Write-heavy, race conditions |
| **B. Column par order array** | Column `taskIds: [a, b, c]` rakhta hai | **Ek document update**, aasaan reorder | Sync rakhne ki do jagah, array badhta hai, concurrent edits overwrite |
| **C. Fractional index (rank)** | Padosiyon ke beech order value (jaise 1.5, ya lexorank jaisa string rank) | **Ek row update** | Gaps khatam hone par kabhi kabhi **rebalance** |
| **D. Linked list** | Har card agle ko point karta hai | Ek ya do updates | Query mushkil, aasaani se corrupt |

**Chhote board ke liye recommendation:** **C (fractional rank) ya B (array)**. 10,000 cards ke liye (interviewer ne kaha ek lawyer ki list ke liye yeh bahut door hai), shuru mein **A** bhi theek hai; **zaroorat par optimize karo**.

### Candidate ne kya kaha (aur gaps)

- Pehla jawab: **default zero rakho aur created date se sort karo**. Interviewer ne dikhaya ki yeh **"C ko B se pehle move karo" express nahi kar sakta**. Candidate ne phir kaha: **`updatedAt` update karna hack hai** (har edit par badalta hai), aur **position ke baad sabko renumber** (kai writes) ya **column par array** ginaya.
- Usne dekha ki array approach mein **har create, update aur delete par dono ko sync rakhna** padta hai, aur **N+1** (column plus uske tasks) uthaya, fix ke saath: **sirf zaroori fields (title) `populate`** karo, ya tasks ko **`boardId` se ek query** mein fetch karo, har task ke liye ek nahi.
- Usne yeh bhi kaha ki yeh **read-heavy system** hai, isliye baad mein **read replicas aur caching**.
- Interviewer ki guidance: **abhi over-optimize mat karo**, lekin **trade-offs jaano**.

**Best answer ke roop mein kya jodna hai:**

```js
// Task: { _id, boardId, columnId, rank: Number }  index: { boardId: 1, columnId: 1, rank: 1 }
// Move a card between prev and next neighbours (null at the ends):
function newRank(prev, next) {
  if (prev == null && next == null) return 1000;
  if (prev == null) return next - 1000;
  if (next == null) return prev + 1000;
  return (prev + next) / 2;           // one write; rebalance if the gap < 1e-6
}
// One query loads a whole board: tasks.find({ boardId }).sort({ columnId: 1, rank: 1 })
```

- **Move API:** `PATCH /tasks/:id/move { columnId, prevId, nextId }`. Server rank compute karta hai, isliye do clients order logic tod nahi sakte.
- **Concurrency:** **version number** (optimistic locking) jodo taaki purani move reject ho.
- **Delete column:** tay karo **tasks move ya block**; **delete board:** cascade.

---

## Part 4: Candidate ki di hui data model details (achhi)

- **Board:** title. **Column:** `boardId`, title, order. **Task:** `boardId`, `columnId` (**indexed foreign keys**), title, description, requester, assignee, due date, **priority enum ke roop mein** (low, medium, high), order.
- Common query par **compound indexes** (board, column, order).
- API par **validation** (kharab enums aur missing titles reject), UI mein **error states**, **loading aur empty states**.
- Production build aur **health endpoint** ke saath **Docker**.

---

## Part 5: AI agent ke saath kaam (interviewer ne kya dekha)

| Achhi aadat | Kyun |
|---|---|
| Pehle plan aur spec, phir step by step execute | Agent ko track par rakhta hai aur interviewer ko informed |
| Har step ka output zor se padho ("usne models, types, services banaye") | Dikhata hai tum review karte ho, sirf accept nahi |
| Schema verify karo | AI schemas aksar un details mein galat hote hain jo matter karte hain (ordering, indexes) |
| Har step ke baad commit | Aasaan rollback |
| Bolo tum kya badloge | Judgment dikhata hai |

**Interviewer ka closing feedback (kaam ka hissa):**
- Jab AI **data model ko chhune wala design change** kare (jaise ordering scheme), **ruko aur code padho**: models, services, structure kaise tikta hai, aur **khud stress-test karo**. Isse instinct banta hai.
- UX ke liye: candidate ne bataya ki zyada time hota to kya karta: **Edit aur Delete buttons ko icons se badalna**, **poore card par click se detail view kholna** jahan edit aur delete rahe, **drag handles** jodna, aur **search aur sort** jodna. Achha, concrete, user-focused.

---

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| Screen share das minute fail raha | Ek din pehle exact call setup test karo |
| Pehla ordering jawab ("created date se sort") | Options A se D jaano aur wajah ke saath ek chuno |
| AI model accept kiya, gaps der se mile | Agent uspar build kare **usse pehle** schema review karo |
| UI polish se pehle time khatam | Pehle data model aur ek patli vertical slice banao, phir polish |
| Base kaam karne se pehle optimization ki baat | Simple version ship karo, bolo kya optimize karoge aur kab |

## Common mistakes

- Timestamp ko ordering banana.
- Har move par har row renumber karna.
- `(board, column, order)` par index nahi.
- Har task ke liye ek query.
- Client ko order compute karne dena.
- Concurrent moves ke liye version check nahi.
- AI output ko bina padhe accept karna.
- Jab AI code likhega to spec skip karna.

## Practice questions (jawab dhako, zor se bolo)

1. In requirements ko clarify karo: pehle kaun se sawal poochte ho?
2. Spec file mein kya jaata hai?
3. Card order store karne ke chaar tareeke ginao. Ek chuno aur bachao.
4. Ek write se card kaise move karte ho?
5. Poora board ek query se kaise load karte ho?
6. Column delete, board delete par kya hota hai?
7. Ek saath card move karte do users order kharab kaise nahi karte?
8. Kaun se indexes jodte ho?
9. AI-generated schema ko kaise review karte ho?
10. Extra 30 minute mein kya banaoge?
