# Backend Screen: FastAPI Order API, Event Queue Design, SQL Top Customers and Auth: Quick Guide

Interview date: 2026-07-25. Fast revision. Full explanation and code: [2026-07-25-backend-screen-fastapi-order-api-event-queue-sql-top-customers-and-auth-long.md](../long/2026-07-25-backend-screen-fastapi-order-api-event-queue-sql-top-customers-and-auth-long.md).

Tags: python, node-backend-api, caching-queues-search, databases-sql, security-auth

## Main question
Build `POST /orders` in FastAPI in 20 minutes (validate, JWT, errors, UUID, in-memory store, publish event). Plus SQL top five customers, auth methods, Kafka vs RabbitMQ and an order-to-inventory queue design.

**Answer in one line:** **core first (Pydantic models, endpoint, `Depends` for JWT, shared queue), idempotent consumer with a unique event ID, retry with a cap then DLQ, inner join plus `created_at >= NOW() - INTERVAL '30 days'` for SQL.**

## Code in short
```python
@app.post("/orders", response_model=OrderResponse, status_code=201)
def create_order(body: OrderRequest, user=Depends(current_user)):
    oid = str(uuid.uuid4()); ORDERS[oid] = {...}
    queue.publish({"event":"order.created","order_id":oid}); return ORDERS[oid]
```
```sql
SELECT c.id,c.name,SUM(o.amount) t FROM customers c JOIN orders o ON o.customer_id=c.id
WHERE o.created_at >= NOW() - INTERVAL '30 days' GROUP BY c.id,c.name ORDER BY t DESC LIMIT 5;
```

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | Optimize a huge orders table? | Index `(customer_id, created_at)`, partial index on rare status, `EXPLAIN`, keyset pagination |
| 2 | How does FastAPI validate? | Pydantic models, 422 on bad input |
| 3 | How to protect a route? | `Depends` function that decodes the JWT, 401 on failure |
| 4 | Status codes? | 201 created, 401 bad token, 403 wrong owner, 422 bad body |
| 5 | Kafka vs RabbitMQ? | Kafka: replayable partitioned log, streaming. RabbitMQ: task queue, ack and retry |
| 6 | JWT vs API key vs OAuth? | Stateless user token. Client app identity. Delegated permission |
| 7 | Inner vs right join here? | Inner. Only customers with orders in the period |
| 8 | Prevent duplicate processing? | Unique `event_id` in the database, not only a cache |
| 9 | Retry design? | Backoff, max three tries, then DLQ and alert |
| 10 | Outbox pattern? | Save the event with the order in one transaction, publish later |

## What went wrong
- Over-planned, no complete handler.
- Spent time recalling syntax.
- Right join and no 30-day filter.
- Shallow Kafka vs RabbitMQ.

## Words in 10 seconds
- **Idempotent:** same message twice, same result.
- **DLQ:** parking place for failed messages.
- **Outbox:** event saved with the data.
- **Keyset pagination:** continue after the last seen row.
- **Partial index:** index only some rows.

## Say-it-aloud rules
1. Core first, extras later.
2. Stub what you cannot finish.
3. Syntax approximately, structure exactly.
4. Duplicate guard in the database.
5. Memorize the 30-day filter.
6. Say what you have not used, then give the model.

## Mistakes to avoid
- One queue object per request.
- Token checked, owner not checked.
- Cache-only duplicate guard.
- Large `OFFSET`.
- Planning past the clock.
