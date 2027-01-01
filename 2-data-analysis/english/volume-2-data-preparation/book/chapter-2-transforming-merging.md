# Chapter 2: Transforming and Merging Data

> "An analysis begins on the day all the data fit in a single table, and you know what each row stands for."


One morning, the owner of the shop brings you a request that sounds simple: "**I would like a single table of all the sales of the year, the register and the website together, with the name of the product and the margin on each line.** Then I can answer my own questions with a pivot table." A little embarrassed, she adds that the register sends her one file per month, that the website provides "an export", and that she no longer quite remembers when the format changed.

You open the files. The twelve register exports do not all have the same columns or the same encoding; the website export writes its amounts as text, with a currency symbol, and, from mid-September on, **in cents**; neither of them contains the purchase cost of the products, which is in another table, and the register does not even give a usable product number. Everything needed to answer the owner is there, but **nothing is ready**: before the analysis, you have to **transform** (create variables), **merge** (link tables), **stack** (put files end to end), and **aggregate** (change the level of detail).

This chapter teaches you these four operations, and above all **how to make sure you have not made a mistake**. Each of them can lose rows, invent some, or distort a total **without any error being displayed**. A join that doubles the rows gives a revenue twice too large; a file read with the wrong decimal mark multiplies the amounts by one hundred; an aggregation done at the wrong level counts the same order twice. The method that runs through the whole chapter fits in one sentence: **at each step, compare the row counts and the totals before and after, and explain every gap**.

> 💡 **Intuition.** Preparing data is like **assembling a piece of furniture** from several boxes: each part is fine, but the whole is usable only once the parts are put together in the right order. And, as with furniture, it is better to **check at every screw** that the part is straight than to find out at the end, when the bookcase leans.

## Four operations, one vocabulary

To make what follows easy to read, let us settle the vocabulary. The four operations differ in what they do to the **number of rows** and the **number of columns**.

| Operation | What it does | Rows | Columns | Example from the shop |
|---|---|---|---|---|
| **Derive** | compute new variables from the existing columns | unchanged | increase | the margin of a sales line, the quarter of a date |
| **Join** | link two tables through a common key | should not change (in the 1–n case) | increase | add the purchase cost to each sales line |
| **Stack** | put tables of the same structure end to end | add up | unchanged | the twelve monthly files of the register |
| **Aggregate** | summarize by groups, changing the level of detail | decrease | change | revenue by month and by channel |

A fifth operation, the **pivot** (going from a "wide" table to a "long" one and back), is covered in an optional section, and so is **fuzzy matching** (linking two records that stand for the same thing without being written the same way).

## The path through this chapter

The core path follows the operations in the order in which the owner needs them.

- **2.1 Creating and deriving variables**: compute a margin, extract parts of a date, build classes and indicators, measure the time between two orders, normalize text to turn it into a key; and spot the traps (division by zero, missing values that spread, data leakage).
- **2.2 Merging and joining datasets**: understand the types of join and **cardinality**, check the row counts before and after, stack the twelve register files, read the website export, **harmonize** the two sources into a single sales table, and look for what is missing.
- **2.3 Aggregating and restructuring**: change the level of detail (line, order, customer), tell a fact table from its dimensions, compute shares, running totals, and windows, and verify with a **control total** that nothing was lost.

Two optional sections extend this path: **➕ 2.4 Restructuring: pivot and unpivot** (the shop's stock spreadsheet, typed by hand) and **➕ 2.5 Fuzzy matching and record linkage** (remove duplicates from the customer file, match the supplier's catalog).

## The data of this chapter

The files of this chapter are **simulated**: they were made from the clean database of Volume I, then damaged in a controlled way. **Truth** files (`truth_*.csv`) say what was injected: we will open them only at the end of each study, to **judge** our work, the way you check an exercise against its solution. In real life, you never have this truth: that is precisely why the checks of this chapter are indispensable.

| File | Contents | Special features |
|--------------------------------|------------------------------|----------------------------------------|
| `register/register_2025-01.csv` … `register_2025-12.csv` | sales of the **Shop** channel in 2025, one file per month | three formats follow one another during the year (encoding, separator, decimal mark, column names, date format); title rows, repeated headers, total row, empty amounts, duplicated lines |
| `site_orders.csv`, `site_lines.csv` | orders of the **Website** channel in 2025 (headers, then lines) | amounts as text, statuses written in several ways, export duplicates, test orders, canceled orders, a change of format and unit in mid-September |
| `supplier_catalog.csv` | a supplier's catalog: code, description, purchase price | rewritten descriptions; some products are missing; others do not exist at the shop |
| `crm_customers.csv` | the customer file of the CRM | several rows for the same customer, badly written names and emails |
| `stock_spreadsheet.xlsx` | monthly stock typed by hand in a spreadsheet | merged cells, subtotals, text values |
| `customers.csv`, `products.csv`, `orders.csv`, `order_lines.csv` | the clean database of Volume I | serve as a reference (products, purchase cost) and as a check |

The register, the website platform, and the CRM were set up with **European settings**: days come first in the dates (`03/11/2025` is November 3), and part of the amounts have a decimal comma (`34,92 $`).


To give you an idea: the twelve register files contain 12,678 sales lines (once the titles and repeated headers are removed), the website export has 6,259 rows of order headers and 13,928 rows of detail, and the clean database of Volume I contains 36,395 orders and 83,905 order lines over three years. Remember these orders of magnitude: you will meet them again throughout the chapter, in the form of **checks**.

> 📦 **What this chapter assumes.** You know how to read a CSV file with pandas, filter, group, and make a simple join (Volume I, chapters 3 and 4). We will go back over these ideas by putting them to the test of realistically untidy data. The tables are linked by keys (`order_id`, `product_id`, `customer_id`): the schema of the database is recalled in Volume I, section 3.1.1.


## 2.1 Creating and deriving variables

The tables you receive rarely contain **the columns you need**: the register records a price and a quantity, but not the margin; the orders table carries a date, but neither the quarter nor the day of the week; the customer file has a birth year, but not the age band. A **derived variable** is a column you **compute** from the others. This section teaches you to build five kinds of them (calculations, parts of dates, classes, indicators, and time gaps), to **document** them, and to avoid the three traps that spoil them: division by zero, the missing value that spreads, and data leakage.

### 2.1.1 A derived variable is a decision

Computing "the margin of a sales line" looks mechanical. Yet before you write the first formula, **four decisions** have already been made, and they change the number:

1. **Which definition?** Is the margin computed before or after the discount? On the price with tax, or before tax? With the purchase cost alone, or with shipping costs?
2. **Which unit?** Dollars, a percentage of the selling price (the **margin rate**), or a percentage of the purchase cost (the **markup rate**)? The three are often confused in conversation, and they are not worth the same (Volume I, section 1.5.4).
3. **Which reference date?** Today's purchase cost, or the one on the date of the sale?
4. **What about the edge cases?** A sale at zero dollars, a product with no purchase cost, a return.

Each of these decisions is a **business choice**, not a technical one. That is why you **write down** the definition of each variable you create (we will come back to this in 2.1.7), and why two analysts who compute "the margin" without talking to each other get two numbers. By convention, in this chapter, the **gross margin** of a line is its **revenue before tax** minus its **quantity times the purchase cost**; the **sales tax** is set at 20% **for illustration**; and the **margin rate** is the margin divided by the revenue before tax.

> 💡 **Intuition.** A derived variable is a **sentence** frozen into a column. If the sentence is ambiguous ("the margin"), so is the column, and nobody will notice until a number is challenged in a meeting.

### 2.1.2 Simple calculations: margins, ratios, amounts

Let us start with the owner's request: a margin for each sales line. The lines table contains the **amount paid** (with tax, after the discount); the purchase cost is in the products table. So we first have to **link** the two tables (we will look at joins in detail in 2.2), then compute.

```python
lines = pd.read_csv("data/order_lines.csv")
prod = pd.read_csv("data/products.csv")
x = lines.merge(prod[["product_id", "product_name", "category", "purchase_cost"]], on="product_id", validate="m:1")
x["revenue_before_tax"] = x["amount"] / 1.20
x["margin_before_tax"] = x["revenue_before_tax"] - x["quantity"] * x["purchase_cost"]
x["margin_rate"] = x["margin_before_tax"] / x["revenue_before_tax"]
cols = ["line_id", "product_name", "quantity", "amount", "margin_before_tax", "margin_rate"]
print(x[cols].head(4).round(3).to_string(index=False))
```
<!--output-->
```text
 line_id    product_name  quantity  amount  margin_before_tax  margin_rate
       1 Étagère compact         1    33.9             13.040        0.462
       2 Placemat rustic         1    49.9             18.523        0.445
       3   Candle nordic         1    28.9             11.203        0.465
       4   Mirror rustic         2    51.8             18.627        0.432
```

Let us check the first line **by hand**, as you should before trusting a column. An item paid \$33.90 with tax is worth 33.90 / 1.20 = \$28.25 before tax; its purchase cost is \$15.21; the margin is therefore 28.25 − 15.21 = \$13.04, or 46.2% of the revenue before tax. The code gave the same value: we can generalize.


The essential check of a join is visible in what **the code verifies by itself**: `validate="m:1"` asks pandas to stop if a product appeared twice in the products table, which would multiply the rows. Here the join is uneventful: we start from 83,905 rows and end up with 83,905. Let us move on to what the owner really asks for, a view by category.

```python
by_cat = x.groupby("category").agg(revenue_before_tax=("revenue_before_tax", "sum"), margin=("margin_before_tax", "sum"), mean_of_line_rates=("margin_rate", "mean"))
by_cat["margin_rate"] = by_cat["margin"] / by_cat["revenue_before_tax"]
print(by_cat.round(3).to_string())
```
<!--output-->
```text
            revenue_before_tax      margin  mean_of_line_rates  margin_rate
category                                                                   
Bath                270031.033   91815.643               0.344        0.340
Cookware            549163.400  199010.450               0.359        0.362
Décor               593853.075  230078.385               0.374        0.387
Garden              808649.508  299547.988               0.375        0.370
Home                690389.717  254326.397               0.373        0.368
Stationery          132211.000   47060.550               0.364        0.356
```


Two columns look alike but do not say the same thing. The **margin rate** of a group is the ratio of the **sums** (total margin divided by total revenue before tax); the **mean of the rates** of the lines gives a \$5 line the same weight as a \$150 line. For décor, the first is 38.7% and the second 37.4%. **A ratio for a group is always computed from the sums**, never by averaging ratios; it is the same rule as for the average order value in Volume I. Over all sales, the gross margin rate is 36.9%, with differences from one category to another: from 34.0% for bath products to 38.7% for décor.

> ⚠️ **Pitfall: the discount eats into the margin.** A 20% discount does not cost 20% **of the margin** but 20% **of the price**, which is a much larger share of the margin. In our data, the margin rate falls from 38.2% for lines with no discount to 22.7% for those with a 20% discount. A `margin` variable computed **before** the discount would have hidden this erosion.


### 2.1.3 Dates: extracting their parts

A date contains several useful pieces of information that you cannot use until they are **separated**: the year, the quarter, the month, the week, the day of the week, the weekend. You extract them with the `.dt` accessor, after **checking that the column really is a date** (and not text: Volume I, section 4.1.3).

```python
orders = pd.read_csv("data/orders.csv", parse_dates=["order_date"])
d = orders["order_date"].dt
orders["year"], orders["quarter"], orders["month"] = d.year, d.quarter, d.month
orders["iso_week"], orders["weekday"] = d.isocalendar().week, d.dayofweek + 1
orders["weekend"] = d.dayofweek >= 5
cols = ["order_id", "order_date", "year", "quarter", "iso_week", "weekday", "weekend"]
print(orders[cols].head(4).to_string(index=False))
```
<!--output-->
```text
 order_id order_date  year  quarter  iso_week  weekday  weekend
        1 2023-01-01  2023        1        52        7     True
        2 2023-01-01  2023        1        52        7     True
        3 2023-01-01  2023        1        52        7     True
        4 2023-01-01  2023        1        52        7     True
```

Look at the first row of the table above: January 1, 2023 is placed in **week 52**, while the calendar year says 2023 (it is week 52 of ISO year 2022). Two conventions deserve to be **written down**: `dayofweek` numbers the days from 0 (Monday) to 6 (Sunday), hence the `+ 1` to get 1 to 7; and the **ISO week** starts on Monday (not on Sunday, as on many American calendars), week 1 being the one that contains the first Thursday of the year. This last rule creates a nasty trap: **the last days of December can belong to week 1 of the following year**. December 29, 2025 is a Monday; it is in week 1 of **2026**.

```python
day = pd.Timestamp("2025-12-29")
print(day.year, day.isocalendar().year, day.isocalendar().week)
```
<!--output-->
```text
2025 2026 1
```


Of our 36,395 orders, 254 have an ISO year that differs from their calendar year. If you are not careful, a "revenue by year and by week" table built with `year` and `iso_week` would therefore put December 29, 2025 in "week 1 of 2025", together with the sales of early January, twelve months earlier. **Rule**: when you talk about weeks, keep **the ISO year with the ISO week** (`isocalendar().year`), never the calendar year.

The parts of a date are then used to group. Here is revenue by day of the week: link the lines to their date, then group.

```python
x = x.merge(orders[["order_id", "order_date", "customer_id", "channel", "weekday"]], on="order_id", validate="m:1")
revenue_by_day = x.groupby("weekday")["amount"].sum().round(0)
print(revenue_by_day.to_string())
```
<!--output-->
```text
weekday
1    508828.0
2    461784.0
3    487038.0
4    517374.0
5    611017.0
6    722969.0
7    344146.0
```


Saturday (day 6) is the strongest day (\$723,000 over three years) and Sunday (day 7) the weakest (\$344,000): a ratio of 2.1 between the two. This weekly pattern, invisible in the date column, appears as soon as you derive the day.

You get the same parts of a date in **SQL**, which is useful when the data stay in a database. Here is the count of orders by day of the week with **DuckDB**, an SQL engine that reads CSV files directly and speaks a dialect very close to PostgreSQL; we then verify that it gives the same result as pandas.

```python
import duckdb
q = "select date_part('isodow', order_date) as day, count(*) as n from 'data/orders.csv' group by 1 order by 1"
n_sql = duckdb.sql(q).df().set_index("day")["n"]
n_pd = orders["weekday"].value_counts().sort_index()
print("same result as pandas:", (n_sql.values == n_pd.values).all())
```
<!--output-->
```text
same result as pandas: True
```

### 2.1.4 Classes: cutting up a continuous variable

An order value is a **continuous** variable: it takes thousands of different values. For a dashboard, a customer segmentation, or a pivot table, you cut it into **classes** (Volume I, section 5.1). Two tools, two philosophies:

