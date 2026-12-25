# Answer bank: additions

New questions go here, under the matching `##` section heading, as `**Question?**` followed by the answer.

## Project and architecture

**Which of OpenAI or Gemini would you choose?**
Test both on your own eval set. Compare quality, latency, price, context length, region and data terms, and tooling. Keep the model behind a gateway so you can switch.

**How would you select an LLM for a business use case?**
Define quality, latency, cost, privacy and context needs. Shortlist, run the same eval set, pick the cheapest model that meets the bar.

**Open-source model or commercial API?**
Self-host when data cannot leave, volume makes it cheaper, or you need deep control. Use an API for speed, top quality and no GPU operations.

**Design an end-to-end production AI application.**
Ingestion, embeddings and index, retrieval, agent or chain, API with auth, guardrails, evaluation in CI, deployment, tracing and cost monitoring. State the success metric first.

## RAG

**How do you decide chunk size and overlap?**
Start from document structure, try a few sizes (for example 256, 512, 1024 tokens) with 10-15% overlap, and keep the one with the best recall on your eval set.

**What is semantic chunking, and when would you use it?**
Split where the meaning changes, found by comparing neighbouring sentence embeddings. Useful for long unstructured text; costs more at ingest.

**What is Reciprocal Rank Fusion?**
It merges rankings by summing 1/(k + rank) for each document, with k often 60. It needs no score calibration between BM25 and vectors.

**How do you handle multi-document questions, stale documents and conflicts?**
Break the question into sub-queries, retrieve for each, deduplicate. Keep version and date metadata, filter superseded documents, prefer the authoritative source and tell the user when sources disagree.

**Your RAG system suddenly gives wrong answers. What do you check first?**
What changed: documents, index, embedding model, prompt or LLM version. Replay failing queries and inspect retrieved chunks. Prove the cause by reverting that one change and re-running the eval set.

**Retrieval is good but answers are still poor. Why?**
Context order or truncation, too much noise, chunks missing surrounding detail, a weak prompt, conflicting sources, or a model that is too small for the task.

**How do you know a new embedding model really improved the system?**
Same labelled set, before and after: recall@k, MRR, nDCG, then faithfulness and answer correctness, plus latency and cost.

**How would you design RAG for financial documents?**
Table-aware parsing, metadata for entity, period and version, hybrid search for tickers and account codes, reranking, per-user access filters, citations, numbers computed by code rather than the model, audit log.

**How do you implement hybrid search and reranking?**
Run BM25 and vector search with the same filters, fuse with RRF, send the top 20-50 to a cross-encoder reranker, pass the best few to the model.

## Vector databases and embeddings

**How do embeddings and cosine similarity work?**
A model maps text to a vector. Cosine similarity is the dot product of two vectors divided by their lengths, so it compares direction.

**Cosine similarity, dot product and Euclidean distance?**
Cosine ignores length, dot product includes it, Euclidean measures straight-line distance. On normalized vectors all three rank the same way. Use the one the embedding model was trained for.

**How does approximate nearest neighbor search work, and what are HNSW and IVF?**
It trades a little recall for much faster search. HNSW walks a layered neighbour graph: fast, accurate, memory-hungry. IVF clusters vectors and searches only the nearest clusters: smaller, needs training and probe tuning.

**Compare Qdrant, Pinecone, Weaviate and Chroma.**
Pinecone is managed only. Qdrant is open source (Rust) with strong filtering and a cloud option. Weaviate is open source with built-in hybrid search. Chroma is simple and popular for prototypes. Check current features before quoting them.

**How do you choose an embedding model?**
Language and domain fit, retrieval quality on your own data, dimension size, maximum input length, cost, latency and whether data may leave your servers.

**How does metadata filtering and payload indexing work?**
Each vector carries fields such as tenant or date. Indexes on those fields let the database filter during the vector search rather than after it, which protects recall.

**How do you upgrade an embedding model without losing data?**
Keep the source text. Build a second index with the new model, write new data to both, compare on the eval set, switch reads, then drop the old index.

**When would you use a traditional database instead of a vector database?**
Exact lookups, filters, joins, totals and transactions. Vector search is for similarity in meaning.

## Agents, MCP and frameworks

