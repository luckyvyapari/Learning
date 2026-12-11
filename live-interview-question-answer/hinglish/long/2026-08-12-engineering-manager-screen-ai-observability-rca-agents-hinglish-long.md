# Engineering Manager Screen (Hinglish): AI Observability, Root-Cause Agents aur Full-Stack Fit: Long Guide

English version: [long](../../2026-08-12-engineering-manager-screen-ai-observability-rca-agents/long/2026-08-12-engineering-manager-screen-ai-observability-rca-agents-long.md) | Quick: [hinglish quick](../quick/2026-08-12-engineering-manager-screen-ai-observability-rca-agents-hinglish-quick.md)

Interview date: 2026-08-12. Ek bade company ke naye technology center mein engineering manager (jo AI operations bhi lead karta hai) ke saath 25 minute ka **technical-fit screening**. Role: open-source tools par bane **AI-powered observability product** par **senior individual contributor** (ek dashboard plugin, metrics, logs aur traces stack, ek graph database aur ek vector store). Interviewer ne product aur uski sabse mushkil problem (**hundreds of services mein root-cause analysis**) samjhayi, jisse yeh AIOps ke liye achha **learning guide** hai.

Tags: ai-llm-agents, engineering-leadership, devops-cloud

## Guide kaise padhein
Har section mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer**, aur **Candidate ne kya kaha / kya jodna chahiye**.

---

## Words jo chahiye

| Word | Easy matlab |
|---|---|
| **Observability** | Metrics, logs aur traces se chalte system ke andar dekhna |
| **RCA** | Root-cause analysis: incident ka asli kaaran dhoondhna |
| **AIOps** | Systems chalane aur theek karne mein AI ka use |
| **Trace** | Ek request ka kai services se guzarne ka raasta, timings ke saath |
| **Metric** | Time ke saath badalta number (CPU, latency, error rate) |
| **Graph database** | Cheezein aur unke relationships rakhta hai (service A service B ko call karti hai) |
| **Vector store / pgvector** | Similarity search ke liye embeddings rakhta hai; pgvector ise Postgres mein jodta hai |
| **MCP** | AI tools ko systems se jodne ka standard tareeka (tickets, docs, code hosting) |
| **Sharding** | Ek dataset ko key se kai servers mein baantna |
| **Token budget** | Model ko kitna text bhejna afford kar sakte ho |
| **AI governance / gateway** | Rules aur proxy jo control karte hain models kaise use hon aur kaun sa data dekhein |

---

## Part 1: Background aur technology fit

### Cross Question 1: "MongoDB ka experience? Sharding aur performance?"

**Candidate ne kya jawab diya:** Candidate ne bataya ki usne 6 saal alag-alag startups mein MongoDB use kiya hai, lekin early-stage startups mein scaling ki wajah se production sharding nahi ki — sirf theory mein samajhta hai.

**Yeh asal mein kya poochta hai:** "Kya tumne ise scale par chalaya hai, aur kya tum concepts samajhte ho?"

**Ek strong answer:** **honestly** batao kya use kiya (document models, indexes) aur kya production mein **nahi** chalaya. Phir concepts dikhao:
- **Sharding** data ko **shard key** se servers mein baantta hai; **high cardinality aur even distribution** wali key chuno (monotonically badhne wali keys se bacho jo hot shard banati hain); key waali queries ek shard par jaati hain, baaki **scatter-gather** hoti hain.
- **Replica sets** high availability aur read scaling dete hain.
- Performance: **query ke shape se match karte indexes**, projections, unbounded arrays se bacho, `explain()` use karo.

**Farq / kya jodna hai:** Honest hona achha tha, lekin sirf "theory samajhta hoon" bolne ke bajaye shard key rules (high cardinality, even spread, hot shard se bachna) aur `explain()`/indexes bolna chahiye tha.

### Cross Question 2: "Graph databases?"

**Candidate ne kya jawab diya:** Candidate ne kaha ki usne Neo4j jaise graph DBs ko production mein use nahi kiya, lekin woh ek din mein basic POC bana sakta hai (baad mein usne graph/document DBs ko social networks se joda).

**Ek strong answer:** graph database **nodes aur relationships** rakhta hai, **dependency maps** (kaun si service kisko call karti hai), **impact analysis** aur **multi-hop sawal** ("is failing service ke upstream mein kya hai?") ke liye ideal. Query language: **Cypher**.

**Farq / kya jodna hai:** Ek din mein POC karne ki willingness achhi thi; lekin social media ki jagah is role ke use case — **service dependency graph aur upstream impact analysis** — ka naam lena chahiye tha.

---

## Part 2: AI agents ka experience

### Cross Question 1: "Kya tumne agents banaye hain? Plain scraping ki jagah AI kyun?"

