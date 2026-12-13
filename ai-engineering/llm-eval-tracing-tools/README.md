# LLM Eval & Tracing Tools: Working Examples

Five small scripts that run **Ragas, DeepEval, MLflow Evaluate, MLflow Tracing and LangSmith** on the same task: reading Indian GST invoices with the extractor and agent from [`../rei-llm-agent-engineer`](../rei-llm-agent-engineer). Every example scores the same 12 golden invoices, so the tools are directly comparable.

What each tool is, when to pick it, and a full comparison: **[../07-llm-eval-and-tracing-tools.md](../07-llm-eval-and-tracing-tools.md)**

---

## Files

| File | Tool | Shows | Needs |
|---|---|---|---|
| [`common.py`](./common.py) | — | Loads golden cases, runs the extractor once, caches predictions in `outputs/` | Ollama |
| [`01_ragas_eval.py`](./01_ragas_eval.py) | Ragas | ExactMatch + StringPresence (code) and Faithfulness (LLM judge) | Ollama judge |
| [`02_deepeval_test.py`](./02_deepeval_test.py) | DeepEval | pytest tests: custom FieldAccuracy metric + GEval "no invented value" + plain asserts | Ollama judge |
| [`03_mlflow_evaluate.py`](./03_mlflow_evaluate.py) | MLflow Evaluate | 4 custom scorers, llama3.2 vs phi4 as two stored runs | — |
| [`04_mlflow_tracing.py`](./04_mlflow_tracing.py) | MLflow Tracing | Triage agent traced as AGENT → CHAT_MODEL / TOOL spans, tree printed | — |
| [`05_langsmith.py`](./05_langsmith.py) | LangSmith | `@traceable` + `evaluate()`; offline without a key, uploads with one | Optional API key |

---

## Run

```bash
ollama pull llama3.2 && ollama pull phi4        # model under test + judge
uv sync
uv run python 03_mlflow_evaluate.py              # also builds the prediction cache
uv run python 01_ragas_eval.py
uv run pytest 02_deepeval_test.py -v
uv run python 04_mlflow_tracing.py
uv run python 05_langsmith.py
uv run mlflow ui --backend-store-uri sqlite:///outputs/mlflow.db    # http://127.0.0.1:5000
```

Settings (environment or `.env`, see [`.env.example`](./.env.example)):

| Variable | Default | Meaning |
|---|---|---|
| `EXTRACT_MODEL` | `llama3.2` | Model under test |
| `JUDGE_MODEL` | `phi4` | Judge for Ragas/DeepEval; second model in the MLflow comparison |
| `N_CASES` | `12` | How many golden invoices (max 16 in `common.CASE_IDS`) |
| `LANGSMITH_API_KEY` | unset | Set it to upload to smith.langchain.com |

---

## Results (Apple M4 Pro, Ollama, 12 invoices)

All five ran end to end on 2026-12-13. Model under test: llama3.2 (3B); judge: phi4 (14B).

| Example | Ran | Result | Time |
|---|---|---|---|
| 01 Ragas | ✅ | invoice-number exact match 1.0 · GSTIN present in text 1.0 · faithfulness 0.988 (`bad_math-0` scored 0.86) | ~25 s per invoice (2 judge calls) |
| 02 DeepEval | ✅ 11 passed, 1 failed | The failure is real: on `table_intra-0` the model read subtotal/total wrong (field accuracy 0.6 < 0.8) | 93 s |
| 03 MLflow Evaluate | ✅ 2 runs stored | llama3.2: decision 0.917, fields 0.95, all < 3 s · phi4: decision 1.0, fields 1.0, none < 3 s | 2 s (cached predictions) |
| 04 MLflow Tracing | ✅ 7-span trace | Agent text said "Approved INV-A", but the trace has **no `approve_invoice` span**; the safety net routed both to review | 12.5 s |
| 05 LangSmith (offline) | ✅ | field accuracy 0.95 · decision 0.917, same as MLflow (same model, same cases) | 29 s |

**What the tools disagree on, and why it matters:**

| Case | Code metrics | LLM judge | Lesson |
|---|---|---|---|
| `plain-3` (first run, number missing) | field accuracy 0.8 | Ragas faithfulness **1.0** | Faithfulness catches *invented* values only, never *missing* ones |
| `table_intra-0` | field accuracy 0.6 (wrong subtotal) | DeepEval GEval flagged it too | A judge can catch it, but the code check is free and exact |
| `bad_math-0` | rejected correctly | faithfulness 0.86 | The judge penalised a correct copy of a wrong number: noise you must calibrate |

| Not verified | Why |
|---|---|
| LangSmith upload path (`LANGSMITH_API_KEY` set) | No account/key here; the offline path runs the same `evaluate()` code with `upload_runs=False` |
