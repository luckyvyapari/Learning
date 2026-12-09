# AI-Native Startup Technical Screen: Agent-Assisted Workflow, What Agents Should Not Do, and Monorepo: Long Guide

Interview date: 2026-09-09. A 19-minute **technical screen** with a senior engineering leader at an **AI-native enterprise software startup** (a platform that is configurable for large customers, with its **own agent platform and orchestration layer**, built in-house because it started before today's frameworks matured). The recording starts mid-conversation (feature gating, monorepo). Topics: **monorepo advantages**, **building an agent harness vs using frameworks**, **how much of your work agents do and what you review**, **what you would not let agents do**, **database and security limits**, **cloud and DevOps exposure**, **what you bring and what role you want**. The interviewer then described the company's stage and plans.

Tags: ai-llm-agents, engineering-practices, devops-cloud

Quick version for revision: [2026-09-09-ai-native-startup-technical-screen-agent-assisted-workflow-limits-and-monorepo-quick.md](../quick/2026-09-09-ai-native-startup-technical-screen-agent-assisted-workflow-limits-and-monorepo-quick.md)

How to read this guide: each section has **What it really asks** (easy words), **A strong answer**, and **What the candidate did / what to add**.

---

## Words you need

| Word | Easy meaning |
|---|---|
| **Feature gating (flag)** | Turning a feature on or off for some users without a new release |
| **Monorepo** | One repository for many apps and shared packages |
| **Agent harness** | The code around a model: loop, tools, memory, limits, logs |
| **Spec-driven development** | Write a clear spec first, then build (or let an agent build) from it |
| **Custom agent / agent instructions file** | A saved set of rules and context an agent reads each time |
| **Human in the loop** | A person reviews or approves before a result takes effect |
| **Least privilege** | Give a tool only the access it needs |
| **MCP** | A standard way to connect an agent to tools and data |

---

## Part 1: Feature gating and monorepo

### Cross Question 1: "What is feature gating?" (the call opens on it)

**A strong answer:** a **flag** checked in code decides **who sees a feature**. Uses: **gradual rollout** (1, 10, 50, 100 percent), **plan-based access** (free vs paid), **kill switch** (turn it off at once), **internal testing**, **A/B tests**. **Care:** remove old flags, test both paths, keep flags out of the hot path of security decisions.

### Cross Question 2: "What is the advantage of a monorepo?"

**A strong answer:**

| Benefit | Meaning |
|---|---|
| **One source of truth** | Shared types, configs and libraries live once |
| **Atomic changes** | One commit changes an API and all its callers |
| **Easy reuse** | A shared component or utility package, no publishing needed |
| **Consistent tooling** | One lint, test and build setup |
| **Easier refactors** | Search and change across the whole product |

**Costs:** growing build and test times (need **task caching and affected-only runs**), **access control** is coarser, **large repository** operations are slower, and it works best with **one main language**.

The candidate said it works well "**if a single language** like JavaScript is used"; he uses it in his own product. **Add the benefits and the cost list.** (See the monorepo tooling guide for build tools.)

---

## Part 2: AI infrastructure and the agent-assisted workflow

### Cross Question 3: "Have you built the agent infrastructure yourself (harness, orchestration), or do you use frameworks?"

**What the candidate said:** he **uses frameworks** (LangChain and LangGraph) because the use case fits them. **A stronger answer** names the **trade-off**: "frameworks gave **speed**; the cost is **less control over state, retries and tracing**. I understand the **parts**: the loop, tool schema, memory, limits and evaluation. I would build a **small custom harness** when the product needs **specific control**, as your team did."

### Cross Question 4: "How much of your work do agents do today? What is your pipeline, and where do you review?"

**What it really asks:** "Do you use agents **with discipline**, or do you just accept output?"

**A strong answer: a pipeline you can describe in stages**

| Stage | What the agent does | What you do |
|---|---|---|
| **Plan** | Brainstorm options, draft the design | Decide; present the high-level and low-level design to the team |
| **Spec** | A **question-asking skill** interviews you until the spec is complete; a second skill **splits the spec into issues** | Review the spec and the issue list |
| **Build** | Implements each issue (an instruction file and custom agents hold the project rules) | Review diffs, run it |
| **Test** | Writes **many unit tests** for utility functions and **end-to-end tests** | Decide what must be covered |
| **Review** | An **automated reviewer** checks every pull request first | A **human review** second |
| **Ship** | A pipeline runs tests and checks on every pull request | Approve and release |

The candidate described exactly this: planning with a chat assistant, specs through two skills ("**grill me**" and "**to issues**"), an instruction file and custom agents, a CI pipeline, **automated review then human review**, **many more tests than before** (so fewer regressions caused by carelessness), and that he writes **under five percent of the code by hand**.

**Improve it with evidence:** "bugs per release fell by X", "review time fell from A to B", and **where agents were wrong** (see below). Under five percent hand-written code is a **striking claim**; be ready to explain **how you keep ownership** (you **design, review and test** everything).

### Cross Question 5: "What would you not let agents do?"

**A strong answer (specific, with the reason and the control):**

| Area | Why the risk | How to allow it safely |
|---|---|---|
| **Security-sensitive code** (authentication, secrets, service-to-service trust) | Subtle flaws, confident mistakes | Human design and review, security tests, scanners, never paste secrets |
| **Database changes and production data** | Irreversible damage | Agent drafts migrations, **human applies**; **read-only** replicas for exploration; **no production write access** |
| **Cross-service design** | Needs wide context and trade-offs | Human design; agent implements one service at a time |
| **Releases and infrastructure** | Large blast radius | Agents propose; **pipeline with approvals** applies |

The candidate said **security, service-to-service communication, cross-functional work and the database** (they did not connect agents to the database through a tool). **Sound, and the right instinct.** **Add the principle:** "**Agents can draft anything. They can only act with narrow, reviewed permissions.**"

---

## Part 3: Cloud and DevOps exposure

"Have you managed clusters, instances, Docker, Kubernetes, AWS?" The candidate said **AWS and GCP both**, started as the **only engineer in his first job** (creating servers), **not a DevOps specialist** but able to figure things out. **A strong answer** names **specific things**: "I set up **container deployments**, **a load balancer**, **a managed database**, **secrets**, **a pipeline**, and **dashboards and alerts**; I have used **Docker**; I have **not run Kubernetes in production**." Honest scope plus concrete items beats a general claim.

---

## Part 4: What you bring, and the role you want

### Cross Question 6: "What do you bring, why a startup, and what role do you see?"

**A strong answer:**
- **What you bring:** "**End-to-end ownership**: from idea to design, back end, database, deployment and testing. I have run the product thinking, the interface, the engineering and the release."
- **Why a startup:** "**Small teams let me join many pieces into one picture.**"
- **Role:** the candidate wants to **zoom out**: **the intersection of product and technology**, because coding is changing: "**smaller problems are now solved by agents; the bigger picture is where humans add value**". He named a **forward-deployed style** role (an engineer close to customers). **Keep this positive and specific**; avoid "the excitement of problem solving is gone", which can sound like **boredom with engineering**. Say instead: "agents handle routine work, which **frees me for design, customer problems and reliability**."

### Questions the candidate asked and what he learned

He asked about the company's status and plans. The interviewer explained: **paying large enterprise customers**, a **configurable platform** (not customized per customer, but **configurable and scalable**), a **custom-built AI architecture** and **in-house orchestration** because they started early, a deliberate **balance between building in-house and using frontier models**, a **10-person engineering team expanding to about 25**, and **senior product engineers and AI engineers** in two regions who also **talk to customers**.

**Lessons from that answer (design thinking you can reuse):**
1. **Configurable, not custom:** build settings, rules and workflows that customers change themselves, so one codebase serves all.
2. **Build vs buy for AI:** build in-house only what is a **core advantage**; use frontier models for the rest.
3. **Enterprise reality:** long sales cycles, support load, scale and security reviews.

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| Monorepo answer short | Benefits and costs list |
| "Framework only" | Name the trade-off and when you would build a harness |
| "Under 5 percent hand-written" | Back it with results and your review controls |
| "Excitement of problem solving is gone" | Reframe as freed time for design and customers |
| DevOps claim general | List what you built and what you have not |
| Few questions beyond company status | Ask how they evaluate agent quality and what breaks in production |

## Common mistakes

- Saying agents do everything with no review.
- Saying agents are never allowed near the database, with no reasoning.
- Giving an agent production write access.
- Letting agents design across services with no human owner.
- Feature flags that are never removed.
- A monorepo with no build caching.

## Practice questions (cover the answers, say them aloud)

1. What is feature gating, and how would you roll out to 10 percent of users?
2. List three benefits and three costs of a monorepo.
3. Framework or custom agent harness: how do you decide?
4. Describe your plan, spec, build, test, review and ship pipeline with an agent.
5. What would you not let an agent do, and how would you allow it safely?
6. How do you keep ownership when agents write most of the code?
7. What have you built in cloud infrastructure and what have you not?
8. Configurable vs customized: what is the difference and why does it matter?
9. What should a startup build in-house in AI, and what should it buy?
10. What do you want your role to look like in two years, in positive terms?
