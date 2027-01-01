# Chapter 2: Excel

> "The spreadsheet is the first tool most analysts use, and the last one they distrust."

Every Monday morning, the owner of the shop opens an Excel workbook. She pastes in the week's sales export, recalculates the totals by category by hand, compares them with last month's, then copies the figures into a table that she sends to her business partner. Today she asks you the question that everyone who works this way ends up asking:

> "Can you tell me, **by category and by month, what we sold in 2025**, without my having to redo the calculation by hand every Monday? And can you make it so that I can **trust** the numbers?"

The second sentence matters as much as the first. A spreadsheet is a remarkably fast tool: in a few minutes you have a table, a chart, a number. It is also a tool without guardrails: a formula copied over a range that is too short, a number stored as text, a merged cell, a total that ignores the last rows, and nobody notices. This chapter teaches you both **to work fast** (formulas, pivot tables, Power Query) and **to check** (controls, cross-checks, good habits of structure).

> ⚠️ **Honesty about the tools.** This book was produced on a machine **without Excel**. Here is what that changes for you:
> - **The formulas are checked**, but with **LibreOffice Calc**, a free spreadsheet program that reads Excel files (`.xlsx`) and computes the same functions. Every numerical result in the chapter was computed this way, then **cross-checked with a second tool** (pandas or SQL). LibreOffice and Excel may differ on recent functions or display details: the known cases are pointed out.
> - **The formulas are written as in the US English version of Excel** (`SUMIFS`, comma separator, decimal point). If one day you open a workbook on an Excel set to another language, section 2.1.10 shows what changes, with a table of the French names as an example.
> - **The "screenshots" are mock-ups drawn** with a plotting program: they show what you will see on screen, with values that were really computed, but they are **not captures of Excel**. Menus, labels and icons vary with the **version** of Excel and its **language**: treat our descriptions of menus as landmarks, **to be checked** on your own computer.
> - **What could not be run**: real pivot tables, Power Query, Power Pivot and the DAX language, VBA, Office Scripts, Google Sheets and Data Studio (formerly Looker Studio). These blocks are marked "not run"; whenever possible, the same result is **recomputed with pandas or SQL** so that you can check what the tool should give.

## The path of this chapter

| Section | Question | Main idea |
|---|---|---|
| 2.1 | How do we calculate, look up and clean with formulas? | References, conditional functions, lookups, dates, text, errors |
| 2.2 | How do we summarize 30,000 rows in one table? | The pivot table, and why it must be cross-checked |
| 2.3 | How do we import and clean a messy export? | Power Query: recorded steps that can be replayed |
| 2.4 | How do we avoid mistakes? | Structure, clean data, controls, famous errors |
| ➕ 2.5 | What can Excel do beyond the spreadsheet? | Data model, DAX, macros, and when to move to SQL or Python |
| ➕ 2.6 | And in the cloud? | Google Sheets, Data Studio, equivalences |

## The data of the chapter

> 📦 **Simulated data.** All the files are **simulated** (fixed seeds, generator `build/shop_data_a1.py`): the shop, its customers and its sales do not exist. The simulator's "built-in truth" is documented at the top of the generator; we do not need it here, but it lets us know that the totals are exact.

- **`sales_2025.xlsx`**, the owner's workbook, contains three sheets: `Lines` (one row per item sold in 2025), `Products` (the catalog) and `Customers`.
- **`register_export_raw.csv`** is an export from the cash register of the physical shop, just as the register delivers it: messy, with a title, a total, and European formats (the register was set up with European settings). It is used in section 2.3.
- The other files of the volume (`orders.csv`, `shop.db`...) are used in the following chapters; here we use them to **cross-check** the results.


The owner's workbook has **29,827 rows** of sales, spread over 12,946 orders placed by 3,875 customers, from January 1 to December 31, 2025, for a total amount of **\$1,324,763.72**. The next figure shows what the owner sees when she opens the `Lines` sheet.


![The `Lines` sheet of `sales_2025.xlsx`: one row per item sold, one column per characteristic (columns D, G, K and L are hidden to keep the figure readable). Mock-up drawn with matplotlib, not a capture of Excel.](figures/ch02-workbook.png)

Notice three things already, which every analyst checks when opening an unknown workbook. **A single header row**, with no merged cells. **One row = one observation** (here, one item sold). **Homogeneous columns**: a date column contains only dates, an amount column only amounts. This is the shape that analysis tools expect, and we will come back to it in section 2.4.2. The empty cells in the `promo_code` column are not an error: they mean "no promo code" (25,221 rows out of 29,827).

> 📒 **Practice.** Workbook, chapter 2: application 2.1 (explore and check the workbook).


## 2.1 Formulas and functions

An Excel formula is a **small program** written in a cell: it starts with `=`, it reads other cells, and it displays a result that **updates by itself** when those cells change. This section presents the families of functions an analyst uses every day: aggregating under conditions, deciding, looking up, cleaning text, handling dates, and understanding errors. All the results quoted were computed on the workbook `sales_2025.xlsx` and **cross-checked with pandas**: the next block (hidden in the book) does it once and for all, and we will come back to it only to quote the numbers.


### 2.1.1 Anatomy of a workbook and a formula

A **workbook** (the `.xlsx` file) contains **sheets**; a sheet is a grid of **cells** identified by a letter (the column) and a number (the row): `M2` is the cell in column M, row 2. A **range** is a rectangle of cells: `M2:M29828` is the column of amounts, from row 2 to row 29828. To refer to a cell on another sheet, add a prefix: `Lines!M2`.

A cell contains either a **value** (a number, a text, a date) or a **formula**. To compute the amount of a sales line, the formula is `=J2*K2*(1-L2/100)`: the quantity, times the unit price, times one minus the discount expressed as a percentage. Excel applies the order of operations of arithmetic: first parentheses, then percentages and powers, then multiplications and divisions, then additions and subtractions, then text concatenation (`&`), and finally comparisons (`=`, `<>`, `<`, `>=`...). One surprise: a minus sign in front of a number comes before the power, so `=-2^2` gives 4, not −4. **When in doubt, add parentheses**: they cost nothing and read better.

When you change a cell, Excel **recalculates** all the formulas that depend on it (automatic calculation is the default mode; the `F9` key forces a recalculation in manual mode). This is the strength of a spreadsheet, and also what makes it dangerous: a forgotten change spreads without a sound.

Let us do the calculation for the whole year. If we recompute each line as `quantity × price × (1 − discount)` and add them up, we find a total **slightly different** from the sum of the `amount` column:

```text
=SUM(Lines!M2:M29828)  →  1,324,763.7200
=SUMPRODUCT(Lines!J2:J29828,Lines!K2:K29828,1-Lines!L2:L29828/100)  →  1,324,763.6395
gap: 0.0805 $ over 29,827 lines
```

The gap is **8 cents** over 29,827 lines: the `amount` column is rounded to the cent **line by line** (this is what a cash register does), whereas the recalculation adds up unrounded products. It is not an error, but it is a first lesson in rigor: **a sum of rounded values is not the rounded sum**. We will meet this phenomenon again in section 2.4.5.

> 💡 **Intuition.** A formula does not "contain" its result: it contains a **recipe**. If you copy the recipe to another row, Excel adapts the ingredients to the new row. This is the subject of the next subsection.

### 2.1.2 Relative, absolute and mixed references

When you copy the formula `=J2*K2` from row 2 to row 3, Excel writes `=J3*K3`: the reference is **relative**, it moves with the formula. To keep a reference **in place**, you lock it with dollar signs: `$A$1` is **absolute** (neither the column nor the row changes), `$A1` is **mixed** (the column is locked, the row moves) and `A$1` is mixed the other way around. The `F4` key cycles through these four variants.

| Written as | Copied one row down | Copied one column to the right |
|---|---|---|
| `B2` (relative) | `B3` | `C2` |
| `$B$2` (absolute) | `$B$2` | `$B$2` |
| `$B2` (column locked) | `$B3` | `$B2` |
| `B$2` (row locked) | `B$2` | `C$2` |

Take an example where mixed references are essential: a multiplication table, with the factors 1, 2, 3 in row 1 and in column A. The formula in cell `B2` is `=B$1*$A2`. It locks the **row** of the factor at the top (`B$1`) and the **column** of the factor on the left (`$A2`): copied everywhere, it always multiplies the column header by the row header.


![A multiplication table with a single copied formula: `=B$1*$A2`. Along columns and rows, the headers (highlighted) stay locked. Mock-up drawn with matplotlib, values computed by LibreOffice.](figures/ch02-references.png)

⚠️ **Pitfall.** The most common cause of wrong results in a spreadsheet is a **reference that should have been locked and was not**: for example a discount-rate cell `B1` used in `=J2*B1`, which becomes `=J3*B2` on the next row, and multiplies by an empty cell. Rule: any parameter cell (a rate, a threshold) is referenced with **dollar signs** or, better, by a **name** (next subsection).

> 📒 **Practice.** Workbook, chapter 2: exercise 2.1.

### 2.1.3 Named ranges and Excel tables

Writing `Lines!$M$2:$M$29828` is exact but unreadable, and fragile: if you add a row at the bottom, the range does not extend. Two mechanisms solve the problem.

A **named range** gives a name to a range (*Formulas → Name Manager*, or the Name Box to the left of the formula bar): once column M has been named `Amount`, the formula becomes `=SUM(Amount)`. The name reads like a sentence, and it stays put when the formula is copied.

An **Excel table** (*Insert → Table*, or `Ctrl+T`) turns the data range into an object: it gets a name (here `Sales`), its columns are cited by their header (`Sales[amount]`), and above all **it grows by itself** when you add rows below it. All the formulas, pivot tables and queries that refer to it follow.

```text
=SUM(Lines!M2:M29828)  →  1,324,763.72
=SUM(Amount)  →  1,324,763.72
=SUM(Sales[amount])  →  1,324,763.72
three ways of writing it, one total: True
```

All three give the same total, **\$1,324,763.72**. The difference lies elsewhere: it shows on the day the workbook changes. Excel tables are the first of the good practices in section 2.4.

### 2.1.4 Aggregating under conditions: SUMIFS, COUNTIFS, AVERAGEIFS

Most of an analyst's questions start with "how much ... **for** ...?". Three functions answer them, in their version with multiple conditions (the final `S` marks the plural, "ifs"):

| Question | Function | Syntax |
|---|---|---|
| How many dollars? | `SUMIFS` | `(sum_range, criteria_range1, criteria1, …)` |
| How many rows? | `COUNTIFS` | `(criteria_range1, criteria1, …)` |
| What average? | `AVERAGEIFS` | `(average_range, criteria_range1, criteria1, …)` |

⚠️ The **range to sum comes first** in `SUMIFS`, whereas it comes **last** in the older `SUMIF(range, criteria, sum_range)`. This reversal is a classic source of mistakes.

The criteria are texts or numbers, possibly preceded by an operator written **inside quotation marks**: `"Website"`, `">0"`, `"<>"` (not empty). To compare with a date or a cell, you **concatenate**: `">="&DATE(2025,3,1)`. The wildcards `*` (any sequence of characters) and `?` (one character) work in text criteria.

Here are the answers to some of the owner's questions, computed by LibreOffice:

```text
=SUMIFS(Lines!M2:M29828,Lines!E2:E29828,"Website")  →  617,715.45
=SUMIFS(Lines!M2:M29828,Lines!E2:E29828,"Shop")  →  560,973.91
=SUMIFS(Lines!M2:M29828,Lines!E2:E29828,"Social")  →  146,074.36
=COUNTIFS(Lines!L2:L29828,">0")  →  4,606
=AVERAGEIFS(Lines!M2:M29828,Lines!I2:I29828,"Garden")  →  65.63
=SUMIFS(Lines!M2:M29828,Lines!I2:I29828,"Garden",Lines!C2:C29828,">="&DATE(2025,3,1),
      Lines!C2:C29828,"<"&DATE(2025,4,1))  →  14,788.58
=SUMIF(Lines!H2:H29828,"Candle*",Lines!M2:M29828)  →  36,833.11
=COUNTIFS(Lines!E2:E29828,"Website",Lines!I2:I29828,"Décor",Lines!C2:C29828,
      ">="&DATE(2025,11,1))  →  971
=COUNTIFS(Lines!M2:M29828,">=100")  →  2,482
```

