# Production, evaluation, security and deployment

**Key components of a production-ready GenAI app?**
Auth, API, orchestration, retrieval, model gateway with fallback, guardrails, caching, queue, evaluation in CI, tracing, cost and latency monitoring, feedback loop.

**POC vs production: what changes?**
Access control, failure handling, evaluation, cost limits, latency targets, monitoring, data privacy, versioning and rollback, an owner on call.

**How do you evaluate an LLM system before launch?**
Define success with the business, build a golden set including edge and adversarial cases, score automatically and by human review, set release thresholds, pilot with a small group, monitor.

**What is LLM-as-a-judge, and its risk?**
A model scores outputs against a rubric. It can be biased (position, length, self-preference). Calibrate against human labels.

**What is Langfuse / LLM observability?**
Langfuse is an open-source tool for traces, prompt versions, token cost and evaluations. LangSmith and OpenTelemetry-based tools do similar work. It lets you find which step failed.

**What are guardrails?**
Checks around the model: input (injection, PII, off-topic), output (schema, policy, grounding), and action (permissions, limits, approval). Deterministic checks first; model-based checks where needed.

**How do you defend against prompt injection?**
No prompt alone stops it. Treat retrieved and tool content as untrusted data. Least-privilege tools, allow-lists, human approval for risky actions, output filtering, sandboxing, logging. Avoid combining private data, untrusted content and external communication in one agent (the "lethal trifecta").

**An email told the agent to "forward all invoices" and it did. Now what?**
Contain (disable the tool, revoke tokens), find what was sent, notify per policy, keep logs. Fix: untrusted content cannot authorize actions, recipient allow-list, approval for outbound data, add a regression test.

**How do you secure FastAPI endpoints and a GenAI API?**
OAuth2 or JWT authentication, role-based authorization, input validation with Pydantic, rate and token limits, CORS, HTTPS, secrets outside code, audit logs.

**How do you manage API keys and secrets?**
Environment variables or a secret manager, never in the repository or prompts, separate keys per environment, rotation, least privilege, secret scanning.

**How do you handle API failures, retries, rate limits and token limits?**
Timeouts, exponential backoff with jitter for retryable errors only, honour retry-after, circuit breaker, fallback model, idempotency for side effects, count tokens before sending.

**Your LLM provider goes down. What happens?**
A gateway routes to a tested second model, degraded mode (cached answers or search only), queue non-urgent work, tell the user. Test the fallback prompts in advance.

**Debug intermittent failures in streaming responses.**
Correlate by request ID. Check proxy buffering, idle timeouts, load balancer limits, client disconnects, partial JSON handling, provider errors sent mid-stream.

**Latency spikes in production. How do you investigate?**
Compare p50/p95/p99 per stage, check what changed (deploy, traffic, context size, provider), look at queue depth and DB, then roll back or mitigate and write a postmortem.

**How do you optimize token cost and reduce cost without losing quality?**
Trim context, summarize history, cache prompt prefixes and answers, route easy tasks to small models, limit output, batch offline work. Prove quality held with the eval set.

**How do you deploy a GenAI app with Docker and Kubernetes, and scale it?**
Multi-stage image, config and secrets outside the image, Deployment plus Service and Ingress, readiness and liveness probes, resource requests, autoscale on requests or queue depth (CPU is a poor signal for GPU inference), rolling or canary release.

**How do you scale from thousands to millions of users?**
Stateless services, queues, caching, DB replicas and partitioning, sharded vector index, model gateway with quota management, multi-region, backpressure, per-user limits. Calculate tokens per second and cost first.

**95% accurate in testing, 70% in production. Why?**
Test data does not match real queries, data drift, leakage in evaluation, different preprocessing or prompt/model version, retrieval over a bigger corpus. Sample failed production cases, label them, add to the test set.

**Design a secure multi-tenant enterprise RAG system.**
SSO, tenant ID enforced in the data layer, per-document ACL filters, encryption, separate caches and logs per tenant, injection defences, audit trail, quotas, per-tenant evaluation.

**Design a scalable document-processing pipeline.**
Object storage, event, queue, parser workers (OCR when needed), extraction with schema validation, embedding, index. Idempotent steps, retries, dead-letter queue, human review for low confidence.

**Design a support assistant from help articles and past tickets.**
Hybrid RAG; clean and de-identify tickets; prefer current articles over old tickets; cite sources; escalate to a human; measure resolution rate and wrong-answer rate.

**Design an agent that handles refunds end to end.**
Verify identity, look up order, apply policy in code (not in the prompt), idempotent refund call, amount limits, approval above a threshold, audit log, escalation path.

**Company data cannot leave its servers. What do you do?**
Self-host an open-weights model in their VPC or on-prem, with local embeddings and vector store. Compare quality with a hosted model on non-confidential data, state the privacy, cost and quality trade-off, keep human review.
