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
xl = pd.read_excel("data/sales_2025.xlsx", sheet_name=None)
print("sheets:", {k: v.shape for k, v in xl.items()})
print("workbook identical to the CSV:", bool(np.isclose(xl["Lines"]["amount"].sum(), L["amount"].sum())) and bool((xl["Lines"]["line_id"].values == L["line_id"].values).all()))
print("lines", len(L), "| orders", L["order_id"].nunique(), "| customers", L["customer_id"].nunique(), "| amount", round(L["amount"].sum(), 2))
print("period", L["order_date"].min().date(), L["order_date"].max().date(), "| products", len(P), "| customers in the file", len(C))
print("empty promo codes:", int(L["promo_code"].isna().sum()), "| file size (MB):", round(os.path.getsize("data/sales_2025.xlsx") / 1e6, 2))
```
<!--output-->
```text
sheets: {'Lines': (29827, 13), 'Products': (120, 6), 'Customers': (6000, 5)}
workbook identical to the CSV: True
lines 29827 | orders 12946 | customers 3875 | amount 1324763.72
period 2025-01-01 2025-12-31 | products 120 | customers in the file 6000
empty promo codes: 25221 | file size (MB): 1.75
```

The owner's workbook has **29,827 rows** of sales, spread over 12,946 orders placed by 3,875 customers, from January 1 to December 31, 2025, for a total amount of **\$1,324,763.72**. The next figure shows what the owner sees when she opens the `Lines` sheet.

```python hide
cols = ["line_id", "order_id", "order_date", "channel", "promo_code", "product_name", "category", "quantity", "amount"]
letters = ["A", "B", "C", "E", "F", "H", "I", "J", "M"]           # columns D, G, K and L hidden in the mock-up
v = L.head(8)[cols].copy()
mock_rows = [cols] + [[(None if (isinstance(x, float) and np.isnan(x)) else x) for x in r] for r in v.itertuples(index=False)]
T.mockup("figures/ch02-workbook.png", mock_rows, letters=letters, widths=[8, 11, 14, 9, 11, 18, 11, 8, 8], active="M2", formula="24.62",
         tabs=("Lines", "Products", "Customers"), highlight=["A1:M1"])
print("figure: ch02-workbook.png")
```
<!--output-->
```text
figure: ch02-workbook.png
```

![The `Lines` sheet of `sales_2025.xlsx`: one row per item sold, one column per characteristic (columns D, G, K and L are hidden to keep the figure readable). Mock-up drawn with matplotlib, not a capture of Excel.](figures/ch02-workbook.png)

Notice three things already, which every analyst checks when opening an unknown workbook. **A single header row**, with no merged cells. **One row = one observation** (here, one item sold). **Homogeneous columns**: a date column contains only dates, an amount column only amounts. This is the shape that analysis tools expect, and we will come back to it in section 2.4.2. The empty cells in the `promo_code` column are not an error: they mean "no promo code" (25,221 rows out of 29,827).

> 📒 **Practice.** Workbook, chapter 2: application 2.1 (explore and check the workbook).
