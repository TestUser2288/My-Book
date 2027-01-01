# Chapter 4: Python and R for Analysis

> "A calculation you can redo in one click is worth more than a perfect calculation you will never redo."

One Monday morning, the owner stops you in the hallway:

> "Every Monday I want the same table: the week's sales by channel, compared with the same week last year. Until now, a colleague (who has since left the shop) rebuilt it by hand in a workbook. It took an hour, with a one-in-three chance of picking up the wrong row. Can you automate it?"

You already have two tools to answer with: the spreadsheet (chapter 2) and the SQL language (chapter 3). This chapter adds the third, the one that saves the most time when an analysis **repeats** or **grows**: a programming language designed for data. Analysts commonly use two of them: **Python**, with the **pandas** library, and **R**, with the set of packages called the **tidyverse**. We learn both side by side, on the same problem, and end up with the same numbers.

## The path through this chapter

- **4.1 pandas fundamentals**: a data table in Python (the *DataFrame*), how to read it, select from it, filter it, and add to it.
- **4.2 tidyverse fundamentals**: the same operations in R, with the `dplyr` verbs and the `|>` pipe.
- **4.3 Read, filter, group, reshape**: a messy register export put back in order, aggregates, joins, cross-tabulations, and finally the owner's **Monday table**.
- **4.4 Analysis notebooks**: a document that mixes text, code, and results, and the precautions that make it reproducible.
- **4.5 ➕ R: ggplot2 and Shiny**: the grammar of graphics and an interactive application.
- **4.6 ➕ Python: NumPy, polars, reports with Jupyter**: the computing engine under pandas, a faster alternative, and automatic reports.

> 🧭 **Core path.** Sections 4.1 to 4.4 are enough for the rest of the volume. Sections 4.5 and 4.6, marked ➕, widen the toolbox: read them when the need arises.

## Why a language, when Excel and SQL exist?

A spreadsheet is excellent for looking at data, trying out an idea, or producing a table that someone else will edit. SQL is excellent for querying **large volumes** stored in a database. A programming language brings three more things.

- **Effortless repetition.** A program is a written recipe: you run it again the following Monday, or on another file, without redoing the steps. A mistake corrected in the recipe is corrected for good.
- **Traceability.** The program **says** what was done, line by line: which file was read, which rows were dropped, which columns were computed. A colleague, or you in six months, can reread it and challenge it. A click in a menu leaves no trace.
- **Range.** Cleaning text, fitting a model, drawing a hundred charts, reading ten files at once: what is tedious in a spreadsheet takes a few lines.

The price is a first step up: you have to learn a syntax. This chapter makes that step as gentle as possible, by teaching only the part of the language that an analyst uses to **work with tables**. It does not replace a programming course, and does not try to.

## Python or R?

The question always comes up, and the honest answer is: **both do the job very well**, and the difference has more to do with the habits of the people around you than with what the languages can do.

| | Python (pandas) | R (tidyverse) |
|---|---|---|
| Origin | a general-purpose language that became a data language | a language designed by statisticians |
| Strengths | one language for analysis, automation, the web, and machine learning | statistics, charts (`ggplot2`), reports, very readable chains of steps |
| Syntax for working with a table | **methods** chained with dots: `table.query(...).groupby(...)` | **verbs** linked by a pipe: `filter(...)`, `group_by(...)`, `summarise(...)` |
| Where you will meet it | data teams, IT, industry | research, health, surveys, official statistics |

In an analyst job, you will meet both. Being able to read one while you write the other is a real advantage, and the concepts are the same: **select, filter, compute, group, join, reshape**. You will see that once you understand an operation in one language, you find it again in the other within minutes.

## How to read the code blocks in this chapter

Each idea is shown **twice**: a Python block (with pandas), then an R block (with the tidyverse). The two blocks answer the same question, and **their results agree**: this is the **cross-check**, an analyst's reflex that we practice throughout the volume. When two independent tools give the same number, you have a good reason to trust it; when they differ, you have found something to understand. So that this comparison is more than a claim, a hidden block really makes it, and the book prints the verdict: "identical to the pandas result: TRUE".

Here is a first illustration, before we go into detail: the 2025 revenue, computed by each language. Python reads two files, links them by order number, and adds up the year's amounts.


```python
lines = pd.read_csv("data/order_lines.csv")
orders = pd.read_csv("data/orders.csv", parse_dates=["order_date"])
sales = lines.merge(orders, on="order_id")
revenue_2025 = sales.loc[sales["order_date"].dt.year == 2025, "amount"].sum()
print(round(revenue_2025, 2))
```
<!--output-->
```text
1324763.72
```

R does the same thing, with a `|>` pipe that reads "and then": read the two files, link them, keep 2025, add up.

```r
sales <- read_csv("data/order_lines.csv", show_col_types = FALSE) |>
  left_join(read_csv("data/orders.csv", show_col_types = FALSE), by = "order_id")
revenue <- sales |> filter(year(order_date) == 2025) |> summarise(revenue = sum(amount)) |> pull(revenue)
cat(sprintf("%.2f", revenue), "\n")
```
<!--output-->
```text
1324763.72 
```


```text
identical to the pandas result: TRUE 
```

Both languages give the same revenue for 2025, to the cent. This small program already contains the essence of the chapter: read, link, filter, add up. What remains is to **understand each step** and to know how to chain them.

> 📦 **The data for this chapter.** They come from the shop, which is **simulated** (the data are fictional, generated with fixed seeds): `customers.csv` (6,000 customers), `products.csv` (120 products), `orders.csv` (36,395 orders from 2023 to 2025), `order_lines.csv` (one row per product ordered, with the quantity, the price, and the discount), `returns.csv`, `daily_activity.csv` (one row per day: orders, revenue, weather, promotion), and `register_export_raw.csv`, a **messy** cash register export that we will put back in order in 4.3. The files are in the `data/` folder; the full description is at the beginning of the volume.


## 4.1 pandas fundamentals

**pandas** is the Python library that works with tables: reading a file, sorting, filtering, computing new columns, grouping. This section covers its basic operations, one by one, on the shop's orders. It starts with a few words of Python, just enough to read the examples without getting lost.

### 4.1.1 Python in ten minutes

Python is a language in which you **give names to values** (*variables*), then compute with those names. The `=` sign is not a mathematical equality: it stores a value under a name. Everything after a `#` is a comment, which the computer ignores.

```python
price = 19.9                # a decimal number
quantity = 3                # a whole number
total = price * quantity
print(total)
print(round(total, 2))
```
<!--output-->
```text
59.699999999999996
59.7
```

The first result is surprising: the computer calculates in binary, and most decimal numbers cannot be written exactly in binary, hence a tiny residue. To **display** an amount, we round it with `round`. This detail explains why, throughout the chapter, our amounts are rounded to two decimals before they are displayed or compared.

Two structures come up all the time. A **list** holds items in order, between square brackets; you pick one by its position, **starting from zero**. A **dictionary** holds "key: value" pairs between curly braces; you look up a value by its key. A **function** is a recipe with a name: `def` defines it, `return` sends back the result, and the indentation (four spaces) marks off its body.

```python
channels = ["Shop", "Website", "Social"]
discounts = {"SALE": 0.20, "HELLO": 0.10, "LOYALTY": 0.05}

def discounted_price(price, code):
    return price * (1 - discounts.get(code, 0))     # no known code: discount 0

print(channels[0], len(channels), discounts["SALE"])
print(round(discounted_price(49.9, "LOYALTY"), 2), round(discounted_price(49.9, "NONE"), 2))
```
<!--output-->
```text
Shop 3 0.2
47.4 49.9
```

Finally, Python starts out knowing only a small part of what it can do: for the rest, you **import** libraries. The line `import pandas as pd` loads pandas and gives it the nickname `pd`, which everyone uses. Each function in the library is then called as `pd.function_name`.

> 🧭 **In practice.** You do not need to master any more Python than this for what follows: we mostly use pandas, and you learn its operations by practicing them. When an error message appears, read its **last line**: it almost always says what is wrong (a misspelled name, a missing parenthesis).

### 4.1.2 The DataFrame and the Series

In pandas, a table is called a **DataFrame**: rows (the observations), columns (the variables), and each column has **a single type**. A column taken on its own is a **Series**. Reading always follows the same pattern: `pd.read_csv("file.csv")` returns a DataFrame.

```python
orders = pd.read_csv("data/orders.csv")
print(orders.shape)
print(orders.head(3))
```
<!--output-->
```text
(36395, 7)
   order_id  order_date order_time  customer_id  channel  delivery_mode promo_code
0         1  2023-01-01      15:35         2637  Website  Home delivery        NaN
1         2  2023-01-01      16:32           96     Shop   Store pickup        NaN
2         3  2023-01-01      18:07         3490     Shop   Store pickup        NaN
```

`shape` gives the number of rows and columns; `head(3)` shows the first three rows (five if you give no argument). Always look at your data after reading them: this quick glance catches half of the problems. The **type** of each column is given by `dtypes`.

```python
print(orders.dtypes)
```
<!--output-->
```text
order_id         int64
order_date         str
order_time         str
customer_id      int64
channel            str
delivery_mode      str
promo_code         str
dtype: object
```

Numeric columns have type `int64` (whole numbers) or `float64` (decimals). Text has type `str`, since version 3 of pandas; in older versions you would see `object`, and code written for one almost always works with the other. Notice that `order_date` is read as **text**: pandas does not guess that these are dates. We are going to tell it.

### 4.1.3 Reading a file: the arguments that matter

`read_csv` accepts dozens of arguments. A handful is almost always enough.

| Argument | What it is for | Example |
|---|---|---|
| `sep` | the column separator | `sep=";"` (files made with European settings) |
| `decimal` | the decimal mark | `decimal=","` |
| `encoding` | how accented characters are encoded | `encoding="cp1252"` (old Windows files) |
| `parse_dates` | the columns to read as dates | `parse_dates=["order_date"]` |
| `dtype` | force a column's type | `dtype={"customer_id": "str"}` |
| `usecols`, `nrows` | read only some columns, or only the first rows | `usecols=["line_id", "amount"]`, `nrows=1000` |
| `na_values` | the texts to treat as "missing" | `na_values=["n/a", "-"]` |

So we give dates the right type as soon as we read them. Here is the code that loads all the tables we will need in this chapter.

```python
orders = pd.read_csv("data/orders.csv", parse_dates=["order_date"])
lines = pd.read_csv("data/order_lines.csv")
products = pd.read_csv("data/products.csv")
customers = pd.read_csv("data/customers.csv", parse_dates=["signup_date"])
returns = pd.read_csv("data/returns.csv", parse_dates=["return_date"])
days = pd.read_csv("data/daily_activity.csv", parse_dates=["date"])
print({name: len(t) for name, t in [("orders", orders), ("lines", lines), ("customers", customers), ("returns", returns)]})
print(orders["order_date"].dtype)
```
<!--output-->
```text
{'orders': 36395, 'lines': 83905, 'customers': 6000, 'returns': 5002}
datetime64[us]
```

