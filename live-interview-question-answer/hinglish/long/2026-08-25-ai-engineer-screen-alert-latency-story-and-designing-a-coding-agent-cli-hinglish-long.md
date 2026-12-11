# AI Engineer Screen (Hinglish): Alert Latency Story aur Coding-Agent CLI Design: Long Guide

English version: [long](../../2026-08-25-ai-engineer-screen-alert-latency-story-and-designing-a-coding-agent-cli/long/2026-08-25-ai-engineer-screen-alert-latency-story-and-designing-a-coding-agent-cli-long.md) | Quick: [hinglish quick](../quick/2026-08-25-ai-engineer-screen-alert-latency-story-and-designing-a-coding-agent-cli-hinglish-quick.md)

Interview date: 2026-08-25. Ek **early-stage startup** (lagbhag baarah engineers, product abhi ban raha hai, har engineer **ek feature own karta hai** aur customers se baat karta hai) ke engineer ke saath 18 minute ka **pehla technical screen**. Interviewer ne resume padha tha aur introduction chhod diya. Sawal: **ek mazedaar ya challenging problem**, **use hue tools**, **akele ya lead**, **open-source agent tools**, **kya tumne Postgres, Redis aur Elasticsearch jaise tools ke internals padhe hain**, **kaun se AI coding tools use karte ho aur kyun**, aur ek design sawal: **"agar tumhare paas sirf model API ho, to aaj ke use hone wale coding-agent command-line tool jaisa kaise banaoge?"** Tool calls, code likhna aur verify karna follow-ups the.

Tags: ai-llm-agents, caching-queues-search, databases-sql

## Guide kaise padhein
Har section mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer**, aur **Candidate ne kya kiya / kya jodna chahiye**.

---

## Words jo chahiye

| Word | Easy matlab |
|---|---|
| **Deterministic** | Fixed rules wala plain code, koi model nahi |
| **TTL** | Time to live: cached value kitni der valid rehti hai |
| **Cache pre-warming** | Users ke poochhne se pehle scheduled job se cache bharna |
| **Agent loop** | Model call, tool call, result, model call, jab tak ho na jaaye |
| **Tool call** | Model program se function chalane ko kehta hai (file padhna, command chalana) |
| **Sub-agent** | Ek task ke liye apne context wala helper agent |
| **Context compaction** | Context window mein fit karne ke liye purane messages ki summary |
| **MCP** | Bahari tools aur data ko agent mein plug karne ka standard tareeka |
| **Sandbox / permission prompt** | Agent files badalne ya commands chalane se pehle limits aur approvals |

---

## Part 1: "Pichhle kuch saal ki ek mazedaar ya challenging problem"

### Yeh asal mein kya poochta hai

"Dikhao ki tum **system ko step by step debug aur improve kaise karte ho**, **numbers** ke saath."

### Candidate ki story (dobara structure ki hui)

**Problem:** traders ke liye real-time aur **pre-market momentum alerts**. **Bina kisi AI ke**, deterministic code, serverless functions aur kai microservices ke saath banaya (bahari API se price data, doosri service se authentication, ek search database).

**Phases aur numbers:**

| Step | Kya badla | Alerts load hone ka time |
|---|---|---|
| **Shuruat** | Services **ek ke baad ek** call hoti thi; har stock ke liye ek call; code interns ne jaldi mein likha | **30 second ya zyada** |
| **Refactor** | **Saare stocks ek request mein** bhejo; ingestion aur **aggregation queries** behtar | **lagbhag 10 second** |
| **Cache** | Result ko **15-minute TTL** ke saath cache (alerts har 15 minute refresh) aur **cron job jo cache pehle se bhar de** taaki users cold start na dekhein; aur aggregation tuning | **lagbhag 1.5 second**, aur cache ke saath **0.5 second se kam** |

**Baad ka scope:** **100+ clients** ko serve karta hai; ek flow se **kai** tak badhaya, **portfolio checks** samet (jinhe relational database aur authentication service chahiye thi).

**Yeh strong story kyun hai:** **pehle aur baad naapa**, **asli bottleneck dhoondha** (sequential calls), **pehle sasti cheez fix ki** (batching), **phir refresh plan ke saath caching jodi**.

