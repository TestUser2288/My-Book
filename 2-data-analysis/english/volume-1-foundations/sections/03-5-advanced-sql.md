## 3.5 ➕ Going further: advanced SQL

> 🧭 **Supplementary section.** It extends the core path with the notions you meet as soon as you work on a real company database: subqueries, indexes and optimization, views, transactions, triggers and security. Nothing here is needed for the rest of the volume.

### 3.5.1 Subqueries: a query inside a query

A **subquery** is a `SELECT` placed in parentheses inside another one. We have already come across some (the denominator of a percentage in 3.1.7). They have three main uses, depending on what the subquery returns.

**A single value** (a *scalar* subquery), used like a constant in a comparison or a calculation. Which products are more expensive than the catalog's average price?

```sql
SELECT COUNT(*) AS products_above_average,
       (SELECT ROUND(AVG(selling_price), 2) FROM products) AS average_price
FROM products
WHERE selling_price > (SELECT AVG(selling_price) FROM products)
```
<!--output-->
```text
 products_above_average  average_price
                     47          35.88
```

The subquery `(SELECT AVG(selling_price) FROM products)` is evaluated once and replaced with its result: **47 products out of 120** exceed the average price of \$35.88. We could not write `WHERE selling_price > AVG(selling_price)`: an aggregate is not allowed in the `WHERE` (the order of execution of section 3.1.7).

**A list of values** (a list subquery), with `IN`. How many products have led to at least one refund of more than \$100?

```sql
SELECT COUNT(*) AS products_concerned
FROM products
WHERE product_id IN (SELECT l.product_id
                     FROM order_lines l JOIN returns r USING (line_id)
                     WHERE r.refund_amount > 100)
```
<!--output-->
```text
 products_concerned
                 55
```

The subquery returns the list of identifiers of the products concerned, and the outer query keeps only those products: **55 products** (nearly half the catalog) have already had a refund of more than \$100, which is an invitation to look closely at the expensive items.

**A correlated subquery** is a subquery that **depends on the current row** of the outer query: it is "re-evaluated" for each row. It is used for comparisons with the row's group. Which product is the most expensive in each category?

```sql
SELECT p.category, p.product_name, p.selling_price
FROM products p
WHERE p.selling_price = (SELECT MAX(q.selling_price) FROM products q WHERE q.category = p.category)
ORDER BY p.category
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
```

For each product `p`, the subquery looks for the highest price among the products `q` **of the same category** (`q.category = p.category`), and the condition keeps only the products that reach this maximum. The result has six rows, one per category, from the deck chair at \$152.90 for garden to the pencil case at \$21.90 for stationery. This way of writing is correct, but a **ranking with a window function** (section 3.3.3) does the same thing more readably and, on large volumes, often much faster: correlated subqueries are **candidates for rewriting**.

Finally, `EXISTS (subquery)` does not ask **what**, only **whether** there is at least one row. It is the preferred form for presence tests: it stops at the first match found. How many customers have already returned something?

```sql
SELECT COUNT(*) AS customers_with_return
FROM customers c
WHERE EXISTS (SELECT 1
              FROM orders o
              JOIN order_lines l USING (order_id)
              JOIN returns r USING (line_id)
              WHERE o.customer_id = c.customer_id)
```
<!--output-->
```text
 customers_with_return
                  2443
```

**2,443 customers** (out of 6,000) have already sent an item back: about two in five, and even one in two among the 4,806 who have ordered at least once. This proportion will weigh on the returns policy. The `SELECT 1` of the subquery has no importance: only the existence of a row matters. `NOT EXISTS` is its opposite, and it is an anti-join (section 3.2.3).

> ⚠️ **Pitfall: `NOT IN` and missing values.** As soon as the list contains a missing value (`NULL`), `x NOT IN (list)` is never true (its result is false or **unknown**), and the query therefore returns **no rows**. The same query written with `NOT EXISTS` does not have this flaw. When in doubt, prefer `NOT EXISTS`.

