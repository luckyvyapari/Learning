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


## Candidate ne kya kaha (call se) aur farq
| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| 1. Pehle steps? | Clarify kiya ("request matlab task?"), user flow aur optional items bataye | Achhi shuruaat; par pehle 10 min screen-share issue mein gaye |
| 2. Spec file kyun? | Spec file banakar bola yeh sabke liye common knowledge base hai | AI agent ko track par rakhne ke liye bahut achhi aadat thi |
| 3. C ko B se pehle move? | Pehle default 0 aur created date se sort bola, phir renumber/array par aaya | Created date move express nahi karta; fractional rank (C) options ke saath chuno |
| 4. `updatedAt` kyun nahi? | Khud kaha ki title/description edit par bhi `updatedAt` badal jaata hai | Bilkul sahi; timestamp ko kabhi ordering key mat banao |
| 5. Column par order array? | Column mein `taskOrder` array ka idea diya aur sync risk pehchana | Create/update/delete par do jagah sync aur concurrent overwrite risk bhi jodo |
| 6. Column plus tasks ka N+1? | N+1 samjhaya aur sirf zaroori fields `populate` karne ka fix diya | `boardId` se ek query aur `(boardId, columnId, rank)` sort sabse clean hai |
| 7. Indexes? | `boardId` aur `columnId` foreign keys par indexes rakhe | Common query ke liye compound index `(boardId, columnId, rank)` jodo |
| 8. Concurrent moves? | Call par optimistic locking par deep baat nahi hui | Server-side rank computation aur version number (optimistic lock) jodo |
| 9. 10,000 tasks tak scale? | Read-heavy system kehkar baad mein caching layer/replicas suggest kiye | Interviewer ne kaha abhi over-optimize mat karo, simple rakho |
| 10. AI agent ka use? | Spec likhkar phases mein build kiya, har phase commit aur output review kiya | Schema par design change aaye to rukkar code stress-test karo |
| 11. Zyada time mein UX? | Card click detail view, icons (Edit/Delete buttons ki jagah), drag handles, search/sort | Concrete aur user-focused; pehle thin vertical slice complete karna tha |
