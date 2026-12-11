# Full-Stack Engineering Interview (Hinglish): Quick Guide

Poori explanation aur code: [hinglish long](../long/2026-11-30-full-stack-engineer-hinglish-long.md) | English: [quick](../../2026-11-30-full-stack-engineer/quick/2026-11-30-full-stack-engineer-quick.md)

Tags: react-nextjs-frontend, javascript-typescript, node-backend-api, security-auth

## Main question
Batao tumne personally kya banaya, phir fundamentals prove karo: Python aur JavaScript kaise chalte hain, retry function, React basics, aur blocking vs non-blocking.

## Project answers
- **Scale:** asli numbers do (jaise ~1,000 daily active users).
- **Speed-up:** Measure, Find, Fix, Verify. Bahut queries ki jagah aggregations, batching, cache, parallel calls. Pehle aur baad batao (p95).
- **Ownership:** "Main" use karo. Ek feature, 3 minute: context, meri bhoomika, ek decision, result.
- **Lambda vs EC2:** spiky aur chhote kaam ke liye Lambda, steady aur lambe kaam ke liye EC2.

## Authentication
- AuthN = tum kaun ho. AuthZ = tum kya kar sakte ho.
- 401 = login nahi. 403 = allowed nahi.
- Google sign-in (OAuth/OIDC), phir chhote time ka **JWT** + refresh token.
- Signature aur expiry verify karo. Token mein kabhi secrets nahi.

## Elasticsearch
Achha: full-text search, bade read-heavy data par aggregations. Nahi: transactions ya akela source of truth.

## Lambda
- AWS managed runtimes deta hai (Python, Node versions).
- **AWS SAM**: `sam build`, `sam deploy`.
- Shared dependencies ke liye layers. Cold start = slow pehli call.

## Python aur JavaScript
- "Compiled vs interpreted" implementation ke baare mein hai.
- **Python:** **bytecode** mein compile (`.pyc`), VM chalati hai.
- **JS (V8):** bytecode + machine code ke liye **JIT**.
- JS "build" = transpile (Babel/TS), bundle, minify. Output JavaScript hai.

## Retry function
- Sirf temporary errors retry karo: network, timeout, 5xx, 429. 4xx nahi.
- **Exponential backoff + jitter.**
- `lastError` rakho. Aakhri attempt ke baad cause ke saath throw.
- `await sleep(ms)` bina block kiye pause karta hai.
- Function idempotent ho. Total timeout jodo. `Retry-After` ka samman.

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
- **Library vs framework:** library ko tum call karte ho, framework tumhe call karta hai (inversion of control).
- **Custom hook:** components ke beech stateful logic reuse (`useFetch`, `useDebounce`).
- **Functional update:** naya state purane par depend ho to `setCount(p => p + 1)`. Stale values aur batching bugs se bachata hai.
- **key:** reconciliation ki identity. Stable id use karo, index nahi, random nahi.
- **Virtual DOM:** memory mein purana vs naya tree diff, real DOM par minimal patch. Fayda = declarative model, jaadui speed nahi.

## Blocking vs non-blocking
- JS ka ek thread aur event loop hai.
- Blocking thread pakadta hai (`readFileSync`, lambe loops).
- Non-blocking I/O door deta hai aur baad mein resume karta hai.
- Non-blocking **intezaar** mein madad karta hai, **CPU kaam** mein nahi.

## Heavy CPU kaam (behtar pehle)
1. Worker threads.
2. Child process ya alag service/queue.
3. WebAssembly ya native add-on.
4. Chunk aur yield (`setImmediate`, `setTimeout 0`).
5. Bade files ke liye Streams.

## Threads nahi: pause aur resume
- **Chunk, phir** chunks ke beech event loop ko **yield**.
- `setImmediate` / `setTimeout(0)` doosre callbacks chalne dete hain. Promise microtask **nahi** (bhookha rakh sakta hai).
- Generators pause aur resume kar sakte hain, time slices mein chalaye jaate hain.
- Yeh **cooperative multitasking** hai: preemption nahi, isliye yield karna padta hai.

## Event loop ka order
Current task, phir saare **microtasks** (promises), phir agla **macrotask** (timers, I/O, `setImmediate`).

## Mistakes jo avoid karni hain
- "Python mein build step nahi hota."
- 400/401 errors retry karna.
- Array index as key.
- Yeh kehna ki non-blocking CPU-heavy kaam theek karta hai.
- Apne hisse ke bina "hum ne banaya".