**Ise aur mazboot kaise banayein:**
- Batao **kaise naapa** (traces, logs, dashboard).
- **Cache invalidation aur failure behavior** jodo: "agar pre-population fail ho, to **N minute tak stale data serve** karo aur alert uthao."
- **Trade-off** jodo: **freshness vs speed** (15-minute data is product ke liye theek hai).
- Bolo **aage kya karoge** (har user ke liye precompute, updates stream).

### "Akele the ya lead kar rahe the?"

**Ek strong answer:** "**Pehle akela**: maine front end, back end aur deployment design kiya. **Baad mein lead bana**, aur team ke saath ise badhaya aur ek **agentic explanation layer** jodna shuru kiya (users poochte hain alert **kyun** aaya)." Candidate ne bilkul yahi kaha.

---

## Part 2: "Open-source agent tools? Internals dekhe hain?"

### Cross Question: "Kya tumne dekha hai ki Postgres, Redis ya Elasticsearch jaise tools andar se kaise kaam karte hain?"

**Candidate ne kya jawab diya:** Candidate ne kaha ki usne Redis, Postgres aur Elasticsearch ke internals sirf theoretical point of view se dekhe hain, kyunki uske use cases ko deep internals mein jaane ki zaroorat nahi padi.

**Yeh asal mein kya poochta hai:** "Kya tum samajhte ho tumhare tools **aise kyun** behave karte hain, sirf unhe call karna nahi?"

**Ek strong answer:** do ya teen concrete internals batao jo tum jaante ho:

- **Postgres:** **MVCC** (readers writers ko block nahi karte; purane row versions **vacuum** se saaf hote hain), durability ke liye **write-ahead log**, **B-tree indexes**, **query planner** (`EXPLAIN`).
- **Redis:** **single-threaded command execution** (tez, locks nahi, lekin ek slow command sabko block kare), **in-memory aur optional persistence** (snapshots aur append-only file), **eviction policies**, data structures.
- **Elasticsearch:** **inverted index**, **shards aur replicas**, **segments** jo background mein merge hote hain, **near-real-time** refresh, **BM25** scoring.

**Farq / kya jodna hai:** Sirf "theoretical padha hai" kehne ke bajaye har tool ke 2-3 concrete internals (jaise MVCC/WAL, single-threaded Redis/eviction, inverted index/shards) aur unhe apni caching/search problem se jodna chahiye tha.

---

## Part 3: "Kaun se AI coding tools use karte ho, aur kyun?"

**Ek strong answer:** brand names nahi, **har choice ki wajah** ke saath workflow:
- **Planning aur specs** ek **strong, slow model** se (wide context chahiye).
- Spec aur context ke baad **AI editor mein fast model** se **implementation** (**front-end kaam, refactors, chhote tasks**), aur kaam ke bade hisse ke liye **strong model**.
- **Pehla code review** pull request par **automated reviewer** se, phir **human**.
- **Sabke liye sabse strong model kyun nahi?** **Cost aur usage limits**, aur **speed**: fast model chhote edits jaldi khatam karta hai. **Model ka size task ke size se match karo.**

Candidate ne bilkul yahi diya. **Quality control par ek sentence jodo:** "**har badlav par tests chalte hain** aur **main har diff padhta hoon**."

---

## Part 4: Design sawal: "Sirf model API se coding-agent CLI banao"

### Yeh asal mein kya poochta hai

"Kya tum **agent product design** kar sakte ho: uska loop, tools, safety, memory aur verification?"

### Candidate ne kya kaha

Components: **CLI authentication**, ek **CLI framework**, **slash commands** (model badlo, configuration user ki machine par), **nodes ke graph** ke zariye orchestrate hue **sub-agents**, ek **main agent** plus sub-agents, **session memory aur global memory**, **MCP integration** (issue tracker, notes, source host), mode ke hisaab se **tool calls** (manual, plan, auto edit) **permission prompts** ke saath, aur har directory ke liye **file-system permission**. Feature-level ki **achhi list**, lekin interviewer ke follow-up ("**tool calls, khud code likhna aur phir verify karna?**") ko **loop aur verification** par aur gehrai chahiye thi.

### Ek strong design (components aur flow)

