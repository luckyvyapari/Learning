# Coding Round: Minimum Window Substring, Then Front-End Basics: Long Guide

Interview date: 2026-07-31. A 50-minute **proctored screening** (camera on, ID shown, screen shared, online editor) for a **front-end / full-stack developer** role. It was listed as a front-end interview, but about **35 minutes went to one data-structures problem** (**minimum window substring**, sliding window), and only **four short front-end questions** came at the end: semantic HTML, the box model, synchronous vs asynchronous code, Angular vs React vs Vue.

Tags: coding-dsa, react-nextjs-frontend, javascript-typescript

Quick version for revision: [2026-07-31-coding-minimum-window-substring-and-front-end-basics-quick.md](../quick/2026-07-31-coding-minimum-window-substring-and-front-end-basics-quick.md)

How to read this guide: each section has **What it really asks** (easy words), **A strong answer**, and **What the candidate did / what to add**.

---

## Words you need

| Word | Easy meaning |
|---|---|
| **Sliding window** | Two pointers (`left`, `right`) that mark a range of an array or string and move forward |
| **Variable window** | The window grows and shrinks (size depends on a condition) |
| **Fixed window** | The window always has the same size |
| **Frequency map** | A map from item to how many times it appears |
| **Semantic HTML** | Using tags that describe meaning (`header`, `nav`, `main`, `button`) |
| **Box model** | Content, padding, border, margin: how every element's size is built |
| **Blocking** | Code that stops everything else until it finishes |

---

## Part 1: Setup and rules

The interviewer asked for **camera on the whole time**, **an ID shown**, **screen sharing** during coding, and an **executable solution at the end**. A shared online editor held the question. **Keep a fixed time box in mind** (here, about 20 minutes to code). The candidate spent about 8 minutes reading and explaining and the coding ran past the time.

---

## Part 2: The coding question

> Given strings `s` and `t` (lengths `m` and `n`), return the **minimum window substring of `s`** that contains **every character of `t`, including duplicates**. If none exists, return an empty string. Characters are upper and lower case (case-sensitive). Lengths up to 100,000.

Example: `s = "ADOBECODEBANC"`, `t = "ABC"` gives `"BANC"`. `s = "a"`, `t = "a"` gives `"a"`. `s = "a"`, `t = "aa"` gives `""`.

### What it really asks

"Can you recognise a **variable sliding window**, track **required counts** correctly, and avoid checking every substring (which would be too slow for 100,000)?"

### A strong approach (say this before you code)

1. **Brute force:** check every substring, O(m squared) or worse. Too slow for 100,000.
2. **Idea:** grow the window to the **right** until it is **valid** (has all needed characters with enough counts), then **shrink from the left** while it stays valid to find the smallest one. Record the best. Continue.
3. **State:**
   - `need`: frequency map of `t`.
   - `have`: frequency map of the current window.
   - `required`: number of **distinct** characters in `t`.
   - `formed`: how many distinct characters currently have **enough** count in the window.
4. **Rule for `formed`:** increase it when `have[c]` **reaches** `need[c]` exactly. Decrease it when removing a character makes `have[c]` fall **below** `need[c]`.
5. **Complexity:** each pointer moves across `s` once, so **O(m + n) time**, O(k) space (k = distinct characters).

### The solution

```js
function minWindow(s, t) {
  if (!s || !t || s.length < t.length) return "";

  const need = new Map();
  for (const c of t) need.set(c, (need.get(c) || 0) + 1);

  const required = need.size;   // distinct characters needed
  let formed = 0;               // distinct characters satisfied
  const have = new Map();

  let left = 0, bestLen = Infinity, bestLeft = 0;

  for (let right = 0; right < s.length; right++) {
    const c = s[right];
    have.set(c, (have.get(c) || 0) + 1);
    if (need.has(c) && have.get(c) === need.get(c)) formed++;

    while (formed === required) {                 // window is valid: try to shrink
      if (right - left + 1 < bestLen) {
        bestLen = right - left + 1;
        bestLeft = left;
      }
      const lc = s[left];
      have.set(lc, have.get(lc) - 1);
      if (need.has(lc) && have.get(lc) < need.get(lc)) formed--;
      left++;
    }
  }
  return bestLen === Infinity ? "" : s.slice(bestLeft, bestLeft + bestLen);
}

// quick tests
console.log(minWindow("ADOBECODEBANC", "ABC")); // "BANC"
console.log(minWindow("a", "a"));               // "a"
console.log(minWindow("a", "aa"));              // ""
```

### What the candidate did well

- **Asked about case sensitivity** and read the constraints.
- Named the right idea: **a variable sliding window with two pointers and a frequency map**, and explained expand then contract. The interviewer said **"your approach is correct, start coding."**
- Used a **map for `t`**, a **`formed` counter**, `required` as the number of distinct characters, and `minLength` and `minLeft` variables.

### What went weaker

- **Missing decrement of `formed`:** when shrinking, he did not decrease `formed` if the left character's count dropped below the need. Without it, the window never stops being "valid", and the answer is wrong. He spotted this near the end ("form minus minus is not there") but ran out of time. **This is the most common bug in this problem. Memorize the rule: add increments when counts reach need; remove decrements when counts fall below need.**
- **`minLeft` not set** when a better window was found (the answer string could not be built).
- **Typing speed and narration mix:** the candidate talked through the whole logic for about 20 minutes. Talk less once the plan is agreed, **code the skeleton first**, then fill in.
- **Dry run:** after coding, trace the example on paper. A two-minute dry run on `"ADOBECODEBANC"` would have exposed the missing decrement.
- The execution did not produce the right output, and the interviewer asked to **send the script** (the editor blocked copying). **Keep your own copy ready to paste in parts.**

