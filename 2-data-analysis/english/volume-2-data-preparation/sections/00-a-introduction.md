# Introduction: Why Most of the Work Happens Before the Analysis

> "A correct analysis of wrong data is a well-written mistake."

## Five files, three questions

Volume I ended with a first analysis: one quarter compared with another, by channel. We had a clean database for it: a table of orders, a table of lines, a table of customers, all of it consistent, typed, and connected by identifiers. **One Monday morning, the owner tells you that this is not the usual situation.** She puts on your desk most of what the business really knows about itself, and it is a pile of files that do not talk to each other:

- the shop's **cash register**, exported every month by software whose settings changed during the year;
- the **website**, whose platform provides an export of the orders, with its own statuses, its own formats, and a few surprises;
- the **customer file** (the CRM), fed by the checkout, the website, and imports, by several people, with no common rule;
- the **supplier's catalog**, which refers to the same items by other codes and other names;
- a **stock spreadsheet**, typed by hand, with titles, merged cells, and "ND" (no data) and "out" in the columns of numbers.

She asks you three very simple questions:

1. **"How many customers do we have?"**
2. **"How much did the website sell this year?"**
3. **"Which items are out of stock, and where do they come from?"**

These questions look harmless. Yet **each one has a wrong answer that is easy to get**, and that is precisely what this volume teaches you to avoid. We will look at two of these wrong answers right away: they show what is at stake better than any lecture.

```python hide
import os, io, glob, sqlite3, subprocess
import numpy as np
import pandas as pd

def load(name, **kw):
    return pd.read_csv(f"data/{name}", **kw)

crm = load("crm_customers.csv", dtype=str)
tcrm = load("truth_crm.csv")
site = load("site_orders.csv", dtype=str)
tsite = load("truth_site.csv")
files = sorted(glob.glob("data/register/*.csv"))
```

## The easy wrong answer

### How many customers? The file says 7,140

The CRM file is a table. The answer that comes to mind is the number of rows. Let us look.

```python
crm = pd.read_csv("data/crm_customers.csv", dtype=str)
print(len(crm), "rows;", crm["email"].nunique(), "different email addresses")
```
<!--output-->
```text
7140 rows; 6353 different email addresses
```

```python hide-code
truth = tcrm[tcrm["defects"] != "test"]
print("real customers:", truth["customer_id"].nunique(), "| test rows:", int((tcrm["defects"] == "test").sum()), "| duplicate rows:", int(tcrm["is_duplicate"].sum()))
print("share of extra rows:", round((len(crm) - truth["customer_id"].nunique()) / truth["customer_id"].nunique() * 100, 1), "%")
print("exact duplicates (all columns except the identifier, test rows left out):", int(crm[~crm["crm_id"].isin(tcrm.loc[tcrm["defects"] == "test", "crm_id"].astype(str))].drop(columns="crm_id").duplicated().sum()))
```
<!--output-->
```text
real customers: 6000 | test rows: 140 | duplicate rows: 1000
share of extra rows: 19.0 %
exact duplicates (all columns except the identifier, test rows left out): 0
```

The answer "7,140 customers" is **wrong**, and counting the different email addresses (6,353) does not fix it: the same person sometimes appears **two or three times**, with their name in capitals, with a typo, with their first name cut down to an initial, or with their first and last names swapped; their email is sometimes there, sometimes in capitals, sometimes missing. On top of that come **test rows** left behind by the website team. The truth (which we programmed, and which we will open only at the end of each study, the way a grader does) is **6,000 real customers**: the file therefore holds 19% extra rows. And none of the duplicate rows is **identical** to the original: a search for exact duplicates finds none among the real rows. Finer work is needed, first in chapter 1 (section 1.3), then in chapter 2 (section 2.5).

### How much did the website sell? The export answers 25 million dollars

The web platform's export contains one row per order, with a total amount written as text. The platform was set up with European settings, so some amounts have a decimal comma, a space for the thousands, or a dollar sign at the end (`34,92 $`, `195.40`, `1 245,00`). We convert them to numbers and add them up.

```python
site = pd.read_csv("data/site_orders.csv", dtype=str)
site["amount"] = (site["total"].str.replace("$", "").str.replace(" ", "").str.replace(",", ".")).astype(float)
print(len(site), "orders;", round(site["amount"].sum(), 2), "$")
```
<!--output-->
```text
6259 orders; 25012599.35 $
```

That makes **25 million dollars** in revenue for the website in 2025. Yet the whole business, all channels together, made about 1.3 million dollars that year. The number is absurd, and that is lucky: an error that leaps out at you gets fixed. To understand it, let us look at the monthly total.