Let us read them: the **Website** channel brought in \$617,715.45, the **Shop** \$560,973.91 and **Social** \$146,074.36 (these three amounts do add up to \$1,324,763.72: this is the first **consistency check** to make, always). Out of 29,827 lines, 4,606 carry a discount; a line in the Garden category averages \$65.63; Garden sales in March 2025 are worth \$14,788.58; the products whose name starts with "Candle", \$36,833.11; the Website has sold 971 lines of Décor items since November 1; and 2,482 lines are worth \$100 or more.

Each of these numbers was cross-checked with pandas (`groupby`, `sum`, `mean`): the largest gap is zero, to the cent. This is the habit to acquire: **a number obtained by two independent paths is a number you can trust**.

#### The pitfalls of conditional aggregation

- **The ranges must have exactly the same size.** If you write `=SUMIFS(M2:M29828, E2:E29818, "Website")` (ten rows fewer for the criterion), Excel returns `#VALUE!`; LibreOffice confirmed it here (`#VALUE!`). This is a good sign: the error is **visible**.
- **A range that is too short, on the contrary, says nothing.** `=SUM(M2:M29028)` forgets the last 800 rows and returns \$1,291,124.89 instead of \$1,324,763.72: **\$33,638.83 gone** without a single message. This is the most common error in real workbooks, and the reason we prefer Excel tables.
- **Criteria are sensitive to details**: `"Website"` does not find `"website "` (with a space at the end). We will see how to clean this up in 2.1.7.
- **Dates must be real dates**: a date stored as text (`"03/11/2025"`) is not compared as a date (2.1.8).

> 📒 **Practice.** Workbook, chapter 2: application 2.2, exercise 2.2.

### 2.1.5 Deciding: IF, IFS, AND, OR, IFERROR

The function `IF(test, value_if_true, value_if_false)` returns one value or another depending on a test. To sort an order value into a size — "small" below \$40, "medium" from \$40 up to \$100, "large" from \$100 — we nest two `IF`s:

```text
=IF(A2>=100, "large", IF(A2>=40, "medium", "small"))
```

The function `IFS` (Excel 2019 and later, **to be checked** for your version) avoids the nesting: `=IFS(A2>=100, "large", A2>=40, "medium", TRUE, "small")`. The last pair, `TRUE, "small"`, acts as the default value: without it, an amount that meets no condition produces `#N/A`.

```text
order value of $12      → small
order value of $45      → medium
order value of $99.90   → medium
order value of $150     → large
IFS on $99.90 → medium | AND(99.90 ≥ 40, 99.90 < 100) → TRUE | OR(12 ≥ 100, 150 ≥ 100) → TRUE
```

The functions `AND(…)`, `OR(…)` and `NOT(…)` combine tests: they return `TRUE` or `FALSE`, and go inside an `IF`. The classic mistake is to write `=IF(40<=A2<100, …)`, which is **not** an interval test in Excel: you need `=IF(AND(A2>=40, A2<100), …)`.

`IFERROR(formula, replacement_value)` replaces any error with a value: `=IFERROR(A6/B6, 0)` returns 0 when the denominator is zero. Use it **sparingly**: it **hides every error**, including those that reveal a real problem (a broken reference, a misspelled name). If you only care about the "not found" error, prefer `IFNA(…)`, which handles `#N/A` alone.

> ⚠️ **Pitfall.** An `IFERROR` that returns 0 turns **missing** data into data **equal to zero**. In an average or a sum, this silently distorts the result. Prefer an explicit message (`"to check"`) or an empty cell, then count the errors.

### 2.1.6 Looking up: VLOOKUP, INDEX+MATCH, XLOOKUP

Almost every analysis crosses two tables: here, the sales lines contain the identifier and name of the product, but its purchase cost is in the `Products` sheet. Retrieving information from a table using a key is called a **lookup** (in databases, a **join**, chapter 3).

**`VLOOKUP(key, table, column_number, FALSE)`** searches for the key in the **first column** of the table and returns the value in column number n. Its fourth argument is the main trap: `FALSE` (or 0) asks for an **exact** match; `TRUE` (or omitted!) asks for an **approximate** match, which assumes the first column is **sorted** and returns the largest value less than or equal to the key.

```text
=VLOOKUP(7,Products!A2:F121,2,FALSE)  →  Cake pan matte
=VLOOKUP(5,Ref!A2:B5,2,FALSE)  →  Frame modern
=VLOOKUP(5,Ref!A2:B5,2,TRUE)  →  #N/A
=VLOOKUP(Ref!G2,Ref!E2:F5,2,FALSE)  →  #N/A
=VLOOKUP(TRIM(Ref!G2),Ref!E2:F5,2,FALSE)  →  3
=VLOOKUP(4,Tiers!A2:B4,2,TRUE)  →  0.05
```

Let us read these results. Key 7 is found exactly (`Cake pan matte`). With an **unsorted** table (identifiers 7, 3, 12, 5), searching for key 5 with an exact match does give `Frame modern`, but **the same search in approximate mode fails** (`#N/A`); in Excel, depending on the order of the data, the result can even be **wrong without any error**: this is why you must **never forget the `FALSE`**. A key typed with one space too many (`"Bowl modern "`) is not found (`#N/A`) until you clean it with `TRIM`. Finally, the approximate match has one **good use**: reading a sorted **scale of tiers**, such as a discount by quantity (1 → 0%, 3 → 5%, 10 → 10%); here, a quantity of 4 gives 5%.

`VLOOKUP` has three other limits: it **only looks to the right** of the key column; the **column number** is hard-coded, so **inserting a column breaks the formula without warning**; and a numeric key (`7`) does not match the same key written as text (`"7"`) in Excel (the error is `#N/A`; LibreOffice, more lenient, converts silently: **the behavior differs**, so we cannot show it here and you should test it in your own Excel).

**`INDEX` and `MATCH`** combine to do better: `MATCH(key, key_column, 0)` returns the **position** of the key, and `INDEX(result_column, position)` returns the value at that position. The result column can be **anywhere** (on the left too), and nothing breaks if you insert a column.

**`XLOOKUP(key, key_column, result_column, if_not_found)`** (Excel 2021 and Microsoft 365, **to be checked** for earlier versions) combines the advantages: exact match by default, built-in replacement value, search in both directions.

```text
=INDEX(Products!B2:B121,MATCH(7,Products!A2:A121,0))  →  Cake pan matte
=XLOOKUP(7,Products!A2:A121,Products!B2:B121,"missing")  →  Cake pan matte
=XLOOKUP(999,Products!A2:A121,Products!B2:B121,"missing")  →  missing
=XLOOKUP("Bowl modern",Products!B2:B121,Products!A2:A121,"missing")  →  3
```

The last line illustrates the "reverse" lookup: finding the identifier (3) of a product from its name, which `VLOOKUP` cannot do.

⚠️ **But beware: a name is not a key.** The lookup above returns identifier **3**, the **first** match, without warning that there are others. Let us check whether the names in the catalog are unique:

```text
catalog: 120 products, 60 distinct names, 120 products whose name is shared
```

The catalog has **120 products but only 60 distinct names**: each name is carried by two products (usually with different prices). A lookup by name therefore returns one of the two, silently. A **lookup key must be unique**: here, the product identifier. We will meet this anomaly again, with its consequences for a join, in section 2.3.5.

#### Enriching the lines: purchase cost and margin

Let us add to each sales line the **unit purchase cost** of the product, with `=XLOOKUP(G2, Products!A:A, Products!E:E)` (the product identifier is in column G), copied over the 29,827 rows in a new column N. We then obtain the year's **margin**: the revenue minus the sum of the quantities multiplied by the unit cost.


![A column added by lookup: the unit purchase cost of each line, retrieved from the `Products` sheet using the product identifier. Extract: only some columns of the sheet are shown. Mock-up drawn with matplotlib, values from the workbook.](figures/ch02-lookup.png)

```text
margin for the year: $639,810.88 (revenue $1,324,763.72)
of which Garden category: $171,875.43
```

The **2025 margin** comes to **\$639,810.88**, of which **\$171,875.43** for the Garden category alone; both numbers are cross-checked with pandas (merge the tables, then sum). The margin is computed here on the selling price as it stands, sales tax included: this simplification, which overstates the margin, is kept throughout the chapter (section 1.5 shows the calculation before tax).

> 📒 **Practice.** Workbook, chapter 2: application 2.3, exercises 2.3 and 2.4.

### 2.1.7 Cleaning text

Real data are dirty: extra spaces, inconsistent capitals, numbers written as text. A few text functions are enough to fix most of it.

| Need | Function | Example (cell `B2` = `" cUSHION rustic  "`) |
|---|---|---|
| Remove extra spaces | `TRIM` | `TRIM(B2)` |
| Standardize case | `UPPER`, `LOWER`, `PROPER` | `PROPER(TRIM(B2))` |
| Extract a piece | `LEFT`, `RIGHT`, `MID` | `LEFT(A2, 1)` |
| Measure, locate | `LEN`, `FIND`, `SEARCH` | `FIND("-", F2)` |
| Replace | `SUBSTITUTE` | `SUBSTITUTE(E2, ",", ".")` |
| Assemble | `CONCAT`, `TEXTJOIN`, operator `&` | `CONCAT(A2, "-", D2)` |
| Convert to a number | `VALUE`, `NUMBERVALUE` | `NUMBERVALUE(E2, ",", ".")` |

```text
=PROPER(TRIM(Text!B2))  →  Cushion Rustic
=LEFT(Text!A2,1)  →  T
=VALUE(RIGHT(Text!A2,LEN(Text!A2)-1))  →  33,133
=LEN(Text!B2)  →  17
=MID(Text!C2,1,3)  →  abc
=CONCAT(Text!A2,"-",Text!D2)  →  T33133-77
=TEXTJOIN(" | ",TRUE,TRIM(Text!B2),TRIM(Text!B3),
      TRIM(Text!B4))  →  cUSHION rustic | cake pan MATTE | Throw NORDIC
=FIND("-",Text!F2)  →  2
=VALUE(Text!E2)  →  #VALUE!
=NUMBERVALUE(Text!E2,",",".")  →  12.50
```

The most common example is the **ticket number** of the register export: `T33133`, a code that starts with a letter. To get the number alone, remove the first character and convert: `=VALUE(RIGHT(A2, LEN(A2)-1))` gives 33,133. Likewise, the item name ` cUSHION rustic  ` becomes `Cushion Rustic` with `PROPER(TRIM(…))`: the leading and trailing spaces disappear, as would double spaces between words, and the case is consistent. `FIND` is case-sensitive and returns `#VALUE!` if the text does not exist; `SEARCH` is not, and accepts wildcards.

⚠️ **Pitfall.** `TRIM` does not remove the **non-breaking space** (code 160) that you get when you copy data from a web page or a PDF. You then need `SUBSTITUTE(A2, CHAR(160), " ")` first. Decimals set another trap: `"12,5"` is the number twelve and a half in a French or German Excel, but in a US Excel, where the decimal separator is the point, it is a text that **does not convert** (the `#VALUE!` above). `NUMBERVALUE` solves the problem: you tell it which character is the decimal separator and which one separates thousands, and it gives 12.50 whatever the settings of the computer. When you exchange files between languages, **test**.

### 2.1.8 Handling dates

For Excel, a date is a **serial number**: the number of days counted from January 1, 1900 (the default system on Windows, in which January 1, 1900 is day 1). January 1, 2025 is **45,658**; the cell displays a date only thanks to its **format**. This choice makes calculations trivial (the difference between two dates is a number of days) but hides two traps: a number may be displayed instead of a date (if the format is "General"), and conversely a number may be displayed as a date.

> 🧪 **A historical legacy.** Excel wrongly treats 1900 as a leap year (to stay compatible with an old spreadsheet program): serial numbers before March 1, 1900 are off by one day. This has no consequence for recent data; keep it in mind if you work with old dates. Macs used to have a different system (starting in 1904): a workbook option still allows it.

