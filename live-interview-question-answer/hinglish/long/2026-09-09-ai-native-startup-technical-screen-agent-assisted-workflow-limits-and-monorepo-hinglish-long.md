# AI-Native Startup Technical Screen (Hinglish): Agent-Assisted Workflow, Agents Ko Kya Nahi Karna Chahiye, aur Monorepo: Long Guide

English version: [long](../../2026-09-09-ai-native-startup-technical-screen-agent-assisted-workflow-limits-and-monorepo/long/2026-09-09-ai-native-startup-technical-screen-agent-assisted-workflow-limits-and-monorepo-long.md) | Quick: [hinglish quick](../quick/2026-09-09-ai-native-startup-technical-screen-agent-assisted-workflow-limits-and-monorepo-hinglish-quick.md)

Interview date: 2026-09-09. Ek **AI-native enterprise software startup** ke senior engineering leader ke saath 19 minute ka **technical screen** (bade customers ke liye configurable platform, jiska **apna agent platform aur orchestration layer** hai, in-house banaya kyunki woh aaj ke frameworks ke pakne se pehle shuru hua tha). Recording baatcheet ke beech se shuru hoti hai (feature gating, monorepo). Topics: **monorepo ke fayde**, **agent harness banana vs frameworks**, **tumhare kaam ka kitna agents karte hain aur tum kya review karte ho**, **agents ko kya nahi karne dete**, **database aur security limits**, **cloud aur DevOps exposure**, **tum kya laate ho aur kaisa role chahte ho**. Phir interviewer ne company ka stage aur plans bataye.

Tags: ai-llm-agents, engineering-practices, devops-cloud

## Guide kaise padhein
Har section mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer**, aur **Candidate ne kya kiya / kya jodna chahiye**.

---

## Words jo chahiye

| Word | Easy matlab |
|---|---|
| **Feature gating (flag)** | Naye release ke bina kuch users ke liye feature on ya off karna |
| **Monorepo** | Kai apps aur shared packages ke liye ek repository |
| **Agent harness** | Model ke aas-paas ka code: loop, tools, memory, limits, logs |
| **Spec-driven development** | Pehle saaf spec likho, phir usse build karo (ya agent se banwao) |
| **Custom agent / agent instructions file** | Rules aur context ka saved set jo agent har baar padhta hai |
| **Human in the loop** | Result lagu hone se pehle insaan review ya approve karta hai |
| **Least privilege** | Tool ko sirf utna access do jitna chahiye |
| **MCP** | Agent ko tools aur data se jodne ka standard tareeka |

---

## Part 1: Feature gating aur monorepo

### Cross Question 1: "Feature gating kya hai?" (call isi se shuru hoti hai)

**Ek strong answer:** code mein check hone wala **flag** tay karta hai **kaun feature dekhega**. Uses: **gradual rollout** (1, 10, 50, 100 percent), **plan-based access** (free vs paid), **kill switch** (turant band), **internal testing**, **A/B tests**. **Dhyan:** purane flags hatao, dono paths test karo, flags ko security decisions ke hot path se door rakho.

### Cross Question 2: "Monorepo ka kya fayda hai?"

**Ek strong answer:**

| Fayda | Matlab |
|---|---|
| **Ek source of truth** | Shared types, configs aur libraries ek baar rehti hain |
| **Atomic changes** | Ek commit ek API aur uske saare callers badalta hai |
| **Aasaan reuse** | Shared component ya utility package, publish nahi karna |
| **Consistent tooling** | Ek lint, test aur build setup |
| **Aasaan refactors** | Poore product mein search aur badlav |

**Costs:** badhta build aur test time (**task caching aur affected-only runs** chahiye), **access control** mota, **bade repository** ke operations slow, aur **ek main language** ke saath sabse achha chalta hai.

Candidate ne kaha yeh "**agar ek hi language** jaise JavaScript use ho" to achha chalta hai; woh apne product mein use karta hai. **Fayde aur cost ki list jodo.** (Build tools ke liye monorepo tooling guide dekho.)

---

## Part 2: AI infrastructure aur agent-assisted workflow

