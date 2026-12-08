# Backend Engineer: Distributed Systems, Fintech interview (2026-05-20)

> Quick revision. Full version: [2026-05-20-backend-engineer-distributed-systems-fintech-DYjqWcMiNVp-long](../long/2026-05-20-backend-engineer-distributed-systems-fintech-DYjqWcMiNVp-long.md)

**Main question:** How do you design a rate limiter that checks multiple rules for many users?

1. **Implementing simultaneous rate limits per user.**: Must satisfy ALL limits using sliding window logic.
2. **Designing the data structure for state management.**: Use a centralized map keyed by (User ID + Limit Type).
3. **The step-by-step algorithm for processing a request.**: Expire old data $ightarrow$ Check count $ightarrow$ Allow only if all pass.
4. **Scaling the system for massive traffic (10k+ TPS).**: Horizontal scaling + Distributed Cache (Redis) for O(1).
5. **Analyzing time complexity and optimizing the solution.**: Aim for O(1) complexity by avoiding array shifts/copies.
