# Chapter 4: Programming

> "Mathematics tells you **what** to compute.
> Programming lets you compute it on **a million rows**."

So far, we have used code as a checking tool. This chapter takes code **seriously**: it is what turns your ideas into reproducible results. You do not need to have programmed before: we start from zero. If you already program, skim the first sections and take your time over NumPy, pandas and visualization.

## The path through this chapter

- **4.1 Python**: the language of this book, from variables to functions, with a small complete program (a cash register receipt).
- **4.2 R**: the other great language of statistics; we redo the same analyses to compare.
- **4.3 Algorithms and data structures**: stacks, queues, dictionaries, recursion, sorting, searching. Thinking like a computer scientist.
- **4.4 NumPy and pandas**: the two libraries that turn Python into a data analysis tool.
- **4.5 Visualization**: choosing the right chart and drawing it cleanly, with matplotlib, pandas, seaborn and ggplot2.
- ➕ **Going further**: object-oriented programming, clean code and tests (4.6); other languages (4.7); algorithmic complexity (4.8).
- The chapter **summary**; the **applications and solved exercises** are in the volume's **workbook**.

> 💡 **How to work with this chapter.** *Type* the code yourself instead of copying it: it is the only way to learn to program. Change it, break it, look at the error messages. They are your friends: an error message read carefully almost always tells you where the problem is. To run Python code, you can use a Jupyter notebook (section 6.2) or simply a terminal with the `python` command. In this chapter, code is the subject, so it stays visible, but **in small pieces**, always introduced and commented. The complete programs and the longer studies are in the workbook (chapter 4).

> 📦 **The data file.** In chapter 3, we built a table of 400 orders. It has been saved in the file `data/orders.csv`, supplied with the book (it is the output of `df.to_csv("data/orders.csv", index=False)` applied to the table from 3.1.2). We will use it throughout this chapter, and again in chapter 5 (SQL).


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


## 4.2 R fundamentals

> 💡 **Intuition.** If Python is a Swiss Army knife that can do everything, **R is the statistician's scalpel**: it was designed from the start (in the 1990s, by statisticians) to handle data tables, compute statistics and draw charts. Tests, models and recent research methods often arrive there *first*. In industry as in universities, you will come across R: being able to read it is a real asset.

This section does not ask you to pick a side. We will **redo in R the analyses from sections 3.1, 3.3 and 3.4 and from 4.1**, on the same file `data/orders.csv`. Finding the same numbers in another language is the best of checks: if two independent tools give the same answer, you can be confident.

> 🧭 **Read this section after 4.1.** We assume you know the notions of variable, function, loop and condition seen in 4.1; here we dwell only on what **changes** in R.

### 4.2.1 Starting R, and first differences

You start R with the command `R` (an interactive session) or `Rscript my_script.R` (to run a file). For the comfort of an editor, use **RStudio** or VS Code. All the R blocks in this book were **actually run** with R, and their output is shown just below, as for Python.

Here is a first contact, to compare with Python:

```r
x <- 12.5            # assignment is written "<-" ("=" also works, but "<-" is the custom)
x * 3
print("Hello, shop!")
```
<!--output-->
```text
[1] 37.5
[1] "Hello, shop!"
```

The three differences to know right away:

| | Python | R |
|---|---|---|
| Assignment | `x = 12.5` | `x <- 12.5` |
| First index of a list | **0** | **1** |
| Marking blocks | indentation | curly braces `{ }` |

> ⚠️ **In R, we count from 1.** `x[1]` is the **first** element (in Python: `x[0]`). And the slice `x[2:4]` gives elements 2, 3 **and 4**: both bounds are **included** (in Python, the right bound is excluded). This is the number one source of errors when moving from one language to the other.

### 4.2.2 Vectors: the basic brick

In R, there is no such thing as a "single number": `12.5` is a **vector of length 1**. The function `c()` (*combine*) assembles a vector, and **all operations apply element by element**, without a loop. This idea of **vectorization** is the heart of R (and, as we will see, of NumPy in 4.4).

**Worked by hand.** Four orders of \$44.80, \$34.50, \$88.20 and \$30.10. Their sum is $197.6$ and their mean $49.4$ dollars. With 19% tax, each amount is multiplied by 1.19: $44.8\to53.31$ (rounded), and so on.

```r
amounts <- c(44.8, 34.5, 88.2, 30.1)
c(sum(amounts), mean(amounts))
round(amounts * 1.19, 2)       # the multiplication applies to each element
amounts[2:3]                   # elements 2 and 3 (bounds included)
amounts[-1]                    # negative index: everything EXCEPT the first
amounts[amounts > 40]          # selection by condition
```
<!--output-->
```text
[1] 197.6  49.4
[1]  53.31  41.06 104.96  35.82
[1] 34.5 88.2
[1] 34.5 88.2 30.1
[1] 44.8 88.2
```

The values 197.6 and 49.4 match the calculation by hand. Notice the two uses of `[ ]`:

- `amounts[-1]` means "**everything except** the first" (in Python, `-1` meant the **last** one!);
- `amounts[amounts > 40]`: we give the brackets a vector of true/false values and R keeps only the `TRUE` ones. This "**logical filtering**" is the exact equivalent of the list comprehension in 4.1.6; we will meet it again with pandas.

The other basic types resemble Python's: `numeric` (decimals), `integer`, `character` (text), `logical` (`TRUE`/`FALSE`). One precious feature: R has a **built-in missing value**, `NA` (*not available*), which contaminates calculations until you explicitly ask for it to be ignored:

```r
sales <- c(12, 15, NA, 9)
mean(sales)                    # one missing value makes the mean unknown
mean(sales, na.rm = TRUE)      # we ask R to ignore the NAs
```
<!--output-->
```text
[1] NA
[1] 12
```

> 💡 **Why does `NA` contaminate?** If one value is unknown, so is the mean: R refuses to act as if nothing had happened. This is *honest* behavior, which keeps you from overlooking missing data without realizing it. We will see how to treat it with care in the next volume.

### 4.2.3 Functions, conditions and loops

The syntax changes, not the ideas:

```r
with_tax <- function(price_before_tax, tax_rate = 0.19) {
  round(price_before_tax * (1 + tax_rate), 2)      # the last value computed is returned
}
with_tax(100)
with_tax(100, 0.07)
with_tax(c(12.5, 45, 15.9))                        # the function works on a whole vector, for free
```
<!--output-->
```text
[1] 119
[1] 107
[1] 14.88 53.55 18.92
```

The last line is remarkable: because `*` and `round` are vectorized, our function `with_tax`, written for **one** price, works as it is on **a list** of prices. In pure Python, a loop or a comprehension would have been needed.

Conditions are written with `if` / `else`, and the vectorized version with `ifelse`:

```r
shipping_fee <- function(total, store_pickup) {
  if (store_pickup) 0 else if (total >= 100) 0 else 7
}
c(shipping_fee(80, FALSE), shipping_fee(120, FALSE), shipping_fee(80, TRUE))

ifelse(c(80, 120, 100, 35) >= 100, 0, 7)     # vectorized version of "if… then… else"
```
<!--output-->
```text
[1] 7 0 0
[1] 7 0 0 7
```


We find 7, 0, 0 again for the fees; the loop `while (capital < 2000) { … }` is written almost as in Python and also finds 15 years to double a capital invested at 5%: exactly what Python gave in 4.1. The function `ifelse` applies the test to **each element** of a vector, which `if` cannot do.

> ⚠️ **Vectorization pitfall.** `if (totals >= 100)` applied to a vector with several elements makes no sense: `if` expects **a single** true/false. Use `ifelse` for vectors.

**R's dictionary.** A vector whose elements carry a **name** plays the role of Python's dictionary: you find a price by its name, or several at once. The receipt from 4.1.10 can be redone in a few lines thanks to vectorization (this is application 4.2 in the workbook).

```r
catalog <- c(bowl = 12.5, cup = 8.0, tray = 45.0, candle = 15.9)   # a named vector plays the role of the dictionary
catalog[c("bowl", "candle")]
```
<!--output-->
```text
  bowl candle 
  12.5   15.9 
```

### 4.2.4 The `data.frame`: the data table

The table is **the central object of R**. A `data.frame` is a table in which each column is a vector (possibly of different types). Let us load the orders, with the three moves from 3.1.2: shape, types, summary.

```r
df <- read.csv("data/orders.csv")      # reads the CSV directly into a table
str(df)                                # structure: type of each column
```
<!--output-->
```text
'data.frame':	400 obs. of  4 variables:
 $ channel      : chr  "Shop" "Website" "Social" "Social" ...
 $ amount       : num  44.8 34.5 88.2 30.1 110.1 ...
 $ delivery_days: int  0 2 5 4 0 5 0 0 5 6 ...
 $ satisfaction : int  4 4 4 4 5 3 5 4 4 3 ...
```

`read.csv` guessed the types: `channel` is text (`chr`), the other three columns are numeric. Unlike Python's `csv` module (4.1.9), which read everything as text, the conversion is done for us. The numerical summary:

```r
summary(df)
```
<!--output-->
```text
   channel              amount       delivery_days     satisfaction  
 Length:400         Min.   :  8.60   Min.   : 0.000   Min.   :1.000  
 Class :character   1st Qu.: 34.17   1st Qu.: 0.000   1st Qu.:3.000  
 Mode  :character   Median : 51.00   Median : 3.000   Median :4.000  
                    Mean   : 60.25   Mean   : 3.288   Mean   :3.965  
                    3rd Qu.: 75.83   3rd Qu.: 5.000   3rd Qu.:5.000  
                    Max.   :255.70   Max.   :13.000   Max.   :5.000  
```

The `amount` column shows a minimum of 8.6, a median of 51, a mean of 60.25 and a maximum of 255.7: **the same figures** as pandas' `describe()` in 3.1.2. You access a column with `$`:

```r
a <- df$amount
c(mean = mean(a), median = median(a), std_dev = sd(a), iqr = IQR(a))
quantile(a, c(0.05, 0.25, 0.50, 0.75, 0.95))
```
<!--output-->
```text
    mean   median  std_dev      iqr 
60.24575 51.00000 38.01791 41.65000 
     5%     25%     50%     75%     95% 
 18.985  34.175  51.000  75.825 128.555 
```

These are the numbers from 3.1: mean 60.25; median 51; standard deviation 38.02 (R divides by $n-1$, like pandas); quartiles 34.2 and 75.8. Both programs use the same default definition of the quantile (linear interpolation), which explains the exact agreement. To summarize **by group**:

```r
tapply(df$amount, df$channel, mean)                   # mean by channel
aggregate(amount ~ channel, data = df, FUN = mean)    # the same thing, with the "formula" notation
```
<!--output-->
```text
    Shop   Social  Website 
74.80965 49.01087 59.50338 
  channel   amount
1    Shop 74.80965
2  Social 49.01087
3 Website 59.50338
```

The formula `amount ~ channel` reads "the amount **as a function of** the channel": this tilde notation is everywhere in R (we will meet it again for regression models in the next volume). The means by channel (74.81; 59.50; 49.01) are the ones we obtained with Python in 4.1.9, by hand.

### 4.2.5 Statistics straight "out of the box"

This is where R shines: the procedures of classical statistics are **part of the base system**, with nothing to install.

**Confidence interval and Welch's test.** A reminder from 3.3 and 3.4: 95% CI for the mean, [56.51, 63.98]; test of Shop against Social, $t=5.565$, 208.4 degrees of freedom, $p\approx8\times10^{-8}$.


```r
shop <- df$amount[df$channel == "Shop"]
social <- df$amount[df$channel == "Social"]
w <- t.test(shop, social)                    # R runs Welch's test by default
c(t = unname(w$statistic), dof = unname(w$parameter), p = w$p.value)
round(w$conf.int, 1)                         # 95% CI for the difference between the means
```
<!--output-->
```text
           t          dof            p 
5.564672e+00 2.084304e+02 8.016366e-08 
[1] 16.7 34.9
attr(,"conf.level")
[1] 0.95
```

We read exactly $t=5.565$, 208.4 degrees of freedom and a p-value $p\approx8\times10^{-8}$: the values obtained with `scipy` in 3.4.3. A single function call does what we had coded by hand in several lines.

> 💡 **R runs Welch's test by default**, which is indeed the good practice recommended in 3.4.3 (in Python, you must remember to write `equal_var=False`). Each language has its own default settings: **read the documentation** (`?t.test` in R, `help()` in Python) to know what a function really does.

**Correlation and regression, a foretaste.** The same tools give the correlation between delivery time and satisfaction, and a regression line, which volume II will study in detail:

```r
delivered <- subset(df, channel != "Shop")            # we leave out in-store pickups (delivery time = 0)
cor(delivered$delivery_days, delivered$satisfaction)
model <- lm(satisfaction ~ delivery_days, data = delivered)
round(coef(model), 3)
```
<!--output-->
```text
[1] -0.4069396
  (Intercept) delivery_days 
        4.581        -0.180 
```

The correlation is about $-0.41$: it is **negative**, so the longer the delivery time, the less satisfied the customers. The estimated slope, $-0.18$, is the loss of satisfaction **per extra day of delivery time**. It matches the coefficient $-0.18$ that was used to build the data in 3.1.2 (and the intercept, 4.58, is close to the 4.6 used): a nice way to check that the machine finds what we put in.

### 4.2.6 The tidyverse: handling tables with "sentences"

R's base functions are powerful, but their syntax is sometimes irregular. A coherent set of packages, the **tidyverse** (dplyr, tidyr, readr, ggplot2…), has standardized a way of working: simple **verbs** chained by a **pipe** (`|>`, which reads "then"). Each verb takes a table and returns a table.

| Verb | Role | SQL equivalent (chapter 5) |
|---|---|---|
| `filter()` | keep rows | `WHERE` |
| `select()` | keep columns | `SELECT` |
| `mutate()` | create or modify a column | computed column |
| `arrange()` | sort | `ORDER BY` |
| `group_by()` + `summarise()` | summarize by group | `GROUP BY` |

```r
library(dplyr)

df |>
  group_by(channel) |>
  summarise(n = n(), average_order = round(mean(amount), 2),
            satisfaction = round(mean(satisfaction), 2)) |>
  arrange(desc(average_order))
```
<!--output-->
```text

Attaching package: ‘dplyr’

The following objects are masked from ‘package:stats’:

    filter, lag

The following objects are masked from ‘package:base’:

    intersect, setdiff, setequal, union

# A tibble: 3 × 4
  channel     n average_order satisfaction
  <chr>   <int>         <dbl>        <dbl>
1 Shop      114          74.8         4.49
2 Website   148          59.5         3.79
3 Social    138          49.0         3.72
```

Read this "sentence" aloud: *take the table of orders, then group by channel, then summarize (count, average order value, satisfaction), then sort by decreasing average order value.* It is almost plain English, and that is what makes the tidyverse so pleasant to read. A second sentence, with a filter and a computed column:

```r
df |>
  filter(channel != "Shop", delivery_days > 8) |>      # slow deliveries
  mutate(amount_with_tax = round(amount * 1.19, 2)) |>
  select(channel, amount, amount_with_tax, delivery_days, satisfaction) |>
  head(3)
```
<!--output-->
```text
  channel amount amount_with_tax delivery_days satisfaction
1 Website   40.1           47.72            13            2
2  Social   61.1           72.71             9            4
3 Website   65.4           77.83            10            3
```

We will find exactly this logic again, in Python, with **pandas** (section 4.4), then in SQL in chapter 5. The three languages express the same ideas: *filter, select, create, sort, group*. Learning one saves you time on the other two.

> 🧭 **What about charts?** R also has a famous charting library, **ggplot2**. We present it in section 4.5, side by side with matplotlib and seaborn.

### 4.2.7 Python or R? A correspondence table

| Task | Python (pandas) | R |
|---|---|---|
| Read a CSV | `pd.read_csv("f.csv")` | `read.csv("f.csv")` |
| Mean of a column | `df["amount"].mean()` | `mean(df$amount)` |
| Filter rows | `df[df["channel"] == "Website"]` | `df[df$channel == "Website", ]` or `filter(df, channel == "Website")` |
| Mean by group | `df.groupby("channel")["amount"].mean()` | `tapply(df$amount, df$channel, mean)` |
| Welch's test | `stats.ttest_ind(a, b, equal_var=False)` | `t.test(a, b)` |
| First element | `x[0]` | `x[1]` |
| Missing value | `NaN` / `None` | `NA` |

> 💡 **How to choose?** Python is a general-purpose language: it excels as soon as you need to **put something into production**, automate, do machine learning (volume III) or process text. R excels at **exploratory statistical analysis and reports**. Many professionals use both. The strategy of this book: **Python as the main language**, with R alongside when it sheds light on a concept or is the natural tool.

