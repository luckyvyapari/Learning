# Full-Stack AI Round (Hinglish): API Security, Performance, LLM Service, React aur Next.js: Long Guide

English version: [long](../../2026-06-24-full-stack-ai-python-react-nextjs-fundamentals/long/2026-06-24-full-stack-ai-python-react-nextjs-fundamentals-long.md) | Quick: [hinglish quick](../quick/2026-06-24-full-stack-ai-python-react-nextjs-fundamentals-hinglish-quick.md)

Interview date: 2026-06-24. Ek internal coding-agent tool (editor ke andar plugin) par **full-stack AI engineer** ke liye 45 minute ka **do-interviewer technical round**. Part 1 (Python aur back end): REST security, JWT, API performance, ek LLM content service. Part 2 (front end): React re-renders, reconciliation, micro front ends, rendering modes, bundle size, Context ke pitfalls, ek dashboard design.

Tags: python, react-nextjs-frontend, ai-llm-agents, node-backend-api

## Guide kaise padhein
Har section mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer**, aur **Candidate ne kya kaha / kya jodna chahiye**.

---

## Words jo chahiye

| Word | Easy matlab |
|---|---|
| **JWT** | Signed token jo bina server session ke batata hai tum kaun ho |
| **RBAC / ABAC** | Permissions role ke hisaab se / user aur resource ke attributes ke hisaab se |
| **N+1 query** | List ke liye ek query, phir har item ke liye ek aur query |
| **Read replica** | Database ki copy jo sirf reads serve karti hai |
| **Tracing** | Ek request ko timings ke saath services ke across follow karna |
| **Reconciliation** | React purane aur naye output ko compare karke tay karta hai kya badalna hai |
| **SSR / SSG / ISR / CSR** | Har request par render / build par render / build par render phir refresh / browser mein render |
| **Bundle** | JavaScript file(s) jo browser download karta hai |
| **Tree shaking** | Build time par unused code girana |

---

## Part 1: Python aur back end

### Cross Question 1: "REST API ke liye kaun si security practices use karte ho?"

**Yeh asal mein kya poochta hai:** "Kya tum layers ginwa sakte ho aur bata sakte ho har ek kya rokta hai?"

**Ek strong answer (checklist jo 60 second mein bol sako):**
- **Transport:** har jagah HTTPS (aur HSTS).
- **Authentication:** JWT, API keys ya OAuth. **Authorization:** role-based ya attribute-based **har endpoint aur har object par checks** (users ko doosre users ka data padhne se roko).
- **Input validation aur output encoding:** type, length aur format validate karo (Pydantic). Sirf **parameterized queries**, string se bani SQL kabhi nahi.
- Har user, key aur IP par **rate limiting aur quotas**. Request size limits aur timeouts.
- **Secrets:** secrets manager mein, rotate hote hue, code ya logs mein kabhi nahi. **Passwords ko** slow hash (bcrypt, argon2) se **hash karo**. Sensitive data log mat karo.
- **CORS** known origins tak locked. Security headers. **Dependency updates aur scanning.**
- Sensitive actions ke liye **audit logs**. Database users ke liye least privilege.

Candidate ne rate limiting, JWT, OAuth, RBAC aur attributes, HTTPS, injection ke khilaf input validation, hashing aur secrets log na karna cover kiya. Bahut achhi coverage. **Object-level authorization aur secrets management jodo.**

### Cross Question 2: "JWT samjhao: yeh kaise kaam karta hai?"

