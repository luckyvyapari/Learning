# Frontend Developer: Technology, Software Development interview (2026-07-15)

> Auto-generated study guide. Quick version: [2026-07-15-frontend-developer-technology-software-development-Da0DZ1ek0Sh-quick](../quick/2026-07-15-frontend-developer-technology-software-development-Da0DZ1ek0Sh-quick.md)

## Main Question

How do you build a dynamic file explorer component?

## Cross Questions

### 1. Handling nested data structures (File Explorer)

**In easy words:** When you need to display a structure that has items inside other items (like folders containing files), what technique should you use?

**Technical answer:** The primary method for rendering deeply nested or hierarchical data is recursion. A recursive function calls itself repeatedly until it reaches the base case (e.g., an item that cannot contain further children). In this context, when the component encounters a folder object, it must call its render logic again, passing the folder's contents as the new input array. This ensures every level of nesting is correctly processed and rendered.

### 2. The JavaScript Event Loop

**In easy words:** How does JavaScript handle tasks that take time, like fetching data from the internet, without freezing the entire program?

**Technical answer:** JavaScript is single-threaded, meaning it can only execute one task at a time. The Event Loop manages asynchronous operations (like API calls or timers) by offloading them to Web APIs (browser features). When these external tasks complete, their callbacks are placed into the Message Queue. The Event Loop constantly checks if the main call stack is empty; if it is, it pulls the waiting callback from the queue and executes it, ensuring non-blocking I/O.

### 3. Understanding Closures

**In easy words:** What happens when an inner function needs access to variables from its outer function, even after the outer function has finished running?

**Technical answer:** A closure is a fundamental concept where an inner function retains access to the scope (variables and arguments) of its parent or enclosing function. This persistence occurs because JavaScript does not garbage collect the outer function's scope as long as there is a reference to the inner function that relies on those variables. Closures are essential for creating private variables and implementing stateful logic in functional components.

### 4. Managing Side Effects and Re-renders

**In easy words:** When should you put code that needs to run after the component renders, or when it needs to react to changes in props/state?

**Technical answer:** Side effects are operations that interact with the outside world (e.g., API calls, manual DOM manipulation, setting up subscriptions). In React, these must be managed within the `useEffect` hook. This hook accepts a dependency array: if any value listed in this array changes between renders, the effect function will run again. If the array is empty (`[]`), the effect runs only once after the initial mount.

### 5. Performance Optimization in Large Applications

**In easy words:** What are key techniques to make a large application run faster and use less memory?

**Technical answer:** Optimization involves minimizing unnecessary re-renders and computation. Techniques include: 1) **Memoization**: Using `React.memo` for components or `useMemo`/`useCallback` for values/functions to prevent recalculation unless dependencies change. 2) **State Colocation**: Keeping state as close as possible to the components that need it. 3) **Code Splitting**: Utilizing tools like Webpack's tree shaking and dynamic imports to load only the necessary code chunks, reducing initial bundle size.

### 6. Data Structures: Linked Lists

**In easy words:** If you need a list where adding or removing items is very fast, what data structure should you use?

**Technical answer:** A linked list is an ideal choice when frequent insertions and deletions are required, as opposed to arrays. Unlike arrays, which require shifting elements (O(n) time complexity) upon modification, a linked list only requires updating pointers. Each element (node) stores the data and a reference (pointer) to the next node in the sequence. Key operations include traversing, inserting at the head/tail, and reversing the list.

