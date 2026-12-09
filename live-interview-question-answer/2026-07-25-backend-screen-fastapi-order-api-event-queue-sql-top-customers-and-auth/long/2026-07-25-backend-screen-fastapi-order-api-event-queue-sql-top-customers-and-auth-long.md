# Backend Screen: FastAPI Order API, Event Queue Design, SQL Top Customers and Auth: Long Guide

Interview date: 2026-07-25. A 46-minute **proctored technical screening** (a hosted platform that warns you to stay on one browser tab and tracks eye movement). The interviewer said the topics were **Python, system design, software architecture, Postgres and Angular**. The candidate had six years of experience in a full-stack role (React, Node, Python), and said up front that he was **not strong in Angular**. The questions were scattered: a table-optimization question, a **FastAPI order endpoint** (20 minutes), Kafka vs RabbitMQ, Angular forms, **JWT vs API keys vs OAuth**, an **SQL top-five query**, and a **pseudo-code design for an order service with a queue** (the last 6 minutes).

Tags: python, node-backend-api, caching-queues-search, databases-sql, security-auth

Quick version for revision: [2026-07-25-backend-screen-fastapi-order-api-event-queue-sql-top-customers-and-auth-quick.md](../quick/2026-07-25-backend-screen-fastapi-order-api-event-queue-sql-top-customers-and-auth-quick.md)

How to read this guide: each section has **What it really asks** (easy words), **A strong answer**, and **What the candidate did / what to add**.

---

## Words you need

| Word | Easy meaning |
|---|---|
| **Index** | A structure that finds rows without scanning the whole table |
| **Composite index** | One index over several columns, in a fixed order |
| **Pydantic model** | A class that validates incoming data in FastAPI |
| **Dependency (FastAPI)** | A function FastAPI runs before your handler, for example to check a token |
| **JWT** | A signed token that carries claims, so the server needs no session |
| **Idempotency key** | A unique ID that makes a repeated request safe |
| **DLQ** | Dead-letter queue: where messages go after too many failed tries |
| **Outbox pattern** | Save the event in the same database transaction, then publish it later |

---

## Part 1: "How can we optimize this table?"

The prompt: an **orders table** with a **big serial primary key** and **millions of rows**.

### What it really asks

"Do you pick indexes from **how the table is queried**, not by guess?"

### A strong answer

1. **Ask how it is read.** Typical reads: "orders of one customer, newest first" and "orders by status for an admin screen".
2. **Index for those reads:**
   - `(customer_id, created_at DESC)` for the customer order list. This serves the filter and the sort in one index.
   - `status` alone has few distinct values, so use a **partial index** if one value is rare, for example `WHERE status = 'pending'`.
3. **Check with `EXPLAIN (ANALYZE)`** that the index is used.
4. **Use keyset pagination** (`WHERE created_at < :last`), not large `OFFSET`.
5. **At very large size:** partition by date, archive old rows, add a read replica for reports.
6. **Cost to say:** each index slows writes and uses space.

**What the candidate said:** index on **customer ID** (because the user orders page filters by customer) and maybe **status** (for the admin). The reasoning was fine; **add the composite order, the partial index and `EXPLAIN`.**

---

## Part 2: The FastAPI order endpoint (the main task)

### The task

Build `POST /orders` with: a **validated request** (customer ID and a list of items), **JWT protection**, **proper error handling**, **a clean structure**, a **generated unique order ID**, **orders stored in memory**, and an **event published to a message queue**. Twenty minutes. The code could not be run, only shown.

### What the candidate did

He planned aloud for a long time, listed the requirements twice, tried to recall syntax from memory ("we usually write code with AI now"), built the models, then described JWT and the queue in words. **He ran out of time with no complete handler.** The interviewer said twice: **"prioritize what you are clear about, do the quick things first."**

### A strong solution (about 50 lines)

