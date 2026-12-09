# Hiring-Manager Screen: Notification Service Speed-Up and a Summarization Pipeline: Long Guide

Interview date: 2026-03-26. A 28-minute **first-round conversation with a product and engineering leader** at a private-equity firm's new AI lab (energy sector). The role: **full-stack engineer with AI and retrieval experience**. The interviewer's feedback at the end: **"when I asked why, you jumped to the technology. Probe the problem first."** That feedback is the main lesson.

Tags: system-design, ai-llm-agents, caching-queues-search

Quick version for revision: [2026-03-26-hiring-manager-screen-notification-service-and-summarization-architecture-quick.md](../quick/2026-03-26-hiring-manager-screen-notification-service-and-summarization-architecture-quick.md)

How to read this guide: each section has **What it really asks** (easy words), **A strong answer**, and **What the candidate said / what to add**.

---

## Words you need

| Word | Easy meaning |
|---|---|
| **Latency** | How long a request takes |
| **Timeout** | The longest a service may run before it is stopped (a serverless function has one) |
| **Pagination** | Returning data in pages instead of all at once |
| **Cache** | Saved results returned fast without redoing the work |
| **TTL** | How long a cached item stays valid |
| **Map-reduce summarization** | Summarize chunks, then summarize the summaries |
| **Orchestrator / manager agent** | The component that decides which step or worker runs next |
| **Idempotent job** | Running the same job twice gives the same result and no duplicate work |
| **RAG** | Retrieval-augmented generation |

---

## Part 1: Opening

### Cross Question 1: "Why are you leaving? What has changed?"

**A strong answer:** speak about **what you want**: "After three years, I want a new pace and new problems. When I joined, we were before the AI wave. Now release speed and expectations changed, and I want to learn how to build with intent: understand the product goal and build along the way." The candidate said this, in a few words. **Tighten to two sentences, and say what you want next, not what is wrong.**

### Cross Question 2: "What do you know about us?"

The candidate knew it was a venture firm and had not read more, because he **researches after a first non-technical round**. The interviewer noted it. **Spend 15 minutes before any first call**: what the company does, why the AI lab exists, one smart question about it. Not knowing is the easiest point to avoid losing.

---

## Part 2: The proud project: making a notification service fast

### The story

- A **signals page** with three alert groups (pre-market, short-term, long-term), each row showing a stock, and a value: **strong buy, weak buy, weak sell, strong sell**.
- Load time was **over 30 seconds** (longer than a serverless timeout). After **database tuning**, **pagination** and **a caching layer**, it dropped to **about 10 seconds, then to about 1 second**.
- Why it was slow: **70 tickers** each read from the search database, **plus a price lookup per ticker from external finance APIs**, then a decision. Workers ran **in parallel**, but the cache was **missing at first**.

### Cross Question: "Why would it take 30 seconds? The data is from the same index."

**What it really asks:** "Can you reason about *why* and about *what changes*, not just list fixes?"

**A strong answer (think in a diagram):**
1. **Where does time go?** Measure each hop: search query, **external price calls (slow, rate-limited)**, computation, response.
2. **What changes how fast?** **Pre-market and long-term alerts change slowly**, so they can be **precomputed on a schedule and cached**. Only **immediate sentiment** changes often.
3. **Fix in order of effect:**
   - **Precompute** alert buckets in a **scheduled job** and store results (page reads one record).
   - **Cache** price data with a short TTL, **batch** price calls (one request for many tickers), and **fall back** to the last known price if the provider is slow.
   - **Limit the fan-out**: 70 parallel calls hit rate limits. Use a bounded pool.
   - **Return partial results early** and fill in the rest.
   - **Pagination** for long lists.
4. **Result:** the user request becomes **a cache read**, about a second.

**The interviewer's point:** "These can all be cached, because nothing changes. What really changes is the immediate sentiment and some price signals." The candidate's reply listed what he did, but the interviewer wanted **the reasoning about which data is stable and which is live**. **Learn this habit: classify data by how fast it changes before choosing a design.**

### Cross Question: "Where is the AI in this feature?"

**A strong answer:** be direct: **"None in this feature. It was a data and performance problem. The AI is in the summary feature."** The candidate said exactly that. Good: do not stretch AI into places it does not belong.

---

## Part 3: The AI project: a summarization engine

### The story

On a research page, thousands of documents mention a stock. Sorting by sentiment buries negatives on page 100. So the team built a **summarization engine**: the user picks **ticker, period and filters**, the system **summarizes the documents and emails the result**, because it takes **minutes**. Built with **LangChain agents**, **a manager agent plus workers**, **an in-memory guard so no duplicate agent runs for the same task**, results **stored in a vector database** and **cached**, so the same request tomorrow does not rerun. Models: **OpenAI models** (a mini model first, then newer ones).