**LangChain vs LangGraph vs CrewAI?**
LangChain: integrations and a standard agent. LangGraph: explicit stateful graph with control and checkpoints. CrewAI: role-based agent teams, quick to set up, less low-level control.

**What are the core components of an AI agent?**
Model, instructions, tools, state and memory, control loop with stop conditions, guardrails, and tracing.

**What is the ReAct pattern?**
The model alternates reasoning and acting: decide, call a tool, read the observation, decide again, until it can answer.

**Single-agent vs multi-agent architecture?**
Single: one loop, one context, easier to test. Multi: separate roles, tools and contexts, with coordination cost. Start single.

**Design a Planner, Researcher and Executor workflow in LangGraph.**
Shared state holds goal, plan, findings and results. Planner writes steps, Researcher gathers evidence with read-only tools, Executor acts, a conditional edge loops back to replan, with step limits and approval before writes.

**How do you connect agents to real-time enterprise data?**
Expose the systems as tools or MCP servers with the user's own permissions, query live rather than copying, add timeouts and caching, and keep writes behind approval.

**How do you secure and monitor agents in production?**
Least-privilege tools, role-based access, approval for risky actions, injection defences, budgets and step limits, traces of every call, alerts on errors, cost and unusual tool use.

**How would you build an agent that works with financial APIs?**
Read tools first. Strict schemas, amounts validated in code, idempotency keys, human approval for money movement, full audit log.

## Production, security and system design

**How do you monitor LLM performance, latency, tokens and cost in production?**
Trace each request with model, tokens, latency and cost. Dashboard p95 latency, error rate and cost per task. Sample answers for automated and human scoring. Alert on drift.

**How do you run CI/CD, versioning and rollback for an LLM application?**
Version prompts, model names, index and code together. CI runs tests and the eval set with a pass threshold. Release by canary and keep the previous version ready.

**How would you build an evaluation pipeline for quality, hallucinations and task completion?**
Golden set, automated scorers and an LLM judge calibrated on human labels, run on each change and on sampled production traffic, with thresholds that block release.

**How do you implement caching, streaming, retries and rate limiting?**
Cache prompt prefixes and safe answers with expiry, stream with server-sent events, retry only retryable errors with backoff and jitter, limit by user and by token.

**How do you handle many concurrent users?**
Async I/O, stateless replicas, queues for long work, connection pools, provider quota management and backpressure.

**How do you secure sensitive financial data in an AI pipeline?**
Encrypt in transit and at rest, mask or tokenize personal data before the model, private endpoints, least privilege, no training on the data, audit logs and retention rules.

**How do you integrate LLMs with enterprise data sources?**
Connectors for ingestion with permissions kept, retrieval for documents, tools or text-to-SQL with read-only access for structured data.

**How would you deploy AI solutions on AWS or Azure?**
Managed model service (Bedrock or Microsoft Foundry) or self-hosted on GPU nodes, containers on ECS, EKS or AKS, private networking, secret manager, logging and autoscaling.

**How would you automate banking workflows with AI?**
Pick a bounded task, deterministic workflow with model steps for reading and drafting, rules in code, human approval for decisions, audit trail.

**Design a PDF-to-Markdown API that returns a 1,000-page PDF fast.**
Split by page, rasterize on CPU workers, batch pages to GPU OCR, run the memory-heavy stage in its own pool, process pages in parallel and reassemble in order. Stream finished pages.

**Redesign that API for many concurrent requests with async results.**
Accept the upload, return a job ID, queue per stage, scale each pool separately, round-robin between jobs for fairness, store results in object storage, notify by webhook or polling, retry per page.

## LLM internals

**What is the difference between GPT, BERT and encoder-decoder models?**
GPT is decoder-only and generates left to right. BERT is encoder-only and reads both directions for understanding. Encoder-decoder (T5) maps one sequence to another.

**What are tokens, embeddings, context window and attention?**
Tokens are text pieces the model reads. Embeddings are their vectors. The context window is the most tokens it can use at once. Attention weighs which tokens matter to each other.

**How do temperature, top-k and top-p affect output?**
Temperature scales randomness. Top-k samples from the k most likely tokens. Top-p samples from the smallest set whose probability reaches p. Use low values for factual tasks.

