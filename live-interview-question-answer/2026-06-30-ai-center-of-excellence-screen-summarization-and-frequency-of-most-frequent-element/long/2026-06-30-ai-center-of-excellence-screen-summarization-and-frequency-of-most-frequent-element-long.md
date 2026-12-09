# AI Center-of-Excellence Screen: Summarization Pipeline, Chunking, and a Sliding-Window Problem: Long Guide

Interview date: 2026-06-30. A 45-minute **technical screening** for an **ML / AI engineer** role in a company's AI center of excellence. The interviewer asked about the **candidate's document-summarization system** and then gave a **sliding-window coding problem** ("maximum frequency of an element after at most K increments"). He said what he really wanted to hear about: **how you build chunks and vector context**. The audio of this recording is partly unclear, so this guide covers the parts that are readable and fills the gaps with the standard answers.

Tags: ai-llm-agents, coding-dsa, python

Quick version for revision: [2026-06-30-ai-center-of-excellence-screen-summarization-and-frequency-of-most-frequent-element-quick.md](../quick/2026-06-30-ai-center-of-excellence-screen-summarization-and-frequency-of-most-frequent-element-quick.md)

How to read this guide: each section has **What it really asks** (easy words), **A strong answer**, and **What the candidate did / what to add**.

---

## Words you need

| Word | Easy meaning |
|---|---|
| **Chunking** | Cutting long text into pieces a model can handle |
| **Overlap** | Repeating a few sentences between chunks so meaning is not cut |
| **Embedding** | A list of numbers that represents the meaning of text |
| **Vector store** | A database that finds the nearest embeddings (similar text) |
| **Map-reduce summarization** | Summarize each chunk, then summarize the summaries |
| **Context window** | The most text a model can read in one request |
| **Sliding window** | Two pointers moving over a sorted or ordered array |
| **Prefix sum** | A running total used to get a range sum fast |

---

## Part 1: The summarization system

### Cross Question 1: "Describe your product and your part."

**A strong answer:** a platform that **pulls social and news data**, runs **analysis models**, stores documents in a **search database**; your team builds **dashboards and tools on top**. The candidate said this and then described the **agent-based summary feature**: users get 10,000 to 20,000 documents for a stock and cannot read them, so a **summary button** was built.

### Cross Question 2: "How does the summary request work end to end?"

