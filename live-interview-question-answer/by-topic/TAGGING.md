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

## Machine-readable data (for Python or an AI)

Every rebuild also writes:

| File | Content |
|---|---|
| `questions.json` | One record per question: `id`, `date`, `guide`, `kind` (main/cross), `question`, `short_answer`, `tags`, `primary_tag`, `tag_source` (`keyword`, `inherited` or `override`), `needs_review`, `tag_scores`, `guide_tags`, `refs`, `long` and `quick` links |
| `guides.json` | One record per guide: title, tags, question count, file paths |
| `tag_overrides.json` | Manual fixes you or an AI make: `{"<question id>": ["tag", ...]}`. They win over keywords and survive rebuilds |

`needs_review: true` marks questions that matched no keyword and only inherited the guide's tag. Those are the ones to judge first.

Example, list questions to review:

```python
import json
rows = json.load(open("questions.json"))
todo = [r for r in rows if r["needs_review"]]
print(len(todo), "to review")
for r in todo[:5]:
    print(r["id"], "|", r["question"], "|", r["short_answer"])
```

After judging, write the answer into `tag_overrides.json` and run `python3 build_topics.py --stats`.

## Change things

| I want to... | Edit |
|---|---|
| Add a new technology | Add a block to `topics.json` (slug, title, keywords, refs). Rebuild |
| Fix a wrong tag on a question | Add or remove a keyword in `topics.json`. Rebuild |
| Fix a guide's tags | Edit its `Tags:` line in the long and quick file. Rebuild |
| Add a reference link | Add to the topic's `refs` in `topics.json`. Optional `match` regex shows it only on matching questions |
| Check for problems | `python3 build_topics.py --check` |

The topic pages (`*.md` here) are **generated**. Do not edit them by hand.
