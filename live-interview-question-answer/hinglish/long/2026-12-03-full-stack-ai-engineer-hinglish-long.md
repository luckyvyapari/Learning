# Full-Stack AI Engineer (Hinglish): Long Guide

Interview date: 2026-12-03. Ek management consulting company ek AI platform bana rahi hai jahan managers **apne business data se chat** karte hain (finance, hiring, HR, branding). Interview **kai AI agents ke liye frontend architecture**, **LLM answers ki streaming**, aur **AI ki baat par bharosa kaise karein** ke baare mein tha.

English version: [long](../../2026-12-03-full-stack-ai-engineer/long/2026-12-03-full-stack-ai-engineer-long.md) | Quick: [hinglish quick](../quick/2026-12-03-full-stack-ai-engineer-hinglish-quick.md)

Tags: ai-llm-agents, python, security-auth, node-backend-api

Is guide ko kaise padhein: har sawal mein **Asal mein kya pooch rahe hain** (easy words), **Strong answer** (technical), aur **Kya avoid ya add karna hai** hai.

---

## Interviewer ne setup kya bataya

- Ek web app, kai **domains** (finance, hiring, HR, branding). Har domain ka apna AI agent aur apne dashboards.
- Frontend: **Next.js**, **multi-zone micro-frontends (MFE)** ki tarah bana. Har domain ek alag Next.js app hai. Sab ek hi domain name ke neeche hain.
- Backend: **FastAPI** containers (har agent ke liye ek) aur ek **BFF** (backend for frontend) layer. Database: **Postgres**. Data pipelines: **Prefect**.
- User ko kya dikhta hai woh uske **role** (RBAC) aur **attributes** (ABAC) par depend karta hai. Hiring wala insaan finance kabhi nahi dekhta. CEO sab dekhta hai.
- Login: apna login ya company **SSO**. Ek **JWT** user ke rights rakhta hai.

Words jo aane chahiye:

| Word | Easy matlab |
|---|---|
| **MFE (micro-frontend)** | Ek bade website ko kai chhote websites mein todna, jo alag build aur deploy hote hain |
| **Multi-zone (Next.js)** | MFE karne ka ek tareeka: har zone apna Next.js app hai, ek router har URL path ko sahi app tak bhejta hai |
| **BFF** | Sirf frontend ke liye bana chhota backend. Dusri services se data jama karke screen ke hisaab se shape deta hai |
| **SPA** | Single page application: ek app, ek page, ek browser memory (ek DOM) |
| **RBAC / ABAC** | Role se access (CEO, recruiter) / attributes se access (country, team) |
| **SSE** | Server-sent events: server normal HTTP par browser ko text ka stream push karta hai |
| **RAG** | Retrieval augmented generation: pehle asli documents laao, phir LLM se unhi se jawab dilwao |

---

## Main Question

> Tumhe 5 se 6 AI agents banane hain (pehle finance, phir hiring, aur aage) role-based UI ke saath. Peeche mudkar dekho to kya tum **multi-zone micro-frontends** se shuru karte, ya **ek single application** se aur baad mein split karte? Agar single se shuru karo to use rewrite banne se kaise bachaoge?

**Asal mein kya pooch rahe hain:** "Kya tum future ke liye banate ho ya speed ke liye? Aur kya tum tezi se chalte hue future ko bacha sakte ho?"

**Strong answer (yeh structure do):**

1. **Ek app (modular monolith) se shuru karo** jab team chhoti ho aur product prove na hua ho. Ek deploy, ek state, tez changes, aasaan debugging.
2. **Lekin use aise banao ki split ho sake.** Pehle din se domain borders khinch do:
   - Har domain ka ek folder (`/finance`, `/hiring`), aur ek domain doosre domain ka **code import nahi** kar sakta. Lint rule se enforce karo.
   - Shared cheezein (buttons, charts, auth) ek **shared package** mein, kisi domain ke andar nahi.
   - Har domain backend se sirf **apne API client** ke through baat karta hai.
   - **Auth, user aur permissions ek jagah** (BFF aur JWT), browser memory mein nahi.
