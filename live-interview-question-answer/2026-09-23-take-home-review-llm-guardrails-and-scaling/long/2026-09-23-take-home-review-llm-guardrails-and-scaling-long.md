# Take-Home Review: LLM at the Edges, Free-Text Rules and 10,000 Users: Long Guide

Interview date: 2026-09-23. A full-stack **take-home review** (about 90 minutes, three interviewers). It is the **first review** of the same kind of wealth-recommendation app that appears in the later walkthrough ([2026-09-25-take-home-walkthrough-portfolio-allocation](../../2026-09-25-take-home-walkthrough-portfolio-allocation/long/2026-09-25-take-home-walkthrough-portfolio-allocation-long.md)). Here the focus is **demo, design choices, free-text rules with an LLM, scaling to 10,000 concurrent users, load testing,** and an **honest gap** in explaining the core algorithm.

Tags: ai-llm-agents, system-design, databases-sql

Quick version for revision: [2026-09-23-take-home-review-llm-guardrails-and-scaling-quick.md](../quick/2026-09-23-take-home-review-llm-guardrails-and-scaling-quick.md)

How to read this guide: every section has **What it really asks** (easy words), **A strong answer** (technical), and **What the candidate said / what to add**.

---

## Format of the round

1. **Demo** of the running app (the interviewers also ran it from the README).
2. **How you built it:** decisions and challenges.
3. **Test with a case from the brief** (a client with high capacity but low tolerance who "sells everything at a 20 percent drop").
4. **Design questions:** free text, scaling, language choice, load testing.
5. **Deep dive:** "how did weights and instruments get chosen?" (the candidate asked for time and was sent away for five minutes to read the code).
6. **Homework:** write a one-page explanation of the allocation logic in **your own words**.

Words you need:

| Word | Easy meaning |
|---|---|
| **Risk capacity** | How much loss a person can afford (money, horizon, income) |
| **Risk tolerance** | How much loss a person can stand emotionally |
| **Final band** | The result after combining capacity and tolerance. The lower of the two wins |
| **Instrument universe** | The allowed list of funds the app picks from |
| **Intent parsing** | Using a small LLM to turn free text into structured fields |
| **Tag / enum** | A fixed label such as `tobacco`, `betting`, `esg_high` stored on each instrument |
| **Cache stampede** | When a popular cache entry expires and thousands of requests hit the database together |
| **P95** | The response time that 95 percent of requests beat |
| **Load test** | Sending many fake users to find where the system breaks |

---

## Part 1: Design choices in the demo

### 1. "Why are questions served from the backend, not hard-coded in the front end?"

**A strong answer (what the candidate said, tidied):** The questionnaire is **versioned data**. Each saved result stores **questionnaire version, scoring version and allocation-policy version**. So you can **reproduce** any past recommendation, compare versions, and find out whether a bad result affects everyone on one version. A front-end constant would lose that history.

### 2. "Where do you use an LLM?"

**A strong answer:** **At the edges only.** The core (score, band, group weights, instrument pick) is **deterministic code**, so the same answers always give the same result. The LLM is used for: reading **free text**, writing the **narrative**, and **guardrails**. Never to decide the weights.

**What the candidate said:** exactly this idea ("LLM on the edges so it does not give a different output for the same answers"). But **no LLM was integrated yet**, and the interviewer found it by testing free text (see Part 2).

### 3. Reading the brief: capacity versus tolerance

Test case from the brief: **high capacity, low tolerance, stable income, 20-year horizon, big emergency fund, would sell everything at a 20 percent drop.**

**Correct reasoning:** the person can afford risk but **will panic**. A portfolio that falls 22 percent is unacceptable to them even if they could survive it. So the **final band is capped by tolerance** (the lower of the two), and the result should be **moderate**, not aggressive. The app gave about **35 percent equity**, which the interviewers called reasonable.

Also: the answer to "Do you understand derivatives and leverage?" is a **sophistication** question. In many regulated markets an advisor **may not sell complex products to a novice**, must **record the conversation** and **justify the suitability** later. It is a **compliance** input, not a risk score.

---

## Part 2: Free text and an LLM

### Cross Question: "A user types: 'No Vanguard funds', 'max 10 percent in semiconductors', 'nothing tobacco or betting'. The current app ignores it. How would you design this?"

**What it really asks:** "Can you use an LLM for soft input while keeping hard rules hard?"

**A strong answer (two-step design):**

1. **Parse intent with a small, fast LLM** into **structured output** (JSON that matches a schema):

