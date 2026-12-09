# Full-Stack Engineering Interview: Long Guide

Quick version: [2026-11-30-full-stack-engineer-quick.md](../quick/2026-11-30-full-stack-engineer-quick.md)

Tags: react-nextjs-frontend, javascript-typescript, node-backend-api, security-auth

## Main Question

> **Explain what you personally built and owned, then prove your fundamentals.**
> The interviewer starts with your project (scale, speed-up, ownership, authentication, Elasticsearch, Lambda) and then drops to **fundamentals**: how Python and JavaScript run, a retry utility function, library vs framework, React state and keys, the virtual DOM, and how a single-threaded runtime handles heavy work.

**What it means (easy):** Resume claims are checked with basic questions. If you say "I optimized a system", expect "how does Python run your code?". Real depth shows when you can explain **why**, not just **what tool**.

**Short answer (the pattern):**
1. For your project: **numbers** (users, latency before and after), **what you personally did**, **why** each choice.
2. For fundamentals: define the idea in one line, give a small example, mention the trade-off.
3. For coding: clarify requirements, write it, test the edge cases, explain complexity.

---

## Cross Questions

### Cross Question 1: "What is the scale of your product?"

**What it means:** Do you know the numbers? Scale decides the right design.

**Answer (easy):** Give the real numbers and what they mean.

**Answer (technical):** "About 1,000 daily active users. The data side is bigger than the user side: we ingest a large amount of data every day for many stocks." Add peak load, request rate, data size, and the biggest bottleneck. Do not inflate numbers: interviewers will ask follow-ups.

---

### Cross Question 2: "Explain how you improved API response time."

**What it means:** Prove a performance claim with steps, not words.

**Answer (easy):** Say what was slow, what you measured, what you changed, and the new number.

**Answer (technical):** Use **Measure, Find, Fix, Verify**:
1. **Measure:** p50 and p95 latency before.
2. **Find:** pulling data one item at a time (many round trips), repeated work.
3. **Fix:**
   - Replace many small queries with one query using **aggregations** in Elasticsearch.
   - **Batch** requests (fetch many stocks in one call).
   - **Cache** repeat results.
   - Run independent calls **in parallel**.
4. **Verify:** latency after (state it as "from about 1.5 s to about 0.5 s"), plus a load test.

**Lambda or EC2? (a decision you can explain):**

| | Lambda | EC2 |
|---|---|---|
| Good for | Spiky, event-driven, short jobs, no servers to manage | Steady load, long-running work, full control |
| Cost | Pay per run | Pay while running |
| Limits | Time limit, cold starts | You manage patching and scaling |
For an alerting feature with uneven traffic, Lambda is a reasonable fit.

---

### Cross Question 3: "What did you personally own and deliver? Pick one feature or microservice you wrote end to end."

**What it means:** "We" is not an answer. Use "I".

**Answer (easy):** Pick one thing and tell it fully: problem, design, code, release, result.

**Answer (technical):** Pattern **Context, My part, Decision, Result**:
- **Context:** why the feature existed.
- **My part:** "I built the dashboard front-end, the Lambda layer, and the user and authentication microservice."
- **A decision:** a trade-off you chose and why.
- **Result:** one number.
Prepare **one feature** you can explain for 3 minutes, including a bug you hit.

---

### Cross Question 4: "What is the user and authentication microservice? What features?"

**What it means:** Do you know authentication vs authorization?

**Answer (easy):** Authentication = who are you. Authorization = what may you do.

**Answer (technical):**
- **Authentication (AuthN):** proves identity. Example: Google sign-in (OAuth 2.0 / OpenID Connect). The service verifies the token from Google and creates a user.
- **Authorization (AuthZ):** checks permissions. Example: roles (admin, member) or scopes, checked on each request.
- **JWT (JSON Web Token):** a signed token with claims (`sub`, `exp`, roles). The server verifies the signature, so no session lookup is needed.

```text
Client -> Google sign-in -> ID token -> User service verifies it
       -> User service issues JWT (short expiry) + refresh token
Client -> API with  Authorization: Bearer <JWT>
API -> verifies signature, expiry, role -> allows or denies (401 vs 403)
```
- **401** = not logged in. **403** = logged in but not allowed.
- Keep JWTs short-lived, rotate refresh tokens, store them safely (httpOnly cookie), never put secrets in the token.
- B2B note: no complex payments, but you may need **SSO**, roles, and an **audit log**.

---

### Cross Question 5: "When is Elasticsearch useful? Where did you use it?"

**What it means:** Choose tools for a reason.

**Answer (easy):** When you read a lot, search by text, and need fast aggregations over lots of data.

