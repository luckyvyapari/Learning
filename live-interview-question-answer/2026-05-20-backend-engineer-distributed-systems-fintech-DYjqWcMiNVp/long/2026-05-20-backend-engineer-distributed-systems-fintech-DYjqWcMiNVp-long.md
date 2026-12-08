# Backend Engineer: Distributed Systems, Fintech interview (2026-05-20)

> Auto-generated study guide. Quick version: [2026-05-20-backend-engineer-distributed-systems-fintech-DYjqWcMiNVp-quick](../quick/2026-05-20-backend-engineer-distributed-systems-fintech-DYjqWcMiNVp-quick.md)

## Main Question

How do you design a rate limiter that checks multiple rules for many users?

## Cross Questions

### 1. Implementing simultaneous rate limits per user.

**In easy words:** The system must check if the incoming request passes *all* configured limits at once, not just one. This requires checking multiple time windows simultaneously.

**Technical answer:** The solution should utilize a modified sliding window approach. For an incoming request at time $t$, we must iterate through every defined rate limit rule (limit 1, limit 2, etc.). For each rule with window size $w$ and maximum requests $M$, the system calculates the count of all stored timestamps within the range $[t-w, t]$. The request is only permitted if this calculated count is less than or equal to $M$ for *every* single configured rate limit.

### 2. Designing the data structure for state management.

**In easy words:** We need a way to store all the request timestamps, organized by user and by specific rule/limit combination.

**Technical answer:** The primary storage mechanism must be a distributed key-value map. The key should uniquely identify the user ID combined with the limit configuration (e.g., `user:{id}:limit:{type}`). The value associated with this key should be an ordered data structure, such as a list or array, that stores all request timestamps for that specific user and limit pair. Using a distributed caching system is mandatory to ensure state consistency across multiple service instances.

### 3. The step-by-step algorithm for processing a request.

**In easy words:** When a request arrives, the system must first clean up old data and then check if enough requests have been made recently to exceed any limit.

**Technical answer:** For an incoming request at time $t$, the process involves three steps: 1) **Expiration:** For every configured rate limit, remove all stored timestamps that are older than the current window start time ($t - w$). 2) **Counting:** Count the remaining valid timestamps. 3) **Validation:** If the count is less than or equal to the maximum allowed threshold for *all* limits, the request is permitted; otherwise, it is blocked.

### 4. Scaling the system for massive traffic (10k+ TPS).

**In easy words:** To handle huge amounts of traffic, we cannot store all data in one machine's memory. We must distribute the load and use specialized caching systems.

**Technical answer:** The solution requires a horizontally scalable architecture. State management must be offloaded to a distributed caching system (like Redis Cluster). To achieve high throughput and maintain $O(1)$ complexity, we should implement sharding based on the user ID. Furthermore, complex or non-critical operations can be handled asynchronously using message queues, decoupling services and preventing bottlenecks during peak load.

### 5. Analyzing time complexity and optimizing the solution.

**In easy words:** We need to know how fast the system runs as the number of limits or users increases, and find ways to make it faster than current methods.

**Technical answer:** A naive implementation involving array manipulation (like repeatedly removing elements from the start) can lead to poor time complexity, potentially $O(N^2)$ where N is the number of stored requests. To optimize, one must use specialized data structures that support fast additions and deletions at both ends, such as a deque or linked list structure within the cache value. The goal is always to maintain an overall time complexity close to $O(1)$ per request check.

