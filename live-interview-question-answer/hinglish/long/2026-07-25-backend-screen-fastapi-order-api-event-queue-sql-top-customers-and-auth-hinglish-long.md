# Backend Screen (Hinglish): FastAPI Order API, Event Queue Design, SQL Top Customers aur Auth: Long Guide

English version: [long](../../2026-07-25-backend-screen-fastapi-order-api-event-queue-sql-top-customers-and-auth/long/2026-07-25-backend-screen-fastapi-order-api-event-queue-sql-top-customers-and-auth-long.md) | Quick: [hinglish quick](../quick/2026-07-25-backend-screen-fastapi-order-api-event-queue-sql-top-customers-and-auth-hinglish-quick.md)

Interview date: 2026-07-25. 46 minute ka **proctored technical screening** (hosted platform jo ek browser tab par rehne ki chetawani deta hai aur eye movement track karta hai). Interviewer ne kaha topics **Python, system design, software architecture, Postgres aur Angular** the. Candidate ke paas full-stack role mein chhe saal ka experience tha (React, Node, Python), aur usne shuru mein hi kaha ki woh **Angular mein strong nahi** hai. Sawal bikhre hue the: table-optimization sawal, **FastAPI order endpoint** (20 minute), Kafka vs RabbitMQ, Angular forms, **JWT vs API keys vs OAuth**, ek **SQL top-five query**, aur **queue ke saath order service ka pseudo-code design** (aakhri 6 minute).

Tags: python, node-backend-api, caching-queues-search, databases-sql, security-auth

## Guide kaise padhein
Har section mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer**, aur **Candidate ne kya kiya / kya jodna chahiye**.

---

## Words jo chahiye

| Word | Easy matlab |
|---|---|
| **Index** | Aisi structure jo poori table scan kiye bina rows dhoondhti hai |
| **Composite index** | Kai columns par ek index, fixed order mein |
| **Pydantic model** | Class jo FastAPI mein incoming data validate karti hai |
| **Dependency (FastAPI)** | Function jo FastAPI tumhare handler se pehle chalata hai, jaise token check karne ke liye |
| **JWT** | Signed token jo claims le jaata hai, isliye server ko session nahi chahiye |
| **Idempotency key** | Unique ID jo repeated request ko safe banati hai |
| **DLQ** | Dead-letter queue: bahut failed tries ke baad messages yahan jaate hain |
| **Outbox pattern** | Event ko usi database transaction mein save karo, baad mein publish karo |

---

## Part 1: "Is table ko kaise optimize karein?"

Prompt: **bade serial primary key** aur **millions of rows** wali **orders table**.

### Yeh asal mein kya poochta hai

"Kya tum indexes **table ke query hone ke tareeke** se chunte ho, andaze se nahi?"

### Ek strong answer

1. **Poochho kaise padhi jaati hai.** Typical reads: "ek customer ke orders, naye pehle" aur "admin screen ke liye status ke hisaab se orders".
2. **Un reads ke liye index:**
   - Customer order list ke liye `(customer_id, created_at DESC)`. Yeh filter aur sort ek hi index se serve karta hai.
   - Sirf `status` mein kam distinct values hote hain, isliye agar ek value rare ho to **partial index** use karo, jaise `WHERE status = 'pending'`.
3. `EXPLAIN (ANALYZE)` se **check karo** ki index use ho raha hai.
4. Bade `OFFSET` ki jagah **keyset pagination** (`WHERE created_at < :last`) use karo.
5. **Bahut bade size par:** date se partition, purani rows archive, reports ke liye read replica.
6. **Bolne layak cost:** har index writes dheeme karta hai aur jagah leta hai.

**Candidate ne kya kaha:** **customer ID** par index (kyunki user orders page customer se filter karta hai) aur shayad **status** (admin ke liye). Reasoning theek thi; **composite order, partial index aur `EXPLAIN` jodo.**

---

## Part 2: FastAPI order endpoint (main task)

### Task

`POST /orders` banao jisme: **validated request** (customer ID aur items ki list), **JWT protection**, **sahi error handling**, **saaf structure**, **generated unique order ID**, **memory mein stored orders**, aur **message queue mein publish hua event**. Bees minute. Code chalaya nahi ja sakta tha, sirf dikhana tha.

### Candidate ne kya kiya

Usne der tak zor se plan kiya, requirements do baar ginayi, syntax memory se yaad karne ki koshish ki ("hum aajkal AI se code likhte hain"), models banaye, phir JWT aur queue ko shabdon mein describe kiya. **Time khatam ho gaya, poora handler nahi bana.** Interviewer ne do baar kaha: **"jo clear hai usse prioritize karo, pehle quick cheezein karo."**

