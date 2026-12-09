# How tagging works

Goal: find every question about one technology (PHP, Python, system design, AI...) in one place, with reference links.

## The one rule for every new guide

Under the first paragraph of **both** the long and the quick file, add one line:

```
Tags: python, node-backend-api, databases-sql
```

- Put the **main** topic first. Use 1 to 5 tags. Only slugs from the table below.
- Then run `python3 build_topics.py` in this folder and commit the guide plus the rebuilt `by-topic/` together.

## Topic slugs

| Slug | Use for |
|---|---|
| `python` | Python, FastAPI, Django, asyncio, GIL, pytest |
| `php-laravel` | PHP, Laravel, Eloquent, Composer |
| `javascript-typescript` | JavaScript, TypeScript, Node, event loop, promises |
| `react-nextjs-frontend` | React, Next.js, HTML, CSS, state, micro-frontends |
| `node-backend-api` | REST, HTTP codes, idempotency, rate limit, CRUD, webhooks, microservices |
| `databases-sql` | SQL, Postgres, MySQL, MongoDB, indexes, N+1, replicas, sharding |
| `caching-queues-search` | Redis, TTL, Kafka, SQS, outbox, saga, Elasticsearch, retries |
| `system-design` | Architecture rounds, scale, capacity, trade-offs |
| `ai-llm-agents` | LLMs, RAG, agents, prompts, evals, guardrails, MCP |
| `devops-cloud` | AWS, Docker, CI/CD, deploys, monitoring, feature flags |
| `engineering-practices` | SOLID, DI, testing, monorepo, code review, AI-assisted coding |
| `security-auth` | Auth, JWT, OAuth, OWASP, secrets, prompt injection |
| `coding-dsa` | Coding rounds, algorithms, machine coding |
| `product-management` | PRD, metrics, pricing, prioritization, competitors |
| `behavioral-hr` | Intro, why switch, career story, offers, culture |
| `engineering-leadership` | Engineering manager, CTO, incidents, RCA, team work |

## How each question gets its tags

1. The tool reads the **quick guide's cross-question table** (and the main question). Older guides use the long guide's `Cross Question` headings.
2. It matches the keywords in [topics.json](topics.json) against the question and its short answer. Top 3 topics win.
3. If nothing matches, the question inherits the guide's **first** tag.
4. Each row links to the best-matching section of the long guide, the quick guide, and up to 2 reference links picked by keyword.

## Change things

| I want to... | Edit |
|---|---|
| Add a new technology | Add a block to `topics.json` (slug, title, keywords, refs). Rebuild |
| Fix a wrong tag on a question | Add or remove a keyword in `topics.json`. Rebuild |
| Fix a guide's tags | Edit its `Tags:` line in the long and quick file. Rebuild |
| Add a reference link | Add to the topic's `refs` in `topics.json`. Optional `match` regex shows it only on matching questions |
| Check for problems | `python3 build_topics.py --check` |

The topic pages (`*.md` here) are **generated**. Do not edit them by hand.
