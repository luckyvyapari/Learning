# Backend Engineer: E-Commerce, Fintech interview (2026-07-25)

> Auto-generated study guide. Quick version: [2026-07-25-backend-engineer-e-commerce-fintech-DbNzEW1k-jB-quick](../quick/2026-07-25-backend-engineer-e-commerce-fintech-DbNzEW1k-jB-quick.md)

## Main Question

How would you design and build a robust API for managing customer orders?

## Cross Questions

### 1. Designing the overall structure of an order management API.

**In easy words:** This asks how you organize all the parts of your code—the endpoints, the data validation, and the core logic—to make sure the system is clean and scalable.

**Technical answer:** The architecture should leverage FastAPI's dependency injection system to separate concerns. We must define clear layers: a router layer for endpoint definitions, a service layer containing business logic (e.g., checking inventory), and a repository layer handling database interactions. Data validation must be strictly enforced using Pydantic models for both incoming request payloads and outgoing response schemas. Error handling should use centralized custom HTTP exceptions to ensure consistent API responses.

### 2. How do you handle data modeling and validation?

**In easy words:** You need to define exactly what the order data looks like (what fields it has) and ensure that any incoming data matches this structure.

**Technical answer:** Data models should be defined using Pydantic for schema enforcement, which provides automatic type checking and serialization. For persistence, SQLAlchemy is ideal for defining ORM base classes. It is crucial to define separate schemas: one for the request body (input validation) and another for the response body (output structure). This ensures that even if the database model changes, the API contract remains stable.

### 3. What are the differences between Kafka and RabbitMQ?

**In easy words:** Both systems move messages between services, but they are designed for different jobs. One is better for high-volume logging, and the other is better for complex task routing.

**Technical answer:** Kafka is a distributed streaming platform optimized for high throughput, durable storage, and event sourcing. It functions as a commit log, allowing multiple consumers to read the same data stream independently over time. RabbitMQ is a traditional message broker that excels at complex routing patterns (like fanout or topic exchanges) and ensuring reliable task delivery between services in a queueing model.

### 4. How do you handle distributed transactions when processing an order?

**In easy words:** When an order is placed, multiple services (like inventory and payment) need to update their data. You must ensure that either *all* updates succeed or *none* of them happen.

**Technical answer:** The recommended pattern is the Transactional Outbox Pattern combined with event sourcing. Instead of calling downstream services directly, the core service writes an 'Order Created' event into a local outbox table within the same database transaction as saving the order record. A dedicated message relay then asynchronously reads this outbox and publishes the event to Kafka. Downstream services consume these events, using idempotency keys (like the unique Order UUID) to ensure they process each message exactly once.

### 5. When should you use JWTs versus API Keys?

**In easy words:** This is about how you prove who a user or application is. JWTs are good for stateless users, while API keys are better for external services.

**Technical answer:** JWT (JSON Web Tokens) are best suited for microservices and stateless authentication because the token itself contains all necessary claims (user ID, roles), eliminating the need for the server to manage session state. API Keys should be used when integrating with third-party systems or managing access at a service level where the key acts as a unique credential identifying an entire application or client.

### 6. How do you write a query to find top customers by purchase amount?

**In easy words:** You need to join the customer and order tables, filter the results for the last 30 days, group them by customer, sum up their spending, and then pick the top five.

**Technical answer:** The most efficient method involves using a Common Table Expression (CTE) or subquery to first filter records within the specified date range. Then, join this filtered set with the customer table, aggregate the total amount spent using `SUM()`, group by customer ID/name, and finally use `ORDER BY` combined with `LIMIT 5` to select the top results.