### 3.5.2 Indexes and execution plans

When we ask the database for a customer's orders, it can read the table **row by row** to the end (a **full scan**), or consult an **index**, like a reader who looks up a word in the index of a book instead of rereading the whole thing. An index is a sorted structure, maintained by the database, that lets it **find rows without reading everything**. In return, it takes up space and slows writing down a little, since it has to be kept up to date.

The database offers to **explain** the plan it has chosen: `EXPLAIN QUERY PLAN` in SQLite, `EXPLAIN` in PostgreSQL and MySQL. The word `SCAN` signals a full read, `SEARCH` a lookup through an index. Let us write a small function that returns a query's plan, and examine four queries:

```python
def plan(query):
    return [row[3] for row in con.execute("EXPLAIN QUERY PLAN " + query)]

print(plan("SELECT COUNT(*) FROM orders WHERE channel = 'Website'"))
print(plan("SELECT COUNT(*) FROM orders WHERE customer_id = 2"))
print(plan("SELECT COUNT(*) FROM orders WHERE strftime('%Y', order_date) = '2025'"))
print(plan("SELECT COUNT(*) FROM orders WHERE order_date >= '2025-01-01' AND order_date < '2026-01-01'"))
```
<!--output-->
```text
['SCAN orders']
['SEARCH orders USING COVERING INDEX idx_ord_customer (customer_id=?)']
['SCAN orders USING COVERING INDEX idx_ord_date']
['SEARCH orders USING COVERING INDEX idx_ord_date (order_date>? AND order_date<?)']
```

The four plans are instructive. There is no index on `channel`: the first query does a **full scan** of `orders`. The second uses the index on `customer_id` (`SEARCH … INDEX`; the word `COVERING` means that the index alone is enough, without reading the table). The third and the fourth are about the date, which is indexed, **but not in the same way**: when we apply a **function** to the column (`strftime('%Y', order_date)`), the database can no longer make use of the order of the index and has to **go through all of it** (`SCAN`); when we express the same condition as an **interval** (`>= … AND < …`), it does a direct **lookup** (`SEARCH`). Both versions give the same result, but **not with the same effort**. Let us now create an index on `channel` to see the plan change:

```python
con.execute("CREATE INDEX idx_ord_channel ON orders(channel)")
print(plan("SELECT COUNT(*) FROM orders WHERE channel = 'Website'"))
```
<!--output-->
```text
['SEARCH orders USING COVERING INDEX idx_ord_channel (channel=?)']
```

The plan goes from `SCAN` to `SEARCH`, through the new index `idx_ord_channel`. Yet an index is **not always useful**: here, the column contains only three values, and an index really helps only if the condition **isolates few rows** (we say that it is *selective*). Looking for the orders of a single customer out of 6,000 (selective) benefits greatly from it; looking for "all the website orders" (42% of the table), much less.

### 3.5.3 A few optimization rules

On the shop's volumes, all the queries in this chapter answer almost instantly. On millions of rows, a few rules make the difference:

- **Filter early**: put the `WHERE` conditions as close to the tables as possible, to reduce the number of rows before the joins and the aggregates.
- **Select only the useful columns**: avoid `SELECT *`, which carries useless columns around and rules out some fast index access.
- **Do not apply a function to an indexed column** in a `WHERE` (the plan of 3.5.2): express the condition on the raw column.
- **Aggregate before joining** when you can: it is faster **and** it avoids the multiplication of rows (section 3.2.6).
- **Avoid `LIKE '%word'`** (a wildcard at the start): an ordinary index cannot look up "ends with". `LIKE 'word%'`, on the other hand, can use one, depending on the database and its settings (by default, SQLite does not: see application 3.9 in the workbook).
- **Read the plan** before blaming the database: a `SCAN` on a large table in a slow query often points to the missing index.

> 🧭 **In practice.** An analyst does not, as a rule, create the indexes of a production database: that is the role of the team that runs it. But knowing how to **read a plan** lets you make a precise request ("query X reads the whole `orders` table; an index on `channel, order_date` would speed it up"), which database administrators appreciate.

