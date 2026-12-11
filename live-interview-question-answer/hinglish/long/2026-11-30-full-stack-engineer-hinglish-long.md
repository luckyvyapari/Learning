# Full-Stack Engineering Interview (Hinglish): Long Guide

English version: [long](../../2026-11-30-full-stack-engineer/long/2026-11-30-full-stack-engineer-long.md) | Quick: [hinglish quick](../quick/2026-11-30-full-stack-engineer-hinglish-quick.md)

Tags: react-nextjs-frontend, javascript-typescript, node-backend-api, security-auth

## Main Question

> **Batao tumne personally kya banaya aur own kiya, phir apne fundamentals prove karo.**
> Interviewer tumhare project (scale, speed-up, ownership, authentication, Elasticsearch, Lambda) se shuru karta hai, phir **fundamentals** par aata hai: Python aur JavaScript kaise chalte hain, retry utility function, library vs framework, React state aur keys, virtual DOM, aur single-threaded runtime heavy kaam kaise sambhalta hai.

**Matlab (easy):** Resume ke claims basic sawalon se check hote hain. Agar tum bolo "maine system optimize kiya", to "Python tumhara code kaise chalata hai?" ki ummeed rakho. Asli depth tab dikhti hai jab tum **kyun** samjha sako, sirf **kaun sa tool** nahi.

**Short answer (pattern):**
1. Project ke liye: **numbers** (users, latency pehle aur baad), **tumne personally kya kiya**, har choice **kyun**.
2. Fundamentals ke liye: idea ek line mein define karo, chhota example do, trade-off batao.
3. Coding ke liye: requirements clarify karo, likho, edge cases test karo, complexity samjhao.

---

## Cross Questions

### Cross Question 1: "Tumhare product ka scale kya hai?"

**Matlab:** Kya tumhe numbers pata hain? Scale sahi design tay karta hai.

**Answer (easy):** Asli numbers do aur batao unka matlab kya hai.

**Answer (technical):** "Lagbhag 1,000 daily active users. Data side user side se bada hai: hum roz bahut saare stocks ka bahut data ingest karte hain." Peak load, request rate, data size aur sabse bada bottleneck jodo. Numbers fulao mat: interviewers follow-up poochte hain.

---

### Cross Question 2: "Batao API response time kaise improve kiya."

**Matlab:** Performance claim ko words se nahi, steps se prove karo.

**Answer (easy):** Bolo kya slow tha, kya naapa, kya badla, aur naya number.

**Answer (technical):** **Measure, Find, Fix, Verify** use karo:
1. **Measure:** pehle p50 aur p95 latency.
2. **Find:** data ek ek item karke kheenchna (bahut round trips), baar baar wahi kaam.
3. **Fix:**
   - Bahut saari chhoti queries ki jagah Elasticsearch ki **aggregations** wali ek query.
   - Requests **batch** karo (ek call mein kai stocks fetch).
   - Repeat results **cache** karo.
   - Independent calls **parallel** chalao.
4. **Verify:** baad ki latency ("lagbhag 1.5 s se lagbhag 0.5 s" ki tarah), plus load test.

**Lambda ya EC2? (decision jo samjha sako):**

| | Lambda | EC2 |
|---|---|---|
| Kab achha | Spiky, event-driven, chhote jobs, servers manage nahi karne | Steady load, lambe chalne wala kaam, poora control |
| Cost | Har run ke hisaab se | Jab tak chale tab tak |
| Limits | Time limit, cold starts | Patching aur scaling khud sambhalna |
Uneven traffic wali alerting feature ke liye Lambda ek theek fit hai.

---

### Cross Question 3: "Tumne personally kya own aur deliver kiya? Ek feature ya microservice batao jo end to end likha ho."

**Matlab:** "Hum" jawab nahi hai. "Main" use karo.

**Answer (easy):** Ek cheez chuno aur poori batao: problem, design, code, release, result.

**Answer (technical):** Pattern **Context, My part, Decision, Result**:
- **Context:** feature kyun tha.
- **My part:** "Maine dashboard front-end, Lambda layer, aur user aur authentication microservice banaye."
- **Ek decision:** trade-off jo chuna aur kyun.
- **Result:** ek number.
**Ek feature** taiyaar rakho jise tum 3 minute samjha sako, jisme ek bug bhi ho jo tumhe mila.