### Ek strong solution (lagbhag 50 lines)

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

**Har hissa kyun:**
- **Pydantic** body validate karta hai aur tumhare liye details ke saath **422** return karta hai. Haath se checks nahi.
- **`Depends(current_user)`** endpoint ko protect karne ka FastAPI tareeka hai. Kharab token par **401**.
- **Ek shared queue object**, ek baar banaya.
- **Kaam ka order:** validate, authorize, create, store, publish, return. **201** return karo.
- **Bolne layak extras:** unexpected errors ke liye global exception handler (details leak kiye bina **500**), request ID ke saath logging, token ka user us `customer_id` ke liye order kar sakta hai ya nahi check (warna **403**), aur project ko `routers/`, `schemas/`, `services/` mein **todna**.

### Time-boxed task kaise jeetein

1. **Minute 0 se 2:** plan chaar lines mein bolo. Prompt ko do baar zor se mat padho.
2. **Pehle kaam karne wala core likho** (models plus endpoint). Phir auth, phir queue, phir error handling.
3. **Ek baar bolo "syntax thoda off ho sakta hai"**, aur aage badho. Interviewers structure aur decisions judge karte hain, yaad kiye imports nahi.
4. **Ghadi nazar mein rakho.** Agar 5 minute bache hain to baaki ko comment ke saath **stub** karo aur bolo woh kya karega.

---

## Part 3: Concept sawal

### Cross Question 1: "RabbitMQ vs Kafka?"

**Candidate ne kya jawab diya:** Candidate ne kaha ki Kafka "enterprise" hai aur "distributed ledger jaisa" hai, aur maana ki usne RabbitMQ use nahi kiya hai.

**Yeh asal mein kya poochta hai:** "Kya tum broker ko kaam ke hisaab se chunte ho?"

**Ek strong answer:**

| | RabbitMQ | Kafka |
|---|---|---|
| Model | Smart broker, **queues aur exchanges**; messages **ack ke baad hata diye jaate hain** | **Distributed log**; messages **rakhe jaate hain** aur offset se padhe jaate hain |
| Best for | **Task queues**, routing, per-message ack aur retry, kam volume | **Event streaming**, bahut high throughput, replay, kai readers |
| Ordering | Per queue | Per partition |
| Scaling | Consumers jodo; throughput ke liye cluster scale karna mushkil | Partitions aur brokers jodo |
| Replay | Default mein nahi | Haan, design se |

**Rule:** retries wale background jobs RabbitMQ (ya simple queue) use karte hain; event streams, analytics aur replay Kafka.

**Farq / kya jodna hai:** "Ledger" dheela word tha; "replayable partitioned log" (Kafka) vs "smart broker/task queue with acks" (RabbitMQ) ka model difference bolna chahiye tha.

### Cross Question 2: "Template-driven vs reactive forms (Angular)?"

**Candidate ne kya jawab diya:** Candidate ko Angular forms ka difference nahi pata tha (pehle hi kaha tha ki Angular mein strong nahi hai) aur woh aage badh gaya.

**Ek strong answer:** **template-driven forms** logic ko **HTML template mein** rakhte hain (`ngModel` ke saath), **simple forms** ke liye achhe. **Reactive forms** form model ko **component class mein** define karte hain (`FormGroup`, `FormControl`), complex forms ke liye **test, dynamic validate aur scale** karna **aasaan** hai.

**Farq / kya jodna hai:** Honest rehna theek tha; bas 1-line summary (template HTML `ngModel` vs component-class `FormGroup`) yaad rakhni chahiye.

### Cross Question 3: "JWT, API keys ya OAuth kab use karte ho?"

**Candidate ne kya jawab diya:** Candidate ne JWT ko stateless token, API keys ko third-party access, aur OAuth ko client aur server ke beech "middle man" bataya.

**Ek strong answer:**

| Tareeka | Kya hai | Kab use karein |
|---|---|---|
| **JWT** | Claims wala **signed token**; server signature check karta hai, session lookup nahi | Services ke across **stateless** user sessions. Cost: expiry se pehle **revoke karna mushkil**, isliye chhota rakho aur refresh tokens use karo |
| **API key** | **Client app** ko pehchanne wali **lambi random string** | **Server-to-server** access, simple public APIs. Hashed store karo, rotate karo, har key ko scope do |
| **OAuth 2.0** | **Delegation protocol**: user app ko apne account par kaam karne deta hai **password share kiye bina** | **Third-party access** ("sign in with X", mera calendar padho). Yeh tokens (aksar JWTs) issue karta hai |

