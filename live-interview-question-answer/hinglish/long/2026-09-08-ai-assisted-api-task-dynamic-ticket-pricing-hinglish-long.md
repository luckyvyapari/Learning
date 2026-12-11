# AI-Enabled API Task (Hinglish): Maujooda Codebase Mein Dynamic Ticket Pricing: Long Guide

English version: [long](../../2026-09-08-ai-assisted-api-task-dynamic-ticket-pricing/long/2026-09-08-ai-assisted-api-task-dynamic-ticket-pricing-long.md) | Quick: [hinglish quick](../quick/2026-09-08-ai-assisted-api-task-dynamic-ticket-pricing-hinglish-quick.md)

Interview date: 2026-09-08. Ek **insurance-workflow startup** (insurance agencies ke liye document automation) ke liye ek hosted coding platform mein 60 minute ka **online assessment**. Task: ek **maujooda Node aur Express codebase** (events, venues, sections, orders, tickets, payments) mein **dynamic pricing API implement karo**. Interviewer ne platform mein **AI assistant bhi enable** kiya tha. Part 2 (aakhri 8 minute) candidate ke company ke products ke baare mein sawal the.

Tags: node-backend-api, python, engineering-practices

## Guide kaise padhein
Har section mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer**, aur **Candidate ne kya kiya / kya jodna chahiye**.

---

## Words jo chahiye

| Word | Easy matlab |
|---|---|
| **Dynamic pricing** | Demand, timing aur quantity ke saath price badalta hai |
| **Sell-through** | Capacity ka kitna hissa pehle se bik chuka ya hold hai |
| **Demand tier** | Sell-through se chuna gaya price multiplier |
| **Urgency multiplier** | Event ki date kitni paas hai us se chuna gaya price multiplier |
| **Bulk discount** | Khareedar bahut tickets le to discount |
| **Soft delete** | Record deleted mark hota hai lekin rakha jaata hai |
| **Route order** | Express routes ko usi order mein match karta hai jis mein register hue |
| **Integration test** | Aisa test jo asli HTTP routes call karta hai |
| **Spec-driven** | Pehle saaf spec likho, phir build karo ya AI se banwao |

---

## Part 1: Task aur codebase padhna

### Task (summary)

- **Maujooda project** jisme auth routes, venues, events, orders, refunds, data model (user, venue, event, section, order, ticket, payment) aur **bahut saare integration tests** hain. Kuch routes aur services **"not implemented" mark** hain.
- **Demand-based pricing endpoint banao** (jaise ek event section ke liye `GET` dynamic pricing):
  - **Demand-based:** section mein jaise jaise zyada seats bikti hain, **price badhta hai**.
  - **Urgency-based:** **event ki date jitni paas**, price utna zyada.
  - Bade quantity ke liye **bulk discount**.
  - **Detailed response**: pricing tiers, calculation breakdown (unit price, subtotal, fees, discount, total).
  - **Validation aur errors:** section ID missing to **400**, event nahi mila to **404**, section us event ka nahi to **404**, invalid quantity to **400**.
- **Repository mein hints:** helper script folder, API documentation, **ek pricing service jisme pehle se helper functions hain** (pricing tier, refund tier, dynamic pricing tier, order total, processing fee), aur **tests jo expected behavior batate hain**.

### Candidate ne kaise shuru kiya

Usne requirements, architecture notes aur **implemented aur missing routes ki list** padhi, phir failures dekhne ke liye **tests chalaye** (jaise "400 lautata hai, section missing hai"). Interviewer ne coach kiya: **"Tests se shuru mat karo. Feature requirements se shuru karo, jaise kaam par karte ho. Tests uske natije mein paas hone chahiye."** Achha sabak.

---

## Part 2: Ise kaise approach karein (strong method)

1. **Pehle spec aur maujooda code padho.** Dhoondho **pehle se kya implemented hai** (models, helper functions, auth, services) aur kya **missing** hai. Jo helpers hain unhe dobara mat likho.
2. **Behavior ko table ki tarah likho**: inputs, outputs, errors. **Validation order** shamil karo.
3. **Coding se pehle plan** (ya AI se plan draft karwao aur tumse sawal poochhne do, phir chhoti spec file likho).
4. **Patli layers mein build karo:** route, phir controller, phir service, phir pricing calculation. Har ke baad related tests chalao.
5. **Tests ko check ki tarah use karo**, guide ki tarah nahi.
6. **AI jo kuch bhi likhe sab review karo**, aur end mein poora test suite chalao.

