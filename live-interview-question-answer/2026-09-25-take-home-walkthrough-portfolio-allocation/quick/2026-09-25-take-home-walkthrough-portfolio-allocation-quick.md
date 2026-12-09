# Take-Home Walkthrough: AI-Built Portfolio Allocation App: Quick Guide

Interview date: 2026-09-25. Fast revision. Full explanation: [2026-09-25-take-home-walkthrough-portfolio-allocation-long.md](../long/2026-09-25-take-home-walkthrough-portfolio-allocation-long.md).

Tags: product-management, ai-llm-agents, python

## Main question
Explain the wealth-management app you built (mostly with AI), trace how funds are picked, debug it live, and say how you keep control of AI-written code.

**Answer in one line:** a **deterministic rules pipeline** (answers, band, groups, sleeves, constraints, rank, pick, drop small, redistribute, versioned report) with an **LLM limited to one step less risk**, and I **defend decisions, not lines**.

## Pipeline to say
Questionnaire, **risk band** (rules, no AI), free text read by LLM (**only one step down**), groups, **sleeves**, constraints, filter candidates, **score and rank** (cost, size, fit, volatility), pick top N, **min position 2 percent**, redistribute, **immutable versioned report**.

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | Why deterministic? | Money advice must be repeatable and auditable. LLM only for soft input, with a hard guardrail |
| 2 | ETF? | Basket traded on an exchange, usually **passive**, follows an index, fees about 0.1 percent. Mutual fund: active manager, higher fees, priced daily |
| 3 | Index vs exchange? | Exchange = marketplace. Index = list of stocks by a rule, made by a third party. ETF tracks the index |
| 4 | How do you fill 58 percent? | Sleeve targets, filter by sleeve and constraints, **score by weighted ranks**, sort, pick top N, min/max size, drop small, **redistribute**, check sum |
| 5 | Weights fine, picks poor: debug? | Fix one test input. **Bisect stages**. Log candidates and scores. Check sort direction and nulls. Hand-calculate three. Write a failing test. Fix at the right layer |
| 6 | AI built it. What do you defend? | **Choices, design, algorithms**, not lines. Plan first, small slices, design notes, user stories, tests |
| 7 | How do teams balance AI and hand code? | Almost no hand code. Time on **planning and verification**. Ask mode, plan mode, review plan, build, test. Author is accountable |

## What went wrong in the interview
- Could not trace instrument selection for 30 minutes.
- Confused index and exchange, unsure what an ETF holds.
- Needed three hints to start logging.
- Admitted late that AI built it in one shot.

## Words in 10 seconds
- **Sleeve:** a sub-bucket of an asset group with a target weight.
- **Guardrail:** hard limit on what a model may do.
- **Tolerance:** allowed gap from a target.
- **Redistribute:** give a dropped position's weight to the others.
- **Immutable report:** saved once, never edited.
- **Bisect:** check the middle stage to find where output goes wrong.

## Say-it-aloud rules
1. Run the app with logs before any review.
2. Keep a one-page flow with real numbers.
3. Learn ten domain words.
4. Stuck? "Give me a minute to read this", then log and run.
5. State what AI built and what you own.
6. Defend decisions, not code lines.

## Mistakes to avoid
- Submitting what you cannot trace.
- One giant prompt, one giant file.
- LLM allowed to raise risk.
- Wrong sort direction in a score.
- No tests on core rules.
- Guessing aloud instead of reading.
