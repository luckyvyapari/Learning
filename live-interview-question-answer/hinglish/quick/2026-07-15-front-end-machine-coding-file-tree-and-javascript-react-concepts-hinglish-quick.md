# Front-End Round (Hinglish): File Tree Machine Coding, Phir JavaScript aur React Concepts: Quick Guide

Interview date: 2026-07-15. Tez revision. Poori explanation aur code: [hinglish long](../long/2026-07-15-front-end-machine-coding-file-tree-and-javascript-react-concepts-hinglish-long.md) | English: [quick](../../2026-07-15-front-end-machine-coding-file-tree-and-javascript-react-concepts/quick/2026-07-15-front-end-machine-coding-file-tree-and-javascript-react-concepts-quick.md)

Tags: react-nextjs-frontend, javascript-typescript, coding-dsa

## Main question
Nested data se **collapsible folder aur file tree** banao (styling nahi). Phir event loop, closures, React rendering, `useEffect`, memoization.

**Ek line mein jawab:** **ek recursive component**, **har folder ke andar open state**, **IDs se keys**, pehle type, sabse simple render, phir toggle, phir recursion.

## Code chhote mein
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

| # | Sawal | Chhota jawab |
|---|---|---|
| 1 | Open state kahan rehti hai? | Har folder component ke andar. Sirf expand-all ya persistence ke liye parent mein lift |
| 2 | Index key kyun nahi? | Reorder aur delete se identity tootti hai. IDs use karo |
| 3 | Event loop? | Ek thread, queues, callback tab chalao jab stack khali ho. Macrotasks se pehle microtasks |
| 4 | Sync, `setTimeout 0`, promise ka order? | Pehle sync, phir promise (microtask), phir timer |
| 5 | Closure? | Function plus yaad rakhe scope variables |
| 6 | Closure leak? | Zinda closure bade objects ko reachable rakhta hai. Listeners hatao, timers clear |
| 7 | Virtual DOM? | In-memory tree, naye se diff, sirf badlav asli DOM par |
| 8 | Component ko kya re-render karta hai? | Apni state, parent re-render, badla context |
| 9 | `useEffect` use? | Render ke baad side effects deps aur cleanup ke saath. Derived values ke liye nahi |
| 10 | Memo tools? | `memo` component, `useMemo` value, `useCallback` function |

## Kya galat gaya
- Kuch render nahi hua: array ek item ki tarah pass hua.
- Typing aur explaining saath mein.
- Event loop "kai kaam ek saath" bataya.
- Machine-coding tasks ki list taiyaar nahi.

## 10 second mein words
- **Recursive component:** children ke liye khud ko render karta hai.
- **Microtask:** promise callback, pehle chalta hai.
- **Stale closure:** purani state capture.
- **Reconciliation:** purane aur naye tree ka diff.
- **Memoization:** result save.

## Zor se bolne ke rules
1. Pehle data type.
2. Pehle sabse simple render.
3. Pehle `undefined` par props `console.log`.
4. Plan zor se, phir chupchaap code.
5. A, D, C, B example jaano.
6. 15 machine-coding tasks taiyaar rakho.

## Mistakes jo avoid karni hain
- Sab folders ke liye ek boolean.
- Index keys.
- Direct state mutation.
- Cleanup ke bina effects.
- Sab kuch memoize.
