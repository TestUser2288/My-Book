# Chapter 1: Data Cleaning

> "Data are never dirty in themselves: they are dirty *for a given question*."

```python hide
import os, io, re, sys, glob, sqlite3
import numpy as np, pandas as pd
sys.path.insert(0, "build")
import tools_ch01 as C
D = os.environ["DATA"]
raw_site = pd.read_csv(os.path.join(D, "site_orders.csv"), dtype=str)
raw_site_total = raw_site["total"].map(C.number).sum()
base = pd.read_csv(os.path.join(D, "order_lines.csv")).merge(pd.read_csv(os.path.join(D, "orders.csv"))[["order_id", "channel", "order_date"]], on="order_id")
site_revenue_2025 = base[(base["channel"] == "Website") & (base["order_date"] >= "2025-01-01")]["amount"].sum()
print(f"raw sum of the website totals: ${raw_site_total:,.0f}; website revenue in 2025 in the database: ${site_revenue_2025:,.0f}")
```
<!--output-->
```text
raw sum of the website totals: $25,012,599; website revenue in 2025 in the database: $617,715
```

The owner is waiting for you with three folders under her arm. "In the customer file, **income is missing for 17% of the people**: do I delete them, or do I put the average in its place? In the website export, the orders of the year add up to **more than 25 million dollars**, when the website does not even sell one million. And the cash register software sends me twelve files a year that cannot all be read the same way. Can you tell me what I can believe?"

These three questions are what **data cleaning** is about: turning files as life produces them (typed by hand, exported by software that changes version, merged without care) into a table you can calculate on without going wrong. The numbers above give an idea of what is at stake: a sum **forty times too large** is anything but subtle, but other errors are discreet (one row in fifty in double, an income missing more often among young people) and shift a result by a few percent **without anything to warn you**.

## Why cleaning takes so much time

People often say that an analyst spends most of her time preparing data. This is not a side chore: **it is where the decisions that determine the result are made**. Delete or impute, cap or keep, merge two spellings of the same name: each choice changes the mean, the total, or the breakdown that you are going to announce. And none of these choices can be read in the final result.

> 💡 **Intuition.** Data are "clean" **with respect to a question**. An address without a postal code is perfectly usable for counting customers by city, and unusable for computing a delivery distance. So there is no universal cleaning: you clean *for* a use, and you write down what you did.

Four rules of method run through the whole chapter.

- **Never modify the original file.** You read the source, and you produce a cleaned copy. The raw file serves to prove, later on, what you changed.
- **Count before and after.** Every correction has an effect that you measure: "121 duplicates removed", "85 amounts corrected". A correction whose size you do not know is a risk.
- **Write scripts, not clicks.** A cleaning done by hand in a spreadsheet cannot be replayed the next month; a function can.
- **Check against an independent source.** A displayed total, a reference table, a second file: reconciliation (chapter 3) is the check that turns a plausible cleaning into a proven one.

## The path through this chapter

The core path follows the four main families of defects.

- **1.1 Missing values**: spot them, tell an absence from a zero or a special code, understand **why** a value is missing (chance, dependence on another variable, dependence on the value itself) and what a deletion costs.
- **1.2 Outliers**: separate the typing error, the real extreme, and the rare case; compare statistical methods and business rules.
- **1.3 Duplicates**: exact or fuzzy, what a key is, which record to keep, what the effect on the totals is.
- **1.4 Inconsistencies and format errors**: types, mixed units, ambiguous dates, categories written in six ways, schemas that change from one file to the next.

Two optional sections extend this path: **➕ 1.5 Cleaning text, dates and times, encoding, multilingual data** and **➕ 1.6 Imputation strategies and their impact**, where each method is compared with the truth.

## The chapter's data

All the data are **simulated** from the clean database of Volume I, then dirtied in a controlled way: we know exactly what was damaged, which lets us **judge** each cleaning (something you cannot do in real life!). The files whose name starts with `truth_` or ends with `_truth` hold that truth: we use them **only at the end of a study**, to measure the error, like an answer key.

| File | Contents | Rows | Sections |
|--------------------------------|------------------------------------------|--------|------------|
| `customer_profiles.csv` | profile of 6,000 customers, with **holes** (`annual_income`, `spend_2025`, `avg_satisfaction`) | 6,000 | 1.1, 1.6 |
| `customer_profiles_truth.csv` | the same customers, **with no holes** | 6,000 | 1.1, 1.2, 1.6 |
| `entered_amounts.csv` | amounts of order lines from 2023 and early 2024, with injected **anomalies** | 6,000 | 1.2 |
| `site_orders.csv` | export of the web platform (website orders in 2025) | 6,259 | 1.3, 1.4, 1.5 |
| `crm_customers.csv` | the customer file of the CRM (customer relationship software), with **duplicates** and uneven typing | 7,140 | 1.3, 1.4, 1.5 |
| `register/register_2025-MM.csv` | 12 monthly exports from the shop's cash register | 12,678 | 1.3, 1.4, 1.5 |
| `supplier_catalog.csv` | a supplier's catalog, with names written in its own way | 118 | 1.5 |

As in Volume I, the cash register, the CRM, and the website's export were set up with **European settings**: dates with the day first (`03/11/2025` is November 3), and, in part of the files, a decimal comma and the dollar sign after the amount (`34,92 $`). For an American reader, this is one more trap, and a very ordinary one.

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 to 1.8 (missing-value report, missingness mechanisms, outlier detection, website duplicates, change of unit, twelve register files, CRM cleaning, imputations compared with the truth) and exercises 1.1 to 1.12.
