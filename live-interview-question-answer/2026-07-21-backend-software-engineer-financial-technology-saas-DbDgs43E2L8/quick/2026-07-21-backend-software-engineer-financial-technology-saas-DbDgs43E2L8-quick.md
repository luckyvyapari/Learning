# Backend Software Engineer: Financial Technology, Saas interview (2026-07-21)

> Quick revision. Full version: [2026-07-21-backend-software-engineer-financial-technology-saas-DbDgs43E2L8-long](../long/2026-07-21-backend-software-engineer-financial-technology-saas-DbDgs43E2L8-long.md)

**Main question:** How do you design and implement complex features in a scalable, modern web application?

1. **Explain your overall experience and the architecture of projects you've worked on.**: Structure experience by domain, tech stack, and architectural pattern.
2. **How do you handle real-time updates for user dashboards?**: Use SSE for efficiency; avoid constant polling.
3. **Where and how did you integrate AI/LLMs into your application?**: LLMs are used for interaction (bots) and processing (summarization).
4. **How did you manage different backend services using multiple languages?**: Node for I/O; Python/FastAPI for compute. Use JWT for auth.
5. **What is the difference between PUT and PATCH HTTP methods?**: PUT = full replacement; PATCH = partial update.
6. **How do you implement advanced backend features like soft deletes, audit trails, and rate limiting?**: Soft Delete: `is_deleted` field. Audit Trail: Log old/new values. Rate Limit: Middleware.
7. **How do you handle database interactions in code?**: Use ORMs or CLI tools for data demonstration.
