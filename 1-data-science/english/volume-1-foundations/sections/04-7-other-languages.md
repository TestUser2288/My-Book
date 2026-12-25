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

```sas noexec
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

```matlab noexec
% MATLAB — not run in this book
T = readtable("data/orders.csv");

G = groupsummary(T, "channel", ["mean" "std"], "amount");
disp(G)
```

`groupsummary` groups the rows by `channel` and computes the mean and standard deviation of `amount`. The result is a new table with the columns `mean_amount` and `std_amount`.

### 4.7.4 Julia: the promise of "fast as C, simple as Python"

> 💡 **Intuition.** **Julia** (free, created in 2012) aims for a compromise: a readable syntax close to Python's and MATLAB's, but code **compiled on the fly** that is almost as fast as a C program. It is appreciated for scientific computing, heavy simulations and optimization. Its data science ecosystem is younger than Python's; one peculiarity is the wait the first time you run something (the compilation).

```julia noexec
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
