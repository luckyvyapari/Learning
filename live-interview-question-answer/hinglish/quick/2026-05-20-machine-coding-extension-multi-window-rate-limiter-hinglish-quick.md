# Machine-Coding Extension Round (Hinglish): Multi-Window Rate Limiter: Quick Guide

Interview date: 2026-05-20. Tez revision. Poori explanation aur code: [hinglish long](../long/2026-05-20-machine-coding-extension-multi-window-rate-limiter-hinglish-long.md) | English: [quick](../../2026-05-20-machine-coding-extension-multi-window-rate-limiter/quick/2026-05-20-machine-coding-extension-multi-window-rate-limiter-quick.md)

Tags: coding-dsa, javascript-typescript, node-backend-api, system-design

## Main question
Ek-user sliding-window limiter ko **kai users aur har user ke kai rules** (jaise 15 s mein 10 AND 30 s mein 20) tak extend karo. Tabhi allow jab **saare rules pass**. Grading pehle **extensibility**, phir **scale**.

**Ek line mein jawab:** har limit ke liye `canAllow` aur `record` wala `Rule` object, `RateLimiter` jo **saare rules check karta hai, phir sab mein record**, aur scale ke liye **Redis sorted set plus Lua script** (ya token bucket).

## Design chhote mein
- Window = `[t-w+1, t]`, dono ends included.
- Har user, har rule: **timestamps ki queue** (sirf allowed requests).
- Aage se evict, `count < max` check.
- **Pehle sab check, tabhi record jab sab pass.** Rejected requests ki koi cost nahi.
- **Head index ya deque** use karo, `shift()` nahi.
- Naya algorithm = same interface wali nayi class (strategy pattern).

## Complexity
Har request **O(M) amortized**, M rules ke liye. Memory har user ke har rule par `max` timestamps tak. Array `shift()` O(n) hai, isliye naive version O(M x N).

## Cross questions: candidate ne kya kaha aur behtar jawab

| # | Sawal | Candidate ne kya kaha | Behtar / strong jawab |
|---|---|---|---|
| 1 | Record se pehle sab check kyun? | Core idea sahi tha (evict, check, phir record, sab pass hon tabhi allow) | Warna rejected request pehle ke rules mein quota kha jaati hai |
| 2 | Extensible kaise? | Scale tak extensibility discuss nahi ki | Rules alag objects ek interface ke peeche. Limiter edit kiye bina rule ya algorithm jodo. Clock aur rules inject |
| 3 | Time complexity? | `shift()` ki wajah se O(M x N), worst case O(n squared) | Head pointer ke saath har rule har request amortized O(1). Har timestamp ek baar add, ek baar remove |
| 4 | 10,000 TPS, millions users par in-memory? | Scale nahi karega, crash ho sakta hai. Redis, zyada instances | Nahi: memory, kai servers ko partial traffic, restart par state loss |
| 5 | Distributed design? | Redis distributed cache, constant-time map lookups | **Redis sorted set** har user aur rule ke liye, score se evict, count, sab ek **Lua script** mein (atomic). User se shard. Keys par TTL |
| 6 | Kam memory? | Report mein nahi | **Sliding window counter** (do buckets) ya **token bucket** (do numbers) |
| 7 | Concurrency? | "Madad nahi karegi" jaisa jawab, hint nahi pakda | Check aur record atomic hone chahiye. JS mein ek process pehle se serial. Servers ke across Lua script ya lock. Rule checks ek script mein |
| 8 | Limiter down? | Report mein nahi | Zyadatar endpoints ke liye alerts ke saath **fail-open**. Login jaise abuse-prone ke liye fail-closed |
| 9 | Kya return? | Report mein nahi | `429` jisme `Retry-After` aur kaun sa rule fire hua |

## Interview mein kya galat gaya
- String keys aur maps ke map ke saath lambi ghumavdaar implementation, chalakar fix hui.
- Extensibility ant tak discuss nahi.
- `shift()` O(n), phir `slice` suggest kiya (yeh bhi O(n)).
- Redis ka naam bina sorted set, Lua ya atomicity ke.

## 10 second mein words
- **Sliding window log:** har timestamp store.
- **Token bucket:** steady refill, chhote bursts allow.
- **Amortized O(1):** kai operations par average constant.
- **Atomic:** sab ya kuch nahi, beech mein kuch nahi.
- **Fail-open:** limiter fail ho to allow.

## Zor se bolne ke rules
1. Window formula dohrao.
2. Pehle objects aur interface ke naam lo.
3. "Extensible" aur "SOLID" jaldi bolo.
4. Narrate karo aur har step ke baad chalao.
5. Algorithm table jaano.
6. Scale jawab: shared store, atomic script, shard, TTL, fail-open ya closed.

## Mistakes jo avoid karni hain
- Saari checks pass hone se pehle record.
- `shift()` ko constant time kehna.
- Window mein off by one.
- Kai servers ke liye ek in-memory map.
- Check phir record ke liye do network calls.
- Algorithm orchestration mein hard-coded.
