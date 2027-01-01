# The Volume's Map, Data, and Environment

This section opens the volume with four things: the **map of the chapters**, the **catalog of messy sources** (with, for each one, what is wrong with it), how to use the **truth files**, and the **environment** you need to redo all the calculations.

## The volume's map

Each chapter answers one of the owner's questions. The chapters can be read in order, but you can also take them separately; the sections marked ➕ are optional, and the whole of chapter 5 is supplementary.

| Chapter | Question asked | Contents |
|---|---|---|
| **1. Data Cleaning** | Why doesn't this file add up? | missing values, outliers, duplicates, format inconsistencies; ➕ text, dates, encoding, multilingual data; ➕ imputation and its impact |
| **2. Transforming and Merging Data** | How do you connect the register, the website, the supplier? | derived variables, joins, aggregation and reshaping; ➕ pivoting and unpivoting; ➕ fuzzy matching |
| **3. Data Quality and Reconciliation** | Do the numbers of two sources say the same thing? | dimensions of quality, validation checks, reconciliation; ➕ rules, thresholds, exception reports; ➕ pandera and Great Expectations |
| **4. Documentation and Data Dictionaries** | Who will understand this work in six months? | documenting datasets and transformations, data dictionary; ➕ lineage and audit trails |
| **➕ 5. Data Privacy and Anonymization** | Can I share this file? | personal data, pseudonymization, k-anonymity, good practices |
| **Volume project (workbook)** | I want a customer file and a revenue figure I can rely on | clean and reconcile two messy sources |

## The volume's messy sources

Everything is **simulated**, with fixed seeds, by the script `build/messy_data_a2.py`. It starts from the clean database of Volume I (the shop, its customers, its orders) and **makes messy sources** out of it, like those you receive in real life, by injecting known defects. People's names are invented, with no particular origin, and the email addresses use domains reserved for examples. No data come from a real company.

```python hide
import os, io, glob, re, sqlite3, subprocess
import numpy as np
import pandas as pd

def load(name, **kw):
    return pd.read_csv(f"data/{name}", **kw)

crm = load("crm_customers.csv", dtype=str)
site = load("site_orders.csv", dtype=str)
site_l = load("site_lines.csv")
cat = load("supplier_catalog.csv")
prod = load("products.csv")
prof = load("customer_profiles.csv")
amt = load("entered_amounts.csv")
files = sorted(glob.glob("data/register/*.csv"))
```

| File | Where it comes from | What is wrong with it | Rows | Chapters |
|------------------------------|----------------------|----------------------------------|-----------|------------|
| `crm_customers.csv` | the customer file, fed by the checkout, the website, and imports | fuzzy duplicates, test rows, mixed date and phone formats, truncated postal codes, cities written in six ways, garbled text | 7,140 | 1, 2, 3, 4, 5, project |
| `site_orders.csv`, `site_lines.csv` | export of the web platform (website, 2025) | duplicate, test, and canceled orders; amounts as text; a change of date format and **of unit** | 6,259; 13,928 | 1, 2, 3, 4, 5, project |
| `register/` folder: `register_2025-01.csv` … `-12.csv` | monthly export of the shop's cash register | **schema drift**: encoding, separator, decimal mark, column names, date format; titles, repeated headers, total, empty amounts, duplicated lines | 12 files | 1, 2, 3, 4, project |
| `supplier_catalog.csv` | a supplier's catalog | other codes, rewritten descriptions, extra and missing products | 118 | 1, 2, 3, 4 |
| `stock_spreadsheet.xlsx` | spreadsheet typed by hand | titles, merged cells, subtotals, months in columns, "ND", "out", numbers stored as text | 1 sheet | 2 |
| `customer_profiles.csv` | profile file (age, estimated income, spending, satisfaction) | **missing** values of three different kinds | 6,000 | 1, 4, 5 |
| `entered_amounts.csv` | amounts of order lines, entered by hand | outliers: shifted decimal point, sign, zero, 9999 | 6,000 | 1, 3 |
| `customers.csv`, `products.csv`, `orders.csv`, `order_lines.csv` | the clean database of Volume I | (copies, for cross-checking) | 6,000; 120; 36,395; 83,905 | all |

