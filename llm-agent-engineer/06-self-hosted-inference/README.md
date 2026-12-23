# Self-hosted inference

Run an open-weight model (such as Llama) on your own machine or server.

| Tool | Best for |
|---|---|
| Ollama | Development, one user, laptops |
| vLLM | Production with many users on NVIDIA or other supported accelerators |
| llama.cpp | Small or CPU machines, GGUF files |

## Ollama

```bash
ollama pull llama3.2
```

```bash
curl http://localhost:11434/v1/chat/completions -d '{"model":"llama3.2","messages":[{"role":"user","content":"Say hi"}]}'
```

## vLLM (not run here; needs a GPU server)

```bash
pip install vllm
```

```bash
vllm serve meta-llama/Llama-3.1-8B-Instruct --host 127.0.0.1 --port 8000 --api-key "$VLLM_API_KEY"
```

Both offer an OpenAI-style API, so the same client code works: change the base URL and model name. Llama models need licence acceptance before download.

## Questions

**Basic:** *Why self-host?* Data stays inside, steady cost at high volume, control. Cost: you run it.

**Moderate:** *Why is vLLM faster under load?* Continuous batching adds new requests to a running batch; paged attention manages the attention cache with less waste.

**Moderate:** *Memory needed?* Weights (about parameters x bytes each: 8B at 2 bytes is about 16 GB) plus cache for running requests.

**Advanced:** *Quantization?* Fewer bits per weight: less memory, maybe lower quality. Measure on your test set.

**Advanced:** *Slow answers?* Check time to first token and tokens per second; queue length; prompt length; add replicas; reuse common prefixes.
