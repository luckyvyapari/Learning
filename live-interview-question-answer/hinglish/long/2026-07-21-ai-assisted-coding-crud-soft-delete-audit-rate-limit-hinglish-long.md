# AI-Assisted Coding Round (Hinglish): FastAPI CRUD, Soft Delete, Audit Trail aur Rate Limit: Long Guide

English version: [long](../../2026-07-21-ai-assisted-coding-crud-soft-delete-audit-rate-limit/long/2026-07-21-ai-assisted-coding-crud-soft-delete-audit-rate-limit-long.md) | Quick: [hinglish quick](../quick/2026-07-21-ai-assisted-coding-crud-soft-delete-audit-rate-limit-hinglish-quick.md)

Interview date: 2026-07-21. FastAPI mein **financial dashboards ke liye document pipelines (RAG)** banane wale backend role ka 50 minute ka **pehla technical round**. Ek interviewer. Part 1 **project discussion** hai (server-sent events par alerts, Lambda, Node versus FastAPI, AI tooling). Part 2 **AI-assisted coding** hai: AI tool se chhota FastAPI app banao, phir **teen requirements live jodo**: soft delete, audit trail, rate limiting.

Tags: node-backend-api, databases-sql, engineering-practices, security-auth

## Guide kaise padhein
Har section mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer** (technical, code ke saath), aur **Candidate ne kya kiya / kya jodna chahiye**.

---

## Words jo chahiye

| Word | Easy matlab |
|---|---|
| **CRUD** | Create, read, update, delete: chaar basic data operations |
| **Soft delete** | Row hatane ki jagah deleted mark karna, taaki restore aur audit ho sake |
| **Audit trail** | Record ki kisne kya kab badla, purani aur nayi values ke saath |
| **Rate limiting** | Bahut jaldi aane wali requests ko mana karna (HTTP `429`) |
| **Middleware** | Code jo har request se pehle ya baad chalta hai |
| **SSE** | Server-sent events: server ek HTTP connection par browser ko text events push karta hai |
| **Polling** | Client timer par baar baar poochta hai |
| **RAG** | Retrieval-augmented generation: relevant document chunks dhoondho, LLM ko do |
| **Chunking** | Documents ko vector database mein rakhne ke liye tukdon mein kaatna |
| **Pydantic** | Type hints se data validate karne wali Python library (FastAPI use karta hai) |

---

## Part 1: Project discussion

### Cross Question 1: "Tum har 15 minute mein alerts push karte ho. Plain polling ki jagah server-sent events kyun?"

**Candidate ne kya jawab diya:** Candidate ne bataya ki shuru mein interns ne regular polling banayi thi jo frontend-heavy aur database par load daalti thi, isliye 15-minute alert updates push karne ke liye SSE (shuru mein WebSockets bolkar phir server-sent notifications kaha) par shift hue.

**Yeh asal mein kya poochta hai:** "Kya tum technology choice ko asli wajah se justify kar sakte ho, fashion se nahi?"

**Ek strong answer:**
- Alerts **har 15 minute** update hote hain, isliye tez poll bekaar hai: hazaaron dashboards har kuch second mein "kuch naya?" poochte hain to database par bekaar load.
- **SSE** har user ke liye **ek HTTP connection** khula rakhta hai. Server **sirf tab push karta hai jab kuch naya ho**. Browser khud reconnect karta hai. Normal proxies se kaam karta hai aur koi extra protocol nahi chahiye.
- **Honestly compare karo:** polling **sabse simple** hai aur **lamba connection nahi** chahiye, aur 15-minute cycle mein **cached endpoint par 30 se 60 second ka poll** bhi theek hai. SSE **turant** updates aur bade numbers par **kam bekaar traffic** deta hai. **WebSocket** sirf **do-tarfa** messages ke liye chahiye.
- **Scale detail:** kai khule connections memory kharch karte hain. Har event chhota rakho, **shared pub/sub (Redis)** use karo taaki koi bhi server kisi bhi user ko push kar sake, **heartbeats** lagao, aur connection fail ho to polling par fallback karo.
- **Data ka source:** alerts har 15 minute mein compute hote hain aur **Redis mein store**, isliye jo user kisi bhi pal page kholta hai use **on demand latest result** milta hai, aur live push sirf agla update deta hai.

