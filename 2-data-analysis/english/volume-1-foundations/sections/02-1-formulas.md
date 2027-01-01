## 2.1 Formulas and functions

An Excel formula is a **small program** written in a cell: it starts with `=`, it reads other cells, and it displays a result that **updates by itself** when those cells change. This section presents the families of functions an analyst uses every day: aggregating under conditions, deciding, looking up, cleaning text, handling dates, and understanding errors. All the results quoted were computed on the workbook `sales_2025.xlsx` and **cross-checked with pandas**: the next block (hidden in the book) does it once and for all, and we will come back to it only to quote the numbers.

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
n = len(L) + 1                                   # last data row in the Lines sheet
R = lambda c: f"Lines!{c}2:{c}{n}"
F = {
 "total": f"=SUM({R('M')})",
 "recalc": f"=SUMPRODUCT({R('J')},{R('K')},1-{R('L')}/100)",
 "website": f'=SUMIFS({R("M")},{R("E")},"Website")',
 "shop": f'=SUMIFS({R("M")},{R("E")},"Shop")',
 "social": f'=SUMIFS({R("M")},{R("E")},"Social")',
 "n_promo": f'=COUNTIFS({R("L")},">0")',
 "avg_garden": f'=AVERAGEIFS({R("M")},{R("I")},"Garden")',
 "garden_march": f'=SUMIFS({R("M")},{R("I")},"Garden",{R("C")},">="&DATE(2025,3,1),{R("C")},"<"&DATE(2025,4,1))',
 "candle": f'=SUMIF({R("H")},"Candle*",{R("M")})',
 "website_decor_nov": f'=COUNTIFS({R("E")},"Website",{R("I")},"Décor",{R("C")},">="&DATE(2025,11,1))',
 "no_code": f'=COUNTBLANK({R("F")})',
 "short_range": f"=SUM(Lines!M2:M{n-800})",
 "unequal": f'=SUMIFS({R("M")},Lines!E2:E{n-10},"Website")',
 "large": f'=COUNTIFS({R("M")},">=100")',
 "tab_total": "=SUM(Sales[amount])",
 "tab_website": '=SUMIFS(Sales[amount],Sales[channel],"Website")',
 "named": "=SUM(Amount)",
 "margin": f"=SUM({R('M')})-SUMPRODUCT({R('J')},Lines!N2:N{n})",
 "margin_garden": f'=SUMPRODUCT(({R("I")}="Garden")*({R("M")}-{R("J")}*Lines!N2:N{n}))',
 "uniq": f"=COUNTA(UNIQUE({R('I')}))",
 "filt": f'=SUM(FILTER({R("M")},{R("E")}="Website"))',
 "let": f"=LET(_xlpm.a,SUM({R('M')}),_xlpm.b,COUNTA({R('A')}),ROUND(_xlpm.a/_xlpm.b,2))",
 "serial_n": "=DATE(2025,1,1)*1", "weekday_txt": '=TEXT(DATE(2025,11,3),"dddd")', "month_txt": '=TEXT(DATE(2025,3,15),"mmmm")',
 "month_end": "=EOMONTH(DATE(2025,2,10),0)", "shifted": "=EDATE(DATE(2025,1,31),1)",
 "dif_m": '=DATEDIF(DATE(2025,1,15),DATE(2025,11,3),"M")', "dif_d": '=DATEDIF(DATE(2025,1,15),DATE(2025,11,3),"D")',
 "workdays": "=NETWORKDAYS(DATE(2025,11,3),DATE(2025,11,9))", "wd": "=WEEKDAY(DATE(2025,11,3),2)", "datev": '=DATEVALUE("03/11/2025")', "datev13": '=DATEVALUE("13/11/2025")',
 "text_date_sum": "=SUM(Dates!A1:A2)", "text_date_val": "=SUMPRODUCT(DATEVALUE(Dates!A1:A2))",
 "div0": "=1/0", "na": '=VLOOKUP("zz",Products!A2:B121,2,FALSE)', "val": '="a"+1', "ref": "=INDEX(Products!A:A,2000000)", "name": "=UNKNOWNNAME(1)",
 "iferr": '=IFERROR(1/0,"n/a")',
 "vl_exact": "=VLOOKUP(7,Products!A2:F121,2,FALSE)", "vl_wrong_sort": "=VLOOKUP(5,Ref!A2:B5,2,TRUE)", "vl_exact_sort": "=VLOOKUP(5,Ref!A2:B5,2,FALSE)",
 "vl_space": "=VLOOKUP(Ref!G2,Ref!E2:F5,2,FALSE)", "vl_trim": "=VLOOKUP(TRIM(Ref!G2),Ref!E2:F5,2,FALSE)",
 "idx": "=INDEX(Products!B2:B121,MATCH(7,Products!A2:A121,0))", "xl": '=XLOOKUP(7,Products!A2:A121,Products!B2:B121,"missing")',
 "xl_miss": '=XLOOKUP(999,Products!A2:A121,Products!B2:B121,"missing")', "xl_inv": '=XLOOKUP("Bowl modern",Products!B2:B121,Products!A2:A121,"missing")',
 "tiers": "=VLOOKUP(4,Tiers!A2:B4,2,TRUE)",
 "g_C3": "=Grid!C3", "g_D4": "=Grid!D4",
 "t_right": "=VALUE(RIGHT(Text!A2,LEN(Text!A2)-1))", "t_prop": "=PROPER(TRIM(Text!B2))", "t_left": "=LEFT(Text!A2,1)", "t_mid": "=MID(Text!C2,1,3)",
 "t_len": "=LEN(Text!B2)", "t_concat": '=CONCAT(Text!A2,"-",Text!D2)', "t_join": '=TEXTJOIN(" | ",TRUE,TRIM(Text!B2),TRIM(Text!B3),TRIM(Text!B4))',
 "t_sub": '=SUBSTITUTE(Text!E2,",",".")', "t_val": "=VALUE(Text!E2)", "t_nval": '=NUMBERVALUE(Text!E2,",",".")', "t_find": '=FIND("-",Text!F2)',
 "if1": '=IF(Orders!A2>=100,"large",IF(Orders!A2>=40,"medium","small"))', "if2": '=IF(Orders!A3>=100,"large",IF(Orders!A3>=40,"medium","small"))',
 "if3": '=IF(Orders!A4>=100,"large",IF(Orders!A4>=40,"medium","small"))', "if4": '=IF(Orders!A5>=100,"large",IF(Orders!A5>=40,"medium","small"))',
 "ifs": '=IFS(Orders!A4>=100,"large",Orders!A4>=40,"medium",TRUE,"small")', "and": "=AND(Orders!A4>=40,Orders!A4<100)", "or": "=OR(Orders!A2>=100,Orders!A5>=100)",
 "iferror": "=IFERROR(Orders!A6/Orders!B6,0)", "div_b": "=Orders!A6/Orders!B6",
}
extra = {
 "Ref": [["id", "name", "", "", "product", "code", "typed key"], [7, "Cake pan matte", None, None, "Bowl modern", 3, "Bowl modern "], [3, "Bowl modern"], [12, "Skillet matte"], [5, "Frame modern"]],
 "Grid": [[None, 1, 2, 3], [1, "=B$1*$A2", "=C$1*$A2", "=D$1*$A2"], [2, "=B$1*$A3", "=C$1*$A3", "=D$1*$A3"], [3, "=B$1*$A4", "=C$1*$A4", "=D$1*$A4"]],
 "Dates": [["03/11/2025"], ["11/03/2025"]],
 "Tiers": [["min quantity", "discount"], [1, 0], [3, 0.05], [10, 0.1]],
 "Text": [["ticket", "item", "code", "n", "value", "ref"], ["T33133", " cUSHION rustic  ", "abcdef", "77", " 12,5", "a-b"], [None, "  cake pan MATTE"], [None, "Throw  NORDIC"]],
 "Orders": [["amount", "qty"], [12, 1], [45, 2], [99.9, 1], [150, 1], [320, 0], [None, 3]],
}
res = T.evaluate(F, {"Lines": L, "Products": P}, names={"Amount": f"=Lines!$M$2:$M${n}"}, extra=extra,
                 columns={"Lines": {"unit_cost": "=XLOOKUP(G{r},Products!A:A,Products!E:E)"}}, tables={"Lines": "Sales"})
