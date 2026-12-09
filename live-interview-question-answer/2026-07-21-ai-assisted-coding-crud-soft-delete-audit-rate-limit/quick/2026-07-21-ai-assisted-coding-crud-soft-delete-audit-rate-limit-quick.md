# AI-Assisted Coding Round: FastAPI CRUD with Soft Delete, Audit Trail and Rate Limit: Quick Guide

Interview date: 2026-07-21. Fast revision. Full explanation and code: [2026-07-21-ai-assisted-coding-crud-soft-delete-audit-rate-limit-long.md](../long/2026-07-21-ai-assisted-coding-crud-soft-delete-audit-rate-limit-long.md).

Tags: node-backend-api, databases-sql, engineering-practices, security-auth

## Main question
Build a FastAPI CRUD app with an AI tool, then add **soft delete, an audit trail and rate limiting** live. Also: SSE vs polling, Node vs FastAPI, PUT vs PATCH.

**Answer in one line:** `deleted_at` filtered in one place, an append-only **audit table written in the same transaction**, a **middleware limiter** keyed by client returning `429`, planned first and tested through the API docs.

## Three requirements in short
- **Soft delete:** `deleted_at`, filter in one helper, restore endpoint, **partial unique index** on active rows.
- **Audit:** `entity_type, entity_id, action, old_value, new_value, actor, created_at`. Same transaction. Append-only. No secrets. Paginated read API.
- **Rate limit:** key (user, API key or IP), window algorithm, `429` plus `Retry-After`. Redis for many servers.

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | SSE vs polling? | Polling wastes load on a 15-minute cycle. SSE pushes only on change, one HTTP connection, auto reconnect. WebSocket only for two-way. Use Redis pub/sub across servers |
| 2 | Node or FastAPI? | Node for I/O and cron. FastAPI for AI and agent services (Python ecosystem, Pydantic) |
| 3 | Service-to-service auth? | JWT with issuer, audience, expiry. Short-lived service tokens (client credentials or mTLS). Pass user identity. Secrets manager |
| 4 | PUT vs PATCH? | PUT replaces the whole resource. PATCH changes given fields. Both aim for idempotent results |
| 5 | Why Lambda? | Independent endpoints, no servers, low cost when small, no cron upkeep |
| 6 | Rate limiter: session or database? | Counters keyed by client, in memory by default. Shared Redis for several servers. Middleware raises a handler returning `429` |
| 7 | Soft delete pitfalls? | Forgotten filters, unique constraint after delete, retention, restore rules |
| 8 | RAG role needs? | Parse, clean, chunk with overlap, embed, vector store with metadata, retrieve and rerank, cite, evaluate. FastAPI. LangChain and LangGraph |

## What went wrong in the interview
- No AI tool on the first laptop, switched machines.
- Could not explain the rate-limit library.
- Never opened the SQLite file.
- No answer on service-to-service auth.
- About 25 minutes before coding started.

## Words in 10 seconds
- **Soft delete:** mark, do not remove.
- **Audit trail:** who changed what, when.
- **429:** too many requests.
- **Idempotent:** same request, same end state.
- **Semantic cache:** reuse answers for similar questions.

## Say-it-aloud rules
1. Test the tool and screen share early.
2. Plan first, then build.
3. Read the new library before demoing it.
4. Show the audit log after every action.
5. Keep the project story short.
6. Know how to open the database.

## Mistakes to avoid
- One endpoint missing the deleted filter.
- Audit write outside the transaction.
- Secrets in audit values.
- In-memory limiter on many servers.
- Demoing code you cannot explain.
- PUT and PATCH confused.
