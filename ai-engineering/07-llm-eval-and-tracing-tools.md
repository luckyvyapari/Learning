# 07 · LLM Eval & Tracing Tools: Ragas, DeepEval, MLflow, LangSmith

What each tool is, when to pick it, and a working example of each. Every example runs on the same task (reading Indian GST invoices) and the same golden cases, so you can compare the tools directly.

> **Runnable code:** [`llm-eval-tracing-tools/`](./llm-eval-tracing-tools/) · **System under test:** [`rei-llm-agent-engineer/`](./rei-llm-agent-engineer/) · **Background:** [05 Evals, Observability & Guardrails](./05-evals-observability-and-guardrails.md)

---

## 1. The two jobs

| Job | Question it answers | Tools |
|---|---|---|
| **Evaluation** | "Is the output good? Did quality drop since the last release?" | Ragas, DeepEval, MLflow Evaluate, LangSmith Evaluate |
| **Tracing (observability)** | "What exactly happened inside this one request, step by step, and why?" | MLflow Tracing, LangSmith, OpenTelemetry (Langfuse, Phoenix, Jaeger) |

Evaluation looks at **many requests** and gives scores. Tracing looks at **one request** and gives a timeline. A production team needs both: evals tell you *that* something broke, and traces tell you *where*.

---

## 2. One-line summary of each tool

| Tool | Made by | Type | One line | Runs where | Needs |
|---|---|---|---|---|---|
| **Ragas** | Exploding Gradients (open source) | Python library | Ready-made quality metrics for RAG and LLM output, many of them LLM-as-judge | Your machine | A judge LLM (local Ollama works) |
| **DeepEval** | Confident AI (open source) | Python library + pytest plugin | Write LLM checks as unit tests; `assert_test` fails CI when a score drops | Your machine / CI | A judge LLM for LLM metrics (Ollama works) |
| **MLflow Evaluate** | Databricks (open source) | Part of MLflow | Runs scorers over a dataset and **stores each run** for side-by-side comparison | Your machine (`sqlite`) or a server | Nothing extra |
| **MLflow Tracing** | Databricks (open source) | Part of MLflow | Records every step of an agent (LLM, tool, retrieval) as a span tree, viewable in the MLflow UI | Your machine or a server | Nothing extra; speaks OpenTelemetry |
| **LangSmith** | LangChain Inc. (SaaS) | Hosted platform + SDK | Tracing, datasets, experiments and a prompt playground in one cloud UI | smith.langchain.com (self-host is enterprise only) | Free account + API key; data leaves your machine |

---

## 3. Key words

| Word | Meaning |
|---|---|
| **Golden set** | A fixed list of inputs with known correct outputs. Our set has 60 invoices; the examples use 12. |
| **Deterministic metric** | Scored by code: exact match, regex, arithmetic. Fast, free, never flaky. Use it first. |
| **LLM-as-judge** | A second (stronger) model grades the output against criteria. Use it for things code cannot check, such as "was any value invented?" |
| **Faithfulness / groundedness** | Is every claim in the output supported by the source text? This catches *invented* values, not *missing* ones. |
| **GEval** | DeepEval's metric where you write the criteria in plain English and a judge scores 0–1. |
| **Scorer** | MLflow's name for a metric function: `(inputs, outputs, expectations) -> value`. |
| **Run / experiment** | One stored evaluation (MLflow run, LangSmith experiment) with params + metrics, kept for comparison. |
| **Trace / span** | A trace is one request. A span is one step inside it (LLM call, tool call), with inputs, outputs, tokens and time. |
| **Span type** | A label such as `AGENT`, `CHAT_MODEL`, `TOOL`, `RETRIEVER`, so the UI can draw and filter steps. |

---

## 4. Ragas

| Aspect | Detail |
|---|---|
| What | A library of quality metrics. Best known for RAG: faithfulness, answer relevancy, context precision and context recall. It also has non-LLM metrics: ExactMatch, StringPresence, BLEU, ROUGE. |
| How LLM metrics work | **Faithfulness:** (1) the judge splits the answer into atomic claims; (2) for each claim it asks "does the context support this?"; (3) score = supported ÷ total. |
| When to use | RAG systems; checking that generated text sticks to source documents; quick research comparisons. |
| Strengths | Well-known, research-backed metric definitions; a fast start; works with any OpenAI-compatible judge. |
| Weaknesses | LLM metrics are slow (≈25 s per invoice with a local 14B judge) and can be noisy; the API changed a lot between 0.1 → 0.2 → 0.4; not a test runner. |
| Our file | [`01_ragas_eval.py`](./llm-eval-tracing-tools/01_ragas_eval.py) |

