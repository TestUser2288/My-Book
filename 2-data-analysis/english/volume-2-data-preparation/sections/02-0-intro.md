# Chapter 2: Transforming and Merging Data

> "An analysis begins on the day all the data fit in a single table, and you know what each row stands for."

```python hide
import os, sys, tempfile, shutil
import numpy as np, pandas as pd
sys.path.insert(0, "build")
import tools_ch02 as T
NUM = T.NUM
TMP2 = tempfile.mkdtemp(prefix="ch02_", dir=os.environ.get("TMPDIR"))
```

One morning, the owner of the shop brings you a request that sounds simple: "**I would like a single table of all the sales of the year, the register and the website together, with the name of the product and the margin on each line.** Then I can answer my own questions with a pivot table." A little embarrassed, she adds that the register sends her one file per month, that the website provides "an export", and that she no longer quite remembers when the format changed.

You open the files. The twelve register exports do not all have the same columns or the same encoding; the website export writes its amounts as text, with a currency symbol, and, from mid-September on, **in cents**; neither of them contains the purchase cost of the products, which is in another table, and the register does not even give a usable product number. Everything needed to answer the owner is there, but **nothing is ready**: before the analysis, you have to **transform** (create variables), **merge** (link tables), **stack** (put files end to end), and **aggregate** (change the level of detail).

This chapter teaches you these four operations, and above all **how to make sure you have not made a mistake**. Each of them can lose rows, invent some, or distort a total **without any error being displayed**. A join that doubles the rows gives a revenue twice too large; a file read with the wrong decimal mark multiplies the amounts by one hundred; an aggregation done at the wrong level counts the same order twice. The method that runs through the whole chapter fits in one sentence: **at each step, compare the row counts and the totals before and after, and explain every gap**.

> 💡 **Intuition.** Preparing data is like **assembling a piece of furniture** from several boxes: each part is fine, but the whole is usable only once the parts are put together in the right order. And, as with furniture, it is better to **check at every screw** that the part is straight than to find out at the end, when the bookcase leans.

## Four operations, one vocabulary

To make what follows easy to read, let us settle the vocabulary. The four operations differ in what they do to the **number of rows** and the **number of columns**.

| Operation | What it does | Rows | Columns | Example from the shop |
|---|---|---|---|---|
| **Derive** | compute new variables from the existing columns | unchanged | increase | the margin of a sales line, the quarter of a date |
| **Join** | link two tables through a common key | should not change (in the 1–n case) | increase | add the purchase cost to each sales line |
| **Stack** | put tables of the same structure end to end | add up | unchanged | the twelve monthly files of the register |
| **Aggregate** | summarize by groups, changing the level of detail | decrease | change | revenue by month and by channel |

A fifth operation, the **pivot** (going from a "wide" table to a "long" one and back), is covered in an optional section, and so is **fuzzy matching** (linking two records that stand for the same thing without being written the same way).

## The path through this chapter

The core path follows the operations in the order in which the owner needs them.

- **2.1 Creating and deriving variables**: compute a margin, extract parts of a date, build classes and indicators, measure the time between two orders, normalize text to turn it into a key; and spot the traps (division by zero, missing values that spread, data leakage).
- **2.2 Merging and joining datasets**: understand the types of join and **cardinality**, check the row counts before and after, stack the twelve register files, read the website export, **harmonize** the two sources into a single sales table, and look for what is missing.
- **2.3 Aggregating and restructuring**: change the level of detail (line, order, customer), tell a fact table from its dimensions, compute shares, running totals, and windows, and verify with a **control total** that nothing was lost.

Two optional sections extend this path: **➕ 2.4 Restructuring: pivot and unpivot** (the shop's stock spreadsheet, typed by hand) and **➕ 2.5 Fuzzy matching and record linkage** (remove duplicates from the customer file, match the supplier's catalog).

## The data of this chapter

The files of this chapter are **simulated**: they were made from the clean database of Volume I, then damaged in a controlled way. **Truth** files (`truth_*.csv`) say what was injected: we will open them only at the end of each study, to **judge** our work, the way you check an exercise against its solution. In real life, you never have this truth: that is precisely why the checks of this chapter are indispensable.

| File | Contents | Special features |
|--------------------------------|------------------------------|----------------------------------------|
| `register/register_2025-01.csv` … `register_2025-12.csv` | sales of the **Shop** channel in 2025, one file per month | three formats follow one another during the year (encoding, separator, decimal mark, column names, date format); title rows, repeated headers, total row, empty amounts, duplicated lines |
| `site_orders.csv`, `site_lines.csv` | orders of the **Website** channel in 2025 (headers, then lines) | amounts as text, statuses written in several ways, export duplicates, test orders, canceled orders, a change of format and unit in mid-September |
| `supplier_catalog.csv` | a supplier's catalog: code, description, purchase price | rewritten descriptions; some products are missing; others do not exist at the shop |
| `crm_customers.csv` | the customer file of the CRM | several rows for the same customer, badly written names and emails |
| `stock_spreadsheet.xlsx` | monthly stock typed by hand in a spreadsheet | merged cells, subtotals, text values |
| `customers.csv`, `products.csv`, `orders.csv`, `order_lines.csv` | the clean database of Volume I | serve as a reference (products, purchase cost) and as a check |

The register, the website platform, and the CRM were set up with **European settings**: days come first in the dates (`03/11/2025` is November 3), and part of the amounts have a decimal comma (`34,92 $`).

```python hide
lin0 = pd.read_csv("data/order_lines.csv"); ord0 = pd.read_csv("data/orders.csv")
reg0, ctrl0 = T.load_register()
NUM("n_register_files", len(ctrl0)); NUM("n_register_lines", len(reg0))
so0, sl0 = T.read_website(); NUM("n_site_rows_raw", len(so0)); NUM("n_site_detail_rows", len(sl0))
NUM("n_base_orders", len(ord0)); NUM("n_base_lines", len(lin0))
```
<!--output-->
```text
NUM n_register_files 12
NUM n_register_lines 12678
NUM n_site_rows_raw 6259
NUM n_site_detail_rows 13928
NUM n_base_orders 36395
NUM n_base_lines 83905
```

To give you an idea: the twelve register files contain 12,678 sales lines (once the titles and repeated headers are removed), the website export has 6,259 rows of order headers and 13,928 rows of detail, and the clean database of Volume I contains 36,395 orders and 83,905 order lines over three years. Remember these orders of magnitude: you will meet them again throughout the chapter, in the form of **checks**.

> 📦 **What this chapter assumes.** You know how to read a CSV file with pandas, filter, group, and make a simple join (Volume I, chapters 3 and 4). We will go back over these ideas by putting them to the test of realistically untidy data. The tables are linked by keys (`order_id`, `product_id`, `customer_id`): the schema of the database is recalled in Volume I, section 3.1.1.
