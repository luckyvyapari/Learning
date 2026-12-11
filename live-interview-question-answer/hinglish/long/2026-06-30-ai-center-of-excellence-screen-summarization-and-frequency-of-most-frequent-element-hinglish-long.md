# AI Center-of-Excellence Screen (Hinglish): Summarization Pipeline, Chunking aur Sliding-Window Problem: Long Guide

English version: [long](../../2026-06-30-ai-center-of-excellence-screen-summarization-and-frequency-of-most-frequent-element/long/2026-06-30-ai-center-of-excellence-screen-summarization-and-frequency-of-most-frequent-element-long.md) | Quick: [hinglish quick](../quick/2026-06-30-ai-center-of-excellence-screen-summarization-and-frequency-of-most-frequent-element-hinglish-quick.md)

Interview date: 2026-06-30. Ek company ke AI center of excellence mein **ML / AI engineer** role ke liye 45 minute ka **technical screening**. Interviewer ne **candidate ke document-summarization system** ke baare mein poochha aur phir ek **sliding-window coding problem** diya ("at most K increments ke baad ek element ki maximum frequency"). Usne bataya ki woh asal mein kya sunna chahta tha: **chunks aur vector context kaise banate ho**. Is recording ka audio aanshik roop se unclear hai, isliye yeh guide readable hisse cover karti hai aur gaps ko standard answers se bharti hai.

Tags: ai-llm-agents, coding-dsa, python

## Guide kaise padhein
Har section mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer**, aur **Candidate ne kya kiya / kya jodna chahiye**.

---

## Words jo chahiye

| Word | Easy matlab |
|---|---|
| **Chunking** | Lambe text ko tukdon mein kaatna jo model sambhal sake |
| **Overlap** | Chunks ke beech kuch sentences dohrana taaki matlab kate nahi |
| **Embedding** | Numbers ki list jo text ka matlab represent karti hai |
| **Vector store** | Database jo sabse nazdeeki embeddings (milta-julta text) dhoondhta hai |
| **Map-reduce summarization** | Har chunk ko summarize karo, phir summaries ko summarize karo |
| **Context window** | Ek request mein model sabse zyada kitna text padh sakta hai |
| **Sliding window** | Sorted ya ordered array par chalte do pointers |
| **Prefix sum** | Running total jo range sum jaldi paane ke kaam aata hai |

---

## Part 1: Summarization system

### Cross Question 1: "Apna product aur apna hissa describe karo."

**Candidate ne kya jawab diya:** Candidate ne bataya ki platform social/news data ko Elasticsearch mein store karta hai aur jab users ko ek stock ke 10,000-20,000 documents milte hain to woh sab nahi padh sakte, isliye unhone agent-based summary button banaya.

**Ek strong answer:** ek platform jo **social aur news data pull karta hai**, **analysis models** chalata hai, documents ko **search database** mein store karta hai; tumhari team upar **dashboards aur tools** banati hai.

**Farq / kya jodna hai:** Product aur summary feature ki zaroorat sahi batayi; bas data pipeline vs dashboard team ki ownership aur apna specific hissa aur crisp bolna chahiye.

### Cross Question 2: "Summary request end to end kaise kaam karti hai?"

**Candidate ne kya jawab diya:** Candidate ne bataya ki Summarize click par Lambda call microservices se documents fetch karta hai aur ~100 ke batches mein LangChain agent flow mein bhejkar summary/sentiment combine karta hai, lekin "documents model tak kaise pahunchte hain?" poochhne par chunking/retrieval nahi samjha paya.

**Ek strong answer (candidate ka flow, saaf kiya hua):**
1. User document section par **Summarize** click karta hai.
2. Click ek **serverless function** call karta hai, jo back end aur kuch **microservices** ko call karke **documents fetch** karta hai (stock, time range aur filters se).
3. Documents **lagbhag 100 ke batches** mein **LangChain-based agent flow** mein jaate hain. Har batch **summary aur overall sentiment** return karta hai.
4. Batch summaries mila di jaati hain, result store hota hai aur dikhaya ya email kiya jaata hai.

**Interviewer ne kis par dabaya:** "LangChain **model ko call karne** ka framework hai. Model ko tumhare documents pehle se nahi pata. **Documents us tak kaise pahunchte hain?**" Yeh key point hai.

