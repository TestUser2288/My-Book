## 3.6 ➕ Going further: PostgreSQL, MySQL, SQL Server, Oracle

> 🧭 **Supplementary section.** The SQL you have learned is a **standardized** language, but every vendor has added its own habits. An analyst often changes company, project or data warehouse: this section gives you a map of the main differences, so that you know what to check before copying a query from one system to another.
>
> **Honesty.** Only SQLite (and DuckDB, an engine close to PostgreSQL) is installed on the machine that produced this book. **The PostgreSQL, MySQL, SQL Server and Oracle examples are therefore not run**, and flagged as such. We compared them with the vendors' documentation in January 2027; the details vary with the version, so **always check the documentation of your product.**

### 3.6.1 One standard, several dialects

The SQL language has been standardized since 1986 (by ANSI, then by ISO in 1987), and the standard has grown in stages (explicit joins, recursive queries, window functions, temporal types...). In practice, each system follows the standard **in its own way**: it never implements all of it, and it adds its own functions. What you have learned in this chapter (`SELECT … FROM … WHERE … GROUP BY`, joins, `CASE`, `COALESCE`, window functions, CTEs) works, **apart from a few details**, in all four systems; what differs is mostly everything that touches **dates**, **text**, **limiting rows** and **types**.

| System | Where you meet it | Features to know |
|----------|----------------|------------------------------|
| **PostgreSQL** | free database, very widely used for analysis and warehouses | close to the standard; rich types (dates, arrays, JSON); `ILIKE`; `DISTINCT ON`; `GENERATE_SERIES` |
| **MySQL** (and MariaDB) | websites, applications | window functions and CTEs only since version 8 (10.2 for MariaDB); no `FULL JOIN`; historically permissive behavior |
| **SQL Server** | companies using the Microsoft ecosystem | **T-SQL** dialect: `TOP n`, square brackets around names, `+` to concatenate, `GETDATE()`, `DATEADD` |
| **Oracle** | large companies, banks, insurers | `FETCH FIRST`, dummy table `DUAL` (optional since 23ai, now called 26ai), `NVL`, `SYSDATE`; an empty string is treated as `NULL` |
| **SQLite** | embedded applications, working files (this chapter) | flexible typing; no stored procedures; only one write at a time |

### 3.6.2 The correspondence table

Here are the differences an analyst meets most often, one row per need. Outside the SQLite column, they come from the **documentation**, not from a run: test them on your version.

| Need | SQLite | PostgreSQL | MySQL | SQL Server | Oracle |
|------------|----------------|----------------------|-----------------|------------------|----------------|
| Limit to n rows | `LIMIT n` | `LIMIT n` | `LIMIT n` | `SELECT TOP n …` | `FETCH FIRST n ROWS ONLY` |
| Concatenate text | `a \|\| b` | `a \|\| b` | `CONCAT(a, b)` | `a + b` or `CONCAT` (`\|\|` since 2025) | `a \|\| b` |
| Today's date | `date('now')` | `CURRENT_DATE` | `CURDATE()` | `CAST(GETDATE() AS date)` | `TRUNC(SYSDATE)` |
| Year of a date | `strftime('%Y', d)` (text) | `EXTRACT(YEAR FROM d)` | `YEAR(d)` | `YEAR(d)` | `EXTRACT(YEAR FROM d)` |
| First day of the month | `strftime('%Y-%m-01', d)` | `DATE_TRUNC('month', d)` | `DATE_FORMAT(d, '%Y-%m-01')` | `DATETRUNC(month, d)` (since 2022) | `TRUNC(d, 'MM')` |
| Add 7 days | `date(d, '+7 day')` | `d + INTERVAL '7 days'` | `DATE_ADD(d, INTERVAL 7 DAY)` | `DATEADD(day, 7, d)` | `d + 7` |
| Case-insensitive text | `LIKE` (ignores case for ASCII) | `ILIKE` | `LIKE` (by default; depends on the collation) | `LIKE` (depends on the collation) | `LOWER(a) LIKE …` (`LIKE` is case-sensitive) |
| Quoted name | `"name"` | `"name"` | `` `name` `` | `[name]` or `"name"` | `"name"` |
| `7 / 2` | `3` | `3` | `3.5` | `3` | `3.5` |
| `FULL JOIN` | yes (≥ 3.39) | yes | **no** | yes | yes |
| `JOIN … USING` | yes | yes | yes | **no** (write `ON`) | yes (without an alias in front of the column) |
| `EXCEPT` | yes | yes | yes (≥ 8.0.31) | yes | `MINUS` (`EXCEPT` since 21c) |
| Recursive CTE | `WITH RECURSIVE` | `WITH RECURSIVE` | `WITH RECURSIVE` | `WITH` alone | `WITH` alone |
| Series of numbers or dates | recursive CTE | `GENERATE_SERIES` | recursive CTE | recursive CTE (`GENERATE_SERIES` since 2022, numbers only) | `CONNECT BY LEVEL` |
| Column neither grouped nor aggregated | tolerated | refused (unless it depends on a declared primary key) | refused by default | refused | refused |

