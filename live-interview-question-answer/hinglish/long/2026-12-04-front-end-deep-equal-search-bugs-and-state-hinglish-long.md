# Front-End Round (Hinglish): Deep Equal, Search Component Bugs aur State Management: Long Guide

Interview date: 2026-12-04. 60 minute ka **front-end technical round** (senior engineer, ek interviewer). Teen parts: (1) resume se **front-end stack ke sawal**, (2) **live JavaScript problem: `deepEqual` likhna**, (3) **React code review: search box ke bugs dhoondhna**. Candidate ne concepts achhe se bataye lekin code mein time kho diya.

English version: [long](../../2026-12-04-front-end-deep-equal-search-bugs-and-state/long/2026-12-04-front-end-deep-equal-search-bugs-and-state-long.md) | Quick revision: [hinglish quick](../quick/2026-12-04-front-end-deep-equal-search-bugs-and-state-hinglish-quick.md)

Tags: react-nextjs-frontend, javascript-typescript, coding-dsa

Is guide ko kaise padhein: har section mein **Asal mein kya pooch rahe hain** (easy words), **Strong answer** (technical, code ke saath), aur **Candidate ne kya kaha / kya add karna hai** hai.

---

## Words jo aane chahiye

| Word | Easy matlab |
|---|---|
| **Primitive** | Simple value jo value se copy hoti hai: number, string, boolean, null, undefined, symbol, bigint |
| **Reference type** | Objects, arrays, functions. Variable mein address hota hai, data nahi |
| **Deep equality** | Do values ka content har nesting level par same ho |
| **Debounce** | User ke N milliseconds typing rokne tak wait karo, phir ek baar action lo |
| **Race condition** | Do async calls ulte order mein khatam hon aur galat result jeet jaye |
| **AbortController** | Chal rahe `fetch` ko cancel karne ka browser tool |
| **Prop drilling** | Props ko aise kai layers se guzarna jinko unki zaroorat nahi |
| **Server state vs client state** | Server ka data (cached copy) bamuqabla UI ka apna data |
| **Micro front end** | Alag alag deploy hue pieces se bani web UI |
| **Hydration** | Server-rendered HTML browser mein interactive ban jaata hai |

---

## Part 1: Front-end stack ke sawal

### Cross Question 1: "Next.js kyun? Server functions?"

**Candidate ne kya jawab diya:** Candidate ne bataya ki woh React se Next.js par optimization aur tightly connected frontend-backend ke liye gaye, kuch jagah server functions aur Turborepo use kiye (saath mein "Next single page applications ke liye use hota hai" kaha).

**Asal mein kya pooch rahe hain:** "Kya tumne wajah ke saath chuna?"

**Strong answer:** Product ek React single-page app se shuru hua tha. Next.js add karta hai **server-side rendering aur static generation** (pehla load tez aur search-engine visibility behtar), **file-based routing**, **API routes aur server functions** (front end aur back end saath), aur **monorepo** ke liye achha tooling (Turborepo packages share karta hai aur builds cache karta hai). Yeh bhi bolo ki **kab use nahi karoge**: login ke peeche ka pure internal dashboard, jisme SEO ki zaroorat nahi, wahan plain React app simple hai.

**Farq / kya jodna hai:** Next.js ko "SPA ke liye" kehna galat tha — Next, React ke upar SSR/SSG aur routing jodta hai; aur private dashboards ke liye plain React kab kaafi hai yeh bhi jodna chahiye.

### Cross Question 2: "Redux kab chahiye? Context kyun nahi?"

**Candidate ne kya jawab diya:** Candidate ne kaha ki Redux tab chahiye jab kai components async update hon aur permission-based UI ho; Context prop drilling bachane aur read-heavy kam badalne wale data ke liye hai, aur React Query sirf API caching ke liye.

**Strong answer:**