| Need | Function | Result |
|---|---|---|
| Extract the year, month, day | `YEAR`, `MONTH`, `DAY` | `YEAR` of 11/03/2025 = 2025 |
| Build a date | `DATE(year, month, day)` | `DATE(2025, 1, 1)` = 45,658 |
| Last day of the month | `EOMONTH(date, 0)` | from 02/10/2025: 02/28/2025 |
| Shift by n months | `EDATE(date, n)` | from 01/31/2025, `n` = 1: 02/28/2025 |
| Day of the week | `WEEKDAY(date, 2)` | Monday = 1 |
| Gap | `DATEDIF(start, end, "M")` | full months elapsed |
| Working days | `NETWORKDAYS(start, end, holidays)` | excludes Saturdays and Sundays, and the holidays only if you list them |
| Display | `TEXT(date, "mmmm")` | "March" |

```text
=DATE(2025,1,1)*1  →  45,658
=EOMONTH(DATE(2025,2,10),0)  →  45,716
=EDATE(DATE(2025,1,31),1)  →  45,716
=WEEKDAY(DATE(2025,11,3),2)  →  1
=TEXT(DATE(2025,11,3),"dddd")  →  Monday
=DATEDIF(DATE(2025,1,15),DATE(2025,11,3),"M")  →  9
=DATEDIF(DATE(2025,1,15),DATE(2025,11,3),"D")  →  292
=NETWORKDAYS(DATE(2025,11,3),DATE(2025,11,9))  →  5
=TEXT(DATE(2025,3,15),"mmmm")  →  March
```

The date results are serial numbers, which you format as dates to read them (`EOMONTH` gives 45,716, that is, February 28, 2025); November 3, 2025 is a **Monday** (`WEEKDAY(…, 2)` returns 1), there are **9 full months** and **292 days** between January 15 and November 3, and the week of November 3 to 9 has **5 working days**. The serial numbers are cross-checked with pandas (date differences).

`DATEDIF` comes from an old spreadsheet program: Excel does not suggest it when you type it, and Microsoft's help warns that it can be wrong in some cases. Avoid its `"MD"` argument in particular, whose results are unreliable.

#### Dates as text: the trap of the regional format

When an export writes dates as `03/11/2025`, Excel recognizes them as dates **according to the regional settings of the computer**: month/day/year in the United States; day/month/year in most of Europe. So the string `03/11/2025`, written by a European cash register on **November 3**, silently becomes **March 11** in a US Excel. Worse, `13/11/2025` (November 13) cannot be a US date, since there is no month 13: it stays **text**. The same column then mixes wrong dates and text. If Excel does not convert a cell, a `SUM` of such cells is 0, but `DATEVALUE` converts those that it can read.

```text
sum of two dates stored as text: 0
sum after DATEVALUE (03/11/2025 + 11/03/2025): 91,691 = 45,727 + 45,964
03/11/2025 read with US settings: 45,727 (March 11, 2025)
13/11/2025 read with US settings: #VALUE! (not a date: the cell stays text)
```

Our spreadsheet has US settings: `03/11/2025` gives 45,727, March 11. **Always check** a few known dates (a 25th, a 31st: these cannot be months) after an import: it is the fastest test to detect a day/month inversion. To read a European file correctly, import it with its own regional settings (section 2.3.2).

⚠️ **Pitfall.** The format codes in `TEXT` depend on the **language**: in English, the year is written `yyyy` and the day `dddd`; in French, `aaaa` and `jjjj`. A workbook shared between a US computer and a French one may therefore display `#VALUE!` or an unexpected format. In this book, we use the code that is valid in both languages (`mmmm` for the month) whenever we can.

> 📒 **Practice.** Workbook, chapter 2: application 2.4, exercise 2.5.

### 2.1.9 Formulas with several results: FILTER, SORT, UNIQUE, LET

In Excel 2021 and Microsoft 365, some functions return **several values** that *spill* into the neighboring cells: `UNIQUE(range)` lists the distinct values, `SORT(range)` puts them in order, `FILTER(range, condition)` extracts the rows that meet a condition, `SEQUENCE(n)` generates a series of numbers. Before these functions, you needed tricks (array formulas, `Ctrl+Shift+Enter`). Microsoft 365 also has `GROUPBY` and `PIVOTBY`, which build a whole summary table with one formula; the next section does it with a pivot table, which exists in every version.

The function `LET` gives a **name** to an intermediate result inside a formula, which makes it readable and avoids computing the same thing twice: `=LET(total, SUM(Amount), n, COUNTA(A:A)-1, total/n)` computes the average amount per line.

```text
=COUNTA(UNIQUE(Lines!I2:I29828))  →  6
=SUM(FILTER(Lines!M2:M29828,Lines!E2:E29828="Website"))  →  617,715.45
=LET(a,SUM(Lines!M2:M29828),b,COUNTA(Lines!A2:A29828),ROUND(a/b,2))  →  44.41
```

The single-value results were checked: there are **6 distinct categories**, the total of the **Website** lines is \$617,715.45 (the same as `SUMIFS`, found by another path), and the **average amount of a line** is **\$44.41**. However, **the spill itself** (the list displayed over several cells) cannot be checked with our tool: we cross-checked it with pandas (`unique`, `sort_values`, Boolean filter), which gives the same rows. These functions are missing from old versions of Excel: a workbook that uses them **does not recalculate** on the computer of a colleague who has one (⚠️ to be checked before sharing).

### 2.1.10 Errors, and Excel in another language

Excel signals an impossible formula with an error code starting with `#`. Recognizing them will save you a great deal of time.

```text
=1/0  →  #DIV/0!
=VLOOKUP("zz",Products!A2:B121,2,FALSE)  →  #N/A
="a"+1  →  #VALUE!
=INDEX(Products!A:A,2000000)  →  #REF!
=UNKNOWNNAME(1)  →  #NAME?
=IFERROR(1/0,"n/a")  →  n/a
```

| Code | Meaning | Typical cause |
|---|---|---|
| `#DIV/0!` | division by zero | empty or zero denominator |
| `#N/A` | value not available | lookup with no result |
| `#VALUE!` | wrong type of argument | text instead of a number, ranges of different sizes |
| `#REF!` | invalid reference | deleted row or column, `INDEX` outside the range |
| `#NAME?` | unknown name | typo in a function or a name |
| `#NUM!` | impossible numerical value | square root of a negative number |
| `#NULL!` | empty intersection | space used instead of `,` or `:` |
| `#SPILL!` | result that spills onto occupied cells | blocked formula with several results |
| `#####` | column too narrow | not a calculation error: widen the column |

The block above produced five of these errors with LibreOffice (division by zero, lookup with no result, text plus a number, reference outside the range, unknown name): `#DIV/0!`, `#N/A`, `#VALUE!`, `#REF!` and `#NAME?`. One known **difference**: the square root of a negative number returns `#NUM!` in Excel and `#VALUE!` in LibreOffice; the list above follows Excel and could not be entirely checked. The codes are translated too: a French Excel displays `#NOM?` for `#NAME?` and `#VALEUR!` for `#VALUE!`.

To **find** the errors in a workbook: `ISERROR(cell)` returns `TRUE` or `FALSE`; the count `=SUMPRODUCT(--ISERROR(range))` gives the number of errors in a range; the *Formula Auditing* tools (*Formulas* tab) trace the precedents of a cell. A clean workbook displays **no errors**: an `#N/A` left in place is an alarm that someone has switched off.

#### If your Excel speaks another language

An `.xlsx` file stores the **English names** of the functions and the `,` separator; Excel displays them in the user's language. The file you send therefore opens correctly on a French or a Spanish computer, but a formula copied from a web page or an email does not: in a French Excel, the separator is `;`, the decimal is a comma, and the functions have French names. `=SUMIFS(M2:M9,E2:E9,"Website")` becomes `=SOMME.SI.ENS(M2:M9;E2:E9;"Website")`. Here, as an example, are the French equivalents of the functions of this chapter.

| English | French | English | French |
|---|---|---|---|
| `SUM`, `SUMIFS`, `SUMIF` | `SOMME`, `SOMME.SI.ENS`, `SOMME.SI` | `LEFT`, `RIGHT`, `MID` | `GAUCHE`, `DROITE`, `STXT` |
| `COUNTIFS`, `COUNTBLANK` | `NB.SI.ENS`, `NB.VIDE` | `TRIM`, `PROPER`, `LEN` | `SUPPRESPACE`, `NOMPROPRE`, `NBCAR` |
| `AVERAGEIFS` | `MOYENNE.SI.ENS` | `FIND`, `SUBSTITUTE`, `VALUE` | `TROUVE`, `SUBSTITUE`, `CNUM` |
| `IF`, `IFS`, `IFERROR` | `SI`, `SI.CONDITIONS`, `SIERREUR` | `CONCAT`, `TEXTJOIN`, `TEXT` | `CONCAT`, `JOINDRE.TEXTE`, `TEXTE` |
| `AND`, `OR`, `NOT` | `ET`, `OU`, `NON` | `YEAR`, `MONTH`, `EOMONTH` | `ANNEE`, `MOIS`, `FIN.MOIS` |
| `VLOOKUP`, `XLOOKUP` | `RECHERCHEV`, `RECHERCHEX` | `EDATE`, `WEEKDAY`, `NETWORKDAYS` | `MOIS.DECALER`, `JOURSEM`, `NB.JOURS.OUVRES` |
| `INDEX`, `MATCH` | `INDEX`, `EQUIV` | `FILTER`, `SORT`, `UNIQUE` | `FILTRE`, `TRIER`, `UNIQUE` |
| `SUMPRODUCT`, `LET` | `SOMMEPROD`, `LET` | `TRUE`, `FALSE` | `VRAI`, `FAUX` |

> ✅ **Key takeaways.**
> - A formula is a **recipe**: relative references move, absolute references (`$`) and **names** stay put; an Excel table **grows** by itself.
> - `SUMIFS`: the range to sum **comes first**; the ranges must have **the same size**; a range that is too short signals **nothing**.
> - `VLOOKUP`: always `FALSE` for an exact match; it looks to the right and breaks if you insert a column; prefer `INDEX+MATCH` or `XLOOKUP`.
> - `IFERROR` hides **every** error: use it sparingly.
> - A date is a **serial number**; check the day/month order after an import.
> - **Every important number is cross-checked by a second path** (here pandas): on the workbook, 29,827 lines, \$1,324,763.72, a zero gap on all the formulas checked.

> 📒 **Practice.** Workbook, chapter 2: applications 2.2 to 2.4, exercises 2.1 to 2.5.


## 2.2 Pivot tables and pivot charts

The **pivot table** (Excel writes *PivotTable*) is Excel's most powerful tool for an analyst: it summarizes thousands of rows in a table of a few rows and columns, **without writing a single formula**, and it can be rearranged in two clicks of the mouse. It is what answers the owner's question: "by category and by month, what did we sell?". This section explains how it reasons, how to build it, and above all how **not to take what it displays on trust**.

> ⚠️ **What is checked, and what is not.** The pivot table is an object specific to Excel, which our checking tool cannot build. For each pivot table in this section, we therefore give **three things**: a description of the steps, the **result the pivot table should display** (computed in pandas with `pivot_table`), and a **cross-check with `SUMIFS` formulas** computed by LibreOffice. If your pivot table displays something else, the pivot table (or its source) is at fault.


### 2.2.1 The principle: rows, columns, values, filters

A pivot table takes a **data table** (one row per observation, one column per variable) and groups it according to **four areas** that you fill by dragging fields:

- **Rows**: the fields whose distinct values each become a row of the table (for example `category`);
- **Columns**: the fields whose distinct values each become a column (for example `channel`);
- **Values**: the field to aggregate (for example `amount`) and the **way** to aggregate it: sum, count, average, minimum, maximum...;
- **Filters**: fields that restrict the rows taken into account (for example `promo_code`), without appearing in the table.

For each combination (row, column), the pivot table takes the rows of the data that have these values and applies the aggregation to them. This is exactly the operation that `SUMIFS` performs cell by cell; the pivot table does it **for all the cells at once**.


![The field pane of a pivot table: you drag the fields of the data into the four areas. Diagram drawn with matplotlib, not a capture of Excel (the labels vary with the version and the language).](figures/ch02-pivot-fields.png)

