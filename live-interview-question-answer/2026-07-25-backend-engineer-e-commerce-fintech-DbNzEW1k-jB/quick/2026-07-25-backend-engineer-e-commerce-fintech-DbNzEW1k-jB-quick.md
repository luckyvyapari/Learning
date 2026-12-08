# Backend Engineer: E-Commerce, Fintech interview (2026-07-25)

> Quick revision. Full version: [2026-07-25-backend-engineer-e-commerce-fintech-DbNzEW1k-jB-long](../long/2026-07-25-backend-engineer-e-commerce-fintech-DbNzEW1k-jB-long.md)

**Main question:** How would you design and build a robust API for managing customer orders?

1. **Designing the overall structure of an order management API.**: Use FastAPI's dependency injection for clean separation of concerns.
2. **How do you handle data modeling and validation?**: Use Pydantic models for strict input/output schema enforcement.
3. **What are the differences between Kafka and RabbitMQ?**: Kafka = Event Streaming/Logging; RabbitMQ = Task Queue/Routing.
4. **How do you handle distributed transactions when processing an order?**: Use the Outbox Pattern and Idempotency Keys for reliable distributed transactions.
5. **When should you use JWTs versus API Keys?**: JWT = Stateless User Auth; API Key = Service/Client Credential.
6. **How do you write a query to find top customers by purchase amount?**: Use JOIN, WHERE (date filter), GROUP BY, ORDER BY, LIMIT.
