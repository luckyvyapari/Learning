# System Design Notes

Notes, case studies, and reference links for system design & scalability.

---

## Notes (In This Folder)

| File | Topic |
|---|---|
| [TODO.md](./TODO.md) | 80-topic System Design checklist (Scaling, Databases, APIs, Reliability) |
| [01-fundamentals-and-scalability.md](./01-fundamentals-and-scalability.md) | Fundamentals, estimations, scaling, load balancing, stateless design, service discovery, circuit breakers |
| [02-url-shortener.md](./02-url-shortener.md) | URL Shortener case study (requirements, estimations, DB, Base62, caching, scaling, code) |

---

## Recommended Reading & References

- **Database Caching (System Design Primer):** [donnemartin/system-design-primer — Database Caching](https://github.com/donnemartin/system-design-primer#database-caching)
  - Covers caching strategies and trade-offs: **cache-aside**, **write-through**, **write-behind (write-back)**, **refresh-ahead**, and when to use each.
