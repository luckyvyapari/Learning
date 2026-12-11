# Coding Round (Hinglish): Minimum Window Substring, Phir Front-End Basics: Long Guide

English version: [long](../../2026-07-31-coding-minimum-window-substring-and-front-end-basics/long/2026-07-31-coding-minimum-window-substring-and-front-end-basics-long.md) | Quick: [hinglish quick](../quick/2026-07-31-coding-minimum-window-substring-and-front-end-basics-hinglish-quick.md)

Interview date: 2026-07-31. **Front-end / full-stack developer** role ke liye 50 minute ka **proctored screening** (camera on, ID dikhayi, screen share, online editor). Yeh front-end interview ke roop mein listed tha, lekin lagbhag **35 minute ek data-structures problem** (**minimum window substring**, sliding window) par gaye, aur sirf **chaar chhote front-end sawal** end mein aaye: semantic HTML, box model, synchronous vs asynchronous code, Angular vs React vs Vue.

Tags: coding-dsa, react-nextjs-frontend, javascript-typescript

## Guide kaise padhein
Har section mein hai **Yeh asal mein kya poochta hai** (easy words), **Ek strong answer**, aur **Candidate ne kya kiya / kya jodna chahiye**.

---

## Words jo chahiye

| Word | Easy matlab |
|---|---|
| **Sliding window** | Do pointers (`left`, `right`) jo array ya string ki range mark karte hain aur aage badhte hain |
| **Variable window** | Window badhti aur ghatti hai (size condition par depend) |
| **Fixed window** | Window hamesha same size ki |
| **Frequency map** | Item se kitni baar aaya uska map |
| **Semantic HTML** | Matlab batane wale tags use karna (`header`, `nav`, `main`, `button`) |
| **Box model** | Content, padding, border, margin: har element ka size kaise bante hai |
| **Blocking** | Code jo khatam hone tak baaki sab rok deta hai |

---

## Part 1: Setup aur rules

Interviewer ne **poore time camera on**, **ID dikhana**, coding ke dauraan **screen sharing**, aur end mein **executable solution** maanga. Ek shared online editor mein sawal tha. **Ek fixed time box dimaag mein rakho** (yahan coding ke liye lagbhag 20 minute). Candidate ne lagbhag 8 minute padhne aur samjhane mein lagaye aur coding time se aage chali gayi.

---

## Part 2: Coding sawal

> Strings `s` aur `t` (lengths `m` aur `n`) diye gaye hain, `s` ka **minimum window substring** return karo jisme **`t` ka har character, duplicates ke saath** ho. Agar nahi hai to empty string return karo. Characters upper aur lower case hain (case-sensitive). Lengths 100,000 tak.

Example: `s = "ADOBECODEBANC"`, `t = "ABC"` se `"BANC"` milta hai. `s = "a"`, `t = "a"` se `"a"`. `s = "a"`, `t = "aa"` se `""`.

### Yeh asal mein kya poochta hai

"Kya tum **variable sliding window** pehchan sakte ho, **required counts** sahi track kar sakte ho, aur har substring check karne se bach sakte ho (jo 100,000 ke liye bahut slow hota)?"

### Ek strong approach (code karne se pehle yeh bolo)

1. **Brute force:** har substring check, O(m squared) ya zyada. 100,000 ke liye bahut slow.
2. **Idea:** window ko **right** mein badhao jab tak woh **valid** na ho (saare zaroori characters enough counts ke saath), phir valid rehte hue **left se shrink** karo smallest dhoondhne ke liye. Best record karo. Aage badho.
3. **State:**
   - `need`: `t` ka frequency map.
   - `have`: current window ka frequency map.
   - `required`: `t` mein **distinct** characters ki sankhya.
   - `formed`: kitne distinct characters ke paas abhi window mein **enough** count hai.
4. **`formed` ka rule:** jab `have[c]` exactly `need[c]` **tak pahunche** to badhao. Jab character hatane se `have[c]` `need[c]` se **neeche** gire to ghatao.
5. **Complexity:** har pointer `s` par ek baar chalta hai, isliye **O(m + n) time**, O(k) space (k = distinct characters).

### Solution

```js
function minWindow(s, t) {
  if (!s || !t || s.length < t.length) return "";

  const need = new Map();
  for (const c of t) need.set(c, (need.get(c) || 0) + 1);

  const required = need.size;   // distinct characters needed
  let formed = 0;               // distinct characters satisfied
  const have = new Map();

  let left = 0, bestLen = Infinity, bestLeft = 0;

  for (let right = 0; right < s.length; right++) {
    const c = s[right];
    have.set(c, (have.get(c) || 0) + 1);
    if (need.has(c) && have.get(c) === need.get(c)) formed++;

    while (formed === required) {                 // window is valid: try to shrink
      if (right - left + 1 < bestLen) {
        bestLen = right - left + 1;
        bestLeft = left;
      }
      const lc = s[left];
      have.set(lc, have.get(lc) - 1);
      if (need.has(lc) && have.get(lc) < need.get(lc)) formed--;
      left++;
    }
  }
  return bestLen === Infinity ? "" : s.slice(bestLeft, bestLeft + bestLen);
}

// quick tests
console.log(minWindow("ADOBECODEBANC", "ABC")); // "BANC"
console.log(minWindow("a", "a"));               // "a"
console.log(minWindow("a", "aa"));              // ""
```

