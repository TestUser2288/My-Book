## 2.2 Pivot tables and pivot charts

The **pivot table** (Excel writes *PivotTable*) is Excel's most powerful tool for an analyst: it summarizes thousands of rows in a table of a few rows and columns, **without writing a single formula**, and it can be rearranged in two clicks of the mouse. It is what answers the owner's question: "by category and by month, what did we sell?". This section explains how it reasons, how to build it, and above all how **not to take what it displays on trust**.

> ⚠️ **What is checked, and what is not.** The pivot table is an object specific to Excel, which our checking tool cannot build. For each pivot table in this section, we therefore give **three things**: a description of the steps, the **result the pivot table should display** (computed in pandas with `pivot_table`), and a **cross-check with `SUMIFS` formulas** computed by LibreOffice. If your pivot table displays something else, the pivot table (or its source) is at fault.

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
R = lambda c: f"Lines!{c}2:{c}{n}"
cats = sorted(L["category"].unique())
channels = ["Shop", "Social", "Website"]
months = pd.period_range("2025-01", "2025-12", freq="M")
F = {}
for c in cats:
    for k in channels:
        F[f"cc|{c}|{k}"] = f'=SUMIFS({R("M")},{R("I")},"{c}",{R("E")},"{k}")'
for c in cats:
    for m in months:
        d1, d2 = m.start_time, (m + 1).start_time
        F[f"cm|{c}|{m}"] = (f'=SUMIFS({R("M")},{R("I")},"{c}",{R("C")},">="&DATE({d1.year},{d1.month},1),{R("C")},"<"&DATE({d2.year},{d2.month},1))')
extra = {"TextNumbers": [["amount"], ["12.5"], ["30"], ["7"]]}
F["text_sum"] = "=SUM(TextNumbers!A2:A4)"
F["text_count"] = "=COUNTA(TextNumbers!A2:A4)"
F["value_sum"] = "=SUMPRODUCT(VALUE(TextNumbers!A2:A4))"
res = T.evaluate(F, {"Lines": L}, extra=extra)
```

### 2.2.1 The principle: rows, columns, values, filters

A pivot table takes a **data table** (one row per observation, one column per variable) and groups it according to **four areas** that you fill by dragging fields:

- **Rows**: the fields whose distinct values each become a row of the table (for example `category`);
- **Columns**: the fields whose distinct values each become a column (for example `channel`);
- **Values**: the field to aggregate (for example `amount`) and the **way** to aggregate it: sum, count, average, minimum, maximum...;
- **Filters**: fields that restrict the rows taken into account (for example `promo_code`), without appearing in the table.

For each combination (row, column), the pivot table takes the rows of the data that have these values and applies the aggregation to them. This is exactly the operation that `SUMIFS` performs cell by cell; the pivot table does it **for all the cells at once**.

```python hide
fig, ax = plt.subplots(figsize=(6.6, 2.7))
ax.set_xlim(0, 10); ax.set_ylim(4.3, 0); ax.axis("off")
def area(x, y, w, h, title, items, color):
    ax.add_patch(plt.Rectangle((x, y), w, h, fc="white", ec=S.AXIS, lw=1))
    ax.add_patch(plt.Rectangle((x, y), w, 0.45, fc=color, ec="none", alpha=0.18))
    ax.text(x + 0.12, y + 0.23, title, va="center", fontsize=8.5, weight="bold", color=S.INK)
    for i, t in enumerate(items):
        ax.add_patch(plt.Rectangle((x + 0.15, y + 0.6 + 0.5 * i), w - 0.3, 0.38, fc="#f3f2ee", ec=S.AXIS, lw=0.6))
        ax.text(x + 0.3, y + 0.79 + 0.5 * i, t, va="center", fontsize=8, color=S.INK)
ax.add_patch(plt.Rectangle((0, 0), 3.3, 4.2, fc="white", ec=S.AXIS, lw=1))
ax.text(0.15, 0.25, "PivotTable Fields", fontsize=8.5, weight="bold", va="center", color=S.INK)
for i, t in enumerate(["order_date", "channel", "promo_code", "product_name", "category", "quantity", "amount"]):
    ax.add_patch(plt.Rectangle((0.15, 0.55 + 0.52 * i), 3.0, 0.4, fc="#f3f2ee", ec=S.AXIS, lw=0.6)); ax.text(0.3, 0.75 + 0.52 * i, "☐ " + t, va="center", fontsize=8, color=S.INK)
