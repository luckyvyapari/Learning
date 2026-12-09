# Backend Third Round: Monorepo Tooling, Dependency Injection, SOLID and Node Gaps: Long Guide

Interview date: 2026-05-21. A **third-round technical interview** with a company based abroad. The recording is **mostly the candidate's commentary afterwards**, not the interview itself, so this guide is built from **the topics that were reported as asked**: **a monorepo build tool (Turborepo)**, **dependency injection**, **SOLID principles**, **Node.js**, **database indexing**, plus the advice about **arrays, strings and objects** in coding rounds. The candidate said he **did not know** the monorepo tool or dependency injection, and the guide teaches **what a strong answer looks like**.

Tags: engineering-practices, javascript-typescript, databases-sql

Quick version for revision: [2026-05-21-backend-round-monorepo-tooling-dependency-injection-solid-and-node-gaps-quick.md](../quick/2026-05-21-backend-round-monorepo-tooling-dependency-injection-solid-and-node-gaps-quick.md)

How to read this guide: each section has **What it really asks** (easy words), **A strong answer**, and **What to remember**.

---

## Words you need

| Word | Easy meaning |
|---|---|
| **Monorepo** | One repository holding many apps and packages |
| **Task pipeline / remote cache** | A build tool runs tasks in order and reuses past results |
| **Dependency injection (DI)** | Give a class the things it needs from outside instead of creating them inside |
| **Inversion of control** | The framework or caller decides which implementation is used |
| **SOLID** | Five design rules for maintainable object-oriented code |
| **Index** | A structure that lets the database find rows without reading the whole table |
| **Event loop** | Node's single-threaded loop that runs queued callbacks |

---

## Part 1: Monorepo tooling (the topic the candidate did not know)

### Cross Question: "What is Turborepo and why use it?"

**What it really asks:** "Do you know how big JavaScript projects are built and tested quickly?"

**A strong answer:**
- A **monorepo** keeps several apps (web, API, admin) and **shared packages** (UI library, types, config) in **one repository**. **Benefits:** shared code without publishing, one version of tooling, **atomic changes** across packages. **Costs:** build and test times grow; tooling needed.
- **Turborepo** is a **build system for JavaScript and TypeScript monorepos**. It:
  - understands **which package depends on which** and runs tasks (`build`, `test`, `lint`) **in the right order and in parallel**,
  - **caches task results** by hashing inputs, so unchanged packages **are not rebuilt**,
  - supports a **remote cache** so the team and CI **share** results,
  - can run **only what changed** (affected packages).
- **Related tools:** **pnpm or npm workspaces** (link packages together), **Nx** (similar, with more features), **Lerna** (older).
- **How to talk about not knowing it:** "I have not used it. I know monorepos with workspaces. A tool like it adds dependency-aware task running and caching. I would read its docs and set up a small example." Then **a one-line example**:

```jsonc
// turbo.json
{ "tasks": { "build": { "dependsOn": ["^build"], "outputs": ["dist/**"] },
             "test":  { "dependsOn": ["build"] } } }
```

**Remember:** "not knowing a tool" is **normal**; the interviewer cares about **whether you understand the problem it solves**. A quick web search gives the definition; the **reasoning** is what you show.

---

## Part 2: Dependency injection and SOLID

### Cross Question 1: "What is dependency injection?"

**A strong answer:** instead of a class **creating** its dependencies (`new Database()` inside), the class **receives** them (constructor, parameter or framework). **Why:** **testability** (pass a fake), **flexibility** (swap an implementation), **fewer hidden couplings**. Frameworks such as **NestJS** (Node) and Spring (Java) provide a **container** that builds and injects dependencies.

```ts
// without DI: hard to test, tied to one database
class OrderService {
  private db = new PostgresDb();
  create(o) { return this.db.save(o); }
}

// with DI: depends on an interface, easy to test
interface OrderRepo { save(o: Order): Promise<void>; }
class OrderService {
  constructor(private repo: OrderRepo) {}
  create(o: Order) { return this.repo.save(o); }
}
const service = new OrderService(new InMemoryRepo());   // in a test
```

**Kinds:** constructor injection (preferred), setter injection, parameter injection. **Pitfall:** a service locator (looking things up globally) hides dependencies again.

**The candidate's note:** he **forgot** DI in the interview. A common recovery: "I used it without the name: passing a database client into a function so I could mock it in tests." **Link the term to something you have done.**

### Cross Question 2: "Explain SOLID."

