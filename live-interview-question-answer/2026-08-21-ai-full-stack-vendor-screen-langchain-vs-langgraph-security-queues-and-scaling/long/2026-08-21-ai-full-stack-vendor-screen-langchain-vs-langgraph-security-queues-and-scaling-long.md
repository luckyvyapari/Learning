# AI Full-Stack Vendor Screen: LangChain vs LangGraph, Security, Queues and Scaling: Long Guide

Interview date: 2026-08-21. An 18-minute **screening call** for an **AI full-stack** role, run by a recruiter and a technical interviewer for a staffing-style client (cameras were off). The interviewer asked about **AI use cases**, said the first one **"looks very basic"**, asked for **anything large scale**, then moved through **Python skill, NumPy and Keras, LangChain vs LangGraph (and why one over the other), security, event streaming, horizontal and vertical scaling, UI frameworks and a monorepo**. The result was "we will submit your profile".

Tags: ai-llm-agents, security-auth, system-design, caching-queues-search

Quick version for revision: [2026-08-21-ai-full-stack-vendor-screen-langchain-vs-langgraph-security-queues-and-scaling-quick.md](../quick/2026-08-21-ai-full-stack-vendor-screen-langchain-vs-langgraph-security-queues-and-scaling-quick.md)

How to read this guide: each section has **What it really asks** (easy words), **A strong answer**, and **What the candidate did / what to add**.

---

## Words you need

| Word | Easy meaning |
|---|---|
| **Agent** | A model that chooses tools and steps in a loop |
| **LangChain** | A toolkit for chaining model calls, tools and retrievers |
| **LangGraph** | A library to model an agent as a graph of nodes and edges with state |
| **Conditional edge** | A rule that picks the next node from the current state |
| **OWASP** | A list of the most common web security risks |
| **Prompt injection** | Text that tricks a model into ignoring its instructions |
| **Event streaming** | Passing events through a log or queue (for example Kafka) |
| **Horizontal / vertical scaling** | More machines / a bigger machine |
| **Monorepo** | One repository with many apps and shared packages |

---

## Part 1: Opening questions

### Cross Question 1: "What AI use cases have you done?" ("That looks very basic.")

**What it really asks:** "Is there **depth, scale and your own judgement**, or only calls to a model?"

**A strong answer:** do not argue about "basic". **Add depth in three parts: design, scale, evidence.**

The candidate described:
1. **Agents inside an alerting system** that write better alert reasoning from the data passed in (built with LangChain).
2. A **document summarization system** with **one orchestrator and several agents**: one detects **language and intent**, another scores **source value** (a post by an anonymous user is worth less than an article by an established publisher). Documents are **pulled in pages from a search database, ranked, summarized high-value first, assembled into an HTML report, and emailed**. It is a **looping job**, so it takes time.

**How to make it sound like engineering, not a demo:**
- **Scale:** "up to **20,000 documents** per run; **pages of N**; an **async job** with a queue and retries."
- **Quality:** "an **evaluation set** of N documents, a **faithfulness check**, and **cost per report**."
- **Judgement:** "**ranking by source value** reduced the tokens spent on low-value text by X percent."
- **Impact:** "**100+ clients** use it daily."

### Cross Question 2: "What have you done at very large scale? What is the input and output?"

The interviewer's point: "Summaries of documents can be done by pasting into any chatbot. **What do you add?**" **A strong answer:** the system adds **automation, scale, ranking, freshness, delivery and governance**: **scheduled** runs, **our own data** (not the open web), **source weighting**, **a consistent format**, **delivery by email**, **audit trail**. Say it with **numbers** (volume per day, latency, cost).

---

## Part 2: Python and libraries

### "Python proficiency out of five? NumPy? Keras?"

**A strong answer:** rate honestly (the candidate said **four**), name **what you used** (pandas and NumPy for data work), and for **Keras**: "I have **not used it**; I work on the **application and agent side**, not model training. I know it is a **high-level neural network API**, and I can pick it up if needed." **Do not bluff** a library you have not used. Interviewers often ask the next detail.

---

## Part 3: LangChain vs LangGraph

### What it really asks

"Do you **choose tools by the shape of the problem**?"

### A strong answer

| | LangChain | LangGraph |
|---|---|---|
| Shape | **Chains**: a mostly linear flow of steps | **Graph**: nodes (steps or agents) and edges, with **shared state** |
| Control flow | Simple branching | **Conditional edges, loops, retries, parallel branches** |
| State | Passed along the chain | **Explicit state object**, checkpointing, pause and resume |
| Best for | Retrieval plus prompt plus parse, simple tools | **Multi-step agents**, human-in-the-loop, long-running workflows |
| Cost | Low overhead | More design effort, better control |