| Tool | Kis kaam ke liye | Dhyan rakho |
|---|---|---|
| **Component state** (`useState`) | Ek component mein use hone wali state | Yahin se shuru karo |
| **Context** | Kam badalne wali values jo door tak share hon: theme, locale, current user | Value badalne par har consumer re-render hota hai, isliye fast-changing data ke liye kharab |
| **Redux (Toolkit)** | Complex client state jo kai parts share karte hain, clear actions, devtools aur middleware ke saath | Zyada code. Server data yahan mat daalo |
| **Server-state library (React Query)** | APIs ka data: caching, refetch, retries, loading aur error states, invalidation | Pure UI state ke liye nahi |

Rule: **pehle local, zaroorat par upar lift karo, API data ke liye server-state tool, Redux sirf asli cross-cutting client state ke liye** (multi-step flows, permissions, kai widgets ek saath react karein).

**Farq / kya jodna hai:** Context vs Redux sahi tha; bas yeh clear karna baaki tha ki React Query sirf cache nahi (staleTime, background refetch, dedupe, retries, invalidation) hai aur async server state Redux ki jagah React Query mein honi chahiye.

### Cross Question 3: "Design system aur micro front ends: kyun, aur challenges kya hain?"

**Candidate ne kya jawab diya:** Candidate ne bataya ki Material UI se Headless + Tailwind par apna design system banaya, aur B2B2C multi-merchant platform par alag teams ke fast shipping ke liye micro front ends banaye (main challenge host-remote state sharing bataya).

**Strong answer:**
- **Design system:** heavy component library se **headless components plus Tailwind** par aaye, apne design tokens ke saath, control aur chhote bundles ke liye.
- **Micro front end (B2B2C case):** kai **merchants**, har ek ke apne rules, logo aur colors. Ek global app mein ek merchant ke liye change karna doosre ko tod sakta tha. Solution: **shared common components**, **per-merchant configuration database mein aur runtime par inject** (theme, labels, rules), aur **merchant-specific parts alag se load** (conditional rendering ya remote modules).
- **Challenges:** **host app aur remote parts ke beech state sharing** (candidate ka main dard), shared libraries ka **version drift**, **bundle duplication**, **consistent look**, **pieces ke across testing**, **error isolation**.
- **Fixes:** host aur remote ke beech chhota, **versioned contract** (events ya tiny shared store), shared dependencies singletons ki tarah, **design-token package**, aur har remote ke around error boundaries.

**Farq / kya jodna hai:** Fayde aur state-sharing pain point sahi the; version drift, bundle duplication, cross-remote testing aur error boundaries jaise fixes bhi jodne chahiye.

---

## Part 2: Live coding. JavaScript equality aur `deepEqual`

### Warm-up sawal

**`==` versus `===`:**
- `==` pehle types convert karta hai (**coercion**): `0 == false` `true` hai, `'' == 0` `true` hai, `null == undefined` `true` hai.
- `===` **type aur value** compare karta hai, koi conversion nahi: `0 === false` `false` hai.
- Lagbhag hamesha `===` use karo. (`==` ka ek accepted use: `x == null` se `null` aur `undefined` dono check karna.)
- `===` ke do special cases: `NaN === NaN` `false` hai (`Number.isNaN` ya `Object.is` use karo), aur `+0 === -0` `true` hai.

**Same content wale do objects, `a === b`?** `false`. Objects **reference types** hain: variable address rakhta hai, aur alag alag bane do objects ke do addresses hote hain. `===` addresses compare karta hai.

**`JSON.stringify(a) === JSON.stringify(b)` kyun nahi?** Sahi dikhta hai par real cases mein fail hota hai:
- **Key order:** `{x:1, y:2}` aur `{y:2, x:1}` equal objects hain lekin alag strings dete hain. (Interviewer isi case ko pakadna chahta tha. Candidate ne yeh pakda.)
- `undefined`, functions aur symbols **hat jaate** hain (`{a: undefined}` aur `{}` same dikhte hain).
- `NaN` aur `Infinity` `null` ban jaate hain.
- `Date` string ban jaata hai, `Map`, `Set` `{}` ban jaate hain, aur **cyclic** objects **throw** karte hain.

