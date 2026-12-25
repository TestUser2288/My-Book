## 4.1 Python fundamentals

> 💡 **Intuition.** A program is a **cooking recipe** written for a very obedient cook with no common sense at all: it does *exactly* what you write, at breakneck speed, without ever getting tired, and without ever guessing what you meant. Learning to program means learning to write unambiguous recipes. Python is an excellent choice for this: its recipes read almost like sentences.

In this section, we start from zero and finish with a **complete program**: a shop's cash register receipt. Each idea follows the same rhythm as in the rest of the book: an image, an example worked by hand, then a short piece of code and its real output.

> 🧭 **Read this section in order.** If you already program, read only the headings and the ⚠️ boxes, then go to the small final program (4.1.10) to check that everything looks familiar.

### 4.1.1 Why Python, and how to run it

Python is free and readable, and it has thousands of libraries for data (NumPy, pandas, SciPy, matplotlib…, which we will meet in 4.4 and 4.5). It is the most widely used language in data science, and the one used for the examples in this book.

There are three ways to run Python code:

1. **Interactively**, by typing `python` in a terminal: you write a line, you see the result immediately. Ideal for trying things out.
2. **In a file** `my_program.py`, run with `python my_program.py`. Ideal for keeping and replaying your work.
3. **In a Jupyter notebook** (section 6.2): code cells mixed with text. Ideal for exploring and telling a story.

The very first program everyone writes:

```python
print("Hello, shop!")
print(2 + 3 * 4)
```
<!--output-->
```text
Hello, shop!
14
```

The `print` function displays whatever you give it. The second line shows that Python follows the usual order of operations: $3\times 4$ first, then $+2$, which makes 14.

> 💡 **Comments.** Everything after a `#` on a line is ignored by Python: it is a note for the human reader (you, six months from now). A good comment explains **why**, not **what**.

### 4.1.2 Variables and types

A **variable** is a label stuck on a value. The instruction `price = 12.5` reads: "stick the label `price` on the value 12.5". It is **not** a mathematical equality: on the right we compute, on the left we name.

The four basic types:

| Type | Python name | Example | What it is for |
|---|---|---|---|
| Integer | `int` | `3` | counting (items, days) |
| Decimal | `float` | `12.5` | measuring (prices, weights); **separator: the point** |
| Text | `str` | `"bowl"` | names, labels |
| Boolean | `bool` | `True`, `False` | true or false |

**Worked by hand.** The owner sells 3 bowls at \$12.50 before tax. The total before tax is $3\times12.5=37.5$ dollars. With 19% tax: $37.5\times1.19=44.625$ dollars, which is \$44.63 if you round "as at school" (halves go up). Let us have Python do it:

```python
quantity, price_before_tax = 3, 12.5
total_with_tax = quantity * price_before_tax * 1.19
print("total with tax:", total_with_tax)
print("rounded       :", round(total_with_tax, 2))
print(type(quantity), type(price_before_tax), type("bowl"), type(True))
```
<!--output-->
```text
total with tax: 44.625
rounded       : 44.62
<class 'int'> <class 'float'> <class 'str'> <class 'bool'>
```

The total matches the calculation by hand, **except for the rounding**: Python prints `44.62` and not 44.63. The reason: 44.625 falls exactly halfway between 44.62 and 44.63, and `round` sends such cases to the **even** digit ("banker's rounding"), hence 44.62. In other cases, it is the binary approximation of decimals (1.5.1) that tips the rounding one way or the other. For exact cents, use the `decimal` module; for a receipt, you can also compute in whole **cents** (integers). Keep this gap in mind: it shows that a program's result should always be **checked** against an independent calculation. Note, finally, that `type(...)` reveals the type of a value: a command you will often use to understand an error.

The arithmetic operators are `+ - * /` and three others that are less well known:

| Operator | Meaning | Example | Result |
|---|---|---|---|
| `**` | power | `2 ** 10` | 1024 |
| `//` | integer division | `17 // 5` | 3 |
| `%` | remainder (modulo) | `17 % 5` | 2 |