### 3.5.4 Views: giving a query a name

A **view** is a query saved under a name: it behaves like a table, but holds no data of its own; it is recomputed each time it is used. Views are used to **share** a piece of logic ("this is what revenue means") so that all reports compute the same thing, and to **simplify** queries. Let us create a view that puts together the lines, their orders and their products, that is, the join we wrote in 3.2.2:

```sql
CREATE VIEW v_sales AS
SELECT l.line_id, o.order_id, o.order_date, o.channel, o.customer_id,
       p.category, p.product_name, l.quantity, l.amount
FROM order_lines l
JOIN orders o ON o.order_id = l.order_id
JOIN products p ON p.product_id = l.product_id
```

It can then be queried like any table, without rewriting the joins:

```sql
SELECT channel, ROUND(SUM(amount), 0) AS revenue_2025, COUNT(DISTINCT customer_id) AS customers
FROM v_sales
WHERE order_date >= '2025-01-01'
GROUP BY channel
ORDER BY revenue_2025 DESC
```
<!--output-->
```text
channel  revenue_2025  customers
Website      617715.0       2844
   Shop      560974.0       2731
 Social      146074.0       1139
```

The **website** brings in \$617,715 of revenue in 2025, ahead of the **shop** (\$560,974) and **social media** (\$146,074); the three amounts add up to \$1,324,763, that is, the \$1,324,764 of section 3.3 up to rounding. The numbers of customers (2,844, 2,731 and 1,139) **cannot be added up**: the same customer can buy through several channels, and `COUNT(DISTINCT customer_id)` counts each one only once **per channel**. The benefit of the view is **organizational**: if we decide tomorrow to exclude test orders, we correct **the view**, and all the reports are corrected at once. In some databases (PostgreSQL, Oracle), a **materialized view** stores the result and refreshes it on demand: we gain speed, we lose freshness.

> ⚠️ **Pitfall: a view freezes a grain.** `v_sales` has the grain "one order line": counting orders from it requires `COUNT(DISTINCT order_id)`, just as the example counts customers with `COUNT(DISTINCT customer_id)`. Document the grain of each view in a comment.

### 3.5.5 Transactions: all or nothing

A **transaction** groups several operations into an indivisible block: either **all** of them succeed (`COMMIT`), or **none** is applied (`ROLLBACK`). This is the guarantee that prevents, for example, reducing the stock without recording the corresponding order if the machine stops between the two. The properties of a transaction are summed up by the acronym **ACID**: atomicity (all or nothing), consistency (the rules of the database are respected), isolation (two simultaneous transactions do not see each other half done), durability (what has been committed survives a failure). A demonstration on a small stock table:

```python
con.execute("CREATE TABLE demo_stock (product_id INTEGER PRIMARY KEY, quantity INTEGER)")
con.execute("INSERT INTO demo_stock VALUES (1, 10), (2, 5)")
con.commit()
con.execute("UPDATE demo_stock SET quantity = quantity - 3 WHERE product_id = 1")
print("during the transaction:", con.execute("SELECT quantity FROM demo_stock WHERE product_id = 1").fetchone()[0])
con.rollback()
print("after the rollback    :", con.execute("SELECT quantity FROM demo_stock WHERE product_id = 1").fetchone()[0])
```
<!--output-->
```text
during the transaction: 7
after the rollback    : 10
```

During the transaction, the quantity is 7; after the `ROLLBACK`, it is back to 10: the operation never took place. An analyst, who mostly **reads**, rarely meets transactions, but should know that they exist: a number read **in the middle** of a data load can be inconsistent if the database does not isolate reads properly, hence the value of reading the data **after** the nightly jobs have finished.

### 3.5.6 Triggers and stored procedures

A **trigger** is a piece of SQL that the database runs **automatically** when an event occurs (insert, update, delete). It is used to keep an **audit log**: who changed which price, and when. A minimal example: each time a price is changed, a row is added to a log.

