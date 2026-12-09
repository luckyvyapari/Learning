# Full-Stack AI Round: API Security, Performance, LLM Service, React and Next.js: Long Guide

Interview date: 2026-06-24. A 45-minute **two-interviewer technical round** for a **full-stack AI engineer** on an internal coding-agent tool (a plugin inside the editor). Part 1 (Python and back end): REST security, JWT, API performance, an LLM content service. Part 2 (front end): React re-renders, reconciliation, micro front ends, rendering modes, bundle size, Context pitfalls, a dashboard design.

Tags: python, react-nextjs-frontend, ai-llm-agents, node-backend-api

Quick version for revision: [2026-06-24-full-stack-ai-python-react-nextjs-fundamentals-quick.md](../quick/2026-06-24-full-stack-ai-python-react-nextjs-fundamentals-quick.md)

How to read this guide: each section has **What it really asks** (easy words), **A strong answer**, and **What the candidate said / what to add**.

---

## Words you need

| Word | Easy meaning |
|---|---|
| **JWT** | Signed token that proves who you are without a server session |
| **RBAC / ABAC** | Permissions by role / by attributes of user and resource |
| **N+1 query** | One query for a list, then one more query for each item |
| **Read replica** | Copy of the database that only serves reads |
| **Tracing** | Following one request across services with timings |
| **Reconciliation** | React comparing old and new output to decide what to change |
| **SSR / SSG / ISR / CSR** | Render on each request / at build / at build then refreshed / in the browser |
| **Bundle** | The JavaScript file(s) the browser downloads |
| **Tree shaking** | Dropping unused code at build time |

---

## Part 1: Python and back end

### Cross Question 1: "Which security practices do you use for a REST API?"

**What it really asks:** "Can you list the layers and say what each stops?"