- **`pd.cut`** cuts at **boundaries that you choose** (0, 50, 100, 200, and so on): the classes have a **business** meaning ("small order", "large order"), but unequal counts;
- **`pd.qcut`** cuts at **quantiles**: each class contains the same number of rows (ten deciles of about 3,640 orders), but the boundaries are numbers that say little.

```python
baskets = x.groupby("order_id", as_index=False).agg(order_value=("amount", "sum"), customer_id=("customer_id", "first"), date=("order_date", "first"))
bounds = [0, 50, 100, 200, np.inf]
baskets["class"] = pd.cut(baskets["order_value"], bounds, right=False, labels=["< 50", "50 to 100", "100 to 200", "200 and up"])
baskets["decile"] = pd.qcut(baskets["order_value"], 10, labels=False) + 1
print(baskets["class"].value_counts().sort_index().to_string())
print(baskets.groupby("decile")["order_value"].agg(["min", "max"]).round(0).head(3).to_string())
```
<!--output-->
```text
class
< 50          10874
50 to 100     11261
100 to 200    10445
200 and up     3815
         min   max
decile            
1        2.0  22.0
2       22.0  36.0
3       36.0  50.0
```


The parameter `right=False` deserves attention: it makes each class **closed on the left and open on the right** (100 is excluded from "50 to 100"). Without it, an order of **exactly** \$100 would go into the class "50 to 100"; with it, into "100 to 200". Both conventions are defensible; what matters is **to choose one and write it down**, otherwise two tables made from the same file disagree by a few rows. The resulting classes give 10,874 orders under \$50 and 3,815 of \$200 and up, or 10% of the orders. As for the deciles, the first one stops at \$22 and the fifth at \$80, the median order value.

The equivalent in SQL is written with `CASE`, which evaluates the conditions **in order** and stops at the first true one. Let us verify that the two methods classify the orders in the same way.

```python
con = duckdb.connect(); con.register("baskets", baskets)
q = "select case when order_value < 50 then '< 50' when order_value < 100 then '50 to 100' when order_value < 200 then '100 to 200' else '200 and up' end as class, count(*) as n from baskets group by 1"
n_case = con.sql(q).df().set_index("class")["n"]
print("CASE = cut:", (n_case.reindex(vc.index.astype(str)).values == vc.values).all())
```
<!--output-->
```text
CASE = cut: True
```

> 🧭 **In practice: choosing the boundaries.** Start from the use. If the classes serve a decision ("discount from \$200 up"), the boundaries come from the business. If they serve to compare groups of similar size, take quantiles. In both cases, **keep the original continuous variable** next to the class: you can always reclassify, you cannot "unclassify".

### 2.1.5 Indicators, ranks, and lagged variables

An **indicator** (or binary variable) is true or false: "the order was placed on a weekend", "the order is over \$200", "the line had a discount". It is the simplest derived variable, and one of the most useful, because the mean of an indicator **is a proportion**: the mean of `weekend` is the share of orders placed on a weekend.

The most delicate variables are those that **look at another row**: "the time since the same customer's previous order", "the rank of the order in the customer's history". They call for two steps: **sort** ("previous" only makes sense in an order) and **group** (the order that precedes an order is an order **by the same customer**). In pandas, `groupby` then `shift` moves each group down by one row; `cumcount` numbers the rows of a group.

```python
baskets = baskets.sort_values(["customer_id", "date", "order_id"]).reset_index(drop=True)
g = baskets.groupby("customer_id")
baskets["order_rank"] = g.cumcount() + 1
baskets["gap_days"] = (baskets["date"] - g["date"].shift()).dt.days
baskets["dormant_180"] = baskets["gap_days"] > 180
one = baskets[baskets["customer_id"] == 2]
print(one[["order_id", "date", "order_value", "order_rank", "gap_days", "dormant_180"]].to_string(index=False))
```
<!--output-->
```text
 order_id       date  order_value  order_rank  gap_days  dormant_180
      434 2023-01-18         7.90           1       NaN        False
     2517 2023-04-11        18.90           2      83.0        False
     7304 2023-09-27       310.20           3     169.0        False
    17755 2024-08-05       135.70           4     313.0         True
    19508 2024-10-05       159.40           5      61.0        False
    29212 2025-07-05        24.62           6     273.0         True
    30003 2025-08-01        75.82           7      27.0        False
    35090 2025-12-09        21.43           8     130.0        False
    35460 2025-12-16        89.31           9       7.0        False
```


The first order of customer no. 2 has an **empty** gap (`NaN`), and that is correct: there is no previous order. A common mistake would be to replace this blank with zero, which would say "this customer ordered again the same day". For the 4,806 customers who placed an order, 4,806 orders have no previous one (one per customer), and the **median** time between two consecutive orders by the same customer is 47 days. The indicator `dormant_180` flags the orders placed more than six months after the previous one: 13.2% of the orders that **have** a previous one. Notice that `NaN > 180` is `False`: computed on all the rows, the indicator dilutes this proportion to 11.4%. **The choice of the denominator is a decision**: document it, "among the orders that have a previous one".

The lag also brings out the shape of buying behavior. Here, the customer comes back after 83 days, then 169, then 313: they seem to be drifting away. But the next gap is only 61 days, and the last one 7: a few longer gaps are a signal to watch, not yet a departure. The variable `gap_days`, which the `date` column did not show, makes this behavior **visible** and **measurable**.

> 🧪 **Experiment: the same gap in SQL.** In SQL, the window function `LAG(date) OVER (PARTITION BY customer_id ORDER BY date)` plays the role of `groupby` + `shift` (Volume I, section 3.3.4). Remember the equivalence: `partition by` ↔ `groupby`, `order by` ↔ `sort_values`, `lag` ↔ `shift`.

### 2.1.6 From text to key

To link two sources, you need a **key** that is written the same way on both sides. Yet text is the least reliable material: the register writes "ÉTAGÈRE COMPACT", the shop's product list "Étagère compact", a supplier "etagere compact". Three spellings, one object. The first transformation, before any join on text, is to **normalize**: put everything in lowercase, remove the accents, replace punctuation with spaces, collapse repeated spaces.

```python
import unicodedata, re
def text_key(s):
    s = "".join(c for c in unicodedata.normalize("NFD", str(s)) if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", s.lower())).strip()
examples = ["ÉTAGÈRE COMPACT", "Étagère compact", " etagere  compact ", "Étagère-compact."]
print([text_key(e) for e in examples])
```
<!--output-->
```text
['etagere compact', 'etagere compact', 'etagere compact', 'etagere compact']
```


The Unicode decomposition "NFD" splits each accented letter into a plain letter and a **combining accent**; the accents are then removed. The four spellings give a single key. But be careful: **normalizing is not deduplicating**. In our list of 120 products, there are only 60 distinct names, and normalization removes none of them (60 keys): **each name is carried by two different products**. A text key makes two spellings comparable; it does not say whether two distinct objects carry the same name. This ambiguity is one of the threads of the next section.

### 2.1.7 Three traps, and how to document

**Trap 1: division by zero.** A ratio whose denominator can be zero must provide for that case. In pandas, `x / 0` gives `inf` (infinity) and `0 / 0` gives `NaN`, without an error: one `inf` in a mean makes it infinite, and nobody is warned. Let us compute the average order value per customer over 2025. Customers who did not order that year have neither revenue nor orders: their average order value is **not defined**.

```python
x25 = x[x["order_date"].dt.year == 2025]
cu = pd.read_csv("data/customers.csv")[["customer_id"]]
cu = cu.merge(x25.groupby("customer_id").agg(revenue=("amount", "sum"), n=("order_id", "nunique")), on="customer_id", how="left")
cu["average_order"] = cu["revenue"] / cu["n"]
print("customers with no order in 2025:", int(cu["n"].isna().sum()), "| undefined average orders:", int(cu["average_order"].isna().sum()))
print("mean of the average orders (buyers):", round(cu["average_order"].mean(), 2), "| with zeros:", round(cu["average_order"].fillna(0).mean(), 2))
```
<!--output-->
```text
customers with no order in 2025: 2125 | undefined average orders: 2125
mean of the average orders (buyers): 101.14 | with zeros: 65.32
```


Of 6,000 customers, 2,125 bought nothing in 2025. Leaving them as `NaN` gives a mean of **\$101.14** (that of the buyers); replacing them with zero drags it down to \$65.32. Neither calculation is "wrong": they answer two different questions. What would be wrong is **not knowing which one you did**.

**Trap 2: the missing value that spreads.** An arithmetic operation with a `NaN` gives a `NaN`. If you compute a customer's total revenue by **adding** their revenues by channel, everyone who did not buy in one of the three channels has an empty total.

```python
by_channel = x25.pivot_table(index="customer_id", columns="channel", values="amount", aggfunc="sum")
bad = by_channel["Shop"] + by_channel["Website"] + by_channel["Social"]
good = by_channel.sum(axis=1)
print("empty totals with +:", int(bad.isna().sum()), "out of", len(by_channel), "| with sum(axis=1):", int(good.isna().sum()))
```
<!--output-->
```text
empty totals with +: 3224 out of 3875 | with sum(axis=1): 0
```


With the `+` operator, 3,224 totals out of 3,875 (83%) are lost, whereas `sum` with `axis=1` **ignores** the blanks. Remember the rule: **`sum` ignores missing values, `+` spreads them**. Neither is better than the other, but you have to choose knowingly.

**Trap 3: data leakage.** A derived variable **leaks** when it uses information that was not known on the date when you want to use it. Imagine that the owner wants to spot, on June 30, 2025, the customers who will order again in the second half of the year. Among the customers who had already ordered, we compute two versions of "number of orders": one **up to** June 30, the other **in total**, future included.

```python
cutoff = pd.Timestamp("2025-06-30")
before = baskets[baskets["date"] <= cutoff].groupby("customer_id").size().rename("before")
total = baskets.groupby("customer_id").size().rename("total")
target = baskets[(baskets["date"] > cutoff) & (baskets["date"].dt.year == 2025)].groupby("customer_id").size().rename("h2")
t = pd.concat([before, total, target], axis=1).dropna(subset=["before"]).fillna(0)
from sklearn.metrics import roc_auc_score
y = (t["h2"] > 0).astype(int)
print("AUC with 'before':", round(roc_auc_score(y, t["before"]), 3), "| with 'total':", round(roc_auc_score(y, t["total"]), 3))
```
<!--output-->
```text
AUC with 'before': 0.776 | with 'total': 0.875
```


Of 4,409 customers who had already ordered by June 30, 63% order in the second half of the year. The honest variable (`before`) has a modest ranking power (an AUC of 0.78: 0.5 would be chance, 1 a perfect ranking), while the version that looks into the future (`total`, which **contains** the orders of the second half) looks much better: 0.87. This difference is worth nothing: it is the **target** slipping into the prediction. Rule: **any variable used to predict must be computed only from data that precede the prediction date**. So when you derive a variable, ask yourself: "*on what date could I have computed it?*" (Volume III comes back in detail to data leakage and model evaluation.)

**Document each variable you create.** A derived variable without a definition is a debt. A **card** of a few lines is enough; chapter 4 of this volume turns it into a full data dictionary.

| Field | Example for `margin_before_tax` |
|---|---|
| Name | `margin_before_tax` |
| Definition | revenue before tax of the line minus quantity × purchase cost |
| Unit | dollars |
| Formula | `amount / 1.20 − quantity × purchase_cost` |
| Assumptions | 20% sales tax (fictional); current purchase cost from the product list, without shipping costs |
| Special cases | a product with no purchase cost gives an empty margin (never zero) |
| Author, date | the analyst, date of creation |

> ✅ **Key takeaways.**
> - A derived variable is a **decision about a definition**: unit, basis of calculation, edge cases. You **write it down**.
> - A **ratio for a group** is computed from the **sums**, never by averaging ratios.
> - For dates: extract the year, quarter, month, and day; keep **the ISO year with the ISO week**.
> - Classes are chosen (`cut`, business boundaries) or computed (`qcut`, quantiles); **write down the convention for the boundaries** and keep the original variable.
> - A time gap or a rank requires you to **sort** and then **group**; the blank of a first gap is **not** a zero.
> - Three traps: division by zero, the `NaN` that spreads (`sum` ≠ `+`), and **data leakage**.

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 and 2.2, exercises 2.1 to 2.4.


## 2.2 Merging and joining datasets

The owner's request fits in one table, and the data arrive in pieces: twelve register files, a website export, a products table. This section teaches you to **put the pieces back together** without losing or inventing any: understand the types of join and **cardinality**, **check** the row counts before and after each operation, **stack** the register files despite their changing formats, **read** the website export and **harmonize** the two sources into a single sales table, then **look for what is missing**. At the end, you find the same result with three tools (pandas, SQL, R), and you finally open the truth file to judge the work.

### 2.2.1 Four ways to put tables together

There are two families of operations, which do not answer the same question:

- **Joining** (*merge*, *join*) links two tables **side by side**: each row of the first receives, from the second, the columns that correspond to it, according to a **key**. You add **columns**.
- **Stacking** (*concat*, *union*) puts two tables **one below the other**: they must have the same structure. You add **rows**.

For a join, the question that changes everything is: **what do you do with the rows that have no match?** There are four answers, found under the same names in SQL, in R, and in Power Query.

| Type (`how=`) | Keeps… | Rows without a match |
|---|---|---|
| `inner` | only the rows present **on both sides** | lost |
| `left` | **all** the rows of the left table | on the right: empty columns (`NaN`) |
| `right` | all those of the right table | on the left: empty columns |
| `outer` | **all** the rows of both tables | empty columns on one side or the other |

On three product rows and three stock rows, the option `indicator=True` adds a column that says **where each row comes from**: it is the best diagnostic tool for a join.

```python
a = pd.DataFrame({"product_id": [1, 2, 3], "name": ["Bowl", "Vase", "Throw"]})
b = pd.DataFrame({"product_id": [2, 3, 4], "stock": [10, 0, 7]})
print(a.merge(b, on="product_id", how="outer", indicator=True).to_string(index=False))
```
<!--output-->
```text
 product_id  name  stock     _merge
          1  Bowl    NaN  left_only
          2  Vase   10.0       both
          3 Throw    0.0       both
          4   NaN    7.0 right_only
```

Product 1 has no stock (`left_only`), product 4 has no name (`right_only`), products 2 and 3 are present on both sides (`both`). An `inner` join would have kept only these last two; a `left` join, products 1, 2, and 3. **The choice of the type of join is a choice of analysis**: if you want the revenue of **all** the products in the list, including those that sold nothing, you need a `left` join starting from the product list; an `inner` join would make these products **disappear** without the slightest message.

> ⚠️ **Pitfall: the `inner` join that makes rows disappear.** By default, `merge` makes an `inner` join. If the key is badly written on one side (a capital letter, a space), the rows concerned **disappear** without an error. So always check the number of rows before and after.

### 2.2.2 Cardinality and checking the row counts

The **cardinality** of a join says how many rows on the right correspond to one row on the left.

