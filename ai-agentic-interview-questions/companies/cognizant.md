# Cognizant

## Full Stack AI Engineer (0-2 years)

Posted on LinkedIn by vaibhav sable, Raghavendar Gunda.

### Round 1: GenAI

**1. Introduce yourself and your AI projects**

One minute: current role, two relevant projects with your part and a result, why this role.

**2. Generative AI vs traditional ML**

Traditional ML mostly predicts a label or number. Generative AI produces new content such as text, code or images from patterns learned on large data.

**3. End-to-end RAG pipeline**

Retrieve relevant passages at query time and put them in the prompt. Flow: ingest, chunk, embed, store; then embed query, retrieve, rerank, generate with citations. It adds private or fresh knowledge and reduces hallucination, but does not remove it.

**4. Chunking strategies per use case**

Recursive or semantic chunking with a target size (for example 400-800 tokens) and overlap (10-15%). Split on structure first (headings, paragraphs), keep tables and code blocks whole, and attach the heading path as metadata. Choice depends on document type; tune by measuring retrieval recall on the eval set.

**5. Embedding models and vector databases used**

Language and domain fit, retrieval quality on your own data, dimension size, maximum input length, cost, latency and whether data may leave your servers.

**6. Agentic AI vs traditional RAG**

RAG is a retrieval pattern, often one fixed pass. An agent decides the steps: whether to retrieve, which tool, whether to try again. Agentic RAG is retrieval inside that loop. Use it for multi-step questions; it costs more latency and tokens.

**7. AI agent vs multi-agent system**

Single: one loop, one context, easier to test. Multi: separate roles, tools and contexts, with coordination cost. Start single.

**8. Prompting and preventing malicious prompts**

Treat input as untrusted: injection detection, separation of instructions and data, least-privilege tools, output checks and approval for risky actions.

**9. Identify and reduce hallucinations**

Causes: missing or wrong context, ambiguous prompt, model filling gaps from training data. Fixes: better retrieval, "answer only from context, else say not found", citations, lower temperature for factual tasks, a faithfulness check before returning high-risk answers.

**10. Deploy a GenAI app to the cloud**

Managed model service (Bedrock or Microsoft Foundry) or self-hosted on GPU nodes, containers on ECS, EKS or AKS, private networking, secret manager, logging and autoscaling.

### Round 2: Coding and problem solving

**1. First non-repeating character**

Count with collections.Counter, then return the first character whose count is 1. O(n).

**2. Longest common subsequence**

Dynamic programming: dp[i][j] is dp[i-1][j-1]+1 on a match, else the larger of dp[i-1][j] and dp[i][j-1]. O(m*n) time.

**3. Python generators**

Use `yield` to produce values one at a time, saving memory; useful for token streaming.

**4. A stack problem**

The post does not name it. Practise valid parentheses, next greater element and min stack.

**5. Architecture of a deep learning project**

Use the STAR format: Situation (problem and users), Task (your responsibility), Action (your design and code: pipeline, graph, retrieval, deploy), Result (numbers you can defend). Name one real challenge and how you solved it (for example: slow retrieval fixed by HNSW tuning and reranking top-20 to top-5). Do not claim work you did not do.

**6. Why that model and metric**

Start from the business cost of errors and the data size. Compare against a simple baseline with cross-validation.

**7. Transformers over LSTMs**

They process tokens in parallel, capture long-range links through attention and scale better with data and hardware.

**8. CNN architecture**

Convolution layers learn local patterns, activations add non-linearity, pooling shrinks the map, and final layers classify.
