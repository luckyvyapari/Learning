# AI Engineer Screen (Hinglish): Alert Latency Story aur Coding-Agent CLI Design: Quick Guide

Interview date: 2026-08-25. Tez revision. Poori explanation aur poora design: [hinglish long](../long/2026-08-25-ai-engineer-screen-alert-latency-story-and-designing-a-coding-agent-cli-hinglish-long.md) | English: [quick](../../2026-08-25-ai-engineer-screen-alert-latency-story-and-designing-a-coding-agent-cli/quick/2026-08-25-ai-engineer-screen-alert-latency-story-and-designing-a-coding-agent-cli-quick.md)

Tags: ai-llm-agents, caching-queues-search, databases-sql

## Main question
"Ek challenging problem batao. Kya tools ke internals padhe hain? Kaun se AI coding tools aur kyun? Agar sirf model API ho to coding-agent CLI kaise banaoge?"

**Ek line mein jawab:** **naapo, asli bottleneck fix karo, phir refresh plan ke saath cache karo; har tool ke teen internals jaano; model ka size task ke size se match karo; aur agent ko loop ki tarah design karo jisme strict tools, permissions, context control aur verify-and-retry cycle ho.**

## Latency story chhote mein
30 s (sequential calls) phir lagbhag 10 s (saare stocks batch, aggregation tuning) phir 1.5 s, 15-minute TTL cache aur cron pre-warm job ke saath 0.5 s se kam.

## Agent CLI chhote mein
Shell, agent loop, tools (read, search, patch edit, shell, MCP, sub-agent), permission modes, context compaction aur memory files, tests aur lint se verify, limits, logs, evaluation tasks.

## Cross questions, point to point

| # | Sawal | Chhota jawab |
|---|---|---|
| 1 | Sabse bada bottleneck? | Har stock ke sequential calls. Pehle batch, phir cache |
| 2 | Cache design? | TTL refresh period ke barabar, cron pre-warm, failure par stale serve, alert |
| 3 | Trade-off? | Freshness ke khilaf speed. 15-minute data theek hai |
| 4 | Postgres internals? | MVCC aur vacuum, write-ahead log, B-tree, planner |
| 5 | Redis internals? | Single-threaded commands, persistence options ke saath memory, eviction |
| 6 | Elasticsearch internals? | Inverted index, shards, segments, near-real-time refresh, BM25 |
| 7 | Sabhi jagah sabse bada model kyun nahi? | Cost, limits aur speed. Model ko task se match karo |
| 8 | Coding agent ka core? | Loop: prompt, model, tool calls, results, limits ke saath repeat |
| 9 | Verify kaise karta hai? | Formatter, linter, type check, tests chalao, failures wapas feed karo, retries cap |
| 10 | Safe kaise? | Restrictive permissions, allow aur deny lists, sandboxed directory, secrets echo nahi |

## Kya galat gaya
- Design feature level par raha.
- Internals sirf theoretical.
- Evaluation set ka zikr nahi.

## 10 second mein words
- **TTL:** cache ki umr.
- **Pre-warming:** cache pehle se bharna.
- **Agent loop:** model, tool, result, repeat.
- **Compaction:** purane turns ki summary.
- **Sub-agent:** apne context wala helper.

## Zor se bolne ke rules
1. Pehle aur baad ke numbers.
2. Pehle sasta fix.
3. Loop, tools, limits, verification.
4. Patch edits, rewrites nahi.
5. Chhota context, bada search.
6. Release se pehle evaluate.

## Mistakes jo avoid karni hain
- Refresh plan ke bina cache.
- Verify step nahi.
- Bina limit ke loops.
- Poori-file rewrites.
- Poora repository padhna.