> 📒 **Practice.** Workbook, chapter 4: application 4.2 (the receipt in R); exercise 4.4 (share of satisfied orders, in base R, with `dplyr` and with pandas).

> ✅ **Key takeaways**
> - R is a language designed for statistics; its operations are **vectorized** (element by element, without a loop).
> - Watch out for the differences from Python: you **count from 1**, the bounds of a slice are **included**, `x[-1]` means "everything except the first", and `<-` is the assignment.
> - The `data.frame` is the central object; `read.csv`, `summary`, `tapply` and `aggregate` cover most of data exploration.
> - `NA` stands for a missing value and **contaminates** calculations unless you write `na.rm = TRUE`.
> - The classical tools (`t.test`, `cor`, `lm`) are built in; `t.test` runs **Welch's** test by default.
> - The tidyverse (`filter`, `mutate`, `group_by`, `summarise`) chains "verbs" with `|>`, like pandas and SQL.
> - Finding the same numbers in two independent languages (mean 60.25; $t=5.565$) is the best of checks.


## 4.3 Algorithms and data structures

> 💡 **Intuition.** An **algorithm** is a precise method for solving a problem, like a recipe. A **data structure** is the way you store the ingredients. Two cooks can make the same dish, one in ten minutes because the ingredients are well organized, the other in two hours of rummaging through every drawer. In data science, this is the difference between a calculation that takes one second and one that never finishes.

This section is more "computer science" than the others: here you learn to **think through** a calculation, to **prove** it correct and to **count** its cost. Rest assured, everything starts from examples worked by hand.

### 4.3.1 What is an algorithm?

An algorithm is a sequence of **unambiguous** instructions which, for every valid input, **terminates** and produces the **right** output. So there are three requirements: be precise, **terminate**, be **correct**.

**Running example: find the largest order** in a list, without using `max`. Method: remember "the largest seen so far" and go through the list, updating it each time we find something better.

**By hand**, on $[44.8,\ 34.5,\ 88.2,\ 30.1,\ 110.1]$:

| Element read | Largest seen so far |
|---|---|
| 44.8 (we start with the first) | 44.8 |
| 34.5 | 44.8 (34.5 is smaller) |
| 88.2 | **88.2** (new record) |
| 30.1 | 88.2 |
| 110.1 | **110.1** (new record) |

Result: 110.1. In code:

```python
def largest(values):
    record = values[0]
    for v in values[1:]:
        if v > record:
            record = v
    return record

print(largest([44.8, 34.5, 88.2, 30.1, 110.1]))
```
<!--output-->
```text
110.1
```


> 📐 **Proof of correctness (by loop invariant).** An **invariant** is a property that is true *before* each turn of the loop, and that we prove as in a proof by induction.
>
> **Invariant:** after reading the first $k$ elements, `record` is the maximum of those $k$ elements.
>
> *Initialization* ($k=1$): `record` is the first element, which is indeed the maximum of a one-element list.
> *Maintenance*: suppose the invariant is true for $k$. We read element $v$, number $k+1$. If $v>$ `record`, the new record is $v$, which is greater than all the previous ones; otherwise `record` remains the maximum. In both cases the invariant is true for $k+1$.
> *End*: the `for` loop goes through a finite list: it **terminates** after $n-1$ turns. For $k=n$, the invariant says that `record` is the maximum of the **whole** list. $\blacksquare$
>
> *Cost:* exactly $n-1$ comparisons, whatever the list. We say that the algorithm is **linear** (section 4.8).

This habit (**invariant, termination, cost**) is the basic toolbox for any algorithm, including the most sophisticated ones.

### 4.3.2 Choosing your data structure

The four collections from 4.1.4 are not interchangeable: each one is **good** at some operations and **bad** at others.

| Need | Best structure | Why |
|---|---|---|
| Keep an order, access by position | **list** | `x[i]` is immediate |
| Find a value from a name or an identifier | **dictionary** | direct access by key |
| Know "have we already seen X?", remove duplicates | **set** | immediate membership test |
| Process in order of arrival | **queue** (`deque`) | immediate removal at the front |
| Go back (undo) | **stack** (a list used from the end) | last in, first out |

**Why is a dictionary or a set so fast?** They rely on a **hash table**: a function (the *hash*) turns the key into a slot number, and we go **directly** to that slot, without scanning anything. Imagine a cloakroom where each hanger carries a number computed from the customer's name: no need to go through all the coats. A list, on the other hand, must be scanned from left to right to know whether a value is in it: this is **linear search**, a `for` loop that compares each element with the target. Let us measure this scan in **number of comparisons** (a measure that does not depend on the computer) on the list `amounts` of the 400 amounts read in 4.1.9: finding 44.8, which comes first, costs **1** comparison; finding the largest order (255.7) costs **157**; and establishing that a value is **absent** (1.0) costs **400**.


When the value is **absent**, all 400 elements must be read to be sure: the worst case is proportional to the size of the list. A set or a dictionary, by contrast, answers in essentially one operation, whatever the number of elements. We will measure the gap in seconds in section 4.8; for now, remember the order of magnitude: for a million elements, a list must scan *up to a million* slots, while a set looks at *a few*.

A direct application: **counting the different amounts** and **the most frequent ones** (`amounts` is the list of the 400 amounts):

```python
from collections import Counter

print("distinct amounts:", len(set(amounts)), "out of", len(amounts), "orders")
print(Counter(amounts).most_common(3))      # a Counter is a counting dictionary
```
<!--output-->
```text
distinct amounts: 344 out of 400 orders
[(37.5, 4), (53.5, 4), (65.8, 3)]
```

A `Counter` is a dictionary specialized in counting: the key is the value, and its value is the number of occurrences. It is the ideal tool for a frequency table (3.1) built by hand.

### 4.3.3 Stacks and queues

Two very simple structures, defined by **the order** in which things go in and come out.

- The **stack** (**LIFO**: *last in, first out*): the last to arrive is the first to be served. A stack of plates: you always put down and pick up from the top. It is the mechanism behind your text editor's "undo" button, and behind your browser's **history**.
- The **queue** (**FIFO**: *first in, first out*): the first to arrive is the first to be served. The line at the checkout.

In Python, a stack is a simple list handled **from the end** (`append` to push, `pop` to pop). For a queue, we use `deque` (pronounced "deck"), because removing an element from the **front** of a list is slow, whereas a `deque` does it at constant cost.

```python
from collections import deque

stack = ["add bowl", "add cup", "add tray"]       # a list used from the end
print("undo:", stack.pop(), "| remaining:", stack)
queue = deque(["Leah", "Hugo", "Ines"])
print("served:", queue.popleft(), "| remaining:", list(queue))
```
<!--output-->
```text
undo: add tray | remaining: ['add bowl', 'add cup']
served: Leah | remaining: ['Hugo', 'Ines']
```

**Example: checking the parentheses of a formula (with a stack).** A spreadsheet must reject `=(B2+B3)*(1-(C2/100)` because a closing parenthesis is missing. How does a program detect it?

*Idea:* at each **opening** parenthesis, push; at each **closing** parenthesis, pop and check that it matches. The formula is correct if, **at the end**, the stack is empty and we never had to pop from an empty stack.

**By hand** on `(1+(2*3))`: `(` → stack `[(]`; `1`, `+` ignored; `(` → `[(, (]`; `2*3` ignored; `)` → pop: `[(]`; `)` → pop: `[]`. Empty stack at the end: balanced. On `(1+2))`: after the first `)` the stack is empty; the second `)` finds nothing to pop: **error**.

```python
def balanced(formula):
    openers, stack = {")": "(", "]": "[", "}": "{"}, []
    for c in formula:
        if c in "([{":
            stack.append(c)
        elif c in ")]}" and (not stack or stack.pop() != openers[c]):
            return False
    return not stack            # true only if everything has been closed

print([balanced(t) for t in ["(1+(2*3))", "(1+2))", "(1-(C2/100)", "[(1+2]*3)", ""]])
```
<!--output-->
```text
[True, False, False, False, True]
```

The case `[(1+2]*3)` is instructive: there are as many openers as closers, but they are **badly nested**: simple counting would not be enough, but the stack is. That is why all compilers and formula parsers use this structure.

With a queue, you can also **simulate** a checkout or a packing workshop: orders arrive, wait their turn, are processed one by one. This is the first step toward the **queueing theory** related to chapter 2 (Poisson process and exponential distribution). The workbook offers a complete simulation (application 4.3).

### 4.3.4 Recursion: a function that calls itself

A function is **recursive** when it solves a problem by calling itself on a **smaller** problem. For it to work, two ingredients are always needed:

1. a **base case** (the smallest problem, solved directly);
2. a **general case** that reduces the problem to a **strictly smaller** one.

Without them, the function calls itself forever (Python eventually stops with a `RecursionError`).

**First example: the factorial.** $n!=n\times(n-1)!$ with $0!=1$. It counts the ways of ordering $n$ objects (1.6). **By hand**: $4!=4\times3!=4\times3\times2!=4\times3\times2\times1!=24$.

```python
def factorial(n):
    if n == 0:                           # base case
        return 1
    return n * factorial(n - 1)          # general case: a smaller problem

print([factorial(n) for n in range(7)])
```
<!--output-->
```text
[1, 1, 2, 6, 24, 120, 720]
```

> 📐 **Proof (by induction).** *Termination*: at each call, $n$ decreases by 1 and remains an integer $\ge0$, so we must reach the base case. *Correctness*: `factorial(0)` returns $1=0!$ (base). If `factorial(n-1)` returns $(n-1)!$ (hypothesis), then `factorial(n)` returns $n\times(n-1)!=n!$. $\blacksquare$ It is the same induction as in mathematics: writing a recursive function *is* writing a proof by induction.

**A natural application: walking through a tree.** The shop's catalog is a dictionary of dictionaries: categories containing subcategories containing products `(price, stock)`. We want the **total value of the stock**. The difficulty: we do not know how many levels there are. Recursion handles it naturally: *the value of a category is the sum of the values of its elements, the value of a product is price × stock.*

**By hand**: blue bowl $12.5\times10=125$; green bowl $12.5\times4=50$; cup $8\times20=160$; candle $15.9\times6=95.4$; tray $45\times2=90$. Total: $520.4$ dollars. The function below finds it on this catalog.


```python
def stock_value(node):
    if isinstance(node, tuple):                     # base case: a product (price, stock)
        price, stock = node
        return price * stock
    return sum(stock_value(child) for child in node.values())   # a category

print(f"${stock_value(catalog):.1f}")
```
<!--output-->
```text
$520.4
```

**The danger: naive recursion can be catastrophic.** The Fibonacci numbers ($F_0=0$, $F_1=1$, $F_n=F_{n-1}+F_{n-2}$) can be coded in two recursive lines, but the program **keeps redoing the same calculations**: to compute `fib(5)`, it computes `fib(3)` twice, `fib(2)` three times, and so on. Counting the calls made by the naive version, we find 177 calls for $n=10$, 21,891 for $n=20$ and **242,785** for $n=25$. Adding a single line, the `lru_cache` decorator, which remembers every result already computed, changes everything:


```python
from functools import lru_cache

@lru_cache(maxsize=None)       # "memoization": remember the results already computed
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)

print(fib(25))
```
<!--output-->
```text
75025
```

The number of calls of the naive version **explodes** (it is itself of the order of $F_n$, so it grows by about 62% at each step), whereas the version that **remembers** computes each value only once (26 real executions for $n=25$). Same problem, same result, orders of magnitude apart: this is what complexity is all about (section ➕ 4.8). Memoization is the first idea of **dynamic programming**, widely used in optimization.

> ⚠️ **Recursion or loop?** Any recursive algorithm can be written with a loop (and vice versa). Recursion is often more *readable* for **tree-like** structures (catalog, folders, expressions); a loop uses less memory. Python limits the recursion depth to about 1,000 calls: beyond that, prefer a loop.

### 4.3.5 Searching: from the list to binary search

Back to the **linear search** of 4.3.2: on an arbitrary list, it is unavoidable. But if the list is **sorted**, we can do much better, as when you look up a word in a paper dictionary: you open it in the middle, you see whether the word comes before or after, and you eliminate **half** the pages in one go. This is **binary search**.

**By hand.** A sorted list of 9 amounts: $[8,\ 15,\ 22,\ 31,\ 40,\ 47,\ 58,\ 66,\ 79]$ (indices 0 to 8). We are looking for 47.

| Step | Index zone $[l,r]$ | Middle $m=\lfloor(l+r)/2\rfloor$ | Value | Decision |
|---|---|---|---|---|
| 1 | $[0,8]$ | 4 | 40 | $40<47$: search on the right, $l=5$ |
| 2 | $[5,8]$ | 6 | 58 | $58>47$: search on the left, $r=5$ |
| 3 | $[5,5]$ | 5 | 47 | found! |

Three steps instead of six for linear search. The program (it returns the position, or $-1$):

```python
def binary_search(ordered, target):
    """Return the position of the target, or -1. The list must be sorted."""
    l, r = 0, len(ordered) - 1
    while l <= r:
        m = (l + r) // 2
        if ordered[m] == target:
            return m
        elif ordered[m] < target:
            l = m + 1
        else:
            r = m - 1
    return -1

print(binary_search([8, 15, 22, 31, 40, 47, 58, 66, 79], 47))
```
<!--output-->
```text
5
```


> 📐 **Proof of correctness and termination.**
>
> **Invariant:** *if the target is in the list, it is at an index between $l$ and $r$ inclusive.*
> *Initialization*: $l=0$, $r=n-1$: the whole list. *Maintenance*: if `ordered[m] < target`, since the list is sorted, all the elements with index $\le m$ are $<$ target: we can eliminate them, hence $l=m+1$. Symmetrically if `ordered[m] > target`. The invariant remains true. *Conclusion*: if the loop stops because $l>r$, the zone is empty, so the target is absent (we return $-1$); if it stops on `ordered[m] == target`, we have won.
>
> **Termination and cost:** let $s=r-l+1$ be the size of the zone. At each turn, the new zone has at most $\lfloor s/2\rfloor$ elements (we have eliminated the middle and one half). After $k$ turns, the size is at most $\lfloor n/2^k\rfloor$, which becomes $0$ as soon as $2^k>n$. The algorithm therefore stops in **at most $\lfloor\log_2 n\rfloor+1$ turns**. $\blacksquare$

Let us check the theoretical bound on our 400 sorted amounts, by searching for **each** of the 400 amounts and noting the worst case: we observe at most **9** comparisons (the bound is $\lfloor\log_2 400\rfloor+1=9$), **7.42** on average, and 8 for an absent value such as 1.0.


The worst case observed does respect the bound (at most 9 comparisons for 400 elements, and 8 for an absent value such as 1.0, against 400 for the linear search of that same value). For **a million** elements: only $\lfloor\log_2 10^6\rfloor+1=20$ comparisons. This is the power of the logarithm: each doubling of the size costs only **one** more comparison.

**An application: the free delivery threshold.** A sorted list and binary search answer the question "what share of orders exceeds $s$ dollars?": the `bisect` module contains a ready-made binary search. With our amounts, a threshold of **\$70** concerns 29.2% of the orders, roughly the 30% that an owner might aim for; the 70% quantile (\$68.90) points to the same place. With a search algorithm, we have found what the quantiles of 3.1.3 gave directly: a good way to understand what "quantile" means, *the position in the sorted list*. The workbook details this calculation (application 4.4).

### 4.3.6 Sorting

**Sorting** is one of the most studied problems. It is used everywhere: ranking customers, computing a median, preparing a binary search. Let us look at two algorithms: a simple one and an efficient one.

**Insertion sort.** We proceed as with playing cards: we take the elements one by one and **insert** each one in its place in the part already sorted.

**By hand** on $[30,\ 12,\ 25,\ 8,\ 19]$ (the sorted part is to the left of the double bar ‖):

| Step | List | Action |
|---|---|---|
| start | [30 ‖ 12, 25, 8, 19] | |
| 1 | [12, 30 ‖ 25, 8, 19] | 12 moves ahead of 30 |
| 2 | [12, 25, 30 ‖ 8, 19] | 25 moves ahead of 30 |
| 3 | [8, 12, 25, 30 ‖ 19] | 8 moves ahead of all |
| 4 | $[8, 12, 19, 25, 30]$ | 19 slots in between 12 and 25 |


The program takes about ten lines (two nested loops: one goes through the elements, the other shifts the larger ones to the right); the proof below says more than the code.

