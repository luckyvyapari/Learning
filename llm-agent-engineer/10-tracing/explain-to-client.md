# How the product traces and explains each result

For client teams. No technical background needed.

## In one line

Every result comes with a record of **what went in, what was done, what was checked, and why the result came out**.

## What a trace records

| Recorded | Question it answers |
|---|---|
| Trace ID and time | Which run was this? |
| Agent name and version of instructions | Who did it, under which rules? |
| Input | What did it get? |
| Each step: tool, values used, output | What did it do? |
| Each check: passed or failed | How do we know the values are right? |
| Model used, time taken, cost | How was it produced? |
| Final status | Completed, or sent to a person? |

## Who does what

- The **model** reads the request and chooses a step.
- **Code** does the calculation and the checks.
- A **person** decides when the system is not sure.

So a tax amount is never a number the model made up: it is calculated by code, and the values fed to the calculation must appear in your input.

## Example

Request: "Supplier 29ABCDE1234F1ZW sells goods worth 100000 at 18 percent to a buyer in state 29."

Explanation shown to you:

1. The supplier state (29) is the same as the buyer state (29), so this is a sale within one state.
2. Tax is split into CGST 9,000 and SGST 9,000.
3. Total is 1,18,000.

If the GSTIN check digit is wrong, the result is **not** produced. It is sent to review with the reason.

This is the full design. The small example in [agent builder](../07-agent-builder/README.md) records only the input, steps, tool values, outputs, time and status.

## Questions clients ask

**Can the same input give a different result?** The model may choose steps differently. The calculation for the same values is always the same. The trace shows which happened.

**Can you prove where a number came from?** Yes. Each value is matched to the input, and the step that used it is in the trace.

**What if it is wrong?** Open the trace, find the failing step, fix the rule or the data, add the case to the test set.

**Who can see traces?** Only people you allow. Traces can hold business data, so set access, masking and a retention period.

**Do you store the model's private reasoning?** We store actions, values and checks. A model's own explanation is not proof, so results do not rely on it.
