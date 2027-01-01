# How to use this workbook

> "You clean by looking, you validate by cross-checking."

This workbook is the **companion to the book** of Volume II (*Data Preparation*). The book explains the ideas; the workbook puts them to work. It contains, chapter by chapter, **guided applications**, **exercises**, and their **solutions**, then the **volume project** (clean and reconcile two messy sources into one reliable dataset) and the self-assessment.

## How to work with it

1. **Read the section of the book first.** Every section that continues here ends with a line like this one:
   > 📒 **Practice.** Workbook, chapter 1: application 1.1, exercises 1.1 to 1.4.
2. **Look at the data before you correct them.** Open the file, count the rows, list the distinct values of a column, look at the first and last rows. Many errors already show at this step.
3. **Try before you look at the solution.** The questions are grouped in the *Exercises* part, the solutions in the *Solutions* part of the same chapter.
4. **Write down what you decide.** For each cleaning rule, note what it does, why, and **how many rows** it affects. This is the central habit of the volume.
5. **Check by a second route.** A total obtained with pandas is cross-checked with SQL or with another source; a gap is a signal, not a detail.
6. **Do not use the `truth_*` files to decide.** They are answer keys: you open them after doing your work, to measure what you got right and wrong.

## Numbering and levels

Each chapter of the workbook matches the chapter of the book with the same number.

| Item | Numbering | Example |
|---|---|---|
| Application | `Application N.k` | Application 2.1: first application of chapter 2 |
| Exercise | `Exercise N.k` | Exercise 2.3: third exercise of chapter 2 |
| Solution | `Solution N.k` | Solution 2.3: solution to exercise 2.3 |

Stars show how difficult an exercise is:

| Level | Meaning |
|---|---|
| ⭐ | direct application of an idea or a technique seen in the section |
| ⭐⭐ | asks you to combine two ideas, or to reason a little |
| ⭐⭐⭐ | calls for some thought, a choice of rule, or a small experiment |

An exercise names the section of the book it practices, for example "(section 1.2)".

## Data and environment

The data are those of the book, in the `data/` folder. They are all **simulated**, with fixed seeds (script `build/messy_data_a2.py`): your results will be identical to the book's. The full catalog is in the section "The Volume's Map, Data, and Environment" of the book; here are the essentials.

| File | Contents | Chapters |
|------------------------------|------------------------------|------------|
| `crm_customers.csv` | the customer file: duplicates, mixed formats, test rows | 1, 2, 3, 4, 5, project |
| `site_orders.csv`, `site_lines.csv` | export of the web platform (website, 2025) | 1, 2, 3, 4, 5, project |
| `register/` folder: `register_2025-01.csv` … `-12.csv` | monthly exports of the cash register, three different settings | 1, 2, 3, 4, project |
| `supplier_catalog.csv` | a supplier's catalog | 1, 2, 3, 4 |
| `stock_spreadsheet.xlsx` | stock levels typed into a spreadsheet | 2 |
| `customer_profiles.csv` | profiles with missing values | 1, 4, 5 |
| `entered_amounts.csv` | amounts with entry errors | 1, 3 |
| `customers.csv`, `products.csv`, `orders.csv`, `order_lines.csv` | the clean database of Volume I | all |
| `truth_*.csv`, `customer_profiles_truth.csv` | **answer keys** for each source | at the end |

> ⚠️ **The numbers are fictional.** The shop, its customers, and their names are invented. Do not draw any conclusion about the real world from these data: they are there to teach a method.

Each chapter of the workbook is **self-contained**: it starts with its imports and reloads its data. The applications are sized to run in **a few seconds** on an ordinary computer, without a network connection.

## Running the code

Work from the volume's folder (the one that contains `data/`), because the paths are relative (`data/crm_customers.csv`). You can work in a Jupyter notebook, in an editor with the `python` command, in RStudio for R, or in a database tool for SQL.

> ⚠️ **Paths.** If Python answers `FileNotFoundError`, you are almost always in the wrong folder: check with `import os; print(os.getcwd())`.

> ⚠️ **Encoding.** The register files from January to June are in `cp1252` (Windows), the later ones in UTF-8. If you read a file with the wrong encoding, you get an error (`UnicodeDecodeError`) or strange characters (`DÃ©cor`): it is a chapter 1 exercise, not a fault in your computer.

> ⚠️ **European settings.** The cash register, the CRM, and the website's platform were set up with European settings: in their files, `04/03/2025` is March 4, and `34,92 $` is \$34.92.

> ⚠️ **Excel.** The exercises that call for a spreadsheet can be done in Excel or in LibreOffice Calc (free), which reads the same files; when a menu or a function differs, the documentation of your version is the authority.

## Checking your installation

Four short blocks check that the libraries are installed and that the data load, in Python, in SQL, then in R. The version numbers may differ from ours, as long as everything runs.

**1. The Python libraries** (the volume also uses those of Volume I):

```python
import sys
from importlib import import_module
from importlib.metadata import version
print("python", sys.version.split()[0])
for p in ["numpy", "pandas", "openpyxl", "rapidfuzz", "jellyfish", "unidecode", "ftfy", "pandera"]:
    import_module(p)                              # fails if the library is missing
    print(f"{p:12s}", version(p))
```
<!--output-->
```text
python 3.13.3
numpy        2.5.3
pandas       3.0.6
openpyxl     3.1.5
rapidfuzz    3.14.6
jellyfish    1.2.1
unidecode    1.4.0
ftfy         6.3.1
pandera      0.34.1
```

**2. The data.** We load the CRM (everything as text, so that nothing is distorted) and count the register files:

```python
import glob
import pandas as pd

crm = pd.read_csv("data/crm_customers.csv", dtype=str)
print("CRM:", len(crm), "rows,", crm.shape[1], "columns")
print("register files:", len(glob.glob("data/register/register_2025-*.csv")))
```
<!--output-->
```text
CRM: 7140 rows, 11 columns
register files: 12
```

**3. A SQL query.** We copy the CRM into an in-memory SQLite database, then query it:

```python
import sqlite3
con = sqlite3.connect(":memory:")
crm.to_sql("crm", con, index=False)
```

```sql
SELECT entry_source, COUNT(*) AS row_count
FROM crm
GROUP BY entry_source
ORDER BY row_count DESC;
```
<!--output-->
```text
entry_source  row_count
    checkout       3507
     website       2965
      import        668
```

**4. The same count in R**, to check that R and the tidyverse are there:

```r
suppressPackageStartupMessages({library(readr); library(dplyr)})
crm <- read_csv("data/crm_customers.csv", col_types = cols(.default = col_character()))
print(count(crm, entry_source, sort = TRUE))
```
<!--output-->
```text
# A tibble: 3 × 2
  entry_source     n
  <chr>        <int>
1 checkout      3507
2 website       2965
3 import         668
```

You should see a version for each library, **7,140 rows** of CRM with **11 columns**, **12 register files**, and **the same table** by entry source in SQL and in R. If everything agrees, your installation is ready.

## Starting mini-diagnostic

Eight questions to check that the basic reflexes of data preparation are in place. Answer in writing, then compare with the solutions below; each solution names the section to read if you hesitate. There is no grade: the goal is to know **where to go back to** before you start.

1. Here are six rows taken from a customer file (everything is invented; the file has European settings, day first). List **all** the quality problems you see in it.

```text
 id first_name last_name                       email      city postal_code      birth
  1     Mirela   Dorvane  mirela.dorvane@example.org    City A       01234 12/03/1985
  2     MIRELA   DORVANE  MIRELA.DORVANE@EXAMPLE.ORG    city a        1234 1985-03-12
  3      Tavin    Kelmar   tavin.kelmar@courier.test    City B       05100 31/02/1990
  4      Tavin    Kelmar                         NaN     Cty B         NaN 03/04/1990
  5       Test      TEST            test@example.com    City A       01000 01/01/2000
  6     Solena   Barvert solena.barvert@mail.example المدينة ج       12345 5 May 1971
```

2. In `customer_profiles.csv`, the column `spend_2025` contains missing values. How many are there, how many customers have a spending equal to **zero**, and what can you deduce from the column `orders_2025` about the missing ones?
3. In the CRM, how many rows are **exactly** identical (all columns except `crm_id`), among the rows that are not test rows? If you normalize the email address (spaces, capitals), how many rows share their address with another one?
4. You join the shop's 120 products to the supplier's catalog by comparing the name in lowercase. How many rows do you expect? How many do you get, and why?
5. A file contains the date `03/04/2025`. Is it March 4 or April 3? How do you settle the question, and what do the CRM's birth dates written `xx/xx/yyyy` show?
6. In `entered_amounts.csv`, how many rows have an amount that differs from "quantity × unit price"? What do you need to know before you declare them wrong?
7. The file `register/register_2025-01.csv` raises a `UnicodeDecodeError` when you read it with the default settings of pandas (UTF-8). What is happening, and how do you correctly read the January file, then the July one?
8. In the website's export, the median total of an order is 82.93 before September 15 and 7,808 after. What happened, and how do you check it?

## Solutions to the mini-diagnostic

**1.** The visible problems: (a) rows 1 and 2 are the **same person** (capitals in the name and the address, city "city a", postal code that lost its zero, the same date, March 12, written in two formats), hence a **fuzzy duplicate**; (b) rows 3 and 4 are probably the same person too (same name, same city apart from a typo), with a **missing address**, a **missing postal code**, and two **different** dates; (c) the date `31/02/1990` is **impossible**; (d) `03/04/1990` is **ambiguous** (April 3, as the European settings suggest, or March 4?); (e) row 5 is a **test row** to remove; (f) row 6 writes the city in **Arabic** and the date in **words** ("5 May 1971"), two formats to unify; (g) the city "Cty B" is a **typo**. None of these corrections is difficult; the difficulty is to **spot them all** and to **decide** without spreading them to the other rows. To reread: sections 1.3 and 1.4.

```python
dates = pd.to_datetime(pd.Series(["31/02/1990", "03/04/1990", "12/03/1985"]), format="%d/%m/%Y", errors="coerce")
print(dates.dt.strftime("%Y-%m-%d").fillna("impossible").tolist())
```
<!--output-->
```text
['impossible', '1990-04-03', '1985-03-12']
```

**2.** Missing values are counted with `isna`, true zeros with a comparison:

```python
prof = pd.read_csv("data/customer_profiles.csv")
missing = prof["spend_2025"].isna()
print("missing:", int(missing.sum()), "| zeros:", int((prof["spend_2025"] == 0).sum()))
print("missing with 0 orders:", int((missing & (prof["orders_2025"] == 0)).sum()), "| with at least 1 order:", int((missing & (prof["orders_2025"] > 0)).sum()))
print("customers with zero spending who ordered:", int(((prof["spend_2025"] == 0) & (prof["orders_2025"] > 0)).sum()))
```
<!--output-->
```text
missing: 297 | zeros: 2024
missing with 0 orders: 101 | with at least 1 order: 196
customers with zero spending who ordered: 0
```

There are **297 missing values** and **2,024 zeros**. A missing value is not a zero: the zero is a piece of **information** ("spent nothing"), the missing value is an **absence** of information. The column `orders_2025` lets you **rebuild** some of the missing values: 101 of the 297 customers placed no order, so their spending is **necessarily zero**; for the other 196 (at least one order), it is strictly positive but **unknown**. No customer who ordered has zero spending: zero spending with orders would be an inconsistency. To reread: section 1.1.

**3.** Among the real rows, **no** row is exactly identical to another: a search for exact duplicates finds nothing, even though the file does contain duplicates. With a normalized address, things are different:

```python
crm = pd.read_csv("data/crm_customers.csv", dtype=str)
real = crm[crm["last_name"] != "TEST"]
print("identical rows (without crm_id, test rows left out):", int(real.drop(columns="crm_id").duplicated().sum()))
mail = real["email"].str.strip().str.lower().dropna()
shared = mail.value_counts()
print("addresses shared by several rows:", int((shared > 1).sum()), "| rows concerned:", int(shared[shared > 1].sum()))
```
<!--output-->
```text
identical rows (without crm_id, test rows left out): 0
addresses shared by several rows: 656 | rows concerned: 1333
```

After normalization, **656 addresses** are shared by **1,333 rows**. The exact search finds nothing because the duplicates are **fuzzy** (capitals, typos, initials): you have to **normalize** before comparing, then compare texts that look alike (chapter 2, section 2.5). And the address alone is not enough: some duplicate rows have no address. To reread: section 1.3.

**4.** You expect **120 rows** (one per product, with a "one-to-one" join). You get more:

```python
products = pd.read_csv("data/products.csv")
cat = pd.read_csv("data/supplier_catalog.csv")
products["key"] = products["product_name"].str.lower()
cat["key"] = cat["description"].str.strip().str.lower()
j = products.merge(cat, on="key", how="left")
print(len(products), "products ->", len(j), "rows after the join |", int(j["supplier_code"].isna().sum()), "products with no match")
```
<!--output-->
```text
120 products -> 166 rows after the join | 10 products with no match
```

You get **166 rows**: the join **multiplies** the rows because the **name is not a key**. The shop has 120 products but only 60 distinct names (each name is carried by two products at different prices): a name that appears twice on the left and twice on the right produces four rows. Ten products are left with no match (absent from the catalog, or with a description that was rewritten too much); others, absent too, end up wrongly linked to the product that shares their name. The remedy: check that the key is unique **before** joining, add a second criterion (the price), or match in another way. To reread: sections 2.2 and 2.5.

**5.** Nothing in `03/04/2025` settles the question: it is **March 4** in month-day order, **April 3** in day-month order. An American reader sees the first, a European reader the second. You decide by looking at the **other values of the same column**: if you find `25/04/2025`, the first number is a day; if you find `04/25/2025`, it is a month. Failing that, you ask the source, or you read the software's documentation. In the CRM:

```python
x = crm.loc[crm["birth_date"].str.fullmatch(r"\d{2}/\d{2}/\d{4}"), "birth_date"]
a, b = x.str[:2].astype(int), x.str[3:5].astype(int)
print("dates xx/xx/yyyy:", len(x), "| first number > 12 (surely a day):", int((a > 12).sum()), "| second number > 12 (month first):", int((b > 12).sum()), "| ambiguous:", int(((a <= 12) & (b <= 12)).sum()))
```
<!--output-->
```text
dates xx/xx/yyyy: 4674 | first number > 12 (surely a day): 2083 | second number > 12 (month first): 634 | ambiguous: 1969
```

The column mixes **the two orders**: 2,083 dates have a first number above 12 (day-month order), 634 have a second number above 12 (month-day order), and **1,969 are ambiguous** (including the 140 test rows, all dated `01/01/2000`). So you do not apply a single format to the whole column; you read each certain date in its own order, and you report the others as **unresolved** rather than making them up (no column of the CRM, not even the entry source, can settle them). To reread: section 1.4.

**6.** You compare the amount with the quantity multiplied by the price:

```python
m = pd.read_csv("data/entered_amounts.csv")
l = pd.read_csv("data/order_lines.csv", usecols=["line_id", "discount_pct"]).set_index("line_id")
m["discount"] = m["line_id"].map(l["discount_pct"])
without = (m["amount"] - m["quantity"] * m["unit_price"]).abs() >= 0.01
with_discount = (m["amount"] - (m["quantity"] * m["unit_price"] * (1 - m["discount"] / 100)).round(2)).abs() >= 0.01
print("gaps ignoring the discount:", int(without.sum()), "| taking the discount into account:", int(with_discount.sum()))
print("discounted lines:", int((m["discount"] > 0).sum()), "| values 9999:", int((m["amount"] == 9999).sum()), "| negative:", int((m["amount"] < 0).sum()), "| zero:", int((m["amount"] == 0).sum()))
```
<!--output-->
```text
gaps ignoring the discount: 1103 | taking the discount into account: 85
discounted lines: 1030 | values 9999: 9 | negative: 22 | zero: 10
```

Without precautions, **1,103** rows differ; but **1,030** lines have a discount, which explains most of the gaps. Once the discount is taken into account, only **85** are left, and these are the real anomalies (shifted decimal point, flipped sign, zero, value 9999). So before you declare a value wrong, you must know the **rule** that connects the columns. You cross-check **inside** the data first. To reread: section 1.2.

**7.** pandas reads in UTF-8 by default, but the January file is encoded in `cp1252`: there, the letter `é` of `Décor` is not written with the same bytes, and the reading fails. If you specify `cp1252`, the file reads correctly. The July file is in UTF-8 with a **BOM** (byte order mark): read with the wrong encoding, it shows strange symbols at the start of the first line; read in `utf-8-sig`, it is clean.

```python
raw = open("data/register/register_2025-01.csv", "rb").read()
try:
    raw.decode("utf-8")
except UnicodeDecodeError as e:
    print(type(e).__name__, "-", str(e)[:48])
print(repr(raw.decode("cp1252").splitlines()[3][:30]))
july = open("data/register/register_2025-07.csv", "rb").read()
print(repr(july.decode("cp1252").splitlines()[0][:34]), "|", repr(july.decode("utf-8-sig").splitlines()[0][:34]))
```
<!--output-->
```text
UnicodeDecodeError - 'utf-8' codec can't decode byte 0xe9 in position
'Ticket no.;Date;Time;Item;Cate'
'ï»¿Register export - Shop;;;;;;;' | 'Register export - Shop;;;;;;;'
```

The rule: **never guess**. Try UTF-8, look at the result, and handle each file according to its encoding (section 1.5). A good reflex is to **note the encoding** of each source in the documentation (chapter 4). To reread: sections 1.4 and 1.5.

**8.** From September 15 on, the platform gives the total **in cents** (a \$78 order is written `7800`). The median is multiplied by nearly one hundred. You check it by looking at the **distribution by period** and by comparing it with an independent source:

```python
site = pd.read_csv("data/site_orders.csv", dtype=str)
site["amount"] = site["total"].str.replace("$", "").str.replace(" ", "").str.replace(",", ".").astype(float)
site["date"] = pd.to_datetime(site["created_at"].str.replace("T", " ").str.replace("Z", ""))
print("median before September 15:", float(site.loc[site["date"] < "2025-09-15", "amount"].median()), "| after:", float(site.loc[site["date"] >= "2025-09-15", "amount"].median()))
```
<!--output-->
```text
median before September 15: 82.93 | after: 7808.0
```

The check that would have revealed it: **compare a total with a known order of magnitude** (one month's revenue cannot be a hundred times the previous month's), or with the total of another source (the orders database). The correction (divide by 100 from the switch date on) is a **decision** to record in the log. To reread: sections 1.4 and 3.2.

> ✅ **Key takeaways.** If you spotted most of the defects in questions 1 to 3, your eye for cleaning is in place; questions 4 to 6 test **checking** reflexes (uniqueness of a key, ambiguity of a format, internal rule that connects the columns); questions 7 and 8 test your **method** (never guess an encoding, check an order of magnitude). Chapter 1 takes up almost all of these points; chapter 2 details question 4, and chapter 3 the checks of question 8.


---

# Chapter 1: Data Cleaning — exercises and applications

> 🧭 This chapter of the workbook extends chapter 1 of the book. The **applications** are small guided studies on the shop's messy files, to be redone step by step; the **exercises** (⭐ easy, ⭐⭐ medium, ⭐⭐⭐ longer) ask you to produce a result yourself, with a detailed solution at the end of the chapter. The `truth_*` files serve only to **judge** a cleaning: open them at the end, like an answer key. All the code can be replayed in one go, in order.

```python
import os, io, re, sys, glob, tempfile
import numpy as np, pandas as pd
sys.path.insert(0, "build")
import tools_ch01 as C
D = os.environ["DATA"]
profile = pd.read_csv(os.path.join(D, "customer_profiles.csv"))
truth = pd.read_csv(os.path.join(D, "customer_profiles_truth.csv"))
```

## Applications

### Application 1.1 — Profiling a file before any calculation (sections 1.1.1 and 1.1.2)

**Goal.** An analyst's first move is a **profile** of the file: how many rows, which types, how many missing values, which special values. You do it **before** computing anything at all.

**Step 1: a profile by column.** A small function that summarizes each column: type, missing values, distinct values, minimum, and maximum.

```python
def profile_table(t):
    p = pd.DataFrame({"type": t.dtypes.astype(str), "missing": t.isna().sum(), "share_%": (t.isna().mean() * 100).round(1), "distinct": t.nunique()})
    p["min"] = [t[c].min() if pd.api.types.is_numeric_dtype(t[c]) else "" for c in t.columns]
    p["max"] = [t[c].max() if pd.api.types.is_numeric_dtype(t[c]) else "" for c in t.columns]
    return p
print(profile_table(profile).to_string())
```
<!--output-->
```text
                        type  missing  share_%  distinct     min       max
customer_id            int64        0      0.0      6000       1      6000
age                    int64        0      0.0        68      18        85
acquisition_channel      str        0      0.0         3                  
annual_income        float64     1039     17.3       555  6900.0  104400.0
orders_2025            int64        0      0.0        24       0        25
spend_2025           float64      297      5.0      2838     0.0   3382.33
avg_satisfaction     float64      562      9.4       312     1.0       5.0
site_minutes         float64        0      0.0       533     0.2      86.4
```

**Reading the result.** Three columns have missing values (income, spending, satisfaction). The columns without holes still have **values to look at**: the minimum of `age`, the maximum of `site_minutes`, any zeros.

**Step 2: the special values of a column of amounts.** The file `entered_amounts.csv` contains amounts typed by hand. We look for the values that **resemble** codes rather than amounts: zeros, negatives, 9999.

```python
entered = pd.read_csv(os.path.join(D, "entered_amounts.csv"))
print("zero amounts:", int((entered["amount"] == 0).sum()), "| negative:", int((entered["amount"] < 0).sum()), "| equal to 9999:", int((entered["amount"] == 9999).sum()))
print("amounts above $1,000:", int((entered["amount"] > 1000).sum()))
```
<!--output-->
```text
zero amounts: 10 | negative: 22 | equal to 9999: 9
amounts above $1,000: 28
```

**Reading the result.** Zeros, negatives, and "9999" are not plausible amounts for a shop whose average line is worth about forty dollars: they are **suspects** to examine (section 1.2), not missing values. You **list** them; you do not replace them yet.

**Step 3: what can be deduced.** Customers with no order necessarily spent \$0.

```python
no_order = profile["orders_2025"] == 0
deduced = profile["spend_2025"].where(~no_order, 0.0)
print("spending values missing before:", int(profile["spend_2025"].isna().sum()), "| after deduction:", int(deduced.isna().sum()))
```
<!--output-->
```text
spending values missing before: 297 | after deduction: 196
```

**Your turn.** Apply `profile_table` to the file `crm_customers.csv` read **without** `dtype=str`, then with `dtype=str`, and compare the types you get (exercise 1.1).

### Application 1.2 — Testing the missingness mechanism (section 1.1.3)

**Goal.** For each column with holes, determine whether the absence depends on **what we know** (MAR) or looks random.

**Step 1: a chi-square test by column and by variable.**

```python
from scipy.stats import chi2_contingency
profile["age_class"] = pd.cut(profile["age"], [0, 29, 44, 59, 200], labels=["under 30", "30-44", "45-59", "60 and over"])
profile["order_class"] = pd.cut(profile["orders_2025"], [-1, 0, 3, 10, 1000], labels=["0", "1 to 3", "4 to 10", "more than 10"])
for col in ["spend_2025", "annual_income", "avg_satisfaction"]:
    ps = {v: chi2_contingency(pd.crosstab(profile[v], profile[col].isna()))[1] for v in ["age_class", "acquisition_channel", "order_class"]}
    print(f"{col:17s}", {k: float(f"{p:.2g}") for k, p in ps.items()})
```
<!--output-->
```text
spend_2025        {'age_class': 0.72, 'acquisition_channel': 0.53, 'order_class': 0.54}
annual_income     {'age_class': 7.2e-49, 'acquisition_channel': 1.4e-09, 'order_class': 0.13}
avg_satisfaction  {'age_class': 0.76, 'acquisition_channel': 0.36, 'order_class': 0.28}
```

**Reading the result.** Income depends on age and on channel (tiny p-values). **Spending** depends neither on age, nor on channel, nor on the number of orders (0.72, 0.53, 0.54): the absence is compatible with chance, including among the customers with no order (101 out of 2,125, or 4.8%, against 5.1% elsewhere). Those 101 holes, out of 297, can be **deduced** all the same: the deduction rests on a logical rule, not on the mechanism. **Satisfaction** depends on nothing visible.

**Step 2: predicting the absence.** Another way to test MAR: try to **predict** the absence from the known columns. An area under the ROC curve (the probability that a customer whose value is missing receives a higher score than a customer whose value is known) close to 0.5 means "no better than chance".

```python
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
X = pd.get_dummies(profile[["age", "acquisition_channel", "orders_2025", "site_minutes"]], drop_first=True).astype(float)
for col in ["annual_income", "spend_2025", "avg_satisfaction"]:
    y = profile[col].isna().astype(int)
    p = LogisticRegression(max_iter=2000).fit((X - X.mean()) / X.std(), y).predict_proba((X - X.mean()) / X.std())[:, 1]
    print(f"{col:17s} area under the ROC curve for predicting the absence: {roc_auc_score(y, p):.3f}")
```
<!--output-->
```text
annual_income     area under the ROC curve for predicting the absence: 0.618
spend_2025        area under the ROC curve for predicting the absence: 0.524
avg_satisfaction  area under the ROC curve for predicting the absence: 0.521
```

**Reading the result.** A value of 0.62 for income, clearly above 0.5, confirms that the absence can be **predicted** from age and channel (MAR). The values close to 0.5 for spending (0.52) and for satisfaction (0.52) do **not** prove that the mechanism is random: for satisfaction, it depends on the missing value itself (MNAR), which is invisible here.

**Step 3: the truth (only to judge, at the end).**

```python
true_class = pd.cut(truth["avg_satisfaction"], [0, 2.5, 3.5, 4.5, 5.01], labels=["≤ 2.5", "2.5-3.5", "3.5-4.5", "> 4.5"])
print((profile["avg_satisfaction"].isna().groupby(true_class, observed=True).mean() * 100).round(1).to_string())
```
<!--output-->
```text
avg_satisfaction
≤ 2.5      37.6
2.5-3.5     7.5
3.5-4.5     8.9
> 4.5       7.1
```

**Your turn.** Repeat the test for `spend_2025`, keeping only the customers **who placed an order**: is the absence random there? (exercise 1.3)

### Application 1.3 — Detecting outliers: a precision/recall trade-off (sections 1.2.2 and 1.2.3)

**Goal.** See how the threshold of a statistical method shifts the balance between "too many false alarms" and "missed anomalies", and compare with the business rule.

**Step 1: prepare.**

```python
entered = entered.merge(pd.read_csv(os.path.join(D, "truth_amounts.csv")), on="line_id")
entered["true_anomaly"] = entered["anomaly"].notna()
m = entered["amount"]
mad = (m - m.median()).abs().median()
score = (0.6745 * (m - m.median()) / mad).abs()
print("injected anomalies:", int(entered["true_anomaly"].sum()), "out of", len(entered), "| MAD:", round(mad, 2))
```
<!--output-->
```text
injected anomalies: 85 out of 6000 | MAD: 17.47
```

**Step 2: sweep the threshold of the robust z-score.**

```python
for threshold in (2, 3.5, 5, 10, 20, 50):
    flag = score > threshold
    hits = int((flag & entered["true_anomaly"]).sum())
    print(f"threshold {threshold:>4}: flagged {int(flag.sum()):4d} | precision {hits / flag.sum() * 100:5.1f}% | recall {hits / entered['true_anomaly'].sum() * 100:5.1f}%")
```
<!--output-->
```text
threshold    2: flagged  695 | precision   9.6% | recall  78.8%
threshold  3.5: flagged  324 | precision  17.0% | recall  64.7%
threshold    5: flagged  150 | precision  34.0% | recall  60.0%
threshold   10: flagged   68 | precision  67.6% | recall  54.1%
threshold   20: flagged   33 | precision 100.0% | recall  38.8%
threshold   50: flagged   26 | precision 100.0% | recall  30.6%
```

**Reading the result.** The higher the threshold, the more **precision** increases (only blatant cases are flagged) and the more **recall** falls (discreet anomalies are missed). No threshold gives both a precision and a recall close to 100%, because the distribution of the legitimate amounts itself has a long tail.

**Step 3: the business rule.**

```python
ratio = entered["amount"] / (entered["quantity"] * entered["unit_price"])
suspect = ~ratio.between(0.795, 1.005)
hits = int((suspect & entered["true_anomaly"]).sum())
print("business rule: flagged", int(suspect.sum()), "| precision", round(hits / suspect.sum() * 100, 1), "% | recall", round(hits / entered["true_anomaly"].sum() * 100, 1), "%")
```
<!--output-->
```text
business rule: flagged 85 | precision 100.0 % | recall 100.0 %
```

**Step 4: the effect on the total.**

```python
corrected = np.where(suspect, entered["quantity"] * entered["unit_price"], entered["amount"])
true_total = entered["true_amount"].sum()
print("total entered:", round(entered["amount"].sum()), "| corrected by the rule:", round(corrected.sum()), "| true:", round(true_total), "| gap of the corrected total:", round((corrected.sum() / true_total - 1) * 100, 2), "%")
```
<!--output-->
```text
total entered: 447950 | corrected by the rule: 255711 | true: 255631 | gap of the corrected total: 0.03 %
```

**Your turn.** Add a second rule (strictly positive amount and quantity between 1 and 10) and check what it flags beyond, or short of, the first one.

### Application 1.4 — Removing duplicate website orders, with a log (section 1.3.2)

**Goal.** Build a function that **cleans** the website's export **and** keeps a trace of what it removes.

**Step 1: the three reasons for removing a row.**

```python
site = pd.read_csv(os.path.join(D, "site_orders.csv"), dtype=str)
def clean_site(t):
    log = []
    no_duplicates = t.drop_duplicates("order_ref")
    log.append(("export duplicate", t[t.duplicated("order_ref")]))
    test = no_duplicates["customer_email"].str.strip().str.lower().eq("test@example.com")
    log.append(("test order", no_duplicates[test]))
    rest = no_duplicates[~test]
    canceled = rest["status"].str.lower().eq("cancelled")
    log.append(("canceled order", rest[canceled]))
    return rest[~canceled], log
clean, log = clean_site(site)
print("rows before:", len(site), "| after:", len(clean))
```
<!--output-->
```text
rows before: 6259 | after: 5897
```

**Step 2: the log.**

```python
for reason, rows in log:
    print(f"{reason:18s} {len(rows):4d} rows")
print("sum:", sum(len(l) for _, l in log), "= rows removed:", len(site) - len(clean))
```
<!--output-->
```text
export duplicate    121 rows
test order           60 rows
canceled order      181 rows
sum: 362 = rows removed: 362
```

**Reading the result.** The sum of the rows in the log is **equal** to the number of rows removed: nothing disappeared without an explanation. This is the property to require of any cleaning.

**Step 3: common-sense checks.** Do two rows with the same `order_ref` always have the same content? Are there orders without an email?

```python
duplicates = site[site["order_ref"].duplicated(keep=False)]
print("repeated references whose content differs:", int((duplicates.groupby("order_ref").apply(lambda g: len(g.drop_duplicates()) > 1)).sum()))
print("orders without an email:", int(site["customer_email"].isna().sum()), "| statuses:", sorted(site["status"].str.lower().unique()))
```
<!--output-->
```text
repeated references whose content differs: 0
orders without an email: 0 | statuses: ['cancelled', 'paid']
```

**Your turn.** Add a fourth reason to the function: an order whose total is 0 or negative.

### Application 1.5 — Detecting and correcting the change of unit (section 1.4.2)

**Goal.** Find the date of a change of unit **without inspecting the file by hand**, correct it, and check the result.

**Step 1: convert the amounts and date the orders.**

```python
def number(text):
    return float(text.replace("$", "").replace(" ", "").replace(",", ".").strip())
site["total_n"] = site["total"].map(number)
site["dt"] = pd.to_datetime(site["created_at"].str.replace("Z", "", regex=False), format="mixed")
daily = site.set_index("dt")["total_n"].resample("D").median()
print(daily.describe().round(0).to_string())
```
<!--output-->
```text
count      365.0
mean      2453.0
std       3793.0
min         25.0
25%         75.0
50%         98.0
75%       6314.0
max      12742.0
```

**Step 2: look for the break, as a ratio to the median of the previous fourteen days.**

```python
previous = daily.rolling(14, min_periods=7).median().shift(1)
ratio = daily / previous
break_day = ratio[ratio > 20].index[0]
print("first day when the median amount exceeds 20 times that of the previous 14 days:", break_day.date())
print("ratio on that day:", round(ratio[break_day], 1), "| ratios above 20:", int((ratio > 20).sum()))
```
<!--output-->
```text
first day when the median amount exceeds 20 times that of the previous 14 days: 2025-09-15
ratio on that day: 149.7 | ratios above 20: 7
```

**Reading the result.** The break is detected **by a calculation**, not by eye: on September 15, the median amount is nearly 150 times that of the previous fourteen days (a factor of the order of 100, blurred by the variability of a daily median), which points to the switch from dollars to cents. Seven days exceed the threshold of 20: the first days after the break, as long as the moving median is still dominated by the old amounts in dollars.

**Step 3: correct and check.**

```python
site["corrected_total"] = np.where(site["dt"] >= break_day, site["total_n"] / 100, site["total_n"])
site_truth = pd.read_csv(os.path.join(D, "truth_site.csv")).drop_duplicates("order_ref")
x = site.merge(site_truth[site_truth["defect"] != "test"], on="order_ref")
print("largest gap with the truth: $", round((x["corrected_total"] - x["true_total"]).abs().max(), 4), "over", len(x), "rows")
```
<!--output-->
```text
largest gap with the truth: $ 0.0 over 6199 rows
```

**Step 4: the website's monthly revenue, before and after.**

```python
site["month"] = site["dt"].dt.strftime("%Y-%m")
clean = site.drop_duplicates("order_ref")
clean = clean[~clean["customer_email"].str.strip().str.lower().eq("test@example.com") & (clean["status"].str.lower() != "cancelled")]
print(clean.groupby("month")[["total_n", "corrected_total"]].sum().round(0).astype(int).to_string())
```
<!--output-->
```text
         total_n  corrected_total
month                            
2025-01    40221            40221
2025-02    32746            32746
2025-03    40821            40821
2025-04    41828            41828
2025-05    47471            47471
2025-06    48555            48555
2025-07    52340            52340
2025-08    36278            36278
2025-09  3012754            54524
2025-10  5499972            55000
2025-11  6288428            62884
2025-12  8749607            87496
```

**Your turn.** What happens if you correct "by eye", dividing by one hundred all the values above \$1,000? (exercise 1.8)

### Application 1.6 — Reading the twelve register files and reconciling them (sections 1.3.3 and 1.4.6)

**Goal.** Read the twelve monthly exports with the function `read_register`, then **explain**, month by month, the gap with the displayed total.

**Step 1: read and check.**

```python
files = sorted(glob.glob(os.path.join(D, "register", "*.csv")))
reg = pd.concat([C.read_register(f)[0].assign(month=os.path.basename(f)[9:16]) for f in files], ignore_index=True)
totals = {os.path.basename(f)[9:16]: C.read_register(f)[1] for f in files}
print("lines read:", len(reg), "| empty amounts:", int(reg["amount"].isna().sum()), "| columns:", list(reg.columns))
```
<!--output-->
```text
lines read: 12678 | empty amounts: 399 | columns: ['ticket', 'date', 'time', 'item', 'category', 'quantity', 'unit_price', 'amount', 'order_id', 'month', 'discount_pct']
```

**Step 2: match each line with a line of the database (with a rank).**

