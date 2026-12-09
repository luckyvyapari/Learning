# Pair-Programming Round: Build a Kanban Board with an AI Agent: Long Guide

Interview date: 2026-06-19. A 75-minute **live pair-programming round** with a founder-level interviewer at a small legal-technology company. The candidate prepared a **boilerplate** (Next.js, MongoDB with Mongoose, Docker, health endpoint) and used an **AI coding agent**. The task: build a **Kanban board system** where users create boards, columns and tasks, move tasks between columns, **reorder** them, and keep everything saved. The interviewer said clearly: **good approach and design matter more than finishing.**

Tags: engineering-practices, coding-dsa, databases-sql, ai-llm-agents

Quick version for revision: [2026-06-19-pair-programming-kanban-board-with-ai-agent-quick.md](../quick/2026-06-19-pair-programming-kanban-board-with-ai-agent-quick.md)

How to read this guide: each section has **What it really asks** (easy words), **A strong answer**, and **What the candidate did / what to add**. The last third of the recording is mostly unclear audio, so this guide covers the clear first hour and the closing feedback.

---

## Words you need

| Word | Easy meaning |
|---|---|
| **Pair programming** | Two people build together; the interviewer watches how you think and talk |
| **Boilerplate** | A prepared starting project (framework, database, Docker) |
| **Spec file** | A written plan (requirements, schema, tasks) that people and AI agents follow |
| **Kanban** | A board of columns (to do, doing, done) with cards |
| **Compound index** | One index on several fields, such as (board, column, order) |
| **Fractional index** | An ordering value between two neighbours, so a move updates one row |
| **N+1 query** | One query, then one more query per item |
| **Populate** | Mongoose's way to load referenced documents |

---

## Part 1: The setup and screen share

The first ten minutes went to a **screen-sharing problem** (the browser version of the call did not share the screen). The interviewer said **screen sharing is critical** and suggested the desktop app. **Lesson: test screen share, camera, microphone, the editor and the AI tool in the exact call app, on the day before.** A failure in the first ten minutes costs the time you need for design.

---

## Part 2: The requirements conversation

### What the interviewer asked for

- **Boards** (multiple), **columns** (create, rename, delete), **tasks** with **title, description, requester, assignee, due date, status, priority**.
- A **default board** with three columns (not started, in progress, completed) so users start fast.
- **Create, edit, delete and move** tasks. **Drag and drop between columns and within a column** (made required, not optional, because reordering needs it).
- **Everything persistent** after a refresh.
- **Later layer:** search and sort.

### What the candidate did well

- **Clarified first:** "request means task?", wrote the **user flow** (open app, empty state, create a board, see default columns, add tasks), and said what is optional.
- **Wrote a spec file before coding:** a knowledge base with **methods, schema and a list of to-do items**, so work can be picked up **one task at a time**, and **anyone (human or agent) can continue**. He explained: "it acts like a common knowledge base for everybody."
- Showed the **folder structure** (API routes, components, a shared library for services and models, a state store) and **made a private repository** and **committed after each phase** (types and services first, then CRUD, then UI).
- **Reviewed the model the AI proposed** instead of accepting it.

**Strong practice to copy:** *requirements, user flow, spec file, schema review, phased build, commit per phase.*

---

## Part 3: The design question: how to store order

The AI proposed **tasks with a `columnId` and a numeric `order` field**. The interviewer asked: **"If I move task C before B, what happens? What about deletes?"**

### What it really asks

"Do you understand the ordering problem, and can you pick a data model on purpose?"

### Options (a strong answer lists them and chooses)

| Option | How it works | Moving one card | Problems |
|---|---|---|---|
| **A. Integer `order`, renumber** | Cards have 0, 1, 2... Move means shift everyone after the spot | **Updates many rows** | Write heavy, race conditions |
| **B. Order array on the column** | Column keeps `taskIds: [a, b, c]` | **One document update**, easy reorder | Two places to keep in sync, array grows, concurrent edits overwrite |
| **C. Fractional index (rank)** | Order value between neighbours (e.g. 1.5, or a string rank such as lexorank) | **One row updated** | Occasional **rebalance** when gaps run out |
| **D. Linked list** | Each card points to the next | One or two updates | Hard to query, easy to corrupt |