3. **Dard dikhne par split karo**, pehle nahi. Signs: alag teams ko alag release dates chahiye, ek domain ka build sabko slow karta hai, ya ek domain ko alag stack chahiye.
4. **Cost ki soch:** aaj AI tools se rewrite sasta hai, lekin **galat architecture ab bhi review, testing aur production bugs ka kharcha** deta hai. 3 se 6 mahine aage ki planning sasti hai. Production load mein rewrite sasta nahi.

**Cross questions:**

### Cross Question 1: "Jab speed sabse zaroori ho tab yeh discipline kaise banaye rakhoge?"

**Candidate ne kya jawab diya:** Candidate ne kaha ki agar shuru se achhe code refactoring aur clean base ke saath likho aur messy code production mein na daalo, to baad mein modules aur components nikal kar micro-frontends mein alag karna aasaan hota hai.

**Asal mein kya pooch rahe hain:** "Fast teams shortcut maarti hain. Kaun sa rule use rokta hai?"

**Strong answer:**
- **Likhe hue rules jo tools check karein, achhi niyat nahi:** import-boundary lint rules, ek CI check jo tab fail ho jab domain A domain B ko import kare, aur repo mein chhota architecture note.
- **Chhote modules jinka public surface saaf ho** (`index.ts` sirf wahi export kare jo doosre use kar sakein). Phir baad mein module nikalna matlab ek folder hilana.
- **State management patli rakho** (Cross Question 2 dekho). Split karte waqt sabse zyada yahi dukhta hai.
- **Review checklist:** "Agar kal hum is domain ko alag app bana dein to kya tootega?"

**Farq / kya jodna hai:** "Clean code" aur refactoring ki niyat kaafi nahi hoti; tools-enforced rules — import-boundary lint rules, CI check jo cross-domain import par fail ho, aur `index.ts` public surface — jodna chahiye.

### Cross Question 2: "Tumne Redux use kiya. Multi-zone apps ek DOM share nahi karte, isliye Redux state share nahi hoti. Kya isse multi-zone ka darwaza band ho jaata hai?"

**Candidate ne kya jawab diya:** Candidate ne maana ki multi-zone mein kaam nahi kiya, lekin kaha ki Redux frontend-only hai isliye shared data backend par shift karna hoga; auth ke liye bola ki shuru mein speed ke liye `localStorage` use karte the par badi teams mein woh option nahi rehta.

**Asal mein kya pooch rahe hain:** "Jab kai alag apps hon to shared state kahan rehti hai?"

**Easy picture:** Redux browser tab ki memory mein rehta hai. Multi-zone mein `/hiring` se `/finance` jaana **ek alag app mein full page load** hai, isliye woh memory chali jaati hai.

**Strong answer:**
- **Shared truth ko browser store mein mat rakho.** Server par rakho aur har app use padhe.
  - **Identity aur permissions:** ek HTTP-only **cookie** mein session ya JWT. Har zone wahi cookie padhta hai (same domain isse aasaan banata hai).
  - **Business data:** har baar **BFF** se fetch karo. Per app data-fetching cache (React Query, SWR) use karo, Redux nahi.
  - **Chhoti shared UI state** (selected company, date range): **URL** (query params) ya cookie mein rakho. URL zones ke beech free mein travel karta hai.
- Redux (ya Zustand) **sirf local UI state** ke liye (open menus, form drafts). Woh state zones cross nahi karti.
- Yeh **evolutionary architecture** ka answer hai: aisi storage chuno jo aaj ke single app aur kal ke kai apps dono mein chale.

**Kya avoid karna hai:** auth tokens aur user data `localStorage` mein rakhna. Shuru mein yeh aasaan raasta hai, aur baad mein hatana sabse mushkil. Yeh page ki kisi bhi script ko tokens bhi dikhata hai.

