# Rag Failure Scenarios

## 5 RAG failure scenarios

Posted on LinkedIn by Naresh Edagotti.

### Questions

**1. RAG suddenly gives wrong answers**

What changed: documents, index, embedding model, prompt or LLM version. Replay failing queries and inspect retrieved chunks. Prove the cause by reverting that one change and re-running the eval set.

**2. Relevant documents but poor answers**

Context order or truncation, too much noise, chunks missing surrounding detail, a weak prompt, conflicting sources, or a model that is too small for the task.

**3. Did better embeddings improve the system**

Same labelled set, before and after: recall@k, MRR, nDCG, then faithfulness and answer correctness, plus latency and cost.

**4. Answer needs 5 documents**

Break the question into sub-queries, retrieve for each, deduplicate. Keep version and date metadata, filter superseded documents, prefer the authoritative source and tell the user when sources disagree.

**5. 10,000 to 1 million documents**

Async ingestion with queues, ANN index (HNSW or IVF with quantization), sharding by tenant or domain, metadata filtering, caching, and a reranker on a small candidate set. Watch recall as the corpus grows.
