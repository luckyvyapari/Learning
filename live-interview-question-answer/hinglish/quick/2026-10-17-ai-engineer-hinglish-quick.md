# Full Stack / AI Engineering Interview (Hinglish): Quick Guide

Poori explanation: [hinglish long](../long/2026-10-17-ai-engineer-hinglish-long.md) | English: [quick](../../2026-10-17-ai-engineer/quick/2026-10-17-ai-engineer-quick.md)

Tags: ai-llm-agents, caching-queues-search, databases-sql

## Main question
Apni multi-agent document pipeline samjhao aur uske aas-paas ke AI basics: chunking, retrieval, embeddings, search, cache, evals, agents, enterprise security.

## Pipeline ek line mein
Lambda {stock, dates} nikalta hai, Redis cache check, Elasticsearch fetch, filter agent, parallel summarizers (har ek 10 docs), validator, scoring agent, S3 + cache mein save.

```
question -> extract -> cache? -> Elasticsearch -> filter -> summarize (parallel)
         -> validate -> score (threshold) -> S3 + Redis -> answer
```
Rule: LLM sirf wahan jahan language understanding chahiye. Fetch plain code hai.

## RAG basics
- **Chunking:** 300 se 800 tokens, 10 se 20% overlap, sentence boundaries par split.
- **Embedding:** text se vector. Milta julta matlab = paas ke vectors.
- **Search:** cosine similarity, HNSW index.
- **Store:** pgvector, Pinecone, Chroma, Weaviate, Elasticsearch dense_vector.
- **Embedding model** = numbers (sasta). **GPT model** = text (mehnga).
- **Embed kyun:** matlab se search, exact words se nahi.

## Elasticsearch
- Text ranking: **BM25**.
- Exact conditions ke liye `filter` (cached, score nahi).
- DB ke andar averages aur counts ke liye **Aggregations**.
- Hybrid = BM25 + vector.

## Ingestion
Data team ingest karti hai (APIs, Kafka ya Airflow), normalize, Elasticsearch mein index. App padhti hai. Scraping nahi.

## Speed-up 1.5s se 0.5s
1. Bahut queries ki jagah ek aggregation query.
2. Ek call mein 70 stocks batch.
3. Maths Elasticsearch mein.
4. Redis cache.
5. Independent calls parallel.
Hamesha bolo kaise naapa (p50, p95).

## Cache cold start
TTL se pehle cron se pre-warm, stale-while-revalidate, single-flight lock, TTL jitter.

## SQL par RAG ("2 saal ka revenue")
1. Relevant schema + examples do.
2. LLM SQL likhta hai.
3. Validate: sirf SELECT, tables aur columns maujood, EXPLAIN, LIMIT, timeout.
4. **Read-only** DB user se chalao.
5. Rows se jawab do. LLM sirf format karta hai.
6. Error par ek retry, warna "could not answer".
Numbers DB se, model ki memory se nahi.

## Evals
- Golden set (100+).
- SQL: execution accuracy. Summary: faithfulness + coverage. Retrieval: recall@k.
- LLM-as-judge + human sample.
- CI mein chalao, score girne par release roko.
- Jo hai usi ke baare mein honest raho.

## Agent harness
LLM ke aas-paas sab kuch: loop, tool calling, memory, state, retries, guardrails, logging.

## Agentic platform
Agent = instructions + tools + model + memory. Planner agent chunta hai. Checkpoints ke saath shared state. Guardrails, human approval, limits, tracing.

## Enterprise security
- Pehle data classify karo.
- Tenant isolation wala SaaS, VPC, ya on-premise.
- Private model endpoints (data par training nahi) ya self-hosted.
- Row-level security, per-tenant indexes.
- Personal data mask karo.
- RBAC, SSO, audit logs.
- GDPR, SOC 2, HIPAA, data residency.
- Transit aur rest mein encrypt.

## Mistakes jo avoid karni hain
- "Algorithm ka pakka nahi pata" (BM25, cosine, HNSW bolo).
- Aise tools ya evals ka claim jo banaye nahi.
- SQL ki jagah model se numbers banwana.

## Candidate ne kya kaha (call se) aur farq

| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| CQ 1 | Intro: senior full-stack engineer, teen saal sentiment-analysis platform par, React, Node, Next, Python (Django, Flask, FastAPI), LangChain, LangGraph aur ChromaDB, kai databases aur AWS aur GCP, founding engineer, teen engineers lead karta hai. Company ke baare mein bola ki unka AI enterprise platform hai jo "reusable libraries" se development tez karta hai, lekin "reusable libraries" kya hain ye nahi bata paya (ek article se padha tha). | Company ke baare mein ek article ki line dohrana kaafi nahi. 15 minute research karo: kya banate hain, forward deployed engineer ka kaam kya hai (client ke saath baithkar solution banana), aur ek smart sawal taiyaar rakho. |
| CQ 2 | Problem: stock research mein 15 se 20 minute lagte hain, isliye 2 se 3 minute ka summarizer. BullMQ queue, phir teen hisse: filtering (data quality, jaise news ko priority aur Reddit ko kam), summarization (har worker 10 documents, 1000 docs par 100 workers), aur scoring (social buzz aur sentiment data se). Citations ke saath, score threshold se kam ho to loop mein naye documents, phir report email. Run mein 1 se 5 minute. | Pipeline achhi samjhayi. Jodo: **kyun ye design** (pehle chhota version kyun nahi chala), failure par kya hota hai, aur final result ka ek number (20 minute se kitna). |
| CQ 3 | Usne kaha ki abhi ChromaDB zyada use nahi karte, agentic flow aur Redis semantic caching hai; same stock aur time frame ke reports S3 mein store karke wahi se serve karte hain. Chunking: documents independent hain, long-form nahi, isliye tukdon mein baant kar validation agent mein jodte hain. Vector search algorithm nahi bataya. | Interviewer ne **algorithm** poochha (embedding, similarity, chunk size). Candidate ne kaha ki use nahi karte. Seedha bolo "hum abhi ye nahi karte", phir batao tum kaise karoge (chunk size, overlap, cosine similarity, top-k). |
| CQ 4 | Usne kaha scrape nahi karte; data platform team Elasticsearch mein sab ingest karti hai (social media aur news). Pehle sawal samajhne mein thoda ghuma. | Saaf bolo: "Data team ingest karti hai; mera hissa query aur summarization hai." Phir ye jodo ki ingestion kaise hota hai (queue, schedule) ek line mein. |
| CQ 5 | User ke sawal se teen cheezein nikalte hain: stock, start date, end date. Lambda function Redis mein check karta hai ki report bani hai ya nahi; nahi bani to Elasticsearch par aggregation pipeline chalate hain. | Flow sahi tha. Jodo kaise stock aur dates question se nikalte ho (parsing ya LLM), aur cache key kaisi banti hai. |
| CQ 6 | Interviewer ne query likhne ko kaha. Candidate ne kaha ki wo "algorithm" ke baare mein pakka nahi, aggregation pipeline use karta hai, aur averaging runtime par ho sakti hai lekin yahan zaroorat nahi padi. Query likh kar nahi dikhayi. | **Ek chhoti sample query** likh sakne ki taiyari rakho (filter by stock aur date range, group by day, average). Aggregation pipeline ka naam lena kaafi nahi. |
| CQ 7 | Usne kaha embedding model data ke embeddings banata hai, GPT jaise generative models jawab banate hain. Detail mein "pakka nahi" kaha. | Ek line aur jodo: embedding model text ko numbers (vector) mein badalta hai taaki similar cheezein paas aayein, generative model next-token se text likhta hai. Dono alag kaam, alag cost. |
| CQ 8 | Usne kaha embedding ek data structure jaisa hai jo ChromaDB ya kisi vector database mein jaata hai. | Kyun embed karte hain: **meaning se dhundhne ke liye** (keyword nahi). Kahan: vector database (ya pgvector, Elasticsearch dense vectors). Ye "kyun" wali line jodo. |
| CQ 9 | Harness ka matlab usne guess kiya: LangChain jaisa in-house system jo agentic system ke aas paas sab control karta hai. | Guess sahi disha mein tha lekin pakka nahi. Saaf bolo: **harness = model ke aas paas ka code**: tools, loop, memory, guardrails, aur uska control. Phir ek example do. |
| CQ 10 | Usne kaha response time 1.5 se 0.5 second kai phases mein kiya: Elasticsearch ke multiple calls ke saath built-in functions se averaging, 70 stocks ko 30-30 ke pages ki jagah ek saath fetch karna, aur Redis mein alert responses ka 15 minute TTL cache. | Jawab achha tha. Jodo: **pehle kya naapa** (kahan samay ja raha tha) aur har phase se kitna bacha. |
| CQ 11 | Cold start ke liye: har 15 minute par cron job cache ko pehle se bhar deta hai, isliye invalidation aur cold start dono theek. Agar ye na hota to Lambda ke baare mein sochna padta. | Achha jawab. Jodo ki cron fail ho to kya hota hai (purana data kitni der tak dikhe, alert). |
| CQ 12 | Usne kaha RAG pipeline use nahi kiya, lekin design: data dictionary (tables, columns, foreign keys) ke embeddings vector DB mein, question par sirf relevant tables nikalo, LangGraph mein SQL generation node, validation node (SQL documentation ki doosri RAG ke saath), guardrails (drop ya delete rok), execution node. Evals golden set se, observability (OTel ya Signoz), aur errors store karna jo forward deployed engineer dekh sake. | Design bahut achha aur structured tha. Jodo: read-only DB user, query timeout, row limit, aur galat SQL par retry se pehle error model ko dikhana. |
| CQ 13 | Usne kaha chhote level par evals kiye hain: golden set (input aur output), har LLM ke outputs ko khud evaluate karwana. Frameworks aur eval ke types (kaun se evals hote hain) yaad nahi aaye. | **Evals ke types** yaad rakho: exact match, LLM-as-judge, human review, regression set. Aur metric kya hoga (SQL accuracy, result match). |
| CQ 14 | Ye sawal candidate ne interviewer se poocha. Interviewer ne bataya ki unka platform agents banane ke liye hai, aur harness generic hai, client jo use karte hain wahi use kar sakte hain. | Achha sawal poochha. Taiyaar raho ki wahi sawal tumse bhi poocha ja sakta hai: apna agent flow ek minute mein samjhao. |
| CQ 15 | Candidate ne poochha (interviewer se): bade enterprises mein compliance, data isolation aur security kaise sambhalte hain. Jawab mila: client ke saath compliance samjho, shuru mein data OpenAI ya Anthropic ko nahi ja sakta tha, ab partnerships ke saath cloud par hota hai. | Achha sawal. Jab tumse poocha jaye: data isolation (tenant ID, alag schema), secrets, audit logs, PII masking, aur model provider ka no-training agreement. |

Candidate ne baad mein khud kaha ki eval system, agentic harness, RAG pipeline aur ChromaDB analysis par taiyari kam thi. Data ingestion uski team ka kaam nahi tha isliye woh sawal mushkil laga.
