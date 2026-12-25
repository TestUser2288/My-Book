## 4.8 ➕ Going further: algorithmic complexity and code optimization

> 🧭 **Optional section.** Correct code is not always **usable** code: the same result can take one second or three days depending on how you go about it. **Algorithmic complexity** gives you a language for comparing methods *before* writing them, and measuring time (*profiling*) tells you where to act *afterwards*. This section keeps the promise made in section 1.6, where we saw that the shop cannot "list all the possible carts".

### 4.8.1 The idea: count operations, not seconds

> 💡 **Intuition.** The owner is looking for a customer in her address book. If the book is **not sorted**, she has to read the names one by one: for 1,000 customers, that takes 500 readings on average, and 1,000 in the worst case. If the book is **in alphabetical order**, she opens it in the middle, sees whether the name comes before or after, and eliminates half the book at each step: 1,000 customers are settled in **10 steps** (because $2^{10}=1{,}024$). With a million customers, the first method needs a million readings, the second **20**.

What matters is not the speed of the computer or of the language, but the **way the number of operations grows when the size $n$ of the data grows**. This is the **complexity** of the algorithm. Let us check it by actually counting the comparisons (with a small measuring program, not shown here): for $n=1{,}000$ customers, linear reading takes **1,000** comparisons in the worst case, binary search **10**; for $n=1{,}000{,}000$, **1,000,000** against **20**.

```python hide
def linear_search(items, target):
    """Read the elements one by one. Return the number of comparisons made."""
    comparisons = 0
    for x in items:
        comparisons += 1
        if x == target:
            break
    return comparisons

def binary_search(ordered, target):
    """Cut the interval in two at each step (SORTED list). Return the number of comparisons."""
    low, high, comparisons = 0, len(ordered) - 1, 0
    while low <= high:
        middle = (low + high) // 2
        comparisons += 1
        if ordered[middle] == target:
            break
        if ordered[middle] < target:
            low = middle + 1
        else:
            high = middle - 1
    return comparisons

for n in [1_000, 1_000_000]:
    customers = list(range(n))               # sorted identifiers 0, 1, ..., n-1
    target = n - 1                           # the worst case for linear reading
    print(f"n = {n:>9,}: linear = {linear_search(customers, target):>9,} comparisons, "
          f"binary = {binary_search(customers, target)} comparisons")
```
<!--output-->
```text
n =     1,000: linear =     1,000 comparisons, binary = 10 comparisons
n = 1,000,000: linear = 1,000,000 comparisons, binary = 20 comparisons
```

These numbers do not depend on the machine: that is what makes complexity so useful. The first method is **linear**, the second **logarithmic**: multiplying $n$ by 1,000 multiplies the work of the first by 1,000, but adds only about ten steps to the second.

### 4.8.2 The $O(\cdot)$ notation: a rigorous definition

We do not care about the details ("3 operations per turn of the loop" or "5"). We keep only the **shape of the growth**, hence a notation that "forgets" the constants.

> 📐 **Definition (big O).** We write $f(n)=O(g(n))$ if there are a constant $c>0$ and a rank $n_0$ such that
> $$f(n)\le c\,g(n)\qquad\text{for all }n\ge n_0 .$$
> In words: from a certain rank on, $f$ does not exceed a fixed multiple of $g$.

**Worked by hand.** An algorithm performs $f(n)=3n^2+5n+2$ operations. Let us show that $f(n)=O(n^2)$ with $c=4$. We need $3n^2+5n+2\le 4n^2$, that is $n^2-5n-2\ge0$. For $n=5$: $25-25-2=-2<0$ (the inequality is false). For $n=6$: $36-30-2=4\ge0$ (true), and the quadratic is increasing from there on: $n_0=6$ works. The numerical calculation confirms it: the inequality $f(n)\le4n^2$ is false for $n=1,\dots,5$ and true from $n=6$ on.

```python hide
f = lambda n: 3 * n**2 + 5 * n + 2
wrong = [n for n in range(1, 10_000) if f(n) > 4 * n**2]
print("values of n for which f(n) > 4 n²:", wrong)
print("so the inequality f(n) <= 4 n² is true from n =", wrong[-1] + 1)
```
<!--output-->
```text
values of n for which f(n) > 4 n²: [1, 2, 3, 4, 5]
so the inequality f(n) <= 4 n² is true from n = 6
```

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

