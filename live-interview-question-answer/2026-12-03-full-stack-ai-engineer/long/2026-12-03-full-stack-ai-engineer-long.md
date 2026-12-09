# Full-Stack AI Engineer: Long Guide

Interview date: 2026-12-03. A management consulting company is building an AI platform where managers **chat with their business data** (finance, hiring, HR, branding). The interview is about **frontend architecture for many AI agents**, **streaming LLM answers**, and **trusting what the AI says**.

Tags: ai-llm-agents, python, security-auth, node-backend-api

Quick version for revision: [2026-12-03-full-stack-ai-engineer-quick.md](../quick/2026-12-03-full-stack-ai-engineer-quick.md)

How to read this guide: every question has **What it really asks** (easy words), **A strong answer** (technical), and **What to avoid or add**.

---

## The setup the interviewer described

- One web app, many **domains** (finance, hiring, HR, branding). Each domain has its own AI agent and its own dashboards.
- Frontend: **Next.js**, built as **multi-zone micro-frontends (MFE)**. Each domain is a separate Next.js app. They all sit under one domain name.
- Backend: **FastAPI** containers (one per agent) and a **BFF** (backend for frontend) layer. Database: **Postgres**. Data pipelines: **Prefect**.
- What the user sees depends on their **role** (RBAC) and **attributes** (ABAC). A hiring person never sees finance. A CEO sees everything.
- Login: own login or company **SSO**. A **JWT** carries the user's rights.

Words you need:

| Word | Easy meaning |
|---|---|
| **MFE (micro-frontend)** | Split one big website into several small websites that are built and deployed separately |
| **Multi-zone (Next.js)** | A way to do MFE: each zone is its own Next.js app, a router sends each URL path to the right app |
| **BFF** | A small backend made just for the frontend. It collects data from other services and shapes it for the screen |
| **SPA** | Single page application: one app, one page, one browser memory (one DOM) |
| **RBAC / ABAC** | Access by role (CEO, recruiter) / access by attributes (country, team) |
| **SSE** | Server-sent events: server pushes a stream of text to the browser over normal HTTP |
| **RAG** | Retrieval augmented generation: first fetch real documents, then ask the LLM to answer using them |

---

## Main Question

> You must build 5 to 6 AI agents (finance first, then hiring, and so on) with a role-based UI. Looking back, would you start with **multi-zone micro-frontends**, or with **one single application** and split later? If you start single, how do you keep it from turning into a rewrite?

**What it really asks:** "Do you build for the future or for speed? And can you protect the future while moving fast?"

**A strong answer (give this structure):**

1. **Start with one app (a modular monolith)** when the team is small and the product is not proven. One deploy, one state, fast changes, easy debugging.
2. **But build it so it can be split.** Draw domain borders on day one:
   - One folder per domain (`/finance`, `/hiring`), and a domain may **not import code from another domain**. Enforce it with a lint rule.
   - Shared things (buttons, charts, auth) live in a **shared package**, not inside a domain.
   - Each domain talks to the backend only through **its own API client**.
   - Put **auth, user and permissions in one place** (the BFF and JWT), not in browser memory.
3. **Split when pain shows up**, not before. Signs: separate teams need separate release dates, one domain's build slows everybody, or one domain needs a different stack.
4. **Cost thinking:** a rewrite costs less with AI tools today, but a **wrong architecture still costs review, testing and production bugs**. Planning 3 to 6 months ahead is cheap. Rewriting under production load is not.

**Cross questions:**

### Cross Question 1: "How do you keep that discipline when speed matters most?"

**What it really asks:** "Fast teams cut corners. What rule stops that?"

**A strong answer:**
- **Written rules checked by tools, not by good intentions:** import-boundary lint rules, a CI check that fails when domain A imports domain B, and a small architecture note in the repo.
- **Small modules with a clear public surface** (`index.ts` exports only what others may use). Then moving a module out later means moving a folder.
- **State management kept thin** (see Cross Question 2). That is the part that hurts most when you split.
- **Review checklist:** "If we split this domain into its own app tomorrow, what breaks?"

### Cross Question 2: "You used Redux. Multi-zone apps do not share one DOM, so Redux state is not shared. Does that close the door to multi-zone?"

**What it really asks:** "Where does shared state live when there are several separate apps?"

**Easy picture:** Redux lives in the browser tab's memory. In multi-zone, moving from `/hiring` to `/finance` is a **full page load into a different app**, so that memory is gone.