```python
from openai import AsyncOpenAI
from ragas.llms import llm_factory
from ragas.metrics.collections import ExactMatch, Faithfulness, StringPresence

judge = llm_factory("phi4", client=AsyncOpenAI(base_url="http://localhost:11434/v1", api_key="ollama"),
                    mode=instructor.Mode.JSON)
faithfulness = Faithfulness(llm=judge)

score = (await faithfulness.ascore(
    user_input="Extract the supplier GSTIN, invoice number, date, subtotal, taxes and total.",
    response="The supplier GSTIN is 27AAPFU0939F1ZV. The grand total is 11800.0.",
    retrieved_contexts=[invoice_text],
)).value          # 1.0 = every claim is in the invoice
```

**Gotchas found while building it**

| Gotcha | Fix |
|---|---|
| `score()` (sync) makes a new event loop on each call. The async client then fails with `Event loop is closed`. | Use one `asyncio.run(main())` and `await metric.ascore(...)` for every metric. |
| Faithfulness stayed **1.0** when the model *left out* the invoice number. | Faithfulness measures invented values only. Pair it with a deterministic completeness metric (ExactMatch / field accuracy). |

---

## 5. DeepEval

| Aspect | Detail |
|---|---|
| What | "pytest for LLMs". You build `LLMTestCase(input, actual_output, expected_output, ...)` and call `assert_test(case, [metrics])`. It has 30+ built-in metrics (GEval, hallucination, answer relevancy, tool correctness, and more), and you can write custom metrics. |
| When to use | A **release gate in CI**: block a merge when quality drops. Teams that already think in unit tests. |
| Strengths | Feels like normal tests; the failure message includes the judge's **reason**; custom metrics are easy; local judge via `OllamaModel`. |
| Weaknesses | It sends telemetry by default (set `DEEPEVAL_TELEMETRY_OPT_OUT=YES`); the hosted dashboard (Confident AI) is a paid upsell; LLM metrics are slow and slightly non-deterministic. |
| Our file | [`02_deepeval_test.py`](./llm-eval-tracing-tools/02_deepeval_test.py) |

```python
from deepeval import assert_test
from deepeval.metrics import GEval
from deepeval.models import OllamaModel
from deepeval.test_case import LLMTestCase, SingleTurnParams

no_invented_value = GEval(
    name="No invented value",
    criteria="Every non-null value in the actual output must appear in the invoice in the input. "
             "The supplier GSTIN must be the seller's, not the buyer's.",
    evaluation_params=[SingleTurnParams.INPUT, SingleTurnParams.ACTUAL_OUTPUT],
    model=OllamaModel(model="phi4"), threshold=0.7)

def test_invoice(row):
    case = LLMTestCase(input=row["text"], actual_output=json.dumps(row["predicted"]),
                       expected_output=json.dumps(row["expected"]))
    assert_test(case, [FieldAccuracy(threshold=0.8), no_invented_value])   # custom + LLM metric
```

**A failure as it actually prints** (small model, `table_intra-0`):

> `No invented value [GEval] (score: 0.6, threshold: 0.7) … the subtotal, CGST, and SGST values are missing (null) in the actual output …`

---

## 6. MLflow Evaluate

| Aspect | Detail |
|---|---|
| What | `mlflow.genai.evaluate(data, scorers, predict_fn=None)` runs scorers over a dataset and logs everything to an MLflow **run**: params, aggregate metrics, and per-row results as traces. |
| When to use | Comparing models and prompts over time ("v1 prompt + llama3.2 vs v2 prompt + phi4"); teams already on Databricks/MLflow for classic ML. |
| Strengths | Open source; everything is stored and comparable in a UI; scorers are plain Python functions; it can also wrap Ragas and DeepEval metrics (`mlflow.genai.scorers.ragas`, `.deepeval`); the same tool does tracing. |
| Weaknesses | Heavier install; the GenAI API is new and still moving (MLflow 3.x); built-in LLM judges default to hosted models. |
| Our file | [`03_mlflow_evaluate.py`](./llm-eval-tracing-tools/03_mlflow_evaluate.py) |