**Candidate ne kya jawab diya:** Candidate ne apni open-source civic app ka example diya jahan woh browser-use skill se pages scrape karta hai, missing fields ke liye sub-agents chalakar Pydantic se validate karta hai, aur FastAPI + Next.js monorepo mein configurable models (Ollama, Gemini, Perplexity) use karta hai.

**Ek strong answer (candidate ki open-source civic-data app):**
- **AI kyun:** kai alag pages se extraction (**browser-automation skill** use karo), poore profiles ki **summaries**, aur **ratings** (jaise education se) rule-based nahi hain.
- **Architecture:** ek command-line job records chunta hai, **missing fields** dhoondhta hai, **har field ke liye sub-agents** chalata hai (political background, education, cases), aur **har result ko Pydantic schema se validate** karta hai. Data JSON files mein rehta hai (pull request se editable) jo har hafte hosted database se sync hoti hain. Back end FastAPI, front end Next.js ek hi repository mein. Model layer **configurable** hai (local models, Gemini, ek search-grounded model).

**Farq / kya jodna hai:** Architecture aur validation kaafi strong the; bas yeh saaf bolna ki non-rule-based summarization/extraction ke liye AI chuna aur scraping ko deterministic rakha, jawab ko aur sharp banata hai.

### Cross Question 2: "Kya token usage monitor karte ho?"

**Candidate ne kya jawab diya:** Candidate ne kaha ki abhi open-source app mein token monitoring nahi lagayi hai; zaroorat padne par LangSmith paid hone ki wajah se koi open-source observability tool use karega.

**Yeh asal mein kya poochta hai:** "Kya tum cost aur attribution ke baare mein sochte ho?"

**Ek strong answer:** **haan, hamesha**: tokens **har request, har user, har feature** par gino, **budgets aur alerts** lagao, **caching** use karo, aasaan steps ke liye chhote models, aur **input trim** karo. Tools: provider usage dashboards, tracing tool (LangSmith paid hai; open-source alternatives hain), ya apni table `(user, feature, model, tokens_in, tokens_out, cost, latency)` ke saath.

Interviewer ne observability context mein wahi point dabaya: **"bahut saare tokens use ho rahe hain: kaise pata chalega kaun use kar raha hai aur ise kaise control karoge?"** Jodo: **per-team keys, quotas, ek gateway jo limits log aur enforce kare.**

**Farq / kya jodna hai:** "Abhi monitor nahi karte" bolne ke bajaye bolo ki production mein pehle din se har call `(user, feature, model, tokens, cost)` log karoge aur per-team keys + gateway quotas lagayoge.

---

## Part 3: DevOps expectations

### Cross Question: "Kya DevOps ka experience hai?"

**Candidate ne kya jawab diya:** Candidate ne AWS (EC2, S3, Route 53, Lambda, Elasticsearch, Docker Swarm), GCP (personal), aur GitHub Actions ka experience bataya, lekin maana ki Kubernetes par zyada kaam nahi kiya kyunki alag team sambhalti thi.

**Ek strong answer:** role engineer se apna kaam **build, test aur deploy** karne ki ummeed rakhta hai (GitHub Actions ke saath CI/CD, **Kubernetes**, cloud).

**Farq / kya jodna hai:** Cloud aur GitHub Actions experience sahi tha; ek concrete CI/CD pipeline example (build -> test -> image -> deploy -> rollback) aur Kubernetes basics (pods, deployments, services, probes, resource limits) jodna chahiye.

---

## Part 4: Product aur mushkil problem (interviewer se seekho)

### Product kya karta hai

- **Open-source parts se bana internal observability platform** (UI ke roop mein dashboard tool, **logs store, metrics store, traces store**), **ek jagah** dikhaya gaya (metrics, logs, traces).
- Upar **AI layer**: jab issue aata hai, **agents analyse karke RCA dete hain**; **agla stage**: agent **MCP connections se source code tak link karta hai** (ticketing, documentation, code hosting), **repository dhoondhta hai, fix propose karta hai aur pull request kholta hai**.
- **Metrics aur predictions:** alag ML effort usage forecast karta hai (jaise agle mahine ki memory).
- AI layer ke liye **pgvector** ke saath **vector search**. **Graph database** dependencies rakhta hai.
- **Alag AI governance team** aur agents aur models ke beech ek **gateway**.

### Sabse mushkil problem (interviewer ke words mein)

> "Challenge development nahi hai; yeh thought process hai: **jab hundreds of services interact karti hain to root cause kaise dhoondhein**. Traces batate hain **har layer mein kitna time gaya** lekin **kyun nahi**. Kaaran **upstream** service ya **saturated server** (CPU 100 percent) ho sakta hai. Tumhe traces, metrics, logs aur dependencies ko **milana** hoga, aur tum **hazaaron log lines model mein nahi daal sakte** (tokens aur cost)."

