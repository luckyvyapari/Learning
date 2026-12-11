# Full-Stack Engineering Interview (Hinglish): Quick Guide

Poori explanation aur code: [hinglish long](../long/2026-11-30-full-stack-engineer-hinglish-long.md) | English: [quick](../../2026-11-30-full-stack-engineer/quick/2026-11-30-full-stack-engineer-quick.md)

Tags: react-nextjs-frontend, javascript-typescript, node-backend-api, security-auth

## Main question
Batao tumne personally kya banaya, phir fundamentals prove karo: Python aur JavaScript kaise chalte hain, retry function, React basics, aur blocking vs non-blocking.

## Project answers
- **Scale:** asli numbers do (jaise ~1,000 daily active users).
- **Speed-up:** Measure, Find, Fix, Verify. Bahut queries ki jagah aggregations, batching, cache, parallel calls. Pehle aur baad batao (p95).
- **Ownership:** "Main" use karo. Ek feature, 3 minute: context, meri bhoomika, ek decision, result.
- **Lambda vs EC2:** spiky aur chhote kaam ke liye Lambda, steady aur lambe kaam ke liye EC2.

## Authentication
- AuthN = tum kaun ho. AuthZ = tum kya kar sakte ho.
- 401 = login nahi. 403 = allowed nahi.
- Google sign-in (OAuth/OIDC), phir chhote time ka **JWT** + refresh token.
- Signature aur expiry verify karo. Token mein kabhi secrets nahi.

## Elasticsearch
Achha: full-text search, bade read-heavy data par aggregations. Nahi: transactions ya akela source of truth.

## Lambda
- AWS managed runtimes deta hai (Python, Node versions).
- **AWS SAM**: `sam build`, `sam deploy`.
- Shared dependencies ke liye layers. Cold start = slow pehli call.

## Python aur JavaScript
- "Compiled vs interpreted" implementation ke baare mein hai.
- **Python:** **bytecode** mein compile (`.pyc`), VM chalati hai.
- **JS (V8):** bytecode + machine code ke liye **JIT**.
- JS "build" = transpile (Babel/TS), bundle, minify. Output JavaScript hai.

## Retry function
- Sirf temporary errors retry karo: network, timeout, 5xx, 429. 4xx nahi.
- **Exponential backoff + jitter.**
- `lastError` rakho. Aakhri attempt ke baad cause ke saath throw.
- `await sleep(ms)` bina block kiye pause karta hai.
- Function idempotent ho. Total timeout jodo. `Retry-After` ka samman.

```js
async function withRetry(fn, { maxAttempts = 3, baseDelayMs = 200 } = {}) {
  let lastError;
  for (let attempt = 1; attempt <= maxAttempts; attempt++) {
    try { return await fn(attempt); }
    catch (err) {
      lastError = err;
      if (!isRetriable(err) || attempt === maxAttempts) break;
      const d = baseDelayMs * 2 ** (attempt - 1);
      await sleep(d + Math.random() * d * 0.2);
    }
  }
  throw Object.assign(new Error(`Failed: ${lastError.message}`), { cause: lastError });
}
```

## React
- **Library vs framework:** library ko tum call karte ho, framework tumhe call karta hai (inversion of control).
- **Custom hook:** components ke beech stateful logic reuse (`useFetch`, `useDebounce`).
- **Functional update:** naya state purane par depend ho to `setCount(p => p + 1)`. Stale values aur batching bugs se bachata hai.
- **key:** reconciliation ki identity. Stable id use karo, index nahi, random nahi.
- **Virtual DOM:** memory mein purana vs naya tree diff, real DOM par minimal patch. Fayda = declarative model, jaadui speed nahi.

## Blocking vs non-blocking
- JS ka ek thread aur event loop hai.
- Blocking thread pakadta hai (`readFileSync`, lambe loops).
- Non-blocking I/O door deta hai aur baad mein resume karta hai.
- Non-blocking **intezaar** mein madad karta hai, **CPU kaam** mein nahi.

## Heavy CPU kaam (behtar pehle)
1. Worker threads.
2. Child process ya alag service/queue.
3. WebAssembly ya native add-on.
4. Chunk aur yield (`setImmediate`, `setTimeout 0`).
5. Bade files ke liye Streams.