The type shown for the date, `datetime64`, is the type for **dates and times**: we can now extract the year, the month, or the day of the week, or compare dates. A well-chosen type at reading time saves hours of work later.

> ⚠️ **Pitfall: an identifier is not a number.** A customer number or an order number is read as a whole number, but you do not add it up or average it: "the average customer number" makes no sense. When an identifier starts with zeros (`00123`), reading it as a whole number removes them: in that case, force `dtype="str"`. Section 5.1 will come back to this distinction between data types.

### 4.1.4 Selecting: columns, rows, cells

There are three ways to point to part of a table. **Square brackets** select **columns**: one name gives a Series, a list of names gives a DataFrame.

```python
channel = orders["channel"]                    # one column: a Series
extract = orders[["order_id", "channel"]]      # two columns: a DataFrame
print(type(channel).__name__, extract.shape)
```
<!--output-->
```text
Series (36395, 2)
```

`.loc` selects by **label** (the names of the rows and columns); `.iloc` selects by **position** (the rank, starting from zero). The two look alike but behave **differently** on one point: with `.loc`, the end bound is **included**; with `.iloc`, it is **excluded**.

```python
print(orders.loc[0:2, ["order_id", "channel"]])
print(orders.iloc[0:2, [0, 4]])
```
<!--output-->
```text
   order_id  channel
0         1  Website
1         2     Shop
2         3     Shop
   order_id  channel
0         1  Website
1         2     Shop
```

The first command returns three rows (labels 0, 1, and 2), the second returns two (positions 0 and 1). This is one of the most common sources of beginners' errors: when in doubt, count the rows you get.

### 4.1.5 Filtering: keeping the rows that meet a condition

Filtering means keeping the rows for which a condition is true. You write the condition as a calculation, which produces a column of true and false values, and you pass it between square brackets. To combine several conditions, use `&` (and), `|` (or), and `~` (not), **with parentheses around each condition** when you write them in a single expression.

How many orders were placed on the website in 2025 with the code `SALE`?

```python
is_website = orders["channel"] == "Website"
in_2025 = orders["order_date"].dt.year == 2025
with_sale = orders["promo_code"] == "SALE"
print(len(orders[is_website & in_2025 & with_sale]))
```
<!--output-->
```text
495
```

Three conditions, each with its own name, are easier to reread than one endless line. The `query` method lets you write the same filter as text, which is often more readable; `isin` tests whether a value belongs to a list; `between` tests whether it falls in an interval (bounds included).

```python
n_query = len(orders.query("channel == 'Website' and order_date >= '2025-01-01' and promo_code == 'SALE'"))
n_isin = orders["channel"].isin(["Shop", "Social"]).sum()
n_nov = orders["order_date"].between("2025-11-01", "2025-11-30").sum()
print(n_query, n_isin, n_nov)
```
<!--output-->
```text
495 20932 1509
```

We find the 495 orders of the first filter again (written another way), then 20,932 orders placed in the shop or on social media, and 1,509 orders in November 2025. Section 4.2 makes the same counts in R.

### 4.1.6 Computed columns and sorting

To create a column, you give it a name and a calculation on other columns, row by row. The `assign` method does this without changing the original table: it returns a **new** table. On the order lines, let us compute the amount before discount and the discount in dollars, then check that the file is consistent.

```python
l2 = lines.assign(
    gross=lambda d: d["quantity"] * d["unit_price"],
    discount_usd=lambda d: d["gross"] * d["discount_pct"] / 100,
)
print((l2["gross"] - l2["discount_usd"] - l2["amount"]).abs().max().round(2))
```
<!--output-->
```text
0.01
```

The notation `lambda d: …` reads "for a table `d`, compute …": it lets the second column use the first one, which has only just been created. The largest gap is no more than one cent (in fact half a cent, shown as `0.01` after rounding): `amount = quantity × price × (1 − discount)` holds for **every** row, up to the rounding of the amount to the cent. The file is consistent, and we can rely on `amount`.

To sort, use `sort_values` and specify the column and the direction. The five most expensive lines:

```python
print(l2.sort_values("amount", ascending=False).head(5)[["line_id", "quantity", "unit_price", "discount_pct", "amount"]])
```
<!--output-->
```text
       line_id  quantity  unit_price  discount_pct  amount
68711    68712         4      157.49             0  629.96
78316    78317         4      157.49             0  629.96
70637    70638         4      157.49             0  629.96
64160    64161         4      157.49             0  629.96
23327    23328         4      152.90             0  611.60
```

### 4.1.7 Missing values and counts

An empty cell is read as **`NaN`** ("not a number"), the pandas missing value. `isna()` detects it, and the sum of the true values gives the number of missing values per column.

```python
print(orders.isna().sum())
```
<!--output-->
```text
order_id             0
order_date           0
order_time           0
customer_id          0
channel              0
delivery_mode        0
promo_code       30652
dtype: int64
```

Only `promo_code` has missing values, for a **business** reason: an empty cell means "no promo code". It is not a lost piece of data. To count cleanly, we say so explicitly with `fillna`, then `value_counts` gives the frequency of each value; with `normalize=True`, it gives proportions.

```python
codes = orders["promo_code"].fillna("none")
print((codes.value_counts(normalize=True) * 100).round(1))
```
<!--output-->
```text
promo_code
none       84.2
SALE        8.3
LOYALTY     6.7
HELLO       0.9
Name: proportion, dtype: float64
```

> ⚠️ **Pitfall: `NaN` is equal to nothing, not even to itself.** `orders["promo_code"] == np.nan` returns only false values: to test for a missing value, always use `isna()` (or `notna()`). Also, most calculations (sum, mean) **ignore** `NaN`: a mean on a half-empty column is a mean over half of the rows, and nothing tells you so. Always ask how many values are missing **before** you calculate.

### 4.1.8 Method chaining

Each pandas method returns a table, to which you can apply the next method: so you can **chain** the steps, one per line, inside parentheses. The result reads from top to bottom like a recipe. For each channel, what share of the 2025 orders was placed with a promo code?

```python
promo_share = (
    orders
    .loc[orders["order_date"].dt.year == 2025]
    .assign(with_code=lambda d: d["promo_code"].notna())
    .groupby("channel")["with_code"].mean()
    .mul(100).round(1)
)
print(promo_share)
```
<!--output-->
```text
channel
Shop       15.1
Social     15.0
Website    15.8
Name: with_code, dtype: float64
```

The share is about 15% in all three channels: promo codes do not belong to any channel in particular. Each line of the program is a step: keep 2025, add a "has a code" indicator, group by channel, take the mean of the indicator (the mean of true and false values is the proportion of true ones), express it as a percentage. This is precisely the style that the tidyverse makes even more natural, as we will see in 4.2.

One last property is worth knowing: in pandas 3, an extract from a table always behaves as **an independent copy**. Changing the extract never touches the original table, which removes a whole class of errors that haunted earlier versions.

```python
extract = orders.loc[orders["channel"] == "Website"]      # no need for .copy() with pandas 3
extract["channel"] = "X"
print(orders["channel"].unique().tolist())
```
<!--output-->
```text
['Website', 'Shop', 'Social']
```

> ✅ **Key takeaways.** A pandas table is a *DataFrame*. You **read** it by specifying the separator, decimal mark, encoding, and date columns; you **select** with `[]`, `.loc` (labels, end included), and `.iloc` (positions, end excluded); you **filter** with conditions combined by `&`, `|`, `~`; you **compute** with `assign`; you **count** with `value_counts`; you **chain** the steps inside parentheses. A missing value is detected with `isna()`, never with `==`.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 and 4.2, exercises 4.1 to 4.5.


## 4.2 tidyverse fundamentals

The **tidyverse** is a set of R packages that share one philosophy: tidy tables (one row per observation, one column per variable) and simple **verbs**, which read like sentences and are linked by a **pipe**. This section repeats, in R, the operations of section 4.1, on the same data and with the same results.

### 4.2.1 R, packages, and the pipe

Like Python, R is a language in which you store values under names. Two differences stand out right away: assignment is written with an arrow `<-` (`x <- 5`), and positions **start at 1** (the first item of a list is number 1, not number 0). The basic structures are **vectors** (`c(...)`, whose elements can have names) and **functions**.

```r
channels <- c("Shop", "Website", "Social")
discounts <- c(SALE = 0.20, HELLO = 0.10, LOYALTY = 0.05)
discounted_price <- function(price, code) price * (1 - ifelse(code %in% names(discounts), discounts[code], 0))
cat(channels[1], length(channels), discounts["SALE"], "\n")
cat(round(discounted_price(49.9, "LOYALTY"), 2), round(discounted_price(49.9, "NONE"), 2), "\n")
```
<!--output-->
```text
Shop 3 0.2 
47.4 49.9 
```

We get exactly the values of the Python program in 4.1.1 (the `ifelse` function plays the part of `get` with a default value). For the rest, R comes with **packages** that you install once (`install.packages("tidyverse")`) and load in each session with `library`. The `tidyverse` package loads several at once: `readr` to read files, `dplyr` to work with tables, `tidyr` to reshape them, `ggplot2` for charts, `stringr` for text, `lubridate` for dates, `forcats` for categories.

```r
library(tidyverse)
orders <- read_csv("data/orders.csv", show_col_types = FALSE)
orders |> head(3)
```
<!--output-->
```text
# A tibble: 3 × 7
  order_id order_date order_time customer_id channel delivery_mode promo_code
     <dbl> <date>     <time>           <dbl> <chr>   <chr>         <chr>     
1        1 2023-01-01 15:35             2637 Website Home delivery <NA>      
2        2 2023-01-01 16:32               96 Shop    Store pickup  <NA>      
3        3 2023-01-01 18:07             3490 Shop    Store pickup  <NA>      
```

(This book does not reproduce the messages printed when packages load.) An R table is called a **tibble**: a data frame with a more readable display, which shows the type of each column under its name (`<dbl>` for a decimal number, `<chr>` for text, `<date>` for a date) and prints only what fits on the screen. Two remarks on this result. First, **`readr` recognizes dates in ISO format** (`2023-01-01`) as it reads them, whereas pandas needs `parse_dates`. Second, the row numbers of a tibble are only a display: the table has no "index" like the pandas one.

The **pipe** `|>` is R's central tool for analysis. It takes what is on its left and passes it as the first argument to the function on its right: `orders |> head(3)` is equivalent to `head(orders, 3)`. A chain of verbs then reads from top to bottom, **"and then"**: "take the orders, **and then** keep those of 2025, **and then** group by channel…".

### 4.2.2 Reading with readr

`read_csv` reads a file separated by commas; `read_csv2` reads a file made with European settings (semicolon separator, decimal comma). For finer control, the `locale` argument sets the decimal mark and the encoding, and `col_types` forces the column types. Let us load all the tables of the chapter, then take a look with `glimpse`, the equivalent of `dtypes` plus a few values.

