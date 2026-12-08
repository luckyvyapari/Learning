# Software Engineer: Saas / Fintech interview (2026-09-08)

> Quick revision. Full version: [2026-09-08-software-engineer-saas-fintech-DdBt0Iqk7z1-long](../long/2026-09-08-software-engineer-saas-fintech-DdBt0Iqk7z1-long.md)

**Main question:** How would you design a scalable API for dynamic, multi-factor pricing?

1. **Building an API that handles demand-based pricing (e.g., price increases as seats sell out).**: Use a dedicated Pricing Engine service layer for complex, multi-factor calculations.
2. **How do we architecturally approach implementing dynamic pricing?**: Orchestrate data gathering across multiple services before calculating the final price.
3. **What are the best practices for handling missing or invalid IDs (like Event ID or Section ID)?**: Validate mandatory fields at the controller (400); validate resource existence at the service layer (404).
4. **How should we handle complex event scheduling and pre-processing?**: Use middleware/hooks for mandatory setup and validation before core business logic executes.
5. **What security measures must be implemented?**: Implement AuthN/AuthZ via middleware before executing any critical endpoint logic.
6. **How should we handle data validation for quantities and capacity?**: Enforce min(1) on quantity; validate requested quantity <= available capacity.
7. **What is the plan for integrating advanced workflows (AI/Automation)?**: Move from scheduled tasks to durable workflow engines for complex, multi-step process management.