**Farq / kya jodna hai:** Polling vs push ki wajah sahi thi, lekin "WebSockets" aur "SSE" ko mix nahi karna chahiye tha; saaf trade-off comparison aur Redis pub/sub fan-out jodo.

### Cross Question 2: "AI kahan use karte ho, aur Lambda aur search database kaise fit hote hain?"

**Candidate ne kya jawab diya:** Candidate ne do AI uses bataye: ek early Streamlit chatbot aur ek summarization agent jo ~60,000 docs ke liye pehle cached summary check karta hai aur na milne par generate karta hai; Lambdas (~20-30% APIs) independent endpoints aur kam server maintenance ke liye use hote hain.

**Ek strong answer (structure):**
- **AI uses:** (1) shuruaati chat bot (hosted model ko API se call karta quick Streamlit app). (2) **Summarisation agent**: ek stock ke liye chhe mahine mein lagbhag **60,000 documents** ho sakte hain. Ek button agent shuru karta hai jo **pehle maujooda summary dhoondhta hai** (cache), aur **sirf na ho to naya generate karta hai**.
- **Lambda:** lagbhag **20 se 30 percent APIs** independent functions hain (lagbhag 20 Lambdas, Python). Wajah: **independent endpoints, manage karne ke liye server nahi, chhote scale par kam cost, cron ya server maintenance nahi**. Kuch search database ko call karte hain.
- **Search database:** data team ke ingestion se enriched documents rakhta hai.

**Farq / kya jodna hai:** AI cache check aur Lambda reasoning kaafi achhi thi; bas cold starts ya Lambda timeouts ke limits aur search DB se data flow ko ek line mein aur crisp karna chahiye.

### Cross Question 3: "Node aur FastAPI mein kaise chunte ho? Services ek doosre ko authenticate kaise karti hain?"

**Candidate ne kya jawab diya:** Candidate ne Node ko I/O APIs/jobs ke liye aur FastAPI ko AI/agent services (Python ecosystem) ke liye bataya, lekin dono services ke beech authentication kaise handle hoti hai iska jawab nahi diya.

**Ek strong answer:**
- **Criteria:** **I/O-heavy API aur scheduled jobs** (database, cache, queue clients, cron) ke liye Node. **AI aur agent services** ke liye **FastAPI**, kyunki AI ecosystem (LangChain, LangGraph, Pydantic validation, vector stores) Python mein hai.
- **Services ke beech:** do systems ke beech **authentication** ka sawal poochha gaya aur **candidate ne jawab nahi diya**. Ek strong answer: **ek identity provider JWTs issue karta hai**. Har service shared public key (JWKS) se **signature aur claims verify karti hai** (issuer, audience, expiry). **Service to service** calls ke liye **service identity ke saath short-lived tokens** (OAuth client credentials ya mTLS), **user ki identity neeche pass** karo (taaki permissions user ke saath chalein), secrets **secrets manager** mein rakho, aur **internal network par kabhi bharosa mat karo**.

**Farq / kya jodna hai:** Node vs FastAPI criteria sahi the, lekin service-to-service auth skip ho gaya — JWKS JWT verification, short-lived service tokens (client credentials/mTLS) aur user context propagation zaroor bolna chahiye.

### Cross Question 4: "AI pipelines banane ke liye kaun se tools use karte ho?"

**Candidate ne kya jawab diya:** Candidate ne LangChain (prompts, memory, LLM calls), Pydantic (structured output), Redis/semantic caching, Celery/BullMQ queues aur Grafana/OpenTelemetry observability ka zikr kiya.

