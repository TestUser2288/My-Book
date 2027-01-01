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

```python hide-code
import pandas as pd
pd.set_option("display.width", 200)
sample = pd.DataFrame({
    "id": [1, 2, 3, 4, 5, 6],
    "first_name": ["Mirela", "MIRELA", "Tavin", "Tavin", "Test", "Solena"],
    "last_name": ["Dorvane", "DORVANE", "Kelmar", "Kelmar", "TEST", "Barvert"],
    "email": ["mirela.dorvane@example.org", "MIRELA.DORVANE@EXAMPLE.ORG", "tavin.kelmar@courier.test", None, "test@example.com", "solena.barvert@mail.example"],
    "city": ["City A", "city a", "City B", "Cty B", "City A", "المدينة ج"],
    "postal_code": ["01234", "1234", "05100", None, "01000", "12345"],
    "birth": ["12/03/1985", "1985-03-12", "31/02/1990", "03/04/1990", "01/01/2000", "5 May 1971"],
})
print(sample.to_string(index=False))
```
<!--output-->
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
