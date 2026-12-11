# AI Full-Stack Vendor Screen (Hinglish): LangChain vs LangGraph, Security, Queues aur Scaling: Long Guide

English version: [long](../../2026-08-21-ai-full-stack-vendor-screen-langchain-vs-langgraph-security-queues-and-scaling/long/2026-08-21-ai-full-stack-vendor-screen-langchain-vs-langgraph-security-queues-and-scaling-long.md) | Quick: [hinglish quick](../quick/2026-08-21-ai-full-stack-vendor-screen-langchain-vs-langgraph-security-queues-and-scaling-hinglish-quick.md)

Interview date: 2026-08-21. Ek staffing-style client ke liye ek **AI full-stack** role ki 18 minute ki **screening call**, jo recruiter aur technical interviewer ne chalayi (cameras band). Interviewer ne **AI use cases** ke baare mein poocha, pehle ko **"bahut basic lagta hai"** kaha, **kuch bhi large scale** maanga, phir **Python skill, NumPy aur Keras, LangChain vs LangGraph (aur ek ko doosre par kyun), security, event streaming, horizontal aur vertical scaling, UI frameworks aur monorepo** par gaya. Result tha "hum aapka profile submit karenge".

Tags: ai-llm-agents, security-auth, system-design, caching-queues-search

## Guide kaise padhein
Har section mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer**, aur **Candidate ne kya kiya / kya jodna chahiye**.

---

## Words jo chahiye

| Word | Easy matlab |
|---|---|
| **Agent** | Aisa model jo loop mein tools aur steps chunta hai |
| **LangChain** | Model calls, tools aur retrievers ko chain karne ka toolkit |
| **LangGraph** | Agent ko nodes aur edges ke graph ke roop mein state ke saath model karne ki library |
| **Conditional edge** | Rule jo current state se agla node chunta hai |
| **OWASP** | Sabse aam web security risks ki list |
| **Prompt injection** | Aisa text jo model ko apni instructions ignore karne par bahkata hai |
| **Event streaming** | Events ko log ya queue se guzarna (jaise Kafka) |
| **Horizontal / vertical scaling** | Zyada machines / bada machine |
| **Monorepo** | Kai apps aur shared packages ke saath ek repository |

---

## Part 1: Opening sawal

### Cross Question 1: "Kaun se AI use cases kiye hain?" ("Yeh bahut basic lagta hai.")

**Yeh asal mein kya poochta hai:** "Kya **depth, scale aur tumhara apna judgement** hai, ya sirf model ko calls?"

**Ek strong answer:** "basic" par behes mat karo. **Teen hisson mein depth jodo: design, scale, evidence.**

Candidate ne bataya:
1. Alerting system ke andar **agents** jo diye gaye data se behtar alert reasoning likhte hain (LangChain se bane).
2. **Ek orchestrator aur kai agents wala document summarization system**: ek **language aur intent** detect karta hai, doosra **source value** score karta hai (anonymous user ki post ki value established publisher ke article se kam). Documents **search database se pages mein khinche jaate hain, rank hote hain, high-value pehle summarize hote hain, HTML report mein jode jaate hain, aur email hote hain**. Yeh **looping job** hai, isliye time lagta hai.

**Ise demo ki jagah engineering kaise sunayein:**
- **Scale:** "ek run mein **20,000 documents** tak; **N ke pages**; queue aur retries wala **async job**."
- **Quality:** "N documents ka **evaluation set**, **faithfulness check**, aur **har report ki cost**."
- **Judgement:** "**source value se ranking** ne kam-value text par kharch hue tokens X percent kam kiye."
- **Impact:** "**100+ clients** roz use karte hain."

### Cross Question 2: "Bahut bade scale par kya kiya hai? Input aur output kya hai?"

Interviewer ka point: "Documents ki summaries kisi bhi chatbot mein paste karke ho sakti hain. **Tum kya jodte ho?**" **Ek strong answer:** system **automation, scale, ranking, freshness, delivery aur governance** jodta hai: **scheduled** runs, **hamara apna data** (khula web nahi), **source weighting**, **consistent format**, **email se delivery**, **audit trail**. **Numbers** ke saath bolo (roz ka volume, latency, cost).

---

## Part 2: Python aur libraries

### "Python proficiency paanch mein se kitni? NumPy? Keras?"

**Ek strong answer:** honestly rate karo (candidate ne **chaar** kaha), **kya use kiya** batao (data kaam ke liye pandas aur NumPy), aur **Keras** ke liye: "Maine **use nahi kiya**; main **application aur agent side** par kaam karta hoon, model training par nahi. Mujhe pata hai yeh **high-level neural network API** hai, aur zaroorat par seekh sakta hoon." Jo library use nahi ki use **bluff mat karo**. Interviewers aksar agla detail poochte hain.

---

## Part 3: LangChain vs LangGraph

### Yeh asal mein kya poochta hai

"Kya tum **problem ke shape se tools chunte ho**?"

### Ek strong answer

| | LangChain | LangGraph |
|---|---|---|
| Shape | **Chains**: zyadatar linear steps ka flow | **Graph**: nodes (steps ya agents) aur edges, **shared state** ke saath |
| Control flow | Simple branching | **Conditional edges, loops, retries, parallel branches** |
| State | Chain ke saath aage jaati hai | **Explicit state object**, checkpointing, pause aur resume |
| Best for | Retrieval plus prompt plus parse, simple tools | **Multi-step agents**, human-in-the-loop, lambe chalne wale workflows |
| Cost | Kam overhead | Zyada design effort, behtar control |

