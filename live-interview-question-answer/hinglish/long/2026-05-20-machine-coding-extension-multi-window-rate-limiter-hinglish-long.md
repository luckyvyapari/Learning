# Machine-Coding Extension Round (Hinglish): Multi-Window Rate Limiter: Long Guide

English version: [long](../../2026-05-20-machine-coding-extension-multi-window-rate-limiter/long/2026-05-20-machine-coding-extension-multi-window-rate-limiter-long.md) | Quick: [hinglish quick](../quick/2026-05-20-machine-coding-extension-multi-window-rate-limiter-hinglish-quick.md)

Interview date: 2026-05-20. Ek bade payments company mein **lead engineer** role ke liye 55 minute ka **machine-coding extension round** (engineering manager interviewer). Call se pehle candidate ne online test solve kiya: **ek user aur ek limit ke liye sliding-window rate limiter**. Call mein problem **extend** hui: **kai users, har user ki kai limits, sab limits saath mein check**. Phir scale ke sawal: complexity, 100x growth, distributed design.

Tags: coding-dsa, javascript-typescript, node-backend-api, system-design

## Guide kaise padhein
Har sawal mein teen hisse: **Candidate ne kya jawab diya** (asli interview se), **Ek strong answer** (technical, code ke saath), aur **Farq / kya jodna hai**.

---

## Diya gaya task

> Aisa rate limiter implement karo jo **har user ke liye kai rate limits** support kare, saath mein enforce. Request **tabhi allowed hai jab har limit pass ho** (AND, OR nahi).
> **Sliding window:** time `t` par request aur window size `w` seconds ke liye, window `[t - w + 1, t]` cover karti hai (dono ends included). Us mein user ki pehle ki allowed requests ginao. Agar count pehle se `max` hai to reject.
> Ek user ka example: **15 second mein 10 requests** aur **30 second mein 20 requests** dono lagu hain.

**Interviewer ki bataayi grading:** **extensibility**. Rule jodne ya algorithm badalne par kitna kam code badalta hai (SOLID: extension ke liye khula, modification ke liye band). Phir **scale**.

Words jo chahiye:

| Word | Easy matlab |
|---|---|
| **Rate limiter** | User ko ek time period mein bahut zyada requests bhejne se rokta hai |
| **Sliding window log** | Har recent request ka timestamp yaad rakho. Chalte window ke andar wale ginao |
| **Fixed window** | Clock bucket (jaise har minute) ke hisaab se ginna. Sasta lekin edge par bursts allow karta hai |
| **Token bucket** | Bucket steady rate se bharta hai. Har request ek token leti hai. Chhote bursts allow |
| **TPS** | Transactions per second |
| **Amortized O(1)** | Kabhi kabhi slow, lekin har operation ki average cost constant |
| **Atomic** | Poora hota hai ya bilkul nahi, beech mein koi aur badlav nahi |
| **SOLID / strategy pattern** | Aise code ke design rules jo purana code edit kiye bina extend ho sake |

---

## Part 1: Extension ka strong solution

### Design (type karne se pehle bolo)

1. **Rule** `{ maxRequests, windowSeconds }` hai. User ke paas **rules ki list** hai.
2. **Har user, har rule ke liye timestamps ki queue** rakho (sirf allowed requests).
3. Request `(userId, t)` par:
   - **Har rule** ke liye: aage se `t - w + 1` se purane timestamps **evict** karo, phir `queue.length < max` check karo.
   - **Koi bhi** rule fail ho to **reject karo aur kuch record mat karo**.
   - **Sab** pass hon to **har rule ki queue mein `t` record** karo aur allow karo.
4. **Pehle sab check, phir record kyun:** agar check karte hue record karo, to rejected request bhi pehle ke rules mein quota kha jaati hai (**partial update bug**). Do-pass shape (sab check, phir sab commit) ise sahi rakhta hai.
5. **Aage se O(1) removal wali queue** use karo (deque ya circular buffer), `shift()` wala array nahi.

### Code (JavaScript, extensible)

