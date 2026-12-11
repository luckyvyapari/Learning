# Architecture Round (Hinglish): LLM Pipelines, Python Concurrency aur 1,000-Documents-Per-Second Design: Long Guide

English version: [long](../../2026-06-19-architecture-round-llm-pipelines-python-concurrency-document-pipeline/long/2026-06-19-architecture-round-llm-pipelines-python-concurrency-document-pipeline-long.md) | Quick: [hinglish quick](../quick/2026-06-19-architecture-round-llm-pipelines-python-concurrency-document-pipeline-hinglish-quick.md)

Interview date: 2026-06-19. **Software architect / senior full-stack AI** role ke liye 45 minute ka **technical round** (ek interviewer). Topics: sentiment-analysis platform architecture, sabse mushkil production issue, LangChain vs LangGraph, hallucination aur evaluation, **Python concurrency aur GIL**, FastAPI vs Flask, **document pipeline design (1,000 uploads per second)**, database read aur write load, Kafka vs RabbitMQ, duplicates, aur atke hue multi-file upload UI ko debug karna.

Tags: python, ai-llm-agents, system-design, caching-queues-search

## Guide kaise padhein
Har section mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer**, aur **Candidate ne kya kaha / kya jodna chahiye**.

---

## Words jo chahiye

| Word | Easy matlab |
|---|---|
| **GIL** | Global interpreter lock: standard CPython mein ek samay mein sirf ek thread Python code chalata hai |
| **ASGI / WSGI** | Python web framework aur uske server ke beech async / sync interface |
| **Event queue** | Producer aur workers ke beech buffer, taaki bursts workers ko kuchal na dein |
| **DLQ** | Dead-letter queue: jahan baar baar fail hote messages rakhe jaate hain |
| **Idempotency** | Same request do baar karna ek baar karne jaisa asar rakhta hai |
| **Read replica** | Database copy jo reads serve karti hai |
| **Eventual consistency** | Replica kuch der purana data dikha sakti hai |
| **Conditional edge** | LangGraph mein, aisa link jiska agla step state padhne wala function chunta hai |
| **Presigned URL** | Temporary link jo client ko seedha object storage par upload karne deta hai |

---

## Part 1: Project aur AI sawal

### Cross Question 1: "Apne platform ki architecture samjhao."

**Candidate ne kya jawab diya:** Candidate ne bataya ki social media sources (Reddit, Twitter, BlueSky) se raw data pull hokar ML pipeline aur primary search database mein jaata hai, aur data team vs platform team (dashboards, public APIs) alag-alag kaam karte hain.

**Ek strong answer (left se right draw karo):**
1. **Sources:** social media aur news feeds.
2. **Ingestion:** workers data pull karte hain, **ML models entities aur sentiment nikalte hain**, documents **search database** (primary store) mein jaate hain.
3. **Do teams:** **data team** pipeline own karti hai. **Platform team** wo own karti hai jo users dekhte hain: dashboards (white-label wala bhi), **public APIs** aur research page (fetch hue documents, sources, sentiment, buzz ka price se correlation).
4. **Scale detail:** ek view time range ke liye 10,000 se 20,000 documents return kar sakta hai, isliye **pagination, aggregation aur caching** matter karte hain.

**Farq / kya jodna hai:** Flow saaf tha; bas har stage ke liye latency ya volume ka ek concrete number (jaise ek view mein 10k-20k docs aur pagination/caching) jodna chahiye.

### Cross Question 2: "Sabse mushkil production issue?"

**Candidate ne kya jawab diya:** Candidate ne ek cron/alerting production issue bataya jahan low-volume stocks (1 se 3 documents par 300% spike), market hours aur price API timing ki wajah se galat buy/sell signals ban rahe the.

**Yeh asal mein kya poochta hai:** "Kya tum sirf crashes nahi, correctness aur edge cases ke baare mein sochte ho?"

**Ek strong answer (edge cases ke saath ek story):** candidate ne **buy ya sell signal feature** describe kiya: serverless functions, search database, third-party price calls aur cache ke saath alag architecture. Mushkil kyun tha: **galat alert bharosa todta hai**. Edge cases jo usne bataye: **kam-volume stocks** (kal 1 document, aaj 3 matlab "300 percent upar" lekin kuch matlab nahi), isliye **minimum volume, smoothing ya statistical threshold** use karo; **market closed, half days, time ranges**; **price API timing**.

