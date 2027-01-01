# Chapter 3: SQL

> "One well-asked question to a database is worth more than ten tables copied by hand."

```python hide
import os, shutil, sqlite3, sys, tempfile
import pandas as pd
sys.path.insert(0, "build")
TMP3 = tempfile.mkdtemp(prefix="sql3_", dir=os.environ.get("TMPDIR"))
shutil.copy(os.path.join(os.environ["DATA"], "shop.db"), os.path.join(TMP3, "shop.db"))
con = sqlite3.connect(os.path.join(TMP3, "shop.db"))     # throwaway copy: we can create indexes and views without touching the file in the repository
```

The owner of the shop stops you in the hallway: "I'm preparing my review of the year. **Who are our ten best customers of 2025, and how much of our revenue do they bring in?**" The question fits in one sentence. The answer, however, is hidden in two tables of tens of thousands of rows: the list of orders, and the details of each one. You could open a workbook, copy, sort and add things up by hand; it would take you the whole morning, and tomorrow nobody would know how you got your number.

This chapter teaches you to put the question **to the database itself**, in the language made for it: **SQL** (*Structured Query Language*, pronounced "ess-cue-ell" or "sequel"). By the end of the chapter, you will answer the owner's question with a query of a few lines, **you will check the answer with another tool**, and you will be able to run it again next year by changing one date.

## Why an analyst needs SQL

Much of a company's data does not live in files but in **relational databases**: the cash register, the website, accounting and logistics write to them all day long. To read them, we do not copy the tables into a spreadsheet: we **query** the database. Three reasons make this skill central for an analyst.

- **Scale.** A spreadsheet starts to crawl at a few hundred thousand rows; a database answers questions about millions of rows in moments, because it can **filter, join and aggregate close to the data**, without moving them.
- **A single source.** When everyone queries the same database, everyone is talking about the same revenue. A copied workbook quickly becomes one more number.
- **Reproducibility.** A query is a text: you can reread it, have it reviewed, run it again next month, put it under version control. A click in a spreadsheet leaves no trace.

> 💡 **Intuition.** A SQL query does not say **how** to compute (which loops, in what order), but **what you want**: which columns, from which tables, under which conditions, grouped how. The database engine chooses the method. We call this a **declarative** language. It is what makes SQL both short and demanding: you must be able to **describe the result you expect precisely**, including what one row of the final table stands for: "an order", "a customer" or "a month".

## The path through this chapter

The core path follows the four ideas that make up 90% of an analyst's daily work.

- **3.1 SELECT, filtering, sorting, aggregation**: read a table, keep the rows that matter, sort them, group them and summarize them; understand the order in which the engine runs a query, and the missing value (`NULL`).
- **3.2 Joins**: put tables back together (customers, orders, products), keep or drop the rows without a match, and avoid the most expensive trap of the trade: **the silent multiplication of rows**.
- **3.3 Window functions**: compute a ranking, a running total, a moving average or a month-over-month change **without losing the detail** of the rows.
- **3.4 CTEs and structuring complex queries**: cut a long query into named steps, build it methodically, and **check** it with a second tool.

Two optional sections extend this path: **➕ 3.5 Advanced SQL** (subqueries, indexes, views, transactions, triggers, security) and **➕ 3.6 Differences between PostgreSQL, MySQL, SQL Server and Oracle** (the dialects you will meet at work).

## The data of the chapter

> 📦 **The `shop.db` database.** The whole chapter works on a small **SQLite** database (a single file, no server to install) that describes **three years of the shop's activity** (2023 to 2025): the customers, the products, the orders and their lines, the returns, and a daily activity table. **The data are simulated**, with fixed seeds: no real customer, no real product. Section 3.1.1 draws the schema.

The queries in this chapter are **really run**: the tables you will see under each block are the results produced by SQLite (version 3.46) when the book was built, not imagined ones. Two things to keep in mind as you read:

- the chapter works on a **throwaway copy** of the database, which lets us create indexes or views without damaging anything;
- SQL is a standardized language, but **every product has its own dialect**. What you will read here is everyday SQL, most of which works as is on most databases; what is specific to SQLite is pointed out, and section 3.6 lists the differences.

> 🧭 **In practice: read results with an analyst's eye.** After each query, always ask yourself three questions: *how many rows was I expecting? what does one row of the result mean? is this number plausible?* The chapter trains you to do so by systematically comparing the results with known orders of magnitude (36,395 orders, annual revenue of around one million dollars...) and, where possible, with a second tool.

The guided applications and the exercises of this chapter are in the workbook: you will find there a ready-to-use database and some thirty queries to write, with solutions.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.9 and exercises 3.1 to 3.14 (each one points to the section of the book that it puts into practice).
