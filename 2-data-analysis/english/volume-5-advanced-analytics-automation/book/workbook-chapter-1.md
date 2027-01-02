# Chapter 1: Data Warehouses and Modeling — exercises and applications

> 🧭 **This workbook chapter** extends chapter 1 of the book: you **define** a number before computing it, you **build** the dimensions the book left aside, you **check** a load, you **test** a grain, you **historize** a dimension, and you **write** a small data mart and a columnar file. The chapter stands on its own: it rebuilds the shop's warehouse (`dwh` schema, with the reference script `build/tools_ch01.py`) from the operational database (`src` schema). The data are **simulated**; the shipping fees are computed by a simple rule (see the chapter).

```python
import os, re, sys, glob, shutil, tempfile
import numpy as np
import pandas as pd
sys.path.insert(0, "build")
import tools_ch01 as O

D = os.environ["DATA"]
con = O.open_db(D)                                # src schema: the shop's operational database
O.build_star(con)                                 # dwh schema: the book's reference star
con.executescript("CREATE MACRO to_date_key(d) AS "
                  "CAST(strftime(CAST(d AS DATE), '%Y%m%d') AS INTEGER)")
con.executescript("CREATE TABLE src.customer_history AS "
                  f"SELECT * FROM read_csv_auto('{D}/ch01-customer-history.csv')")
con.executescript("CREATE SCHEMA lab")            # your workspace: never write into dwh by hand
print(con.df("SELECT COUNT(*) AS n FROM dwh.fact_sales")["n"][0], "sales lines in the star")
```
<!--output-->
```text
83905 sales lines in the star
```

## Applications

### Application 1.1 — One definition, four numbers (introduction and section 1.1)

**Goal.** Redo, for **2024**, the work of the chapter's opening: find out why four people give four revenues, and write **the** definition that reconciles them.

**Step 1: the raw number.** The 2024 revenue of the order lines, with tax and then before tax (fictional sales tax of 20%):

```sql
SELECT ROUND(SUM(l.amount)) AS with_tax, ROUND(SUM(l.amount) / 1.2) AS before_tax
FROM src.order_lines l JOIN src.orders o USING (order_id)
WHERE year(o.order_date) = 2024;
```
<!--output-->
```text
 with_tax  before_tax
1189461.0    991218.0
```

**Step 2: what is added or subtracted.** The refunds (counted on the date of the return) and the shipping fees, counted once per order, then, **wrongly**, once per line:

```sql
SELECT (SELECT ROUND(SUM(refund_amount) / 1.2) FROM src.returns
        WHERE year(return_date) = 2024) AS refunds_before_tax,
       (SELECT ROUND(SUM(shipping_fee)) FROM src.orders
        WHERE year(order_date) = 2024) AS true_shipping,
       (SELECT ROUND(SUM(o.shipping_fee)) FROM src.orders o JOIN src.order_lines l USING (order_id)
        WHERE year(o.order_date) = 2024) AS repeated_shipping;
```
<!--output-->
```text
 refunds_before_tax  true_shipping  repeated_shipping
            59153.0        15427.0            25218.0
```

**Step 3: the definition sheet.** The definition of an indicator fits in a small table. You write it **before** modeling: it says which column of the warehouse holds the number.

```python
sheet = pd.DataFrame([
    ("revenue", "sum of the order line amounts / 1.2", "dwh.fact_sales.amount_before_tax",
     "discounts granted on the line", "shipping fees, returns, sales tax", "finance department"),
    ("returns", "sum of the refunds / 1.2, on the return date", "dwh.fact_returns.refund_amount",
     "—", "—", "customer service"),
], columns=["indicator", "formula", "column", "included", "excluded", "owner"])
print(sheet.set_index("indicator").T.to_string())
```
<!--output-->
```text
indicator                              revenue                                       returns
formula    sum of the order line amounts / 1.2  sum of the refunds / 1.2, on the return date
column        dwh.fact_sales.amount_before_tax                dwh.fact_returns.refund_amount
included         discounts granted on the line                                             —
excluded     shipping fees, returns, sales tax                                             —
owner                       finance department                              customer service
```

**Your turn.** Add two lines to the sheet: **revenue net of returns** (what must be decided about the period the returns are assigned to?) and **average order value** (per order or per line?). For each, give the warehouse column that holds it and its owner.

> 📒 This work prepares **exercise 1.1** (OLTP or OLAP) and the **volume project**.

### Application 1.2 — The dimensions the book left aside (section 1.2.2)

**Goal.** Write the **channel** dimension yourself (it combines the sales channel and the delivery mode), then the **promotion** dimension, and compare them with the book's.

**Step 1: the channel dimension.** One row per **existing** combination of channel and delivery mode, with a surrogate key.

```sql
CREATE TABLE lab.dim_channel AS
SELECT row_number() OVER (ORDER BY channel, delivery_mode) AS channel_key, channel, delivery_mode
FROM (SELECT DISTINCT channel, delivery_mode FROM src.orders);
```

**Step 2: the promotion dimension.** An empty code (`NULL`) in the order means "no promotion": we give it a **real row**, rather than letting empty values get lost in the joins.

```sql
CREATE TABLE lab.dim_promotion AS
SELECT row_number() OVER (ORDER BY promo_code) AS promo_key, promo_code
FROM (SELECT DISTINCT COALESCE(promo_code, 'No code') AS promo_code FROM src.orders);
```

**Step 3: the comparison.** The same number of rows as the book's tables? The same combinations?

