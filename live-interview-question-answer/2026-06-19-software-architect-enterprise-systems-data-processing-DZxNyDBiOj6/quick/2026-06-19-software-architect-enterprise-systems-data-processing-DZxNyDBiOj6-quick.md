# Software Architect: Enterprise Systems, Data Processing interview (2026-06-19)

> Quick revision. Full version: [2026-06-19-software-architect-enterprise-systems-data-processing-DZxNyDBiOj6-long](../long/2026-06-19-software-architect-enterprise-systems-data-processing-DZxNyDBiOj6-long.md)

**Main question:** How do you design a highly scalable and resilient system?

1. **Designing high-throughput processing pipelines.**: Use an event-driven architecture with a dedicated message queue.
2. **Handling massive concurrent requests (thousands per second).**: Implement sharding, read replicas, and circuit breakers for resilience.
3. **Choosing between different message queues (e.g., Kafka vs RabbitMQ).**: Use Kafka for durable, ordered, multi-consumer event streams.
4. **Ensuring data integrity during processing (avoiding duplicates).**: Use unique keys and idempotency checks to prevent duplicate work.
5. **Concurrency models (Multithreading vs Multiprocessing vs AsyncIO).**: Threads (I/O), Processes (CPU), AsyncIO (Non-blocking I/O).
6. **Understanding the Global Interpreter Lock (GIL).**: The GIL limits Python to running only one thread's bytecode at a time.
7. **Choosing between web frameworks (e.g., FastAPI vs Flask).**: ASGI frameworks (FastAPI) are better than WSGI frameworks (Flask) for async I/O.
8. **Preventing AI model errors (hallucination).**: Use RAG, schema validation, and human review.
9. **Evaluating the performance of an AI system or model.**: Use standard metrics + human evaluation.
10. **Debugging frontend state issues (e.g., partial uploads).**: Check async promises, race conditions, and dev tools.
11. **Optimizing frontend rendering performance (preventing re-renders).**: Use component memoization to skip unnecessary re-renders.
12. **Handling data consistency when scaling with replication.**: Use caching and check for eventual consistency.