**Farq / kya jodna hai:** Edge cases (low volume, market hours) achhe bataye; bas yeh jodna baaki tha ki galat signal kaise detect kiya (backtests/audit log) aur permanent guard/monitoring kya lagaya.

### Cross Question 3: "Stock data kis tarah ka data hai? Time series?"

**Candidate ne kya jawab diya:** Candidate ne pehle poochha ki kis tarah ka data matlab, phir kaha ki yeh time-series data nahi hai balki document-based data hai jo ek-ek karke push aur fetch hota hai.

**Ek strong answer:** yahan **do tarah ka data** hai: **document data** (text events, ek-ek karke) aur **time series** (prices, har interval ke counts). Signal ko dono chahiye.

**Farq / kya jodna hai:** "Time series nahi, sirf documents hain" kehna adhoora tha; bolo ki input documents hain, lekin signal time-bucketed counts par compute hokar price time series ke saath join hota hai.

### Cross Question 4: "LangChain ya LangGraph, aur kyun?"

**Candidate ne kya jawab diya:** Candidate ne LangChain ko linear A->B->C "train" jaisa bataya aur LangGraph ko nodes/edges graph bataya; conditional edge par pehle clarity maangi, phir interviewer ke samjhane ke baad kaha ki yeh condition check karke alag path chunta hai.

**Ek strong answer:**
- **LangChain chains** zyadatar **linear pipelines** hain (prompt, model, parser). Fixed flows ke liye simple aur theek.
- **LangGraph** flow ko **shared state wale graph** ki tarah model karta hai: **nodes** (steps), **edges** (links), **conditional edges** (function state padhkar agle node ka naam return karta hai), **loops** (retry, tool ko dobara poochho) aur **checkpoints** (save aur resume, human approval).
- **LangGraph chuno** jab **branching, loops, retries, multi-agent flow ya human-in-the-loop** chahiye.

```python
def route(state):                # conditional edge
    return "summarize" if state["buzz"] > 0.3 else "skip"

graph.add_conditional_edges("analyze", route,
                            {"summarize": "summarize", "skip": END})
```

**Farq / kya jodna hai:** Branching idea sahi tha, lekin LangChain ko "train" kehna aur conditional edge ki ek-line definition ("runtime par state ke basis par agla node chunne wala edge") bina prompt ke na bol paana kamzori thi.

### Cross Question 5: "Hallucination kaise sambhalte ho?"

**Candidate ne kya jawab diya:** Candidate ne RAG, tools integration aur structured data model (Pydantic) use karne ki baat ki.

**Ek strong answer (layers):**
1. **Model ko ground karo:** sahi documents ke saath RAG, aur "sirf in sources se jawab do".
2. **Output constrain karo:** schema (**Pydantic ya JSON Schema**) aur validate. Fail par reject ya retry.
3. Facts ke liye model ki yaaddasht ki jagah **tools** (database ya price API).
4. **Citations aur checks:** jawab se passage cite karwao, phir verify karo ki quote maujood hai.
5. **Kam temperature**, "mujhe nahi pata bolo" instructions.
6. **Evaluate aur monitor** (neeche), aur high-risk output ke liye **human review**.

**Farq / kya jodna hai:** RAG, tools aur Pydantic sahi the; citations + quote verification, low temperature ("mujhe nahi pata" instruction) aur online evals jodne chahiye.

### Cross Question 6: "Apna LLM system kaise evaluate karte ho?"

**Candidate ne kya jawab diya:** Candidate ne human-in-the-loop check, benchmark setup aur eval frameworks (test cases ke saath) use karne ki baat ki.

**Ek strong answer:**
- Real inputs ka expected results ke saath **test set** banao (**golden set**), **mushkil aur edge cases** ke saath.
- **Automatic metrics** (structured fields ke liye exact match, retrieval hit rate, groundedness) plus saaf rubric ke saath **LLM judge** (human labels ke against calibrated).
- Samples ka **human review**. Prompt ya model badalne se pehle CI mein **offline evals** chalao, aur **online monitoring** (user feedback, drift, cost, latency).
- Same set par versions **compare** karo. **Regressions** track karo.

