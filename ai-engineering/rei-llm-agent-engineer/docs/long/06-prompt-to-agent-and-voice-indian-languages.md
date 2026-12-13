# 06. Prompt-to-Agent & Indian-Language Voice (Long)

## Prompt-to-Agent Builders
Instead of hardcoding every single workflow, enterprise platforms let power users/PMs describe an agent's goal, allowed tools, and output schema—generating a **validated, declarative agent config** (system prompt + typed tool whitelist + guardrail rules + step/cost limits).
- **Safety rule:** A prompt-to-agent builder must never grant arbitrary shell/DB access; it binds only pre-approved, least-privilege tools.

## Voice Models for Indian Languages
Enterprise frontline and finance users often prefer speaking in **Hindi, Hinglish, Marathi, Tamil, or Bengali** rather than typing English queries.
- **Pipeline:** Audio -> **ASR** (Speech-to-Text tuned for Indian accents/code-switching, e.g., Whisper/IndicASR) -> **Agent/LLM** (tool calling + RAG) -> **TTS** (Text-to-Speech in the user's language).
- **Latency focus:** Stream audio chunks and LLM tokens so time-to-first-audio stays under ~1 second.

## Real-World Use Case
A finance manager asks a voice assistant in Hindi/Hinglish for today's pending vendor exceptions; ASR transcribes it, the agent queries Postgres via a read-only tool, and TTS reads back the summary.
