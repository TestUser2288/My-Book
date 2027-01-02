## 1.4 ➕ Going further: dimensional modeling

> 🧭 Optional section. It answers a question the core path leaves open: **what becomes of a dimension when its attributes change?** It then presents the bus matrix and data marts, which organize a warehouse as it grows.

```python hide
import os, sys
import numpy as np
import pandas as pd
sys.path.insert(0, "build")
import tools_ch01 as O

D = os.environ["DATA"]
con.executescript(f"CREATE TABLE src.customer_history AS SELECT * FROM read_csv_auto('{D}/ch01-customer-history.csv')")
con.executescript(f"CREATE TABLE src.product_history AS SELECT * FROM read_csv_auto('{D}/ch01-product-history.csv')")
```

### 1.4.1 When attributes change

A customer moves. A product changes category. A supplier is bought out. The dimension has one row per customer, per product, per supplier: **what should be done with the old value?** The question is not technical: it decides what history will say.

Here is a customer of the shop who changed cities during the period, as described by this chapter's **simulated** history (about 10% of customers move, and 8 products are reclassified on July 1, 2024):

```sql
SELECT customer_id, city, start_date, end_date, current FROM src.customer_history
WHERE customer_id = 32
ORDER BY start_date;
```
<!--output-->
```text
 customer_id   city start_date   end_date  current
          32 City B 2018-01-17 2024-11-12        0
          32 City I 2024-11-13 9999-12-31        1
```

This customer placed three orders before moving and two after. If we keep only the **current** city, the purchases made before the move will be credited to the new city: the revenue of City I will include purchases **made by a resident of City B**. That is a wrong number **without a single wrong piece of data**.

### 1.4.2 Three classic treatments

These choices are called **slowly changing dimensions** (SCD). Three are the most common.

- **Type 1: overwrite.** The new value replaces the old one. Simple, no history: the old city is lost. Suitable for **corrections** (a typo in a name) and for attributes whose history does not matter.
- **Type 2: add a row.** You **keep** the old row, **close** it (end date), and **add** a new row, with its own surrogate key and its validity period. Each fact points to the **version valid at the time it happened**. This is the treatment that preserves history.
- **Type 3: add a column.** The old value is kept in a column alongside (`category`, `previous_category`). The history is limited to **one** change, but the queries stay simple: useful for comparing "before" and "after" a single reclassification.

| | Type 1 | Type 2 | Type 3 |
|---|---|---|---|
| **Old value** | lost | kept (closed row) | kept (one column) |
| **How many changes** | — | as many as you like | only one |
| **Size of the dimension** | constant | **grows** | constant |
| **Old facts see…** | the current value | the value **of their time** | the current value (or the previous one) |
| **Choose it for** | corrections | **historical analysis** | before/after comparison of a reclassification |

Other types exist (type 0 never changes; type 6 combines 1, 2, and 3). The point to remember is that **the choice is made attribute by attribute, with the users**, by asking them: "When this customer moves, should yesterday's purchases stay in the old city?" The answer is a business rule, not a technical preference.

Type 3 for our eight reclassified products (the first four):

```sql
SELECT product_id, MAX(category) FILTER (WHERE current = 1) AS category,
       MAX(category) FILTER (WHERE current = 0) AS previous_category
FROM src.product_history GROUP BY 1 HAVING COUNT(*) > 1 ORDER BY 1 LIMIT 4;
```
<!--output-->
```text
 product_id category previous_category
          3 Cookware              Home
          5 Cookware            Garden
         11 Cookware             Décor
         27     Home            Garden
```

### 1.4.3 Type 2 in SQL

A type 2 dimension has **one row per version**. The surrogate key identifies the version (no longer the customer); the natural key `customer_id` is repeated; two dates give the validity period.

```sql
CREATE TABLE dwh.dim_customer_hist AS
SELECT row_number() OVER (ORDER BY customer_id, start_date) AS customer_hist_key,
       customer_id, city,
       CAST(start_date AS DATE) AS valid_from, CAST(end_date AS DATE) AS valid_to,
       current = 1 AS is_current
FROM src.customer_history;
```