For example, $17=3\times5+2$, so `17 // 5` $=3$ and `17 % 5` $=2$; a number is even if its remainder modulo 2 is 0. As for the division `/`, it always gives a `float`: `17 / 5` is $3.4$.


> ⚠️ **Decimals are approximate.** Python (like all languages) stores `float` values in binary, which explains the little surprises like $0.1+0.2\neq0.3$ explained in 1.5.1. Practical consequence: **never write** `a == b` to compare two computed decimals; use `math.isclose(a, b)`. And for amounts of money, round explicitly with `round(x, 2)` when displaying.

### 4.1.3 Text and f-strings

Text (`str`) is written between quotes. You can cut it up, put it in upper case, search it:

```python
name = "  Blue ceramic soup bowl "
print(name.strip().upper())
print(name.strip().replace("Blue", "Green"))
print(len(name.strip()), "ceramic" in name)       # length, presence of a piece of text
print(name.strip().split(" "))                     # cut into a list of words
```
<!--output-->
```text
BLUE CERAMIC SOUP BOWL
Green ceramic soup bowl
22 True
['Blue', 'ceramic', 'soup', 'bowl']
```

To **insert values into a sentence**, the modern method is the **f-string**: put an `f` before the opening quote and the values between curly braces. After the colon, you can set the format.

```python
product, quantity, price = "bowl", 3, 12.5
print(f"{quantity} x {product} at ${price}")
print(f"total: ${quantity * price:.2f}  (tax {0.19:.0%})")      # .2f: 2 decimals; .0%: percentage
```
<!--output-->
```text
3 x bowl at $12.5
total: $37.50  (tax 19%)
```

F-strings are the basis of all the reports and receipts you will write.

### 4.1.4 Collections: lists, tuples, dictionaries, sets

A variable does not have to hold a single value. Python offers four "boxes" for grouping several of them. We study them in more detail in section 4.3 (algorithms and data structures); here are the essentials.

| Collection | Notation | Ordered? | Modifiable? | Duplicates? | Typical case |
|---|---|---|---|---|---|
| **list** | `[1, 2, 3]` | yes | yes | yes | a series of amounts |
| **tuple** | `(1, 2, 3)` | yes | no | yes | a (code, quantity) pair |
| **dictionary** | `{"bowl": 12.5}` | by insertion | yes | unique keys | a catalog: name → price |
| **set** | `{1, 2, 3}` | no | yes | no | the distinct customers |

**Lists.** Positions (**indices**) start at **0**. A negative index counts from the end. **Slicing** `items[a:b]` takes from index `a` included to `b` **excluded**.

```python
amounts = [44.8, 34.5, 88.2, 30.1, 110.1]
print(amounts[0], amounts[-1], amounts[1:4])     # first, last, indices 1 to 3
amounts.append(39.8)                              # adds at the end
print(len(amounts), sum(amounts), max(amounts), min(amounts))
print(sorted(amounts))                            # a sorted copy; the original does not change
```
<!--output-->
```text
44.8 110.1 [34.5, 88.2, 30.1]
6 347.5 110.1 30.1
[30.1, 34.5, 39.8, 44.8, 88.2, 110.1]
```

> ⚠️ **Classic beginner's pitfall: off by one.** In a list of 6 elements, the indices go from 0 to **5**; `amounts[6]` raises an error. And `amounts[1:4]` contains **3** elements (1, 2, 3), not 4. Rule: the length of a slice is `b - a`.

**Tuples** are frozen lists: once created, they can no longer be modified. Perfect for pairs that must not change, such as (product code, quantity).

**Dictionaries** link a **key** to a **value**, like a phone book: you look up by name, not by position.

```python
catalog = {"bowl": 12.5, "cup": 8.0, "tray": 45.0}
catalog["candle"] = 15.9                           # adding an entry
print(catalog["cup"], catalog.get("lamp", "unknown"))   # .get avoids the error
for name, price in catalog.items():
    print(f"  {name:<8} ${price:.2f}")
```
<!--output-->
```text
8.0 unknown
  bowl     $12.50
  cup      $8.00
  tray     $45.00
  candle   $15.90
```

