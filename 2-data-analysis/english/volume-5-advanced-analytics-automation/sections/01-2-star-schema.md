## 1.2 Star schema

The **star** schema is the shape almost every analytical warehouse takes. The idea is simple: in the center, **what you measure** (sales); around it, **the points of view** from which you want to look at it (by date, by customer, by product). This section builds one for the shop, **in SQL**, queries it, and **checks** it against the accounts.

```python hide
import os, sys
import numpy as np
import pandas as pd
sys.path.insert(0, "build")
import tools_ch01 as O
```

### 1.2.1 A fact table in the center, dimensions around it

Take six sales lines, as you would find them in a flat spreadsheet:

| line | date | customer | city | product | category | amount |
|---|---|---|---|---|---|---|
| 1 | Jan 3 | Cust. 17 | City B | Bowl modern | Cookware | 19.90 |
| 2 | Jan 3 | Cust. 17 | City B | Throw classic | Home | 45.00 |
| 3 | Jan 3 | Cust. 52 | City A | Bowl modern | Cookware | 19.90 |
| 4 | Jan 4 | Cust. 17 | City B | Bowl modern | Cookware | 19.90 |
| 5 | Jan 4 | Cust. 80 | City A | Throw classic | Home | 45.00 |
| 6 | Jan 5 | Cust. 52 | City A | Throw classic | Home | 45.00 |

Three columns (`city`, `product`, `category`) **repeat** descriptions. If a category is renamed, thousands of rows have to be corrected. So we separate **what is measured** from **what describes**:

| **fact_sales** | date_key | customer_key | product_key | amount |
|---|---|---|---|---|
| 1 | 20250103 | 17 | 1 | 19.90 |
| 2 | 20250103 | 17 | 2 | 45.00 |
| 3 | 20250103 | 52 | 1 | 19.90 |
| … | … | … | … | … |

| **dim_product** | product_key | name | category |
|---|---|---|---|
| | 1 | Bowl modern | Cookware |
| | 2 | Throw classic | Home |

The first of these two tables is the **fact table**: one row per measured event, numeric **measures** (the amount), and **keys** that point to the dimensions. The small tables around it are the **dimensions**: one row per customer, per product, per day, with descriptive attributes. Drawn around the fact table, they form a **star**.

> 💡 **Intuition.** An analytical question almost always has the form "**measure** by **dimension**": *revenue* by *category* and by *month*. The star schema stores the data **the way the question is asked**: the measure in the center, the "by"s around it.

### 1.2.2 Building the shop's star

We are going to create, in the `dwh` schema, five dimensions and one fact table. Let us start with the **date dimension**, which exists in no source: we **make** it, one row per day, with the attributes the analyses need (year, quarter, month, weekend).

```sql
CREATE SCHEMA dwh;
CREATE MACRO to_date_key(d) AS CAST(strftime(CAST(d AS DATE), '%Y%m%d') AS INTEGER);
CREATE TABLE dwh.dim_date AS
SELECT to_date_key(d) AS date_key, CAST(d AS DATE) AS date,
       year(d) AS year, quarter(d) AS quarter, month(d) AS month,
       strftime(d, '%Y-%m') AS year_month, isodow(d) AS weekday, isodow(d) >= 6 AS is_weekend
FROM generate_series(DATE '2023-01-01', DATE '2025-12-31', INTERVAL 1 DAY) AS t(d);
```

The day of the week runs from 1 (Monday) to 7 (Sunday): that is how `isodow` numbers them, and the shop's weeks start on Monday. The key of the dimension is a **readable integer** (`20250103` for January 3, 2025): the small SQL function `to_date_key`, defined just before, computes it from any date, so that the **same rule** serves the dimension and all the fact tables.

Then the **product dimension**, copied from the source, with a **surrogate key** (`product_key`) and an **"unknown"** row with key 0:

