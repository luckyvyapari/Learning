# Pair-Programming Round (Hinglish): AI Agent ke saath Kanban Board banana: Quick Guide

Interview date: 2026-06-19. Tez revision. Poori explanation aur code: [hinglish long](../long/2026-06-19-pair-programming-kanban-board-with-ai-agent-hinglish-long.md) | English: [quick](../../2026-06-19-pair-programming-kanban-board-with-ai-agent/quick/2026-06-19-pair-programming-kanban-board-with-ai-agent-quick.md)

Tags: engineering-practices, coding-dsa, databases-sql, ai-llm-agents

## Main question
AI agent ke saath live Kanban board banao (boards, columns, tasks, drag and drop, reorder, persistence). Approach aur design khatam karne se zyada count karte hain.

**Ek line mein jawab:** **clarify karo, spec file likho, schema review karo, phases mein build karo, har phase commit karo**, aur **soch-samajhkar ordering model** chuno (fractional rank ya order array).

## Ordering options
- **A. Integer order, renumber:** har move par kai writes.
- **B. Column par order array:** ek update, sync rakhna.
- **C. Fractional rank:** ek write, kabhi kabhi rebalance. Best default.
- **D. Linked list:** query mushkil.

## Cross questions, point to point

| # | Sawal | Chhota jawab |
|---|---|---|
| 1 | Pehle steps? | Terms clarify, user flow likho, optional items ginao, spec file banao |
| 2 | Spec file kyun? | Shared knowledge base. Koi bhi ya koi agent ek task uthata hai |
| 3 | C ko B se pehle move? | Created date express nahi kar sakta. Padosiyon ke beech rank use karo |
| 4 | `updatedAt` kyun nahi? | Har edit par badalta hai, position nahi |
| 5 | Column par order array? | Ek write, lekin create, update, delete par do jagah sync |
| 6 | Column plus tasks ka N+1? | `boardId` se ek query, column aur rank se sort. Ya sirf title `populate` |
| 7 | Indexes? | `boardId`, `columnId`, compound `(boardId, columnId, rank)` |
| 8 | Concurrent moves? | Server rank compute karta hai, optimistic lock ke liye version number |
| 9 | 10,000 tasks tak scale? | Abhi zaroorat nahi. Baad ke liye replicas aur cache jaano |
| 10 | AI agent ka use? | Plan, step by step chalao, output zor se padho, schema verify, har phase commit |
| 11 | Zyada time mein UX? | Detail view ke liye card click, buttons ki jagah icons, drag handles, search aur sort |

## Kya galat gaya
- Screen share das minute fail.
- Pehle ordering jawab mein created date.
- AI schema der se review kiya.
- UI polish ke liye time khatam.

## 10 second mein words
- **Fractional index:** padosiyon ke beech ki value.
- **Optimistic lock:** version se purani writes reject.
- **N+1:** har child ke liye ek query.
- **Spec file:** logon aur agents ke liye likha plan.
- **Boilerplate:** taiyaar starter project.

## Zor se bolne ke rules
1. Ek din pehle call setup test karo.
2. Clarify, phir spec, phir build.
3. Har AI schema review karo.
4. Har move par ek write.
5. Har phase commit.
6. Bolo kya behtar karoge aur kyun.

## Mistakes jo avoid karni hain
- Timestamp ko order banana.
- Saari rows renumber karna.
- Har task ke liye query.
- Client-side rank.
- Bina padha AI output.
