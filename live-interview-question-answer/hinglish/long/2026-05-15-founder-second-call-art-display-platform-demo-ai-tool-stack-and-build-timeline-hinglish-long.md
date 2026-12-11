# Founder Second Call (Hinglish): Art-Display Platform, Product Demo, AI Tool Stack aur Build Timeline: Long Guide

English version: [long](../../2026-05-15-founder-second-call-art-display-platform-demo-ai-tool-stack-and-build-timeline/long/2026-05-15-founder-second-call-art-display-platform-demo-ai-tool-stack-and-build-timeline-long.md) | Quick: [hinglish quick](../quick/2026-05-15-founder-second-call-art-display-platform-demo-ai-tool-stack-and-build-timeline-hinglish-quick.md)

Interview date: 2026-05-15. Pehli call wale hi **non-technical founder** ke saath 15 minute ki **doosri call** (product idea aur sample phased plan ke liye pehli guide dekho: [2026-05-01-founder-call-art-display-platform-scoping-and-phased-plan](../../2026-05-01-founder-call-art-display-platform-scoping-and-phased-plan/long/2026-05-01-founder-call-art-display-platform-scoping-and-phased-plan-long.md)). Yeh call **alag content** hai: founder ne maanga ki **candidate ka product kaam dikhaye**, **kaun se AI tools use karta hai**, **likhe hue plan ka walkthrough**, **kitna samay aur mahine ki cost**, aur **door ke public venues mein screens kaise control honge**. Final round business partner ke saath hai aur **communication** ke baare mein hai, technology nahi.

Tags: product-management, ai-llm-agents

## Guide kaise padhein
Har sawal mein teen hisse: **Candidate ne kya jawab diya** (asli call se), **Ek strong answer**, aur **Farq / kya jodna hai**.

---

## Words jo chahiye

| Word | Easy matlab |
|---|---|
| **Beta launch** | Asli users ke liye pehli limited release |
| **Digital signage** | Public jagahon par screens jo scheduled content dikhaati hain |
| **Player app** | Screen device par chhoti app jo content fetch karke chalati hai |
| **Playlist / schedule** | Items aur samay ki list jo screen ko dikhani hai |
| **Heartbeat** | Device se regular "main zinda hoon" signal |
| **Proof of play** | Log jo dikhata hai kya, kahan aur kab dikhaya gaya |
| **Moderation** | Public ko dikhane se pehle content check karna |
| **Session replay** | Page par user kaise chala uski recording |

---

## Part 1: Purana kaam dikhana

### Cross Question 1: "Tumne kya banaya hai? Dikha sakte ho?"

**Yeh asal mein kya poochta hai:** "Kya tum product ko **non-technical insaan** ko samjha sakte ho, aur kya saboot hai?"

**Candidate ne kya jawab diya:** usne ek public demo dikhaya: badi companies ke stocks ka dashboard jisme **social buzz** score, **sentiment** score, chat helper aur market views the. Purana chat helper load nahi hua aur candidate shant rehkar aage badh gaya.

**Ek strong answer:**
- **Ek sentence, saaf shabdon mein:** "ek platform jo social sites aur news se shor jama karta hai aur investors ko dikhata hai ki stock ke baare mein **log kaisa mehsoos karte hain**."
- **Public demo dikhao** (candidate ka demo), aur batao **tumne** kya banaya.
- **Screen share taiyaar rakho**: tabs khule, ek public example loaded, page fail ho to backup.

**Farq / kya jodna hai:** candidate ne demo achhe se handle kiya. Jodo: pehle ek plain sentence, phir demo, aur har link call se pehle test karo.

### Cross Question 2: "Kitna samay laga?"

**Candidate ne kya jawab diya:** dashboard mein **lagbhag teen hafte** aur market features mein **lagbhag ek mahina** laga, zyadatar back-end kaam, aur yeh AI tools ke use se pehle ki baat hai.

**Ek strong answer:** **context ke saath samay** do. **Samjhao ki seedha dikhne wala product bhi samay kyun leta hai:** **kai API calls**, data cleaning, edge cases aur testing. Non-technical founders **imandaar wajahon ki izzat** karte hain.

**Farq / kya jodna hai:** candidate ka jawab theek tha. "Kyun" ek line mein jodo (API calls, data cleaning, edge cases, testing).

---

## Part 2: "Kaun se AI products use karte ho banane ke liye?"

### Yeh asal mein kya poochta hai

"Kya tum **tez aur modern** kaam karte ho, aur kya jaante ho **kaun sa tool kis kaam ke liye** hai?"