## Threads nahi: pause aur resume
- **Chunk, phir** chunks ke beech event loop ko **yield**.
- `setImmediate` / `setTimeout(0)` doosre callbacks chalne dete hain. Promise microtask **nahi** (bhookha rakh sakta hai).
- Generators pause aur resume kar sakte hain, time slices mein chalaye jaate hain.
- Yeh **cooperative multitasking** hai: preemption nahi, isliye yield karna padta hai.

## Event loop ka order
Current task, phir saare **microtasks** (promises), phir agla **macrotask** (timers, I/O, `setImmediate`).

## Mistakes jo avoid karni hain
- "Python mein build step nahi hota."
- 400/401 errors retry karna.
- Array index as key.
- Yeh kehna ki non-blocking CPU-heavy kaam theek karta hai.
- Apne hisse ke bina "hum ne banaya".

## Candidate ne kya kaha (call se) aur farq

| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| CQ 1 | Usne bataya ki lagbhag 1,000 daily active users hain, company mein kul 10 log, uski platform team mein teen engineers. | Sahi. Ek aur number jodo (requests per second ya data size) taaki scale samajh aaye. |
| CQ 2 | Alerting system banate waqt Lambda ya EC2 mein Lambda chuna. Phir Elasticsearch par multiple calls ke bajaye ek saath kai entities ka data nikalna, purane pipeline ko optimize karna, aur caching se response time 1.5 se 0.5 second kiya. | Steps ginaye lekin **kahan samay ja raha tha (pehle naapa)** aur har step se kitna bacha yeh nahi bataya. Ek table jaisa jawab do. |
| CQ 3 | Usne bataya ki Lambda functions layer, user aur authentication microservice, aur DevOps (deployment aur CI-CD pipelines) ka owner raha. Specific feature ke liye alerting system (frontend, Elasticsearch, aur stock data service). | Interviewer ne ek specific feature maanga. Ek feature chuno aur 3 hisson mein batao: kya, tumne kya kiya, result. |
| CQ 4 | User service authentication aur authorization karta hai: Google sign-in aur kuch jagah JWT. Payment nahi hai kyunki B2B hai. | Jawab general tha. Jodo: token expiry, refresh, role check kahan hota hai (authorization), aur ek real flow. |
| CQ 5 | Elasticsearch read-heavy hai, roz bahut sara data har stock ka ingest hota hai, aur ticker se documents aur fuzzy search aasaani se hota hai. Frontend mein nahi, sirf backend mein. | Jawab sahi tha. Jodo: kab SQL behtar hai (transactions) aur kab Elasticsearch (text search, aggregations). |
| CQ 6 | Lambda runtime Python 3.14 hai, AWS SAM se build aur deploy, koi bundling ya minification nahi; runtime AWS configuration (YAML) se aata hai, global aur per-function dono set ho sakte hain. Node ke liye bola ki runtime AWS deta hai, bundle mein nahi. Interviewer ne kaha serverless tool runtime ke saath bundle karta hai aur common packages ko alag layer mein nikalna optimization hai. | Python aur Node dono ke liye saaf bolo: **managed runtime** AWS deta hai, **dependencies layer** mein jaati hain. Interviewer ka layer wala point yaad rakho. |
| CQ 7 | Usne kaha Python interpreted hai, line by line chalta hai, compile nahi hota; JavaScript bhi aise hi, lekin browser ke liye Babel se transpile hota hai. "Build karne par Python mein output kya hota hai" par pakka nahi tha. | Behtar: Python source ko pehle **bytecode** (`.pyc`) mein compile karta hai, phir VM chalata hai. JavaScript engines (V8) JIT compile karte hain. "Interpreted" aur "compiled" ke beech ka farak aisa samjhao. |
| CQ 8 | Usne `sleep` function aur `isRetriable` function banaya (4xx retry nahi, 5xx aur network retry), loop mein try ya catch, `lastError` store, delay sleep ke saath, aur max attempts ke baad last error throw. Test cases chalaye to error object ke `status` ke saath masla aaya (error ko plain object ki tarah pass kiya), usne debug kiya. Interviewer ne kaha 90% code ho gaya. | Logic sahi tha. **Pehle test cases soch kar likhna aur error ka shape (status property) pehle confirm karna** time bachata. Aakhir mein delay badhane (exponential backoff aur jitter) ki baat jodo. |
| CQ 9 | Usne kaha React library hai, framework nahi: framework rules aur structure deta hai (Angular), React ke saath alag tareeke se code organize kar sakte ho, aur kisi bhi web app ke ek hisse mein bhi use ho sakta hai. Interviewer ne pushback kiya ki hooks aur lifecycle jaise framework lagte hain; candidate ne kaha kuch built-in API hain lekin structure tum tay karte ho. | Aasan rule: **library mein tum function call karte ho; framework tumhara code call karta hai** (inversion of control). Ye line jodo. |
| CQ 10 | Custom hook ke liye usne kaha ki dropdown ka toggle logic agar baad mein API call jaisa complex ho ya kai jagah use ho to hook mein nikal sakte hain. | Jawab theek, lekin chhota. Jodo: **jab logic reuse ho ya state aur side effects component se alag karne hon** tab hook. Example: `useDropdown`, `useFetch`. |
| CQ 11 | Interviewer ne dikhaya ki `setState` previous state par depend karta hai to callback form use karna chahiye. Candidate ne maana aur kaha inconsistent rendering ho sakti hai, lekin "kyun" ka saaf reason nahi de paya. Interviewer ne batching samjhayi. | Saaf line: React updates ko **batch** karta hai, isliye purani state par depend update galat ho sakta hai. `setX(prev => !prev)` hamesha latest state par chalta hai. |
| CQ 12 | Usne bhula ki `map` mein `key` nahi lagayi, phir bola key component ko identify karne ke liye hai taaki React dekh sake kaun badla; aur kaha key re-render rokne ke liye hai. | **Key re-render nahi rokta**, balki list mein items ko stable pehchan deta hai taaki reconciliation sahi item reuse kare aur state galat item par na lage. Index ko key banane se bacho. |
| CQ 13 | Usne bataya ki React virtual DOM use karta hai, purani aur nayi virtual DOM ko diffing (reconciliation) se compare karke sirf badla hua hissa patch karta hai; props aur state badalne par re-render. Vanilla JS mein poora DOM dobara paint hone ki baat kahi. | Jawab achha tha. Interviewer ne state loss wala point challenge kiya; behtar: virtual DOM ka fayda **batched aur minimal DOM updates** hai, state ka loss sirf form jaise uncontrolled inputs mein dikhta hai. |
| CQ 14 | Usne kaha JavaScript single-threaded hai; blocking = main thread ko rokna jaise `fs.readFileSync`, non-blocking = callbacks se kaam delegate karna. Kaha ki `readFileSync` poori file RAM mein laata hai; interviewer ne kaha buffer use hota hai. | Blocking aur non-blocking ek example se batao: `readFileSync` vs `readFile` (callback ya promise), aur event loop kaise baaki requests chalne deta hai. |
| CQ 15 | Usne pehle chunking aur streaming bola (file ke liye), phir child processes aur worker threads. Jab interviewer ne kaha threads nahi hain to buffering socha jo sahi nahi tha. | Compute-heavy ke liye: **worker threads ya alag process**, ya kaam ko **chhote chunks mein tod kar** event loop ko beech mein saans lene do (`setImmediate`). Streaming sirf I/O ke liye. |
| CQ 16 | Usne generator functions socha jo resume ho sakte hain, interviewer ne maana ki ye ek tareeka hai aur promises generator jaise hain. Doosre tareeke (cooperative yielding) yaad nahi aaye. | Bolo: **kaam ko chunks mein baanto aur har chunk ke baad control wapas do** (`await`, `setTimeout(0)`, `setImmediate`, generator `yield`). Yahi cooperative multitasking hai. |
| CQ 17 | Is sawal tak baat poori tarah nahi pahunchi; candidate ne kaha "yaad nahi" aur interview wrap up ho gaya. | Seedha jawab: single-thread mein context switching nahi hoti; **event loop ek ek task chalata hai**, task ke beech await ya callback par control wapas milta hai. |
