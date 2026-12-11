# Front-End Round (Hinglish): File Tree Machine Coding, Phir JavaScript aur React Concepts: Long Guide

English version: [long](../../2026-07-15-front-end-machine-coding-file-tree-and-javascript-react-concepts/long/2026-07-15-front-end-machine-coding-file-tree-and-javascript-react-concepts-long.md) | Quick: [hinglish quick](../quick/2026-07-15-front-end-machine-coding-file-tree-and-javascript-react-concepts-hinglish-quick.md)

Interview date: 2026-07-15. 50 minute ka **front-end technical round** (do interviewers, screen shared, ek taiyaar TSX project). Part 1 (lagbhag 20 minute): **machine coding**, diye gaye data se **folder aur file tree** banao, **collapsible folders** ke saath, "looks ki chinta mat karo, kaam karna chahiye". Part 2: **concept sawal**: event loop, closures (aur memory leaks), React virtual DOM aur rendering, `useEffect`, memoization. Recording ka audio doosre half mein unclear ho jaata hai, isliye yeh guide poochhe gaye sawalon ke standard answers deta hai.

Tags: react-nextjs-frontend, javascript-typescript, coding-dsa

## Guide kaise padhein
Har section mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer**, aur **Candidate ne kya kiya / kya jodna chahiye**.

---

## Words jo chahiye

| Word | Easy matlab |
|---|---|
| **Machine coding** | Live kiya chhota build task, kaam karte code aur structure par judge |
| **Recursive component** | Component jo nested data ke liye khud ko render karta hai |
| **Event loop** | Mechanism jo call stack khali hone par queued callbacks chalata hai |
| **Microtask / macrotask** | Promise callbacks / timer aur I/O callbacks (microtasks pehle chalte hain) |
| **Closure** | Function jo apne banne ki jagah ke aas-paas ke variables yaad rakhta hai |
| **Virtual DOM** | React ka in-memory tree jo pata lagane mein kaam aata hai ki kya badla |
| **Reconciliation** | Purane aur naye trees ko compare karke sirf badla hua update karna |
| **Memoization** | Result save karna taaki baar baar ka kaam skip ho |

---

## Part 1: Machine coding: file tree

### Task

**Initial data** (folders aur files, nested) diya gaya hai, **file explorer** render karo: **folders click par collapse aur expand** hon, files apne naam dikhayein. Generic code jo data badalne par bhi kaam kare. Animation nahi, styling ka effort nahi. **Kaam karna chahiye.**

### Yeh asal mein kya poochta hai

"Kya tum **recursive data** ko **recursive component** se model kar sakte ho, **har folder ka open state** rakh sakte ho, aur **keys** sahi use kar sakte ho?"

### Ek strong solution

```tsx
import { useState } from "react";

type TreeItem = {
  id: string;
  name: string;
  type: "folder" | "file";
  children?: TreeItem[];
};

function TreeNode({ node, depth = 0 }: { node: TreeItem; depth?: number }) {
  const [open, setOpen] = useState(false);          // each folder owns its own state
  const pad = { paddingLeft: depth * 16 };

  if (node.type === "file") return <div style={pad}>{node.name}</div>;

  return (
    <div>
      <div
        role="button"
        tabIndex={0}
        style={{ ...pad, cursor: "pointer" }}
        onClick={() => setOpen((o) => !o)}
        onKeyDown={(e) => (e.key === "Enter" || e.key === " ") && setOpen((o) => !o)}
        aria-expanded={open}
      >
        {open ? "-" : "+"} {node.name}
      </div>
      {open && node.children?.map((c) => <TreeNode key={c.id} node={c} depth={depth + 1} />)}
    </div>
  );
}

export default function FileExplorer({ data }: { data: TreeItem[] }) {
  return <div>{data.map((n) => <TreeNode key={n.id} node={n} />)}</div>;
}
```

**Yeh design kyun kaam karta hai:**
- **Ek component, recursive.** Folder `TreeNode` ko dobara render karke apne children render karta hai.
- **State har folder ke andar hai**, isliye ek folder kholne se doosra re-render ya open nahi hota.
- **Functional update** (`setOpen(o => !o)`) stale state se bachata hai.
- **`key={child.id}`**, array index nahi.
- **Depth** indentation control karta hai, extra data ke bina.
- **Accessibility:** button role, keyboard support aur `aria-expanded`.

**Bolne layak extensions (banao na banao):** expand all aur collapse all, bade folders ke liye **children lazy loading**, **search aur highlight**, immutable updates ke saath **rename aur delete**, bahut bade trees ke liye **virtualization**, **open state persist karna** (parent mein lifted open IDs ka set).

### Candidate ne kya achha kiya

- Sahi reasoning: "agar folder hai to children render karo; nahi to naam return karo. Har folder ke liye `isOpen` state chahiye, aur **recursive** structure."
- Open aur closed ke liye `useState`, +/- indicator aur click handler use kiya.

