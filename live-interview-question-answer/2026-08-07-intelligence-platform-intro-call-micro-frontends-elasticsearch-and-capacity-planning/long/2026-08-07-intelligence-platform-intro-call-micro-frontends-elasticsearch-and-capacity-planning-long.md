# Intelligence Platform Intro Call: Micro-Frontends, Elasticsearch and Capacity Planning: Long Guide

Interview date: 2026-08-07. A 25-minute **first call** with a senior engineer at a **consumer-intelligence platform** (it collects public data from social media, video and the web, analyzes it with models, and organizes it for large consumer brands). The interviewer wanted to know **the problems the candidate had solved**, then asked **what a micro-frontend is**, **how the candidate's main platform works**, **why switch**, and **Elasticsearch in depth** (exact vs fuzzy search, custom embeddings, alternatives). The candidate's own question about "the challenge in six months" got a **very good capacity-planning answer** from the interviewer, which this guide turns into a worked example.

Tags: system-design, react-nextjs-frontend, caching-queues-search

Quick version for revision: [2026-08-07-intelligence-platform-intro-call-micro-frontends-elasticsearch-and-capacity-planning-quick.md](../quick/2026-08-07-intelligence-platform-intro-call-micro-frontends-elasticsearch-and-capacity-planning-quick.md)

How to read this guide: each section has **What it really asks** (easy words), **A strong answer**, and **What the candidate did / what to add**.

---

## Words you need

| Word | Easy meaning |
|---|---|
| **Micro-frontend** | A web app built from independently built and deployed front-end pieces |
| **Module federation** | A build feature that loads parts of other apps at runtime |
| **Inverted index** | A map from each word to the documents that contain it |
| **BM25** | A standard keyword relevance score |
| **Fuzzy search** | Matching words with small spelling differences |
| **Dense vector / kNN** | Search by meaning using embeddings |
| **Hybrid search** | Keyword score plus vector score together |
| **Contextual relevance** | Is this result about the thing I meant, or only the same word? |
| **Capacity planning** | Working out the machines needed for an expected load |

---

## Part 1: "What problems have you solved?"

### What it really asks

"Can you describe a **problem statement** clearly, not just a technology list?"

### A strong answer (problem, cause, decision, result)

**Example from the candidate's earlier job (a B2B2C returns product):**
- **Problem:** each business client wanted **changes** (theme, flows). Product managers joined calls and **hand-edited** things. There were **multiple repositories** and code scattered everywhere. End customers also used the app for returns.
- **Decision:** a **micro-frontend** architecture and a **shared component library**, so each client's screens are **assembled at runtime** from shared parts.
- **Result:** state a number (client onboarding from days to hours).

**Example from the current job:** the **alerting system**: services pull data, a model step creates alerts, and users see them **every 15 minutes** on the dashboard and by **email**. Built end to end: UI design, front end, **serverless functions**, a Node microservice for market data, a FastAPI service, **cron jobs**, and a plan to add **Kafka**.

**Tip:** the interviewer pushed with "**what is the problem statement over there?**" Have the problem in **one sentence** before you describe the solution.

---

## Part 2: "What is a micro-frontend?"

### What it really asks

"Do you understand an architecture you claim to have built?"

### A strong answer

**Definition:** a **micro-frontend** splits a large web app into **smaller front-end apps** owned by **separate teams**, built and **deployed independently**, and **composed into one page or one site** for the user. It is the **front-end version of microservices**.

```text
Shell / host app (routing, auth, layout, shared design system)
   |-- loads "catalog" app   (team A, own repo and deploy)
   |-- loads "checkout" app  (team B, own repo and deploy)
   |-- loads "returns" app   (team C, own repo and deploy)
```

**Ways to build it:**

| Method | How | Note |
|---|---|---|
| **Module federation** (Webpack or similar) | Remote modules loaded at runtime | Shares libraries, most common in React |
| **single-spa** or an orchestrator | Mounts and unmounts apps by route | The "orchestrator" the candidate remembered |
| **Web components** | Framework-neutral custom elements | Good for mixing frameworks |
| **iframes** | Full isolation | Simple but heavy and awkward |
| **Server-side or edge composition** | Assemble HTML on the server or CDN | Good for SEO and speed |

**Benefits:** independent releases, team autonomy, **mixed technologies**, smaller blast radius. **Costs:** **duplicate libraries and larger bundles**, **shared state and styling** become hard, **consistent design** needs a shared component library, **harder testing and debugging**, and **more infrastructure**. **When not to use:** a small team or a small product.

**What the candidate said:** multiple apps and components come together into one experience; independent teams own a flow; there was an **orchestrator**; repositories were separate but served in one site; pieces **deploy independently**. **Right idea.** Add module federation by name, shared dependencies and the trade-off list.

---

## Part 3: "How does your main platform work?"

### A strong answer (a flow you can draw)

```text
sources: social platforms, search-trend data, news API
   -> collectors (scheduled functions / workers)
   -> sentiment and buzz models (in-house, moving toward LLMs)
   -> search database (documents, aggregates)
   -> product features: alerts, charts, reports, summaries
   -> dashboards and email for the client
```

The candidate also described **summarizing 10,000 to 20,000 documents** per stock, an **asynchronous process** that ends in a **report for clients**. **Add the key engineering points:** idempotent collectors, rate limits of source APIs, **de-duplication**, backfills, and **monitoring data freshness**.

---

## Part 4: Elasticsearch in depth

### Cross Question 1: "What is it good for, and what have you built on it?"