**Sets** forget the order and remove duplicates: exactly what you need to count **distinct** customers.

```python
buyers = ["Leah", "Hugo", "Leah", "Ines", "Hugo", "Leah"]
distinct = set(buyers)
print(len(buyers), "purchases by", len(distinct), "distinct customers")
print(sorted(distinct))              # sorted for a stable display
```
<!--output-->
```text
6 purchases by 3 distinct customers
['Hugo', 'Ines', 'Leah']
```

The display order of a set can change from one run to the next: never rely on it (that is why we passed it through `sorted` to print it).

### 4.1.5 Deciding: conditions

A program must be able to **choose**. The `if` statement runs a block only if the condition is true. In Python, **indentation** (4 spaces) marks the block: it is part of the language's grammar, not a detail of presentation.

Comparisons: `==` (equal), `!=` (different), `<`, `<=`, `>`, `>=`. Combinations: `and`, `or`, `not`.

**Worked by hand.** The shop's delivery rule: *free from \$100, otherwise \$7; and for in-store pickup, always 0.* For an \$80 cart, delivered: \$7. For \$120, delivered: 0. For \$80, picked up: 0.

```python
def shipping_fee(total, store_pickup):
    if store_pickup:
        return 0
    elif total >= 100:
        return 0
    else:
        return 7

print(shipping_fee(80, False), shipping_fee(120, False), shipping_fee(80, True))
```
<!--output-->
```text
7 0 0
```

All three cases match the values found by hand. (We have not talked about **functions** yet: the word `def` will be fully explained in 4.1.7.)

> ⚠️ **`=` and `==`.** A single equals sign **sticks** a label; two equals signs **test** equality. Python actually refuses `if x = 3`, which spares you a great classic mistake of other languages.

### 4.1.6 Repeating: loops

A **loop** repeats a block. Two forms:

- `for element in collection:` runs once for each element (we know how many times).
- `while condition:` runs as long as the condition is true (we do not know how many times).

**Worked by hand.** The owner invests \$1,000 at 5% a year, with compound interest. After one year: $1000\times1.05=1050$. Two years: $1050\times1.05=1102.5$. How many years to **double** it? This is an "until" question: a `while` loop.

```python
capital, years = 1000.0, 0
while capital < 2000:
    capital = capital * 1.05
    years += 1                       # shorthand for years = years + 1
print("doubled in", years, "years:", f"${capital:.2f}")
```
<!--output-->
```text
doubled in 15 years: $2078.93
```

Mathematical check: we want the smallest $n$ such that $1.05^n\ge2$, that is $n\ge\ln 2/\ln1.05\approx14.21$.

```python hide
import math
print(round(math.log(2) / math.log(1.05), 2))
```
<!--output-->
```text
14.21
```

The real-valued result (14.21) lies between 14 and 15, so 15 whole years are needed, which is what the loop found.

> ⚠️ **The infinite loop.** If the condition of a `while` never becomes false (here, if we forgot the line `capital = ...`), the program runs forever. In a terminal, `Ctrl+C` stops it. Before running a `while`, ask yourself: *what will make it stop?* (The same question will be asked rigorously for algorithms in 4.3.)

The `for` loop goes through any collection; `range(n)` produces the integers from 0 to $n-1$, and `enumerate` also gives the position:

```python
for i in range(3):
    print("i =", i)
for rank, name in enumerate(["Leah", "Hugo", "Ines"], start=1):
    print(rank, name)
```
<!--output-->
```text
i = 0
i = 1
i = 2
1 Leah
2 Hugo
3 Ines
```

**List comprehensions** are a compact way of writing a loop that builds a list: `[expression for x in collection if condition]`. They read like the mathematical sentence "the set of $f(x)$ for $x$ in… such that…".

```python
amounts = [44.8, 34.5, 88.2, 30.1, 110.1, 39.8, 74.7]
with_tax = [round(a * 1.19, 2) for a in amounts]
large = [a for a in amounts if a > 60]
print(with_tax)
print(large)
print({n: n ** 2 for n in range(1, 6)})      # the same idea for a dictionary
```
<!--output-->
```text
[53.31, 41.05, 104.96, 35.82, 131.02, 47.36, 88.89]
[88.2, 110.1, 74.7]
{1: 1, 2: 4, 3: 9, 4: 16, 5: 25}
```