**Farq / kya jodna hai:** Human review aur benchmark sahi tha, lekin chhota tha; golden test set, automatic metrics + calibrated LLM judge, aur CI/CD regression gate jodna chahiye.

---

## Part 2: Python concurrency

### Cross Question: "Multithreading, multiprocessing, asyncio: farq kya hai? Kya Python single-threaded hai? GIL kya hai?"

**Candidate ne kya jawab diya:** Candidate ne kaha ki Python multi-threaded hai aur GIL ek lock hai jo ek samay mein ek thread chalata hai; jab interviewer ne teen baar dabaya ("to Python single-threaded hai na?") to woh dagmagaya ("main galat ho sakta hoon") aur Python 3.7 par kaam karne ki baat kahi.

**Yeh asal mein kya poochta hai:** "Kya tum samajhte ho Python threads CPU kaam ko tez kyun nahi karte, aur uski jagah kya use karna hai?"

**Ek strong answer (yahi hai jisme candidate struggle hua):**
- **Python mein asli operating-system threads hote hain.** **GIL** standard CPython mein **ek samay mein sirf ek thread ko Python bytecode chalane** deta hai. Isliye sahi bayan hai: *"Python kai threads chala sakta hai, lekin kisi bhi pal sirf ek Python code execute karta hai."* Python **"single-threaded" nahi hai**, aur CPU kaam ke liye threads **parallel nahi hain**.
- **I/O ke dauran GIL chhoot jaata hai** (network, disk, sleep) aur kai C libraries (NumPy) mein. Isliye **threads I/O-bound kaam mein madad karte hain**.

| Tool | Kaise kaam karta hai | Kis liye |
|---|---|---|
| **threading** | Kai threads, ek process, shared memory, GIL | Blocking libraries ke saath I/O-bound kaam |
| **multiprocessing** | Kai processes, apni memory aur apna GIL | **CPU-bound** kaam (parsing, OCR, math) |
| **asyncio** | Ek thread, event loop, `await` karne wale tasks | **Kai** concurrent I/O tasks (hazaaron sockets) |

- **Dhyan rakho:** asyncio ke andar CPU-heavy call **loop ko block** karta hai; use process pool mein bhejo.
- Naye Python versions GIL ke bina optional **free-threaded build** dete hain, lekin zyadatar production code abhi bhi GIL maanta hai.

**Farq / kya jodna hai:** Pressure mein dagmagana nahi chahiye tha: saaf bolo ki Python mein asli OS threads hote hain, GIL sirf ek samay mein ek thread ko Python bytecode chalane deta hai (I/O par chhoot jaata hai), isliye I/O ke liye threads/asyncio aur CPU ke liye multiprocessing use karte hain.

### Cross Question: "Flask ki jagah FastAPI kyun?"

**Candidate ne kya jawab diya:** Candidate ne bataya ki FastAPI ASGI server par chalta hai aur natively `async` I/O support karta hai, jabki Flask WSGI (sync) hai.

**Ek strong answer:** FastAPI **ASGI** par chalta hai aur **`async def`** natively support karta hai, isliye kai slow I/O calls overlap hote hain. Flask **WSGI** hai (default mein synchronous). FastAPI **Pydantic ke saath type hints, automatic docs, dependency injection** bhi bina kuch kiye deta hai. Chhote sync apps ke liye **Flask** aur high concurrency ya heavy validation wale APIs ke liye **FastAPI** chuno.

**Farq / kya jodna hai:** ASGI vs WSGI sahi tha; Pydantic type hints, auto docs aur dependency injection bhi jodne chahiye.

---

## Part 3: System design: 1,000 documents per second

> Har second hazaar requests, har ek mein documents. Background mein process karo (OCR waghera), **Postgres** mein save karo. Back end FastAPI, front end React. Workflow aur components batao.

### Ek strong design

```
Client/automation -> API (FastAPI)
   -> raw file to object storage (S3), via presigned URL
   -> metadata row in Postgres (status = pending, file URL, idempotency key)
   -> event to Kafka (document id, file URL)
Kafka -> worker pool (OCR, parse) -> results to Postgres -> status = done
          \-> failures retried, then to a DLQ
Client reads status: cache, then read replica
```