> ⚠️ **European settings.** As in Volume I, the cash register, the CRM, and the website's platform were set up with European settings. In their files you will therefore meet dates with the **day first** (`04/03/2025` is March 4, not April 3), decimal commas, and a dollar sign after the amount (`34,92 $`). It is an everyday trap with files that come from abroad, and this volume teaches you to handle it.

### The customer file: a CRM fed by three sources

The CRM (*customer relationship management*, the contact database) has 7,140 rows for 6,000 real customers.

| Column | Contents | What you find in it |
|---|---|---|
| `crm_id` | row number in the CRM | **not** a customer identifier: a customer may have several rows |
| `first_name`, `last_name` | identity | capitals, typos, initials, swaps, spaces |
| `email` | address | missing, in capitals, malformed |
| `phone` | number | five layouts |
| `city`, `postal_code` | address | spelling variants, city in Arabic, code without its leading zero, missing |
| `birth_date`, `signup_date` | dates | four birth date formats, some impossible dates; signup in `dd/mm/yyyy` |
| `marketing_consent` | agreement to receive marketing messages | seven ways of writing it |
| `entry_source` | `checkout`, `website`, or `import` | you would hope that it explains the way things are written; for dates, it does not (section 1.4.3) |

```python hide-code
print("rows:", len(crm), "| missing emails:", int(crm["email"].isna().sum()), f"({crm['email'].isna().mean():.1%})", "| missing postal codes:", int(crm["postal_code"].isna().sum()), "| with fewer than 5 digits:", int((crm["postal_code"].str.len() < 5).sum()))
def fmt(x):
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", x):
        return "yyyy-mm-dd"
    if re.fullmatch(r"\d{2}/\d{2}/\d{4}", x):
        return "xx/xx/yyyy"
    return "text"
print("birth date formats:", crm["birth_date"].map(fmt).value_counts().to_dict())
print("city spellings:", crm["city"].nunique(), "for 20 cities;", int(crm["city"].str.contains("[؀-ۿ]").sum()), "rows in Arabic")
print("consent:", crm["marketing_consent"].fillna("(empty)").value_counts().to_dict())
print("phone layouts:", crm["phone"].map(lambda x: re.sub(r"\d", "9", x)).nunique(), '| garbled names ("Ã"):', int(crm["last_name"].str.contains("Ã").sum()))
print("entry source:", crm["entry_source"].value_counts().to_dict())
```
<!--output-->
```text
rows: 7140 | missing emails: 231 (3.2%) | missing postal codes: 424 | with fewer than 5 digits: 199
birth date formats: {'xx/xx/yyyy': 4674, 'yyyy-mm-dd': 1749, 'text': 717}
city spellings: 119 for 20 cities; 191 rows in Arabic
consent: {'yes': 2411, '(empty)': 2161, 'Yes': 703, '1': 687, 'Y': 369, 'TRUE': 338, 'YES': 331, 'no': 140}
phone layouts: 5 | garbled names ("Ã"): 213
entry source: {'checkout': 3507, 'website': 2965, 'import': 668}
```

The 119 spellings of 20 cities, the five phone layouts, and the seven ways of writing consent give an idea of what a field filled in by several hands looks like. Note the number of dates written `xx/xx/yyyy`: most of them read "day/month", but **not all of them** (some of the rows, whatever their entry source, are written "month/day", the American way), and that is a trap we will meet in section 1.4.

### The website's export

The platform exports one row per order (`site_orders.csv`) and one row per item (`site_lines.csv`).

| Column | Contents | What you find in it |
|---|---|---|
| `order_ref` | order reference (`WEB-023450`) | repeated when the export is run again |
| `created_at` | date and time | `2025-03-04 14:22:05` (no time zone) until September 14, `2025-09-16T14:22:05Z` (in UTC) afterward |
| `status` | status | `paid`, `PAID`, `Paid`, `cancelled` |
| `customer_email`, `customer_name` | customer | in capitals, with spaces, or `test@example.com` |
| `total`, `currency` | amount and currency | text (`34,92 $`, `195.40`, `1 245,00`), **in cents** since September 15; `USD`, `usd`, `$` |
| `promo_code`, `shipping_mode` | promo code, delivery | empty for "none" |
| (lines) `sku`, `qty`, `unit_price`, `discount_pct` | item, quantity, price, discount | the `sku` is written `P043` for the shop's product 43: you have to remove the `P` and the leading zeros |