#### A pivot table by hand on eight rows

Take eight sales lines (category, channel, amount):

| # | Category | Channel | Amount |
|---|---|---|---|
| 1 | Cookware | Shop | 40 |
| 2 | Cookware | Website | 25 |
| 3 | Garden | Shop | 80 |
| 4 | Garden | Website | 60 |
| 5 | Cookware | Shop | 10 |
| 6 | Garden | Website | 30 |
| 7 | Cookware | Website | 15 |
| 8 | Garden | Shop | 20 |

With `category` in rows, `channel` in columns and the **sum** of the amount in values, each cell groups the rows concerned: Cookware × Shop = 40 + 10 = 50; Cookware × Website = 25 + 15 = 40; Garden × Shop = 80 + 20 = 100; Garden × Website = 60 + 30 = 90. The row and column totals are obtained by adding (Cookware = 90, Garden = 190, Shop = 150, Website = 130), and the grand total is **280**, which must equal the sum of the eight amounts: 40 + 25 + 80 + 60 + 10 + 30 + 15 + 20 = 280. This **control** (total of the pivot table = total of the source) is the most important one in the whole section.

### 2.2.2 Building a pivot table step by step

On the owner's workbook, here is the procedure (menu names vary with the version: **to be checked** on your computer):

1. Click a cell in the data; if it is not already an Excel table, press `Ctrl+T` to make it one (this is what will let the pivot table follow the new rows).
2. On the *Insert* tab, click *PivotTable*; choose a **new worksheet** as the destination.
3. In the field pane, drag `category` to *Rows*, `channel` to *Columns* and `amount` to *Values*.
4. By default, Excel displays **Sum of amount** (if the column contains only numbers); clicking the field lets you choose another aggregation and the **format** of the numbers (thousands separator, two decimals).

The expected result, computed by pandas:

```python
pt = L.pivot_table(index="category", columns="channel", values="amount", aggfunc="sum", margins=True, margins_name="Total")
print(pt.round(2).to_string())
```
<!--output-->
```text
channel          Shop     Social    Website       Total
category                                               
Bath         48682.72   13670.69   55157.43   117510.84
Cookware     98565.17   25137.50  109609.91   233312.58
Décor       111898.40   28008.19  118835.74   258742.33
Garden      149067.30   38686.18  166201.16   353954.64
Home        129080.56   34744.95  140788.49   304614.00
Stationery   23679.76    5826.85   27122.72    56629.33
Total       560973.91  146074.36  617715.45  1324763.72
```

The question that matters: **can we trust this table?** Let us cross-check it with 18 `SUMIFS` formulas (one per cell), computed by LibreOffice:

```text
18 SUMIFS cells against the pivot table: largest gap 0.0 $
sum of the 18 cells: 1,324,763.72 | total of the source: 1,324,763.72
```

The 18 cells are identical to the cent, and their sum matches the total of the source, **\$1,324,763.72**. The table is easy to read: Garden is the top category (\$353,954.64), ahead of Home (\$304,614.00) and Décor (\$258,742.33); the Website accounts for \$617,715.45, ahead of the Shop (\$560,973.91).


![The expected pivot table: categories in rows, channels in columns, sum of the amount, grand totals. Mock-up drawn with matplotlib from computed values (not a capture of Excel).](figures/ch02-pivot-table.png)

Finally, notice what the table does not show: **proportions**. Section 2.2.4 comes back to them.

### 2.2.3 Grouping dates: by month, by quarter, by year

The owner wanted a table **by month**. Putting `order_date` in rows produces 365 rows, one per day. Excel (in its recent versions) often groups dates automatically into months, quarters and years; otherwise, right-click a date, then *Group* lets you choose the levels (seconds, minutes, hours, days, **months**, **quarters**, **years**). The dates must be **real dates** (2.1.8): a column that contains text cannot be grouped.

```python
mp = L.assign(month=L["order_date"].dt.to_period("M")).pivot_table(index="month", columns="category", values="amount", aggfunc="sum", margins=True, margins_name="Total")
print(mp.round(0).astype(int).iloc[[0, 1, 5, 6, 10, 11, 12]].to_string())
```
<!--output-->
```text
category    Bath  Cookware   Décor  Garden    Home  Stationery    Total
month                                                                  
2025-01    10816     19475   19653    7455   27648        4132    89179
2025-02     7990     15519   16774    7649   20964        3746    72642
2025-06     6972     14775   13858   48204   19339        3782   106930
2025-07     6597     13837   13555   56711   17619        2902   111221
2025-11    15088     30688   27247   25807   38046        7016   143892
2025-12    17997     33689   60891   18763   44688        7817   183845
Total     117511    233313  258742  353955  304614       56629  1324764
```

The table (an extract: seven rows out of thirteen) tells three stories. The **Garden** category is seasonal: \$7,455 in January, \$56,711 in July, then \$18,763 in December. **Décor** peaks in December (\$60,891, more than double the \$27,247 of November). And the **total** reaches its maximum in December at \$183,845, more than double that of February (\$72,642).

```text
72 SUMIFS cells (6 categories × 12 months) against the pivot table: largest gap 0.0 $
sum of the 72 cells: 1,324,763.72
```

The 72 formulas (one per cell, with date bounds `">="&DATE(…)` and `"<"&DATE(…)`) give the same values as the grouping. If you want a summary by quarter: \$251,609 in the first quarter, \$310,783 in the second, \$314,572 in the third and \$447,800 in the fourth.

```text
by quarter: {1: 251609, 2: 310783, 3: 314572, 4: 447800}
share of the Shop by category: from 41.4 to 43.2 % | of the Website: from 45.9 to 47.9 %
```


![A pivot chart: 2025 revenue by month and by category (stacked). The same table as above, with all twelve months, drawn with matplotlib.](figures/ch02-pivot-chart.png)

A **pivot chart** is simply the chart of a pivot table: it follows its rows, columns and filters, and updates with it. It is a good exploration tool, less good for the final presentation (Volume IV of the series, Visualization and Communication).

> 📒 **Practice.** Workbook, chapter 2: application 2.5, exercise 2.6.

### 2.2.4 Showing proportions, calculating in a pivot table

For a field in the *Values* area, the *Show Values As* menu replaces the amounts with **proportions**: % of grand total, % of column total, % of row total, difference from a previous period, running total... They are computed from the same cells.

```text
% of grand total (Garden × Website): 12.5 %  | Website (column): 46.6 %
% of row total, Garden: {'Shop': 42.1, 'Social': 10.9, 'Website': 47.0}
% of row total, all categories: {'Shop': 42.3, 'Social': 11.0, 'Website': 46.6}
```

This changes everything in the reading. As a **% of grand total**, the Garden × Website cell is worth 12.5%: it is the largest cell, but this number mixes the size of the category with that of the channel. As a **% of row total**, we see that **all the categories are split between channels in roughly the same way** (from 41% to 43% for the Shop, from 46% to 48% for the Website): the channels do not specialize by category. The Website accounts for 46.6% of the total, the Shop 42.3%, Social 11.0%. Which proportion to choose depends on the question asked: **the right proportion is the one whose denominator matches the question**.

#### Calculated fields: beware of the ratio of sums

A **calculated field** adds to the pivot table a column defined by a formula on the other fields (for example `= margin / amount`). But the pivot table **sums first, then calculates**: a calculated field `margin / amount` gives the **ratio of the sums**, not the **average of the ratios** line by line. The two do not coincide:

```text
            average of line rates  ratio of sums
category                                        
Bath                         46.3           45.9
Cookware                     47.6           47.8
Décor                        48.6           49.8
Garden                       49.0           48.6
Home                         48.8           48.2
Stationery                   48.2           47.4
```

For **Décor**, the average margin rate per line is 48.6%; the ratio of sums (what a calculated field computes) is 49.8%. The difference arises because expensive lines have a higher relative margin in this category, and weigh more in the ratio of sums than in the simple average. **Neither is "wrong"**: they answer different questions ("the margin rate of a typical line" or "the margin rate of the category"). You need to know which one you are showing.

Another limit: a calculated field cannot count **distinct values** (the number of different customers, for example). For that you need the Power Pivot data model (section 2.5) or another tool.

### 2.2.5 Slicers, timelines and pitfalls

**Slicers** are filter buttons placed next to the pivot table (one button per channel, for example); the **timeline** is a date slider. They make a pivot table usable by someone who does not know it: this is the simplest way to build a small interactive dashboard.

The most frequent errors with a pivot table do not come from the pivot table, but from its **source**:

- **Do not count on the pivot table to refresh by itself.** If the data change, you must click *Refresh* (`Alt+F5`); last week's pivot table on this week's data is a great classic. You can ask for a refresh when the file is opened. (Microsoft is introducing an automatic refresh in Microsoft 365, for data in the same workbook: **to be checked** in your version.)
- **A source given as a fixed range** does not include the new rows; an **Excel table** (2.1.3) solves the problem.
- **Duplicates inflate the totals silently.** If 500 rows are copied twice in the source, the total goes from \$1,324,763.72 to \$1,345,630.05 (+\$20,866.33) and nobody gets a message. Checking the **number of rows** (29,827 expected) and the **uniqueness** of the line identifier detects them.
- **Empty cells** in the source show up as "(blank)" in the rows and columns, and distort averages if they are mistaken for zeros.
- **Numbers stored as text** do not add up: a pivot table will then display **Count of** instead of **Sum of**, which should alert you.

```text
duplicates: total of the source 1,324,763.72 → with 500 duplicated rows 1,345,630.05 | duplicated rows detected: 500
numbers stored as text (12.5, 30, 7): SUM = 0 | COUNTA = 3 | SUM after VALUE = 49.50
```

The last line reproduces this trap: three values written as text (`12.5`, `30`, `7`) give a sum of **0** and a count of 3; after conversion with `VALUE`, the sum is **49.5**, as it should be. Any zero sum over a column you believed to be filled deserves a look at the **type** of the cells.

> ✅ **Key takeaways.**
> - A pivot table **groups** a data table by fields in rows, columns and filters, and **aggregates** a field of values; each cell is a `SUMIFS`.
> - Always check: **total of the pivot table = total of the source**, and the expected **number of rows**; on our data, 18 cells and 72 cells cross-checked, zero gap, total \$1,324,763.72.
> - A **proportion** only makes sense with the right denominator; a **calculated field** gives a ratio of sums, not an average of ratios.
> - The pitfalls come from the **source**: forgotten refresh, fixed range, duplicates, blanks, numbers stored as text.

> 📒 **Practice.** Workbook, chapter 2: application 2.5, exercises 2.6 and 2.7.


## 2.3 Power Query for importing and transforming data

Every Monday, the owner receives the register export, opens it, deletes the title rows by hand, removes the total row, fixes the capitals, converts the commas into points... then starts all over again the following week. **Power Query** is the Excel tool that replaces these gestures with a **recorded recipe**: you build it once, and replay it in one click on each new export. This section explains its principle, shows the recipe on the register export, and checks each step with pandas.

> ⚠️ **What is checked, and what is not.** Power Query is a component of Excel (and of Power BI) that we could not run. The **scripts in the M language** in this section are therefore **not run** and their syntax is **to be checked** in your version. However, **each step is reproduced in pandas** on the real file `register_export_raw.csv`, with the number of rows at each step and a final control: these are the results your query should give.

### 2.3.1 The idea: a recipe of recorded steps

Power Query (*Data → Get Data*) opens an editor in which each transformation (removing rows, changing a type, splitting a column, merging two tables...) becomes an **applied step**, listed in a pane on the right. The set of steps is the **query**. Three properties set it apart from cleaning by hand:

- **it can be replayed**: on the next file, one click on *Refresh* redoes all the steps in the same order;
- **it can be read**: the steps have names, and you can see where a piece of data changed; the query is also a **document** of the processing (section 2.4);
- **it does not touch the source**: the original file stays intact, and the result is loaded into a sheet or into the data model.

Behind the interface, each step is a line of code in a functional language called **M**. You can ignore it at first (you click), and read it later to understand or correct a query.


### 2.3.2 Importing: formats, encoding, regional settings

