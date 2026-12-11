# Full-Stack aur AI Fundamentals Round (Hinglish): Node, React, Work Distribution, MCP: Long Guide

English version: [long](../../2026-08-11-node-react-ai-fundamentals-and-work-distribution/long/2026-08-11-node-react-ai-fundamentals-and-work-distribution-long.md) | Quick: [hinglish quick](../quick/2026-08-11-node-react-ai-fundamentals-and-work-distribution-hinglish-quick.md)

Interview date: 2026-08-11. Ek **observability team** (team metrics, traces aur logs store karti hai aur performance problems ka root cause dhoondhne wale AI agents bana rahi hai) mein senior full-stack aur AI role ke liye 45 minute ka **technical screening**. Ek interviewer. **Fundamentals sawalon** ki lambi list: Node.js, React, Python, ek AI project, MCP, Kubernetes, Docker. Ek **scenario design sawal** (pods mein kaam baantna) main system question hai.

Tags: javascript-typescript, react-nextjs-frontend, ai-llm-agents, devops-cloud, engineering-leadership

## Guide kaise padhein
Har section mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer** (technical), aur **Candidate ne kya kaha / kya jodna chahiye**.

---

## Words jo chahiye

| Word | Easy matlab |
|---|---|
| **Event loop** | Woh loop jo ek JavaScript thread ko kai tasks chalane deta hai, slow kaam par kabhi na ruk kar |
| **libuv** | Node.js ke neeche C library jo event loop, thread pool aur file ya network kaam karti hai |
| **Starvation** | Kuch loop ko busy rakhta hai taaki doosre tasks ki baari kabhi na aaye |
| **Memory leak** | Memory jo ab zaroori nahi lekin abhi bhi referenced hai, isliye free nahi hoti |
| **Stream** | Data chhote chunks mein process hota hai, sab ek saath nahi |
| **Fiber** | React ka work scheduler: rendering ko chhote units mein todta hai jo pause aur resume ho sakte hain |
| **Memoization** | Same inputs ke liye calculation ka result yaad rakhna |
| **Coroutine** | Aisa function jo pause aur resume ho sakta hai (Python `async def`) |
| **MCP** | Model Context Protocol: AI agent ko tools aur data sources call karne ka standard tareeka |
| **Pod** | Kubernetes mein sabse chhoti running unit (ek ya zyada containers) |
| **StatefulSet** | Aise pods ke liye Kubernetes controller jinhe stable identity aur storage chahiye |
| **Multi-stage build** | Docker build jo build ke liye ek image aur chalane ke liye chhoti image use karta hai |

---

## Part 1: System sawal. Pods mein bina duplicate ke kaam baantna

### Scenario

> Ek REST API **1,000 devices** ka data deta hai (har ek ka unique device ID). Woh **ek call mein zyada se zyada 200 IDs** deta hai (pagination). Tumhari application **ek baar mein 200** process kar sakti hai. Tum **horizontally 5 pods** tak scale karte ho. **Load balancer nahi hai** kyunki **data tum pull karte ho**. **Duplicates ke bina** pods mein device IDs kaise baantoge?

**Yeh asal mein kya poochta hai:** "Pull kiye hue kaam ko identical workers mein kaise baantoge, bina coordinator ko single point of failure banaye?"

### Ek strong answer (options, phir ek chuno)

**Option A: Hash se deterministic partitioning (sabse simple, koi shared state nahi).**
- Har pod ko `N` mein se ek **index** `i` do (Kubernetes **StatefulSet** pods ko stable ordinals `0..N-1` deta hai, aur `N` config se aata hai).
- Har pod **wahi ID list** fetch karta hai (ya apne pages), aur sirf wahi IDs process karta hai jahan `hash(deviceId) % N == i`.
- **Banawat se duplicates nahi. Coordination nahi.** Same device hamesha same pod mein jaata hai (caching aur ordering ke liye achha).
- **Kamzori:** `N` badalne se zyadatar IDs reshuffle hote hain. **Consistent hashing** ya **fixed virtual partitions** (jaise 64 partitions, har pod partitions ki range own kare) use karo taaki scaling mein kam hi move ho.