```python
products = pd.read_csv(os.path.join(D, "products.csv"))[["product_id", "product_name"]]
base = pd.read_csv(os.path.join(D, "order_lines.csv")).merge(pd.read_csv(os.path.join(D, "orders.csv"))[["order_id", "channel", "order_date"]], on="order_id").merge(products, on="product_id")
base = base[(base["channel"] == "Shop") & (base["order_date"] >= "2025-01-01")].copy()
base["item"], reg["item"] = base["product_name"].str.lower(), reg["item"].str.lower()
key = ["order_id", "item", "quantity", "unit_price"]
for t in (reg, base):
    t["rank"] = t.groupby(key).cumcount()
r = reg.merge(base[key + ["rank", "amount"]].rename(columns={"amount": "base_amount"}), on=key + ["rank"], how="left", indicator=True)
print(r["_merge"].value_counts().to_string())
```
<!--output-->
```text
_merge
both          12611
left_only        67
right_only        0
```

**Step 3: each month's gap, explained.**

```python
r["double"] = r["_merge"] == "left_only"
r["recovered"] = np.where(r["amount"].isna() & ~r["double"], r["base_amount"], 0.0)
g = r.groupby("month").apply(lambda t: pd.Series({"sum_read": t["amount"].sum(), "doubles": t.loc[t["double"], "amount"].sum(), "empty_recovered": t["recovered"].sum()}))
g["rebuilt"] = g["sum_read"] - g["doubles"] + g["empty_recovered"]
g["displayed_total"] = pd.Series(totals)
g["gap_left"] = (g["displayed_total"] - g["rebuilt"]).round(2)
print(g.round(2).to_string())
```
<!--output-->
```text
         sum_read  doubles  empty_recovered   rebuilt  displayed_total  gap_left
month                                                                           
2025-01  37826.31   245.22          1301.32  38882.41         38882.41       0.0
2025-02  32273.46     0.00           805.95  33079.41         33079.41       0.0
2025-03  37863.67   135.26          1310.49  39038.90         39038.90       0.0
2025-04  45426.14   671.69          1078.12  45832.57         45832.57       0.0
2025-05  43381.31   291.72          1816.33  44905.92         44905.92       0.0
2025-06  42277.42   236.32          1077.06  43118.16         43118.16       0.0
2025-07  41035.68   144.25           704.39  41595.82         41595.82       0.0
2025-08  42350.83   451.37           974.04  42873.50         42873.50       0.0
2025-09  45600.67   321.44          1075.02  46354.25         46354.25       0.0
2025-10  49839.95    82.00          1563.53  51321.48         51321.48       0.0
2025-11  59096.64   243.54          1733.52  60586.62         60586.62       0.0
2025-12  70924.34   303.48          2764.01  73384.87         73384.87       0.0
```

**Reading the result.** The remaining gap is **zero for each of the twelve months**: not only the overall total, but each file is rebuilt to the cent. A detailed reconciliation, month by month, locates an error if one occurs (a month whose remaining gap would not be zero).

**Your turn.** Which month has the most duplicated lines? The most empty amounts?

### Application 1.7 — Cleaning the CRM's customer file (sections 1.4.4, 1.4.5, and 1.5)

**Goal.** Put the corrections of section 1.4 and section 1.5 together into a **single process**, which produces a clean table and a **check table**.

**Step 1: read as text, remove the test rows.**

```python
crm = pd.read_csv(os.path.join(D, "crm_customers.csv"), dtype=str)
test = crm["email"].str.strip().str.lower().eq("test@example.com")
crm = crm[~test].copy()
print("rows:", len(test), "| test rows removed:", int(test.sum()), "| remaining:", len(crm))
```
<!--output-->
```text
rows: 7140 | test rows removed: 140 | remaining: 7000
```

**Step 2: normalize the columns.**

```python
def clean_city(s):
    s = s.strip()
    return "City " + chr(65 + C.AR.index(s.split()[-1])) if s.startswith("المدينة") else C.normalize_city(s)
crm["clean_city"] = crm["city"].map(clean_city)
crm["zip"] = crm["postal_code"].str.zfill(5)
crm["clean_email"] = crm["email"].str.strip().str.lower()
crm["tel"] = crm["phone"].map(lambda s: (lambda ch: ch if re.fullmatch(r"0\d{9}", ch) else None)(("0" + re.sub(r"\D", "", s)[2:]) if s.startswith("+") else re.sub(r"\D", "", s)))
crm["birth"] = crm["birth_date"].map(lambda s: C.mixed_date(s, american=bool(re.fullmatch(r"\d\d/\d\d/\d{4}", s)) and int(s[3:5]) > 12))
crm["consent"] = crm["marketing_consent"].str.strip().str.lower().map({"yes": True, "y": True, "1": True, "true": True, "no": False})
print(crm[["clean_city", "zip", "tel", "birth", "consent"]].isna().sum().to_string())
```
<!--output-->
```text
clean_city       0
zip            424
tel              0
birth           44
consent       2161
```

**Step 3: the check table.**

```python
rules = {"recognized city": crm["clean_city"].str.fullmatch(r"City [A-T]"),
         "5-digit postal code (if filled in)": crm["zip"].isna() | crm["zip"].str.fullmatch(r"\d{5}"),
         "valid email (if filled in)": crm["clean_email"].isna() | crm["clean_email"].str.fullmatch(r"(?!.*\.\.)[\w.+-]+@[\w-]+\.[\w.]+"),
         "readable birth date": crm["birth"].notna(),
         "birth between 1920 and 2010": crm["birth"].isna() | crm["birth"].between("1920-01-01", "2010-12-31")}
checks = pd.DataFrame({"violations": {k: int((~v).sum()) for k, v in rules.items()}})
checks["share_%"] = (checks["violations"] / len(crm) * 100).round(2)
print(checks.to_string())
```
<!--output-->
```text
                                    violations  share_%
recognized city                              0     0.00
5-digit postal code (if filled in)           0     0.00
valid email (if filled in)                  95     1.36
readable birth date                         44     0.63
birth between 1920 and 2010                 24     0.34
```

**Step 4: remove duplicates by email, keeping the most complete row.**

```python
with_email = crm[crm["clean_email"].notna()].copy()
with_email["missing"] = with_email[["tel", "zip", "birth"]].isna().sum(axis=1)
merged = with_email.sort_values(["clean_email", "missing"]).groupby("clean_email", as_index=False).first()
print("rows with an email:", len(with_email), "| after merging:", len(merged), "| rows without an email (kept as they are):", int(crm["clean_email"].isna().sum()))
```
<!--output-->
```text
rows with an email: 6769 | after merging: 6092 | rows without an email (kept as they are): 231
```

**Your turn.** How many customers are there after merging, if you count each row without an email as a separate customer? Compare with the 6,000 customers of the truth: what does the gap teach you?

### Application 1.8 — Comparing imputations with the truth, using your own holes (section 1.6)

**Goal.** To **choose** an imputation method, you test it on holes that you have made **yourself** in complete data, varying the mechanism.

**Step 1: manufacture three missingness mechanisms on income (complete in the truth).**

```python
rng = np.random.default_rng(1)
inc = truth["annual_income"]
p_mar = np.where(truth["age"] < 30, 0.35, 0.12)                        # depends on age, which is known
p_mnar = 0.08 + 0.35 * (inc > inc.quantile(0.75))                      # depends on income itself
masks = {"MCAR": rng.random(len(inc)) < 0.17, "MAR": rng.random(len(inc)) < p_mar, "MNAR": rng.random(len(inc)) < p_mnar}
print({k: round(float(v.mean()) * 100, 1) for k, v in masks.items()}, "% missing")
```
<!--output-->
```text
{'MCAR': 17.3, 'MAR': 15.7, 'MNAR': 17.6} % missing
```

**Step 2: three imputation methods.**

```python
from sklearn.linear_model import LinearRegression
X = pd.get_dummies(truth[["age", "acquisition_channel", "orders_2025", "site_minutes"]], drop_first=True).astype(float)
age_class = pd.cut(truth["age"], [0, 29, 44, 59, 200])
def impute(mask):
    obs = inc.where(~mask)
    return {"mean": pd.Series(obs.mean(), index=inc.index),
            "mean by age": obs.groupby(age_class, observed=True).transform("mean"),
            "regression": pd.Series(LinearRegression().fit(X[~mask], inc[~mask]).predict(X), index=inc.index)}
```

**Step 3: bias of the mean and error, by mechanism and by method.**

```python
rows = []
for mech, mask in masks.items():
    for name, imp in impute(mask).items():
        full = inc.where(~mask, imp)
        rows.append((mech, name, round(full.mean() - inc.mean()), round(np.sqrt(((imp[mask] - inc[mask]) ** 2).mean()))))
print(pd.DataFrame(rows, columns=["mechanism", "method", "bias_of_mean_$", "typical_error_$"]).to_string(index=False))
```
<!--output-->
```text
mechanism      method  bias_of_mean_$  typical_error_$
     MCAR        mean               4            11397
     MCAR mean by age              28            10843
     MCAR  regression              48            10839
      MAR        mean             251            10869
      MAR mean by age             -33             9934
      MAR  regression             -19             9851
     MNAR        mean           -1749            15767
     MNAR mean by age           -1574            14586
     MNAR  regression           -1558            14460
```

**Reading the result.** Under **MCAR**, all three methods recover the mean. Under **MAR**, the simple mean is biased, while the methods that use age correct the bias. Under **MNAR** (high incomes are missing more often), **no** method recovers the mean: they all underestimate income, because the information about what is missing disappeared along with the values.

**Your turn.** Repeat with ten different seeds and look at the variability of the bias: does the conclusion depend on the luck of one seed?

## Exercises

### Exercise 1.1 ⭐ — Two readings of the same file (section 1.1.1)

Read `crm_customers.csv` once **without** any option, then a second time with `dtype=str`. For the column `postal_code`, compare the type obtained and the number of missing values. What becomes of a code that starts with 0?

### Exercise 1.2 ⭐⭐ — Deduce before you impute (section 1.1.2)

In `customer_profiles.csv`, check the rule "spending is zero if and only if there is no order" on the customers whose spending is **known**. How many customers break it? What do you conclude about deducing the 101 missing spending values?

### Exercise 1.3 ⭐⭐ — The mechanism behind missing spending (section 1.1.3)

Among the customers **who placed at least one order**, is spending missing at random? Test its dependence on age class and on acquisition channel with a chi-square test, and compute the share of missing values.

### Exercise 1.4 ⭐ — The thresholds by hand (section 1.2.2)