### Validation order (bahut aam point)

```text
1. Authenticate the request                         -> 401 if missing
2. Validate required inputs (sectionId, quantity)   -> 400 if missing or invalid
3. Load the event (not soft-deleted)                -> 404 "event not found"
4. Load the section scoped to that event            -> 404 "section not found"
5. Compute availability and price                   -> 200
```

**Yeh order kyun:** pehle sasti checks, aur **404 matlab resource maujood nahi** jabki **400 matlab request kharab hai**. Candidate ki shuruaati failures bilkul isi baare mein thi ki **400 versus 404 kahan se aata hai** (pehla event check 404 ki jagah 400 laut raha tha).

### Route order trap (candidate ne hint pakda)

Express mein `/events/:id` jaisa route, agar static route se **pehle register** ho to **`/events/upcoming` ya `/events/schedule` ko bhi match kar leta hai**. **Static routes ko parameterized se pehle register karo**, warna galat handler chalta hai.

---

## Part 3: Spec ke hisaab se pricing design

Saara paisa **integer cents** mein (floating point kabhi nahi). **Ek baar** round karo, tay jagahon par.

```js
function priceQuote({ basePriceCents, capacity, sold, held, eventDate, now, quantity }) {
  if (!Number.isInteger(quantity) || quantity < 1) throw new AppError(400, "Invalid quantity");

  const sellThrough = (sold + held) / capacity;                 // demand signal
  const demandMultiplier =
    sellThrough >= 0.90 ? 1.50 :
    sellThrough >= 0.75 ? 1.30 :
    sellThrough >= 0.50 ? 1.15 : 1.00;

  const daysLeft = Math.ceil((eventDate - now) / 86_400_000);   // urgency signal
  const urgencyMultiplier =
    daysLeft <= 1  ? 1.40 :
    daysLeft <= 7  ? 1.20 :
    daysLeft <= 14 ? 1.10 : 1.00;

  const unit = Math.round(basePriceCents * demandMultiplier * urgencyMultiplier);

  const discountRate = quantity >= 10 ? 0.10 : quantity >= 5 ? 0.05 : 0;
  const subtotal = unit * quantity;
  const discount = Math.round(subtotal * discountRate);
  const fees = Math.round((subtotal - discount) * SERVICE_FEE_RATE);
  const available = capacity - sold - held;
  if (quantity > available) throw new AppError(409, "Not enough seats");

  return { unit, demandMultiplier, urgencyMultiplier, quantity,
           subtotal, discount, fees, total: subtotal - discount + fees,
           availableSeats: available, sellThrough };
}
```

**Upar ke thresholds examples hain; task ki spec ke numbers use karo.** Jo matter karta hai:
- Maths ke liye **pure function** (kai cases ke saath test karna aasaan), controller validation karta hai aur service lookups.
- **Database se inputs**: sold aur held counts **ticket statuses** (available, held, sold) se aate hain; **soft-deleted** sections aur events **ignore** karo aur **section ko event ke scope mein** rakho.
- **Response shape** mein **breakdown** hota hai taaki client dikha sake price waisa kyun hai.
- **Edge cases:** capacity zero, sold capacity se zyada (data error), event beet chuka (reject ya base price), quantity availability se zyada, **held tickets** jo expire ho sakte hain.

### Ise test karna

- `priceQuote` ke liye **unit tests** (50, 75 aur 90 percent par boundaries, 1, 7 aur 14 din par urgency, 4, 5 aur 10 par bulk).
- Route ke liye **integration tests**: 401, 400 (missing section, kharab quantity), 404 (event, section), expected breakdown ke saath 200.
- **Property check:** sold count badhne par price kabhi kam nahi hota (baaki sab barabar).

---

## Part 4: AI assistant ke saath kaam karna (interviewer ko kya matter karta tha)

