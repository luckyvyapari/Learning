# Full Stack Engineer: Software Development, Fintech interview (2026-05-26)

> Auto-generated study guide. Quick version: [2026-05-26-full-stack-engineer-software-development-fintech-DYzTmxxiFJC-quick](../quick/2026-05-26-full-stack-engineer-software-development-fintech-DYzTmxxiFJC-quick.md)

## Main Question

How would you design a highly scalable notification system?

## Cross Questions

### 1. What is the overall architecture for handling internal and external notifications?

**In easy words:** This asks how to structure the service so that it can handle many different types of messages (internal/external) without breaking down, using modern architectural patterns.

**Technical answer:** The system must adopt a microservices architecture. The core components include an Ingestion API layer that accepts requests from various sources (producers). This feeds into an asynchronous message queue (like Kafka), which decouples the sending process from the delivery mechanism. Specialized worker services (e.g., Email Worker, SMS Worker) consume messages from the queue and handle the actual dispatching to specific channels. The Processing Engine is responsible for validating data, resolving templates using variables, and applying recipient logic.

### 2. Why use a message queue like Kafka for scaling?

**In easy words:** The interviewer wants to know why an asynchronous messaging system is better than direct API calls when dealing with high volumes of messages.

**Technical answer:** Kafka provides high throughput, fault tolerance, and guaranteed message ordering. By using it, we decouple the producers (the services generating notifications) from the consumers (the workers sending the emails/SMS). This allows multiple specialized consumer groups to read from the same topic simultaneously without affecting each other's performance, making the system highly resilient and scalable under peak load.

### 3. How should template rendering be handled in a distributed system?

**In easy words:** This question tests knowledge of where to perform complex logic (like filling out placeholders in an email) to avoid performance issues or inconsistencies.

**Technical answer:** Template rendering must be centralized and consistent. Ideally, the application layer should pass raw data and template IDs to a dedicated Template Service. This service resolves the template variables and ensures consistency across all downstream workers. If rendering is done incorrectly (e.g., in multiple places), it can lead to system failures or incorrect output. The goal is to pre-process complex logic before dispatching.

### 4. What are the key considerations for data persistence (saving messages)?

**In easy words:** The interviewer wants to know if it's better to save the raw message or the fully processed, ready-to-send version.

**Technical answer:** There is a trade-off between saving raw data and pre-processing it. Saving raw data (the full payload) offers maximum flexibility for auditing and future changes but increases downstream processing complexity. Pre-rendering the template at an earlier stage (e.g., before passing it to the worker) improves performance by reducing computation load on the workers, but sacrifices some flexibility. The best approach is often saving a structured event record that contains both the raw payload and key metadata for auditability.

### 5. How should rate limiting be implemented?

**In easy words:** This is a security question asking where to place limits on how many requests can come in, preventing abuse or overload.

**Technical answer:** Rate limiting must be applied at multiple layers for robust protection. First, implement basic throttling at the API Gateway level (e.g., IP-based). Second, apply granular rate limits at the service layer to manage resource consumption per user or client ID. Finally, specialized workers may require internal rate limiting if they interact with external APIs that have strict quotas (like SMS providers).

### 6. How do you handle data validation and schema changes?

**In easy words:** This asks how the system ensures that all incoming messages are valid and that the structure of the data doesn't break when requirements change.

**Technical answer:** Validation should occur at multiple points: the Ingestion API must validate basic payload structure, while the Processing Engine validates business logic (e.g., checking if a user is opted-in). To manage schema evolution in Kafka, using a Schema Registry is crucial. This registry enforces compatibility rules, ensuring that producers cannot write data that breaks existing consumer services.