**A strong answer:**
- **Do not keep shared truth in the browser store.** Keep it on the server and let each app read it.
  - **Identity and permissions:** an HTTP-only **cookie** with the session or JWT. Every zone reads the same cookie (same domain makes this easy).
  - **Business data:** fetch from the **BFF** each time. Use a data-fetching cache (React Query, SWR) per app, not Redux.
  - **Small shared UI state** (selected company, date range): put it in the **URL** (query params) or a cookie. The URL travels across zones for free.
- Keep Redux (or Zustand) for **local UI state only** (open menus, form drafts). That state never needs to cross zones.
- This is the **evolutionary architecture** answer: choose storage that works for both today's single app and tomorrow's many apps.

**What to avoid:** putting auth tokens and user data in `localStorage`. It is the easy path early, and the hardest one to remove later. It also exposes tokens to any script on the page.

### Cross Question 3: "The CEO dashboard needs charts from five different zones on one screen. They do not share a runtime. How?"

**What it really asks:** "How do you assemble one page from pieces owned by separate apps?"

**Options, from weakest to strongest:**

| Option | Good | Problem |
|---|---|---|
| **iframe per widget** | Total isolation, easy | Poor scrolling and sizing, slow, **authentication and cookies get awkward**, hard to make look like one app |
| **Web components** | Framework independent, load by script tag | Styling, theming and SSR are harder, still needs a loader |
| **Server components (RSC) from each zone** | Fast, server rendered | The base app must know every zone's endpoint, auth and data shape. **Too much knowledge in the base app** |
| **Hard-coded list in the base app** | Simple | Every new dashboard needs a base-app change. Breaks "inversion of control" |
| **Widget registry (discovery)** | Base app knows nothing about domains | Needs a contract and a shared component library |

**A strong answer: the widget registry.**

- Each zone **registers its widgets** in one central registry (a table or JSON service):

```json
{
  "widgetId": "hiring.offer-acceptance",
  "domain": "hiring",
  "component": "OfferAcceptanceChart",
  "dataEndpoints": ["/api/hiring/offers/summary"],
  "requiredPermission": "hiring:read"
}
```

- A user's saved dashboard stores **only widget ids and settings**. The base app asks the registry "what is `hiring.offer-acceptance`?" and gets back the component name, the endpoints and the permission.
- A **shared component library** holds the chart components, so the base app can render any widget. The widget's **data comes from its own domain's BFF** (same domain name, so cookies and CORS work).
- Each widget follows a small **lifecycle contract**: `initialize()`, then `fetch()`, then `render()`. The base app calls these in order and does not care what is inside.
- **Permissions:** the JWT lists the user's rights. The registry call and the data call both check them, so a widget the user may not see is never returned or rendered.
- **Drawback to say out loud:** every widget must be built to this contract and live in the shared library. It costs discipline. In return, adding the 50th dashboard needs no change in the base app.

**What the candidate said:** iframe first, then config JSON, then a registry idea but unsure how data gets hydrated. A better structure is above: name the options, say why each fails, then land on the registry with the lifecycle contract.

### Cross Question 4: "To stream an LLM answer to the browser, WebSockets or SSE?"

**What it really asks:** "Pick a transport and defend it."

**A strong answer: SSE for most chat streaming.**

| | SSE | WebSocket |
|---|---|---|
| Direction | Server to browser only | Both ways |
| Fits LLM chat? | **Yes**: the user sends one request, the server streams text back | Works, but more than needed |
| Protocol | Plain HTTP: works with normal auth headers, proxies, load balancers, HTTP/2 | Upgraded connection: needs sticky or special proxy setup |
| Reconnect | **Built in** (`EventSource` retries and sends `Last-Event-ID`) | You write it yourself |
| Choose when | Token streaming, progress, notifications | Real-time two-way: collaborative editing, games, voice |

Say also: with many users, long-lived connections cost memory, so set limits and timeouts for both.

### Cross Question 5: "The stream breaks at chunk 25 of 100. How do you resume from chunk 26?"

**What it really asks:** "How does the client tell the server where it stopped, and how does the server have the rest?"

**A strong answer:**
- Give every stream a **stream id** and every chunk a **sequence number** (an SSE `id:` field).
- The client remembers the **last id it received**. On reconnect it sends it (`Last-Event-ID: 25`).
- The server must **still have chunks 26 onward**. That means chunks are **stored**, not only sent. See Cross Question 6.

```
id: 25
data: {"token": "growth"}

id: 26
data: {"token": " rate"}
```

