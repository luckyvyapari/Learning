# 02. LLM Evaluation Frameworks (Hinglish Long)

## Manual Check Kyun Fail Hota Hai
Haath se 5–10 examples check karna ("vibe check") tab fail ho jaata hai jab aap prompt badalte ho, naya model lagate ho, ya chunking update karte ho. Production agents ke liye har release pe **automated, repeatable evals** chahiye.

## Layered Evaluation Strategy
1. **Golden Dataset:** 50–200 real inputs ka curated set, jinke expected structured outputs, facts, ya tool calls pehle se verified hon.
2. **Deterministic Checks (Fast & Free):** Pydantic schema valid hai ya nahi, numbers/IDs/GSTINs exact match kar rahe hain ya nahi, regex format, aur latency/cost limits.
3. **LLM-as-a-Judge & Frameworks:**
   - **Ragas:** RAG metrics measure karta hai — *faithfulness* (context ke bahar hallucinate toh nahi kiya), *answer relevance*, aur *context precision/recall*.
   - **DeepEval / MLflow Evaluate:** CI/CD mein unit-test jaise assertions (`assert_test`) chalata hai taaki kharab prompt merge hi na ho.

## Real-World Use Case
70B model se saste aur fast 8B model pe shift hone se pehle, 150 purani invoices pe CI eval suite chala kar verify karna ki accuracy ≥ 95% bani rahe aur latency 60% kam ho jaaye.
