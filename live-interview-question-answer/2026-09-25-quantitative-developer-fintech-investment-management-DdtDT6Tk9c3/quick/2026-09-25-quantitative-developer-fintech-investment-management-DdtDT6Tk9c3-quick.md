# Quantitative Developer: Fintech, Investment Management interview (2026-09-25)

> Quick revision. Full version: [2026-09-25-quantitative-developer-fintech-investment-management-DdtDT6Tk9c3-long](../long/2026-09-25-quantitative-developer-fintech-investment-management-DdtDT6Tk9c3-long.md)

**Main question:** How do you design and build a system that automatically creates investment portfolios?

1. **Explain the entire system architecture.**: Understand the end-to-end flow: Input -> Weighting -> Optimization -> Output.
2. **What is an Exchange-Traded Fund (ETF) and how does it work?**: ETFs track indices; they provide instant diversification.
3. **How do you select instruments to fill a required asset weight?**: Use optimization solvers to meet target weights under strict constraints.
4. **How are candidate instruments filtered and ranked?**: Filter by eligibility/constraints, then rank using multiple quantitative scores.
5. **How do you handle missing data or empty lists?**: Implement fallback logic and check all inputs for null/empty states.
6. **How do you debug a system that is giving incorrect results?**: Validate business logic first; then use deep tracing for code errors.
7. **How do you approach complex technical problems in a large codebase?**: Use a modular approach: break big problems into small, testable chunks.
8. **How do you balance using AI tools with maintaining control over the core logic?**: Use AI for structure; manually implement and verify all critical business logic.
9. **What is the role of quantitative models in portfolio construction?**: Use MPT and quantitative modeling to optimize returns vs. risk.
