# Engineering Manager Screen (Hinglish): AI Observability, Root-Cause Agents aur Full-Stack Fit: Quick Guide

Interview date: 2026-08-12. Tez revision. Poori explanation: [hinglish long](../long/2026-08-12-engineering-manager-screen-ai-observability-rca-agents-hinglish-long.md) | English: [quick](../../2026-08-12-engineering-manager-screen-ai-observability-rca-agents/quick/2026-08-12-engineering-manager-screen-ai-observability-rca-agents-quick.md)

Tags: ai-llm-agents, engineering-leadership, devops-cloud

## Main question
"Kya tum observability platform par AI layer bana sakte ho: hundreds of services mein root-cause analysis, token aur cost limits ke andar?"

**Ek line mein jawab:** **metrics se detect, dependency graph se scope, time aur changes ke across correlate, model dekhne se pehle evidence compress, confidence ke saath hypotheses rank, aur sirf approval aur audit ke saath act.**

## RCA pipeline chhote mein
1. Metrics se alert. 2. Graph se blast radius aur upstream suspects. 3. Time windows aur recent deploys correlate. 4. Logs cluster, slow traces chuno, anomalies summarize. 5. LLM evidence ke saath hypotheses rank karta hai. 6. Human approval, PR flow, audit. 7. Resolved incidents milte-julte case search ke liye store.

## Cross questions, point to point

| # | Sawal | Chhota jawab |
|---|---|---|
| 1 | MongoDB sharding? | Shard key se baanto. High cardinality, even spread, hamesha badhne wali key nahi. Key ke bina scatter-gather |
| 2 | Graph database? | Nodes aur relationships. Dependency map, impact analysis, Cypher |
| 3 | Scraping ki jagah AI kyun? | Alag pages, summaries, ratings rule-based nahi. Pydantic se validate |
| 4 | Token monitoring? | Har call log (user, feature, model, tokens, cost). Budgets, alerts, caching, chhote models |
| 5 | Teams ke across token spend control? | Per-team keys, quotas, gateway jo log aur enforce kare |
| 6 | DevOps? | Apna CI/CD, Kubernetes, cloud. Ek pipeline example do |
| 7 | Sirf traces kyun nahi? | Traces layer ka time dikhate hain, kyun nahi. Metrics (saturation), logs, changes ke saath milao |
| 8 | Model ke liye logs bahut zyada? | Templates counts ke saath cluster, top errors, kuch slow traces, anomaly summaries |
| 9 | Agent fixes safe kaise? | Default read-only, human approval, PR flow, audit, pichhle incidents par evaluation |
| 10 | Ideas kahan se aate hain? | Koi bhi propose, manager aur architect ke saath review, align ho to ownership |

## Kya galat gaya
- Graph database ko sirf social media se joda.
- Token monitoring "abhi nahi".
- Kubernetes halka, pipeline example nahi.
- Sharding sirf theory mein.

## 10 second mein words
- **RCA:** asli kaaran dhoondhna.
- **Trace:** ek request services ke across.
- **Blast radius:** failure kis par asar daal sakta hai.
- **pgvector:** Postgres ke andar vector search.
- **MCP:** AI tools ke liye standard connector.

## Zor se bolne ke rules
1. Signals milao, ek par bharosa mat.
2. Model se pehle compress.
3. Agent actions ko approval chahiye.
4. Pehle din se tokens log.
5. Har database ka use case naam lo.
6. Jo nahi kiya woh bolo aur kaise seekhoge.

## Mistakes jo avoid karni hain
- Model ko raw logs.
- Trace barabar cause.
- Agents ko write access.
- Evaluation set nahi.
- Hot shard key.