---

### Cross Question 4: "User aur authentication microservice kya hai? Kaun se features?"

**Matlab:** Kya tum authentication aur authorization ka fark jaante ho?

**Answer (easy):** Authentication = tum kaun ho. Authorization = tum kya kar sakte ho.

**Answer (technical):**
- **Authentication (AuthN):** identity prove karta hai. Example: Google sign-in (OAuth 2.0 / OpenID Connect). Service Google ka token verify karti hai aur user banati hai.
- **Authorization (AuthZ):** permissions check karta hai. Example: roles (admin, member) ya scopes, har request par check.
- **JWT (JSON Web Token):** claims (`sub`, `exp`, roles) wala signed token. Server signature verify karta hai, isliye session lookup nahi chahiye.

```text
Client -> Google sign-in -> ID token -> User service verifies it
       -> User service issues JWT (short expiry) + refresh token
Client -> API with  Authorization: Bearer <JWT>
API -> verifies signature, expiry, role -> allows or denies (401 vs 403)
```
- **401** = login nahi hai. **403** = login hai lekin allowed nahi.
- JWTs chhote time ke rakho, refresh tokens rotate karo, safely store karo (httpOnly cookie), token mein kabhi secrets mat daalo.
- B2B note: complex payments nahi, lekin **SSO**, roles aur **audit log** chahiye ho sakte hain.

---

### Cross Question 5: "Elasticsearch kab kaam ka hai? Tumne kahan use kiya?"

**Matlab:** Tools wajah se chuno.

**Answer (easy):** Jab bahut padhna ho, text se search karni ho, aur bahut saare data par tez aggregations chahiye.

**Answer (technical):**
- **Achha kab:** full-text search, bade read-heavy data par filtering plus aggregations (yahan: har stock ke liye roz bahut documents, ticker aur date se query).
- **Sirf SQL kyun nahi:** text relevance (BM25), bade data par tez aggregations, horizontal scaling.
- **Kab nahi:** transactions, strict consistency, ya akela source of truth. Main data database mein rakho aur search ke liye uski copy index karo.

---

### Cross Question 6: "Tumhare Lambda functions kaun sa runtime use karte hain? Code kaise bundle hota hai? Runtime kahan se aata hai?"

**Matlab:** Kya tum samajhte ho ki kahan deploy kar rahe ho?

**Answer (easy):** Tum apna code upload karte ho. Language runtime AWS deta hai.

**Answer (technical):**
- **Runtime:** Python (ya Node.js). Function settings mein version chunte ho.
- **Bundling:** **AWS SAM** ke saath, `sam build` dependencies install karke code package karta hai, phir `sam deploy` CloudFormation ke through upload karta hai. Python ke liye minification nahi chahiye. Node ke liye package chhota karne ke liye esbuild se bundle kar sakte ho.
- **Runtime ka source:** AWS **managed runtimes** deta hai (jaise Python 3.12, Node 20 ya 22). Tumhare package mein sirf tumhara code aur dependencies hote hain. Shared dependencies **Lambda layer** mein ja sakti hain.
- **Cold start:** idle ke baad pehli call runtime aur code load karti hai, isliye slow. Package size chhota karo, ya provisioned concurrency use karo.

---

### Cross Question 7: "Python compiled hai ya interpreted? Chalane par kya hota hai? JavaScript ka kya?"

**Matlab:** Famous trap. Honest answer hai "dono".

**Answer (easy):** Python pehle tumhare code ko ek chhote internal form (bytecode) mein badalta hai, phir ek virtual machine use chalati hai. To compile step hai, bas dikhta nahi.

**Answer (technical):**
- **"Compiled vs interpreted" ek implementation ko describe karta hai, language ko nahi.**
- **Python (CPython):** source `.py`, **bytecode mein compile** (`__pycache__` mein `.pyc` files), phir **Python virtual machine** bytecode execute karti hai. Alag machine-code binary nahi banta.
  ```python
  import dis
  def add(a, b): return a + b
  dis.dis(add)    # shows the bytecode the VM runs
  ```