```sql
SELECT (SELECT COUNT(*) FROM lab.dim_channel) AS lab_channels,
       (SELECT COUNT(*) FROM dwh.dim_channel) AS book_channels,
       (SELECT COUNT(*) FROM lab.dim_promotion) AS lab_promos,
       (SELECT COUNT(*) FROM dwh.dim_promotion) AS book_promos,
       (SELECT COUNT(*) FROM (SELECT channel, delivery_mode FROM lab.dim_channel EXCEPT
                              SELECT channel, delivery_mode FROM dwh.dim_channel))
         AS different_channels;
```
<!--output-->
```text
 lab_channels  book_channels  lab_promos  book_promos  different_channels
            7              7           4            4                   0
```

**Your turn.** The keys of `lab.dim_promotion` are not the same as the book's (alphabetical order versus a chosen order). Is that a problem? What would happen if you mixed the two tables in one join? (Hint: a surrogate key has meaning **only in the warehouse that created it**.)

> 📒 This work prepares **exercises 1.2 to 1.4**.

### Application 1.3 — Load checks (sections 1.2.3 and 1.3.5)

**Goal.** Turn the book's checks into a reusable **check function**, then put it to the test on a **deliberately broken** load.

**Step 1: the function.** Four checks: same row count as the source, same total, no orphan key (a fact row whose product does not exist in the dimension), grain respected.

```python
def checks(dim_product="dwh.dim_product", fact="dwh.fact_sales"):
    q = lambda s: con.df(s).iloc[0, 0]
    res = {
        "same row count": q(f"""SELECT (SELECT COUNT(*) FROM src.order_lines)
                                     = (SELECT COUNT(*) FROM {fact})"""),
        "same total with tax": q(f"""SELECT ABS((SELECT SUM(amount) FROM src.order_lines)
                                     - (SELECT SUM(amount_with_tax) FROM {fact})) < 0.01"""),
        "no orphan key": q(f"""SELECT COUNT(*) = 0 FROM {fact} f
                               LEFT JOIN {dim_product} p USING (product_key)
                               WHERE p.product_key IS NULL"""),
        "grain holds": q(f"SELECT COUNT(*) = COUNT(DISTINCT line_id) FROM {fact}"),
    }
    return pd.Series(res)

print(checks().to_string())
```
<!--output-->
```text
same row count         True
same total with tax    True
no orphan key          True
grain holds            True
```

**Step 2: a broken load.** We simulate an incident: the product dimension is rebuilt **without** the products whose identifier is a multiple of 20. Do the checks see it?

```python
con.executescript("""CREATE TABLE lab.dim_product_broken AS
                     SELECT * FROM dwh.dim_product WHERE product_id % 20 <> 0""")
print(checks(dim_product="lab.dim_product_broken").to_string())
lost = con.df("""SELECT COUNT(*) AS n, ROUND(SUM(f.amount_with_tax)) AS with_tax
                 FROM dwh.fact_sales f LEFT JOIN lab.dim_product_broken p USING (product_key)
                 WHERE p.product_key IS NULL""").iloc[0]
print(f"{int(lost['n']):,} lines (${lost['with_tax']:,.0f} with tax) no longer have a product")
```
<!--output-->
```text
same row count          True
same total with tax     True
no orphan key          False
grain holds             True
1,774 lines ($69,550 with tax) no longer have a product
```

**Your turn.** Add a fifth check: **the star's total before tax matches the revenue of the income statement to within one dollar** (table `src.income_statement`, column `revenue_before_tax`). Which number should it apply to: each month's, or the year's?

> 📒 This work prepares **exercises 1.4 and 1.8** and Chapter 2 (where the checks become a step of the load).

### Application 1.4 — The grain and the measures (sections 1.3.1 to 1.3.3)

**Goal.** Compute an average order value and a margin net of shipping fees **correctly**, respecting the grains.

**Step 1: the average order value.** If you average the amounts in `fact_sales`, you get the average amount of a **line**, not the value of an **order**. The right calculation relies on the table at the grain of the order.

```sql
SELECT (SELECT ROUND(AVG(amount_with_tax), 2) FROM dwh.fact_sales) AS average_line,
       (SELECT ROUND(AVG(amount_with_tax), 2) FROM dwh.fact_orders) AS average_order,
       (SELECT ROUND(SUM(amount_with_tax) / COUNT(DISTINCT order_id), 2)
        FROM dwh.fact_sales) AS recounted_order;
```
<!--output-->
```text
 average_line  average_order  recounted_order
        43.54         100.38           100.38
```

The last two numbers are equal: the average order value is a **sum divided by a number of distinct orders**, which either table can provide, as long as you **count the orders** and not the lines.

**Step 2: the margin net of shipping fees.** We allocate each order's shipping fee **in proportion to the amount** of its lines, then compute the margin before tax by category. The check is that the sum of the allocated fees matches the total.

