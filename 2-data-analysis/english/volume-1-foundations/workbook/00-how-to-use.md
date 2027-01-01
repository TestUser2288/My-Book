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

```python hide-code
import numpy as np
import pandas as pd

load = lambda name, **kw: pd.read_csv(f"data/{name}.csv", **kw)
ords = load("orders", parse_dates=["order_date"])
o25 = ords[ords["order_date"].dt.year == 2025]
print(pd.crosstab(o25["channel"], o25["delivery_mode"], margins=True, margins_name="Total").to_string())
```
<!--output-->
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

```sql noexec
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

```python hide
print(round(float(t.loc["Website"].sum())), t.loc["Website"].to_dict(), (t.loc["Website"] / t.loc["Website"].sum()).round(4).to_dict())
```
<!--output-->
```text
6078 {'Home delivery': 3374, 'Pickup point': 2272, 'Store pickup': 432} {'Home delivery': 0.5551, 'Pickup point': 0.3738, 'Store pickup': 0.0711}
```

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