```python hide-code
print("orders (export rows):", len(site), "| distinct references:", site["order_ref"].nunique(), "| item lines:", len(site_l))
print("statuses:", site["status"].value_counts().to_dict(), "| currencies:", site["currency"].value_counts().to_dict())
form = site["total"].map(lambda x: "dollar" if "$" in x else ("space" if " " in x else ("point" if "." in x else ("comma" if "," in x else "integer"))))
print("ways of writing the total:", form.value_counts().to_dict(), "| no promo code:", f"{site['promo_code'].isna().mean():.1%}")
```
<!--output-->
```text
orders (export rows): 6259 | distinct references: 6138 | item lines: 13928
statuses: {'paid': 3629, 'PAID': 1537, 'Paid': 907, 'cancelled': 186} | currencies: {'USD': 4987, 'usd': 643, '$': 629}
ways of writing the total: {'integer': 2494, 'point': 1510, 'dollar': 1476, 'comma': 779} | no promo code: 84.2%
```

### The register exports: twelve files, three settings

The register's export is produced every month, but **the software changed its settings twice during the year**. Stacking the twelve files without precautions fails, or gives you scrambled columns.

| Months | Encoding | Separator | Decimal mark | Quantity column | Date | Columns |
|---|---|---|---|---|---|---|
| January to June | `cp1252` (Windows) | `;` | comma | `Qty` | `dd/mm/yyyy` | 8 |
| July to September | UTF-8 with a BOM | `;` | comma | `Quantity` | `dd/mm/yy` | 8 |
| October to December | UTF-8 with a BOM | `,` | point | `Qty` | `dd/mm/yyyy` | 9 (an extra `Discount (%)` column) |

(The BOM, or byte order mark, is an invisible marker that some software puts at the start of a UTF-8 file; section 1.5 comes back to it.) Each file starts with three title lines, repeats its header every sixty lines (the "page break"), ends with a total line, has a few empty amounts and, sometimes, a line repeated because an item was scanned twice.

```python hide-code
settings = {}
for f in files:
    raw = open(f, "rb").read()
    try:
        text = raw.decode("utf-8-sig"); enc = "utf-8"
    except UnicodeDecodeError:
        text = raw.decode("cp1252"); enc = "cp1252"
    file_lines = text.splitlines()
    header = file_lines[3]
    sep = ";" if header.count(";") > header.count(",") else ","
    settings.setdefault((enc, sep, len(header.split(sep))), []).append(os.path.basename(f)[-6:-4])
print("distinct settings:", len(settings))
for k, v in settings.items():
    print(k, "→ months", ", ".join(v))
print("file lines in all:", sum(len(open(f, "rb").read().splitlines()) for f in files))
```
<!--output-->
```text
distinct settings: 3
('cp1252', ';', 8) → months 01, 02, 03, 04, 05, 06
('utf-8', ';', 8) → months 07, 08, 09
('utf-8', ',', 9) → months 10, 11, 12
file lines in all: 12943
```

### The supplier's catalog and the stock spreadsheet

The **supplier's catalog** describes the items by an `F-xxxx` code and a rewritten description (capitals, accents, abbreviations, word order, a few French words: the supplier is foreign). Twelve of the shop's products are missing from it, and 10 of the supplier's items are not sold in the shop. Watch out for a detail inherited from Volume I: **the shop has 120 products but only 60 distinct names**, because each name is carried by two products at different prices. The description alone is therefore not enough to match the two lists: the price will have to help (sections 2.2 and 2.5).

The **stock spreadsheet** is a "handmade" sheet: a title, a line of instructions, a header row, then the categories in merged cells, the products (one per row, with the twelve months in columns), a subtotal per category with a formula, and cells that contain "ND" (no data), a dash, "out", or a number followed by a stray space.