```python hide-code
site["date"] = pd.to_datetime(site["created_at"].str.replace("T", " ").str.replace("Z", ""))
site["month"] = site["date"].dt.month
raw_month = site.groupby("month")["amount"].sum()
print("before September 15: median order", float(site.loc[site["date"] < "2025-09-15", "amount"].median()), "$ | after:", float(site.loc[site["date"] >= "2025-09-15", "amount"].median()))
print("raw revenue by month ($ thousand):", (raw_month / 1000).round(0).astype(int).to_dict())
print("export rows from September 15 on:", int((site["date"] >= "2025-09-15").sum()), "out of", len(site))
```
<!--output-->
```text
before September 15: median order 82.93 $ | after: 7808.0
raw revenue by month ($ thousand): {1: 42, 2: 35, 3: 43, 4: 44, 5: 49, 6: 51, 7: 55, 8: 38, 9: 3138, 10: 5781, 11: 6581, 12: 9156}
export rows from September 15 on: 2518 out of 6259
```

From **September 15** on, the platform gives the total **in cents** (the file does not say so, and nobody announced it): a \$78 order becomes `7800`. Before that date, the median order is \$82.93; after it, the median is 7,808, nearly a hundred times more. If we divide the amounts from September 15 on by one hundred, we get sensible orders of magnitude again, but the story does not end there: the file also contains **test orders**, **duplicate orders** (the export was run again after a failure), and **canceled** orders. None of this looks like a technical fault: these are decisions to make.

```python hide
site["amount_fixed"] = np.where(site["date"] >= "2025-09-15", site["amount"] / 100, site["amount"])
clean = site[site["customer_email"].str.strip() != "test@example.com"].drop_duplicates("order_ref")
n_test = int((site["customer_email"].str.strip() == "test@example.com").sum())
n_dup = int(site["order_ref"].duplicated().sum())
cancelled = clean[clean["status"] == "cancelled"]
print("rows:", len(site), "| tests:", n_test, "| export duplicates:", n_dup, "| orders:", len(clean))
print("revenue after conversion and cleaning:", round(float(clean["amount_fixed"].sum()), 2))
print("canceled:", len(cancelled), "worth", round(float(cancelled["amount_fixed"].sum()), 2), "$ | without canceled orders:", round(float(clean.loc[clean["status"] != "cancelled", "amount_fixed"].sum()), 2))
true = load("orders.csv").merge(load("order_lines.csv").groupby("order_id")["amount"].sum().reset_index(), on="order_id")
true25 = true[(true["channel"] == "Website") & (true["order_date"] >= "2025-01-01")]
print("truth (Volume I database):", len(true25), "orders,", round(float(true25["amount"].sum()), 2), "$")
net_month = clean.groupby("month")["amount_fixed"].sum()
print("net revenue by month ($ thousand):", (net_month / 1000).round(0).astype(int).to_dict())
```
<!--output-->
```text
rows: 6259 | tests: 60 | export duplicates: 121 | orders: 6078
revenue after conversion and cleaning: 617715.45
canceled: 181 worth 17551.32 $ | without canceled orders: 600164.13
truth (Volume I database): 6078 orders, 617715.45 $
net revenue by month ($ thousand): {1: 41, 2: 34, 3: 42, 4: 43, 5: 49, 6: 50, 7: 54, 8: 37, 9: 56, 10: 57, 11: 65, 12: 90}
```

After converting the cents and removing the 60 test orders and the 121 duplicate export rows, **6,078 orders** remain, worth **\$617,715.45**: exactly what the Volume I database holds for the website in 2025. The number is right, and we know it because we have a truth to compare it with; in real life there is none, which is why we will learn to **check** a result by cross-checking it (chapter 3) rather than against the truth.

One decision remains: among these 6,078 orders, **181 are canceled** (\$17,551.32). Should they count as revenue? It depends on the question: "what customers ordered" (we keep them), "what we collected" (we remove them: \$600,164.13). Neither answer is wrong, and **the number means nothing without its definition**.

![Monthly revenue of the website in 2025, on a logarithmic scale: from September on, the raw curve (orange) climbs up to one hundred times too high because of the change of unit; the corrected curve (blue) follows the season.](figures/ch00-website-unit.png)