```python hide-code
import math

def duration(operations, speed=1e9):
    """Translate a number of operations into a readable duration."""
    s = operations / speed
    for threshold, name in [(3.15e7, "years"), (86400, "days"), (3600, "hours"), (60, "minutes"), (1, "seconds")]:
        if s >= threshold:
            value = s / threshold
            return f"{value:,.1f} {name}" if value < 1e6 else f"{value:.2e} {name}"
    if s < 1e-6:
        return f"{s * 1e9:.3g} ns"
    if s < 1e-3:
        return f"{s * 1e6:.3g} µs"
    return f"{s * 1e3:.3g} ms"

print(f"{'n':>10} | {'n':>12} | {'n log2 n':>12} | {'n²':>14} | 2^n")
for n in [10, 40, 1_000, 1_000_000]:
    row = [duration(n), duration(n * math.log2(n)), duration(n**2)]
    expo = duration(2**n) if n <= 100 else "(astronomical)"
    print(f"{n:>10,} | {row[0]:>12} | {row[1]:>12} | {row[2]:>14} | {expo}")
print()
print("For n = 100: 2^100 operations take", duration(2**100))
print("(the age of the Universe is about 13.8 billion years)")
```
<!--output-->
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

```python hide
from timeit import repeat

def timing(f, number):
    """Minimum time (in seconds) of ONE call to f, over 5 repetitions of `number` calls."""
    return min(repeat(f, number=number, repeat=5)) / number

results = {}
for n in [1_000, 100_000]:
    as_list = list(range(n))
    as_set = set(as_list)
    results[n] = (timing(lambda: -1 in as_list, 200), timing(lambda: -1 in as_set, 200_000))

r_list = results[100_000][0] / results[1_000][0]
r_set = results[100_000][1] / results[1_000][1]
print("list: n x100 -> the time is multiplied by something like 100 (between 30 and 300):", 30 < r_list < 300)
print("set : n x100 -> the time stays about the same (ratio < 5):", r_set < 5)
```
<!--output-->
```text
list: n x100 -> the time is multiplied by something like 100 (between 30 and 300): True
set : n x100 -> the time stays about the same (ratio < 5): True
```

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

```python hide
print("same result on a small example:", duplicates_naive([4, 8, 4, 1, 8]), duplicates_set([4, 8, 4, 1, 8]))

for name, f, sizes in [("naive (pairs)", duplicates_naive, [1_000, 2_000, 4_000]),
                       ("set          ", duplicates_set, [50_000, 100_000, 200_000])]:
    datasets = [list(range(n)) for n in sizes]                  # the data are prepared BEFORE the measurement
    t = [timing(lambda ids=ids: f(ids), 1) for ids in datasets]
    r1, r2 = t[1] / t[0], t[2] / t[1]
    expected = (2.5, 6) if "pairs" in name else (1.3, 3.5)          # quadratic: close to 4; linear: close to 2
    print(f"{name}: n x2 -> time ratio within the expected range {expected}:", expected[0] < r1 < expected[1] and expected[0] < r2 < expected[1])
```
<!--output-->
```text
same result on a small example: [4, 8] [4, 8]
naive (pairs): n x2 -> time ratio within the expected range (2.5, 6): True
set          : n x2 -> time ratio within the expected range (1.3, 3.5): True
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

```python hide
import numpy as np

rng = np.random.default_rng(7)
amounts = np.exp(rng.normal(3.9, 0.55, size=1_000_000))       # 1 million simulated amounts
as_list = amounts.tolist()

def sum_squares_loop(values):
    total = 0.0
    for v in values:
        total += v * v
    return total

def sum_squares_numpy(values):
    return float(np.sum(values ** 2))

