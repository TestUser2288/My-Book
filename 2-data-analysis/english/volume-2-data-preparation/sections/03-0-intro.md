# Chapter 3: Data Quality and Reconciliation

> "A number that is precise and wrong does more damage than one that is vague and honest."

```python hide
import os, sys, re, io, json, contextlib, unicodedata, tempfile, sqlite3, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch03 as T
import matplotlib.pyplot as plt
from style import setup as style_setup, BLUE, ORANGE, AQUA, VIOLET, RED, MUTED
style_setup(); plt.rcParams["axes.axisbelow"] = True      # grid behind the bars
D = os.environ["DATA"]
def num(key, value):
    print("NUM", key, value)
REF = pd.Timestamp("2026-01-05")       # (fictional) date on which the report is written
crm = pd.read_csv(os.path.join(D, "crm_customers.csv"), dtype=str)
truth_crm = pd.read_csv(os.path.join(D, "truth_crm.csv"))
site = pd.read_csv(os.path.join(D, "site_orders.csv"), dtype=str)
site_l = pd.read_csv(os.path.join(D, "site_lines.csv"))
truth_site = pd.read_csv(os.path.join(D, "truth_site.csv"))
orders = pd.read_csv(os.path.join(D, "orders.csv"))
lines = pd.read_csv(os.path.join(D, "order_lines.csv"))
products = pd.read_csv(os.path.join(D, "products.csv"))
catalog = pd.read_csv(os.path.join(D, "supplier_catalog.csv"))
truth_products = pd.read_csv(os.path.join(D, "truth_products.csv"))
entered = pd.read_csv(os.path.join(D, "entered_amounts.csv")).merge(pd.read_csv(os.path.join(D, "truth_amounts.csv")), on="line_id")
register, files = T.read_register()
num("n_crm", len(crm)); num("n_site", len(site)); num("n_register", len(register)); num("n_files", len(files)); num("n_catalog", len(catalog)); num("n_entered", len(entered))
```
<!--output-->
```text
NUM n_crm 7140
NUM n_site 6259
NUM n_register 12678
NUM n_files 12
NUM n_catalog 118
NUM n_entered 6000
```

## Why a chapter on quality?

A data error rarely costs money on the day it happens. It costs money **later**, when someone makes a decision based on a wrong number: ordering too much stock, contacting the same customer twice, believing that a campaign doubled sales when in fact a platform changed its unit. Three ideas guide the chapter.

- **Quality can be measured.** "The data are dirty" is not a diagnosis. "3.2% of emails are missing, 1.4% of those filled in are malformed, and 14.3% of the rows (test rows aside) are copies of another row" is one, and you can track it over time and compare it with a threshold.
- **Quality depends on the use.** A customer file can be excellent for computing revenue by city and useless for sending emails. We do not say "clean" or "dirty": we say "good enough for *what*".
- **A number is only worth its cross-check.** One source alone proves nothing; two sources that agree, or whose disagreement you can **explain** to the dollar, are worth a lot. That is reconciliation.

> 💡 **Intuition.** The accountant and the pilot share the same reflex: they **cross-check**. The accountant compares the bank statement with the ledger; the pilot checks the altimeter against the variometer and the chart. Neither trusts a single instrument, and neither accepts a gap they cannot explain.

## The path of this chapter

The core path follows an analyst who receives unfamiliar files.

- **3.1 Dimensions of quality**: accuracy, completeness, consistency, timeliness (plus validity and uniqueness); for each one, a definition, a numerical indicator, and an example from the shop's files; a quality dashboard by source, with thresholds.
- **3.2 Validation checks**: rules written as small functions that return **the failing rows**; checks on form, range, dependency, uniqueness, totals, and time; a report of the results; the same check in SQL; and the decision to make when a check fails.
- **3.3 Reconciling sources**: comparing two sources in three steps (count, sum, explain); a waterfall that explains **100%** of a gap; three real-life cases (the website against the database, the register against the database, the supplier's catalog against the products).

Two optional sections extend this path: **➕ 3.4 Reconciliation rules, tolerance thresholds, exception reports** (putting reconciliation on a production footing) and **➕ 3.5 Validation frameworks: pandera and Great Expectations** (letting a library run the checks).

## The chapter's data

> 📦 **Five messy sources, one reference database.** The shop's files were **manufactured** from a clean database, with known defects; the "truth" is kept apart, which lets us **judge** a check or a match. The `truth_*` files are never inputs to a treatment: we open them only to judge a result, to find out whether we were right.
> - **`crm_customers.csv`**: the CRM, 7,140 rows for 6,000 customers (duplicate customers, test rows, mixed formats);
> - **`site_orders.csv`** and **`site_lines.csv`**: the web platform's export for the Website channel in 2025, 6,259 header rows;
> - **`register/register_2025-01.csv` … `register_2025-12.csv`**: 12 files from the shop's cash register, 12,678 lines in all, whose format changed twice during the year;
> - **`supplier_catalog.csv`**: a supplier's catalog, 118 rows, with its own codes and its own descriptions;
> - **`entered_amounts.csv`**: 6,000 order lines typed in by hand, with a few data entry errors;
> - the **reference database** (`orders.csv`, `order_lines.csv`, `products.csv`), clean: this is what we reconcile against.

All these files are **simulated**. The register, the CRM, and the website's export were set up with **European settings**: dates put the day first (`03/04/2025` is April 3), and some amounts have a decimal comma. We set the date of the report at January 5, 2026: that is the "now" of this chapter, useful for measuring how fresh the data are. The code in this chapter really is run when the book is built, and the numbers quoted come from those runs.

> 🧭 **In practice: three questions before you touch a file.** (1) *Where does it come from, and who produces it?* (2) *What does one row represent?* (the grain, see Volume I, section 5.1.4) (3) *On what date was it extracted, and does it cover the period I think it does?* These three questions prevent half the mistakes in this chapter.

The guided applications and the exercises of this chapter are in the workbook: you will measure the quality of the CRM, write your own checks, and reconcile the shop's files step by step.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.9 and exercises 3.1 to 3.12 (each one refers to the section of the book that it puts into practice).
