# How I write a service maintenance document

A template for any small service. Use placeholders such as `<project-folder>`, `<domain>` and `<user>`. Do not put company names, host names, real paths, people's names or secrets in a shared copy.

## Outline

1. **Introduction:** what the service does, in two or three lines. Importance and owners.
2. **Requirements:** the problem it solves and a table of features with their endpoints.
3. **Technical details**
   - Files and folders (table: path, content)
   - Database
   - Dependencies: internal, external libraries, external APIs
   - Minimum requirements
4. **How it works:** the request path, step by step.
5. **Tips and FAQ:** mistakes people really make.
6. **Maintenance:** one section per task.

## Pattern for each maintenance task

| Part | Question it answers |
|---|---|
| Check and expected value | How do I know there is a problem? |
| Problem | What is wrong, in one line? |
| How to do | Exact commands, one step each |
| How to verify | A command and the result that means success |
| Rollback | How do I go back if it breaks? |

## Example

### Disk usage

Expected: below 80 percent.

**Problem:** the disk is almost full.

**How to do**

```bash
df -h /
```

```bash
sudo journalctl --vacuum-time=7d
```

**How to verify:** run `df -h /` again. `Use%` must be lower than before.

## Writing rules

- Short sentences, one action per step, simple English.
- Make a backup before any change that replaces or deletes.
- Put a warning before a risky step, not after it.
- Explain unusual command parts in a small table.
- After every update, test the application itself, not only the package list.
- Update the document in the same week as the change.
