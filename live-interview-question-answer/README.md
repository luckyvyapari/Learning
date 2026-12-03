# Live Interview: Question and Answer Guides

Study guides built from 8 long-form technical interviews. **One folder per role.** Inside each role folder there are two folders:

| Folder | File | Use it for |
|---|---|---|
| `long/` | `<role>-long.md` | Learning. Every question explained in easy words, then the full technical answer, with code and tables |
| `quick/` | `<role>-quick.md` | Fast revision. Point to point, one page, read it the night before |

Each guide starts with the **Main Question**, then the **Cross Questions** (the follow-ups the interviewer asks).

## Folder layout

```
live-interview-question-answer/
  README.md
  <role>/
    long/<role>-long.md
    quick/<role>-quick.md
```

## Roles

| # | Role folder | Interview | Type | Guides |
|---|---|---|---|---|
| 01 | [system-design-engineer](system-design-engineer) | System design (task orchestration): Design a task orchestration system: queue, workers, outbox, retries, tables | System design + REST + JavaScript | [long](system-design-engineer/long/system-design-engineer-long.md), [quick](system-design-engineer/quick/system-design-engineer-quick.md) |
| 02 | [ai-product-manager](ai-product-manager) | AI product manager: AI feature decisions + a product case (clinic no-shows, RICE) | Product management | [long](ai-product-manager/long/ai-product-manager-long.md), [quick](ai-product-manager/quick/ai-product-manager-quick.md) |
| 03 | [ai-engineer](ai-engineer) | AI engineer: Multi-agent pipeline, RAG, embeddings, Elasticsearch, text-to-SQL, evals | AI engineering | [long](ai-engineer/long/ai-engineer-long.md), [quick](ai-engineer/quick/ai-engineer-quick.md) |
| 04 | [product-manager-hr-screening](product-manager-hr-screening) | Product manager: HR screening call: Recruiter screening: story, salary, notice period | HR / behavioral | [long](product-manager-hr-screening/long/product-manager-hr-screening-long.md), [quick](product-manager-hr-screening/quick/product-manager-hr-screening-quick.md) |
| 05 | [technical-product-manager](technical-product-manager) | Technical product manager: Sole PM: prioritization, PRD, API vs queue, retries, analytics | Technical product management | [long](technical-product-manager/long/technical-product-manager-long.md), [quick](technical-product-manager/quick/technical-product-manager-quick.md) |
| 06 | [startup-cto](startup-cto) | Startup CTO / Head of Technology: Outcomes vs outputs, 30-60-90 plan, salary | Leadership | [long](startup-cto/long/startup-cto-long.md), [quick](startup-cto/quick/startup-cto-quick.md) |
| 07 | [full-stack-engineer](full-stack-engineer) | Full-stack engineer: Auth, Lambda, how Python and JS run, retry function, React, event loop | Coding fundamentals | [long](full-stack-engineer/long/full-stack-engineer-long.md), [quick](full-stack-engineer/quick/full-stack-engineer-quick.md) |
| 08 | [engineer-to-product-manager](engineer-to-product-manager) | Engineer moving to product manager: Value in money, growth case, AI tools, vague problem to delivery | Product + engineering | [long](engineer-to-product-manager/long/engineer-to-product-manager-long.md), [quick](engineer-to-product-manager/quick/engineer-to-product-manager-quick.md) |

## How to study

1. Read the **long** guide once, slowly. Read "What it means" first, then the answer.
2. Next day, read only the **quick** guide and say each answer out loud.
3. Before an interview, read the quick guide of that role and the **Common Mistakes** at the end of its long guide.

## Naming rules

- Main folder: `live-interview-question-answer`.
- Role folder: the role in kebab-case (`startup-cto`, `ai-product-manager`).
- Files: `<role>-long.md` inside `long/`, `<role>-quick.md` inside `quick/`.
- No company or person names. Roles and topics only.
- To add a role: create `<role>/long/<role>-long.md` and `<role>/quick/<role>-quick.md`, then add a row above.
- Code samples are sketches for learning. They are not tested production code.

## Notes

- The Q&A was first extracted from transcripts by a local LLM, then rewritten by hand. The "ideal answers" in the raw extraction were not trusted. The answers here come from standard engineering and product practice.