```python hide
import sys
sys.path.insert(0, "build")
import style
style.setup()
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(6.6, 3.5))
months = np.arange(1, 13)
ax.plot(months, raw_month.reindex(months).values / 1000, color=style.ORANGE, marker="o", label="raw export, added up as is")
ax.plot(months, net_month.reindex(months).values / 1000, color=style.BLUE, marker="o", label="after conversion and cleaning")
ax.set_yscale("log")
ax.axvline(8.5, color=style.MUTED, lw=1, ls="--")
ax.text(8.35, 250, "in September (the 15th):\nswitch to cents", fontsize=8, color=style.MUTED, ha="right")
ax.set_xticks(months); ax.set_xlabel("month of 2025"); ax.set_ylabel("revenue ($ thousand, log scale)")
ax.legend(loc="upper left")
style.save(fig, "ch00-website-unit.png")
```
<!--output-->
```text
figure: ch00-website-unit.png
```

> 💡 **Intuition.** The two errors in this section do not come from a wrong calculation or a bad function: the program did exactly what we asked. They come from **data that do not mean what we think they mean**. That is why preparing data is not a chore that comes before the "real" work: it is analysis work, and it is the part where it is easiest to go wrong without noticing.

## The "80%" and what it covers

You will often hear that analysts spend "80% of their time preparing data". Let us be honest: **this number is not a measurement**; it is a practitioners' rule of thumb, and the real share depends on the quality of the sources, the tools, and the kind of question. What it expresses, on the other hand, is solid: in practice, **preparing, checking, and documenting take longer than calculating**, and that is where the reliability of the result is decided.

What does this work cover? Five families of activities, which are the chapters of this volume.

| Activity | The question you ask yourself | Chapter |
|---|---|---|
| **Clean** | What do I do with gaps, absurd values, duplicates, and mixed formats? | 1 |
| **Transform and merge** | How do I build useful variables, connect tables, change their shape? | 2 |
| **Check and reconcile** | Are the data of good quality? Do two sources tell the same story? | 3 |
| **Document** | Will another analyst understand where each column and each decision comes from? | 4 |
| **Protect** | What am I allowed to show, to keep, to share? | 5 (➕) |

The work matters **all the more because it is hard to see**: a brilliant analysis of a badly prepared file is worse than a modest analysis of a sound one, because it gives false confidence.

## The cycle: prepare, check, document

Preparation follows a cycle that comes back with every new dataset. You **inspect** the raw source (what does it really contain?), you **prepare** it (clean, transform, merge), you **check** it (validation, cross-checks against another source), and you **document** what you did. When a check fails, you go back to the preparation, or sometimes to the source itself (you ask the person who produced it). Only then do you **analyze**.

![The data preparation cycle: raw sources, prepare (clean, transform, merge), check (validate, reconcile), document (dictionary, lineage), reliable dataset, analysis. When a check fails, you go back to the preparation.](figures/ch00-cycle.png)

```python hide
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
fig, ax = plt.subplots(figsize=(9.2, 3.2))
ax.set_xlim(0, 10); ax.set_ylim(-0.4, 3.0); ax.axis("off")
boxes = [("Raw sources", "register, website,\nCRM, supplier, stock", style.MUTED),
         ("Prepare", "clean, transform,\nmerge", style.BLUE),
         ("Check", "validate, reconcile,\nmeasure quality", style.AQUA),
         ("Document", "dictionary, lineage,\ndecision log", style.VIOLET),
         ("Analyze", "with a reliable dataset\nand its user guide", style.ORANGE)]
xs = [0.1, 2.1, 4.1, 6.1, 8.1]
for (t, s_, col), x in zip(boxes, xs):
    ax.add_patch(FancyBboxPatch((x, 1.2), 1.75, 1.4, boxstyle="round,pad=0.04,rounding_size=0.12", fc="white", ec=col, lw=2))
    ax.text(x + 0.875, 2.2, t, ha="center", va="center", fontsize=9.6, color=col, weight="bold")
    ax.text(x + 0.875, 1.67, s_, ha="center", va="center", fontsize=7.6, color=style.INK2)
for x in xs[:-1]:
    ax.add_patch(FancyArrowPatch((x + 1.8, 1.9), (x + 2.05, 1.9), arrowstyle="-|>", mutation_scale=12, color=style.MUTED, lw=1.4))
ax.add_patch(FancyArrowPatch((5.0, 1.15), (3.0, 1.15), connectionstyle="arc3,rad=-0.5", arrowstyle="-|>", mutation_scale=12, color=style.RED, lw=1.3, ls="--"))
ax.text(4.0, 0.0, "a check fails: back to\nthe preparation, or to the source", ha="center", fontsize=8, color=style.RED, style="italic")
style.save(fig, "ch00-cycle.png")
```
<!--output-->
```text
figure: ch00-cycle.png
```