### Soch ka ek strong tareeka (apni taiyaari ke liye)

1. **Detect:** **metrics** se alerts (error rate, latency, saturation).
2. **Scope:** **dependency graph** se failing service ka **blast radius** aur **upstream suspects** dhoondho.
3. **Correlate:** services ke across **time windows** align karo: kaun si metric pehle hili? Just pehle ka **change event** (deploy, config change) top suspect hai.
4. **Model dekhne se pehle evidence compress karo:** **milti-julti log lines cluster karo**, **top error templates counts ke saath** rakho, **kuch slow traces** chuno, **metric anomalies** summarize karo (raw series nahi). Yahi **token aur cost optimization** hai jo interviewer ka matlab tha.
5. **Reason:** LLM agent **evidence ke saath ranked hypotheses** propose karta hai, tools se zyada data maangta hai (query, trace), aur **confidence batata hai**.
6. **Verify aur safely act:** default mein read-only, actions ke liye **human approval**, fixes ke liye **PR flow**, **audit logs**, aur known causes wale pichhle incidents ke khilaf **evaluation**.
7. **Seekho:** resolved incidents (embeddings) store karo taaki **milte-julte pichhle cases** mil sakein.

**Saturation versus latency (interviewer ka example):** trace dikhata hai ki service slow hai; **metrics** dikhate hain uska **CPU saturated** hai. Sirf **combination** capacity cause ki taraf ishara karta hai. **Yeh example jaano.**

### Candidate ke sawal (achhe)

- "Kya RCA version control se link karta hai?" (haan, MCP aur code host ke zariye).
- "Kya yeh error-tracking tool jaisa hai?" (milte-julte goals; yahan company khareedne ki jagah **open source par apna banati hai**).
- "Roadmap, team size, features kitni tezi se ship hote hain?" (lagbhag 10 log, full-stack plus ML plus database experts; time complexity par depend; R&D phir prototype, review, phir build).
- "Product ideas kahan se aate hain? Kya product manager hai?" (koi bhi engineer **idea propose** kar sakta hai, manager aur solution architect ke saath review, aur roadmap mein fit ho to **ownership le** sakta hai.)

**Yeh product-fit sawal candidate ki sabse strong theme thi: product aur engineering ke beech baithna chahta hai. Jawab: haan, proposals ka swagat hai.**

---

## Part 5: Logistics

- **Notice aur joining date:** candidate notice serve kar raha tha aur start window di. Interviewer ne **doosre offers** aur **interest level** ke baare mein poochha. **Ek strong answer** honest, chhota aur positive hota hai: doosre option ka naam tabhi lo jab poochha jaaye, batao is role mein kya pasand hai (problem, ownership).
- **Side projects:** interviewer ne kaha ki bahari open-source kaam **conflict na kare**. **Ek strong answer:** "Yeh non-commercial hai, kaam ke ghanton ke bahar, aur main disclose karunga aur overlap se bachunga." Candidate ne samjhaya ki AI agents ab zyadatar coding karte hain, isliye time cost chhota hai. **Behtar: company ka time, data ya equipment use na karne ka vaada bhi karo.**
- **Tools:** company coding assistants deti hai.

---

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| "Graph database: social media?" | Dependency graphs aur Cypher par ek line taiyaar |
| Token monitoring: "abhi nahi" | Bolo pehle din se per-call usage budgets ke saath log karoge |
| CI/CD ka concrete example nahi | Ek pipeline taiyaar jo end to end banayi |
| Kubernetes halka | Pods, deployments, probes, limits, secrets jaano |
| Sharding "theory mein" | Shard key rules jodo |
| Side-project jawab time par tha | "Company time, data ya equipment nahi, aur main disclose karta hoon" jodo |

## Common mistakes

- Model ko raw logs dena.
- Traces ko cause ka proof maanna.
- AI agent ko production ka write access dena.
- Pichhle incidents ke khilaf evaluation nahi.
- Monotonically badhne wali shard key.
- User aur feature ke hisaab se token use log na karna.
- "Maine nahi kiya" bolna aur seekhne ka plan nahi.

## Practice questions (jawab dhako, zor se bolo)

1. RCA samjhao aur sirf traces kyun kaafi nahi.
2. Model ko bhejne se pehle hazaaron log lines kaise ghataoge?
3. Dependency graph root cause dhoondhne mein kaise madad karta hai?
4. Fixes ke liye agent ko kaise safe banaoge (read-only, approvals, audit)?
5. RCA agent ko kaise evaluate karoge?
6. Teams ke across token spend ko kaise attribute aur cap karoge?
7. Is dataset ke liye shard key chuno aur uska bachav karo.
8. Tumhari banayi CI/CD pipeline describe karo.
9. Chhoti service ko Kubernetes ke kaun se objects chahiye?
10. Team ko nayi feature idea kaise propose karte ho?
