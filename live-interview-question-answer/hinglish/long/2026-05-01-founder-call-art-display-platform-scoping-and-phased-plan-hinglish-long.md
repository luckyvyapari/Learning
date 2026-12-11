# Founder Call (Hinglish): Art-Display Platform ko Scope karna aur Phased Plan likhna: Long Guide

English version: [long](../../2026-05-01-founder-call-art-display-platform-scoping-and-phased-plan/long/2026-05-01-founder-call-art-display-platform-scoping-and-phased-plan-long.md) | Quick: [hinglish quick](../quick/2026-05-01-founder-call-art-display-platform-scoping-and-phased-plan-hinglish-quick.md)

Interview date: 2026-05-01. **Non-technical founder** ke saath 18 minute ki **pehli call**, jo ek **naye platform** ke liye **lead full-stack engineer** hire kar rahi hai. Artists subscribe karte hain aur artworks upload karte hain; platform unhe public venues ki screens par dikhata hai; founder ko **sirf execution nahi, ideas** chahiye. **Coding nahi hui.** Follow-up task: **time estimates aur suggestions ke saath phased execution plan likho**, phir doosri call, phir partner ke saath call.

Tags: product-management, system-design

## Guide kaise padhein
Har sawal mein teen hisse: **Candidate ne kya jawab diya** (asli call se), **Ek strong answer**, aur **Farq / kya jodna hai**. Guide ke ant mein dobara use hone layak **sample phased plan** hai.

---

## Words jo chahiye

| Word | Easy matlab |
|---|---|
| **PMF** | Product-market fit: log sach mein chahte hain aur paisa dete hain |
| **MVP** | Sabse chhota version jo idea prove kare |
| **Content moderation** | Uploads ko banned ya kharab content ke liye check karna |
| **Digital signage / DOOH** | Public jagahon par screens jo scheduled content dikhaati hain |
| **Subscription / MRR** | Mahine ke payments / monthly recurring revenue |
| **Observability** | Logs, metrics aur traces jo dikhate hain system kaise behave karta hai |
| **CDN** | Users ke paas ke servers jo images aur files tezi se deliver karte hain |
| **Webhook** | Kuch hone par (jaise payment) service tumhare server ko call karti hai |

---

## Part 1: Introductions aur background sawal

### Cross Question 1: "Kaun sa startup chalaya? Abhi kya karte ho? 'End to end' mein kya kya aata hai?"

**Yeh asal mein kya poochta hai:** "Kya tum saboot de sakte ho, aur kya tum business bhi samajhte ho code ke saath?"

**Candidate ne kya jawab diya:** college startup jo students ko study material (PDFs aur printed copies) bechta tha, band ho gaya aur ab online nahi; abhi sentiment product par lead role; aur 2021 se kai personal projects. **Pehle wale ka live link nahi hai, yeh honestly bataya. Achha.**

**Ek strong answer:**
- **Ek startup story chaar sentences mein** batao: problem, kya banaya, kaise becha, kya hua.
- **End to end** define karo: **design, front end, back end, database, deployment, cloud, payments, analytics, aur (founder ke roop mein) sales aur marketing**.
- **Saboot do:** code repository aur live products. Interviewer ne **email par examples** maange. **Teen links taiyaar rakho**: ek live product, ek repository, ek write-up.

**Farq / kya jodna hai:** honest jawab achha tha. Jodo: pehle startup ke liye bhi chhota write-up (numbers ke saath) taaki "live link nahi" ke bavjood saboot ho.

---

## Part 2: Product samajhna (call ka sabse achha hissa)

### Product (founder ne jaise samjhaya)

- Artists **mahine ka subscribe** karte hain, phir **10 artworks tak upload** karte hain (ek-ek karke ya bulk mein) details aur **apne link** ke saath.
- Link **QR code** ban jaata hai. Info **display template** mein jaati hai: image, artist ka naam, artwork ka naam, price aur QR code.
- Templates **cloud se schedule** hote hain **public venues ki screens** par (founder ke partners screens laga sakte hain). Har artwork rotation mein **30 second** dikhta hai.
- Views par **analytics**. QR codes **sirf informational** hain: platform par sales nahi. Revenue **subscription** hai.
- **Content rules:** **kharab-quality images, explicit, sexual ya politically motivated content** reject.
- **Do sites** (artist side aur admin side), **pehle web, baad mein simple mobile**. Abhi product-market fit nahi; **shunya se shuru**.

