# PHP Interview Notes (Hinglish)

---

## Q1. `self::` vs `$this` — kab kaunsa use karein?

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
| Operator | `->` | `::` |
| Kiske liye | Normal (non-static) property/method | static property/method, constant |
| Static method me | **Nahi chalta** (object hi nahi) | Chalta hai |
| Har object me | Alag value | Sab objects me same (shared) |

### Important points
- Static method ke andar `$this` use kiya to **Error**: "Using $this when not in object context".
- `$this->staticProp` mat likho — static ko `self::$prop` se access karo.

**Yaad rakho:** `$this` = "mera object", `self::` = "meri class".

---

## Q2. `static` keyword kya hai? (why + how)

**Short answer:** `static` ek **keyword / modifier** hai jo batata hai ki cheez **object ya function call ke sath nahi, ek hi baar bani rahegi aur share/yaad rahegi**.

`static` ke 2 main use hain:
1. **Class me** — static property / static method (bina object banaye use).
2. **Function me** — static variable (function khatam ho jaye phir bhi value yaad).

### Static kis category me aata hai? (int/string jaise relate)

`int`, `string` **data types** hain (value kya type ki hai).
`static` **data type nahi** hai — ye **variable ki life aur scope** decide karta hai (kitni der zinda, kaha dikhega).

Isliye `static` ke related cheezein ye hain:

| Category | Related keywords | Kaam |
|---|---|---|
| **Variable scope / lifetime** | `local`, `global`, `static` | Variable kaha dikhega, kab tak zinda |
| **Class level members** | `static`, `const` | Class ka common data (object ka nahi) |
| **Access modifiers** | `public`, `private`, `protected` | Kaun access kar sakta hai |
| **Other modifiers** | `final`, `abstract`, `readonly` | Override / object banana / change rokna |

**Yaad rakho:** int/string = "kya type", static = "kitni der aur kaha tak".

---

### 1) Function ke andar static variable

**Why:** Normal local variable function khatam hote hi **delete** ho jata hai. Static variable **value yaad rakhta hai** — bina `global` use kiye.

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

Normal variable hota to har baar 1 aata:

```php
function normal() {
    $n = 0;   // har call pe reset
    $n++;
    return $n;
}
// 1, 1, 1
```

**How:** PHP is variable ko function ke andar hi alag memory me save rakhta hai. Pehli call pe `= 0` chalta hai, baad me skip.

**Use cases:** call count, caching, ek baar hi heavy kaam.

```php
function getConfig() {
    static $config = null;
    if ($config === null) {
        $config = loadFromFile();  // sirf ek baar
    }
    return $config;
}
```

### 2) Local vs Global vs Static (function variable)

| Type | Value kab tak rehti hai | Kaha dikhta hai |
|---|---|---|
| **Local** (normal) | Function khatam = delete | Sirf function ke andar |
| **Static** | Poore script (request) tak yaad | **Sirf us function ke andar** |
| **Global** | Poore script tak | Kahi bhi (`global $x;` likh ke) |

```php
$total = 0;                  // global

function addGlobal() {
    global $total;           // bahar ka variable pakda
    $total++;
}

function addStatic() {
    static $t = 0;           // function ki private memory
    $t++;
    return $t;
}
```

- `global` = bahar kisi ko bhi badal sakta hai → **messy, bug-prone**.
- `static` = value sirf us function ke andar **safe**.

### 3) Class me static property / method

**Why:** Jo data/kaam har object ka alag nahi, **poori class ka common** hai (counter, helper, config).

```php
class Counter {
    public static int $count = 0;     // sab objects share

    public static function add() {    // object nahi chahiye
        self::$count++;
    }
}

Counter::add();
Counter::add();
echo Counter::$count;   // 2
```

- Access: `Class::$var`, `Class::method()` — `->` nahi, `::` use hota hai.
- Static method me `$this` **nahi** milta.

### 4) Static vs Const (class level, dono related)

| Point | `static` property | `const` |
|---|---|---|
| Value badal sakte hain? | **Haan** | **Nahi** (fixed) |
| Syntax | `self::$count` (with `$`) | `self::ROLE` (bina `$`) |
| Use | Counter, shared state | Fixed values (status, role, limit) |

```php
class Order {
    const MAX_ITEMS = 10;            // kabhi nahi badlega
    public static int $total = 0;    // badalta rahega
}
```

### 5) Static method vs Normal method

| Point | Static method | Normal method |
|---|---|---|
| Call | `Class::method()` | `$obj->method()` |
| Object chahiye | Nahi | Haan |
| `$this` | Nahi milta | Milta hai |
| Use | Helper / utility (`Math::add`) | Object ke data pe kaam |

### Important points
- Static variable **ek request tak hi** yaad rehta hai. Page reload = reset. Permanent chahiye to DB / session / cache.
- Static zyada use karne se **testing mushkil** hoti hai (shared state). Sirf helper/utility/counter ke liye use karo.
- Class ka static property **sab objects ke beech shared** hai — ek ne badla to sabko dikhega.

**Yaad rakho:** static = "yaad rakhne wala / sabka common". Global = "sab ke liye khula (risky)". Const = "fixed, badlega nahi".