Remember two properties of this cycle. **It is iterative**: you do not clean once and for all; each check reveals a case you had not foreseen (that is how we found the cents). **It is traceable**: every transformation must be something you can explain and replay, otherwise the result is not reproducible (Volume I, introduction).

## Cleaning is a series of defensible decisions

When you correct a value, you **make a decision**, even if it seems obvious. Removing the 60 test orders is obvious. Whether to count the 181 canceled orders is not. Replacing a missing value with the mean is a choice that changes the results (section 1.6). Merging two customer records that are 90% alike is a bet.

A decision is **defensible** when it follows four rules, which we will keep to throughout the volume.

1. **It is written down.** A decision log (one line per rule: what, why, how many rows affected) is worth more than a memory.
2. **It is measured.** You know how many rows the rule changes. A rule that affects 0.3% of the file and one that affects 30% do not carry the same weight.
3. **It is reversible.** You never modify the source file: you start from it every time, with a program that produces the clean version. The raw version stays available.
4. **It is justified by the question.** It rests on what you want to measure, not on the analyst's taste.

Here is what the beginning of a log looks like for our example.

| Rule | Why | Rows affected |
|---|---|---|
| Divide the totals by 100 from September 15 on | the platform switched to cents | 2,518 |
| Remove the orders whose email is `test@example.com` | they are trials | 60 |
| Remove the export rows that repeat a reference already seen | the export was run again | 121 |
| Keep the canceled orders in "revenue ordered", remove them from "revenue collected" | two definitions, two metrics | 181 |

> ⚠️ **Pitfall.** The riskiest decision is the one you do not know you made. Silently dropping the rows that "do not go through" a calculation is a decision, and it biases the result if those rows are not missing at random (section 1.1). Whatever you set aside must always be **counted and stated**.

## Do not embellish: the ethics of preparation

One last precaution, which has more to do with honesty than with technique. **Cleaning is not embellishing.** You correct what is clearly an entry or format error; you **do not erase** a value because it gets in the way of the conclusion. Three situations call for vigilance.

- **Extreme values.** An amount of \$9,999 is probably a placeholder typed in to fill the field; a large real order is not. You check with the source before removing anything (section 1.2).
- **Gaps.** If unhappy customers answer the survey less often, dropping the nonresponses makes the result look better than reality (section 1.1).
- **People.** Wrongly merging two customer records means giving one person's history to someone else; anonymizing a file badly means exposing people (chapter 5).

In every case, **the rule is the same as in Volume I**: a result that is reproducible, sourced, and bounded. Volume II adds one requirement: **a result that knows what was done to the data**.

## What the volume contains, and how it builds on Volume I

Volume I gave you tools: a spreadsheet, SQL, Python and R, some statistics, data types and data collection. **Volume II uses them on data that are not clean**, which changes everything: the action ("join two tables") is the same, but first you have to know whether the keys are the same, whether they are unique, whether they have the same format. So you will meet `merge`, SQL joins, lookup formulas, and Power Query again, and see them differently. Whenever an idea from Volume I is needed, we cite it ("Volume I, section 4.3") without repeating it.

| Chapter | The owner's question | Contents |
|---|---|---|
| **1. Data Cleaning** | "Why doesn't this customer file add up?" | missing values, outliers, duplicates, formats; ➕ text, dates, and encoding, imputation |
| **2. Transforming and Merging Data** | "How do we connect the register, the website, and the supplier?" | derived variables, joins, aggregation, reshaping; ➕ pivoting, fuzzy matching |
| **3. Data Quality and Reconciliation** | "Do the register's numbers and the website's say the same thing?" | dimensions of quality, validation checks, reconciliation; ➕ exception reports, pandera and Great Expectations |
| **4. Documentation and Data Dictionaries** | "What if someone else takes over this work in six months?" | documenting, data dictionary; ➕ lineage and audit trails |
| **5. Data Privacy and Anonymization** (➕) | "Can I send this file to a service provider?" | personal data, pseudonymization, k-anonymity, good practices |
| **Project (workbook)** | "I want a customer file and a revenue figure I can rely on" | clean and reconcile two messy sources |

> ✅ **Key takeaways.** Data preparation is not a boring preliminary: it is where you decide what the numbers mean. Data are "clean" only **with respect to a question**; each correction is a **decision** that you must write down, measure, and be able to defend; and honest cleaning corrects errors without embellishing reality. The next section describes the volume's messy files and the working environment.

> 📒 **Practice.** Workbook, "How to use this workbook": an eight-question mini-diagnostic (spotting quality problems, missing or zero, exact or fuzzy duplicate, a join that multiplies rows, an ambiguous date, an outlier, encoding, a change of unit), with solutions, so that you know where to go back to before starting.
