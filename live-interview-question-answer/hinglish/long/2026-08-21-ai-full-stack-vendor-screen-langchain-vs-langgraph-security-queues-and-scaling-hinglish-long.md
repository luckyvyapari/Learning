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

**Candidate ne kya jawab diya:** Candidate ne alerting system mein LangChain agents aur ek multi-agent document summarization system (language/intent, source value scoring, Elasticsearch se pages khinchkar HTML report aur email) bataya, aur "basic" kehne par client use case aur chatbot ka zikr kiya.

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

**Farq / kya jodna hai:** Use cases achhe the, lekin "basic" lagne par defend karne ke bajaye shuru se scale numbers (20k docs, async retries), eval metrics (faithfulness, cost), aur token-saving judgement upfront bolna chahiye tha.

### Cross Question 2: "Bahut bade scale par kya kiya hai? Input aur output kya hai?"

**Candidate ne kya jawab diya:** Candidate ne kaha ki woh 100+ clients ko roz serve kar rahe hain, aur summarization engine apne Elasticsearch data se high-quality documents pehle summarize karke HTML report banata hai (sirf chatbot paste nahi hai).

Interviewer ka point: "Documents ki summaries kisi bhi chatbot mein paste karke ho sakti hain. **Tum kya jodte ho?**" **Ek strong answer:** system **automation, scale, ranking, freshness, delivery aur governance** jodta hai: **scheduled** runs, **hamara apna data** (khula web nahi), **source weighting**, **consistent format**, **email se delivery**, **audit trail**. **Numbers** ke saath bolo (roz ka volume, latency, cost).

**Farq / kya jodna hai:** Apna data aur source ranking sahi bataya; scheduled runs, audit trail, aur daily volume/latency/cost ke exact numbers jodna baaki tha.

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

**Candidate ne kya jawab diya:** Candidate ne pehle rate limiting, API gateway aur VPC bataya; interviewer ke tokne par (ki yeh crash prevention hai, security nahi) usne authentication/authorization, OWASP, SQL injection checks, schema validation aur JWT joda.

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

**Farq / kya jodna hai:** Doosre jawab mein identity aur input checks aa gaye, lekin pehle minute mein hi identity/authz aur input handling se shuru karna chahiye tha, aur AI-specific security (prompt injection defense, tool allow-lists, PII redaction) bhi jodni chahiye.

---

## Part 5: Streaming, scaling aur front end

### Cross Question: "Kaun se event streaming tools par kaam kiya hai?"

**Candidate ne kya jawab diya:** Candidate ne pehle WebSockets aur Node streams socha, phir kaha ki scale chhota hone ki wajah se BullMQ job queue use ki hai (Kafka production mein nahi chalaya).

Interviewer ka matlab **Kafka**-style event streaming tha. **Behtar:** "Maine background kaam ke liye **Redis par job queue** use ki hai. Event streaming ke liye mujhe **Kafka model** pata hai: topics, partitions, consumer groups, offsets aur replay. Jab **replay, kai consumers aur high throughput** chahiye hoga tab main ise chunta." (Production mein na chalaya ho tab bhi model batao.)

**Farq / kya jodna hai:** WebSockets/Node streams se confuse hona galat gaya; job queue sach batana theek tha, bas Kafka ka mental model (topics, partitions, consumer groups, replay) saaf bolna chahiye tha.

### Cross Question: "Horizontally aur vertically scale kaise karte ho?"

**Candidate ne kya jawab diya:** Candidate ne Docker Swarm aur autoscaling ke liye Kubernetes use karne ki baat ki.

**Ek strong answer:**
- **Vertical:** bada machine: tez, limited, ek single point of failure.
- **Horizontal:** **load balancer** ke peeche **stateless** services, CPU, memory ya queue depth par **autoscaling**; **state bahar** (database, cache, object storage); **database** read replicas, indexes, partitioning.

**Farq / kya jodna hai:** Container tools (Swarm/K8s) ke alawa stateless services, externalized state, kis metric par autoscale karoge (queue depth, latency), aur DB bottleneck ka zikr jodna chahiye.

### Cross Question: "UI frameworks aur ek achha example?"

**Candidate ne kya jawab diya:** Candidate ne React, Next.js, component/utility CSS libraries aur ek monorepo mein shared component package ka example diya.

React aur Next.js, ek component library, ek utility CSS framework, ek headless component library. Example: **charts** wala main product aur **monorepo** jisme **shared component package**, monorepo build tool se manage. **Achha:** **design tokens**, **accessibility** aur **performance** ka ek-ek sentence mein zikr.

**Farq / kya jodna hai:** Monorepo aur shared components achha example tha; design tokens, accessibility aur performance par ek-ek line jodna jawab ko complete banata hai.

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
