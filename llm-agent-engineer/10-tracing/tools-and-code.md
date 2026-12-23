# Tracing tools and code

| Tool | What it is | Good for | Watch out |
|---|---|---|---|
| OpenTelemetry | Open standard and SDK | One trace across API, database and LLM; any backend | You choose and run the backend |
| MLflow Tracing | Part of MLflow, can run locally | Traces next to experiments and evaluation | Mainly ML focused |
| LangSmith | Hosted service from LangChain | LangChain and LangGraph apps, datasets, evaluation | Data leaves your system unless self-hosted; needs a key |
| Langfuse | Open source, can self-host | LLM traces, prompt versions, cost | One more service to run |

## Own tracer (to understand the idea)

```python
import time
import uuid
from contextlib import contextmanager

spans = []
stack = []


@contextmanager
def span(name, **attributes):
    record = {"id": uuid.uuid4().hex[:8], "parent": stack[-1] if stack else None,
              "name": name, "attributes": attributes, "status": "ok"}
    stack.append(record["id"])
    start = time.perf_counter()
    try:
        yield record
    except Exception as error:
        record["status"] = f"error: {error}"
        raise
    finally:
        record["seconds"] = round(time.perf_counter() - start, 4)
        stack.pop()
        spans.append(record)


with span("agent.run", agent="indirect-tax"):
    with span("tool.gst_tax", taxable=100000, rate=18) as s:
        s["attributes"]["result"] = 118000

for s in spans:
    print(s["name"], s["parent"], s["status"])
```

The stack above is for one thread. For async code use `contextvars`, which OpenTelemetry does for you.

## OpenTelemetry

Install: `pip install opentelemetry-sdk`

```python
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor

provider = TracerProvider()
provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))
trace.set_tracer_provider(provider)
tracer = trace.get_tracer("agent")

with tracer.start_as_current_span("agent.run") as run:
    run.set_attribute("agent.name", "indirect-tax")
    with tracer.start_as_current_span("tool.gst_tax") as tool:
        tool.set_attribute("tool.taxable_value", 100000)
```

In production use `BatchSpanProcessor` and an OTLP exporter. OpenTelemetry also defines `gen_ai.*` attribute names for model calls; they are still changing, so check the current list.

## MLflow Tracing

Install: `pip install mlflow`

```python
import mlflow

mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("agent-traces")


@mlflow.trace(name="tool.gst_tax")
def gst_tax(taxable: float, rate: float) -> float:
    return taxable * (100 + rate) / 100


@mlflow.trace(name="agent.run")
def run_agent() -> float:
    return gst_tax(100000, 18)


print(run_agent())
```

See the traces: `mlflow ui --backend-store-uri sqlite:///mlflow.db`

## LangSmith (not run here, needs an API key)

```python
from langsmith import traceable


@traceable(name="tool.gst_tax")
def gst_tax(taxable: float, rate: float) -> float:
    return taxable * (100 + rate) / 100
```

Set `LANGSMITH_TRACING=true` and `LANGSMITH_API_KEY` in the environment.