> 📐 **Correctness.** *Invariant:* before turn $i$, the first $i$ elements of `a` are sorted (and they are the first $i$ original elements). At turn $i$, we shift to the right all the elements greater than $x$, then place $x$ just before them: the first $i+1$ elements are sorted. At the end ($i=n$), everything is sorted. *Termination:* two bounded loops. *Cost:* at worst (a list sorted in reverse), turn $i$ makes $i$ comparisons, that is $1+2+\dots+(n-1)=n(n-1)/2$ comparisons in total, of the order of $n^2$. $\blacksquare$

**Merge sort** applies the "**divide and conquer**" strategy: we cut the list in two, sort each half (recursively), then **merge** the two sorted halves. Merging is easy: compare the first elements of the two halves, take the smaller one, and start again, like two lines of people being interleaved.

**By hand** on $[44,\ 12,\ 30,\ 8,\ 25,\ 19]$: we cut into $[44,12,30]$ and $[8,25,19]$; each is sorted into $[12,30,44]$ and $[8,19,25]$; the merge gives $8<12$ → 8; $12<19$ → 12; $19<30$ → 19; $25<30$ → 25; what remains is $30,\,44$: $[8,12,19,25,30,44]$.

```python
def merge_sort(items):
    if len(items) <= 1:                              # base case
        return items
    l, r = merge_sort(items[:len(items) // 2]), merge_sort(items[len(items) // 2:])
    merged = []
    while l and r:                                   # interleave the two sorted halves
        merged.append(l.pop(0) if l[0] <= r[0] else r.pop(0))
    return merged + l + r

print(merge_sort([44, 12, 30, 8, 25, 19]))
```
<!--output-->
```text
[8, 12, 19, 25, 30, 44]
```

To **measure** the costs, we add a comparison counter to both algorithms (measuring versions, not shown here):


Let us compare the two on our 400 amounts. Insertion sort makes **41,010** comparisons, merge sort **2,972**; both give the same result as `sorted()`, and the formulas $n^2/4=40{,}000$ and $n\log_2 n\approx3{,}458$ give the right order of magnitude.


On average, insertion sort makes of the order of $n^2/4$ comparisons (nearly fourteen times more than merge sort here), and merge sort of the order of $n\log_2 n$. For 400 elements, that is the difference between "good" and "very good"; for 10 million, between a few seconds and several days. Python's built-in sort, `sorted`, uses a highly optimized hybrid algorithm (*Timsort*) with cost $n\log n$: **in practice, always use `sorted()` or `.sort()`**, but understanding what it does lets you reason about its cost.

> 💡 **A sort is called stable** if it leaves elements that are "equal" for the sorting criterion in their original order. Python's `sorted` guarantees this, and it lets you chain successive sorts: sorting first by amount, then by channel, gives the orders **arranged by channel and, within each channel, by increasing amount**.

```python
sample = [("Website", 40.1), ("Shop", 65.8), ("Website", 19.6), ("Shop", 17.4), ("Social", 30.1)]
print(sorted(sorted(sample, key=lambda o: o[1]), key=lambda o: o[0]))   # stable: the order by amount is kept
```
<!--output-->
```text
[('Shop', 17.4), ('Shop', 65.8), ('Social', 30.1), ('Website', 19.6), ('Website', 40.1)]
```

### 4.3.7 One last application: the "top k"

The owner asks: "What are my **five largest orders**?" We could sort the 400 amounts and then take the last five (cost of the order of $n\log n$). But that is wasteful: we do not need *everything* to be sorted. A structure called a **heap** efficiently maintains the $k$ largest seen so far, at a cost of the order of $n\log k$. The `heapq` module provides it:

```python
import heapq

print(heapq.nlargest(5, amounts))
print(sorted(amounts, reverse=True)[:5])        # same answer, but sorting everything
```
<!--output-->
```text
[255.7, 243.8, 217.1, 212.4, 208.8]
[255.7, 243.8, 217.1, 212.4, 208.8]
```

The two lists are identical, with the `heapq` version costing less when $k\ll n$ (think of the *ten* best customers out of *ten million*). This reflex, **not doing more work than necessary**, is one of the most rewarding habits in scientific programming.

> 📒 **Practice.** Workbook, chapter 4: applications 4.3 (the queue at the workshop) and 4.4 (free delivery threshold); exercises 4.5 to 4.8 (stack and reverse Polish notation, a queue with two packers, a variant of binary search, stable sort).

> 🧪 **Going further.** The same ideas (hashing, sorting, binary search, trees) are at the heart of **databases**: the **index** of an SQL table (chapter 5) is precisely a sorted tree that makes binary search possible; `GROUP BY` relies on hash tables or sorts. Understanding this section means understanding why a query is fast or slow.

> ✅ **Key takeaways**
> - An algorithm must be **precise, terminate, and be correct**; we prove it with an **invariant** (true at every turn) and a **termination** argument; we measure its cost in **number of operations**.
> - **List**: order and position; **dictionary / set**: immediate access and membership test (hash table); **stack**: last in, first out; **queue**: first in, first out.
> - **Recursion** requires a base case and a strictly smaller problem; it is proved by induction. Without care (memoization), it can redo an exponential number of calculations.
> - **Binary search** (sorted list) costs at most $\lfloor\log_2 n\rfloor+1$ comparisons: 9 for 400 elements, 20 for a million.
> - **Insertion sort** costs of the order of $n^2$, **merge sort** of the order of $n\log n$; in practice we use `sorted()`, which is stable.
> - Sort only what is needed: for the "top $k$", `heapq.nlargest` is enough.


## 4.4 NumPy and pandas: working with data

> 💡 **Intuition.** "Plain" Python (section 4.1) can do calculations, but it becomes slow and wordy as soon as there are thousands of numbers to process. Two libraries changed that, and today they are **the** foundation of data science in Python:
>
> - **NumPy** adds a new type of object, the **array** (`ndarray`), which lets you compute on *a whole column of numbers in one go*, at close to native speed;
> - **pandas** builds a **labeled table** on top of it (the `DataFrame`): columns with a name and a type, rows with a label, dates, missing values… in short, a programmable spreadsheet, with no mouse and no size limit.
>
> The owner is used to Excel. Everything we are about to do here, she could do by hand in a spreadsheet, but for 400 rows it would be tedious, and for 400,000 rows it would be impossible. Above all, **code can be replayed**: you fix a mistake, run it again, and every analysis is up to date.

> 🧭 **How to read this section.** It is long because pandas is *the* tool you will use every day. The first four parts (4.4.1 to 4.4.4) cover NumPy; the rest covers pandas. Each idea is introduced with a **small example worked by hand**, then applied to the shop's 400 orders. If you are in a hurry, read at least 4.4.5 to 4.4.9, then the conclusion in 4.4.13.

### 4.4.1 NumPy: why an array is not a list

The owner wants to display the price with tax of five items, starting from their prices before tax (the tax rate is 19%). With an ordinary Python **list**, you write a loop:

```python
import numpy as np

print([round(p * 1.19, 2) for p in [10, 20, 5, 40, 15]])      # with a list: a loop
```
<!--output-->
```text
[11.9, 23.8, 5.95, 47.6, 17.85]
```

By hand: $10\times1.19=11.90$, $20\times1.19=23.80$, $5\times 1.19 = 5.95$, $40\times1.19=47.60$ and $15\times1.19=17.85$. The result is what we expected. With a **NumPy array**, the loop disappears:

```python
before_tax = np.array([10, 20, 5, 40, 15])
print(before_tax * 1.19)
print(type(before_tax), before_tax.dtype, before_tax.shape)
```
<!--output-->
```text
[11.9  23.8   5.95 47.6  17.85]
<class 'numpy.ndarray'> int64 (5,)
```

A single operation, `before_tax * 1.19`, applies **to every element**: we say it is **vectorized**. This is more than a convenient notation: Python lists are collections of arbitrary objects (an integer, then some text, then another list…), whereas a NumPy array is a **homogeneous block of memory** (here 64-bit integers, `dtype=int64`) processed by compiled C code. Hence two differences that everyone runs into one day:

```python
print([10, 20] * 2)               # list: * 2 repeats the list
print(np.array([10, 20]) * 2)     # array: * 2 multiplies every element
```
<!--output-->
```text
[10, 20, 10, 20]
[20 40]
```

> ⚠️ **Classic pitfall.** On a list, `*` and `+` **repeat** and **concatenate**. On an array, they **calculate**. If you see a list of 10,000 numbers "double in length" instead of doubling in value, someone forgot to use an array.


Let us measure the speed gap on one million prices: a loop `[v * 1.19 for v in as_list]` against the vectorized operation `x * 1.19`. Both give exactly the same results, and the NumPy version is **at least 5 times faster**; the exact times depend on your machine, so we keep only this robust conclusion. On calculations heavier than this simple multiplication, the gap is counted in **tens, even hundreds of times**. This is why we always try to **vectorize**: write `x * 1.19` rather than a `for` loop.

> ✅ **Key takeaway.** A NumPy array = a block of numbers **of the same type**, on which operations apply **element by element**, and fast. Golden rule: *no `for` loop over data, unless you really have no choice.*

### 4.4.2 Creating, indexing, slicing

A few common ways to build arrays:

```python
print(np.arange(0, 10, 2))            # from 0 to 10 (excluded), in steps of 2
print(np.linspace(0, 1, 5))           # 5 evenly spaced points between 0 and 1
print(np.zeros(3), np.ones(3))        # all 0s, all 1s
```
<!--output-->
```text
[0 2 4 6 8]
[0.   0.25 0.5  0.75 1.  ]
[0. 0. 0.] [1. 1. 1.]
```

An array has three characteristics you should always keep in mind: its **shape** (`shape`), its number of dimensions (`ndim`) and its type (`dtype`). Take the weekly sales (in \$) of the shop's three channels over four weeks: a **matrix** with 3 rows (channels) and 4 columns (weeks), exactly like those in chapter 1.

| | Week 1 | Week 2 | Week 3 | Week 4 |
|---|---|---|---|---|
| Social | 120 | 150 | 90 | 140 |
| Website | 90 | 100 | 120 | 70 |
| Shop | 60 | 50 | 90 | 105 |

```python
A = np.array([[120, 150,  90, 140],
              [ 90, 100, 120,  70],
              [ 60,  50,  90, 105]])
print(A.shape, A.ndim, A.dtype, A.size)
```
<!--output-->
```text
(3, 4) 2 int64 12
```

**Indexing.** You refer to an element with `A[row, column]`, counting **from 0** (as everywhere in Python). Here are a few examples to check *against the table above* before you look at the output:

- `A[1, 2]`: row 1 (Website), column 2 (week 3) → **120**;
- `A[0]`: the whole of row 0 (Social);
- `A[:, 3]`: the whole of column 3 (week 4); the ":" means "everything";
- `A[0:2, 1:3]`: rows 0 and 1, columns 1 and 2 (the end bound is **excluded**).

```python
print(A[1, 2])
print(A[0])
print(A[:, 3])
print(A[0:2, 1:3])
```
<!--output-->
```text
120
[120 150  90 140]
[140  70 105]
[[150  90]
 [100 120]]
```

**Filtering with a boolean mask.** Comparing an array with a number produces an array of `True`/`False` of the same shape: the **mask**. Used as an index, it keeps only the `True` cells.

```python
mask = A > 100
print(A[mask])                   # sales strictly above $100
print("how many?", mask.sum())   # True counts as 1, so this counts the true cells
```
<!--output-->
```text
[120 150 140 120 105]
how many? 5
```

In the mask we count 5 true cells: 120, 150 and 140 (Social), 120 (Website, week 3) and 105 (Shop, week 4). Note that the Website's 100 (week 2) is **not** counted: the condition is "strictly greater than 100". Summing a mask is a very useful trick: it **counts** the `True` values.

To combine two conditions, use `&` (and), `|` (or) and `~` (not), **with parentheses**:

```python
print(A[(A > 80) & (A < 130)])      # between 80 and 130, both excluded
```
<!--output-->
```text
[120  90  90 100 120  90 105]
```

> ⚠️ **A slice is a view, not a copy.** Cutting a piece out of an array with `:` does not copy the data: the slice is a **window** onto the original array. Changing the window changes the original! To get an independent copy, write `.copy()` explicitly.

```python
C = A.copy()
window = C[0, :]       # a view of the Social row
window[0] = 999
print(C[0, 0], "<- changed through the view;  A[0, 0] =", A[0, 0], "(intact, because C is a copy)")
```
<!--output-->
```text
999 <- changed through the view;  A[0, 0] = 120 (intact, because C is a copy)
```

Finally, an array has **a single type**: if you mix integers and decimals, everything becomes decimal (`np.array([1, 2, 3.5])` gives `[1. 2. 3.5]`). And an array of integers cannot represent a missing value, which will be one more reason to like pandas (4.4.11).


### 4.4.3 Broadcasting: computing with arrays of different shapes

What happens if you write `A - m`, where $A$ is a $3\times 4$ matrix and $m$ a vector of 4 numbers? Mathematically, the subtraction is not defined (the shapes differ); NumPy, however, **stretches** the smaller array so that it fits: this is **broadcasting**.

Back to the owner's example. She wants to know, for each week, **how far each channel is from that week's mean**. Mean of week 1: $(120+90+60)/3=90$. Week 2: $(150+100+50)/3=100$. Week 3: $(90+120+90)/3=100$. Week 4: $(140+70+105)/3=105$. So $m=(90,\,100,\,100,\,105)$ and, for example, Social in week 1 is $120-90=+30$ away.

![Broadcasting: the vector m (4 numbers) is "stretched" over the three rows of A, then the subtraction is done cell by cell.](figures/ch04-broadcasting.png)

```python
m = A.mean(axis=0)       # mean of each column (axis=0: the rows are "collapsed")
print("weekly means:", m)
print(A - m)
```
<!--output-->
```text
weekly means: [ 90. 100. 100. 105.]
[[ 30.  50. -10.  35.]
 [  0.   0.  20. -35.]
 [-30. -50. -10.   0.]]
```

The result matches the values in the drawing: `30` for Social in week 1, `-35` for the Website in week 4, and so on.

> 📐 **The broadcasting rule.** NumPy compares shapes **starting from the right**. Two dimensions are compatible if they are **equal** or if one of them is **1** (it is then stretched). A dimension missing on the left counts as 1.
>
> - $(3,4)$ and $(4,)$: $4=4$ ✓, then the 3 has nothing opposite it → compatible, result $(3,4)$;
> - $(3,4)$ and $(3,1)$: $4$ vs $1$ ✓, $3=3$ ✓ → compatible, result $(3,4)$;
> - $(3,4)$ and $(3,)$: $4$ vs $3$ ✗ → **error**.

