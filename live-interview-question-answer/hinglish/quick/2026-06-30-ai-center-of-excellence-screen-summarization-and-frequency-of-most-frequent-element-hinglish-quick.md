# AI Center-of-Excellence Screen (Hinglish): Summarization Pipeline, Chunking aur Sliding-Window Problem: Quick Guide

Interview date: 2026-06-30. Tez revision. Poori explanation aur code: [hinglish long](../long/2026-06-30-ai-center-of-excellence-screen-summarization-and-frequency-of-most-frequent-element-hinglish-long.md) | English: [quick](../../2026-06-30-ai-center-of-excellence-screen-summarization-and-frequency-of-most-frequent-element/quick/2026-06-30-ai-center-of-excellence-screen-summarization-and-frequency-of-most-frequent-element-quick.md)

Tags: ai-llm-agents, coding-dsa, python

## Main question
"Tumhare documents model tak kaise pahunchte hain? Chunks aur vector context kaise banate ho?" Plus: **at most K increments ke baad element ki maximum frequency**.

**Ek line mein jawab:** model sirf prompt dekhta hai: **clean, overlap ke saath chunk, metadata ke saath embed, retrieve (ya map-reduce), prompt, cite**; code ke liye, **sort karo aur window slide karo jahan cost `max * count - sum` hai aur K se zyada nahi**.

## Chunking pipeline chhote mein
Clean, structure par split (300 se 800 tokens, 10 se 20 percent overlap), metadata jodo, embed, store, query embed, filter, top-k, rerank, citations ke saath prompt.

## Code chhote mein
```js
nums.sort((a,b)=>a-b); let l=0,sum=0,best=1;
for (let r=0;r<nums.length;r++){ sum+=nums[r];
  while (nums[r]*(r-l+1)-sum>k){ sum-=nums[l++]; }
  best=Math.max(best,r-l+1); }
```

## Cross questions, point to point

| # | Sawal | Chhota jawab |
|---|---|---|
| 1 | Summary request flow? | Button, serverless call, documents fetch, agent flow ko 100 ke batches, combine, store, dikhao ya email |
| 2 | LangChain kya karta hai? | Calls orchestrate karta hai. Tumhara data nahi rakhta |
| 3 | Map-reduce ya retrieval? | Sab ki summary: map-reduce. Question answering: retrieval |
| 4 | Chunk size? | Overlap ke saath lagbhag 500 tokens. Test set par tune |
| 5 | Hybrid search kyun? | Keywords names aur tickers pakadte hain, vectors matlab |
| 6 | Same embedding model? | Haan, documents aur queries dono ke liye |
| 7 | Retrieval evaluate? | Labelled questions, recall at k, faithfulness |
| 8 | Coding problem mein sort kyun? | Badhane ka sabse sasta group sabse nazdeeki chhote values hain |
| 9 | Complexity? | Sort ke liye O(n log n), window ke liye O(n) |
| 10 | Coding mein atke? | Example haath se chalao, invariant ka naam lo, paanch minute baad hint maango |

## Kya galat gaya
- Samjha nahi paya documents model tak kaise pahunchte hain.
- Chunking aur vector context ka jawab nahi.
- Code problem mein cost formula nahi.
- Audio unclear.

## 10 second mein words
- **Chunk:** text ka tukda.
- **Overlap:** chunks ke beech dohraye lines.
- **Embedding:** numbers ke roop mein matlab.
- **Rerank:** top results ko dobara order karo.
- **Window cost:** `max * count - sum`.

## Zor se bolne ke rules
1. Model sirf prompt dekhta hai.
2. Overlap ke saath structure se chunk.
3. Similarity se pehle metadata filters.
4. Sirf answers nahi, retrieval evaluate karo.
5. Formula haath se derive karo.
6. Hint maango, khamosh mat ho.

## Mistakes jo avoid karni hain
- Ek bada prompt.
- Tables ke beech fixed-size cuts.
- Mixed embedding models.
- Sort skip karna.
- Array mein na hone wala target.


## Candidate ne kya kaha (call se) aur farq
| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| 1. Summary request flow? | Summarize click -> Lambda -> microservices fetch -> ~100 ke batches mein LangChain flow | Flow sahi tha; bas chunking aur retrieval ka link saaf karna baaki tha |
| 2. LangChain kya karta hai? | Sirf "ek baar mein 100 docs pass karte hain" bola, model ko data kaise milta hai nahi samjhaya | Bolo LangChain sirf orchestrator hai; data chunking + prompt/retrieval se jaata hai |
| 3. Map-reduce ya retrieval? | Summary flow bataya par map-reduce vs QA retrieval distinction nahi diya | Sabki summary = map-reduce, QA = retrieval saaf alag karo |
| 4-7. Chunk size / Hybrid / Embedding / Eval? | Call par chunking aur vector context pipeline cover nahi hua | ~500 tokens + overlap, metadata filters, same embedding model, hybrid search aur `recall@k` jodo |
| 8. Coding problem mein sort kyun? | Example samjha, sorting aur two pointers ki baat ki | Sort karke `nums[r]` ke sabse kareeb chhote elements lena sabse sasta hai — yeh rule bolo |
| 9. Complexity? | Cost formula (`max * count - sum`) aur validity check par atka, time se aage gaya | Running sum se O(1) cost check aur O(n log n) sort + O(n) window saaf bolo |
| 10. Coding mein atke? | Kaafi der chupchaap ideas try kiye, ant mein sahi insight par aaya | 3-element example haath se chalao, invariant bolo aur 5 min baad hint maango |
