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

```python hide
import time

x = np.random.default_rng(0).uniform(10, 100, size=1_000_000)
as_list = x.tolist()

t0 = time.perf_counter()
with_tax_loop = [v * 1.19 for v in as_list]      # a Python loop
t1 = time.perf_counter()
with_tax_numpy = x * 1.19                        # a vectorized operation
t2 = time.perf_counter()

print("same results:", np.array_equal(with_tax_loop, with_tax_numpy))
print("NumPy at least 5 times faster:", (t1 - t0) / (t2 - t1) > 5)
```
<!--output-->
```text
same results: True
NumPy at least 5 times faster: True
```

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

```python hide
try:
    A - A.mean(axis=1)          # shape (3,) instead of (3, 1)
except ValueError as e:
    print("ValueError:", e)
```
<!--output-->
```text
ValueError: operands could not be broadcast together with shapes (3,4) (3,) 
```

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

```python hide
rng = np.random.default_rng(42)
days = rng.normal(loc=120, scale=15, size=100_000)    # 100,000 simulated days, N(120, 15²)
print("simulated mean:", round(days.mean(), 1))
print("share of days with more than 150 sales:", round((days > 150).mean(), 4))
```
<!--output-->
```text
simulated mean: 119.9
share of days with more than 150 sales: 0.0233
```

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

```python hide
import numpy as np
import pandas as pd

pd.set_option("display.width", 110)          # so that wide tables are not cut when displayed
pd.set_option("display.max_columns", 20)
```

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

```python hide
df.info()
```
<!--output-->
```text
<class 'pandas.DataFrame'>
RangeIndex: 400 entries, 0 to 399
Data columns (total 4 columns):
 #   Column         Non-Null Count  Dtype  
---  ------         --------------  -----  
 0   channel        400 non-null    str    
 1   amount         400 non-null    float64
 2   delivery_days  400 non-null    int64  
 3   satisfaction   400 non-null    int64  
dtypes: float64(1), int64(2), str(1)
memory usage: 14.9 KB
```

`info()` is the best first reflex: number of rows, name and type of each column, number of **non-null** values (here, 400 everywhere: no missing values) and memory used.

The file contains no **date**, yet most real sales data have one. To illustrate working with dates (4.4.12) and with several tables (4.4.10), we will **add two simulated columns**: the date of each order (spread over 20 weeks starting on Monday, January 5, 2026) and a customer number (120 possible customers). The simulation is reproducible thanks to the seed (the code is given in the setup of the workbook, chapter 4); the `date` column has the type `datetime64`, and `order_id` numbers the orders chronologically:

```python hide
rng = np.random.default_rng(7)
days = rng.integers(0, 140, size=len(df))              # one day drawn out of 140 (= 20 weeks)
df["date"] = pd.Timestamp("2026-01-05") + pd.to_timedelta(days, unit="D")
df["customer_id"] = rng.integers(1, 121, size=len(df)) # customers numbered from 1 to 120
df = df.sort_values("date").reset_index(drop=True)     # sort by date and renumber the rows
df.insert(0, "order_id", np.arange(1, len(df) + 1))    # an identifier column, placed first
print(df.head(6))
print()
print(df.dtypes)
```
<!--output-->
```text
   order_id  channel  amount  delivery_days  satisfaction       date  customer_id
0         1  Website    49.9              8             2 2026-01-05          100
1         2   Social    21.5              3             4 2026-01-05           46
2         3     Shop    34.2              0             4 2026-01-05           26
3         4  Website   103.0              3             5 2026-01-05           97
4         5   Social    26.7              4             4 2026-01-06          105
5         6     Shop    37.4              0             4 2026-01-06          120

order_id                  int64
channel                     str
amount                  float64
delivery_days             int64
satisfaction              int64
date             datetime64[us]
customer_id               int64
dtype: object
```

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

```python hide
quartiles = pd.qcut(df["amount"], q=4, labels=["Q1", "Q2", "Q3", "Q4"])
print(quartiles.value_counts().sort_index())     # 100 orders in each quartile by construction
```
<!--output-->
```text
amount
Q1    100
Q2    100
Q3    100
Q4    100
Name: count, dtype: int64
```

Notice the difference: with `cut`, the classes are **defined by you** and their counts are unequal; with `qcut`, the counts are **equal** (400 / 4 = 100) and the bounds adapt to the data.

