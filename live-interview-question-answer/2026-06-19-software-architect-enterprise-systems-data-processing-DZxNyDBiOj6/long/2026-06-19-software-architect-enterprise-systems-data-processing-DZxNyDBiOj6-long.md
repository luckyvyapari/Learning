# Software Architect: Enterprise Systems, Data Processing interview (2026-06-19)

> Auto-generated study guide. Quick version: [2026-06-19-software-architect-enterprise-systems-data-processing-DZxNyDBiOj6-quick](../quick/2026-06-19-software-architect-enterprise-systems-data-processing-DZxNyDBiOj6-quick.md)

## Main Question

How do you design a highly scalable and resilient system?

## Cross Questions

### 1. Designing high-throughput processing pipelines.

**In easy words:** When many files need background work (like OCR) at high speed, how should the components talk to each other?

**Technical answer:** The architecture must be event-driven and decoupled. The workflow involves a client uploading raw data to object storage. The API gateway receives the file path and publishes a message containing metadata to a durable message queue (e.g., Kafka). Dedicated worker services consume these messages, fetch the files from object storage, perform the processing, and finally write the structured results to the database. This pattern ensures that components operate independently and can scale horizontally.

### 2. Handling massive concurrent requests (thousands per second).

**In easy words:** If your system is constantly receiving thousands of requests, how do you prevent it from crashing or failing?

**Technical answer:** System resilience requires implementing circuit breakers and bulkheads to isolate failures. To handle high write throughput, the database must be partitioned (sharded) based on a logical key. For reads, read replicas should be used. Furthermore, all critical operations must implement idempotency checks using unique keys or transaction IDs to prevent duplicate processing if retries occur.

### 3. Choosing between different message queues (e.g., Kafka vs RabbitMQ).

**In easy words:** When choosing a system to manage messages, what are the key differences in how they handle massive volumes of data?

**Technical answer:** The choice depends on the use case: RabbitMQ is excellent for complex routing and transient task queues. However, if the requirement is high-throughput event streaming (event sourcing), Kafka is superior. Kafka uses a log-based architecture that guarantees message ordering, durability, and allows multiple independent consumers to read the same data stream without affecting others, making it ideal for massive scale.

### 4. Ensuring data integrity during processing (avoiding duplicates).

**In easy words:** How do you make sure that if a document is processed multiple times due to failure or retries, the system doesn't count it twice?

**Technical answer:** This requires implementing idempotency. The best practice is to use a unique identifier (a composite key like Document ID + File Hash) that must be checked against the database before any processing begins. Alternatively, using version numbers or transaction IDs ensures that only the first successful attempt's state change is committed.

### 5. Concurrency models (Multithreading vs Multiprocessing vs AsyncIO).

**In easy words:** What are the differences between running code using threads, processes, or asynchronous methods?

**Technical answer:** Multithreading uses shared memory within a single process but is limited by the Global Interpreter Lock (GIL), making it best for I/O-bound tasks. Multiprocessing creates entirely separate processes with their own memory space, bypassing the GIL and being ideal for CPU-bound tasks. AsyncIO utilizes an event loop to manage concurrency efficiently without creating multiple threads or processes, making it highly effective for non-blocking I/O operations.

### 6. Understanding the Global Interpreter Lock (GIL).

**In easy words:** What is the GIL, and why does it limit Python's ability to use multiple CPU cores?

**Technical answer:** The Global Interpreter Lock (GIL) is a mechanism in CPython that ensures only one thread can execute Python bytecode at any given time within a single process. This prevents true parallel execution of native threads even if the underlying hardware supports multiple cores, thereby limiting performance gains for CPU-intensive tasks.

### 7. Choosing between web frameworks (e.g., FastAPI vs Flask).

**In easy words:** When building an API, how does the choice of framework affect its ability to handle many simultaneous connections?

**Technical answer:** FastAPI is built on ASGI (Asynchronous Server Gateway Interface), which supports modern asynchronous I/O and is highly efficient for high-concurrency workloads. Flask typically uses WSGI (Web Server Gateway Interface), which is synchronous and less optimized for handling a large volume of concurrent, non-blocking requests.

### 8. Preventing AI model errors (hallucination).

**In easy words:** How can you make sure that a large language model only provides accurate, verifiable information?

**Technical answer:** Mitigation involves implementing Retrieval-Augmented Generation (RAG), which grounds the model's responses in external, verified knowledge bases. Additionally, defining strict output schemas using tools like JSON Schema forces structured data extraction, and incorporating human-in-the-loop verification is crucial for complex reasoning tasks.

### 9. Evaluating the performance of an AI system or model.

**In easy words:** How do you measure if your machine learning model is actually working well?

**Technical answer:** Evaluation requires a combination of quantitative metrics (e.g., F1 score, BLEU score, ROUGE score) and qualitative testing. Benchmarks should be defined using representative datasets, and for complex reasoning tasks, human review ('human in the loop') is necessary to assess contextual accuracy.

### 10. Debugging frontend state issues (e.g., partial uploads).

**In easy words:** If a user's browser page gets stuck during an upload, how do you find the cause of the freezing or incomplete process?

**Technical answer:** Possible causes include improper asynchronous handling (race conditions) or excessive state management updates causing infinite re-renders. Debugging involves using developer tools to check for hanging network requests and analyzing component lifecycle methods to ensure proper cleanup of side effects.

### 11. Optimizing frontend rendering performance (preventing re-renders).

**In easy words:** How do you stop a component from updating unnecessarily when its data hasn't actually changed?

**Technical answer:** The primary cause is often unnecessary prop changes or state updates. To prevent this, components should be memoized using techniques like `React.memo` (for functional components) or by ensuring that props passed down are stable references (e.g., passing functions defined outside the render cycle).

### 12. Handling data consistency when scaling with replication.

**In easy words:** If you copy your database across multiple servers for speed, how do you handle the delay between writing data and reading it?

**Technical answer:** The primary concern is eventual consistency—the time lag before the update reaches all replicas. To mitigate this, frequently accessed data must be cached in an external layer (like Redis). For critical reads immediately after a write, implementing read-after-write consistency checks or using synchronous replication methods may be necessary.