- **JavaScript (V8, Node aur Chrome mein):** source ko bytecode mein parse karte hain, interpreter (**Ignition**) chalata hai, aur hot code ko machine code mein **JIT compile** karte hain (**TurboFan**). To "interpreted" sirf aanshik sach hai.
- **JavaScript ke liye "build" step:** browsers aur Node modern JavaScript seedha chala sakte hain. Build **transpiling** (Babel ya TypeScript se purani syntax), **bundling** (kai files se kam files), aur **minifying** ke liye chahiye. Uska output plain JavaScript hota hai.
- **To "Python build karne par output kya hai?"** Bytecode. JavaScript ke liye build tool ka output **JavaScript** hai (transpiled ya bundled).

---

### Cross Question 8: "Client synchronization ke liye retry utility likho. Retries, errors aur delays kaise handle honge?"

**Matlab:** Reliability par coding task. Woh clarity aur edge cases dekhte hain.

**Answer (easy):** Call try karo. Temporary problem se fail ho to ruko aur limit tak dobara try karo. Permanent problem ho to turant ruk jao.

**Answer (technical):**
- **Inputs:** async function, `maxAttempts`, `baseDelayMs`, aur yeh tay karne ka tareeka ki error retriable hai ya nahi.
- **Retriable:** network errors, timeouts, `5xx`, `429` (rate limited).
- **Retriable nahi:** `4xx` jaise 400, 401, 403, 404. Retry se yeh theek nahi hote.
- **Delay:** **exponential backoff** (har baar delay double) plus **jitter** (random hissa), taaki bahut saare clients ek hi pal mein retry na karein.
- **State:** attempt number ke liye loop counter, aur aakhri failure ke liye `lastError`.
- **Result:** pehli success par return. Aakhri attempt ke baad, aakhri error ke saath error throw karo.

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

**Jo points bolne hain:**
- `await sleep()` is function ko pause karta hai lekin event loop ko **block nahi** karta.
- Function **idempotent** hona chahiye, warna retry se side effect repeat ho sakta hai. (Link: [2026-12-02-system-design-engineer](../../2026-12-02-system-design-engineer/long/2026-12-02-system-design-engineer-long.md).)
- **Total timeout** jodo aur `Retry-After` header ho to uska samman karo.
- Test: pehli baar success, 3rd try par success, permanent error turant rukta hai, saari attempts fail.

---

### Cross Question 9: "Library vs framework?"

**Matlab:** Classic fundamentals check.

**Answer (easy):** Library ko tum call karte ho. Framework tumhe call karta hai.

**Answer (technical):** Fark **inversion of control** ka hai.
- **Library (React):** kab call karna hai tum tay karte ho. Routing, state management aur structure tum khud chunte ho.
- **Framework (Angular, Next.js, Laravel):** structure define karta hai aur sahi waqt par **tumhara code call** karta hai. Routing, forms, dependency injection aur conventions saath laata hai.
- Trade-off: library flexible hai lekin tumhe bahut decisions lene padte hain. Framework shuru karne mein tez aur consistent hai lekin kam flexible.
- React ko library kehte hain, lekin Next.js ke saath woh framework jaisa ban jaata hai.

---

### Cross Question 10: "Custom hook kab likhoge?"

**Matlab:** Kya tum React mein logic reuse karna jaante ho?

**Answer (easy):** Jab wahi stateful logic ek se zyada components mein use ho.

**Answer (technical):** Custom hook ek function hai jiska naam `use` se shuru hota hai aur jo doosre hooks use karta hai. Yeh **logic** share karta hai, UI nahi.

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
Achhe use: data fetching, form handling, debounce, `useLocalStorage`, API call karne wale toggles.

---

### Cross Question 11: "Functional (callback) state update kyun use karte hain?"

**Matlab:** Kya tum samajhte ho React updates ko batch kaise karta hai?

**Answer (easy):** Jab naya value purane value par depend kare, to React se latest purana value maango, jo tumne pehle dekha use nahi.

**Answer (technical):** State updates **batch** hote hain aur tumhare closure ki value **stale** ho sakti hai.