**Replacing values from a dictionary** is done with `map`: `df["satisfaction"].map({1: "very unhappy", 2: "unhappy", 3: "neutral", 4: "happy", 5: "very happy"})` replaces each rating with its label (195 orders are "happy" and 104 "very happy").

**Standardizing**, as announced at the end of 4.4.3, is done on a whole column:

```python hide
z = (df["amount"] - df["amount"].mean()) / df["amount"].std()
print("mean of z is zero:", bool(np.isclose(z.mean(), 0)), "| standard deviation of z:", round(z.std(), 6))
print("orders more than 3 standard deviations from the mean:", int((z.abs() > 3).sum()))
```
<!--output-->
```text
mean of z is zero: True | standard deviation of z: 1.0
orders more than 3 standard deviations from the mean: 7
```

By construction, $z$ has a mean of zero and a standard deviation of 1. Seven orders are beyond 3 standard deviations. If the amounts followed a normal distribution, we would expect only about **one** out of 400 (the probability of being more than 3 standard deviations away is 0.27%, according to the reference values in 2.2). Finding seven confirms what we saw in 3.1.5: the distribution of amounts has a **heavy right tail**.

> 💡 **`apply`: keep it as a last resort.** If a transformation has no vectorized version, `df["col"].apply(my_function)` calls your function **row by row**: convenient, but slow (a Python loop in disguise). The reflex: look for a vectorized operation first (`.str`, `np.where`, `cut`, `map`, arithmetic operators…). On our 400 rows the difference is invisible; when we repeat the amounts 500 times (200,000 rows), `apply` gives the same result as the vectorized version `np.where(big > 50, big * 1.19, big)` but turns out to be **slower**.

```python hide
import time

big = pd.concat([df["amount"]] * 500, ignore_index=True)       # 200,000 amounts

t0 = time.perf_counter()
a = big.apply(lambda v: v * 1.19 if v > 50 else v)                # a Python loop in disguise
t1 = time.perf_counter()
b = np.where(big > 50, big * 1.19, big)                            # vectorized
t2 = time.perf_counter()
print("same result:", np.allclose(a, b))
print("apply slower than the vectorized version:", (t1 - t0) > (t2 - t1))
```
<!--output-->
```text
same result: True
apply slower than the vectorized version: True
```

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

```python hide
import warnings

copy = df.copy()
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    copy[copy["channel"] == "Website"]["amount"] = 0        # ✗ chained assignment
print("warning received:", caught[0].category.__name__)
print("amounts set to 0 by the wrong way:", int((copy["amount"] == 0).sum()))

copy.loc[copy["channel"] == "Website", "amount"] = 0        # ✓ a single operation with loc
print("amounts set to 0 by the right way:", int((copy["amount"] == 0).sum()))
```
<!--output-->
```text
warning received: ChainedAssignmentError
amounts set to 0 by the wrong way: 0
amounts set to 0 by the right way: 148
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

```python hide
print("mean gap is zero in every channel:", bool(np.allclose(df.groupby("channel")["gap_to_channel_mean"].mean(), 0)))
```
<!--output-->
```text
mean gap is zero in every channel: True
```

> ✅ **Key takeaways (`groupby`).** `df.groupby(key)[column].function()`: *split, apply, combine*. `agg` for several summaries, `size` to count rows, `transform` to realign a group result with each row, `pivot_table` and `crosstab` for two-way tables.

### 4.4.10 Combining several tables: `merge` and `concat`

In real life, information is **spread over several tables**: the list of orders on one side, the list of customers on the other (in chapter 5 we will see why, and how SQL does the same thing with `JOIN`). This operation is called a **join**: you match up the rows that share the same **key**.

Let us create the customer table: 125 customers, each with a city. (Customers 121 to 125 have, by construction, never ordered; since the orders were assigned at random to customers 1 to 120, a few other customers will not have ordered anything either. This will be useful.)

```python hide
rng_c = np.random.default_rng(11)
customers = pd.DataFrame({
    "customer_id": np.arange(1, 126),
    "city": rng_c.choice(["City H", "City F", "City G", "City E", "City B"], size=125, p=[0.4, 0.2, 0.2, 0.1, 0.1]),
})

