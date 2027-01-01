## 2.4 Good spreadsheet practices

A workbook is not just a calculation: it is a **document that someone else will open**, often months later, and often the person who wrote it and no longer remembers anything. Spreadsheet errors almost never come from a misunderstood formula; they come from a **structure** that hides them. This section gathers the practices that make a workbook **readable, verifiable and durable**.

```python hide
import os, sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import style as S
import tools_xl as X
import tools_ch02 as T

S.setup()
L, P, C = T.load_2025()
n = len(L) + 1
dup = pd.concat([L, L.sample(500, random_state=1)], ignore_index=True)
nd = len(dup) + 1
M = L.merge(P[["product_id", "purchase_cost"]], on="product_id")
revenue = float(L["amount"].sum()); cost = float((M["quantity"] * M["purchase_cost"]).sum())

def controls(sheet, nrows):
    r = lambda c: f"{sheet}!{c}2:{c}{nrows}"
    return {f"{sheet}|rows": f"=ROWS({r('A')})", f"{sheet}|duplicates": f"=ROWS({r('A')})-COUNTA(UNIQUE({r('A')}))",
            f"{sheet}|empty_channel": f"=COUNTBLANK({r('E')})", f"{sheet}|dmin": f"=MIN({r('C')})", f"{sheet}|dmax": f"=MAX({r('C')})",
            f"{sheet}|negatives": f'=COUNTIFS({r("M")},"<=0")', f"{sheet}|total": f"=SUM({r('M')})",
            f"{sheet}|verdict": f'=IF(AND(ROWS({r("A")})=29827,ABS(SUM({r("M")})-1324763.72)<0.005),"OK","GAP")'}
F = {}
F.update(controls("Lines", n)); F.update(controls("Dup", nd))
F["fc_margin"] = "=Hyp!B2*(1+Hyp!B3)*(1+Hyp!B4)-Hyp!B5*(1+Hyp!B3)*(1+Hyp!B6)"
F["fc_margin_0"] = "=Hyp!B2*(1+0)*(1+Hyp!B4)-Hyp!B5*(1+0)*(1+Hyp!B6)"
F["fc_revenue"] = "=Hyp!B2*(1+Hyp!B3)*(1+Hyp!B4)"
F["round_275"] = "=ROUND(2.675,2)"
F["float"] = "=(0.1+0.2)-0.3"
F["big_number"] = "=12345678901234567*1"
F["sum_of_rounded"] = "=SUMPRODUCT(ROUND(Lines!M2:M30,1))"
F["rounded_sum"] = "=ROUND(SUM(Lines!M2:M30),1)"
F["short_range"] = f"=SUM(Lines!M2:M{n - 800})"
extra = {"Hyp": [["", "value"], ["revenue 2025", revenue], ["volume", 0.05], ["price", 0.03], ["cost 2025", cost], ["cost inflation", 0.02]]}
res = T.evaluate(F, {"Lines": L, "Dup": dup}, extra=extra)
```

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

```python hide
month_names = ["January", "February", "March", "April"]
mp = L.assign(month=L["order_date"].dt.month).pivot_table(index="month", columns="category", values="amount", aggfunc="sum")
bad = [["2025 sales - Cookware and Home (in $)", None, None, None], [None, None, None, None], ["Month", "Cookware", "Home", "Total"]]
tot_q1 = [0.0, 0.0]
for m in (1, 2, 3):
    c, h = float(mp.loc[m, "Cookware"]), float(mp.loc[m, "Home"]); tot_q1[0] += c; tot_q1[1] += h
    bad.append([month_names[m - 1], round(c), round(h), round(c + h)])
bad.append(["Subtotal Q1", round(tot_q1[0]), round(tot_q1[1]), round(sum(tot_q1))])
bad.append(["April", round(float(mp.loc[4, "Cookware"])), round(float(mp.loc[4, "Home"])), round(float(mp.loc[4, "Cookware"] + mp.loc[4, "Home"]))])
T.mockup("figures/ch02-untidy.png", bad, letters=["A", "B", "C", "D"], widths=[22, 10, 10, 10], active="A1", tabs=("Summary",), highlight=["A3:D3"], formula="2025 sales - Cookware and Home (in $)")
v = L.head(7)[["order_date", "category", "channel", "amount"]]
good = [["date", "category", "channel", "amount"]] + [[r.order_date, r.category, r.channel, float(r.amount)] for r in v.itertuples(index=False)]
T.mockup("figures/ch02-tidy.png", good, letters=["A", "B", "C", "D"], widths=[12, 12, 10, 10], active="A2", tabs=("Data",), highlight=["A1:D1"])
print("figures: ch02-untidy.png, ch02-tidy.png")
```
<!--output-->
```text
figures: ch02-untidy.png, ch02-tidy.png
```