### Task

> `deepEqual(a, b)` likho. Yeh koi bhi do values (primitives, arrays, nested objects) leta hai aur boolean return karta hai.

### Strong solution (checks ka order zor se bolo)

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

Zor se bolkar chalane wale tests: `deepEqual(2, 2)` true, `deepEqual(2, 3)` false, `deepEqual(null, null)` true, `deepEqual(null, {})` false, `deepEqual({a:1},{a:1})` true, `deepEqual({a:1,b:2},{b:2,a:1})` true, `deepEqual({a:{b:[1,2]}},{a:{b:[1,2]}})` true, `deepEqual([1,2],{0:1,1:2})` false, `deepEqual({a:undefined},{})` false.

**Edge cases jo bolne hain** (aur batao ki handle karte ho ya nahi): `Date` (`getTime()` compare karo), `Map` aur `Set`, `RegExp`, functions (reference se), **cyclic references** (`WeakMap` se visited pairs track karo), alag prototypes (class instances), symbol keys, typed arrays. Production mein tested library use karo (`lodash.isEqual`, `fast-deep-equal`) aur copy ke liye `structuredClone`.

**Interview mein kya hua:** candidate plan jaanta tha (pehle strict equality, null aur type checks, key count, recursion) lekin usne **trial and error se banaya**, primitive aur object checks ka order mix kar diya, aur function equal objects ke liye `false` deta raha. Nested case adhura reh gaya aur time khatam ho gaya (sahi version usne call ke baad likha). Interviewer ki baar baar madad: "pehle primitives se chalao, phir objects se, aur dekho kaun si line false return kar rahi hai."

**Isse kaise bachein:**
1. **Typing se pehle algorithm chhe lines mein bolo** (upar jaisa).
2. **Base cases is order mein likho: same-value, phir not-both-objects, phir shape, phir keys, phir recurse.**
3. **Har step ke baad** upar ke chhote cases se **test karo**.
4. Atak jao to conditions random badalne ki jagah **ek failing input ko line by line trace karo**.
5. Yahi function yaad hone tak practise karo. Yeh sabse common front-end sawalon mein se hai.

---

## Part 3: React code review. Ek search box

Interviewer ne ek chhota component paste kiya aur pucha: "Yeh kya karta hai? Bugs aur performance issues dhoondho. Ship karne se pehle kya fix hona chahiye?"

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

### Bugs aur fixes (importance ke order mein)

| # | Problem | Kyun nuksan karta hai | Fix |
|---|---|---|---|
| 1 | **Har keystroke par request** | "abc" type karne par teen requests. Load aur rate limits barbaad | Query ko **debounce** karo (lagbhag 300 ms) |
| 2 | **Race condition** | "ab" ka response "abc" ke **baad** aa sakta hai aur naye results ko overwrite kar deta hai | Effect cleanup mein **AbortController** se pichhli request **cancel** karo, ya stale responses ignore karo |
| 3 | **Error handling nahi** | Failed call chupchap ignore hoti hai, ya unhandled rejection throw karti hai. `res.ok` check nahi | `try/catch`, `res.ok` check, error state dikhao |
| 4 | **Loading state nahi, empty state nahi** | Loading ke waqt user ko purane results dikhte hain | `loading` aur "no results" add karo |
| 5 | **Khali query par bhi API call** | `/api/search?q=` call hota hai | Trimmed query khali ho to skip karo, results clear karo |
| 6 | **Query URL-encode nahi** | `q=a&b` URL tod deta hai, ya parameter injection | `encodeURIComponent(query)` |
| 7 | **Accessibility missing** | Input ka label nahi | `<label>` ya `aria-label` add karo, results announce karo |
| 8 | **Caching aur retries** | Wahi query baar baar refetch hoti hai | **React Query** use karo (`staleTime` aur cancellation se 1 se 4 solve ho jaate hain) |
| 9 | **Unmounted state update** | Component jaane ke baad state set karna | Abort cleanup isse cover karta hai |

