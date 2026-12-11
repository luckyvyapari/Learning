# Full Stack / AI Engineering Interview (Hinglish): Long Guide

English version: [long](../../2026-10-17-ai-engineer/long/2026-10-17-ai-engineer-long.md) | Quick: [hinglish quick](../quick/2026-10-17-ai-engineer-hinglish-quick.md)

Tags: ai-llm-agents, caching-queues-search, databases-sql

## Main Question

> **Jo multi-agent document pipeline tumne banayi use samjhao, aur dikhao ki tum uske aas-paas ke AI building blocks samajhte ho: chunking, retrieval, embeddings, search, caching, evaluation, agent platforms aur enterprise security.**

**Matlab (easy):** Tumne ek AI feature banaya jo bahut saare documents padhta hai aur summary likhta hai. Interviewer poochta rehta hai "har hissa exactly kaise kaam karta hai?" aur "agar data SQL database mein ho to?" Woh sunna chahte hain ki tum basics (embeddings, RAG, evals) jaante ho, sirf use kiye hue tools nahi.

**Short answer (story jo batani hai):**
"User ek date range ke liye ek stock ki summary maangta hai. Ek Lambda function stock aur dates nikalta hai, Redis mein pehle se report hai ya nahi dekhta hai, aur agar nahi to Elasticsearch se documents kheenchta hai. Phir agents kharab documents filter karte hain, parallel batches mein summarize karte hain, har claim validate karte hain, aur result score karte hain. Achhi summaries cache hoti hain aur S3 mein store."

```
User question
   -> Lambda: extract {stock, start date, end date}
   -> Redis: report already exists?  yes -> return it
   -> no: Elasticsearch aggregation (raw data)
   -> Agent 1: drop low-quality documents
   -> Agent 2: summarize in parallel (10 docs per worker)
   -> Agent 3: validator checks each claim against sources
   -> Agent 4: scoring agent, keep points above threshold
   -> save report to S3 + cache in Redis -> return
```

---

## Cross Questions

### Cross Question 1: Intro, aur "hamari company ke baare mein kya jaante ho?"

**Matlab:** Kya tum interview se pehle research karte ho, aur company ko apne words mein samjha sakte ho?

**Answer (easy):** Ek sentence mein bolo company kya karti hai, phir apne experience se jodo.

**Answer (technical):** "Meri research ke hisaab se, aap ek AI platform banate ho jo enterprises ko reusable components aur agents se tezi se build karne mein madad karta hai. Yeh mere background se match karta hai: maine agent pipeline banayi aur mujhe reliability aur reuse ki parwah hai." Agar koi word saaf nahi (interviewer ne poocha "reusable libraries se kya matlab?"), to seedha jawab do: "ready-made building blocks ki libraries jo teams reuse kar sakein."

---

### Cross Question 2: "Apni multi-agent document pipeline detail mein batao."

**Matlab:** Flow ko agent ke hisaab se chalo, aur batao har ek kyun hai.

**Answer (easy):** Ise assembly line ki tarah batao: har agent ek kaam karta hai aur aage deta hai.

**Answer (technical):**

| Step | Kya karta hai | Kyun |
|---|---|---|
| Filter agent | Low-quality documents hatata hai (data quality score) | Kharab input se kharab summaries |
| Fetch step (LLM nahi) | Elasticsearch se raw data kheenchta hai | Normal query LLM se sasti aur tez hai |
| Summarizer workers | Har ek ~10 documents leta hai. 100 workers 1,000 documents parallel sambhalte hain | Speed |
| Validator agent | Har statement ko source se check karta hai | Hallucinations rokta hai |
| Scoring agent | Summary ko recent data (30 ya 60 din) se score karta hai | Tay karta hai report mein kya jaayega |

Bolne wali key idea: **LLM sirf wahi use karo jahan language understanding chahiye**. Fetch step plain code hai.

---

### Cross Question 3: "Data ko chunk kaise karte ho aur vector search kaise? Kaun sa algorithm?"

**Matlab:** Basic RAG knowledge. Chunking = documents ko tukdon mein katna. Vector search = matlab se tukde dhoondhna.

**Answer (easy):** Lambe text ko chhote tukdon mein kato, har tukde ko numbers mein badlo, aur baad mein sawal ke matlab ke sabse kareeb wale tukde dhoondho.