**What is Vertex AI, and how would you build RAG on it?**
Google Cloud's AI platform for models, pipelines and deployment; Google has been renaming parts of it, so check current product names. For RAG use its managed RAG and search services, or your own chunking with Vertex embeddings, Vector Search and Gemini.

**What is Azure AI Foundry, and what does it offer?**
Microsoft's platform for models, agents, evaluation and safety, now called Microsoft Foundry.

**How would you use Azure AI Search for hybrid search?**
One index with text and vector fields; a query runs BM25 and vector search, fuses with RRF and can apply semantic ranking and security filters.

## ML basics

**Classification vs regression vs clustering?**
Predict a category, predict a number, or group unlabelled data.

**How do you identify and fix overfitting?**
Training score far above validation. Add data, regularize, simplify, stop early, cross-validate, check for leakage.

**How do you choose metrics when false positives and false negatives differ in cost?**
Price each error. Costly false negatives favour recall, costly false positives favour precision; tune the threshold on expected cost.

**Explain machine learning models, neural networks and AI basics.**
Linear and logistic regression, trees, forests and boosting for tabular data; neural networks are layers of weighted sums with non-linear activations, trained by backpropagation.

## Python, SQL and data

**ETL vs ELT?**
ETL transforms before loading, useful when data must be cleaned or masked first. ELT loads raw data and transforms in the warehouse.

**Find duplicate transactions within 5 minutes (SQL).**
Use `LAG(created_at) OVER (PARTITION BY account_id, amount, merchant_id ORDER BY created_at)` and keep rows where the gap is 5 minutes or less.

**How do you optimize a slow PySpark job?**
Read the Spark UI. Filter and select early, fix skew, broadcast small tables, tune partitions, avoid Python UDFs, cache only reused data.

**Partitioning vs bucketing in Spark?**
Partitioning splits data into folders by a column so reads can skip them. Bucketing hashes rows into a fixed number of files to reduce shuffles in joins.

**How do you implement Change Data Capture?**
Read the database log (for example Debezium to Kafka), apply inserts, updates and deletes idempotently, track offsets and handle schema changes.

**How do you validate data quality in production?**
Checks for schema, nulls, ranges, uniqueness and freshness; quarantine bad rows; alert with an owner.

**How do you process millions of records in Python with little memory?**
Stream with generators, process in chunks, use efficient types or Polars/Arrow, push work to the database.

**Multiprocessing vs multithreading?**
Threads for I/O waits. Processes for CPU-bound work in standard CPython, at the cost of memory and data transfer.

**DSA basics and array questions.**
Posts name the round but not the problem. Practise hash map, two pointers, sliding window and sorting, and state time and space complexity.

**Coding: remaining GPU capacity per day and cluster.**
Start each day with a copy of the capacities, subtract every usage for that day and cluster, and return one row per day.

**Coding: maximum GPU a workload can get when it can switch clusters.**
With free switching, sum the largest remaining value of each day.

**Coding: the same with at most K switches.**
Dynamic programming over day, cluster and switches used: best[c][s] = value today + max(best[c][s], best[other][s-1]). Keeping the top two previous values per s gives O(days x clusters x K).

## FDE and behavioural

**Introduce yourself and your background.**
One minute: current role, two relevant projects with your part and a result, why this role.

**Tell me about a challenging AI project.**
STAR format with your own facts and one number you can defend.

**How do you debug complex technical problems?**
Reproduce, narrow by layer, one hypothesis at a time, prove the fix, add a test.

**Why do you want to join us?**
Name something specific about the company's work and connect it to what you have done.

**What are your short-term and long-term goals?**
Honest and tied to the role.

**Current and expected compensation, notice period and joining date?**
State your own facts. Research the range first.

**How do you lead a team delivering several GenAI solutions?**
Shared platform pieces, clear owners, one evaluation standard, prioritise by value and risk. Use a real example.

**How do you handle technical disagreements in a team?**
Agree the decision criteria, test cheaply, decide, record why, and support the outcome.

**Have you deployed in on-prem or restricted environments with customer security limits?**
Answer from experience: constraints, what you changed, result. If not, say so and explain how you would approach it.

**Present the architecture of a real project and defend it.**
Draw the request path, explain each choice and the rejected option, then failure isolation and scale.

**How do you turn customer feedback into product improvements?**
Find the recurring pain, measure it, ship a durable fix, confirm with the customer. Bring two or three stories.
