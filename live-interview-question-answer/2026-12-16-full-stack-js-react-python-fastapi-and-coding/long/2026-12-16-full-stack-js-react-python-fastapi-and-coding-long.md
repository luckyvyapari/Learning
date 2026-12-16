# 2026-12-16 Full-Stack Screen: JavaScript/Node.js, React.js, Python/FastAPI & Coding

**Tags:** `javascript-typescript`, `react-nextjs-frontend`, `python`, `node-backend-api`, `coding-dsa`

---

## 1. JavaScript & Node.js

### Q1. How does the JavaScript Event Loop work?
- **Strong Answer:** JavaScript executes synchronous code on a single **Call Stack**. Async operations (timers, `fetch`, I/O) are offloaded to Web APIs / libuv. When they finish, their callbacks are queued:
  1. **Microtask Queue** (`Promise.then/catch/finally`, `queueMicrotask`, `MutationObserver`) — drained **completely** after every call stack empty.
  2. **Macrotask / Task Queue** (`setTimeout`, `setInterval`, I/O callbacks) — **one** task runs per loop tick, followed by draining all microtasks again.

### Q2. `Promise.all()` vs `Promise.allSettled()`.
- **Strong Answer:**
  - `Promise.all(promises)`: Resolves when **all** succeed; **rejects immediately** on the first failure (fail-fast). Use when all results are required together.
  - `Promise.allSettled(promises)`: Waits for **all** promises to finish regardless of success/failure, returning `[{ status: 'fulfilled', value } | { status: 'rejected', reason }]`. Use for independent batch operations (e.g., sending notifications, calling multiple webhooks).

### Q3. Does `Promise.all()` cancel other requests when one fails?
- **Strong Answer:** **No.** `Promise.all()` only short-circuits its *returned promise* on the first rejection—already-started `fetch`/async requests continue running in the background unless you explicitly pass an `AbortController` (`signal`) and call `controller.abort()`.

### Q4. What causes memory leaks in JavaScript?
- **Strong Answer:** Forgotten timers/intervals (`setInterval`), unremoved event listeners, detached DOM references held in variables/closures, unbounded global caches/Maps, and accidental globals.

### Q5. Can closures cause memory leaks?
- **Strong Answer:** **Yes.** A closure keeps its lexical scope alive as long as the inner function is reachable. If a long-lived closure (e.g., an event listener or global callback) references a large object or DOM node, the garbage collector cannot free it.

### Q6. Explain closures using a counter example.
- **Strong Answer:** A closure is a function that remembers variables from its outer lexical scope even after the outer function has returned:
```js
function createCounter() {
  let count = 0;
  return function () {
    count += 1;
    return count;
  };
}
```

### Q7. How do multiple closure instances maintain independent state?
- **Strong Answer:** Each call to `createCounter()` creates a **new execution context and a fresh lexical environment** with its own private `count` variable. `c1 = createCounter()` and `c2 = createCounter()` point to separate scopes, so incrementing `c1` never affects `c2`.

---

## 2. React.js

### Q8. Difference between `useEffect` and `useLayoutEffect`.
- **Strong Answer:**
  - `useEffect`: Runs **asynchronously after** the browser paints the screen—non-blocking. Use for API calls, subscriptions, logging.
  - `useLayoutEffect`: Runs **synchronously after DOM mutations, before** browser paint. Use only when measuring DOM layout (`getBoundingClientRect`) or preventing visual flicker.

### Q9. How do you prevent race conditions in API calls inside `useEffect`?
- **Strong Answer:** Use an `AbortController` in the cleanup function (cancels stale in-flight `fetch` requests) or an `ignore` boolean flag so out-of-order responses from older queries never overwrite newer state:
```js
useEffect(() => {
  const controller = new AbortController();
  fetch(`/api/search?q=${query}`, { signal: controller.signal })
    .then((r) => r.json())
    .then(setData)
    .catch((err) => {
      if (err.name !== "AbortError") setError(err);
    });
  return () => controller.abort();
}, [query]);
```

### Q10. How do you identify memory leaks in React applications?
- **Strong Answer:** Watch for uncleaned `setInterval`/WebSocket/event listeners in `useEffect` cleanup, stale async `setState` calls, and growing heap snapshots in **Chrome DevTools Memory tab** (comparing heap snapshots before/after navigating between routes to spot retained detached DOM nodes or components) + **React DevTools Profiler**.

### Q11. How would you architect an enterprise dashboard with authentication and user profiles?
- **Strong Answer:**
  - **Auth:** HTTP-only secure cookies (or OIDC/OAuth2 + short-lived access token + refresh flow), protected route wrappers, and RBAC permission guards.
  - **Data & State:** TanStack Query (React Query) for server state caching/invalidation/retries; minimal Context/Zustand for UI/auth session state.
  - **Structure:** Feature-based folders (`features/auth`, `features/profile`, `features/analytics`), route-level code splitting (`React.lazy`), shared typed API client with error boundaries, and centralized telemetry/logging.

### Q12. Server state vs client state – how do you manage them?
- **Strong Answer:**
  - **Server state** (API data, user profiles, paginated tables): Asynchronous, cached, shared, can go stale -> manage with **TanStack Query / SWR** (caching, background refetch, optimistic updates).
  - **Client state** (modals, theme, form inputs, selected tab): Synchronous, local to browser -> manage with `useState`/`useReducer` locally, or Context/Zustand when shared.

