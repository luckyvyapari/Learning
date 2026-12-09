# AI Product Management Interview: Quick Guide

Full explanation: [2026-10-16-ai-product-manager-long.md](../long/2026-10-16-ai-product-manager-long.md)

Tags: product-management, ai-llm-agents

## Main question
1. Explain the product decisions behind an AI summarization feature.
2. Solve a case: a clinic with 40 slots a day loses about 25% to no-shows. Ops wants a WhatsApp chatbot. What do you do?

## Product case pattern (use every time)
**Clarify, quantify, find cause, goal, options, pick, measure.**

## Intro (60 seconds)
Present (role), Proof (one result with a number), Pivot (why this role).

## "Why did you build X?"
**Problem, Evidence, Options, Decision, Result.**
- Problem: sessions took 20 to 25 minutes (information overload).
- Options: single prompt, then add filtering, then multi-agent.
- Say one thing you chose NOT to build.

## "Good enough to ship?"
- Scoring step with a threshold (below 80%, do not show).
- Measure: faithfulness, coverage, latency, user feedback, hallucination rate.
- Ship: internal, small beta, everyone, with an off switch.

## "No eval system?"
Admit it. Then give the plan:
1. Golden set (100 to 200 cases).
2. Automated faithfulness + coverage checks.
3. Weekly human sample.
4. Regression gate before shipping.
5. Production feedback monitoring.

## User discovery (remote users)
- 3 to 5 interviews a week, in their time zone.
- Analytics, tickets, session recordings.
- Sales and support sync.
- Beta group.
- Say "regular rhythm", not "ad hoc".

## The clinic case
- **Numbers:** 40 slots x 25% = **10 empty slots per day per clinic**.
- **Questions to ask:**
  - Same loss in all clinics, or outliers?
  - No-show vs late cancel? Which days?
  - Booking journey and drop-off? Payment step?
  - Current reminders? What happens to a cancelled slot?
  - Operational causes (wait time, distance, price)?
- **Non-product causes:** long waits, treatment not valued, hard to reach, unclear cancel policy, busy front desk.
- **Problem:** ~25% of slots lost.
- **Objective:** 25% to 12% in 3 months.
- **Metrics:** no-show rate, slot fill rate, revenue per slot, confirmation rate.
- **Guardrails:** booking conversion, patient satisfaction.

## Prioritize with RICE
RICE = (Reach x Impact x Confidence) / Effort.

| Feature | Verdict |
|---|---|
| 1. Two-way WhatsApp reminder | **Pick** (cheap, proven) |
| 2. Waitlist backfill | **Pick** (turns a cancel into revenue) |
| 3. Risk score | Later (needs data) |
| 4. Deposit | Careful (may reduce bookings), try for high-risk only |
| 5. Dashboard | Drop (shows, does not fix) |

Plan: 4-week pilot in 3 clinics vs 3 control clinics.

## Alternative view
- Dashboard alone is useless.
- Risk score + waitlist backfill: flag frequent cancellers, refill their slots first.
- Deposit only for high-risk patients.
- Phases: reminders, then backfill, then risk score.

## Mistakes to avoid
- Jumping to the chatbot before the cause.
- Misreading numbers (40 slots in ONE clinic).
- "We are lean" instead of a plan.
- Framework name without scores.
- No success or guardrail metric.
