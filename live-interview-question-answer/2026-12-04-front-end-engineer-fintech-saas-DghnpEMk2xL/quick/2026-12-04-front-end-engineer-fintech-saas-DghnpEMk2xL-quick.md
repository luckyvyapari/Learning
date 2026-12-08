# Front-End Engineer: Fintech, Saas interview (2026-12-04)

> Quick revision. Full version: [2026-12-04-front-end-engineer-fintech-saas-DghnpEMk2xL-long](../long/2026-12-04-front-end-engineer-fintech-saas-DghnpEMk2xL-long.md)

**Main question:** How do you design and build a scalable user interface for complex data platforms?

1. **What are the core technologies used in your front-end stack?**: React/Next.js, Redux, React Query, Utility CSS (Tailwind)
2. **Why was the application built using a Micro Front-end architecture?**: Isolation of concerns; allows independent deployment by feature team.
3. **What are the challenges when implementing Micro Frontends?**: State synchronization and inter-component communication.
4. **When should I use Redux versus Context API for state management?**: Context: Read-only/simple; Redux: Complex, write-heavy global state.
5. **How does React Query improve data handling?**: Manages server state (caching, refetching) automatically.
6. **What is the difference between `==` and `===` in JavaScript?**: `==`: Loose (coerces types); `===`: Strict (value AND type must match).
7. **How do you check if two complex objects or arrays are equal?**: Requires recursion: Check type, length, and recursively compare every nested value.
8. **What pitfalls exist when comparing objects using `JSON.stringify`?**: Fails on non-serializable types (functions, Symbols).
9. **How do you optimize code that makes API calls based on user input?**: Use Debouncing (wait time) and AbortController (cancel old requests).