### Candidate ne kya achha kiya

- **Case sensitivity ke baare mein poochha** aur constraints padhe.
- Sahi idea ka naam liya: **do pointers aur frequency map ke saath variable sliding window**, aur expand phir contract samjhaya. Interviewer ne kaha **"aapka approach sahi hai, coding shuru karo."**
- `t` ke liye **map**, **`formed` counter**, distinct characters ki sankhya ke roop mein `required`, aur `minLength` aur `minLeft` variables use kiye.

### Kya kamzor raha

- **`formed` ka decrement missing:** shrink karte waqt, jab left character ka count need se neeche gira to usne `formed` ghataya nahi. Iske bina window kabhi "valid" hona band nahi karti, aur jawab galat aata hai. Usne end ke kareeb ise dekha ("form minus minus nahi hai") lekin time khatam ho gaya. **Yeh is problem ka sabse aam bug hai. Rule yaad karo: add mein counts need tak pahunchne par increment; remove mein counts need se neeche girne par decrement.**
- Behtar window milne par **`minLeft` set nahi hua** (answer string nahi ban saki).
- **Typing speed aur narration ka mel:** candidate ne lagbhag 20 minute poora logic bolte hue guzaare. Plan tay hone ke baad kam bolo, **pehle skeleton code karo**, phir bharo.
- **Dry run:** coding ke baad example ko kagaz par trace karo. `"ADOBECODEBANC"` par do minute ka dry run missing decrement pakad leta.
- Execution ne sahi output nahi diya, aur interviewer ne **script bhejne** ko kaha (editor ne copy block kiya). **Apni copy taiyaar rakho jo hisson mein paste ho sake.**

### Related problems (same pattern)

| Problem | Window type | Key idea |
|---|---|---|
| Bina repeat characters ka longest substring | Variable | `left` ko repeat character ki last position ke aage le jao |
| At most K distinct wala longest substring | Variable | Distinct count K se zyada ho to shrink |
| String mein permutation | Fixed (`t` ka size) | Window slide karte hue counts compare |
| Size K ka maximum sum subarray | Fixed | Naya element jodo, purana ghatao |
| Sum kam se kam S wala minimum size subarray | Variable | Jab tak sum kam se kam S rahe shrink |

**Fixed aur variable kaise pehchanein:** agar sawal "size K ka" kehta hai to window fixed hai. Agar "condition satisfy karne wali minimum ya maximum length" kehta hai to window variable hai.

---

## Part 3: Front-end sawal (zor se bolkar jawab)

### Cross Question 1: "Semantic HTML kya hai aur kyun use karein?"

**Candidate ne kya jawab diya:** Candidate ne semantic HTML ko meaningful tags (jaise `h1` se `h6`, `p` wagairah) use karne ki best practice bataya, aur iske fayde mein accessibility aur SEO ginaye.

**Ek strong answer:** har jagah `div` aur `span` ki jagah **matlab batane wale tags** use karna (`header`, `nav`, `main`, `section`, `article`, `footer`, `button`, `label`, `h1` se `h6`). **Kyun:** **accessibility** (screen readers aur keyboard navigation structure use karte hain), **SEO** (search engines page ke hisse samajhte hain), **maintainability**, aur **free built-in behavior** (`<button>` focusable hai aur Enter aur Space se kaam karta hai; clickable `div` nahi).

**Farq / kya jodna hai:** Accessibility aur SEO sahi the; `<button>` vs `<div>` ka built-in keyboard/focus behavior aur proper heading order (ek `h1`, phir sequence mein) jodna chahiye.

### Cross Question 2: "Box model kya hai? Padding, border aur margin layout ko kaise affect karte hain?"

**Candidate ne kya jawab diya:** Candidate ne padding, border aur margin ke layout par asar ko sahi describe kiya.

**Ek strong answer:** har element ek box hai jo andar se bahar **content, phir padding, phir border, phir margin** se bana hai.
- **Padding:** border ke **andar** ki jagah, content aur border ke beech (background isme dikhta hai).
- **Border:** padding ke aas-paas ki line.
- **Margin:** border ke **bahar** ki jagah, doosre elements ko door dhakelti hai (transparent, aur siblings ke **vertical margins collapse** ho sakte hain).
- **`box-sizing`:** `content-box` (default) mein `width` **sirf content** hai, isliye padding aur border total width mein **judte** hain. **`border-box`** mein `width` mein **padding aur border shamil** hain, jo layout math aasaan banata hai. Zyadatar projects `* { box-sizing: border-box; }` set karte hain.

**Farq / kya jodna hai:** Padding, border aur margin sahi the; **`box-sizing: content-box` vs `border-box`** (jo aksar follow-up hota hai) jodna baaki tha.

