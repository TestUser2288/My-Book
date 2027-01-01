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

```text
before September 15: median order 82.93 $ | after: 7808.0
raw revenue by month ($ thousand): {1: 42, 2: 35, 3: 43, 4: 44, 5: 49, 6: 51, 7: 55, 8: 38, 9: 3138, 10: 5781, 11: 6581, 12: 9156}
export rows from September 15 on: 2518 out of 6259
```

From **September 15** on, the platform gives the total **in cents** (the file does not say so, and nobody announced it): a \$78 order becomes `7800`. Before that date, the median order is \$82.93; after it, the median is 7,808, nearly a hundred times more. If we divide the amounts from September 15 on by one hundred, we get sensible orders of magnitude again, but the story does not end there: the file also contains **test orders**, **duplicate orders** (the export was run again after a failure), and **canceled** orders. None of this looks like a technical fault: these are decisions to make.


After converting the cents and removing the 60 test orders and the 121 duplicate export rows, **6,078 orders** remain, worth **\$617,715.45**: exactly what the Volume I database holds for the website in 2025. The number is right, and we know it because we have a truth to compare it with; in real life there is none, which is why we will learn to **check** a result by cross-checking it (chapter 3) rather than against the truth.

One decision remains: among these 6,078 orders, **181 are canceled** (\$17,551.32). Should they count as revenue? It depends on the question: "what customers ordered" (we keep them), "what we collected" (we remove them: \$600,164.13). Neither answer is wrong, and **the number means nothing without its definition**.

![Monthly revenue of the website in 2025, on a logarithmic scale: from September on, the raw curve (orange) climbs up to one hundred times too high because of the change of unit; the corrected curve (blue) follows the season.](figures/ch00-website-unit.png)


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

```text
catalog: rows 118 | family spellings: 12 for 6 categories | descriptions with spaces around them: 19
shop: products 120 | distinct names: 60 | names carried by two products: 60
sheet: A1:N141 | merged cells: 6 | data cells (subtotals included): 1512
  "ND": 49 | dashes: 22 | "out": 120 | numbers stored as text with a space: 131
```

### The customer profiles and the entered amounts

Two small datasets serve the cleaning lessons proper. **`customer_profiles.csv`** gives, for 6,000 customers, the age, the estimated annual income, the number of orders and the spending in 2025, the average satisfaction, and the time spent on the website; three columns have **gaps**, and the gaps do not have the same origin, which changes everything (section 1.1). **`entered_amounts.csv`** takes 6,000 order lines from 2023 and early 2024, into which entry errors have been slipped; chapter 1 teaches you to spot them (section 1.2).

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

```bash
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
