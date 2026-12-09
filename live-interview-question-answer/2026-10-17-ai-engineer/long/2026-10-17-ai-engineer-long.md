# Full Stack / AI Engineering Interview: Long Guide

Quick version: [2026-10-17-ai-engineer-quick.md](../quick/2026-10-17-ai-engineer-quick.md)

Tags: ai-llm-agents, caching-queues-search, databases-sql

## Main Question

> **Explain the multi-agent document pipeline you built, and show you understand the AI building blocks around it: chunking, retrieval, embeddings, search, caching, evaluation, agent platforms and enterprise security.**

**What it means (easy):** You built an AI feature that reads many documents and writes a summary. The interviewer keeps asking "how exactly does each part work?" and "what if the data is in a SQL database?" They want to hear that you know the basics (embeddings, RAG, evals), not just the tools you used.

**Short answer (the story to tell):**
"A user asks for a summary of a stock for a date range. A Lambda function extracts the stock and dates, checks Redis for an existing report, and if there is none, pulls the documents from Elasticsearch. Agents then filter bad documents, summarize in parallel batches, validate each claim, and score the result. Good summaries are cached and stored in S3."

```
User question
   -> Lambda: extract {stock, start date, end date}
   -> Redis: report already exists?  yes -> return it
   -> no: Elasticsearch aggregation (raw data)
   -> Agent 1: drop low-quality documents
   -> Agent 2: summarize in parallel (10 docs per worker)
   -> Agent 3: validator checks each claim against sources
   -> Agent 4: scoring agent, keep points above threshold
   -> save report to S3 + cache in Redis -> return
```

---

## Cross Questions

### Cross Question 1: Intro, and "what do you know about our company?"

**What it means:** Do you research before an interview, and can you explain the company in your own words?

**Answer (easy):** Say what the company does in one sentence, then connect it to your experience.

**Answer (technical):** "From my research, you build an AI platform that helps enterprises build faster using reusable components and agents. That fits my background: I built an agent pipeline and I care about reliability and reuse." If a word is unclear (the interviewer asked "what do you mean by reusable libraries?"), just answer plainly: "libraries of ready-made building blocks teams can reuse."

---

### Cross Question 2: "Describe your multi-agent document pipeline in detail."

**What it means:** Walk through the flow, agent by agent, and say why each exists.

**Answer (easy):** Tell it like an assembly line: each agent does one job and hands over.

**Answer (technical):**

| Step | What it does | Why |
|---|---|---|
| Filter agent | Drops low-quality documents (data quality score) | Bad input gives bad summaries |
| Fetch step (no LLM) | Pulls raw data from Elasticsearch | A normal query is cheaper and faster than an LLM |
| Summarizer workers | Each takes ~10 documents. 100 workers handle 1,000 documents in parallel | Speed |
| Validator agent | Checks each statement against the source | Stops hallucinations |
| Scoring agent | Scores the summary against recent data (30 or 60 days) | Decides what makes it into the report |

Key idea to say: **use an LLM only where you need language understanding**. The fetch step is plain code.

---

### Cross Question 3: "How do you chunk the data and do vector search? What algorithm?"

**What it means:** Basic RAG knowledge. Chunking = cutting documents into pieces. Vector search = finding pieces by meaning.

**Answer (easy):** Cut long text into small pieces, turn each piece into numbers, and later find the pieces closest in meaning to the question.

**Answer (technical):**
- **Chunking:** split documents into chunks of about 300 to 800 tokens, with 10 to 20% overlap, ideally at paragraph or sentence boundaries.
- **Embedding:** each chunk goes through an embedding model and becomes a vector (a list of numbers, for example 1,536 of them).
- **Store:** save vectors in a vector database (pgvector, Pinecone, Chroma, Weaviate).
- **Search:** embed the question, find the nearest vectors with **cosine similarity**, using an approximate index like **HNSW** for speed.
- **Honest note you can say:** "In my pipeline the documents are short and independent (news, posts), so we do not need heavy chunking. We use filters and aggregation, plus a semantic cache in Redis. I would add vector search where questions are open-ended."

```python
# chunking sketch
def chunk(text, size=500, overlap=80):
    words, out, i = text.split(), [], 0
    while i < len(words):
        out.append(" ".join(words[i:i+size]))
        i += size - overlap
    return out
```

---

### Cross Question 4: "Are you scraping data? How does the data get into the system?"

**What it means:** Where does the data come from?

**Answer (easy):** A separate team collects it. We read from our own search database.

**Answer (technical):** Data is **ingested by a data platform team** through pipelines (APIs for news and social sources, scheduled jobs or streams such as Kafka or Airflow), cleaned and normalized, then indexed into **Elasticsearch**. The application reads from Elasticsearch. It does not scrape. Say who owns what: ingestion = data team, query and summary = your team.

---