area(3.6, 0, 3.0, 1.95, "Filters", ["promo_code"], S.MUTED)
area(6.8, 0, 3.0, 1.95, "Columns", ["channel"], S.ORANGE)
area(3.6, 2.15, 3.0, 2.05, "Rows", ["category"], S.AQUA)
area(6.8, 2.15, 3.0, 2.05, "Values", ["Sum of amount"], S.BLUE)
S.save(fig, "ch02-pivot-fields.png")
```
<!--output-->
```text
figure: ch02-pivot-fields.png
```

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

```python hide-code
grid = pd.DataFrame({k: [res[f"cc|{c}|{k}"] for c in cats] for k in channels}, index=cats)
gap = float((grid - pt.loc[cats, channels]).abs().max().max())
print("18 SUMIFS cells against the pivot table: largest gap", round(gap, 6), "$")
print("sum of the 18 cells:", T.fmt(float(grid.values.sum())), "| total of the source:", T.fmt(L["amount"].sum()))
```
<!--output-->
```text
18 SUMIFS cells against the pivot table: largest gap 0.0 $
sum of the 18 cells: 1,324,763.72 | total of the source: 1,324,763.72
```

The 18 cells are identical to the cent, and their sum matches the total of the source, **\$1,324,763.72**. The table is easy to read: Garden is the top category (\$353,954.64), ahead of Home (\$304,614.00) and Décor (\$258,742.33); the Website accounts for \$617,715.45, ahead of the Shop (\$560,973.91).

```python hide
pt_rows = [["Sum of amount", "Column Labels", None, None, None], ["Row Labels", "Shop", "Social", "Website", "Grand Total"]]
for c in cats + ["Total"]:
    pt_rows.append([c if c != "Total" else "Grand Total"] + [float(pt.loc[c, k]) for k in channels + ["Total"]])
T.mockup("figures/ch02-pivot-table.png", pt_rows, letters=["A", "B", "C", "D", "E"], widths=[18, 13, 11, 12, 14], active="A3", tabs=("Pivot", "Lines"), highlight=["A2:E2", "A9:E9"])
print("figure: ch02-pivot-table.png")
```
<!--output-->
```text
figure: ch02-pivot-table.png
```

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

```python hide-code
mg = pd.DataFrame({c: [res[f"cm|{c}|{m}"] for m in months] for c in cats}, index=months)
print("72 SUMIFS cells (6 categories × 12 months) against the pivot table: largest gap", round(float((mg - mp.loc[months, cats]).abs().max().max()), 6), "$")
print("sum of the 72 cells:", T.fmt(float(mg.values.sum())))
```
<!--output-->
```text
72 SUMIFS cells (6 categories × 12 months) against the pivot table: largest gap 0.0 $
sum of the 72 cells: 1,324,763.72
```

The 72 formulas (one per cell, with date bounds `">="&DATE(…)` and `"<"&DATE(…)`) give the same values as the grouping. If you want a summary by quarter: \$251,609 in the first quarter, \$310,783 in the second, \$314,572 in the third and \$447,800 in the fourth.

```python hide-code
quarters = L.groupby(L["order_date"].dt.quarter)["amount"].sum()
_tl = pt.div(pt["Total"], axis=0) * 100
print("by quarter:", {int(k): int(round(v)) for k, v in quarters.items()})
print("share of the Shop by category: from", round(float(_tl["Shop"].drop("Total").min()), 1), "to", round(float(_tl["Shop"].drop("Total").max()), 1), "% | of the Website: from", round(float(_tl["Website"].drop("Total").min()), 1), "to", round(float(_tl["Website"].drop("Total").max()), 1), "%")
```
<!--output-->
```text
by quarter: {1: 251609, 2: 310783, 3: 314572, 4: 447800}
share of the Shop by category: from 41.4 to 43.2 % | of the Website: from 45.9 to 47.9 %
```

```python hide
fig, ax = plt.subplots(figsize=(6.6, 3.3))
bottom = np.zeros(12)
colors = [S.BLUE, S.ORANGE, S.AQUA, S.VIOLET, S.RED, S.MUTED]
for c, col in zip(cats, colors):
    ax.bar(range(12), mg[c].values / 1000, bottom=bottom, color=col, width=0.72, label=c)
    bottom += mg[c].values / 1000
