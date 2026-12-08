# Software Engineer: Saas / Fintech interview (2026-09-08)

> Auto-generated study guide. Quick version: [2026-09-08-software-engineer-saas-fintech-DdBt0Iqk7z1-quick](../quick/2026-09-08-software-engineer-saas-fintech-DdBt0Iqk7z1-quick.md)

## Main Question

How would you design a scalable API for dynamic, multi-factor pricing?

## Cross Questions

### 1. Building an API that handles demand-based pricing (e.g., price increases as seats sell out).

**In easy words:** The system needs to calculate the final cost of a ticket based on multiple changing factors, not just a fixed rate.

**Technical answer:** The design requires implementing a dedicated Pricing Engine service layer that acts as an orchestrator. This engine must accept inputs like `sectionId`, `quantity`, and `eventId`. The core logic will apply a weighted formula incorporating three variables: 1) **Demand:** Calculated based on real-time inventory (sold vs. available seats). 2) **Urgency:** A time decay function that increases the price as the event date approaches. 3) **Bulk Discount:** A tiered discount structure applied when `quantity` exceeds a threshold. The API endpoint should call this service to return the final calculated price.

### 2. How do we architecturally approach implementing dynamic pricing?

**In easy words:** You need a clear plan showing how different parts of the system (database, services) will talk to each other to calculate the price.

**Technical answer:** The architecture should centralize logic within an orchestrating service that coordinates data gathering. This service must first call external APIs or microservices to gather necessary inputs (e.g., inventory counts from a separate Inventory Service). It then passes these raw data points into the existing Pricing Service, which acts as the single source of truth for pricing rules. The new function's role is to manage this flow and calculate the final price before returning it.

### 3. What are the best practices for handling missing or invalid IDs (like Event ID or Section ID)?

**In easy words:** The system must check if required identifiers exist and return a specific error code if they don't.

**Technical answer:** Validation should occur at multiple layers: 1) **Controller Layer:** Validate that the parameters are present (mandatory fields). If missing, return a `400 Bad Request`. 2) **Service/Middleware Layer:** Validate that the resource associated with the ID actually exists in the database. If not found, return a `404 Not Found` status code. Using custom exception handling (e.g., an AppError subclass) ensures consistent error response formatting for the client.

### 4. How should we handle complex event scheduling and pre-processing?

**In easy words:** Before running any main business logic, a specific setup or validation step must run first.

**Technical answer:** This requires implementing middleware or a 'before' hook within the API route definition. This pattern ensures that before the controller attempts to retrieve or modify an event based on its ID, a mandatory pre-processing step runs. This could involve setting up transaction boundaries, validating user permissions, or fetching necessary related data (like calculating current inventory) to ensure the subsequent business logic has all required context.

### 5. What security measures must be implemented?

**In easy words:** The system needs protection layers to ensure only authorized users can access or modify data.

**Technical answer:** Robust authentication (verifying who the user is) and authorization (verifying what the user is allowed to do) checks are mandatory. These should be implemented using a dedicated middleware layer that executes *before* any pricing or business logic runs. This prevents unauthorized access attempts from reaching the core service endpoints.

### 6. How should we handle data validation for quantities and capacity?

**In easy words:** The system must prevent impossible transactions, such as buying negative tickets or more than are available.

**Technical answer:** Validation checks must be enforced at the service layer. Specifically: 1) **Minimum Value:** Enforce a minimum quantity of 1 for any purchase attempt. 2) **Capacity Check:** Compare the requested `Quantity` against the real-time `Available Capacity`. If the request exceeds capacity, the system must throw a structured error detailing the mismatch and preventing the transaction.

### 7. What is the plan for integrating advanced workflows (AI/Automation)?

**In easy words:** The company is moving from simple, scheduled tasks to complex, automated processes that handle varied requirements.

**Technical answer:** The transition involves adopting durable workflow technologies like Temporal or Kafka. Instead of relying on basic cron jobs, the system will utilize agentic workflows. These advanced systems can manage state across multiple services and execute customized business logic (e.g., downloading documents, processing data) in a resilient, fault-tolerant manner, significantly increasing automation capability.

