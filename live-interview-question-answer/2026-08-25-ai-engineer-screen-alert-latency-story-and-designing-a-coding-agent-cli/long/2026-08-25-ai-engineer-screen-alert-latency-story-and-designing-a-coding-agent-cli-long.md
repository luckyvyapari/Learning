# AI Engineer Screen: An Alert Latency Story and Designing a Coding-Agent CLI: Long Guide

Interview date: 2026-08-25. An 18-minute **first technical screen** with an engineer at an **early-stage startup** (about twelve engineers, a product still being built, every engineer **owns a feature** and talks to customers). The interviewer had read the resume and skipped the introduction. Questions: **a fun or challenging problem**, **tools used**, **solo or lead**, **open-source agent tools**, **have you studied the internals of tools like Postgres, Redis and Elasticsearch**, **which AI coding tools you use and why**, and a design question: **"if you had only a model API, how would you build a coding-agent command-line tool like the ones used today?"** Tool calls, writing code and verifying were the follow-ups.

Tags: ai-llm-agents, caching-queues-search, databases-sql

Quick version for revision: [2026-08-25-ai-engineer-screen-alert-latency-story-and-designing-a-coding-agent-cli-quick.md](../quick/2026-08-25-ai-engineer-screen-alert-latency-story-and-designing-a-coding-agent-cli-quick.md)

How to read this guide: each section has **What it really asks** (easy words), **A strong answer**, and **What the candidate did / what to add**.

---

## Words you need

| Word | Easy meaning |
|---|---|
| **Deterministic** | Plain code with fixed rules, no model involved |
| **TTL** | Time to live: how long a cached value stays valid |
| **Cache pre-warming** | Filling the cache before users ask, with a scheduled job |
| **Agent loop** | Model call, tool call, result, model call, until done |
| **Tool call** | The model asks the program to run a function (read a file, run a command) |
| **Sub-agent** | A helper agent with its own context for one task |
| **Context compaction** | Summarizing old messages to fit the context window |
| **MCP** | A standard way to plug external tools and data into an agent |
| **Sandbox / permission prompt** | Limits and approvals before an agent changes files or runs commands |

---

## Part 1: "A fun or challenging problem from the last couple of years"

### What it really asks

"Show me **how you debug and improve a system step by step**, with **numbers**."

### The candidate's story (restructured)

**Problem:** real-time and **pre-market momentum alerts** for traders. Built **without any AI**, with deterministic code, serverless functions and several microservices (price data from an external API, authentication from another service, a search database).

**Phases and numbers:**

| Step | What changed | Time to load alerts |
|---|---|---|
| **Start** | Services called **one after another**; a call per stock; code written quickly by interns | **30 seconds or more** |
| **Refactor** | Send **all stocks in one request**; improve ingestion and **aggregation queries** | **about 10 seconds** |
| **Cache** | Cache the result with a **15-minute TTL** (alerts refresh every 15 minutes) and a **cron job that pre-populates** the cache so users never hit a cold start; further aggregation tuning | **about 1.5 seconds**, and **under 0.5 seconds** with the cache |

**Scope after:** serves **100+ clients**; extended from one flow to **several**, including **portfolio checks** (which needed the relational database and the authentication service).

**Why this is a strong story:** **measured before and after**, **found the real bottleneck** (sequential calls), **fixed the cheap thing first** (batching), **then added caching with a refresh plan**.

**How to make it stronger:**
- Name **how you measured** (traces, logs, a dashboard).
- Add **cache invalidation and failure behavior**: "if pre-population fails, **serve stale data up to N minutes** and raise an alert."
- Add **the trade-off**: **freshness vs speed** (15-minute data is acceptable for this product).
- Say **what you would do next** (precompute per user, stream updates).

### "Were you solo or leading?"

**A strong answer:** "**Solo at first**: I designed the front end, back end and deployment. **Later I became the lead**, and with the team we extended it and started adding an **agentic explanation layer** (users ask **why** an alert fired)." The candidate said exactly this.

---

## Part 2: "Open-source agent tools? Have you looked into internals?"

### Cross Question: "Have you dug into how tools like Postgres, Redis or Elasticsearch work inside?"

**What it really asks:** "Do you understand **why** your tools behave as they do, not only how to call them?"

**What the candidate said:** only **theory**, because the use case did not need it. **A stronger answer gives two or three concrete internals** you know:

- **Postgres:** **MVCC** (readers do not block writers; old row versions are cleaned by **vacuum**), **write-ahead log** for durability, **B-tree indexes**, the **query planner** (`EXPLAIN`).
- **Redis:** **single-threaded command execution** (fast, no locks, but one slow command blocks all), **in-memory with optional persistence** (snapshots and an append-only file), **eviction policies**, data structures.
- **Elasticsearch:** **inverted index**, **shards and replicas**, **segments** merged in the background, **near-real-time** refresh, **BM25** scoring.

Learn **three facts per tool** and tie each to a **problem you solved** (for example, **TTL and eviction** in your cache; **shards** in your search queries).

---

## Part 3: "Which AI coding tools do you use, and why?"