**Farq / kya jodna hai:** Backend par shared truth rakhne ka idea sahi tha; bas HTTP-only cookies (auth), BFF + React Query (business data), aur URL query params (chhoti shared UI state) ko saaf-saaf specify karna baaki tha.

### Cross Question 3: "CEO dashboard par ek screen mein paanch alag zones ke charts chahiye. Unka runtime share nahi hota. Kaise?"

**Candidate ne kya jawab diya:** Candidate ne pehle iframe socha, phir config JSON aur central widget registry ka idea diya, lekin yeh pakka nahi bataya ki widgets ka data kaise hydrate hota hai.

**Asal mein kya pooch rahe hain:** "Alag apps ke pieces se ek page kaise banate ho?"

**Options, kamzor se mazboot ki taraf:**

| Option | Achha | Problem |
|---|---|---|
| **Har widget ke liye iframe** | Poora isolation, aasaan | Scrolling aur sizing kharab, slow, **authentication aur cookies awkward**, ek app jaisa dikhana mushkil |
| **Web components** | Framework independent, script tag se load | Styling, theming aur SSR mushkil, loader phir bhi chahiye |
| **Har zone se Server components (RSC)** | Tez, server rendered | Base app ko har zone ka endpoint, auth aur data shape pata hona chahiye. **Base app ko bahut zyada knowledge** |
| **Base app mein hard-coded list** | Simple | Har naye dashboard ke liye base-app change. "Inversion of control" tootta hai |
| **Widget registry (discovery)** | Base app ko domains ke baare mein kuch nahi pata | Contract aur shared component library chahiye |

**Strong answer: widget registry.**

- Har zone apne **widgets ko register** karta hai ek central registry mein (table ya JSON service):

```json
{
  "widgetId": "hiring.offer-acceptance",
  "domain": "hiring",
  "component": "OfferAcceptanceChart",
  "dataEndpoints": ["/api/hiring/offers/summary"],
  "requiredPermission": "hiring:read"
}
```

- User ka saved dashboard **sirf widget ids aur settings** rakhta hai. Base app registry se pochta hai "`hiring.offer-acceptance` kya hai?" aur use component name, endpoints aur permission milti hai.
- Ek **shared component library** chart components rakhti hai, taaki base app koi bhi widget render kar sake. Widget ka **data apne domain ke BFF se aata hai** (same domain name, isliye cookies aur CORS chalte hain).
- Har widget ek chhote **lifecycle contract** ko follow karta hai: `initialize()`, phir `fetch()`, phir `render()`. Base app inhe order mein call karta hai aur andar ki parwah nahi karta.
- **Permissions:** JWT user ke rights ginata hai. Registry call aur data call dono unhe check karte hain, isliye jo widget user dekh nahi sakta woh kabhi return ya render nahi hota.
- **Zor se bolne wali kamzori:** har widget ko is contract par banana hoga aur shared library mein rehna hoga. Discipline lagti hai. Badle mein, 50wa dashboard jodne ke liye base app mein change nahi chahiye.

**Farq / kya jodna hai:** Options (iframe, web components, RSC) ke failure reasons gina kar central widget registry + shared component library + `initialize/fetch/render` lifecycle contract tak structured tareeke se pahunchna chahiye.

### Cross Question 4: "LLM answer ko browser tak stream karne ke liye WebSockets ya SSE?"

**Candidate ne kya jawab diya:** Candidate ne SSE chuna aur sahi bataya ki WebSockets two-way connection banate hain jo concurrent users par heavy ho sakte hain, jabki SSE HTTP par server-to-client streaming ke liye fit hai.

**Asal mein kya pooch rahe hain:** "Ek transport chuno aur uska bachav karo."

**Strong answer: zyadatar chat streaming ke liye SSE.**