```js
// Strategy: one limiter per rule. Adding a new algorithm = a new class, no edits elsewhere.
class SlidingWindowRule {
  constructor(maxRequests, windowSeconds) {
    this.max = maxRequests;
    this.w = windowSeconds;
    this.q = [];        // timestamps of allowed requests (non-decreasing)
    this.head = 0;      // index of the oldest live timestamp (avoids O(n) shift)
  }
  _evict(t) {
    const start = t - this.w + 1;                  // window = [t-w+1, t]
    while (this.head < this.q.length && this.q[this.head] < start) this.head++;
    // occasionally compact so memory does not grow forever
    if (this.head > 1024 && this.head * 2 > this.q.length) {
      this.q = this.q.slice(this.head); this.head = 0;
    }
  }
  canAllow(t) { this._evict(t); return this.q.length - this.head < this.max; }
  record(t)   { this.q.push(t); }
}

class RateLimiter {
  constructor(ruleFactory) {           // how to build rules for a user
    this.ruleFactory = ruleFactory;    // (userId) => [Rule, Rule, ...]
    this.users = new Map();            // userId -> rules
  }
  allow(userId, t) {
    let rules = this.users.get(userId);
    if (!rules) { rules = this.ruleFactory(userId); this.users.set(userId, rules); }

    for (const r of rules) if (!r.canAllow(t)) return false;   // pass 1: check all
    for (const r of rules) r.record(t);                        // pass 2: commit all
    return true;
  }
}

// Usage: 10 per 15 s AND 20 per 30 s
const limiter = new RateLimiter(() => [
  new SlidingWindowRule(10, 15),
  new SlidingWindowRule(20, 30),
]);
limiter.allow('u1', 100); // true or false
```

**Yeh extensible kyun hai:**
- **Naya rule:** factory list mein jodo. `RateLimiter` mein koi badlav nahi. (Extension ke liye khula, modification ke liye band.)
- **Naya algorithm** (token bucket, fixed window): `canAllow` aur `record` wali class jodo. `RateLimiter` us **interface** par depend karta hai, class par nahi (dependency inversion).
- **Per-user ya per-plan rules:** factory config se user ka plan dekhta hai.
- **Clock injection:** `t` pass karo (jaise yahan) ya clock inject karo, taaki tests asli time par nirbhar na hon.
- **Single responsibility:** `RateLimiter` orchestrate karta hai. Rule sirf ginta hai.

### Bolne ke liye tests
- Ek rule, 10 s mein max 5: t = 1 se 5 allowed, t = 6 rejected, t = 11 phir allowed (t = 1 wali request window `[2, 11]` se bahar).
- Do rules: pehla rule theek ho tab bhi doosra rule 30 s mein 20 ke baad reject karta hai.
- **Rejected requests count nahi hoti.**
- Boundary: dusri request se bilkul `w` second baad wali allowed hai (window `t-w+1`, dono ends included).
- Unknown user ko fresh state. Do users ek-doosre ko affect nahi karte.

### Candidate ne kya jawab diya

- Problem dhyaan se padhi aur window formula sahi dohraya.
- **user se limits se timestamps ki queue** design kiya, **purane evict, check, phir record** aur "tabhi allow jab sab limits pass" ke saath. Core idea sahi tha.
- **Implementation lambi aur ghumavdaar thi**: maps ka map, har rule ke liye **`max-window` se bani string key**, baar baar key creation, aur chalane par mile kuch bugs (`set is not a function`, phir `push`). Fixes ke baad test pass hua.
- Poochhne par solution saaf samjhaya.
- **Kamzori:** scale ke sawalon tak usne extensibility ya design patterns ki baat nahi ki. Interviewer ki grading extensibility thi, isliye shuru mein bolna chahiye tha "rules independent objects hain".

### Farq / kya jodna hai

Core idea (user, limits, timestamps ki queue, evict, check, phir record) sahi tha. Farq: (1) implementation ko **objects aur interface** se shuru karo, string-keyed maps se nahi; (2) **extensibility aur SOLID** pehle do minute mein bolo; (3) **head index** use karo, `shift()` nahi; (4) test cases pehle bolo.

---

## Part 2: Complexity aur scale (jahan round tay hua)

### Cross Question 1: "Time complexity kya hai?"

**Yeh asal mein kya poochta hai:** "Kya tum jaante ho tumhare apne code ki cost kya hai?"

**Candidate ne kya jawab diya:** usne loop mein `Array.shift()` use kiya tha. `shift()` har element ko khisakata hai (har baar O(n)), isliye usne kaha **O(M x N) aur "worst case O(n squared)"**. Pushne par pehle "queue use karo" kaha lekin likha nahi (shifting se kaise bachein par atka), phir `slice` suggest kiya (yeh bhi O(n), aur allocate karta hai). Interviewer phir **concurrency** par le gaya, jo **jawab nahi tha**.