**Ek strong answer (candidate ne jo ginaya, plus kya jodein):**
- Orchestration ke liye **LangChain** (prompts, memory, tool calls), branching aur loops chahiye to **LangGraph**.
- Model jo return kare uske **structured output** aur validation ke liye **Pydantic**.
- **Caching:** exact caching ke liye Redis, aur **semantic caching** (pichhle sawalon ke embeddings Chroma jaise vector store mein rakho, naya sawal kareeb ho to jawab reuse).
- **Queues:** Python side par Celery, Node side par BullMQ.
- **Observability:** Grafana ke saath OpenTelemetry pehle se. LLM traces ke liye LangSmith (paid) ya open-source option. **Latency, token cost, failures aur quality** track karo.
- **Unhone jo role describe kiya uske liye:** invoices aur reports ke liye **RAG pipeline**: **documents parse karo (scanned ho to OCR), clean, overlap aur structure ke saath chunk (tables ek unit ke roop mein), embed, metadata ke saath vector database mein store, filters se retrieve, rerank, citations ke saath generate, aur evaluate**. Interviewer ne kaha is role ko **RAG knowledge, FastAPI, aur LangChain/LangGraph orchestration** chahiye.

**Farq / kya jodna hai:** Tooling stack achha tha; invoices/reports ke liye RAG pipeline (OCR/parse, structure-aware chunking, metadata retrieval, rerank, citations, eval) ko role ke hisaab se jodna chahiye.

### Cross Question 5: "PUT versus PATCH?"

**Candidate ne kya jawab diya:** Candidate ne kaha ki PUT "major upgrade" (poori entity update) aur PATCH "minor upgrade" (ek piece update) ke liye hota hai.

**Ek strong answer:** **PUT poori resource replace karta hai** (har field bhejo. Missing fields clear ya reset hoti hain) aur **idempotent** hai. **PATCH sirf diye gaye fields badalta hai** (partial update). Dono ko repeat karna safe hona chahiye is matlab mein ki same request same end state deti hai, haalaanki relative operations (1 jodo) wala PATCH idempotent nahi hota.

**Farq / kya jodna hai:** Spirit mein sahi tha; "major vs minor" ki jagah "full replacement vs partial update" aur idempotency ka concept bolna chahiye.

---

## Part 2: AI tool ke saath live coding

### Setup

> **FastAPI app** banao jisme **users** (name, email, phone ya username) ka CRUD, ek **database** (koi bhi), **tests aur basic logging** ho. Phir jodo: **(1) soft delete, (2) audit trail, (3) rate limiting, aur use trigger hota dikhao.**

Candidate ka apna AI subscription us machine par available nahi tha jisse usne shuru kiya, isliye usne **laptop badla** (lagbhag 3 minute gaye, aur do aur interviews mein bhi: **tools pehle test karo**). Usne coding agent use kiya, **pehle plan kiya**, phir har step chalaya aur auto-generated API docs page par behavior check kiya.

### Teen requirements ke liye strong design

**1. Soft delete**
- `deleted_at TIMESTAMP NULL` jodo (boolean se behtar: yeh **kab** bhi batata hai), plus agar users hain to `deleted_by`.
- **Saari read queries `deleted_at IS NULL` se filter karti hain.** Ise **ek jagah** rakho (repository function ya default query filter) taaki koi endpoint bhool na jaaye.
- `DELETE /users/{id}` `deleted_at` set karta hai. `POST /users/{id}/restore` aur admin `GET /users?include_deleted=true` jodo.
- **Unique fields:** unique `email` ya `username` ko deletion ke baad reuse block nahi karna chahiye, ya jaanbujhkar block karna chahiye. **Partial unique index** (`UNIQUE (email) WHERE deleted_at IS NULL`) use karo ya rule tay karo. Candidate ke tests ne bilkul yahi "username reuse" issue pakda.
- **Retention:** scheduled job N din baad hard-delete karta hai (privacy rules ise maang sakte hain).
- Do baar delete `404` (ya idempotent `204`) deta hai. Ek chuno aur test karo.

