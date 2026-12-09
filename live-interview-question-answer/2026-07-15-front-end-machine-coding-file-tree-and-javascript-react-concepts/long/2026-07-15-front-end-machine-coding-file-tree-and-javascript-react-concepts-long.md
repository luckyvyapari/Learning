# Front-End Round: Machine Coding a File Tree, Then JavaScript and React Concepts: Long Guide

Interview date: 2026-07-15. A 50-minute **front-end technical round** (two interviewers, screen shared, a prepared TSX project). Part 1 (about 20 minutes): **machine coding**, build a **folder and file tree** from given data, with **collapsible folders**, "do not worry about looks, make it work". Part 2: **concept questions**: event loop, closures (and memory leaks), React virtual DOM and rendering, `useEffect`, memoization. The recording's audio gets unclear in the second half, so this guide gives the standard answers for the questions that were asked.

Tags: react-nextjs-frontend, javascript-typescript, coding-dsa

Quick version for revision: [2026-07-15-front-end-machine-coding-file-tree-and-javascript-react-concepts-quick.md](../quick/2026-07-15-front-end-machine-coding-file-tree-and-javascript-react-concepts-quick.md)

How to read this guide: each section has **What it really asks** (easy words), **A strong answer**, and **What the candidate did / what to add**.

---

## Words you need

| Word | Easy meaning |
|---|---|
| **Machine coding** | A short build task done live, judged on working code and structure |
| **Recursive component** | A component that renders itself for nested data |
| **Event loop** | The mechanism that runs queued callbacks when the call stack is empty |
| **Microtask / macrotask** | Promise callbacks / timer and I/O callbacks (microtasks run first) |
| **Closure** | A function that remembers the variables around where it was created |
| **Virtual DOM** | React's in-memory tree used to work out what changed |
| **Reconciliation** | Comparing the old and new trees to update only what changed |
| **Memoization** | Saving a result so repeated work is skipped |

---

## Part 1: Machine coding: the file tree

### The task

Given **initial data** (folders and files, nested), render a **file explorer**: **folders collapse and expand on click**, files show their names. Generic code that works if the data changes. No animation, no styling effort. **It must work.**

### What it really asks

"Can you model **recursive data** with a **recursive component**, keep **open state per folder**, and use **keys** properly?"

### A strong solution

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

**Why this design works:**
- **One component, recursive.** A folder renders its children by rendering `TreeNode` again.
- **State lives inside each folder**, so opening one folder never re-renders or opens another.
- **Functional update** (`setOpen(o => !o)`) avoids stale state.
- **`key={child.id}`**, not the array index.
- **Depth** controls indentation, with no extra data.
- **Accessibility:** a button role, keyboard support and `aria-expanded`.

**Extensions to mention (even if you do not build them):** expand all and collapse all, **lazy loading children** for big folders, **search and highlight**, **rename and delete** with immutable updates, **virtualization** for huge trees, **persisting open state** (a set of open IDs lifted to the parent).

### What the candidate did well

- Reasoned correctly: "if it is a folder, render children; if not, return the name. We need an `isOpen` state per folder, and a **recursive** structure."
- Used `useState` for open and closed, a +/- indicator and a click handler.

### What went wrong (and the debugging lesson)

- **Nothing rendered at first.** The component received the **whole array** but treated it as a **single item**, so `item` was `undefined` (found with a `console.log`). The fix was to **map over the data and render one `TreeNode` per item**.
- A **type error** (a `Boolean`-typed prop) and a misnamed setter (`setOpen`) cost time.
- **Time check:** about 20 minutes were available, and the working solution came near the end.

**Habits that prevent this:**
1. **Write the data shape first** (the type), then the component signature.
2. **Start with the simplest render** (just the top-level names), see it on screen, **then** add the toggle, **then** recursion.
3. **`console.log` the props** as soon as something is `undefined`.
4. **Talk less while typing.** Say the plan once, then build.

---

## Part 2: Concept questions

### Cross Question 1: "What is the event loop in JavaScript?"

**What it really asks:** "Can you explain how a single thread does many things?"

**A strong answer:** JavaScript runs on **one thread** with a **call stack**. Slow work (timers, network, file reads) is **handed to the browser or runtime**. When it finishes, its callback goes into a **queue**. The **event loop** takes a callback from the queue **only when the call stack is empty**. There are **two queues**: the **microtask queue** (promise callbacks, `queueMicrotask`) runs **first and fully**; then **one macrotask** (timer, I/O, UI event); then microtasks again.

```js
console.log("A");
setTimeout(() => console.log("B"), 0);      // macrotask
Promise.resolve().then(() => console.log("C")); // microtask
console.log("D");
// A, D, C, B
```

The candidate started with "event loop means you can do multiple things at the same time". **Better:** "one thing at a time, but slow work does not block, because callbacks wait in a queue." Add the **microtask versus macrotask** order, which is the usual follow-up.

