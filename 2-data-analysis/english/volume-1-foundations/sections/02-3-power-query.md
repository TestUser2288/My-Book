## 2.3 Power Query for importing and transforming data

Every Monday, the owner receives the register export, opens it, deletes the title rows by hand, removes the total row, fixes the capitals, converts the commas into points... then starts all over again the following week. **Power Query** is the Excel tool that replaces these gestures with a **recorded recipe**: you build it once, and replay it in one click on each new export. This section explains its principle, shows the recipe on the register export, and checks each step with pandas.

> ⚠️ **What is checked, and what is not.** Power Query is a component of Excel (and of Power BI) that we could not run. The **scripts in the M language** in this section are therefore **not run** and their syntax is **to be checked** in your version. However, **each step is reproduced in pandas** on the real file `register_export_raw.csv`, with the number of rows at each step and a final control: these are the results your query should give.

### 2.3.1 The idea: a recipe of recorded steps

Power Query (*Data → Get Data*) opens an editor in which each transformation (removing rows, changing a type, splitting a column, merging two tables...) becomes an **applied step**, listed in a pane on the right. The set of steps is the **query**. Three properties set it apart from cleaning by hand:

- **it can be replayed**: on the next file, one click on *Refresh* redoes all the steps in the same order;
- **it can be read**: the steps have names, and you can see where a piece of data changed; the query is also a **document** of the processing (section 2.4);
- **it does not touch the source**: the original file stays intact, and the result is loaded into a sheet or into the data model.

Behind the interface, each step is a line of code in a functional language called **M**. You can ignore it at first (you click), and read it later to understand or correct a query.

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
```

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

```python hide-code
raw_bytes = open("data/register_export_raw.csv", "rb").read()
print("unreadable characters if we decode as UTF-8 instead of cp1252:", raw_bytes.decode("utf-8", errors="replace").count("�"))
wrong = pd.to_datetime(raw.iloc[4:, 1].dropna().iloc[:3])
print("dates 03/11/2025 read the American way:", [d.strftime("%B %d, %Y") for d in wrong.tolist()])
```
<!--output-->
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

```python hide-code
file_total = float(raw.iloc[-1, 7].replace(",", "."))
t["Corrected amount"] = t["Amount"].fillna((t["Qty"] * t["Unit price"]).round(2))
print("total announced by the export:", T.fmt(file_total), "| sum after repair:", T.fmt(t["Corrected amount"].sum()), "| gap:", T.fmt(t["Corrected amount"].sum() - file_total))
```
<!--output-->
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

```python hide
fig, ax = plt.subplots(figsize=(7.6, 3.1))
ax.set_xlim(0, 12); ax.set_ylim(4.4, 0); ax.axis("off")
ax.add_patch(plt.Rectangle((0, 0), 3.7, 4.3, fc="white", ec=S.AXIS, lw=1))
ax.text(0.15, 0.3, "Applied Steps", fontsize=9, weight="bold", va="center", color=S.INK)
steps = ["Source", "Removed Top Rows", "Promoted Headers", "Repeated headers filtered", "Total row removed", "Changed Type", "Cleaned text", "Corrected amount"]
for i, e in enumerate(steps):
    y = 0.65 + 0.46 * i
    ax.add_patch(plt.Rectangle((0.12, y), 3.45, 0.38, fc="#e8f1fc" if i == len(steps) - 1 else "#f3f2ee", ec=S.AXIS, lw=0.6))
    ax.text(0.28, y + 0.19, f"✓ {e}" if i < len(steps) - 1 else f"▶ {e}", fontsize=7.2, va="center", color=S.INK)
ax.add_patch(plt.Rectangle((3.95, 0), 7.95, 4.3, fc="white", ec=S.AXIS, lw=1))
ax.text(4.1, 0.3, "Preview of the result (280 rows)", fontsize=9, weight="bold", va="center", color=S.INK)
cols = ["Ticket no.", "Date", "Item", "Category", "Qty", "Corrected amount"]
xs = [4.1, 5.3, 6.5, 8.2, 9.4, 9.85]
for x, c in zip(xs, cols):
    ax.text(x, 0.8, c, fontsize=6.6, weight="bold", va="center", color=S.INK2)
ax.plot([4.05, 11.85], [1.0, 1.0], color=S.AXIS, lw=0.8)
for i, r in enumerate(t.head(7).itertuples(index=False)):
    vals = [r[0], r[1].strftime("%m/%d/%Y"), r[3], r[4], str(r[5]), T.fmt(r[8])]
    for x, v in zip(xs, vals):
        ax.text(x, 1.3 + 0.4 * i, v, fontsize=6.6, va="center", color=S.INK)
S.save(fig, "ch02-power-query.png")
```
<!--output-->
```text
figure: ch02-power-query.png
```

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

```python hide-code
prod_u = prod.drop_duplicates(["key", "register_price"])
m3 = t.merge(prod_u[["key", "register_price", "purchase_cost"]], left_on=["key", "Unit price"], right_on=["key", "register_price"], how="left")
m3["margin"] = m3["Corrected amount"] - m3["Qty"] * m3["purchase_cost"]
src = L[L["order_id"].isin(t["Ticket no."].str[1:].astype(int))]
print("after removing the catalog duplicates:", len(m3), "rows | without a match:", int(m3["purchase_cost"].isna().sum()))
print(f"margin for the week: ${T.fmt(m3['margin'].sum())} on ${T.fmt(m3['Corrected amount'].sum())} of sales")
print("cross-check with the database: lines", len(src), "| amount", T.fmt(src["amount"].sum()), "| control total of the file", T.fmt(file_total))
```
<!--output-->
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
