# Quantitative Developer: Fintech, Investment Management interview (2026-09-25)

> Auto-generated study guide. Quick version: [2026-09-25-quantitative-developer-fintech-investment-management-DdtDT6Tk9c3-quick](../quick/2026-09-25-quantitative-developer-fintech-investment-management-DdtDT6Tk9c3-quick.md)

## Main Question

How do you design and build a system that automatically creates investment portfolios?

## Cross Questions

### 1. Explain the entire system architecture.

**In easy words:** Be able to walk someone through every step of how the portfolio is built, from start to finish, assuming they know nothing about finance or coding.

**Technical answer:** The process begins by taking user inputs (e.g., risk tolerance). This data maps to determine high-level asset class weights (the 'sleeves'). Next, an optimization engine runs to select specific instruments within each sleeve that meet the target weight while satisfying all predefined constraints (like sector caps or liquidity minimums). Finally, a reporting layer aggregates these selections into a compliant and optimized portfolio.

### 2. What is an Exchange-Traded Fund (ETF) and how does it work?

**In easy words:** An ETF is a basket of different investments that allows people to buy many assets at once, like buying a single stock but getting exposure to many things.

**Technical answer:** An ETF is a security designed to track the performance of an underlying index or asset class. It pools capital from multiple investors to purchase a diversified mix of securities (stocks, bonds, commodities). Unlike actively managed mutual funds, ETFs are typically passively managed, meaning their goal is simply to replicate the movement of a specific market index.

### 3. How do you select instruments to fill a required asset weight?

**In easy words:** If the system needs 58% in US equity, how does it choose specific stocks or funds from thousands available to hit that exact percentage while following all rules?

**Technical answer:** This is solved using constrained optimization techniques (e.g., Quadratic Programming). The system takes the target weight (the 'sleeve allocation') as input and selects a subset of eligible instruments from the universe. The goal is to find the optimal combination of weights for these selected instruments that meets the required percentage while minimizing risk or tracking error, all within predefined constraints.

### 4. How are candidate instruments filtered and ranked?

**In easy words:** Before picking the best investments, how does the system narrow down the list of thousands of options to only those that are suitable for the current portfolio mix?

**Technical answer:** The process involves multiple filtering stages. First, **Eligibility** filters ensure the instrument belongs to the correct asset class. Second, **Constraint Checks** eliminate instruments that violate rules (e.g., minimum liquidity). Finally, a scoring mechanism ranks the remaining candidates based on weighted metrics like risk-adjusted return, cost efficiency, and correlation with other assets.

### 5. How do you handle missing data or empty lists?

**In easy words:** If the system runs into a situation where it has no data (e.g., no instruments meet all criteria), what is your fallback plan to keep the process running?

**Technical answer:** A robust solution requires systematic error handling and fallback logic. This includes checking for null or empty input parameters, implementing default values based on historical averages, or adjusting the weighting scheme dynamically (e.g., reducing the target weight for that sleeve) rather than failing entirely.

### 6. How do you debug a system that is giving incorrect results?

**In easy words:** If the code or the output seems wrong, how do you figure out if the mistake is in the math, the data, or the code itself?

**Technical answer:** Debugging requires moving beyond simple logging. First, validate the **business logic** (e.g., checking if the formula correctly incorporates a 'quality' factor). Second, trace variable values step-by-step to pinpoint where the data flow breaks. Third, review external dependencies or API calls that might be failing silently.

### 7. How do you approach complex technical problems in a large codebase?

**In easy words:** When faced with a huge, complicated system, how do you start working on a new feature or fix a bug without getting overwhelmed?

**Technical answer:** I adopt a modular approach by breaking the problem down into smaller, manageable components. This allows for deep conceptual understanding of each module's function and dependencies before attempting integration. Maintaining a clear architectural map is crucial.

### 8. How do you balance using AI tools with maintaining control over the core logic?

**In easy words:** If AI writes most of the code, how do you ensure that the critical, unique business rules are still correct and fully understood by a human?

**Technical answer:** The ideal workflow is to use generative AI for scaffolding or boilerplate code generation. However, all core business logic, deterministic calculations (like risk scoring), and recommendation engines must be manually implemented or heavily overseen. This ensures full understanding of the underlying mathematical mechanisms.

### 9. What is the role of quantitative models in portfolio construction?

**In easy words:** How does the system mathematically decide what mix of assets a user should own based on their goals and risk level?

**Technical answer:** The process involves mapping user inputs (risk tolerance, time horizon) to specific constraints. Quantitative models, such as Modern Portfolio Theory (MPT), are used to determine optimal weights by optimizing for the maximum expected return given an acceptable level of risk, often utilizing covariance matrices.

