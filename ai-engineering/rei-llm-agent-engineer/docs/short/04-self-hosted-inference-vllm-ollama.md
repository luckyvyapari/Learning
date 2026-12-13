# 04. Self-Hosted Inference: vLLM & Ollama (Short)

- **Goal:** Serve open-weight models (Llama, Qwen) inside your own VPC for data privacy and predictable cost.
- **Tools:** **Ollama** for fast local/lightweight inference & embeddings; **vLLM** (PagedAttention + continuous batching) for high-throughput production GPU serving.
- **Real-world use case:** Keeping sensitive financial/GST documents inside an enterprise VPC while exposing an OpenAI-compatible inference endpoint.