**Answer (technical):**
- **Chunking:** documents ko lagbhag 300 se 800 tokens ke chunks mein baanto, 10 se 20% overlap ke saath, behtar hai paragraph ya sentence boundaries par.
- **Embedding:** har chunk embedding model se guzarta hai aur vector (numbers ki list, jaise 1,536) ban jaata hai.
- **Store:** vectors vector database mein rakho (pgvector, Pinecone, Chroma, Weaviate).
- **Search:** sawal ko embed karo, **cosine similarity** se nearest vectors dhoondho, speed ke liye **HNSW** jaisa approximate index use karke.
- **Honest note jo bol sakte ho:** "Meri pipeline mein documents chhote aur independent hain (news, posts), isliye heavy chunking nahi chahiye. Hum filters aur aggregation, plus Redis mein semantic cache use karte hain. Jahan sawal open-ended hon wahan vector search jodunga."

```python
# chunking sketch
def chunk(text, size=500, overlap=80):
    words, out, i = text.split(), [], 0
    while i < len(words):
        out.append(" ".join(words[i:i+size]))
        i += size - overlap
    return out
```

---

### Cross Question 4: "Kya tum data scrape karte ho? Data system mein kaise aata hai?"

**Matlab:** Data kahan se aata hai?

**Answer (easy):** Ek alag team use collect karti hai. Hum apne search database se padhte hain.

**Answer (technical):** Data **data platform team** pipelines ke through ingest karti hai (news aur social sources ke liye APIs, scheduled jobs ya Kafka ya Airflow jaise streams), clean aur normalize karti hai, phir **Elasticsearch** mein index karti hai. Application Elasticsearch se padhti hai. Scrape nahi karti. Batao kaun kya own karta hai: ingestion = data team, query aur summary = tumhari team.

---

### Cross Question 5: "User poochhe to relevant data kaise dhoondhte ho?"

**Matlab:** Sawal se sahi documents tak ka raasta.

**Answer (easy):** Zaroori words (stock, dates) nikalo, dekho jawab pehle se saved hai ya nahi, aur nahi to search karo.

**Answer (technical):**
1. **Query samjho:** `stock`, `start_date`, `end_date` nikalo (rules, NER, ya chhota LLM call).
2. **Cache check:** key = `report:{stock}:{start}:{end}`. Mile to return.
3. **Fetch:** filters (stock, date range) aur aggregations ke saath Elasticsearch query.
4. **Process aur summarize**, phir result store karo.

---

### Cross Question 6: "Elasticsearch kaise use hota hai? Agar main query likhne bolun to kya likhoge?"

**Matlab:** Kya tum sach mein Elasticsearch jaante ho, aur ranking algorithm kya hai?

**Answer (easy):** Elasticsearch words se documents dhoondhta hai, rank karta hai, aur totals aur averages bhi nikaal sakta hai.

**Answer (technical):**
- **Ranking:** full-text search default mein **BM25** use karta hai (word-frequency score).
- **Filters** (stock, date) score ko affect nahi karte aur cache hote hain, isliye `filter` mein rakho.
- **Aggregations** averages, counts aur buckets database ke andar nikalte hain, isliye sab kuch code mein nahi kheenchna padta.
- **Hybrid search:** zaroorat par BM25 (exact words) ko vector search (matlab) ke saath milao.

```json
GET /news/_search
{
  "size": 0,
  "query": {
    "bool": {
      "filter": [
        { "term":  { "ticker": "AAPL" } },
        { "range": { "published_at": { "gte": "2026-10-01", "lte": "2026-10-31" } } }
      ]
    }
  },
  "aggs": {
    "avg_sentiment": { "avg": { "field": "sentiment" } },
    "per_day": {
      "date_histogram": { "field": "published_at", "calendar_interval": "day" },
      "aggs": { "buzz": { "sum": { "field": "mentions" } } }
    }
  }
}
```

Agar us pal algorithm yaad na aaye to "I am not sure" ki jagah bolo "text relevance ke liye BM25, exact conditions ke liye filters, numbers ke liye aggregations".

---

### Cross Question 7: "Embedding model aur GPT model mein kya fark hai?"

**Matlab:** Basic AI vocabulary check.

**Answer (easy):** GPT model text likhta hai. Embedding model text ko numbers mein badalta hai jo uska matlab pakadte hain.

**Answer (technical):**
- **Generative model (GPT):** agla token predict karta hai, text banata hai. Output words hai.
- **Embedding model:** text ko fixed-size vector mein map karta hai. Milte julte matlab ke vectors paas hote hain. Output numbers hai.
- **RAG mein saath mein:** embedding model sahi text dhoondhta hai, generative model use use karke jawab likhta hai.
- Embeddings generation se bahut sasti aur tez hain.

