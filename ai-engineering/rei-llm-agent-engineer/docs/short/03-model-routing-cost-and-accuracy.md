# 03. Model Routing: Cost vs Accuracy (Short)

- **Goal:** Cut AI cost and latency without sacrificing accuracy by matching task difficulty to model size.
- **How:** Route simple tasks to small/fast models (`8B`), complex reasoning to large models (`70B+`), and use cascading fallbacks when validation fails.
- **Real-world use case:** Routing 80% of routine invoice/classification calls to a small model and escalating only edge cases to a larger model.