![To avoid: a title on the first row, a blank row, a total column and, above all, a subtotal row in the middle of the data. Pleasant to read, impossible to analyze. Mock-up drawn with matplotlib.](figures/ch02-untidy.png)

![To do: one header row, one row per item sold, one column per variable, no totals. Mock-up drawn with matplotlib.](figures/ch02-tidy.png)

With the first form, a pivot table would take "Subtotal Q1" for a month, the title row for a header, and the `Total` column for a category. With the second, everything works: you group by whatever you want. When you **receive** data in the first form (this is frequent), putting it back into shape is precisely what Power Query (section 2.3) does.

⚠️ **Two details that matter.** First, **identifiers**: a code such as `007` or `00512` loses its zeros if Excel takes it for a number; store it as **text** (text format *before* typing). Then, **merged cells**: they break sorting, filtering and pivot tables; to center a title over several columns, use the *Center Across Selection* alignment, which merges nothing.

### 2.4.3 Separating assumptions from formulas

A formula that contains a **hard-coded number** is a time bomb: `=B2*1.03` does not say what 1.03 stands for, and nobody thinks of changing it when the rate changes. The rule is simple: **every parameter lives in a labeled cell**, and the formulas refer to it (by an absolute reference or a name, 2.1.2 and 2.1.3).

Let us illustrate it with a simple forecast for 2026. The assumptions are placed in a sheet called `Hyp`: volume +5%, price +3%, purchase cost inflation +2%. Revenue in 2026 is the 2025 figure multiplied by `(1 + volume) × (1 + price)`; the purchase cost is that of 2025 multiplied by `(1 + volume) × (1 + inflation)`; the margin is the difference.

```python hide-code
rev26 = revenue * 1.05 * 1.03; cost26 = cost * 1.05 * 1.02
print("2025 revenue:", T.fmt(revenue), "| 2025 purchase costs:", T.fmt(cost), "| 2025 margin:", T.fmt(revenue - cost))
print("2026 margin (volume +5%):", T.fmt(res["fc_margin"]), "| 2026 revenue:", T.fmt(res["fc_revenue"]), "| cross-check in Python:", T.fmt(rev26 - cost26))
print("2026 margin if the volume stays stable:", T.fmt(res["fc_margin_0"]))
print("2026 margin compared with 2025:", round((res["fc_margin"] / (revenue - cost) - 1) * 100, 1), "% (volume +5%) and", round((res["fc_margin_0"] / (revenue - cost) - 1) * 100, 1), "% (stable volume)")
```
<!--output-->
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

```python hide-code
control_rows = [("rows", "number of rows"), ("duplicates", "duplicate identifiers"), ("empty_channel", "empty channels"), ("dmin", "earliest date"), ("dmax", "latest date"),
                ("negatives", "amounts ≤ 0"), ("total", "total of the amounts"), ("verdict", "verdict")]
print(f"{'control':26s}{'sound data':>18s}{'with 500 duplicates':>21s}")
for k, lab in control_rows:
    print(f"{lab:26s}{T.fmt(res['Lines|' + k]):>18s}{T.fmt(res['Dup|' + k]):>21s}")
```
<!--output-->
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

```python hide-code
print("sum of the amounts rounded to one decimal, first 29 rows:", T.fmt(res["sum_of_rounded"]), "| rounded sum:", T.fmt(res["rounded_sum"]))
print("ROUND(2.675, 2) in the spreadsheet:", T.fmt(res["round_275"]), "| round(2.675, 2) in Python:", round(2.675, 2))
print("(0.1 + 0.2) − 0.3 in the spreadsheet:", T.fmt(res["float"]), "| in Python:", 0.1 + 0.2 - 0.3)
print("12345678901234567 in the spreadsheet:", T.fmt(res["big_number"]))
```
<!--output-->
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
