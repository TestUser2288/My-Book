# Chapter 4: Documentation and Data Dictionaries

> "A number that nobody can rebuild is a number that nobody can defend."

```python hide
import os, sys, shutil, tempfile, json
import numpy as np
import pandas as pd
sys.path.insert(0, "build")
import tools_ch04 as T
import fig_ch04 as F4
TMP4 = tempfile.mkdtemp(prefix="doc4_", dir=os.environ.get("TMPDIR"))
orders = T.load("orders")
lines = T.load("order_lines")
x = lines.merge(orders, on="order_id")
```

The owner stops you at the coffee machine, a folder in hand. "My colleague in accounting went back to your fourth-quarter analysis for the annual accounts. **She can't find your number.** You told me \$211,434 for the website, and she gives me a different figure. What's missing?"

You take the question calmly, because you know there are two possible answers. Either one of you made a mistake, or (and this is the more common case) **you are both right**, but you are not talking about the same number. Let us run the experiment on the shop's data: four honest calculations of "fourth-quarter revenue for the website channel", which differ only by a choice that nobody wrote down.

```python
website_q4 = x[(x["channel"] == "Website") & (x["order_date"] >= "2025-10-01")]
variants = {
    "with tax, after discounts, up to December 31": website_q4["amount"].sum(),
    "before tax (example sales tax of 20%)": website_q4["amount"].sum() / 1.2,
    "before discounts": (website_q4["quantity"] * website_q4["unit_price"]).sum(),
    "extraction stopped on December 15": website_q4[website_q4["order_date"] <= "2025-12-15"]["amount"].sum(),
}
for name, v in variants.items():
    print(f"{T.usd(v):>14}  {name}")
```
<!--output-->
```text
   $211,433.79  with tax, after discounts, up to December 31
   $176,194.83  before tax (example sales tax of 20%)
   $214,992.95  before discounts
   $166,108.12  extraction stopped on December 15
```

Four numbers, all of them **correct**, with nearly \$49,000 between the lowest and the highest: the **tax**, the **discounts**, the **date** of the extraction. There is no calculation error here; what is missing is the **sentence** that says which one was calculated. Here is what your colleague would have liked to find next to the number.

```python hide
F4.missing()
```
<!--output-->
```text
figure: ch04-what-is-missing.png
```

![The number \$211,434 and the six questions asked by anyone who has to rebuild it: from which source, extracted when, with tax or before tax, which rows were left out, which definition of the quarter, with which version of the code.](figures/ch04-what-is-missing.png)

This chapter teaches you to answer these six questions **before** anyone asks them, by **documenting** what you received (the datasets), what you did with it (the transformations), what the columns mean (the dictionary) and, to go further, **where each number comes from** (the lineage).

## Why an analyst documents

Documentation is not red tape; it is the part of the work that **makes the rest reusable**. Here are four reasons, all of which you will meet in your first year.

- **Redo.** In three months, the owner will ask you for the same analysis on the next quarter. If the work is written down, it can be **replayed** in ten minutes; if not, it has to be **redone** in three days, with slightly different results and no way to know why.
- **Understand.** A `status` column that contains `PAID`, `paid`, and `Paid` does not explain itself. Neither does a `total` column that changes units in September. Documentation makes these traps **visible to the next person**, including you in six months.
- **Audit.** A number that goes into the annual accounts, a loan application, or a pricing decision can be challenged. Being able to show the **chain** (the source, the rules, the checks) turns an opinion into a demonstration.
- **Hand over.** One day, someone will take over your job. Documentation is the difference between a ten-minute handover and a ten-day investigation.

> 💡 **Intuition.** Documenting means writing for **someone intelligent who was not at the meeting**. This person can read Python, SQL, and tables; what they do not know is what **you** knew when you did the work. Almost always, this person is you in six months.

## The path through this chapter

The core path has two steps, which match the two kinds of things you document.

- **4.1 Documenting datasets and transformations**: the dataset sheet (where the data come from, what one row represents, what is known about their defects), then the **log** of a cleaning (a rule, a reason, row counts before and after), written by the code itself.
- **4.2 Building a data dictionary**: what each column means (label, type, unit, allowed values, coding of missing values, sensitivity), how to produce a skeleton automatically, how to **check that it stays true**, and how to agree on a single definition of "active customer", "canceled order", or "average order value".

An optional section extends this path: **➕ 4.3 Data lineage and audit trails**, to know **where a number comes from**, prove that an input has not changed (fingerprints), keep an audit log, and replay a result from the raw files thanks to its documentation.

## The data for this chapter

> 📦 **Four of the shop's datasets.** The chapter documents files that you already know or will meet again: `crm_customers.csv` (the CRM, 7,140 rows, messy: it is the example for the sheet and the log), `customers.csv` and `products.csv` (the clean reference tables from Volume I), and `customer_profiles.csv` (the profile of 6,000 customers, with missing values: it is the example for the dictionary). The orders (`orders.csv`, `order_lines.csv`) are used to calculate the numbers we document. All of them are **simulated**; the `truth_*.csv` files serve only to **judge** our choices at the end of a study: we never open them to clean.

All the code in this chapter is **really run**: what you read under a block is what the code produced, not an illustration.

> 📒 **Practice.** Chapter 4 of the workbook offers eight applications (sheets, logs, dictionaries, lineage, fingerprints) and twelve exercises with solutions; each section of the book points to the ones that extend it.
