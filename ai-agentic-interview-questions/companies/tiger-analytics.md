# Tiger Analytics

## AI Engineer (3-5 years)

Posted on LinkedIn by Akash Melkunde.

### Round 1: Python, DSA and ML

**1. Process millions of records with little memory**

Stream with generators, process in chunks, use efficient types or Polars/Arrow, push work to the database.

**2. Decorators, generators, multiprocessing, multithreading**

Threads for I/O waits. Processes for CPU-bound work in standard CPython, at the cost of memory and data transfer.

**3. Class imbalance in production**

Right metric, class weights, resampling or SMOTE on the training split only, threshold tuning.

**4. Metrics when false positives and negatives matter**

Price each error. Costly false negatives favour recall, costly false positives favour precision; tune the threshold on expected cost.

**5. Identify and fix overfitting**

Training score far above validation. Add data, regularize, simplify, stop early, cross-validate, check for leakage.

### Round 2: GenAI, RAG and LLMs

**1. End-to-end RAG architecture and optimizing each part**

Fix parsing, then chunking, then add hybrid search, metadata filters, reranking and query rewriting. Change one thing at a time and measure Recall@k on a labelled set.

**2. Complex PDFs with tables, images and scans**

Detect page type first. Digital text: layout-aware parser. Scanned: OCR. Tables: extract as Markdown or HTML and keep each table whole. Charts and images: caption with a vision model and index the caption with a link to the image. Keep document, page and section metadata. Spot-check parsed output; most bad answers start here.

**3. Deploy RAG with FastAPI, Docker, Kubernetes**

Multi-stage image, config and secrets outside the image, Deployment plus Service and Ingress, readiness and liveness probes, resource requests, autoscale on requests or queue depth (CPU is a poor signal for GPU inference), rolling or canary release.

**4. CI/CD, versioning, monitoring and rollback**

Version prompts, model names, index and code together. CI runs tests and the eval set with a pass threshold. Release by canary and keep the previous version ready.

**5. Evaluate RAG: faithfulness, relevancy, precision, recall**

Retrieval: Recall@k, Precision@k, MRR, nDCG. Answer: faithfulness, answer relevance, correctness against a reference. Also latency and cost. Use RAGAS or a custom LLM judge, calibrated against human labels.

**6. Multi-agent orchestration with LangGraph**

Patterns: supervisor (one router agent delegates to specialists), pipeline (planner -> researcher -> writer), or peer handoff. Communicate through shared typed state in the graph, not free-text chat between agents, so messages are structured and traceable. Give each agent a narrow role, its own tools, and a step limit. Log every handoff. Start with the fewest agents that solve the task; more agents = more latency and cost.

**7. Monitor hallucinations and retrieval failures**

Trace each request with model, tokens, latency and cost. Dashboard p95 latency, error rate and cost per task. Sample answers for automated and human scoring. Alert on drift.

**8. Temperature, top-k and top-p**

Temperature scales randomness. Top-k samples from the k most likely tokens. Top-p samples from the smallest set whose probability reaches p. Use low values for factual tasks.

**9. Inference latency and cost for thousands of users**

Async I/O, stateless replicas, queues for long work, connection pools, provider quota management and backpressure.
