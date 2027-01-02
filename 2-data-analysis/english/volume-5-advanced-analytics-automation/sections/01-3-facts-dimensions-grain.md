## 1.3 Facts, dimensions, and grain

Drawing a star is easy. **Drawing it right** means answering, for each fact table, a question that is too often dodged: **what exactly does one row represent?** This section sets out the rule of the **grain**, tells apart the measures you can add up from those you cannot, settles the case of shipping fees, presents three types of fact tables, and shows the most expensive trap in analysis: **joining two fact tables to each other**.

```python hide
import os, sys
import numpy as np
import pandas as pd
sys.path.insert(0, "build")
import tools_ch01 as O

for t in ["dim_carrier", "fact_stock", "fact_returns"]:
    con.executescript(O.sql_for(t))
```

### 1.3.1 Declaring the grain

The **grain** of a fact table is the sentence that completes "**one row = …**". For `fact_sales`, it is "one order line": one product, in one order, with its quantity. You write it **before** choosing the dimensions and the measures, because everything follows from it:

- the usable **dimensions** are those that have **a single value** at this grain (an order line has one product and one date, not two);
- the **measures** are those that make sense **at this grain** (the quantity of a line, not the number of parcels of an order);
- and the grain can be **tested**: if the natural key is unique, the declaration holds.

The test is a query, which you **keep** among the checks of the load (Chapter 2):

```sql
SELECT COUNT(*) AS line_count, COUNT(DISTINCT line_id) AS distinct_ids,
       COUNT(DISTINCT order_id) AS orders, COUNT(DISTINCT date_key) AS days
FROM dwh.fact_sales;
```
<!--output-->
```text
 line_count  distinct_ids  orders  days
      83905         83905   36395  1096
```

There are as many rows as distinct identifiers: the grain holds. The 83,905 lines belong to 36,395 orders, placed over 1,096 days.

![The same sales at three grains: from the order line to the order, then to the day. You can aggregate to a coarser grain, never the other way around.](figures/ch01-grain.png)

```python hide
g = con.df("SELECT COUNT(*) AS l, COUNT(DISTINCT order_id) AS o, COUNT(DISTINCT date_key) AS d FROM dwh.fact_sales").iloc[0]
O.fig_grain((int(g["l"]), int(g["o"]), int(g["d"])))
assert (int(g["l"]), int(g["o"]), int(g["d"])) == (83905, 36395, 1096)
```
<!--output-->
```text
figure: ch01-grain.png
```

> 💡 **Intuition.** Choosing the grain means choosing **the level of detail you will keep forever**. A grain that is too fine costs space; a grain that is too coarse **rules questions out** ("which product sold best on Saturdays?" is impossible if you kept only the daily totals). **When in doubt, take the finest grain the source provides.**

> ⚠️ **Pitfall: mixing two grains in one table.** A table that contains both order lines and order totals counts twice everything it adds up. **One grain per fact table, without exception.**

### 1.3.2 Additive, semi-additive, and non-additive measures

Not all measures add up in the same way, and getting this wrong is one of the most common mistakes.

