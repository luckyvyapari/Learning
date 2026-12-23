# Voice for Indian languages

Study notes. Nothing here was built or run.

```text
speech -> detect language -> speech to text (ASR) -> LLM or rules -> text to speech (TTS) -> speech
```

| Part | Open choices | Note |
|---|---|---|
| ASR | AI4Bharat IndicConformer (Indian languages), Whisper large-v3 | Test on your own callers |
| TTS | AI4Bharat Indic Parler-TTS | Check the licence on the model card |
| Translation | AI4Bharat IndicTrans2 | If the LLM works better in English |
| Services | Bhashini (government), Sarvam, cloud providers | Data leaves your system |

## Hard parts

- Mixed language (Hindi and English in one sentence)
- Accents, noise, 8 kHz phone audio
- Names, numbers, GSTINs and amounts spoken aloud
- Delay: stream audio; do not wait for the full answer
- The user interrupts while the system speaks
- Consent and storage of recordings

## Questions

**Basic:** *ASR and TTS?* Speech to text; text to speech.

**Moderate:** *Metric?* Word error rate = (substitutions + deletions + insertions) / reference words. Also check numbers and names separately.

**Advanced:** *Make a voice agent feel quick?* Voice activity detection, streaming ASR, stream LLM tokens to TTS by sentence, cache common phrases.

**Advanced:** *An amount was heard wrong?* Read it back and ask the user to confirm before acting.
