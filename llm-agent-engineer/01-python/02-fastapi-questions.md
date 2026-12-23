# FastAPI questions

## Basic

| Question | Answer |
|---|---|
| What is FastAPI? | A Python web framework for APIs, built on Starlette and Pydantic |
| Path, query, body? | Part of the URL; after `?`; data sent with the request |
| Why Pydantic? | Checks and converts input; bad input returns 422 |
| Where are the docs? | `/docs` and `/redoc`, generated automatically |
| How to run? | `uvicorn module:app` or `fastapi dev module.py` |

```python
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field

app = FastAPI()


class Sale(BaseModel):
    amount: float = Field(gt=0)


@app.post("/shops/{shop_id}/sales", status_code=201)
def add_sale(shop_id: int, sale: Sale, currency: str = "INR"):
    return {"shop": shop_id, "amount": sale.amount, "currency": currency}


client = TestClient(app)
print(client.post("/shops/1/sales", json={"amount": 5}).status_code)   # 201
print(client.post("/shops/1/sales", json={"amount": -5}).status_code)  # 422
```

## Moderate

**`def` or `async def`?** A `def` endpoint runs in a thread pool. An `async def` endpoint runs on the event loop, so a blocking call inside it stops every request.

**What is `Depends`?** Dependency injection: share authentication, database sessions and settings. Tests can replace them.

```python
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

app = FastAPI()


def get_rate() -> int:
    return 18


@app.get("/rate")
def rate(value: int = Depends(get_rate)):
    return {"rate": value}


app.dependency_overrides[get_rate] = lambda: 5
print(TestClient(app).get("/rate").json())  # {'rate': 5}
```

**Startup and shutdown?** Use `lifespan` to open and close shared clients.

```python
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.testclient import TestClient


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.client = "ready"
    yield
    app.state.client = None


app = FastAPI(lifespan=lifespan)

with TestClient(app):
    print(app.state.client)  # ready
```

**Errors?** Raise `HTTPException` with a clear status code. Do not return internal details to the caller.

**Status codes?** 200 ok, 201 created, 400 bad request, 401 not logged in, 403 not allowed, 404 not found, 422 invalid data, 429 too many, 500 server error, 503 unavailable.

## Advanced

**Stream a model answer?** `StreamingResponse` with a generator.

```python
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from fastapi.testclient import TestClient

app = FastAPI()


@app.get("/stream")
def stream():
    return StreamingResponse((word + " " for word in ["one", "two"]), media_type="text/plain")


print(TestClient(app).get("/stream").text)  # one two
```

**Long jobs?** `BackgroundTasks` for short follow-up work. A queue with workers for long or important jobs, because background tasks are lost if the process stops.

**Scale?** Several worker processes or containers behind a load balancer. Keep no state in process memory.

**Security?** HTTPS, token or OAuth2, input limits, rate limit, CORS only for known sites, secrets in environment.

**LLM endpoint?** Time limit, retry with waiting, stream, cache repeated work, limit calls at once, log tokens and cost.
