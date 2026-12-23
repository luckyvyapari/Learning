# LLM applications

```text
input -> validate -> (retrieve) -> prompt -> model -> validate output -> store -> feedback -> test set
```

## Example designs (practice ideas)

| App | Model does | Code does | Measure |
|---|---|---|---|
| Job description keywords | Finds skills and their level | Normalises names, removes duplicates | Precision and recall of skills |
| Profile and job match | Explains the fit | Scores overlap, applies hard filters | Ranking against human choice |
| Interview question drafts | Writes questions from keywords | Removes repeats, checks format | Human rating |
| Invoice triage | Reads fields | Checks and decides | Field accuracy, wrong accepts |

Code: [keywords.py](keywords.py), a keyword extractor with output validation. The model part is a stand-in.

## Questions

**Basic**
- *Token?* A piece of text the model reads and writes. Cost and limits count tokens.
- *Temperature?* Randomness. Low for extraction.
- *System and user prompt?* Rules; then the request.

**Moderate**
- *Reliable JSON?* Schema-constrained output, validate, retry with the error.
- *RAG or fine-tuning?* RAG for facts that change; fine-tuning for style or a fixed task.
- *Cut cost?* Smaller model, shorter prompt, caching, batch.

**Advanced**
- *Prompt injection?* Untrusted text is data; limit tools; check actions in code; approval for writes.
- *Going to production?* Test set, time limits, retries, fallback, rate limits, tracing, cost alerts, feedback.
- *Wrong answer reaches a user?* Stop or roll back, find the trace, fix, add to the test set, tell the affected people.