**Option B: Ek scheduler work ko queue (Kafka, SQS, ya Redis stream) mein publish karta hai. Pods consume karte hain.**
- Ek chhota **producer** 1,000 IDs pull karta hai, 200 ke batches (ya per-device messages) mein todta hai, aur publish karta hai.
- **Kafka** mein `deviceId` (**key**) se partition karo aur pods ko **ek consumer group** mein rakho: har partition group ke **sirf ek consumer** ke dwara padha jaata hai, isliye pods ke beech duplicates nahi, aur same device ka order bana rehta hai. Interviewer ka "sharding" idea yahi tha.
- Plain queue (SQS) mein message ek baar mein ek consumer ko diya jaata hai, lekin **at-least-once delivery** ka matlab kabhi kabhi duplicates, isliye processing **idempotent** honi chahiye (`deviceId + timestamp` key, upsert).

**Option C: Lease se kaam claim karo (Redis ya database).**
- Har pod atomic operation se batch **claim** karta hai: `SET batch:7 pod-3 NX EX 60` (sirf tab set karo jab set na ho, 60 second mein expire). Owner kaam karta hai, phir done mark karta hai. Pod mar jaaye to lease expire hoti hai aur doosra pod le leta hai.
- Tab use karo jab work items uneven hon aur **dynamic balancing** chahiye.

**Chuno:** Steady pull job ke liye **Option A (stable pod IDs ke saath hash partitions)** sabse kam infrastructure hai. Bursty ya uneven kaam ke liye **Option B (keyed partitions wali queue)**. Hamesha safety net ke roop mein **idempotent processing** aur **lag ki monitoring** jodo.

**Yeh bhi bolo:**
- **Leader election** agar sirf ek pod ko pull karna hai (Kubernetes lease).
- **Store mein dedup:** `(deviceId, readingTime)` par unique key taaki duplicate doosri row na bana sake.
- Upstream API ke **rate limits** (5 pods ko ek hi page fetch mat karne do).
- **Failure:** agar pod batch ke beech mein crash kare to? (Lease expiry, ya consumer-group rebalance aur replay.)

### Candidate ne kya kaha

- **Redis** store jo device IDs rakhta hai taaki duplicate na hon, aur pods 200 ke batches pull karte hain (Option C ke kareeb, lekin atomic claim detail ke bina).
- **Central producer jo Kafka mein push karta hai aur pods consumers**, dedup ke liye **Redis** ke saath. Yeh Option B ke kareeb hai.
- **Sharding** par usne kaha ki iska matlab "bade table ko column se todna" hai aur use sirf SQL ke liye pata tha, isliye woh jod nahi paya. **Yeh galat hai.** **Sharding data ko rows ke hisaab se** servers mein key se baantna hai (**horizontal partitioning**). Columns se todna **vertical partitioning** hai. Kafka mein partition hi shard hai. Is problem mein shard key `deviceId` hai. Yeh galatfehmi round mein sabse mehngi padi.

---

## Part 2: Node.js

### Cross Question 1: "Event loop samjhao. Hamein iski zaroorat kyun? Worker threads aur libuv?"

**Candidate ne kya jawab diya:** Candidate ne single thread, blocking vs non-blocking, libuv ko C++ extension ke roop mein, aur thread pool dwara async kaam delegate karke callback se resolve hona bataya.

**Ek strong answer:**
- JavaScript tumhara code **ek thread** par chalata hai. Agar woh file ya network reply ka intezaar karta to kuch aur nahi chal sakta. **Event loop** ise solve karta hai: slow kaam (I/O) system ya **libuv** ko de diya jaata hai, tumhara code chalta rehta hai, aur kaam khatam hone par uska **callback** queue hota hai aur stack khali hone par loop ise chalata hai.
- **Loop ke phases:** timers, pending callbacks, poll (I/O), check (`setImmediate`), close callbacks. Unke beech **microtask queue** (promises, `process.nextTick`) pehle chalti hai.
- **libuv thread pool** (default 4 threads) **file system, DNS, crypto, zlib** karta hai. Network sockets OS (epoll jaise) use karte hain, pool nahi.
- **Worker threads** **CPU-heavy JavaScript** (image processing, parsing, hashing) ke liye hain jo warna loop ko block karti. Har worker ka apna loop aur memory hai, aur messages se baat karta hai.
- **Fayda:** kam threads se kai connections sambhalta hai, I/O-heavy servers ke liye ideal. **Kamzori:** ek CPU-heavy task sabko block karta hai.

