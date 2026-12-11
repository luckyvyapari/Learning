# Backend Screen (Hinglish): FastAPI Order API, Event Queue Design, SQL Top Customers aur Auth: Quick Guide

Interview date: 2026-07-25. Tez revision. Poori explanation aur code: [hinglish long](../long/2026-07-25-backend-screen-fastapi-order-api-event-queue-sql-top-customers-and-auth-hinglish-long.md) | English: [quick](../../2026-07-25-backend-screen-fastapi-order-api-event-queue-sql-top-customers-and-auth/quick/2026-07-25-backend-screen-fastapi-order-api-event-queue-sql-top-customers-and-auth-quick.md)

Tags: python, node-backend-api, caching-queues-search, databases-sql, security-auth

## Main question
FastAPI mein 20 minute mein `POST /orders` banao (validate, JWT, errors, UUID, in-memory store, event publish). Plus SQL top five customers, auth methods, Kafka vs RabbitMQ aur order-to-inventory queue design.

**Ek line mein jawab:** **pehle core (Pydantic models, endpoint, JWT ke liye `Depends`, shared queue), unique event ID ke saath idempotent consumer, cap ke saath retry phir DLQ, SQL ke liye inner join plus `created_at >= NOW() - INTERVAL '30 days'`.**

## Code chhote mein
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

| # | Sawal | Chhota jawab |
|---|---|---|
| 1 | Bahut badi orders table optimize? | `(customer_id, created_at)` index, rare status par partial index, `EXPLAIN`, keyset pagination |
| 2 | FastAPI validate kaise karta hai? | Pydantic models, kharab input par 422 |
| 3 | Route kaise protect karein? | `Depends` function jo JWT decode kare, fail par 401 |
| 4 | Status codes? | 201 created, 401 kharab token, 403 galat owner, 422 kharab body |
| 5 | Kafka vs RabbitMQ? | Kafka: replayable partitioned log, streaming. RabbitMQ: task queue, ack aur retry |
| 6 | JWT vs API key vs OAuth? | Stateless user token. Client app ki identity. Delegated permission |
| 7 | Yahan inner vs right join? | Inner. Sirf us period mein orders wale customers |
| 8 | Duplicate processing kaise rokein? | Database mein unique `event_id`, sirf cache nahi |
| 9 | Retry design? | Backoff, max teen tries, phir DLQ aur alert |
| 10 | Outbox pattern? | Event ko order ke saath ek transaction mein save, baad mein publish |

## Kya galat gaya
- Zyada plan kiya, poora handler nahi.
- Syntax yaad karne mein time gaya.
- Right join aur 30-din filter nahi.
- Kafka vs RabbitMQ halka.

## 10 second mein words
- **Idempotent:** same message do baar, same result.
- **DLQ:** failed messages ki parking jagah.
- **Outbox:** event data ke saath saved.
- **Keyset pagination:** aakhri dekhi row ke baad se aage.
- **Partial index:** sirf kuch rows ka index.

## Zor se bolne ke rules
1. Pehle core, baad mein extras.
2. Jo khatam na ho use stub karo.
3. Syntax lagbhag, structure exact.
4. Duplicate guard database mein.
5. 30-din ka filter yaad karo.
6. Bolo kya use nahi kiya, phir model batao.

## Mistakes jo avoid karni hain
- Har request par ek queue object.
- Token check, owner check nahi.
- Sirf cache wala duplicate guard.
- Bada `OFFSET`.
- Ghadi se aage plan karna.
