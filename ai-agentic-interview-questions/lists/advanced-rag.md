# Advanced Rag

## 15 advanced RAG questions

Posted on LinkedIn by Chandra Sekhar.

### Questions

**1. Corrective RAG**

A retrieval evaluator grades the retrieved documents. Good ones are filtered and refined; poor ones trigger another source such as web search; ambiguous cases use both. It stops bad context from reaching the generator.

**2. RAG Fusion**

Generate several variants of the query, retrieve for each, merge rankings with Reciprocal Rank Fusion. More recall, more latency and cost.

**3. Modular RAG**

RAG built from swappable modules (router, rewriter, retriever, reranker, memory, generator) with flows that can branch and loop, instead of one fixed pipeline.

**4. ColBERT and late interaction**

It keeps one embedding per token. Score = for each query token, the best match among document tokens (MaxSim), summed. More precise than one vector per chunk, but the index is much larger.

**5. How FLARE decides to retrieve**

It drafts the next sentence. If the draft has low-probability tokens, it uses that draft to form a query, retrieves, and regenerates the sentence.

**6. Cache-Augmented Generation**

Load the whole knowledge base into a long context and reuse the cached prefix. Good for small, stable corpora. Poor for large, changing or per-user data.

**7. Adaptive retrieval**

A classifier or the model decides per query: no retrieval, single retrieval, or multi-step retrieval. Saves cost on easy questions.

**8. Federated RAG**

Query several sources where they live, each with its own access rules, then merge and rerank. Hard parts: score comparability, latency and partial failure.

**9. Iterative query refinement**

Retrieve, check what is still missing, rewrite the query, retrieve again, with a step limit.

**10. PlanRAG**

The model writes a plan of what data it needs, retrieves according to the plan, and re-plans if needed. Aimed at decision-making questions.

**11. InstructRAG**

The name is used by more than one paper, so say which you mean. The shared idea is using instructions or reasoning steps to guide how retrieved content is used. In an interview, it is fine to say the term is not standardized.

**12. Knowledge graph instead of RAG**

When questions depend on relationships and multi-hop links ("which customers use a product that depends on service X"). Graphs cost more to build and maintain; often used together with vector search (GraphRAG).

**13. When RAG is unnecessary**

Small static content (put it in the prompt), general-knowledge tasks, pure transformation tasks, exact lookups (use SQL or an API).

**14. Tight vs loose coupling**

Loose: swap and debug each part, simple to run, but the retriever does not learn what helps the generator. Tight (joint training or model-driven retrieval): can be more accurate, harder to train, debug and replace.

**15. Vision-RAG**

Embed page images with a multimodal retriever (for example ColPali-style), retrieve pages, and give the images to a vision model. Keeps layout and charts; uses more storage and tokens than text.