**A strong answer (a checklist you can say in 60 seconds):**
- **Transport:** HTTPS everywhere (and HSTS).
- **Authentication:** JWT, API keys or OAuth. **Authorization:** role-based or attribute-based **checks on every endpoint and every object** (stop users reading other users' data).
- **Input validation and output encoding:** validate type, length and format (Pydantic). **Parameterized queries** only, never string-built SQL.
- **Rate limiting and quotas** per user, key and IP. Request size limits and timeouts.
- **Secrets:** in a secrets manager, rotated, never in code or logs. **Hash passwords** with a slow hash (bcrypt, argon2). Do not log sensitive data.
- **CORS** locked to known origins. Security headers. **Dependency updates and scanning.**
- **Audit logs** for sensitive actions. Least privilege for database users.

The candidate covered rate limiting, JWT, OAuth, RBAC and attributes, HTTPS, input validation against injection, hashing and not logging secrets. Very good coverage. **Add object-level authorization and secrets management.**

### Cross Question 2: "Explain JWT: how does it work?"

**A strong answer:**
- **Three parts:** **header** (algorithm), **payload** (claims: user ID, issuer, audience, expiry), **signature** (made with a secret or private key). The token is **signed, not encrypted**: anyone can read it, nobody can change it without breaking the signature. The candidate forgot the word "signature" at first, then recovered. **Learn the three names.**
- **Flow:** login returns an **access token** (short life, 5 to 15 minutes) and a **refresh token** (longer life). The client sends the access token in the `Authorization` header. When it expires, the refresh token gets a new one.
- **Stateless:** the server verifies the signature and expiry, no session lookup. Good for **many servers and services**.
- **Weakness: revocation.** A stolen token works until it expires. Fixes: short expiry, **rotate refresh tokens**, a **deny list** in Redis for logged-out or stolen tokens, store tokens safely (HTTP-only cookies against script theft), and defend against XSS.
- **Verify** the algorithm, issuer, audience and expiry. Never accept the `none` algorithm.

The candidate said all of this except the signature name, and correctly mentioned a Redis deny list and the XSS risk.

### Cross Question 3: "How do you improve API performance and scalability?"

**A strong answer (measure first, then fix in this order):**
1. **Find the bottleneck** with tracing and metrics (not guessing).
2. **Database:** proper **indexes**, fix **N+1 queries** (join or batch), **pagination**, select only needed columns, **read replicas** for read-heavy systems (a link shortener is mostly reads), connection pooling.
3. **Caching:** in-process, **Redis** (shared), HTTP caching and a **CDN** for static or public data, **edge functions** closer to users. Decide **invalidation** and expiry.
4. **Work off the request path:** queues and workers for slow tasks, return `202` and a status URL.
5. **Payloads:** compression, smaller responses.
6. **Scale out:** stateless servers behind a load balancer.

**N+1 example (the candidate's explanation was right):** one query loads a user, then **N more queries load each of their posts**. Fix with one joined query or `WHERE user_id IN (...)`.

### Cross Question 4: "How do you find where the lag is, and how in Python?"

**A strong answer:** **distributed tracing** (OpenTelemetry with a tool such as Datadog or Grafana Tempo) shows time per hop: API logic, cache, database, external call. In Python also: **middleware that logs start and end time** per request, **`cProfile` or `py-spy`** to see which functions burn CPU, **slow query logs** in the database, and `EXPLAIN` for the queries. The candidate named monitoring, tracing and middleware but said he had not used a Python profiler. **Know `cProfile` and `py-spy` by name.**

### Cross Question 5: "Design a content-generation (summarization) service using an LLM."

**A strong answer (draw this):**

```
Client -> API gateway (auth, rate limit) -> API service (FastAPI)
   -> prompt builder -> LLM provider -> validator (Pydantic) -> store -> response
                       \-> queue + workers for long or many jobs
```

- **Prompt builder:** one place that builds prompts from templates and a schema, with settings (**temperature, max tokens, output format**).
- **Validation:** parse and validate the model's output (Pydantic). Retry or repair on failure. Reject unsafe output.
- **Storage:** save prompt, response, model name, user and cost for **feedback, audit and debugging**.
- **Scale:** workers behind a **queue** (Kafka, SQS or Celery), **timeouts and retries with backoff**, **caching** of repeated requests, **rate limits and per-user budgets**, **streaming** for a better feel.
- **Documents:** for long PDFs, **chunk, summarize each, then summarize the summaries** (map-reduce).
- **Safety and cost:** guard against prompt injection from document text, log token use, fall back to a cheaper model.

The candidate described the builder, validation with Pydantic, storage, settings and workers with Kafka. **Add the long-document chunking and the streaming and caching points.**

### Smaller questions

- **Embeddings in Python?** He had only used provider libraries. A solid line: "I call an embedding API, store vectors with metadata in a vector database, and search by similarity. I have not trained my own." Honest and enough.
- **GraphQL?** Used lightly. Know: **one endpoint, the client chooses fields, avoids over-fetching, but needs query-cost limits and has harder caching**.

---

## Part 2: React and Next.js

### Cross Question 1: "How do you optimize re-renders in data-heavy dashboards?"

**A strong answer:**
- **Measure first** with the React Profiler.
- `React.memo` for child components with stable props. `useMemo` for expensive calculations (sorting, filtering). `useCallback` so memoized children get a stable function.
- **Lists:** **virtualization** (render only visible rows) and pagination.
- **State placement:** keep state **close to where it is used**, split big contexts, use selectors (Zustand or Redux) so a component re-renders only for its slice.
- **Next.js:** static parts as **server components**, **static generation** where data changes rarely.
- Do not memoize everything: memo has a cost.

### Cross Question 2: "How does React reconciliation decide what to render?"

**A strong answer:**
- React keeps the **previous and the new tree** (virtual DOM) and runs a **diffing algorithm** with two rules: **different element types give a new subtree (unmount and remount)**; **same type keeps the node and updates props**. In **lists, `key` identifies items**, so reordering moves nodes instead of recreating them.
- Then only the **changed parts of the real DOM** are updated.
- The interviewer's follow-up ("update or unmount and remount?") is exactly this: a counter going `0 -> 1` has the **same type in the same position, so it updates**. A toggle that adds or removes an element, a **changed `key`**, or a **changed component type** unmounts and remounts (and **loses its state**).

The candidate reached the right idea with "same element updates, new component remounts, key matters" after a first vague answer. **Say "same type and position keeps state, different type or key resets it" and the answer lands.**

### Cross Question 3: "Why did you build a custom micro front end?"

**A strong answer:** many customer sites shared **components that had to stay consistent** and be **updated in one place**. A micro front end gave **reuse, one schema, independent development and testing**, and new and old apps could use the same pieces. **Add the trade-offs:** more build and version complexity, shared dependencies, and the need for a design system and contracts. Use it when **several teams** ship independently, not for a small app.

### Cross Question 4: "SSR, SSG, ISR or CSR: how do you choose?"

| Mode | Use when | Cost |
|---|---|---|
| **CSR** | Dashboards behind login, very interactive, no SEO need | Slower first paint, weak SEO |
| **SSR** | Per-request data and **SEO** needed | Server work on every request |
| **SSG** | Content that rarely changes (a blog) | Needs a rebuild to change |
| **ISR** | Mostly static but refreshed every N seconds or on demand | Stale until refreshed |

The candidate's answer was correct (CSR for dashboards, SSR for SEO, SSG for blogs, ISR for periodic refresh). **Fix one detail:** ISR regenerates a page **in the background after the first request past the refresh time**, without a full rebuild.

### Cross Question 5: "You cut the bundle size by 40 percent. How?"

**A strong answer (measure, then cut):**
1. **Measure:** Lighthouse and a **bundle analyzer** to see which libraries are heavy.
2. **Import only what you need** (named imports, **tree shaking**), especially icon and utility libraries.
3. **Dynamic imports and code splitting** by route and for heavy components.
4. **Lazy load** below the fold and images (and use proper formats and a CDN).
5. Replace heavy libraries with lighter ones. Remove dead code and duplicates.
6. **Re-measure and keep a budget in CI.**

The candidate gave all of these.

### Cross Question 6: "Biggest performance pitfalls of Context?"

**A strong answer:** when the **context value changes, every consumer re-renders**, even those that use an unrelated part. So it suits **rarely changing** data (theme, user, locale), not **high-frequency updates** (live prices). Fixes: **split contexts**, memoize the value, move frequently changing state to **Zustand, Redux or a subscription store**, and keep server data in **React Query**. The candidate said this well, and added that debugging tools are weaker than for Redux.

### Cross Question 7: "Design a real-time sentiment dashboard front end."

**A strong answer:**
- **Data:** server state in **React Query** (cache, refetch, retries), live updates by **WebSocket or server-sent events** merged into the cache, **client state** (filters, selected stock) in Zustand.
- **Structure:** layout, shared components, feature folders, hooks for data, utils, a typed API client.
- **Performance:** virtualized tables, memoized chart components, throttle updates (batch every 250 ms), skeleton loaders.
- **Quality:** unit tests (Jest or Vitest and Testing Library), end-to-end tests (Playwright), error boundaries, accessibility, monitoring.

The candidate gave the state, query, folder, and testing layout. **Add the live-update path and throttling, because "real time" was the point of the question.**

---

## About the role (what the interviewers said)

An **internal AI coding-agent tool** (an editor plugin) already live in the company. The team needs **front end, back end and LLM** skills together, hence "full-stack AI". It is an addition to the team, not a replacement.

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| Forgot "signature" in JWT | Memorize header, payload, signature and what each is for |
| No Python profiler named | Know `cProfile`, `py-spy`, slow query log |
| Reconciliation answer took two tries | Say the two rules: type and key |
| Content service without long-document handling | Add chunk and map-reduce |
| Dashboard design without the live path | Add WebSocket or SSE into the query cache, with throttling |
| Embeddings only through libraries | Say the pipeline honestly: embed, store, search |

## Common mistakes

- Treating JWT as encrypted.
- Putting tokens in `localStorage` with no XSS defence.
- Caching with no invalidation plan.
- Fixing performance without measuring.
- Memoizing everything.
- Index or random values as React keys.
- One huge context for fast-changing data.
- Choosing SSR for pages that never change.

## Practice questions (cover the answers, say them aloud)

1. List ten API security measures and what each stops.
2. Explain JWT, its parts, refresh flow and revocation.
3. Fix a slow endpoint: measurement, then five fixes.
4. What is N+1 and how do you fix it?
5. Design an LLM summarization service with scale and safety.
6. When does React unmount and remount instead of update?
7. CSR, SSR, SSG, ISR: pick for a dashboard, a blog and a product page.
8. How do you cut a bundle by 40 percent?
9. When is Context a bad choice?
10. Design a live dashboard: state, updates, performance, tests.
