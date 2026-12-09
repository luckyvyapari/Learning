# AI Full-Stack Vendor Screen: LangChain vs LangGraph, Security, Queues and Scaling: Quick Guide

Interview date: 2026-08-21. Fast revision. Full explanation: [2026-08-21-ai-full-stack-vendor-screen-langchain-vs-langgraph-security-queues-and-scaling-long.md](../long/2026-08-21-ai-full-stack-vendor-screen-langchain-vs-langgraph-security-queues-and-scaling-long.md).

Tags: ai-llm-agents, security-auth, system-design, caching-queues-search

## Main question
"What AI use cases have you done (that sounds basic)? LangChain vs LangGraph? Security? Event streaming? Scaling?"

**Answer in one line:** **add scale, quality evidence and judgement to every AI story; chains for linear flows and graphs for branching; security in layers (identity, input, data, network, AI-specific); know the Kafka model; scale stateless services horizontally and find the bottleneck.**

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | "That looks basic." | Do not defend. Add volume, evaluation, cost, impact |
| 2 | Why not paste into a chatbot? | Automation, own data, ranking, schedule, delivery, audit |
| 3 | Do not know Keras? | Say not used, say what it is, say what you did use |
| 4 | LangChain vs LangGraph? | Chain: linear. Graph: nodes, state, conditional edges, loops, human steps |
| 5 | Concrete graph example? | Skip the pricing node when an alert needs no price data |
| 6 | Security? | Identity, input validation, transport and data, network, dependencies, AI-specific, monitoring |
| 7 | Rate limiting counts as security? | It protects availability. Not access control |
| 8 | Prompt injection? | Treat retrieved text as data. Least-privilege tools. Validate output |
| 9 | Event streaming? | Kafka model: topics, partitions, consumer groups, offsets, replay |
| 10 | Scaling? | Stateless services, load balancer, autoscale on queue depth, state moved out, database first |

## What went wrong
- Defended the "basic" use case.
- Weak first answer on chain vs graph.
- Security started with rate limits.
- Streaming confused with web sockets.

## Words in 10 seconds
- **Conditional edge:** next step chosen by state.
- **OWASP:** common web risks list.
- **Prompt injection:** text that hijacks the model.
- **Consumer group:** readers sharing a topic.
- **Stateless:** no local session data.

## Say-it-aloud rules
1. Depth beats defense.
2. Example first, theory second.
3. Identity before rate limits.
4. Retrieved text is never an instruction.
5. "Not used" then what it is.
6. Name the bottleneck.

## Mistakes to avoid
- One prompt called an agent system.
- Graph framework for a linear flow.
- Secrets in prompts.
- Scaling machines before profiling.
- Bluffing a library.
