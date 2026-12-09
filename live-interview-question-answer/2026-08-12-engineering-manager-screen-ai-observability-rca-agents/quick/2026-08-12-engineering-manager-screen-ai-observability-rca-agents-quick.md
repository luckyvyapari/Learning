# Engineering Manager Screen: AI Observability, Root-Cause Agents and Full-Stack Fit: Quick Guide

Interview date: 2026-08-12. Fast revision. Full explanation: [2026-08-12-engineering-manager-screen-ai-observability-rca-agents-long.md](../long/2026-08-12-engineering-manager-screen-ai-observability-rca-agents-long.md).

Tags: ai-llm-agents, engineering-leadership, devops-cloud

## Main question
"Can you build an AI layer on an observability platform: root-cause analysis across hundreds of services, within token and cost limits?"

**Answer in one line:** **detect with metrics, scope with the dependency graph, correlate across time and changes, compress evidence before the model sees it, rank hypotheses with confidence, and act only with approval and audit.**

## RCA pipeline in short
1. Alert from metrics. 2. Blast radius and upstream suspects from the graph. 3. Correlate time windows and recent deploys. 4. Cluster logs, pick slow traces, summarize anomalies. 5. LLM ranks hypotheses with evidence. 6. Human approval, PR flow, audit. 7. Store resolved incidents for similar-case search.

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | MongoDB sharding? | Split by shard key. High cardinality, even spread, no ever-increasing key. Scatter-gather without key |
| 2 | Graph database? | Nodes and relationships. Dependency map, impact analysis, Cypher |
| 3 | Why AI over scraping? | Varied pages, summaries, ratings are not rule-based. Validate with Pydantic |
| 4 | Token monitoring? | Log per call (user, feature, model, tokens, cost). Budgets, alerts, caching, smaller models |
| 5 | Control token spend across teams? | Per-team keys, quotas, a gateway that logs and enforces |
| 6 | DevOps? | Own CI/CD, Kubernetes, cloud. Give one pipeline example |
| 7 | Why not just traces? | Traces show time per layer, not why. Combine with metrics (saturation), logs, changes |
| 8 | Too many logs for a model? | Cluster templates with counts, top errors, few slow traces, anomaly summaries |
| 9 | Safe agent fixes? | Read-only default, human approval, PR flow, audit, evaluation on past incidents |
| 10 | Where do ideas come from? | Anyone proposes, reviews with manager and architect, owns it if aligned |

## What went wrong
- Graph database linked to social media only.
- Token monitoring "not yet".
- Kubernetes light, no pipeline example.
- Sharding only in theory.

## Words in 10 seconds
- **RCA:** find the real cause.
- **Trace:** one request across services.
- **Blast radius:** what a failure can affect.
- **pgvector:** vector search inside Postgres.
- **MCP:** standard connector for AI tools.

## Say-it-aloud rules
1. Combine signals, never trust one.
2. Compress before the model.
3. Agent actions need approval.
4. Log tokens from day one.
5. Name the use case for each database.
6. Say what you have not done and how you would learn.

## Mistakes to avoid
- Raw logs into a model.
- Trace equals cause.
- Write access for agents.
- No evaluation set.
- Hot shard key.
