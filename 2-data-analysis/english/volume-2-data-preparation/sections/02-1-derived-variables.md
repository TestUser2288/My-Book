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

```python hide
l1 = x.iloc[0]
NUM("l1_amount", l1["amount"]); NUM("l1_revenue_before_tax", l1["revenue_before_tax"]); NUM("l1_cost", l1["quantity"] * l1["purchase_cost"])
NUM("l1_margin", l1["margin_before_tax"]); NUM("l1_rate", l1["margin_rate"] * 100)
NUM("n_rows_x", len(x)); NUM("n_rows_lines", len(lines))
```
<!--output-->
```text
NUM l1_amount 33.9
NUM l1_revenue_before_tax 28.25
NUM l1_cost 15.21
NUM l1_margin 13.04
NUM l1_rate 46.159292035398224
NUM n_rows_x 83905
NUM n_rows_lines 83905
```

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

```python hide
dec = by_cat.loc["Décor"]
NUM("dec_rate", dec["margin_rate"] * 100); NUM("dec_mean_rate", dec["mean_of_line_rates"] * 100)
NUM("rate_bath", by_cat.loc["Bath", "margin_rate"] * 100); NUM("rate_decor", dec["margin_rate"] * 100)
NUM("overall_rate", x["margin_before_tax"].sum() / x["revenue_before_tax"].sum() * 100)
```
<!--output-->
```text
NUM dec_rate 38.74331794947765
NUM dec_mean_rate 37.386376710636924
NUM rate_bath 34.00188570918578
NUM rate_decor 38.74331794947765
NUM overall_rate 36.850515672295394
```

Two columns look alike but do not say the same thing. The **margin rate** of a group is the ratio of the **sums** (total margin divided by total revenue before tax); the **mean of the rates** of the lines gives a \$5 line the same weight as a \$150 line. For décor, the first is 38.7% and the second 37.4%. **A ratio for a group is always computed from the sums**, never by averaging ratios; it is the same rule as for the average order value in Volume I. Over all sales, the gross margin rate is 36.9%, with differences from one category to another: from 34.0% for bath products to 38.7% for décor.

> ⚠️ **Pitfall: the discount eats into the margin.** A 20% discount does not cost 20% **of the margin** but 20% **of the price**, which is a much larger share of the margin. In our data, the margin rate falls from 38.2% for lines with no discount to 22.7% for those with a 20% discount. A `margin` variable computed **before** the discount would have hidden this erosion.

```python hide
t = x.groupby("discount_pct")["margin_before_tax"].sum() / x.groupby("discount_pct")["revenue_before_tax"].sum()
NUM("rate_0", t.loc[0] * 100); NUM("rate_20", t.loc[20] * 100)
```
<!--output-->
```text
NUM rate_0 38.17077439043137
NUM rate_20 22.657098415138275
```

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

```python hide
j = pd.Timestamp("2025-12-29").isocalendar()
NUM("iso_year", j.year); NUM("iso_week", j.week)
NUM("n_orders_iso_year_diff", (d.isocalendar().year != d.year).sum()); NUM("n_orders", len(orders))
```
<!--output-->
```text
NUM iso_year 2026
NUM iso_week 1
NUM n_orders_iso_year_diff 254
NUM n_orders 36395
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

```python hide
NUM("revenue_saturday", revenue_by_day.loc[6] / 1000); NUM("revenue_sunday", revenue_by_day.loc[7] / 1000); NUM("revenue_tuesday", revenue_by_day.loc[2] / 1000)
NUM("ratio_sat_sun", revenue_by_day.loc[6] / revenue_by_day.loc[7])
```
<!--output-->
```text
NUM revenue_saturday 722.969
NUM revenue_sunday 344.146
NUM revenue_tuesday 461.784
NUM ratio_sat_sun 2.100762467092455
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

```python hide
NUM("decile_size", len(baskets) / 10)
vc = baskets["class"].value_counts().sort_index()
NUM("n_under_50", vc.iloc[0]); NUM("n_200_up", vc.iloc[3]); NUM("share_200_up", vc.iloc[3] / len(baskets) * 100)
NUM("bound_d1", baskets["order_value"].quantile(0.1)); NUM("bound_d5", baskets["order_value"].quantile(0.5))
```
<!--output-->
```text
NUM decile_size 3639.5
NUM n_under_50 10874
NUM n_200_up 3815
NUM share_200_up 10.48220909465586
NUM bound_d1 21.53
NUM bound_d5 79.8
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

```python hide
NUM("n_customers_ord", baskets["customer_id"].nunique()); NUM("n_gap_nan", baskets["gap_days"].isna().sum())
NUM("median_gap", baskets["gap_days"].median()); NUM("share_dormant", baskets["dormant_180"].mean() * 100)
NUM("share_dormant_excl_first", (baskets["gap_days"] > 180).sum() / baskets["gap_days"].notna().sum() * 100)
NUM("d2_a", one.iloc[1]["gap_days"]); NUM("d2_b", one.iloc[2]["gap_days"]); NUM("d2_c", one.iloc[3]["gap_days"])
```
<!--output-->
```text
NUM n_customers_ord 4806
NUM n_gap_nan 4806
NUM median_gap 47.0
NUM share_dormant 11.427393872784723
NUM share_dormant_excl_first 13.165975497799867
NUM d2_a 83.0
NUM d2_b 169.0
NUM d2_c 313.0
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

```python hide
NUM("n_distinct_keys", len({text_key(e) for e in examples}))
NUM("n_raw_names", prod["product_name"].nunique()); NUM("n_products", len(prod))
NUM("n_name_keys", prod["product_name"].map(text_key).nunique())
```
<!--output-->
```text
NUM n_distinct_keys 1
NUM n_raw_names 60
NUM n_products 120
NUM n_name_keys 60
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

```python hide
NUM("n_no_order", cu["n"].isna().sum()); NUM("ao_buyers", cu["average_order"].mean()); NUM("ao_zeros", cu["average_order"].fillna(0).mean())
NUM("n_customers_total", len(cu))
```
<!--output-->
```text
NUM n_no_order 2125
NUM ao_buyers 101.14262156631318
NUM ao_zeros 65.32127642824393
NUM n_customers_total 6000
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

```python hide
NUM("empty_totals_plus", bad.isna().sum()); NUM("n_buyers", len(by_channel)); NUM("share_empty_plus", bad.isna().mean() * 100)
```
<!--output-->
```text
NUM empty_totals_plus 3224
NUM n_buyers 3875
NUM share_empty_plus 83.2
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

```python hide
NUM("auc_before", roc_auc_score(y, t["before"])); NUM("auc_total", roc_auc_score(y, t["total"])); NUM("n_t", len(t)); NUM("share_y", y.mean() * 100)
```
<!--output-->
```text
NUM auc_before 0.775681131723176
NUM auc_total 0.8745505068810614
NUM n_t 4409
NUM share_y 62.576547970061235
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
