## Chapter 5 summary

You can now:

- **explain why** a relational database is better than a file (redundancy, inconsistency, constraints, volume, simultaneous access), and read a schema: tables, **primary and foreign keys**, 1–N and N–N relationships;
- **write complete SQL queries**: `SELECT`, `WHERE`, `ORDER BY`, `GROUP BY`/`HAVING`, **joins** (`INNER`, `LEFT`, self-join), subqueries, set operations;
- **avoid the classic traps**: `AND`/`OR` precedence, `NULL` (three truth values, `NOT IN`), dates and `date('now')`, `WHERE` versus `HAVING`;
- **compute without collapsing the rows** thanks to **window functions** (rankings, running totals, moving averages, `LAG`/`LEAD`), structure a query with **CTEs**, and walk through hierarchies by **recursion**;
- **design a schema**: functional dependencies, 1NF/2NF/3NF, lossless decomposition, and know when to denormalize (OLTP versus OLAP, views, star schema);
- understand what **indexes** (`EXPLAIN QUERY PLAN`) and **transactions** (ACID) do;
- (optionally) place **NoSQL** databases (documents, key–value) and the **CAP** theorem on the map.

> 📒 **Practice.** Chapter 5 of the volume's workbook is devoted to this chapter: eleven guided applications (rebuild the database, import a CSV, the best customers, cross tabulations, dormant customers, RFM segmentation, calendar, referral networks, measuring an index, JSON documents and a cache) and eleven solved exercises.

Chapter 6 closes the "toolbox" part with the working habits of a professional: **Git** to keep the history of your analyses (including your SQL queries, which are code like any other), **Jupyter notebooks** to mix code, results and explanations, and the **command line** to automate everything. After that, the volume's closing project, found in the workbook, will bring together everything you have learned, from mathematics to SQL, in a single end-to-end study.