Candidate ne **#1 aur #2** pakde aur dono solutions bataye (debounce, abort controller, cleanup function ke saath). #3 se #7 chhoot gaye (interviewer ne sirf must-fix items maange the, lekin sab list karna points dilata hai).

### Fixed component (debounce plus abort)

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

### Plain debounce function (interviewer ne maangi thi)

```js
function debounce(fn, delay) {
  let timer;                                   // lives in the closure
  return function (...args) {
    clearTimeout(timer);                       // cancel the earlier pending call
    timer = setTimeout(() => fn.apply(this, args), delay);
  };
}
```

**Candidate ne kya kaha:** usne ise closure with timer bataya, aur aisa version likha jo **timer maujood hone par early return** karta tha (yeh **galat** hai: yeh pehle wale ke fire hone tak baaki saari keystrokes ignore kar deta, wait ko restart karne ki jagah), phir bolte bolte apni soch theek ki: **timer clear karo, phir naya set karo.** Yaad rakho: **debounce clear karke restart karta hai**. (Milti julti cheez, **throttle**, har interval mein maximum ek baar chalta hai.)

**AbortController:** candidate ne use kiya tha lekin kabhi khud likha nahi tha. Usne kaha ki uske project mein Axios aur React Query sambhal lete hain, aur bata nahi paya kaun sa. Dono jaano: `fetch(url, { signal })` aur cleanup mein `controller.abort()`, aur Axios mein wahi `signal` option. React Query query function ko ek `signal` deta hai, aur key badalne par cancel karta hai.

---

## Role ke baare mein (interviewer ne kya bataya)

Company kaam ko monitor karti hai aur uske around context banati hai (process intelligence) taaki automation ke mauke mil sakein, aur engineering efficiency aur AI agents mein expand kar rahi hai. Front-end role: main app ko **Angular se React** par le jaana aur sab products ke liye **shared platform** banana.

---

## Is interview se kya improve karna hai

| Moment | Behtar move |
|---|---|
| `deepEqual` trial and error se bana | Pehle chhe steps bolo. Check order yaad se likho |
| Null, type aur equality checks ka galat order | Pehle same-value check, phir "both objects", phir shape |
| Debounce early return ke saath likha | Har call par timer clear karo, phir naya set karo |
| AbortController kabhi haath se nahi likha | Scratch file mein ek baar likho jab tak natural na lage |
| Sirf do main bugs list kiye | Error, loading, empty query, encoding, labels bhi list karo |
| "Next.js single page apps ke liye hai" | "Next, React ke upar server rendering, routing aur server functions jodta hai" |
| Pehli problem mein time gaya | Time-box: 5 minute atke to baaki plan bolo, aage badho |

## Common mistakes

- Objects ko `===` ya `JSON.stringify` se compare karna.
- `null` bhool jaana (`typeof null` `"object"` hai).
- Arrays aur objects mein fark na karna.
- Debounce jo kabhi fire nahi hota, ya reset nahi hota.
- Effect mein fetch bina cleanup ke.
- Server data ko server-state tool ki jagah Redux mein rakhna.
- Fast-changing values ke liye Context.
- State contract ke bina micro front ends.

## Practice questions (answers dhak kar, zor se bolo)

1. `==` versus `===`, teen surprising results ke saath.
2. `{a:1} === {a:1}` false kyun hai?
3. `JSON.stringify` comparison fail hone ke teen cases.
4. `deepEqual` yaad se likho aur chhe inputs se test karo.
5. Ise `Date`, `Map` aur cycles ke liye kaise extend karoge?
6. `debounce` likho. Throttle se kya fark hai?
7. Search box mein race condition kya hai aur uske do fixes?
8. Upar ke search component ki paanch problems batao.
9. Redux, Context, React Query: kab kya use karoge?
10. Micro front ends ke asli challenges kya hain?