Power Query can read Excel workbooks, text and CSV files, **entire folders** (all the files in a directory, stacked), databases, and web pages. For a text file, **three settings** decide everything, and this is where most import errors are born:

- the **delimiter** (comma, semicolon, tab): our export uses the semicolon because, with the register's European settings, the comma is the decimal separator;
- the **encoding**: old Windows exports are in `cp1252` (ANSI), modern files in UTF-8;
- the **regional settings** (*locale*): they define the decimal comma (`52,43`) and the order of dates (`03/11/2025` = day/month/year).

Let us look at the file as the register delivers it. We read it **without interpreting anything**: everything as text, without a header, keeping the blank rows.

```python
raw = pd.read_csv("data/register_export_raw.csv", sep=";", encoding="cp1252", header=None, dtype=str, skip_blank_lines=False)
print(raw.shape)
print(raw.iloc[:6, :4].fillna("").to_string(header=False))
```
<!--output-->
```text
(289, 8)
0            Register export - Shop                               
1  Period: 03/11/2025 to 09/11/2025                               
2                                                                 
3                        Ticket no.        Date   Time        Item
4                            T33133  03/11/2025  09:00  BOX RUSTIC
5                            T33137  03/11/2025  10:35  Rug nordic
```

The file has **289 rows** and 8 columns. We see a **title**, a **period** row, an **empty** row, then the real header (`Ticket no.`, `Date`, …) on the fourth row. An automatic import, which assumed a header on the first row, would put this title in the column names and turn every column into **text**.

```text
unreadable characters if we decode as UTF-8 instead of cp1252: 80
dates 03/11/2025 read the American way: ['March 11, 2025', 'March 11, 2025', 'March 11, 2025']
```

Two import errors illustrate the settings. With the **wrong encoding**, 80 accented characters are unreadable (`é` becomes `�`): a `Décor` no longer matches anything. With the **wrong regional settings**, November 3 (`03/11/2025`) is read as **March 11**, and this is what a US computer does by default. Since every date in this week has a day below 10 and the month 11, **all** the rows would be shifted by several months, without the slightest error message.

### 2.3.3 The cleaning steps, one by one

Here is the recipe for the register export. For each step, we give the Power Query operation (its name in the interface, **to be checked** for your version) and the pandas equivalent, with the **number of rows** after the step.

| # | Power Query step | pandas equivalent | Rows after |
|---|--------------------------|-------------------------------|---------|
| 1 | Remove Top Rows (3) | `.iloc[3:]` | 286 |
| 2 | Use First Row as Headers | `.columns = …` | 285 |
| 3 | Remove the repeated header rows (filter `Ticket no.` ≠ `Ticket no.`) | `[t["Ticket no."] != "Ticket no."]` | 281 |
| 4 | Remove the total row (filter out the empty `Qty`) | `[t["Qty"].notna()]` | 280 |
| 5 | Change Type, Using Locale (a locale with decimal commas and day-first dates, such as `fr-FR`) | `to_datetime(format=…)`, `astype` | 280 |
| 6 | Clean the text (spaces, capitals) | `.str.strip().str.capitalize()` | 280 |
| 7 | Add a column: corrected amount | `fillna(Qty × Price)` | 280 |

```python
t = raw.iloc[3:].reset_index(drop=True)
t.columns = t.iloc[0]; t = t.iloc[1:].reset_index(drop=True)
n_after_header = len(t)
t = t[t["Ticket no."] != "Ticket no."]; n_no_repeats = len(t)
t = t[t["Qty"].notna()].copy(); n_no_total = len(t)
print(len(raw), "→", n_after_header, "→", n_no_repeats, "→", n_no_total, "rows")
```
<!--output-->
```text
289 → 285 → 281 → 280 rows
```

We go from 289 rows to **280 sales rows**, by removing three rows at the top, the real header, four repeated headers (the export reproduced them on each "page") and one total row. The total row is precious: we keep it aside, and it will serve as a **control total**.

Next come the types and the text:

```python
for c in ["Unit price", "Amount"]:
    t[c] = t[c].str.replace(",", ".").astype(float)          # decimal comma -> point
t["Qty"] = t["Qty"].astype(int)
t["Date"] = pd.to_datetime(t["Date"], format="%d/%m/%Y")
t["Item"] = t["Item"].str.strip().str.capitalize()           # "BOX RUSTIC" -> "Box rustic"
t["Category"] = t["Category"].str.strip().str.capitalize()   # "home" -> "Home"
print(t["Category"].value_counts().to_dict())
print("missing amounts:", int(t["Amount"].isna().sum()))
```
<!--output-->
```text
{'Décor': 68, 'Home': 52, 'Cookware': 50, 'Stationery': 40, 'Bath': 38, 'Garden': 32}
missing amounts: 8
```

Two choices deserve attention. First the **case**: Power Query's "Capitalize Each Word" function (`Text.Proper`) would give `Bath Oil Matte` and `Bowl Modern`, which no longer match the catalog (`Bath oil matte`, `Bowl modern`); the right transformation is **one initial capital, the rest in lowercase** (`Text.Upper` of the first character, `Text.Lower` of the rest). Then the **8 missing amounts**: what should we put there?

#### Filling in the missing amounts, and checking ourselves

A natural solution is to recompute `Qty × Unit price`. But the total row of the file lets us **check** this repair: it announces \$11,561.47.

```text
total announced by the export: 11,561.47 | sum after repair: 11,564.09 | gap: 2.62
```

The repaired sum is **\$11,564.09** against **\$11,561.47**: a gap of **\$2.62**. The repair is therefore **a little too generous**: one of the eight rows had a **discount** (a 5% promo code on a \$52.43 box), and `Qty × Price` ignores it. We know this because we have the source; the control itself does not say *which* row is wrong, but it **proves** that there is a gap, something a silent repair would never have revealed. Two attitudes are defensible: report the gap and leave an "estimated amount" flag in a column, or go and find the discount in the source (here, the orders table). **Never repair without checking.**

Here is the complete query in the M language (not run); replace the path with your own, because Power Query requires the complete path of the file.

```text
let
    Source = Csv.Document(File.Contents("C:\data\register_export_raw.csv"), [Delimiter=";", Columns=8, Encoding=1252]),
    NoTitle = Table.Skip(Source, 3),
    Headers = Table.PromoteHeaders(NoTitle, [PromoteAllScalars=true]),
    NoRepeats = Table.SelectRows(Headers, each [#"Ticket no."] <> "Ticket no."),
    NoTotal = Table.SelectRows(NoRepeats, each [Qty] <> null and [Qty] <> ""),
    Types = Table.TransformColumnTypes(NoTotal, {{"Date", type date}, {"Qty", Int64.Type},
             {"Unit price", type number}, {"Amount", type number}}, "fr-FR"),
    CleanText = Table.TransformColumns(Types, {{"Item", each Text.Upper(Text.Start(Text.Trim(_), 1)) & Text.Lower(Text.Middle(Text.Trim(_), 1))},
             {"Category", each Text.Upper(Text.Start(Text.Trim(_), 1)) & Text.Lower(Text.Middle(Text.Trim(_), 1))}}),
    Corrected = Table.AddColumn(CleanText, "Corrected amount", each if [Amount] = null then [Qty] * [Unit price] else [Amount], type number)
in
    Corrected
```

*Syntax to be checked in your version of Power Query, in particular the column names between `#"…"` and the treatment of the empty `Qty` column.*


![The Power Query editor: on one side the applied steps (each of which can be replayed), on the other the preview of the result. Diagram drawn with matplotlib, with the real values of the export, not a screenshot.](figures/ch02-power-query.png)

> 📒 **Practice.** Workbook, chapter 2: application 2.6, exercise 2.8.

### 2.3.4 Splitting, merging columns, unpivoting

Three transformations of shape come back again and again.

**Splitting a column.** The ticket number `T33133` mixes a letter and a number. *Split Column → By Number of Characters* gives `T` and `33133`, which pandas does with `t["Ticket no."].str[0]` and `.str[1:]`. You can also split `First Last` by delimiter (the space), or an address by comma.

**Merging columns.** The reverse: `Date` and `Time` (two text columns) become a single timestamp that can be used for sorting or grouping.

**Unpivoting.** Many reporting tables are **wide**: one row per category, one column per month. For a pivot table, a chart or a join, you need the **long** format: one row per pair (category, month). The *Unpivot Columns* operation makes this change; the reverse is *Pivot Column*. Take the wide table of 2025 revenue by category and by month: 6 rows and 12 month columns.

```python
wide = L.assign(month=L["order_date"].dt.to_period("M").astype(str)).pivot_table(index="category", columns="month", values="amount", aggfunc="sum")
long = wide.reset_index().melt(id_vars="category", var_name="month", value_name="amount")
print(wide.shape, "→", long.shape, "| total preserved:", round(long["amount"].sum(), 2))
```
<!--output-->
```text
(6, 12) → (72, 3) | total preserved: 1324763.72
```

The 6 × 12 cells become **72 rows**, and the total (\$1,324,763.72) is **preserved**: this is the control for any reshaping. The long format is the one analysis tools expect (chapter 4 of this volume): one column per variable, one row per observation.

### 2.3.5 Merging and appending queries

**Appending** queries stacks tables with the same structure: the exports of each week of the year, for example. With the **From Folder** option, Power Query reads all the files in a directory and stacks them: dropping next week's file into the folder is enough, and one click on *Refresh* updates everything. The files must have **the same column names**, because Power Query matches columns by name, not by position. If a column has been renamed in one file, the query fails as soon as a step mentions that column, which is **a good sign** (the error is visible); but if no step mentions it, the column may silently disappear or be half filled with `null` values: after stacking, count the rows and the empty cells.

**Merging** queries is a **join**: each row of one table receives columns from another, using a common key. Power Query's join types have their equivalents in pandas and SQL (chapter 3):

| Power Query | pandas | What we keep |
|---|---|---|
| Left Outer | `how="left"` | all the rows of the left table |
| Inner | `how="inner"` | only the rows that have a match |
| Left Anti | `how="left"` then filter on the missing values | the rows **without** a match |

Let us attach to the register export the **purchase cost** from the catalog, to compute the week's margin. The export does not contain the product identifier, only the **item name**: the join key will be the name.

```python
key = lambda s: s.str.lower()
prod = P.assign(key=key(P["product_name"]))
t["key"] = key(t["Item"])
m1 = t.merge(prod[["key", "purchase_cost"]], on="key", how="left")
print(len(t), "rows before,", len(m1), "after the join on the name alone | total", T.fmt(m1["Corrected amount"].sum()))
```
<!--output-->
```text
280 rows before, 560 after the join on the name alone | total 23,128.18
```

**The number of rows has doubled** (280 → 560) and so has the total (\$23,128.18 instead of \$11,564.09): the item name **is not a key**. The catalog has 120 products but only **60 distinct names**: each name refers to two products, usually at different prices. The join attaches each sales row to **each** of the two products, and nobody gets an error message. This is the most costly merge error: **always check the number of rows before and after a join**.

To remove the ambiguity, let us add the **price** to the key: the register price in November 2025 is the catalog price plus 3% (the increase of January 1, 2025, rounded to the cent).

```python
prod["register_price"] = (prod["selling_price"] * 1.03).round(2)
m2 = t.merge(prod[["key", "register_price", "purchase_cost"]], left_on=["key", "Unit price"], right_on=["key", "register_price"], how="left")
print(len(t), "→", len(m2), "rows | without a match:", int(m2["register_price"].isna().sum()))
catalog_dups = prod[prod.duplicated(["key", "register_price"], keep=False)][["product_id", "product_name", "selling_price", "purchase_cost"]]
print(catalog_dups.to_string(index=False))
```
<!--output-->
```text
280 → 285 rows | without a match: 0
 product_id  product_name  selling_price  purchase_cost
         62 Notepad matte            2.9           1.53
         72 Notepad matte            2.9           1.53
```

