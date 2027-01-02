# How to use this workbook

> "You understand by reading, you remember by calculating."

This workbook is the **companion to the book** of Volume I (*Foundations*). The book explains the ideas; the workbook puts them to work. It contains, chapter by chapter, **guided applications**, **exercises**, and their **solutions**, then the **volume project** (a first analysis, from the raw file to the summary table) and the self-assessment.

## How to work with it

1. **Read the section of the book first.** Every section that continues here ends with a line like this one:
   > 📒 **Practice.** Workbook, chapter 1: application 1.1, exercises 1.1 to 1.4.
2. **Try before you look at the solution.** The questions are grouped in the *Exercises* part, the solutions in the *Solutions* part of the same chapter: you can search without seeing the answer.
3. **Calculate by hand first.** Almost every idea in this volume can be checked on four or five rows of a table: do it with a pencil before writing any code. Code confirms; it does not replace understanding.
4. **Do the applications in order.** Each one tells the story of a small study of the shop: a question from the owner, some steps, some code, then a reading of the results.
5. **Check by a second route.** Whenever possible, get the same number with another tool (spreadsheet, SQL, Python, R). It is the best error detector there is.
6. **Say what the number does not say.** A result with no period, no source, and no limits is not a result.

## Numbering and levels

Each chapter of the workbook matches the chapter of the book with the same number.

| Item | Numbering | Example |
|---|---|---|
| Application | `Application N.k` | Application 2.1: first application of chapter 2 |
| Exercise | `Exercise N.k` | Exercise 2.3: third exercise of chapter 2 |
| Solution | `Solution N.k` | Solution 2.3: solution to exercise 2.3 |

Stars show how difficult an exercise is:

| Level | Meaning |
|---|---|
| ⭐ | direct application of an idea or a technique seen in the section |
| ⭐⭐ | asks you to combine two ideas, or to reason a little |
| ⭐⭐⭐ | calls for some thought, a choice of method, or a small experiment |

An exercise names the section of the book it practices, for example "(section 1.2)".

## Data and environment

The data are those of the book, in the `data/` folder. They are all **simulated**, with fixed seeds (script `build/shop_data_a1.py`): your results will be identical to the book's. The full catalog, with the columns of each file, is in the section "The Volume's Map, Data, and Environment" of the book; here are the essentials.

| File | Contents | Chapters |
|------------------|------------------------------|----------|
| `customers.csv`, `products.csv` | 6,000 customers; 120 products in six categories | all |
| `orders.csv`, `order_lines.csv`, `returns.csv` | 2023-2025 orders, their lines, the returns | all |
| `daily_activity.csv` | one day per row: orders, revenue, weather, promotion, advertising | 1, 3, 4 |
| `satisfaction_survey.csv` | satisfaction survey (958 responses) | 5, project |
| `sales_2025.xlsx` | Excel workbook for 2025 (sheets `Lines`, `Products`, `Customers`) | 2 |
| `register_export_raw.csv` | messy cash register export (one week) | 2, 4, project |
| `shop.db` | SQLite database with the first six tables | 2, 3, project |

> ⚠️ **The numbers are fictional.** The shop, its customers, and its sales are invented. Do not draw any conclusion about the real world from these data: they are there to teach a method.

Each chapter of the workbook is **self-contained**: it starts with its imports and reloads its data. The applications are sized to run in **a few seconds to a few tens of seconds** on an ordinary computer, without a network connection.

## Running the code

Work from the volume's folder (the one that contains `data/`), because the paths are relative (`data/orders.csv`). You can work in a Jupyter notebook, in an editor with the `python` command, in RStudio for R, or in a database tool for SQL.

> ⚠️ **Paths.** If Python answers `FileNotFoundError`, you are almost always in the wrong folder: check with `import os; print(os.getcwd())`.

> ⚠️ **Seeds.** The workbook's simulations set their seed (`np.random.default_rng(42)`, for example). If you change it, your numbers will change a little: it is an excellent way to **see the uncertainty** of an estimate, but then do not compare your results with the solution's down to the last decimal.

> ⚠️ **Excel.** The chapter 2 exercises are done in your spreadsheet. If you do not have Excel, LibreOffice Calc (free) reads the same `sales_2025.xlsx` file and accepts almost all the formulas in the book; when a menu or a function differs, the documentation of your version is the authority.

## Checking your installation

Four short blocks check that the libraries are installed and that the data load, in Python, in SQL, then in R. The version numbers may differ from ours, as long as everything runs.

**1. The Python libraries.**

```python
import sys
from importlib import import_module
from importlib.metadata import version
print("python", sys.version.split()[0])
for p in ["numpy", "pandas", "scipy", "statsmodels", "matplotlib", "openpyxl", "polars", "duckdb"]:
    import_module(p)                              # fails if the library is missing
    print(f"{p:12s}", version(p))
```
<!--output-->
```text
python 3.13.3
numpy        2.5.3
pandas       3.0.6
scipy        1.18.1
statsmodels  0.15.0
matplotlib   3.11.2
openpyxl     3.1.5
polars       2.0.0
duckdb       1.5.6
```

**2. The data and the database.** We load the orders, open the SQLite database, and compare the two counts.

```python
import sqlite3
import pandas as pd

orders = pd.read_csv("data/orders.csv")
con = sqlite3.connect("data/shop.db")
print("CSV file:", len(orders), "orders,", orders["customer_id"].nunique(), "distinct customers")
```
<!--output-->
```text
CSV file: 36395 orders, 4806 distinct customers
```

**3. A SQL query** on the same connection `con`:

```sql
SELECT channel, COUNT(*) AS orders
FROM orders
GROUP BY channel
ORDER BY COUNT(*) DESC;
```
<!--output-->
```text
channel  orders
   Shop   16975
Website   15463
 Social    3957
```

**4. The same calculation in R**, to check that R and the tidyverse are there:

```r
suppressPackageStartupMessages({library(readr); library(dplyr)})
orders <- read_csv("data/orders.csv", show_col_types = FALSE)
print(count(orders, channel, sort = TRUE))
```
<!--output-->
```text
# A tibble: 3 × 2
  channel     n
  <chr>   <int>
1 Shop    16975
2 Website 15463
3 Social   3957
```

You should see a version for each library, **36,395 orders** for **4,806 distinct customers** (out of the 6,000 signed up: not all of them have ordered), and **the same table** by channel in SQL and in R: the shop first with 16,975 orders, then the website with 15,463 and social media with 3,957. If the three counts agree, your installation is ready.

## Starting mini-diagnostic

Eight questions to check that the basics are in place. Answer in writing, then compare with the solutions below; each solution names the chapter to read if you hesitate. There is no grade: the goal is to know **where to go back to** before you start.

1. An item priced at \$40 is on sale at 20% off. A loyalty card then gives 10% off **the already reduced price**. What is the final price, and what is the total discount as a percentage of the starting price?
2. Five days of orders: 12, 15, 23, 11, and 19. Calculate the mean and the median. The sixth day, a promotion day, has 60 orders: what do the mean and the median become?
3. The shop received 100 orders with an average order value of \$80 and 300 orders with an average order value of \$120. What is the average order value overall?
4. In `orders.csv`, how many orders from the `Website` channel placed in **2025** carry a promo code? What share of the website's 2025 orders is that?
5. Three tables. **Products**: P1 "Candle" (Décor, \$10), P2 "Throw" (Home, \$30), P3 "Notebook" (Stationery, \$5). **Lines**: (L1, P1, quantity 2), (L2, P2, 1), (L3, P1, 1), (L4, P3, 3). What is the revenue of each category? Which operation did you need?
6. The table below gives the 2025 orders by channel and delivery mode. What share of the website's orders is delivered to the home?

```text
delivery_mode  Home delivery  Pickup point  Store pickup  Total
channel                                                        
Shop                       0             0          5442   5442
Social                   776           551            99   1426
Website                 3374          2272           432   6078
Total                   4150          2823          5973  12946
```

7. The shop's revenue is \$1,138,932 in 2023 and \$1,324,764 in 2025. What is the growth over the two years? What is the **average annual** growth rate?
8. The satisfaction survey was sent to 3,875 customers; 958 responses came back, and 55% of the respondents give a rating of 4 or 5. The owner concludes: "55% of our customers are satisfied." Is this conclusion justified?

## Solutions to the mini-diagnostic

**1.** The 20% discount brings the price down to $40\times0.80=32$ dollars. The 10% applies to those 32 dollars: $32\times0.90=28.80$ dollars. The total discount is $(40-28.80)/40=28\%$, and **not 30%**: the percentages of successive discounts do not add up, they **multiply** ($0.80\times0.90=0.72$). To reread: section 1.5 (percentages).

**2.** Mean: $(12+15+23+11+19)/5=80/5=16$; median: sort the values (11, 12, 15, 19, 23), the middle one is **15**. With 60 orders on the sixth day: the mean becomes $140/6\approx23.3$, the median (11, 12, 15, 19, 23, 60: mean of the two middle values) $(15+19)/2=17$. The mean jumped by 46%, the median by 13%: the **median resists extreme values**. To reread: section 1.1.

**3.** Do not calculate $(80+120)/2=100$: the two groups do not have the same weight. The **weighted average** gives $(100\times80+300\times120)/400=44{,}000/400=110$ dollars. To reread: section 1.5 (weighted averages).

**4.** Filter on the year, the channel, and the presence of a promo code. The empty values of `promo_code` mean "no promotion":

```python
web25 = o25[o25["channel"] == "Website"]
with_code = web25["promo_code"].notna().sum()
print(with_code, "out of", len(web25), "or", round(100 * with_code / len(web25), 1), "%")
```
<!--output-->
```text
960 out of 6078 or 15.8 %
```

**960 orders out of 6,078, or 15.8%**. In SQL, the same calculation would be:

```sql
SELECT COUNT(promo_code) FROM orders
WHERE channel = 'Website' AND order_date >= '2025-01-01';
```

Counting a column ignores the empty values. To reread: sections 3.1 and 4.3.

**5.** You have to **join** the lines to the products (on `product_id`), calculate the amount of each line (quantity × price), then **aggregate** by category: L1 and L3 give $2\times10+1\times10=30$ dollars for Décor; L2 gives $1\times30=30$ dollars for Home; L4 gives $3\times5=15$ dollars for Stationery. The key operation is the **join** (without it, you do not know the category of the lines). To reread: section 3.2.

**6.** There are 6,078 website orders in 2025 (the `Total` column). The table above gives the number of orders delivered to the home; the share is that cell divided by the total of the `Website` row:

```python
t = pd.crosstab(o25["channel"], o25["delivery_mode"])
print((t.loc["Website"] / t.loc["Website"].sum()).round(3).to_dict())
```
<!--output-->
```text
{'Home delivery': 0.555, 'Pickup point': 0.374, 'Store pickup': 0.071}
```

The share of website orders delivered to the home is about **55.5%**, against 37.4% for pickup points and 7.1% for store pickup. Note that you have to divide by the total of the **row** (the channel), not by the grand total; those are two different proportions. To reread: sections 2.2 (pivot tables) and 1.1.


**7.** Growth over two years is $1{,}324{,}764/1{,}138{,}932-1\approx16.3\%$. The average annual rate is **not** half of 16.3%: each year applies to the result of the year before. We look for $g$ such that $(1+g)^2=1.163$, that is, $g=\sqrt{1.163}-1\approx7.85\%$ a year (half, 8.2%, would overestimate it). To reread: section 1.5 (growth rates).

```python
rev23, rev25 = 1_138_932, 1_324_764
print(round(100 * (rev25 / rev23 - 1), 1), "% in two years |", round(100 * ((rev25 / rev23) ** 0.5 - 1), 2), "% a year")
```
<!--output-->
```text
16.3 % in two years | 7.85 % a year
```

**8.** **No, not without precautions.** There are two reasons. First, only a quarter of the invited customers responded (958 responses for 3,875 invitations, and in fact 931, or **24.0%**, once you remove the duplicates that chapter 5 teaches you to spot): we know nothing about the other three-quarters. Second, those who respond **do not look like** those who do not; for example, customers with a loyalty card are overrepresented (35.6% of those invited, 40.1% of the identified respondents):

```python
survey = load("satisfaction_survey")
customers = load("customers")
inv = o25.drop_duplicates("customer_id", keep="last").merge(customers[["customer_id", "loyalty_card"]], on="customer_id")
rep = survey.merge(customers[["customer_id", "loyalty_card"]], on="customer_id")
print("cards among those invited:", round(100 * inv["loyalty_card"].mean(), 1), "% | among identified respondents:", round(100 * rep["loyalty_card"].mean(), 1), "%")
print("responses:", len(survey), "| invitations:", len(inv), "| ratings 4 or 5:", round(100 * (survey["overall_satisfaction"] >= 4).mean(), 1), "%")
```
<!--output-->
```text
cards among those invited: 35.6 % | among identified respondents: 40.1 %
responses: 958 | invitations: 3875 | ratings 4 or 5: 55.2 %
```

The 55% describes **the respondents**, not the whole customer base; the most you can say is "among the customers who responded, 55% gave a 4 or a 5", and then look for a way to correct the response bias. To reread: sections 1.3 (sampling), 5.3 and 5.4 (surveys and bias).

> ✅ **Key takeaways.** If you got questions 1 to 3 right, the basic calculations (percentages, averages) are in place. Questions 4 to 6 test how you read and handle tables (filter, join, cross-tabulate): chapters 2 to 4 take care of that. Questions 7 and 8 test your **reasoning** (growth, bias): chapter 1 and chapter 5 go deeper into them.


---

# Chapter 1: Statistics Essentials — exercises and applications