### Cross Question 5: "When a user asks, how do you find the relevant data?"

**What it means:** The path from the question to the right documents.

**Answer (easy):** Pull out the important words (stock, dates), check if the answer is already saved, and if not, search.

**Answer (technical):**
1. **Understand the query:** extract `stock`, `start_date`, `end_date` (rules, NER, or a small LLM call).
2. **Cache check:** key = `report:{stock}:{start}:{end}`. If found, return.
3. **Fetch:** Elasticsearch query with filters (stock, date range) and aggregations.
4. **Process and summarize**, then store the result.

---

### Cross Question 6: "How is Elasticsearch used? If I ask you to write a query, what do you write?"

**What it means:** Do you actually know Elasticsearch, and what is the ranking algorithm?

**Answer (easy):** Elasticsearch finds documents by words, ranks them, and can also calculate totals and averages.

**Answer (technical):**
- **Ranking:** full-text search uses **BM25** by default (a word-frequency score).
- **Filters** (stock, date) do not affect the score and are cached, so put them in `filter`.
- **Aggregations** compute averages, counts and buckets inside the database, so you do not pull everything into code.
- **Hybrid search:** combine BM25 (exact words) with vector search (meaning) when needed.

```json
GET /news/_search
{
  "size": 0,
  "query": {
    "bool": {
      "filter": [
        { "term":  { "ticker": "AAPL" } },
        { "range": { "published_at": { "gte": "2026-10-01", "lte": "2026-10-31" } } }
      ]
    }
  },
  "aggs": {
    "avg_sentiment": { "avg": { "field": "sentiment" } },
    "per_day": {
      "date_histogram": { "field": "published_at", "calendar_interval": "day" },
      "aggs": { "buzz": { "sum": { "field": "mentions" } } }
    }
  }
}
```

If you do not know the algorithm in the moment, say "BM25 for text relevance, filters for exact conditions, aggregations for numbers" rather than "I am not sure".

---

### Cross Question 7: "What is the difference between an embedding model and a GPT model?"

**What it means:** A basic AI vocabulary check.

**Answer (easy):** A GPT model writes text. An embedding model turns text into numbers that capture its meaning.

**Answer (technical):**
- **Generative model (GPT):** predicts the next token, produces text. Output is words.
- **Embedding model:** maps text to a fixed-size vector. Similar meanings give vectors that are close. Output is numbers.
- **Use together in RAG:** embedding model finds the right text, generative model writes the answer using it.
- Embeddings are much cheaper and faster than generation.

---

### Cross Question 8: "Why do we embed data, and where do we keep it?"

**What it means:** Why not just use keyword search?

**Answer (easy):** Keyword search misses synonyms. "Car" and "automobile" share no letters, but their vectors are close.

