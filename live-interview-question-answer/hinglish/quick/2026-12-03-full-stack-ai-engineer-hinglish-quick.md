# Full-Stack AI Engineer (Hinglish): Quick Guide

Interview date: 2026-12-03. Fast revision. Poori explanation, code aur tables: [hinglish long](../long/2026-12-03-full-stack-ai-engineer-hinglish-long.md) | English: [quick](../../2026-12-03-full-stack-ai-engineer/quick/2026-12-03-full-stack-ai-engineer-quick.md).

Tags: ai-llm-agents, python, security-auth, node-backend-api

## Main question
5 se 6 AI agents (finance, hiring, HR...), role-based UI. **Pehle din se multi-zone micro-frontends, ya pehle ek app aur baad mein split?**

**Ek line mein answer:** **ek modular app** se shuru karo, lekin **domain borders abhi** khinch do taaki baad mein split karna folders hilana ho, rewrite nahi.

## Cross questions, point to point

| # | Sawal | Chhota answer |
|---|---|---|
| 1 | Tezi mein discipline kaise? | Lint rule: domain A, domain B ko import nahi kar sakta. UI aur auth ka shared package. Har domain ka apna API client. Tootne par CI fail. |
| 2 | Redux multi-zone apps ke beech nahi chalta. Ab? | Shared truth **server** par: session ya JWT ke liye cookie, data ke liye BFF, chhoti shared state ke liye **URL**. Redux sirf local UI state. `localStorage` mein tokens nahi. |
| 3 | CEO dashboard mein 5 zones ke widgets? | **Widget registry**: har zone `widgetId, component, endpoints, permission` register karta hai. Saved dashboard sirf ids rakhta hai. Shared component library render karti hai. Lifecycle `initialize, fetch, render`. JWT rights check. iframe = auth aur UX dard. RSC = base app ko bahut pata. |
| 4 | LLM streaming: WebSocket ya SSE? | **SSE**: one-way, plain HTTP, normal auth headers, `Last-Event-ID` ke saath built-in reconnect. WebSocket sirf asli two-way ke liye. |
| 5 | 100 mein se chunk 25 par stream toota? | Stream id + chunk sequence. Client aakhri id bhejta hai. Server ke paas chunks 26 aur aage stored hone chahiye. |
| 6 | Reconnect alag BFF container par, ya purana crash? | **LLM worker chunks ko Redis Stream ya Kafka mein likhta hai. Koi bhi BFF offset se padhta hai.** LLM kabhi connection se bandha nahi. Crash par sticky sessions fail. ~10 min baad stream expire. |
| 7 | Quality agent ka hallucination rokna? | Database facts mein ground, **citations**, threshold ke saath confidence score (60 percent se neeche drop), numbers code se check, sab log. |
| 8 | Retrieval sahi thi, kaise pata? | Retrieval alag naapo: **golden set**, recall@k, precision. Source trust ranking. Relevance kam ho to answer mat do. |
| 9 | Citation nahi, ab? | Route karo, error nahi: **query rewrite (broaden ya narrow), 2 retry, phir flag ya drop.** Bada volume: drop karo lekin ginti rakho aur review ke liye sample. HIL scale nahi hota. |
| 10 | Tables chunks mein tootein? | **Structure-aware chunking**: pehle parse, table ek unit, har piece mein header repeat, parent aur child chunks, metadata, totals check. |

## Behavioural
- **Apne baare mein:** 6 saal, ownership, 3 ki team, stack, ek result, honest gap (production mein RAG nahi) plus proof of concept ka offer.
- **Change kyun:** growth, shikayat nahi. Architecture, security aur product ke liye senior reviewer chahiye.
- **Agla round:** in-person case study ya work sample (tum kaise sochte aur present karte ho).

## 10 second mein words
- **MFE:** ek bade ki jagah kai chhote apps.
- **BFF:** screen ke liye data shape karne wala chhota backend.
- **SSE:** server HTTP par text stream push karta hai.
- **Producer aur consumer log:** worker likhta hai, reader offset se padhta hai.
- **Golden set:** known sahi answers wale sawal, test ke liye.

## Zor se bolne ke rules
1. Options, phir choice, phir trade-off.
2. Production mein nahi kiya? Bolo, phir dikhao kaise karoge.
3. Lambe sawal ka chhota version maango. Sochne ka time milta hai.
4. "Pata nahi" par kabhi mat ruko. Structured guess do.

## Mistakes jo avoid karni hain
- `localStorage` mein tokens.
- Crash fix ke taur par sticky sessions.
- Web container ke andar LLM.
- Answer check karna lekin documents nahi.
- Financial tables ko character count se chunk karna.


## Candidate ne kya kaha (call se) aur farq
| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| 1. Tezi mein discipline kaise? | Clean base aur refactoring se baad mein modules nikalne ki baat ki | Tools-enforced lint rules, CI cross-domain import check aur `index.ts` boundary jodo |
| 2. Redux multi-zone mein nahi chalta? | Multi-zone nahi kiya, par shared data backend par rakhne aur `localStorage` avoid karne ko kaha | HTTP-only cookie (auth), BFF + React Query (data), aur URL params (shared UI state) jodo |
| 3. CEO dashboard mein 5 zones? | Pehle iframe, phir config JSON aur registry idea, par hydration par pakka nahi | Options fail kyun hote hain batakar widget registry + `initialize/fetch/render` lifecycle bolo |
| 4. LLM streaming: WebSocket ya SSE? | SSE chuna aur concurrent users par WebSocket connection overhead bataya | SSE ka `EventSource` built-in reconnect, `Last-Event-ID` aur plain HTTP/proxy fayda jodo |
| 5. Chunk 25 par stream toota? | Durable stream ID aur chunk sequence number rakhne ka sahi idea diya | `Last-Event-ID` header aur chunks ko server par store karne ki zaroorat saaf bolo |
| 6. Reconnect alag BFF container par? | Pehle sticky sessions socha, phir durable setup kaha par pattern ka naam nahi liya | Decoupled producer-consumer log (LLM worker Redis Stream/Kafka mein likhe, BFF offset se padhe) |
| 7. Quality agent hallucination? | DB context grounding aur 60% confidence threshold ke neeche drop bataya | Source citations, numbers ko plain code se verify karna aur audit logging jodo |
| 8. Retrieval sahi thi, kaise pata? | Honest raha ki prod mein RAG nahi kiya, golden set aur evals ka idea diya | `recall@k`, `precision`, source trust ranking aur low-relevance par answer refuse karna jodo |
| 9. Citation nahi, ab? | ~200 reports/day par HIL nahi ho sakta isliye low-quality silently drop karte hain | Query rewrite (broaden/narrow) + 2 retries route aur dropped items metric/sampling jodo |
| 10. Tables chunks mein tootein? | Guess lagaya: document parser, extraction aur semantic chunking | Structure-aware chunking: table unit, header repeat, Markdown/JSON, parent-child aur totals check |