- **1–1**: each key appears at most once on both sides (a customer, their identity record).
- **1–n** (or **n–1** seen from the other side): one key of the "one" table corresponds to several rows of the other (a product, its sales lines). This is the most common case, and the healthiest: you **add columns** without changing the number of rows of the "n" table.
- **n–n**: the key is repeated **on both sides**. Each row on the left is associated with **all** the rows on the right that have the same key: the number of rows **multiplies**. It is almost always an accident.

You test cardinality with the parameter `validate` (`"1:1"`, `"1:m"`, `"m:1"`, `"m:m"`): pandas raises an error if reality does not match what you **declared**. (`"m:m"` is accepted but verifies nothing.) It is the simplest way to turn an unspoken assumption into a check. And four checks, to make after **every** join, sum up the method of the chapter:

1. the **number of rows** before and after (a `left` join starting from the "n" table must not change it);
2. the **sum** of a column of the "n" table before and after;
3. the **number of rows without a match** (`indicator`);
4. the **uniqueness** of the key on the "one" side.

```python
def check_join(left, right, key, how="left"):
    r = left.merge(right, on=key, how=how, indicator=True)
    return {"rows before": len(left), "rows after": len(r),
            "duplicate keys on the right": int(right.duplicated(key).sum()),
            "without a match": int((r["_merge"] == "left_only").sum())}
print(check_join(lines, prod[["product_id", "purchase_cost"]], "product_id"))
```
<!--output-->
```text
{'rows before': 83905, 'rows after': 83905, 'duplicate keys on the right': 0, 'without a match': 0}
```


For the join of the sales lines with the products, the checks made by this function pass: 83,905 rows before and 83,905 after, no duplicate key on the products side (0), no row without a match (0). The fourth check, the sum, then follows by itself: if no row is added or lost, the sum of a column cannot move. **We can go ahead.** Keep this little function: later on, you will see joins that do not pass.

### 2.2.3 Stacking the twelve register files

The shop's register sends **one file per month**. To answer the owner, you have to put them end to end, and that is where the trouble begins: **the format changed during the year**. This phenomenon has a name, **schema drift**: the source evolved (a software update, a change of regional settings) and told nobody.

| Months | File encoding | Separator | Decimal mark | Name of the quantity column | Date | Other differences |
|------------|----------------|---------|---------|--------------|----------------|------------------|
| January to June | `cp1252` (old Windows) | `;` | `,` | "Qty" | `dd/mm/yyyy` | |
| July to September | UTF-8 with a "BOM" | `;` | `,` | "Quantity" | `dd/mm/yy` (2-digit year) | |
| October to December | UTF-8 with a "BOM" | `,` | `.` | "Qty" | `dd/mm/yyyy` | an extra column "Discount (%)", fields in quotation marks |

(The BOM, *byte order mark*, is an invisible signature that some programs place at the start of a UTF-8 file.) Each file begins with **three title rows** (one of them empty), repeats its **header** about every sixty lines (as on each printed "page"), and ends with a **total row**. In all three formats, the day comes before the month: `03/11/2025` is November 3. None of these features is an error; they are **layout conventions** that a program has to know. The most robust approach is to **guess nothing by hand**: **detect** the format of each file, then apply the same steps. First, open the file as bytes and choose the encoding: try UTF-8, and fall back on `cp1252` if the decoding fails.

```python
import io, glob, os
def read_raw(path):
    raw = open(path, "rb").read()
    try:
        text = raw.decode("utf-8-sig")        # "sig": removes the BOM, the byte order mark
    except UnicodeDecodeError:
        text = raw.decode("cp1252")
    rows = text.splitlines()
    sep = ";" if rows[3].count(";") > rows[3].count(",") else ","
    return rows, sep
```

The separator is detected on the header row (the fourth): it has more semicolons than commas in a semicolon file, and the other way around (decimal commas do not appear in the header). Next, read the body as **text** (never an automatic conversion: we convert explicitly), remove the total and the repeated headers, and harmonize the column names.

```python
RENAME = {"Ticket no.": "ticket", "Ticket": "ticket", "Qty": "quantity", "Quantity": "quantity", "Date": "date", "Time": "time",
          "Item": "item", "Category": "category", "Unit price": "unit_price", "Discount (%)": "discount_pct", "Amount": "amount"}
def open_register(path):
    rows, sep = read_raw(path)
    dec = "," if sep == ";" else "."
    total = float(rows[-1].split(sep)[-1].replace(dec, "."))
    df = pd.read_csv(io.StringIO("\n".join(rows[3:-1])), sep=sep, dtype=str, keep_default_na=False).rename(columns=RENAME)
    return df[~df["ticket"].isin(["Ticket no.", "Ticket"])].copy(), total, dec
```

What remains is to **set the types**: numbers (replacing the local decimal mark with a point), whole quantity, date (the format depends on the length of the text: ten characters for a four-digit year, eight for a two-digit year).

```python
def type_register(df, dec, name):
    for c in ["unit_price", "amount", "discount_pct"]:
        df[c] = pd.to_numeric(df[c].str.replace(dec, "."), errors="coerce") if c in df else np.nan
    df["quantity"] = df["quantity"].astype(int)
    df["date"] = pd.to_datetime(df["date"], format="%d/%m/%Y" if len(df["date"].iloc[0]) == 10 else "%d/%m/%y")
    df["file"] = name
    df["order_id"] = df["ticket"].str.lstrip("T").astype(int)
    return df
```

We then apply the same functions to the twelve files, stack them with `pd.concat`, and build a control table **at the same time**: for each file, the **total displayed at the foot** and the **sum of the amounts read**. The total row of the file serves as a **control total**.

```python
pieces, ctrl = [], []
for f in sorted(glob.glob("data/register/register_2025-*.csv")):
    df, total, dec = open_register(f)
    df = type_register(df, dec, os.path.basename(f))
    pieces.append(df)
    ctrl.append((os.path.basename(f), len(df), total, round(df["amount"].sum(), 2), int(df["amount"].isna().sum())))
register = pd.concat(pieces, ignore_index=True)
ctrl = pd.DataFrame(ctrl, columns=["file", "lines", "displayed_total", "sum_read", "empty_amounts"])
ctrl["gap"] = (ctrl["displayed_total"] - ctrl["sum_read"]).round(2)
print(len(register), "lines |", register["file"].nunique(), "files")
print(ctrl.iloc[[0, 3, 6, 9, 11]].to_string(index=False))
```
<!--output-->
```text
12678 lines | 12 files
                file  lines  displayed_total  sum_read  empty_amounts     gap
register_2025-01.csv    955         38882.41  37826.31             36 1056.10
register_2025-04.csv   1013         45832.57  45426.14             31  406.43
register_2025-07.csv    877         41595.82  41035.68             21  560.14
register_2025-10.csv   1138         51321.48  49839.95             38 1481.53
register_2025-12.csv   1694         73384.87  70924.34             63 2460.53
```


Stacked, the twelve files give 12,678 sales lines. But the control table is **clear**: for each file, the sum of the amounts read is **below** the total displayed by the register, by a gap that ranges from \$406 to \$2,461 depending on the month. Over the year, the register announces \$560,973.91, and our table contains only \$547,896.42, which is **\$13,077.49 less**. A join or a read that "works" without an error can lose money in this way, and it is the **total row of the file**, which we could have thrown away with the titles, that revealed it.

Where does the gap come from? The column `empty_amounts` gives the lead: **399 lines (3.1%) have no amount** (an empty cell in the export). Yet a register line contains what it takes to **rebuild** its amount: quantity × unit price, minus the discount. The discount is written only in the files from October to December; before that, it is unknown, and we assume zero (this is an **assumption** to document, which we will test later). The rebuilt amounts are **flagged**, never silently mixed with the amounts read.

```python
register["empty_amount"] = register["amount"].isna()
discount = register["discount_pct"].fillna(0)
register["corrected_amount"] = register["amount"].fillna((register["quantity"] * register["unit_price"] * (1 - discount / 100)).round(2))
register["same_as_previous"] = register.duplicated(["ticket", "date", "time", "item", "category", "quantity", "unit_price", "amount"])
by_file = register.groupby("file")["corrected_amount"].sum().round(2).values
print("gap remaining over the year:", round(by_file.sum() - ctrl["displayed_total"].sum(), 2), "$")
print("lines strictly identical to an earlier line:", int(register["same_as_previous"].sum()))
```
<!--output-->
```text
gap remaining over the year: 3498.68 $
lines strictly identical to an earlier line: 154
```


After the rebuilding, the gap does not disappear: it **changes sign**. Instead of \$13,077 **missing**, there is now \$3,499 **too much** (0.62% of the total). The main cause is the file's second anomaly: lines **strictly identical** to an earlier line, 154 of them, worth \$7,009: some are probably **double scans** at the register.

Should you delete them? The control total says **how many** dollars there are in excess, not **which** lines are, because two identical lines can also be **legitimate**: a customer who buys the same item twice, recorded in two passes. Here is the arithmetic of the two possible decisions.

| Decision | Gap with the register's total |
|---|---|
| keep all the lines (and flag them) | +\$3,499 (+0.62%) |
| delete all the identical lines | −\$3,511 (−0.63%) |