**2. Audit trail**
- Table `audit_log (id, entity_type, entity_id, action, old_value JSON, new_value JSON, actor, request_id, created_at)`.
- Actions: `created`, `updated`, `deleted`, `restored`.
- **Audit row ko badlav ke saath usi database transaction mein likho**, taaki kabhi record ke bina badlav (ya badlav ke bina record) na ho.
- Rows chhoti rakhne ke liye **diff compute karo** (sirf badle fields). **Secrets kabhi log mat karo** (passwords, tokens) ya sensitive fields mask karo.
- Ise **append-only** banao (update ya delete endpoints nahi, aur database permissions jo ise mana karein).
- Endpoint: `GET /audit?entity_type=user&entity_id=7` **pagination** ke saath.
- Scale par behtar: **outbox** ya event stream, aur app ke bahar hue badlav capture karne ho to **database triggers**.

**3. Rate limiting**
- **Middleware ya dependency** jo **client key** (API key, user ID ya IP) ke hisaab se requests ginti hai aur **`Retry-After`** header ke saath **`429 Too Many Requests`** return karti hai.
- Algorithm chuno (**fixed window, sliding window, token bucket**). Demo ke liye `slowapi` jaisi library (`limits` ka wrapper) ek line mein "2 per minute" deti hai. Kai servers ke liye shared counter ke roop mein **Redis** use karo.
- **Checks ka order:** pehle rate limit (sasta), phir authentication, phir handler.
- **Demo:** ek endpoint ko ek minute mein teen baar call karo aur dikhao teesra `429` deta hai.

### Code sketch (FastAPI aur SQLAlchemy)

```python
# models
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String, nullable=False)
    email = Column(String, nullable=False)
    deleted_at = Column(DateTime, nullable=True)
    __table_args__ = (Index("uq_user_email_active", "email", unique=True,
                            sqlite_where=text("deleted_at IS NULL")),)

class AuditLog(Base):
    __tablename__ = "audit_log"
    id = Column(Integer, primary_key=True)
    entity_type = Column(String, index=True)
    entity_id = Column(Integer, index=True)
    action = Column(String)            # created | updated | deleted | restored
    old_value = Column(JSON, nullable=True)
    new_value = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

# one place for the "not deleted" rule
def active_users(db):
    return db.query(User).filter(User.deleted_at.is_(None))

def audit(db, entity, entity_id, action, old=None, new=None):
    db.add(AuditLog(entity_type=entity, entity_id=entity_id,
                    action=action, old_value=old, new_value=new))

@router.delete("/users/{user_id}", status_code=204)
def delete_user(user_id: int, db: Session = Depends(get_db)):
    user = active_users(db).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "User not found")
    old = {"username": user.username, "email": user.email}
    user.deleted_at = datetime.utcnow()
    audit(db, "user", user.id, "deleted", old=old)   # same transaction
    db.commit()

# rate limit with slowapi: 2 per minute for the demo
limiter = Limiter(key_func=get_remote_address, default_limits=["2/minute"])
app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
```

### Candidate ne kya achha kiya

- Coding se pehle **plan kiya** (plan mode), plan padha, aur har requirement ko kya chahiye (nayi column, nayi table, query filters, naye endpoints, tests) ginaya.
- Restore path ke saath **`is_deleted` style soft delete**, **entity type, entity ID, action, old aur new values wali audit table**, aur **audit records dekhne ka API** chuna (kyunki woh database file khol nahi paya).
- **API docs page se test kiya** order mein: create, update, delete (phir "user not found"), restore, aur phir saare chaar actions order mein dikhate hue audit log dikhaya. Interviewer ne update check aur audit view maanga, aur candidate ne dono diye.
- Generated code review kiya aur pakda: reads ko deleted rows filter karni chahiye, **reuse hue username ki uniqueness**, **tests ke beech state leak**.