**A strong answer:**
- Elasticsearch is a **distributed search and analytics engine** built on **inverted indexes**. It is strong at **full-text search**, **filters**, and **aggregations** (counts and trends over time) on large document sets.
- **Use it when:** you need to **find and aggregate many text documents quickly** (for example, "all documents that mention this company in the last 24 hours, grouped by hour and source").
- **Not a fit when:** you need **strong transactional consistency**, many **joins**, or you are the system of record for money. Use a relational database for that, and treat Elasticsearch as a **search index** fed from it.

**The candidate's answer:** "Everything is built on it, the team uses it as the main database for documents; searching by a keyword like a company name over thousands of documents is **fast**; I did not choose it; I am **less comfortable building the base layer**, but can optimize." **Honest and fine.** **Improve it** with the points below.

### Cross Question 2: "Exact search or fuzzy search? Any custom embeddings?"

**A strong answer:**
- **Exact and structured:** `term` and `match` queries, filters by date and source.
- **Fuzzy:** the `fuzziness` setting handles small spelling differences. **Analyzers** (tokenizing, lower-casing, stemming, synonyms) shape what "matches".
- **By meaning:** Elasticsearch supports **dense vectors and kNN**, so you can store **embeddings** and combine them with keyword scoring (**hybrid search**) for better relevance.
- **Relevance:** keyword scoring is **BM25**; tune with boosts, filters and **reranking** models.

**What the candidate said:** fuzzy and full-text were used; **no custom embeddings**; the technology was inherited. That is acceptable. **Next time add** "I would add embeddings for contextual matching, and measure the gain with a labelled set".

### Cross Question 3: "If not Elasticsearch, what would you use?"

**A strong answer:** it depends on the job.
- **Vector-only similarity:** a vector database (or a vector index inside your database).
- **Light search inside a relational database:** Postgres full-text search (and `pgvector`).
- **Analytics on huge event data:** a column store such as ClickHouse.
- **Managed search:** a hosted search service when you do not want to run clusters.

---

## Part 5: The capacity question (the best learning in this call)

When the candidate asked "what challenge will this role solve in six months?", the interviewer answered:

- **Compute and data capacity.** The model inference is **capped at about 50 billion tokens per day** today.
- **Target:** track **10,000 sources per second** (URLs and social handles).
- **Average input:** about **5,000 tokens per source**, with about **10 percent overlap** between new and old views.
- **The question:** how do you scale **every part of the pipeline**, and what is the **math** from sources to machines?
- **Other hard problems:** **video understanding**, and a **contextual relevance model** (a search for a company name also returns a river or a forest with the same name; **sarcasm** makes it worse when the caption, the video and the on-screen text disagree).
- **Summary:** "this is all about **capacity**: scaling from one region to ten."

### Worked example (so you can do this in an interview)

```text
New tokens per second   = 10,000 sources/s x 5,000 tokens x 0.90 (new content) = 45,000,000 tokens/s
New tokens per day      = 45,000,000 x 86,400 s                                  = about 3.9 trillion tokens/day
Current cap             = 50 billion tokens/day
Gap                     = 3.9 trillion / 50 billion                              = about 78 times today's capacity
```

**What you do with this number:**
1. **Challenge the target first.** Do you need every source **every second**? Use **priority tiers**: hot sources often, others hourly.
2. **Reduce tokens before the model:** de-duplicate, skip unchanged content (hash), **cheap filters** (language, relevance, spam) before the expensive model, **truncate** or summarize.
3. **Use smaller or distilled models** for the first pass, a larger model only for hard cases.
4. **Batch and cache** inference; **quantize** models; use **spot or reserved capacity**.
5. **Scale each stage by its bottleneck:** crawlers (network), parsers (CPU), inference (GPU), storage (disk and index), search (memory).
6. **Measure:** tokens per second per machine, cost per million tokens, queue depth, end-to-end latency.
7. **Regions:** replicate stages and route by data source location.

This turns "capacity" from a worry into **a chain of multiplications and a list of levers**. Practice it.

---

## Part 6: Motivation and fit

### "Why switch?"

**A strong answer:** "I joined early and learned a lot. I now want **faster decisions and sharper priorities**, and **more of the hard technical problems** like the ones you described. I want to work where **every engineer is a product engineer**." (The candidate said the company's speed had slowed and priorities were not always right. **Keep it about the future**, not the past.)

### "What do you want next?"

The candidate wants the **intersection of technology and product**: understanding client needs and building a fitting product, learning **AI product management** on the side. The interviewer replied: **there is no product manager role; every engineer is a product engineer**, which suits him. **Good fit statement:** "That is exactly the way I like to work."

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| Problem statement came late | One sentence for the problem before the solution |
| Micro-frontend answer vague | Name module federation, shared libraries, trade-offs |
| Elasticsearch inherited | Learn analyzers, BM25, fuzziness, kNN and hybrid search |
| No capacity math | Practice token and machine arithmetic |
| Switch reason about slow pace | Future-facing reason |
| Many fragments in answers | Use structure: problem, cause, decision, result |

## Common mistakes

- Describing tools instead of the problem.
- Treating Elasticsearch as a primary database for transactions.
- Ignoring relevance quality, only speed.
- Scaling machines before reducing work.
- Forgetting overlap and duplicates in token estimates.
- No monitoring of data freshness.

## Practice questions (cover the answers, say them aloud)

1. Tell a problem story in one sentence of problem, one of decision, one of result.
2. What is a micro-frontend, and when would you avoid it?
3. Name two ways to build one and one drawback of each.
4. When is Elasticsearch the right choice, and when not?
5. What is BM25, and what is hybrid search?
6. How do you separate "Amazon the company" from "Amazon the forest" in results?
7. Do the capacity math for 10,000 sources per second at 5,000 tokens each.
8. List five levers that reduce tokens before the model.
9. How do you scale from one region to ten?
10. How would you keep search results fresh and de-duplicated?