```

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

```python hide
for how in ["inner", "outer"]:
    print(f"--- how='{how}'")
    print(two_orders.merge(records, on="customer_id", how=how))
```
<!--output-->
```text
--- how='inner'
   customer_id  amount    city
0            1      50  City H
--- how='outer'
   customer_id  amount    city
0            1    50.0  City H
1            2     NaN  City F
2            9    80.0     NaN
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

```python hide
print("no orders:", test.loc[test["_merge"] == "left_only", "customer_id"].tolist())
```
<!--output-->
```text
no orders: [1, 6, 43, 50, 67, 84, 121, 122, 123, 124, 125]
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

```python hide
january = df[df["date"] < "2026-02-01"]
february = df[(df["date"] >= "2026-02-01") & (df["date"] < "2026-03-01")]
stacked = pd.concat([january, february])
print(len(january), "+", len(february), "=", len(stacked))
```
<!--output-->
```text
75 + 69 = 144
```

### 4.4.11 Missing values

In real data, something is always missing: a customer left no rating, a sensor broke down, a cell was not filled in. pandas represents these holes with **`NaN`** (*not a number*) for numbers, and with `NaT` for dates. Let us create (code not shown) a copy of our data in which 30 satisfaction ratings, drawn at random, are lost: 7 for Shop, 10 for Social, 13 for Website.

```python hide
rng_m = np.random.default_rng(3)
holes = rng_m.choice(len(df), size=30, replace=False)
dfm = df[["order_id", "channel", "amount", "satisfaction"]].copy()
dfm["satisfaction"] = dfm["satisfaction"].astype(float)      # float, because a NumPy integer cannot hold NaN
dfm.loc[holes, "satisfaction"] = np.nan
print(dfm["satisfaction"].isna().sum(), "missing ratings out of", len(dfm))
print(dfm["satisfaction"].isna().groupby(dfm["channel"]).sum())
```
<!--output-->
```text
30 missing ratings out of 400
channel
Shop        7
Social     10
Website    13
Name: satisfaction, dtype: int64
```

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

```python hide
dropped = dfm.dropna(subset=["satisfaction"])                            # 1. drop the incomplete rows
filled_median = dfm["satisfaction"].fillna(dfm["satisfaction"].median()) # 2. replace with a "reasonable" value
filled_channel = dfm["satisfaction"].fillna(                             # 3. replace with the group median
    dfm.groupby("channel")["satisfaction"].transform("median"))

print("rows after dropna:", len(dropped))
print("exact mean (complete data)      :", round(df["satisfaction"].mean(), 3))
print("mean with holes (ignored)       :", round(dfm["satisfaction"].mean(), 3))
print("mean after filling (median)     :", round(filled_median.mean(), 3))
print("mean after filling (by channel) :", round(filled_channel.mean(), 3))
```
<!--output-->
```text
rows after dropna: 370
exact mean (complete data)      : 3.965
mean with holes (ignored)       : 3.984
mean after filling (median)     : 3.985
mean after filling (by channel) : 4.003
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

```python hide
print(df["date"].min(), "->", df["date"].max())
print("period covered:", df["date"].max() - df["date"].min())
```
<!--output-->
```text
2026-01-05 00:00:00 -> 2026-05-24 00:00:00
period covered: 139 days 00:00:00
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

```python hide
print("number of distinct weeks:", df["week"].nunique())
```
<!--output-->
```text
number of distinct weeks: 20
```

> 🧪 **Let us check with an example.** January 5, 2026 is a Monday: the week of January 5 to 11 is therefore identified by **January 5**. An order placed on Thursday, January 8 must have January 5 as its week; an order placed on Monday, January 12, the 12th. The program confirms it: Monday the 5th, Thursday the 8th and Sunday the 11th all fall in the week of the 5th; Monday the 12th opens the week of the 12th.

```python hide
test = pd.Series(pd.to_datetime(["2026-01-05", "2026-01-08", "2026-01-11", "2026-01-12"]))
print(pd.DataFrame({"date": test, "day": test.dt.day_name(), "week": test.dt.to_period("W").dt.start_time}))
```
<!--output-->
```text
        date       day       week
0 2026-01-05    Monday 2026-01-05
1 2026-01-08  Thursday 2026-01-05
2 2026-01-11    Sunday 2026-01-05
3 2026-01-12    Monday 2026-01-12
```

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
