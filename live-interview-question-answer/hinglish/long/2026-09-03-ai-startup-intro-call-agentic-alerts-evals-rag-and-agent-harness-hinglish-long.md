# AI Startup Intro Call (Hinglish): Agentic Alerts, Evals, RAG, Memory aur Agent Harness: Long Guide

English version: [long](../../2026-09-03-ai-startup-intro-call-agentic-alerts-evals-rag-and-agent-harness/long/2026-09-03-ai-startup-intro-call-agentic-alerts-evals-rag-and-agent-harness-long.md) | Quick: [hinglish quick](../quick/2026-09-03-ai-startup-intro-call-agentic-alerts-evals-rag-and-agent-harness-hinglish-quick.md)

Interview date: 2026-09-03. Ek **AI startup** (pre-Series A, lagbhag do se teen saal purana, enterprise customers, ek shehar mein core team aur videsh mein founder) ke head of engineering aur product ke saath 25 minute ki **pehli call**. Call ne **teen ya chaar rounds** ki ummeed set ki: yeh intro, ek **lamba technical round in person** (design discussion, coding task nahi), ek **founder culture round**, aur kabhi kabhi **offline assignment**. Phir interviewer ne poocha **sabse gehra project**, **kya "agentic" system sach mein agentic tha**, **poore agent stack (harness, memory, orchestration) ka exposure**, **core strength**, aur **badlav kyun**. Compensation, notice period aur location ki baat is guide se jaan-boojh kar hata di gayi hai.

Tags: ai-llm-agents, system-design

## Guide kaise padhein
Har section mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer**, aur **Candidate ne kya kiya / kya jodna chahiye**.

---

## Words jo chahiye

| Word | Easy matlab |
|---|---|
| **Agent** | Aisa loop jisme model goal ki taraf tools aur actions chunta hai |
| **Agent harness** | Model ke aas-paas ka code: loop, tools, memory, limits, logging |
| **Orchestration** | Tay karna kaun sa agent ya step agla chalega, aur state aage dena |
| **Short-term memory** | Agent ek session mein jo rakhta hai |
| **Long-term memory** | Sessions ke beech rakhe facts (preferences, history) |
| **RAG** | Pehle relevant documents retrieve karo, phir model ko unse jawab dene do |
| **Eval** | Repeatable test jo model output ko score karta hai |
| **Sandbox** | Alag-thalag environment jahan agent limited access ke saath chalta hai |
| **Citation** | Har claim se uske source ka link |

---

## Part 1: Opening

### Cross Question 1: "Apna background aur sabse zaroori kaam batao."

**Candidate ne kya jawab diya:** Candidate ne 8 saal ki coding (college se shuruat), pehli job mein solo engineer (0 se ~5k users), aur abhi 3 engineers ko lead karke sentiment platform ko 0 se 100+ clients (~400-500 DAU) tak pahunchane ki story batayi.

**Yeh asal mein kya poochta hai:** "Kya tum scope, numbers aur result ke saath story suna sakte ho?"

**Ek strong answer (lagbhag 90 second):** ek line mein tum kaun ho, phir **ek story**: *problem, constraint, tumne kya decide kiya, result*.

**Farq / kya jodna hai:** Facts aur scale numbers achhe the; intro ko us ek project par end karna chahiye tha jiske baare mein tum chahte ho interviewer aage poochhe.

### Cross Question 2: "Aur gehre jao: architecture, technologies, complexity, tumhara focus."

**Candidate ne kya jawab diya:** Candidate ne alerting system ki story batayi (30 se 100 stocks scale, >10s latency se Redis cache, Python serverless functions, search DB tuning aur parallel calls ke saath fix), aur baad mein explanation layer jodi, lekin final latency ya cache hit rate nahi bataya.

**Ek strong answer (alerting story, structured):**
1. **Problem:** **30 stocks** ke alerts beta mein kaam karte the lekin **10 second se zyada** lagte the, aur product ko **100 stocks** tak scale karna tha. Dus second intezaar karne wala user matlab koi product nahi.
2. **Wajahen:** kai services ek doosre ko call karti thi, third-party **price APIs**, aur **hot stocks** (news, vivad) jo data ke spikes banate the.
3. **Fixes:**
   - **Search database optimize karo** (query shape, indexes, aggregations).
   - Repeated reads ke liye **cache layer** (Redis) jodo.
   - Compute steps ke liye **Python serverless functions**, plus third-party price data.
   - Flow ko **refactor** karo taaki independent calls **parallel** chalein.
