# Full-Stack AI Round (Hinglish): API Security, Performance, LLM Service, React aur Next.js: Quick Guide

Interview date: 2026-06-24. Tez revision. Poori explanation: [hinglish long](../long/2026-06-24-full-stack-ai-python-react-nextjs-fundamentals-hinglish-long.md) | English: [quick](../../2026-06-24-full-stack-ai-python-react-nextjs-fundamentals/quick/2026-06-24-full-stack-ai-python-react-nextjs-fundamentals-quick.md)

Tags: python, react-nextjs-frontend, ai-llm-agents, node-backend-api

## Main question
Back end (REST security, JWT, performance, LLM content service) phir front end (re-renders, reconciliation, rendering modes, bundle size, Context, dashboard design).

**Ek line mein jawab:** **pehle naapo**, phir order mein fix karo (database, cache, queue, payload); **har LLM output validate karo**; React mein **state use ke kareeb, memo proof ke saath, key aur type remount tay karte hain**.

## Cross questions, point to point

| # | Sawal | Chhota jawab |
|---|---|---|
| 1 | REST security? | HTTPS, authn plus object-level authz, validation, parameterized queries, rate limits, secrets manager, password hashing, CORS, audit logs |
| 2 | JWT? | Header, payload, signature. Signed, encrypted nahi. Chhota access token plus refresh. Revoke: chhota expiry, rotation, Redis deny list |
| 3 | API performance? | Trace, phir indexes, N+1 fix, pagination, replicas, Redis, CDN aur edge, queues, stateless scale-out |
| 4 | Lag dhoondho? | OpenTelemetry tracing, middleware timing, `cProfile`, `py-spy`, slow query log |
| 5 | LLM content service? | Gateway, prompt builder, LLM, Pydantic validation, store, queue aur workers, lambe docs chunk, cache, stream |
| 6 | Re-render control? | Pehle Profiler, `memo`, `useMemo`, `useCallback`, virtualization, state todo, server components |
| 7 | Reconciliation? | Purana aur naya tree diff. Same type aur position update. Alag type ya key remount aur state reset |
| 8 | Micro front end? | Reuse, consistency, independent teams. Cost: build aur version complexity |
| 9 | SSR, SSG, ISR, CSR? | CSR dashboards, SSR har-request SEO, SSG static, ISR background refresh ke saath static |
| 10 | Bundle 40% kam? | Analyzer, named imports, tree shaking, dynamic import, code splitting, lazy images, CI mein budget |
| 11 | Context pitfalls? | Sab consumers re-render. Tez updates ke liye nahi. Todo ya Zustand, Redux, React Query |
| 12 | Live dashboard? | React Query plus cache mein WebSocket ya SSE, UI state ke liye Zustand, virtualized tables, throttle, tests |

## Kya galat gaya
- JWT mein "signature" bhool gaya.
- Koi Python profiler ka naam nahi.
- Reconciliation jawab ko do koshishen lagin.
- Dashboard design mein live update path chhoota.

## 10 second mein words
- **N+1:** ek query plus har item ki ek.
- **Tree shaking:** unused code girao.
- **Virtualization:** sirf dikhne wali rows render.
- **ISR:** background mein refresh hone wala static page.
- **Revocation:** expiry se pehle token cancel.

## Zor se bolne ke rules
1. Naapo, phir fix.
2. JWT ke teen hisse ke naam.
3. LLM output validate.
4. Key aur type remount tay karte hain.
5. Memo sirf proof ke saath.
6. Live data ko throttling chahiye.

## Mistakes jo avoid karni hain
- JWT ko encrypted maanna.
- Invalidation ke bina cache.
- Sab kuch memoize.
- Index as key.
- Ek bada context.
- Static pages ke liye SSR.


## Candidate ne kya kaha (call se) aur farq
| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| 1. REST security? | Rate limiting, JWT/OAuth/API keys, RBAC/ABAC, validation, hashing, logs | Object-level authz, secrets manager/rotation, HTTPS/HSTS, CORS |
| 2. JWT? | Stateless, access/refresh flow, Redis deny list, XSS risk; signature bhoola | Teeno parts bina atke bolna aur `none` algorithm reject karna |
| 3. API performance? | DB/third-party lag, logs, caching, indexing, N+1 example | Trace/measure order, read replicas, CDN, queues, compression |
| 4. Lag dhoondho? | OpenTelemetry, Datadog, timing middleware; Python profiler nahi | `cProfile`, `py-spy`, DB slow query logs aur `EXPLAIN` |
| 5. LLM content service? | Gateway, FastAPI, prompt builder, LLM, Pydantic, store, Kafka | Lambe docs chunking (map-reduce), streaming, caching, safety |
| 6. Re-render control? | `React.memo`, `useMemo`, `useCallback`, virtualization, pagination | Pehle React Profiler, state use ke kareeb, server components |
| 7. Reconciliation? | Pehle vague, phir same type update aur naya type/key remount | Seedhe bolo: same type/position state rakhta, alag type/key reset |
| 8. Micro front end? | Reusability, UI consistency, independent dev ke liye banaya | Trade-offs: build/version complexity, shared deps, kab avoid karein |
| 9. SSR, SSG, ISR, CSR? | Dashboards CSR, SEO SSR, static SSG, periodic ISR | Hydration browser mein hoti hai; ISR background mein regenerate |
| 10. Bundle 40% kam? | Lighthouse, named imports, tree shaking, code splitting, lazy load | Bundle analyzer ka naam aur CI mein bundle budget |
| 11. Context pitfalls? | Frequent updates par sab re-render; Redux/Zustand se weak debug | Contexts todna, value memoize, server state React Query mein |
| 12. Live dashboard? | Zustand/Redux, React Query cache, CDN, folder/testing layout | WebSocket/SSE live updates, throttling (250 ms), virtualized tables |
