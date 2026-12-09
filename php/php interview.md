# PHP Interview Notes (Hinglish)

---

## Q1. `static` vs `self` me kya difference hai?

**Short answer:**
- `self` = jis class me code **likha hai**, wahi class. (compile time pe fix)
- `static` = jis class ne method **call kiya**, wo class. (runtime pe decide) — ise **Late Static Binding** bolte hain.

### Example

```php
class Animal {
    public static function create() {
        return new self();    // hamesha Animal
    }
    public static function createStatic() {
        return new static();  // jo class call kare wo
    }
}

class Dog extends Animal {}

get_class(Dog::create());        // Animal  (self ne parent pakda)
get_class(Dog::createStatic());  // Dog     (static ne child pakda)
```

### Difference

| Point | `self` | `static` |
|---|---|---|
| Kiska reference | Jaha code likha wo class | Jisne call kiya wo class |
| Kab decide | Compile time | Runtime |
| Child override | Child ka nahi dikhta | Child ka dikhta hai |
| Use | Constants, fixed class | Factory, child-aware code |

**Yaad rakho:** `self` = "main kaha likha gaya", `static` = "mujhe kisne bulaya".

---

## Q2. `static` keyword kya hai? (why + how)

**Short answer:** `static` ke 3 use hain:
1. Class ki **static property/method** — bina object banaye use karo.
2. Function ke andar **static variable** — function khatam ho jaye phir bhi value yaad rakhta hai.
3. `static` return/`new static` — late static binding (Q1).

### 1) Static property / method (class level)

**Why:** Data/kaam jo har object ka alag nahi, **poori class ka common** hai (counter, helper, config).

```php
class User {
    public static int $count = 0;      // sab objects share karenge

    public function __construct() {
        self::$count++;                // har new object pe +1
    }
    public static function total() {   // object nahi chahiye
        return self::$count;
    }
}

new User(); new User();
echo User::total();   // 2
```

- Access: `ClassName::$var` / `ClassName::method()` (`->` nahi, `::` use hota hai).
- Static method ke andar `$this` **nahi** milta (kyunki object hi nahi hai).

### 2) Function ke andar static variable

**Why:** Normal local variable function khatam hote hi **delete** ho jata hai. Static variable **value yaad rakhta hai** next call ke liye — bina global use kiye.

```php
function counter() {
    static $n = 0;   // initialize sirf PEHLI baar hota hai
    $n++;
    return $n;
}

echo counter(); // 1
echo counter(); // 2
echo counter(); // 3
```

Normal variable hota to har baar 1 hi aata:

```php
function normal() {
    $n = 0;   // har call pe reset
    $n++;
    return $n;
}
// 1, 1, 1
```

**How kaam karta hai:** PHP is variable ko function ke andar hi alag memory me save rakhta hai. Pehli call pe `= 0` chalta hai, baad me skip.

**Use cases:** call count, caching/memoization, ek baar hi kuch initialize karna.

```php
function getConfig() {
    static $config = null;
    if ($config === null) {
        $config = loadFromFile();  // sirf ek baar heavy kaam
    }
    return $config;
}
```

### 3) Related: `global` vs `static` vs normal variable

| Type | Value kab tak rehti hai | Kaha dikhta hai |
|---|---|---|
| Normal local | Function khatam = delete | Sirf function ke andar |
| `static` (function me) | Poore script tak yaad | **Sirf us function ke andar** |
| `global` | Poore script tak | Kahi bhi (`global $x;` likh ke) |
| Static class property | Poore script tak | Class se (`Class::$x`) |

```php
$total = 0;                  // global

function addGlobal() {
    global $total;           // bahar ka variable pakda
    $total++;
}

function addStatic() {
    static $t = 0;           // function ka private memory
    $t++;
    return $t;
}
```

**Global vs static (function) — farak:**
- `global` = bahar kisi ko bhi badal sakta hai, **messy / bug-prone**.
- `static` = value sirf us function ke andar **safe**, bahar se koi chhed nahi sakta.

**Note:** Static variable **ek request tak hi** yaad rehta hai. Page reload / nayi request = reset. Permanent chahiye to DB / session / cache use karo.

**Yaad rakho:** static = "yaad rakhne wala local variable". Global = "sab ke liye khula variable".

---

## Q3. `self::` vs `$this` — kab kaunsa use karein?

**Short answer:**
- `$this` = **current object** (instance). Object ka data/method chahiye to.
- `self::` = **current class** (object nahi). Static property/method/constant chahiye to.

### Why
- Object ka apna data (name, age) har object me alag hota hai → `$this`.
- Class ka common data (count, constant) sab objects ka same hota hai → `self::`.

### How (example)

```php
class User {
    const ROLE = 'student';        // constant (class level)
    public static int $count = 0;  // static (class level)
    public string $name;           // normal property (object level)

    public function __construct($name) {
        $this->name = $name;       // object ka apna data
        self::$count++;            // class ka common counter
    }

    public function info() {
        // $this = ye object, self:: = ye class
        return $this->name . ' - ' . self::ROLE;
    }

    public static function total() {
        return self::$count;       // OK
        // return $this->name;     // ERROR: static me $this nahi hota
    }
}

$a = new User('Raj');
$b = new User('Amit');
echo $a->info();       // Raj - student
echo User::total();    // 2
```

### Difference

| Point | `$this` | `self::` |
|---|---|---|
| Kya hai | Current **object** | Current **class** |
| Syntax | `$this->name` | `self::$count`, `self::ROLE`, `self::method()` |
| Operator | `->` | `::` |
| Kiske liye | Normal (non-static) property/method | static property/method, constant |
| Static method me | **Nahi chalta** (object hi nahi) | Chalta hai |
| Har object me | Alag value | Sab objects me same (shared) |
| Child override | Child ka method call hota hai | Hamesha usi class ka (child ka nahi) |

### Important points
- Static method ke andar `$this` use kiya to **Error**: "Using $this when not in object context".
- Non-static method ke andar `self::` bhi chalta hai (static/constant access ke liye).
- `$this->staticProp` mat likho — static ko `self::$prop` se hi access karo.
- Child class ka version chahiye (override) to `self::` ki jagah `static::` use karo (Q1).

**Yaad rakho:** `$this` = "mera object", `self::` = "meri class".