**Recommendation for a small board:** **C (fractional rank) or B (array)**. For 10,000 cards (the interviewer said this would be far off for one lawyer's list), even **A** is fine at first; **optimize when needed**.

### What the candidate said (and the gaps)

- First answer: **keep zero as default and sort by created date**. The interviewer showed this **cannot express "move C before B"**. The candidate then said: **updating `updatedAt` is a hack** (it changes on every edit), and listed **renumbering everyone after the position** (many writes) or **an array on the column**.
- He spotted that the array approach needs **keeping both in sync on every create, update and delete**, and raised **N+1** (column plus its tasks) with a fix: **`populate` only needed fields (title)**, or fetch tasks with **one query by `boardId`**, not one per task.
- He also said it is a **read-heavy system**, so **read replicas and caching** later.
- The interviewer's guidance: **do not over-optimize now**, but **know the trade-offs**.

**What to add as the best answer:**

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

- **Move API:** `PATCH /tasks/:id/move { columnId, prevId, nextId }`. The server computes the rank, so two clients cannot break the order logic.
- **Concurrency:** add a **version number** (optimistic locking) so a stale move is rejected.
- **Delete column:** decide **move tasks or block**; **delete board:** cascade.

---

## Part 4: Data model details the candidate gave (good)

- **Board:** title. **Column:** `boardId`, title, order. **Task:** `boardId`, `columnId` (**indexed foreign keys**), title, description, requester, assignee, due date, **priority as an enum** (low, medium, high), order.
- **Compound indexes** on the common query (board, column, order).
- **Validation** at the API (reject bad enums and missing titles), **error states** in the UI, **loading and empty states**.
- **Docker** with a production build and a **health endpoint**.

---

## Part 5: Working with the AI agent (what the interviewer watched)

| Good habit | Why |
|---|---|
| Plan and spec first, then execute step by step | Keeps the agent on track and the interviewer informed |
| Read each step's output aloud ("it created models, types, services") | Shows you review, not just accept |
| Verify the schema | AI schemas are often wrong in the details that matter (ordering, indexes) |
| Commit after each step | Easy rollback |
| Say what you would change | Shows judgment |

**Closing feedback the interviewer gave (the useful part):**
- When the AI makes a **design change that touches the data model** (like the ordering scheme), **stop and read the code**: models, services, how the structure holds up, and **stress-test it yourself**. That builds instinct.
- For UX: the candidate said what he would do with more time: **replace Edit and Delete buttons with icons**, **click the whole card to open a detail view** where edit and delete live, add **drag handles**, and add **search and sort**. Good, concrete, user-focused.

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| Screen share failed for ten minutes | Test the exact call setup the day before |
| First ordering answer ("sort by created date") | Know options A to D and pick one with a reason |
| Accepted the AI model, then found gaps late | Review the schema **before** the agent builds on it |
| Time ran out before the UI was polished | Build the data model and one thin vertical slice first, then polish |
| Optimization talk before the base worked | Ship the simple version, say what you would optimize and when |

## Common mistakes

- Using a timestamp as ordering.
- Renumbering every row on each move.
- No index on `(board, column, order)`.
- One query per task.
- Letting the client compute the order.
- No version check for concurrent moves.
- Accepting AI output without reading it.
- Skipping a spec when AI will write the code.

## Practice questions (cover the answers, say them aloud)

1. Clarify these requirements: what questions do you ask first?
2. What goes in the spec file?
3. List four ways to store card order. Pick one and defend it.
4. How do you move a card with one write?
5. How do you load a whole board with one query?
6. What happens on delete column, delete board?
7. How do two users moving cards at once avoid corrupting order?
8. Which indexes do you add?
9. How do you review an AI-generated schema?
10. What would you build in the extra 30 minutes?