```python hide-code
print("catalog: rows", len(cat), "| family spellings:", cat["family"].nunique(), "for 6 categories | descriptions with spaces around them:", int((cat["description"] != cat["description"].str.strip()).sum()))
print("shop: products", len(prod), "| distinct names:", prod["product_name"].nunique(), "| names carried by two products:", int((prod["product_name"].value_counts() == 2).sum()))
import openpyxl
ws = openpyxl.load_workbook("data/stock_spreadsheet.xlsx")["Stock 2025"]
values = [v for r in ws.iter_rows(min_row=6, min_col=3, max_col=14, values_only=True) for v in r if v is not None]
text = [v for v in values if isinstance(v, str) and not v.startswith("=")]
print("sheet:", ws.dimensions, "| merged cells:", len(ws.merged_cells.ranges), "| data cells (subtotals included):", len(values))
print('  "ND":', text.count("ND"), "| dashes:", text.count("—"), '| "out":', text.count("out"), "| numbers stored as text with a space:", len([v for v in text if v not in ("ND", "—", "out")]))
```
<!--output-->
```text
catalog: rows 118 | family spellings: 12 for 6 categories | descriptions with spaces around them: 19
shop: products 120 | distinct names: 60 | names carried by two products: 60
sheet: A1:N141 | merged cells: 6 | data cells (subtotals included): 1512
  "ND": 49 | dashes: 22 | "out": 120 | numbers stored as text with a space: 131
```

### The customer profiles and the entered amounts

Two small datasets serve the cleaning lessons proper. **`customer_profiles.csv`** gives, for 6,000 customers, the age, the estimated annual income, the number of orders and the spending in 2025, the average satisfaction, and the time spent on the website; three columns have **gaps**, and the gaps do not have the same origin, which changes everything (section 1.1). **`entered_amounts.csv`** takes 6,000 order lines from 2023 and early 2024, into which entry errors have been slipped; chapter 1 teaches you to spot them (section 1.2).

```python hide-code
print("profiles: missing by column:", {c: int(n) for c, n in prof.isna().sum().items() if n})
print("share missing:", {c: round(float(prof[c].isna().mean()), 3) for c in ["annual_income", "spend_2025", "avg_satisfaction"]})
print("entered amounts: rows", len(amt), "| median", round(float(amt["amount"].median()), 2), "| minimum", float(amt["amount"].min()), "| maximum", float(amt["amount"].max()))
```
<!--output-->
```text
profiles: missing by column: {'annual_income': 1039, 'spend_2025': 297, 'avg_satisfaction': 562}
share missing: {'annual_income': 0.173, 'spend_2025': 0.05, 'avg_satisfaction': 0.094}
entered amounts: rows 6000 | median 31.43 | minimum -153.8 | maximum 26070.0
```

## The truth files

For each messy source, the script writes a `truth_*.csv` file that says **what was injected** and what the clean value should have been.

| File | What it contains |
|---|---|
| `truth_crm.csv` | for each row of the CRM, the real customer, the duplicate flag, and the defects injected |
| `truth_identities.csv` | the clean identity of each customer (first name, last name, email) |
| `truth_site.csv` | for each reference in the website's export, the real order, the true total, and the defect |
| `truth_register.csv` | for each line of the register files, the real line in the database and the duplicate flag |
| `truth_products.csv` | for each supplier code, the shop's real product (or -1) |
| `truth_stock.csv` | the true stock of each product in each month |
| `customer_profiles_truth.csv` | the complete values, with no gaps |
| `truth_amounts.csv` | the type of anomaly and the true amount |

> ⚠️ **Pitfall.** These files are **answer keys**, not data: in real life there is no truth file, and the whole point of this volume is to learn to **check without one** (chapter 3). You open them at the end of a study to measure what you got right and wrong, the way you look at the solution of an exercise after working on it. Cleaning that relies on them to decide has not demonstrated anything.

## The working environment

### Python, R, and SQL

The book's calculations are done in **Python** (pandas), in **R** (tidyverse), and in **SQL** (SQLite and DuckDB), as in Volume I. This volume adds libraries specific to data preparation.

