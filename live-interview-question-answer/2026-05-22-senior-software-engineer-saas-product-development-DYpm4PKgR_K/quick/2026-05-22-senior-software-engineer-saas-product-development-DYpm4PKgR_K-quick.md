# Senior Software Engineer: Saas/Product Development interview (2026-05-22)

> Quick revision. Full version: [2026-05-22-senior-software-engineer-saas-product-development-DYpm4PKgR_K-long](../long/2026-05-22-senior-software-engineer-saas-product-development-DYpm4PKgR_K-long.md)

**Main question:** How do you approach building and maintaining a complex, scalable product?

1. **In a complex codebase, how would you approach understanding the existing system and creating a development plan?**: Understand -> Design (High Level) -> Plan (Granular Tasks)
2. **How should we build a feature flag system for a multi-tenant B2B SaaS platform?**: API Management + Tenant Context Check
3. **What are some of the challenges related to code quality, maintainability, and documentation?**: Technical Debt, Consistency, Test Coverage
4. **How can we address issues like poor code review or lack of automated quality control?**: CI/CD Tools (SonarQube) + Automated Checks
5. **What is the biggest challenge the team is facing right now?**: Bottlenecks: Planning (Upstream) & Review (Downstream)
6. **What are your thoughts or experience with Test-Driven Development (TDD)?**: Test First -> Write Code (Minimum) -> Refactor
7. **If requirements change (e.g., updating plans/sub-issues), does that invalidate premature test cases?**: Change in Scope = Update/Invalidate Tests
8. **In this scenario, would it be better to write more high-level test cases? (User perspective)**: Prioritize E2E/User Story Tests First
9. **We want to perform TDD for the front end. Assuming the back end is already developed, please re-prepare a plan.**: Primitives -> Complex Components -> Data Integration
10. **When reviewing the front end, were you satisfied with how it addresses common components and reusable building blocks?**: Primitives < Containers < Custom Components
11. **Regarding the UI design, do we need to build it exactly like how it is looking in the reference HTML UI, or can we simply avoid that strict fidelity?**: Functional Equivalence > Pixel Perfection
12. **Will test cases be created as part of these plans and development cycle?**: Define Tests Upfront (Front & Back)
13. **What is the best approach for someone preparing to write code during a technical interview?**: Build Projects + Explain Reasoning ('Why')
