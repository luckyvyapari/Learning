# AI-Native Startup Technical Screen (Hinglish): Agent-Assisted Workflow, Agents Ko Kya Nahi Karna Chahiye, aur Monorepo: Quick Guide

Interview date: 2026-09-09. Tez revision. Poori explanation: [hinglish long](../long/2026-09-09-ai-native-startup-technical-screen-agent-assisted-workflow-limits-and-monorepo-hinglish-long.md) | English: [quick](../../2026-09-09-ai-native-startup-technical-screen-agent-assisted-workflow-limits-and-monorepo/quick/2026-09-09-ai-native-startup-technical-screen-agent-assisted-workflow-limits-and-monorepo-quick.md)

Tags: ai-llm-agents, engineering-practices, devops-cloud

## Main question
"Tumhare kaam ka kitna agents karte hain? Tumhari pipeline kya hai? Agents ko kya nahi karne doge? Monorepo kyun? Kaisa role chahte ho?"

**Ek line mein jawab:** **pehle plan aur spec, agents chhote issues mein build aur test karte hain, automated review phir human review, agents kuch bhi draft kar sakte hain lekin sirf narrow reviewed permissions ke saath act, aur security, databases aur cross-service design par humans rakho.**

## Pipeline chhote mein
Plan, sawal poochhne wale skill se spec, issues mein todo, project rules ke saath build, bahut saare tests, automated PR review, human review, pipeline checks, release.

## Cross questions, point to point

| # | Sawal | Chhota jawab |
|---|---|---|
| 1 | Feature gating? | Flag tay karta hai kaun feature dekhega. Gradual rollout, plans, kill switch, tests |
| 2 | Monorepo ke fayde? | Ek source of truth, atomic changes, reuse, consistent tooling, aasaan refactors |
| 3 | Monorepo ki costs? | Build time, mota access, bada repository, ek language ke saath behtar |
| 4 | Framework ya apna harness? | Speed ke liye frameworks. State, retries, tracing ka control chahiye to apna harness |
| 5 | Tumhari agent pipeline? | Stages table: plan, spec, build, test, review, ship, har ek par tumhara review |
| 6 | Haath ke code ka hissa? | Paanch percent se kam, lekin main sab design, review aur test karta hoon. Results do |
| 7 | Agents ko kya nahi? | Security code, production database, cross-service design, releases |
| 8 | Safely kaise allow? | Sirf draft, human apply karta hai, read-only access, pipeline mein approvals |
| 9 | DevOps exposure? | Jo banaya batao, jo nahi chalaya woh bhi bolo |
| 10 | Kaisa role chahte ho? | Product aur tech ka intersection, design aur customers, agents routine kaam sambhalte hain |

## Kya galat gaya
- Monorepo ka chhota jawab.
- Trade-off ke bina sirf-framework jawab.
- Problem solving ke baare mein negative sunai dene wali wajah.
- General DevOps claim.

## 10 second mein words
- **Gating:** har user ke liye flag.
- **Harness:** model ke aas-paas ka code.
- **Least privilege:** minimum access.
- **Human in the loop:** insaan approve karta hai.
- **Configurable:** customers settings badalte hain, code nahi.

## Zor se bolne ke rules
1. Agents draft karte hain, humans decide.
2. Code se pehle specs.
3. Narrow permissions.
4. Claims ke liye results dikhao.
5. Cloud scope honest.
6. Role ki language positive.

## Mistakes jo avoid karni hain
- Agents ko production write access.
- Design ka koi human owner nahi.
- Flags kabhi hataye nahi.
- Caching ke bina monorepo.
- "Agents sab kuch karte hain" bolna.


## Candidate ne kya kaha (call se) aur farq
| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| 1. Feature gating? | Recording call ke beech mein feature gating ke end par shuru hui | Flags ke uses (gradual rollout, kill switch, A/B) aur purane flags hatana bolo |
| 2-3. Monorepo ke fayde / costs? | Bola single language (JavaScript/Next.js) ke liye monorepo achha hai | Atomic commits, single source of truth aur build caching ki zaroorat jodo |
| 4. Framework ya apna harness? | LangChain aur LangGraph frameworks use karne ki baat ki | Speed vs control trade-off aur custom harness ke components (loop, state, tracing) bolo |
| 5-6. Agent pipeline / Haath ka code? | Plan -> "grill me" spec -> issues -> build -> tests -> auto + human review; <5% manual code | Metrics (bugs kam, review time) aur ownership proofs se claim support karo |
| 7-8. Agents ko kya nahi / Safely kaise? | Security, inter-service communication, cross-functional design aur DB (no Postgres MCP) | Principle jodo: agents draft kar sakte hain, sirf narrow permissions se act karein |
| 9. DevOps exposure? | AWS aur GCP dono, solo engineer se servers banaye, "DevOps specialist nahi" | Concrete items (containers, LB, managed DB, secrets, CI) aur K8s scope saaf bolo |
| 10. Kaisa role chahte ho? | End-to-end ownership batayi par "problem solving ka excitement khatam" bola | Negative phrasing hatao: agents routine karte hain, main design aur customers par focus karta hoon |
