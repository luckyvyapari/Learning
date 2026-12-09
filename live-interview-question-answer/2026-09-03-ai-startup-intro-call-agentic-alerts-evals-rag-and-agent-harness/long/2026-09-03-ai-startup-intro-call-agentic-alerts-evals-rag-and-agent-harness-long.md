# AI Startup Intro Call: Agentic Alerts, Evals, RAG, Memory and the Agent Harness: Long Guide

Interview date: 2026-09-03. A 25-minute **first call** with the head of engineering and product at an **AI startup** (pre-Series A, about two to three years old, enterprise customers, a core team in one city and a founder abroad). The call set expectations for **three or four rounds**: this intro, a **longer technical round in person** (a design discussion, no coding task), a **founder culture round**, and sometimes an **offline assignment**. Then the interviewer asked about **the deepest project**, **whether the "agentic" system was truly agentic**, **exposure to a full agent stack (harness, memory, orchestration)**, **core strength**, and **why change**. Compensation, notice period and location talk are left out of this guide on purpose.

Tags: ai-llm-agents, system-design

Quick version for revision: [2026-09-03-ai-startup-intro-call-agentic-alerts-evals-rag-and-agent-harness-quick.md](../quick/2026-09-03-ai-startup-intro-call-agentic-alerts-evals-rag-and-agent-harness-quick.md)

How to read this guide: each section has **What it really asks** (easy words), **A strong answer**, and **What the candidate did / what to add**.

---

## Words you need

| Word | Easy meaning |
|---|---|
| **Agent** | A loop where a model chooses tools and actions toward a goal |
| **Agent harness** | The code around the model: the loop, tools, memory, limits, logging |
| **Orchestration** | Deciding which agent or step runs next, and passing state |
| **Short-term memory** | What the agent keeps during one session |
| **Long-term memory** | Facts kept across sessions (preferences, history) |
| **RAG** | Retrieve relevant documents first, then let the model answer from them |
| **Eval** | A repeatable test that scores model output |
| **Sandbox** | An isolated environment where an agent runs, with limited access |
| **Citation** | A link from each claim to the source it came from |

---

## Part 1: Opening

### Cross Question 1: "Tell me your background and your most important work."

**What it really asks:** "Can you tell a story with scope, numbers and a result?"

**A strong answer (about 90 seconds):** one line on who you are, then **one story**: *problem, constraint, what you decided, result*.

**What the candidate said:** eight years of coding, a self-taught start, first job as the **only engineer** (zero to about five thousand users), then a full-stack role, and now a **lead engineer** managing three engineers at a **sentiment analysis company** for US stock traders: from zero customers to **more than a hundred clients**, with about **four to five hundred daily users**. Good facts. **Tip:** end the intro by naming the one project you want to be asked about.

### Cross Question 2: "Go deeper: architecture, technologies, complexity, your focus."

**A strong answer (the alerting story, structured):**
1. **Problem:** alerts for **30 stocks** worked in beta but **took over 10 seconds**, and the product had to scale to **100 stocks**. A user waiting ten seconds is the same as no product.
2. **Causes:** many services calling each other, third-party **price APIs**, and **hot stocks** (news, controversy) producing spikes of data.
3. **Fixes:**
   - **Optimize the search database** (query shape, indexes, aggregations).
   - **Add a cache layer** (Redis) for repeated reads.
   - **Python serverless functions** for the compute steps, plus third-party price data.
   - **Refactor** the flow so independent calls run in **parallel**.
4. **Edge cases and trust:** the alert **drives an investor's money decision**, so wrong results destroy trust.
5. **Next step:** an **explanation layer**: each alert says **why**, with **citations**, and the user can **ask follow-up questions** to a chat assistant ("why Apple and not Amazon?").
6. **Result:** say a number (latency from over 10 s to under X s).

The candidate gave the story well but **did not state the final latency or the cache hit rate**. **Always close with the number.**

---

## Part 2: "Is it truly agentic?"

### What it really asks

"Do you use the word **agentic** correctly? Do you know the difference between a **wrapper** and an **agent system**?"

### A strong answer

Be **honest and precise**:

| Level | What it does |
|---|---|
| **Prompt wrapper** | One model call with context pasted in |
| **Workflow / pipeline** | Fixed steps: retrieve, rank, call the model, format |
| **Agent** | The model **chooses tools and next steps** in a loop until a goal is met, with memory and limits |

Say: "It is a **model with orchestration** (a framework such as LangChain), **tool calls** to our data, and **citations**. It is closer to a **guided workflow** than a free agent, and I chose that on purpose, because **a financial answer must be traceable**."

**What the candidate said:** "It is an LLM only, with LangChain behind it." Then he explained the **comparison answer**: user asks about one stock, and the assistant compares it with other strong-buy stocks using about **20,000 data points**, then shows citations for the reasons. **Good.** The interviewer's remark ("it is more of a bot wrapped around a foundation model") was fair. **Own the tradeoff** instead of defending the word.

---

## Part 3: "Have you built a full agent ecosystem?"

### What it really asks

"Do you understand the **parts around the model**: harness, memory, orchestration, deployment and isolation?"

### A strong answer: the parts of a harness

