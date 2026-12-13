# Complete Python Tutorial (Topic-Wise)

A single, structured reference covering Python from fundamentals to production—with **clean, self-contained code examples** and **real-world use cases** for every topic.

## Contents

1. [How Python Runs, Environments & Tooling](#1-how-python-runs-environments--tooling)
2. [Variables, Types, Strings & Mutability](#2-variables-types-strings--mutability)
3. [Core Data Structures & Slicing](#3-core-data-structures--slicing)
4. [Control Flow & Comprehensions](#4-control-flow--comprehensions)
5. [Functions, Scope & Closures](#5-functions-scope--closures)
6. [OOP, Dataclasses & Protocols](#6-oop-dataclasses--protocols)
7. [Error Handling & Context Managers](#7-error-handling--context-managers)
8. [Iterators, Generators & Decorators](#8-iterators-generators--decorators)
9. [Modules & Essential Standard Library](#9-modules--essential-standard-library)
10. [Concurrency, Parallelism & the GIL](#10-concurrency-parallelism--the-gil)
11. [Type Hints & Data Validation (Pydantic)](#11-type-hints--data-validation-pydantic)
12. [Web APIs (FastAPI) & Testing (Pytest)](#12-web-apis-fastapi--testing-pytest)
13. [Profiling, Retries & Production Patterns](#13-profiling-retries--production-patterns)

---

## 1. How Python Runs, Environments & Tooling

- **Execution model (CPython):** Python is **compiled to bytecode** (`.pyc` files cached in `__pycache__`) and then **interpreted by the Python Virtual Machine (PVM)**. Inspect bytecode anytime with `dis.dis(fn)`.
- **Virtual environments:** Isolate project dependencies so packages from one project do not break another.

```bash
# Built-in venv
python3 -m venv .venv
source .venv/bin/activate      # macOS/Linux
# .venv\Scripts\activate       # Windows

# Modern fast alternative: uv
uv venv && uv pip install fastapi pydantic
```

- **Modern project tooling:**
  - `pyproject.toml`: Single config file for dependencies, metadata, and tool settings.
  - `ruff`: Fast linter + formatter (replaces flake8 + black + isort).
  - `mypy` / `pyright`: Static type checkers.
- **Real-world use case:** Running a FastAPI microservice (Python 3.12 + Pydantic v2) alongside a legacy Django app (Python 3.10 + Pydantic v1) on the same machine without dependency conflicts.

---

## 2. Variables, Types, Strings & Mutability

Python is **dynamically typed** (variables are references to objects; types live on objects) and **strongly typed** (`"5" + 1` raises `TypeError`).

- **Immutable types:** `int`, `float`, `str`, `bool`, `tuple`, `frozenset`, `bytes` (cannot be modified in place).
- **Mutable types:** `list`, `dict`, `set`, custom objects (modified in place).
- **`==` vs `is`:** `==` checks **value equality**; `is` checks **object identity** (same memory address—always use `is None`, `is not None`).
- **Shallow vs Deep Copy:** `copy.copy()` copies only the outer container; `copy.deepcopy()` recursively copies nested objects.

```python
import copy

a = [1, 2]
b = a              # alias (same list in memory)
b.append(3)        # a is now [1, 2, 3]

nested = [[1, 2], [3, 4]]
deep = copy.deepcopy(nested)

# Strings are immutable; use f-strings for formatting and join() for building strings
price = 49.5
msg = f"Total: ${price:.2f}"
csv_line = ",".join(["id", "name", "email"])
```

- **Real-world use case:** Avoiding subtle bugs when mutating a shared default config `dict` across API requests (always copy or use frozen/immutable models), and using `"".join(parts)` instead of `+=` in loops for $O(n)$ string building.

---

## 3. Core Data Structures & Slicing

| Type | Ordered | Mutable | Duplicates | Lookup | Best For |
|---|---|---|---|---|---|
| `list` | Yes | Yes | Yes | $O(n)$ | Dynamic sequences, stacks (`append`/`pop`) |
| `tuple` | Yes | No | Yes | $O(n)$ | Fixed records, dict keys, returning multiple values |
| `dict` | Yes (3.7+) | Yes | Keys: No | $O(1)$ avg | Key-value maps, JSON payloads, caches |
| `set` | No | Yes | No | $O(1)$ avg | Membership checks, deduplication, set math |

```python
from collections import Counter, defaultdict, deque

# Slicing & unpacking
nums = [10, 20, 30, 40, 50]
first, *middle, last = nums       # first=10, middle=[20, 30, 40], last=50
reversed_nums = nums[::-1]        # [50, 40, 30, 20, 10]

# Collections helpers
counts = Counter(["apple", "banana", "apple"])  # Counter({'apple': 2, 'banana': 1})

groups = defaultdict(list)
groups["admin"].append("user_1")

queue = deque(["job1", "job2"])
queue.append("job3")
next_job = queue.popleft()        # O(1), whereas list.pop(0) is O(n)
```

- **Real-world use cases:**
  - `set`: Deduplicating 100k user IDs or checking blocked IPs in $O(1)$ time.
  - `dict` / `Counter`: Counting API status codes in logs or grouping records by tenant ID.
  - `deque`: Sliding-window rate limiters (last $N$ timestamps) or in-memory task queues.

---

## 4. Control Flow & Comprehensions

```python
# Structural pattern matching (Python 3.10+)
status_code = 503
match status_code:
    case 200 | 201:
        result = "ok"
    case 404:
        result = "not_found"
    case code if code >= 500:
        result = "server_error"
    case _:
        result = "other"

# Clean iteration with enumerate & zip
names = ["Alice", "Bob"]
scores = [95, 88]
for idx, (name, score) in enumerate(zip(names, scores), start=1):
    print(f"{idx}. {name}: {score}")

# Comprehensions (concise and faster than manual .append() loops)
users = [
    {"id": 1, "name": "Alice", "email": "alice@acme.com", "active": True},
    {"id": 2, "name": "Bob", "email": "bob@beta.io", "active": False},
]
active_emails = [u["email"] for u in users if u["active"]]
id_to_name = {u["id"]: u["name"] for u in users}
unique_domains = {e.split("@")[1] for e in active_emails}
```

- **Real-world use case:** Transforming raw database rows or API JSON responses into `{id: record}` lookup maps or filtering active records in one readable pass.

---

## 5. Functions, Scope & Closures

- **Arguments:** Positional, keyword, defaults, `*args` (tuple of extra positional args), `**kwargs` (dict of extra keyword args).
- **Never use mutable default arguments:** `def add_item(x, items=[])` shares one list across all calls—always default to `None`.
- **LEGB Scope:** Local -> Enclosing -> Global -> Built-in (`nonlocal` modifies enclosing scope; `global` modifies module scope).
- **Closures:** An inner function remembers variables from its enclosing scope even after the outer function returns.

```python
from functools import lru_cache

def add_item(item: str, items: list[str] | None = None) -> list[str]:
    if items is None:
        items = []
    items.append(item)
    return items

def make_multiplier(factor: int):
    def multiply(x: int) -> int:
        return x * factor  # 'factor' captured in closure
    return multiply

double = make_multiplier(2)

@lru_cache(maxsize=256)
def get_exchange_rate(pair: str) -> float:
    rates = {"USD_INR": 84.5, "EUR_USD": 1.08}
    return rates.get(pair, 1.0)
```

- **Real-world use cases:**
  - `*args, **kwargs`: Writing wrapper functions, middleware, and decorators that forward arbitrary arguments.
  - `@lru_cache`: Memoizing config parsing, regex compilation, or static lookup tables.

---

## 6. OOP, Dataclasses & Protocols

```python
from dataclasses import dataclass, field
from typing import Protocol

@dataclass(frozen=True)
class OrderItem:
    product_id: int
    qty: int
    tags: tuple[str, ...] = field(default_factory=tuple)

class StorageBackend(Protocol):
    def save(self, key: str, data: bytes) -> None: ...

class S3Storage:
    def __init__(self, bucket: str):
        self._bucket = bucket

    @classmethod
    def from_env(cls, env: dict[str, str]) -> "S3Storage":
        return cls(bucket=env.get("S3_BUCKET", "default-bucket"))

    @staticmethod
    def sanitize_key(key: str) -> str:
        return key.strip().lstrip("/")

    @property
    def bucket(self) -> str:
        return self._bucket

    def save(self, key: str, data: bytes) -> None:
        clean_key = self.sanitize_key(key)
        print(f"Uploading {len(data)}B to {self._bucket}/{clean_key}")

    def __repr__(self) -> str:
        return f"S3Storage(bucket={self._bucket!r})"
```

- **`@classmethod` vs `@staticmethod`:** `@classmethod` receives `cls` (ideal for alternative constructors like `from_env` / `from_dict`); `@staticmethod` takes neither `self` nor `cls` (pure helper grouped with the class).
- **`Protocol` vs `ABC`:** `Protocol` gives structural subtyping (duck typing with static type checking—no inheritance required); `ABC` enforces explicit inheritance.
- **Real-world use cases:**
  - `@dataclass(frozen=True)`: Immutable domain models/DTOs without `__init__`/`__repr__`/`__eq__` boilerplate.
  - `Protocol`: Swapping storage backends (`LocalStorage` in tests, `S3Storage` in prod) or LLM providers cleanly.

---

## 7. Error Handling & Context Managers

- **Exception handling:** Catch specific exceptions, never bare `except:`. Use `else` (runs only if `try` succeeded) and `finally` (always runs for cleanup).
- **Context managers (`with`):** Guarantee resource cleanup (closing files, DB connections, locks) even if an error occurs.

```python
from contextlib import contextmanager
import time

class PaymentError(Exception):
    pass

def charge_card(amount: float) -> str:
    if amount <= 0:
        raise PaymentError("Amount must be positive")
    return "txn_123"

try:
    txn_id = charge_card(50.0)
except PaymentError as err:
    print(f"Payment failed: {err}")
else:
    print(f"Payment succeeded: {txn_id}")
finally:
    print("Audit log flushed")

@contextmanager
def timer(label: str):
    start = time.perf_counter()
    try:
        yield
    finally:
        print(f"{label} took {time.perf_counter() - start:.3f}s")

with timer("db_query"):
    pass
```

- **Real-world use cases:**
  - `with`: Managing Postgres transactions (auto-commit on success, rollback on exception), `httpx.AsyncClient` pools, and file handles.
  - Custom exceptions: Mapping domain errors (`InsufficientFundsError`, `RateLimitError`) to HTTP `400`/`429` responses in APIs.

---

## 8. Iterators, Generators & Decorators

- **Generators (`yield`):** Produce items lazily one at a time instead of loading everything into RAM ($O(1)$ memory).
- **Generator expressions:** `(x * 2 for x in nums)` computes lazily, unlike `[x * 2 for x in nums]` which builds a full list in memory.
- **Decorators:** Functions that wrap another function to add cross-cutting behavior (auth, logging, timing, retries). Always use `@functools.wraps` so the wrapped function keeps its `__name__` and docstring.

```python
from functools import wraps

# Generator for streaming huge files line-by-line
def read_errors(path: str):
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if "ERROR" in line:
                yield line.strip()

# Decorator preserving metadata via @wraps
def log_calls(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        print(f"Calling {fn.__name__}")
        return fn(*args, **kwargs)
    return wrapper

@log_calls
def process_order(order_id: str) -> str:
    return f"processed:{order_id}"
```

- **Real-world use cases:**
  - **Generators:** Streaming 10 GB CSV/JSONL files, paginating DB cursors, or streaming LLM tokens (SSE) to a frontend.
  - **Decorators:** FastAPI/Flask route registration, RBAC permission checks (`@require_role("admin")`), caching, and retry logic.

---

## 9. Modules & Essential Standard Library

Check the standard library before adding third-party packages:

| Module | Purpose | Example |
|---|---|---|
| `pathlib` | Cross-platform file paths | `Path("logs/app.log").read_text()` |
| `json` | JSON serialize/deserialize | `json.loads(raw)`, `json.dumps(obj)` |
| `logging` | Structured app logging | `logger.info("order_created", extra=...)` |
| `datetime` | Timezone-aware timestamps | `datetime.now(timezone.utc)` |
| `os` / `sys` | Env vars, CLI args, exit codes | `os.getenv("DATABASE_URL")` |
| `itertools` | Lazy iteration helpers | `islice`, `chain`, `groupby` |
| `re` | Regular expressions | `re.findall(r"\d+", text)` |
| `sqlite3` | Embedded SQL database | `with sqlite3.connect("app.db") as conn:` |

- **Entrypoint guard:** `if __name__ == "__main__": main()` ensures script code runs only when executed directly, not when imported by tests or other modules.
- **Real-world use case:** Writing CLI automation scripts, ETL batch jobs, and log parsers with zero external dependencies.

---

## 10. Concurrency, Parallelism & the GIL

- **What is the GIL?** In standard CPython, the Global Interpreter Lock allows **only one thread to execute Python bytecode at a time**. Python *does* have real OS threads, and **the GIL is released during I/O** (network, disk, `sleep`) and inside C extensions (e.g., NumPy). Python 3.13+ also introduced an experimental free-threaded (`no-GIL`) build, though most production stacks still target standard GIL CPython.
- **Choosing the right tool:**

| Tool | Mechanism | Best For | Pitfall |
|---|---|---|---|
| `threading` | Multiple OS threads, shared memory, GIL | Blocking I/O (legacy DB drivers, `requests`) | Doesn't speed up CPU-bound Python code |
| `multiprocessing` | Separate processes, own memory & GIL | **CPU-bound** work (OCR, PDF parsing, ML math) | Higher memory overhead, IPC serialization |
| `asyncio` | Single thread, event loop, cooperative `await` | **High-concurrency I/O** (thousands of HTTP/LLM/DB calls) | Blocking sync code freezes the entire event loop |

```python
import asyncio
from concurrent.futures import ProcessPoolExecutor
import httpx

async def fetch_one(client: httpx.AsyncClient, url: str, sem: asyncio.Semaphore) -> int:
    async with sem:  # bound concurrency so downstream APIs aren't overwhelmed
        resp = await client.get(url, timeout=5.0)
        return resp.status_code

async def fetch_all(urls: list[str]) -> list[int | BaseException]:
    sem = asyncio.Semaphore(10)
    async with httpx.AsyncClient() as client:
        return await asyncio.gather(
            *(fetch_one(client, u, sem) for u in urls),
            return_exceptions=True,
        )

# Offloading CPU-bound work without blocking the event loop
def cpu_heavy(n: int) -> int:
    return sum(i * i for i in range(n))

async def run_cpu_task(n: int) -> int:
    loop = asyncio.get_running_loop()
    with ProcessPoolExecutor() as pool:
        return await loop.run_in_executor(pool, cpu_heavy, n)
```

- **Real-world use cases:**
  - `asyncio` + `Semaphore`: Calling an LLM API or external webhook for 500 documents concurrently without hitting rate limits.
  - `ProcessPoolExecutor`: Running CPU-heavy image resizing, PDF text extraction, or embeddings across all CPU cores.

---

## 11. Type Hints & Data Validation (Pydantic)

Type hints (`int`, `list[str]`, `str | None`) are checked **statically** by `mypy`/`pyright` and enforced **at runtime** by **Pydantic**.

```python
from pydantic import BaseModel, Field, ValidationError

class CreateOrderRequest(BaseModel):
    user_id: str = Field(min_length=1)
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0, le=100)

try:
    order = CreateOrderRequest(user_id="u_1", product_id=42, quantity=2)
except ValidationError as e:
    print(e.errors())
```

- **Real-world use cases:**
  - Validating incoming HTTP request bodies & query params in FastAPI (auto-returning `422 Unprocessable Entity` on invalid input).
  - Validating structured JSON outputs from LLMs (catching missing/malformed fields before saving to DB).
  - Loading and validating environment config at startup (`pydantic-settings`).

---

## 12. Web APIs (FastAPI) & Testing (Pytest)

### FastAPI (ASGI, Async-Native, Auto OpenAPI Docs)

```python
from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel, Field

app = FastAPI()

class ItemIn(BaseModel):
    name: str = Field(min_length=1)
    price: float = Field(gt=0)

def get_current_user() -> str:
    return "user_123"

@app.post("/items", status_code=status.HTTP_201_CREATED)
async def create_item(item: ItemIn, user: str = Depends(get_current_user)):
    if item.price > 10_000:
        raise HTTPException(status_code=400, detail="Price exceeds limit")
    return {"owner": user, **item.model_dump()}
```

### Pytest (Fixtures & Parametrize)

```python
import pytest

@pytest.fixture
def sample_user() -> dict[str, str]:
    return {"id": "u_1", "role": "admin"}

def test_user_role(sample_user):
    assert sample_user["role"] == "admin"

@pytest.mark.parametrize("a,b,expected", [(1, 2, 3), (-1, 1, 0), (0, 0, 0)])
def test_add(a, b, expected):
    assert a + b == expected
```

- **Real-world use cases:**
  - **FastAPI:** Building high-concurrency AI/agent backends, microservices, and ML inference APIs with automatic OpenAPI `/docs` and Pydantic validation.
  - **Pytest:** Running unit/integration tests with `TestClient` / `httpx.AsyncClient`, fixtures for test DBs, and `monkeypatch` for mocking external LLM/payment APIs in CI.

---

## 13. Profiling, Retries & Production Patterns

- **Finding bottlenecks in Python:**
  - **Distributed tracing:** OpenTelemetry (Datadog, Grafana Tempo) to see time per hop (API, DB, Redis, LLM).
  - **CPU profiling:** `cProfile` (built-in) or `py-spy` (low-overhead sampling profiler you can attach to a live production PID).
  - **DB:** Slow query logs + `EXPLAIN ANALYZE`.
- **Resilient retries (Exponential Backoff + Jitter):** Retry **only** transient errors (`429`, `5xx`, timeouts)—never permanent `4xx` errors (`400`, `401`, `403`, `404`).

```python
import asyncio
import random

class ApiError(Exception):
    def __init__(self, status: int):
        self.status = status

def is_retriable(exc: Exception) -> bool:
    if isinstance(exc, (TimeoutError, ConnectionError)):
        return True
    if isinstance(exc, ApiError):
        return exc.status == 429 or exc.status >= 500
    return False

async def with_retry(fn, max_attempts: int = 3, base_delay: float = 0.2):
    for attempt in range(1, max_attempts + 1):
        try:
            return await fn()
        except Exception as exc:
            if not is_retriable(exc) or attempt == max_attempts:
                raise
            delay = base_delay * (2 ** (attempt - 1)) + random.uniform(0, 0.1)
            await asyncio.sleep(delay)
```

- **Real-world use cases:**
  - Attaching `py-spy top --pid <PID>` when a production FastAPI worker spikes to 100% CPU.
  - Wrapping third-party API / LLM calls with `with_retry` + timeouts + circuit breakers so temporary network blips don't fail user requests.
