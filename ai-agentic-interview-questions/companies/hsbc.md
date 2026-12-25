# HSBC

## Data/AI Engineer (3+ years)

Posted on LinkedIn by Shashank Babji.

### Round 1: Python, SQL and data engineering

**1. ETL vs ELT**

ETL transforms before loading, useful when data must be cleaned or masked first. ELT loads raw data and transforms in the warehouse.

**2. SQL: duplicate transactions within 5 minutes**

Use `LAG(created_at) OVER (PARTITION BY account_id, amount, merchant_id ORDER BY created_at)` and keep rows where the gap is 5 minutes or less.

**3. Optimize a slow PySpark job**

Read the Spark UI. Filter and select early, fix skew, broadcast small tables, tune partitions, avoid Python UDFs, cache only reused data.

**4. Partitioning vs bucketing in Spark**

Partitioning splits data into folders by a column so reads can skip them. Bucketing hashes rows into a fixed number of files to reduce shuffles in joins.

**5. Change Data Capture in a banking pipeline**

Read the database log (for example Debezium to Kafka), apply inserts, updates and deletes idempotently, track offsets and handle schema changes.

**6. Data quality validation in production**

Checks for schema, nulls, ranges, uniqueness and freshness; quarantine bad rows; alert with an owner.

**7. Missing values and duplicates in large data**

Find why they are missing; drop or impute, add a missing flag. Check outliers for errors; cap, transform or use robust models. Fit all of this on training data only.

### Round 2: GenAI, cloud and system design

**1. Scalable RAG for internal banking documents**

Async ingestion with queues, ANN index (HNSW or IVF with quantization), sharding by tenant or domain, metadata filtering, caching, and a reranker on a small candidate set. Watch recall as the corpus grows.

**2. Secure sensitive financial data**

Encrypt in transit and at rest, mask or tokenize personal data before the model, private endpoints, least privilege, no training on the data, audit logs and retention rules.

**3. Integrate LLMs with enterprise data**

Connectors for ingestion with permissions kept, retrieval for documents, tools or text-to-SQL with read-only access for structured data.

**4. Optimize inference latency**

- Stream tokens to the user (time-to-first-token matters more than total time).
- Run independent tool calls in parallel.
- Use a smaller model for routing and classification; large model only for final answer.
- Cache embeddings, retrieval results and frequent answers (semantic cache with a similarity threshold).
- Cut retrieved context to top-k with reranking; fewer tokens = faster prefill.
- Keep prompts stable so prompt caching works.

**Correction note:** Do not say "caching everything". Cache only with a freshness TTL and invalidation on source update.

**5. Evaluate responses and reduce hallucinations**

Causes: missing or wrong context, ambiguous prompt, model filling gaps from training data. Fixes: better retrieval, "answer only from context, else say not found", citations, lower temperature for factual tasks, a faithfulness check before returning high-risk answers.

**6. Deploy AI solutions on AWS or Azure**

Managed model service (Bedrock or Microsoft Foundry) or self-hosted on GPU nodes, containers on ECS, EKS or AKS, private networking, secret manager, logging and autoscaling.

**7. Monitor latency, performance and cost**

Trace each request with model, tokens, latency and cost. Dashboard p95 latency, error rate and cost per task. Sample answers for automated and human scoring. Alert on drift.

**8. AI solution to automate banking workflows**

Pick a bounded task, deterministic workflow with model steps for reading and drafting, rules in code, human approval for decisions, audit trail.
