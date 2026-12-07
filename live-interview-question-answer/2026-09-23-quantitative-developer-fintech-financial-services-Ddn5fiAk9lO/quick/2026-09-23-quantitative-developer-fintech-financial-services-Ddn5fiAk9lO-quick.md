# Quantitative Developer: Fintech, Financial Services interview (2026-09-23)

> Quick revision. Full version: [2026-09-23-quantitative-developer-fintech-financial-services-Ddn5fiAk9lO-long](../long/2026-09-23-quantitative-developer-fintech-financial-services-Ddn5fiAk9lO-long.md)

**Main question:** How do you build a system that recommends investments based on a client's profile and market data?

1. **What methodology should be used to determine asset allocation weights?**: Use weighted scoring models and optimization engines for weight determination.
2. **How should the system select specific instruments once asset class weights are set?**: Use factor analysis or quantitative screening to select instruments within allocated classes.
3. **How should the system handle free text input from a client?**: Use NLU for intent extraction, followed by deterministic filtering.
4. **What is the best way to use Large Language Models (LLMs) in this system?**: Use LLMs for summarization/interface; use rules engines for core logic.
5. **How do you ensure the system works if key data sources fail?**: Implement data snapshotting and multiple fallback API connections.
6. **What are the main bottlenecks when scaling to thousands of users?**: Cache aggressively and pre-populate core data to handle concurrency.
7. **What is the best backend language choice for high concurrency?**: Use non-blocking/asynchronous languages (e.g., Node.js, Go).
8. **How do you determine a client's target asset mix?**: Use risk tolerance and time horizon in a weighted optimization model.
9. **How is the system designed to handle multiple constraints?**: Use constraint satisfaction algorithms for multi-rule enforcement.
