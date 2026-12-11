# AI Full-Stack Vendor Screen (Hinglish): LangChain vs LangGraph, Security, Queues aur Scaling: Quick Guide

Interview date: 2026-08-21. Tez revision. Poori explanation: [hinglish long](../long/2026-08-21-ai-full-stack-vendor-screen-langchain-vs-langgraph-security-queues-and-scaling-hinglish-long.md) | English: [quick](../../2026-08-21-ai-full-stack-vendor-screen-langchain-vs-langgraph-security-queues-and-scaling/quick/2026-08-21-ai-full-stack-vendor-screen-langchain-vs-langgraph-security-queues-and-scaling-quick.md)

Tags: ai-llm-agents, security-auth, system-design, caching-queues-search

## Main question
"Kaun se AI use cases kiye (yeh basic lagta hai)? LangChain vs LangGraph? Security? Event streaming? Scaling?"

**Ek line mein jawab:** **har AI story mein scale, quality evidence aur judgement jodo; linear flows ke liye chains aur branching ke liye graphs; security layers mein (identity, input, data, network, AI-specific); Kafka model jaano; stateless services ko horizontally scale karo aur bottleneck dhoondho.**

## Cross questions, point to point

| # | Sawal | Chhota jawab |
|---|---|---|
| 1 | "Yeh basic lagta hai." | Bachav mat karo. Volume, evaluation, cost, impact jodo |
| 2 | Chatbot mein paste kyun nahi? | Automation, apna data, ranking, schedule, delivery, audit |
| 3 | Keras nahi aata? | Bolo use nahi ki, kya hai, aur tumne kya use kiya |
| 4 | LangChain vs LangGraph? | Chain: linear. Graph: nodes, state, conditional edges, loops, human steps |
| 5 | Graph ka concrete example? | Alert ko price data nahi chahiye to pricing node skip |
| 6 | Security? | Identity, input validation, transport aur data, network, dependencies, AI-specific, monitoring |
| 7 | Rate limiting security hai? | Yeh availability bachata hai. Access control nahi |
| 8 | Prompt injection? | Retrieved text ko data maano. Least-privilege tools. Output validate |
| 9 | Event streaming? | Kafka model: topics, partitions, consumer groups, offsets, replay |
| 10 | Scaling? | Stateless services, load balancer, queue depth par autoscale, state bahar, pehle database |

## Kya galat gaya
- "Basic" use case ka bachav kiya.
- Chain vs graph ka pehla jawab kamzor.
- Security rate limits se shuru hui.
- Streaming ko web sockets se confuse kiya.

## 10 second mein words
- **Conditional edge:** state se chuna agla step.
- **OWASP:** aam web risks ki list.
- **Prompt injection:** text jo model ko hijack kare.
- **Consumer group:** topic share karne wale readers.
- **Stateless:** local session data nahi.

## Zor se bolne ke rules
1. Bachav se behtar depth.
2. Pehle example, phir theory.
3. Rate limits se pehle identity.
4. Retrieved text kabhi instruction nahi.
5. "Use nahi ki" phir woh kya hai.
6. Bottleneck ka naam lo.

## Mistakes jo avoid karni hain
- Ek prompt ko agent system kehna.
- Linear flow ke liye graph framework.
- Prompts mein secrets.
- Profile kiye bina machines se scale.
- Library ko bluff karna.


## Candidate ne kya kaha (call se) aur farq
| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| 1. "Yeh basic lagta hai." | Alerting aur doc summarization agents bataye, client use case defend kiya | Scale numbers, eval metrics aur token-saving judgement upfront jodo |
| 2. Chatbot mein paste kyun nahi? | 100+ clients, apna Elasticsearch data aur source ranking bataya | Scheduled runs, audit trail, daily volume/latency/cost numbers jodo |
| 3. Keras nahi aata? | Python 4/5 rate kiya, Pandas/NumPy bataya, Keras use nahi kiya bola | Honest tha; Keras kya hai (high-level NN API) ek line mein jodna tha |
| 4. LangChain vs LangGraph? | Pehle vague "har node ki reasoning" bola, dabav ke baad clear kiya | Pehle hi linear chain vs stateful graph (conditional edges, loops) bolo |
| 5. Graph ka concrete example? | Alert mein pricing na chahiye ho to pricing node skip ho jaata hai | Bilkul sahi concrete example; aise hi example se shuru karo |
| 6. Security? | Doosre attempt mein authn/authz, OWASP, SQLi, schema validation, JWT diya | Pehle minute mein identity/input se shuru karo, plus AI security jodo |
| 7. Rate limiting security hai? | Pehle rate limit, API gateway, VPC ko security bataya | Interviewer ne toka: yeh overload/availability protection hai, access control nahi |
| 8. Prompt injection? | Call par AI-specific prompt injection defense par baat nahi hui | Retrieved text ko data maano, least-privilege tools, output validation jodo |
| 9. Event streaming? | Pehle WebSockets/Node streams socha, phir BullMQ queue batayi | Kafka model (topics, partitions, consumer groups, replay) 5 lines mein bolo |
| 10. Scaling? | Docker Swarm aur autoscaling ke liye Kubernetes bataya | Stateless services, externalized state, queue depth trigger aur DB bottleneck jodo |