**Answer (technical):**
- **Good for:** full-text search, filtering plus aggregations over large read-heavy data (here: lots of documents per stock per day, queried by ticker and date).
- **Why not only SQL:** text relevance (BM25), fast aggregations on big data, horizontal scaling.
- **Not for:** transactions, strict consistency, or as the only source of truth. Keep the main data in a database and index a copy for search.

---

### Cross Question 6: "What runtime do your Lambda functions use? How is the code bundled? Where does the runtime come from?"

**What it means:** Do you understand what you deploy to?

**Answer (easy):** You upload your code. AWS provides the language runtime for you.

**Answer (technical):**
- **Runtime:** Python (or Node.js). You pick a version in the function settings.
- **Bundling:** with **AWS SAM**, `sam build` installs dependencies and packages the code, then `sam deploy` uploads it through CloudFormation. No minification is needed for Python. For Node you may bundle with esbuild to shrink the package.
- **Runtime source:** AWS provides **managed runtimes** (for example Python 3.12, Node 20 or 22). Your package contains only your code and dependencies. Shared dependencies can go in a **Lambda layer**.
- **Cold start:** the first call after idle time loads the runtime and your code, so it is slower. Reduce package size, or use provisioned concurrency.

---

### Cross Question 7: "Is Python compiled or interpreted? What happens when you run it? What about JavaScript?"

**What it means:** A famous trap. The honest answer is "it is both".

**Answer (easy):** Python first turns your code into a small internal form (bytecode), then a virtual machine runs that. So there is a compile step, and you just do not see it.

**Answer (technical):**
- **"Compiled vs interpreted" describes an implementation, not a language.**
- **Python (CPython):** source `.py`, **compiled to bytecode** (`.pyc` files in `__pycache__`), then the **Python virtual machine** executes the bytecode. There is no separate machine-code binary.
  ```python
  import dis
  def add(a, b): return a + b
  dis.dis(add)    # shows the bytecode the VM runs
  ```
- **JavaScript (V8, in Node and Chrome):** source is parsed to bytecode, run by an interpreter (**Ignition**), and hot code is **JIT compiled** to machine code (**TurboFan**). So "interpreted" is only partly true.
- **"Build" step for JavaScript:** browsers and Node can run modern JavaScript directly. A build is needed for **transpiling** (Babel or TypeScript to older syntax), **bundling** (many files into few), and **minifying**. That output is plain JavaScript.
- **So "what is the output when you build Python?"** Bytecode. For JavaScript the output of a build tool is **JavaScript** (transpiled or bundled).

---

### Cross Question 8: "Write a retry utility for client synchronization. How are retries, errors and delays handled?"

**What it means:** A coding task about reliability. They look at clarity and edge cases.

**Answer (easy):** Try the call. If it fails with a temporary problem, wait and try again, up to a limit. If it is a permanent problem, stop at once.

**Answer (technical):**
- **Inputs:** the async function, `maxAttempts`, `baseDelayMs`, and a way to decide if an error is retriable.
- **Retriable:** network errors, timeouts, `5xx`, `429` (rate limited).
- **Not retriable:** `4xx` such as 400, 401, 403, 404. Retrying cannot fix them.
- **Delay:** **exponential backoff** (delay doubles each time) plus **jitter** (random part), so many clients do not retry at the same moment.
- **State:** a loop counter for the attempt number, and `lastError` for the final failure.
- **Result:** return at the first success. After the last attempt, throw an error that includes the last error.

```js
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

const isRetriable = (err) =>
  !err.status ||               // network error or timeout
  err.status >= 500 ||         // server error
  err.status === 429;          // rate limited

async function withRetry(fn, { maxAttempts = 3, baseDelayMs = 200 } = {}) {
  let lastError;

  for (let attempt = 1; attempt <= maxAttempts; attempt++) {
    try {
      return await fn(attempt);                     // success: return at once
    } catch (err) {
      lastError = err;
      if (!isRetriable(err) || attempt === maxAttempts) break;   // permanent error or out of tries

      const backoff = baseDelayMs * 2 ** (attempt - 1);          // 200, 400, 800...
      const jitter = Math.random() * backoff * 0.2;              // up to 20% extra
      await sleep(backoff + jitter);                             // pause without blocking
    }
  }

  const error = new Error(`Failed after retries: ${lastError.message}`);
  error.cause = lastError;                           // keep the original error
  throw error;
}

// usage
await withRetry(() => fetchJson('/sync'), { maxAttempts: 4 });
```