### Cross Question 6: "You have 10 BFF containers. The reconnect lands on a different one, or the first one crashed. How do you still get chunk 26?"

**What it really asks:** "How do you separate the expensive LLM work from the connection that shows it?"

**Easy picture:** if the LLM job lives inside the BFF container that holds your connection, a crash kills both. Fix: **the LLM runs somewhere else and writes its output into a shared log; any BFF container reads from that log.**

```
Browser <--SSE-- any BFF container <--reads from offset-- Redis Stream / Kafka topic <--writes-- LLM worker
```

**A strong answer:**
1. First request: the BFF creates a **stream id** and **queues a job**. A separate **worker pool** (a limited number, for example 10 to 15 workers) runs the LLM.
2. The worker **appends each chunk** to a **Redis Stream** (simple, fast, short life) or a **Kafka topic** (durable, replayable, larger scale).
3. Any BFF container serves the browser by **reading the stream from an offset** and forwarding chunks as SSE.
4. The browser sends `Last-Event-ID` (the offset it has shown). After a drop, **whichever container answers** reads "give me 26 and after".
5. The worker keeps running even if the browser or BFF is gone, so the answer is complete when the user returns. Set an **expiry** on the stream (for example 10 minutes after the last chunk).
6. **Sticky sessions are not the answer.** They break exactly when the container crashes, which is the case you care about.

Small sketch (Node, Redis Streams):

```js
// BFF: stream any chunks after the offset the client already has
app.get('/chat/:streamId', async (req, res) => {
  res.set({ 'Content-Type': 'text/event-stream', 'Cache-Control': 'no-cache' });
  let last = req.get('Last-Event-ID') || '0-0';          // where the client stopped
  while (!req.aborted) {
    const rows = await redis.xread('BLOCK', 5000, 'STREAMS', `chat:${req.params.streamId}`, last);
    for (const [id, fields] of rows?.[0]?.[1] ?? []) {
      res.write(`id: ${id}\ndata: ${fields[1]}\n\n`);    // id lets the client resume
      last = id;
      if (fields[1] === '[DONE]') return res.end();
    }
  }
});
```

**Trade-off to mention:** Redis Streams = simple and quick. Kafka = more setup, but replay, long retention and many consumers.

**What the candidate said:** "durable setup", "stream id", "chunk id", but could not name the worker plus shared log pattern. This is the pattern: **producer (LLM worker) and consumer (BFF) are separated by a log.**

### Cross Question 7: "How do you make a quality-check agent not hallucinate?"

**What it really asks:** "What stops the model from inventing numbers or facts?"

**A strong answer, layered:**
1. **Ground the model in real data.** Put the facts into the prompt from your database (deterministic code), and tell the model to use only those facts.
2. **Citations.** Every claim must carry a link or id to its source. No source, no claim.
3. **Confidence or quality score** per output. Below a threshold (for example 60 percent), the output is **not published**.
4. **Validate the output:** check numbers against the source with plain code, and use a second model as a **judge** for tone or consistency (never as the only check).
5. **Log everything** (input, sources, output, score) so a bad answer can be traced.

### Cross Question 8: "That checks the generation. How do you know the retrieval was right?"

**What it really asks:** "The LLM will write something fluent even from the wrong documents. How do you check the documents themselves?"

**A strong answer:**
- Split quality into **two**: **retrieval quality** (did we fetch the right pieces?) and **generation quality** (did the answer follow them?).
- **Measure retrieval with a golden set:** 50 to 200 real questions, each with the pieces that should be found. Track **recall@k** (was the right piece in the top k?) and **precision**.
- **Source trust:** rank by source quality (official filings and major news above anonymous posts). For social posts use signals like account age, followers and karma.
- **Guardrails before generation:** if the top results are below a **similarity or relevance score**, do **not** answer. Say "not enough reliable data".
- **Metadata filters** (company, period, document type) so the right domain is searched.

**What the candidate said:** no RAG in production, but named evals with a golden set and citations. That is honest and correct. Say "I have not shipped it, here is how I would" and then show the plan. Do not stop at "I'm not sure".

### Cross Question 9: "No citation found. How do you recover? Drop it, or try again?"

**What it really asks:** "Is a failed check a dead end, or a branch you can route?"

**A strong answer: treat it as a branch, not an error.**