| | SSE | WebSocket |
|---|---|---|
| Direction | Sirf server se browser | Dono taraf |
| LLM chat ke liye fit? | **Haan**: user ek request bhejta hai, server text stream karke wapas deta hai | Chalta hai, par zaroorat se zyada |
| Protocol | Plain HTTP: normal auth headers, proxies, load balancers, HTTP/2 ke saath chalta hai | Upgraded connection: sticky ya special proxy setup chahiye |
| Reconnect | **Built in** (`EventSource` retry karta hai aur `Last-Event-ID` bhejta hai) | Khud likhna padta hai |
| Kab chuno | Token streaming, progress, notifications | Real-time two-way: collaborative editing, games, voice |

Yeh bhi bolo: bahut users hon to lambe connections memory khaate hain, isliye dono ke liye limits aur timeouts set karo.

**Farq / kya jodna hai:** Choice aur reasoning sahi thi; SSE ke `EventSource` built-in reconnect + `Last-Event-ID` aur plain HTTP/proxy compatibility bhi jodna chahiye.

### Cross Question 5: "Stream 100 mein se chunk 25 par toot gaya. Chunk 26 se resume kaise karoge?"

**Candidate ne kya jawab diya:** Candidate ne durable stream ID aur chunk sequence number rakhne ka sahi idea diya, jisse tootne par aakhri chunk ke baad se resume ho sake.

**Asal mein kya pooch rahe hain:** "Client server ko kaise batata hai ki kahan ruka, aur server ke paas baaki kaise hai?"

**Strong answer:**
- Har stream ko ek **stream id** do aur har chunk ko ek **sequence number** (SSE `id:` field).
- Client **aakhri id yaad rakhta hai jo mili**. Reconnect par woh bhejta hai (`Last-Event-ID: 25`).
- Server ke paas **chunks 26 aur aage abhi bhi hone chahiye**. Matlab chunks **store** hote hain, sirf bheje nahi jaate. Cross Question 6 dekho.

```
id: 25
data: {"token": "growth"}

id: 26
data: {"token": " rate"}
```

**Farq / kya jodna hai:** Stream ID aur chunk sequence bilkul sahi tha; bas `Last-Event-ID` header aur chunks ko server par store karne ki zaroorat saaf bolni chahiye.

### Cross Question 6: "Tumhare paas 10 BFF containers hain. Reconnect kisi alag container par aata hai, ya pehla crash ho gaya. Phir bhi chunk 26 kaise milega?"

**Candidate ne kya jawab diya:** Candidate ne pehle sticky sessions socha, phir interviewer ke container crash point par "durable setup" aur stream ID/chunk ID se resume karne ki baat ki, lekin decoupled worker + shared log pattern ka naam nahi le paya.

**Asal mein kya pooch rahe hain:** "Mehnga LLM kaam aur use dikhane wale connection ko kaise alag karoge?"

**Easy picture:** agar LLM job usi BFF container mein hai jo tumhara connection pakde hai, to crash dono ko maar deta hai. Fix: **LLM kahin aur chalta hai aur apna output ek shared log mein likhta hai; koi bhi BFF container us log se padh sakta hai.**

```
Browser <--SSE-- any BFF container <--reads from offset-- Redis Stream / Kafka topic <--writes-- LLM worker
```

**Strong answer:**
1. Pehli request: BFF ek **stream id** banata hai aur **job queue** karta hai. Ek alag **worker pool** (limited number, jaise 10 se 15 workers) LLM chalata hai.
2. Worker **har chunk ko append** karta hai ek **Redis Stream** mein (simple, tez, chhoti umar) ya **Kafka topic** mein (durable, replay ho sakta hai, bada scale).
3. Koi bhi BFF container browser ko **stream ko offset se padhkar** aur chunks SSE ki tarah forward karke serve karta hai.
4. Browser `Last-Event-ID` bhejta hai (jo offset tak dikha chuka). Drop ke baad, **jo bhi container jawab de** woh padhta hai "mujhe 26 aur aage do".
5. Worker chalta rehta hai chahe browser ya BFF chala jaye, isliye user wapas aaye to answer poora hota hai. Stream par **expiry** lagao (jaise aakhri chunk ke 10 minute baad).
6. **Sticky sessions jawab nahi hain.** Woh theek tab tootti hain jab container crash hota hai, aur wahi case tumhe chahiye.

