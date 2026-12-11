# Architecture Round (Hinglish): LLM Pipelines, Python Concurrency aur 1,000-Documents-Per-Second Design: Quick Guide

Interview date: 2026-06-19. Tez revision. Poori explanation: [hinglish long](../long/2026-06-19-architecture-round-llm-pipelines-python-concurrency-document-pipeline-hinglish-long.md) | English: [quick](../../2026-06-19-architecture-round-llm-pipelines-python-concurrency-document-pipeline/quick/2026-06-19-architecture-round-llm-pipelines-python-concurrency-document-pipeline-quick.md)

Tags: python, ai-llm-agents, system-design, caching-queues-search

## Main question
**Har second 1,000 document uploads** ke liye pipeline design karo (React, FastAPI, background processing, Postgres). Plus LangGraph, hallucination, evaluation, GIL, Kafka vs RabbitMQ, duplicates.

**Ek line mein jawab:** **accept karo, object storage mein rakho, status likho, enqueue karo, `202` return karo**; workers ko queue lag se scale karo; status Postgres mein rakho; har step **idempotent** banao; failures ke liye **DLQ**.

## Design chhote mein
- S3 par presigned upload. Metadata aur status Postgres mein (zaroorat par outbox).
- Kafka, partitioned. Stateless workers (OCR jaise CPU ke liye processes).
- Retries, phir DLQ. Cache aur replicas ke saath status API.

## Cross questions, point to point

| # | Sawal | Chhota jawab |
|---|---|---|
| 1 | Sabse mushkil production issue? | Galat alerts bharosa todte hain. Kam-volume spikes, market hours. Cause, fix, prevention |
| 2 | LangChain vs LangGraph? | Linear chain vs state, branches, loops, checkpoints wala graph |
| 3 | Conditional edge? | Aisa edge jiska agla node run time par state se chuna jaata hai |
| 4 | Hallucination? | Ground (RAG), schema validate, tools, citations, kam temperature, evals, human review |
| 5 | LLM system evaluate? | Golden set, metrics plus LLM judge, human sample, CI gate, online monitoring |
| 6 | Threads, processes, asyncio? | Threads: I/O, ek samay mein ek Python chalata hai. Processes: CPU. asyncio: ek thread mein kai I/O tasks |
| 7 | GIL? | Ek samay mein ek thread Python bytecode chalata hai. I/O par chhoot jaata hai. Python single-threaded nahi |
| 8 | FastAPI vs Flask? | ASGI aur async native, Pydantic, auto docs. Flask WSGI sync |
| 9 | Ek table par reads aur writes? | MVCC: readers writers ko block nahi karte. Asli limits: write rate, indexes, hot rows. Batch, partition, replicas, cache |
| 10 | Replica ka nuksan? | Lag purane reads deta hai. Critical aur own-write reads primary par |
| 11 | Kafka vs RabbitMQ? | Kafka: log, throughput, replay, ordering. RabbitMQ: routing, task queues, acks |
| 12 | Kafka ke saath DB mein status? | Haan. Kafka transport hai, DB batata hai "mera document kahan hai" |
| 13 | Duplicates? | At-least-once delivery. Idempotency key ya hash, unique constraint, upsert |
| 14 | Upload UI atka? | DevTools: network, memory, long tasks. Progress throttle, concurrency limit, retries, chunked upload |

## Kya galat gaya
- GIL jawab dagmagaya ("Python multi-threaded hai" phir "galat ho sakta hoon").
- Conditional edge define nahi kar paya.
- Table-lock idea sudhari nahi.
- Sirf Python 3.7 use kiya.

## 10 second mein words
- **Idempotent:** do baar barabar ek baar.
- **DLQ:** fail hote messages ki parking.
- **MVCC:** readers aur writers ek-doosre ko block nahi karte.
- **Presigned URL:** seedha upload link.
- **Back pressure:** bhar jaane par senders ko slow karo.

## Zor se bolne ke rules
1. Request ke andar kabhi process mat karo.
2. I/O ke liye threads, CPU ke liye processes.
3. Har consumer par idempotency.
4. Status database mein rehta hai.
5. Har prompt change se pehle evals.
6. Re-renders se pehle network aur memory check.

## Mistakes jo avoid karni hain
- Database mein files.
- Exactly-once maan lena.
- Event loop mein CPU kaam.
- Retry limit ya DLQ nahi.
- Queue ko status store banana.


## Candidate ne kya kaha (call se) aur farq
| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| 1. Sabse mushkil production issue? | Low-volume stocks par 300% spike, market hours aur price API timing | Detection (backtests/audit log) aur permanent guard/monitoring jodo |
| 2. LangChain vs LangGraph? | LangChain ko linear "train" aur LangGraph ko graph bataya | Clear aur concise architecture terms use karo ("train" nahi) |
| 3. Conditional edge? | Shuru mein definition nahi de paya, hint ke baad condition routing bataya | Ek line yaad rakho: runtime par state se agla node chunne wala edge |
| 4. Hallucination? | RAG, tools aur structured data model (Pydantic) bataye | Citations + quote check, low temperature aur human review jodo |
| 5. LLM system evaluate? | Human-in-the-loop check, benchmark setup aur eval frameworks | Golden test set, automatic metrics + calibrated LLM judge aur CI gate jodo |
| 6. Threads, processes, asyncio? | Threads aur processes samjhaye par GIL ke pressure mein dagmagaya | I/O ke liye threads/asyncio, CPU ke liye processes saaf bolo |
| 7. GIL? | Python multi-threaded hai kaha, phir "galat ho sakta hoon" aur Python 3.7 bola | Asli OS threads hain par ek samay mein ek Python bytecode; I/O par release |
| 8. FastAPI vs Flask? | FastAPI ASGI aur native async hai, Flask WSGI sync hai | Pydantic validation, auto docs aur dependency injection jodo |
| 9. Ek table par reads aur writes? | Replicas, critical reads primary par, eventual consistency aur cache | Postgres MVCC (table lock nahi hota), partitioning aur pooling jodo |
| 10. Replica ka nuksan? | Eventual consistency aur critical reads primary par bhejna bataya | Replication lag ki wajah se stale reads ka exact trade-off sahi raha |
| 11. Kafka vs RabbitMQ? | Streaming/throughput ke liye Kafka aur task routing ke liye RabbitMQ | "Low operational intensity" hatao; replay aur partition ordering bolo |
| 12. Kafka ke saath DB mein status? | Failure par DLQ aur success par DB update karne ki baat ki | Saaf bolo Kafka queryable status store nahi hai; status table DB mein |
| 13. Duplicates? | Payment-style idempotency key aur file hash bataya | Bilkul sahi; DB unique constraint (`ON CONFLICT`) aur upsert jodo |
| 14. Upload UI atka? | DevTools, console, unnecessary re-renders aur memo tools par focus kiya | Network throttling, `FileReader` memory block aur concurrency limit jodo |
