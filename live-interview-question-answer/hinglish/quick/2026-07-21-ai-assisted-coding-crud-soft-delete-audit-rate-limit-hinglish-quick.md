# AI-Assisted Coding Round (Hinglish): FastAPI CRUD, Soft Delete, Audit Trail aur Rate Limit: Quick Guide

Interview date: 2026-07-21. Tez revision. Poori explanation aur code: [hinglish long](../long/2026-07-21-ai-assisted-coding-crud-soft-delete-audit-rate-limit-hinglish-long.md) | English: [quick](../../2026-07-21-ai-assisted-coding-crud-soft-delete-audit-rate-limit/quick/2026-07-21-ai-assisted-coding-crud-soft-delete-audit-rate-limit-quick.md)

Tags: node-backend-api, databases-sql, engineering-practices, security-auth

## Main question
AI tool se FastAPI CRUD app banao, phir **soft delete, audit trail aur rate limiting** live jodo. Saath mein: SSE vs polling, Node vs FastAPI, PUT vs PATCH.

**Ek line mein jawab:** ek jagah filter hota `deleted_at`, **usi transaction mein likhi** append-only **audit table**, client se keyed `429` return karta **middleware limiter**, pehle plan aur API docs se test.

## Teen requirements chhote mein
- **Soft delete:** `deleted_at`, ek helper mein filter, restore endpoint, active rows par **partial unique index**.
- **Audit:** `entity_type, entity_id, action, old_value, new_value, actor, created_at`. Same transaction. Append-only. Secrets nahi. Paginated read API.
- **Rate limit:** key (user, API key ya IP), window algorithm, `429` plus `Retry-After`. Kai servers ke liye Redis.

## Cross questions, point to point

| # | Sawal | Chhota jawab |
|---|---|---|
| 1 | SSE vs polling? | 15-minute cycle par polling load bekaar. SSE sirf badlav par push, ek HTTP connection, auto reconnect. WebSocket sirf do-tarfa ke liye. Servers ke across Redis pub/sub |
| 2 | Node ya FastAPI? | I/O aur cron ke liye Node. AI aur agent services ke liye FastAPI (Python ecosystem, Pydantic) |
| 3 | Service-to-service auth? | Issuer, audience, expiry ke saath JWT. Short-lived service tokens (client credentials ya mTLS). User identity pass. Secrets manager |
| 4 | PUT vs PATCH? | PUT poori resource replace. PATCH diye fields badalta hai. Dono idempotent results chahte hain |
| 5 | Lambda kyun? | Independent endpoints, servers nahi, chhote hone par kam cost, cron upkeep nahi |
| 6 | Rate limiter: session ya database? | Client se keyed counters, default mein memory mein. Kai servers ke liye shared Redis. Middleware handler raise karta hai jo `429` return karta hai |
| 7 | Soft delete ke jaal? | Bhoole filters, delete ke baad unique constraint, retention, restore rules |
| 8 | RAG role ko kya chahiye? | Parse, clean, overlap ke saath chunk, embed, metadata ke saath vector store, retrieve aur rerank, cite, evaluate. FastAPI. LangChain aur LangGraph |

## Interview mein kya galat gaya
- Pehle laptop par AI tool nahi, machine badli.
- Rate-limit library samjha nahi paya.
- SQLite file kabhi nahi kholi.
- Service-to-service auth ka jawab nahi.
- Coding shuru hone se pehle lagbhag 25 minute.

## 10 second mein words
- **Soft delete:** mark karo, hatao mat.
- **Audit trail:** kisne kya kab badla.
- **429:** bahut zyada requests.
- **Idempotent:** same request, same end state.
- **Semantic cache:** milte-julte sawalon ke liye jawab reuse.

## Zor se bolne ke rules
1. Tool aur screen share jaldi test karo.
2. Pehle plan, phir build.
3. Nayi library ko demo se pehle padho.
4. Har action ke baad audit log dikhao.
5. Project story chhoti rakho.
6. Database kholna jaano.

## Mistakes jo avoid karni hain
- Ek endpoint mein deleted filter missing.
- Transaction ke bahar audit write.
- Audit values mein secrets.
- Kai servers par in-memory limiter.
- Aisa code demo karna jo samjha nahi sakte.
- PUT aur PATCH confuse.


## Candidate ne kya kaha (call se) aur farq
| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| 1. SSE vs polling? | Polling frontend/DB heavy thi isliye SSE par gaye (pehle WebSockets bol diya) | WebSockets aur SSE mix mat karo; comparison table aur Redis pub/sub jodo |
| 2. Node ya FastAPI? | I/O ke liye Node aur AI/agent services ke liye FastAPI bataya | Criteria sahi the; cold starts/timeouts aur crisp bol sakte the |
| 3. Service-to-service auth? | Call par is sawal ka jawab nahi diya | JWKS se JWT verify, short-lived service tokens (mTLS/OAuth) aur user context pass jodo |
| 4. PUT vs PATCH? | PUT "major upgrade" aur PATCH "minor upgrade" bataya | "Full replacement vs partial update" aur idempotency ka rule bolo |
| 5. Lambda kyun? | Independent endpoints, no server management, kam cost bataya | Sahi; bas serverless timeout aur cold-start trade-offs ek line mein jodo |
| 6. Rate limiter: session ya database? | Bola "`slowapi` pehli baar suna", aur code padhkar sunaya | Demo se pehle library samjho: client-keyed memory counters (prod mein Redis) aur `429` |
| 7. Soft delete ke jaal? | `is_deleted` + restore API banaya; code review mein deleted filter aur username reuse pakda | `deleted_at` timestamp, partial unique index aur `.db` file kholna seekho |
| 8. RAG role ko kya chahiye? | LangChain, Pydantic, semantic cache, Celery/BullMQ aur Grafana/OTel bataye | Invoices/reports ke liye RAG pipeline (OCR, chunking, metadata retrieve, rerank, cite) jodo |