```r
lines <- read_csv("data/order_lines.csv", show_col_types = FALSE)
products <- read_csv("data/products.csv", show_col_types = FALSE)
customers <- read_csv("data/customers.csv", show_col_types = FALSE)
returns <- read_csv("data/returns.csv", show_col_types = FALSE)
days <- read_csv("data/daily_activity.csv", show_col_types = FALSE)
cat(nrow(orders), nrow(lines), nrow(customers), nrow(returns), "\n")
glimpse(orders)
```
<!--output-->
```text
36395 83905 6000 5002 
Rows: 36,395
Columns: 7
$ order_id      <dbl> 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 2…
$ order_date    <date> 2023-01-01, 2023-01-01, 2023-01-01, 2023-01-01, 2023-01-01, 2023-01-01, 202…
$ order_time    <time> 15:35:00, 16:32:00, 18:07:00, 17:10:00, 12:00:00, 19:32:00, 18:10:00, 15:52…
$ customer_id   <dbl> 2637, 96, 3490, 743, 2931, 3017, 1418, 1038, 2689, 995, 3722, 4054, 495, 654…
$ channel       <chr> "Website", "Shop", "Shop", "Shop", "Shop", "Shop", "Shop", "Shop", "Website"…
$ delivery_mode <chr> "Home delivery", "Store pickup", "Store pickup", "Store pickup", "Store pick…
$ promo_code    <chr> NA, NA, NA, NA, NA, NA, "LOYALTY", NA, "LOYALTY", NA, NA, "SALE", NA, NA, NA…
```

The four row counts are the ones pandas gave in 4.1.3. The `glimpse` summary lists each column with its type and its first values: this is the "look at your data" reflex that comes before anything else.


```text
identical to the pandas result: TRUE 
```

### 4.2.3 The dplyr verbs

Five verbs cover most of the daily work on a table, plus `count` and `left_join`.

| Verb | Role | pandas equivalent |
|---|---|---|
| `select()` | choose columns | `df[["a", "b"]]` |
| `filter()` | keep rows | `df[condition]`, `df.query()` |
| `mutate()` | create or change columns | `df.assign()` |
| `arrange()` | sort | `df.sort_values()` |
| `summarise()` with `group_by()` | summarize, by group | `df.groupby().agg()` |
| `count()` | count the rows for each value | `df.value_counts()` |
| `left_join()` | link two tables | `df.merge(how="left")` |

Let us start with `filter`. Conditions separated by a comma must **all** be met (an "and"); `%in%` tests whether a value belongs to a vector, and `between` whether it falls in an interval. Here are the three counts of 4.1.5.

```r
n1 <- orders |> filter(channel == "Website", year(order_date) == 2025, promo_code == "SALE") |> nrow()
n2 <- orders |> filter(channel %in% c("Shop", "Social")) |> nrow()
n3 <- orders |> filter(between(order_date, as.Date("2025-11-01"), as.Date("2025-11-30"))) |> nrow()
cat(n1, n2, n3, "\n")
```
<!--output-->
```text
495 20932 1509 
```

```text
identical to the pandas result: TRUE 
```

Three numbers identical to those of pandas (495, 20,932, and 1,509). Note two differences in the writing. R knows that a missing value in a condition gives neither true nor false, and **drops** the row, while pandas treats `NaN == "SALE"` as false: the result is the same. And `mutate` lets a column use the one just created **immediately**, without the `lambda` notation of pandas.

```r
l2 <- lines |> mutate(gross = quantity * unit_price, discount_usd = gross * discount_pct / 100)
cat(round(max(abs(l2$gross - l2$discount_usd - l2$amount)), 2), "\n")
l2 |> arrange(desc(amount)) |> select(line_id, quantity, unit_price, discount_pct, amount) |> head(5)
```
<!--output-->
```text
0.01 
# A tibble: 5 × 5
  line_id quantity unit_price discount_pct amount
    <dbl>    <dbl>      <dbl>        <dbl>  <dbl>
1   64161        4       157.            0   630.
2   68712        4       157.            0   630.
3   70638        4       157.            0   630.
4   78317        4       157.            0   630.
5   10446        4       153.            0   612.
```

A descending sort is written `desc()`, and `select` chooses the columns to display. We find the amounts of 4.1.6 again, but not exactly the same lines: four lines are **tied** at \$629.96 and three at \$611.60, and each tool orders them in its own way, so there is nothing unique about fifth place. (The tibble displays only three significant digits, hence `157.` for 157.49: the **display** is rounded, not the value.) That leaves the pair `group_by` and `summarise`, which reproduces the grouping of 4.1.8: the share of 2025 orders placed with a promo code, by channel.

```r
promo_share_r <- orders |>
  filter(year(order_date) == 2025) |>
  group_by(channel) |>
  summarise(promo_share = round(100 * mean(!is.na(promo_code)), 1))
promo_share_r
```
<!--output-->
```text
# A tibble: 3 × 2
  channel promo_share
  <chr>         <dbl>
1 Shop           15.1
2 Social         15  
3 Website        15.8
```

```text
identical to the pandas result: TRUE 
```

The `!` means "not": `!is.na(promo_code)` is true when a code exists, and the mean of true and false values is the proportion of true ones, as in Python. Finally, the verb `count` counts the rows for each value; it is the short version of `group_by` followed by `summarise(n = n())`.

```r
orders |> count(channel, sort = TRUE)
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

### 4.2.4 Dates, text, and categories: lubridate, stringr, forcats

Three tidyverse packages make common operations on dates, text, and categories more pleasant. **lubridate** extracts the parts of a date (`year`, `month`, `isoweek`) and rounds a date down to the start of its month (`floor_date`). **stringr** works on text (`str_to_title`, `str_detect`, `str_replace`). **forcats** orders and groups categories (`fct_infreq` ranks them by frequency).

```r
orders |> mutate(month = floor_date(order_date, "month")) |> count(month) |> head(3)
str_to_title(c("ÉTAGÈRE RUSTIC", "rug nordic"))
levels(fct_infreq(orders$promo_code))
```
<!--output-->
```text
# A tibble: 3 × 2
  month          n
  <date>     <int>
1 2023-01-01   785
2 2023-02-01   642
3 2023-03-01   801
[1] "Étagère Rustic" "Rug Nordic"    
[1] "SALE"    "LOYALTY" "HELLO"  
```

The first result gives the number of orders in the first three months; the second restores capital initials (and handles accented letters correctly); the third lists the promo codes from the most to the least frequent. In Python, the same operations are `dt.to_period("M")`, `str.title()`, and `value_counts()`: the logic is the same, only the syntax differs.

### 4.2.5 pandas and tidyverse equivalents

Once you understand the logic, moving from one language to the other is a matter of translation. The following table serves as a cheat sheet.

| Operation | pandas (Python) | tidyverse (R) |
|---|---|---|
| Read a CSV | `pd.read_csv("f.csv")` | `read_csv("f.csv")` |
| See the structure | `df.dtypes`, `df.head()` | `glimpse(df)`, `head(df)` |
| Choose columns | `df[["a", "b"]]` | `select(df, a, b)` |
| Filter | `df[df["a"] > 3]`, `df.query("a > 3")` | `filter(df, a > 3)` |
| Create a column | `df.assign(c=lambda d: d.a * 2)` | `mutate(df, c = a * 2)` |
| Sort | `df.sort_values("a", ascending=False)` | `arrange(df, desc(a))` |
| Summarize by group | `df.groupby("g").agg(m=("a", "mean"))` | `group_by(df, g)` then `summarise(m = mean(a))` |
| Count | `df["g"].value_counts()` | `count(df, g)` |
| Join | `df.merge(t, on="k", how="left")` | `left_join(df, t, by = "k")` |
| Missing? | `df["a"].isna()` | `is.na(df$a)` |
| Wide to long | `df.melt(...)` | `pivot_longer(df, ...)` |
| Long to wide | `df.pivot_table(...)` | `pivot_wider(df, ...)` |

### 4.2.6 What surprises you when you switch from one to the other

Three differences cause most translation errors. The first, which we have already seen: Python counts positions **from zero**, R **from one**. The second: **assignment** is written `=` in Python and `<-` in R, where `=` is mostly used to name the arguments of a function; the **equality** test, on the other hand, is written `==` in both languages. The third is sneakier: the **default** treatment of missing values.

```python
x = pd.Series([1.0, 2.0, np.nan])
print(x.sum(), x.mean())
```
<!--output-->
```text
3.0 1.5
```

```r
x <- c(1, 2, NA)
sum(x); mean(x); mean(x, na.rm = TRUE)
```
<!--output-->
```text
[1] NA
[1] NA
[1] 1.5
```

Python (pandas) **ignores** missing values and returns 3 for the sum and 1.5 for the mean. R **propagates** the missing value: the sum of a vector that contains an `NA` is `NA`, so you have to write `na.rm = TRUE` to ignore it. Neither choice is wrong, but they lead to opposite bugs: in pandas, you forget that a calculation left out some rows; in R, you notice right away that an `NA` is lying around. The lesson applies everywhere: **always count your missing values before you calculate**.

> ✅ **Key takeaways.** The tidyverse organizes its verbs by function: `select` (columns), `filter` (rows), `mutate` (calculations), `arrange` (sorting), `group_by` + `summarise` (summaries), `count`, `left_join`; the `|>` pipe links them, like the dots of pandas method chaining. The results are those of pandas, only the syntax changes; the pitfalls are indexing (from 1) and missing values (propagated by default).

> 📒 **Practice.** Workbook, chapter 4: application 4.3, exercise 4.6.


## 4.3 Read, filter, group, reshape

The previous sections laid down the basic operations. This one puts them to work on an analyst's cases: putting a messy export back in order, summarizing by group, linking tables, changing the shape of a table, computing moving averages, and comparing weeks from one year to the next. It ends with the answer to the owner: **the Monday table**.

### 4.3.1 Reading a messy export

The file `register_export_raw.csv` is an export from the cash register of the physical shop for the week of November 3 to 9, 2025. The register was set up with European settings, and the file looks like what a lot of management software produces: made to be **read by a human**, not by a program. Before reading it with pandas, let us look at it as it is, line by line.

```python
with open("data/register_export_raw.csv", encoding="cp1252") as f:
    raw_lines = f.read().splitlines()
print("\n".join(raw_lines[:6]))
print("...")
print(raw_lines[-1])
```
<!--output-->
```text
Register export - Shop;;;;;;;
Period: 03/11/2025 to 09/11/2025;;;;;;;
;;;;;;;
Ticket no.;Date;Time;Item;Category;Qty;Unit price;Amount
T33133;03/11/2025;09:00;BOX RUSTIC;Home;2;52,43;104,86
T33137;03/11/2025;10:35;Rug nordic;Home;1;64,79;64,79
...
;;;;;;Total;11561,47
```

We can see five typical defects. Three **title** lines come before the column headers. The separator is the **semicolon**, and decimals are written with a **comma** (`52,43`). Dates are in **day/month/year** format: `03/11/2025` is November 3, not March 11. The last line is a **total**, which is not a sale. And, as we will see, the header **is repeated** in several places (the software prints it again on each "page"). A sixth defect is invisible: the file is encoded in `cp1252`, the old encoding of Windows files, and not in UTF-8. Read with the wrong encoding, it produces an error or garbled accents (here, those of `Décor`).

```python
try:
    pd.read_csv("data/register_export_raw.csv", sep=";")