### 4.1.7 Functions: writing your own tools

A **function** is a named recipe that you can reuse. It receives **parameters**, does a calculation, and **returns** a result with `return`. Without functions, a program soon becomes a long unreadable ribbon; with them, you cut it into bricks that you test separately.

Mathematically, it is the same idea as $f(x)=1.19\,x$: define it once, use it everywhere.

```python
def with_tax(price_before_tax, tax_rate=0.19):
    """Return the price with tax, rounded to the cent."""
    return round(price_before_tax * (1 + tax_rate), 2)

print(with_tax(100))                     # uses the default tax rate: 19%
print(with_tax(100, 0.07))               # 7% tax: we replace the default value
print(with_tax(price_before_tax=50))     # call by name: more readable
```
<!--output-->
```text
119.0
107.0
59.5
```

Three things to remember: (1) the line between triple quotes, the **docstring**, documents the function; (2) `tax_rate=0.19` is a **default** parameter; (3) a function can return **several** values, as a tuple.

```python
def summary(values):
    """Return (minimum, mean, maximum)."""
    return min(values), sum(values) / len(values), max(values)

low, avg, high = summary([44.8, 34.5, 88.2, 30.1, 110.1])
print(f"min = {low}, mean = {avg:.2f}, max = {high}")
```
<!--output-->
```text
min = 30.1, mean = 61.54, max = 110.1
```

> 💡 **Scope.** Variables created *inside* a function exist only in that function (they are said to be **local**). This avoids mix-ups: two functions can each use a variable called `total` without getting in each other's way.

> ⚠️ **Pitfall: the mutable default parameter.** Never write `def f(x, items=[])`: that list is created **only once** and shared by all the calls. Write `items=None`, then `if items is None: items = []`.

Functions can also be **passed** to other functions, which makes for very concise code. Example: sorting orders by a criterion chosen with the `key` argument.

```python
orders = [("Leah", 44.8), ("Hugo", 110.1), ("Ines", 30.1)]
print(sorted(orders, key=lambda o: o[1]))                   # from the smallest to the largest amount
print(sorted(orders, key=lambda o: o[1], reverse=True)[0])  # the largest one
```
<!--output-->
```text
[('Ines', 30.1), ('Leah', 44.8), ('Hugo', 110.1)]
('Hugo', 110.1)
```

`lambda o: o[1]` is a mini-function without a name that returns the second element of the pair.

### 4.1.8 Errors: your best friends

When something goes wrong, Python stops and prints an **error message** (a *traceback*). Read it **from bottom to top**: the last line says *what type of error* and *why*; the lines above say *where*. Here are the errors you will meet most often, triggered on purpose and caught with `try / except` so that we can print them:

```python
def attempt(description, function):
    try:
        function()
    except Exception as e:
        print(f"{description:<20} -> {type(e).__name__}: {e}")

attempt("index out of range", lambda: [44.8, 34.5, 88.2][5])
attempt("missing key", lambda: {"bowl": 12.5}["lamp"])
attempt("division by zero", lambda: 10 / 0)
attempt("text + number", lambda: "total: " + 12.5)
attempt("text to integer", lambda: int("twelve"))
attempt("unknown name", lambda: nonexistent_variable)
```
<!--output-->
```text
index out of range   -> IndexError: list index out of range
missing key          -> KeyError: 'lamp'
division by zero     -> ZeroDivisionError: division by zero
text + number        -> TypeError: can only concatenate str (not "float") to str
text to integer      -> ValueError: invalid literal for int() with base 10: 'twelve'
unknown name         -> NameError: name 'nonexistent_variable' is not defined
```

How to read them:

- `IndexError`: you are asking for an index that does not exist (remember "off by one").
- `KeyError`: the key is not in the dictionary (think of `.get`).
- `ZeroDivisionError`: you cannot divide by zero, in Python or anywhere else.
- `TypeError`: incompatible types have been mixed (text and number).
- `ValueError`: the right type, but a value that cannot be converted.
- `NameError`: the name does not exist (a typo? a variable not created yet?).