The **end date of the current versions** is set to a distant date (December 31, 9999) rather than left empty: period comparisons (`BETWEEN`) then work with no special treatment. The most important thing is to **attach each fact to the right version**. At load time, you join the fact to the version whose period **contains the date of the sale**:

```sql
CREATE TABLE dwh.fact_sales_hist AS
SELECT v.line_id, v.date_key, v.amount_with_tax, h.customer_hist_key
FROM dwh.fact_sales v
JOIN dwh.dim_customer c USING (customer_key)
JOIN dwh.dim_date d USING (date_key)
JOIN dwh.dim_customer_hist h
  ON h.customer_id = c.customer_id AND d.date BETWEEN h.valid_from AND h.valid_to;
```

A join on a **period** is dangerous: if two versions **overlap**, the sale is counted **twice**; if there is a **gap**, it **disappears**. Both can be checked:

```sql
SELECT (SELECT COUNT(*) FROM dwh.dim_customer_hist a JOIN dwh.dim_customer_hist b
        ON a.customer_id = b.customer_id AND a.valid_from < b.valid_from
        AND a.valid_to >= b.valid_from) AS overlaps,
       (SELECT COUNT(*) FROM dwh.dim_customer_hist a JOIN dwh.dim_customer_hist b
        ON a.customer_id = b.customer_id AND NOT a.is_current AND b.is_current
        AND b.valid_from <> a.valid_to + 1) AS gaps,
       (SELECT COUNT(*) FROM dwh.fact_sales)
        - (SELECT COUNT(*) FROM dwh.fact_sales_hist) AS line_diff,
       (SELECT ROUND(SUM(amount_with_tax) - (SELECT SUM(amount_with_tax)
        FROM dwh.fact_sales_hist), 2) FROM dwh.fact_sales) AS revenue_diff;
```
<!--output-->
```text
 overlaps  gaps  line_diff  revenue_diff
        0     0          0           0.0
```

No overlap, no gap, **same lines and same revenue**: the historized table neither loses nor duplicates anything. It remains to see **what this changes**. For 2024, here is revenue by city according to the **current** city (type 1) and according to the city **on the date of purchase** (type 2), for the cities where the gap is largest:

```sql
WITH t1 AS (SELECT c.city, SUM(v.amount_with_tax) AS revenue FROM dwh.fact_sales v
            JOIN dwh.dim_customer c USING (customer_key) JOIN dwh.dim_date d USING (date_key)
            WHERE d.year = 2024 GROUP BY 1),
     t2 AS (SELECT h.city, SUM(v.amount_with_tax) AS revenue FROM dwh.fact_sales_hist v
            JOIN dwh.dim_customer_hist h USING (customer_hist_key)
            JOIN dwh.dim_date d USING (date_key)
            WHERE d.year = 2024 GROUP BY 1)
SELECT city, ROUND(t1.revenue) AS type1, ROUND(t2.revenue) AS type2,
       ROUND(100 * (t1.revenue / t2.revenue - 1), 1) AS gap_pct
FROM t1 JOIN t2 USING (city) ORDER BY ABS(t1.revenue - t2.revenue) DESC LIMIT 5;
```
<!--output-->
```text
  city    type1    type2  gap_pct
City A 160981.0 152103.0      5.8
City K  38162.0  42106.0     -9.4
City F  76959.0  79282.0     -2.9
City C 119335.0 121602.0     -1.9
City H  69830.0  71607.0     -2.5
```

![A customer who moves: with type 1 (top), the whole history is credited to the current city; with type 2 (bottom), each purchase joins the version valid on that day.](figures/ch01-scd2.png)

```python hide
O.fig_scd2()
```
<!--output-->
```text
figure: ch01-scd2.png
```

The gaps range from 2% to 9%. City A, the most populous, has received customers who moved there: type 1 credits it with **5.8%** too much revenue in 2024. The smaller City K has lost some: type 1 credits it with **9.4%** less than it really made. The total, however, is **identical**: only the **breakdown** changes. That is the nature of this mistake: a series by city that looks right, a correct total, and a **distorted** geographic analysis.