```python
margin = con.df("""
    SELECT p.category, ROUND(SUM(v.amount_before_tax - v.purchase_cost)) AS gross_margin,
           ROUND(SUM(o.shipping_fee * v.amount_with_tax / o.amount_with_tax) / 1.2)
             AS allocated_shipping
    FROM dwh.fact_sales v JOIN dwh.fact_orders o USING (order_id)
    JOIN dwh.dim_product p ON p.product_key = v.product_key GROUP BY 1 ORDER BY 1""")
margin["net_margin"] = margin["gross_margin"] - margin["allocated_shipping"]
print(margin.to_string(index=False))
total_shipping = con.df("SELECT SUM(shipping_fee) / 1.2 AS t FROM dwh.fact_orders")["t"][0]
print("check:", round(margin["allocated_shipping"].sum()), "against", round(total_shipping))
```
<!--output-->
```text
  category  gross_margin  allocated_shipping  net_margin
      Bath       91816.0              5420.0     86396.0
  Cookware      199010.0              7347.0    191663.0
     Décor      230078.0              8404.0    221674.0
    Garden      299548.0              5159.0    294389.0
      Home      254326.0              6076.0    248250.0
Stationery       47061.0              5998.0     41063.0
check: 38404 against 38404
```

**Your turn.** The shipping fees are charged **to the customer**: are they income or an expense for the shop? The answer changes the sign of the calculation above. As in application 1.1, write the line of the definition sheet that settles the matter, and say who must approve it.

> 📒 This work prepares **exercises 1.5 to 1.7**.

### Application 1.5 — Accumulating and periodic snapshots (section 1.3.4)

**Goal.** Put to work the two types of facts that are not transactions: the **accumulating snapshot** of the deliveries and the **periodic snapshot** of the stock.

**Step 1: delivery times by month and by carrier.** For 2025, the average delivery time (in days) of each carrier, month by month, computed by dividing **sums** (never by averaging averages).

```python
times = con.df("""
    SELECT d.month, t.carrier, SUM(f.total_days) / COUNT(*) AS days
    FROM dwh.fact_deliveries f JOIN dwh.dim_date d ON d.date_key = f.order_date_key
    JOIN dwh.dim_carrier t USING (carrier_key) WHERE d.year = 2025 GROUP BY 1, 2""")
print(times.pivot(index="month", columns="carrier", values="days").round(1).to_string())
```
<!--output-->
```text
carrier  Carrier A  Carrier B  Carrier C
month                                   
1              5.0        5.6        6.6
2              4.9        5.5        6.5
3              5.0        5.5        6.4
4              5.0        5.8        6.7
5              5.0        5.6        6.7
6              5.0        5.7        6.6
7              5.1        5.5        6.5
8              5.0        5.5        6.6
9              4.9        5.6        6.4
10             5.1        5.8        6.3
11             5.0        5.7        6.5
12             6.3        6.9        7.7
```

**Step 2: stock, average and last value.** For each category that appears in the stock tracking, the **average** stock of the year (sum over the products on a given day, then average over the days) and the stock on **December 31**:

```sql
WITH j AS (SELECT p.category, s.date_key, SUM(s.closing_stock) AS stock
           FROM dwh.fact_stock s JOIN dwh.dim_product p USING (product_key) GROUP BY 1, 2)
SELECT category, ROUND(AVG(stock), 1) AS average_stock,
       MAX(stock) FILTER (WHERE date_key = 20251231) AS end_of_december
FROM j GROUP BY 1 ORDER BY 1;
```
<!--output-->
```text
  category  average_stock  end_of_december
  Cookware           95.8              118
     Décor          153.5              139
    Garden           79.6               79
      Home           79.0                6
Stationery           87.4               50
```

**Your turn.** What mistake would `SUM(closing_stock)` over the year produce? From which measure of `fact_stock` could you compute a **stockout rate** (the share of product-days on which the product was missing)? Write the query.

> 📒 This work prepares **exercises 1.5, 1.6, and 1.9**.

### Application 1.6 — History and type 2 dimension (section 1.4)

**Goal.** Build the historized customer dimension and compare it with the current dimension.

**Step 1: the historized dimension and fact table.**

```sql
CREATE TABLE lab.dim_customer_hist AS
SELECT row_number() OVER (ORDER BY customer_id, start_date) AS customer_hist_key, customer_id, city,
       CAST(start_date AS DATE) AS valid_from, CAST(end_date AS DATE) AS valid_to,
       current = 1 AS is_current
FROM src.customer_history;
CREATE TABLE lab.fact_sales_hist AS
SELECT v.line_id, v.amount_with_tax, d.year, h.customer_hist_key
FROM dwh.fact_sales v JOIN dwh.dim_customer c USING (customer_key)
JOIN dwh.dim_date d USING (date_key)
JOIN lab.dim_customer_hist h
  ON h.customer_id = c.customer_id AND d.date BETWEEN h.valid_from AND h.valid_to;
```

**Step 2: the checks and the share of purchases concerned.** We check that no line was lost or duplicated, then count the share of the lines whose **city of purchase** differs from the **current city**.

```sql
SELECT (SELECT COUNT(*) FROM lab.fact_sales_hist) AS line_count,
       (SELECT COUNT(*) FROM dwh.fact_sales) AS star_lines,
       ROUND(100.0 * SUM(CASE WHEN h.city <> c.city THEN 1 ELSE 0 END) / COUNT(*), 2)
         AS different_city_pct
FROM lab.fact_sales_hist f JOIN lab.dim_customer_hist h USING (customer_hist_key)
JOIN (SELECT customer_id, city FROM src.customer_history WHERE current = 1) c USING (customer_id);
```
<!--output-->
```text
 line_count  star_lines  different_city_pct
      83905       83905                 4.4
```

**Your turn.** For 2025 only, compute revenue by city with type 1 and then with type 2 (`lab.fact_sales_hist`, column `year`), and list the three cities where the relative gap is largest. Are they the largest cities? (Hint: compare the gap in dollars with the gap in percent.)