# pandas cross-checks (all must equal LibreOffice, to the cent)
M = L.merge(P[["product_id", "purchase_cost"]], on="product_id")
M["margin"] = M["amount"] - M["quantity"] * M["purchase_cost"]
d1, d2 = pd.Timestamp("2025-03-01"), pd.Timestamp("2025-04-01")
checks = {
 "total": L["amount"].sum(), "recalc": (L["quantity"] * L["unit_price"] * (1 - L["discount_pct"] / 100)).sum(),
 "website": L.loc[L["channel"] == "Website", "amount"].sum(), "shop": L.loc[L["channel"] == "Shop", "amount"].sum(), "social": L.loc[L["channel"] == "Social", "amount"].sum(),
 "n_promo": (L["discount_pct"] > 0).sum(), "avg_garden": L.loc[L["category"] == "Garden", "amount"].mean(),
 "garden_march": L.loc[(L["category"] == "Garden") & (L["order_date"] >= d1) & (L["order_date"] < d2), "amount"].sum(),
 "candle": L.loc[L["product_name"].str.startswith("Candle"), "amount"].sum(),
 "website_decor_nov": ((L["channel"] == "Website") & (L["category"] == "Décor") & (L["order_date"] >= "2025-11-01")).sum(),
 "no_code": L["promo_code"].isna().sum(), "short_range": L["amount"].iloc[:n - 800 - 1].sum(), "large": (L["amount"] >= 100).sum(),
 "tab_total": L["amount"].sum(), "tab_website": L.loc[L["channel"] == "Website", "amount"].sum(), "named": L["amount"].sum(),
 "margin": M["margin"].sum(), "margin_garden": M.loc[M["category"] == "Garden", "margin"].sum(), "uniq": L["category"].nunique(),
 "filt": L.loc[L["channel"] == "Website", "amount"].sum(), "let": round(L["amount"].sum() / len(L), 2),
 "serial_n": (pd.Timestamp("2025-01-01") - pd.Timestamp("1899-12-30")).days,
 "month_end": (pd.Timestamp("2025-02-28") - pd.Timestamp("1899-12-30")).days, "dif_d": (pd.Timestamp("2025-11-03") - pd.Timestamp("2025-01-15")).days,
 "datev": (pd.Timestamp("2025-03-11") - pd.Timestamp("1899-12-30")).days,
}
gaps = {k: abs(float(res[k]) - float(v)) for k, v in checks.items()}
print("cross-checks of Excel/LibreOffice against pandas:", len(gaps), "formulas, largest gap", round(max(gaps.values()), 6))
print("profitability: margin", round(res["margin"], 2), "of which Garden", round(res["margin_garden"], 2))
print("Excel table = range:", bool(np.isclose(res["tab_total"], res["total"])), "| named range = range:", bool(np.isclose(res["named"], res["total"])))
print("gap of the row-by-row recalculation:", round(res["total"] - res["recalc"], 4))
```
<!--output-->
```text
cross-checks of Excel/LibreOffice against pandas: 25 formulas, largest gap 0.0
profitability: margin 639810.88 of which Garden 171875.43
Excel table = range: True | named range = range: True
gap of the row-by-row recalculation: 0.0805
```

### 2.1.1 Anatomy of a workbook and a formula

A **workbook** (the `.xlsx` file) contains **sheets**; a sheet is a grid of **cells** identified by a letter (the column) and a number (the row): `M2` is the cell in column M, row 2. A **range** is a rectangle of cells: `M2:M29828` is the column of amounts, from row 2 to row 29828. To refer to a cell on another sheet, add a prefix: `Lines!M2`.

A cell contains either a **value** (a number, a text, a date) or a **formula**. To compute the amount of a sales line, the formula is `=J2*K2*(1-L2/100)`: the quantity, times the unit price, times one minus the discount expressed as a percentage. Excel applies the order of operations of arithmetic: first parentheses, then percentages and powers, then multiplications and divisions, then additions and subtractions, then text concatenation (`&`), and finally comparisons (`=`, `<>`, `<`, `>=`...). One surprise: a minus sign in front of a number comes before the power, so `=-2^2` gives 4, not −4. **When in doubt, add parentheses**: they cost nothing and read better.

When you change a cell, Excel **recalculates** all the formulas that depend on it (automatic calculation is the default mode; the `F9` key forces a recalculation in manual mode). This is the strength of a spreadsheet, and also what makes it dangerous: a forgotten change spreads without a sound.

Let us do the calculation for the whole year. If we recompute each line as `quantity × price × (1 − discount)` and add them up, we find a total **slightly different** from the sum of the `amount` column:

```python hide-code
T.display(res, [("total", F["total"]), ("recalc", F["recalc"])], nd=4)
print("gap:", T.fmt(res["total"] - res["recalc"], 4), "$ over", T.fmt(len(L)), "lines")
```
<!--output-->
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

```python hide
grid = [[None, 1, 2, 3]] + [[i] + [i * j for j in (1, 2, 3)] for i in (1, 2, 3)]
assert res["g_C3"] == 4 and res["g_D4"] == 9         # values computed by LibreOffice: C3 = 2×2, D4 = 3×3
T.mockup("figures/ch02-references.png", grid, widths=[6, 6, 6, 6], active="C3", formula="=C$1*$A3", highlight=["B1:D1", "A2:A4"], tabs=("Sheet1",))
print("figure: ch02-references.png")
```
<!--output-->
```text
figure: ch02-references.png
```

![A multiplication table with a single copied formula: `=B$1*$A2`. Along columns and rows, the headers (highlighted) stay locked. Mock-up drawn with matplotlib, values computed by LibreOffice.](figures/ch02-references.png)

⚠️ **Pitfall.** The most common cause of wrong results in a spreadsheet is a **reference that should have been locked and was not**: for example a discount-rate cell `B1` used in `=J2*B1`, which becomes `=J3*B2` on the next row, and multiplies by an empty cell. Rule: any parameter cell (a rate, a threshold) is referenced with **dollar signs** or, better, by a **name** (next subsection).

> 📒 **Practice.** Workbook, chapter 2: exercise 2.1.

### 2.1.3 Named ranges and Excel tables

Writing `Lines!$M$2:$M$29828` is exact but unreadable, and fragile: if you add a row at the bottom, the range does not extend. Two mechanisms solve the problem.

A **named range** gives a name to a range (*Formulas → Name Manager*, or the Name Box to the left of the formula bar): once column M has been named `Amount`, the formula becomes `=SUM(Amount)`. The name reads like a sentence, and it stays put when the formula is copied.

An **Excel table** (*Insert → Table*, or `Ctrl+T`) turns the data range into an object: it gets a name (here `Sales`), its columns are cited by their header (`Sales[amount]`), and above all **it grows by itself** when you add rows below it. All the formulas, pivot tables and queries that refer to it follow.

```python hide-code
T.display(res, [("total", F["total"]), ("named", F["named"]), ("tab_total", F["tab_total"])])
print("three ways of writing it, one total:", bool(np.isclose(res["total"], res["named"]) and np.isclose(res["total"], res["tab_total"])))
```
<!--output-->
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

```python hide-code
T.display(res, [("website", F["website"]), ("shop", F["shop"]), ("social", F["social"]), ("n_promo", F["n_promo"]),
                ("avg_garden", F["avg_garden"]), ("garden_march", F["garden_march"]), ("candle", F["candle"]), ("website_decor_nov", F["website_decor_nov"]),
                ("large", F["large"])])