except UnicodeDecodeError as e:
    print(type(e).__name__, "-", e.reason)
```
<!--output-->
```text
UnicodeDecodeError - invalid continuation byte
```

With the right arguments, the file can be read. We skip the three title lines with `skiprows=3`.

```python
raw = pd.read_csv("data/register_export_raw.csv", sep=";", encoding="cp1252", skiprows=3)
print(raw.shape)
print(raw["Qty"].dtype, raw["Amount"].dtype)
```
<!--output-->
```text
(285, 8)
str str
```

There are 285 rows, but the result is disappointing: even the quantity is read as **text**. The reason is that the column contains words (the repeated header line): a single non-numeric cell is enough for the whole column to be read as text. Prices and amounts also have their decimal comma, and the word "Total" has slipped into the price column. So we must remove these stray lines **before** converting. We keep the rows whose ticket number is filled in and is not the text "Ticket no.", then we convert the dates (in `%d/%m/%Y` format) and the numbers (replacing the decimal comma with a point).

```python
register = raw[raw["Ticket no."].notna() & (raw["Ticket no."] != "Ticket no.")].copy()
print(len(raw) - len(register), "rows removed:", raw["Ticket no."].isna().sum(), "total,", (raw["Ticket no."] == "Ticket no.").sum(), "repeated headers")
file_total = float(raw.iloc[-1]["Amount"].replace(",", "."))
register["Date"] = pd.to_datetime(register["Date"], format="%d/%m/%Y")
for col in ["Qty", "Unit price", "Amount"]:
    register[col] = pd.to_numeric(register[col].str.replace(",", "."))
print(register[["Date", "Qty", "Unit price", "Amount"]].dtypes)
```
<!--output-->
```text
5 rows removed: 1 total, 4 repeated headers
Date          datetime64[us]
Qty                    int64
Unit price           float64
Amount               float64
dtype: object
```

That leaves the **missing values**: eight rows have no amount. We can **rebuild** it (quantity × unit price), but before doing so, let us check that this calculation is legitimate and measure its effect by comparing it with the total that the file itself announces. This comparison is a reflex: **every transformation must be reconciled with a known figure**.

```python
print(register["Amount"].isna().sum())
missing = register[register["Amount"].isna()]
tickets = missing["Ticket no."].str[1:].astype(int)
print(orders.loc[orders["order_id"].isin(tickets), ["order_id", "promo_code"]].dropna())
print(missing.loc[missing["Ticket no."] == "T33353", ["Item", "Qty", "Unit price"]])
register["Amount"] = register["Amount"].fillna((register["Qty"] * register["Unit price"]).round(2))
print(round(register["Amount"].sum(), 2), file_total, round(register["Amount"].sum() - file_total, 2))
```
<!--output-->
```text
8
       order_id promo_code
33352     33353    LOYALTY
           Item  Qty  Unit price
205  Box rustic    1       52.43
11564.09 11561.47 2.62
```

The rebuilt total is \$11,564.09, and the file announces \$11,561.47: **a gap of \$2.62**. Where does it come from? A ticket's number is the order's number in our tables (ticket `T33353` is order 33353), which is how we were able to look up the promo codes. One of the eight tickets without an amount (number 33353) was paid with the code `LOYALTY`, which gives a 5% discount, and the calculation "quantity × price" ignores discounts. Five percent of \$52.43, the price of the line concerned, is \$2.62. The gap is explained to the cent: we **know** that the remaining 280 rows are reliable, and that the rebuilt total is too high by one discount that the register does not give us. In practice, we would keep the rebuilt values and document them (chapter 4 of Volume II deals with documenting transformations).

The last defect is the **text**. Some items are in capitals (`BOX RUSTIC`) and some categories in lowercase (`home`), which creates false duplicates: for pandas, `Home` and `home` are two categories.

```python
print(register["Category"].nunique(), register["Item"].nunique())
register["Category"] = register["Category"].str.capitalize()
register["Item"] = register["Item"].str.capitalize()
print(register["Category"].nunique(), register["Item"].nunique())
```
<!--output-->
```text
10 71
6 58
```

A consistent format brings the 10 apparent categories down to 6, which are the real ones, and the 71 apparent items down to 58. Let us do the same work in R. The `readr` package reads everything as text with `col_types = cols(.default = col_character())`, then `dmy` converts day-month-year dates and `parse_number` converts the numbers, with the decimal comma declared in `locale` (it describes **the file**, not your own computer's settings). The function `coalesce` replaces a missing value with another value, and `str_to_sentence` capitalizes the first letter.

```r
raw <- read_delim("data/register_export_raw.csv", delim = ";", skip = 3, col_types = cols(.default = col_character()),
                  locale = locale(encoding = "cp1252", decimal_mark = ","))
number <- function(x) parse_number(x, locale = locale(decimal_mark = ","))
register_r <- raw |>
  filter(!is.na(`Ticket no.`), `Ticket no.` != "Ticket no.") |>
  mutate(Date = dmy(Date), across(c(Qty, `Unit price`, Amount), number)) |>
  mutate(Amount = coalesce(Amount, round(Qty * `Unit price`, 2)),
         across(c(Category, Item), str_to_sentence))
cat(nrow(register_r), round(sum(register_r$Amount), 2), n_distinct(register_r$Category), n_distinct(register_r$Item), "\n")
```
<!--output-->
```text
280 11564.09 6 58 
```


```text
identical to the pandas result: TRUE 
```

Same number of rows (280), same total, same counts of categories and items. Notice how the R program, with its verbs, reads almost like the list of defects we have just gone through: that is the point of the "and then" style.

> 🧭 **In practice: the routine for an unfamiliar file.** (1) Look at the raw text before reading. (2) Read **everything as text** if you have any doubt about the types. (3) Remove the stray lines (titles, totals, repeated headers). (4) Convert types, dates, and numbers. (5) Handle the missing values, knowing why they are missing. (6) Standardize the text. (7) **Reconcile** with a known total. Volume II devotes a whole chapter to these tasks; remember from now on that each step must be written down in code, not done by hand.

### 4.3.2 Grouping: a question, a group, a calculation

Almost every analysis question comes down to: "how much, **by** what?" Grouping (*split-apply-combine*) cuts the table into groups, computes a summary in each one, then puts the results together. To get started, we need a **sales** table that links, row by row, the order (date, channel), the product (category, cost), and the amount. This is the job of a **join**, whose mechanism section 4.3.3 will explain in detail; let us take it for granted for now.

```python
sales = (lines.merge(orders, on="order_id")
              .merge(products[["product_id", "category", "purchase_cost"]], on="product_id", validate="m:1")
              .assign(year=lambda d: d["order_date"].dt.year))
summary = (sales.groupby("channel")
           .agg(revenue=("amount", "sum"), orders=("order_id", "nunique"), average_line=("amount", "mean"))
           .assign(average_order=lambda d: d["revenue"] / d["orders"]).round(1))
print(summary)
```
<!--output-->
```text
           revenue  orders  average_line  average_order
channel                                                
Shop     1712728.8   16975          43.5          100.9
Social    397741.7    3957          43.8          100.5
Website  1542686.8   15463          43.5           99.8
```

`groupby("channel")` splits by channel; `agg` computes **several** summaries at once, each with the name of its result column (`revenue=("amount", "sum")` reads "`revenue` is the sum of `amount`"). `nunique` counts **distinct** values: an order has several lines, so each order number must be counted once. This small table holds an important lesson: the owner asked for the "average order value", but the average **of what**? The average amount **of a line** is about \$43.50 in all three channels; the average amount **of an order** is about \$100. Both are correct, they answer two different questions, and mistaking one for the other leads to the wrong decision. Here the average order value is \$100.90 in the shop, \$100.50 on social media, and \$99.80 on the website: almost identical, despite very different revenues.

Grouping is also used to compute **shares**. The `transform` method returns, for each row, the result of the group it belongs to (here, the total revenue of the year): we can then compute each channel's share without losing the detail of the rows.

```python
revenue_year_channel = sales.groupby(["year", "channel"], as_index=False)["amount"].sum()
year_total = revenue_year_channel.groupby("year")["amount"].transform("sum")
revenue_year_channel["share_pct"] = (revenue_year_channel["amount"] / year_total * 100).round(1)
print(revenue_year_channel.pivot(index="year", columns="channel", values="share_pct"))
```
<!--output-->
```text
channel  Shop  Social  Website
year                          
2023     52.1    10.8     37.1
2024     46.9    10.8     42.2
2025     42.3    11.0     46.6
```

The table is easy to read: in 2023, the shop brings in 52.1% of revenue and the website 37.1%; in 2025, the website (46.6%) has overtaken the shop (42.3%), while social media stays stable, around 11%. The owner was asking whether the website is "taking customers away from the shop": the question is subtler than that (the shop's revenue fell from 2023 to 2024, then leveled off), but the underlying **trend** is there, and it comes from this first grouping. A falling share does not prove, though, that customers moved from one channel to another: for that, we would have to follow the customers themselves.

Here is the same work in R. `group_by` followed by `summarise` computes the summaries; `n_distinct` is the equivalent of `nunique`.

```r
sales_r <- lines |>
  left_join(orders, by = "order_id") |>
  left_join(select(products, product_id, category, purchase_cost), by = "product_id") |>
  mutate(year = year(order_date))
summary_r <- sales_r |> group_by(channel) |>
  summarise(revenue = sum(amount), orders = n_distinct(order_id), average_line = mean(amount)) |>
  mutate(average_order = revenue / orders, across(where(is.numeric), \(x) round(x, 1)))
summary_r
```
<!--output-->
```text
# A tibble: 3 × 5
  channel  revenue orders average_line average_order
  <chr>      <dbl>  <dbl>        <dbl>         <dbl>
1 Shop    1712729.  16975         43.5         101. 
2 Social   397742.   3957         43.8         100. 
3 Website 1542687.  15463         43.5          99.8
```


```text
identical to the pandas result: TRUE 
```

For the share by year, `mutate` applied to a **grouped** table plays the part of `transform`: the sum inside `mutate` is computed within each group.

```r
sales_r |> group_by(year, channel) |> summarise(revenue = sum(amount), .groups = "drop_last") |>
  mutate(share_pct = round(100 * revenue / sum(revenue), 1)) |> select(-revenue) |> pivot_wider(names_from = channel, values_from = share_pct)
```
<!--output-->
```text
# A tibble: 3 × 4
# Groups:   year [3]
   year  Shop Social Website
  <dbl> <dbl>  <dbl>   <dbl>
