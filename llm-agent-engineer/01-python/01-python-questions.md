# Python questions

## Basic

| Question | Answer |
|---|---|
| list, tuple, set, dict? | Ordered and changeable; ordered and fixed; unique items; key to value |
| Mutable or immutable? | list, dict, set can change. str, int, tuple cannot |
| `==` or `is`? | Same value; same object. Use `is` for `None` |
| `*args`, `**kwargs`? | Extra positional arguments as a tuple, extra named ones as a dict |
| List comprehension? | Builds a list from a loop in one line |
| `try`, `except`, `else`, `finally`? | Try; handle; run if no error; always run |

```python
numbers = [1, 2, 3, 4]
print([n * n for n in numbers if n % 2 == 0])  # [4, 16]
```

## Moderate

**Why is a mutable default a bug?** The default is created once and shared.

```python
def bad(item, box=[]):
    box.append(item)
    return box


def good(item, box=None):
    box = [] if box is None else box
    box.append(item)
    return box


bad(1)
print(bad(2))   # [1, 2]
good(1)
print(good(2))  # [2]
```

**Generator:** gives one item at a time, so memory stays small.

```python
def chunks(items, size):
    for start in range(0, len(items), size):
        yield items[start:start + size]


print(list(chunks([1, 2, 3, 4, 5], 2)))  # [[1, 2], [3, 4], [5]]
```

**Decorator:** wraps a function to add behaviour.

```python
from functools import wraps


def retry(times):
    def decorator(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            for attempt in range(times):
                try:
                    return function(*args, **kwargs)
                except ConnectionError:
                    if attempt == times - 1:
                        raise
        return wrapper
    return decorator


calls = []


@retry(3)
def flaky():
    calls.append(1)
    if len(calls) < 3:
        raise ConnectionError("try again")
    return "ok"


print(flaky(), len(calls))  # ok 3
```

In real code add a wait that grows between tries.

**Context manager:** cleans up even after an error.

```python
from contextlib import contextmanager


@contextmanager
def opened(name):
    print("open", name)
    try:
        yield name
    finally:
        print("close", name)


with opened("db"):
    pass
```

## Advanced

**What is the GIL?** In the standard CPython build, one thread runs Python code at a time. Threads and `async` still help when waiting on network or disk. Use processes for heavy CPU work. A free-threaded build without the GIL also exists from 3.13.

**async, threads or processes?** Many waiting calls: `async`. Blocking library: threads. CPU work: processes.

```python
import asyncio


async def call_model(name, gate):
    async with gate:            # limit calls at once
        await asyncio.sleep(0.01)
        return name.upper()


async def main():
    gate = asyncio.Semaphore(2)
    calls = [asyncio.wait_for(call_model(n, gate), timeout=1) for n in ["a", "b", "c"]]
    return await asyncio.gather(*calls)


print(asyncio.run(main()))  # ['A', 'B', 'C']
```

**How is memory freed?** Reference counting, plus a garbage collector for cycles.

**`__slots__`?** Fixes the attribute names of a class and saves memory when there are many objects.

**MRO?** The order Python searches parent classes. See `ClassName.__mro__`.

**Money values?** Use `Decimal`, not `float`.

```python
from decimal import Decimal

print(0.1 + 0.2 == 0.3)                                   # False
print(Decimal("0.1") + Decimal("0.2") == Decimal("0.3"))  # True
```
