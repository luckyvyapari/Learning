# KPMG

## Gen AI Engineer (0-2 years)

Posted on LinkedIn by vaibhav sable.

### Round 1: GenAI, ML and Python

**1. What is RAG and how does it improve responses**

Retrieve relevant passages at query time and put them in the prompt. Flow: ingest, chunk, embed, store; then embed query, retrieve, rerank, generate with citations. It adds private or fresh knowledge and reduces hallucination, but does not remove it.

**2. Explain your current GenAI project**

Layers: ingestion pipeline (load, clean, chunk, embed, store) -> retrieval layer (vector + keyword search, reranker) -> agent orchestration (LangGraph state graph with nodes for routing, retrieval, tool calls, answer generation) -> API layer (FastAPI, streaming) -> storage (Postgres with pgvector, Redis for cache and session state) -> observability (traces, token counts). Say which layer you own and why each piece exists.

**3. Process PDFs with text and images**

Detect page type first. Digital text: layout-aware parser. Scanned: OCR. Tables: extract as Markdown or HTML and keep each table whole. Charts and images: caption with a vision model and index the caption with a link to the image. Keep document, page and section metadata. Spot-check parsed output; most bad answers start here.

**4. Prompt engineering techniques you use**

Clear task and context, delimiters, few-shot examples, structured output, step-by-step reasoning where the model needs it, "say you don't know", and versioned prompts tested against an eval set.

**5. Imbalanced datasets**

Right metric, class weights, resampling or SMOTE on the training split only, threshold tuning.

**6. Precision, recall and F1**

Precision = TP/(TP+FP). Recall = TP/(TP+FN). F1 = harmonic mean of both. ROC-AUC = ranking quality across thresholds; prefer PR-AUC when positives are rare.

**7. AI agents vs traditional LLM applications**

An LLM app maps input to output. An agent runs a loop: the model picks an action, calls a tool, reads the result and continues until a stop condition. It needs tools, state, limits and observability.

**8. Python: even and odd numbers**

```python
def split_even_odd(nums):
    return [n for n in nums if n % 2 == 0], [n for n in nums if n % 2]

def is_prime(n):
    if n < 2:
        return False
    return all(n % d for d in range(2, int(n ** 0.5) + 1))

def dedupe(items):  # keeps order; items must be hashable
    return list(dict.fromkeys(items))
```

**9. Python: check for a prime**

```python
def split_even_odd(nums):
    return [n for n in nums if n % 2 == 0], [n for n in nums if n % 2]

def is_prime(n):
    if n < 2:
        return False
    return all(n % d for d in range(2, int(n ** 0.5) + 1))

def dedupe(items):  # keeps order; items must be hashable
    return list(dict.fromkeys(items))
```

### Round 2: RAG, data engineering and production

**1. Chunking strategies and how to choose**

Recursive or semantic chunking with a target size (for example 400-800 tokens) and overlap (10-15%). Split on structure first (headings, paragraphs), keep tables and code blocks whole, and attach the heading path as metadata. Choice depends on document type; tune by measuring retrieval recall on the eval set.

**2. Extract information from unstructured PDFs**

Parse layout, then use an LLM with a JSON schema for the fields you need. Validate types and ranges, keep the source page for each field, and send low-confidence items to human review.

**3. Improve retrieval accuracy**

Fix parsing, then chunking, then add hybrid search, metadata filters, reranking and query rewriting. Change one thing at a time and measure Recall@k on a labelled set.

**4. Slowly Changing Dimension**

Handles attribute changes in a warehouse. Type 1 overwrites, Type 2 adds a new row with validity dates (keeps history), Type 3 keeps a previous-value column.

**5. Find and remove duplicate records (SQL)**

```sql
SELECT email, COUNT(*) FROM users GROUP BY email HAVING COUNT(*) > 1;

DELETE FROM users WHERE id IN (
  SELECT id FROM (
    SELECT id, ROW_NUMBER() OVER (PARTITION BY email ORDER BY id) AS rn
    FROM users
  ) t WHERE rn > 1
);
```

**6. Components of a production-ready GenAI app**

Auth, API, orchestration, retrieval, model gateway with fallback, guardrails, caching, queue, evaluation in CI, tracing, cost and latency monitoring, feedback loop.

**7. LangChain and LangGraph, and when to use them**

LangChain: model, tool and retriever integrations, and a standard agent. LangGraph: explicit state graph with branches, loops, checkpoints and human approval. Current LangChain agents run on LangGraph.

## AI Engineer (3+ years; topics only, full list in carousel)

Posted on LinkedIn by Vaishnavi Bhagat.

### Round 2: Technical

**1. asyncio**

One thread runs an event loop; coroutines give up control at await while waiting on I/O. Use it for many concurrent API or database calls, not CPU work.

**2. LangChain LCEL**

LangChain Expression Language: compose steps with the pipe operator; the result supports invoke, batch, stream and async.

**3. LangGraph interrupts and checkpointing**

A checkpointer saves state after each step under a thread ID. interrupt() pauses a node and returns control; resuming with a Command continues from the saved state. InMemorySaver is for development; use a database saver in production.

**4. Recovering crashed workflows with replay and resume**

Resume from the last checkpoint with the same thread ID, or replay from an earlier checkpoint. Make side effects idempotent because a node can run again.

**5. Serving LLM/RAG through REST under load**

Async I/O, stateless replicas, queues for long work, connection pools, provider quota management and backpressure.
