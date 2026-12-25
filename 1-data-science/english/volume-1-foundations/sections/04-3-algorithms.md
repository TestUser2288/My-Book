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

```python hide
values = [44.8, 34.5, 88.2, 30.1, 110.1]
comparisons = len(values) - 1                 # one comparison per element read after the first
print(largest(values), comparisons)
```
<!--output-->
```text
110.1 4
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

```python hide
import csv

with open("data/orders.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
amounts = [float(r["amount"]) for r in rows]
print("number of amounts:", len(amounts))

def linear_search(items, target):
    """Scan the list from left to right. Return (position or -1, number of comparisons)."""
    comparisons = 0
    for i, v in enumerate(items):
        comparisons += 1
        if v == target:
            return i, comparisons
    return -1, comparisons

print("search 44.8  (first in the list):", linear_search(amounts, 44.8))
print("search 255.7 (the largest order):", linear_search(amounts, 255.7))
print("search 1.0   (absent)           :", linear_search(amounts, 1.0))
```
<!--output-->
```text
number of amounts: 400
search 44.8  (first in the list): (0, 1)
search 255.7 (the largest order): (156, 157)
search 1.0   (absent)           : (-1, 400)
```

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

```python hide
catalog = {
    "Tableware": {
        "bowls": {"blue bowl": (12.5, 10), "green bowl": (12.5, 4)},
        "cups": {"cup": (8.0, 20)},
    },
    "Decoration": {"candle": (15.9, 6), "tray": (45.0, 2)},
}
```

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

```python hide
calls = 0
def fib_naive(n):
    global calls
    calls += 1
    return n if n < 2 else fib_naive(n - 1) + fib_naive(n - 2)

for n in (10, 20, 25):
    calls = 0
    value = fib_naive(n)
    print(f"fib({n}) = {value}   number of calls: {calls}")
```
<!--output-->
```text
fib(10) = 55   number of calls: 177
fib(20) = 6765   number of calls: 21891
fib(25) = 75025   number of calls: 242785
```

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

```python hide
def binary_c(ordered, target):
    l, r, comparisons = 0, len(ordered) - 1, 0
    while l <= r:
        m = (l + r) // 2
        comparisons += 1
        if ordered[m] == target:
            return m, comparisons
        elif ordered[m] < target:
            l = m + 1
        else:
            r = m - 1
    return -1, comparisons

example = [8, 15, 22, 31, 40, 47, 58, 66, 79]
print(binary_c(example, 47), binary_c(example, 50))
```
<!--output-->
```text
(5, 3) (-1, 3)
```

> 📐 **Proof of correctness and termination.**
>
> **Invariant:** *if the target is in the list, it is at an index between $l$ and $r$ inclusive.*
> *Initialization*: $l=0$, $r=n-1$: the whole list. *Maintenance*: if `ordered[m] < target`, since the list is sorted, all the elements with index $\le m$ are $<$ target: we can eliminate them, hence $l=m+1$. Symmetrically if `ordered[m] > target`. The invariant remains true. *Conclusion*: if the loop stops because $l>r$, the zone is empty, so the target is absent (we return $-1$); if it stops on `ordered[m] == target`, we have won.
>
> **Termination and cost:** let $s=r-l+1$ be the size of the zone. At each turn, the new zone has at most $\lfloor s/2\rfloor$ elements (we have eliminated the middle and one half). After $k$ turns, the size is at most $\lfloor n/2^k\rfloor$, which becomes $0$ as soon as $2^k>n$. The algorithm therefore stops in **at most $\lfloor\log_2 n\rfloor+1$ turns**. $\blacksquare$

Let us check the theoretical bound on our 400 sorted amounts, by searching for **each** of the 400 amounts and noting the worst case: we observe at most **9** comparisons (the bound is $\lfloor\log_2 400\rfloor+1=9$), **7.42** on average, and 8 for an absent value such as 1.0.

```python hide
import math

ordered = sorted(amounts)
worst = max(binary_c(ordered, v)[1] for v in amounts)
average = sum(binary_c(ordered, v)[1] for v in amounts) / len(amounts)
print("theoretical bound (floor(log2 n) + 1):", math.floor(math.log2(len(amounts))) + 1)
print("worst case observed                  :", worst)
print("average observed                     :", round(average, 2))
print("absent value (linear / binary)       :",
      linear_search(ordered, 1.0)[1], "/", binary_c(ordered, 1.0)[1])
```
<!--output-->
```text
theoretical bound (floor(log2 n) + 1): 9
worst case observed                  : 9
average observed                     : 7.42
absent value (linear / binary)       : 400 / 8
```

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

```python hide
def insertion_sort_c(items):
    a = list(items)                       # we work on a copy
    comparisons = 0
    for i in range(1, len(a)):
        x = a[i]
        j = i - 1
        while j >= 0:
            comparisons += 1
            if a[j] > x:
                a[j + 1] = a[j]           # shift to the right
                j -= 1
            else:
                break
        a[j + 1] = x                      # insert x in its place
    return a, comparisons

print(insertion_sort_c([30, 12, 25, 8, 19]))
```
<!--output-->
```text
([8, 12, 19, 25, 30], 9)
```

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

```python hide
def merge_sort_c(items):
    """Return (sorted list, number of comparisons)."""
    if len(items) <= 1:                           # base case
        return list(items), 0
    middle = len(items) // 2
    left, c1 = merge_sort_c(items[:middle])
    right, c2 = merge_sort_c(items[middle:])
    merged, i, j, c = [], 0, 0, 0
    while i < len(left) and j < len(right):       # interleave the two sorted halves
        c += 1
        if left[i] <= right[j]:
            merged.append(left[i]); i += 1
        else:
            merged.append(right[j]); j += 1
    merged.extend(left[i:])                       # elements remain on one side only
    merged.extend(right[j:])
    return merged, c1 + c2 + c

print(merge_sort_c([44, 12, 30, 8, 25, 19]))
```
<!--output-->
```text
([8, 12, 19, 25, 30, 44], 9)
```

Let us compare the two on our 400 amounts. Insertion sort makes **41,010** comparisons, merge sort **2,972**; both give the same result as `sorted()`, and the formulas $n^2/4=40{,}000$ and $n\log_2 n\approx3{,}458$ give the right order of magnitude.

```python hide
sort1, c_ins = insertion_sort_c(amounts)
sort2, c_mrg = merge_sort_c(amounts)
print("insertion sort: ", c_ins, "comparisons")
print("merge sort    : ", c_mrg, "comparisons")
print("same result as sorted():", sort1 == sorted(amounts) == sort2)
print("n^2 / 4 =", len(amounts) ** 2 // 4, "  |  n log2 n =", round(len(amounts) * math.log2(len(amounts))))
```
<!--output-->
```text
insertion sort:  41010 comparisons
merge sort    :  2972 comparisons
same result as sorted(): True
n^2 / 4 = 40000   |  n log2 n = 3458
```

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