**Farq / kya jodna hai:** Core idea sahi tha; loop ke phases, microtasks priority, libuv pool size (4 threads: fs, DNS, crypto) aur yeh ki worker threads CPU-heavy JS ke liye hain (I/O ke liye nahi), jodna chahiye.

### Cross Question 2: "Event loop starvation kya hai?"

**Candidate ne kya jawab diya:** Candidate ne `fs.readFileSync` ka example diya, jo synchronous blocking se event loop ko rokne ka sahi example hai.

**Ek strong answer:** Loop busy rehta hai isliye doosre callbacks intezaar karte hain. Kaaran: **synchronous CPU kaam** (bada `JSON.parse`, tight loop, regex backtracking, `fs.readFileSync`), ya **endless microtasks** (promise jo ek aur promise schedule karta rehta hai, ya recursive `process.nextTick`) jo **loop ko agle phase tak pahunchne nahi deta**. Lakshan: slow responses, timers der se fire, health checks fail. Fixes: **CPU kaam worker threads ya doosri service mein move karo**, **bade jobs ko chunks mein todo aur yield karo** (`setImmediate`), **streaming** use karo, aur **event loop lag naapo** (`perf_hooks.monitorEventLoopDelay`).

**Farq / kya jodna hai:** `readFileSync` example sahi tha; endless microtasks ka kaaran aur `setImmediate`/worker threads/event-loop-lag monitoring jaise fixes jodne chahiye.

### Cross Question 3: "Node app dheere dheere zyada memory use karti hai. Kaaran kya hain aur step by step troubleshoot kaise karte ho?"

**Candidate ne kya jawab diya:** Candidate ne closures, timers, global variables aur listeners jaise memory leak causes sahi bataye, lekin troubleshooting mein sirf Grafana/Datadog se API latency dekhna aur "AI se poochho" kaha.

**Yeh asal mein kya poochta hai:** "Kya tumhare paas asli debugging method hai?"

**Ek strong answer (steps jo zor se bol sako):**
1. **Confirm aur measure:** time ke saath **RSS aur heap used** dekho (Grafana ya platform ke metrics). Baseline par lautta **sawtooth** pattern normal garbage collection hai. **Badhta floor** leak hai. Note karo kab shuru hua (kaun sa release).
2. Staging copy mein load ke saath **reproduce** karo. Node ko `--inspect` ya `--max-old-space-size` ke saath chalao taaki jaldi fail ho.
3. **Heap snapshots lo** (Node process se attached Chrome DevTools, ya `v8.writeHeapSnapshot()`): ek baseline par, ek load ke baad, ek aur load ke baad. **Comparison view** se dekho **kaun se object types badh rahe hain**, aur **retainers** tree se dekho **unhe kaun pakde hai**.
4. Doosre tools: `clinic doctor` aur `clinic heapprofiler`, `heapdump`, allocation timeline, aur `--heap-prof`.
5. **Reference fix** karo, **regression check jodo** (soak test jo heap dekhe), aur memory growth rate par **alert jodo**.

**Aam root causes:**
- **Unbounded caches ya maps** (global object jo sirf badhta hai). Fix: max size aur TTL ke saath LRU.
- **Event listeners jo add hue aur kabhi remove nahi hue** (request handler mein `emitter.on`).
- **Timers aur intervals jo clear nahi hue**, **closures** jo bade objects capture karti hain.
- **Global variables** aur module-level arrays.
- **Unresolved promises** ya **queues jo badhti hain** kyunki consumer producer se dheema hai (backpressure nahi).
- Memory mein rakhe **Buffers** aur bade strings, **consume nahi hue streams**, **band nahi hue connections**.
- Third-party library leaks, **request-scoped data jo global mein store hua**.

**Farq / kya jodna hai:** Causes sahi the, lekin troubleshooting mein "AI se poochho" method nahi hai — heap snapshots (baseline, load, compare, retainers), `clinic` aur regression soak test bolna chahiye.

### Cross Question 4: "Bahut bade PDF ko kam memory mein process karo."

**Candidate ne kya jawab diya:** Candidate ne Node streams, uske types (readable, writable, duplex, transform) aur chunked processing batayi.