### Q13. How do you prevent unnecessary re-renders?
- **Strong Answer:** Keep state as **local** as possible (colocate state), split large components so fast-changing state doesn't re-render heavy siblings, pass `children` as props, derive values during render instead of extra `useEffect` + `setState`, and use stable keys in lists.

### Q14. When should you use `React.memo`, `useMemo`, and `useCallback`?
- **Strong Answer:** Only after profiling (avoid premature optimization):
  - `React.memo`: Wrap a pure child component when its parent re-renders often with the **same props** and the child is expensive to render.
  - `useMemo`: Memoize an **expensive computation** or preserve object/array reference identity passed to a `React.memo` child.
  - `useCallback`: Preserve **function reference identity** when passing callbacks to `React.memo` children or `useEffect` dependency arrays.

---

## 3. Python & FastAPI

### Q15. Which Python libraries have you used?
- **Strong Answer:** FastAPI, Pydantic, `httpx`, SQLAlchemy / `sqlite3`, Playwright, Pytest, LangChain, LangGraph, Ollama, Neo4j Python driver (`neo4j`), NumPy/pandas.

### Q16. Have you worked with SQLAlchemy?
- **Strong Answer:** Yes—defining declarative models, managing sessions with context managers (`with Session(engine) as session:` or `async_sessionmaker`), writing joins/filters, and handling migrations with Alembic.

### Q17. How do you connect Python applications to databases?
- **Strong Answer:** Using connection pools via SQLAlchemy (`create_engine` / `create_async_engine` with `pool_size`, `max_overflow`, `pool_pre_ping=True`) or async drivers (`asyncpg` for Postgres, `aiomysql`, `neo4j` driver), loading credentials from environment variables (`pydantic-settings`), and scoping one session per request via FastAPI `Depends`.

### Q18. Why might a FastAPI application freeze under heavy traffic when calling a third-party payment gateway?
- **Strong Answer:** Calling a **blocking synchronous HTTP client** (like `requests.post(...)` or `time.sleep()`) inside an **`async def`** FastAPI route blocks the **single asyncio event loop thread**. While waiting on the payment gateway, *no other request* on that worker can be served—causing the entire app to freeze.
- **Fix:** Use an async client (`httpx.AsyncClient`) with explicit timeouts + retries, or define the route as sync `def` (so FastAPI runs it in a threadpool), or offload slow payment webhooks to a background queue.

### Q19. What is `httpx.AsyncClient`?
- **Strong Answer:** An **async-native HTTP client** for Python (`await client.post(...)`) that supports HTTP/1.1 & HTTP/2, connection pooling, timeouts, and integrates cleanly with `asyncio` and FastAPI without blocking the event loop.

### Q20. How do you implement asynchronous API calls in Python?
- **Strong Answer:**
```python
import asyncio
import httpx

async def fetch_all(urls: list[str]) -> list[int]:
    sem = asyncio.Semaphore(10)  # bound concurrency
    async with httpx.AsyncClient(timeout=5.0) as client:
        async def get_one(url: str) -> int:
            async with sem:
                resp = await client.get(url)
                return resp.status_code
        return await asyncio.gather(*(get_one(u) for u in urls))
```

### Q21. What is CORS?
- **Strong Answer:** **Cross-Origin Resource Sharing**—a browser security mechanism that blocks a frontend (e.g., `https://app.example.com`) from calling a backend on a different origin (scheme + domain + port, e.g., `https://api.example.com`) unless the server explicitly sends `Access-Control-Allow-Origin` (and handles `OPTIONS` preflight requests). Configured in FastAPI via `CORSMiddleware` with explicit allowed origins (never `*` with credentials).

---

## 4. Coding Questions

### Coding 1. Separate even and odd numbers
```python
nums = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]
even = [n for n in nums if n % 2 == 0]
odd = [n for n in nums if n % 2 != 0]
print("Even:", even)  # [2, 4, 6, 8, 10, 12, 14]
print("Odd:", odd)    # [1, 3, 5, 7, 9, 11, 13]
```

### Coding 2. Aggregate values from a list of dictionaries
```python
from collections import defaultdict

items = [{"x": 10}, {"x": 20}, {"y": 30}, {"y": 40}, {"z": 20}]
totals: dict[str, int] = defaultdict(int)
for d in items:
    for k, v in d.items():
        totals[k] += v

result = [{k: v} for k, v in totals.items()]
print(result)  # [{'x': 30}, {'y': 70}, {'z': 20}]
```

### Coding 3. JavaScript Closure – Counter
```js
const counter = createCounter();
console.log(counter()); // 1
console.log(counter()); // 2
```
- **Why:** `counter` retains access to `count` in its closure; each call mutates and returns the updated `count`.

### Coding 4. JavaScript `var` and Closure in a Loop
```js
const fns = [];
for (var i = 0; i < 3; i++) {
  fns.push(() => i * 2);
}
console.log(fns[0](), fns[1](), fns[2]()); // 6, 6, 6
```
- **Why:** `var` is **function-scoped** (not block-scoped), so all 3 closures share the **same** `i` variable, which is `3` after the loop finishes (`3 * 2 = 6`). Using `let i` fixes it (`0, 2, 4`) because `let` creates a fresh binding per iteration.