**Farq / kya jodna hai:** JWT aur API keys kareeb the; OAuth ko "middle man" bolne ke bajaye **delegated permission protocol** (bina password share kiye access dena, jo JWTs issue kar sakta hai) bolna chahiye.

---

## Part 4: SQL: pichhle 30 din ke top paanch customers

> Tables `customers(id, name)` aur `orders(id, customer_id, amount, created_at)`. **Pichhle 30 din mein kharide gaye total amount ke hisaab se top paanch customers** return karo.

```sql
SELECT c.id, c.name, SUM(o.amount) AS total_amount
FROM customers c
JOIN orders o ON o.customer_id = c.id
WHERE o.created_at >= NOW() - INTERVAL '30 days'     -- Postgres
GROUP BY c.id, c.name
ORDER BY total_amount DESC
LIMIT 5;
```

**Kya bolna hai:** grouping se **pehle** filter, customer se group, sum, descending sort, limit. Ties: `c.id` jaisa doosra sort key jodo. Workload ke hisaab se `orders(created_at, customer_id)` ya `(customer_id, created_at)` par index. Doosre dialects: MySQL mein `DATE_SUB(NOW(), INTERVAL 30 DAY)`.

**Candidate ne kya kiya:** **plan sahi tha** (join, group, sum, sort, limit) lekin usne **right join** use kiya (**inner join** sahi hai, kyunki us period mein bina orders ke customers nahi dikhne chahiye) aur **30-din ki condition likh nahi paya**. Use pata tha `created_at` chahiye lekin "30 din pehle" kaise express karein nahi pata. **`created_at >= NOW() - INTERVAL '30 days'` yaad karo.**

---

## Part 5: Pseudo-code design: queue ke saath order service

> Order service ek event publish karti hai. Doosri service use consume karke **inventory** update karti hai. Requirements: **failure par retry**, **duplicate processing rokna**, **producer aur consumer logic**. Sirf pseudo-code.

### Ek strong design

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

**Kyun:**
- **Outbox** guarantee karta hai ki "order saved" aur "event bheja jaayega" **saath hote hain**, bina event kho gaye.
- **Idempotency:** `processed_events` mein `event_id` par **unique constraint** duplicate delivery ko harmless banata hai (queues **at least once** deliver karti hain).
- **Backoff aur cap** ke saath **retry**, phir **DLQ** taaki ek kharab message queue ko block na kare.
- **Consumer** **alag worker** ho sakta hai (jaise Celery worker ya Kafka consumer group).

**Candidate ne kya kaha:** order aur stock ke DB models, producer aur consumer wali event queue class, **UUID plus cache se idempotency**, **limited tries ke saath worker ke zariye retry** aur **DLQ**. **Achhe instincts.** **Outbox** aur **database unique constraint** se behtar karo (cache expire ho sakta hai, constraint nahi).

---

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| 20-minute coding task bina kaam karne wale handler ke khatam | Pehle core, baad mein extras; jo khatam na ho use stub karo |
| Syntax yaad karne mein der | "Lagbhag" bolo aur aage badho; structure zyada matter karta hai |
| SQL mein right join | "Orders wale customers" ke liye inner join; 30-din ka filter yaad karo |
| Kafka vs RabbitMQ halka | Model farq table yaad karo |
| OAuth "middle man" bataya | Password share kiye bina delegated permission |
| Angular nahi pata | Shuru mein bolo (usne bola), aur ek line ka jawab do |

## Common mistakes

- 20-minute task mein das minute plan karna.
- Har request ke liye naya queue object.
- Token check karna lekin yeh nahi ki user resource ka maalik hai.
- Sirf cache se duplicate guard.
- Inner vs right join mix-ups; jab `WHERE` sahi ho tab grouping ke baad `HAVING` se filter.
- Bade `OFFSET` pagination.

## Practice questions (jawab dhako, zor se bolo)

1. Millions of rows ki orders table ko kaise index karoge, aur kyun?
2. Validation aur JWT ke saath 15 minute mein FastAPI mein `POST /orders` likho.
3. Kharab input, kharab token aur galat owner par kaun se status codes milte hain?
4. Job queue ke liye Kafka ya RabbitMQ? Event stream ke liye?
5. JWT vs API key vs OAuth: kab kaun sa?
6. Pichhle 30 din ke top-five-customers ki query likho.
7. Right join ki jagah inner join kyun?
8. Message ko do baar process hone se kaise rokte ho?
9. Outbox pattern kya hai aur kaun si problem solve karta hai?
10. Message ko DLQ mein kab bhejte ho?