```
<!--output-->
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

```python hide-code
for lab, key in [("$12", "if1"), ("$45", "if2"), ("$99.90", "if3"), ("$150", "if4")]:
    print(f"order value of {lab:8s} → {res[key]}")
print("IFS on $99.90 →", res["ifs"], "| AND(99.90 ≥ 40, 99.90 < 100) →", T.fmt(res["and"]), "| OR(12 ≥ 100, 150 ≥ 100) →", T.fmt(res["or"]))
```
<!--output-->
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

```python hide-code
T.display(res, [("vl_exact", F["vl_exact"]), ("vl_exact_sort", F["vl_exact_sort"]), ("vl_wrong_sort", F["vl_wrong_sort"]),
                ("vl_space", F["vl_space"]), ("vl_trim", F["vl_trim"]), ("tiers", F["tiers"])])
```
<!--output-->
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

```python hide-code
T.display(res, [("idx", F["idx"]), ("xl", F["xl"]), ("xl_miss", F["xl_miss"]), ("xl_inv", F["xl_inv"])])
```
<!--output-->
```text
=INDEX(Products!B2:B121,MATCH(7,Products!A2:A121,0))  →  Cake pan matte
=XLOOKUP(7,Products!A2:A121,Products!B2:B121,"missing")  →  Cake pan matte
=XLOOKUP(999,Products!A2:A121,Products!B2:B121,"missing")  →  missing
=XLOOKUP("Bowl modern",Products!B2:B121,Products!A2:A121,"missing")  →  3
```

The last line illustrates the "reverse" lookup: finding the identifier (3) of a product from its name, which `VLOOKUP` cannot do.

⚠️ **But beware: a name is not a key.** The lookup above returns identifier **3**, the **first** match, without warning that there are others. Let us check whether the names in the catalog are unique:

```python hide-code
print("catalog:", len(P), "products,", P["product_name"].nunique(), "distinct names,", int(P["product_name"].duplicated(keep=False).sum()), "products whose name is shared")
```
<!--output-->
```text
catalog: 120 products, 60 distinct names, 120 products whose name is shared
```

The catalog has **120 products but only 60 distinct names**: each name is carried by two products (usually with different prices). A lookup by name therefore returns one of the two, silently. A **lookup key must be unique**: here, the product identifier. We will meet this anomaly again, with its consequences for a join, in section 2.3.5.

#### Enriching the lines: purchase cost and margin

Let us add to each sales line the **unit purchase cost** of the product, with `=XLOOKUP(G2, Products!A:A, Products!E:E)` (the product identifier is in column G), copied over the 29,827 rows in a new column N. We then obtain the year's **margin**: the revenue minus the sum of the quantities multiplied by the unit cost.

```python hide
cols_m = ["line_id", "product_id", "product_name", "quantity", "unit_price", "amount"]
mm = M.head(7)
rows = [cols_m + ["unit_cost"]] + [[getattr(r, c) for c in cols_m] + [r.purchase_cost] for r in mm.itertuples(index=False)]
T.mockup("figures/ch02-lookup.png", rows, letters=["A", "G", "H", "J", "K", "M", "N"], widths=[8, 10, 18, 8, 12, 9, 8], active="N2",
         formula="=XLOOKUP(G2, Products!A:A, Products!E:E)", highlight=["N1:N8"], tabs=("Lines", "Products", "Customers"))
