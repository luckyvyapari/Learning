# Front-End Round (Hinglish): Deep Equal, Search Component Bugs aur State Management: Quick Guide

Interview date: 2026-12-04. Fast revision. Poori explanation aur code: [hinglish long](../long/2026-12-04-front-end-deep-equal-search-bugs-and-state-hinglish-long.md) | English: [quick](../../2026-12-04-front-end-deep-equal-search-bugs-and-state/quick/2026-12-04-front-end-deep-equal-search-bugs-and-state-quick.md).

Tags: react-nextjs-frontend, javascript-typescript, coding-dsa

## Main question
Teen parts: stack ke sawal (Next.js, Redux vs Context, React Query, micro front ends), live **`deepEqual`**, aur **React search box ke bugs dhoondhna**.

**Ek line mein answer:** objects reference se compare hote hain, isliye **recursive deepEqual** likho (same value, both objects, same shape, same keys, recurse), aur search box ko **debounce, cleanup mein abort, error aur empty states** se fix karo.

## deepEqual chhe lines mein
1. `a === b` to true.
2. Dono `NaN` to true.
3. Dono non-null objects nahi to false.
4. Array vs object mismatch to false.
5. Key count alag ya key missing to false.
6. Har key par recurse.

## Search box bugs
Har keystroke par request (**debounce**), **race condition** (cleanup mein **AbortController**), `res.ok` ya error state nahi, loading ya empty state nahi, khali query par bhi call, `encodeURIComponent` nahi, label nahi. Ya **React Query** use karo.

## Cross questions, point to point

| # | Sawal | Chhota answer |
|---|---|---|
| 1 | `==` vs `===`? | `==` types convert karta hai (`0 == false`). `===` type aur value check karta hai. `===` use karo |
| 2 | `{a:1} === {a:1}` false kyun? | Objects references hain. Alag addresses |
| 3 | `JSON.stringify` compare kyun nahi? | **Key order**, `undefined` aur functions drop, `NaN` `null` ban jaata hai, `Date`, `Map`, cycles throw |
| 4 | Debounce? | Typing rukne tak wait, phir ek baar action. Har call par **timer clear, naya timer set** |
| 5 | Race condition fix? | Effect cleanup mein pichhli request abort, ya stale response ignore |
| 6 | Next.js kyun? | Server rendering, routing, server functions, monorepo tooling. Private dashboard ke liye zaroori nahi |
| 7 | Redux vs Context vs React Query? | Pehle local state. Context kam badalne wale (theme, user) ke liye. API data ke liye React Query. Complex shared client state ke liye Redux |
| 8 | Micro front end? | Alag deploy hue UI pieces. Challenge: **host se remote state sharing**, version drift, bundles. Fix: chhota versioned contract, shared singletons, design tokens |
| 9 | Design system? | Headless components plus Tailwind plus tokens |

## Interview mein kya galat gaya
- `deepEqual` trial and error se, equal objects par false, nested case adhura.
- Debounce early return ke saath likha, phir bolte bolte theek kiya.
- AbortController kabhi haath se nahi likha.
- Bahut saare bugs mein se sirf do list kiye.

## 10 second mein words
- **Reference type:** variable mein address.
- **Debounce:** shaanti ke baad chalao.
- **Throttle:** interval mein maximum ek baar.
- **Race condition:** purana response naye ko overwrite kare.
- **Prop drilling:** layers se props guzarna.

## Zor se bolne ke rules
1. Typing se pehle algorithm bolo.
2. Har step ke baad chhote inputs se test.
3. 5 minute atke: ek input ko line by line trace karo.
4. Saare bugs list karo, phir rank karo.
5. Debounce pehle clear, phir set.
6. `deepEqual`, `debounce`, abort har hafte ek baar practise karo.

## Mistakes jo avoid karni hain
- Objects ke liye `===` ya `JSON.stringify`.
- `typeof null` bhoolna.
- Debounce jo reset nahi hota.
- Cleanup ke bina effect mein fetch.
- Server data Redux mein.
- State contract ke bina micro front ends.


## Candidate ne kya kaha (call se) aur farq
| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| 1. `==` vs `===`? | Coercion vs strict type+value equality sahi samjhayi | Special cases (`NaN === NaN` false, `+0 === -0` true) jodo |
| 2. `{a:1} === {a:1}` false kyun? | Objects reference types hain aur alag memory addresses compare hote hain | Bilkul sahi jawab |
| 3. `JSON.stringify` compare kyun nahi? | Key order (`{x:1,y:2}` vs `{y:2,x:1}`) fail hone ka case sahi pakda | `undefined`/functions drop, `NaN`->`null`, `Date`/`Map` aur cyclic errors bhi jodo |
| 4. Debounce? | Closure + timer bataya, par pehle early-return (galat) likhkar bolte hue theek kiya | Rule yaad rakho: har call par `clearTimeout`, phir naya `setTimeout` |
| 5. Race condition fix? | Search box mein AbortController cleanup bataya, par khud kabhi likha nahi tha | `fetch(url, { signal })` aur `controller.abort()` haath se likhna practice karo |
| 6. Next.js kyun? | Optimization, server functions, Turborepo bataya par "Next SPA ke liye hai" bola | Next React par SSR/SSG aur routing jodta hai; private dashboard par React kaafi |
| 7. Redux vs Context vs React Query? | Context read-heavy, Redux async/permissions, aur React Query sirf cache bataya | React Query server-state (refetch, dedupe, retries) hai; async data Redux mein nahi |
| 8. Micro front end? | B2B2C multi-merchant ke liye fast shipping aur host-remote state sharing pain bataya | Version drift, bundle duplication, versioned contract aur error boundaries jodo |
| 9. Design system? | Heavy UI library se Headless + Tailwind par apna design system banana bataya | Design tokens, accessibility aur chhote bundle ka fayda ek line mein jodo |
