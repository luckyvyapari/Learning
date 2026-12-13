# Complete Python Tutorial in Hinglish (Topic-Wise)

Ek hi jagah poora Python guide — basics se lekar production tak, **simple Hinglish explanation**, **clean code examples**, aur har topic ke **real-world use cases** ke saath.

## Contents

1. [Python Kaise Chalta Hai, Environments & Tooling](#1-python-kaise-chalta-hai-environments--tooling)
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

## 1. Python Kaise Chalta Hai, Environments & Tooling

- **Execution model (CPython):** Python dono kaam karta hai — pehle `.py` code **bytecode** (`.pyc` files `__pycache__` mein) mein compile hota hai, phir **Python Virtual Machine (PVM)** us bytecode ko line-by-line interpret/run karti hai. Bytecode dekhne ke liye `dis.dis(fn)` use kar sakte ho.
- **Virtual environments:** Har project ke packages alag rakhne ke liye use hota hai, taaki ek project ki library doosre ko break na kare.

```bash
# Built-in venv
python3 -m venv .venv
source .venv/bin/activate      # macOS/Linux
# .venv\Scripts\activate       # Windows

# Modern fast alternative: uv
uv venv && uv pip install fastapi pydantic
```

- **Modern project tooling:**
  - `pyproject.toml`: Dependencies aur tool config ke liye ek single file.
  - `ruff`: Super-fast linter + formatter (flake8 + black + isort ki jagah).
  - `mypy` / `pyright`: Static type checking ke liye.
- **Real-world use case:** Ek hi laptop pe ek FastAPI microservice (Python 3.12 + Pydantic v2) aur ek purana Django project (Python 3.10 + Pydantic v1) bina dependency clash ke chalana.

---

## 2. Variables, Types, Strings & Mutability

Python **dynamically typed** hai (variable naam pe type fix nahi hota, value/object pe hota hai) aur **strongly typed** hai (`"5" + 1` error dega: `TypeError`).

- **Immutable types (change nahi ho sakte):** `int`, `float`, `str`, `bool`, `tuple`, `frozenset`, `bytes`.
- **Mutable types (in-place change ho sakte hain):** `list`, `dict`, `set`, custom objects.
- **`==` vs `is`:** `==` **value** compare karta hai; `is` **memory identity** (same object hai ya nahi — `is None` / `is not None` hamesha `is` se check karo).
- **Shallow vs Deep Copy:** `copy.copy()` sirf bahar ka container copy karta hai; `copy.deepcopy()` andar ke nested objects bhi naye banata hai.

```python
import copy

a = [1, 2]
b = a              # alias (dono memory mein same list ko point kar rahe hain)
b.append(3)        # a bhi [1, 2, 3] ban gaya!

nested = [[1, 2], [3, 4]]
deep = copy.deepcopy(nested)  # ab nested change nahi hoga

# Strings immutable hoti hain; formatting ke liye f-strings aur jodne ke liye join() use karo
price = 49.5
msg = f"Total: ${price:.2f}"
csv_line = ",".join(["id", "name", "email"])
```

- **Real-world use case:** API requests mein shared default config `dict` ko galti se mutate karne se bachna (copy ya frozen model use karna), aur loop mein `+=` ki jagah `"".join()` se $O(n)$ mein string banana.

---

## 3. Core Data Structures & Slicing

| Type | Ordered | Mutable | Duplicates | Lookup | Kab Use Karein |
|---|---|---|---|---|---|
| `list` | Yes | Yes | Yes | $O(n)$ | Dynamic list, stack (`append`/`pop`) |
| `tuple` | Yes | No | Yes | $O(n)$ | Fixed record, dict key, multiple return values |
| `dict` | Yes (3.7+) | Yes | Keys: No | $O(1)$ avg | Key-value map, JSON data, cache |
| `set` | No | Yes | No | $O(1)$ avg | Fast membership check, duplicates hatana |

```python
from collections import Counter, defaultdict, deque

# Slicing & unpacking
nums = [10, 20, 30, 40, 50]
first, *middle, last = nums       # first=10, middle=[20, 30, 40], last=50
reversed_nums = nums[::-1]        # [50, 40, 30, 20, 10]

# Collections module ke kaam ke tools
counts = Counter(["apple", "banana", "apple"])  # Counter({'apple': 2, 'banana': 1})

groups = defaultdict(list)
groups["admin"].append("user_1")

queue = deque(["job1", "job2"])
queue.append("job3")
next_job = queue.popleft()        # O(1) — jabki list.pop(0) O(n) hota hai
```

- **Real-world use cases:**
  - `set`: 1 lakh user IDs mein se duplicates hatana ya blocked IPs $O(1)$ mein check karna.
  - `dict` / `Counter`: Logs mein status codes count karna ya tenant ID ke hisaab se data group karna.
  - `deque`: Sliding-window rate limiter (last $N$ timestamps rakhna) ya in-memory task queue.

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

# enumerate & zip se clean loop
names = ["Alice", "Bob"]
scores = [95, 88]
for idx, (name, score) in enumerate(zip(names, scores), start=1):
    print(f"{idx}. {name}: {score}")

# Comprehensions (chhota, readable aur .append() loop se tez)
users = [
    {"id": 1, "name": "Alice", "email": "alice@acme.com", "active": True},
    {"id": 2, "name": "Bob", "email": "bob@beta.io", "active": False},
]
active_emails = [u["email"] for u in users if u["active"]]
id_to_name = {u["id"]: u["name"] for u in users}
unique_domains = {e.split("@")[1] for e in active_emails}
```

- **Real-world use case:** DB rows ya API JSON response ko ek hi readable line mein `{id: record}` lookup map mein convert karna ya active users filter karna.

---

## 5. Functions, Scope & Closures

- **Arguments:** Positional, keyword, defaults, `*args` (extra positional args ka tuple), `**kwargs` (extra keyword args ka dict).
- **Mutable default argument kabhi mat do:** `def add_item(x, items=[])` har call mein *wahi same list* share karta hai — hamesha `items=None` rakho.
- **LEGB Scope:** Local -> Enclosing -> Global -> Built-in (`nonlocal` enclosing variable badalta hai; `global` module variable).
- **Closures:** Inner function apne bahar wale function ke variables ko yaad rakhta hai, chahe outer function return ho chuka ho.

```python
from functools import lru_cache

def add_item(item: str, items: list[str] | None = None) -> list[str]:
    if items is None:
        items = []
    items.append(item)
    return items

def make_multiplier(factor: int):
    def multiply(x: int) -> int:
        return x * factor  # 'factor' closure mein saved hai
    return multiply

double = make_multiplier(2)

@lru_cache(maxsize=256)
def get_exchange_rate(pair: str) -> float:
    rates = {"USD_INR": 84.5, "EUR_USD": 1.08}
    return rates.get(pair, 1.0)
```

- **Real-world use cases:**
  - `*args, **kwargs`: Wrapper functions, middleware, aur decorators likhna jo kisi bhi function ke arguments aage pass kar sakein.
  - `@lru_cache`: Config parsing, regex compile, ya static lookup tables ko memory mein cache karna.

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

- **`@classmethod` vs `@staticmethod`:** `@classmethod` ko `cls` milta hai (alternate constructors jaise `from_env` / `from_dict` ke liye); `@staticmethod` ko na `self` milta hai na `cls` (bas class ke saath rakha ek helper function).
- **`Protocol` vs `ABC`:** `Protocol` duck-typing ko static type checking deta hai (inheritance zaroori nahi); `ABC` explicit inheritance force karta hai.
- **Real-world use cases:**
  - `@dataclass(frozen=True)`: Bina `__init__`/`__repr__`/`__eq__` likhe clean, immutable data models banana.
  - `Protocol`: Tests mein `LocalStorage` aur production mein `S3Storage` (ya alag LLM providers) easily swap karna.

---

## 7. Error Handling & Context Managers

- **Exception handling:** Hamesha specific exception pakdo, kabhi khali `except:` mat likho. `else` tab chalta hai jab `try` mein koi error na aaye; `finally` hamesha cleanup ke liye chalta hai.
- **Context managers (`with`):** Guarantee dete hain ki file, DB connection, ya lock error aane par bhi properly close/release hoga.

```python
from contextlib import contextmanager
import time

class PaymentError(Exception):
    pass

def charge_card(amount: float) -> str:
    if amount <= 0:
        raise PaymentError("Amount positive hona chahiye")
    return "txn_123"

try:
    txn_id = charge_card(50.0)
except PaymentError as err:
    print(f"Payment fail hua: {err}")
else:
    print(f"Payment success: {txn_id}")
finally:
    print("Audit log saved")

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
  - `with`: Postgres transactions manage karna (success pe commit, error pe rollback), `httpx.AsyncClient`, aur file handles.
  - Custom exceptions: Business errors (`InsufficientFundsError`, `RateLimitError`) ko API mein clean `400`/`429` HTTP response mein map karna.

---

## 8. Iterators, Generators & Decorators

- **Generators (`yield`):** Poora data RAM mein load karne ke bajaye ek-ek item lazily dete hain ($O(1)$ memory).
- **Generator expression:** `(x * 2 for x in nums)` lazy hota hai; `[x * 2 for x in nums]` poori list memory mein banata hai.
- **Decorators:** Kisi function ke upar extra behavior (auth, logging, timing, retry) wrap karna bina uska main code badle. `@functools.wraps` lagana zaroori hai taaki original function ka `__name__` aur docstring safe rahe.

```python
from functools import wraps

# Badi log file line-by-line stream karne ke liye generator
def read_errors(path: str):
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if "ERROR" in line:
                yield line.strip()

# Metadata bachane ke liye @wraps ke saath decorator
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
  - **Generators:** 10 GB CSV/JSONL files process karna, DB cursor paginate karna, ya frontend pe LLM tokens stream (SSE) karna.
  - **Decorators:** FastAPI/Flask routes, RBAC permission checks (`@require_role("admin")`), caching, aur retry logic.

---

## 9. Modules & Essential Standard Library

Third-party package install karne se pehle Python ki built-in library check karo:

| Module | Kaam | Example |
|---|---|---|
| `pathlib` | Cross-platform file paths | `Path("logs/app.log").read_text()` |
| `json` | JSON read/write | `json.loads(raw)`, `json.dumps(obj)` |
| `logging` | Structured app logs | `logger.info("order_created", extra=...)` |
| `datetime` | Timezone-aware timestamps | `datetime.now(timezone.utc)` |
| `os` / `sys` | Env vars, CLI args, exit codes | `os.getenv("DATABASE_URL")` |
| `itertools` | Lazy iteration helpers | `islice`, `chain`, `groupby` |
| `re` | Regex pattern matching | `re.findall(r"\d+", text)` |
| `sqlite3` | Built-in SQL database | `with sqlite3.connect("app.db") as conn:` |

- **Entrypoint guard:** `if __name__ == "__main__": main()` isliye lagate hain taaki script import hone par apne aap run na ho, sirf direct chalane par chale.
- **Real-world use case:** Bina kisi external package ke CLI automation scripts, ETL jobs, aur log parsers banana.

---

## 10. Concurrency, Parallelism & the GIL

- **GIL kya hai?** Standard CPython mein Global Interpreter Lock ek time par **sirf ek thread ko Python bytecode chalane deta hai**. Python mein real OS threads *hote hain*, aur **I/O (network, disk, `sleep`) ya NumPy jaise C extensions ke dauraan GIL release ho jaata hai**. (Python 3.13+ mein experimental `no-GIL` build bhi aaya hai, par production mein zyada tar standard GIL CPython hi chalta hai.)
- **Kab kya use karein:**

| Tool | Kaise Kaam Karta Hai | Kab Use Karein | Nuksaan / Dhyan Rakhein |
|---|---|---|---|
| `threading` | Multiple OS threads, shared memory, GIL | Blocking I/O (purane DB drivers, `requests`) | CPU-heavy Python code fast nahi hota |
| `multiprocessing` | Alag processes, apni memory & apna GIL | **CPU-bound** kaam (OCR, PDF parse, ML math) | Zyada RAM lagti hai |
| `asyncio` | Ek thread, event loop, cooperative `await` | **Bahut saare I/O calls** (hazaaron HTTP/LLM/DB calls) | Sync/CPU code event loop ko freeze kar deta hai |

```python
import asyncio
from concurrent.futures import ProcessPoolExecutor
import httpx

async def fetch_one(client: httpx.AsyncClient, url: str, sem: asyncio.Semaphore) -> int:
    async with sem:  # concurrency limit taaki downstream API crash na ho
        resp = await client.get(url, timeout=5.0)
        return resp.status_code

async def fetch_all(urls: list[str]) -> list[int | BaseException]:
    sem = asyncio.Semaphore(10)
    async with httpx.AsyncClient() as client:
        return await asyncio.gather(
            *(fetch_one(client, u, sem) for u in urls),
            return_exceptions=True,
        )

# CPU-heavy kaam ko event loop se bahar process pool mein bhejna
def cpu_heavy(n: int) -> int:
    return sum(i * i for i in range(n))

async def run_cpu_task(n: int) -> int:
    loop = asyncio.get_running_loop()
    with ProcessPoolExecutor() as pool:
        return await loop.run_in_executor(pool, cpu_heavy, n)
```

- **Real-world use cases:**
  - `asyncio` + `Semaphore`: 500 documents ke liye LLM API ya webhooks parallel call karna bina rate-limit tode.
  - `ProcessPoolExecutor`: CPU-heavy image resizing, PDF text extraction, ya embeddings saare CPU cores pe chalana.

---

## 11. Type Hints & Data Validation (Pydantic)

Type hints (`int`, `list[str]`, `str | None`) ko **`mypy`/`pyright`** code run hone se pehle check karte hain, aur **Pydantic** runtime par data validate karta hai.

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
  - FastAPI mein incoming API request body validate karna (galat input pe automatic `422 Unprocessable Entity` bhejna).
  - LLM ke structured JSON output ko DB mein save karne se pehle validate karna.
  - App startup pe `.env` config validate karna (`pydantic-settings`).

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
        raise HTTPException(status_code=400, detail="Price limit se zyada hai")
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
  - **FastAPI:** High-concurrency AI/agent backends, microservices, aur ML APIs banana jahan `/docs` aur Pydantic validation free mein milta hai.
  - **Pytest:** CI pipeline mein `TestClient` / `httpx.AsyncClient` se API tests chalana aur `monkeypatch` se external LLM/payment APIs mock karna.

---

## 13. Profiling, Retries & Production Patterns

- **Slow Python service mein lag kaise dhundhein:**
  - **Distributed tracing:** OpenTelemetry (Datadog, Grafana Tempo) se dekhna ki API, DB, Redis, ya LLM mein kahan time lag raha hai.
  - **CPU profiling:** `cProfile` (built-in) ya `py-spy` (live production PID pe bina restart lagaye attach kar sakte ho).
  - **Database:** Slow query logs + `EXPLAIN ANALYZE`.
- **Resilient retries (Exponential Backoff + Jitter):** Sirf temporary errors (`429`, `5xx`, timeouts) pe retry karo — permanent `4xx` (`400`, `401`, `403`, `404`) pe turant fail karo.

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
  - Production FastAPI worker 100% CPU pe jaaye toh `py-spy top --pid <PID>` se exact slow function pakadna.
  - Flaky third-party API / LLM calls ko `with_retry` + timeout ke saath wrap karna taaki chhote network glitch se user request fail na ho.