### Cross Question: "How does it summarize 30,000 documents?"

**A strong answer (map-reduce, with quality control):**

```text
request (ticker, period)  -> check cache; if present, return
                          -> check "job already running" lock; if running, attach to it
fetch documents (paged)   -> rank by data quality (source trust, reach) and sentiment balance
chunk into batches of 100-200 -> summarize each batch (parallel, bounded)
repeat on the summaries   -> until one final summary
store result + cache key  -> email the user; show job status in the UI
```

- **Why not one big prompt:** context limits, cost, quality drops on very long input.
- **Selection matters:** you do not need all documents. **Sample or rank** (trusted sources first, keep both positive and negative views).
- **Idempotency:** a **cache key** (ticker, period, filters, version) and a **job lock** (in Redis) so two clicks do not run two jobs.
- **Failures:** a batch fails, so **retry that batch only** and save progress (checkpoints).
- **Cost control:** a cheaper model for batch summaries, a stronger model for the final.
- **Trust:** the summary should **cite documents**, and a quality check should compare it with a sample.
- **Multilingual:** detect language, translate or use a multilingual model.

### Cross Question: "If you did it today, how? I do not need a chat. Just summarization."

**A strong answer:** **keep it simple.** A **scheduled or on-demand job**, **cache first**, **a lock** to avoid duplicate runs, **map-reduce summarization**, **store the result**, **notify**. The candidate proposed an agent system with a manager and a translator agent, and the interviewer asked: **"Why do you want an agent for this? Does it need to be agentic?"**

**What it really asks:** "Do you choose a simpler tool when it is enough?"

**A strong answer:** "**No, it does not need agents.** It is a **fixed pipeline**: fetch, batch, summarize, combine. A plain workflow (or a direct model call with a small orchestrator) is **cheaper, easier to test and easier to debug**. **Use agents only when the next step depends on the model's decision** (for example, choosing tools or looping until a goal is met)." The candidate answered that a framework gives memory and tool support, "not a deal breaker and not a deal maker", and that the same can be done by calling the model directly. That is the right idea, **but he said it only after being pushed. Lead with the simple design.**

### Cross Question: "Where do you see major failure?"

**A strong answer (a list):** the model times out or rate-limits, a batch returns **malformed output** (validate with a schema), **duplicate jobs**, a **stale cache**, **hallucinated claims** (require citations), **cost spikes** on popular tickers, a **dropped job** with no status (needs a job table and retries), and **the email never arrives** (retry and in-app inbox). The candidate mentioned "the flow just drops". **Add the status table and retries.**

---

## Part 4: Process and the feedback

- **Questions about pay, notice and other offers** were asked and answered briefly (keep numbers out of public notes). **Honesty point:** say what the other option is and how serious you are.
- **The candidate's question** about the AI team (size, hiring plan) was good. The answer: a team of seven to eight now, plus partners, growing to about 15 to 20.
- **Feedback from the interviewer (the most valuable part):**
  - When asked "**why**" (why this design, why this tool), the candidate **jumped to technology**.
  - **Probe first**: ask what the user needs, how often data changes, what scale, what failure costs, then design. In an architecture discussion, **start with the problem and trade-offs, not the tools.**

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| Jumped to technology when asked "why" | Restate the problem, ask two questions, then propose |
| Did not know the company | Fifteen minutes of research before the call |
| Listed fixes without saying what changes | Classify data by how fast it changes, then cache by class |
| Reached for agents for a fixed pipeline | State the simplest design first, justify agents only if needed |
| High-level answers | Draw the flow and name failure handling |
| Pay and offers answered loosely | Prepare one clear, honest answer |

## Common mistakes

- Starting with tools instead of the problem.
- Fan-out calls with no limit to an external API.
- Caching with no TTL or invalidation plan.
- One huge prompt for thousands of documents.
- Agents where a pipeline is enough.
- No job table, so failures are silent.
- Saying AI is used where it is not.

## Practice questions (cover the answers, say them aloud)

1. Tell the story of a performance fix with before and after numbers.
2. Which data in a page can be precomputed, and which must be live?
3. How do you design for external APIs that are slow or rate-limited?
4. Design a summarizer for 30,000 documents with caching and retries.
5. How do you prevent duplicate jobs for the same request?
6. Does this need an agent? Argue both sides, then decide.
7. Where does this pipeline fail, and how do you handle each case?
8. How do you control cost in an LLM pipeline?
9. What do you ask the interviewer before designing?
10. What do you research before a first call?