**Rule:** **sabse simple tool jo fit ho** use karo. Linear aur predictable: chain (ya plain code). **Branching, loops, retries ya approvals**: graph.

### Candidate ne kya kaha (do baar dabaye jaane ke baad)

"Linear flows ke liye LangChain: data kheencho, validate, sub-agents chalao. **LangGraph ek jagah**: alerting mein, **agar alert ko pricing nahi chahiye to pricing node skip ho jaata hai**: **conditional workflow**." **Yeh sahi jawab hai.** Pehla jawab ("har node ki apni reasoning capability hai") kamzor tha; doosra, **concrete conditional-skip example** ke saath, strong tha. **Example se shuru karo.**

---

## Part 4: Security

### Cross Question: "Apne project mein security issues kaise sambhalte ho?"

**Interviewer ne kya kaha:** candidate ka pehla jawab (**rate limiting, API gateway, private network**) **overload se bachav** hai, **poori security nahi**.

**Ek strong answer (layers):**

| Layer | Controls |
|---|---|
| **Identity** | Authentication (sessions ya chhoti expiry wala **JWT**), **har resource ke liye authorization** (kya yeh user yeh record dekh sakta hai?), admins ke liye **multi-factor** |
| **Input** | Har field ka **validation**, parameterized queries (**SQL injection**), output encoding (**XSS**), **CSRF** protection, file upload checks |
| **Transport aur data** | Sab jagah **TLS**, **encryption at rest**, **secrets manager mein** (code mein nahi), least-privilege database users |
| **Network** | Private subnets, security groups, **WAF**, har client ke liye **rate limits** aur quotas |
| **Dependencies** | Scanning, pinned versions, regular updates |
| **AI-specific** | **Prompt injection** defense (retrieved text ko data maano, instructions kabhi nahi), **tool permissions** (least privilege, allow-lists), **output validation**, **prompts mein secrets nahi**, **PII redaction**, savdhani se logging |
| **Monitoring** | Audit logs, unusual access par alerts, dashboards |

Candidate ne phir **authentication, authorization, OWASP mitigation, SQL-injection checks, schema validation, JWT aur observability dashboards** jode. **Achha doosra jawab.** Pehle minute mein **identity aur input handling se shuru karo**, phir rate limits ko availability protection ke roop mein batao.

---

## Part 5: Streaming, scaling aur front end

### Cross Question: "Kaun se event streaming tools par kaam kiya hai?"

Interviewer ka matlab **Kafka**-style event streaming tha. Candidate ne pehle **web sockets** aur **Node streams** socha, phir **job queue (BullMQ)** se jawab diya kyunki "scale itna bada nahi hai". **Behtar:** "Maine background kaam ke liye **Redis par job queue** use ki hai. Event streaming ke liye mujhe **Kafka model** pata hai: topics, partitions, consumer groups, offsets aur replay. Jab **replay, kai consumers aur high throughput** chahiye hoga tab main ise chunta." (Production mein na chalaya ho tab bhi model batao.)

### Cross Question: "Horizontally aur vertically scale kaise karte ho?"

**Ek strong answer:**
- **Vertical:** bada machine: tez, limited, ek single point of failure.
- **Horizontal:** **load balancer** ke peeche **stateless** services, CPU, memory ya queue depth par **autoscaling**; **state bahar** (database, cache, object storage); **database** read replicas, indexes, partitioning.
- Candidate: abhi **Docker Swarm**, scale ko autoscaling chahiye to **Kubernetes**. **Theek**; **kis par scale karoge** (queue depth, latency) aur **bottleneck kahan hai** (pehle database) jodo.

### Cross Question: "UI frameworks aur ek achha example?"

React aur Next.js, ek component library, ek utility CSS framework, ek headless component library. Example: **charts** wala main product aur **monorepo** jisme **shared component package**, monorepo build tool se manage. **Achha:** **design tokens**, **accessibility** aur **performance** ka ek-ek sentence mein zikr.

---

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| "Bahut basic lagta hai" | Bachav ki jagah scale, quality evidence aur judgement jodo |
| LangChain vs LangGraph ka pehla jawab dhundhla | Conditional-skip example se shuru karo |
| Security jawab rate limits se shuru hua | Identity, input aur data se shuru karo; rate limits availability hain |
| Streaming ko web sockets se mix kiya | Kafka ka model paanch lines mein seekho |
| Anjaani library | "Use nahi ki" bolo, phir woh kya hai |
| Cameras band wali lambi, dheemi call | Har project ke liye do-minute ki saaf script taiyaar rakho |

## Common mistakes

- Ek-prompt feature ko agent system kehna.
- Linear flow ke liye graph framework use karna.
- Rate limiting par ruk jaane wale security jawab.
- Prompt text aur instructions mein fark nahi.
- Prompts ya code mein secrets.
- Bottleneck dhoondhne se pehle machines jodkar scale karna.

## Practice questions (jawab dhako, zor se bolo)

1. Apni sabse important AI feature design, scale aur evidence ke terms mein describe karo.
2. Chatbot mein text paste karne ke upar tumhara system kya jodta hai?
3. LangChain ya LangGraph: kaise chunte ho?
4. Aisa case dikhao jise conditional edges chahiye.
5. AI web app ke security layers ginwao.
6. Prompt injection se kaise bachate ho?
7. Kafka mein consumer group kya hai?
8. Horizontal vs vertical scaling: kab kaun sa?
9. Kis par scale karte ho, aur sabse pehle kya tootta hai?
10. Monorepo shared component library mein kaise madad karta hai?