```python
import uuid
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
import jwt  # PyJWT

SECRET, ALGO = "change-me", "HS256"
app = FastAPI()
bearer = HTTPBearer()
ORDERS: dict[str, dict] = {}              # in-memory store (the task allows it)

class Item(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0, le=1000)

class OrderRequest(BaseModel):
    customer_id: int = Field(gt=0)
    items: list[Item] = Field(min_length=1)

class OrderResponse(BaseModel):
    order_id: str
    customer_id: int
    items: list[Item]
    status: str

class EventQueue:                          # stands in for Kafka or RabbitMQ
    def __init__(self): self.events: list[dict] = []
    def publish(self, event: dict): self.events.append(event)

queue = EventQueue()                       # one shared instance, not one per request

def current_user(cred: HTTPAuthorizationCredentials = Depends(bearer)) -> dict:
    try:
        return jwt.decode(cred.credentials, SECRET, algorithms=[ALGO])
    except jwt.PyJWTError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired token")

@app.post("/orders", response_model=OrderResponse, status_code=201)
def create_order(body: OrderRequest, user: dict = Depends(current_user)):
    order_id = str(uuid.uuid4())
    order = {"order_id": order_id, "customer_id": body.customer_id,
             "items": [i.model_dump() for i in body.items], "status": "created"}
    ORDERS[order_id] = order
    queue.publish({"event": "order.created", "order_id": order_id})
    return order
```

**Why each part:**
- **Pydantic** validates the body and returns **422** with details for you. No hand-written checks.
- **`Depends(current_user)`** is the FastAPI way to protect an endpoint. A bad token gives **401**.
- **One shared queue object**, created once.
- **Order of work:** validate, authorize, create, store, publish, return. Return **201**.
- **Extras to mention:** a global exception handler for unexpected errors (**500** without leaking details), logging with a request ID, checking that the token's user may order for that `customer_id` (**403** otherwise), and **splitting the project** into `routers/`, `schemas/`, `services/`.

### How to win the time-boxed task

1. **Minute 0 to 2:** say the plan in four lines. Do not re-read the prompt aloud twice.
2. **Write the working core first** (models plus the endpoint). Then add auth, then the queue, then error handling.
3. **Say "syntax may be slightly off"** once, and keep going. Interviewers judge structure and decisions, not memorized imports.
4. **Keep the clock in view.** If you have 5 minutes left, **stub** the rest with a comment and say what it would do.

---

## Part 3: Concept questions

### Cross Question 1: "RabbitMQ vs Kafka?"

**What it really asks:** "Do you choose a broker by the job?"

**A strong answer:**

| | RabbitMQ | Kafka |
|---|---|---|
| Model | Smart broker, **queues and exchanges**; messages are **removed after ack** | **Distributed log**; messages are **kept** and read by offset |
| Best for | **Task queues**, routing, per-message ack and retry, low volume | **Event streaming**, very high throughput, replay, many readers |
| Ordering | Per queue | Per partition |
| Scaling | Adds consumers; a cluster is harder to scale for throughput | Add partitions and brokers |
| Replay | Not by default | Yes, by design |

**Rule:** background jobs with retries use RabbitMQ (or a simpler queue); event streams, analytics and replay use Kafka. The candidate said Kafka is "enterprise" and "like a distributed ledger", and that he had **not used RabbitMQ**. **Say what you have not used, then give the model difference above.** "Ledger" is loose wording; "a replayable, partitioned log" is the accurate phrase.

### Cross Question 2: "Template-driven vs reactive forms (Angular)?"

The candidate did not know and moved on, which is acceptable. A short answer: **template-driven forms** keep the logic **in the HTML template** (with `ngModel`), good for **simple forms**. **Reactive forms** define the form model **in the component class** (`FormGroup`, `FormControl`), are **easier to test, validate dynamically and scale** for complex forms.

### Cross Question 3: "When do you use JWT, API keys or OAuth?"

**A strong answer:**

| Method | What it is | Use when |
|---|---|---|
| **JWT** | A **signed token** with claims; the server checks the signature, no session lookup | **Stateless** user sessions across services. Cost: **hard to revoke** before expiry, so keep it short-lived and use refresh tokens |
| **API key** | A **long random string** that identifies a **client app** | **Server-to-server** access, simple public APIs. Store hashed, rotate, scope per key |
| **OAuth 2.0** | A **delegation protocol**: a user allows an app to act on their account **without sharing the password** | **Third-party access** ("sign in with X", read my calendar). It issues tokens (often JWTs) |

The candidate's "JWT is stateless", "API keys identify access to a third-party tool" and "OAuth is a middle man between client and server" were close. **Fix:** OAuth is about **delegated permission**, and JWT is a **token format** that OAuth may use.