**Rule:** use the **simplest tool that fits**. Linear and predictable: a chain (or plain code). **Branching, loops, retries or approvals**: a graph.

### What the candidate said (after being pushed twice)

"LangChain for **linear** flows: pull data, validate, run sub-agents. **LangGraph in one place**: in alerting, **if an alert does not need pricing, the pricing node is skipped**: a **conditional workflow**." **That is the right answer.** The first reply ("each node has its own reasoning capability") was weak; the second, with the **concrete conditional-skip example**, was strong. **Lead with the example.**

---

## Part 4: Security

### Cross Question: "How do you handle security issues in your project?"

**What the interviewer said:** the candidate's first answer (**rate limiting, an API gateway, a private network**) is **protection against overload**, **not full security**.

**A strong answer (layers):**

| Layer | Controls |
|---|---|
| **Identity** | Authentication (sessions or **JWT** with short expiry), **authorization per resource** (can this user see this record?), **multi-factor** for admins |
| **Input** | **Validation** of every field, parameterized queries (**SQL injection**), output encoding (**XSS**), **CSRF** protection, file upload checks |
| **Transport and data** | **TLS** everywhere, **encryption at rest**, **secrets in a manager** (not in code), least-privilege database users |
| **Network** | Private subnets, security groups, **WAF**, **rate limits** and quotas per client |
| **Dependencies** | Scanning, pinned versions, regular updates |
| **AI-specific** | **Prompt injection** defense (treat retrieved text as data, never as instructions), **tool permissions** (least privilege, allow-lists), **output validation**, **no secrets in prompts**, **PII redaction**, logging with care |
| **Monitoring** | Audit logs, alerts on unusual access, dashboards |

The candidate then added **authentication, authorization, OWASP mitigation, SQL-injection checks, schema validation, JWT and observability dashboards**. **Good second answer.** In the first minute, **lead with identity and input handling**, then mention rate limits as availability protection.

---

## Part 5: Streaming, scaling and the front end

### Cross Question: "Which event streaming tools have you worked with?"

The interviewer meant **Kafka**-style event streaming. The candidate first thought of **web sockets** and **Node streams**, then answered with a **job queue (BullMQ)** because "the scale is not that big". **Better:** "I have used **a job queue on Redis** for background work. For event streaming I know the **Kafka model**: topics, partitions, consumer groups, offsets and replay. I would choose it when we need **replay, many consumers and high throughput**." (Give the model even when you have not run it in production.)

### Cross Question: "How do you scale horizontally and vertically?"

**A strong answer:**
- **Vertical:** a bigger machine: quick, limited, a single point of failure.
- **Horizontal:** **stateless** services behind a **load balancer**, **autoscaling** on CPU, memory or queue depth; **state moved out** (database, cache, object storage); **database** read replicas, indexes, partitioning.
- The candidate: **Docker Swarm** now, **Kubernetes** when scale needs autoscaling. **Fine**; add **what you would scale on** (queue depth, latency) and **where the bottleneck sits** (database first).

### Cross Question: "UI frameworks and a good example?"

React and Next.js, a component library, a utility CSS framework, a headless component library. Example: the main product with **charts** and a **monorepo** with a **shared component package**, managed by a monorepo build tool. **Good:** mention **design tokens**, **accessibility** and **performance** in one sentence each.

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| "Looks very basic" | Add scale, quality evidence and judgement, not a defense |
| LangChain vs LangGraph first answer vague | Lead with the conditional-skip example |
| Security answer started with rate limits | Lead with identity, input and data; rate limits are availability |
| Streaming mixed up with web sockets | Learn Kafka's model in five lines |
| Unknown library | Say "not used", then what it is |
| Long, slow call with cameras off | Prepare a two-minute, clear script for each project |

## Common mistakes

- Calling a one-prompt feature an agent system.
- Using a graph framework for a linear flow.
- Security answers that stop at rate limiting.
- No distinction between prompt text and instructions.
- Secrets in prompts or code.
- Scaling by adding machines before finding the bottleneck.

## Practice questions (cover the answers, say them aloud)

1. Describe your most significant AI feature in terms of design, scale and evidence.
2. What does your system add over pasting text into a chatbot?
3. LangChain or LangGraph: how do you choose?
4. Show a case that needs conditional edges.
5. List the security layers for an AI web app.
6. How do you defend against prompt injection?
7. What is a consumer group in Kafka?
8. Horizontal vs vertical scaling: when each?
9. What do you scale on, and what breaks first?
10. How does a monorepo help a shared component library?