**Candidate ne kya jawab diya:** usne aisa flow describe kiya jisme har stage ke liye AI tools hain, lekin review ka koi saaf rule nahi bola.

### Ek strong answer: har stage ka ek tool

| Stage | Tool ki kism | Tum isse kya karte ho |
|---|---|---|
| Idea aur market check | Sources wala research assistant | Competitors, pricing, audience |
| Pitch aur requirement documents | Writing assistant | Product requirement doc, user stories |
| Landing page aur pehli screens | Prompt-to-app builder | Ghanto mein kaam karta draft |
| Asli application | AI coding editor ya agent | Draft ke upar, apni repository mein build |
| Code review | Automated reviewer | Merge se pehle bugs pakdo |
| Marketing content | Content generator | Posts, copy, images |

**Bolne ka rule:** "**AI draft karta hai, main decide karta hoon.** Main jo likhta hai woh sab review karta hoon, tests chalata hoon, aur code **meri** control mein rakhta hoon."

**Farq / kya jodna hai:** **review rule** zaroor jodo, kyunki non-technical founders quality aur ownership ko lekar chintit rehte hain.

---

## Part 3: Likhe hue plan ka walkthrough

### Candidate ne kya jawab diya (kya present kiya)

- **Partners:** screens khud banane ki jagah **maujooda screen network** use karo.
- **Beta scope:** **ek partner, ek sheher, 20 paying artists**.
- **Stack:** artist app aur admin ke liye **Next.js, TypeScript aur Tailwind**, back end ke liye **FastAPI aur Postgres**, artwork files ke liye **object storage**, API ke liye **front-end hosting** plus **cloud hosting**.
- **Payments:** payment provider (ya subscription billing service) se **subscriptions**.
- **Analytics:** pehle din se **free session-replay tool** aur **web analytics**.

### Cross Question 3: "Kitna samay lagega, aur mahine ki extra cost kya hogi?"

**Yeh asal mein kya poochta hai:** "Kya tum **dates aur budget** de sakte ho jisse business person plan kar sake?"

**Candidate ne kya jawab diya (timeline):**
- **Week 1:** landing page, **beta signup**, dono apps pehle form mein, QR aur payment setup, **human moderation ke saath manual ad scheduling**.
- **Weeks 2 se 3:** artists ke liye analytics aur visibility, agent systems ke saath **automation**, phir **self-onboarding**.
- **Naam liya risk:** **obscene ya political content** kabhi public screen par nahi pahunchna chahiye, isliye **pehle human moderation**, baad mein automation.
- **Jode gaye ideas:** **B2B brand slots**, **location-based curation**, **hotel aur corporate lobby** outreach.
- **Cost:** founder ne seedha poochha, lekin jawab sirf samay par raha. **Mahine ki cost nahi di gayi.**

**Ek strong answer: cost ke liye table use karo:**

| Cost group | Kya cover | Kaise badhta hai |
|---|---|---|
| Hosting | Front end, API, database | Shuru mein chhota aur flat, traffic ke saath badhta hai |
| Storage aur delivery | Artwork files, image variants, CDN | Artworks aur views ki sankhya ke saath |
| Payments | Provider ka har transaction fee | Revenue ka percentage |
| AI aur moderation | Image checks, summaries | Har process hue item par |
| Tools | Analytics, error tracking, email | Shuru mein aksar free ya kam |
| People | Human moderation ke ghante | Uploads ki volume ke saath |

**Bolo:** "Beta ki platform running cost **chhoti** aur zyadatar **per-use** hai; jo cost **badhti** hai wo **moderation aur payments** hai, aur main pehle hafte se **har artist ki cost track** karunga." **Current prices check karke exact figures baad mein bhejne ka offer do.** Call par numbers andaza mat lagao.

**Farq / kya jodna hai:** timeline ka shape achha tha (week 1, weeks 2 se 3, risk). Missing: **mahine ki cost**. Table se jawab do aur exact figures baad mein bhejne ka offer do.

---

## Part 4: "Door ke airports mein screens kaise control karenge?"

### Yeh asal mein kya poochta hai

"Kya tum **device control aur reliability** par soch sakte ho jo hardware tumhara nahi hai?"

### Candidate ne kya jawab diya

Screen partner ke paas **koi API ya streaming interface** hoga aur team usse connect karegi. Founder ne clear kiya: **partners screens lagate hain, lekin platform ko unka remote control sambhalna hoga**. Jawab general raha ("hamein interface chahiye").

### Ek strong answer