The result has 285 rows where 280 are expected: **five rows are still duplicated**, because the catalog itself contains **two identical products** (`Notepad matte`, identifiers 62 and 72, same price, same cost). This is an anomaly of the **catalog**, to be reported to its owner; in the meantime, we **remove the duplicates from the catalog** before merging (Power Query's *Remove Duplicates* step).

```text
after removing the catalog duplicates: 280 rows | without a match: 0
margin for the week: $5,715.57 on $11,564.09 of sales
cross-check with the database: lines 280 | amount 11,561.47 | control total of the file 11,561.47
```

After the duplicates are removed, the join does return **280 rows**, all matched. The margin for the week is **\$5,715.57** on \$11,564.09 of sales (with the repaired amount); and the cross-check with the sales database confirms the **control total**: 280 lines, \$11,561.47, exactly the value of the export's total row. The \$2.62 repair gap is therefore indeed the discount (5% of \$52.43) that `Qty × Price` ignored.

Here is the merge in the M language (not run); `Catalog` is a query on the `Products` sheet, to which a `RegisterPrice` column has been added:

```text
Merged = Table.NestedJoin(Corrected, {"Item", "Unit price"}, Catalog, {"product_name", "RegisterPrice"}, "Cat", JoinKind.LeftOuter),
Columns = Table.ExpandTableColumn(Merged, "Cat", {"purchase_cost"})
```

### 2.3.6 Power Query, formulas or Python?

| | Excel formulas | Power Query | Python / SQL |
|---|---|---|---|
| Strength | immediate, visible | replayable without code | very large volumes, reproducible, version control |
| Weakness | hard to replay cleanly | specific to the Microsoft ecosystem | requires learning a language |
| Choose it for | one-off calculations, small tables | **recurring import and cleaning of files** | heavy processing, or work to share within a team |

> 🧭 **In practice.** If you do the same file manipulation twice, **make it a query**. If the file exceeds a million rows, or if the processing has to run with nobody there, move to SQL or Python (chapters 3 and 4).

> ✅ **Key takeaways.**
> - A Power Query query is a **list of replayable steps**; it does not modify the source.
> - Three import settings decide everything: **delimiter, encoding, regional settings** (on our export: 80 unreadable characters with the wrong encoding; all the dates shifted with the wrong settings).
> - **Count the rows at each step** (289 → 280 on the export) and **check a total** (\$11,561.47): the \$2.62 gap revealed that the repair ignored a discount.
> - A join on a **non-unique** key multiplies the rows (280 → 560) without any error: check that the keys are unique and count the rows before and after.
> - Unpivoting preserves the total (72 rows, \$1,324,763.72): reshaping is checked like everything else.

> 📒 **Practice.** Workbook, chapter 2: application 2.6, exercises 2.8 and 2.9.


## 2.4 Good spreadsheet practices

A workbook is not just a calculation: it is a **document that someone else will open**, often months later, and often the person who wrote it and no longer remembers anything. Spreadsheet errors almost never come from a misunderstood formula; they come from a **structure** that hides them. This section gathers the practices that make a workbook **readable, verifiable and durable**.


### 2.4.1 A layered structure

The golden rule is to **separate what goes in, what is calculated and what is shown**. A good workbook has at least four types of sheets:

| Sheet | Content | Rule |
|---|---|---|
| `README` | what the workbook is for, who made it, when, where the data come from, how to refresh it | written **first**, read first |
| `Data` (or several) | one table per sheet, raw or cleaned | **no decorative formatting, no summary formulas** |
| `Calculations` | the formulas and pivot tables that read the data | nothing typed by hand, except the **assumptions** |
| `Presentation` | the numbers and charts meant for the readers | contains only **links** to the calculations |

This separation has three advantages. When the data change (a new week, a new export), you **replace the data sheet** and everything recalculates. When you wonder where a number comes from, you trace it back from the presentation to the calculations, then to the data. And when you give the workbook to someone else, they know **where they may touch** and where they must not.

The opposite is the "all-in-one" workbook: a dashboard that mixes pasted data, intermediate calculations in scattered cells, and retyped numbers. It works on the day it is made, then never again.

### 2.4.2 Clean data: one row, one observation

Analysis tools (pivot tables, Power Query, pandas, SQL) expect **tidy** data:

1. **one row = one observation** (here, one item sold);
2. **one column = one variable**, with **a single type** (only dates, only amounts);
3. **a single header row**, with short names and **no merged cells**;
4. **no rows or columns of totals, titles or blanks** in the middle of the data;
5. **one piece of information per cell** (not "Shop / City A" in the same cell);
6. **categories always written the same way** (a list of allowed values).

Let us compare two ways of presenting the same sales. First the presentation "to be read", which a human likes; then the presentation "to be analyzed".


![To avoid: a title on the first row, a blank row, a total column and, above all, a subtotal row in the middle of the data. Pleasant to read, impossible to analyze. Mock-up drawn with matplotlib.](figures/ch02-untidy.png)

![To do: one header row, one row per item sold, one column per variable, no totals. Mock-up drawn with matplotlib.](figures/ch02-tidy.png)

With the first form, a pivot table would take "Subtotal Q1" for a month, the title row for a header, and the `Total` column for a category. With the second, everything works: you group by whatever you want. When you **receive** data in the first form (this is frequent), putting it back into shape is precisely what Power Query (section 2.3) does.

⚠️ **Two details that matter.** First, **identifiers**: a code such as `007` or `00512` loses its zeros if Excel takes it for a number; store it as **text** (text format *before* typing). Then, **merged cells**: they break sorting, filtering and pivot tables; to center a title over several columns, use the *Center Across Selection* alignment, which merges nothing.

### 2.4.3 Separating assumptions from formulas

A formula that contains a **hard-coded number** is a time bomb: `=B2*1.03` does not say what 1.03 stands for, and nobody thinks of changing it when the rate changes. The rule is simple: **every parameter lives in a labeled cell**, and the formulas refer to it (by an absolute reference or a name, 2.1.2 and 2.1.3).

Let us illustrate it with a simple forecast for 2026. The assumptions are placed in a sheet called `Hyp`: volume +5%, price +3%, purchase cost inflation +2%. Revenue in 2026 is the 2025 figure multiplied by `(1 + volume) × (1 + price)`; the purchase cost is that of 2025 multiplied by `(1 + volume) × (1 + inflation)`; the margin is the difference.

```text
2025 revenue: 1,324,763.72 | 2025 purchase costs: 684,952.84 | 2025 margin: 639,810.88
2026 margin (volume +5%): 699,147.47 | 2026 revenue: 1,432,731.96 | cross-check in Python: 699,147.47
2026 margin if the volume stays stable: 665,854.73
2026 margin compared with 2025: 9.3 % (volume +5%) and 4.1 % (stable volume)
```

Under these assumptions, the margin goes from **\$639,810.88** to **\$699,147.47** (+9.3%); if the volume stays stable, it comes to **\$665,854.73** (+4.1%). **Changing a single cell** (the volume) is enough to go from one to the other: this is called a **sensitivity analysis**, and it is possible only because the assumption is written **in just one place**.

> 🧭 **In practice.** Give the input cells a **color** (for example a pale yellow background) and **only one** color: everything else is calculated and must not be edited. Add a "source" or "comment" column next to each assumption: where does this 3% come from?

### 2.4.4 Checking yourself: validation, conditional formatting, control sheet

You can only fix what you can see. Three Excel tools help to **make errors visible**:

- **data validation** (*Data → Data Validation*) restricts what a cell accepts: a list of values (the three channels), a number between two bounds, a date within the period. Typing `Websit` instead of `Website` is refused at entry rather than detected in a wrong total. One caution: validation controls typing, not pasting; values pasted over the cells get through;
- **conditional formatting** colors the cells that meet a condition (negative values, duplicates, gaps above a threshold);
- a **control sheet** gathers formulas that answer the question "is this workbook intact?".

Here is our control sheet, computed by LibreOffice on the owner's data, then on a copy where **500 rows are counted twice** (a copy-and-paste accident, the error of section 2.2.5). The controls are: number of rows, number of duplicates (rows minus distinct values of the identifier), empty cells in a key column, date range, zero or negative amounts, total, and a verdict that compares the number of rows and the total with their **expected values**.

```text
control                           sound data  with 500 duplicates
number of rows                        29,827               30,327
duplicate identifiers                      0                  500
empty channels                             0                    0
earliest date                     01/01/2025           01/01/2025
latest date                       12/31/2025           12/31/2025
amounts ≤ 0                                0                    0
total of the amounts            1,324,763.72         1,345,630.05
verdict                                   OK                  GAP
```

The sound workbook passes every control (29,827 rows, no duplicates, no missing channel, dates from 01/01/2025 to 12/31/2025, no negative amount, verdict **OK**). The damaged copy is detected immediately: 30,327 rows, **500 duplicates**, a total of \$1,345,630.05 instead of \$1,324,763.72, and a verdict of **GAP**. **The expected values** (29,827 rows, \$1,324,763.72) come from a **source other** than the workbook (for example the accounts, or the database): this is what makes the control useful, because a control that compares the workbook with itself proves nothing.

### 2.4.5 The spreadsheet errors everyone makes

Spectacular spreadsheet errors have simple, recurring **mechanisms**. Recognizing them is worth more than memorizing anecdotes.

**1. Automatic conversion.** Excel interprets what you type or import: `1-2` becomes a date, `007` becomes 7, a name that looks like a date becomes a date. Genetics researchers learned this the hard way: gene names such as `SEPT2` or `MARCH1` were converted into dates in published lists, to the point that the nomenclature committee ended up **renaming** the genes (they are now `SEPTIN2` and `MARCHF1`). To avoid the conversion, import as **text** (Power Query, section 2.3) or set the column to text format **before** pasting; recent versions of Excel also let you turn off some conversions (*File → Options → Data*).

**2. Rounding and precision.** A spreadsheet displays a rounded number but calculates with the full number. Illustrations on our data and on a few famous numbers:

```text
sum of the amounts rounded to one decimal, first 29 rows: 1,281.90 | rounded sum: 1,281.70
ROUND(2.675, 2) in the spreadsheet: 2.68 | round(2.675, 2) in Python: 2.67
(0.1 + 0.2) − 0.3 in the spreadsheet: 0 | in Python: 5.551115123125783e-17
12345678901234567 in the spreadsheet: 12,345,678,901,234,600
```

- **The sum of the rounded values is not the rounded sum**: \$1,281.90 against \$1,281.70 over only 29 rows.
- **Different tools, different rounding**: the spreadsheet rounds 2.675 to 2.68 (the "5 goes up" convention applied to the decimal number), whereas Python gives 2.67, because 2.675 **cannot be represented exactly** in binary (it is stored slightly below); likewise, `(0.1 + 0.2) − 0.3` is 0 in the spreadsheet and 5.55 × 10⁻¹⁷ in Python: the spreadsheet "cleans up" some small residues, which can hide a precision problem.
- **Precision is limited to 15 significant digits**: a 17-digit identifier (`12345678901234567`) loses its last digits (LibreOffice displays 12,345,678,901,234,600 here). **Long identifiers (card numbers, account numbers) must be stored as text.**

For amounts, the rule is to **choose where you round** (at the line? at the total?) and stick to it: a gap of a few cents between two documents is almost always a matter of rounding, not a calculation error.

**3. The forgotten range.** `=SUM(M2:M29028)` forgets the last 800 rows (\$33,638.83 less, section 2.1.4). A much-cited economics paper suffered an error of this type, revealed in 2013: an average whose range left out five countries. Against this: Excel tables, a control of the total.

**4. The limits of the format.** An `.xlsx` file is limited to **1,048,576 rows** and 16,384 columns; the old `.xls` format stopped at **65,536 rows**. In 2020, a public health agency lost track for several days of nearly 16,000 reported cases, because a results file was saved in the old format (according to widely published reports). Data beyond a million rows **have no place in a spreadsheet grid**: database, SQL, Python.

**5. Links and frozen values.** A workbook that reads another workbook through an external link displays the old value if the source file has moved; a "paste special, values" freezes a number that will never update again. Both are legitimate, **provided you document them**.

### 2.4.6 Documenting, protecting, versioning, sharing

**Documenting.** The `README` sheet answers in ten lines: *what is this workbook for? who produced it, when, for whom? what are the data sources and their dates? how do I refresh it? what are the assumptions? what are the known limits?* Cell comments are for exceptions ("value corrected by hand on March 12, see the supplier's email").

**Naming and versioning.** A file is called `sales_2025_v03_2025-12-31.xlsx` rather than `sales_final_really_final.xlsx`: a version number, an ISO date (year-month-day, which sorts correctly in alphabetical order). If the workbook is shared in an online space, the **version history** lets you go back; if the work is important, a **change log** (one more sheet) records who changed what.

**Protecting.** Protecting a sheet or cells locks the formulas and leaves the input cells free: this is a **guardrail against slips**, not a security measure (the passwords that protect a sheet are easy to bypass). For confidential data, access control happens at the level of the **folder or the file**, not the sheet. Workbooks that contain **personal data** (names, addresses, phone numbers of customers) are subject to confidentiality rules, and email is a poor way to circulate them: Volume II devotes a supplementary chapter to this.

**Sharing.** To circulate a number, a **PDF** or a read-only presentation sheet is better than the working file; to exchange data, a **CSV** (simple, universal) is better than a workbook full of formulas and links.

> 🧭 **Checklist for a reliable workbook.**
> 1. A `README` sheet: purpose, author, date, sources, assumptions.
> 2. Data and calculations **separated**; data in an **Excel table**, one row per observation.
> 3. **No hard-coded numbers** in formulas: labeled assumption cells.
> 4. A **control sheet** comparing with an independent source.
> 5. **No errors** displayed (`#N/A`, `#REF!`...), no merged cells.
> 6. A **versioned** and dated file name.

> ✅ **Key takeaways.**
> - Separate what **goes in** (data, assumptions), what is **calculated** and what is **shown**.
> - **Tidy** data (one row, one observation) make every tool work; a table made "for the eye" defeats them.
> - A hard-coded parameter is a future error: one cell, one name, one sensitivity analysis (here: a 2026 margin of \$699,147.47 or \$665,854.73 depending on the volume).
> - **Check**: rows, duplicates, blanks, dates, total compared with an **independent source** (500 duplicates detected, verdict GAP).
> - The famous errors have simple mechanisms: automatic conversion, rounding, forgotten range, limits of the format, links and frozen values.

> 📒 **Practice.** Workbook, chapter 2: application 2.7, exercises 2.10 and 2.11.


## 2.5 ➕ Going further: advanced Excel

> 🧭 **Supplementary section.** It presents what Excel can do beyond the spreadsheet: a linked **data model** (Power Pivot), a language of **measures** (DAX), **automation** (VBA macros, Office Scripts), then it answers the question that ends every Excel course: **when should you leave it?** None of the components in this section could be run on the machine that produced the book: the DAX, VBA and Office Scripts code is **not run** and its syntax is **to be checked**; each time, we give the **expected result**, computed with pandas or SQL.


### 2.5.1 Power Pivot and the data model

A classic pivot table works on **a single table**. But a company's data are spread over several tables: the sales lines (the **facts**, numerous events), the product catalog and the customer list (the **dimensions**, objects described once). Instead of adding columns to the sales table with `XLOOKUP` (2.1.6), Excel lets you **declare relationships** between tables in a **data model** (the component is called *Power Pivot*), then build a pivot table that draws on several tables at once.

A relationship links a column of the fact table to the **key** of a dimension: `Lines[product_id]` to `Products[product_id]`. It is of the **many-to-one** type (many sales lines for one product). For it to work, the key on the "one" side must be **unique**: this is what section 2.3.5 taught us to check (a product's name is not unique, its identifier is).

```text
relationship Lines → Products : unique identifiers in the catalog: True | lines without a known product: 0
relationship Lines → Customers: unique customer identifiers: True | lines without a known customer: 0
sales lines: 29,827 | products: 120 | customers: 6,000
```

Both relationships are **sound**: the identifiers on the "one" side are unique, and no sales line refers to an unknown product or customer (no "orphan" rows). This is the **integrity check** to make before declaring a relationship: Excel refuses a relationship whose key is duplicated on both sides, but orphan rows give no message, and their sales are filed under "(blank)".


![A star-shaped data model: in the center the fact table (`Lines`), around it the dimensions (`Products`, `Customers`, `Calendar`). Each arrow is a relationship (∞ on the fact side, 1 on the dimension side) and shows the direction in which filters travel: from the dimension to the facts. Diagram drawn with matplotlib.](figures/ch02-model.png)

This drawing is called a **star schema**. It has four decisive advantages over a single table with pasted columns: the **catalog is stored only once** (you correct a name or a category in a single place); the model handles **far more rows** than the Excel grid, because it stores them in memory in compressed form; it can **count distinct values** (the number of different customers), which a pivot table's calculated field cannot do (2.2.4); and it prepares the ground for the **measures** of the next subsection. The `Calendar` table is a special dimension: one row per day, with the month, the quarter and the year, indispensable for comparing periods.

### 2.5.2 DAX measures

**DAX** (*Data Analysis Expressions*) is the formula language of the data model. It looks like Excel formulas, but works differently: instead of calculating a cell, you define a **measure**, a calculation that is **re-evaluated in each cell of the pivot table**, according to the filters of that cell. The same measure gives the revenue of the whole year in the grand total and that of a category in the row of that category.

This is the difference from a **calculated column**, which is evaluated **row by row** when it is created (like a column of formulas) and stored. A simple rule: a calculated column is for **describing** a row (the unit cost of a sale); a measure is for **aggregating** (a sum, a ratio, a comparison).

Here are the measures the owner needs, in DAX (not run, syntax to be checked for your version):

```text
Revenue := SUM ( Lines[amount] )
Website Revenue := CALCULATE ( [Revenue], Lines[channel] = "Website" )
Margin := SUMX ( Lines, Lines[amount] - Lines[quantity] * RELATED ( Products[purchase_cost] ) )
Margin % := DIVIDE ( [Margin], [Revenue] )
Distinct Customers := DISTINCTCOUNT ( Lines[customer_id] )
Average Order Value := DIVIDE ( [Revenue], DISTINCTCOUNT ( Lines[order_id] ) )
Revenue LY := CALCULATE ( [Revenue], SAMEPERIODLASTYEAR ( Calendar[date] ) )
Growth := DIVIDE ( [Revenue] - [Revenue LY], [Revenue LY] )
```

A few lines deserve an explanation. `CALCULATE` **modifies the filter context** before evaluating its first expression: `CALCULATE ( [Revenue], Lines[channel] = "Website" )` computes the revenue **as if** the table were filtered on the Website, whatever the cell where you put it. `SUMX` **iterates** over each row of the table, computes an expression (`RELATED` fetches the cost from the `Products` table through the relationship), then adds up: it is the calculation of the margin in section 2.1.6, without the additional column. `DIVIDE` returns a blank result, instead of an error, when the denominator is zero. `SAMEPERIODLASTYEAR` shifts the date context by one year ("LY" stands for *last year*): it is one of the **time intelligence** functions, which require a complete `Calendar` table, without gaps, and of course the sales of both years in the model.

The expected results, computed with pandas on the same workbook (and on all years for the comparison with 2024):

```text
Revenue            : 1,324,763.72
Website Revenue    : 617,715.45
Margin             : 639,810.88
Margin %           : 48.30%
Distinct Customers : 3,875
Average Order Value: 102.33 $ (12,946 orders)
Revenue LY (2024)  : 1,189,461.17
Growth             : 11.38%
```

We read: a revenue of \$1,324,763.72, of which \$617,715.45 on the Website; a margin of \$639,810.88, or **48.30%** of revenue; **3,875** distinct customers; an **average order value of \$102.33** over 12,946 orders; and a **growth of 11.4%** compared with 2024 (\$1,189,461.17). Notice that `Margin %` is a **ratio of sums**, by construction (2.2.4): this is the intended behavior of a measure, and it is what sets it apart from an average of ratios. Each measure then adapts **to the context of the table**: placed in a pivot table by category, `Margin %` gives the rate of each category, with a single definition.

> ⚠️ **Pitfall.** The filter context is the most difficult notion in DAX, and the source of errors: a measure that gives a good result in the total may give a wrong one in a cell, because a filter from another table spreads to it (or does not). **Test each measure on a case you can calculate by hand**, as we did here with pandas.

### 2.5.3 VBA macros and Office Scripts

A **macro** records a series of actions (formatting, copying, sorting...) and replays it on demand. Excel can record it while you work, and translates it into **VBA** code (*Visual Basic for Applications*). A workbook that contains macros must be saved in the `.xlsm` format, which email systems and security policies treat with suspicion, and rightly so: macros can do anything on your computer.

Here is a minimal macro (not run) that refreshes all the data connections, then exports the presentation sheet as a PDF:

```text
Sub PublishReport()
    ThisWorkbook.RefreshAll                         ' refreshes queries and pivot tables
    Application.CalculateUntilAsyncQueriesDone      ' waits for the queries to finish
    Sheets("Presentation").ExportAsFixedFormat Type:=xlTypePDF, _
        Filename:=ThisWorkbook.Path & "\report_" & Format(Date, "yyyy-mm-dd") & ".pdf"
End Sub
```

**Office Scripts** (Excel for the web, and recent desktop versions, with a Microsoft 365 business or education subscription; they can be triggered by Power Automate) play the same role with a different language, TypeScript:

```text
function main(workbook: ExcelScript.Workbook) {
    const sheet = workbook.getWorksheet("Data");
    const range = sheet.getUsedRange();
    console.log("rows:", range.getRowCount());
}
```

The first script (VBA) runs on the computer; the second is stored online and can run without your computer. Remember three principles. **A macro does not replace a formula**: whatever a formula does, it does in a visible way that can be recalculated; a macro does not. **Every macro must be documented**, because nothing in the sheet shows what it does. And **do not trust the macros you receive**: keep them disabled by default.

Microsoft 365 (business subscriptions) also lets you write **Python** in a cell, with `=PY(…)`: the calculation runs on Microsoft's servers, not on your computer, so check what your organization allows before sending it customer data.

### 2.5.4 When to leave Excel: SQL or Python?

Excel is the right tool in many situations, and the wrong one in others. The signals that say "it is time to change tools" are fairly clear:

| Signal | Why Excel struggles | Alternative |
|---|---|---|
| More than a million rows (or more than a few hundred thousand with formulas) | limit of the grid, slowness, huge file | database and SQL (chapter 3) |
| The same operation every week, with several steps | manual gestures, errors | Power Query, or a Python script |
| Several people edit at the same time | version conflicts | shared database, code repository |
| You must be able to **prove** and **replay** the analysis | scattered formulas, no history | versioned script, notebook (chapter 4) |
| Advanced statistical calculations (models, simulations) | limited functions | Python or R |

One last illustration, to **triangulate**: the Website's revenue in 2025, computed three times, with three independent tools (the spreadsheet formula, a SQL query on the database, pandas).

```python
con = sqlite3.connect("data/shop.db")
sql = """SELECT ROUND(SUM(l.amount), 2) FROM order_lines l JOIN orders o ON o.order_id = l.order_id
         WHERE o.channel = 'Website' AND o.order_date >= '2025-01-01'"""
print("SQL:", con.execute(sql).fetchone()[0])
print("pandas:", round(L.loc[L["channel"] == "Website", "amount"].sum(), 2))
```
<!--output-->
```text
SQL: 617715.45
pandas: 617715.45
```

Both give **\$617,715.45**, exactly the result of `SUMIFS` in section 2.1.4. Three tools, a single number: this is what makes it trustworthy. The next chapter teaches you to write this SQL query from scratch.

> ✅ **Key takeaways.**
> - A **data model** links tables through keys that are **unique** on the "one" side; check the integrity (unique keys, no orphan rows) before declaring a relationship.
> - A **DAX measure** is evaluated in each cell according to its filter context; a calculated column is evaluated row by row. `CALCULATE` modifies the context; a ratio of measures is a **ratio of sums**.
> - A **macro** automates but cannot be read like a formula: document it, and beware of those sent to you.
> - **Change tools** when the data exceed the grid, when the processing must be replayed with nobody there, or when you must prove it: SQL, Python, Power Query.
> - **Triangulate**: the same number obtained with three tools (here \$617,715.45) is a reliable number.

> 📒 **Practice.** Workbook, chapter 2: application 2.8, exercise 2.12.


## 2.6 ➕ Going further: Google Sheets and Data Studio (formerly Looker Studio)

> 🧭 **Supplementary section.** Many teams work in the cloud rather than in a file: **Google Sheets** for the spreadsheet, **Data Studio** for dashboards (the tool was called Looker Studio from 2022 to 2026, and you will still meet that name). This section presents their spirit, their functions that do not exist in Excel, and the equivalences with what you have learned. **Nothing here could be run** (we have no account and no access to these services): all the examples of formulas are **not run** and to be checked in your environment; we recompute with SQL or pandas the results they should give.


### 2.6.1 Google Sheets: what is similar, what is different

Google Sheets takes up most of Excel's vocabulary: cells, ranges, relative and absolute references, pivot tables, most of the functions of section 2.1 (`SUM`, `SUMIFS`, `IF`, `VLOOKUP`, `XLOOKUP`, `FILTER`, `SORT`, `UNIQUE`...). An Excel workbook can be imported, and a Sheets document exported in `.xlsx` format, with possible differences in the functions specific to each and in the formatting. As in Excel, function names and separators can change with the language and the locale of the document (the details are to be checked in the settings).

The differences that matter for an analyst:

- **Real-time collaboration** is built in: several people edit the same document, with comments, suggestions and version history. This is the great advantage, and the risk (uncontrolled changes: section 2.4).
- **Formulas over a whole column** are written with `ARRAYFORMULA`: `=ARRAYFORMULA(J2:J * K2:K * (1 - L2:L / 100))` applies the calculation to each row without copying the formula.
- **`QUERY`** queries a range with a language close to SQL (see below): it is the most powerful function in Sheets, and it has no direct equivalent in Excel.
- **`IMPORTRANGE`** reads a range from **another** Sheets **document**: `=IMPORTRANGE("address", "Lines!A1:M")`, once access has been granted. Practical, but fragile (the source document can be moved, deleted, or its access withdrawn).
- Other useful functions: `SPLIT` (cut up a text) and `GOOGLEFINANCE` (stock prices), specific to Sheets; `REGEXEXTRACT` (regular expressions) and `IMAGE`, which now also exist in Excel for Microsoft 365.
- **Computing power is limited**: a Sheets document accepts a maximum number of cells (20 million since 2026, 10 million before), and becomes slow well before that. For large volumes, the same conclusion as with Excel applies (2.5.4).
- Automation is done with **Google Apps Script**, a language based on JavaScript, comparable to VBA macros (not run here).

#### QUERY: SQL in a cell

The function `QUERY(data, query, headers)` takes a range and a query written in a small language inspired by SQL. The columns are designated by their **letter** (`Col1`, `Col2`... if the range is a formula). To list the Website's revenue by category, from largest to smallest:

```text
=QUERY(Lines!A1:M, "select I, sum(M) where E = 'Website' group by I order by sum(M) desc label sum(M) 'revenue'", 1)
```

(Not run; `I` is the `category` column, `M` the `amount` column, `E` the `channel` column.) This query is exactly a SQL grouping query: `SELECT`, `WHERE`, `GROUP BY`, `ORDER BY`. We can therefore **check the expected result** in SQL, with SQLite, on the same data.

```python
con = sqlite3.connect(":memory:")
L.to_sql("lines", con, index=False)
req = "SELECT category, ROUND(SUM(amount), 2) AS revenue FROM lines WHERE channel = 'Website' GROUP BY category ORDER BY revenue DESC"
res_sql = pd.read_sql(req, con)
print(res_sql.head(4).to_string(index=False))
```
<!--output-->
```text
category   revenue
  Garden 166201.16
    Home 140788.49
   Décor 118835.74
Cookware 109609.91
```

```text
largest gap between the SQL query and the "Website" column of the pivot table in section 2.2: 0.0
total of the six categories: 617,715.45
```

The SQL query, and therefore the `QUERY` function that mirrors it, puts **Garden first (\$166,201.16)**, ahead of Home (\$140,788.49), Décor (\$118,835.74) and Cookware (\$109,609.91). It matches exactly the "Website" column of the pivot table in section 2.2, and the total of the six categories (\$617,715.45) is the Website's revenue. Learning SQL (chapter 3) is therefore also the best way to learn `QUERY`.

### 2.6.2 Data Studio: dashboards connected to sources

**Data Studio** is an online dashboard tool (its first name; it then became "Looker Studio", and took back its original name in 2026). It does not store your data itself, apart from a cache or an extract: it **connects** to sources (Google Sheets, CSV files, databases, web analytics services...) and displays charts, tables and indicators that update when the source changes. Three notions are enough to get started:

- a **dimension** is a field that describes (category, channel, month); a **metric** is a field that is aggregated (amount, quantity). It is the distinction between "rows and columns" and "values" in a pivot table;
- a **calculated field** is defined by a formula on the fields of the source: `SUM(amount) / COUNT_DISTINCT(order_id)` gives the **average order value**, a ratio of sums (2.2.4), whose expected value we computed in 2.5.2: \$102.33;
- **filters** and **controls** (drop-down list, date selector) let readers explore the dashboard on their own.

The points to watch are those of any dashboard connected to live data. **Freshness**: the dashboard may display cached data (a manual or scheduled refresh may be needed). **Access**: does a person who sees the dashboard see the data of the source? The connection credentials and the permissions have to be set. **Responsibility**: if the source changes (a renamed column), the dashboard breaks, and the reader does not always know it. **Confidentiality**: connecting customers' personal data to an online service requires knowing where they are hosted and who has access to them (Volume II, supplementary chapter on confidentiality). Volume IV of the series (Visualization and Communication) will return to dashboard design.

### 2.6.3 Table of equivalences

This table gathers the operations of the chapter in the four tools you will meet. Use it as a **cheat sheet** when you move from one to another.

| Operation | Excel | Google Sheets | SQL | pandas |
|---|---|---|---|---|
| Conditional sum | `SUMIFS` | `SUMIFS` | `SELECT SUM(…) … WHERE …` | `df.loc[cond, "col"].sum()` |
| Count under a condition | `COUNTIFS` | `COUNTIFS` | `SELECT COUNT(*) … WHERE …` | `(cond).sum()` |
| Lookup | `XLOOKUP` | `XLOOKUP`, `VLOOKUP` | `JOIN` | `merge` |
| Distinct values | `UNIQUE` | `UNIQUE` | `SELECT DISTINCT` | `drop_duplicates`, `unique` |
| Filter | `FILTER` | `FILTER` | `WHERE` | Boolean mask |
| Sort | `SORT` | `SORT` | `ORDER BY` | `sort_values` |
| Group and aggregate | pivot table | pivot table, `QUERY` | `GROUP BY` | `groupby`, `pivot_table` |
| Query in a cell | — | `QUERY` | — | — |
| Split a text | `TEXTSPLIT`, wizard | `SPLIT` | `SUBSTR`, `INSTR` | `str.split` |
| Unpivot | Power Query | formulas (`FLATTEN`, `SPLIT`) | `UNION ALL` | `melt` |
| Calculation over a whole column | copied formula, dynamic arrays | `ARRAYFORMULA` | expression in `SELECT` | vectorization |

> ✅ **Key takeaways.**
> - **Google Sheets** resembles Excel for functions and pivot tables; it stands out for **collaboration**, `QUERY`, `IMPORTRANGE` and `ARRAYFORMULA`. Like Excel, it is not made for large volumes: its limit counts cells, not rows.
> - **`QUERY` is a cousin of SQL**: the expected result is checked with a SQL query (here, \$617,715.45 spread over 6 categories, Garden first).
> - **Data Studio** (formerly Looker Studio) connects dashboards to live sources: think **freshness, access rights, confidentiality**.
> - A **table of equivalences** between Excel, Sheets, SQL and pandas saves you from relearning each time.

> 📒 **Practice.** Workbook, chapter 2: application 2.8, exercise 2.12.


## Chapter 2 summary

You can now:

- **write and read formulas**: relative, absolute and mixed references, named ranges, Excel tables that grow by themselves;
- **aggregate under conditions** (`SUMIFS`, `COUNTIFS`, `AVERAGEIFS`) and **decide** (`IF`, `IFS`, `AND`, `OR`, `IFERROR`, knowing that the last one hides every error);
- **look up** a value in another table (`VLOOKUP` and its pitfalls, `INDEX+MATCH`, `XLOOKUP`), checking that the key is **unique**;
- **clean text** and **handle dates** (serial numbers, `EOMONTH`, `DATEDIF`, working days), and spot a **day/month inversion**;
- **recognize Excel's errors** (`#N/A`, `#REF!`, `#DIV/0!`, `#VALUE!`...) and find your way in an Excel set to another language;
- **build a pivot table**, group dates, show proportions, understand that a calculated field gives a **ratio of sums**, and **cross-check** the table by another path;
- **import and clean a messy export** with Power Query (replayable steps), setting the delimiter, the **encoding** and the **regional settings**, counting the rows at each step and **checking a total**;
- **structure a workbook** (README, data, calculations, presentation), keep **tidy data**, separate the **assumptions** from the formulas, maintain a **control sheet** and recognize the classic spreadsheet errors;
- (optionally) describe a star-shaped **data model**, write **DAX measures**, place **macros** and **Office Scripts**, decide **when to leave Excel**; place **Google Sheets** (`QUERY`, `IMPORTRANGE`, `ARRAYFORMULA`) and **Data Studio** (formerly Looker Studio).

The chapter has put numbers on habits that often remain slogans. All these numbers were **cross-checked with a second tool** (pandas or SQL).

| What we measured | Result |
|---|---|
| The owner's workbook | 29,827 rows, 12,946 orders, 3,875 customers, **\$1,324,763.72** |
| 25 checked formulas (LibreOffice) against pandas | largest gap zero to the cent |
| Row-by-row recalculation against the `amount` column | a gap of **8 cents** (rounding at the line) |
| `SUM` over a range 800 rows too short | **\$33,638.83** gone, no message |
| 2025 gross margin | \$639,810.88 (**48.30%** of revenue) |
| Pivot table: 18 cells (category × channel), 72 cells (category × month) | zero gap against `SUMIFS` |
| 500 rows copied twice | total inflated by **\$20,866.33**, duplicates detected by the controls |
| Register export: 289 raw rows → sales rows | **280** (3 at the top, 1 header, 4 repeated headers, 1 total removed) |
| Repair of the missing amounts against the export's total | a gap of **\$2.62**: an ignored discount |
| Join on the item name (not unique) | 280 rows → **560**, total doubled |
| 2026 margin depending on the volume assumption | \$699,147.47 (+5%) or \$665,854.73 (stable) |
| Website revenue, three tools (formula, SQL, pandas) | **\$617,715.45** everywhere |

The thread running through the chapter fits in one sentence: **a spreadsheet number is reliable only if it can be cross-checked**. Cross-checking takes several forms: a total compared with an independent source, the number of rows before and after each transformation, the same query in two tools, a control sheet. Whatever functions you master, the discipline stays the same.

> ⚠️ **What this chapter could not check.** Excel was not installed: the formulas were computed with LibreOffice, which may differ from Excel (in one case, the square root of a negative number gives `#VALUE!` instead of `#NUM!`, and a numeric key is compared with text more leniently). The format codes of `TEXT` depend on Excel's language. **Real pivot tables**, **Power Query**, **Power Pivot and DAX**, **VBA**, **Office Scripts**, **Google Sheets** and **Data Studio** were not run: the corresponding scripts are marked "not run", with the expected result recomputed with pandas or SQL. The menus and labels of the "screenshots" (drawn mock-ups) are **to be checked** in your version.

Chapter 3 teaches **SQL**, the language of databases. There you will find most of the questions of this chapter again ("how much, for which category, in which month?"), written this time in a language that handles millions of rows without difficulty, that **replays** exactly and that depends on no menu.

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 to 2.8 (explore and check the workbook, aggregate under conditions, enrich by lookup, clean text and dates, cross-check a pivot table, replay a Power Query chain, audit a workbook, triangulate Excel, SQL and pandas) and exercises 2.1 to 2.12.