Steps aur wajahen:
1. **Request ke andar process mat karo.** Accept karo, store karo, enqueue karo, **`202` aur document ID** return karo.
2. **Files object storage mein jaati hain**, database mein nahi. **Presigned URLs** clients ko seedha storage par upload karne dete hain, isliye API bottleneck nahi banta.
3. **Metadata aur status Postgres mein**, publish karne se **pehle** likho (ya **outbox** table use karo taaki database write aur message kabhi out of step na hon).
4. **Queue:** **high throughput, replay, kai consumers** ke liye Kafka. Document ID ya tenant se partition.
5. **Workers:** stateless, **queue lag se scale**. CPU-heavy OCR ke liye worker ke andar **multiprocessing**.
6. **Back pressure:** in-flight kaam limit karo, senders ko rate limit karo, partitions size karo.
7. Document ID se **status API aur UI polling** (ya server push).

Candidate ne core sahi pakda: object storage plus metadata, queue, producer aur consumers, workers, Postgres, presigned links sirf share karne par.

### Cross Question: "Ek table par heavy writes aur reads: locking aur latency?"

**Candidate ne kya jawab diya:** Candidate ne read replicas, critical reads ke liye primary DB, eventual consistency aur caching se jawab diya (lekin interviewer ke "poori table lock hoti hai" claim ko correct nahi kiya).

**Ek strong answer:**
- Postgres **MVCC** use karta hai: normal row updates ke liye **readers writers ko block nahi karte aur writers readers ko block nahi karte**. Interviewer ki "har transaction par poori table lock hoti hai" wali tasveer **Postgres ka tareeka nahi hai**; row locks sirf **usi row** ke doosre writers ko block karte hain. Yeh vinamrata se bolo, phir bhi load address karo.
- Asli limits: **ek primary par write throughput, index maintenance cost, hot rows, connection counts, vacuum**.
- Fixes: **batch inserts**, kam indexes, table ko **partition** karo (time ya tenant se), **connection pooling** (PgBouncer), **status ko hot rows se hatao** ya append-only events table mein, reads ke liye **read replicas**.
- **Replica trade-off:** **replication lag purane reads deta hai** (eventual consistency). **Read-your-own-write** aur critical reads primary par bhejo, dashboards replicas ya **cache** se serve karo.

**Farq / kya jodna hai:** Replicas aur caching sahi tha; Postgres mein **MVCC** samjhana chahiye tha (readers aur writers ek-doosre ko block nahi karte, poori table lock nahi hoti) aur partitioning + connection pooling jodna chahiye tha.

### Cross Question: "Kafka ya RabbitMQ?"

**Candidate ne kya jawab diya:** Candidate ne kaha ki high throughput aur streaming ke liye Kafka aur task routing ke liye RabbitMQ use hota hai (saath mein "low operational intensity" jaisa andaza lagaya).

| | Kafka | RabbitMQ |
|---|---|---|
| Model | Distributed **log**, consumers offsets track karte hain | **Broker** messages ko queues mein push karta hai |
| Strength | Bahut high throughput, **replay**, kai independent consumers, har partition mein ordering | **Routing** (exchanges), per-message acknowledgement, priorities, simple task queues |
| Kis liye | Event streams, pipelines, analytics | Background tasks, request routing, moderate volume |

**Farq / kya jodna hai:** Core difference sahi tha; "low operational intensity" jaisa andaza hatakar Kafka ke **replay aur partition ordering** aur RabbitMQ ke **routing exchanges aur per-message acks** par focus karo.

### Cross Question: "Agar Kafka use karte ho to kya status phir bhi database mein store karte ho?"

**Candidate ne kya jawab diya:** Candidate ne kaha ki failure par message DLQ mein jaata hai aur process successful hone par database mein status update karte hain.

**Ek strong answer:** **Kafka transport aur log hai, status database nahi.** Tum jaan sakte ho "message maujood hai" lekin user query ke liye "yeh document pending hai ya failed" nahi. **Status database mein** rakho (document ID se queryable) aur Kafka kaam deliver karne ke liye. Retries ke baad fail hone wale messages ke liye **DLQ** (ek topic) use karo, aur status ko wajah ke saath `failed` karo.

**Farq / kya jodna hai:** Sahi direction thi; bas aur strongly bolo ki Kafka queryable status store nahi hai, isliye pending/failed/done status DB mein hi rehta hai aur consumers idempotently update karte hain.