### Kya galat gaya (aur debugging ka sabak)

- **Pehle kuch render nahi hua.** Component ko **poora array** mila lekin usne use **ek single item** maana, isliye `item` `undefined` tha (`console.log` se mila). Fix tha **data par map karke har item ke liye ek `TreeNode` render karna**.
- Ek **type error** (`Boolean`-typed prop) aur galat naam ka setter (`setOpen`) mein time gaya.
- **Time check:** lagbhag 20 minute available the, aur kaam karne wala solution end ke kareeb aaya.

**Aadatein jo isse rokti hain:**
1. **Pehle data shape likho** (type), phir component signature.
2. **Sabse simple render se shuru karo** (sirf top-level names), screen par dekho, **phir** toggle jodo, **phir** recursion.
3. Jaise hi kuch `undefined` ho **props ko `console.log`** karo.
4. **Typing ke dauraan kam bolo.** Plan ek baar bolo, phir build karo.

---

## Part 2: Concept sawal

### Cross Question 1: "JavaScript mein event loop kya hai?"

**Candidate ne kya jawab diya:** Candidate ne "event loop ka matlab hai tum ek saath kai cheezein kar sakte ho" se shuru kiya, phir call stack, web APIs/queues aur `Promise` vs `setTimeout` par baat ki (audio kuch jagah unclear tha).

**Yeh asal mein kya poochta hai:** "Kya tum samjha sakte ho ek thread kai kaam kaise karta hai?"

**Ek strong answer:** JavaScript **ek thread** par **call stack** ke saath chalta hai. Slow kaam (timers, network, file reads) **browser ya runtime ko hand** kar diya jaata hai. Khatam hone par uska callback **queue** mein jaata hai. **Event loop** queue se callback tab leta hai jab **call stack khali ho**. **Do queues** hain: **microtask queue** (promise callbacks, `queueMicrotask`) **pehle aur poori** chalti hai; phir **ek macrotask** (timer, I/O, UI event); phir dobara microtasks.

```js
console.log("A");
setTimeout(() => console.log("B"), 0);      // macrotask
Promise.resolve().then(() => console.log("C")); // microtask
console.log("D");
// A, D, C, B
```

**Farq / kya jodna hai:** "Kai cheezein ek saath" kehna galat impression deta hai; saaf bolo ki JS single-threaded hai (ek baar mein ek kaam, slow kaam non-blocking queue mein jaata hai) aur microtask vs macrotask order (`A, D, C, B`) jodo.

### Cross Question 2: "Closure kya hai? Kya yeh memory leak kar sakta hai?"

**Candidate ne kya jawab diya:** Candidate ne bataya ki closure lexical scope se juda hai (function ke define hone ki jagah ka scope yaad rakhta hai), aur agar closure mein bada object store ho aur release na ho to garbage collector use free nahi kar sakta, jisse memory leak hota hai.

**Ek strong answer:**
- **Closure** ek function **plus us scope ke variables** hai jahan woh bana, jo scope khatam hone ke baad bhi zinda rahte hain.

```js
function counter() {
  let n = 0;                 // remembered by the inner function
  return () => ++n;
}
const next = counter();
next(); next();              // 1, 2
```

- **Uses:** private state, function factories, callbacks, memoization, React mein `useCallback` aur `useEffect`.
- **Memory leak:** garbage collector **ek zinda closure jis variable ko abhi bhi reference karta hai** use free nahi kar sakta. Agar closure **bada object** (ya bada DOM node) pakde hai aur closure khud reachable rehta hai (hataya nahi gaya event listener, lamba timer, cache), **object memory mein rehta hai**. Fix: **listeners hatao, timers clear karo, jo zaroori nahi use capture mat karo**.
- **React ka jaal:** effect ya handler ke andar closure **purani state (stale closure)** capture kar sakta hai. Functional updates ya sahi dependency arrays use karo.

**Farq / kya jodna hai:** Definition aur memory leak reason sahi tha; listeners/timers cleanup karna aur React mein stale closure se bachne ke liye functional updates/deps use karna jodo.

### Cross Question 3: "React kaise render aur re-render karta hai? Virtual DOM kya hai?"

**Candidate ne kya jawab diya:** Candidate ne virtual DOM tree, re-rendering ko patching ke roop mein, aur render phase ke baad commit phase ka idea describe kiya.

**Ek strong answer:**
- React tumhare components se **elements ka tree** (virtual DOM) banata hai. Jab **state ya props badlein**, woh **naya tree** banata hai, **purane se compare** karta hai (reconciliation) aur **sirf farq** asli DOM par lagata hai.
- **Do phases:** **render phase** (naya tree compute, pause ya repeat ho sakta hai) aur **commit phase** (DOM par apply, layout effects, phir effects chalana).
- **Diff ke rules:** **alag element type** subtree replace karta hai; **same type** wahin update hota hai; **`key`** list items ko pehchanti hai.
- Component **re-render** hota hai jab uski **state badle**, uska **parent re-render ho** (same props ke saath bhi, jab tak memoized na ho), ya jo **context use karta hai woh badle**.

