# Chapter 2: ETL and Workflow Automation

> "A number made by hand is right only on the Mondays when nobody is on vacation."

```python hide
import os, sys, io, re, json, time, shutil, warnings, logging
import numpy as np
import pandas as pd
warnings.filterwarnings("ignore")
logging.getLogger("apscheduler").setLevel(logging.CRITICAL)      # refused runs are counted, not displayed
sys.path.insert(0, "build")
import tools_ch02 as P
from tools_ch02 import fmt
from style import setup, BLUE, ORANGE, AQUA, VIOLET, RED, MUTED, INK
setup()
LANDING = os.path.join(os.environ["DATA"], "ch02-landing")
TRUTH = P.truth(LANDING)
```

## The Monday you were not there

Every Monday morning, the owner receives the weekly update: the revenue of the current month, by channel, with the number of orders and the average order value. Since the beginning of the year, you have been the one who makes it. The order system drops one file a month; you open it, you fix what needs fixing (a badly written date, a renamed column, a few duplicate rows), you paste the result into the tracking workbook, you refresh the pivot tables, then you send the message. Forty-five minutes, when all goes well.

One Monday in November, you are on vacation. A colleague takes over, in good faith. They open the October file, delivered on November 3, paste it, and send. Nobody notices anything. Here is what the file really contained.

```python
path = os.path.join(LANDING, "orders_2025-10.csv")
received = pd.read_csv(path)
actual = TRUTH["by_month"]["2025-10"]["total_original"]
print("rows in the delivered file:", fmt(len(received), 0))
print("revenue in the file: $" + fmt(received["amount"].sum(), 0))
print("actual October revenue: $" + fmt(actual, 0))
print("gap: " + fmt((received["amount"].sum() / actual - 1) * 100, 1, True) + "%")
```
<!--output-->
```text
rows in the delivered file: 2,249
revenue in the file: $102,601
actual October revenue: $120,064
gap: -14.5%
```

The file was **cut off on the way**: about one row in seven is missing, and with it almost fifteen percent of the revenue. Yet the exporter announced 2,645 rows, but nobody compared that number with what arrived. For three weeks, the owner made decisions with an October figure that was nearly \$17,500 too low. There is no calculation error here: there is a **process** that checks nothing and depends on one person.

> 💡 **Intuition.** It is not the person on vacation who failed, it is the chain. A manual chain rests on the eye of someone who "senses" that something is off; a program only has the checks we wrote for it. Automation is therefore not "doing it faster": it is **writing down what the eye did without saying so**.

This chapter builds, step by step, the chain that would have prevented this. It reads the files that arrive, checks them, sets aside what is doubtful, loads the rest into a warehouse without ever loading it twice, runs at a set time, records what it does in a log, raises the alarm when it fails, and sends the report. Each piece is simple. The work lies in making them hold together.

## The path through this chapter

Each section starts from a question that someone really asks.

| Section | The starting question | What you will be able to do |
|---|---|---|
| **2.1 ETL principles** | "How do we get from a delivered file to a table we can trust?" | extract, transform, load; full or incremental load; **idempotence** (running again without doubling) |
| **2.2 Scheduled scripts and pipelines** | "What if it started by itself, on the 3rd of every month?" | split into steps, set parameters, run from the command line, schedule (cron, APScheduler), catch up on missed months, prevent two simultaneous runs |
| **2.3 Errors and logging** | "How do we know that it worked, and why it did not?" | log, table of runs, quarantine, checks before and after, retries, **useful alerts** |
| **➕ 2.4 Orchestration tools** | "Is there something sturdier than my script?" | what dbt, Airflow, and low-code tools do (described, not run); two toys that we do run, to understand the principle |
| **➕ 2.5 Robotic automation** | "And when there is neither a file nor an API?" | when a robot that operates a screen is justified, and why it remains the last resort |
| **➕ 2.6 APIs and distribution** | "How do we read an online service, and send the report?" | read a paginated API with retries, manage secrets, send an email with an attachment, think about distribution |

Sections 2.1 to 2.3 form the core path and are read in order. The next three are optional and independent of one another.

## The chapter's data

> 📦 **The data.** A **landing folder** of files delivered by the shop's order system, in `data/ch02-landing/`, and two reference tables from Volume III (`customers.csv`, `products.csv`). Everything is **simulated**, with a fixed seed (script `build/tools_ch02.py`).

The landing folder holds one file per month of 2025 (`orders_2025-01.csv` to `orders_2025-12.csv`), with one row per **order line** (line and order identifiers, date, customer, channel, product, quantity, amount with tax), and a **manifest** that gives, for each file, its delivery date and the number of rows the exporter says it wrote. As in the earlier volumes, every amount includes sales tax, at the example rate of 20%. The total of the original rows is that of Volume III: 29,827 rows, 12,946 orders, \$1,324,764 of revenue with tax in 2025.

Three months were delivered **twice**: a first, defective file, then a resend with the suffix `_v2`.

```python
man = P.manifest(LANDING)
print("files:", len(man), "| months:", man["month"].nunique(),
      "| rows announced in total:", fmt(man["announced_rows"].sum(), 0))
print(man.groupby("month").size().loc[lambda s: s > 1].rename("files").to_string())
```
<!--output-->
```text
files: 15 | months: 12 | rows announced in total: 37,074
month
2025-03    2
2025-09    2
2025-10    2
```

The files are not all clean, and that is on purpose: a format that changes during the year, a different encoding, an empty file, duplicate rows, unknown customers. You will discover them along the way, as in real life, and the complete list (the "built-in truth") is given in the chapter summary so that you can judge what your pipeline found.

> ⚠️ **Pitfall: a realistic example, not a toy.** The files are small (less than 200 KB), but the defects are the kind you really meet. A pipeline that only handles the clean case has not been tested.

## What this chapter assumes

- **SQL and Python**: Volume I, chapters 3 and 4 (we use **DuckDB**, a database that fits in one file and is queried in SQL, as a local warehouse; Volume I, section 3.6.4).
- **Cleaning and quality checks**: Volume II, chapter 1 (formats, dates, duplicates), section 3.2 (validation checks), and section 3.5 (pandera). Here we do not redo those checks: we **plug them into a chain that starts by itself**.
- **A simple automated report**: Volume IV, section 4.4 (a program that produces the week's report). This chapter is its industrial extension: everything that must surround it before we can **trust it on a Monday when you are away**.
- **Data warehouse**: chapter 1 of this volume. We refer to it for the star schema (section 1.2) and the grain (section 1.3). The target of this chapter is a minimal version of it, explained as we go.

## What is run, and what is not

All the code in this chapter runs on an ordinary machine, offline: the warehouse is a DuckDB file created in a temporary folder, the "scheduling" uses the APScheduler library with intervals of a few seconds, the API is a small service started locally on port 20120 and then stopped, and the email server is a local **test** server on port 20130: no message leaves the machine. The products that are not installed here (dbt, Airflow, Power Automate, UiPath, cloud warehouses) are **described, never run**, and every piece of code that concerns them carries the words "not run here". The menus and parameter names of these products change from one version to the next: check them in the documentation of your version.
