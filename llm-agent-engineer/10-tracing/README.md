# Tracing and observability

A **trace** is the record of one request. A **span** is one step inside it, with a start, an end, attributes and a parent.

```text
trace: "check invoice"
  span: agent.run
    span: llm.call        model, tokens, time
    span: tool.gst_tax    arguments, result
    span: check.grounding passed or failed
```

| Signal | Answers |
|---|---|
| Logs | What happened at this moment? |
| Metrics | How many, how slow, how costly over time? |
| Traces | What happened in this one request, step by step? |

Files: [tools and code](tools-and-code.md) · [questions](questions.md) · [explaining to clients](explain-to-client.md)

## What to record for an agent

- Trace ID, user or tenant ID (not personal data), agent name, spec version
- Model, temperature, prompt version
- Input and output tokens, cost, latency
- Each tool: name, arguments, result or error
- Each check and its result
- Final status: completed or sent to review
