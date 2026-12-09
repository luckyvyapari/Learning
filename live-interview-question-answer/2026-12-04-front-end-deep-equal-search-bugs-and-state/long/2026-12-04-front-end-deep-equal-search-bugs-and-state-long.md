# Front-End Round: Deep Equal, Search Component Bugs and State Management: Long Guide

Interview date: 2026-12-04. A 60-minute **front-end technical round** (senior engineer, one interviewer). Three parts: (1) **front-end stack questions** from the resume, (2) a **live JavaScript problem: write `deepEqual`**, (3) a **React code review: find the bugs in a search box**. The candidate did the concepts well and lost time on the code.

Tags: react-nextjs-frontend, javascript-typescript, coding-dsa

Quick version for revision: [2026-12-04-front-end-deep-equal-search-bugs-and-state-quick.md](../quick/2026-12-04-front-end-deep-equal-search-bugs-and-state-quick.md)

How to read this guide: every section has **What it really asks** (easy words), **A strong answer** (technical, with code), and **What the candidate said / what to add**.

---

## Words you need

| Word | Easy meaning |
|---|---|
| **Primitive** | A simple value copied by value: number, string, boolean, null, undefined, symbol, bigint |
| **Reference type** | Objects, arrays, functions. A variable holds an address, not the data |
| **Deep equality** | Two values have the same content, at every level of nesting |
| **Debounce** | Wait until the user stops typing for N milliseconds, then act once |
| **Race condition** | Two async calls finish in an unexpected order, and the wrong result wins |
| **AbortController** | A browser tool to cancel a running `fetch` |
| **Prop drilling** | Passing props through many layers that do not need them |
| **Server state vs client state** | Data owned by the server (cached copy) versus data owned by the UI |
| **Micro front end** | A web UI built from separately deployed pieces |
| **Hydration** | Server-rendered HTML becomes interactive in the browser |

---

## Part 1: Front-end stack questions

### Cross Question 1: "Why Next.js? Server functions?"

**What it really asks:** "Did you choose with a reason?"

**A strong answer:** The product started as a React single-page app. Next.js adds **server-side rendering and static generation** (faster first load and better search-engine visibility), **file-based routing**, **API routes and server functions** (front end and back end together), and good tooling for a **monorepo** (Turborepo shares packages and caches builds). Say when you would **not** use it: a pure internal dashboard behind a login needs no SEO, so a plain React app is simpler.

**What the candidate said:** moved from React to Next.js for optimization and a tightly connected front end and back end, used server functions in places, Turborepo for the monorepo. The sentence "Next is used for single page applications" was loose. Better: "Next adds server rendering and routing on top of React."

### Cross Question 2: "When do you need Redux? Why not Context?"

**A strong answer:**

| Tool | Use for | Watch out |
|---|---|---|
| **Component state** (`useState`) | State used in one component | Start here |
| **Context** | Rarely changing values shared widely: theme, locale, current user | Every consumer re-renders when the value changes, so it is poor for fast-changing data |
| **Redux (Toolkit)** | Complex client state shared by many parts, with clear actions, devtools, and middleware | More code. Do not put server data here |
| **Server-state library (React Query)** | Data from APIs: caching, refetch, retries, loading and error states, invalidation | Not for pure UI state |

Rule: **local first, lift when needed, use a server-state tool for API data, add Redux only for real cross-cutting client state** (multi-step flows, permissions, many widgets reacting together).

**What the candidate said:** Redux for many components updating asynchronously and permission-based UI. Context avoids prop drilling and fits read-heavy, rarely changing data. React Query for **caching** API responses. Good. Add: **React Query is more than a cache** (stale time, background refetch, deduplication, retries, mutations with invalidation), and "async data in Redux" is what React Query now replaces.

### Cross Question 3: "Design system and micro front ends: why, and what challenges?"