```json
{
  "exclude_issuers": ["<issuer name>"],
  "exclude_themes": ["tobacco", "betting"],
  "max_exposure": [{ "sector": "semiconductors", "pct": 10 }],
  "prefer_themes": ["low_carbon"],
  "unparsed": []
}
```

2. **Apply the result in plain code**, never in the model:
   - **Tag every instrument once** (offline, in batch) with a **fixed vocabulary of tags** (`tobacco_free`, `no_betting`, `esg_high`, issuer, sector exposure). A review step or rules check validates the tags.
   - **Exclusion filter:** remove instruments whose tags or issuer match. This is a deterministic query.
   - **Exposure caps:** add them as **constraints** to the allocation step (sector weight at most 10 percent).
3. **Guardrails around the LLM:**
   - Validate output against the **schema**. Unknown fields are dropped.
   - The model can **only restrict** (exclude, cap, lower risk). It can **never loosen** a hard rule or raise risk.
   - **Show the user what was understood** ("We will exclude: X, Y") and let them confirm.
   - **Log** raw text, parsed result and version.
   - Items that cannot be parsed go to `unparsed` and are shown, not silently ignored.
4. **Cheaper fallback:** a keyword and synonym match on the free text (no LLM) for the common cases.

**What the candidate said:** an intent-parsing agent, a fixed **enum of tags** assigned to stocks by an agent, then an exclusion step, and a keyword fallback. That is the right design. Add the **confirm step**, **schema validation**, and **"LLM can only restrict"**.

### Cross Question: "If there was no instrument list file at all, how would the system find funds?"

**What it really asks:** "Do you see that data supply is a real part of the design?"

**A strong answer:** A price API only gives **data for a known ticker**. You still need a **maintained instrument universe**: a database table fed from an **official data source or vendor** (fund lists with type, issuer, fees, size, region, tags), refreshed on a schedule and reviewed. An LLM can **suggest** candidates, but a human or rules must **verify** them, because **an LLM can invent a ticker**. Prices and metrics are then fetched for the known universe.

**What the candidate said:** he needed the list as a base, and suggested an agent to propose tickers. Mention verification.

---

## Part 3: Scale to 10,000 concurrent users

### Cross Question: "Which part breaks first at 10,000 concurrent users?"

**A strong answer (a method, then the answer):**

1. **Draw the request path** and mark the slow or shared parts: browser, API, database, **third-party price API**, optional LLM.
2. **Estimate load.** Say 10,000 concurrent users at one request every 10 seconds is about **1,000 requests per second**. Questionnaire saves are **writes**; recommendations are **reads plus compute**.
3. **Find the first bottleneck:**
   - **Third-party data API** (rate limits, latency, not an official source): the first to break. **Never call it per user request.**
   - **Database connections** (a pool of a few dozen connections used by thousands of requests).
   - **CPU** for the ranking and scoring code, if done per request.
   - **LLM calls**, if added (slow, rate limited, costly).
4. **Fixes:**

| Problem | Fix |
|---|---|
| Per-request vendor calls | **Background job** refreshes prices and metrics (every few minutes or daily), stored in DB and **cache** |
| Vendor outage | Serve **last good snapshot** with an "as of" time. Keep a pre-loaded history |
| Cache expiry at one moment | **Stagger TTLs** (add random jitter), **refresh before expiry**, **single-flight lock** so only one request refetches, serve stale while refreshing |
| Connection exhaustion | Connection **pool** plus a pooler (PgBouncer or the cloud proxy), short transactions |
| Many writes | **Queue** the writes or batch them, indexes only where needed, **read replicas** for reads, primary for writes |
| Pure compute | Cache by **input hash** (same answers give the same result), scale API instances behind a **load balancer** |
| Global users | CDN for static files, region-local read replicas, cache per region |
| Overload | **Rate limit**, backpressure, graceful errors |

**What the candidate said:** the third-party data fetch and **caching** as the first point of failure. He described a **midnight cache expiry**: at 12:00 everyone hits the database at once and connections run out. That is a **cache stampede**, a very good example. He proposed **pre-filling** two months of data, a **cron refresh before TTL expiry**, primary and replica databases, a write-heavy burst needing a write cluster, and a multi-region setup. Add: **jitter, single-flight, stale-while-revalidate, queue for writes, input-hash cache**.

**Correction to note:** "Kubernetes in multi-region" is not the first move. The first moves are caching the vendor data, a pool, and finding the limit by testing.

### Cross Question: "Is Python the right language at this scale? Rust? Node?"

