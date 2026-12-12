# 02. Prompt & Context Engineering

## Prompt Engineering vs Context Engineering

- **Prompt Engineering:** Writing clear instructions, roles, constraints, and examples for a single LLM call.
- **Context Engineering:** Designing what information enters the model's context window across turns—retrieving the right docs, trimming/compacting history, formatting tool results, and keeping signal-to-noise high.

## High-Signal Prompt Structure

1. **Role & Objective:** What the model is doing and what "done" looks like.
2. **Rules & Constraints:** Hard boundaries (e.g., "Answer only from provided context; if missing, say `I don't know`").
3. **Output Format:** Exact JSON schema or markdown structure.
4. **Examples (Few-Shot):** 2–5 concrete input/output pairs—especially effective for edge cases and tone.
5. **Dynamic Input / Context:** Placed **after** static instructions so prefix caching works.

## Reasoning Patterns

- **Zero-shot:** Direct instruction. Best for simple classification or frontier models on clear tasks.
- **Few-shot:** Include examples. Dramatically improves format adherence and edge-case accuracy.
- **Chain-of-Thought (CoT):** Ask the model to reason step by step before giving the final answer (or use reasoning models). Keep reasoning separate from user-facing output if needed.

## Managing Long Contexts

- **Compaction / Summarization:** Summarize older conversation turns into structured state rather than keeping raw logs forever.
- **Tool Output Truncation:** Never dump megabytes of raw API/file output into context; slice, filter, or summarize first.
- **Lost in the Middle:** Models attend best to the beginning and end of long prompts. Put critical instructions at the top and key constraints/questions near the end.

## Prompt Injection Defense

- **Direct Injection:** User tries to override system instructions ("Ignore previous instructions...").
- **Indirect Injection:** Malicious instructions hidden inside retrieved web pages, emails, PDFs, or tool outputs.
- **Mitigations:**
  - Treat all retrieved/external text as **untrusted data**, never instructions.
  - Separate system instructions from user/data blocks with clear delimiters.
  - Enforce **least privilege** on tools (never let an untrusted-data-reading step directly execute destructive actions without confirmation or policy checks).
