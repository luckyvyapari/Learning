# 01. Harness Architecture & The Core Loop

## 1. What Is an Agent Harness?

An LLM by itself is stateless and can only take text in and emit text out. It cannot read files, query databases, run tests, remember yesterday's session, or enforce security.

The **agent harness** is the runtime software wrapping the model that turns text generation into reliable action.

### Wrapper vs Workflow vs Agent

| Level | How It Works | When to Use |
|---|---|---|
| **Prompt Wrapper** | Single LLM call with context pasted in | Simple summarization, formatting, one-shot Q&A |
| **Guided Workflow / Pipeline** | Fixed deterministic steps (`retrieve -> validate -> format`) with conditional branches (e.g., LangGraph) | High-compliance tasks (finance, legal) where traceability and predictability matter |
| **Agent (Model + Harness)** | Model dynamically picks tools and next steps in a loop until done or a limit is hit | Open-ended coding, debugging, research, multi-step investigation |

---

## 2. The 12 Core Components of a Production Harness

| Component | Responsibility | Concrete Example |
|---|---|---|
| **1. Prompt Builder** | Assembles system rules, memory, history, and tool schemas | Static prefix first (for KV/prefix caching), dynamic turn last |
| **2. Model Client** | Calls provider APIs with streaming, timeouts, retries, fallbacks | Primary frontier model + fast model for sub-tasks |
| **3. Tool Registry & Schemas** | Typed, minimal tools the model can invoke | `read_file`, `edit_file`, `grep`, `run_shell`, MCP tools |
| **4. Execution Loop** | Parses tool calls, executes them, feeds results back | Runs until final answer OR step/token/cost/time cap |
| **5. Permission Layer** | Decides auto-allow vs ask-user vs hard-deny | Read-only auto-allowed; delete/deploy requires confirmation |
| **6. Sandbox** | Isolates tool execution so mistakes/injections can't escape | Container/dir lock, no secrets in env, no outbound network |
| **7. Context Manager** | Keeps prompt under token budget & signal-to-noise high | Slice huge tool outputs, compact/summarize old turns |
| **8. Memory** | Persists facts across turns (short-term) and sessions (long-term) | Project rules file + session state + user preferences DB |
| **9. Verification / Hooks** | Runs deterministic checks after actions | Auto-run linter, type-check, unit tests after file edits |
| **10. Sub-Agents** | Delegates noisy/isolated subtasks to separate contexts | Research sub-agent searches 30 files, returns 10-line summary |
| **11. State & Checkpoints** | Saves run state for pause, resume, retry, and undo | Step checkpoints / git diff rollback |
| **12. Observability & Evals** | Records traces, tokens, latency, errors; runs regression suites | Golden-task eval harness run in CI before every release |

---

## 3. How the Core Loop Works

```text
User Request
   |
   v
1. Build Prompt (static system rules + memory + history + tool schemas)
   |
   v
2. Call Model API (stream tokens)
   |
   +--> [Final Text Answer] --> Return to User (Loop Stops)
   |
   +--> [Tool Call Request]
           |
           v
        3. Check Permissions (allow / ask user / deny)
           |
           v
        4. Execute in Sandbox (with timeout & output cap)
           |
           v
        5. Verify / Run Hooks (optional: lint, test, validate schema)
           |
           v
        6. Append Result to History (compact if near token budget)
           |
           +--> Check Limits (max_steps, max_tokens, max_cost, timeout)
                   |--> Under limit: Go to Step 1
                   |--> Hit limit: Stop safely & report partial progress
```

---

## 4. Harness vs Sandbox (Common Interview Distinction)

They are **not** alternatives:
- **Harness** = the **entire control plane** around the model (loop, tools, memory, permissions, retries, observability, evals). It decides *what* runs.
- **Sandbox** = **one containment layer inside the harness** (container, VM, chroot, restricted directory) with no secrets, limited filesystem, limited network, and CPU/memory/time caps. It limits *what damage* a command or generated code can do.

---

## 5. Context Management & Compaction

Long agent runs easily blow past context limits or suffer from attention degradation ("lost in the middle"):
- **Lazy loading:** Search (`grep`/`glob`) and read targeted line ranges instead of dumping whole files or repos.
- **Output truncation:** Cap or summarize large stdout/API responses before appending to history.
- **Compaction:** When token usage crosses a threshold, summarize older turns into a structured state snapshot while keeping recent turns and core rules intact.
- **Prefix stability:** Keep system prompt and tool definitions unchanged at the top so provider **prompt caching** cuts TTFT and cost.

---

## 6. Three Meanings of "Harness" in AI Engineering

| Term | Meaning | Example |
|---|---|---|
| **Agent Harness** | Runtime loop, tools, permissions, and context around a model | Coding agent CLI, customer-support agent |
| **Evaluation Harness** | Script/runner that executes a model or agent on golden tasks and scores results | Running 100 benchmark tasks in CI and tracking pass rate & cost |
| **Test Harness** | Traditional software test runner/fixtures | Unit/integration test suite with mock DB |

---

## 7. Common Harness Mistakes

- **Too many tools:** Giving 40 overlapping tools confuses tool selection. Keep tools minimal, orthogonal, and clearly named.
- **Unbounded loops:** No `max_steps` / `max_cost` / `timeout` leads to infinite retry loops and runaway bills.
- **No verification step:** Letting a coding agent declare "done" without running tests or linters.
- **Prompt-only security:** Relying on "please don't leak data" in the system prompt instead of enforcing least privilege inside the tools.
- **Zero observability:** Without per-step traces (tool args, outputs, tokens, latency), debugging agent failures is guesswork.
