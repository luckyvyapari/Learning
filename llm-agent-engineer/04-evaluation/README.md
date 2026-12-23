# Evaluation

Measure output with a test set, not only by reading a few answers.

```text
test set -> run system -> score -> compare with last version -> release only if it passes
```

Code: [eval.py](eval.py). Ragas, DeepEval, MLflow and LangSmith examples: [llm-eval-and-tracing-tools](../../ai-engineering/07-llm-eval-and-tracing-tools.md).

| What | Metric |
|---|---|
| Classification, decisions | Accuracy, precision, recall, false accepts |
| Extraction | Accuracy per field |
| RAG | Context precision and recall, faithfulness, answer relevance |
| Agent | Task success, right tool, steps used |
| Operations | Latency p95, cost per request |

## Questions

**Basic**
- *Golden set?* Inputs with expected results, checked by people.
- *Precision and recall?* Of what was flagged, how much was right; of what was there, how much was found.

**Moderate**
- *Ragas, DeepEval, MLflow?* RAG metrics; tests like pytest; tracking and comparing runs.
- *LLM as judge?* Useful for open answers. Check the judge against human labels first.
- *How big a set?* Start small with every failure type, then grow from real failures.

**Advanced**
- *Score is high but users complain?* Set does not match real traffic. Sample production traces and add them.
- *Model answers vary?* Run several times, report the spread.
- *Release gate?* A minimum score and zero critical errors, run in CI.