> 📒 This work prepares **exercises 1.10 and 1.11**.

### Application 1.7 — A data mart and a columnar file (sections 1.4.5 and 1.5)

**Goal.** Write a small mart that stores **sums**, **roll it up** into quarters without a mistake, then compare two Parquet compressions.

**Step 1: the logistics mart.** One row per month and per carrier, with counts and sums; the quarterly late rate is **recomputed** from them.

```sql
CREATE TABLE lab.service AS
SELECT d.year_month, d.quarter, d.year, t.carrier, COUNT(*) AS orders, SUM(f.late) AS late_orders
FROM dwh.fact_deliveries f JOIN dwh.dim_date d ON d.date_key = f.order_date_key
JOIN dwh.dim_carrier t USING (carrier_key) GROUP BY ALL;
SELECT year, quarter, carrier, orders, ROUND(100.0 * late_orders / orders, 1) AS late_pct
FROM (SELECT year, quarter, carrier, SUM(orders) AS orders, SUM(late_orders) AS late_orders
      FROM lab.service WHERE year = 2025 GROUP BY ALL)
WHERE carrier = 'Carrier C' ORDER BY 1, 2;
```
<!--output-->
```text
 year  quarter   carrier  orders  late_pct
 2025        1 Carrier C     301      43.9
 2025        2 Carrier C     314      49.7
 2025        3 Carrier C     334      45.5
 2025        4 Carrier C     529      62.6
```

**Step 2: two compressions.** We write the fact table to Parquet with two compression methods and compare the sizes (in a temporary folder, deleted at the end).

```python
TMP = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"), prefix="workbook01_")
for codec in ["snappy", "zstd"]:
    con.executescript(f"COPY dwh.fact_sales TO '{TMP}/{codec}.parquet' "
                      f"(FORMAT parquet, COMPRESSION {codec})")
sizes = {c: os.path.getsize(f"{TMP}/{c}.parquet") / 1024 for c in ["snappy", "zstd"]}
print({c: f"{t:.0f} KB" for c, t in sizes.items()},
      "| ratio:", round(sizes["snappy"] / sizes["zstd"], 2))
assert TMP.startswith(os.environ.get("TMPDIR", "/tmp"))
shutil.rmtree(TMP)
```
<!--output-->
```text
{'snappy': '1268 KB', 'zstd': '818 KB'} | ratio: 1.55
```

**Your turn.** In the mart, why store `late_orders` and `orders` rather than `late_pct`? Write the query that would give, **from this mart alone**, the annual late rate of all the carriers. (Hint: compare the **average of the quarterly rates** with the rate computed from the sums.)

> 📒 This work prepares **exercise 1.12 and the volume project**.

## Exercises

### Exercise 1.1 ⭐ — OLTP or OLAP? (section 1.1.1)

For each of the following six requests, say whether it belongs to **operations** (OLTP) or to **analysis** (OLAP), and in which schema (`src` or `dwh`) you would run it: (a) display the items of order 3000; (b) record a return; (c) revenue by channel and by quarter over three years; (d) correct a customer's address; (e) the return rate by category; (f) check that a parcel has left.

### Exercise 1.2 ⭐ — Where are the facts? (section 1.2.1)

Here are three rows from a flat logistics spreadsheet:

| delivery | ship date | carrier | delivery city | weight (kg) | transport cost (\$) |
|---|---|---|---|---|---|
| 1 | Jan 3 | Carrier A | City B | 1.2 | 4.10 |
| 2 | Jan 3 | Carrier C | City A | 0.8 | 3.60 |
| 3 | Jan 4 | Carrier A | City B | 2.5 | 5.40 |

Say what the **fact table** is (its grain, its measures) and what the **dimensions** are. Is there a non-additive measure?

### Exercise 1.3 ⭐ — A query on the star (section 1.2.3)

Write a SQL query that gives **revenue before tax by quarter and by channel** for 2025 using only the star (`dwh`), then **check** the total with pandas, from `orders.csv` and `order_lines.csv`.

### Exercise 1.4 ⭐⭐ — Critique of a badly modeled table (sections 1.2 and 1.3)

A colleague has built the following table to "make reports easier":

```python
bad = con.df("""
    SELECT o.order_id, l.line_id, p.product_name, p.category, l.amount AS line_amount,
           o.shipping_fee AS order_shipping, l.discount_pct AS discount_rate, k.city AS current_city
    FROM src.orders o JOIN src.order_lines l USING (order_id)
    JOIN src.products p USING (product_id) JOIN src.customers k ON k.customer_id = o.customer_id""")
print(bad.head(3).to_string(index=False))
```
<!--output-->
```text
 order_id  line_id    product_name category  line_amount  order_shipping  discount_rate current_city
        1        1 Étagère compact     Home         33.9             0.0              0       City G
        1        2 Placemat rustic Cookware         49.9             0.0              0       City G
        2        3   Candle nordic    Décor         28.9             0.0              0       City F
```

Find **at least five modeling defects** (grain, measures, keys, history, unknown values…) and, for each one, say **which wrong number** it will produce.

### Exercise 1.5 ⭐ — Declaring and testing a grain (section 1.3.1)

For each of the tables `fact_returns`, `fact_deliveries`, and `fact_stock`: write the sentence "**one row = …**" and a query that **tests** this grain (a unique key, or a unique pair of keys).

### Exercise 1.6 ⭐⭐ — Additive or not? (section 1.3.2)