```sql
CREATE TABLE dwh.dim_product AS
SELECT 0 AS product_key, -1 AS product_id, 'unknown' AS product_name,
       'unknown' AS category, 'unknown' AS supplier, NULL AS list_price
UNION ALL
SELECT row_number() OVER (ORDER BY product_id), product_id, product_name,
       category, supplier, selling_price
FROM src.products;
```

Three choices deserve an explanation.

- **The surrogate key** (`product_key`) is an integer with **no business meaning**, created by the warehouse. The source's identifier (`product_id`) stays in the table as the **natural key**, but **the facts never point to it**: if the source reuses an identifier one day, or if two sources meet, the warehouse is not disturbed; and, as we will see in 1.4, one natural key may correspond to **several versions** of a product.
- **The "unknown" row** (key 0) receives the sales whose product does not exist (yet) in the dimension. Without it, those sales would **disappear** from an inner join, and revenue would be wrong with nothing to flag it (section 1.3.5).
- **The customer, channel, and promotion dimensions** are built the same way (see the workbook). The **channel** dimension combines two columns of the order (the sales channel and the delivery mode) in a single row: it is a *junk dimension*, which avoids multiplying small tables.

```sql hide
CREATE TABLE dwh.dim_customer AS
SELECT 0 AS customer_key, -1 AS customer_id, 'unknown' AS city, 'unknown' AS acquisition_channel, 'unknown' AS loyalty_card, NULL AS signup_year, 'unknown' AS age_band
UNION ALL
SELECT row_number() OVER (ORDER BY customer_id), customer_id, city, acquisition_channel, CASE WHEN loyalty_card = 1 THEN 'Loyalty card' ELSE 'No card' END, year(signup_date),
       CASE WHEN 2025 - birth_year < 30 THEN 'under 30' WHEN 2025 - birth_year < 45 THEN '30-44' WHEN 2025 - birth_year < 60 THEN '45-59' ELSE '60 and over' END
FROM src.customers;
CREATE TABLE dwh.dim_channel AS
SELECT row_number() OVER (ORDER BY channel, delivery_mode) AS channel_key, channel, delivery_mode FROM (SELECT DISTINCT channel, delivery_mode FROM src.orders);
CREATE TABLE dwh.dim_promotion AS
SELECT 1 AS promo_key, 'No code' AS promo_code, 'No promotion' AS promo_family
UNION ALL SELECT 2, 'SALE', 'Seasonal' UNION ALL SELECT 3, 'LOYALTY', 'Retention' UNION ALL SELECT 4, 'HELLO', 'Acquisition';
```

Finally, the **fact table**. The **grain** (what one row represents) is declared first: **one order line**. Each row receives the keys of the five dimensions, its measures as the source gives them, and two measures **computed once and for all**: the amount before tax and the purchase cost. None of them is **rounded**: you round on display, never in storage (see below).

```sql
CREATE TABLE dwh.fact_sales AS
SELECT l.line_id, l.order_id,
       to_date_key(o.order_date) AS date_key,
       k.customer_key, p.product_key, ch.channel_key, pr.promo_key,
       l.quantity, l.unit_price, l.discount_pct,
       l.amount AS amount_with_tax, l.amount / 1.2 AS amount_before_tax,
       l.quantity * sp.purchase_cost AS purchase_cost
FROM src.order_lines l
JOIN src.orders o USING (order_id)
JOIN src.products sp USING (product_id)
JOIN dwh.dim_customer k ON k.customer_id = o.customer_id
JOIN dwh.dim_product p ON p.product_id = l.product_id
JOIN dwh.dim_channel ch ON ch.channel = o.channel AND ch.delivery_mode = o.delivery_mode
JOIN dwh.dim_promotion pr ON pr.promo_code = COALESCE(o.promo_code, 'No code');
```

The fact table must have **the same number of rows as the source**: nothing lost, nothing duplicated. This is the first check, and it is systematic:

