# Front-End Round: Deep Equal, Search Component Bugs and State Management: Quick Guide

Interview date: 2026-12-04. Fast revision. Full explanation and code: [2026-12-04-front-end-deep-equal-search-bugs-and-state-long.md](../long/2026-12-04-front-end-deep-equal-search-bugs-and-state-long.md).

Tags: react-nextjs-frontend, javascript-typescript, coding-dsa

## Main question
Three parts: stack questions (Next.js, Redux vs Context, React Query, micro front ends), live **`deepEqual`**, and **find the bugs in a React search box**.

**Answer in one line:** objects compare by reference so write a **recursive deepEqual** (same value, both objects, same shape, same keys, recurse), and fix the search box with **debounce, abort on cleanup, error and empty states**.

## deepEqual in six lines
1. `a === b` returns true.
2. Both `NaN` returns true.
3. Not both non-null objects returns false.
4. Array vs object mismatch returns false.
5. Key count differs or key missing returns false.
6. Recurse on every key.

## Search box bugs
Request per keystroke (**debounce**), **race condition** (**AbortController** in cleanup), no `res.ok` or error state, no loading or empty state, empty query still calls, no `encodeURIComponent`, no label. Or use **React Query**.

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | `==` vs `===`? | `==` coerces types (`0 == false`). `===` checks type and value. Use `===` |
| 2 | Why `{a:1} === {a:1}` false? | Objects are references. Different addresses |
| 3 | Why not `JSON.stringify` compare? | **Key order**, drops `undefined` and functions, `NaN` becomes `null`, `Date`, `Map`, cycles throw |
| 4 | Debounce? | Wait until typing stops, then act once. **Clear timer, set new timer** every call |
| 5 | Race condition fix? | Abort previous request in effect cleanup, or ignore stale response |
| 6 | Why Next.js? | Server rendering, routing, server functions, monorepo tooling. Not needed for a private dashboard |
| 7 | Redux vs Context vs React Query? | Local state first. Context for rare changes (theme, user). React Query for API data. Redux for complex shared client state |
| 8 | Micro front end? | Separately deployed UI pieces. Challenge: **state sharing host to remote**, version drift, bundles. Fix: small versioned contract, shared singletons, design tokens |
| 9 | Design system? | Headless components plus Tailwind plus tokens |

## What went wrong in the interview
- `deepEqual` by trial and error, equal objects returned false, nested case unfinished.
- Debounce written with an early return, then fixed aloud.
- AbortController never written by hand.
- Only two of many bugs listed.

## Words in 10 seconds
- **Reference type:** variable holds an address.
- **Debounce:** run after quiet time.
- **Throttle:** run at most once per interval.
- **Race condition:** older response overwrites newer.
- **Prop drilling:** passing props through layers.

## Say-it-aloud rules
1. Say the algorithm before typing.
2. Test after each step with tiny inputs.
3. Stuck for 5 minutes: trace one input line by line.
4. List all bugs, then rank them.
5. Debounce clears, then sets.
6. Practise `deepEqual`, `debounce`, abort once a week.

## Mistakes to avoid
- `===` or `JSON.stringify` for objects.
- Forgetting `typeof null`.
- Debounce that never resets.
- Fetch in effect without cleanup.
- Server data in Redux.
- Micro front ends with no state contract.