**Ek strong answer:**
- **Teen hisse:** **header** (algorithm), **payload** (claims: user ID, issuer, audience, expiry), **signature** (secret ya private key se bana). Token **signed hai, encrypted nahi**: koi bhi padh sakta hai, signature tode bina koi badal nahi sakta. Candidate shuru mein "signature" shabd bhool gaya, phir sambhal gaya. **Teeno naam yaad rakho.**
- **Flow:** login ek **access token** (chhoti zindagi, 5 se 15 minute) aur ek **refresh token** (lambi zindagi) return karta hai. Client access token `Authorization` header mein bhejta hai. Expire hone par refresh token naya deta hai.
- **Stateless:** server signature aur expiry verify karta hai, session lookup nahi. **Kai servers aur services** ke liye achha.
- **Kamzori: revocation.** Chori hua token expire hone tak kaam karta hai. Fixes: chhota expiry, **refresh tokens rotate karo**, logout ya chori hue tokens ke liye Redis mein **deny list**, tokens safely store karo (script chori ke khilaf HTTP-only cookies), aur XSS se bacho.
- Algorithm, issuer, audience aur expiry **verify** karo. `none` algorithm kabhi accept mat karo.

Candidate ne signature ke naam ke alawa yeh sab kaha, aur Redis deny list aur XSS risk sahi bataya.

### Cross Question 3: "API performance aur scalability kaise behtar karte ho?"

**Ek strong answer (pehle naapo, phir is order mein fix karo):**
1. Tracing aur metrics se **bottleneck dhoondo** (andaza nahi).
2. **Database:** sahi **indexes**, **N+1 queries** fix karo (join ya batch), **pagination**, sirf zaroori columns select, read-heavy systems ke liye **read replicas** (link shortener mostly reads hota hai), connection pooling.
3. **Caching:** in-process, **Redis** (shared), static ya public data ke liye HTTP caching aur **CDN**, users ke kareeb **edge functions**. **Invalidation** aur expiry tay karo.
4. **Kaam request path se hatao:** slow tasks ke liye queues aur workers, `202` aur status URL return karo.
5. **Payloads:** compression, chhote responses.
6. **Scale out:** load balancer ke peeche stateless servers.

**N+1 example (candidate ki explanation sahi thi):** ek query ek user load karti hai, phir **N aur queries unke har post ko load karti hain**. Ek joined query ya `WHERE user_id IN (...)` se fix karo.

### Cross Question 4: "Lag kahan hai kaise dhoondhte ho, aur Python mein kaise?"

**Ek strong answer:** **distributed tracing** (OpenTelemetry, Datadog ya Grafana Tempo jaise tool ke saath) har hop ka time dikhata hai: API logic, cache, database, external call. Python mein bhi: har request ka start aur end time log karne wala **middleware**, kaun se functions CPU jalate hain dekhne ke liye **`cProfile` ya `py-spy`**, database mein **slow query logs**, aur queries ke liye `EXPLAIN`. Candidate ne monitoring, tracing aur middleware ka naam liya lekin kaha ki usne Python profiler use nahi kiya tha. **`cProfile` aur `py-spy` naam se jaano.**

### Cross Question 5: "LLM use karke content-generation (summarization) service design karo."

**Ek strong answer (yeh draw karo):**

```
Client -> API gateway (auth, rate limit) -> API service (FastAPI)
   -> prompt builder -> LLM provider -> validator (Pydantic) -> store -> response
                       \-> queue + workers for long or many jobs
```

- **Prompt builder:** ek jagah jo templates aur schema se prompts banati hai, settings ke saath (**temperature, max tokens, output format**).
- **Validation:** model ka output parse aur validate karo (Pydantic). Fail par retry ya repair. Unsafe output reject karo.
- **Storage:** **feedback, audit aur debugging** ke liye prompt, response, model name, user aur cost save karo.
- **Scale:** **queue** (Kafka, SQS ya Celery) ke peeche workers, **backoff ke saath timeouts aur retries**, repeated requests ka **caching**, **rate limits aur har user ka budget**, behtar feel ke liye **streaming**.
- **Documents:** lambe PDFs ke liye **chunk, har ek summarize, phir summaries ko summarize** (map-reduce).
- **Safety aur cost:** document text se prompt injection se bacho, token use log karo, sasta model fallback.

Candidate ne builder, Pydantic ke saath validation, storage, settings aur Kafka ke saath workers describe kiye. **Lambe-document chunking aur streaming aur caching ke points jodo.**

### Chhote sawal