**Catching an error wisely.** When you read data typed in by humans, some values are unusable. It is then better to **anticipate** the error than to crash:

```python
entries = ["12.5", "8", "abc", "", "15,9", "45.0"]
valid = []
for s in entries:
    try:
        valid.append(float(s))
    except ValueError:
        print("rejected:", repr(s))
print("valid:", valid)
```
<!--output-->
```text
rejected: 'abc'
rejected: ''
rejected: '15,9'
valid: [12.5, 8.0, 45.0]
```

Notice that `"15,9"` (a decimal comma, as written in much of Europe) is rejected: Python expects a decimal **point**. This is a frequent cause of "broken" data when it comes from a spreadsheet set up for a country that uses the comma.

> 💡 **A debugging method** (to pin above your screen). (1) Read the **last line** of the message. (2) Find the line of code it quotes. (3) Use `print` to show the values and types used at that spot. (4) Reduce the problem to the smallest example that fails. (5) Only then, search for the message on the Internet. Nine times out of ten, steps 1 to 3 are enough.

### 4.1.9 Modules, files and real data

Python does not contain everything, but it can **import** code that has already been written. A **module** is a file of functions; the standard library supplies dozens of them (`math`, `random`, `statistics`, `csv`, `datetime`…), and you install others with `pip` (section 6.3).

```python
import math, statistics
from collections import Counter

print(math.sqrt(144), statistics.mean([2, 4, 4, 4, 5, 5, 7, 9]))
print(Counter("abracadabra"))     # counts the occurrences
```
<!--output-->
```text
12.0 5
Counter({'a': 5, 'b': 2, 'r': 2, 'c': 1, 'd': 1})
```

Let us now read the book's data file, `data/orders.csv`, **without any external library**, using the `csv` module. A CSV file is plain text: one line per order, values separated by commas, with the column names on the first line.

```python
import csv

with open("data/orders.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))     # each line becomes a dictionary
print(len(rows), "orders; first one:", rows[0])
print("type of the amount:", type(rows[0]["amount"]))
```
<!--output-->
```text
400 orders; first one: {'channel': 'Shop', 'amount': '44.8', 'delivery_days': '0', 'satisfaction': '4'}
type of the amount: <class 'str'>
```

The `with` keyword opens the file **and closes it properly** at the end of the block, even if there is an error. Notice that the values are read as **text**: `"44.8"` is not a number! We have to convert it.

```python
amounts = [float(r["amount"]) for r in rows]
print("mean amount:", round(sum(amounts) / len(amounts), 2))

by_channel = {}                           # a dictionary of lists
for r in rows:
    by_channel.setdefault(r["channel"], []).append(float(r["amount"]))
for channel, values in by_channel.items():
    print(f"  {channel:<10} n = {len(values):3d}   mean = ${sum(values) / len(values):.2f}")
```
<!--output-->
```text
mean amount: 60.25
  Shop       n = 114   mean = $74.81
  Website    n = 148   mean = $59.50
  Social     n = 138   mean = $49.01
```

We find the mean amount of \$60.25 computed in chapter 3. We did everything by hand, with loops and dictionaries: this is precisely the work that pandas will do in **one line** in section 4.4. Knowing how to do it "by hand" helps you understand what pandas does for you.

### 4.1.10 A small complete program: the receipt

Let us put everything together. The owner wants a small program that **prints a receipt** for a cart, with the following rules:

- catalog prices are **before tax**;
- a **10% loyalty discount** applies if the subtotal before tax exceeds \$100;
- the **19% tax** applies to the amount after the discount;
- the receipt shows each line, the subtotal, the discount, the tax and the total with tax.

**Worked by hand** for the cart "2 bowls, 1 tray, 3 candles" (prices before tax: bowl 12.5; tray 45; candle 15.9):

