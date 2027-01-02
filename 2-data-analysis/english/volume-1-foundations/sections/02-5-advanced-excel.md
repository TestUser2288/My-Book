## 2.5 ➕ Going further: advanced Excel

> 🧭 **Supplementary section.** It presents what Excel can do beyond the spreadsheet: a linked **data model** (Power Pivot), a language of **measures** (DAX), **automation** (VBA macros, Office Scripts), then it answers the question that ends every Excel course: **when should you leave it?** None of the components in this section could be run on the machine that produced the book: the DAX, VBA and Office Scripts code is **not run** and its syntax is **to be checked**; each time, we give the **expected result**, computed with pandas or SQL.

```python hide
import os, sys, sqlite3, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import style as S
import tools_ch02 as T

S.setup()
L, P, C = T.load_2025()
orders = pd.read_csv("data/orders.csv", parse_dates=["order_date"])
lines = pd.read_csv("data/order_lines.csv")
everything = lines.merge(orders[["order_id", "order_date", "customer_id", "channel"]], on="order_id")
everything["year"] = everything["order_date"].dt.year
```

### 2.5.1 Power Pivot and the data model

A classic pivot table works on **a single table**. But a company's data are spread over several tables: the sales lines (the **facts**, numerous events), the product catalog and the customer list (the **dimensions**, objects described once). Instead of adding columns to the sales table with `XLOOKUP` (2.1.6), Excel lets you **declare relationships** between tables in a **data model** (the component is called *Power Pivot*), then build a pivot table that draws on several tables at once.

A relationship links a column of the fact table to the **key** of a dimension: `Lines[product_id]` to `Products[product_id]`. It is of the **many-to-one** type (many sales lines for one product). For it to work, the key on the "one" side must be **unique**: this is what section 2.3.5 taught us to check (a product's name is not unique, its identifier is).

```python hide-code
print("relationship Lines → Products : unique identifiers in the catalog:", bool(P["product_id"].is_unique), "| lines without a known product:", int((~L["product_id"].isin(P["product_id"])).sum()))
print("relationship Lines → Customers: unique customer identifiers:", bool(C["customer_id"].is_unique), "| lines without a known customer:", int((~L["customer_id"].isin(C["customer_id"])).sum()))
print("sales lines:", T.fmt(len(L)), "| products:", len(P), "| customers:", T.fmt(len(C)))
```
<!--output-->
```text
relationship Lines → Products : unique identifiers in the catalog: True | lines without a known product: 0
relationship Lines → Customers: unique customer identifiers: True | lines without a known customer: 0
sales lines: 29,827 | products: 120 | customers: 6,000
```

Both relationships are **sound**: the identifiers on the "one" side are unique, and no sales line refers to an unknown product or customer (no "orphan" rows). This is the **integrity check** to make before declaring a relationship: Excel refuses a relationship whose key is duplicated on both sides, but orphan rows give no message, and their sales are filed under "(blank)".

```python hide
fig, ax = plt.subplots(figsize=(6.6, 3.6))
ax.set_xlim(0, 10); ax.set_ylim(5.4, 0); ax.axis("off")
def table(x, y, w, title, cols, color, key=0):
    h = 0.5 + 0.34 * len(cols)
    ax.add_patch(plt.Rectangle((x, y), w, h, fc="white", ec=S.AXIS, lw=1))
    ax.add_patch(plt.Rectangle((x, y), w, 0.42, fc=color, ec="none", alpha=0.25))
    ax.text(x + w / 2, y + 0.21, title, ha="center", va="center", fontsize=9, weight="bold", color=S.INK)
    for i, c in enumerate(cols):
        ax.text(x + 0.12, y + 0.65 + 0.34 * i, c, va="center", fontsize=7.6, color=S.INK, weight="bold" if i == key else "normal")
    return (x, y, w, h)
f = table(3.55, 0.3, 2.9, "Lines (facts)", ["line_id", "product_id", "customer_id", "order_date", "quantity", "amount"], S.BLUE)
p = table(0.15, 0.3, 2.7, "Products", ["product_id", "product_name", "category", "selling_price", "purchase_cost"], S.AQUA)
c = table(7.15, 0.3, 2.7, "Customers", ["customer_id", "city", "birth_year", "acquisition_channel", "loyalty_card"], S.ORANGE)
d = table(3.55, 3.45, 2.9, "Calendar", ["date", "month", "quarter", "year"], S.VIOLET)
for (x1, y1), (x2, y2) in [((2.85, 1.35), (3.55, 1.35)), ((7.15, 1.35), (6.45, 1.35)), ((5.0, 3.45), (5.0, 2.88))]:
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color=S.INK2, lw=1.3))
for (x, y, t) in [(2.97, 1.15, "1"), (3.43, 1.15, "∞"), (7.03, 1.15, "1"), (6.57, 1.15, "∞"), (5.2, 3.3, "1"), (5.2, 3.0, "∞")]:
    ax.text(x, y, t, fontsize=8, color=S.INK2, ha="center", va="center")
S.save(fig, "ch02-model.png")
```
<!--output-->
```text
figure: ch02-model.png
```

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
Revenue LY := CALCULATE ( [Revenue], SAMEPERIODLASTYEAR ( 'Calendar'[date] ) )
Growth := DIVIDE ( [Revenue] - [Revenue LY], [Revenue LY] )
```

A few lines deserve an explanation. `CALCULATE` **modifies the filter context** before evaluating its first expression: `CALCULATE ( [Revenue], Lines[channel] = "Website" )` computes the revenue **as if** the table were filtered on the Website, whatever the cell where you put it. `SUMX` **iterates** over each row of the table, computes an expression (`RELATED` fetches the cost from the `Products` table through the relationship), then adds up: it is the calculation of the margin in section 2.1.6, without the additional column. `DIVIDE` returns a blank result, instead of an error, when the denominator is zero. `SAMEPERIODLASTYEAR` shifts the date context by one year ("LY" stands for *last year*): it is one of the **time intelligence** functions, which require a complete `Calendar` table, without gaps, and of course the sales of both years in the model.

The expected results, computed with pandas on the same workbook (and on all years for the comparison with 2024):

```python hide-code
rev = L["amount"].sum()
mm = L.merge(P[["product_id", "purchase_cost"]], on="product_id")
margin = (mm["amount"] - mm["quantity"] * mm["purchase_cost"]).sum()
rev24 = everything.loc[everything["year"] == 2024, "amount"].sum(); rev25 = everything.loc[everything["year"] == 2025, "amount"].sum()
print("Revenue            :", T.fmt(rev))
print("Website Revenue    :", T.fmt(L.loc[L["channel"] == "Website", "amount"].sum()))
print("Margin             :", T.fmt(margin))
print("Margin %           :", T.fmt(margin / rev * 100) + "%")
print("Distinct Customers :", T.fmt(L["customer_id"].nunique()))
print("Average Order Value:", T.fmt(rev / L["order_id"].nunique()), "$ (" + T.fmt(L["order_id"].nunique()), "orders)")
print("Revenue LY (2024)  :", T.fmt(rev24))
print("Growth             :", T.fmt((rev25 / rev24 - 1) * 100) + "%")
```
<!--output-->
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