(The *collation* is the setting that decides how a database compares and sorts text.) Four points deserve a comment. **Integer division** first: the same `7 / 2` is 3 or 3.5 depending on the system, which is exactly the trap of section 3.1.9, with one more reason to **force the decimal type** (`7 / 2.0`) to be portable. Next, Oracle's **empty string**, which it treats as `NULL`: `promo_code = ''` is never true there, and the difference between "empty" and "missing" that we saw in 3.1.8 disappears. Then, in PostgreSQL, `DATE_TRUNC` and `d + INTERVAL '7 days'` return a **date with a time** (midnight), even when `d` is a plain date: add `::date` to get a date back. Finally, **subqueries in the `FROM`** (sections 3.2.7 and 3.3.3): SQLite and Oracle accept them without a name, but MySQL, SQL Server and PostgreSQL before version 16 require an alias after the parenthesis, `FROM (SELECT …) AS t`.

### 3.6.3 The same queries, elsewhere

Let us take two queries from this chapter and write them in other dialects. The **five most expensive items** (section 3.1.4):

```sql noexec
-- SQL Server: not run
SELECT TOP 5 product_name, category, selling_price FROM products ORDER BY selling_price DESC;

-- Oracle: not run
SELECT product_name, category, selling_price FROM products ORDER BY selling_price DESC FETCH FIRST 5 ROWS ONLY;

-- MySQL and PostgreSQL: same as SQLite (LIMIT 5)
```

The **number of orders per month** (section 3.1.5), where the difference in the handling of dates shows:

```sql noexec
-- PostgreSQL: not run
SELECT DATE_TRUNC('month', order_date) AS month, COUNT(*) AS order_count
FROM orders WHERE order_date >= DATE '2025-07-01' GROUP BY 1 ORDER BY 1;
```

In SQL Server, we would have to replace `DATE_TRUNC` with `DATEFROMPARTS(YEAR(order_date), MONTH(order_date), 1)` (or, since the 2022 version, with `DATETRUNC(month, order_date)`) and **repeat this expression** in the `GROUP BY`: this system does not accept the alias there, a consequence of the order of execution studied in 3.1.7 (the alias does not exist yet at the grouping step); PostgreSQL and MySQL, and Oracle since 23ai, accept it out of tolerance. Finally, the logic of a **left join that looks for what is missing** is written identically in all four systems: it is the portable core of the language.

### 3.6.4 DuckDB: a dialect close to PostgreSQL, that we can run

Since we do not have a PostgreSQL server at hand, we use **DuckDB** to show a few constructions of this dialect. DuckDB is an analytical engine that runs inside your session, like SQLite, but whose syntax is very close to that of PostgreSQL; it can read **CSV files directly**. Let us connect it to our files:

```python
import duckdb
DATA_DIR = os.environ["DATA"]
dk = duckdb.connect()
dk.sql(f"CREATE VIEW orders AS SELECT * FROM read_csv('{DATA_DIR}/orders.csv', header=true)")
dk.sql(f"CREATE VIEW products AS SELECT * FROM read_csv('{DATA_DIR}/products.csv')")
print(dk.sql("SELECT channel, COUNT(*) AS n FROM orders GROUP BY channel ORDER BY n DESC").df().to_string(index=False))
```
<!--output-->
```text
channel     n
   Shop 16975
Website 15463
 Social  3957
```