print("same results?", np.isclose(sum_squares_loop(as_list), sum_squares_numpy(amounts)))
t_loop = timing(lambda: sum_squares_loop(as_list), 3)
t_numpy = timing(lambda: sum_squares_numpy(amounts), 3)
print("the NumPy version is at least 5 times faster:", t_loop / t_numpy > 5)
```
<!--output-->
```text
same results? True
the NumPy version is at least 5 times faster: True
```

The same theoretical complexity, but a factor of **tens** (even hundreds, depending on the machine) in favor of NumPy: complexity does not tell the whole story, then; constants matter too. The data scientist's practical rule: **whenever you write a `for` loop over the rows of a table, ask yourself whether a vectorized operation exists**. The same goes for pandas: an operation on a whole column is almost always better than `apply` row by row.

```python hide
import pandas as pd

df = pd.DataFrame({"amount_before_tax": amounts[:200_000]})
tax_apply = df["amount_before_tax"].apply(lambda x: x * 1.19)       # one Python function call per row
tax_column = df["amount_before_tax"] * 1.19                         # one operation on the whole column

print("same results?", np.allclose(tax_apply, tax_column))
t_apply = timing(lambda: df["amount_before_tax"].apply(lambda x: x * 1.19), 3)
t_column = timing(lambda: df["amount_before_tax"] * 1.19, 3)
print("the operation on the column is at least 5 times faster:", t_apply / t_column > 5)
```
<!--output-->
```text
same results? True
the operation on the column is at least 5 times faster: True
```

The same verdict with pandas (`df["amount_before_tax"].apply(lambda x: x * 1.19)` against `df["amount_before_tax"] * 1.19`, on 200,000 rows): `apply` calls a Python function **for each row**, whereas multiplying the whole column is done in one go, in compiled code. The factor depends on the machine (of the order of several tens to several hundreds), but the message is always the same.

### 4.8.5 Memoization: never compute the same thing twice

> 💡 **Intuition.** When someone asks you "what is 17 × 23?", you work it out. If they ask you ten more times, you will not redo the calculation: you remember the answer. **Memoization** does the same: it **remembers** the result of a function for each argument already met.

The classic example is the Fibonacci sequence: $F(0)=0$, $F(1)=1$, $F(n)=F(n-1)+F(n-2)$. The recursive definition is very elegant, but it recomputes the same values an enormous number of times: to compute $F(5)$, it computes $F(3)$ twice, $F(2)$ three times, and so on. Let us count the calls of the naive version (measuring program not shown; it is the one from 4.3.4): 15 calls for $F(5)$, 1,973 for $F(15)$, **242,785** for $F(25)$. With memory, 6, 16 and 26 calculations are enough: a single added line, `@lru_cache(maxsize=None)` above the function's definition (see 4.3.4).

```python hide
from functools import lru_cache

calls = 0
def fib(n):
    global calls
    calls += 1
    return n if n < 2 else fib(n - 1) + fib(n - 2)

@lru_cache(maxsize=None)             # a single added line: "remember the results"
def fib_memo(n):
    return n if n < 2 else fib_memo(n - 1) + fib_memo(n - 2)

for n in [5, 15, 25]:
    calls = 0
    value = fib(n)
    print(f"F({n}) = {value:>6}: naive version = {calls:>7,} calls", end="")
    fib_memo.cache_clear()
    fib_memo(n)
    print(f", with memory = {fib_memo.cache_info().misses} calculations")

print("F(80) with memory:", fib_memo(80), "(the naive version would never finish)")
```
<!--output-->
```text
F(5) =      5: naive version =      15 calls, with memory = 6 calculations
F(15) =    610: naive version =   1,973 calls, with memory = 16 calculations
F(25) =  75025: naive version = 242,785 calls, with memory = 26 calculations
F(80) with memory: 23416728348467685 (the naive version would never finish)
```

For $F(25)$: 242,785 calls against 26 (one per value from 0 to 25). The naive version is **exponential** (the number of calls grows like $1.6^n$), the memoized version is **linear**. We have turned an impossible calculation into an instant one, in exchange for a little **memory**: this is the classic trade-off between time and space.

This trade-off is everywhere: a million amounts take up about **32 MB** in a Python list, but only **8 MB** in a NumPy array, which stores its numbers side by side, without any "packaging": about four times less memory, which is one of the reasons for its speed.

```python hide
import sys