**Farq / kya jodna hai:** Virtual DOM aur render/commit phases achhe the; component re-render ke teen triggers (apni state, parent re-render, badla context) aur diffing rules (type aur `key`) jodo.

### Cross Question 4: "`useEffect` kab use karte ho?"

**Candidate ne kya jawab diya:** Recording ka yeh hissa audio distortion ki wajah se unclear tha, isliye candidate ka exact jawab transcript se verify nahi ho saka.

**Ek strong answer:** **render ke baad side effects** ke liye: **data fetching**, **subscriptions**, timers, React ke bahar kisi cheez ke saath sync. **State se values compute karne ke liye isse use mat karo** (render ke dauraan compute karo) ya click par respond karne ke liye (handler use karo). **Dependency array** aur **cleanup function** shamil karo.

```jsx
useEffect(() => {
  const ctrl = new AbortController();
  fetch(url, { signal: ctrl.signal }).then(r => r.json()).then(setData);
  return () => ctrl.abort();        // cleanup on change or unmount
}, [url]);
```

**Farq / kya jodna hai:** Yaad rakho ki `useEffect` sirf render ke baad side effects (fetch, subscriptions, timers) ke liye hai — derived values ya click handlers ke liye nahi — aur cleanup + dependency array zaroori hain.

### Cross Question 5: "Unnecessary re-renders kaise rokte ho aur kaam cache kaise karte ho?"

**Candidate ne kya jawab diya:** Candidate ne `React.memo`, `useMemo` aur `useCallback` teeno tools sahi ginaye, aur saath mein tree shaking ka zikr kiya (jo build-time unused code hatata hai, render optimization nahi).

**Ek strong answer:** **pehle naapo** (React Profiler). Phir:

| Tool | Kya cache karta hai | Kab use karein |
|---|---|---|
| `React.memo` | Component ka output | Props stable hon aur component expensive ho |
| `useMemo` | Computed value | Heavy calculation kuch inputs par depend kare |
| `useCallback` | Function reference | Memoized children ya effect dependencies ko callbacks dena |

**Farq / kya jodna hai:** Teeno memo tools sahi the, lekin tree shaking ko render optimization mein mix nahi karna chahiye; React Profiler se measure karna aur state ko use ke kareeb rakhna jodo.

---

## Part 3: Candidate ne baad mein kya share kiya (useful salah)

- **Machine-coding sawal** (jaise apna `Promise.all`, `call`, `bind`, `apply`, debounce, polyfill likho) **companies ke across repeat hote hain**. **15 se 20 ki list** taiyaar rakho aur interview prep khatam hone tak unki **practice karo**, phir ek raat pehle dobara padho. Agar tumne koi **kabhi solve nahi kiya**, to dabaav mein **solution khud nahi gadh paoge**.
- Sawal poochhe jaane par **shaant raho aur dheere jawab do**. Jaldbazi madad nahi karti.

---

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| Kuch render nahi hua: array ko ek item ki tarah pass kiya | Pehle data type aur component signature likho |
| Typing aur explaining mix kiya | Plan ek baar zor se bolo, phir chupchaap code |
| Event loop "kai kaam ek saath" bataya | Ek thread, queue, macrotasks se pehle microtasks |
| Microtask example nahi | A, D, C, B example yaad karo |
| Machine-coding list taiyaar nahi | 15 standard tasks ki list rakho aur har ek ek baar solve karo |
| Audio unclear | Call se pehle microphone aur connection check karo |

## Common mistakes

- Sab folders ke liye ek hi boolean ke roop mein parent mein open state rakhna.
- Array index ko key banana.
- State seedhe mutate karna.
- Derived values ke liye `useEffect`.
- Effects mein cleanup missing.
- Sab kuch memoize karna.
- Lambe samay tak chalne wale closures mein bade objects rakhna.

## Practice questions (jawab dhako, zor se bolo)

1. Collapsible file tree banao. Open state kahan rehti hai?
2. "Expand all" jodo. State kaise badalti hai?
3. Kya print hota hai: sync log, `setTimeout 0`, promise `then`, sync log?
4. Closure samjhao aur memory leak ka ek tareeka batao.
5. React effect mein stale closure kya hai?
6. Parent ke re-render par child kyun re-render hota hai?
7. `useEffect` kab galat tool hai?
8. `React.memo`, `useMemo`, `useCallback`: har ek kya cache karta hai?
9. `Promise.all`, `debounce` aur `bind` shuru se implement karo.
10. Bahut bade tree ko tez kaise rakhte ho?