| Letter | Rule | One-line example |
|---|---|---|
| **S** | **Single responsibility**: a class has one reason to change | Separate `InvoiceCalculator` from `InvoicePrinter` |
| **O** | **Open/closed**: open to extension, closed to modification | Add a new payment method as a new class, not a new `if` in old code |
| **L** | **Liskov substitution**: a subtype must work wherever its parent works | A `Square` that breaks a `Rectangle`'s `setWidth` contract is wrong |
| **I** | **Interface segregation**: many small interfaces beat one big one | Do not force a read-only client to implement `delete()` |
| **D** | **Dependency inversion**: depend on abstractions, not concrete classes | The service depends on `OrderRepo`, not on a Postgres class (this is what DI helps with) |

**How to answer in an interview:** give **one sentence and one example per letter**, and say that **SOLID is a guide, not a law**; over-applying it creates needless layers.

---

## Part 3: Node.js and databases

### Cross Question: "Node.js fundamentals?"

**A strong answer (a checklist):**
- **Single thread plus event loop**, a **thread pool (libuv)** for file system, DNS, crypto; **never block the loop** with heavy CPU work (use worker threads or another service).
- **Streams** for large data, **backpressure**.
- **Cluster or one process per container** for multiple cores.
- **Error handling:** promise rejections, `uncaughtException` as a last resort, graceful shutdown.
- **Performance:** avoid sync calls on the request path, **profile with `--inspect` and heap snapshots**, connection pooling.

(See the guide on Node fundamentals and work distribution for the details.)

### Cross Question: "Database indexing?"

**A strong answer:**
- An **index** (usually a **B-tree**) keeps keys sorted so a lookup is **O(log n)** instead of scanning the table.
- **Benefits:** fast lookups, ranges, sorting, and joins. **Costs:** **slower writes**, **more storage**.
- **Design:** index columns used in **`WHERE`, `JOIN`, `ORDER BY`**; **composite indexes** follow the **leftmost-prefix rule** (an index on `(a, b)` helps `a` and `a, b`, not `b` alone); **selectivity** matters (an index on a boolean helps little); **covering indexes** include all needed columns.
- **Check with `EXPLAIN`** that the index is used. **Avoid** functions on indexed columns in `WHERE` (they stop index use), and **over-indexing**.

The candidate reported that indexing was a topic he **could answer**, which kept the position "half-way" in his own view. Know it well.

---

## Part 4: What the commentary says about coding rounds

Points the candidate (and the commenters) made, **useful for your preparation**:

1. **Arrays, strings and objects (maps) cover most coding questions** in many interviews. **Practice a set of problems in each**, with **two or three patterns** (two pointers and sliding window, hash map counting, sorting plus scanning).
2. **Know each concept's use in your own company**: if asked "where have you used this?", **have a real example**. Being unable to name a use case ends the discussion faster than a missed definition.
3. **Not knowing a tool is acceptable**; **not knowing fundamentals** is costly. If a question is outside your knowledge: **say so, give the closest thing you know, and explain how you would find out**.
4. **A rejection after five minutes is not a verdict on you**; interviews measure fit on one day. **Do not take it personally**, write down the questions you missed, and **study those** (here: monorepo tooling, DI, SOLID).
5. **Keep your public posts and your interviews separate** and honest. Your claims are checked later through **background verification**, so everything you state must be true.

---

## What to improve (from this interview)

| Gap | Fix |
|---|---|
| Monorepo build tools unknown | Read the docs for one tool, build a two-package example, explain caching |
| Dependency injection forgotten | Learn the constructor-injection example and link it to your own code |
| SOLID incomplete | Memorize one sentence and one example per letter |
| Indexing answered but shallow | Add composite index order, selectivity and `EXPLAIN` |
| Use cases not ready | For every concept you list, keep one real example from your work |

## Common mistakes

- Memorizing definitions with no example.
- Saying "I have not heard of it" and stopping there.
- Over-applying design patterns to small code.
- Indexing every column.
- A composite index in the wrong column order.
- Blocking the Node event loop.

## Practice questions (cover the answers, say them aloud)

1. What is a monorepo, and what does a task-caching build tool add?
2. What are the pros and cons of a monorepo?
3. What is dependency injection? Show it in code.
4. Why does DI make tests easier?
5. Give one example for each SOLID letter.
6. When is SOLID over-applied?
7. How does a B-tree index speed a query, and what does it cost?
8. What is the leftmost-prefix rule?
9. How do you stop a CPU task from blocking Node?
10. Where in your own work have you used each of these ideas?
