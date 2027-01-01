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

```python hide
sales["month"] = sales["date"].dt.strftime("%Y-%m")
ord_b = pd.read_csv("data/orders.csv", parse_dates=["order_date"])
v25 = lines.merge(ord_b[["order_id", "customer_id", "order_date", "channel"]], on="order_id", validate="m:1")
v25 = v25[v25["order_date"].dt.year == 2025].copy()
NUM("n_sales_g", len(sales)); NUM("n_orders_g", sales["order_id"].nunique()); NUM("n_customers_g", v25["customer_id"].nunique())
```
<!--output-->
```text
NUM n_sales_g 26188
NUM n_orders_g 11339
NUM n_customers_g 3875
```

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

```python hide
dec_s = by_month.loc[("Website", "2025-12")]
NUM("revenue_site_dec", dec_s["revenue"]); NUM("orders_site_dec", dec_s["orders"]); NUM("lines_site_dec", dec_s["lines"]); NUM("ao_site_dec", dec_s["average_order"]); NUM("rate_site_dec", dec_s["margin_rate"] * 100)
NUM("revenue_site_oct", by_month.loc[("Website", "2025-10"), "revenue"]); NUM("ao_site_nov", by_month.loc[("Website", "2025-11"), "average_order"])
```
<!--output-->
```text
NUM revenue_site_dec 87496.06999999999
NUM orders_site_dec 882.0
NUM lines_site_dec 1995.0
NUM ao_site_dec 99.20189342403627
NUM rate_site_dec 39.24668845126416
NUM revenue_site_oct 54999.72
NUM ao_site_nov 90.74210678210677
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

```python hide
NUM("cust_sum_months", monthly.sum()); NUM("cust_year", v25["customer_id"].nunique()); NUM("cust_ratio", monthly.sum() / v25["customer_id"].nunique())
```
<!--output-->
```text
NUM cust_sum_months 10621
NUM cust_year 3875
NUM cust_ratio 2.7409032258064516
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

```python hide
NUM("share_site_dec", t.loc["2025-12", "Website"] * 100); NUM("share_shop_dec", t.loc["2025-12", "Shop"] * 100)
NUM("sum_shares_dec", t.loc["2025-12"].sum()); NUM("n_rank1", (sales["rank_in_category"] == 1).sum())
```
<!--output-->
```text
NUM share_site_dec 54.28320553562186
NUM share_shop_dec 45.71679446437813
NUM sum_shares_dec 0.9999999999999999
NUM n_rank1 17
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

```python hide
NUM("orders_mean", customers_2025["order_count"].mean()); NUM("orders_median", customers_2025["order_count"].median()); NUM("orders_max", customers_2025["order_count"].max())
NUM("revenue_cust_med", customers_2025["revenue"].median()); NUM("rec_med", customers_2025["recency_days"].median())
NUM("share_single", (customers_2025["order_count"] == 1).mean() * 100)
mc = customers_2025["main_channel"].value_counts(); NUM("mc_shop", mc["Shop"]); NUM("mc_site", mc["Website"]); NUM("mc_social", mc["Social"])
```
<!--output-->
```text
NUM orders_mean 3.3409032258064517
NUM orders_median 2.0
NUM orders_max 25
NUM revenue_cust_med 233.21
NUM rec_med 53.0
NUM share_single 31.509677419354837
NUM mc_shop 1793
NUM mc_site 1756
NUM mc_social 326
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

```python hide
fig, ax = plt.subplots(figsize=(7.4, 3.8)); ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 50)
def card(x, y, w, h, title, rows, c):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.2", fc="white", ec=c, lw=1.8))
    ax.text(x + w / 2, y + h - 2.8, title, ha="center", va="center", fontsize=9, weight="bold", color=c)
    ax.text(x + w / 2, y + (h - 5.5) / 2, "\n".join(rows), ha="center", va="center", fontsize=7.5)
card(36, 14, 28, 22, "FACTS: sales", ["order_id", "date  →  dim_date", "product_id  →  dim_product", "channel  →  dim_channel", "quantity, amount, margin"], BLUE)
card(2, 32, 24, 14, "dim_date", ["day, month, quarter", "ISO week, weekend"], AQUA)
card(74, 32, 24, 14, "dim_product", ["name, category", "price, purchase cost"], ORANGE)
card(2, 3, 24, 12, "dim_channel", ["Shop, Website, Social"], VIOLET)
card(74, 3, 24, 12, "dim_customer", ["city, age, loyalty card", "(not in the register)"], MUTED)
for (x1, y1, x2, y2) in [(26.5, 39, 36, 31), (73.5, 39, 64, 31), (26.5, 9, 36, 19), (73.5, 9, 64, 19)]:
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="<-", color=MUTED, lw=1.3))
save(fig, "ch02-star.png")
```
<!--output-->
```text
figure: ch02-star.png
```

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