python_list = amounts.tolist()
list_bytes = sys.getsizeof(python_list) + sum(sys.getsizeof(v) for v in python_list)
print(f"Python list of 1,000,000 floats   : {list_bytes / 1e6:.0f} MB")
print(f"NumPy array with the same contents: {amounts.nbytes / 1e6:.0f} MB")
```
<!--output-->
```text
Python list of 1,000,000 floats   : 32 MB
NumPy array with the same contents: 8 MB
```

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

```python noexec
import cProfile

cProfile.run("report(data)", sort="cumtime")       # shows, for each function, the number of calls and the time spent
```

```python hide
import cProfile
import pstats

data = [str(i % 3000) for i in range(6000)]       # 6,000 identifiers, 3,000 of them duplicates

profile = cProfile.Profile()
profile.runcall(report, data)
stats = pstats.Stats(profile)
total = sum(tt for (_, _, tt, _, _) in stats.stats.values())
ranking = sorted(stats.stats.items(), key=lambda kv: kv[1][2], reverse=True)

print(f"{'function':<18}{'calls':>10}{'share of time':>16}")
for (file, line, name), (cc, nc, tt, ct, _) in [c for c in ranking if c[0][0] != "~"][:4]:   # leave out internal functions
    print(f"{name:<18}{nc:>10,}{100 * tt / total:>15.0f}%")
```
<!--output-->
```text
function               calls   share of time
duplicates_naive           1            100%
clean                      1              0%
report                     1              0%
mean                       1              0%
```

The profiler's report points straight at the culprit: `duplicates_naive` (our quadratic detector by pairs) takes nearly 100% of the time, far ahead of `clean`, `mean` and `report` (0%). There is no point in speeding up `clean`: instead, we replace `duplicates_naive` with `duplicates_set`, which is linear (4.8.3). This is the approach of all optimization work: **measure**, **find the bottleneck**, **change the algorithm or the data structure**, then **measure again** to confirm the gain.

> ⚠️ **Order of priorities.** (1) First, code that is **correct** and readable (4.6, with its tests). (2) Then, if it is too slow, **measure**. (3) Optimize the **algorithm** first (complexity), then the **vectorization**, and only as a last resort the micro-details. A test that stays green after the optimization shows that you have not broken what it checks.

### 4.8.7 An example: pairs of products bought together

Back to the shop. The owner would like to know which products are **often bought together** so she can offer bundles. Her catalog contains 40 products. First idea: examine **all the possible carts** of 10 products... Remember 1.6: there are $\binom{40}{10}=847{,}660{,}528$ of them. Even at a million carts examined per second, that takes more than 14 minutes *for a single cart size*, and the total number of subsets is $2^{40}\approx 10^{12}$. But the owner does not need all the **possible** carts: only the carts **actually bought**. It is enough to count, cart by cart, the pairs it contains: the complexity then depends on the size of the data, not on the size of the universe of possibilities. Here, `carts` is a list of 20,000 simulated carts (2 to 5 products drawn at random for each one), and in 15% of them we added the pair of products 7 and 12.

```python hide
from collections import Counter
from itertools import combinations

rng = np.random.default_rng(21)
n_carts, n_products = 20_000, 40
carts = []
for _ in range(n_carts):
    size = int(rng.integers(2, 6))                           # between 2 and 5 products
    cart = set(rng.choice(n_products, size=size, replace=False).tolist())
    if rng.random() < 0.15:                                  # 15% of customers buy the pair 7 + 12
        cart |= {7, 12}
    carts.append(sorted(cart))


```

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

```python hide
counter = Counter()
operations = 0
for cart in carts:
    for pair in combinations(cart, 2):                       # all the pairs IN the cart
        counter[pair] += 1
        operations += 1

print(f"{n_carts:,} carts read, {operations:,} pairs counted in total")
print(f"(against {math.comb(40, 10):,} subsets of 10 products if we listed everything)")
print("the 3 most frequent pairs:")
for pair, count in counter.most_common(3):
    print(f"   products {pair}: {count:,} carts ({100 * count / n_carts:.1f}%)")
```
<!--output-->
```text
20,000 carts read, 120,761 pairs counted in total
(against 847,660,528 subsets of 10 products if we listed everything)
the 3 most frequent pairs:
   products (7, 12): 3,017 carts (15.1%)
   products (7, 8): 395 carts (2.0%)
   products (5, 12): 392 carts (2.0%)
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
