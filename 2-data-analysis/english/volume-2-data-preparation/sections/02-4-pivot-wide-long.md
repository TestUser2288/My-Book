## 2.4 ➕ Going further: restructuring, pivot and unpivot

> 🧭 **Supplementary section.** It deals with an operation you meet as soon as a "homemade" spreadsheet enters the analysis: going from a **wide** table (one month per column) to a **long** table (one month per row) and back. The owner keeps the shop's stock in a spreadsheet of this kind; it is our test ground. Nothing that follows is needed for the rest of the volume.

The same information can be written in two ways. The **wide format** places each value of a variable in a different column (one column per month): it is the one we like to read, because the eye compares the columns, and the one that spreadsheets produce. The **long format** has **one row per observation** and one column per variable (a `month` column, a `stock` column): it is the one that analysis, charting, and joining tools want (Volume I, section 5.1.4 on "tidy tables"). Going from one to the other is a **change of grain**, with the same contents.

```python hide
fig, ax = plt.subplots(figsize=(7.6, 2.8)); ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 40)
def tab(x, y, headers, rows, colors, w=9, h=4.2):
    for j, e in enumerate(headers):
        ax.add_patch(plt.Rectangle((x + j * w, y), w, h, fc=colors, ec="white")); ax.text(x + j * w + w / 2, y + h / 2, e, ha="center", va="center", fontsize=7.5, weight="bold")
    for i, l in enumerate(rows):
        for j, v in enumerate(l):
            ax.add_patch(plt.Rectangle((x + j * w, y - (i + 1) * h), w, h, fc="white", ec="#cccccc")); ax.text(x + j * w + w / 2, y - (i + 1) * h + h / 2, str(v), ha="center", va="center", fontsize=7.5)
ax.text(1, 38, "Wide format: one column per month", fontsize=8.5, weight="bold", color=BLUE)
tab(1, 30, ["product", "Jan.", "Feb.", "Mar."], [["P001", 49, 41, 28], ["P002", 11, 0, 10]], "#cde2fb")
ax.text(52, 38, "Long format: one row per product and month", fontsize=8.5, weight="bold", color=ORANGE)
tab(52, 30, ["product", "month", "stock"], [["P001", 1, 49], ["P001", 2, 41], ["P001", 3, 28], ["P002", 1, 11], ["P002", 2, 0], ["P002", 3, 10]], "#fbd9cc", w=11)
ax.annotate("", xy=(51, 22), xytext=(39, 22), arrowprops=dict(arrowstyle="->", color=MUTED, lw=1.5)); ax.text(45, 24, "melt", ha="center", fontsize=8, color=MUTED)
ax.annotate("", xy=(39, 18), xytext=(51, 18), arrowprops=dict(arrowstyle="->", color=MUTED, lw=1.5)); ax.text(45, 14.5, "pivot", ha="center", fontsize=8, color=MUTED)
save(fig, "ch02-wide-long.png")
```
<!--output-->
```text
figure: ch02-wide-long.png
```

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

```python hide
NUM("n_long", len(long)); NUM("revenue_shop_jan", body.loc["Shop", "2025-01"]); NUM("revenue_total_wide", wide.loc["Total", "Total"])
```
<!--output-->
```text
NUM n_long 24
NUM revenue_shop_jan 39234.0
NUM revenue_total_wide 1164637.0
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

```python hide
vc_t = texts.value_counts()
NUM("n_out", vc_t["out"]); NUM("n_nd", vc_t["ND"]); NUM("n_dash", vc_t["—"]); NUM("n_number_text", vc_t["<number>"]); NUM("n_cells", cells.size)
NUM("n_stock_products", is_product.sum())
```
<!--output-->
```text
NUM n_out 120
NUM n_nd 49
NUM n_dash 22
NUM n_number_text 131
NUM n_cells 1440
NUM n_stock_products 120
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

```python hide
NUM("n_equal_stock", equal.sum()); NUM("n_m_stock", len(m)); NUM("n_stock_blanks", stock["stock"].isna().sum()); NUM("n_stockouts", (stock["stock"] == 0).sum())
```
<!--output-->
```text
NUM n_equal_stock 1440
NUM n_m_stock 1440
NUM n_stock_blanks 71
NUM n_stockouts 120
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

```python hide
NUM("n_cover", len(cover)); NUM("n_stock_lt", cover["stock_below_sales"].sum()); NUM("share_stock_lt", cover["stock_below_sales"].mean() * 100)
outs = cover[cover["stock"] == 0]; NUM("n_out_cover", len(outs)); NUM("share_out_sold", (outs["sold"] > 0).mean() * 100)
```
<!--output-->
```text
NUM n_cover 1369
NUM n_stock_lt 392
NUM share_stock_lt 28.634039444850256
NUM n_out_cover 120
NUM share_out_sold 100.0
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

```python hide
assert n_sql == {"default": len(stock) - int(stock["stock"].isna().sum()), "include nulls": len(stock)}
```

By default, `UNPIVOT` **silently drops the empty cells**: 1,369 rows, that is, the 1,440 cells minus the 71 unknown stocks. With `INCLUDE NULLS`, you get the 1,440 rows of `melt`. The two tools do the same thing, but not by default: counting the rows is what shows it.

In **Power Query** (Excel), the same operation is called "Unpivot Other Columns"; you can read it in the M language of the advanced editor. What follows is **not run** here (Power Query is not available on the machine that produced this book); the expected result is that of `melt` on the raw cells: 1,440 rows, in which "out", "ND", and "—" remain to be converted. (Power Query also drops the empty cells when it unpivots, but this sheet has none in the product rows.) Check the names of the steps and functions in the documentation of your version.

```python noexec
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