Chhota sketch (Node, Redis Streams):

```js
// BFF: stream any chunks after the offset the client already has
app.get('/chat/:streamId', async (req, res) => {
  res.set({ 'Content-Type': 'text/event-stream', 'Cache-Control': 'no-cache' });
  let last = req.get('Last-Event-ID') || '0-0';          // where the client stopped
  while (!req.aborted) {
    const rows = await redis.xread('BLOCK', 5000, 'STREAMS', `chat:${req.params.streamId}`, last);
    for (const [id, fields] of rows?.[0]?.[1] ?? []) {
      res.write(`id: ${id}\ndata: ${fields[1]}\n\n`);    // id lets the client resume
      last = id;
      if (fields[1] === '[DONE]') return res.end();
    }
  }
});
```

**Trade-off jo bolna hai:** Redis Streams = simple aur tez. Kafka = zyada setup, lekin replay, lambi retention aur kai consumers.

**Farq / kya jodna hai:** Sticky sessions container crash par fail hoti hain; seedhe decoupled producer-consumer log pattern (LLM worker Redis Stream ya Kafka mein likhe, aur koi bhi BFF `Last-Event-ID` offset se padhe) bolna chahiye tha.

### Cross Question 7: "Quality-check agent ko hallucinate karne se kaise rokoge?"

**Candidate ne kya jawab diya:** Candidate ne bataya ki woh database se verified context prompt mein daalte hain aur quality validation agent mein 60% confidence threshold rakhte hain — usse neeche summary drop ho jaati hai.

**Asal mein kya pooch rahe hain:** "Model ko numbers ya facts gadhne se kaun rokta hai?"

**Strong answer, layers mein:**
1. **Model ko asli data mein ground karo.** Facts ko apne database se (deterministic code) prompt mein daalo, aur model ko bolo sirf unhi facts ko use kare.
2. **Citations.** Har claim ke saath uske source ka link ya id ho. Source nahi, claim nahi.
3. Har output par **confidence ya quality score**. Threshold ke neeche (jaise 60 percent) output **publish nahi hota**.
4. **Output validate karo:** numbers ko source se plain code se check karo, aur tone ya consistency ke liye doosre model ko **judge** ki tarah use karo (kabhi akela check nahi).
5. **Sab kuch log karo** (input, sources, output, score) taaki kharab answer trace ho sake.

**Farq / kya jodna hai:** DB grounding aur 60% threshold achhe the; har claim ke liye source citations, numbers ko plain code se verify karna aur audit logging jodna chahiye.

### Cross Question 8: "Yeh generation check karta hai. Retrieval sahi thi, yeh kaise pata chalega?"

**Candidate ne kya jawab diya:** Candidate ne honestly bataya ki production mein RAG implement nahi kiya hai, lekin eval systems aur golden set banakar ChromaDB se aaye data ki relevance test karne ka idea diya.

**Asal mein kya pooch rahe hain:** "LLM galat documents se bhi fluent likh deta hai. Documents ko khud kaise check karoge?"

**Strong answer:**
- Quality ko **do** mein todo: **retrieval quality** (kya sahi pieces aaye?) aur **generation quality** (kya answer ne unhe follow kiya?).
- **Retrieval ko golden set se naapo:** 50 se 200 asli sawal, har ek ke saath woh pieces jo milne chahiye. **recall@k** (sahi piece top k mein tha?) aur **precision** track karo.
- **Source trust:** source quality se rank karo (official filings aur badi news anonymous posts se upar). Social posts ke liye account age, followers aur karma jaise signals.
- **Generation se pehle guardrails:** agar top results **similarity ya relevance score** se neeche hain to answer **mat do**. Bolo "bharosemand data kaafi nahi".
- **Metadata filters** (company, period, document type) taaki sahi domain mein search ho.

