# Enterprise Financial Document & Agent Platform (REI LLM/Agent Reference Project)

A reference architecture, runnable Python/FastAPI prototype, and **4-format study guide** (`long`, `short`, `hinglish/long`, `hinglish/short`) covering every core requirement of an **LLM / Agent Engineer** role (inspired by Reliance Enterprise Intelligence's stack).

---

## Architecture

```text
PDF / Invoice / Query
        │
        ▼
  FastAPI Gateway (Pydantic Validation)
        │
        ├──► Document Extractor (PDF/OCR -> Structured JSON)
        ├──► Model Router (Small/Cheap vs Large Model by complexity)
        ├──► Self-Hosted Inference (vLLM / Ollama) or Hosted LLM
        ├──► Agent Loop (Tool Calling + Retrieval + Guardrails)
        │
        ├──► Tracing (OpenTelemetry / LangSmith / MLflow)
        └──► Offline & CI Evals (Golden Set + Ragas / DeepEval)
```

---

## Runnable Starter Code (`src/` & `tests/`)

- [`pyproject.toml`](./pyproject.toml) — Package metadata, dependencies, and pytest configuration.
- [`src/app.py`](./src/app.py) — FastAPI service with Pydantic schema validation, GSTIN/arithmetic verification, cost-aware model routing, and trace spans.
- [`src/eval_runner.py`](./src/eval_runner.py) — Golden-dataset evaluation runner checking extraction accuracy and latency before release.
- [`tests/test_app.py`](./tests/test_app.py) — `pytest` unit tests for valid extraction, math-mismatch rejection, GSTIN validation, and model routing.

---

## Topic-Wise Guides (Long, Short, Hinglish Long, Hinglish Short)

| # | Topic | English | Hinglish |
|---|---|---|---|
| 01 | **Agent Tracing & Observability** (OpenTelemetry, MLflow, LangSmith) | [long](./docs/long/01-agent-tracing-and-observability.md) · [short](./docs/short/01-agent-tracing-and-observability.md) | [hinglish-long](./docs/hinglish/long/01-agent-tracing-and-observability.md) · [hinglish-short](./docs/hinglish/short/01-agent-tracing-and-observability.md) |
| 02 | **LLM Evaluation Frameworks** (Golden Sets, Ragas, DeepEval) | [long](./docs/long/02-llm-evaluation-frameworks.md) · [short](./docs/short/02-llm-evaluation-frameworks.md) | [hinglish-long](./docs/hinglish/long/02-llm-evaluation-frameworks.md) · [hinglish-short](./docs/hinglish/short/02-llm-evaluation-frameworks.md) |
| 03 | **Model Routing (Cost vs Accuracy)** | [long](./docs/long/03-model-routing-cost-and-accuracy.md) · [short](./docs/short/03-model-routing-cost-and-accuracy.md) | [hinglish-long](./docs/hinglish/long/03-model-routing-cost-and-accuracy.md) · [hinglish-short](./docs/hinglish/short/03-model-routing-cost-and-accuracy.md) |
| 04 | **Self-Hosted Inference (vLLM & Ollama)** | [long](./docs/long/04-self-hosted-inference-vllm-ollama.md) · [short](./docs/short/04-self-hosted-inference-vllm-ollama.md) | [hinglish-long](./docs/hinglish/long/04-self-hosted-inference-vllm-ollama.md) · [hinglish-short](./docs/hinglish/short/04-self-hosted-inference-vllm-ollama.md) |
| 05 | **Document Extraction (Indian Invoices & Statements)** | [long](./docs/long/05-document-extraction-indian-invoices.md) · [short](./docs/short/05-document-extraction-indian-invoices.md) | [hinglish-long](./docs/hinglish/long/05-document-extraction-indian-invoices.md) · [hinglish-short](./docs/hinglish/short/05-document-extraction-indian-invoices.md) |
| 06 | **Prompt-to-Agent & Indian-Language Voice** | [long](./docs/long/06-prompt-to-agent-and-voice-indian-languages.md) · [short](./docs/short/06-prompt-to-agent-and-voice-indian-languages.md) | [hinglish-long](./docs/hinglish/long/06-prompt-to-agent-and-voice-indian-languages.md) · [hinglish-short](./docs/hinglish/short/06-prompt-to-agent-and-voice-indian-languages.md) |
