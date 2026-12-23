# Model routing

Send each request to the cheapest model that can do it well.

| Method | How | Trade-off |
|---|---|---|
| Rules | By task type or size | Simple, not adaptive |
| Cascade | Small model first; big model if a check fails | Saves money; hard cases are slower |
| Classifier | A small model predicts difficulty | Needs training data |
| Fallback | Other provider on error or timeout | Behaviour may differ |

Code: [router.py](router.py) (fake models, made-up prices).

```text
cost per request = small cost + (escalation rate x big cost)
cascade is cheaper only if escalation rate < 1 - small cost / big cost
```

## Questions

**Basic:** *Why route?* Lower cost and latency without losing accuracy.

**Moderate:** *When to escalate?* When a check in code fails. A model's own confidence is a weak signal.

**Moderate:** *What to send the big model?* The task and what failed, not the wrong values, or it may copy them.

**Advanced:** *How to prove it works?* Same test set for small only, big only and cascade: accuracy, wrong accepts, cost, p95.

**Advanced:** *A new cheaper model appears?* Run the same test set, change configuration, keep rollback.
