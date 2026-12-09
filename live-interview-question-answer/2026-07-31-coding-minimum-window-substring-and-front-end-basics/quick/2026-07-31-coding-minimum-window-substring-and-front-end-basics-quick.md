# Coding Round: Minimum Window Substring, Then Front-End Basics: Quick Guide

Interview date: 2026-07-31. Fast revision. Full explanation and code: [2026-07-31-coding-minimum-window-substring-and-front-end-basics-long.md](../long/2026-07-31-coding-minimum-window-substring-and-front-end-basics-long.md).

Tags: coding-dsa, react-nextjs-frontend, javascript-typescript

## Main question
Return the **smallest substring of `s` containing every character of `t`** (with duplicates). Then four front-end basics.

**Answer in one line:** **variable sliding window**: grow right until valid, shrink left while valid, track `need`, `have`, `required`, `formed`. **O(m + n)**.

## Algorithm in short
- `need` = counts of `t`. `required` = distinct characters in `t`.
- Move `right`: add to `have`. If `have[c] === need[c]` then `formed++`.
- While `formed === required`: record best, remove `s[left]`; if `have` falls below `need` then `formed--`; `left++`.
- Return best or `""`.

## Cross questions, point to point

| # | Question | Short answer |
|---|---|---|
| 1 | Why not check all substrings? | Too slow for 100,000. Window is linear |
| 2 | Why O(m + n)? | Each pointer moves across `s` once |
| 3 | When does `formed` change? | Up when count reaches need. Down when it falls below need |
| 4 | Variable vs fixed window? | "Size K" is fixed. "Min or max length with a condition" is variable |
| 5 | Semantic HTML? | Tags with meaning. Accessibility, SEO, built-in behavior (`button`) |
| 6 | Box model? | Content, padding, border, margin. `border-box` makes width include padding and border |
| 7 | Sync vs async? | Sync blocks. Async uses event loop, callbacks, promises, `async/await`. Microtasks before timers |
| 8 | React, Angular, Vue? | Library vs full framework vs progressive. React with Next.js for SEO. Angular for big teams. Vue gentle |
| 9 | One-way vs two-way binding? | React one-way and lift state up. Angular and Vue offer two-way helpers |

## What went wrong
- Missing `formed--` on shrink, so wrong output.
- Did not store `bestLeft`.
- Narrated for 20 minutes, ran past the time box.
- No dry run.
- Could not copy code out of the editor.

## Words in 10 seconds
- **Window:** range between two pointers.
- **Invariant:** rule that stays true each step.
- **Frequency map:** item to count.
- **Blocking:** stops everything else.
- **border-box:** width includes padding and border.

## Say-it-aloud rules
1. Brute force first, then the idea.
2. Write the invariants.
3. Skeleton first, edge cases after.
4. Dry run one example.
5. Keep a local copy of the code.
6. Know both DSA and front-end basics.

## Mistakes to avoid
- No decrement when shrinking.
- Counting characters, not distinct characters.
- Missing the `t` longer than `s` case.
- Not recording the best start.
- `div` as a button.
