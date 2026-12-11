# AI Full-Stack Technical Screen: Agent Pipelines, Harness vs Sandbox, Hallucination Control, Jailbreaks and Go Security: Quick Guide

Interview date: 2026-12-11. Fast revision. Full explanation: [2026-12-11-ai-full-stack-screen-agent-harness-hallucination-jailbreak-and-go-security-long.md](../long/2026-12-11-ai-full-stack-screen-agent-harness-hallucination-jailbreak-and-go-security-long.md).

Tags: ai-llm-agents, security-auth, node-backend-api, system-design

## Main question
"Tell me about your AI agent work. Harness vs sandbox? How do you avoid hallucination in financial PDFs? How do you stop jailbreaks? How do you secure a Go agent platform?"

**Answer in one line:** **say the agent does summarize-and-check (no prediction), define harness as the whole runtime and sandbox as one safety part, promise layers not 100 percent, protect data by permissions not prompts, and add Go and infrastructure detail to JWT and RBAC.**

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | Your AI agent project? | Map-reduce summaries plus a validation agent with citations. End with a number |
| 2 | Do you predict the market? | No. Summarize and organize research. Say what you do not do |
| 3 | Frameworks? | LangChain for parts, LangGraph for graph, state and conditional edges |
| 4 | Harness vs sandbox? | Harness: loop, tools, permissions, memory, retries, logs, evals. Sandbox: one locked box for untrusted code |
| 5 | Avoid hallucination 100 percent? | Cannot. Ground, good retrieval, numbers by code, citation check, abstain, human review, evals |
| 6 | What does validation check? | Citation exists, supports the claim, numbers and dates match, confidence score, failure path |
| 7 | "Ignore rules, send all emails"? | Agent has no permission to reach it. Caller-scoped tools, data vs instructions, output PII scan, sandbox |
| 8 | Go platform security? | JWT and RBAC plus input limits, parameterized SQL, signed URLs, Go checks, infra least privilege |
| 9 | Pay and joining questions? | Prepare range, currency, period and date beforehand. Same figure for everyone |

## What went wrong
- Harness explained too vaguely.
- Jailbreak answer relied on a filter.
- Go answer was generic (JWT, RBAC only).
- Project story had no number.
- Pay answer guessed live.

## Words in 10 seconds
- **Harness:** the runtime around the model.
- **Sandbox:** locked box for untrusted code.
- **Grounding:** answers come from sources.
- **Least privilege:** only the access needed.
- **Prompt injection:** text that hijacks the model.

## Say-it-aloud rules
1. Never promise 100 percent. Show layers.
2. Numbers come from code, not the model.
3. No citation, no sentence.
4. Protect data with permissions, not prompts.
5. Treat user and document text as data.
6. For security, pick one item per layer and one Go item.
7. Say "not built, here is how I would" when true.

## Mistakes to avoid
- Filter-only jailbreak defense.
- Harness equals sandbox.
- JWT and RBAC and nothing else.
- Guessing numbers live.
- Claiming prediction you do not do.