| Library | What it is for | Chapters |
|---|---|---|
| `pandas`, `polars` | read, clean, transform | all |
| `rapidfuzz`, `jellyfish` | measure how alike two texts are (edit distance, Jaro-Winkler) | 2.5 |
| `unidecode`, `ftfy` | remove accents; repair text damaged by the wrong encoding | 1.5 |
| `pandera`, `great-expectations` | write quality checks that can be run | 3.5 |
| `openpyxl`, `XlsxWriter` | read and write Excel workbooks | 1, 2, 3 |

```python hide-code
import platform, subprocess
import importlib.metadata as M
print("python", platform.python_version(), "|", ", ".join(f"{p} {M.version(p)}" for p in ["pandas", "numpy", "polars", "openpyxl"]))
print("preparation:", ", ".join(f"{p} {M.version(p)}" for p in ["rapidfuzz", "jellyfish", "Unidecode", "ftfy", "pandera", "great_expectations"]))
print("SQLite", sqlite3.sqlite_version)
print(subprocess.run(["Rscript", "-e", "cat(R.version.string)"], capture_output=True, text=True).stdout.strip())
```
<!--output-->
```text
python 3.13.3 | pandas 3.0.6, numpy 2.5.3, polars 2.0.0, openpyxl 3.1.5
preparation: rapidfuzz 3.14.6, jellyfish 1.2.1, Unidecode 1.4.0, ftfy 6.3.1, pandera 0.34.1, great_expectations 1.24.0
SQLite 3.46.1
R version 4.4.3 (2025-02-28)
```

### The spreadsheet: Excel, LibreOffice, and our mock-ups

The same point of honesty as in Volume I. **Excel is not installed** on the machine that produces this book, but **LibreOffice Calc** is: the book's formulas are **written into workbooks, recalculated by LibreOffice, and compared with the results from pandas**. The names of menus and functions vary with the version and the language of Excel: check in yours. What cannot be run here (Power Query and its M language, real pivot tables, macros) is marked **"not run here"**, with an equivalent calculated in pandas when possible.

### The screenshots

The screen images are not all of the same kind, and the book says so each time in the caption:

- the **mock-ups** are drawn with matplotlib (such as those of Power Query or of a workbook);
- the **real screenshots** are taken from free tools that we run here, with a browser that has no window (for example, an HTML report from Great Expectations);
- **no image is borrowed** from the Internet in this volume, and we do not use screenshots taken from the documentation or the website of a commercial software publisher.

### Regenerating the data and redoing the calculations

The whole `data/` folder is regenerated identically by one script, and the book's calculations are replayed by `make check` (which verifies that every output is unchanged).

```bash noexec
python build/messy_data_a2.py     # regenerates data/ (about ten seconds, fixed seeds)
make check                        # reruns every code block and reports any difference
make pdf                          # rebuilds the book and the workbook as PDFs
```

## Conventions of the volume

- **Currency, cities, channels**: amounts in **\$**; cities "City A" to "City T"; channels `Shop`, `Website`, `Social`.
- **People**: all the names are **invented**; the email addresses use domains reserved for examples (`example.org`, `courier.test`, `mail.example`).
- **Numbers**: the American way in the text (comma for thousands, decimal point); program outputs use the decimal point too. Only the files received may use the European way.
- **Dates**: `yyyy-mm-dd` in the programs; the formats `dd/mm/yyyy` and `mm/dd/yyyy` are those of the files received.
- **Randomness**: every simulation sets its **seed**.
- **Boxes**: 💡 intuition · 📐 formula · 🧪 experiment · ⚠️ pitfall · ✅ key takeaways · 🧭 signpost or optional section · 📒 practice · 📦 data.

> ✅ **Key takeaways.** The volume's sources are **simulated and messy on purpose**: a CRM of 7,140 rows for 6,000 customers, a web export that changes its unit in September, twelve register exports under three settings, a supplier's catalog, a spreadsheet typed by hand, profiles with gaps, and amounts with anomalies. The `truth_*` files are **answer keys**, to be opened only at the end. The Excel formulas are checked with LibreOffice; the screen images are mock-ups or screenshots of free tools.
