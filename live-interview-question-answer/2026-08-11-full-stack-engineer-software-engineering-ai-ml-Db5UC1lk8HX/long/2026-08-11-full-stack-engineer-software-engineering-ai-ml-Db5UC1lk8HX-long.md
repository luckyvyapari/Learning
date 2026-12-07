# Full Stack Engineer: Software Engineering, Ai/Ml interview (2026-08-11)

> Auto-generated study guide. Quick version: [2026-08-11-full-stack-engineer-software-engineering-ai-ml-Db5UC1lk8HX-quick](../quick/2026-08-11-full-stack-engineer-software-engineering-ai-ml-Db5UC1lk8HX-quick.md)

## Main Question

How do you design and scale robust, high-performance software systems?

## Cross Questions

### 1. Explain the Event Loop in Node.js.

**In easy words:** Since JavaScript is single-threaded, this mechanism allows it to handle many tasks (like network requests) without blocking the main process.

**Technical answer:** The event loop is a core mechanism that enables non-blocking I/O operations in a single-threaded environment. It manages asynchronous events by offloading time-consuming tasks (like file system reads or database queries) to underlying C++ libraries (such as libUV). When these external tasks complete, the associated callbacks are placed into the event queue and executed when the main thread is free. Worker threads utilize a separate thread pool to execute CPU-intensive tasks in parallel, preventing them from blocking the primary execution flow.

### 2. What is Event Loop Starvation?

**In easy words:** This happens when one long-running task monopolizes the main thread, preventing all other queued tasks from running.

**Technical answer:** Event loop starvation occurs when a synchronous, CPU-intensive operation blocks the execution of the event loop for an extended period. Because Node.js is single-threaded, any blocking call (e.g., reading a large file synchronously) prevents the system from processing queued I/O events or handling incoming requests efficiently, leading to unresponsiveness and poor throughput.

### 3. How do you troubleshoot a memory leak?

**In easy words:** You need a systematic way to find out which objects are being held onto by the program even though they should have been cleaned up.

**Technical answer:** The process involves three steps: 1) **Monitoring:** Use tools (like monitoring services or built-in profilers) to establish a baseline and observe increasing heap usage over time. 2) **Profiling:** Take heap snapshots using specialized developer tools to pinpoint the exact objects that are accumulating memory. 3) **Analysis:** Analyze the stack trace associated with these retained objects to determine why references are being held (e.g., unremoved event listeners, persistent closures, or global variables).

### 4. How do you handle large files in Node.js?

**In easy words:** Instead of loading the entire file into memory at once, you process it piece by piece.

**Technical answer:** The optimal approach is using Node.js Streams (specifically Readable and Transform streams). Instead of reading the entire file content into a single buffer (which causes excessive RAM usage), the data is processed in small chunks. This allows for continuous processing—such as parsing text or filtering content—without increasing memory consumption proportional to the total size of the file.

### 5. What is sharding in a database?

**In easy words:** It's dividing a massive dataset into smaller, manageable pieces stored on different servers.

**Technical answer:** Sharding is the process of horizontally partitioning data across multiple independent database instances (shards). This technique distributes both the load and the storage capacity. By using a specific field (like a device ID) as the shard key, you ensure that all related data for one entity resides on the same physical partition, allowing for efficient querying and scaling.

### 6. Explain React Fiber.

**In easy words:** It's an internal update system that makes rendering faster by breaking down complex updates into smaller, manageable pieces.

**Technical answer:** React Fiber is an architecture change designed for concurrent rendering. It refactors the reconciliation process (the comparison of old and new UI states) into small, prioritized units of work. This allows React to pause, prioritize, and resume updates efficiently, utilizing multi-threading capabilities to improve performance during complex UI changes.

### 7. What is the purpose of `useMemo` and `useCallback`?

**In easy words:** `useMemo` caches expensive results, while `useCallback` caches function definitions to prevent unnecessary re-renders.

**Technical answer:** `useMemo` memoizes (caches) the result of an expensive calculation. It ensures that the computation only runs when its specified dependencies change. `useCallback` memoizes the function definition itself. This is crucial for performance optimization, as it guarantees that a component receives the same stable function reference across re-renders unless one of its dependencies changes.

### 8. How do you handle asynchronous programming in Python?

**In easy words:** You use special keywords and modules that allow code to pause execution while waiting for external resources without blocking the entire program.

**Technical answer:** Asynchronous programming is handled using the `asyncio` module. This involves defining coroutines using `async def`. Coroutines are functions that can be paused and resumed, yielding control back to the event loop instead of blocking it. Frameworks leverage this pattern to perform non-blocking I/O operations (like network requests or database calls), significantly improving performance for I/O-bound applications.

### 9. What is a Promise in JavaScript?

**In easy words:** It's an object that represents the eventual outcome of an asynchronous task, simplifying complex code flow.

**Technical answer:** A Promise is an object used to manage the result of an asynchronous operation. It acts as a placeholder for a value that will be available in the future. By using Promises (`.then()` and `.catch()`), developers can structure asynchronous logic cleanly, avoiding 'callback hell' and providing a standardized way to handle both success and failure states.

### 10. What is the difference between Deployment and StatefulSet?

**In easy words:** Deployment handles interchangeable, stateless apps; StatefulSet handles critical applications that need stable identity and storage.

**Technical answer:** A **Deployment** manages stateless applications where all replicas are identical and interchangeable. If one pod fails, it is replaced by an exact copy. A **StatefulSet**, conversely, is designed for stateful applications (like databases). It guarantees that each replica maintains a stable network identity and persistent storage, ensuring pods remain in the same order and can be reliably addressed over time.

### 11. What are the steps to create a Docker image?

**In easy words:** You write instructions in a file that tells the system exactly how to build and run your application environment.

**Technical answer:** The process involves writing a `Dockerfile` containing sequential instructions. Key steps include: 1) **Define Base Image** (`FROM`): Specifying the operating system or runtime (e.g., Node). 2) **Copy Files** (`COPY`): Transferring application code and dependencies into the image layer. 3) **Install Dependencies** (`RUN`): Executing commands to install required packages. 4) **Define Startup Command** (`CMD`/`ENTRYPOINT`): Specifying the command that must run when a container is launched from the resulting image.

### 12. How do you secure an AI agent connecting to external systems?

**In easy words:** You must put multiple layers of security checks in place, like rate limits and input validation.

**Technical answer:** Security requires a multi-layered approach. This includes: 1) **Rate Limiting:** To prevent overuse or denial-of-service attacks. 2) **Input Validation/Sanitization:** Checking all incoming data to detect malicious payloads (e.g., SQL injection). 3) **Authentication/Authorization:** Using granular API keys and scopes to ensure the agent only accesses explicitly permitted data. 4) **Context Management:** Implementing limits on context window size to prevent overflow attacks.