1  2023  52.1   10.8    37.1
2  2024  46.9   10.8    42.2
3  2025  42.3   11      46.6
```

The shares are those of pandas (and, here again, the display of a tibble is rounded: `101.` for an average order value of \$100.90 in the previous table, while the stored value really is 100.9). The result is printed with a note, "Groups: year": the table stayed **grouped** by year after `summarise`, which changes the behavior of the verbs that follow. The argument `.groups = "drop"` or the function `ungroup()` removes this grouping: it is a classic dplyr pitfall, which explains some surprising results when you forget to ungroup.

### 4.3.3 Joining: linking two tables with a key

A **join** links the rows of two tables that share a value, the **key**: the order number links `lines` to `orders`, the product number links `lines` to `products`. Three variants cover most cases.

| Join | Rows kept | pandas | dplyr |
|---|---|---|---|
| **left** | all the rows of the left table; the columns from the right are missing when there is no match | `how="left"` | `left_join` |
| **inner** | only the rows that have a match on both sides | `how="inner"` | `inner_join` |
| **full** | all the rows of both tables | `how="outer"` | `full_join` |

Without a `how` argument, `merge` makes an **inner** join: that is what we have done so far, without losing anything, because every line has its order and its product. The **left** join is the most useful: you start from the table you care about (the sales lines) and **add** information to it, without losing any rows. The main danger is **row multiplication**: if the key is not unique in the right table, each left row is duplicated as many times as it has matches, and all the totals are wrong **without any error appearing**. Let us simulate this by adding a duplicate of product number 1 to the product catalog.

```python
duplicated = pd.concat([products, products.head(1)])
print(len(lines.merge(products, on="product_id")), len(lines.merge(duplicated, on="product_id")))
try:
    lines.merge(duplicated, on="product_id", validate="m:1")
except Exception as e:
    print(type(e).__name__, "-", str(e).split(";")[0])
```
<!--output-->
```text
83905 85345
MergeError - Merge keys are not unique in right dataset
```

With the correct catalog, the join keeps the 83,905 rows; with the duplicate, it produces 85,345, which is 1,440 more: the number of order lines for product 1, **counted twice**. The revenue of this product would be doubled with no warning. The argument `validate="m:1"` ("many to one") tells pandas what we expect: several rows on the left for a single one on the right. If this is not the case, pandas **refuses** and raises an error. It is insurance that costs a few characters: get into the habit of writing it.

In dplyr, the equivalent argument is `relationship = "many-to-one"`.

```r
duplicated_r <- bind_rows(products, head(products, 1))
cat(nrow(suppressWarnings(left_join(lines, products, by = "product_id"))),
    nrow(suppressWarnings(left_join(lines, duplicated_r, by = "product_id"))), "\n")
tryCatch(left_join(lines, duplicated_r, by = "product_id", relationship = "many-to-one"),
         error = function(e) cat("error:", conditionMessage(e) |> str_split_1("\n") |> head(1), "\n"))
```
<!--output-->
```text
83905 85345 
error: Each row in `x` must match at most 1 row in `y`. 
```

Same numbers, same refusal. (By default, dplyr only gives a **warning** when it detects a "many-to-many" relationship; we have hidden it here, but in real life never ignore it.) Now let us use our joins. Two questions the owner has had for a long time: what is the **margin** by category, and what share of the lines is **returned**? We recognize a return by the presence of the line in `returns`.

```python
returned = lines[["line_id"]].assign(returned=lines["line_id"].isin(returns["line_id"]))
return_rate = (sales.merge(returned, on="line_id").groupby("category")["returned"].mean() * 100).round(1)
margin = sales.assign(margin=lambda d: d["amount"] - d["quantity"] * d["purchase_cost"]).groupby("category")[["margin", "amount"]].sum()
cat_table = pd.DataFrame({"return_rate_pct": return_rate, "margin_rate_pct": (margin["margin"] / margin["amount"] * 100).round(1)})
print(cat_table)
```
<!--output-->
```text
            return_rate_pct  margin_rate_pct
category                                    
Bath                    6.1             45.0
Cookware                6.1             46.9
Décor                   6.0             49.0
Garden                  6.2             47.5
Home                    5.9             47.4
Stationery              5.4             46.3
```

Return rates are almost identical from one category to another (between 5.4% and 6.2%), and the margin rate (margin divided by the selling price, see 1.5) ranges from 45.0% for bath products to 49.0% for décor. Be careful: this quick rate compares an amount with tax to a cost before tax, so it is flattering; the before-tax calculation of section 1.5 gives lower rates, but the same category comes first and the same one last. Here is the same calculation in R.

```r
returned_r <- lines |> mutate(returned = line_id %in% returns$line_id) |> select(line_id, returned)
cat_table_r <- sales_r |> left_join(returned_r, by = "line_id") |> group_by(category) |>
  summarise(return_rate_pct = round(100 * mean(returned), 1),
            margin_rate_pct = round(100 * sum(amount - quantity * purchase_cost) / sum(amount), 1))
cat_table_r
```
<!--output-->
```text
# A tibble: 6 × 3
  category   return_rate_pct margin_rate_pct
  <chr>                <dbl>           <dbl>
1 Bath                   6.1            45  
2 Cookware               6.1            46.9
3 Décor                  6              49  
4 Garden                 6.2            47.5
5 Home                   5.9            47.4
6 Stationery             5.4            46.3
```


```text
identical to the pandas result: TRUE 
```

The return rate, almost uniform **by category**, is anything but uniform **by channel**. Changing the grouping changes the story: this is what analysis is for.

```python
rate_by_channel = sales.merge(returned, on="line_id").groupby("channel")["returned"].mean().mul(100).round(1)
print(rate_by_channel.to_dict(), f"| refunded: ${returns['refund_amount'].sum():,.0f}")
```
<!--output-->
```text
{'Shop': 3.1, 'Social': 6.7, 'Website': 9.0} | refunded: $221,010
```

One line in 11 sold on the website is returned (9.0%), against one in 32 in the shop (3.1%) and 6.7% on social media. The total amount refunded over three years is \$221,010, or 6.05% of revenue: this is a first answer to the question "how much do returns cost us?" (the amount **refunded**; the full cost would also take into account the items put back on the shelf and the handling time), and a sign that the **channel**, much more than the category, is the lever to look into.

### 4.3.4 Reshaping: wide format and long format

The same table can be written in two ways. The **wide format** has one column per category value: a `Shop` column, a `Social` column, a `Website` column. It is the format for reading, that of a summary table. The **long format** has one row per observation: one row per (year, channel) pair, with a `channel` column and a `revenue` column. It is the format for computing, the one that charts, models, and groupings prefer.


![The same table in wide format (left) and in long format (right): the column names `Shop`, `Social`, `Website` become values of a `channel` column. Revenue in thousands of dollars.](figures/ch04-wide-long.png)

Two operations take you from one to the other: **pivoting** to wide (`pivot_table` in pandas, `pivot_wider` in tidyr) and **unpivoting** to long (`melt` in pandas, `pivot_longer` in tidyr).

```python
wide = revenue_year_channel.pivot_table(index="year", columns="channel", values="amount", aggfunc="sum").round(0)
long = wide.reset_index().melt(id_vars="year", var_name="channel", value_name="revenue")
print(wide)
print(long.head(4))
```
<!--output-->
```text
channel      Shop    Social   Website
year                                 
2023     593612.0  122880.0  422440.0
2024     558143.0  128787.0  502531.0
2025     560974.0  146074.0  617715.0
   year channel   revenue
0  2023    Shop  593612.0
1  2024    Shop  558143.0
2  2025    Shop  560974.0
3  2023  Social  122880.0
```

The first result is the summary table you would put in a report; the second is the same information, arranged so that a chart or a calculation can use it (one column for the axis, one for the color, one for the value). The same round trip in R:

```r
wide_r <- sales_r |> group_by(year, channel) |> summarise(revenue = round(sum(amount)), .groups = "drop") |>
  pivot_wider(names_from = channel, values_from = revenue)
long_r <- wide_r |> pivot_longer(-year, names_to = "channel", values_to = "revenue")
wide_r
head(long_r, 3)
```
<!--output-->
```text
# A tibble: 3 × 4
   year   Shop Social Website
  <dbl>  <dbl>  <dbl>   <dbl>
1  2023 593612 122880  422440
2  2024 558143 128787  502531
3  2025 560974 146074  617715
# A tibble: 3 × 3
   year channel revenue
  <dbl> <chr>     <dbl>
1  2023 Shop     593612
2  2023 Social   122880
3  2023 Website  422440
```

> 💡 **Intuition.** If the column headers are **values** (channels, months, years), the table is wide; if they are **names of variables** (the channel, the month, the amount), it is long. A chart almost always wants a long table; a human reader almost always prefers a wide one.

### 4.3.5 Moving windows and comparisons over time

A daily figure is noisy: a rainy Saturday, a sale day. To see the trend, we **smooth** it with a **moving average**: for each day, the average of the last seven days. In pandas, `rolling(7).mean()` computes it; with `center=True`, the window is centered on the day instead of ending on that day.

```python
days = days.assign(revenue_7d=days["revenue"].rolling(7).mean(),
                   revenue_7d_centered=days["revenue"].rolling(7, center=True).mean())
print(days.iloc[5:9][["revenue", "revenue_7d", "revenue_7d_centered"]].round(0).assign(date=days["date"].dt.date))
print(pd.Timestamp("2025-12-31").isocalendar())
```
<!--output-->
```text
   revenue  revenue_7d  revenue_7d_centered        date
5   2691.0         NaN               2431.0  2023-01-06
6   2391.0      2027.0               2328.0  2023-01-07
7   1732.0      2162.0               2169.0  2023-01-08
8   3091.0      2431.0               2172.0  2023-01-09
datetime.IsoCalendarDate(year=2026, week=1, weekday=3)
```

The first six days have **no** moving average: it takes seven days of history to compute one (hence the `NaN` on January 6). The centered version exists from the fourth day on, but it needs three days of **future**, which rules it out for forecasting. On January 7, 2023, the day's revenue was \$2,391, while the average of the last seven days was \$2,027: smoothing changes the reading.

To compare a week with the same week last year, we need a definition of "week". We use the **ISO week**: it starts on Monday and belongs to the year that contains its Thursday. The consequence is surprising: **December 31, 2025** belongs to **week 1 of 2026**. For this reason, a year-over-year comparison must use **the ISO year** (and not the calendar year); otherwise the first and last days of the year would be filed in the wrong week. Let us compute revenue by ISO week and by channel.

```python
iso = sales["order_date"].dt.isocalendar()
sales = sales.assign(iso_year=iso["year"].astype(int), week=iso["week"].astype(int))
weekly = sales.groupby(["iso_year", "week", "channel"], as_index=False)["amount"].sum()
print(weekly[(weekly["week"] == 45) & (weekly["iso_year"] >= 2024)])
```
<!--output-->
```text
     iso_year  week  channel    amount
