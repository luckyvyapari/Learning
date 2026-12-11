# Backend Third Round (Hinglish): Monorepo Tooling, Dependency Injection, SOLID aur Node Gaps: Long Guide

English version: [long](../../2026-05-21-backend-round-monorepo-tooling-dependency-injection-solid-and-node-gaps/long/2026-05-21-backend-round-monorepo-tooling-dependency-injection-solid-and-node-gaps-long.md) | Quick: [hinglish quick](../quick/2026-05-21-backend-round-monorepo-tooling-dependency-injection-solid-and-node-gaps-hinglish-quick.md)

Interview date: 2026-05-21. Videsh mein based company ka **teesra-round technical interview**. Recording **zyadatar candidate ki baad ki commentary** hai, interview khud nahi, isliye yeh guide un **topics se bani hai jo poochhe gaye bataye gaye**: **monorepo build tool (Turborepo)**, **dependency injection**, **SOLID principles**, **Node.js**, **database indexing**, plus coding rounds mein **arrays, strings aur objects** ki salah. Candidate ne kaha usse **monorepo tool aur dependency injection nahi aate the**, aur guide sikhati hai ki **strong answer kaisa dikhta hai**.

Tags: engineering-practices, javascript-typescript, databases-sql

## Guide kaise padhein
Is interview mein candidate ke asli jawab recording mein nahi hain (commentary hai), isliye har sawal mein **Candidate ne kya bataya** jo bhi report kiya gaya wahi hai, phir **Ek strong answer**, phir **Farq / kya yaad rakhna hai**. Candidate ka jawab kahin kalpana se nahi likha gaya.

---

## Words jo chahiye

| Word | Easy matlab |
|---|---|
| **Monorepo** | Ek repository jisme kai apps aur packages hain |
| **Task pipeline / remote cache** | Build tool tasks ko order mein chalata hai aur purane results reuse karta hai |
| **Dependency injection (DI)** | Class ko jo chahiye woh bahar se do, andar nahi banao |
| **Inversion of control** | Framework ya caller tay karta hai kaun si implementation use hogi |
| **SOLID** | Maintainable object-oriented code ke paanch design rules |
| **Index** | Structure jo database ko poori table padhe bina rows dhoondhne deta hai |
| **Event loop** | Node ka single-threaded loop jo queued callbacks chalata hai |

---

## Part 1: Monorepo tooling (jo topic candidate ko nahi aata tha)

### Cross Question: "Turborepo kya hai aur kyun use karein?"

**Yeh asal mein kya poochta hai:** "Kya tum jaante ho bade JavaScript projects tezi se kaise build aur test hote hain?"

**Candidate ne kya bataya:** usne kaha ki use yeh tool **nahi aata tha**.

**Ek strong answer:**
- **Monorepo** kai apps (web, API, admin) aur **shared packages** (UI library, types, config) **ek repository** mein rakhta hai. **Fayde:** bina publish kiye shared code, tooling ka ek version, packages ke across **atomic changes**. **Costs:** build aur test time badhta hai; tooling chahiye.
- **Turborepo** **JavaScript aur TypeScript monorepos ke liye build system** hai. Yeh:
  - samajhta hai **kaun sa package kis par depend karta hai** aur tasks (`build`, `test`, `lint`) ko **sahi order mein aur parallel** chalata hai,
  - inputs ko hash karke **task results cache** karta hai, isliye unchanged packages **dobara build nahi hote**,
  - **remote cache** support karta hai taaki team aur CI results **share** karein,
  - **sirf jo badla** wahi chala sakta hai (affected packages).
- **Related tools:** **pnpm ya npm workspaces** (packages ko jodte hain), **Nx** (milta-julta, zyada features), **Lerna** (purana).
- **Na aane ki baat kaise karein:** "Maine use nahi kiya. Main workspaces ke saath monorepos jaanta hoon. Aisa tool dependency-aware task running aur caching jodta hai. Main docs padhunga aur chhota example banaunga." Phir **ek line ka example**:

```jsonc
// turbo.json
{ "tasks": { "build": { "dependsOn": ["^build"], "outputs": ["dist/**"] },
             "test":  { "dependsOn": ["build"] } } }
```

