# Take-Home Walkthrough (Hinglish): AI-Built Portfolio Allocation App: Quick Guide

Interview date: 2026-09-25. Tez revision. Poori explanation: [hinglish long](../long/2026-09-25-take-home-walkthrough-portfolio-allocation-hinglish-long.md) | English: [quick](../../2026-09-25-take-home-walkthrough-portfolio-allocation/quick/2026-09-25-take-home-walkthrough-portfolio-allocation-quick.md)

Tags: product-management, ai-llm-agents, python

## Main question
Jo wealth-management app tumne (zyadatar AI se) banayi use samjhao, trace karo funds kaise chune jaate hain, live debug karo, aur batao AI-likhe code par control kaise rakhte ho.

**Ek line mein jawab:** ek **deterministic rules pipeline** (answers, band, groups, sleeves, constraints, rank, pick, chhote hatao, redistribute, versioned report) jisme **LLM sirf ek step kam risk tak limited**, aur main **decisions ka bachav karta hoon, lines ka nahi**.

## Pipeline jo bolni hai
Questionnaire, **risk band** (rules, AI nahi), LLM free text padhta hai (**sirf ek step neeche**), groups, **sleeves**, constraints, candidates filter, **score aur rank** (cost, size, fit, volatility), top N chuno, **min position 2 percent**, redistribute, **immutable versioned report**.

## Cross questions, point to point

| # | Sawal | Chhota jawab |
|---|---|---|
| 1 | Deterministic kyun? | Paise ki salah repeatable aur auditable honi chahiye. LLM sirf soft input ke liye, hard guardrail ke saath |
| 2 | ETF? | Exchange par trade hone wala basket, aam taur par **passive**, index follow karta hai, fees lagbhag 0.1 percent. Mutual fund: active manager, zyada fees, daily price |
| 3 | Index vs exchange? | Exchange = bazaar. Index = rule se stocks ki list, third party ki banayi. ETF index track karta hai |
| 4 | 58 percent kaise bharoge? | Sleeve targets, sleeve aur constraints se filter, **weighted ranks se score**, sort, top N chuno, min/max size, chhote hatao, **redistribute**, sum check |
| 5 | Weights theek, picks kharab: debug? | Ek test input fix karo. **Stages bisect karo**. Candidates aur scores log karo. Sort direction aur nulls check. Teen haath se calculate. Failing test likho. Sahi layer par fix |
| 6 | AI ne banaya. Kiska bachav? | **Choices, design, algorithms**, lines nahi. Pehle plan, chhote slices, design notes, user stories, tests |
| 7 | Teams AI aur haath ka code kaise balance karti hain? | Lagbhag haath ka code nahi. Time **planning aur verification** par. Ask mode, plan mode, plan review, build, test. Author accountable |

## Interview mein kya galat gaya
- 30 minute instrument selection trace nahi kar paya.
- Index aur exchange confuse kiye, ETF ke andar kya hai pakka nahi.
- Logging shuru karne ke liye teen hints chahiye the.
- "AI ne ek shot mein banaya" der se maana.

## 10 second mein words
- **Sleeve:** asset group ka sub-bucket jiska target weight hota hai.
- **Guardrail:** model kya kar sakta hai uski hard limit.
- **Tolerance:** target se allowed gap.
- **Redistribute:** hataye hue position ka weight doosron ko dena.
- **Immutable report:** ek baar save, kabhi edit nahi.
- **Bisect:** beech ka stage check karke dhoondhna output kahan galat hota hai.

## Zor se bolne ke rules
1. Kisi review se pehle app logs ke saath chalao.
2. Asli numbers ke saath ek-page flow rakho.
3. Das domain words seekho.
4. Atak gaye? "Mujhe ek minute dijiye padhne ke liye", phir log karo aur chalao.
5. Batao AI ne kya banaya aur tumhara kya hai.
6. Decisions ka bachav, code lines ka nahi.

## Mistakes jo avoid karni hain
- Jo trace nahi kar sakte use submit karna.
- Ek bada prompt, ek badi file.
- LLM ko risk badhane dena.
- Score mein galat sort direction.
- Core rules par tests nahi.
- Padhne ki jagah zor se andaza lagana.


## Candidate ne kya kaha (call se) aur farq
| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| 1. Deterministic kyun? | Questionnaire -> deterministic band -> 1-step LLM guardrail -> versioned report flow sahi bataya | Auditable aur repeatable financial advice ka point aur crisp bolo |
| 2. ETF? | "Stocks ka group, SIPs/mutual funds jaisa" bola; andar kya hai pakka nahi tha | Passive index-tracking basket, kam fees (~0.1%) vs active mutual fund saaf jaano |
| 3. Index vs exchange? | Index aur exchange ko confuse kiya (interviewer ne live sikhaya) | Exchange = bazaar, Index = rule-based stocks list; domain ke 10 core words pehle padho |
| 4. 58 percent kaise bharoge? | ~30 min tak instrument selection aur scoring formula live trace nahi kar paya | Review se pehle app debugger ke saath chalakar stage-by-stage numbers likh lo |
| 5. Weights theek, picks kharab: debug? | Logs, debugger aur rank map tests dekhne shuru kiye (3 hints ke baad) | Fixed input fixture se stages bisect karna aur 3 items ka hand math compare karna bolo |
| 6. AI ne banaya. Kiska bachav? | PRD, sub-tasks aur step-by-step planning batayi, par khud is assignment mein trace nahi kiya tha | Choices, design aur algorithms ka bachav karo — lines ka nahi |
| 7. Teams AI aur haath ka code kaise balance karti hain? | Candidate ne khud poochha; team ne ask->plan->review->user-story test flow bataya | Author accountable rehta hai; har critical flow khud trace karke hi submit karo |