```python
import mlflow
from mlflow.entities import Feedback
from mlflow.genai.scorers import scorer

@scorer
def decision_correct(outputs, expectations) -> Feedback:
    ok = outputs["decision"] == expectations["decision"]
    return Feedback(value=ok, rationale=f"expected {expectations['decision']}, got {outputs['decision']}")

mlflow.set_tracking_uri("sqlite:///outputs/mlflow.db")
with mlflow.start_run(run_name="extract-llama3.2"):
    mlflow.log_params({"model": "llama3.2", "prompt_version": "v2"})
    result = mlflow.genai.evaluate(data=rows, scorers=[decision_correct, key_field_accuracy])
print(result.metrics)   # {'decision_correct/mean': 0.75, ...}
```

Data rows look like `{"inputs": {...}, "outputs": {...}, "expectations": {...}}`. View them with `mlflow ui --backend-store-uri sqlite:///outputs/mlflow.db`.

---

## 7. MLflow Tracing

| Aspect | Detail |
|---|---|
| What | Captures each request as a tree of spans. Use `@mlflow.trace`, `mlflow.start_span(...)`, or one-line autolog for OpenAI, LangChain, LlamaIndex and others. It is built on OpenTelemetry. |
| When to use | Debugging agents ("why did it approve this?"), latency and token hot spots, audit trails. |
| Strengths | Open source, local, no account; typed spans (AGENT, CHAT_MODEL, TOOL); traces link to eval runs; OTel-compatible. |
| Weaknesses | Async trace logging needs care in short scripts (we set `MLFLOW_ENABLE_ASYNC_TRACE_LOGGING=false`); the UI is less polished than LangSmith's for prompt iteration. |
| Our file | [`04_mlflow_tracing.py`](./llm-eval-tracing-tools/04_mlflow_tracing.py) |

```python
@mlflow.trace(name="invoice_triage", span_type=SpanType.AGENT)
def triage(documents): ...

class TracedOllama(OllamaClient):
    def chat(self, model, messages, **kw):
        with mlflow.start_span(name=f"chat {model}", span_type=SpanType.CHAT_MODEL) as span:
            span.set_inputs({"model": model, "messages": messages})
            resp = super().chat(model, messages, **kw)
            span.set_outputs({"content": resp.content, "tool_calls": resp.tool_calls})
            return resp
```

**What the trace showed on a real run:**

```text
- invoice_triage [AGENT]
  - chat llama3.2 [CHAT_MODEL]        -> calls extract_invoice for both docs
  - extract_invoice [TOOL]
    - chat llama3.2 [CHAT_MODEL]
  - extract_invoice [TOOL]
    - chat llama3.2 [CHAT_MODEL]
  - chat llama3.2 [CHAT_MODEL]        -> final text: "Document INV-A has been approved."
```

The final message *says* INV-A was approved, but the trace shows **no `approve_invoice` tool span**. The 3B model claimed an action it never took. The agent's code-level safety net sent both invoices to human review. Without the trace, the summary text alone would have misled you. This is the core reason to trace agents.

---

## 8. LangSmith

| Aspect | Detail |
|---|---|
| What | A hosted platform from the LangChain company: traces, datasets, experiments (evaluations), annotation queues, prompt hub and playground. The SDK works **without LangChain**: `@traceable` wraps any function. |
| When to use | Teams on LangChain/LangGraph; teams that want a polished hosted UI with no infrastructure; prompt iteration with non-engineers. |
| Strengths | Best-in-class trace UI; dataset + experiment comparison; online evaluators on production traffic; it is the tool job ads name most often. |
| Weaknesses | SaaS: data goes to their cloud (a data-residency issue for Indian financial data under the DPDP Act; self-hosting is enterprise only); per-trace pricing above the free tier; vendor lock-in. |
| Our file | [`05_langsmith.py`](./llm-eval-tracing-tools/05_langsmith.py). It runs fully offline (`upload_runs=False`) without a key, and uploads when `LANGSMITH_API_KEY` is in `.env`. |

```python
from langsmith import Client, evaluate, traceable

@traceable(run_type="chain", name="extract_invoice")
def target(inputs: dict) -> dict:
    r = extract_invoice(inputs["document"], client, tiers)
    return {"invoice": r.invoice.model_dump(), "decision": r.decision}

def decision_correct(outputs: dict, reference_outputs: dict) -> bool:
    return outputs["decision"] == reference_outputs["decision"]

client = Client()
ds = client.create_dataset("rei-invoice-golden")
client.create_examples(dataset_id=ds.id, examples=[{"inputs": ..., "outputs": ...}, ...])
evaluate(target, data="rei-invoice-golden", evaluators=[decision_correct], experiment_prefix="extract-llama3.2")
```