**Farq / kya yaad rakhna hai:** "tool nahi aata" **normal** hai; interviewer yeh dekhta hai ki **tum woh problem samajhte ho jo yeh solve karta hai**. Web search definition de deti hai; tumhe **reasoning** dikhani hai.

---

## Part 2: Dependency injection aur SOLID

### Cross Question 1: "Dependency injection kya hai?"

**Candidate ne kya bataya:** usne kaha ki interview mein use DI **yaad nahi aaya** (bhool gaya).

**Ek strong answer:** class apni dependencies **khud banane** (andar `new Database()`) ki jagah unhe **receive** karti hai (constructor, parameter ya framework se). **Kyun:** **testability** (fake pass karo), **flexibility** (implementation badlo), **kam hidden coupling**. **NestJS** (Node) aur Spring (Java) jaise frameworks **container** dete hain jo dependencies banata aur inject karta hai.

```ts
// without DI: hard to test, tied to one database
class OrderService {
  private db = new PostgresDb();
  create(o) { return this.db.save(o); }
}

// with DI: depends on an interface, easy to test
interface OrderRepo { save(o: Order): Promise<void>; }
class OrderService {
  constructor(private repo: OrderRepo) {}
  create(o: Order) { return this.repo.save(o); }
}
const service = new OrderService(new InMemoryRepo());   // in a test
```

**Kinds:** constructor injection (preferred), setter injection, parameter injection. **Pitfall:** service locator (globally cheezein dhoondhna) dependencies dobara chhupa deta hai.

**Farq / kya yaad rakhna hai:** candidate ko DI naam yaad nahi aaya. Aam recovery: "Maine bina naam ke use kiya hai: function mein database client pass karna taaki tests mein mock kar sakoon." **Term ko apne kiye hue kisi kaam se jodo.**

### Cross Question 2: "SOLID samjhao."

**Candidate ne kya bataya:** report mein SOLID ko un topics mein ginaya gaya jo poochhe gaye, lekin candidate ke jawab ki detail nahi hai. Uske gaps mein se ek ke roop mein dekha ja sakta hai.

| Letter | Rule | Ek line ka example |
|---|---|---|
| **S** | **Single responsibility**: class ke badalne ki ek hi wajah | `InvoiceCalculator` ko `InvoicePrinter` se alag karo |
| **O** | **Open/closed**: extension ke liye khula, modification ke liye band | Naya payment method naye class ke roop mein jodo, purane code mein naya `if` nahi |
| **L** | **Liskov substitution**: subtype wahan kaam kare jahan uska parent kaam karta hai | `Square` jo `Rectangle` ke `setWidth` contract ko todta hai galat hai |
| **I** | **Interface segregation**: kai chhote interfaces ek bade se behtar | Read-only client ko `delete()` implement karne par majboor mat karo |
| **D** | **Dependency inversion**: abstractions par depend karo, concrete classes par nahi | Service `OrderRepo` par depend karti hai, Postgres class par nahi (DI isme madad karta hai) |

**Interview mein kaise batayein:** **har letter ke liye ek sentence aur ek example** do, aur bolo ki **SOLID guide hai, kanoon nahi**; zyada laagu karne se bekaar layers bante hain.

---

## Part 3: Node.js aur databases

### Cross Question: "Node.js fundamentals?"

**Candidate ne kya bataya:** Node gaps ke taur par aaya (topic title mein), detail nahi.

**Ek strong answer (checklist):**
- **Single thread plus event loop**, file system, DNS, crypto ke liye **thread pool (libuv)**; heavy CPU kaam se **loop kabhi block mat karo** (worker threads ya doosri service use karo).
- Bade data ke liye **streams**, **backpressure**.
- Kai cores ke liye **cluster ya har container mein ek process**.
- **Error handling:** promise rejections, aakhri sahara ke roop mein `uncaughtException`, graceful shutdown.
- **Performance:** request path par sync calls se bacho, **`--inspect` aur heap snapshots se profile**, connection pooling.

(Details ke liye Node fundamentals aur work distribution wali guide dekho.)

