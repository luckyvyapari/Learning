# Engineering Manager Screen: AI Observability, Root-Cause Agents and Full-Stack Fit: Long Guide

Interview date: 2026-08-12. A 25-minute **technical-fit screening** with an engineering manager (who also leads AI operations) at a large company's new technology center. The role: **senior individual contributor** on an **AI-powered observability product** built on open-source tools (a dashboard plugin, a metrics, logs and traces stack, a graph database and a vector store). The interviewer explained the product and its hardest problem (**root-cause analysis across hundreds of services**), which makes this a good **learning guide for AIOps**.

Tags: ai-llm-agents, engineering-leadership, devops-cloud

Quick version for revision: [2026-08-12-engineering-manager-screen-ai-observability-rca-agents-quick.md](../quick/2026-08-12-engineering-manager-screen-ai-observability-rca-agents-quick.md)

How to read this guide: each section has **What it really asks** (easy words), **A strong answer**, and **What the candidate said / what to add**.

---

## Words you need

| Word | Easy meaning |
|---|---|
| **Observability** | Seeing inside a running system with metrics, logs and traces |
| **RCA** | Root-cause analysis: finding the real cause of an incident |
| **AIOps** | Using AI to help run and fix systems |
| **Trace** | The path of one request through many services with timings |
| **Metric** | A number over time (CPU, latency, error rate) |
| **Graph database** | Stores things and their relationships (service A calls service B) |
| **Vector store / pgvector** | Stores embeddings for similarity search; pgvector adds it to Postgres |
| **MCP** | A standard way for AI tools to connect to systems (tickets, docs, code hosting) |
| **Sharding** | Splitting one dataset across servers by a key |
| **Token budget** | How much text you can afford to send to a model |
| **AI governance / gateway** | Rules and a proxy that control how models are used and what data they see |

---

## Part 1: Background and technology fit

### Cross Question 1: "Experience with MongoDB? Sharding and performance?"

**What it really asks:** "Have you run it at scale, and do you understand the concepts?"

**A strong answer:** state **honestly** what you used (document models, indexes) and what you have **not** run in production. Then show the concepts:
- **Sharding** splits data across servers by a **shard key**; choose a key with **high cardinality and even distribution** (avoid monotonically increasing keys that create a hot shard); queries that include the key go to one shard, others **scatter-gather**.
- **Replica sets** give high availability and read scaling.
- Performance: **indexes that match query shape**, projections, avoid unbounded arrays, use `explain()`.

The candidate said he understood sharding in theory and had not used it in production with this database, because he worked in small startups. **Honest, good. Add the shard key rule.**

### Cross Question 2: "Graph databases?"

**A strong answer:** a graph database stores **nodes and relationships**, ideal for **dependency maps** (which service calls which), **impact analysis** and **multi-hop questions** ("what is upstream of this failing service?"). Query language: **Cypher**. The candidate had not used one but said he could build a **basic proof of concept in a day**. **Strong move: name the use case (service dependency graph) so they see you understand why they use it.** Later he guessed it relates to social networks and asked about a document database on a cloud provider (which is MongoDB-compatible): fine, but **learn the one use case before the call**.

---

## Part 2: AI agents experience

### Cross Question 1: "Have you built agents? Why use AI instead of plain scraping?"

