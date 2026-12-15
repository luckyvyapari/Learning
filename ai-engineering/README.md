# AI Engineering Hub

A central place in `Learning` to explore AI Engineering concepts, architecture patterns, production checklists, and interview guides.

> **Related Repository:** Dedicated term-by-term STE notes and AI job-demand reports live in [`luckyvyapari/ai-engineering`](https://github.com/luckyvyapari/ai-engineering).

---

## Core Guides (In This Folder)

| # | Guide | What It Covers |
|---|---|---|
| 01 | [LLM Fundamentals & Inference](./01-llm-fundamentals-and-inference.md) | Tokens, context windows, sampling, structured outputs, TTFT/TPOT latency, KV cache, routing |
| 02 | [Prompt & Context Engineering](./02-prompt-engineering-and-context.md) | System prompts, few-shot, CoT, context budgets, compaction, prompt injection defense |
| 03 | [RAG & Hybrid Search](./03-rag-and-vector-search.md) | Chunking strategies, embeddings, BM25 + dense hybrid search, reranking, grounding & citations |
| 04 | [AI Agents & Agent Harness](./04-ai-agents-and-harness.md) | Tool-calling loops, agent harness, sandboxing, MCP, memory, human-in-the-loop, failure modes |
| 04a | [Agent Harness (Deep Dive & Interview Prep)](./harness/) | Complete harness architecture, core loop, Coding-Agent CLI blueprint, and [`harness/interview/`](./harness/interview/) Q&As from `live-interview-question-answer` |
| 04b | [Agentic Workflow Fundamentals (Hinglish)](./agentic-workflow-fundamentals.md) | End-to-end Hinglish guide: Agentic AI, LangChain, LangGraph, MCP, RAG, memory, multi-agent systems, evals & deployment |
| 04c | [Model Context Protocol (MCP)](./mcp.md) | REST API vs MCP mental model, primitives, and end-to-end Python MCP server + AI client code example |
| 05 | [Evals, Observability & Guardrails](./05-evals-observability-and-guardrails.md) | Golden datasets, deterministic vs LLM-as-judge evals, tracing, cost/latency metrics, safety guardrails |
| 06 | [Production AI System Design](./06-production-ai-system-design.md) | Streaming (SSE), async queues, model fallbacks, semantic caching, RAG vs fine-tuning vs prompting |
| 07 | [LLM Eval & Tracing Tools](./07-llm-eval-and-tracing-tools.md) | Ragas, DeepEval, MLflow Evaluate, MLflow Tracing, LangSmith: what, when, comparison, working examples |

## Runnable Projects

| Project | What It Is |
|---|---|
| [`rei-llm-agent-engineer/`](./rei-llm-agent-engineer/) | GST invoice extraction: model cascade (llama3.2 → phi4), code-level validation (GSTIN check digit, arithmetic, grounding), OpenTelemetry tracing, 60-case golden-set release gate, tool-calling triage agent |
| [`llm-eval-tracing-tools/`](./llm-eval-tracing-tools/) | The same invoices scored and traced with Ragas, DeepEval, MLflow and LangSmith, all running locally on Ollama |

---

## Existing AI Engineering Resources in `Learning`

- **Topic Index (Interview Q&A):** [`live-interview-question-answer/by-topic/ai-llm-agents.md`](../live-interview-question-answer/by-topic/ai-llm-agents.md)
- **System Design & Architecture Guides:**
  - [LLM Pipelines, Python Concurrency & Document Pipeline](../live-interview-question-answer/2026-06-19-architecture-round-llm-pipelines-python-concurrency-document-pipeline/long/2026-06-19-architecture-round-llm-pipelines-python-concurrency-document-pipeline-long.md)
  - [LangChain vs LangGraph, Security, Queues & Scaling](../live-interview-question-answer/2026-08-21-ai-full-stack-vendor-screen-langchain-vs-langgraph-security-queues-and-scaling/long/2026-08-21-ai-full-stack-vendor-screen-langchain-vs-langgraph-security-queues-and-scaling-long.md)
  - [Agentic Alerts, Evals, RAG & Agent Harness](../live-interview-question-answer/2026-09-03-ai-startup-intro-call-agentic-alerts-evals-rag-and-agent-harness/long/2026-09-03-ai-startup-intro-call-agentic-alerts-evals-rag-and-agent-harness-long.md)
  - [Agent Harness, Hallucination, Jailbreak & Go Security](../live-interview-question-answer/2026-12-11-ai-full-stack-screen-agent-harness-hallucination-jailbreak-and-go-security/long/2026-12-11-ai-full-stack-screen-agent-harness-hallucination-jailbreak-and-go-security-long.md)
  - [Take-Home Review: LLM Guardrails & Scaling](../live-interview-question-answer/2026-09-23-take-home-review-llm-guardrails-and-scaling/long/2026-09-23-take-home-review-llm-guardrails-and-scaling-long.md)
  - [Designing a Coding Agent CLI](../live-interview-question-answer/2026-08-25-ai-engineer-screen-alert-latency-story-and-designing-a-coding-agent-cli/long/2026-08-25-ai-engineer-screen-alert-latency-story-and-designing-a-coding-agent-cli-long.md)
  - [Media Analysis System Design (3 AI Models)](../live-interview-question-answer/2026-07-13-system-design-media-analysis/long/2026-07-13-system-design-media-analysis-long.md)
- **Prompts Collection:** [`prompts/`](../prompts/)

---

## Learning Path (Recommended Order)

1. Start with **01 LLM Fundamentals** and **02 Prompt & Context Engineering** to understand model behavior and token/latency mechanics.
2. Read **03 RAG & Hybrid Search** for grounding models on private/fresh data.
3. Move to **04 AI Agents & Agent Harness** for tool use, loops, and execution safety.
4. Master **05 Evals, Observability & Guardrails** — the difference between a demo and production. Then run the tools yourself with **07 LLM Eval & Tracing Tools**.
5. Tie everything together in **06 Production AI System Design** and test yourself with the [AI/LLM/Agents Interview Index](../live-interview-question-answer/by-topic/ai-llm-agents.md).