**Ek strong answer:** **LangChain sirf orchestrate karta hai.** Documents ko **prompt mein daalna** hoga (batch ke hisaab se) ya bahut zyada hone par **vector store se retrieve** karna hoga. Model aur kuch nahi jaanta. Isliye pipeline hai: **fetch, chunk, (zaroorat par embed aur retrieve), prompt, summarize, combine**.

**Farq / kya jodna hai:** Batch size (100 docs) bataya jo map-reduce ke liye sahi hai, lekin yeh saaf nahi samjha paya ki LangChain sirf orchestrator hai aur data model tak chunking + prompt/retrieval ke through hi pahunchta hai.

### Cross Question 3: "Kaun sa model use karte ho?"

**Candidate ne kya jawab diya:** Candidate ne honestly bataya ki kuch jagah Gemini aur kuch jagah OpenAI models use karte hain.

**Ek strong answer:** models ke naam honestly batao, aur **kyun**: cost, speed, context length, tumhare task par quality, aur unhe **kaise compare karte ho** (chhota evaluation set).

**Farq / kya jodna hai:** Model names batane ke saath cost, latency, context window aur ek chhote eval set par comparison ka logic jodna chahiye.

### Cross Question 4: "Chunks aur vector context kaise banate ho?"

**Candidate ne kya jawab diya:** Candidate ne call par chunking aur vector context pipeline (chunk size, overlap, metadata, embedding, hybrid search) cover nahi kiya (audio bhi kuch hisson mein unclear tha).

**Yeh asal mein kya poochta hai:** "Kya tum retrieval samajhte ho, sirf prompting nahi?"

**Ek strong answer (poora pipeline):**

```text
documents -> clean (strip HTML, boilerplate, duplicates)
          -> split into chunks (about 300-800 tokens, 10-20 percent overlap,
             split on paragraph or sentence boundaries; keep tables whole)
          -> attach metadata (source, date, ticker, author reach)
          -> embed each chunk -> store in a vector database (with the metadata)
query     -> embed the question -> top-k similar chunks (filter by metadata)
          -> optional rerank -> build the prompt -> model answers with citations
```

Samjhane layak choices:
- **Chunk size:** chhote chunks precise retrieval dete hain lekin context kho dete hain; bade chunks context rakhte hain lekin zyada cost aur similarity ko dilute karte hain. Lagbhag 500 tokens overlap ke saath shuru karo aur test set par tune karo.
- **Split method:** fixed character counts se behtar **structure** (headings, paragraphs) se.
- **Embedding model:** language aur domain se match, documents aur queries ke liye **same model** rakho.
- **Search:** names, tickers aur numbers ke liye aksar **hybrid** (keyword plus vector) akele vector se behtar hai.
- **Filters:** similarity search se **pehle** metadata (date range, stock) use karo.
- Top 20 ko **rerank** karke best 5 paao.
- **Evaluation:** sahi source chunks ke saath labelled sawalon ka set, **recall at k** aur answer faithfulness naapo.

**Kab retrieve, kab map-reduce:** **sab kuch ki summary** ko **map-reduce** chahiye (saare documents matter karte hain). **Question answering** ko **retrieval** chahiye (sirf kuch chunks matter karte hain).

**Farq / kya jodna hai:** Poora RAG pipeline — clean, structure-aware chunking (~500 tokens, 10-20% overlap), metadata filters, same embedding model, hybrid search, rerank aur `recall@k` eval — taiyaar karke bolna chahiye.

---

## Part 2: Coding problem

> Ek integer array `nums` aur ek integer `k` diya gaya hai. Ek operation mein tum ek element ko 1 se **badha** sakte ho. **Zyada se zyada `k` operations** ke baad kisi bhi element ki **maximum possible frequency** return karo.

Example: `nums = [1, 2, 4]`, `k = 5` se `3` milta hai (1 ko 4 tak badhane mein 3, 2 ko 4 tak badhane mein 2, total 5, isliye teeno 4 ke barabar). `nums = [1,4,8,13]`, `k = 5` se `2`.

### Yeh asal mein kya poochta hai

