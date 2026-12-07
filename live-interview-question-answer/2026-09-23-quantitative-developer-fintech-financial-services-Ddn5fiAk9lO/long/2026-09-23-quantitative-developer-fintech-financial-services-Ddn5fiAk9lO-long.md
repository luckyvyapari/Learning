# Quantitative Developer: Fintech, Financial Services interview (2026-09-23)

> Auto-generated study guide. Quick version: [2026-09-23-quantitative-developer-fintech-financial-services-Ddn5fiAk9lO-quick](../quick/2026-09-23-quantitative-developer-fintech-financial-services-Ddn5fiAk9lO-quick.md)

## Main Question

How do you build a system that recommends investments based on a client's profile and market data?

## Cross Questions

### 1. What methodology should be used to determine asset allocation weights?

**In easy words:** This asks how the system decides what percentage of money should go into different types of assets (like stocks vs. bonds) based on rules.

**Technical answer:** The weight selection process must follow a multi-stage, structured logic flow. First, initial weights are assigned based on explicit business requirements or domain expertise. Second, these weights are validated against predefined system constraints and client risk profiles to ensure feasibility. Finally, the core engine uses an optimization algorithm (such as Mean-Variance Optimization or factor modeling) to normalize and adjust these weights, ensuring that the total allocation satisfies all hard constraints while maximizing performance relative to the target profile.

### 2. How should the system select specific instruments once asset class weights are set?

**In easy words:** After deciding on the percentage split (e.g., 60% stocks, 40% bonds), how do you pick the actual funds or stocks to buy?

**Technical answer:** The selection process requires a dedicated module that ranks available instruments based on multiple criteria relative to their target asset class weight. This ranking typically involves quantitative screening using factors like historical performance, volatility, correlation, and adherence to specific mandates (e.g., ESG scores). The system must use an 'eligible recommender' module to filter candidates first, ensuring they meet all hard constraints before scoring them for optimal inclusion.

### 3. How should the system handle free text input from a client?

**In easy words:** If a client types in complex rules (e.g., 'no tobacco stocks'), how does the system understand and enforce those constraints?

**Technical answer:** The design must involve a multi-stage pipeline that prioritizes deterministic filtering over generative text processing. 1. **Intent Extraction:** Use an NLU model to extract structured, actionable constraints (e.g., `Exclusion: Tobacco`, `Min_Exposure: Eco-friendly`). 2. **Filtering Layer:** Apply these extracted constraints against the instrument metadata using hardcoded rules and databases. 3. **Scoring/Ranking:** Only instruments that satisfy all mandatory filters are passed to the scoring engine for final recommendation.

### 4. What is the best way to use Large Language Models (LLMs) in this system?

**In easy words:** Should LLMs be used to generate recommendations or just to help refine them?

**Technical answer:** LLMs should function as a final layer of refinement, summarization, or natural language interface generation, rather than being the primary source of truth for financial data. Core calculations (weights, scores, constraints) must rely on deterministic, rule-based logic and structured databases. Using LLMs for core decision-making introduces unacceptable levels of hallucination risk in a regulated domain.

### 5. How do you ensure the system works if key data sources fail?

**In easy words:** If the main API or database connection goes down, how does the recommendation engine still function?

**Technical answer:** The architecture must implement multiple layers of fallback mechanisms. Primary reliance should be on a pre-populated, internal historical dataset (a 'data snapshot') that is regularly updated via scheduled jobs. If external APIs fail, the system should query alternative data sources or rely on user-defined inputs/default lists to reconstruct the instrument universe until connectivity is restored.

### 6. What are the main bottlenecks when scaling to thousands of users?

**In easy words:** If many people use the app at once, what part of the system is most likely to break first?

**Technical answer:** The primary bottlenecks will be external API rate limiting/latency and database connection pool exhaustion due to high volumes of concurrent read requests. Mitigation requires implementing robust caching layers (e.g., Redis) for frequently accessed data points and pre-populating key historical datasets into the internal database to reduce reliance on live, slow external calls.

### 7. What is the best backend language choice for high concurrency?

**In easy words:** When building a system that handles many simultaneous users making API calls, what programming language should be used?

**Technical answer:** For heavy I/O operations and high concurrency (like numerous external API calls or database interactions), asynchronous languages are preferred. Languages like Node.js, Go, or Python with async frameworks are generally superior to synchronous frameworks because they can manage thousands of concurrent connections without blocking the main thread while waiting for slow network responses.

### 8. How do you determine a client's target asset mix?

**In easy words:** What factors guide the system in deciding if a client should be more conservative or aggressive?

**Technical answer:** The allocation strategy must be explicitly tied to the client's risk tolerance, time horizon, and financial capacity. This is typically modeled using quantitative scoring that weighs these inputs against established industry benchmarks. The resulting weights are determined by an optimization engine which calculates the optimal percentage distribution across asset classes (e.g., fixed income vs. equity) to meet the required safety margin.

### 9. How is the system designed to handle multiple constraints?

**In easy words:** If a client has many rules (e.g., 'must be green' AND 'cannot have high volatility'), how are they all enforced?

**Technical answer:** The system must use a constraint satisfaction algorithm, such as linear programming or a rule-based engine. Constraints should be applied hierarchically: primary constraints define the initial boundaries (e.g., total allocation), and secondary rules refine these by filtering out non-compliant instruments based on metadata tags (e.g., ESG scores). The final selection must satisfy *all* hard constraints simultaneously.