**A strong answer:**
- **Design system:** moved from a heavy component library to **headless components plus Tailwind** with their own design tokens, for control and smaller bundles.
- **Micro front end (B2B2C case):** many **merchants** each with their own rules, logo and colors. A single global app made a change for one merchant risk breaking another. Solution: **shared common components**, **per-merchant configuration stored in a database and injected at runtime** (theme, labels, rules), and **merchant-specific parts loaded separately** (conditional rendering or remote modules).
- **Challenges:** **state sharing between the host app and the remote parts** (the candidate's main pain), **version drift** of shared libraries, **bundle duplication**, **consistent look**, **testing across pieces**, **error isolation**.
- **Fixes:** a small, **versioned contract** (events or a tiny shared store) between host and remote, shared dependencies as singletons, a **design-token package**, and error boundaries around each remote.
- **Benefit he reported:** several teams could ship separate features faster.

---

## Part 2: Live coding. JavaScript equality and `deepEqual`

### Warm-up questions

**`==` versus `===`:**
- `==` converts types first (**coercion**): `0 == false` is `true`, `'' == 0` is `true`, `null == undefined` is `true`.
- `===` compares **type and value** with no conversion: `0 === false` is `false`.
- Use `===` almost always. (One accepted use of `==`: `x == null` to test both `null` and `undefined`.)
- Two special cases for `===`: `NaN === NaN` is `false` (use `Number.isNaN` or `Object.is`), and `+0 === -0` is `true`.

**Two objects with the same content, `a === b`?** `false`. Objects are **reference types**: the variable holds an address, and two separately created objects have two addresses. `===` compares addresses.

**Why not `JSON.stringify(a) === JSON.stringify(b)`?** It looks right but fails in real cases:
- **Key order:** `{x:1, y:2}` and `{y:2, x:1}` are equal objects but give different strings. (This was the case the interviewer was fishing for. The candidate found it.)
- `undefined`, functions and symbols are **dropped** (`{a: undefined}` and `{}` look the same).
- `NaN` and `Infinity` become `null`.
- `Date` becomes a string, `Map`, `Set` become `{}`, and **cyclic** objects **throw**.

### The task

> Write `deepEqual(a, b)`. It takes any two values (primitives, arrays, nested objects) and returns a boolean.

### A strong solution (say the order of checks aloud)

```js
function deepEqual(a, b) {
  // 1. Same value or same reference (also handles primitives, and +0/-0)
  if (a === b) return true;

  // 2. NaN equals NaN
  if (Number.isNaN(a) && Number.isNaN(b)) return true;

  // 3. If either is not an object (or is null), they are different primitives
  if (typeof a !== 'object' || typeof b !== 'object' || a === null || b === null) {
    return false;
  }

  // 4. Arrays and plain objects must be the same kind
  if (Array.isArray(a) !== Array.isArray(b)) return false;

  // 5. Compare keys: same count, and every key exists in both
  const keysA = Object.keys(a);
  const keysB = Object.keys(b);
  if (keysA.length !== keysB.length) return false;

  for (const key of keysA) {
    if (!Object.prototype.hasOwnProperty.call(b, key)) return false;
    // 6. Recurse for nested values
    if (!deepEqual(a[key], b[key])) return false;
  }
  return true;
}
```

Tests to run aloud: `deepEqual(2, 2)` true, `deepEqual(2, 3)` false, `deepEqual(null, null)` true, `deepEqual(null, {})` false, `deepEqual({a:1},{a:1})` true, `deepEqual({a:1,b:2},{b:2,a:1})` true, `deepEqual({a:{b:[1,2]}},{a:{b:[1,2]}})` true, `deepEqual([1,2],{0:1,1:2})` false, `deepEqual({a:undefined},{})` false.

**Edge cases to mention** (and say whether you handle them): `Date` (compare `getTime()`), `Map` and `Set`, `RegExp`, functions (by reference), **cyclic references** (track visited pairs with a `WeakMap`), different prototypes (class instances), symbol keys, typed arrays. In production use a tested library (`lodash.isEqual`, `fast-deep-equal`) and `structuredClone` for copying.

**What happened in the interview:** the candidate knew the plan (strict equality first, null and type checks, key count, recursion) but **built it by trial and error**, mixed up the order of the primitive and object checks, and the function returned `false` for equal objects. He ran out of time with the nested case unfinished (he wrote the correct version after the call). The interviewer's repeated help: "run it with primitives first, then objects, and look at which line returns false."

**How to avoid this:**
1. **Say the algorithm in six lines before typing** (as above).
2. **Write the base cases in the order same-value, then not-both-objects, then shape, then keys, then recurse.**
3. **Test after each step** with the small cases above.
4. If stuck, **trace one failing input line by line** instead of changing conditions at random.
5. Practise this exact function until you can type it from memory. It is among the most common front-end questions.

---

## Part 3: React code review. A search box

The interviewer pasted a small component and asked: "What does it do? Find the bugs and performance issues. What must be fixed before shipping?"

```jsx
function Search() {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);

  useEffect(() => {
    fetch(`/api/search?q=${query}`)
      .then(res => res.json())
      .then(data => setResults(data));
  }, [query]);

  return (
    <div>
      <input value={query} onChange={e => setQuery(e.target.value)} />
      {results.map(r => <div key={r.id}>{r.name}</div>)}
    </div>
  );
}
```

### Bugs and fixes (in order of importance)

| # | Problem | Why it hurts | Fix |
|---|---|---|---|
| 1 | **A request on every keystroke** | Typing "abc" sends three requests. Wasted load, rate limits | **Debounce** the query (about 300 ms) |
| 2 | **Race condition** | The "ab" response can arrive **after** "abc" and overwrite the newer results | **Cancel** the previous request with **AbortController** in the effect cleanup, or ignore stale responses |
| 3 | **No error handling** | A failed call is silently ignored, or throws an unhandled rejection. No `res.ok` check | `try/catch`, check `res.ok`, show an error state |
| 4 | **No loading state, no empty state** | The user sees stale results while loading | Add `loading` and "no results" |
| 5 | **Empty query still calls the API** | Calls `/api/search?q=` | Skip when the trimmed query is empty, clear results |
| 6 | **Query not URL-encoded** | `q=a&b` breaks the URL, or allows parameter injection | `encodeURIComponent(query)` |
| 7 | **Missing accessibility** | No label for the input | Add a `<label>` or `aria-label`, announce results |
| 8 | **Caching and retries** | Same query refetched again and again | Use **React Query** (it solves 1 to 4 with `staleTime` and cancellation) |
| 9 | **Unmounted state update** | Setting state after the component is gone | The abort cleanup covers it |

The candidate found **#1 and #2** and named both solutions (debounce, abort controller, with a cleanup function). He missed #3 to #7 (the interviewer only asked for must-fix items, but listing them wins points).

### The fixed component (debounce plus abort)

```jsx
function useDebounce(value, delay = 300) {
  const [debounced, setDebounced] = useState(value);
  useEffect(() => {
    const id = setTimeout(() => setDebounced(value), delay);
    return () => clearTimeout(id);            // reset the timer on every keystroke
  }, [value, delay]);
  return debounced;
}

function Search() {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);
  const [status, setStatus] = useState('idle'); // idle | loading | error
  const debounced = useDebounce(query.trim(), 300);

  useEffect(() => {
    if (!debounced) { setResults([]); setStatus('idle'); return; }

    const controller = new AbortController();
    setStatus('loading');

    fetch(`/api/search?q=${encodeURIComponent(debounced)}`, { signal: controller.signal })
      .then(res => { if (!res.ok) throw new Error(res.status); return res.json(); })
      .then(data => { setResults(data); setStatus('idle'); })
      .catch(err => { if (err.name !== 'AbortError') setStatus('error'); });

    return () => controller.abort();          // cancels the previous request
  }, [debounced]);

  return (
    <div>
      <label>
        Search <input value={query} onChange={e => setQuery(e.target.value)} />
      </label>
      {status === 'loading' && <p>Loading...</p>}
      {status === 'error' && <p>Something went wrong.</p>}
      {status === 'idle' && debounced && results.length === 0 && <p>No results.</p>}
      {results.map(r => <div key={r.id}>{r.name}</div>)}
    </div>
  );
}
```

### The plain debounce function (the interviewer asked for it)

```js
function debounce(fn, delay) {
  let timer;                                   // lives in the closure
  return function (...args) {
    clearTimeout(timer);                       // cancel the earlier pending call
    timer = setTimeout(() => fn.apply(this, args), delay);
  };
}
```

**What the candidate said:** he described it as a closure with a timer, wrote a version that **returned early if a timer existed** (this is **wrong**: it would ignore all later keystrokes until the first fired, instead of restarting the wait), and then fixed his thinking while talking: **clear the timer, then set a new one.** Remember: **debounce clears and restarts**. (A related idea, **throttle**, runs at most once per interval.)

**AbortController:** the candidate had used it but never written it. He said Axios and React Query handle it in his project, and he could not say which. Know both: `fetch(url, { signal })` plus `controller.abort()` in cleanup, and in Axios the same `signal` option. React Query passes a `signal` to the query function, and cancels when the key changes.

---

## About the role (what the interviewer said)

The company monitors work and builds a context around it (process intelligence) to find automation opportunities, and is expanding into engineering efficiency and AI agents. The front-end role: move the main app from **Angular to React** and build a **shared platform** for all products.

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| `deepEqual` built by trial and error | Say the six steps first. Write the check order from memory |
| Wrong order of null, type and equality checks | Same-value check first, then "both objects", then shape |
| Debounce written with an early return | Clear the timer every call, then set a new one |
| AbortController never written by hand | Write it once in a scratch file until it is natural |
| Only the two main bugs listed | Also list error, loading, empty query, encoding, labels |
| "Next.js is for single page apps" | "Next adds server rendering, routing and server functions on top of React" |
| Time lost in the first problem | Time-box: if stuck for 5 minutes, say the remaining plan, move on |

## Common mistakes

- Comparing objects with `===` or `JSON.stringify`.
- Forgetting `null` (`typeof null` is `"object"`).
- Not distinguishing arrays from objects.
- Debounce that never fires, or does not reset.
- Fetch in an effect with no cleanup.
- Putting server data in Redux instead of a server-state tool.
- Using Context for fast-changing values.
- Micro front ends without a state contract between host and remote.

## Practice questions (cover the answers, say them aloud)

1. `==` versus `===`, with three surprising results.
2. Why is `{a:1} === {a:1}` false?
3. Three cases where `JSON.stringify` comparison fails.
4. Write `deepEqual` from memory and test it with six inputs.
5. How would you extend it for `Date`, `Map` and cycles?
6. Write `debounce`. What is the difference from throttle?
7. What are the race condition and its two fixes in a search box?
8. List five problems in the search component above.
9. Redux, Context, React Query: when to use each?
10. What are the real challenges of micro front ends?