---

## 9. Side-by-side comparison

| Feature | Ragas | DeepEval | MLflow | LangSmith |
|---|---|---|---|---|
| Open source | ✅ | ✅ (dashboard paid) | ✅ | ❌ (SDK yes, platform no) |
| Runs fully local / offline | ✅ | ✅ | ✅ | ⚠️ eval only (`upload_runs=False`) |
| Ready-made RAG metrics | ✅ best | ✅ | ✅ via Ragas/DeepEval wrappers | ✅ |
| LLM-as-judge with local model | ✅ | ✅ | ⚠️ needs provider setup | ✅ (your evaluator code) |
| pytest / CI gate | ❌ (wrap yourself) | ✅ native | ⚠️ script + exit code | ⚠️ script + exit code |
| Stores runs for comparison | ❌ | ⚠️ paid cloud | ✅ | ✅ |
| Tracing | ❌ | ⚠️ basic | ✅ | ✅ best UI |
| OpenTelemetry | ❌ | ❌ | ✅ | ✅ (OTel ingest) |
| Needs LangChain | ❌ | ❌ | ❌ | ❌ |
| Data residency friendly | ✅ | ✅ | ✅ | ❌ (unless enterprise self-host) |

---

## 10. Which one to pick

| Situation | Pick |
|---|---|
| RAG app, need faithfulness/context metrics fast | **Ragas** |
| Want quality checks to fail CI like unit tests | **DeepEval** |
| Need to compare models/prompts over weeks, keep history, open source | **MLflow Evaluate** |
| Debugging an agent locally, or regulated data that must stay in-house | **MLflow Tracing** (or Langfuse/Phoenix over OpenTelemetry) |
| LangChain/LangGraph shop, want the best hosted UI, data may leave | **LangSmith** |
| Enterprise finance in India (the REI job) | Deterministic checks in code → DeepEval as CI gate → MLflow for runs + traces (self-hosted, DPDP-safe). Mention LangSmith as known, but not for client data. |

**Rule that matters more than the tool:** check everything you *can* check in code first (check digit, arithmetic, "value appears in the source"). Use an LLM judge only for what code cannot decide.

What our own eval runs found, and how each was fixed in code without a judge:

| Found by | Failure | Fix in code |
|---|---|---|
| Golden-set eval (false accepts 10%) | No invoice number printed → the model copied the label `"l nvoice  No :"` | Format check: an ID has no spaces or colons |
| Golden-set eval | phi4 returned 3 of 9 keys on buyer-first invoices | Mark every key **required** (nullable) in the structured-output schema |
| Trace file (`traces/spans.jsonl`) | llama3.2 put the **date** `17/01/2026` in invoice_number; it is in the page, so grounding passed | Reject a date-shaped invoice number |
| MLflow trace | The agent *said* "approved" without calling the tool | Approval only through the tool; code guardrail + safety net |
| Cascade eval (failed-case table) | The 14B model copied the 3B model's misread lakh amount because the escalation feedback quoted it (anchoring) | Feedback names the failed check, never the failed values: cascade 0.967 → 1.000 |

---

## 11. Interview questions

| Question | Short answer |
|---|---|
| Ragas vs DeepEval? | Both score quality. Ragas = metric library (RAG-first). DeepEval = test framework (pytest, CI gate). Many teams use Ragas metrics inside DeepEval or MLflow. |
| Why not only LLM-as-judge? | Slow, costs money, non-deterministic, and judges have biases (length, position, self-preference). Deterministic checks first; calibrate the judge against human labels. |
| Faithfulness = 1.0, so is the output correct? | No. It means nothing was *invented*. Missing fields and wrong-but-present values (seller vs buyer GSTIN) need other metrics. |
| MLflow vs LangSmith for tracing? | Same concept (span tree). MLflow: open source, self-hosted, OTel. LangSmith: hosted, better UI, data leaves the machine. Choose by data residency and stack. |
| How do you trace without a framework? | Wrap the seams: the LLM client's `chat()` and each tool's `run()`, plus one root span per request. That's ~30 lines; see `04_mlflow_tracing.py`. |
| What does a trace tell you that an eval cannot? | The *why* for one request: which step failed, which tool was (not) called, tokens and latency per step. Example: an agent claimed an approval with no tool call. |