**A strong answer:**
- The work is mostly **waiting on I/O** (database, vendor API). An **async framework** (FastAPI, Node) handles that well. A synchronous worker model needs more processes.
- **Rust** is not needed to start. It is a cost-benefit choice, not a requirement.
- The interviewer's point: **there is no right or wrong language, only "is it right for the money we can spend."** A slower language costs more servers, not a failure. **Measure first.**
- If CPU-heavy scoring becomes the bottleneck, **precompute** or move that function to a faster implementation.

**What the candidate said:** Node over Rust for I/O, FastAPI is async and should cope. He said he had **never done load testing**. That honest answer led to the next lesson.

### Cross Question: "How do you find what your app can handle?"

**A strong answer (the interviewer's recipe, worth memorizing):**
1. Run the app in a **container with fixed limits** (for example 1 vCPU and 1 GB RAM).
2. Use a load tool such as **k6** (open source, scriptable, runs in Docker). Write a script that **mimics real user flows** (get questions, submit answers, request the recommendation).
3. **Ramp up users** and watch **P95 latency, error rate, CPU, memory, DB connections.**
4. Find the point where P95 or errors jump. Say it is **500 users per container**. Then 10,000 users needs about 20 containers plus headroom, **if the database and other shared parts scale too**.
5. Separate the **app tier** and **database tier** and test each. Fix the biggest bottleneck, test again.
6. Remember cost: "you can always throw money at a problem."

---

## Part 4: The core-logic deep dive (the gap)

The interviewers asked twice: **(1) how did the answers become asset-class weights, (2) how were instruments chosen for each weight?**

The candidate was allowed five minutes to read the code, and rebuilt this flow from his own notes:
- Two independent scores (**capacity** and **tolerance**) from the answers, each 0 to 100, cut into **five bands**.
- **Final band = the lower** of the two, then **hard constraints** can cap it further (such as "would sell at a 20 percent fall"). Optional free-text signals can only reduce.
- The final band is **the only thing the allocation step is allowed to see** (a clean boundary between scoring and allocation).
- **Allocation:** a policy table (version 1) gives **group targets** per band (band 1 mostly bonds and cash, band 5 mostly equity), then each group is **split into sleeves**; sleeves too small are **folded** into larger ones.
- **Selection:** eligible instruments, filtered by constraints, candidate list per sleeve, **ranking**, positions enforced, narrative text written, metrics fetched.

**The interviewer's feedback (honest and useful):**
- The app works well and looks like what **large private banks** use. Good quality for a one-night build.
- **The gap is domain depth.** "The heart of the product is how you translate the questionnaire into weights, then weights into funds." That is what to be able to explain.
- No one expects every line memorized, but **you must know the logic and the design**, because AI wrote the code.
- **Homework:** a **one-page note in your own words**: (1) from questionnaire score to allocation, (2) how instruments are chosen, what other methods exist and which was used.

**How to prepare this one-pager (a template):**
1. Inputs and the two scores.
2. Band rule (lower of the two, caps).
3. Policy table (band to group weights), sleeve split, fold rule.
4. Eligibility and constraints.
5. Ranking (metrics, directions, weights).
6. Sizing (min, max, redistribute).
7. Versions saved. Known limits and next steps.

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| Free-text exclusion ignored in the demo | Build at least a simple parse-and-filter, or say clearly it is not built and show the design |
| "No LLM yet" explained late | State up front which parts use AI and which do not |
| Could not explain weights and ranking quickly | Prepare the one-page flow before the review |
| Never load tested | Run k6 once on your own app and quote the numbers |
| Cache stampede found only through a story | Name the pattern and its fixes (jitter, single-flight, stale-while-revalidate) |
| Domain words new (sleeve, ETF) | Learn the product's vocabulary the night before |

## Common mistakes

- LLM in the decision core instead of at the edges.
- Letting model output change hard rules, or raise risk.
- Trusting an LLM to invent tickers.
- Calling a vendor API on every user request.
- One cache expiry time for everyone.
- Scaling by adding technology before measuring.
- Never running a load test, then guessing numbers.
- Averaging capacity and tolerance instead of taking the lower.

## Practice questions (cover the answers, say them aloud)

1. Why store questionnaire, scoring and allocation versions with each result?
2. Where does the LLM belong in a recommendation product, and where not?
3. Capacity is high, tolerance is low. What is the final band and why?
4. Design free-text exclusions ("no tobacco, max 10 percent in one sector").
5. How does the system get an instrument universe in real life?
6. What breaks first at 10,000 concurrent users? Give three fixes.
7. Explain a cache stampede and three fixes.
8. Python, Node or Rust here? What decides it?
9. Describe a load test with k6 step by step.
10. Walk from a questionnaire score to a list of funds in one minute.
