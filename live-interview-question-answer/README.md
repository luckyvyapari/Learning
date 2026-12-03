# Live Interview: Question and Answer Guides

Study guides built from 9 long-form technical interviews. **One folder per role.** Inside each role folder there are two folders:

| Folder | File | Use it for |
|---|---|---|
| `long/` | `<date>-<role>-long.md` | Learning. Every question explained in easy words, then the full technical answer, with code and tables |
| `quick/` | `<date>-<role>-quick.md` | Fast revision. Point to point, one page, read it the night before |

Each guide starts with the **Main Question**, then the **Cross Questions** (the follow-ups the interviewer asks).

## Folder layout

```
live-interview-question-answer/
  README.md
  <date>-<role>/                      date first, so folders sort by time
    long/<date>-<role>-long.md
    quick/<date>-<role>-quick.md
```

## Roles

| Newest | Role folder | Interview | Type | Guides |
|---|---|---|---|---|
| 01 | [2026-12-03-full-stack-ai-engineer](2026-12-03-full-stack-ai-engineer) | Full-stack AI engineer: multi-zone micro-frontends, shared state, widget registry, SSE streaming and resume, hallucination checks, RAG, financial chunking | Frontend architecture + AI | [long](2026-12-03-full-stack-ai-engineer/long/2026-12-03-full-stack-ai-engineer-long.md), [quick](2026-12-03-full-stack-ai-engineer/quick/2026-12-03-full-stack-ai-engineer-quick.md) |
| 02 | [2026-12-02-system-design-engineer](2026-12-02-system-design-engineer) | System design (task orchestration): Design a task orchestration system: queue, workers, outbox, retries, tables | System design + REST + JavaScript | [long](2026-12-02-system-design-engineer/long/2026-12-02-system-design-engineer-long.md), [quick](2026-12-02-system-design-engineer/quick/2026-12-02-system-design-engineer-quick.md) |
| 03 | [2026-12-02-engineer-to-product-manager](2026-12-02-engineer-to-product-manager) | Engineer moving to product manager: Value in money, growth case, AI tools, vague problem to delivery | Product + engineering | [long](2026-12-02-engineer-to-product-manager/long/2026-12-02-engineer-to-product-manager-long.md), [quick](2026-12-02-engineer-to-product-manager/quick/2026-12-02-engineer-to-product-manager-quick.md) |
| 04 | [2026-11-30-full-stack-engineer](2026-11-30-full-stack-engineer) | Full-stack engineer: Auth, Lambda, how Python and JS run, retry function, React, event loop | Coding fundamentals | [long](2026-11-30-full-stack-engineer/long/2026-11-30-full-stack-engineer-long.md), [quick](2026-11-30-full-stack-engineer/quick/2026-11-30-full-stack-engineer-quick.md) |
| 05 | [2026-11-24-startup-cto](2026-11-24-startup-cto) | Startup CTO / Head of Technology: Outcomes vs outputs, 30-60-90 plan, salary | Leadership | [long](2026-11-24-startup-cto/long/2026-11-24-startup-cto-long.md), [quick](2026-11-24-startup-cto/quick/2026-11-24-startup-cto-quick.md) |
| 06 | [2026-11-13-technical-product-manager](2026-11-13-technical-product-manager) | Technical product manager: Sole PM: prioritization, PRD, API vs queue, retries, analytics | Technical product management | [long](2026-11-13-technical-product-manager/long/2026-11-13-technical-product-manager-long.md), [quick](2026-11-13-technical-product-manager/quick/2026-11-13-technical-product-manager-quick.md) |
| 07 | [2026-11-02-product-manager-hr-screening](2026-11-02-product-manager-hr-screening) | Product manager: HR screening call: Recruiter screening: story, salary, notice period | HR / behavioral | [long](2026-11-02-product-manager-hr-screening/long/2026-11-02-product-manager-hr-screening-long.md), [quick](2026-11-02-product-manager-hr-screening/quick/2026-11-02-product-manager-hr-screening-quick.md) |
| 08 | [2026-10-17-ai-engineer](2026-10-17-ai-engineer) | AI engineer: Multi-agent pipeline, RAG, embeddings, Elasticsearch, text-to-SQL, evals | AI engineering | [long](2026-10-17-ai-engineer/long/2026-10-17-ai-engineer-long.md), [quick](2026-10-17-ai-engineer/quick/2026-10-17-ai-engineer-quick.md) |
| 09 | [2026-10-16-ai-product-manager](2026-10-16-ai-product-manager) | AI product manager: AI feature decisions + a product case (clinic no-shows, RICE) | Product management | [long](2026-10-16-ai-product-manager/long/2026-10-16-ai-product-manager-long.md), [quick](2026-10-16-ai-product-manager/quick/2026-10-16-ai-product-manager-quick.md) |

## How to study

1. Read the **long** guide once, slowly. Read "What it means" first, then the answer.
2. Next day, read only the **quick** guide and say each answer out loud.
3. Before an interview, read the quick guide of that role and the **Common Mistakes** at the end of its long guide.

## Naming rules

- Main folder: `live-interview-question-answer`.
- Role folder: interview date (`yyyy-mm-dd`, the day the interview was posted) then the role in kebab-case, for example `2026-11-24-startup-cto`. Sorted by name, the newest interview is always at the bottom of the folder list. In the table below the newest is first.
- Files: `<date>-<role>-long.md` inside `long/`, `<date>-<role>-quick.md` inside `quick/`.
- No company or person names. Roles and topics only.
- To add a role: create `<date>-<role>/long/<date>-<role>-long.md` and `<date>-<role>/quick/<date>-<role>-quick.md`, then add a row above.
- Code samples are sketches for learning. They are not tested production code.

## Notes

- The Q&A was first extracted from transcripts by a local LLM, then rewritten by hand. The "ideal answers" in the raw extraction were not trusted. The answers here come from standard engineering and product practice.
