# Co-Founder Screen for a Founding Product Role (Hinglish): Problem Framing, Accuracy Claims aur Competitors: Long Guide

English version: [long](../../2026-09-29-co-founder-screen-product-role-problem-framing-metrics-and-competitors/long/2026-09-29-co-founder-screen-product-role-problem-framing-metrics-and-competitors-long.md) | Quick: [hinglish quick](../quick/2026-09-29-co-founder-screen-product-role-problem-framing-metrics-and-competitors-hinglish-quick.md)

Interview date: 2026-09-29. Ek early-stage startup ke **co-founder** ke saath **15 minute ki pehli baat-cheet**. Startup ek **regulated profession** (legal industry) ke liye **long-running autonomous agents** bana raha hai. Role: ek **founding product person** jo builder ho: customers se baat kare, unke kaam karne ka tareeka samjhe, support conversations padhe, competitors ki achhi cheezein seekhe, aur feedback loops chalaye. Job description ne zor diya **"builder first, high taste, confusing product experiences ke liye kam sabr"** par, aur batayi ki yeh role kinke liye **nahi** hai (jinki taakat requirement documents likhna, backlog manage karna ya ceremonies chalana hai). Call **jaldi khatam** ho gayi: co-founder ne kaha ki woh aisa insaan dhoondh rahe hain jiske paas seedha product-management experience zyada ho. Yeh guide un sawalon ko jinhone call doobayi ek plan mein badalta hai jo tum use kar sako.

Tags: product-management, behavioral-hr

## Guide kaise padhein
Har section mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer**, aur **Candidate ne kya kiya / kya jodna chahiye**.

---

## Words jo chahiye

| Word | Easy matlab |
|---|---|
| **Problem statement** | Ek ya do sentence: kiski kaun si problem hai, kitni buri, aur kaise pata |
| **Job to be done** | Asli kaam jo user poora karna chahta hai |
| **Accuracy / hit rate** | Prediction ya alert kitni baar sahi nikla |
| **Precision / recall** | Jo alerts uthaye unme kitne sahi / asli events mein se kitne pakde |
| **Back-test** | Method ko purane data par chalao dekhne ke liye woh kaisa karta |
| **Out-of-sample** | Woh data jo method ne tune hote waqt nahi dekha |
| **Baseline** | Simple alternative jise tumhe harana hai |
| **Positioning** | Product kiske liye hai, kin alternatives ke saamne, aur kyun behtar |
| **Advisory vs execution** | Guidance dena vs user ke liye trades karna |

---

## Part 1: "Pichhle ek ya do saal mein tumne kaun si problem solve ki?"

### Yeh asal mein kya poochta hai

"Kya tum ek problem ko **discovery se delivery tak** aise terms mein bata sakte ho jo ek ajnabi samjhe?" Co-founder ne seedha kaha: "**tumne kaun si problem statement dekhi?**" aur "**mujhe problem samajh hi nahi aayi.**"

### Candidate ne kya kaha

Usne pehle **company** ke baare mein bataya ("ek sentiment platform, zero se hazaar users, 150 enterprise clients"). Interviewer ne beech mein kaha: yeh company hai, **problem** nahi. Phir usne ek **alerting system** bataya aur kaha investors ke paas **bahut zyada data** tha aur har stock ki research mein **20 se 25 minute** lagte the. Interviewer ko phir bhi problem nahi dikhi, kyunki yeh aisa sunai diya ki "hum logon ko batate hain kaun sa stock kharido".

### Ek strong answer (fill-in-the-blanks frame)

> "**[User ka type]** ko **[yeh kaam]** karna padta tha, aur isme **[time, paisa ya errors]** lagte the kyunki **[wajah]**. Maine yeh **[interviews, support tickets, usage data]** se pata kiya. Maine **[solution]** propose kiya aur humne **[metric pehle] se [metric baad]** naapa. Result **[outcome]** raha, aur maine **[seekh]** seekha."

**Alerting story par lagaya hua:**

