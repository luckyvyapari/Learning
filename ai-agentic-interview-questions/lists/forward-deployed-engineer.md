# Forward Deployed Engineer

## 20 FDE questions

Posted on LinkedIn by Madhu K..

### Questions

**1. Explain transformers to a CTO, then an ML engineer**

CTO: "It reads all the words together and learns which matter to each other; here is what that means for your cost and risk." Engineer: self-attention, multi-head, positional encoding, complexity.

**2. Why divide attention scores by root d_k**

Dot products grow in variance with d_k. Large values push softmax to near one-hot, giving tiny gradients. Scaling keeps variance near 1.

**3. BatchNorm vs LayerNorm**

LayerNorm normalizes across features of one token, so it does not depend on batch size or sequence length and behaves the same in training and inference.

**4. KV cache and its limit**

It stores past keys and values so each new token does not recompute them. Memory grows with layers, key-value heads, head size, sequence length and concurrent requests.

**5. 4-bit quantization trade-offs**

About a quarter of fp16 memory and often faster; some quality loss that depends on method and task. Evaluate on your own data.

**6. Prompting, RAG or fine-tuning for a customer**

Prompting first. RAG if the gap is knowledge. Fine-tune if the gap is behaviour and an eval set proves prompting is not enough.

**7. GPU memory to fine-tune a 7B model**

(rough estimates)
Weights in fp16 are about 14 GB. Full fine-tuning with gradients and Adam states needs several times that, often 70-110 GB. LoRA in fp16 about 16-24 GB. QLoRA (4-bit) about 6-12 GB. Depends on batch and sequence length.

**8. Evaluate an LLM system before launch**

Define success with the business, build a golden set including edge and adversarial cases, score automatically and by human review, set release thresholds, pilot with a small group, monitor.

**9. Support assistant from articles and tickets**

Hybrid RAG; clean and de-identify tickets; prefer current articles over old tickets; cite sources; escalate to a human; measure resolution rate and wrong-answer rate.

**10. RAG over 2 million documents with access control**

Async ingestion with queues, ANN index (HNSW or IVF with quantization), sharding by tenant or domain, metadata filtering, caching, and a reranker on a small candidate set. Watch recall as the corpus grows.

**11. Agent that handles refunds**

Verify identity, look up order, apply policy in code (not in the prompt), idempotent refund call, amount limits, approval above a threshold, audit log, escalation path.

**12. Serving a 70B model for 2,000 users**

Ask for concurrency and tokens per request first. Weights about 140 GB in fp16, 70 GB in 8-bit. KV cache is about 0.33 MB per token for a Llama-style 70B in fp16, so 200 concurrent 4k-token requests need about 260 GB. Use vLLM or TensorRT-LLM with continuous batching, multi-GPU, streaming, autoscaling, load test.

**13. Model is hallucinating constantly**

Collect real failing examples, classify (retrieval, data, prompt, model), fix the biggest class, measure, report. Set expectations: reduce and detect, not eliminate.

**14. Customer insists on fine-tuning**

Ask what they expect fine-tuning to fix. Show both on their data with agreed metrics, cost and update effort. Let results decide; do not argue.

**15. Data cannot leave their VPC**

Self-host an open-weights model in their VPC or on-prem, with local embeddings and vector store. Compare quality with a hosted model on non-confidential data, state the privacy, cost and quality trade-off, keep human review.

**16. Executive wants AI with no use case**

Ask about painful workflows, volume, cost of errors, data access and who will use it. Pick one narrow, measurable pilot and define success.

**17. Training loss becomes NaN**

Find the step and batch. Check learning rate, gradient explosion (clip), mixed-precision overflow, bad data (empty labels), log(0) or divide by zero. Resume from a checkpoint and test one change.

**18. 95% in testing, 70% in production**

Test data does not match real queries, data drift, leakage in evaluation, different preprocessing or prompt/model version, retrieval over a bigger corpus. Sample failed production cases, label them, add to the test set.

**19. Email told the agent to forward invoices**

Contain (disable the tool, revoke tokens), find what was sent, notify per policy, keep logs. Fix: untrusted content cannot authorize actions, recipient allow-list, approval for outbound data, add a regression test.

**20. ML system that did not work as expected**

STAR format with your own facts and one number you can defend.

## 12 FDE practice challenges (not verified interview questions)

Posted on LinkedIn by Tobias Weissmann.

### Challenges

**1. Secure multi-tenant enterprise RAG**

SSO, tenant ID enforced in the data layer, per-document ACL filters, encryption, separate caches and logs per tenant, injection defences, audit trail, quotas, per-tenant evaluation.

**2. Reliable tool calling with retries and idempotency**

Generate an idempotency key per intended action and store it with the result. A retry with the same key returns the stored result and does not repeat the side effect (no double refund).

**3. Agent repeatedly invokes the wrong tool**

Look at the exact prompt and tool list. Merge overlapping tools, write when-to-use and when-not-to-use descriptions, route to a smaller tool set, and add the failing cases to an eval set.

**4. Reduce inference cost without losing quality**

Trim context, summarize history, cache prompt prefixes and answers, route easy tasks to small models, limit output, batch offline work. Prove quality held with the eval set.

**5. Agentic workflow with human approval**

Classify actions by risk. Pause before irreversible ones, save a checkpoint, show the approver the exact action and arguments, resume or cancel, and keep an audit log.

**6. Evaluation pipeline for responses**

Golden set, automated scorers and an LLM judge calibrated on human labels, run on each change and on sampled production traffic, with thresholds that block release.

**7. Prevent prompt injection**

No prompt alone stops it. Treat retrieved and tool content as untrusted data. Least-privilege tools, allow-lists, human approval for risky actions, output filtering, sandboxing, logging. Avoid combining private data, untrusted content and external communication in one agent (the "lethal trifecta").

**8. Intermittent streaming failures**

Correlate by request ID. Check proxy buffering, idle timeouts, load balancer limits, client disconnects, partial JSON handling, provider errors sent mid-stream.

**9. Scalable document-processing pipeline**

Object storage, event, queue, parser workers (OCR when needed), extraction with schema validation, embedding, index. Idempotent steps, retries, dead-letter queue, human review for low confidence.

**10. Latency spikes in production**

Compare p50/p95/p99 per stage, check what changed (deploy, traffic, context size, provider), look at queue depth and DB, then roll back or mitigate and write a postmortem.

**11. Ambiguous requirements into a solution**

Restate the problem, name the user and success metric, list assumptions, build a small baseline, show it, iterate.

**12. Present trade-offs to stakeholders**

Two or three options with cost, time, risk and quality; recommend one; say what would change your choice.
