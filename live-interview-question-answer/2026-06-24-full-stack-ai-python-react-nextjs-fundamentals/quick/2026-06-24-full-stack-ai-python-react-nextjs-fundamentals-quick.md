# Full-Stack AI Round: API Security, Performance, LLM Service, React and Next.js: Quick Guide

Interview date: 2026-06-24. Fast revision. Full explanation: [2026-06-24-full-stack-ai-python-react-nextjs-fundamentals-long.md](../long/2026-06-24-full-stack-ai-python-react-nextjs-fundamentals-long.md).

Tags: python, react-nextjs-frontend, ai-llm-agents, node-backend-api

## Main question
Back end (REST security, JWT, performance, an LLM content service) then front end (re-renders, reconciliation, rendering modes, bundle size, Context, dashboard design).

**Answer in one line:** **measure first**, then fix in order (database, cache, queue, payload); **validate every LLM output**; in React, **state close to use, memo with proof, key and type decide remount**.

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | REST security? | HTTPS, authn plus object-level authz, validation, parameterized queries, rate limits, secrets manager, password hashing, CORS, audit logs |
| 2 | JWT? | Header, payload, signature. Signed not encrypted. Short access token plus refresh. Revoke with short expiry, rotation, Redis deny list |
| 3 | API performance? | Trace, then indexes, fix N+1, pagination, replicas, Redis, CDN and edge, queues, stateless scale-out |
| 4 | Find the lag? | OpenTelemetry tracing, middleware timing, `cProfile`, `py-spy`, slow query log |
| 5 | LLM content service? | Gateway, prompt builder, LLM, Pydantic validation, store, queue and workers, chunk long docs, cache, stream |
| 6 | Re-render control? | Profiler first, `memo`, `useMemo`, `useCallback`, virtualization, split state, server components |
| 7 | Reconciliation? | Diff old and new tree. Same type and position updates. Different type or key remounts and resets state |
| 8 | Micro front end? | Reuse, consistency, independent teams. Costs: build and version complexity |
| 9 | SSR, SSG, ISR, CSR? | CSR dashboards, SSR SEO per request, SSG static, ISR static with background refresh |
| 10 | Bundle down 40%? | Analyzer, named imports, tree shaking, dynamic import, code splitting, lazy images, budget in CI |
| 11 | Context pitfalls? | All consumers re-render. Not for fast updates. Split or use Zustand, Redux, React Query |
| 12 | Live dashboard? | React Query plus WebSocket or SSE into cache, Zustand for UI state, virtualized tables, throttle, tests |

## What went wrong
- Forgot "signature" in JWT.
- No Python profiler named.
- Reconciliation answer took two tries.
- Dashboard design missed the live update path.

## Words in 10 seconds
- **N+1:** one query plus one per item.
- **Tree shaking:** drop unused code.
- **Virtualization:** render only visible rows.
- **ISR:** static page refreshed in background.
- **Revocation:** cancel a token before expiry.

## Say-it-aloud rules
1. Measure, then fix.
2. Name the three JWT parts.
3. Validate LLM output.
4. Key and type decide remount.
5. Memo only with proof.
6. Live data needs throttling.

## Mistakes to avoid
- JWT treated as encrypted.
- Cache without invalidation.
- Memoize everything.
- Index as key.
- One giant context.
- SSR for static pages.
