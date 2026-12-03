# Interview Prep: System Design and Technical Interviews

Study guides built from 8 long-form technical interviews. Each interview has **two files**:

| File | Use it for |
|---|---|
| `long-guide.md` | Learning. Every question explained in easy words, then the full technical answer, with code and tables |
| `quick-guide.md` | Fast revision. Point to point, one page, read it the night before |

Each guide starts with the **Main Question**, then the **Cross Questions** (the follow-ups the interviewer asks).

## Index

| # | Folder | Topic | Type | Long | Quick |
|---|---|---|---|---|---|
| 01 | [task-orchestration-system-design](01-task-orchestration-system-design) | Design a task orchestration system (queue, workers, outbox, retries, tables) | System design + REST + JavaScript | [long](01-task-orchestration-system-design/long-guide.md) | [quick](01-task-orchestration-system-design/quick-guide.md) |
| 02 | [ai-product-management](02-ai-product-management) | AI feature decisions + a product case (clinic no-shows, RICE) | Product management | [long](02-ai-product-management/long-guide.md) | [quick](02-ai-product-management/quick-guide.md) |
| 03 | [full-stack-ai-engineering](03-full-stack-ai-engineering) | Multi-agent pipeline, RAG, embeddings, Elasticsearch, text-to-SQL, evals | AI engineering | [long](03-full-stack-ai-engineering/long-guide.md) | [quick](03-full-stack-ai-engineering/quick-guide.md) |
| 04 | [product-management-hr-screening](04-product-management-hr-screening) | Recruiter screening call: story, salary, notice period | HR / behavioral | [long](04-product-management-hr-screening/long-guide.md) | [quick](04-product-management-hr-screening/quick-guide.md) |
| 05 | [product-management-tech](05-product-management-tech) | Sole PM: prioritization, PRD, API vs queue, retries, analytics | Technical product management | [long](05-product-management-tech/long-guide.md) | [quick](05-product-management-tech/quick-guide.md) |
| 06 | [startup-cto-round](06-startup-cto-round) | Head of Technology round: outcomes vs outputs, 90-day plan, salary | Leadership | [long](06-startup-cto-round/long-guide.md) | [quick](06-startup-cto-round/quick-guide.md) |
| 07 | [full-stack-engineering](07-full-stack-engineering) | Auth, Lambda, how Python and JS run, retry function, React, event loop | Coding fundamentals | [long](07-full-stack-engineering/long-guide.md) | [quick](07-full-stack-engineering/quick-guide.md) |
| 08 | [engineer-to-product-round](08-engineer-to-product-round) | Engineer moving to product: value in money, growth case, AI tools | Product + engineering | [long](08-engineer-to-product-round/long-guide.md) | [quick](08-engineer-to-product-round/quick-guide.md) |

## How to study

1. Read the **long guide** once, slowly. Do the "What it means" part first, then the answer.
2. Next day, read only the **quick guide** and say each answer out loud.
3. Before an interview, read the quick guide of that topic and the **Common Mistakes** at the end of its long guide.

## Naming rules in this folder

- Folders: `NN-topic-in-kebab-case`, in the order they were added.
- Files: always `long-guide.md` and `quick-guide.md`.
- No company or person names. Topics only.
- Code samples are sketches for learning. They are not tested production code.

## Notes

- The Q&A in these guides was first extracted from transcripts by a local LLM, then rewritten by hand. The "ideal answers" in the raw extraction were not trusted, so the answers here come from standard engineering and product practice.
- `short-url-design.md` is an empty placeholder for a future system design topic.
