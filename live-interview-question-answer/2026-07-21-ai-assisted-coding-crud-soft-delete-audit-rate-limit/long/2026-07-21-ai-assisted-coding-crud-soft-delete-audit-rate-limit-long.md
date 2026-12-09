# AI-Assisted Coding Round: FastAPI CRUD with Soft Delete, Audit Trail and Rate Limit: Long Guide

Interview date: 2026-07-21. A 50-minute **first technical round** for a backend role that builds **document pipelines (RAG) for financial dashboards** in FastAPI. One interviewer. Part 1 is a **project discussion** (alerts over server-sent events, Lambda, Node versus FastAPI, AI tooling). Part 2 is **AI-assisted coding**: build a small FastAPI app with an AI tool, then add **three requirements live**: soft delete, audit trail, rate limiting.

Tags: node-backend-api, databases-sql, engineering-practices, security-auth

Quick version for revision: [2026-07-21-ai-assisted-coding-crud-soft-delete-audit-rate-limit-quick.md](../quick/2026-07-21-ai-assisted-coding-crud-soft-delete-audit-rate-limit-quick.md)

How to read this guide: every section has **What it really asks** (easy words), **A strong answer** (technical, with code), and **What the candidate did / what to add**.

---

## Words you need

| Word | Easy meaning |
|---|---|
| **CRUD** | Create, read, update, delete: the four basic data operations |
| **Soft delete** | Mark a row as deleted instead of removing it, so it can be restored and audited |
| **Audit trail** | A record of who changed what and when, with old and new values |
| **Rate limiting** | Refusing requests that come too often (HTTP `429`) |
| **Middleware** | Code that runs before or after every request |
| **SSE** | Server-sent events: the server pushes text events to the browser over one HTTP connection |
| **Polling** | The client asks again and again on a timer |
| **RAG** | Retrieval-augmented generation: find relevant document chunks, give them to an LLM |
| **Chunking** | Cutting documents into pieces to store in a vector database |
| **Pydantic** | Python library that validates data with type hints (used by FastAPI) |

---

## Part 1: Project discussion

### Cross Question 1: "You push alerts every 15 minutes. Why server-sent events and not plain polling?"

**What it really asks:** "Can you justify a technology choice with a real reason, not fashion?"

**A strong answer:**
- The alerts update **every 15 minutes**, so a fast poll is wasteful: thousands of dashboards each asking "anything new?" every few seconds loads the database for nothing.
- **SSE** keeps **one HTTP connection** open per user. The server **pushes only when there is something new**. The browser reconnects automatically. It works through normal proxies and needs no extra protocol.
- **Compare honestly:** polling is the **simplest** and needs **no long connection**, and with a 15-minute cycle a **30 to 60 second poll against a cached endpoint** is also fine. SSE gives **instant** updates and **less wasted traffic** at large numbers. **WebSocket** is only needed for **two-way** messages.
- **Scale detail:** many open connections cost memory. Keep each event tiny, use a **shared pub/sub (Redis)** so any server can push to any user, set **heartbeats**, and fall back to polling if the connection fails.
- **Source of the data:** alerts are computed every 15 minutes and **stored in Redis**, so a user who opens the page at any moment gets the **latest result on demand**, and the live push only delivers the next update.

**What the candidate said:** they started with polling (built by interns), it put too much load on the database at 15-minute cycles, so they moved to server push. Alerts are generated every 15 minutes, delivered to the web app, with an on-demand read from Redis. Reasonable. Add the comparison table and the **Redis pub/sub** point. (He first said "web sockets", then "server sent notifications": say clearly which one you mean.)

### Cross Question 2: "Where do you use AI, and how do Lambda and the search database fit?"

**A strong answer (structure):**
- **AI uses:** (1) an early chat bot (a quick Streamlit app calling a hosted model through an API). (2) A **summarisation agent**: for a stock there may be about **60,000 documents over six months**. A button starts an agent that **first looks for an existing summary** (cache), and **only generates a new one if missing**.
- **Lambda:** about **20 to 30 percent of APIs** are independent functions (about 20 Lambdas, Python). Reason: **independent endpoints, no server to manage, low cost at small scale, no cron or server maintenance**. Some call the search database.
- **Search database:** holds the enriched documents from the data team's ingestion.

