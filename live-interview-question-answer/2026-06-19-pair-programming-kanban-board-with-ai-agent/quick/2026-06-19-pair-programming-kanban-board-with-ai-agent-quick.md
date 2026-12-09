# Pair-Programming Round: Build a Kanban Board with an AI Agent: Quick Guide

Interview date: 2026-06-19. Fast revision. Full explanation and code: [2026-06-19-pair-programming-kanban-board-with-ai-agent-long.md](../long/2026-06-19-pair-programming-kanban-board-with-ai-agent-long.md).

Tags: engineering-practices, coding-dsa, databases-sql, ai-llm-agents

## Main question
Build a Kanban board (boards, columns, tasks, drag and drop, reorder, persistence) live with an AI agent. Approach and design count more than finishing.

**Answer in one line:** **clarify, write a spec file, review the schema, build in phases, commit each phase**, and choose a **deliberate ordering model** (fractional rank or an order array).

## Ordering options
- **A. Integer order, renumber:** many writes per move.
- **B. Order array on column:** one update, keep in sync.
- **C. Fractional rank:** one write, rebalance rarely. Best default.
- **D. Linked list:** hard to query.

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | First steps? | Clarify terms, write the user flow, list optional items, make a spec file |
| 2 | Why a spec file? | Shared knowledge base. Anyone or any agent picks one task |
| 3 | Move C before B? | Created date cannot express it. Use rank between neighbours |
| 4 | Why not `updatedAt`? | Changes on every edit, not a position |
| 5 | Order array on column? | One write, but two places to sync on create, update, delete |
| 6 | N+1 for column plus tasks? | One query by `boardId`, sort by column and rank. Or `populate` only title |
| 7 | Indexes? | `boardId`, `columnId`, compound `(boardId, columnId, rank)` |
| 8 | Concurrent moves? | Server computes rank, version number for optimistic lock |
| 9 | Scale to 10,000 tasks? | Not needed now. Know replicas and cache for later |
| 10 | Use of AI agent? | Plan, run step by step, read output aloud, verify schema, commit per phase |
| 11 | UX with more time? | Click card for detail view, icons not buttons, drag handles, search and sort |

## What went wrong
- Screen share failed for ten minutes.
- First ordering answer used created date.
- Reviewed the AI schema late.
- UI polish ran out of time.

## Words in 10 seconds
- **Fractional index:** value between neighbours.
- **Optimistic lock:** reject stale writes by version.
- **N+1:** one query per child.
- **Spec file:** written plan for people and agents.
- **Boilerplate:** prepared starter project.

## Say-it-aloud rules
1. Test the call setup the day before.
2. Clarify, then spec, then build.
3. Review every AI schema.
4. One write per move.
5. Commit per phase.
6. Say what you would improve and why.

## Mistakes to avoid
- Timestamp as order.
- Renumbering all rows.
- Query per task.
- Client-side rank.
- Unread AI output.
