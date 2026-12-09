# Front-End Round: Machine Coding a File Tree, Then JavaScript and React Concepts: Quick Guide

Interview date: 2026-07-15. Fast revision. Full explanation and code: [2026-07-15-front-end-machine-coding-file-tree-and-javascript-react-concepts-long.md](../long/2026-07-15-front-end-machine-coding-file-tree-and-javascript-react-concepts-long.md).

Tags: react-nextjs-frontend, javascript-typescript, coding-dsa

## Main question
Build a **collapsible folder and file tree** from nested data (no styling). Then event loop, closures, React rendering, `useEffect`, memoization.

**Answer in one line:** **one recursive component**, **open state inside each folder**, **keys from IDs**, type first, build the simplest render, then toggle, then recursion.

## Code in short
```tsx
function TreeNode({node, depth=0}) {
  const [open,setOpen]=useState(false);
  if (node.type==="file") return <div style={{paddingLeft:depth*16}}>{node.name}</div>;
  return (<div><div onClick={()=>setOpen(o=>!o)}>{open?"-":"+"} {node.name}</div>
    {open && node.children?.map(c=><TreeNode key={c.id} node={c} depth={depth+1}/>)}</div>);
}
// parent: data.map(n => <TreeNode key={n.id} node={n} />)
```

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | Where does open state live? | Inside each folder component. Lift to parent only for expand-all or persistence |
| 2 | Why not index as key? | Reorders and deletes break identity. Use IDs |
| 3 | Event loop? | One thread, queues, run a callback only when the stack is empty. Microtasks before macrotasks |
| 4 | Order of sync, `setTimeout 0`, promise? | Sync first, then promise (microtask), then timer |
| 5 | Closure? | Function plus remembered scope variables |
| 6 | Closure leak? | A live closure keeps big objects reachable. Remove listeners, clear timers |
| 7 | Virtual DOM? | In-memory tree, diffed against the new one, only changes hit the real DOM |
| 8 | What re-renders a component? | Own state, parent re-render, changed context |
| 9 | `useEffect` use? | Side effects after render with deps and cleanup. Not for derived values |
| 10 | Memo tools? | `memo` component, `useMemo` value, `useCallback` function |

## What went wrong
- Nothing rendered: array passed as a single item.
- Typed and explained at once.
- Event loop described as "many things at once".
- No ready list of machine-coding tasks.

## Words in 10 seconds
- **Recursive component:** renders itself for children.
- **Microtask:** promise callback, runs first.
- **Stale closure:** old state captured.
- **Reconciliation:** diff old and new tree.
- **Memoization:** save a result.

## Say-it-aloud rules
1. Data type first.
2. Simplest render first.
3. `console.log` props at the first `undefined`.
4. Plan aloud, then code quietly.
5. Know the A, D, C, B example.
6. Keep 15 machine-coding tasks ready.

## Mistakes to avoid
- One boolean for all folders.
- Index keys.
- Direct state mutation.
- Effects without cleanup.
- Memoizing everything.