(a) Classify as additive, semi-additive, or non-additive: the quantity sold, the average price of a product, the number of active customers, the closing stock, the return rate, the margin in dollars, the average delivery time. (b) Compute, by sales channel, the **2025 return rate** (refunds divided by revenue, in percent) in two ways: by dividing sums, then by averaging the monthly rates. Which one is right?

### Exercise 1.7 ⭐⭐ — Allocating differently (section 1.3.3)

Allocate the shipping fees **in proportion to the quantity** (rather than the amount) and compare, by category, the share of fees you get with the allocation in proportion to the amount (application 1.4). Check that the sum is the same in both cases. Which one would you choose for a margin by product, and why?

### Exercise 1.8 ⭐⭐ — Unknown value (section 1.3.5)

Remove one product in twenty from the product dimension (a copy in `lab`). (a) Measure what an inner join **loses**; (b) write the load that **attaches** the sales of these products to the "unknown" row (key 0) without losing anything; (c) compare the totals.

### Exercise 1.9 ⭐⭐⭐ — Three facts, one table (section 1.3.6)

For the first quarter of 2025 and each category present in `fact_stock`, build **in one table**: revenue before tax (`fact_sales`), refunds (`fact_returns`), and the **number of stockout product-days** (`fact_stock`). No direct join between facts: aggregate each one, then join.

### Exercise 1.10 ⭐⭐ — Which type for which attribute? (section 1.4.2)

For each of these six attributes, choose a treatment (type 1, 2, or 3, or "not in the dimension") and justify it: (a) a typo in a product's name; (b) a customer's city; (c) the category of a product that was reclassified once; (d) a customer's cumulative number of purchases; (e) a city's usual carrier; (f) a product's supplier (changed twice in three years).

### Exercise 1.11 ⭐⭐⭐ — An idempotent type 2 load (section 1.4.4)

On a copy of the historized product dimension (created from `ch01-product-history.csv`), write the **load function** that receives a snapshot (identifier, category), closes the versions that have changed, and inserts the new ones. Apply it to a snapshot in which **two** products change category on January 1, 2026, then apply it **a second time**: the number of rows must stay the same.

### Exercise 1.12 ⭐⭐ — Which partition key? (section 1.5.3)

We want to feed a dashboard that almost always filters on the **year**, then on the **channel**. Write the fact table to Parquet **partitioned by year**, then **partitioned by channel** (`channel_key`), and count the files opened for the query "2025 revenue, home deliveries from the website" (a single `channel_key`). Which of the two partition keys do you recommend, and why?

## Solutions

### Solution 1.1

(a) **OLTP** (a lookup of a few rows), `src` schema. (b) **OLTP** (a write), `src`. (c) **OLAP** (the whole sales table), `dwh`. (d) **OLTP** (an update of the source; the warehouse will see it at the next load, with the history if the dimension is type 2). (e) **OLAP**, `dwh`: it brings two processes together. (f) **OLTP**: a single lookup at the present moment, `src`.

The decision rule: **how many rows are read, and what for?** Few, to record or look up one case: operations. Many, to compare or add up: analysis.

### Solution 1.2

The **fact table** is "one **delivery**" (one row per parcel shipped); its **measures** are the weight and the transport cost, both additive; the **dimensions** are the ship date, the carrier, and the delivery city (and the delivery number is a **degenerate** dimension). A non-additive measure would appear if you added a **cost per kilogram** (a ratio of two measures): you store the weight and the cost, and the cost per kilogram is recomputed as `SUM(cost) / SUM(weight)`.

### Solution 1.3

```sql
SELECT d.quarter, ch.channel, ROUND(SUM(v.amount_before_tax)) AS revenue_before_tax
FROM dwh.fact_sales v JOIN dwh.dim_date d USING (date_key)
JOIN dwh.dim_channel ch USING (channel_key)
WHERE d.year = 2025 GROUP BY 1, 2 ORDER BY 1, 2;
```
<!--output-->
```text
 quarter channel  revenue_before_tax
       1    Shop             92501.0
       1  Social             19048.0
       1 Website             98125.0
       2    Shop            111547.0
       2  Social             29064.0
       2 Website            118374.0
       3    Shop            109020.0
       3  Social             31055.0
       3 Website            122069.0
       4    Shop            154411.0
       4  Social             42561.0
       4 Website            176195.0
```

The check with pandas, from the original files, and the comparison with the SQL result:

```python
orders = pd.read_csv(f"{D}/orders.csv", usecols=["order_id", "order_date", "channel"])
lines = pd.read_csv(f"{D}/order_lines.csv", usecols=["order_id", "amount"])
x = lines.merge(orders, on="order_id")
x = x[x["order_date"].str[:4] == "2025"]
x = x.assign(quarter=(x["order_date"].str[5:7].astype(int) - 1) // 3 + 1)
pd_rev = x.groupby(["quarter", "channel"])["amount"].sum() / 1.2
sql_rev = con.df("""SELECT d.quarter, ch.channel, SUM(v.amount_before_tax) AS revenue
                    FROM dwh.fact_sales v JOIN dwh.dim_date d USING (date_key)
                    JOIN dwh.dim_channel ch USING (channel_key)
                    WHERE d.year = 2025 GROUP BY 1, 2""")
sql_rev = sql_rev.set_index(["quarter", "channel"])["revenue"]
gap = (pd_rev - sql_rev).abs().max()
print(f"{len(pd_rev)} numbers compared; largest SQL / pandas gap: ${gap:.6f}")
```
<!--output-->
```text
12 numbers compared; largest SQL / pandas gap: $0.000000
```