---

### Cross Question 8: "Data ko embed kyun karte hain, aur kahan rakhte hain?"

**Matlab:** Sirf keyword search kyun nahi?

**Answer (easy):** Keyword search synonyms miss karta hai. "Car" aur "automobile" mein koi akshar common nahi, lekin unke vectors paas hain.

**Answer (technical):** Hum embed karte hain taaki **matlab** se search kar sakein distance (cosine similarity) ke zariye. Vectors ko **vector database** ya maujooda database ke vector column mein rakhte hain (Postgres ke liye pgvector, Elasticsearch ka dense_vector, ya Pinecone/Chroma/Weaviate), text aur metadata (source, date) ke saath, taaki filter kar sakein.

```python
import numpy as np
def cosine(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
```

---

### Cross Question 9: "Harness kya hai?"

**Matlab:** Agent vocabulary.

**Answer (easy):** AI model ke aas-paas ka framework jo agent ko bharosemand banata hai. Model engine hai, harness gaadi.

**Answer (technical):** **Agent harness** LLM ke aas-paas sab kuch hai: woh loop jo model ko call karta hai, **tool calling**, **memory** aur context management, **state tracking**, retries, guardrails, logging, aur kab rukna hai uske rules. LangChain ya LangGraph harness ke kuch hisse dete hain. In-house banane ka matlab hai in pieces ke tum maalik ho.

---

### Cross Question 10: "Tumne response time 1.5s se 0.5s kiya. Kaise?"

**Matlab:** Number ko concrete steps se prove karo.

**Answer (easy):** Kam calls, bade batches, aur database ko maths karne do.

**Answer (technical):** Steps aur har ek ka asar batao:
1. **Kam round trips:** bahut saari chhoti queries ki jagah aggregations wali ek query.
2. **Batching:** 30 ke pages ki jagah ek call mein 70 stocks fetch.
3. **Kaam Elasticsearch mein daalo:** averages aur buckets code mein nahi, database mein.
4. Repeat requests ke liye Redis mein **caching**.
5. Jahan calls independent thi wahan **parallelism**.
Hamesha bolo **kaise naapa** (p50 aur p95 latency, pehle aur baad).

---

### Cross Question 11: "Redis 15 minute baad expire hota hai. Cold start kaise bachate ho?"

**Matlab:** Cache invalidation aur "thundering herd".

**Answer (easy):** Cache ko expire hone se pehle bhar do, taaki users ko khali cache na mile.

**Answer (technical):**
- Popular items ke liye **cron job se pre-warm** karo har 15 minute (ya TTL se thoda pehle).
- **Stale-while-revalidate:** purana value serve karo, background mein refresh.
- **Lock (single flight):** gayab key ko sirf ek request rebuild karti hai, baaki wait karti hain. Isse **cache stampede** rukta hai.
- **Jitter:** TTLs mein random seconds jodo taaki saari keys ek saath expire na hon.

```python
# single-flight sketch with Redis
if not (val := redis.get(key)):
    if redis.set(f"lock:{key}", 1, nx=True, ex=30):   # only one builder
        val = build_report(); redis.set(key, val, ex=900); redis.delete(f"lock:{key}")
    else:
        val = wait_for(key)
```

---

### Cross Question 12: "SQL database ke upar RAG design karo. User poochta hai: 'Pichhle do saal ka revenue dikhao.' Hallucinations kaise bachaoge?"

**Matlab:** Text-to-SQL. Risk: model koi column ya number gadh deta hai.

**Answer (easy):** AI ko SQL likhne do, jawab nahi. SQL chalao, aur asli result dikhao.

**Answer (technical):**
1. **Schema context do:** sirf relevant tables aur columns, chhote descriptions aur kuch example queries ke saath.
2. Sawal se **SQL generate** karo (LLM).
3. **Chalane se pehle validate karo:**
   - SQL parse karo aur sirf `SELECT` allow karo.
   - Har table aur column maujood hai check karo.
   - Errors aur mehngi queries pakadne ke liye `EXPLAIN` chalao.
   - `LIMIT` aur timeout lagao.
4. **Read-only database user** se execute karo (aur tenants hon to row-level security).
5. **Lautaye hue rows se jawab do.** LLM sirf unhe format karta hai. Use hui SQL dikhao taaki user bharosa kare.
6. **Fail ho to,** error wapas feed karke ek retry, phir bolo "I could not answer".
7. Sawal aur expected-SQL pairs ke **golden set** par evaluate karo.