The two errors are of the same size and of opposite sign: neither decision is exact, and the right answer is to **delete nothing without proof**: you **keep** the lines, you **flag** them (`same_as_previous`), and you **write down** the remaining uncertainty (about 0.6% of the register's revenue). At the end of the section, we will open the truth file to find out what really happened.


![Monthly gap between the total displayed at the foot of each register file and the sum of the amounts read: before correction, the empty amounts make money "go missing" (orange bars, positive); after rebuilding, the duplicated lines make too much appear (blue bars, mostly negative).](figures/ch02-register-gaps.png)

### 2.2.4 Reading the website export

The website export is of another kind: one file of order headers (`site_orders.csv`) and one file of lines (`site_lines.csv`), linked by the reference `order_ref`. Everything is written **as text**, and the method is the same: convert nothing automatically, **look** first.

```python
site = pd.read_csv("data/site_orders.csv", dtype=str, keep_default_na=False)
site_lines = pd.read_csv("data/site_lines.csv")
print(site[["order_ref", "created_at", "status", "total", "currency"]].head(4).to_string(index=False))
print(site["status"].value_counts().to_dict())
print(site["currency"].value_counts().to_dict())
```
<!--output-->
```text
 order_ref          created_at status    total currency
WEB-023473 2025-01-01 09:27:00   PAID  34,92 $      USD
WEB-023450 2025-01-01 11:44:00   paid  63,66 $      usd
WEB-023464 2025-01-01 13:14:00   paid 195,40 $      USD
WEB-023465 2025-01-01 14:22:00   paid  81,07 $      USD
{'paid': 3629, 'PAID': 1537, 'Paid': 907, 'cancelled': 186}
{'USD': 4987, 'usd': 643, '$': 629}
```

Three remarks. The **status** of a paid order is written in three ways (`paid`, `PAID`, `Paid`): a comparison with `== "paid"` would leave out 40% of the paid orders. The **currency** is written in three ways too (`USD`, `usd`, `$`): a single currency in reality, but a `groupby` on the raw column would make three groups of it. And the **amount** is a text, with or without a symbol, with a comma or a point depending on the row: `"34,92 $"`, `"158.42"`. The sneakiest problem is elsewhere: let us look at the order of magnitude of the amount month by month, after a conversion that ignores any exotic format for now.

```python
site["raw"] = pd.to_numeric(site["total"].str.replace("$", "").str.replace(" ", "").str.replace(",", "."), errors="coerce")
site["datetime"] = pd.to_datetime(site["created_at"].str.replace("Z", "", regex=False), format="ISO8601")
site["month"] = site["datetime"].dt.month
medians = site[site["customer_email"].str.lower() != "test@example.com"].groupby("month")["raw"].median().round(0)
print(medians.loc[7:11].to_string())
```
<!--output-->
```text
month
7       91.0
8       87.0
9     1741.0
10    8426.0
11    7190.0
```


Here is an anomaly that **only an order-of-magnitude check** detects: the **median amount** is \$87 in August, \$1,741 in September, and \$8,426 in October. Nobody sold \$8,000 worth of candles in a typical order: from a certain date on, the platform exports the amounts **in cents**. The break coincides with another change, a discreet one: from September 15, the text of the date ends with a `Z` (ISO 8601, UTC time), which it did not before. An update of the website changed **two things at once**, and announced neither. The hypothesis to test: *the amounts are in cents exactly when the date carries the `Z`*. The raw median is \$83 without the `Z` and \$7,901 with it.

We **test the hypothesis** in the only convincing way: correct, then **compare with another source**, here the sum of the detail lines of each order, which is independent of the total amount in the header.

```python
site["in_utc"] = site["created_at"].str.endswith("Z")
site["total_num"] = np.where(site["in_utc"], site["raw"] / 100, site["raw"])
site_lines["amount"] = (site_lines["qty"] * site_lines["unit_price"] * (1 - site_lines["discount_pct"] / 100)).round(2)
sum_lines = site_lines.groupby("order_ref")["amount"].sum().rename("sum_lines")
test = site[site["customer_email"].str.lower() != "test@example.com"].drop_duplicates("order_ref").merge(sum_lines, on="order_ref", how="left")
print("orders whose total equals the sum of the lines:", round(((test["total_num"] - test["sum_lines"]).abs() < 0.011).mean() * 100, 1), "%")
```
<!--output-->
```text
orders whose total equals the sum of the lines: 100.0 %
```


Of 6,078 orders, **100%** have a total equal to the sum of their lines: the hypothesis "cents if and only if `Z`" is confirmed, to the cent. The **date** itself remains to be examined. A `Z` means "UTC time": if that were really the case, the order times should shift by one or more hours compared with those before the update, since the shop is not on UTC time. Let us compare the average hour of the orders before and after.

```python
mean_hour = site.assign(h=site["datetime"].dt.hour).groupby("in_utc")["h"].mean().round(2)
print(mean_hour.to_dict())
```
<!--output-->
```text
{False: 15.45, True: 15.37}
```


The average hour (in decimal hours) is 15.45 before and 15.37 after: **no shift**. So the `Z` is a label with no effect on the times: the timestamps stayed in local time despite the label. We will treat them as local times, **documenting** the assumption (and reporting it to the person in charge of the website). This way of reasoning, testing a hypothesis on the distribution rather than believing it, is worth more than any time zone conversion made "just in case".

What remains is to **filter**. Three categories of rows are not sales: the **test orders** (address `test@example.com`), the **export duplicates** (the same reference twice: the export was run again), and the **canceled orders**. We remove them **in this order, counting what we remove**, so that we can account for it.

```python
site["email_norm"] = site["customer_email"].str.strip().str.lower()
n0 = len(site)
s1 = site[site["email_norm"] != "test@example.com"]
s2 = s1.drop_duplicates("order_ref")
s3 = s2[s2["status"].str.lower() != "cancelled"]
print("raw export:", n0, "| without tests:", len(s1), "| without duplicates:", len(s2), "| without canceled:", len(s3))
site_orders = site.assign(is_test=site["email_norm"] == "test@example.com", is_duplicate=site.duplicated("order_ref"), status_norm=site["status"].str.lower())
```
<!--output-->
```text
raw export: 6259 | without tests: 6199 | without duplicates: 6078 | without canceled: 5897
```


The export contains 6,259 rows; we remove 60 tests, 121 duplicates, and 181 canceled orders, which leaves **5,897 orders** (\$600,164.13 of revenue). The canceled orders amounted to \$17,551.32: they were not sold, and counting them would inflate revenue.

> 💡 **Intuition.** An export is not a fact, it is a **document** produced by a piece of software, with its conventions and its accidents. Before calculating with it, **read it as you would read a report**: what does it contain, what does each row mean, what has changed? The two accidents of this export (the cents, the duplicates) are detected by **orders of magnitude** and by **counting**, not by reading row after row.

### 2.2.5 Linking the sales to the products: the join that multiplies

The register records neither a product number nor a purchase cost, only the **name of the item** and its unit price. To compute a margin, we have to find the product in the products table. The first idea is to join **on the name**, normalized with the function `text_key` from section 2.1.6.

```python
products = pd.read_csv("data/products.csv")
register["name_key"] = register["item"].map(text_key)
products["name_key"] = products["product_name"].map(text_key)
by_name = register.merge(products[["name_key", "product_id", "purchase_cost"]], on="name_key", how="left")
print("lines before:", len(register), "| after the join on the name:", len(by_name))
try:
    register.merge(products[["name_key", "product_id"]], on="name_key", validate="m:1")
except Exception as e:
    print(type(e).__name__, ":", str(e).splitlines()[0])
```
<!--output-->
```text
lines before: 12678 | after the join on the name: 25356
MergeError : Merge keys are not unique in right dataset; not a many-to-one merge
```


The number of rows **doubles**: from 12,678 to 25,356. The cause, seen in 2.1.6: **each product name is carried by two products**, so each register line ends up associated with both. Revenue, recomputed on this table, would go from \$547,896 to \$1,095,793. This is the classic trap of the **n–n** join: no error, a result that is **twice too large**. The parameter `validate="m:1"` catches it, with a clear message (the last line displayed above); that is why you should **always** declare it.

What can we do? Look for a **second element for the key**. The two products that share a name have **different prices** (with one exception, see below): the price of the register line should equal the price in the product list plus the 3% rise of January 1, 2025, which lets us decide between them. Joining on a **price** raises a technical problem: decimal numbers are not always exactly equal (rounding). So we join on the name, then **filter** the candidates whose price is "close enough" (within one cent).

```python
products["price_2025"] = (products["selling_price"] * 1.03).round(2)
c = register.reset_index().merge(products[["name_key", "product_id", "price_2025", "purchase_cost"]], on="name_key")
c = c[(c["unit_price"] - c["price_2025"]).abs() < 0.011]
n = c.groupby("index").size()
print("lines matched to a single product:", int((n == 1).sum()), "| ambiguous:", int((n > 1).sum()), "| without a candidate:", len(register) - len(n))
```
<!--output-->
```text
lines matched to a single product: 12452 | ambiguous: 226 | without a candidate: 0
```


With the price, **12,452 lines** find a **single** product, none is without a candidate, and 226 remain **ambiguous**. These correspond to one pair of products, numbers 62 and 72 (both called "Notepad matte"), which have **exactly the same price** (\$2.90) **and the same purchase cost** (\$1.53 for both): **nothing** in the register line can tell which product it is. Two consequences:

- the identity of the product remains **unknown** for these 226 lines: we leave `product_id` **empty** rather than drawing lots;
- but the **margin is not affected**, since the two products have the same cost: we can fill in the mean of the candidates' costs. This is an **ambiguity with no consequence for the question asked**, and that is what you should write (it would have one for a question about the stock of each product).

We store this result in the register table: the product number when it is unique, the purchase cost in every case.

```python
unique = n[n == 1].index
register["product_id"] = np.nan
register.loc[unique, "product_id"] = c[c["index"].isin(unique)].set_index("index")["product_id"]
register["purchase_cost"] = c.groupby("index")["purchase_cost"].mean()
print(register[["item", "unit_price", "product_id", "purchase_cost"]].head(3).to_string(index=False))
print("lines without product_id:", int(register["product_id"].isna().sum()), "| without a cost:", int(register["purchase_cost"].isna().sum()))
```
<!--output-->
```text
         item  unit_price  product_id  purchase_cost
Skillet matte       40.07         2.0          21.47
   Rug nordic       64.79        26.0          28.56
Teapot rustic       52.43         5.0          24.65
lines without product_id: 226 | without a cost: 0
```


For the website, the question does not arise: the lines carry a **product reference** (`sku`, such as `P043`) that directly contains the product number. A real key is worth more than the best reconstruction: if you can get an identifier from the source rather than a label, **ask for it**.

> ⚠️ **Pitfall: items with the same name.** In our data, this is a by-product of how they were made; in real life, it is common (two customers named "Smith", two items called "Blue cushion" in different sizes). **A name is never a key.** When you are forced to join on a label, test the uniqueness of the key (`validate=`), add a second criterion, and **count** what remains ambiguous.


![Number of register lines before and after the join with the products: the join on the name alone doubles the lines; adding the price to the key restores a single product, except for one pair of indistinguishable products.](figures/ch02-join-row-counts.png)

### 2.2.6 Harmonizing and stacking: the sales table

The two sources are now clean. To stack them, they must have the **same schema**: same column names, same types, same units. You **design it first**, like a contract.

| Common column | Definition | Register | Website |
|------------------------------|---------------------|------------------------------|------------------------------|
| `source`, `channel` | where the line comes from | `register`, `Shop` | `website`, `Website` |
| `order_id` | order number | ticket number without the `T` | reference without `WEB-` |
| `date` | day of the sale | date of the ticket | date of the timestamp |
| `product_id`, `product_name`, `category` | product, in normalized writing | rebuilt (2.2.5); name and category taken from the product list | `sku` converted; name and category taken from the product list |
| `quantity`, `unit_price`, `discount_pct` | as in the source | discount known only in the last quarter | `qty`, `unit_price`, `discount_pct` |
| `amount` | amount paid, with tax, **in dollars** | read, or rebuilt | quantity × price × (1 − discount) |
| `purchase_cost` | unit purchase cost | from the product list | from the product list |
| `rebuilt_amount`, `same_as_previous` | **quality flags** | yes / line identical to an earlier one | no |

The schema is the **contract** between the sources and the analysis: if a column cannot be filled honestly, you leave it **empty** rather than giving it a plausible value. Let us build the register part first. The name and the category come from the **product list** (a single way of writing each product, where the register sometimes uses capitals).

```python
name_ref = products.drop_duplicates("name_key").set_index("name_key")[["product_name", "category"]]
s_register = register.drop(columns=["category"]).join(name_ref, on="name_key")
s_register = s_register.assign(source="register", channel="Shop", amount=s_register["corrected_amount"], rebuilt_amount=s_register["empty_amount"])
print(s_register[["order_id", "product_name", "category", "quantity", "amount", "rebuilt_amount"]].head(3).to_string(index=False))
```
<!--output-->
```text
 order_id  product_name category  quantity  amount  rebuilt_amount
    23468 Skillet matte Cookware         1   40.07           False
    23468    Rug nordic     Home         1   64.79           False
    23458 Teapot rustic Cookware         1   52.43           False
```

Then the website part: keep only the valid orders, link the lines to their order, convert the product reference, compute the amount, and add the name, category, and cost from the product list with an **m:1** join (verified).

```python
ok = site_orders[~site_orders["is_test"] & ~site_orders["is_duplicate"] & (site_orders["status_norm"] != "cancelled")]
ls = site_lines.merge(ok[["order_ref", "datetime"]].assign(order_id=ok["order_ref"].str[4:].astype(int)), on="order_ref", validate="m:1")
ls = ls.assign(product_id=ls["sku"].str[1:].astype(int), quantity=ls["qty"])      # unit_price and discount_pct already have the right name
s_website = ls.merge(products[["product_id", "product_name", "category", "purchase_cost"]], on="product_id", validate="m:1")
s_website = s_website.assign(source="website", channel="Website", date=s_website["datetime"].dt.normalize(), rebuilt_amount=False, same_as_previous=False)
print("lines of valid orders:", len(ls), "| lines after the product join:", len(s_website))
```
<!--output-->
```text
lines of valid orders: 13510 | lines after the product join: 13510
```

All that is left is to **stack** the two parts, keeping only the columns of the contract, in the same order, then to compute the margin (2.1.2).

```python
cols = ["source", "channel", "order_id", "date", "product_id", "product_name", "category", "quantity", "unit_price", "discount_pct", "amount",
        "purchase_cost", "rebuilt_amount", "same_as_previous"]
sales = pd.concat([s_register[cols], s_website[cols]], ignore_index=True)
sales["margin_before_tax"] = sales["amount"] / 1.20 - sales["quantity"] * sales["purchase_cost"]
summary = sales.groupby("channel").agg(lines=("amount", "size"), orders=("order_id", "nunique"), revenue=("amount", "sum"), margin=("margin_before_tax", "sum"))
print(summary.round(0).to_string())
```
<!--output-->
```text
         lines  orders   revenue    margin
channel                                   
Shop     12678    5442  564473.0  178813.0
Website  13510    5897  600164.0  189431.0
```


**The table the owner asked for exists**: 26,188 sales lines for 2025, with the product, the category, the amount, the purchase cost, and the margin (37.9% of revenue before tax overall). The register has 5,442 orders for \$564,473 and the website 5,897 orders for \$600,164. But **a table is not reliable just because it was built without an error**: it now has to be checked.

![Preparation pipeline of the 2025 sales.](figures/ch02-pipeline.png)


### 2.2.7 Checking: compare with the database, then open the truth

To check the sales table, you need an **independent point of comparison**. Here, we have one: the database of Volume I (`orders` and `order_lines`), which contains the same sales as the management system recorded them. We compare, **channel by channel**, the revenue of our table with that of the database.

```python
ord_b = pd.read_csv("data/orders.csv", parse_dates=["order_date"])
base = lines.merge(ord_b[["order_id", "order_date", "channel"]], on="order_id", validate="m:1")
base = base[base["order_date"].dt.year == 2025]
comp = pd.DataFrame({"sales_table": sales.groupby("channel")["amount"].sum(), "database": base.groupby("channel")["amount"].sum()}).dropna()
comp["gap"] = comp["sales_table"] - comp["database"]
comp["gap_pct"] = comp["gap"] / comp["database"] * 100
print(comp.round(2).to_string())
```
<!--output-->
```text
         sales_table   database       gap  gap_pct
channel                                           
Shop       564472.59  560973.91   3498.68     0.62
Website    600164.13  617715.45 -17551.32    -2.84
```


Two gaps, **two explanations** to produce. For the **Shop**, the table exceeds the database by \$3,498.68 (+0.62%): this is exactly the gap with the control total in 2.2.3, that is, the identical lines **and** the approximate rebuilding of the amounts. For the **Website**, the table is **below** the database by \$17,551.32 (2.8%): this is the sum of the canceled orders removed in 2.2.4 (\$17,551.32), which exist in the database but are not sales. A gap is acceptable only **if it is explained**.

Now let us open the **truth**. The file `truth_register.csv` gives, for each line of each file, the number of the original order line and whether it is a real double scan. This tells us **what our decisions were worth**, something impossible in real life.

```python
truth = pd.read_csv("data/truth_register.csv")
register["position"] = register.groupby("file").cumcount(); truth["position"] = truth.groupby("file").cumcount()
rt = register.merge(truth[["file", "position", "line_id", "is_duplicate"]], on=["file", "position"], validate="1:1")
rt["true_amount"] = rt["line_id"].map(lines.set_index("line_id")["amount"])
ident = rt[rt["same_as_previous"]]
print("identical lines:", len(ident), "| real double scans:", int(ident["is_duplicate"].sum()), "| legitimate repeats:", int((ident["is_duplicate"] == 0).sum()))
empty = rt[rt["empty_amount"] & (rt["is_duplicate"] == 0)]
print("empty amounts: rebuilt", round(empty["corrected_amount"].sum(), 2), "$ | true", round(empty["true_amount"].sum(), 2), "$")
```
<!--output-->
```text
identical lines: 154 | real double scans: 67 | legitimate repeats: 87
empty amounts: rebuilt 16445.46 $ | true 16203.78 $
```


The truth sheds light on our choice. Of the 154 identical lines, only **67** are real double scans; **87** are legitimate repeats. Deleting all the identical lines would therefore have removed 87 real sales. By deleting nothing, we kept 67 lines too many, worth \$3,257: this is the bulk of the Shop's \$3,499 gap. The rest, \$242, comes from rebuilding the empty amounts: we assumed a discount of zero before October, and the rebuilt amount (\$16,445.46) slightly exceeds the true one (\$16,203.78), because there were discounts. **Neither of our two assumptions was perfect, and the total error stays at 0.62%**: that is what you write in the method note, and it is enough for the owner's question (the margin by category), but it would not be acceptable for an accounting reconciliation to the cent (chapter 3).

### 2.2.8 Looking for what is missing: anti-joins

A join tells you not only what **is found**, but also what **is not**. The **anti-join** (the rows of a table that have **no** match in the other) is the tool for finding what is missing. You get it with `indicator=True` and then a filter on `left_only`; `isin`, negated, does the same job on a single column. Three questions, in this spirit.

**Do all the website's references exist in the database?** We join the references of the export to those of the database (which are written `WEB-` followed by the number on six digits).

```python
refs_base = "WEB-" + ord_b["order_id"].astype(str).str.zfill(6)
anti = site[["order_ref"]].drop_duplicates().merge(refs_base.rename("order_ref"), on="order_ref", how="left", indicator=True)
print("export references absent from the database:", int((anti["_merge"] == "left_only").sum()), "| examples:", anti.loc[anti["_merge"] == "left_only", "order_ref"].head(3).tolist())
reverse = ord_b[(ord_b["channel"] == "Website") & (ord_b["order_date"].dt.year == 2025)]
print("2025 Website orders of the database absent from the export:", int((~("WEB-" + reverse["order_id"].astype(str).str.zfill(6)).isin(site["order_ref"])).sum()))
```
<!--output-->
```text
export references absent from the database: 60 | examples: ['WEB-T0011', 'WEB-T0015', 'WEB-T0014']
2025 Website orders of the database absent from the export: 0
```


The 60 references absent from the database are **test orders** (their number begins with `WEB-T`): the anti-join would have found them even without the email address. In the other direction, **no** order of the database is absent from the export: nothing was lost in the extraction.

**What share of the business is in neither of the two files?** The owner asked for "the register and the website". Yet the shop also sells through a third channel, social media: the database shows it.

```python
revenue_channels = base.groupby("channel")["amount"].sum()
covered = revenue_channels[["Shop", "Website"]].sum()
print("share of 2025 revenue covered by the register and the website:", round(covered / revenue_channels.sum() * 100, 1), "%")
print("revenue of the Social channel, absent from both sources:", round(revenue_channels["Social"], 0), "$")
```
<!--output-->
```text
share of 2025 revenue covered by the register and the website: 89.0 %
revenue of the Social channel, absent from both sources: 146074.0 $
```


The two sources cover **89%** of 2025 revenue: the Social channel, \$146,074 (11%), has **no source** in the files we were given. This is something to **tell the owner** before she presents the table as "all the sales".

**Do the website's email addresses find the customers of the CRM?** Joining the website's orders to the customers of the CRM goes through the email address. Let us first try on the **raw** spelling, then on a **normalized** one (spaces removed, lowercase).

```python
crm = pd.read_csv("data/crm_customers.csv", dtype=str, keep_default_na=False)
valid = site[site["email_norm"] != "test@example.com"].drop_duplicates("order_ref")
raw_ok = valid["customer_email"].isin(set(crm["email"]))
norm_ok = valid["email_norm"].isin(set(crm["email"].str.strip().str.lower()))
print("emails found in the CRM: raw", round(raw_ok.mean() * 100, 1), "% | normalized", round(norm_ok.mean() * 100, 1), "%")
```
<!--output-->
```text
emails found in the CRM: raw 87.7 % | normalized 100.0 %
```


On the raw spelling, **750 orders** out of 6,078 do not find their customer (an 87.7% success rate): capital letters, extra spaces. After a normalization in two operations, everything is found (100%). This difference illustrates the principle of any join on text: **normalize before joining**, then measure the match rate.

> ✅ **Key takeaways.** The search for what is absent, with an **anti-join** or a comparison by group, is not an accessory: it is the way to answer "*what is missing?*", the question the owner did not think of asking (the Social channel), and "*what should not be there?*" (the test orders).

### 2.2.9 The same result with three tools

A sales table of this importance is cross-checked with **another tool**, not with the same code run again. We write the table to a file, then compute the same summary (lines and revenue by channel and by month) with **DuckDB** (SQL) and with **R**, and compare with pandas.

```python
sales["month"] = sales["date"].dt.strftime("%Y-%m")
sales.to_csv(os.path.join(TMP2, "sales.csv"), index=False)
os.environ["TMP2"] = TMP2
q = f"select channel, strftime(date, '%Y-%m') as month, count(*) as lines, round(sum(amount), 2) as revenue from '{TMP2}/sales.csv' group by 1, 2 order by 1, 2"
sql = duckdb.sql(q).df()
pdm = sales.groupby(["channel", "month"]).agg(lines=("amount", "size"), revenue=("amount", "sum")).round(2).reset_index()
print("DuckDB = pandas:", bool((sql["lines"].values == pdm["lines"].values).all() and np.allclose(sql["revenue"].values, pdm["revenue"].values)))
```
<!--output-->
```text
DuckDB = pandas: True
```

And the same calculation in **R**, with `dplyr` (joins and groupings are written much as in pandas: Volume I, section 4.2); R writes its result to a file, which Python reads back to compare.

```r
library(dplyr, warn.conflicts = FALSE)
v <- read.csv(file.path(Sys.getenv("TMP2"), "sales.csv"))
r <- v |> group_by(channel, month) |> summarise(lines = n(), revenue = round(sum(amount), 2), .groups = "drop")
write.csv(r, file.path(Sys.getenv("TMP2"), "sales_r.csv"), row.names = FALSE)
print(as.data.frame(r |> group_by(channel) |> summarise(lines = sum(lines), revenue = round(sum(revenue), 0))))
```
<!--output-->
```text
  channel lines revenue
1    Shop 12678  564473
2 Website 13510  600164
```

```python
r = pd.read_csv(os.path.join(TMP2, "sales_r.csv"))
print("R = pandas:", bool((r["lines"].values == pdm["lines"].values).all() and np.allclose(r["revenue"].values, pdm["revenue"].values)))
```
<!--output-->
```text
R = pandas: True
```


Three tools, one and the same result. If DuckDB or R had given a gap, the first hypothesis would not have been "the tool is wrong" but "*I did not ask both for the same thing*": a different date filter, a join that duplicates, a rounding. It is this search for the **difference in the question** that makes a cross-check valuable.

> ✅ **Key takeaways.**
> - **Joining** adds columns, **stacking** adds rows; the **type** of join is a choice of analysis, and `indicator=True` is its diagnostic.
> - At each join, **four checks**: rows before and after, sum before and after, rows without a match, uniqueness of the key. `validate=` turns the assumption about cardinality into a **check**.
> - An **n–n** join multiplies the rows **without an error**: a name is never a key; add a criterion and **count** the ambiguities that remain.
> - A source that **drifts** (encoding, separator, decimal mark, unit) is read by **detecting** its format, not by guessing it; the **total row** of a file is a free control total.
> - **Delete nothing without proof**: keep, flag, and document the remaining uncertainty (here less than 1%).
> - A gap is acceptable only when it is **explained**; an **anti-join** looks for what is missing or extra (test orders, lost orders).
> - Two tools are better than one: DuckDB and R found the pandas numbers again.

> 📒 **Practice.** Workbook, chapter 2: applications 2.3 to 2.6, exercises 2.5 to 2.8.


## 2.3 Aggregating and restructuring

The sales table has more than twenty-six thousand lines, and the owner will read none of them. What she wants are numbers **at another level of detail**: by month, by channel, by category, by customer. **Aggregating** means going from a fine level to a coarser one by **summarizing**: summing, counting, averaging. It is the analyst's most frequent operation, and the one that hides the most traps, because **each level of detail has its own definition of "the number of…"**. This section teaches you to reason about the **grain** of a table, to aggregate without counting twice, to compute shares, ranks, and running totals, to organize tables into **facts and dimensions**, and to verify with a **control total** that nothing has moved.

### 2.3.1 The grain of a table and the change of grain

The **grain** of a table is what **one row** represents. In our sales table, a row is a **sales line** (an item, in an order). An order has several lines; a customer places several orders. Three levels, hence three grains:

| Grain | One row represents… | Examples of columns | Number of rows in 2025 (sources of the chapter) |
|---|---|---|---|
| **line** | an item sold | product, quantity, amount | 26,188 (register and website) |
| **order** | a basket | date, channel, total amount, number of items | 11,339 |
| **customer** | a person | number of orders, revenue, last date | 3,875 customers who bought (database) |

Going from a fine grain to a coarse one is **aggregation**; going the other way is impossible (you cannot recover the lines from the totals). So you must **keep the finest table** and build the others from it, never the reverse. And at each change of grain, the same words no longer stand for the same things: "number of orders" is a **count of distinct values** at the line grain, and a simple **count of rows** at the order grain.


An honest remark: the table `sales` (register and website) **does not contain the customer**. The register does not record who buys, and the website provides an email address that can be linked to the CRM, but not with certainty (section 2.5). For the "customer" level, we will therefore start again from the **database** of Volume I, which carries `customer_id` on each order. This is an example of the rule: **you can only aggregate by what the table contains**.

### 2.3.2 `groupby` and `agg`: counting without counting twice

The tool is `groupby` followed by `agg`, with **named aggregates**: the name of the result column, then the source column and the function, as in `revenue=("amount", "sum")`. Here, by channel and by month, are revenue, the number of lines, the number of **distinct orders**, the average order value, and the margin rate.

```python
by_month = sales.groupby(["channel", "month"]).agg(revenue=("amount", "sum"), lines=("amount", "size"),
                                                   orders=("order_id", "nunique"), margin=("margin_before_tax", "sum"))
by_month["average_order"] = by_month["revenue"] / by_month["orders"]
by_month["margin_rate"] = by_month["margin"] / (by_month["revenue"] / 1.20)
print(by_month.loc["Website"].tail(3).round(2).to_string())
```
<!--output-->
```text
          revenue  lines  orders    margin  average_order  margin_rate
month                                                                 
2025-10  54999.72   1214     514  17848.28         107.00         0.39
2025-11  62884.28   1552     693  19364.05          90.74         0.37
2025-12  87496.07   1995     882  28616.09          99.20         0.39
```


Three definitions not to confuse. The **number of lines** (`size`) counts sales lines: 1,995 in December for the website. The **number of orders** (`nunique` on `order_id`) counts baskets: 882. The **average order value** is **revenue divided by the number of orders** (\$87,496 / 882 = \$99.20), and **not** the average amount of a line, which would be about half as large. December's margin rate (39.2%) is, as in 2.1.2, a ratio of sums.

There is, however, a subtler trap than the choice of the function: some counts **do not add up**. An order belongs to **a single** month, so the number of distinct orders in a year is indeed the sum of the monthly numbers. A customer, though, can buy in several months. Let us compare, with the database, the sum of the distinct customers month by month and the number of distinct customers over the year.

```python
v25["month"] = v25["order_date"].dt.month
monthly = v25.groupby("month")["customer_id"].nunique()
print("sum of the distinct customers of each month:", int(monthly.sum()))
print("distinct customers of the year:", v25["customer_id"].nunique())
print("sum of the distinct orders by month:", int(v25.groupby("month")["order_id"].nunique().sum()), "| distinct orders of the year:", v25["order_id"].nunique())
```
<!--output-->
```text
sum of the distinct customers of each month: 10621
distinct customers of the year: 3875
sum of the distinct orders by month: 12946 | distinct orders of the year: 12946
```


The sum of the monthly customers (10,621) is **2.7 times** the real number of customers (3,875): customers who come back are counted as many times as there are different months in which they buy. **A distinct count is additive only if the groups do not overlap.** Rule of thumb: an "all months" total of a number of customers is recomputed **from the data**; it is **never** deduced from a column of monthly totals.

> ⚠️ **Pitfall: adding up averages, rates, distinct counts.** **Sums** add up; **averages**, **ratios**, and **distinct counts** do not. To rebuild a higher level from a lower one, keep the **components** (sum and count, numerator and denominator) and compute the ratio again.

### 2.3.3 `transform`: an aggregate without losing the rows

`agg` **reduces**: one row per group. `transform` computes the same aggregate, but **copies it onto each row** of the group: the number of rows does not change. It is the tool for everything that compares a row with its group: a **share of the total**, a **gap from the mean**, a **rank**.

```python
n_before = len(sales)
sales["month_revenue"] = sales.groupby("month")["amount"].transform("sum")
sales["share_of_month"] = sales["amount"] / sales["month_revenue"]
sales["rank_in_category"] = sales.groupby("category")["amount"].rank(method="dense", ascending=False)
t = sales.groupby(["month", "channel"])["share_of_month"].sum().unstack()
print(t.tail(3).round(3).to_string())
print("rows before / after transform:", n_before, len(sales))
```
<!--output-->
```text
channel   Shop  Website
month                  
2025-10  0.483    0.517
2025-11  0.492    0.508
2025-12  0.457    0.543
rows before / after transform: 26188 26188
```


Each line now carries the share it represents in its month; by summing these shares by channel, we find each channel's share: in December, the Shop accounts for 45.7% and the Website for 54.3% of the revenue of the two sources (the shares add up to 1, which is **a check**). The last line displayed shows, before and after, that `transform` **keeps all the rows**, unlike `agg`.

The **rank** (`rank`) calls for a decision about presentation: `method="dense"` gives 1, 2, 2, 3 when there is a tie (no "hole"), whereas `method="min"` would give 1, 2, 2, 4. Choose according to the use, and **write it down**.

### 2.3.4 From the line grain to the order grain, then to the customer grain

Building the orders table, then the customers table, takes two successive aggregations. Each row of the customers table **summarizes** what the customer did: how many orders, how much revenue, when they last bought (the **recency**), and in which channel they buy most often (counted here in sales lines; in case of a tie, the first channel in alphabetical order).

```python
end = pd.Timestamp("2025-12-31")
customers_2025 = v25.groupby("customer_id").agg(order_count=("order_id", "nunique"), revenue=("amount", "sum"),
                                                first=("order_date", "min"), last=("order_date", "max"))
customers_2025["recency_days"] = (end - customers_2025["last"]).dt.days
customers_2025["main_channel"] = v25.groupby("customer_id")["channel"].agg(lambda s: s.mode().iloc[0])
print(customers_2025.describe().loc[["mean", "50%", "max"], ["order_count", "revenue", "recency_days"]].round(1).to_string())
```
<!--output-->
```text
      order_count  revenue  recency_days
mean          3.3    341.9          91.5
50%           2.0    233.2          53.0
max          25.0   3382.3         364.0
```


The mean number of orders (3.3) is higher than the median (2): a few very active customers (up to 25 orders) pull the mean up, and 32% of the customers bought **only once** in 2025. The median spending is \$233, and the median time since the last order is 53 days: all things that customer **segmentation** (Volume III of this series) will know how to use.

Each change of grain is **checked**. The three tables must carry the **same revenue** and the **same number of orders**.

```python
v25_orders = v25.groupby("order_id", as_index=False).agg(revenue=("amount", "sum"), customer_id=("customer_id", "first"))
print("revenue of the lines:", round(v25["amount"].sum(), 2), "| of the orders:", round(v25_orders["revenue"].sum(), 2), "| of the customers:", round(customers_2025["revenue"].sum(), 2))
print("orders:", v25["order_id"].nunique(), "=", len(v25_orders), "=", int(customers_2025["order_count"].sum()))
```
<!--output-->
```text
revenue of the lines: 1324763.72 | of the orders: 1324763.72 | of the customers: 1324763.72
orders: 12946 = 12946 = 12946
```

One last point: the customers table contains only **those who bought in 2025**. If you want to talk about **all** the customers (for example, "what share is inactive?"), you have to start from the full customers table and make a **left** join: customers with no purchase will have blanks, which you must **replace with zero for the counters** (number of orders, revenue), but **not** for the recency (a customer who has never bought does not have a recency of zero days). This joins the trap of 2.1.7: the meaning of a blank depends on the column.

### 2.3.5 Fact table and dimensions

One way of organizing tables, very common in analytics, avoids copying everything everywhere: the **star schema**. In the center, a **fact table**: what happens and is measured (a sales line, with its amounts and quantities). Around it, the **dimensions**: the "axes" along which you look at the facts (the product, the date, the channel, the customer). Each fact carries, for each dimension, a **key** that points to one row of the dimension.


![Star schema: a fact table (the sales lines) surrounded by dimensions (date, product, channel, customer), linked by keys.](figures/ch02-star.png)

Why organize tables this way? Because it **separates what changes often** (the sales, added every day) from **what changes rarely** (the product list, the calendar), and because it settles the question of the grain: the fact table has **one** grain, and the dimensions have **their own**. A join between facts and a dimension is **n–1** by construction: the key of the dimension is unique, so the number of fact rows does not change, and you can **verify** it. Here is the date dimension of 2025, a calendar with one row per day, joined to the fact table.

```python
dim_date = pd.DataFrame({"date": pd.date_range("2025-01-01", "2025-12-31")})
dim_date["quarter"] = dim_date["date"].dt.quarter
dim_date["iso_week"] = dim_date["date"].dt.isocalendar().week
dim_date["weekend"] = dim_date["date"].dt.dayofweek >= 5
f = sales.merge(dim_date, on="date", how="left", validate="m:1")
print("rows before / after:", len(sales), len(f), "| dates without a match:", int(f["quarter"].isna().sum()))
print(f.groupby("quarter")["amount"].sum().round(0).to_dict())
```
<!--output-->
```text
rows before / after: 26188 26188 | dates without a match: 0
{1: 225285.0, 2: 273107.0, 3: 274942.0, 4: 391302.0}
```


The join keeps the 26,188 lines, with no orphan date: the quarter is added to each line in a single step (the fourth quarter brings in \$391,302 against \$225,285 for the first). The **calendar** offers something else: it lists **all** the days, including those when nothing was sold. Here both the Shop and the Website have sales on 365 days out of 365: no empty day. But in a series where a day was missing, it is **the date dimension that would show it**, whereas a `groupby` on the fact table would simply produce **no row** for that day (and a line chart would join the points around it without saying anything).

> 💡 **Intuition.** A fact table answers "*how much?*", a dimension answers "*by what?*". When a question contains "by…" (by month, by category, by channel), it names a dimension.

### 2.3.6 Running totals, moving averages, and comparisons over time

A daily series is noisy (Saturdays are strong, Sundays weak); two tools smooth it or **accumulate** it. The **running total** (`cumsum`) gives the revenue since the start of the year, useful for comparing with a target. The **moving average** (`rolling`) replaces each day with the mean of the last seven days: a window of **seven** days contains exactly one of each day of the week, which removes the weekly effect.

```python
daily = sales.groupby(["channel", "date"])["amount"].sum().unstack("channel").fillna(0)
daily["total"] = daily.sum(axis=1)
daily["running"] = daily["total"].cumsum()
daily["avg7"] = daily["total"].rolling(7, min_periods=7).mean()
print(daily[["total", "running", "avg7"]].iloc[[0, 6, 7, -1]].round(0).to_string())
```
<!--output-->
```text
channel      total    running    avg7
date                                 
2025-01-01  2086.0     2086.0     NaN
2025-01-07  1969.0    17511.0  2502.0
2025-01-08  2552.0    20063.0  2568.0
2025-12-31  2838.0  1164637.0  4778.0
```


Cumulative revenue reaches \$1,164,637 on December 31 (exactly the sum of the table: a running total **ends with the total**, another check). The moving average begins only on the seventh day: the first six values are **empty**, because `min_periods=7` refuses to compute on an incomplete window; a blank is better than a misleading value. It stands at \$3,208 per day in mid-June and \$4,860 in mid-December. The same running total is written in SQL with a **window function** (`sum(...) over (order by date)`, Volume I, section 3.3.5); computed with DuckDB on the file written in 2.2.9, it gives the same series.


![On the left, cumulative revenue for 2025 (register and website); on the right, daily revenue and its seven-day moving average, which removes the day-of-the-week effect.](figures/ch02-running-total.png)

### 2.3.7 The control total: nothing has moved

To aggregate is to summarize, and therefore to **lose** detail; but you must lose **neither money nor rows**. A set of **invariant checks** verifies that the quantities that should be conserved are conserved: revenue is the same at every level (line, month, channel, order), no amount is empty, no line is without a date. We make a small function of it, to **run again at each change** in the pipeline.

```python
def checks(table):
    total = table["amount"].sum()
    return {"revenue by channel = total revenue": np.isclose(table.groupby("channel")["amount"].sum().sum(), total),
            "revenue by month = total revenue": np.isclose(table.groupby("month")["amount"].sum().sum(), total),
            "revenue by order = total revenue": np.isclose(table.groupby(["channel", "order_id"])["amount"].sum().sum(), total),
            "no empty amount": table["amount"].notna().all(),
            "no order without a date": table["date"].notna().all()}
print(pd.Series(checks(sales)).to_string())
```
<!--output-->
```text
revenue by channel = total revenue    True
revenue by month = total revenue      True
revenue by order = total revenue      True
no empty amount                       True
no order without a date               True
```

All the checks pass. Their value shows when something **breaks**. Let us deliberately repeat the mistake of 2.2.5: join the sales to the products **on the name alone**, then run the checks again on the resulting table.

```python
faulty = sales.merge(prod[["product_name", "purchase_cost"]], on="product_name", suffixes=("", "_cat"))
print("lines:", len(sales), "->", len(faulty), "| revenue:", round(sales["amount"].sum()), "->", round(faulty["amount"].sum()))
print("check 'revenue by channel = total revenue' on the faulty table:", bool(checks(faulty)["revenue by channel = total revenue"]))
```
<!--output-->
```text
lines: 26188 -> 52376 | revenue: 1164637 -> 2329273
check 'revenue by channel = total revenue' on the faulty table: True
```


The **internal consistency** checks (line, month, channel) pass even on the faulty table: they compare the table **with itself**, and a join that duplicates rows also duplicates its totals. What the mistake changes is the **comparison with the outside**: revenue is multiplied by 2.0 (\$2,329,273 instead of \$1,164,637), which a comparison with the database or with the total of the register files would reveal. **So you need both**: internal checks (the invariants between levels of detail) and **external** checks (a total that comes from elsewhere). This is what chapter 3 makes systematic.

> ✅ **Key takeaways.**
> - The **grain** says what a row represents; **keep the finest table** and derive the others from it, never the reverse.
> - A **ratio for a group** is computed again from the **sums**; a **distinct count** is additive only if the groups do not overlap (customers by month).
> - `agg` reduces, **`transform`** keeps the rows: shares, gaps from the mean, ranks.
> - A join between facts and a dimension is **n–1** by construction: the number of fact rows must not change; a calendar reveals the **missing days**.
> - A running total ends with the **total**; a moving average has blanks at the start (`min_periods`).
> - Check with **internal invariants** (the same totals at each level) **and** with an **external** comparison: the former do not see a join that duplicates everything.

> 📒 **Practice.** Workbook, chapter 2: application 2.7, exercises 2.9 and 2.10.


## 2.4 ➕ Going further: restructuring, pivot and unpivot

> 🧭 **Supplementary section.** It deals with an operation you meet as soon as a "homemade" spreadsheet enters the analysis: going from a **wide** table (one month per column) to a **long** table (one month per row) and back. The owner keeps the shop's stock in a spreadsheet of this kind; it is our test ground. Nothing that follows is needed for the rest of the volume.

The same information can be written in two ways. The **wide format** places each value of a variable in a different column (one column per month): it is the one we like to read, because the eye compares the columns, and the one that spreadsheets produce. The **long format** has **one row per observation** and one column per variable (a `month` column, a `stock` column): it is the one that analysis, charting, and joining tools want (Volume I, section 5.1.4 on "tidy tables"). Going from one to the other is a **change of grain**, with the same contents.


![The same contents in wide format (one column per month) and in long format (one row per product and month); `melt` goes from the first to the second, `pivot` does the reverse.](figures/ch02-wide-long.png)

### 2.4.1 Three functions to know

- **`melt`** (in R: `pivot_longer`) **unpivots**: it keeps a few identifier columns and turns **all the other columns** into two columns, called `variable` and `value` by default. It **computes** nothing.
- **`pivot`** (in R: `pivot_wider`) does the reverse, but **cannot aggregate**: if two rows have the same combination of identifiers, it stops.
- **`pivot_table`** pivots **and** aggregates (`aggfunc`): it is the equivalent of a spreadsheet pivot table, with optional totals (`margins=True`).

Let us go back to the sales table. A `pivot_table` gives revenue by channel (in rows) and by month (in columns), with the totals.

```python
wide = sales.pivot_table(index="channel", columns="month", values="amount", aggfunc="sum", margins=True, margins_name="Total").round(0)
print(wide.iloc[:, [0, 1, -2, -1]].to_string())
```
<!--output-->
```text
month    2025-01  2025-02   2025-12      Total
channel                                       
Shop     39234.0  33079.0   73688.0   564473.0
Website  40221.0  32746.0   87496.0   600164.0
Total    79455.0  65825.0  161184.0  1164637.0
```

We turn it into long format with `melt` (after removing the total row and column, which are **summaries**, not observations), then go back to wide format with `pivot`: if all goes well, we land on the starting table.

```python
body = wide.drop(columns="Total").drop(index="Total")
long = body.reset_index().melt(id_vars="channel", var_name="month", value_name="revenue")
back = long.pivot(index="channel", columns="month", values="revenue")
print(len(long), "rows in long format | round trip identical:", bool(back.equals(body)))
print(long.head(3).to_string(index=False))
```
<!--output-->
```text
24 rows in long format | round trip identical: True
channel   month  revenue
   Shop 2025-01  39234.0
Website 2025-01  40221.0
   Shop 2025-02  33079.0
```


Two channels and twelve months give 24 rows in long format: the **number of cells** is conserved, which is the basic check. The total of the wide table (\$1,164,637) is that of the sales table, and the move to long format changed nothing. Now let us see what happens when `pivot` meets two rows for the same cell.

```python
try:
    sales.pivot(index="channel", columns="month", values="amount")
except ValueError as e:
    print(e)
```
<!--output-->
```text
Index contains duplicate entries, cannot reshape
```

The message is clear: the sales table has hundreds of rows for each pair (channel, month), often more than a thousand; `pivot` does not know **which one to keep**, so it refuses. This is a **protection**: `pivot_table` accepts, but it is up to you to **say how to aggregate** (`aggfunc="sum"`; without this argument, it takes the mean, without warning you). In a spreadsheet, a pivot table does the same thing silently: it sums numbers by default, which is wrong if the column contains unit prices or averages.

> 💡 **Intuition.** `melt` and `pivot` **move** information without changing it (like turning a table a quarter turn); `pivot_table` **summarizes**. A round trip that does not land back on its feet betrays a duplicate key or a loss of rows.

### 2.4.2 The stock spreadsheet: read, clean, unpivot

The file `stock_spreadsheet.xlsx` looks like what you find in every company: typed by hand, readable for a human, **hostile to a machine**. Let us open it without assuming anything, reading the cells as they are with `openpyxl`, a library that reads Excel files cell by cell.

```python
import openpyxl
ws = openpyxl.load_workbook("data/stock_spreadsheet.xlsx")["Stock 2025"]
raw = pd.DataFrame(list(ws.iter_rows(min_row=5, values_only=True))).iloc[:, :14]
raw.columns = ["ref", "description"] + list(range(1, 13))
print(raw.iloc[[0, 1, 2, 21, 22]].iloc[:, :6].to_string(index=False))
```
<!--output-->
```text
     ref       description            1            2            3            4
COOKWARE               NaN         None         None         None         None
    P001   Saucepan nordic           49           41          28           26 
    P002     Skillet matte           11          out           10          out
     NaN Subtotal Cookware =SUM(C6:C25) =SUM(D6:D25) =SUM(E6:E25) =SUM(F6:F25)
     NaN               NaN         None         None         None         None
```

In a few rows, you can see the obstacles: a **category** row (`COOKWARE`, a merged cell: only the first cell carries the value), **product** rows, a **subtotal** row (whose cells contain **formulas**; since the file has never been recalculated, `openpyxl` gives the text of the formula and not its result), **empty** rows, and **values as text**. The product rows are recognized by a **safe** criterion: the reference follows the pattern `P` followed by three digits. The other rows (categories, subtotals, blanks) are not observations and are **set aside** (a subtotal read as data would count the stock twice). Now let us look at what the text cells contain.

```python
is_product = raw["ref"].astype(str).str.fullmatch(r"P\d{3}")
cells = raw.loc[is_product].iloc[:, 2:].stack()
texts = cells[cells.map(lambda v: isinstance(v, str))].str.strip().str.replace(r"^\d+$", "<number>", regex=True)
print(texts.value_counts().to_string())
```
<!--output-->
```text
<number>    131
out         120
ND           49
—            22
```


Among the 1,440 stock cells, there are four categories of **text**: **131** numbers written as text with a trailing space (`"28 "`); **120** mentions of "out" (out of stock); **49** "ND" (no data); **22** dashes "—". You need a **decision for each category**, and it is a business decision:

- a number written as text **is** a number: remove the space and convert;
- "out" means **zero** in stock: this is information (you can count the stockouts), not a missing value;
- "ND" and "—" mean **unknown**: put a **blank** (`NaN`), never zero. Zero would say "out of stock", which is false and would suggest stockouts that do not exist.

```python
def to_number(v):
    if isinstance(v, (int, float)):
        return v
    s = str(v).strip()
    if s == "out":
        return 0
    return int(s) if s.isdigit() else np.nan
stock_products = raw[is_product].copy()
month_cols = list(range(1, 13))
stock_products[month_cols] = stock_products[month_cols].apply(lambda col: col.map(to_number))
stock = stock_products.melt(id_vars=["ref", "description"], var_name="month", value_name="stock")
stock["product_id"] = stock["ref"].str[1:].astype(int)
print(len(stock), "rows | blanks:", int(stock["stock"].isna().sum()), "| stockouts:", int((stock["stock"] == 0).sum()))
```
<!--output-->
```text
1440 rows | blanks: 71 | stockouts: 120
```

One hundred twenty products and twelve months make **1,440 rows** in long format, as expected: the number of cells is conserved, none was lost. As with the register, we can now **judge the work** with the truth file, which is possible only here.

```python
truth_stock = pd.read_csv("data/truth_stock.csv")
m = stock.merge(truth_stock, on=["product_id", "month"], suffixes=("", "_true"), validate="1:1")
equal = (m["stock"] == m["stock_true"]) | (m["stock"].isna() & m["stock_true"].isna())
print("cells identical to the truth:", int(equal.sum()), "out of", len(m))
```
<!--output-->
```text
cells identical to the truth: 1440 out of 1440
```


All 1,440 cells match the truth, missing values included. This is no great feat: the reading rules were simple, and **each category of cell had been examined before converting**. The underlying check remains the same as for the register: **count** (1,440 cells before and after), **classify** what is unusual, **decide** category by category, and **document**.

> ⚠️ **Pitfall: `read_excel` that "guesses".** With `pandas.read_excel`, a column that contains numbers **and** mentions such as "out" would be read as text, or converted with surprises. Reading the **raw** cells, then deciding, takes longer but leaves nothing to chance.

### 2.4.3 Joining two tables of the same grain

The stock is monthly, by product. To find out **how many months of sales** a stock covers, it has to be compared with the sales, which are at the grain of the sales line. If we joined them as they are, each stock row would be associated with **all** the sales lines of the product and month: a 1–n join that would repeat the stock. The right method is to **first bring the sales to the grain of the stock** (product × month), then join two tables whose key is unique on both sides.

```python
q = sales.dropna(subset=["product_id"]).assign(month=lambda d: d["date"].dt.month, product_id=lambda d: d["product_id"].astype(int))
units = q.groupby(["product_id", "month"], as_index=False)["quantity"].sum().rename(columns={"quantity": "sold"})
cover = stock.dropna(subset=["stock"]).merge(units, on=["product_id", "month"], how="left", validate="1:1")
cover["sold"] = cover["sold"].fillna(0)
cover["stock_below_sales"] = cover["stock"] < cover["sold"]
print(len(cover), "product-month rows | stock < sales of the month:", int(cover["stock_below_sales"].sum()))
```
<!--output-->
```text
1369 product-month rows | stock < sales of the month: 392
```


Of 1,369 pairs (product, month) whose stock is known, **29%** (392) have a month-end stock **below** the sales of the month: that is less than one month of cover, a restocking signal to watch. Notice too that, among the 120 pairs that are out of stock, 100% have **sales during the month**: a stockout at the **end** of the month does not mean that nothing was sold before, and the two should not be confused.

> ⚠️ **What this calculation does not prove.** In our data, the stock and the sales were **simulated independently of each other**: the cover computed here shows the **mechanics** of the join (same grain, unique key, blanks handled), not a reality of the shop. In real data, you would expect a product that is out of stock to sell less the following month: you would **verify** it, not assume it.

Two precautions of method are needed: the register sales whose product is ambiguous (the pair of indistinguishable products in 2.2.5) were **left out** of this calculation, so the sales of these two products are **underestimated**; and the "unknown" stocks are **excluded** rather than treated as zero.

### 2.4.4 The same operation in other tools

In **DuckDB**, `UNPIVOT` does what `melt` does. Let us count the rows it gives, with its default behavior and then with the option `INCLUDE NULLS`.

```python
con2 = duckdb.connect(); con2.register("stock_wide", stock_products.rename(columns=str))
n_sql = {}
for option in ["", "include nulls"]:
    q = f"select count(*) from (from stock_wide unpivot {option} (stock for month in (columns(* exclude (ref, description)))))"
    n_sql[option or "default"] = con2.sql(q).fetchone()[0]
print("rows after UNPIVOT in SQL:", n_sql)
```
<!--output-->
```text
rows after UNPIVOT in SQL: {'default': 1369, 'include nulls': 1440}
```


By default, `UNPIVOT` **silently drops the empty cells**: 1,369 rows, that is, the 1,440 cells minus the 71 unknown stocks. With `INCLUDE NULLS`, you get the 1,440 rows of `melt`. The two tools do the same thing, but not by default: counting the rows is what shows it.

In **Power Query** (Excel), the same operation is called "Unpivot Other Columns"; you can read it in the M language of the advanced editor. What follows is **not run** here (Power Query is not available on the machine that produced this book); the expected result is that of `melt` on the raw cells: 1,440 rows, in which "out", "ND", and "—" remain to be converted. (Power Query also drops the empty cells when it unpivots, but this sheet has none in the product rows.) Check the names of the steps and functions in the documentation of your version.

```python
// Power Query (M language), not run
let
    Source   = Excel.Workbook(File.Contents("stock_spreadsheet.xlsx"), null, true),
    Sheet    = Source{[Item = "Stock 2025", Kind = "Sheet"]}[Data],
    Headers  = Table.PromoteHeaders(Table.Skip(Sheet, 3)),
    Products = Table.SelectRows(Headers, each [#"Ref."] <> null and
                   Text.StartsWith([#"Ref."], "P") and Text.Length([#"Ref."]) = 4),   // P and three digits
    Long     = Table.UnpivotOtherColumns(Products, {"Ref.", "Description"}, "Month", "Stock")
in
    Long
```

In R, it would be `pivot_longer()` with the arguments `cols = -c(ref, description)`, `names_to = "month"`, and `values_to = "stock"`, after `filter(grepl("^P[0-9]{3}$", ref))`.

> ✅ **Key takeaways.**
> - **Wide** for reading, **long** for computing, charting, and joining; `melt` and `pivot` move without changing, `pivot_table` **summarizes**.
> - A **round trip** wide → long → wide that does not land back on its feet betrays a duplicate or a loss; the **number of cells** is conserved (watch out for tools that drop the empty cells).
> - A "homemade" spreadsheet is read as **raw cells**: recognize the useful rows with a safe pattern, set aside titles and subtotals, **classify** the text values, and decide **category by category** (number, zero, unknown).
> - **"Unknown" is not zero**: a `NaN` says "we do not know", a zero says "out of stock".
> - Before joining, bring the two tables to the **same grain** (product × month), with a unique key on both sides.

> 📒 **Practice.** Workbook, chapter 2: application 2.8, exercises 2.11 and 2.12.


## 2.5 ➕ Going further: fuzzy matching and record linkage

> 🧭 **Supplementary section.** It deals with a problem that follows on from everything above: **linking two records that stand for the same thing without being written the same way**. The owner has a customer file (the CRM) in which **the same people appear several times**, and a supplier's catalog that names its products in its own way. Nothing that follows is needed for the rest of the volume; chapter 3 takes up the **reconciliation** of sources, with its thresholds and exception reports.

So far, we have joined tables with **exact** keys: a product number, an order reference. But much data has **no common key**. The CRM recorded the same customer three times, once in capitals, once with the first and last names swapped, once with a typo; the supplier writes "nordic Candle" where the shop writes "Candle nordic". This is called **record linkage**, or **deduplication** when the two files are one and the same. The method combines four ideas: **normalize**, **measure a similarity**, **limit the comparisons** (*blocking*), and **decide** with a threshold.

### 2.5.1 Why exact keys fail

The CRM contains 7,000 rows once its 140 test rows are removed, for 6,000 distinct customers: **one thousand rows are duplicates**. To **judge** the methods of this section, we need to know which rows stand for the same person. In real life, you label a **sample** by hand and evaluate on it; here, the truth file gives us **all** the pairs, which lets us measure exactly. A **true pair** is a couple of CRM rows that stand for the same customer.

```python
import itertools
crm = pd.read_csv("data/crm_customers.csv", dtype=str, keep_default_na=False)
n_total = len(crm)
crm = crm[crm["email"] != "test@example.com"].copy()
crm["crm_id"] = crm["crm_id"].astype(int)
truth_crm = pd.read_csv("data/truth_crm.csv")
groups = crm.merge(truth_crm[["crm_id", "customer_id"]], on="crm_id").groupby("customer_id")["crm_id"].apply(sorted)
true_pairs = {p for g in groups for p in itertools.combinations(g, 2)}
print(len(crm), "rows |", len(true_pairs), "pairs of rows that stand for the same customer")
```
<!--output-->
```text
7000 rows | 1050 pairs of rows that stand for the same customer
```


So there are 1,050 true pairs to find (a customer recorded three times makes three pairs). The next two functions are the measuring tool for the whole section: `pairs` builds all the pairs of rows that share a key value, and `judge` compares this set with the true pairs. It gives two measures: **precision** (among the pairs proposed, what share is true?) and **recall** (among the true pairs, what share was found?).

```python
def pairs(df, keys):
    out = set()
    for _, g in df.dropna(subset=keys).groupby(keys)["crm_id"]:
        ids = sorted(g)
        if 1 < len(ids) < 100:
            out.update(itertools.combinations(ids, 2))
    return out
def judge(found):
    ok = len(found & true_pairs)
    return {"pairs": len(found), "precision": round(ok / max(1, len(found)), 3), "recall": round(ok / len(true_pairs), 3)}
```

Let us try three **exact** keys, on the text as it is: the email address, the phone number, and the first and last names together.

```python
crm["email_raw"] = crm["email"].replace("", np.nan)
crm["name_raw"] = crm["first_name"] + "|" + crm["last_name"]
for key in ["email_raw", "phone", "name_raw"]:
    print(f"{key:10s}", judge(pairs(crm, [key])))
```
<!--output-->
```text
email_raw  {'pairs': 425, 'precision': 0.993, 'recall': 0.402}
phone      {'pairs': 211, 'precision': 1.0, 'recall': 0.201}
name_raw   {'pairs': 192, 'precision': 0.979, 'recall': 0.179}
```


Exact keys are **very precise** (almost all the pairs proposed are true: 99.3% for the email) but their **recall is poor**: 40% of the true pairs for the email, 20% for the phone, 18% for the name. Strict equality misses everything that is written **slightly** differently. This is the first lesson: an exact key gives few **false positives** and many **false negatives**.

### 2.5.2 Normalize first

The first improvement is the least glamorous and the most profitable: **bring each field to a canonical form** before comparing. For text, we already have `text_key` (2.1.6). We have to add a few features specific to this file: **mojibake** (a UTF-8 text read with the wrong encoding, `SorbertÃ©` instead of `Sorberté`), which the `ftfy` library repairs; **cities** written in six ways, one of them **in Arabic** (`المدينة أ` means "City A"); the **phone number**, which we reduce to its last nine digits (the prefixes and separators vary); and the **birth year**, extracted from a date written in four formats (and ignored if it is impossible).

```python
import ftfy
LETTERS = "أبتثجحخدذرزسشصضطظعغف"
def city_key(s):
    s = s.strip()
    if s.startswith("المدينة"):
        return "city " + chr(97 + LETTERS.index(s.split()[-1]))
    return re.sub(r"^cty", "city", text_key(s))
crm["email_norm"] = crm["email"].str.strip().str.lower().replace("", np.nan)
crm["phone_norm"] = crm["phone"].str.replace(r"\D", "", regex=True).str[-9:]
crm["full_name"] = (crm["first_name"] + " " + crm["last_name"]).map(lambda s: text_key(ftfy.fix_text(s)))
crm["sorted_name"] = crm["full_name"].str.split().map(lambda t: " ".join(sorted(t)))
crm["city_norm"] = crm["city"].map(city_key)
crm["birth_year"] = pd.to_numeric(crm["birth_date"].str.extract(r"(\d{4})")[0]).where(lambda a: a.between(1920, 2010))
print("distinct cities:", crm["city"].nunique(), "->", crm["city_norm"].nunique(), "| usable birth years:", int(crm["birth_year"].notna().sum()))
```
<!--output-->
```text
distinct cities: 119 -> 20 | usable birth years: 6960
```


The 119 spellings of cities come down to 20 cities, those of the file; 99.4% of the rows have a usable birth year. Let us see the effect on the exact keys.

```python
for key in ["email_norm", "phone_norm"]:
    print(f"{key:10s}", judge(pairs(crm, [key])))
```
<!--output-->
```text
email_norm {'pairs': 698, 'precision': 0.994, 'recall': 0.661}
phone_norm {'pairs': 1050, 'precision': 1.0, 'recall': 1.0}
```

The gain is spectacular for the phone: once reduced to nine digits, it finds **100%** of the true pairs with a precision of 100%, whereas the normalized email finds only 66% of them (it misses the rows whose email is absent or badly written). Here is a case where **normalization is enough** and fuzzy matching would be superfluous: it is the very first thing to try. Our phone number was made intact (it only went through changes of **form**); **in real life, a number changes, is missing, or is shared by a household**, and you do not rely on it alone.

To learn the general method, let us therefore place ourselves in a **frequent** situation: the phone number is **not available** (the file to be linked does not contain it, or data minimization forbids it: chapter 5). Only the name, the email, the city, and the birth year are left, and we need a **measure of similarity**. The phone number will serve as an **independent second opinion** to check the result (2.5.5).

### 2.5.3 Measuring a similarity

Two texts are **similar** if it takes few changes to go from one to the other. The basic measure is the **Levenshtein distance**: the minimum number of elementary operations (insert, delete, or replace **one letter**) needed to turn one word into the other. It is computed with a small table: the cell `(i, j)` contains the distance between the first `i` letters of the first word and the first `j` letters of the second, with the rule

$$d(i,j)=\min\big(d(i-1,j)+1,\;d(i,j-1)+1,\;d(i-1,j-1)+c\big),\qquad c=\begin{cases}0&\text{if the letters are equal}\\1&\text{otherwise.}\end{cases}$$

Let us take two spellings of an invented name, `tavel` and `tavle` (two letters swapped).

```text
   ∅  t  a  v  l  e
∅  0  1  2  3  4  5
t  1  0  1  2  3  4
a  2  1  0  1  2  3
v  3  2  1  0  1  2
e  4  3  2  1  1  1
l  5  4  3  2  1  2
```


The last cell gives the distance: 2. Swapping two letters costs **two** operations (two replacements), whereas a human sees **a single** typo: some variants of the distance (Damerau-Levenshtein) count a swap as one. The distance is turned into a **similarity** between 0 and 100 by relating it to the length: similarity = 100 × (1 − distance / maximum length).

Three other measures complete the toolbox, because none suits every case:

- the **Jaro-Winkler** similarity: designed for **typos in a name**; it rewards **letters in common at roughly the same place** and gives a **bonus to identical beginnings** (a typo in the middle of a name costs less than one at the start);
- the **`token_set_ratio`** of `rapidfuzz`: compares **sets of words**, **ignoring the order** and the extra words: suited to swapped names and to descriptions that add a word;
- the comparison of **initials**: "M. Dormar" probably stands for "Mirelo Dormar".

The simple `ratio` of `rapidfuzz`, a close relative of the Levenshtein similarity (it counts only insertions and deletions), serves as a reference.

```python
from rapidfuzz import fuzz
import jellyfish
cases = [("mirelo dormar", "mirelo dormra"), ("mirelo dormar", "dormar mirelo"), ("mirelo dormar", "m dormar"), ("mirelo dormar", "talina kelmar")]
tab = pd.DataFrame([(x, y, round(fuzz.ratio(x, y)), round(jellyfish.jaro_winkler_similarity(x, y) * 100), round(fuzz.token_set_ratio(x, y))) for x, y in cases],
                   columns=["text 1", "text 2", "ratio", "jaro-winkler", "token_set"])
print(tab.to_string(index=False))
```
<!--output-->
```text
       text 1        text 2  ratio  jaro-winkler  token_set
mirelo dormar mirelo dormra     92            98         92
mirelo dormar dormar mirelo     46            62        100
mirelo dormar      m dormar     76            77         86
mirelo dormar talina kelmar     46            55         38
```


The table shows why you choose the measure **according to the defect you expect**: a typo keeps a high similarity with every measure (92 for the simple ratio); the **swap** of first and last names gives a poor ratio (46) but a **perfect** `token_set_ratio` (100); the initial gives 86, a little less; two different people are at 38. For our data, where the defects are of these three kinds, we will take `token_set_ratio` on the **sorted** words of the name.

### 2.5.4 Limiting the comparisons: blocking

Comparing all the rows of the CRM two by two becomes impossible at a large scale: for 7,000 rows, there are **24,496,500 pairs**. Even at a thousand comparisons per second, it would take almost seven hours. **Blocking** means comparing only **plausible** pairs: those that share a **coarse** and **reliable** value (a blocking key). Here, the **normalized city** and the **birth year**: two rows that stand for the same person almost always have these two values in common.

```python
block = pairs(crm, ["city_norm", "birth_year"])
n_pairs = len(crm) * (len(crm) - 1) // 2
print("pairs to compare:", len(block), "out of", n_pairs, "| share kept:", round(len(block) / n_pairs * 100, 2), "%")
print("blocking:", judge(block))
```
<!--output-->
```text
pairs to compare: 42538 out of 24496500 | share kept: 0.17 %
blocking: {'pairs': 42538, 'precision': 0.024, 'recall': 0.984}
```


Blocking divides the number of comparisons by **576**: from 24,496,500 to 42,538 pairs (0.17% of the total). There is a price: the **recall** of the blocking, 98.4%, is an **upper limit** for everything that follows; a true pair that does not share **both** the city and the birth year is never compared (for example if the year is missing or impossible). The choice of the key is a trade-off between speed and recall; you **measure** it, you do not guess it. In practice, people often make **several passes** with different blocking keys (city and year; then email; then the first letters of the name) and take all the pairs found together.

### 2.5.5 One score, three zones

For each pair in the block, we compute a **score** that combines the available clues: the similarity of the names (weighted 60%) and that of the local part of the email, before the `@` (40%), when both emails are present. If one of the two is missing, we can rely only on the name, and we **penalize** the score slightly (90% of the name similarity): fewer clues, less certainty. These weights are **choices**, which could be tuned on a labeled sample.

```python
rec = crm.set_index("crm_id")[["sorted_name", "email_norm"]].to_dict("index")
def local(m): return m.split("@")[0] if isinstance(m, str) else None
def score_pair(a, b):
    name = fuzz.token_set_ratio(rec[a]["sorted_name"], rec[b]["sorted_name"])
    lx, ly = local(rec[a]["email_norm"]), local(rec[b]["email_norm"])
    if lx is None or ly is None:
        return name, np.nan, 0.9 * name
    email = fuzz.ratio(lx, ly)
    return name, email, 0.6 * name + 0.4 * email
S = pd.DataFrame([(a, b, *score_pair(a, b)) for a, b in sorted(block)], columns=["a", "b", "name", "email", "score"])
S["is_true"] = [(a, b) in true_pairs for a, b in zip(S["a"], S["b"])]
print(S.groupby("is_true")["score"].describe()[["count", "mean", "min", "50%", "max"]].round(1).to_string())
```
<!--output-->
```text
           count  mean   min   50%    max
is_true                                  
False    41505.0  36.5   6.9  35.7   92.9
True      1033.0  95.3  60.0  97.9  100.0
```


The two populations are **well separated**: the true pairs have a median score of 98 and a mean of 95; the false pairs (two different people from the same city, born the same year) have a mean of 36. Yet they **overlap** in an intermediate zone: the worst false pair reaches 93, the weakest true pair 60. It is this overlap that calls for a decision with **three zones** rather than two: **accept** automatically above a high threshold, **reject** below a low threshold, and send the **gray zone** to a **manual review**.


![On the left, distribution of the score of the pairs compared after blocking (logarithmic scale): the false pairs number in the tens of thousands, with low scores; the true pairs form a small group with high scores. On the right, precision and recall as a function of the threshold. The vertical lines mark the thresholds 70 and 85.](figures/ch02-matching-scores.png)

Let us choose two thresholds: **85** for automatic acceptance and **70** for the lower limit of the manual review. We count what each zone produces, and judge against the true pairs.

```python
auto = S[S["score"] >= 85]
gray = S[(S["score"] >= 70) & (S["score"] < 85)]
print("accepted :", len(auto), "| precision:", round(auto["is_true"].mean(), 3), "| overall recall:", round(auto["is_true"].sum() / len(true_pairs), 3))
print("to review:", len(gray), "| share of true pairs:", round(gray["is_true"].mean(), 3))
print("recall if the manual review decides correctly:", round((auto["is_true"].sum() + gray["is_true"].sum()) / len(true_pairs), 3))
```
<!--output-->
```text
accepted : 975 | precision: 0.998 | overall recall: 0.927
to review: 136 | share of true pairs: 0.397
recall if the manual review decides correctly: 0.978
```


The **automatic** zone proposes only 975 pairs, of which **99.8%** are true (only 2 are false): they can be merged without rereading. It finds 93% of the true pairs. The **gray zone** has 136 pairs, of which 54 are true and 82 false: at the limit of human judgment, and that is precisely why they are **submitted to a human** rather than to a threshold. If the manual review decides correctly, recall rises to 98%: of the 23 pairs still missing, 17 were never compared (the blocking set them aside) and 6 have a score below 70.

In real life, you do not have the true pairs. But you can **audit** with an **independent second clue**, here the phone number that we kept aside: among the pairs with a high score (80 and up, a threshold taken in the middle of the gray zone), how many also share the same number?

```python
phone = crm.set_index("crm_id")["phone_norm"]
S["same_phone"] = [phone[a] == phone[b] for a, b in zip(S["a"], S["b"])]
print(pd.crosstab(S["score"] >= 80, S["same_phone"], rownames=["score ≥ 80"], colnames=["same phone"]).to_string())
```
<!--output-->
```text
same phone  False  True 
score ≥ 80              
False       41496     39
True            9    994
```


Among the pairs with a score of at least 80, **994 out of 1,003** share the same number (99.1%), while only 39 pairs with a **lower** score share it too. The two opinions almost always **agree**, which strengthens confidence without ever proving anything: this is a **cross-check with an independent clue**.

> 💡 **Intuition.** A matching score is **not a probability**: 85 does not mean "an 85% chance of being the same customer". It is a **ranking** of the pairs, from the most likely to the least likely. The **threshold** turns this ranking into a decision, and it is **the decision, not the score, that you have to measure** (precision, recall, review workload).

### 2.5.6 The cost of errors decides the threshold

A threshold is neither good nor bad: it depends on **what each error costs**. Two errors are possible: merging two **different** people (a **false positive**: two purchase histories are mixed, someone is written to under another person's name) and **missing** a duplicate (a **false negative**: the same person is counted twice and receives two letters). They are not equally serious, and how serious depends on the use. Let us compute the **total cost** under three cost assumptions, sweeping the threshold (the calculation, a simple weighted sum of false positives and false negatives, is done again in exercise 2.14 of the workbook).

```text
equal costs                         optimal threshold: 75 (cost 55)
wrong merge 10 times worse          optimal threshold: 85 (cost 97)
missed duplicate 10 times worse     optimal threshold: 75 (cost 262)
```


With equal costs, the optimal threshold is **75**; when a **wrong merge is ten times worse** than a missed duplicate (for example because the merge deletes the history), it rises to **85**: you accept less and leave more duplicates; when it is a **missed duplicate that is ten times worse** (an expensive letter sent twice), it is **75** (on a grid of thresholds in steps of five: a finer sweep would shift these optima a little). The practical conclusion: **you do not choose a threshold "in itself"**, you choose it **with the person who bears the consequences**, and you **write down** why.

One last rule, the most important: **never overwrite the original data**. You do not merge by deleting rows: you build a **lookup table** (`crm_id` → `unique_customer_id`) with the score and the decision, which you can reread, correct, and **undo**. A wrong merge without a trace cannot be repaired; a traced merge is undone in one line.

### 2.5.7 Matching the supplier's catalog

The same reasoning applies to the supplier's catalog: link each of its rows to the corresponding product of the shop. Here the most reliable information is not in the text: it is the **purchase price** (to within a few percent). For each row of the catalog, we look, **within the same product family**, for the product whose name is the most similar and whose purchase cost is close, by combining the two clues: from the name similarity we subtract a **penalty proportional to the price gap**. The code (a loop over the rows of the catalog, one name similarity per candidate, one price gap per candidate) is stored in `build/tools_ch02.py` and done again step by step in the workbook (application 2.10); only its result interests us here.

```text
catalog rows: 118 | accepted: 108 | rejected: 10
```

We accept a match if the name similarity is **at least 70** **and** if the price gap does not exceed **3.5%** (the catalog was made with a gap of ±3% on the purchase cost: the threshold was chosen **with** this information, the way you would agree on a tolerance with the supplier). Let us judge the result with the truth.

```python
tp = pd.read_csv("data/truth_products.csv").rename(columns={"product_id": "true_id"})
J = R.merge(tp, on="supplier_code", validate="1:1")
real_products = J[J["true_id"] != -1]
print("catalog products that exist at the shop:", len(real_products), "| new items:", int((J["true_id"] == -1).sum()))
print("new items correctly rejected:", int((~J.loc[J["true_id"] == -1, "accepted"]).sum()))
print("correct matches with name and price:", int((real_products["product_id"] == real_products["true_id"]).sum()), "| with the name alone:", int((real_products["id_name_only"] == real_products["true_id"]).sum()))
```
<!--output-->
```text
catalog products that exist at the shop: 108 | new items: 10
new items correctly rejected: 10
correct matches with name and price: 107 | with the name alone: 58
```


The 108 rows accepted are exactly the 108 products that exist at the shop; the supplier's 10 **new items** (which have no equivalent) are all **rejected** (10 out of 10). The price made the difference: with the **name alone**, only 58 matches out of 108 (54%) are correct, because each name is carried by two products; with the **name and the price**, 107 out of 108 (99%). The only failure (1 row) is product 62 matched instead of product 72: **the two products are indistinguishable** (same name, same purchase cost), as we saw in 2.2.5. No method, human or automatic, could decide without one more piece of information (an item number, a date of entry in the catalog). **Knowing that you cannot decide is a result.**

> ✅ **Key takeaways.**
> - An **exact** key has good precision and poor recall; **normalizing** (case, accents, spaces, mojibake, digits only) is the first gain, and often enough.
> - A **similarity** is measured by a distance (Levenshtein), a similarity (Jaro-Winkler), or a comparison of **sets of words** (`token_set_ratio`): choose according to the **expected defect** (typo, swap, initial).
> - **Blocking** reduces the comparisons by several orders of magnitude; its recall caps that of everything else.
> - Decide with **three zones**: accept, **manual review**, reject; the threshold is chosen according to the **cost of the two errors**, with the people who bear the consequences.
> - A score is not a probability; measure the **decision** (precision, recall) and **audit** with an independent clue.
> - **Do not delete**: keep a traced lookup table. And when two objects are **indistinguishable**, write it down.

> 📒 **Practice.** Workbook, chapter 2: applications 2.9 and 2.10, exercises 2.13 and 2.14.


## Chapter 2 summary

You can now:

- **create derived variables** while knowing the decisions they hide: a **margin** (before tax, after the discount, ratio of sums), **parts of dates** (keeping the ISO year with the ISO week), **classes** (`cut`, `qcut`, written boundaries), **indicators** and **time gaps** between rows (sort, group, shift), normalized **text keys**; and **document** them with a card;
- spot the three traps of derived variables: **division by zero**, the **`NaN` that spreads** (`sum` ignores, `+` propagates), and **data leakage** (a calculation that uses the future);
- **join** tables by choosing the **type** of join, declaring the **cardinality** (`validate=`), applying the **four checks** (rows, sum, rows without a match, uniqueness of the key), and recognizing the **n–n** join that multiplies the rows (a name is never a key);
- **stack** twelve files whose **format drifts** (encoding, separator, decimal mark, column names, date), by **detecting** the format of each one and using the **total row** as a control total;
- read an **export** as a document: statuses and currencies written in several ways, a **change of unit** (cents) spotted by its order of magnitude and confirmed by another source, **test** orders, **duplicates**, and **cancellations** removed while counting;
- **harmonize** two sources into a **sales table** with a common schema, **check it** against an independent reference, and **explain every gap**; **look for what is missing** with anti-joins and comparisons (an entire channel absent from the sources);
- **aggregate** by reasoning about the **grain**: named aggregates, `transform` for shares, **non-additive** distinct counts, running totals and moving averages, the **star** schema (facts and dimensions), and **check with** internal **invariants** **and** with an external comparison;
- (optionally) **go from wide to long format** (`melt`, `pivot`, `pivot_table`), read a **spreadsheet typed by hand** and decide by category of cell (number, zero, unknown), join two tables **of the same grain**;
- (optionally) **link records without a common key**: normalize, measure a similarity, **block**, score, decide with **three zones** according to the **cost of errors**, audit with an independent clue, and never overwrite the original data.

The chapter put numbers on ideas that are often remembered as mere advice:

| What we saw | What we measured |
|---|---|
| Register files read without rebuilding | \$13,077 less than the total displayed at the foot of the files |
| After rebuilding the empty amounts | \$3,499 more (0.62%): mainly the duplicated lines |
| Join on the name alone | from 12,678 to 25,356 lines, revenue doubled |
| Amounts of the website | median of \$87 in August, \$8,426 in October: change of unit |
| Channel absent from both sources | 11% of the year's revenue |
| Customers counted month by month, then summed | 2.7 times the real number of customers |
| Exact keys on the CRM, raw email | 40% of the duplicate pairs found; normalized phone: 100% |
| Blocking (city, birth year) | 576 times fewer comparisons, with 98% of the true pairs kept |
| Catalog: name alone against name and price | 54% against 99% correct matches |

Three lessons go beyond this chapter. **First, no error is displayed**: a join that doubles the rows, a misread decimal, a unit that changes, a non-additive count all give plausible numbers; only the comparison **before and after**, the **control total**, and the **external reference** reveal them. **Next, delete nothing without proof**: keep, flag, and document the remaining uncertainty, because two identical lines can be legitimate and two identical names can stand for two things. **Finally, each correction is a business decision** (what to do with an empty amount, an "ND", a doubtful merge): write it down, measure it, and have it approved by the person who bears the consequences.

> 🧭 **In practice: the checklist for preparing data.**
> 1. Count the rows **before and after** each operation (join, stack, filter) and explain the gap.
> 2. Compare a **total** with an **independent** source (total row, database, another tool).
> 3. Declare the **cardinality** of each join (`validate=`) and verify the **uniqueness** of the keys.
> 4. **Detect** the format of each source (encoding, separator, decimal mark, unit) rather than guessing it.
> 5. Never treat "unknown" as "zero"; flag the rebuilt values.
> 6. Keep the **finest** table and derive the aggregates from it; state the **grain** of each table.
> 7. **Document** each variable created and each decision (chapter 4).

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 to 2.10 (derived variables, time gaps and data leakage, checking a join, reading the register, cleaning the website export, sales table, aggregation and checks, stock, deduplicating the CRM, supplier's catalog) and exercises 2.1 to 2.14.

Chapter 3 turns these checks into a method: the **dimensions of quality** (accuracy, completeness, consistency, timeliness), the **validation checks** that you write once and for all, and the **reconciliation** of sources, with its tolerance thresholds and exception reports.