```text
Artist uploads art -> moderation -> approved library
Scheduler builds a playlist per screen (time slots, location, rules)
Screen player app (or the network's player) polls: GET /screens/{id}/playlist
   - receives items as signed, expiring URLs; pre-downloads and caches them (works offline)
   - plays on schedule; sends a heartbeat every minute
   - sends proof of play: item, start, end, errors
Control plane shows: online or offline, last heartbeat, current item, errors
Operations: remote refresh, emergency "blank screen" switch, content takedown within minutes
```

**Present karne ke options:**
1. **Partner network ki API use karo** (shuru karne ka sabse tez): tum approved creatives aur schedules submit karte ho; woh unhe chalate hain. Unki **playback reports** maango.
2. **Apna halka player** (kiosk mode mein web page ya chhoti app) jo apna playlist **pull** karta hai: **behtar control aur data**, zyada kaam.
3. **Hybrid:** 1 se shuru karo, volume justify kare to 2 banao.

**Key points:** devices **pull** karte hain (inbound ports nahi), **offline cache**, **content signing**, **heartbeat aur alerts**, **proof of play** (artists aur brands maangenge), aur **emergency stop**.

### Farq / kya jodna hai

Candidate ka "interface chahiye" idea sahi disha mein hai lekin general raha. Jodo: **pull-based player**, **heartbeat**, **proof of play**, **offline cache**, aur **emergency stop**.

---

## Part 5: Closing aur agla round

- Founder ne jaldi faisla karne ke liye **kaam ke public samples** maange. **Haan bolo aur usi din bhejo** apne har ek mein jo banaya uske chhote note ke saath. Candidate ne kai public apps taiyaar kiye aur ek private ko public karne ka plan banaya.
- Agla round **business partner** ke saath hai aur **technical nahi**: yeh **communication** check karta hai, kyunki woh doosre desh aur language background se hain.
- Poochhne layak achha sawal: "**Decision timeline kaisi dikhti hai, aur pehle mahine ka kaam kya hoga?**" Candidate ne hiring timeline ke baare mein poochha. Theek; chhota aur vinamra rakho.

### Candidate ke share kiye sabak (non-technical rounds ke liye kaam ke)

- **Yeh rounds trust aur clarity ke baare mein hain,** algorithms ke nahi. Coding problem mein approach badal sakte ho, lekin yahan **galat statement se peeche nahi hat sakte**. **Kam bolo, saaf bolo, aur sirf wahi jiske peeche khade ho sako.**
- **Bhatakne se bacho.** Structured, chhota jawab dikhata hai ki tum team lead kar sakte ho.
- **Wo aisa insaan dhoondh raha hai jo poora product end to end sambhal sake**, aur jo use **saaf shabdon mein samjha sake**. Wahi pitch karo.
- **Public samples taiyaar rakho**, aur founder ka follow-up aasaan banao.

---

## Kya behtar karein (is interview se)

| Pal | Candidate ne kya kiya | Behtar kadam |
|---|---|---|
| Mahine ki cost | Jawab nahi diya | Cost-group table use karo aur exact figures baad mein bhejne ka offer do |
| Remote screen control | General raha | Pull-based player, heartbeat aur proof-of-play design do |
| Purana demo | Load nahi hua | Call se pehle har link test karo |
| Tools ki list | Rule ke bina | "AI draft karta hai, main review karke decide karta hoon" jodo |
| Samples | Der se | Call se pehle public portfolio page taiyaar rakho |
| Lambe spoken jawab | Zyada bola | Chhota, structured, aur ruk jao |

## Common mistakes

- Timeline dena lekin cost nahi.
- Bina check kiye prices andaza lagana.
- Non-technical founder ke saath technical jargon.
- Moderation safe hone se pehle automation ka vaada.
- Field mein devices ke liye offline plan nahi.
- Public portfolio na rakhna.

## Practice questions (jawab dhako, zor se bolo)

1. Apna best product ek plain sentence mein samjhao.
2. Seedha dikhne wala app banane mein hafte kyun lagte hain?
3. Banane ke har stage par kaun sa tool use karte ho, aur tumhara review rule kya hai?
4. Beta mein kitna samay lagega, aur weekly milestones kya hain?
5. Platform ki mahine ki cost mein kya hota hai, aur sabse tez kya badhta hai?
6. Harmful content ko public screen tak pahunchne se kaise rokte ho?
7. Airport ki screen ko content kaise milta hai aur woh kaise report karti hai ki chala?
8. Screen ka internet chala jaye to kya hota hai?
9. Founder ne aaj samples maange to kya bhejte ho?
10. Non-technical round mein pakka na ho to kaise jawab dete ho?