```python hide
NUM("n_dates_without", f["quarter"].isna().sum()); NUM("n_days", len(dim_date))
NUM("revenue_q4", f.groupby("quarter")["amount"].sum().loc[4]); NUM("revenue_q1", f.groupby("quarter")["amount"].sum().loc[1])
NUM("sales_days_shop", sales.loc[sales["channel"] == "Shop", "date"].nunique()); NUM("sales_days_site", sales.loc[sales["channel"] == "Website", "date"].nunique())
```
<!--output-->
```text
NUM n_dates_without 0
NUM n_days 365
NUM revenue_q4 391302.06
NUM revenue_q1 225285.38
NUM sales_days_shop 365
NUM sales_days_site 365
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

```python hide
NUM("running_end", daily["running"].iloc[-1]); NUM("avg7_june", daily.loc["2025-06-15", "avg7"]); NUM("avg7_dec", daily.loc["2025-12-15", "avg7"])
NUM("avg7_empty", daily["avg7"].isna().sum()); NUM("day_max", daily["total"].max()); NUM("avg7_max", daily["avg7"].max())
q = "select date, sum(sum(amount)) over (order by date) as running from (select date, amount from read_csv_auto('" + os.path.join(TMP2, "sales.csv") + "')) group by date order by date"
run_sql = duckdb.sql(q).df()
assert np.allclose(run_sql["running"].values, daily["running"].values)
```
<!--output-->
```text
NUM running_end 1164636.7200000002
NUM avg7_june 3207.712857142857
NUM avg7_dec 4860.071428571428
NUM avg7_empty 6
NUM day_max 9268.52
NUM avg7_max 5860.795714285715
```

Cumulative revenue reaches \$1,164,637 on December 31 (exactly the sum of the table: a running total **ends with the total**, another check). The moving average begins only on the seventh day: the first six values are **empty**, because `min_periods=7` refuses to compute on an incomplete window; a blank is better than a misleading value. It stands at \$3,208 per day in mid-June and \$4,860 in mid-December. The same running total is written in SQL with a **window function** (`sum(...) over (order by date)`, Volume I, section 3.3.5); computed with DuckDB on the file written in 2.2.9, it gives the same series.

```python hide
fig, ax = plt.subplots(1, 2, figsize=(8.2, 3.0))
ax[0].plot(daily.index, daily["running"] / 1000, color=BLUE); ax[0].set_title("Cumulative revenue (\\$ thousand)", loc="left"); ax[0].tick_params(axis="x", labelsize=7)
ax[1].plot(daily.index, daily["total"] / 1000, color=MUTED, lw=0.8, label="per day"); ax[1].plot(daily.index, daily["avg7"] / 1000, color=ORANGE, label="7-day average")
ax[1].set_title("Daily revenue (\\$ thousand)", loc="left"); ax[1].legend(fontsize=7); ax[1].tick_params(axis="x", labelsize=7)
ax[0].yaxis.set_major_formatter(lambda v, p: f"{v:,.0f}")
save(fig, "ch02-running-total.png")
```
<!--output-->
```text
figure: ch02-running-total.png
```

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

```python hide
NUM("n_faulty", len(faulty)); NUM("revenue_faulty", faulty["amount"].sum()); NUM("revenue_right", sales["amount"].sum()); NUM("ratio_faulty", faulty["amount"].sum() / sales["amount"].sum())
assert checks(sales)["revenue by month = total revenue"]
```
<!--output-->
```text
NUM n_faulty 52376
NUM revenue_faulty 2329273.4399999995
NUM revenue_right 1164636.72
NUM ratio_faulty 1.9999999999999996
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
