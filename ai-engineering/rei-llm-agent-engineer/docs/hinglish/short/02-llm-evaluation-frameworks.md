# 02. LLM Evaluation Frameworks (Hinglish Short)

- **Goal:** Manual spot-checks ki jagah har release pe LLM/agent quality objectively measure karna.
- **Kaise:** Ek **golden dataset** banao aur CI mein deterministic checks (Pydantic, exact IDs/numbers) + **Ragas / DeepEval / MLflow** metrics chalao.
- **Real-world use case:** Prompt ya model change karne ke baad check karna ki invoice extraction accuracy giri toh nahi.
