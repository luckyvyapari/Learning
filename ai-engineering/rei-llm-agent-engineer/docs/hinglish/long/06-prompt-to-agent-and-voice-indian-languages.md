# 06. Prompt-to-Agent & Indian-Language Voice (Hinglish Long)

## Prompt-to-Agent Builders
Har workflow ko hardcode karne ke bajaye, enterprise platforms power users/PMs ko allow karte hain ki woh plain language mein agent ka goal, allowed tools, aur output schema batayein — aur system ek **validated agent config** (system prompt + whitelisted tools + guardrails + step/cost limits) generate karta hai.
- **Safety rule:** Prompt-to-agent builder ko kabhi unlimited shell/DB access nahi dena chahiye; sirf pre-approved, least-privilege tools hi bind hon.

## Indian Languages ke Liye Voice Models
Enterprise frontline aur finance users English type karne ke bajaye **Hindi, Hinglish, Marathi, Tamil, ya Bengali** mein bolna pasand karte hain.
- **Pipeline:** Audio -> **ASR** (Indian accents aur code-switching samajhne wala Speech-to-Text, e.g., Whisper/IndicASR) -> **Agent/LLM** (tool calling + RAG) -> **TTS** (user ki language mein Text-to-Speech).
- **Latency focus:** Audio chunks aur LLM tokens stream karo taaki pehli aawaz ~1 second ke andar aaye.

## Real-World Use Case
Ek finance manager Hindi/Hinglish mein voice assistant se aaj ke pending vendor exceptions poochta hai; ASR transcribe karta hai, agent read-only tool se Postgres query karta hai, aur TTS summary sunata hai.
