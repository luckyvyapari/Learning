"""MLflow Evaluate: score two models on the same golden cases and keep every run for comparison.

What MLflow adds over a one-off script: each evaluation becomes a stored *run* with params
(model, prompt version), metrics and per-row results. Open the UI and compare runs side by side.

Run:  uv run python 03_mlflow_evaluate.py
UI:   uv run mlflow ui --backend-store-uri sqlite:///outputs/mlflow.db   ->  http://127.0.0.1:5000
"""

from __future__ import annotations

import os

os.environ.setdefault("MLFLOW_ENABLE_ASYNC_TRACE_LOGGING", "false")

import mlflow  # noqa: E402
from mlflow.entities import Feedback  # noqa: E402
from mlflow.genai.scorers import scorer  # noqa: E402

from common import JUDGE_MODEL, OUTPUTS, field_accuracy, predictions  # noqa: E402
from rei_agent.gstin import validate_gstin  # noqa: E402

TRACKING_URI = f"sqlite:///{OUTPUTS / 'mlflow.db'}"
MODELS = [os.getenv("EXTRACT_MODEL", "llama3.2"), os.getenv("COMPARE_MODEL", JUDGE_MODEL)]


# Custom scorers: plain functions. MLflow passes the columns they name.
@scorer
def key_field_accuracy(outputs: dict, expectations: dict) -> float:
    return field_accuracy(outputs.get("invoice"), expectations["invoice"])


@scorer
def decision_correct(outputs: dict, expectations: dict) -> Feedback:
    ok = outputs["decision"] == expectations["decision"]
    return Feedback(value=ok, rationale=f"expected {expectations['decision']}, got {outputs['decision']}")


@scorer
def gstin_checksum_valid(outputs: dict) -> bool:
    inv = outputs.get("invoice") or {}
    return bool(inv.get("vendor_gstin")) and not validate_gstin(inv["vendor_gstin"])


@scorer
def latency_under_3s(outputs: dict) -> bool:
    return outputs["latency_ms"] < 3000


def to_dataset(rows: list[dict]) -> list[dict]:
    return [{
        "inputs": {"case_id": r["id"], "document": r["text"]},
        "outputs": {"invoice": r["predicted"], "decision": r["decision"], "latency_ms": r["latency_ms"]},
        "expectations": {"invoice": r["expected"], "decision": r["expected_decision"]},
    } for r in rows]


def main() -> None:
    mlflow.set_tracking_uri(TRACKING_URI)
    mlflow.set_experiment("invoice-extraction-eval")
    summary = {}
    for model in MODELS:
        rows = predictions(model)
        with mlflow.start_run(run_name=f"extract-{model}"):
            mlflow.log_params({"model": model, "cases": len(rows), "prompt_version": "v2"})
            result = mlflow.genai.evaluate(
                data=to_dataset(rows),
                scorers=[key_field_accuracy, decision_correct, gstin_checksum_valid, latency_under_3s],
            )
            summary[model] = {k: round(v, 3) for k, v in result.metrics.items()}

    print(f"\n{'metric':<36}" + "".join(f"{m:>14}" for m in MODELS))
    for metric in sorted(next(iter(summary.values()))):
        print(f"{metric:<36}" + "".join(f"{summary[m].get(metric, float('nan')):>14}" for m in MODELS))
    print(f"\nStored in {TRACKING_URI}\nOpen: uv run mlflow ui --backend-store-uri {TRACKING_URI}")


if __name__ == "__main__":
    main()