**Farq / kya jodna hai:** Honesty aur golden set sahi tha; retrieval ko alag naapne ke metrics (`recall@k`, `precision`), source trust ranking, aur similarity threshold ke neeche answer refuse karna jodo.

### Cross Question 9: "Citation nahi mila. Kaise recover karoge? Drop karoge ya dobara try?"

**Candidate ne kya jawab diya:** Candidate ne kaha ki roz ~200 reports aur lakhon data points par HIL possible nahi hai, isliye woh source data quality parameter check karke low-quality/unauthentic item ko silently drop kar dete hain (query broaden/narrow retry loop nahi bataya).

**Asal mein kya pooch rahe hain:** "Kya failed check dead end hai, ya ek branch jise route kar sakte ho?"

**Strong answer: ise error nahi, branch maano.**

```python
# LangGraph style conditional routing (sketch)
def route_after_check(state):
    if state["has_citation"] and state["score"] >= 0.6:
        return "publish"
    if state["retries"] < 2:
        return "rewrite_query"        # broaden or narrow the search, then retrieve again
    return "flag_for_review"          # or drop, based on volume

graph.add_conditional_edges("check", route_after_check,
    {"publish": "publish", "rewrite_query": "retrieve", "flag_for_review": "review_queue"})
```

- Results bahut ya vague hon to query **narrow** karo; kuch na mile to **broaden** karo. Maximum 2 ya 3 retries.
- **Human in the loop (HIL):** high-value outputs ke liye achha. **Bahut bade volume mein possible nahi** (candidate ka case: roz lagbhag 200 reports, lakhon data points se bani). Wahan **chupchap drop karo lekin ginti rakho**: reason store karo aur "dropped items" metric dikhao, aur har hafte ek **sample** kisi insaan ko bhejo.
- Bina support wala claim kisi client ko kabhi publish mat karo.

**Farq / kya jodna hai:** Scale par HIL na hone ka point sahi tha, lekin silently drop karne ke bajaye query rewrite (broaden/narrow) + 2 retries ka LangGraph conditional route, aur drop count/sampling metric jodna chahiye.

### Cross Question 10: "Financial documents padhte waqt tables chunks mein tut jaate hain. Kaise chunk karoge?"

**Candidate ne kya jawab diya:** Candidate ne kaha ki pakka nahi hai lekin guess lagaya ki document parser aur semantic chunking / table extraction use kar sakte hain.

**Asal mein kya pooch rahe hain:** "Character count se simple chunking table ko aadha kaat deti hai. Kya chalega?"

**Strong answer: structure-aware chunking.**
1. **Pehle document ko structure mein parse karo** (document parser jo headings, paragraphs aur **tables** dhoondhta hai). Raw text se shuru mat karo.
2. **Har table ko ek unit rakho.** Bahut bada ho to rows ke hisaab se todo lekin **har piece mein header row aur table title repeat karo**.
3. Table ko **Markdown ya JSON** mein store karo (row aur column names bache rahein), flat text mein nahi.
4. **Parent aur child chunks:** chhote pieces (ek row ya paragraph) par search karo, lekin LLM ko **poori table ya section** (parent) do.
5. Har piece mein **metadata** jodo: company, period, statement type (balance sheet, profit and loss), page.
6. Known statements (balance sheet, profit and loss) ke liye **pattern-aware parsers** layout pehchan kar chunks bana sakte hain.
7. **Numbers code se check karo:** totals match hone chahiye; na hon to extraction flag karo.

Normal character chunking (jaise 500 characters, 50 overlap) plain text ke liye theek hai, tables ke liye nahi.

**Farq / kya jodna hai:** Document parser aur semantic chunking achha guess tha; structure-aware chunking (table ko ek unit rakhna, header repeat, Markdown/JSON format, parent-child chunks aur totals verification) jodna chahiye.