**A strong answer (the candidate's flow, cleaned up):**
1. The user clicks **Summarize** on the document section.
2. The click calls a **serverless function**, which calls the back end and a few **microservices** to **fetch the documents** (by stock, time range and filters).
3. The documents go in **batches of about 100** to a **LangChain-based agent flow**. Each batch returns a **summary and an overall sentiment**.
4. Batch summaries are combined, the result is stored and shown or emailed.

**What the interviewer pushed on:** "LangChain is a framework to **call a model**. The model does not already know your documents. **How do the documents get to it?**" This is the key point.

**A strong answer:** **LangChain only orchestrates.** The documents must be **placed in the prompt** (batch by batch) or **retrieved from a vector store** when there are too many. The model knows nothing else. So the pipeline is: **fetch, chunk, (embed and retrieve if needed), prompt, summarize, combine**. The candidate answered "we pass 100 documents at a time", which is correct for map-reduce, but he did not explain **chunking and retrieval**, which the interviewer wanted.

### Cross Question 3: "Which model do you use?"

**A strong answer:** name the models honestly (the candidate: **Gemini in some places, OpenAI models in others**), and **why**: cost, speed, context length, quality on your task, and **how you compare** them (a small evaluation set).

### Cross Question 4: "How do you create chunks and vector context?"

**What it really asks:** "Do you understand retrieval, not only prompting?"

**A strong answer (the full pipeline):**

```text
documents -> clean (strip HTML, boilerplate, duplicates)
          -> split into chunks (about 300-800 tokens, 10-20 percent overlap,
             split on paragraph or sentence boundaries; keep tables whole)
          -> attach metadata (source, date, ticker, author reach)
          -> embed each chunk -> store in a vector database (with the metadata)
query     -> embed the question -> top-k similar chunks (filter by metadata)
          -> optional rerank -> build the prompt -> model answers with citations
```

Choices to explain:
- **Chunk size:** small chunks give precise retrieval but lose context; large chunks keep context but cost more and dilute similarity. Start near 500 tokens with overlap and tune on a test set.
- **Split method:** by **structure** (headings, paragraphs) beats fixed character counts.
- **Embedding model:** match language and domain, keep the **same model for documents and queries**.
- **Search:** **hybrid** (keyword plus vector) often beats vector alone for names, tickers and numbers.
- **Filters:** use metadata (date range, stock) **before** similarity search.
- **Rerank** the top 20 to get the best 5.
- **Evaluation:** a labelled set of questions with the correct source chunks, measure **recall at k** and answer faithfulness.

**When to retrieve versus map-reduce:** **summary of everything** needs **map-reduce** (all documents matter). **Question answering** needs **retrieval** (only a few chunks matter).

---

## Part 2: The coding problem

> Given an integer array `nums` and an integer `k`. In one operation you may **increase** an element by 1. After **at most `k` operations**, return the **maximum possible frequency** of any element.

Example: `nums = [1, 2, 4]`, `k = 5` gives `3` (raise 1 to 4 costs 3, raise 2 to 4 costs 2, total 5, so all three equal 4). `nums = [1,4,8,13]`, `k = 5` gives `2`.

### What it really asks

"Can you see that the best target is **always an existing element**, that you should raise **smaller** numbers up to it, and that a **sorted array with a sliding window** does it in O(n log n)?"

### A strong approach (say it before coding)

1. **Sort** the array. To make a group equal to a target `nums[r]`, the cheapest group is the **elements just before `r`** (the closest smaller values).
2. For a window `[l, r]`, the **cost** to raise all to `nums[r]` is `nums[r] * (r - l + 1) - windowSum`.
3. **Expand `r`**. While `cost > k`, **shrink `l`**. Track the **largest window size**.
4. **Complexity:** sort O(n log n), the window O(n), space O(1) extra.

```js
function maxFrequency(nums, k) {
  nums.sort((a, b) => a - b);
  let left = 0, sum = 0, best = 1;
  for (let right = 0; right < nums.length; right++) {
    sum += nums[right];
    while (nums[right] * (right - left + 1) - sum > k) {
      sum -= nums[left];
      left++;
    }
    best = Math.max(best, right - left + 1);
  }
  return best;
}
console.log(maxFrequency([1, 2, 4], 5));      // 3
console.log(maxFrequency([1, 4, 8, 13], 5));  // 2
```

**Why the window never needs to shrink by more than the cost rule:** adding a larger `nums[right]` only raises the cost, so once the window is too expensive we remove the smallest element on the left, which lowers the cost the most.

### What the candidate did

- **Understood the example** (raise 2 to 5 in three steps, tracking what is left of `k`) and talked about **sorting** and **two pointers**.
- **Struggled to find the cost formula** and tried several half-ideas (a running sum mixed with window size), got stuck about the **validity check** (when the window is allowed), and ran past the time. The interviewer gave guidance on expanding and sliding.
- The right insight came **near the end** ("expand the window, then slide, calculate the operations, and subtract from current"). The interviewer wrapped up and said he would share the solution.

### How to avoid getting stuck

1. **Work the small example by hand** and write the cost in words: "to make this group equal to the biggest member, I pay (biggest times count) minus (current sum)".
2. **Name the invariant:** "cost of the window is at most `k`".
3. **Use a prefix or running sum** so the cost is O(1).
4. **If you are stuck for five minutes, say so and ask for a hint.** Silence costs more than a hint.

### Related problems

| Problem | Pattern |
|---|---|
| Longest subarray with sum at most K (positive numbers) | Variable window, shrink while sum exceeds K |
| Minimum window substring | Variable window with a frequency map |
| Longest repeating character replacement | Window valid when `(size - maxFreq) <= k` |
| Max consecutive ones with at most K flips | Window with at most K zeros |

---

## What to improve (from this interview)

| Moment | Better move |
|---|---|
| Could not explain how documents reach the model | Say: the model only sees the prompt. Chunk, retrieve or batch, then prompt |
| Chunking and vector context not covered | Learn the pipeline above with chunk size, overlap, metadata, hybrid search |
| Coding problem: no cost formula | Derive the cost by hand on a three-element example |
| Long silence while stuck | Narrate and ask for a hint after five minutes |
| Unclear audio and connection | Test the microphone and use wired internet |

## Common mistakes

- Treating LangChain as if it contains the data.
- One giant prompt with 20,000 documents.
- Fixed-size chunks that cut sentences and tables.
- Different embedding models for documents and queries.
- Retrieval with no metadata filter.
- Forgetting to sort before the window.
- Choosing a target that is not in the array.

## Practice questions (cover the answers, say them aloud)

1. How does a document get into the model's context?
2. Map-reduce or retrieval: when each?
3. Choose chunk size and overlap for news articles. Why?
4. What is hybrid search and why use it?
5. How do you evaluate retrieval quality?
6. Solve "max frequency after K increments" and state the time.
7. Why is the best target an existing element?
8. Why does sorting make the window work?
9. How does this differ from minimum window substring?
10. What do you do when you are stuck in a coding round?