print("figure: ch02-lookup.png")
```
<!--output-->
```text
figure: ch02-lookup.png
```

![A column added by lookup: the unit purchase cost of each line, retrieved from the `Products` sheet using the product identifier. Extract: only some columns of the sheet are shown. Mock-up drawn with matplotlib, values from the workbook.](figures/ch02-lookup.png)

```python hide-code
print(f"margin for the year: ${T.fmt(res['margin'])} (revenue ${T.fmt(res['total'])})")
print(f"of which Garden category: ${T.fmt(res['margin_garden'])}")
```
<!--output-->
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

```python hide-code
T.display(res, [("t_prop", F["t_prop"]), ("t_left", F["t_left"]), ("t_right", F["t_right"]), ("t_len", F["t_len"]), ("t_mid", F["t_mid"]),
                ("t_concat", F["t_concat"]), ("t_join", F["t_join"]), ("t_find", F["t_find"]), ("t_val", F["t_val"]), ("t_nval", F["t_nval"])])
```
<!--output-->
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

```python hide-code
T.display(res, [("serial_n", F["serial_n"]), ("month_end", F["month_end"]), ("shifted", F["shifted"]), ("wd", F["wd"]), ("weekday_txt", F["weekday_txt"]),
                ("dif_m", F["dif_m"]), ("dif_d", F["dif_d"]), ("workdays", F["workdays"]), ("month_txt", F["month_txt"])])