Yeh hallucination kyun bachata hai: **numbers database se aate hain, model ki memory se nahi.**

---

### Cross Question 13: "Evals kaise implement karoge?"

**Matlab:** AI system ko test kaise karte ho?

**Answer (easy):** Jaane-maane achhe jawabon ke saath sawalon ki list rakho. Har badlav ke baad system ko un par chalao aur score karo.

**Answer (technical):**
- **Golden set:** sahi outputs ke saath 100+ asli inputs (SQL ke liye: expected query ya result).
- **Task ke hisaab se metrics:**
  - SQL: chalti hai, result match karta hai (**execution accuracy**).
  - Summaries: **faithfulness** (claims source se supported), coverage.
  - Retrieval: **recall@k**, precision.
  - Answers: saaf rubric ke saath LLM-as-judge, plus human sample.
- **Har badlav par chalao** (prompt, model, code) CI mein. Score gire to release roko (**regression test**).
- **Online:** user feedback, sampled human review.
- Bolo kya kiya hai aur aage kya hai. Jitna banaya usse zyada claim mat karo.

---

### Cross Question 14: "Apne platform ka agentic flow samjhao."

**Matlab:** Aise product mein agents saath kaise kaam karte hain jahan customers apne agents define karte hain?

**Answer (easy):** Task steps mein tootta hai. Har agent ke paas tools aur ek kaam hota hai. Ek coordinator results aage-peeche deta hai.

**Answer (technical):**
- **Agent definition:** instructions + allowed tools + model + memory settings, config ke roop mein stored.
- **Planner ya router:** task ko steps mein todta hai aur har ke liye agent chunta hai.
- **Tools:** APIs, databases, code, search. Har agent ko sirf zaroori tools (least privilege).
- **State:** retries aur checkpoints ke saath shared state object (LangGraph style).
- **Guardrails:** validators, risky actions ke liye human approval, cost aur step limits.
- **Observability:** har step trace karo.
- [2026-12-02-system-design-engineer](../../2026-12-02-system-design-engineer/long/2026-12-02-system-design-engineer-long.md) ke orchestration design se compare karo: wahi ideas (state, retries, undo).

---

### Cross Question 15: "Bade enterprises ke liye data isolation, security aur compliance kaise sambhalte ho?"

**Matlab:** Bade companies private data AI ko bhejne se darti hain.

**Answer (easy):** Pata karo kaun sa data bahar ja sakta hai, private data unki deewaron ke andar rakho, aur prove karo kaun kya dekh sakta hai.

**Answer (technical):**
- **Pehle data classification:** kya sensitive hai (personal data, financial, health)?
- **Deployment options:** strict tenant isolation wala SaaS, private cloud / VPC deployment, ya on-premise.
- **Model access:** cloud provider ke private endpoints (zero data retention, customer data par training nahi), ya sabse sensitive data ke liye self-hosted models.
- **Isolation:** alag databases ya encrypted per-tenant data, **row-level security**, per-tenant vector indexes.
- **Masking:** model ko jaane se pehle personal data hatao ya tokenize karo.
- **Access control aur audit:** role-based access, SSO, kisne kya poocha uske full audit logs.
- **Compliance:** jahan relevant ho GDPR, SOC 2, HIPAA. Data residency (data sahi region mein rakho).
- **Encryption:** transit aur rest mein, customer-managed keys.

---

## Key Terms

| Term | Matlab |
|---|---|
| RAG | Relevant text retrieve karo, phir model ko usse jawab dene do |
| Embedding | Matlab pakadne wali numbers ki list ke roop mein text |
| Cosine similarity | Do vectors kitne paas hain |
| BM25 | Elasticsearch ki word-frequency ranking |
| Chunking | Documents ko tukdon mein katna |
| Agent harness | LLM agent ke aas-paas ka framework |
| Golden set | Sahi outputs ke saath test inputs |
| Faithfulness | Har claim source se backed hai |
| Cache stampede | Expire hui key ko bahut saari requests ek saath rebuild karti hain |

## Common Mistakes
- Algorithm ka naam liye bina "mujhe pakka nahi pata" (BM25, cosine, HNSW bolo).
- "Hum ChromaDB use karte hain" bolna jabki nahi karte. Jo banaya uske baare mein honest raho.
- Aise evals ka claim jo banaye nahi.
- Model se numbers seedha banwana, SQL se nahi.