```python
# LangGraph style conditional routing (sketch)
def route_after_check(state):
    if state["has_citation"] and state["score"] >= 0.6:
        return "publish"
    if state["retries"] < 2:
        return "rewrite_query"        # broaden or narrow the search, then retrieve again
    return "flag_for_review"          # or drop, based on volume

graph.add_conditional_edges("check", route_after_check,
    {"publish": "publish", "rewrite_query": "retrieve", "flag_for_review": "review_queue"})
```

- **Narrow** the query if results are too many or vague; **broaden** it if nothing is found. Allow at most 2 or 3 retries.
- **Human in the loop (HIL):** good for high-value outputs. **Not possible at huge volume** (the candidate's case: about 200 reports a day, built from hundreds of thousands of data points). There, **drop silently but count it**: store a reason and show a "dropped items" metric, and send a **sample** to a person weekly.
- Never publish an unsupported claim to a client.

### Cross Question 10: "Reading financial documents: tables get split across chunks. How do you chunk them?"

**What it really asks:** "Plain chunking by character count cuts a table in half. What works instead?"

**A strong answer: structure-aware chunking.**
1. **Parse the document into structure first** (a document parser that finds headings, paragraphs and **tables**). Do not start from raw text.
2. **Keep each table as one unit.** If it is too big, split by rows but **repeat the header row and the table title in every piece**.
3. Store the table as **Markdown or JSON** (row and column names kept), not flattened text.
4. **Parent and child chunks:** search on small pieces (a row or paragraph), but return the **whole table or section** (the parent) to the LLM.
5. Add **metadata** to each piece: company, period, statement type (balance sheet, profit and loss), page.
6. **Pattern-aware parsers** for known statements (balance sheet, profit and loss) can detect the layout, then build the chunks.
7. **Check numbers with code:** totals should match; if they do not, flag the extraction.

Normal character chunking (for example 500 characters with 50 overlap) is fine for plain text but not for tables.

---

## Behavioural part of the interview

### "Tell me about yourself"
Strong shape (about 90 seconds): **years of experience, ownership, scale of the team, stack, one result, why this role.**
- About 6 years, founding-engineer roles: owned frontend, backend, deployment and even design.
- Now lead engineer; team grew from 2 to 3 engineers; product went from zero to revenue.
- Stack: React, Next.js, Node, Python (Flask, FastAPI, Django), MongoDB, Postgres, Elasticsearch, AWS, GCP, LangChain, LangGraph.
- Be honest about gaps (no RAG in production) and offer a small proof of concept.

### "Why are you looking for a change?"
Safe and honest pattern: **growth, not complaint.**
- Learning pace and company speed have slowed.
- Wants to work with a more senior person: **someone to review architecture, security and product choices**, because one person cannot cover tech, product and security alone.
- Do not say "I want no one above me". The interviewer pushed on this, because AI tools make one person powerful, so the real reason to want seniors must be clear: **a fresh review catches what the builder cannot see.**

### "Do you have questions for us?"
Ask about: how the team uses AI tools in daily work, how features are released safely (the interviewer described a framework with guidelines so many features follow one pattern), and what the case-study round will test.

### Next steps (this interview)
In-person round with a **work sample or case study** (how you think, present and plan end to end), then a final round with the manager.

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| "I have not done multi-zone" | Say "not in production, but here is how it works", then show the principle (separate builds, shared state on the server). |
| "Not sure about the details" (registry) | Think aloud in steps: contract, registry, library, lifecycle. A structured guess scores well. |
| Resume streaming | Learn the producer and consumer log pattern: worker writes, BFF reads from an offset. |
| RAG never shipped | Say what you would measure (golden set, recall, trust score) and what you would build first. |
| Long wait before answering | Ask for a shorter version of the question, as done well here, then answer in the 3-part shape: **options, choice, trade-off.** |

## Common mistakes

- Putting auth tokens in `localStorage` for speed.
- Using sticky sessions as the fix for a crash.
- Running the LLM inside the web container that holds the user's connection.
- Checking only the answer, never the documents it came from.
- Treating "no citation" as an error instead of a route.
- Chunking financial tables by character count.
- Answering "I don't know" and stopping.

## Practice questions (cover the answers, say them aloud)

1. Single app or micro-frontends first? What rules make splitting later cheap?
2. Where does shared state live across separate apps?
3. How does one page show widgets from five different apps?
4. SSE or WebSocket for LLM streaming, and why?
5. How does a stream resume after the container dies?
6. Name three ways to reduce hallucination.
7. How do you test that retrieval is good?
8. What happens when the answer has no source?
9. How do you chunk a table that is bigger than one chunk?
10. Why are you changing jobs?
