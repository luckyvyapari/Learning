# AI Center-of-Excellence Screen: Summarization Pipeline, Chunking, and a Sliding-Window Problem: Quick Guide

Interview date: 2026-06-30. Fast revision. Full explanation and code: [2026-06-30-ai-center-of-excellence-screen-summarization-and-frequency-of-most-frequent-element-long.md](../long/2026-06-30-ai-center-of-excellence-screen-summarization-and-frequency-of-most-frequent-element-long.md).

Tags: ai-llm-agents, coding-dsa, python

## Main question
"How do your documents reach the model? How do you create chunks and vector context?" Plus: **maximum frequency of an element after at most K increments**.

**Answer in one line:** the model sees only the prompt: **clean, chunk with overlap, embed with metadata, retrieve (or map-reduce), prompt, cite**; for the code, **sort and slide a window where cost is `max * count - sum` and stays at most K**.

## Chunking pipeline in short
Clean, split on structure (300 to 800 tokens, 10 to 20 percent overlap), add metadata, embed, store, embed the query, filter, top-k, rerank, prompt with citations.

## Code in short
```js
nums.sort((a,b)=>a-b); let l=0,sum=0,best=1;
for (let r=0;r<nums.length;r++){ sum+=nums[r];
  while (nums[r]*(r-l+1)-sum>k){ sum-=nums[l++]; }
  best=Math.max(best,r-l+1); }
```

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | Summary request flow? | Button, serverless call, fetch documents, batches of 100 to an agent flow, combine, store, show or email |
| 2 | What does LangChain do? | Orchestrates calls. It does not hold your data |
| 3 | Map-reduce or retrieval? | Summary of all: map-reduce. Question answering: retrieval |
| 4 | Chunk size? | About 500 tokens with overlap. Tune on a test set |
| 5 | Why hybrid search? | Keywords catch names and tickers, vectors catch meaning |
| 6 | Same embedding model? | Yes, for documents and queries |
| 7 | Evaluate retrieval? | Labelled questions, recall at k, faithfulness |
| 8 | Why sort in the coding problem? | Cheapest group to raise is the closest smaller values |
| 9 | Complexity? | O(n log n) for the sort, O(n) for the window |
| 10 | Stuck in coding? | Work an example by hand, name the invariant, ask for a hint after five minutes |

## What went wrong
- Could not explain how documents reach the model.
- No chunking and vector context answer.
- No cost formula in the code problem.
- Unclear audio.

## Words in 10 seconds
- **Chunk:** piece of text.
- **Overlap:** repeated lines between chunks.
- **Embedding:** meaning as numbers.
- **Rerank:** reorder top results.
- **Window cost:** `max * count - sum`.

## Say-it-aloud rules
1. The model sees only the prompt.
2. Chunk by structure, with overlap.
3. Metadata filters before similarity.
4. Evaluate retrieval, not only answers.
5. Derive the formula by hand.
6. Ask for a hint, do not go silent.

## Mistakes to avoid
- One giant prompt.
- Fixed-size cuts through tables.
- Mixed embedding models.
- Skipping the sort.
- Target not in the array.
