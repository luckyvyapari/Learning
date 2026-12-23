# Tracing questions

## Basic

**What is the difference between a log and a trace?** A log is one event. A trace joins all steps of one request with parents and timings.

**What is a span?** One step: name, start, end, attributes, status, parent.

**Why do LLM apps need tracing?** The same input can take different paths. The trace shows the path, cost and failure point.

## Moderate

**What would you record for a tool call?** Name, arguments, result or error, time, and whether it was allowed.

**How do traces help evaluation?** A failed trace becomes a test case. Scores can be stored against the trace ID.

**How do you keep personal data safe?** Mask before saving, restrict access, set a retention period, do not record secrets.

**How does a trace ID move between services?** In request headers (`traceparent` in the W3C standard).

## Advanced

**Traces are too many and costly. What do you do?** Sample normal ones, keep all errors and slow ones (tail sampling), keep metrics for everything.

**How do you prove why a result was produced, months later?** Store inputs, spec version, prompt version, model version, tool values and checks. Keep records unchangeable for the required period.

**Can the same result be reproduced?** Code steps yes. Model steps maybe not, even at temperature 0, so save the model output itself.

**What would you alert on?** Error rate, review rate, cost per request, p95 latency, rise in failed checks.
