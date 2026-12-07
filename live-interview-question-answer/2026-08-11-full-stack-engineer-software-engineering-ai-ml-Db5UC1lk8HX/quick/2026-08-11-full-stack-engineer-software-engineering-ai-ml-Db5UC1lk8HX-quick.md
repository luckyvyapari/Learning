# Full Stack Engineer: Software Engineering, Ai/Ml interview (2026-08-11)

> Quick revision. Full version: [2026-08-11-full-stack-engineer-software-engineering-ai-ml-Db5UC1lk8HX-long](../long/2026-08-11-full-stack-engineer-software-engineering-ai-ml-Db5UC1lk8HX-long.md)

**Main question:** How do you design and scale robust, high-performance software systems?

1. **Explain the Event Loop in Node.js.**: Manages asynchronous operations by offloading work outside the single thread.
2. **What is Event Loop Starvation?**: A synchronous task monopolizing the main thread, causing delays in event processing.
3. **How do you troubleshoot a memory leak?**: Monitor -> Profile -> Analyze reference retention.
4. **How do you handle large files in Node.js?**: Use Streams to process files chunk-by-chunk, minimizing memory footprint.
5. **What is sharding in a database?**: Horizontal partitioning of data across multiple database instances.
6. **Explain React Fiber.**: An internal architecture enabling concurrent and prioritized rendering.
7. **What is the purpose of `useMemo` and `useCallback`?**: Memoization tools to optimize rendering by caching results and functions.
8. **How do you handle asynchronous programming in Python?**: Use `asyncio` and coroutines (`async def`) for non-blocking I/O.
9. **What is a Promise in JavaScript?**: A structured object representing the eventual completion or failure of an async task.
10. **What is the difference between Deployment and StatefulSet?**: Deployment = Stateless; StatefulSet = Stable Identity/Storage.
11. **What are the steps to create a Docker image?**: Dockerfile instructions: FROM -> COPY -> RUN -> CMD/ENTRYPOINT.
12. **How do you secure an AI agent connecting to external systems?**: Layered security: Rate limiting, validation, auth, and context management.