ax.set_xticks(range(12)); ax.set_xticklabels(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], fontsize=8)
ax.set_ylabel("revenue ($ thousand)"); ax.grid(axis="x", visible=False)
ax.legend(ncol=3, fontsize=8, loc="upper left")
S.save(fig, "ch02-pivot-chart.png")
```
<!--output-->
```text
figure: ch02-pivot-chart.png
```

![A pivot chart: 2025 revenue by month and by category (stacked). The same table as above, with all twelve months, drawn with matplotlib.](figures/ch02-pivot-chart.png)

A **pivot chart** is simply the chart of a pivot table: it follows its rows, columns and filters, and updates with it. It is a good exploration tool, less good for the final presentation (Volume IV of the series, Visualization and Communication).

> 📒 **Practice.** Workbook, chapter 2: application 2.5, exercise 2.6.

### 2.2.4 Showing proportions, calculating in a pivot table

For a field in the *Values* area, the *Show Values As* menu replaces the amounts with **proportions**: % of grand total, % of column total, % of row total, difference from a previous period, running total... They are computed from the same cells.

```python hide-code
tg = (pt / pt.loc["Total", "Total"] * 100)
tl = pt.div(pt["Total"], axis=0) * 100
print("% of grand total (Garden × Website):", round(tg.loc["Garden", "Website"], 1), "%  | Website (column):", round(tg.loc["Total", "Website"], 1), "%")
print("% of row total, Garden:", tl.loc["Garden", ["Shop", "Social", "Website"]].round(1).to_dict())
print("% of row total, all categories:", tl.loc["Total", ["Shop", "Social", "Website"]].round(1).to_dict())
```
<!--output-->
```text
% of grand total (Garden × Website): 12.5 %  | Website (column): 46.6 %
% of row total, Garden: {'Shop': 42.1, 'Social': 10.9, 'Website': 47.0}
% of row total, all categories: {'Shop': 42.3, 'Social': 11.0, 'Website': 46.6}
```

This changes everything in the reading. As a **% of grand total**, the Garden × Website cell is worth 12.5%: it is the largest cell, but this number mixes the size of the category with that of the channel. As a **% of row total**, we see that **all the categories are split between channels in roughly the same way** (from 41% to 43% for the Shop, from 46% to 48% for the Website): the channels do not specialize by category. The Website accounts for 46.6% of the total, the Shop 42.3%, Social 11.0%. Which proportion to choose depends on the question asked: **the right proportion is the one whose denominator matches the question**.

#### Calculated fields: beware of the ratio of sums

A **calculated field** adds to the pivot table a column defined by a formula on the other fields (for example `= margin / amount`). But the pivot table **sums first, then calculates**: a calculated field `margin / amount` gives the **ratio of the sums**, not the **average of the ratios** line by line. The two do not coincide:

```python hide-code
Mg = L.merge(P[["product_id", "purchase_cost"]], on="product_id")
Mg["margin"] = Mg["amount"] - Mg["quantity"] * Mg["purchase_cost"]
Mg["rate"] = Mg["margin"] / Mg["amount"]
t = pd.DataFrame({"average of line rates": Mg.groupby("category")["rate"].mean(),
                  "ratio of sums": Mg.groupby("category")["margin"].sum() / Mg.groupby("category")["amount"].sum()}) * 100
print(t.round(1).to_string())
```
<!--output-->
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

```python hide-code
dup = pd.concat([L, L.sample(500, random_state=1)])
print("duplicates: total of the source", T.fmt(L["amount"].sum()), "→ with 500 duplicated rows", T.fmt(dup["amount"].sum()), "| duplicated rows detected:", int(dup.duplicated("line_id").sum()))
print("numbers stored as text (12.5, 30, 7): SUM =", T.fmt(res["text_sum"]), "| COUNTA =", T.fmt(res["text_count"]), "| SUM after VALUE =", T.fmt(res["value_sum"]))
```
<!--output-->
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
