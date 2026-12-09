# CTO Screening: AI Projects, Data Quality, a Client Escalation and the Senior Engineer's Role in the AI Era: Quick Guide

Interview date: 2026-08-31. Fast revision. Full explanation: [2026-08-31-cto-screen-ai-projects-incident-lessons-and-senior-role-in-ai-era-long.md](../long/2026-08-31-cto-screen-ai-projects-incident-lessons-and-senior-role-in-ai-era-long.md).

Tags: engineering-leadership, ai-llm-agents, behavioral-hr

## Main question
"Why hire a senior engineer when AI writes the code and juniors with AI output so much?"

**Answer in one line:** a senior **decides what to build (spec)**, sets **guardrails (tests, CI, human review, rollback)**, owns **hard-to-undo architecture**, **communicates across AI, team and stakeholders**, judges **risk**, and **grows others**.

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | What did you build? | Dashboards, white-label products, APIs on top of the data team's pipeline. Be precise |
| 2 | Authenticity of agent data? | Citation on every field, official sources first, quote check, schema validation, cross-check, correction path |
| 3 | Conversational AI use case? | Insurance chatbot: intent, details, API comparison, payment tokens in chat. Add human fallback, confirmations, PII masking |
| 4 | Pipeline data quality? | Weight sources by trust, user-adjustable. Plus anomaly and freshness checks |
| 5 | Change safety? | Tests, replay old data, feature flags, staged rollout, rollback, business-metric alerts |
| 6 | Escalation bug? | Percent change on tiny counts. Fix: minimum volume, normalize against history |
| 7 | Why did the client find it? | Own it. Replay, canary, alert-rate monitor, new-stock checklist |
| 8 | Role of senior in AI era? | Spec, guardrails, architecture, communication, risk judgment, mentoring |
| 9 | No QA role? | Every pull request tested by another person on a preview environment |
| 10 | Questions to ask? | Biggest challenge, 90-day success, on-call, priority rules |

## What went wrong
- Answered data quality but not change safety.
- "No QA" used as a reason.
- No numbers in the senior-role answer.
- Did not ask about 90-day success.

## Words in 10 seconds
- **Citation:** claim linked to a source.
- **Normalization:** put numbers on one scale.
- **Canary:** run new rule quietly beside the old one.
- **Guardrail:** check that stops bad changes.
- **POC:** quick proof of an idea.

## Say-it-aloud rules
1. Symptom, cause, fix, prevention.
2. Every AI claim has a source.
3. Percent change needs a volume floor.
4. Review matters more when code is cheap.
5. Numbers in every story.
6. Always ask about the 90 days.

## Mistakes to avoid
- "Model hallucinated" with no fix.
- Percent change on tiny counts.
- AI review replacing human review.
- No staged rollout.
- No questions at the end.