The twelve numbers agree.

### Solution 1.4

At least five defects, and the wrong number they produce:

1. **Two grains in one table** (the line and the order header): `order_shipping` is repeated on every line; its sum **overstates** the shipping fees (+64% over three years).
2. **A rate stored as a measure** (`discount_rate`): its average is not the overall discount; a dashboard that "averages the column" gives a wrong number.
3. **Text keys**: `product_name` is not unique (120 identifiers for 60 names); grouping by name **merges** products.
4. **No history**: `current_city` ties old purchases to the customer's current city (up to a 9.4% gap for a city).
5. **No "unknown" row** and no date dimension: any filter on the quarter or the day of the week is rewritten in every query, with its variations; a customer missing from the source makes the line **disappear** in the join.
6. **No written definition**: the table contains `line_amount` without saying whether it is before or with tax, before or after the discount.

Defect 1, illustrated in a few lines:

```python
true_total = con.df("SELECT SUM(shipping_fee) AS t FROM src.orders")["t"][0]
print(f"shipping fees, sum of the column: ${bad['order_shipping'].sum():,.0f}; "
      f"true total: ${true_total:,.0f}")
```
<!--output-->
```text
shipping fees, sum of the column: $75,458; true total: $46,085
```

### Solution 1.5

- `fact_returns`: "one row = **one return** (one order line returned)". Test: as many rows as distinct values of `return_id`.
- `fact_deliveries`: "one row = **one delivered order**". Test: as many rows as distinct values of `order_id`.
- `fact_stock`: "one row = **one product on one day**". Test on the **pair** of keys: as many rows as distinct pairs of `product_key` and `date_key`.

```sql
SELECT (SELECT COUNT(*) = COUNT(DISTINCT return_id) FROM dwh.fact_returns) AS returns_ok,
       (SELECT COUNT(*) = COUNT(DISTINCT order_id) FROM dwh.fact_deliveries) AS deliveries_ok,
       (SELECT COUNT(*) = COUNT(DISTINCT (product_key, date_key)) FROM dwh.fact_stock) AS stock_ok;
```
<!--output-->
```text
 returns_ok  deliveries_ok  stock_ok
       True           True      True
```

### Solution 1.6

(a) Quantity sold: **additive**. Average price of a product: **non-additive** (recomputed as sum / sum). Number of active customers: **non-additive** (a customer active in two months is counted only once). Closing stock: **semi-additive** (additive across products, not over time). Return rate: **non-additive** (a ratio of sums). Margin in dollars: **additive**. Average delivery time: **non-additive** (sum of the times / number of deliveries).

(b) The two calculations by channel:

```python
r = con.df("""
    WITH v AS (SELECT ch.channel, d.year_month AS month, SUM(f.amount_before_tax) AS revenue
               FROM dwh.fact_sales f JOIN dwh.dim_date d USING (date_key)
               JOIN dwh.dim_channel ch USING (channel_key) WHERE d.year = 2025 GROUP BY 1, 2),
         r AS (SELECT ch.channel, d.year_month AS month, SUM(f.refund_amount) / 1.2 AS refunds
               FROM dwh.fact_returns f JOIN dwh.dim_date d USING (date_key)
               JOIN dwh.dim_channel ch USING (channel_key) WHERE d.year = 2025 GROUP BY 1, 2)
    SELECT v.channel, v.month, v.revenue, COALESCE(r.refunds, 0) AS refunds
    FROM v LEFT JOIN r USING (channel, month)""")
g = r.groupby("channel")[["revenue", "refunds"]].sum()
mean_rate = r.assign(t=r["refunds"] / r["revenue"]).groupby("channel")["t"].mean()
print(pd.DataFrame({"sum/sum (%)": (100 * g["refunds"] / g["revenue"]).round(2),
                    "mean of the rates (%)": (100 * mean_rate).round(2)}).to_string())
```
<!--output-->
```text
         sum/sum (%)  mean of the rates (%)
channel                                    
Shop            3.24                   3.28
Social          6.66                   6.81
Website         9.03                   9.11
```

The **right** calculation is the one that divides **sums**: it gives each month the weight of its revenue. The mean of the monthly rates gives as much weight to February (the low point) as to December (the peak). The gap is small here (0.04 to 0.15 percentage points); it goes in the same direction for all three channels, and it would become large with a rate that varies a lot together with the volumes.

### Solution 1.7

```python
alloc = con.df("""
    SELECT p.category, SUM(o.shipping_fee * v.quantity / q.n) AS by_quantity,
           SUM(o.shipping_fee * v.amount_with_tax / o.amount_with_tax) AS by_amount
    FROM dwh.fact_sales v JOIN dwh.fact_orders o USING (order_id)
    JOIN (SELECT order_id, SUM(quantity) AS n FROM dwh.fact_sales GROUP BY 1) q USING (order_id)
    JOIN dwh.dim_product p ON p.product_key = v.product_key
    GROUP BY 1 ORDER BY 1""").set_index("category")
print(alloc.round(0).to_string())
print("totals:", round(alloc["by_quantity"].sum(), 1), "and", round(alloc["by_amount"].sum(), 1))
```
<!--output-->
```text
            by_quantity  by_amount
category                          
Bath             6431.0     6504.0
Cookware         7820.0     8816.0
Décor            9299.0    10085.0
Garden           6293.0     6191.0
Home             6767.0     7291.0
Stationery       9474.0     7198.0
totals: 46084.6 and 46084.6
```