For the nine amounts 20, 25, 30, 35, 40, 45, 50, 60, and 260: compute by hand the quartiles (with the median of each half, or with pandas' linear interpolation), the interquartile range, and the thresholds of the 1.5 × IQR rule, then the classic z-score of 260 and its robust z-score. What does each method flag?

### Exercise 1.5 ⭐⭐ — Capping at 95%, 99%, 99.9% (section 1.2.4)

On the **true** annual spending (`customer_profiles_truth.csv`), cap the values at the 95th, 99th, and 99.9th percentiles. For each cap, give the mean, the standard deviation, and the share of revenue that is "cut off".

### Exercise 1.6 ⭐ — Duplicates in a small table (section 1.3.1)

Here is a table of six rows. How many exact duplicates are there? How many if you look only at `ticket` and `item`? What does `keep=False` do?

```python
small = pd.DataFrame({"ticket": ["T1", "T1", "T2", "T2", "T3", "T3"], "item": ["Vase", "Vase", "Throw", "Bowl", "Bowl", "Bowl"],
                      "quantity": [1, 1, 2, 1, 1, 2], "amount": [20.0, 20.0, 60.0, 15.0, 15.0, 30.0]})
```

### Exercise 1.7 ⭐⭐ — The most recent or the most complete? (section 1.3.4)

On the CRM (without the test rows), group the rows by normalized email. Compare two merging rules: for each email, keep the row with the most **recent** `signup_date`, or the most **complete** row (the fewest empty columns). In each case, how many postal codes are missing after merging?

### Exercise 1.8 ⭐⭐ — Correcting "by eye" (section 1.4.2)

In the website's export, correct the change of unit by dividing by 100 **all** the values above \$1,000 (and nothing else). Compare the result with the truth: how many orders are badly corrected, and in which direction? Why is a **dated** correction better?

### Exercise 1.9 ⭐⭐⭐ — A thirteenth file (section 1.4.6)

In January 2026, the cash register software sends a file in yet another format: tab separator, dates as `YYYY-MM-DD`. Here is its content (written to a temporary file by the code below). `C.read_register` cannot read it. Write a **more general** version of the function, which detects the separator among `;`, `,`, and tab, as well as the date format, then check the displayed total.

```python
content = "Register export - Shop\t\t\t\t\t\t\t\nPeriod: January 2026\t\t\t\t\t\t\t\n\t\t\t\t\t\t\t\nTicket\tDate\tTime\tItem\tCategory\tQty\tUnit price\tAmount\nT90001\t2026-01-02\t10:05\tThrow nordic\tHome\t1\t22.56\t22.56\nT90001\t2026-01-02\t10:05\tVase matte\tDécor\t2\t14.90\t29.80\n\t\t\t\t\t\tTotal\t52.36\n"
folder = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"))
file13 = os.path.join(folder, "register_2026-01.csv")
open(file13, "w", encoding="utf-8").write(content)
```

### Exercise 1.10 ⭐⭐ — Normalizing phone numbers (section 1.5.3)

Apply a normalization to ten digits starting with 0 to the numbers below (mixed formats, two of them invalid). Which ones do you **reject**, and why?

```python
numbers = ["01 23 45 67 89", "01.23.45.67.89", "0123456789", "(0)1 23456789", "+99 1 23 45 67 89", "12 34 56", "01 23 45 67 8A"]
```

### Exercise 1.11 ⭐⭐ — Group median against group mean (section 1.6.2)

On the missing incomes of `customer_profiles.csv`, impute with the **median** of each group (age class × channel), then with the **mean** of each group. Compare the individual error, the bias of the mean, and the final standard deviation with the truth. Which one should you choose, and why is the difference in individual error small?

### Exercise 1.12 ⭐⭐⭐ — An MNAR mechanism of your own making, and a δ to choose (section 1.6.4)

Starting from the **true** satisfaction, delete the values below 3 with probability 0.5 (and the others with probability 0.05). Compute the observed mean and the bias. With a sweep, look for the shift δ which, subtracted from the values imputed by the mean, recovers the true mean. In real life, how would you choose δ without knowing the truth?

## Solutions

### Solution 1.1

```python
raw = pd.read_csv(os.path.join(D, "crm_customers.csv"))
text = pd.read_csv(os.path.join(D, "crm_customers.csv"), dtype=str)
zero = text["postal_code"].str.startswith("0", na=False)
print("no option:", raw["postal_code"].dtype, "| missing", int(raw["postal_code"].isna().sum()), "| with dtype=str:", text["postal_code"].dtype, "| missing", int(text["postal_code"].isna().sum()))
print("codes starting with 0, read with no option:", raw.loc[zero, "postal_code"].head(3).tolist(), "| as text:", text.loc[zero, "postal_code"].head(3).tolist())
```
<!--output-->
```text
no option: float64 | missing 424 | with dtype=str: str | missing 424
codes starting with 0, read with no option: [5723.0, 9321.0, 5723.0] | as text: ['05723', '09321', '05723']
```

With no option, pandas reads the column as **decimal numbers** (`float64`, because of the missing values): the code `05723` becomes `5723.0`, and the leading zero is **lost for good** (you would have to reinvent it with `zfill(5)`, assuming that all codes have five digits). With `dtype=str`, the code stays `05723`. The number of missing values is the same, but the column no longer has the same meaning. **Rule**: identifiers are read as text.

### Solution 1.2

```python
known = profile.dropna(subset=["spend_2025"])
print("customers with known spending:", len(known))
print("zero spending AND orders > 0:", int(((known["spend_2025"] == 0) & (known["orders_2025"] > 0)).sum()))
print("spending > 0 AND no order:", int(((known["spend_2025"] > 0) & (known["orders_2025"] == 0)).sum()))
```
<!--output-->
```text
customers with known spending: 5703
zero spending AND orders > 0: 0
spending > 0 AND no order: 0
```

The rule has **no exception** among the customers whose spending is known (both counts of violations are zero). You can therefore apply the deduction to the 101 missing spending values of the customers with no order, with the confidence that comes from a rule checked on more than 5,700 cases. It is safer than any statistical imputation.

### Solution 1.3

```python
buyers = profile[profile["orders_2025"] > 0].copy()
buyers["age_class"] = pd.cut(buyers["age"], [0, 29, 44, 59, 200])
print("customers with orders:", len(buyers), "| spending missing:", int(buyers["spend_2025"].isna().sum()), f"({buyers['spend_2025'].isna().mean() * 100:.1f}%)")
for v in ["age_class", "acquisition_channel"]:
    print(v, "p =", round(chi2_contingency(pd.crosstab(buyers[v], buyers["spend_2025"].isna()))[1], 3))
```
<!--output-->
```text
customers with orders: 3875 | spending missing: 196 (5.1%)
age_class p = 0.974
acquisition_channel p = 0.579
```

Among the 3,875 customers who placed an order, spending is missing for 5.1%, with no visible dependence on age or channel (p-values of 0.97 and 0.58): this is compatible with an **MCAR** mechanism. It agrees with application 1.2: neither age, nor channel, nor the number of orders explains the absence of spending.

### Solution 1.4

```python
v = pd.Series([20, 25, 30, 35, 40, 45, 50, 60, 260])
q1, q3 = v.quantile([0.25, 0.75])
print("Q1 =", q1, "| Q3 =", q3, "| IQR =", q3 - q1, "| thresholds:", q1 - 1.5 * (q3 - q1), "and", q3 + 1.5 * (q3 - q1))
mad = (v - v.median()).abs().median()
print("classic z of 260:", round((260 - v.mean()) / v.std(), 2), "| robust z of 260:", round(0.6745 * (260 - v.median()) / mad, 2), "| MAD =", mad)
```
<!--output-->
```text
Q1 = 30.0 | Q3 = 50.0 | IQR = 20.0 | thresholds: 0.0 and 80.0
classic z of 260: 2.63 | robust z of 260: 14.84 | MAD = 10.0
```

By hand: the sorted values take ranks 0 to 8; with linear interpolation, $Q_1$ is at rank 2 (30) and $Q_3$ at rank 6 (50), so the IQR is 20 and the thresholds are $30-30=0$ and $50+30=80$: **260 is flagged**. (With the median of each half, leaving out the central 40, $Q_1=27.5$ and $Q_3=55$: the thresholds become −13.75 and 96.25, and the conclusion is the same.) The **classic z-score** of 260 is about 2.6 (the mean, 62.8, and the standard deviation, 75, are both pulled up by 260 itself): below the threshold of 3, **260 is not flagged**; this is masking. It could not even have been flagged: with $n$ values, a z-score never exceeds $(n-1)/\sqrt{n}$, or 2.67 for $n=9$, however extreme the value. The **robust z-score** is 14.8 (the MAD is 10): **260 is flagged**. Two methods out of three spot it; on a small sample, the classic z-score is the least reliable.

### Solution 1.5

```python
spend = truth["spend_2025"]
print(f"truth: mean {spend.mean():.1f}, standard deviation {spend.std():.1f}")
for q in (0.95, 0.99, 0.999):
    cap = spend.quantile(q)
    cut = (spend - spend.clip(upper=cap)).sum() / spend.sum()
    print(f"cap at percentile {q * 100:<4g} (${cap:7.1f}): mean {spend.clip(upper=cap).mean():6.1f} | standard deviation {spend.clip(upper=cap).std():6.1f} | share of revenue cut off {cut * 100:4.1f}%")
```
<!--output-->
```text
truth: mean 220.8, standard deviation 318.0
cap at percentile 95   ($  842.9): mean  202.0 | standard deviation  252.1 | share of revenue cut off  8.5%
cap at percentile 99   ($ 1452.0): mean  217.3 | standard deviation  300.0 | share of revenue cut off  1.6%
cap at percentile 99.9 ($ 2230.8): mean  220.3 | standard deviation  314.4 | share of revenue cut off  0.2%
```

The lower the cap, the more the mean and above all the standard deviation decrease, and the larger the share of revenue that is "cut off": capping at the 95th percentile (\$843) removes 8.5% of revenue and brings the standard deviation from \$318 down to \$252, capping at the 99th (\$1,452) removes 1.6%, and capping at the 99.9th only 0.2%. The cap is a **slider** between "a stable mean" and "the truth of the big customers": you choose it according to the question (a mean used for monitoring tolerates the cap, a revenue calculation does not).

### Solution 1.6

```python
print("exact duplicates:", int(small.duplicated().sum()), "| on (ticket, item):", int(small.duplicated(["ticket", "item"]).sum()))
print(small[small.duplicated(["ticket", "item"], keep=False)].index.tolist(), "| keep=False marks all the copies, the first one included")
```
<!--output-->
```text
exact duplicates: 1 | on (ticket, item): 2
[0, 1, 4, 5] | keep=False marks all the copies, the first one included
```

There is **1 exact duplicate** (the line T1, Vase, 1, \$20, repeated). On `(ticket, item)` alone, there are **2**: T1/Vase, but also T3/Bowl (the quantity differs: 1 and 2). The latter is **not** a duplicate, but two lines of the same ticket for the same item (two purchases, or a typing error): the key was too **loose**. `keep=False` marks **all** the copies, the first one included, which is useful for displaying and examining them (whereas `keep="first"` marks only the later ones).

### Solution 1.7

```python
c = pd.read_csv(os.path.join(D, "crm_customers.csv"), dtype=str)
c = c[c["email"].str.strip().str.lower() != "test@example.com"].dropna(subset=["email"]).copy()
c["email_key"] = c["email"].str.strip().str.lower()
c["signup"] = pd.to_datetime(c["signup_date"], format="%d/%m/%Y")
c["missing"] = c[["phone", "postal_code", "birth_date"]].isna().sum(axis=1)
recent = c.sort_values(["email_key", "signup"], kind="stable").drop_duplicates("email_key", keep="last")
complete = c.sort_values(["email_key", "missing"], kind="stable").drop_duplicates("email_key", keep="first")
merged = c.sort_values(["email_key", "missing"], kind="stable").groupby("email_key").first()
print("rows:", len(c), "| records:", len(complete), "| equal signup dates within the groups of duplicates:", bool((c.groupby("email_key")["signup"].nunique() <= 1).all()))
print("missing postal codes: most recent row", int(recent["postal_code"].isna().sum()), "| most complete row", int(complete["postal_code"].isna().sum()), "| column-by-column merge", int(merged["postal_code"].isna().sum()))
```
<!--output-->
```text
rows: 6769 | records: 6092 | equal signup dates within the groups of duplicates: False
missing postal codes: most recent row 368 | most complete row 328 | column-by-column merge 328
```

Choosing **the most recent row** leaves **368** postal codes missing; choosing **the most complete row** leaves **328**, and so does the **column-by-column merge** (`groupby(...).first()` takes, for each column, the first **non-empty** value): for the postal code, the most complete row already has what the other copies know, so the merge gains nothing more. The "most recent" criterion has almost no power to discriminate: the copies of one customer repeat the **same signup date** (the only groups with different dates are the three emails shared by two distinct customers), and the row kept then depends on the order of the file. Choose the criterion according to what really **distinguishes** the copies.

### Solution 1.8

```python
x = site.merge(pd.read_csv(os.path.join(D, "truth_site.csv")).drop_duplicates("order_ref").query("defect != 'test'"), on="order_ref")
x["by_eye"] = np.where(x["total_n"] > 1000, x["total_n"] / 100, x["total_n"])
gap = x["by_eye"] - x["true_total"]
bad = gap.abs() > 0.01
print("orders badly corrected:", int(bad.sum()), "out of", len(x), "| too small:", int((gap < -0.01).sum()), "| too large:", int((gap > 0.01).sum()))
print("lowest total in cents among the badly corrected orders:", int(x.loc[bad, "total_n"].min()), "| highest:", int(x.loc[bad, "total_n"].max()), "| earliest date:", x.loc[bad, "dt"].min().date())
print(f"error on the sum of the totals: {gap.sum() / x['true_total'].sum() * 100:+.1f}%")
```
<!--output-->
```text
orders badly corrected: 49 out of 6199 | too small: 0 | too large: 49
lowest total in cents among the badly corrected orders: 239 | highest: 917 | earliest date: 2025-09-17
error on the sum of the totals: +4.4%
```

The correction "by eye" misses 49 orders, **all one hundred times too large**: they are orders placed **after September 15** whose total, **in cents**, is below 1,000 (so less than \$10): the threshold on the value does not divide them. They are few, because small orders are rare, but they are enough to inflate the sum by 4.4%. The threshold confuses **the level of a value** with **its unit**. The **dated** correction relies on the only reliable piece of information: the date when the system changed, which we detected (application 1.5) and checked.

### Solution 1.9

```python
def read_register2(file):
    raw = open(file, "rb").read()
    try:
        lines, enc = raw.decode("utf-8-sig").splitlines(), "utf-8"
    except UnicodeDecodeError:
        lines, enc = raw.decode("cp1252").splitlines(), "cp1252"
    is_header = lambda l: re.match(r'^"?(Ticket no\.|Ticket)', l) is not None
    i0 = next(i for i, l in enumerate(lines) if is_header(l))
    sep = max([";", ",", "\t"], key=lambda s: lines[i0].count(s))
    total = float(lines[-1].split(sep)[-1].strip('"').replace(",", "."))
    t = pd.read_csv(io.StringIO("\n".join([lines[i0]] + [l for l in lines[i0 + 1:-1] if not is_header(l)])), sep=sep, dtype=str)
    t.columns = [c.replace("Ticket no.", "ticket").replace("Ticket", "ticket").replace("Quantity", "Qty") for c in t.columns]
    t = t.rename(columns={"Date": "date", "Time": "time", "Item": "item", "Category": "category", "Qty": "quantity", "Unit price": "unit_price", "Amount": "amount"})
    for c in ("unit_price", "amount"):
        t[c] = pd.to_numeric(t[c].str.replace(",", "."), errors="coerce")
    fmt = "%Y-%m-%d" if re.fullmatch(r"\d{4}-\d\d-\d\d", t["date"].iloc[0]) else ("%d/%m/%y" if len(t["date"].iloc[0]) == 8 else "%d/%m/%Y")
    t["date"] = pd.to_datetime(t["date"], format=fmt)
    t["quantity"] = t["quantity"].astype(int)
    return t, total, f"{enc}, separator {sep!r}"
```

```python
t13, total13, desc13 = read_register2(file13)
print(desc13, "| lines:", len(t13), "| sum read:", round(t13["amount"].sum(), 2), "| displayed total:", total13, "| dates:", t13["date"].dt.strftime("%Y-%m-%d").tolist())
print("the old function on the same file:", end=" ")
try:
    C.read_register(file13)
except Exception as e:
    print(type(e).__name__)
```
<!--output-->
```text
utf-8, separator '\t' | lines: 2 | sum read: 52.36 | displayed total: 52.36 | dates: ['2026-01-02', '2026-01-02']
the old function on the same file: ValueError
```

Two changes are enough: the separator is chosen as **the most frequent character** in the header (among three candidates), and the date format is **deduced from the shape** of the first date. The sum read (\$52.36) matches the displayed total. Generalizing has a cost: each new variant of the format means going back to the function. One more reason to obtain from the team that produces the export a **stable, documented format** (CSV in UTF-8, always the same separator, ISO dates).

### Solution 1.10

```python
def phone(s):
    digits = re.sub(r"\D", "", s)
    if s.startswith("+"):
        digits = "0" + digits[2:]
    return digits if re.fullmatch(r"0\d{9}", digits) else None
for n in numbers:
    print(f"{n:22s} -> {phone(n)}")
```
<!--output-->
```text
01 23 45 67 89         -> 0123456789
01.23.45.67.89         -> 0123456789
0123456789             -> 0123456789
(0)1 23456789          -> 0123456789
+99 1 23 45 67 89      -> 0123456789
12 34 56               -> None
01 23 45 67 8A         -> None
```

The first five numbers come down to `0123456789`. "+99 1 23 45 67 89" is accepted **because** the two-digit country code is replaced with 0: this is an assumption (the country code is not checked) that must be documented. "12 34 56" is **rejected** (six digits: too short), and so is "01 23 45 67 8A" (the `A` disappears with `\D`, leaving only nine digits). It is better to reject an invalid value than to invent one.

### Solution 1.11

```python
m = profile["annual_income"].isna()
profile["age_class2"] = pd.cut(profile["age"], [0, 29, 44, 59, 200])
for name in ("median", "mean"):
    imp = profile.groupby(["age_class2", "acquisition_channel"], observed=True)["annual_income"].transform(name)
    full = profile["annual_income"].where(~m, imp)
    print(f"group {name:6s}: typical error {np.sqrt(((imp[m] - truth.loc[m, 'annual_income']) ** 2).mean()):8.0f} | bias of the mean {full.mean() - truth['annual_income'].mean():6.0f} | standard deviation {full.std():8.0f}")
```
<!--output-->
```text
group median: typical error    10352 | bias of the mean   -320 | standard deviation    10400
group mean  : typical error    10180 | bias of the mean    -24 | standard deviation    10365
```

The group **mean** does slightly better here: an individual error of \$10,180 against \$10,352, and above all a **bias of the mean of −\$24 against −\$320**. The reason is simple: the distribution of incomes is skewed (the median of a group is below its mean), so imputing the median **pulls the mean down**. The difference in individual error is small because **the group explains little of the income**: whatever the central value, individual uncertainty dominates. Choose the median if you want to be robust to extremes, the mean if you want to **preserve the mean**.

### Solution 1.12

```python
rng = np.random.default_rng(3)
sat = truth["avg_satisfaction"]
gone = rng.random(len(sat)) < np.where(sat < 3, 0.5, 0.05)
obs = sat.where(~gone)
print("share missing:", round(gone.mean() * 100, 1), "% | true mean:", round(sat.mean(), 3), "| observed mean:", round(obs.mean(), 3), "| bias:", round(obs.mean() - sat.mean(), 3))
for delta in (0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7):
    print(f"delta {delta:.1f}: mean after imputation {obs.where(~gone, obs.mean() - delta).mean():.3f}")
print("real shift between respondents and nonrespondents:", round(obs.mean() - sat[gone].mean(), 3))
```
<!--output-->
```text
share missing: 12.1 % | true mean: 3.729 | observed mean: 3.808 | bias: 0.079
delta 0.0: mean after imputation 3.808
delta 0.1: mean after imputation 3.796
delta 0.2: mean after imputation 3.784
delta 0.3: mean after imputation 3.772
delta 0.4: mean after imputation 3.760
delta 0.5: mean after imputation 3.748
delta 0.6: mean after imputation 3.735
delta 0.7: mean after imputation 3.723
real shift between respondents and nonrespondents: 0.653
```

The absence removes mostly the less satisfied customers: the observed mean (3.81) is higher than the truth (3.73), a positive bias of 0.08 points. The sweep shows that the mean after imputation depends **linearly** on δ, and that it passes through the true mean between δ = 0.6 and δ = 0.7. The exact value is on the last line, the real gap between respondents and nonrespondents (0.65 points): with 12% missing, you have to subtract 0.65 from the imputed values to make up for a bias of 0.08. This gap can be obtained **only with the truth**. In real life, you choose δ **from an external source** (a follow-up survey of a sample of nonrespondents, which measures the real gap), or you present **several values** of δ, saying how the conclusion changes: this is a sensitivity analysis, not a correction.


---

# Chapter 2: Transforming and Merging Data — exercises and applications

> 🧭 This workbook chapter goes with chapter 2 of the book. The **applications** are small guided studies on the shop's data: each one states a goal, moves forward in short steps (at most twenty-five lines per block), and ends with a "**Your turn**" question, answered at the end of the chapter. The **exercises** are rated ⭐ (direct), ⭐⭐ (takes a little method), ⭐⭐⭐ (combines several sections). The solutions follow: try before you open them. Reading the register and website files, the joins, and the matching of the customer file **rely on the module `build/tools_ch02.py`**, which gathers the functions that the book builds step by step: the workbook can then focus on the questions rather than on copying the reading code again.

A single cell loads the libraries and the base tables (order lines, orders, products). The other cells depend on it; run it again if you start from scratch.

```python
import sys, os
import numpy as np, pandas as pd
sys.path.insert(0, "build")
import tools_ch02 as T          # the book's reading functions, gathered (see build/tools_ch02.py)
lines = pd.read_csv("data/order_lines.csv")
orders = pd.read_csv("data/orders.csv", parse_dates=["order_date"])
prod = pd.read_csv("data/products.csv")
print(len(lines), "lines |", len(orders), "orders |", len(prod), "products")
```
<!--output-->
```text
83905 lines | 36395 orders | 120 products
```


## Applications

### Application 2.1 — Margin by channel and by quarter (section 2.1)

**Goal.** Compute the gross margin before tax of each line, then the margin rate by channel and by quarter in 2025, following the rule "a ratio for a group is a ratio of sums".

**Step 1: link the three tables.** We join the lines to the products (purchase cost) and to the orders (channel, date), declaring the cardinality of each join.

```python
x = lines.merge(prod[["product_id", "category", "purchase_cost"]], on="product_id", validate="m:1")
x = x.merge(orders[["order_id", "channel", "order_date"]], on="order_id", validate="m:1")
x["revenue_before_tax"] = x["amount"] / (1 + T.SALES_TAX)
x["margin_before_tax"] = x["revenue_before_tax"] - x["quantity"] * x["purchase_cost"]
x["year"], x["quarter"] = x["order_date"].dt.year, x["order_date"].dt.quarter
print(len(lines), "->", len(x), "lines | fictional sales tax:", T.SALES_TAX)
```
<!--output-->
```text
83905 -> 83905 lines | fictional sales tax: 0.2
```

**Step 2: the table.** Margin rate (margin / selling price before tax; Volume I, section 1.5.4) by channel (rows) and by quarter (columns), for 2025.

```python
margin_tab = x[x["year"] == 2025].groupby(["channel", "quarter"]).agg(revenue=("revenue_before_tax", "sum"), margin=("margin_before_tax", "sum"))
margin_tab["rate"] = margin_tab["margin"] / margin_tab["revenue"]
print(margin_tab["rate"].unstack("quarter").round(3).to_string())
```
<!--output-->
```text
quarter      1      2      3      4
channel                            
Shop     0.370  0.384  0.382  0.381
Social   0.369  0.389  0.378  0.383
Website  0.366  0.383  0.377  0.384
```

**Step 3: the check.** The margins of the groups must add up to the total margin of 2025.

```python
total_2025 = x.loc[x["year"] == 2025, "margin_before_tax"].sum()
print("sum of the groups:", round(margin_tab["margin"].sum(), 2), "| total margin:", round(total_2025, 2), "| equal:", bool(np.isclose(margin_tab["margin"].sum(), total_2025)))
```
<!--output-->
```text
sum of the groups: 419016.93 | total margin: 419016.93 | equal: True
```

> **Your turn.** Which pair (channel, quarter) has the lowest margin rate? For that pair, also compute the mean **of the rates of the lines**: is it equal to the margin rate? Why? *(Hint at the end of the chapter.)*

### Application 2.2 — Gaps between orders, dormant customers, and data leakage (sections 2.1.5 and 2.1.7)

**Goal.** Measure the time between a customer's orders, sort customers into classes, then see that a variable that looks into the future **cheats**.

**Step 1: one gap per order.** We build the table of order values (one row per order), sort it by customer and by date, and shift it by one row **within each customer**.

```python
baskets = lines.groupby("order_id", as_index=False)["amount"].sum().rename(columns={"amount": "order_value"})
baskets = baskets.merge(orders[["order_id", "customer_id", "order_date"]], on="order_id", validate="1:1")
baskets = baskets.sort_values(["customer_id", "order_date", "order_id"]).reset_index(drop=True)
g = baskets.groupby("customer_id")["order_date"]
baskets["gap_days"] = (baskets["order_date"] - g.shift()).dt.days
print(baskets["gap_days"].describe().round(1).to_string())
```
<!--output-->
```text
count    31589.0
mean        86.4
std        111.1
min          0.0
25%         17.0
50%         47.0
75%        110.0
max       1014.0
```

**Step 2: classes of customers.** The **average** gap of each customer, cut at bounds that we write down: under 30 days, 30 to 90, 90 to 180, 180 and over. Customers with a single order have **no** gap: they stay apart.

```python
avg_gap = baskets.groupby("customer_id")["gap_days"].mean()
classes = pd.cut(avg_gap, [0, 30, 90, 180, np.inf], right=False, labels=["< 30 d", "30-90 d", "90-180 d", "180 d and over"])
print(classes.value_counts(dropna=False).sort_index().to_string())
print("customers with no gap (a single order):", int(avg_gap.isna().sum()))
```
<!--output-->
```text
gap_days
< 30 d             180
30-90 d           1404
90-180 d          1319
180 d and over    1070
NaN                833
customers with no gap (a single order): 833
```

**Step 3: the leak.** On March 31, 2025, we want to predict who will order **again in 2025**. Two versions of the number of orders: before the cutoff, and in total.

```python
from sklearn.metrics import roc_auc_score
def leak_auc(cutoff):
    c = pd.Timestamp(cutoff)
    before = baskets[baskets["order_date"] <= c].groupby("customer_id").size().rename("before")
    total = baskets.groupby("customer_id").size().rename("total")
    future = baskets[(baskets["order_date"] > c) & (baskets["order_date"].dt.year == 2025)].groupby("customer_id").size().rename("future")
    t = pd.concat([before, total, future], axis=1).dropna(subset=["before"]).fillna(0)
    y = (t["future"] > 0).astype(int)
    return round(roc_auc_score(y, t["before"]), 3), round(roc_auc_score(y, t["total"]), 3), len(t)
print("cutoff on March 31: AUC 'before', AUC 'total', customers ->", leak_auc("2025-03-31"))
```
<!--output-->
```text
cutoff on March 31: AUC 'before', AUC 'total', customers -> (0.787, 0.902, 4225)
```

> **Your turn.** Run `leak_auc("2025-09-30")`. Does the gap between the two AUCs grow or shrink? Why? *(Hint at the end of the chapter.)*

### Application 2.3 — Checking a join (sections 2.2.2 and 2.2.5)

**Goal.** Write a function that checks a join, apply it to two joins, one **healthy** and the other **many-to-many**, and repair the second one.

**Step 1: the function.**

```python
def check_join(left, right, key, how="left"):
    r = left.merge(right, on=key, how=how, indicator=True)
    return {"before": len(left), "after": len(r), "duplicate keys on the right": int(right.duplicated(key).sum()),
            "no match": int((r["_merge"] == "left_only").sum())}
print("lines x products, on the id:", check_join(lines, prod[["product_id", "purchase_cost"]], "product_id"))
```
<!--output-->
```text
lines x products, on the id: {'before': 83905, 'after': 83905, 'duplicate keys on the right': 0, 'no match': 0}
```

**Step 2: the faulty join.** The register lines, joined to the products on the normalized **name**.

```python
register, ctrl = T.load_register()
products = T.load_products()
register["name_norm"] = register["item"].map(T.norm_text)
print("register x products, on the name:", check_join(register, products[["name_norm", "purchase_cost"]], "name_norm"))
```
<!--output-->
```text
register x products, on the name: {'before': 12678, 'after': 25356, 'duplicate keys on the right': 60, 'no match': 0}
```

**Step 3: the repair.** We add the 2025 price to the key, with a tolerance of one cent (the code writes 0.011 to absorb binary rounding), and count the lines that are unique, ambiguous, and without a candidate.

```python
c = register.reset_index().merge(products[["name_norm", "product_id", "price_2025"]], on="name_norm")
c = c[(c["unit_price"] - c["price_2025"]).abs() < 0.011]
n = c.groupby("index").size()
print("unique:", int((n == 1).sum()), "| ambiguous:", int((n > 1).sum()), "| no candidate:", len(register) - len(n))
```
<!--output-->
```text
unique: 12452 | ambiguous: 226 | no candidate: 0
```

> **Your turn.** Why does the key `(name, price)` not settle every line? What should be done with the remaining lines? *(Hint at the end of the chapter.)*

### Application 2.4 — Reading a January file and a December file (section 2.2.3)

**Goal.** See the schema drift between two register files, read them with the same function, and apply the control total.

**Step 1: look at the bytes.** The encoding and the header row differ.

```python
for f in ["register_2025-01.csv", "register_2025-12.csv"]:
    raw = open(os.path.join("data/register", f), "rb").read()
    header = raw.decode("utf-8-sig" if raw.startswith(b"\xef\xbb\xbf") else "cp1252").splitlines()[3]
    print(f, "| UTF-8 BOM:", raw.startswith(b"\xef\xbb\xbf"), "| header:", header[:70])
```
<!--output-->
```text
register_2025-01.csv | UTF-8 BOM: False | header: Ticket no.;Date;Time;Item;Category;Qty;Unit price;Amount
register_2025-12.csv | UTF-8 BOM: True | header: Ticket,Date,Time,Item,Category,Qty,Unit price,Discount (%),Amount
```

**Step 2: read both with the same function.** `T.read_register_file` detects the encoding, the separator, the decimal mark, and the date format (always day first: the register has European settings).

```python
d1, t1 = T.read_register_file("data/register/register_2025-01.csv")
d12, t12 = T.read_register_file("data/register/register_2025-12.csv")
for name, d, t in [("January", d1, t1), ("December", d12, t12)]:
    print(f"{name:9s} lines: {len(d):5d} | displayed total: {t:10.2f} | sum read: {d['amount'].sum():10.2f} | empty: {int(d['amount'].isna().sum())}")
print("discount filled in for January:", bool(d1["discount_pct"].notna().any()), "| for December:", bool(d12["discount_pct"].notna().any()))
```
<!--output-->
```text
January   lines:   955 | displayed total:   38882.41 | sum read:   37826.31 | empty: 36
December  lines:  1694 | displayed total:   73384.87 | sum read:   70924.34 | empty: 63
discount filled in for January: False | for December: True
```

**Step 3: rebuild.** Quantity × price × (1 − discount), taking the discount as zero when it is not written. What gap is left?

```python
for name, d, t in [("January", d1, t1), ("December", d12, t12)]:
    rebuilt = d["amount"].fillna((d["quantity"] * d["unit_price"] * (1 - d["discount_pct"].fillna(0) / 100)).round(2))
    print(name, "gap to the displayed total after rebuilding:", round(rebuilt.sum() - t, 2))
```
<!--output-->
```text
January gap to the displayed total after rebuilding: 351.63
December gap to the displayed total after rebuilding: 303.48
```

> **Your turn.** Why is the December gap smaller than the January one, in proportion? What is left in each case? *(Hint at the end of the chapter.)*

### Application 2.5 — Cleaning the website export (section 2.2.4)

**Goal.** Apply the book's filters to the website export, compare the monthly revenue with the database, and explain the gap.

**Step 1: read and flag.** `T.read_website` removes nothing: it adds columns that say whether the row is a test, an export duplicate, a canceled order.

```python
website, website_lines = T.read_website()
print("rows:", len(website), "| tests:", int(website["is_test"].sum()), "| duplicates:", int(website["is_duplicate"].sum()), "| canceled:", int((website["status_norm"] == "cancelled").sum()))
valid = website[~website["is_test"] & ~website["is_duplicate"]]
print("valid orders (canceled ones included):", len(valid))
```
<!--output-->
```text
rows: 6259 | tests: 60 | duplicates: 121 | canceled: 186
valid orders (canceled ones included): 6078
```

**Step 2: the monthly revenue.** With and without the canceled orders.

```python
valid = valid.assign(month=valid["datetime"].dt.month)
rev_with = valid.groupby("month")["total_num"].sum()
rev_without = valid[valid["status_norm"] != "cancelled"].groupby("month")["total_num"].sum()
print(pd.DataFrame({"with canceled": rev_with, "without canceled": rev_without}).round(0).T.to_string())
```
<!--output-->
```text
month                  1        2        3        4        5        6        7        8        9        10       11       12
with canceled     41358.0  34084.0  42308.0  43392.0  48614.0  50044.0  53634.0  37311.0  55538.0  56535.0  64851.0  90048.0
without canceled  40221.0  32746.0  40821.0  41828.0  47471.0  48555.0  52340.0  36278.0  54524.0  55000.0  62884.0  87496.0
```

**Step 3: the comparison with the database.**

```python
amt = lines.groupby("order_id")["amount"].sum()
b = orders[(orders["channel"] == "Website") & (orders["order_date"].dt.year == 2025)].assign(revenue=lambda d: d["order_id"].map(amt))
db_month = b.groupby(b["order_date"].dt.month)["revenue"].sum()
print('largest gap between the database and "with canceled":', round((db_month - rev_with).abs().max(), 2), '| with "without canceled":', round((db_month - rev_without).abs().max(), 2))
```
<!--output-->
```text
largest gap between the database and "with canceled": 0.0 | with "without canceled": 2552.4
```

> **Your turn.** What exactly are the monthly gaps between the database and "without canceled"? What do they correspond to? *(Hint at the end of the chapter.)*

### Application 2.6 — The sales table and its check (sections 2.2.6 to 2.2.8)

**Goal.** Build the sales table (register and website) with `T.sales_2025`, check it month by month against the database, and look for what is missing.

**Step 1: the table.**

```python
sales, register_ctrl = T.sales_2025()
sales["month"] = sales["date"].dt.month
print(len(sales), "lines |", sales.groupby("channel")["amount"].sum().round(2).to_dict())
```
<!--output-->
```text
26188 lines | {'Shop': 564472.59, 'Website': 600164.13}
```

**Step 2: the check by channel and by month.**

```python
db25 = lines.merge(orders[["order_id", "channel", "order_date"]], on="order_id", validate="m:1")
db25 = db25[db25["order_date"].dt.year == 2025].assign(month=lambda d: d["order_date"].dt.month)
comp = pd.DataFrame({"table": sales.groupby(["channel", "month"])["amount"].sum(), "database": db25.groupby(["channel", "month"])["amount"].sum()}).dropna()
comp["gap_pct"] = (comp["table"] / comp["database"] - 1) * 100
print(comp["gap_pct"].unstack("channel").round(2).to_string())
```
<!--output-->
```text
channel  Shop  Website
month                 
1        0.90    -2.75
2        0.00    -3.93
3        0.37    -3.51
4        1.48    -3.60
5        0.95    -2.35
6        0.67    -2.98
7        0.47    -2.41
8        1.05    -2.77
9        0.72    -1.83
10       0.16    -2.72
11       0.40    -3.03
12       0.41    -2.83
```

**Step 3: anti-joins in both directions.**

```python
db_ids = set(db25.loc[db25["channel"].isin(["Shop", "Website"]), "order_id"])
ids = set(sales["order_id"])
print("orders in the database but not in the table:", len(db_ids - ids), "| in the table but not in the database:", len(ids - db_ids))
```
<!--output-->
```text
orders in the database but not in the table: 181 | in the table but not in the database: 0
```

> **Your turn.** Which months have the largest gap for each channel, and why? What are the orders of the database that the table does not have? For the Shop channel, why is no order missing although the totals differ? *(Hint at the end of the chapter.)*

### Application 2.7 — Aggregating and checking (section 2.3)

**Goal.** Go from the line to the order, compute shares with `transform`, then see which checks detect an error.

**Step 1: the table of orders.**

```python
order_tab = sales.groupby(["channel", "order_id"], as_index=False).agg(revenue=("amount", "sum"), lines=("amount", "size"), month=("month", "first"))
print(len(sales), "lines ->", len(order_tab), "orders | revenue:", round(sales["amount"].sum(), 2), "=", round(order_tab["revenue"].sum(), 2))
print("average order value by channel:", order_tab.groupby("channel")["revenue"].mean().round(2).to_dict())
```
<!--output-->
```text
26188 lines -> 11339 orders | revenue: 1164636.72 = 1164636.72
average order value by channel: {'Shop': 103.73, 'Website': 101.77}
```

**Step 2: each category's share of its month.**

```python
cat_month = sales.groupby(["month", "category"], as_index=False)["amount"].sum()
cat_month["share"] = cat_month["amount"] / cat_month.groupby("month")["amount"].transform("sum")
print(cat_month[cat_month["month"] == 12].sort_values("share", ascending=False).round(3).head(3).to_string(index=False))
print("sum of the shares by month (min, max):", round(cat_month.groupby("month")["share"].sum().min(), 6), round(cat_month.groupby("month")["share"].sum().max(), 6))
```
<!--output-->
```text
 month category   amount  share
    12    Décor 52982.84  0.329
    12     Home 39492.40  0.245
    12 Cookware 29751.27  0.185
sum of the shares by month (min, max): 1.0 1.0
```

**Step 3: which check sees what?** We create two errors: 100 duplicated lines, and 100 amounts multiplied by ten.

```python
ref_total = sales["amount"].sum()
errors = {"100 duplicated lines": pd.concat([sales, sales.head(100)]), "100 amounts x10": sales.assign(amount=np.where(sales.index < 100, sales["amount"] * 10, sales["amount"]))}
for name, t in errors.items():
    internal = np.isclose(t.groupby("channel")["amount"].sum().sum(), t.groupby("month")["amount"].sum().sum())
    print(f"{name:20s} | internal check (channel = month): {bool(internal)} | external check (= reference total): {bool(np.isclose(t['amount'].sum(), ref_total))}")
```
<!--output-->
```text
100 duplicated lines | internal check (channel = month): True | external check (= reference total): False
100 amounts x10      | internal check (channel = month): True | external check (= reference total): False
```

> **Your turn.** What kind of error does the **external** check see that the internal one does not? What would it take to detect an error that leaves the total unchanged (two lines swapped)? *(Hint at the end of the chapter.)*

### Application 2.8 — The stock spreadsheet (section 2.4)

**Goal.** Read the messy spreadsheet, turn it into long format, count the stockouts by category, and check a round trip wide → long → wide.

**Step 1: read and filter.**

```python
import openpyxl
ws = openpyxl.load_workbook("data/stock_spreadsheet.xlsx")["Stock 2025"]
raw = pd.DataFrame(list(ws.iter_rows(min_row=5, values_only=True))).iloc[:, :14]
raw.columns = ["ref", "description"] + list(range(1, 13))
is_product = raw["ref"].astype(str).str.fullmatch(r"P\d{3}")
print(len(raw), "rows read |", int(is_product.sum()), "product rows")
```
<!--output-->
```text
137 rows read | 120 product rows
```

**Step 2: convert and unpivot.** "out" means 0; "ND" and "—" are unknowns.

```python
def to_number(v):
    if isinstance(v, (int, float)): return v
    s = str(v).strip()
    return 0 if s == "out" else (int(s) if s.isdigit() else np.nan)
stock_wide = raw[is_product].copy()
stock_wide[list(range(1, 13))] = stock_wide[list(range(1, 13))].apply(lambda col: col.map(to_number))
stock = stock_wide.melt(id_vars=["ref", "description"], var_name="month", value_name="stock")
stock["product_id"] = stock["ref"].str[1:].astype(int)
stock = stock.merge(prod[["product_id", "category"]], on="product_id", validate="m:1")
print(len(stock), "rows |", int(stock["stock"].isna().sum()), "unknowns |", int((stock["stock"] == 0).sum()), "stockouts")
```
<!--output-->
```text
1440 rows | 71 unknowns | 120 stockouts
```

**Step 3: analysis and round trip.**

```python
outs = stock.assign(out=stock["stock"] == 0).pivot_table(index="category", columns="month", values="out", aggfunc="sum")
print("stockouts by category over the year:", outs.sum(axis=1).astype(int).to_dict())
wide2 = stock.pivot(index="product_id", columns="month", values="stock")
ref = stock_wide.assign(product_id=stock_wide["ref"].str[1:].astype(int)).set_index("product_id")[list(range(1, 13))].astype(float)
print("round trip identical:", bool(wide2.astype(float).equals(ref.astype(float))))
```
<!--output-->
```text
stockouts by category over the year: {'Bath': 13, 'Cookware': 25, 'Décor': 27, 'Garden': 24, 'Home': 22, 'Stationery': 9}
round trip identical: True
```

> **Your turn.** Which category has the most stockouts, and what share of its cells does that represent? What would happen to the average stock if "ND" and "—" were replaced with zero? *(Hint at the end of the chapter.)*

### Application 2.9 — Deduplicating the CRM without the phone number (section 2.5)

**Goal.** Compare three blocking keys, then set the thresholds of a similarity score and measure precision and recall.

**Step 1: load the normalized CRM and the true pairs.**

```python
crm, true_pairs = T.load_crm()
print(len(crm), "rows |", len(true_pairs), "true pairs |", crm["city_norm"].nunique(), "normalized cities")
```
<!--output-->
```text
7000 rows | 1050 true pairs | 20 normalized cities
```

**Step 2: three ways to block.** The recall of the blocking is the ceiling for everything that follows.

```python
crm["name_start"] = crm["sorted_name"].str[:3]
for keys in (["city_norm"], ["city_norm", "birth_year"], ["birth_year", "name_start"]):
    b = T.pairs(crm, keys, max_size=10_000)       # large groups are accepted too, to see the real number of pairs
    print(f"{' + '.join(keys):24s}", T.judge(b, true_pairs))
```
<!--output-->
```text
city_norm                {'pairs': 1979607, 'precision': 0.001, 'recall': 1.0}
city_norm + birth_year   {'pairs': 42538, 'precision': 0.024, 'recall': 0.984}
birth_year + name_start  {'pairs': 10690, 'precision': 0.085, 'recall': 0.864}
```

**Step 3: the score on the chosen block, and three thresholds.**

```python
block = T.pairs(crm, ["city_norm", "birth_year"])
S = T.score_pairs(crm, block, true_pairs)
for threshold in (70, 80, 90):
    sel = S["score"] >= threshold
    print(f"threshold {threshold} | pairs: {int(sel.sum()):5d} | precision: {S.loc[sel, 'is_true'].mean():.3f} | recall: {S.loc[sel, 'is_true'].sum() / len(true_pairs):.3f}")
```
<!--output-->
```text
threshold 70 | pairs:  1111 | precision: 0.924 | recall: 0.978
threshold 80 | pairs:  1003 | precision: 0.991 | recall: 0.947
threshold 90 | pairs:   921 | precision: 0.999 | recall: 0.876
```

> **Your turn.** Which blocking gives the best trade-off between the number of pairs and the recall? Why is the key "start of the name" fragile here? *(Hint at the end of the chapter.)*

### Application 2.10 — Matching the supplier's catalog (section 2.5.7)

**Goal.** See how the price tolerance affects the matching of the catalog.

**Step 1: the reference matching.** `T.match_catalog` uses the book's method (similar name, penalized by the price gap).

```python
R = T.match_catalog()
tp = pd.read_csv("data/truth_products.csv").rename(columns={"product_id": "true_id"})
J = R.merge(tp, on="supplier_code", validate="1:1")
print("rows:", len(J), "| accepted:", int(J["accepted"].sum()), "| new items (no equivalent):", int((J["true_id"] == -1).sum()))
```
<!--output-->
```text
rows: 118 | accepted: 108 | new items (no equivalent): 10
```

**Step 2: vary the price tolerance.**

```python
for tol in (0.01, 0.035, 0.10, 0.50):
    A = T.match_catalog(price_threshold=tol).merge(tp, on="supplier_code")
    acc = A[A["accepted"]]
    print(f"tolerance {tol:.3f} | accepted: {len(acc):3d} | new items wrongly accepted: {int((acc['true_id'] == -1).sum())} | real products missed: {int((~A['accepted'] & (A['true_id'] != -1)).sum())}")
```
<!--output-->
```text
tolerance 0.010 | accepted:  34 | new items wrongly accepted: 0 | real products missed: 74
tolerance 0.035 | accepted: 108 | new items wrongly accepted: 0 | real products missed: 0
tolerance 0.100 | accepted: 108 | new items wrongly accepted: 0 | real products missed: 0
tolerance 0.500 | accepted: 108 | new items wrongly accepted: 0 | real products missed: 0
```

> **Your turn.** Which tolerance would you choose for the shop, and under what condition would you accept a wider one? *(Hint at the end of the chapter.)*

## Exercises

### Exercise 2.1 ⭐ — The margin by hand (section 2.1.2)

Three sales lines with tax included, sales tax at 20%: (1) \$59.90 for 2 items, purchase cost \$18.40 each; (2) \$24.00 for 1 item, cost \$14.50; (3) \$120.00 for 4 items with a 20% discount **already deducted** from the amount, cost \$18.00 each. Compute by hand the margin before tax of each line and its rate, then the **overall** margin rate of the three lines. Is it the mean of the three rates?

### Exercise 2.2 ⭐ — ISO weeks (section 2.1.3)

Give the ISO year and the ISO week of the following dates: December 30, 2024, January 1, 2025, December 29, 2025, January 1, 2026. Check with pandas.

### Exercise 2.3 ⭐⭐ — The bounds of a class (section 2.1.4)

With `pd.cut(order_values, [0, 50, 100, 200, np.inf], right=False)`, which class do order values of \$50.00, \$99.99, \$100.00, and \$200.00 fall into? Same question with `right=True`. How many orders in the database have a value **exactly** equal to a bound?

### Exercise 2.4 ⭐⭐ — Zero or empty? (section 2.1.7)

For each of the 6,000 customers, compute the **share of their 2025 orders placed on a weekend**. What are this share and its denominator for a customer with no order in 2025? Give the mean of the share leaving the blanks, then replacing them with zero: which one answers "*what share of orders is placed on the weekend?*"?

### Exercise 2.5 ⭐ — The type of join (section 2.2.1)

Let `a` hold products 1, 2, 3, 5 and `b` the stock of products 2, 3, 4, 5, 6. Predict, **without running anything**, the number of rows and the list of products for an `inner`, `left`, `right`, and `outer` join on the id. Check.

### Exercise 2.6 ⭐⭐ — Predicting the number of rows (section 2.2.2)

Without running it, predict the number of rows of: (a) `lines` joined to `orders` on `order_id`; (b) the `sales` table of application 2.6 joined to `prod` on `product_name` (reminder: each name is carried by two products); (c) `orders` joined to `customers` on `customer_id`. Check with `validate=`.

### Exercise 2.7 ⭐⭐ — Mojibake and encoding (section 2.2.3)

The text "Étagère", encoded in UTF-8 and then wrongly read as `cp1252`, gives "Ã‰tagÃ¨re". Write the line of Python that produces this garbled text, then the one that repairs it. Why does the reverse repair not always work?

### Exercise 2.8 ⭐⭐⭐ — Finding a change of unit (section 2.2.4)

In the website export, find the **first day** when the raw amount changes its order of magnitude, by comparing the median of the amounts **per day**, for the orders that are not tests. Show that the break coincides exactly with the appearance of the `Z` in the date, then explain why this coincidence does not **prove** that the platform exports in cents.

### Exercise 2.9 ⭐ — Average order value by channel (section 2.3.2)

Compute the average order value of each channel in 2025 (database) in two ways: (a) revenue divided by the number of orders; (b) mean of the **line** amounts. Why is (b) wrong as an average order value?

### Exercise 2.10 ⭐⭐ — The moving average (section 2.3.6)

Compute the seven-day moving average of the daily revenue of the sales table (a) with `min_periods=7`, (b) with `min_periods=1`, (c) **centered** (`center=True`). How many empty values for each? Which one would you use to describe the level on June 15, and which one to forecast the 16th?

### Exercise 2.11 ⭐⭐ — The pivot round trip (section 2.4.1)

From the sales table, build the table "revenue by category (rows) and by month (columns)" with `pivot_table`, turn it back into long format with `melt`, then rebuild it with `pivot`. Check that the two wide tables are equal, and the totals too. What happens if you use `pivot` directly on the sales table?

### Exercise 2.12 ⭐⭐ — Unknown is not zero (section 2.4.2)

In the stock spreadsheet, count the "ND" and "—" cells. Compute the average stock in October (a) ignoring the unknowns, (b) replacing them with zero. By how much does the second average underestimate the first? Does the reasoning change for "out"?

### Exercise 2.13 ⭐⭐ — Levenshtein by hand (section 2.5.3)

Compute by hand the Levenshtein distance between `planner` and `lantern`, filling in the table. Check with `rapidfuzz`. Then compute the similarity (100 × (1 − distance / maximum length)) and compare it with the `token_set_ratio` of "candle nordic" and "nordic candle".

### Exercise 2.14 ⭐⭐⭐ — Choosing a threshold by its costs (section 2.5.6)

In application 2.9, a **wrong merge** costs 5 units and a **missed duplicate** 1 unit. For each threshold from 50 to 100 (in steps of one), compute the total cost (false positives and false negatives, the latter counted against **all** the true pairs, blocking included). Which threshold minimizes the cost? Compare with the threshold obtained for costs of 1 to 1, and explain the difference.

## Hints for the "Your turn" questions

### Hint for application 2.1

```python
rates = margin_tab["rate"].dropna()
worst = rates.idxmin()
sel = x[(x["year"] == 2025) & (x["channel"] == worst[0]) & (x["quarter"] == worst[1])]
print("lowest rate:", (worst[0], int(worst[1])), round(rates.min(), 4), "| mean of the rates of the lines of this pair:", round((sel["margin_before_tax"] / sel["revenue_before_tax"]).mean(), 4))
```
<!--output-->
```text
lowest rate: ('Website', 1) 0.3656 | mean of the rates of the lines of this pair: 0.3623
```


The pair (**Website**, quarter 1) has the lowest rate, 36.6%; the mean of the rates of its lines is 36.2%. The two are not equal: the mean gives the same weight to a \$5 line and to a \$150 line, whereas the **ratio of the sums** weighs each line by its revenue. For the ratio of a group, always take the ratio of the sums.

### Hint for application 2.2

```python
for cutoff in ("2025-03-31", "2025-09-30"):
    a_, t_, n_cus = leak_auc(cutoff)
    print(cutoff, "| honest AUC:", a_, "| AUC with the leak:", t_, "| gap:", round(t_ - a_, 3), "| customers:", n_cus)
```
<!--output-->
```text
2025-03-31 | honest AUC: 0.787 | AUC with the leak: 0.902 | gap: 0.115 | customers: 4225
2025-09-30 | honest AUC: 0.756 | AUC with the leak: 0.833 | gap: 0.077 | customers: 4573
```


The gap between the two AUCs goes from 0.115 (March cutoff) to 0.077 (September cutoff), and the "honest" AUC from 0.787 to 0.756. A plausible explanation: in September only three months of future are left instead of nine, so the total holds fewer orders still to come, and cheating pays less. In both cases, the variable that looks into the future **seems** better than the honest one; the change in the gap is an observation on these two dates, not a general rule, and the right conclusion stays the same: **a predictor is computed only from data that precede the date of the forecast**.

### Hint for application 2.3

```python
amb = c[c["index"].isin(n[n > 1].index)]
print("names concerned:", sorted(amb["name_norm"].unique()), "| candidate products:", sorted(amb["product_id"].astype(int).unique().tolist()), "| 2025 price:", sorted(amb["price_2025"].unique().tolist()))
```
<!--output-->
```text
names concerned: ['notepad matte'] | candidate products: [62, 72] | 2025 price: [2.99]
```


The key `(name, price)` leaves **226 lines** ambiguous, all for 1 product name: **two distinct products have the same name and the same price** (and the same purchase cost). Nothing in the register line tells them apart. We leave their `product_id` **empty**, keep the purchase cost (identical) for the margin, and **write down** the ambiguity in the method note.

### Hint for application 2.4

```python
recap = {}
for name, d, t_ in [("January", d1, t1), ("December", d12, t12)]:
    rebuilt = d["amount"].fillna((d["quantity"] * d["unit_price"] * (1 - d["discount_pct"].fillna(0) / 100)).round(2))
    same = d.duplicated(["ticket", "date", "time", "item", "category", "quantity", "unit_price", "amount"])
    recap[name] = (rebuilt.sum() - t_, rebuilt[same].sum())
    print(f"{name} | gap left: ${rebuilt.sum() - t_:.2f} ({(rebuilt.sum() - t_) / t_ * 100:.2f}%) | amount of the identical lines: ${rebuilt[same].sum():.2f} | number: {int(same.sum())}")
```
<!--output-->
```text
January | gap left: $351.63 (0.90%) | amount of the identical lines: $377.40 | number: 8
December | gap left: $303.48 (0.41%) | amount of the identical lines: $775.88 | number: 20
```


In December, the discount is **written** in the file: the empty amounts are rebuilt exactly, and the gap left (\$303.48) can only come from the extra lines. It is **smaller** than the amount of all the identical lines (\$775.88): some of these lines are **legitimate** repeats (section 2.2.3), and only the others are real double scans. In January, the discount is not written: the rebuilding assumes a zero discount (wrong for the lines discounted during the sales), and the gap (\$351.63) combines this assumption **and** the extra lines. The two files have the same column name, "Amount", but not **the same quality of information**.

### Hint for application 2.5

```python
gaps = (db_month - rev_without).round(2)
canc = valid[valid["status_norm"] == "cancelled"].groupby("month")["total_num"].sum().round(2)
print(pd.DataFrame({"database - without": gaps, "canceled": canc}).T.to_string())
```
<!--output-->
```text
                         1        2        3       4        5        6        7        8        9        10       11      12
database - without  1136.98  1338.09  1486.97  1563.7  1142.18  1489.61  1293.75  1032.57  1013.75  1535.08  1966.24  2552.4
canceled            1136.98  1338.09  1486.97  1563.7  1142.18  1489.61  1293.75  1032.57  1013.75  1535.08  1966.24  2552.4
```


The monthly gap between the database and "without canceled" is **exactly** the amount of the orders canceled that month: the database records canceled orders among the sales, whereas the website export, with its status, lets us set them aside. The gap with "with canceled" is **zero** (step 3). This is how you recognize a successful reconciliation: each remaining gap is **explained** by a cause that is identified and measured.

### Hint for application 2.6

```python
month_gap = comp["gap_pct"].unstack("channel")
print("month with the largest absolute gap:", month_gap.abs().idxmax().to_dict(), "| gap:", month_gap.abs().max().round(2).to_dict())
print("month with the smallest absolute gap:", month_gap.abs().idxmin().to_dict(), "| gap:", month_gap.abs().min().round(2).to_dict())
website_, _ = T.read_website()
canceled = set(website_.loc[website_["status_norm"] == "cancelled", "order_id"].dropna().astype(int))
print("orders missing from the table = canceled orders of the website:", (db_ids - ids) == canceled)
```
<!--output-->
```text
month with the largest absolute gap: {'Shop': 4, 'Website': 2} | gap: {'Shop': 1.48, 'Website': 3.93}
month with the smallest absolute gap: {'Shop': 2, 'Website': 9} | gap: {'Shop': 0.0, 'Website': 1.83}
orders missing from the table = canceled orders of the website: True
```

For the **Website**, each month's gap is the amount of the canceled orders (the database counts them, the sales table sets them aside): the anti-join confirms it, since the 181 orders of the database that the table does not have are **exactly** the canceled orders of the website (the raw export lists 186, of which 5 are export duplicates). For the **Shop**, the gap comes from the identical lines we kept and from the rebuilding of the empty amounts; no order is missing or made up, and yet the total differs: the **ids** agree, the **amounts** do not. So you need **both** checks.

### Hint for application 2.7

Duplicating lines and multiplying amounts both change the total compared with the reference, which only the **external** check sees; the **internal** check (sum by channel equal to sum by month) stays true in both cases, because the faulty table is consistent with itself. An error that **leaves the total unchanged** (two amounts swapped between two lines) is detected by neither: you need a **finer** check, on a subtotal (by category, by day) compared with an independent reference, or a line-by-line **plausibility** check.

```python
expected = sales["quantity"] * sales["unit_price"] * (1 - sales["discount_pct"].fillna(0) / 100)
line_gap = (sales["amount"] - expected).abs()
print("lines where amount ≠ quantity × price × (1 − discount):", int((line_gap > 0.011).sum()), "of", len(sales), "| of which register lines:", int(((line_gap > 0.011) & (sales["source"] == "register")).sum()))
```
<!--output-->
```text
lines where amount ≠ quantity × price × (1 − discount): 1302 of 26188 | of which register lines: 1302
```


This plausibility test flags 1,302 lines out of 26,188, and 1,302 of them (that is, all) come from the register: they are the lines whose amount includes a discount that the calculation does not know about (the register writes the discount only in the October to December files). A check that flags something is useful only if you **can explain** what it flags.

### Hint for application 2.8

```python
cat_out = stock.assign(out=stock["stock"] == 0).groupby("category")["out"].agg(["sum", "mean"]).round(3)
print(cat_out.sort_values("sum", ascending=False).head(3).to_string())
m_ignore = stock.loc[stock["month"] == 10, "stock"].mean()
m_zero = stock.loc[stock["month"] == 10, "stock"].fillna(0).mean()
print("average stock in October: unknowns ignored", round(m_ignore, 2), "| unknowns set to zero", round(m_zero, 2))
```
<!--output-->
```text
          sum   mean
category            
Décor      27  0.112
Cookware   25  0.104
Garden     24  0.100
average stock in October: unknowns ignored 47.59 | unknowns set to zero 44.82
```


**Décor** has the most stockouts: 27 of its 240 cells (20 products × 12 months), or about 11%. Replacing the unknowns with zero **underestimates** the average stock in October by 5.8% (there are 7 unknowns that month): we treat as "empty shelf" something we do not know. For "out", on the contrary, zero is the **true** value: there is no stock, and that is information.

### Hint for application 2.9

```python
for keys in (["city_norm"], ["city_norm", "birth_year"], ["birth_year", "name_start"]):
    r = T.judge(T.pairs(crm, keys, max_size=10_000), true_pairs)
    print(f"{' + '.join(keys):24s} | pairs {r['pairs']:>9,d} | recall {r['recall']}")
```
<!--output-->
```text
city_norm                | pairs 1,979,607 | recall 1.0
city_norm + birth_year   | pairs    42,538 | recall 0.984
birth_year + name_start  | pairs    10,690 | recall 0.864
```

The best trade-off is **city + birth year**: 47 times fewer pairs than the city alone, for a recall of 98.4%. The **city alone** misses nothing, but compares almost two million pairs; the key `birth year + start of the name` compares few pairs but has the lowest recall, because the **start of the name** is precisely what typos, and above all initials, damage (swapped names do no harm here, since `sorted_name` puts the words in alphabetical order). A blocking key must be **reliable** (rarely damaged) and **coarse** (wide enough not to separate the real duplicates).

### Hint for application 2.10

```python
for tol in (0.01, 0.035, 0.10, 0.50):
    A = T.match_catalog(price_threshold=tol).merge(tp, on="supplier_code")
    acc = A[A["accepted"]]
    print(f"{tol:.3f} accepted {len(acc):3d} | wrongly {int((acc['true_id'] == -1).sum())} | missed {int((~A['accepted'] & (A['true_id'] != -1)).sum())}")
```
<!--output-->
```text
0.010 accepted  34 | wrongly 0 | missed 74
0.035 accepted 108 | wrongly 0 | missed 0
0.100 accepted 108 | wrongly 0 | missed 0
0.500 accepted 108 | wrongly 0 | missed 0
```

The **1%** tolerance misses legitimate products (the catalog's prices are within ±3% of the costs); at 3.5%, all the real products are accepted and all the new items rejected. Beyond that, widening the tolerance changes nothing here, because the new items are already rejected by their **name** (similarity too low). You would widen the tolerance only if you **knew** that the price gaps were larger (a change in the price list), while keeping a demanding name threshold: the tolerance must reflect what you know about the **supplier**, not be chosen from the results. Watch the words, too: "accepted" does not mean "right". Of the 108 rows accepted, 107 point to the right product; the last one picks product 62 instead of 72, its indistinguishable twin (section 2.5.7).

## Solutions

### Solution 2.1

Line 1: 59.90 / 1.20 = \$49.92 before tax; cost 2 × 18.40 = \$36.80; margin \$13.12; rate 26.3%. Line 2: 24.00 / 1.20 = \$20.00; cost \$14.50; margin \$5.50; rate 27.5%. Line 3: 120.00 / 1.20 = \$100.00; cost 4 × 18.00 = \$72.00; margin \$28.00; rate 28.0% (the 20% discount is **already** in the amount: do not take it off a second time). Overall: a margin of \$46.62 on \$169.92 of revenue before tax, or 27.4%; the mean of the three rates is 27.3%, slightly different, because the three lines do not have the same weight.

```python
l3 = pd.DataFrame({"with_tax": [59.90, 24.00, 120.00], "cost": [2 * 18.40, 14.50, 4 * 18.00]})
l3["before_tax"] = l3["with_tax"] / 1.2; l3["margin"] = l3["before_tax"] - l3["cost"]; l3["rate"] = l3["margin"] / l3["before_tax"]
print(l3.round(3).to_string(index=False)); print("overall:", round(l3["margin"].sum() / l3["before_tax"].sum(), 4), "| mean of the rates:", round(l3["rate"].mean(), 4))
```
<!--output-->
```text
 with_tax  cost  before_tax  margin  rate
     59.9  36.8      49.917  13.117 0.263
     24.0  14.5      20.000   5.500 0.275
    120.0  72.0     100.000  28.000 0.280
overall: 0.2744 | mean of the rates: 0.2726
```

### Solution 2.2

December 30, 2024: ISO year 2025, week 1. January 1, 2025: ISO year 2025, week 1. December 29, 2025: ISO year 2026, week 1. January 1, 2026: ISO year 2026, week 1. The last days of December can belong to week 1 of the **following** year.

```python
for j in ["2024-12-30", "2025-01-01", "2025-12-29", "2026-01-01"]:
    i = pd.Timestamp(j).isocalendar(); print(j, "-> ISO year", i.year, "week", i.week)
```
<!--output-->
```text
2024-12-30 -> ISO year 2025 week 1
2025-01-01 -> ISO year 2025 week 1
2025-12-29 -> ISO year 2026 week 1
2026-01-01 -> ISO year 2026 week 1
```

### Solution 2.3

With `right=False` (intervals closed on the left, open on the right): 50.00 → "50 to 100"; 99.99 → "50 to 100"; 100.00 → "100 to 200"; 200.00 → "200 and over". With `right=True` (open on the left, closed on the right): 50.00 → "< 50"; 99.99 → "50 to 100"; 100.00 → "50 to 100"; 200.00 → "100 to 200".

```python
order_values = lines.groupby("order_id")["amount"].sum()
bounds = [0, 50, 100, 200, np.inf]; lab = ["< 50", "50 to 100", "100 to 200", "200 and over"]
test = pd.Series([50.00, 99.99, 100.00, 200.00])
print(pd.cut(test, bounds, right=False, labels=lab).tolist()); print(pd.cut(test, bounds, right=True, labels=lab).tolist())
print("order values exactly equal to a bound:", int(order_values.round(2).isin([50, 100, 200]).sum()), "of", len(order_values))
```
<!--output-->
```text
['50 to 100', '50 to 100', '100 to 200', '200 and over']
['< 50', '50 to 100', '50 to 100', '100 to 200']
order values exactly equal to a bound: 0 of 36395
```

No order value falls exactly on a bound: here, the choice of `right` changes no count. We write it down all the same, because other data (round prices, whole ages) would fall on the bounds.

### Solution 2.4

```python
w = orders[orders["order_date"].dt.year == 2025].assign(we=lambda d: d["order_date"].dt.dayofweek >= 5)
cus_we = w.groupby("customer_id")["we"].agg(share="mean", n="size")
everyone = pd.read_csv("data/customers.csv")[["customer_id"]].merge(cus_we, on="customer_id", how="left")
print("customers with no order in 2025:", int(everyone["n"].isna().sum()), "| mean leaving the blanks:", round(everyone["share"].mean(), 3), "| with zeros:", round(everyone["share"].fillna(0).mean(), 3))
print("share of orders placed on the weekend (all orders):", round(w["we"].mean(), 3))
```
<!--output-->
```text
customers with no order in 2025: 2125 | mean leaving the blanks: 0.296 | with zeros: 0.191
share of orders placed on the weekend (all orders): 0.295
```

For a customer with no order, the share is **undefined** (zero divided by zero): it is not zero. Leaving the blanks gives a mean **per customer**; replacing them with zero drags it down. Neither answers "what share of orders is placed on the weekend?": that question is asked **at the level of orders** (last line printed), not of customers. The level of aggregation must match the question.

### Solution 2.5

`a` holds products 1, 2, 3, 5; `b` products 2, 3, 4, 5, 6. `inner`: products 2, 3, 5 (3 rows); `left`: 1, 2, 3, 5 (4 rows); `right`: 2, 3, 4, 5, 6 (5 rows); `outer`: 1, 2, 3, 4, 5, 6 (6 rows).

```python
a = pd.DataFrame({"id": [1, 2, 3, 5], "name": list("wxyz")}); b = pd.DataFrame({"id": [2, 3, 4, 5, 6], "stock": [10, 0, 7, 3, 9]})
print({how: len(a.merge(b, on="id", how=how)) for how in ["inner", "left", "right", "outer"]})
```
<!--output-->
```text
{'inner': 3, 'left': 4, 'right': 5, 'outer': 6}
```

### Solution 2.6

(a) as many rows as `lines`: an m:1 join, each line has a single order; (b) **twice as many**: many-to-many, each name has two products; (c) as many as `orders`: m:1.

```python
customers = pd.read_csv("data/customers.csv")
print("(a)", len(lines), "->", len(lines.merge(orders, on="order_id", validate="m:1")))
print("(b)", len(sales), "->", len(sales.merge(prod[["product_name", "selling_price"]], on="product_name")))
print("(c)", len(orders), "->", len(orders.merge(customers[["customer_id"]], on="customer_id", validate="m:1")))
```
<!--output-->
```text
(a) 83905 -> 83905
(b) 26188 -> 52376
(c) 36395 -> 36395
```

### Solution 2.7

```python
garbled = "Étagère".encode("utf-8").decode("cp1252")
repaired = garbled.encode("cp1252").decode("utf-8")
import ftfy
print(garbled, "->", repaired, "| ftfy:", ftfy.fix_text(garbled))
```
<!--output-->
```text
Ã‰tagÃ¨re -> Étagère | ftfy: Étagère
```

The reverse repair (encode again in `cp1252`, then decode as UTF-8) works only if **all** the garbled characters exist in `cp1252`: some UTF-8 sequences produce bytes that `cp1252` cannot represent, and the information is then **lost**. `ftfy` tries several repairs and keeps the one that gives plausible text.

### Solution 2.8

```python
s = website[~website["is_test"]].assign(day=lambda d: d["datetime"].dt.date)
s["raw"] = pd.to_numeric(s["total"].str.replace("$", "").str.replace(" ", "").str.replace(",", "."))
med = s.groupby("day")["raw"].median()
first = med[med > 500].index.min()
print("first day whose median exceeds 500:", first, "| first day with Z:", s.loc[s["in_utc"], "day"].min())
print("rows with Z and amount < 500:", int((s["in_utc"] & (s["raw"] < 500)).sum()), "| rows without Z and amount ≥ 500:", int((~s["in_utc"] & (s["raw"] >= 500)).sum()))
```
<!--output-->
```text
first day whose median exceeds 500: 2025-09-15 | first day with Z: 2025-09-15
rows with Z and amount < 500: 23 | rows without Z and amount ≥ 500: 7
```


The break in the median **starts on the day** the `Z` appears (output above). The two conditions do not coincide row by row: 23 rows with a `Z` have a raw amount below 500 (**small** orders: \$5 in cents makes 500) and 7 rows without a `Z` exceed 500 (**large** orders in dollars): a threshold on the amount is **not** a test of the format. And the matching dates do not **prove** that the amounts are in cents: they show that **two changes happen on the same day**. What proves it is the **other source**: the total of each order equals the sum of its lines (in dollars) after division by one hundred (section 2.2.4), for the 2,494 rows with a `Z`, as the undivided total does for the others.

### Solution 2.9

```python
m = lines.merge(orders[["order_id", "channel", "order_date"]], on="order_id", validate="m:1")
m = m[m["order_date"].dt.year == 2025]
aov = m.groupby(["channel", "order_id"])["amount"].sum().groupby("channel").mean()
per_line = m.groupby("channel")["amount"].mean()
print(pd.DataFrame({"average order value (a)": aov, "average line amount (b)": per_line}).round(2).to_string())
```
<!--output-->
```text
         average order value (a)  average line amount (b)
channel                                                  
Shop                      103.08                    44.48
Social                    102.44                    44.43
Website                   101.63                    44.35
```

The mean of the **lines** (b) measures the average amount of a line (one item, in one or several units); the **average order value** (a) is the revenue per order. An order has several lines: (b) is smaller, by a factor equal to the average number of lines per order.

### Solution 2.10

```python
rev_d = sales.groupby("date")["amount"].sum()
v7 = rev_d.rolling(7, min_periods=7).mean(); v1 = rev_d.rolling(7, min_periods=1).mean(); vc = rev_d.rolling(7, center=True, min_periods=7).mean()
print("empty values:", int(v7.isna().sum()), int(v1.isna().sum()), int(vc.isna().sum()))
d15 = pd.Timestamp("2025-06-15")
print("June 15:", round(v7[d15]), round(v1[d15]), round(vc[d15]))
```
<!--output-->
```text
empty values: 6 0 6
June 15: 3208 3208 2971
```

`min_periods=7`: 6 empty values at the start; `min_periods=1`: none, but the first six values rest on **fewer** than seven days (so they are noisier); centered: 3 empty at the start **and** 3 at the end. To **describe** the level on June 15, the **centered** average is the most accurate (it looks as far back as ahead); to **forecast** the 16th, only the **trailing** average (`min_periods=7`) can be used: the centered one would use future days, which is data leakage.

### Solution 2.11

```python
sales["month"] = sales["date"].dt.strftime("%Y-%m")
wide = sales.pivot_table(index="category", columns="month", values="amount", aggfunc="sum")
long = wide.reset_index().melt(id_vars="category", var_name="month", value_name="revenue")
back = long.pivot(index="category", columns="month", values="revenue")
print("round trip identical:", bool(back.equals(wide)), "| wide total:", round(wide.sum().sum(), 2), "| long total:", round(long["revenue"].sum(), 2))
try:
    sales.pivot(index="category", columns="month", values="amount")
except ValueError as e:
    print("direct pivot:", e)
```
<!--output-->
```text
round trip identical: True | wide total: 1164636.72 | long total: 1164636.72
direct pivot: Index contains duplicate entries, cannot reshape
```

`pivot` refuses because the sales table has **several lines** per pair (category, month): it does not know how to **aggregate**. `pivot_table` lets you say how (`aggfunc`); a spreadsheet pivot table aggregates too, but without telling you.

### Solution 2.12

```python
n_nd = int(raw.loc[is_product].iloc[:, 2:].map(lambda v: str(v).strip() in ("ND", "—")).sum().sum())
print("ND or — cells:", n_nd, "| average stock in October, unknowns ignored / set to zero:", round(m_ignore, 2), "/", round(m_zero, 2))
```
<!--output-->
```text
ND or — cells: 71 | average stock in October, unknowns ignored / set to zero: 47.59 / 44.82
```

Replacing with zero **underestimates** the average stock by 2.77 units, or 5.8% (see the hint for application 2.8): an unknown is not a zero. For "out", zero is exact: we know that there is no stock, and that is what the word means.

### Solution 2.13

The distance between `planner` and `lantern` is **3**: we delete the `p` (1 deletion), keep `lan`, replace the second `n` of `planner` with a `t` (1 replacement), keep `er`, then insert a final `n` (1 insertion). The dynamic programming table of section 2.5.3 gives this minimum in its last cell.

```python
from rapidfuzz.distance import Levenshtein
from rapidfuzz import fuzz
dist = Levenshtein.distance("planner", "lantern")
print("distance:", dist, "| similarity:", round(100 * (1 - dist / max(len("planner"), len("lantern"))), 1), "| rapidfuzz ratio:", round(fuzz.ratio("planner", "lantern"), 1))
print('token_set_ratio "candle nordic" / "nordic candle":', round(fuzz.token_set_ratio("candle nordic", "nordic candle")), "| simple ratio:", round(fuzz.ratio("candle nordic", "nordic candle"), 1))
```
<!--output-->
```text
distance: 3 | similarity: 57.1 | rapidfuzz ratio: 71.4
token_set_ratio "candle nordic" / "nordic candle": 100 | simple ratio: 46.2
```

Two lessons. `planner` and `lantern` are two **different** products, and yet their letters are alike: a middling similarity of letters is not enough to conclude. Conversely, "candle nordic" and "nordic candle" name the same product: the simple ratio misses it (46.2), `token_set_ratio` sees it (100), because it ignores the order of the words. Finally, the `ratio` of `rapidfuzz` (71.4) is not our similarity (57.1): it counts a replacement as two operations and divides the distance by the sum of the two lengths.

### Solution 2.14

```python
def total_cost(threshold, c_fp, c_fn):
    sel = S["score"] >= threshold
    fp = int((sel & ~S["is_true"]).sum()); fn = len(true_pairs) - int((sel & S["is_true"]).sum())
    return c_fp * fp + c_fn * fn
scenarios = {"5 to 1": (5, 1), "1 to 1": (1, 1)}
opt = {name: min(range(50, 101), key=lambda t: total_cost(t, *h)) for name, h in scenarios.items()}
print("optimal threshold:", opt, "| costs:", {name: total_cost(t, *scenarios[name]) for name, t in opt.items()})
```
<!--output-->
```text
optimal threshold: {'5 to 1': 83, '1 to 1': 77} | costs: {'5 to 1': 76, '1 to 1': 37}
```


When a **wrong merge costs five times as much** as a missed duplicate, the optimal threshold is **83**; when the two costs are equal, it is **77**. A higher cost for wrong merges pushes the threshold up: we accept fewer pairs and tolerate more missed duplicates, to avoid merging two different people. A threshold is a **choice about costs**, not a statistical fact.


---

# Chapter 3: Data Quality and Reconciliation — exercises and applications

> 🧭 **How to use this chapter.** This chapter of the workbook extends chapter 3 of the book. The **applications** are small guided studies on the shop's messy files (the CRM, the website's export, the register files, the supplier's catalog, the amounts typed in by hand); you redo them step by step, then you go further in the "Your turn" parts. The **exercises** (⭐ easy, ⭐⭐ medium, ⭐⭐⭐ longer) each refer to a section of the book; their **solutions** are at the end. The data are **simulated**, and the "truth" is kept in the `truth_*` files: **open the truth only at the end of a study**, to judge your work, as you would open the solution to a problem. Dates in these files put the day first.

A first cell loads the libraries and the files; the others reuse the names defined here.

```python
import os, sys, io, sqlite3, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch03 as T          # reading the register, matching, useful functions of the chapter

D = os.environ["DATA"]
read = lambda name, **kw: pd.read_csv(os.path.join(D, name), **kw)
crm, site = read("crm_customers.csv", dtype=str), read("site_orders.csv", dtype=str)
site_l, orders, lines, products = read("site_lines.csv"), read("orders.csv"), read("order_lines.csv"), read("products.csv")
catalog, entered = read("supplier_catalog.csv"), read("entered_amounts.csv")
register, files = T.read_register()
print(len(crm), "CRM rows |", len(site), "website export rows |", len(register), "register lines |", len(catalog), "catalog rows")
```
<!--output-->
```text
7140 CRM rows | 6259 website export rows | 12678 register lines | 118 catalog rows
```


## Applications

### Application 3.1 — Measuring the quality of the CRM (section 3.1)

**Goal.** Compute one indicator per dimension for the CRM, then read them like a dashboard.

**Step 1: completeness.** We count, column by column, the share of cells filled in, then the share of "complete" records (email, postal code, and consent present):

```python
completeness = (crm.notna().mean() * 100).round(1)
print(completeness[completeness < 100].to_string())
complete = crm[["email", "postal_code", "marketing_consent"]].notna().all(axis=1)
print("complete records:", int(complete.sum()), "out of", len(crm), f"({100 * complete.mean():.1f}%)")
```
<!--output-->
```text
email                96.8
postal_code          94.1
marketing_consent    69.7
complete records: 4557 out of 7140 (63.8%)
```

**Step 2: validity.** We apply six rules of form and keep, for each one, the number of failing rows. Missing values do not count as failures of form (they belong to completeness):

```python
def format_failures(series, pattern):
    return series.notna() & ~series.str.fullmatch(pattern, na=False)

rules = {
    "malformed email": format_failures(crm["email"], T.RE_EMAIL),
    "postal code ≠ 5 digits": format_failures(crm["postal_code"], T.RE_POSTAL),
    "consent outside {yes, no}": crm["marketing_consent"].notna() & ~crm["marketing_consent"].isin(["yes", "no"]),
    "city not recognized": T.canonical_city(crm["city"]).isna(),
    "unreadable birth date": T.parse_birth(crm["birth_date"]).isna(),
    "test row": crm["email"].eq("test@example.com"),
}
print(T.summarize_checks(rules, len(crm)).to_string(index=False))
```
<!--output-->
```text
                    check  failures  rate_pct
          malformed email        95       1.3
   postal code ≠ 5 digits       199       2.8
consent outside {yes, no}      2428      34.0
      city not recognized       634       8.9
    unreadable birth date       666       9.3
                 test row       140       2.0
```

**Step 3: uniqueness.** A row is redundant if its normalized email (spaces removed, lowercase) has already appeared higher up:

```python
key = crm["email"].str.strip().str.lower()
redundant = key.notna() & key.ne("test@example.com") & key.duplicated(keep="first")
print("redundant rows by email:", int(redundant.sum()), f"({100 * redundant.mean():.1f}% of the file)")
```
<!--output-->
```text
redundant rows by email: 677 (9.5% of the file)
```

**Reading the result.** Completeness is dragged down by the consent, validity by the consent field and by the city (spellings that differ but are acceptable: a check that is too strict and calls for **normalization**), and the uniqueness we measured is only partial (solution 3.3).

**Your turn.** Add a seventh validity indicator: "the phone number normalizes to ten digits" (use `T.normalize_phone`). How many rows fail? What does this result teach you about the **sensitivity** of the indicator?

### Application 3.2 — Writing the CRM checks and rerunning them in SQL (section 3.2)

**Goal.** Move from measures to **checks**: a severity, a sorted report, then the same rule in SQL.

**Step 1: the report.** We give each rule of the previous application a severity decided **before** looking at the results:

```python
severity = {"malformed email": "error", "postal code ≠ 5 digits": "error", "consent outside {yes, no}": "warning",
            "city not recognized": "warning", "unreadable birth date": "error", "test row": "error"}
report = T.summarize_checks(rules, len(crm))
report["severity"] = report["check"].map(severity)
print(report.sort_values(["severity", "failures"], ascending=[False, False]).to_string(index=False))
```
<!--output-->
```text
                    check  failures  rate_pct severity
consent outside {yes, no}      2428      34.0  warning
      city not recognized       634       8.9  warning
    unreadable birth date       666       9.3    error
   postal code ≠ 5 digits       199       2.8    error
                 test row       140       2.0    error
          malformed email        95       1.3    error
```

**Step 2: the quarantine.** The rows with severity "error" are moved to a separate table; the rest continue on their way:

```python
error_mask = np.zeros(len(crm), bool)
for name, m in rules.items():
    if severity[name] == "error":
        error_mask |= m.values
quarantine, clean_rows = crm[error_mask], crm[~error_mask]
print("in quarantine:", len(quarantine), "| kept:", len(clean_rows))
```
<!--output-->
```text
in quarantine: 1070 | kept: 6070
```

**Step 3: constraints and check queries.** We load the CRM into an in-memory database. A table with constraints refuses the insertion of an invalid row:

```python
con = sqlite3.connect(":memory:")
crm.to_sql("crm", con, index=False)
con.execute("CREATE TABLE clean_customers (crm_id INTEGER PRIMARY KEY, postal_code TEXT CHECK (postal_code IS NULL OR length(postal_code) = 5))")
for pc in ["75012", "1234"]:
    try:
        con.execute("INSERT INTO clean_customers VALUES (NULL, ?)", (pc,)); print(pc, "accepted")
    except sqlite3.IntegrityError as e:
        print(pc, "refused:", e)
```
<!--output-->
```text
75012 accepted
1234 refused: CHECK constraint failed: postal_code IS NULL OR length(postal_code) = 5
```

```sql
SELECT COUNT(*) AS invalid_postal_codes FROM crm WHERE postal_code IS NOT NULL AND length(postal_code) <> 5;
```
<!--output-->
```text
 invalid_postal_codes
                  199
```

**Your turn.** Write the SQL query that counts the rows whose consent is present but outside the list `yes`/`no`, then check that it gives the same number as pandas.

### Application 3.3 — Range or dependency? (section 3.2.3)

**Goal.** Compare three rules for spotting the data entry errors in the 6,000 lines of `entered_amounts.csv`, with the help of the truth to **judge** each rule.

**Step 1: the three rules.** A fixed bound, the statistical rule of 1.5 interquartile ranges, and the rule of dependency between columns:

```python
q1, q3 = entered["amount"].quantile([0.25, 0.75])
r_fixed = entered["amount"] > 1000
r_iqr = entered["amount"] > q3 + 1.5 * (q3 - q1)
r_dep = (entered["amount"] <= 0) | (entered["amount"] > entered["quantity"] * entered["unit_price"] + 0.01)
truth = read("truth_amounts.csv")
true = entered.merge(truth, on="line_id")["anomaly"].notna()
for name, r in {"fixed bound > $1,000": r_fixed, "1.5 interquartile ranges": r_iqr, "dependency": r_dep}.items():
    print(f"{name:26s} flagged {int(r.sum()):4d} | true {int((r & true).sum()):3d} | false alarms {int((r & ~true).sum()):3d}")
```
<!--output-->
```text
fixed bound > $1,000       flagged   28 | true  28 | false alarms   0
1.5 interquartile ranges   flagged  403 | true  52 | false alarms 351
dependency                 flagged   85 | true  85 | false alarms   0
```

**Step 2: which rule finds what?** For each **type** of anomaly, we look at the share found by each rule:

```python
tab = entered.merge(truth, on="line_id")
tab["fixed"], tab["iqr"], tab["dep"] = r_fixed.values, r_iqr.values, r_dep.values
res = tab[tab["anomaly"].notna()].groupby("anomaly")[["fixed", "iqr", "dep"]].mean().mul(100).round(0)
print(res.to_string())
```
<!--output-->
```text
                  fixed    iqr    dep
anomaly                              
decimal_x10         9.0   96.0  100.0
decimal_x100       81.0  100.0  100.0
placeholder_9999  100.0  100.0  100.0
sign_flipped        0.0    0.0  100.0
zero                0.0    0.0  100.0
```

**Reading the result.** The dependency rule finds **every** type of anomaly, without a false alarm, because it compares the amount with the quantity and the price. The statistical rule never sees negative or zero amounts (here it looks only upward) and drowns its true alerts in hundreds of large legitimate purchases. The fixed bound has no false alarms, but it finds only the enormous values: almost none of the decimal points shifted by ×10 (the table gives the share found by type), and nothing among the signs and the zeros. A range rule with only an upper bound **sees only the top of the distribution**.

**Your turn.** What is the largest fixed bound that gives as many true alerts as the rule of 1.5 interquartile ranges? How many fewer false alarms does it give? Why could you not have found it without the truth?

### Application 3.4 — Detecting a break in a series (section 3.2.5)

**Goal.** Find the day on which the website's export changes its unit, without knowing the date, and check that the register has no comparable break.

**Step 1: the median amount per day.**

```python
site["date"] = pd.to_datetime(site["created_at"].str.replace("Z", ""), format="ISO8601").dt.normalize()
site["t"] = site["total"].map(T.site_amount_to_number)
daily = site.groupby("date")["t"].median()
daily_ratio = daily / daily.rolling(7).median().shift(1)
print(daily_ratio[daily_ratio > 10].head(3).round(0).to_string())
```
<!--output-->
```text
date
2025-09-15    147.0
2025-09-16     86.0
2025-09-17     46.0
```

**Step 2: one threshold, several windows.** We check that the date found does not depend on the rolling window:

```python
for win in (3, 7, 14):
    r_ = daily / daily.rolling(win).median().shift(1)
    print("window of", win, "days: first day detected", r_[r_ > 10].index[0].date())
```
<!--output-->
```text
window of 3 days: first day detected 2025-09-15
window of 7 days: first day detected 2025-09-15
window of 14 days: first day detected 2025-09-15
```

**Step 3: the same question on the register.** We compare the median amount per ticket from one month to the next:

```python
tickets = register.dropna(subset=["amount"]).groupby(["file", "ticket"])["amount"].sum()
med = tickets.groupby("file").median()
print((med / med.shift(1)).round(2).describe()[["min", "max"]].to_string())
```
<!--output-->
```text
min    0.85
max    1.12
```

**Reading the result.** The website's break is detected on the same day whatever the window, with a ratio far above 10. In the register, the monthly median never moves by more than 15% from one month to the next: no break.

**Your turn.** What would happen if the break were a division by ten (dollars turned into tens of dollars)? Would your threshold of 10 detect it? How should it be chosen?

### Application 3.5 — Reconciling the website with the database (section 3.3.3)

**Goal.** Redo the waterfall of the website's revenue, in order: format, stray rows, definitions.

**Step 1: count and sum.**

```python
t_export = site["total"].map(T.site_amount_to_number)
db_site = orders[(orders["channel"] == "Website") & (orders["order_date"] >= "2025-01-01")]
db_revenue = db_site["order_id"].map(lines.groupby("order_id")["amount"].sum()).sum()
print("rows:", len(site), "against", len(db_site), "| sum:", round(t_export.sum(), 2), "against", round(db_revenue, 2))
```
<!--output-->
```text
rows: 6259 against 6078 | sum: 25012599.35 against 617715.45
```

**Step 2: the units, the tests, the duplicates.**

```python
after = site["created_at"].str.endswith("Z")
t_usd = t_export.where(~after, t_export / 100)
test = site["customer_email"].eq("test@example.com")
copy = site["order_ref"].duplicated(keep="first") & ~test
steps = {"unit": t_usd.sum() - t_export.sum(), "tests": -t_usd[test].sum(), "duplicates": -t_usd[copy].sum()}
print({k: round(float(v), 2) for k, v in steps.items()})
print("remaining gap:", abs(round(t_export.sum() + sum(steps.values()) - db_revenue, 2)))
```
<!--output-->
```text
{'unit': -24382796.13, 'tests': -36.24, 'duplicates': -12051.53}
remaining gap: 0.0
```

**Step 3: the daily totals.** We check that, day by day, the cleaned export and the database give the same thing (and not only over the year):

```python
clean = site[~test & ~copy].assign(usd=t_usd[~test & ~copy])
by_day_site = clean.groupby("date")["usd"].sum()
db_daily = db_site.assign(m=db_site["order_id"].map(lines.groupby("order_id")["amount"].sum())).groupby(pd.to_datetime(db_site["order_date"]))["m"].sum()
print("days compared:", len(db_daily), "| largest daily gap:", f"${(by_day_site - db_daily).abs().max():.4f}")
```
<!--output-->
```text
days compared: 365 | largest daily gap: $0.0000
```

**Your turn.** Remove the canceled orders from the export and say which number you would announce to the owner, with what sentence to define it.

### Application 3.6 — Reconciling the register with the database (section 3.3.4)

**Goal.** Read twelve files in different formats, then explain the gap between the sum of the lines and the total that the register prints.

**Step 1: the formats.** For one file, the function `T.read_register_file` returns the lines, the printed total, and the characteristics of the format:

```python
for name in ["register_2025-03.csv", "register_2025-08.csv", "register_2025-11.csv"]:
    df, total, meta = T.read_register_file(os.path.join(D, "register", name))
    print(name, "|", meta["encoding"], "| separator", repr(meta["separator"]), "|", meta["columns"], "columns |", len(df), "lines | total", total)
```
<!--output-->
```text
register_2025-03.csv | cp1252 | separator ';' | 8 columns | 916 lines | total 39038.9
register_2025-08.csv | utf-8-sig | separator ';' | 8 columns | 814 lines | total 42873.5
register_2025-11.csv | utf-8-sig | separator ',' | 9 columns | 1452 lines | total 60586.62
```

**Step 2: count and sum.**

```python
db_shop = lines.merge(orders[["order_id", "order_date", "channel"]], on="order_id")
db_shop = db_shop[(db_shop["channel"] == "Shop") & (db_shop["order_date"] >= "2025-01-01")]
print("count:", len(register), "against", len(db_shop))
print("sum  :", round(register["amount"].sum(), 2), "(read) |", round(files["printed_total"].sum(), 2), "(printed) |", round(db_shop["amount"].sum(), 2), "(database)")
```
<!--output-->
```text
count: 12678 against 12611
sum  : 547896.42 (read) | 560973.91 (printed) | 560973.91 (database)
```

**Step 3: matching line by line.** The key is ticket + item + quantity + price + rank:

```python
product_names = products[["product_id", "product_name"]]
r = T.match_register_database(register, orders, lines, product_names)
print(r["_merge"].value_counts().to_string())
copies = r[r["_merge"] == "left_only"]
empty = r[(r["_merge"] == "both") & r["amount"].isna()]
print("copies:", len(copies), "| empty amounts found in the database:", len(empty))
```
<!--output-->
```text
_merge
both          12611
left_only        67
right_only        0
copies: 67 | empty amounts found in the database: 398
```

**Step 4: the waterfall.**

```python
qp = empty["qty"] * empty["unit_price"]
steps = [register["amount"].sum(), -copies["amount"].sum(), qp.sum(), -(qp - empty["amount_db"]).sum()]
print([round(float(e), 2) for e in steps], "| total obtained:", round(sum(steps), 2), "| database:", round(db_shop["amount"].sum(), 2))
```
<!--output-->
```text
[547896.42, -3126.29, 16518.59, -314.81] | total obtained: 560973.91 | database: 560973.91
```

**Your turn.** Redo the waterfall **month by month** (use the `file` column) and build a table of twelve rows in which the remaining gap is zero everywhere.

### Application 3.7 — Reconciling the supplier's catalog (section 3.3.5)

**Goal.** Match two lists without a common key, and measure the effect of the **price tolerance**.

**Step 1: the "normalized name" key.**

```python
name_key = lambda s: s.map(lambda x: T.strip_accents(str(x)).lower().strip())
catalog["key"], products["key"] = name_key(catalog["description"]), name_key(products["product_name"])
m = catalog.merge(products[["product_id", "key", "purchase_cost"]], on="key", how="left")
m["price_gap"] = (m["purchase_price_before_tax"] / m["purchase_cost"] - 1).abs()
print(len(m), "rows after the join for", len(catalog), "catalog rows;", int(m["product_id"].isna().sum()), "without a match")
```
<!--output-->
```text
196 rows after the join for 118 catalog rows; 40 without a match
```

**Step 2: the price tolerance.** We vary the threshold and count the matched, ambiguous, and unmatched codes:

```python
for tol in (0.01, 0.035, 0.10):
    ok = m[m["price_gap"] <= tol]
    amb = ok["supplier_code"].duplicated(keep=False)
    print(f"tolerance {tol:5.1%}: matched {ok['supplier_code'].nunique():3d} | ambiguous codes {ok.loc[amb, 'supplier_code'].nunique():2d} | unmatched {len(catalog) - ok['supplier_code'].nunique():3d}")
```
<!--output-->
```text
tolerance  1.0%: matched  22 | ambiguous codes  0 | unmatched  96
tolerance  3.5%: matched  78 | ambiguous codes  2 | unmatched  40
tolerance 10.0%: matched  78 | ambiguous codes  5 | unmatched  40
```

**Step 3: the truth.** With the truth, we measure how many of the unambiguous matches are **correct**:

```python
truth_products = read("truth_products.csv")
ok = m[m["price_gap"] <= 0.035]
unamb = ok[~ok["supplier_code"].duplicated(keep=False)].merge(truth_products, on="supplier_code", suffixes=("", "_true"))
print("unambiguous matches:", len(unamb), "| exact:", int((unamb["product_id"] == unamb["product_id_true"]).sum()))
```
<!--output-->
```text
unambiguous matches: 76 | exact: 76
```

**Your turn.** With a 10% tolerance, are there any **wrong** matches among those you believe to be certain? And what happens to the number of ambiguous codes? What do you conclude about choosing a threshold that is too wide?

### Application 3.8 — Tolerances, rules, and the exception report (section 3.4)

**Goal.** Evaluate four reconciliation rules before and after cleaning, then build the exception report by owner.

**Step 1: the rules.** We reuse the objects of the previous applications (`t_export`, `db_revenue`, `clean`, `register`, `db_shop`, `copies`, `empty`). The tolerance is \$1 on the amounts and zero on the counts:

```python
def within_tolerance(a, b, abs_tol=0.01, rel_tol=0.0):
    return abs(a - b) <= max(abs_tol, rel_tol * abs(b))

rules_r = [("R1", "Website revenue", t_export.sum(), db_revenue, clean["usd"].sum(), 1.0), ("R2", "Website orders", len(site), len(db_site), len(clean), 0),
           ("R3", "Register revenue", register["amount"].sum(), db_shop["amount"].sum(), sum(steps), 1.0), ("R4", "Register lines", len(register), len(db_shop), len(register) - len(copies), 0)]
for i, n, a, b, aft, tol in rules_r:
    print(i, f"{n:20s}", "before:", "OK " if within_tolerance(a, b, tol) else "GAP", "| after:", "OK" if within_tolerance(aft, b, tol) else "GAP")
```
<!--output-->
```text
R1 Website revenue      before: GAP | after: OK
R2 Website orders       before: GAP | after: OK
R3 Register revenue     before: GAP | after: OK
R4 Register lines       before: GAP | after: OK
```

**Step 2: the exceptions.** We gather the exceptions with their owner and count them:

```python
def exceptions(source, nature, ref, amount, owner):
    return pd.DataFrame({"source": source, "nature": nature, "reference": ref, "amount": amount, "owner": owner, "status": "to do"})

exc = pd.concat([exceptions("Register", "scan copy", copies["file"] + " / " + copies["ticket"], copies["amount"], "register team"),
                 exceptions("Register", "empty amount", empty["file"] + " / " + empty["ticket"], empty["amount_db"], "register team"),
                 exceptions("Website", "export duplicate", site.loc[copy, "order_ref"], t_usd[copy], "web team"),
                 exceptions("Website", "test order", site.loc[test, "order_ref"], t_usd[test], "web team")], ignore_index=True)
print(exc.groupby("owner").agg(exceptions=("reference", "count"), amount=("amount", "sum")).round(2).to_string())
```
<!--output-->
```text
               exceptions    amount
owner                              
register team         465  19330.07
web team              181  12087.77
```

**Your turn.** Add rule R5, "match rate of the catalog ≥ 90%", and the catalog's exceptions (owner: "purchasing"). Which team has the most exceptions to deal with? Which one has the most money at stake?

### Application 3.9 — pandera and Great Expectations on the website's export (section 3.5)

**Goal.** Declare the checks on the website's export with pandera, then rerun them with Great Expectations, and compare the counts with yours.

**Step 1: the pandera schema.**

```python
import pandera.pandas as pa
site_schema = pa.DataFrameSchema({
    "order_ref": pa.Column(str, unique=True),
    "status": pa.Column(str, pa.Check.isin(["paid", "cancelled"])),
    "currency": pa.Column(str, pa.Check.isin(["USD"])),
    "customer_email": pa.Column(str, pa.Check(lambda s: s != "test@example.com", name="not a test email")),
})
try:
    site_schema.validate(site[["order_ref", "status", "currency", "customer_email"]], lazy=True)
except pa.errors.SchemaErrors as e:
    failures = e.failure_cases
print(failures.groupby(["column", "check"])["index"].nunique().to_string())
```
<!--output-->
```text
column          check                      
currency        isin(['USD'])                  1272
customer_email  not a test email                 60
order_ref       field_uniqueness                242
status          isin(['paid', 'cancelled'])    2444
```

**Step 2: the same thing with Great Expectations.**

```python
import great_expectations as gx
E = gx.expectations
with T.quiet():
    ctx = gx.get_context(mode="ephemeral")
    batch_def = ctx.data_sources.add_pandas("shop").add_dataframe_asset("site").add_batch_definition_whole_dataframe("all")
    suite = ctx.suites.add(gx.ExpectationSuite(name="site"))
    for e in [E.ExpectColumnValuesToBeUnique(column="order_ref"), E.ExpectColumnValuesToBeInSet(column="status", value_set=["paid", "cancelled"]),
              E.ExpectColumnValuesToBeInSet(column="currency", value_set=["USD"])]:
        suite.add_expectation(e)
    res = ctx.validation_definitions.add(gx.ValidationDefinition(name="site", data=batch_def, suite=suite)).run(batch_parameters={"dataframe": site})
for x in res.results:
    print(f"{x.expectation_config.type:36s} {x.expectation_config.kwargs['column']:10s} {'OK  ' if x.success else 'FAIL'} | unexpected: {x.result['unexpected_count']}")
```
<!--output-->
```text
expect_column_values_to_be_unique    order_ref  FAIL | unexpected: 242
expect_column_values_to_be_in_set    status     FAIL | unexpected: 2444
expect_column_values_to_be_in_set    currency   FAIL | unexpected: 1272
```


**Reading the result.** The two tools give the **same** counts for the status (2,444) and the currency (1,272); the email test (60 rows) exists only in pandera (we did not write the rule for Great Expectations). For uniqueness, they count 242 rows: **both** members of each pair of identical numbers, whereas `duplicated(keep="first")` counts only 121 (the copy). Same rule, different **counting convention**: before comparing a number of failures between two tools, check what it counts.

**Your turn.** Are the failing "statuses" real errors, or different spellings (case) of the same value? Change the rule (or normalize first) so as to flag only what is really wrong.

## Exercises

### Exercise 3.1 ⭐ — The completeness of the CRM (section 3.1.2)

Compute the completeness of each column of the CRM, then the share of records in which the email, the phone number, and the city are **all** filled in. Why is this rate equal to that of the email alone?

### Exercise 3.2 ⭐ — Validating a phone number (section 3.1.3)

After all separators have been removed, a phone number is valid if it is made up of ten digits and starts with `0` (numbers written with `+99` are brought back to `0`). How many phone numbers are invalid? What does this number say about the value of this indicator? What additional rule would detect the test rows?

### Exercise 3.3 ⭐⭐ — Choosing a uniqueness key (sections 3.1.3 and 3.1.8)

We want to measure the redundancy of the CRM. Compare three keys: the normalized email, the normalized phone number, and "email **or** phone". For each one, how many rows are redundant? Then open the truth (`truth_crm.csv`): how many redundant rows does the truth count, and, for the email and for the phone, how many groups of rows mix **different customers**?

### Exercise 3.4 ⭐⭐ — The dashboard before and after correction (section 3.1.7)

In the book's dashboard, the accuracy and the consistency of the website's export stand at 59.8%. Recompute the indicator "total matches the database" after correcting the unit (division by one hundred from September 15 on) and removing the test orders and the duplicates. What does it become?

### Exercise 3.5 ⭐ — The average that hides (section 3.1.8)

For each source that has validity indicators, compare the **average** of these indicators with the **worst** one (use `T.quality_indicators`). In which case is the average falsely reassuring?

### Exercise 3.6 ⭐ — Too strict, or normalizable? (section 3.2.2)

The rule "the website's currency is `USD`" fails for some of the rows. How many? Show that these failures are merely different spellings (`usd`, `$`) by normalizing before you check, and say which check you would keep in production.

### Exercise 3.7 ⭐⭐ — A dependency check (section 3.2.3)

For the register files from October to December (which contain the discount column), check that the amount equals `quantity × price × (1 − discount / 100)` to within one cent, on the lines where the amount is present. Why is this check impossible for the files from January to September?

### Exercise 3.8 ⭐⭐ — Does the register have a break? (section 3.2.5)

Compute the average order value (per ticket) by month in the register. What is the largest ratio between two consecutive months? Does this ratio resemble that of the website on September 15? How do you explain it?

### Exercise 3.9 ⭐⭐ — SQL constraints (section 3.2.7)

Load the CRM into an in-memory SQLite database. Write (1) a table with `CHECK` constraints on the postal code and the consent; (2) the query that returns the emails present more than once (after `lower(trim(...))`), with their number of occurrences; (3) the query that counts the website's orders without any line.

### Exercise 3.10 ⭐⭐ — The register's waterfall in December (section 3.3.4)

Take the waterfall of section 3.3.4 again, but for the month of **December** alone. What are the number of copies, the number of empty amounts, and the remaining gap?

### Exercise 3.11 ⭐⭐⭐ — The website's waterfall in September (section 3.3.3)

The month of September is cut in two by the change of unit. Build the waterfall of the website's revenue for **September alone**: how many export rows before the 15th, and how many from the 15th on? What amount does the unit error add to the month's raw sum? Is the remaining gap zero?

### Exercise 3.12 ⭐⭐⭐ — Tolerance and exceptions by month (section 3.4)

For the register, compute by month the relative gap between the sum of the amounts read and the printed total. With a relative tolerance of 0.5%, how many months pass **before** cleaning? And after cleaning (copies removed, empty amounts filled in)? Finally, build the table of exceptions by file (copies and empty amounts) and say which month has the most.

## Solutions

### Solution 3.1

```python
print((crm.notna().mean() * 100).round(1)[lambda s: s < 100].to_string())
f = crm[["email", "phone", "city"]].notna().all(axis=1)
print("email, phone, and city filled in:", round(100 * f.mean(), 1), "% | email alone:", round(100 * crm["email"].notna().mean(), 1), "%")
```
<!--output-->
```text
email                96.8
postal_code          94.1
marketing_consent    69.7
email, phone, and city filled in: 96.8 % | email alone: 96.8 %
```

The phone number and the city are 100% filled in: the "complete" record on these three columns therefore depends only on the email, and the two rates are equal. A composite indicator can never be better than its most incomplete column.

### Solution 3.2

```python
phone = T.normalize_phone(crm["phone"])
print("invalid phone numbers:", int(phone.isna().sum()), "| all-zero numbers:", int((phone == "0000000000").sum()))
```
<!--output-->
```text
invalid phone numbers: 0 | all-zero numbers: 140
```

No phone number is invalid: **all** the spellings normalize, including `0000000000`, the placeholder value of the test rows. An indicator of validity of form does not detect values that are absurd but well formed. To detect the test rows, you need a **rule on content** ("the phone number is not a string of zeros", "the email is not the team's own"), which is a matter of **business** validity, beyond form.

### Solution 3.3

```python
v = read("truth_crm.csv").assign(crm_id=lambda d: d["crm_id"].astype(str))
real = crm[crm["email"].ne("test@example.com")].copy()
real["tel"] = T.normalize_phone(real["phone"]); real["key"] = real["email"].str.strip().str.lower()
real = real.merge(v[["crm_id", "customer_id"]], on="crm_id")
print("redundant rows according to the truth:", int(v["is_duplicate"].sum()))
for name, col in {"email": "key", "phone": "tel"}.items():
    k = real[col].dropna()
    mixed = int((real.loc[k.index].groupby(col)["customer_id"].nunique() > 1).sum())
    print(f"{name:10s} redundant {int(k.duplicated().sum()):4d} | groups that mix customers: {mixed}")
either = (real["key"].notna() & real["key"].duplicated()) | (real["tel"].notna() & real["tel"].duplicated())
print("email or phone: redundant", int(either.sum()))
```
<!--output-->
```text
redundant rows according to the truth: 1000
email      redundant  677 | groups that mix customers: 3
phone      redundant 1000 | groups that mix customers: 0
email or phone: redundant 1003
```


The truth counts 1,000 redundant rows. The **phone** finds 1,000, the exact count, without any group that mixes customers; the **email** finds only 677, and 3 of its groups mix different customers (people with the same name whose addresses coincide); "email or phone" finds 1,003, or 3 more than the truth: these are the people with the same name. The best indicator is the one whose key is **the most stable from one copy to another**: here the phone number (the copies keep it, apart from its layout), not the email (missing or damaged in about one copy out of three). In real life, a phone number can also be shared by a family or change over time; here the simulation keeps it fixed. Note that a **count** equal to the truth does not prove that each row is the right one; here the check by group (no mixing of customers) confirms it.

### Solution 3.4

```python
t_export = site["total"].map(T.site_amount_to_number)
after = site["created_at"].str.endswith("Z")
t_usd = t_export.where(~after, t_export / 100)
oid = site["order_ref"].str.extract(r"WEB-(\d{6})")[0].astype(float)
db_t = oid.map(lines.groupby("order_id")["amount"].sum())
keep = ~site["customer_email"].eq("test@example.com") & ~site["order_ref"].duplicated()
for name, series in {"raw reading": t_export, "unit corrected": t_usd}.items():
    ok = ((series - db_t).abs() <= 0.01)[keep & db_t.notna()]
    print(f"{name:16s} exact orders: {100 * ok.mean():.1f}%")
```
<!--output-->
```text
raw reading      exact orders: 59.9%
unit corrected   exact orders: 100.0%
```

Once the unit is corrected, **all** the orders are exact (100%). The dashboard's 59.8% did not measure a diffuse defect but **a single batch defect**: a change of unit on 40% of the rows. (The raw reading gives 59.9% here, and not 59.8%, because the duplicates have been removed.)

### Solution 3.5

```python
ind = T.quality_indicators(crm, site, read("site_lines.csv"), register, files, orders, lines, products, REF)
val = ind[ind["dimension"] == "Validity"].groupby("source")["value"].agg(["mean", "min"]).round(1)
print(val.to_string())
```
<!--output-->
```text
         mean   min
source             
CRM      95.0  90.3
Website  79.9  61.0
```

For the website, the average of the validity indicators (about 80%) hides one indicator at 61% (the status in lowercase) and another at 99% (the test orders): the average is falsely reassuring about a column that fails for **four rows out of ten**. So look at **each indicator**, and the worst one in particular.

### Solution 3.6

```python
gap = ~site["currency"].eq("USD")
norm = site["currency"].str.upper().replace({"$": "USD"})
print("currencies ≠ USD:", int(gap.sum()), "| after normalization:", int((~norm.eq("USD")).sum()))
```
<!--output-->
```text
currencies ≠ USD: 1272 | after normalization: 0
```

The strict rule fails for about a fifth of the rows, but **none** of them is a real error: here, `usd` and `$` are two ways of writing US dollars (the shop sells only in US dollars; elsewhere, `$` alone could also be a Canadian or an Australian dollar). In production, we keep the check **after** normalization ("the normalized currency is USD"), which fails only if another currency appears.

### Solution 3.7

```python
q4 = register[register["file"] >= "register_2025-10.csv"].dropna(subset=["amount"])
expected = (q4["qty"] * q4["unit_price"] * (1 - q4["discount_pct"] / 100)).round(2)
fail = (q4["amount"] - expected).abs() > 0.011
print("lines tested:", len(q4), "| failing:", int(fail.sum()))
```
<!--output-->
```text
lines tested: 4135 | failing: 0
```

No line fails: the amount is consistent with the quantity, the price, and the discount. (The threshold is 0.011 rather than 0.01 because computers store decimals approximately: a gap of exactly one cent could otherwise come out slightly above 0.01.) For January to September, the discount column **does not exist** in the file: we can check only the inequality `amount ≤ quantity × price`, not the equality. A check depends on the **information available** in the source.

### Solution 3.8

```python
ao = register.dropna(subset=["amount"]).groupby(["file", "ticket"])["amount"].sum().groupby("file").mean()
r_ = (ao / ao.shift(1)).dropna()
print("average order value by month:", ao.round(1).tolist())
print("largest ratio between two months:", round(float(max(r_.max(), 1 / r_.min())), 2))
```
<!--output-->
```text
average order value by month: [92.9, 99.6, 94.9, 106.1, 102.3, 103.4, 108.6, 122.4, 100.9, 102.6, 95.9, 98.4]
largest ratio between two months: 1.21
```


The largest ratio is 1.21 (between August and September, a change of about twenty percent, the size you expect from ordinary variation in purchases): there is **no break** comparable to that of the website (a ratio of the order of 100). This agrees with what we have seen: the register's three formats change the **form** (separator, decimal mark) but not the **meaning** of the amounts, which stay in dollars.

### Solution 3.9

```python
con = sqlite3.connect(":memory:")
crm.to_sql("crm", con, index=False); site.to_sql("site", con, index=False); site_l.to_sql("site_lines", con, index=False)
con.execute("CREATE TABLE clean (id INTEGER PRIMARY KEY, postal_code TEXT CHECK (postal_code IS NULL OR length(postal_code) = 5), consent TEXT CHECK (consent IN ('yes', 'no')))")
print(con.execute("SELECT lower(trim(email)), COUNT(*) FROM crm WHERE email IS NOT NULL AND email <> 'test@example.com' GROUP BY 1 HAVING COUNT(*) > 1 ORDER BY 2 DESC LIMIT 3").fetchall())
print(con.execute("SELECT COUNT(*) FROM site s LEFT JOIN site_lines l ON l.order_ref = s.order_ref WHERE l.order_ref IS NULL").fetchone())
```
<!--output-->
```text
[('zomonin.valgren@example.org', 3), ('yulono.wenmer@mail.example', 3), ('tamonia.nevtier21@courier.test', 3)]
(60,)
```

The first query returns the addresses that are repeated most (three times each; remove `LIMIT 3` to get them all); the second counts the orders without lines: these are the test orders, which we found in 3.2.4. The `clean` table would refuse any insertion with a four-digit postal code or a consent outside the list (but it accepts an empty consent: add `NOT NULL` to forbid it).

### Solution 3.10

```python
r = T.match_register_database(register, orders, lines, products[["product_id", "product_name"]])
dec = r[r["file"] == "register_2025-12.csv"]
copies = dec[dec["_merge"] == "left_only"]
empty = dec[(dec["_merge"] == "both") & dec["amount"].isna()]
qp = empty["qty"] * empty["unit_price"]
amount_read = register.loc[register["file"] == "register_2025-12.csv", "amount"].sum()
total = files.set_index("file").loc["register_2025-12.csv", "printed_total"]
end = amount_read - copies["amount"].sum() + qp.sum() - (qp - empty["amount_db"]).sum()
print("copies:", len(copies), "| empty:", len(empty), "| read:", round(amount_read, 2), "| printed total:", total, "| after the waterfall:", round(end, 2), "| remaining gap:", abs(round(end - total, 2)))
```
<!--output-->
```text
copies: 6 | empty: 63 | read: 70924.34 | printed total: 73384.87 | after the waterfall: 73384.87 | remaining gap: 0.0
```

The remaining gap is zero: December reconciles like the whole year, with its own copies and its own empty amounts. The month has the most empty amounts of the year because it has the most lines (1,694).

### Solution 3.11

```python
t_export = site["total"].map(T.site_amount_to_number)
after = site["created_at"].str.endswith("Z")
t_usd = t_export.where(~after, t_export / 100)
month = pd.to_datetime(site["created_at"].str.replace("Z", ""), format="ISO8601").dt.month
sept = month.eq(9)
test = site["customer_email"].eq("test@example.com"); copy = site["order_ref"].duplicated() & ~test
db_s = orders[(orders["channel"] == "Website") & orders["order_date"].str.startswith("2025-09")]
db_revenue = db_s["order_id"].map(lines.groupby("order_id")["amount"].sum()).sum()
print("export rows before the 15th / from the 15th on:", int((sept & ~after).sum()), "/", int((sept & after).sum()))
print("raw sum:", round(t_export[sept].sum(), 2), "| unit error:", round((t_export[sept] - t_usd[sept]).sum(), 2), "| database:", round(db_revenue, 2))
print("tests:", round(t_usd[sept & test].sum(), 2), "| duplicates:", round(t_usd[sept & copy].sum(), 2), "| remaining gap:", abs(round(t_usd[sept & ~test & ~copy].sum() - db_revenue, 2)))
```
<!--output-->
```text
export rows before the 15th / from the 15th on: 248 / 294
raw sum: 3137730.81 | unit error: 3081125.52 | database: 55537.5
tests: 2.01 | duplicates: 1065.78 | remaining gap: 0.0
```


September has 248 export rows in dollars (before the 15th) and 294 in cents (from the 15th on), tests and duplicates included. The month's raw sum is \$3,137,731 while the database gives \$55,538: **56 times** too much, because the unit error adds \$3,081,126 to the sum. Once the unit, the tests, and the duplicates have been dealt with, the remaining gap is **zero**.

### Solution 3.12

```python
amount_read = register.groupby("file")["amount"].sum()
printed = files.set_index("file")["printed_total"]
r = T.match_register_database(register, orders, lines, products[["product_id", "product_name"]])
copies = r[r["_merge"] == "left_only"].groupby("file")["amount"].sum()
empty = r[(r["_merge"] == "both") & r["amount"].isna()].groupby("file")["amount_db"].sum()
cleaned = amount_read - copies.reindex(amount_read.index, fill_value=0) + empty.reindex(amount_read.index, fill_value=0)
t = pd.DataFrame({"gap_before_pct": (100 * (amount_read - printed) / printed).round(2), "gap_after_pct": (100 * (cleaned - printed) / printed).round(3)})
print("months within the 0.5% tolerance: before", int((t["gap_before_pct"].abs() <= 0.5).sum()), "| after", int((t["gap_after_pct"].abs() <= 0.5).sum()))
exc = pd.DataFrame({"copies": r[r["_merge"] == "left_only"].groupby("file").size(), "empty": r[(r["_merge"] == "both") & r["amount"].isna()].groupby("file").size()}).fillna(0).astype(int)
print(exc.assign(total=exc.sum(axis=1)).sort_values("total", ascending=False).head(3).to_string())
```
<!--output-->
```text
months within the 0.5% tolerance: before 0 | after 12
                      copies  empty  total
file                                      
register_2025-12.csv       6     63     69
register_2025-11.csv       8     48     56
register_2025-10.csv       4     38     42
```

Before cleaning, none of the twelve months is within the 0.5% tolerance; afterward, **all** of them are, and the gap is even zero. The file with the most exceptions is that of **December** (the largest number of lines): the number of exceptions follows activity, so a rate per line (around 3% of empty amounts and 0.5% of copies over the year) would say more than a raw count.


---

# Chapter 4: Documentation and Data Dictionaries — exercises and applications

> 🧭 This chapter of the workbook extends chapter 4 of the book. The **applications** are small guided studies, to be redone step by step: a dataset sheet, the log of a cleaning, dictionaries, the test of a dictionary, a glossary, a lineage, fingerprints, and the replay of a number from the raw files. The **exercises** (⭐ easy, ⭐⭐ medium, ⭐⭐⭐ longer) ask you to apply one idea from the book; each refers to the section concerned, and a **solution** follows. The `truth_*.csv` files serve only to **judge** your choices once the work is done.

```python
import os, sys, json, shutil, tempfile
import numpy as np
import pandas as pd

sys.path.insert(0, "build")
import tools_ch04 as T

TMP4C = tempfile.mkdtemp(prefix="doc4c_", dir=os.environ.get("TMPDIR"))
```

## Applications

### Application 4.1 — The sheet of the website export (section 4.1.2)

**Goal.** Fill in the sheet of a dataset you have just received: the export of the website's orders (`site_orders.csv`). We **measure** what the file reveals, we **observe** its defects, then we record them under the heading "known limits".

**Step 1: read without guessing anything, and look at the grain.** We read everything as text and check whether the announced key (`order_ref`) really identifies a row.

```python
so = T.load("site_orders", dtype=str)
print("rows:", len(so), "| columns:", len(so.columns))
print("duplicated order_ref:", int(so["order_ref"].duplicated().sum()))
print("test orders (email test@example.com):", int(so["customer_email"].str.strip().str.lower().eq("test@example.com").sum()))
print("statuses:", so["status"].value_counts().to_dict())
```
<!--output-->
```text
rows: 6259 | columns: 9
duplicated order_ref: 121
test orders (email test@example.com): 60
statuses: {'paid': 3629, 'PAID': 1537, 'Paid': 907, 'cancelled': 186}
```

**Reading the result.** The file has 6,259 rows and 9 columns. The announced key is **not unique**: 121 rows repeat an `order_ref` already seen. 60 rows are test orders, and the paid status is written in three ways (`paid`, `PAID`, `Paid`), on top of 186 `cancelled` rows. These are limits to record in the sheet.

**Step 2: the change of units.** The website team mentioned that `total` changes units on some date. We **check** it: we convert the text to numbers and compare the median totals before and after September 15.

```python
value = pd.to_numeric(so["total"].str.replace(r"[^\d,.]", "", regex=True).str.replace(",", "."), errors="coerce")
after = so["created_at"] >= "2025-09-15"
print("median total before September 15:", value[~after].median(), "| after:", value[after].median())
print("ratio:", round(value[after].median() / value[~after].median(), 1))
```
<!--output-->
```text
median total before September 15: 82.93 | after: 7808.0
ratio: 94.2
```

**Reading the result.** The median total goes from \$82.93 before September 15 to 7,808 after: a ratio of about **100** (94 here, the difference coming from the normal variation of order values from one period to another). The change of units is **confirmed by the data**: this line of the sheet is no longer a rumor.

**Step 3: the sheet.** We record what we know, including the defects we discovered.

```python
T.dataset_sheet(so, **{
    "name": "site_orders (v1)", "source": "export from the website's platform", "extraction date": "2025-12-31",
    "scope": "orders of the Website channel, year 2025", "one row =": "one order, EXCEPT export duplicates",
    "key": "order_ref (not unique: duplicates)", "known limits": "duplicates, test orders, status in 3 cases",
    "limit no. 2": "total as text; in cents from September 15 on", "rights": "email addresses: personal data"})
```
<!--output-->
```text
name                  : site_orders (v1)
source                : export from the website's platform
extraction date       : 2025-12-31
scope                 : orders of the Website channel, year 2025
one row =             : one order, EXCEPT export duplicates
key                   : order_ref (not unique: duplicates)
known limits          : duplicates, test orders, status in 3 cases
limit no. 2           : total as text; in cents from September 15 on
rights                : email addresses: personal data
rows                  : 6,259
columns               : 9
content fingerprint   : 62e9ab3b38ed
```

**Your turn.** Add the "version" heading and the owner of the dataset. What would you say to the person who delivered the export, to obtain the exact extraction date?

### Application 4.2 — The log of the website export's cleaning (sections 4.1.3 and 4.1.4)

**Goal.** Clean the website's export, recording **every** decision in a log, check the conservation equation, then judge the cleaning with the truth.

**Step 1: the cleaning function.** Four steps: test orders, export duplicates, canceled orders (following the glossary's definition), then conversion of the total into dollars.

```python
def clean_website(raw):
    j = T.Log("website", raw)
    df = raw.copy()
    test = df["customer_email"].str.strip().str.lower().eq("test@example.com")
    df = j.step(df, df[~test].copy(), "remove the test orders", "they are not customers")
    df = j.step(df, df.drop_duplicates("order_ref").copy(), "one row per order_ref", "a retried export does not create an order")
    df["status"] = df["status"].str.lower()
    df = j.step(df, df[df["status"] != "cancelled"].copy(), "remove the canceled orders", "excluded from revenue (glossary)")
    nb = pd.to_numeric(df["total"].str.replace(r"[^\d,.]", "", regex=True).str.replace(",", "."), errors="coerce")
    cents = df["created_at"] >= "2025-09-15"
    df["total_usd"] = np.where(cents, nb / 100, nb)
    df = j.step(df, df, "total: text to number; cents to dollars from September 15 on", "the unit depends on the date", modified=int(cents.sum()))
    return df, j

site_clean, lg = clean_website(so)
print(lg.table()[["step", "before", "after", "removed", "modified"]].to_string(index=False))
print("read, removed, final:", lg.conservation())
```
<!--output-->
```text
step  before  after  removed  modified
read    6259   6259        0         0
   1    6259   6199       60         0
   2    6199   6078      121         0
   3    6078   5897      181         0
   4    5897   5897        0      2367
read, removed, final: (6259, 362, 5897)
```

**Reading the result.** 6,259 rows read, 60 + 121 + 181 removed, 5,897 final rows: the conservation equation balances. Step 4 removes nothing but **modifies 2,367 rows** (the 2,367 orders from September 15 on, whose total goes from cents to dollars).

**Step 2: judge with the truth.** The truth file says which rows were tests, export duplicates, or canceled orders, and what the true total was.

```python
tru = T.load("truth_site")
base = tru[~tru["defect"].isin(["test", "export_duplicate"])].drop_duplicates("order_ref")
print("truth: tests", int((tru["defect"] == "test").sum()), "| duplicates", int((tru["defect"] == "export_duplicate").sum()),
      "| canceled", int((base["defect"] == "cancelled").sum()))
chk = site_clean.merge(tru.drop_duplicates("order_ref")[["order_ref", "true_total"]], on="order_ref")
print("largest gap between total_usd and the true total: $", round((chk["total_usd"] - chk["true_total"]).abs().max(), 2))
print("orders left:", len(site_clean), "| revenue:", T.usd(site_clean["total_usd"].sum()))
```
<!--output-->
```text
truth: tests 60 | duplicates 121 | canceled 181
largest gap between total_usd and the true total: $ 0.0
orders left: 5897 | revenue: $600,164.13
```

**Reading the result.** The cleaning removes **exactly** what the truth says: 60 tests, 121 duplicates, 181 canceled orders, and the converted total matches the true total with no gap at all. Cleaned revenue is \$600,164.13. There is nothing normal about this perfect result: the rules are **exact** because the defects were manufactured to fit them; on real data, a cleaning would also make wrong merges, as in the book (section 4.1.5).

**Your turn.** What would happen if we forgot to convert the cents? Calculate the revenue **without** the conversion and compare.

### Application 4.3 — The dictionary of `customers` and `products` (sections 4.2.2 and 4.2.3)

**Goal.** Produce a skeleton for two reference tables, complete it with the business information, store it as CSV, and read it back.

**Step 1: the skeletons.**

```python
customers = T.load("customers")
products = T.load("products")
print(T.skeleton(customers)[["column", "type", "missing_pct", "distinct", "min", "max"]].to_string(index=False))
print()
print(T.skeleton(products)[["column", "type", "distinct", "min", "max"]].to_string(index=False))
```
<!--output-->
```text
             column  type  missing_pct  distinct        min        max
        customer_id int64          0.0      6000          1       6000
        signup_date   str          0.0      2541 2018-01-01 2025-12-30
         birth_year int64          0.0        68       1940       2007
               city   str          0.0        20     City A     City T
acquisition_channel   str          0.0         3       Shop    Website
       loyalty_card int64          0.0         2          0          1
        valid_email int64          0.0         2          0          1
  marketing_consent int64          0.0         2          0          1

       column    type  distinct           min             max
   product_id   int64       120             1             120
 product_name     str        60 Apron compact Étagère compact
     category     str         6          Bath      Stationery
selling_price float64        64           2.9           152.9
purchase_cost float64       117          1.53            71.1
     supplier     str         8    Supplier A      Supplier H
  launch_date     str       118    2018-01-30      2023-11-25
```

**Step 2: completing and storing.** `full_dictionary` merges the skeleton and the information entered by hand (`META`). We store the result as CSV, then read it back.

```python
dc, dp = T.full_dictionary(customers, "customers"), T.full_dictionary(products, "products")
path = os.path.join(TMP4C, "dictionary_products_v1.csv")
dp.to_csv(path, index=False)
reread = pd.read_csv(path)
print("read back:", reread.shape, "| dictionary columns:", list(reread.columns))
print(reread[["column", "label", "unit", "allowed_values", "sensitivity"]].fillna("").to_string(index=False))
```
<!--output-->
```text
read back: (7, 11) | dictionary columns: ['column', 'type', 'missing_pct', 'example', 'label', 'unit', 'allowed_values', 'required', 'missing_code', 'rule_or_source', 'sensitivity']
       column                           label              unit                             allowed_values  sensitivity
   product_id              Product identifier                                                                          
 product_name                      Trade name                                                                          
     category                        Category                   Cookware|Home|Décor|Stationery|Garden|Bath             
selling_price Catalog selling price, with tax                 $                                                        
purchase_cost  Unit purchase cost, before tax                 $                                            confidential
     supplier                        Supplier                                                                          
  launch_date       Date added to the catalog date (yyyy-mm-dd)                                                        
```

**Step 3: a trap the skeleton points out.** Does `product_name` have as many distinct values as there are rows? And what does the dictionary say about it?

```python
print("products:", len(products), "| distinct names:", products["product_name"].nunique())
print("rule written in the dictionary:", dp.loc[dp["column"] == "product_name", "rule_or_source"].iloc[0])
```
<!--output-->
```text
products: 120 | distinct names: 60
rule written in the dictionary: catalog; NOT unique (see limits)
```

**Reading the result.** The catalog has 120 products but only **60 distinct names**: each name is carried by two products (almost always at different prices). A join on the name would double the rows. The dictionary says so in plain words ("NOT unique"): this is the sentence that keeps a colleague from joining on `product_name`.

**Your turn.** Which columns of `customers` would you mark as "sensitive", and why? Compare with the dictionary's `sensitivity` column.

### Application 4.4 — The dictionary test (section 4.2.5)

**Goal.** Turn the dictionary into a **check**: let it stop the chain, then use it as the specification for a cleaning.

**Step 1: a check that blocks.** We wrap the verification in a function that raises an error.

```python
def control(df, dico, name):
    anomalies = T.check_dictionary(df, dico)
    if anomalies:
        raise AssertionError(f"{name} does not match its dictionary:\n- " + "\n- ".join(anomalies))
    return "ok"

print("customers:", control(customers, dc, "customers"))
degraded = customers.drop(columns="valid_email").assign(country="Country P1")
degraded.loc[3, "loyalty_card"] = 5
try:
    control(degraded, dc, "degraded customers")
except AssertionError as e:
    print(e)
```
<!--output-->
```text
customers: ok
degraded customers does not match its dictionary:
- column missing from the dictionary: country
- loyalty_card: 1 value(s) outside the domain (0|1)
- dictionary column missing from the file: valid_email
```

**Reading the result.** The check raises an error that **names the three anomalies**: the added column `country`, the value `5` outside the domain `0|1` of `loyalty_card`, and the missing column `valid_email`. The chain would stop there, before a wrong calculation goes out.

**Step 2: the CRM's dictionary as a specification.** On the raw CRM, the test lists what has to be cleaned. We correct the **consent** (seven spellings), then run it again.

```python
crm = T.load("crm_customers", dtype=str)
dcrm = T.full_dictionary(crm, "crm_customers")
print("before:", [a for a in T.check_dictionary(crm, dcrm) if a.startswith("marketing_consent")])
yes = {"yes", "y", "1", "true"}
crm["marketing_consent"] = crm["marketing_consent"].str.strip().str.lower().map(lambda v: np.nan if pd.isna(v) else ("yes" if v in yes else v))
print("after:", [a for a in T.check_dictionary(crm, dcrm) if a.startswith("marketing_consent")])
```
<!--output-->
```text
before: ['marketing_consent: 2428 value(s) outside the domain (yes|no)', 'marketing_consent: 2161 empty value(s) although the column is required']
after: ['marketing_consent: 2161 empty value(s) although the column is required']
```

**Reading the result.** Normalization makes the 2,428 consents outside the domain disappear (`Y`, `1`, `TRUE`, `YES`... become `yes`). The **2,161 empty ones** remain: these are consents that were **never filled in**, and a cleaning cannot invent them.

**Your turn.** Empty consents remain although the column is required. Is this a defect of the data or of the dictionary? Argue your case, then propose a change to the dictionary (and note it in a change log).

### Application 4.5 — A glossary for the shop (section 4.2.6)

**Goal.** Measure what a definition changes, then fix it in a glossary that a program can use.

**Step 1: "active customer" under three definitions, by acquisition channel.**

```python
orders = T.load("orders"); orders["day"] = pd.to_datetime(orders["order_date"])
cus = T.load("customers").set_index("customer_id")
ref = pd.Timestamp("2025-12-31")
def active(days, minimum=1):
    r = orders[orders["day"] > ref - pd.Timedelta(days=days)].groupby("customer_id").size()
    return r[r >= minimum].index
res = pd.DataFrame({"1 order, 12 months": cus.loc[active(365), "acquisition_channel"].value_counts(),
                    "1 order, 6 months": cus.loc[active(183), "acquisition_channel"].value_counts(),
                    "2 orders, 12 months": cus.loc[active(365, 2), "acquisition_channel"].value_counts()})
print(res.assign(**{"signed up": cus["acquisition_channel"].value_counts()}).to_string())
```
<!--output-->
```text
                     1 order, 12 months  1 order, 6 months  2 orders, 12 months  signed up
acquisition_channel                                                                       
Shop                               1916               1561                 1323       2957
Website                            1496               1216                 1019       2329
Social                              463                371                  312        714
```

**Reading the result.** As of December 31, 2025, the shop channel has 1,916 active customers under the first definition, out of 2,957 signed up; the website 1,496 out of 2,329; social media 463 out of 714. The three definitions do not change the ranking of the channels (shop, website, social media), and the proportion of customers with at least two orders among those who have one is similar from one channel to another (about 67% to 69%): the choice of definition moves the **total**, not the comparison between channels. It is worth knowing, so as not to worry needlessly when two colleagues quote different totals.

**Step 2: "average order value" under three definitions.**

```python
lines = T.load("order_lines")
x = lines.merge(orders, on="order_id")
x25 = x[x["order_date"] >= "2025-01-01"]
with_tax = x25["amount"].sum() / x25["order_id"].nunique()
before_tax = with_tax / 1.2
by_channel = (x25.groupby("channel")["amount"].sum() / x25.groupby("channel")["order_id"].nunique())
print("with tax, after discounts:", T.usd(with_tax), "| before tax:", T.usd(before_tax), "| mean of the channels' averages:", T.usd(by_channel.mean()))
```
<!--output-->
```text
with tax, after discounts: $102.33 | before tax: $85.27 | mean of the channels' averages: $102.38
```

**Reading the result.** The average order value in 2025 is \$102.33 with tax, after discounts, and \$85.27 before tax. The mean of the channels' average order values (\$102.38) is close to it **here**, because the three averages are close to one another; if they were very different, and the channels of unequal size, the gap would be larger. The glossary's rule (calculate on the total) protects against this risk, even when it is small.

**Step 3: the glossary, in YAML.** We write the adopted definitions in a form a program can read, then read it back.

```python
import yaml
glossary = {"active_customer": {"definition": "at least one paid order in the last 12 months", "calculation": "COUNT(DISTINCT customer_id), orders from January 1 to December 31", "owner": "shop owner"},
            "average_order_value": {"definition": "revenue with tax, after discounts / distinct orders, on the total", "calculation": "SUM(amount) / COUNT(DISTINCT order_id)", "owner": "analysis"}}
path = os.path.join(TMP4C, "glossary_v1.yaml")
open(path, "w", encoding="utf-8").write(yaml.safe_dump(glossary, allow_unicode=True, sort_keys=False))
print(list(yaml.safe_load(open(path, encoding="utf-8"))), "|", yaml.safe_load(open(path, encoding="utf-8"))["average_order_value"]["calculation"])
```
<!--output-->
```text
['active_customer', 'average_order_value'] | SUM(amount) / COUNT(DISTINCT order_id)
```

**Your turn.** Add the book's "canceled order" entry and a "quarter" entry. What would be the counterexample for each?

### Application 4.6 — The lineage of a report and impact analysis (sections 4.3.2 and 4.3.3)

**Goal.** Describe the dependencies of a deliverable, go upstream, measure the impact downstream, and draw the graph.

**Step 1: build the lineage.** We start from a shortened version of the book's summary and add a parameter file (the tax rate) on which the margin calculation depends.

```python
L = T.Lineage()
for name in ["orders", "order_lines", "products", "parameters.yaml"]:
    L.add(name, "source")
L.add("revenue_by_channel.sql", "query", ["orders", "order_lines"])
L.add("margin.py", "script", ["order_lines", "products", "parameters.yaml"])
L.add("summary_q4.csv", "table", ["revenue_by_channel.sql", "margin.py"])
L.add("message_owner.md", "output", ["summary_q4.csv"])
print("sources of the message:", L.sources("message_owner.md"))
print("if the tax rate changes:", L.downstream("parameters.yaml"))
print("if `orders` changes:", L.downstream("orders"))
```
<!--output-->
```text
sources of the message: ['order_lines', 'orders', 'parameters.yaml', 'products']
if the tax rate changes: ['margin.py', 'message_owner.md', 'summary_q4.csv']
if `orders` changes: ['message_owner.md', 'revenue_by_channel.sql', 'summary_q4.csv']
```

**Step 2: the items without effect.** Which items depend **neither** on the parameters **nor** on the orders? And is there a source on which nothing depends (and which is therefore useless)?

```python
touched = set(L.downstream("parameters.yaml")) | set(L.downstream("orders"))
print("items not affected:", sorted(set(L.nodes) - touched - {"parameters.yaml", "orders"}))
print("unused sources:", [n for n in L.nodes if not L.nodes[n]["depends"] and not L.downstream(n)])
```
<!--output-->
```text
items not affected: ['order_lines', 'products']
unused sources: []
```

**Reading the result.** No source is unused. The items reached neither by the tax rate nor by the orders are `order_lines` and `products`: they are other sources. If the tax rate changes, `margin.py`, the summary, and the message must be run again; if the orders change, `revenue_by_channel.sql`, the summary, and the message: `margin.py` is **not** affected, since it does not read the orders.

**Step 3: the drawing.**


![Lineage of the summary with its parameter file: in full color, everything that depends on the tax rate.](figures/ch04-c-lineage.png)

**Your turn.** Add a node `chart_q4.png` that depends on `summary_q4.csv`. What does the list "if `orders` changes" become?

### Application 4.7 — Fingerprints and manifest (sections 4.3.4 and 4.3.6)

**Goal.** Build a manifest, detect a modification, and understand what the fingerprint of a **table** says about the order of the rows.

**Step 1: the manifest of a delivery and its verification.**

```python
files = ["customers.csv", "products.csv", "orders.csv", "order_lines.csv"]
manif = {f: T.fingerprint_file(os.path.join(T.data_dir(), f))[:12] for f in files}
def verify(manif, folder):
    return {f: T.fingerprint_file(os.path.join(folder, f))[:12] == h for f, h in manif.items()}
print(verify(manif, T.data_dir()))
```
<!--output-->
```text
{'customers.csv': True, 'products.csv': True, 'orders.csv': True, 'order_lines.csv': True}
```

**Step 2: a discreet modification.** We copy the delivery, change **one** value in one file, and verify again.

```python
copy = os.path.join(TMP4C, "delivery"); os.makedirs(copy)
for f in files:
    shutil.copy(os.path.join(T.data_dir(), f), copy)
p = os.path.join(copy, "products.csv")
open(p, "w", encoding="utf-8").write(open(p, encoding="utf-8").read().replace("Cookware", "Cookwares", 1))
print(verify(manif, copy))
```
<!--output-->
```text
{'customers.csv': True, 'products.csv': False, 'orders.csv': True, 'order_lines.csv': True}
```

**Reading the result.** The modification of **a single word** in `products.csv` is detected (`False`); the three other files still match.

**Step 3: a table's fingerprint depends on the order of the rows.** Shuffling the rows does not change the **contents**, but it changes the fingerprint, unless we sort before calculating it.

```python
m = products.sample(frac=1, random_state=1)
print("same fingerprint after shuffling:", T.fingerprint_df(m) == T.fingerprint_df(products))
print("same fingerprint after sorting on the key:", T.fingerprint_df(m.sort_values("product_id")) == T.fingerprint_df(products.sort_values("product_id")))
```
<!--output-->
```text
same fingerprint after shuffling: False
same fingerprint after sorting on the key: True
```

**Reading the result.** The same contents, in another order, give **another** fingerprint; sorted on the key before the calculation, the same one. To compare **contents**, sort before calculating the fingerprint (the fingerprint of the file, for its part, depends on every byte, and therefore also on the order of the rows).

**Your turn.** In a manifest, should you calculate the fingerprint of the file or of the table once read? Give one argument for each choice.

### Application 4.8 — Replaying a number from the raw files (section 4.3.8)

**Goal.** Document a second number, replay it, cross-check it with an independent calculation, and find out whether the documentation **detects** a replaced file.

**Step 1: the documentation and the replay.** The target number: revenue with tax for the social media channel in the third quarter of 2024.

```python
doc = {"question": "Revenue with tax, Social channel, Q3 2024",
       "sources": {"orders": {"file": "orders.csv", "fingerprint": manif["orders.csv"]},
                   "order_lines": {"file": "order_lines.csv", "fingerprint": manif["order_lines.csv"]}},
       "filters": [("channel", "==", "Social"), ("order_date", ">=", "2024-07-01"), ("order_date", "<=", "2024-09-30")],
       "measure": "amount"}
res = T.replay(doc)
print(res)
```
<!--output-->
```text
{'fingerprints_ok': True, 'value': 30903.86, 'rows': 657}
```

**Step 2: an independent cross-check.** We redo the calculation **without** the `replay` function, with a join written by hand.

```python
x = lines.merge(orders[["order_id", "channel", "order_date"]], on="order_id")
y = x[(x["channel"] == "Social") & (x["order_date"].between("2024-07-01", "2024-09-30"))]
print("cross-check:", round(y["amount"].sum(), 2), "| rows:", len(y), "| identical:", round(y["amount"].sum(), 2) == res["value"])
```
<!--output-->
```text
cross-check: 30903.86 | rows: 657 | identical: True
```

**Reading the result.** The replay gives \$30,903.86 on 657 rows, and the independent calculation (a join written by hand) confirms it.

**Step 3: the replaced file.** We replay the documentation on the modified copy from application 4.7, in which `products.csv` is no longer the original. Does the documentation notice?

```python
res_copy = T.replay(doc, folder=copy)
print("on the copy whose products.csv has changed:", res_copy)
```
<!--output-->
```text
on the copy whose products.csv has changed: {'fingerprints_ok': True, 'value': 30903.86, 'rows': 657}
```

**Reading the result.** On the copy, the fingerprints are still "ok": the documentation describes only **two sources** (`orders` and `order_lines`), not `products`. Documentation protects only what it declares.

**Your turn.** What should be added to the documentation for it to see the change in `products.csv`? And what would `fingerprints_ok` have been if `orders.csv` had been modified in the copy?

## Exercises

### Exercise 4.1 ⭐ — What is missing? (section 4.1.1)

A colleague sends you a file with only these words: "`sales_final2.xlsx`: cleaned sales, figures in dollars, see my notebook." List **six** pieces of information that are missing for you to be able to redo their work and defend their numbers.

### Exercise 4.2 ⭐ — The supplier catalog's sheet (section 4.1.2)

Fill in the sheet of `supplier_catalog.csv` with `T.dataset_sheet`: source, extraction date (invented, but say so), scope, grain, key, limits. Check with code that the announced key is really unique, and report it in the limits if it is not.

### Exercise 4.3 ⭐⭐ — The conservation equation (section 4.1.3)

A cleaning log says: 5,000 rows read; step 1: 120 rows removed; step 2: 300 rows modified, none removed; step 3: 480 rows removed; step 4: 35 rows removed. The final report announces **4,380** rows. Does the conservation equation hold? If not, how large is the gap, and what does it mean?

### Exercise 4.4 ⭐⭐ — Naming your files (section 4.1.6)

Rename these five files following the convention `name_YYYY-MM-DD_vN.ext` (or with the period, year first, for a file that covers a quarter): `customers_final.csv` (extracted on March 5, 2025, first version), `customers_final2.csv` (same extraction, corrected), `Copy of sales (3).xlsx` (sales for Q1 2025, third version), `export 12-02.csv` (register export of December 2, 2025), `report_REAL.docx` (report for Q2 2025, second version). What do you gain by writing the date in ISO format?

### Exercise 4.5 ⭐ — Comments that say why (section 4.1.6)

Rewrite these three comments so that they explain **the reason** and not the action, inventing a plausible reason drawn from the shop's data: (a) `df = df[df["amount"] > 0]  # keep the positive amounts`; (b) `df["total"] = df["total"] / 100  # divide by 100`; (c) `df = df.drop_duplicates("email")  # remove the duplicates`.

### Exercise 4.6 ⭐⭐ — What the skeleton cannot say (section 4.2.2)

Produce the skeleton of `site_orders` (read as text). Note **three** things it teaches you, then **three** things it cannot teach you and that only a human can write.

### Exercise 4.7 ⭐⭐ — The dictionary of five columns (section 4.2.3)

Write the dictionary (label, technical type, logical type, unit, allowed values, required, coding of missing values, rule or source) of `order_ref`, `created_at`, `status`, `total`, and `currency` in `site_orders`. Show the change of units of `total` and the three spellings of the paid `status`.

### Exercise 4.8 ⭐⭐ — A test on the status (section 4.2.5)

Write the dictionary entry for `status` with its allowed values (`paid`, `cancelled`), run `check_dictionary` on the raw file, then normalize the case and run it again. How many rows are outside the domain before, and after?

### Exercise 4.9 ⭐ — A single definition of "canceled order" (section 4.2.6)

Write the glossary entry for "canceled order" (definition, calculation, counterexample, owner). How many `cancelled` rows does the website's raw file contain, and how many canceled orders are left once the export duplicates are removed?

### Exercise 4.10 ⭐⭐ — The lineage of a campaign (section 4.3.2)

An email campaign follows this chain: `matching.py` reads `crm.csv` and `website.csv`; it produces `unique_customers.csv`; `campaign.csv` is built from `unique_customers.csv` and `consents.csv`; `email_sent.log` results from `campaign.csv`. Write the lineage and answer: if `consents.csv` changes, what has to be run again? And where exactly does `email_sent.log` come from?

### Exercise 4.11 ⭐⭐⭐ — An audit log that cannot be erased (section 4.3.5)

Write five events in an audit log, then a function `append_only(old, new)` that checks that the old state of the file is a **prefix** of the new one. Show that it accepts an addition and refuses the modification of an old line.

### Exercise 4.12 ⭐⭐⭐ — Documentation that gets it wrong (section 4.3.8)

A colleague left you this documentation: "Revenue with tax, Website channel, Q4 2025 = \$211,433.79; filters: `channel == 'Website'`, `order_date >= '2025-10-01'`, `order_date <= '2025-12-30'`." Replay it. Do you find the announced number? Find the cause of the gap, correct the documentation, and measure the effect of the error.

## Solutions

### Solution 4.1

What is missing, at the very least: (1) the **source** (where the raw data come from, which system); (2) the **extraction date**; (3) the **scope** (which years, which channels, which rows excluded); (4) the **grain** (one row = an order, an order line, a customer?); (5) the **cleaning rules** with their row counts ("cleaned" does not say what was removed); (6) the **definition** of the numbers: with tax or before tax, after discounts or not, which periods. And also: the **version** of the file, the actual **unit** ("dollars" with no period of validity is suspicious), the **location of the notebook**, and how to run it again. The colleague's sentence is a claim, not documentation.

### Solution 4.2

```python
cat = T.load("supplier_catalog", dtype=str)
T.dataset_sheet(cat, **{"name": "supplier_catalog (v1)", "source": "catalog sent by the supplier", "extraction date": "2025-11-20 (assumed)",
                    "scope": "products offered by the supplier, not all of the shop's", "one row =": "one item of the supplier's catalog",
                    "key": "supplier_code", "known limits": "descriptions rewritten (case, accents, abbreviations), codes different from the shop's"})
print("supplier_code unique:", cat["supplier_code"].is_unique)
```
<!--output-->
```text
name                  : supplier_catalog (v1)
source                : catalog sent by the supplier
extraction date       : 2025-11-20 (assumed)
scope                 : products offered by the supplier, not all of the shop's
one row =             : one item of the supplier's catalog
key                   : supplier_code
known limits          : descriptions rewritten (case, accents, abbreviations), codes different from the shop's
rows                  : 118
columns               : 5
content fingerprint   : abeb778a5fb6
supplier_code unique: True
```

The key is indeed unique (`True`), but it is **not** the shop's: the note "codes different from the shop's" is the most useful limit, because it announces that a **matching** (section 2.5) will be needed before any join.

### Solution 4.3

Expected final rows: $5{,}000-120-480-35=4{,}365$ (step 2 removes nothing). The report announces 4,380: **15 rows too many**. So the conservation equation does **not** hold: either a step **created** rows that the log does not mention (for example a join that duplicated rows, or files stacked twice), or a step removed fewer rows than it declares. Do not look for the error in the result, look for it in the log, at the step where the "after" count does not equal "before" minus "removed".

### Solution 4.4

`customers_2025-03-05_v1.csv`; `customers_2025-03-05_v2.csv`; `sales_2025-Q1_v3.xlsx`; `register_export_2025-12-02_v1.csv`; `report_2025-Q2_v2.docx`. Writing **year-month-day** has a great advantage: the **alphabetical order** of the names is the **chronological order**, and there is no ambiguity about `12-02` (December 2, or February 12 for a reader who puts the day first?).

### Solution 4.5

(a) `# negative amounts are credit notes (returns), handled separately in the returns analysis`; (b) `# the website has exported totals in cents since 2025-09-15`; (c) `# the same person may have been entered several times: we keep the oldest entry (smallest crm_id)`. Note for (c): `drop_duplicates` keeps the **first** row it meets, so the table has to be sorted by `crm_id` beforehand, and rows without an email set aside, otherwise they would all be merged into one. Each comment answers the question a reviewer would ask: **why**?

### Solution 4.6

```python
sk6 = T.skeleton(T.load("site_orders", dtype=str))
print(sk6[["column", "type", "missing_pct", "distinct", "example"]].to_string(index=False))
```
<!--output-->
```text
        column type  missing_pct  distinct                   example
     order_ref  str          0.0      6138                WEB-023473
    created_at  str          0.0      6002       2025-01-01 09:27:00
        status  str          0.0         4                      PAID
customer_email  str          0.0      3373 mivino.ravsen@example.org
 customer_name  str          0.0      2844             Mivino Ravsen
         total  str          0.0      3153                   34,92 $
      currency  str          0.0         3                       USD
    promo_code  str         84.2         3                   LOYALTY
 shipping_mode  str          0.0         3              Store pickup
```

The skeleton **teaches** you that: (1) every column is text, including `total` and `created_at` (so nothing is typed); (2) `promo_code` is empty for about 84% of the rows (having no code is a normal case, not an error); (3) `order_ref` has **fewer distinct values than there are rows**, 6,138 against 6,259 (export duplicates). It **cannot** tell you: (1) that `total` is in dollars before September 15 and in **cents** after; (2) that `paid`, `PAID`, and `Paid` are the **same** status; (3) that `test@example.com` marks test orders to be set aside. The values may raise a suspicion, but none of these three meanings is written in them: they come from the source or from an investigation.

### Solution 4.7

| Column | Label | Technical → logical type | Unit | Allowed values | Req. | Missing | Rule or source |
|----------------|--------------|----------------|----------------|----------------------|------|--------|----------------------|
| `order_ref` | Order reference | `str` → identifier | | `WEB-` + 6 digits (or `WEB-T` + 4 digits for a test) | yes | never empty | the website's platform; **not unique** (export duplicates) |
| `created_at` | Date and time of creation | `str` → date-time | | ISO; **no time zone** before September 15, in **UTC** (`Z`) after | yes | never empty | platform |
| `status` | Order status | `str` → category | | `paid`, `cancelled` once in lowercase; paid is written `paid`, `PAID`, or `Paid` | yes | never empty | platform |
| `total` | Order total with tax, after discounts | `str` → amount | \$ up to 2025-09-14, **cents** from 09-15 on | positive | yes | never empty | sum of the lines; **text** with `$`, comma or point |
| `currency` | Currency | `str` → category | | `USD`; written `USD`, `usd`, or `$` | yes | never empty | platform |

The dictionary writes down **the traps** the skeleton does not see: the unit that changes on a date, the case of the status, the format of the total.

### Solution 4.8

```python
dsite = pd.DataFrame([{"column": "status", "type": "str", "allowed_values": "paid|cancelled", "required": "yes"}])
so_c = T.load("site_orders", dtype=str)[["status"]]
print("before:", T.check_dictionary(so_c, dsite))
so_c["status"] = so_c["status"].str.lower()
print("after:", T.check_dictionary(so_c, dsite) or "no anomaly")
```
<!--output-->
```text
before: ['status: 2444 value(s) outside the domain (paid|cancelled)']
after: no anomaly
```

Before normalization, the test reports **2,444** rows (those written `PAID` or `Paid`) as **outside the domain**; after `str.lower()`, no anomaly is left. This is the proof that **normalizing** the case is a cleaning step **required by the dictionary**.

### Solution 4.9

Glossary entry: **canceled order**. *Definition*: order whose status is `cancelled` once in lowercase; *calculation*: `lower(status) = 'cancelled'`; *treatment*: excluded from revenue and from the number of orders; *counterexample*: an order **returned** after delivery is not canceled; *owner*: the shop's owner.

```python
so9 = T.load("site_orders", dtype=str)
print("cancelled rows in the raw file:", int((so9["status"].str.lower() == "cancelled").sum()))
print("distinct canceled orders:", int(so9.loc[so9["status"].str.lower() == "cancelled", "order_ref"].nunique()))
```
<!--output-->
```text
cancelled rows in the raw file: 186
distinct canceled orders: 181
```

The raw file has **186** `cancelled` **rows** but only **181 distinct canceled orders**: five rows are **export duplicates** of canceled orders. Counting rows instead of distinct orders is exactly the grain error the definition must prevent.

### Solution 4.10

```python
L10 = T.Lineage()
for name in ["crm.csv", "website.csv", "consents.csv"]:
    L10.add(name, "source")
L10.add("matching.py", "script", ["crm.csv", "website.csv"])
L10.add("unique_customers.csv", "table", ["matching.py"])
L10.add("campaign.csv", "table", ["unique_customers.csv", "consents.csv"])
L10.add("email_sent.log", "output", ["campaign.csv"])
print("if consents.csv changes:", L10.downstream("consents.csv"))
print("sources of email_sent.log:", L10.sources("email_sent.log"))
```
<!--output-->
```text
if consents.csv changes: ['campaign.csv', 'email_sent.log']
sources of email_sent.log: ['consents.csv', 'crm.csv', 'website.csv']
```

If `consents.csv` changes, **`campaign.csv`** must be rebuilt, then the mailing that produces **`email_sent.log`**; `matching.py` and `unique_customers.csv` are not affected. The mailing log has **three sources**: `crm.csv`, `website.csv`, and `consents.csv`. A lineage of this kind makes a legal risk visible: the consent file feeds the mailing list directly.

### Solution 4.11

```python
a1 = os.path.join(TMP4C, "audit_yesterday.jsonl"); a2 = os.path.join(TMP4C, "audit_today.jsonl")
events = [("2026-01-05 09:00", "analyst", "receipt", "crm_v1.csv", "aaa"), ("2026-01-05 09:30", "analyst", "cleaning", "crm_clean.csv", "bbb"),
          ("2026-01-05 10:00", "owner", "approval", "crm_clean.csv", "bbb"), ("2026-01-06 08:00", "analyst", "receipt", "website_v1.csv", "ccc"),
          ("2026-01-06 08:20", "analyst", "cleaning", "website_clean.csv", "ddd")]
for e in events[:3]:
    T.record(a1, *e)
shutil.copy(a1, a2)
for e in events[3:]:
    T.record(a2, *e)

def append_only(old, new):
    a, n = open(old, encoding="utf-8").read(), open(new, encoding="utf-8").read()
    return n.startswith(a)

print("addition accepted:", append_only(a1, a2))
open(a2, "w", encoding="utf-8").write(open(a2, encoding="utf-8").read().replace("approval", "review", 1))
print("after an old line is touched up:", append_only(a1, a2))
```
<!--output-->
```text
addition accepted: True
after an old line is touched up: False
```

An audit log **is only valid if it is never touched up**: the check "the old contents are a prefix of the new ones" accepts an addition and refuses the slightest modification of a past line (here, "approval" changed to "review"). For a stronger guarantee, the fingerprints can also be **chained** (each line contains the fingerprint of the previous one), so that nobody can touch up the past without breaking the chain, or having to recalculate everything that follows.

### Solution 4.12

```python
doc12 = {"sources": {"orders": {"file": "orders.csv", "fingerprint": T.fingerprint_file(os.path.join(T.data_dir(), "orders.csv"))[:12]},
                     "order_lines": {"file": "order_lines.csv", "fingerprint": T.fingerprint_file(os.path.join(T.data_dir(), "order_lines.csv"))[:12]}},
         "filters": [("channel", "==", "Website"), ("order_date", ">=", "2025-10-01"), ("order_date", "<=", "2025-12-30")], "measure": "amount"}
wrong = T.replay(doc12)
doc12["filters"][2] = ("order_date", "<=", "2025-12-31")
right = T.replay(doc12)
print("with <= 2025-12-30:", wrong["value"], "| with <= 2025-12-31:", right["value"], "| gap:", round(right["value"] - wrong["value"], 2))
```
<!--output-->
```text
with <= 2025-12-30: 210063.78 | with <= 2025-12-31: 211433.79 | gap: 1370.01
```

The announced number (\$211,433.79) is **not** found: the upper bound of the filter is **December 30** instead of **31**, so that the last day of the quarter is forgotten. The corrected documentation (`<= '2025-12-31'`) gives back \$211,433.79. The effect of the error is the gap displayed, \$1,370.01: the revenue **of a single day** (December 31), which nobody would have seen without replaying. That is the point of **executable** documentation: a writing error becomes a detectable error.

## Hints for the "Your turn" questions of the applications

- **4.1.** The sheet gains `version: v1` and `owner: website team (to be confirmed)`. Ask the person who made the export, in writing: "on what date and at what time was the export run, and with what period filter?"
- **4.2.** Without the conversion, cleaned revenue would be **\$23,891,020.95** instead of \$600,164.13, or nearly **forty times** too much: the 2,367 orders from September 15 on would weigh a hundred times their value.
- **4.3.** In `customers`, five columns are marked as sensitive: the identifier (indirect), the birth year, the city, and the consent (personal), and the validity of the email (indirect). The acquisition channel, the loyalty card, and the signup date are not, but **combined** with the city and the birth year they can help find a person: this is the subject of chapter 5.
- **4.4.** An empty consent is first of all a defect **of data entry** (or a consent that was never collected): the dictionary is right to say "required". You can decide to treat it as "no" out of caution, **to be written** in the dictionary (`empty = not filled in, treated as a refusal`) and in the change log, with the date and the reason.
- **4.5.** "Canceled order": status `cancelled` once in lowercase, excluded from revenue; counterexample: a returned order. "Quarter": calendar quarter, from the first day of January, April, July, or October to the last day of the third month, bounds **included**; counterexample: an extraction stopped on the 15th of the last month.
- **4.6.** With `chart_q4.png` depending on `summary_q4.csv`, the list "if `orders` changes" gains the chart. It becomes: `chart_q4.png`, `message_owner.md`, `revenue_by_channel.sql`, `summary_q4.csv`.
- **4.7.** The fingerprint of the **file** proves that the bytes are the same (fast, independent of how the file is read, but sensitive to a mere change of line endings). The fingerprint of the **table once read** ignores these format details, provided you sort and set the types, but it assumes that the reading itself is reproducible.
- **4.8.** `replay` checks only the sources declared in `sources`. For the modification of `products.csv` to be seen, `products.csv` (and its fingerprint) would have to be declared in the documentation, which makes sense as soon as the calculation uses it (a margin, a category). If `orders.csv` had been modified, `fingerprints_ok` would have been `False`, since that file is declared.



---

# Chapter 5: ➕ Data Privacy and Anonymization — exercises and applications

> 🧭 **How to use this chapter.** It extends chapter 5 of the book (supplementary). It has **seven guided applications** (small studies on the shop's files, to redo step by step), then **twelve exercises** ⭐/⭐⭐/⭐⭐⭐ with their solutions. It is **self-contained**: the setup cell below reloads the data and the helper functions (`build/tools_ch05.py`). Reminder: the data are **simulated**, people's names are **invented**, and nothing here replaces legal advice.

```python
import sys, os, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import tools_ch05 as P

T = P.load()
cus, pro, crm, tcrm, ident, orders, lines = (T[k] for k in ["customers", "profile", "crm", "tcrm", "ident", "orders", "lines"])
x = P.table_to_share(T)                # customers + profile, without names or emails
QI = ["city", "birth_year", "acquisition_channel", "loyalty_card"]
print(len(crm), "CRM rows |", len(x), "customers |", len(orders), "orders")
```
<!--output-->
```text
7140 CRM rows | 6000 customers | 36395 orders
```

## Applications

### Application 5.1 — Classifying the columns and normalizing consent (section 5.1 of the book)

**Goal.** Classify each column of the CRM, then read the consent field as a cautious campaign would.

**Step 1: a classification to write.** Make your own classification (family and treatment), compare it with the following dictionary, then count the columns in each family.

```python
classification = {"crm_id": ("internal identifier", "pseudonym"), "first_name": ("direct", "remove"), "last_name": ("direct", "remove"),
                  "email": ("direct", "remove or key"), "phone": ("direct", "remove or key"), "city": ("quasi", "generalize"),
                  "postal_code": ("quasi", "first digits"), "birth_date": ("quasi", "band"), "signup_date": ("quasi", "year"),
                  "marketing_consent": ("administrative", "normalize"), "entry_source": ("technical", "keep")}
fam = pd.Series({c: f for c, (f, _) in classification.items()})
print(fam.value_counts().to_string())
print("CRM columns not classified:", sorted(set(crm.columns) - set(classification)))
```
<!--output-->
```text
direct                 4
quasi                  4
internal identifier    1
administrative         1
technical              1
CRM columns not classified: []
```

**Your turn.** Does your classification leave out any column of `crm_customers.csv`? Which column is useful to the analyst while carrying almost no risk?

**Step 2: read the consent.** We normalize into three states: agreement (`yes`, `Yes`, `YES`, `Y`, `1`, `TRUE`), explicit refusal (`no`), and **lack of information** (empty).

```python
def consent(v):
    if pd.isna(v):
        return "absent"
    return "agreed" if v in P.YES else "refused"

real = crm[crm["first_name"] != "Test"].copy()                    # the 140 test rows are set aside
real["consent"] = real["marketing_consent"].map(consent)
print(real["consent"].value_counts().to_string())
print(real.groupby("entry_source")["consent"].value_counts(normalize=True).unstack().round(3).to_string())
```
<!--output-->
```text
consent
agreed    4839
absent    2161
consent       absent  agreed
entry_source                
checkout       0.310   0.690
import         0.317   0.683
website        0.305   0.695
```

**Your turn.** Which entry source has the most absent consents? What do you think explains the difference (online form, checkout, import), and what would you suggest to the owner?

### Application 5.2 — Dictionary attack and keyed hashing (section 5.2 of the book)

**Goal.** Redo the attack of 5.2.2, then improve it, then defeat it.

**Step 1: addresses without a number.** We hash the emails and try the simple dictionary.

```python
hashes = ident["email"].map(P.sha256)
dico = P.directory(ident)
r1 = hashes.isin(dico.keys())
print("recovered by the simple dictionary:", int(r1.sum()), f"({r1.mean() * 100:.1f}%)")
```
<!--output-->
```text
recovered by the simple dictionary: 5142 (85.7%)
```

**Step 2: a richer dictionary.** Some addresses carry a number from 1 to 99 after the last name (`first.last63@…`). We add these variants.

```python
rich = dict(dico)
for f, l in zip(ident["first_name"], ident["last_name"]):
    for dom in P.DOMAINS:
        for k in range(1, 100):
            e = f"{P.strip_accents(f).lower()}.{P.strip_accents(l).lower()}{k}@{dom}"
            rich[P.sha256(e)] = e
r2 = hashes.isin(rich.keys())
print("candidates:", len(rich), "| recovered:", int(r2.sum()), f"({r2.mean() * 100:.1f}%)")
```
<!--output-->
```text
candidates: 1798500 | recovered: 6000 (100.0%)
```

**Step 3: the key.** Now hash with `P.hmac256(email, key)` and redo the attack with the rich dictionary.

```python
key = b"workbook-demonstration-key"
keyed = ident["email"].map(lambda e: P.hmac256(e, key))
print("recovered after keyed hashing:", int(keyed.isin(rich.keys()).sum()))
```
<!--output-->
```text
recovered after keyed hashing: 0
```

**Your turn.** How many hashes did the attacker compute for the rich dictionary? What would happen if they knew the key?

### Application 5.3 — The cost of noise and synthesis (section 5.2.4 of the book)

**Goal.** Measure what protections of income cost: noise, then synthesis.

**Step 1: the noise.** Add Gaussian noise with a standard deviation of \$2,000, \$5,000, then \$10,000 to the income, and follow the correlation with age and the standard deviation.

```python
rng = np.random.default_rng(1)
corr = lambda a, b: round(float(np.corrcoef(a, b)[0, 1]), 3)
rows = [("raw", corr(x["age"], x["annual_income"]), round(x["annual_income"].std()))]
for s in (2000, 5000, 10000):
    b = x["annual_income"] + rng.normal(0, s, len(x))
    rows.append((f"noise {s}", corr(x["age"], b), round(b.std())))
print(pd.DataFrame(rows, columns=["version", "age-income correlation", "standard deviation"]).to_string(index=False))
```
<!--output-->
```text
    version  age-income correlation  standard deviation
        raw                   0.360               11212
 noise 2000                   0.355               11382
 noise 5000                   0.336               12208
noise 10000                   0.250               15049
```

**Step 2: a synthesis that keeps the correlation.** We fit a normal distribution in two variables (means and covariance of age and income) and draw new rows.

```python
mu = x[["age", "annual_income"]].mean().values
cov = np.cov(x[["age", "annual_income"]].values.T)
fake = pd.DataFrame(np.random.default_rng(2).multivariate_normal(mu, cov, len(x)), columns=["age", "annual_income"])
print("synthetic correlation:", corr(fake["age"], fake["annual_income"]), "| negative synthetic incomes:", int((fake["annual_income"] < 0).sum()))
```
<!--output-->
```text
synthetic correlation: 0.362 | negative synthetic incomes: 41
```

**Your turn.** Does the synthetic dataset reproduce the correlation? Does it reproduce the **shape** of the income distribution (skewness)? Compare the skewness (`skew()`) of the real income and of the synthetic income.

### Application 5.4 — Uniqueness and k-anonymity on your own combinations (sections 5.3.1 to 5.3.3 of the book)

**Goal.** Explore which combinations of columns single out the most customers, then choose a generalization recipe.

**Step 1: all the pairs.** Among the four quasi-identifiers, which pair singles out the most customers?

```python
from itertools import combinations
res = []
for c in combinations(QI, 2):
    s = P.k_stats(x, list(c))
    res.append((" + ".join(c), s["unique"], s["below_k"]))
print(pd.DataFrame(res, columns=["pair", "unique customers", "customers in a group < 5"]).sort_values("unique customers", ascending=False).to_string(index=False))
```
<!--output-->
```text
                              pair  unique customers  customers in a group < 5
                 city + birth_year               203                      1293
  birth_year + acquisition_channel                13                        74
         birth_year + loyalty_card                 4                        31
        city + acquisition_channel                 0                         0
               city + loyalty_card                 0                         0
acquisition_channel + loyalty_card                 0                         0
```

**Step 2: width of the band and size of the regions.** We generalize the birth year into bands of 5, 10, or 20 years, and the cities into regions of 2, 5, or 10 cities. Which recipe keeps all four columns with the fewest rows to suppress for k = 5?

```python
def recipe(width, cities_per_region):
    g = x.copy()
    g["band"] = (g["birth_year"] // width) * width
    g["region"] = (g["city"].str[-1].map(ord) - 65) // cities_per_region
    s = P.k_stats(g, ["region", "band", "acquisition_channel", "loyalty_card"])
    return s["groups"], s["below_k"], round(s["below_k"] / len(g) * 100, 1)
tab = pd.DataFrame({(w, c): recipe(w, c) for w in (5, 10, 20) for c in (2, 5, 10)}, index=["groups", "rows < 5", "% to suppress"]).T
tab.index.names = ["band (years)", "cities per region"]
print(tab.astype({"groups": int, "rows < 5": int}).to_string())
```
<!--output-->
```text
                                groups  rows < 5  % to suppress
band (years) cities per region                                 
5            2                     663       683           11.4
             5                     301       177            2.9
             10                    163        64            1.1
10           2                     366       272            4.5
             5                     160        76            1.3
             10                     84        25            0.4
20           2                     228       120            2.0
             5                      95        25            0.4
             10                     48         8            0.1
```

**Your turn.** Which recipe requires the fewest suppressions? Which one loses the most resolution? Which would you choose if the service provider is mainly interested in the effect of age?

### Application 5.5 — Linkage by date and amount (section 5.3.5 of the book)

**Goal.** Repeat the attack of 5.3.5 on the **Shop** channel and test some remedies.

**Step 1: the uniqueness of receipts.** We take the physical shop's 2025 orders, with their amounts.

```python
sh = orders[(orders["channel"] == "Shop") & (orders["order_date"] >= "2025-01-01")].copy()
sh["total"] = sh["order_id"].map(lines.groupby("order_id")["amount"].sum().round(2))
uniq = lambda cols: round((sh.groupby(cols)["total"].transform("size") == 1).mean() * 100, 1)
print("orders:", len(sh), "| unique (date, exact amount):", uniq(["order_date", "total"]), "% | (amount alone):", uniq(["total"]), "%")
```
<!--output-->
```text
orders: 5442 | unique (date, exact amount): 96.6 % | (amount alone): 17.9 %
```

**Step 2: the remedies.** Remove the exact date (keep the week), round the amount to \$10, or do both.

```python
sh["week"] = pd.to_datetime(sh["order_date"]).dt.strftime("%G-W%V")
sh["total_10"] = (sh["total"] / 10).round() * 10
for name, cols in {"date + exact amount": ["order_date", "total"], "week + exact amount": ["week", "total"],
                   "date + amount to $10": ["order_date", "total_10"], "week + amount to $10": ["week", "total_10"]}.items():
    print(f"{name:28s} unique: {uniq(cols)}%")
```
<!--output-->
```text
date + exact amount          unique: 96.6%
week + exact amount          unique: 82.5%
date + amount to $10         unique: 50.4%
week + amount to $10         unique: 7.8%
```

**Your turn.** Which remedy lowers uniqueness the most: removing the date, or rounding the amount? At what level of uniqueness would you agree to send the file, and what would you do with the orders that are still unique?

### Application 5.6 — l-diversity and Laplace noise (sections 5.3.6 and 5.3.7 of the book)

**Goal.** Measure how homogeneous the groups of a 5-anonymous file are, then publish noisy counts.

**Step 1: the homogeneous groups.** We take the 5-anonymous table (region, band, channel, card) and the attribute "very dissatisfied" (satisfaction ≤ 2.5).

```python
g = P.generalize(x)
k5 = g[P.group_sizes(g, P.QI_OUT) >= 5].copy()
k5["very_dissatisfied"] = (k5["avg_satisfaction"] <= 2.5).astype(int)
grp = k5.groupby(P.QI_OUT).agg(n=("very_dissatisfied", "size"), share=("very_dissatisfied", "mean"))
print("share of very dissatisfied:", round(k5["very_dissatisfied"].mean() * 100, 1), "% | groups:", len(grp), "| groups with none:", int((grp["share"] == 0).sum()))
print(grp.sort_values("share").tail(3).round(3).to_string())
```
<!--output-->
```text
share of very dissatisfied: 4.1 % | groups: 136 | groups with none: 52
                                                     n  share
region   band      acquisition_channel loyalty_card          
Region 4 1985-1994 Social              1             6  0.167
         2005-2014 Shop                0             6  0.167
Region 1 1945-1954 Social              1             7  0.286
```

**Step 2: noisy counts.** For each region and band, we publish the number of very dissatisfied customers, with Laplace noise of scale 1/ε (ε = 1), rounded, then set to 0 if it is negative.

```python
true = k5.groupby(["region", "band"])["very_dissatisfied"].sum()
rng = np.random.default_rng(3)
pub = pd.Series([max(0, round(float(P.laplace_noise(v, 1.0, rng)[0]))) for v in true.values], index=true.index)
err = (pub - true).abs()
print("cells:", len(true), "| mean absolute error:", round(err.mean(), 2), "| cells with a true count of zero:", int((true == 0).sum()), "| of which published > 0:", int(((true == 0) & (pub > 0)).sum()))
```
<!--output-->
```text
cells: 28 | mean absolute error: 0.71 | cells with a true count of zero: 5 | of which published > 0: 1
```

**Your turn.** How many cells have a true count of zero, and how many times do we publish a positive count for them? What do you think of the usefulness of these counts for small cells?

### Application 5.7 — The outgoing file, small counts, and the check (section 5.4 of the book)

**Goal.** Build the outgoing file, apply the small-count rule to a table, and run the automatic checklist.

**Step 1: the outgoing file for three values of k.**

```python
key = b"service-provider-project-key"
for k in (3, 5, 10):
    f, removed = P.prepare_outgoing(x, key, k=k)
    c = P.check_before_sending(f, P.QI_OUT, k=k)
    print(f"k = {k:2d}: {len(f)} rows sent, {removed} removed, k obtained {c['k_min']}, ready: {c['ok']}")
```
<!--output-->
```text
k =  3: 5960 rows sent, 40 removed, k obtained 3, ready: True
k =  5: 5921 rows sent, 79 removed, k obtained 5, ready: True
k = 10: 5738 rows sent, 262 removed, k obtained 10, ready: True
```

**Step 2: a summary table without small counts.** We cross the ten-year band and the channel for the number of customers with a card, and mask the cells below 10.

```python
t = pd.crosstab(g["band"], g["acquisition_channel"], values=g["loyalty_card"], aggfunc="sum").fillna(0).astype(int)
print(t.where(t >= 10, "<10").to_string())
```
<!--output-->
```text
acquisition_channel Shop Social Website
band                                   
1935-1944            <10    <10     <10
1945-1954             25    <10      18
1955-1964             93     14      77
1965-1974            178     43     158
1975-1984            286     70     232
1985-1994            235     55     199
1995-2004            148     33     101
2005-2014             64     17      43
```

**Your turn.** How many cells are masked with the threshold of 10? Can a masked cell be recovered if the row totals are published too?

## Exercises

### Exercise 5.1 ⭐ — Four columns to classify (section 5.1.2 of the book)

Classify as a direct identifier, a quasi-identifier, or sensitive data (and say why): (a) a customer's email address; (b) the city; (c) a purchased item that is a prayer book; (d) a customer's loyalty card number.

### Exercise 5.2 ⭐ — A contradictory consent (section 5.1.4 of the book)

A customer has three rows in the CRM: `yes`, an empty value, and `no`. Which reading rule do you use for a campaign? And for a statistic on the share of customers who agree? Justify your answer.

### Exercise 5.3 ⭐⭐ — How many rows do we miss? (section 5.1.5 of the book)

Among the CRM rows that belong to a duplicated customer, what share do we find with a search on the **exact email**, on the **normalized** email, then on the combination of **normalized last name and first name** (lowercase, accents stripped, spaces removed)? Use `truth_crm.csv` to judge.

### Exercise 5.4 ⭐ — The dictionary of a phone number (section 5.2.2 of the book)

A phone number has 10 digits. How many numbers must be tried, at worst, to recover a hashed number? If a million numbers are tested per second, how long does that take? Then measure, on your machine, the speed of SHA-256 over 200,000 numbers.

### Exercise 5.5 ⭐⭐ — One salt per row (section 5.2.3 of the book)

We pseudonymize the emails of the CRM and of the website with a hash in which **each row receives a different random salt** (a salt is a piece of text added before hashing, here stored in the file). Can the CRM and the website still be linked by these fingerprints? Check by calculation and explain the difference from keyed hashing.

### Exercise 5.6 ⭐⭐ — Resampling rows is not anonymizing (section 5.2.4 of the book)

Make a "synthetic" dataset by drawing **whole rows** with replacement from the table `x`. Compare the age-income correlation with the original, then the share of rows that are **exact copies** of real rows. What do you conclude about the protection?

### Exercise 5.7 ⭐ — k-anonymity by hand (section 5.3.2 of the book)

Here are ten customers (region, band, card): (R1, 1980-89, yes), (R1, 1980-89, yes), (R1, 1980-89, no), (R1, 1990-99, yes), (R2, 1980-89, yes), (R2, 1980-89, yes), (R2, 1980-89, yes), (R2, 1990-99, no), (R2, 1990-99, no), (R2, 1990-99, no). What is k? How many customers are unique? What does k become if the card is removed? Check with pandas.

### Exercise 5.8 ⭐⭐ — Choosing the width of the band (section 5.3.3 of the book)

For bands of 5, 10, 15, and 20 years (regions of 5 cities, channel and card kept), compute the share of rows to suppress for k = 5, then the age-income correlation obtained with the middle of the band. Which width do you choose, and why?

### Exercise 5.9 ⭐⭐⭐ — Making an order file harder to attack (section 5.3.5 of the book)

We want to publish the website's 2025 orders (pseudonym, date, amount, delivery mode). Look for a combination of transformations (date → month, amount → rounded, delivery mode removed, and so on) such that **fewer than 5%** of the orders are unique on (date or month, amount or rounded amount, delivery mode). What is the price of this protection for an analysis of the average order value by month?

### Exercise 5.10 ⭐⭐ — Measuring diversity (section 5.3.6 of the book)

In the 5-anonymous table (region, band, channel, card), compute for each group the **number of distinct values** of `avg_satisfaction` rounded to the nearest integer (from 1 to 5). How many groups have fewer than 3 distinct values? How would you repair these groups?

### Exercise 5.11 ⭐⭐ — Masking without giving away (section 5.4.2 of the book)

Here is a table of 3 rows × 3 columns, with its totals published: rows (A: 12, 9, 3), (B: 4, 15, 11), (C: 20, 8, 2). Row totals: 24, 30, 30; column totals: 36, 32, 16. With a threshold of 5, which cells are masked? Show that they can be recovered, then propose a minimal complementary suppression that prevents this reconstruction.

### Exercise 5.12 ⭐⭐⭐ — The transfer note (section 5.4.5 of the book)

Write the transfer note for the outgoing file of application 5.7 (k = 5): purpose, columns sent and columns removed, transformations, value of k and number of rows removed, result of the automatic check, recipient, channel, storage period, key (where it is, who has access to it). Produce the note's numbers with code.

## Solutions

### Solution 5.1

(a) An email address is a **direct identifier**: it points to a person on its own. (b) The city is a **quasi-identifier**: it identifies people only when combined with other columns. (c) A prayer book is a **purchase that may reveal sensitive data** (a religious belief): the shop does not collect religion, but the purchase history makes it possible to **infer** it, and the stronger protection may apply. (d) The loyalty card number is a **direct identifier** as soon as it leaves the organization: it is linked to the person in the shop's system.

### Solution 5.2

For a **campaign**, apply the **cautious** rule: one `no` is enough to exclude the customer, and an empty cell is not an agreement; this customer is therefore **not contacted**. For a **statistic** ("what share of customers agree?"), do not force the value to yes or no, because that would distort the rate: create a category **"contradictory rows"**, count it separately, and report the rule you chose. The reading rule for **action** (cautious) and the reading rule for **measurement** (transparent) are not the same, and that is normal.

### Solution 5.3

```python
d = crm.merge(tcrm, on="crm_id").query("customer_id > 0")
d = d[d.groupby("customer_id")["crm_id"].transform("size") > 1].copy()
truth = ident.set_index("customer_id")
d["true_email"], d["true_last"], d["true_first"] = (d["customer_id"].map(truth[c]) for c in ["email", "last_name", "first_name"])
clean = lambda s: s.fillna("").map(P.strip_accents).str.lower().str.replace(r"\s+", "", regex=True)
exact = d["email"] == d["true_email"]
norm = d["email"].fillna("").str.strip().str.lower() == d["true_email"].str.lower()
fullname = (clean(d["last_name"]) + clean(d["first_name"])) == (clean(d["true_last"]) + clean(d["true_first"]))
print(len(d), "rows | exact email:", int(exact.sum()), "| normalized email:", int(norm.sum()), "| normalized last + first name:", int(fullname.sum()), "| either one:", int((norm | fullname).sum()))
```
<!--output-->
```text
1950 rows | exact email: 1362 | normalized email: 1624 | normalized last + first name: 1477 | either one: 1804
```

The exact search on the email finds only about seven rows in ten; normalizing the email finds more; the normalized last and first names find others, but **not all of them**: rows with the first name cut to an initial (`P.`), with first and last names swapped, or with a typo resist. Of 1,950 rows, 1,362 are found by the exact email (69.8%), 1,624 by the normalized email (83.3%), 1,477 by the normalized last and first names, and 1,804 by either one (92.5%): **146** remain (7.5%). Finding the rest takes the fuzzy matching of section 2.5. **Erasure is a record linkage operation.**

### Solution 5.4

At worst, $10^{10}$ numbers must be tried. At a million tries per second, this takes $10^{4}$ seconds, or about **2 hours 47 minutes**: a motivated attacker does it without difficulty, and much faster with suitable hardware. A phone number **is not** a secret that a bare hash protects. Let us measure the machine's speed on 200,000 numbers (we display a boolean: the duration depends on the machine).

```python
import time
nums = [f"0{i:09d}" for i in range(200_000)]
t0 = time.perf_counter(); hashes = [P.sha256(n) for n in nums]; dt = time.perf_counter() - t0
speed = len(nums) / dt
print("more than 100,000 hashes per second:", speed > 100_000, "| estimated time for 10^10 numbers above one hour:", 1e10 / speed > 3600)
```
<!--output-->
```text
more than 100,000 hashes per second: True | estimated time for 10^10 numbers above one hour: True
```

### Solution 5.5

```python
import hashlib
site = pd.read_csv(os.path.join(P.D, "site_orders.csv"))
nm = lambda s: s.dropna().str.strip().str.lower()
salted = lambda source, i, e: hashlib.sha256(f"{source}-salt{i}-{e}".encode()).hexdigest()           # one salt per row (simplified: a real salt is random)
crm_salt = {salted("crm", i, e) for i, e in enumerate(nm(crm["email"]))}
site_salt = {salted("site", i, e) for i, e in enumerate(nm(site["customer_email"]))}
single_key = lambda s: {P.hmac256(e, b"key") for e in nm(s)}
print("shared fingerprints with one salt per row:", len(crm_salt & site_salt), "| with a single key:", len(single_key(crm["email"]) & single_key(site["customer_email"])))
```
<!--output-->
```text
shared fingerprints with one salt per row: 0 | with a single key: 2845
```

With a **different salt for each row**, two rows that carry the same address receive different fingerprints: no linkage is possible any more. This is sometimes **intended** (to stop a service provider's files from being linked), but it destroys the usefulness of the link. Nor does it replace the key: since the salt is in the file, an attacker can redo the dictionary attack row by row; it takes longer, but it is not impossible. Hashing with a **single key** keeps the link (same address, same fingerprint) while preventing the dictionary attack by anyone who does not have the key.

### Solution 5.6

```python
boot = x.sample(len(x), replace=True, random_state=5).reset_index(drop=True)
reals = set(zip(x["age"], x["annual_income"], x["city"], x["acquisition_channel"]))
copies = pd.Series(list(zip(boot["age"], boot["annual_income"], boot["city"], boot["acquisition_channel"]))).isin(reals).mean()
print("age-income correlation:", round(float(np.corrcoef(boot["age"], boot["annual_income"])[0, 1]), 3), "| rows identical to a real row:", f"{copies * 100:.0f}%", "| real customers absent from the dataset:", int((~x["customer_id"].isin(boot["customer_id"])).sum()))
```
<!--output-->
```text
age-income correlation: 0.358 | rows identical to a real row: 100% | real customers absent from the dataset: 2193
```

Resampling **preserves** the correlation, but **all** the rows drawn are copies of real rows (with repetitions, and **2,193 real customers out of 6,000** absent from the dataset, or more than one in three). This "synthetic" dataset brings **no protection**: the individuals are found in it exactly as they are. Synthesis protects only if it makes **new** rows (with a model) and if you then test that it does not reproduce individuals.

### Solution 5.7

```python
d = pd.DataFrame({"region": ["R1"] * 4 + ["R2"] * 6, "band": ["80", "80", "80", "90", "80", "80", "80", "90", "90", "90"],
                  "card": ["yes", "yes", "no", "yes", "yes", "yes", "yes", "no", "no", "no"]})
g1 = d.groupby(["region", "band", "card"]).size()
print(g1.to_dict(), "| k =", g1.min(), "| unique customers:", int((g1 == 1).sum()))
print("without the card: k =", d.groupby(["region", "band"]).size().min())
```
<!--output-->
```text
{('R1', '80', 'no'): 1, ('R1', '80', 'yes'): 2, ('R1', '90', 'yes'): 1, ('R2', '80', 'yes'): 3, ('R2', '90', 'no'): 3} | k = 1 | unique customers: 2
without the card: k = 1
```

The groups are (R1, 80, yes): 2; (R1, 80, no): 1; (R1, 90, yes): 1; (R2, 80, yes): 3; (R2, 90, no): 3. The smallest group has 1 person: **k = 1**, with **two** unique customers. Without the card, the groups are (R1, 80): 3; (R1, 90): 1; (R2, 80): 3; (R2, 90): 3: k is still 1 because of the customer (R1, 90). To reach k = 3, you would also have to merge the bands of region R1, or remove this customer.

### Solution 5.8

```python
rows = []
for width in (5, 10, 15, 20):
    g = x.copy()
    g["band"] = (g["birth_year"] // width) * width
    g["region"] = (g["city"].str[-1].map(ord) - 65) // 5
    s = P.k_stats(g, ["region", "band", "acquisition_channel", "loyalty_card"])
    middle = 2025 - (g["band"] + (width - 1) / 2)
    rows.append((width, s["below_k"], round(s["below_k"] / len(g) * 100, 1), round(float(np.corrcoef(middle, g["annual_income"])[0, 1]), 3)))
print(pd.DataFrame(rows, columns=["width (years)", "rows < 5", "% to suppress", "correlation with the middle"]).to_string(index=False))
```
<!--output-->
```text
 width (years)  rows < 5  % to suppress  correlation with the middle
             5       177            2.9                        0.360
            10        76            1.3                        0.354
            15        51            0.9                        0.340
            20        25            0.4                        0.337
```

The wider the band, the fewer rows have to be suppressed (2.9%, 1.3%, 0.9%, then 0.4% for 5, 10, 15, and 20 years), and the weaker the correlation becomes (0.360, 0.354, 0.340, then 0.337). The choice is a **trade-off**: the 10-year band suppresses few rows while keeping almost all of the correlation; the 5-year band means suppressing more than twice as many customers; from 15 years on, the loss of information becomes visible without much gain in protection. The final figure depends on the question the service provider is asking. (We find 76 rows here, and not 79 as in the book, because the bands start in 1980 or 1990 and not in 1985 or 1995.)

### Solution 5.9

```python
so = orders[(orders["channel"] == "Website") & (orders["order_date"] >= "2025-01-01")].copy()
so["total"] = so["order_id"].map(lines.groupby("order_id")["amount"].sum().round(2))
so["day"], so["month"] = so["order_date"], so["order_date"].str[:7]
for p in (5, 20, 50):
    so[f"t{p}"] = (so["total"] / p).round() * p
so["t0"] = so["total"]
res = {}
for period in ("day", "month"):
    for amt in ("t0", "t5", "t20", "t50"):
        for deliv in (True, False):
            cols = [period, amt] + (["delivery_mode"] if deliv else [])
            res[(period, amt, "with delivery" if deliv else "without")] = round((so.groupby(cols)["total"].transform("size") == 1).mean() * 100, 1)
print(pd.Series(res, name="% of unique orders").unstack(level=2).to_string())
```
<!--output-->
```text
           with delivery  without
day   t0            98.4     97.2
      t20           51.3     27.3
      t5            82.4     67.2
      t50           29.2     11.1
month t0            71.3     54.3
      t20            2.4      0.7
      t5             9.5      3.0
      t50            1.0      0.3
```

With the **date and the exact amount** (`t0`), almost all the orders are unique (98.4% with the delivery mode); moving to the **month** and rounding the amount to \$20 or \$50 brings uniqueness down to 2.4% and 1.0% (with the delivery mode), whereas rounding to \$5 is not enough (9.5%), unless the delivery mode is removed too (3.0%). The price for an analysis of the average order value by month is measured by comparing the exact and rounded monthly means.

```python
exact = so.groupby("month")["total"].mean()
rounded = so.groupby("month")["t20"].mean()
print("largest gap between exact monthly means and those rounded to $20:", round(float((exact - rounded).abs().max()), 2), "$ | average order value over the year:", round(float(so["total"].mean()), 2), "$")
```
<!--output-->
```text
largest gap between exact monthly means and those rounded to $20: 0.38 $ | average order value over the year: 101.63 $
```

The rounding averages out: the average order value by month is almost unchanged (a gap of at most \$0.38, for an average order value of \$101.63 over the year). What is lost is any **individual** analysis (a specific order, the effect of a promotion on a given day).

### Solution 5.10

```python
g = P.generalize(x)
k5 = g[P.group_sizes(g, P.QI_OUT) >= 5].copy()
k5["sat_round"] = k5["avg_satisfaction"].round().astype(int)
div = k5.groupby(P.QI_OUT)["sat_round"].nunique()
size = k5.groupby(P.QI_OUT).size()
print("groups:", len(div), "| with fewer than 3 distinct values:", int((div < 3).sum()), "| median size of these groups:", int(size[div < 3].median()), "| median size of the others:", int(size[div >= 3].median()))
```
<!--output-->
```text
groups: 136 | with fewer than 3 distinct values: 10 | median size of these groups: 7 | median size of the others: 26
```

Ten groups out of 136 have fewer than 3 distinct values, and they are **among the smallest** (median size 7, against 26 for the others): a handful of people rarely have five different levels of satisfaction. To repair them: **merge** these groups with a neighboring group (wider band, channels combined), which increases both k and diversity; **generalize** the sensitive value (three classes rather than five); or **remove** the sensitive column if the analysis does not need it.

### Solution 5.11

With the threshold of 5, three cells are masked: (A, column 3) = 3, (B, column 1) = 4, and (C, column 3) = 2. Each row has only **one** masked cell, which is recovered by subtracting from the row total, A: 24 − (12 + 9) = 3, B: 30 − (15 + 11) = 4, C: 30 − (20 + 8) = 2. We therefore need a **complementary suppression**: each row and each column that contains a masked cell must contain **at least two**. Let us look for the minimal set by exhaustive search.

```python
import itertools
M = np.array([[12, 9, 3], [4, 15, 11], [20, 8, 2]])
base = {(0, 2), (1, 0), (2, 2)}
def no_leak(S):
    return all(sum((r, c) in S for c in range(3)) != 1 for r in range(3)) and all(sum((r, c) in S for r in range(3)) != 1 for c in range(3))
others = [(r, c) for r in range(3) for c in range(3) if (r, c) not in base]
for k in range(0, 7):
    sol = [set(e) | base for e in itertools.combinations(others, k) if no_leak(set(e) | base)]
    if sol:
        print("minimal complementary suppressions:", k, "| example:", sorted(sol[0] - base), "| masked set:", sorted(sol[0]))
        break
```
<!--output-->
```text
minimal complementary suppressions: 3 | example: [(0, 0), (1, 1), (2, 1)] | masked set: [(0, 0), (0, 2), (1, 0), (1, 1), (2, 1), (2, 2)]
```

We must mask **three more cells**, or six cells in all (for example (A, column 1), (B, column 2), and (C, column 2), which masks two cells per row; Python counts rows and columns from 0): with two masked cells in each row and each column, the totals give only the **sum** of the masked cells, never their exact value. A simpler alternative is to **merge** columns until every cell exceeds the threshold.

### Solution 5.12

```python
key = b"service-provider-project-key"
outgoing, removed = P.prepare_outgoing(x, key, k=5)
c = P.check_before_sending(outgoing, P.QI_OUT, k=5)
print("columns sent:", list(outgoing.columns))
print("columns removed:", sorted(set(x.columns) - {"annual_income", "avg_satisfaction", "loyalty_card", "acquisition_channel"}))
print("rows sent:", len(outgoing), "out of", len(x), "| removed:", removed, "| k =", c["k_min"], "| unique rows:", c["unique"], "| automatic check:", c["ok"])
```
<!--output-->
```text
columns sent: ['pseudonym', 'region', 'band', 'acquisition_channel', 'loyalty_card', 'rounded_income', 'avg_satisfaction']
columns removed: ['age', 'birth_year', 'city', 'customer_id', 'spend_2025']
rows sent: 5921 out of 6000 | removed: 79 | k = 5 | unique rows: 0 | automatic check: True
```

Here is the note, which the numbers above let you fill in.

> **Transfer note.** *Purpose*: study the relationship between age, region, channel, loyalty card, income, and satisfaction (study commissioned by the owner, with no contact with customers). *Columns sent*: pseudonym, region, ten-year band, acquisition channel, loyalty card, income rounded to the thousand, average satisfaction. *Columns removed*: internal identifier, city, exact birth year, exact income, spending, exact age. *Transformations*: keyed pseudonym (HMAC-SHA-256), generalization (city → region, year → band), rounding of income, suppression of groups of fewer than 5 people. *Value of k*: 5 for the four quasi-identifiers; no unique row; 79 rows removed out of 6,000. *Automatic check*: no suspect column, k = 5 (see above). *Recipient and channel*: the service provider, through a secure sharing space with named access. *Storage*: the file is destroyed at the end of the study, no later than six months after it is sent, and this is confirmed in writing. *Key*: kept by the owner in a password vault, outside the transfer folder; the service provider does not receive it. *Limits*: the file is pseudonymized, not anonymized; inference on the satisfaction values is not ruled out (section 5.3.6).

## Hints for the applications

The hints below give the orders of magnitude to expect for the "Your turn" questions; the exact figures come from the applications' code.

**Application 5.1.** The classification has 4 direct identifiers, 4 quasi-identifiers, and one column in each of the three other families; no column is left out. The column `entry_source` says almost nothing about the person, but helps to find where defects come from. Consent is absent for 30.9% of the real rows: 31.0% for the checkout, 31.7% for imports, 30.5% for the website: the gap is small, and in this dataset empty values are simulated independently of the source. In a real situation, a source with clearly more empty values would point to a form or an import to fix upstream. The `no` appears only on the test rows (deliberately set aside here).

**Application 5.2.** The rich dictionary contains 1,798,500 fingerprints (17,985 addresses without a number, plus 99 numbered variants of each): it recovers **all 6,000 addresses**, against 5,142 (85.7%) with the simple dictionary, and none after keyed hashing. If the attacker knew the key, keyed hashing would offer no more protection than bare hashing: the key **is** the secret.

**Application 5.3.** Noise of \$2,000 brings the correlation from 0.360 to 0.355; noise of \$10,000 brings it to 0.250 (and the standard deviation goes from \$11,212 to \$15,049). The normal synthesis reproduces the correlation (0.362) but not the **shape**: the real income is skewed (skewness of 1.17, tail toward high incomes), whereas the normal distribution is symmetric (−0.02 for the synthetic income); it even produces 41 negative incomes.

**Application 5.4.** The pair (city, birth year) singles out the most customers (203 unique, 1,293 customers in a group of fewer than 5). Recipes with wide bands and large regions suppress the fewest rows (0.1% for 20 years and regions of 10 cities) but lose the most resolution; if the interest is in the effect of age, prefer a **narrow band** and a **large region** (5-year band, regions of 10 cities: 1.1% of rows to suppress; age is preserved, geography sacrificed).

**Application 5.5.** Of the shop's 5,442 orders, the date and the exact amount pinpoint 96.6% uniquely. Rounding the amount to \$10 lowers uniqueness more (50.4%) than moving from the date to the week (82.5%); combining the two is the most effective (7.8%). The orders that remain unique after the transformation are **removed** from the file or **merged** into an "other" category. No level of uniqueness is acceptable in absolute terms: it depends on the recipient and on how sensitive the data are, and the threshold you choose is written down.

**Application 5.6.** The share of very dissatisfied customers is 4.1%; 52 groups out of 136 have none, and in the most exposed group they make up 28.6% (2 out of 7). With ε = 1, the mean absolute error of the 28 published counts is 0.71; 5 cells have a true count of zero, and one of them is published with a positive value: for cells whose true count is 0, 1, or 2, this is an error of the same order as the count itself, which illustrates the rule "small groups are masked, not made noisy".

**Application 5.7.** The higher k is, the more rows are removed: 40 for k = 3, 79 for k = 5, 262 for k = 10. The table masked with the threshold of 10 has 4 `<10` cells: three in the row "1935-1944" and one (Social, 1945-1954). With the row totals alone, only one cell can be recovered: (1945-1954, Social). If the column totals are published too, everything can be recovered: the cell (1945-1954, Social) is deduced from its row total, then the cell (1935-1944, Social) from its column total, and the other two cells of the row "1935-1944" from the totals of their columns. A complementary suppression is therefore needed, or the first three bands should be merged.


---

# Volume project and self-assessment — exercises and applications

> 🧭 This chapter of the workbook closes Volume II. It contains **the volume project**: **clean and reconcile two messy sources** (the shop's cash register and the website's export) into **one reliable dataset** of the 2025 sales, with its cleaning log, its checks, its gap report, and its dictionary; then the **self-assessment** (forty questions). It needs no new ideas: each step relies on a chapter of the book.

## Volume project

### P.1 The brief

The owner writes to you: "*The accountant gives me a revenue figure for 2025 that I cannot get back to from the register and the website. Can you build me a single table of the year's sales, where I can say where each number comes from? And if something is wrong in the files, tell me.*"

You translate this into **six requirements**:

1. **A single table** of the 2025 orders for the two channels we have an export for (Shop from the register, Website from the platform), with one row per order. The third channel, Social, appears in **neither** of the two files: we will report it.
2. **Cleaning that can be replayed**: a script that starts from the raw files, with no manual touch-up.
3. **A log**: each step records its row counts and its totals before and after.
4. **Checks** that fail loudly (types, ranges, uniqueness, totals).
5. **A reconciliation** with the company's database: every gap is **explained**, or reported.
6. **A data dictionary** for the final table.

The method follows nine steps, each relying on a chapter of the book:

| Step | Question | Section of the book |
|---|---|---|
| P.2 Inventory | What does each source contain? What is its grain? | 3.1, 4.1 |
| P.3 Read the register | How do you read twelve files that do not share one format? | 1.4, 2.2 |
| P.4 Clean the register | What do you do with empty amounts and duplicate lines? | 1.1, 1.3 |
| P.5 Clean the website | Export duplicates, tests, cancellations, units: how do you find your way? | 1.3, 1.4 |
| P.6 Reconcile | Do the totals agree with the database? If not, why? | 3.3 |
| P.7 Assemble | How do you build the single table? | 2.2 |
| P.8 Check | Do the checks pass? | 3.2, 3.5 |
| P.9 Document | Which log, which dictionary? | 4.1, 4.2 |
| P.10 Judge | Can you deliver? What gap is left? | 3.4 |

> 📦 **The data.** `data/register/register_2025-01.csv` … `register_2025-12.csv`, `data/site_orders.csv` and `data/site_lines.csv`, plus the reference database (`orders.csv`, `order_lines.csv`). They are **simulated**: errors were **injected**, and the truth about them is in the `truth_*.csv` files, which we will open only at the end (P.10), the way you open an answer key. The register and the platform have **European settings**: day first, decimal comma in part of the files.

### P.2 Step 1: the inventory of the sources

Before cleaning, we look at what we have: how many files, how many rows, which columns, which grain (book, 3.1 and 4.1).

```python
import io, glob, os, re
import numpy as np, pandas as pd

files = sorted(glob.glob("data/register/register_2025-*.csv"))
print("register files:", len(files))
for f in (files[0], files[6], files[10]):
    with open(f, "rb") as h:
        start = h.read(160)
    print(os.path.basename(f), "| BOM:", start.startswith(b"\xef\xbb\xbf"), "| separator detected:", ";" if start.count(b";") > start.count(b",") else ",")
site = pd.read_csv("data/site_orders.csv", dtype=str)
print("website export:", len(site), "rows,", site["order_ref"].nunique(), "distinct references;", list(site.columns))
```
<!--output-->
```text
register files: 12
register_2025-01.csv | BOM: False | separator detected: ;
register_2025-07.csv | BOM: True | separator detected: ;
register_2025-11.csv | BOM: True | separator detected: ,
website export: 6259 rows, 6138 distinct references; ['order_ref', 'created_at', 'status', 'customer_email', 'customer_name', 'total', 'currency', 'promo_code', 'shipping_mode']
```

**Reading the result.** Twelve register files, whose format changes in July (BOM, new date format) and in October (`,` separator). The website's export has 6,259 rows for 6,138 distinct references: 121 rows are repeats.

We can already see that the register changes **format** during the year, and that the website's export contains **more rows than references**: there are repeats to examine.

### P.3 Step 2: read the register, twelve files, three formats

A single reading function, with the month as a **parameter**, rather than twelve copied readings: encoding, separator, decimal mark, date, column names (book, 1.4 and 2.2). We check each file against its own total line.

```python
COLUMNS = {"Ticket no.": "ticket", "Ticket": "ticket", "Date": "date", "Time": "time", "Item": "item", "Category": "category",
           "Qty": "qty", "Quantity": "qty", "Unit price": "unit_price", "Discount (%)": "discount_pct", "Amount": "amount"}

def read_register(path):
    month = int(re.search(r"_2025-(\d\d)", path).group(1))
    enc, sep, dec = ("cp1252", ";", ",") if month <= 6 else (("utf-8-sig", ";", ",") if month <= 9 else ("utf-8-sig", ",", "."))
    with open(path, encoding=enc) as f:
        file_lines = f.read().splitlines()
    total = float(file_lines[-1].split(sep)[-1].replace(dec, "."))
    start = next(i for i, l in enumerate(file_lines) if re.match(r'"?(Ticket no\.|Ticket)"?' + re.escape(sep), l))
    df = pd.read_csv(io.StringIO("\n".join(file_lines[start:-1])), sep=sep, dtype=str)
    df["line_number"] = df.index + start + 2                     # line number in the file (to find an error again)
    df = df[df.iloc[:, 0] != df.columns[0]].rename(columns=COLUMNS)
    for c in ["unit_price", "amount"]:
        df[c] = pd.to_numeric(df[c].str.replace(",", ".") if dec == "," else df[c], errors="coerce")
    df["qty"] = df["qty"].astype(int)
    df["date"] = pd.to_datetime(df["date"], format="%d/%m/%y" if 7 <= month <= 9 else "%d/%m/%Y")
    df["discount_pct"] = pd.to_numeric(df.get("discount_pct"), errors="coerce")
    df["file"] = os.path.basename(path)
    return df, total
```

```python
readings = [read_register(f) for f in files]
register = pd.concat([d for d, _ in readings], ignore_index=True)
control = pd.DataFrame({"file": [os.path.basename(f) for f in files], "lines": [len(d) for d, _ in readings],
                        "sum_read": [round(d["amount"].sum(), 2) for d, _ in readings], "displayed_total": [t for _, t in readings]})
control["gap"] = (control["displayed_total"] - control["sum_read"]).round(2)
print(control.head(3).to_string(index=False))
print("lines read:", len(register), "| empty amounts:", int(register["amount"].isna().sum()), "| displayed total of the twelve files:", round(control["displayed_total"].sum(), 2))
print("sum of the amounts present:", round(register["amount"].sum(), 2))
```
<!--output-->
```text
                file  lines  sum_read  displayed_total     gap
register_2025-01.csv    955  37826.31         38882.41 1056.10
register_2025-02.csv    770  32273.46         33079.41  805.95
register_2025-03.csv    916  37863.67         39038.90 1175.23
lines read: 12678 | empty amounts: 399 | displayed total of the twelve files: 560973.91
sum of the amounts present: 547896.42
```

**Reading the result.** 12,678 lines read, 399 of them with no amount. The sum of the amounts present (\$547,896.42) is \$13,077.49 below the total displayed by the register (\$560,973.91): the gap is dominated by the empty amounts, but the duplicate lines **inflate** the sum in the opposite direction.

All twelve files are read by the **same** function, and **none** of them matches its own total: the gap has two possible sources, the **empty amounts** (which lower the sum) and the **duplicate lines** (which raise it).

### P.4 Step 3: clean the register

We handle the two problems **one after the other**, measuring the effect each time (book, 1.1 and 1.3). First the empty amounts: they can be rebuilt as quantity × unit price (minus the discount when the file gives it, from October on).

```python
log = []
def record(step, df, note=""):
    log.append({"step": step, "rows": len(df), "sum": round(float(df["net_amount"].sum()), 2) if "net_amount" in df else None, "note": note})

register["discount_pct"] = register["discount_pct"].fillna(0)
register["computed_amount"] = (register["qty"] * register["unit_price"] * (1 - register["discount_pct"] / 100)).round(2)
register["net_amount"] = register["amount"].fillna(register["computed_amount"])
register["amount_rebuilt"] = register["amount"].isna()
record("register read", register, "twelve files, empty amounts rebuilt as quantity x price")
print("amounts rebuilt:", int(register["amount_rebuilt"].sum()), "| sum after rebuilding:", round(register["net_amount"].sum(), 2))
print("gap with the displayed total:", round(register["net_amount"].sum() - control["displayed_total"].sum(), 2))
```
<!--output-->
```text
amounts rebuilt: 399 | sum after rebuilding: 564472.59
gap with the displayed total: 3498.68
```

**Reading the result.** Once the 399 amounts are rebuilt, the sum exceeds the displayed total by \$3,498.68: the rebuilding did fill the gap, and an **excess** remains to be explained.

The gap that remains is **positive**: it comes from duplicate lines. But be careful: a line identical to another in the same ticket may be a **real double purchase** (two identical items) or a **double scan**. The file alone cannot settle the question; we rely on the **reference database**, which contains the total of each order (book, 3.3).

```python
orders = pd.read_csv("data/orders.csv"); lines = pd.read_csv("data/order_lines.csv")
base = lines.merge(orders[["order_id", "channel", "order_date"]], on="order_id")
base = base[base["order_date"] >= "2025-01-01"]
base_shop = base[base["channel"] == "Shop"].groupby("order_id")["amount"].sum().round(2)
register["order_id"] = register["ticket"].str[1:].astype(int)
tk = register.groupby("order_id")["net_amount"].sum().round(2)
cmp_ = pd.concat([tk.rename("register"), base_shop.rename("base")], axis=1)
cmp_["gap"] = (cmp_["register"] - cmp_["base"]).round(2)
print("tickets in the register:", len(tk), "| Shop orders in the database:", len(base_shop))
print("tickets whose total differs from the database:", int((cmp_["gap"].abs() > 0.005).sum()), "| all positive:", bool((cmp_["gap"] > -0.005).all()))
```
<!--output-->
```text
tickets in the register: 5442 | Shop orders in the database: 5442
tickets whose total differs from the database: 102 | all positive: True
```

**Reading the result.** The register and the database contain the **same** 5,442 orders; 102 tickets have a total higher than the database's, and none is lower. A gap that is always positive suggests extra lines, not missing ones.

```python
suspects = cmp_[cmp_["gap"] > 0.005].index
register["rank"] = register.groupby(["order_id", "item", "qty", "unit_price"]).cumcount()
cand = register[register["order_id"].isin(suspects) & (register["rank"] > 0)]
drop = cand[cand["net_amount"].round(2).values == cmp_.loc[cand["order_id"], "gap"].round(2).values]
register["scan_duplicate"] = register.index.isin(drop.index)
clean = register[~register["scan_duplicate"]].copy()
record("scan duplicates removed", clean, f"{int(register['scan_duplicate'].sum())} lines whose amount equals the ticket's gap exactly")
print("lines removed:", int(register["scan_duplicate"].sum()), "| gap left with the displayed total:", round(clean["net_amount"].sum() - control["displayed_total"].sum(), 2))
```
<!--output-->
```text
lines removed: 68 | gap left with the displayed total: 180.78
```

**Reading the result.** 68 lines are removed, and the gap with the displayed total falls from \$3,498.68 to \$180.78. The remainder is not explained yet: we will come back to it in the judging step (P.10).

> ⚠️ **Careful.** The rule "remove the line whose amount equals the ticket's gap" is **cautious**: it only removes what the database can **support**. A blind `drop_duplicates` would also have deleted real double purchases. The remainder is documented, not hidden.

### P.5 Step 4: clean the website's export

The website's export combines six problems: export duplicates, test orders, cancellations, statuses written in three ways, amounts stored as text, and a **unit that changes during the year** (book, 1.3 and 1.4). We handle them one by one, noting each count.

```python
site = pd.read_csv("data/site_orders.csv", dtype=str)
n0 = len(site)
site = site.drop_duplicates("order_ref")
n1 = len(site)
test = site["customer_email"].str.strip().str.lower().eq("test@example.com")
site = site[~test].copy()
site["status_clean"] = site["status"].str.lower()
print("raw rows:", n0, "| after duplicates:", n1, "| after test orders:", len(site))
print("normalized statuses:", site["status_clean"].value_counts().to_dict())
```
<!--output-->
```text
raw rows: 6259 | after duplicates: 6138 | after test orders: 6078
normalized statuses: {'paid': 5897, 'cancelled': 181}
```

**Reading the result.** 6,259 raw rows, 6,138 after deleting the 121 repeats, 6,078 after removing the 60 test orders. The three spellings of the status (`paid`, `PAID`, `Paid`) come down to a single status, `paid`; there are 181 canceled orders.

```python
def to_number(t):
    return float(t.replace("$", "").replace(" ", "").strip().replace(",", "."))

site["total_num"] = site["total"].map(to_number)
site["date"] = pd.to_datetime(site["created_at"].str.replace("Z", "", regex=False).str.replace("T", " "))
before = site.loc[site["date"] < "2025-09-15", "total_num"]
after = site.loc[site["date"] >= "2025-09-15", "total_num"]
print("average total before September 15:", round(before.mean(), 2), "| after:", round(after.mean(), 2), "| ratio:", round(after.mean() / before.mean(), 1))
```
<!--output-->
```text
average total before September 15: 103.3 | after: 9913.89 | ratio: 96.0
```

The average amount **is multiplied by nearly one hundred** from September 15 on: this is not a commercial miracle, it is an unannounced **change of unit** (cents). We correct it **from the break date on**, then check that the distribution becomes continuous again.

```python
site.loc[site["date"] >= "2025-09-15", "total_num"] /= 100
print("average total before:", round(site.loc[site["date"] < "2025-09-15", "total_num"].mean(), 2), "| after the correction:", round(site.loc[site["date"] >= "2025-09-15", "total_num"].mean(), 2))
site["order_id"] = site["order_ref"].str[4:].astype(int)
site["cancelled"] = site["status_clean"].eq("cancelled")
print("website orders after cleaning:", len(site), "| of which canceled:", int(site["cancelled"].sum()), "| sum:", round(site["total_num"].sum(), 2))
```
<!--output-->
```text
average total before: 103.3 | after the correction: 99.14
website orders after cleaning: 6078 | of which canceled: 181 | sum: 617715.45
```

**Reading the result.** The average order is \$103.30 before September 15 and \$9,913.89 after: a ratio of 96. Divided by one hundred from that date on, it becomes \$99.14, consistent with the months before. There are 6,078 orders left, 181 of them canceled, worth \$617,715.45 before the cancellations are taken out.

### P.6 Step 5: reconcile with the database

With the database, we build the "staircase of gaps": we start from the database's revenue for the Website channel and work our way to the export's, step by step (book, 3.3).

```python
base_site = base[base["channel"] == "Website"].groupby("order_id")["amount"].sum().round(2)
revenue_base_site = base_site.sum()
m = site.set_index("order_id")["total_num"].round(2)
joined = pd.concat([m.rename("export"), base_site.rename("base")], axis=1)
print("orders in the database:", len(base_site), "| in the cleaned export:", len(m), "| common keys:", int(joined.dropna().shape[0]))
print("largest gap per order:", round((joined["export"] - joined["base"]).abs().max(), 2))
cancelled = site.loc[site["cancelled"], "total_num"].sum()
print("database revenue:", round(revenue_base_site, 2), "| cleaned export:", round(m.sum(), 2), "| of which cancellations:", round(cancelled, 2), "| export without cancellations:", round(m.sum() - cancelled, 2))
```
<!--output-->
```text
orders in the database: 6078 | in the cleaned export: 6078 | common keys: 6078
largest gap per order: 0.0
database revenue: 617715.45 | cleaned export: 617715.45 | of which cancellations: 17551.32 | export without cancellations: 600164.13
```

**Reading the result.** The website's 6,078 orders are all found in the database, **to the cent** (the largest gap per order is zero). The \$17,551.32 difference between the database and the revenue "without cancellations" (\$600,164.13) is not an error: it is the value of the 181 canceled orders, which the database counts and the platform excludes.

```python
revenue_channel = base.groupby("channel")["amount"].sum()
print("share of the database's 2025 revenue, by channel (%):", (revenue_channel / revenue_channel.sum() * 100).round(1).to_dict())
```
<!--output-->
```text
share of the database's 2025 revenue, by channel (%): {'Shop': 42.3, 'Social': 11.0, 'Website': 46.6}
```

A **coverage** check: the two exports cover only two channels out of three. The Social channel, which accounts for about one-ninth of revenue, is in neither file: we therefore **cannot** get back to the accountant's total revenue with these sources, and we will have to say so.

The two sources **agree order by order** once the duplicates, the tests, and the unit are dealt with. What remains is a **decision**, not a gap: the database counts canceled orders as sales, the platform marks them "cancelled". What is the owner's revenue? The answer depends on the definition, which must be **written down** (book, 4.2); here, a canceled order is not a sale.

### P.7 Step 6: assemble the single table

We bring the two channels to the **same grain** (one row per order) and the **same columns** (book, 2.2 and 2.3).

```python
c_register = clean.groupby("order_id").agg(date=("date", "first"), amount=("net_amount", "sum"), line_count=("item", "size"),
                                           rebuilt=("amount_rebuilt", "max")).reset_index()
c_register["channel"], c_register["source"] = "Shop", "register"
c_site = site[~site["cancelled"]][["order_id", "date", "total_num"]].rename(columns={"total_num": "amount"})
c_site["date"] = c_site["date"].dt.normalize()
c_site["channel"], c_site["source"], c_site["rebuilt"] = "Website", "site", False
sales = pd.concat([c_register, c_site[c_register.columns.drop("line_count")]], ignore_index=True)
sales["amount"] = sales["amount"].round(2)
sales["month"] = sales["date"].dt.to_period("M").astype(str)
print(sales.groupby("channel").agg(orders=("order_id", "nunique"), revenue=("amount", "sum")).round(2))
print("unique keys:", sales["order_id"].is_unique, "| rows:", len(sales))
```
<!--output-->
```text
         orders    revenue
channel                   
Shop       5442  561154.69
Website    5897  600164.13
unique keys: True | rows: 11339
```

**Reading the result.** The table has 11,339 orders: 5,442 for the Shop (\$561,154.69) and 5,897 for the Website (\$600,164.13), with unique keys.

### P.8 Step 7: the checks

A table delivered without checks is a table you **hope** is right. We write checks that **fail loudly**: `pandera` for the schema (type, range, uniqueness), and checks of totals against the sources (book, 3.2 and 3.5).

```python
import pandera.pandas as pa

schema = pa.DataFrameSchema({
    "order_id": pa.Column(int, unique=True),
    "date": pa.Column("datetime64[us]", pa.Check.in_range(pd.Timestamp("2025-01-01"), pd.Timestamp("2025-12-31"))),
    "amount": pa.Column(float, pa.Check.in_range(0.01, 5000)),
    "channel": pa.Column(str, pa.Check.isin(["Shop", "Website"])),
}, coerce=True)
try:
    schema.validate(sales[["order_id", "date", "amount", "channel"]], lazy=True)
    print("pandera schema: OK")
except pa.errors.SchemaErrors as e:
    print("schema failures:", len(e.failure_cases))
```
<!--output-->
```text
pandera schema: OK
```

```python
expected_site = base_site.sum() - cancelled
expected_shop = base_shop.sum()
checks = {"unique keys": sales["order_id"].is_unique,
          "Website = database without cancellations (within 1 cent)": abs(sales.loc[sales["channel"] == "Website", "amount"].sum() - expected_site) < 0.01,
          "Shop = total displayed by the register (within 0.1%)": abs(sales.loc[sales["channel"] == "Shop", "amount"].sum() - control["displayed_total"].sum()) < 0.001 * control["displayed_total"].sum(),
          "no sale above $5,000": bool((sales["amount"] < 5000).all()),
          "twelve months present": sales["month"].nunique() == 12}
for k, v in checks.items():
    print("OK  " if v else "FAIL", k)
```
<!--output-->
```text
OK   unique keys
OK   Website = database without cancellations (within 1 cent)
OK   Shop = total displayed by the register (within 0.1%)
OK   no sale above $5,000
OK   twelve months present
```

### P.9 Step 8: the log and the dictionary

The log is **already written** during the cleaning; we complete it and lay it out as a table. The dictionary is **generated** from the table, then we add by hand what the machine does not know (definitions, units, rules) (book, 4.1 and 4.2).

```python
record("website export read", pd.DataFrame({"net_amount": site["total_num"]}), "duplicates, tests removed; amounts in dollars (unit corrected after Sept. 15)")
record("sales table", sales.rename(columns={"amount": "net_amount"}), "register + website without cancellations, one row per order")
print(pd.DataFrame(log).to_string(index=False))
```
<!--output-->
```text
                   step  rows        sum                                                                          note
          register read 12678  564472.59                       twelve files, empty amounts rebuilt as quantity x price
scan duplicates removed 12610  561154.69                         68 lines whose amount equals the ticket's gap exactly
    website export read  6078  617715.45 duplicates, tests removed; amounts in dollars (unit corrected after Sept. 15)
            sales table 11339 1161318.82                   register + website without cancellations, one row per order
```

```python
descriptions = {"order_id": "Order number (unique key, shared by register, website, database)", "date": "Order date (day)",
                "amount": "Amount with tax, in dollars, discounts deducted", "line_count": "Number of purchase lines (register only)",
                "rebuilt": "True if a line amount was rebuilt as quantity x price", "channel": "Shop or Website", "source": "Source file: register or site",
                "month": "Month of the order (YYYY-MM)"}
dictionary = pd.DataFrame({"column": sales.columns, "type": [str(t) for t in sales.dtypes], "missing": sales.isna().sum().values,
                           "distinct": sales.nunique().values, "description": [descriptions[c] for c in sales.columns]})
print(dictionary.to_string(index=False))
```
<!--output-->
```text
    column           type  missing  distinct                                                      description
  order_id          int64        0     11339 Order number (unique key, shared by register, website, database)
      date datetime64[us]        0       365                                                 Order date (day)
    amount        float64        0      2606                  Amount with tax, in dollars, discounts deducted
line_count        float64     5897         8                         Number of purchase lines (register only)
   rebuilt           bool        0         2            True if a line amount was rebuilt as quantity x price
   channel            str        0         2                                                  Shop or Website
    source            str        0         2                                    Source file: register or site
     month            str        0        12                                     Month of the order (YYYY-MM)
```

### P.10 Step 9: judge, then open the answer key

We set the delivery criteria **before** opening the truth files, then measure what is left (book, 3.4).

```python
ts = pd.read_csv("data/truth_site.csv"); tr = pd.read_csv("data/truth_register.csv")
true_site = ts[ts["defect"].fillna("") == ""].drop_duplicates("order_ref")
true_revenue_shop = base_shop.sum()
revenue_shop = sales.loc[sales["channel"] == "Shop", "amount"].sum()
removed = register.loc[register["scan_duplicate"], ["file", "line_number"]].merge(tr, left_on=["file", "line_number"], right_on=["file", "file_line_number"], how="left")
print("real scan duplicates:", int(tr["is_duplicate"].sum()), "| lines removed:", len(removed), "| of which real duplicates:", int(removed["is_duplicate"].sum()))
print("Shop revenue: table", round(revenue_shop, 2), "| truth", round(true_revenue_shop, 2), "| gap", round(revenue_shop - true_revenue_shop, 2))
print("Website revenue: table", round(sales.loc[sales["channel"] == "Website", "amount"].sum(), 2), "| truth without cancellations", round(true_site["true_total"].sum(), 2))
```
<!--output-->
```text
real scan duplicates: 67 | lines removed: 68 | of which real duplicates: 67
Shop revenue: table 561154.69 | truth 560973.91 | gap 180.78
Website revenue: table 600164.13 | truth without cancellations 600164.13
```

**Reading the result.** The Website's revenue is **exact** (zero gap). The Shop's is \$180.78 (0.03%) above the truth. There are two causes, and we can put a number on each: the 398 amounts rebuilt as quantity × price ignore the discounts from January to September (+\$241.68 in all), and a \$60.90 line (a "Planter design" from ticket 34537) was wrongly removed: the ticket holds three identical ones, two real purchases and one double scan, and the rule removed two (−\$60.90): $241.68-60.90=180.78$. Out of 67 real scan duplicates, the rule removed 67 (and one line too many).

```python
criteria = {"unique keys": checks["unique keys"], "Website equal to the database without cancellations": checks["Website = database without cancellations (within 1 cent)"],
            "Shop gap below 0.1% of revenue": abs(revenue_shop - true_revenue_shop) < 0.001 * true_revenue_shop,
            "at least 95% of the lines removed are real duplicates": removed["is_duplicate"].sum() >= 0.95 * len(removed),
            "log and dictionary produced": len(log) >= 3 and len(dictionary) == len(sales.columns)}
for k, v in criteria.items():
    print("OK  " if v else "FAIL", k)
print("\nDecision:", "DELIVER the table, with the gap report" if all(criteria.values()) else "DO NOT DELIVER: go back to the cleaning")
```
<!--output-->
```text
OK   unique keys
OK   Website equal to the database without cancellations
OK   Shop gap below 0.1% of revenue
OK   at least 95% of the lines removed are real duplicates
OK   log and dictionary produced

Decision: DELIVER the table, with the gap report
```

One of these criteria can be measured only here: the share of real duplicates among the lines removed comes from the truth file. In real life, you replace it by checking a sample of the removed lines by hand.

> ✅ **Key takeaways.** A clean table is not a "corrected" table: it is a table in which you know **every transformation**, whose **totals** agree with a reference source, and whose **remaining gaps** are written down. Cleaning is finished when you can **explain** the numbers, not when they "look right".

### P.11 The limits of the study

- **A reference database that is itself a source.** Here, the database agrees with both exports once they are cleaned; in reality, it is the **reconciliation** that decides which source is the most reliable.
- **Discounts before October.** The register files from January to September do not contain the discount: an amount rebuilt as quantity × price **ignores** a possible discount.
- **A missing channel.** The Social channel (about 11% of the 2025 revenue in the database) is exported by neither file: the single table covers only two channels out of three, and the revenue it gives **cannot** be compared as is with the accountant's. A coverage check (which channels, what share of the database's total) is part of any reconciliation.
- **Cancellations.** The decision "a cancellation is not a sale" depends on the shop's accounting definition, not on a cleaning rule.
- **No matching of customers.** The table is at the grain of the order; connecting the orders to the CRM requires the fuzzy matching of chapter 2 (section 2.5).
- **Simulated data.** The injected errors are neater than real ones (typography, corrupted files, undocumented changes).

### P.12 Variant: deduplicate the CRM

The same approach applies to the CRM (`data/crm_customers.csv`, 140 test rows, 1,000 duplicates): **normalize**, **match**, **judge** by precision (the share of the pairs found that are right) and recall (the share of the real pairs that are found). Here is a short version, with exact keys on normalized text (book, 2.5).

```python
from unidecode import unidecode

crm = pd.read_csv("data/crm_customers.csv", dtype=str)
crm = crm[crm["email"].fillna("") != "test@example.com"].copy()
simple = lambda s: re.sub(r"[^a-z]", "", unidecode(str(s)).lower())
valid = crm["email"].str.contains(r"^[^@\s]+@[^@\s]+\.[a-z]+$", na=False, case=False)
keys = {"email": crm["email"].str.strip().str.lower().where(valid),
        "name + initial + year": crm["last_name"].map(simple) + "|" + crm["first_name"].map(lambda s: simple(s)[:1]) + "|" + crm["birth_date"].str.extract(r"(\d{4})")[0]}
def pairs(key):
    g = crm.assign(k=key).dropna(subset=["k"]).groupby("k")["crm_id"].apply(list)
    return {(a, b) for ids in g if len(ids) > 1 for i, a in enumerate(ids) for b in ids[i + 1:]}
tcrm = pd.read_csv("data/truth_crm.csv", dtype={"crm_id": str}); tcrm = tcrm[tcrm["customer_id"] >= 0]
true = tcrm.set_index("crm_id")["customer_id"]
n_true = int(tcrm.groupby("customer_id").size().pipe(lambda s: (s * (s - 1) / 2).sum()))
results = {name: pairs(c) for name, c in keys.items()}
results["union"] = results["email"] | results["name + initial + year"]
print("real pairs of duplicates:", n_true)
for name, p in results.items():
    good = sum(true[a] == true[b] for a, b in p)
    print(f"{name:24s} pairs {len(p):4d} | precision {good / len(p):.3f} | recall {good / n_true:.3f}")
```
<!--output-->
```text
real pairs of duplicates: 1050
email                    pairs  698 | precision 0.994 | recall 0.661
name + initial + year    pairs  757 | precision 0.906 | recall 0.653
union                    pairs  992 | precision 0.924 | recall 0.873
```

**Reading the result.** There are 1,050 real pairs of duplicates. The **email** is very precise (99.4%) but finds only 66% of the pairs, because the address is sometimes missing or altered; the key "name + initial + year" finds 65% of them with 91% precision (the year is looked for anywhere in the date, because the column mixes several formats). Their **union** gains a lot of recall (87.3%) and loses precision (92.4%). To go further (typos, swapped first and last names), you need a similarity measure and thresholds: that is the subject of section 2.5.

## Self-assessment

**How to use it.** Answer out loud or in writing **before** reading the solution, in one or two sentences. The solution tells you which sections to reread. Thirty-five correct answers out of forty mean that you have the volume well in hand; the questions on the optional sections (➕ 1.5, 1.6, 2.4, 2.5, 3.4, 3.5, 4.3, and chapter 5) count if you have read them.

### Data Cleaning (chapter 1)

1. Income is missing more often among people under 30; satisfaction is missing more often when it is low; spending is missing at random for 5% of the customers. Name the mechanism of each gap (MCAR, MAR, MNAR) and say what it changes when you delete the incomplete rows.
2. An amount is 9999 in three rows out of 6,000. What does this number probably stand for, and what is the effect on the mean of the three values 20, 30, and 9999?
3. Why is an outlier not always an error? Name three ways to spot one.
4. A register contains 154 lines identical to another line of the same ticket. Can you delete them with a `drop_duplicates`? What should you do?
5. The average order on the website goes from \$103.30 to \$9,913.89 on September 15. What is the most likely explanation, how do you confirm it, and how do you correct it?
6. A date is written `03/04/2025`. Is it March 4 or April 3? How do you remove the doubt?
7. The "city" column contains `City A`, `CITY A`, `city a`, `Cty A`, `City A.`, and `المدينة أ`. Which spellings does a simple normalization (case, spaces, period) fix, and which ones need a lookup table?
8. The text `rÃ©sumÃ©` appears in a file. Where does this error come from, and how do you fix it?
9. You replace all the missing incomes with the mean. What is the effect on the mean and on the spread? Does this method repair an MNAR gap?

### Transforming and Merging Data (chapter 2)

10. Joining 12,678 register lines to a product catalog **on the name** gives 25,356 rows. What happened, how do you detect it before adding anything up, and how do you fix it?
11. Name two checks to make **before** and **after** a join.
12. Twelve register files do not share the same format. How do you stack them without errors?
13. An item priced at \$50 with tax (20% sales tax) costs \$22 to buy. What is its gross margin before tax, and its margin rate (margin divided by the selling price before tax)?
14. What is the difference between `cut` and `qcut`?
15. You go from the grain "order line" to the grain "order". Which check guarantees that nothing was lost?
16. In the stock spreadsheet, the cells contain `ND`, `—`, `out`, and `28 ` (with a space). How do you get to a tidy table (one row, one product, one month)?
17. The name `Dormar` is entered as `Dorrmar`. What is the Levenshtein distance, and what similarity score (0 to 100) does `fuzz.ratio` give? Why not merge automatically above a single threshold?

### Data Quality and Reconciliation (chapter 3)

18. Give a numerical indicator for each of these four dimensions: accuracy, completeness, consistency, timeliness.
19. What is a check that "returns its failures", and why is it more useful than a simple yes or no?
20. Explain the three-step method of reconciliation.
21. The database counts 181 more orders than the platform (\$17,551.32). Is it an error? What has to be decided?
22. A tolerance of 0.1% applies to a total of \$560,973.91. Above what absolute gap does a check fail? Is a gap of \$180.78 tolerated?
23. How do you sort an exception report so as to act first where there is the most to gain?
24. When do you choose pandera, Great Expectations, or simple functions?
25. A column is "100% complete": all its cells are filled with `N/A`. What does this example show about quality indicators?

### Documentation and Data Dictionaries (chapter 4)

26. What should a dataset sheet contain? Name six items.
27. A cleaning log says: 7,140 rows read, 140 tests removed, 677 duplicates removed, 6,323 rows left. Why record the row counts before and after each step?
28. The Website's fourth-quarter revenue is \$211,434 in one place and \$176,195 in another. What is the simplest explanation, and what must you write to avoid the confusion?
29. What does a data dictionary contain, and how do you check automatically that it is not out of date?
30. "Active customer" gives 2,654, 3,148, or 3,875 depending on the definition. What do you do?
31. Does a file's fingerprint (hash) prove that the data are **correct**?
32. What does "redo it from the raw files" mean, and why is it the best documentation?

### Data Privacy and Anonymization (chapter 5)

33. Classify as direct identifier, quasi-identifier, or sensitive data: email address, year of birth, city, state of health, customer number.
34. Name three principles shared by data protection frameworks.
35. Does hashing email addresses without a key protect people? What does a secret key add?
36. Is pseudonymized data anonymous?
37. A table has four groups of 3, 2, 5, and 4 people on the quasi-identifiers. What is its k-anonymity, and what do you do to reach k = 5?
38. Why are 26% of customers "unique" on city, birth year, channel, and loyalty card a problem?
39. Can you publish a table in which the small counts are hidden, but with the row and column totals?
40. In differential privacy, with Laplace noise of scale $1/\varepsilon$, what is the median error for $\varepsilon=0.1$ and for $\varepsilon=1$?

## Solutions to the questions

For the numerical questions, let us **calculate** rather than trust our memory.

```python
import numpy as np, pandas as pd
from unidecode import unidecode
import ftfy
from rapidfuzz import fuzz
from rapidfuzz.distance import Levenshtein

print("Q2  mean of 20, 30, 9999:", round(np.mean([20, 30, 9999]), 1), "| without the placeholder:", np.mean([20, 30]))
print("Q8  mojibake repaired:", ftfy.fix_text("rÃ©sumÃ©"), "| mojibake made:", "résumé".encode("utf-8").decode("cp1252"))
print("Q13 margin before tax:", round(50 / 1.2 - 22, 2), "| margin rate:", round((50 / 1.2 - 22) / (50 / 1.2) * 100, 1), "%")
print("Q17 Levenshtein:", Levenshtein.distance("Dormar", "Dorrmar"), "| fuzz.ratio:", round(fuzz.ratio("Dormar", "Dorrmar"), 1))
print("Q22 tolerance threshold:", round(0.001 * 560973.91, 2), "$ | 180.78 $ tolerated:", 180.78 < 0.001 * 560973.91)
print("Q28 with tax -> before tax:", round(211433.79 / 1.2, 2))
groups = pd.Series([3, 2, 5, 4], index=list("ABCD"))
print("Q37 k-anonymity:", groups.min(), "| groups to suppress or merge for k = 5:", list(groups[groups < 5].index))
print("Q40 median Laplace error: eps = 0.1 ->", round(np.log(2) / 0.1, 2), "| eps = 1 ->", round(np.log(2) / 1, 2))
```
<!--output-->
```text
Q2  mean of 20, 30, 9999: 3349.7 | without the placeholder: 25.0
Q8  mojibake repaired: résumé | mojibake made: rÃ©sumÃ©
Q13 margin before tax: 19.67 | margin rate: 47.2 %
Q17 Levenshtein: 1 | fuzz.ratio: 92.3
Q22 tolerance threshold: 560.97 $ | 180.78 $ tolerated: True
Q28 with tax -> before tax: 176194.83
Q37 k-anonymity: 2 | groups to suppress or merge for k = 5: ['A', 'B', 'D']
Q40 median Laplace error: eps = 0.1 -> 6.93 | eps = 1 -> 0.69
```

**1.** Income missing according to age: **MAR** (the gap depends on an observed variable). Satisfaction missing when it is low: **MNAR** (the gap depends on the value itself). Spending missing at random: **MCAR**. Deleting the incomplete rows is unbiased only in the MCAR case; under MAR and MNAR, the deletion **distorts** the population (for example, fewer young people, fewer unhappy customers) (1.1.3, 1.1.4).

**2.** 9999 is a **special code** (a placeholder typed in to fill the field), not an amount. The mean of 20, 30, and 9999 is 3,349.7, against 25 without the code: a single placeholder ruins the mean. You replace it with a missing value before any calculation (1.1.2).

**3.** An extreme value may be **real** (a very large purchase): an error is judged by the **business rule** (an amount must equal quantity × price, minus the discount), not only by the distance to the mean. Three ways to spot an outlier: the **1.5 interquartile range** rule, the **robust z-score** (median and MAD), and a **business rule** or a cross-check with a reference table (1.2.1 to 1.2.3).

**4.** No. Among these 154 identical lines, the truth points to 67 real double scans and 87 **legitimate** repeats (two identical items bought together). A blind `drop_duplicates` would delete 87 real sales. You compare with a reference source (the ticket's total) and remove only what you can prove (1.3.3, which ignores capitals and therefore counts 163 identical lines; 2.2.7).

**5.** An average amount multiplied by 96 from one day to the next is not a commercial miracle: it is a **change of unit** (cents). You confirm it by the **break in time** (the jump is sharp on September 15) and by a check against a reference source; you correct it by dividing by one hundred **from the break date on**, which brings the average back to \$99.14 (1.4.2).

**6.** Without more information, it is ambiguous: March 4 for an American reader, April 3 for a European one. You remove the doubt with the **source** (does the platform write day/month?), with the **other values of the column** (in `13/04/2025`, the 13 cannot be a month), and by documenting the format you settle on. The month and the day are never guessed row by row without a rule (1.4.3).

**7.** Normalization (case, spaces, final period) brings `CITY A`, `city a`, and `City A.` back to `City A`. The **typo** (`Cty A`) and the **Arabic** spelling cannot be fixed by a general rule: you need a verified **lookup table**, which is also a decision to document (1.4.4, 1.5.6).

**8.** The text was written in **UTF-8**, then read as **cp1252**: each accented letter becomes two characters (this is "mojibake"). You repair it by reading the file again with the right encoding, or with a library such as `ftfy` (code above: `ftfy.fix_text("rÃ©sumÃ©")` returns "résumé") (1.5.2, 1.5.5).

**9.** The mean stays the same, but the **spread shrinks** (you add values that are all equal) and the correlations are weakened. Imputation does not repair an MNAR gap: if the gap depends on the value, the other columns do not let you recover it. In our data, the share of very dissatisfied customers is 4.08% in truth, 2.81% among the observed values, and 2.55% after imputation (1.6.1, 1.6.4).

**10.** Two products carry the same name: the join on the name **multiplies** the rows (12,678 becomes 25,356). You detect it **before adding anything up** by checking the row counts (before and after) and with `validate="m:1"`; you fix it by adding a key that tells the two products apart (here the price), then checking the row counts (2.2.2, 2.2.5).

**11.** **Before**: is the key unique in the right-hand table, and what cardinality do you expect? **After**: is the number of rows the one you expect (unchanged for an n–1 join), and is the total of a numeric column preserved? (2.2.2).

**12.** With **one reading function that takes parameters** for each file (encoding, separator, decimal mark, column names, date format), applied to the twelve files, then a `concat`; each file is checked against its own total line (2.2.3).

**13.** Price before tax $=50/1.2\approx41.67$ dollars; gross margin $=41.67-22=19.67$ dollars; margin rate $=19.67/41.67\approx47.2\%$ (code above). Amounts before tax are compared with costs before tax (2.1.2).

**14.** `cut` splits according to **fixed bounds** (classes whose width you choose, such as age bands); `qcut` splits according to **quantiles** (classes with roughly equal counts) (2.1.4).

**15.** A **control total**: the total amount at the order grain must equal the total at the line grain, and the number of distinct orders must stay the same (2.3.7).

**16.** You read the cells as text, convert `ND` and `—` to **missing** values and `out` to **zero**, strip the spaces before converting, drop the titles and subtotals, then **unpivot** the month columns into rows (`melt`) (2.4.2).

**17.** The Levenshtein distance is **1** (one character to add), and `fuzz.ratio` gives 92.3 (code above). A single threshold mixes two errors with different costs: merging two distinct people cannot be undone, while a missed duplicate can be corrected later. So you use **three zones**: accept, review by hand, reject (2.5.3, 2.5.5, 2.5.6).

**18.** For example: **accuracy**: the gap between the source's total and a reference's; **completeness**: the share of cells filled in; **consistency**: the share of rows that respect a rule between columns (birth before signup); **timeliness**: the age of the latest data (days since the extraction) (3.1.2 to 3.1.6).

**19.** It is a rule that **returns the rows that fail** (and not a simple Boolean): you see **what** to fix and how much of it, and you can sort, count, and attach the exceptions to a report (3.2.1, 3.2.6).

**20.** (1) **Compare the row counts** (same rows, same keys?); (2) **compare the totals** (same sum?); (3) **explain the gap line by line** down to zero (duplicates, units, cancellations, rounding) (3.3.2).

**21.** It is not a data error: the database counts canceled orders as orders, the platform marks them "cancelled". You have to **decide** on the definition of revenue (ordered or collected), then **write it** in the dictionary (3.3.6).

**22.** A tolerance of 0.1% is \$560.97; **\$180.78 is tolerated** (code above), but the gap stays recorded in the report: a tolerance accepts a gap, it does not erase it (3.4.2).

**23.** You **sort by amount** (or by effect on the total) and group by **cause**: 5 exceptions that make up 80% of the gap come before 100 exceptions of a few cents (3.4.5).

**24.** **Homemade functions** are enough for a one-off analysis; **pandera** suits the validation of a DataFrame's schema, declared in the code; **Great Expectations** is worth its weight for a **recurring pipeline** with shared reports (3.5.5).

**25.** A completeness indicator looks only for **empty** cells: `N/A` is text, so the cell counts as filled. An indicator does not replace **validity** and a look at the values; it is always read together with the other dimensions (3.1.8).

**26.** For example: the **source** and the owner, the **extraction date**, the **scope**, the **grain**, the **key**, the **description of the columns**, the **known limits**, the **version**, and the **license or the rights** (4.1.1).

**27.** Because a log with row counts lets you **check each step** (is the number of rows removed the one you expect?) and **trace** an unexplained loss. Here: $7{,}140-140-677=6{,}323$; you can then compare with the truth and see that 674 of the 677 removals were real duplicates (4.1.3 to 4.1.5).

**28.** The first number is **with tax**, the second **before tax**: $211{,}433.79/1.2\approx176{,}194.83$ (code above). In the dictionary and on the report, you must write the **definition** of the amount (with or before tax, discounts deducted or not, exact period) (4.2.6).

**29.** For each column: name, label, type, unit, allowed values, whether it is required, how missing values are coded, example, calculation rule, source, and sensitivity. You test it automatically by comparing its columns, types, and domains with those of the real file: any difference makes the test fail (4.2.1, 4.2.5).

**30.** You do not pick one at random: you **write a single definition** (for example, "at least one order in the last 12 months") in the business glossary, use it everywhere, and state which definition goes with which published number (4.2.6).

**31.** No: a fingerprint proves that the file is **identical** to the one you documented, not that it is **correct**. It protects against silent changes, not against errors that were there from the start (4.3.4).

**32.** It means having a script that, from the **raw files** and a configuration, reproduces the tables and the numbers **with no manual touch-up**. It documents better than any description: if the script gives the same number, the documentation is accurate (4.1.7, 4.3.8).

**33.** **Email address**: direct identifier; **customer number**: direct identifier (indirect if the lookup table is kept separately); **year of birth** and **city**: quasi-identifiers; **state of health**: sensitive data (5.1.2).

**34.** For example: **purpose** (you collect for a declared use), **minimization** (only what is needed), **storage limitation**, **security**, **consent or another legal basis**, and **people's rights** (5.1.3).

**35.** No: the addresses can be found again with a **dictionary** (you hash the plausible addresses and compare: 85.7% recovered in our dataset). A **secret key** (HMAC) kept separately makes this attack impossible without the key, while keeping the same identifier for joining files (5.2.2, 5.2.3).

**36.** No: **pseudonymized** data remain personal data, since the person can in principle be found again (lookup table, cross-referencing). Only irreversible anonymization takes data out of the scope of personal data, and it is hard to guarantee (5.2.5).

**37.** K-anonymity is the **size of the smallest group**: **2** (group B). To reach $k=5$, you have to **generalize** (age bands, regions) or **suppress** the rows of groups A (3), B (2), and D (4), until every group has at least five people (code above) (5.3.2, 5.3.3).

**38.** A person who is **unique** on these four columns can be identified by anyone who knows these four facts (by cross-referencing with another source). A quarter of unique customers means that the table, even with no names, is **not anonymous** (5.3.1, 5.3.5).

**39.** No, not without precautions: if you also publish the row and column totals, the **hidden cells can be recovered by subtraction** (in our example, the seven values that are the only hidden ones in their row are all recovered). You need complementary suppression, or you must leave out the detailed totals (5.4.2).

**40.** The median error is $\ln 2/\varepsilon$: about **6.93** for $\varepsilon=0.1$ and **0.69** for $\varepsilon=1$ (code above): the stronger the protection (small ε), the noisier the count (5.3.7).

## Your self-assessment grid

For each row: **I can explain it** / **I can do it** / **to review**.

| Skill | Where to work on it again |
|---|---|
| Spot and handle missing values according to their mechanism | 1.1 |
| Tell an outlier from an error, choose a rule | 1.2 |
| Detect and handle exact and fuzzy duplicates | 1.3 |
| Correct formats, units, dates, categories, schemas | 1.4 |
| Clean text, encoding, and dates (➕) | 1.5 |
| Impute, and measure the impact (➕) | 1.6 |
| Derive variables and document them | 2.1 |
| Join without multiplying rows, stack files | 2.2 |
| Aggregate and change the grain, with a check | 2.3 |
| Go from wide to long, read a messy spreadsheet (➕) | 2.4 |
| Match records approximately (➕) | 2.5 |
| Measure quality along several dimensions | 3.1 |
| Write validation checks | 3.2 |
| Reconcile two sources and explain the gaps | 3.3 |
| Set tolerances and an exception report (➕) | 3.4 |
| Use pandera or Great Expectations (➕) | 3.5 |
| Document a dataset and its transformations | 4.1 |
| Build and test a data dictionary | 4.2 |
| Trace lineage and replay a number (➕) | 4.3 |
| Pseudonymize, anonymize, measure a re-identification risk | 5.1 to 5.4 |
| Carry out a cleaning and a reconciliation from end to end | Volume project |