4. **Edge cases aur trust:** alert **investor ke paise ka decision** chalata hai, isliye galat results bharosa tod dete hain.
5. **Agla step:** ek **explanation layer**: har alert batata hai **kyun**, **citations** ke saath, aur user chat assistant se **follow-up sawal** pooch sakta hai ("Apple kyun, Amazon kyun nahi?").
6. **Result:** ek number bolo (latency 10 s se zyada se X s se kam).

**Farq / kya jodna hai:** Bottlenecks aur fixes achhe bataye; bas story ko ek concrete final number (jaise final latency aur cache hit rate) par band karna baaki tha.

---

## Part 2: "Kya yeh sach mein agentic hai?"

### Yeh asal mein kya poochta hai

"Kya tum **agentic** word sahi use karte ho? Kya tum **wrapper** aur **agent system** ka fark jaante ho?"

### Ek strong answer

**Honest aur precise** raho:

| Level | Kya karta hai |
|---|---|
| **Prompt wrapper** | Context paste karke ek model call |
| **Workflow / pipeline** | Fixed steps: retrieve, rank, model call, format |
| **Agent** | Model **tools aur agle steps chunta hai** loop mein jab tak goal poora na ho, memory aur limits ke saath |

Bolo: "Yeh **orchestration wala model** hai (LangChain jaisa framework), hamare data par **tool calls**, aur **citations**. Yeh free agent se zyada **guided workflow** ke kareeb hai, aur maine ise jaan-boojh kar chuna, kyunki **financial jawab traceable hona chahiye**."

**Candidate ne kya kaha:** "Yeh sirf LLM hai, peeche LangChain ke saath." Phir usne **comparison answer** samjhaya: user ek stock ke baare mein poochta hai, aur assistant use doosre strong-buy stocks se lagbhag **20,000 data points** se compare karta hai, phir wajahon ke liye citations dikhata hai. **Achha.** Interviewer ka remark ("yeh foundation model ke aas-paas lipta bot jyada hai") sahi tha. Word ka bachav karne ki jagah **trade-off ko apnao**.

---

## Part 3: "Kya tumne poora agent ecosystem banaya hai?"

### Yeh asal mein kya poochta hai

"Kya tum **model ke aas-paas ke hisse** samajhte ho: harness, memory, orchestration, deployment aur isolation?"

### Ek strong answer: harness ke hisse

```text
user request
   -> orchestrator (decides which agent or step runs next)
   -> agent loop: model call -> tool call -> result -> model call ... until done or limit
        tools: search, database queries, calculators, APIs (typed, validated, permissioned)
        memory: short-term (this session) + long-term (user facts, past runs)
        guards: max steps, time and cost budget, output validation, human approval for risky actions
   -> state store (so a run can pause, resume, retry)
   -> observability: traces of every step, token cost, latency, failures
   -> evals: test sets that run before each release
deployment: each agent run in an isolated sandbox (container), with scoped credentials
```

Key design points:
- **Tools** ko strict schema aur **least privilege** chahiye.
- **Memory:** retrieval ke liye vector store, facts ke liye database; **tay karo kya bhulna hai**.
- **Failure handling:** cap ke saath retries, fallbacks, aur **safe "mujhe nahi pata"**.
- **Isolation:** per-run sandboxes, network aur files par limits, **shared secrets nahi**.
- **Frameworks:** LangChain aur LangGraph structure dete hain; jaano **woh kya chhupate hain** (state, retries, tracing).

### Candidate ne kya kaha

- **Evals maujood hain:** ek evaluation framework **models ko cost aur quality ke liye compare** karta hai, aur team results par **models ke beech move** karti hai. Strong point.
- **Memory:** sirf **short-term memory** ke liye vector database; **long-term user memory nahi** aur abhi personalization nahi.
- **RAG:** "Abhi seekhna baaki hai", lekin woh ise **bada trust upgrade** maanta hai.
- **Agents scratch se:** frameworks (LangChain, LangGraph) se banaye, scratch se nahi.
- **Kyun:** **bahut lean team** (chaar log) jisme product manager nahi, isliye usne product manager ka kaam bhi kiya: user interviews aur client meetings.

**Is jawab ko behtar kaise banayein:** **plan** ke bina "abhi seekhna baaki hai" mat bolo. Bolo: "Maine production mein retrieval pipeline nahi banayi. Main shape jaanta hoon: chunk, embed, store, retrieve, rerank, cite. Main apne alert reasons ko pehle corpus ki tarah lekar shuru karunga aur answer faithfulness naapunga." Aur **ghar par chhota harness banao** (do tools, memory aur step limit wala loop) taaki bol sako "maine banaya hai".

---

## Part 4: Strength, motivation aur fit

### Cross Question: "Backend-heavy ya front-end-heavy?"

**Candidate ne kya jawab diya:** Candidate ne kaha ki woh kisi ek ko nahi chunega kyunki 6 saal se end-to-end (frontend, backend, architecture) kaam karna pasand karta hai.