Both allocations match the **same total**, but they move fees between categories: cheap items receive more when you allocate **by quantity** (stationery: \$9,474 against \$7,198 in proportion to the amount), and dearer items receive less (cookware: \$7,820 against \$8,816). The garden, the most expensive category, nevertheless barely moves (\$6,293 against \$6,191): its large items push the order past \$80, where shipping is free, so only its small items carry fees. For a **margin by product**, prefer the **amount** if the fees follow the value (insurance), the **quantity** if they follow the volume handled. The choice is a **business rule** to be approved, and written into the definition.

### Solution 1.8

```python
con.executescript("""CREATE TABLE lab.dim_product_inc AS SELECT * FROM dwh.dim_product
                     WHERE product_key = 0 OR product_id % 20 <> 0""")
r = con.df("""
    SELECT 'inner join' AS method, COUNT(*) AS line_count, ROUND(SUM(v.amount_with_tax)) AS with_tax
    FROM dwh.fact_sales v JOIN lab.dim_product_inc p USING (product_key)
    UNION ALL
    SELECT 'attached to unknown', COUNT(*), ROUND(SUM(v.amount_with_tax))
    FROM dwh.fact_sales v LEFT JOIN lab.dim_product_inc p USING (product_key)""")
print(r.to_string(index=False))
con.executescript("""CREATE TABLE lab.attached_sales AS
    SELECT v.line_id, COALESCE(p.product_key, 0) AS product_key, v.amount_with_tax
    FROM dwh.fact_sales v LEFT JOIN lab.dim_product_inc p ON p.product_key = v.product_key""")
print(con.df("""SELECT COUNT(*) AS line_count, ROUND(SUM(amount_with_tax)) AS with_tax,
                SUM(CASE WHEN product_key = 0 THEN amount_with_tax END) AS of_which_unknown
                FROM lab.attached_sales""").round(0).to_string(index=False))
```
<!--output-->
```text
             method  line_count  with_tax
         inner join       82131 3583608.0
attached to unknown       83905 3653157.0
 line_count  with_tax  of_which_unknown
      83905 3653157.0           69550.0
```

The inner join loses the lines of the removed products; attaching them to key 0 keeps them all, and the total matches the source. The "unknown" share is **visible**: it is the one to watch, and it must fall back to zero as soon as the dimension is completed.

### Solution 1.9

```python
t = con.df("""
    WITH v AS (SELECT p.category, SUM(f.amount_before_tax) AS revenue
               FROM dwh.fact_sales f JOIN dwh.dim_date d USING (date_key)
               JOIN dwh.dim_product p USING (product_key)
               WHERE d.date BETWEEN '2025-01-01' AND '2025-03-31' GROUP BY 1),
         r AS (SELECT p.category, SUM(f.refund_amount) / 1.2 AS refunds
               FROM dwh.fact_returns f JOIN dwh.dim_date d USING (date_key)
               JOIN dwh.dim_product p USING (product_key)
               WHERE d.date BETWEEN '2025-01-01' AND '2025-03-31' GROUP BY 1),
         s AS (SELECT p.category, SUM(f.stockout) AS stockout_days, COUNT(*) AS product_days
               FROM dwh.fact_stock f JOIN dwh.dim_date d USING (date_key)
               JOIN dwh.dim_product p USING (product_key)
               WHERE d.date BETWEEN '2025-01-01' AND '2025-03-31' GROUP BY 1)
    SELECT category, ROUND(revenue) AS revenue, ROUND(COALESCE(refunds, 0)) AS refunds,
           stockout_days, product_days
    FROM s JOIN v USING (category) LEFT JOIN r USING (category) ORDER BY 1""")
print(t.to_string(index=False))
```
<!--output-->
```text
  category  revenue  refunds  stockout_days  product_days
  Cookware  44741.0   2685.0            9.0           360
     Décor  45956.0   3591.0           30.0           540
    Garden  24911.0   1922.0            2.0           270
      Home  60992.0   4173.0           18.0           270
Stationery  10206.0    577.0           33.0           360
```

Each fact is **aggregated to the category first**, then the three results are joined: no row is multiplied. The check: each category's revenue is the one given by the query on `fact_sales` alone. (Only the categories present in the stock tracking appear: the inner join between `s` and `v` restricts them, and this is a choice to document. Mind the reading, too: the stock tracking covers only **20 products out of 120**, whereas revenue and refunds cover the whole category.)

### Solution 1.10

