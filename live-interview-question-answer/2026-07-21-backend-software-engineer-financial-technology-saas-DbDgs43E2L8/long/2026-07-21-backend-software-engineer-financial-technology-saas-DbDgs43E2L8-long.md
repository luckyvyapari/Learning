# Backend Software Engineer: Financial Technology, Saas interview (2026-07-21)

> Auto-generated study guide. Quick version: [2026-07-21-backend-software-engineer-financial-technology-saas-DbDgs43E2L8-quick](../quick/2026-07-21-backend-software-engineer-financial-technology-saas-DbDgs43E2L8-quick.md)

## Main Question

How do you design and implement complex features in a scalable, modern web application?

## Cross Questions

### 1. Explain your overall experience and the architecture of projects you've worked on.

**In easy words:** Describe your career journey and how you structured large applications using different technologies.

**Technical answer:** A strong answer requires structuring the overview by years of experience, core domains (e.g., web, mobile), and key technologies used (e.g., React, Node.js, Python). When discussing architecture, focus on patterns like Microservices or Micro-frontends to demonstrate an understanding of scalability and separation of concerns. Detail the data flow from ingestion through processing to final delivery.

### 2. How do you handle real-time updates for user dashboards?

**In easy words:** Explain the difference between constantly asking for data (polling) versus having the server push data when it's ready.

**Technical answer:** If data is updated infrequently, using Server-Sent Events (SSE) is superior to regular polling. Polling forces the client to repeatedly request data, creating unnecessary network overhead and increasing server load. SSE establishes a persistent, one-way connection from the server to the client. This allows the server to push updates only when new data becomes available, making it highly efficient for time-series or event-driven dashboards.

### 3. Where and how did you integrate AI/LLMs into your application?

**In easy words:** Describe the specific ways that large language models were used to add intelligence or summarize data.

**Technical answer:** AI integration can involve multiple layers. For user interaction, an interactive bot built with a framework like Streamlit and utilizing external APIs (e.g., ChatGPT API) is common. More advanced use cases include developing agentic services for sophisticated summarization. These agents process large datasets by first fetching relevant information from existing documents or databases before generating a concise summary, demonstrating complex data retrieval and generation capabilities.

### 4. How did you manage different backend services using multiple languages?

**In easy words:** Explain why you used both Node.js and Python, and how they communicated securely.

**Technical answer:** Different frameworks are chosen based on the task's requirements. Node.js (often with Express) is ideal for API gateways or user request handling where high throughput and non-blocking I/O operations are critical. Conversely, Python (using FastAPI) excels at complex backend services involving heavy computation or AI logic due to its excellent performance and type hinting support. Communication between these disparate systems must be secured using a standardized token-based approach, such as JSON Web Tokens (JWT), managed by an API gateway layer.

### 5. What is the difference between PUT and PATCH HTTP methods?

**In easy words:** Explain when you should completely replace a piece of data versus only changing part of it.

**Technical answer:** The key difference lies in the scope of the update. The PUT method is used for full replacement; it requires sending the entire resource body, and the server will overwrite the existing resource entirely at a known URI. In contrast, PATCH is designed for partial modification. It allows you to send only the fields that need updating, making it more efficient and safer when dealing with large data objects.

### 6. How do you implement advanced backend features like soft deletes, audit trails, and rate limiting?

**In easy words:** Describe the technical steps needed to track changes, prevent accidental deletions, and protect your API from abuse.

**Technical answer:** These require implementing specific middleware or database logic. For **Soft Deletes**, add a boolean field (e.g., `is_deleted`) to the model and ensure all read queries filter by this field being false. For an **Audit Trail**, implement a dedicated logging mechanism that captures the user ID, action type (CREATE/UPDATE/DELETE), resource name, and both the old and new values before committing the transaction. Finally, for **Rate Limiting**, use framework-specific middleware or decorators to track usage (often in Redis) and trigger an HTTP 429 response when a defined threshold is exceeded.

### 7. How do you handle database interactions in code?

**In easy words:** Show how you would view or query data from a local database without using the application's main interface.

**Technical answer:** When demonstrating database interaction, it is best practice to show both the programmatic and command-line methods. Programmatically, use an Object Relational Mapper (ORM) like SQLAlchemy to interact with the database through Python objects. Alternatively, demonstrate direct access by connecting via a command-line interface (e.g., `sqlite3`) and running explicit SQL SELECT statements.