```sql
SELECT (SELECT COUNT(*) FROM src.order_lines) AS source,
       (SELECT COUNT(*) FROM dwh.fact_sales) AS warehouse,
       (SELECT ROUND(SUM(amount), 2) FROM src.order_lines) AS source_with_tax,
       (SELECT ROUND(SUM(amount_with_tax), 2) FROM dwh.fact_sales) AS warehouse_with_tax;
```
<!--output-->
```text
 source  warehouse  source_with_tax  warehouse_with_tax
  83905      83905       3653157.28          3653157.28
```

```python hide
ref = O.build_star(O.open_db(os.environ["DATA"]))
for t in ["dim_product", "dim_customer", "dim_channel", "dim_promotion", "dim_date", "fact_sales"]:
    a, b = con.df(f"SELECT * FROM dwh.{t} ORDER BY 1"), ref.df(f"SELECT * FROM dwh.{t} ORDER BY 1")
    assert a.equals(b), t
print("the book's SQL produces exactly the reference tables of build/tools_ch01.py")
```
<!--output-->
```text
the book's SQL produces exactly the reference tables of build/tools_ch01.py
```

The product dimension, with its "unknown" row, looks like this:

```sql
SELECT product_key, product_id, product_name, category FROM dwh.dim_product
ORDER BY product_key LIMIT 4;
```
<!--output-->
```text
 product_key  product_id    product_name category
           0          -1         unknown  unknown
           1           1 Saucepan nordic Cookware
           2           2   Skillet matte Cookware
           3           3     Bowl modern Cookware
```

Here is the complete star we have just built:

![The shop's star schema: the fact table fact_sales in the center, five dimensions around it. The keys (date_key, customer_key, product_key, channel_key, promo_key) are surrogate keys.](figures/ch01-star.png)

```python hide
O.fig_star()
```
<!--output-->
```text
figure: ch01-star.png
```

> ⚠️ **Pitfall: putting natural keys in the fact table.** If `fact_sales` contained `product_id` instead of `product_key`, the first reuse of an identifier or the first merger of two sources would break **all the historical joins** with no visible error. Always join on the **surrogate key**.

### 1.2.3 Querying the star, and checking it

An analytical question is now **always asked the same way**: a join of the fact table with the useful dimensions, a filter, a grouping. Revenue before tax by category, in January 2025:

```sql
SELECT p.category, ROUND(SUM(v.amount_before_tax)) AS revenue_before_tax
FROM dwh.fact_sales v
JOIN dwh.dim_date d USING (date_key)
JOIN dwh.dim_product p USING (product_key)
WHERE d.year_month = '2025-01'
GROUP BY 1 ORDER BY 1;
```
<!--output-->
```text
  category  revenue_before_tax
      Bath              9013.0
  Cookware             16229.0
     Décor             16377.0
    Garden              6213.0
      Home             23040.0
Stationery              3444.0
```

What do we gain over the same question asked of the operational database? **Honestly, not fewer joins**: the query on the source also involves three tables (lines, orders, products). The gain lies elsewhere:

- the date attributes (**quarter, month, weekend**) are **already there**, written **once**, instead of being recomputed by every query with its own small variation (does the week start on Monday or on Sunday?);
- the **amount before tax** is a column, not a division by 1.2 copied into forty queries (and forgotten in the forty-first);
- the joins are **all of the same type** (fact to dimension, on an integer key): you cannot duplicate rows by picking the wrong key;
- all the dashboards and all the reports **speak of the same column**: that is the answer to the owner's question.

Still, we do not trust a result because it looks plausible. First cross-check: does **pandas, starting from the original files**, find the same 216 numbers (36 months × 6 categories)?

```python hide-code
order_dates = pd.read_csv(os.environ["DATA"] + "/orders.csv", usecols=["order_id", "order_date"])
lines = pd.read_csv(os.environ["DATA"] + "/order_lines.csv")
prod = pd.read_csv(os.environ["DATA"] + "/products.csv", usecols=["product_id", "category"])
x = lines.merge(order_dates, on="order_id").merge(prod, on="product_id")
x["month"] = x["order_date"].str[:7]
pd_rev = (x.groupby(["month", "category"])["amount"].sum() / 1.2).rename("pandas")
star_rev = con.df("""SELECT d.year_month AS month, p.category, SUM(v.amount_before_tax) AS star FROM dwh.fact_sales v
                     JOIN dwh.dim_date d USING (date_key) JOIN dwh.dim_product p USING (product_key) GROUP BY 1, 2""").set_index(["month", "category"])["star"]
both = pd.concat([pd_rev, star_rev], axis=1)
gap = (both["pandas"] - both["star"]).abs().max()
print(f"{len(both)} month x category cells compared; largest absolute gap: ${gap:.2f}")
assert len(both) == 216 and gap < 1e-6
```
<!--output-->
```text
216 month x category cells compared; largest absolute gap: $0.00
```

What gap remains is only floating-point noise: the two tools find **the same 216 numbers**. Second check, more demanding: **the accounts**. The shop's monthly income statement gives a revenue before tax, rounded to the dollar. Does the star match it?

```sql
WITH s AS (SELECT d.year_month AS month, SUM(v.amount_before_tax) AS revenue
           FROM dwh.fact_sales v JOIN dwh.dim_date d USING (date_key) GROUP BY 1)
SELECT COUNT(*) AS months, ROUND(MAX(ABS(s.revenue - i.revenue_before_tax)), 2) AS largest_gap,
       ROUND(SUM(s.revenue) - SUM(i.revenue_before_tax), 2) AS total_gap
FROM s JOIN src.income_statement i ON i.month = s.month;
```
<!--output-->
```text
 months  largest_gap  total_gap
     36         0.49      -0.27
```

Over the **thirty-six months**, the largest gap is less than one dollar: it is the accounts' rounding to the dollar. This is called a **reconciliation**: a warehouse deserves trust only if it matches a number that another, independent source establishes. We will come back to this check in Chapter 2 (where it becomes a step of the load) and in Chapter 4 (management reporting).

```python hide
rounded = con.df("""WITH s AS (SELECT d.year_month AS month, SUM(ROUND(v.amount_with_tax / 1.2, 2)) AS revenue FROM dwh.fact_sales v JOIN dwh.dim_date d USING (date_key) GROUP BY 1)
                SELECT MAX(ABS(s.revenue - i.revenue_before_tax)) AS m FROM s JOIN src.income_statement i ON i.month = s.month""")["m"][0]
exact = con.df("""WITH s AS (SELECT d.year_month AS month, SUM(v.amount_before_tax) AS revenue FROM dwh.fact_sales v JOIN dwh.dim_date d USING (date_key) GROUP BY 1)
                SELECT MAX(ABS(s.revenue - i.revenue_before_tax)) AS m FROM s JOIN src.income_statement i ON i.month = s.month""")["m"][0]
assert round(rounded, 2) == 2.80 and round(exact, 2) == 0.49
```

> ⚠️ **Pitfall: rounding in storage.** We kept `amount_before_tax` **unrounded**. Had we rounded each line to two decimals, the largest gap with the accounts would have risen from **\$0.49** to **\$2.80** in a month: the shop's amounts with tax are often in tenths of a dollar, dividing them by 1.2 often lands on decimals such as 0.91666…, and rounding up adds on average slightly more (0.33 cents) than rounding down removes (0.26 cents). Over 80,000 lines, these small gaps **do not quite cancel out**. The rule: **store** with full precision (decimal or floating-point type), **round on display**.

Here is the result of the query "revenue by category and by month" over three years, read from the star:

![Monthly revenue before tax by category, 2023-2025, read from the star: a year-end peak in every category except the garden, which peaks in summer.](figures/ch01-revenue-category.png)

```python hide
pv = con.df("""SELECT d.year_month, p.category, SUM(v.amount_before_tax) AS revenue FROM dwh.fact_sales v
               JOIN dwh.dim_date d USING (date_key) JOIN dwh.dim_product p USING (product_key) GROUP BY 1, 2""").pivot(index="year_month", columns="category", values="revenue")
O.fig_revenue_by_category(pv[["Garden", "Home", "Décor", "Cookware", "Bath", "Stationery"]])
```
<!--output-->
```text
figure: ch01-revenue-category.png
```

### 1.2.4 The snowflake: normalizing a dimension

In a star, the dimensions are **flat**: the product dimension holds the name, the category, and the supplier in the same table, with repetitions (the category "Cookware" is written twenty times). You can instead **normalize** the dimension by splitting it, for example by isolating the categories in their own table. You then get a **snowflake schema**.

![Star (left) and snowflake (right): the snowflake normalizes the product dimension into a table of categories, at the cost of one more join.](figures/ch01-snowflake.png)

```python hide
O.fig_snowflake()
```
<!--output-->
```text
figure: ch01-snowflake.png
```

To group the categories into **families** (a grouping defined here for the example), the snowflake creates a table of categories; the product dimension keeps only its key:

```sql
CREATE TABLE dwh.dim_category AS
SELECT row_number() OVER (ORDER BY category) AS category_key, category,
       CASE WHEN category = 'Garden' THEN 'Exterior'
            WHEN category IN ('Cookware', 'Home', 'Décor') THEN 'Interior'
            ELSE 'Leisure and wellness' END AS family
FROM (SELECT DISTINCT category FROM src.products);
CREATE VIEW dwh.dim_product_snowflake AS
SELECT p.product_key, p.product_name, c.category_key
FROM dwh.dim_product p LEFT JOIN dwh.dim_category c USING (category);
```

Revenue by family now requires **one more join** (fact, product, category), but gives the same total:

```sql
SELECT c.family, ROUND(SUM(v.amount_before_tax)) AS revenue_before_tax
FROM dwh.fact_sales v
JOIN dwh.dim_product_snowflake p USING (product_key)
JOIN dwh.dim_category c USING (category_key)
GROUP BY 1 ORDER BY 1;
```
<!--output-->
```text
              family  revenue_before_tax
            Exterior            808650.0
            Interior           1833406.0
Leisure and wellness            402242.0
```

When should you prefer one or the other?

| | Star | Snowflake |
|---|---|---|
| **Joins per query** | as few as possible | one more per level |
| **Redundancy** | yes (repeated text) | no |
| **Readability for the analyst** | one table per "point of view" | several tables to know |
| **Updating a label** | changed in the dimension, in one statement | the same, in a smaller table |
| **When to choose it** | **by default**, especially with dashboard tools | a huge and very hierarchical dimension, or a subdimension **shared** by several dimensions |

With columnar engines, which compress repeated text very well (section 1.5), the space saved by the snowflake is **negligible**; the star's **simplicity** almost always wins.

> 🧭 **In practice: star by default.** Start from a star. Normalize a dimension only if you can name the reason (a subdimension common to several dimensions, for example a table of cities used by both the customers and the stores).

### 1.2.5 What the star makes easier, and what it costs

The star makes three things easier: the **queries** (the same form every time), the **tools** (a dashboard connects to it directly; the "data model" of Volume IV, section 2.1, is exactly a star), and **governance** (one column, one definition, one owner).

It has a cost. The **dimensions** are **denormalized**, and therefore redundant; they have to be **rebuilt** when the source changes; and every new question that needs a new attribute ("the day of the week of the delivery") means **modeling** it first. This discipline is the price of numbers that no longer diverge. For a small shop, the calculation is quickly done: the whole star fits in memory, is rebuilt in a moment, and **closes** the debate over "which number is the right one?"

> ✅ **Key takeaways.**
> - The **star**: a **fact** table (measures + keys) in the center, **dimensions** (descriptions) around it. Questions are written "measure by dimension".
> - Always join on **surrogate keys**; an **"unknown"** row (key 0) avoids losing sales; the **date dimension** is one you make yourself.
> - **Check**: same row counts and same totals as the source, same result with a second tool (pandas), same number as the **accounts** (reconciliation).
> - The **snowflake** normalizes a dimension; start from a star and normalize only for a precise reason.

> 📒 **Practice.** Workbook, chapter 1: applications 1.2 and 1.3, exercises 1.2 to 1.4.