**Answer (technical):** We embed so we can search by **meaning** using distance (cosine similarity). We store vectors in a **vector database** or a vector column in an existing database (pgvector for Postgres, Elasticsearch's dense_vector, or Pinecone/Chroma/Weaviate), along with the text and metadata (source, date) so we can filter.

```python
import numpy as np
def cosine(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
```

---

### Cross Question 9: "What is a harness?"

**What it means:** Agent vocabulary.

**Answer (easy):** The framework around the AI model that makes an agent work reliably. The model is the engine, the harness is the car.

**Answer (technical):** An **agent harness** is everything around the LLM: the loop that calls the model, **tool calling**, **memory** and context management, **state tracking**, retries, guardrails, logging, and the rules for when to stop. LangChain or LangGraph provide parts of a harness. Building one in-house means you own these pieces.

---

### Cross Question 10: "You cut response time from 1.5s to 0.5s. How?"

**What it means:** Prove the number with concrete steps.

**Answer (easy):** Fewer calls, bigger batches, and let the database do the maths.

**Answer (technical):** Name the steps and the effect of each:
1. **Fewer round trips:** replaced many small queries with one query using aggregations.
2. **Batching:** fetch 70 stocks in one call instead of pages of 30.
3. **Push work into Elasticsearch:** averages and buckets computed in the database, not in code.
4. **Caching** in Redis for repeat requests.
5. **Parallelism** where calls were independent.
Always say **how you measured** (p50 and p95 latency, before and after).

---

### Cross Question 11: "Redis expires after 15 minutes. How do you avoid a cold start?"

**What it means:** Cache invalidation and "thundering herd".

**Answer (easy):** Refill the cache before it expires, so users never hit an empty cache.

**Answer (technical):**
- **Pre-warm with a cron job** every 15 minutes (or slightly less than the TTL) for the popular items.
- **Stale-while-revalidate:** serve the old value, refresh in the background.
- **Lock (single flight):** only one request rebuilds a missing key, the others wait. This prevents a **cache stampede**.
- **Jitter:** add random seconds to TTLs so keys do not all expire together.

```python
# single-flight sketch with Redis
if not (val := redis.get(key)):
    if redis.set(f"lock:{key}", 1, nx=True, ex=30):   # only one builder
        val = build_report(); redis.set(key, val, ex=900); redis.delete(f"lock:{key}")
    else:
        val = wait_for(key)
```

---

### Cross Question 12: "Design RAG over a SQL database. User asks: 'Show me revenue over the last two years.' How do you avoid hallucinations?"

**What it means:** Text-to-SQL. The risk: the model invents a column or a number.

**Answer (easy):** Let the AI write the SQL, not the answer. Run the SQL, and show the real result.

**Answer (technical):**
1. **Give schema context:** only the relevant tables and columns, with short descriptions and a few example queries.
2. **Generate SQL** from the question (LLM).
3. **Validate before running:**
   - Parse the SQL and allow only `SELECT`.
   - Check every table and column exists.
   - Run `EXPLAIN` to catch errors and expensive queries.
   - Add a `LIMIT` and a timeout.
4. **Execute with a read-only database user** (and row-level security if there are tenants).
5. **Answer from the returned rows.** The LLM only formats them. Show the SQL used so the user can trust it.
6. **If it fails,** feed the error back for one retry, then say "I could not answer".
7. **Evaluate** on a golden set of question and expected-SQL pairs.

Why this avoids hallucination: **the numbers come from the database, not from the model's memory.**

---

### Cross Question 13: "How would you implement evals?"

**What it means:** How do you test an AI system?

**Answer (easy):** Keep a list of questions with known good answers. Run the system on them after every change and score it.

**Answer (technical):**
- **Golden set:** 100+ real inputs with correct outputs (for SQL: the expected query or result).
- **Metrics by task:**
  - SQL: does it run, does the result match (**execution accuracy**).
  - Summaries: **faithfulness** (claims supported by the source), coverage.
  - Retrieval: **recall@k**, precision.
  - Answers: LLM-as-judge with a clear rubric, plus a human sample.
- **Run on every change** (prompt, model, code) in CI. Block the release if the score drops (**regression test**).
- **Online:** user feedback, sampled human review.
- Say what you have done and what is next. Do not claim more than you built.

---

### Cross Question 14: "Explain your platform's agentic flow."

**What it means:** How do agents work together in a product where customers define their own agents?

**Answer (easy):** A task is split into steps. Each agent has tools and one job. A coordinator passes results between them.

**Answer (technical):**
- **Agent definition:** instructions + allowed tools + model + memory settings, stored as config.
- **Planner or router:** breaks the task into steps and picks the agent for each.
- **Tools:** APIs, databases, code, search. Each agent gets only the tools it needs (least privilege).
- **State:** a shared state object (LangGraph style) with retries and checkpoints.
- **Guardrails:** validators, human approval for risky actions, cost and step limits.
- **Observability:** trace every step.
- Compare to the orchestration design in [2026-12-02-system-design-engineer](../../2026-12-02-system-design-engineer/long/2026-12-02-system-design-engineer-long.md): same ideas (state, retries, undo).

---

### Cross Question 15: "How do you handle data isolation, security and compliance for large enterprises?"

**What it means:** Big companies are afraid to send private data to AI.

**Answer (easy):** Find out what data may leave, keep private data inside their walls, and prove who can see what.

**Answer (technical):**
- **Data classification first:** what is sensitive (personal data, financial, health)?
- **Deployment options:** SaaS with strict tenant isolation, a private cloud / VPC deployment, or on-premise.
- **Model access:** use the cloud provider's private endpoints (zero data retention, no training on customer data), or self-hosted models for the most sensitive data.
- **Isolation:** separate databases or encrypted per-tenant data, **row-level security**, per-tenant vector indexes.
- **Masking:** remove or tokenize personal data before it goes to a model.
- **Access control and audit:** role-based access, SSO, full audit logs of who asked what.
- **Compliance:** GDPR, SOC 2, HIPAA where relevant. Data residency (keep data in the right region).
- **Encryption:** in transit and at rest, customer-managed keys.

---

## Key Terms

| Term | Meaning |
|---|---|
| RAG | Retrieve relevant text, then let the model answer from it |
| Embedding | Text as a list of numbers that captures meaning |
| Cosine similarity | How close two vectors are |
| BM25 | Word-frequency ranking used by Elasticsearch |
| Chunking | Cutting documents into pieces |
| Agent harness | The framework around an LLM agent |
| Golden set | Test inputs with correct outputs |
| Faithfulness | Every claim is backed by the source |
| Cache stampede | Many requests rebuild an expired key at once |

## Common Mistakes
- "I am not sure about the algorithm" without naming BM25, cosine, HNSW.
- Saying "we use ChromaDB" when you do not. Be honest about what you built.
- Claiming evals you have not built.
- Letting the model produce numbers directly instead of from SQL.