```text
user request
   -> orchestrator (decides which agent or step runs next)
   -> agent loop: model call -> tool call -> result -> model call ... until done or limit
        tools: search, database queries, calculators, APIs (typed, validated, permissioned)
        memory: short-term (this session) + long-term (user facts, past runs)
        guards: max steps, time and cost budget, output validation, human approval for risky actions
   -> state store (so a run can pause, resume, retry)
   -> observability: traces of every step, token cost, latency, failures
   -> evals: test sets that run before each release
deployment: each agent run in an isolated sandbox (container), with scoped credentials
```

Key design points:
- **Tools** have a strict schema and **least privilege**.
- **Memory:** a vector store for retrieval, a database for facts; **decide what to forget**.
- **Failure handling:** retries with a cap, fallbacks, and a **safe "I do not know"**.
- **Isolation:** per-run sandboxes, limits on network and files, **no shared secrets**.
- **Frameworks:** LangChain and LangGraph give structure; know **what they hide** (state, retries, tracing).

### What the candidate said

- **Evals are in place:** an evaluation framework compares **models for cost and quality**, and the team **moves between models** on the results. A strong point.
- **Memory:** a vector database for **short-term memory** only; **no long-term user memory** and no personalization yet.
- **RAG:** "I am yet to learn it", though he sees it as a **big trust upgrade**.
- **Agents from scratch:** built with frameworks (LangChain, LangGraph), not from scratch.
- **Why:** a **very lean team** (four people) with no product manager, so he also acted as the product manager: user interviews and client meetings.

**How to improve this answer:** do not say "yet to learn" without a **plan**. Say: "I have not built a retrieval pipeline in production. I know the shape: chunk, embed, store, retrieve, rerank, cite. I would start with our alert reasons as the first corpus and measure answer faithfulness." And **build a small harness at home** (a loop with two tools, memory and a step limit) so you can say "I built one".

---

## Part 4: Strength, motivation and fit

### Cross Question: "Backend-heavy or front-end-heavy?"

**A strong answer:** "**Full-stack by choice.** My strength is **going from user problem to shipped feature**: the user experience, the architecture and the delivery speed. In a startup **speed decides survival**, so I like **end-to-end ownership**." The candidate answered this way. **Add one example where owning both sides saved time.**

### Cross Question: "Why are you looking for a change?"

**What it really asks:** "Will you leave us for the same reasons?"

**A strong answer (positive framing):**
- **Pull, not push:** "I want **AI-native product work** and a team that moves at the pace of the field."
- **Growth:** "After three years I know the product well; I want a **new learning curve**."
- **Role shape:** "I want to stay a **hands-on engineer at a lead level**, not drift away from code."
- **Never blame** the current employer.

The candidate said: he joined **before the AI tools era**, wants to work with **agent-driven development** at the team level, felt growth had slowed, and wants to stay **close to code**. **Keep the "pace" comment neutral** and tie it to the new role.

### The interviewer's heads-up about the role

The company has its **own AI architecture** (its own agent system, harness and knowledge store), a **Python and Django** back end, and **even product engineers must work on AI**. The question "**your interest in learning AI**" is really: "Will you pick up the core stack?" The candidate answered yes ("AI plus full stack rather than only full stack"). **Add an example of something you learned quickly.**

---

## Part 5: What the next round looks like

The interviewer described it: **a face-to-face design session**. They give you **a use case**, you **whiteboard and write pseudo-code**, and they discuss it. **No coding assignment**, because "an agent can write the code; what matters is **first-principles thinking** and **the right design**, plus reviewing and changing the code".

**How to prepare:**
1. Practice **one design a day** aloud: requirements, data, flow, failure modes, trade-offs.
2. Practice the **agent-system designs**: a support agent, a research agent, an alert-explanation agent. Always include **tools, memory, limits, evals and observability**.
3. **Write pseudo-code**, not full code. Name **what you would test**.
4. Prepare **two stories** where you changed a design after finding a flaw.

**Questions the candidate could ask:** "What does a good first 90 days look like?", "How do you evaluate agent quality today?", "What breaks most often in production?".

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| "It is an LLM only" | Use the three levels: wrapper, workflow, agent. Own the trade-off |
| No final numbers for the alert project | Close each story with a measured result |
| "Yet to learn RAG" | State the shape of a RAG pipeline and a plan |
| No from-scratch agent | Build a small harness at home and mention it |
| Change reason mentioned pace and management | Pull-based, positive reasons only |
| Long answers | Aim for 90 seconds, then stop |

## Common mistakes

- Calling a one-call wrapper an agent.
- No limits on an agent loop (cost and loops run away).
- Memory with no rule for what to forget.
- No citations on financial claims.
- Agents with broad credentials.
- Shipping with no evaluation set.

## Practice questions (cover the answers, say them aloud)

1. Wrapper, workflow or agent: how do you tell?
2. Design an agent harness. What are the parts?
3. How do you give an agent short-term and long-term memory?
4. How do you keep an agent from running forever or spending too much?
5. How do you sandbox agent runs?
6. How do you evaluate an agent before each release?
7. When do you use RAG, and what are its steps?
8. Tell the alerting story in 90 seconds with a number.
9. Why change jobs, in two positive sentences?
10. What would you ask the interviewer about their agent stack?