- **Python mein embeddings?** Usne sirf provider libraries use ki thin. Solid line: "Main embedding API call karta hoon, vectors ko metadata ke saath vector database mein store karta hoon, aur similarity se search karta hoon. Maine apna khud ka train nahi kiya." Honest aur kaafi.
- **GraphQL?** Halka use kiya. Jaano: **ek endpoint, client fields chunta hai, over-fetching bachata hai, lekin query-cost limits chahiye aur caching mushkil hai**.

---

## Part 2: React aur Next.js

### Cross Question 1: "Data-heavy dashboards mein re-renders kaise optimize karte ho?"

**Ek strong answer:**
- Pehle React Profiler se **naapo**.
- Stable props wale child components ke liye `React.memo`. Mehngi calculations (sorting, filtering) ke liye `useMemo`. `useCallback` taaki memoized children ko stable function mile.
- **Lists:** **virtualization** (sirf dikhne wali rows render) aur pagination.
- **State placement:** state ko **use hone ki jagah ke kareeb** rakho, bade contexts todo, selectors (Zustand ya Redux) use karo taaki component sirf apne slice par re-render ho.
- **Next.js:** static hisse **server components**, jahan data kam badalta hai wahan **static generation**.
- Sab kuch memoize mat karo: memo ki bhi cost hai.

### Cross Question 2: "React reconciliation kaise tay karta hai kya render karna hai?"

**Ek strong answer:**
- React **purana aur naya tree** (virtual DOM) rakhta hai aur do rules ke saath **diffing algorithm** chalata hai: **alag element types naya subtree dete hain (unmount aur remount)**; **same type node rakhta hai aur props update karta hai**. **Lists mein `key` items ko pehchanta hai**, isliye reorder karne par nodes dobara banane ki jagah move hote hain.
- Phir sirf **asli DOM ke badle hue hisse** update hote hain.
- Interviewer ka follow-up ("update ya unmount aur remount?") bilkul yahi hai: counter `0 -> 1` jaata hai to **same type same position mein, isliye update**. Jo toggle element jodta ya hatata hai, **badla hua `key`**, ya **badla hua component type** unmount aur remount karta hai (aur **apni state kho deta hai**).

Candidate pehle vague jawab ke baad "same element update, naya component remount, key matter karta hai" par sahi idea tak pahuncha. **"Same type aur position state rakhta hai, alag type ya key reset karta hai" bolo to jawab lag jaata hai.**

### Cross Question 3: "Custom micro front end kyun banaya?"

**Ek strong answer:** kai customer sites ne **components share kiye jinhe consistent rehna tha** aur **ek jagah update karna tha**. Micro front end ne **reuse, ek schema, independent development aur testing** diya, aur naye aur purane apps same pieces use kar sakte the. **Trade-offs jodo:** zyada build aur version complexity, shared dependencies, aur design system aur contracts ki zaroorat. Tab use karo jab **kai teams** independently ship karti hain, chhote app ke liye nahi.

### Cross Question 4: "SSR, SSG, ISR ya CSR: kaise chunte ho?"

| Mode | Kab use karein | Cost |
|---|---|---|
| **CSR** | Login ke peeche dashboards, bahut interactive, SEO ki zaroorat nahi | Pehla paint slow, SEO kamzor |
| **SSR** | Har-request data aur **SEO** chahiye | Har request par server kaam |
| **SSG** | Aisa content jo kam badalta hai (blog) | Badalne ke liye rebuild chahiye |
| **ISR** | Zyadatar static lekin har N second ya on demand refresh | Refresh tak purana |

Candidate ka jawab sahi tha (dashboards ke liye CSR, SEO ke liye SSR, blogs ke liye SSG, periodic refresh ke liye ISR). **Ek detail fix karo:** ISR page ko refresh time ke baad **pehli request ke baad background mein** regenerate karta hai, poore rebuild ke bina.

### Cross Question 5: "Tumne bundle size 40 percent kam kiya. Kaise?"