> "Active traders ko yeh tay karne se pehle ki koi stock dhyan dene layak hai, har stock par **20 se 25 minute** kai dashboards padhne mein lagte the. Client calls mein maine suna ki **subah ka routine** dard tha. Humne har ek ki **wajah** ke saath **ranked alerts** banaye, taaki trader subah **ek chhoti list** padhe aur sirf kuch zaroori ke details khole. Humne **pehle decision tak ka time**, **alert click-through**, aur **repeat weekly use** track kiya. Har stock ka research time lagbhag **X minute** tak gira aur weekly use **Y percent** badha."

Dhyan do: **user, job, cost, evidence, solution, metric, result.** Platform ka description nahi.

---

## Part 2: "95 percent accuracy ka kya matlab hai?"

### Yeh asal mein kya poochta hai

"Kya tum samajhte ho ki tum **kya naap rahe ho**? Finance mein dhundhla accuracy number red flag hai."

### Candidate ne kya kaha

Alerts **teen factors** par depend karte hain (social buzz, sentiment, price), **default weights** ke saath milaye gaye; "**ek mahine mein 95 percent baar sahi**". Interviewer ne dabaya: "**agar yeh itna achha hota, to tum duniya ki sabse achhi trading company hote.**" Candidate ne jawab diya ki company ek **advisory SaaS** product hai aur **trading se compliance ka bojh badhta hai**.

### Ek strong answer

1. **Claim define karo:** "Test window mein hamare uthaye **saare alerts mein se 95 percent tay kiye gaye outcome se match hue**, jaise **stock N din ke andar alert ki direction mein hila**."
2. **Window aur size batao:** "**Ek mahine** mein, **N alerts** par." Ek mahina **chhota** hai; yeh bolo.
3. **Baseline ka naam lo:** "Random ya sirf-momentum rule **X percent** deta hai; hum **Y points** se behtar hain."
4. **Kamzor jagahen dikhao:** **precision aur recall** (jo system sirf saaf-saaf alerts uthaye woh "accurate" ho kar bhi bekaar ho sakta hai), **drawdowns**, aur **alag market conditions**.
5. **Back-tests dhyan se use karo:** **out-of-sample** data use karo, **look-ahead** (future ki jaankari use karna) nahi, aur test set par tuning nahi.
6. **Vinamra raho:** "Yeh **decision aid** hai, guarantee nahi. Hum trading firm nahi kyunki **advice aur execution ke risks aur regulation alag hain**, aur hamari value **research time bachana aur wajahen dena** hai."

**Rule:** regulated ya financial product mein **bina naape hue number ko feature ki tarah kabhi pesh mat karo**. Interviewers us number se tumhari soch test karte hain.

---

## Part 3: "Tumhare competitors kaun hain? Tum product manager ho ya engineer?"

### Yeh asal mein kya poochta hai

"Kya tum **us market ko jaante ho** jisme bana rahe ho, aur **apne role ko kaise describe** karte ho?"

### Kya hua

Candidate US market mein direct competitors ka naam nahi le paya (usne bade banks ke in-house tools ka zikr kiya aur kaha space crowded hai). Interviewer ne **competitor analysis** ke baare mein poocha, phir poocha: "**tum product manager ho ya engineer?**" Jawab "**dono**" ne product management kya hai is par sawalon ki line khol di. Co-founder ne kaha ki unka apna approach hai **sabse meaningful problem dhoondho jo sabse turant solve ho sake**, **market ki sabse achhi companies** se seekho, dekho **users sabse zyada kis se khush hain** aur **unme kya kami hai**, aur phir banao. Usne call ko narmi se khatam kiya.

### Ek strong answer: competitors

Kisi bhi product call se pehle **ek-page ka map** taiyaar karo:

| Sawal | Example jawab ka shape |
|---|---|
| Is job ko aur kaun solve karta hai? | 3 direct tools, 2 substitutes (spreadsheets, manual research), 1 "kuch nahi karna" |
| Users ko unme kya pasand hai? | "Tez charts, broad coverage" |
| Woh kahan kamzor hain? | "Wajah nahi, personal weighting nahi, mehnge" |
| Hamari edge kya hai? | "Citations ke saath wajahen, adjustable weights, daily brief" |
| Hamara risk kya hai? | "Bade players copy kar sakte hain; data cost" |

Agar sach mein competitors nahi jaante, to **yeh bolo aur method dikhao**: "Main **tools list karunga jo mere users pehle se use karte hain**, **unke reviews padhunga**, aur **paanch users se baat karunga** ki woh kis cheez ke liye switch karenge." Yeh jawab product mind dikhata hai. "Hamara koi competitor nahi" ya "hum khud apne competitor hain" **mat** bolo.

### Ek strong answer: "PM ya engineer?"

**Apna role waisa hi batao jaisa tha.** Example: "Main ek **engineer hoon jisne product decisions own kiye** ek chhoti team mein: maine **client calls** chalayi, **specs** likhe, founders ke saath roadmap **prioritize** kiya, aur **ship** kiya. Maine **formal product manager title nahi** rakha. Is role ke liye **builder** hissa meri taakat hai aur main **discovery ki aadat** (user interviews, competitor teardown) **actively bana raha hoon**." Yeh **honest aur strong** hai. Ulta (aisa title ya saal claim karna jo tumhare jawab support nahi kar sakte) product co-founder **kuch minute mein pakad leta hai** aur **gap se zyada nuksan karta hai**.

---

## Part 4: Job description ne kya bataya (aur kaise use karein)

Posting **saaf** thi: usne ek **builder** describe kiya, ek **opinionated insaan jiska high taste ho**, jo **customers se baat karega, support conversations padhega, competitors study karega, feedback loops banayega**, aur **anti-profiles** bhi likhe. Saaf posting **free interview guide** hai:

1. **Har line ko ek sawal banao** jo poochha ja sakta hai ("discovery kaise chalate ho?").
2. **Har ek ko ek metric wali ek story se match karo.**
3. **Call se pehle ki shaam product use karo** (yahan, ek product jo ek din pehle launch hua) aur **teen observations aur ek suggestion likho**.
4. **Company ka work style dekho** (in person, lambe ghante, weekends) aur unka time lagane se pehle **honestly tay karo** ki tumhe suit karta hai ya nahi.

---

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| Problem ki jagah company describe ki | Fill-in-the-blanks frame use karo |
| "95 percent accuracy" undefined | Outcome, window, baseline, sample size aur limits define karo |
| Koi competitor nahi bataya | Har call se pehle ek-page market map |
| PM ya engineer ke liye "dono" | Apna asli role aur gap, plan ke saath batao |
| JD call se thodi der pehle padhi | Ek din pehle padho; lines ko stories se map karo |
| Chhoti call, recovery nahi | Closing sawal poochho: "Ek strong candidate aapko kya dikhata?" |

## Common mistakes

- Problem ki jagah company se shuru karna.
- Bina definition ke accuracy quote karna.
- Aisa title ya saal claim karna jo detail mein support nahi kar sakte.
- "Koi competitor nahi" bolna.
- Call se pehle product use na karna.
- Challenge hone par sawal poochhne ki jagah bachav karna.

## Practice questions (jawab dhako, zor se bolo)

1. Fill-in-the-blanks frame mein ek problem story batao.
2. Tumhare product mein "95 percent" ka exactly kya matlab hai?
3. Tum trading company kyun nahi ho?
4. Teen competitors ke naam lo aur har ek ki ek cheez jo users ko pasand hai.
5. Users ko kya kami lagti hai jo tum de sakte ho?
6. Tum product manager ho ya engineer? Do honest sentences mein jawab do.
7. Ek hafte mein paanch users ke saath discovery kaise chalaoge?
8. Feature ship karne ke baad kya naapte ho?
9. "Mujhe problem samajh nahi aayi" ka kya jawab doge?
10. End mein co-founder se kya poochhoge?