**Ek strong answer:** **streams** use karo taaki poori file kabhi hold na ho: `fs.createReadStream` se ek **parser ya transform stream** mein jo ek baar mein ek chunk ya page sambhalta hai, phir output ke liye **write stream**, `pipeline()` (errors aur cleanup sambhalta hai) aur **backpressure** (consumer dheema ho to stream source ko pause karta hai) ke saath. **Per-page memory** chhoti rakho, aur CPU-heavy parsing ko **worker thread** ya alag process mein chalao. Uploads ke liye request se storage tak bina buffering ke stream karo.

**Farq / kya jodna hai:** Streams aur chunking sahi the; `pipeline()` (error/cleanup handling) aur **backpressure** (slow consumer par pause) jodna chahiye.

### Cross Question 5: "Cluster module?"

**Candidate ne kya jawab diya:** Candidate ne maana ki production mein use nahi kiya hai, lekin cores ke across multiple processes fork karne ke roop mein sahi describe kiya.

**Ek strong answer:** Node ek thread chalata hai, isliye ek process ek CPU core use karta hai. **`cluster` module kai worker processes fork karta hai** (aksar har core ke liye ek) jo **wahi server port share karte hain**, aur primary process incoming connections ko unme baantta hai. Har worker ki **apni memory** hoti hai, isliye shared state ko Redis ya database chahiye. Containers aur Kubernetes mein log aksar `cluster` ki jagah **ek container mein ek process aur pods scale** karte hain, ya PM2 use karte hain.

**Farq / kya jodna hai:** Idea sahi tha; bas har worker ki alag memory (shared state ke liye Redis/DB) aur Kubernetes mein ek-container-ek-process pattern jodna chahiye.

### Cross Question 6: "Promise kya hai?"

**Candidate ne kya jawab diya:** Candidate ne Promise ke states (pending, fulfilled, rejected) aur callback hell solve karne ka fayda achhe se samjhaya.

**Ek strong answer:** Ek object jo **future value** ko represent karta hai, teen states ke saath: **pending**, **fulfilled**, **rejected**. Yeh **ek baar** settle hota hai. Yeh **callback hell** ko **chaining** (`.then`, `.catch`, `.finally`) aur **`async/await`** syntax se solve karta hai. Handlers **microtasks** ke roop mein chalte hain, timers se pehle. `Promise.all` (sab succeed ya ek fail), `allSettled`, `race`, `any` jaano.

**Farq / kya jodna hai:** Jawab kaafi achha tha; microtask timing aur `Promise.all` / `allSettled` / `race` variants ek line mein jodne se complete ho jaata hai.

---

## Part 3: React

| Sawal | Ek strong answer | Candidate ne kya kaha |
|---|---|---|
| **React Fiber** | React ka rendering engine (v16 se). Yeh render kaam ko **chhote units (fibers)** mein todta hai jo **pause, resume, prioritize ya abandon** ho sakte hain, taaki urgent updates (typing) bade updates se block na hon. Yeh **ek thread par cooperative scheduling** hai (concurrent features jaise transitions ka base). Har fiber component tree mein ek node hai jo state aur work info rakhta hai | Yaad nahi aaya. Reconciliation aur performance se jodne ki koshish ki. Yeh ek sentence seekho |
| **Reconciliation aur keys** | React naye virtual tree ko purane se compare karke minimum DOM updates nikaalta hai. **Keys** list items ko pehchanti hain, taaki React unhe **match, reorder aur reuse** kar sake. **Stable unique IDs** use karo, array index nahi (reorder par toot jaata hai aur input state khoti hai) | Sahi: keys diffing ke dauraan components pehchanti hain |
| **`useMemo` aur `useCallback`** | `useMemo` **computed value** ko dependencies badalne tak cache karta hai. `useCallback` **function reference** cache karta hai. Tab use karo jab value **expensive** ho ya **memoized child** (`React.memo`) ya dependency array ko di jaaye. **Har jagah mat use karo**: yeh memory kharch karte hain aur noise badhate hain | Sahi, caching idea ke saath. "Sirf jab madad kare; pehle naapo" jodo |

---

## Part 4: Python

### "Coroutine kya hai? Python mein async kaise karte ho?"

