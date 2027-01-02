# Chapter 1: Data Warehouses and Modeling

> "A piece of data is only useful if everyone who reads it understands the same thing."

```python hide
import os, sys
import numpy as np
import pandas as pd
sys.path.insert(0, "build")
import tools_ch01 as O

D = os.environ["DATA"]
con = O.open_db(D)                     # in-memory DuckDB database: src schema = the shop's operational database
rev = con.df("""SELECT SUM(l.amount) AS with_tax, SUM(l.amount) / 1.2 AS before_tax
                FROM src.order_lines l JOIN src.orders o USING (order_id) WHERE year(o.order_date) = 2025""").iloc[0]
refunds = con.df("SELECT SUM(refund_amount) AS r FROM src.returns WHERE year(return_date) = 2025")["r"][0]
fees_naive = con.df("SELECT SUM(o.shipping_fee) AS f FROM src.orders o JOIN src.order_lines l USING (order_id) WHERE year(o.order_date) = 2025")["f"][0]
fees_true = con.df("SELECT SUM(shipping_fee) AS f FROM src.orders WHERE year(order_date) = 2025")["f"][0]
four = {"Excel workbook (sales export)": rev["with_tax"], "Dashboard (before tax)": rev["before_tax"],
        "Report (before tax, net of returns)": rev["before_tax"] - refunds / 1.2, "A colleague's query (sales + shipping fees)": rev["with_tax"] + fees_naive}
assert [round(v) for v in four.values()] == [1324764, 1103970, 1034230, 1352838]
assert round(fees_true, 1) == 17415.5 and round(fees_naive) == 28074
O.fig_four_revenues(four)
```
<!--output-->
```text
figure: ch01-four-revenues.png
```

## One revenue, four answers

One Wednesday, the owner puts three documents in front of you. The Excel workbook sent every month by the person who prepares the accounts says: **\$1,324,764** of revenue in 2025. The shop's dashboard says: **\$1,103,970**. The quarterly report, written by a former intern, says: **\$1,034,230**. The owner does not ask which one is wrong. The question is: "**I would like the same number everywhere. Why is that so hard?**"

You dig, and you find that **nobody made a calculation error**. All three documents start from the same database, but each one has, without saying so, **its own definition** of revenue:

- the workbook adds up the amounts of the order lines **with tax** (the shop's prices include the sales tax, whereas a US store would add it on top at the register);
- the dashboard divides them by 1.2 to get the figure **before tax** (the fictional shop's sales tax is 20%, an example rate);
- the report also subtracts the year's **refunds**, counted on the date of the return, not on the date of the sale.

And that is not all. A colleague in IT wrote a query that returns **\$1,352,838**, more than the workbook. The query joined the order lines to the orders to pick up the **shipping fees**, which are recorded only once per order, and so it **added them as many times as the order has lines**. This fourth number is not a different definition: it is a **mistake**, and a silent one, because the result looks reasonable.

![Four "2025 revenues" computed from the same database: three definitions (with tax, before tax, net of returns) and one join mistake (shipping fees counted several times, in orange).](figures/ch01-four-revenues.png)

This is the problem a **data warehouse** solves. It is not faster software. It is a **place**, with **rules**, where you decide once and for all:

1. what **one row represents** in each table (an order line, an order, a return, a day of stock);
2. what **each number means** (before tax, before returns, without shipping fees) and from **which column** you get it;
3. how **these tables link** to one another, so that nobody has to guess a join.

> 💡 **Intuition.** An operational database is organized to **record** correctly (an order, once). A warehouse is organized to **compare and add up** correctly (revenue, always the same, whoever asks for it). These are two different jobs, and therefore two different organizations.

In this volume, you move from **one-off analyses** (one number, one day, one notebook) to **reproducible systems** (a number that recomputes itself, checks itself, and explains itself). This chapter lays the first stone: **where and how to store the data** so that they can be added up without traps. Chapter 2 will teach you to **bring them there** automatically.

## The path through this chapter

The chapter follows the owner's question, from the source of the confusion to the design of a warehouse.

- **1.1 Data warehouse concepts.** Two ways of using data (recording or analyzing), the **layers** (staging, warehouse, marts), **ETL or ELT**, warehouse or data lake, and what a warehouse does not do.
- **1.2 Star schema.** A **fact** table in the center, **dimensions** around it. We build the shop's star **in SQL**, we query it, and we **check** that it matches the accounts' revenue to the dollar.
- **1.3 Facts, dimensions, and grain.** **Declare the grain**, tell apart **additive**, **semi-additive**, and **non-additive** measures, handle shipping fees, choose among three types of fact tables, and avoid the trap of joining two fact tables.
- **1.4 ➕ Dimensional modeling.** When attributes **change** (a customer moves, a product changes category): slowly changing dimensions, the **bus matrix**, and **data marts**.
- **1.5 ➕ BigQuery, Snowflake, Redshift, Azure Synapse.** What cloud data warehouses change and do not change; **columnar** storage and **partitioning**, demonstrated **locally** with Parquet.

## The chapter's data

> 📦 **The data.** The shop's database from the previous volumes, **simulated**: `customers`, `products`, `orders`, `order_lines`, `returns`, `deliveries`, `daily_stock`, and `monthly_income_statement`. Since the Volume III dataset contains no **shipping fees**, we add a version **computed by a simple rule** (free for store pickup or for orders of \$80 or more, \$5.90 for home delivery, \$3.90 for a pickup point): this is what lets us illustrate header measures. Two small **simulated** files (`data/ch01-customer-history.csv` and `ch01-product-history.csv`, generated by `build/tools_ch01.py`) give the history of the changes of city and category used in 1.4.

The "warehouse" of this chapter is an in-memory **DuckDB** database: a free SQL engine, installed with one command, that reads CSV and Parquet files directly. It plays the same role as the cloud data warehouses of section 1.5 as far as the **model** is concerned (tables, keys, joins), at a scale your computer can handle. **No cloud service is run here.**

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 to 1.7 and exercises 1.1 to 1.12; each one points to the section of the book that sheds light on it.