### Cross Question: "Chhote mein, kaun use karta hai? B2B? Paisa kaise banega? PMF hai?"

**Candidate ne kya jawab diya:** usne poochha **users kaun hain, company kaise kamati hai, PMF hai ya nahi, payment involve hai (QR code) ya nahi**, aur **kaun sa cloud**. Phir usne **system ko do interfaces ke roop mein dohraya: artists aur admins**.

**Farq / kya jodna hai:** **bahut achhi discovery aadat.** Aise sawal poochhna sahi hai; ise rakho.

### Cross Question: "Ise execute kaise karoge?"

**Candidate ne kya jawab diya:**
- Pehli reaction: "yeh simple landing page lagta hai, ek prompt". Phir: beta ke liye **rapid prototype tool use karo, repository mein export karo, aur founder ke design system (**Figma**, jiske tooling code se jude hain) ke saath **Next.js, TypeScript aur Tailwind** par sahi se build karo**.
- Doosre sawal (ideas) ke liye: tracking ke liye Google Analytics, pehle phase ke liye **MongoDB ya Supabase**, back end ke liye **FastAPI**, personalization ke liye **vector database ke saath LangChain** agents, aur **hosting platform ke saath bundled observability**.
- Phir usne **30 minute mein likha hua plan bhejne** par haan kaha, aur draft karne mein AI assistant use kiya (achhe brief ke saath: user, platforms, deployment, observability, phases, har task ka samay).

**Ek strong answer (jo founder chahta tha: plan aur creativity):**
1. **Pehle clarify karo:** **pehle 90 din ka goal**, **pehla venue aur screens ki sankhya**, **budget**, kya maujood hai (design deck), kaun decide karta hai.
2. **Sabse risky hisse batao:** (a) **content moderation**, public jagah par ek bhi kharab image business khatam kar sakti hai; (b) **screen management** (reliable remote playback, offline behavior, updates); (c) **artists ko value dikhana** (views aur scans); (d) **venue relationships**.
3. **Phased plan do** (neeche), har phase kuch **demonstrate** karne layak par khatam.
4. **Ideas do** (founder ne creativity maangi).

**Farq / kya jodna hai:** founder ne **product ke baare mein creativity** maangi, sirf tools nahi. Pehle **user value** (artist dashboard, view counts, QR scans, curation) aur **risks** (moderation) ki baat karo, phir stack. "Ek prompt mein landing page" **scope ko kam batata hai** (screen playback, scheduling, moderation, billing). Founder ke idea ko kabhi "simple" mat kaho.

---

## Part 3: Sample phased plan (yeh shape dobara use karo)

| Phase | Hafte | Goal | Deliverable |
|---|---|---|---|
| **0. Discovery** | 1 | Requirements, risks, success measures, design review | Likha scope, architecture sketch, risk list |
| **1. Artist sign-up aur upload** | 2 se 3 | Accounts, **subscription billing**, 10 artworks tak upload, validation | Test payments ke saath kaam karta sign-up, image storage |
| **2. Moderation pipeline** | 1 se 2 | Automatic checks (image quality, explicit content detection) plus **human review queue** | Approve ya reject flow, audit log |
| **3. Template aur QR** | 1 | Display template, artist ke link se QR code | Preview ki artwork screen par kaisa dikhega |
| **4. Admin aur scheduling** | 2 se 3 | Admin site: approve, har screen ke liye schedule, rotation rules | Schedule jo test screen par chale |
| **5. Screen player** | 2 | Reliable player app ya signage service integration, **offline cache**, heartbeat | Ek venue par pilot |
| **6. Analytics** | 1 se 2 | Impressions, QR scans (tracked redirect link), artist dashboard | Reports jo artists dekh sakein |
| **7. Hardening aur launch** | 1 se 2 | Security, backups, monitoring, load test, support flow | Launch checklist poori |
| **8. Mobile (baad mein)** | launch ke baad | Simple mobile view | Feedback ke hisaab se |