---

## Interview ka behavioural hissa

### "Apne baare mein batao"
Strong shape (lagbhag 90 second): **saalon ka experience, ownership, team ka size, stack, ek result, yeh role kyun.**
- Lagbhag 6 saal, founding-engineer roles: frontend, backend, deployment aur design tak ka owner.
- Ab lead engineer; team 2 se 3 engineers hui; product zero se revenue tak gaya.
- Stack: React, Next.js, Node, Python (Flask, FastAPI, Django), MongoDB, Postgres, Elasticsearch, AWS, GCP, LangChain, LangGraph.
- Gaps ke baare mein honest raho (production mein RAG nahi) aur ek chhota proof of concept offer karo.

### "Change kyun dhoondh rahe ho?"
Safe aur honest pattern: **growth, shikayat nahi.**
- Seekhne ki raftaar aur company ki speed dheemi ho gayi.
- Kisi zyada senior insaan ke saath kaam karna chahta hai: **koi jo architecture, security aur product choices review kare**, kyunki ek insaan akela tech, product aur security sab cover nahi kar sakta.
- "Mere upar koi nahi chahiye" mat bolo. Interviewer ne yahan dabaya, kyunki AI tools ek insaan ko powerful bana dete hain, isliye seniors chahne ki asli wajah saaf honi chahiye: **taaza review woh pakadta hai jo banane wala nahi dekh sakta.**

### "Hamse koi sawal?"
Poochho: team daily kaam mein AI tools kaise use karti hai, features safely kaise release hote hain (interviewer ne ek framework bataya jisme guidelines hain taaki kai features ek pattern follow karein), aur case-study round kya test karega.

### Aage ke steps (is interview ke)
In-person round, **work sample ya case study** ke saath (tum kaise sochte, present karte aur end to end plan karte ho), phir manager ke saath final round.

---

## Is interview se kya improve karna hai

| Moment | Behtar move |
|---|---|
| "Maine multi-zone nahi kiya" | Bolo "production mein nahi, lekin aise kaam karta hai", phir principle dikhao (alag builds, shared state server par). |
| "Details pakki nahi" (registry) | Steps mein sochte hue bolo: contract, registry, library, lifecycle. Structured guess achha score karta hai. |
| Streaming resume | Producer aur consumer log pattern seekho: worker likhta hai, BFF offset se padhta hai. |
| RAG kabhi ship nahi kiya | Bolo kya naapoge (golden set, recall, trust score) aur pehle kya banaoge. |
| Jawab dene se pehle lamba wait | Sawal ka chhota version maango, jaise yahan achhe se kiya gaya, phir 3-part shape mein jawab do: **options, choice, trade-off.** |

## Common mistakes

- Speed ke liye auth tokens `localStorage` mein rakhna.
- Crash ke fix ke taur par sticky sessions.
- LLM ko usi web container mein chalana jo user ka connection pakde hai.
- Sirf answer check karna, uske documents kabhi nahi.
- "Citation nahi" ko route ki jagah error maanna.
- Financial tables ko character count se chunk karna.
- "Mujhe nahi pata" bolkar ruk jaana.

## Practice questions (answers dhak kar, zor se bolo)

1. Pehle single app ya micro-frontends? Baad mein split sasta banane ke liye kaun se rules?
2. Alag apps ke beech shared state kahan rehti hai?
3. Ek page paanch alag apps ke widgets kaise dikhata hai?
4. LLM streaming ke liye SSE ya WebSocket, aur kyun?
5. Container marne ke baad stream kaise resume hota hai?
6. Hallucination kam karne ke teen tareeke batao.
7. Retrieval achhi hai, yeh kaise test karoge?
8. Answer ka source na ho to kya hota hai?
9. Ek chunk se bade table ko kaise chunk karoge?
10. Tum job kyun badal rahe ho?