The count by channel is identical to the one obtained with SQLite (16,975, 15,463 and 3,957 orders): the **same result**, from another engine, and from the original files rather than the database. One more check. Let us look at three functions of the PostgreSQL dialect: `DATE_TRUNC` (start of a period), `ILIKE` (case-insensitive search) and `GENERATE_SERIES` (a series of dates).

```python
print(dk.sql("SELECT date_trunc('month', order_date) AS month, COUNT(*) AS n FROM orders WHERE order_date >= DATE '2025-11-01' GROUP BY 1 ORDER BY 1").df().to_string(index=False))
print(dk.sql("SELECT product_name, selling_price FROM products WHERE product_name ILIKE 'candle%' ORDER BY selling_price LIMIT 3").df().to_string(index=False))
print(dk.sql("SELECT * FROM generate_series(DATE '2025-01-01', DATE '2025-01-03', INTERVAL 1 DAY) AS t(day)").df().to_string(index=False))
```
<!--output-->
```text
     month    n
2025-11-01 1509
2025-12-01 1853
          product_name  selling_price
         Candle nordic           16.9
Candle scented compact           27.9
         Candle nordic           28.9
       day
2025-01-01
2025-01-02
2025-01-03
```

`DATE_TRUNC('month', …)` brings each date back to the first day of its month (we find again 1,509 orders in November and 1,853 in December); `ILIKE` finds the candles **whatever the case** (whereas `LIKE 'candle%'`, without the capital letter, would find nothing in PostgreSQL or in DuckDB); `GENERATE_SERIES` produces in one line the calendar we built with a recursive CTE in 3.4.5. DuckDB even offers shortcuts that PostgreSQL does not have, such as `QUALIFY`, which filters on the result of a window function without going through an outer query:

```python
print(dk.sql("""SELECT category, product_name, selling_price FROM products
                QUALIFY ROW_NUMBER() OVER (PARTITION BY category ORDER BY selling_price DESC) = 1
                ORDER BY category""").df().to_string(index=False))
print(dk.sql("SELECT 7 / 2 AS division, 7 // 2 AS integer_division").df().to_string(index=False))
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
 division  integer_division
      3.5                 3
```

The first result gives the most expensive product of each category again, as in 3.5.1 but in **a single query** without a subquery. The second illustrates the difference in division: DuckDB returns **3.5** for `7 / 2` (it reserves `//` for integer division), whereas SQLite returns 3. One SQL text, two results: exactly the kind of trap this chapter protects you from.

### 3.6.5 Writing portable SQL

If your query has to run on several systems, or if you will be changing databases within a year, a few rules limit the damage:

- **Stay in the core of the language**: `CASE`, `COALESCE`, `CAST`, explicit joins, `GROUP BY`, CTEs, window functions. These constructions are everywhere.
- **Isolate the dialect functions** (dates, text) in **a single step** (a CTE or a view): the day you change systems, you correct only one place.
- **Force the types**: `CAST(x AS DECIMAL(12, 2))`, `100.0 * a / b`, so that divisions give the same result everywhere.
- **Write dates in ISO format** `YYYY-MM-DD`, the least ambiguous one, with the `DATE` keyword where it exists (PostgreSQL, MySQL, Oracle); SQL Server does not have it: write `CAST('2025-07-01' AS date)`.
- **Test on the target system** with a known dataset, then compare the totals with those of the old system before trusting the result.

> ✅ **Key takeaways.**
> - SQL is a standard, but each product has its own dialect; the differences mostly concern **dates**, **text**, **limiting the number of rows** (`LIMIT`, `TOP`, `FETCH FIRST`) and **types** (division!).
> - The core (joins, aggregates, `CASE`, CTEs, window functions) is portable; isolate the rest.
> - **This chapter ran only SQLite and DuckDB**: the PostgreSQL, MySQL, SQL Server and Oracle examples are to be **checked in the documentation** of your version.

> 📒 **Practice.** Workbook, chapter 3: exercise 3.13 (translating queries from one dialect to another).