**Ek strong answer:** **Coroutine** `async def` se define function hai. Ise call karne par coroutine object milta hai. Yeh **event loop** (`asyncio`) ke andar chalta hai, aur `await` I/O ka intezaar karte hue ise pause karta hai taaki doosre coroutines chal sakein. `asyncio.gather` kai ko ek saath chalata hai. Yeh **I/O-bound** kaam mein madad karta hai, CPU-bound mein nahi (processes use karo). FastAPI `async def` endpoints support karta hai (ASGI server ke saath). Flask default mein synchronous hai, kai worker processes ke saath chalao.

Candidate ko "coroutine" word nahi pata tha, lekin bola FastAPI `async` use karta hai aur Flask zyadatar synchronous hai. Sahi, bas adhura.

---

## Part 5: AI project, LangChain aur MCP

### Cross Question 1: "Apne AI project ka architecture aur design samjhao."

**Candidate ne kya jawab diya:** Candidate ne open-source civic-info app batayi jahan CLI se har person ke liye multiple independent agents (LangChain) data collect karte hain, Pydantic se validate hokar 2 retries aur source citation ke saath store hota hai (Chroma vector DB bhi samjha hai par yahan use nahi hua).

**Ek strong answer (candidate ne jo describe kiya, structured):**
- **Goal:** official aur third-party sources se elected representatives ke baare mein public information collect karna aur citizens ke liye store karna.
- **Pipeline:** ek CLI ise shuru karta hai. Har person ke liye **kai independent sub-tasks (agents)** alag data groups (personal, education, background, assets aur aur) collect karte hain. Linear flow, branching nahi, isliye **LangChain** kaafi hai. Agar decisions aur loops aayein (condition par retry, human approval), to **LangGraph** (state graph) par jao.
- **Quality controls:** agent output ka **schema validation** (Pydantic), JSON error par **do baar retry**, **source citation**.
- **Vector store (Chroma):** collections documents plus metadata rakhte hain, **similarity (cosine)** se query hote hain. Is project mein use nahi hua, lekin samjha hai.

**Farq / kya jodna hai:** Architecture aur Pydantic validation achhe the; collection par rate limits/politeness, deduplication, source audit aur sensitive data par human review jodna chahiye.

### Cross Question 2: "MCP kaise kaam karta hai?"

**Candidate ne kya jawab diya:** Candidate ne MCP ko AI agents ke tools aur external data sources (jaise monitoring logs) ko standard tareeke se connect karne ka protocol bataya.

**Ek strong answer:** MCP ek **open standard hai taaki AI application (client) bahari server ke tools aur data use kar sake**. Server **tools** (actions), **resources** (data) aur **prompts** expose karta hai. Model tool chunta hai, client server ko call karta hai, aur result model ke context mein wapas jaata hai. Example: monitoring server model ko seedha logs aur metrics query karne deta hai, insaan ke paste karne ki jagah. Transport: local process (stdio) ya remote (HTTP).

**Farq / kya jodna hai:** Core concept sahi tha; server primitives (tools, resources, prompts) aur transports (stdio vs HTTP) ka naam lena aur sharp banata hai.

### Cross Question 3: "MCP server par guardrails kaise lagate ho?"

**Candidate ne kya jawab diya:** Candidate ne rate limiting, context size limit, API keys, usage tracking aur ek real indirect prompt injection example (public error log mein crafted instruction se AI ka code edit karna) bataya.

**Ek strong answer (layers):**
1. **Authentication aur authorization:** har user ke liye scoped tokens, **least privilege**, **default mein read-only tools**, approval ke saath alag write tools.
2. Har user aur har tool ke liye **rate limits aur quotas**, aur responses par **token ya size limits** (bade outputs truncate).
3. **Input validation:** har tool argument ke liye schemas, allow-lists (kaun se hosts, queries, tables), model se **raw command ya raw SQL nahi**.
4. Destructive ya costly actions ke liye **human confirmation**.
5. **Prompt injection ke khilaf output handling:** tool output (logs, tickets, web pages) ko **untrusted data** maano, instructions kabhi nahi. Instruction-jaisa text strip ya flag karo, log ke content ko actions trigger mat karne do.
6. Har tool call aur kisne trigger kiya uska **audit logging**, aur **monitoring aur kill switch**.
7. **Sandboxing** (network egress limits, resource limits).

**Farq / kya jodna hai:** Indirect prompt injection example bahut achha tha; default read-only tools, schema validation (raw SQL/shell nahi), destructive actions par human confirmation aur sandboxing bhi saaf jodna chahiye.