### Cross Question: "Wahi document do baar process hone se kaise bachate ho?"

**Candidate ne kya jawab diya:** Candidate ne payment-style idempotency key aur file hash ka example diya taaki worker ek hi document ko dobara pick/process na kare.

**Ek strong answer:** **Idempotency.** Kafka **at-least-once** deta hai, isliye duplicates hote hain. **Unique constraint** ke saath **idempotency key** (document ID ya **content hash**) use karo. Worker `INSERT ... ON CONFLICT DO NOTHING` karta hai, ya status `done` check karke skip karta hai, aur results ko **upsert** se likhta hai.

**Farq / kya jodna hai:** Jawab bilkul sahi tha; bas `INSERT ... ON CONFLICT` / unique constraint aur upsert mechanism ka naam jodna aur solid banata.

---

## Part 4: Front-end debugging

### Cross Question: "Multi-file upload: progress bars atke, page freeze, reload se theek. Debug karo."

**Candidate ne kya jawab diya:** Candidate ne DevTools aur console mein unnecessary re-renders check karne se shuru kiya, aur phir `React.memo`, `useMemo` aur `useCallback` samjhaye.

**Ek strong answer (ek method):**
1. Kai bade files ke saath **reproduce** karo. **DevTools** dekho: **Network** (requests pending, failed, throttled hain? browsers har host par lagbhag chhe connections limit karte hain), **Performance** (lambe tasks main thread block karte hain), **Console** (errors, unhandled promise rejections).
2. **Sambhavit wajahen:** **har progress event par state update** jisse hazaaron re-renders (poori list re-render); **poore files ko memory mein padhna** (`FileReader`, base64) jo main thread freeze karta hai; **bahut zyada parallel uploads**; **timeout, retry ya abort nahi**, isliye ek atki request queue block karti hai; **unmount ke baad state update**; **missing `await` ya nigla hua error jo "pending" state hamesha rakhta hai**.
3. **Fixes:** **progress updates throttle** karo, stable keys ke saath list items `memo` karo, **`fetch` ya XHR streaming se upload** (base64 nahi), **concurrency 3 tak limit**, **backoff ke saath retries aur timeouts** jodo, **chunked ya resumable uploads**, **har file ka error aur retry** dikhao.

**Farq / kya jodna hai:** DevTools aur memo tools sahi the, lekin uploads freeze hone mein **network tab (pending/throttled connections), memory (`FileReader`/base64 se main thread block), concurrency limit (3 parallel uploads), aur progress throttling** pehle check aur mention karne chahiye the.

---

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| "Python multi-threaded hai" vs "GIL, to single" | Bolo: asli threads, ek samay mein ek Python chalata hai, I/O ke liye great, CPU ke liye processes |
| Conditional edge undefined | Ek line: "destination run time par state se chuni jaati hai" |
| Table-locking galatfehmi sudhari nahi | MVCC samjhao, phir asli limits baat karo |
| Signal story mein cause, fix, prevention nahi | Detection, guard aur monitoring jodo |
| Hallucination aur evaluation jawab chhote | Layered lists aur golden set use karo |
| Upload debug mein pehle re-renders ka andaza | Pehle network, memory aur concurrency check karo |

## Common mistakes

- Request ke andar OCR karna.
- Files database mein store karna.
- Database row ke maujood hone se pehle message publish karna (ya ulta) bina outbox ke.
- Exactly-once delivery maan lena.
- CPU kaam ke liye threads use karna.
- CPU code se asyncio loop block karna.
- Queue ko status store maanna.
- DLQ nahi aur retry limit nahi.

## Practice questions (jawab dhako, zor se bolo)

1. Source se user tak apna platform numbers ke saath draw karo.
2. Ek production issue batao: cause, fix, prevention.
3. LangChain vs LangGraph: kab kaun sa, aur conditional edge kya hai?
4. Hallucination control ki paanch layers.
5. Prompt change ship karne se pehle LLM pipeline kaise evaluate karte ho?
6. Threads vs processes vs asyncio, aur GIL kya karta hai.
7. 1,000 documents per second ke liye pipeline design karo.
8. Kafka vs RabbitMQ: is case ke liye chuno.
9. Duplicate processing kaise rokte ho?
10. Page freeze karne wala multi-file upload debug karo.