### Cross Question 3: "Kya tumne agent infrastructure (harness, orchestration) khud banaya hai, ya frameworks use karte ho?"

**Candidate ne kya kaha:** woh **frameworks use karta hai** (LangChain aur LangGraph) kyunki use case unme fit hota hai. **Behtar jawab** **trade-off** batata hai: "frameworks ne **speed** di; cost hai **state, retries aur tracing par kam control**. Main **hisse** samajhta hoon: loop, tool schema, memory, limits aur evaluation. Jab product ko **specific control** chahiye hoga tab main **chhota custom harness** banaunga, jaisa aapki team ne kiya."

### Cross Question 4: "Aaj tumhare kaam ka kitna hissa agents karte hain? Tumhari pipeline kya hai, aur tum kahan review karte ho?"

**Yeh asal mein kya poochta hai:** "Kya tum agents ko **discipline ke saath** use karte ho, ya bas output maan lete ho?"

**Ek strong answer: pipeline jo stages mein bata sako**

| Stage | Agent kya karta hai | Tum kya karte ho |
|---|---|---|
| **Plan** | Options brainstorm, design draft | Decide; team ko high-level aur low-level design present |
| **Spec** | **Sawal poochhne wala skill** tumse tab tak poochta hai jab tak spec poora na ho; doosra skill **spec ko issues mein todta hai** | Spec aur issue list review |
| **Build** | Har issue implement (instruction file aur custom agents project ke rules rakhte hain) | Diffs review, chalao |
| **Test** | Utility functions ke liye **bahut saare unit tests** aur **end-to-end tests** likhta hai | Tay karo kya cover hona chahiye |
| **Review** | **Automated reviewer** har pull request pehle check karta hai | **Human review** doosra |
| **Ship** | Pipeline har pull request par tests aur checks chalati hai | Approve aur release |

Candidate ne bilkul yahi bataya: chat assistant se planning, do skills se specs ("**grill me**" aur "**to issues**"), ek instruction file aur custom agents, ek CI pipeline, **automated review phir human review**, **pehle se kahin zyada tests** (isliye laparwahi se hui regressions kam), aur yeh ki woh **paanch percent se kam code haath se likhta hai**.

**Ise evidence se behtar banao:** "har release mein bugs X se kam hue", "review time A se B", aur **agents kahan galat the** (neeche dekho). Paanch percent se kam haath ka code **chaunkane wala claim** hai; samjhane ko taiyaar raho **ownership kaise rakhte ho** (tum sab kuch **design, review aur test** karte ho).

### Cross Question 5: "Agents ko kya nahi karne doge?"

**Ek strong answer (specific, wajah aur control ke saath):**

| Area | Risk kyun | Safely kaise allow karein |
|---|---|---|
| **Security-sensitive code** (authentication, secrets, service-to-service trust) | Subtle flaws, confident galtiyan | Human design aur review, security tests, scanners, secrets kabhi paste nahi |
| **Database changes aur production data** | Na-ulatne wala nuksan | Agent migrations draft karta hai, **human apply karta hai**; exploration ke liye **read-only** replicas; **production write access nahi** |
| **Cross-service design** | Wide context aur trade-offs chahiye | Human design; agent ek service ek baar implement karta hai |
| **Releases aur infrastructure** | Bada blast radius | Agents propose karte hain; **approvals wali pipeline** apply karti hai |

Candidate ne kaha **security, service-to-service communication, cross-functional kaam aur database** (unhone agents ko tool ke zariye database se nahi jodha). **Theek, aur sahi instinct.** **Principle jodo:** "**Agents kuch bhi draft kar sakte hain. Woh sirf narrow, reviewed permissions ke saath act kar sakte hain.**"

---

## Part 3: Cloud aur DevOps exposure

"Kya tumne clusters, instances, Docker, Kubernetes, AWS manage kiye hain?" Candidate ne kaha **AWS aur GCP dono**, pehli job mein **akela engineer** ke roop mein shuru kiya (servers banana), **DevOps specialist nahi** lekin figure out kar leta hai. **Strong answer** **specific cheezein** batata hai: "Maine **container deployments**, **load balancer**, **managed database**, **secrets**, **pipeline**, aur **dashboards aur alerts** set kiye; maine **Docker** use kiya hai; maine **production mein Kubernetes nahi chalaya**." Honest scope plus concrete items general claim se behtar hain.

