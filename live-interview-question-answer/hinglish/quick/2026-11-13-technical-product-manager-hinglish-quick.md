# Technical Product Management Interview (Hinglish): Quick Guide

Poori explanation: [hinglish long](../long/2026-11-13-technical-product-manager-hinglish-long.md) | English: [quick](../../2026-11-13-technical-product-manager/quick/2026-11-13-technical-product-manager-quick.md)

Tags: product-management, ai-llm-agents, system-design

## Main question
Tum chhoti team ke akele PM ho. Requirements, prioritization, client-specific asks, metrics aur technical integration ka PRD kaise sambhalte ho? Saath mein technical depth (ML vs LLM, analytics, API vs queue, retries).

## Prioritization
- Sources: tickets, user interviews, analytics, sales, leadership.
- Ek backlog, tagged.
- **RICE** = (Reach x Impact x Confidence) / Effort se score.
- Quarter ke goal se jodo.
- Capacity split: jaise 60% roadmap, 20% bugs/debt, 20% customer asks.
- Roadmap share karo. Wajah ke saath "nahi" bolo.

## Client-specific vs generic
- Poochho: ek client ya pattern? Revenue? Vision mein fit?
- 2+ clients ya strategic = **generic**.
- Ek strategic client = custom lekin **feature flags / per-tenant config** ke saath **isolated**.
- Custom kaam ko debt ki tarah track karo. Customization ke liye charge karo.

## ML vs LLM
- ML: narrow measurable tasks, control tumhare paas, labelled data chahiye.
- LLM: language aur summaries, shuru karna sasta, hallucination ka risk.
- **Evaluation sets** se decide karo.
- Akele LLM ko private user data nahi pata, isliye **RAG + trust layer** (guardrails, source citation, confidence score).

## Architecture kaun decide karta hai
PM kya aur kyun own karta hai. Engineering kaise. Cost, quality, timeline ke trade-offs ke saath saath mein decide.

## Analytics
- Track: key events, session time, har signal par feedback, activation, retention, funnels.
- Google Analytics = traffic. **PostHog** = product analytics + feature flags + A/B tests + session replay, self-host ho sakta hai.

## PM ke taur par coding
Stack honestly batao. Boilerplate, tests, exploration ke liye AI. Sab review karo. Core logic aur security khud.

## API aur MCP customers
Clients ne APIs maange, phir apna LLM laana chaha. APIs aur MCP server se data aur actions expose karo. Auth, rate limits, metering, versioning, docs jodo.

## PRD outline (integration example)
1. Overview
2. Problem statement
3. Goals aur non-goals
4. Users aur stakeholders
5. Scope (fields, dealerships, backfill)
6. Functional requirements (extract, transform, send, updates duplicates nahi, auth, idempotent)
7. Non-functional (p95 latency, 99.9% delivery, scale, security, compliance)
8. Edge cases aur errors (schema mismatch, khali din, partial failure, duplicates, time zones, retries)
9. Success metrics
10. Rollout (pilot, expand, rollback)
11. Dependencies aur risks
12. Open questions
13. Appendix (field mapping, payloads, diagram)

## Integration success metrics
Delivery success rate (main), error rate, freshness, completeness, duplicate rate, reconciliation mismatch, p95/p99 latency, retries aur DLQ volume, naye partner ko onboard karne ka time.

## Authentication
OAuth2 client credentials, JWT, API keys, ya mTLS. Token expiry, key rotation, least privilege, IP allow-list, audit logs.

## Retries (RabbitMQ / Kafka)
- Temporary failures ko **exponential backoff** se retry, max tries, phir **dead-letter queue** + alert.
- Permanent errors retry nahi.
- Consumers **idempotent** hon.
- RabbitMQ = queues aur DLX wala broker. Kafka = log, replay, retry topics.
- Honestly batao kaun sa use kiya.

## API vs queue
| | API | Queue |
|---|---|---|
| Response | Abhi | Baad mein |
| Coupling | Tight | Loose |
| Spikes | Overload ho sakta hai | Absorb karti hai |
| Complexity | Kam | Zyada |
- Caller ko jawab abhi chahiye = API. Kaam wait kar sakta hai ya failure se bachna hai = queue.

## Integrations ke liye AI agents
Problem (manual calls), change (agent fetch aur combine karta hai), result (time, steps, errors, adoption). Risks batao: accuracy, permissions, cost, human in the loop.

## PM interviews mein kya expect karein
Past work deep-dive, product sense, execution (prioritize, metrics, PRD), technical (APIs, DB, queues, AI), behavioral. 3 STAR stories: launch, failure, conflict.

## Mistakes jo avoid karni hain
- Gut-feeling prioritization.
- Bina isolation custom kaam.
- Edge cases ya metrics ke bina PRD.
- Sirf ek metric.
- Security bhoolna.
- Aise tools ka claim jo use nahi kiye.

## Candidate ne kya kaha (call se) aur farq

| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| CQ 1 | Usne kaha ki 6 saal corporate mein: 5 saal product management aur 1 saal engineering ka dava, pehli company mein pehla tech employee, doosri mein integrations aur returns detection, ab "product manager aur engineer dono" kyunki team lean hai. Badalne ki wajah: wahi sabse senior hai, seekhna thoda ruk gaya, kisi senior product insaan se guidance aur feedback chahiye. | Role ko jaisa hai waisa batao (lead engineer jo product kaam bhi karta hai), "5 saal PM" jaisa dava mat karo. Wajah forward-looking rakho, "stagnant" nahi. |
| CQ 2 | Requirements support tickets, user interviews, event tracking, founders ki new customers se baat aur sales team se aati hain. Prioritization: impact aur intensity dekhna, product ke saath roadmap. | Ek framework ka naam lo (RICE) aur ek real example se batao ek request ko kaise ranked kiya. |
| CQ 3 | Usne kaha dono tareeke hote hain: kabhi sirf ek client ke liye (feature flag dashboard se enable ya disable), kabhi generic. North star metric: ek research session mein lagne wala samay. | Saaf rule do: jab 2 ya zyada clients ko wahi chahiye ya core metric hilta hai to generic; warna flag ke peeche client-specific, aur time-box. |
| CQ 4 | Stock alerts hain, news alerts nahi. Noise kam karna: news, Reddit, Bluesky, Google Trends sab jagah se data laate hain. News ke liye third-party APIs, social ke liye workers, entity tagging (NER) aur ML se enrich. Pehle Twitter bhi use hota tha. | Achha jawab. Jodo: data quality aur duplicates kaise sambhalte ho, aur ye sab kitni der mein refresh hota hai. |
| CQ 5 | Pehle purely ML tha (apne GPUs), ab multi-agent summarization engine banaya jiski efficacy achhi nikli, evals se model chuna. Ab in-house ML se LLMs par ja rahe hain kyunki ML costly hai. RAG aur trust layer (source attribution, confidence scoring, hallucination guardrails) bhi zaroori. | Jawab achha tha. Cost ke numbers ya ek eval result jodo (kitna sasta ya kitna better). |
| CQ 6 | Usne kaha ki ye faisla woh aur founders milkar karte hain, prioritization ke saath, bugs aur features ke beech. | Spasht bolo: product "kya aur kyun" decide karta hai, engineering "kaise" aur feasibility. Trade-off dono milkar tay karte hain. |
| CQ 7 | Abhi Google Analytics, PostHog par jaane ka plan hai (A/B testing, feature flags, session replay, analytics ek jagah, sasta). Primary metric research session ka samay jo kam hua. PostHog implement nahi kiya, sirf plan hai. Interviewer ne bataya ki PostHog mein har event ka tag nahi lagana padta (autocapture). | Honest raha ("implement nahi kiya"). Events ki ek list taiyaar rakho (signup, alert click, report open, retention). |
| CQ 8 | Stack: JavaScript (Next, React, Node, Express), Python (FastAPI, Flask, kabhi Django), Golang open-source projects. Coding apne aap aur LLM ki madad se, office aur personal kaam do hisson mein. | Jawab mein saaf bolo kitna code khud likhta hai aur AI par kya chhodta hai, aur review rule. |
| CQ 9 | Kuch clients dashboard nahi chahte the, unhe API chahiye the, isliye API platform banaya. Ab MCP layer de rahe hain taaki client apna LLM (Claude, Gemini) jod kar apna agent system bana sake. | Achha. Jodo: kaun se clients, kitne, aur MCP ka kaunsa data expose hota hai (auth aur rate limit). |
| CQ 10 | Assignment mein dealership se manufacturer (OEM) ko appointment data bhejna tha. Usne PRD ka structure bataya: problem ya objective, core requirements (functional, non-functional), data payload ya schema, SLAs, user stories (REST API aur webhook, dealer users), acceptance criteria, out of scope, success metrics, reliability aur breaking areas. | Structure bahut achha. Jodo: dependencies, rollout plan, risks aur open questions. |
| CQ 11 | Pehle "5% se kam errors" jaise number bola; interviewer ne kaha number nahi metric chahiye. Phir bola daily reported error percentage. | Metrics: **API success rate, error rate, P95 latency, data delivery delay, retry success rate.** Pehle metric naam, phir target. |
| CQ 12 | Interviewer ne poocha authentication details ke baare mein. Usne kaha functional requirement mein authentication (session ya JWT), non-functional mein P95 latency (95% requests 1 second se kam). | System-to-system integration ke liye **API key ya OAuth client credentials aur mutual TLS** bolo, sirf session ya JWT nahi. |
| CQ 13 | Usne kaha Kafka use nahi kiya, BullMQ kiya hai, aur retry khud nahi banaya. Interviewer ne poocha queue mein retry kyun chahiye; usne kaha downstream schema mismatch ya DB spike se event lost ho sakta hai, isliye retry ya DLQ. | Behtar: queue message ko rakhti hai lekin **consumer fail ho to retry with backoff aur dead-letter queue** chahiye, aur consumer idempotent rakho. |
| CQ 14 | API vs queue: API synchronous request-response hai; queue asynchronous, jaise OTP ya email jahan response ka intezaar nahi karna. | Table do: API (tez response, tight coupling) vs queue (decoupled, retries, load smoothing, lekin eventual consistency). |
| CQ 15 | Usne interviewer se unke AI automation studio ke baare mein poochha (adoption, efficacy, PMs ko kaise madad). Jawab: PRD aur kickoff kam hue aur zyada integrations jaldi deliver hote hain. Candidate ne kaha ki uski company mein bhi zyadatar PRDs AI likhta hai. | Achha sawal. Jodo ek follow-up: "adoption ka kaunsa metric dekhte ho?" |
| CQ 16 | Ye call ke baad ki commentary hai: usne kaha PM interviews kisi ek agenda tak nahi hote, open-ended hote hain (jaise kisi product ka user base kaise badhaoge), aur technical hona madad karta hai. | PM prep: product sense, metrics, prioritization aur PRD likhna, har ek ke 2 se 3 example taiyaar rakho. |

Candidate ne baad mein bataya ki woh isse pehle prepare kam kiya tha aur interview conversation jaisa raha.