### Kya kamzor raha

- **Rate limit ki explanation:** "kya yeh session-based hai ya database mein store? Kaise kaam karta hai?" poochhne par usne library ke baare mein kaha **"slow API maine pehli baar suna"** aur bina saaf jawab ke code zor se padha. Sahi jawab: library by default **client address se keyed counters memory mein** rakhti hai (kai servers ke liye shared **Redis** backend), unhe middleware mein check karti hai, aur handler raise karti hai jo `429` return karta hai. **Generated code demo karne se pehle har nayi library kaise kaam karti hai padho.**
- **Database dekhna:** usne "kabhi `.db` file nahi kholi". SQLite file `sqlite3` command line, DB Browser jaisa desktop tool, ya VS Code extension se khulti hai. Ek jaano.
- **Dheemi shuruat:** coding shuru hone se pehle lagbhag 25 minute gaye (project talk plus laptop switch).
- **Refactor baad ke liye chhoda:** models aur routes mile hue the. Ise soch-samajhkar kiya trade-off bolo, ya shuru mein hi todo.
- **Rate limit** pehle **demo endpoint** par laga, asli user routes par nahi, aur usne khud dekha aur APIs par jodne ka plan kiya.

---

## Role ke baare mein (interviewer ne kya kaha)

**FastAPI applications** likhta hai aur **financial dashboards aur operations ke liye RAG pipelines** banata hai (invoices aur reports reconcile karna). Chahiye: **RAG (document processing, vector databases mein chunking), FastAPI, LangChain aur LangGraph orchestration**.

---

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| Shuru mein kaam karne wala AI tool nahi | Editor, subscription aur screen share 15 minute pehle check karo |
| Rate-limit library samjha nahi paya | Call se pehle uska README aur ek example padho, phir samjhao: key function, storage, window, response |
| SQLite file kabhi nahi kholi | `sqlite3 users.db` aur `.tables`, `SELECT * FROM audit_log;` seekho |
| Service-to-service authentication ka jawab nahi diya | Issuer, audience aur expiry ke saath JWT, short-lived service tokens, user identity pass karo |
| Coding se pehle lambi project story | Story 5 minute mein rakho, coding ke liye time chhodo |
| `is_deleted` boolean | `deleted_at` prefer karo, aur unique constraints sambhalo |
| Audit sirf actions log karta hai | Actor, request ID, same-transaction write, append-only jodo |

## Common mistakes

- Ek endpoint mein deleted filter bhoolna (deleted rows leak).
- Unique column jo soft delete ke baad reuse block kare, ya koi nahi.
- Audit row transaction ke bahar likhna.
- Old aur new values mein passwords ya tokens log karna.
- Proxy ke peeche forwarded header padhe bina IP se rate limit.
- Kai servers ke saath memory mein rate limit counters.
- Aisa generated code present karna jo samjha nahi sakte.
- PUT aur PATCH ko ek maanna.

## Practice questions (jawab dhako, zor se bolo)

1. 15-minute alert ke liye SSE, WebSocket ya polling? Chuno aur bachav karo.
2. Nayi service ke liye Node ya FastAPI? Tumhare criteria.
3. Do services ek doosre ko kaise authenticate karti hain aur user ki identity kaise le jaati hain?
4. PUT versus PATCH, aur idempotency.
5. Unique emails ke saath soft delete design karo. Kaun sa index?
6. Audit table design karo. Kya jaata hai, aur kya kabhi nahi jaana chahiye?
7. Audit row ko usi transaction mein kyun likhein?
8. Rate limiter ki key, storage aur response samjhao. 5 servers ke liye kya badalta hai?
9. RAG pipeline ke liye invoices ko kaise chunk karoge?
10. AI ke generate kiye code ko demo karne se pehle kaun se checks karte ho?
