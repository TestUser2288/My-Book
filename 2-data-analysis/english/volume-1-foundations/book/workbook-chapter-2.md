# Chapter 2: Excel — exercises and applications

> 🧭 **This workbook chapter** goes with chapter 2 of the book. It contains **eight guided applications** (small studies on the owner's workbook, to be redone step by step) and **twelve exercises** of increasing difficulty (⭐ by hand, ⭐⭐ with a little code, ⭐⭐⭐ to build), all with **solutions** at the end. Reminder: Excel is not installed on the machine that produces the book; **all the formulas are computed with LibreOffice** by `T.evaluate`, then **cross-checked with pandas**. `X.show(formula)` displays a formula as you would type it in Excel. Pivot tables, Power Query, DAX, VBA, Google Sheets and Data Studio (formerly Looker Studio) cannot be run here: we recompute the expected results with pandas or SQL.

```python
import os, sys, sqlite3, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import tools_xl as X
import tools_ch02 as T

L, P, C = T.load_2025()                         # 2025 lines, catalog, customers (identical to the sheets of sales_2025.xlsx)
n = len(L) + 1                                  # last data row of the Lines sheet
R = lambda c: f"Lines!{c}2:{c}{n}"              # range of one column of the Lines sheet
print(len(L), "sales lines in 2025;", len(P), "products;", len(C), "customers")
```
<!--output-->
```text
29827 sales lines in 2025; 120 products; 6000 customers
```

## Applications

### Application 2.1 — Explore and check the workbook (introduction, section 2.4)

**Goal.** Open an unknown workbook as an analyst would: shapes, types, missing values, basic controls, cross-check with the database.

**Step 1: what the file contains.** We read the three sheets with pandas and look at the types.

```python
x = pd.read_excel("data/sales_2025.xlsx", sheet_name=None)
print({k: v.shape for k, v in x.items()})
print(dict(x["Lines"].dtypes.astype(str)))
print("missing values:", x["Lines"].isna().sum()[lambda s: s > 0].to_dict())
```
<!--output-->
```text
{'Lines': (29827, 13), 'Products': (120, 6), 'Customers': (6000, 5)}
{'line_id': 'int64', 'order_id': 'int64', 'order_date': 'datetime64[us]', 'customer_id': 'int64', 'channel': 'str', 'promo_code': 'str', 'product_id': 'int64', 'product_name': 'str', 'category': 'str', 'quantity': 'int64', 'unit_price': 'float64', 'discount_pct': 'int64', 'amount': 'float64'}
missing values: {'promo_code': 25221}
```

**Step 2: consistency controls.** Are the identifiers unique? The amounts positive? The period complete? Is the amount of a line really `price × quantity × (1 − discount)`?

```python
ln = x["Lines"]
print("unique line identifiers:", ln["line_id"].is_unique, "| amounts ≤ 0:", int((ln["amount"] <= 0).sum()))
print("period:", ln["order_date"].min().date(), "→", ln["order_date"].max().date())
gap = (ln["quantity"] * ln["unit_price"] * (1 - ln["discount_pct"] / 100) - ln["amount"]).abs()
print("largest gap on one line:", round(float(gap.max()), 4), "$ (rounding to the cent) | lines with a gap > 1 cent:", int((gap > 0.0101).sum()))
```
<!--output-->
```text
unique line identifiers: True | amounts ≤ 0: 0
period: 2025-01-01 → 2025-12-31
largest gap on one line: 0.005 $ (rounding to the cent) | lines with a gap > 1 cent: 0
```

**Step 3: cross-check with the database.** The workbook is an extract of the database `shop.db`; their totals must be identical.

```python
con = sqlite3.connect("data/shop.db")
tot_db = con.execute("SELECT ROUND(SUM(l.amount), 2), COUNT(*) FROM order_lines l JOIN orders o ON o.order_id = l.order_id WHERE o.order_date >= '2025-01-01'").fetchone()
print("database:", tot_db, "| workbook:", (round(float(ln["amount"].sum()), 2), len(ln)))
```
<!--output-->
```text
database: (1324763.72, 29827) | workbook: (1324763.72, 29827)
```

**Your turn.** Add a control on the `channel` column: which values does it contain, and how many lines per value? Write the workbook's "README" in three lines.

### Application 2.2 — Aggregate under conditions (section 2.1.4)

**Goal.** Compute some of the owner's indicators with formulas and check each one with pandas.

**Step 1: the formulas, evaluated by LibreOffice.**

```python
F = {"Website revenue": f'=SUMIFS({R("M")},{R("E")},"Website")',
     "discounted lines": f'=COUNTIFS({R("L")},">0")',
     "Décor revenue in December": f'=SUMIFS({R("M")},{R("I")},"Décor",{R("C")},">="&DATE(2025,12,1))',
     "average amount of a line": f"=AVERAGE({R('M')})"}
res = T.evaluate(F, {"Lines": L})
for k, f in F.items():
    print(f"{k:28s} → {T.fmt(res[k]):>12s}")
print("example of a formula:", X.show(F["Website revenue"]))
```
<!--output-->
```text
Website revenue              →   617,715.45
discounted lines             →        4,606
Décor revenue in December    →    60,891.04
average amount of a line     →        44.41
example of a formula: =SUMIFS(Lines!M2:M29828,Lines!E2:E29828,"Website")
```

**Step 2: the cross-check with pandas.**

```python
d = L[L["category"] == "Décor"]
expected = {"Website revenue": L.loc[L["channel"] == "Website", "amount"].sum(), "discounted lines": (L["discount_pct"] > 0).sum(),
            "Décor revenue in December": d.loc[d["order_date"] >= "2025-12-01", "amount"].sum(), "average amount of a line": L["amount"].mean()}
gaps = {k: abs(float(res[k]) - float(v)) for k, v in expected.items()}
print("largest gap:", round(max(gaps.values()), 6))
```
<!--output-->
```text
largest gap: 0.0
```

**Your turn.** Add the formula for the number of lines sold on the `Social` channel in July, then the one for the average amount of a discounted line. Check with pandas.

### Application 2.3 — Enrich by lookup: purchase cost and margin (section 2.1.6)

**Goal.** Add the purchase cost of the product to each line with a lookup, then compute the margin by category.

**Step 1: a lookup column** (29,827 `XLOOKUP` formulas) and the margin by category.

```python
cats = sorted(L["category"].unique())
F = {f"margin {c}": f'=SUMPRODUCT(({R("I")}="{c}")*({R("M")}-{R("J")}*Lines!N2:N{n}))' for c in cats}
F["total margin"] = f"=SUM({R('M')})-SUMPRODUCT({R('J')},Lines!N2:N{n})"
res = T.evaluate(F, {"Lines": L, "Products": P}, columns={"Lines": {"unit_cost": "=XLOOKUP(G{r},Products!A:A,Products!E:E)"}})
print(pd.Series({k: round(v, 2) for k, v in res.items()}).to_string())
```
<!--output-->
```text
margin Bath           53943.61
margin Cookware      111442.65
margin Décor         128773.48
margin Garden        171875.43
margin Home          146928.68
margin Stationery     26847.03
total margin         639810.88
```

**Step 2: cross-check by a pandas merge.**

```python
M = L.merge(P[["product_id", "purchase_cost"]], on="product_id")
M["margin"] = M["amount"] - M["quantity"] * M["purchase_cost"]
exp = M.groupby("category")["margin"].sum()
print("largest gap by category:", round(max(abs(res[f"margin {c}"] - exp[c]) for c in cats), 6), "| gap on the total:", round(abs(res["total margin"] - M["margin"].sum()), 6))
```
<!--output-->
```text
largest gap by category: 0.0 | gap on the total: 0.0
```

**Step 3: the trap of the approximate match.** An unsorted product table and a lookup with `TRUE` (or without a fourth argument):

```python
extra = {"Ref": [["id", "name"], [7, "Cake pan matte"], [3, "Bowl modern"], [12, "Skillet matte"], [5, "Frame modern"]]}
r = T.evaluate({"exact": "=VLOOKUP(5,Ref!A2:B5,2,FALSE)", "approximate": "=VLOOKUP(5,Ref!A2:B5,2,TRUE)"}, extra=extra)
print(r)
```
<!--output-->
```text
{'exact': 'Frame modern', 'approximate': '#N/A'}
```

**Your turn.** Compute the **margin rate** (margin / revenue) of each category with formulas, then compare it with the one in section 2.2.4 (ratio of sums).

### Application 2.4 — Clean text and dates (sections 2.1.7 and 2.1.8)

**Goal.** Clean the first rows of the register export with formulas, and compare with pandas.

**Step 1: read the export as text** (without interpreting) and extract twelve sales rows.

```python
raw = pd.read_csv("data/register_export_raw.csv", sep=";", encoding="cp1252", header=None, dtype=str, skip_blank_lines=False)
sample = raw.iloc[4:16, [0, 1, 3]].reset_index(drop=True)
sample.columns = ["ticket", "date", "item"]
print(sample.head(4).to_string())
```
<!--output-->
```text
   ticket        date             item
0  T33133  03/11/2025       BOX RUSTIC
1  T33137  03/11/2025       Rug nordic
2  T33137  03/11/2025  Figurine rustic
3  T33137  03/11/2025  Étagère compact
```

**Step 2: the formulas, row by row.** Ticket number, date, item with an "initial capital" (the `PROPER` function would capitalize every word: we will use `UPPER(LEFT(…))` and `LOWER(MID(…))` instead). For the date, `DATEVALUE` would be a mistake: with US settings, it reads `03/11/2025` as March 11. We cut the text into day, month and year, and rebuild the date with `DATE`, which does not depend on any setting.

```python
rows = [["ticket", "date", "item"]] + sample.values.tolist()
F = {}
for i in range(len(sample)):
    r = i + 2
    F[f"num{i}"] = f"=VALUE(RIGHT(Export!A{r},LEN(Export!A{r})-1))"
    F[f"date{i}"] = f"=DATE(VALUE(RIGHT(Export!B{r},4)),VALUE(MID(Export!B{r},4,2)),VALUE(LEFT(Export!B{r},2)))*1"
    F[f"item{i}"] = f"=UPPER(LEFT(TRIM(Export!C{r}),1))&LOWER(MID(TRIM(Export!C{r}),2,100))"
res = T.evaluate(F, extra={"Export": rows})
nums = [int(res[f"num{i}"]) for i in range(len(sample))]; items = [res[f"item{i}"] for i in range(len(sample))]
dates = [pd.Timestamp("1899-12-30") + pd.Timedelta(days=int(res[f"date{i}"])) for i in range(len(sample))]
print(nums[:4], items[:4], [d.strftime("%m/%d/%Y") for d in dates[:3]])
```
<!--output-->
```text
[33133, 33137, 33137, 33137] ['Box rustic', 'Rug nordic', 'Figurine rustic', 'Étagère compact'] ['11/03/2025', '11/03/2025', '11/03/2025']
```

**Step 3: cross-check.**

```python
exp_num = sample["ticket"].str[1:].astype(int).tolist()
exp_item = sample["item"].str.strip().str.capitalize().tolist()
exp_date = pd.to_datetime(sample["date"], format="%d/%m/%Y").tolist()
print("identical numbers:", nums == exp_num, "| identical items:", items == exp_item, "| identical dates:", dates == exp_date)
```
<!--output-->
```text
identical numbers: True | identical items: True | identical dates: True
```

**Your turn.** What would `PROPER` give on `décor`? And on `BOX RUSTIC`? In which case does the difference matter (hint: a join with the catalog)?

### Application 2.5 — Cross-check a pivot table (section 2.2)

**Goal.** Build the "category × quarter" pivot table as Excel would (with pandas), then cross-check it with `SUMIFS`.

**Step 1: the expected table.**

```python
pt = L.assign(quarter=L["order_date"].dt.quarter).pivot_table(index="category", columns="quarter", values="amount", aggfunc="sum", margins=True, margins_name="Total")
print(pt.round(2).to_string())
```
<!--output-->
```text
quarter             1          2          3          4       Total
category                                                          
Bath         27442.93   26028.04   20767.18   43272.69   117510.84
Cookware     53688.76   52530.23   42320.21   84773.38   233312.58
Décor        55146.61   51061.80   43924.15  108609.77   258742.33
Garden       29892.76  102809.91  143416.32   77835.65   353954.64
Home         73190.94   65747.55   52308.41  113367.10   304614.00
Stationery   12246.69   12605.15   11835.70   19941.79    56629.33
Total       251608.69  310782.68  314571.97  447800.38  1324763.72
```

**Step 2: 24 `SUMIFS` formulas** (6 categories × 4 quarters), with date bounds.

```python
bounds = {1: (1, 4), 2: (4, 7), 3: (7, 10), 4: (10, 13)}
F = {}
for c in cats:
    for q, (m1, m2) in bounds.items():
        end = "DATE(2026,1,1)" if m2 == 13 else f"DATE(2025,{m2},1)"
        F[(c, q)] = f'=SUMIFS({R("M")},{R("I")},"{c}",{R("C")},">="&DATE(2025,{m1},1),{R("C")},"<"&{end})'
res = T.evaluate({f"{c}|{q}": f for (c, q), f in F.items()}, {"Lines": L})
```

**Step 3: compare, and read the proportions.**

```python
grid = pd.DataFrame({q: [res[f"{c}|{q}"] for c in cats] for q in bounds}, index=cats)
print("largest gap:", round(float((grid - pt.loc[cats, [1, 2, 3, 4]]).abs().max().max()), 6))
print("share of each quarter in the year (%):", (pt.loc["Total", [1, 2, 3, 4]] / pt.loc["Total", "Total"] * 100).round(1).to_dict())
```
<!--output-->
```text
largest gap: 0.0
share of each quarter in the year (%): {1: 19.0, 2: 23.5, 3: 23.7, 4: 33.8}
```

**Your turn.** Which category is the most seasonal? Propose a measure (ratio of the best quarter to the worst) and compute it.

### Application 2.6 — Replay a Power Query chain on several files (section 2.3)

**Goal.** Write a function that reproduces the steps of the query in section 2.3, apply it to the register export, then "stack the folder" with a second file.

**Step 1: the cleaning function** (one Power Query step per line).

```python
def clean(path):
    b = pd.read_csv(path, sep=";", encoding="cp1252", header=None, dtype=str, skip_blank_lines=False)
    total = float(b.iloc[-1, 7].replace(",", "."))                          # total row, kept for the control
    t = b.iloc[3:].reset_index(drop=True); t.columns = t.iloc[0]; t = t.iloc[1:]
    t = t[t["Ticket no."] != "Ticket no."]; t = t[t["Qty"].notna()].copy()
    for c in ["Unit price", "Amount"]:
        t[c] = t[c].str.replace(",", ".").astype(float)
    t["Qty"] = t["Qty"].astype(int); t["Date"] = pd.to_datetime(t["Date"], format="%d/%m/%Y")
    t["Item"] = t["Item"].str.strip().str.capitalize(); t["Category"] = t["Category"].str.strip().str.capitalize()
    t["Corrected amount"] = t["Amount"].fillna((t["Qty"] * t["Unit price"]).round(2))
    return t.reset_index(drop=True), total

w1, total1 = clean("data/register_export_raw.csv")
print(len(w1), "rows | control total", T.fmt(total1), "| corrected sum", T.fmt(w1["Corrected amount"].sum()))
```
<!--output-->
```text
280 rows | control total 11,561.47 | corrected sum 11,564.09
```

**Step 2: a second file.** We make a "file for the following week" by shifting the dates by seven days (it is only a simulation).

```python
import tempfile, shutil
txt1 = open("data/register_export_raw.csv", encoding="cp1252").read()
folder = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"))
open(f"{folder}/week_1.csv", "w", encoding="cp1252").write(txt1)
txt2 = txt1
for dd in range(3, 10):                               # 03/11 → 10/11, …, 09/11 → 16/11 (day/month; no collision)
    txt2 = txt2.replace(f";{dd:02d}/11/2025;", f";{dd + 7:02d}/11/2025;")
open(f"{folder}/week_2.csv", "w", encoding="cp1252").write(txt2)
```

**Step 3: stack the folder and check.**

```python
parts = [clean(f"{folder}/{f}") for f in sorted(os.listdir(folder))]
stacked = pd.concat([p[0] for p in parts], ignore_index=True)
print(len(stacked), "rows | from", stacked["Date"].min().date(), "to", stacked["Date"].max().date(), "| cumulative control total", T.fmt(sum(p[1] for p in parts)))
shutil.rmtree(folder)
```
<!--output-->
```text
560 rows | from 2025-11-03 to 2025-11-16 | cumulative control total 23,122.94
```

**Your turn.** In one of the files in the folder, rename the `Qty` column to `Quantity`, in every header. Which step fails, and why is this "a good sign"? Then put `Qty` back and rename `Time` instead: does anything fail? What do you find in the stacked table?

### Application 2.7 — Audit a damaged workbook (section 2.4)

**Goal.** Inject defects into the data and check that a control sheet detects them.

**Step 1: damage a copy** (40 duplicates, 25 misspelled channels, 10 empty amounts, 5 negative amounts).

```python
ab = pd.concat([L, L.sample(40, random_state=1)], ignore_index=True)
ab.loc[ab.sample(25, random_state=2).index, "channel"] = "website "
ab.loc[ab.sample(10, random_state=3).index, "amount"] = np.nan
idx_neg = ab[ab["amount"].notna()].sample(5, random_state=4).index
ab.loc[idx_neg, "amount"] = -ab.loc[idx_neg, "amount"]
na = len(ab) + 1
print(len(ab), "rows in the damaged copy")
```
<!--output-->
```text
29867 rows in the damaged copy
```

**Step 2: the control sheet.**

```python
r = lambda c: f"Dmg!{c}2:{c}{na}"
F = {"rows": f"=ROWS({r('A')})", "duplicate identifiers": f"=ROWS({r('A')})-COUNTA(UNIQUE({r('A')}))",
     "unrecognized channels": f'=ROWS({r("E")})-COUNTIFS({r("E")},"Website")-COUNTIFS({r("E")},"Shop")-COUNTIFS({r("E")},"Social")',
     "empty amounts": f"=COUNTBLANK({r('M')})", "negative amounts": f'=COUNTIFS({r("M")},"<0")', "total": f"=SUM({r('M')})"}
res = T.evaluate(F, {"Dmg": ab})
for k, v in res.items():
    print(f"{k:24s} {T.fmt(v)}")
```
<!--output-->
```text
rows                     29,867
duplicate identifiers    40
unrecognized channels    25
empty amounts            10
negative amounts         5
total                    1,326,154.16
```

**Step 3: cross-check with pandas.**

```python
print("pandas: duplicates", int(ab["line_id"].duplicated().sum()), "| unrecognized channels", int((~ab["channel"].isin(["Website", "Shop", "Social"])).sum()),
      "| empty", int(ab["amount"].isna().sum()), "| negative", int((ab["amount"] < 0).sum()))
```
<!--output-->
```text
pandas: duplicates 40 | unrecognized channels 25 | empty 10 | negative 5
```

**Your turn.** Which defects would a control of the total alone **not** have detected? Add a control on dates outside the period.

### Application 2.8 — Triangulate: formulas, SQL and pandas (sections 2.5 and 2.6)

**Goal.** Compute the Website's revenue **by month** with three independent tools, and check that they agree; write the equivalent of a DAX measure and of a `QUERY` query.

**Step 1: twelve `SUMIFS` formulas.**

```python
F = {}
for m in range(1, 13):
    end = "DATE(2026,1,1)" if m == 12 else f"DATE(2025,{m + 1},1)"
    F[m] = f'=SUMIFS({R("M")},{R("E")},"Website",{R("C")},">="&DATE(2025,{m},1),{R("C")},"<"&{end})'
res = T.evaluate(F, {"Lines": L})
excel = pd.Series({m: res[m] for m in F})
```

**Step 2: SQL and pandas.**

```python
con = sqlite3.connect("data/shop.db")
sql = pd.read_sql("""SELECT CAST(strftime('%m', o.order_date) AS INTEGER) AS month, SUM(l.amount) AS revenue FROM order_lines l
                     JOIN orders o ON o.order_id = l.order_id WHERE o.channel = 'Website' AND o.order_date >= '2025-01-01' GROUP BY month""", con).set_index("month")["revenue"]
pdp = L[L["channel"] == "Website"].groupby(L["order_date"].dt.month)["amount"].sum()
print("Excel–SQL gap:", round(float((excel - sql).abs().max()), 6), "| Excel–pandas gap:", round(float((excel - pdp).abs().max()), 6))
print("best month:", int(excel.idxmax()), "→", T.fmt(excel.max()), "$ | total:", T.fmt(excel.sum()), "$")
```
<!--output-->
```text
Excel–SQL gap: 0.0 | Excel–pandas gap: 0.0
best month: 12 → 90,048.47 $ | total: 617,715.45 $
```

**Step 3: a DAX measure in pandas.** `Revenue LY` and `Growth` for the Website, 2025 against 2024: pandas on all the years.

```python
orders = pd.read_csv("data/orders.csv", parse_dates=["order_date"]); lines = pd.read_csv("data/order_lines.csv")
tt = lines.merge(orders[["order_id", "order_date", "channel"]], on="order_id"); tt = tt[tt["channel"] == "Website"]
rev_year = tt.groupby(tt["order_date"].dt.year)["amount"].sum()
print(" | ".join(f"{k}: {T.fmt(v)}" for k, v in rev_year.items()), "| Website growth 2025/2024:", T.fmt((rev_year[2025] / rev_year[2024] - 1) * 100) + "%")
```
<!--output-->
```text
2023: 422,440.34 | 2024: 502,531 | 2025: 617,715.45 | Website growth 2025/2024: 22.92%
```

**Your turn.** Write the Google Sheets `QUERY` formula that would give the Website's revenue by month, and the equivalent SQL query.

## Exercises

### Exercise 2.1 ⭐ — What becomes of a copied formula? (section 2.1.2)

Cell `D5` contains `=$B2*C$1`. Write the content of the cell obtained by copying `D5` (a) to `F8`, (b) to `H5`, (c) to `D9`. Check with a small function that applies the shifting rule.

### Exercise 2.2 ⭐ — SUMIFS by hand (section 2.1.4)

Here are eight sales lines:

| Line | Category | Channel | Amount |
|---|---|---|---|
| 1 | Cookware | Shop | 40 |
| 2 | Cookware | Website | 25 |
| 3 | Garden | Shop | 80 |
| 4 | Garden | Website | 60 |
| 5 | Cookware | Shop | 10 |
| 6 | Garden | Website | 30 |
| 7 | Cookware | Website | 15 |
| 8 | Garden | Shop | 20 |

Without a computer, compute: (a) the sum of the Garden amounts in the Shop; (b) the number of Website lines with an amount of at least 30; (c) the average amount for Cookware. Write the three formulas, then check with `T.evaluate`.

### Exercise 2.3 ⭐⭐ — Three line sizes (section 2.1.5)

We sort each 2025 sales line into "small" (less than \$40), "medium" (from \$40 included to \$100 excluded) or "large" (\$100 and more). Write the 9 `COUNTIFS` formulas that count the lines of each size for each channel, then cross-check with `pd.crosstab` and `pd.cut`. Which channel has the highest **share of large lines**?

### Exercise 2.4 ⭐⭐ — A tiered discount scale (section 2.1.6)

A loyalty discount depends on the quantity: 0% for 1 item, 3% for 2, 5% for 3 or 4, 8% from 5 (scale `1 → 0; 2 → 0.03; 3 → 0.05; 5 → 0.08`). (a) Apply it to each 2025 line with `VLOOKUP` in approximate match and compute the **average discount**; cross-check with pandas. (b) What happens if the scale is no longer sorted (5, 1, 3, 2)? Test the quantities 3 and 4.

### Exercise 2.5 ⭐ — Dates (section 2.1.8)

Compute with formulas, then with Python: (a) the day of the week of December 25, 2025; (b) the last day of February 2024; (c) the number of working days in December 2025 (Monday to Friday, without removing the holidays); (d) the age in full years, on December 31, 2025, of a person born on May 12, 1990.

### Exercise 2.6 ⭐⭐ — A pivot table by hand (section 2.2)

With the eight lines of exercise 2.2: build by hand the pivot table "category in rows, channel in columns, sum of the amount", with the totals; then the same table as a **% of row total**. Check with `pivot_table`.

### Exercise 2.7 ⭐⭐ — Average of ratios or ratio of sums? (section 2.2.4)

Three sales lines have (amount, margin) equal to (10, 5), (100, 30), (200, 60). Compute the **average margin rate of the lines** and the **overall** margin rate (sum of the margins over sum of the amounts). Which one would a pivot table's calculated field give? Then do the same calculation by channel on the 2025 sales.

### Exercise 2.8 ⭐⭐ — The order of the steps matters (section 2.3)

In the query of section 2.3, the type of `Qty` is changed to integer **after** removing the repeated headers and the total row. Show what happens if the type is changed **before**. Which error do you get, and why is it "a good sign"?

### Exercise 2.9 ⭐⭐⭐ — Unpivot and pivot again (section 2.3.4)

Build the **wide** table of 2025 revenue by channel (in rows) and by month (in columns). Unpivot it into a **long** table, then pivot it again. Check that you recover the starting table and that the total is preserved.

### Exercise 2.10 ⭐⭐ — Reshape a table (section 2.4.2)

The table below (built in the solution) is presented "to be read": a title, a blank, months in rows, categories in columns, a subtotal row for the quarter. Write the code that transforms it into a tidy table (one row per month and category, with no totals), then check that the grand total is preserved.

### Exercise 2.11 ⭐⭐⭐ — Five controls (section 2.4.4)

Into an extract of 2,000 rows of the `Lines` sheet, we injected: 7 customer identifiers that do not exist in the `Customers` sheet, 4 dates in 2024, 3 duplicate rows and 5 misspelled channels. Write **five controls** as formulas (unknown customers, dates outside the period, duplicates, channels outside the list, total compared with a reference value), apply them and build the table "injected defect → control that detects it".

### Exercise 2.12 ⭐⭐⭐ — The average order value by channel, in five tools (sections 2.5 and 2.6)

The **average order value** of a channel is its revenue divided by its number of **distinct** orders. Compute it for each channel in 2025: with formulas (`SUMIFS` and `COUNTA(UNIQUE(FILTER(…)))`), in SQL (SQLite), in pandas. Write (without running them) the equivalent DAX measure and Google Sheets `QUERY` formula.

## Solutions

### Solution 2.1

Rule: a **relative** reference shifts by the same number of rows and columns as the formula; the part preceded by `$` does not move. (a) `D5 → F8`: two columns and three rows further: `$B2` becomes `$B5` (column locked, relative row +3), `C$1` becomes `E$1` (relative column +2, row locked): **`=$B5*E$1`**. (b) `D5 → H5`: four columns further, same row: **`=$B2*G$1`**. (c) `D5 → D9`: four rows down: **`=$B6*C$1`**.

```python
import re
def shift(formula, dr, dc):
    num = lambda s: sum((ord(ch) - 64) * 26 ** i for i, ch in enumerate(reversed(s)))
    name = lambda k: (name((k - 1) // 26) if k > 26 else "") + chr(65 + (k - 1) % 26)
    def f(m):
        ca, c, ra, r = m.groups()
        return f"{ca}{c if ca else name(num(c) + dc)}{ra}{r if ra else int(r) + dr}"
    return re.sub(r"(\$?)([A-Z]+)(\$?)(\d+)", f, formula)
print(shift("=$B2*C$1", 3, 2), shift("=$B2*C$1", 0, 4), shift("=$B2*C$1", 4, 0))
```
<!--output-->
```text
=$B5*E$1 =$B2*G$1 =$B6*C$1
```

### Solution 2.2

(a) Garden in the Shop: 80 + 20 = **100**. (b) Website lines with an amount ≥ 30: the Website amounts are 25, 60, 30, 15; two are ≥ 30: **2**. (c) Average amount for Cookware: (40 + 25 + 10 + 15) / 4 = **22.5**. Formulas (with columns A to D and rows 2 to 9): `=SUMIFS(D2:D9,B2:B9,"Garden",C2:C9,"Shop")`, `=COUNTIFS(C2:C9,"Website",D2:D9,">=30")`, `=AVERAGEIFS(D2:D9,B2:B9,"Cookware")`.

```python
ln8 = [["line", "category", "channel", "amount"], [1, "Cookware", "Shop", 40], [2, "Cookware", "Website", 25], [3, "Garden", "Shop", 80], [4, "Garden", "Website", 60],
       [5, "Cookware", "Shop", 10], [6, "Garden", "Website", 30], [7, "Cookware", "Website", 15], [8, "Garden", "Shop", 20]]
F = {"a": '=SUMIFS(H!D2:D9,H!B2:B9,"Garden",H!C2:C9,"Shop")', "b": '=COUNTIFS(H!C2:C9,"Website",H!D2:D9,">=30")', "c": '=AVERAGEIFS(H!D2:D9,H!B2:B9,"Cookware")'}
print(T.evaluate(F, extra={"H": ln8}))
```
<!--output-->
```text
{'a': 100, 'b': 2, 'c': 22.5}
```

### Solution 2.3

```python
channels = ["Shop", "Website", "Social"]; sizes = ["small", "medium", "large"]
F = {}
for c in channels:
    F[f"small|{c}"] = f'=COUNTIFS({R("E")},"{c}",{R("M")},"<40")'
    F[f"medium|{c}"] = f'=COUNTIFS({R("E")},"{c}",{R("M")},">=40",{R("M")},"<100")'
    F[f"large|{c}"] = f'=COUNTIFS({R("E")},"{c}",{R("M")},">=100")'
res = T.evaluate(F, {"Lines": L})
tab = pd.DataFrame({c: [int(res[f"{t}|{c}"]) for t in sizes] for c in channels}, index=sizes)
exp = pd.crosstab(pd.cut(L["amount"], [-np.inf, 40, 100, np.inf], right=False, labels=sizes), L["channel"])[channels]
print(tab.to_string()); print("identical to pandas:", bool((tab.values == exp.values).all()))
print("share of large lines (%):", (tab.loc["large"] / tab.sum() * 100).round(1).to_dict())
```
<!--output-->
```text
        Shop  Website  Social
small   7425     8278    1938
medium  4122     4488    1094
large   1064     1162     256
identical to pandas: True
share of large lines (%): {'Shop': 8.4, 'Website': 8.3, 'Social': 7.8}
```

The nine formulas and `pd.crosstab` give the same table. The share of "large" lines is **8.4%** in the Shop, **8.3%** on the Website and **7.8%** for Social: the Shop comes first, but the gap is tiny; on these simulated data, the size of a line hardly depends on the channel.

### Solution 2.4

(a) The approximate scale reads "the largest quantity less than or equal": 4 items therefore fall into the tier of 3 (5%). The average discount is **0.53%**: the great majority of lines (25,366 out of 29,827) contain only one item.

```python
scale = [["q", "r"], [1, 0.0], [2, 0.03], [3, 0.05], [5, 0.08]]
res = T.evaluate({"average": f"=AVERAGE(Lines!N2:N{n})"}, {"Lines": L}, extra={"Sc": scale}, columns={"Lines": {"disc": "=VLOOKUP(J{r},Sc!A2:B5,2,TRUE)"}})
exp = np.array([0.0, 0.03, 0.05, 0.08])[np.searchsorted([1, 2, 3, 5], L["quantity"], side="right") - 1]
print("average discount: spreadsheet", round(res["average"], 6), "| pandas", round(float(exp.mean()), 6), "| distribution of the quantities:", L["quantity"].value_counts().sort_index().to_dict())
```
<!--output-->
```text
average discount: spreadsheet 0.00529 | pandas 0.00529 | distribution of the quantities: {1: 25366, 2: 3264, 3: 881, 4: 316}
```

(b) With the **unsorted** scale (5, 1, 3, 2), the approximate match no longer makes sense:

```python
sc_u = [["q", "r"], [5, 0.08], [1, 0.0], [3, 0.05], [2, 0.03]]
r = T.evaluate({"q3": "=VLOOKUP(3,Sc!A2:B5,2,TRUE)", "q4": "=VLOOKUP(4,Sc!A2:B5,2,TRUE)"}, extra={"Sc": sc_u})
print(r)
```
<!--output-->
```text
{'q3': '#N/A', 'q4': '#N/A'}
```

Here the spreadsheet returns `#N/A`; in Excel, the result on an unsorted table can be wrong **without an error**, which is worse. Rule: the approximate match requires a first column **sorted in ascending order**.

### Solution 2.5

(a) December 25, 2025 is a **Thursday**. (b) The last day of February 2024 is **February 29** (leap year), serial number 45,351. (c) December 2025 has **23 working days** (31 days minus 8 weekend days); `NETWORKDAYS` removes a holiday such as December 25 only if you give it the list of holidays as a third argument. (d) **35 years** (May 12, 1990 is 35 years, 7 months and 19 days before December 31, 2025).

```python
F = {"day": '=TEXT(DATE(2025,12,25),"dddd")', "feb_end": "=EOMONTH(DATE(2024,2,15),0)", "workdays": "=NETWORKDAYS(DATE(2025,12,1),DATE(2025,12,31))",
     "age": '=DATEDIF(DATE(1990,5,12),DATE(2025,12,31),"Y")'}
r = T.evaluate(F)
print(r["day"], "|", (pd.Timestamp("1899-12-30") + pd.Timedelta(days=int(r["feb_end"]))).date(), "|", int(r["workdays"]), "|", int(r["age"]))
print(pd.Timestamp("2025-12-25").day_name(), "|", np.busday_count("2025-12-01", "2026-01-01"), "|", (pd.Timestamp("2025-12-31") - pd.Timestamp("1990-05-12")).days // 365.25)
```
<!--output-->
```text
Thursday | 2024-02-29 | 23 | 35
Thursday | 23 | 35.0
```

### Solution 2.6

Sums: Cookware × Shop = 50, Cookware × Website = 40, Garden × Shop = 100, Garden × Website = 90; totals: Cookware 90, Garden 190, Shop 150, Website 130; grand total **280**. As a % of row total: Cookware 55.6% Shop / 44.4% Website; Garden 52.6% / 47.4%; overall 53.6% / 46.4%.

```python
t8 = pd.DataFrame(ln8[1:], columns=ln8[0])
pt8 = t8.pivot_table(index="category", columns="channel", values="amount", aggfunc="sum", margins=True, margins_name="Total")
print(pt8.to_string()); print((pt8.div(pt8["Total"], axis=0) * 100).round(1).to_string())
```
<!--output-->
```text
channel   Shop  Website  Total
category                      
Cookware    50       40     90
Garden     100       90    190
Total      150      130    280
channel   Shop  Website  Total
category                      
Cookware  55.6     44.4  100.0
Garden    52.6     47.4  100.0
Total     53.6     46.4  100.0
```

### Solution 2.7

Rates by line: 50%, 30% and 30%; **average** of the rates = (50 + 30 + 30) / 3 = **36.7%**. **Overall** rate = (5 + 30 + 60) / (10 + 100 + 200) = 95 / 310 = **30.6%**. The two differ because the \$10 line (high rate) counts as much as the \$100 and \$200 lines in the average, and hardly at all in the ratio of sums. A pivot table's calculated field gives the **ratio of sums** (30.6%). On the 2025 sales, the two measures are almost identical by channel (from 48.1% to 48.4%), because within a channel the margin rate hardly depends on the amount of the line: the gap in the example worked by hand is for teaching; it is smaller on our data.

```python
print("average of the rates:", round(np.mean([5 / 10, 30 / 100, 60 / 200]) * 100, 1), "% | ratio of sums:", round(95 / 310 * 100, 1), "%")
M = L.merge(P[["product_id", "purchase_cost"]], on="product_id"); M["margin"] = M["amount"] - M["quantity"] * M["purchase_cost"]
by = M.groupby("channel").apply(lambda g: pd.Series({"average of rates (%)": (g["margin"] / g["amount"]).mean() * 100, "ratio of sums (%)": g["margin"].sum() / g["amount"].sum() * 100}), include_groups=False)
print(by.round(2).to_string())
```
<!--output-->
```text
average of the rates: 36.7 % | ratio of sums: 30.6 %
         average of rates (%)  ratio of sums (%)
channel                                         
Shop                    48.26              48.33
Social                  48.20              48.43
Website                 48.08              48.24
```

### Solution 2.8

If we convert `Qty` to an integer before removing the repeated headers and the total row, the column still contains text ("Qty") and a blank:

```python
b = pd.read_csv("data/register_export_raw.csv", sep=";", encoding="cp1252", header=None, dtype=str, skip_blank_lines=False)
t = b.iloc[3:].reset_index(drop=True); t.columns = t.iloc[0]; t = t.iloc[1:]
try:
    t["Qty"].astype(int)
except Exception as e:
    print("before the cleaning:", type(e).__name__, "-", str(e)[:60])
t2 = t[t["Ticket no."] != "Ticket no."]; t2 = t2[t2["Qty"].notna()]
print("after the cleaning:", int(t2["Qty"].astype(int).sum()), "items")
```
<!--output-->
```text
before the cleaning: ValueError - cannot convert float NaN to integer
after the cleaning: 338 items
```

The error is **visible**: pandas stops instead of producing a wrong result. This is a good sign: a type conversion that fails is the simplest way to discover that a stray row is lingering in the data. Power Query does not stop: the "Changed Type" step would display `Error` cells, and the load would report the number of errors; do not replace them mechanically with empty values.

### Solution 2.9

```python
month = L["order_date"].dt.month
wide = L.pivot_table(index="channel", columns=month, values="amount", aggfunc="sum")
long = wide.reset_index().melt(id_vars="channel", var_name="month", value_name="amount")
back = long.pivot(index="channel", columns="month", values="amount")
print(wide.shape, "→", long.shape, "| identical after pivoting again:", bool(np.allclose(back.values, wide.values)), "| total:", round(long["amount"].sum(), 2))
```
<!--output-->
```text
(3, 12) → (36, 3) | identical after pivoting again: True | total: 1324763.72
```

The 3 × 12 cells become 36 rows; pivoting again gives back the starting table, and the total (\$1,324,763.72) is preserved.

### Solution 2.10

```python
mp = L.assign(month=L["order_date"].dt.month).pivot_table(index="month", columns="category", values="amount", aggfunc="sum").round(0)
cats = ["Cookware", "Home"]; names = ["January", "February", "March", "April"]
rows = [["2025 sales (in $)", None, None], [None, None, None], ["Month", *cats]]
for m in (1, 2, 3):
    rows.append([names[m - 1], *[float(mp.loc[m, c]) for c in cats]])
rows.append(["Subtotal Q1", *[float(sum(mp.loc[m, c] for m in (1, 2, 3))) for c in cats]])
rows.append([names[3], *[float(mp.loc[4, c]) for c in cats]])
messy = pd.DataFrame(rows)
print(messy.fillna("").to_string(header=False, index=False))
```
<!--output-->
```text
2025 sales (in $)                  
                                   
            Month Cookware     Home
          January  19475.0  27648.0
         February  15519.0  20964.0
            March  18695.0  24579.0
      Subtotal Q1  53689.0  73191.0
            April  20196.0  23997.0
```

```python
t = messy.iloc[3:].copy(); t.columns = messy.iloc[2]; t = t.rename(columns={"Month": "month"})
t = t[~t["month"].str.startswith("Subtotal")]
tidy = t.melt(id_vars="month", var_name="category", value_name="amount")
expected_total = float(messy.iloc[3:, 1:].astype(float).sum().sum() - messy.iloc[6, 1:].astype(float).sum())
print(tidy.shape, "| total preserved:", float(tidy["amount"].sum()) == expected_total)
```
<!--output-->
```text
(8, 3) | total preserved: True
```

The steps are those Power Query performs: skip the first two rows, promote the header, **remove the subtotal rows** (otherwise the total is counted twice), unpivot. The control compares the total of the tidy table with the total of the detail rows.

### Solution 2.11

```python
S = L.head(2000).copy()
S.loc[S.index[:7], "customer_id"] = 999999                     # unknown customers
S.loc[S.index[10:14], "order_date"] = pd.Timestamp("2024-12-30")     # dates outside the period
S = pd.concat([S, S.iloc[20:23]], ignore_index=True)           # duplicates
S.loc[S.index[40:45], "channel"] = "Shop "                     # misspelled channels
ns = len(S) + 1; ref_total = float(L.head(2000)["amount"].sum())
r = lambda c: f"S!{c}2:{c}{ns}"
F = {"unknown customers": f"=SUMPRODUCT(--ISNA(MATCH({r('D')},Customers!A2:A6001,0)))",
     "dates outside the period": f'=COUNTIFS({r("C")},"<"&DATE(2025,1,1))+COUNTIFS({r("C")},">"&DATE(2025,12,31))',
     "duplicates": f"=ROWS({r('A')})-COUNTA(UNIQUE({r('A')}))",
     "channels outside the list": f'=ROWS({r("E")})-COUNTIFS({r("E")},"Website")-COUNTIFS({r("E")},"Shop")-COUNTIFS({r("E")},"Social")',
     "total (gap to the reference)": f"=SUM({r('M')})-{ref_total}"}
res = T.evaluate(F, {"S": S, "Customers": C})
for k, v in res.items():
    print(f"{k:30s}{T.fmt(v)}")
```
<!--output-->
```text
unknown customers             7
dates outside the period      4
duplicates                    3
channels outside the list     5
total (gap to the reference)  84.16
```

The table "defect → control": **unknown customers** → control 1 (7); **dates in 2024** → control 2 (4); **duplicates** → control 3 (3 rows; they also raise the total by \$84.16, so control 5 sees them); **misspelled channels** → control 4 (5). The control of the **total** sees only the defects that change the sum (here, the duplicates): it is necessary, but **insufficient** on its own.

### Solution 2.12

```python
channels = ["Shop", "Website", "Social"]
F = {}
for c in channels:
    F[f"rev|{c}"] = f'=SUMIFS({R("M")},{R("E")},"{c}")'
    F[f"nb|{c}"] = f'=COUNTA(UNIQUE(FILTER({R("B")},{R("E")}="{c}")))'
res = T.evaluate(F, {"Lines": L})
exc = {c: res[f"rev|{c}"] / res[f"nb|{c}"] for c in channels}
con = sqlite3.connect("data/shop.db")
sql = pd.read_sql("""SELECT o.channel, ROUND(SUM(l.amount) / COUNT(DISTINCT o.order_id), 4) AS order_value FROM order_lines l JOIN orders o ON o.order_id = l.order_id
                     WHERE o.order_date >= '2025-01-01' GROUP BY o.channel""", con).set_index("channel")["order_value"]
pdp = L.groupby("channel").apply(lambda g: g["amount"].sum() / g["order_id"].nunique(), include_groups=False)
print({c: round(exc[c], 2) for c in channels}); print("largest gaps: SQL", round(max(abs(exc[c] - sql[c]) for c in channels), 4), "| pandas", round(max(abs(exc[c] - pdp[c]) for c in channels), 4))
```
<!--output-->
```text
{'Shop': 103.08, 'Website': 101.63, 'Social': 102.44}
largest gaps: SQL 0.0 | pandas 0.0
```

The three tools give the same average order values: **\$103.08** in the Shop, **\$101.63** on the Website, **\$102.44** for Social. The equivalent DAX measure, placed in a pivot table by channel, is evaluated channel by channel (not run):

```text
Average Order Value := DIVIDE ( SUM ( Lines[amount] ), DISTINCTCOUNT ( Lines[order_id] ) )
```

In Google Sheets, `QUERY` gives the revenue; it must then be divided by the number of distinct orders, which another formula provides (not run, syntax to be checked):

```text
=QUERY(Lines!A1:M, "select E, sum(M) where E is not null group by E", 1)
=COUNTUNIQUE(FILTER(Lines!B2:B, Lines!E2:E = "Website"))
```