To subtract the **mean of each row** this time (each channel's average sales), you need a *column* vector of shape $(3,1)$. The argument `keepdims=True` keeps the collapsed dimension with size 1, which makes broadcasting possible:

```python
channel_means = A.mean(axis=1, keepdims=True)
print(channel_means.shape, "->", channel_means.ravel())
print(A - channel_means)
```
<!--output-->
```text
(3, 1) -> [125.    95.    76.25]
[[ -5.    25.   -35.    15.  ]
 [ -5.     5.    25.   -25.  ]
 [-16.25 -26.25  13.75  28.75]]
```

By hand: the mean for Social is $(120+150+90+140)/4=125$, so the first row becomes $(-5,\ 25,\ -35,\ 15)$. And if you forget `keepdims`? NumPy refuses and says so clearly (`operands could not be broadcast together with shapes (3,4) (3,)`), which is a reminder of the rule.


> 💡 **Standardizing columns.** In chapter 1 we saw that modeling algorithms like variables to be on the same scale. Standardizing each column (subtract its mean, divide by its standard deviation) takes no loop, thanks to broadcasting: `(X - X.mean(axis=0)) / X.std(axis=0, ddof=1)`. You will do it with pandas in section 4.4.7.

### 4.4.4 Aggregating, sorting, drawing at random

The summary functions (`sum`, `mean`, `std`, `min`, `max`…) take an **`axis`** argument that chooses the direction of the calculation. A way to remember it: *`axis` is the dimension that disappears*.

| Call | What disappears | Result for our $A$ ($3\times4$) |
|---|---|---|
| `A.sum()` | everything | a single number (total revenue) |
| `A.sum(axis=0)` | the rows | one total **per week** (4 numbers) |
| `A.sum(axis=1)` | the columns | one total **per channel** (3 numbers) |

```python
print("grand total :", A.sum())
print("per week    :", A.sum(axis=0))
print("per channel :", A.sum(axis=1))
```
<!--output-->
```text
grand total : 1185
per week    : [270 300 300 315]
per channel : [500 380 305]
```

Checking by hand: Social $120+150+90+140=500$, Website $90+100+120+70=380$, Shop $60+50+90+105=305$, which makes \$1,185 in total, and that is also the sum of the weekly totals ($270+300+300+315$).

Other frequent operations: `np.cumsum` (cumulative sum), `np.diff` (successive differences), `np.sort` and `np.argsort` (the sort, and the order that would sort).


> ⚠️ **`ddof` again.** As with `np.std` in section 3.1.4, NumPy divides by $n$ by default. To estimate a population's variance from a sample, you need **`ddof=1`** (division by $n-1$). pandas, on the other hand, uses $n-1$ by default: a gap between `np.std(x)` and `series.std()` is therefore not a bug.

**Random numbers.** We have been using the random number generator since chapter 2: you create it once with a **seed**, then you draw.


With 100,000 simulated days (`rng.normal(120, 15, size=100_000)`), the simulated mean is 119.9 and the share of days with more than 150 sales is 0.0233. The mean of a boolean mask is the **proportion** of `True`: it is the most economical way to estimate a probability by simulation. We recover (very nearly) the 2.3% worked out by hand in 2.2 for a day more than two standard deviations above the mean.

Finally, NumPy can do the linear algebra of chapter 1: matrix product `@`, transpose `.T`, inverse, eigenvalues, solving systems, and more.

```python
M = np.array([[2.0, 1.0], [1.0, 3.0]])
b = np.array([5.0, 10.0])
print("solution of M x = b:", np.linalg.solve(M, b))
```
<!--output-->
```text
solution of M x = b: [1. 3.]
```

By hand: $2x+y=5$ and $x+3y=10$ give $x=1$, $y=3$. (`np.linalg` can also invert, compute eigenvalues, and so on: see chapter 1.)

> ✅ **Key takeaways (NumPy).** (1) array = a single type + a shape; (2) index with `[row, column]`, slices `a:b` (end excluded) and boolean masks; (3) **broadcasting** stretches dimensions of size 1; (4) `axis` = the dimension that disappears; (5) a slice is a **view**: use `.copy()` to work without risk.

### 4.4.5 pandas: Series and DataFrame

NumPy only knows numbers stored in numbered cells. But a real data table is made of **named** columns ("amount", "channel") of **different types** (numbers, text, dates), with rows you want to be able to **identify**. That is what pandas does.

Two objects are enough to get started:

- the **Series**: one column, that is, a NumPy array with an **index** (one label per value) and a name;
- the **DataFrame**: a table of several Series sharing the same index.


```python
import pandas as pd

sales = pd.Series([500, 380, 305], index=["Social", "Website", "Shop"], name="sales")
print(sales)
print("by label:", sales["Website"], "| by position:", sales.iloc[2])
```
<!--output-->
```text
Social     500
Website    380
Shop       305
Name: sales, dtype: int64
by label: 380 | by position: 305
```

You can build a `DataFrame` from a dictionary "column name → values", for example:

```python
mini = pd.DataFrame({"channel": ["Social", "Website", "Shop"], "sales": [500, 380, 305],
                     "open_on_sunday": [True, True, False]})
print(mini.dtypes)
```
<!--output-->
```text
channel             str
sales             int64
open_on_sunday     bool
dtype: object
```

Each column has **its own** type: `str` (text), `int64` (integers), `bool` (true/false).

> 🧪 **pandas 3.0: text now has its own type.** In versions of pandas before 3.0, text columns had the type `object` ("anything at all"). Since **version 3.0**, they have a dedicated type, displayed as `str`, which is faster, uses less memory, and represents missing values in a uniform way. If you read an old tutorial that shows `dtype: object` for a text column, do not worry: only the display has changed. This book was run with pandas 3.0.

**Loading the data file.** Here is the file `data/orders.csv` from chapter 3:

```python
df = pd.read_csv("data/orders.csv")
print(df.shape)
print(df.head(3))
```
<!--output-->
```text
(400, 4)
   channel  amount  delivery_days  satisfaction
0     Shop    44.8              0             4
1  Website    34.5              2             4
2   Social    88.2              5             4
```


`info()` is the best first reflex: number of rows, name and type of each column, number of **non-null** values (here, 400 everywhere: no missing values) and memory used.

The file contains no **date**, yet most real sales data have one. To illustrate working with dates (4.4.12) and with several tables (4.4.10), we will **add two simulated columns**: the date of each order (spread over 20 weeks starting on Monday, January 5, 2026) and a customer number (120 possible customers). The simulation is reproducible thanks to the seed (the code is given in the setup of the workbook, chapter 4); the `date` column has the type `datetime64`, and `order_id` numbers the orders chronologically:


```python
print(df.head(4))
```
<!--output-->
```text
   order_id  channel  amount  delivery_days  satisfaction       date  customer_id
0         1  Website    49.9              8             2 2026-01-05          100
1         2   Social    21.5              3             4 2026-01-05           46
2         3     Shop    34.2              0             4 2026-01-05           26
3         4  Website   103.0              3             5 2026-01-05           97
```

Note that pandas knows that `date` is not text but real dates, which you can calculate with. One last reflex, the statistical summary (here, for the amount):

```python
print(df["amount"].describe().round(2))
```
<!--output-->
```text
count    400.00
mean      60.25
std       38.02
min        8.60
25%       34.18
50%       51.00
75%       75.82
max      255.70
Name: amount, dtype: float64
```

### 4.4.6 Selecting: columns, rows, conditions

There are several tools for selecting, summarized in the table below. Let us take a very small table to see clearly what happens:

```python
small = df[["order_id", "channel", "amount"]].head(5)
print(small)
```
<!--output-->
```text
   order_id  channel  amount
0         1  Website    49.9
1         2   Social    21.5
2         3     Shop    34.2
3         4  Website   103.0
4         5   Social    26.7
```

| I want… | I write | Note |
|---|---|---|
| one column | `small["amount"]` | gives a Series |
| several columns | `small[["channel", "amount"]]` | **double brackets**: a list of names |
| rows **by position** | `small.iloc[1:3]` | `iloc` = *integer location*; end **excluded** |
| rows **by label** | `small.loc[1:3]` | `loc` = *label*; end **included**! |
| rows by condition | `small[small["amount"] > 50]` | boolean mask, as in NumPy |

```python
print(small[["channel", "amount"]].iloc[1:3])      # by position: end excluded
print(small.loc[1:3, ["channel", "amount"]])       # by label: end INCLUDED
```
<!--output-->
```text
  channel  amount
1  Social    21.5
2    Shop    34.2
   channel  amount
1   Social    21.5
2     Shop    34.2
3  Website   103.0
```

> ⚠️ **`iloc` excludes the end, `loc` includes it.** `iloc[1:3]` returns rows 1 and 2; `loc[1:3]` returns rows 1, 2 **and 3** (because you are naming labels, and you want "from 1 through 3"). It is one of the most common slips.

**Filtering with conditions.** The operators `&`, `|`, `~` require **parentheses** around each condition (because `&` is evaluated before `>`):

```python
big_social = df[(df["channel"] == "Social") & (df["amount"] > 100)]
print("Social orders above $100:", len(big_social))
print(df.query("channel == 'Website' and delivery_days >= 7").shape[0])     # the same idea, written like a sentence
```
<!--output-->
```text
Social orders above $100: 11
21
```

The `query` method accepts a condition written like a sentence: it reads better when conditions are long. Two other handy forms: `isin([...])` (belongs to a list) and `between(a, b)` (bounds included). To **sort** and look for extremes, there is `sort_values`; `nsmallest(3, "amount")` directly gives the three smallest:

```python
print(df.sort_values("amount", ascending=False).head(3)[["order_id", "channel", "amount"]])
```
<!--output-->
```text
     order_id  channel  amount
380       381  Website   255.7
102       103  Website   243.8
198       199  Website   217.1
```

### 4.4.7 Creating and transforming columns

You get a new column by assigning it, with **vectorized** operations (as in NumPy, no loop):

```python
df["fast_delivery"] = df["delivery_days"] <= 3
df["big_order"] = np.where(df["amount"] >= 100, "yes", "no")
print(df[["channel", "amount", "big_order", "fast_delivery"]].head(3))
```
<!--output-->
```text
   channel  amount big_order  fast_delivery
0  Website    49.9        no          False
1   Social    21.5        no           True
2     Shop    34.2        no           True
```

For text, the `.str` prefix gives access to all of Python's methods (`upper`, `lower`, `contains`, `replace`, `split`…), applied to **each element** of the column: for example `df["channel"].str.upper()`.

**Cutting a continuous variable into classes.** `pd.cut` makes classes with bounds you choose, `pd.qcut` makes classes of equal size (by quantiles). For example, four order sizes: "small" (under \$30), "medium" (30 to 60), "large" (60 to 100) and "very large" (over 100):

```python
labels = ["small", "medium", "large", "very large"]
df["order_size"] = pd.cut(df["amount"], bins=[0, 30, 60, 100, np.inf], labels=labels)
print(df["order_size"].value_counts().reindex(labels))
```
<!--output-->
```text
order_size
small          76
medium        160
large         112
very large     52
Name: count, dtype: int64
```


Notice the difference: with `cut`, the classes are **defined by you** and their counts are unequal; with `qcut`, the counts are **equal** (400 / 4 = 100) and the bounds adapt to the data.

**Replacing values from a dictionary** is done with `map`: `df["satisfaction"].map({1: "very unhappy", 2: "unhappy", 3: "neutral", 4: "happy", 5: "very happy"})` replaces each rating with its label (195 orders are "happy" and 104 "very happy").

**Standardizing**, as announced at the end of 4.4.3, is done on a whole column:


By construction, $z$ has a mean of zero and a standard deviation of 1. Seven orders are beyond 3 standard deviations. If the amounts followed a normal distribution, we would expect only about **one** out of 400 (the probability of being more than 3 standard deviations away is 0.27%, according to the reference values in 2.2). Finding seven confirms what we saw in 3.1.5: the distribution of amounts has a **heavy right tail**.

> 💡 **`apply`: keep it as a last resort.** If a transformation has no vectorized version, `df["col"].apply(my_function)` calls your function **row by row**: convenient, but slow (a Python loop in disguise). The reflex: look for a vectorized operation first (`.str`, `np.where`, `cut`, `map`, arithmetic operators…). On our 400 rows the difference is invisible; when we repeat the amounts 500 times (200,000 rows), `apply` gives the same result as the vectorized version `np.where(big > 50, big * 1.19, big)` but turns out to be **slower**.


### 4.4.8 Copies, views and the pitfalls of pandas 3.0

One question keeps coming back: *if I change a piece of my table, do I also change the original?* In older versions of pandas, the answer depended on obscure details (this was the famous `SettingWithCopyWarning`). **Since pandas 3.0, the rule is simple: *copy-on-write*.** Any object derived from another behaves like **an independent copy**; changing one never changes the other.

```python
amounts = df["amount"]                 # a Series derived from df
amounts.iloc[0] = -1                   # we change it…
print("df['amount'] in the first row:", df["amount"].iloc[0], "(unchanged)")
```
<!--output-->
```text
df['amount'] in the first row: 49.9 (unchanged)
```

The most important consequence: **chained assignment** (`df[condition]["column"] = value`) **no longer works**, because `df[condition]` builds a temporary copy that you change and then throw away. pandas 3.0 even issues a warning (`ChainedAssignmentError`). Let us check:

```python
copy = df.copy()
copy[copy["channel"] == "Website"]["amount"] = 0           # ✗ chained assignment: no effect
copy.loc[copy["channel"] == "Website", "amount"] = 0       # ✓ the right way to write it
print(int((copy["amount"] == 0).sum()), "amounts set to zero")
```
<!--output-->
```text
148 amounts set to zero
```


With the wrong way, **no** amount is changed (0); with the right one, 148 are: the Website's 148 orders.

> ✅ **The right way, always: `df.loc[condition, "column"] = value`.** A single operation that names both the rows and the column. And to *really* keep an intact copy before changing anything: `df2 = df.copy()`.

### 4.4.9 Grouping: "split-apply-combine" (`groupby`)

This is the most important pandas tool for answering questions such as *"what is the average amount **per channel**?"* or *"how many orders **per week**?"* The method is called **split-apply-combine**:

1. **split** the table into groups (one channel value = one group);
2. **apply** a calculation to each group (mean, sum, count…);
3. **combine** the results into a new table.

Let us do it **by hand** on six orders:

| Order | Channel | Amount |
|---|---|---|
| 1 | Social | 20 |
| 2 | Website | 30 |
| 3 | Social | 40 |
| 4 | Website | 50 |
| 5 | Shop | 100 |
| 6 | Website | 70 |

Groups: Social $\{20,40\}$, Website $\{30,50,70\}$, Shop $\{100\}$. Means: $30$, $50$ and $100$. Counts: $2$, $3$, $1$. Here is the same calculation in code (pandas puts the groups in alphabetical order):

```python
six = pd.DataFrame({"channel": ["Social", "Website", "Social", "Website", "Shop", "Website"],
                    "amount": [20, 30, 40, 50, 100, 70]})
print(six.groupby("channel")["amount"].agg(["mean", "count"]))
```
<!--output-->
```text
          mean  count
channel              
Shop     100.0      1
Social    30.0      2
Website   50.0      3
```

Now for the 400 orders. **Named aggregation** gives readable columns: `name=("column", "function")`.

```python
summary = df.groupby("channel").agg(
    orders=("amount", "count"),
    revenue=("amount", "sum"),
    average_order=("amount", "mean"),
).round(2)
print(summary)
```
<!--output-->
```text
         orders  revenue  average_order
channel                                
Shop        114   8528.3          74.81
Social      138   6763.5          49.01
Website     148   8806.5          59.50
```

You can group by **several** criteria (`df.groupby(["channel", "big_order"]).size().unstack()` gives a channel × `big_order` table) or ask for a breakdown in proportions:

```python
print(pd.crosstab(df["channel"], df["order_size"], normalize="index").round(2))   # proportions by row
```
<!--output-->
```text
order_size  small  medium  large  very large
channel                                     
Shop         0.07    0.37   0.32        0.24
Social       0.32    0.38   0.22        0.08
Website      0.16    0.44   0.30        0.09
```

`crosstab` is a shortcut for counting the combinations of two categorical variables; with `normalize="index"` each row is scaled to 1, which answers "*among* the Social orders, what share is small?". For two-way summary tables of a numerical variable, there is `pivot_table`:

```python
print(df.pivot_table(index="channel", columns="big_order", values="satisfaction", aggfunc="mean").round(2))
```
<!--output-->
```text
big_order    no   yes
channel              
Shop       4.49  4.48
Social     3.72  3.64
Website    3.80  3.71
```

Finally, `transform` computes a result **per group** but returns it **aligned with the original rows**, which lets you compare each order with its group:

```python
df["gap_to_channel_mean"] = df["amount"] - df.groupby("channel")["amount"].transform("mean")
print(df[["channel", "amount", "gap_to_channel_mean"]].head(3).round(1))
```
<!--output-->
```text
   channel  amount  gap_to_channel_mean
0  Website    49.9                 -9.6
1   Social    21.5                -27.5
2     Shop    34.2                -40.6
```


> ✅ **Key takeaways (`groupby`).** `df.groupby(key)[column].function()`: *split, apply, combine*. `agg` for several summaries, `size` to count rows, `transform` to realign a group result with each row, `pivot_table` and `crosstab` for two-way tables.

### 4.4.10 Combining several tables: `merge` and `concat`

In real life, information is **spread over several tables**: the list of orders on one side, the list of customers on the other (in chapter 5 we will see why, and how SQL does the same thing with `JOIN`). This operation is called a **join**: you match up the rows that share the same **key**.

Let us create the customer table: 125 customers, each with a city. (Customers 121 to 125 have, by construction, never ordered; since the orders were assigned at random to customers 1 to 120, a few other customers will not have ordered anything either. This will be useful.)


```python
print(customers.head(3))
print("customers:", len(customers), "| orders:", len(df))
```
<!--output-->
```text
   customer_id    city
0            1  City H
1            2  City F
2            3  City G
customers: 125 | orders: 400
```

First, a tiny example to understand the types of join. Two orders (customers 1 and 9) and two customer records (1 and 2):

```python
two_orders = pd.DataFrame({"customer_id": [1, 9], "amount": [50, 80]})
records = pd.DataFrame({"customer_id": [1, 2], "city": ["City H", "City F"]})
print(two_orders.merge(records, on="customer_id", how="left"))
```
<!--output-->
```text
   customer_id  amount    city
0            1      50  City H
1            9      80     NaN
```


(With `how="inner"`, we would get only the row for customer 1; with `how="outer"`, three rows: customers 1, 2 and 9.)

- **`inner`**: only the keys present **on both sides** (customer 1);
- **`left`**: all the rows of the left table; `NaN` (missing value) is filled in when there is no match (customer 9 has no record);
- **`outer`**: everything that exists on one side **or** the other.

> 💡 **Which `how` should you choose?** In 90% of cases: `left`, with your "main" table (the orders) on the left. You then keep *all* the orders and add information to them, without losing any along the way. And you always **check** the number of rows before and after.

On our data:

```python
orders_city = df.merge(customers, on="customer_id", how="left")
print("rows before/after the join:", len(df), len(orders_city))      # no row lost or duplicated
print(orders_city.groupby("city")["amount"].agg(["count", "mean"]).round(1))
```
<!--output-->
```text
rows before/after the join: 400 400
        count  mean
city               
City B     19  65.5
City E     42  56.0
City F     71  63.6
City G     92  59.7
City H    176  59.6
```

Which customers have **never** ordered? `indicator=True` adds a `_merge` column that says where each row comes from (`both`: present on both sides; `left_only`: only in the left table):

```python
test = customers.merge(df[["customer_id"]].drop_duplicates(), on="customer_id", how="left", indicator=True)
print(test["_merge"].value_counts())
```
<!--output-->
```text
_merge
both          114
left_only      11
right_only      0
Name: count, dtype: int64
```


Eleven customers have never ordered: the five we planned (121 to 125) and six customers in the range 1 to 120 that chance did not pick (1, 6, 43, 50, 67 and 84). The counts `both` (114) + `left_only` (11) do add up to our 125 customers.

> ⚠️ **The number one pitfall of joins: an explosion in the number of rows.** If the key is **duplicated** in the right table, each left row is copied that many times. Imagine that customer 1's record had been entered twice: their order would appear twice, and the revenue would be wrong without any error being reported. The **`validate`** parameter raises an error in this case: `"m:1"` means "many rows on the left for a single one on the right".

```python
duplicate_records = pd.DataFrame({"customer_id": [1, 1], "city": ["City H", "City H"]})
print("without validate:", len(two_orders.merge(duplicate_records, on="customer_id", how="left")), "rows instead of 2")
try:
    two_orders.merge(duplicate_records, on="customer_id", how="left", validate="m:1")
except Exception as e:
    print(f"{type(e).__name__}:", str(e).split("\n")[0])
```
<!--output-->
```text
without validate: 3 rows instead of 2
MergeError: Merge keys are not unique in right dataset; not a many-to-one merge
```

To **stack** tables with the same structure (January's orders and February's, for example), use `pd.concat([january, february])`: 75 + 69 rows do give 144.


### 4.4.11 Missing values

In real data, something is always missing: a customer left no rating, a sensor broke down, a cell was not filled in. pandas represents these holes with **`NaN`** (*not a number*) for numbers, and with `NaT` for dates. Let us create (code not shown) a copy of our data in which 30 satisfaction ratings, drawn at random, are lost: 7 for Shop, 10 for Social, 13 for Website.


First, **how do calculations behave?** On an example worked by hand: the ratings `4, 5, NaN, 3` have mean $(4+5+3)/3=4$ (pandas **ignores** the `NaN`, it does not count it as 0; otherwise we would find $12/4=3$).

```python
ratings = pd.Series([4, 5, np.nan, 3])
print("mean:", ratings.mean(), "| sum with skipna=False:", ratings.sum(skipna=False))
```
<!--output-->
```text
mean: 4.0 | sum with skipna=False: nan
```

> ⚠️ **Pitfall.** Comparing with `==` does not detect a `NaN` (`NaN == NaN` is false, by convention). Use **`isna()`** / `notna()`.

What should you do with the holes? Three strategies, to choose according to the context: drop the incomplete rows (`dropna`), replace with a "reasonable" value such as the median (`fillna`), or replace with the median **of the group** (`fillna` with `groupby(...).transform("median")`). Here are the first two:

```python
dropped = dfm.dropna(subset=["satisfaction"])                         # 1. drop the incomplete rows
filled = dfm["satisfaction"].fillna(dfm["satisfaction"].median())     # 2. replace with the median
print(len(dropped), "rows kept; mean after filling:", round(filled.mean(), 3))
```
<!--output-->
```text
370 rows kept; mean after filling: 3.985
```


Let us read the results. The true mean (computed before losing the 30 ratings) is **3.965**. Simply ignoring the holes gives 3.984; filling with the overall median, 3.985; with each channel's median, 4.003. The gaps are **small** because we erased the ratings **at random** (30 drawn by lot). If the missing ratings had been those of unhappy customers, all the methods would have overestimated satisfaction, and all the more so as the holes became more numerous.

> 💡 **What you need to understand.** There is no universal right answer. Dropping rows is simple but loses information, and it **biases** the results if the data are not missing at random (for example, if unhappy customers answer less often). Filling with the mean or the median keeps the counts but **crushes the variability** (all the holes get the same value). Above all, remember one reflex: **always count the missing values (`isna().sum()`) before you analyze**, and ask yourself *why* they are missing. Finer imputation methods will come later in the series.

Finally, pandas offers types with **native missing values** (`Int64` with a capital "I") that let you keep integers despite the holes:

```python
print(pd.Series([1, 2, None]).dtype, "|", pd.Series([1, 2, None], dtype="Int64").dtype)
```
<!--output-->
```text
float64 | Int64
```

### 4.4.12 Working with dates

With a column of real **dates** (type `datetime64`), pandas offers a `.dt` accessor to the components (year, month, day of the week…), date arithmetic, and grouping by period.

```python
df["weekday"] = df["date"].dt.dayofweek          # 0 = Monday … 6 = Sunday
df["month"] = df["date"].dt.month
print(df[["date", "weekday", "month"]].head(3))
```
<!--output-->
```text
        date  weekday  month
0 2026-01-05        0      1
1 2026-01-05        0      1
2 2026-01-05        0      1
```


If your dates are read as **text** (common when importing a file), convert them with `pd.to_datetime`, specifying the format to avoid any day/month ambiguity (here, the day comes first):

```python
dates = pd.to_datetime(pd.Series(["05/01/2026", "12/01/2026", "03/02/2026"]), format="%d/%m/%Y")
print(dates.dt.month.tolist(), "<- February 3 = month 2, as expected")
```
<!--output-->
```text
[1, 1, 2] <- February 3 = month 2, as expected
```

To **group by week**, convert each date into a weekly period (Monday to Sunday) and take its first day:

```python
df["week"] = df["date"].dt.to_period("W").dt.start_time      # the Monday of each order's week
print(df[["date", "week"]].head(3))
```
<!--output-->
```text
        date       week
0 2026-01-05 2026-01-05
1 2026-01-05 2026-01-05
2 2026-01-05 2026-01-05
```


> 🧪 **Let us check with an example.** January 5, 2026 is a Monday: the week of January 5 to 11 is therefore identified by **January 5**. An order placed on Thursday, January 8 must have January 5 as its week; an order placed on Monday, January 12, the 12th. The program confirms it: Monday the 5th, Thursday the 8th and Sunday the 11th all fall in the week of the 5th; Monday the 12th opens the week of the 12th.


One last tool, the **moving average** (*rolling*), which smooths a series by averaging the last $k$ values. By hand: for sales of `10, 20, 30, 40`, the moving average over 2 periods is `NaN, 15, 25, 35` (the first value does not have enough history).

```python
print(pd.Series([10, 20, 30, 40]).rolling(2).mean().tolist())
```
<!--output-->
```text
[nan, 15.0, 25.0, 35.0]
```

### 4.4.13 From table to report

Everything above combines naturally. By grouping the orders by week (`groupby("week")`), you get a **weekly dashboard**: one row per week, with the number of orders, the revenue, the average order value, the share of the Social channel and a **moving average** over four weeks that smooths out the bumps. A small function that writes, for a given week, the report the owner reads every Monday (revenue, change from the previous week, breakdown by channel, best customers, satisfaction) is then just an assembly of filters, `groupby` and formatting. This function is **reusable**: the following week, you change the date and get the new report without redoing anything. That is what separates a "point-and-click" analysis from a reproducible one. You will build it step by step in application 4.5 of the workbook.

> ✅ **Key takeaways (pandas).**
>
> 1. `read_csv` → `head()`, `info()`, `describe()`: always **look** before you calculate;
> 2. selection: `df["col"]`, `df[["a","b"]]`, `loc` (labels, end included), `iloc` (positions, end excluded), masks with `&`, `|`, `~` **and parentheses**;
> 3. write **`df.loc[condition, "col"] = value`**, never a chained assignment (pandas 3.0's copy-on-write);
> 4. `groupby(...).agg(...)`: split, apply, combine;
> 5. `merge(..., how="left", validate="m:1")`: always check the number of rows before and after;
> 6. count the missing values with `isna().sum()` *before* choosing what to do with them;
> 7. dates in the `datetime64` type (`to_datetime`), then `.dt`, `to_period`, `rolling`.
>
> 📒 **Practice.** Workbook, chapter 4: application 4.5 (the weekly report); exercises 4.9 to 4.11 (NumPy and broadcasting, `groupby` and dates, joins and dormant customers).


## 4.5 First visualizations

> 💡 **Intuition.** Nobody really "reads" a table of 400 rows; a well-chosen chart is understood in three seconds. In 3.1, with Anscombe's quartet, we saw that very different data can have **the same statistics**: only the drawing reveals the difference. So visualizing is not decoration, it is a **thinking tool** (you draw to *understand*) and a **communication tool** (you draw to *convince* without misleading).
>
> This section has three goals: to know **which chart to choose** for a given question (4.5.1), to know **how to draw it** with the most widely used libraries (matplotlib and pandas, seaborn, then ggplot2 in R: 4.5.2 to 4.5.5), and to know how to **avoid misleading charts** (4.5.6).

> 🧭 **For the rest of the book.** Here we will only make the fundamental charts. Interactive charts, maps and complete dashboards are covered in the Data Analyst series.

The figures in this section use the data from 4.4 (same seeds, same results) and the book's palette: thin lines, a quiet grid, no needless frame. Only the useful excerpts are reproduced; the full code of each figure is in the section's source file, which is run every time the book is built.


### 4.5.1 Which chart for which question?

The beginner's first mistake is to start by asking "which pretty chart?". The right approach goes the other way: you start from the **question**, then the **type of the variables** (look again at the table in 3.1.1), and the chart almost chooses itself.

| The question | The variables | The chart | Why |
|---|---|---|---|
| How are the amounts distributed? | 1 numerical | **histogram** (or box plot) | shows the shape: symmetry, tail, outliers |
| What share does each channel have? | 1 categorical | **bar chart** (sorted) | you compare aligned lengths, which the eye does very well |
| Which channel sells the most? | 1 categorical + 1 numerical | **bars** (one value per group) or **box plots** (the whole distribution) | comparing groups |
| How does revenue change? | 1 numerical + time | **line chart** | the line connects the points: you see the trend |
| Do late deliveries lower satisfaction? | 2 numerical | **scatter plot** | shows the shape of the relationship, not just a number |
| How do two categorical variables combine? | 2 categorical | **heatmap** of a cross-tabulation | color = frequency |

> 💡 **Three questions before you draw.** (1) *What message* do I want to get across, in one sentence? (2) *Which variables* are involved, and of what type? (3) *Who will read* this chart, and in how much time? A chart for your own exploration can be rough; a chart for a busy boss must contain **one message and only one**.

> ⚠️ **What about pie charts?** They are everywhere, but they are a poor choice as soon as there are more than three slices: the eye is bad at comparing angles and areas, and much better at comparing **lengths**. To show 3 channels, a pie chart is acceptable; for 8 products, sorted bars are always easier to read. ("3D" pie charts should be avoided at all costs, see 4.5.6.)

### 4.5.2 Anatomy of a matplotlib chart

**matplotlib** is the basic visualization library in Python: almost all the others (pandas, seaborn…) are built on it. It is very complete, and therefore a little intimidating; understanding its structure is enough to find your way around.

![The parts of a matplotlib chart: the Figure (the whole page), the Axes (the coordinate system, dashed frame), then the elements drawn inside it.](figures/ch04-anatomy.png)

- The **Figure** is the whole page (its size is set with `figsize=(width, height)` in inches).
- The **Axes** (it looks plural, but it is *one* coordinate system) is the area where you draw. A figure can contain just one or several (a 2×2 grid, for example).
- Inside an Axes live **objects**: lines, bars, points, text, legend, ticks, grid.

There are two ways to use it. The "state" interface (`plt.plot(...)`) acts on "the current chart": very short, but confusing as soon as there are several panels. The **object-oriented** interface explicitly creates the figure and the axes, then sends commands to *the axes*: it is the one we will always use, because it leaves no ambiguity about "where" you are drawing.

```python
fig, ax = plt.subplots(figsize=(8.5, 3.6))            # a figure containing a single Axes
ax.plot(weekly.index, weekly["revenue"], marker="o", ms=4, color=BLUE)
ax.set(title="The shop's weekly revenue",
       xlabel="week (Monday)", ylabel="revenue ($)")
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))   # dates as month and day
fig.savefig("figures/ch04-first-chart.png", dpi=150, bbox_inches="tight")
plt.close(fig)                                         # frees the memory
```

![Our first chart: a line showing revenue per week.](figures/ch04-first-chart.png)

Everything is there: a **title**, **axes named with their unit**, a line with **markers** (one point per week, so as not to suggest that we know the values between weeks). The line is uneven from one week to the next, which is normal: each week has only between 14 and 27 orders, so a few large orders are enough to make the total jump. To see the **trend**, we smooth with a moving average, which we will add in 4.5.3.

> 💡 **The pattern behind every matplotlib chart.** (1) `fig, ax = plt.subplots(...)`; (2) `ax.plot / ax.bar / ax.hist / ax.scatter(...)`; (3) `ax.set_title / set_xlabel / set_ylabel`; (4) `fig.savefig(...)`. For *several* panels: `fig, axes = plt.subplots(2, 2)` returns an array of Axes that you index with `axes[0, 0]`, `axes[0, 1]`, and so on (it is a NumPy array, see 4.4.2).

### 4.5.3 The four essential charts, with pandas

pandas offers a `.plot` method on its Series and DataFrames, which calls matplotlib behind the scenes and **returns the Axes**: so you can combine it with everything above, by passing it the `ax=` argument. Here are the four charts you will draw most often, in a single figure with four panels. In one line each, they are written like this:

1. a **histogram** of the amounts;
2. **horizontal bars** of revenue by channel (sorted);
3. a **line chart** of weekly revenue with its moving average;
4. a **scatter plot** of delivery time and satisfaction.

The full code of the figure adds the titles, labels and annotations. For the fourth chart, one detail matters. Delivery time is a whole number of days and satisfaction a whole rating from 1 to 5: many orders fall *on exactly the same point*, and a normal scatter plot would hide most of them. We **shift them randomly by a tiny amount** (this is called *jitter*) and make the points translucent: dense areas appear darker.

```python
df["amount"].plot.hist(bins=30, color=BLUE)                         # histogram
channel_revenue = df.groupby("channel")["amount"].sum().sort_values()
channel_revenue.plot.barh(color=BLUE)                               # horizontal bars, sorted
weekly["revenue"].rolling(4).mean().plot()                          # smoothed line
df.plot.scatter(x="delivery_days", y="satisfaction", alpha=0.3)     # scatter plot
```


![The four essential charts: histogram, sorted bars, line with a moving average, jittered scatter plot.](figures/ch04-essentials.png)

**How to read each panel** (this is also how you should *caption* a chart in a report):

- **Histogram**: the shape is skewed to the right, with a long tail of large orders; the median (orange line, \$51) is well below the mean (\$60), which is pulled up by the large orders (see 3.1.5 again).
- **Bars**: you read the order of the channels at first glance, and the values are written at the end of the bars: no more guessing from the axis. The bars are **sorted**: a ranking must be easy to read.
- **Line**: the pale line is each week's revenue, very uneven; the smoother orange line shows the **trend**.
- **Scatter plot**: the longer the delivery time, the more low ratings appear; the correlation displayed (−0.53) is negative and moderate: a delay *tends* to lower the rating, without this being an absolute rule (many late orders still get a 4).

> 🧪 **Why does `.plot` return the Axes?** Because this way everything can be changed afterward: title, limits, annotations. If you write `ax = df["amount"].plot.hist()`, you can then call `ax.set_title(...)`. pandas also offers `.plot.bar()`, `.plot.line()`, `.plot.box()`, `.plot.scatter(x=, y=)`, `.plot.pie()`, `.plot.area()`… For quick exploration, it is unbeatable (one line per chart).

### 4.5.4 seaborn: statistical charts in one line

**seaborn** is a layer on top of matplotlib that specializes in **statistical** charts. Its strength: you give it the **whole table** (`data=df`) and say which column goes where (`x=`, `y=`, `hue=` for color), and seaborn takes care of the grouping, the legends and the colors.

Two examples. First, the distribution of amounts **by channel**, as a histogram and as a box plot (we just add `hue=` for the color):


```python
import seaborn as sns

fig, axes = plt.subplots(1, 2, figsize=(11, 4))
sns.histplot(data=df, x="amount", hue="channel", hue_order=order, palette=COLORS, element="step", alpha=0.3, ax=axes[0])
sns.boxplot(data=df, x="channel", y="amount", order=order, hue="channel", palette=COLORS, ax=axes[1])
axes[0].set(title="Overlaid histograms by channel", xlabel="amount ($)", ylabel="number of orders")
axes[1].set(title="Box plots by channel", xlabel="", ylabel="amount ($)")
fig.savefig("figures/ch04-seaborn-distributions.png", dpi=150, bbox_inches="tight")
print(df.groupby("channel")["amount"].median().reindex(order).round(1).to_string())
```
<!--output-->
```text
channel
Social     41.5
Website    49.5
Shop       64.8
```

![With seaborn, one line is enough to split the data by channel: overlaid histograms and box plots.](figures/ch04-seaborn-distributions.png)

The printed medians confirm what we see: \$64.8 for the shop, \$49.5 for the website, \$41.5 for Social. (Is this difference real or due to chance? That is a question for a statistical test, 3.4.)

Second example: a **heatmap** for the combination of two categorical variables, the channel and the satisfaction rating. We first compute the cross-tabulation (in proportions by channel), then we color it:

```python
tab = pd.crosstab(df["channel"], df["satisfaction"], normalize="index").loc[order]
print(tab.round(2))

fig, ax = plt.subplots(figsize=(6.5, 3))
sns.heatmap(tab, annot=True, fmt=".0%", cmap="Blues", cbar=False, linewidths=2, linecolor="white", ax=ax)
fig.savefig("figures/ch04-seaborn-heatmap.png", dpi=150, bbox_inches="tight")
```
<!--output-->
```text
satisfaction     1     2     3     4     5
channel                                   
Social        0.00  0.06  0.31  0.49  0.14
Website       0.01  0.05  0.25  0.54  0.16
Shop          0.00  0.00  0.04  0.42  0.54
```

![Heatmap: each row (channel) adds up to 100%. The darker the cell, the more frequent the rating in that channel.](figures/ch04-seaborn-heatmap.png)

Each row of the table adds up to 1 (that is, 100%): we read "*among* the shop's orders, 54% gave a rating of 5" (against 14% for Social and 16% for the Website). The darkest cell in the Shop row is on the right (rating 5), while those of Social and the Website are on rating 4, with a large share of 3s: the shop, where delivery is immediate, has the most satisfied customers.

> 💡 **matplotlib, pandas or seaborn?** You do not have to pick just one: seaborn and pandas **draw in matplotlib Axes**, which you can touch up with the methods in 4.5.2. Rule of thumb: pandas `.plot` for a quick look, seaborn for statistical charts with groups, matplotlib for anything that needs pixel-level customization.

### 4.5.5 ggplot2: the grammar of graphics in R

In R, the reference library is **ggplot2**. Its idea, the "**grammar of graphics**", is to **describe** a chart in layers rather than draw it step by step:

- the **data** (`ggplot(data, ...)`);
- an **aesthetic mapping** `aes(x=, y=, fill=)`: which column goes on which axis or into which color;
- one or more **geometries** `geom_...()`: histogram, bars, points, lines;
- optionally **facets** (`facet_wrap`) to make one panel per group, **scales** and a **theme**.

You add these layers together with the `+` sign. Let us reproduce the histogram by channel; R reads the same CSV file (the basics of the R language are presented in 4.2):

```r
library(ggplot2)
orders <- read.csv("data/orders.csv")
orders$channel <- factor(orders$channel, levels = c("Social", "Website", "Shop"))

p <- ggplot(orders, aes(x = amount, fill = channel)) +
  geom_histogram(bins = 30, colour = "white") +             # one geometry: the histogram
  facet_wrap(~ channel, ncol = 1) +                         # one panel per channel
  scale_fill_manual(values = c(Social = "#2a78d6", Website = "#eb6834", Shop = "#1baf7a")) +
  labs(title = "Distribution of amounts by channel", x = "amount ($)", y = "number of orders") +
  theme_minimal(base_size = 11) + theme(legend.position = "none")
ggsave("figures/ch04-ggplot-amounts.png", plot = p, width = 7, height = 5, dpi = 150)
```


![The same kind of chart with ggplot2: one panel per channel (facets), same horizontal scale.](figures/ch04-ggplot-amounts.png)

We find the same medians as in Python (\$41.5 for Social, \$49.5 for the Website, \$64.8 for the Shop), which confirms that both tools are reading the same data. The following table sums up the difference in philosophy:

| | matplotlib / seaborn (Python) | ggplot2 (R) |
|---|---|---|
| Style | **imperative**: you build step by step (figure → axes → elements) | **declarative**: you describe the result in layers |
| Splitting by group | `hue=` (seaborn) or a loop over the groups | `fill=`, `colour=`, or `facet_wrap()` |
| Fine customization | very extensive, but wordy | extensive, through `theme()` and `scale_*()` |
| Combining several layers | successive calls on the same `ax` | `+ geom_...()` |

> 🧪 **Honest execution.** The charts in this section were all produced by code run every time the book is built (except three explanatory drawings, produced by `build/fig_ch04.py`: the anatomy of a figure, broadcasting and the truncated axis); the R block really was run (R with ggplot2). Library versions may slightly change the look (fonts, margins) without changing the information.

### 4.5.6 Good charts, bad charts: the pitfalls of misleading graphics

A chart can lie without a single data point being false. Here are the seven most common pitfalls. The first deserves a demonstration.

**Pitfall no. 1: the truncated axis.** Let us compare the average satisfaction of the Social channel and the Website. The two charts below show **exactly the same two numbers**: 3.72 for Social and 3.79 for the Website, a real gap of 2%.


![Same data, two opposite impressions: on the left the axis starts at 3.70, on the right at 0.](figures/ch04-truncated-axis.png)

On the left, with an axis that starts at 3.70, the Website's bar looks **more than 5 times taller** than Social's (5.2 times, using the means to four decimals: $(3.7905-3.70)/(3.7174-3.70)$); on the right, on a full axis, the two bars are almost identical, which matches the real gap of 2%. **Rule: in a bar chart, the axis must start at 0**, because it is the *length* of the bar that carries the information. (For a line chart or a scatter plot, it is the position that counts: you may zoom in, as long as you say so.)

**The other pitfalls, and their remedies:**

| Pitfall | Why it is a problem | Remedy |
|---|---|---|
| **3D pie chart, or one with many slices** | perspective distorts areas; the eye is bad at comparing angles | sorted bars, in 2D |
| **Double vertical axis** | you can make any correlation "visible" by choosing the scales | two charts, one above the other, or a single axis |
| **Too many colors** | 10 colors in no order: nobody remembers the legend | 3 to 5 colors, with a meaning (one color = one channel, throughout the document) |
| **Overlapping points** | 400 observations hiding one another (see jitter, 4.5.3) | transparency, jitter, or a 2D histogram |
| **Vague title** ("Chart 3") | the reader has to guess the conclusion | a title that **states** the message: "The shop has the most satisfied customers" |
| **Axes with no name or unit** | "60", but 60 what? | always name them and give the unit (\$, days, %) |

> ✅ **The checklist of a good chart.** (1) One message, and a title that states it. (2) The right type of chart for the question (table in 4.5.1). (3) Axes named with their units; **zero for bars**. (4) **Sorted** bars when they represent a ranking. (5) Few colors, with a constant meaning. (6) Readable in black and white and by color-blind readers: do not rely on a red/green contrast alone. (7) The source of the data and the date, if you are sharing it with others.

### 4.5.7 Saving and reusing: from figure to report

A chart is only useful if it leaves your computer. `fig.savefig(path)` chooses the format from the extension, with a few settings worth knowing:

| Format | When to use it |
|---|---|
| **PNG** (`.png`) | web pages, slides, e-mails: a "pixel" image, lightweight |
| **SVG / PDF** (`.svg`, `.pdf`) | printing, articles, LaTeX: a **vector** image, sharp at any size |
| `dpi=` | resolution in pixels per inch: **150** for the screen, **300** for print |
| `bbox_inches="tight"` | trims the unnecessary white margins |

In practice, `fig.savefig("example.pdf", dpi=150, bbox_inches="tight")` is enough: the extension chooses the format (we have checked that PNG, SVG and PDF all save correctly).


Let us put everything together in a **function** that produces, in a single figure, the dashboard the owner attaches to her Monday report: the smoothed revenue line, each channel's share, the breakdown of ratings. Each panel has a **title that states its conclusion, computed from the data** (not written by hand): if the figures change, the title stays true. As the owner reads it, it says that revenue is trending up (from \$1,080 to \$1,434 per week as a moving average), that the Website and the Shop each account for more than a third of sales, and that three customers out of four are satisfied (4 or 5). That is the complete path: from **raw data** (a CSV file) to **tables** (pandas, 4.4), then to **figures** ready to drop into a report, all in a script you can run again every week. This is the spirit of **reproducible research**, which we will meet again in chapter 6. The full function is built step by step in application 4.6 of the workbook.

![The dashboard produced by the function: three panels, each with a title that states its conclusion.](figures/ch04-dashboard.png)

> 📒 **Practice.** Workbook, chapter 4: application 4.6 (the dashboard); exercise 4.12 (an honest chart).


## 4.6 ➕ Going further: object-oriented programming, clean code and tests

> 🧭 **Optional section.** You can have a whole career as an analyst with functions, lists and pandas tables. But as soon as your code exceeds a few dozen lines, or a colleague (or you, six months from now) has to reread it, three tools are life-changing: **grouping** the data and operations that belong together (*objects*), **writing clearly** (*clean code*), and **checking automatically** that the code does what you think it does (*tests*). This section presents them on a concrete example: the cart of one of the shop's customers.

For the tests, we write real Python **files** and run them from a terminal, exactly as you would on your own machine: the command `cat > file <<'EOF' … EOF` creates a file with the text that follows, and `python -m pytest` runs the tests. (Section 6.3 covers the terminal in detail.) The shop's complete module and its test suite are given in the workbook; here, we show only the useful passages.

### 4.6.1 Why objects? The trouble with dictionaries

> 💡 **Intuition.** Until now, a cart could be a simple list of prices. But a cart is more than a list: it also means *"knowing how to compute its total, add an item, refuse a negative quantity"*. An **object** is a small package that contains both **data** (its *attributes*) and the **operations** that go with them (its *methods*). Its **class** is the mold that produces these objects, just as a sewing pattern produces dresses.

Let us see why this is useful. Here is a cart represented "by hand" with a dictionary, and a function that computes the total:

```python
cart = {"soap": (20.0, 2), "tray": (30.0, 1)}      # name -> (price before tax, quantity)
total_before_tax = lambda c: sum(price * qty for price, qty in c.values())

print("total before tax:", total_before_tax(cart))
cart["tray"] = (30.0, -3)                           # a typing error…
print("total before tax:", total_before_tax(cart), "  <- nobody warned us!")
```
<!--output-->
```text
total before tax: 70.0
total before tax: -50.0   <- nobody warned us!
```

Nothing protects the dictionary: a negative quantity slips through silently, and the total becomes wrong **without any error**. This is the worst possible case for an analyst (a wrong result that looks normal). With a class, we decide **in one single place** what is allowed.

### 4.6.2 Your first class

Let us start with the "long" version, an ordinary class, to understand the mechanics:

```python
class Item:
    def __init__(self, name, price_before_tax):      # called when the object is created
        self.name = name                             # self = the object being created
        self.price_before_tax = price_before_tax

    def price_with_tax(self):                        # a method: a function of the object
        return round(self.price_before_tax * 1.19, 2)

soap = Item("soap", 20.0)
print(soap.name, soap.price_before_tax, soap.price_with_tax())
```
<!--output-->
```text
soap 20.0 23.8
```

Read it line by line:

- `class Item:` defines the mold.
- `__init__` is the **constructor**: Python calls it when you write `Item("soap", 20.0)`. The first parameter, `self`, refers to the object being built; we attach the attributes to it (`self.name`, `self.price_before_tax`).
- `price_with_tax` is a **method**: you call it with a dot, `soap.price_with_tax()`, and `self` is passed automatically.
- One flaw of this version: if you write `print(soap)`, the display `<__main__.Item object at 0x…>` says nothing useful (and the memory address changes at each run).

Writing `__init__` and a readable display for every class soon becomes repetitive. That is the role of **dataclasses** (`@dataclass`): Python writes the constructor, a readable display and the `==` comparison for you.

```python
from dataclasses import dataclass

@dataclass
class Item:
    name: str
    price_before_tax: float

a, b = Item("soap", 20.0), Item("soap", 20.0)
print(a)                 # a readable display, made automatically
print("a == b?", a == b)
```
<!--output-->
```text
Item(name='soap', price_before_tax=20.0)
a == b? True
```

Two items with the same attributes are equal: this is what we expect from a "value". Two lines of declarations have replaced some fifteen lines of code.

### 4.6.3 The module's specification

We will build the shop's module in 4.6.5, in two stages: first a discount function, deliberately written **too quickly** (a chance to discover tests), then the classes. But before writing any code, let us set down the rules.

Here are the business rules, which we will check **by hand** before coding:

- the tax rate is 19%;
- a cart of 2 soaps at \$20 and 1 tray at \$30 is worth $2\times 20+30=70$ dollars before tax, that is $70\times1.19=83.30$ dollars with tax;
- with a 10% discount on the price before tax: $70\times0.90=63$ dollars before tax, that is $63\times1.19=74.97$ dollars with tax;
- on the website, delivery costs \$7, and is **free** if the cart reaches \$100 with tax; in the shop, pickup is free.

### 4.6.4 Clean code: readable above all

> 💡 **Intuition.** Code is read far more often than it is written. The goal is not to "get a program to work", but to make it **understandable** to someone who was not there when you wrote it (including you, six months from now). Five habits are enough for 90% of the result:

1. **Names that speak.** `total_with_tax` rather than `t`, `discount` rather than `d`. A long, clear name is better than a comment.
2. **Short functions that do one thing.** If you need the word "and" to describe what a function does, cut it in two.
3. **No magic numbers.** Write `TAX = 0.19` once at the top of the file, not `1.19` in fifteen places (the day the rate changes, you will not miss any of them).
4. **A docstring**: a sentence between triple quotes under the `def` or `class` line, which says *what* the function does. It is displayed by `help(...)`.
5. **Type annotations** (`name: str`, `-> float`): they document what the function expects and returns.

> ⚠️ **Type annotations are not checked at run time.** Python reads them but does not enforce them. They are hints for humans and for checking tools (such as `mypy`). Look:

```python
def double(x: int) -> int:
    return x * 2

print(double(21), double("ab"))      # a string is not an integer… and yet, no error
```
<!--output-->
```text
42 abab
```

> ⚠️ **Classic pitfall: the mutable default argument.** A default value such as `[]` is created **only once**, when the function is defined, and then shared by all the calls. This is one of the most frequent mistakes in Python:

```python
def bad_add(item, cart=[]):          # BAD: the list is shared between calls
    cart.append(item)
    return cart

print(bad_add("soap"), bad_add("tray"))
```
<!--output-->
```text
['soap', 'tray'] ['soap', 'tray']
```

With the faulty version, the second cart *also contains the soap* from the first: two customers end up with the same cart. The correct version writes `cart=None` in the signature, then `if cart is None: cart = []` in the body of the function (we then get `['soap']` and `['tray']`). You will meet this pattern again in dataclasses in the form `field(default_factory=list)`.

### 4.6.5 Testing your code: the safety net

> 💡 **Intuition.** A **unit test** is a small program that calls a function with inputs for which **you know the right answer**, and checks that the function returns that answer. You write tests once; they replay in one second after every change. If a test turns red, you know *what* you have just broken, *right away*, and not a month later when reading a wrong report.

The universal pattern of a test is called **Arrange – Act – Assert**: **prepare** the data (*arrange*), **run** the function (*act*), **check** the result (*assert*). We use **pytest**, the standard tool: all you need is to write functions whose names start with `test_` and put `assert` statements in them.

**Step 1: a discount function, written too quickly.** A test expects \$60 for \$80 with a 25% discount:

```bash
cat > discounts.py <<'EOF'
def discounted_price(price, rate):
    return price - rate
EOF
cat > test_discounts.py <<'EOF'
from discounts import discounted_price

def test_discount_of_25_percent():
    assert discounted_price(80.0, 0.25) == 60.0      # 80 * (1 - 0.25) = 60
EOF
python -m pytest -q --color=no --tb=short -p no:cacheprovider test_discounts.py 2>&1 | grep -E "^E |passed|failed" | sed -E 's/ in [0-9.]+s//'
```
<!--output-->
```text
E   assert 79.75 == 60.0
E    +  where 79.75 = discounted_price(80.0, 0.25)
1 failed
```

The test has done its job: the function subtracts the *rate* (\$0.25!) instead of applying the percentage. The message shows the line at fault, the value obtained (79.75) and the value expected (60). Note that a second test, `discounted_price(80.0, 0.0) == 80.0`, would pass: wrong code can succeed on a special case, which shows why **a single test is not enough**.

**Step 2: fix it, run again.**

```bash
cat > discounts.py <<'EOF'
def discounted_price(price, rate):
    if not 0 <= rate <= 1:
        raise ValueError(f"the rate must be between 0 and 1, got {rate}")
    return price * (1 - rate)
EOF
python -m pytest -q --color=no --tb=short -p no:cacheprovider test_discounts.py 2>&1 | grep -E "passed|failed" | sed -E 's/ in [0-9.]+s//'
```
<!--output-->
```text
1 passed
```

The test is green. Notice that we also added a **validation**: a rate of 25 (instead of 0.25) would raise a clear error rather than produce a negative price.

> 💡 **An expert's reflex: write the test *before* the fix.** When you discover a bug, first write a test that catches it (it is red), then fix the code (it turns green). That bug will never come back without someone noticing. This discipline is called **test-driven development** (*TDD*).

**Step 3: the shop's module.** It contains four classes (an item, a cart, an order in the shop, an order on the website), with docstrings, type annotations, validation and a constant for the tax rate (about sixty lines, given in the workbook). Here are the passages that illustrate this section:


```python
@dataclass(frozen=True)             # frozen: an item can no longer be modified once created
class Item:
    name: str
    price_before_tax: float

    def __post_init__(self):
        if self.price_before_tax < 0:
            raise ValueError(f"negative price for {self.name!r}")

class Order:                        # an order in the shop: free pickup
    def __init__(self, cart):
        self.cart = cart
    def shipping_fee(self):
        return 0.0
    def amount_due(self):
        return round(self.cart.total_with_tax() + self.shipping_fee(), 2)

class WebsiteOrder(Order):          # inheritance: we redefine only what changes
    def shipping_fee(self):
        return 0.0 if self.cart.total_with_tax() >= 100.0 else 7.0
```

A few points to help you read it:

- `frozen=True` makes the item **immutable**: you cannot write `item.price_before_tax = -5` afterwards. Fewer possible bugs.
- `__post_init__` is called right after the constructor generated by the dataclass: it is the ideal place to **validate** the data.
- `__len__` is a **special method** (you recognize them by their double underscores): it makes `len(cart)` work.
- `WebsiteOrder(Order)` is an example of **inheritance**: the child class takes everything from the parent class and **redefines** only what changes, here `shipping_fee`. The method `amount_due`, written only once in `Order`, calls `self.shipping_fee()` and automatically gets the right behavior for the type of object: this is **polymorphism**.

> 💡 **When should you use inheritance?** Sparingly. Two classes where one "*is a kind of*" the other (a website order *is an* order): yes. Simply to reuse code, prefer **composition** (an object that *contains* another, as `Order` contains a `Cart`). Many data science projects need nothing more than functions and dataclasses.

**Step 4: the module's tests.** Each business rule checked by hand above becomes a test (there are ten in the complete module). The decorator `@pytest.fixture` prepares the example cart (the *arrange* step); `pytest.approx` compares decimal numbers with a small tolerance (remember section 1.5: `0.1 + 0.2 != 0.3` in binary!); `@pytest.mark.parametrize` replays the same test with several values. Here are two tests, then the complete suite:


```python
@pytest.fixture
def cart():                                     # Arrange: the example cart
    c = Cart()
    c.add(Item("soap", 20.0), 2)
    c.add(Item("tray", 30.0))
    return c

def test_total_with_tax(cart):                  # Act + Assert
    assert cart.total_with_tax() == pytest.approx(83.30)

@pytest.mark.parametrize("quantity", [0, -2])   # the same test, replayed with several values
def test_invalid_quantity(quantity):
    with pytest.raises(ValueError):
        Cart().add(Item("soap", 20.0), quantity)
```

```bash
python -m pytest -q --color=no -p no:cacheprovider 2>&1 | tail -1 | sed -E 's/ in [0-9.]+s//'
```
<!--output-->
```text
11 passed
```

The eleven tests (ten for the module, one for the discount) pass: each green test is a promise kept. They check the calculations done by hand: $83.30$, $74.97$, $83.30+7=90.30$, and the cart of $90$ dollars before tax, which is worth $90\times1.19=107.10$ dollars with tax, hence free delivery.

> 🧪 **What happens if we break the code?** Let us change the free delivery threshold to \$1,000 in the module (a plausible typo: one zero too many) and run the tests again: only one turns red ("1 failed, 10 passed"), the one that protects precisely this rule; when we put the right value back, we get "11 passed" again.


This is the value of a test suite: an "innocent" change is detected **immediately**, with the name of the test and the rule that was broken.

### 4.6.6 Testing an analysis function

Tests are not only for classes: a data analysis function deserves the same care, especially if it will be reused in a report. Take the average order value by channel (the same calculation as in chapter 3, `orders.groupby("channel")["amount"].mean()`). We test it on a **small table whose answer we know by hand**: two Website orders of \$10 and \$30 (mean $(10+30)/2=20$) and one Shop order of \$50 (mean 50). If the function returns anything else, a test turns red. The function is then **named, documented and protected**. In a real project, you put the code in a `src/` folder and the tests in a `tests/` folder; the `pytest` command then finds the `test_*.py` files on its own (section 6.1 shows how to keep them under Git). Application 4.7 in the workbook does this exercise in full.

> 📒 **Practice.** Workbook, chapter 4: application 4.7 (the shop's module and its tests); exercise 4.13 (a unit test aimed at the boundary).

> ✅ **Key takeaways (objects, clean code, tests).**
>
> - A **class** groups **data** (attributes) and **operations** (methods); `self` refers to the current object. A **dataclass** generates the constructor, the display and the equality for you.
> - **Validate** the data on the way in (`__post_init__`, `raise ValueError`): a clear error is better than a silent wrong result.
> - **Inheritance**: the child class redefines only what changes; **composition**: one object contains another. When in doubt, prefer composition.
> - **Clean code**: names that speak, short functions, named constants (`TAX`), docstrings, type annotations (not checked at run time), no `[]` as a default value.
> - **Unit test** = Arrange, Act, Assert. With **pytest**: `test_…` functions, `assert`, `pytest.approx` for decimals, `pytest.raises` for expected errors, `@pytest.mark.parametrize` for several cases.
> - Found a bug? First write the test that catches it, then fix it.


## 4.7 ➕ Going further: other languages (SAS, MATLAB, Julia)

> 🧭 **Optional section.** Python and R will cover you in the vast majority of cases. But in a job offer, an internship or a colleague's code, you may come across **SAS**, **MATLAB** or **Julia**. This section does not teach you these languages: it gives you the **vocabulary** to read them without panic, by redoing *the same small analysis* in each one.

> ⚠️ **Honesty about what was run.** Python and R are installed on the machine that produced this book: their outputs below are **real**. SAS, MATLAB and Julia are not: their code blocks are marked "**not run**" and come with no output. They are written from their documentation, with each language's usual conventions; **check them on your own machine** before using them in important work. The expected result is the one from Python and R (section 3.1: it is the same everywhere, because the calculation is the same).

### 4.7.1 The task: a summary by channel

The owner asks: *"For each sales channel, how many orders, what average amount, and what standard deviation?"* This is the calculation from 3.1, applied to the file `data/orders.csv`: read, group, summarize. A few lines in each language.

**In Python** (pandas, section 4.4):

```python
import pandas as pd

orders = pd.read_csv("data/orders.csv")
summary = (orders.groupby("channel")["amount"]
           .agg(n="count", mean="mean", std_dev="std")
           .round(1))
print(summary)
```
<!--output-->
```text
           n  mean  std_dev
channel                    
Shop     114  74.8     40.6
Social   138  49.0     31.1
Website  148  59.5     38.3
```

**In R** (the same calculation with the `dplyr` package, section 4.2):

```r
suppressPackageStartupMessages(library(dplyr))

orders <- read.csv("data/orders.csv")
orders |>
  group_by(channel) |>
  summarise(n = n(), mean = round(mean(amount), 1), std_dev = round(sd(amount), 1))
```
<!--output-->
```text
# A tibble: 3 × 4
  channel     n  mean std_dev
  <chr>   <int> <dbl>   <dbl>
1 Shop      114  74.8    40.6
2 Social    138  49      31.1
3 Website   148  59.5    38.3
```

The two languages give exactly the same numbers: 114 orders in the shop for an average amount of about \$75, as in 3.1. (The alphabetical order of the channels is the same; only the layout of the table differs.)

### 4.7.2 SAS: the language of large organizations

> 💡 **Intuition.** **SAS** (*Statistical Analysis System*) is commercial software born in the 1970s. It is still very present in **banks, insurance, the pharmaceutical industry and government agencies**, which value stability, traceability and the fact that the results of a program written twenty years ago are still identical. This is often the case in actuarial and risk work (the theme of volume V of this series). To learn for free, SAS offers an online version intended for teaching (*SAS OnDemand for Academics*).

A SAS program is a sequence of **steps**: `DATA` steps build or transform tables, `PROC` steps (procedures) apply a ready-to-use statistical treatment. Each statement ends with a semicolon, and a block with `run;`.

```sas
/* SAS — not run in this book */
proc import datafile="data/orders.csv"
            out=orders dbms=csv replace;
    guessingrows=max;
run;

proc means data=orders n mean std maxdec=1;
    class channel;        /* one summary per channel */
    var amount;           /* the variable to summarize */
run;
```

It reads: "import the CSV into a table `orders`", then "*MEANS procedure*: for each `channel` (`class`), give the count (`n`), the mean and the standard deviation of `amount`". There is no explicit loop: SAS goes through the rows by itself.

### 4.7.3 MATLAB: numerical computing for engineers

> 💡 **Intuition.** **MATLAB** (*Matrix Laboratory*) is a commercial environment centered on **matrices**, widely used in engineering, signal processing and control, and often taught in engineering schools. Everything in it is a matrix, even a single number (a $1\times1$ matrix). If you liked chapter 1 (linear algebra), you will feel at home. A free alternative, **GNU Octave**, runs much of the same code.

Two features to know: indices **start at 1**, and data files are read into a `table`.

```matlab
% MATLAB — not run in this book
T = readtable("data/orders.csv");

G = groupsummary(T, "channel", ["mean" "std"], "amount");
disp(G)
```

`groupsummary` groups the rows by `channel` and computes the mean and standard deviation of `amount`. The result is a new table with the columns `mean_amount` and `std_amount`.

### 4.7.4 Julia: the promise of "fast as C, simple as Python"

> 💡 **Intuition.** **Julia** (free, created in 2012) aims for a compromise: a readable syntax close to Python's and MATLAB's, but code **compiled on the fly** that is almost as fast as a C program. It is appreciated for scientific computing, heavy simulations and optimization. Its data science ecosystem is younger than Python's; one peculiarity is the wait the first time you run something (the compilation).

```julia
# Julia — not run in this book
using CSV, DataFrames, Statistics

orders = CSV.read("data/orders.csv", DataFrame)

summary_table = combine(groupby(orders, :channel),
                        nrow => :n,
                        :amount => mean => :mean,
                        :amount => std => :std_dev)
println(summary_table)
```

We recognize the logic of pandas: `groupby` then `combine` (it reads `column => function => result_name`). Columns are referred to by *symbols* (`:channel`).

### 4.7.5 The same calculation up close: a translation dictionary

Here is what you need to move from one language to another. (The SAS, MATLAB and Julia cells were **not run**, like the blocks above.)

| Idea | Python | R | MATLAB | Julia | SAS |
|---|---|---|---|---|---|
| Assign | `x = 5` | `x <- 5` | `x = 5;` | `x = 5` | `x = 5;` (DATA step) |
| First element of a list | `x[0]` | `x[1]` | `x(1)` | `x[1]` | — |
| Mean | `np.mean(x)` | `mean(x)` | `mean(x)` | `mean(x)` | `proc means` |
| Standard deviation | `np.std(x, ddof=1)` | `sd(x)` | `std(x)` | `std(x)` | `proc means std` |
| Read a CSV | `pd.read_csv(f)` | `read.csv(f)` | `readtable(f)` | `CSV.read(f, DataFrame)` | `proc import` |
| Summary by group | `groupby().agg()` | `group_by()` then `summarise()` | `groupsummary` | `groupby` then `combine` | `proc means; class` |
| Blocks | indentation | `{ }` | `end` | `end` | `run;` |

> ⚠️ **The index pitfall: 0 or 1?** Python (like C and Java) counts from **0**; R, MATLAB and Julia from **1**. Moreover, *slices* do not behave the same way, and a negative index means opposite things. See the difference between Python and R, both of them run:

```python
x = [10, 20, 30, 40, 50]
print("x[0]    =", x[0])
print("x[0:2]  =", x[0:2], "  (the right bound is excluded)")
print("x[-1]   =", x[-1], "  (the last element)")
```
<!--output-->
```text
x[0]    = 10
x[0:2]  = [10, 20]   (the right bound is excluded)
x[-1]   = 50   (the last element)
```

```r
x <- c(10, 20, 30, 40, 50)
cat("x[1]    =", x[1], "\n")
cat("x[1:2]  =", x[1:2], "  (the right bound is included)\n")
cat("x[-1]   =", x[-1], "  (everything except the first element!)\n")
```
<!--output-->
```text
x[1]    = 10 
x[1:2]  = 10 20   (the right bound is included)
x[-1]   = 20 30 40 50   (everything except the first element!)
```

The same symbols `x[-1]`, **two opposite meanings**: the last element in Python, "everything except the first" in R. If you translate code from one language to the other, this is the first thing to check.

> 📐 **A reassuring common point: $n-1$.** The default standard deviations of pandas, R (`sd`), MATLAB (`std`) and Julia (`std`) divide by $n-1$ (the unbiased variance estimator proved in 3.2); only NumPy's `np.std` divides by $n$ if you do not specify `ddof=1`. Same formula, same numbers: the fact that your results agree from one language to another is, in fact, an excellent way to **check** a calculation.

### 4.7.6 So, which one should you choose?

| Language | Strengths | Limits | Prefer it if… |
|---|---|---|---|
| **Python** | general-purpose, huge ecosystem, machine learning, production | statistical charts less "ready-made" than in R | you want **a single language** for everything (this book) |
| **R** | the reference for statistics, `ggplot2`, reproducible reports | less at ease with software development | your work is mostly statistical or academic |
| **SAS** | stability, regulatory validation, very robust on large files | paid license, more closed community | your employer (bank, insurance, pharma) requires it |
| **MATLAB** | matrix computing, engineering toolboxes | paid license, less used in data science | you come from engineering or signal processing |
| **Julia** | very fast, clear syntax, scientific computing | younger ecosystem, compilation at the first call | you do **heavy simulations** or optimization |

> 💡 **Practical advice.** You do not learn languages to collect them; you learn them through **projects**. Master Python (and a little R, to read statisticians' code). The day a job requires SAS, MATLAB or Julia, the good news is that *the ideas are the same*: table, grouping, summary, chart. All that remains is to learn the syntax, with this dictionary at hand. Look at the job offers in your field and your country to see which languages are in demand before investing your time.

> ✅ **Key takeaways (other languages).**
>
> - **SAS**: `DATA` and `PROC` steps, semicolons everywhere, very widespread in banking, insurance and pharma; a free learning version online.
> - **MATLAB**: everything is a matrix, indices start at 1; **Octave** is a free alternative.
> - **Julia**: fast and readable, compiled on the fly; a younger ecosystem.
> - Python and R were run here; **SAS, MATLAB and Julia were not** (blocks marked "not run").
> - Translation pitfalls: indices starting at 0 or 1, the meaning of `x[-1]`, slice bounds; the default standard deviation divides by $n-1$ almost everywhere.
> - Whatever the language, the reasoning is the same: **read → group → summarize → check**.


## 4.8 ➕ Going further: algorithmic complexity and code optimization

> 🧭 **Optional section.** Correct code is not always **usable** code: the same result can take one second or three days depending on how you go about it. **Algorithmic complexity** gives you a language for comparing methods *before* writing them, and measuring time (*profiling*) tells you where to act *afterwards*. This section keeps the promise made in section 1.6, where we saw that the shop cannot "list all the possible carts".

### 4.8.1 The idea: count operations, not seconds

> 💡 **Intuition.** The owner is looking for a customer in her address book. If the book is **not sorted**, she has to read the names one by one: for 1,000 customers, that takes 500 readings on average, and 1,000 in the worst case. If the book is **in alphabetical order**, she opens it in the middle, sees whether the name comes before or after, and eliminates half the book at each step: 1,000 customers are settled in **10 steps** (because $2^{10}=1{,}024$). With a million customers, the first method needs a million readings, the second **20**.

What matters is not the speed of the computer or of the language, but the **way the number of operations grows when the size $n$ of the data grows**. This is the **complexity** of the algorithm. Let us check it by actually counting the comparisons (with a small measuring program, not shown here): for $n=1{,}000$ customers, linear reading takes **1,000** comparisons in the worst case, binary search **10**; for $n=1{,}000{,}000$, **1,000,000** against **20**.


These numbers do not depend on the machine: that is what makes complexity so useful. The first method is **linear**, the second **logarithmic**: multiplying $n$ by 1,000 multiplies the work of the first by 1,000, but adds only about ten steps to the second.

### 4.8.2 The $O(\cdot)$ notation: a rigorous definition

We do not care about the details ("3 operations per turn of the loop" or "5"). We keep only the **shape of the growth**, hence a notation that "forgets" the constants.

> 📐 **Definition (big O).** We write $f(n)=O(g(n))$ if there are a constant $c>0$ and a rank $n_0$ such that
> $$f(n)\le c\,g(n)\qquad\text{for all }n\ge n_0 .$$
> In words: from a certain rank on, $f$ does not exceed a fixed multiple of $g$.

**Worked by hand.** An algorithm performs $f(n)=3n^2+5n+2$ operations. Let us show that $f(n)=O(n^2)$ with $c=4$. We need $3n^2+5n+2\le 4n^2$, that is $n^2-5n-2\ge0$. For $n=5$: $25-25-2=-2<0$ (the inequality is false). For $n=6$: $36-30-2=4\ge0$ (true), and the quadratic is increasing from there on: $n_0=6$ works. The numerical calculation confirms it: the inequality $f(n)\le4n^2$ is false for $n=1,\dots,5$ and true from $n=6$ on.


The dominant term ($n^2$) decides everything; the lower-order terms ($5n$, $2$) and the factor 3 disappear. Here are the classes you will meet most often, from the fastest to the slowest:

| Class | Name | Typical example |
|---|---|---|
| $O(1)$ | constant | reading the element at index 5 of a list; looking up a key in a dictionary |
| $O(\log n)$ | logarithmic | binary search in a sorted list |
| $O(n)$ | linear | going through a list; computing a mean |
| $O(n\log n)$ | quasilinear | sorting a list (efficient sort) |
| $O(n^2)$ | quadratic | comparing **all pairs** of elements |
| $O(2^n)$ | exponential | listing **all subsets** (all the possible carts) |

To get a feel for what these letters mean in practice, suppose a computer can do **one billion operations per second** (good hardware) and let us compute the time each class requires:

```text
         n |            n |     n log2 n |             n² | 2^n
        10 |        10 ns |      33.2 ns |         100 ns | 1.02 µs
        40 |        40 ns |       213 ns |         1.6 µs | 18.3 minutes
     1,000 |         1 µs |      9.97 µs |           1 ms | (astronomical)
 1,000,000 |         1 ms |      19.9 ms |   16.7 minutes | (astronomical)

For n = 100: 2^100 operations take 4.02e+13 years
(the age of the Universe is about 13.8 billion years)
```

Read the last column: for only $n=40$ elements, listing all the subsets would already take more than **18 minutes**... and for $n=100$, thousands of times the age of the Universe (see the two lines below the table). Conversely, for a million customers, the linear or quasilinear method remains within reach of a laptop (from about one millisecond to about twenty), whereas the quadratic method takes about **17 minutes**. Same hardware, same data: only the **complexity** changes.

> ⚠️ **Big O describes growth, not speed.** An $O(n)$ algorithm with a huge constant can be slower than an $O(n^2)$ one for small $n$. But as the data grow, the shape of the curve always wins in the end: this is what the figure below shows.

![Left: number of operations by complexity class (logarithmic vertical scale). Right: time measured to search for an absent element in a list (linear) and in a set (constant).](figures/ch04-complexity.png)

### 4.8.3 Measuring: time, with method

Theory says what *should* happen; **measurement** checks what *really* happens. Python provides the `timeit` module. Two precautions: repeat the measurement and keep the **minimum** (the machine's other programs can only slow the measurement down, never speed it up), and compare **ratios** rather than raw durations, because the latter depend on the machine.

> ⚠️ **The times in this section vary from one machine to another, and from one run to the next.** So we show only **rounded ratios**. On your machine the exact values will differ, but the **order of magnitude** should be the same. If it is not, that is interesting: find out why!

**Test 1: list versus set.** Find out whether an identifier is present among $n$ customers. In a list (`x in items`), Python reads the elements one by one: $O(n)$. In a **set** (`set`), which stores its elements the way a dictionary does, the search is $O(1)$ on average. We search for an **absent** element (the worst case for the list) and multiply $n$ by 100 (measuring code not shown):


The test confirms that the list takes a time proportional to $n$ (multiplying $n$ by 100 multiplies the time by something of the order of 100), whereas the set is **insensitive** to size (ratio close to 1). The gain is not 20%: at $n=100{,}000$, panel (b) of the figure above shows a gap of **several orders of magnitude** between the two curves.

> 💡 **A reflex to remember.** You have a list of 100,000 customers to check against a list of 50,000 "active" customers. Writing `[c for c in customers if c in active]` with `active` as a **list** makes up to $100{,}000\times50{,}000=5\cdot10^9$ comparisons. A single line, `active = set(active)`, brings this down to $\approx100{,}000$ operations. It is probably the most rewarding optimization in all of practical data science.

**Test 2: the "doubling" test.** A simple technique for guessing the complexity of some code: double $n$ and see by how much the time is multiplied. About ×2: linear. About ×4: quadratic. About ×8: cubic. Let us compare two ways of detecting duplicate orders, the first by pairs, the second in a single pass:

```python
def duplicates_naive(ids):
    """Compare every pair: O(n²)."""
    n = len(ids)
    return [ids[i] for i in range(n) for j in range(i + 1, n) if ids[i] == ids[j]]

def duplicates_set(ids):
    """A single pass with a set of the values already seen: O(n)."""
    seen, duplicates = set(), []
    for x in ids:
        if x in seen:
            duplicates.append(x)
        seen.add(x)
    return duplicates

print(duplicates_naive([4, 8, 4, 1, 8]), duplicates_set([4, 8, 4, 1, 8]))
```
<!--output-->
```text
[4, 8] [4, 8]
```


The version by pairs is **quadratic**: doubling $n$ multiplies the time by a number close to 4. The single-pass version is **linear**: doubling $n$ multiplies the time by a number close to 2 (sometimes a little more, because of the computer's cache memory). The measurements are noisy: run the block several times and you will see these ratios fluctuate slightly, but not change order of magnitude.

### 4.8.4 Python loops versus vectorized computation

In 4.4, we said that NumPy and pandas are "fast". Here is the evidence: computing the sum of the squares of 1 million amounts. Both versions are $O(n)$, but the **constant** is not at all the same: a Python loop interprets the turns one by one, whereas NumPy runs a loop in compiled code.

```python
import numpy as np

rng = np.random.default_rng(7)
amounts = np.exp(rng.normal(3.9, 0.55, size=1_000_000))       # 1 million simulated amounts
as_list = amounts.tolist()

total = 0.0
for v in as_list:                      # a Python loop
    total += v * v
print(np.isclose(total, np.sum(amounts ** 2)))     # the same sum, vectorized: np.sum(amounts ** 2)
```
<!--output-->
```text
True
```


The same theoretical complexity, but a factor of **tens** (even hundreds, depending on the machine) in favor of NumPy: complexity does not tell the whole story, then; constants matter too. The data scientist's practical rule: **whenever you write a `for` loop over the rows of a table, ask yourself whether a vectorized operation exists**. The same goes for pandas: an operation on a whole column is almost always better than `apply` row by row.


The same verdict with pandas (`df["amount_before_tax"].apply(lambda x: x * 1.19)` against `df["amount_before_tax"] * 1.19`, on 200,000 rows): `apply` calls a Python function **for each row**, whereas multiplying the whole column is done in one go, in compiled code. The factor depends on the machine (of the order of several tens to several hundreds), but the message is always the same.

### 4.8.5 Memoization: never compute the same thing twice

> 💡 **Intuition.** When someone asks you "what is 17 × 23?", you work it out. If they ask you ten more times, you will not redo the calculation: you remember the answer. **Memoization** does the same: it **remembers** the result of a function for each argument already met.

The classic example is the Fibonacci sequence: $F(0)=0$, $F(1)=1$, $F(n)=F(n-1)+F(n-2)$. The recursive definition is very elegant, but it recomputes the same values an enormous number of times: to compute $F(5)$, it computes $F(3)$ twice, $F(2)$ three times, and so on. Let us count the calls of the naive version (measuring program not shown; it is the one from 4.3.4): 15 calls for $F(5)$, 1,973 for $F(15)$, **242,785** for $F(25)$. With memory, 6, 16 and 26 calculations are enough: a single added line, `@lru_cache(maxsize=None)` above the function's definition (see 4.3.4).


For $F(25)$: 242,785 calls against 26 (one per value from 0 to 25). The naive version is **exponential** (the number of calls grows like $1.6^n$), the memoized version is **linear**. We have turned an impossible calculation into an instant one, in exchange for a little **memory**: this is the classic trade-off between time and space.

This trade-off is everywhere: a million amounts take up about **32 MB** in a Python list, but only **8 MB** in a NumPy array, which stores its numbers side by side, without any "packaging": about four times less memory, which is one of the reasons for its speed.


### 4.8.6 Profiling: measure before you optimize

> 💡 **Golden rule.** *"Premature optimization is the root of all evil."* (Donald Knuth). Do not guess where the program is slow: **measure**. In a 50-line program, 95% of the time is typically spent in 1 or 2 lines. Optimizing those gives you everything; optimizing the rest changes nothing.

The tool is called a **profiler**: `cProfile` records, for each function, the number of calls and the time spent. Here is a small report that cleans order identifiers, looks for duplicates and computes a mean. It is written in all innocence, but one of its steps is a hidden trap. Which one?

```python
def clean(ids):
    return [int(x) for x in ids]

def mean(ids):
    return sum(ids) / len(ids)

def report(ids):
    cleaned = clean(ids)
    return len(duplicates_naive(cleaned)), mean(cleaned)
```

We profile it with `cProfile` (the output is long and not reproduced; we summarize the essentials):

```python
import cProfile

cProfile.run("report(data)", sort="cumtime")       # shows, for each function, the number of calls and the time spent
```


The profiler's report points straight at the culprit: `duplicates_naive` (our quadratic detector by pairs) takes nearly 100% of the time, far ahead of `clean`, `mean` and `report` (0%). There is no point in speeding up `clean`: instead, we replace `duplicates_naive` with `duplicates_set`, which is linear (4.8.3). This is the approach of all optimization work: **measure**, **find the bottleneck**, **change the algorithm or the data structure**, then **measure again** to confirm the gain.

> ⚠️ **Order of priorities.** (1) First, code that is **correct** and readable (4.6, with its tests). (2) Then, if it is too slow, **measure**. (3) Optimize the **algorithm** first (complexity), then the **vectorization**, and only as a last resort the micro-details. A test that stays green after the optimization shows that you have not broken what it checks.

### 4.8.7 An example: pairs of products bought together

Back to the shop. The owner would like to know which products are **often bought together** so she can offer bundles. Her catalog contains 40 products. First idea: examine **all the possible carts** of 10 products... Remember 1.6: there are $\binom{40}{10}=847{,}660{,}528$ of them. Even at a million carts examined per second, that takes more than 14 minutes *for a single cart size*, and the total number of subsets is $2^{40}\approx 10^{12}$. But the owner does not need all the **possible** carts: only the carts **actually bought**. It is enough to count, cart by cart, the pairs it contains: the complexity then depends on the size of the data, not on the size of the universe of possibilities. Here, `carts` is a list of 20,000 simulated carts (2 to 5 products drawn at random for each one), and in 15% of them we added the pair of products 7 and 12.


```python
counter = Counter()
for cart in carts:
    for pair in combinations(cart, 2):                       # all the pairs IN the cart
        counter[pair] += 1
print(counter.most_common(3))
```
<!--output-->
```text
[((7, 12), 3017), ((7, 8), 395), ((5, 12), 392)]
```


In barely more than 120,000 operations (instead of several hundred million), the pair $(7,12)$ stands out clearly: it is the association we planted in the simulation, and the other pairs, due simply to chance, have far smaller counts. The method is **linear** in the number of carts (each cart of $k$ products supplies $\binom k2$ pairs, and $k\le 7$ here). This is exactly the idea behind recommendation algorithms ("association rules"): count what really happened, do not explore what could have happened.

> 📒 **Practice.** Workbook, chapter 4: application 4.8 (association rules: support, confidence, lift); exercise 4.14 (cost of an algorithm).

> ✅ **Key takeaways (complexity and optimization).**
>
> - **Complexity** measures how the number of operations grows with $n$, independently of the machine. $f(n)=O(g(n))$: from a rank $n_0$ on, $f\le c\,g$.
> - From the slowest to the fastest: $O(2^n)$ (impractical from $n\approx 50$), $O(n^2)$, $O(n\log n)$, $O(n)$, $O(\log n)$, $O(1)$.
> - **Data structure = complexity.** Searching a list is $O(n)$, searching a `set` or a dictionary $O(1)$; a sorted list allows binary search in $O(\log n)$.
> - **Doubling test**: $n$ doubles, time ×2 → linear; ×4 → quadratic.
> - **Vectorize**: NumPy and pandas are tens to hundreds of times faster than Python loops, at equal complexity.
> - **Memoization** (`@lru_cache`): trade memory for time, by never computing the same thing twice.
> - **Measure, do not guess**: profile (`cProfile`), find the bottleneck, change the algorithm, measure again. Durations vary from one machine to another; orders of magnitude and ratios do not.


## Chapter 4 summary

You can now:

- **program in Python** (4.1): variables and types, collections (list, tuple, dictionary, set), conditions, loops, functions, errors and `try / except`, reading a CSV file, and a small complete program (the receipt) tested with `assert`;
- **redo the same analyses in R** (4.2): vectors, `data.frame`, statistical tests "out of the box", `dplyr`; and know that Python and R give the same numbers when you ask them the same question;
- **think like a computer scientist** (4.3): choose a structure (list, dictionary, set, stack, queue), write a recursion with its base case, prove a binary search or a sort with an invariant, and sort no more than necessary;
- **handle data** (4.4): NumPy arrays and broadcasting; pandas DataFrames, selection, `groupby`, joins, missing values, dates;
- **draw honestly** (4.5): choose the right chart for the question, the anatomy of a matplotlib chart, seaborn, ggplot2, and the traps of the misleading chart (the truncated axis above all);
- (optional, 4.6) **structure and test**: classes and dataclasses, readable code, `pytest` tests aimed at the boundaries;
- (optional, 4.7) **place** SAS, MATLAB and Julia in relation to Python and R;
- (optional, 4.8) **count the cost** of an algorithm (the $O(\cdot)$ notation), prefer vectorization, memoize, and measure before optimizing.

> ✅ **Three reflexes to take with you.** (1) *Compute a small case by hand before coding*: it is your oracle. (2) *Read an error message starting from the last line.* (3) *Check a result by a second route* (Python against R, two methods, a control total).

Chapter 5 teaches you to **go and get** the data where they really live: in relational databases, with the SQL language. There you will find `orders.csv` again, joins (as in 4.4.10), aggregations (like `groupby`) and the idea of the **index**, the sorted tree that makes binary search possible.

> 📒 **Practice.** The volume I **workbook** (chapter 4) contains eight guided applications (the complete receipt, the weekly report, the dashboard, the shop's tested module, association rules…) and fourteen solved exercises.
