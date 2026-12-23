# Testing, typing and packaging

These apply to any Python project. The working example is in [`service/`](service).

```bash
cd service
```

```bash
uv venv && uv pip install -e '.[dev]'
```

```bash
.venv/bin/pytest -q
```

```bash
.venv/bin/mypy src tests
```

```bash
uv build
```

## Testing

| Level | What it checks |
|---|---|
| Unit | One function, outside systems faked |
| Integration | Parts together, such as API and database |
| End to end | The whole flow as a user does it |

```python
from unittest.mock import Mock


def classify(text, model):
    return "review" if model.score(text) < 0.8 else "accept"


fake = Mock()
fake.score.return_value = 0.5
assert classify("invoice", fake) == "review"
fake.score.assert_called_once_with("invoice")
print("passed")
```

**Questions**
- *Fixture?* Shared setup for tests.
- *Parametrize?* One test, many inputs.
- *How to test FastAPI?* `TestClient`, and `dependency_overrides` for outside systems.
- *How to test LLM code?* Fake the model for logic tests. Score the real model with a test set.
- *Is high coverage enough?* No. It shows lines ran, not that results are right.

## Typing

```python
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Invoice:
    number: str
    total: float


class Reader(Protocol):
    def read(self, path: str) -> Invoice: ...


class FakeReader:
    def read(self, path: str) -> Invoice:
        return Invoice("A1", 100.0)


def total_of(reader: Reader, paths: list[str]) -> float:
    return sum(reader.read(p).total for p in paths)


print(total_of(FakeReader(), ["x", "y"]))  # 200.0
```

**Questions**
- *Do type hints run?* Python does not enforce them. `mypy` or `pyright` check them; Pydantic validates at run time.
- *`Optional[int]`?* `int | None`.
- *Protocol?* A shape a class can match without inheriting.

## Packaging

```text
service/
  pyproject.toml
  src/pagecheck/__init__.py
  src/pagecheck/app.py
  tests/test_app.py
```

**Questions**
- *`pyproject.toml`?* One file for name, version, dependencies and build tool.
- *Wheel or source package?* A wheel is ready to install; a source package is built first.
- *Why the `src` folder?* Tests use the installed package, not files that happen to be nearby.
- *`requirements.txt` or `pyproject.toml`?* `pyproject.toml` states what is allowed; a lock or requirements file pins exact versions for deployment.
- *Version numbers?* major.minor.patch: breaking change, new feature, fix.