### Cross Question 2: "What is a closure? Can it cause a memory leak?"

**A strong answer:**
- A **closure** is a function **plus the variables of the scope where it was created**, kept alive even after that scope has finished.

```js
function counter() {
  let n = 0;                 // remembered by the inner function
  return () => ++n;
}
const next = counter();
next(); next();              // 1, 2
```

- **Uses:** private state, function factories, callbacks, memoization, `useCallback` and `useEffect` in React.
- **Memory leak:** the garbage collector cannot free **a variable a live closure still references**. If a closure holds a **large object** (or a big DOM node) and the closure itself stays reachable (an unremoved event listener, a long-lived timer, a cache), **the object stays in memory**. Fix by **removing listeners, clearing timers, and not capturing what you do not need**.
- **React trap:** a closure inside an effect or handler can capture **old state (a stale closure)**. Use functional updates or correct dependency arrays.

The candidate said closures relate to **lexical scope** and that **large objects stored in a closure and never released cause a leak**. Correct.

### Cross Question 3: "How does React render and re-render? What is the virtual DOM?"

**A strong answer:**
- React builds a **tree of elements** (the virtual DOM) from your components. When **state or props change**, it builds a **new tree**, **compares it with the old one (reconciliation)** and applies **only the differences** to the real DOM.
- **Two phases:** a **render phase** (compute the new tree, can be paused or repeated) and a **commit phase** (apply to the DOM, run layout effects, then effects).
- **Rules of the diff:** a **different element type** replaces the subtree; the **same type** updates in place; **`key`** identifies list items.
- A component **re-renders** when its **state changes**, its **parent re-renders** (even with the same props, unless memoized), or a **context it uses changes**.

The candidate described a virtual tree, re-rendering as patching, and the render and commit idea. **Add the three re-render triggers.**

### Cross Question 4: "When do you use `useEffect`?"

**A strong answer:** for **side effects after render**: **fetching data**, **subscriptions**, timers, syncing with something outside React. **Do not use it to compute values from state** (compute during render) or to respond to a click (use the handler). Include the **dependency array** and a **cleanup function**.

```jsx
useEffect(() => {
  const ctrl = new AbortController();
  fetch(url, { signal: ctrl.signal }).then(r => r.json()).then(setData);
  return () => ctrl.abort();        // cleanup on change or unmount
}, [url]);
```

### Cross Question 5: "How do you stop unnecessary re-renders and cache work?"

**A strong answer:** **measure first** (React Profiler). Then:

| Tool | Caches | Use when |
|---|---|---|
| `React.memo` | A component's output | Props are stable and the component is expensive |
| `useMemo` | A computed value | A heavy calculation depends on a few inputs |
| `useCallback` | A function reference | Passing callbacks to memoized children or effect dependencies |

Also: **move state down** to where it is used, **split contexts**, **virtualize long lists**, and use **stable keys**. The candidate listed the three tools correctly and mentioned **tree shaking** (a build-time idea that removes unused code, not a render optimization).

---

## Part 3: What the candidate shared afterwards (useful advice)

- **Machine-coding questions** (for example, write your own `Promise.all`, `call`, `bind`, `apply`, debounce, a polyfill) **repeat across companies**. **Prepare a list of 15 to 20** and practice them **until the interview prep is done**, then re-read them the night before. If you have **never solved** one, **you will not invent the solution** under pressure.
- When asked a question, **stay calm and answer slowly**. Rushing does not help.

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| Rendered nothing: passed the array as one item | Write the data type and the component signature first |
| Mixed typing and explaining | Plan aloud once, then code quietly |
| Event loop explained as "many things at once" | One thread, queue, microtasks before macrotasks |
| No microtask example | Memorize the A, D, C, B example |
| Machine-coding list not ready | Keep a list of 15 standard tasks and solve each once |
| Unclear audio | Check the microphone and connection before the call |

## Common mistakes

- Putting open state in the parent as a single boolean for all folders.
- Using the array index as the key.
- Mutating state directly.
- `useEffect` for derived values.
- Missing cleanup in effects.
- Memoizing everything.
- Holding large objects in long-lived closures.

## Practice questions (cover the answers, say them aloud)

1. Build a collapsible file tree. Where does the open state live?
2. Add "expand all". How does the state change?
3. What prints: sync log, `setTimeout 0`, promise `then`, sync log?
4. Explain a closure and one way it leaks memory.
5. What is a stale closure in a React effect?
6. Why does a child re-render when its parent does?
7. When is `useEffect` the wrong tool?
8. `React.memo`, `useMemo`, `useCallback`: what does each cache?
9. Implement `Promise.all`, `debounce` and `bind` from scratch.
10. How do you keep a huge tree fast?