**A strong answer (the candidate's open-source civic-data app):**
- **Why AI:** extraction from many different pages (use a **browser-automation skill**), **summaries** of whole profiles, and **ratings** (for example by education) are not rule-based.
- **Architecture:** a command-line job picks records, finds **missing fields**, runs **sub-agents per field** (political background, education, cases), and **validates each result with a Pydantic schema**. Data lives in JSON files (editable by pull request) synced weekly to a hosted database. Back end FastAPI, front end Next.js in one repository. The model layer is **configurable** (local models, Gemini, a search-grounded model).

### Cross Question 2: "Do you monitor token usage?"

**What it really asks:** "Do you think about cost and attribution?"

**A strong answer:** **yes, always**: count tokens **per request, per user, per feature**, set **budgets and alerts**, use **caching**, smaller models for easy steps, and **trim the input**. Tools: provider usage dashboards, a tracing tool (LangSmith is paid; open-source alternatives exist), or your own table with `(user, feature, model, tokens_in, tokens_out, cost, latency)`. The candidate said he had not needed it for a free project, would use an open-source observability tool, and had **heard** of one. **Better:** "I would log usage per call into a table from day one."

The interviewer pressed the same point in the observability context: **"you have many tokens being used: how do you know who is using them and how do you control it?"** Add: **per-team keys, quotas, a gateway that logs and enforces limits.**

---

## Part 3: DevOps expectations

### Cross Question: "Do you have DevOps experience?"

**A strong answer:** the role expects the engineer to **build, test and deploy their own work** (CI/CD with GitHub Actions, **Kubernetes**, cloud). The candidate listed serverless functions, a search service, containers, virtual machines, storage and DNS on one cloud, personal projects on another, GitHub Actions experience, **Kubernetes limited** (a separate team owned it), and said "ready to run end to end". **Add one example pipeline you wrote** (build, test, image, deploy, rollback), and a Kubernetes basics list: pods, deployments, services, ingress, config maps and secrets, probes, resource limits.

---

## Part 4: The product and the hard problem (learn from the interviewer)

### What the product does

- An **internal observability platform built from open-source parts** (a dashboard tool as the UI, **a logs store, a metrics store, a traces store**), shown **in one place** (metrics, logs, traces).
- **An AI layer** on top: when an issue happens, **agents analyse and give an RCA**; the **next stage**: the agent **links to source code through MCP connections** (ticketing, documentation, code hosting), **finds the repository, proposes a fix and opens a pull request**.
- **Metrics and predictions:** a separate ML effort forecasts usage (for example, memory next month).
- **Vector search** with **pgvector** for the AI layer. A **graph database** stores dependencies.
- A **separate AI governance team** and a **gateway** sit between agents and models.

### The hardest problem (in the interviewer's words)

> "The challenge is not development; it is the thought process: **how to find the root cause when hundreds of services interact**. Traces tell you **time spent in each layer** but **not why**. The cause may be an **upstream** service or a **saturated server** (CPU at 100 percent). You must **combine** traces, metrics, logs and dependencies, and you **cannot feed thousands of log lines into a model** (tokens and cost)."

### A strong way to think about it (for your own preparation)

1. **Detect:** alerts from **metrics** (error rate, latency, saturation).
2. **Scope:** use the **dependency graph** to find the **blast radius** and **upstream suspects** of the failing service.
3. **Correlate:** line up **time windows** across services: which metric moved first? A **change event** (a deploy, a config change) just before is a top suspect.
4. **Compress the evidence before the model sees it:** **cluster similar log lines**, keep **top error templates with counts**, pick **a few slow traces**, summarize **metric anomalies** (not raw series). This is the **token and cost optimization** the interviewer meant.
5. **Reason:** an LLM agent proposes **ranked hypotheses with evidence**, asks tools for more data (a query, a trace), and **states confidence**.
6. **Verify and act safely:** read-only by default, **human approval** for actions, the **PR flow** for fixes, **audit logs**, and **evaluation** against past incidents with known causes.
7. **Learn:** store resolved incidents (embeddings) to find **similar past cases**.

**Saturation versus latency (the interviewer's example):** a trace shows a service is slow; **metrics** show its **CPU is saturated**. Only the **combination** points to a capacity cause. **Know this example.**

### Questions the candidate asked (good)

- "Does the RCA link into version control?" (yes, through MCP and the code host).
- "Is this like an error-tracking tool?" (similar goals; here the company **builds its own on open source** instead of buying).
- "What is the roadmap, the team size, how fast do features ship?" (about 10 people, full-stack plus ML plus database experts; time depends on complexity; R&D then prototype, review, then build).
- "Where do product ideas come from? Is there a product manager?" (any engineer can **propose an idea**, review it with the manager and the solution architect, and **take ownership** if it fits the roadmap.)

**This product-fit question was the candidate's strongest theme: wanting to sit between product and engineering. The answer: yes, proposals are welcome.**

---

## Part 5: Logistics

- **Notice and joining date:** the candidate was serving notice and gave a start window. The interviewer asked about **other offers** and **interest level**. **A strong answer** is honest, brief and positive: name the other option only if asked, say what you like about this role (the problem, the ownership).
- **Side projects:** the interviewer asked that outside open-source work **not conflict**. **A strong answer:** "It is non-commercial, outside work hours, and I will disclose and avoid overlap." The candidate explained that AI agents now do most of the coding, so the time cost is small. **Better to also promise no use of company time, data or equipment.**
- **Tools:** the company provides coding assistants.

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| "Graph database: social media?" | Prepare one line on dependency graphs and Cypher |
| Token monitoring: "not yet" | Say you would log per-call usage from day one, with budgets |
| No concrete CI/CD example | Prepare one pipeline you built end to end |
| Kubernetes light | Know pods, deployments, probes, limits, secrets |
| Sharding "in theory" | Add the shard key rules |
| Side-project answer focused on time | Add "no company time, data or equipment, and I disclose it" |

## Common mistakes

- Feeding raw logs to a model.
- Treating traces as proof of cause.
- Giving an AI agent write access to production.
- No evaluation against past incidents.
- A monotonically increasing shard key.
- Not logging token use by user and feature.
- Saying "I have not done it" with no plan to learn.

## Practice questions (cover the answers, say them aloud)

1. Explain RCA and why traces alone are not enough.
2. How would you shrink thousands of log lines before sending them to a model?
3. How does a dependency graph help find a root cause?
4. How do you make an agent safe for fixes (read-only, approvals, audit)?
5. How do you evaluate an RCA agent?
6. How do you attribute and cap token spend across teams?
7. Choose a shard key for this dataset and defend it.
8. Describe a CI/CD pipeline you built.
9. What Kubernetes objects does a small service need?
10. How do you propose a new feature idea to a team?
