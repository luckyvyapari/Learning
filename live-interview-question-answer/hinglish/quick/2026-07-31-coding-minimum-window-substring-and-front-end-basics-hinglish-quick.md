# Coding Round (Hinglish): Minimum Window Substring, Phir Front-End Basics: Quick Guide

Interview date: 2026-07-31. Tez revision. Poori explanation aur code: [hinglish long](../long/2026-07-31-coding-minimum-window-substring-and-front-end-basics-hinglish-long.md) | English: [quick](../../2026-07-31-coding-minimum-window-substring-and-front-end-basics/quick/2026-07-31-coding-minimum-window-substring-and-front-end-basics-quick.md)

Tags: coding-dsa, react-nextjs-frontend, javascript-typescript

## Main question
`s` ka **sabse chhota substring** return karo jisme `t` ka har character ho (duplicates ke saath). Phir chaar front-end basics.

**Ek line mein jawab:** **variable sliding window**: valid hone tak right badhao, valid rehte hue left shrink karo, `need`, `have`, `required`, `formed` track karo. **O(m + n)**.

## Algorithm chhote mein
- `need` = `t` ke counts. `required` = `t` mein distinct characters.
- `right` badhao: `have` mein jodo. Agar `have[c] === need[c]` to `formed++`.
- Jab `formed === required`: best record, `s[left]` hatao; `have` `need` se neeche gire to `formed--`; `left++`.
- Best return karo ya `""`.

## Cross questions, point to point

| # | Sawal | Chhota jawab |
|---|---|---|
| 1 | Saare substrings kyun nahi? | 100,000 ke liye bahut slow. Window linear hai |
| 2 | O(m + n) kyun? | Har pointer `s` par ek baar chalta hai |
| 3 | `formed` kab badalta hai? | Count need tak pahunche to upar. Need se neeche gire to neeche |
| 4 | Variable vs fixed window? | "Size K" fixed. "Condition ke saath min ya max length" variable |
| 5 | Semantic HTML? | Matlab wale tags. Accessibility, SEO, built-in behavior (`button`) |
| 6 | Box model? | Content, padding, border, margin. `border-box` width mein padding aur border shamil |
| 7 | Sync vs async? | Sync block karta hai. Async event loop, callbacks, promises, `async/await`. Microtasks timers se pehle |
| 8 | React, Angular, Vue? | Library vs full framework vs progressive. SEO ke liye Next.js ke saath React. Bade teams ke liye Angular. Vue narm |
| 9 | One-way vs two-way binding? | React one-way aur lift state up. Angular aur Vue two-way helpers dete hain |

## Kya galat gaya
- Shrink par `formed--` missing, isliye galat output.
- `bestLeft` store nahi kiya.
- 20 minute narrate kiya, time box se aage.
- Dry run nahi.
- Editor se code copy nahi kar paye.

## 10 second mein words
- **Window:** do pointers ke beech ki range.
- **Invariant:** jo rule har step par sach rahe.
- **Frequency map:** item se count.
- **Blocking:** baaki sab rok deta hai.
- **border-box:** width mein padding aur border shamil.

## Zor se bolne ke rules
1. Pehle brute force, phir idea.
2. Invariants likho.
3. Pehle skeleton, edge cases baad mein.
4. Ek example dry run karo.
5. Code ki local copy rakho.
6. DSA aur front-end basics dono jaano.

## Mistakes jo avoid karni hain
- Shrink karte waqt decrement nahi.
- Distinct characters ki jagah characters ginna.
- `t` ke `s` se lambe hone ka case chhodna.
- Best start record na karna.
- Button ke liye `div`.


## Candidate ne kya kaha (call se) aur farq
| Sawal | Candidate ne kya kaha | Farq / kya jodna hai |
|---|---|---|
| 1. Saare substrings kyun nahi? | Variable sliding window aur two pointers approach samjhaya | Approach sahi tha; par 20 min narration mein gaye, skeleton jaldi likhna tha |
| 2. O(m + n) kyun? | Sliding window linear pass par focus kiya | Coding time se aage nikle; har pointer sirf ek baar chalta hai yeh bolna clear rakho |
| 3. `formed` kab badalta hai? | `formed` counter aur `required` use kiya par shrink par `formed--` bhool gaya | Sabse bada bug: `have < need` par `formed--` aur `minLeft` update karna |
| 4. Variable vs fixed window? | Expand aur contract ke saath variable window sahi pehchana | Dry run karke invariants verify karna zaroori tha |
| 5. Semantic HTML? | Meaningful tags (`h1`-`h6`, `p`), accessibility aur SEO bataye | `<button>` vs `<div>` built-in keyboard behavior aur heading order jodo |
| 6. Box model? | Padding, border aur margin ka layout par asar sahi bataya | `box-sizing: content-box` vs `border-box` jodo |
| 7. Sync vs async? | Single thread, blocking, event loop, sync file example aur "thread pool" bola | Browser mein thread pool nahi; call stack ke bahar delegation aur microtask priority jodo |
| 8. React, Angular, Vue? | Library vs framework, virtual DOM, Next.js SEO sahi bataya | Vue ki fine-grained reactivity aur Angular ka change detection jodo |
| 9. One-way vs two-way binding? | One-way vs two-way binding, lifting state up, Context aur Redux cover kiya | Kaafi achha jawab; bas confidence ke saath concise rakhna tha |