```
<!--output-->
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

```python hide-code
print("sum of two dates stored as text:", T.fmt(res["text_date_sum"]))
print("sum after DATEVALUE (03/11/2025 + 11/03/2025):", T.fmt(res["text_date_val"]), "= 45,727 + 45,964")
print("03/11/2025 read with US settings:", T.fmt(res["datev"]), "(March 11, 2025)")
print("13/11/2025 read with US settings:", T.fmt(res["datev13"]), "(not a date: the cell stays text)")
```
<!--output-->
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

```python hide-code
T.display(res, [("uniq", F["uniq"]), ("filt", F["filt"]), ("let", F["let"])])
```
<!--output-->
```text
=COUNTA(UNIQUE(Lines!I2:I29828))  →  6
=SUM(FILTER(Lines!M2:M29828,Lines!E2:E29828="Website"))  →  617,715.45
=LET(a,SUM(Lines!M2:M29828),b,COUNTA(Lines!A2:A29828),ROUND(a/b,2))  →  44.41
```

The single-value results were checked: there are **6 distinct categories**, the total of the **Website** lines is \$617,715.45 (the same as `SUMIFS`, found by another path), and the **average amount of a line** is **\$44.41**. However, **the spill itself** (the list displayed over several cells) cannot be checked with our tool: we cross-checked it with pandas (`unique`, `sort_values`, Boolean filter), which gives the same rows. These functions are missing from old versions of Excel: a workbook that uses them **does not recalculate** on the computer of a colleague who has one (⚠️ to be checked before sharing).

### 2.1.10 Errors, and Excel in another language

Excel signals an impossible formula with an error code starting with `#`. Recognizing them will save you a great deal of time.

```python hide-code
T.display(res, [("div0", F["div0"]), ("na", F["na"]), ("val", F["val"]), ("ref", F["ref"]), ("name", F["name"]), ("iferr", F["iferr"])])
```
<!--output-->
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