290      2024    45     Shop  12783.90
291      2024    45   Social   2856.28
292      2024    45  Website  12089.19
446      2025    45     Shop  11561.47
447      2025    45   Social   4581.86
448      2025    45  Website  14096.67
```

Two rows per channel for week 45: the one for 2024 and the one for 2025. We have the ingredients of the Monday table.

> ⚠️ **Pitfall: shifting by 52 weeks.** For "the same week last year", you could shift the weekly series by 52 rows. But some ISO years have **53** weeks: the shift then drifts by one week. Joining on the pair (ISO year minus one, week number), as we are about to do, is safer. A week 53 (there is one in 2026) will simply have no counterpart in the previous year: you will have to say so, not invent a figure.

### 4.3.6 The Monday table

We can now answer the owner. We write a **function** that takes a week number and a year, and returns the table: sales by channel for that week, for the same week a year earlier, and the percentage change. A function is a reusable recipe: it is what takes us from a **one-off** calculation to **automation**.

```python
def monday_table(week, year):
    cur = weekly[(weekly.iso_year == year) & (weekly.week == week)].set_index("channel")["amount"]
    pre = weekly[(weekly.iso_year == year - 1) & (weekly.week == week)].set_index("channel")["amount"]
    t = pd.DataFrame({"this_week": cur, "same_week_last_year": pre})
    t.loc["Total"] = t.sum()
    t["change_pct"] = (t["this_week"] / t["same_week_last_year"] - 1) * 100
    return t.round(1)

monday = monday_table(45, 2025)
print(monday)
```
<!--output-->
```text
         this_week  same_week_last_year  change_pct
channel                                            
Shop       11561.5              12783.9        -9.6
Social      4581.9               2856.3        60.4
Website    14096.7              12089.2        16.6
Total      30240.0              27729.4         9.1
```

The week of November 3 to 9, 2025 brought in \$30,240.00 in total, against \$27,729.40 for the corresponding week of 2024: **+9.1%**. But the total hides opposite movements: the shop is down 9.6% (\$11,561.50 against \$12,783.90), the website is up 16.6%, and social media is up 60.4%. This last figure is impressive, but it starts from a **small base** (\$2,856.30 last year): an extra \$1,725.60 is enough, which means 14 more orders (39 against 25). An analyst never delivers a percentage without the amount behind it. Let us write the same function in R.

```r
weekly_r <- sales_r |> mutate(iso_year = isoyear(order_date), week = isoweek(order_date)) |>
  group_by(iso_year, week, channel) |> summarise(amount = sum(amount), .groups = "drop")
weekly_r <- bind_rows(weekly_r, weekly_r |> group_by(iso_year, week) |> summarise(amount = sum(amount), channel = "Total", .groups = "drop"))
monday_table_r <- function(w, y) {
  weekly_r |> filter(week == w, iso_year %in% c(y, y - 1)) |>
    mutate(period = if_else(iso_year == y, "this_week", "same_week_last_year")) |>
    select(channel, period, amount) |> pivot_wider(names_from = period, values_from = amount) |>
    relocate(this_week, .after = channel) |>
    mutate(change_pct = (this_week / same_week_last_year - 1) * 100, across(where(is.numeric), \(x) round(x, 1)))
}
monday_r <- monday_table_r(45, 2025)
monday_r
```
<!--output-->
```text
# A tibble: 4 × 4
  channel this_week same_week_last_year change_pct
  <chr>       <dbl>               <dbl>      <dbl>
1 Shop       11562.              12784.       -9.6
2 Social      4582.               2856.       60.4
3 Website    14097.              12089.       16.6
4 Total      30240               27729.        9.1
```


```text
identical to the pandas result: TRUE 
```

Both languages produce the same table. One last cross-check, of a different kind: the shop's revenue in week 45 of 2025 is **\$11,561.47** in the `weekly` table, and this is **exactly** the total announced by the register export of section 4.3.1. The messy file, put back in order step by step, and the data in the database tell the same story: the figures are reliable.


![Total weekly revenue (in thousands of dollars) by ISO week, 2025 against 2024. The orange dot is week 45, the one in the Monday table.](figures/ch04-weeks.png)

It remains to "automate": to make the function able to produce, on its own, the table for the **week that has just ended**. From today's date, `isocalendar()` gives the year and the number of the ISO week; we go back one week to get the **completed** week, then we call the function. The whole program fits in a script file, which the computer runs by itself every Monday morning thanks to a task scheduler (`cron` on Linux, Task Scheduler on Windows).

```bash
# crontab: every Monday at 7 a.m., run the script that writes the table to the shared folder
0 7 * * 1  cd /path/to/the/project && python monday_table.py
```

> ✅ **Key takeaways.** You read an unfamiliar file in three steps: **look**, **read with the right arguments**, **clean**; and every transformation is **reconciled** with a known figure. Grouping means answering "how much, **by** what?": `groupby` + `agg` (pandas), `group_by` + `summarise` (dplyr), `transform` or `mutate` for shares. A left join **adds** information; check with `validate` / `relationship` that it does not **multiply** the rows. The wide format is for reading, the long format is for computing. To compare weeks, use **ISO weeks** and the **ISO year**, and never deliver a percentage without the amount behind it.

> 📒 **Practice.** Workbook, chapter 4: applications 4.4 to 4.7, exercises 4.7 to 4.10 and 4.12.


## 4.4 Analysis notebooks

So far, we have written pieces of programs. Now we need to **put them somewhere**, with their explanation and their results, so that a colleague (or you in six months) can reread them, run them again, and get the same number. The most widespread tool for this is the **notebook**. This section explains how it works, its main pitfall, and the habits that make a notebook reliable.

### 4.4.1 What is a notebook?

A **notebook** is a document made of a series of **cells**. A **text** cell (in Markdown) holds an explanation, a heading, a conclusion. A **code** cell holds a few lines of a program; when you run it, its **result** (a number, a table, a chart) appears just below and is kept in the document. Together, the cells tell a story: question, method, result, comment. The **Jupyter** notebook is the standard format for Python (it can also run R); **R Markdown** and **Quarto** are the equivalents on the R side, with text documents that are "knitted" into a report (we will see them in 4.4.4).

Behind a Jupyter notebook there is a **kernel**: a Python program that stays on and **keeps the variables in memory** from one cell to the next. This is what makes the tool so pleasant for exploring (you load the data once and query them ten times); it is also the source of its main pitfall.

### 4.4.2 The hidden state pitfall

The kernel remembers what you ran, **in the order in which you ran it**, not in the order in which the cells are written. Nothing stops you from running cell 5, then cell 2, then editing cell 3 without running it again. In the end, the screen shows results that no longer match the code on display: this is called **hidden state**. The notebook seems to work, but a colleague who runs it from top to bottom gets another result, or an error.

To show this without exaggerating, let us build notebooks **with a program** and really run them in a fresh kernel, with the libraries `nbformat` (which builds the file) and `nbclient` (which runs it). A helper function does this work; it takes a list of cells and returns the executed notebook.

```python
cells = [
    ("md", "# Revenue 2025"),
    ("code", "import pandas as pd\nl = pd.read_csv('data/order_lines.csv')\no = pd.read_csv('data/orders.csv', parse_dates=['order_date'])"),
    ("code", "s = l.merge(o, on='order_id')\nrevenue = s.loc[s['order_date'].dt.year == 2025, 'amount'].sum()"),
    ("code", "print(round(revenue, 2))"),
]
nb, error = T.run_notebook(cells, os.getcwd())
print(T.text_outputs(nb)[-1], error)
```
<!--output-->
```text
1324763.72 None
```

Run **from top to bottom** in a fresh kernel, the notebook gives the 2025 revenue we computed at the start of the chapter, to the cent: this is the basic reproducibility test. Now let us see what the order of execution does. Three cells: A sets a 10% discount, B computes the price after discount, C changes the discount to 20%.

```python
A, B, C = ("code", "discount = 0.10"), ("code", "print(round(100 * (1 - discount), 2))"), ("code", "discount = 0.20")
nb1, _ = T.run_notebook([A, B, C], os.getcwd())
nb2, _ = T.run_notebook([A, C, B], os.getcwd())
print("order A, B, C:", T.text_outputs(nb1)[1], "| order A, C, B:", T.text_outputs(nb2)[2])
```
<!--output-->
```text
order A, B, C: 90.0 | order A, C, B: 80.0
```

Same code, two orders of execution, two results: 90 and 80. If you ran C before B without thinking about it, the screen shows 80, while the document, read again from top to bottom, gives 90. Another common scenario is the **vanished variable**: you delete the cell that defined it, but the kernel keeps it in memory, and everything keeps working… until the day someone else opens the file.

```python
nb3, error = T.run_notebook([("code", "print(tax_rate)"), ("code", "tax_rate = 0.2")], os.getcwd())
print(error)
```
<!--output-->
```text
NameError: name 'tax_rate' is not defined
```

> ⚠️ **Pitfall: a notebook is reproducible only if it runs from top to bottom, in a fresh kernel.** This is the only test that counts. Before you share or use a notebook, always choose **"Restart Kernel and Run All Cells"** (its name in JupyterLab). If an error appears, or if a number changes, some hidden state was concealing a defect from you.

### 4.4.3 The habits of a reliable notebook

A few simple rules prevent most of the trouble. They apply to scripts too, but a notebook is more flexible, so you have to impose them on yourself.

| Do | Avoid |
|---|---|
| **One question per notebook**, stated at the top, with the conclusion written in plain words | A catch-all notebook where three years of explorations have piled up |
| Data as **input** (a relative path, `data/sales.csv`) and results as **output** (a file that is written) | An absolute path that exists only on your computer (`C:\Users\...`) |
| **Import** all the libraries and read all the data **at the top** | An `import` hidden in the middle, which crashes for anyone who does not have the library |
| Fix the random **seeds** and note the library **versions** | A result that changes with every run, and nobody knows why |
| Move **reusable** functions to a `.py` file that the notebook imports | Copying and pasting the same function into ten notebooks |
| **No secrets** in a notebook (password, access key): use environment variables | A password typed in a cell, then shared by email |
| **Clear the outputs** before sharing if they contain sensitive data | Sending a notebook whose outputs show customers' names |

One last practical point: under the hood, a notebook is a JSON file, a mixture of code and results. Two versions of the same notebook are **hard to compare** with a version control tool such as Git. A good practice is to archive only the version with its outputs cleared, or to use a tool that keeps the notebook in sync with a text script (for example Jupytext, not installed here: check what your environment offers).

### 4.4.4 R Markdown and Quarto: writing the report like a program

On the R side, the tradition is different: you write a **text document** (Markdown) in which you insert pieces of R code, and a program (`knitr`, or Quarto, which generalizes it) **runs** the document and produces the final report: the code is executed, and its results are included. Launched with RStudio's *Knit* button or with the command `quarto render`, the document is run from top to bottom in a fresh session: the hidden state pitfall disappears. Here is what such a document looks like (the text between braces, `{r}`, opens a block of R code):

    ---
    title: "Sales 2025"
    ---
    Revenue in 2025 was $`r sprintf("%.2f", revenue)`.

    ```{r}
    sales |> filter(year(order_date) == 2025) |> count(channel)
    ```

(A first block, left out here, reads the data and computes `revenue`; `sprintf` keeps R from writing this large number in scientific notation.) We can have `knitr` produce such a report. The next block builds the document in a temporary folder, has it "knitted", and shows us the resulting text.


```text
Revenue in 2025 was $1324763.72.
## # A tibble: 3 × 2
##   channel     n
##   <chr>   <int>
## 1 Shop    12611
## 2 Social   3288
## 3 Website 13928
```

The text has become a report (we show only the useful lines: the formatting of the code and tables has been removed): the opening sentence contains the **computed** revenue, \$1,324,763.72, and the table of 2025 order **lines** by channel is the one the code produces (12,611 lines in the shop, 3,288 on social media, 13,928 on the website; `count` counts the rows of the table, and an order has several). If the data change, just run it again: the report updates itself, without copying a single number. This is the most complete form of **reproducibility**: the report **is** the program. **Quarto** (`quarto render report.qmd`) offers the same principle for Python, R, and other languages, with HTML, PDF, or Word output; it is not installed on the machine that produced this book, so the command is not run here.

```bash
quarto render report.qmd --to html      # not run here: Quarto is not installed
```

### 4.4.5 When should you leave the notebook?

The notebook is the right tool to **explore** an analysis and to **tell its story**. It is not as good for **automating**: a task that must run every Monday with nobody in front of the screen is better written as a **script** (a `.py` or `.R` file) called by a scheduler, as in 4.3.6. The classic approach: explore in a notebook, **extract** the stable parts into functions (a code file), then keep the notebook for the narrative. This separation avoids both traps: the unreadable script and the fragile notebook.

> ✅ **Key takeaways.** A notebook mixes text, code, and results; its kernel keeps the variables **in the order of execution**, not in the order of writing: this is **hidden state**. The only reliability test is **"restart and run all"**. A good notebook answers **one** question, reads its input data through a relative path, contains no secrets, and moves its reusable functions out. On the R side, R Markdown and Quarto run the document **from top to bottom** and make the report the program itself.

> 📒 **Practice.** Workbook, chapter 4: application 4.8, exercise 4.11.


## 4.5 ➕ R: ggplot2 and Shiny

> 🧭 **Supplementary section.** It presents the two R packages that have earned the language its reputation for communication: **ggplot2** for charts and **Shiny** for interactive applications. Nothing here is needed for the rest of the volume. Volume IV of this series is devoted to visualization and communication; this section gives a foretaste on the R side.

### 4.5.1 The grammar of graphics

`ggplot2` rests on one idea: a chart is not a "type" to pick from a menu (histogram, line, pie), it is an **assembly of layers**, described with the same building blocks every time.

| Building block | Role | Example |
|---|---|---|
| **Data** | the table to draw (ideally in **long** format, see 4.3.4) | `ggplot(monthly, ...)` |
| **Aesthetics** (`aes`) | link columns to visual properties: position, color, size | `aes(x = month, y = revenue, color = channel)` |
| **Geometries** (`geom_*`) | the shape drawn: line, bar, point | `geom_line()`, `geom_col()` |
| **Scales** (`scale_*`) | how to translate a value into a color or a position | `scale_color_manual(values = ...)` |
| **Facets** (`facet_*`) | split into small charts, one per category value | `facet_wrap(~category)` |
| **Theme** (`theme_*`) | the dressing: background, grid, font | `theme_minimal()` |

The layers are put together with the `+` sign. Let us draw the monthly revenue of each channel. The data are in long format (one row per month and per channel), and color is linked to the `channel` column.

```r
monthly <- sales_r |> mutate(month = floor_date(order_date, "month")) |>
  group_by(month, channel) |> summarise(revenue = sum(amount) / 1000, .groups = "drop")