---

## Part 4: SQL: top five customers in the last 30 days

> Tables `customers(id, name)` and `orders(id, customer_id, amount, created_at)`. Return the **top five customers by total amount purchased in the last 30 days**.

```sql
SELECT c.id, c.name, SUM(o.amount) AS total_amount
FROM customers c
JOIN orders o ON o.customer_id = c.id
WHERE o.created_at >= NOW() - INTERVAL '30 days'     -- Postgres
GROUP BY c.id, c.name
ORDER BY total_amount DESC
LIMIT 5;
```

**What to say:** filter **before** grouping, group by the customer, sum, sort descending, limit. Ties: add a second sort key such as `c.id`. Index `orders(created_at, customer_id)` or `(customer_id, created_at)` depending on the workload. Other dialects: `DATE_SUB(NOW(), INTERVAL 30 DAY)` in MySQL.

**What the candidate did:** the **plan was right** (join, group, sum, sort, limit) but he used a **right join** (an **inner join** is correct, because customers with no orders in the period must not appear) and **could not write the 30-day condition**. He knew he needed `created_at` but not how to express "30 days ago". **Memorize `created_at >= NOW() - INTERVAL '30 days'`.**

---

## Part 5: Pseudo-code design: order service with a queue

> Order service publishes an event. Another service consumes it and updates **inventory**. Requirements: **retry on failure**, **prevent duplicate processing**, **producer and consumer logic**. Pseudo-code only.

### A strong design

```text
Order service (producer)
  POST /orders -> in one DB transaction:
     insert order (status=created)
     insert outbox row {event_id (uuid), type=order.created, payload}
  Outbox publisher (loop) -> publish rows to the queue -> mark sent

Inventory service (consumer)
  receive message
  if processed_events has event_id: ack and return        # idempotency
  try:
     in one transaction: decrement stock, insert processed_events(event_id)
     ack
  except TemporaryError:
     retry with backoff (1s, 5s, 30s), max 3 tries
  except after max tries:
     send to DLQ + alert; ack the original
```

**Why:**
- **Outbox** guarantees "order saved" and "event will be sent" **happen together**, without a lost event.
- **Idempotency:** a **unique constraint on `event_id`** in `processed_events` makes a duplicate delivery harmless (queues deliver **at least once**).
- **Retry** with **backoff and a cap**, then **DLQ** so one bad message does not block the queue.
- **Consumer** can be a **separate worker** (for example a Celery worker or a Kafka consumer group).

**What the candidate said:** DB models for the order and stock, an event queue class with producer and consumer, **idempotency using the UUID plus a cache**, **retry through a worker with limited tries** and a **DLQ**. **Good instincts.** Improve it with the **outbox** and the **database unique constraint** (a cache can expire, a constraint cannot).

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| 20-minute coding task ended without a working handler | Core first, extras after; stub what you cannot finish |
| Long recall of syntax | Say "approximately" and move on; structure matters more |
| Right join in the SQL | Inner join for "customers with orders"; memorize the 30-day filter |
| Kafka vs RabbitMQ shallow | Memorize the model difference table |
| OAuth described as a "middle man" | Delegated permission without sharing the password |
| Angular unknown | Say so at the start (he did), and give a one-line answer |

## Common mistakes

- Planning for ten minutes in a 20-minute task.
- A new queue object per request.
- Checking the token but not whether the user owns the resource.
- A cache as the only duplicate guard.
- Inner vs right join mix-ups; filtering after grouping with `HAVING` when `WHERE` is right.
- Large `OFFSET` pagination.

## Practice questions (cover the answers, say them aloud)

1. How would you index an orders table with millions of rows, and why?
2. Write `POST /orders` in FastAPI with validation and JWT in under 15 minutes.
3. What status codes do bad input, bad token and wrong owner return?
4. Kafka or RabbitMQ for a job queue? For an event stream?
5. JWT vs API key vs OAuth: when each?
6. Write the top-five-customers query for the last 30 days.
7. Why an inner join and not a right join?
8. How do you stop a message being processed twice?
9. What is the outbox pattern and what problem does it solve?
10. When do you send a message to a DLQ?
