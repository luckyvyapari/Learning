"""LangSmith: the same trace + eval idea as MLflow, as a hosted service by the LangChain company.

  @traceable          turns any Python function into a traced run (nested calls become child runs)
  Client.create_dataset / create_examples   upload the golden set once
  evaluate(target, data=dataset, evaluators=[...])   runs an "experiment" you can compare in the UI

Two modes:
  - LANGSMITH_API_KEY set (in .env): uploads dataset, traces and experiment to smith.langchain.com
  - no key: runs the exact same evaluate() locally with upload_runs=False, nothing leaves the machine

Run:  uv run python 05_langsmith.py
"""

from __future__ import annotations

import os
import uuid

from langsmith import Client, evaluate, traceable
from langsmith.schemas import Example

from common import EXTRACT_MODEL, OLLAMA_URL, field_accuracy, load_cases
from rei_agent.extract import Tier, extract_invoice
from rei_agent.llm import LLMResponse, OllamaClient

ONLINE = bool(os.getenv("LANGSMITH_API_KEY"))
os.environ["LANGSMITH_TRACING"] = "true" if ONLINE else "false"
DATASET = "rei-invoice-golden"


class TracedOllama(OllamaClient):
    @traceable(run_type="llm", name="ollama.chat")
    def chat(self, model, messages, *, schema=None, tools=None, temperature=0.0) -> LLMResponse:
        resp = super().chat(model, messages, schema=schema, tools=tools, temperature=temperature)
        return resp


CLIENT = TracedOllama(OLLAMA_URL)


@traceable(run_type="chain", name="extract_invoice")
def target(inputs: dict) -> dict:
    r = extract_invoice(inputs["document"], CLIENT, [Tier(EXTRACT_MODEL, 0.02, 0.04)])
    return {"invoice": r.invoice.model_dump() if r.invoice else None, "decision": r.decision}


# Row-level evaluators: (outputs, reference_outputs) -> score
def key_field_accuracy(outputs: dict, reference_outputs: dict) -> dict:
    return {"key": "key_field_accuracy", "score": field_accuracy(outputs["invoice"], reference_outputs["invoice"])}


def decision_correct(outputs: dict, reference_outputs: dict) -> bool:
    return outputs["decision"] == reference_outputs["decision"]


def examples() -> list[dict]:
    return [{"inputs": {"document": c["text"]},
             "outputs": {"invoice": c["expected"], "decision": c["expected_decision"]},
             "metadata": {"case_id": c["id"], "kind": c["kind"]}} for c in load_cases()]


def main() -> None:
    if ONLINE:
        client = Client()
        if not client.has_dataset(dataset_name=DATASET):
            ds = client.create_dataset(DATASET, description="Synthetic Indian GST invoices (REI project)")
            client.create_examples(dataset_id=ds.id, examples=examples())
        results = evaluate(target, data=DATASET, evaluators=[key_field_accuracy, decision_correct],
                           experiment_prefix=f"extract-{EXTRACT_MODEL}", max_concurrency=1)
        print(f"\nUploaded. Open the experiment: {results.experiment_name} at https://smith.langchain.com")
    else:
        print("No LANGSMITH_API_KEY: running locally (upload_runs=False). Add the key to .env to upload.\n")
        dataset_id = uuid.uuid4()
        data = [Example(id=uuid.uuid4(), dataset_id=dataset_id, inputs=e["inputs"], outputs=e["outputs"],
                        metadata=e["metadata"]) for e in examples()]
        results = evaluate(target, data=data, evaluators=[key_field_accuracy, decision_correct],
                           upload_runs=False, max_concurrency=1, client=Client(api_key="offline"))

    rows = list(results)
    print(f"{'case':<20} {'decision':<13} {'field acc':>9} {'decision ok':>11}")
    totals: dict[str, list[float]] = {"key_field_accuracy": [], "decision_correct": []}
    for row in rows:
        scores = {r.key: r.score for r in row["evaluation_results"]["results"]}
        for k in totals:
            totals[k].append(float(scores.get(k) or 0))
        print(f"{row['example'].metadata['case_id']:<20} {row['run'].outputs['decision']:<13} "
              f"{scores.get('key_field_accuracy', 0):>9.2f} {str(bool(scores.get('decision_correct'))):>11}")
    print("\nmean:", {k: round(sum(v) / len(v), 3) for k, v in totals.items()})


if __name__ == "__main__":
    main()