### Cross Question 3: "How do you choose between Node and FastAPI? How do the services authenticate to each other?"

**A strong answer:**
- **Criteria:** Node for **I/O-heavy API and scheduled jobs** (database, cache, queue clients, cron). **FastAPI** for **AI and agent services**, because the AI ecosystem (LangChain, LangGraph, Pydantic validation, vector stores) is in Python.
- **Between services:** the question about **authentication between the two systems** was asked and **the candidate did not answer it**. A strong answer: **one identity provider issues JWTs**. Each service **verifies the signature and claims** (issuer, audience, expiry) with a shared public key (JWKS). For **service to service** calls use **short-lived tokens with a service identity** (OAuth client credentials or mTLS), pass the **user's identity downstream** (so permissions follow the user), keep secrets in a **secrets manager**, and **never trust the internal network**.

### Cross Question 4: "Which tools do you use to build AI pipelines?"

**A strong answer (what the candidate listed, plus what to add):**
- **LangChain** for orchestration (prompts, memory, tool calls), **LangGraph** when you need branching and loops.
- **Pydantic** for **structured output** and validation of what the model returns.
- **Caching:** Redis for exact caching, and **semantic caching** (store embeddings of past questions in a vector store like Chroma, reuse an answer when a new question is close).
- **Queues:** Celery on the Python side, BullMQ on the Node side.
- **Observability:** OpenTelemetry with Grafana already. For LLM traces, LangSmith (paid) or an open-source option. Track **latency, token cost, failures and quality**.
- **For the role they described:** a **RAG pipeline** for invoices and reports: **parse documents (OCR if scanned), clean, chunk with overlap and structure (tables as units), embed, store in a vector database with metadata, retrieve with filters, rerank, generate with citations, and evaluate**. The interviewer said this role needs **RAG knowledge, FastAPI, and LangChain/LangGraph orchestration**.

### Cross Question 5: "PUT versus PATCH?"

**A strong answer:** **PUT replaces the whole resource** (send every field. Missing fields are cleared or reset) and is **idempotent**. **PATCH changes only the given fields** (a partial update). Both should be safe to repeat in the sense that the same request gives the same end state, though a PATCH with relative operations (add 1) is not idempotent. The candidate said "PUT is a major update, PATCH a minor one". Correct in spirit. Add "replace versus partial" and idempotency.

---

## Part 2: Live coding with the AI tool

### The setup

> Build a **FastAPI app** with CRUD for **users** (name, email, phone or username), a **database** (any), **tests and basic logging**. Then add: **(1) soft delete, (2) an audit trail, (3) rate limiting, and show it triggering.**

The candidate's own AI subscription was not available on the machine he started on, so he **switched laptops** (about 3 minutes lost, and again in two other interviews: **test your tools beforehand**). He used a coding agent, **planned first**, then ran each step and checked behavior in the auto-generated API docs page.

### A strong design for the three requirements

**1. Soft delete**
- Add `deleted_at TIMESTAMP NULL` (better than a boolean: it also tells **when**), plus `deleted_by` if you have users.
- **All read queries filter `deleted_at IS NULL`.** Put this in **one place** (a repository function or a default query filter) so no endpoint forgets it.
- `DELETE /users/{id}` sets `deleted_at`. Add `POST /users/{id}/restore` and an admin `GET /users?include_deleted=true`.
- **Unique fields:** a unique `email` or `username` must not block reuse after deletion, or must block it on purpose. Use a **partial unique index** (`UNIQUE (email) WHERE deleted_at IS NULL`) or decide the rule. The candidate's tests hit exactly this "username reuse" issue.
- **Retention:** a scheduled job hard-deletes after N days (privacy rules may require it).
- Deleting twice returns `404` (or an idempotent `204`). Pick one and test it.

**2. Audit trail**
- Table `audit_log (id, entity_type, entity_id, action, old_value JSON, new_value JSON, actor, request_id, created_at)`.
- Actions: `created`, `updated`, `deleted`, `restored`.
- **Write the audit row in the same database transaction** as the change, so you never have a change without its record (or a record without its change).
- **Compute the diff** (only changed fields) to keep rows small. **Never log secrets** (passwords, tokens) or mask sensitive fields.
- Make it **append-only** (no update or delete endpoints, and database permissions that forbid it).
- Endpoint: `GET /audit?entity_type=user&entity_id=7` with **pagination**.
- Better at scale: an **outbox** or an event stream, and **database triggers** if you want to capture changes made outside the app.