```text
user types a task in the terminal
   |
CLI shell: input, streaming output, slash commands, config, auth, session store
   |
Agent loop (the core):
   1. build the prompt: system rules + project instructions file + conversation + tool list
   2. call the model API (stream the response)
   3. if the model asks for tool calls -> check permission -> run -> return results to the model
   4. repeat until the model says it is done, or a step/cost/time limit is hit
   |
Tools (each with a strict schema):
   read_file, search (grep/glob), edit_file (exact string patch), write_file, run_shell, web_fetch, task (spawn sub-agent), MCP tools
   |
Safety layer:
   permission modes (ask, plan-only/read-only, auto-edit), allow/deny lists per command and path,
   sandboxed working directory, no network by default, secrets never echoed
   |
Context management:
   token budget, trimming big tool outputs, compaction (summarize old turns), memory files (project and user level)
   |
Verification (this is what makes it a coding agent, not a text generator):
   after edits run formatter, linter, type check and tests; feed failures back to the model; limit retries
   show a diff and let the user accept or reject; checkpoints for undo
   |
Sub-agents: separate context for research or review; return a short summary to the main agent
Observability: logs of every call, token and cost counters, replay of a session
```

**Zor se bolne wale key design points:**
1. **Loop hi product hai.** Baaki sab usko support karta hai.
2. **Edits precise patches ke roop mein**, poori-file rewrite nahi, taaki badlav reviewable aur safe rahein.
3. **Permissions default mein restrictive**; user unhe badhata hai.
4. **Verification loop band karta hai:** tests chalao aur output ko agla prompt banao.
5. **Limits:** max steps, max tokens, timeouts, aur **stop button**.
6. **Context kam hai:** compact karo, sab kuch padhne ki jagah search karo, aur project rules ek file mein rakho.
7. **Sub-agents** shor wala kaam alag karte hain aur main context bachate hain.
8. **Evaluation:** har release se pehle **known results wale sample tasks** ka set.

**Candidate ke jawab se compare:** usne **UX, memory, sub-agents, MCP aur permissions** cover kiye; **gap** tha **loop ki details, edit mechanism aur verify-and-retry cycle**.

---

## Part 5: Candidate ke sawal aur team ke kaam karne ka tareeka

Interviewer ka jawab: **product feature-complete nahi hai**; **har engineer ek feature end to end own karta hai**: customers ya market research, design, team ko present, aur release ke baad **feedback collect aur zimmedar rehna**. Lagbhag **baarah engineers**. **Abhi ka sabse mushkil kaam** poore product mein **agents integrate karna** hai; maujooda **extraction service** (agents PDFs se text padhte hain) **extraction ke liye code generate karne** ki taraf ja rahi hai jo **cacheable** hai, ek **cloud-provider research paper** par based.

**Achhe follow-up sawal:**
- "Extraction quality kaise naapte ho, aur failure mode kya hai?"
- "Generated extraction code ka review ya sandboxing kaise hota hai?"
- "Agle round (ek ghanta) mein kya shamil hai?"

Candidate ka apna note: yeh **forward-deployed-style** role hai aur agla round dikhayega kitna gehra hai.

---

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| Alert story mein phases the lekin method kam | Bolo kaise naapa aur kaun sa failure behavior chuna |
| Internals sirf "theoretical" | Har tool ke teen concrete internals yaad karo |
| CLI design feature level par raha | Loop, tools, permissions, context, verification draw karo |
| Evaluation ka zikr nahi | Regression ke liye sample tasks ka set jodo |
| Agent par limits nahi batayi | Max steps, tokens, time, cost, aur stop |

## Common mistakes

- Invalidation ya refresh plan ke bina caching.
- Pehle aur baad ke bina speedup claim karna.
- Agent ka poori-file rewrite.
- Edits ke baad verification step nahi.
- Bina limit ke loops aur costs.
- Poore repositories ko context mein padhna.

## Practice questions (jawab dhako, zor se bolo)

1. 30 s se 0.5 s ki story method aur trade-off ke saath batao.
2. Cache pre-population fail ho to users ka kya hota hai?
3. Postgres, Redis aur Elasticsearch ke do-do concrete internals batao.
4. Planning aur implementing ke liye alag models kyun?
5. Coding-agent CLI ka agent loop draw karo.
6. Use kaun se tools chahiye, aur edits kaise apply hote hain?
7. Use unsafe commands chalane se kaise rokoge?
8. Woh apna kaam khud verify kaise karta hai?
9. Limited context window ko kaise manage karoge?
10. Har release se pehle ise kaise evaluate karoge?