---

## Part 6: Kubernetes aur Docker

### "Deployment versus StatefulSet?"

Candidate ko nahi pata tha. **Ek strong answer:**

| | Deployment | StatefulSet |
|---|---|---|
| Pod identity | Badalne layak, random names | **Stable naam aur ordinal** (`app-0`, `app-1`) |
| Storage | Shared ya koi nahi | **Har pod ka apna persistent volume** jo uske saath chalta hai |
| Start aur stop order | Parallel, kisi bhi order mein | **Ordered** (0, phir 1, phir 2) |
| Network | Ek service ke peeche | **Har pod ka stable DNS** (headless service) |
| Kiske liye | Stateless web aur API servers, workers | Databases, Kafka, Elasticsearch, jo bhi identity ya apni disk chahe |

Part 1 se jodo: StatefulSet ke **stable ordinals** har worker ko uska **partition index** dene ka aasaan tareeka hain.

### "Docker image banane ke steps?"

**Ek strong answer:** `Dockerfile` likho: **base image** chuno (`node:20-alpine`), `WORKDIR` set karo, **pehle `package*.json` copy karo aur `npm ci` chalao** (taaki sirf code badalne par dependency layer **cached** rahe), code copy karo, build karo, **non-root user** set karo, `EXPOSE`, `CMD`. **Multi-stage build** use karo: stage ek mein compile ke liye poora toolchain, stage do mein sirf output aur production dependencies copy, taaki **final image chhoti ho aur vulnerabilities kam hon**. `.dockerignore` jodo. Phir `docker build -t name:tag .`, scan, tag, **registry mein push**. Candidate ne multi-stage builds aur image size kam karna sahi samjhaya.

---

## Role ke baare mein (interviewer ne kya kaha)

Team **telemetry (metrics, traces, logs, profiles)** sambhalti hai, use store karti hai, aur agents se **root-cause analysis dene wala AI solution** banati hai. Senior engineer team ko guide karta hai, code karta hai, aur kai tools se exposure paata hai.

---

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| Sharding ko columns se todna bataya | Sharding = rows ko key se servers mein baantna. Columns = vertical partitioning |
| Memory-leak sawal ke liye method nahi | Heap snapshots: baseline, load, compare, retainers, fix, regression test |
| React Fiber nahi pata | Ek sentence: "rendering ko chhote, pausable units mein todta hai taaki urgent updates pehle jaayein" |
| Coroutine aur Kubernetes StatefulSet nahi pata | Dono seekho. "Maine use nahi kiya, lekin aise sochta" bolo aur asli koshish do |
| Distribution sawal ka jawab dhundhla pull idea | Trade-off ke saath do ya teen options do, phir chuno |
| Debugging ke liye "AI se poochho" kaha | Pehle human method bolo, phir madadgaar ke roop mein AI |
| Docker aur Python fundamentals zang lage | Apne interview stack ke basics ka hafte mein 30 minute ka refresh |

## Common mistakes

- I/O ke liye worker threads use karna (woh CPU kaam ke liye hain).
- Request path par sync file calls ya bada JSON parsing.
- Unbounded in-memory caches.
- Event listeners aur timers jo kabhi remove nahi hue.
- Random choice aur dedup ke bina pods mein kaam baantna.
- Maan lena ki queue exactly once deliver karti hai.
- React key ke roop mein index.
- Har cheez par `useMemo`.
- Confirmation ke bina MCP server ko broad write access.
- Tool output ko instructions maan lena.

## Practice questions (jawab dhako, zor se bolo)

1. Event loop phases aur microtasks ke saath samjhao. libuv kya karta hai?
2. Worker threads versus cluster versus zyada pods?
3. Starvation kya hai? Do kaaran aur do fixes batao.
4. Node service memory leak karti hai. Apne steps aur tools batao.
5. 200 MB memory mein 2 GB file kaise process karoge?
6. Paanch pods, 1,000 device IDs, duplicates nahi, load balancer nahi. Teen designs do aur ek chuno.
7. Sharding kya hai? Vertical partitioning se kaise alag hai?
8. React Fiber kya hai? Keys kis liye hain? `useMemo` kab use karte ho?
9. MCP kya hai? MCP server ke paanch guardrails batao.
10. Deployment versus StatefulSet. Kab kaun sa chunte ho?
