## Chapter 1 summary

```python hide
import os, sys
import numpy as np
import pandas as pd
sys.path.insert(0, "build")
import tools_ch01 as O

n = con.df("""SELECT (SELECT COUNT(*) FROM dwh.fact_sales) AS line_count, (SELECT COUNT(*) FROM dwh.fact_orders) AS orders,
              (SELECT COUNT(*) FROM dwh.fact_returns) AS returns, (SELECT COUNT(*) FROM dwh.fact_deliveries) AS deliveries,
              (SELECT COUNT(*) FROM dwh.fact_stock) AS stock""").iloc[0]
assert [int(x) for x in n] == [83905, 36395, 5002, 19420, 7300]
```

You can now:

- **explain why analysis is separated from operations**: load, history, integration of sources, shared definitions, quality, access rights; and **tell apart** OLTP and OLAP, **ETL** and **ELT**, warehouse and lake;
- **organize a warehouse in layers** (staging, warehouse, marts, uses) and **never fix by hand**: fix the rule and rerun;
- **build a star schema in SQL**: a **fact** table in the center (one row per order line, 83,905 rows), **dimensions** around it (date, customer, product, channel, promotion), **surrogate keys**, an **"unknown"** row;
- **check** what you have built: same row counts and same totals as the source, same result with a second tool, same number as the **accounts** (largest gap of \$0.49 over thirty-six months, provided you **do not round in storage**);
- **declare and test the grain** of each fact table, and **choose** among the three types: transaction, periodic snapshot, accumulating snapshot;
- **recognize additive, semi-additive, and non-additive measures** (stock does not add up over time; rates are not averaged) and **store components**, not ratios;
- **handle a header measure**: shipping fees counted on every line give \$75,458 instead of \$46,085 (+64%); the solution is a fact table at its own grain;
- **never join two fact tables** (garden revenue jumps from \$295 thousand to \$18 million): aggregate first, join afterward (*drill across*), thanks to **conformed dimensions**;
- **avoid losing rows** to an inner join (1,571 lines and \$66,521 at a stroke): key 0 and outer join;
- ➕ **choose a treatment for attributes that change** (type 1, 2, or 3) and **load** it in an idempotent way; measure what type 1 distorts (up to 9.4% for a city, 32% for a reclassified category);
- ➕ **read a bus matrix** and **build data marts** that store sums and counts;
- ➕ **understand what cloud data warehouses change** (separate storage and compute, columns, partitions, pay-per-use billing), demonstrate it locally with Parquet, and **choose at the right scale**.

The following table sums up the numbers we measured.

| Question | Result |
|-------|------------|
| Four "2025 revenues" | \$1,324,764 (with tax), \$1,103,970 (before tax), \$1,034,230 (net of returns), \$1,352,838 (join mistake) |
| Star against the accounts | largest gap of \$0.49 a month over 36 months (\$2.80 if each line is rounded) |
| Shipping fees over three years | \$46,085 against \$75,458 when counted per line |
| Deliveries by carrier (A, B, C) | 16.0%, 26.6%, and 51.0% late; simple average of the rates 31.2%, overall rate 26.6% |
| Inner join with an incomplete dimension | 1,571 lines and \$66,521 lost |
| 2025 orders: sum by category, distinct | 25,163 against 12,946 |
| 2024 revenue, City A, type 1 against type 2 | +5.8% |
| Parquet file against CSV | 7.3 times smaller; reading `amount_with_tax` alone = 13.8% of the file; one file out of three opened for 2025 |

The thread running through the chapter fits in one sentence: **a warehouse is less a technology than an agreement** on what each row represents, on what each number measures, and on how the tables link together. Three habits to remember:

> 🧭 **In practice: three habits.**
> 1. **Write down the grain before drawing the table**, and test it with a query.
> 2. **Check everything you build against a total** (source, second tool, accounts): a warehouse that has not been reconciled is only an opinion.
> 3. **Aggregate first, join afterward**; store sums, recompute ratios.

> ⚠️ **An honest reminder.** The data are **simulated**; the shipping fees are **computed** by a rule we chose, since the original database has no such column; the history of moves and reclassifications is **made up** for the example. DuckDB plays the part of the warehouse: no cloud service was run, and the comparison table in 1.5.4 rests on knowledge to be checked in the documentation of your version.

Chapter 2 turns to the **journey** of the data: how to bring them into this warehouse **automatically, without duplicates, and knowing what happened** when something breaks. The ideas of **idempotence**, **reconciliation**, and **load checks** that surfaced here become its main subject.

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 to 1.7 (from the definition of revenue to a data mart and a columnar format) and exercises 1.1 to 1.12.
