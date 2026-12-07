# Full Stack Engineer: Tech, Data Science, Saas interview (2026-06-24)

> Quick revision. Full version: [2026-06-24-full-stack-engineer-tech-data-science-saas-DZ9wxnnk6Jz-long](../long/2026-06-24-full-stack-engineer-tech-data-science-saas-DZ9wxnnk6Jz-long.md)

**Main question:** Can you describe your overall technical experience and how do you approach complex system design?

1. **What are the best practices for securing a REST API?**: Security = Rate Limiting + AuthN/AuthZ + HTTPS + Validation + Hashing
2. **How does JWT authentication work?**: JWT = Header.Payload.Signature; Stateless authentication.
3. **What are key strategies for improving API performance and scalability?**: Optimize DB queries, use Caching, scale reads, and utilize CDNs.
4. **How do you identify performance bottlenecks across microservices?**: Use Distributed Tracing (Jaeger/Zipkin) and APM tools.
5. **How do you build a content generation service using an LLM?**: API Gateway -> Prompt Builder -> Structured Validation -> Async Queue.
6. **How do you optimize component re-renders in React?**: Use memoization (`React.memo`, `useMemo`) and virtualization.
7. **How does React decide whether to update or unmount a component?**: The `key` prop determines component identity and stability.
8. **Why use a Micro Frontend architecture?**: Achieve independent development, reusability, and scale.
9. **Which rendering strategy (SSR, SSG, ISR) should I choose?**: SSR=Dynamic/SEO; SSG=Static/Fastest; ISR=Periodic update.
10. **How do you reduce JavaScript bundle size?**: Code Splitting + Tree Shaking = Smaller initial load.
11. **What are the pitfalls of using Context API?**: Context re-renders all consumers; use specialized state managers.
