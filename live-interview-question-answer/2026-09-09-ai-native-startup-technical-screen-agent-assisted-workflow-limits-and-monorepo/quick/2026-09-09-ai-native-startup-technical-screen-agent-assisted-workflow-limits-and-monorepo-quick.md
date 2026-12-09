# AI-Native Startup Technical Screen: Agent-Assisted Workflow, What Agents Should Not Do, and Monorepo: Quick Guide

Interview date: 2026-09-09. Fast revision. Full explanation: [2026-09-09-ai-native-startup-technical-screen-agent-assisted-workflow-limits-and-monorepo-long.md](../long/2026-09-09-ai-native-startup-technical-screen-agent-assisted-workflow-limits-and-monorepo-long.md).

Tags: ai-llm-agents, engineering-practices, devops-cloud

## Main question
"How much of your work do agents do? What is your pipeline? What would you not let agents do? Why a monorepo? What role do you want?"

**Answer in one line:** **plan and spec first, agents build and test in small issues, automated review then human review, agents may draft anything but act only with narrow reviewed permissions, and keep humans on security, databases and cross-service design.**

## Pipeline in short
Plan, spec through a question-asking skill, split into issues, build with project rules, many tests, automated PR review, human review, pipeline checks, release.

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | Feature gating? | Flag decides who sees a feature. Gradual rollout, plans, kill switch, tests |
| 2 | Monorepo benefits? | One source of truth, atomic changes, reuse, consistent tooling, easy refactors |
| 3 | Monorepo costs? | Build time, coarse access, large repository, best with one language |
| 4 | Framework or own harness? | Frameworks for speed. Own harness when you need control of state, retries, tracing |
| 5 | Your agent pipeline? | Stages table: plan, spec, build, test, review, ship, with your review at each |
| 6 | Hand-written code share? | Under five percent, but I design, review and test everything. Give results |
| 7 | Not let agents do? | Security code, production database, cross-service design, releases |
| 8 | How to allow safely? | Draft only, human applies, read-only access, approvals in the pipeline |
| 9 | DevOps exposure? | Name what you built, say what you have not run |
| 10 | Role you want? | Product and tech intersection, design and customers, agents handle routine work |

## What went wrong
- Short monorepo answer.
- Framework-only answer with no trade-off.
- A negative-sounding reason about problem solving.
- General DevOps claim.

## Words in 10 seconds
- **Gating:** flag per user.
- **Harness:** code around the model.
- **Least privilege:** minimum access.
- **Human in the loop:** person approves.
- **Configurable:** customers change settings, not code.

## Say-it-aloud rules
1. Agents draft, humans decide.
2. Specs before code.
3. Narrow permissions.
4. Show results for claims.
5. Honest cloud scope.
6. Positive role language.

## Mistakes to avoid
- Production write access for agents.
- No human owner for design.
- Flags never removed.
- Monorepo without caching.
- Saying agents do everything.