> 🧭 **This workbook chapter** goes with chapter 1 of the book. It contains **eight guided applications** (small studies that you redo on the shop's data) and **fourteen exercises** of increasing difficulty (⭐ calculation by hand, ⭐⭐ calculation and interpretation, ⭐⭐⭐ thinking about method), all with **solutions**. The applications are done at the computer, step by step; the exercises are done **on paper** first. Each exercise points to the section of the book that provides the tools.

A single cell loads the libraries and the data. All the applications rely on it: if you work in a notebook, run it once, before anything else.

```python
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
from scipy import stats
import tools_ch01 as T

d = T.load()                         # orders (with their value), lines, customers, returns, days
orders, lines, days, customers = d.orders, d.lines, d.days, d.customers
order_value = orders["order_value"]
print(len(orders), "orders;", len(lines), "lines;", len(days), "days;", len(customers), "customers")
```
<!--output-->
```text
36395 orders; 83905 lines; 1096 days; 6000 customers
```


## Applications

### Application 1.1 — Summarizing order values (section 1.1)

**Goal.** Describe the shop's order values **by channel**, spot the unusual values, and redo by machine the book's hand calculation on nine orders.

**Step 1: a table of summaries.** For each channel, we compute the count, the mean, the median, and the standard deviation.

```python
r = orders.groupby("channel")["order_value"].agg(["count", "mean", "median", "std"]).round(2)
r["cv"] = (r["std"] / r["mean"]).round(2)
print(r)
```
<!--output-->
```text
         count    mean  median    std    cv
channel                                    
Shop     16975  100.90   79.80  80.87  0.80
Social    3957  100.52   79.70  81.48  0.81
Website  15463   99.77   79.76  80.39  0.81
```

**Step 2: the unusual values.** We apply Tukey's rule (1.5 interquartile ranges) to each channel, then look at the five largest orders.

```python
def upper_bound(x):
    q1, q3 = x.quantile([0.25, 0.75])
    return q3 + 1.5 * (q3 - q1)
upper = orders.groupby("channel")["order_value"].apply(upper_bound).round(1)
n_out = orders.assign(h=orders["channel"].map(upper)).query("order_value > h").groupby("channel").size()
print(pd.DataFrame({"upper bound": upper, "values beyond": n_out}))
nl = lines.groupby("order_id").size()
print(orders.nlargest(5, "order_value")[["order_id", "channel", "order_value"]].assign(lines=lambda t: t["order_id"].map(nl)).to_string(index=False))
```
<!--output-->
```text
         upper bound  values beyond
channel                            
Shop           276.9            635
Social         277.0            147
Website        270.7            610
 order_id channel  order_value  lines
    27558  Social       987.90      5
    24157    Shop       787.05      5
    33982    Shop       783.96      6
    30123  Social       772.53      6
    31685    Shop       752.96      6
```

**Step 3: concentration of revenue.** What share of revenue do the largest 10% of orders make up?

```python
ranked = order_value.sort_values(ascending=False).values
share = ranked[: int(0.1 * len(ranked))].sum() / ranked.sum()
print("share of the largest 10% of orders:", round(100 * share, 1), "%")
```
<!--output-->
```text
share of the largest 10% of orders: 27.9 %
```

**Step 4: the hand calculation, checked.** Take the nine orders of April 15, 2025 in the physical shop and find the book's results again (mean 102.78; median 66.75; standard deviation 85.83).

```python
x9 = orders[(orders["order_date"] == "2025-04-15") & (orders["channel"] == "Shop")]["order_value"].head(9).round(2)
print(sorted(x9), "| mean", round(x9.mean(), 2), "| median", x9.median(), "| standard deviation", round(x9.std(), 2))
```
<!--output-->
```text
[9.69, 22.56, 48.74, 50.27, 66.75, 128.25, 132.37, 207.56, 258.83] | mean 102.78 | median 66.75 | standard deviation 85.83
```


**Reading the result.** The three channels look very much alike (same mean, same median, same spread, a coefficient of variation close to 0.80): the channel does not set order values apart. In total, 1,392 orders exceed the Tukey bound of their channel; the five largest have at least 5 lines each, which suggests **legitimate** large orders rather than errors. The largest 10% of orders weigh 28% of revenue.

**Your turn.** Redo step 2 with the rule of 3 standard deviations around the mean instead of 1.5 IQR: how many orders are flagged, and why is the rule less suitable here? *Hint: the mean and the standard deviation are themselves pulled by the large orders; Tukey's rule relies on the quartiles, which are not.*

### Application 1.2 — Averages that mislead (section 1.1.4)

**Goal.** See that the average of averages differs from the overall average, and build a Simpson's paradox.

**Step 1: return rate, simple average or overall rate?** Compute the return rate by channel, then by category, and compare the simple average of the rates with the overall rate.

```python
res = {}
for key in ("channel", "category"):
    g = lines.groupby(key)["returned"].agg(["sum", "count"])
    g["rate_%"] = (100 * g["sum"] / g["count"]).round(2)
    res[key] = g["rate_%"].mean()
    print(g["rate_%"].to_dict(), "| simple average:", round(g["rate_%"].mean(), 2), "| overall:", round(100 * lines["returned"].mean(), 2))
```
<!--output-->
```text
{'Shop': 3.08, 'Social': 6.67, 'Website': 8.98} | simple average: 6.24 | overall: 5.96
{'Bath': 6.08, 'Cookware': 6.15, 'Décor': 6.04, 'Garden': 6.16, 'Home': 5.86, 'Stationery': 5.43} | simple average: 5.95 | overall: 5.96
```

**Step 2: average of the monthly average order values.** Take the average of the 36 monthly average order values, then compare it with the overall average order value.

```python
monthly = orders.groupby(["year", "month"])["order_value"].agg(["mean", "size"])
print("average of the monthly averages:", round(monthly["mean"].mean(), 2), "| weighted average:", round((monthly["mean"] * monthly["size"]).sum() / monthly["size"].sum(), 2), "| overall:", round(order_value.mean(), 2))
```
<!--output-->
```text
average of the monthly averages: 100.99 | weighted average: 100.38 | overall: 100.38
```

**Step 3: building a Simpson's paradox.** Rather than hunting for a reversal in the shop's file, we build one: two offers P and Q, two groups of customers, emails sent in different proportions.

```python
em = pd.DataFrame({"offer": ["P", "P", "Q", "Q"], "group": ["easy", "hard"] * 2, "sent": [300, 100, 100, 300], "purchases": [180, 20, 65, 75]})
em["rate"] = em["purchases"] / em["sent"]
print(em)
tot = em.groupby("offer")[["sent", "purchases"]].sum(); tot["rate"] = tot["purchases"] / tot["sent"]
print(tot)
```
<!--output-->
```text
  offer group  sent  purchases  rate
0     P  easy   300        180  0.60
1     P  hard   100         20  0.20
2     Q  easy   100         65  0.65
3     Q  hard   300         75  0.25
       sent  purchases  rate
offer                       
P       400        200  0.50
Q       400        140  0.35
```


**Reading the result.** For returns by category, the simple average (5.95%) and the overall rate (5.96%) are nearly equal because the categories have similar rates and fairly similar weights; by channel, they differ (6.24% against 5.96%), because the channels have very unequal weights and very different rates. The simple average of the monthly values is slightly off from the weighted average, which gives back exactly the overall average order value. Finally, offer Q converts better in **both** groups (65% against 60%, 25% against 20%) but worse **overall** (35% against 50%), because it was sent mostly to the hard group.

**Your turn.** Choose other counts so that a reversal appears with **three** groups. *Hint: a reversal requires that the split of the emails between groups differ strongly from one offer to the other, and that the groups have very different base rates.*

### Application 1.3 — Excel versus pandas (section 1.1.5)

**Goal.** Have the same summaries computed by an Excel workbook (recalculated by LibreOffice Calc) and by pandas, and understand the differences in convention.

**Step 1: writing a workbook with formulas.** We put the order values of 2025 in it, with one formula per statistic (the file always stores the English function names; an Excel set to another language displays them translated).

```python
import tempfile, os
X = T.X
v25 = orders[orders["year"] == 2025]["order_value"].round(2)
n = len(v25)
formulas = {"mean": f"=AVERAGE(A2:A{n+1})", "median": f"=MEDIAN(A2:A{n+1})", "Q1": f"=QUARTILE.INC(A2:A{n+1},1)",
            "Q3": f"=QUARTILE.INC(A2:A{n+1},3)", "std deviation": f"=STDEV.S(A2:A{n+1})", "skewness": f"=SKEW(A2:A{n+1})", "kurtosis": f"=KURT(A2:A{n+1})"}
folder = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"))
rows_xl = [["order value", None, "statistic", "formula"]] + [[float(v)] for v in v25]
for i, (k, f) in enumerate(formulas.items()):
    rows_xl[i + 1] += [None, k, f]
path = X.workbook(os.path.join(folder, "orders2025.xlsx"), {"Sheet1": rows_xl})
```

**Step 2: recalculating and comparing.** LibreOffice opens the workbook, recalculates all the formulas, and we read the results.

```python
val = X.values(X.recalculate(path, folder))
excel = {k: val[i + 1][3] for i, k in enumerate(formulas)}
pandas_ = {"mean": v25.mean(), "median": v25.median(), "Q1": v25.quantile(.25), "Q3": v25.quantile(.75),
           "std deviation": v25.std(), "skewness": v25.skew(), "kurtosis": v25.kurt()}
cmp_ = pd.DataFrame({"Excel (LibreOffice)": excel, "pandas": pandas_})
cmp_["gap"] = (cmp_["Excel (LibreOffice)"] - cmp_["pandas"]).abs()
print(cmp_.round(4))
```
<!--output-->
```text
               Excel (LibreOffice)    pandas  gap
mean                      102.3300  102.3300  0.0
median                     81.6150   81.6150  0.0
Q1                         44.0900   44.0900  0.0
Q3                        137.7200  137.7200  0.0
std deviation              82.3264   82.3264  0.0
skewness                    1.9478    1.9478  0.0
kurtosis                    7.0136    7.0136  0.0
```

**Step 3: the conventions that differ.** `QUARTILE.EXC` and `STDEV.P` do not give the same values as `QUARTILE.INC` and `STDEV.S`. Let us see it on our nine orders.

```python
x9 = np.array([9.69, 207.56, 132.37, 258.83, 66.75, 22.56, 50.27, 48.74, 128.25])
f9 = [["=QUARTILE.INC(A1:A9,1)", "=QUARTILE.EXC(A1:A9,1)", "=STDEV.S(A1:A9)", "=STDEV.P(A1:A9)"]]
c9 = X.workbook(os.path.join(folder, "nine.xlsx"), {"F": [[float(v)] + (f9[0] if i == 0 else []) for i, v in enumerate(x9)]})
v9 = X.values(X.recalculate(c9, folder))[0][1:5]
print(dict(zip(["Q1 inclusive", "Q1 exclusive", "std dev. n-1", "std dev. n"], [round(float(v), 2) for v in v9])))
import shutil; shutil.rmtree(folder, ignore_errors=True)
```
<!--output-->
```text
{'Q1 inclusive': 48.74, 'Q1 exclusive': 35.65, 'std dev. n-1': 85.83, 'std dev. n': 80.92}
```


**Reading the result.** The two tools agree to better than $10^{-6}$ (largest gap 2.8e-13) for the seven statistics: the formulas of Excel and those of pandas are the **same**. The gaps come from the **conventions**: on nine values, the "exclusive" first quartile (35.65) differs from the "inclusive" one (48.74), and the standard deviation with $n$ (80.92) is smaller than the one with $n-1$ (85.83).

**Your turn.** Add a `TRIMMEAN` formula at 10% and compare it with `scipy.stats.trim_mean(v25, 0.05)`. *Hint: `TRIMMEAN(…, 0.1)` removes 10% **in total**, hence 5% on each side.*

### Application 1.4 — Which distribution for what? (section 1.2)

**Goal.** Confront three distributions with the data: binomial (returns), Poisson (orders per hour), log-normal (order values).

**Step 1: binomial, the returns of the `Shop` channel.** Out of 30 lines sold in the physical shop, how many returns? Compare the binomial distribution with 20,000 draws.

```python
from scipy.stats import binom
p_s = lines[lines["channel"] == "Shop"]["returned"].mean()
rng = np.random.default_rng(11)
shop = lines[lines["channel"] == "Shop"]["returned"].values
draws = np.array([rng.choice(shop, 30, replace=False).sum() for _ in range(20000)])
print("p:", round(p_s, 4), "| theoretical P(≥ 3):", round(binom.sf(2, 30, p_s), 4), "| observed:", round((draws >= 3).mean(), 4))
```
<!--output-->
```text
p: 0.0308 | theoretical P(≥ 3): 0.0638 | observed: 0.0633
```

**Step 2: Poisson, the orders of the `Shop` channel per hour.** We count the orders of the physical shop by hour of arrival, on the Saturdays of December 2025, and compare the variance with the mean.

```python
h = orders[(orders["channel"] == "Shop") & (orders["order_date"].dt.dayofweek == 5) & (orders["order_date"].dt.month == 12) & (orders["year"] == 2025)].copy()
h["hour"] = h["order_time"].str[:2].astype(int)
cnt = h.groupby(["order_date", "hour"]).size().unstack(fill_value=0).stack()   # one value per (Saturday, hour)
cnt = cnt[cnt.index.get_level_values(1).isin(range(11, 19))]                   # busy hours
print("mean:", round(cnt.mean(), 2), "| variance:", round(cnt.var(), 2), "| variance/mean:", round(cnt.var() / cnt.mean(), 2))
```
<!--output-->
```text
mean: 3.22 | variance: 2.95 | variance/mean: 0.92
```

**Step 3: log-normal, the order values.** We fit a log-normal distribution (mean and standard deviation of the logarithm) and compare the predicted and observed shares of orders above \$300.

```python
mu, sg = np.log(order_value).mean(), np.log(order_value).std()
predicted = 1 - stats.norm.cdf((np.log(300) - mu) / sg)
print("predicted share of orders > $300:", round(predicted * 100, 2), "% | observed:", round((order_value > 300).mean() * 100, 2), "%")
```
<!--output-->
```text
predicted share of orders > $300: 5.54 % | observed: 2.76 %
```


**Reading the result.** The binomial distribution predicts that 6.38% of batches of 30 lines have at least 3 returns; we observe 6.33%. For the hourly arrivals (32 Saturday-hour pairs), the variance/mean ratio is 0.92: close to 1, though on few data; the gap is of the order of the estimation error. Finally, the log-normal predicts 5.5% of orders above \$300 against 2.8% observed: it **overestimates by a factor of two** the share of large orders. Its upper tail is too thick, as the book's quantile-quantile plot showed (on the right, the points lie below the line).

**Your turn.** Redo step 2 on **all** the days of the year (not only the Saturdays of December): what happens to the variance/mean ratio, and why?

### Application 1.5 — Simulating sampling (section 1.3.2)

**Goal.** See the standard error, the central limit theorem, and the finite population correction at work.

**Step 1: the standard error by sample size.** For $n$ = 25, 100, 400, draw 1,000 samples of 2025 order values and compare the observed standard deviation of the means with $\sigma/\sqrt n$.

```python
pop = orders[orders["year"] == 2025]["order_value"].values
rng = np.random.default_rng(21)
rows_t = []
for n in (25, 100, 400):
    mm = [rng.choice(pop, n, replace=False).mean() for _ in range(1000)]
    rows_t.append((n, round(np.std(mm), 2), round(pop.std() / np.sqrt(n), 2)))
print(pd.DataFrame(rows_t, columns=["n", "observed standard error", "σ/√n"]))
```
<!--output-->
```text
     n  observed standard error   σ/√n
0   25                    16.39  16.46
1  100                     7.84   8.23
2  400                     4.11   4.12
```

**Step 2: the shape of the distribution of means.** Measure the skewness of the means of $n$ orders for $n$ = 2, 10, 50, 250.

```python
for n in (2, 10, 50, 250):
    mm = np.array([rng.choice(pop, n, replace=False).mean() for _ in range(2000)])
    print(n, "skewness of the means:", round(stats.skew(mm), 2))
```
<!--output-->
```text
2 skewness of the means: 1.38
10 skewness of the means: 0.65
50 skewness of the means: 0.36
250 skewness of the means: 0.12
```

**Step 3: finite population.** With $n$ = 5,000 out of a population of 12,946, compare the observed standard error with $\sigma/\sqrt n$ and with the corrected formula.

```python
N, n = len(pop), 5000
mm = [rng.choice(pop, n, replace=False).mean() for _ in range(500)]
print("observed:", round(np.std(mm), 2), "| σ/√n:", round(pop.std() / np.sqrt(n), 2), "| corrected:", round(pop.std() / np.sqrt(n) * np.sqrt((N - n) / (N - 1)), 2))
```
<!--output-->
```text
observed: 0.88 | σ/√n: 1.16 | corrected: 0.91
```

**Step 4: the mean versus the median.** What is the standard error of the median of a sample of 100 orders, compared with that of the mean?

```python
med = [np.median(rng.choice(pop, 100, replace=False)) for _ in range(1000)]
avg = [rng.choice(pop, 100, replace=False).mean() for _ in range(1000)]
print("standard error of the median:", round(np.std(med), 2), "| of the mean:", round(np.std(avg), 2))
```
<!--output-->
```text
standard error of the median: 8.1 | of the mean: 8.0
```


**Reading the result.** The observed standard error stays close to $\sigma/\sqrt n$ for the three sizes (step 1). The skewness of the means fades as $n$ grows: the central limit theorem is at work (step 2). When the sample is a large fraction of the population, the observed error (0.88) is closer to the corrected formula (0.91) than to $\sigma/\sqrt n$ (1.16). Finally, the median is barely **less precise** than the mean on these data (8.10 against 8.00): robustness to extreme values costs very little here. (The two do not estimate the same center, though: \$81.6 for the median, \$102.3 for the mean.)

**Your turn.** Repeat step 1 with the population of **customers** (yearly spend per customer) instead of orders. *Hint: the distribution is even more skewed; you need more observations for the mean to be close to normal.*

### Application 1.6 — Confidence intervals and bias (sections 1.3.3 to 1.3.6)

**Goal.** Measure the actual coverage of confidence intervals, compare two intervals for a proportion, work out the size of a survey, then correct a selection bias.

**Step 1: coverage, $t$ versus 1.96, on 30 observations.** We build 2,000 intervals at 95% from samples of 30 orders, with Student's coefficient and then with 1.96.

```python
pop = orders[orders["year"] == 2025]["order_value"].values
mu = pop.mean()
rng = np.random.default_rng(31)
cov_t = cov_z = 0
for _ in range(2000):
    e = rng.choice(pop, 30, replace=False); m, se = e.mean(), e.std(ddof=1) / np.sqrt(30)
    cov_t += abs(m - mu) <= stats.t.ppf(0.975, 29) * se
    cov_z += abs(m - mu) <= 1.96 * se
print("coverage with t:", cov_t / 2000, "| with 1.96:", cov_z / 2000)
```
<!--output-->
```text
coverage with t: 0.925 | with 1.96: 0.915
```

**Step 2: Wald versus Wilson for a small rate.** The return rate of the `Shop` channel is about 3%. With samples of 50 lines, what is the coverage of the two intervals?

```python
shop = lines[lines["channel"] == "Shop"]["returned"].values
p_v = shop.mean(); cw = cwi = 0
for _ in range(2000):
    k = rng.choice(shop, 50, replace=False).sum()
    w, wi = T.proportion_ci(k, 50), T.proportion_ci(k, 50, method="wilson")
    cw += w[0] <= p_v <= w[1]; cwi += wi[0] <= p_v <= wi[1]
print("coverage of Wald:", cw / 2000, "| of Wilson:", cwi / 2000)
```
<!--output-->
```text
coverage of Wald: 0.785 | of Wilson: 0.931
```

**Step 3: sizing a survey.** How many website lines do we need to know the return rate to within ±1 percentage point? And ±0.5 point?

```python
p_w = lines[lines["channel"] == "Website"]["returned"].mean()
for e in (0.01, 0.005):
    print("margin ±", e * 100, "points:", int(np.ceil(1.96 ** 2 * p_w * (1 - p_w) / e ** 2)), "lines")
```
<!--output-->
```text
margin ± 1.0 points: 3141 lines
margin ± 0.5 points: 12563 lines
```

**Step 4: correcting a selection bias.** We draw 300 orders (the "met at the checkout" method) and count the orders of their customer; we then correct by weighting each observation by the **inverse** of the probability of having drawn it, which is proportional to the customer's number of orders.

```python
cnt = orders.groupby("customer_id").size()                  # orders per customer (customers who ordered)
smp = rng.choice(orders["customer_id"].values, 300)         # we come across orders
raw = cnt.loc[smp].mean()
corrected = len(smp) / (1 / cnt.loc[smp]).sum()             # average weighted by 1/n_i: harmonic mean
print("raw:", round(raw, 2), "| corrected:", round(corrected, 2), "| truth (customers who ordered):", round(cnt.mean(), 2))
```
<!--output-->
```text
raw: 16.33 | corrected: 7.61 | truth (customers who ordered): 7.57
```


**Reading the result.** With 30 observations, the Student interval covers the truth 92.5% of the time, against 91.5% for 1.96: Student's coefficient corrects, a little, for the small sample (and the skewness of order values keeps it from reaching 95%). For a rate of 3% measured on 50 lines, the Wald interval covers the truth only 78.5% of the time, the Wilson interval 93.1%: Wilson is clearly better. (About one sample in five contains no return at all: Wald then gives the absurd interval [0%, 0%].) To know the website's return rate to within ±1 point, we need 3,141 lines, and 12,563 for ±0.5 point (four times as many). Finally, weighting by the inverse of the number of orders brings the estimate down to 7.6, right next to the truth for customers who ordered (7.6), whereas the raw estimate was 16.3; but it can do nothing for customers **who never ordered**: once excluded from the draw, they do not come back.

**Your turn.** Redo step 4 with 3,000 orders: does the raw bias change? *Hint: no, and that is the point of the example: a selection bias does not decrease with the size of the sample.*

### Application 1.7 — Correlation, confounding, and season (section 1.4)

**Goal.** Redo the investigation into advertising and sales: raw correlation, correlation within the same month, adjusted effect, comparison with the built-in truth.

**Step 1: the raw correlation.** Pearson and Spearman between the day's advertising spend and the day's revenue.

```python
j = days.copy()
print("Pearson:", round(j["ad_spend"].corr(j["revenue"]), 3), "| Spearman:", round(j["ad_spend"].corr(j["revenue"], method="spearman"), 3))
```
<!--output-->
```text
Pearson: 0.415 | Spearman: 0.286
```

**Step 2: within the same month.** We subtract each month's average, then correlate the deviations.

```python
for c in ("ad_spend", "revenue"):
    j[c + "_dev"] = j[c] - j.groupby("month")[c].transform("mean")
print("correlation within the same month:", round(j["ad_spend_dev"].corr(j["revenue_dev"]), 3))
```
<!--output-->
```text
correlation within the same month: 0.049
```

**Step 3: adjusted effect.** A regression of the logarithm of the number of orders on the weekly spend, with or without holding the calendar constant.

```python
import statsmodels.formula.api as smf
j["ads7k"] = j["ad_spend"].rolling(7, min_periods=1).sum() / 1000
j["rainy"] = (j["rain_mm"] > 1).astype(int); j["t"] = np.arange(len(j)) / 365.25; j["lc"] = np.log(j["order_count"])
m0 = smf.ols("lc ~ ads7k", data=j).fit()
m1 = smf.ols("lc ~ ads7k + C(month) + C(day_of_week) + promo_active + t + rainy", data=j).fit()
for name, m in (("naive", m0), ("adjusted", m1)):
    lo, hi = m.conf_int().loc["ads7k"]
    print(name, ": +", round((np.exp(m.params["ads7k"]) - 1) * 100, 1), "% (", round((np.exp(lo) - 1) * 100, 1), "to", round((np.exp(hi) - 1) * 100, 1), ")")
print("promotion: +", round((np.exp(m1.params["promo_active"]) - 1) * 100, 1), "% | yearly trend: +", round((np.exp(m1.params["t"]) - 1) * 100, 1), "%")
```
<!--output-->
```text
naive : + 31.9 % ( 28.2 to 35.7 )
adjusted : + 0.7 % ( -3.7 to 5.4 )
promotion: + 19.2 % | yearly trend: + 6.5 %
```

**Step 4: spurious correlations.** With 50 random variables of 30 observations, how many pairs exceed 0.36 in absolute value?

```python
rng = np.random.default_rng(5)
rr = np.corrcoef(rng.normal(size=(30, 50)).T)[np.triu_indices(50, 1)]
print("pairs:", len(rr), "| |r| > 0.36:", int((abs(rr) > 0.36).sum()), "| expected under independence: about", round(0.05 * len(rr)))
```
<!--output-->
```text
pairs: 1225 | |r| > 0.36: 55 | expected under independence: about 61
```


**Reading the result.** The raw correlation (0.42) falls to 0.05 once we compare days of the **same month**. The "naive" effect of \$1,000 of weekly spend is +32% of orders, the adjusted effect +0.7% (built-in truth: +1.5%, but the interval is too wide to conclude). The effect of the promotion, on the other hand, is recovered: +19% (truth: +18%). Finally, out of 1,225 pairs of unrelated variables, 55 exceed 0.36.

**Your turn.** Estimate the effect of **rain** on the orders of the `Shop` channel alone (count the `Shop` orders per day). *Hint: the built-in truth is −8% for the `Shop` channel and +5% for the `Website`; on the total, the two effects partly cancel out.*

### Application 1.8 — Everyday math (section 1.5)

**Goal.** Compute growth rates, break down price and volume by category, measure margins, and put a number on the effect of a rounding rule.

**Step 1: growth by channel.** Yearly revenue of each channel, yearly rate, and CAGR 2023-2025.

```python
rev = lines.groupby(["channel", "year"])["amount"].sum().unstack()
tab = pd.DataFrame({"2024/2023 %": (rev[2024] / rev[2023] - 1) * 100, "2025/2024 %": (rev[2025] / rev[2024] - 1) * 100,
                    "CAGR %": ((rev[2025] / rev[2023]) ** 0.5 - 1) * 100}).round(2)
print(tab)
```
<!--output-->
```text
         2024/2023 %  2025/2024 %  CAGR %
channel                                  
Shop           -5.98         0.51   -2.79
Social          4.81        13.42    9.03
Website        18.96        22.92   20.92
```

**Step 2: price and volume by category (2025 against 2024).** For each category: growth in units, in average revenue per unit, and in revenue.

```python
g = lines[lines["year"].isin([2024, 2025])].groupby(["category", "year"]).agg(rev=("amount", "sum"), u=("quantity", "sum")).unstack()
dec = pd.DataFrame({"volume %": (g["u"][2025] / g["u"][2024] - 1) * 100,
                    "price-mix %": ((g["rev"][2025] / g["u"][2025]) / (g["rev"][2024] / g["u"][2024]) - 1) * 100,
                    "revenue %": (g["rev"][2025] / g["rev"][2024] - 1) * 100}).round(1)
print(dec)
```
<!--output-->
```text
            volume %  price-mix %  revenue %
category                                    
Bath             6.2          3.1        9.5
Cookware         4.2          3.1        7.4
Décor            7.3          2.5       10.1
Garden           9.7          4.2       14.3
Home            10.1          3.0       13.4
Stationery       6.6          3.0        9.8
```

**Step 3: margin rate by channel.** Margin rate for 2025 (revenue before tax = amount / 1.2) of each channel, computed from the totals.

```python
l25 = lines[lines["year"] == 2025].assign(revenue_bt=lambda t: t["amount"] / 1.2, cost=lambda t: t["quantity"] * t["purchase_cost"])
by = l25.groupby("channel")[["revenue_bt", "cost"]].sum()
print(((by["revenue_bt"] - by["cost"]) / by["revenue_bt"] * 100).round(2).to_dict())
```
<!--output-->
```text
{'Shop': 38.0, 'Social': 38.11, 'Website': 37.88}
```

**Step 4: the effect of a rounding rule.** The sales tax included in each line of 2025 is $\text{amount}-\text{amount}/1.2$. Compare the sum of the taxes **rounded line by line** with the tax computed on the total.

```python
l25["tax"] = l25["amount"] - l25["amount"] / 1.2
by_line = l25["tax"].round(2).sum()                     # rounded (to even) line by line
total = round(l25["tax"].sum(), 2)
print("tax rounded line by line:", round(by_line, 2), "| tax on the total:", total, "| gap:", round(by_line - total, 2), "$ over", len(l25), "lines")
```
<!--output-->
```text
tax rounded line by line: 220785.54 | tax on the total: 220793.95 | gap: -8.41 $ over 29827 lines
```


**Reading the result.** The `Website` channel grows by 20.9% a year, the `Shop` channel by −2.8% (it shrinks): the shift toward the website can be read in the CAGRs. By category, volume growth goes from 4.2% to 10.1% and the price-mix effect from 2.5% to 4.2%: the 3% catalog increase is everywhere, but the mix and the discounts modulate it. The margin rates of the channels hardly differ (37.9 to 38.1%). Finally, rounding line by line produces a gap of −\$8.41 over 29,827 lines: small in relative terms, since most of the rounding gaps cancel out, but **to be documented**.

**Your turn.** Redo step 4 rounding **by order** (sum of the amounts of each order, then the rounded tax). *Hint: three rules, three totals; none is "wrong", but you have to choose one and write it down.*

## Exercises

### Exercise 1.1 ⭐ — Mean and median by hand (section 1.1.1)

Seven order values (in \$): 12, 45, 38, 60, 22, 51, 340. Compute the mean and the median. What do they become if you remove 340? Which summary would you report to describe a "typical" order?

### Exercise 1.2 ⭐ — Standard deviation of a small sample (section 1.1.2)

Five delivery times (days): 2, 3, 3, 4, 8. Compute the mean, the variance (with $n-1$), the standard deviation, and the coefficient of variation.

### Exercise 1.3 ⭐⭐ — The 1.5 interquartile range rule (section 1.1.3)

Eleven order values (in \$): 18, 22, 25, 27, 30, 31, 35, 38, 42, 47, 190. (a) Compute $Q_1$, $Q_3$, and the IQR (inclusive method). (b) Which values does Tukey's rule flag? (c) What would you do about this value before computing the mean?

### Exercise 1.4 ⭐ — Average of averages (section 1.1.4)

A satisfaction survey had three groups of respondents: 400 customers of the physical shop (85% satisfied), 100 social media customers (60%), 500 website customers (70%). Compute the overall satisfaction rate, then the simple average of the three rates. Explain the gap.

### Exercise 1.5 ⭐⭐ — A Simpson reversal (section 1.1.4)

Two offers are sent to two groups of customers. Offer P: 300 emails to the "easy" group (180 purchases) and 100 to the "hard" group (20 purchases). Offer Q: 100 emails to the easy group (65 purchases) and 300 to the hard group (75 purchases). Compute the rates by group, then overall. Which offer is better? What advice would you give?

### Exercise 1.6 ⭐ — $z$-score and normal curve (section 1.2.3)

The age of customers has a mean of 43.3 years and a standard deviation of 13.7 years. Compute the $z$-score of a 25-year-old customer and of a 65-year-old one, then the approximate share of customers between 30 and 56 years old if age were exactly normal.

### Exercise 1.7 ⭐⭐ — Binomial and Poisson by hand (section 1.2.2)

(a) In the physical shop, the return rate is 3%. Out of a batch of 30 lines, what is the probability that none is returned? That at least two are? (b) At peak times, the physical shop receives 4 orders per hour on average. What is the probability of receiving **none** during one such hour? Of receiving 8 or more?

### Exercise 1.8 ⭐ — Standard error (section 1.3.2)

The standard deviation of order values is \$80. What is the standard error of the mean for $n=64$? For $n=256$? What sample size gives a standard error of \$2.50?

### Exercise 1.9 ⭐⭐ — Confidence interval of a proportion (section 1.3.4)

Out of 400 reviews, 120 say they are "very satisfied". Give the observed rate and the 95% Wald confidence interval. Can you claim that the true rate exceeds 25%? What does the Wilson interval say?

### Exercise 1.10 ⭐⭐ — Sample size (section 1.3.5)

(a) How many orders do you need to estimate the average order value to within ±\$4, assuming a standard deviation of \$80? (b) How many respondents to estimate a proportion close to 30% to within ±3 percentage points? (c) If the population has only 2,000 customers, by how much does this number shrink (corrected formula $n'=n/(1+(n-1)/N)$)?

### Exercise 1.11 ⭐ — Correlation by hand (section 1.4.1)

Five days: advertising spend (in hundreds of dollars) $x=1, 2, 3, 4, 5$ and number of orders $y=2, 4, 5, 4, 5$. Compute $r$ by hand (table of deviations). What can you say about $r^2$?

### Exercise 1.12 ⭐⭐⭐ — Designing an experiment (section 1.4.6)

The owner notices that customers who **open** the shop's emails buy more than those who do not, and concludes: "the emails sell". (a) Give three explanations of this correlation in which the emails **do not cause** the purchases. (b) Describe a randomized experiment that would settle the matter. (c) The baseline purchase rate is 10% and you want to detect an increase of 2 percentage points. The approximate formula is $n=2\,(1.96+0.84)^2\,\bar p(1-\bar p)/\delta^2$, with $\bar p$ close to 0.11 and $\delta=0.02$ (1.96 for the 95% confidence level, 0.84 for an 80% chance of detecting the increase if it exists). How many customers does it give **per group**?

### Exercise 1.13 ⭐ — Cascading percentages (section 1.5.1)

(a) An \$80 price increases by 25%, then drops by 20%. What is the final price, and what is the total change? (b) A price with tax is \$96 with a sales tax of 20%: what is the price before tax? (c) The website's share goes from 35% to 45% of orders: express the change in percentage points and in percent.

### Exercise 1.14 ⭐⭐ — Margin, markup, sales tax (section 1.5.4)

A product is bought for \$18 before tax. (a) You want a **margin** rate of 35%: what price before tax, what price with tax (sales tax at 20%)? (b) What is the **markup** rate then? (c) If you had mistakenly applied 35% to the purchase cost, what margin rate would you have obtained?

## Solutions

### Solution 1.1

The total is 568, so the mean is $568/7\approx81.1$ dollars. Sorted: 12, 22, 38, 45, 51, 60, 340; the median is the fourth value: **\$45**. Without 340: mean $228/6=38$ dollars, median $(38+45)/2=41.5$ dollars. The mean falls from \$81.1 to \$38, the median from \$45 to \$41.5: the median is robust. For a "typical" order, report the **median** (\$45), stating that one unusual order of \$340 pulls the mean up.

```python
v = np.array([12, 45, 38, 60, 22, 51, 340]); w = np.delete(v, 6)
print(round(v.mean(), 1), np.median(v), round(w.mean(), 1), np.median(w))
```
<!--output-->
```text
81.1 45.0 38.0 41.5
```

### Solution 1.2

Mean: $20/5=4$ days. Deviations: −2, −1, −1, 0, 4; squares: 4, 1, 1, 0, 16, which add up to 22. Variance: $22/4=5.5$; standard deviation: $\sqrt{5.5}\approx2.35$ days; coefficient of variation: $2.35/4\approx0.59$. The value 8 alone contributes 16/22 of the sum: a single late delivery weighs heavily on the spread.

```python
v = np.array([2, 3, 3, 4, 8]); print(v.mean(), v.var(ddof=1), round(v.std(ddof=1), 3), round(v.std(ddof=1) / v.mean(), 2))
```
<!--output-->
```text
4.0 5.5 2.345 0.59
```

### Solution 1.3

(a) With $n=11$, $Q_1$ is at position $1+0.25\times10=3.5$: between 25 and 27, that is **26**; $Q_3$ is at position $8.5$: between 38 and 42, that is **40**. The IQR is 14. (b) Bounds: $26-21=5$ and $40+21=61$. The value **190** exceeds 61: it is flagged; the others are inside the interval. (c) First check whether it is an error (a misplaced decimal point: 19.0?), a business customer, or a legitimate large order; **do not delete it** without a reason: report the median along with the mean, or compute the mean with and without this value.

```python
v = np.array([18, 22, 25, 27, 30, 31, 35, 38, 42, 47, 190]); q1, q3 = np.quantile(v, [.25, .75]); print(q1, q3, q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1))
```
<!--output-->
```text
26.0 40.0 5.0 61.0
```

### Solution 1.4

Satisfied customers: $0.85\times400+0.60\times100+0.70\times500=340+60+350=750$ out of 1,000, that is **75%**. Simple average: $(85+60+70)/3\approx71.7\%$. The gap (3.3 percentage points) comes from the fact that the simple average gives the group of 100 customers (the lowest rate) the same weight as the others. The right average is the one **weighted by the group sizes**.

```python
print((0.85 * 400 + 0.6 * 100 + 0.7 * 500) / 1000, np.mean([0.85, 0.6, 0.7]))
```
<!--output-->
```text
0.75 0.7166666666666667
```

### Solution 1.5

Offer P: easy group $180/300=60\%$, hard group $20/100=20\%$, overall $200/400=50\%$. Offer Q: easy group $65/100=65\%$, hard group $75/300=25\%$, overall $140/400=35\%$. Q is better **in each group** (65 > 60 and 25 > 20) but P is better **overall** (50 > 35): this is Simpson's paradox, due to the different make-up of the mailings (P mostly targeted the easy group, Q mostly the hard group). Advice: compare the offers **within the same group**, where Q comes out ahead; and to confirm it, send the two offers at random to the same population.

```python
print(180 / 300, 20 / 100, 200 / 400, 65 / 100, 75 / 300, 140 / 400)
```
<!--output-->
```text
0.6 0.2 0.5 0.65 0.25 0.35
```

### Solution 1.6

$z_{25}=(25-43.3)/13.7\approx-1.34$ and $z_{65}=(65-43.3)/13.7\approx+1.58$. Between 30 and 56 years old, $z$ goes from $-0.97$ to $+0.93$; the share is $\Phi(0.93)-\Phi(-0.97)\approx0.824-0.166=0.658$, where $\Phi(z)$ is the probability of being below $z$ (Excel's `NORM.S.DIST`). That is about **66%**, close to the 68% of the ±1 standard deviation rule, since 30 and 56 are roughly ±1 standard deviation from the mean. (The code, which does not round the $z$-scores, gives 0.657.)

```python
print(round((25 - 43.3) / 13.7, 2), round((65 - 43.3) / 13.7, 2), round(stats.norm.cdf((56 - 43.3) / 13.7) - stats.norm.cdf((30 - 43.3) / 13.7), 3))
```
<!--output-->
```text
-1.34 1.58 0.657
```

### Solution 1.7

(a) $P(K=0)=0.97^{30}\approx0.401$. $P(K\ge2)=1-P(0)-P(1)$, with $P(1)=30\times0.03\times0.97^{29}\approx0.372$: hence $1-0.401-0.372\approx\mathbf{0.227}$. (b) $P(N=0)=e^{-4}\approx\mathbf{0.0183}$; $P(N\ge8)=1-P(N\le7)\approx\mathbf{0.051}$ (this requires adding up the first eight terms; see the code).

```python
from scipy.stats import binom, poisson
print(round(binom.pmf(0, 30, 0.03), 3), round(binom.sf(1, 30, 0.03), 3), round(poisson.pmf(0, 4), 4), round(poisson.sf(7, 4), 3))
```
<!--output-->
```text
0.401 0.227 0.0183 0.051
```

### Solution 1.8

The standard error is $\sigma/\sqrt n$: $80/8=10$ dollars for $n=64$, $80/16=5$ dollars for $n=256$ (quadrupling $n$ divides it by 2). For \$2.50: $\sqrt n=80/2.5=32$, hence $n=1{,}024$.

```python
print(80 / np.sqrt(64), 80 / np.sqrt(256), (80 / 2.5) ** 2)
```
<!--output-->
```text
10.0 5.0 1024.0
```

### Solution 1.9

$\hat p=120/400=30\%$. Standard error: $\sqrt{0.3\times0.7/400}\approx0.0229$; margin: $1.96\times0.0229\approx0.045$; Wald interval: **[25.5%, 34.5%]**. It excludes 25%, though only just: we can say, at the 95% confidence level, that the rate exceeds 25%, but by a narrow margin. The Wilson interval, [25.7%, 34.7%], is shifted slightly toward 50% and leads to the same conclusion.

```python
print(np.round(T.proportion_ci(120, 400), 4), np.round(T.proportion_ci(120, 400, method="wilson"), 4))
```
<!--output-->
```text
[0.2551 0.3449] [0.2572 0.3466]
```

### Solution 1.10

(a) $n=(1.96\times80/4)^2=39.2^2\approx1{,}536.6$, that is **1,537** orders (we round up to the next whole number). (b) $n=1.96^2\times0.3\times0.7/0.03^2\approx896.4$, that is **897** respondents. (c) $n'=897/(1+896/2000)=897/1.448\approx619.5$, that is **620** respondents: the finite population reduces the required number by about 30%.

```python
print(int(np.ceil((1.96 * 80 / 4) ** 2)), int(np.ceil(1.96 ** 2 * 0.21 / 0.03 ** 2)), int(np.ceil(897 / (1 + 896 / 2000))))
```
<!--output-->
```text
1537 897 620
```

### Solution 1.11

$\bar x=3$, $\bar y=4$. Deviations of $x$: −2, −1, 0, 1, 2; deviations of $y$: −2, 0, 1, 0, 1. Products: 4, 0, 0, 0, 2, which add up to 6. $\sum(x-\bar x)^2=10$, $\sum(y-\bar y)^2=6$. So $r=6/\sqrt{10\times6}=6/7.746\approx\mathbf{0.775}$ and $r^2\approx0.6$: about 60% of the variation in orders is "shared" with that of the spend along a straight line. With **five** points, this number is very unstable.

```python
x = np.array([1, 2, 3, 4, 5]); y = np.array([2, 4, 5, 4, 5]); print(round(np.corrcoef(x, y)[0, 1], 3), round(np.corrcoef(x, y)[0, 1] ** 2, 2))
```
<!--output-->
```text
0.775 0.6
```

### Solution 1.12

(a) Three explanations: (1) customers who open the emails are already **more engaged** (they like the shop, they were already buying a lot): confounding; (2) a customer who has just bought something is more likely to **open** the follow-up emails (reverse causation); (3) opening is more frequent among customers with a loyalty card and a valid address, who buy more (confounding by profile). (b) Draw **at random** half of the customers (among those who gave their consent) to receive the email, while the other half does not, and compare the purchase rate over a period fixed in advance. Compare **all** the customers of each group, whether or not they opened the email: keeping only the openers would bring the confounding back. (c) $n=2\times2.8^2\times0.11\times0.89/0.02^2\approx\mathbf{3{,}838}$ customers per group.

```python
print(round(2 * (1.96 + 0.84) ** 2 * 0.11 * 0.89 / 0.02 ** 2))
```
<!--output-->
```text
3838
```

### Solution 1.13

(a) $80\times1.25=100$, then $100\times0.80=80$: the final price is **\$80**, and the total change is **0%** (+25% then −20% cancel out exactly: $1.25\times0.8=1$). (b) Price before tax: $96/1.2=80$ dollars. (c) In **percentage points**: +10 points. In **percent**: $(45-35)/35\approx+28.6\%$.

```python
print(80 * 1.25 * 0.8, 96 / 1.2, 45 - 35, round((45 / 35 - 1) * 100, 1))
```
<!--output-->
```text
80.0 80.0 10 28.6
```

### Solution 1.14

(a) Price before tax: $18/(1-0.35)\approx27.69$ dollars; price with tax: $27.69\times1.2\approx33.23$ dollars. (b) Gross margin: $27.69-18=9.69$ dollars; markup rate: $9.69/18\approx53.8\%$ (we find $0.35/0.65=0.538$ again). (c) With +35% on the cost, the price before tax is $18\times1.35=24.30$ dollars, the gross margin \$6.30, and the margin rate $6.30/24.30\approx25.9\%$, well below the 35% you wanted.

```python
bt = 18 / (1 - 0.35); print(round(bt, 2), round(bt * 1.2, 2), round((bt - 18) / 18 * 100, 1), round((18 * 1.35 - 18) / (18 * 1.35) * 100, 1))
```
<!--output-->
```text
27.69 33.23 53.8 25.9
```


---

# Chapter 2: Excel — exercises and applications

> 🧭 **This workbook chapter** goes with chapter 2 of the book. It contains **eight guided applications** (small studies on the owner's workbook, to be redone step by step) and **twelve exercises** of increasing difficulty (⭐ by hand, ⭐⭐ with a little code, ⭐⭐⭐ to build), all with **solutions** at the end. Reminder: Excel is not installed on the machine that produces the book; **all the formulas are computed with LibreOffice** by `T.evaluate`, then **cross-checked with pandas**. `X.show(formula)` displays a formula as you would type it in Excel. Pivot tables, Power Query, DAX, VBA, Google Sheets and Data Studio (formerly Looker Studio) cannot be run here: we recompute the expected results with pandas or SQL.

```python
import os, sys, sqlite3, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import tools_xl as X
import tools_ch02 as T

L, P, C = T.load_2025()                         # 2025 lines, catalog, customers (identical to the sheets of sales_2025.xlsx)
n = len(L) + 1                                  # last data row of the Lines sheet
R = lambda c: f"Lines!{c}2:{c}{n}"              # range of one column of the Lines sheet
print(len(L), "sales lines in 2025;", len(P), "products;", len(C), "customers")
```
<!--output-->
```text
29827 sales lines in 2025; 120 products; 6000 customers
```

## Applications

### Application 2.1 — Explore and check the workbook (introduction, section 2.4)

**Goal.** Open an unknown workbook as an analyst would: shapes, types, missing values, basic controls, cross-check with the database.

**Step 1: what the file contains.** We read the three sheets with pandas and look at the types.

```python
x = pd.read_excel("data/sales_2025.xlsx", sheet_name=None)
print({k: v.shape for k, v in x.items()})
print(dict(x["Lines"].dtypes.astype(str)))
print("missing values:", x["Lines"].isna().sum()[lambda s: s > 0].to_dict())
```
<!--output-->
```text
{'Lines': (29827, 13), 'Products': (120, 6), 'Customers': (6000, 5)}
{'line_id': 'int64', 'order_id': 'int64', 'order_date': 'datetime64[us]', 'customer_id': 'int64', 'channel': 'str', 'promo_code': 'str', 'product_id': 'int64', 'product_name': 'str', 'category': 'str', 'quantity': 'int64', 'unit_price': 'float64', 'discount_pct': 'int64', 'amount': 'float64'}
missing values: {'promo_code': 25221}
```

**Step 2: consistency controls.** Are the identifiers unique? The amounts positive? The period complete? Is the amount of a line really `price × quantity × (1 − discount)`?

```python
ln = x["Lines"]
print("unique line identifiers:", ln["line_id"].is_unique, "| amounts ≤ 0:", int((ln["amount"] <= 0).sum()))
print("period:", ln["order_date"].min().date(), "→", ln["order_date"].max().date())
gap = (ln["quantity"] * ln["unit_price"] * (1 - ln["discount_pct"] / 100) - ln["amount"]).abs()
print("largest gap on one line:", round(float(gap.max()), 4), "$ (rounding to the cent) | lines with a gap > 1 cent:", int((gap > 0.0101).sum()))
```
<!--output-->
```text
unique line identifiers: True | amounts ≤ 0: 0
period: 2025-01-01 → 2025-12-31
largest gap on one line: 0.005 $ (rounding to the cent) | lines with a gap > 1 cent: 0
```

**Step 3: cross-check with the database.** The workbook is an extract of the database `shop.db`; their totals must be identical.

```python
con = sqlite3.connect("data/shop.db")
tot_db = con.execute("SELECT ROUND(SUM(l.amount), 2), COUNT(*) FROM order_lines l JOIN orders o ON o.order_id = l.order_id WHERE o.order_date >= '2025-01-01'").fetchone()
print("database:", tot_db, "| workbook:", (round(float(ln["amount"].sum()), 2), len(ln)))
```
<!--output-->
```text
database: (1324763.72, 29827) | workbook: (1324763.72, 29827)
```

**Your turn.** Add a control on the `channel` column: which values does it contain, and how many lines per value? Write the workbook's "README" in three lines.

### Application 2.2 — Aggregate under conditions (section 2.1.4)

**Goal.** Compute some of the owner's indicators with formulas and check each one with pandas.

**Step 1: the formulas, evaluated by LibreOffice.**

```python
F = {"Website revenue": f'=SUMIFS({R("M")},{R("E")},"Website")',
     "discounted lines": f'=COUNTIFS({R("L")},">0")',
     "Décor revenue in December": f'=SUMIFS({R("M")},{R("I")},"Décor",{R("C")},">="&DATE(2025,12,1))',
     "average amount of a line": f"=AVERAGE({R('M')})"}
res = T.evaluate(F, {"Lines": L})
for k, f in F.items():
    print(f"{k:28s} → {T.fmt(res[k]):>12s}")
print("example of a formula:", X.show(F["Website revenue"]))
```
<!--output-->
```text
Website revenue              →   617,715.45
discounted lines             →        4,606
Décor revenue in December    →    60,891.04
average amount of a line     →        44.41
example of a formula: =SUMIFS(Lines!M2:M29828,Lines!E2:E29828,"Website")
```

**Step 2: the cross-check with pandas.**

```python
d = L[L["category"] == "Décor"]
expected = {"Website revenue": L.loc[L["channel"] == "Website", "amount"].sum(), "discounted lines": (L["discount_pct"] > 0).sum(),
            "Décor revenue in December": d.loc[d["order_date"] >= "2025-12-01", "amount"].sum(), "average amount of a line": L["amount"].mean()}
gaps = {k: abs(float(res[k]) - float(v)) for k, v in expected.items()}
print("largest gap:", round(max(gaps.values()), 6))
```
<!--output-->
```text
largest gap: 0.0
```

**Your turn.** Add the formula for the number of lines sold on the `Social` channel in July, then the one for the average amount of a discounted line. Check with pandas.

### Application 2.3 — Enrich by lookup: purchase cost and margin (section 2.1.6)

**Goal.** Add the purchase cost of the product to each line with a lookup, then compute the margin by category.

**Step 1: a lookup column** (29,827 `XLOOKUP` formulas) and the margin by category.

```python
cats = sorted(L["category"].unique())
F = {f"margin {c}": f'=SUMPRODUCT(({R("I")}="{c}")*({R("M")}-{R("J")}*Lines!N2:N{n}))' for c in cats}
F["total margin"] = f"=SUM({R('M')})-SUMPRODUCT({R('J')},Lines!N2:N{n})"
res = T.evaluate(F, {"Lines": L, "Products": P}, columns={"Lines": {"unit_cost": "=XLOOKUP(G{r},Products!A:A,Products!E:E)"}})
print(pd.Series({k: round(v, 2) for k, v in res.items()}).to_string())
```
<!--output-->
```text
margin Bath           53943.61
margin Cookware      111442.65
margin Décor         128773.48
margin Garden        171875.43
margin Home          146928.68
margin Stationery     26847.03
total margin         639810.88
```

**Step 2: cross-check by a pandas merge.**

```python
M = L.merge(P[["product_id", "purchase_cost"]], on="product_id")
M["margin"] = M["amount"] - M["quantity"] * M["purchase_cost"]
exp = M.groupby("category")["margin"].sum()
print("largest gap by category:", round(max(abs(res[f"margin {c}"] - exp[c]) for c in cats), 6), "| gap on the total:", round(abs(res["total margin"] - M["margin"].sum()), 6))
```
<!--output-->
```text
largest gap by category: 0.0 | gap on the total: 0.0
```

**Step 3: the trap of the approximate match.** An unsorted product table and a lookup with `TRUE` (or without a fourth argument):

```python
extra = {"Ref": [["id", "name"], [7, "Cake pan matte"], [3, "Bowl modern"], [12, "Skillet matte"], [5, "Frame modern"]]}
r = T.evaluate({"exact": "=VLOOKUP(5,Ref!A2:B5,2,FALSE)", "approximate": "=VLOOKUP(5,Ref!A2:B5,2,TRUE)"}, extra=extra)
print(r)
```
<!--output-->
```text
{'exact': 'Frame modern', 'approximate': '#N/A'}
```

**Your turn.** Compute the **margin rate** (margin / revenue) of each category with formulas, then compare it with the one in section 2.2.4 (ratio of sums).

### Application 2.4 — Clean text and dates (sections 2.1.7 and 2.1.8)

**Goal.** Clean the first rows of the register export with formulas, and compare with pandas.

**Step 1: read the export as text** (without interpreting) and extract twelve sales rows.

```python
raw = pd.read_csv("data/register_export_raw.csv", sep=";", encoding="cp1252", header=None, dtype=str, skip_blank_lines=False)
sample = raw.iloc[4:16, [0, 1, 3]].reset_index(drop=True)
sample.columns = ["ticket", "date", "item"]
print(sample.head(4).to_string())
```
<!--output-->
```text
   ticket        date             item
0  T33133  03/11/2025       BOX RUSTIC
1  T33137  03/11/2025       Rug nordic
2  T33137  03/11/2025  Figurine rustic
3  T33137  03/11/2025  Étagère compact
```

**Step 2: the formulas, row by row.** Ticket number, date, item with an "initial capital" (the `PROPER` function would capitalize every word: we will use `UPPER(LEFT(…))` and `LOWER(MID(…))` instead). For the date, `DATEVALUE` would be a mistake: with US settings, it reads `03/11/2025` as March 11. We cut the text into day, month and year, and rebuild the date with `DATE`, which does not depend on any setting.

```python
rows = [["ticket", "date", "item"]] + sample.values.tolist()
F = {}
for i in range(len(sample)):
    r = i + 2
    F[f"num{i}"] = f"=VALUE(RIGHT(Export!A{r},LEN(Export!A{r})-1))"
    F[f"date{i}"] = f"=DATE(VALUE(RIGHT(Export!B{r},4)),VALUE(MID(Export!B{r},4,2)),VALUE(LEFT(Export!B{r},2)))*1"
    F[f"item{i}"] = f"=UPPER(LEFT(TRIM(Export!C{r}),1))&LOWER(MID(TRIM(Export!C{r}),2,100))"
res = T.evaluate(F, extra={"Export": rows})
nums = [int(res[f"num{i}"]) for i in range(len(sample))]; items = [res[f"item{i}"] for i in range(len(sample))]
dates = [pd.Timestamp("1899-12-30") + pd.Timedelta(days=int(res[f"date{i}"])) for i in range(len(sample))]
print(nums[:4], items[:4], [d.strftime("%m/%d/%Y") for d in dates[:3]])
```
<!--output-->
```text
[33133, 33137, 33137, 33137] ['Box rustic', 'Rug nordic', 'Figurine rustic', 'Étagère compact'] ['11/03/2025', '11/03/2025', '11/03/2025']
```

**Step 3: cross-check.**

```python
exp_num = sample["ticket"].str[1:].astype(int).tolist()
exp_item = sample["item"].str.strip().str.capitalize().tolist()
exp_date = pd.to_datetime(sample["date"], format="%d/%m/%Y").tolist()
print("identical numbers:", nums == exp_num, "| identical items:", items == exp_item, "| identical dates:", dates == exp_date)
```
<!--output-->
```text
identical numbers: True | identical items: True | identical dates: True
```

**Your turn.** What would `PROPER` give on `décor`? And on `BOX RUSTIC`? In which case does the difference matter (hint: a join with the catalog)?

### Application 2.5 — Cross-check a pivot table (section 2.2)

**Goal.** Build the "category × quarter" pivot table as Excel would (with pandas), then cross-check it with `SUMIFS`.

**Step 1: the expected table.**

```python
pt = L.assign(quarter=L["order_date"].dt.quarter).pivot_table(index="category", columns="quarter", values="amount", aggfunc="sum", margins=True, margins_name="Total")
print(pt.round(2).to_string())
```
<!--output-->
```text
quarter             1          2          3          4       Total
category                                                          
Bath         27442.93   26028.04   20767.18   43272.69   117510.84
Cookware     53688.76   52530.23   42320.21   84773.38   233312.58
Décor        55146.61   51061.80   43924.15  108609.77   258742.33
Garden       29892.76  102809.91  143416.32   77835.65   353954.64
Home         73190.94   65747.55   52308.41  113367.10   304614.00
Stationery   12246.69   12605.15   11835.70   19941.79    56629.33
Total       251608.69  310782.68  314571.97  447800.38  1324763.72
```

**Step 2: 24 `SUMIFS` formulas** (6 categories × 4 quarters), with date bounds.

```python
bounds = {1: (1, 4), 2: (4, 7), 3: (7, 10), 4: (10, 13)}
F = {}
for c in cats:
    for q, (m1, m2) in bounds.items():
        end = "DATE(2026,1,1)" if m2 == 13 else f"DATE(2025,{m2},1)"
        F[(c, q)] = f'=SUMIFS({R("M")},{R("I")},"{c}",{R("C")},">="&DATE(2025,{m1},1),{R("C")},"<"&{end})'
res = T.evaluate({f"{c}|{q}": f for (c, q), f in F.items()}, {"Lines": L})
```

**Step 3: compare, and read the proportions.**

```python
grid = pd.DataFrame({q: [res[f"{c}|{q}"] for c in cats] for q in bounds}, index=cats)
print("largest gap:", round(float((grid - pt.loc[cats, [1, 2, 3, 4]]).abs().max().max()), 6))
print("share of each quarter in the year (%):", (pt.loc["Total", [1, 2, 3, 4]] / pt.loc["Total", "Total"] * 100).round(1).to_dict())
```
<!--output-->
```text
largest gap: 0.0
share of each quarter in the year (%): {1: 19.0, 2: 23.5, 3: 23.7, 4: 33.8}
```

**Your turn.** Which category is the most seasonal? Propose a measure (ratio of the best quarter to the worst) and compute it.

### Application 2.6 — Replay a Power Query chain on several files (section 2.3)

**Goal.** Write a function that reproduces the steps of the query in section 2.3, apply it to the register export, then "stack the folder" with a second file.

**Step 1: the cleaning function** (one Power Query step per line).

```python
def clean(path):
    b = pd.read_csv(path, sep=";", encoding="cp1252", header=None, dtype=str, skip_blank_lines=False)
    total = float(b.iloc[-1, 7].replace(",", "."))                          # total row, kept for the control
    t = b.iloc[3:].reset_index(drop=True); t.columns = t.iloc[0]; t = t.iloc[1:]
    t = t[t["Ticket no."] != "Ticket no."]; t = t[t["Qty"].notna()].copy()
    for c in ["Unit price", "Amount"]:
        t[c] = t[c].str.replace(",", ".").astype(float)
    t["Qty"] = t["Qty"].astype(int); t["Date"] = pd.to_datetime(t["Date"], format="%d/%m/%Y")
    t["Item"] = t["Item"].str.strip().str.capitalize(); t["Category"] = t["Category"].str.strip().str.capitalize()
    t["Corrected amount"] = t["Amount"].fillna((t["Qty"] * t["Unit price"]).round(2))
    return t.reset_index(drop=True), total

w1, total1 = clean("data/register_export_raw.csv")
print(len(w1), "rows | control total", T.fmt(total1), "| corrected sum", T.fmt(w1["Corrected amount"].sum()))
```
<!--output-->
```text
280 rows | control total 11,561.47 | corrected sum 11,564.09
```

**Step 2: a second file.** We make a "file for the following week" by shifting the dates by seven days (it is only a simulation).

```python
import tempfile, shutil
txt1 = open("data/register_export_raw.csv", encoding="cp1252").read()
folder = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"))
open(f"{folder}/week_1.csv", "w", encoding="cp1252").write(txt1)
txt2 = txt1
for dd in range(3, 10):                               # 03/11 → 10/11, …, 09/11 → 16/11 (day/month; no collision)
    txt2 = txt2.replace(f";{dd:02d}/11/2025;", f";{dd + 7:02d}/11/2025;")
open(f"{folder}/week_2.csv", "w", encoding="cp1252").write(txt2)
```

**Step 3: stack the folder and check.**

```python
parts = [clean(f"{folder}/{f}") for f in sorted(os.listdir(folder))]
stacked = pd.concat([p[0] for p in parts], ignore_index=True)
print(len(stacked), "rows | from", stacked["Date"].min().date(), "to", stacked["Date"].max().date(), "| cumulative control total", T.fmt(sum(p[1] for p in parts)))
shutil.rmtree(folder)
```
<!--output-->
```text
560 rows | from 2025-11-03 to 2025-11-16 | cumulative control total 23,122.94
```

**Your turn.** In one of the files in the folder, rename the `Qty` column to `Quantity`, in every header. Which step fails, and why is this "a good sign"? Then put `Qty` back and rename `Time` instead: does anything fail? What do you find in the stacked table?

### Application 2.7 — Audit a damaged workbook (section 2.4)

**Goal.** Inject defects into the data and check that a control sheet detects them.

**Step 1: damage a copy** (40 duplicates, 25 misspelled channels, 10 empty amounts, 5 negative amounts).

```python
ab = pd.concat([L, L.sample(40, random_state=1)], ignore_index=True)
ab.loc[ab.sample(25, random_state=2).index, "channel"] = "website "
ab.loc[ab.sample(10, random_state=3).index, "amount"] = np.nan
idx_neg = ab[ab["amount"].notna()].sample(5, random_state=4).index
ab.loc[idx_neg, "amount"] = -ab.loc[idx_neg, "amount"]
na = len(ab) + 1
print(len(ab), "rows in the damaged copy")
```
<!--output-->
```text
29867 rows in the damaged copy
```

**Step 2: the control sheet.**

```python
r = lambda c: f"Dmg!{c}2:{c}{na}"
F = {"rows": f"=ROWS({r('A')})", "duplicate identifiers": f"=ROWS({r('A')})-COUNTA(UNIQUE({r('A')}))",
     "unrecognized channels": f'=ROWS({r("E")})-COUNTIFS({r("E")},"Website")-COUNTIFS({r("E")},"Shop")-COUNTIFS({r("E")},"Social")',
     "empty amounts": f"=COUNTBLANK({r('M')})", "negative amounts": f'=COUNTIFS({r("M")},"<0")', "total": f"=SUM({r('M')})"}
res = T.evaluate(F, {"Dmg": ab})
for k, v in res.items():
    print(f"{k:24s} {T.fmt(v)}")
```
<!--output-->
```text
rows                     29,867
duplicate identifiers    40
unrecognized channels    25
empty amounts            10
negative amounts         5
total                    1,326,154.16
```

**Step 3: cross-check with pandas.**

```python
print("pandas: duplicates", int(ab["line_id"].duplicated().sum()), "| unrecognized channels", int((~ab["channel"].isin(["Website", "Shop", "Social"])).sum()),
      "| empty", int(ab["amount"].isna().sum()), "| negative", int((ab["amount"] < 0).sum()))
```
<!--output-->
```text
pandas: duplicates 40 | unrecognized channels 25 | empty 10 | negative 5
```

**Your turn.** Which defects would a control of the total alone **not** have detected? Add a control on dates outside the period.

### Application 2.8 — Triangulate: formulas, SQL and pandas (sections 2.5 and 2.6)

**Goal.** Compute the Website's revenue **by month** with three independent tools, and check that they agree; write the equivalent of a DAX measure and of a `QUERY` query.

**Step 1: twelve `SUMIFS` formulas.**

```python
F = {}
for m in range(1, 13):
    end = "DATE(2026,1,1)" if m == 12 else f"DATE(2025,{m + 1},1)"
    F[m] = f'=SUMIFS({R("M")},{R("E")},"Website",{R("C")},">="&DATE(2025,{m},1),{R("C")},"<"&{end})'
res = T.evaluate(F, {"Lines": L})
excel = pd.Series({m: res[m] for m in F})
```

**Step 2: SQL and pandas.**

```python
con = sqlite3.connect("data/shop.db")
sql = pd.read_sql("""SELECT CAST(strftime('%m', o.order_date) AS INTEGER) AS month, SUM(l.amount) AS revenue FROM order_lines l
                     JOIN orders o ON o.order_id = l.order_id WHERE o.channel = 'Website' AND o.order_date >= '2025-01-01' GROUP BY month""", con).set_index("month")["revenue"]
pdp = L[L["channel"] == "Website"].groupby(L["order_date"].dt.month)["amount"].sum()
print("Excel–SQL gap:", round(float((excel - sql).abs().max()), 6), "| Excel–pandas gap:", round(float((excel - pdp).abs().max()), 6))
print("best month:", int(excel.idxmax()), "→", T.fmt(excel.max()), "$ | total:", T.fmt(excel.sum()), "$")
```
<!--output-->
```text
Excel–SQL gap: 0.0 | Excel–pandas gap: 0.0
best month: 12 → 90,048.47 $ | total: 617,715.45 $
```

**Step 3: a DAX measure in pandas.** `Revenue LY` and `Growth` for the Website, 2025 against 2024: pandas on all the years.

```python
orders = pd.read_csv("data/orders.csv", parse_dates=["order_date"]); lines = pd.read_csv("data/order_lines.csv")
tt = lines.merge(orders[["order_id", "order_date", "channel"]], on="order_id"); tt = tt[tt["channel"] == "Website"]
rev_year = tt.groupby(tt["order_date"].dt.year)["amount"].sum()
print(" | ".join(f"{k}: {T.fmt(v)}" for k, v in rev_year.items()), "| Website growth 2025/2024:", T.fmt((rev_year[2025] / rev_year[2024] - 1) * 100) + "%")
```
<!--output-->
```text
2023: 422,440.34 | 2024: 502,531 | 2025: 617,715.45 | Website growth 2025/2024: 22.92%
```

**Your turn.** Write the Google Sheets `QUERY` formula that would give the Website's revenue by month, and the equivalent SQL query.

## Exercises

### Exercise 2.1 ⭐ — What becomes of a copied formula? (section 2.1.2)

Cell `D5` contains `=$B2*C$1`. Write the content of the cell obtained by copying `D5` (a) to `F8`, (b) to `H5`, (c) to `D9`. Check with a small function that applies the shifting rule.

### Exercise 2.2 ⭐ — SUMIFS by hand (section 2.1.4)

Here are eight sales lines:

| Line | Category | Channel | Amount |
|---|---|---|---|
| 1 | Cookware | Shop | 40 |
| 2 | Cookware | Website | 25 |
| 3 | Garden | Shop | 80 |
| 4 | Garden | Website | 60 |
| 5 | Cookware | Shop | 10 |
| 6 | Garden | Website | 30 |
| 7 | Cookware | Website | 15 |
| 8 | Garden | Shop | 20 |

Without a computer, compute: (a) the sum of the Garden amounts in the Shop; (b) the number of Website lines with an amount of at least 30; (c) the average amount for Cookware. Write the three formulas, then check with `T.evaluate`.

### Exercise 2.3 ⭐⭐ — Three line sizes (section 2.1.5)

We sort each 2025 sales line into "small" (less than \$40), "medium" (from \$40 included to \$100 excluded) or "large" (\$100 and more). Write the 9 `COUNTIFS` formulas that count the lines of each size for each channel, then cross-check with `pd.crosstab` and `pd.cut`. Which channel has the highest **share of large lines**?

### Exercise 2.4 ⭐⭐ — A tiered discount scale (section 2.1.6)

A loyalty discount depends on the quantity: 0% for 1 item, 3% for 2, 5% for 3 or 4, 8% from 5 (scale `1 → 0; 2 → 0.03; 3 → 0.05; 5 → 0.08`). (a) Apply it to each 2025 line with `VLOOKUP` in approximate match and compute the **average discount**; cross-check with pandas. (b) What happens if the scale is no longer sorted (5, 1, 3, 2)? Test the quantities 3 and 4.

### Exercise 2.5 ⭐ — Dates (section 2.1.8)

Compute with formulas, then with Python: (a) the day of the week of December 25, 2025; (b) the last day of February 2024; (c) the number of working days in December 2025 (Monday to Friday, without removing the holidays); (d) the age in full years, on December 31, 2025, of a person born on May 12, 1990.

### Exercise 2.6 ⭐⭐ — A pivot table by hand (section 2.2)

With the eight lines of exercise 2.2: build by hand the pivot table "category in rows, channel in columns, sum of the amount", with the totals; then the same table as a **% of row total**. Check with `pivot_table`.

### Exercise 2.7 ⭐⭐ — Average of ratios or ratio of sums? (section 2.2.4)

Three sales lines have (amount, margin) equal to (10, 5), (100, 30), (200, 60). Compute the **average margin rate of the lines** and the **overall** margin rate (sum of the margins over sum of the amounts). Which one would a pivot table's calculated field give? Then do the same calculation by channel on the 2025 sales.

### Exercise 2.8 ⭐⭐ — The order of the steps matters (section 2.3)

In the query of section 2.3, the type of `Qty` is changed to integer **after** removing the repeated headers and the total row. Show what happens if the type is changed **before**. Which error do you get, and why is it "a good sign"?

### Exercise 2.9 ⭐⭐⭐ — Unpivot and pivot again (section 2.3.4)

Build the **wide** table of 2025 revenue by channel (in rows) and by month (in columns). Unpivot it into a **long** table, then pivot it again. Check that you recover the starting table and that the total is preserved.

### Exercise 2.10 ⭐⭐ — Reshape a table (section 2.4.2)

The table below (built in the solution) is presented "to be read": a title, a blank, months in rows, categories in columns, a subtotal row for the quarter. Write the code that transforms it into a tidy table (one row per month and category, with no totals), then check that the grand total is preserved.

### Exercise 2.11 ⭐⭐⭐ — Five controls (section 2.4.4)

Into an extract of 2,000 rows of the `Lines` sheet, we injected: 7 customer identifiers that do not exist in the `Customers` sheet, 4 dates in 2024, 3 duplicate rows and 5 misspelled channels. Write **five controls** as formulas (unknown customers, dates outside the period, duplicates, channels outside the list, total compared with a reference value), apply them and build the table "injected defect → control that detects it".

### Exercise 2.12 ⭐⭐⭐ — The average order value by channel, in five tools (sections 2.5 and 2.6)

The **average order value** of a channel is its revenue divided by its number of **distinct** orders. Compute it for each channel in 2025: with formulas (`SUMIFS` and `COUNTA(UNIQUE(FILTER(…)))`), in SQL (SQLite), in pandas. Write (without running them) the equivalent DAX measure and Google Sheets `QUERY` formula.

## Solutions

### Solution 2.1

Rule: a **relative** reference shifts by the same number of rows and columns as the formula; the part preceded by `$` does not move. (a) `D5 → F8`: two columns and three rows further: `$B2` becomes `$B5` (column locked, relative row +3), `C$1` becomes `E$1` (relative column +2, row locked): **`=$B5*E$1`**. (b) `D5 → H5`: four columns further, same row: **`=$B2*G$1`**. (c) `D5 → D9`: four rows down: **`=$B6*C$1`**.

```python
import re
def shift(formula, dr, dc):
    num = lambda s: sum((ord(ch) - 64) * 26 ** i for i, ch in enumerate(reversed(s)))
    name = lambda k: (name((k - 1) // 26) if k > 26 else "") + chr(65 + (k - 1) % 26)
    def f(m):
        ca, c, ra, r = m.groups()
        return f"{ca}{c if ca else name(num(c) + dc)}{ra}{r if ra else int(r) + dr}"
    return re.sub(r"(\$?)([A-Z]+)(\$?)(\d+)", f, formula)
print(shift("=$B2*C$1", 3, 2), shift("=$B2*C$1", 0, 4), shift("=$B2*C$1", 4, 0))
```
<!--output-->
```text
=$B5*E$1 =$B2*G$1 =$B6*C$1
```

### Solution 2.2

(a) Garden in the Shop: 80 + 20 = **100**. (b) Website lines with an amount ≥ 30: the Website amounts are 25, 60, 30, 15; two are ≥ 30: **2**. (c) Average amount for Cookware: (40 + 25 + 10 + 15) / 4 = **22.5**. Formulas (with columns A to D and rows 2 to 9): `=SUMIFS(D2:D9,B2:B9,"Garden",C2:C9,"Shop")`, `=COUNTIFS(C2:C9,"Website",D2:D9,">=30")`, `=AVERAGEIFS(D2:D9,B2:B9,"Cookware")`.

```python
ln8 = [["line", "category", "channel", "amount"], [1, "Cookware", "Shop", 40], [2, "Cookware", "Website", 25], [3, "Garden", "Shop", 80], [4, "Garden", "Website", 60],
       [5, "Cookware", "Shop", 10], [6, "Garden", "Website", 30], [7, "Cookware", "Website", 15], [8, "Garden", "Shop", 20]]
F = {"a": '=SUMIFS(H!D2:D9,H!B2:B9,"Garden",H!C2:C9,"Shop")', "b": '=COUNTIFS(H!C2:C9,"Website",H!D2:D9,">=30")', "c": '=AVERAGEIFS(H!D2:D9,H!B2:B9,"Cookware")'}
print(T.evaluate(F, extra={"H": ln8}))
```
<!--output-->
```text
{'a': 100, 'b': 2, 'c': 22.5}
```

### Solution 2.3

```python
channels = ["Shop", "Website", "Social"]; sizes = ["small", "medium", "large"]
F = {}
for c in channels:
    F[f"small|{c}"] = f'=COUNTIFS({R("E")},"{c}",{R("M")},"<40")'
    F[f"medium|{c}"] = f'=COUNTIFS({R("E")},"{c}",{R("M")},">=40",{R("M")},"<100")'
    F[f"large|{c}"] = f'=COUNTIFS({R("E")},"{c}",{R("M")},">=100")'
res = T.evaluate(F, {"Lines": L})
tab = pd.DataFrame({c: [int(res[f"{t}|{c}"]) for t in sizes] for c in channels}, index=sizes)
exp = pd.crosstab(pd.cut(L["amount"], [-np.inf, 40, 100, np.inf], right=False, labels=sizes), L["channel"])[channels]
print(tab.to_string()); print("identical to pandas:", bool((tab.values == exp.values).all()))
print("share of large lines (%):", (tab.loc["large"] / tab.sum() * 100).round(1).to_dict())
```
<!--output-->
```text
        Shop  Website  Social
small   7425     8278    1938
medium  4122     4488    1094
large   1064     1162     256
identical to pandas: True
share of large lines (%): {'Shop': 8.4, 'Website': 8.3, 'Social': 7.8}
```

The nine formulas and `pd.crosstab` give the same table. The share of "large" lines is **8.4%** in the Shop, **8.3%** on the Website and **7.8%** for Social: the Shop comes first, but the gap is tiny; on these simulated data, the size of a line hardly depends on the channel.

### Solution 2.4

(a) The approximate scale reads "the largest quantity less than or equal": 4 items therefore fall into the tier of 3 (5%). The average discount is **0.53%**: the great majority of lines (25,366 out of 29,827) contain only one item.

```python
scale = [["q", "r"], [1, 0.0], [2, 0.03], [3, 0.05], [5, 0.08]]
res = T.evaluate({"average": f"=AVERAGE(Lines!N2:N{n})"}, {"Lines": L}, extra={"Sc": scale}, columns={"Lines": {"disc": "=VLOOKUP(J{r},Sc!A2:B5,2,TRUE)"}})
exp = np.array([0.0, 0.03, 0.05, 0.08])[np.searchsorted([1, 2, 3, 5], L["quantity"], side="right") - 1]
print("average discount: spreadsheet", round(res["average"], 6), "| pandas", round(float(exp.mean()), 6), "| distribution of the quantities:", L["quantity"].value_counts().sort_index().to_dict())
```
<!--output-->
```text
average discount: spreadsheet 0.00529 | pandas 0.00529 | distribution of the quantities: {1: 25366, 2: 3264, 3: 881, 4: 316}
```

(b) With the **unsorted** scale (5, 1, 3, 2), the approximate match no longer makes sense:

```python
sc_u = [["q", "r"], [5, 0.08], [1, 0.0], [3, 0.05], [2, 0.03]]
r = T.evaluate({"q3": "=VLOOKUP(3,Sc!A2:B5,2,TRUE)", "q4": "=VLOOKUP(4,Sc!A2:B5,2,TRUE)"}, extra={"Sc": sc_u})
print(r)
```
<!--output-->
```text
{'q3': '#N/A', 'q4': '#N/A'}
```

Here the spreadsheet returns `#N/A`; in Excel, the result on an unsorted table can be wrong **without an error**, which is worse. Rule: the approximate match requires a first column **sorted in ascending order**.

### Solution 2.5

(a) December 25, 2025 is a **Thursday**. (b) The last day of February 2024 is **February 29** (leap year), serial number 45,351. (c) December 2025 has **23 working days** (31 days minus 8 weekend days); `NETWORKDAYS` removes a holiday such as December 25 only if you give it the list of holidays as a third argument. (d) **35 years** (May 12, 1990 is 35 years, 7 months and 19 days before December 31, 2025).

```python
F = {"day": '=TEXT(DATE(2025,12,25),"dddd")', "feb_end": "=EOMONTH(DATE(2024,2,15),0)", "workdays": "=NETWORKDAYS(DATE(2025,12,1),DATE(2025,12,31))",
     "age": '=DATEDIF(DATE(1990,5,12),DATE(2025,12,31),"Y")'}
r = T.evaluate(F)
print(r["day"], "|", (pd.Timestamp("1899-12-30") + pd.Timedelta(days=int(r["feb_end"]))).date(), "|", int(r["workdays"]), "|", int(r["age"]))
print(pd.Timestamp("2025-12-25").day_name(), "|", np.busday_count("2025-12-01", "2026-01-01"), "|", (pd.Timestamp("2025-12-31") - pd.Timestamp("1990-05-12")).days // 365.25)
```
<!--output-->
```text
Thursday | 2024-02-29 | 23 | 35
Thursday | 23 | 35.0
```

### Solution 2.6

Sums: Cookware × Shop = 50, Cookware × Website = 40, Garden × Shop = 100, Garden × Website = 90; totals: Cookware 90, Garden 190, Shop 150, Website 130; grand total **280**. As a % of row total: Cookware 55.6% Shop / 44.4% Website; Garden 52.6% / 47.4%; overall 53.6% / 46.4%.

```python
t8 = pd.DataFrame(ln8[1:], columns=ln8[0])
pt8 = t8.pivot_table(index="category", columns="channel", values="amount", aggfunc="sum", margins=True, margins_name="Total")
print(pt8.to_string()); print((pt8.div(pt8["Total"], axis=0) * 100).round(1).to_string())
```
<!--output-->
```text
channel   Shop  Website  Total
category                      
Cookware    50       40     90
Garden     100       90    190
Total      150      130    280
channel   Shop  Website  Total
category                      
Cookware  55.6     44.4  100.0
Garden    52.6     47.4  100.0
Total     53.6     46.4  100.0
```

### Solution 2.7

Rates by line: 50%, 30% and 30%; **average** of the rates = (50 + 30 + 30) / 3 = **36.7%**. **Overall** rate = (5 + 30 + 60) / (10 + 100 + 200) = 95 / 310 = **30.6%**. The two differ because the \$10 line (high rate) counts as much as the \$100 and \$200 lines in the average, and hardly at all in the ratio of sums. A pivot table's calculated field gives the **ratio of sums** (30.6%). On the 2025 sales, the two measures are almost identical by channel (from 48.1% to 48.4%), because within a channel the margin rate hardly depends on the amount of the line: the gap in the example worked by hand is for teaching; it is smaller on our data.

```python
print("average of the rates:", round(np.mean([5 / 10, 30 / 100, 60 / 200]) * 100, 1), "% | ratio of sums:", round(95 / 310 * 100, 1), "%")
M = L.merge(P[["product_id", "purchase_cost"]], on="product_id"); M["margin"] = M["amount"] - M["quantity"] * M["purchase_cost"]
by = M.groupby("channel").apply(lambda g: pd.Series({"average of rates (%)": (g["margin"] / g["amount"]).mean() * 100, "ratio of sums (%)": g["margin"].sum() / g["amount"].sum() * 100}), include_groups=False)
print(by.round(2).to_string())
```
<!--output-->
```text
average of the rates: 36.7 % | ratio of sums: 30.6 %
         average of rates (%)  ratio of sums (%)
channel                                         
Shop                    48.26              48.33
Social                  48.20              48.43
Website                 48.08              48.24
```

### Solution 2.8

If we convert `Qty` to an integer before removing the repeated headers and the total row, the column still contains text ("Qty") and a blank:

```python
b = pd.read_csv("data/register_export_raw.csv", sep=";", encoding="cp1252", header=None, dtype=str, skip_blank_lines=False)
t = b.iloc[3:].reset_index(drop=True); t.columns = t.iloc[0]; t = t.iloc[1:]
try:
    t["Qty"].astype(int)
except Exception as e:
    print("before the cleaning:", type(e).__name__, "-", str(e)[:60])
t2 = t[t["Ticket no."] != "Ticket no."]; t2 = t2[t2["Qty"].notna()]
print("after the cleaning:", int(t2["Qty"].astype(int).sum()), "items")
```
<!--output-->
```text
before the cleaning: ValueError - cannot convert float NaN to integer
after the cleaning: 338 items
```

The error is **visible**: pandas stops instead of producing a wrong result. This is a good sign: a type conversion that fails is the simplest way to discover that a stray row is lingering in the data. Power Query does not stop: the "Changed Type" step would display `Error` cells, and the load would report the number of errors; do not replace them mechanically with empty values.

### Solution 2.9

```python
month = L["order_date"].dt.month
wide = L.pivot_table(index="channel", columns=month, values="amount", aggfunc="sum")
long = wide.reset_index().melt(id_vars="channel", var_name="month", value_name="amount")
back = long.pivot(index="channel", columns="month", values="amount")
print(wide.shape, "→", long.shape, "| identical after pivoting again:", bool(np.allclose(back.values, wide.values)), "| total:", round(long["amount"].sum(), 2))
```
<!--output-->
```text
(3, 12) → (36, 3) | identical after pivoting again: True | total: 1324763.72
```

The 3 × 12 cells become 36 rows; pivoting again gives back the starting table, and the total (\$1,324,763.72) is preserved.

### Solution 2.10

```python
mp = L.assign(month=L["order_date"].dt.month).pivot_table(index="month", columns="category", values="amount", aggfunc="sum").round(0)
cats = ["Cookware", "Home"]; names = ["January", "February", "March", "April"]
rows = [["2025 sales (in $)", None, None], [None, None, None], ["Month", *cats]]
for m in (1, 2, 3):
    rows.append([names[m - 1], *[float(mp.loc[m, c]) for c in cats]])
rows.append(["Subtotal Q1", *[float(sum(mp.loc[m, c] for m in (1, 2, 3))) for c in cats]])
rows.append([names[3], *[float(mp.loc[4, c]) for c in cats]])
messy = pd.DataFrame(rows)
print(messy.fillna("").to_string(header=False, index=False))
```
<!--output-->
```text
2025 sales (in $)                  
                                   
            Month Cookware     Home
          January  19475.0  27648.0
         February  15519.0  20964.0
            March  18695.0  24579.0
      Subtotal Q1  53689.0  73191.0
            April  20196.0  23997.0
```

```python
t = messy.iloc[3:].copy(); t.columns = messy.iloc[2]; t = t.rename(columns={"Month": "month"})
t = t[~t["month"].str.startswith("Subtotal")]
tidy = t.melt(id_vars="month", var_name="category", value_name="amount")
expected_total = float(messy.iloc[3:, 1:].astype(float).sum().sum() - messy.iloc[6, 1:].astype(float).sum())
print(tidy.shape, "| total preserved:", float(tidy["amount"].sum()) == expected_total)
```
<!--output-->
```text
(8, 3) | total preserved: True
```

The steps are those Power Query performs: skip the first two rows, promote the header, **remove the subtotal rows** (otherwise the total is counted twice), unpivot. The control compares the total of the tidy table with the total of the detail rows.

### Solution 2.11

```python
S = L.head(2000).copy()
S.loc[S.index[:7], "customer_id"] = 999999                     # unknown customers
S.loc[S.index[10:14], "order_date"] = pd.Timestamp("2024-12-30")     # dates outside the period
S = pd.concat([S, S.iloc[20:23]], ignore_index=True)           # duplicates
S.loc[S.index[40:45], "channel"] = "Shop "                     # misspelled channels
ns = len(S) + 1; ref_total = float(L.head(2000)["amount"].sum())
r = lambda c: f"S!{c}2:{c}{ns}"
F = {"unknown customers": f"=SUMPRODUCT(--ISNA(MATCH({r('D')},Customers!A2:A6001,0)))",
     "dates outside the period": f'=COUNTIFS({r("C")},"<"&DATE(2025,1,1))+COUNTIFS({r("C")},">"&DATE(2025,12,31))',
     "duplicates": f"=ROWS({r('A')})-COUNTA(UNIQUE({r('A')}))",
     "channels outside the list": f'=ROWS({r("E")})-COUNTIFS({r("E")},"Website")-COUNTIFS({r("E")},"Shop")-COUNTIFS({r("E")},"Social")',
     "total (gap to the reference)": f"=SUM({r('M')})-{ref_total}"}
res = T.evaluate(F, {"S": S, "Customers": C})
for k, v in res.items():
    print(f"{k:30s}{T.fmt(v)}")
```
<!--output-->
```text
unknown customers             7
dates outside the period      4
duplicates                    3
channels outside the list     5
total (gap to the reference)  84.16
```

The table "defect → control": **unknown customers** → control 1 (7); **dates in 2024** → control 2 (4); **duplicates** → control 3 (3 rows; they also raise the total by \$84.16, so control 5 sees them); **misspelled channels** → control 4 (5). The control of the **total** sees only the defects that change the sum (here, the duplicates): it is necessary, but **insufficient** on its own.

### Solution 2.12

```python
channels = ["Shop", "Website", "Social"]
F = {}
for c in channels:
    F[f"rev|{c}"] = f'=SUMIFS({R("M")},{R("E")},"{c}")'
    F[f"nb|{c}"] = f'=COUNTA(UNIQUE(FILTER({R("B")},{R("E")}="{c}")))'
res = T.evaluate(F, {"Lines": L})
exc = {c: res[f"rev|{c}"] / res[f"nb|{c}"] for c in channels}
con = sqlite3.connect("data/shop.db")
sql = pd.read_sql("""SELECT o.channel, ROUND(SUM(l.amount) / COUNT(DISTINCT o.order_id), 4) AS order_value FROM order_lines l JOIN orders o ON o.order_id = l.order_id
                     WHERE o.order_date >= '2025-01-01' GROUP BY o.channel""", con).set_index("channel")["order_value"]
pdp = L.groupby("channel").apply(lambda g: g["amount"].sum() / g["order_id"].nunique(), include_groups=False)
print({c: round(exc[c], 2) for c in channels}); print("largest gaps: SQL", round(max(abs(exc[c] - sql[c]) for c in channels), 4), "| pandas", round(max(abs(exc[c] - pdp[c]) for c in channels), 4))
```
<!--output-->
```text
{'Shop': 103.08, 'Website': 101.63, 'Social': 102.44}
largest gaps: SQL 0.0 | pandas 0.0
```

The three tools give the same average order values: **\$103.08** in the Shop, **\$101.63** on the Website, **\$102.44** for Social. The equivalent DAX measure, placed in a pivot table by channel, is evaluated channel by channel (not run):

```text
Average Order Value := DIVIDE ( SUM ( Lines[amount] ), DISTINCTCOUNT ( Lines[order_id] ) )
```

In Google Sheets, `QUERY` gives the revenue; it must then be divided by the number of distinct orders, which another formula provides (not run, syntax to be checked):

```text
=QUERY(Lines!A1:M, "select E, sum(M) where E is not null group by E", 1)
=COUNTUNIQUE(FILTER(Lines!B2:B, Lines!E2:E = "Website"))
```


---

# Chapter 3: SQL — exercises and applications

> 🧭 This workbook chapter goes with chapter 3 of the book. The **applications** are small guided studies on the `shop.db` database, to be redone step by step; the **exercises** (⭐ easy, ⭐⭐ medium, ⭐⭐⭐ longer) ask you to write your own queries; the **solutions** follow. One golden rule: **before** reading a solution, write your query, run it, and check at least **one total** by another route. The workbook stands on its own: the next cell opens a **throwaway copy** of the database (you can create indexes and views in it without damaging anything).

```python
import os, shutil, sqlite3, tempfile
import pandas as pd

TMP3W = tempfile.mkdtemp(prefix="sql3w_", dir=os.environ.get("TMPDIR"))
shutil.copy(os.path.join(os.environ["DATA"], "shop.db"), os.path.join(TMP3W, "shop.db"))
con = sqlite3.connect(os.path.join(TMP3W, "shop.db"))
```

## Applications

### Application 3.1 — Getting to know the database (section 3.1)

**Goal.** Before any analysis, we **inspect** the database: what does it contain, over what period, with what values, and are the data sound? This application is the opening ritual of any study.

**Step 1: the tables and their columns.** A small Python loop queries the database's catalog:

```python
for t in ("customers", "products", "orders", "order_lines", "returns", "daily_activity"):
    n = con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    cols = [r[1] for r in con.execute(f"PRAGMA table_info({t})")]
    print(f"{t:15s} {n:>6d} rows, {len(cols)} columns: {', '.join(cols[:4])}…")
```
<!--output-->
```text
customers         6000 rows, 8 columns: customer_id, signup_date, birth_year, city…
products           120 rows, 7 columns: product_id, product_name, category, selling_price…
orders           36395 rows, 7 columns: order_id, order_date, order_time, customer_id…
order_lines      83905 rows, 7 columns: line_id, order_id, product_id, quantity…
returns           5002 rows, 5 columns: return_id, line_id, return_date, reason…
daily_activity    1096 rows, 8 columns: date, weekday, order_count, revenue…
```

**Step 2: the period covered.** The dates to know: first and last order, first and last signup.

```sql
SELECT (SELECT MIN(order_date) FROM orders) AS first_order,
       (SELECT MAX(order_date) FROM orders) AS last_order,
       (SELECT MIN(signup_date) FROM customers) AS first_signup,
       (SELECT MAX(signup_date) FROM customers) AS last_signup
```
<!--output-->
```text
first_order last_order first_signup last_signup
 2023-01-01 2025-12-31   2018-01-01  2025-12-30
```

**Step 3: the levels of the qualitative variables.** `GROUP BY` + `COUNT(*)` gives the distribution of each text column; we look at whether the labels are consistent (case, typos, unexpected values):

```sql
SELECT 'channel' AS variable, channel AS level, COUNT(*) AS n FROM orders GROUP BY channel
UNION ALL SELECT 'promo_code', CASE WHEN promo_code = '' THEN '(none)' ELSE promo_code END, COUNT(*) FROM orders GROUP BY promo_code
UNION ALL SELECT 'return reason', reason, COUNT(*) FROM returns GROUP BY reason
ORDER BY variable, n DESC
```
<!--output-->
```text
     variable          level     n
      channel           Shop 16975
      channel        Website 15463
      channel         Social  3957
   promo_code         (none) 30652
   promo_code           SALE  3006
   promo_code        LOYALTY  2423
   promo_code          HELLO   314
return reason     Wrong item  1571
return reason   Changed mind  1518
return reason         Defect   908
return reason  Late delivery   605
return reason Another reason   400
```

**Step 4: the health checks.** Three checks that should find nothing: a duplicate key, a quantity or an amount that is not strictly positive, a return **earlier** than the order.

```sql
SELECT 'duplicate order keys' AS check_, COUNT(*) - COUNT(DISTINCT order_id) AS anomalies FROM orders
UNION ALL SELECT 'lines with quantity or amount <= 0', COUNT(*) FROM order_lines WHERE quantity <= 0 OR amount <= 0
UNION ALL SELECT 'returns before the order', COUNT(*)
          FROM returns r JOIN order_lines l USING (line_id) JOIN orders o USING (order_id)
          WHERE r.return_date < o.order_date
```
<!--output-->
```text
                            check_  anomalies
              duplicate order keys          0
lines with quantity or amount <= 0          0
          returns before the order          0
```

> **Reading the result.** The database covers the orders from **January 1, 2023 to December 31, 2025**, and the signups from 2018 to 2025 (4,000 customers had already signed up before 2023). There are indeed three channels, with no spelling variants; **84% of the orders have no promo code** (recorded as an empty text: see 3.1.8). The three checks return 0: we can work. On a real database, a nonzero check is not a failure but a **discovery** to document.
>
> **Your turn.** Add two checks of your choice (an order date later than today's date, a selling price lower than the purchase cost).

### Application 3.2 — Sales by channel and by year (sections 3.1 and 3.2)

**Goal.** Build the table the owner has been asking for for months: the revenue of each channel, year by year, and the website's share.

**Step 1: a cross-tabulation in SQL.** To put the channels in **columns**, we use one `SUM(CASE WHEN …)` per channel:

```sql
SELECT strftime('%Y', o.order_date) AS year,
       ROUND(SUM(CASE WHEN o.channel = 'Shop' THEN l.amount END)) AS shop,
       ROUND(SUM(CASE WHEN o.channel = 'Website' THEN l.amount END)) AS website,
       ROUND(SUM(CASE WHEN o.channel = 'Social' THEN l.amount END)) AS social,
       ROUND(SUM(l.amount)) AS total
FROM orders o JOIN order_lines l USING (order_id)
GROUP BY year
ORDER BY year
```
<!--output-->
```text
year     shop  website   social     total
2023 593612.0 422440.0 122880.0 1138932.0
2024 558143.0 502531.0 128787.0 1189461.0
2025 560974.0 617715.0 146074.0 1324764.0
```

**Step 2: the website's share and growth.** The same calculation, expressed in percentages:

```sql
WITH t AS (
  SELECT strftime('%Y', o.order_date) AS year,
         SUM(CASE WHEN o.channel = 'Website' THEN l.amount END) AS website, SUM(l.amount) AS total
  FROM orders o JOIN order_lines l USING (order_id) GROUP BY year)
SELECT year, ROUND(100.0 * website / total, 1) AS website_share_pct,
       ROUND(100.0 * (total / LAG(total) OVER (ORDER BY year) - 1), 1) AS total_growth_pct
FROM t ORDER BY year
```
<!--output-->
```text
year  website_share_pct  total_growth_pct
2023               37.1               NaN
2024               42.2               4.4
2025               46.6              11.4
```

> **Reading the result.** Revenue goes from 1.14 million dollars in 2023 to **1.32 million in 2025**. The **shop** declines slightly (\$593,612, then \$558,143 and \$560,974) while the **website** grows very strongly (\$422,440, then \$502,531 and \$617,715): its share goes from 37.1% to 46.6%, and it overtakes the shop in 2025. The website is not (only) "eating" the shop: total growth is positive every year (+4.4%, then +11.4%). This is part of the answer to the owner's question; it does not settle it (are the website's customers the same people?). To find out, you would have to follow the same customers from one channel to another.
>
> **Your turn.** Add a "social media share" column and reproduce the table by **product category** instead of channel (you will need to join `products`).

### Application 3.3 — The best customers (sections 3.2 and 3.4)

**Goal.** Go further than the book's "top ten": who are the best customers, where do they come from, and are they the same from one year to the next?

**Step 1: revenue per customer and per city.** We start from a CTE of 2025 revenue per customer, then join the customers to get their city:

```sql
WITH rev AS (
  SELECT o.customer_id, SUM(l.amount) AS revenue
  FROM orders o JOIN order_lines l USING (order_id)
  WHERE o.order_date >= '2025-01-01' GROUP BY o.customer_id)
SELECT c.city, COUNT(*) AS customers, ROUND(SUM(rev.revenue)) AS revenue, ROUND(AVG(rev.revenue), 1) AS average_revenue
FROM rev JOIN customers c USING (customer_id)
GROUP BY c.city ORDER BY revenue DESC LIMIT 5
```
<!--output-->
```text
  city  customers  revenue  average_revenue
City A        532 184324.0            346.5
City B        471 164880.0            350.1
City C        401 121696.0            303.5
City D        364 116870.0            321.1
City E        330 102757.0            311.4
```

**Step 2: how persistent is the top 100?** How many of the hundred best customers of 2025 were already among the hundred best of 2024? `INTERSECT` answers:

```sql
WITH rev25 AS (
  SELECT o.customer_id, SUM(l.amount) AS revenue FROM orders o JOIN order_lines l USING (order_id)
  WHERE o.order_date >= '2025-01-01' GROUP BY o.customer_id ORDER BY revenue DESC LIMIT 100),
rev24 AS (
  SELECT o.customer_id, SUM(l.amount) AS revenue FROM orders o JOIN order_lines l USING (order_id)
  WHERE o.order_date >= '2024-01-01' AND o.order_date < '2025-01-01' GROUP BY o.customer_id ORDER BY revenue DESC LIMIT 100)
SELECT COUNT(*) AS in_both_top100 FROM (SELECT customer_id FROM rev25 INTERSECT SELECT customer_id FROM rev24)
```
<!--output-->
```text
 in_both_top100
             28
```

> **Reading the result.** Cities A and B together account for a quarter of 2025 revenue (\$184,324 and \$164,880), with average revenue per customer close to \$350; the next three are between \$303 and \$321. And only **28 customers** out of 100 are in the top 100 of both years. That is far more than chance alone would give (about 3), so there are lasting good customers; but one year's "best customer" is most often **not** the next year's. A top list of customers is therefore a snapshot, not a caste: **72 customers out of 100 change** from one year to the next, and building a loyalty program on the list of a single year would be costly and not very effective (this is what is called **regression to the mean**: a customer who is exceptional one year is less so the next).
>
> **Your turn.** Compute each city's share of **total** revenue with a window function (`SUM(revenue) OVER ()`).

### Application 3.4 — Average order value and double counting (section 3.2.6)

**Goal.** Put the **three-count test** into practice and measure precisely the damage done by a misunderstood grain.

**Step 1: how many orders?** Three ways of "counting the orders" do not all give the same result:

```sql
SELECT (SELECT COUNT(*) FROM orders) AS in_orders,
       (SELECT COUNT(*) FROM orders o JOIN order_lines l USING (order_id)) AS after_join,
       (SELECT COUNT(DISTINCT o.order_id) FROM orders o JOIN order_lines l USING (order_id)) AS after_join_distinct
```
<!--output-->
```text
 in_orders  after_join  after_join_distinct
     36395       83905                36395
```

**Step 2: average order value, by channel and by year.** We first build the grain "one row per order" in a CTE, then average:

```sql
WITH per_order AS (
  SELECT o.order_id, o.channel, strftime('%Y', o.order_date) AS year, SUM(l.amount) AS order_value
  FROM orders o JOIN order_lines l USING (order_id) GROUP BY o.order_id)
SELECT year, channel, COUNT(*) AS order_count, ROUND(AVG(order_value), 2) AS average_order
FROM per_order GROUP BY year, channel ORDER BY year, channel
```
<!--output-->
```text
year channel  order_count  average_order
2023    Shop         5916         100.34
2023  Social         1230          99.90
2023 Website         4272          98.89
2024    Shop         5617          99.37
2024  Social         1301          98.99
2024 Website         5113          98.28
2025    Shop         5442         103.08
2025  Social         1426         102.44
2025 Website         6078         101.63
```

**Step 3: the same calculation, wrong.** Averaging the lines directly gives a completely different number:

```sql
SELECT ROUND(AVG(l.amount), 2) AS average_amount_per_line,
       ROUND(SUM(l.amount) / COUNT(DISTINCT o.order_id), 2) AS average_order
FROM orders o JOIN order_lines l USING (order_id)
```
<!--output-->
```text
 average_amount_per_line  average_order
                   43.54         100.38
```

> **Reading the result.** The three counts are **36,395** (orders), **83,905** (after the join: lines) and **36,395** (after the join, counting distinct orders): the join multiplies the number of rows by 2.3, and only the `DISTINCT` gives the right result. The average order value is remarkably **stable**: between \$98 and \$103 in the nine year × channel combinations. The only visible jump is that of 2025 (about +3%, from \$99 to \$102 on average), which matches the **3% price increase of January 1, 2025** (a truth built into the data): apart from the price increase, revenue growth comes from the **number of orders**, not from their value. Step 3 contrasts the **average amount per line** (\$43.54) with the average order value (\$100.38): the first average answers "how much does one line of a receipt bring in?", the second "how much does a customer spend each time?". Both are right, provided you know which one you are quoting.
>
> **Your turn.** Why is the average amount per line (\$43.54) higher than the average catalog price (\$35.88)? (Hint: look at `quantity` and `unit_price`, then at `discount_pct`, which pulls the other way.)

### Application 3.5 — Returns: how many, from where, why (sections 3.2 and 3.4)

**Goal.** Quantify the returns for the owner: which reasons, which channels, which categories?

**Step 1: the reasons for returns by channel** (the first six):

```sql
SELECT r.reason, o.channel, COUNT(*) AS n
FROM returns r JOIN order_lines l USING (line_id) JOIN orders o USING (order_id)
GROUP BY r.reason, o.channel ORDER BY n DESC LIMIT 6
```
<!--output-->
```text
       reason channel    n
   Wrong item Website 1000
 Changed mind Website  970
       Defect Website  572
   Wrong item    Shop  382
Late delivery Website  377
 Changed mind    Shop  373
```

**Step 2: the return rate by channel, then by category**, over the three years (the left join keeps the lines without a return):

```sql
SELECT 'channel' AS axis, o.channel AS level, COUNT(*) AS lines, COUNT(r.return_id) AS returns,
       ROUND(100.0 * COUNT(r.return_id) / COUNT(*), 1) AS rate_pct
FROM order_lines l JOIN orders o USING (order_id) LEFT JOIN returns r ON r.line_id = l.line_id
GROUP BY o.channel
UNION ALL
SELECT 'category', p.category, COUNT(*), COUNT(r.return_id), ROUND(100.0 * COUNT(r.return_id) / COUNT(*), 1)
FROM order_lines l JOIN products p USING (product_id) LEFT JOIN returns r ON r.line_id = l.line_id
GROUP BY p.category
```
<!--output-->
```text
    axis      level  lines  returns  rate_pct
 channel       Shop  39362     1211       3.1
 channel     Social   9071      605       6.7
 channel    Website  35472     3186       9.0
category       Bath  10347      629       6.1
category   Cookware  14750      907       6.1
category      Décor  16575     1001       6.0
category     Garden  14977      922       6.2
category       Home  14596      855       5.9
category Stationery  12660      688       5.4
```

> **Reading the result.** The top three combinations are all on the **website**: "wrong item" (1,000 returns), "changed mind" (970) and "defect" (572). The return rate **varies very little from one category to another** (from 5.4% for stationery to 6.2% for garden) but **a lot from one channel to another** (3.1% for the shop, 6.7% for social media, **9.0% for the website**, over the three years). So the problem of returns is a **channel** problem (distance selling, no way to see the item first), not a product one. The table shows it with numbers, which avoids blaming the suppliers too quickly.
>
> **Your turn.** Compute the amount refunded by category and its ratio to the category's revenue.

### Application 3.6 — Monthly change, running total and comparison with last year (section 3.3)

**Goal.** Produce the monthly dashboard that the owner will read at the start of each month: the month's revenue, the same month one year earlier, and the change.

**Step 1: compare with last year using `LAG(…, 12)`.** Since the months are consecutive, the same month of the previous year is 12 rows back:

```sql
WITH m AS (
  SELECT strftime('%Y-%m', o.order_date) AS month, SUM(l.amount) AS revenue
  FROM orders o JOIN order_lines l USING (order_id) GROUP BY month)
SELECT month, ROUND(revenue) AS revenue, ROUND(LAG(revenue, 12) OVER (ORDER BY month)) AS last_year,
       ROUND(100.0 * (revenue / LAG(revenue, 12) OVER (ORDER BY month) - 1), 1) AS yearly_change_pct
FROM m ORDER BY month DESC LIMIT 6
```
<!--output-->
```text
  month  revenue  last_year  yearly_change_pct
2025-12 183845.0   157304.0               16.9
2025-11 143892.0   131726.0                9.2
2025-10 120064.0   101693.0               18.1
2025-09 113453.0   101340.0               12.0
2025-08  89898.0    81188.0               10.7
2025-07 111221.0    93847.0               18.5
```

**Step 2: the running total since January, restarted every year.** `PARTITION BY` on the year restarts the running total. It is computed over **all** the months in a first step, and the filter on June and December only comes in afterwards (the trap of section 3.3.2: a `WHERE` placed at the same level as the window would deprive the running total of its months):

```sql
WITH m AS (
  SELECT strftime('%Y', o.order_date) AS year, strftime('%m', o.order_date) AS month, SUM(l.amount) AS revenue
  FROM orders o JOIN order_lines l USING (order_id) GROUP BY year, month),
running AS (SELECT *, SUM(revenue) OVER (PARTITION BY year ORDER BY month) AS running_total FROM m)
SELECT year, month, ROUND(revenue) AS revenue, ROUND(running_total) AS running_total
FROM running WHERE month IN ('06', '12') ORDER BY month, year
```
<!--output-->
```text
year month  revenue  running_total
2023    06  91604.0       490269.0
2024    06 103445.0       522363.0
2025    06 106930.0       562391.0
2023    12 157052.0      1138932.0
2024    12 157304.0      1189461.0
2025    12 183845.0      1324764.0
```

> **Reading the result.** Over the last six months of 2025, revenue is **9.2% to 18.5% higher than in the previous year**, depending on the month (+16.9% in December). The running totals at the end of June and at the end of December of each year (December's is the annual total: \$1,138,932, \$1,189,461, then \$1,324,764) show that the **second half of the year weighs more than the first** (in 2025, \$562,391 by the end of June against \$762,373 for the following six months), because of seasonality. Comparing months with last year (and not with the previous month) is the right way to **neutralize seasonality**.
>
> **Your turn.** Add a "rank of the month in the year" column with `RANK()` and find the best month of each year.

### Application 3.7 — Loyalty and cohorts (sections 3.3 and 3.4)

**Goal.** A **cohort** groups customers by the year of their **first order**; we then follow how many customers of each cohort remain active. It is the basic tool of loyalty analysis.

```sql
WITH first_order AS (SELECT customer_id, MIN(order_date) AS d1 FROM orders GROUP BY customer_id),
active AS (SELECT DISTINCT customer_id, strftime('%Y', order_date) AS yr FROM orders)
SELECT strftime('%Y', f.d1) AS cohort, COUNT(DISTINCT f.customer_id) AS customers,
       SUM(a.yr = '2023') AS active_2023, SUM(a.yr = '2024') AS active_2024, SUM(a.yr = '2025') AS active_2025
FROM first_order f JOIN active a USING (customer_id)
GROUP BY cohort ORDER BY cohort
```
<!--output-->
```text
cohort  customers  active_2023  active_2024  active_2025
  2023       3112         3112         2527         2502
  2024        952            0          952          631
  2025        742            0            0          742
```

> **Reading the result.** The "2023" cohort (3,112 customers whose first order falls in 2023) has **2,527 customers active in 2024** and **2,502 in 2025**: retention of about **81% and 80%**, remarkably stable from one year to the next. The 2024 cohort (952 customers) keeps 631 of them in 2025, or **66%**. Two cautions: (1) the "2023" cohort also contains customers who **signed up before 2023**, whose real first order may predate the database: this is called **left truncation**, and their loyalty is probably overestimated; (2) the 2025 cohort has not yet had time to come back. These limits are the rule in cohort analysis: **always ask yourself since when you have been observing**.
>
> **Your turn.** Express the retention rates as percentages of the cohort's size, and add the acquisition channel as a second axis.

### Application 3.8 — An RFM segmentation in SQL (sections 3.3 and 3.4)

**Goal.** **RFM** segmentation scores each customer on **R**ecency (days since the last order), **F**requency (number of orders) and **M**onetary value (total revenue), then groups the customers into meaningful segments. We compute it over the whole period, as of December 31, 2025.

**Step 1: the three measures per customer**, in a view:

```sql
CREATE VIEW v_rfm AS
SELECT o.customer_id,
       CAST(julianday('2025-12-31') - julianday(MAX(o.order_date)) AS INTEGER) AS recency_days,
       COUNT(DISTINCT o.order_id) AS frequency,
       ROUND(SUM(l.amount), 2) AS monetary
FROM orders o JOIN order_lines l USING (order_id)
GROUP BY o.customer_id
```

**Step 2: segments defined by readable thresholds.** The thresholds (90 and 365 days, 8 orders) are **business choices**, which we write out plainly:

```sql
SELECT CASE WHEN recency_days <= 90 AND frequency >= 8 THEN '1 champions'
            WHEN recency_days <= 90 THEN '2 active'
            WHEN recency_days <= 365 THEN '3 to win back'
            ELSE '4 dormant' END AS segment,
       COUNT(*) AS customers, ROUND(AVG(frequency), 1) AS avg_frequency, ROUND(SUM(monetary)) AS total_revenue
FROM v_rfm GROUP BY segment ORDER BY segment
```
<!--output-->
```text
      segment  customers  avg_frequency  total_revenue
  1 champions       1326           16.8      2240226.0
     2 active       1148            3.9       445610.0
3 to win back       1407            5.3       751237.0
    4 dormant        925            2.3       216084.0
```


> **Reading the result.** The **1,326 "champions"** (28% of the customers) bring in **2.24 million dollars**, or **61%** of the total revenue of the three years; the **925 "dormant"** ones (no order for more than a year) account for only 6%. The **check** is very simple here: the four segments add up to **4,806 customers** (all those in the view) and **\$3,653,157**, that is, exactly the revenue of the database: no customer is lost or counted twice. The thresholds are choices: another way of cutting (for example, quantiles with `NTILE`) would give other segments. A segmentation is a **decision tool**, not a truth.
>
> **Your turn.** Replace the thresholds with `NTILE(3)` on each measure, and observe why `NTILE` applied to frequency (very few distinct values) puts **identical** customers into different slices.

### Application 3.9 — Indexes and execution plans (section 3.5)

**Goal.** See an index change an execution plan, then find out that it is useless when the condition is badly written.

```python
def plan(query):
    return [row[3] for row in con.execute("EXPLAIN QUERY PLAN " + query)]

q_city = "SELECT COUNT(*) FROM customers WHERE city = 'City C'"
print("before:", plan(q_city))
con.execute("CREATE INDEX idx_customers_city ON customers(city)")
print("after:", plan(q_city))
print("with a function:", plan("SELECT COUNT(*) FROM customers WHERE UPPER(city) = 'CITY C'"))
print("prefix search:", plan("SELECT COUNT(*) FROM customers WHERE city LIKE 'City C%'"))
```
<!--output-->
```text
before: ['SCAN customers']
after: ['SEARCH customers USING COVERING INDEX idx_customers_city (city=?)']
with a function: ['SCAN customers USING COVERING INDEX idx_customers_city']
prefix search: ['SCAN customers USING COVERING INDEX idx_customers_city']
```

> **Reading the result.** Before the index, the database reads the whole `customers` table (`SCAN`). After, it does a **lookup through the index** (`SEARCH … USING COVERING INDEX`). On the other hand, applying `UPPER()` to the indexed column **keeps** the index from doing its job: we are back to a full scan (of the index, here), even though the index exists. For `LIKE 'City C%'`, SQLite does not do a direct lookup in the index either: its `LIKE` ignores case while the index respects it, which rules out using it for a prefix search. **Always read the plan**, do not assume it.
>
> **Your turn.** Create an index on `orders(channel, order_date)` and compare the plan of the query "website orders in December 2025" before and after.

## Exercises

### Exercise 3.1 ⭐ — High-margin products (section 3.1.2)

List the products in the "Home" category whose **margin rate** (margin divided by the selling price, as in the book) exceeds 55%, sorted by decreasing rate, with their price, their cost and their rate rounded to one decimal place. How many are there?

### Exercise 3.2 ⭐ — A compound condition (section 3.1.3)

How many orders on the "Social" channel used the `LOYALTY` code in December 2025? Write the date condition **without** `BETWEEN`.

### Exercise 3.3 ⭐⭐ — Peak hours (section 3.1.5)

Sort the orders into four time slots (morning before 12:00, midday from 12:00 to 14:00, afternoon from 14:00 to 18:00, evening from 18:00 on) with `CASE`, and count them. Which slot has the most orders? (The time is a text `HH:MM`: `substr(order_time, 1, 2)` gives the first two characters.)

### Exercise 3.4 ⭐⭐ — Why 0? (section 3.1.9)

To compute the share of orders with a promo code, a colleague writes `SELECT SUM(CASE WHEN promo_code <> '' THEN 1 ELSE 0 END) / COUNT(*) FROM orders` and gets 0. Explain, correct, and give the share as a percentage.

### Exercise 3.5 ⭐ — Revenue by city (section 3.2.2)

Compute the **2025** revenue of the five cities that bring in the most (you will have to join `customers`, `orders` and `order_lines`). Check that the revenues of **all** the cities add up to the 2025 total.

### Exercise 3.6 ⭐⭐ — Signed up but never ordered (section 3.2.3)

How many customers who signed up in **2024** have **never** placed an order? Give the answer with an anti-join, then with `NOT EXISTS`, and check that the two counts agree.

### Exercise 3.7 ⭐⭐ — Revenue that is too good to be true (section 3.2.6)

An intern matches the daily revenue of the `daily_activity` table with the orders: `SELECT SUM(d.revenue) FROM daily_activity d JOIN orders o ON o.order_date = d.date`. What does this query really compute? Compare it with the real revenue (`SELECT SUM(revenue) FROM daily_activity`), explain the gap, then correct the query to make the intended reconciliation: compare, **day by day**, the revenue in `daily_activity` with the revenue recomputed from the order lines. What is the largest gap?

### Exercise 3.8 ⭐⭐⭐ — Lost customers, by acquisition channel (section 3.2.7)

Among the customers active in 2024, how many did not order in 2025, by **acquisition channel**? Express this number as a percentage of each acquisition channel's customers active in 2024. Which channel keeps its customers best?

### Exercise 3.9 ⭐⭐ — The top three products per category (section 3.3.3)

For each category, give the **three products with the highest revenue in 2025** using `RANK()`. Why can there be more than three rows for a category? What would the result become with `ROW_NUMBER()`?

### Exercise 3.10 ⭐⭐ — The time to the second order (section 3.3.4)

For the customers who have placed at least two orders, compute the average time **between the first and the second order**, by acquisition channel. Do customers acquired through the shop reorder faster?

### Exercise 3.11 ⭐⭐⭐ — The best week (section 3.3.5)

With the `daily_activity` data, compute the **number of orders over seven rolling days** and find the three busiest rolling weeks. What time of year do they correspond to?

### Exercise 3.12 ⭐⭐ — An organization chart (section 3.4.5)

Consider a team of six people: the owner (no manager), two managers (shop and website, who report to the owner), two sales assistants (who report to the shop manager) and an order picker (who reports to the website manager). With a recursive CTE, display for each person their **level** in the hierarchy and their full **path**, for example "Owner > Shop manager > Sales assistant A".

### Exercise 3.13 ⭐⭐ — Changing dialects (section 3.6)

Translate into SQL Server, then into Oracle, the query "the five most expensive products" and the query "order date + 7 days" (the `order_date` column is a `DATE`). Then check the first one in DuckDB, which can be run here, by reading the file `products.csv`.

### Exercise 3.14 ⭐⭐⭐ — Subquery or window? (sections 3.5.1 and 3.5.2)

For each category, list the most expensive product with a **correlated subquery**, then with a **window function**. Check that both versions give the same result, and compare their execution plans (`EXPLAIN QUERY PLAN`). Which one do you prefer, and why?

## Solutions

### Solution 3.1

```sql
SELECT product_name, selling_price, purchase_cost,
       ROUND(100.0 * (selling_price - purchase_cost) / selling_price, 1) AS margin_rate
FROM products
WHERE category = 'Home' AND 100.0 * (selling_price - purchase_cost) / selling_price > 55
ORDER BY margin_rate DESC
```
<!--output-->
```text
   product_name  selling_price  purchase_cost  margin_rate
 Curtain modern           31.9          12.84         59.7
     Box rustic           50.9          21.14         58.5
    Lamp modern          126.9          53.39         57.9
  Cushion matte           50.9          21.55         57.7
Étagère compact           33.9          15.21         55.1
```

Five home products exceed a 55% margin rate. Since SQLite tolerates the alias in the `WHERE`, we could have written `margin_rate > 55`, but this is **not portable** (section 3.1.7): we repeat the expression. Multiplying by `100.0` (and not `100`) is not necessary here, because `selling_price` is a decimal; it is a reflex of caution.

### Solution 3.2

```sql
SELECT COUNT(*) AS order_count
FROM orders
WHERE channel = 'Social' AND promo_code = 'LOYALTY'
  AND order_date >= '2025-12-01' AND order_date < '2026-01-01'
```
<!--output-->
```text
 order_count
          13
```

Thirteen orders. The **strict** upper bound (`< '2026-01-01'`) is better than a `BETWEEN … AND '2025-12-31'`: it stays correct if the column contains a time one day (trap 3 of section 3.1.9).

### Solution 3.3

```sql
SELECT CASE WHEN CAST(substr(order_time, 1, 2) AS INTEGER) < 12 THEN '1 morning'
            WHEN CAST(substr(order_time, 1, 2) AS INTEGER) < 14 THEN '2 midday'
            WHEN CAST(substr(order_time, 1, 2) AS INTEGER) < 18 THEN '3 afternoon'
            ELSE '4 evening' END AS slot, COUNT(*) AS n
FROM orders GROUP BY slot ORDER BY slot
```
<!--output-->
```text
       slot     n
  1 morning  3830
   2 midday  5819
3 afternoon 17012
  4 evening  9734
```

The **afternoon** has the most orders (17,012 out of 36,395, or 47%), ahead of the evening (9,734); the morning is the quietest slot (3,830). We numbered the slots ("1 morning", "2 midday"...) so that the alphabetical `ORDER BY` follows the order of the day. Careful: the slots do not have the same length (four hours in the afternoon, two at midday), so the raw comparison favors the long slots. Per hour, the afternoon is still first (about 4,250 orders for each hour of the day), but midday (about 2,900) moves ahead of the evening (about 2,400 per hour from 18:00 to 22:00).

### Solution 3.4

The sum `SUM(CASE … THEN 1 ELSE 0 END)` is an **integer**, and so is `COUNT(*)`: SQLite does an **integer division** (5,743 / 36,395 = 0.157..., truncated to 0). The correction forces a decimal division:

```sql
SELECT ROUND(100.0 * SUM(CASE WHEN promo_code <> '' THEN 1 ELSE 0 END) / COUNT(*), 1) AS share_with_code_pct
FROM orders
```
<!--output-->
```text
 share_with_code_pct
                15.8
```

The share of orders with a promo code is **15.8%**. Notice that this is the same number as for the discounted **lines** seen in 3.1.9: this is no surprise, since the discount applies to the whole order.

### Solution 3.5

```sql
WITH rev AS (
  SELECT c.city, SUM(l.amount) AS revenue
  FROM customers c JOIN orders o USING (customer_id) JOIN order_lines l USING (order_id)
  WHERE o.order_date >= '2025-01-01' GROUP BY c.city)
SELECT city, ROUND(revenue) AS revenue_2025, (SELECT ROUND(SUM(revenue)) FROM rev) AS total_all_cities
FROM rev ORDER BY revenue DESC LIMIT 5
```
<!--output-->
```text
  city  revenue_2025  total_all_cities
City A      184324.0         1324764.0
City B      164880.0         1324764.0
City C      121696.0         1324764.0
City D      116870.0         1324764.0
City E      102757.0         1324764.0
```

The five cities are A, B, C, D and E (\$184,324, \$164,880, \$121,696, \$116,870 and \$102,757), and the total of all the cities is **\$1,324,764**, that is, exactly the 2025 revenue of the other sections: the join neither lost nor duplicated any rows.

### Solution 3.6

```sql
SELECT COUNT(*) AS with_anti_join
FROM customers c LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE strftime('%Y', c.signup_date) = '2024' AND o.order_id IS NULL;

SELECT COUNT(*) AS with_not_exists
FROM customers c
WHERE strftime('%Y', c.signup_date) = '2024'
  AND NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id)
```
<!--output-->
```text
 with_anti_join
            154

 with_not_exists
             154
```

Both queries return **154 customers**: out of the **666 customers who signed up in 2024**, 154 (23%, nearly one in four) have never ordered. Here the filter on the signup date is on the **left** table, so it can stay in the `WHERE` without any trap (it is a filter on the final rows, not on the matches).

### Solution 3.7

The intern's query **joins** `daily_activity` (one day = one row) with `orders` (several rows per day): each day's revenue is copied as many times as the day has orders. To compare:

```sql
SELECT (SELECT ROUND(SUM(revenue)) FROM daily_activity) AS real_revenue,
       (SELECT ROUND(SUM(d.revenue)) FROM daily_activity d JOIN orders o ON o.order_date = d.date) AS revenue_after_join
```
<!--output-->
```text
 real_revenue  revenue_after_join
    3653157.0         138730005.0
```

The real revenue is \$3,653,157; the join announces **\$138,730,005**, or **38 times** too much, since each day has more than thirty orders on average (and the days with high revenue have even more). To reconcile the two sources correctly, we **aggregate before joining**, at the grain of the day:

```sql
WITH computed AS (
  SELECT o.order_date AS day, SUM(l.amount) AS revenue_lines
  FROM orders o JOIN order_lines l USING (order_id) GROUP BY o.order_date)
SELECT COUNT(*) AS days, ROUND(MAX(ABS(d.revenue - computed.revenue_lines)), 2) AS max_gap
FROM daily_activity d JOIN computed ON computed.day = d.date
```
<!--output-->
```text
 days  max_gap
 1096      0.0
```

The largest gap is **zero** (\$0.00) over the 1,096 days: the summary table `daily_activity` is perfectly consistent with the detail of the lines. This is exactly the reconciliation check we make between a dashboard and its sources.

### Solution 3.8

```sql
WITH active24 AS (SELECT DISTINCT customer_id FROM orders WHERE order_date >= '2024-01-01' AND order_date < '2025-01-01'),
lost AS (SELECT customer_id FROM active24 EXCEPT SELECT customer_id FROM orders WHERE order_date >= '2025-01-01')
SELECT c.acquisition_channel, COUNT(*) AS active_2024,
       SUM(x.customer_id IS NOT NULL) AS lost,
       ROUND(100.0 * SUM(x.customer_id IS NOT NULL) / COUNT(*), 1) AS loss_rate_pct
FROM active24 a JOIN customers c USING (customer_id) LEFT JOIN lost x USING (customer_id)
GROUP BY c.acquisition_channel ORDER BY loss_rate_pct
```
<!--output-->
```text
acquisition_channel  active_2024  lost  loss_rate_pct
             Social          412    66           16.0
               Shop         1720   328           19.1
            Website         1347   257           19.1
```

In this sample, the customers acquired through **social media** are the best kept: **16.0%** of them (66 out of 412) did not order again in 2025, against **19.1%** for the shop (328 out of 1,720) and for the website (257 out of 1,347). The gap is three points; yet on 412 customers, the statistical uncertainty of a rate of about 17% is around **± 3.6 points** (at 95%): the difference is therefore **not demonstrated**. A cautious conclusion: the acquisition channel hardly predicts loyalty (the statistical tests of Volume III of this series give the means to decide). Notice the trick `SUM(x.customer_id IS NOT NULL)`: after a left join, a `customer_id` that is not null means "lost customer".

### Solution 3.9

```sql
WITH rev AS (
  SELECT p.category, p.product_name, SUM(l.amount) AS revenue
  FROM order_lines l JOIN orders o USING (order_id) JOIN products p USING (product_id)
  WHERE o.order_date >= '2025-01-01' GROUP BY p.product_id),
r AS (SELECT *, RANK() OVER (PARTITION BY category ORDER BY revenue DESC) AS rnk FROM rev)
SELECT category, product_name, ROUND(revenue) AS revenue, rnk FROM r WHERE rnk <= 3 ORDER BY category, rnk
```
<!--output-->
```text
  category        product_name  revenue  rnk
      Bath   Herbal tea nordic  12433.0    1
      Bath     Incense compact  11279.0    2
      Bath     Bathrobe modern  10527.0    3
  Cookware     Saucepan nordic  25842.0    1
  Cookware         Bowl modern  21628.0    2
  Cookware       Teapot rustic  20885.0    3
     Décor     Figurine rustic  31316.0    1
     Décor Taper holder rustic  24527.0    2
     Décor          Vase matte  20436.0    3
    Garden   Deck chair nordic  66012.0    1
    Garden       Lantern matte  47447.0    2
    Garden     Flowerpot matte  46421.0    3
      Home        Basket matte  43955.0    1
      Home       Cushion matte  29856.0    2
      Home         Lamp modern  28665.0    3
Stationery       Binder rustic   7274.0    1
Stationery     Calendar modern   5968.0    2
Stationery     Notebook nordic   5595.0    3
```

The result has as many rows as there are products in the first three ranks: **more than three** if two products have **exactly** the same revenue (that is the nature of `RANK`, which keeps ties). Here, revenues in dollars are decimal numbers that are almost always different, and we get **three rows per category**, 18 in all (the situation of section 3.3.3, where ties appeared for **whole-number quantities**, does not occur). With `ROW_NUMBER()`, we would **always** have three rows per category, with any ties broken arbitrarily: good for "exactly three", bad for "all the winners". Rankings in dollars and in quantities do not always agree: the best product in quantity is not necessarily the one that brings in the most (an expensive item often sells less).

### Solution 3.10

```sql
WITH ranked AS (
  SELECT c.acquisition_channel, o.customer_id, o.order_date,
         ROW_NUMBER() OVER (PARTITION BY o.customer_id ORDER BY o.order_date, o.order_id) AS n
  FROM orders o JOIN customers c USING (customer_id)),
pairs AS (
  SELECT a.acquisition_channel, julianday(b.order_date) - julianday(a.order_date) AS delay
  FROM ranked a JOIN ranked b ON a.customer_id = b.customer_id AND a.n = 1 AND b.n = 2)
SELECT acquisition_channel, COUNT(*) AS customers, ROUND(AVG(delay), 1) AS average_delay_days
FROM pairs GROUP BY acquisition_channel
```
<!--output-->
```text
acquisition_channel  customers  average_delay_days
               Shop       1958               146.2
             Social        460               145.6
            Website       1555               151.1
```

Customers acquired through the shop reorder after **146 days** on average, those from social media after 146 days, those from the website after **151 days**: the gap is small (five days out of nearly five months), so no, customers from the shop do not reorder noticeably faster. We numbered each customer's orders with `ROW_NUMBER`, then **self-joined** rank 1 with rank 2. This time is computed only on the customers who **reordered** (3,973 customers out of 4,806): the others, who have not reordered (yet), are left out (**survivorship bias**: the true average time is longer).

### Solution 3.11

```sql
WITH d AS (
  SELECT date, SUM(order_count) OVER (ORDER BY date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS over_7_days,
         ROW_NUMBER() OVER (ORDER BY date) AS rn
  FROM daily_activity)
SELECT date AS end_of_window, over_7_days FROM d WHERE rn >= 7 ORDER BY over_7_days DESC LIMIT 3
```
<!--output-->
```text
end_of_window  over_7_days
   2025-12-04          451
   2025-12-02          450
   2025-12-26          446
```

The three busiest seven-day windows end **on December 4, December 2 and December 26, 2025** (451, 450 and 446 orders). The first two overlap: they describe one and the same peak, from Black Friday (November 28) to the beginning of December. The third is Christmas week. All are therefore at the **end of the year**, the season of promotions and holidays. The filter `rn >= 7` removes the first six days, for which the window is incomplete (the trap of section 3.3.5).

### Solution 3.12

```sql
WITH RECURSIVE team(id, name, manager) AS (VALUES
       (1, 'Owner', NULL), (2, 'Shop manager', 1), (3, 'Sales assistant A', 2),
       (4, 'Sales assistant B', 2), (5, 'Website manager', 1), (6, 'Order picker', 5)),
chain(id, name, level, path) AS (
  SELECT id, name, 0, name FROM team WHERE manager IS NULL
  UNION ALL
  SELECT t.id, t.name, c.level + 1, c.path || ' > ' || t.name FROM team t JOIN chain c ON t.manager = c.id)
SELECT level, path FROM chain ORDER BY path
```
<!--output-->
```text
 level                                     path
     0                                    Owner
     1                     Owner > Shop manager
     2 Owner > Shop manager > Sales assistant A
     2 Owner > Shop manager > Sales assistant B
     1                  Owner > Website manager
     2   Owner > Website manager > Order picker
```

The initial part selects the root (the owner, at level 0); at each round, the recursive part adds the people whose manager has just been found, increasing the level and extending the path by concatenation (`||`). We sort by `path` to get the reading order of the chart. The recursion stops by itself, when nobody is left whose manager has just been found.

### Solution 3.13

```sql
-- SQL Server: not run
SELECT TOP 5 product_name, selling_price FROM products ORDER BY selling_price DESC;
SELECT DATEADD(day, 7, order_date) AS date_plus_7 FROM orders;

-- Oracle: not run
SELECT product_name, selling_price FROM products ORDER BY selling_price DESC FETCH FIRST 5 ROWS ONLY;
SELECT order_date + 7 AS date_plus_7 FROM orders;
```

And the check of the first one in DuckDB, from the original file:

```python
import duckdb
res = duckdb.sql(f"SELECT product_name, selling_price FROM read_csv('{os.environ['DATA']}/products.csv') ORDER BY selling_price DESC LIMIT 5").df()
print(res.to_string(index=False))
```
<!--output-->
```text
     product_name  selling_price
Deck chair nordic          152.9
      Lamp modern          126.9
    Lantern matte          117.9
  Étagère compact          105.9
     Basket matte          104.9
```

DuckDB returns the same five products as the SQLite query of section 3.1.4 (the deck chair at \$152.90 first). The SQL Server and Oracle versions are **not run**: they follow the vendors' documentation; test them on your version.

### Solution 3.14

```sql
SELECT p.category, p.product_name, p.selling_price FROM products p
WHERE p.selling_price = (SELECT MAX(q.selling_price) FROM products q WHERE q.category = p.category)
ORDER BY p.category;

SELECT category, product_name, selling_price FROM (
  SELECT category, product_name, selling_price, RANK() OVER (PARTITION BY category ORDER BY selling_price DESC) AS rnk
  FROM products) WHERE rnk = 1 ORDER BY category
```
<!--output-->
```text
  category      product_name  selling_price
      Bath Herbal tea nordic           68.9
  Cookware   Saucepan nordic           57.9
     Décor      Clock nordic           96.9
    Garden Deck chair nordic          152.9
      Home       Lamp modern          126.9
Stationery Pencil case matte           21.9

  category      product_name  selling_price
      Bath Herbal tea nordic           68.9
  Cookware   Saucepan nordic           57.9
     Décor      Clock nordic           96.9
    Garden Deck chair nordic          152.9
      Home       Lamp modern          126.9
Stationery Pencil case matte           21.9
```

Both queries return the same six rows (you can check this by comparing them with `EXCEPT` in both directions: no difference). Here are the plans:

```python
corr = "SELECT p.category FROM products p WHERE p.selling_price = (SELECT MAX(q.selling_price) FROM products q WHERE q.category = p.category)"
win = "SELECT category FROM (SELECT category, RANK() OVER (PARTITION BY category ORDER BY selling_price DESC) AS rnk FROM products) WHERE rnk = 1"
for name, q in (("correlated", corr), ("window", win)):
    print(name, plan(q))
```
<!--output-->
```text
correlated ['SCAN p', 'CORRELATED SCALAR SUBQUERY 1', 'SEARCH q']
window ['CO-ROUTINE (subquery-1)', 'CO-ROUTINE (subquery-3)', 'SCAN products', 'USE TEMP B-TREE FOR ORDER BY', 'SCAN (subquery-3)', 'SCAN (subquery-1)']
```

The correlated version **goes back to** the `products` table for each product (the plan shows a `CORRELATED SCALAR SUBQUERY`); the window version makes **a single pass** with a sort. On 120 products the difference is invisible; on millions of rows, it can be considerable. I prefer the window: it is more **readable** (the logic "rank within the category, keep rank 1" can be read directly), usually **faster** at scale, and more **flexible** (keep the top three, compare with the median, and so on).



---

# Chapter 4: Python and R for Analysis — exercises and applications

> 🧭 **How to use this chapter.** The **applications** are small guided studies on the shop's data: read the question, try it, then compare with the code and the reading we suggest. The **exercises** (⭐ easy, ⭐⭐ medium, ⭐⭐⭐ hard) each refer to a section of the book; their **solutions** are at the end. Each block of code is short and can be run as it is. Everything is **simulated**: the shop does not exist. The chapter is **self-contained**: it reloads its data and libraries.


## Applications

### Application 4.1 — First contact with the orders (sections 4.1.2 to 4.1.4)

**Goal.** Read a table with pandas, look at it, slice it. **Question.** What period do the orders cover, how many different customers placed an order, and how many orders are there per year?

**Step 1: read and look.** We read `orders.csv`, specifying the date column.

```python
orders = pd.read_csv("data/orders.csv", parse_dates=["order_date"])
print(orders.shape)
print(orders["order_date"].min().date(), orders["order_date"].max().date())
print(orders["customer_id"].nunique())
```
<!--output-->
```text
(36395, 7)
2023-01-01 2025-12-31
4806
```

**Step 2: count by year.** We extract the year from the date with `dt.year`, then count and sort by year.

```python
print(orders["order_date"].dt.year.value_counts().sort_index())
```
<!--output-->
```text
order_date
2023    11418
2024    12031
2025    12946
Name: count, dtype: int64
```

**Step 3: select.** The first three website orders, with only three columns.

```python
print(orders.loc[orders["channel"] == "Website", ["order_id", "order_date", "promo_code"]].head(3))
```
<!--output-->
```text
    order_id order_date promo_code
0          1 2023-01-01        NaN
8          9 2023-01-01    LOYALTY
10        11 2023-01-01        NaN
```

**Reading the result.** The table has 36,395 orders, from January 1, 2023 to December 31, 2025, placed by 4,806 different customers (out of 6,000 signed up: not all of them ordered during the period). The number of orders per year goes from 11,418 to 12,031, then 12,946, or about +5% then +8%. The row numbers 0, 8, and 10 shown to the left of the website orders are a reminder that `.loc` keeps the **labels** of the original table.

### Application 4.2 — Returns (sections 4.1.5 to 4.1.7)

**Goal.** Filter, count, spot missing values. **Question.** What are the reasons for returns, and how many returns reach \$100?

**Step 1: read and summarize.** `describe` gives the statistics of the refund amount column.

```python
returns = pd.read_csv("data/returns.csv", parse_dates=["return_date"])
print(returns["refund_amount"].describe().round(1))
print(returns.isna().sum().sum())
```
<!--output-->
```text
count    5002.0
mean       44.2
std        39.9
min         2.3
25%        18.9
50%        32.9
75%        56.6
max       472.5
Name: refund_amount, dtype: float64
0
```

**Step 2: the reasons.** The proportion of each reason, as a percentage.

```python
print((returns["reason"].value_counts(normalize=True) * 100).round(1))
```
<!--output-->
```text
reason
Wrong item        31.4
Changed mind      30.3
Defect            18.2
Late delivery     12.1
Another reason     8.0
Name: proportion, dtype: float64
```

**Step 3: filter.** Returns of \$100 or more, then those of \$100 or more **and** caused by a defect.

```python
large = returns[returns["refund_amount"] >= 100]
print(len(large), len(large[large["reason"] == "Defect"]))
```
<!--output-->
```text
437 83
```

**Reading the result.** The 5,002 returns have no missing values. A return refunds \$44.20 on average, but the **median** is \$32.90 and the maximum \$472.50: a few large refunds pull the mean upward (the sign of a skewed distribution, seen in 1.1). "Wrong item" (31.4%) and "Changed mind" (30.3%) account for six returns out of ten; product defects make up only 18.2%. In all, 437 returns reach or exceed \$100, 83 of them because of a defect.

### Application 4.3 — The same work in R (section 4.2)

**Goal.** Translate applications 4.1 and 4.2 into the tidyverse, and check that the numbers agree. **Step 1: the orders.** The number of rows, the number of distinct customers, the orders per year.

```r
orders <- read_csv("data/orders.csv", show_col_types = FALSE)
cat(nrow(orders), n_distinct(orders$customer_id), "\n")
by_year <- orders |> count(year = year(order_date))
by_year
```
<!--output-->
```text
36395 4806 
# A tibble: 3 × 2
   year     n
  <dbl> <int>
1  2023 11418
2  2024 12031
3  2025 12946
```

**Step 2: the returns.** The reasons as percentages, and the number of returns of at least \$100.

```r
returns <- read_csv("data/returns.csv", show_col_types = FALSE)
reasons <- returns |> count(reason, sort = TRUE) |> mutate(pct = round(100 * n / sum(n), 1))
reasons
cat(sum(returns$refund_amount >= 100), "\n")
```
<!--output-->
```text
# A tibble: 5 × 3
  reason             n   pct
  <chr>          <int> <dbl>
1 Wrong item      1571  31.4
2 Changed mind    1518  30.3
3 Defect           908  18.2
4 Late delivery    605  12.1
5 Another reason   400   8  
437 
```

**Step 3: check.** Do the two languages give the same counts? The hidden block writes the pandas results and compares them; its verdict appears below.


```text
identical to the pandas result: TRUE 
identical to the pandas result: TRUE 
```

**Reading the result.** The two languages give the same counts (36,395 rows, 4,806 customers, the same numbers per year, 437 returns of at least \$100). Note two differences in form: `count(year = year(order_date))` creates the variable **inside** `count`, and R calls the column of counts `n`.

### Application 4.4 — Putting the register export back in order (section 4.3.1)

**Goal.** Turn a file made to be read by a human into a usable table, and **reconcile** it. **Question.** What is the week's revenue by category, and what are the five best-selling items?

**Step 1: read, skipping the titles.** Everything is read as text (the stray lines prevent any conversion).

```python
raw = pd.read_csv("data/register_export_raw.csv", sep=";", encoding="cp1252", skiprows=3)
print(raw.shape)
```
<!--output-->
```text
(285, 8)
```

**Step 2: remove the stray lines and convert.**

```python
register = raw[raw["Ticket no."].notna() & (raw["Ticket no."] != "Ticket no.")].copy()
register["Date"] = pd.to_datetime(register["Date"], format="%d/%m/%Y")
for col in ["Qty", "Unit price", "Amount"]:
    register[col] = pd.to_numeric(register[col].str.replace(",", "."))
register["Amount"] = register["Amount"].fillna((register["Qty"] * register["Unit price"]).round(2))
register["Category"] = register["Category"].str.capitalize()
register["Item"] = register["Item"].str.capitalize()
print(len(register), round(register["Amount"].sum(), 2))
```
<!--output-->
```text
280 11564.09
```

**Step 3: answer the question.**

```python
print(register.groupby("Category")["Amount"].sum().round(2).sort_values(ascending=False))
print(register.groupby("Item")["Qty"].sum().sort_values(ascending=False).head(5))
```
<!--output-->
```text
Category
Home          3033.93
Décor         2882.50
Cookware      2441.00
Garden        1482.25
Bath          1114.11
Stationery     610.30
Name: Amount, dtype: float64
Item
Candle nordic     16
Bath oil matte    15
Frame modern      11
Bowl modern       11
Lamp modern       11
Name: Qty, dtype: int64
```

**Step 4: reconcile.** The file's total is \$11,561.47: where does the gap come from?

```python
file_total = float(raw.iloc[-1]["Amount"].replace(",", "."))
print(round(register["Amount"].sum() - file_total, 2))
```
<!--output-->
```text
2.62
```

**Reading the result.** On the 280 sales kept, the rebuilt revenue is \$11,564.09, which is \$2.62 more than the file's total: this is the 5% discount on a line whose amount was missing (see 4.3.1). By category, home products come first (\$3,033.93), ahead of décor (\$2,882.50) and cookware (\$2,441.00); stationery comes last (\$610.30). The best-selling item is the nordic candle (16 units), ahead of the matte bath oil (15).

### Application 4.5 — Joins and margin by product (sections 4.3.2 and 4.3.3)

**Goal.** Link three tables and compute margins. **Question.** Which five product names bring in the largest total **margin**, and does the margin rate depend on the channel?

**Step 1: build the sales table.** Lines, orders, and products, with `validate` to guarantee that no row is multiplied.

```python
lines = pd.read_csv("data/order_lines.csv")
products = pd.read_csv("data/products.csv")
sales = (lines.merge(orders, on="order_id", validate="m:1")
              .merge(products[["product_id", "product_name", "category", "purchase_cost"]], on="product_id", validate="m:1"))
print(len(lines), len(sales))
```
<!--output-->
```text
83905 83905
```

**Step 2: the margin of each line.** Margin = amount paid − quantity × purchase cost.

```python
sales["margin"] = sales["amount"] - sales["quantity"] * sales["purchase_cost"]
top = sales.groupby("product_name")["margin"].sum().sort_values(ascending=False).head(5)
print(top.round(0))
```
<!--output-->
```text
product_name
Deck chair nordic    96041.0
Planter modern       73806.0
Figurine rustic      68237.0
Lantern matte        59265.0
Lamp modern          58435.0
Name: margin, dtype: float64
```

**Step 3: the margin by channel.**

```python
by_channel = sales.groupby("channel")[["margin", "amount"]].sum()
print((by_channel["margin"] / by_channel["amount"] * 100).round(1))
```
<!--output-->
```text
channel
Shop       47.4
Social     47.3
Website    47.4
dtype: float64
```

**Reading the result.** The join keeps the 83,905 rows: none was multiplied. The five product names with the largest total margin are the nordic deck chair (\$96,041), the modern planter (\$73,806), the rustic figurine (\$68,237), the matte lantern (\$59,265), and the modern lamp (\$58,435); three of them are garden items. Be careful: the catalog has 120 products for 60 names, so each total combines **two** products with the same name; to rank the products themselves, you would group by `product_id`. The **margin rate** (margin divided by the amount) is the same in all three channels (47.3% to 47.4%): the channel changes the volume, not the rate.

### Application 4.6 — Reshaping: each channel's revenue, month by month (section 4.3.4)

**Goal.** Go from long to wide format and back, then compute a share. **Question.** What share of 2025 monthly revenue does the website represent, and in which month is it highest?

**Step 1: the wide format.** A month × channel table for 2025.

```python
s25 = sales[sales["order_date"].dt.year == 2025].assign(month=lambda d: d["order_date"].dt.month)
wide = s25.pivot_table(index="month", columns="channel", values="amount", aggfunc="sum").round(0)
print(wide.head(3))
```
<!--output-->
```text
channel     Shop  Social  Website
month                            
1        38882.0  8938.0  41358.0
2        33079.0  5479.0  34084.0
3        39039.0  8440.0  42308.0
```

**Step 2: the website's share.**

```python
website_share = (wide["Website"] / wide.sum(axis=1) * 100).round(1)
print(website_share.idxmax(), website_share.max(), website_share.idxmin(), website_share.min())
```
<!--output-->
```text
9 49.0 8 41.5
```

**Step 3: back to long format**, as a chart would require.

```python
long = wide.reset_index().melt(id_vars="month", var_name="channel", value_name="revenue")
print(long.shape)
print(long.head(2))
```
<!--output-->
```text
(36, 3)
   month channel  revenue
0      1    Shop  38882.0
1      2    Shop  33079.0
```

**Step 4: in R**, with `pivot_wider` then `pivot_longer`.

```r
sales_r <- read_csv("data/order_lines.csv", show_col_types = FALSE) |>
  left_join(read_csv("data/orders.csv", show_col_types = FALSE), by = "order_id")
wide_r <- sales_r |> filter(year(order_date) == 2025) |> group_by(month = month(order_date), channel) |>
  summarise(revenue = round(sum(amount)), .groups = "drop") |> pivot_wider(names_from = channel, values_from = revenue)
long_r <- pivot_longer(wide_r, -month, names_to = "channel", values_to = "revenue")
cat(dim(long_r), "\n")
```
<!--output-->
```text
36 3 
```


```text
identical to the pandas result: TRUE 
```

**Reading the result.** In January 2025, the shop brings in \$38,882, social media \$8,938, and the website \$41,358. The website's share is highest in September (49.0%) and lowest in August (41.5%). The long format has 36 rows (12 months × 3 channels), and the R version, with `pivot_wider` then `pivot_longer`, gives an identical table.

### Application 4.7 — The Monday table, as a function (sections 4.3.5 and 4.3.6)

**Goal.** Write a function that, from **today's date**, produces the table for the week **that has just ended**, and that refuses to answer if the week is not complete. **Question.** What does it return on Monday, November 10, 2025? And on Monday, January 5, 2026?

**Step 1: sales by ISO week.**

```python
iso = sales["order_date"].dt.isocalendar()
sales = sales.assign(iso_year=iso["year"].astype(int), week=iso["week"].astype(int))
weekly = sales.groupby(["iso_year", "week", "channel"], as_index=False)["amount"].sum()
```

**Step 2: the completed week, for a given date.** We go back seven days, read the ISO year and week, and check that the data run through the Sunday.

```python
def completed_week(date):
    d = pd.Timestamp(date) - pd.Timedelta(days=7)
    iso = d.isocalendar()
    sunday = d + pd.Timedelta(days=6 - d.weekday())
    if sales["order_date"].max() < sunday:
        raise ValueError(f"week {iso.year}-W{iso.week:02d} incomplete: the data stop on {sales['order_date'].max().date()}")
    return int(iso.year), int(iso.week)
```

**Step 3: the table.** We reuse the book's `monday_table` function (4.3.6), repeated here.

```python
def monday_table(week, year):
    cur = weekly[(weekly.iso_year == year) & (weekly.week == week)].set_index("channel")["amount"]
    pre = weekly[(weekly.iso_year == year - 1) & (weekly.week == week)].set_index("channel")["amount"]
    t = pd.DataFrame({"this_week": cur, "same_week_last_year": pre})
    t.loc["Total"] = t.sum()
    t["change_pct"] = (t["this_week"] / t["same_week_last_year"] - 1) * 100
    return t.round(1)

year, week = completed_week("2025-11-10")
print(year, week)
print(monday_table(week, year))
```
<!--output-->
```text
2025 45
         this_week  same_week_last_year  change_pct
channel                                            
Shop       11561.5              12783.9        -9.6
Social      4581.9               2856.3        60.4
Website    14096.7              12089.2        16.6
Total      30240.0              27729.4         9.1
```

**Step 4: the edge case.**

```python
try:
    completed_week("2026-01-05")
except ValueError as e:
    print("refused:", e)
```
<!--output-->
```text
refused: week 2026-W01 incomplete: the data stop on 2025-12-31
```

**Reading the result.** On Monday, November 10, 2025, the function returns week 45 of 2025 and the same table as the book's. On Monday, January 5, 2026, it **refuses**: ISO week 2026-W01, from December 29 to January 4, is known only up to December 31. A function that refuses is better than a function that delivers, without saying so, a table based on an incomplete week.

### Application 4.8 — A reproducible notebook (section 4.4)

**Goal.** Build a notebook with a program, run it in a fresh kernel, check that it reproduces itself, then introduce a hidden state and detect it. **Question.** Does the "orders by channel" notebook give the same result twice in a row?

**Step 1: the cells.**

```python
cells = [
    ("md", "# Orders by channel"),
    ("code", "import pandas as pd\no = pd.read_csv('data/orders.csv')"),
    ("code", "res = o['channel'].value_counts().sort_index()\nprint(res.to_dict())"),
]
```

**Step 2: run twice, compare.**

```python
nb_a, err_a = T.run_notebook(cells, os.getcwd())
nb_b, err_b = T.run_notebook(cells, os.getcwd())
print(T.text_outputs(nb_a)[-1])
print(T.text_outputs(nb_a) == T.text_outputs(nb_b), err_a, err_b)
```
<!--output-->
```text
{'Shop': 16975, 'Social': 3957, 'Website': 15463}
True None None
```

**Step 3: a hidden state.** We add a cell that uses a variable defined **further down**. Run from top to bottom in a fresh kernel, it fails.

```python
cells_bug = cells[:2] + [("code", "print(len(o) * factor)"), ("code", "factor = 2")]
_, error = T.run_notebook(cells_bug, os.getcwd())
print(error)
```
<!--output-->
```text
NameError: name 'factor' is not defined
```

**Reading the result.** The notebook gives the same result twice (16,975 orders in the shop, 3,957 on social media, 15,463 on the website) and without an error: this is the basic reproducibility test. The version in which the variable is defined **after** it is used fails with a `NameError` in a fresh kernel. In a session where the last cell had already been run, the error would have gone unnoticed: this is the hidden state of 4.4.2.

### Application 4.9 — A chart with ggplot2 (section 4.5)

**Goal.** Produce a readable chart with three layers. **Question.** How does weekly revenue in 2025 compare with 2024, channel by channel?

**Step 1: prepare the data (long format).**

```r
by_week <- sales_r |> mutate(iso_year = isoyear(order_date), week = isoweek(order_date)) |>
  filter(iso_year %in% c(2024, 2025), week <= 52) |>
  group_by(iso_year, week, channel) |> summarise(revenue = sum(amount) / 1000, .groups = "drop")
cat(nrow(by_week), "\n")
```
<!--output-->
```text
312 
```

**Step 2: the chart.** One facet per channel, one color per year.

```r
g <- ggplot(by_week, aes(x = week, y = revenue, color = factor(iso_year))) +
  geom_line(linewidth = 0.8) +
  facet_wrap(~channel, ncol = 1, scales = "free_y") +
  scale_color_manual(values = c("2024" = "#898781", "2025" = "#2a78d6")) +
  labs(x = "ISO week", y = "$ thousand", color = NULL) +
  theme_minimal(base_size = 10) + theme(legend.position = "top")
ggsave("figures/ch04-c-weekly.png", g, width = 7.5, height = 5.2, dpi = 200)
```

![Weekly revenue by channel (in thousands of dollars), 2025 against 2024. Note that the vertical scale differs from one facet to another.](figures/ch04-c-weekly.png)

**Step 3: count the winning weeks.** In how many weeks out of 52 is 2025 ahead of 2024, channel by channel?

```r
by_week |> pivot_wider(names_from = iso_year, values_from = revenue) |>
  group_by(channel) |> summarise(weeks_2025_ahead = sum(`2025` > `2024`))
```
<!--output-->
```text
# A tibble: 3 × 2
  channel weeks_2025_ahead
  <chr>              <int>
1 Shop                  22
2 Social                28
3 Website               44
```

**Reading the result.** The year 2025 is ahead of 2024 in 44 weeks out of 52 on the website, 28 on social media, and only 22 in the shop: week by week, we find the annual diagnosis of 4.3.2 again (the website's share rises, the shop's share falls). The vertical scale is free (`scales = "free_y"`): it shows the shape of each curve, but you must not compare the height of one facet with that of another.

### Application 4.10 — polars and NumPy (section 4.6)

**Goal.** Redo one calculation with polars (in lazy mode) and another with NumPy, and compare them with pandas. **Question.** How many orders fall in each amount band (under \$50, \$50 to \$150, over \$150)?

**Step 1: with polars, in lazy mode.**

```python
import polars as pl
pl.Config.set_tbl_formatting("MARKDOWN")
pl.Config.set_tbl_hide_dataframe_shape(True)
order_values_pl = (pl.scan_csv("data/order_lines.csv").group_by("order_id").agg(order_value=pl.col("amount").sum())
                   .with_columns(band=pl.when(pl.col("order_value") < 50).then(pl.lit("1: under $50"))
                                 .when(pl.col("order_value") <= 150).then(pl.lit("2: $50 to $150")).otherwise(pl.lit("3: over $150")))
                   .group_by("band").agg(orders=pl.len()).sort("band").collect())
print(order_values_pl)
```
<!--output-->
```text
| band           | orders |
| ---            | ---    |
| str            | u32    |
|----------------|--------|
| 1: under $50   | 10874  |
| 2: $50 to $150 | 17990  |
| 3: over $150   | 7531   |
```

**Step 2: with NumPy and pandas**, using the vectorized "if".

```python
order_value = lines.groupby("order_id")["amount"].sum().to_numpy()
band = np.where(order_value < 50, "1", np.where(order_value <= 150, "2", "3"))
counts = pd.Series(band).value_counts().sort_index()
print(counts.to_dict(), (counts.to_numpy() == order_values_pl["orders"].to_numpy()).all())
```
<!--output-->
```text
{'1': 10874, '2': 17990, '3': 7531} True
```

**Reading the result.** The two calculations give the same counts: 10,874 orders under \$50 (30%), 17,990 from \$50 to \$150 (49%), and 7,531 over \$150 (21%). The lazy mode of polars ran nothing before `collect()`; NumPy's vectorized "if" replaces a loop over 36,395 orders.

## Exercises

### Exercise 4.1 ⭐ — Types and reading (section 4.1.3)

Read `customers.csv` **without**, then **with** the argument `parse_dates=["signup_date"]`. What is the type of `signup_date` in each case? How many customers signed up in 2024? What is the median birth year?

### Exercise 4.2 ⭐ — `.loc` versus `.iloc` (section 4.1.4)

On the `orders` table, how many rows do `orders.loc[0:4]` and `orders.iloc[0:4]` return? Explain the difference. Then filter with `web = orders.loc[orders["channel"] == "Website"]`: what does `web.iloc[0]["order_id"]` return?

### Exercise 4.3 ⭐ — Combined filters (section 4.1.5)

How many orders were placed **on the website**, **in 2024**, with **home delivery** **and** a promo code filled in? Write the filter with Boolean conditions, then with `query`, and check that the two counts are equal.

### Exercise 4.4 ⭐⭐ — Computed columns (section 4.1.6)

In `order_lines.csv`, add the column `discount_usd` (the discount amount of each line, in dollars). What share of the lines has a discount? What is the total amount of the discounts granted over three years?

### Exercise 4.5 ⭐ — Missing values and counts (section 4.1.7)

In `orders`, what proportion of orders has **no** promo code, channel by channel? Replace the missing values with "none" and check that the counts by code add up to the number of orders.

### Exercise 4.6 ⭐ — Translating into the tidyverse (section 4.2)

Write in R, with the pipe: the **three cities** with the most customers who signed up **before 2023** (use `customers.csv`). Then write the pandas version and compare.

### Exercise 4.7 ⭐⭐ — Average order value by channel and by year (section 4.3.2)

Compute the **average order value** (revenue divided by the number of orders) for each channel and each year, then the **change** in the average order value between 2023 and 2025. Has the average order value changed noticeably?

### Exercise 4.8 ⭐⭐ — Return rate by delivery mode (section 4.3.3)

By linking `order_lines`, `orders`, and `returns`, compute the **return rate** (share of lines returned) by **delivery mode**. How do you explain it? Check that the joins did not change the number of rows.

### Exercise 4.9 ⭐⭐ — Wide and long (section 4.3.4)

Build the **category × quarter** table of 2025 revenue (wide format), then its long format, and compute the **share of each quarter** in the annual revenue of each category. Which category is the most concentrated in the fourth quarter?

### Exercise 4.10 ⭐⭐ — Moving average (section 4.3.5)

In `daily_activity.csv`, compute a **28-day** moving average of the number of orders. On what date is it highest? Why does the 7-day moving average give a different date?

### Exercise 4.11 ⭐⭐⭐ — Hidden state (section 4.4)

A notebook contains four cells: (1) `x = 10`, (2) `y = x * 2`, (3) `x = 100`, (4) `print(y)`. What value does the last cell display when the notebook is run **from top to bottom**? And if you run (1), (2), (3), then **run (2) again** before running (4)? Check with `run_notebook`.

### Exercise 4.12 ⭐⭐⭐ — Calendar year versus ISO year (sections 4.3.5 and 4.3.6)

How many orders have an **ISO year different** from their calendar year? Give the dates concerned and their revenue. What would happen if you grouped by (calendar year, ISO week) to build the Monday table?

### Exercise 4.13 ⭐⭐ — polars (section 4.6)

With polars in lazy mode, compute, for each channel, the **number of distinct customers** who placed an order in 2025, and compare with pandas.

## Solutions

### Solution 4.1

```python
cu_text = pd.read_csv("data/customers.csv")
cu_dates = pd.read_csv("data/customers.csv", parse_dates=["signup_date"])
print(cu_text["signup_date"].dtype, cu_dates["signup_date"].dtype)
print((cu_dates["signup_date"].dt.year == 2024).sum(), cu_dates["birth_year"].median())
```
<!--output-->
```text
str datetime64[us]
666 1982.0
```

Without `parse_dates`, `signup_date` is text (`str`); with it, it is a date (`datetime64`). 666 customers signed up in 2024: this count is direct with a real date (`dt.year`). The median birth year is 1982, which means a median age of about 43 in 2025.

### Solution 4.2

```python
ords = pd.read_csv("data/orders.csv")
print(len(ords.loc[0:4]), len(ords.iloc[0:4]))
print(ords.loc[ords["channel"] == "Website"].iloc[0]["order_id"])
```
<!--output-->
```text
5 4
1
```

`loc[0:4]` returns **5** rows (labels 0 to 4, end included), `iloc[0:4]` returns **4** (positions 0 to 3, end excluded). The first website order is number 1: `.iloc[0]` counts from the first row **of the filtered result**, not of the original table.

### Solution 4.3

```python
od = pd.read_csv("data/orders.csv", parse_dates=["order_date"])
c1 = od[(od["channel"] == "Website") & (od["order_date"].dt.year == 2024) & (od["delivery_mode"] == "Home delivery") & od["promo_code"].notna()]
c2 = od.query("channel == 'Website' and order_date.dt.year == 2024 and delivery_mode == 'Home delivery' and promo_code.notna()")
print(len(c1), len(c2))
```
<!--output-->
```text
463 463
```

Both versions give 463 orders. The Boolean version is wordier but works everywhere; `query` is more readable when there are many conditions.

### Solution 4.4

```python
ln = pd.read_csv("data/order_lines.csv")
ln["discount_usd"] = ln["quantity"] * ln["unit_price"] * ln["discount_pct"] / 100
print(round((ln["discount_usd"] > 0).mean() * 100, 1), round(ln["discount_usd"].sum(), 2))
```
<!--output-->
```text
15.8 78316.07
```

15.8% of the lines have a discount, for a total of \$78,316.07 over three years, a little more than 2% of revenue (\$3,653,157, seen in 4.6.1).

### Solution 4.5

```python
codes = od["promo_code"].fillna("none")
print((od.assign(without=od["promo_code"].isna()).groupby("channel")["without"].mean() * 100).round(1).to_dict())
print(codes.value_counts().sum() == len(od))
```
<!--output-->
```text
{'Shop': 84.4, 'Social': 83.9, 'Website': 84.1}
True
```

The share of orders without a code is 84.4% in the shop, 83.9% on social media, and 84.1% on the website: it does not depend on the channel. The counts by code do add up to the number of orders (`True`): `fillna` did not lose any row.

### Solution 4.6

```r
cu <- read_csv("data/customers.csv", show_col_types = FALSE)
top_cities <- cu |> filter(signup_date < as.Date("2023-01-01")) |> count(city, sort = TRUE) |> head(3)
top_cities
```
<!--output-->
```text
# A tibble: 3 × 2
  city       n
  <chr>  <int>
1 City A   579
2 City B   497
3 City C   417
```

```python
cu_py = pd.read_csv("data/customers.csv", parse_dates=["signup_date"])
print(cu_py[cu_py["signup_date"] < "2023-01-01"]["city"].value_counts().head(3).reset_index())
```
<!--output-->
```text
     city  count
0  City A    579
1  City B    497
2  City C    417
```


```text
identical to the pandas result: TRUE 
```

The three cities are City A (579 customers), City B (497), and City C (417), in R as in pandas; only the name of the count column differs (`n` in R, `count` in pandas).

### Solution 4.7

```python
ln2 = pd.read_csv("data/order_lines.csv")
s = ln2.merge(od, on="order_id", validate="m:1").assign(year=lambda d: d["order_date"].dt.year)
t = s.groupby(["channel", "year"]).agg(revenue=("amount", "sum"), n=("order_id", "nunique"))
average_order = (t["revenue"] / t["n"]).unstack().round(1)
print(average_order)
print(((average_order[2025] / average_order[2023] - 1) * 100).round(1).to_dict())
```
<!--output-->
```text
year      2023  2024   2025
channel                    
Shop     100.3  99.4  103.1
Social    99.9  99.0  102.4
Website   98.9  98.3  101.6
{'Shop': 2.8, 'Social': 2.5, 'Website': 2.7}
```

The average order value is about \$98 to \$100 in all three channels in 2023 and 2024, and \$101.60 to \$103.10 in 2025: +2.8% in the shop, +2.5% on social media, +2.7% on the website. The change is modest, and matches the 3% price increase of January 1, 2025 (built-in truth): orders have not changed in nature, prices went up.

### Solution 4.8

```python
rt = pd.read_csv("data/returns.csv")
w = ln2.merge(od[["order_id", "delivery_mode", "channel"]], on="order_id", validate="m:1").assign(returned=lambda d: d["line_id"].isin(rt["line_id"]))
print(len(ln2) == len(w))
print((w.groupby("delivery_mode")["returned"].mean() * 100).round(1).to_dict())
print(pd.crosstab(w["delivery_mode"], w["channel"]).to_string())
print((w.pivot_table(index="delivery_mode", columns="channel", values="returned") * 100).round(1).to_string())
```
<!--output-->
```text
True
{'Home delivery': 8.5, 'Pickup point': 8.7, 'Store pickup': 3.4}
channel         Shop  Social  Website
delivery_mode                        
Home delivery      0    4949    19728
Pickup point       0    3483    13249
Store pickup   39362     639     2495
channel        Shop  Social  Website
delivery_mode                       
Home delivery   NaN     6.5      9.0
Pickup point    NaN     6.9      9.2
Store pickup    3.1     6.9      8.0
```

The number of rows is unchanged (`True`). The return rate is 8.5% for home delivery, 8.7% for pickup points, and 3.4% for store pickup. Be careful not to conclude that store pickup "prevents" returns: store pickup is almost exclusively a purchase **in the shop** (39,362 lines out of 42,496), and it is the **channel** that explains the gap (3.1% in the shop, see 4.3.3). Within a given channel (last table), the delivery modes look alike: from 6.5% to 6.9% on social media, from 8.0% to 9.2% on the website. This is an example of a **composition** effect.

### Solution 4.9

```python
pr = pd.read_csv("data/products.csv")
s25 = s[s["year"] == 2025].merge(pr[["product_id", "category"]], on="product_id", validate="m:1")
s25 = s25.assign(quarter=s25["order_date"].dt.quarter)
wide9 = s25.pivot_table(index="category", columns="quarter", values="amount", aggfunc="sum")
share = (wide9.div(wide9.sum(axis=1), axis=0) * 100).round(1)
print(share)
print(share[4].idxmax(), share[4].max())
```
<!--output-->
```text
quarter        1     2     3     4
category                          
Bath        23.4  22.1  17.7  36.8
Cookware    23.0  22.5  18.1  36.3
Décor       21.3  19.7  17.0  42.0
Garden       8.4  29.0  40.5  22.0
Home        24.0  21.6  17.2  37.2
Stationery  21.6  22.3  20.9  35.2
Décor 42.0
```

```python
long9 = wide9.reset_index().melt(id_vars="category", var_name="quarter", value_name="revenue")
print(long9.shape, long9.groupby("quarter")["revenue"].sum().round(0).to_dict())
```
<!--output-->
```text
(24, 3) {1: 251609.0, 2: 310783.0, 3: 314572.0, 4: 447800.0}
```

Décor is the category most concentrated in the fourth quarter (42.0% of its annual revenue), against 35% to 37% for the other categories except garden; garden is the exception: 40.5% in the third quarter and only 22.0% in the fourth. The long format has 24 rows (6 categories × 4 quarters), and the quarterly totals are \$251,609, \$310,783, \$314,572, and \$447,800.

### Solution 4.10

```python
dy = pd.read_csv("data/daily_activity.csv", parse_dates=["date"])
dy["m28"] = dy["order_count"].rolling(28).mean()
dy["m7"] = dy["order_count"].rolling(7).mean()
print(dy.loc[dy["m28"].idxmax(), "date"].date(), round(dy["m28"].max(), 1))
print(dy.loc[dy["m7"].idxmax(), "date"].date(), round(dy["m7"].max(), 1))
```
<!--output-->
```text
2025-12-25 61.4
2025-12-04 64.4
```

The 28-day moving average is highest on December 25, 2025 (61.4 orders per day over the last 28 days), and the 7-day one on December 4, 2025 (64.4). The shorter the window, the more sensitive its maximum is to an isolated peak; the long window measures the underlying trend.

### Solution 4.11

```python
A, B, C, D = ("code", "x = 10"), ("code", "y = x * 2"), ("code", "x = 100"), ("code", "print(y)")
top_down, _ = T.run_notebook([A, B, C, D], os.getcwd())
out_of_order, _ = T.run_notebook([A, B, C, B, D], os.getcwd())
print(T.text_outputs(top_down)[-1], T.text_outputs(out_of_order)[-1])
```
<!--output-->
```text
20 200
```

From top to bottom, the last cell displays **20**: `y` was computed when `x` was 10, and does not update when `x` changes. If you run (2) again after (3), `y` is recomputed with `x = 100`, and the last cell displays **200**. So the same document gives 20 or 200 depending on the order in which you clicked: this is hidden state.

### Solution 4.12

```python
ord_iso = od.assign(iso_y=od["order_date"].dt.isocalendar()["year"].astype(int), cal_y=od["order_date"].dt.year)
gap = ord_iso[ord_iso["iso_y"] != ord_iso["cal_y"]]
print(len(gap), sorted(gap["order_date"].dt.date.astype(str).unique()))
gap_revenue = ln2[ln2["order_id"].isin(gap["order_id"])]["amount"].sum()
print(round(gap_revenue, 2))
```
<!--output-->
```text
254 ['2023-01-01', '2024-12-30', '2024-12-31', '2025-12-29', '2025-12-30', '2025-12-31']
22186.07
```

254 orders have an ISO year different from their calendar year: those of January 1, 2023 (a Sunday, which belongs to week 52 of 2022), of December 30 and 31, 2024 (week 1 of 2025), and of December 29, 30, and 31, 2025 (week 1 of 2026), for \$22,186.07 of revenue. If you grouped by (calendar year, ISO week), December 30 and 31, 2024 would be filed under "2024, week 1" with the first days of January **2024**: a single group would bring together days a year apart, and the Monday table for week 1 would be wrong.

### Solution 4.13

```python
res13 = (pl.scan_csv("data/orders.csv", try_parse_dates=True)
         .filter(pl.col("order_date").dt.year() == 2025)
         .group_by("channel").agg(customers=pl.col("customer_id").n_unique()).sort("channel").collect())
pd13 = od[od["order_date"].dt.year == 2025].groupby("channel")["customer_id"].nunique().sort_index()
print(res13)
print((res13["customers"].to_numpy() == pd13.to_numpy()).all())
```
<!--output-->
```text
| channel | customers |
| ---     | ---       |
| str     | u32       |
|---------|-----------|
| Shop    | 2731      |
| Social  | 1139      |
| Website | 2844      |
True
```

In 2025, 2,731 distinct customers ordered in the shop, 1,139 on social media, and 2,844 on the website; polars and pandas agree (`True`). The sum (6,714) exceeds the 6,000 customers in the database: the same customer can order through several channels, which is why you cannot add up distinct customers across channels.


---

# Chapter 5: Data Types, Data Collection, and Survey Design — exercises and applications

> 🧭 **This workbook chapter** goes with chapter 5 of the book. It contains **eight guided applications** (small studies that you redo on the shop's data) and **twelve exercises** of increasing difficulty (⭐ by hand, ⭐⭐ calculation then code, ⭐⭐⭐ a more open study), all with solutions. Applications 5.7 and 5.8 use the book's **local mini-server** (section 5.5): no outside network access.

```python
import sys, io, time, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import requests
import tools_ch05 as O

T = O.load()
cust, orders, lines, prod, ret, days, survey = (T[k] for k in ["customers", "orders", "lines", "products", "returns", "days", "survey"])
inv = O.invited(orders, cust)
survey_u, straight = O.clean_survey(survey)
print(len(cust), len(orders), len(lines), len(inv), len(survey), len(survey_u))
```
<!--output-->
```text
6000 36395 83905 3875 958 931
```

## Applications

### Application 5.1 — A table's identity card (sections 5.1 and 5.2)

**Goal.** Write a function that describes any table: rows, columns, type, number of distinct values, share of empty cells. It is the first thing to do with an unknown file.

**Step 1 — the function.** For each column: type, number of distinct values, and share of empty cells.

```python
def profile(d):
    return pd.DataFrame({"type": d.dtypes.astype(str), "distinct": d.nunique(), "empty %": (100 * d.isna().mean()).round(1)})
print(profile(orders).to_string())
```
<!--output-->
```text
                         type  distinct  empty %
order_id                int64     36395      0.0
order_date     datetime64[us]      1096      0.0
order_time                str       840      0.0
customer_id             int64      4806      0.0
channel                   str         3      0.0
delivery_mode             str         3      0.0
promo_code                str         3     84.2
```

**Step 2 — find the grain and the key.** A column whose values are all distinct is a **candidate key**. Check this for each table.

```python
for name, d in [("customers", cust), ("orders", orders), ("lines", lines), ("returns", ret), ("products", prod)]:
    keys = [c for c in d.columns if d[c].is_unique]
    print(f"{name:10s} {len(d):>6d} rows; columns with unique values: {keys}")
```
<!--output-->
```text
customers    6000 rows; columns with unique values: ['customer_id']
orders      36395 rows; columns with unique values: ['order_id']
lines       83905 rows; columns with unique values: ['line_id']
returns      5002 rows; columns with unique values: ['return_id', 'line_id']
products      120 rows; columns with unique values: ['product_id']
```

**Step 3 — candidates for the categorical type.** Text columns with few categories are worth converting: you save memory and avoid typos.

```python
for name, d in [("orders", orders), ("customers", cust), ("survey", survey)]:
    cand = [c for c in d.columns if str(d[c].dtype) in ("str", "object", "string") and d[c].nunique() <= 20]
    print(name, "->", cand)
```
<!--output-->
```text
orders -> ['channel', 'delivery_mode', 'promo_code']
customers -> ['city', 'acquisition_channel']
survey -> ['channel', 'age_band', 'comment']
```

**Reading the result.** Each of the shop's tables has a unique key (`customer_id`, `order_id`, `line_id`, `return_id`, `product_id`); in `returns`, `line_id` is unique too, because a line is returned only once; the `promo_code` column is 84% empty (these are the orders without a code, see 5.1.3) and `advice_satisfaction` is 59% empty (not applicable outside the Shop channel). In step 3, `comment` appears among the candidates only because our simulated texts repeat themselves: genuine free text is not a category. An identity card produced at reading time, and updated after each cleaning, is worth more than a hundred comments.

**Going further.** Add the minimum and maximum of the numeric columns and the dates to the card, and detect unexpected values (a negative quantity, a date in the future).

### Application 5.2 — Reading with the right types (section 5.1.3)

**Goal.** Measure what an automatic reading costs: memory used and wrong statistical types.

**Step 1 — raw reading, then declared reading.**

```python
raw = pd.read_csv("data/orders.csv")
typed = pd.read_csv("data/orders.csv", dtype={"channel": "category", "delivery_mode": "category", "promo_code": "category"}, parse_dates=["order_date"])
print(raw.dtypes.astype(str).to_dict()); print(typed.dtypes.astype(str).to_dict())
```
<!--output-->
```text
{'order_id': 'int64', 'order_date': 'str', 'order_time': 'str', 'customer_id': 'int64', 'channel': 'str', 'delivery_mode': 'str', 'promo_code': 'str'}
{'order_id': 'int64', 'order_date': 'datetime64[us]', 'order_time': 'str', 'customer_id': 'int64', 'channel': 'category', 'delivery_mode': 'category', 'promo_code': 'category'}
```

**Step 2 — memory used.**

```python
for name, d in [("raw", raw), ("declared", typed)]:
    print(name, round(d.memory_usage(deep=True).sum() / 1e6, 2), "MB")
```
<!--output-->
```text
raw 3.27 MB
declared 1.46 MB
```

**Step 3 — what a real date allows.** From a string, you can get the month only by cutting it up by hand; with a date, it is immediate. Count the orders per month in 2025.

```python
print(typed[typed["order_date"].dt.year == 2025].groupby(typed["order_date"].dt.month).size().to_string())
```
<!--output-->
```text
order_date
1      963
2      741
3      890
4      971
5     1021
6     1000
7      963
8      788
9     1097
10    1150
11    1509
12    1853
```

**Step 4 — an identifier is not for computing.** Show that a mean of identifiers "works" and means nothing.

```python
print("mean of customer_id:", round(cust["customer_id"].mean(), 1), "| middle of the range:", (cust["customer_id"].min() + cust["customer_id"].max()) / 2)
```
<!--output-->
```text
mean of customer_id: 3000.5 | middle of the range: 3000.5
```

**Reading the result.** Declaring the types reduces memory from 3.3 to 1.5 MB, makes the dates usable (12,946 orders in 2025, from 741 in February to 1,853 in December), and protects you from absurd operations. The gain in memory matters only for large tables; the gain in **meaning** always matters.

### Application 5.3 — The grain trap (section 5.1.4)

**Goal.** Correctly compute the average order value, the number of orders, and the number of customers by channel, from a joined table.

**Step 1 — the naive join.**

```python
j = lines.merge(orders[["order_id", "customer_id", "channel"]], on="order_id")
print(len(j), "rows; distinct orders:", j["order_id"].nunique(), "; distinct customers:", j["customer_id"].nunique())
print("mean amount per line:", round(j["amount"].mean(), 2))
```
<!--output-->
```text
83905 rows; distinct orders: 36395 ; distinct customers: 4806
mean amount per line: 43.54
```

**Step 2 — go back up to the right grain before computing.** Aggregate by order first, then compute the mean.

```python
order_values = j.groupby(["order_id", "channel"], as_index=False)["amount"].sum()
print(order_values.groupby("channel")["amount"].agg(orders="count", average_order="mean").round(1).to_string())
```
<!--output-->
```text
         orders  average_order
channel                       
Shop      16975          100.9
Social     3957          100.5
Website   15463           99.8
```

**Step 3 — the customer is another grain.** The mean revenue **per customer** is neither the order value nor the amount of a line: aggregate by customer.

```python
per_customer = j.groupby("customer_id")["amount"].sum()
print(f"${per_customer.mean():.1f} per customer (over 3 years); median: ${per_customer.median():.1f}")
```
<!--output-->
```text
$760.1 per customer (over 3 years); median: $474.0
```

**Reading the result.** The same file gives a "mean amount" of \$43.54 (per line), an average order value of \$100.38 (per order), and a mean revenue of \$760 per customer over three years: three correct answers to three different questions. The mean is higher than the median (\$474): a few big customers pull the mean up, as chapter 1 explains.

### Application 5.4 — Cleaning the survey and computing an NPS (sections 5.3.5 and 5.3.6)

**Goal.** Apply cleaning rules written in advance, then compute the NPS by channel with its confidence interval. Check that the conclusion holds up when the speed threshold changes.

**Step 1 — the three filters.**

```python
sl = (survey["overall_satisfaction"] == 5) & (survey["delivery_satisfaction"] == 5) & (survey["price_satisfaction"] == 5)
doubles = survey.duplicated(subset=[c for c in survey.columns if c != "response_id"])
print("duplicates:", int(doubles.sum()), "| three ratings of 5:", int(sl.sum()), "| of which in less than 25 s:", int((sl & (survey["response_time_s"] < 25)).sum()))
```
<!--output-->
```text
duplicates: 27 | three ratings of 5: 105 | of which in less than 25 s: 35
```

**Step 2 — NPS by channel, with its interval.**

```python
clean = survey_u[~straight]
rows_ = []
for c in ["Shop", "Website", "Social"]:
    d = clean[clean["channel"] == c]
    v, m = O.nps(d["recommend_0_10"])
    rows_.append((c, len(d), round(v, 1), f"[{v - m:.1f}, {v + m:.1f}]"))
print(pd.DataFrame(rows_, columns=["channel", "n", "NPS", "95% CI"]).to_string(index=False))
```
<!--output-->
```text
channel   n   NPS         95% CI
   Shop 369  -0.5    [-9.0, 7.9]
Website 416 -38.7 [-46.2, -31.2]
 Social 112 -23.2  [-38.1, -8.4]
```

**Step 3 — sensitivity to the speed threshold.** Vary the threshold (15, 25, 40 seconds) and look at the number of responses removed and the overall NPS.

```python
for threshold in (15, 25, 40):
    u, s = O.clean_survey(survey, fast_threshold=threshold)
    print(f"threshold {threshold:>2d} s: {int(s.sum()):>3d} removed; NPS {O.nps(u[~s]['recommend_0_10'])[0]:.1f}; satisfaction {u[~s]['overall_satisfaction'].mean():.3f}")
```
<!--output-->
```text
threshold 15 s:  19 removed; NPS -21.6; satisfaction 3.607
threshold 25 s:  34 removed; NPS -21.1; satisfaction 3.584
threshold 40 s:  43 removed; NPS -22.2; satisfaction 3.570
```

**Reading the result.** The three thresholds remove 19, 34, and 43 responses; the overall NPS varies from −22.2 to −21.1, without changing the conclusion. The Shop channel stands apart from the Website channel by its NPS, whereas the interval for Social, based on few responses, is wide. When a result does not depend on the threshold you choose, you can report it with a clear conscience; when it does, you must say so.

### Application 5.5 — Respondents against people invited: weighting (sections 5.3.3 and 5.3.4)

**Goal.** Compare the respondents with the invited population on several variables, then test the effect of **several** weightings on the mean satisfaction.

**Step 1 — comparison on what we know about the people invited.** We use the identified respondents.

```python
resp = survey_u.dropna(subset=["customer_id"]).astype({"customer_id": int}).merge(inv[["customer_id", "loyalty_card", "days_since", "city"]], on="customer_id")
print(f"loyalty card: invited {100 * inv['loyalty_card'].mean():.1f}% | respondents {100 * resp['loyalty_card'].mean():.1f}%")
print(f"recent (≤ 60 d): invited {100 * (inv['days_since'] <= 60).mean():.1f}% | respondents {100 * (resp['days_since'] <= 60).mean():.1f}%")
```
<!--output-->
```text
loyalty card: invited 35.6% | respondents 39.8%
recent (≤ 60 d): invited 54.0% | respondents 59.0%
```

**Step 2 — weighting by channel and age, then by loyalty and recency.** For the second one, we restrict ourselves to the identified respondents.

```python
def weighted_mean(d, pop, columns, y="overall_satisfaction"):
    p = pop.groupby(columns).size() / len(pop)
    q = d.groupby(columns).size() / len(d)
    w = d.join((p / q).rename("w"), on=columns)["w"]
    return np.average(d[y], weights=w)
inv["recent"] = (inv["days_since"] <= 60).astype(int); resp["recent"] = (resp["days_since"] <= 60).astype(int)
print("raw mean: all", round(survey_u["overall_satisfaction"].mean(), 3), "| identified", round(resp["overall_satisfaction"].mean(), 3))
print("weighted channel × age (all):", round(weighted_mean(survey_u, inv, ["channel", "age_band"]), 3), "| loyalty × recency (identified):", round(weighted_mean(resp, inv, ["loyalty_card", "recent"]), 3))
```
<!--output-->
```text
raw mean: all 3.636 | identified 3.622
weighted channel × age (all): 3.633 | loyalty × recency (identified): 3.611
```

**Step 3 — the built-in truth.**

```python
v = O.satisfaction_truth(inv, repetitions=200)
print({k: round(x, 3) for k, x in v.items() if k.startswith("sat")})
```
<!--output-->
```text
{'sat_population': 3.607, 'sat_respondents': 3.615}
```

**Reading the result.** Both weightings move the mean very little: from 3.636 to 3.633 for channel × age, from 3.622 to 3.611 for loyalty × recency; both stay close to the truth (3.607). The point of the recipe is not to produce spectacular gaps: it serves to **check that the conclusion does not depend on it**.

### Application 5.6 — Sampling designs and sample size (section 5.4)

**Goal.** Measure how the precision of an estimate varies with the sample size, and compare the designs.

**Step 1 — the reference population.**

```python
pop = O.spending_2025(orders, lines, cust)
print(f"{len(pop)} active customers; mean 2025 spending: ${pop['spend_2025'].mean():.1f}")
```
<!--output-->
```text
3875 active customers; mean 2025 spending: $341.9
```

**Step 2 — precision by sample size.** We compare simple random sampling for three sample sizes, with 300 repetitions each.

```python
res = {n: O.simulate_designs(pop, n=n, repetitions=300, seed=2)["simple_random"].std() for n in (100, 300, 900)}
print({n: round(float(s), 1) for n, s in res.items()}, "| ratio 100 → 900:", round(res[100] / res[900], 2))
```
<!--output-->
```text
{100: 33.4, 300: 18.6, 900: 10.6} | ratio 100 → 900: 3.14
```

**Step 3 — the four designs at equal size.**

```python
sim = O.simulate_designs(pop, n=300, repetitions=300, seed=2)
print(pd.DataFrame({"mean": sim.mean(), "standard deviation": sim.std()}).round(1).to_string())
```
<!--output-->
```text
                mean  standard deviation
simple_random  340.2                18.6
stratified     342.0                16.9
cluster        344.1                21.7
convenience    487.4                18.4
```

**Reading the result.** Multiplying the sample by nine divides the standard deviation by 3.14, close to $\sqrt 9=3$ (a little more than 3 is normal: 900 customers out of 3,875 is a sizable part of the population, and the finite population correction comes into play): precision grows as the **square root** of the size, so the **cost** of precision grows as its square. Stratified sampling is the most precise, and the convenience sample is biased by \$145: a larger sample would not correct it.

### Application 5.7 — A paginated, rate-limited API (section 5.5.2)

**Goal.** Write a client that retrieves the whole catalog despite the pagination and the rate limit, and checks it.

**Step 1 — start the local server.**

```python
server = O.MiniServer(prod, O.open_cities()).start()
url, key = server.url, {"X-API-Key": O.API_KEY}
print(requests.get(url + "/api/v1/products").status_code, requests.get(url + "/api/v1/products?page=1", headers=key).status_code)
```
<!--output-->
```text
401 200
```

**Step 2 — the client that resumes after a 429.** Wait for the delay indicated, then retry the same page, with a limit on the number of attempts so as not to loop forever.

```python
def read_api(per_page=20, max_tries=5):
    out, page, refusals = [], 1, 0
    while page:
        for attempt in range(max_tries):
            r = requests.get(url + "/api/v1/products", headers=key, params={"page": page, "per_page": per_page})
            if r.status_code != 429:
                break
            refusals += 1; time.sleep(int(r.headers["Retry-After"]))
        r.raise_for_status()
        body = r.json(); out += body["data"]; page = page + 1 if body["next"] else None
    return pd.DataFrame(out), refusals
api, refusals = read_api()
print(len(api), "products; at least one 429 refusal met:", refusals > 0)
```
<!--output-->
```text
120 products; at least one 429 refusal met: True
```

**Step 3 — use and check.** Compute the mean price by category from the API and compare it with the file.

```python
a = api.groupby("category")["selling_price"].mean().round(2); f = prod.groupby("category")["selling_price"].mean().round(2)
print(pd.DataFrame({"api": a, "file": f}).to_string()); print("identical:", bool((a == f).all()))
server.stop()
```
<!--output-->
```text
              api   file
category                
Bath        27.50  27.50
Cookware    34.75  34.75
Décor       38.05  38.05
Garden      51.75  51.75
Home        51.85  51.85
Stationery  11.35  11.35
identical: True
```

**Reading the result.** The client retrieves 120 products and meets at least one 429 refusal (the exact number depends on when the call is made, because the limit is measured in seconds); the mean prices by category are identical to those of the file. Without the retry loop, the program would have stopped at the first refusal; without `raise_for_status`, it would have failed further on with an obscure message, or taken an error message for data.

### Application 5.8 — Scraping a catalog politely (section 5.5.3)

**Goal.** Read the catalog pages while respecting `robots.txt`, extract the products, and build a reader that **withstands** a change of structure.

**Step 1 — the rules.**

```python
from urllib.robotparser import RobotFileParser
from bs4 import BeautifulSoup
server = O.MiniServer(prod, O.open_cities()).start(); url = server.url
rp = RobotFileParser(url + "/robots.txt"); rp.read()
print("catalog:", rp.can_fetch("*", url + "/catalog"), "| stock:", rp.can_fetch("*", url + "/private/stock"), "| delay:", rp.crawl_delay("*"))
```
<!--output-->
```text
catalog: True | stock: False | delay: 1
```

**Step 2 — a reader that knows two structures.** Version 1 uses `div.product`; version 2 uses `article.item`.

```python
def price(txt):
    return float(txt.replace("USD", "").replace("$", "").replace(",", "").strip())
def read(html):
    s = BeautifulSoup(html, "html.parser")
    v1 = [{"product_id": int(c["data-id"]), "selling_price": price(c.select_one(".price").text)} for c in s.select("div.product")]
    v2 = [{"product_id": int(c["id"][1:]), "selling_price": price(c.select_one(".rate").text)} for c in s.select("article.item")]
    return v1 or v2
print(len(read(requests.get(url + "/catalog?page=1").text)), len(read(requests.get(url + "/catalog-v2?page=1").text)))
```
<!--output-->
```text
10 10
```

**Step 3 — three pages of each version, with the requested delay, then a comparison.**

```python
def pages(path, n=3):
    out = []
    for p in range(1, n + 1):
        out += read(requests.get(url + path, params={"page": p}).text); time.sleep(rp.crawl_delay("*"))
    return pd.DataFrame(out).sort_values("product_id").reset_index(drop=True)
p1, p2 = pages("/catalog"), pages("/catalog-v2")
print(len(p1), len(p2), "| same products and prices in both versions:", bool(p1.equals(p2)))
server.stop()
```
<!--output-->
```text
30 30 | same products and prices in both versions: True
```

**Reading the result.** The tolerant reader handles both structures and finds the same 30 products and the same prices. It is still fragile: a third structure would return zero rows. The right protection is a **count check** (compare with the expected number) that stops the collection instead of letting an empty table through.

## Exercises

### Exercise 5.1 ⭐ — Classifying variables (section 5.1.1)

For each of the following variables, give the **family** (nominal, ordinal, discrete quantitative, continuous quantitative, binary, date/time, text, identifier) and the **level of measurement**: (a) the order number; (b) the day's average temperature; (c) the satisfaction rating from 1 to 5; (d) a customer's city; (e) the amount of a line; (f) the time of the order; (g) whether the customer has a loyalty card; (h) the number of lines in an order; (i) the age band; (j) the free-text comment.

### Exercise 5.2 ⭐ — Which summary for which variable? (section 5.1.2)

(1) In group A, all ten answers on a 1 to 5 scale are 3; in group B, there are five 1s and five 5s. Compute the mean and the median of each group and say what each summary hides. (2) On `survey.overall_satisfaction`, compute the mean, the median, and the share of "4 or 5" **by channel**, and explain which summary you would show the owner.

### Exercise 5.3 ⭐ — Reading without losing anything (section 5.1.3)

The text `"ref;price;date;ok\nA007;1 299,90;04/11/2025;Y\nB012;45,00;05/11/2025;N\n"` is read with no options. Predict the resulting types by hand, then write the reading that keeps `ref` as text, reads the price as a decimal number, the date as a day/month/year date, and `ok` as a boolean.

### Exercise 5.4 ⭐⭐ — How many orders per customer? (section 5.1.4)

(1) From the joined table `order_lines` × `orders`, compute in two ways the mean number of orders per customer who ordered: by counting the lines (wrong) and by counting the distinct orders (right). (2) Compute the average order value by channel with the right method and explain the gap with the mean per line.

### Exercise 5.5 ⭐ — Cross-checking two sources (section 5.2.2)

The `daily_activity` table gives the number of orders and the revenue for each day. Check that it is **consistent** with the `orders` and `order_lines` tables: same total number of orders, same revenue per day, one row per day of the period with no gap and no duplicate.

### Exercise 5.6 ⭐⭐ — Making a file more anonymous (section 5.2.3)

In the customers table, the share of customers who are **unique** on (`city`, `birth_year`, `acquisition_channel`, `loyalty_card`) is high. Group the birth year by **decade**, recompute the share of unique customers and the size of the smallest group, then propose a further grouping that brings the minimum size to at least 5 (**5-anonymity**). What precision is lost?

### Exercise 5.7 ⭐ — Weighting by hand, then with code (section 5.3.4)

Among the people invited, 70% are customers with a card and 30% without; among respondents, 80% have a card and 20% do not. Customers with a card answer 3.9 on average, and the others 3.2. (1) Compute the weights, the raw mean, and the weighted mean. (2) Redo the calculation with code on the `loyalty_card` variable of the shop's identified respondents, restoring the composition of the invited population.

### Exercise 5.8 ⭐⭐ — Assumption-free bounds, by channel (section 5.3.4)

For each channel, compute the response rate (distinct responses over people invited in the channel), the mean satisfaction of the respondents, and the **bounds** on the satisfaction of the population obtained with no assumption about the nonrespondents. Which channel has the narrowest bounds, and why?

### Exercise 5.9 ⭐⭐ — An NPS by hand, then on the file (section 5.3.6)

(1) Out of 80 responses, there are 28 promoters, 20 detractors, and 32 passives: compute the NPS, its standard error, and its 95% interval. (2) How many responses would it take, with these same proportions, for the half-width of the interval to be less than 5 points? (3) On the cleaned file, compute the NPS of customers aged 55 to 64 and say whether it can be told apart from that of customers under 25.

### Exercise 5.10 ⭐⭐ — How many respondents to detect a wording effect? (section 5.4.1)

Simulate a split-ballot in which wording B raises the mean rating by 0.2 point (ratings rounded from 1 to 5, standard deviation of 1). For sample sizes of 100, 200, 400, and 800 per version, estimate the **power** with 500 repetitions: the share of experiments in which the confidence interval of the difference excludes zero.

### Exercise 5.11 ⭐ — Sizing a survey (section 5.4.3)

(1) How many responses do you need to estimate a proportion to within ±4 points (conservative case $p=0.5$)? (2) And if you expect $p\approx0.2$? (3) Correct for a population of 3,875 customers. (4) With a response rate of 24%, how many invitations?

### Exercise 5.12 ⭐⭐⭐ — A robust client for a weekly collection (section 5.5)

Write a function `collect()` that reads the catalog through the API, **checks** the result (number of products, unique identifiers, strictly positive prices, agreement with the file `products.csv`), and raises an explicit error if there is a problem. Test it on the normal server, then on a **degraded** version of the server (which you build by giving it a catalog cut down to 100 products): the function must then report the gap.

## Solutions

### Solution 5.1

| Variable | Family | Level |
|---|---|---|
| (a) order number | identifier | nominal |
| (b) the day's average temperature | continuous quantitative | interval |
| (c) rating from 1 to 5 | ordinal qualitative | ordinal |
| (d) city | nominal qualitative | nominal |
| (e) amount of a line | continuous quantitative | ratio |
| (f) time of the order | time | interval |
| (g) loyalty card | binary | nominal |
| (h) number of lines in an order | discrete quantitative | ratio |
| (i) age band | ordinal qualitative | ordinal |
| (j) free-text comment | text | — |

The three common mistakes: classifying (a) as "quantitative" because it is made of digits; classifying (c) as "continuous quantitative"; believing that (b) is a ratio variable (the Celsius zero is a convention).

### Solution 5.2

(1) Group A: mean 3, median 3. Group B: mean $(5\times1+5\times5)/10=3$, median 3 (the median of ten values, five 1s then five 5s, is the mean of the 5th and 6th values, which is 3). The two summaries are identical and **hide everything**: A is an indifferent group, B a polarized one. Only the **distribution** tells the groups apart.

(2) By channel:

```python
g = survey_u.groupby("channel")["overall_satisfaction"]
print(pd.DataFrame({"mean": g.mean(), "median": g.median(), "share 4-5": g.apply(lambda s: (s >= 4).mean())}).round(3).to_string())
```
<!--output-->
```text
          mean  median  share 4-5
channel                          
Shop     3.951     4.0      0.681
Social   3.517     4.0      0.509
Website  3.386     3.0      0.447
```

The Shop ranks first on the mean (3.95) and on the share of favorable answers (68%); the median, which is too coarse, does not separate it from Social. The **share of 4 or 5** is the summary that speaks most clearly to the owner ("68% of the Shop channel's respondents say they are satisfied"), and it assumes nothing about the distance between categories. Add the full distribution in an appendix.

### Solution 5.3

Read with no options, the table gives: `ref` as text ("A007", "B012": no trap here, but a code `007` would have become 7), `price` as **text** (because of the space and the comma), `date` as text, `ok` as text.

```python
t = "ref;price;date;ok\nA007;1 299,90;04/11/2025;Y\nB012;45,00;05/11/2025;N\n"
d = pd.read_csv(io.StringIO(t), sep=";", dtype={"ref": "string"}, decimal=",", thousands=" ", parse_dates=["date"], date_format="%d/%m/%Y", true_values=["Y"], false_values=["N"])
print(d.dtypes.astype(str).to_dict()); print([str(x) for x in d.iloc[0]])
```
<!--output-->
```text
{'ref': 'string', 'price': 'float64', 'date': 'datetime64[us]', 'ok': 'bool'}
['A007', '1299.9', '2025-11-04 00:00:00', 'True']
```

### Solution 5.4

```python
mm = lines.merge(orders[["order_id", "customer_id", "channel"]], on="order_id")
wrong = len(mm) / mm["customer_id"].nunique()
right = mm["order_id"].nunique() / mm["customer_id"].nunique()
per_line = mm["amount"].mean()
avg_order = mm.groupby(["order_id", "channel"])["amount"].sum().groupby("channel").mean()
print(round(wrong, 2), round(right, 2), round(per_line, 1)); print(avg_order.round(1).to_dict())
```
<!--output-->
```text
17.46 7.57 43.5
{'Shop': 100.9, 'Social': 100.5, 'Website': 99.8}
```

Counting the lines gives 17.5 "orders" per customer instead of 7.6. The average order value by channel is \$100.90 (Shop), \$99.77 (Website), and \$100.52 (Social); the mean per line (\$43.54) is that of an item sold, not of a purchase: an order has 2.31 lines on average.

### Solution 5.5

```python
m5 = lines.merge(orders[["order_id", "order_date"]], on="order_id")
revenue = m5.groupby("order_date")["amount"].sum().reindex(days["date"], fill_value=0).round(2)
count = orders.groupby("order_date").size().reindex(days["date"], fill_value=0)
all_days = pd.date_range(days["date"].min(), days["date"].max())
print("total number of orders:", days["order_count"].sum() == len(orders), "| same revenue per day:", bool(np.allclose(revenue.values, days["revenue"].values)))
print("same count per day:", bool((count.values == days["order_count"].values).all()), "| one row per day:", days["date"].is_unique and len(days) == len(all_days))
```
<!--output-->
```text
total number of orders: True | same revenue per day: True
same count per day: True | one row per day: True
```

All four checks are true: the summary table is **consistent** with the detail. In practice, a summary table maintained by hand drifts away from the detail; the cross-check is the fastest way to see it.

### Solution 5.6

```python
cust["decade"] = cust["birth_year"] // 10 * 10
cust["band"] = np.where(cust["birth_year"] < 1960, 1950, cust["decade"])      # everyone born before 1960 together
for name, cols in (("exact year, with the city", ["city", "birth_year", "acquisition_channel", "loyalty_card"]), ("decade, with the city", ["city", "decade", "acquisition_channel", "loyalty_card"]),
                   ("decade, without the city", ["decade", "acquisition_channel", "loyalty_card"]), ("wider bands, without the city", ["band", "acquisition_channel", "loyalty_card"])):
    t = cust.groupby(cols)["customer_id"].transform("size")
    print(f"{name:30s}: {100 * (t == 1).mean():4.1f}% unique; smallest group: {int(t.min())}")
```
<!--output-->
```text
exact year, with the city     : 26.4% unique; smallest group: 1
decade, with the city         :  2.1% unique; smallest group: 1
decade, without the city      :  0.0% unique; smallest group: 3
wider bands, without the city :  0.0% unique; smallest group: 16
```

With the exact year, 26.4% of the customers are unique; with the **decade**, 2.1%; if we also remove the city, nobody is unique any longer, but the smallest group still has only 3 people (customers born before 1950 are rare). By **grouping everyone born before 1960**, the smallest group grows to 16 people: the threshold of 5 is met. We solved anonymity by **losing the city** and coarsening the age: a geographic analysis is no longer possible on the shared file. The trade-off between usefulness and protection is a choice to document.

### Solution 5.7

(1) Weights: with a card $0.70/0.80=0.875$; without a card $0.30/0.20=1.5$. Raw mean: $0.8\times3.9+0.2\times3.2=3.76$; weighted: $0.7\times3.9+0.3\times3.2=3.69$. Weighting removes the 0.07 point due to the overrepresentation of customers with a card.

(2) On the data:

```python
resp7 = survey_u.dropna(subset=["customer_id"]).astype({"customer_id": int}).merge(inv[["customer_id", "loyalty_card"]], on="customer_id")
pi = inv["loyalty_card"].value_counts(normalize=True); pr = resp7["loyalty_card"].value_counts(normalize=True)
w = resp7["loyalty_card"].map(pi / pr)
print("share with a card: invited", round(pi[1], 3), "| respondents", round(pr[1], 3))
print("raw mean", round(resp7["overall_satisfaction"].mean(), 3), "| weighted", round(np.average(resp7["overall_satisfaction"], weights=w), 3))
```
<!--output-->
```text
share with a card: invited 0.356 | respondents 0.398
raw mean 3.622 | weighted 3.616
```

Weighting moves the mean from 3.622 to 3.616: loyalty does not set the respondents apart enough to change the conclusion.

### Solution 5.8

```python
inv_c = inv.groupby("channel").size(); resp_c = survey_u.groupby("channel")["overall_satisfaction"].agg(["size", "mean"])
tab = pd.DataFrame({"invited": inv_c, "responses": resp_c["size"], "rate": resp_c["size"] / inv_c, "mean": resp_c["mean"]})
tab["lower bound"] = tab["rate"] * tab["mean"] + (1 - tab["rate"]) * 1
tab["upper bound"] = tab["rate"] * tab["mean"] + (1 - tab["rate"]) * 5
print(tab.round(3).to_string())
```
<!--output-->
```text
         invited  responses   rate   mean  lower bound  upper bound
channel                                                            
Shop        1591        385  0.242  3.951        1.714        4.746
Social       453        116  0.256  3.517        1.645        4.620
Website     1831        430  0.235  3.386        1.560        4.621
```

The Social channel has the highest response rate (25.6%) and therefore the narrowest bounds, but they still cover 3.0 points on a scale that spans 4: no conclusion without an assumption. The lower the response rate, the greater the uncertainty: the width of the bounds is $4(1-r)$.

### Solution 5.9

(1) $p=28/80=0.35$, $d=20/80=0.25$; NPS $=+10$ points. Variance of one response: $0.35+0.25-0.10^2=0.59$; standard error $\sqrt{0.59/80}\approx0.0859$, or 8.6 points; 95% interval: $10\pm16.8$, so from −6.8 to +26.8 points: we do not know whether the NPS is positive.

(2) Half-width of 5 points: $1.96\sqrt{0.59/n}\le0.05$, so $n\ge 0.59\times(1.96/0.05)^2\approx 907$ responses.

(3) On the file:

```python
cleaned = survey_u[~straight]; nps_age = {}
for t in ["55-64", "under 25"]:
    d = cleaned[cleaned["age_band"] == t]["recommend_0_10"]; v_, m_ = O.nps(d)
    nps_age[t] = (v_, m_)
    print(f"{t:10s} n = {len(d):>3d}  NPS {v_:6.1f}  CI95 [{v_ - m_:.1f}, {v_ + m_:.1f}]")
(v1, m1), (v2, m2) = nps_age.values()
d_age, m_age = v2 - v1, np.sqrt(m1 ** 2 + m2 ** 2)
print(f"difference: {d_age:.1f} ± {m_age:.1f} points")
```
<!--output-->
```text
55-64      n = 119  NPS  -31.9  CI95 [-46.5, -17.4]
under 25   n =  87  NPS  -11.5  CI95 [-28.8, 5.8]
difference: 20.4 ± 22.6 points
```

Both intervals are very wide (few responses per band). It is the interval of the **difference** that decides (5.3.6): 20.4 ± 22.6 points; it contains zero, so **we cannot tell** the two bands apart. This is the price of cutting the data too finely.

### Solution 5.10

```python
rng = np.random.default_rng(10)
def power(n, effect=0.2, rep=500):
    ok = 0
    for _ in range(rep):
        a = np.clip(np.round(rng.normal(3.5, 1, n)), 1, 5); b = np.clip(np.round(rng.normal(3.5 + effect, 1, n)), 1, 5)
        ok += abs(b.mean() - a.mean()) > 1.96 * np.sqrt(a.var(ddof=1) / n + b.var(ddof=1) / n)
    return float(ok / rep)
pw = {n: power(n) for n in (100, 200, 400, 800)}
print(pw)
```
<!--output-->
```text
{100: 0.268, 200: 0.514, 400: 0.748, 800: 0.964}
```

Power goes from 27% (100 per version) to 96% (800 per version): to detect an effect of 0.2 point with a one-in-two chance, you need about 200 respondents per version; to be almost sure of detecting it, about 800. A small pilot cannot settle the question of a slightly leading wording.

### Solution 5.11

(1) $n_0=1.96^2\times0.25/0.04^2=600.25$, so **601** responses. (2) $n_0=1.96^2\times0.2\times0.8/0.04^2=384.16$, so **385**: a proportion far from 0.5 takes fewer responses. (3) Finite population correction: $600.25/(1+599.25/3{,}875)=519.9$, so **520**, and $384.16/(1+383.16/3{,}875)=349.6$, so **350** (round at the end, upward). (4) With a response rate of 24%: $520/0.24\approx 2{,}167$ invitations for the conservative case.

```python
for p in (0.5, 0.2):
    n0, n1 = np.ceil(O.n_corr(0.04, p=p)), np.ceil(O.n_corr(0.04, N=3875, p=p))      # always rounded up
    print(f"p = {p}: {n0:.0f} responses; finite population: {n1:.0f}; invitations at 24%: {np.ceil(n1 / 0.24):.0f}")
```
<!--output-->
```text
p = 0.5: 601 responses; finite population: 520; invitations at 24%: 2167
p = 0.2: 385 responses; finite population: 350; invitations at 24%: 1459
```

### Solution 5.12

```python
def collect(url, key, expected=120):
    out, page = [], 1
    while page:
        r = requests.get(url + "/api/v1/products", headers=key, params={"page": page, "per_page": 50})
        if r.status_code == 429:
            time.sleep(int(r.headers["Retry-After"])); continue
        r.raise_for_status(); c = r.json(); out += c["data"]; page = page + 1 if c["next"] else None
    d = pd.DataFrame(out)
    if len(d) != expected or not d["product_id"].is_unique or not (d["selling_price"] > 0).all():
        raise ValueError(f"doubtful collection: {len(d)} products (expected {expected})")
    gap = d.merge(prod[["product_id", "selling_price"]], on="product_id", suffixes=("", "_ref"))
    if not (gap["selling_price"] == gap["selling_price_ref"]).all():
        raise ValueError("prices differ from the reference file")
    return d
key = {"X-API-Key": O.API_KEY}
s1 = O.MiniServer(prod, O.open_cities()).start()
print("normal server:", len(collect(s1.url, key)), "products"); s1.stop()
s2 = O.MiniServer(prod.head(100), O.open_cities()).start()
try:
    collect(s2.url, key)
except ValueError as e:
    print("degraded server:", e)
s2.stop()
```
<!--output-->
```text
normal server: 120 products
degraded server: doubtful collection: 100 products (expected 120)
```

The function reports the gap instead of delivering an incomplete table. Remember the structure: **collect, check, and hand over only after the checks**. The same function, run every week, becomes a **test of the source**: if one day the catalog changes shape, this is what sounds the alarm before the analyses do.



---

# Volume project and self-assessment — exercises and applications

> 🧭 This chapter of the workbook closes Volume I. It contains **the volume project**: a **complete first analysis**, from the raw file to the summary table, which you will hand to the owner; then the **self-assessment** (forty questions). It needs no new ideas: each step relies on a chapter of the book, and the totals are **cross-checked by at least two tools** (SQL, Python, R, spreadsheet).

## Volume project

### P.1 The brief

The owner writes to you: "*For the January meeting, I would like one page that compares the last quarter of 2025 with the same quarter of 2024, by channel: what we sold, how many orders, the average order value, what we refund in returns, and what we really earn. And I would like to be sure the numbers are right: the cash register software and the website do not always give the same totals.*"

You translate this into **five requirements**:

1. **A summary table** by channel (Shop, Website, Social): revenue, orders, average order value, return rate, gross margin, with the change in percent.
2. **Verified numbers**: every total obtained with at least two different tools, and a discrepancy that is explained or zero.
3. **A raw file under control**: the export from the shop's cash register (one week) is read, cleaned, then **reconciled** with the database.
4. **A readable workbook** that the owner can open and whose formulas are visible.
5. **A message** of five lines, one chart, and the list of what the analysis **does not say**.

The method follows eight steps, each relying on a chapter of the book:

| Step | Question | Section of the book |
|---|---|---|
| P.2 Understand | What does each table contain? What is its grain? | 5.1, 3.1 |
| P.3 Read the raw file | How do you go from a messy export to a tidy table? | 4.3, 2.3 |
| P.4 Reconcile | Do the cash register and the database say the same thing? | 3.2, 4.1 |
| P.5 Calculate the summary | What is the revenue by channel and by quarter? | 3.1, 3.4, 4.1, 4.2 |
| P.6 The metrics | Average order value, returns, margin: how do you calculate them without going wrong? | 1.5, 1.1 |
| P.7 The workbook | How do you deliver a table with verifiable formulas? | 2.1, 2.4 |
| P.8 The chart | What should you show? | 1.1 |
| P.9 The message | What do we say, and what can we not say? | 1.4, 5.3 |

> 📦 **The data.** `data/shop.db` (SQLite database), `data/register_export_raw.csv` (one week of the shop's cash register, messy), and the related CSV files. They are **simulated**: the truth is built in (docstring of `build/shop_data_a1.py`). Rates and amounts are fictional; sales tax is set at 20% **for illustration**.

### P.2 Step 1: understand the data

Before any calculation, check the **grain** of each table (what is one row?) and the keys that connect them (book, 3.1 and 5.1). A simple count is enough.

```python
import sqlite3, io
import numpy as np, pandas as pd

con = sqlite3.connect("data/shop.db")
for t in ["customers", "products", "orders", "order_lines", "returns", "daily_activity"]:
    n = con.execute(f"select count(*) from {t}").fetchone()[0]
    print(f"{t:20s} {n:>7,d} rows")
print("distinct orders in the lines:", con.execute("select count(distinct order_id) from order_lines").fetchone()[0])
print("lines per order on average:", round(con.execute("select count(*)*1.0/count(distinct order_id) from order_lines").fetchone()[0], 2))
```
<!--output-->
```text
customers              6,000 rows
products                 120 rows
orders                36,395 rows
order_lines           83,905 rows
returns                5,002 rows
daily_activity         1,096 rows
distinct orders in the lines: 36395
lines per order on average: 2.31
```

The **grain** is the order line: an order contains several lines, and a return concerns one line. Remember it: any calculation of a "number of orders" must count **distinct** orders, not lines.

### P.3 Step 2: read the raw register file

The register was set up with **European settings**: `cp1252` encoding, `;` separator, decimal comma, `dd/mm/yyyy` dates. The export also has three title lines, a header repeated on every "page", a total line, and empty cells. We open it without guessing anything (book, 4.3 and 2.3).

```python
with open("data/register_export_raw.csv", encoding="cp1252") as f:
    file_lines = f.read().splitlines()
print("lines in the file:", len(file_lines))
print(*file_lines[:5], sep="\n")
print("...")
print(file_lines[-1])
```
<!--output-->
```text
lines in the file: 289
Register export - Shop;;;;;;;
Period: 03/11/2025 to 09/11/2025;;;;;;;
;;;;;;;
Ticket no.;Date;Time;Item;Category;Qty;Unit price;Amount
T33133;03/11/2025;09:00;BOX RUSTIC;Home;2;52,43;104,86
...
;;;;;;Total;11561,47
```

We skip the three title lines, read everything as **text**, remove the total line (which we set aside for the cross-check) and the repeated headers, then convert the types explicitly.

```python
displayed_total = float(file_lines[-1].split(";")[-1].replace(",", "."))
body = "\n".join(file_lines[3:-1])
raw = pd.read_csv(io.StringIO(body), sep=";", dtype=str)
raw = raw[raw["Ticket no."] != "Ticket no."].copy()
raw.columns = ["ticket", "date", "time", "item", "category", "qty", "unit_price", "amount"]
raw["date"] = pd.to_datetime(raw["date"], format="%d/%m/%Y")
raw["qty"] = raw["qty"].astype(int)
for c in ["unit_price", "amount"]:
    raw[c] = raw[c].str.replace(",", ".").astype(float)
raw["item"] = raw["item"].str.capitalize()
raw["category"] = raw["category"].str.capitalize()
print(raw.shape, "| missing amounts:", int(raw["amount"].isna().sum()))
print("sum of the amounts present:", round(raw["amount"].sum(), 2), "| total displayed by the register:", displayed_total)
```
<!--output-->
```text
(280, 8) | missing amounts: 8
sum of the amounts present: 11250.01 | total displayed by the register: 11561.47
```

**Reading the result.** The file has 280 purchase lines, 8 of them with no amount. The amounts present add up to \$11,250.01, while the register displays \$11,561.47: **\$311.46** is missing, or 2.7% of the total.

The sum of the amounts we read **does not match** the displayed total: the gap comes from the empty cells. We do not fill them blindly: we look for the cause, then **reconcile** with a reliable source.

### P.4 Step 3: reconcile the register and the database

The same week exists in the database (the "Shop" channel, orders from November 3 to 9, 2025). We recalculate the total in SQL, line by line, and compare (book, 3.2 and 3.4).

```python
sql_week = """
select o.order_id, o.order_date, l.line_id, p.product_name, p.category, l.quantity, l.unit_price, l.discount_pct, l.amount
from orders o join order_lines l using (order_id) join products p using (product_id)
where o.channel = 'Shop' and o.order_date between '2025-11-03' and '2025-11-09'
"""
db = pd.read_sql(sql_week, con)
print("lines in the database:", len(db), "| lines in the export:", len(raw))
print("revenue in the database:", round(db["amount"].sum(), 2), "| total displayed by the register:", displayed_total)
raw["order_id"] = raw["ticket"].str[1:].astype(int)
missing = raw[raw["amount"].isna()]
print("tickets with a missing amount:", missing["order_id"].nunique())
```
<!--output-->
```text
lines in the database: 280 | lines in the export: 280
revenue in the database: 11561.47 | total displayed by the register: 11561.47
tickets with a missing amount: 8
```

**Reading the result.** The database contains exactly the same 280 lines as the export, and its revenue (\$11,561.47) is **equal to the total displayed by the register**. The 8 empty amounts concern 8 different tickets.

The total displayed by the register is **identical** to the one in the database: the register was right, and it is the **export** that lost some amounts. We can then restore the missing amounts from the database and check that the full sum matches exactly.

```python
key = ["order_id", "product_name", "quantity", "unit_price"]
raw2 = raw.rename(columns={"item": "product_name", "qty": "quantity"}).copy()
b = db.copy()
for d in (raw2, b):
    d["product_name"] = d["product_name"].str.capitalize()
    d["rank"] = d.groupby(key).cumcount()          # tells apart two identical lines of the same ticket
merged = raw2.merge(b[key + ["rank", "amount"]], on=key + ["rank"], how="left", suffixes=("", "_db"))
print("export lines with no match in the database:", int(merged["amount_db"].isna().sum()), "| lines after the merge:", len(merged))
merged["full_amount"] = merged["amount"].fillna(merged["amount_db"])
print("full sum:", round(merged["full_amount"].sum(), 2), "| register total:", displayed_total)
print("gap:", round(merged["full_amount"].sum() - displayed_total, 2))
```
<!--output-->
```text
export lines with no match in the database: 0 | lines after the merge: 280
full sum: 11561.47 | register total: 11561.47
gap: 0.0
```

**Reading the result.** No line of the export is without a match, and the full sum equals the register's total **exactly** (zero gap). The matching key includes a **rank** because two lines of the same ticket can be identical (same item, same quantity, same price): without it, the merge would duplicate lines and the total would be wrong.

> ✅ **Key takeaways.** A reconciliation has three steps: **count** (same lines?), **sum** (same total?), **explain** (where does the gap come from?). Here the gap came from empty cells in the export; the database, the source of truth, let us restore them.

### P.5 Step 4: the last-quarter summary, with three tools

We calculate the revenue and the number of orders for the **fourth quarter** (October to December) of 2024 and of 2025, by channel. The same question, put to **SQL**, to **pandas**, and to **R**, must give the same numbers (book, 3.4, 4.1, and 4.2).

```python
sql_q4 = """
select strftime('%Y', o.order_date) as year, o.channel, count(distinct o.order_id) as orders, round(sum(l.amount), 2) as revenue
from orders o join order_lines l using (order_id)
where strftime('%m', o.order_date) in ('10', '11', '12') and strftime('%Y', o.order_date) in ('2024', '2025')
group by year, o.channel order by o.channel, year
"""
q4_sql = pd.read_sql(sql_q4, con)
print(q4_sql.to_string(index=False))
```
<!--output-->
```text
year channel  orders   revenue
2024    Shop    1834 175280.54
2025    Shop    1846 185292.97
2024  Social     433  39807.02
2025  Social     511  51073.62
2024 Website    1846 175635.46
2025 Website    2155 211433.79
```

```python
orders = pd.read_sql("select * from orders", con, parse_dates=["order_date"])
lines = pd.read_sql("select * from order_lines", con)
x = lines.merge(orders[["order_id", "order_date", "channel", "customer_id", "promo_code"]], on="order_id")
x["year"], x["month"] = x["order_date"].dt.year, x["order_date"].dt.month
q4 = x[(x["month"] >= 10) & x["year"].isin([2024, 2025])]
q4_pd = q4.groupby(["channel", "year"]).agg(orders=("order_id", "nunique"), revenue=("amount", "sum")).round(2).reset_index()
print("pandas = SQL:", np.allclose(q4_pd["revenue"].values, q4_sql["revenue"].values) and (q4_pd["orders"].values == q4_sql["orders"].values).all())
```
<!--output-->
```text
pandas = SQL: True
```

**Reading the result.** SQL and pandas give the same six rows: in the fourth quarter of 2025, revenue is \$185,293 for the shop, \$51,074 for social media, and \$211,434 for the website.

```r
library(dplyr, warn.conflicts = FALSE)
folder <- Sys.getenv("DATA")
lines <- read.csv(file.path(folder, "order_lines.csv")); orders <- read.csv(file.path(folder, "orders.csv"))
x <- lines |> inner_join(orders, by = "order_id") |>
  mutate(year = as.integer(substr(order_date, 1, 4)), month = as.integer(substr(order_date, 6, 7))) |>
  filter(month >= 10, year %in% c(2024, 2025))
r <- x |> group_by(channel, year) |> summarise(orders = n_distinct(order_id), revenue = round(sum(amount), 2), .groups = "drop") |> arrange(channel, year)
print(as.data.frame(r))
```
<!--output-->
```text
  channel year orders   revenue
1    Shop 2024   1834 175280.54
2    Shop 2025   1846 185292.97
3  Social 2024    433  39807.02
4  Social 2025    511  51073.62
5 Website 2024   1846 175635.46
6 Website 2025   2155 211433.79
```

**Reading the result.** R finds the same totals (only the order of the columns and the row numbers differ). Three languages, one result: we can move on.

The three tools give the same totals. This is not a detail: if two tools disagree, **one of the two is calculating something else** (a different date filter, a join that duplicates rows, a rounding).

### P.6 Step 5: the metrics of the summary

We add the **average order value** (revenue divided by the number of orders), the **return rate** (lines returned over lines sold), the **gross margin**, and the change in percent. There are two pitfalls: the average order value of a total is not the average of the channels' average order values, and a margin is calculated **before tax** (book, 1.1 and 1.5).

```python
TAX = 0.20      # fictional sales tax rate, for illustration
products = pd.read_sql("select product_id, purchase_cost from products", con)
returns = pd.read_sql("select line_id, refund_amount from returns", con)
q4 = q4.merge(products, on="product_id").merge(returns, on="line_id", how="left")
q4["returned"] = q4["refund_amount"].notna()
q4["margin_bt"] = q4["amount"] / (1 + TAX) - q4["quantity"] * q4["purchase_cost"]      # bt = before tax
summ = q4.groupby(["channel", "year"]).agg(revenue=("amount", "sum"), orders=("order_id", "nunique"), lines=("line_id", "size"),
                                           returns=("returned", "sum"), margin=("margin_bt", "sum")).reset_index()
summ["average_order"] = summ["revenue"] / summ["orders"]
summ["return_rate"] = summ["returns"] / summ["lines"]
summ["margin_rate"] = summ["margin"] / (summ["revenue"] / (1 + TAX))
print(summ.round(3).to_string(index=False))
```
<!--output-->
```text
channel  year   revenue  orders  lines  returns    margin  average_order  return_rate  margin_rate
   Shop  2024 175280.54    1834   4154      107 53517.907         95.573        0.026        0.366
   Shop  2025 185292.97    1846   4266      150 58902.348        100.375        0.035        0.381
 Social  2024  39807.02     433   1003       81 11998.227         91.933        0.081        0.362
 Social  2025  51073.62     511   1185       90 16315.470         99.948        0.076        0.383
Website  2024 175635.46    1846   4261      371 53514.863         95.144        0.087        0.366
Website  2025 211433.79    2155   4911      419 67718.105         98.113        0.085        0.384
```

**Reading the result.** The website has the highest return rate (8.5% of the lines in 2025, against 3.5% for the shop and 7.6% for social media). The gross margin rate, before tax, is close to 38% for all three channels in 2025, and 36–37% in 2024.

```python
tot = q4.groupby("year").agg(revenue=("amount", "sum"), orders=("order_id", "nunique"), returns=("returned", "sum"), lines=("line_id", "size"))
tot["average_order"] = tot["revenue"] / tot["orders"]
average_of_averages = summ[summ["year"] == 2025]["average_order"].mean()
print("average order value 2025 (total):", round(tot.loc[2025, "average_order"], 2), "| average of the channels' averages:", round(average_of_averages, 2))
chg = summ.pivot(index="channel", columns="year", values="revenue")
print("change in revenue 2025 / 2024:", ((chg[2025] / chg[2024] - 1) * 100).round(1).to_dict(), "| total:", round((tot.loc[2025, "revenue"] / tot.loc[2024, "revenue"] - 1) * 100, 1))
```
<!--output-->
```text
average order value 2025 (total): 99.25 | average of the channels' averages: 99.48
change in revenue 2025 / 2024: {'Shop': 5.7, 'Social': 28.3, 'Website': 20.4} | total: 14.6
```

**Reading the result.** The average order value of the total (\$99.25) differs from the average of the channels' averages (\$99.48): the **weight of the orders** of each channel explains the gap, hence the rule of calculating the average order value on the totals. The quarter's revenue grows by 14.6%; the growth is 5.7% for the shop, 20.4% for the website, and 28.3% for social media. In dollars, the website contributes the most (+\$35,798).

### P.7 Step 6: the summary workbook

The owner wants a **workbook**, with formulas she can inspect. We put the aggregated data (channel × year) on one sheet and the summary on another, with real formulas; then we **have LibreOffice recalculate them** to check that the workbook displays the same numbers as Python (book, 2.1 and 2.4). Excel itself is not installed: the check is done with LibreOffice Calc.

```python
import sys, os, tempfile
sys.path.insert(0, "build")
import tools_xl as X
folder = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"))
data = [["channel", "year", "revenue", "orders", "returns", "lines"]] + [
    [r.channel, int(r.year), round(float(r.revenue), 2), int(r.orders), int(r.returns), int(r.lines)] for r in summ.itertuples()]
summary = [["Channel", "Revenue 2024", "Revenue 2025", "Change", "Average order 2025", "Return rate 2025"]]
for i, channel in enumerate(["Shop", "Social", "Website"], start=2):
    summary.append([channel, f'=SUMIFS(Data!C:C,Data!A:A,A{i},Data!B:B,2024)', f'=SUMIFS(Data!C:C,Data!A:A,A{i},Data!B:B,2025)',
                    f"=C{i}/B{i}-1", f'=C{i}/SUMIFS(Data!D:D,Data!A:A,A{i},Data!B:B,2025)',
                    f'=SUMIFS(Data!E:E,Data!A:A,A{i},Data!B:B,2025)/SUMIFS(Data!F:F,Data!A:A,A{i},Data!B:B,2025)'])
summary.append(["Total", "=SUM(B2:B4)", "=SUM(C2:C4)", "=C5/B5-1", None, None])
path = X.workbook(os.path.join(folder, "summary_Q4.xlsx"), {"Summary": summary, "Data": data})
val = X.values(X.recalculate(path), "Summary")
for row in val:
    print([round(v, 3) if isinstance(v, float) else v for v in row])
```
<!--output-->
```text
['Channel', 'Revenue 2024', 'Revenue 2025', 'Change', 'Average order 2025', 'Return rate 2025']
['Shop', 175280.54, 185292.97, 0.057, 100.375, 0.035]
['Social', 39807.02, 51073.62, 0.283, 99.948, 0.076]
['Website', 175635.46, 211433.79, 0.204, 98.113, 0.085]
['Total', 390723.02, 447800.38, 0.146, None, None]
```

```python
rev25 = summ[summ["year"] == 2025].set_index("channel")["revenue"]
ok = all(abs(val[i][2] - rev25[val[i][0]]) < 0.01 for i in range(1, 4))
print("workbook formulas = pandas results:", ok, "| formula for the change:", X.show("=C2/B2-1"))
print("formula for the 2025 revenue:", X.show(summary[1][2]))
```
<!--output-->
```text
workbook formulas = pandas results: True | formula for the change: =C2/B2-1
formula for the 2025 revenue: =SUMIFS(Data!C:C,Data!A:A,A2,Data!B:B,2025)
```

**Reading the result.** The workbook's formulas give the same values as pandas. The second line shows the formula as you would type it in Excel: `SUMIFS`, with the `,` separator. In an Excel set to another language, the same file would display a translated name, often with the `;` separator.


![Mock-up of the summary workbook: the active cell contains the formula for the shop's 2025 revenue. Mock-up drawn with matplotlib from the values recalculated by LibreOffice, not a screenshot of Excel.](figures/ch10-summary-workbook.png)

> ⚠️ **Pitfall.** A workbook is reliable only if the **inputs** are separated from the **calculations** and the result is cross-checked. Here, the numbers displayed by the formulas are compared with those from pandas: without this comparison, a range error or a mistyped year in a formula would go unnoticed.

### P.8 Step 7: the chart

A single chart, which answers the owner's question: **what changed, and where?** We show the revenue by channel for the two quarters, with the change written above the bars (book, 1.1).

```python
import matplotlib.pyplot as plt
from style import setup, BLUE, ORANGE, MUTED
setup()
channels = ["Shop", "Social", "Website"]
fig, ax = plt.subplots(figsize=(6.4, 3.4))
l = np.arange(3); w = 0.36
r24 = [chg.loc[c, 2024] / 1000 for c in channels]; r25 = [chg.loc[c, 2025] / 1000 for c in channels]
ax.bar(l - w / 2, r24, w, color=MUTED, label="Q4 2024"); ax.bar(l + w / 2, r25, w, color=BLUE, label="Q4 2025")
for i, c in enumerate(channels):
    ax.text(i + w / 2, r25[i] + 3, f"{(r25[i] / r24[i] - 1) * 100:+.0f}%", ha="center", fontsize=9, color=BLUE)
ax.set_xticks(l); ax.set_xticklabels(channels); ax.set_ylabel("Revenue ($ thousand)"); ax.set_ylim(0, 250); ax.legend(frameon=False, loc="upper center", ncol=2)
ax.set_title("Fourth quarter: 2025 against 2024, by channel", loc="left"); ax.grid(axis="x", visible=False); ax.set_axisbelow(True)
fig.savefig("figures/ch10-summary-q4.png", dpi=200, bbox_inches="tight"); plt.close(fig)
print("figure written")
```
<!--output-->
```text
figure written
```

![Fourth-quarter revenue by channel, 2024 and 2025, with the change in percent.](figures/ch10-summary-q4.png)

### P.9 Step 8: the message to the owner

The message fits in five lines, each with **a number and its basis for comparison**, plus what the analysis does not say. Here is the template.

> **Subject: summary of the fourth quarter of 2025.**
> 1. The quarter's revenue is *X* dollars, up *a*% on the same quarter of 2024; the largest increase in dollars comes from channel *Y*.
> 2. The number of orders grows by *b*%; the average order value is *Z* dollars (calculated on the total, not on the average of the channels).
> 3. The return rate is *r*% of the lines, or *R* dollars refunded; it is higher on the website.
> 4. The gross margin (before tax) represents *m*% of revenue before tax.
> 5. The totals were cross-checked with SQL, pandas, and R, and the workbook with LibreOffice: no discrepancy.
>
> **What this analysis does not say:** *why* sales changed (promotions, season, advertising: see Volume III); whether the customers will come back; the margin after staff and delivery costs.

We fill in the template **by calculation**, not by hand, to avoid any copying error.

```python
t25, t24 = tot.loc[2025], tot.loc[2024]
by_channel = summ[(summ["year"] == 2025)].set_index("channel")
num = lambda x, nd=1: f"{x:,.{nd}f}"
gain = (chg[2025] - chg[2024])
refunded = q4.loc[q4["year"] == 2025, "refund_amount"].sum()
print(f"1) Revenue: ${num(t25['revenue'], 0)} ({(t25['revenue'] / t24['revenue'] - 1) * 100:+.1f}%); largest increase in dollars: {gain.idxmax()} (+${num(gain.max(), 0)})")
print(f"2) Orders: {(t25['orders'] / t24['orders'] - 1) * 100:+.1f}%; average order value: ${num(t25['average_order'], 2)}")
print(f"3) Return rate: {num(t25['returns'] / t25['lines'] * 100)}%, or ${num(refunded, 0)} refunded; the highest: {by_channel['return_rate'].idxmax()} ({num(by_channel['return_rate'].max() * 100)}%)")
print(f"4) Gross margin rate (before tax): {num(summ[summ['year'] == 2025]['margin'].sum() / (t25['revenue'] / (1 + TAX)) * 100)}%")
```
<!--output-->
```text
1) Revenue: $447,800 (+14.6%); largest increase in dollars: Website (+$35,798)
2) Orders: +9.7%; average order value: $99.25
3) Return rate: 6.4%, or $28,829 refunded; the highest: Website (8.5%)
4) Gross margin rate (before tax): 38.3%
```

### P.10 The limits of the study

- **A description, not an explanation.** The table says *what happened*, not *why*; promotion, season, and advertising act together (Volume III).
- **Only two quarters.** A change of a few percent over one quarter can be ordinary variation; it is not being compared with a trend over several years.
- **Margin assumptions.** The sales tax rate is fictional and the purchase cost is assumed constant; delivery and staff costs are not counted. Revenue and margin are calculated **before** returns are refunded.
- **Return rate measured on the lines sold** in the quarter, with returns **attached to the sale date**. A return arrives up to twenty days after the sale: here the file runs to January 19, 2026, so it is complete; on the day of a real early-January meeting, the returns of the last sales would be missing and the rate would be **underestimated**.
- **Simulated data.** Reality brings cases that this dataset does not contain (partial refunds, cancellations, duplicate orders).

### P.11 Variant: the satisfaction survey

The same approach applies to `data/satisfaction_survey.csv`: **read**, **clean** (duplicates, responses that are too fast), **calculate** a mean satisfaction and a recommendation metric (*Net Promoter Score*), then **doubt** (who responded?). Here is the short version.

```python
survey = pd.read_csv("data/satisfaction_survey.csv")
n0 = len(survey)
survey = survey.drop_duplicates(subset=[c for c in survey.columns if c != "response_id"])
n1 = len(survey)
survey = survey[survey["response_time_s"] >= 20]
print("raw responses:", n0, "| after duplicates:", n1, "| after responses that are too fast:", len(survey))
reco = survey["recommend_0_10"]
nps = ((reco >= 9).mean() - (reco <= 6).mean()) * 100
print("mean satisfaction:", round(survey["overall_satisfaction"].mean(), 2), "| NPS:", round(nps, 1))
inv = pd.read_sql("select distinct customer_id from orders where order_date >= '2025-01-01'", con)
print("customers invited:", len(inv), "| usable response rate:", round(len(survey) / len(inv) * 100, 1), "%")
```
<!--output-->
```text
raw responses: 958 | after duplicates: 931 | after responses that are too fast: 897
mean satisfaction: 3.58 | NPS: -21.1
customers invited: 3875 | usable response rate: 23.1 %
```

**Reading the result.** From 958 raw rows, we remove 27 duplicates, then 34 responses filled in within less than 20 seconds: 897 responses remain, for 3,875 invited customers, which is a usable response rate of 23.1% (24.0% before removing the responses that are too fast). The mean satisfaction is 3.58 out of 5 and the NPS is −21 points. **Careful**: these numbers describe the **respondents**, and nothing guarantees that they look like the customers (chapter 5, section 5.3); do not announce them as "customer satisfaction".

## Self-assessment

**How to use it.** Answer out loud or in writing **before** reading the solution, in one or two sentences. The solution tells you which sections to reread. Thirty-five correct answers out of forty mean that you have the volume well in hand; the questions on the optional sections (➕ 1.5, 2.5, 2.6, 3.5, 3.6, 4.5, 4.6, 5.4, 5.5) count if you have read them.

### Statistics Essentials (chapter 1)

1. Nine orders are worth 20, 25, 30, 35, 40, 45, 50, 60, and 260 dollars. Calculate the mean and the median. Which one do you give the owner to describe "a typical order", and why?
2. The first quartile of order values is \$20 and the third is \$40. What are the thresholds of the 1.5 interquartile range rule? Is an order of \$95 an "outlier"? Should it be deleted?
3. The average order value is \$100 with a standard deviation of \$40. What is the z-score of a \$180 order? If order values followed a normal distribution, what proportion would exceed \$180? Why is this answer probably wrong for our orders?
4. The return rate is 6%. Out of 200 lines sold, how many returns do you expect, and with what standard deviation?
5. A sample of 400 orders gives an average order value of \$100.40 and a standard deviation of \$85. Give the standard error and a 95% confidence interval for the mean.
6. How many people must be surveyed to estimate a proportion to within plus or minus 3 points, with 95% confidence, in the worst case?
7. Advertising spend and revenue are correlated (0.42), but the correlation falls to almost nothing within the same month. What happened, and what do you conclude?
8. A price rises by 20% then falls by 20%. Is the result the starting price? A return rate goes from 6% to 8%: by how much in points, and in percent? What average annual growth takes you from 100 to 121 in two years?

### Excel (chapter 2)

9. In `C2`, the formula `=B2*$F$1` is copied down to `C3`. What does it become, and why the `$`?
10. Write the formula that gives the revenue of the "Website" channel since October 1, 2025, from the `Lines` sheet (channel in column E, date in C, amount in M).
11. Name two pitfalls of `VLOOKUP` and the function that avoids them.
12. Column `A` contains ticket numbers such as `T33133`. How do you extract the number `33133` (as a number, not as text)?
13. What does `=EOMONTH(DATE(2025,11,15),0)` return? And `=DATE(2025,11,15)+30`?
14. A pivot table does not show yesterday's sales. What are the two most common causes?
15. Which workbook structure separates data, calculations, and presentation? Why avoid merged cells in a data table?
16. What do the "applied steps" of Power Query bring, compared with cleaning done by hand in a sheet?

### SQL (chapter 3)

17. Why can you not write `WHERE SUM(amount) > 1000`? Which clause should you use?
18. A column contains five values: 10, 20, NULL, 30, NULL. What are `COUNT(*)`, `COUNT(column)`, and `AVG(column)`?
19. How many customers in the database have **never** ordered? Write the query.
20. You join the table of days (one row per day, with the advertising spend) to the orders table (several per day), then sum the spend. What is the problem, and how large is the error for 2025?
21. Four products have sales of 90, 80, 80, and 70. Give `ROW_NUMBER`, `RANK`, and `DENSE_RANK`.
22. The revenue of three months is 100, 110, and 99. Which window function gives the change from the previous month? What are the values?
23. What is a CTE (`WITH`) for, and why do we check a SQL result with a second tool?
24. Why should you never build a query by pasting in text typed by a user, and what should you do instead?

### Python and R (chapter 4)

25. What is the difference between `loc` and `iloc`? Why are combined conditions written `(a) & (b)`, with parentheses?
26. Which reading arguments do you need for a European-style CSV file (semicolon, decimal comma, Windows accents)?
27. In 2025, how many order lines are there, and how many distinct orders? Which pandas function counts the distinct orders?
28. When joining two tables with pandas, how do you detect that a key is duplicated in the table you believe has no duplicates?
29. Translate into tidyverse: "keep the website's orders, add the amount before tax, group by month, sum".
30. When do you prefer the wide format, and when the long format? Which functions go from one to the other in pandas and in R?
31. Why might a notebook that "works on my machine" fail to rerun on a colleague's, and which habit avoids the problem?
32. Why is vectorization (NumPy, pandas, polars) preferable to a Python loop over the rows?

### Data Types, Data Collection, and Survey Design (chapter 5)

33. Classify by level of measurement: the satisfaction rating from 1 to 5, the city, the temperature in °C, the revenue. Which operations are allowed on each?
34. What is the grain of the `orders` table? Of the `order_lines` table? What do you risk by joining the two and summing a column of the first?
35. Why read an identifier such as `007421` as text?
36. Only 24% of the invited customers responded, with a mean of 3.64. Between which values can the mean of **all** the customers lie, with no other assumption?
37. Out of 50 recommendation answers (0 to 10), 20 are 9 or 10, 15 are 7 or 8, and 15 are 0 to 6. What is the NPS?
38. How many respondents for a margin of error of 3 points, and for 2 points?
39. Name four survey biases and a remedy for each.
40. An API answers "429": what does this code mean, and how should you behave? Why consult `robots.txt` before collecting a page?

## Solutions to the questions

For the numerical questions, let us **calculate** rather than trust our memory. The Excel formulas are checked with LibreOffice (Excel is not installed) and cross-checked with pandas.

```python
import numpy as np, pandas as pd, sqlite3, datetime as dt
from scipy.stats import norm

order_values = [20, 25, 30, 35, 40, 45, 50, 60, 260]
print("Q1  mean:", round(np.mean(order_values), 1), "| median:", np.median(order_values))
print("Q2  thresholds:", 20 - 1.5 * 20, "and", 40 + 1.5 * 20)
print("Q3  z =", (180 - 100) / 40, "| P(> 180) if normal:", round(1 - norm.cdf(2), 4))
print("Q4  expected returns:", 200 * 0.06, "| standard deviation:", round(np.sqrt(200 * 0.06 * 0.94), 2))
se = 85 / np.sqrt(400)
print("Q5  standard error:", round(se, 2), "| 95% CI:", round(100.4 - 1.96 * se, 1), "to", round(100.4 + 1.96 * se, 1))
print("Q6  n =", int(np.ceil(round(1.96 ** 2 * 0.25 / 0.03 ** 2, 6))))
print("Q8  1.2 x 0.8 =", round(1.2 * 0.8, 2), "| 6% -> 8%:", 2, "points,", round((8 / 6 - 1) * 100, 1), "% | annual growth:", round((1.21 ** 0.5 - 1) * 100, 1), "%")
print("Q36 bounds:", round(0.24 * 3.64 + 0.76 * 1, 2), "to", round(0.24 * 3.64 + 0.76 * 5, 2))
print("Q37 NPS:", (20 - 15) / 50 * 100, "points | Q38 n for 3 points:", int(np.ceil(round(1.96 ** 2 * 0.25 / 0.03 ** 2, 6))), ", for 2 points:", int(np.ceil(round(1.96 ** 2 * 0.25 / 0.02 ** 2, 6))))
```
<!--output-->
```text
Q1  mean: 62.8 | median: 40.0
Q2  thresholds: -10.0 and 70.0
Q3  z = 2.0 | P(> 180) if normal: 0.0228
Q4  expected returns: 12.0 | standard deviation: 3.36
Q5  standard error: 4.25 | 95% CI: 92.1 to 108.7
Q6  n = 1068
Q8  1.2 x 0.8 = 0.96 | 6% -> 8%: 2 points, 33.3 % | annual growth: 10.0 %
Q36 bounds: 1.63 to 4.67
Q37 NPS: 10.0 points | Q38 n for 3 points: 1068 , for 2 points: 2401
```

```python
con = sqlite3.connect("data/shop.db")
print("Q18 COUNT(*), COUNT(col), AVG:", con.execute("with t(v) as (values (10),(20),(NULL),(30),(NULL)) select count(*), count(v), avg(v) from t").fetchone())
print("Q19 customers with no order:", con.execute("select count(*) from customers c left join orders o on o.customer_id = c.customer_id where o.order_id is null").fetchone()[0])
right = con.execute("select round(sum(ad_spend)) from daily_activity where date >= '2025-01-01'").fetchone()[0]
wrong = con.execute("select round(sum(d.ad_spend)) from daily_activity d join orders o on o.order_date = d.date where d.date >= '2025-01-01'").fetchone()[0]
print("Q20 2025 spend:", right, "$ | after the join:", wrong, "$ | ratio:", round(wrong / right, 1))
print("Q21", con.execute("with t(p, v) as (values ('a',90),('b',80),('c',80),('d',70)) select p, row_number() over (order by v desc), rank() over (order by v desc), dense_rank() over (order by v desc) from t").fetchall())
print("Q22", con.execute("with t(m, v) as (values (1,100.0),(2,110.0),(3,99.0)) select m, round(v / lag(v) over (order by m) - 1, 3) from t").fetchall())
print("Q27 lines, distinct orders (2025):", con.execute("select count(*), count(distinct o.order_id) from orders o join order_lines l using (order_id) where o.order_date >= '2025-01-01'").fetchone())
```
<!--output-->
```text
Q18 COUNT(*), COUNT(col), AVG: (5, 3, 20.0)
Q19 customers with no order: 1194
Q20 2025 spend: 75995.0 $ | after the join: 2991731.0 $ | ratio: 39.4
Q21 [('a', 1, 1, 1), ('b', 2, 2, 2), ('c', 3, 2, 2), ('d', 4, 4, 3)]
Q22 [(1, None), (2, 0.1), (3, -0.1)]
Q27 lines, distinct orders (2025): (29827, 12946)
```

```python
import sys, os, tempfile
sys.path.insert(0, "build")
import tools_xl as X
lines = pd.read_excel("data/sales_2025.xlsx", sheet_name="Lines")
rows = [list(lines.columns)] + [[(v.date() if isinstance(v, pd.Timestamp) else (None if pd.isna(v) else (v.item() if hasattr(v, "item") else v))) for v in r] for r in lines.itertuples(index=False)]
f10 = '=SUMIFS(Lines!M:M,Lines!E:E,"Website",Lines!C:C,">="&DATE(2025,10,1))'
calc = [[f10, "=EOMONTH(DATE(2025,11,15),0)", "=DATE(2025,11,15)+30", '=VALUE(MID("T33133",2,10))']]
folder = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"))
res = X.values(X.recalculate(X.workbook(os.path.join(folder, "q.xlsx"), {"Calc": calc, "Lines": rows})), "Calc")[0]
expected = lines[(lines["channel"] == "Website") & (lines["order_date"] >= "2025-10-01")]["amount"].sum()
print("Q10 formula:", X.show(f10))
print("Q10 LibreOffice:", round(res[0], 2), "| pandas:", round(expected, 2))
serial = lambda n: n.date() if hasattr(n, 'date') else dt.date(1899, 12, 30) + dt.timedelta(days=int(n))      # Excel serial number -> date
print("Q12 MID(...):", res[3], "| Q13 EOMONTH:", serial(res[1]), "| +30 days:", serial(res[2]))
```
<!--output-->
```text
Q10 formula: =SUMIFS(Lines!M:M,Lines!E:E,"Website",Lines!C:C,">="&DATE(2025,10,1))
Q10 LibreOffice: 211433.79 | pandas: 211433.79
Q12 MID(...): 33133 | Q13 EOMONTH: 2025-11-30 | +30 days: 2025-12-15
```

**1.** Mean $62.8$ dollars, median **\$40** (code above). Give the **median**: the \$260 order pulls the mean up, while eight orders out of nine are \$60 or less. A skewed distribution is described by the median, together with the quartiles (1.1.1, 1.1.4).

**2.** Interquartile range $=40-20=20$; thresholds $20-1.5\times20=-10$ and $40+1.5\times20=70$. The \$95 order is above \$70: it is **flagged**, not deleted. First find out whether it is a typing error or a genuine large purchase; a genuine value stays in the analysis (and is discussed separately) (1.1.3).

**3.** $z=(180-100)/40=2$: the order is two standard deviations above the mean. For a normal distribution, the proportion above $z=2$ is about 2.3%. But order values are **skewed**, not normal: the rule does not apply, and you have to read the actual distribution (1.2.3, 1.2.4).

**4.** You expect $200\times0.06=12$ returns, with a standard deviation of $\sqrt{200\times0.06\times0.94}\approx3.4$: three or four returns more or fewer are no surprise (1.2.2).

**5.** Standard error $=85/\sqrt{400}=4.25$ dollars; 95% interval $\approx100.4\pm1.96\times4.25$, that is, from **92.1 to 108.7 dollars** (1.3.3).

**6.** $n=1.96^2\times0.25/0.03^2\approx1{,}067.1$, that is, **1,068** respondents, because you always round up (the worst case is $p=0.5$) (1.3.5).

**7.** Advertising spend and sales rise **together in November-December**: the **season** is a confounding variable. Within the same month, the correlation becomes almost zero: the raw number does not prove that advertising increases sales, and it does not prove that it has no effect either. To find out, you need a controlled comparison or an experiment (1.4.3, 1.4.6).

**8.** $1.2\times0.8=0.96$: you lose **4%**, and the starting price is not recovered. Going from 6% to 8% is an increase of **2 points**, or **33%** in relative terms. From 100 to 121 in two years, the average annual rate is $\sqrt{1.21}-1=10\%$ (1.5.1, 1.5.2).

**9.** It becomes `=B3*$F$1`: the reference `B2` is **relative** (it follows the copy), `$F$1` is **absolute** (the rate stays anchored to the same cell) (2.1.2).

**10.** The formula is:

```text
=SUMIFS(Lines!M:M,Lines!E:E,"Website",Lines!C:C,">="&DATE(2025,10,1))
```

Result recalculated by LibreOffice: \$211,433.79, identical to pandas (code above) (2.1.4).

**11.** (1) The lookup column must be the **first one on the left** of the table; (2) the column number is hard-coded and **breaks** when a column is inserted; (3) if you forget the last argument, the match is **approximate** and the result can be wrong without any error. `XLOOKUP` avoids these pitfalls; so does `INDEX` + `MATCH`, provided you write the final 0 of `MATCH` (2.1.6).

**12.** `=VALUE(MID(A2,2,10))`: `MID` extracts the text starting at the second character, `VALUE` converts it into a number. Result: 33133 (code above) (2.1.7).

**13.** `EOMONTH` returns **11/30/2025**; adding 30 to a date gives **12/15/2025**: a date is a number of days (if the cell shows 45991, give it a date format) (2.1.8).

**14.** (1) The pivot table **has not been refreshed** (it keeps a copy of the data); (2) its **source** is a fixed range that does not include the new rows, whereas an Excel table would grow by itself (2.2.5).

**15.** Three layers: raw **data**, **calculations**, **presentation**. Merged cells break sorting, filters, pivot tables, and the copying of formulas: in a data table, a row is an observation and a column a variable (2.4.1, 2.4.2).

**16.** The steps are **recorded and replayable**: you can rerun them on next month's file, reread them, correct them, and explain them. Manual cleaning in a sheet is neither reproducible nor traceable (2.3.1).

**17.** `WHERE` applies **before** aggregation, to rows; the sum does not exist yet. You filter an aggregate with **`HAVING`** (3.1.7).

**18.** `COUNT(*)` $=5$, `COUNT(column)` $=3$ (the `NULL` values are not counted), and `AVG(column)` $=20$ (mean of 10, 20, and 30; the `NULL` values are ignored, not treated as zeros) (3.1.8).

**19.** **1,194** customers.

```sql
SELECT COUNT(*) FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE o.order_id IS NULL;
```

The `LEFT JOIN` keeps all the customers, and the `IS NULL` retains those who have no order (3.2.3).

**20.** Joining "one day" with "several orders" **repeats** the day's row as many times as there are orders on that day; the sum of the spend is therefore multiplied. For 2025, \$75,995 becomes \$2,991,731, about **39 times** too much. Aggregate **before** joining, or join tables with the same grain (3.2.6).

**21.** `ROW_NUMBER`: 1, 2, 3, 4 (the order of the two ties is arbitrary); `RANK`: 1, 2, 2, 4; `DENSE_RANK`: 1, 2, 2, 3 (3.3.3).

**22.** `LAG`: $v/\text{LAG}(v)-1$ gives **+10%** for the second month and **−10%** for the third (code above) (3.3.4).

**23.** A CTE **names a step**: the query reads from top to bottom, and each step can be checked on its own. We cross-check with a second tool because a join that duplicates rows, a shifted date filter, or a rounding falsifies a total **with no visible error** (3.4.1, 3.4.2).

**24.** Typed text can contain SQL (**injection**) and change the query, or even destroy data. Use **parameterized queries**: the query and the values are sent separately (3.5.7).

**25.** `loc` selects by **labels** (both ends included), `iloc` by **positions**. The operators `&` and `|` take precedence over comparisons: without parentheses, `a > 1 & b < 2` does not mean what you want, and `and`/`or` do not work on whole columns (4.1.4, 4.1.5).

**26.** `sep=";"`, `decimal=","`, and `encoding="cp1252"`, possibly with `dtype` (identifiers as text) and `parse_dates` (or an explicit conversion with the `dd/mm/yyyy` format) (4.1.3, 4.3.1).

**27.** **29,827** order lines for **12,946** distinct orders (code above). In pandas: `nunique()` (or `.drop_duplicates()` then `len`) (4.3.2).

**28.** With `merge(..., validate="m:1")`: pandas raises an error if the key on the right is not unique. You can also check beforehand: `table["key"].is_unique` or `table.duplicated("key").sum()` (4.3.3).

**29.** If the `orders` table already holds the amount and the month of each order (4.2.3):

```r
orders |>
  filter(channel == "Website") |>
  mutate(revenue_bt = amount / 1.2) |>
  group_by(month) |>
  summarise(revenue = sum(revenue_bt))
```

**30.** The **wide** format reads well (one column per month) and suits presentation tables; the **long** format (one row per observation) suits calculation, filtering, and charts. In pandas: `melt` (wide to long), `pivot` or `pivot_table` (long to wide); in R: `pivot_longer`, `pivot_wider` (4.3.4).

**31.** A notebook keeps a **hidden state**: you can run the cells out of order, or delete a cell that others depend on. The habit that protects you: **restart and run everything** from top to bottom before sharing, with relative paths and the input data provided (4.4.2, 4.4.3).

**32.** Vectorization applies the operation **to the whole column** in compiled code; a Python loop repeats the interpretation row by row, which is much slower on tens of thousands of rows (4.6.1).

**33.** **Satisfaction from 1 to 5**: ordinal (count, rank, median; the mean is debatable). **City**: nominal (count, mode). **Temperature in °C**: interval (differences and mean, but 20 °C is not "twice as hot" as 10 °C). **Revenue**: ratio (all operations, including ratios) (5.1.2).

**34.** The grain of `orders` is **one order**; that of `order_lines`, **one order line**. Joining the two and then summing a column of `orders` **multiplies** it by the number of lines in each order: this is double counting (5.1.4, 3.2.6).

**35.** An identifier is not a quantity: read as a number, `007421` becomes `7421` and the leading zeros are lost (and two distinct identifiers can become the same). Read identifiers as **text** (5.1.3).

**36.** With no assumption at all, the mean of all the customers lies between $0.24\times3.64+0.76\times1\approx1.63$ (if every nonrespondent were at the bottom) and $0.24\times3.64+0.76\times5\approx4.67$: the interval is very wide, and that is why we study **who** responded (5.3.4).

**37.** Promoters (9–10): $20/50=40\%$; detractors (0–6): $15/50=30\%$; **NPS $=+10$ points** (the 7–8 are "passives" and do not count) (5.3.6).

**38.** **1,068** respondents for ±3 points and **2,401** for ±2 points, in the worst case: dividing the margin of error by 1.5 takes 2.25 times as many responses (5.4.3).

**39.** For example: **selection bias** (draw at random from the population); **nonresponse** (send reminders, compare respondents with those invited, weight); **social desirability** (anonymity, neutral wording); **question wording and order** (pilot test, rotating the order). None of these corrections is perfect (5.4.4).

**40.** Code **429** means "too many requests": you have exceeded the **rate limit**. You wait (following the `Retry-After` header if there is one), space out the calls, and try again with an increasing delay. `robots.txt` states what the publisher allows programs to do; consulting it is a rule of **politeness** and legal prudence, to be completed by the site's terms of use (5.5.2 to 5.5.4).

## Your self-assessment grid

For each row: **I can explain it** / **I can do it** / **to review**.

| Skill | Where to work on it again |
|---|---|
| Summarize a variable: center, spread, shape, outliers | 1.1 |
| Choose a simple distribution and read a normal curve | 1.2 |
| Measure sampling error, calculate a confidence interval | 1.3 |
| Read a correlation and tell it apart from causation | 1.4 |
| Calculate percentages, growth rates, weighted averages, margins | 1.5 |
| Write Excel formulas (conditional, lookup, text, dates) | 2.1 |
| Build a pivot table | 2.2 |
| Import and transform with Power Query | 2.3 |
| Organize a reliable workbook and check it | 2.4 |
| Query a database: SELECT, WHERE, GROUP BY, HAVING | 3.1 |
| Join tables without duplicating rows | 3.2 |
| Use window functions | 3.3 |
| Structure a query with CTEs and check it | 3.4 |
| Work with a pandas DataFrame | 4.1 |
| Do the same thing with the tidyverse | 4.2 |
| Read, group, join, reshape data | 4.3 |
| Deliver a reproducible notebook | 4.4 |
| Recognize data types and levels of measurement, the grain of a table | 5.1 |
| Choose and evaluate a data source | 5.2 |
| Design a survey and correct its biases | 5.3, 5.4 |
| Carry out a first analysis from end to end | Volume project |
