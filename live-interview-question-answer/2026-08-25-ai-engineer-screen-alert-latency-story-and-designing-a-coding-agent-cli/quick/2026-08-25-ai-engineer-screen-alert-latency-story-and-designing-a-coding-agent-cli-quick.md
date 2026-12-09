# AI Engineer Screen: An Alert Latency Story and Designing a Coding-Agent CLI: Quick Guide

Interview date: 2026-08-25. Fast revision. Full explanation and the full design: [2026-08-25-ai-engineer-screen-alert-latency-story-and-designing-a-coding-agent-cli-long.md](../long/2026-08-25-ai-engineer-screen-alert-latency-story-and-designing-a-coding-agent-cli-long.md).

Tags: ai-llm-agents, caching-queues-search, databases-sql

## Main question
"Tell me a challenging problem. Have you studied tool internals? Which AI coding tools and why? If you only had a model API, how would you build a coding-agent CLI?"

**Answer in one line:** **measure, fix the real bottleneck, then cache with a refresh plan; know three internals per tool; match model size to task size; and design the agent as a loop with strict tools, permissions, context control and a verify-and-retry cycle.**

## Latency story in short
30 s (sequential calls) then about 10 s (batch all stocks, aggregation tuning) then 1.5 s, under 0.5 s with a 15-minute TTL cache and a cron pre-warm job.

## Agent CLI in short
Shell, agent loop, tools (read, search, patch edit, shell, MCP, sub-agent), permission modes, context compaction and memory files, verify with tests and lint, limits, logs, evaluation tasks.

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | Biggest bottleneck found? | Sequential per-stock calls. Batch first, then cache |
| 2 | Cache design? | TTL equal to refresh period, cron pre-warm, serve stale on failure, alert |
| 3 | Trade-off? | Freshness against speed. 15-minute data is acceptable |
| 4 | Postgres internals? | MVCC and vacuum, write-ahead log, B-tree, planner |
| 5 | Redis internals? | Single-threaded commands, memory with persistence options, eviction |
| 6 | Elasticsearch internals? | Inverted index, shards, segments, near-real-time refresh, BM25 |
| 7 | Why not the biggest model everywhere? | Cost, limits and speed. Match model to task size |
| 8 | Core of a coding agent? | The loop: prompt, model, tool calls, results, repeat with limits |
| 9 | How does it verify? | Run formatter, linter, type check, tests, feed failures back, cap retries |
| 10 | How is it safe? | Restrictive permissions, allow and deny lists, sandboxed directory, no secrets echoed |

## What went wrong
- Design stayed at the feature level.
- Internals only theoretical.
- No evaluation set mentioned.

## Words in 10 seconds
- **TTL:** cache lifetime.
- **Pre-warming:** fill cache ahead.
- **Agent loop:** model, tool, result, repeat.
- **Compaction:** summarize old turns.
- **Sub-agent:** helper with its own context.

## Say-it-aloud rules
1. Numbers before and after.
2. Cheap fix first.
3. Loop, tools, limits, verification.
4. Patch edits, not rewrites.
5. Small context, big search.
6. Evaluate before release.

## Mistakes to avoid
- Cache without refresh plan.
- No verify step.
- Unlimited loops.
- Whole-file rewrites.
- Reading the whole repository.