(a) **Type 1**: it is a correction, and the old value has no historical worth. (b) **Type 2**: the geographic analysis of past sales depends on the city **at the time** (section 1.4.3). (c) **Type 2** if you compare categories over time (as in the book's example, where cookware looks 32% too large), or **type 3** if you only want to compare "before" and "after" this single reclassification. (d) **Not in the dimension**: an attribute that changes with every purchase goes into a fact (a periodic snapshot) or a **mini-dimension** of bands. (e) **Type 1 or 2**, depending on whether you want to replay the history of logistics decisions; with no precise use in mind, type 1. (f) **Type 2**: two changes in three years, and the sales of each period relate to the supplier of the time; a type 3 would keep only one predecessor.

### Solution 1.11

```python
con.executescript(f"""CREATE TABLE lab.dim_prod AS
    SELECT product_id, category, CAST(start_date AS DATE) AS valid_from,
           CAST(end_date AS DATE) AS valid_to
    FROM read_csv_auto('{D}/ch01-product-history.csv')""")

def load_type2(con, incoming, effective_date):
    con.d.register("incoming", incoming)
    con.executescript(f"""UPDATE lab.dim_prod d SET valid_to = DATE '{effective_date}' - 1
        FROM incoming a WHERE a.product_id = d.product_id
        AND d.valid_to = DATE '9999-12-31' AND a.category <> d.category""")
    con.executescript(f"""INSERT INTO lab.dim_prod
        SELECT a.product_id, a.category, DATE '{effective_date}', DATE '9999-12-31' FROM incoming a
        LEFT JOIN lab.dim_prod d ON d.product_id = a.product_id AND d.valid_to = DATE '9999-12-31'
        WHERE d.product_id IS NULL""")

count_rows = lambda: con.df("SELECT COUNT(*) AS n FROM lab.dim_prod")["n"][0]
incoming = con.df("""SELECT product_id, category FROM lab.dim_prod
                     WHERE valid_to = DATE '9999-12-31'""")
incoming.loc[incoming["product_id"].isin([7, 8]), "category"] = "Garden"   # two products change
n0 = count_rows()
load_type2(con, incoming, "2026-01-01"); n1 = count_rows()
load_type2(con, incoming, "2026-01-01"); n2 = count_rows()
print("rows before:", n0, "| after one load:", n1, "| after a second:", n2)
```
<!--output-->
```text
rows before: 128 | after one load: 130 | after a second: 130
```

The first pass closes the versions of two products and inserts two new ones (**+2 rows**, from 128 to 130); the second pass finds **nothing to do**: the load is **idempotent**. This is the property that lets you rerun an interrupted load without fear (Chapter 2).

### Solution 1.12

```python
TMP = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"), prefix="workbook01_")
con.executescript("""CREATE TABLE lab.sales_year AS
                     SELECT v.*, d.year FROM dwh.fact_sales v
                     JOIN dwh.dim_date d USING (date_key)""")
ck = con.df("""SELECT channel_key FROM dwh.dim_channel
               WHERE channel = 'Website' AND delivery_mode = 'Home delivery'""")["channel_key"][0]
for key in ["year", "channel_key"]:
    con.executescript(f"COPY lab.sales_year TO '{TMP}/part_{key}' "
                      f"(FORMAT parquet, PARTITION_BY ({key}))")
    plan = con.df(f"""EXPLAIN SELECT SUM(amount_with_tax)
                      FROM read_parquet('{TMP}/part_{key}/*/*.parquet', hive_partitioning = true)
                      WHERE year = 2025 AND channel_key = {ck}""").iloc[0, 1]
    print(f"partitioned by {key}: files opened",
          re.search(r"Scanning Files: (\d+/\d+)", plan).group(1))
assert TMP.startswith(os.environ.get("TMPDIR", "/tmp"))
shutil.rmtree(TMP)
```
<!--output-->
```text
partitioned by year: files opened 1/3
partitioned by channel_key: files opened 1/7
```

The channel here is a pair (sales channel, delivery mode) with seven values: partitioning by channel opens **one file out of seven**; partitioning by year, **one out of three**. The recommendation is to partition by **the column that filters almost every query and whose values grow with time**: the **year** (or, better, the month when the table is large), because you add partitions without rewriting the old ones. Partitioning by channel helps only one specific filter, and every new load would touch all its partitions; leave it to **clustering** to do that job within the partitions. (We filtered on only **one** of the seven channel-mode pairs; a filter on the `Website` channel alone would open three files out of seven.)

## Hints for the applications

A few hints for the "Your turn" parts of the applications.

**Application 1.1 (definition).** **Net of returns** must settle the **period of assignment**: you subtract either the returns **of the period** (return date: simple, but it mixes sales from different periods) or those **of the period's sales** (sale date: more accurate, but the number changes afterward as new returns arrive, and you have to wait before it settles). The **average order value** is computed **per order**, as total amount divided by number of distinct orders, and `dwh.fact_orders` holds it.

**Application 1.2 (dimensions).** Yes, it is a problem if you mix them: surrogate keys have meaning only within the table that created them. Two warehouses that number differently can be joined **only by the natural key** (the code), never by the surrogate key.

**Application 1.3 (checks).** The fifth check applies to **each month**: an annual gap can hide monthly gaps that cancel out. In the book, the largest gap over 36 months is \$0.49.

**Application 1.4 (shipping fees).** Charged to the customer, they are **income**, though rarely counted as sales revenue; they are kept separate. The sign of the net margin therefore depends on the **actual cost** paid to the carrier, which is not in our data. The sheet must name the **finance department** as the owner.

**Application 1.5 (stock).** `SUM(closing_stock)` over the year adds up the same stock 365 times. The stockout rate is computed from the `stockout` indicator (0/1): `SUM(stockout) / COUNT(*)` over the period.

**Application 1.6 (type 2).** The three cities are L (+3.1%), K (−2.8%), and F (−2.0%). They are not the largest: in a city with modest revenue, a few moves weigh heavily in percent. City B, with the largest gap in dollars, is only at +1.2%. This is not an absolute rule: the smallest city, T, shows no gap at all in 2025.

**Application 1.7 (mart).** You store sums because `late_pct` cannot be rolled up: the annual rate is `SUM(late_orders) / SUM(orders)`, not the average of the quarterly rates.