- bowls: $2\times12.5=25.00$; tray: $45.00$; candles: $3\times15.9=47.70$;
- subtotal before tax: $25+45+47.7=117.70$ dollars;
- the subtotal exceeds \$100, so there is a $10\%$ discount: $11.77$ dollars, leaving $105.93$ dollars after the discount;
- tax: $105.93\times0.19=20.1267\approx20.13$ dollars;
- total with tax: $105.93+20.13=126.06$ dollars.

The program breaks down into **small functions** that are easy to test. The first two are enough to compute the amounts:

```python
CATALOG = {"bowl": 12.5, "cup": 8.0, "tray": 45.0, "candle": 15.9}
TAX, DISCOUNT_THRESHOLD, DISCOUNT_RATE = 0.19, 100, 0.10

def subtotal(cart):
    """cart: list of (product, quantity) pairs."""
    return sum(CATALOG[name] * qty for name, qty in cart)

def discount(amount_before_tax):
    return amount_before_tax * DISCOUNT_RATE if amount_before_tax > DISCOUNT_THRESHOLD else 0.0
```

A third function, `receipt`, calls the first two and then formats the result with f-strings (application 4.1 in the workbook builds it step by step). For our cart, it produces:

```python hide-code
def receipt(cart):
    before_tax = subtotal(cart)
    d = discount(before_tax)
    net = before_tax - d
    tax = net * TAX
    lines = ["=== THE SHOP ==="]
    for name, qty in cart:
        lines.append(f"{qty} x {name:<8} {CATALOG[name]:>6.2f}  {qty * CATALOG[name]:>8.2f}")
    lines.append(f"{'Subtotal before tax':<20}{before_tax:>8.2f}")
    lines.append(f"{'Loyalty discount':<20}{-d:>8.2f}")
    lines.append(f"{'Tax 19%':<20}{tax:>8.2f}")
    lines.append(f"{'TOTAL WITH TAX':<20}{net + tax:>8.2f}")
    return "\n".join(lines), round(net + tax, 2)

text, total = receipt([("bowl", 2), ("tray", 1), ("candle", 3)])
print(text)
```
<!--output-->
```text
=== THE SHOP ===
2 x bowl      12.50     25.00
1 x tray      45.00     45.00
3 x candle    15.90     47.70
Subtotal before tax   117.70
Loyalty discount      -11.77
Tax 19%                20.13
TOTAL WITH TAX        126.06
```

The receipt shows a subtotal of \$117.70, a discount of 11.77, tax of 20.13 and a total of \$126.06: **exactly** our values by hand. Let us also test the edge cases with `assert`, a statement that says nothing when the condition is true and **stops** the program with an error when it is false:

```python
assert discount(100) == 0.0                          # right at the threshold: no discount (the condition is ">")
assert receipt([("cup", 2)])[1] == 19.04             # 2 cups: 16.00 before tax; tax 3.04
assert receipt([])[1] == 0.0                         # empty cart
assert receipt([("bowl", 2), ("tray", 1), ("candle", 3)])[1] == 126.06
print("all tests pass")
```
<!--output-->
```text
all tests pass
```

> 💡 **What we have just done is called rigor.** Computing by hand *before* coding gives you an "oracle": if the program and the hand calculation disagree, one of them is wrong, and you look for which one. The `assert` statements turn this check into an automatic safety net. We will go further with real unit tests in 4.6.

> 📒 **Practice.** Workbook, chapter 4: application 4.1 (the complete cash register program); exercises 4.1 to 4.3 (dictionaries and loops, a product missing from the catalog, a promo code).

> ✅ **Key takeaways**
> - A **variable** is a label on a value; the basic types are `int`, `float`, `str`, `bool`.
> - Decimals are approximate: round them when displaying, and do not compare them with `==`.
> - **Lists** (ordered, modifiable), **tuples** (frozen), **dictionaries** (key → value), **sets** (no duplicates). Indices start at **0**.
> - `if/elif/else` to decide, `for` and `while` to repeat; **indentation** marks the blocks.
> - A **function** (`def`, `return`) is a reusable brick; document it (docstring) and test it.
> - Read an error message **starting from the last line**; `try/except` lets you anticipate expected errors.
> - CSV files are text: convert the numbers before computing.
> - The golden method: **compute a small case by hand, then check that the program gives the same thing**.