**A strong answer:** a workflow with **a reason per choice**, not brand names:
- **Planning and specs** with a **strong, slower model** (needs wide context).
- **Implementation** with a **fast model in an AI editor** once the spec and context exist (**front-end work, refactors, small tasks**), and a **strong model for a big chunk of work**.
- **First code review** by an **automated reviewer** on the pull request, then **a human**.
- **Why not use the strongest model for everything?** **Cost and usage limits**, and **speed**: a fast model finishes small edits quickly. **Match model size to task size.**

The candidate gave exactly this. **Add one sentence on quality control:** "**tests run on every change** and **I read every diff**."

---

## Part 4: The design question: "Build a coding-agent CLI from only a model API"

### What it really asks

"Can you **design an agent product**: its loop, tools, safety, memory and verification?"

### What the candidate said

Components: **CLI authentication**, a **CLI framework**, **slash commands** (change model, configuration kept on the user's machine), **sub-agents** orchestrated through a **graph of nodes**, a **main agent** plus sub-agents, **session memory and global memory**, **MCP integration** (issue tracker, notes, source host), **tool calls** by mode (manual, plan, auto edit) with **permission prompts**, and **file-system permission** per directory. A **good feature-level list**, but the interviewer's follow-up ("**what about tool calls, writing the code itself and then verifying?**") needed more depth on **the loop and verification**.

### A strong design (components and flow)

```text
user types a task in the terminal
   |
CLI shell: input, streaming output, slash commands, config, auth, session store
   |
Agent loop (the core):
   1. build the prompt: system rules + project instructions file + conversation + tool list
   2. call the model API (stream the response)
   3. if the model asks for tool calls -> check permission -> run -> return results to the model
   4. repeat until the model says it is done, or a step/cost/time limit is hit
   |
Tools (each with a strict schema):
   read_file, search (grep/glob), edit_file (exact string patch), write_file, run_shell, web_fetch, task (spawn sub-agent), MCP tools
   |
Safety layer:
   permission modes (ask, plan-only/read-only, auto-edit), allow/deny lists per command and path,
   sandboxed working directory, no network by default, secrets never echoed
   |
Context management:
   token budget, trimming big tool outputs, compaction (summarize old turns), memory files (project and user level)
   |
Verification (this is what makes it a coding agent, not a text generator):
   after edits run formatter, linter, type check and tests; feed failures back to the model; limit retries
   show a diff and let the user accept or reject; checkpoints for undo
   |
Sub-agents: separate context for research or review; return a short summary to the main agent
Observability: logs of every call, token and cost counters, replay of a session
```

**Key design points to say aloud:**
1. **The loop is the product.** Everything else supports it.
2. **Edits as precise patches**, not whole-file rewrites, so changes are reviewable and safe.
3. **Permissions by default restrictive**; the user widens them.
4. **Verification closes the loop:** run tests and use the output as the next prompt.
5. **Limits:** max steps, max tokens, timeouts, and **a stop button**.
6. **Context is scarce:** compact, search instead of reading everything, and keep project rules in a file.
7. **Sub-agents** isolate noisy work and protect the main context.
8. **Evaluation:** a set of **sample tasks with known results** run before every release.

**Compared with the candidate's answer:** he covered **UX, memory, sub-agents, MCP and permissions**; the **gap** was the **loop details, edit mechanism and the verify-and-retry cycle**.

---

## Part 5: The candidate's questions and the team's way of working

The interviewer's answer: **the product is not feature-complete**; **each engineer owns a feature end to end**: researches customers or the market, designs, presents to the team, and after release **collects feedback and stays responsible**. About **twelve engineers**. The **hardest current work** is **integrating agents** across the product; an existing **extraction service** (agents reading text from PDFs) is moving to **generating code** for extraction that is **cacheable**, based on a **cloud-provider research paper**.

**Good follow-up questions:**
- "How do you measure extraction quality, and what is the failure mode?"
- "How is generated extraction code reviewed or sandboxed?"
- "What does the next round (one hour) include?"

The candidate's own note: this is a **forward-deployed-style** role and the next round will show how deep it goes.

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| Alert story had phases but little method | Say how you measured and what failure behavior you chose |
| Internals only "theoretical" | Memorize three concrete internals per tool |
| CLI design stayed at the feature level | Draw the loop, tools, permissions, context, verification |
| No evaluation mention | Add a set of sample tasks for regression |
| No stated limits on the agent | Max steps, tokens, time, cost, and a stop |

## Common mistakes

- Caching with no invalidation or refresh plan.
- Claiming speedups with no before and after.
- Whole-file rewrites by an agent.
- No verification step after edits.
- Unlimited loops and costs.
- Reading entire repositories into the context.

## Practice questions (cover the answers, say them aloud)

1. Tell the 30 s to 0.5 s story with the method and the trade-off.
2. What happens to users if cache pre-population fails?
3. Give two concrete internals each for Postgres, Redis and Elasticsearch.
4. Why use different models for planning and for implementing?
5. Draw the agent loop of a coding-agent CLI.
6. Which tools does it need, and how are edits applied?
7. How do you keep it from running unsafe commands?
8. How does it verify its own work?
9. How do you manage a limited context window?
10. How would you evaluate it before every release?