### Cross Question: "Database indexing?"

**Candidate ne kya bataya:** usne report kiya ki indexing ek aisa topic tha jiska **woh jawab de saka**, jisne uski apni nazar mein position ko "beech" mein rakha.

**Ek strong answer:**
- **Index** (aksar **B-tree**) keys ko sorted rakhta hai taaki lookup table scan karne ke bajaye **O(log n)** ho.
- **Fayde:** tez lookups, ranges, sorting aur joins. **Costs:** **slow writes**, **zyada storage**.
- **Design:** **`WHERE`, `JOIN`, `ORDER BY`** mein use hone wale columns par index; **composite indexes** **leftmost-prefix rule** follow karte hain (`(a, b)` par index `a` aur `a, b` ki madad karta hai, akele `b` ki nahi); **selectivity** matter karti hai (boolean par index kam madad karta hai); **covering indexes** mein saare zaroori columns hote hain.
- **`EXPLAIN` se check karo** ki index use ho raha hai. `WHERE` mein indexed columns par **functions se bacho** (index use rok dete hain), aur **over-indexing** se.

**Farq / kya yaad rakhna hai:** indexing ka jawab de sakta tha, lekin shayad shallow. Jodo: composite index ka order, selectivity aur `EXPLAIN`.

---

## Part 4: Commentary coding rounds ke baare mein kya kehti hai

Points jo candidate (aur commenters) ne kahe, **taiyaari ke liye kaam ke**:

1. **Arrays, strings aur objects (maps) kai interviews ke zyadatar coding sawal cover karte hain.** Har ek mein **kuch problems ka set practice karo**, **do-teen patterns** ke saath (two pointers aur sliding window, hash map counting, sorting plus scanning).
2. **Har concept ka apni company mein use jaano**: agar poochha jaye "kahan use kiya?", to **asli example rakho**. Use case na bata paana definition miss karne se zyada tezi se baat khatam karta hai.
3. **Tool nahi aata** to chalta hai; **fundamentals nahi aate** to mehnga padta hai. Agar sawal tumhari jaankari ke bahar hai: **batao, sabse kareeb jo jaante ho woh do, aur batao kaise pata lagaoge**.
4. **Paanch minute mein rejection tumhare baare mein faisla nahi hai**; interviews ek din fit naapte hain. **Dil par mat lo**, jo sawal chhute unhe likho, aur **unhe padho** (yahan: monorepo tooling, DI, SOLID).
5. **Apne public posts aur interviews ko alag aur honest rakho.** Tumhare claims baad mein **background verification** se check hote hain, isliye jo bhi kaho sach hona chahiye.

---

## Kya behtar karein (is interview se)

| Gap | Fix |
|---|---|
| Monorepo build tools nahi aate the | Ek tool ke docs padho, do-package example banao, caching samjhao |
| Dependency injection bhool gaya | Constructor-injection example seekho aur apne code se jodo |
| SOLID adhoora | Har letter ke liye ek sentence aur ek example yaad karo |
| Indexing jawab diya lekin shallow | Composite index order, selectivity aur `EXPLAIN` jodo |
| Use cases taiyaar nahi | Jo concept ginao uske liye apne kaam ka ek asli example rakho |

## Common mistakes

- Example ke bina definitions ratna.
- "Maine suna nahi" kehkar wahin ruk jaana.
- Chhote code par design patterns zyada laagu karna.
- Har column par index.
- Galat column order ka composite index.
- Node event loop block karna.

## Practice questions (jawab dhako, zor se bolo)

1. Monorepo kya hai, aur task-caching build tool kya jodta hai?
2. Monorepo ke fayde aur nuksan?
3. Dependency injection kya hai? Code mein dikhao.
4. DI tests ko aasaan kyun banata hai?
5. Har SOLID letter ka ek example do.
6. SOLID kab zyada laagu ho jaata hai?
7. B-tree index query ko tez kaise karta hai, aur kya cost hai?
8. Leftmost-prefix rule kya hai?
9. CPU task ko Node ko block karne se kaise rokte ho?
10. In ideas mein se har ek ko apne kaam mein kahan use kiya hai?
