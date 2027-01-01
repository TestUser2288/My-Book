## Chapter 3 summary

You can now:

- **read a relational database**: tables, grain (what one row stands for), primary and foreign keys, types, and why a well-designed database **declares** its keys;
- **query a table** with `SELECT`, `WHERE` (comparisons, `IN`, `LIKE`, `BETWEEN`, precedence of `AND` and `OR`), `ORDER BY`, `LIMIT` and `DISTINCT`, and compute columns with `CASE` and date functions;
- **aggregate** with `COUNT`, `SUM`, `AVG`, `MIN`, `MAX`, `GROUP BY` and `HAVING`, knowing the **logical order of execution** (`FROM`, `WHERE`, `GROUP BY`, `HAVING`, `SELECT`, `ORDER BY`, `LIMIT`) and the golden rule of grouping;
- **handle missing values** (`NULL`, three-valued logic, `COALESCE`, `NULLIF`) and avoid four silent traps: integer division, the average of averages, `BETWEEN` on timestamps, `LIMIT` without `ORDER BY`;
- **join tables** (`INNER`, `LEFT`, `FULL`, `CROSS`, self-join), write an **anti-join** to find what is missing, put a filter in the right place (`ON` or `WHERE`), join on a composite key, and **stack or compare sets** (`UNION ALL`, `INTERSECT`, `EXCEPT`);
- **spot the multiplication of rows** after a one-to-many join and avoid it (aggregate before joining, count distinct elements, apply the three-count test);
- **compute without losing the detail** with window functions: shares, rankings (`ROW_NUMBER`, `RANK`, `DENSE_RANK`), comparisons with the previous row (`LAG`, `LEAD`), running totals, moving averages, slices (`NTILE`);
- **structure a complex query** as named CTEs, with a six-step method (question, grain, sources, joins, filters and aggregates, check), build a calendar with a recursive CTE, and **check a result with a second tool**;
- (optionally) **use subqueries, indexes, views, transactions and triggers**, read an execution plan, protect yourself from SQL injection, and **find your way among the dialects** of PostgreSQL, MySQL, SQL Server and Oracle.

The chapter has put numbers on the questions the owner asked in passing in the hallway. They all come from queries really run on the shop's database:

| Question | Measured result |
|---|---|
| What was our revenue in 2025? | \$1,324,764 (found by four routes: sum by category, running total of a window, CTE, pandas) |
| How much do our ten best customers weigh? | \$24,886, or **1.88%** of 2025 revenue |
| Is the customer base concentrated? | the 10% of customers who spend the most: 32.9% of revenue; the top 20%: 51.9% |
| How many customers have never ordered? | 1,194 out of 6,000 (one in five) |
| Loyalty in 2025 | 3,133 loyal customers, 742 new, 931 lost (no order in 2025) |
| What is the typical gap between two orders of a customer? | 86.4 days on average, over all the gaps |
| Where do returns come from? (2025) | website: 8.8% of lines; shop: 3.3% |
| When do we sell the most? | December (+27.8% on November); Saturdays |
| What does a badly written join cost? | the advertising budget of \$75,995 becomes \$2,991,731 after a join on the date: nearly **forty times** too much |

The common thread of the chapter fits in one sentence: **a query is a precise description of the table we want, and precision starts with the grain**. Most of the serious errors seen here (double counting, customers filtered out by mistake, averages of averages, missing days) are errors of grain: we thought we were counting orders, we were counting lines; we thought we were keeping all the customers, we were filtering them; we thought we were averaging orders, we were averaging averages. Before each query, write in one sentence what **one row of the result** will stand for; after each query, **check a total** by another route.

Chapter 4 takes up these same questions with two other languages for analysis, **Python (pandas)** and **R (tidyverse)**. You will find there, in another form, the filters, groupings, joins and windows of this chapter; SQL remains the tool of choice for **extracting and summarizing** data at the source, and pandas or R take over to **explore, model and draw**.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.9 (getting to know the database, sales by channel, best customers, order values and double counting, returns, monthly change, loyalty and cohorts, RFM segmentation, indexes and execution plans) and exercises 3.1 to 3.14, all with solutions.

```python hide
con.close()
shutil.rmtree(TMP3, ignore_errors=True)
```
