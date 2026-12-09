# Technical Product Management Interview: Quick Guide

Full explanation: [2026-11-13-technical-product-manager-long.md](../long/2026-11-13-technical-product-manager-long.md)

Tags: product-management, ai-llm-agents, system-design

## Main question
You are the only PM in a small team. How do you handle requirements, prioritization, client-specific asks, metrics, and a PRD for a technical integration? Plus technical depth (ML vs LLM, analytics, API vs queue, retries).

## Prioritization
- Sources: tickets, user interviews, analytics, sales, leadership.
- One backlog, tagged.
- Score with **RICE** = (Reach x Impact x Confidence) / Effort.
- Tie to the quarter's goal.
- Capacity split: e.g. 60% roadmap, 20% bugs/debt, 20% customer asks.
- Share a roadmap. Say "no" with a reason.

## Client-specific vs generic
- Ask: one client or a pattern? Revenue? Fits vision?
- 2+ clients or strategic = **generic**.
- One strategic client = custom but **isolated** with **feature flags / per-tenant config**.
- Track custom work as debt. Charge for customization.

## ML vs LLM
- ML: narrow measurable tasks, you control it, needs labelled data.
- LLM: language and summaries, cheap to start, risk of hallucination.
- Decide with **evaluation sets**.
- LLM alone does not know private user data, so use **RAG + trust layer** (guardrails, source citation, confidence score).

## Who decides architecture
PM owns the what and why. Engineering owns the how. Decide together with trade-offs on cost, quality, timeline.

## Analytics
- Track: key events, time per session, feedback per signal, activation, retention, funnels.
- Google Analytics = traffic. **PostHog** = product analytics + feature flags + A/B tests + session replay, can self-host.

## Coding as a PM
Name stack honestly. Use AI for boilerplate, tests, exploration. Review everything. Core logic and security yourself.

## API and MCP customers
Clients wanted APIs, then wanted to bring their own LLM. Expose data and actions through APIs and an MCP server. Add auth, rate limits, metering, versioning, docs.

## PRD outline (integration example)
1. Overview
2. Problem statement
3. Goals and non-goals
4. Users and stakeholders
5. Scope (fields, dealerships, backfill)
6. Functional requirements (extract, transform, send, updates not duplicates, auth, idempotent)
7. Non-functional (p95 latency, 99.9% delivery, scale, security, compliance)
8. Edge cases and errors (schema mismatch, empty day, partial failure, duplicates, time zones, retries)
9. Success metrics
10. Rollout (pilot, expand, rollback)
11. Dependencies and risks
12. Open questions
13. Appendix (field mapping, payloads, diagram)

## Integration success metrics
Delivery success rate (main), error rate, freshness, completeness, duplicate rate, reconciliation mismatch, p95/p99 latency, retries and DLQ volume, time to onboard a new partner.

## Authentication
OAuth2 client credentials, JWT, API keys, or mTLS. Token expiry, key rotation, least privilege, IP allow-list, audit logs.

## Retries (RabbitMQ / Kafka)
- Retry temporary failures with **exponential backoff**, max tries, then **dead-letter queue** + alert.
- Do not retry permanent errors.
- Consumers must be **idempotent**.
- RabbitMQ = broker with queues and DLX. Kafka = log, replay, retry topics.
- Say honestly which one you used.

## API vs queue
| | API | Queue |
|---|---|---|
| Response | Now | Later |
| Coupling | Tight | Loose |
| Spikes | Can overload | Absorbs |
| Complexity | Low | Higher |
- Caller needs the answer now = API. Work can wait or must survive failure = queue.

## AI agents for integrations
Problem (manual calls), change (agent fetches and combines), result (time, steps, errors, adoption). Name risks: accuracy, permissions, cost, human in the loop.

## What to expect in PM interviews
Past work deep-dive, product sense, execution (prioritize, metrics, PRD), technical (APIs, DB, queues, AI), behavioral. Prepare 3 STAR stories: launch, failure, conflict.

## Mistakes to avoid
- Gut-feeling prioritization.
- Custom work without isolation.
- PRD with no edge cases or metrics.
- One metric only.
- Forgetting security.
- Claiming tools you have not used.