```python hide
t = con.df("""WITH t1 AS (SELECT c.city, SUM(v.amount_with_tax) AS type1 FROM dwh.fact_sales v JOIN dwh.dim_customer c USING (customer_key) JOIN dwh.dim_date d USING (date_key) WHERE d.year = 2024 GROUP BY 1),
                   t2 AS (SELECT h.city, SUM(v.amount_with_tax) AS type2 FROM dwh.fact_sales_hist v JOIN dwh.dim_customer_hist h USING (customer_hist_key) JOIN dwh.dim_date d USING (date_key) WHERE d.year = 2024 GROUP BY 1)
              SELECT * FROM t1 JOIN t2 USING (city)""").set_index("city")
ca = t.loc["City A"]
assert round(100 * (ca["type1"] / ca["type2"] - 1), 1) == 5.8 and abs(t["type1"].sum() - t["type2"].sum()) < 1e-6
O.fig_scd_effect(t.reindex((t["type1"] - t["type2"]).abs().sort_values(ascending=False).index[:8]))
```
<!--output-->
```text
figure: ch01-scd-effect.png
```

![2024 revenue by city, depending on whether you keep each customer's current city (type 1) or the city at the time of purchase (type 2), for the eight cities where the gap is largest.](figures/ch01-scd-effect.png)

The same mechanism applies to **products**. The eight reclassifications of July 1, 2024 change revenue **by category** in the first half of 2024: with the current category (type 1), sales are credited to categories where they were not yet being made.

```sql
CREATE TABLE dwh.dim_product_hist AS
SELECT row_number() OVER (ORDER BY product_id, start_date) AS product_hist_key,
       product_id, category,
       CAST(start_date AS DATE) AS valid_from, CAST(end_date AS DATE) AS valid_to
FROM src.product_history;
```

```sql
WITH t1 AS (SELECT p.category, SUM(v.amount_before_tax) AS revenue FROM dwh.fact_sales v
            JOIN dwh.dim_product p USING (product_key) JOIN dwh.dim_date d USING (date_key)
            WHERE d.date BETWEEN '2024-01-01' AND '2024-06-30' GROUP BY 1),
     t2 AS (SELECT h.category, SUM(v.amount_before_tax) AS revenue FROM dwh.fact_sales v
            JOIN dwh.dim_product p USING (product_key) JOIN dwh.dim_date d USING (date_key)
            JOIN dwh.dim_product_hist h
              ON h.product_id = p.product_id AND d.date BETWEEN h.valid_from AND h.valid_to
            WHERE d.date BETWEEN '2024-01-01' AND '2024-06-30' GROUP BY 1)
SELECT category, ROUND(t1.revenue) AS type1, ROUND(t2.revenue) AS type2,
       ROUND(100 * (t1.revenue / t2.revenue - 1), 1) AS gap_pct
FROM t1 JOIN t2 USING (category) ORDER BY category;
```
<!--output-->
```text
  category    type1    type2  gap_pct
      Bath  42306.0  43410.0     -2.5
  Cookware  84027.0  63874.0     31.6
     Décor  82928.0  86271.0     -3.9
    Garden 104218.0 125416.0    -16.9
      Home 102136.0  97760.0      4.5
Stationery  19687.0  18572.0      6.0
```

In the first half of 2024, with the current category, cookware looks **32% larger** than it was and the garden **17% smaller**: three of the eight reclassified products moved to cookware (one came from home, one from the garden, one from décor). A reclassification does not change the shop's revenue, but it **moves** money from one category to another: someone who reads "décor went down" must know whether it is a commercial fact or **a change of filing**. Write it in the dimension's documentation.

### 1.4.4 Loading a type 2 dimension

At load time, you receive a daily **snapshot** of the source ("here are the products as they are today"). You have to compare it with the dimension, **close** the versions that have changed, and **add** the new ones. A small example, on three existing products and one new product, fits in two statements:

```sql hide
CREATE TABLE dwh.demo_dim AS
SELECT product_id, category, DATE '2023-01-01' AS valid_from, DATE '9999-12-31' AS valid_to
FROM src.products WHERE product_id IN (1, 2, 3);
CREATE TABLE dwh.demo_incoming AS
SELECT 1 AS product_id, 'Cookware' AS category UNION ALL SELECT 2, 'Garden'
UNION ALL SELECT 3, 'Cookware' UNION ALL SELECT 121, 'Home';
```

First statement: **close** the current versions whose attribute has changed (here product 2, which moved from cookware to garden); second: **insert** a current version for every product that no longer has one (the closed product, and product 121, which is new).

```sql
UPDATE dwh.demo_dim d SET valid_to = DATE '2025-06-30'
FROM dwh.demo_incoming a
WHERE a.product_id = d.product_id AND d.valid_to = DATE '9999-12-31' AND a.category <> d.category;

INSERT INTO dwh.demo_dim
SELECT a.product_id, a.category, DATE '2025-07-01', DATE '9999-12-31'
FROM dwh.demo_incoming a
LEFT JOIN dwh.demo_dim d ON d.product_id = a.product_id AND d.valid_to = DATE '9999-12-31'
WHERE d.product_id IS NULL;

SELECT * FROM dwh.demo_dim ORDER BY product_id, valid_from;
```
<!--output-->
```text
 product_id category valid_from   valid_to
          1 Cookware 2023-01-01 9999-12-31
          2 Cookware 2023-01-01 2025-06-30
          2   Garden 2025-07-01 9999-12-31
          3 Cookware 2023-01-01 9999-12-31
        121     Home 2025-07-01 9999-12-31
```

Product 2 now has two rows (the old one closed on June 30, the new one opened on July 1), product 121 has one, and products 1 and 3, **unchanged, have not moved**. This algorithm has a precious property: you can **rerun it safely**. If the load is interrupted and then run again, the second pass finds **nothing to close and nothing to add**. This is called **idempotence**: it is the central quality of a reliable load, which Chapter 2 develops. (If the attribute can be empty, write `IS DISTINCT FROM` instead of `<>`: with `<>`, a comparison with `NULL` is never true, and the change would go unnoticed.)

```python hide
n1 = con.df("SELECT COUNT(*) AS n FROM dwh.demo_dim")["n"][0]
con.executescript("""UPDATE dwh.demo_dim d SET valid_to = DATE '2025-06-30' FROM dwh.demo_incoming a WHERE a.product_id = d.product_id AND d.valid_to = DATE '9999-12-31' AND a.category <> d.category;
INSERT INTO dwh.demo_dim SELECT a.product_id, a.category, DATE '2025-07-01', DATE '9999-12-31' FROM dwh.demo_incoming a LEFT JOIN dwh.demo_dim d ON d.product_id = a.product_id AND d.valid_to = DATE '9999-12-31' WHERE d.product_id IS NULL""")
assert n1 == 5 and con.df("SELECT COUNT(*) AS n FROM dwh.demo_dim")["n"][0] == 5
```

> ⚠️ **Pitfall: historizing what changes all the time.** An attribute that changes often (the "customer's number of purchases", a score recomputed every day) would give, with type 2, **one new row per customer and per day**: for our 6,000 customers, more than two million rows a year, for a dimension that should have 6,000. Such values **do not belong in a dimension**: store them in a **fact** (a periodic snapshot) or in a **mini-dimension** of a few bands ("0-2 purchases", "3-9", "10 and over"). Use type 2 only on attributes that change **rarely** and whose history **serves** an analysis.

### 1.4.5 Bus matrix and data marts

When the warehouse has several fact tables, you need an **overall plan**. The **bus matrix** crosses the **processes** you measure, in rows, with the **dimensions** they use, in columns. A blue cell with a dot means "this fact uses this dimension".

![The shop's bus matrix: the rows are the fact tables, the columns the conformed dimensions. A column filled on several rows is a shared dimension.](figures/ch01-bus.png)

```python hide
O.fig_bus()
```
<!--output-->
```text
figure: ch01-bus.png
```

It serves three purposes. It shows **which dimensions to build first**: the date, the product, and the channel are used by most of the facts, so **their definition must be shared** and approved once. It shows which **comparisons are possible**: two processes can be compared ("return rate by category") if they share a conformed dimension. Finally, it serves as a **roadmap**: you build the warehouse process by process, reusing the dimensions, rather than all at once.

**Data marts** are the layer the users consume. A mart takes a part of the warehouse, **tailored to one topic and one audience**:

- the **sales** mart for the sales team (revenue, margin, by category, channel, month);
- the **logistics** mart for the delivery manager (delivery times, late deliveries, by carrier and by month);
- the **finance** mart for the accountant (monthly revenue before tax, to be reconciled with the accounts).

A mart can be a **table** (computed at load time, fast to read) or a **view** (a saved query, always up to date). Here is one of each:

```sql
CREATE SCHEMA mart;
CREATE TABLE mart.monthly_revenue AS
SELECT d.year_month, p.category, ch.channel, SUM(v.amount_before_tax) AS revenue_before_tax,
       SUM(v.amount_before_tax - v.purchase_cost) AS margin_before_tax, SUM(v.quantity) AS units
FROM dwh.fact_sales v JOIN dwh.dim_date d USING (date_key)
JOIN dwh.dim_product p USING (product_key) JOIN dwh.dim_channel ch USING (channel_key)
GROUP BY ALL;
```

```sql
CREATE VIEW mart.carrier_service AS
SELECT d.year_month, t.carrier, COUNT(*) AS orders, SUM(f.late) AS late_orders,
       SUM(f.total_days) AS sum_of_days
FROM dwh.fact_deliveries f JOIN dwh.dim_date d ON d.date_key = f.order_date_key
JOIN dwh.dim_carrier t USING (carrier_key)
GROUP BY ALL;
```

Notice that the logistics mart stores **sums and counts** (`late_orders`, `sum_of_days`, `orders`), never a rate or an average: a dashboard that groups the months into quarters will thus be able to **recompute** the right rate, following the rule of 1.3.2. A mart never contains a number that cannot be **aggregated again**.

Like the star, the sales mart reconciles with the accounts: the check is the same, made **from the mart**.

```sql
WITH m AS (SELECT year_month AS month, SUM(revenue_before_tax) AS revenue
           FROM mart.monthly_revenue GROUP BY 1)
SELECT COUNT(*) AS months, ROUND(MAX(ABS(m.revenue - i.revenue_before_tax)), 2) AS largest_gap
FROM m JOIN src.income_statement i ON i.month = m.month;
```
<!--output-->
```text
 months  largest_gap
     36         0.49
```

> 💡 **Intuition.** The warehouse is the **kitchen**, the marts are the **plates**: each audience gets what it can digest, prepared with the same ingredients. If every department runs its own kitchen from the sources (**independent** marts, each with its own definitions), you are back exactly where the chapter began: four revenues.

> ⚠️ **Pitfall: silos.** Marts that do not share conformed dimensions end up contradicting one another. The bus matrix is the guardrail: every new dimension is entered in it **before** it is created, to make sure it does not already exist under another name.

> ✅ **Key takeaways.**
> - When an attribute changes, choose **per attribute**: **type 1** (overwrite: corrections), **type 2** (new row and validity period: history), **type 3** ("previous" column: a single change).
> - With type 2, each fact joins the **version valid on its date**; check that there are no **overlaps** and no **gaps**, and that the total does not move.
> - A type 2 load **closes, then inserts**, and must be **idempotent** (rerunning it changes nothing). Do not historize what changes every day.
> - The **bus matrix** organizes the warehouse (conformed dimensions); **data marts** serve each audience, with sums and counts rather than rates.

> 📒 **Practice.** Workbook, chapter 1: application 1.6 and exercises 1.10 and 1.11.
