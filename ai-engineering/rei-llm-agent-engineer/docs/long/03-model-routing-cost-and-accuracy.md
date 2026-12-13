# 03. Model Routing: Cost vs Accuracy (Long)

## Why One Model Is Wasteful
Sending simple classification, formatting, or extraction tasks to a massive frontier/70B model wastes money and adds latency. Sending complex multi-hop reasoning to a tiny 8B model hurts accuracy.

## How Model Routing Works
1. **Rule / Complexity Router:** Inspect input length, task type, or metadata (e.g., standard single-page invoice -> `8B` model; multi-page ambiguous contract -> `70B` / frontier model).
2. **Semantic / Classifier Router:** A lightweight classifier or embedding similarity check predicts task difficulty in <10 ms and picks the cheapest model that meets the accuracy SLA.
3. **Cascading Fallback:** Try the small/fast model first; if Pydantic validation or confidence fails, automatically escalate to the larger model.

## Real-World Use Case
An enterprise support & tax platform routes 80% of routine queries to a low-cost 8B model and escalates only the complex 20% to a 70B model—cutting inference spend by 60%+ with no drop in accuracy.