**Points to say:**
- `await sleep()` pauses this function but **does not block** the event loop.
- The function must be **idempotent**, or the retry can repeat a side effect. (Link: [2026-12-02-system-design-engineer](../../2026-12-02-system-design-engineer/long/2026-12-02-system-design-engineer-long.md).)
- Add a **total timeout** and respect a `Retry-After` header if present.
- Test: succeeds first time, succeeds on 3rd try, permanent error stops at once, all attempts fail.

---

### Cross Question 9: "Library vs framework?"

**What it means:** A classic fundamentals check.

**Answer (easy):** You call a library. A framework calls you.

**Answer (technical):** The difference is **inversion of control**.
- **Library (React):** you decide when to call it. You choose routing, state management and structure yourself.
- **Framework (Angular, Next.js, Laravel):** it defines the structure and **calls your code** at the right time. It brings routing, forms, dependency injection and conventions.
- Trade-off: a library is flexible but you must make many decisions. A framework is faster to start and consistent but less flexible.
- React is called a library, but with Next.js it becomes framework-like.

---

### Cross Question 10: "When would you write a custom hook?"

**What it means:** Do you know how to reuse logic in React?

**Answer (easy):** When the same stateful logic is used in more than one component.

**Answer (technical):** A custom hook is a function whose name starts with `use` and which uses other hooks. It shares **logic**, not UI.

```jsx
function useFetch(url) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const controller = new AbortController();
    fetch(url, { signal: controller.signal })
      .then((r) => r.json()).then(setData)
      .catch((e) => e.name !== 'AbortError' && setError(e))
      .finally(() => setLoading(false));
    return () => controller.abort();         // cleanup
  }, [url]);

  return { data, loading, error };
}
```
Good uses: data fetching, form handling, debounce, `useLocalStorage`, toggles that call APIs.

---

### Cross Question 11: "Why use a functional (callback) state update?"

**What it means:** Do you understand how React batches updates?

**Answer (easy):** When the new value depends on the old value, ask React for the latest old value instead of using what you saw earlier.

**Answer (technical):** State updates are **batched** and the value in your closure can be **stale**.

```jsx
// Bug: both calls use the same stale `count`, result is +1
setCount(count + 1);
setCount(count + 1);

// Correct: each update receives the latest value, result is +2
setCount((prev) => prev + 1);
setCount((prev) => prev + 1);
```
Also needed inside timers, async callbacks and effects, where `count` may be old. Rule: **if the new state depends on the previous state, use the functional form.**

---

### Cross Question 12: "Why use a `key` when rendering a list?"

**What it means:** Common misunderstanding: keys are not only for speed.

**Answer (easy):** The key tells React which item is which, so it can keep the right item when the list changes.

