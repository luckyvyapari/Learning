# Full Stack Engineer: Software Development, Fintech interview (2026-05-26)

> Quick revision. Full version: [2026-05-26-full-stack-engineer-software-development-fintech-DYzTmxxiFJC-long](../long/2026-05-26-full-stack-engineer-software-development-fintech-DYzTmxxiFJC-long.md)

**Main question:** How would you design a highly scalable notification system?

1. **What is the overall architecture for handling internal and external notifications?**: Use microservices + async queues (Kafka) for decoupling.
2. **Why use a message queue like Kafka for scaling?**: Kafka ensures high throughput and decouples services for resilience.
3. **How should template rendering be handled in a distributed system?**: Centralize template rendering to ensure consistency and prevent failure points.
4. **What are the key considerations for data persistence (saving messages)?**: Balance flexibility (raw data) vs. performance (pre-rendering).
5. **How should rate limiting be implemented?**: Implement rate limiting at API Gateway, Service Layer, and Worker level.
6. **How do you handle data validation and schema changes?**: Use a Schema Registry and validate at multiple points (API/Processing Engine).
