# AI Startup Intro Call (Hinglish): Agentic Alerts, Evals, RAG, Memory aur Agent Harness: Quick Guide

Interview date: 2026-09-03. Tez revision. Poori explanation: [hinglish long](../long/2026-09-03-ai-startup-intro-call-agentic-alerts-evals-rag-and-agent-harness-hinglish-long.md) | English: [quick](../../2026-09-03-ai-startup-intro-call-agentic-alerts-evals-rag-and-agent-harness/quick/2026-09-03-ai-startup-intro-call-agentic-alerts-evals-rag-and-agent-harness-quick.md)

Tags: ai-llm-agents, system-design

## Main question
"Apna sabse gehra project batao. Kya yeh sach mein agentic hai? Kya poora agent stack (harness, memory, orchestration) banaya hai? Badlav kyun?"

**Ek line mein jawab:** **ek story number ke saath batao, level honestly batao (wrapper, workflow ya agent), harness ke hisse describe karo, evals dikhao, aur jo nahi banaya uska plan do.**

## Harness chhote mein
Orchestrator, agent loop (model, tool, result), typed tools, short aur long memory, step aur cost limits, state store, traces, evals, scoped credentials ke saath sandboxed runs.

## Cross questions, point to point

| # | Sawal | Chhota jawab |
|---|---|---|
| 1 | Sabse gehra project? | 30 phir 100 stocks ke alerts: 10 s se zyada latency, search tuning, cache, parallel calls se fix. Number par band karo |
| 2 | Sach mein agentic? | Model plus orchestration plus tools plus citations. Guided workflow ke kareeb, traceability ke liye jaan-boojh kar |
| 3 | Wrapper vs agent? | Wrapper: ek call. Workflow: fixed steps. Agent: model loop mein steps chunta hai |
| 4 | Memory? | Short-term har session ke liye, long-term sessions ke beech. Tay karo kya bhulna hai |
| 5 | Agent par controls? | Max steps, cost aur time budget, validation, risky actions ke liye human approval |
| 6 | Isolation? | Per-run sandbox, least privilege, shared secrets nahi |
| 7 | Models kaise chunte ho? | Cost aur quality compare karne wala eval set |
| 8 | RAG nahi banaya? | Chunk, embed, store, retrieve, rerank, cite. Alert reasons se shuru ka plan |
| 9 | Badlav kyun? | Pull: AI-native kaam, naya learning curve, hands-on rehna. Kabhi blame nahi |
| 10 | Agla round? | Use case se whiteboard design, pseudo-code, first principles. Coding task nahi |

## Kya galat gaya
- "Yeh sirf LLM hai."
- Project ka final number nahi.
- Plan ke bina "RAG seekhna baaki".
- Zikr karne ke liye scratch se agent nahi.

## 10 second mein words
- **Harness:** model ke aas-paas ka code.
- **Orchestration:** agla kaun sa step chalega.
- **Eval:** repeatable quality test.
- **Citation:** source se jura claim.
- **Sandbox:** alag-thalag run.

## Zor se bolne ke rules
1. Ek story, ek number.
2. Honest label, phir trade-off.
3. Har loop par limits.
4. Release se pehle evals.
5. "Abhi nahi, yeh mera plan hai."
6. Chhodne ki positive wajahen.

## Mistakes jo avoid karni hain
- Wrapper ko agent kehna.
- Bina limit ke agent loops.
- Bina bhulne ke memory.
- Financial claims par citations nahi.
- Agents ko broad credentials.


## Candidate ne kya kaha (call se) aur farq
| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| 1. Sabse gehra project? | 30->100 stocks alerts, search tuning, Redis cache, parallel calls, explanation layer | Final latency aur cache hit rate ka exact number nahi bataya |
| 2. Sach mein agentic? | Bola "yeh LLM hi hai, LangChain ke saath", aur ~20k data points comparison + citations bataya | Wrapper/workflow vs agent ka trade-off (traceability ke liye guided workflow) apnao |
| 3. Wrapper vs agent? | Interviewer ne kaha yeh foundation model wrapper jaisa hai | 3 levels saaf bolo: wrapper (1 call), workflow (fixed steps), agent (loop mein tools/steps) |
| 4. Memory? | Sirf short-term vector DB memory batayi; long-term personalization nahi thi | Long-term facts store aur kya bhulna hai (retention/eviction) ka rule jodo |
| 5-6. Agent par controls / Isolation? | Production harness/sandboxing scratch se nahi banaya kaha | Max steps, cost/time budget, least-privilege tools aur per-run sandbox jodo |
| 7. Models kaise chunte ho? | Cost aur quality compare karne wala eval framework aur model switching batayi | Kaafi strong point; golden set aur regression gate bhi jodo |
| 8. RAG nahi banaya? | Bola "abhi seekhna baaki hai", lekin isse trust upgrade maana | Bina plan ke mat ruko: chunk -> embed -> retrieve -> rerank -> cite plan bolo |
| 9. Badlav kyun? | Pre-AI era se join hua, agent-driven dev aur hands-on code ke kareeb rehna chahta hai | Current company ki slow raftaar ko neutral rakhkar sirf pull-based wajahen bolo |
| 10. Agla round? | Interviewer ne face-to-face whiteboard design + pseudo-code round bataya | 90-day success, agent evals aur production failures par sawal poochhne chahiye the |