**Answer (technical):**
- During reconciliation React matches old and new children by **key**. With stable keys it moves, adds or removes the right elements, and **keeps their state** (an input's text, a checkbox).
- Without keys, or with an **index as key** in a list that changes order, state can attach to the wrong item and the UI shows wrong data.
- Use a **stable unique id** (`item.id`), not the array index and not `Math.random()`.
- Without keys the app "works", but you get warnings, extra re-creation of elements, and subtle bugs.

---

### Cross Question 13: "How does React know what to re-render? Why a Virtual DOM?"

**What it means:** The rendering model.

**Answer (easy):** React keeps a light copy of the page in memory, compares the old and new copies, and changes only what is different.

**Answer (technical):**
1. State or props change, so the component function runs again and returns a new tree of elements (the **virtual DOM**, plain JavaScript objects).
2. **Reconciliation (diffing):** React compares the new tree with the previous one. Rules: different element types are replaced, same type is updated, children are matched by key.
3. **Commit:** React applies only the **minimal changes** to the real DOM.
- **Why:** real DOM operations (layout, paint) are expensive. Comparing plain objects is cheap. The benefit is a **declarative** programming model (describe the UI for a state), with efficient updates handled for you.
- Note: the virtual DOM is not magic fast. A hand-tuned update can be faster. The win is correctness and developer experience at scale.

---

### Cross Question 14: "Define blocking and non-blocking."

**What it means:** The event loop.

**Answer (easy):** Blocking = the program stands still waiting. Non-blocking = it starts the job and does other work until the job tells it that it is done.

**Answer (technical):**
- JavaScript runs on **one thread**, with an **event loop** that takes tasks from queues.
- **Blocking:** code that holds the thread, for example `fs.readFileSync`, a long `for` loop, `JSON.parse` of a huge string. Nothing else runs (no requests answered, no clicks handled).
- **Non-blocking:** I/O is handed to the OS or to **libuv's thread pool**, and a callback or promise resolves later (`fs.promises.readFile`, `fetch`).
```js
// blocking: the server cannot answer anyone else while this runs
const data = fs.readFileSync('big.json');

// non-blocking
const data = await fs.promises.readFile('big.json');
```
- Important: non-blocking helps with **waiting** (I/O). It does **not** help with heavy **CPU work**, which still blocks the thread.

---

### Cross Question 15: "How do you do a compute-heavy task without blocking?"

**What it means:** CPU-bound work in a single-threaded runtime.

**Answer (easy):** Move the heavy work somewhere else, or cut it into small pieces and let other work run between the pieces.

**Answer (technical):** Options, best first:
1. **Worker threads** (`worker_threads` in Node, Web Workers in browsers): real parallel threads, with messages passed between them.
2. **Child processes** or a **separate service** (a queue and a worker): isolation and scale, as in [2026-12-02-system-design-engineer](../../2026-12-02-system-design-engineer/long/2026-12-02-system-design-engineer-long.md).
3. **Native add-on or WebAssembly** for a hot algorithm.
4. **Chunking** (cooperative): split the work and yield between chunks.
5. **Streams** for large files: process piece by piece, with back-pressure.

```js
// worker thread (Node)
const { Worker } = require('node:worker_threads');
function runHeavy(input) {
  return new Promise((resolve, reject) => {
    const w = new Worker('./heavy.js', { workerData: input });
    w.on('message', resolve);
    w.on('error', reject);
  });
}
```

---

### Cross Question 16: "Without threads, how do you pause a huge task, let others run, and resume later?"

**What it means:** Cooperative multitasking in one thread.

**Answer (easy):** Do a small part, step aside so others can run, then come back for the next part.

**Answer (technical):** Break the job into chunks and **yield to the event loop** between chunks.

```js
async function processAll(items, chunkSize = 1000) {
  for (let i = 0; i < items.length; i += chunkSize) {
    items.slice(i, i + chunkSize).forEach(processItem);   // one small chunk
    await new Promise((r) => setImmediate(r));            // let I/O and other callbacks run
  }
}
```
- `setImmediate` or `setTimeout(0)` give the event loop a chance to run **other callbacks**. A plain `Promise.resolve()` (microtask) does **not**, because microtasks run before the loop continues, so it can starve everything else.
- **Generators** (`function*` with `yield`) can pause and resume a function, and you drive them in chunks:
```js
function* work(items) {
  for (const item of items) { processItem(item); yield; }   // pause point
}
const it = work(items);
(function step() {
  const t = Date.now();
  while (Date.now() - t < 10) { if (it.next().done) return; }   // up to 10 ms per slice
  setTimeout(step);                                           // then yield to the loop
})();
```
- In browsers: `requestIdleCallback` or `scheduler.yield()` (React's concurrent rendering uses the same idea).

---

### Cross Question 17: "How does context switching work in a purely single-threaded environment?"

**What it means:** The deep version of the previous question.

**Answer (easy):** There is no real switching. The code **chooses** to give control back, and the event loop picks the next task.

**Answer (technical):**
- This is **cooperative multitasking**: each task runs until it finishes or awaits. Nothing interrupts it (unlike an operating system, which **preempts** threads).
- `await` or a callback return hands control back to the **event loop**.
- The loop order: run the current task, then all **microtasks** (promises), then the next **macrotask** (timers, I/O callbacks, `setImmediate`).
- So the answer to "how do we keep it non-blocking": **never run long CPU work inline**. Wait on I/O asynchronously, chunk the work, or move it to workers, other processes or services.
- A good honest line if you forget the detail: "The runtime cannot interrupt my code, so I must yield voluntarily, and for real parallel CPU work I need a worker thread or another process."

---

## Quick Fundamentals Table

| Topic | One line |
|---|---|
| AuthN vs AuthZ | Who are you vs what may you do (401 vs 403) |
| JWT | Signed token, verify signature and expiry, keep it short-lived |
| Python | Compiled to bytecode, run by a VM (not a pure interpreter) |
| JavaScript V8 | Bytecode plus JIT to machine code |
| Build for JS | Transpile, bundle, minify (not required to run) |
| Retry | Backoff + jitter, retry only temporary errors, keep last error |
| Library vs framework | You call a library. A framework calls you |
| Functional setState | Use it when the new state depends on the old state |
| `key` | Identity for reconciliation, use a stable id |
| Virtual DOM | Diff in memory, patch the real DOM minimally |
| Blocking | Holds the single thread |
| Heavy CPU work | Worker thread, child process, service, or chunk and yield |

## Common Mistakes
- "Python is interpreted, so there is no build" (there is a bytecode compile step).
- Retrying every error, including 400 and 401.
- Using the array index as a `key`.
- Saying non-blocking solves CPU-heavy work (it only solves waiting).
- "We built it" with no personal ownership details.
