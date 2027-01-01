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


---

# Chapter 1: Data Cleaning

> "Data are never dirty in themselves: they are dirty *for a given question*."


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


## 1.1 Missing values

A missing value is a cell that you expected to find filled. It looks harmless, and yet it is the defect that, when badly handled, **distorts the most results**: rows are deleted without a word, holes are filled with the mean without measuring anything, an absence is mistaken for a zero. This section teaches you to spot missing values, to understand **why** they are missing, and to decide with full knowledge of the facts.

### 1.1.1 Spotting what is missing

Let us open the customer profiles (the file `customer_profiles.csv`) and ask the first question of any quality analysis: **how much is missing, and where?** With pandas, `isna()` returns a table of true/false values, which you only have to sum or average by column.

```python
profile = pd.read_csv(os.path.join(D, "customer_profiles.csv"))
summary = pd.DataFrame({"missing": profile.isna().sum(), "share_%": (profile.isna().mean() * 100).round(1)})
print(summary[summary["missing"] > 0])
```
<!--output-->
```text
                  missing  share_%
annual_income        1039     17.3
spend_2025            297      5.0
avg_satisfaction      562      9.4
```

Three columns out of eight have holes: income for 17.3% of the customers (the owner's number), 2025 spending for 5.0%, and average satisfaction for 9.4%. But these percentages by column do not say **how the holes combine**: is the customer whose income is missing also the one whose satisfaction is missing? Let us count the combinations.

```python
columns = ["annual_income", "spend_2025", "avg_satisfaction"]
combinations = profile[columns].isna().value_counts()
print(combinations.rename("customers").reset_index().to_string(index=False))
print("customers with at least one hole:", int(profile[columns].isna().any(axis=1).sum()))
```
<!--output-->
```text
 annual_income  spend_2025  avg_satisfaction  customers
         False       False             False       4277
          True       False             False        886
         False       False              True        435
         False        True             False        229
          True       False              True        105
          True        True             False         46
         False        True              True         20
          True        True              True          2
customers with at least one hole: 1723
```

Out of 6,000 customers, **4,277 are complete**; 1,723 (28.7%) have at least one hole. This is the number that matters for what follows: if you deleted every incomplete row, you would lose more than one customer in four, even though each column, taken alone, seems to have few holes. The holes **add up** from one column to the next.

![Missing values in the customer profiles: on the left the share by column, on the right the combinations of missing columns.](figures/ch01-missing.png)


> 🧭 **In practice.** Go through this ritual **before any calculation**: count the missing values by column, then by combination. In a spreadsheet, `COUNTBLANK` counts the empty cells; in SQL, `COUNT(*) - COUNT(column)` gives the number of `NULL` values in a column; in R, `colSums(is.na(profile))`. All three say the same thing, each with its own syntax.

### 1.1.2 Absence, zero, and special code

Not all empty cells are alike, and not all "strange" values are holes. Three situations are easily confused.

- **A real absence**: you do not know the value (the income of a customer who did not give it).
- **A zero**: you know the value, and it is zero (a customer who bought nothing spent \$0, not "an unknown amount").
- **A special code**: some software writes `ND`, `-`, `999`, `9999`, or `-1` in place of a hole. Read as a number, this code ruins everything; read as text, it blocks the calculation.

The following table gives the interpretation to keep for a few entries found in the shop's files.

| What you read | What it means | Treatment |
|------------------------------|--------------------------|--------------------------------|
| empty cell in `annual_income` | we do not know | missing (`NaN`) |
| `0` in `spend_2025` | no spending | a true zero, to be kept |
| `ND` in a stock table | no data | missing |
| `out` in a stock table | there is no product left | **zero**, not a missing value |
| `9999` in an amount | filler value written by the software | missing (or an error, section 1.2) |

The customer profiles happen to contain an instructive case. Customers **with no order in 2025** necessarily spent \$0: their spending is not "unknown", it can be **deduced**. Let us check whether the file knows it.

```python
no_order = profile["orders_2025"] == 0
print("customers with no order:", int(no_order.sum()))
print("with spending at 0:", int((profile.loc[no_order, "spend_2025"] == 0).sum()), "| with spending missing:", int(profile.loc[no_order, "spend_2025"].isna().sum()))
```
<!--output-->
```text
customers with no order: 2125
with spending at 0: 2024 | with spending missing: 101
```

Of the 2,125 customers with no order, 2,024 do have a spending of 0, and for **101 the spending is missing**: these 101 holes (out of 297) are not really missing values, and you can **fill them with certainty**. No statistical imputation matches a logical rule: before bringing out a model, look for what can be **deduced**.

```python
deduced_spend = profile["spend_2025"].where(~no_order, 0.0)        # $0 for those who bought nothing
print("spending values still missing after deduction:", int(deduced_spend.isna().sum()))
```
<!--output-->
```text
spending values still missing after deduction: 196
```

> ⚠️ **Pitfall.** Replacing **all** the holes with 0 is a common mistake: it turns an absence of information into information ("this customer spent \$0"), which drags the means down. Conversely, leaving the word `out` or the code `9999` in a numeric column ruins the reading. For each column, write down **what each special value means** before you treat it.

### 1.1.3 Why a value is missing: three mechanisms

Knowing **how much** is missing is not enough. What decides the treatment is **why** it is missing. Statisticians distinguish three mechanisms.

| Mechanism | Definition | Example from the shop |
|--------------------------|------------------------------|------------------------------|
| **MCAR** (*missing completely at random*) | the probability of being missing is the same for everyone | a spending value lost in a technical incident |
| **MAR** (*missing at random*) | it depends on **another, known variable** | income is missing more often among young people |
| **MNAR** (*missing not at random*) | it depends on **the missing value itself** | an unhappy customer does not answer the satisfaction question |

> 💡 **Intuition.** The words "*at random*" are misleading. MAR does not mean "by pure chance": it means that, **once you know** another variable (age, channel), the hole no longer depends on anything else. MNAR is the dreaded case: what is missing is precisely what is different about the empty cells, and nothing you have lets you recover it.

Let us see what the data allow us to say. For each of the three columns, we test whether being missing depends on age or on the acquisition channel, with a chi-square test (tests are covered in detail in Volume III; here the reading is simple: a tiny **p-value** signals a dependence).

```python
from scipy.stats import chi2_contingency
profile["age_class"] = pd.cut(profile["age"], [0, 29, 44, 59, 200], labels=["under 30", "30-44", "45-59", "60 and over"])
for col in ["spend_2025", "annual_income", "avg_satisfaction"]:
    for var in ["age_class", "acquisition_channel"]:
        p = chi2_contingency(pd.crosstab(profile[var], profile[col].isna()))[1]
        print(f"{col:17s} by {var:20s} p = {p:.2g}")
```
<!--output-->
```text
spend_2025        by age_class            p = 0.72
spend_2025        by acquisition_channel  p = 0.53
annual_income     by age_class            p = 7.2e-49
annual_income     by acquisition_channel  p = 1.4e-09
avg_satisfaction  by age_class            p = 0.76
avg_satisfaction  by acquisition_channel  p = 0.36
```

The reading is clear. **Spending** depends neither on age nor on channel (p-values of 0.72 and 0.53: nothing contradicts the idea of a hole made by chance). **Income**, on the other hand, is missing according to age and according to channel, with tiny p-values: the mechanism is not MCAR. The rates speak for themselves.

```python
print((profile.groupby("age_class", observed=True)["annual_income"].apply(lambda s: s.isna().mean() * 100)).round(1).to_string())
print((profile.groupby("acquisition_channel")["annual_income"].apply(lambda s: s.isna().mean() * 100)).round(1).to_string())
```
<!--output-->
```text
age_class
under 30       33.7
30-44          14.1
45-59          14.2
60 and over    13.4
acquisition_channel
Shop       16.4
Social     25.8
Website    15.8
```

Income is missing for **33.7% of the under-30s** against about 14% after that age, and for 25.8% of the customers who came through social media against 16% elsewhere: this is the profile of a **MAR** mechanism, which depends on two variables that we know (and the simulation was indeed built that way).

That leaves satisfaction. The tests find **no** dependence on age or channel (0.76 and 0.36): it looks like a random absence. Yet it is not one, and we can show it because, for once, we have **the truth**.

```python
truth = pd.read_csv(os.path.join(D, "customer_profiles_truth.csv"))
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

The customers whose true satisfaction is 2.5 or less leave their cell empty **nearly five times as often** (37.6%) as the others (around 8%). The hole depends on the value that is missing: this is **MNAR**. Note what this implies: **no test on the observed data could have revealed it**, since the dependence goes through the value that we do not have.

![Three missingness mechanisms: spending is missing at random, income is missing according to age, satisfaction is missing according to its own value.](figures/ch01-mechanisms.png)


> ✅ **Key takeaways.** You can **refute** MCAR with the data (a hole that depends on age). You **cannot prove** MAR against MNAR with the observed data alone: it is a statement about the world, defended with knowledge of the business ("unhappy people do not answer"), not with a test.

### 1.1.4 What a deletion costs

The most natural reaction is to delete the incomplete rows (*listwise deletion*, or *complete cases*). Let us measure what it does, **by comparing with the truth**.

```python
complete = profile.dropna(subset=columns)
print(f"customers kept: {len(complete)} out of {len(profile)} ({len(complete) / len(profile) * 100:.1f}%)")
print("share of under-30s: truth", round((truth["age"] < 30).mean() * 100, 1), "% | complete cases", round((complete["age"] < 30).mean() * 100, 1), "%")
print("mean age: truth", round(truth["age"].mean(), 2), "| complete cases", round(complete["age"].mean(), 2))
```
<!--output-->
```text
customers kept: 4277 out of 6000 (71.3%)
share of under-30s: truth 16.7 % | complete cases 13.4 %
mean age: truth 43.29 | complete cases 44.08
```

We lose 28.7% of the customers, and those who remain are **older**: the share of under-30s goes from 16.7% to 13.4%. This is easy to explain: young people's incomes are missing more often (the MAR mechanism seen above), so they are underrepresented among the complete cases. What is the effect on the indicators themselves?

```python
for col in ["annual_income", "spend_2025", "avg_satisfaction"]:
    print(f"{col:17s} truth {truth[col].mean():10.2f} | observed values {profile[col].mean():10.2f} | complete cases {complete[col].mean():10.2f}")
low = lambda s: (s.dropna() <= 2.5).mean() * 100
print("share of satisfaction ≤ 2.5 (%): truth", round(low(truth["avg_satisfaction"]), 2), "| observed", round(low(profile["avg_satisfaction"]), 2))
```
<!--output-->
```text
annual_income     truth   28321.77 | observed values   28540.66 | complete cases   28462.78
spend_2025        truth     220.79 | observed values     221.47 | complete cases     220.55
avg_satisfaction  truth       3.73 | observed values       3.75 | complete cases       3.75
share of satisfaction ≤ 2.5 (%): truth 4.08 | observed 2.81
```

The lesson is **nuanced**: on the **means** of the observed values, the gap stays modest (+0.8% for income, +0.3% for spending, +0.5% for satisfaction), because in these data income depends little on age, and because missing satisfaction concerns only 9% of the customers. But on the **tail** of the distribution the error is heavy: the share of very unhappy customers is 4.1% in reality and 2.8% in the observed answers, or **nearly a third less**. Leaving these customers out paints **too rosy** a picture, and nobody sees it in the mean.

> ⚠️ **Pitfall.** "The mean hardly moves, so deleting is safe" is faulty reasoning. A mean can stay stable while the makeup of the sample changes (fewer young people) and the tail of the distribution disappears (fewer unhappy customers). Measure **what you are interested in**, not only the mean.

You also lose **precision**: with 4,277 customers instead of 6,000, confidence intervals widen by about 18% (the square root of the ratio of the sample sizes). So deletion is neither neutral nor free.

### 1.1.5 Four options, and how to choose

Faced with a column with holes, you have four strategies.

| Option | Principle | When it fits | Risk |
|--------------------|----------------------|--------------------------|------------------------|
| **Delete** the rows (or the column) | remove what is incomplete | few holes, MCAR mechanism, column not needed for the question | bias if MAR or MNAR, loss of precision |
| **Leave as is** | leave `NaN` and let the tool ignore it | means, counts by group, charts | forgetting that the calculation covers only a subset |
| **Impute** | replace with an estimated value (section 1.6) | a model or a table requires complete values | distorts the spread and the links between variables |
| **Flag** | add a "was missing" column | the absence itself is informative (MNAR plausible) | makes the table heavier; to be interpreted with care |

Tools do not all behave the same way in front of a hole, and this difference is a classic source of disagreement between two numbers. pandas, Excel (`AVERAGE`), and SQL (`AVG`) **ignore** missing values; R returns `NA` as long as you have not explicitly asked it to ignore them.

```r
profile <- read.csv(file.path(Sys.getenv("DATA"), "customer_profiles.csv"))
print(c(without_na_rm = mean(profile$annual_income), with_na_rm = mean(profile$annual_income, na.rm = TRUE)))
```
<!--output-->
```text
without_na_rm    with_na_rm 
           NA      28540.66 
```

The mean of \$28,540.66 is the same as in pandas: the number does not depend on the tool, only the **explicit request** (`na.rm = TRUE`) differs.

> 🧭 **In practice: how to decide.** Ask four questions, in this order. (1) *Can the value be deduced?* (a logical zero, another column): then deduce it. (2) *How much is missing, and by which likely mechanism?* Less than 5%, at random: deleting is defensible; more, or dependent on another variable: avoid it. (3) *What do you want to compute?* A mean by group can live with holes; many models cannot. (4) *Can you say it?* Whatever the choice, **write it down**: "income missing for 17.3% of the customers, ignored in the means".

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 and 1.2, exercises 1.1 to 1.3.


## 1.2 Outliers

An outlier is a value that **stands out**: an amount of \$10,180 for two items at \$50.90, a customer who spends \$3,400 a year when the median customer spends \$98. The instinctive reaction, "it is an error, I will remove it", is exactly what you must keep yourself from doing. This section teaches you to **tell the cases apart**, to compare detection methods, and to choose a treatment.

### 1.2.1 Error, real extreme, or rare case?

Three very different situations give the same impression of a "strange value".

| Situation | Example in the shop | What to do |
|------------------|--------------------------------|--------------------------------|
| **Error** | a shifted decimal point: \$10,180 instead of \$101.80 | correct or set aside, **if you know that it is an error** |
| **Real extreme** | a customer who spends \$3,382 in one year | **keep**: it is true information, often the most valuable |
| **Rare case** | a wave of returns after a defective delivery | keep, but **flag** it; analyze it separately |

> 💡 **Intuition.** A statistical method does not detect *errors*: it detects values that are **far from the others**. Whether the distance comes from a typo or from a very good customer, the formula has no idea. An outlier is a **suspect**, not a culprit: knowledge of the business decides.

### 1.2.2 Three statistical methods

We have 6,000 order lines, from January 2023 to February 2024, whose amounts were typed by hand, and **85 anomalies were injected** into them (decimal point shifted by ×10 or ×100, sign flipped, zero, filler value 9999). Let us load them with their truth, which we will use only to **judge** the methods.

```python
entered = pd.read_csv(os.path.join(D, "entered_amounts.csv"))
entered = entered.merge(pd.read_csv(os.path.join(D, "truth_amounts.csv")), on="line_id")
entered["true_anomaly"] = entered["anomaly"].notna()
print(len(entered), "lines including", int(entered["true_anomaly"].sum()), "injected anomalies")
print(entered["amount"].describe().round(1).to_string())
```
<!--output-->
```text
6000 lines including 85 injected anomalies
count     6000.0
mean        74.7
std        570.0
min       -153.8
25%         17.5
50%         31.4
75%         54.2
max      26070.0
```

The median is \$31.40 and the third quartile \$54.20, but the maximum reaches \$26,070: the standard deviation (\$570) is itself inflated by the anomalies. Let us test three classic methods, measuring for each one how many lines it **flags**, how many of those are **real anomalies** (precision), and how many of the anomalies it **finds** (recall).

```python
def report(name, flag):
    hits = int((flag & entered["true_anomaly"]).sum())
    print(f"{name:34s} flagged {int(flag.sum()):4d} | real {hits:3d} | precision {hits / flag.sum() * 100:5.1f}% | recall {hits / entered['true_anomaly'].sum() * 100:5.1f}%")
m = entered["amount"]
q1, q3 = m.quantile([0.25, 0.75])
report("1.5 × IQR rule", (m < q1 - 1.5 * (q3 - q1)) | (m > q3 + 1.5 * (q3 - q1)))
report("z-score > 3 (mean, std. dev.)", ((m - m.mean()) / m.std()).abs() > 3)
mad = (m - m.median()).abs().median()
report("robust z-score (MAD) > 3.5", (0.6745 * (m - m.median()) / mad).abs() > 3.5)
```
<!--output-->
```text
1.5 × IQR rule                     flagged  412 | real  61 | precision  14.8% | recall  71.8%
z-score > 3 (mean, std. dev.)      flagged   24 | real  24 | precision 100.0% | recall  28.2%
robust z-score (MAD) > 3.5         flagged  324 | real  55 | precision  17.0% | recall  64.7%
```

All three methods go wrong, **each in its own way**.

- **The interquartile range rule** (a value is suspect beyond $Q_3+1.5\,(Q_3-Q_1)$, here \$109, or below $Q_1-1.5\,(Q_3-Q_1)$) flags 412 lines, **351 of which are genuine high amounts** (two or three items, an expensive product): a precision of 14.8%. It finds 72% of the anomalies, but at the price of tedious sorting.
- **The z-score** (the distance to the mean, in standard deviations) flags only 24 lines, **all of them real anomalies**, but finds only 28% of the total: the anomalies **inflate the standard deviation** (\$570 instead of \$41 without them) and set a threshold of \$1,785 that the smaller errors do not reach. This is the **masking** effect: errors hide errors.
- **The robust z-score**, which replaces the mean with the median and the standard deviation with the median absolute deviation (MAD), is not inflated by the anomalies; but since the distribution of the amounts is **heavily skewed** (many small amounts, a few large ones, all legitimate), it too flags hundreds of valid lines.

> 📐 **For those who want the formula.** The robust z-score is $0.6745\,(x-\text{median})/\text{MAD}$, where $\text{MAD}=\text{median}(|x_i-\text{median}|)$; the factor 0.6745 makes it comparable to the usual z-score when the distribution is normal. It is compared with a threshold of 3.5 (the rule of Iglewicz and Hoaglin).

![Amount entered against the expected value (quantity × price): the correct amounts stay in the band from 80% to 100%, the anomalies move away from it.](figures/ch01-outliers.png)


### 1.2.3 Business rules: look at the relationship, not the value

The figure above gives the idea that changes everything: you no longer look at the amount **alone**, but at its **relationship** with the other columns. An amount is not plausible or implausible in itself; it is so **with respect to the quantity and the price**. In the shop, a line is worth quantity × unit price, minus a discount of 0 to 20%: the amount must therefore lie between 80% and 100% of that product (the code allows half a point more on each side, for rounding).

```python
expected = entered["quantity"] * entered["unit_price"]
ratio = entered["amount"] / expected
suspect = ~ratio.between(0.795, 1.005)
report("rule: 80-100% of qty × price", suspect)
```
<!--output-->
```text
rule: 80-100% of qty × price       flagged   85 | real  85 | precision 100.0% | recall 100.0%
```

The rule flags **85 lines, which are exactly the 85 anomalies**. None of the three statistical methods reaches full precision and full recall at the same time, because the rule uses a piece of **business knowledge** (the maximum discount) that the formula does not have. Business rules are the best error detectors, provided you know them and write them down.

| Type of rule | Example | What it detects |
|--------------------------|----------------------------------|--------------------------|
| **Range of values** | a quantity between 1 and 100, a positive amount | flipped sign, zero |
| **Relationship between columns** | amount = quantity × price, with a discount ≤ 20% | shifted decimal point, 9999 |
| **External reference** | the price appears in the catalog | nonexistent product, wrong price |
| **Consistency over time** | return date later than the sale date | swapped dates |

> ✅ **Key takeaways.** Statistical methods serve to **explore** ("where should I look?"), business rules to **decide** ("this is an error"). Start with a statistical exploration; finish with rules that you can defend and replay.

### 1.2.4 What to do with an outlier?

Four actions are possible. The choice depends on what you **know** about the value and on the **question** asked.

| Action | Principle | When |
|----------------------|------------------------------|------------------------------|
| **Correct** | replace with the right value, from a reliable source | a reference table exists |
| **Flag** | add a "suspect" column, without changing anything | you do not know, or you want to keep a trace |
| **Cap** (*winsorize*) | bring extreme values back to a threshold (for example the 99th percentile) | you want a mean less sensitive to extremes, without losing rows |
| **Delete** | remove the row | you are sure that it is an error and that no correction is possible |

Let us measure what each choice does to a total: that of the 6,000 lines, whose true value we know (\$255,631).

```python
true_total = entered["true_amount"].sum()
options = {"leave as is": entered["amount"].sum(),
           "delete the suspect lines": entered.loc[~suspect, "amount"].sum(),
           "replace with qty × price": np.where(suspect, expected, entered["amount"]).sum(),
           "go back to the source amount": entered["true_amount"].sum()}
for name, total in options.items():
    print(f"{name:34s} ${total:10,.0f}  ({(total / true_total - 1) * 100:+6.1f}%)")
```
<!--output-->
```text
leave as is                        $   447,950  ( +75.2%)
delete the suspect lines           $   251,897  (  -1.5%)
replace with qty × price           $   255,711  (  +0.0%)
go back to the source amount       $   255,631  (  +0.0%)
```

Leaving the 85 anomalies in **inflates the total by 75%**: 85 wrong lines out of 6,000 (1.4%) are enough to add three quarters to the revenue. Deleting the suspect lines **underestimates** the total by 1.5% (real sales go out with them). Replacing with quantity × price (that is, assuming no discount) leaves a gap of only 0.03%: it is the right correction **when no source exists**, provided you describe it.

Let us finish with the most expensive trap. Here is the annual spending of our 6,000 customers. What happens if you remove the "outliers" in the sense of the z-score?

```python
spending = pd.read_csv(os.path.join(D, "customer_profiles_truth.csv"))["spend_2025"]
big = (spending - spending.mean()) / spending.std() > 3
print(f"customers more than 3 standard deviations away: {int(big.sum())} ({big.mean() * 100:.1f}%), who make {spending[big].sum() / spending.sum() * 100:.1f}% of revenue")
print("mean:", round(spending.mean(), 1), "->", round(spending[~big].mean(), 1), "| median:", round(spending.median(), 1), "->", round(spending[~big].median(), 1))
print("mean after capping at the 99th percentile ( $", round(spending.quantile(0.99)), "):", round(spending.clip(upper=spending.quantile(0.99)).mean(), 1))
```
<!--output-->
```text
customers more than 3 standard deviations away: 126 (2.1%), who make 14.6% of revenue
mean: 220.8 -> 192.5 | median: 98.5 -> 91.2
mean after capping at the 99th percentile ( $ 1452 ): 217.3
```

These 126 "outliers" are **the shop's best customers**: 2.1% of the customers, 14.6% of revenue. Removing them drops average spending from \$220.80 to \$192.50 (−13%) and would make the owner believe that her customers spend less than they do. Capping at the 99th percentile (\$1,452) keeps all the customers and moves the mean by only 1.6%: a reasonable option when you want a stable mean **without denying that big customers exist**.

> ⚠️ **Pitfall.** Never delete a value **because it is an outlier**, but because you **know** that it is wrong. A true extreme value tells the most interesting part of the story: a big customer, a big order, an incident. If you remove it, write it down ("126 customers more than 3 standard deviations away removed, 14.6% of revenue") and show the result with and without.

> 📒 **Practice.** Workbook, chapter 1: application 1.3, exercises 1.4 and 1.5.


## 1.3 Duplicates

A duplicate is one and the same fact recorded twice: an order exported in double, an item scanned twice, a customer entered under two spellings. It inflates the totals (revenue, number of customers), and it goes unnoticed, since a duplicated row looks like any ordinary row. This section teaches you to **define** duplicates, to **spot** them even when they are not identical, and to decide **which one to keep**.

### 1.3.1 Exact or fuzzy, natural key or surrogate key

An **exact** duplicate is a row identical, character for character, to another one. A **fuzzy** duplicate refers to the same reality written differently: "Mirela Dorvane" and "MIRELA DORVANE", "Mirela" and "M.". To know whether two rows are alike *enough*, you must first decide **what identifies** a record: its **key**.

- A **surrogate key** is a number assigned by the system (`crm_id`, `order_ref`). It is unique **by construction**... and therefore useless for detecting a customer entered twice: two entries of the same customer receive two different numbers.
- A **natural key** is a property of the real world that identifies the thing: a customer's email, the pair (ticket, product) of a register line. It is unique only **if the world is willing**.

pandas offers `duplicated()` (which marks the repeated rows) and `drop_duplicates()` (which removes them). The two arguments to know are `subset` (the columns that form the key) and `keep` (keep the first occurrence, the last one, or none). Let us apply them to the CRM's customer file: 7,140 rows for 6,000 customers.

```python
crm = pd.read_csv(os.path.join(D, "crm_customers.csv"), dtype=str)
without_id = crm.drop(columns="crm_id")
print("rows:", len(crm), "| exact duplicates (leaving out the surrogate key):", int(without_id.duplicated().sum()))
print(crm[without_id.duplicated(keep=False)][["first_name", "last_name", "email"]].drop_duplicates().to_string(index=False))
```
<!--output-->
```text
rows: 7140 | exact duplicates (leaving out the surrogate key): 139
first_name last_name            email
      Test      TEST test@example.com
```

There are 139 exact duplicates, and they are all **test rows** ("Test TEST", address `test@example.com`): 140 identical rows (the first one and its 139 copies) that must be set aside, but that are not customers. The CRM's real duplicates are **fuzzy**: looking for them with `duplicated()` over all the columns finds nothing. Let us take a natural key, the email, normalized (no spaces, no capitals).

```python
crm["email_key"] = crm["email"].str.strip().str.lower()
real = crm[crm["email_key"].notna() & (crm["email_key"] != "test@example.com")].copy()
email_duplicates = real.duplicated("email_key", keep="first")
print("rows with a usable email:", len(real), "| marked as duplicates by the normalized email:", int(email_duplicates.sum()))
```
<!--output-->
```text
rows with a usable email: 6769 | marked as duplicates by the normalized email: 677
```

The normalized email marks 677 rows as duplicates. How many **really** are? This is where the truth, which we do not have in real life, lets us judge the key.

```python
true_crm = pd.read_csv(os.path.join(D, "truth_crm.csv"))
real["crm_id"] = real["crm_id"].astype(int)
real = real.merge(true_crm[["crm_id", "customer_id"]], on="crm_id")
first = real.groupby("email_key")["customer_id"].transform("first")
wrongly = email_duplicates.values & (real["customer_id"] != first).values
print("wrongly marked (two different customers, same email):", int(wrongly.sum()))
actual = true_crm.loc[true_crm["customer_id"] > 0, "customer_id"]
print("real duplicates in the file (without the test rows):", int(actual.duplicated().sum()), "| found by the email:", int(email_duplicates.sum() - wrongly.sum()))
```
<!--output-->
```text
wrongly marked (two different customers, same email): 3
real duplicates in the file (without the test rows): 1000 | found by the email: 674
```

The record of this key: **674 real duplicates found out of 1,000** (a recall of 67%), **3 false alarms** (a precision of 99.6%). Two lessons. First, a natural key is never perfect: here, some different people were given the same address (they have the same name), and a third of the duplicates escape the email because theirs is missing or badly written. Second, no single key is enough: you **combine several** (email, then name and birth date, then phone), or you move on to **fuzzy matching**, the subject of section 2.5 in the next chapter.

> ⚠️ **Pitfall.** Removing duplicates over **all** the columns removes only the perfect copies. Removing them on a key that is **too loose** (the last name alone) merges different people. In both cases you go wrong without seeing it: always measure the number of rows removed, and look at a sample of them.

### 1.3.2 Export duplicates from the web platform

The shop's website exports its orders to `site_orders.csv`. An export that is launched again after an incident sometimes writes the same orders a second time: here is what that gives, and what it costs. We look only at January to August, before September's change of unit (section 1.4.2), so that the amounts can be compared.

```python
site = pd.read_csv(os.path.join(D, "site_orders.csv"), dtype=str)
print("rows:", len(site), "| distinct orders:", site["order_ref"].nunique(), "| strictly identical rows:", int(site.duplicated().sum()))
before = site[site["created_at"] < "2025-09-01"].copy()
before["total_n"] = before["total"].str.replace("$", "", regex=False).str.replace(" ", "", regex=False).str.replace(",", ".", regex=False).astype(float)
```
<!--output-->
```text
rows: 6259 | distinct orders: 6138 | strictly identical rows: 121
```

There are 121 rows too many: all the repeated rows are **exact copies**, easy to remove. But **two other types of rows must not count** in revenue: the test orders (address `test@example.com`) and the canceled orders (status `cancelled`; the other orders are marked paid, written `paid`, `Paid`, or `PAID`, so the case has to be normalized). Let us chain the three filters, counting at each step.

```python
a = before.drop_duplicates("order_ref")
b = a[~a["customer_email"].str.strip().str.lower().eq("test@example.com")]
c = b[b["status"].str.lower() != "cancelled"]
for name, t in [("raw rows", before), ("without export duplicates", a), ("without test orders", b), ("without canceled orders", c)]:
    print(f"{name:26s} {len(t):5,d} orders ${t['total_n'].sum():12,.2f}")
```
<!--output-->
```text
raw rows                   3,493 orders $  358,029.54
without export duplicates  3,431 orders $  350,778.16
without test orders        3,397 orders $  350,744.16
without canceled orders    3,295 orders $  340,260.31
```

From January to August, the raw total is \$358,029.54 for 3,493 rows. The duplicates inflate the count by 62 (1.8%) and the amount by \$7,251.38 (2.1%), the test orders add \$34, and the canceled orders another \$10,484 (3.1%). In all, **raw revenue overestimates the true figure by 5.2%**. The ultimate check is the truth: the valid orders are exactly 3,295, for \$340,260.31, just as the chain of three filters says.

```python
ts = pd.read_csv(os.path.join(D, "truth_site.csv"))
dates = site.drop_duplicates("order_ref").set_index("order_ref")["created_at"]
ts = ts[ts["defect"].isna() & (ts["order_ref"].map(dates) < "2025-09-01")]
print("truth:", f"{len(ts):,}", "valid orders,", f"${ts['true_total'].sum():,.2f}")
```
<!--output-->
```text
truth: 3,295 valid orders, $340,260.31
```

Remember the **method**: three filters, applied in an explicit order, each one with its count. This is what lets you answer the question "where does the difference between my number and the website's come from?".

### 1.3.3 Scan duplicates at the register: when the copy may be legitimate

The shop's cash register raises a subtler problem. When a cashier scans the same item twice by mistake, you get two identical lines on the same ticket. But **a customer may also buy the same item twice**: two identical, legitimate lines. Nothing in the file tells the two cases apart. Let us read the twelve files (the function `read_register`, which absorbs their different formats, is written in 1.4.6) and look for the identical lines.

```python
reg = pd.concat([C.read_register(f)[0] for f in sorted(glob.glob(os.path.join(D, "register", "*.csv")))], ignore_index=True)
reg["item"] = reg["item"].str.lower()
identical = reg.duplicated(["ticket", "item", "quantity", "unit_price", "amount"], keep="first")
print("lines in the files:", len(reg), "| lines identical to an earlier one:", int(identical.sum()))
```
<!--output-->
```text
lines in the files: 12678 | lines identical to an earlier one: 163
```

163 lines are identical to an earlier line of the same ticket. Should they all be removed? To decide, you need a **reference**: the shop's database does know what each ticket contains. We match each register line with a line of the database, using a key (ticket, item, quantity, price) completed with a **rank**: the first line "Throw, 1, \$22.56" of a ticket corresponds to the first one in the database, the second to the second, and so on. A register line **without a match** is a line too many.

```python
products = pd.read_csv(os.path.join(D, "products.csv"))[["product_id", "product_name"]]
base = pd.read_csv(os.path.join(D, "order_lines.csv")).merge(pd.read_csv(os.path.join(D, "orders.csv"))[["order_id", "channel", "order_date"]], on="order_id").merge(products, on="product_id")
base = base[(base["channel"] == "Shop") & (base["order_date"] >= "2025-01-01")].copy()
base["item"] = base["product_name"].str.lower()
key = ["order_id", "item", "quantity", "unit_price"]
for t in (reg, base):
    t["rank"] = t.groupby(key).cumcount()
matched = reg.merge(base[key + ["rank", "amount"]].rename(columns={"amount": "base_amount"}), on=key + ["rank"], how="left", indicator=True)
extra = matched["_merge"] == "left_only"
print("lines in the database:", len(base), "| register lines without a match:", int(extra.sum()))
```
<!--output-->
```text
lines in the database: 12611 | register lines without a match: 67
```

The database has 12,611 lines for the same tickets: there are **67 lines too many**, not 163. The **96 other "identical" lines** are real sales of two units of the same item. Let us measure the mistake that removing duplicates without a reference would make.

```python
usd = lambda x: f"${x:,.2f}"
print("with the reference:   ", int(extra.sum()), "lines removed, amount", usd(matched.loc[extra, "amount"].sum()))
print("without the reference:", int(identical.sum()), "lines removed, amount", usd(reg.loc[identical, "amount"].sum()))
```
<!--output-->
```text
with the reference:    67 lines removed, amount $3,126.29
without the reference: 163 lines removed, amount $7,576.01
```

With the reference, you remove exactly 67 lines (\$3,126.29). Without it, you remove 163 (\$7,576.01): **\$4,449.72 of real sales** would have disappeared. Reconciliation (chapter 3) generalizes this idea: a duplicate is proven against an **independent source**.

> 🧪 **Remark.** The last line of each monthly register file contains a **total**. The sum of these twelve totals (\$560,973.91) is **exactly** the database's revenue for these tickets: the register was right, and it is the export that lost some amounts and added duplicates (section 1.4.6). A displayed total is an excellent checkpoint, well worth keeping.

### 1.3.4 Which record to keep?

Once the duplicates are identified, you must keep **one**. Four criteria are common.

| Criterion | Principle | Suitable when |
|------------------------|------------------------------|------------------------------|
| **The most recent** | keep the last entry | the data change (address, phone) |
| **The most complete** | keep the row with the fewest holes | the copies differ in what they contain |
| **The most reliable source** | keep the record of the system of reference | one source is authoritative (the register software rather than the spreadsheet) |
| **The merge** | keep, column by column, the first value filled in | each copy has useful pieces |

Let us look at a pair from the CRM, found by the normalized email: records 3921 and 3922.

```python
pair = real[real["crm_id"].isin([3921, 3922])].sort_values("crm_id")[["crm_id", "first_name", "last_name", "city", "postal_code", "birth_date"]]
print(pair.to_string(index=False))
```
<!--output-->
```text
 crm_id first_name last_name   city postal_code birth_date
   3921     Ardare  Brentier  Cty A         NaN 05/02/1960
   3922     ARDARE  BRENTIER City A       01601 1960-05-02
```

The two rows describe the same person. The first has a typo in the city ("Cty A") and no postal code; the second has everything, but the name in capitals. The birth dates are not written in the same way: the second, `1960-05-02`, is May 2, 1960 without any doubt, and it reveals that the first, `05/02/1960`, was typed American style, month first, in a file that is supposed to put the day first (section 1.4.3 comes back to this trap). Keeping **the most complete row** and filling its holes with the other one gives the best record. In pandas, `groupby(...).first()` does exactly that: it takes, column by column, the first **non-empty** value.

```python
real["missing"] = real.isna().sum(axis=1)
merged = real.sort_values(["email_key", "missing"]).groupby("email_key", as_index=False).first()
print("rows before:", len(real), "| after merging by email:", len(merged))
print("postal codes missing before:", int(real["postal_code"].isna().sum()), "| after:", int(merged["postal_code"].isna().sum()))
```
<!--output-->
```text
rows before: 6769 | after merging by email: 6092
postal codes missing before: 408 | after: 328
```

We go from 6,769 rows to 6,092 records, and the number of missing postal codes from 408 to 328: **80 fewer holes**, because the code missing from one copy was almost always present in another. Two cautions. Three of these merges join two different customers (the three false alarms above): before merging for good, you would also require a similar name or birth date. And the 231 rows without an email are not merged (they escape this key): they will be matched in another way in the next chapter (section 2.5).

> ✅ **Key takeaways.** Dealing with duplicates takes **four acts**: (1) define the key; (2) spot the duplicates, **measuring** what is found and what is wrongly flagged; (3) choose the record to keep; (4) **log** what you removed (keep a table of the rows set aside, with the reason). A total that changes after duplicates are removed must be explainable line by line.

> 📒 **Practice.** Workbook, chapter 1: application 1.4, exercises 1.6 and 1.7.


## 1.4 Inconsistencies and format errors

Here is the last family of defects, and the most varied: everything that is *written* correctly... in a format other than the one you expected. A number that contains a currency symbol, a unit that changes without warning, a date that can be read in two ways, a city written in six ways, software that changes the format of its exports from one month to the next. These defects do not show in a table of counts; you have to go and **look at the values**.

### 1.4.1 Types: read as text first, convert explicitly

A CSV file contains nothing but text: it is the reading software that **guesses** the types. This guess is the first source of surprises. The website's export, for example, writes the order totals in three different ways. Let us read it **without guessing anything** (`dtype=str`), then ask pandas what it can convert directly.

```python
site = pd.read_csv(os.path.join(D, "site_orders.csv"), dtype=str)
direct = pd.to_numeric(site["total"], errors="coerce")
print("amounts converted directly:", int(direct.notna().sum()), "out of", len(site))
print("examples of amounts that resist:", site.loc[direct.isna(), "total"].head(4).tolist())
```
<!--output-->
```text
amounts converted directly: 4004 out of 6259
examples of amounts that resist: ['34,92 $', '63,66 $', '195,40 $', '81,07 $']
```

Only 4,004 totals out of 6,259 convert as they are: the others carry a "\$" symbol, a decimal comma, or a space between thousands ("1 245,00", the European way of writing 1,245.00). They are not wrong, they are **written for humans**. Let us write a small conversion function, and **check** that no value escapes it. It treats every comma as a decimal comma: that is right for this file, and wrong for an American one, where "1,245" would silently become 1.245. Look at the values before choosing the rule.

```python
def number(text):
    """"1 245,00 $" -> 1245.0; "45.9" -> 45.9"""
    return float(text.replace("$", "").replace(" ", "").replace(",", ".").strip())
site["total_n"] = site["total"].map(number)
print(site["total_n"].describe().round(1).to_string())
```
<!--output-->
```text
count     6259.0
mean      3996.3
std       6926.6
min          1.0
25%         68.9
50%        170.6
75%       5954.0
max      62883.0
```

No conversion error, but **this summary is suspicious**: a median order of \$171, when the third quartile is \$5,954 and the maximum \$62,883? The shop does not sell \$60,000 orders. The conversion succeeded technically; what remains is a defect of **unit**, which the next section tracks down.

> ⚠️ **Pitfall.** Two type errors are especially costly. **Identifiers read as numbers**: the postal code `01601` becomes `1601.0` (the leading zero disappears, and the column turns into decimal numbers if it has holes). **Dates read as text**: alphabetical sorting puts "10/03/2025" before "2/03/2025", whichever way you read them. Identifiers are read as **text**; dates are **converted explicitly, with a format**.

```python
default_crm = pd.read_csv(os.path.join(D, "crm_customers.csv"))
zero = pd.read_csv(os.path.join(D, "crm_customers.csv"), dtype=str)["postal_code"].str.startswith("0", na=False)
print("guessed type:", default_crm["postal_code"].dtype, "| codes starting with 0 read this way:", default_crm.loc[zero, "postal_code"].head(3).tolist())
```
<!--output-->
```text
guessed type: float64 | codes starting with 0 read this way: [5723.0, 9321.0, 5723.0]
```

### 1.4.2 Mixed units: the September change

Let us go back to the suspicious summary. A unit that changes **in the middle** of a file is detected by looking at the number **over time**. Let us compute, month by month, the median amount of a website order.

```python
site["dt"] = pd.to_datetime(site["created_at"].str.replace("Z", "", regex=False), format="mixed")
site["month"] = site["dt"].dt.strftime("%Y-%m")
print(site.groupby("month")["total_n"].median().round(0).rename_axis(None).to_string())
```
<!--output-->
```text
2025-01      74.0
2025-02      82.0
2025-03      84.0
2025-04      77.0
2025-05      80.0
2025-06      86.0
2025-07      90.0
2025-08      86.0
2025-09    1641.0
2025-10    8396.0
2025-11    7087.0
2025-12    7808.0
```

From January to August, the median order is between \$74 and \$90. In September it leaps to \$1,641, then moves between \$7,000 and \$8,400 until December: a factor of **nearly one hundred**. September is a "transition" month, with a median in between: this points to a change **in the middle of the month**. Let us look for the exact day.

```python
daily = site.set_index("dt")["total_n"].resample("D").median()
for day, value in daily["2025-09-12":"2025-09-17"].items():
    print(day.date(), round(value))
```
<!--output-->
```text
2025-09-12 97
2025-09-13 79
2025-09-14 49
2025-09-15 11676
2025-09-16 6979
2025-09-17 4419
```

The break is sharp: **on September 15**, the amount of an order is multiplied by roughly one hundred. The platform started exporting the totals **in cents**, without anyone announcing it. This kind of error is the most dangerous of all: no value is invalid in itself, a check such as "the amount is positive" stays silent, and the website's annual sum (more than 25 million) is wrong by a factor of forty.

![Median amount of a website order, by month, before and after correcting the unit (logarithmic scale).](figures/ch01-unit.png)

To correct it, we divide by one hundred **from the date of the break onward**, then we check. Three clues justify the correction: the break has a date, its ratio is one hundred, and it affects **all** the rows from September 15 on.

```python
site["corrected_total"] = np.where(site["dt"] >= "2025-09-15", site["total_n"] / 100, site["total_n"])
site_truth = pd.read_csv(os.path.join(D, "truth_site.csv")).drop_duplicates("order_ref")
checked = site.merge(site_truth[site_truth["defect"] != "test"], on="order_ref")
print("rows compared with the truth:", len(checked), "| largest gap: $", round((checked["corrected_total"] - checked["true_total"]).abs().max(), 2))
```
<!--output-->
```text
rows compared with the truth: 6199 | largest gap: $ 0.0
```

Over the 6,199 comparable rows (everything except the test orders), the largest gap is **\$0.00**: the correction recovers the original amounts exactly. Now let us go back to the website's revenue, applying in order the corrections seen since 1.3: duplicates, tests, canceled orders, unit.

```python
clean = site.drop_duplicates("order_ref")
clean = clean[~clean["customer_email"].str.strip().str.lower().eq("test@example.com") & (clean["status"].str.lower() != "cancelled")]
valid = site_truth[site_truth["defect"].isna()]
print("clean revenue:", f"${clean['corrected_total'].sum():,.2f}", "over", f"{len(clean):,}", "orders | truth:", f"${valid['true_total'].sum():,.2f}", "over", f"{len(valid):,}")
```
<!--output-->
```text
clean revenue: $600,164.13 over 5,897 orders | truth: $600,164.13 over 5,897
```

After the four corrections, the website's revenue is **\$600,164.13 over 5,897 orders**, **identical** to the truth, whereas the raw sum exceeded 25 million: a factor of forty.


> ✅ **Key takeaways.** To detect a change of unit or format: (1) **look at the distribution over time** (median by month or by day); (2) look for a **dated break** and a **simple ratio** (100, 1,000, or 1.2 for a 20% sales tax); (3) correct **from the date onward**, never "wherever the value is large"; (4) **check** with an independent source. And warn the team that runs the platform: the error will happen again.

### 1.4.3 Ambiguous dates: day/month or month/day?

Dates are the minefield of formats. In the CRM, birth dates are written in three forms: `1960-05-02` (year-month-day, no ambiguity), `2 May 1960` (the month in words, no ambiguity either), and `05/02/1960`, which is **ambiguous**. An American reader sees May 2 at once; but this CRM was set up with European settings, where the same characters mean February 5. Which one is it? Let us see what the values themselves can tell us.

```python
crm = pd.read_csv(os.path.join(D, "crm_customers.csv"), dtype=str)
crm["crm_id"] = crm["crm_id"].astype(int)
crm = crm.merge(pd.read_csv(os.path.join(D, "truth_crm.csv")), on="crm_id")
crm = crm[crm["customer_id"] > 0].copy()                      # set aside the 140 test rows
slash = crm["birth_date"].str.fullmatch(r"\d\d/\d\d/\d{4}")
field1, field2 = (pd.to_numeric(crm.loc[slash, "birth_date"].str[a:b]) for a, b in ((0, 2), (3, 5)))
print("dates with a '/':", int(slash.sum()), "out of", len(crm))
print("day/month for certain (1st field > 12):", int((field1 > 12).sum()), "| month/day for certain (2nd field > 12):", int((field2 > 12).sum()), "| ambiguous:", int(((field1 <= 12) & (field2 <= 12)).sum()))
```
<!--output-->
```text
dates with a '/': 4534 out of 7000
day/month for certain (1st field > 12): 2083 | month/day for certain (2nd field > 12): 634 | ambiguous: 1829
```

Of the 4,534 dates with a "/", 2,083 can **only** be day/month (the first number is greater than 12), 634 **only** month/day (the second is greater than 12), and **1,829 are ambiguous**. (The three counts exceed the total by 12: the impossible date "15/13/1990", which appears 12 times, is in both of the first two.) So part of the CRM was typed American style, in a system set up the European way, and nothing in the file says so. Can another column help? Let us see whether the entry source (checkout, website, import) explains the format, **using the truth** to know which rows are really American.

```python
american = crm["defects"].fillna("").str.contains("us_format")
print((american.groupby(crm["entry_source"]).mean() * 100).round(1).to_string())
wrong_ambiguous = american[slash] & (field1 <= 12) & (field2 <= 12) & (field1 != field2)
print("American dates wrongly read as day/month, with no visible error:", int(wrong_ambiguous.sum()), "out of", len(crm), "rows")
```
<!--output-->
```text
entry_source
checkout    14.8
import      15.9
website     15.0
American dates wrongly read as day/month, with no visible error: 398 out of 7000 rows
```

The share of American-style dates is the same (about 15%) whatever the source: **no column settles the question**. If you assume "day/month" everywhere, the American dates whose second number is greater than 12 become impossible ("05/27/1970" gives a month 27) and are detected; those whose two numbers are both 12 or less are read **without an error... but wrongly**. There are **398** of them, or 5.7% of the 7,000 rows: about one birth date in eighteen is wrong, without the slightest error message. And an American analyst who assumed "month/day" everywhere, out of habit, would do worse still: day/month is the majority here.

> 💡 **Intuition.** An ambiguous date is not a defect of the data, it is a defect of **the information**: the format was not passed on. It is settled at the source (ask the department that typed the data, require the ISO format `YYYY-MM-DD` in exports), not by an algorithm. The algorithm can only **measure** the risk: how many rows cannot be decided?

A defensible choice is to read as day/month (the majority hypothesis: more than three quarters of the dates that are certain are written that way), to **switch** to month/day when the month would be impossible, and to **flag** the risk for the ambiguous dates.

```python
def read_birth(s):
    if re.fullmatch(r"\d\d/\d\d/\d{4}", s) and int(s[3:5]) > 12:       # 2nd field impossible as a month: it is mm/dd
        return C.mixed_date(s, american=True)
    return C.mixed_date(s)                                             # otherwise dd/mm (a bet, risky if ambiguous)
crm["birth"] = crm["birth_date"].map(read_birth)
print("unreadable dates (NaT):", int(crm["birth"].isna().sum()), "| read:", int(crm["birth"].notna().sum()))
```
<!--output-->
```text
unreadable dates (NaT): 44 | read: 6956
```

This leaves 44 **unreadable** dates (February 31, "00/00/0000", month 13): they cannot be corrected, they are **flagged**. These are real typing errors, which section 1.4.5 will handle with consistency rules.

> ⚠️ **Pitfall.** A reading that "works" is not a correct reading. By default, `pd.to_datetime("05/02/1960")` reads month/day; `dayfirst=True` reads day/month; in both cases, **no error is raised**. Always write the **expected format** (`format="%d/%m/%Y"` here, `format="%m/%d/%Y"` for an American file): it fails loudly on what it cannot understand, which is precisely what you want.

### 1.4.4 Categories written in six ways

A categorical column (the city, the channel, the consent) should contain only a handful of values. Free typing produces dozens. How many distinct spellings of the city name are there in the CRM?

```python
print("distinct spellings of the city:", crm["city"].nunique())
print(crm["city"].value_counts().head(6).to_string())
```
<!--output-->
```text
distinct spellings of the city: 119
city
City A    618
City B    507
City C    440
City D    391
City E    331
City F    261
```

There are 119 spellings for 20 cities. The most frequent ones are clean; the long tail contains **capitals** ("CITY A"), **lowercase** ("city a"), **typos** ("Cty A"), a **final period** ("City A."), and, for about 2.7% of the rows, **Arabic** ("المدينة أ": "city A"). Let us look at the spellings of City A.

```python
print(sorted(crm.loc[crm["city"].str.strip().str.lower().str.rstrip(".").isin(["city a", "cty a"]) | crm["city"].str.endswith("أ"), "city"].unique()))
```
<!--output-->
```text
['CITY A', 'City A', 'City A.', 'Cty A', 'city a', 'المدينة أ']
```

Six spellings for a single city. The method is always the same: a **normalization function** (remove the spaces and the period, fix the case, correct the known typo, translate the Arabic) and, above all, a **lookup table** kept with the process, so that you know where each value comes from.

```python
def clean_city(s):
    s = s.strip()
    if s.startswith("المدينة"):                                  # Arabic: "المدينة أ" = "city A"
        return "City " + chr(65 + C.AR.index(s.split()[-1]))
    return C.normalize_city(s)
crm["clean_city"] = crm["city"].map(clean_city)
lookup = crm.groupby(["clean_city", "city"]).size().rename("rows").reset_index()
print("distinct spellings after cleaning:", crm["clean_city"].nunique(), "| rows in the lookup table:", len(lookup))
```
<!--output-->
```text
distinct spellings after cleaning: 20 | rows in the lookup table: 119
```

We go from 119 values to 20, with a 119-row table that documents each substitution. What remains is to **check**: is the cleaned city really the customer's city?

```python
true_city = crm.merge(pd.read_csv(os.path.join(D, "customers.csv"))[["customer_id", "city"]].rename(columns={"city": "city_true"}), on="customer_id")
print("cleaned cities identical to the truth:", round((true_city["clean_city"] == true_city["city_true"]).mean() * 100, 1), "% of", len(true_city), "rows")
```
<!--output-->
```text
cleaned cities identical to the truth: 100.0 % of 7000 rows
```

Marketing consent is another example, and a more delicate one: seven ways of writing it (`yes`, `Yes`, `YES`, `Y`, `1`, `TRUE`, empty).

```python
consent = {"yes": True, "y": True, "1": True, "true": True, "no": False}
crm["clean_consent"] = crm["marketing_consent"].str.strip().str.lower().map(consent)
print(crm["clean_consent"].value_counts(dropna=False).to_string())
```
<!--output-->
```text
clean_consent
True    4839
NaN     2161
```

Among the 7,000 rows, 4,839 express consent; **2,161 are empty**. The important point: an empty cell is **not a "no"**. It is not a "yes" either. It is the absence of an answer, treated as a **missing value**, with a concrete consequence: without explicit consent, no promotional message is sent (chapter 5, on privacy). The value `False` does not appear in these rows: the only "no" values in the original file are in the test rows.

### 1.4.5 Consistency rules between columns

A value can be correct **on its own** and absurd **next to another one**, such as a signup date earlier than the birth date. Other rules concern the form of a single value: a postal code with four digits, an email address without an at sign. These **consistency rules** are written as small logical expressions; you count the rows that break them.

```python
signup = pd.to_datetime(crm["signup_date"], format="%d/%m/%Y")
readable = crm["birth"].notna()
rules = {"readable birth date": readable,
         "birth between 1920 and 2010 (among the readable)": ~readable | crm["birth"].between("1920-01-01", "2010-12-31"),
         "signup after birth": ~readable | (signup >= crm["birth"]),
         "5-digit postal code (when filled in)": crm["postal_code"].isna() | crm["postal_code"].str.fullmatch(r"\d{5}"),
         "email of valid form (when filled in)": crm["email"].isna() | crm["email"].str.fullmatch(r"(?!.*\.\.)[\w.+-]+@[\w-]+\.[\w.]+")}
for name, ok in rules.items():
    print(f"{name:50s} {int((~ok).sum()):4d} rows break the rule")
```
<!--output-->
```text
readable birth date                                  44 rows break the rule
birth between 1920 and 2010 (among the readable)     24 rows break the rule
signup after birth                                   11 rows break the rule
5-digit postal code (when filled in)                199 rows break the rule
email of valid form (when filled in)                 95 rows break the rule
```

Each rule counts its violations, and each count can be **checked** against the truth: the 44 unreadable dates and the 24 dates outside 1920-2010 make **68 impossible dates**, exactly the number injected. The 199 postal codes with four digits are those that lost their leading zero (you **repair** them by padding on the left: `.str.zfill(5)`), and the 95 invalid addresses come from double at signs or consecutive dots (a regular expression that is too permissive lets the latter through: here they are explicitly forbidden with `(?!.*\.\.)`). As for the 11 violations of the rule "signup after birth", they are the birth dates set in 2030.

```python
repaired_code = crm["postal_code"].str.zfill(5)
print("5-digit postal codes after repair:", int(repaired_code.str.fullmatch(r"\d{5}").sum()), "out of", int(repaired_code.notna().sum()), "filled in")
```
<!--output-->
```text
5-digit postal codes after repair: 6576 out of 6576 filled in
```

> 🧭 **In practice.** Write your rules **in a table** (name, formula, number of violations, decision) and replay it with each new delivery of data. This is the beginning of a quality check (chapter 3). And tell apart **what can be repaired** (a lost zero), **what must be flagged** (an impossible date), and **what must be asked**: how many customers were under 18 when they signed up? Does the shop accept minors? A business rule that you **made up** is worth less than a question put to the owner.

### 1.4.6 When the schema changes from one file to the next

The cash register software sends one file a month. It looks the same from one month to the next; it is not. Let us look at the header and the first line of three months.

```python
for month in ("01", "07", "10"):
    raw = open(os.path.join(D, "register", f"register_2025-{month}.csv"), "rb").read()
    text = (raw.decode("cp1252") if month == "01" else raw.decode("utf-8-sig")).splitlines()
    print(month, "|", text[3][:78], "\n   |", text[4][:78])
```
<!--output-->
```text
01 | Ticket no.;Date;Time;Item;Category;Qty;Unit price;Amount 
   | T23468;01/01/2025;11:18;Skillet matte;Cookware;1;40,07;40,07
07 | Ticket no.;Date;Time;Item;Category;Quantity;Unit price;Amount 
   | T29050;01/07/25;10:59;Planter modern;Garden;1;51,40;51,40
10 | Ticket,Date,Time,Item,Category,Qty,Unit price,Discount (%),Amount 
   | "T31901","01/10/2025","10:05","Planter modern","Garden","3","51.40","0","154.2
```

The three months have **three formats**: `cp1252` encoding, then UTF-8 (an encoding is the code that turns bytes into characters, see 1.5.5); separator `;`, then `,`; decimal comma, then decimal point; "Qty", then "Quantity", then "Qty" again; a date such as `01/07/25` (July 1), with two digits for the year; an extra "Discount (%)" column; fields in quotation marks. You do not read twelve files with twelve scripts: you write **one reading function that detects** the format, in three small steps. The first **opens** the file, trying UTF-8 and then the old Windows encoding.

```python
def open_file(file):
    """lines of the file, trying UTF-8 and then the old Windows encoding"""
    raw = open(file, "rb").read()
    try:
        return raw.decode("utf-8-sig").splitlines(), "utf-8"
    except UnicodeDecodeError:
        return raw.decode("cp1252").splitlines(), "cp1252"
```

The second **cuts up** the file: it skips the title lines, finds the header, deduces the separator, removes the headers repeated on each "page", and reads the **displayed total** on the last line.

```python
is_header = lambda l: re.match(r'^"?(Ticket no\.|Ticket)', l) is not None
def cut_up(lines):
    """(header, data lines, separator, displayed total)"""
    i0 = next(i for i, l in enumerate(lines) if is_header(l))
    sep = ";" if lines[i0].count(";") > lines[i0].count(",") else ","
    total = float(lines[-1].split(sep)[-1].strip('"').replace(",", "."))
    return lines[i0], [l for l in lines[i0 + 1:-1] if not is_header(l)], sep, total
```

The third **standardizes** the column names, converts the numbers and the dates, and puts everything together.

```python
RENAME = {"Ticket no.": "ticket", "Ticket": "ticket", "Qty": "quantity", "Quantity": "quantity", "Date": "date", "Time": "time", "Item": "item",
          "Category": "category", "Unit price": "unit_price", "Discount (%)": "discount_pct", "Amount": "amount"}
def read_register(file):
    lines, enc = open_file(file)
    header, body, sep, total = cut_up(lines)
    t = pd.read_csv(io.StringIO("\n".join([header] + body)), sep=sep, dtype=str).rename(columns=RENAME)
    for c in ("unit_price", "amount"):
        t[c] = pd.to_numeric(t[c].str.replace(",", "."), errors="coerce")
    t["date"] = pd.to_datetime(t["date"], format="%d/%m/%y" if len(t["date"].iloc[0]) == 8 else "%d/%m/%Y")
    t["quantity"], t["order_id"] = t["quantity"].astype(int), t["ticket"].str[1:].astype(int)
    return t, total, f"{enc}, separator '{sep}'"
```

The most important part remains: **checking**. Each file ends with a displayed total. If our reading is faithful, the sum of the amounts read must match this total, or else the gap must be **explained**.

```python
files = sorted(glob.glob(os.path.join(D, "register", "*.csv")))
for f in files:
    t, total, desc = read_register(f)
    print(f"{os.path.basename(f)[9:16]} {desc:22s} {len(t):5d} lines {int(t['amount'].isna().sum()):3d} empty  sum {t['amount'].sum():9.2f}  total {total:9.2f}  gap {total - t['amount'].sum():8.2f}")
```
<!--output-->
```text
2025-01 cp1252, separator ';'    955 lines  36 empty  sum  37826.31  total  38882.41  gap  1056.10
2025-02 cp1252, separator ';'    770 lines  22 empty  sum  32273.46  total  33079.41  gap   805.95
2025-03 cp1252, separator ';'    916 lines  28 empty  sum  37863.67  total  39038.90  gap  1175.23
2025-04 cp1252, separator ';'   1013 lines  31 empty  sum  45426.14  total  45832.57  gap   406.43
2025-05 cp1252, separator ';'   1028 lines  31 empty  sum  43381.31  total  44905.92  gap  1524.61
2025-06 cp1252, separator ';'    973 lines  30 empty  sum  42277.42  total  43118.16  gap   840.74
2025-07 utf-8, separator ';'     877 lines  21 empty  sum  41035.68  total  41595.82  gap   560.14
2025-08 utf-8, separator ';'     814 lines  20 empty  sum  42350.83  total  42873.50  gap   522.67
2025-09 utf-8, separator ';'    1048 lines  31 empty  sum  45600.67  total  46354.25  gap   753.58
2025-10 utf-8, separator ','    1138 lines  38 empty  sum  49839.95  total  51321.48  gap  1481.53
2025-11 utf-8, separator ','    1452 lines  48 empty  sum  59096.64  total  60586.62  gap  1489.98
2025-12 utf-8, separator ','    1694 lines  63 empty  sum  70924.34  total  73384.87  gap  2460.53
```

The function reads all twelve files, whatever their format. Each month shows a **positive gap** (the displayed total exceeds the sum read) and a number of **empty** amounts: this is the signature of lost amounts. But the duplicated lines do the opposite (they add amounts that the total does not include). So is the gap **fully explained**? This is the moment to take up again the table `matched` from section 1.3.3, which matches each register line with a line of the database.

```python
sum_read = matched["amount"].sum()
empty_recovered = matched.loc[matched["amount"].isna() & ~extra, "base_amount"].sum()
doubles = matched.loc[extra, "amount"].sum()
displayed = sum(read_register(f)[1] for f in files)
print(f"sum read {sum_read:,.2f} − duplicated lines {doubles:,.2f} + empty amounts found in the database {empty_recovered:,.2f} = ${sum_read - doubles + empty_recovered:,.2f}")
print("total displayed by the register (sum of the twelve files):", f"${displayed:,.2f}")
```
<!--output-->
```text
sum read 547,896.42 − duplicated lines 3,126.29 + empty amounts found in the database 16,203.78 = $560,973.91
total displayed by the register (sum of the twelve files): $560,973.91
```

The overall gap (\$13,077.49) is explained **to the cent**: the empty amounts take \$16,203.78 away, and the duplicated lines add \$3,126.29. This is the most satisfying form of check: not "it looks right", but "the gap is explained, line by line".

> ✅ **Key takeaways.** A robust reading of a file that evolves follows four principles: **detect** (encoding, separator, header) rather than assume; **read everything as text**, then convert explicitly; **standardize** the column names with a lookup table; **check** each file against a fixed point (the displayed total) and explain the gaps. And keep the **original file** intact.

> 📒 **Practice.** Workbook, chapter 1: applications 1.5 and 1.6, exercises 1.8 and 1.9.


## 1.5 ➕ Going further: text, dates and times, encoding, multilingual data

> 🧭 **Supplementary section.** It extends section 1.4 with the defects specific to **text**: spaces, case, accents, invisible characters, encoding, and Arabic turning up in a column of cities. The rest of the chapter does not assume it.

A table of numbers is cleaned with comparisons; a table of **text** is cleaned with conventions, because two strings that look identical on the screen may be different for the computer. This section gives the few rules that prevent most of the nasty surprises.

### 1.5.1 Spaces, case, and accents: comparing without going wrong

Two files talk about the same products: the shop's catalog and the supplier's. To know how many of the supplier's descriptions correspond to a product of the shop, we compare them. Let us see what a naive comparison gives, then a **normalized** comparison.

```python
cat = pd.read_csv(os.path.join(D, "supplier_catalog.csv"), dtype=str)
names = set(pd.read_csv(os.path.join(D, "products.csv"))["product_name"])
print("supplier descriptions:", len(cat), "| distinct names in the shop:", len(names))
print("exact match:", int(cat["description"].isin(names).sum()))
print(cat["description"].head(4).tolist())
```
<!--output-->
```text
supplier descriptions: 118 | distinct names in the shop: 60
exact match: 38
[' Folder compact ', 'CUTTING BOARD COMPACT', 'CUSHION MATTE', 'Diffu. modern']
```

Of the 118 descriptions, only 38 match a name of the shop exactly. The examples show why: unnecessary spaces (`' Folder compact '`), capitals (`'CUTTING BOARD COMPACT'`), abbreviations (`'Diffu. modern'`). The first two defects are corrected by **normalization**; the third calls for fuzzy matching (section 2.5).

We build a **comparison key**: remove the spaces at both ends, reduce multiple spaces to one, switch to lowercase, and remove the accents. This key does not replace the original text (you keep the original for display): it serves only to **compare**.

```python
from unidecode import unidecode
def key(text):
    return re.sub(r"\s+", " ", unidecode(text).strip().lower())
keys = {key(n) for n in names}
print("after strip and lowercase:", int(cat["description"].str.strip().str.lower().isin({n.lower() for n in names}).sum()), "| after the full key (accents and spaces):", int(cat["description"].map(key).isin(keys).sum()))
print("same key for 'Étagère compact' and ' ETAGERE  Compact ':", key("Étagère compact") == key(" ETAGERE  Compact "))
```
<!--output-->
```text
after strip and lowercase: 78 | after the full key (accents and spaces): 78
same key for 'Étagère compact' and ' ETAGERE  Compact ': True
```

We go from 38 matches to 78 by removing spaces and capitals. Removing the accents adds none **in this file**: the only accented name in the shop, `Étagère` (a shelf unit), was not retyped without its accents in any description that could match. The last line shows why the step stays in the key all the same: many keyboards and programs write `ETAGERE`, and without it the match would be lost. The 40 remaining descriptions are abbreviations, words in another order or in another language, or products that the shop does not carry: a matching problem, not a normalization problem.

> ⚠️ **Pitfall.** Removing accents is **a destructive operation**: `resume` and `résumé`, `rose` and `rosé` become identical. Do it to **compare**, never to **store**. The same care applies to case: `str.title()` turns "d'Alembert" into "D'Alembert" and "McDonald" into "Mcdonald". Normalize in a key column, and keep the original next to it.

### 1.5.2 Unicode: the same character in two ways, and mojibake

An accented character can be written in two ways in Unicode: as **a single sign** (`é`, the composed form, NFC) or as **two signs** (the letter `e` followed by a combining accent, the decomposed form, NFD). On the screen they are identical. For the computer, they are two different strings.

```python
a, b = "Zoé", "Zoé"                      # "Zoé": combining accent, then composed character
print(a == b, "| lengths:", len(a), len(b), "| equal after NFC normalization:", unicodedata.normalize("NFC", a) == unicodedata.normalize("NFC", b))
```
<!--output-->
```text
False | lengths: 4 3 | equal after NFC normalization: True
```

Two strings that display alike but are not equal, and that have different lengths: this is the kind of defect that makes **a join fail for no apparent reason**. The remedy is to normalize to NFC as soon as you read the data (`unicodedata.normalize("NFC", text)`, or `.str.normalize("NFC")` in pandas).

The most visible defect of this kind is **mojibake**: text read with the wrong encoding. The CRM contains some. In UTF-8, the character `é` is written with **two bytes**; if a program reads them as two characters of the old Windows encoding (cp1252), it displays `Ã©`.

```python
crm = pd.read_csv(os.path.join(D, "crm_customers.csv"), dtype=str)
mojibake = crm["last_name"].str.contains("Ã|Â", regex=True)
print("é in UTF-8:", "é".encode("utf-8"), "| read as cp1252:", "é".encode("utf-8").decode("cp1252"))
print("damaged names in the CRM:", int(mojibake.sum()), "|", crm.loc[mojibake, "last_name"].head(3).tolist())
```
<!--output-->
```text
é in UTF-8: b'\xc3\xa9' | read as cp1252: Ã©
damaged names in the CRM: 213 | ['TarvaneÃ©', 'SomariÃ©', 'RavtierÃ©']
```

A library, `ftfy` (*fixes text for you*), detects these typical sequences and **reverses the error**: it guesses that `Ã©` is a badly decoded `é`.

```python
import ftfy
fixed = crm.loc[mojibake, "last_name"].map(ftfy.fix_text)
print(list(zip(crm.loc[mojibake, "last_name"].head(3), fixed.head(3))))
print("intact names wrongly changed by ftfy:", int((crm.loc[~mojibake, "last_name"].map(ftfy.fix_text) != crm.loc[~mojibake, "last_name"]).sum()))
```
<!--output-->
```text
[('TarvaneÃ©', 'Tarvaneé'), ('SomariÃ©', 'Somarié'), ('RavtierÃ©', 'Ravtieré')]
intact names wrongly changed by ftfy: 0
```

The correction gives the text back **as it was typed** (the final `é` really is part of the damaged entry) and changes none of the correct names: this is what you expect from a good repair tool, which must be **conservative**. But the best repair is not to break the text in the first place: read the file with the **right encoding** from the start (section 1.5.5).

### 1.5.3 Invisible characters and regular expressions

Two defects escape the eye: the **non-breaking space** (the character `\xa0`, which looks like a space) and zero-width characters, which take up no room on the screen. They make comparisons and joins fail.

```python
v1, v2 = "City A", "City\u00a0A"
print(v1 == v2, "|", repr(v2), "| with \\s in a regular expression:", re.sub(r"\s+", " ", v2) == v1)
```
<!--output-->
```text
False | 'City\xa0A' | with \s in a regular expression: True
```

In a **regular expression**, `\s` stands for any space (including the non-breaking one): `re.sub(r"\s+", " ", text)` is therefore a good cleaning reflex. It does not catch zero-width characters, which are not spaces: remove them by name, for example with `text.replace("\u200b", "")`. Regular expressions are the natural tool for anything that has a **shape**: phone number, postal code, email address, product reference. Here are the most useful patterns.

| Need | Pattern | Example |
|------------------------|----------------------|------------------------------------------|
| a digit, several digits | `\d`, `\d+` | `\d{5}`: exactly five digits |
| anything but a digit | `\D` | `re.sub(r"\D", "", "02 19.86")` removes the separators |
| space(s) | `\s`, `\s+` | `re.sub(r"\s+", " ", t)` |
| a set of characters | `[a-z]`, `[\w.+-]` | `[\w.+-]+@`: the start of an email address |
| start, end of the string | `^`, `$` | `str.fullmatch` requires the whole text to match |

Let us apply them to the CRM's **phone numbers**, written in five different ways. First, let us classify the formats (without displaying the numbers themselves: you do not spread personal data to illustrate a cleaning).

```python
def shape(s):
    if s.startswith("+"):
        return "international prefix"
    return "parentheses" if s.startswith("(") else "dots" if "." in s else "spaces" if " " in s else "digits only"
print(crm["phone"].map(shape).value_counts().to_string())
```
<!--output-->
```text
phone
digits only             1516
dots                    1469
international prefix    1420
parentheses             1408
spaces                  1327
```

Five shapes, in roughly equal shares. In this fictional country, a local number has ten digits and starts with 0, and the country code is `+99`. The normalization keeps the **digits** and handles the international prefix separately (its country code is replaced with the initial zero, as in the local convention). The result is accepted if it has the expected shape (ten digits starting with 0), otherwise it is **rejected**: an invalid value is worth more than an invented one.

```python
def clean_phone(s):
    digits = re.sub(r"\D", "", s)
    if s.startswith("+"):                                    # international prefix: the country code (2 digits here) becomes 0
        digits = "0" + digits[2:]
    return digits if re.fullmatch(r"0\d{9}", digits) else None
crm["tel"] = crm["phone"].map(clean_phone)
print("invalid numbers:", int(crm["tel"].isna().sum()), "| distinct lengths after cleaning:", int(crm["tel"].str.len().nunique()))
```
<!--output-->
```text
invalid numbers: 0 | distinct lengths after cleaning: 1
```

The 7,140 numbers come down to a single shape. What remains is to **check** that the normalization invents nothing: if two rows describe the same customer, they must have **the same normalized number**.

```python
truth = pd.read_csv(os.path.join(D, "truth_crm.csv"))
crm["crm_id"] = crm["crm_id"].astype(int)
x = crm.merge(truth, on="crm_id")
x = x[x["customer_id"] > 0]
print("customers whose rows have several different normalized numbers:", int((x.groupby("customer_id")["tel"].nunique() > 1).sum()), "out of", x["customer_id"].nunique())
```
<!--output-->
```text
customers whose rows have several different normalized numbers: 0 out of 6000
```

> ✅ **Key takeaways.** Four moves to normalize a text: **trim** the spaces, **reduce** multiple spaces (`\s+`), **standardize** the case and, if you are comparing, the accents, then **check** the shape with `fullmatch`. And always **keep the original** next to the cleaned value.

### 1.5.4 Dates and times: time zones and daylight saving time

A time without a time zone is ambiguous. The website's export writes dates in two ways: `2025-03-04 14:22:05` until September 14 (a time with no further indication) and `2025-09-15T14:22:05Z` from September 15 on (the `Z` means "UTC time", the world's reference time). If the times had been local and had really switched to UTC on that day, the orders would be spread differently over the day: a shop located one or two hours away from UTC would see its order times **shifted by as much**. Let us look.

```python
site = pd.read_csv(os.path.join(D, "site_orders.csv"), dtype=str)
site["utc"] = site["created_at"].str.endswith("Z")
site["hour"] = pd.to_datetime(site["created_at"].str.replace("Z", "", regex=False), format="mixed").dt.hour
print(site.groupby("utc")["hour"].agg(["size", "mean"]).round(2).rename(index={False: "no indication", True: "with Z"}).to_string())
```
<!--output-->
```text
               size   mean
utc                       
no indication  3741  15.45
with Z         2518  15.37
```

The mean hour of an order is 15.45 before September 15 and 15.37 after (in decimal hours, so the middle of the afternoon): **no shift** of one or two hours. So the `Z` did **not** come with a real change of time zone: either the platform labels local times "UTC", or the earlier times were already in UTC and nobody said so. A calculation does not settle this: you **ask the question** to the team that runs the platform. Remember the reasoning: **comparing a distribution before and after a change of format** is a good consistency test.

Daylight saving time adds a difficulty. When the clock moves forward (in spring), one local hour **does not exist**; when it moves back (in the fall), one local hour exists **twice**. The same text `02:30` then refers to two different instants, which only the offset from UTC tells apart. Here is the example of October 26, 2025, in central Europe; in most of the United States, the repeated hour was 1:00 to 2:00 a.m. on November 2.

```python
earlier = pd.Timestamp("2025-10-26 02:30:00+02:00").tz_convert("UTC")
later = pd.Timestamp("2025-10-26 02:30:00+01:00").tz_convert("UTC")
print("02:30 local time, first pass:", earlier, "| second pass:", later, "| gap:", later - earlier)
```
<!--output-->
```text
02:30 local time, first pass: 2025-10-26 00:30:00+00:00 | second pass: 2025-10-26 01:30:00+00:00 | gap: 0 days 01:00:00
```

> 🧭 **In practice.** For dates: store them in **ISO 8601** (`YYYY-MM-DDTHH:MM:SS`); **state the time zone** (or store in UTC) as soon as data come from several sources; always write the **format** when reading (`format="%d/%m/%Y"`); and beware of durations computed across a clock change.

### 1.5.5 Encoding: cp1252, UTF-8, and the byte order mark

A text file is nothing but a sequence of bytes; the **encoding** says how to turn them into characters. The two that you will meet: **cp1252** (the old Windows encoding for English and the languages of Western Europe) and **UTF-8** (today's standard, which can write everything, from accents to Arabic characters). A UTF-8 file may start with three invisible bytes, the **byte order mark** (*BOM*), added by some programs. The twelve register files provide a demonstration.

```python
january = open(os.path.join(D, "register", "register_2025-01.csv"), "rb").read()
july = open(os.path.join(D, "register", "register_2025-07.csv"), "rb").read()
print("start of January:", january[:3], "| start of July:", july[:3])
print("July read as cp1252:", repr(july.decode("cp1252")[:25]))
try:
    january.decode("utf-8")
except UnicodeDecodeError as error:
    print("January read as UTF-8:", str(error))
    print("the word around that byte:", january[error.start - 1:error.start + 4])
```
<!--output-->
```text
start of January: b'Reg' | start of July: b'\xef\xbb\xbf'
July read as cp1252: 'ï»¿Register export - Shop'
January read as UTF-8: 'utf-8' codec can't decode byte 0xe9 in position 522: invalid continuation byte
the word around that byte: b'D\xe9cor'
```

The July file starts with the three bytes `ef bb bf` of the BOM: read as cp1252, they display as `ï»¿` in front of the first word (this is the "ï»¿" that you sometimes see at the head of a badly read column). The January file is **not** UTF-8: its first `é`, in the category `Décor`, is coded with a single byte (`0xe9`). In UTF-8, that byte announces a character of three bytes, and the letters that follow do not fit: hence the error. The reading rule is that of the function written in 1.4.6: **try UTF-8 first** (it fails loudly on a file that is not UTF-8), then cp1252; with `utf-8-sig`, the BOM is swallowed.

> ⚠️ **Pitfall.** Reading a cp1252 file as UTF-8 crashes at the first accent (loud, and so much the better); reading a UTF-8 file as cp1252 **almost never** crashes and produces mojibake (silent, therefore dangerous). When you see `Ã©` in your data, it is UTF-8 read as cp1252: read the file again with the right encoding rather than repairing the text afterward.

### 1.5.6 Multilingual data: Arabic in a column of cities

The shop has Arabic-speaking customers, and some of them typed their city in their own language: City A is written `المدينة أ` (literally "the city A"). Out of 7,000 rows, 191 (2.7%) are in this case. Three things are worth understanding before you process this text, without being a specialist of the language.

**Logical order and display order.** Arabic is written from right to left. But the file stores the characters **in the order in which they are read** (logical order); it is the display that arranges them from right to left. The last character of the string is therefore indeed the last letter read, whatever its position on the screen.

```python
city = "المدينة أ"
print("length:", len(city), "| last character:", city[-1], unicodedata.name(city[-1]), "| writing direction:", unicodedata.bidirectional(city[-1]), "(AL = Arabic, L = Latin)")
```
<!--output-->
```text
length: 9 | last character: أ ARABIC LETTER ALEF WITH HAMZA ABOVE | writing direction: AL (AL = Arabic, L = Latin)
```

**The signs that vary.** Arabic is written with or without **short vowels** (combining signs placed above or below the letters, in a vocalized text for example), and it can stretch letters with a decorative horizontal stroke (the *tatweel*). Two spellings that read the same are then two different strings, which you **normalize** by removing these signs.

```python
vocalized = "الْمَدِينَة"
plain = re.sub("[\u064b-\u065f\u0640]", "", vocalized)         # short vowels and tatweel
print("characters before:", len(vocalized), "| after:", len(plain), "| result:", plain)
```
<!--output-->
```text
characters before: 11 | after: 7 | result: المدينة
```

**A normalization that destroys.** Here the trap is subtle: the letter that distinguishes the cities (`أ`, alef with hamza) has close variants (`ا`, `إ`, `آ`) that many normalization recipes **merge**. Applied to `المدينة أ`, such a recipe would give `المدينة ا`: City A would no longer be recognized, and cities told apart by two of these letters would be confused, which would break our lookup table. Our function `clean_city` (section 1.4.4) relies on the **exact** letter, and the **lookup table** keeps a trace of each substitution.

> 🧪 **Remark.** There is no universal recipe for multilingual text. Three simple habits: **keep the original** and add a normalized column; **normalize only what you are sure of** (removing short vowels is safe for comparing city names, merging letters is not); **have a reader of the language validate** the matches that count. Moving a name from Arabic to the Latin alphabet, or the other way around, is not a simple substitution of characters.

> 📒 **Practice.** Workbook, chapter 1: application 1.7, exercise 1.10.


## 1.6 ➕ Going further: imputation strategies and their impact

> 🧭 **Supplementary section.** It assumes section 1.1 (the missingness mechanisms). Imputation methods are compared here **with the truth**, which is the only honest way to judge them.

To **impute** is to replace a missing value with an estimated one. It is tempting (models like complete tables) and risky (you are manufacturing data). The right question is not "which method is the best?" but: **what do you want to preserve, and what do the other columns let you know?** For once, the chapter's data let us measure what each method damages, since we know the truth.

### 1.6.1 Imputing is predicting: what you want to preserve

An imputation is a **prediction** of the missing value from what is known elsewhere. You can judge it on three criteria, which do not always go together.

| You want to preserve... | Why | A method that does it badly |
|--------------------------|------------------------------|--------------------------------|
| **the mean** | the number announced must not move | deleting the rows (if the mechanism is not MCAR) |
| **the spread** | a confidence interval, a standard deviation, a share of extreme cases | replacing with the mean: the imputed values are all **identical** |
| **the links between variables** | a model, a correlation, a cross tabulation | replacing with the mean: the link is **weakened** |

A few simple methods cover the essentials. The **mean** (or the **median**, less sensitive to extremes) fills in a single central value. The **group mean** fills in the mean of a similar group (age and channel). **Regression** predicts the value with a linear model of the other columns. The **k nearest neighbors** take the mean of the ten customers who are most alike, judging by their other columns. Let us write them in one function.

```python
from sklearn.linear_model import LinearRegression
from sklearn.impute import KNNImputer
profile = pd.read_csv(os.path.join(D, "customer_profiles.csv"))
truth = pd.read_csv(os.path.join(D, "customer_profiles_truth.csv"))
profile["age_class"] = pd.cut(profile["age"], [0, 29, 44, 59, 200], labels=["under 30", "30-44", "45-59", "60 and over"])
X = pd.get_dummies(profile[["age", "acquisition_channel", "orders_2025", "site_minutes"]], drop_first=True).astype(float)
def imputations(col):
    m, obs = profile[col].isna(), profile[col]
    res = {"mean": pd.Series(obs.mean(), index=obs.index[m]), "median": pd.Series(obs.median(), index=obs.index[m])}
    res["group mean"] = profile.groupby(["age_class", "acquisition_channel"], observed=True)[col].transform("mean")[m]
    res["regression"] = pd.Series(LinearRegression().fit(X[~m], obs[~m]).predict(X[m]), index=obs.index[m])
    A = X.join(obs); Z = (A - A.mean()) / A.std()
    res["k nearest neighbors"] = pd.Series(KNNImputer(n_neighbors=10).fit_transform(Z)[:, -1][m.values] * obs.std() + obs.mean(), index=obs.index[m])
    return res
```

To **judge** each method, we compare the imputed values with the true ones: the typical error (the root mean squared error, over the imputed cells only), the **bias** of the mean obtained after imputation, and the standard deviation of the completed column. The last row recalls the **deletion** of the missing values (keep the observed values, ignore the rest).

```python
def table(col):
    m = profile[col].isna(); true = truth.loc[m, col]; rows = []
    for name, imp in imputations(col).items():
        full = profile[col].copy(); full[m] = imp
        rows.append((name, np.sqrt(((imp - true) ** 2).mean()), full.mean() - truth[col].mean(), full.std()))
    rows.append(("deleting the missing", np.nan, profile[col].mean() - truth[col].mean(), profile[col].std()))
    print(f"truth: mean {truth[col].mean():.2f}, standard deviation {truth[col].std():.2f}")
    print(pd.DataFrame(rows, columns=["method", "typical_error", "bias_of_mean", "std_dev"]).round(2).to_string(index=False))
```

### 1.6.2 Income: a variable that is hard to predict

Let us start with annual income, missing for 17% of the customers through a MAR mechanism (section 1.1.3): it is missing more often among the under-30s and for the social media channel.

```python
table("annual_income")
```
<!--output-->
```text
truth: mean 28321.77, standard deviation 11212.22
              method  typical_error  bias_of_mean  std_dev
                mean       11188.57        218.89 10201.99
              median       11137.51       -117.17 10228.39
          group mean       10180.03        -24.14 10364.80
          regression       10079.84        -23.01 10369.30
 k nearest neighbors       10457.96        -20.77 10433.35
deleting the missing            NaN        218.89 11219.76
```

Three lessons. **First: the mean is recovered well by the methods that take age and channel into account** (a bias of about −\$20 to −\$24, against +\$219 for the simple mean and for deletion). The former correct the MAR mechanism, the latter **ignore it**. **Second: the individual error remains huge** (about \$10,000 on a mean value of \$28,000), because age, channel, and buying behavior say little about income: no method recovers a customer's value, they only respect the mean of a group. **Third: imputation flattens the spread**. With the simple mean, the standard deviation falls to \$10,202 instead of \$11,212 (−9%), because 1,039 customers receive exactly the same value; the other methods do hardly better here (\$10,228 to \$10,433), since each fills in a value from the middle of a group, never an extreme one.

![Distribution of income: the truth, then after imputation by the mean (an artificial spike) and by regression (a narrower distribution).](figures/ch01-imputation.png)


> ⚠️ **Pitfall.** An imputed table **looks complete** and therefore more reliable; it is in fact more **misleading** than a table with honest holes, because the manufactured values do not have the variability of the real ones. A standard deviation, a confidence interval, or a share of customers "at risk" computed after imputation by the mean is **underestimated**.

### 1.6.3 Spending: when the other columns know

The 2025 spending is missing for 5% of the customers, **at random** (MCAR). But, unlike income, it is very predictable from another known column: the number of orders (a correlation of 0.92 in the truth).

```python
table("spend_2025")
```
<!--output-->
```text
truth: mean 220.79, standard deviation 317.98
              method  typical_error  bias_of_mean  std_dev
                mean         286.54          0.68   311.53
              median         307.15         -5.52   312.71
          group mean         286.11          0.66   311.55
          regression         106.83          0.27   316.67
 k nearest neighbors         118.76         -0.17   316.17
deleting the missing            NaN          0.68   319.54
```

The contrast with income is striking. The methods that use the number of orders **divide the error by almost three** (\$107 for regression, \$119 for the neighbors, against \$287 for the mean) and preserve the standard deviation (\$317 and \$316, against \$318 in truth). When another column **knows** something, model-based imputation is valuable; when none knows anything, it brings almost nothing. An imputation never creates information: it **redistributes** what exists.

Finally, let us look at what imputation does to the **links**: the correlation between spending and number of orders is 0.923 in truth.

```python
md = profile["spend_2025"].isna()
print("true correlation:", round(truth["spend_2025"].corr(truth["orders_2025"]), 3), "| observed values alone:", round(profile["spend_2025"].corr(profile["orders_2025"]), 3))
for name, imp in imputations("spend_2025").items():
    full = profile["spend_2025"].copy(); full[md] = imp
    print(f"{name:24s} {full.corr(profile['orders_2025']):.3f}")
```
<!--output-->
```text
true correlation: 0.923 | observed values alone: 0.922
mean                     0.905
median                   0.902
group mean               0.905
regression               0.925
k nearest neighbors      0.924
```

The mean **weakens** the correlation (0.905 instead of 0.923: the imputed values have no link with the number of orders), while regression and the neighbors **preserve** it (0.925 and 0.924). Beware of the other side of the coin: imputation by regression **manufactures** a relationship (it uses the relationship to predict); if you then fit a model between these two variables, the relationship is partly **circular**.

### 1.6.4 Satisfaction: no method repairs MNAR

The last case is the most instructive: average satisfaction, missing for 9% of the customers **according to its own value** (section 1.1.3). No other column knows what the customer thinks.

```python
table("avg_satisfaction")
```
<!--output-->
```text
truth: mean 3.73, standard deviation 0.68
              method  typical_error  bias_of_mean  std_dev
                mean           0.83          0.02     0.64
              median           0.83          0.02     0.64
          group mean           0.82          0.02     0.64
          regression           0.82          0.02     0.64
 k nearest neighbors           0.84          0.02     0.64
deleting the missing            NaN          0.02     0.67
```

All the methods are equivalent: the individual error (about 0.83 points) is the one you would make by guessing the mean, and **all of them keep the same bias** of +0.02 points. On the mean, the damage is small. On the **share of very unhappy customers** (satisfaction of 2.5 or less), it is substantial.

```python
ms = profile["avg_satisfaction"].isna()
print("share of satisfaction ≤ 2.5: truth", round((truth["avg_satisfaction"] <= 2.5).mean() * 100, 2), "% | observed values alone", round((profile["avg_satisfaction"].dropna() <= 2.5).mean() * 100, 2), "%")
for name, imp in imputations("avg_satisfaction").items():
    full = profile["avg_satisfaction"].copy(); full[ms] = imp
    print(f"after imputation ({name}): {(full <= 2.5).mean() * 100:.2f}%")
```
<!--output-->
```text
share of satisfaction ≤ 2.5: truth 4.08 % | observed values alone 2.81 %
after imputation (mean): 2.55%
after imputation (median): 2.55%
after imputation (group mean): 2.55%
after imputation (regression): 2.55%
after imputation (k nearest neighbors): 2.55%
```

Very unhappy customers make up 4.08% of all customers in truth. The observed values alone show 2.81%, because unhappy people answer less. And **every imputation gives 2.55%**, **worse** than doing nothing: the holes are filled with central values, which are never "very unhappy". MNAR erased the information, and imputation did not find it again.

What can you do? You cannot **correct** MNAR, but you can measure how much it **matters** with a **sensitivity analysis**: assume that the nonrespondents are less satisfied than the respondents by a certain gap $\delta$, and look at what becomes of the conclusion.

```python
obs = profile["avg_satisfaction"]
for delta in (0, 0.1, 0.2, 0.3):
    full = obs.copy(); full[ms] = obs.mean() - delta
    print(f"if the nonrespondents are {delta:.1f} points less satisfied: mean {full.mean():.3f}")
print("truth:", round(truth["avg_satisfaction"].mean(), 3), "| real gap between respondents and nonrespondents:", round(obs.mean() - truth.loc[ms, "avg_satisfaction"].mean(), 3))
```
<!--output-->
```text
if the nonrespondents are 0.0 points less satisfied: mean 3.747
if the nonrespondents are 0.1 points less satisfied: mean 3.738
if the nonrespondents are 0.2 points less satisfied: mean 3.728
if the nonrespondents are 0.3 points less satisfied: mean 3.719
truth: 3.729 | real gap between respondents and nonrespondents: 0.195
```

In real life, you do not know the gap (0.195 points here, which only the built-in truth reveals); you try a plausible range and **say what becomes of the conclusion**: "with a gap between 0 and 0.3 points, average satisfaction lies between 3.72 and 3.75". If the decision changes with the assumption, you need to collect data, not impute.

> ✅ **Key takeaways.** No imputation repairs **MNAR**. For MCAR, almost all methods preserve the mean; for MAR, you need methods that use the variables on which the absence depends; for MNAR, what remains is **sensitivity analysis** and collecting more information.

### 1.6.5 Multiple imputation: stating the uncertainty

A single imputation has a fundamental flaw: the imputed value is treated **as if it were true**. The confidence intervals computed afterward are therefore **too narrow**: they ignore that 17% of the incomes are estimates. **Multiple imputation** corrects this by producing not one completed table but **several** (twenty, for example), each with imputed values **drawn at random** within the model's uncertainty. You analyze each table, then **combine** the results: the mean of the means is the estimate, and the uncertainty adds the variability inside each table to the variability **between** the tables.

> 📐 **Combination rules (Rubin).** With $m$ imputed tables, estimates $\hat Q_1,\dots,\hat Q_m$, and estimated variances $U_1,\dots,U_m$: the final estimate is $\bar Q=\frac1m\sum \hat Q_i$; the within variance is $\bar U=\frac1m\sum U_i$; the between variance is $B=\frac1{m-1}\sum(\hat Q_i-\bar Q)^2$; the total variance is $T=\bar U+\left(1+\frac1m\right)B$.

```python
from sklearn.experimental import enable_iterative_imputer
from sklearn.impute import IterativeImputer
A = X.join(profile["annual_income"]); estimates, variances = [], []
for seed in range(20):
    full = pd.Series(IterativeImputer(sample_posterior=True, random_state=seed, max_iter=10).fit_transform(A)[:, -1], index=profile.index)
    estimates.append(full.mean()); variances.append(full.var() / len(full))
estimates, variances = np.array(estimates), np.array(variances)
within, between = variances.mean(), estimates.var(ddof=1)
print("combined mean:", round(estimates.mean(), 1), "| total standard error:", round(np.sqrt(within + (1 + 1 / 20) * between), 1), "(within", round(np.sqrt(within), 1), ", between", round(np.sqrt(between), 1), ")")
```
<!--output-->
```text
combined mean: 28303.9 | total standard error: 159.3 (within 145.4 , between 63.4 )
```

Let us compare with what imputation by the mean would have given, and with the observed values alone.

```python
full = profile["annual_income"].fillna(profile["annual_income"].mean())
print("standard error after imputation by the mean:", round(full.std() / np.sqrt(len(full)), 1), "| with the observed values alone:", round(profile["annual_income"].std() / np.sqrt(profile["annual_income"].notna().sum()), 1))
```
<!--output-->
```text
standard error after imputation by the mean: 131.7 | with the observed values alone: 159.3
```

After imputation by the mean, the naive calculation finds a **standard error of \$131.70**, or 17% **less** than the \$159.30 of multiple imputation. The naive calculation **believes it is more precise than it is**. Multiple imputation, for its part, is no more precise than the observed values alone (\$159.30 as well): the other columns say little about income, so there was no precision to gain. What it does gain is a better-placed estimate: \$28,304, closer to the truth (\$28,322) than the \$28,541 obtained by deleting the rows. Multiple imputation is the reference method when you need honest intervals; it is heavier, and rarely necessary for a simple mean by group.

### 1.6.6 The missingness indicator and the final decision

One last technique, a simple one, avoids having to choose: **keep a trace of the absence**. Next to the column, you add a column `..._missing` (1 if the value was missing, 0 otherwise), and you can then impute whatever you like. The indicator gives a model the chance to **see** the absence, which is itself a piece of information. Here it is one: the customers whose satisfaction is missing are, in truth, **less satisfied** than the respondents (3.55 on average against 3.75).

```python
profile["satisfaction_missing"] = profile["avg_satisfaction"].isna().astype(int)
print("true mean satisfaction of the customers whose value is missing:", round(truth.loc[ms, "avg_satisfaction"].mean(), 2), "| of those who answered:", round(truth.loc[~ms, "avg_satisfaction"].mean(), 2))
```
<!--output-->
```text
true mean satisfaction of the customers whose value is missing: 3.55 | of those who answered: 3.75
```

Here is the decision table to keep for preparing a column with holes.

| Situation | What to do | Suitable method |
|--------------------------------|------------------------------|------------------------------|
| A logical rule gives the value | **deduce** (section 1.1.2) | logical zero, value from another column |
| Few holes (less than 5%), at random | delete or leave | means that ignore missing values |
| Holes that depend on a known variable (MAR) | impute **with** that variable | group mean, regression, neighbors |
| Another column predicts the value well | impute with a model | regression, neighbors, multiple imputation |
| You need confidence intervals | impute **several times** | multiple imputation |
| The hole depends on the missing value (MNAR) | **measure the sensitivity**, collect | missingness indicator, explicit assumptions |

> ⚠️ **Pitfall.** Never impute **before** separating the training set from the test set, when the imputation serves a prediction model: computing the mean over the whole table leaks information from the test set into the training set. Imputation is learned on the training set and applied to the test set (this is what a *pipeline* does).

> 📒 **Practice.** Workbook, chapter 1: application 1.8, exercises 1.11 and 1.12.


## Chapter 1 summary

You can now:

- **spot** missing values by column **and by combination**, tell a real absence from a logical zero or a special code (`ND`, `9999`, `out`), **deduce** what can be deduced (101 spending values out of 297), and understand the three missingness mechanisms (**MCAR, MAR, MNAR**), knowing that only the first can be tested and that the last cannot be seen in the observed data;
- **measure what a deletion costs**: 28.7% of the customers lost, young people underrepresented (16.7% → 13.4%), while ignoring the missing answers takes the share of very unhappy customers from 4.1% to 2.8% even though the mean hardly moves;
- **separate** the error, the real extreme, and the rare case; compare statistical methods (interquartile range, z-score, robust z-score) **with business rules**, and never delete a value because it is extreme (126 customers more than three standard deviations away make 14.6% of revenue);
- **define a key** to detect duplicates, exact or fuzzy, measure what a key finds and what it wrongly flags, **choose the record to keep** (the most recent, the most complete, the most reliable, the merge), and **log** what you remove;
- **detect** a change of unit through the distribution over time (the cents of September 15), an ambiguous date (day/month against month/day), a category written in six ways, a broken consistency rule, and **read a series of files whose format changes** with a function that detects instead of assuming;
- (optionally) **normalize text** (spaces, case, accents, Unicode NFC, invisible characters), repair **mojibake**, read with the right **encoding**, understand time zones and daylight saving time, and handle a little **Arabic** without destroying it;
- (optionally) **compare imputations with the truth**, know their effects on the mean, the spread, and the links between variables, **measure the sensitivity** when the mechanism is MNAR, and state the uncertainty with **multiple imputation**.

The chapter put numbers on defects that are usually underestimated:

| Defect | What we measured |
|------------------------------|----------------------------------------------------|
| Missing values | 17.3% of incomes missing; 1,723 customers (28.7%) with at least one hole |
| Deleting the incomplete rows | under-30s: 16.7% → 13.4% |
| Ignoring the missing answers | very unhappy customers: 4.08% → 2.81% |
| Outliers | 85 wrong lines out of 6,000 (1.4%) inflate the total by **75%** |
| Statistical detection | interquartile range: precision 14.8%; z-score: recall 28.2%; business rule: 100% and 100% |
| Website duplicates, tests, canceled orders | revenue from January to August overestimated by 5.2% (\$358,030 against \$340,260) |
| Register duplicates | 67 lines too many; without a reference, 163 would be removed, including \$4,450 of real sales |
| Fuzzy duplicates in the CRM | the normalized email finds 674 of them out of 1,000, with 3 false alarms |
| Change of unit (cents) | raw sum for the website: \$25.0 million; clean revenue: \$600,164 (identical to the truth) |
| Ambiguous dates | 398 birth dates misread, without the slightest error message |
| Categories | 119 spellings of the city for 20 real cities |
| Twelve register files | a gap of \$13,077 between the sum read and the displayed total, explained to the cent |
| Imputing a variable that is hard to predict (income) | an individual error of \$10,000 to \$11,000 whatever the method; standard deviation flattened by 9% by the mean |
| Imputing a predictable variable (spending) | an error of \$107 with regression against \$287 with the mean |
| Imputing under MNAR (satisfaction) | 2.55% of very unhappy customers after imputation, against 4.08% in truth: worse than doing nothing |

The chapter's common thread fits in one sentence: **a cleaning is a series of decisions that you measure, write down, and check against an independent source**. Count before and after, keep the raw data intact, write functions rather than click, and prefer the business rule to the formula: these habits make a cleaning defensible, that is, repeatable and open to discussion.

Chapter 2 takes over: now that the data are clean, they must be **transformed and merged**: creating derived variables, joining sources that do not share the same key (the CRM, the website, the cash register, the supplier's catalog), and matching records that talk about the same thing without being written the same way, which section 1.3 only touched on.

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 to 1.8 (missing-value report, missingness mechanisms, outliers, website duplicates, change of unit, twelve register files, CRM cleaning, imputations compared with the truth) and exercises 1.1 to 1.12.


---

# Chapter 2: Transforming and Merging Data

> "An analysis begins on the day all the data fit in a single table, and you know what each row stands for."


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


To give you an idea: the twelve register files contain 12,678 sales lines (once the titles and repeated headers are removed), the website export has 6,259 rows of order headers and 13,928 rows of detail, and the clean database of Volume I contains 36,395 orders and 83,905 order lines over three years. Remember these orders of magnitude: you will meet them again throughout the chapter, in the form of **checks**.

> 📦 **What this chapter assumes.** You know how to read a CSV file with pandas, filter, group, and make a simple join (Volume I, chapters 3 and 4). We will go back over these ideas by putting them to the test of realistically untidy data. The tables are linked by keys (`order_id`, `product_id`, `customer_id`): the schema of the database is recalled in Volume I, section 3.1.1.


## 2.1 Creating and deriving variables

The tables you receive rarely contain **the columns you need**: the register records a price and a quantity, but not the margin; the orders table carries a date, but neither the quarter nor the day of the week; the customer file has a birth year, but not the age band. A **derived variable** is a column you **compute** from the others. This section teaches you to build five kinds of them (calculations, parts of dates, classes, indicators, and time gaps), to **document** them, and to avoid the three traps that spoil them: division by zero, the missing value that spreads, and data leakage.

### 2.1.1 A derived variable is a decision

Computing "the margin of a sales line" looks mechanical. Yet before you write the first formula, **four decisions** have already been made, and they change the number:

1. **Which definition?** Is the margin computed before or after the discount? On the price with tax, or before tax? With the purchase cost alone, or with shipping costs?
2. **Which unit?** Dollars, a percentage of the selling price (the **margin rate**), or a percentage of the purchase cost (the **markup rate**)? The three are often confused in conversation, and they are not worth the same (Volume I, section 1.5.4).
3. **Which reference date?** Today's purchase cost, or the one on the date of the sale?
4. **What about the edge cases?** A sale at zero dollars, a product with no purchase cost, a return.

Each of these decisions is a **business choice**, not a technical one. That is why you **write down** the definition of each variable you create (we will come back to this in 2.1.7), and why two analysts who compute "the margin" without talking to each other get two numbers. By convention, in this chapter, the **gross margin** of a line is its **revenue before tax** minus its **quantity times the purchase cost**; the **sales tax** is set at 20% **for illustration**; and the **margin rate** is the margin divided by the revenue before tax.

> 💡 **Intuition.** A derived variable is a **sentence** frozen into a column. If the sentence is ambiguous ("the margin"), so is the column, and nobody will notice until a number is challenged in a meeting.

### 2.1.2 Simple calculations: margins, ratios, amounts

Let us start with the owner's request: a margin for each sales line. The lines table contains the **amount paid** (with tax, after the discount); the purchase cost is in the products table. So we first have to **link** the two tables (we will look at joins in detail in 2.2), then compute.

```python
lines = pd.read_csv("data/order_lines.csv")
prod = pd.read_csv("data/products.csv")
x = lines.merge(prod[["product_id", "product_name", "category", "purchase_cost"]], on="product_id", validate="m:1")
x["revenue_before_tax"] = x["amount"] / 1.20
x["margin_before_tax"] = x["revenue_before_tax"] - x["quantity"] * x["purchase_cost"]
x["margin_rate"] = x["margin_before_tax"] / x["revenue_before_tax"]
cols = ["line_id", "product_name", "quantity", "amount", "margin_before_tax", "margin_rate"]
print(x[cols].head(4).round(3).to_string(index=False))
```
<!--output-->
```text
 line_id    product_name  quantity  amount  margin_before_tax  margin_rate
       1 Étagère compact         1    33.9             13.040        0.462
       2 Placemat rustic         1    49.9             18.523        0.445
       3   Candle nordic         1    28.9             11.203        0.465
       4   Mirror rustic         2    51.8             18.627        0.432
```

Let us check the first line **by hand**, as you should before trusting a column. An item paid \$33.90 with tax is worth 33.90 / 1.20 = \$28.25 before tax; its purchase cost is \$15.21; the margin is therefore 28.25 − 15.21 = \$13.04, or 46.2% of the revenue before tax. The code gave the same value: we can generalize.


The essential check of a join is visible in what **the code verifies by itself**: `validate="m:1"` asks pandas to stop if a product appeared twice in the products table, which would multiply the rows. Here the join is uneventful: we start from 83,905 rows and end up with 83,905. Let us move on to what the owner really asks for, a view by category.

```python
by_cat = x.groupby("category").agg(revenue_before_tax=("revenue_before_tax", "sum"), margin=("margin_before_tax", "sum"), mean_of_line_rates=("margin_rate", "mean"))
by_cat["margin_rate"] = by_cat["margin"] / by_cat["revenue_before_tax"]
print(by_cat.round(3).to_string())
```
<!--output-->
```text
            revenue_before_tax      margin  mean_of_line_rates  margin_rate
category                                                                   
Bath                270031.033   91815.643               0.344        0.340
Cookware            549163.400  199010.450               0.359        0.362
Décor               593853.075  230078.385               0.374        0.387
Garden              808649.508  299547.988               0.375        0.370
Home                690389.717  254326.397               0.373        0.368
Stationery          132211.000   47060.550               0.364        0.356
```


Two columns look alike but do not say the same thing. The **margin rate** of a group is the ratio of the **sums** (total margin divided by total revenue before tax); the **mean of the rates** of the lines gives a \$5 line the same weight as a \$150 line. For décor, the first is 38.7% and the second 37.4%. **A ratio for a group is always computed from the sums**, never by averaging ratios; it is the same rule as for the average order value in Volume I. Over all sales, the gross margin rate is 36.9%, with differences from one category to another: from 34.0% for bath products to 38.7% for décor.

> ⚠️ **Pitfall: the discount eats into the margin.** A 20% discount does not cost 20% **of the margin** but 20% **of the price**, which is a much larger share of the margin. In our data, the margin rate falls from 38.2% for lines with no discount to 22.7% for those with a 20% discount. A `margin` variable computed **before** the discount would have hidden this erosion.


### 2.1.3 Dates: extracting their parts

A date contains several useful pieces of information that you cannot use until they are **separated**: the year, the quarter, the month, the week, the day of the week, the weekend. You extract them with the `.dt` accessor, after **checking that the column really is a date** (and not text: Volume I, section 4.1.3).

```python
orders = pd.read_csv("data/orders.csv", parse_dates=["order_date"])
d = orders["order_date"].dt
orders["year"], orders["quarter"], orders["month"] = d.year, d.quarter, d.month
orders["iso_week"], orders["weekday"] = d.isocalendar().week, d.dayofweek + 1
orders["weekend"] = d.dayofweek >= 5
cols = ["order_id", "order_date", "year", "quarter", "iso_week", "weekday", "weekend"]
print(orders[cols].head(4).to_string(index=False))
```
<!--output-->
```text
 order_id order_date  year  quarter  iso_week  weekday  weekend
        1 2023-01-01  2023        1        52        7     True
        2 2023-01-01  2023        1        52        7     True
        3 2023-01-01  2023        1        52        7     True
        4 2023-01-01  2023        1        52        7     True
```

Look at the first row of the table above: January 1, 2023 is placed in **week 52**, while the calendar year says 2023 (it is week 52 of ISO year 2022). Two conventions deserve to be **written down**: `dayofweek` numbers the days from 0 (Monday) to 6 (Sunday), hence the `+ 1` to get 1 to 7; and the **ISO week** starts on Monday (not on Sunday, as on many American calendars), week 1 being the one that contains the first Thursday of the year. This last rule creates a nasty trap: **the last days of December can belong to week 1 of the following year**. December 29, 2025 is a Monday; it is in week 1 of **2026**.

```python
day = pd.Timestamp("2025-12-29")
print(day.year, day.isocalendar().year, day.isocalendar().week)
```
<!--output-->
```text
2025 2026 1
```


Of our 36,395 orders, 254 have an ISO year that differs from their calendar year. If you are not careful, a "revenue by year and by week" table built with `year` and `iso_week` would therefore put December 29, 2025 in "week 1 of 2025", together with the sales of early January, twelve months earlier. **Rule**: when you talk about weeks, keep **the ISO year with the ISO week** (`isocalendar().year`), never the calendar year.

The parts of a date are then used to group. Here is revenue by day of the week: link the lines to their date, then group.

```python
x = x.merge(orders[["order_id", "order_date", "customer_id", "channel", "weekday"]], on="order_id", validate="m:1")
revenue_by_day = x.groupby("weekday")["amount"].sum().round(0)
print(revenue_by_day.to_string())
```
<!--output-->
```text
weekday
1    508828.0
2    461784.0
3    487038.0
4    517374.0
5    611017.0
6    722969.0
7    344146.0
```


Saturday (day 6) is the strongest day (\$723,000 over three years) and Sunday (day 7) the weakest (\$344,000): a ratio of 2.1 between the two. This weekly pattern, invisible in the date column, appears as soon as you derive the day.

You get the same parts of a date in **SQL**, which is useful when the data stay in a database. Here is the count of orders by day of the week with **DuckDB**, an SQL engine that reads CSV files directly and speaks a dialect very close to PostgreSQL; we then verify that it gives the same result as pandas.

```python
import duckdb
q = "select date_part('isodow', order_date) as day, count(*) as n from 'data/orders.csv' group by 1 order by 1"
n_sql = duckdb.sql(q).df().set_index("day")["n"]
n_pd = orders["weekday"].value_counts().sort_index()
print("same result as pandas:", (n_sql.values == n_pd.values).all())
```
<!--output-->
```text
same result as pandas: True
```

### 2.1.4 Classes: cutting up a continuous variable

An order value is a **continuous** variable: it takes thousands of different values. For a dashboard, a customer segmentation, or a pivot table, you cut it into **classes** (Volume I, section 5.1). Two tools, two philosophies:

- **`pd.cut`** cuts at **boundaries that you choose** (0, 50, 100, 200, and so on): the classes have a **business** meaning ("small order", "large order"), but unequal counts;
- **`pd.qcut`** cuts at **quantiles**: each class contains the same number of rows (ten deciles of about 3,640 orders), but the boundaries are numbers that say little.

```python
baskets = x.groupby("order_id", as_index=False).agg(order_value=("amount", "sum"), customer_id=("customer_id", "first"), date=("order_date", "first"))
bounds = [0, 50, 100, 200, np.inf]
baskets["class"] = pd.cut(baskets["order_value"], bounds, right=False, labels=["< 50", "50 to 100", "100 to 200", "200 and up"])
baskets["decile"] = pd.qcut(baskets["order_value"], 10, labels=False) + 1
print(baskets["class"].value_counts().sort_index().to_string())
print(baskets.groupby("decile")["order_value"].agg(["min", "max"]).round(0).head(3).to_string())
```
<!--output-->
```text
class
< 50          10874
50 to 100     11261
100 to 200    10445
200 and up     3815
         min   max
decile            
1        2.0  22.0
2       22.0  36.0
3       36.0  50.0
```


The parameter `right=False` deserves attention: it makes each class **closed on the left and open on the right** (100 is excluded from "50 to 100"). Without it, an order of **exactly** \$100 would go into the class "50 to 100"; with it, into "100 to 200". Both conventions are defensible; what matters is **to choose one and write it down**, otherwise two tables made from the same file disagree by a few rows. The resulting classes give 10,874 orders under \$50 and 3,815 of \$200 and up, or 10% of the orders. As for the deciles, the first one stops at \$22 and the fifth at \$80, the median order value.

The equivalent in SQL is written with `CASE`, which evaluates the conditions **in order** and stops at the first true one. Let us verify that the two methods classify the orders in the same way.

```python
con = duckdb.connect(); con.register("baskets", baskets)
q = "select case when order_value < 50 then '< 50' when order_value < 100 then '50 to 100' when order_value < 200 then '100 to 200' else '200 and up' end as class, count(*) as n from baskets group by 1"
n_case = con.sql(q).df().set_index("class")["n"]
print("CASE = cut:", (n_case.reindex(vc.index.astype(str)).values == vc.values).all())
```
<!--output-->
```text
CASE = cut: True
```

> 🧭 **In practice: choosing the boundaries.** Start from the use. If the classes serve a decision ("discount from \$200 up"), the boundaries come from the business. If they serve to compare groups of similar size, take quantiles. In both cases, **keep the original continuous variable** next to the class: you can always reclassify, you cannot "unclassify".

### 2.1.5 Indicators, ranks, and lagged variables

An **indicator** (or binary variable) is true or false: "the order was placed on a weekend", "the order is over \$200", "the line had a discount". It is the simplest derived variable, and one of the most useful, because the mean of an indicator **is a proportion**: the mean of `weekend` is the share of orders placed on a weekend.

The most delicate variables are those that **look at another row**: "the time since the same customer's previous order", "the rank of the order in the customer's history". They call for two steps: **sort** ("previous" only makes sense in an order) and **group** (the order that precedes an order is an order **by the same customer**). In pandas, `groupby` then `shift` moves each group down by one row; `cumcount` numbers the rows of a group.

```python
baskets = baskets.sort_values(["customer_id", "date", "order_id"]).reset_index(drop=True)
g = baskets.groupby("customer_id")
baskets["order_rank"] = g.cumcount() + 1
baskets["gap_days"] = (baskets["date"] - g["date"].shift()).dt.days
baskets["dormant_180"] = baskets["gap_days"] > 180
one = baskets[baskets["customer_id"] == 2]
print(one[["order_id", "date", "order_value", "order_rank", "gap_days", "dormant_180"]].to_string(index=False))
```
<!--output-->
```text
 order_id       date  order_value  order_rank  gap_days  dormant_180
      434 2023-01-18         7.90           1       NaN        False
     2517 2023-04-11        18.90           2      83.0        False
     7304 2023-09-27       310.20           3     169.0        False
    17755 2024-08-05       135.70           4     313.0         True
    19508 2024-10-05       159.40           5      61.0        False
    29212 2025-07-05        24.62           6     273.0         True
    30003 2025-08-01        75.82           7      27.0        False
    35090 2025-12-09        21.43           8     130.0        False
    35460 2025-12-16        89.31           9       7.0        False
```


The first order of customer no. 2 has an **empty** gap (`NaN`), and that is correct: there is no previous order. A common mistake would be to replace this blank with zero, which would say "this customer ordered again the same day". For the 4,806 customers who placed an order, 4,806 orders have no previous one (one per customer), and the **median** time between two consecutive orders by the same customer is 47 days. The indicator `dormant_180` flags the orders placed more than six months after the previous one: 13.2% of the orders that **have** a previous one. Notice that `NaN > 180` is `False`: computed on all the rows, the indicator dilutes this proportion to 11.4%. **The choice of the denominator is a decision**: document it, "among the orders that have a previous one".

The lag also brings out the shape of buying behavior. Here, the customer comes back after 83 days, then 169, then 313: they seem to be drifting away. But the next gap is only 61 days, and the last one 7: a few longer gaps are a signal to watch, not yet a departure. The variable `gap_days`, which the `date` column did not show, makes this behavior **visible** and **measurable**.

> 🧪 **Experiment: the same gap in SQL.** In SQL, the window function `LAG(date) OVER (PARTITION BY customer_id ORDER BY date)` plays the role of `groupby` + `shift` (Volume I, section 3.3.4). Remember the equivalence: `partition by` ↔ `groupby`, `order by` ↔ `sort_values`, `lag` ↔ `shift`.

### 2.1.6 From text to key

To link two sources, you need a **key** that is written the same way on both sides. Yet text is the least reliable material: the register writes "ÉTAGÈRE COMPACT", the shop's product list "Étagère compact", a supplier "etagere compact". Three spellings, one object. The first transformation, before any join on text, is to **normalize**: put everything in lowercase, remove the accents, replace punctuation with spaces, collapse repeated spaces.

```python
import unicodedata, re
def text_key(s):
    s = "".join(c for c in unicodedata.normalize("NFD", str(s)) if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", s.lower())).strip()
examples = ["ÉTAGÈRE COMPACT", "Étagère compact", " etagere  compact ", "Étagère-compact."]
print([text_key(e) for e in examples])
```
<!--output-->
```text
['etagere compact', 'etagere compact', 'etagere compact', 'etagere compact']
```


The Unicode decomposition "NFD" splits each accented letter into a plain letter and a **combining accent**; the accents are then removed. The four spellings give a single key. But be careful: **normalizing is not deduplicating**. In our list of 120 products, there are only 60 distinct names, and normalization removes none of them (60 keys): **each name is carried by two different products**. A text key makes two spellings comparable; it does not say whether two distinct objects carry the same name. This ambiguity is one of the threads of the next section.

### 2.1.7 Three traps, and how to document

**Trap 1: division by zero.** A ratio whose denominator can be zero must provide for that case. In pandas, `x / 0` gives `inf` (infinity) and `0 / 0` gives `NaN`, without an error: one `inf` in a mean makes it infinite, and nobody is warned. Let us compute the average order value per customer over 2025. Customers who did not order that year have neither revenue nor orders: their average order value is **not defined**.

```python
x25 = x[x["order_date"].dt.year == 2025]
cu = pd.read_csv("data/customers.csv")[["customer_id"]]
cu = cu.merge(x25.groupby("customer_id").agg(revenue=("amount", "sum"), n=("order_id", "nunique")), on="customer_id", how="left")
cu["average_order"] = cu["revenue"] / cu["n"]
print("customers with no order in 2025:", int(cu["n"].isna().sum()), "| undefined average orders:", int(cu["average_order"].isna().sum()))
print("mean of the average orders (buyers):", round(cu["average_order"].mean(), 2), "| with zeros:", round(cu["average_order"].fillna(0).mean(), 2))
```
<!--output-->
```text
customers with no order in 2025: 2125 | undefined average orders: 2125
mean of the average orders (buyers): 101.14 | with zeros: 65.32
```


Of 6,000 customers, 2,125 bought nothing in 2025. Leaving them as `NaN` gives a mean of **\$101.14** (that of the buyers); replacing them with zero drags it down to \$65.32. Neither calculation is "wrong": they answer two different questions. What would be wrong is **not knowing which one you did**.

**Trap 2: the missing value that spreads.** An arithmetic operation with a `NaN` gives a `NaN`. If you compute a customer's total revenue by **adding** their revenues by channel, everyone who did not buy in one of the three channels has an empty total.

```python
by_channel = x25.pivot_table(index="customer_id", columns="channel", values="amount", aggfunc="sum")
bad = by_channel["Shop"] + by_channel["Website"] + by_channel["Social"]
good = by_channel.sum(axis=1)
print("empty totals with +:", int(bad.isna().sum()), "out of", len(by_channel), "| with sum(axis=1):", int(good.isna().sum()))
```
<!--output-->
```text
empty totals with +: 3224 out of 3875 | with sum(axis=1): 0
```


With the `+` operator, 3,224 totals out of 3,875 (83%) are lost, whereas `sum` with `axis=1` **ignores** the blanks. Remember the rule: **`sum` ignores missing values, `+` spreads them**. Neither is better than the other, but you have to choose knowingly.

**Trap 3: data leakage.** A derived variable **leaks** when it uses information that was not known on the date when you want to use it. Imagine that the owner wants to spot, on June 30, 2025, the customers who will order again in the second half of the year. Among the customers who had already ordered, we compute two versions of "number of orders": one **up to** June 30, the other **in total**, future included.

```python
cutoff = pd.Timestamp("2025-06-30")
before = baskets[baskets["date"] <= cutoff].groupby("customer_id").size().rename("before")
total = baskets.groupby("customer_id").size().rename("total")
target = baskets[(baskets["date"] > cutoff) & (baskets["date"].dt.year == 2025)].groupby("customer_id").size().rename("h2")
t = pd.concat([before, total, target], axis=1).dropna(subset=["before"]).fillna(0)
from sklearn.metrics import roc_auc_score
y = (t["h2"] > 0).astype(int)
print("AUC with 'before':", round(roc_auc_score(y, t["before"]), 3), "| with 'total':", round(roc_auc_score(y, t["total"]), 3))
```
<!--output-->
```text
AUC with 'before': 0.776 | with 'total': 0.875
```


Of 4,409 customers who had already ordered by June 30, 63% order in the second half of the year. The honest variable (`before`) has a modest ranking power (an AUC of 0.78: 0.5 would be chance, 1 a perfect ranking), while the version that looks into the future (`total`, which **contains** the orders of the second half) looks much better: 0.87. This difference is worth nothing: it is the **target** slipping into the prediction. Rule: **any variable used to predict must be computed only from data that precede the prediction date**. So when you derive a variable, ask yourself: "*on what date could I have computed it?*" (Volume III comes back in detail to data leakage and model evaluation.)

**Document each variable you create.** A derived variable without a definition is a debt. A **card** of a few lines is enough; chapter 4 of this volume turns it into a full data dictionary.

| Field | Example for `margin_before_tax` |
|---|---|
| Name | `margin_before_tax` |
| Definition | revenue before tax of the line minus quantity × purchase cost |
| Unit | dollars |
| Formula | `amount / 1.20 − quantity × purchase_cost` |
| Assumptions | 20% sales tax (fictional); current purchase cost from the product list, without shipping costs |
| Special cases | a product with no purchase cost gives an empty margin (never zero) |
| Author, date | the analyst, date of creation |

> ✅ **Key takeaways.**
> - A derived variable is a **decision about a definition**: unit, basis of calculation, edge cases. You **write it down**.
> - A **ratio for a group** is computed from the **sums**, never by averaging ratios.
> - For dates: extract the year, quarter, month, and day; keep **the ISO year with the ISO week**.
> - Classes are chosen (`cut`, business boundaries) or computed (`qcut`, quantiles); **write down the convention for the boundaries** and keep the original variable.
> - A time gap or a rank requires you to **sort** and then **group**; the blank of a first gap is **not** a zero.
> - Three traps: division by zero, the `NaN` that spreads (`sum` ≠ `+`), and **data leakage**.

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 and 2.2, exercises 2.1 to 2.4.


## 2.2 Merging and joining datasets

The owner's request fits in one table, and the data arrive in pieces: twelve register files, a website export, a products table. This section teaches you to **put the pieces back together** without losing or inventing any: understand the types of join and **cardinality**, **check** the row counts before and after each operation, **stack** the register files despite their changing formats, **read** the website export and **harmonize** the two sources into a single sales table, then **look for what is missing**. At the end, you find the same result with three tools (pandas, SQL, R), and you finally open the truth file to judge the work.

### 2.2.1 Four ways to put tables together

There are two families of operations, which do not answer the same question:

- **Joining** (*merge*, *join*) links two tables **side by side**: each row of the first receives, from the second, the columns that correspond to it, according to a **key**. You add **columns**.
- **Stacking** (*concat*, *union*) puts two tables **one below the other**: they must have the same structure. You add **rows**.

For a join, the question that changes everything is: **what do you do with the rows that have no match?** There are four answers, found under the same names in SQL, in R, and in Power Query.

| Type (`how=`) | Keeps… | Rows without a match |
|---|---|---|
| `inner` | only the rows present **on both sides** | lost |
| `left` | **all** the rows of the left table | on the right: empty columns (`NaN`) |
| `right` | all those of the right table | on the left: empty columns |
| `outer` | **all** the rows of both tables | empty columns on one side or the other |

On three product rows and three stock rows, the option `indicator=True` adds a column that says **where each row comes from**: it is the best diagnostic tool for a join.

```python
a = pd.DataFrame({"product_id": [1, 2, 3], "name": ["Bowl", "Vase", "Throw"]})
b = pd.DataFrame({"product_id": [2, 3, 4], "stock": [10, 0, 7]})
print(a.merge(b, on="product_id", how="outer", indicator=True).to_string(index=False))
```
<!--output-->
```text
 product_id  name  stock     _merge
          1  Bowl    NaN  left_only
          2  Vase   10.0       both
          3 Throw    0.0       both
          4   NaN    7.0 right_only
```

Product 1 has no stock (`left_only`), product 4 has no name (`right_only`), products 2 and 3 are present on both sides (`both`). An `inner` join would have kept only these last two; a `left` join, products 1, 2, and 3. **The choice of the type of join is a choice of analysis**: if you want the revenue of **all** the products in the list, including those that sold nothing, you need a `left` join starting from the product list; an `inner` join would make these products **disappear** without the slightest message.

> ⚠️ **Pitfall: the `inner` join that makes rows disappear.** By default, `merge` makes an `inner` join. If the key is badly written on one side (a capital letter, a space), the rows concerned **disappear** without an error. So always check the number of rows before and after.

### 2.2.2 Cardinality and checking the row counts

The **cardinality** of a join says how many rows on the right correspond to one row on the left.

- **1–1**: each key appears at most once on both sides (a customer, their identity record).
- **1–n** (or **n–1** seen from the other side): one key of the "one" table corresponds to several rows of the other (a product, its sales lines). This is the most common case, and the healthiest: you **add columns** without changing the number of rows of the "n" table.
- **n–n**: the key is repeated **on both sides**. Each row on the left is associated with **all** the rows on the right that have the same key: the number of rows **multiplies**. It is almost always an accident.

You test cardinality with the parameter `validate` (`"1:1"`, `"1:m"`, `"m:1"`, `"m:m"`): pandas raises an error if reality does not match what you **declared**. (`"m:m"` is accepted but verifies nothing.) It is the simplest way to turn an unspoken assumption into a check. And four checks, to make after **every** join, sum up the method of the chapter:

1. the **number of rows** before and after (a `left` join starting from the "n" table must not change it);
2. the **sum** of a column of the "n" table before and after;
3. the **number of rows without a match** (`indicator`);
4. the **uniqueness** of the key on the "one" side.

```python
def check_join(left, right, key, how="left"):
    r = left.merge(right, on=key, how=how, indicator=True)
    return {"rows before": len(left), "rows after": len(r),
            "duplicate keys on the right": int(right.duplicated(key).sum()),
            "without a match": int((r["_merge"] == "left_only").sum())}
print(check_join(lines, prod[["product_id", "purchase_cost"]], "product_id"))
```
<!--output-->
```text
{'rows before': 83905, 'rows after': 83905, 'duplicate keys on the right': 0, 'without a match': 0}
```


For the join of the sales lines with the products, the checks made by this function pass: 83,905 rows before and 83,905 after, no duplicate key on the products side (0), no row without a match (0). The fourth check, the sum, then follows by itself: if no row is added or lost, the sum of a column cannot move. **We can go ahead.** Keep this little function: later on, you will see joins that do not pass.

### 2.2.3 Stacking the twelve register files

The shop's register sends **one file per month**. To answer the owner, you have to put them end to end, and that is where the trouble begins: **the format changed during the year**. This phenomenon has a name, **schema drift**: the source evolved (a software update, a change of regional settings) and told nobody.

| Months | File encoding | Separator | Decimal mark | Name of the quantity column | Date | Other differences |
|------------|----------------|---------|---------|--------------|----------------|------------------|
| January to June | `cp1252` (old Windows) | `;` | `,` | "Qty" | `dd/mm/yyyy` | |
| July to September | UTF-8 with a "BOM" | `;` | `,` | "Quantity" | `dd/mm/yy` (2-digit year) | |
| October to December | UTF-8 with a "BOM" | `,` | `.` | "Qty" | `dd/mm/yyyy` | an extra column "Discount (%)", fields in quotation marks |

(The BOM, *byte order mark*, is an invisible signature that some programs place at the start of a UTF-8 file.) Each file begins with **three title rows** (one of them empty), repeats its **header** about every sixty lines (as on each printed "page"), and ends with a **total row**. In all three formats, the day comes before the month: `03/11/2025` is November 3. None of these features is an error; they are **layout conventions** that a program has to know. The most robust approach is to **guess nothing by hand**: **detect** the format of each file, then apply the same steps. First, open the file as bytes and choose the encoding: try UTF-8, and fall back on `cp1252` if the decoding fails.

```python
import io, glob, os
def read_raw(path):
    raw = open(path, "rb").read()
    try:
        text = raw.decode("utf-8-sig")        # "sig": removes the BOM, the byte order mark
    except UnicodeDecodeError:
        text = raw.decode("cp1252")
    rows = text.splitlines()
    sep = ";" if rows[3].count(";") > rows[3].count(",") else ","
    return rows, sep
```

The separator is detected on the header row (the fourth): it has more semicolons than commas in a semicolon file, and the other way around (decimal commas do not appear in the header). Next, read the body as **text** (never an automatic conversion: we convert explicitly), remove the total and the repeated headers, and harmonize the column names.

```python
RENAME = {"Ticket no.": "ticket", "Ticket": "ticket", "Qty": "quantity", "Quantity": "quantity", "Date": "date", "Time": "time",
          "Item": "item", "Category": "category", "Unit price": "unit_price", "Discount (%)": "discount_pct", "Amount": "amount"}
def open_register(path):
    rows, sep = read_raw(path)
    dec = "," if sep == ";" else "."
    total = float(rows[-1].split(sep)[-1].replace(dec, "."))
    df = pd.read_csv(io.StringIO("\n".join(rows[3:-1])), sep=sep, dtype=str, keep_default_na=False).rename(columns=RENAME)
    return df[~df["ticket"].isin(["Ticket no.", "Ticket"])].copy(), total, dec
```

What remains is to **set the types**: numbers (replacing the local decimal mark with a point), whole quantity, date (the format depends on the length of the text: ten characters for a four-digit year, eight for a two-digit year).

```python
def type_register(df, dec, name):
    for c in ["unit_price", "amount", "discount_pct"]:
        df[c] = pd.to_numeric(df[c].str.replace(dec, "."), errors="coerce") if c in df else np.nan
    df["quantity"] = df["quantity"].astype(int)
    df["date"] = pd.to_datetime(df["date"], format="%d/%m/%Y" if len(df["date"].iloc[0]) == 10 else "%d/%m/%y")
    df["file"] = name
    df["order_id"] = df["ticket"].str.lstrip("T").astype(int)
    return df
```

We then apply the same functions to the twelve files, stack them with `pd.concat`, and build a control table **at the same time**: for each file, the **total displayed at the foot** and the **sum of the amounts read**. The total row of the file serves as a **control total**.

```python
pieces, ctrl = [], []
for f in sorted(glob.glob("data/register/register_2025-*.csv")):
    df, total, dec = open_register(f)
    df = type_register(df, dec, os.path.basename(f))
    pieces.append(df)
    ctrl.append((os.path.basename(f), len(df), total, round(df["amount"].sum(), 2), int(df["amount"].isna().sum())))
register = pd.concat(pieces, ignore_index=True)
ctrl = pd.DataFrame(ctrl, columns=["file", "lines", "displayed_total", "sum_read", "empty_amounts"])
ctrl["gap"] = (ctrl["displayed_total"] - ctrl["sum_read"]).round(2)
print(len(register), "lines |", register["file"].nunique(), "files")
print(ctrl.iloc[[0, 3, 6, 9, 11]].to_string(index=False))
```
<!--output-->
```text
12678 lines | 12 files
                file  lines  displayed_total  sum_read  empty_amounts     gap
register_2025-01.csv    955         38882.41  37826.31             36 1056.10
register_2025-04.csv   1013         45832.57  45426.14             31  406.43
register_2025-07.csv    877         41595.82  41035.68             21  560.14
register_2025-10.csv   1138         51321.48  49839.95             38 1481.53
register_2025-12.csv   1694         73384.87  70924.34             63 2460.53
```


Stacked, the twelve files give 12,678 sales lines. But the control table is **clear**: for each file, the sum of the amounts read is **below** the total displayed by the register, by a gap that ranges from \$406 to \$2,461 depending on the month. Over the year, the register announces \$560,973.91, and our table contains only \$547,896.42, which is **\$13,077.49 less**. A join or a read that "works" without an error can lose money in this way, and it is the **total row of the file**, which we could have thrown away with the titles, that revealed it.

Where does the gap come from? The column `empty_amounts` gives the lead: **399 lines (3.1%) have no amount** (an empty cell in the export). Yet a register line contains what it takes to **rebuild** its amount: quantity × unit price, minus the discount. The discount is written only in the files from October to December; before that, it is unknown, and we assume zero (this is an **assumption** to document, which we will test later). The rebuilt amounts are **flagged**, never silently mixed with the amounts read.

```python
register["empty_amount"] = register["amount"].isna()
discount = register["discount_pct"].fillna(0)
register["corrected_amount"] = register["amount"].fillna((register["quantity"] * register["unit_price"] * (1 - discount / 100)).round(2))
register["same_as_previous"] = register.duplicated(["ticket", "date", "time", "item", "category", "quantity", "unit_price", "amount"])
by_file = register.groupby("file")["corrected_amount"].sum().round(2).values
print("gap remaining over the year:", round(by_file.sum() - ctrl["displayed_total"].sum(), 2), "$")
print("lines strictly identical to an earlier line:", int(register["same_as_previous"].sum()))
```
<!--output-->
```text
gap remaining over the year: 3498.68 $
lines strictly identical to an earlier line: 154
```


After the rebuilding, the gap does not disappear: it **changes sign**. Instead of \$13,077 **missing**, there is now \$3,499 **too much** (0.62% of the total). The main cause is the file's second anomaly: lines **strictly identical** to an earlier line, 154 of them, worth \$7,009: some are probably **double scans** at the register.

Should you delete them? The control total says **how many** dollars there are in excess, not **which** lines are, because two identical lines can also be **legitimate**: a customer who buys the same item twice, recorded in two passes. Here is the arithmetic of the two possible decisions.

| Decision | Gap with the register's total |
|---|---|
| keep all the lines (and flag them) | +\$3,499 (+0.62%) |
| delete all the identical lines | −\$3,511 (−0.63%) |

The two errors are of the same size and of opposite sign: neither decision is exact, and the right answer is to **delete nothing without proof**: you **keep** the lines, you **flag** them (`same_as_previous`), and you **write down** the remaining uncertainty (about 0.6% of the register's revenue). At the end of the section, we will open the truth file to find out what really happened.


![Monthly gap between the total displayed at the foot of each register file and the sum of the amounts read: before correction, the empty amounts make money "go missing" (orange bars, positive); after rebuilding, the duplicated lines make too much appear (blue bars, mostly negative).](figures/ch02-register-gaps.png)

### 2.2.4 Reading the website export

The website export is of another kind: one file of order headers (`site_orders.csv`) and one file of lines (`site_lines.csv`), linked by the reference `order_ref`. Everything is written **as text**, and the method is the same: convert nothing automatically, **look** first.

```python
site = pd.read_csv("data/site_orders.csv", dtype=str, keep_default_na=False)
site_lines = pd.read_csv("data/site_lines.csv")
print(site[["order_ref", "created_at", "status", "total", "currency"]].head(4).to_string(index=False))
print(site["status"].value_counts().to_dict())
print(site["currency"].value_counts().to_dict())
```
<!--output-->
```text
 order_ref          created_at status    total currency
WEB-023473 2025-01-01 09:27:00   PAID  34,92 $      USD
WEB-023450 2025-01-01 11:44:00   paid  63,66 $      usd
WEB-023464 2025-01-01 13:14:00   paid 195,40 $      USD
WEB-023465 2025-01-01 14:22:00   paid  81,07 $      USD
{'paid': 3629, 'PAID': 1537, 'Paid': 907, 'cancelled': 186}
{'USD': 4987, 'usd': 643, '$': 629}
```

Three remarks. The **status** of a paid order is written in three ways (`paid`, `PAID`, `Paid`): a comparison with `== "paid"` would leave out 40% of the paid orders. The **currency** is written in three ways too (`USD`, `usd`, `$`): a single currency in reality, but a `groupby` on the raw column would make three groups of it. And the **amount** is a text, with or without a symbol, with a comma or a point depending on the row: `"34,92 $"`, `"158.42"`. The sneakiest problem is elsewhere: let us look at the order of magnitude of the amount month by month, after a conversion that ignores any exotic format for now.

```python
site["raw"] = pd.to_numeric(site["total"].str.replace("$", "").str.replace(" ", "").str.replace(",", "."), errors="coerce")
site["datetime"] = pd.to_datetime(site["created_at"].str.replace("Z", "", regex=False), format="ISO8601")
site["month"] = site["datetime"].dt.month
medians = site[site["customer_email"].str.lower() != "test@example.com"].groupby("month")["raw"].median().round(0)
print(medians.loc[7:11].to_string())
```
<!--output-->
```text
month
7       91.0
8       87.0
9     1741.0
10    8426.0
11    7190.0
```


Here is an anomaly that **only an order-of-magnitude check** detects: the **median amount** is \$87 in August, \$1,741 in September, and \$8,426 in October. Nobody sold \$8,000 worth of candles in a typical order: from a certain date on, the platform exports the amounts **in cents**. The break coincides with another change, a discreet one: from September 15, the text of the date ends with a `Z` (ISO 8601, UTC time), which it did not before. An update of the website changed **two things at once**, and announced neither. The hypothesis to test: *the amounts are in cents exactly when the date carries the `Z`*. The raw median is \$83 without the `Z` and \$7,901 with it.

We **test the hypothesis** in the only convincing way: correct, then **compare with another source**, here the sum of the detail lines of each order, which is independent of the total amount in the header.

```python
site["in_utc"] = site["created_at"].str.endswith("Z")
site["total_num"] = np.where(site["in_utc"], site["raw"] / 100, site["raw"])
site_lines["amount"] = (site_lines["qty"] * site_lines["unit_price"] * (1 - site_lines["discount_pct"] / 100)).round(2)
sum_lines = site_lines.groupby("order_ref")["amount"].sum().rename("sum_lines")
test = site[site["customer_email"].str.lower() != "test@example.com"].drop_duplicates("order_ref").merge(sum_lines, on="order_ref", how="left")
print("orders whose total equals the sum of the lines:", round(((test["total_num"] - test["sum_lines"]).abs() < 0.011).mean() * 100, 1), "%")
```
<!--output-->
```text
orders whose total equals the sum of the lines: 100.0 %
```


Of 6,078 orders, **100%** have a total equal to the sum of their lines: the hypothesis "cents if and only if `Z`" is confirmed, to the cent. The **date** itself remains to be examined. A `Z` means "UTC time": if that were really the case, the order times should shift by one or more hours compared with those before the update, since the shop is not on UTC time. Let us compare the average hour of the orders before and after.

```python
mean_hour = site.assign(h=site["datetime"].dt.hour).groupby("in_utc")["h"].mean().round(2)
print(mean_hour.to_dict())
```
<!--output-->
```text
{False: 15.45, True: 15.37}
```


The average hour (in decimal hours) is 15.45 before and 15.37 after: **no shift**. So the `Z` is a label with no effect on the times: the timestamps stayed in local time despite the label. We will treat them as local times, **documenting** the assumption (and reporting it to the person in charge of the website). This way of reasoning, testing a hypothesis on the distribution rather than believing it, is worth more than any time zone conversion made "just in case".

What remains is to **filter**. Three categories of rows are not sales: the **test orders** (address `test@example.com`), the **export duplicates** (the same reference twice: the export was run again), and the **canceled orders**. We remove them **in this order, counting what we remove**, so that we can account for it.

```python
site["email_norm"] = site["customer_email"].str.strip().str.lower()
n0 = len(site)
s1 = site[site["email_norm"] != "test@example.com"]
s2 = s1.drop_duplicates("order_ref")
s3 = s2[s2["status"].str.lower() != "cancelled"]
print("raw export:", n0, "| without tests:", len(s1), "| without duplicates:", len(s2), "| without canceled:", len(s3))
site_orders = site.assign(is_test=site["email_norm"] == "test@example.com", is_duplicate=site.duplicated("order_ref"), status_norm=site["status"].str.lower())
```
<!--output-->
```text
raw export: 6259 | without tests: 6199 | without duplicates: 6078 | without canceled: 5897
```


The export contains 6,259 rows; we remove 60 tests, 121 duplicates, and 181 canceled orders, which leaves **5,897 orders** (\$600,164.13 of revenue). The canceled orders amounted to \$17,551.32: they were not sold, and counting them would inflate revenue.

> 💡 **Intuition.** An export is not a fact, it is a **document** produced by a piece of software, with its conventions and its accidents. Before calculating with it, **read it as you would read a report**: what does it contain, what does each row mean, what has changed? The two accidents of this export (the cents, the duplicates) are detected by **orders of magnitude** and by **counting**, not by reading row after row.

### 2.2.5 Linking the sales to the products: the join that multiplies

The register records neither a product number nor a purchase cost, only the **name of the item** and its unit price. To compute a margin, we have to find the product in the products table. The first idea is to join **on the name**, normalized with the function `text_key` from section 2.1.6.

```python
products = pd.read_csv("data/products.csv")
register["name_key"] = register["item"].map(text_key)
products["name_key"] = products["product_name"].map(text_key)
by_name = register.merge(products[["name_key", "product_id", "purchase_cost"]], on="name_key", how="left")
print("lines before:", len(register), "| after the join on the name:", len(by_name))
try:
    register.merge(products[["name_key", "product_id"]], on="name_key", validate="m:1")
except Exception as e:
    print(type(e).__name__, ":", str(e).splitlines()[0])
```
<!--output-->
```text
lines before: 12678 | after the join on the name: 25356
MergeError : Merge keys are not unique in right dataset; not a many-to-one merge
```


The number of rows **doubles**: from 12,678 to 25,356. The cause, seen in 2.1.6: **each product name is carried by two products**, so each register line ends up associated with both. Revenue, recomputed on this table, would go from \$547,896 to \$1,095,793. This is the classic trap of the **n–n** join: no error, a result that is **twice too large**. The parameter `validate="m:1"` catches it, with a clear message (the last line displayed above); that is why you should **always** declare it.

What can we do? Look for a **second element for the key**. The two products that share a name have **different prices** (with one exception, see below): the price of the register line should equal the price in the product list plus the 3% rise of January 1, 2025, which lets us decide between them. Joining on a **price** raises a technical problem: decimal numbers are not always exactly equal (rounding). So we join on the name, then **filter** the candidates whose price is "close enough" (within one cent).

```python
products["price_2025"] = (products["selling_price"] * 1.03).round(2)
c = register.reset_index().merge(products[["name_key", "product_id", "price_2025", "purchase_cost"]], on="name_key")
c = c[(c["unit_price"] - c["price_2025"]).abs() < 0.011]
n = c.groupby("index").size()
print("lines matched to a single product:", int((n == 1).sum()), "| ambiguous:", int((n > 1).sum()), "| without a candidate:", len(register) - len(n))
```
<!--output-->
```text
lines matched to a single product: 12452 | ambiguous: 226 | without a candidate: 0
```


With the price, **12,452 lines** find a **single** product, none is without a candidate, and 226 remain **ambiguous**. These correspond to one pair of products, numbers 62 and 72 (both called "Notepad matte"), which have **exactly the same price** (\$2.90) **and the same purchase cost** (\$1.53 for both): **nothing** in the register line can tell which product it is. Two consequences:

- the identity of the product remains **unknown** for these 226 lines: we leave `product_id` **empty** rather than drawing lots;
- but the **margin is not affected**, since the two products have the same cost: we can fill in the mean of the candidates' costs. This is an **ambiguity with no consequence for the question asked**, and that is what you should write (it would have one for a question about the stock of each product).

We store this result in the register table: the product number when it is unique, the purchase cost in every case.

```python
unique = n[n == 1].index
register["product_id"] = np.nan
register.loc[unique, "product_id"] = c[c["index"].isin(unique)].set_index("index")["product_id"]
register["purchase_cost"] = c.groupby("index")["purchase_cost"].mean()
print(register[["item", "unit_price", "product_id", "purchase_cost"]].head(3).to_string(index=False))
print("lines without product_id:", int(register["product_id"].isna().sum()), "| without a cost:", int(register["purchase_cost"].isna().sum()))
```
<!--output-->
```text
         item  unit_price  product_id  purchase_cost
Skillet matte       40.07         2.0          21.47
   Rug nordic       64.79        26.0          28.56
Teapot rustic       52.43         5.0          24.65
lines without product_id: 226 | without a cost: 0
```


For the website, the question does not arise: the lines carry a **product reference** (`sku`, such as `P043`) that directly contains the product number. A real key is worth more than the best reconstruction: if you can get an identifier from the source rather than a label, **ask for it**.

> ⚠️ **Pitfall: items with the same name.** In our data, this is a by-product of how they were made; in real life, it is common (two customers named "Smith", two items called "Blue cushion" in different sizes). **A name is never a key.** When you are forced to join on a label, test the uniqueness of the key (`validate=`), add a second criterion, and **count** what remains ambiguous.


![Number of register lines before and after the join with the products: the join on the name alone doubles the lines; adding the price to the key restores a single product, except for one pair of indistinguishable products.](figures/ch02-join-row-counts.png)

### 2.2.6 Harmonizing and stacking: the sales table

The two sources are now clean. To stack them, they must have the **same schema**: same column names, same types, same units. You **design it first**, like a contract.

| Common column | Definition | Register | Website |
|------------------------------|---------------------|------------------------------|------------------------------|
| `source`, `channel` | where the line comes from | `register`, `Shop` | `website`, `Website` |
| `order_id` | order number | ticket number without the `T` | reference without `WEB-` |
| `date` | day of the sale | date of the ticket | date of the timestamp |
| `product_id`, `product_name`, `category` | product, in normalized writing | rebuilt (2.2.5); name and category taken from the product list | `sku` converted; name and category taken from the product list |
| `quantity`, `unit_price`, `discount_pct` | as in the source | discount known only in the last quarter | `qty`, `unit_price`, `discount_pct` |
| `amount` | amount paid, with tax, **in dollars** | read, or rebuilt | quantity × price × (1 − discount) |
| `purchase_cost` | unit purchase cost | from the product list | from the product list |
| `rebuilt_amount`, `same_as_previous` | **quality flags** | yes / line identical to an earlier one | no |

The schema is the **contract** between the sources and the analysis: if a column cannot be filled honestly, you leave it **empty** rather than giving it a plausible value. Let us build the register part first. The name and the category come from the **product list** (a single way of writing each product, where the register sometimes uses capitals).

```python
name_ref = products.drop_duplicates("name_key").set_index("name_key")[["product_name", "category"]]
s_register = register.drop(columns=["category"]).join(name_ref, on="name_key")
s_register = s_register.assign(source="register", channel="Shop", amount=s_register["corrected_amount"], rebuilt_amount=s_register["empty_amount"])
print(s_register[["order_id", "product_name", "category", "quantity", "amount", "rebuilt_amount"]].head(3).to_string(index=False))
```
<!--output-->
```text
 order_id  product_name category  quantity  amount  rebuilt_amount
    23468 Skillet matte Cookware         1   40.07           False
    23468    Rug nordic     Home         1   64.79           False
    23458 Teapot rustic Cookware         1   52.43           False
```

Then the website part: keep only the valid orders, link the lines to their order, convert the product reference, compute the amount, and add the name, category, and cost from the product list with an **m:1** join (verified).

```python
ok = site_orders[~site_orders["is_test"] & ~site_orders["is_duplicate"] & (site_orders["status_norm"] != "cancelled")]
ls = site_lines.merge(ok[["order_ref", "datetime"]].assign(order_id=ok["order_ref"].str[4:].astype(int)), on="order_ref", validate="m:1")
ls = ls.assign(product_id=ls["sku"].str[1:].astype(int), quantity=ls["qty"])      # unit_price and discount_pct already have the right name
s_website = ls.merge(products[["product_id", "product_name", "category", "purchase_cost"]], on="product_id", validate="m:1")
s_website = s_website.assign(source="website", channel="Website", date=s_website["datetime"].dt.normalize(), rebuilt_amount=False, same_as_previous=False)
print("lines of valid orders:", len(ls), "| lines after the product join:", len(s_website))
```
<!--output-->
```text
lines of valid orders: 13510 | lines after the product join: 13510
```

All that is left is to **stack** the two parts, keeping only the columns of the contract, in the same order, then to compute the margin (2.1.2).

```python
cols = ["source", "channel", "order_id", "date", "product_id", "product_name", "category", "quantity", "unit_price", "discount_pct", "amount",
        "purchase_cost", "rebuilt_amount", "same_as_previous"]
sales = pd.concat([s_register[cols], s_website[cols]], ignore_index=True)
sales["margin_before_tax"] = sales["amount"] / 1.20 - sales["quantity"] * sales["purchase_cost"]
summary = sales.groupby("channel").agg(lines=("amount", "size"), orders=("order_id", "nunique"), revenue=("amount", "sum"), margin=("margin_before_tax", "sum"))
print(summary.round(0).to_string())
```
<!--output-->
```text
         lines  orders   revenue    margin
channel                                   
Shop     12678    5442  564473.0  178813.0
Website  13510    5897  600164.0  189431.0
```


**The table the owner asked for exists**: 26,188 sales lines for 2025, with the product, the category, the amount, the purchase cost, and the margin (37.9% of revenue before tax overall). The register has 5,442 orders for \$564,473 and the website 5,897 orders for \$600,164. But **a table is not reliable just because it was built without an error**: it now has to be checked.

![Preparation pipeline of the 2025 sales.](figures/ch02-pipeline.png)


### 2.2.7 Checking: compare with the database, then open the truth

To check the sales table, you need an **independent point of comparison**. Here, we have one: the database of Volume I (`orders` and `order_lines`), which contains the same sales as the management system recorded them. We compare, **channel by channel**, the revenue of our table with that of the database.

```python
ord_b = pd.read_csv("data/orders.csv", parse_dates=["order_date"])
base = lines.merge(ord_b[["order_id", "order_date", "channel"]], on="order_id", validate="m:1")
base = base[base["order_date"].dt.year == 2025]
comp = pd.DataFrame({"sales_table": sales.groupby("channel")["amount"].sum(), "database": base.groupby("channel")["amount"].sum()}).dropna()
comp["gap"] = comp["sales_table"] - comp["database"]
comp["gap_pct"] = comp["gap"] / comp["database"] * 100
print(comp.round(2).to_string())
```
<!--output-->
```text
         sales_table   database       gap  gap_pct
channel                                           
Shop       564472.59  560973.91   3498.68     0.62
Website    600164.13  617715.45 -17551.32    -2.84
```


Two gaps, **two explanations** to produce. For the **Shop**, the table exceeds the database by \$3,498.68 (+0.62%): this is exactly the gap with the control total in 2.2.3, that is, the identical lines **and** the approximate rebuilding of the amounts. For the **Website**, the table is **below** the database by \$17,551.32 (2.8%): this is the sum of the canceled orders removed in 2.2.4 (\$17,551.32), which exist in the database but are not sales. A gap is acceptable only **if it is explained**.

Now let us open the **truth**. The file `truth_register.csv` gives, for each line of each file, the number of the original order line and whether it is a real double scan. This tells us **what our decisions were worth**, something impossible in real life.

```python
truth = pd.read_csv("data/truth_register.csv")
register["position"] = register.groupby("file").cumcount(); truth["position"] = truth.groupby("file").cumcount()
rt = register.merge(truth[["file", "position", "line_id", "is_duplicate"]], on=["file", "position"], validate="1:1")
rt["true_amount"] = rt["line_id"].map(lines.set_index("line_id")["amount"])
ident = rt[rt["same_as_previous"]]
print("identical lines:", len(ident), "| real double scans:", int(ident["is_duplicate"].sum()), "| legitimate repeats:", int((ident["is_duplicate"] == 0).sum()))
empty = rt[rt["empty_amount"] & (rt["is_duplicate"] == 0)]
print("empty amounts: rebuilt", round(empty["corrected_amount"].sum(), 2), "$ | true", round(empty["true_amount"].sum(), 2), "$")
```
<!--output-->
```text
identical lines: 154 | real double scans: 67 | legitimate repeats: 87
empty amounts: rebuilt 16445.46 $ | true 16203.78 $
```


The truth sheds light on our choice. Of the 154 identical lines, only **67** are real double scans; **87** are legitimate repeats. Deleting all the identical lines would therefore have removed 87 real sales. By deleting nothing, we kept 67 lines too many, worth \$3,257: this is the bulk of the Shop's \$3,499 gap. The rest, \$242, comes from rebuilding the empty amounts: we assumed a discount of zero before October, and the rebuilt amount (\$16,445.46) slightly exceeds the true one (\$16,203.78), because there were discounts. **Neither of our two assumptions was perfect, and the total error stays at 0.62%**: that is what you write in the method note, and it is enough for the owner's question (the margin by category), but it would not be acceptable for an accounting reconciliation to the cent (chapter 3).

### 2.2.8 Looking for what is missing: anti-joins

A join tells you not only what **is found**, but also what **is not**. The **anti-join** (the rows of a table that have **no** match in the other) is the tool for finding what is missing. You get it with `indicator=True` and then a filter on `left_only`; `isin`, negated, does the same job on a single column. Three questions, in this spirit.

**Do all the website's references exist in the database?** We join the references of the export to those of the database (which are written `WEB-` followed by the number on six digits).

```python
refs_base = "WEB-" + ord_b["order_id"].astype(str).str.zfill(6)
anti = site[["order_ref"]].drop_duplicates().merge(refs_base.rename("order_ref"), on="order_ref", how="left", indicator=True)
print("export references absent from the database:", int((anti["_merge"] == "left_only").sum()), "| examples:", anti.loc[anti["_merge"] == "left_only", "order_ref"].head(3).tolist())
reverse = ord_b[(ord_b["channel"] == "Website") & (ord_b["order_date"].dt.year == 2025)]
print("2025 Website orders of the database absent from the export:", int((~("WEB-" + reverse["order_id"].astype(str).str.zfill(6)).isin(site["order_ref"])).sum()))
```
<!--output-->
```text
export references absent from the database: 60 | examples: ['WEB-T0011', 'WEB-T0015', 'WEB-T0014']
2025 Website orders of the database absent from the export: 0
```


The 60 references absent from the database are **test orders** (their number begins with `WEB-T`): the anti-join would have found them even without the email address. In the other direction, **no** order of the database is absent from the export: nothing was lost in the extraction.

**What share of the business is in neither of the two files?** The owner asked for "the register and the website". Yet the shop also sells through a third channel, social media: the database shows it.

```python
revenue_channels = base.groupby("channel")["amount"].sum()
covered = revenue_channels[["Shop", "Website"]].sum()
print("share of 2025 revenue covered by the register and the website:", round(covered / revenue_channels.sum() * 100, 1), "%")
print("revenue of the Social channel, absent from both sources:", round(revenue_channels["Social"], 0), "$")
```
<!--output-->
```text
share of 2025 revenue covered by the register and the website: 89.0 %
revenue of the Social channel, absent from both sources: 146074.0 $
```


The two sources cover **89%** of 2025 revenue: the Social channel, \$146,074 (11%), has **no source** in the files we were given. This is something to **tell the owner** before she presents the table as "all the sales".

**Do the website's email addresses find the customers of the CRM?** Joining the website's orders to the customers of the CRM goes through the email address. Let us first try on the **raw** spelling, then on a **normalized** one (spaces removed, lowercase).

```python
crm = pd.read_csv("data/crm_customers.csv", dtype=str, keep_default_na=False)
valid = site[site["email_norm"] != "test@example.com"].drop_duplicates("order_ref")
raw_ok = valid["customer_email"].isin(set(crm["email"]))
norm_ok = valid["email_norm"].isin(set(crm["email"].str.strip().str.lower()))
print("emails found in the CRM: raw", round(raw_ok.mean() * 100, 1), "% | normalized", round(norm_ok.mean() * 100, 1), "%")
```
<!--output-->
```text
emails found in the CRM: raw 87.7 % | normalized 100.0 %
```


On the raw spelling, **750 orders** out of 6,078 do not find their customer (an 87.7% success rate): capital letters, extra spaces. After a normalization in two operations, everything is found (100%). This difference illustrates the principle of any join on text: **normalize before joining**, then measure the match rate.

> ✅ **Key takeaways.** The search for what is absent, with an **anti-join** or a comparison by group, is not an accessory: it is the way to answer "*what is missing?*", the question the owner did not think of asking (the Social channel), and "*what should not be there?*" (the test orders).

### 2.2.9 The same result with three tools

A sales table of this importance is cross-checked with **another tool**, not with the same code run again. We write the table to a file, then compute the same summary (lines and revenue by channel and by month) with **DuckDB** (SQL) and with **R**, and compare with pandas.

```python
sales["month"] = sales["date"].dt.strftime("%Y-%m")
sales.to_csv(os.path.join(TMP2, "sales.csv"), index=False)
os.environ["TMP2"] = TMP2
q = f"select channel, strftime(date, '%Y-%m') as month, count(*) as lines, round(sum(amount), 2) as revenue from '{TMP2}/sales.csv' group by 1, 2 order by 1, 2"
sql = duckdb.sql(q).df()
pdm = sales.groupby(["channel", "month"]).agg(lines=("amount", "size"), revenue=("amount", "sum")).round(2).reset_index()
print("DuckDB = pandas:", bool((sql["lines"].values == pdm["lines"].values).all() and np.allclose(sql["revenue"].values, pdm["revenue"].values)))
```
<!--output-->
```text
DuckDB = pandas: True
```

And the same calculation in **R**, with `dplyr` (joins and groupings are written much as in pandas: Volume I, section 4.2); R writes its result to a file, which Python reads back to compare.

```r
library(dplyr, warn.conflicts = FALSE)
v <- read.csv(file.path(Sys.getenv("TMP2"), "sales.csv"))
r <- v |> group_by(channel, month) |> summarise(lines = n(), revenue = round(sum(amount), 2), .groups = "drop")
write.csv(r, file.path(Sys.getenv("TMP2"), "sales_r.csv"), row.names = FALSE)
print(as.data.frame(r |> group_by(channel) |> summarise(lines = sum(lines), revenue = round(sum(revenue), 0))))
```
<!--output-->
```text
  channel lines revenue
1    Shop 12678  564473
2 Website 13510  600164
```

```python
r = pd.read_csv(os.path.join(TMP2, "sales_r.csv"))
print("R = pandas:", bool((r["lines"].values == pdm["lines"].values).all() and np.allclose(r["revenue"].values, pdm["revenue"].values)))
```
<!--output-->
```text
R = pandas: True
```


Three tools, one and the same result. If DuckDB or R had given a gap, the first hypothesis would not have been "the tool is wrong" but "*I did not ask both for the same thing*": a different date filter, a join that duplicates, a rounding. It is this search for the **difference in the question** that makes a cross-check valuable.

> ✅ **Key takeaways.**
> - **Joining** adds columns, **stacking** adds rows; the **type** of join is a choice of analysis, and `indicator=True` is its diagnostic.
> - At each join, **four checks**: rows before and after, sum before and after, rows without a match, uniqueness of the key. `validate=` turns the assumption about cardinality into a **check**.
> - An **n–n** join multiplies the rows **without an error**: a name is never a key; add a criterion and **count** the ambiguities that remain.
> - A source that **drifts** (encoding, separator, decimal mark, unit) is read by **detecting** its format, not by guessing it; the **total row** of a file is a free control total.
> - **Delete nothing without proof**: keep, flag, and document the remaining uncertainty (here less than 1%).
> - A gap is acceptable only when it is **explained**; an **anti-join** looks for what is missing or extra (test orders, lost orders).
> - Two tools are better than one: DuckDB and R found the pandas numbers again.

> 📒 **Practice.** Workbook, chapter 2: applications 2.3 to 2.6, exercises 2.5 to 2.8.


## 2.3 Aggregating and restructuring

The sales table has more than twenty-six thousand lines, and the owner will read none of them. What she wants are numbers **at another level of detail**: by month, by channel, by category, by customer. **Aggregating** means going from a fine level to a coarser one by **summarizing**: summing, counting, averaging. It is the analyst's most frequent operation, and the one that hides the most traps, because **each level of detail has its own definition of "the number of…"**. This section teaches you to reason about the **grain** of a table, to aggregate without counting twice, to compute shares, ranks, and running totals, to organize tables into **facts and dimensions**, and to verify with a **control total** that nothing has moved.

### 2.3.1 The grain of a table and the change of grain

The **grain** of a table is what **one row** represents. In our sales table, a row is a **sales line** (an item, in an order). An order has several lines; a customer places several orders. Three levels, hence three grains:

| Grain | One row represents… | Examples of columns | Number of rows in 2025 (sources of the chapter) |
|---|---|---|---|
| **line** | an item sold | product, quantity, amount | 26,188 (register and website) |
| **order** | a basket | date, channel, total amount, number of items | 11,339 |
| **customer** | a person | number of orders, revenue, last date | 3,875 customers who bought (database) |

Going from a fine grain to a coarse one is **aggregation**; going the other way is impossible (you cannot recover the lines from the totals). So you must **keep the finest table** and build the others from it, never the reverse. And at each change of grain, the same words no longer stand for the same things: "number of orders" is a **count of distinct values** at the line grain, and a simple **count of rows** at the order grain.


An honest remark: the table `sales` (register and website) **does not contain the customer**. The register does not record who buys, and the website provides an email address that can be linked to the CRM, but not with certainty (section 2.5). For the "customer" level, we will therefore start again from the **database** of Volume I, which carries `customer_id` on each order. This is an example of the rule: **you can only aggregate by what the table contains**.

### 2.3.2 `groupby` and `agg`: counting without counting twice

The tool is `groupby` followed by `agg`, with **named aggregates**: the name of the result column, then the source column and the function, as in `revenue=("amount", "sum")`. Here, by channel and by month, are revenue, the number of lines, the number of **distinct orders**, the average order value, and the margin rate.

```python
by_month = sales.groupby(["channel", "month"]).agg(revenue=("amount", "sum"), lines=("amount", "size"),
                                                   orders=("order_id", "nunique"), margin=("margin_before_tax", "sum"))
by_month["average_order"] = by_month["revenue"] / by_month["orders"]
by_month["margin_rate"] = by_month["margin"] / (by_month["revenue"] / 1.20)
print(by_month.loc["Website"].tail(3).round(2).to_string())
```
<!--output-->
```text
          revenue  lines  orders    margin  average_order  margin_rate
month                                                                 
2025-10  54999.72   1214     514  17848.28         107.00         0.39
2025-11  62884.28   1552     693  19364.05          90.74         0.37
2025-12  87496.07   1995     882  28616.09          99.20         0.39
```


Three definitions not to confuse. The **number of lines** (`size`) counts sales lines: 1,995 in December for the website. The **number of orders** (`nunique` on `order_id`) counts baskets: 882. The **average order value** is **revenue divided by the number of orders** (\$87,496 / 882 = \$99.20), and **not** the average amount of a line, which would be about half as large. December's margin rate (39.2%) is, as in 2.1.2, a ratio of sums.

There is, however, a subtler trap than the choice of the function: some counts **do not add up**. An order belongs to **a single** month, so the number of distinct orders in a year is indeed the sum of the monthly numbers. A customer, though, can buy in several months. Let us compare, with the database, the sum of the distinct customers month by month and the number of distinct customers over the year.

```python
v25["month"] = v25["order_date"].dt.month
monthly = v25.groupby("month")["customer_id"].nunique()
print("sum of the distinct customers of each month:", int(monthly.sum()))
print("distinct customers of the year:", v25["customer_id"].nunique())
print("sum of the distinct orders by month:", int(v25.groupby("month")["order_id"].nunique().sum()), "| distinct orders of the year:", v25["order_id"].nunique())
```
<!--output-->
```text
sum of the distinct customers of each month: 10621
distinct customers of the year: 3875
sum of the distinct orders by month: 12946 | distinct orders of the year: 12946
```


The sum of the monthly customers (10,621) is **2.7 times** the real number of customers (3,875): customers who come back are counted as many times as there are different months in which they buy. **A distinct count is additive only if the groups do not overlap.** Rule of thumb: an "all months" total of a number of customers is recomputed **from the data**; it is **never** deduced from a column of monthly totals.

> ⚠️ **Pitfall: adding up averages, rates, distinct counts.** **Sums** add up; **averages**, **ratios**, and **distinct counts** do not. To rebuild a higher level from a lower one, keep the **components** (sum and count, numerator and denominator) and compute the ratio again.

### 2.3.3 `transform`: an aggregate without losing the rows

`agg` **reduces**: one row per group. `transform` computes the same aggregate, but **copies it onto each row** of the group: the number of rows does not change. It is the tool for everything that compares a row with its group: a **share of the total**, a **gap from the mean**, a **rank**.

```python
n_before = len(sales)
sales["month_revenue"] = sales.groupby("month")["amount"].transform("sum")
sales["share_of_month"] = sales["amount"] / sales["month_revenue"]
sales["rank_in_category"] = sales.groupby("category")["amount"].rank(method="dense", ascending=False)
t = sales.groupby(["month", "channel"])["share_of_month"].sum().unstack()
print(t.tail(3).round(3).to_string())
print("rows before / after transform:", n_before, len(sales))
```
<!--output-->
```text
channel   Shop  Website
month                  
2025-10  0.483    0.517
2025-11  0.492    0.508
2025-12  0.457    0.543
rows before / after transform: 26188 26188
```


Each line now carries the share it represents in its month; by summing these shares by channel, we find each channel's share: in December, the Shop accounts for 45.7% and the Website for 54.3% of the revenue of the two sources (the shares add up to 1, which is **a check**). The last line displayed shows, before and after, that `transform` **keeps all the rows**, unlike `agg`.

The **rank** (`rank`) calls for a decision about presentation: `method="dense"` gives 1, 2, 2, 3 when there is a tie (no "hole"), whereas `method="min"` would give 1, 2, 2, 4. Choose according to the use, and **write it down**.

### 2.3.4 From the line grain to the order grain, then to the customer grain

Building the orders table, then the customers table, takes two successive aggregations. Each row of the customers table **summarizes** what the customer did: how many orders, how much revenue, when they last bought (the **recency**), and in which channel they buy most often (counted here in sales lines; in case of a tie, the first channel in alphabetical order).

```python
end = pd.Timestamp("2025-12-31")
customers_2025 = v25.groupby("customer_id").agg(order_count=("order_id", "nunique"), revenue=("amount", "sum"),
                                                first=("order_date", "min"), last=("order_date", "max"))
customers_2025["recency_days"] = (end - customers_2025["last"]).dt.days
customers_2025["main_channel"] = v25.groupby("customer_id")["channel"].agg(lambda s: s.mode().iloc[0])
print(customers_2025.describe().loc[["mean", "50%", "max"], ["order_count", "revenue", "recency_days"]].round(1).to_string())
```
<!--output-->
```text
      order_count  revenue  recency_days
mean          3.3    341.9          91.5
50%           2.0    233.2          53.0
max          25.0   3382.3         364.0
```


The mean number of orders (3.3) is higher than the median (2): a few very active customers (up to 25 orders) pull the mean up, and 32% of the customers bought **only once** in 2025. The median spending is \$233, and the median time since the last order is 53 days: all things that customer **segmentation** (Volume III of this series) will know how to use.

Each change of grain is **checked**. The three tables must carry the **same revenue** and the **same number of orders**.

```python
v25_orders = v25.groupby("order_id", as_index=False).agg(revenue=("amount", "sum"), customer_id=("customer_id", "first"))
print("revenue of the lines:", round(v25["amount"].sum(), 2), "| of the orders:", round(v25_orders["revenue"].sum(), 2), "| of the customers:", round(customers_2025["revenue"].sum(), 2))
print("orders:", v25["order_id"].nunique(), "=", len(v25_orders), "=", int(customers_2025["order_count"].sum()))
```
<!--output-->
```text
revenue of the lines: 1324763.72 | of the orders: 1324763.72 | of the customers: 1324763.72
orders: 12946 = 12946 = 12946
```

One last point: the customers table contains only **those who bought in 2025**. If you want to talk about **all** the customers (for example, "what share is inactive?"), you have to start from the full customers table and make a **left** join: customers with no purchase will have blanks, which you must **replace with zero for the counters** (number of orders, revenue), but **not** for the recency (a customer who has never bought does not have a recency of zero days). This joins the trap of 2.1.7: the meaning of a blank depends on the column.

### 2.3.5 Fact table and dimensions

One way of organizing tables, very common in analytics, avoids copying everything everywhere: the **star schema**. In the center, a **fact table**: what happens and is measured (a sales line, with its amounts and quantities). Around it, the **dimensions**: the "axes" along which you look at the facts (the product, the date, the channel, the customer). Each fact carries, for each dimension, a **key** that points to one row of the dimension.


![Star schema: a fact table (the sales lines) surrounded by dimensions (date, product, channel, customer), linked by keys.](figures/ch02-star.png)

Why organize tables this way? Because it **separates what changes often** (the sales, added every day) from **what changes rarely** (the product list, the calendar), and because it settles the question of the grain: the fact table has **one** grain, and the dimensions have **their own**. A join between facts and a dimension is **n–1** by construction: the key of the dimension is unique, so the number of fact rows does not change, and you can **verify** it. Here is the date dimension of 2025, a calendar with one row per day, joined to the fact table.

```python
dim_date = pd.DataFrame({"date": pd.date_range("2025-01-01", "2025-12-31")})
dim_date["quarter"] = dim_date["date"].dt.quarter
dim_date["iso_week"] = dim_date["date"].dt.isocalendar().week
dim_date["weekend"] = dim_date["date"].dt.dayofweek >= 5
f = sales.merge(dim_date, on="date", how="left", validate="m:1")
print("rows before / after:", len(sales), len(f), "| dates without a match:", int(f["quarter"].isna().sum()))
print(f.groupby("quarter")["amount"].sum().round(0).to_dict())
```
<!--output-->
```text
rows before / after: 26188 26188 | dates without a match: 0
{1: 225285.0, 2: 273107.0, 3: 274942.0, 4: 391302.0}
```


The join keeps the 26,188 lines, with no orphan date: the quarter is added to each line in a single step (the fourth quarter brings in \$391,302 against \$225,285 for the first). The **calendar** offers something else: it lists **all** the days, including those when nothing was sold. Here both the Shop and the Website have sales on 365 days out of 365: no empty day. But in a series where a day was missing, it is **the date dimension that would show it**, whereas a `groupby` on the fact table would simply produce **no row** for that day (and a line chart would join the points around it without saying anything).

> 💡 **Intuition.** A fact table answers "*how much?*", a dimension answers "*by what?*". When a question contains "by…" (by month, by category, by channel), it names a dimension.

### 2.3.6 Running totals, moving averages, and comparisons over time

A daily series is noisy (Saturdays are strong, Sundays weak); two tools smooth it or **accumulate** it. The **running total** (`cumsum`) gives the revenue since the start of the year, useful for comparing with a target. The **moving average** (`rolling`) replaces each day with the mean of the last seven days: a window of **seven** days contains exactly one of each day of the week, which removes the weekly effect.

```python
daily = sales.groupby(["channel", "date"])["amount"].sum().unstack("channel").fillna(0)
daily["total"] = daily.sum(axis=1)
daily["running"] = daily["total"].cumsum()
daily["avg7"] = daily["total"].rolling(7, min_periods=7).mean()
print(daily[["total", "running", "avg7"]].iloc[[0, 6, 7, -1]].round(0).to_string())
```
<!--output-->
```text
channel      total    running    avg7
date                                 
2025-01-01  2086.0     2086.0     NaN
2025-01-07  1969.0    17511.0  2502.0
2025-01-08  2552.0    20063.0  2568.0
2025-12-31  2838.0  1164637.0  4778.0
```


Cumulative revenue reaches \$1,164,637 on December 31 (exactly the sum of the table: a running total **ends with the total**, another check). The moving average begins only on the seventh day: the first six values are **empty**, because `min_periods=7` refuses to compute on an incomplete window; a blank is better than a misleading value. It stands at \$3,208 per day in mid-June and \$4,860 in mid-December. The same running total is written in SQL with a **window function** (`sum(...) over (order by date)`, Volume I, section 3.3.5); computed with DuckDB on the file written in 2.2.9, it gives the same series.


![On the left, cumulative revenue for 2025 (register and website); on the right, daily revenue and its seven-day moving average, which removes the day-of-the-week effect.](figures/ch02-running-total.png)

### 2.3.7 The control total: nothing has moved

To aggregate is to summarize, and therefore to **lose** detail; but you must lose **neither money nor rows**. A set of **invariant checks** verifies that the quantities that should be conserved are conserved: revenue is the same at every level (line, month, channel, order), no amount is empty, no line is without a date. We make a small function of it, to **run again at each change** in the pipeline.

```python
def checks(table):
    total = table["amount"].sum()
    return {"revenue by channel = total revenue": np.isclose(table.groupby("channel")["amount"].sum().sum(), total),
            "revenue by month = total revenue": np.isclose(table.groupby("month")["amount"].sum().sum(), total),
            "revenue by order = total revenue": np.isclose(table.groupby(["channel", "order_id"])["amount"].sum().sum(), total),
            "no empty amount": table["amount"].notna().all(),
            "no order without a date": table["date"].notna().all()}
print(pd.Series(checks(sales)).to_string())
```
<!--output-->
```text
revenue by channel = total revenue    True
revenue by month = total revenue      True
revenue by order = total revenue      True
no empty amount                       True
no order without a date               True
```

All the checks pass. Their value shows when something **breaks**. Let us deliberately repeat the mistake of 2.2.5: join the sales to the products **on the name alone**, then run the checks again on the resulting table.

```python
faulty = sales.merge(prod[["product_name", "purchase_cost"]], on="product_name", suffixes=("", "_cat"))
print("lines:", len(sales), "->", len(faulty), "| revenue:", round(sales["amount"].sum()), "->", round(faulty["amount"].sum()))
print("check 'revenue by channel = total revenue' on the faulty table:", bool(checks(faulty)["revenue by channel = total revenue"]))
```
<!--output-->
```text
lines: 26188 -> 52376 | revenue: 1164637 -> 2329273
check 'revenue by channel = total revenue' on the faulty table: True
```


The **internal consistency** checks (line, month, channel) pass even on the faulty table: they compare the table **with itself**, and a join that duplicates rows also duplicates its totals. What the mistake changes is the **comparison with the outside**: revenue is multiplied by 2.0 (\$2,329,273 instead of \$1,164,637), which a comparison with the database or with the total of the register files would reveal. **So you need both**: internal checks (the invariants between levels of detail) and **external** checks (a total that comes from elsewhere). This is what chapter 3 makes systematic.

> ✅ **Key takeaways.**
> - The **grain** says what a row represents; **keep the finest table** and derive the others from it, never the reverse.
> - A **ratio for a group** is computed again from the **sums**; a **distinct count** is additive only if the groups do not overlap (customers by month).
> - `agg` reduces, **`transform`** keeps the rows: shares, gaps from the mean, ranks.
> - A join between facts and a dimension is **n–1** by construction: the number of fact rows must not change; a calendar reveals the **missing days**.
> - A running total ends with the **total**; a moving average has blanks at the start (`min_periods`).
> - Check with **internal invariants** (the same totals at each level) **and** with an **external** comparison: the former do not see a join that duplicates everything.

> 📒 **Practice.** Workbook, chapter 2: application 2.7, exercises 2.9 and 2.10.


## 2.4 ➕ Going further: restructuring, pivot and unpivot

> 🧭 **Supplementary section.** It deals with an operation you meet as soon as a "homemade" spreadsheet enters the analysis: going from a **wide** table (one month per column) to a **long** table (one month per row) and back. The owner keeps the shop's stock in a spreadsheet of this kind; it is our test ground. Nothing that follows is needed for the rest of the volume.

The same information can be written in two ways. The **wide format** places each value of a variable in a different column (one column per month): it is the one we like to read, because the eye compares the columns, and the one that spreadsheets produce. The **long format** has **one row per observation** and one column per variable (a `month` column, a `stock` column): it is the one that analysis, charting, and joining tools want (Volume I, section 5.1.4 on "tidy tables"). Going from one to the other is a **change of grain**, with the same contents.


![The same contents in wide format (one column per month) and in long format (one row per product and month); `melt` goes from the first to the second, `pivot` does the reverse.](figures/ch02-wide-long.png)

### 2.4.1 Three functions to know

- **`melt`** (in R: `pivot_longer`) **unpivots**: it keeps a few identifier columns and turns **all the other columns** into two columns, called `variable` and `value` by default. It **computes** nothing.
- **`pivot`** (in R: `pivot_wider`) does the reverse, but **cannot aggregate**: if two rows have the same combination of identifiers, it stops.
- **`pivot_table`** pivots **and** aggregates (`aggfunc`): it is the equivalent of a spreadsheet pivot table, with optional totals (`margins=True`).

Let us go back to the sales table. A `pivot_table` gives revenue by channel (in rows) and by month (in columns), with the totals.

```python
wide = sales.pivot_table(index="channel", columns="month", values="amount", aggfunc="sum", margins=True, margins_name="Total").round(0)
print(wide.iloc[:, [0, 1, -2, -1]].to_string())
```
<!--output-->
```text
month    2025-01  2025-02   2025-12      Total
channel                                       
Shop     39234.0  33079.0   73688.0   564473.0
Website  40221.0  32746.0   87496.0   600164.0
Total    79455.0  65825.0  161184.0  1164637.0
```

We turn it into long format with `melt` (after removing the total row and column, which are **summaries**, not observations), then go back to wide format with `pivot`: if all goes well, we land on the starting table.

```python
body = wide.drop(columns="Total").drop(index="Total")
long = body.reset_index().melt(id_vars="channel", var_name="month", value_name="revenue")
back = long.pivot(index="channel", columns="month", values="revenue")
print(len(long), "rows in long format | round trip identical:", bool(back.equals(body)))
print(long.head(3).to_string(index=False))
```
<!--output-->
```text
24 rows in long format | round trip identical: True
channel   month  revenue
   Shop 2025-01  39234.0
Website 2025-01  40221.0
   Shop 2025-02  33079.0
```


Two channels and twelve months give 24 rows in long format: the **number of cells** is conserved, which is the basic check. The total of the wide table (\$1,164,637) is that of the sales table, and the move to long format changed nothing. Now let us see what happens when `pivot` meets two rows for the same cell.

```python
try:
    sales.pivot(index="channel", columns="month", values="amount")
except ValueError as e:
    print(e)
```
<!--output-->
```text
Index contains duplicate entries, cannot reshape
```

The message is clear: the sales table has hundreds of rows for each pair (channel, month), often more than a thousand; `pivot` does not know **which one to keep**, so it refuses. This is a **protection**: `pivot_table` accepts, but it is up to you to **say how to aggregate** (`aggfunc="sum"`; without this argument, it takes the mean, without warning you). In a spreadsheet, a pivot table does the same thing silently: it sums numbers by default, which is wrong if the column contains unit prices or averages.

> 💡 **Intuition.** `melt` and `pivot` **move** information without changing it (like turning a table a quarter turn); `pivot_table` **summarizes**. A round trip that does not land back on its feet betrays a duplicate key or a loss of rows.

### 2.4.2 The stock spreadsheet: read, clean, unpivot

The file `stock_spreadsheet.xlsx` looks like what you find in every company: typed by hand, readable for a human, **hostile to a machine**. Let us open it without assuming anything, reading the cells as they are with `openpyxl`, a library that reads Excel files cell by cell.

```python
import openpyxl
ws = openpyxl.load_workbook("data/stock_spreadsheet.xlsx")["Stock 2025"]
raw = pd.DataFrame(list(ws.iter_rows(min_row=5, values_only=True))).iloc[:, :14]
raw.columns = ["ref", "description"] + list(range(1, 13))
print(raw.iloc[[0, 1, 2, 21, 22]].iloc[:, :6].to_string(index=False))
```
<!--output-->
```text
     ref       description            1            2            3            4
COOKWARE               NaN         None         None         None         None
    P001   Saucepan nordic           49           41          28           26 
    P002     Skillet matte           11          out           10          out
     NaN Subtotal Cookware =SUM(C6:C25) =SUM(D6:D25) =SUM(E6:E25) =SUM(F6:F25)
     NaN               NaN         None         None         None         None
```

In a few rows, you can see the obstacles: a **category** row (`COOKWARE`, a merged cell: only the first cell carries the value), **product** rows, a **subtotal** row (whose cells contain **formulas**; since the file has never been recalculated, `openpyxl` gives the text of the formula and not its result), **empty** rows, and **values as text**. The product rows are recognized by a **safe** criterion: the reference follows the pattern `P` followed by three digits. The other rows (categories, subtotals, blanks) are not observations and are **set aside** (a subtotal read as data would count the stock twice). Now let us look at what the text cells contain.

```python
is_product = raw["ref"].astype(str).str.fullmatch(r"P\d{3}")
cells = raw.loc[is_product].iloc[:, 2:].stack()
texts = cells[cells.map(lambda v: isinstance(v, str))].str.strip().str.replace(r"^\d+$", "<number>", regex=True)
print(texts.value_counts().to_string())
```
<!--output-->
```text
<number>    131
out         120
ND           49
—            22
```


Among the 1,440 stock cells, there are four categories of **text**: **131** numbers written as text with a trailing space (`"28 "`); **120** mentions of "out" (out of stock); **49** "ND" (no data); **22** dashes "—". You need a **decision for each category**, and it is a business decision:

- a number written as text **is** a number: remove the space and convert;
- "out" means **zero** in stock: this is information (you can count the stockouts), not a missing value;
- "ND" and "—" mean **unknown**: put a **blank** (`NaN`), never zero. Zero would say "out of stock", which is false and would suggest stockouts that do not exist.

```python
def to_number(v):
    if isinstance(v, (int, float)):
        return v
    s = str(v).strip()
    if s == "out":
        return 0
    return int(s) if s.isdigit() else np.nan
stock_products = raw[is_product].copy()
month_cols = list(range(1, 13))
stock_products[month_cols] = stock_products[month_cols].apply(lambda col: col.map(to_number))
stock = stock_products.melt(id_vars=["ref", "description"], var_name="month", value_name="stock")
stock["product_id"] = stock["ref"].str[1:].astype(int)
print(len(stock), "rows | blanks:", int(stock["stock"].isna().sum()), "| stockouts:", int((stock["stock"] == 0).sum()))
```
<!--output-->
```text
1440 rows | blanks: 71 | stockouts: 120
```

One hundred twenty products and twelve months make **1,440 rows** in long format, as expected: the number of cells is conserved, none was lost. As with the register, we can now **judge the work** with the truth file, which is possible only here.

```python
truth_stock = pd.read_csv("data/truth_stock.csv")
m = stock.merge(truth_stock, on=["product_id", "month"], suffixes=("", "_true"), validate="1:1")
equal = (m["stock"] == m["stock_true"]) | (m["stock"].isna() & m["stock_true"].isna())
print("cells identical to the truth:", int(equal.sum()), "out of", len(m))
```
<!--output-->
```text
cells identical to the truth: 1440 out of 1440
```


All 1,440 cells match the truth, missing values included. This is no great feat: the reading rules were simple, and **each category of cell had been examined before converting**. The underlying check remains the same as for the register: **count** (1,440 cells before and after), **classify** what is unusual, **decide** category by category, and **document**.

> ⚠️ **Pitfall: `read_excel` that "guesses".** With `pandas.read_excel`, a column that contains numbers **and** mentions such as "out" would be read as text, or converted with surprises. Reading the **raw** cells, then deciding, takes longer but leaves nothing to chance.

### 2.4.3 Joining two tables of the same grain

The stock is monthly, by product. To find out **how many months of sales** a stock covers, it has to be compared with the sales, which are at the grain of the sales line. If we joined them as they are, each stock row would be associated with **all** the sales lines of the product and month: a 1–n join that would repeat the stock. The right method is to **first bring the sales to the grain of the stock** (product × month), then join two tables whose key is unique on both sides.

```python
q = sales.dropna(subset=["product_id"]).assign(month=lambda d: d["date"].dt.month, product_id=lambda d: d["product_id"].astype(int))
units = q.groupby(["product_id", "month"], as_index=False)["quantity"].sum().rename(columns={"quantity": "sold"})
cover = stock.dropna(subset=["stock"]).merge(units, on=["product_id", "month"], how="left", validate="1:1")
cover["sold"] = cover["sold"].fillna(0)
cover["stock_below_sales"] = cover["stock"] < cover["sold"]
print(len(cover), "product-month rows | stock < sales of the month:", int(cover["stock_below_sales"].sum()))
```
<!--output-->
```text
1369 product-month rows | stock < sales of the month: 392
```


Of 1,369 pairs (product, month) whose stock is known, **29%** (392) have a month-end stock **below** the sales of the month: that is less than one month of cover, a restocking signal to watch. Notice too that, among the 120 pairs that are out of stock, 100% have **sales during the month**: a stockout at the **end** of the month does not mean that nothing was sold before, and the two should not be confused.

> ⚠️ **What this calculation does not prove.** In our data, the stock and the sales were **simulated independently of each other**: the cover computed here shows the **mechanics** of the join (same grain, unique key, blanks handled), not a reality of the shop. In real data, you would expect a product that is out of stock to sell less the following month: you would **verify** it, not assume it.

Two precautions of method are needed: the register sales whose product is ambiguous (the pair of indistinguishable products in 2.2.5) were **left out** of this calculation, so the sales of these two products are **underestimated**; and the "unknown" stocks are **excluded** rather than treated as zero.

### 2.4.4 The same operation in other tools

In **DuckDB**, `UNPIVOT` does what `melt` does. Let us count the rows it gives, with its default behavior and then with the option `INCLUDE NULLS`.

```python
con2 = duckdb.connect(); con2.register("stock_wide", stock_products.rename(columns=str))
n_sql = {}
for option in ["", "include nulls"]:
    q = f"select count(*) from (from stock_wide unpivot {option} (stock for month in (columns(* exclude (ref, description)))))"
    n_sql[option or "default"] = con2.sql(q).fetchone()[0]
print("rows after UNPIVOT in SQL:", n_sql)
```
<!--output-->
```text
rows after UNPIVOT in SQL: {'default': 1369, 'include nulls': 1440}
```


By default, `UNPIVOT` **silently drops the empty cells**: 1,369 rows, that is, the 1,440 cells minus the 71 unknown stocks. With `INCLUDE NULLS`, you get the 1,440 rows of `melt`. The two tools do the same thing, but not by default: counting the rows is what shows it.

In **Power Query** (Excel), the same operation is called "Unpivot Other Columns"; you can read it in the M language of the advanced editor. What follows is **not run** here (Power Query is not available on the machine that produced this book); the expected result is that of `melt` on the raw cells: 1,440 rows, in which "out", "ND", and "—" remain to be converted. (Power Query also drops the empty cells when it unpivots, but this sheet has none in the product rows.) Check the names of the steps and functions in the documentation of your version.

```python
// Power Query (M language), not run
let
    Source   = Excel.Workbook(File.Contents("stock_spreadsheet.xlsx"), null, true),
    Sheet    = Source{[Item = "Stock 2025", Kind = "Sheet"]}[Data],
    Headers  = Table.PromoteHeaders(Table.Skip(Sheet, 3)),
    Products = Table.SelectRows(Headers, each [#"Ref."] <> null and
                   Text.StartsWith([#"Ref."], "P") and Text.Length([#"Ref."]) = 4),   // P and three digits
    Long     = Table.UnpivotOtherColumns(Products, {"Ref.", "Description"}, "Month", "Stock")
in
    Long
```

In R, it would be `pivot_longer()` with the arguments `cols = -c(ref, description)`, `names_to = "month"`, and `values_to = "stock"`, after `filter(grepl("^P[0-9]{3}$", ref))`.

> ✅ **Key takeaways.**
> - **Wide** for reading, **long** for computing, charting, and joining; `melt` and `pivot` move without changing, `pivot_table` **summarizes**.
> - A **round trip** wide → long → wide that does not land back on its feet betrays a duplicate or a loss; the **number of cells** is conserved (watch out for tools that drop the empty cells).
> - A "homemade" spreadsheet is read as **raw cells**: recognize the useful rows with a safe pattern, set aside titles and subtotals, **classify** the text values, and decide **category by category** (number, zero, unknown).
> - **"Unknown" is not zero**: a `NaN` says "we do not know", a zero says "out of stock".
> - Before joining, bring the two tables to the **same grain** (product × month), with a unique key on both sides.

> 📒 **Practice.** Workbook, chapter 2: application 2.8, exercises 2.11 and 2.12.


## 2.5 ➕ Going further: fuzzy matching and record linkage

> 🧭 **Supplementary section.** It deals with a problem that follows on from everything above: **linking two records that stand for the same thing without being written the same way**. The owner has a customer file (the CRM) in which **the same people appear several times**, and a supplier's catalog that names its products in its own way. Nothing that follows is needed for the rest of the volume; chapter 3 takes up the **reconciliation** of sources, with its thresholds and exception reports.

So far, we have joined tables with **exact** keys: a product number, an order reference. But much data has **no common key**. The CRM recorded the same customer three times, once in capitals, once with the first and last names swapped, once with a typo; the supplier writes "nordic Candle" where the shop writes "Candle nordic". This is called **record linkage**, or **deduplication** when the two files are one and the same. The method combines four ideas: **normalize**, **measure a similarity**, **limit the comparisons** (*blocking*), and **decide** with a threshold.

### 2.5.1 Why exact keys fail

The CRM contains 7,000 rows once its 140 test rows are removed, for 6,000 distinct customers: **one thousand rows are duplicates**. To **judge** the methods of this section, we need to know which rows stand for the same person. In real life, you label a **sample** by hand and evaluate on it; here, the truth file gives us **all** the pairs, which lets us measure exactly. A **true pair** is a couple of CRM rows that stand for the same customer.

```python
import itertools
crm = pd.read_csv("data/crm_customers.csv", dtype=str, keep_default_na=False)
n_total = len(crm)
crm = crm[crm["email"] != "test@example.com"].copy()
crm["crm_id"] = crm["crm_id"].astype(int)
truth_crm = pd.read_csv("data/truth_crm.csv")
groups = crm.merge(truth_crm[["crm_id", "customer_id"]], on="crm_id").groupby("customer_id")["crm_id"].apply(sorted)
true_pairs = {p for g in groups for p in itertools.combinations(g, 2)}
print(len(crm), "rows |", len(true_pairs), "pairs of rows that stand for the same customer")
```
<!--output-->
```text
7000 rows | 1050 pairs of rows that stand for the same customer
```


So there are 1,050 true pairs to find (a customer recorded three times makes three pairs). The next two functions are the measuring tool for the whole section: `pairs` builds all the pairs of rows that share a key value, and `judge` compares this set with the true pairs. It gives two measures: **precision** (among the pairs proposed, what share is true?) and **recall** (among the true pairs, what share was found?).

```python
def pairs(df, keys):
    out = set()
    for _, g in df.dropna(subset=keys).groupby(keys)["crm_id"]:
        ids = sorted(g)
        if 1 < len(ids) < 100:
            out.update(itertools.combinations(ids, 2))
    return out
def judge(found):
    ok = len(found & true_pairs)
    return {"pairs": len(found), "precision": round(ok / max(1, len(found)), 3), "recall": round(ok / len(true_pairs), 3)}
```

Let us try three **exact** keys, on the text as it is: the email address, the phone number, and the first and last names together.

```python
crm["email_raw"] = crm["email"].replace("", np.nan)
crm["name_raw"] = crm["first_name"] + "|" + crm["last_name"]
for key in ["email_raw", "phone", "name_raw"]:
    print(f"{key:10s}", judge(pairs(crm, [key])))
```
<!--output-->
```text
email_raw  {'pairs': 425, 'precision': 0.993, 'recall': 0.402}
phone      {'pairs': 211, 'precision': 1.0, 'recall': 0.201}
name_raw   {'pairs': 192, 'precision': 0.979, 'recall': 0.179}
```


Exact keys are **very precise** (almost all the pairs proposed are true: 99.3% for the email) but their **recall is poor**: 40% of the true pairs for the email, 20% for the phone, 18% for the name. Strict equality misses everything that is written **slightly** differently. This is the first lesson: an exact key gives few **false positives** and many **false negatives**.

### 2.5.2 Normalize first

The first improvement is the least glamorous and the most profitable: **bring each field to a canonical form** before comparing. For text, we already have `text_key` (2.1.6). We have to add a few features specific to this file: **mojibake** (a UTF-8 text read with the wrong encoding, `SorbertÃ©` instead of `Sorberté`), which the `ftfy` library repairs; **cities** written in six ways, one of them **in Arabic** (`المدينة أ` means "City A"); the **phone number**, which we reduce to its last nine digits (the prefixes and separators vary); and the **birth year**, extracted from a date written in four formats (and ignored if it is impossible).

```python
import ftfy
LETTERS = "أبتثجحخدذرزسشصضطظعغف"
def city_key(s):
    s = s.strip()
    if s.startswith("المدينة"):
        return "city " + chr(97 + LETTERS.index(s.split()[-1]))
    return re.sub(r"^cty", "city", text_key(s))
crm["email_norm"] = crm["email"].str.strip().str.lower().replace("", np.nan)
crm["phone_norm"] = crm["phone"].str.replace(r"\D", "", regex=True).str[-9:]
crm["full_name"] = (crm["first_name"] + " " + crm["last_name"]).map(lambda s: text_key(ftfy.fix_text(s)))
crm["sorted_name"] = crm["full_name"].str.split().map(lambda t: " ".join(sorted(t)))
crm["city_norm"] = crm["city"].map(city_key)
crm["birth_year"] = pd.to_numeric(crm["birth_date"].str.extract(r"(\d{4})")[0]).where(lambda a: a.between(1920, 2010))
print("distinct cities:", crm["city"].nunique(), "->", crm["city_norm"].nunique(), "| usable birth years:", int(crm["birth_year"].notna().sum()))
```
<!--output-->
```text
distinct cities: 119 -> 20 | usable birth years: 6960
```


The 119 spellings of cities come down to 20 cities, those of the file; 99.4% of the rows have a usable birth year. Let us see the effect on the exact keys.

```python
for key in ["email_norm", "phone_norm"]:
    print(f"{key:10s}", judge(pairs(crm, [key])))
```
<!--output-->
```text
email_norm {'pairs': 698, 'precision': 0.994, 'recall': 0.661}
phone_norm {'pairs': 1050, 'precision': 1.0, 'recall': 1.0}
```

The gain is spectacular for the phone: once reduced to nine digits, it finds **100%** of the true pairs with a precision of 100%, whereas the normalized email finds only 66% of them (it misses the rows whose email is absent or badly written). Here is a case where **normalization is enough** and fuzzy matching would be superfluous: it is the very first thing to try. Our phone number was made intact (it only went through changes of **form**); **in real life, a number changes, is missing, or is shared by a household**, and you do not rely on it alone.

To learn the general method, let us therefore place ourselves in a **frequent** situation: the phone number is **not available** (the file to be linked does not contain it, or data minimization forbids it: chapter 5). Only the name, the email, the city, and the birth year are left, and we need a **measure of similarity**. The phone number will serve as an **independent second opinion** to check the result (2.5.5).

### 2.5.3 Measuring a similarity

Two texts are **similar** if it takes few changes to go from one to the other. The basic measure is the **Levenshtein distance**: the minimum number of elementary operations (insert, delete, or replace **one letter**) needed to turn one word into the other. It is computed with a small table: the cell `(i, j)` contains the distance between the first `i` letters of the first word and the first `j` letters of the second, with the rule

$$d(i,j)=\min\big(d(i-1,j)+1,\;d(i,j-1)+1,\;d(i-1,j-1)+c\big),\qquad c=\begin{cases}0&\text{if the letters are equal}\\1&\text{otherwise.}\end{cases}$$

Let us take two spellings of an invented name, `tavel` and `tavle` (two letters swapped).

```text
   ∅  t  a  v  l  e
∅  0  1  2  3  4  5
t  1  0  1  2  3  4
a  2  1  0  1  2  3
v  3  2  1  0  1  2
e  4  3  2  1  1  1
l  5  4  3  2  1  2
```


The last cell gives the distance: 2. Swapping two letters costs **two** operations (two replacements), whereas a human sees **a single** typo: some variants of the distance (Damerau-Levenshtein) count a swap as one. The distance is turned into a **similarity** between 0 and 100 by relating it to the length: similarity = 100 × (1 − distance / maximum length).

Three other measures complete the toolbox, because none suits every case:

- the **Jaro-Winkler** similarity: designed for **typos in a name**; it rewards **letters in common at roughly the same place** and gives a **bonus to identical beginnings** (a typo in the middle of a name costs less than one at the start);
- the **`token_set_ratio`** of `rapidfuzz`: compares **sets of words**, **ignoring the order** and the extra words: suited to swapped names and to descriptions that add a word;
- the comparison of **initials**: "M. Dormar" probably stands for "Mirelo Dormar".

The simple `ratio` of `rapidfuzz`, a close relative of the Levenshtein similarity (it counts only insertions and deletions), serves as a reference.

```python
from rapidfuzz import fuzz
import jellyfish
cases = [("mirelo dormar", "mirelo dormra"), ("mirelo dormar", "dormar mirelo"), ("mirelo dormar", "m dormar"), ("mirelo dormar", "talina kelmar")]
tab = pd.DataFrame([(x, y, round(fuzz.ratio(x, y)), round(jellyfish.jaro_winkler_similarity(x, y) * 100), round(fuzz.token_set_ratio(x, y))) for x, y in cases],
                   columns=["text 1", "text 2", "ratio", "jaro-winkler", "token_set"])
print(tab.to_string(index=False))
```
<!--output-->
```text
       text 1        text 2  ratio  jaro-winkler  token_set
mirelo dormar mirelo dormra     92            98         92
mirelo dormar dormar mirelo     46            62        100
mirelo dormar      m dormar     76            77         86
mirelo dormar talina kelmar     46            55         38
```


The table shows why you choose the measure **according to the defect you expect**: a typo keeps a high similarity with every measure (92 for the simple ratio); the **swap** of first and last names gives a poor ratio (46) but a **perfect** `token_set_ratio` (100); the initial gives 86, a little less; two different people are at 38. For our data, where the defects are of these three kinds, we will take `token_set_ratio` on the **sorted** words of the name.

### 2.5.4 Limiting the comparisons: blocking

Comparing all the rows of the CRM two by two becomes impossible at a large scale: for 7,000 rows, there are **24,496,500 pairs**. Even at a thousand comparisons per second, it would take almost seven hours. **Blocking** means comparing only **plausible** pairs: those that share a **coarse** and **reliable** value (a blocking key). Here, the **normalized city** and the **birth year**: two rows that stand for the same person almost always have these two values in common.

```python
block = pairs(crm, ["city_norm", "birth_year"])
n_pairs = len(crm) * (len(crm) - 1) // 2
print("pairs to compare:", len(block), "out of", n_pairs, "| share kept:", round(len(block) / n_pairs * 100, 2), "%")
print("blocking:", judge(block))
```
<!--output-->
```text
pairs to compare: 42538 out of 24496500 | share kept: 0.17 %
blocking: {'pairs': 42538, 'precision': 0.024, 'recall': 0.984}
```


Blocking divides the number of comparisons by **576**: from 24,496,500 to 42,538 pairs (0.17% of the total). There is a price: the **recall** of the blocking, 98.4%, is an **upper limit** for everything that follows; a true pair that does not share **both** the city and the birth year is never compared (for example if the year is missing or impossible). The choice of the key is a trade-off between speed and recall; you **measure** it, you do not guess it. In practice, people often make **several passes** with different blocking keys (city and year; then email; then the first letters of the name) and take all the pairs found together.

### 2.5.5 One score, three zones

For each pair in the block, we compute a **score** that combines the available clues: the similarity of the names (weighted 60%) and that of the local part of the email, before the `@` (40%), when both emails are present. If one of the two is missing, we can rely only on the name, and we **penalize** the score slightly (90% of the name similarity): fewer clues, less certainty. These weights are **choices**, which could be tuned on a labeled sample.

```python
rec = crm.set_index("crm_id")[["sorted_name", "email_norm"]].to_dict("index")
def local(m): return m.split("@")[0] if isinstance(m, str) else None
def score_pair(a, b):
    name = fuzz.token_set_ratio(rec[a]["sorted_name"], rec[b]["sorted_name"])
    lx, ly = local(rec[a]["email_norm"]), local(rec[b]["email_norm"])
    if lx is None or ly is None:
        return name, np.nan, 0.9 * name
    email = fuzz.ratio(lx, ly)
    return name, email, 0.6 * name + 0.4 * email
S = pd.DataFrame([(a, b, *score_pair(a, b)) for a, b in sorted(block)], columns=["a", "b", "name", "email", "score"])
S["is_true"] = [(a, b) in true_pairs for a, b in zip(S["a"], S["b"])]
print(S.groupby("is_true")["score"].describe()[["count", "mean", "min", "50%", "max"]].round(1).to_string())
```
<!--output-->
```text
           count  mean   min   50%    max
is_true                                  
False    41505.0  36.5   6.9  35.7   92.9
True      1033.0  95.3  60.0  97.9  100.0
```


The two populations are **well separated**: the true pairs have a median score of 98 and a mean of 95; the false pairs (two different people from the same city, born the same year) have a mean of 36. Yet they **overlap** in an intermediate zone: the worst false pair reaches 93, the weakest true pair 60. It is this overlap that calls for a decision with **three zones** rather than two: **accept** automatically above a high threshold, **reject** below a low threshold, and send the **gray zone** to a **manual review**.


![On the left, distribution of the score of the pairs compared after blocking (logarithmic scale): the false pairs number in the tens of thousands, with low scores; the true pairs form a small group with high scores. On the right, precision and recall as a function of the threshold. The vertical lines mark the thresholds 70 and 85.](figures/ch02-matching-scores.png)

Let us choose two thresholds: **85** for automatic acceptance and **70** for the lower limit of the manual review. We count what each zone produces, and judge against the true pairs.

```python
auto = S[S["score"] >= 85]
gray = S[(S["score"] >= 70) & (S["score"] < 85)]
print("accepted :", len(auto), "| precision:", round(auto["is_true"].mean(), 3), "| overall recall:", round(auto["is_true"].sum() / len(true_pairs), 3))
print("to review:", len(gray), "| share of true pairs:", round(gray["is_true"].mean(), 3))
print("recall if the manual review decides correctly:", round((auto["is_true"].sum() + gray["is_true"].sum()) / len(true_pairs), 3))
```
<!--output-->
```text
accepted : 975 | precision: 0.998 | overall recall: 0.927
to review: 136 | share of true pairs: 0.397
recall if the manual review decides correctly: 0.978
```


The **automatic** zone proposes only 975 pairs, of which **99.8%** are true (only 2 are false): they can be merged without rereading. It finds 93% of the true pairs. The **gray zone** has 136 pairs, of which 54 are true and 82 false: at the limit of human judgment, and that is precisely why they are **submitted to a human** rather than to a threshold. If the manual review decides correctly, recall rises to 98%: of the 23 pairs still missing, 17 were never compared (the blocking set them aside) and 6 have a score below 70.

In real life, you do not have the true pairs. But you can **audit** with an **independent second clue**, here the phone number that we kept aside: among the pairs with a high score (80 and up, a threshold taken in the middle of the gray zone), how many also share the same number?

```python
phone = crm.set_index("crm_id")["phone_norm"]
S["same_phone"] = [phone[a] == phone[b] for a, b in zip(S["a"], S["b"])]
print(pd.crosstab(S["score"] >= 80, S["same_phone"], rownames=["score ≥ 80"], colnames=["same phone"]).to_string())
```
<!--output-->
```text
same phone  False  True 
score ≥ 80              
False       41496     39
True            9    994
```


Among the pairs with a score of at least 80, **994 out of 1,003** share the same number (99.1%), while only 39 pairs with a **lower** score share it too. The two opinions almost always **agree**, which strengthens confidence without ever proving anything: this is a **cross-check with an independent clue**.

> 💡 **Intuition.** A matching score is **not a probability**: 85 does not mean "an 85% chance of being the same customer". It is a **ranking** of the pairs, from the most likely to the least likely. The **threshold** turns this ranking into a decision, and it is **the decision, not the score, that you have to measure** (precision, recall, review workload).

### 2.5.6 The cost of errors decides the threshold

A threshold is neither good nor bad: it depends on **what each error costs**. Two errors are possible: merging two **different** people (a **false positive**: two purchase histories are mixed, someone is written to under another person's name) and **missing** a duplicate (a **false negative**: the same person is counted twice and receives two letters). They are not equally serious, and how serious depends on the use. Let us compute the **total cost** under three cost assumptions, sweeping the threshold (the calculation, a simple weighted sum of false positives and false negatives, is done again in exercise 2.14 of the workbook).

```text
equal costs                         optimal threshold: 75 (cost 55)
wrong merge 10 times worse          optimal threshold: 85 (cost 97)
missed duplicate 10 times worse     optimal threshold: 75 (cost 262)
```


With equal costs, the optimal threshold is **75**; when a **wrong merge is ten times worse** than a missed duplicate (for example because the merge deletes the history), it rises to **85**: you accept less and leave more duplicates; when it is a **missed duplicate that is ten times worse** (an expensive letter sent twice), it is **75** (on a grid of thresholds in steps of five: a finer sweep would shift these optima a little). The practical conclusion: **you do not choose a threshold "in itself"**, you choose it **with the person who bears the consequences**, and you **write down** why.

One last rule, the most important: **never overwrite the original data**. You do not merge by deleting rows: you build a **lookup table** (`crm_id` → `unique_customer_id`) with the score and the decision, which you can reread, correct, and **undo**. A wrong merge without a trace cannot be repaired; a traced merge is undone in one line.

### 2.5.7 Matching the supplier's catalog

The same reasoning applies to the supplier's catalog: link each of its rows to the corresponding product of the shop. Here the most reliable information is not in the text: it is the **purchase price** (to within a few percent). For each row of the catalog, we look, **within the same product family**, for the product whose name is the most similar and whose purchase cost is close, by combining the two clues: from the name similarity we subtract a **penalty proportional to the price gap**. The code (a loop over the rows of the catalog, one name similarity per candidate, one price gap per candidate) is stored in `build/tools_ch02.py` and done again step by step in the workbook (application 2.10); only its result interests us here.

```text
catalog rows: 118 | accepted: 108 | rejected: 10
```

We accept a match if the name similarity is **at least 70** **and** if the price gap does not exceed **3.5%** (the catalog was made with a gap of ±3% on the purchase cost: the threshold was chosen **with** this information, the way you would agree on a tolerance with the supplier). Let us judge the result with the truth.

```python
tp = pd.read_csv("data/truth_products.csv").rename(columns={"product_id": "true_id"})
J = R.merge(tp, on="supplier_code", validate="1:1")
real_products = J[J["true_id"] != -1]
print("catalog products that exist at the shop:", len(real_products), "| new items:", int((J["true_id"] == -1).sum()))
print("new items correctly rejected:", int((~J.loc[J["true_id"] == -1, "accepted"]).sum()))
print("correct matches with name and price:", int((real_products["product_id"] == real_products["true_id"]).sum()), "| with the name alone:", int((real_products["id_name_only"] == real_products["true_id"]).sum()))
```
<!--output-->
```text
catalog products that exist at the shop: 108 | new items: 10
new items correctly rejected: 10
correct matches with name and price: 107 | with the name alone: 58
```


The 108 rows accepted are exactly the 108 products that exist at the shop; the supplier's 10 **new items** (which have no equivalent) are all **rejected** (10 out of 10). The price made the difference: with the **name alone**, only 58 matches out of 108 (54%) are correct, because each name is carried by two products; with the **name and the price**, 107 out of 108 (99%). The only failure (1 row) is product 62 matched instead of product 72: **the two products are indistinguishable** (same name, same purchase cost), as we saw in 2.2.5. No method, human or automatic, could decide without one more piece of information (an item number, a date of entry in the catalog). **Knowing that you cannot decide is a result.**

> ✅ **Key takeaways.**
> - An **exact** key has good precision and poor recall; **normalizing** (case, accents, spaces, mojibake, digits only) is the first gain, and often enough.
> - A **similarity** is measured by a distance (Levenshtein), a similarity (Jaro-Winkler), or a comparison of **sets of words** (`token_set_ratio`): choose according to the **expected defect** (typo, swap, initial).
> - **Blocking** reduces the comparisons by several orders of magnitude; its recall caps that of everything else.
> - Decide with **three zones**: accept, **manual review**, reject; the threshold is chosen according to the **cost of the two errors**, with the people who bear the consequences.
> - A score is not a probability; measure the **decision** (precision, recall) and **audit** with an independent clue.
> - **Do not delete**: keep a traced lookup table. And when two objects are **indistinguishable**, write it down.

> 📒 **Practice.** Workbook, chapter 2: applications 2.9 and 2.10, exercises 2.13 and 2.14.


## Chapter 2 summary

You can now:

- **create derived variables** while knowing the decisions they hide: a **margin** (before tax, after the discount, ratio of sums), **parts of dates** (keeping the ISO year with the ISO week), **classes** (`cut`, `qcut`, written boundaries), **indicators** and **time gaps** between rows (sort, group, shift), normalized **text keys**; and **document** them with a card;
- spot the three traps of derived variables: **division by zero**, the **`NaN` that spreads** (`sum` ignores, `+` propagates), and **data leakage** (a calculation that uses the future);
- **join** tables by choosing the **type** of join, declaring the **cardinality** (`validate=`), applying the **four checks** (rows, sum, rows without a match, uniqueness of the key), and recognizing the **n–n** join that multiplies the rows (a name is never a key);
- **stack** twelve files whose **format drifts** (encoding, separator, decimal mark, column names, date), by **detecting** the format of each one and using the **total row** as a control total;
- read an **export** as a document: statuses and currencies written in several ways, a **change of unit** (cents) spotted by its order of magnitude and confirmed by another source, **test** orders, **duplicates**, and **cancellations** removed while counting;
- **harmonize** two sources into a **sales table** with a common schema, **check it** against an independent reference, and **explain every gap**; **look for what is missing** with anti-joins and comparisons (an entire channel absent from the sources);
- **aggregate** by reasoning about the **grain**: named aggregates, `transform` for shares, **non-additive** distinct counts, running totals and moving averages, the **star** schema (facts and dimensions), and **check with** internal **invariants** **and** with an external comparison;
- (optionally) **go from wide to long format** (`melt`, `pivot`, `pivot_table`), read a **spreadsheet typed by hand** and decide by category of cell (number, zero, unknown), join two tables **of the same grain**;
- (optionally) **link records without a common key**: normalize, measure a similarity, **block**, score, decide with **three zones** according to the **cost of errors**, audit with an independent clue, and never overwrite the original data.

The chapter put numbers on ideas that are often remembered as mere advice:

| What we saw | What we measured |
|---|---|
| Register files read without rebuilding | \$13,077 less than the total displayed at the foot of the files |
| After rebuilding the empty amounts | \$3,499 more (0.62%): mainly the duplicated lines |
| Join on the name alone | from 12,678 to 25,356 lines, revenue doubled |
| Amounts of the website | median of \$87 in August, \$8,426 in October: change of unit |
| Channel absent from both sources | 11% of the year's revenue |
| Customers counted month by month, then summed | 2.7 times the real number of customers |
| Exact keys on the CRM, raw email | 40% of the duplicate pairs found; normalized phone: 100% |
| Blocking (city, birth year) | 576 times fewer comparisons, with 98% of the true pairs kept |
| Catalog: name alone against name and price | 54% against 99% correct matches |

Three lessons go beyond this chapter. **First, no error is displayed**: a join that doubles the rows, a misread decimal, a unit that changes, a non-additive count all give plausible numbers; only the comparison **before and after**, the **control total**, and the **external reference** reveal them. **Next, delete nothing without proof**: keep, flag, and document the remaining uncertainty, because two identical lines can be legitimate and two identical names can stand for two things. **Finally, each correction is a business decision** (what to do with an empty amount, an "ND", a doubtful merge): write it down, measure it, and have it approved by the person who bears the consequences.

> 🧭 **In practice: the checklist for preparing data.**
> 1. Count the rows **before and after** each operation (join, stack, filter) and explain the gap.
> 2. Compare a **total** with an **independent** source (total row, database, another tool).
> 3. Declare the **cardinality** of each join (`validate=`) and verify the **uniqueness** of the keys.
> 4. **Detect** the format of each source (encoding, separator, decimal mark, unit) rather than guessing it.
> 5. Never treat "unknown" as "zero"; flag the rebuilt values.
> 6. Keep the **finest** table and derive the aggregates from it; state the **grain** of each table.
> 7. **Document** each variable created and each decision (chapter 4).

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 to 2.10 (derived variables, time gaps and data leakage, checking a join, reading the register, cleaning the website export, sales table, aggregation and checks, stock, deduplicating the CRM, supplier's catalog) and exercises 2.1 to 2.14.

Chapter 3 turns these checks into a method: the **dimensions of quality** (accuracy, completeness, consistency, timeliness), the **validation checks** that you write once and for all, and the **reconciliation** of sources, with its tolerance thresholds and exception reports.



---

# Chapter 3: Data Quality and Reconciliation

> "A number that is precise and wrong does more damage than one that is vague and honest."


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


## 3.1 Dimensions of quality: accuracy, completeness, consistency, timeliness

Saying that data are "of good quality" means nothing until you have said **in what respect**. An address can be filled in but wrong, correct but out of date, right but written in three ways. Quality practitioners have therefore split the notion into **dimensions**, each with its own question and its own indicator. This section presents the six you will meet most often (the four in the title, plus validity and uniqueness), measures them on the shop's files, then brings them together in a dashboard.

### 3.1.1 Data are of quality "for a use"

The most useful definition is the one found in quality standards: data are of good quality when they are **fit for the use you want to make of them**. They are neither clean nor dirty in themselves. Take the shop's CRM and two uses:

- **sending a newsletter**: you need a well-formed email address, a consent, and a single row per person;
- **splitting customers by age band**: you need a birth date that is readable and plausible; the email does not matter at all.

The same file can be excellent for the second use and poor for the first. That is why every measure of quality starts with the question: *quality for what?* We will come back to these two uses, with numbers, in 3.1.7.

> 💡 **Intuition.** Data quality is like the quality of clothing: a coat that is perfect for winter is useless at the beach. We judge **fitness**, not perfection.

Here are the six dimensions, with the question each one asks.

| Dimension | Question | Example in the shop |
|---|---|---|
| **Completeness** | Are the expected values there? | is the customer's email filled in? |
| **Validity** | Do the values respect the required form and the permitted values? | does the email look like an email? |
| **Uniqueness** | Is each real thing represented only once? | does the customer appear twice? |
| **Consistency** | Do the data avoid contradicting each other, between columns and between sources? | does the register's total equal the sum of its lines? |
| **Accuracy** | Are the values close to reality? | is the order amount the right one? |
| **Timeliness** | Are the data recent enough for the use? | does the export contain yesterday's sales? |

### 3.1.2 Completeness: what is missing

**Completeness** is the share of the expected values that are actually present. It is measured at three levels: the **cell** (what share of a column's cells is filled in?), the **row** (what share of the rows has all its required fields?), and the **table** (do we have all the rows we expect, for example every day of the year?).

A first look at the CRM, column by column, takes one line:

```python
completeness = (crm.notna().mean() * 100).round(1)
print(completeness.sort_values().head(4).to_string())
```
<!--output-->
```text
marketing_consent     69.7
postal_code           94.1
email                 96.8
first_name           100.0
```


Three columns have missing values: consent is absent from 30.3% of the rows, the postal code from 5.9%, and the email from 3.2%. But pay attention to what the absence **means**. An empty cell can mean "not asked", "refused", "forgotten", or "does not exist". For a consent, absence does **not** mean "yes": it means "we do not know", and the cautious rule is not to write to the person. At the level of the row, only 63.8% of the rows (4,557) have an email, a postal code, and a consent all at once.

> ⚠️ **Pitfall: absence in disguise.** A "missing" value is not always empty. In another of the shop's files (the stock spreadsheet), absence is written "ND" or "—", and a product out of stock is noted "out" instead of 0; in a form, you will find "0000000000" or "unknown". These values count as **present** for a naive indicator, although they are not usable as they stand. Before measuring completeness, list the placeholder values of each column (chapter 1 of this volume deals with cleaning them).

Missing values are not all alike for the analysis: everything depends on **why** they are missing (at random, according to another variable, or because of the value itself); section 1.1 of this volume sets out the types. Here we only measure their **extent**.

> 📒 **Practice.** Workbook, chapter 3: application 3.1, exercise 3.1.

### 3.1.3 Validity and uniqueness: form and copies

**Validity** asks whether a value respects the rules of form: an email contains an `@`, a postal code has five digits, a consent is "yes" or "no". You can check it knowing nothing but the rule, often with a **regular expression** (a text pattern). Here is the test for an email, written to accept all ordinary forms and to refuse doubled `@` signs and consecutive dots:

```python
RE_EMAIL = r"[^@\s.]+(\.[^@\s.]+)*@[^@\s.]+(\.[^@\s.]+)+"
filled = crm["email"].notna()
malformed = filled & ~crm["email"].str.fullmatch(RE_EMAIL, na=False)
print("malformed emails:", int(malformed.sum()), "out of", int(filled.sum()))
```
<!--output-->
```text
malformed emails: 95 out of 6909
```


95 addresses, or 1.4% of the emails filled in, are malformed. Likewise, 199 postal codes have only four digits: the leading zero was lost when the postal code was read as a number (we saw this in Volume I, section 5.1.3: an identifier is read as text). The "city" field takes 119 different spellings for 20 cities, and the "consent" field 7. These differences in form are not errors of substance, but they **prevent counting**: you cannot group "City A" and "CITY A" without normalizing them.

**Validity** has two limits. First, it says nothing about **meaning**: `0000000000` is a perfectly valid phone number in form, and it belongs to a test row. Second, a value can respect the form and be wrong (a birth date of `03/04/1980` is valid, whether it stands for April 3 or March 4). Accuracy, which answers this second question, requires a reference (3.1.5).

**Uniqueness** requires that one real thing not be represented several times. For a key such as the order number, the test is simple: no duplicates. For a person, there is no reliable key, and we fall back on a clue, for example the normalized email:

```python
key = crm["email"].str.strip().str.lower()
duplicate = key.notna() & key.ne("test@example.com") & key.duplicated(keep="first")
print("redundant rows by email:", int(duplicate.sum()), "out of", len(crm))
```
<!--output-->
```text
redundant rows by email: 677 out of 7140
```


The test finds 677 redundant rows, or 9.7% of the file without its 140 test rows. A word of caution: this number is a **measurement**, not the truth. We will see in 3.1.8 how many duplicates it lets through.

> 📒 **Practice.** Workbook, chapter 3: application 3.1, exercises 3.2 and 3.3.

### 3.1.4 Consistency: no contradictions

**Consistency** requires that the data not contradict each other. We look at it on three levels.

- **Between the columns of one row.** A customer cannot have signed up before being born, or at the age of six; a postal code belongs to a city; the amount cannot exceed the quantity multiplied by the price.
- **Between the rows of one table.** Two rows that describe the same customer must not give that customer two birth dates.
- **Between sources.** The total that the register prints at the bottom of its file must equal the sum of its lines; the website's export must match, order by order, what the database records. This last kind of consistency is the business of **reconciliation** (3.3).

Here is a check between columns: the age at signup. The signup date is always written day first; the birth date comes in several formats, which the function `parse_birth` (in `build/tools_ch03.py`) reads, also day first.

```python
birth = T.parse_birth(crm["birth_date"])
signup = pd.to_datetime(crm["signup_date"], format="%d/%m/%Y")
signup_age = (signup - birth).dt.days / 365.25
print("signed up before age 16:", int((signup_age < 16).sum()), "| unreadable birth dates:", int(birth.isna().sum()))
```
<!--output-->
```text
signed up before age 16: 277 | unreadable birth dates: 666
```


Two observations. First, 666 birth dates (9.3%) cannot be read at all: 44 do not exist on the calendar (February 31, month 13, and so on), and the other 622 were typed the American way (`month/day/year`) with a day above 12, which our day-first reading takes for a month. Second, and more worrying, there are 1,051 of these American-style entries in all, and the remaining 429 give a **perfectly readable** date: it is right in the 31 cases where the day and the month are the same number, and **wrong** in the other 398 (March 4 has become April 3). The consistency check sees almost none of them. A check catches only what it knows how to see. The age check also flags 277 customers who "signed up before age 16": without investigating, we do not know whether the birth date or the signup date is wrong, and so we **flag** the row instead of correcting it.

> ⚠️ **Pitfall: read without guessing.** When the format of a date is ambiguous, do not choose silently: count the ambiguous rows, flag them, and ask the source which format it uses. Converting 1,051 dates by guesswork gives you a file that looks clean and lies.

### 3.1.5 Accuracy: close to reality

**Accuracy** asks whether the value is close to the reality it describes. It is the most important dimension and the hardest to measure, because in general we do not know what the reality is: we need a **reference**, that is, another source judged more reliable (the database, a statement, a physical inventory, or the built-in truth in the case of our simulated data).

For the shop, the reference database lets us measure the accuracy of the website's export: order by order, is the total read in the export equal to the one in the database?

```python
t_site = site["total"].map(T.site_amount_to_number)
db_total = lines.groupby("order_id")["amount"].sum()
site_in_db = site["order_ref"].str.extract(r"WEB-(\d{6})")[0].astype(float).map(db_total)
exact = (t_site - site_in_db).abs().dropna() <= 0.01
print("orders whose total, as read, is exact:", round(100 * exact.mean(), 1), "%")
```
<!--output-->
```text
orders whose total, as read, is exact: 59.8 %
```


Only 59.8% of the orders are exact. Split the export into two periods and the answer becomes crystal clear: 100.0% accurate **before** September 15, 0.0% **from that day on**. This is not a gradual breakdown: it is a single event (the platform changed the unit of its amounts, which became cents), which 3.2.5 and 3.3.3 will detect and explain.

Accuracy can also be approached without an external reference, through **plausibility bounds**. For the 6,000 order lines typed in by hand, an amount must be strictly positive and must not exceed the quantity multiplied by the price: 98.6% of the lines respect this rule, and the other 85 are the data entry errors injected into the file (shifted decimal point, flipped sign, zero, value 9999). This **plausibility** rule does not prove that a value is accurate, but it does prove the **inaccuracy** of those that break it.

### 3.1.6 Timeliness: how recent is it?

**Timeliness** (also called freshness) measures the gap between the state of the world and the state of the data. You read it in two places: the **date of the last record** (is it recent?) and the **refresh rate** (is the source updated often enough for the use?). A daily dashboard fed by a monthly export is never up to date, however good each row may be.

```python
last = {"CRM (last signup)": signup.max(), "Website (last order)": pd.to_datetime(site["created_at"].str.replace("Z", ""), format="ISO8601").max(),
        "Register (last sale)": register["date"].max()}
for name, d in last.items():
    print(f"{name:22s} {d:%Y-%m-%d}   delay: {(REF - d.normalize()).days} days")
```
<!--output-->
```text
CRM (last signup)      2025-12-30   delay: 6 days
Website (last order)   2025-12-31   delay: 5 days
Register (last sale)   2025-12-31   delay: 5 days
```

The report is dated January 5, 2026, and the three sources stop on December 30 or 31: the delay is five to six days, which is **normal** for an annual review and **too long** for weekly monitoring. Here again, fitness for use decides.

Timeliness has another, more insidious side: the **stability of the definition over time**. Data can be up to date and change meaning along the way, like the website's amount, which switched to cents on September 15. A long series is consistent only if each column means the same thing from beginning to end; this is what the checks over time of 3.2.5 verify.

### 3.1.7 A quality dashboard

To steer the work, we gather these measures into a **dashboard**: one row per source, one column per dimension, one color per level. Each box is the average of a few simple **indicators** (percentages of compliant rows). The function `quality_indicators` (in `build/tools_ch03.py`) computes twenty-six indicators on our three sources; here is how we put them together:

```python
ind = T.quality_indicators(crm, site, site_l, register, files, orders, lines, products, REF)
sc = ind[ind["dimension"] != "Timeliness"].groupby(["source", "dimension"])["value"].mean().round(1)
print(sc.loc["CRM"].to_string())
```
<!--output-->
```text
dimension
Completeness    86.9
Consistency     95.2
Uniqueness      90.3
Validity        95.0
```

```text
dimension  Completeness  Validity  Uniqueness  Consistency  Accuracy
source                                                              
CRM                86.9      95.0        90.3         95.2       n/a
Register           96.9       n/a        98.8         25.0      99.5
Website           100.0      79.9        98.1         59.8      59.8
```


The first line of code computes the indicators, and the second averages those that are percentages (timeliness is a delay in days, read separately); the table that follows gives the score of each dimension for each source.

![Quality dashboard of the shop's three sources: score by dimension (percentage of compliance, delay in days for timeliness), colored according to example thresholds (green from 98%, orange from 90% to 98%, red below; for timeliness, green up to 7 days). "n/a": dimension not measured with the data we have.](figures/ch03-dashboard.png)

The thresholds (98% and 90%) are **example conventions**: they must be set with the people who use the data, for each use. Timeliness aside, the dashboard has 5 red boxes, 4 orange, and 4 green. Three readings:

- the **CRM** is orange on uniqueness (90.3%), validity (95.0%), and consistency (95.2%), and its average completeness (86.9%, in red) is dragged down by the consent column;
- the **website** has an accuracy of 59.8%: this is the change of unit on September 15;
- the **register** is accurate line by line (99.5% of its lines are found in the database) but not very **consistent** (25.0% on average): its files do not all have the same format, and not one of its control totals is met.

Back to the use. Is the CRM usable **for sending the newsletter**? We need a well-formed email, a "yes" consent, and a row that is neither a test nor a copy of another: that leaves only 58.1% of the rows (4,149). Is it usable **for splitting customers by age**? We need a plausible birth date: 88.4% of the rows (6,310) qualify. The same file, two verdicts: that is what "quality for a use" means.

> ✅ **Key takeaways.** A quality dashboard is read **by source, by dimension, and by use**. It is there to decide *what to fix first*, not to hand out grades.

> 📒 **Practice.** Workbook, chapter 3: application 3.1, exercises 3.4 and 3.5.

### 3.1.8 Four pitfalls of quality indicators

An indicator is an **instrument**, with its limits. Here are four common mistakes.

**First pitfall: the indicator is not the thing.** The uniqueness test by email found 677 redundant rows (9.7%). The built-in truth, which we can open for once, contains 1,000 (14.3%): the test lets almost a third of them through, because copies do not always share the email (it is missing or damaged, for example with a doubled `@` or a doubled dot). A duplicate indicator measures only **the duplicates it knows how to recognize**.


**Second pitfall: an overzealous indicator is wrong too.** On the register, looking for **identical** lines flags 154 of them, or 1.2% of the lines, whereas double scanning explains only 67 (0.5%): the others are legitimate purchases of the same item on two lines of the same ticket. A rule must be judged on its **false positives** as much as on what it misses.

**Third pitfall: one hundred percent proves nothing.** A "phone" column filled 100% with `0000000000` is complete and valid. An average of scores can also hide a disaster: a dashboard with an average compliance of 97% can contain a vital column at 60%. Look at the **indicators**, not only at their average.

**Fourth pitfall: measuring what is easy.** We readily measure completeness and validity, which need no reference, and neglect accuracy, which does need one. Yet the most expensive errors are often errors of accuracy (a unit that changes, a shifted amount) that neither completeness nor validity can see.

> ✅ **Key takeaways from section 3.1.**
> - Data are of quality **for a use**; we measure **dimensions**: completeness, validity, uniqueness, consistency, accuracy, timeliness.
> - Each dimension is expressed as one or more **percentages of compliant rows** (or a delay in days); a dashboard brings them together by source.
> - Accuracy requires a **reference**; without one, we measure only plausibility.
> - An indicator is an instrument: it misses some cases (unrecognized duplicates) and invents others (false positives).

> 📒 **Practice.** Workbook, chapter 3: application 3.1, exercises 3.1 to 3.5.


## 3.2 Validation checks

The previous section **measured** quality. This one **enforces** it: a validation check is a rule that every row (or every file) must respect, verified automatically, with a result that says **how many rows fail, which ones, and what we do about them**. It is the basic tool of any reliable processing chain: without checks, a defect comes to light only on the day someone is surprised by it.

### 3.2.1 A check is a rule that returns its failures

A good check has four qualities.

- **It is explicit**: it has a readable name ("malformed email"), not a number.
- **It returns the failing rows**, not just a "yes" or a "no". Knowing that there are 95 malformed emails is useful; having the list of the 95 rows is what lets you act.
- **It has a severity**: an error that blocks (a total that does not add up) is not a warning (a city written in capitals).
- **It can be rerun**: you launch it again on each new delivery of data, without changing anything.

In pandas, the simplest form of a check is a function that receives a column and returns a **Boolean mask** of the failing rows: `True` wherever the rule is broken. You can then count (`mask.sum()`), look (`df[mask]`), and, later, correct or exclude.

> 💡 **Intuition.** A check is a **smoke detector**: it does not fight the fire, it reports it early, in the exact place. The decision (put it out, evacuate, ignore it) comes afterward (3.2.8).

### 3.2.2 Checks on form: type, format, list of values

The most common checks look at the **form** of a value. Three families cover almost every need.

- **Type**: is the value a number, a date, a text? We test it by trying to convert: `to_numeric` from pandas, with `errors="coerce"`, returns a missing value wherever the conversion fails, and we count those missing values (apart from the cells that were already empty).
- **Format**: does the value match a pattern? We use a **regular expression** (a small pattern language: `\d{5}` means "five digits", `[^@\s]+` "one or more characters that are neither `@` nor a space").
- **List of values**: does the value belong to an allowed set (`yes`, `no`)?

We write the mechanics of the format once, and reuse them for every column:

```python
def format_failures(series, pattern):
    """filled-in rows whose value does not match the pattern (regular expression)"""
    return series.notna() & ~series.str.fullmatch(pattern, na=False)

def list_failures(series, allowed):
    """filled-in rows whose value is not in the list"""
    return series.notna() & ~series.isin(allowed)
```

Both functions deliberately ignore **missing** values: absence is a matter of completeness (3.1.2), not of format. Mixing the two would produce an unreadable report, where every empty cell would count as a "format error".

Let us apply them to the CRM, together with the reading functions for cities and birth dates:

```python
crm_rules = {
    "malformed email": format_failures(crm["email"], T.RE_EMAIL),
    "postal code ≠ 5 digits": format_failures(crm["postal_code"], T.RE_POSTAL),
    "consent outside {yes, no}": list_failures(crm["marketing_consent"], ["yes", "no"]),
    "city not recognized": T.canonical_city(crm["city"]).isna(),
    "unreadable birth date": birth.isna(),
    "test row": crm["email"].eq("test@example.com"),
}
print(T.summarize_checks(crm_rules, len(crm)).to_string(index=False))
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


Here the rates are computed over **all** the rows (95 emails out of 7,140 make 1.3%), whereas 3.1.3 divided by the values filled in (1.4%): always say which denominator you use. The consent check is the noisiest: 2,428 rows fail, because "Yes", "YES", "Y", "1", and "TRUE" are not "yes" in the strict sense. This is an excellent example of a **rule that is too strict**: the check is right (the form is not standardized), but the proper response is to **normalize** (all five spellings mean "yes"), not to reject. Conversely, the 95 malformed emails and the 199 four-digit postal codes call for a correction or an investigation.

> 📒 **Practice.** Workbook, chapter 3: application 3.2, exercise 3.6.

### 3.2.3 Checks on range and on dependency between columns

A **range check** verifies that a value stays within bounds (a positive amount, an age between 16 and 100). A fixed bound is chosen with the people who know the business; a statistical bound is deduced from the data, like the rule of 1.5 interquartile ranges (see Volume I, section 1.1.3).

A **dependency check** compares several columns of the same row: the amount of an order line cannot exceed the quantity multiplied by the price, and cannot be negative or zero. This second type of rule uses information that the first ignores. Let us compare them on the 6,000 order lines typed in by hand, 85 of which contain a known data entry error (the last line of the calculation uses the truth, only to judge):

```python
q1, q3 = entered["amount"].quantile([0.25, 0.75])
range_rule = entered["amount"] > q3 + 1.5 * (q3 - q1)                         # statistical rule, a single column
cross_rule = (entered["amount"] <= 0) | (entered["amount"] > entered["quantity"] * entered["unit_price"] + 0.01)
true = entered["anomaly"].notna()                                             # the truth (for evaluation only)
for name, r in {"range (1.5 interquartile ranges)": range_rule, "dependency (0 < amount ≤ qty × price)": cross_rule}.items():
    print(f"{name:38s} flagged {int(r.sum()):4d} | true {int((r & true).sum()):3d} | false alarms {int((r & ~true).sum()):3d}")
```
<!--output-->
```text
range (1.5 interquartile ranges)       flagged  403 | true  52 | false alarms 351
dependency (0 < amount ≤ qty × price)  flagged   85 | true  85 | false alarms   0
```


The range rule, which looks only at the amount, flags 403 lines above \$109.32 but only 52 of them are true errors; the other 351 are large, perfectly legitimate purchases. The dependency rule flags 85 lines, **all** of them true errors, with 0 false alarms. It even catches the **negative** and **zero** amounts, which the statistical rule, used here only on the high side, does not see. Do not expect such a perfect score in real life: an amount typed too low would still be positive and below quantity × price, and would slip through.

> 💡 **Intuition.** A value is not an outlier on its own: it is one **in relation to something else**. An amount of \$400 is ordinary for ten chairs and absurd for one \$2 pen. The most precise checks compare **columns with each other** (amount and price, order date and delivery date, city and postal code).

### 3.2.4 Checks on uniqueness and counts: control totals

Three very profitable checks have nothing sophisticated about them.

- **The uniqueness of a key**: an order number must appear only once (`series.duplicated()`). On the website's export, the test finds 121 repeated numbers.
- **Control totals**: when a source gives a total, we **recompute** it from the detail. The register prints one at the bottom of each file; comparing it with the sum of the lines is an end-to-end check.
- **Counts between tables**: every header must have its lines, and every line its header.

```python
read = register.groupby("file")["amount"].sum().round(2)
printed = files.set_index("file")["printed_total"]
ctrl = pd.DataFrame({"read": read, "printed": printed, "gap": (read - printed).round(2)})
ctrl["gap_pct"] = (100 * ctrl["gap"] / ctrl["printed"]).round(2)
print(ctrl.head(6).to_string())
```
<!--output-->
```text
                          read   printed      gap  gap_pct
file                                                      
register_2025-01.csv  37826.31  38882.41 -1056.10    -2.72
register_2025-02.csv  32273.46  33079.41  -805.95    -2.44
register_2025-03.csv  37863.67  39038.90 -1175.23    -3.01
register_2025-04.csv  45426.14  45832.57  -406.43    -0.89
register_2025-05.csv  43381.31  44905.92 -1524.61    -3.40
register_2025-06.csv  42277.42  43118.16  -840.74    -1.95
```


**Not one** of the twelve files meets its total: the gap ranges from 0.9% to 3.4% in absolute value, and all 12 files exceed the 0.5% tolerance. This is not an error in the total (we will see in 3.3.4 that it is exact), but the sign that the sum of the lines read is **incomplete**: the empty amounts are missing from it. The check does not say *why*; it says *that there is something to explain*, and that is its job.

The count between tables is just as telling:

```python
no_line = ~site["order_ref"].isin(site_l["order_ref"])
print("headers without any line:", int(no_line.sum()), "| lines without a header:", int((~site_l["order_ref"].isin(site["order_ref"])).sum()))
print(site.loc[no_line, "customer_email"].value_counts().to_string())
```
<!--output-->
```text
headers without any line: 60 | lines without a header: 0
customer_email
test@example.com    60
```

The 60 orders without lines all have the same address, `test@example.com`: they are the web team's test orders. A simple referential integrity check ("every order has at least one line") found them without knowing that they existed. Such rows, whose counterpart is missing in the other table, are called **orphans**; they are almost always the symptom of another defect.

### 3.2.5 Checks over time: holes, future dates, and breaks

Series of data have one more dimension, **time**, and three checks go with it.

- **Impossible dates**: in the future (an order dated tomorrow) or before the business started.
- **Holes**: a day or a week without any row although activity is never zero. In the website's export, there are 0 days without an order in 2025; no date is in the future (0).
- **Breaks**: a level, a unit, or a format that changes abruptly. This is the most dangerous one, because each row remains valid.

The break of September 15 is detected by comparing each day with the week before it:

```python
site["date"] = pd.to_datetime(site["created_at"].str.replace("Z", ""), format="ISO8601").dt.normalize()
site["t"] = site["total"].map(T.site_amount_to_number)
daily = site.groupby("date")["t"].median()
daily_ratio = daily / daily.rolling(7).median().shift(1)
first = daily_ratio[daily_ratio > 10]
print("first day whose median amount is more than 10 times that of the week before:", first.index[0].date(), "| ratio:", round(first.iloc[0]))
```
<!--output-->
```text
first day whose median amount is more than 10 times that of the week before: 2025-09-15 | ratio: 147
```


On September 15, 2025, the ratio is 147: the median amount of an order jumps from about \$80 the week before to more than 11,600. No row, taken on its own, is invalid; it is the **series** that breaks. (A change of unit multiplies by 100; the rest comes from the ordinary variation between days, with about seventeen orders a day.)

![Median amount of the website's orders by month, read without precautions (logarithmic scale). It is around \$80 from January to August, then in the thousands from September on: since September 15, the platform has exported its amounts in cents.](figures/ch03-website-break.png)

The monthly median is \$85.7 in August and 8,396 in October, or 98 times more. An analyst who had simply added up the website's amounts would have announced a revenue forty times the real one (3.3.3). The check over time costs five lines and prevents this mistake.

> ⚠️ **Pitfall: a row-by-row check is blind to breaks.** Checks on form, range, and uniqueness judge each row in isolation. To see a break, you must compare **periods**: a level, an average, a distribution of values. The general rule is to check each quantitative column **over time**, before aggregating it.

> 📒 **Practice.** Workbook, chapter 3: applications 3.3 and 3.4, exercises 3.7 and 3.8.

### 3.2.6 A check report

When checks multiply, we put them in a **report**: one row per rule, with the source, the severity, the number of failures, the rate, and an example. Here is the principle, on the CRM checks; the full report brings the three sources together:

```python
report = T.summarize_checks({f"CRM: {k}": v for k, v in crm_rules.items()}, len(crm))
report["severity"] = ["warning", "error", "warning", "warning", "error", "error"]
print(report.sort_values("rate_pct", ascending=False).head(5).to_string(index=False))
```
<!--output-->
```text
                         check  failures  rate_pct severity
CRM: consent outside {yes, no}      2428      34.0  warning
    CRM: unreadable birth date       666       9.3    error
      CRM: city not recognized       634       8.9  warning
   CRM: postal code ≠ 5 digits       199       2.8    error
                 CRM: test row       140       2.0    error
```


The principle comes down to three moves: **gather** the masks, turn them into a table, **sort** by importance. The figure gives the complete view of the three sources: 14 rules, 9 of them classed as "error".

![Check report: share of failing rows for each rule on the three sources, with the number of rows in parentheses. Red: error (to correct or to block); orange: warning.](figures/ch03-check-report.png)

A good report gives, for each rule, **a few examples of failing rows**: that is what makes the report actionable. Here are three malformed emails from the CRM:

```python
print(crm.loc[crm_rules["malformed email"], ["crm_id", "email"]].head(3).to_string(index=False))
```
<!--output-->
```text
crm_id                         email
  6450  vemonea..ostlin@mail.example
  2108 fevinia..valvane@mail.example
  2106   orlonel..kelkan@example.org
```

The doubled dot jumps out (in other rows, it is the `@` that is doubled): the example tells you the cause faster than the counter does.

### 3.2.7 The same checks in SQL

When the data live in a database, the checks are written in SQL, in two ways.

The first is **preventive**: the database **refuses** an invalid row when it is written, thanks to **constraints** declared on the table (`PRIMARY KEY`, `NOT NULL`, `UNIQUE`, `CHECK`). This is the strongest check, since invalid data never get in:


```python
con.execute("""CREATE TABLE clean_customers (crm_id INTEGER PRIMARY KEY, postal_code TEXT CHECK (postal_code IS NULL OR length(postal_code) = 5),
                                              consent TEXT CHECK (consent IN ('yes', 'no')))""")
try:
    con.execute("INSERT INTO clean_customers VALUES (1, '1234', 'yes')")
except sqlite3.IntegrityError as e:
    print("row refused:", e)
```
<!--output-->
```text
row refused: CHECK constraint failed: postal_code IS NULL OR length(postal_code) = 5
```

Notice the `IS NULL OR` for the postal code. It is there for the reader: in SQL, a `CHECK` constraint refuses a row only if its condition is **false**, and a condition on an empty value is neither true nor false. An empty consent would therefore be accepted too; to forbid it, add `NOT NULL`.

The second way is **detective**: we query data that are already there, with check queries that return the failing rows. Here is the format check on the postal code:

```sql
SELECT COUNT(*) AS failures FROM crm WHERE postal_code IS NOT NULL AND length(postal_code) <> 5;
```
<!--output-->
```text
 failures
      199
```

the uniqueness check on the normalized email, by grouping:

```sql
SELECT lower(trim(email)) AS normalized_email, COUNT(*) AS n_rows FROM crm
WHERE email IS NOT NULL AND email <> 'test@example.com'
GROUP BY lower(trim(email)) HAVING COUNT(*) > 1 ORDER BY n_rows DESC LIMIT 3;
```
<!--output-->
```text
              normalized_email  n_rows
   zomonin.valgren@example.org       3
    yulono.wenmer@mail.example       3
tamonia.nevtier21@courier.test       3
```

and the orphan check, with an anti-join (Volume I, section 3.2.3):

```sql
SELECT COUNT(*) AS headers_without_lines FROM site s LEFT JOIN site_lines l ON l.order_ref = s.order_ref WHERE l.order_ref IS NULL;
```
<!--output-->
```text
 headers_without_lines
                    60
```

The first and third queries give the same numbers as pandas (199 and 60); the second lists the addresses that are repeated most. The two approaches complement each other: the constraint guards the door, the check query inspects the house. A well-designed database declares its constraints, but files (CSV, exports, spreadsheets) have **no** constraints at all: that is where checks in code are indispensable.

> 📒 **Practice.** Workbook, chapter 3: application 3.2, exercise 3.9.

### 3.2.8 What to do when a check fails?

A check that fails calls for a **decision**, and the decision depends on the severity. There are four possible responses.

| Response | When | Example in the shop |
|---|---|---|
| **Block** | the error invalidates everything that follows | the register's total does not add up: we do not publish the month's revenue |
| **Quarantine** | the faulty rows are set aside, the rest goes through | the test orders are moved to a separate table |
| **Correct** | the correction is certain and reversible | normalize "Yes", "Y", "1" to "yes" |
| **Warn** | the gap is known and tolerable | a city written in capitals |

Three rules of common sense.

1. **Never correct silently.** Every automatic correction must be counted, logged, and reproducible: "2,428 consents normalized to "yes", 140 "no" kept". A file corrected without a trace is a file whose contents nobody knows any longer.
2. **Keep the original.** We do not modify the source: we produce a cleaned version alongside it, and we keep the raw one, which is the only evidence in case of a dispute.
3. **Decide on the severity before launching the checks**, not after seeing the results. A severity set after the fact always ends up playing down whatever is inconvenient.

> ✅ **Key takeaways from section 3.2.**
> - A check is a named rule that **returns the failing rows**, with a severity, and that can be rerun on each delivery.
> - Checks **between columns** are more precise than range checks on one column; **control totals** and **counts between tables** catch defects that no row check can see.
> - A row-by-row check is blind to **breaks over time**: we compare periods.
> - In SQL, we **prevent** (constraints) and we **detect** (check queries); on files, everything has to be written.
> - A check that fails calls for a decision: **block, quarantine, correct, or warn**; never correct silently.

> 📒 **Practice.** Workbook, chapter 3: applications 3.2 to 3.4, exercises 3.6 to 3.9.


## 3.3 Reconciling sources

The checks of the previous section judge **one** source against its own rules. **Reconciliation** compares **two** sources that claim to describe the same reality (the December sales, the list of products) and seeks to **explain every gap**. It is what accountants do when they compare the bank statement with the ledger: you do not stop at "the two totals are close", you stop at "the gap of \$12,051.53 is exactly these 121 orders exported twice".

### 3.3.1 Two sources, one measure

To reconcile, you must first agree on three things.

- **The measure**: which number are we talking about? (revenue from **all orders** or **without cancellations**? **with tax** or before tax? on which date: that of the order or that of the payment?)
- **The scope**: which rows are concerned? (the Website channel only? the year 2025? the test orders?)
- **The reference source**: if the two say different things, which one do we believe first? We choose the one **closest to the event** (the register records the sale at the moment it takes place) or the one that is **checked the most** (the database feeds the accounts). This choice is a convention, and it must be written down.

We will reconcile three pairs of the shop's sources, in increasing order of difficulty.

| Pair | Measure | Matching key | Difficulty |
|---|---|---|---|
| **Website against database** | revenue of the Website channel in 2025 | order number | the export is messy (unit, duplicates, tests) |
| **Register against database** | revenue of the Shop channel in 2025 | ticket + item + quantity + price | twelve files, three formats, empty amounts |
| **Catalog against products** | list of products and their cost | **none**: a foreign code, a rewritten description | the key has to be built |

### 3.3.2 The method in three steps

A serious reconciliation always follows the same order, from the coarsest to the finest.

1. **Count.** Do the two sources have the same number of rows (of orders, customers, products)? A gap in the counts already tells you whether rows are being lost, duplicated, or invented.
2. **Sum.** Do the two sources have the same total? We compare the totals of the agreed measure, and we note the gap (absolute and relative).
3. **Explain.** We break the gap down into **causes** with numbers, until the sum of the causes equals the gap. Only this step turns "it is more or less right" into "it is right, and here is why".

> 💡 **Intuition.** It is a treasure hunt: the first step says *whether there is* a problem, the second *how big* it is, the third *where it is hiding*. You are done only when the remaining gap is zero (or below a tolerance decided in advance, see 3.4).

The waterfall chart is the tool that makes the third step readable: one bar for the starting total, one bar per cause (upward or downward), and one bar for the final total, which must land exactly on the reference.

### 3.3.3 The website against the database: off by a factor of forty

Let us start with the first two steps on the website's export, for the Website channel in 2025. We count the rows, then we add up the amounts **without precautions** (the text becomes a number, and that is all):

```python
t_export = site["total"].map(T.site_amount_to_number)
db_site = orders[(orders["channel"] == "Website") & (orders["order_date"] >= "2025-01-01")]
db_revenue = db_site["order_id"].map(lines.groupby("order_id")["amount"].sum()).sum()
print("count:", len(site), "export rows against", len(db_site), "orders in the database")
print("sum  :", f"${t_export.sum():,.2f} against ${db_revenue:,.2f}")
```
<!--output-->
```text
count: 6259 export rows against 6078 orders in the database
sum  : $25,012,599.35 against $617,715.45
```


The export has 181 more rows than the database (6,259 against 6,078), and its total is **40.5 times** that of the database. This gap is no rounding error: several causes are hiding in it, which section 3.2 taught us to recognize. Let us take them in order, starting with the heaviest.

**First cause: the unit.** From September 15 on, the date changes format (it ends with `Z`) and, at the same time, the amounts are expressed in **cents**. We can see it by comparing the average amounts before and after:

```python
after = site["created_at"].str.endswith("Z")                       # date format of the new platform
print(t_export.groupby(after).mean().round(1).to_string())
```
<!--output-->
```text
created_at
False     102.5
True     9781.2
```


The average amount is \$102.5 before (the `False` row) and 9,781.2 after (the `True` row): about a hundred times more, for orders that have not changed. We divide by one hundred the amounts of the 2,518 rows in the new format (the result is called `t_usd` below). Note that we **infer** the change of unit from what we observe; we have not read it anywhere: it will have to be **confirmed** by the website team.

**Second and third causes: the tests and the copies.** The test orders are recognized by their address, the copies by their repeated number (the platform exported some orders again). We set them aside and build the waterfall:

```python
test = site["customer_email"].eq("test@example.com")
copy = site["order_ref"].duplicated(keep="first") & ~test
steps = [("Raw sum of the export", t_export.sum()), ("amounts in cents (÷ 100)", t_usd.sum() - t_export.sum()),
         ("test orders", -t_usd[test].sum()), ("export duplicates", -t_usd[copy].sum())]
tab = pd.DataFrame(steps, columns=["step", "amount"]); tab["running_total"] = tab["amount"].cumsum()
print(tab.round(2).to_string(index=False))
print("database:", round(db_revenue, 2), "| remaining gap:", abs(round(tab["running_total"].iloc[-1] - db_revenue, 2)))
```
<!--output-->
```text
                    step       amount  running_total
   Raw sum of the export  25012599.35    25012599.35
amounts in cents (÷ 100) -24382796.13      629803.22
             test orders       -36.24      629766.98
       export duplicates    -12051.53      617715.45
database: 617715.45 | remaining gap: 0.0
```


![Reconciliation waterfall of the Website channel: from the raw sum of the export (25 million dollars) to the revenue in the database (618,000 dollars). On the left, the overview; on the right, a zoom on the two small causes (truncated axis: the first and last bars are cut off).](figures/ch03-website-waterfall.png)

The waterfall is exact: **the remaining gap is \$0.0**. The change of unit alone explains \$24,382,796, the 121 export duplicates \$12,051.53, and the 60 test orders \$36.24. What is left, 6,078 orders for \$617,715.45, **equals** the database, cent for cent. Note two details. The test orders weigh almost nothing in dollars (each is entered as `1,00`, which our division by one hundred turns into one cent for the 24 dated after the change), but they are not harmless in a **count** (60 orders that do not exist). And if we had corrected only the unit, we would have kept \$12,000 of duplicates.

> ⚠️ **Pitfall: correcting in the wrong order.** If you remove the duplicates **before** converting the unit, you remove amounts whose size depends on the date: the gap computed for each step changes, even if the final total is still right. Decide on an order and stick to it: here, first the **formats** (unit), then the **stray rows** (tests, duplicates).

There remain three points that are not gaps but matters of **definition**.

**Cancellations.** The export contains canceled orders. The database contains them too (it carries no status): they are therefore **in both totals**, and create no gap. But they matter for the revenue actually **collected**:

```python
canceled = clean["status"].str.lower().eq("cancelled")
print("canceled orders:", int(canceled.sum()), "| amount:", f"${clean.loc[canceled, 'usd'].sum():,.2f}")
```
<!--output-->
```text
canceled orders: 181 | amount: $17,551.32
```


181 orders are canceled, for \$17,551.32 (2.8% of revenue). This amount explains **no gap between the sources**, but it does explain the gap between two **definitions** of revenue: \$617,715.45 for all orders, \$600,164.13 without cancellations. When management says "the website gives me one number and accounting another", the first thing to ask is: *with or without cancellations?* (Beware of a coincidence: the export also had 181 rows too many, but those are 60 tests and 121 duplicates, not the canceled orders. Two equal counts do not prove that we are talking about the same rows.)

**Rounding.** Is an order's header total the sum of its lines? Each line is rounded to the cent, and the total adds up these rounded amounts; if we recompute the lines without rounding, small gaps appear.

```python
line_sum = site_l.assign(m=site_l["qty"] * site_l["unit_price"] * (1 - site_l["discount_pct"] / 100)).groupby("order_ref")["m"].sum()
diff = clean["usd"].values - clean["order_ref"].map(line_sum).values
print("sum of the gaps:", f"${diff.sum():.3f}", "| largest gap:", f"${np.abs(diff).max():.3f}", "| orders off by more than half a cent:", int((np.abs(diff) > 0.005).sum()))
```
<!--output-->
```text
sum of the gaps: $0.078 | largest gap: $0.016 | orders off by more than half a cent: 172
```


The rounding gaps are quite real (172 orders), but their sum is \$0.078 over more than six thousand orders: they cancel each other out. We do not **explain** them one by one; we set a **tolerance** (for example, one cent per line) and check that they stay below it (3.4.2).

**The time zone.** The new format ends with `Z`, which means "UTC time". If the times really had been converted to UTC, some orders would change date: in New York, an order placed at 11:30 p.m. would be dated the next day; in Paris, one placed at 12:30 a.m. would be dated the day before. The website's **daily** totals would no longer match those of the database. Let us check, order by order, what the database says:

```python
cl = clean.assign(order_id=clean["order_ref"].str.extract(r"WEB-(\d{6})")[0].astype(int)).merge(orders[["order_id", "order_date", "order_time"]], on="order_id")
same_day = (pd.to_datetime(cl["created_at"].str.replace("Z", ""), format="ISO8601").dt.strftime("%Y-%m-%d") == cl["order_date"])
same_time = (cl["created_at"].str[11:16] == cl["order_time"])
print("same day as the database:", round(100 * same_day.mean(), 1), "% | same time as the database:", round(100 * same_time.mean(), 1), "%")
```
<!--output-->
```text
same day as the database: 100.0 % | same time as the database: 100.0 %
```


The dates and times are **identical** to those in the database, including after September 15. Either the `Z` is a misleading label (the time written is the local time), or the database is in UTC too; in both cases, **the two sources agree on the day of every order**, and the time zone creates no gap in our daily totals. It could still distort an analysis **by hour**, and even by day if both sources were in UTC: the website's orders run from 8:00 a.m. to 9:59 p.m., so a shift of two hours would take none of them past midnight, but the four or five hours of New York would. What matters is to have **checked** it instead of assuming it, and to put the question to the website team.

> 📒 **Practice.** Workbook, chapter 3: application 3.5, exercise 3.11.

### 3.3.4 The register against the database: twelve files, three formats

The shop's cash register sends one file per month. During the year, the software changed format twice. We can see it by grouping the files by their characteristics:

```python
print(files.groupby(["encoding", "separator", "decimal", "columns"]).agg(files=("file", "count"), first=("file", "min"), last=("file", "max")).to_string())
```
<!--output-->
```text
                                     files                 first                  last
encoding  separator decimal columns                                                   
cp1252    ;         ,       8            6  register_2025-01.csv  register_2025-06.csv
utf-8-sig ,         .       9            3  register_2025-10.csv  register_2025-12.csv
          ;         ,       8            3  register_2025-07.csv  register_2025-09.csv
```

Three formats: from January to June, a `cp1252` file with `;` and a decimal comma; from July to September, the same but in UTF-8 (and the header of the quantity column becomes "Quantity", while the date switches to a two-digit year); from October to December, a comma as the separator, a decimal point, fields in quotation marks, and a **ninth column** (the discount). The function `read_register` in `build/tools_ch03.py` absorbs these differences; writing one is a cleaning task, covered in sections 1.4.6 and 2.2.3, and what interests us here is what it returns: a single table of 12,678 lines.

First and second steps:

```python
db_shop = lines.merge(orders[["order_id", "order_date", "channel"]], on="order_id")
db_shop = db_shop[(db_shop["channel"] == "Shop") & (db_shop["order_date"] >= "2025-01-01")]
print("count:", len(register), "lines in the register against", len(db_shop), "in the database")
print("sum  : read", round(register["amount"].sum(), 2), "| printed total", round(files["printed_total"].sum(), 2), "| database", round(db_shop["amount"].sum(), 2))
```
<!--output-->
```text
count: 12678 lines in the register against 12611 in the database
sum  : read 547896.42 | printed total 560973.91 | database 560973.91
```


Two lessons. The register has 67 **more** lines than the database, and the sum of the amounts read is lower by \$13,077.49: two defects that pull in opposite directions (extra lines, missing amounts). And the **total printed** by the register (\$560,973.91) is **equal** to that of the database (\$560,973.91): this total is right, and it is the lines we have read that are at fault.

For the third step, we have to go down to the level of the **line**. The register has no line identifier; we build a key from the ticket number, the item (in lowercase), the quantity, the price, and a **rank** that separates identical lines on the same ticket (the rank is 0 for the first, 1 for the second, and so on). The matching is done with an **outer merge**, which keeps the lines from both sides and indicates where they come from:

```python
r = T.match_register_database(register, orders, lines, products)
print(r["_merge"].value_counts().to_string())
```
<!--output-->
```text
_merge
both          12611
left_only        67
right_only        0
```


12,611 lines are found on both sides, **67** exist only in the register, and **0** only in the database. No line of the database is absent from the register (nothing is lost), but 67 register lines have no counterpart: they are **copies**, that is, lines scanned twice. The rank shows it: the copy takes rank 1 (or 2, if the customer really had bought the item on two lines), and the database has no line of that rank for this ticket.

> 💡 **Intuition.** Without the rank, the merge would have matched both copies to the **same** line of the database, and we would have seen nothing: the duplicates would simply have doubled the rows after the join (the trap of Volume I, section 3.2.6). The key must be **fine enough for each line to have only one possible match**.

We can now explain the gap in the sum. We remove the copies, fill in the empty amounts (a register line without an amount, but which exists in the database), then take the discounts into account:

```python
copies = r[r["_merge"] == "left_only"]
empty = r[(r["_merge"] == "both") & r["amount"].isna()]
qp = empty["qty"] * empty["unit_price"]
steps = [("Sum of the amounts read", register["amount"].sum()), ("scan copies", -copies["amount"].sum()),
         ("empty amounts filled in (qty × price)", qp.sum()), ("discounts on the empty lines", -(qp - empty["amount_db"]).sum())]
tab_r = pd.DataFrame(steps, columns=["step", "amount"]); tab_r["running_total"] = tab_r["amount"].cumsum()
print(tab_r.round(2).to_string(index=False))
```
<!--output-->
```text
                                 step    amount  running_total
              Sum of the amounts read 547896.42      547896.42
                          scan copies  -3126.29      544770.13
empty amounts filled in (qty × price)  16518.59      561288.72
         discounts on the empty lines   -314.81      560973.91
```


![Reconciliation waterfall of the register: from the sum of the amounts read in the twelve files to the total printed by the register, equal to that of the database. Truncated vertical axis.](figures/ch03-register-waterfall.png)

The remaining gap is \$0.0: the explanation is **complete**. The 398 empty amounts found in the database are worth \$16,518.59 at full price; the discounts (which the register prints only from October on) bring them back to their exact value, \$314.81 less. Remember the mechanics: **each step of the waterfall is a number that we have computed, not a remainder that we have "filed away somewhere"**. A gap that can be explained only by a "miscellaneous" item is not explained.

One last check of the reconciliation: are the copies we found really the duplicates of the double scan? The built-in truth gives, for each file, the number of duplicated lines: the twelve counts **coincide** with those of our matching. In a real study, you do not have this truth: you would replace it with a question to the register team ("could you have a double scan?") and with the fact that the printed total is met.

> 📒 **Practice.** Workbook, chapter 3: application 3.6, exercise 3.10.

### 3.3.5 The catalog against the products: building the key

The third case is the most frequent in practice and the most delicate: two lists **without a common key**. The supplier's catalog has its own codes (`F-1497`) and its own descriptions; the shop has its product numbers. Only the **description** brings them together, and it is written differently: capitals, accents removed, word order, abbreviations, stray spaces.

We start with a **normalization** that removes differences of pure form (accents, case, spaces), then we join on the name:

```python
def name_key(s):
    return s.map(lambda x: T.strip_accents(str(x)).lower().strip())
catalog["key"], products["key"] = name_key(catalog["description"]), name_key(products["product_name"])
m = catalog.merge(products[["product_id", "key", "purchase_cost"]], on="key", how="left")
print("rows after joining on the name:", len(m), "for", len(catalog), "catalog rows | without a match:", int(m["product_id"].isna().sum()))
```
<!--output-->
```text
rows after joining on the name: 196 for 118 catalog rows | without a match: 40
```


Two surprises. First, the join produced 196 rows for 118 catalog rows: the shop's products have only 60 distinct names for 120 products (each name is carried by two products, at different prices), so each catalog row that finds its name is doubled: this is **the trap of Volume I** (section 3.2.6). Second, 40 catalog rows have no match at all.

To separate products with the same name, we add a **second key**: the **price**. The catalog's purchase price must be close to the shop's purchase cost, within a few percent; we keep the pairs whose relative gap is at most 3.5% (an example threshold, whose effect application 3.7 of the workbook measures):

```python
m["price_gap"] = (m["purchase_price_before_tax"] / m["purchase_cost"] - 1).abs()
ok = m[m["price_gap"] <= 0.035]
print("codes matched by name + price:", ok["supplier_code"].nunique(), "| codes that still point to two products:", int(ok["supplier_code"].duplicated().sum()))
rest = catalog[~catalog["supplier_code"].isin(ok["supplier_code"])]
print(rest[["supplier_code", "description", "purchase_price_before_tax"]].head(5).to_string(index=False))
```
<!--output-->
```text
codes matched by name + price: 78 | codes that still point to two products: 2
supplier_code       description  purchase_price_before_tax
       F-1707     Diffu. modern                       4.86
       F-1798 New item 6 Glossy                      31.38
       F-1553     Glove. modern                       9.77
       F-1147  compact Étagère                       14.76
       F-1280   compact Garland                      13.98
```


The "name + price" key matches 78 catalog codes, 2 of which still point to **two** products (two products with the same name whose costs are too close to be told apart); these cases are **exceptions**, to be handed to someone, not to be guessed. There remain 40 rows without a match, and the top of the list shows why ("Diffu. modern" is an abbreviation, "compact Étagère" has its words in reverse order).

What does the built-in truth say? Among the codes matched without ambiguity, **76** are exact and 0 wrong: the key is reliable when it decides. Among the 40 remaining rows, 10 are genuinely new products from the supplier (which do not exist in the shop: they **must not** be matched), and 30 are products that we **do have** and that the simple normalization failed to recognize. On the shop's side, 41 products have no matched catalog row: 12 are absent from the supplier's catalog, and the others are hidden among the unrecognized rows. The 30 hard cases are a matter for **fuzzy matching** (section 2.5 of this volume): measures of resemblance between texts rather than strict equality.

> ⚠️ **Pitfall: a manufactured key is not a key.** A manufactured key (normalized name + price) matches things that look alike, not things that are identical. It can be wrong, and the error is silent: if one of two products with the same name and similar costs is missing from our list, the catalog row will be attached to the other without any alert. So we measure **three numbers**: how many certain matches, how many ambiguous, how many unmatched, and we treat each category separately.

> 📒 **Practice.** Workbook, chapter 3: application 3.7.

### 3.3.6 A catalog of the causes of gaps

The three examples showed the most common causes of gaps. Knowing them in advance saves time: go through them **in this order**, from those that weigh on the whole total to those that affect a few rows.

| Cause | Symptom | Where we saw it |
|---|---|---|
| **Unit or scale** | constant ratio (×100, ×1,000) between the two totals | website export, cents from September 15 on |
| **Duplicates** | more rows in one source than in the other | export duplicates of the website; double scan at the register |
| **Stray rows** | rows without a counterpart: tests, orphans | the website's test orders |
| **Missing values** | total lower than the printed total | the register's empty amounts |
| **Scope and definition** | gap equal to a known subset | canceled orders (with or without) |
| **Calendar and time zone** | gaps that move from one day to the next | checked: none here |
| **Rounding** | gaps of a few cents, which cancel out | header total against sum of the lines |
| **Discounts, taxes, fees** | gap proportional to the rows concerned | discounts not printed before October |
| **Badly built key** | false or multiple matches | products with the same name in the catalog |

### 3.3.7 When to stop?

A reconciliation stops when the remaining gap is **explained or tolerable**, and not before. There are three exit criteria.

- **Zero gap**: as for the website and the register, the waterfall lands exactly on the reference. This is the ideal case.
- **Explained but nonzero gap**: a known cause cannot be quantified precisely (the discounts before October, if we had not had the database). We write it down, with a **range**.
- **Tolerable gap**: below a threshold set in advance (3.4.2), and with causes of the same nature as rounding.

There are also reasons **not** to stop: a gap that changes sign from one month to the next, a cause whose weight is growing, a "miscellaneous" item that exceeds the threshold. In all these cases, the reconciliation is not finished.

Always finish with a **reconciliation note** of half a page: the sources and their extraction dates, the measure and the scope, the three steps with their numbers, the waterfall, the decisions made ("the website's amounts are divided by one hundred from September 15 on, to be confirmed"), and the remaining exceptions with a person in charge. It is this note, far more than the code, that allows someone else to **redo and believe** your result (chapter 4 of this volume turns it into a standard document).

> ✅ **Key takeaways from section 3.3.**
> - To reconcile is to compare two sources on **the same measure and the same scope**, and to **explain every gap** by causes with numbers.
> - The method: **count, sum, explain**; the waterfall makes the third step readable, and must land **exactly** on the reference.
> - The common causes: unit, duplicates, stray rows, missing values, definitions, calendar, rounding, discounts, badly built keys.
> - Without a common key, we **build** one (normalization, price, rank) and distinguish certain, ambiguous, and unmatched cases.
> - A reconciliation ends with a **note**: the numbers, the decisions, the exceptions, and the person in charge of each.

> 📒 **Practice.** Workbook, chapter 3: applications 3.5 to 3.7, exercises 3.10 and 3.11.


## 3.4 ➕ Going further: reconciliation rules, tolerance thresholds, exception reports

> 🧭 **Supplementary section.** It does not change the method of 3.3; it puts it on a **production footing**. When a reconciliation is done once, an analysis notebook is enough. When it is repeated every month, you need written rules, thresholds decided in advance, and an exception report that other people can work through without you. The rest of the volume does not depend on it.

### 3.4.1 Writing a reconciliation rule

A reconciliation rule is a **contract** between two sources. It is described in eight fields.

| Field | Question | Example (register against database) |
|---|---|---|
| **Identifier** | what do we call it? | R3 |
| **Measure** | what are we comparing? | revenue with tax, after discounts |
| **Source A, source B** | which one is the reference? | A: register files; B: database (reference) |
| **Scope** | which rows? | Shop channel, year 2025 |
| **Key** | how do we match? | ticket + item + quantity + price + rank |
| **Tolerance** | what gap do we accept? | \$1 on the total, \$0.01 per line |
| **Severity** | what happens if there is a gap? | error: we do not publish the month's revenue |
| **Owner** | who deals with the gap? | register team |

Writing these eight fields before running the rule forces you to settle questions that would otherwise be decided by feel ("the website and the register are close, that will do"). Two rules in the same table do not contradict each other, because each has its own scope and its own reference.

### 3.4.2 Tolerance thresholds

A gap of zero is rare as soon as the sources do not round in the same way; so you must decide **from what gap on you start to worry**. There are three ways to set a threshold.

- **Absolute**: a gap of more than \$1 on the total, of more than one cent on a line. Suited to amounts in dollars and to totals whose order of magnitude is known.
- **Relative**: a gap of more than 0.5% of the reference total. Suited to cases where the order of magnitude varies (a month of December weighs twice as much as a month of February).
- **Combined**: we accept the gap if it is below the **larger** of the two thresholds (one dollar **or** 0.01%), which prevents a relative threshold from becoming ridiculously small for a very small total.

We also distinguish the tolerance **per line** (each amount agrees to the cent) from the tolerance **on the total** (the sum agrees). The two do not say the same thing: a total can agree because errors of opposite signs **cancel each other out**. The golden rule is to check both, and to look also at the sum of the gaps **in absolute value**: if it is much larger than the algebraic sum, errors are canceling out and deserve a look.

```python
def within_tolerance(a, b, abs_tol=0.01, rel_tol=0.0):
    """true if |a − b| does not exceed the larger of the two tolerances"""
    return abs(a - b) <= max(abs_tol, rel_tol * abs(b))

read_t, ref_t = register["amount"].sum(), db_shop["amount"].sum()
print("raw sum:", within_tolerance(read_t, ref_t, abs_tol=1.0), "| within 0.5%:", within_tolerance(read_t, ref_t, abs_tol=1.0, rel_tol=0.005))
```
<!--output-->
```text
raw sum: False | within 0.5%: False
```


The register's raw sum passes **neither** threshold: the gap is 2.33% of the total, more than four times the 0.5% tolerance. Let us return to the website example (3.3.3): the rounding gaps between the header total and the sum of the lines come to \$0.078 as an algebraic sum and \$3.09 in absolute value. This difference between the two sums (the algebraic sum is much smaller than the sum of the absolute values) says that the errors have opposite signs and cancel out, as rounding errors do: this is the behavior of **noise**, not of a bias. If the two sums had been equal, all the gaps would have had the same sign, and we would have had to look for a **systematic** cause (a rounding rule that differs from one source to the other, for example).

> ⚠️ **Pitfall: a tolerance that swallows a bias.** A wide threshold makes reconciliation easy and useless. Set the thresholds **before** seeing the gaps, **justify them** (for example: half a cent of rounding per line, multiplied by the square root of the number of lines), and keep an eye on the **trend**: a gap of 0.3% every month, always in the same direction, is a bias even if it is below the threshold.

### 3.4.3 Applying the rules: before and after cleaning

Let us put the rules to work on the website and the register. Each rule is evaluated **before** and then **after** the corrections of 3.3, which gives a reconciliation dashboard (A is the source, B the reference):

```python
rules = [("R1", "Website revenue (all orders)", t_export.sum(), db_revenue, 1.0, 0.0, clean["usd"].sum()),
         ("R2", "Website orders", len(site), len(db_site), 0, 0.0, len(clean)),
         ("R3", "Register revenue", read_t, ref_t, 1.0, 0.0, tab_r["running_total"].iloc[-1]),
         ("R4", "Register lines", len(register), len(db_shop), 0, 0.0, int((r["_merge"] == "both").sum())),
         ("R6", "Website rounding (algebraic sum)", float(diff.sum()), 0.0, 1.0, 0.0, float(diff.sum()))]
res = pd.DataFrame([{"rule": i, "label": n, "A": round(a, 2), "B": round(b, 2), "before": "OK" if within_tolerance(a, b, at, rt) else "GAP",
                     "after": "OK" if within_tolerance(ap, b, at, rt) else "GAP"} for i, n, a, b, at, rt, ap in rules])
print(res.to_string(index=False))
```
<!--output-->
```text
rule                            label           A         B before after
  R1     Website revenue (all orders) 25012599.35 617715.45    GAP    OK
  R2                   Website orders     6259.00   6078.00    GAP    OK
  R3                 Register revenue   547896.42 560973.91    GAP    OK
  R4                   Register lines    12678.00  12611.00    GAP    OK
  R6 Website rounding (algebraic sum)        0.08      0.00     OK    OK
```


Before cleaning, 1 rule out of 5 is met (rounding, where there is nothing to clean); afterward, all 5 are. This is the expected result: the cleaning of 3.3 **resolved** the gaps in counts and totals. Rule R5, on the catalog (match rate), is not in this table because it compares no two totals: it measures a **rate** (78 codes out of 118 here, or 66%) that simple normalization is not enough to bring up to the threshold, and it stays open until fuzzy matching (section 2.5).

For the tolerance per line, we check that each amount read in the register agrees, to the cent, with the database:

```python
both = r[r["_merge"] == "both"].dropna(subset=["amount"])
line_gap = (both["amount"] - both["amount_db"]).abs()
print("lines compared:", len(both), "| off by more than one cent:", int((line_gap > 0.01).sum()), "| largest gap:", round(float(line_gap.max()), 4))
```
<!--output-->
```text
lines compared: 12213 | off by more than one cent: 0 | largest gap: 0.0
```


Of the 12,213 lines compared, not one falls outside the one-cent tolerance (0): when the register has an amount, it is **right**; it was the **missing** amounts that were the problem.

### 3.4.4 The exception report

A reconciliation in production yields two deliverables: the **dashboard** of the rules (above) and the **list of exceptions**, that is, the rows or batches of rows that break a rule and require an action. An exception includes at least:

- **where**: the source and the reference (file and ticket, order number, supplier code);
- **what**: the nature of the gap (copy, empty amount, test, unrecognized description);
- **how much**: the amount at stake, when there is one;
- **why**: the probable cause;
- **who**: the owner, the person who can correct it **at the source**;
- **where it stands**: the status (to do, in progress, corrected at the source, accepted).

We gather the exceptions from our three pairs into a common table. To keep it narrow, we leave out the probable cause, which is the same for all the exceptions of one nature:

```python
def exceptions(source, nature, ref, amount, owner):
    return pd.DataFrame({"source": source, "nature": nature, "reference": ref, "amount": amount, "owner": owner, "status": "to do"})

exc_report = pd.concat([
    exceptions("Register", "scan copy", copies["file"] + " / " + copies["ticket"], copies["amount"], "register team"),
    exceptions("Register", "empty amount", empty["file"] + " / " + empty["ticket"], empty["amount_db"], "register team"),
    exceptions("Website", "export duplicate", site.loc[copy, "order_ref"], t_usd[copy], "web team"),
    exceptions("Website", "test order", site.loc[test, "order_ref"], t_usd[test], "web team"),
    exceptions("Catalog", "unrecognized description", rest["supplier_code"], np.nan, "purchasing")], ignore_index=True)
print(exc_report.sort_values("amount", ascending=False).head(5).to_string(index=False))
```
<!--output-->
```text
  source           nature                     reference  amount         owner status
Register        scan copy register_2025-04.csv / T26399  485.76 register team  to do
Register     empty amount register_2025-05.csv / T27879  364.32 register team  to do
 Website export duplicate                    WEB-025612  287.60      web team  to do
 Website export duplicate                    WEB-028792  279.38      web team  to do
 Website export duplicate                    WEB-031582  274.31      web team  to do
```


The report has 686 exceptions, 645 of which have an amount. Each one is **actionable**: an owner and a reference are enough for someone other than you to deal with it. (The 2 ambiguous catalog codes of 3.3.5 would have to be added as well.) Note what the report does **not** contain: the website's amounts in cents. That is not a row-by-row exception but a **batch defect** (2,518 rows at once), which is dealt with in one go, at the source, by a single decision ("export in dollars"). A good report separates **systemic defects**, which are corrected upstream, from **individual exceptions**, which are dealt with one by one.

### 3.4.5 Sorting: where is the money?

When there are many exceptions, we do not deal with them in order of arrival but in order of **weight**. An exception has two weights: its **amount** and its **count**. We summarize them by nature:

```python
print(by_nature.sort_values("amount", ascending=False).round(2).to_string(index=False))
```
<!--output-->
```text
  source                   nature  rows   amount
Register             empty amount   398 16203.78
 Website         export duplicate   121 12051.53
Register                scan copy    67  3126.29
 Website               test order    60    36.24
 Catalog unrecognized description    40      NaN
```


![Reconciliation exceptions by nature: amount at stake and number of rows. The catalog's exceptions have no amount and do not appear.](figures/ch03-exceptions.png)

The empty amounts account for 52% of the amount of the exceptions that have one, and the website's export duplicates for 38%: two natures weigh almost everything, and dealing with these two settles most of the financial stakes. The 40 catalog descriptions without a match have **no** amount, but they block another use (tracking purchase costs): the criterion for priority does not come down to dollars.

> 💡 **Intuition.** This is the Pareto principle again: one or two natures of exception carry the largest share of the stakes. Look for them first, but do not forget that an exception that costs little **today** can be the early sign of a wider defect (the test orders, harmless in dollars, showed up as orphans in 3.2.4).

### 3.4.6 Resolving and tracking

An exception is not resolved when you **exclude** it from the analysis, but when its **cause** has been dealt with. A simple life cycle is enough:

| Status | Meaning | Who decides |
|---|---|---|
| **To do** | detected, nobody has dealt with it yet | the analyst |
| **In progress** | an owner has taken on the case | the owner of the exception |
| **Corrected at the source** | the data are corrected where they are produced | the owner of the exception |
| **Accepted** | the gap is known and tolerable, with a written justification | the shop's owner, with the analyst |

Three habits make the tracking last.

1. **Go back to the root cause.** Correcting 121 export duplicates is pointless if the export produces 121 new ones the following month. For each nature, ask: *what has to change at the source so that this exception does not come back?* (a unique key in the export, a check for breaks in the unit, a form that enforces the date format).
2. **Measure the stock and the age of the exceptions.** The number of open exceptions and how old they are indicate the health of the process: a growing stock is a symptom.
3. **Rerun on each delivery.** The rules run on each new export, and the results are archived: you can see whether a gap comes back, and you can prove, three months later, that it was known.

> ✅ **Key takeaways from section 3.4.**
> - A reconciliation rule is written in **eight fields** (identifier, measure, sources, scope, key, tolerance, severity, owner) **before** it is run.
> - A tolerance is set **in advance**: absolute, relative, or combined, per line **and** on the total; comparing the sum of the gaps with the sum of their absolute values distinguishes noise from a bias.
> - An exception report gives, for each exception, **where, what, how much, why, who, where it stands**; we separate **batch defects**, dealt with at the source, from individual exceptions.
> - We sort by weight (amount and count) and go back to the **root cause** so that the exception does not come back.

> 📒 **Practice.** Workbook, chapter 3: application 3.8, exercise 3.12.


## 3.5 ➕ Going further: validation frameworks, pandera and Great Expectations

> 🧭 **Supplementary section.** So far we have written our checks by hand, with pandas functions. That is the right way to **understand**; it is not always the right way to **maintain** a pipeline that runs every week. Two open-source libraries, **pandera** and **Great Expectations**, let you **declare** the rules rather than program them. The rest of the volume does not depend on it.

### 3.5.1 Why a validation framework?

Homemade functions show three weaknesses as the checks multiply. They **scatter** (each analyst writes their own, with their own conventions); they **are hard to read** (a rule is buried in the code that applies it); and they **produce inconsistent reports** (a table here, a message there). A validation framework brings:

- a **declarative language**: you describe what the data must be ("the postal code has five digits"), not how to verify it;
- a **reusable schema**: the same description serves for each delivery, each month, each file;
- a **standard report**: how many rules are met, which ones failed, with which examples;
- **integration** into processing chains: a check that fails can stop the processing.

> 💡 **Intuition.** Moving from homemade functions to a framework is like moving from a **scribbled shopping list** to a **written specification**. The list is enough as long as you are alone and the shopping trips are rare; the specification lets you delegate and repeat.

### 3.5.2 pandera: a schema for a DataFrame

**pandera** is the lighter of the two: a Python library that describes the expected **schema** of a DataFrame (columns, types, checks) and validates it. Here is the schema of four columns of the CRM, including the three whose form we checked by hand:

```python
import pandera.pandas as pa
crm_schema = pa.DataFrameSchema({
    "crm_id": pa.Column(str, unique=True),
    "email": pa.Column(str, pa.Check.str_matches(r"^" + T.RE_EMAIL + r"$"), nullable=True),
    "postal_code": pa.Column(str, pa.Check.str_matches(r"^\d{5}$"), nullable=True),
    "marketing_consent": pa.Column(str, pa.Check.isin(["yes", "no"]), nullable=True),
})
try:
    crm_schema.validate(crm, lazy=True)
except pa.errors.SchemaErrors as e:
    pa_failures = e.failure_cases
print(pa_failures.groupby("column").size().to_string())
```
<!--output-->
```text
column
email                  95
marketing_consent    2428
postal_code           199
```


Three things to note. The schema fits in a few readable lines: **it reads like a specification**. The option `nullable=True` says that a missing value is allowed: this is the separation between completeness and validity of 3.2.2. And the option `lazy=True` asks pandera to **check everything** before reporting the failures, instead of stopping at the first one: without it, you would see only one defect at a time. The counts (95 emails, 199 postal codes, 2,428 consents) are exactly those of our homemade functions (3.2.2): the framework invents nothing, it **organizes**.

> ⚠️ **Pitfall: patterns are "anchored" or not.** pandera's `str_matches` check looks for the pattern **at the beginning** of the value (it does not check the end): `\d{5}` would accept "12345678". We anchor the pattern with `^` and `$`, as above. Frameworks do not excuse you from understanding what a rule does.

The `failure_cases` table (here `pa_failures`) lists each failure with its column, the rule, the faulty value, and the **index** of the row: it is the failure report of 3.2.6, produced without effort. Rules **between columns** are declared at the level of the DataFrame:

```python
amount_schema = pa.DataFrameSchema(
    {"quantity": pa.Column(int, pa.Check.ge(1)), "unit_price": pa.Column(float, pa.Check.gt(0)), "amount": pa.Column(float, pa.Check.gt(0))},
    checks=pa.Check(lambda d: d["amount"] <= d["quantity"] * d["unit_price"] + 0.01, name="line amount ≤ qty × price"), strict=False)
try:
    amount_schema.validate(entered, lazy=True)
except pa.errors.SchemaErrors as e:
    amount_failures = e.failure_cases
print(amount_failures.groupby("check")["index"].nunique().to_string())
```
<!--output-->
```text
check
greater_than(0)              32
line amount ≤ qty × price    53
```


The dependency rule (`line amount ≤ qty × price`) and the range rule (`amount > 0`) find 53 and 32 failing rows: between them, 85 rows, which are the 85 known data entry errors, no more and no less. The framework finds exactly what our functions had found, with a syntax that reads like a specification.

The real gain from pandera appears when **the same schema is used several times**. The register's twelve files have the same logical content: we write the schema once and run it on each file.

```python
register_schema = pa.DataFrameSchema({"qty": pa.Column(int, pa.Check.in_range(1, 20)), "unit_price": pa.Column(float, pa.Check.gt(0)),
                                      "amount": pa.Column(float, pa.Check.gt(0), nullable=False)}, strict=False)
missing = {}
for name, block in register.groupby("file"):
    try:
        register_schema.validate(block, lazy=True)
    except pa.errors.SchemaErrors as e:
        missing[name[-6:-4]] = int(e.failure_cases["index"].nunique())
print(missing)
```
<!--output-->
```text
{'01': 36, '02': 22, '03': 28, '04': 31, '05': 31, '06': 30, '07': 21, '08': 20, '09': 31, '10': 38, '11': 48, '12': 63}
```


Here we declared the amount **not nullable**: each empty amount becomes a failure, and the loop counts 399 failing lines over 12 files. These are the 398 empty amounts of section 3.3.4, plus one empty amount in a scan copy. One schema, twelve files, one count per file: that is the spirit of a delivery check.

> 📒 **Practice.** Workbook, chapter 3: application 3.9.

### 3.5.3 Great Expectations: expectations, suites, reports

**Great Expectations** (often shortened to GX) is richer and heavier. It starts from the same idea, describing the **expectations** you have of the data, but organizes everything around a few objects: a **data source** (a DataFrame, a file, a database), an **expectation** ("the values of this column match this pattern"), an **expectation suite** that groups several rules, a **validation definition** that links a suite to data, and, finally, **reports** (the *Data Docs*) that nonspecialists can read.

The smallest example validates **one** expectation on a batch of data:

```python
import great_expectations as gx
with T.quiet():
    ctx = gx.get_context(mode="ephemeral")
    batch_def = ctx.data_sources.add_pandas("shop").add_dataframe_asset("crm").add_batch_definition_whole_dataframe("all")
    batch = batch_def.get_batch(batch_parameters={"dataframe": crm})
    res = batch.validate(gx.expectations.ExpectColumnValuesToMatchRegex(column="postal_code", regex=r"^\d{5}$"))
print("success:", res.success, "| unexpected values:", res.result["unexpected_count"], "out of", res.result["element_count"], "rows")
```
<!--output-->
```text
success: False | unexpected values: 199 out of 7140 rows
```

The `ephemeral` context lives in memory and leaves no file behind; it is the mode for experiments. The expectation fails (199 unexpected values: the four-digit codes), and the result says how many.

> ⚠️ **Pitfall: a count that does not have the same denominator.** For this expectation, Great Expectations reports the percentage of unexpected values **among the values filled in**, not among all the rows: 199 unexpected values make 3.0% of the postal codes filled in, and 2.8% of all the rows. When you compare with your own indicators, make sure that you are dividing by the same thing.

A **suite** groups the expectations that you want to verify together; the option `mostly` sets the **minimum proportion** of compliant values for the expectation to be met (for example 99%), which translates the tolerance thresholds of 3.4.2:

```python
E = gx.expectations
with T.quiet():
    suite = ctx.suites.add(gx.ExpectationSuite(name="crm"))
    for e in [E.ExpectColumnValuesToNotBeNull(column="email", mostly=0.95), E.ExpectColumnValuesToMatchRegex(column="postal_code", regex=r"^\d{5}$", mostly=0.99),
              E.ExpectColumnValuesToBeInSet(column="marketing_consent", value_set=["yes", "no"], mostly=0.9), E.ExpectColumnValuesToBeUnique(column="crm_id")]:
        suite.add_expectation(e)
    definition = ctx.validation_definitions.add(gx.ValidationDefinition(name="crm_def", data=batch_def, suite=suite))
    result = definition.run(batch_parameters={"dataframe": crm})
print("expectations met:", result.statistics["successful_expectations"], "out of", result.statistics["evaluated_expectations"])
for x in result.results:
    print(f"{x.expectation_config.type:42s} {'OK  ' if x.success else 'FAIL'}  {x.result['unexpected_percent']:.1f}% unexpected")
```
<!--output-->
```text
expectations met: 2 out of 4
expect_column_values_to_not_be_null        OK    3.2% unexpected
expect_column_values_to_match_regex        FAIL  3.0% unexpected
expect_column_values_to_be_in_set          FAIL  48.8% unexpected
expect_column_values_to_be_unique          OK    0.0% unexpected
```


Of the four expectations, 2 are met: the email is sufficiently filled in (fewer than 5% missing) and the identifiers are unique. The postal code (too many four-digit codes) and the consent (too many spellings outside the list) fail. The values of `mostly` (95%, 99%, 90%) are choices that depend on the use, like the thresholds of the dashboard in 3.1.7.

### 3.5.4 The Data Docs

The main attraction of Great Expectations is that it produces an **HTML report** that people can open and share without reading a line of code: the *Data Docs*. Here is what the same suite gives, in a complete GX project. This is a **real screenshot** (taken with a headless browser) of the result page that the library produced on our data.

![Validation result page of Great Expectations (Data Docs) for the shop's CRM: four expectations evaluated, two met, two failed. The page's "Failed Only" filter is on: for the first failed expectation (the consent), we see the number of unexpected values and a sample. Real screenshot of open-source software (Apache 2.0 license) run for this book; the logo, which loads from the Internet, has been hidden.](figures/ch03-gx-datadocs.png)

At the top, you can read the overall **status** and the statistics of the suite; below, **each expectation** (here only those that failed), with its description in plain language, the number and percentage of unexpected values, and a **sample** of these values. On the left, a table of contents by column. Note the wording "48.76% of 7140 total rows": as the pitfall above explains, this percentage is in fact computed on the 4,979 consents filled in. This is the kind of page you can put on a shared space so that the owner, or the website team, can look up the state of the data **without you**. Be careful, though: a sample of unexpected values can contain personal data (an email, a name), so decide who may see the page (chapter 5).

### 3.5.5 Choosing: homemade functions, pandera, or Great Expectations?

The three approaches do the same job; they differ in the effort they ask for and in what they give back.

| | Homemade functions | pandera | Great Expectations |
|---|---|---|---|
| **Getting started** | immediate | one dependency, a few minutes | several objects to configure, heavier |
| **Readability of the rules** | depends on the author | **declarative schema**, very readable | named expectations, very readable |
| **Report** | to be written | detailed table of failures | **shareable HTML report** |
| **Thresholds ("at least 99%")** | to be written | possible, with a custom check | built in (`mostly`) |
| **Integration into a pipeline** | free-form | tests in the code | checkpoints, actions, orchestrators |
| **When to adopt it** | explorations, a single file | **recurring chain in Python**, schema validation on input | several teams, reports to share, many sources |

A few common-sense guidelines. To **explore** an unfamiliar file, homemade functions are enough and read better. To **make a recurring treatment written in Python reliable**, pandera gives the best value for its simplicity. To **share the state of the data with people who do not program**, or to manage many sources, Great Expectations earns back its complexity. In every case, **the tool does not replace thinking**: what we check (the rules), the thresholds, the severity, and what we do about a failure remain human decisions, written down in the data documentation (chapter 4).

> ✅ **Key takeaways from section 3.5.**
> - A validation framework **declares** the rules (schema, expectations) instead of programming them, makes them **reusable**, and produces a standard **report**.
> - **pandera** validates a DataFrame against a schema; `lazy=True` reports all the failures; one schema serves for each delivery.
> - **Great Expectations** organizes sources, expectations, suites, and reports (Data Docs); `mostly` translates a tolerance threshold.
> - Watch out for the **pitfalls in reading the results**: unanchored patterns, the denominator of the percentages.
> - Choose according to the use: homemade functions to explore, pandera for a recurring treatment, Great Expectations to share and to scale up.

> 📒 **Practice.** Workbook, chapter 3: application 3.9.


## Chapter 3 summary

You can now:

- **measure the quality of a file** along six dimensions (completeness, validity, uniqueness, consistency, accuracy, timeliness), each with a **percentage of compliant rows** (or a delay in days), and bring them together in a **dashboard** by source and by use;
- **judge an indicator**: it measures only what it knows how to see (the duplicates recognized by email number only 677 out of 1,000), and it can raise false alarms (exact copies in the register: 154 flagged for 67 true ones);
- **write validation checks** as small functions that return the failing rows: form (type, format, list), range, **dependency between columns**, uniqueness, **control totals**, counts between tables, **checks over time**; gather their results in a report, and write them in **SQL** too (constraints and check queries);
- **decide what to do about a failure**: block, quarantine, correct, or warn, and never correct silently;
- **reconcile two sources** in three steps (count, sum, explain), build a **waterfall** that lands exactly on the reference, build a key when there is none, and distinguish certain, ambiguous, and unmatched cases;
- (optionally) **write reconciliation rules** with their tolerance thresholds, keep an **exception report** (where, what, how much, why, who, where it stands), and **prioritize** it;
- (optionally) **declare** your checks with **pandera** or **Great Expectations**, and read a *Data Docs* report.

The following table sums up **what we measured** on the shop's files.

| Question | Measured result |
|---|---|
| CRM records with email, postal code, **and** consent | 63.8% |
| CRM: rows usable for a newsletter, for a split by age | 58.1%; 88.4% |
| Entered amounts: range rule (1.5 interquartile ranges) against dependency rule | 52 true errors and 351 false alarms; 85 true errors and 0 false alarms |
| Website: break in the unit detected | on September 15, 2025, median amount multiplied by 147 |
| Website: raw sum of the export against database, gap explained by a waterfall | \$25,012,599 against \$617,715.45; remaining gap \$0.0 |
| Register: sum read against printed total, gap explained by a waterfall | \$547,896.42 against \$560,973.91; remaining gap \$0.0 |
| Register: scan copies found by line-by-line matching | 67 lines, confirmed file by file |
| Catalog: codes matched by name + price, ambiguous among them, unmatched | 78; 2; 40 |

The thread running through the chapter fits in one sentence: **quality is measured, checked, and reconciled, and every gap must be explainable to the dollar**. Three habits to keep:

> 🧭 **In practice: three habits.**
> 1. **Measure before you correct.** A dashboard by source and by dimension tells you what to repair first; an indicator is an instrument, not the truth.
> 2. **Write the check, not only the correction.** A check that returns its failing rows, rerun on each delivery, detects the break of September 15; a correction made by hand does not.
> 3. **Do not stop at "more or less".** A reconciliation is finished when the gap is explained by causes with numbers, or is below a tolerance set in advance, and when a note records it.

> ⚠️ **An honest reminder.** The files are **simulated** and their "truth" is known: that is what allowed us to say that there were 1,000 duplicates and that the register's copies really were those ones. In a real study, you will not have this truth: you will have questions to ask the teams that produce the data, and gaps that you explain or that you **declare unexplained**. The thresholds (98%, 0.5%, \$1) are **examples**, to be set with the users.

Chapter 4 extends this thinking: everything we have decided (the rules, the thresholds, the corrections, the exceptions) must be **written down** so that someone else can understand it and do it again. That is the purpose of **data documentation** and **data dictionaries**.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.9 (measuring the quality of the CRM, writing checks, range and dependency checks, detecting a break, reconciling the website, the register, and the catalog, tolerances and exceptions, pandera and Great Expectations) and exercises 3.1 to 3.12.


---

# Chapter 4: Documentation and Data Dictionaries

> "A number that nobody can rebuild is a number that nobody can defend."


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


## 4.1 Documenting datasets and transformations

There are two separate things to document: **what you received** (a dataset, with its history and its defects) and **what you did with it** (a series of transformations, each with a rule and a reason). The first goes into a **sheet**, the second into a **log**. This section shows both, then how to store them so that someone else, or you later on, can replay everything from the raw file.


### 4.1.1 What to document: one sheet per dataset

A dataset is more than a table: it is a table **with a history**. Two files that look identical may not mean the same thing, depending on who produced them, when, and with what scope. The dataset sheet (also called a *datasheet*, or the dataset's "identity card") records ten pieces of information.

| Heading | The question it answers | Example for the CRM |
|----------------|------------------------------|------------------------------|
| **Source** | Who produced it, with which tool? | export from the shop's CRM |
| **Extraction date** | On what date was it obtained? | December 31, 2025 |
| **Scope** | What is in it, and what is not? | customers entered since 2018, duplicates included |
| **Grain** | What is **one row**? | one entry of a record, not one customer |
| **Key** | What identifies a row? | `crm_id`, the entry number |
| **Contents** | How many rows and columns, what fingerprint? | measured by the code |
| **Known limits** | Which defects have already been spotted? | duplicates, mixed formats, test rows |
| **Version** | Which version, which file name? | `v1` |
| **Owner** | Who answers questions about this dataset? | the customer relations team |
| **Rights and sensitivity** | Are we allowed to use it, and how? | personal data, internal use |

Two of these headings do half the work on their own: the **grain** (what is one row?) and the **source** (where does it come from?). In Volume I, you saw that forgetting the grain causes double counting; forgetting the source causes most of the numbers that fail to match.

> 💡 **Intuition.** The sheet answers a single question, asked by someone who has never seen the file: **"Can I trust it for what I want to do with it?"** If the sheet does not let them answer, it is incomplete.

### 4.1.2 Filling in the CRM's sheet

Part of the sheet can be **measured** (the number of rows and columns, the fingerprint of the contents); the rest has to be **asked** (of the person who made the export) or **observed** by looking at the data. Let us combine the two: the function `dataset_sheet` takes the information entered by hand and adds what the table itself reveals.

```python
T.dataset_sheet(crm, **{
    "name": "crm_customers (v1)", "source": "export from the shop's CRM", "extraction date": "2025-12-31",
    "scope": "customers entered since 2018, duplicates included", "one row =": "one entry of a record (not one customer)",
    "key": "crm_id (entry number)", "owner": "customer relations team",
    "known limits": "duplicates, mixed formats, test rows", "rights": "personal data, internal use"})
```
<!--output-->
```text
name                  : crm_customers (v1)
source                : export from the shop's CRM
extraction date       : 2025-12-31
scope                 : customers entered since 2018, duplicates included
one row =             : one entry of a record (not one customer)
key                   : crm_id (entry number)
owner                 : customer relations team
known limits          : duplicates, mixed formats, test rows
rights                : personal data, internal use
rows                  : 7,140
columns               : 11
content fingerprint   : 6b9a2cebb28b
```

The CRM has **7,140 rows** and **11 columns**. The **fingerprint** is a twelve-character code calculated from the entire contents: the same sheet, applied later to the same file, will give the same fingerprint; if someone changes a single cell, it will change (we come back to this in 4.3). It is a simple way to **prove** that we are talking about the same file.

Three remarks about this sheet.

- **The "known limits" heading is the most useful and the most neglected.** Write down what you already know, even roughly: "duplicates likely, not measured", "amounts sometimes empty", "dates in mixed formats". A limit that is reported is a trap the next reader avoids.
- **The grain is not the customer.** A row of the CRM is an **entry**, and a customer entered three times appears three times. Writing "one row = one entry of a record" keeps a colleague from taking `len(crm)` as the number of customers.
- **The sheet is stored with the file.** Put it in the same folder and give it the same name (`crm_customers_v1.md`), or at the top of the project folder: a data file without its sheet is an orphan.

> ⚠️ **Pitfall.** Do not **deduce** the sheet by looking at the file. The table can tell you the number of rows, but not why the customers from 2018 are there, nor who made the export. Ask the source, **in writing**, and keep the answer.

> 📒 **Practice.** Workbook, chapter 4: application 4.1, exercises 4.1 and 4.2.

### 4.1.3 Documenting a transformation: the decision log

The sheet describes the raw data. We still have to document **what we do with them**. Cleaning data is a series of **decisions**: we remove the test rows, we put the email addresses in lowercase, we merge the duplicates. Each one is open to debate, and each one has a measurable effect. The **decision log** records five pieces of information for each step.

1. **The rule**: what you do, in one precise sentence ("remove the rows whose address is `test@example.com`").
2. **The reason**: why ("they are not customers"). This is the part that nobody writes, and that everybody misses later.
3. **The row counts**: how many rows **before**, how many **after**.
4. **The number of rows affected**: removed, or modified without being removed.
5. **A fingerprint of the result**: to be able to check, later, that replaying the steps leads to the **same table**.

These row counts are not decoration: they obey a **conservation equation**.

> 📐 **The conservation equation.** For any series of steps that only removes or modifies rows, the number of rows read, minus the number of rows removed at each step, is the final number of rows: $N_{\text{read}}-\sum_k r_k=N_{\text{final}}$. If the calculation does not balance, a step has **lost** or **invented** rows without saying so. It is the simplest and most powerful check on a cleaning.

What makes the log valuable is that it turns a claim ("I cleaned the CRM") into a **verifiable sequence**: each line of the log can be replayed, challenged, and corrected separately.

### 4.1.4 A log written by the code

Keeping this log by hand is tedious and fragile: you forget a step, or copy a count wrongly. It is better for **the code to write it itself**, at each step, at the moment it acts. The principle takes a few lines: a small class `Log` whose method `step` receives the table before, the table after, the rule, and the reason, and records the rest automatically.

```python
j = T.Log("crm", crm)
is_test = crm["email"].fillna("").str.strip().str.lower().eq("test@example.com")
after = j.step(crm, crm[~is_test].copy(), "remove the test rows", "they are not customers")
print(j.table()[["step", "rule", "before", "after", "removed"]].to_string(index=False))
```
<!--output-->
```text
step                                  rule  before  after  removed
read read the raw file, everything as text    7140   7140        0
   1                  remove the test rows    7140   7000      140
```

In this example, a single step is recorded: 7,140 rows read, 140 test rows removed, 7,000 rows left. The function `clean_crm`, supplied with the chapter, chains **four** steps of this kind. Here is what it records.

```python
clean, log = T.clean_crm(crm)
t = log.table()
print(t[["step", "before", "after", "removed", "modified", "fingerprint"]].to_string(index=False))
print("read, removed, final:", log.conservation())
```
<!--output-->
```text
step  before  after  removed  modified  fingerprint
read    7140   7140        0         0 6b9a2cebb28b
   1    7140   7000      140         0 85a6f1f14d17
   2    7000   7000        0       357 b462ae06ecab
   3    7000   7000        0      5624 26447e37f77b
   4    7000   6323      677         0 4b3aa97529de
read, removed, final: (7140, 817, 6323)
```

The last line is the conservation equation: **7,140 rows read, 817 removed (140 + 677), 6,323 final rows**. It balances. The four steps are as follows.

| Step | Rule | Reason |
|------|--------------------------------|------------------------------|
| 1 | remove the test rows (address `test@example.com`) | they are not customers |
| 2 | email addresses: remove the spaces, convert to lowercase; set to empty those that do not have exactly one `@` or that contain two dots in a row | an address can only be compared once normalized; an invalid address is not information |
| 3 | phone numbers: keep only the digits | a common format, to be able to compare |
| 4 | duplicates: one row per normalized address, keeping the smallest `crm_id` | two entries of the same address are the same customer |


![CRM row count after each step: 7,140 rows read, 140 test rows removed, 357 addresses and 5,624 phone numbers normalized, then 677 duplicates removed. The orange bars are the steps that remove rows, the blue bars those that modify without removing.](figures/ch04-crm-log.png)

Two columns deserve a word. **"modified"** counts the rows in which the value of at least one cell changed: 357 addresses were corrected or set to empty (spaces, capitals, invalid address), and 5,624 phone numbers changed format. No row disappeared at these steps: the row count does not move, but the log shows the **extent** of the transformation. **"fingerprint"** is that of the table obtained at the end of the step; two people who apply the same rules to the same file will get the same fingerprints, step by step (provided they keep the rows in the same order and the columns in the same types). If they diverge at step 3, the disagreement is **located** immediately.

The log also lets us question a rule. Keeping only the digits does not bring every phone number to one format: the 1,420 numbers written with the international prefix `+99` keep those two digits in place of the leading 0. Before **comparing** phone numbers, that prefix would have to be dealt with too, and the log would gain a line.

> 💡 **Intuition.** The log is a **bank statement**: every debit is justified, and the closing balance is checked. We do not ask a bank for a balance on trust, and we should not ask anyone to believe an analyst's number without a statement either.

> 📒 **Practice.** Workbook, chapter 4: application 4.2, exercise 4.3.

### 4.1.5 The log against the truth: what it shows, what it does not say

The log records **what we did**. It does not say whether it was **right**. Since the CRM is simulated, we can open the truth file (`truth_crm.csv`) to find out what our four steps really achieved. This is a luxury you never have in real life; it lets us measure the difference between "I applied the rule" and "the rule was right".

```text
test rows removed at step 1          : 140 out of 140 (other rows removed: 0)
rows removed at step 4               : 677, of which 674 true duplicates and 3 wrong merges
final rows                           : 6323 for 5997 distinct customers (truth: 6,000)
true duplicates that remain          : 326
```

There are four lessons here.

1. **Step 1 is perfect**: the 140 test rows, and only those, were removed.
2. **Step 4 removes almost only true duplicates** (674 out of 677) but **wrongly merges three different customers** into others who had the same normalized address: people with the same first and last name, whose addresses coincide. The rule "one address equals one customer" is reasonable, **not infallible**: the log writes it down, the truth judges it.
3. **326 duplicates remain**, because the rule only sees addresses that are **identical**: duplicates whose address is missing or different slip through. The 6,323 final rows describe 5,997 distinct customers, when there are 6,000: **three customers have disappeared** and 326 rows are surplus. Finding the others requires fuzzy matching on names, the subject of section 2.5.
4. **The log hid nothing**: it is precisely because the rule, the reason, and the row counts are written down that we can measure its defects afterwards. A cleaning without a log leaves the same result, with no way to discuss it.

> ⚠️ **Pitfall.** A well-kept log does not make a cleaning correct; it makes it **open to challenge**, which is better than a cleaning nobody can examine. Never write "data cleaned" in the log without the row counts: that is not documentation, it is a claim.

### 4.1.6 README, comments, file names: the rest of the documentation

The sheet and the log are the core. Around them, three habits complete the system.

**A project README.** It is the first file opened by anyone who discovers the folder. It fits in twenty lines and answers: *what is this project for? how do I run it again? what is in each folder? whom do I contact?*

```markdown
# Summary of the fourth quarter of 2025: shop

**Question**: revenue, average order value, and return rate by channel, Q4 2025 against Q4 2024.
**Deliverables**: `output/summary_q4.csv`, `output/chart_q4.png`, `output/message_owner.md`.

## Running it again
1. Put the raw files in `input/` (see their sheets: `input/*.md`).
2. Run `python run.py` (a single command, everything from the raw files).
3. Compare `output/log.csv` with the previous version.

## Folders
`input/` raw files, never modified · `work/` intermediate files · `output/` deliverables · `docs/` dictionary, glossary

**Author**: analysis · **Last updated**: 2026-01-05 · **Data version**: v1
```

**Comments that say *why*.** A comment that repeats the code is noise; a comment that explains a **decision** is documentation. Compare.

```python
# useless: the code already says it
df = df[df["total"] < 1000]   # keep totals below 1000

# useful: it says WHY
df = df[df["total"] < 1000]   # above: probably in cents (the website changed units on September 15), set aside to be converted
```

**File names that carry the date and the version.** No `data_final.csv`, `data_final2.csv`, or `data_REALLY_final.csv`. A simple convention is enough: `name_YYYY-MM-DD_vN.ext`, with the **extraction date** (not the day you opened the file) and a version number that goes up each time the contents change. When a file covers a period rather than a day, the period takes the place of the date, with the year first again.

| Avoid | Prefer | Why |
|------------------------|------------------------------------|------------------------------|
| `customers_final.csv` | `crm_customers_2025-12-31_v1.csv` | you can read the extraction date, and the file can be found again |
| `customers_final2.csv`, `customers_REAL.csv` | `crm_customers_2025-12-31_v2.csv` | a version is a number, not an adjective |
| `Copy of sales (3).xlsx` | `sales_2025-Q4_v3.xlsx` | no copies without a proper name |
| `export 05-12.csv` | `register_export_2025-12-05_v1.csv` | dates in ISO format (year first): no doubt between May 12 and December 5, and alphabetical order is chronological order |

> 🧭 **In practice.** **Never** modify a raw file: copy it into `work/` and work on the copy. The raw file in `input/` stays as it was on the day it was delivered, together with its sheet and its fingerprint; it is what lets you **replay everything**.

### 4.1.7 Reproducibility: redoing everything from the raw files

The ultimate test of documentation is simple: **can someone else, or you in six months, redo the work from the raw files and get the same result?** In concrete terms: a single command that reads the raw files, applies the steps in order, and writes the log and the deliverables. No manual operation between two steps, no hidden state.

This can be **checked**: run the whole cleaning a second time, from the raw file read again, and compare the fingerprints.

```python
raw2 = T.load("crm_customers", dtype=str)            # read the file again: no state is kept
clean2, log2 = T.clean_crm(raw2)
print("same final fingerprint:", T.fingerprint_df(clean2) == T.fingerprint_df(clean))
print("same fingerprints at each step:", list(log2.table()["fingerprint"]) == list(log.table()["fingerprint"]))
```
<!--output-->
```text
same final fingerprint: True
same fingerprints at each step: True
```

The two runs produce exactly the same result, step by step. This is the practical definition of **reproducibility**: not "we should get roughly the same thing", but "the fingerprints are identical".

> ⚠️ **Pitfall.** An operation that depends on **chance** (a sample drawn without a seed), on the **clock** (today's date written into the result), or on the **order** in which a folder is read (files taken in the order the system lists them) breaks reproducibility. Set the seed, pass the date as a parameter, sort the files.

### 4.1.8 Good and bad documentation

Let us finish with two portraits. Documentation is good when it is **short, verifiable, and up to date**. It is bad when it is vague, impossible to check, or out of date.

| Bad documentation | Good documentation | What changes |
|----------------------|------------------------------------|----------------------|
| "Data cleaned." | "7,140 rows read, 140 test rows and 677 email duplicates removed, 6,323 final rows." | row counts that can be checked |
| "CRM export." | "CRM export of December 31, 2025, all customers entered since 2018, v1, fingerprint `6b9a2cebb28b`." | a date, a scope, a version |
| "Amounts are in dollars." | "`total`: dollars up to September 14, 2025, **cents** from September 15 on (change on the website)." | the unit and where it stops |
| "See the notebook." | "`python run.py` redoes everything from `input/`; expected result: fingerprint `4b3aa97529de`." | a command and an expected result |
| "Old dictionary, may still be valid." | "Dictionary v3, checked automatically against the file on January 5, 2026." | a dated check |

The last row announces the next section: a data dictionary that is never checked always ends up lying.

### 4.1.9 How much to document? In proportion to the stakes

Documenting everything to the same degree would be absurd: nobody fills in a ten-heading sheet for a calculation that will be thrown away within the hour. The rule is to keep the documentation **in proportion to the stakes** and to the **lifetime** of the work. Three levels cover almost every case.

| Level | Example | What you write |
|--------------------|--------------------------------|----------------------------------|
| **Throwaway exploration** | looking at a file to get an idea, a quick calculation | one line at the top of the notebook: the question, the source, the date |
| **Recurring report** | the quarterly summary, a monthly dashboard | the sheets of the input files, the log of the steps, a README, a command that redoes everything |
| **Number with consequences** | annual accounts, a loan application, a pricing or staffing decision | all of the above, plus the checked dictionary, the glossary, the fingerprints, the audit log, and a review by another person |

Work changes level without warning: Monday's throwaway exploration becomes Friday's number in the annual accounts. The right reflex is to ask yourself, **from the start**, "could this be useful again, to me or to someone else?" If the answer is yes, move up one level before producing the number, not after.

> 🧭 **In practice.** Document **as you work**, not at the end. A cleaning rule written down when you decide on it takes ten seconds; reconstructing it three weeks later takes an hour and comes out wrong.

> ✅ **Key takeaways.** One **sheet** per dataset (source, extraction date, scope, grain, key, contents, limits, version, owner, rights); one **log** per transformation (rule, reason, row counts before and after, rows affected, fingerprint) **written by the code**; the **conservation equation** (rows read − rows removed = final rows) as the basic check; the **raw files left intact**, a command that **redoes everything**, and identical fingerprints from one run to the next. On the CRM: 7,140 rows read, 817 removed, 6,323 left, including 326 duplicates that only fuzzy matching will find.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 and 4.2, exercises 4.1 to 4.5.


## 4.2 Building a data dictionary

The sheet describes a file; the **data dictionary** describes its **columns**. It is the document that says what `avg_satisfaction` means, what unit `annual_income` is in, which values are allowed in `acquisition_channel`, and what an empty cell stands for. This section shows how to build one without spending days on it (an automatic skeleton, completed by hand), how to **store** it, how to **check that it stays true**, and how to agree, beyond the columns, on the **words** the business uses.


### 4.2.1 What a dictionary is for, and what it contains

Imagine that you receive the file `customer_profiles.csv` with no explanation. You see a column `avg_satisfaction`: is it out of 5? out of 10? calculated from how many responses? A column `annual_income`: in dollars? the customer's or the household's? actual or estimated? A dictionary answers these questions **once and for all**, instead of leaving every reader to ask them in every analysis.

For each column, we document eleven attributes. The first ones describe the column, the next ones say which values can be found in it, and the last ones where it comes from.

| Attribute | Question | Example for `annual_income` |
|----------------|------------------------------|------------------------------|
| **Name** | What is it called in the file? | `annual_income` |
| **Label** | What does it represent, in one sentence? | estimated annual household income |
| **Type** | What type of value, technical and logical? | decimal (`float64`), an amount |
| **Unit** | In what unit? | \$ |
| **Allowed values** | What domain, what bounds? | positive; for a category, the list of its values |
| **Required** | Can it be empty? | not required: it can be empty |
| **Coding of missing values** | What does an empty cell mean? | "not estimated" |
| **Example** | What does a value look like? | 54,000 |
| **Calculation rule or source** | Where does it come from? | external estimation model |
| **Sensitivity** | Does it need protection? | personal |
| **Version** | Since when, with what changes? | v1 |

Two of them deserve a closer look. The **type** is twofold: there is the **technical** type (what the computer says: integer, decimal, text) and the **logical** type (what the column means: a date, an identifier, a category, an amount). A date read as text has the technical type `str` and the logical type "date": the dictionary must give **both**, because the gap between them announces a cleaning job to be done. The **coding of missing values** is the one most often forgotten: an empty cell can mean "not asked", "unknown", "refused", or "zero", and the analysis changes completely depending on the answer (chapter 1).

> 💡 **Intuition.** A dictionary is a **contract** between the person who produces the file and those who use it: "here is what you will find in each column". When the contract is broken (a column changes units without notice), it is the contract that lets you **see it**.

### 4.2.2 Starting from a skeleton produced by the code

Writing a dictionary by hand, column by column, is slow and a source of mistakes. Yet a good part of the information can be **read** directly from the table: the technical type, the share of missing values, the number of distinct values, the minimum, the maximum, an example. The function `skeleton` gathers them in one row per column.

```python
sk = T.skeleton(profiles)
print(sk.to_string(index=False))
```
<!--output-->
```text
             column    type  missing_pct  distinct     min       max  example
        customer_id   int64          0.0      6000       1      6000        1
                age   int64          0.0        68      18        85       33
acquisition_channel     str          0.0         3    Shop   Website     Shop
      annual_income float64         17.3       555  6900.0  104400.0  54000.0
        orders_2025   int64          0.0        24       0        25        0
         spend_2025 float64          5.0      2838     0.0   3382.33      0.0
   avg_satisfaction float64          9.4       312     1.0       5.0     4.61
       site_minutes float64          0.0       533     0.2      86.4      2.4
```

At a glance, this skeleton already points to what will need documenting: three columns have **missing values** (17.3% of incomes, 5.0% of spend values, 9.4% of satisfaction scores), `acquisition_channel` takes only **three values** (it is a category: we will list them), `avg_satisfaction` runs from 1.0 to 5.0 (a score out of 5), and `customer_id` has as many distinct values as there are rows (it is a key).

But this skeleton **cannot** tell you the essential things. It does not know that `annual_income` is an **estimated** income, and the **household's**; that `age` is the age **on December 31, 2025**; that `spend_2025` is **with tax** and **after discounts**; that `avg_satisfaction` is a mean of **survey responses** (and therefore empty for anyone who did not respond). Neither the unit, nor the calculation rule, nor the sensitivity can be deduced from the values. An automatic skeleton does the **easiest** part of the work; the rest requires someone who knows the business.

> ⚠️ **Pitfall.** Do not confuse the **observed minimum and maximum** with the **allowed values**. The skeleton says that `avg_satisfaction` runs from 1.0 to 5.0 *in this file*; it does not guarantee that the score is not allowed to be 0 or 6. The rule is a **decision** (a score from 1 to 5), to be written by hand.

### 4.2.3 Completing it by hand

We complete the skeleton with what only someone from the business knows: the label, the unit, the allowed values, whether the column is required, the coding of missing values, the calculation rule, the sensitivity. The simplest way is to enter this information in a structured text file, then **merge** it with the skeleton: the automatic part always stays up to date, the human part is entered once. Here, in YAML format, are the main attributes of one column.

```python
import yaml
dico = T.full_dictionary(profiles, "customer_profiles")
card = dico[dico["column"] == "annual_income"].iloc[0]
keys = ["column", "label", "unit", "type", "missing_pct", "missing_code", "rule_or_source", "sensitivity"]
entry = {k: (None if pd.isna(card[k]) else card[k]) for k in keys}
print(yaml.safe_dump({k: (v.item() if hasattr(v, "item") else v) for k, v in entry.items()}, allow_unicode=True, sort_keys=False))
```
<!--output-->
```text
column: annual_income
label: Estimated annual household income
unit: $
type: float64
missing_pct: 17.3
missing_code: empty = not estimated
rule_or_source: external estimation model (see limits)
sensitivity: personal
```

The dataset's full dictionary then fits in one readable table. Here are its main columns.

```python
print(dico[["column", "label", "unit", "missing_pct", "sensitivity"]].to_string(index=False))
```
<!--output-->
```text
             column                                          label              unit  missing_pct sensitivity
        customer_id                            Customer identifier                            0.0    indirect
                age                              Age on 2025-12-31             years          0.0    personal
acquisition_channel     Channel through which the customer arrived                            0.0            
      annual_income              Estimated annual household income                 $         17.3    personal
        orders_2025                Number of orders placed in 2025            orders          0.0            
         spend_2025 Total spend in 2025, with tax, after discounts                 $          5.0            
   avg_satisfaction                  Average reported satisfaction score from 1 to 5          9.4            
       site_minutes                      Time spent on the website           minutes          0.0    personal
```

The **"sensitivity"** column deserves a word: it does not serve the analysis, it serves **protection**. It uses three labels: **personal** for columns that describe or name a person (name, address, age, city), **indirect** for those that lead back to a person through another table (the customer identifier), and **confidential** for those the business does not want to disclose (the purchase cost). Fill it in now, because chapter 5 will need it.

> 🧭 **In practice.** Have the dictionary filled in by **two people**: the one who knows the data (the analyst) for the types and the missing values, and the one who knows the business (the owner, a manager) for the labels, the units, and the rules. A column that nobody can describe is a column you should not use.

> 📒 **Practice.** Workbook, chapter 4: application 4.3, exercises 4.6 and 4.7.

### 4.2.4 Where to store the dictionary: a few formats

A dictionary is useful only if it is **easy to find, readable, and usable by a program**. Here are five common formats; none is the best everywhere.

| Format | Strengths | Weaknesses | When to use it |
|------------------|--------------------------|--------------------------|--------------------------|
| **Spreadsheet** (`.xlsx`) | everyone can open it, easy entry for non-technical people | harder for a program to read, goes out of date silently | dictionary written by business teams |
| **CSV** | simple, easy to version, readable by a program | no formatting, no nested structure | dictionary of a single dataset, feeding an automatic check |
| **YAML** (or JSON) | structured, nested, readable by a human and a program | requires some care with the syntax | dictionary that drives a process |
| **Markdown** | reads as is, stored with the code (README) | not designed to be read by a program | published documentation |
| **Database comments** | the dictionary lives **in** the database, next to the column | specific to each database engine, often ignored | company databases |

Whatever the format, the dictionary is stored **next to the file** it describes, with the same name, the same version, and the same date. It can also be **published** in a form that is pleasant to read: here is the dictionary of `customer_profiles` rendered as a web page.


![The dictionary of customer_profiles published as a web page: one row per column, with label, unit, type, share of missing values, and sensitivity. Real screenshot of a page produced locally and rendered with a headless browser.](figures/ch04-dictionary-screenshot.png)

> 🧭 **In practice.** For an analyst working alone, **one CSV per dataset** (one row per column), stored next to the file, is the best trade-off between simplicity and usefulness. It opens in a spreadsheet, it is versioned with the code, and it can be **checked by a program**, which is what we do next.

### 4.2.5 A dictionary that lies: checking it automatically

The worst dictionary is the one that **is wrong without anyone knowing**: a column has changed units, a column has been added, a forbidden value has appeared. It is then more dangerous than no dictionary at all, because it inspires trust. A dictionary is **checked** like everything else: with an automatic test, run again each time a file arrives.

The function `check_dictionary` compares a table with its dictionary and lists the differences: column missing from the dictionary or from the file, different type, value outside the domain, empty cell in a required column. On the file as we described it, everything is in order; then we **degrade** it on purpose in four ways to see what the test catches.

```python
print("customer_profiles:", T.check_dictionary(profiles, dico) or "no anomaly")
profiles2 = profiles.assign(segment="A").drop(columns="site_minutes")
profiles2["age"] = profiles2["age"].astype(float)
profiles2.loc[0, "acquisition_channel"] = "Store"
for a in T.check_dictionary(profiles2, dico):
    print("-", a)
```
<!--output-->
```text
customer_profiles: no anomaly
- column missing from the dictionary: segment
- type of age: expected int64, found float64
- acquisition_channel: 1 value(s) outside the domain (Shop|Website|Social)
- dictionary column missing from the file: site_minutes
```

All four kinds of damage were detected: a column that appeared, a column that disappeared, a type that drifted, and an unknown value. None of these anomalies necessarily makes a calculation crash, and all of them can distort a result without anyone noticing. The same test, applied to the raw CRM, this time compares its dictionary with **real defects**.

```python
crm_dico = T.full_dictionary(crm, "crm_customers")
for a in T.check_dictionary(crm, crm_dico):
    print("-", a)
```
<!--output-->
```text
- city: 2808 value(s) outside the domain (20 allowed values)
- marketing_consent: 2428 value(s) outside the domain (yes|no)
- marketing_consent: 2161 empty value(s) although the column is required
```

Here the dictionary is **right** (it says what we expect of a city, of a consent), and it is **the file** that does not comply: 2,808 cities written in some way other than "City A" to "City T" (case, typo, trailing period, Arabic), 2,428 consents written in some way other than "yes" or "no" (`Y`, `1`, `TRUE`, `YES`...), and 2,161 empty consents. The test is not a complaint about the data, it is the **specification for the cleaning**: exactly the kind of work you learned to do in chapter 1.

We plug this test into the processing chain so that it stops the chain when the file no longer honors its contract.

```python
anomalies = T.check_dictionary(df, dico)
assert not anomalies, "\n".join(anomalies)     # the build stops: the file no longer matches its dictionary
```

> ⚠️ **Pitfall.** A test that fails **without blocking anything** is a witness nobody hears. Decide in advance what a failure does: stop the chain, send a message, or put the file in quarantine. A check that triggers nothing is a decoration.

> 📒 **Practice.** Workbook, chapter 4: application 4.4, exercise 4.8.

### 4.2.6 Dictionary and business glossary: a single definition

The dictionary says what a **column** contains. But many disagreements are not about a column: they are about a **word**. What is an "active customer"? A "canceled order"? An "average order value"? Everyone has their own definition, and the numbers diverge without anyone having made a mistake, as we saw with the four numbers in the introduction.

Take "active customer". Here are three reasonable definitions, on the same orders, as of December 31, 2025.

```python
ref = pd.Timestamp("2025-12-31")
orders["day"] = pd.to_datetime(orders["order_date"])
def active(days, minimum=1):
    r = orders[orders["day"] > ref - pd.Timedelta(days=days)]
    return int((r.groupby("customer_id").size() >= minimum).sum())
print("at least 1 order in 12 months :", active(365))
print("at least 1 order in 6 months  :", active(183))
print("at least 2 orders in 12 months:", active(365, 2))
print("signed-up customers           :", len(T.load("customers")))
```
<!--output-->
```text
at least 1 order in 12 months : 3875
at least 1 order in 6 months  : 3148
at least 2 orders in 12 months: 2654
signed-up customers           : 6000
```

Depending on the definition, the shop has **2,654, 3,148, or 3,875 active customers**, not to mention the 6,000 who signed up. The gap between the smallest count and the largest is **more than 1,200 customers**, or nearly a third of the largest. A campaign budgeted "per active customer" would cost almost half as much again (3,875 customers against 2,654) depending on who wrote the definition. Hence the **business glossary**: a short document that gives **one definition per word**, with its exact calculation.

| Term | Definition adopted | Calculation | Counterexample |
|--------------|--------------------------|------------------------------|------------------------|
| **Active customer** | customer who placed at least one paid order in the last 12 months | distinct `customer_id` in the orders from January 1 to December 31 | a customer who signed up but never ordered is not active |
| **Canceled order** | order whose status is `cancelled` once the case is normalized; **excluded** from revenue and from the number of orders | `lower(status) = 'cancelled'` | a returned order is not canceled: it was delivered |
| **Average order value** | revenue **with tax, after discounts**, divided by the number of **distinct** orders, calculated on the total | `SUM(amount) / COUNT(DISTINCT order_id)` | the mean of the channels' average order values is not the average order value |
| **Quarter** | calendar quarter: Q4 = October 1 to December 31 inclusive | `date >= '2025-10-01' AND date < '2026-01-01'` (also right when the column contains the time) | an extraction stopped on December 15 is not a quarter |

We see the same thing with the **canceled order**: in the website's raw export, the "paid" status is written in **three ways**.

```python
so = T.load("site_orders")
print(so["status"].value_counts().to_dict())
```
<!--output-->
```text
{'paid': 3629, 'PAID': 1537, 'Paid': 907, 'cancelled': 186}
```

Three spellings of the same word (`paid`, `PAID`, `Paid`) and 186 `cancelled` rows. A rule that counted "the rows whose status is `paid`" would see only 3,629 of the 6,073 paid rows, or **60%**: about **40%** of the paid rows would vanish from revenue. It is the dictionary that must say that the status has two values **after normalization**, and the glossary that says canceled orders are excluded.

> 💡 **Intuition.** The dictionary says **what is in the file**; the glossary says **what the words of the business mean**. Without the second, two analysts who read the first perfectly can still announce two different numbers.

Three rules make a glossary useful.

1. **One word, one definition, one owner.** The person who can settle a disagreement is named.
2. **The calculation written next to the sentence.** "Active customer" is not enough; `COUNT(DISTINCT customer_id)` over a precise period is.
3. **Words change, their history does not.** If you redefine "active customer" (from 12 to 6 months), **keep** the old definition in an earlier version and recalculate the old numbers, otherwise the curve jumps.

### 4.2.7 Three dictionaries for the shop

Let us bring together what we have just built for three datasets: the reference table `customers`, the reference table `products`, and the raw CRM. For each one, the table counts the columns, those that are sensitive, those that are required, those whose values are **listed** (a domain), and those with missing values.

```text
      dataset  columns  sensitive (personal or indirect)  confidential  required  listed domain  with missing
    customers        8                                 5             0         8              4             0
     products        7                                 0             1         7              1             0
crm_customers       11                                 9             0         7              3             3
```

The CRM is by far the most **sensitive** dataset: 9 columns out of 11 are personal data or lead back to them. The reference table `products` has no personal data, but its `purchase_cost` is **confidential** for the business: the dictionary must say so, to prevent it from being published by accident. And it is the CRM again that has **three columns with missing values**, which the team will have to decide to treat or to accept. This table is the beginning of an **inventory** of the business's data: it shows where the risks and the work ahead are.

### 4.2.8 Keeping the dictionary alive: versions and changes

A dictionary is never "finished": columns evolve, units change, new values appear. What matters is to **track** these changes instead of suffering them. Two habits are enough.

**A change log** at the top of the dictionary: for each modification, the date, the change, the reason, and the name of the person. For example: "2025-09-15: `total` goes from dollars to cents (change of the website's platform); previous unit: dollars". This is what allows someone, six months later, to understand why a series **jumps** on a precise date.

**A version number that says how serious the change is.** There are two kinds of modification.

| Type of change | Example | Effect on existing analyses | Version |
|------------------|--------------------------------|--------------------------------|------------|
| **Compatible** | add a column, clarify a label, add a value to a category | none in principle: yesterday's analyses still run (recheck those that list the category's values) | 1.1 → 1.2 |
| **Incompatible** | change a column's unit, rename or delete a column, redefine a word of the glossary | yesterday's analyses may give a **wrong** result without any visible error | 1.2 → **2.0** |

An **incompatible** change is **announced** before it happens: who reads this column? (the column lineage of section 4.3 answers), who has to adapt their calculation? From what date? The automatic test of section 4.2.5 catches some incompatible changes **after** the fact: a renamed or deleted column always, a change of units only if the dictionary sets bounds (`min_allowed` and `max_allowed`, which `check_dictionary` can read), a new definition never. The change log and the lineage let you **anticipate** them.

> 💡 **Intuition.** A dictionary is like an appliance's manual: most useful when the appliance changes. Its value is measured by how easily you can find **what changed and when**.

> ✅ **Key takeaways.** A dictionary describes each column (**label, technical and logical type, unit, allowed values, required or not, coding of missing values, rule or source, sensitivity**); you produce an **automatic skeleton** (types, missing values, distinct values, bounds, example) and **complete it by hand**; you store it next to the file, as CSV or YAML; you **check it with a test** that stops the chain; and you add a **glossary** that gives **a single definition** of each word the business uses: on the same orders, "active customers" number 2,654, 3,148, or 3,875.

> 📒 **Practice.** Workbook, chapter 4: applications 4.3 to 4.5, exercises 4.6 to 4.9.


## 4.3 ➕ Going further: data lineage and audit trails

> 🧭 **Supplementary section.** It extends the documentation of a dataset and of a cleaning with the question every reader of a report asks: **where does this number come from?** It shows how to draw the chain of dependencies (the **lineage**), prove that a file has not changed (**fingerprints**), keep an **audit log**, and **replay** a result from the raw files. Nothing here is needed for the rest of the volume.

### 4.3.1 Where does this number come from?

**Data lineage** is the map of dependencies: which source feeds which table, which query produces which result, which chart rests on which table. We ask it two questions, one in each direction.

- **Upstream**: *where does this number come from?* We go back from the result to its sources. This is the question of the auditor, of the colleague in accounting, of the owner who has doubts.
- **Downstream**: *if this file changes, what is affected?* We go down from the source to its deliverables. This is the question of the analyst who is about to modify a table and wants to know what might break: **impact analysis**.

Without lineage, these two questions are settled by hand, by searching through folders and asking colleagues: slow, incomplete, and above all impossible to **verify**. With lineage, even a simple one, they are settled in one line.

### 4.3.2 A hand-written lineage, at file level

You do not need software to begin. A lineage is a **dictionary**: for each item, the list of the items it depends on. Here is the one for the fourth-quarter summary (the one from the Volume I project): four source tables, three processing steps, a summary table, a chart, and the message to the owner.

```python
L = T.Lineage()
for name in ["orders", "order_lines", "products", "returns"]:
    L.add(name, "source")
L.add("revenue_by_channel.sql", "query", ["orders", "order_lines"])
L.add("margin.py", "script", ["order_lines", "products"])
L.add("return_rate.sql", "query", ["order_lines", "returns", "orders"])
L.add("summary_q4.csv", "table", ["revenue_by_channel.sql", "margin.py", "return_rate.sql"])
L.add("chart_q4.png", "output", ["summary_q4.csv"])
L.add("message_owner.md", "output", ["summary_q4.csv", "chart_q4.png"])
print("upstream of the message:", L.upstream("message_owner.md"))
print("sources of the message:", L.sources("message_owner.md"))
print("if `products` changes:", L.downstream("products"))
```
<!--output-->
```text
upstream of the message: ['chart_q4.png', 'margin.py', 'order_lines', 'orders', 'products', 'return_rate.sql', 'returns', 'revenue_by_channel.sql', 'summary_q4.csv']
sources of the message: ['order_lines', 'orders', 'products', 'returns']
if `products` changes: ['chart_q4.png', 'margin.py', 'message_owner.md', 'summary_q4.csv']
```

The first answer says that the message depends, directly or not, on **nine items**; the second, that everything rests on **four sources**; the third, that modifying the `products` table affects **four items**, including the message itself. This last answer is the **impact analysis**: before correcting a price in `products`, we already know what to run again and whom to warn. The graph below shows the same thing; the items that do not depend on `products` are faded.


![Lineage of the fourth-quarter summary: from left to right, the sources (gray), the SQL (blue) and Python (violet) processing steps, the summary table (green), the chart and the message (orange). The items that depend on the products table are in full color, the others are faded.](figures/ch04-table-lineage.png)

> 💡 **Intuition.** Lineage is a **plumbing plan**: you open it only when a leak appears or when you want to change a pipe. The moment you need it is precisely the moment you have no time to reconstruct it: it has to be drawn beforehand.

### 4.3.3 Column lineage

File lineage answers "which file?". To know **which column** and **which calculation**, we have to go down one level: **column lineage**. It answers questions such as: "what exactly has to change for the summary's average order value to change?".

```python
C = T.Lineage()
for c in ["quantity", "unit_price", "discount_pct", "channel", "order_date", "order_id"]:
    C.add(c, "source")
C.add("amount", "table", ["quantity", "unit_price", "discount_pct"])
C.add("revenue_q4_channel", "table", ["amount", "channel", "order_date"])
C.add("order_count_q4", "table", ["order_id", "channel", "order_date"])
C.add("average_order", "output", ["revenue_q4_channel", "order_count_q4"])
print("source columns of the average order value:", C.sources("average_order"))
print("what depends on `discount_pct`:", C.downstream("discount_pct"))
```
<!--output-->
```text
source columns of the average order value: ['channel', 'discount_pct', 'order_date', 'order_id', 'quantity', 'unit_price']
what depends on `discount_pct`: ['amount', 'average_order', 'revenue_q4_channel']
```

The average order value depends on **six source columns**. If the platform changes the unit of `unit_price` (cents instead of dollars), the graph shows at a glance that `amount`, `revenue_q4_channel`, and `average_order` are affected, whereas `order_count_q4` is not. This is just like the change of units of the total in the website's export, in September (see the volume's data): a column lineage would have pointed to the calculations to check.


![Column lineage of the average order value: six source columns (gray), three calculated columns (green), the final indicator (orange). In full color: what depends on the discount.](figures/ch04-column-lineage.png)

> 🧭 **In practice.** The column lineage of a large warehouse is not drawn by hand: it is **deduced** from the queries (by reading the `SELECT` statements) or declared in the transformation tools. At the scale of one analysis, a twenty-line Python dictionary, kept up to date in the project folder, is quite enough, and better than a tool that nobody maintains.

> 📒 **Practice.** Workbook, chapter 4: application 4.6, exercise 4.10.

### 4.3.4 Proving that an input has not changed: fingerprints

Lineage says **which file** feeds a number. It does not say whether that file is **the same** as last year's. Someone may have replaced it, corrected it, or exported it again. To **prove** it, we calculate a **fingerprint**: a string of characters, of fixed length, calculated from **the entire contents** of the file by a hash function (here SHA-256). Its essential property: the same contents **always** give the same fingerprint; contents that differ, even by a single character, in practice give a **completely different** one.

```python
for name in ["orders.csv", "order_lines.csv", "customers.csv"]:
    print(f"{name:22s} {T.fingerprint_file(os.path.join(T.data_dir(), name))[:16]}")
copy = os.path.join(TMP4, "orders_copy.csv")
with open(os.path.join(T.data_dir(), "orders.csv"), encoding="utf-8") as f:
    contents = f.read().replace("Website", "Websitf", 1)             # a single character modified, only once
open(copy, "w", encoding="utf-8").write(contents)
print(f"{'modified copy':22s} {T.fingerprint_file(copy)[:16]}")
```
<!--output-->
```text
orders.csv             3a0246aaa4696061
order_lines.csv        b3c8a4c60bd63f0d
customers.csv          93b787df1305fae7
modified copy          4ccf1b920eda11fb
```

A file of 36,395 orders in which **a single character** has changed has an entirely different fingerprint. We keep this fingerprint with the file's sheet: the day we replay the analysis, we recalculate the fingerprint, and we know **without opening anything** whether we are starting from the same file.

> ⚠️ **Pitfall.** A fingerprint proves that the file is **identical**, not that it is **right**. A wrong file copied as is keeps the same fingerprint. The fingerprint answers "is this really the file I documented?", never "is this file correct?". The second question belongs to the dictionary and to the quality checks (chapter 3).

### 4.3.5 The audit log: who, when, what

Lineage says where a number comes from; the audit log says **what happened**: who received which file, who transformed it, who approved it, on what date. It is a text file to which we **append** a line at each event, and in which we **never** modify one. This rule (append, never rewrite) is what gives it its value: a log that can be touched up no longer proves anything.

```python
audit = os.path.join(TMP4, "audit.jsonl")
T.record(audit, "2026-01-05 09:12", "analyst", "receipt", "crm_customers_v1.csv", T.fingerprint_df(crm))
T.record(audit, "2026-01-05 09:40", "analyst", "cleaning", "crm_clean_v1.csv", T.fingerprint_df(clean))
T.record(audit, "2026-01-06 14:05", "owner", "approval", "crm_clean_v1.csv", T.fingerprint_df(clean))
print(T.read_audit(audit).to_string(index=False))
```
<!--output-->
```text
            when     who   action                 item  fingerprint
2026-01-05 09:12 analyst  receipt crm_customers_v1.csv 6b9a2cebb28b
2026-01-05 09:40 analyst cleaning     crm_clean_v1.csv 4b3aa97529de
2026-01-06 14:05   owner approval     crm_clean_v1.csv 4b3aa97529de
```

The story reads at a glance: the analyst received the raw CRM (fingerprint `6b9a...`), transformed it into a clean file (fingerprint `4b3a...`), and the owner **approved exactly that file**, since its fingerprint is the same. If someone modifies the clean file the next day, its fingerprint will change and the approval will no longer apply to the file in circulation. That simple sentence is what an audit asks for.

Four rules make an audit log useful: **append only**; record **who, when, what, on which item, with which fingerprint**; note **approvals** as well as modifications; never put personal data in it (it holds **file names** and fingerprints, not their contents).

> 📒 **Practice.** Workbook, chapter 4: application 4.7, exercise 4.11.

### 4.3.6 Versioning data, without heavy tools

Version control tools (Git) suit code, not large data files. At the scale of one analysis, three light practices are enough.

1. **One folder per delivery**, dated: `input/2025-12-31/`, `input/2026-03-31/`. A file is never replaced: a folder is added.
2. **A manifest**: a small file that lists, for each delivery folder, the files and their fingerprints. It is versioned with the code.
3. **A check on opening**: the program compares the fingerprints of the files it is about to read with those in the manifest, and stops if there is a difference.

```python
manifest = {name: T.fingerprint_file(os.path.join(T.data_dir(), name))[:12] for name in ["orders.csv", "order_lines.csv"]}
path = os.path.join(TMP4, "MANIFEST_2025-12-31.json")
json.dump(manifest, open(path, "w"), indent=1)
print(open(path).read())
```
<!--output-->
```text
{
 "orders.csv": "3a0246aaa469",
 "order_lines.csv": "b3c8a4c60bd6"
}
```

This small manifest is the **identity card of a delivery**. It weighs a few bytes, opens in any editor, and is enough to answer the question "are we starting from the same files?". For very large volumes or many files, specialized data versioning tools exist; they use the same idea (one fingerprint per file, one description file versioned with the code).

### 4.3.7 Existing tools (not run)

Everything we have just done by hand, tools do at the scale of a company. We do not install them here: this is what they bring, **without claiming to have run them**.

- **Data catalogs** gather, for all of a company's datasets, their sheet, their dictionary, their owner, and their sensitivity, with a search function. They replace "the shared spreadsheet that nobody can find".
- **SQL-based transformation tools** (dbt is the best known) declare the dependencies between tables in the queries themselves, **deduce** the lineage graph from them, and **publish** a documentation site. They also let you write the tests (allowed values, no empty cells, uniqueness) next to the description of the column.
- **Open lineage standards** (OpenLineage, for example) describe how a processing tool reports "I read this, I produced that", so that the graphs of several tools fit together.

As an example of what you write in them, here is the dictionary of one column with its tests, in dbt's syntax (not run here; this is the form for version 1.10.5 and later: older projects write `tests:` and have no `arguments` level, so **check the documentation of your version**).

```yaml
version: 2
models:
  - name: summary_q4
    description: Fourth-quarter summary by channel (revenue with tax, after discounts)
    columns:
      - name: channel
        description: Sales channel
        data_tests:
          - not_null
          - accepted_values:
              arguments:
                values: [Shop, Website, Social]
```

> 🧭 **In practice.** A lineage tool is only worth something if it is **kept up to date** by the people who produce the data. Before adopting one, start with a Python dictionary and a manifest: if you manage to keep them up to date for six months, you will know what you expect from a tool.

### 4.3.8 Mini-project: replaying a number from the raw files

Let us put everything together. The question in the introduction was: *how do we rebuild the website's \$211,434 for the fourth quarter?* If the documentation is good, the answer fits in a dictionary that says **which sources** (with their fingerprints), **which filters**, and **which measure**, and in a function `replay` that carries out this description.

```python
doc = {
    "question": "Revenue with tax, Website channel, fourth quarter of 2025",
    "sources": {"orders": {"file": "orders.csv", "fingerprint": manifest["orders.csv"]},
                "order_lines": {"file": "order_lines.csv", "fingerprint": manifest["order_lines.csv"]}},
    "filters": [("channel", "==", "Website"), ("order_date", ">=", "2025-10-01"), ("order_date", "<=", "2025-12-31")],
    "measure": "amount"}
res = T.replay(doc)
print(res)
```
<!--output-->
```text
{'fingerprints_ok': True, 'value': 211433.79, 'rows': 4911}
```

The documentation gives back **\$211,433.79**, calculated on the 4,911 order lines of the website channel from October 1 to December 31, and confirms that the files read are those of the documented delivery (`fingerprints_ok`). A colleague who reads this dictionary knows **what** to calculate, **on what**, and **how to check** that they are starting from the same files. The four numbers of the introduction (211,434, 176,195, 214,993, and 166,108) can now be told apart by one line of the dictionary: the measure (with or before tax, before or after discounts) or the date filter.

It remains to see what the function does when the documentation and reality **diverge**: we modify the expected fingerprint of the orders file, as if someone had replaced the file.

```python
doc["sources"]["orders"]["fingerprint"] = "000000000000"
print(T.replay(doc)["fingerprints_ok"])
```
<!--output-->
```text
False
```

The calculation still runs, but the flag changes to `False`: we **know** that we are no longer on the documented delivery. This is exactly what we expect of living documentation: it does not guarantee that everything is right, it guarantees that **we will know** when something has changed.

> ✅ **Key takeaways.** **Lineage** gives the map of dependencies, in both directions (**upstream**: where does this number come from; **downstream**: what is affected if this changes), at the level of files and of columns. **Fingerprints** prove that a file has not changed (not that it is right). The **audit log** records who, when, what, and with which fingerprint, by **appending** only. A **manifest** versions a delivery. With these four light tools, a number can be **replayed** from the raw files: the website's fourth-quarter revenue, \$211,433.79, is found again from about ten lines of documentation.

> 📒 **Practice.** Workbook, chapter 4: applications 4.6 to 4.8, exercises 4.10 to 4.12.


## Chapter 4 summary

You can now:

- **explain why we document** (redo, understand, audit, hand over) and **recognize what is missing** when a number cannot be found again: the source, the extraction date, the scope, the tax, the discounts, the definition of the words;
- **fill in a dataset sheet** (source, extraction date, scope, grain, key, contents, known limits, version, owner, rights) and know why the **grain** and the **source** are its two decisive headings;
- **keep the log of a cleaning**: a rule, a reason, row counts before and after, the rows removed and modified, a fingerprint of the result, and **have the code write it**; check the **conservation equation** (rows read − rows removed = final rows);
- **judge a cleaning** by something other than its own log: a log makes it **open to challenge**, a truth (when there is one) **measures** it;
- **organize the documentation**: README, comments that say *why*, dated and versioned file names, raw files never modified, a command that redoes everything, and a reproducibility test based on fingerprints;
- **build a data dictionary**: an automatic skeleton (types, missing values, distinct values, bounds, example) completed by hand (label, unit, allowed values, required, coding of missing values, rule or source, sensitivity), stored next to the file as CSV or YAML;
- **check that a dictionary stays true** with an automatic test that stops the chain, and agree on **a single definition** of the business's words thanks to a glossary;
- (optionally) **draw a lineage** at the level of files and of columns, go upstream and measure the impact downstream, **prove that a file has not changed** with its fingerprint, keep an **audit log**, **version** a delivery with a manifest, and **replay a number from the raw files**.

The chapter put numbers on ideas that often stay abstract. All of them come from calculations really run on the shop's data:

| Question | Measured result |
|------------------------|----------------------------------------|
| One "Q4 revenue for the website", four honest calculations | \$211,434 (with tax), \$176,195 (before tax), \$214,993 (before discounts), \$166,108 (extraction stopped on December 15) |
| Log of the CRM cleaning | 7,140 rows read, 140 test rows and 677 email duplicates removed, **6,323** final rows (conservation equation checked) |
| What this cleaning really achieved (truth) | all 140 test rows were removed; of the 677 duplicates removed, 674 are true and **3** are wrong merges; **326** true duplicates remain; 5,997 distinct customers out of 6,000 |
| Reproducibility | two runs from the raw file: same fingerprints at each step |
| The dictionary of `customer_profiles` against a degraded file | 4 anomalies detected out of 4 (added column, missing column, drifted type, value outside the domain) |
| The CRM's dictionary against the raw CRM | 2,808 cities outside the domain, 2,428 consents outside the domain, 2,161 empty consents although they are required |
| How many "active customers"? | **2,654**, **3,148**, or **3,875** depending on the definition (out of 6,000 signed up) |
| Status of the website's orders, before normalization | `paid`: 3,629; `PAID`: 1,537; `Paid`: 907; `cancelled`: 186: filtering on `paid` would lose 40% of the paid rows |
| Lineage of the Q4 summary | 9 items upstream of the message, 4 sources; modifying `products` affects 4 items |
| Replaying the website's number from the raw files | \$211,433.79 on 4,911 rows, with a check of the fingerprints |

The chapter's common thread fits in one sentence: **a number is a conclusion, its documentation is the proof**. Most disagreements in analysis ("she can't find my number") come from what was not written down: a tax, a filter, a definition, a date. We do not document out of scruple; we document so that the number **outlives** the person who produced it.

> ⚠️ **An honest reminder.** None of the lineage or catalog tools mentioned in 4.3.7 was run here: they are described, not demonstrated. The CRM, the orders, and the profiles are **simulated**; the "truth" that served to judge the CRM cleaning does not exist in a real case, where you have only the log.

Chapter 5 closes the volume with a question that touches all the documentation we have just built: a column marked as **sensitive** in a dictionary changes what you are allowed to **keep, share, and publish**. That is the subject of **data privacy and anonymization**.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 to 4.8 (dataset sheet, cleaning log, dictionaries, dictionary test, glossary, lineage, fingerprints, replaying a number) and exercises 4.1 to 4.12.



---

# Chapter 5: ➕ Data Privacy and Anonymization

> "Data are not harmless because they sit in a table: they still speak about someone."

> 🧭 **Supplementary chapter.** It is entirely optional: the rest of the volume does not depend on it. Yet it is the one you most regret not having read on the day a file leaves by email. It assumes chapter 1 (cleaning), section 2.5 (record linkage), and a little pandas (Volume I, chapter 4).

The shop's owner writes to you one Monday morning. A service provider has offered to analyze the customer base: "They want a file with our customers, their age, their city, what they bought, whether they are happy. Can I send them the CRM as it is? Or if I take the names out, is that fine?" The owner adds, a little worried: "A customer has also asked me to delete all their data. How long does that take, exactly?"

There is nothing statistical about these two questions, and yet they are an analyst's questions. You are the person who **handles** the files: you know which columns exist, how many rows describe the same person, what comes out when two tables are matched. Lawyers write the rules; it is up to you to know **what a file really contains** and what can be drawn from it. This chapter gives you what you need to answer the owner with numbers rather than impressions.

Two ideas run through it. The first is that **removing the names is almost never enough**: a person can be recognized by a combination of characteristics (a city, a birth year, a channel, a loyalty card) without any name, and even more easily by their buying habits. The second is that there is no magic process: every protection has a **price** in lost information, and you choose a balance, which you document.

> ⚠️ **What this chapter is not.** It is not legal advice. The rules that protect personal data depend on the country, the industry, and the date; we will talk about principles **common to most frameworks** and we will mention, only as an example, the kind of rules found in regional or international texts. For a real decision, consult the person in charge of data protection in your organization, or a lawyer.

## The path through this chapter

| Section | Question | Central idea |
|---------|------------------------------|----------------------------------------|
| 5.1 | What is personal data, and what must we do with it? | A direct identifier is only the visible part: quasi-identifiers identify people too; simple principles guide the analyst |
| 5.2 | How do we replace an identifier without losing it or giving it away? | Pseudonymizing is not anonymizing; a hash without a key can be undone with a dictionary |
| 5.3 | How do we measure the risk of recognizing a person? | Uniqueness, k-anonymity, linkage, l-diversity; differential privacy in one page |
| 5.4 | What do we do in practice, Monday to Friday? | Minimize, separate, aggregate, never publish small groups, check before sending |

## The data for this chapter

> 📦 **Simulated data.** All the files are **simulated** (fixed seeds, generators `build/shop_data_a1.py` and `build/messy_data_a2.py`): the shop is fictional, so are its customers, and their **names are invented** from syllables, with no particular origin. We therefore know the **truth** (who is who), and we use it to measure what an attacker could find: in practice, you do not know it, and that is precisely the problem.

- `crm_customers.csv`: the shop's CRM, **7,140 rows** for 6,000 customers (duplicates, 140 test rows), with first name, last name, email, phone, city, postal code, birth date, and consent (sections 5.1 and 5.2).
- `truth_crm.csv` and `truth_identities.csv`: the truth (which customer each row belongs to, what the real identity is), used to **judge** the attacks and the cleaning, never as an input to the processing.
- `customers.csv` and `customer_profiles_truth.csv`: the 6,000 customers with their city, birth year, acquisition channel, loyalty card, estimated income, spending, and satisfaction: this is the table we would like to hand to the service provider (sections 5.3 and 5.4).
- `orders.csv` and `order_lines.csv`: the orders from 2023 to 2025, to show that an **amount and a date** are enough to recognize an order (section 5.3).


## 5.1 Personal data and principles

Before you can protect a file, you have to know **what needs protecting in it**. This section sets out the vocabulary (identifiers, quasi-identifiers, sensitive data) and the principles shared by most data protection frameworks, then applies them to the shop's CRM: which columns are at risk, how to read a consent field written in seven ways, and why deleting a person means knowing **how many rows** describe them.

### 5.1.1 What personal data is

**Personal data** is information that relates to an **identified or identifiable** person. The decisive word is the second one: data do not need to carry a name to be personal; it is enough that someone could, **by reasonable means**, find out who they are about. A customer number, an email address, a phone number, a loyalty card number, an IP address, a sufficiently detailed purchase history: all of these are personal data. Revenue by channel is not: it is not about any one person.

There are two practical consequences. First, whether data are personal depends **on the context and on what they can be matched with**. A birth year alone points to no one; combined with a city, a purchase channel, and a loyalty card, it can point to a single person among 6,000 (we will measure this in 5.3). Second, the question is not "does this file contain a name?" but "**could someone find the person?**", and it comes up at every transformation, not only when the file is sent.

> 💡 **Intuition.** Think of a file as a masked crowd. Removing the names means removing the badges; but if everyone wears a coat of an unusual color, a scarf, and a cane, people in the crowd can still be recognized. The more "particular" a participant is (rare in the table), the easier they are to find.

### 5.1.2 Direct identifiers, quasi-identifiers, sensitive data

The columns of a file are usually sorted into three families, which do not call for the same vigilance.

- **Direct identifiers** point to a person on their own: last name, first name, email address, phone number, full postal address, customer or card number (when it circulates outside the organization), photograph.
- **Quasi-identifiers** point to no one separately but **identify people when combined**: city, postal code, birth date or birth year, sex, occupation, acquisition channel, signup date, loyalty card, and also the amount and date of an order.
- **Sensitive data** get stronger protection in most frameworks: health, origin, political or religious opinions, sex life, biometric data, criminal convictions. A home and decoration shop does not officially collect any; but a purchase history can **reveal** some (a health item, a religious item): inference matters as much as collection.

Here is how you would classify the columns of the shop's CRM before sending anything at all.

| Column | Family | Risk | Usual treatment |
|------------------------------|--------------------|------------|------------------------------------|
| `first_name`, `last_name` | direct identifier | high | remove, or replace with a pseudonym |
| `email`, `phone` | direct identifier | high | remove, or pseudonymize with a secret key (5.2) |
| `crm_id` | internal identifier | medium | replace with a pseudonym that cannot be deduced |
| `city`, `postal_code` | quasi-identifier | medium | generalize (city → region, postal code → first digits) |
| `birth_date` | quasi-identifier | high | reduce to the year, then to a band (5.3) |
| `signup_date` | quasi-identifier | medium | reduce to the year |
| `marketing_consent` | administrative data | low in itself | normalize (5.1.4) and respect it in use |
| `entry_source` | technical data | low | keep if useful |

A table like this is not final: you discuss it with the person in charge of data protection, and you **redo** it when the file changes. But it forces you to look at every column, which people too often skip when they export "the whole CRM".

### 5.1.3 The principles common to protection frameworks

The texts that protect personal data vary from one country to another, but almost all of them rest on the same principles. As an **example of a framework** (which does not replace legal advice, and from which yours may differ), the European data protection regulation states most of them; you will find these ideas under other names in the law of your country.

1. **Purpose.** Data are collected for a **specific, stated** goal (delivering an order, sending an offer), and they are not reused for an incompatible one. Sending the CRM to a service provider for an analysis is a **new use**: you have to ask whether customers would have expected it.
2. **Minimization.** You keep and pass on only the data **needed** for the goal. This is the principle that matters most for an analyst: the question "do I need this column?" is worth more than any masking tool.
3. **Legal basis.** Every processing operation rests on an accepted justification, for example: the contract (delivering the order), a legal obligation (keeping an invoice), legitimate interest, or the person's **consent** (sending marketing offers, in many frameworks).
4. **Accuracy.** Data must be correct and kept up to date: a duplicate, an outdated address, a contradictory consent are **quality defects that become compliance defects**.
5. **Storage limitation.** You do not keep data forever: a period is set, and the data are deleted or anonymized afterwards.
6. **Security.** Restricted access, encryption, logs: data are protected against loss and disclosure.
7. **People's rights.** A person can generally **access** their data, have them **corrected**, ask for their **erasure**, **object** to certain uses, and sometimes **take them elsewhere** (portability).
8. **Accountability.** The organization must be able to **demonstrate** that it follows these rules: keep a record of its processing operations, document its choices.

> 🧭 **In practice.** Before any export, ask yourself four questions, and write the answers in your transfer note: *What for?* (purpose); *Which columns are needed?* (minimization); *On what basis may we do it?* (legal basis); *Who will have access, and for how long?* (security, storage). If one of the answers is "I don't know", the file does not leave.

For the analyst, these principles have a very concrete effect. They turn data preparation into a **responsibility**: the cleaning work of chapter 1, the duplicate detection of section 1.3, and the reconciliation of chapter 3 are also **compliance** work, and conversely a clean file is easier to protect than a messy one.

### 5.1.4 Marketing consent and its codings

One example shows that data quality and data protection are two sides of the same work. The shop's CRM has a column, `marketing_consent`, which says whether the customer agreed to receive offers. Let us read what this column really contains.

```python
print(crm["marketing_consent"].fillna("(empty)").value_counts().to_string())
```
<!--output-->
```text
marketing_consent
yes        2411
(empty)    2161
Yes         703
1           687
Y           369
TRUE        338
YES         331
no          140
```

Seven ways of writing "yes" or nothing at all (and "no" for the test rows). For a mailing campaign, the reading rule to follow is the **cautious** one: only values that clearly express agreement count as consent; **an empty cell is not a yes**. Let us normalize, then count over the 7,000 rows that are not test rows. (To know which rows are tests and which rows belong to which customer, we use the **truth** file here; in a real situation, the deduplication of chapter 1 and section 2.5 would provide this grouping.)

```python
real = crm.merge(tcrm, on="crm_id").query("customer_id > 0").copy()
real["consent"] = real["marketing_consent"].isin(P.YES).astype(int)
print("rows with consent:", round(real["consent"].mean() * 100, 1), "% | empty rows:", round(real["marketing_consent"].isna().mean() * 100, 1), "%")
```
<!--output-->
```text
rows with consent: 69.1 % | empty rows: 30.9 %
```

There remains a trap that only duplicates reveal. When a customer appears on several rows (chapter 1, section 1.3, and section 2.5 showed where this comes from), those rows can **contradict each other**: one row says yes, the other is empty. How many customers are affected, and what difference does the rule we choose to settle the matter make?

```python
by_customer = real.groupby("customer_id")["consent"].agg(["min", "max", "size"])
print("customers on several rows:", int((by_customer["size"] > 1).sum()), "| customers with contradictory rows:", int(((by_customer["min"] == 0) & (by_customer["max"] == 1)).sum()))
print("consent if 'at least one row':", round((by_customer["max"] == 1).mean() * 100, 1), "% | if 'all rows':", round((by_customer["min"] == 1).mean() * 100, 1), "%")
```
<!--output-->
```text
customers on several rows: 950 | customers with contradictory rows: 397
consent if 'at least one row': 72.4 % | if 'all rows': 65.8 %
```

The two rules give different results: 72.4% of customers could be contacted under the "at least one row" rule (which **may** contact a person who has another row with no agreement on it), 65.8% under the cautious "all rows" rule. The gap of **6.6 points** represents customers we would contact **without being sure they agreed**. The choice is not statistical but ethical and legal; the analyst's job is to **make it visible**, document the rule chosen (chapter 4), and measure its effect.

> ⚠️ **Pitfall.** An empty cell is not an agreement, but it is not necessarily a refusal either: it is a **lack of information**. For a mailing, treat it as a no; for an analysis ("what share of customers agree?"), treat it as a **missing value** and report it.

### 5.1.5 People's rights: to delete, you first have to find

The owner mentioned a customer asking for their data to be erased. Deleting a person means **finding every row about them**, in every source. Yet we have seen that the CRM contains badly written duplicates: the same customer can appear on two or three rows, with emails that differ, are in capitals, or are missing.

Let us simulate an erasure request for the 950 customers who have several rows in the CRM. First method: look for the rows whose email is **exactly** the one the customer gave. Second method: normalize before comparing (lowercase, spaces removed).

```python
true_email = ident.set_index("customer_id")["email"]
dupl = real[real["customer_id"].isin(by_customer[by_customer["size"] > 1].index)].copy()
dupl["true_email"] = dupl["customer_id"].map(true_email)
exact = dupl["email"] == dupl["true_email"]
norm = dupl["email"].fillna("").str.strip().str.lower() == dupl["true_email"].str.lower()
print("rows concerned:", len(dupl), "| found by exact email:", int(exact.sum()), "| after normalization:", int(norm.sum()))
found = dupl.assign(ex=exact, no=norm).groupby("customer_id").agg(n=("ex", "size"), ex=("ex", "sum"), no=("no", "sum"))
print("customers with ALL their rows found: exact", int((found["n"] == found["ex"]).sum()), "| normalized", int((found["n"] == found["no"]).sum()), "out of", len(found))
```
<!--output-->
```text
rows concerned: 1950 | found by exact email: 1362 | after normalization: 1624
customers with ALL their rows found: exact 371 | normalized 628 out of 950
```

With the exact search, only 371 customers out of 950 are **entirely** erased; normalization brings this to 628. The other rows (email missing, invalid, or different) can only be found with the **fuzzy matching** methods of section 2.5, or with a shared internal key. The moral: **deduplication is also a compliance obligation**. An organization that erases "the row" of a person while leaving two copies of their name in the file has not honored the request. This is also the answer to the owner: deleting rows takes a second; **finding them all** is what takes time. In most frameworks, this right also has limits: an invoice that the law requires you to keep, for example, is not erased on request.

> 🧭 **In practice.** To be able to answer an access or erasure request, keep a **map**: which tables contain personal data, how they are linked (preferably by a shared key), and where the **copies** are (Excel exports, backups, files sent to service providers). Data you cannot locate are data you cannot protect.


> ✅ **Key takeaways.** Personal data are data that can be tied to a person **by reasonable means**, not only data that carry a name. Classify the columns (identifiers, quasi-identifiers, sensitive) before any export. The principles of purpose, minimization, legal basis, accuracy, limited storage, security, and people's rights guide the work; data quality (normalized consents, duplicates spotted) is a condition for respecting them.

> 📒 **Practice.** Workbook, chapter 5: application 5.1, exercises 5.1 to 5.3.


## 5.2 Pseudonymization and anonymization

People often believe that it is enough to "make the file anonymous" by replacing names with codes. This section shows why this belief is wrong, what **pseudonymization** really protects, how to do it properly (a secret key, a lookup table kept apart), and what more it takes to speak of **anonymization**. It goes through the usual techniques (suppression, masking, generalization, noise, synthetic data) and measures, for several of them, **what they make you lose**.

### 5.2.1 Pseudonymizing: replacing the identifier with a code

To **pseudonymize** is to replace a direct identifier (a name, an email, a customer number) with a code, the **pseudonym**, so that the file no longer shows who is who. The rows remain **linked to each other**: customer "c_0412" is the same from one order to the next, which lets you rebuild a purchase history, compute an order frequency, or measure a return rate per customer. This is exactly what makes pseudonymization useful for analysis.

The right way to proceed comes down to three rules. **Draw random pseudonyms** (which cannot be deduced from the identifier); **store the lookup table** (identifier ↔ pseudonym) **somewhere else**, with restricted access; **send the pseudonymized file alone**. Here is the principle on the customers table.

```python
rng = np.random.default_rng(42)
pseudo = pd.Series([f"c_{v:08d}" for v in rng.choice(10**8, size=len(x), replace=False)], index=x["customer_id"])
lookup = pseudo.rename("pseudonym").reset_index()                       # to be kept apart, under lock and key
outgoing = x.assign(pseudonym=x["customer_id"].map(pseudo)).drop(columns=["customer_id"]).sort_values("pseudonym")
print(outgoing[["pseudonym", "city", "birth_year", "acquisition_channel"]].head(3).to_string(index=False))
```
<!--output-->
```text
 pseudonym   city  birth_year acquisition_channel
c_00051872 City I        1993             Website
c_00056811 City J        2002                Shop
c_00106742 City L        1980                Shop
```

The outgoing file no longer contains any `customer_id`. Two details matter. We **sorted by pseudonym**: in the original order, the first row would be customer 1, the second customer 2, and the order of the rows alone would undo the work. And the fixed seed (`42`) is there only to make the book reproducible: in real life, pseudonyms are drawn **without a known seed** (with the `secrets` module, for example), otherwise anyone can repeat the draw. For what follows, keep two ideas in mind. First, the lookup table is **the weak point**: whoever holds it undoes the pseudonymization in one step, so it must be protected like a secret. Second, and above all, the remaining columns (`city`, `birth_year`, `acquisition_channel`, and so on) are **quasi-identifiers**: the pseudonym does not protect them (section 5.3).

### 5.2.2 Hashing without a key does not protect

A common temptation is to make the pseudonym **from the identifier**, with a **hash** function (SHA-256, for example). A hash turns any text into a fingerprint of 64 characters, and no reverse calculation leads from the fingerprint back to the text: this is called a one-way function. The same text always gives the same fingerprint, which preserves the links between rows. It looks perfect, and it is not.

The flaw is that hashing is **deterministic and public**: anyone can compute the fingerprint of a text they imagine. To find the email hidden behind a fingerprint, it is enough to **hash all the plausible emails** and compare: this is a **dictionary attack**. The addresses of the shop's customers have the form `first.last@domain`. Suppose an attacker has a directory of names (here, the list of identities) and knows three common domains: they build the candidate addresses, hash them, and compare with the fingerprints in the "protected" file.

```python
hashes = ident["email"].map(P.sha256)                        # file "anonymized" by hashing
dico = P.directory(ident)                                    # fingerprint -> email, for all the plausible addresses
recovered = hashes.isin(dico.keys())
print("candidate addresses:", len(dico), "| fingerprints recovered:", int(recovered.sum()), "out of", len(hashes), f"({recovered.mean() * 100:.1f}%)")
```
<!--output-->
```text
candidate addresses: 17985 | fingerprints recovered: 5142 out of 6000 (85.7%)
```

The attack recovers **more than 85%** of the addresses. The others carry a number (`first.last63@…`) that the dictionary had not anticipated; a richer dictionary would recover them too. The calculation is **instantaneous**: 17,985 addresses are tested in a fraction of a second.

The case of **numeric identifiers** is even worse. If the pseudonym is the hash of the customer number (1, 2, 3, and so on), the space to explore is tiny: we try every integer up to 100,000.

```python
id_table = {P.sha256(i): i for i in range(1, 100_001)}
ids_found = ident["customer_id"].map(P.sha256).isin(id_table.keys())
print("identifiers recovered:", int(ids_found.sum()), "out of", len(ident), "with", len(id_table), "tries")
```
<!--output-->
```text
identifiers recovered: 6000 out of 6000 with 100000 tries
```

Every identifier is recovered. The lesson is general: **a hash protects an unpredictable secret, not a predictable identifier**. As soon as the set of possible inputs is small (numbers), structured (first.last@domain), or guessable (birth dates, phone numbers), a bare hash is only a disguise.

> ⚠️ **Pitfall.** "We hashed the emails, so the file is anonymous" is one of the most widespread mistakes. A hash **without a key** is **not** sufficient protection for predictable identifiers.

### 5.2.3 Keyed hashing, and the separate lookup table

The remedy comes down to one word: **the key**. A keyed hash (for example HMAC with SHA-256) mixes a **secret key** with the identifier before hashing. Without the key, the dictionary attack is impossible: the attacker can compute all the fingerprints they like, and none will match those in the file.

```python
key = b"demonstration-key-to-keep-outside-the-file"
keyed = ident["email"].map(lambda e: P.hmac256(e, key))
print("keyed fingerprints recovered by the same dictionary:", int(keyed.isin(dico.keys()).sum()), "out of", len(keyed))
```
<!--output-->
```text
keyed fingerprints recovered by the same dictionary: 0 out of 6000
```

None. Keyed hashing also keeps the useful property of hashing: **the same email always gives the same fingerprint**, so two files pseudonymized with the same key can be **matched** without anyone seeing the address. Let us check this by matching the CRM and the website export on their addresses (after normalizing to lowercase, without spaces).

```python
site = pd.read_csv(os.path.join(P.D, "site_orders.csv"))
nm = lambda s: s.dropna().str.strip().str.lower()
kc = set(nm(crm["email"]).map(lambda e: P.hmac256(e, key))); ks = set(nm(site["customer_email"]).map(lambda e: P.hmac256(e, key)))
print("shared addresses, seen by key:", len(kc & ks), "| seen in clear:", len(set(nm(crm["email"])) & set(nm(site["customer_email"]))))
```
<!--output-->
```text
shared addresses, seen by key: 2845 | seen in clear: 2845
```

Matching by keyed fingerprints gives exactly the same result as matching in clear: pseudonymization has **preserved the usefulness** (the sources can be linked) while removing the address from the file. Three precautions: the key is **long, random, and stored outside the file** (a vault or a secrets manager, never in shared code); **normalize before hashing** (otherwise `Jane@…` and `jane@…` give two pseudonyms); **change the key** from one project to the next if you do not want a service provider to be able to link its files together.

> 💡 **Intuition.** A bare hash is a padlock whose four-digit code everyone knows; a keyed hash is a padlock whose code is long and secret. And the **lookup table** (5.2.1) is the same idea in another form: the secret is the register that links the pseudonym to the person.

### 5.2.4 Other techniques: what they protect, what they cost

Pseudonymization deals only with **identifiers**. For quasi-identifiers and values, there are other techniques, which remove information in exchange for protection. Each row of the following table is a choice.

| Technique | Example | What it protects | What it costs |
|----------------------|------------------------------|------------------------|------------------------|
| **Suppression** | remove `first_name`, `last_name`, `phone` | the direct identity | the information in the column |
| **Masking** | `z***@courier.test` | against reading at a glance | little: the domain stays useful |
| **Generalization** | birth year → ten-year band; city → region | against recognition by linkage | the detail of the analysis (5.3) |
| **Perturbation** | add noise to an income, round it | the exact value | the precision of the statistics |
| **Aggregation** | provide only totals by group | the individual | all individual detail |
| **Sampling** | pass on only part of the rows | the certainty that a person is in the file | precision, through the sample size |
| **Encryption** | transform with a key, reversibly | against reading without the key | nothing for the holder of the key; no protection once decrypted |
| **Synthetic data** | make up rows that look like the real ones | real individuals (in principle) | the relationships that are not reproduced |

Let us measure two of these costs on the estimated annual income, which is related to age (correlation of 0.36).

```python
rng = np.random.default_rng(42)
noisy = x["annual_income"] + rng.normal(0, 5000, len(x))
rounded = (x["annual_income"] / 1000).round() * 1000
r = lambda s: round(float(np.corrcoef(x["age"], s)[0, 1]), 3)
print("age-income correlation: raw", r(x["annual_income"]), "| noisy", r(noisy), "| rounded to 1,000", r(rounded))
print("mean: raw", round(x["annual_income"].mean()), "| noisy", round(noisy.mean()), "| standard deviation: raw", round(x["annual_income"].std()), "| noisy", round(noisy.std()))
```
<!--output-->
```text
age-income correlation: raw 0.36 | noisy 0.332 | rounded to 1,000 0.36
mean: raw 28322 | noisy 28280 | standard deviation: raw 11212 | noisy 12305
```

Gaussian noise with a standard deviation of \$5,000 **barely changes the mean** (the noise averages out), but it **inflates the standard deviation** and **weakens the correlation** (from 0.36 to about 0.33): this is the typical trade-off, and the smaller the groups you look at, the more visible it is. Rounding to \$1,000 costs the analysis much less, but it also protects much less: the income is still known to within \$500.

That leaves the temptation of **synthetic data**: since we cannot share the real rows, let us make up false ones. The simplest method is to draw each column separately from its own distribution. The means are then preserved, but **the links between columns disappear**.

```python
synth = pd.DataFrame({c: x[c].sample(frac=1, random_state=i).values for i, c in enumerate(["age", "annual_income"])})
print("age-income correlation: real", r(x["annual_income"]), "| synthetic (columns drawn independently)", round(float(np.corrcoef(synth["age"], synth["annual_income"])[0, 1]), 3))
```
<!--output-->
```text
age-income correlation: real 0.36 | synthetic (columns drawn independently) -0.003
```

The correlation of 0.36 has dropped to zero: the synthetic dataset **would no longer show the relationship between age and income**, which is precisely what the service provider wanted to study. Finer methods (generative models) reproduce the links better, but the more faithfully they reproduce the real rows, the more they risk **copying** individuals: a synthetic dataset is not automatically anonymous, and it is tested like any other (5.3).

### 5.2.5 Pseudonymization is not anonymization

The difference is **legal and practical**. In most frameworks, a **pseudonymized** file is still a file of **personal data**: as long as someone holds the key or the lookup table, or the person can be found by linkage, the protection rules apply (purpose, security, people's rights). An **anonymized** file is one in which people can **no longer** be found by any reasonable means, even by whoever produced it: the rules no longer apply, but the bar is high.

To judge whether a dataset is truly anonymous, we ask three questions, which many protection authorities use in similar forms:

1. **Singling out.** Can a person be isolated in the file (a row that has no twins)?
2. **Linkage.** Can this row be linked to another source (another file, a public register, someone's memory)?
3. **Inference.** Can something be deduced about a person **without even identifying them**, because their group is homogeneous?

If the answer to any of the three is "yes", the file is not anonymous. These are exactly the questions that section 5.3 turns into **measurements**: uniqueness and k-anonymity (singling out), the linkage attack (linkage), l-diversity (inference).

| | Pseudonymized | Anonymized |
|---|---|---|
| Direct identity removed | yes | yes |
| Possible way back to the person | yes, with the key or by linkage | no, not by any reasonable means |
| Personal data as defined by protection frameworks | **yes** | no |
| Usefulness for analysis | high (linked rows, exact values) | reduced (generalizations, noise, aggregates) |
| Most frequent mistake | believing you have anonymized | believing you have anonymized without testing it |


> ✅ **Key takeaways.** To pseudonymize is to replace the identifier with a code while keeping the links between rows: it is useful, but it **does not anonymize**. A hash without a key can be undone with a dictionary (more than 85% of the shop's emails, every customer number); a keyed hash and a lookup table kept apart hold up. Every technique (generalization, noise, synthesis) removes information: measure what you lose. A file is anonymous when people can be neither singled out, nor linked, nor inferred about: this has to be **tested**.

> 📒 **Practice.** Workbook, chapter 5: applications 5.2 and 5.3, exercises 5.4 to 5.6.


## 5.3 Measuring the risk of re-identification

The previous section showed that a file without names is not anonymous for all that. We now have to **measure** this risk, with numbers, to decide what can be sent. We will follow the three questions of 5.2.5: **singling out** (how many people are unique?) with uniqueness and **k-anonymity**, **linkage** (can a row be linked to another source?) with the example of orders, and **inference** (do we learn something from a homogeneous group?) with **l-diversity**. We will end with **differential privacy**, which changes the point of view: instead of modifying the rows, it adds noise to the results.

### 5.3.1 Quasi-identifiers and uniqueness

The table that the owner would like to hand to the service provider contains, for the 6,000 customers, four ordinary columns: city, birth year, acquisition channel, and loyalty card; and some more private measures: estimated income, spending, satisfaction. No name, no email. How many customers are **unique** on these four columns, that is, the only one of their kind in the file?

For a given customer, we count the customers who share exactly the same values: this is the **size of their group**. A customer whose group has size 1 is **unique**: anyone who knows their four characteristics finds them with certainty. Let us add the columns one by one.

```python
QI = ["city", "birth_year", "acquisition_channel", "loyalty_card"]
rows = []
for k in range(1, 5):
    s = P.k_stats(x, QI[:k])
    rows.append([", ".join(QI[:k]), s["groups"], s["unique"], round(s["unique"] / len(x) * 100, 1)])
print(pd.DataFrame(rows, columns=["known columns", "groups", "unique customers", "% unique"]).to_string(index=False))
```
<!--output-->
```text
                                      known columns  groups  unique customers  % unique
                                               city      20                 0       0.0
                                   city, birth_year    1036               203       3.4
              city, birth_year, acquisition_channel    2088               830      13.8
city, birth_year, acquisition_channel, loyalty_card    2968              1581      26.4
```

The result is stark. The **city alone** points to no one (no unique customer); city and birth year already single out 3.4% of customers; adding the channel, 13.8%; with the loyalty card, **more than one customer in four (26.4%)** is unique. Four pieces of information that any relative, neighbor, or colleague may know are enough to pinpoint one customer in four.

Let us see what this means in practice. Imagine an employee of the service provider who knows that an acquaintance lives in City K, was born in 1992, came to the shop through the physical store, and has the loyalty card. They search the table they received.

```python
target = x.query("city == 'City K' and birth_year == 1992 and acquisition_channel == 'Shop' and loyalty_card == 1")
print(len(target), "row found\n" + target[["annual_income", "spend_2025", "avg_satisfaction"]].to_string(index=False))
```
<!--output-->
```text
1 row found
 annual_income  spend_2025  avg_satisfaction
       54000.0         0.0              4.61
```

Only one row matches: the employee has just learned the person's **estimated income**, **spending**, and **satisfaction**, although no name ever appeared in the file. This is the definition of a **re-identification**: the private values have been attached to a known person, through the quasi-identifiers alone.

![Share of unique customers by number of known columns (left) and distribution of group sizes for the four quasi-identifiers (right); groups of fewer than 5 people are in orange.](figures/ch05-uniqueness.png)


> ⚠️ **Pitfall.** People sometimes answer: "but the attacker does not know these four things". The danger is precisely that **you do not know what they know**. The uniqueness calculation does not say that the attack will take place: it says **how many people would be exposed if it did**. It is a safety test, just as a bridge is tested for a load we hope it will never carry.

### 5.3.2 k-anonymity

**k-anonymity** is the measure of this risk. A file is said to be **k-anonymous** for a set of quasi-identifiers if **each combination of values appears at least k times**: each person is then indistinguishable from at least k − 1 others. The smallest group gives the file's value of k. In our table, the smallest group has size 1: the file is **1-anonymous**, which means that it is not anonymous at all.

The calculation is a simple count of groups: we group by the quasi-identifiers and take the size of each group (`groupby(...).size()`, or here `group_sizes`, which copies the group's size onto each row). The distribution of sizes tells us how exposed the file is.

```python
gs = P.group_sizes(x, QI)
classes = pd.cut(gs, [0, 1, 2, 4, 9, 100], labels=["1", "2", "3-4", "5-9", "10 or more"]).value_counts().sort_index().rename_axis("group size")
print(pd.DataFrame({"customers": classes, "%": (classes / len(x) * 100).round(1)}).to_string())
print("customers in a group of fewer than 5:", int((gs < 5).sum()), f"({(gs < 5).mean() * 100:.1f}%)")
```
<!--output-->
```text
            customers     %
group size                 
1                1581  26.4
2                1366  22.8
3-4              1567  26.1
5-9              1293  21.6
10 or more        193   3.2
customers in a group of fewer than 5: 4514 (75.2%)
```

For a common threshold of k = 5, **more than three customers in four** (75.2%) are in a group of fewer than 5 people. There is nothing sacred about the threshold of 5: the larger k is, the stronger the protection and the more the information degrades. You choose it according to how sensitive the data are and the setting (who will receive the file?), and you **write it down** in the dataset's documentation.

### 5.3.3 Generalizing and suppressing to reach k

There are two levers for raising k. **Generalization** replaces a precise value with a broader one: a city with a region, a birth year with a ten-year band. It merges tiny groups into larger ones. **Suppression** removes the rows that remain isolated once the generalization is done.

Here, we group the 20 cities into **4 regions** of 5 cities, and the birth years into **ten-year bands** ("1985-1994"). Let us compare several recipes.

```python
g = P.generalize(x)
recipes = {"raw": QI, "city, 10-year band, channel, card": ["city", "band", "acquisition_channel", "loyalty_card"],
           "region, band, channel, card": ["region", "band", "acquisition_channel", "loyalty_card"], "region, band": ["region", "band"]}
res = pd.DataFrame({name: P.k_stats(g, cols) for name, cols in recipes.items()}).T
res["% to suppress for k = 5"] = (res["below_k"] / len(g) * 100).round(1)
print(res.to_string())
```
<!--output-->
```text
                                   groups  k_min  unique  below_k  % to suppress for k = 5
raw                                  2968      1    1581     4514                     75.2
city, 10-year band, channel, card     710      1     142      741                     12.4
region, band, channel, card           176      1      16       79                      1.3
region, band                           31      4       0        4                      0.1
```

Generalization brings the risk down very quickly. Going from city to region and from year to band, the number of unique customers falls from 1,581 to 16, and the number of customers in a small group from 4,514 to 79. The most generalized recipe (region and band only) has no unique customer but gives up the channel and the card. The recipe "region, band, channel, card" **keeps all four columns** and leaves only 79 customers to suppress to reach k = 5, or **1.3%**.

```python
ng = P.group_sizes(g, recipes["region, band, channel, card"])
k5 = g[ng >= 5]
print("rows kept:", len(k5), "| suppressed:", len(g) - len(k5), "| k obtained:", P.k_stats(k5, recipes["region, band, channel, card"])["k_min"])
```
<!--output-->
```text
rows kept: 5921 | suppressed: 79 | k obtained: 5
```

After suppression, the smallest group has 5 people: the file is **5-anonymous** for these four columns. Note that suppression removed **rare** customers, who may therefore be atypical: it is not neutral, and you have to say how many rows were removed and which ones (for example, the very young or the very old in a sparsely populated region).

### 5.3.4 What you lose

No protection is free. Let us measure what generalization cost for three uses of the table: the correlation between age and income, the mean income, and the **geography** of income.

```python
mid = 2025 - (g["band"].str[:4].astype(int) + 4.5)                       # age approximated by the middle of the band
print("age-income correlation: exact", round(float(np.corrcoef(g["age"], g["annual_income"])[0, 1]), 3), "| with the band", round(float(np.corrcoef(mid, g["annual_income"])[0, 1]), 3))
print("mean income: before", round(g["annual_income"].mean()), "| after suppressing the rare rows", round(k5["annual_income"].mean()))
cm, rm = g.groupby("city")["annual_income"].mean(), g.groupby("region")["annual_income"].mean()
print("gap between the richest and the poorest city:", round(cm.max() - cm.min()), "$ | between regions:", round(rm.max() - rm.min()), "$")
```
<!--output-->
```text
age-income correlation: exact 0.36 | with the band 0.354
mean income: before 28322 | after suppressing the rare rows 28281
gap between the richest and the poorest city: 7638 $ | between regions: 3854 $
```

Three results. The age-income **correlation** is almost intact (0.360 against 0.354): a ten-year band is enough to study the overall relationship. The **mean** income barely moves (\$28,322, then \$28,281): suppressing 1.3% of the rows does not change the overall picture. The **geography**, on the other hand, is lost: the gap in mean income between the richest and the poorest city is \$7,638, whereas the gap between regions is only \$3,854. If the service provider wanted to know which cities have the highest incomes, generalization has **taken the answer away**.

> 💡 **Intuition.** Protection is paid for in **resolution**: you see less finely. The right setting depends on the recipient's question: if it is about overall trends (age, channel), generalization costs little; if it is about particular cases (a neighborhood, a city), it costs a lot, and you must either give up sending the file, or accept a level of risk, or set up **controlled access** instead of sending anything (5.4).

### 5.3.5 Linkage: an amount and a date are enough

Uniqueness is not only about profiles. **Transaction data** are the hardest to protect, because an order is almost always unique. Suppose we want to hand the service provider the website's 2025 orders, **without identities** (one pseudonym per customer), with the date and the amount of each order. Can a third party who knows **a single** order of a customer (because they saw it on a receipt, on a screen, in an email) find this customer in the file?

```python
so = orders[(orders["channel"] == "Website") & (orders["order_date"] >= "2025-01-01")].copy()
so["total"] = so["order_id"].map(lines.groupby("order_id")["amount"].sum().round(2))
so["month"], so["dollar"] = so["order_date"].str[:7], so["total"].round(0)
knowledge = {"the amount alone": ["total"], "the month and the amount": ["month", "total"], "the date and the amount to the dollar": ["order_date", "dollar"], "the date and the exact amount": ["order_date", "total"]}
print(pd.Series({k: round((so.groupby(c)["total"].transform("size") == 1).mean() * 100, 1) for k, c in knowledge.items()}, name="% of unique orders").to_string())
```
<!--output-->
```text
the amount alone                         17.1
the month and the amount                 54.3
the date and the amount to the dollar    90.5
the date and the exact amount            97.2
```

Of the website's 6,078 orders in 2025, the **date and the exact amount** pinpoint **97.2%** uniquely; with the amount rounded to the dollar, 90.5%; the month and the amount, 54.3%; the amount alone, already 17.1%. And once the order is found, you learn **all the rest of the customer's history** under their pseudonym.

```python
known = so.iloc[100]
match = so[(so["order_date"] == known["order_date"]) & (so["total"] == known["total"])]
history = so[so["customer_id"] == match["customer_id"].iloc[0]]
print("known order:", known["order_date"], known["total"], "$ | matching orders:", len(match))
print("customer's other orders:", len(history) - 1, "| customer's total spending:", round(history["total"].sum(), 2), "$")
```
<!--output-->
```text
known order: 2025-01-07 99.81 $ | matching orders: 1
customer's other orders: 3 | customer's total spending: 439.73 $
```

A single known order (January 7, \$99.81) matches **a single row** of the file; by finding it, the attacker discovers that this customer placed 3 other orders on the website in 2025 and spent \$439.73 in all. There was no name in the file: the pattern "date, amount" was enough to link the row to a person known from another source. This is the **linkage** attack.

![Share of the website's orders found uniquely, by what the attacker knows: an amount and a date identify almost any order.](figures/ch05-linkage.png)


There are remedies, but they have a **cost**: remove the exact date (keep the month), round the amounts, or, better, **do not share transactions** and provide instead **indicators per customer** (number of orders, average order value, favorite category), which are harder to use as a linkage key. In every case, **measure** uniqueness again after the transformation, as we have just done.

### 5.3.6 l-diversity: when a homogeneous group gives people away

k-anonymity protects against the **identification** of the row, not against **inference**: if the k people in a group share the same value of a sensitive attribute, knowing which group someone belongs to is enough to know that value, without finding them among the others. **l-diversity** requires that, in each group, the sensitive attribute take **at least l distinct values**.

Let us illustrate this on the 5-anonymous table obtained in 5.3.3. As the "sensitive" attribute, take the fact of being **dissatisfied** (average satisfaction of 3 or less), which applies to 14.9% of customers.

```python
k5 = k5.assign(dissatisfied=(k5["avg_satisfaction"] <= 3).astype(int))
grp = k5.groupby(recipes["region, band, channel, card"]).agg(n=("dissatisfied", "size"), share=("dissatisfied", "mean"))
print("dissatisfaction rate:", round(k5["dissatisfied"].mean() * 100, 1), "% | groups:", len(grp), "| groups with no dissatisfied customer:", int((grp["share"] == 0).sum()), "| customers concerned:", int(grp.loc[grp["share"] == 0, "n"].sum()))
print("most exposed group:", grp.sort_values("share").iloc[-1].round(3).to_dict())
```
<!--output-->
```text
dissatisfaction rate: 14.9 % | groups: 136 | groups with no dissatisfied customer: 13 | customers concerned: 114
most exposed group: {'n': 7.0, 'share': 0.429}
```

Of the 136 groups, **13** have no dissatisfied customer, so their 114 members are known **not** to be dissatisfied, simply from knowing their group. Conversely, in the most exposed group (7 people), 43% are dissatisfied, whereas the overall proportion is 15%: belonging to this group **almost triples** the probability of being unhappy. Here the attribute is not really sensitive; replace it with information about health or finances and the leak becomes serious. k-anonymity is therefore **necessary but not sufficient**: also check the **diversity** of the sensitive values in the groups, and merge the homogeneous groups.

### 5.3.7 Differential privacy, in one page

The previous methods modify the **rows**. **Differential privacy** changes the point of view: the data stay intact inside the organization, and only **noisy results** (counts, means) are published, with noise calculated so that **the presence or absence of one person barely changes** what is published. One parameter, **ε** (epsilon), sets the balance: the smaller ε is, the stronger the noise and the greater the protection.

For a **count**, one person changes the result by at most 1. We then add **Laplace noise of scale 1/ε**: the typical error (the median of the absolute value of the noise) is $\ln 2/\varepsilon \approx 0.69/\varepsilon$, **whatever** the count. Let us simulate it for three group sizes.

```python
rng = np.random.default_rng(0)
err = {e: np.median(np.abs(P.laplace_noise(0, e, rng, 100_000))) for e in (0.1, 0.5, 1, 5)}        # median absolute error
tab = pd.DataFrame({f"count of {n}": {f"ε = {e}": f"{v:.2f} ({v / n * 100:.1f}%)" for e, v in err.items()} for n in (5, 50, 500)})
print(tab.to_string())
```
<!--output-->
```text
            count of 5   count of 50 count of 500
ε = 0.1  6.92 (138.4%)  6.92 (13.8%)  6.92 (1.4%)
ε = 0.5   1.38 (27.5%)   1.38 (2.8%)  1.38 (0.3%)
ε = 1     0.70 (13.9%)   0.70 (1.4%)  0.70 (0.1%)
ε = 5      0.14 (2.8%)   0.14 (0.3%)  0.14 (0.0%)
```

The absolute error depends only on ε (about 7 for ε = 0.1, 0.7 for ε = 1); the **relative error**, however, depends on the size of the group: for a count of 5, the noise at ε = 1 represents about 14%; at ε = 0.1, it exceeds 100%, and the result is unusable. This is the central lesson: **small groups are not protected with noise, they are masked** (section 5.4).

What ε guarantees is easier to see with an attack. Imagine that we publish the number of dissatisfied customers in a group, **then** the same number without a given person (for example, after they leave). With exact counts, the difference reveals that person's value for certain: this is a **differencing attack**. With Laplace noise, the attacker guesses "this person is dissatisfied" when the difference exceeds 0.5. How often does this succeed?

```python
rng = np.random.default_rng(1)
for e in (0.1, 1, 5):
    yes = 1 + rng.laplace(0, 1 / e, 100_000) - rng.laplace(0, 1 / e, 100_000)        # the person is dissatisfied
    no = rng.laplace(0, 1 / e, 100_000) - rng.laplace(0, 1 / e, 100_000)             # the person is not
    print(f"ε = {e}: guesses \"dissatisfied\" in {(yes > 0.5).mean() * 100:.0f}% of cases if they are, {(no > 0.5).mean() * 100:.0f}% if they are not")
```
<!--output-->
```text
ε = 0.1: guesses "dissatisfied" in 51% of cases if they are, 48% if they are not
ε = 1: guesses "dissatisfied" in 62% of cases if they are, 38% if they are not
ε = 5: guesses "dissatisfied" in 91% of cases if they are, 9% if they are not
```

For ε = 0.1, the attacker guesses "dissatisfied" in 51% of cases when the person is, and in 48% when they are not: **they might as well toss a coin**, and they learn almost nothing. For ε = 5, they are right 91% of the time with 9% false alarms: the protection is weak. With exact counts, success would be 100% with 0% false alarms. The parameter ε is therefore an **amount of protection**, which is spent with each published result: publishing the same noisy count ten times lets anyone average the ten, for a result about three times more precise, hence the notion of a **budget**.


![Median relative error of a noisy count by ε, for three group sizes (logarithmic scales): for a count of 5, the error exceeds 10% as soon as ε is below about 1.4.](figures/ch05-noise.png)

> ⚠️ **Pitfall.** Differential privacy protects against attacks **on the published results**, not against a leak of the source file or poor access management. It also assumes a **total budget**: each question put to the file uses up some protection. As an analyst in a small business, remember the idea (calibrated noise, small groups unusable) and leave complete systems to specialized teams.

> ✅ **Key takeaways.** Measure the risk: **uniqueness** (one customer in four is unique with four ordinary columns), **k-anonymity** (size of the smallest group), **linkage** (a date and an amount find 97% of orders), **l-diversity** (a homogeneous group gives people away). Generalization (city → region, year → band) and the suppression of a few rare rows take the table from 1-anonymous to 5-anonymous for 1.3% of rows lost, at the price of a loss of geographic resolution. Differential privacy adds noise to the results: it does not rescue small groups, which are masked instead.

> 📒 **Practice.** Workbook, chapter 5: applications 5.4 to 5.6, exercises 5.7 to 5.10.


## 5.4 The analyst's good practices

The previous three sections gave the concepts and the measurements. This one turns them into **actions**: preparing a file to share (minimize, separate, pseudonymize, generalize), never publishing small groups, taking care over the outputs of models and charts, controlling access, and knowing what to do if there is a leak. It ends with the **checklist** that you can paste into your notebook before sending any file, and with the role of the person in charge of data protection.

### 5.4.1 Minimize and separate: preparing the service provider's file

The owner wanted to send "the CRM as it is". Here, step by step, is what an analyst does instead. The service provider wants to understand the relationship between age, region, acquisition channel, loyalty card, income, and satisfaction: they need neither names, nor emails, nor addresses, nor the exact birth date, nor the precise city.

1. **Minimize**: keep only the columns useful for the question (here: region, age band, channel, card, income, satisfaction).
2. **Separate**: the identity (name, email) stays in the shop's CRM; the analysis file has only a keyed **pseudonym** (5.2.3).
3. **Generalize**: city → region, birth year → ten-year band (5.3.3); income rounded to the thousand (5.2.4).
4. **Suppress small groups**: the rows of groups of fewer than 5 people are removed (5.3.3).
5. **Check**: measure the result (uniqueness, k) before sending.

```python
key = b"a-project-key-to-keep-outside-the-file"
outgoing, removed = P.prepare_outgoing(x, key, k=5)
print(outgoing.head(3).to_string(index=False))
print("rows sent:", len(outgoing), "out of", len(x), "| rows removed (groups of fewer than 5):", removed)
```
<!--output-->
```text
   pseudonym   region      band acquisition_channel  loyalty_card  rounded_income  avg_satisfaction
c_4041093c97 Region 1 1935-1944                Shop             1         16000.0              2.89
c_d1286184b4 Region 1 1935-1944                Shop             1         22000.0              3.99
c_1ace5aa99c Region 1 1935-1944                Shop             1         27000.0              4.05
rows sent: 5921 out of 6000 | rows removed (groups of fewer than 5): 79
```

The outgoing file has 5,921 rows out of 6,000: the 79 customers in groups that were too small have been removed. The rows displayed have the same quasi-identifiers: nothing in these columns tells them apart (the function sorts the rows by value, so that the order of the customer numbers cannot be guessed). The file no longer has any name, email, internal identifier, city, or birth year; the four remaining quasi-identifiers are generalized. Reread it with the three questions of 5.2.5: a customer **can no longer be singled out** by these four columns (the smallest group has 5 people); **linkage** is possible only with information that is already very general; that leaves **inference**, which we measured in 5.3.6. This is not an anonymous file in the strict sense (a person who knew the key could recover the pseudonyms, and the rounded income and the satisfaction are still individual values), but the risk is **greatly reduced** and the process is **documented**.

> 🧭 **In practice.** Keep the **code** that prepares the outgoing file (like the function above) rather than the file itself: if the data change, you can redo the same preparation exactly, and the way the file was made is part of the documentation of chapter 4. Note the value of k, the key used (its name, not its value), the date, the recipient, and the purpose.

### 5.4.2 Small counts: do not publish a group of three people

Protection is not only about files of rows: a **summary table** can also expose people when a cell counts very few individuals. "Two customers in City E without a loyalty card buy through social media" is almost as good as a name for anyone who knows the city. The common rule is to **mask or merge the cells whose count is below a threshold** (5 or 10, depending on the organization).

Take the number of customers by city, acquisition channel, and loyalty card: 20 × 3 × 2 = 120 cells.

```python
ct = pd.crosstab(x["city"], [x["acquisition_channel"], x["loyalty_card"]])
small = ct < 5
print("cells:", ct.size, "| cells with fewer than 5 customers:", int(small.sum().sum()), "| smallest count:", int(ct.min().min()))
print(ct.where(~small, "<5").loc[small.any(axis=1)].head(3).to_string())
```
<!--output-->
```text
cells: 120 | cells with fewer than 5 customers: 7 | smallest count: 2
acquisition_channel Shop     Social     Website    
loyalty_card           0   1      0   1       0   1
city                                               
City L                55  30     17  <5      41  20
City N                47  19     10  <5      41  24
City O                34  22      9  <5      32  13
```

Seven cells are masked, with counts as low as 2. But **masking is not enough** if the totals are published too: when a row has a single masked cell, its value can be found by **subtraction**. This is the problem of **complementary disclosure**.

```python
row_total = ct.sum(axis=1)
visible = ct.where(~small, 0).sum(axis=1)
recovered_cells = (row_total - visible)[small.sum(axis=1) == 1]
true_masked = ct.where(small, 0).sum(axis=1)[small.sum(axis=1) == 1]
print("rows with exactly one masked cell:", len(recovered_cells), "| values recovered by subtraction:", int((recovered_cells == true_masked).sum()))
```
<!--output-->
```text
rows with exactly one masked cell: 7 | values recovered by subtraction: 7
```

All seven masked values are recovered exactly. The remedy is **complementary suppression** (also mask another cell in the row and in the column) or, more simply, **merging**: combine categories (two neighboring cities, two channels) until no cell is too small. Remember the golden rule: **publish only groups large enough for no one to be recognized in them, and check that the totals do not give away what you mask**.

> ⚠️ **Pitfall.** Small counts hide in **filters**. An interactive dashboard that can be filtered by city, age band, channel, and card goes down, in a few clicks, to a group of one person. If you build a dashboard, apply the threshold **in the calculation**, not in the display.

### 5.4.3 Outputs: models, charts, and screenshots

We think of data files, and rarely of the **outputs** of the analysis, which also contain data.

- A **scatter plot** in which each point is a customer is a data file in disguise. A chart of **aggregates** (means by group) is safer, **provided** the groups are large enough and the count is visible.
- A **mean by group** of three people is individual information. In the shop's table, crossing city and ten-year band creates 150 groups, 29 of which have fewer than 5 customers: a map or a ranking "by city and age" would expose some of them.
- A **model** can **memorize** particular cases: a very deep tree or a nearest-neighbor model almost reproduces training rows. Sharing a model, its rules, or its detailed outputs sometimes amounts to sharing data; share **overall metrics** and, if needed, a simple model.
- **Screenshots** (an Excel table, a query, a dashboard) often contain names, emails, or identifiers that no one noticed. Reread every screenshot before you send it or paste it into a presentation, and keep screenshots **in the same vault** as the data.
- **Intermediate exports** (a CSV left on the desktop, a "test" sheet in a workbook, a notebook with the output of a `head()` of the CRM) are where leaks most often begin. A shared notebook keeps the **outputs** of its cells: clear them before sharing.

### 5.4.4 Access, logs, and what to do if there is a leak

Here are a few security principles that you do not have to implement alone, but that you should know and ask for.

- **Least privilege**: each person can access only the data they need. Campaign analysis does not need names; customer service does not need income.
- **Separation**: the identity, the lookup table, and the key are **never** in the same place as the analysis data (5.2.3).
- **Logs**: knowing who accessed what, and when, is the condition for investigating after an incident; a file that circulates without a trace cannot be tracked down.
- **Transfer**: never send a file of personal data as an unprotected attachment; use a controlled sharing space, with an expiration date, or an encrypted file whose password goes through **another channel**.
- **Service providers**: a contract or a clause states what the service provider may do with the data, where they are stored, when they are **destroyed**, and whether they may be passed on to a third party.
- **Storage**: delete working copies as soon as the purpose has been achieved; an extract that has been lying around for a year is a risk without a benefit.

And what if, in spite of everything, **a file went to the wrong address**, or a workbook was published by mistake? Protection frameworks generally include an **obligation to react quickly** (inform the person in charge of data protection, sometimes the authority and the people concerned, within a short time: **check this in your country**). For the analyst, what to do is simple, and is rehearsed in advance:

1. **Stop the spread** (remove access, recall the message, revoke the link).
2. **Immediately tell** the person in charge of data protection (or management), without waiting until you have "understood everything" or formed an idea of how serious it is.
3. **Describe** what went out: which file, which columns, how many people, to whom, since when; the list of columns and the uniqueness measurement of the previous sections are useful here.
4. **Preserve the evidence** (logs, messages), without erasing anything.
5. **Let others decide**: it is up to the person in charge, with the lawyers, to decide on notifications; the analyst provides the facts.

### 5.4.5 The checklist before sending a file

Here is the list we advise you to copy out. It is deliberately short: a list really gets used if it fits on one page.

| # | Question | How to check |
|----|----------------------------------------|------------------------------------|
| 1 | What is the **purpose**? Is it compatible with the collection? | one written sentence, approved by the person responsible |
| 2 | Is each column **necessary**? | classification of the columns (5.1.2), removal of the others |
| 3 | Is there a **direct identifier** left (name, email, phone, internal identifier)? | review of the names **and the contents** of columns |
| 4 | Have the identifiers been replaced with a **keyed pseudonym**? | no hash without a key (5.2.2) |
| 5 | Are the **quasi-identifiers** generalized? | city, age, date reduced |
| 6 | What is the file's **k**? How many rows are unique? | `group_sizes`, `k_stats` (5.3.2) |
| 7 | Are there **small groups** in the tables? Do the totals give away a masked value? | threshold applied, complementary disclosure (5.4.2) |
| 8 | Is **linkage** possible (date and amount, for example)? | uniqueness test on the transaction columns (5.3.5) |
| 9 | Are the **sensitive values** diverse within the groups? | l-diversity (5.3.6) |
| 10 | Who receives the file, **how**, and until **when**? | secure channel, duration, destruction clause |
| 11 | Are the key and the lookup table **somewhere else**? | not in the same folder, nor sent together |
| 12 | Is this process **documented**? | transfer note: date, recipient, value of k, masking rule |

Some of the checks (3, 6) can be automated. The function `check_before_sending` looks for columns whose **name** or **content** suggests a direct identifier (email, phone) and computes k and the number of unique rows. Let us apply it to the raw CRM, to the table of 5.3, and to the outgoing file of 5.4.1.

```python
cases = {"raw CRM": (crm, ["city", "birth_date", "postal_code"]), "customers + profile": (x, QI), "outgoing file": (outgoing, P.QI_OUT)}
for name, (df, qi) in cases.items():
    c = P.check_before_sending(df, qi)
    print(f"{name:20s} suspects: {c['suspect_columns'] or 'none'} | k = {c['k_min']} | unique rows: {c['unique']} | ready to send: {c['ok']}")
```
<!--output-->
```text
raw CRM              suspects: ['crm_id', 'first_name', 'last_name', 'email', 'phone', 'birth_date'] | k = 1 | unique rows: 6308 | ready to send: False
customers + profile  suspects: ['customer_id'] | k = 1 | unique rows: 1581 | ready to send: False
outgoing file        suspects: none | k = 5 | unique rows: 0 | ready to send: True
```

The raw CRM fails with six suspect columns and 6,308 unique rows (not counting the 424 rows in which one of the three columns is empty, which the calculation ignores); the customers + profile table fails because of the internal identifier and its 1,581 unique rows; only the outgoing file passes. This automatic check is a **safety net**, not a **judge**: it sees neither the purpose, nor linkage with a source it does not know, nor an identifier disguised under a harmless column name. A review by a person is still mandatory.

### 5.4.6 The person in charge of data protection

Many organizations appoint a person or a team in charge of data protection (in some frameworks, a **data protection officer**, mandatory depending on the size or nature of the processing; the title and the obligations vary from country to country). Their duties are generally to **advise** on processing operations, keep the **record** of processing operations, be the **point of contact** for individuals and for the supervisory authority, and help handle **rights requests** and **incidents**.

For the analyst, good conduct comes down to three habits. **Ask early**: for each new project, new use, new external recipient, or new kind of data, consult them before building, not after. **Bring facts**: the list of columns, the uniqueness, the k, the inventory of copies, everything this chapter teaches you to produce. **Keep a record**: the choices of minimization, generalization, and threshold are written in the dataset's documentation (chapter 4), so that they can be explained, checked, and redone.


> ✅ **Key takeaways.** An outgoing file is **built**: minimize, separate (keyed pseudonym), generalize, suppress small groups, check. Tables have risks of their own: do not publish small counts, and check that the totals do not reveal them. Take care over outputs (charts, models, screenshots, notebooks). Plan what to do about a leak before it happens. Before sending anything, go through the checklist: purpose, columns, identifiers, pseudonyms, k, small groups, linkage, diversity, recipient, keys, documentation.

> 📒 **Practice.** Workbook, chapter 5: application 5.7, exercises 5.11 and 5.12.


## Chapter 5 summary

You can now:

- **recognize personal data** (data that can be tied to a person by reasonable means), **classify the columns** of a file into direct identifiers, quasi-identifiers, and sensitive data, and state the **common principles** of protection frameworks: purpose, minimization, legal basis, accuracy, limited storage, security, people's rights;
- **see data protection as a quality problem**: a consent field written in seven ways, contradictory rows for the same customer, duplicates that make an erasure fail (371 customers out of 950 entirely found by the exact email);
- **pseudonymize properly**: random pseudonyms, a lookup table kept apart, a **keyed** hash rather than a bare one (the hash without a key let more than 85% of the emails and every customer number be recovered), and know that **pseudonymizing is not anonymizing**;
- **choose a protection technique and put a number on it** (suppression, masking, generalization, noise, synthesis) by **measuring what it makes you lose** (a correlation of 0.36 reduced to 0.33 by noise, wiped out by a column-by-column synthesis);
- **measure a risk of re-identification**: uniqueness (one customer in four is unique with four ordinary columns), **k-anonymity** (size of the smallest group), **linkage** (a date and an amount find 97% of orders), **l-diversity** (a homogeneous group gives people away);
- **bring a file to k = 5** by generalizing and suppressing a few rare rows (1.3% here), and say what is lost (the fine geography);
- (optionally, in this chapter) understand **differential privacy**: Laplace noise of scale 1/ε, a relative error that grows as the group shrinks, the differencing attack;
- **prepare an outgoing file**, **avoid publishing small counts** (and check that the totals do not reveal them), take care over outputs, know what to do if there is a leak, and **go through the checklist** before sending anything.

The chapter put numbers on fears that usually stay vague:

| Question | What we measured |
|----------------------------------------|--------------------------------------------------|
| How many customers are unique on city, birth year, channel, and card? | 1,581 out of 6,000 (26.4%); k = 1 |
| How many customers are in a group of fewer than 5? | 4,514 (75.2%) |
| What does it cost to reach k = 5 (region, ten-year band, channel, card)? | 79 rows suppressed (1.3%); age-income correlation 0.360 → 0.354; geographic income gap \$7,638 → \$3,854 |
| Does a hash without a key protect emails? | 5,142 out of 6,000 recovered (85.7%); with a key: 0 |
| Are the date and amount of a website order enough? | 97.2% of orders are unique; 90.5% with the amount rounded to the dollar |
| Can a group of at least 5 people give them away? | 13 groups out of 136 with no dissatisfied customer; one group of 7 with 43% dissatisfied (15% overall) |
| What does Laplace noise do to a count of 5? | about 14% error for ε = 1, more than 100% for ε = 0.1 |
| Is masking the small cells enough? | no: 7 masked values out of 7 recovered by subtracting from the totals |

The chapter's thread fits in one sentence: **removing the names does not protect people, it is the combination of characteristics that identifies them, and every protection can be measured and has a price**. It is not the analyst's job to settle questions of law, but it is their job to **bring the facts** (columns, uniqueness, k, copies) that let others decide, and to **document** their choices, as chapter 4 teaches for everything else.

> ⚠️ **Reminder.** This chapter does not replace legal advice. Data protection rules depend on the country and change over time: the thresholds (k = 5), deadlines (notifying a leak), and obligations (appointing a person in charge of data protection) mentioned here are **examples** and orders of magnitude, to be checked in your own context.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.7 (classifying the columns and normalizing consent, dictionary attack and keyed hashing, the cost of noise and synthesis, uniqueness and k-anonymity, linkage by date and amount, l-diversity and Laplace noise, outgoing file and small counts) and exercises 5.1 to 5.12.

This supplementary chapter extends the first four of the volume (clean, transform, check, document): once the data are clean and documented, it remains to decide **who gets to see them, and in what form**.


---

# Key Points

> "A clean number is not a corrected number: it is a number whose every transformation is known."

This short chapter sets down the essentials of the volume, chapter by chapter, then the ideas that connect them. The **volume project** (clean and reconcile the register and the website into one reliable table) and a forty-question **self-assessment** are in the workbook.

> 📒 **Practice.** Workbook, volume project and self-assessment: nine steps, from the inventory of the sources to the decision to deliver, a variant on deduplicating the CRM, then forty questions with solutions.

## The key points, chapter by chapter

| Chapter | What you should take away |
|---|---|
| **1. Data Cleaning** | A gap has a **mechanism** (MCAR, MAR, MNAR) that decides what a deletion distorts; a zero, an empty cell, and a code (9999, "ND") are three different things. An outlier is not always an error: the **business rule** spots errors better than the distance to the mean. Identical lines are not all duplicates. Formats and units change along the way (the switch to **cents** on September 15, the register's schema drift). ➕ Text, accents, **mojibake**, encoding; no imputation repairs an MNAR gap. |
| **2. Transforming and Merging Data** | A derived variable is a **decision** (to be documented). Before and after a join, you **count**: a key that is not unique (two products with the same name) **multiplies** the rows. You stack files with **one** reading function that takes parameters, and you change the **grain** with a control total. ➕ From wide to long; **fuzzy** matching: normalize, measure, block, three zones (accept, review, reject), and the cost of the errors decides the threshold. |
| **3. Data Quality and Reconciliation** | Quality is measured along **dimensions** (completeness, validity, uniqueness, consistency, accuracy, timeliness) **for a use**. A check is a rule that **returns its failures**. To reconcile: compare the **row counts**, compare the **totals**, **explain** the gap down to zero; the definition of the number (cancellations included?) is a decision. ➕ Tolerances, an exception report sorted by amount; pandera and Great Expectations for a recurring pipeline. |
| **4. Documentation and Data Dictionaries** | No trust without a **trace**: a dataset sheet, a decision **log** with row counts before and after, a data dictionary **tested** against the real file, single definitions in a glossary ("active customer"). Redoing everything **from the raw files** is the best documentation. ➕ Lineage; a **fingerprint** proves that a file is identical, not that it is right. |
| **➕ 5. Data Privacy and Anonymization** | Direct identifiers, **quasi-identifiers**, sensitive data; purpose, minimization, retention, rights. A hash **without a key** can be reversed with a dictionary; **pseudonymizing is not anonymizing**. **K-anonymity** measures the risk (a quarter of the customers are unique on four columns), and generalization reduces it at the price of lost information; hiding small counts is useless if you publish the totals. |
| **Project (workbook)** | Inventory → one reading function for twelve files → cleaning the register (empty amounts, scan duplicates proved by the database) → cleaning the website (duplicates, tests, cancellations, units) → reconciliation with the database and a **coverage check** (one channel missing) → single table → checks → log and dictionary → decision, then opening the truth. |

## Six ideas that run through the whole volume

> 💡 **The six ideas.**
> 1. **Data are clean for a use.** No cleaning is neutral: each rule (delete, correct, impute, merge) answers a question and is written down.
> 2. **Count before and after.** A join, a filter, a deduplication: if you do not know how many rows moved, you do not know what you did.
> 3. **The control total is the analyst's best friend.** A reference source (a database, a printed total) turns "it looks right" into "the gap is \$0.00".
> 4. **Never delete what you cannot prove.** A blind `drop_duplicates` would have deleted 87 real sales; the cautious rule removed 68 lines, among them all 67 real double scans.
> 5. **A decision about a definition is not a gap in the data.** Canceled orders, with tax or before tax, the "active customer": you decide, you write it down, you stick to it.
> 6. **Everything is replayed and everything is documented.** A script that starts from the raw files, a log, an up-to-date dictionary: handing over is part of the work.

## What now?

You can now **read messy sources, clean them, merge them, check them, and document them**, and you know where the provable ends. **Volume III** moves on to the **analysis**: exploration, hypothesis tests, A/B tests, regression, segmentation, time series, and metrics. To practice until then, go back to the project with the Social channel, which the two exports do not cover.

> ✅ **Key takeaways, quite simply.** Preparing data means **making every number explainable**: where it comes from, what was done to it, how far off it may be, and what it does not say.
