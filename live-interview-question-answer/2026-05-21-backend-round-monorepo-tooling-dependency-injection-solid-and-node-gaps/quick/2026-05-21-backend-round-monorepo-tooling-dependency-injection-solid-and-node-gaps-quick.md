# Backend Third Round: Monorepo Tooling, Dependency Injection, SOLID and Node Gaps: Quick Guide

Interview date: 2026-05-21. Fast revision. Full explanation: [2026-05-21-backend-round-monorepo-tooling-dependency-injection-solid-and-node-gaps-long.md](../long/2026-05-21-backend-round-monorepo-tooling-dependency-injection-solid-and-node-gaps-long.md).

Tags: engineering-practices, javascript-typescript, databases-sql

## Main question
Topics reported as asked: **monorepo build tool, dependency injection, SOLID, Node.js, database indexing**. The audio is mostly commentary, so this guide covers the **concepts to know**.

**Answer in one line:** **explain the problem each tool or rule solves, give one small example, and when you do not know something say what you know nearby and how you would learn it.**

## Concepts in short
- **Monorepo tool:** dependency-aware task order, caching by input hash, remote cache, run only what changed.
- **DI:** pass dependencies in (constructor) instead of creating them inside. Testable, swappable.
- **SOLID:** Single responsibility, Open/closed, Liskov, Interface segregation, Dependency inversion.
- **Index:** B-tree, fast reads, slower writes, leftmost prefix, check with `EXPLAIN`.

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | What is a monorepo? | Many apps and packages in one repository. Shared code, atomic changes. Needs tooling |
| 2 | What does Turborepo add? | Task graph, parallel runs, caching, remote cache, affected-only builds |
| 3 | What is DI? | Receive dependencies from outside. Easy to fake in tests |
| 4 | DI pitfall? | Service locator hides dependencies |
| 5 | SOLID in one line each? | One reason to change. Extend not edit. Subtype substitutable. Small interfaces. Depend on abstractions |
| 6 | When is SOLID too much? | Small code with needless layers |
| 7 | Index how? | Sorted keys, O(log n). Costs writes and storage |
| 8 | Composite index rule? | Leftmost prefix. `(a,b)` helps `a` and `a,b`, not `b` |
| 9 | Node blocking? | Heavy CPU blocks the loop. Use workers |
| 10 | Do not know a tool? | Say what you know, the problem it solves, how you would learn |

## What went wrong
- Did not know the monorepo tool.
- Forgot dependency injection.
- Could not name a use case for a concept.
- Took a five-minute end personally.

## Words in 10 seconds
- **Monorepo:** one repository, many packages.
- **DI:** dependencies passed in.
- **Inversion:** depend on interfaces.
- **Index:** shortcut to rows.
- **Cache hit:** reuse a past result.

## Say-it-aloud rules
1. Problem, then tool.
2. One example per concept.
3. Tie each idea to your own work.
4. "Not used, but here is how I would learn it."
5. Arrays, strings, objects: practice patterns.
6. Everything you state must be true.

## Mistakes to avoid
- Definitions without examples.
- Stopping at "never heard of it".
- Over-indexing.
- Wrong composite index order.
- Blocking the event loop.