**3. Rate limiting**
- A **middleware or dependency** that counts requests per **client key** (API key, user ID, or IP) and returns **`429 Too Many Requests`** with a **`Retry-After`** header.
- Choose an algorithm (**fixed window, sliding window, token bucket**). For a demo, a library such as `slowapi` (a wrapper over `limits`) gives "2 per minute" in one line. For several servers use **Redis** as the shared counter.
- **Order of checks:** rate limit first (cheap), then authentication, then the handler.
- **Demo:** call an endpoint three times in a minute and show the third returns `429`.

### Code sketch (FastAPI and SQLAlchemy)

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

### What the candidate did well

- **Planned before coding** (plan mode), read the plan, and listed what each requirement needs (new column, new table, query filters, new endpoints, tests).
- Chose **`is_deleted` style soft delete** with a restore path, an **audit table with entity type, entity ID, action, old and new values**, and a **way to view the audit records through an API** (because he could not open the database file).
- **Tested through the API docs page** in order: create, update, delete (then "user not found"), restore, and then showed the audit log with all four actions in order. The interviewer asked for the update check and the audit view, and the candidate delivered both.
- Reviewed the generated code and caught: reads must filter deleted rows, **uniqueness of a reused username**, **state leaking between tests**.

### What went weaker

- **Rate limit explanation:** asked "is it session-based or stored in the database? How does it work?" he said **"slow API is something I heard for the first time"** about the library and read the code aloud without a clear answer. The correct answer: the library keeps **counters keyed by the client address in memory by default** (a shared **Redis** backend for several servers), checks them in a middleware, and raises a handler that returns `429`. **Before you demo generated code, read how each new library works.**
- **Database viewing:** he had "never opened a `.db` file". A SQLite file opens with the `sqlite3` command line, a desktop tool such as DB Browser, or a VS Code extension. Know one.
- **Slow start:** about 25 minutes passed before coding began (project talk plus the laptop switch).
- **Refactor left for later:** models and routes were mixed. State it as a conscious trade-off, or split them at the start.
- The **rate limit** was first added on a **demo endpoint**, not on the real user routes, and he noticed that himself and planned to add it to the APIs.

---

## About the role (what the interviewer said)

Writes **FastAPI applications** and builds **RAG pipelines for financial dashboards and operations** (reconciling invoices and reports). Needs: **RAG (document processing, chunking into vector databases), FastAPI, LangChain and LangGraph orchestration**.

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| No working AI tool at the start | Check the editor, subscription, and screen share 15 minutes before |
| Could not explain the rate-limit library | Read its README and one example before the call, then explain: key function, storage, window, response |
| Never opened the SQLite file | Learn `sqlite3 users.db` and `.tables`, `SELECT * FROM audit_log;` |
| Did not answer service-to-service authentication | JWT with issuer, audience and expiry, short-lived service tokens, pass the user identity |
| Long project story before coding | Keep the story to 5 minutes, leave time for the coding |
| `is_deleted` boolean | Prefer `deleted_at`, and handle unique constraints |
| Audit only logs actions | Add actor, request ID, same-transaction write, append-only |

## Common mistakes

- Forgetting the deleted filter in one endpoint (deleted rows leak).
- A unique column that blocks reuse after soft delete, or none at all.
- Writing the audit row outside the transaction.
- Logging passwords or tokens in old and new values.
- Rate limiting by IP behind a proxy without reading the forwarded header.
- Rate limit counters in memory with several servers.
- Presenting generated code you cannot explain.
- Treating PUT and PATCH as the same.

## Practice questions (cover the answers, say them aloud)

1. SSE, WebSocket or polling for a 15-minute alert? Pick and defend.
2. Node or FastAPI for a new service? Your criteria.
3. How do two services authenticate each other and carry the user's identity?
4. PUT versus PATCH, and idempotency.
5. Design soft delete with unique emails. What index?
6. Design an audit table. What goes in, and what must never go in?
7. Why write the audit row in the same transaction?
8. Explain a rate limiter's key, storage and response. What changes for 5 servers?
9. How would you chunk invoices for a RAG pipeline?
10. Which checks do you do before demoing code an AI generated?