### Cross Question 3: "JavaScript mein synchronous vs asynchronous programming?"

**Candidate ne kya jawab diya:** Candidate ne JS ko single-threaded bataya, synchronous blocking samjhaya, aur async ke liye event loop, delegation aur sync file read ka example diya (saath mein "thread pool ko assign" phrase use kiya).

**Ek strong answer:**
- **Synchronous:** ek statement ke baad doosra, har ek khatam hone tak **block** karta hai (`fs.readFileSync`, lamba loop).
- **Asynchronous:** task shuru karo (timer, network, file read) aur **aage badho**. Result baad mein **callback, promise ya `async/await`** se aata hai.
- **Kaise:** JavaScript **ek thread** par **event loop** ke saath chalta hai. Slow kaam browser ya runtime (ya Node mein libuv) sambhalta hai, phir uska callback **queue** mein intezaar karta hai. Loop queued callbacks tab chalata hai jab **call stack khali** ho, **promise callbacks (microtasks) timer callbacks (macrotasks) se pehle**.
- **Kyun matter karta hai:** main thread mein blocking call **UI freeze** karta hai ya **Node mein saari requests rok deta hai**.

**Farq / kya jodna hai:** Core concept achha tha; "thread pool" Node ke file/DNS work ke liye sahi hai lekin browser ke liye nahi — wahan "call stack ke bahar runtime/browser sambhalta hai, phir queue mein aata hai" aur microtasks vs macrotasks order jodo.

### Cross Question 4: "Angular vs React vs Vue: farq, aur kab kaun sa chunein?"

**Candidate ne kya jawab diya:** Candidate ne React ko library aur Angular/Vue ko frameworks bataya, virtual DOM, SEO ke liye Next.js, one-way vs two-way binding, lifting state up aur Context/Redux ka zikr kiya.

| | React | Angular | Vue |
|---|---|---|---|
| Kind | **Library** (sirf UI) | **Full framework** (routing, forms, HTTP, DI built in) | **Progressive framework**, dono ke beech |
| Language | JavaScript ya TypeScript, JSX | Default mein **TypeScript** | JavaScript ya TypeScript, single-file components |
| Data flow | **One-way** (parent se child) | One-way, **two-way binding** available (`ngModel`) | One-way, inputs par two-way ke liye `v-model` |
| Rendering | Virtual DOM | Change detection ke saath real DOM | Fine-grained reactivity ke saath virtual DOM |
| Learning curve | Chhota core, kai choices | Steep, opinionated | Narm |

**Chunna (ek strong answer):** **Next.js ke saath React** jab SEO, bada ecosystem aur flexible team chahiye (blogs, marketing, apps). **Angular** **bade enterprise teams** ke liye jo ek consistent structure chahte hain. **Vue** **chhoti se mid teams** ke liye jo narm curve chahti hain. **Private dashboard** ko SEO nahi chahiye, isliye kisi mein bhi plain client rendering theek hai.

**Farq / kya jodna hai:** Jawab kaafi solid tha; "pakka nahi" kehne ki jagah Vue ki fine-grained reactivity aur Angular ka change detection confidence se bolna chahiye.

---

## Kya behtar karein (is interview se)

| Pal | Behtar kadam |
|---|---|
| Sahi plan se galat output | Pehle side mein **invariants** likho (`formed` kab badhta aur ghatta hai) |
| Typing se pehle lamba narration | 3 minute mein plan tay karo, phir chhote comments ke saath chupchaap code karo |
| Dry run nahi | Chalane se pehle ek example trace karo |
| Time box se aage nikle | Pehle skeleton aur core loop code karo, edge cases baad mein |
| Code copy nahi kar paye | Local editor rakho aur hisson mein paste karo |
| Front end ki ummeed thi, DSA mila | Dono ke liye taiyaar raho: roz ek DSA pattern aur front-end checklist |

## Common mistakes

- Shrink karte waqt **`formed` decrement** bhoolna.
- `formed` ko **distinct** characters ki jagah characters se gina.
- Har step par `have[c] >= need[c]` compare karna (`formed` do baar ginta hai).
- `t` ke `s` se lambe hone ko na sambhalna.
- `bestLeft` record na karna.
- Variable windows ko fixed maanna.
- Buttons ke liye `div` use karna.
- Margin aur padding mix karna.

## Practice questions (jawab dhako, zor se bolo)

1. Minimum window substring teen sentences mein samjhao, phir code karo.
2. `for` ke andar `while` hone par bhi time O(m + n) kyun hai?
3. `formed` kab badhta hai, aur kab ghatta hai?
4. Variable ya fixed window: kaise pehchante ho?
5. Longest substring without repeating characters solve karo.
6. `box-sizing: border-box` kya badalta hai?
7. Paanch semantic tags aur ek accessibility fayda batao.
8. Blocking call UI kyun freeze karta hai?
9. React vs Angular vs Vue: blog aur internal dashboard ke liye chuno.
10. Lifting state up kya hai?