**Ek strong answer (naapo, phir kaato):**
1. **Naapo:** Lighthouse aur **bundle analyzer** se dekho kaun si libraries bhaari hain.
2. **Sirf jo chahiye woh import karo** (named imports, **tree shaking**), khaaskar icon aur utility libraries.
3. Route ke hisaab se aur bhaari components ke liye **dynamic imports aur code splitting**.
4. Fold ke neeche ki cheezein aur images **lazy load** karo (sahi formats aur CDN bhi).
5. Bhaari libraries ko halki se badlo. Dead code aur duplicates hatao.
6. **Dobara naapo aur CI mein budget rakho.**

Candidate ne yeh sab diye.

### Cross Question 6: "Context ke sabse bade performance pitfalls?"

**Ek strong answer:** jab **context value badalti hai, har consumer re-render hota hai**, unrelated hisse use karne wale bhi. Isliye yeh **kam badalne wale** data (theme, user, locale) ke liye theek hai, **high-frequency updates** (live prices) ke liye nahi. Fixes: **contexts todo**, value memoize karo, baar baar badalne wali state **Zustand, Redux ya subscription store** mein le jao, aur server data **React Query** mein rakho. Candidate ne yeh achhe se kaha, aur jodha ki debugging tools Redux se kamzor hain.

### Cross Question 7: "Real-time sentiment dashboard ka front end design karo."

**Ek strong answer:**
- **Data:** server state **React Query** mein (cache, refetch, retries), live updates **WebSocket ya server-sent events** se cache mein merge, **client state** (filters, selected stock) Zustand mein.
- **Structure:** layout, shared components, feature folders, data ke liye hooks, utils, typed API client.
- **Performance:** virtualized tables, memoized chart components, updates throttle karo (har 250 ms batch), skeleton loaders.
- **Quality:** unit tests (Jest ya Vitest aur Testing Library), end-to-end tests (Playwright), error boundaries, accessibility, monitoring.

Candidate ne state, query, folder aur testing layout diya. **Live-update path aur throttling jodo, kyunki "real time" hi sawal ka point tha.**

---

## Role ke baare mein (interviewers ne kya kaha)

Ek **internal AI coding-agent tool** (editor plugin) company mein pehle se live hai. Team ko **front end, back end aur LLM** skills saath chahiye, isliye "full-stack AI". Yeh team mein jodna hai, replacement nahi.

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| JWT mein "signature" bhool gaya | Header, payload, signature aur har ek kis liye hai yaad karo |
| Koi Python profiler ka naam nahi | `cProfile`, `py-spy`, slow query log jaano |
| Reconciliation jawab ko do koshishen lagin | Do rules bolo: type aur key |
| Lambe-document handling ke bina content service | Chunk aur map-reduce jodo |
| Live path ke bina dashboard design | Query cache mein WebSocket ya SSE, throttling ke saath |
| Embeddings sirf libraries ke zariye | Pipeline honestly batao: embed, store, search |

## Common mistakes

- JWT ko encrypted maanna.
- XSS defence ke bina tokens `localStorage` mein rakhna.
- Invalidation plan ke bina caching.
- Naape bina performance fix karna.
- Sab kuch memoize karna.
- React keys ke roop mein index ya random values.
- Tez badalte data ke liye ek bada context.
- Jo pages kabhi nahi badalte unke liye SSR chunna.

## Practice questions (jawab dhako, zor se bolo)

1. Das API security measures ginao aur har ek kya rokta hai.
2. JWT samjhao: parts, refresh flow aur revocation.
3. Slow endpoint fix karo: measurement, phir paanch fixes.
4. N+1 kya hai aur kaise fix karte hain?
5. Scale aur safety ke saath LLM summarization service design karo.
6. React update ki jagah kab unmount aur remount karta hai?
7. CSR, SSR, SSG, ISR: dashboard, blog aur product page ke liye chuno.
8. Bundle 40 percent kaise kaatoge?
9. Context kab bura choice hai?
10. Live dashboard design karo: state, updates, performance, tests.