```jsx
// Bug: both calls use the same stale `count`, result is +1
setCount(count + 1);
setCount(count + 1);

// Correct: each update receives the latest value, result is +2
setCount((prev) => prev + 1);
setCount((prev) => prev + 1);
```
Timers, async callbacks aur effects ke andar bhi zaroori, jahan `count` purana ho sakta hai. Rule: **agar naya state pichhle state par depend karta hai to functional form use karo.**

---

### Cross Question 12: "List render karte waqt `key` kyun use karte hain?"

**Matlab:** Aam galatfehmi: keys sirf speed ke liye nahi hain.

**Answer (easy):** Key React ko batati hai ki kaun sa item kaun sa hai, taaki list badalne par woh sahi item ko bacha sake.

**Answer (technical):**
- Reconciliation mein React purane aur naye children ko **key** se match karta hai. Stable keys ke saath woh sahi elements ko move, add ya remove karta hai, aur **unki state bachata hai** (input ka text, checkbox).
- Keys ke bina, ya order badalne wali list mein **index as key** se, state galat item se jud sakti hai aur UI galat data dikhati hai.
- **Stable unique id** (`item.id`) use karo, array index nahi aur `Math.random()` nahi.
- Keys ke bina app "chalta" hai, lekin warnings, elements ka extra re-creation aur subtle bugs milte hain.

---

### Cross Question 13: "React ko kaise pata chalta hai kya re-render karna hai? Virtual DOM kyun?"

**Matlab:** Rendering model.

**Answer (easy):** React page ki ek halki copy memory mein rakhta hai, purani aur nayi copy compare karta hai, aur sirf jo alag hai woh badalta hai.

**Answer (technical):**
1. State ya props badalte hain, to component function dobara chalta hai aur elements ka naya tree return karta hai (**virtual DOM**, plain JavaScript objects).
2. **Reconciliation (diffing):** React naye tree ko pichhle se compare karta hai. Rules: alag element types replace hote hain, same type update hota hai, children key se match hote hain.
3. **Commit:** React real DOM par sirf **minimal changes** apply karta hai.
- **Kyun:** real DOM operations (layout, paint) mehnge hain. Plain objects compare karna sasta hai. Fayda ek **declarative** programming model hai (state ke liye UI describe karo), efficient updates tumhare liye ho jaate hain.
- Note: virtual DOM jaadui tarah fast nahi hai. Haath se tune kiya update tez ho sakta hai. Jeet scale par correctness aur developer experience ki hai.

---

### Cross Question 14: "Blocking aur non-blocking define karo."

**Matlab:** Event loop.

**Answer (easy):** Blocking = program wait karte hue khada rehta hai. Non-blocking = woh job shuru karta hai aur job ke batane tak doosra kaam karta hai.

**Answer (technical):**
- JavaScript **ek thread** par chalta hai, ek **event loop** ke saath jo queues se tasks leta hai.
- **Blocking:** woh code jo thread pakde rahe, jaise `fs.readFileSync`, lamba `for` loop, bahut bade string ka `JSON.parse`. Kuch aur nahi chalta (requests ka jawab nahi, clicks handle nahi).
- **Non-blocking:** I/O OS ya **libuv ke thread pool** ko diya jaata hai, aur callback ya promise baad mein resolve hota hai (`fs.promises.readFile`, `fetch`).
```js
// blocking: the server cannot answer anyone else while this runs
const data = fs.readFileSync('big.json');

// non-blocking
const data = await fs.promises.readFile('big.json');
```
- Zaroori: non-blocking **intezaar** (I/O) mein madad karta hai. Bhari **CPU kaam** mein **nahi**, jo ab bhi thread block karta hai.

---

### Cross Question 15: "Compute-heavy task bina block kiye kaise karoge?"

**Matlab:** Single-threaded runtime mein CPU-bound kaam.

**Answer (easy):** Bhari kaam kahin aur le jao, ya chhote tukdon mein kato aur tukdon ke beech doosre kaam ko chalne do.

**Answer (technical):** Options, behtar pehle:
1. **Worker threads** (Node mein `worker_threads`, browsers mein Web Workers): asli parallel threads, beech mein messages.
2. **Child processes** ya **alag service** (queue aur worker): isolation aur scale, jaise [2026-12-02-system-design-engineer](../../2026-12-02-system-design-engineer/long/2026-12-02-system-design-engineer-long.md) mein.
3. Hot algorithm ke liye **native add-on ya WebAssembly**.
4. **Chunking** (cooperative): kaam todo aur chunks ke beech yield karo.
5. Bade files ke liye **Streams**: tukde tukde process, back-pressure ke saath.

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

