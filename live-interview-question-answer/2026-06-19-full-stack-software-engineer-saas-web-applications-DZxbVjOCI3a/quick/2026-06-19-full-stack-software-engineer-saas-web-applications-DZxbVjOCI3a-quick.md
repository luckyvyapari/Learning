# Full Stack Software Engineer: Saas, Web Applications interview (2026-06-19)

> Quick revision. Full version: [2026-06-19-full-stack-software-engineer-saas-web-applications-DZxbVjOCI3a-long](../long/2026-06-19-full-stack-software-engineer-saas-web-applications-DZxbVjOCI3a-long.md)

**Main question:** How would you design and build a complex task management system?

1. **Designing the data model for a Kanban board.**: Model: Board -> Column -> Task; Status updates trigger API calls.
2. **Handling the order of items within a column or board.**: Use explicit 'order' field + Atomic transactions for reordering.
3. **Addressing the N+1 database query problem.**: Use Eager Loading to fetch related data in bulk.
4. **Optimizing task fetching by only retrieving necessary fields.**: Select only required fields (projection) instead of full object fetches.
5. **How would you structure the project's file system?**: Structure: /api -> /services -> /models -> /components.
6. **How would you handle refactoring a process (e.g., passing an ID)?**: Plan: Identify -> Define Contract -> Implement & Test.
7. **What steps would you take to improve user experience (UX)?**: Improve UX by simplifying interaction points (e.g., modals over buttons).
