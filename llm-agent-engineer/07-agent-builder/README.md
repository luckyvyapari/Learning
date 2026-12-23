# Agent builder (prompt to agent, low code)

A small learning example, not a production product. You describe an agent in plain English. It becomes a checked JSON spec, which runs with guardrails and a trace.

```text
prompt -> model proposes a spec -> code validates it -> person can edit it
       -> run loop: model picks a tool -> checks -> code calculates -> trace -> explanation
```

## Four agents

| Agent | Spec | What it does |
|---|---|---|
| Indirect tax | `agents/indirect-tax.json` | Checks the GSTIN, splits CGST and SGST or applies IGST |
| Business performance | `agents/business-performance.json` | Variance of actual against budget |
| Narration | `agents/narration.json` | Figures as sentences |
| Summary | `agents/summary.json` | Best and weakest line |

## Run

Needs [Ollama](https://ollama.com) with `llama3.2` for the demo and the page. Tests need no model.

```bash
uv venv && uv pip install -e '.[dev]'
```

```bash
.venv/bin/pytest -q
```

```bash
.venv/bin/python run_demo.py
```

```bash
.venv/bin/uvicorn agent_builder.app:app --host 127.0.0.1
```

Open `http://127.0.0.1:8000`. The page has no login, so keep it on your own computer.

## Guardrails

| Guardrail | Where |
|---|---|
| Spec can only name known tools | `AgentSpec` in `agent.py` |
| Agent can only call its own tools | `run_agent` |
| Step limit and repeated-call stop | `run_agent` |
| Numbers and GSTIN must appear in the request | `ungrounded` |
| All calculation in code | `tools.py` |
| Failure goes to a person | status `needs_review` |

## Limits

- The number check proves a value is in the request, not that it went into the right field. Swapped actual and budget would pass.
- Labels are not checked.
- If the model passes only some of the lines, the run can still say completed.
- The buyer state must be written as "state 27" in the request.
- You give the GST rate. The code does not know which rate applies to which goods.
- Narration and summary use fixed sentence templates, so they are exact but plain.
- Traces are not saved to disk.

## Interview questions

**Basic**
- *What is an agent?* A model that chooses actions (tools), sees results and repeats until done.
- *What is tool calling?* The model returns a tool name and arguments; the code runs the tool.
- *What is prompt to agent?* A plain description is turned into a spec: instructions, tools, limits.

**Moderate**
- *Why a spec and not generated code?* A spec can be validated, reviewed, versioned and limited.
- *How do you stop the model inventing numbers?* Code calculates, and inputs are matched to the request.
- *What if the model picks a wrong tool?* The allowlist blocks it, the error is recorded and fed back.

**Advanced**
- *How would you release a new agent safely?* Test set per agent, pass mark, version the spec, roll out slowly, watch traces.
- *Where do approvals go?* Before any action that cannot be undone, such as filing a return.
- *Framework or own loop?* Own loop shows the control points. LangGraph helps with saved state, branches and human approval.
- *Prompt injection?* Treat document text as data, keep tools narrow, check arguments in code, require approval for writes.