### Cross Question 16: "Threads ke bina, bade task ko pause kaise karoge, doosron ko chalne doge, aur baad mein resume?"

**Matlab:** Ek thread mein cooperative multitasking.

**Answer (easy):** Ek chhota hissa karo, side ho jao taaki doosre chal sakein, phir agle hisse ke liye wapas aao.

**Answer (technical):** Job ko chunks mein todo aur chunks ke beech **event loop ko yield** karo.

```js
async function processAll(items, chunkSize = 1000) {
  for (let i = 0; i < items.length; i += chunkSize) {
    items.slice(i, i + chunkSize).forEach(processItem);   // one small chunk
    await new Promise((r) => setImmediate(r));            // let I/O and other callbacks run
  }
}
```
- `setImmediate` ya `setTimeout(0)` event loop ko **doosre callbacks** chalane ka mauka dete hain. Plain `Promise.resolve()` (microtask) **nahi** deta, kyunki microtasks loop ke aage badhne se pehle chalte hain, isliye baaki sab ko bhookha rakh sakta hai.
- **Generators** (`function*` aur `yield`) function ko pause aur resume kar sakte hain, aur tum unhe chunks mein chalate ho:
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
- Browsers mein: `requestIdleCallback` ya `scheduler.yield()` (React ki concurrent rendering yahi idea use karti hai).

---

### Cross Question 17: "Purely single-threaded environment mein context switching kaise hoti hai?"

**Matlab:** Pichhle sawal ka deep version.

**Answer (easy):** Asli switching nahi hoti. Code control wapas dene ka **faisla** karta hai, aur event loop agla task chunta hai.

**Answer (technical):**
- Yeh **cooperative multitasking** hai: har task tab tak chalta hai jab tak khatam ya await na ho. Use koi interrupt nahi karta (operating system se alag, jo threads ko **preempt** karta hai).
- `await` ya callback return control **event loop** ko wapas deta hai.
- Loop ka order: current task chalao, phir saare **microtasks** (promises), phir agla **macrotask** (timers, I/O callbacks, `setImmediate`).
- To "non-blocking kaise rakhein" ka answer: **lambe CPU kaam ko inline kabhi mat chalao**. I/O par asynchronously wait karo, kaam ko chunk karo, ya workers, doosre processes ya services ko do.
- Detail bhool jao to ek achhi honest line: "Runtime mere code ko interrupt nahi kar sakta, isliye mujhe khud yield karna hoga, aur asli parallel CPU kaam ke liye worker thread ya doosra process chahiye."

---

## Quick Fundamentals Table

| Topic | Ek line |
|---|---|
| AuthN vs AuthZ | Tum kaun ho vs tum kya kar sakte ho (401 vs 403) |
| JWT | Signed token, signature aur expiry verify karo, chhote time ka rakho |
| Python | Bytecode mein compile, VM chalati hai (pure interpreter nahi) |
| JavaScript V8 | Bytecode plus machine code ke liye JIT |
| JS ka Build | Transpile, bundle, minify (chalane ke liye zaroori nahi) |
| Retry | Backoff + jitter, sirf temporary errors retry, last error rakho |
| Library vs framework | Library ko tum call karte ho. Framework tumhe call karta hai |
| Functional setState | Naya state purane par depend ho to use karo |
| `key` | Reconciliation ke liye identity, stable id use karo |
| Virtual DOM | Memory mein diff, real DOM par minimal patch |
| Blocking | Akela thread pakde rakhta hai |
| Heavy CPU kaam | Worker thread, child process, service, ya chunk aur yield |

## Common Mistakes
- "Python interpreted hai, isliye build nahi hai" (bytecode compile step hai).
- Har error retry karna, 400 aur 401 bhi.
- Array index ko `key` banana.
- Yeh kehna ki non-blocking CPU-heavy kaam solve karta hai (yeh sirf intezaar solve karta hai).
- Apne personal ownership ki detail ke bina "hum ne banaya".