palette <- c(Shop = "#2a78d6", Social = "#4a3aa7", Website = "#eb6834")
g <- ggplot(monthly, aes(x = month, y = revenue, color = channel)) +
  geom_line(linewidth = 1) +
  scale_color_manual(values = palette) +
  labs(x = NULL, y = "revenue ($ thousand)", color = NULL) +
  theme_minimal(base_size = 11) + theme(legend.position = "top")
ggsave("figures/ch04-ggplot-monthly.png", g, width = 8, height = 3.6, dpi = 200)
```

![Monthly revenue (in thousands of dollars) by channel, from 2023 to 2025, drawn with ggplot2. The year-end peak is visible every year; the website catches up with the shop, then overtakes it.](figures/ch04-ggplot-monthly.png)

Each line of the code is a decision you can read: `aes` links the month to the horizontal axis, the revenue to the vertical axis, and the channel to the color; `geom_line` draws lines; `scale_color_manual` imposes our palette; `labs` names the axes; `theme_minimal` lightens the background. The chart reads in a few seconds: a very marked season, with a peak at the end of every year, and a website that catches up with the shop. Let us check this last point by calculation rather than by eye: in which month did the website overtake the shop for the first time, and in how many months out of 36 is it ahead?

```r
ahead <- monthly |> pivot_wider(names_from = channel, values_from = revenue) |> filter(Website > Shop)
cat(format(ahead$month[1], "%Y-%m"), nrow(ahead), "\n")
```
<!--output-->
```text
2024-09 13 
```

The website moves ahead for the first time in September 2024, and it leads in 13 months out of 36. A chart does not replace the number: it **points** to the one you should check.

### 4.5.2 Facets: several small charts

When you want to compare several groups, rather than piling six lines onto the same chart, you split them into **small multiples**: one facet per category, all on the same scale. The code hardly changes: one `facet_wrap` layer is enough. Here we draw the revenue of each category in 2025, month by month.

```r
by_cat <- sales_r |> filter(year == 2025) |> mutate(month = month(order_date)) |>
  group_by(category, month) |> summarise(revenue = sum(amount) / 1000, .groups = "drop")
g2 <- ggplot(by_cat, aes(x = month, y = revenue)) +
  geom_col(fill = "#2a78d6", width = 0.8) +
  facet_wrap(~category, ncol = 3) +
  scale_x_continuous(breaks = c(1, 4, 7, 10)) +
  labs(x = "month of 2025", y = "$ thousand") +
  theme_minimal(base_size = 10)
ggsave("figures/ch04-ggplot-facets.png", g2, width = 8, height = 4.2, dpi = 200)
```

![Monthly revenue in 2025 by category (in thousands of dollars), one facet per category, drawn with ggplot2.](figures/ch04-ggplot-facets.png)

Different profiles appear at a glance: garden products peak in summer (July), all the other categories peak in December, and décor has a particularly sharp peak. This comparison with small multiples is one of the most useful techniques in visualization: it keeps the same scale everywhere, and spares the eye from comparing colors.

> 💡 **Intuition.** The grammar of graphics is like the grammar of a language: once you have learned the building blocks (data, aesthetics, geometries, scales, facets, theme), you can say new things without learning new words. This is the strength of `ggplot2`, and the reason why equivalents have been written in Python (`plotnine`, `altair`). In Python, the usual route goes through `matplotlib` and `seaborn`, which work in a more **imperative** way (you draw step by step).

### 4.5.3 Shiny: an interactive application

A fixed chart answers one question. An **application** lets users ask their own questions: choose a channel, a period, a category, and see the result change. **Shiny** lets you build such applications in R, without knowing web development. A Shiny application has two parts: a **user interface** (`ui`), which describes what the user sees (a drop-down list, some text), and a **server** (`server`), which describes how the results are computed from what the user chooses. Between the two, **reactivity**: when the user changes a choice, only the results that depend on it are recomputed.

```r
library(shiny)
app <- shinyApp(
  ui = fluidPage(selectInput("channel", "Channel", c("Shop", "Website", "Social")), textOutput("revenue")),
  server = function(input, output, session) {
    revenue <- reactive(sum(sales_r$amount[sales_r$channel == input$channel & sales_r$year == 2025]))
    output$revenue <- renderText(paste0("2025 revenue: $", format(round(revenue()), big.mark = ",")))
  })
class(app)
```
<!--output-->
```text
[1] "shiny.appobj"
```

The last line confirms that we have built an "application" object, which is not running. The interface declares a drop-down list `channel` and a text area `revenue`. The server declares a **reactive** calculation (`revenue`, which depends on `input$channel`) and an output (`output$revenue`) that displays it. The command `runApp(app)` would start a local server and open the application in a browser; we do not do that here. But the **logic** of the application can be tested without a browser, with `testServer`, which plays the part of the user: it chooses a channel, then reads what is displayed.

```r
testServer(app, {
  session$setInputs(channel = "Website"); cat(output$revenue, "\n")
  session$setInputs(channel = "Shop");    cat(output$revenue, "\n")
})
```
<!--output-->
```text
2025 revenue: $617,715 
2025 revenue: $560,974 
```

Both figures are those of 4.3.4: \$617,715 for the website and \$560,974 for the shop. Testing an application's logic without opening it is a good habit: you check the **calculations**, which are the core of the analyst's responsibility. This test does not see how the application **looks** or how fast it feels; those you judge by eye.

> 🧭 **In practice.** To share a Shiny application, you must host it on a server (a paid service or a company server: check what your organization allows). If you only need to **show** results, an HTML report (section 4.4.4) or a dashboard (Volume IV) is often enough. For an application in Python, tools such as Streamlit play the same role; Volume IV of Series 1 (chapter 7) explains in detail how it works.

> ✅ **Key takeaways.** `ggplot2` describes a chart as an **assembly of layers** (data, aesthetics, geometries, scales, facets, theme) linked by `+`; the data should be in **long format**. **Facets** compare groups on the same scale. Shiny separates the **user interface** from the **server** and recomputes only what depends on a user's choice; the logic can be tested without a browser with `testServer`. A chart **points** to a number, but does not replace it.

> 📒 **Practice.** Workbook, chapter 4: application 4.9.


## 4.6 ➕ Python: NumPy, polars, reports with Jupyter

> 🧭 **Supplementary section.** It looks under the hood of pandas (NumPy, the computing engine), presents a faster alternative (polars), and shows how a notebook becomes an automatic report. Nothing here is needed for the rest of the volume.

### 4.6.1 NumPy: arrays and vectorization

Each numeric column of a pandas DataFrame rests on a **NumPy array**: a sequence of numbers of the same type, stored compactly in memory. NumPy is the basic library for scientific computing in Python, and you use it directly for purely numerical calculations. Its key idea is **vectorization**: an operation applies to **the whole array at once**, without writing a loop.

```python
q = lines["quantity"].to_numpy()
p = lines["unit_price"].to_numpy()
r = lines["discount_pct"].to_numpy()
amounts = q * p * (1 - r / 100)
print(amounts.shape, round(amounts.sum(), 2), round(lines["amount"].sum(), 2))
```
<!--output-->
```text
(83905,) 3653161.35 3653157.28
```

The three columns are multiplied **row by row** in a single expression, and the result is a new array of 83,905 values. The sum we get (\$3,653,161.35) matches that of the amounts in the file (\$3,653,157.28) to within \$4, about one part in a million: the cumulative effect of rounding each amount in the file to the cent. Why does vectorization matter? Because a Python loop handles the numbers **one by one**, while a vectorized operation hands the work to compiled code, which is much faster. Let us compare, on a million numbers, a loop and its vectorized equivalent; we do not quote any durations (they depend on the machine), only a test.

```python
import time
x = np.random.default_rng(0).random(1_000_000)
def best_time(f, n=3):
    trials = []
    for _ in range(n):
        t = time.perf_counter(); f(); trials.append(time.perf_counter() - t)
    return min(trials)