"Kya tum dekh sakte ho ki best target **hamesha ek maujooda element** hota hai, ki tumhe **chhote** numbers ko uske tak badhana hai, aur ki **sorted array ke saath sliding window** ise O(n log n) mein karta hai?"

### Ek strong approach (code karne se pehle bolo)

1. Array **sort** karo. Group ko target `nums[r]` ke barabar banane ke liye sabse sasta group **`r` se thik pehle ke elements** hain (sabse nazdeeki chhote values).
2. Window `[l, r]` ke liye, sab ko `nums[r]` tak badhane ki **cost** `nums[r] * (r - l + 1) - windowSum` hai.
3. **`r` badhao**. Jab tak `cost > k`, **`l` shrink karo**. **Sabse bada window size** track karo.
4. **Complexity:** sort O(n log n), window O(n), space O(1) extra.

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

**Window ko cost rule se zyada shrink kyun nahi karna padta:** bada `nums[right]` jodne se cost sirf badhti hai, isliye window bahut mehngi hone par hum left ka sabse chhota element hatate hain, jo cost ko sabse zyada ghatata hai.

### Candidate ne kya kiya

- **Example samjha** (2 ko 5 tak teen steps mein badhana, `k` mein kya bacha track karna) aur **sorting** aur **two pointers** ki baat ki.
- **Cost formula dhoondhne mein struggle** kiya aur kai aadhe ideas try kiye (running sum aur window size mixed), **validity check** (window kab allowed hai) par atka, aur time se aage gaya. Interviewer ne expand aur slide par guidance di.
- Sahi insight **end ke kareeb** aaya ("window expand karo, phir slide, operations calculate karo, aur current se ghatao"). Interviewer ne wrap up kiya aur bola woh solution share karega.

### Atakne se kaise bachein

1. **Chhota example haath se chalao** aur cost shabdon mein likho: "is group ko sabse bade member ke barabar banane ke liye main (sabse bada guna count) minus (current sum) deta hoon".
2. **Invariant ka naam lo:** "window ki cost `k` se zyada nahi".
3. **Prefix ya running sum** use karo taaki cost O(1) ho.
4. **Agar paanch minute atke ho to bolo aur hint maango.** Khamoshi hint se zyada kharch karti hai.

### Related problems

| Problem | Pattern |
|---|---|
| Sum at most K wala longest subarray (positive numbers) | Variable window, sum K se upar jaaye to shrink |
| Minimum window substring | Frequency map ke saath variable window |
| Longest repeating character replacement | Window valid jab `(size - maxFreq) <= k` |
| At most K flips ke saath max consecutive ones | At most K zeros wala window |

---

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| Samjha nahi paya documents model tak kaise pahunchte hain | Bolo: model sirf prompt dekhta hai. Chunk, retrieve ya batch, phir prompt |
| Chunking aur vector context cover nahi hua | Chunk size, overlap, metadata, hybrid search ke saath upar ka pipeline seekho |
| Coding problem: cost formula nahi | Teen-element example par haath se cost derive karo |
| Atke hue lambi khamoshi | Narrate karo aur paanch minute baad hint maango |
| Audio aur connection unclear | Microphone test karo aur wired internet use karo |

## Common mistakes

- LangChain ko aise maanna jaise usme data hai.
- 20,000 documents ke saath ek bada prompt.
- Fixed-size chunks jo sentences aur tables kaat dete hain.
- Documents aur queries ke liye alag embedding models.
- Metadata filter ke bina retrieval.
- Window se pehle sort karna bhoolna.
- Aisa target chunna jo array mein nahi hai.

## Practice questions (jawab dhako, zor se bolo)

1. Document model ke context mein kaise pahunchta hai?
2. Map-reduce ya retrieval: kab kaun sa?
3. News articles ke liye chunk size aur overlap chuno. Kyun?
4. Hybrid search kya hai aur kyun use karte hain?
5. Retrieval quality kaise evaluate karte ho?
6. "K increments ke baad max frequency" solve karo aur time batao.
7. Best target ek maujooda element kyun hai?
8. Sorting window ko kaam karne mein kaise madad karti hai?
9. Yeh minimum window substring se kaise alag hai?
10. Coding round mein atke ho to kya karte ho?