**Ek strong answer:** "**Choice se full-stack.** Meri taakat **user problem se shipped feature tak jaana** hai: user experience, architecture aur delivery speed. Startup mein **speed survival tay karti hai**, isliye mujhe **end-to-end ownership** pasand hai."

**Farq / kya jodna hai:** Full-stack mindset sahi tha; ek concrete example jodo jahan dono sides own karne se delivery time bacha.

### Cross Question: "Badlav kyun chahte ho?"

**Candidate ne kya jawab diya:** Candidate ne kaha ki woh pre-AI era mein join hua tha, ab agent-driven development aur AI-native kaam chahta hai, current company mein growth/raftaar slow lagi, aur woh lead level par bhi hands-on code ke kareeb rehna chahta hai.

**Yeh asal mein kya poochta hai:** "Kya tum hamein bhi unhi wajahon se chhodoge?"

**Ek strong answer (positive framing):**
- **Pull, push nahi:** "Mujhe **AI-native product work** aur aisi team chahiye jo field ki raftaar se chale."
- **Growth:** "Teen saal baad main product achhe se jaanta hoon; mujhe **naya learning curve** chahiye."
- **Role shape:** "Main lead level par **hands-on engineer** rehna chahta hoon, code se door nahi jaana."
- Current employer ka **kabhi blame nahi**.

**Farq / kya jodna hai:** AI-native work aur hands-on rehne ki wajah strong thi; bas current company ki raftaar par neutral rehkar sirf pull-based growth points bolo.

### Role ke baare mein interviewer ka heads-up

Company ka **apna AI architecture** hai (apna agent system, harness aur knowledge store), **Python aur Django** back end, aur **product engineers ko bhi AI par kaam karna padta hai**. Sawal "**AI seekhne mein tumhari ruchi**" asal mein hai: "Kya tum core stack seekh loge?" Candidate ne haan kaha ("sirf full stack ki jagah AI plus full stack"). **Aisi cheez ka example jodo jo tumne jaldi seekhi.**

---

## Part 5: Agla round kaisa dikhta hai

Interviewer ne describe kiya: **face-to-face design session**. Woh **ek use case** dete hain, tum **whiteboard aur pseudo-code** likhte ho, aur woh discuss karte hain. **Coding assignment nahi**, kyunki "agent code likh sakta hai; jo matter karta hai woh **first-principles thinking** aur **sahi design** hai, plus code review aur badalna".

**Taiyaari kaise karein:**
1. **Roz ek design** zor se practice karo: requirements, data, flow, failure modes, trade-offs.
2. **Agent-system designs** practice karo: support agent, research agent, alert-explanation agent. Hamesha **tools, memory, limits, evals aur observability** shamil karo.
3. Poora code nahi, **pseudo-code** likho. Batao **kya test karoge**.
4. **Do stories** taiyaar rakho jahan flaw milne par design badla.

**Sawal jo candidate pooch sakta tha:** "Achhe pehle 90 din kaise dikhte hain?", "Aaj agent quality kaise evaluate karte hain?", "Production mein sabse zyada kya tootta hai?".

---

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| "Yeh sirf LLM hai" | Teen levels use karo: wrapper, workflow, agent. Trade-off apnao |
| Alert project ke final numbers nahi | Har story ko naapa hua result se band karo |
| "RAG seekhna baaki" | RAG pipeline ka shape aur plan batao |
| Scratch se agent nahi | Ghar par chhota harness banao aur zikr karo |
| Badlav ki wajah mein raftaar aur management aaya | Sirf pull-based, positive wajahen |
| Lambe jawab | 90 second ka target, phir ruko |

## Common mistakes

- Ek-call wrapper ko agent kehna.
- Agent loop par limits nahi (cost aur loops bhaag jaate hain).
- Memory mein kya bhulna hai ka rule nahi.
- Financial claims par citations nahi.
- Broad credentials wale agents.
- Evaluation set ke bina ship karna.

## Practice questions (jawab dhako, zor se bolo)

1. Wrapper, workflow ya agent: kaise pata chalta hai?
2. Agent harness design karo. Hisse kya hain?
3. Agent ko short-term aur long-term memory kaise doge?
4. Agent ko hamesha chalne ya zyada kharch karne se kaise rokoge?
5. Agent runs ko sandbox kaise karoge?
6. Har release se pehle agent ko kaise evaluate karoge?
7. RAG kab use karte ho, aur uske steps kya hain?
8. Alerting story 90 second mein number ke saath batao.
9. Job kyun badalni hai, do positive sentences mein?
10. Interviewer se unke agent stack ke baare mein kya poochhoge?