loop_sum, vector_sum = sum(v * 2 for v in x), (x * 2).sum()
print(np.isclose(loop_sum, vector_sum), best_time(lambda: sum(v * 2 for v in x)) > 5 * best_time(lambda: (x * 2).sum()))
```
<!--output-->
```text
True True
```

The two sums are equal, and the vectorized version is more than five times faster (in practice, on the order of twenty to a hundred times). The practical message is simple: **when you write a loop over the rows of a table, look for the equivalent vectorized operation**. pandas and NumPy have one for almost every need.

NumPy also provides direct statistical functions (`mean`, `std`, `percentile`, `corrcoef`) and `where`, which is the vectorized "if". Let us use it to spot the **exceptional days**: those whose revenue exceeds the mean by more than one standard deviation.

```python
revenue = days["revenue"].to_numpy()
threshold = revenue.mean() + revenue.std()
strong = np.where(revenue > threshold, "strong", "normal")
print(round(revenue.mean(), 1), round(revenue.std(), 1), round(threshold, 1), (strong == "strong").sum())
print(round(days.loc[strong == "strong", "date"].dt.month.isin([11, 12]).mean() * 100))
```
<!--output-->
```text
3333.2 1329.2 4662.4 172
58
```

The average revenue of a day is \$3,333.20, with a standard deviation of \$1,329.20; 172 days out of 1,096 exceed \$4,662.40. More than half of them (58%) fall in November and December: this is the year-end season that the weekly curve of section 4.3.6 already showed. (The next volume of this series, on data preparation, takes up the question again: is an "exceptional" day an **error** or an **event**?)

> ⚠️ **Pitfall: `random` without a seed.** Any calculation that draws random numbers must fix a **seed** (`np.random.default_rng(0)`) if you want to get the same result the next time you run it. Without a seed, two runs of the same notebook would give two different numbers, and nobody would know which one to believe.

### 4.6.2 polars: a fast alternative to pandas

**polars** is a more recent library than pandas, written for speed: it uses all the processor's cores, and can optimize a calculation **before** running it. It stands out for a syntax based on **expressions**: you describe what you want to compute with `pl.col("name")`, and polars decides how to run it. Here is the calculation of revenue by year and by channel, the same as in 4.3.2.

```python
import polars as pl
pl.Config.set_tbl_formatting("MARKDOWN")
pl.Config.set_tbl_hide_dataframe_shape(True)
lines_pl = pl.read_csv("data/order_lines.csv")
orders_pl = pl.read_csv("data/orders.csv", try_parse_dates=True)
res_pl = (lines_pl.join(orders_pl, on="order_id")
          .with_columns(year=pl.col("order_date").dt.year())
          .group_by("year", "channel").agg(revenue=pl.col("amount").sum().round(0))
          .sort("year", "channel"))
print(res_pl.head(4))
```
<!--output-->
```text
| year | channel | revenue  |
| ---  | ---     | ---      |
| i32  | str     | f64      |
|------|---------|----------|
| 2023 | Shop    | 593612.0 |
| 2023 | Social  | 122880.0 |
| 2023 | Website | 422440.0 |
| 2024 | Shop    | 558143.0 |
```

You can recognize each step: join (`join`), computed column (`with_columns`), grouping (`group_by` then `agg`), sort (`sort`). Unlike pandas, polars has **no row index**, and it shows the **type** of each column under its name. The figures are those of pandas, which we can check rather than take on trust:

```python
pd_revenue = wide.reset_index().melt(id_vars="year", var_name="channel", value_name="revenue").sort_values(["year", "channel"])
print(np.allclose(res_pl["revenue"].to_numpy(), pd_revenue["revenue"].to_numpy()))
```
<!--output-->
```text
True
```

The great strength of polars is its **lazy** mode. Instead of reading the file and computing right away, `scan_csv` only **describes** the calculation: nothing runs before the call to `collect`. Polars can then look at the whole plan, read only the useful columns, and remove the unnecessary steps. On a file of several gigabytes, this optimization makes the difference between a calculation that fits in memory and one that does not.

```python
plan = (pl.scan_csv("data/order_lines.csv")
        .group_by("product_id").agg(revenue=pl.col("amount").sum().round(2))
        .sort("revenue", descending=True).head(3))
print(plan.collect())
```
<!--output-->
```text
| product_id | revenue   |
| ---        | ---       |
| i64        | f64       |
|------------|-----------|
| 86         | 175236.24 |
| 87         | 128420.16 |
| 82         | 127162.57 |
```

The three products that bring in the most revenue (numbers 86, 87, and 82) are obtained without loading the columns that the calculation does not need. Both libraries have their place: pandas is everywhere, very well documented, and sufficient for the vast majority of analyses; polars shines on **large volumes** or when speed matters. Being able to read both is an advantage.

| Operation | pandas | polars |
|---|---|---|
| Read | `pd.read_csv("f.csv")` | `pl.read_csv("f.csv")`, `pl.scan_csv` (lazy) |
| Filter | `df[df["a"] > 3]` | `df.filter(pl.col("a") > 3)` |
| Create a column | `df.assign(c=...)` | `df.with_columns(c=...)` |
| Group | `df.groupby("g").agg(...)` | `df.group_by("g").agg(...)` |
| Sort | `df.sort_values("a")` | `df.sort("a")` |
| Run a lazy plan | (not applicable) | `.collect()` |

### 4.6.3 Reports with Jupyter

An executed notebook already contains the text, the code, and the results: you only have to **convert** it to get a report that can be read by someone who has neither Python nor Jupyter. The `nbconvert` library turns a notebook into an HTML page. Let us take the notebook of 4.4.2, run it, and build its report.

```python
from nbconvert import HTMLExporter
nb_report, _ = T.run_notebook(cells, os.getcwd())
html, _ = HTMLExporter().from_notebook_node(nb_report)
print(len(html) > 10_000, "Revenue 2025" in html, "1324763.72" in html)
```
<!--output-->
```text
True True True
```

The HTML page contains the notebook's title and the number computed by the code cell. On the command line, the same operation takes one line, which runs the notebook **and then** converts it. Combined with a task scheduler (see 4.3.6), it produces an up-to-date report every Monday without anyone opening Jupyter.

```bash
jupyter nbconvert --to html --execute report.ipynb      # not run here: the file is written outside the book
```

For a single notebook to serve several weeks or several channels, you give it **parameters**: a cell at the top sets the week and the year, which a tool (for example `papermill`, not installed here: check what your environment offers) replaces before running it. This is the principle of the Monday table: a single recipe, parameters that change, reports that build themselves.

> ✅ **Key takeaways.** NumPy is the computing engine of pandas: a **vectorized** operation applies to a whole array at once, much faster than a loop; always fix a **seed** for random draws. polars is a fast alternative, based on **expressions** and on a **lazy** mode that optimizes the calculation before running it. `nbconvert` turns an executed notebook into an HTML report, and this can be automated.

> 📒 **Practice.** Workbook, chapter 4: application 4.10, exercise 4.13.


## Chapter 4 summary

You can now:

- **read** a file with the right separator, decimal mark, encoding, and dates, in Python (`read_csv`) as well as in R (`read_csv`, `read_delim`); **put back in order** a messy export (titles, total, repeated headers, missing values, text) and **reconcile** the result with a known total;
- **select**, **filter**, **compute**, **sort**, and **count** with pandas (`[]`, `.loc`, `.iloc`, `query`, `assign`, `value_counts`) and with the tidyverse (`select`, `filter`, `mutate`, `arrange`, `count`), and translate one language into the other;
- **group** (`groupby` and `agg`, `group_by` and `summarise`, `transform` for shares), **join** without multiplying the rows (`validate`, `relationship`), and **reshape** between wide and long format (`pivot_table`, `melt`, `pivot_wider`, `pivot_longer`);
- **compare** periods with moving averages and ISO weeks, and **write a function** that produces the Monday table;
- **organize** an analysis in a **reproducible** notebook (hidden state, "run all"), produce a report with R Markdown or Quarto, and recognize when it is time to move from the notebook to a script;
- (optionally) **draw** with `ggplot2` (layers, facets), test the logic of a Shiny application, **vectorize** a calculation with NumPy, read a file with polars, convert a notebook into an HTML report.

The chapter put numbers on the shop, and the main ones were **obtained in two ways**:

| Question | What we measured |
|----------|----------------------------------------|
| 2025 revenue | \$1,324,763.72, identical in pandas and in R |
| Register export | 285 rows read, 280 sales kept, 8 amounts to rebuild; a gap of \$2.62 with the total, explained by a 5% discount |
| Average order value by channel | \$100.90 (shop), \$100.50 (social media), \$99.80 (website); the average amount **of a line** is about \$43.50 |
| The website's share of revenue | from 37.1% in 2023 to 46.6% in 2025; the website moves ahead of the shop in September 2024 |
| Return rate by channel | 3.1% (shop), 6.7% (social media), 9.0% (website); \$221,010 refunded, or 6.05% of revenue |
| Monday table, week 45 of 2025 | \$30,240.00 against \$27,729.40 (+9.1%); shop −9.6%, website +16.6%, social media +60.4% on a small base |
| Notebook | the same code gives 90 or 80 depending on the order in which the cells are run |

Three ideas go beyond this chapter. **First, writing an analysis as a program makes it repeatable**: the owner gets the table every Monday, you save an hour, and the colleague's wrong-row mistake disappears. **Second, the cross-check is a reflex**: a number obtained with two independent tools (pandas and R, the database and the register export) deserves trust; a gap is a piece of information. **Finally, a percentage without the amount behind it, or an average that does not say what is being averaged, is misleading**: the average of a line is not that of an order, and +60% on a small base is not a trend.

> 🧭 **In practice: a checklist before you deliver a number.**
> 1. The data were **read with the right arguments**, and you **looked at them** (`head`, `dtypes`, `glimpse`).
> 2. The **missing values** were counted, and you know why they are missing.
> 3. Each **join** was validated (`validate`, `relationship`): the number of rows did not change without a reason.
> 4. A **known total** was found again (an export, a dashboard, another tool).
> 5. The calculation was **redone** in a second tool, or by a second method.
> 6. The notebook or script runs **from top to bottom** in a fresh session.
> 7. The number comes with **what it measures** (average of what, over which period, on what base).

Chapter 5 closes this volume by going back to the source: **where do data come from**? It describes the types of data and their levels of measurement, the main families of sources, and the design of a survey, from the shop's satisfaction survey to its biases.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 to 4.10 (first contact with pandas, filters, translation into the tidyverse, register export, joins and margin, reshaping, Monday table, reproducible notebook, ggplot2, polars and NumPy) and exercises 4.1 to 4.13.