- An **additive** measure can be added **along every dimension**: the amount of a sale, the quantity. The month's revenue is the sum over the days, the products, the channels.
- A **semi-additive** measure can be added along **some** dimensions, not all: **stock** adds up from one product to another (the store's total stock), **but not from one day to the next** (Monday's stock and Tuesday's are largely the **same** items).
- A **non-additive** measure cannot be added along **any** dimension: a **unit price**, a **discount percentage**, a **rate**. You store its **components** (the numerator and the denominator) and recompute the ratio on demand.

An example of a semi-additive measure: the stock of one product, day after day, in the `fact_stock` table (one row per product and per day).

```sql
SELECT SUM(closing_stock) AS sum_of_days, ROUND(AVG(closing_stock), 1) AS average,
       MAX(closing_stock) FILTER (WHERE date_key = 20251231) AS end_of_december
FROM dwh.fact_stock JOIN dwh.dim_product USING (product_key)
WHERE product_id = 42;
```
<!--output-->
```text
 sum_of_days  average  end_of_december
       10837     29.7               57
```

Adding up the 365 days gives "10,837 items" for a product that has **57 on the shelf** at the end of the year: the number is meaningless. Two aggregations are valid: the **average** over the period (29.7 items on average) or the **value on a date** (57 on December 31). What is true of stock is true of any **balance**: cash, outstanding loans, number of active customers.

A non-additive measure: the **average price**. The average of the six categories' average prices is **not** the average price of all the items sold, because the categories do not carry the same number of items:

```sql
WITH c AS (SELECT p.category, SUM(v.amount_with_tax) / SUM(v.quantity) AS average_price,
                  SUM(v.quantity) AS q
           FROM dwh.fact_sales v JOIN dwh.dim_product p USING (product_key) GROUP BY 1)
SELECT ROUND(AVG(average_price), 2) AS average_of_averages,
       ROUND(SUM(average_price * q) / SUM(q), 2) AS overall_average_price
FROM c;
```
<!--output-->
```text
 average_of_averages  overall_average_price
               35.11                  36.23
```

The first number gives the same weight to a category of small items (stationery, \$10 per item) and to a category of large ones (the garden, \$54); the second is the **true** average price (total money divided by total items). This is why `fact_sales` keeps `quantity` and `amount_with_tax`: from these **components**, any ratio can be rebuilt correctly. (`unit_price` and `discount_pct` are kept for studying discounts; they are never added up.)

| Measure | Example in the shop | Additive? | How to aggregate it |
|---|-----|---|------|
| quantity sold | `quantity` | yes | sum |
| line amount | `amount_with_tax`, `amount_before_tax` | yes | sum |
| purchase cost of the line | `purchase_cost` | yes | sum (margin = difference of two sums) |
| unit price | `unit_price` | **no** | sum(amount) / sum(quantity) |
| discount percentage | `discount_pct` | **no** | 1 − sum(amount) / sum(unit price × quantity) |
| closing stock | `closing_stock` | **semi** | sum across products; average or last value over time |
| late indicator (0/1) | `late` | yes, **but** | the rate is sum(late) / number of deliveries |
| number of orders | `COUNT(DISTINCT order_id)` | **no** | recount at every grouping (see 1.3.5) |

> ✅ **A design rule.** Store **additive** measures in the fact table (amounts, quantities, 0/1 indicators). Any ratio, rate, or average is **computed on demand** from sums. That way a dashboard that groups by month, by category, or by channel always works from **the same components**, whatever the grouping.

### 1.3.3 Header measures: the case of shipping fees

An order has **one** shipping fee and several lines. Where should this measure go? This is exactly the trap that gave the IT colleague a wrong number. If you copy the shipping fee onto **each row** of `fact_sales`, any sum counts it as many times as there are lines.

The right solution is to create a **second fact table** at the grain of the order:

```sql
CREATE TABLE dwh.fact_orders AS
SELECT o.order_id, to_date_key(o.order_date) AS date_key, k.customer_key, ch.channel_key,
       pr.promo_key, COUNT(*) AS line_count, SUM(l.amount) AS amount_with_tax,
       MAX(o.shipping_fee) AS shipping_fee
FROM src.orders o JOIN src.order_lines l USING (order_id)
JOIN dwh.dim_customer k ON k.customer_id = o.customer_id
JOIN dwh.dim_channel ch ON ch.channel = o.channel AND ch.delivery_mode = o.delivery_mode
JOIN dwh.dim_promotion pr ON pr.promo_code = COALESCE(o.promo_code, 'No code')
GROUP BY ALL;
```

The table has one row per order (`GROUP BY ALL` groups by every column that is not an aggregate). The grain is **declared** (one order), and shipping fees are **additive** there. Let us see the gap between the two ways of counting them, over the three years:

```sql
SELECT (SELECT ROUND(SUM(shipping_fee), 1) FROM dwh.fact_orders) AS true_shipping_fees,
       (SELECT ROUND(SUM(o.shipping_fee), 1) FROM src.orders o
        JOIN src.order_lines l USING (order_id)) AS repeated_shipping_fees;
```
<!--output-->
```text
 true_shipping_fees  repeated_shipping_fees
            46084.6                 75458.3
```

The "repeated" version is **64% too high** (\$75,458 instead of \$46,085), and nothing in the query warns you.

What if you **really need** shipping fees at the line level (for example to compute a margin by product net of delivery fees)? You **allocate** them: each line receives a share, proportional to its amount, **and the sum of the shares must match the total**.

```sql
SELECT ROUND(SUM(o.shipping_fee * v.amount_with_tax / o.amount_with_tax), 1) AS allocated_total,
       ROUND((SELECT SUM(shipping_fee) FROM dwh.fact_orders), 1) AS orders_total
FROM dwh.fact_sales v JOIN dwh.fact_orders o ON o.order_id = v.order_id;
```
<!--output-->
```text
 allocated_total  orders_total
         46084.6       46084.6
```

The allocation is a **business rule** (in proportion to the amount, the quantity, the weight…), not a fact: it must be **written down, approved, and kept** separately, and its check ("the sum of the shares equals the total") is part of the load.

> ⚠️ **Pitfall: header measures.** Anything that is described **once per document** (shipping fees, order-level discount, deposit, number of parcels) and copied onto the lines is a double count waiting to happen. Three solutions, in order of preference: a fact table **at its own grain**; a checked **allocation**; not storing it on the line.

### 1.3.4 Three types of fact tables

Depending on what you measure, the fact table takes one of three forms.

![Three types of fact tables: transaction (one row per event), periodic snapshot (one row per entity and per period), accumulating snapshot (one row per process, completed as the milestones go by).](figures/ch01-fact-types.png)

```python hide
O.fig_fact_types()
```
<!--output-->
```text
figure: ch01-fact-types.png
```

- **The transaction table** has one row per **event**, at the moment it happens: a sale, a return, a payment. It is the simplest and the most common; `fact_sales` is one.
- **The periodic snapshot** has one row per **entity and per period**, whether or not anything happens: the stock of each product every day (`fact_stock`), the balance of each account every month. It lets you answer "what was the state on a given day?", which a transaction table gives only at the price of a recalculation.
- **The accumulating snapshot** has one row per **process** with a beginning, an end, and **milestones**: a delivery (order, shipment, delivery). The row is created when the order is placed, then **updated** at each milestone. Its measures are **durations between milestones**.

Let us build the accumulating snapshot of the shop's deliveries: **three dates** (three keys to the same date dimension) and the durations, computed once.

```sql
CREATE TABLE dwh.fact_deliveries AS
SELECT l.order_id, ch.channel_key, t.carrier_key,
       to_date_key(l.order_date) AS order_date_key,
       to_date_key(l.ship_date) AS ship_date_key,
       to_date_key(l.delivery_date) AS delivery_date_key,
       date_diff('day', l.order_date, l.ship_date) AS prep_days,
       date_diff('day', l.ship_date, l.delivery_date) AS transit_days,
       date_diff('day', l.order_date, l.delivery_date) AS total_days,
       l.promised_days, l.late, l.damaged
FROM src.deliveries l
JOIN dwh.dim_channel ch ON ch.channel = l.channel AND ch.delivery_mode = l.delivery_mode
JOIN dwh.dim_carrier t ON t.carrier = l.carrier;
```

The three date keys make the date a "**role-playing dimension**": the **same** date dimension serves the order, the shipment, and the delivery. You join it up to **three times**, under three aliases, depending on the question. Mind its range: ours stops on December 31, 2025, whereas 224 deliveries arrive in January 2026; an inner join on the delivery date would lose them. In a real warehouse, the date dimension is extended a few years ahead.

The accumulating snapshot can also tell **where each process stands** on a given date: a milestone counts as "reached" on a date only if it falls on or before it. In our data, every delivery is complete; going back in time to December 29, 2025, we rebuild what we would have seen that day:

```sql
SELECT CASE WHEN delivery_date_key <= 20251229 THEN '3 delivered'
            WHEN ship_date_key <= 20251229 THEN '2 shipped, in transit'
            ELSE '1 ordered, not shipped' END AS status, COUNT(*) AS orders
FROM dwh.fact_deliveries WHERE order_date_key <= 20251229
GROUP BY 1 ORDER BY 1;
```
<!--output-->
```text
                status  orders
1 ordered, not shipped      67
 2 shipped, in transit     168
           3 delivered   19127
```

Finally, the point of this table: the **durations** aggregate cleanly by carrier (we find the result of Volume III, section 11.1.3, again: Carrier C is the slowest and the least punctual).

```sql
SELECT t.carrier, COUNT(*) AS orders, ROUND(AVG(total_days), 2) AS average_days,
       ROUND(100 * AVG(late), 1) AS late_pct
FROM dwh.fact_deliveries f JOIN dwh.dim_carrier t USING (carrier_key)
GROUP BY 1 ORDER BY 1;
```
<!--output-->
```text
  carrier  orders  average_days  late_pct
Carrier A    8734          5.21      16.0
Carrier B    6915          5.82      26.6
Carrier C    3771          6.68      51.0
```

The "late rate" here is the **mean of a 0/1 indicator**: you store the 0/1 (additive), and the percentage comes from dividing the sum by the number of rows. And rates are not to be "averaged": the simple average of the three rates is 31.2%, whereas the overall rate, weighted by each carrier's number of orders, is 26.6%.

```python hide
tt = con.df("SELECT carrier_key, AVG(late) AS rate, COUNT(*) AS n FROM dwh.fact_deliveries GROUP BY 1")
assert round(100 * tt["rate"].mean(), 1) == 31.2 and round(100 * (tt["rate"] * tt["n"]).sum() / tt["n"].sum(), 1) == 26.6
assert con.df("SELECT COUNT(*) AS n FROM dwh.fact_deliveries WHERE delivery_date_key > 20251231")["n"][0] == 224
```

| Type | One row = | Updates | Example | Answers… |
|---|---|---|---|---|
| **Transaction** | an event | never (rows are added) | sale, return | "how much, when, to whom?" |
| **Periodic snapshot** | an entity × a period | never (a period is added) | daily stock | "what was the state on that date?" |
| **Accumulating snapshot** | a process with milestones | **yes**, at each milestone | delivery | "how long between the steps?" |

### 1.3.5 Dimensions: keys, hierarchies, roles, unknown values

A good dimension is **wide** (many descriptive attributes to group and filter by), **readable** ("Loyalty card" rather than `1`), and **stable** (it is not rebuilt for every question). A few notions complete what we have seen.

- **Hierarchies.** A dimension often contains nested levels: day → month → quarter → year for the date; product → category for the products. They let you **drill down** (from the year to the months) or **roll up** in the analysis without a new table.
- **Degenerate dimension.** An identifier that has **no attributes** (here `order_id`) stays **in the fact table**: it is used to group rows (find all the lines of an order) without creating an empty dimension.
- **Junk dimension.** A few indicators with few distinct values (sales channel, delivery mode) are combined into **one** dimension, such as `dim_channel` (7 rows).
- **Natural key and surrogate key.** The shop has **120 product identifiers for 60 names** (section 1.1.2). The dimension has one row per **identifier**: grouping by name amounts to **merging two products**, and that is a business choice, not an accident of a join.
- **Unknown value.** A fact can arrive **before** its dimension (a sale to a customer created at the checkout but not loaded yet). If those rows are lost in the join, revenue is **wrong without an error**. The rule: the load assigns key **0** ("unknown") and the row is kept, then **corrected later** when the dimension is completed.

Let us simulate the incident on a copy of the dimension from which we arbitrarily remove one customer in fifty:

```sql hide
CREATE TABLE dwh.dim_customer_incomplete AS SELECT * FROM dwh.dim_customer WHERE customer_key = 0 OR customer_key % 50 <> 0;
```

```sql
SELECT 'inner join' AS method, COUNT(*) AS line_count,
       ROUND(SUM(v.amount_with_tax)) AS revenue_with_tax
FROM dwh.fact_sales v JOIN dwh.dim_customer_incomplete k USING (customer_key)
UNION ALL
SELECT 'outer join (unknown = 0)', COUNT(*), ROUND(SUM(v.amount_with_tax))
FROM dwh.fact_sales v LEFT JOIN dwh.dim_customer_incomplete k USING (customer_key);
```
<!--output-->
```text
                  method  line_count  revenue_with_tax
              inner join       82334         3586636.0
outer join (unknown = 0)       83905         3653157.0
```

With the inner join, **1,571 lines and \$66,521 of revenue silently disappear** (1.8%); the outer join keeps them, and the load attaches them to the "unknown" customer by replacing the empty key with 0 (`COALESCE`, exercise 1.8). A simple check, to be placed in every load: **the total of the fact table must equal that of the source** (we did this in 1.2.2).

One last point, about **identifiers**: a **number of orders** does not add up. An order that contains products from two categories is counted **in each category**.

```sql
SELECT SUM(n) AS sum_of_categories, (SELECT COUNT(DISTINCT order_id) FROM dwh.fact_sales
       WHERE date_key BETWEEN 20250101 AND 20251231) AS distinct_orders
FROM (SELECT p.category, COUNT(DISTINCT v.order_id) AS n
      FROM dwh.fact_sales v JOIN dwh.dim_product p USING (product_key)
      WHERE v.date_key BETWEEN 20250101 AND 20251231 GROUP BY 1);
```
<!--output-->
```text
 sum_of_categories  distinct_orders
             25163            12946
```

The sum of the orders by category (25,163) is almost twice the number of **distinct** orders (12,946). So you do not store "the number of orders" as a measure: you **recount** the distinct identifiers at every grouping.

### 1.3.6 Several facts, conformed dimensions, and the fan-out trap

A shop has several processes (sales, returns, deliveries, stock), and therefore **several fact tables**. They **meet** through **common** dimensions: the same `dim_date`, the same `dim_product`, the same `dim_channel`. These are called **conformed dimensions**: defined **once**, with the same keys and the same attributes, and used everywhere. This is what lets you say "the return rate by category": the category of the sales and that of the returns are **the same column**.

The temptation is then to **join the two fact tables directly** on the common dimension. **This is the most expensive mistake in analysis.** Here is what joining `fact_sales` and `fact_returns` on the product gives for 2025 revenue:

```sql
SELECT p.category, ROUND(SUM(v.amount_before_tax)) AS wrong_revenue
FROM dwh.fact_sales v
JOIN dwh.fact_returns r ON r.product_key = v.product_key
JOIN dwh.dim_product p ON p.product_key = v.product_key
JOIN dwh.dim_date d ON d.date_key = v.date_key
WHERE d.year = 2025 GROUP BY 1 ORDER BY 1;
```
<!--output-->
```text
  category  wrong_revenue
      Bath      3608814.0
  Cookware     11152068.0
     Décor     12339746.0
    Garden     18045451.0
      Home     11936142.0
Stationery      1818971.0
```

Garden revenue jumps from \$295 thousand to **\$18 million**. Each sale has been duplicated **as many times as the product has returns**: the join builds the Cartesian product, product by product. The query looks correct, runs without an error, and gives an absurd result; a **slightly** wrong one (a factor of 1.3) would go unnoticed.

The rule is to **never join two fact tables to each other**. You **aggregate each one** to the common level (here the product), **then** join the results: this is called **drilling across**. (The join of `fact_sales` and `fact_orders` in 1.3.3 was safe: `order_id` is **unique** in `fact_orders`, so no sales line is duplicated, and the shipping fees were allocated.)

```sql
WITH v AS (SELECT product_key, SUM(amount_before_tax) AS revenue FROM dwh.fact_sales
           JOIN dwh.dim_date USING (date_key) WHERE year = 2025 GROUP BY 1),
     r AS (SELECT product_key, SUM(refund_amount) / 1.2 AS refunds FROM dwh.fact_returns
           JOIN dwh.dim_date USING (date_key) WHERE year = 2025 GROUP BY 1)
SELECT p.category, ROUND(SUM(revenue)) AS revenue, ROUND(SUM(COALESCE(refunds, 0))) AS refunds,
       ROUND(100 * SUM(COALESCE(refunds, 0)) / SUM(revenue), 1) AS rate_pct
FROM v LEFT JOIN r USING (product_key) JOIN dwh.dim_product p USING (product_key)
GROUP BY 1 ORDER BY 1;
```
<!--output-->
```text
  category  revenue  refunds  rate_pct
      Bath  97926.0   6201.0       6.3
  Cookware 194427.0  12160.0       6.3
     Décor 215619.0  13292.0       6.2
    Garden 294962.0  20023.0       6.8
      Home 253845.0  15287.0       6.0
Stationery  47191.0   2776.0       5.9
```

The numbers are now consistent: revenue by category is that of 1.2, and the return rate lies between 5.9% and 6.8%, whatever the category. (The 2025 returns are compared with the 2025 sales; some of them concern sales from late 2024, so the rate is approximate.) We used an **outer join** (`LEFT JOIN`) so as not to lose a product without returns: the same mistake of silent loss, in another form.

> ⚠️ **Pitfall: the fan-out.** Joining two fact tables on a common dimension **multiplies** the rows (each row of one is paired with all the rows of the other that share its key). Symptom: a total that **grows** after a join. Check: compare the total before and after. Cure: **aggregate first, join afterward**.

> 🧭 **In practice: five questions before creating a fact table.**
> 1. Which **process** does it measure (selling, returning, delivering, stocking)?
> 2. What is its **grain** ("one row = …")? Can you **test** it?
> 3. Which **dimensions** have **a single value** at this grain, and which ones are **conformed** with the other facts?
> 4. Which **measures**, and are they **additive** (if not: which components should be stored)?
> 5. Which **type** is it (transaction, periodic snapshot, accumulating snapshot), and how do you **check** it (row counts, totals, unknown keys)?

> ✅ **Key takeaways.**
> - **One grain per fact table**, declared in a sentence ("one row = …") and **tested**.
> - Store **additive** measures; rates, prices, and percentages are recomputed from **sums**; a **balance** (stock) does not add up over time.
> - A **header** measure (shipping fees) is not copied onto the lines: use a table at its own grain, or a checked allocation.
> - Three types: **transaction**, **periodic snapshot**, **accumulating snapshot** (milestones, role-playing date dimension).
> - An **unknown value** (key 0) rather than a lost row; **conformed dimensions** to compare processes; **never a join between two facts**: aggregate first, join afterward.

> 📒 **Practice.** Workbook, chapter 1: applications 1.4 and 1.5, exercises 1.5 to 1.9.