Platform ne ek assistant enable kiya tha, aur **use karne ki ijazat thi**. Candidate ka flow: **pehle inspect, phir plan aur AI se specs likhwana** (clarifying sawal poochhna ki urgency tiers kahan rehte hain, invalid quantity kaise treat karein, route ko auth chahiye ya nahi), **plan ek file mein save**, **implement**, **tests chalao**, **jo badla review karo**. AI ne sahi sawal poochhe (nayi table kahan rahe, invalid quantity kaise sambhalein, controller errors kaise dikhaye), aur candidate ne **result file by file review** kiya ("soft delete aur event scoping ke saath section lookup", "availability aur sell-through", "fee breakdown", "controller validation").

**Achhi aadatein jo copy karni hain:**
- **AI ko context do:** spec, route aur service files, reuse hone wale helper functions.
- **Usse pehle plan aur sawal poochhne ko kaho.**
- **Maujooda helpers reuse karo** (candidate ne dekha zyadatar helpers pehle se the aur sirf kuch naye the).
- **Har badlav ke baad tests chalao** aur diff padho.
- Code ko interviewer ko **apne words mein samjhao**.

**Kya avoid karein:** failing test paste karke koi bhi badlav maan lena jo use green kar de; AI ko aise helpers duplicate karne dena jo maujood hain; review chhodna.

Candidate ka time kuch minute upar chala gaya, lekin **saare tests paas hue**. Interviewer ne kaha ki woh **abhi bhi tay kar rahe the AI use ko kaise evaluate karein**, kyunki **haath se coding achha signal nahi bani thi**. **Companies se unsure hone ki ummeed rakho; apni process saaf dikhao.**

---

## Part 5: Candidate ke sawal aur company ke baare mein kya seekha

Achhe sawal poochhe gaye: **company kya banati hai, B2B hai ya B2C, tech stack, workflows kaise chalte hain (cron jobs ya durable workflows), Kafka ya workflow engine use karte hain ya nahi**, aur **AI roadmap mein kaise fit hota hai**. Jawab: ek **B2B insurance-operations platform**; **Go mein back end**, **Next.js front end**, **kuch Python services**, **queue service (Kafka nahi)**; maujooda system **schedule par carrier portals mein login karta hai, documents download karta hai aur har agency ke liye workflows trigger karta hai**; naya project ise **agent systems se poori tarah automate** karna hai; **mushkil problems: customer ki exact requirements samajhna, tezi se scale, support load, aur kai products ko ek cohesive platform jaisa mehsoos karwana**.

**Ek aur sawal jodo:** "Documents par agent reliability kaise evaluate karte hain, aur human review step kaisa dikhta hai?"

---

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| Failing tests se shuru kiya | Requirements se shuru karo, tests confirm karen |
| Validation order galat (400 vs 404) | Upar ke paanch-step order ko use karo |
| Time khatam ho gaya | 10 minute plan karo, layers mein build, baar baar tests chalao |
| Maujooda helpers der se dhoondhe | Pehle service aur helper folders search karo |
| Money math | Integer cents, tay jagahon par round |
| Pata nahi AI use kaise score hota hai | Apna plan, review aur checks narrate karo |

## Common mistakes

- Floating-point money.
- Route order: static routes se pehle `/:id`.
- Section ko event ke scope mein rakhe bina lookup.
- Soft-deleted records ignore karna.
- Sirf sold tickets ginna aur held bhool jaana.
- Jo helpers pehle se hain unhe dobara likhna.
- Poora suite chalaye bina AI output maan lena.

## Practice questions (jawab dhako, zor se bolo)

1. Tumhe codebase aur feature spec mili. Tumhare pehle paanch steps kya hain?
2. Validation checks ka order batao aur har ek ka status code.
3. `/events/:id` ka `/events/upcoming` se pehle hona bug kyun hai?
4. Demand aur urgency multipliers design karo. Numbers kahan se aate hain?
5. Integer cents kyun?
6. Jab tickets hold ho sakte hain to availability kaise ginte ho?
7. Kaun se tests prove karte hain ki sales badhne par price kabhi nahi girta?
8. Is task ke liye AI assistant ko brief kaise karte ho?
9. Time ke dabaav mein AI-likha code kaise review karte ho?
10. Startup se unke workflow system ke baare mein kya poochhte ho?
