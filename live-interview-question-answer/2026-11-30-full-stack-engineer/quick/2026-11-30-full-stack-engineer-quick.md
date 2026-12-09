# Full-Stack Engineering Interview: Quick Guide

Full explanation and code: [2026-11-30-full-stack-engineer-long.md](../long/2026-11-30-full-stack-engineer-long.md)

Tags: react-nextjs-frontend, javascript-typescript, node-backend-api, security-auth

## Main question
Explain what you personally built, then prove fundamentals: how Python and JavaScript run, a retry function, React basics, and blocking vs non-blocking.

## Project answers
- **Scale:** give real numbers (e.g. ~1,000 daily active users).
- **Speed-up:** Measure, Find, Fix, Verify. Aggregations instead of many queries, batching, cache, parallel calls. State before and after (p95).
- **Ownership:** use "I". One feature, 3 minutes: context, my part, a decision, result.
- **Lambda vs EC2:** Lambda for spiky and short work, EC2 for steady and long-running.

## Authentication
- AuthN = who you are. AuthZ = what you may do.
- 401 = not logged in. 403 = not allowed.
- Google sign-in (OAuth/OIDC), then issue a short-lived **JWT** + refresh token.
- Verify signature and expiry. Never put secrets in the token.

## Elasticsearch
Good for: full-text search, aggregations over large read-heavy data. Not for: transactions or sole source of truth.

## Lambda
- AWS provides managed runtimes (Python, Node versions).
- **AWS SAM**: `sam build`, `sam deploy`.
- Layers for shared dependencies. Cold start = slow first call.

## Python and JavaScript
- "Compiled vs interpreted" is about the implementation.
- **Python:** compiled to **bytecode** (`.pyc`), run by the VM.
- **JS (V8):** bytecode + **JIT** to machine code.
- JS "build" = transpile (Babel/TS), bundle, minify. Output is JavaScript.

## Retry function
- Retry only temporary errors: network, timeout, 5xx, 429. Not 4xx.
- **Exponential backoff + jitter.**
- Keep `lastError`. After the last attempt, throw with the cause.
- `await sleep(ms)` pauses without blocking.
- Function must be idempotent. Add a total timeout. Respect `Retry-After`.

```js
async function withRetry(fn, { maxAttempts = 3, baseDelayMs = 200 } = {}) {
  let lastError;
  for (let attempt = 1; attempt <= maxAttempts; attempt++) {
    try { return await fn(attempt); }
    catch (err) {
      lastError = err;
      if (!isRetriable(err) || attempt === maxAttempts) break;
      const d = baseDelayMs * 2 ** (attempt - 1);
      await sleep(d + Math.random() * d * 0.2);
    }
  }
  throw Object.assign(new Error(`Failed: ${lastError.message}`), { cause: lastError });
}
```

## React
- **Library vs framework:** you call a library, a framework calls you (inversion of control).
- **Custom hook:** reuse stateful logic across components (`useFetch`, `useDebounce`).
- **Functional update:** `setCount(p => p + 1)` when new state depends on old state. Avoids stale values and batching bugs.
- **key:** identity for reconciliation. Use a stable id, not the index, not random.
- **Virtual DOM:** diff old vs new tree in memory, patch the real DOM minimally. Benefit = declarative model, not magic speed.

## Blocking vs non-blocking
- JS has one thread and an event loop.
- Blocking holds the thread (`readFileSync`, long loops).
- Non-blocking hands I/O away and resumes later.
- Non-blocking helps **waiting**, not **CPU work**.

## Heavy CPU work (best first)
1. Worker threads.
2. Child process or separate service/queue.
3. WebAssembly or native add-on.
4. Chunk and yield (`setImmediate`, `setTimeout 0`).
5. Streams for big files.

## No threads: pause and resume
- **Chunk, then yield** to the event loop between chunks.
- `setImmediate` / `setTimeout(0)` let other callbacks run. A promise microtask does **not** (can starve).
- Generators can pause and resume, driven in time slices.
- It is **cooperative multitasking**: no preemption, so you must yield.

## Event loop order
Current task, then all **microtasks** (promises), then next **macrotask** (timers, I/O, `setImmediate`).

## Mistakes to avoid
- "Python has no build step."
- Retrying 400/401 errors.
- Array index as key.
- Saying non-blocking fixes CPU-heavy work.
- "We built it" without your own part.
