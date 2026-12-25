# Infosys

## AI Engineer (3+ years)

Posted on LinkedIn by Priti Bhardwaj.

### Round 1: Technical

**1. Azure OpenAI and Copilot Studio in enterprise apps**

Answer from experience. Azure OpenAI gives models inside Azure controls; Copilot Studio builds low-code agents connected to company data and Microsoft 365.

**2. End-to-end RAG workflow**

Retrieve relevant passages at query time and put them in the prompt. Flow: ingest, chunk, embed, store; then embed query, retrieve, rerank, generate with citations. It adds private or fresh knowledge and reduces hallucination, but does not remove it.

**3. Ingest PDFs, Word and scanned documents**

Detect page type first. Digital text: layout-aware parser. Scanned: OCR. Tables: extract as Markdown or HTML and keep each table whole. Charts and images: caption with a vision model and index the caption with a link to the image. Keep document, page and section metadata. Spot-check parsed output; most bad answers start here.

**4. Chunking strategies and selection**

Recursive or semantic chunking with a target size (for example 400-800 tokens) and overlap (10-15%). Split on structure first (headings, paragraphs), keep tables and code blocks whole, and attach the heading path as metadata. Choice depends on document type; tune by measuring retrieval recall on the eval set.

**5. Embedding models and efficient retrieval**

Language and domain fit, retrieval quality on your own data, dimension size, maximum input length, cost, latency and whether data may leave your servers.

**6. Walk through your RAG project**

Use the STAR format: Situation (problem and users), Task (your responsibility), Action (your design and code: pipeline, graph, retrieval, deploy), Result (numbers you can defend). Name one real challenge and how you solved it (for example: slow retrieval fixed by HNSW tuning and reranking top-20 to top-5). Do not claim work you did not do.

**7. Python to build and deploy GenAI apps**

Containerize the API (Docker), run behind a load balancer on Kubernetes or a managed container service, with health checks. Keep prompts and model names versioned in config. Use async workers (Celery/RQ or Horizon-style queues) for long tasks; stream responses to the client. Add retries with backoff for model API errors, timeouts, rate limits and a fallback model. Roll out with canary releases and keep the eval suite in CI.

**8. Transformer and self-attention**

Tokens become embeddings plus position information. Self-attention lets each token weigh the others, followed by feed-forward layers with residuals and normalization. Attention captures long-range context and runs in parallel. Encoder-only (BERT), decoder-only (GPT), encoder-decoder (T5).

### Round 2: Managerial

**1. Projects and technical challenges**

STAR format with your own facts and one number you can defend.

**2. Architecture decisions and trade-offs**

Two or three options with cost, time, risk and quality; recommend one; say what would change your choice.

**3. Inference latency and memory optimization**

Continuous batching, KV and prefix caching, quantization, speculative decoding, shorter prompts, smaller or distilled models. Name the ones you measured and the effect.