**Total: chhoti team ke liye lagbhag 12 se 16 hafte, pilot lagbhag week 8 se 10 par.** Hamesha **assumptions batao** (team size, design diya gaya, third-party signage software use hua).

### Architecture sketch (plan mein shamil karo)

```text
Artist site (Next.js) --> API (FastAPI or Node) --> PostgreSQL
        |                      |-> Object storage + CDN (artwork images)
        |                      |-> Payments (subscription + webhooks)
        |                      |-> Moderation queue (auto checks, human review)
Admin site ---> Scheduler ---> Screen player (pulls playlist, caches, reports plays)
QR link ---> tracked redirect (counts scans) ---> artist's own site
Logs, metrics, alerts (observability)
```

**Samjhane layak key decisions:**
- Accounts, subscriptions, schedules aur audit logs ke liye **Postgres** (relational data aur paisa).
- Images ke liye **object storage aur CDN** (tez, sasta, resize).
- **Webhooks ke saath payment provider** (cards kabhi store mat karo).
- **Screens playlist pull karti hain** aur **cache** karti hain, taaki network girne par screen blank na ho.
- **Tracked QR link** (tumhara short URL jo artist ke link par redirect karta hai) founder ke chahe hue **scan counts** deta hai, aur phir bhi "informational" rehta hai.
- **Moderation product feature hai**, baad ka khayal nahi: pehle automatic checks, kuch bhi public screen tak pahunchne se pehle **human approval**.

### Ideas jo suggest karne hain (founder ne maange)

- **Artist dashboard:** har screen aur venue par views, QR scans, best time slots.
- **Smart scheduling:** barabari se rotate; busy hours ke premium slots upsell ke roop mein.
- **Curation tools:** tags, themes, venue-specific playlists (airport ka mood vs lounge).
- Consistent layout, colour matching aur accessibility ke saath **templates auto-generate**.
- QR code se pahunchne wala **chhota "artist ke baare mein" page** (agar artist ki website nahi hai).
- Artists ko titles aur descriptions likhne mein madad karne wala **site par assistant** (human control ke saath).
- **Pilot metric:** 3 mahine baad bache artists, har 1,000 views par scans.

---

## Kya behtar karein (is interview se)

| Pal | Candidate ne kya kiya | Behtar kadam |
|---|---|---|
| Idea ko chhota batana | "Ek prompt mein simple landing page" | Founder ke idea ko kabhi chhota mat karo. Pehle asli hisse ginao |
| Tools pehle | Stack pehle bola | Pehle user value aur risks, phir stack |
| Moderation | Plan tak zikr nahi | Call mein hi uthao: yeh sabse bada business risk hai |
| Plan ka vaada | 30 minute mein plan dene ki haan | Ek din lo. Founder ko speed nahi, quality chahiye thi |
| Saboot | Pehle startup ka live proof nahi | Numbers ke saath chhota write-up rakho |
| Time estimates | Abhi nahi diye | Ranges do aur assumptions batao |

## Common mistakes

- Goal, budget aur pehle venue ke sawal skip karna.
- Moderation ko optional maanna.
- Card data store karna.
- Ek bada phase, koi demo nahi.
- Screens ke liye offline behavior nahi.
- Assumptions ke bina date ka vaada.
- Outcomes ki jagah tools pitch karna.

## Practice questions (jawab dhako, zor se bolo)

1. Non-technical founder se pehli call mein kya poochte ho?
2. Is platform ke teen sabse bade risks kaun se hain?
3. Architecture ek slide par sketch karo.
4. Unsafe content ko public screen se kaise door rakhte ho?
5. QR ko "informational" rakhte hue QR scans kaise ginoge?
6. Network girne par screens ko kaise behave karna chahiye?
7. Hafte aur assumptions ke saath phased plan do.
8. Artists ko renew karne mein madad karne wale paanch product ideas do.
9. Pehle kya banaoge aur kyun?
10. Founder ko har hafte progress kaise dikhate ho?
