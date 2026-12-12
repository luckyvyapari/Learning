# `grep` vs `glob` in Linux

## One-Line Summary

- **`glob`** matches **file and directory names/paths** (expanded by the shell or a file-finder).
- **`grep`** searches **text/content inside files** (using plain text or regular expressions).

> **Simple Hinglish Rule:**  
> **`glob`** = *kaunsi files chahiye* (file names/paths match karna).  
> **`grep`** = *files ke andar kya likha hai* (file content search karna).

---

## Side-by-Side Comparison

| Feature | `glob` | `grep` |
|---|---|---|
| **What it searches** | File & directory **names/paths** | **Lines of text** inside files (or stdin) |
| **How it runs** | Shell wildcard expansion (`bash`/`zsh`) or tools like `find`, `glob()` | Standalone CLI tool (`grep`, `rg` / ripgrep) |
| **Pattern syntax** | Wildcards (`*`, `?`, `[abc]`, `**`) | Regular Expressions (regex) or fixed strings (`-F`) |
| **Meaning of `*`** | Zero or more **any characters** in a filename | Zero or more of the **preceding character** (in regex) |
| **Default output** | List of matching file paths | Matching lines (with optional filename/line number) |

---

## Examples

### 1. `glob` (Matching File Names / Paths)

```bash
# All .log files in the current directory
ls *.log

# Single-character match (matches app1.js, app2.js, not app10.js)
ls app?.js

# Recursive match in zsh / bash (with globstar enabled)
ls src/**/*.ts

# Character class match (file1.txt, file2.txt, file3.txt)
ls file[1-3].txt
```

### 2. `grep` (Searching Inside File Contents)

```bash
# Search for "ERROR" inside app.log
grep "ERROR" app.log

# Recursive search with line numbers (-r = recursive, -n = line number)
grep -rn "TODO" src/

# Case-insensitive search (-i)
grep -i "timeout" server.log

# Regex search (-E = extended regex): lines starting with "POST" or "PUT"
grep -E "^(POST|PUT)" access.log
```

---

## Using `glob` and `grep` Together

In practice, you often combine both—`glob` selects *which files* to look at, and `grep` searches *inside* them:

```bash
# Shell expands *.log (glob), then grep searches "ERROR" inside those files
grep -n "ERROR" *.log

# Or pass a glob filter to grep's --include flag
grep -rn --include="*.ts" "useEffect" src/
```

---

## Common Gotcha: `*` Means Different Things

- In **`glob`**, `*.txt` means: *anything ending with `.txt`*.
- In **`grep`** (regex), `*` alone is invalid or means *0 or more of the previous character* (e.g., `ab*c` matches `ac`, `abc`, `abbc`). To match "anything" in regex, you write `.*`.