```python
con.executescript("""
CREATE TABLE demo_prices (product_id INTEGER PRIMARY KEY, price REAL);
CREATE TABLE demo_log (product_id INTEGER, old_price REAL, new_price REAL);
CREATE TRIGGER trg_price AFTER UPDATE OF price ON demo_prices
BEGIN INSERT INTO demo_log VALUES (OLD.product_id, OLD.price, NEW.price); END;
INSERT INTO demo_prices VALUES (1, 20.0);
UPDATE demo_prices SET price = 22.0 WHERE product_id = 1;""")
print(con.execute("SELECT * FROM demo_log").fetchall())
```
<!--output-->
```text
[(1, 20.0, 22.0)]
```

The log contains one row: product 1, the old price 20, the new one 22. `OLD` and `NEW` refer to the values before and after the change. Triggers have a cost: they make the behavior of the database **less visible** (a change sets off effects that cannot be seen in the query), and they are best kept for auditing and integrity rules.

A **stored procedure** is a program saved **inside** the database, called by its name with parameters. SQLite has none; PostgreSQL, SQL Server, MySQL and Oracle do, each with its own language. Here, as an illustration, is the form of a PostgreSQL function that returns the revenue of a year:

```sql noexec
-- PostgreSQL: not run (SQLite has no stored procedures)
CREATE FUNCTION revenue_for(target_year integer) RETURNS numeric AS $$
  SELECT SUM(l.amount)
  FROM order_lines l JOIN orders o USING (order_id)
  WHERE EXTRACT(YEAR FROM o.order_date) = target_year;
$$ LANGUAGE sql;
-- call: SELECT revenue_for(2025);
```

For an analyst, the benefit is to **reuse** approved logic without copying it; the drawback is that it lives in the database and not in your code repository: make sure it is **documented and versioned**.

### 3.5.7 Security: SQL injection

When an application or a script builds a query **by pasting in text typed by a user**, someone with bad intentions can slip SQL into it. This is **SQL injection**, one of the most widespread and most costly vulnerabilities. Suppose that a form asks "which channel?" and that the script pastes the answer into the query:

```python
user_input = "Website' OR '1'='1"
dangerous = f"SELECT COUNT(*) FROM orders WHERE channel = '{user_input}'"
careful = "SELECT COUNT(*) FROM orders WHERE channel = ?"
print("pasted into the text:", con.execute(dangerous).fetchone()[0])
print("as a parameter      :", con.execute(careful, (user_input,)).fetchone()[0])
```
<!--output-->
```text
pasted into the text: 36395
as a parameter      : 0
```

The booby-trapped input turns the condition into `channel = 'Website' OR '1'='1'`, which is **always true**: the query counts **all** the orders (36,395), although the channel requested does not exist. With a **parameter** (`?`), the database treats the input as a **value** and not as SQL, and finds 0 orders, which is the right answer. The rule is absolute: **never build a query by concatenating external data**; use parameterized queries. In the same spirit, analysts are given a **read-only** account limited to the tables they need (the principle of least privilege): a typo must not be able to erase a table.

```sql hide
DROP VIEW v_sales;
DROP TABLE demo_stock;
DROP TABLE demo_log;
DROP TABLE demo_prices;
DROP INDEX idx_ord_channel
```

> ✅ **Key takeaways.**
> - A **subquery** returns a value, a list, or is used to test existence (`EXISTS`); correlated subqueries can often be rewritten with a window function. Prefer `NOT EXISTS` to `NOT IN`.
> - An **index** speeds up **selective** lookups; a function applied to an indexed column keeps it from being used. `EXPLAIN` shows the plan: `SCAN` (read everything) or `SEARCH` (through an index).
> - A **view** names a query so that everyone computes the same thing; a **transaction** is an all-or-nothing block; a **trigger** reacts automatically to an event.
> - **Never paste** user input into a query: use **parameters**.

> 📒 **Practice.** Workbook, chapter 3: application 3.9 (indexes and execution plans), exercise 3.14.