### Related problems (same pattern)

| Problem | Window type | Key idea |
|---|---|---|
| Longest substring without repeating characters | Variable | Move `left` past the last position of the repeated character |
| Longest substring with at most K distinct | Variable | Shrink when distinct count exceeds K |
| Permutation in string | Fixed (size of `t`) | Compare counts as the window slides |
| Maximum sum subarray of size K | Fixed | Add the new element, subtract the old one |
| Minimum size subarray with sum at least S | Variable | Shrink while sum stays at least S |

**How to tell fixed from variable:** if the question says "of size K", the window is fixed. If it says "minimum or maximum length that satisfies a condition", the window is variable.

---

## Part 3: Front-end questions (answered in writing, aloud)

### Cross Question 1: "What is semantic HTML and why use it?"

**A strong answer:** using tags that **describe meaning** (`header`, `nav`, `main`, `section`, `article`, `footer`, `button`, `label`, `h1` to `h6`) instead of `div` and `span` everywhere. **Why:** **accessibility** (screen readers and keyboard navigation use the structure), **SEO** (search engines understand page parts), **maintainability**, and **free built-in behavior** (a `<button>` is focusable and works with Enter and Space; a clickable `div` is not). The candidate gave accessibility and SEO. **Add the button versus div example and heading order (one `h1`, then in order).**

### Cross Question 2: "What is the box model? How do padding, border and margin affect layout?"

**A strong answer:** every element is a box made of **content, then padding, then border, then margin**, from inside out.
- **Padding:** space **inside** the border, between content and border (the background shows through it).
- **Border:** the line around the padding.
- **Margin:** space **outside** the border, pushing other elements away (transparent, and **vertical margins of siblings can collapse**).
- **`box-sizing`:** with `content-box` (default) `width` is the **content only**, so padding and border **add** to the total width. With **`border-box`**, `width` **includes padding and border**, which makes layout math easy. Most projects set `* { box-sizing: border-box; }`.

The candidate described padding, border and margin correctly. **The key addition is `box-sizing`**, which is the usual follow-up.

### Cross Question 3: "Synchronous vs asynchronous programming in JavaScript?"

**A strong answer:**
- **Synchronous:** one statement after another, each **blocks** until finished (`fs.readFileSync`, a long loop).
- **Asynchronous:** start a task (timer, network, file read) and **continue**. The result comes back later through a **callback, a promise, or `async/await`**.
- **How:** JavaScript runs on **one thread** with an **event loop**. Slow work is handled by the browser or the runtime (or libuv in Node), then its callback waits in a **queue**. The loop runs queued callbacks **when the call stack is empty**, with **promise callbacks (microtasks) before timer callbacks (macrotasks)**.
- **Why it matters:** a blocking call in the main thread **freezes the UI** or **stalls all requests in Node**.

The candidate explained single thread, event loop, delegation and the sync file example. His phrase "assigned to a thread pool" is true for Node file and DNS work but **not for the browser**; say "handled outside the call stack, then queued".

### Cross Question 4: "Angular vs React vs Vue: differences, and when to choose each?"

| | React | Angular | Vue |
|---|---|---|---|
| Kind | **Library** (UI only) | **Full framework** (routing, forms, HTTP, DI built in) | **Progressive framework**, between the two |
| Language | JavaScript or TypeScript, JSX | **TypeScript** by default | JavaScript or TypeScript, single-file components |
| Data flow | **One-way** (parent to child) | One-way with **two-way binding** available (`ngModel`) | One-way, with `v-model` for two-way on inputs |
| Rendering | Virtual DOM | Real DOM with change detection | Virtual DOM with fine-grained reactivity |
| Learning curve | Small core, many choices | Steep, opinionated | Gentle |

**Choosing (a strong answer):** **React with Next.js** when you need SEO, a big ecosystem and a flexible team (blogs, marketing, apps). **Angular** for **large enterprise teams** that want one consistent structure. **Vue** for **small to mid teams** wanting a gentle curve. A **private dashboard** needs no SEO, so plain client rendering in any of them is fine.

The candidate said Angular and Vue are frameworks and React is a library, mentioned the virtual DOM, SEO with Next.js for blogs, and one-way vs two-way binding, plus **lifting state up** and Context and Redux. All correct. **Add that Vue also has fine-grained reactivity and Angular has change detection**, instead of "not sure".

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| Wrong output from a correct plan | Write the **invariants** (when `formed` goes up and down) on the side first |
| Long narration before typing | Agree the plan in 3 minutes, then code in silence with short comments |
| No dry run | Trace one example before running |
| Ran past the time box | Code the skeleton and the core loop first, edge cases after |
| Could not copy the code out | Keep a local editor and paste by parts |
| Expected front end, got DSA | Prepare for both: one DSA pattern per day and a front-end checklist |

## Common mistakes

- Forgetting to **decrement `formed`** when shrinking.
- Counting `formed` by characters instead of **distinct** characters.
- Comparing `have[c] >= need[c]` on every step (counts `formed` twice).
- Not handling `t` longer than `s`.
- Not recording `bestLeft`.
- Treating windows as fixed when they are variable.
- Using `div` for buttons.
- Mixing up margin and padding.

## Practice questions (cover the answers, say them aloud)

1. Explain minimum window substring in three sentences, then code it.
2. Why is the time O(m + n) even with a `while` inside a `for`?
3. When does `formed` go up, and when does it go down?
4. Variable or fixed window: how do you tell?
5. Solve longest substring without repeating characters.
6. What does `box-sizing: border-box` change?
7. Name five semantic tags and one accessibility benefit.
8. Why does a blocking call freeze the UI?
9. React vs Angular vs Vue: choose for a blog and for an internal dashboard.
10. What is lifting state up?
