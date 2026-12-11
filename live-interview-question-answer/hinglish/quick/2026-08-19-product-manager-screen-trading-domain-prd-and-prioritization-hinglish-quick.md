# Product Manager Screen (Hinglish): Trading Domain, PRDs, Prioritization aur AI Output Quality: Quick Guide

Interview date: 2026-08-19. Tez revision. Poori explanation: [hinglish long](../long/2026-08-19-product-manager-screen-trading-domain-prd-and-prioritization-hinglish-long.md) | English: [quick](../../2026-08-19-product-manager-screen-trading-domain-prd-and-prioritization/quick/2026-08-19-product-manager-screen-trading-domain-prd-and-prioritization-quick.md)

Tags: product-management, behavioral-hr

## Main question
Head of product pehle **trading basics** test karta hai, phir **process, PRDs, prioritization aur AI quality**. Call se pehle company ka product jaano.

**Ek line mein jawab:** **domain basics seekho, decisions aur outcomes se shuru karo, non-goals aur metrics ke saath PRDs likho, jahan trust daav par ho wahan features se pehle reliability, aur AI ko test set, citations aur monitoring se evaluate karo.**

## Domain chhote mein
- **Market order:** abhi, best price, price uncertain. **Limit order:** tumhara price ya behtar, fill na bhi ho.
- **Level 1:** best bid aur ask, last price. **Level 2:** order book depth. **Tick:** har trade ya quote.
- Candles (OHLC) ticks se bante hain.

## Cross questions, point to point

| # | Sawal | Chhota jawab |
|---|---|---|
| 1 | Apne baare mein batao | Pehle product manager. Decisions, numbers, ek result |
| 2 | Kya trades execute karta hai? | Nahi. Kyun nahi: regulation, brokers, risk, support |
| 3 | Limit vs market order? | Price certainty vs execution certainty |
| 4 | Level 1 vs 2 vs tick? | Quotes, depth, har event. Cost aur volume badhte hain |
| 5 | Bade feature ka process? | Discover, prioritize, PRD, phased plan, engineers ke saath build, measure |
| 6 | Achha PRD? | Problem, goals, non-goals, requirements, metrics, risks. Implementation nahi |
| 7 | Mushkil prioritization? | Galat alerts clients ko mehnge. Features se pehle bugs. Lagbhag 40 percent feature kaam |
| 8 | AI output kaise check? | Apne data mein grounded, citations, evaluation set, thresholds, monitoring, rollback |
| 9 | Apne kaam mein AI? | Spec-driven tasks, PRD drafts, interview synthesis, tracker upkeep. Human decide karta hai |
| 10 | Yeh role kyun? | Actions aur data integrity, integrations aur quality monitoring se jora |

## Kya galat gaya
- "Full stack" se shuru kiya.
- Company ki research nahi ki.
- Dono domain sawalon par "pakka nahi".
- AI evaluation citations par ruk gaya.

## 10 second mein words
- **Slippage:** market order fill hone se pehle price hil jaata hai.
- **Order book:** intezaar karte buy aur sell orders.
- **PRD:** requirements document.
- **RICE:** reach, impact, confidence, effort.
- **Guardrail metric:** jo number bachate ho.

## Zor se bolne ke rules
1. Call se pehle product use karo.
2. Learning plan ke saath "pakka nahi" bolo.
3. Har PRD mein non-goals.
4. Trust-critical product: pehle bugs.
5. Har AI release se pehle test set.
6. Pehle product, phir code.

## Mistakes jo avoid karni hain
- Domain terms ka andaza.
- Product research nahi.
- Metrics ke bina PRD.
- AI quality "sahi dikhta hai".
- Product role ke liye engineer framing.


## Candidate ne kya kaha (call se) aur farq
| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| 1. Apne baare mein batao | Full-stack engineer se PM transition, sprint setup, AI agents/MCP aur coding batayi | Coding par kam aur product decisions + business outcomes par zyada focus karo |
| 2. Kya trades execute karta hai? | Saaf kaha trading execution nahi hai, compliance/broker load ki wajah se research only hai | Bilkul sahi; "kyun nahi banaya" batana strong product sense dikhata hai |
| 3. Limit vs market order? | Honest raha aur "pakka nahi" kaha (charts/orders domain mein kaam nahi kiya) | Trading PM ke liye market (speed) vs limit (price certainty) basics seekho |
| 4. Level 1 vs 2 vs tick? | "Pakka nahi" kaha; generalized sentiment data mein kaam kiya bataya | Level 1 (BBO), Level 2 (depth), Tick (har event) aur 2-week learning plan bolo |
| 5. Bade feature ka process? | Founders ke saath plan, scoring, tickets, engineer ownership aur arch help bataya | Discovery (user research/data), non-goals aur post-release metrics iteration jodo |
| 6. Achha PRD? | Bola "kya banana hai aur kya chhodna hai"; maana formal PRDs kam likhe hain | Success metrics, acceptance criteria aur ek concrete PRD example taiyaar rakho |
| 7. Mushkil prioritization? | Galat alerts par revenue/trust risk dekhkar features se pehle bugs (~40% feature cap) | Concrete before/after metric aur kis cheez par "nahi" kaha yeh jodo |
| 8. AI output kaise check? | Stored data grounding aur direct source citations bataye | Pre-release labelled evaluation set, thresholds, monitoring aur rollback jodo |
| 9. Apne kaam mein AI? | Spec-driven ("grill me", "to issues"), PRD drafting aur research synthesis bataya | Concrete aur achha; bas kahan AI use nahi karte (final priorities) ek line jodo |
| 10. Yeh role kyun? | Speed aur exchange-integrated side seekhne ki chahat batayi (company research nahi ki thi) | Call se pehle 30 min product use karo aur integrations/quality monitoring se jodo |