**Ek strong answer:**
- **M rules** ke saath ek request ke liye: har rule ke liye evict ki cost hataye gaye items jitni, check O(1). Lambi run mein har timestamp **ek baar add aur ek baar remove** hota hai, isliye eviction **har request har rule ke liye amortized O(1)**. Har request ka total: **O(M)** amortized.
- **Memory:** O(live timestamps) = har user ke har rule par `max` tak. 10 aur 20 limits ke saath, har user ke 30 numbers.

**Farq / kya jodna hai:** candidate ka reasoning apne code ke liye sahi tha (`shift()` O(n) hai). Fix hai **head pointer ya deque** (upar jaisa), jisse eviction har element ke liye O(1) ho jaati hai. (Note: modern JavaScript engines chhote `shift()` ko optimize karte hain, lekin us par bharosa mat karo. Sahi bolo: array shift O(n) hai.) Aur **memory ke liye behtar data structure** (neeche) bhi.

### Cross Question 2: "100x scale: second mein 10,000 requests, millions of users. Kya yeh chalega?"

**Candidate ne kya jawab diya:** in-memory scale nahi karega aur crash ho sakta hai, Redis distributed cache constant time map lookups se sambhal lega, aur zyada instances chahiye. Pehle usne "concurrency madad karti hai" aur "limits kam hain isliye theek hai" par bhi argue kiya (interviewer data structure aur scale ki taraf hint de raha tha).

**Ek strong answer:**
1. **Single process in-memory teen wajahon se fail hota hai**: **memory** (millions users guna timestamps), **sharing nahi** (kai app servers har ek traffic ka sirf hissa dekhte hain, isliye limits galat), **restart par state kho jaati hai**.
2. **State ko shared fast store (Redis) mein le jao** aur check ko **atomic** banao:
   - **Redis mein sliding window log:** har user aur rule ke liye ek **sorted set** (timestamp ko score banakar `ZADD`, evict ke liye `ZREMRANGEBYSCORE`, count ke liye `ZCARD`). Check-and-record ko **Lua script** mein chalao taaki ek atomic step ho (do servers ke beech race nahi).
   - **Kam memory:** **sliding window counter**: do fixed-window counters (current aur previous) rakho aur `prev * overlap + current` estimate karo. Har rule ke liye constant memory, thoda error. Ya **token bucket** (har rule ke do numbers: tokens aur last refill time), yeh bhi constant memory aur O(1).
3. User ID se Redis nodes ke across **shard karo** (consistent hashing), taaki ek user ka data ek node par rahe.
4. **Hot path sasta rakho:** chhota **local cache** ya obvious rejections ke liye **local pre-check**, shared store ko truth rakhte hue. Calls ko **pipeline** ya batch karo.
5. **Failure mode:** **fail-open** (limiter down ho to allow, availability bachata hai) ya **fail-closed** (block, backend bachata hai) tay karo. Payments ke liye aksar **alerting ke saath fail-open**, lekin har endpoint ke hisaab se chuno (login brute force fail closed hona chahiye).
6. **Observability:** har rule ke liye allowed aur rejected counters, latency, aur `429` response mein kaun sa rule fire hua (`Retry-After` header).
7. **Edge par rakho**: API gateway ya sidecar, taaki application is par kharch na kare.
8. Keys par **TTL** (window ki lambai) taaki idle users gayab ho jaayein.

**Quote karne layak rough numbers:** 5 rules ke saath second mein 10,000 requests matlab second mein 50,000 Redis operations, ek Redis node ke liye aasaan aur chhote cluster ke liye mamooli. Sorted-set memory: har entry lagbhag 50 se 100 bytes, isliye har rule ki 10 live entries guna 5 rules guna 1 million active users lagbhag 2.5 se 5 GB, isliye us size par **counters ya token buckets** par jaana padta hai.

**Farq / kya jodna hai:** candidate ki disha sahi thi, lekin usne **atomicity** ki problem, Redis mein data structure, aur memory trade-off ka naam nahi liya. Jodo: sorted set plus Lua script, sliding window counter ya token bucket, user se shard, TTL, fail-open ya closed.

### Cross Question 3 (hint kiya gaya): "Concurrency?"

**Candidate ne kya jawab diya:** usne kaha "concurrency madad nahi karegi" (ek tarah se), aur interviewer ke hint ko pakad nahi paya.

