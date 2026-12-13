# 04. Self-Hosted Inference: vLLM & Ollama (Long)

## Why Self-Host Open-Weight Models
Enterprises with strict data residency (DPDP Act, banking, tax) or predictable high volume often cannot send sensitive financial documents to external third-party LLM APIs. Self-hosting open-weight models (e.g., Llama, Qwen, Mistral) keeps data inside the VPC and lowers marginal cost at scale.

## Ollama vs vLLM
- **Ollama:** Best for local development, rapid prototyping, and lightweight single-node embedding/LLM services (easy `ollama pull`, OpenAI-compatible HTTP API).
- **vLLM:** Production-grade GPU serving engine built on **PagedAttention** and **continuous batching**—delivers high throughput (many concurrent requests on the same GPU), tensor parallelism across multiple GPUs, and an OpenAI-compatible `/v1/chat/completions` endpoint.

## Real-World Use Case
Running a self-hosted **Ollama** pipeline for internal vector embeddings/semantic search in dev/mid-scale workloads, and deploying **vLLM** on VPC GPUs to serve Llama models for sensitive financial narration without data leaving the enterprise network.