---

## Part 4: Tum kya laate ho, aur kaisa role chahte ho

### Cross Question 6: "Tum kya laate ho, startup kyun, aur kaisa role dekhte ho?"

**Ek strong answer:**
- **Tum kya laate ho:** "**End-to-end ownership**: idea se design, back end, database, deployment aur testing tak. Maine product thinking, interface, engineering aur release chalaya hai."
- **Startup kyun:** "**Chhoti teams mujhe kai pieces ko ek picture mein jodne deti hain.**"
- **Role:** candidate **zoom out** karna chahta hai: **product aur technology ka intersection**, kyunki coding badal rahi hai: "**chhoti problems ab agents solve karte hain; bade picture mein insaan value jodte hain**". Usne **forward-deployed style** role ka naam liya (customers ke paas engineer). **Ise positive aur specific rakho**; "problem solving ka excitement khatam ho gaya" se bacho, jo **engineering se bore hone** jaisa lag sakta hai. Iski jagah bolo: "agents routine kaam sambhalte hain, jo **mujhe design, customer problems aur reliability ke liye free karta hai**."

### Candidate ne jo sawal poochhe aur kya seekha

Usne company ke status aur plans ke baare mein poocha. Interviewer ne samjhaya: **paying bade enterprise customers**, **configurable platform** (har customer ke liye customized nahi, balki **configurable aur scalable**), **custom-built AI architecture** aur **in-house orchestration** kyunki jaldi shuru kiya, in-house banane aur frontier models use karne ke beech jaan-boojh kar **balance**, **10-insaan engineering team jo lagbhag 25 tak badh rahi hai**, aur do regions mein **senior product engineers aur AI engineers** jo **customers se bhi baat karte hain**.

**Us jawab ke sabak (design thinking jo dobara use kar sakte ho):**
1. **Configurable, custom nahi:** aisi settings, rules aur workflows banao jinhe customers khud badlein, taaki ek codebase sabko serve kare.
2. **AI mein build vs buy:** sirf wahi in-house banao jo **core advantage** hai; baaki ke liye frontier models use karo.
3. **Enterprise reality:** lambe sales cycles, support load, scale aur security reviews.

---

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| Monorepo ka jawab chhota | Fayde aur costs ki list |
| "Sirf framework" | Trade-off batao aur kab harness banaoge |
| "5 percent se kam haath ka likha" | Results aur apne review controls se support karo |
| "Problem solving ka excitement khatam" | Design aur customers ke liye free hue time ke roop mein reframe karo |
| DevOps claim general | Jo banaya aur jo nahi, ginwao |
| Company status ke alawa kam sawal | Poochho agent quality kaise evaluate karte hain aur production mein kya tootta hai |

## Common mistakes

- Review ke bina "agents sab kuch karte hain" bolna.
- Wajah ke bina "agents kabhi database ke paas nahi" bolna.
- Agent ko production write access dena.
- Agents ko bina human owner ke services ke beech design karne dena.
- Aise feature flags jo kabhi hataye nahi jaate.
- Build caching ke bina monorepo.

## Practice questions (jawab dhako, zor se bolo)

1. Feature gating kya hai, aur 10 percent users par rollout kaise karoge?
2. Monorepo ke teen fayde aur teen costs ginwao.
3. Framework ya custom agent harness: kaise decide karte ho?
4. Agent ke saath apni plan, spec, build, test, review aur ship pipeline describe karo.
5. Agent ko kya nahi karne doge, aur safely kaise allow karoge?
6. Jab agents zyadatar code likhte hain to ownership kaise rakhte ho?
7. Cloud infrastructure mein tumne kya banaya aur kya nahi?
8. Configurable vs customized: fark kya hai aur kyun matter karta hai?
9. Startup ko AI mein kya in-house banana chahiye aur kya kharidna chahiye?
10. Do saal mein apna role positive terms mein kaisa chahte ho?