**Ek strong answer:** interviewer ka matlab tha "alag rules parallel mein evaluate ho sakte hain, aur kai requests ek saath aati hain." Ek process ke andar JavaScript ek samay mein ek request chalata hai, isliye check-and-record pehle se atomic hai. **Doosri languages ya servers ke across tumhe lock ya atomic script chahiye** taaki do requests dono `count = max - 1` dekhkar dono pass na ho jaayein. M rules parallel check karna tabhi madad karta hai jab har check network call ho (Redis), aur tab M round trips se bachne ke liye **unhe ek Lua script mein combine** karo.

**Farq / kya jodna hai:** "ek process mein pehle se serial, kai servers mein atomic script" ek line mein bolo.

---

## Part 3: Dusre algorithms jinse compare karna hai (naam lena aana chahiye)

| Algorithm | Kaise | Fayde | Nuksan |
|---|---|---|---|
| **Fixed window counter** | Clock bucket par count | Sabse simple, O(1) memory | Do windows ke edge par 2x burst |
| **Sliding window log** (yeh problem) | Har timestamp store | Exact | Limit ke saath memory badhti hai |
| **Sliding window counter** | Do buckets weighted | O(1) memory, smooth | Approximate |
| **Token bucket** | Refill rate plus capacity | O(1), bursts allow, samjhana aasaan | Refill time ka math chahiye |
| **Leaky bucket** | Queue ek fixed rate se khali | Smooth output | Delay jodta hai, queue management |

---

## Role ke baare mein (interviewer ne kya kaha)

- Lead engineers **architects** ki tarah high ambiguity mein kaam karte hain: jo pehle se hai woh dhoondho, reuse karo, naye hisse design karo. 900 se zyada microservices. 4 se 6 ke pods. Lead technical thread sambhalta hai, mentor karta hai, aur blockers hatata hai.
- Yeh round **extensible code** (SOLID) aur **scale thinking** (10,000 TPS jaise numbers) naapta hai.

---

## Kya behtar karein (is interview se)

| Pal | Candidate ne kya kiya | Behtar kadam |
|---|---|---|
| Coding shuru | Maps ka map aur string keys | Pehle object model bolo: `Rule`, `RateLimiter`, `canAllow` aur `record` wala interface |
| Extensibility | Ant tak nahi bola | Grading extensibility thi. SOLID aur strategy idea pehle do minute mein |
| `shift()` | Loop mein, O(n) | Head index ya deque. "Amortized O(1)" bolo |
| Behtar structure | Pushne par atka | Algorithms ki table jaano. Constant memory mein token bucket ya sliding window counter |
| Concurrency | Madad nahi karegi | Atomic check-and-record, aur parallel network calls vs ek Lua script samjhao |
| Redis | Details ke bina | Sorted set, Lua script, user se shard, TTL, fail-open ya closed |
| Coding | Lambi khamoshi | Type karte hue narrate karo. Har chhote step ke baad chalao |
| Tests | Discuss nahi kiye | Coding se pehle paanch test cases batao |

## Common mistakes

- Doosra rule reject kare usse pehle kuch rules mein request record kar dena.
- Hot loop mein array `shift()` use karke use constant time kehna.
- Har user ke timestamps hamesha rakhna (eviction nahi, TTL nahi).
- Window off by one (`t - w + 1` ki jagah `t - w`).
- Kai servers hon tab limiter ko ek global in-memory map dena.
- Check phir record do network calls mein (race condition).
- Fail-open ya fail-closed tay na karna.
- Algorithm ko orchestration code ke andar hard-code karna.

## Practice questions (jawab dhako, zor se bolo)

1. Sliding-window limiter aur window formula `[t-w+1, t]` samjhao.
2. Kuch bhi record karne se pehle saare rules kyun check karte hain?
3. Do rules aur ek user ke saath limiter likho. Kai users jodo.
4. Har request aur har user ki time aur memory cost kya hai?
5. Purane timestamps O(1) mein kaise hatate ho?
6. Limiter badle bina token-bucket rule kaise jodte ho?
7. 10,000 TPS aur millions users par in-memory kyun fail hota hai?
8. Redis version design karo. Lua script kyun?
9. Sliding window log vs sliding window counter vs token bucket?
10. Payments endpoint ke liye fail-open ya fail-closed? Kyun?
