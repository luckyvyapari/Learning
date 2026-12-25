# LLM internals, ML basics, Python and SQL

## Transformers and serving

**How do Transformers work, and why is attention important?**
Tokens become embeddings plus position information. Self-attention lets each token weigh the others, followed by feed-forward layers with residuals and normalization. Attention captures long-range context and runs in parallel. Encoder-only (BERT), decoder-only (GPT), encoder-decoder (T5).

**Why divide attention scores by the square root of d_k?**
Dot products grow in variance with d_k. Large values push softmax to near one-hot, giving tiny gradients. Scaling keeps variance near 1.

**Why LayerNorm rather than BatchNorm?**
LayerNorm normalizes across features of one token, so it does not depend on batch size or sequence length and behaves the same in training and inference.

**How does the KV cache work, and what limits it?**
It stores past keys and values so each new token does not recompute them. Memory grows with layers, key-value heads, head size, sequence length and concurrent requests.

**Trade-offs of 4-bit quantization?**
About a quarter of fp16 memory and often faster; some quality loss that depends on method and task. Evaluate on your own data.

**GPU memory to fine-tune a 7B model: full vs LoRA?** (rough estimates)
Weights in fp16 are about 14 GB. Full fine-tuning with gradients and Adam states needs several times that, often 70-110 GB. LoRA in fp16 about 16-24 GB. QLoRA (4-bit) about 6-12 GB. Depends on batch and sequence length.

**Design serving for a 70B model for 2,000 users.**
Ask for concurrency and tokens per request first. Weights about 140 GB in fp16, 70 GB in 8-bit. KV cache is about 0.33 MB per token for a Llama-style 70B in fp16, so 200 concurrent 4k-token requests need about 260 GB. Use vLLM or TensorRT-LLM with continuous batching, multi-GPU, streaming, autoscaling, load test.

**LoRA, QLoRA, DPO?**
LoRA trains small low-rank adapters. QLoRA does that over a 4-bit base model. DPO trains on preferred vs rejected answer pairs.

**Training loss becomes NaN after 2,000 steps.**
Find the step and batch. Check learning rate, gradient explosion (clip), mixed-precision overflow, bad data (empty labels), log(0) or divide by zero. Resume from a checkpoint and test one change.

## ML basics

**Traditional ML vs deep learning?** ML uses hand-made features and suits tabular, smaller data. Deep learning learns features and suits text, images, audio with more data and compute.

**Supervised, unsupervised, reinforcement?** Labelled examples (spam filter); find structure without labels (customer clustering); learn actions from reward (game agent).

**SVM and the kernel trick?** SVM finds the maximum-margin boundary. A kernel computes similarity in a higher-dimensional space without building it, so non-linear data becomes separable.

**KNN: is there training?** No real training; it stores the data and votes among the k nearest points at prediction time. Scale features; prediction is slow on big data.

**Stemming vs lemmatization?** Stemming chops suffixes by rule (fast, rough). Lemmatization uses vocabulary and part of speech to get the dictionary form. Use lemmas when meaning matters.

**Precision, recall, F1, ROC-AUC?** Precision = TP/(TP+FP). Recall = TP/(TP+FN). F1 = harmonic mean of both. ROC-AUC = ranking quality across thresholds; prefer PR-AUC when positives are rare.

**MSE vs RMSE?** MSE is the mean of squared errors. RMSE is its square root, in the target's units. Both punish large errors.

**Bias vs variance?** High bias underfits; high variance overfits. Tune complexity, regularize, add data, cross-validate.

**Imbalanced data?** Right metric, class weights, resampling or SMOTE on the training split only, threshold tuning.

**Missing values and outliers?** Find why they are missing; drop or impute, add a missing flag. Check outliers for errors; cap, transform or use robust models. Fit all of this on training data only.

## Python, APIs, data

**Decorators?** A function that wraps another to add behaviour (logging, auth, retry). Use `functools.wraps`.

**Generators?** Use `yield` to produce values one at a time, saving memory; useful for token streaming.

**GIL and asyncio?** In standard CPython the GIL lets one thread run Python bytecode at a time (free-threaded builds exist from 3.13). Use asyncio for I/O-bound work, processes for CPU-bound work.

**FastAPI vs Flask?** FastAPI: ASGI, async, Pydantic validation, dependency injection, OpenAPI docs. Flask: minimal WSGI, mature, flexible. FastAPI fits streaming model APIs.

**REST methods?** GET read, POST create, PUT replace, PATCH partial update, DELETE remove. GET, PUT and DELETE are idempotent; POST is not by default.

**Design a resume-matching and ranking system.**
Parse resumes and jobs into structured fields, hard filters (location, required skills), hybrid retrieval, rerank, explain each score, test for bias, keep a human decision.

**Even and odd numbers; prime check; remove duplicates.**

```python
def split_even_odd(nums):
    return [n for n in nums if n % 2 == 0], [n for n in nums if n % 2]

def is_prime(n):
    if n < 2:
        return False
    return all(n % d for d in range(2, int(n ** 0.5) + 1))

def dedupe(items):  # keeps order; items must be hashable
    return list(dict.fromkeys(items))
```

**Pandas groupby, merge, filter, aggregate?**

```python
(orders[orders["status"] == "paid"]
 .merge(customers, on="customer_id", how="left")
 .groupby("country", as_index=False)
 .agg(revenue=("amount", "sum"), orders=("order_id", "count")))
```

**Find and remove duplicate rows (SQL, MySQL 8).**

```sql
SELECT email, COUNT(*) FROM users GROUP BY email HAVING COUNT(*) > 1;

DELETE FROM users WHERE id IN (
  SELECT id FROM (
    SELECT id, ROW_NUMBER() OVER (PARTITION BY email ORDER BY id) AS rn
    FROM users
  ) t WHERE rn > 1
);
```

**Slowly Changing Dimension (SCD)?** Handles attribute changes in a warehouse. Type 1 overwrites, Type 2 adds a new row with validity dates (keeps history), Type 3 keeps a previous-value column.

**Preprocess a dataset and train a basic model.** Split first, then a scikit-learn `Pipeline` (impute, encode, scale, model), cross-validate, report a metric that fits the problem, explain the model choice.
