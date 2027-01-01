# Volume project and self-assessment — exercises and applications

> 🧭 This chapter of the workbook closes Volume I. It contains **the volume project**: a **complete first analysis**, from the raw file to the summary table, which you will hand to the owner; then the **self-assessment** (forty questions). It needs no new ideas: each step relies on a chapter of the book, and the totals are **cross-checked by at least two tools** (SQL, Python, R, spreadsheet).

## Volume project

### P.1 The brief

The owner writes to you: "*For the January meeting, I would like one page that compares the last quarter of 2025 with the same quarter of 2024, by channel: what we sold, how many orders, the average order value, what we refund in returns, and what we really earn. And I would like to be sure the numbers are right: the cash register software and the website do not always give the same totals.*"

You translate this into **five requirements**:

1. **A summary table** by channel (Shop, Website, Social): revenue, orders, average order value, return rate, gross margin, with the change in percent.
2. **Verified numbers**: every total obtained with at least two different tools, and a discrepancy that is explained or zero.
3. **A raw file under control**: the export from the shop's cash register (one week) is read, cleaned, then **reconciled** with the database.
4. **A readable workbook** that the owner can open and whose formulas are visible.
5. **A message** of five lines, one chart, and the list of what the analysis **does not say**.

The method follows eight steps, each relying on a chapter of the book:

| Step | Question | Section of the book |
|---|---|---|
| P.2 Understand | What does each table contain? What is its grain? | 5.1, 3.1 |
| P.3 Read the raw file | How do you go from a messy export to a tidy table? | 4.3, 2.3 |
| P.4 Reconcile | Do the cash register and the database say the same thing? | 3.2, 4.1 |
| P.5 Calculate the summary | What is the revenue by channel and by quarter? | 3.1, 3.4, 4.1, 4.2 |
| P.6 The metrics | Average order value, returns, margin: how do you calculate them without going wrong? | 1.5, 1.1 |
| P.7 The workbook | How do you deliver a table with verifiable formulas? | 2.1, 2.4 |
| P.8 The chart | What should you show? | 1.1 |
| P.9 The message | What do we say, and what can we not say? | 1.4, 5.3 |

> 📦 **The data.** `data/shop.db` (SQLite database), `data/register_export_raw.csv` (one week of the shop's cash register, messy), and the related CSV files. They are **simulated**: the truth is built in (docstring of `build/shop_data_a1.py`). Rates and amounts are fictional; sales tax is set at 20% **for illustration**.

### P.2 Step 1: understand the data

Before any calculation, check the **grain** of each table (what is one row?) and the keys that connect them (book, 3.1 and 5.1). A simple count is enough.

```python
import sqlite3, io
import numpy as np, pandas as pd

con = sqlite3.connect("data/shop.db")
for t in ["customers", "products", "orders", "order_lines", "returns", "daily_activity"]:
    n = con.execute(f"select count(*) from {t}").fetchone()[0]
    print(f"{t:20s} {n:>7,d} rows")
print("distinct orders in the lines:", con.execute("select count(distinct order_id) from order_lines").fetchone()[0])
print("lines per order on average:", round(con.execute("select count(*)*1.0/count(distinct order_id) from order_lines").fetchone()[0], 2))
```
<!--output-->
```text
customers              6,000 rows
products                 120 rows
orders                36,395 rows
order_lines           83,905 rows
returns                5,002 rows
daily_activity         1,096 rows
distinct orders in the lines: 36395
lines per order on average: 2.31
```

The **grain** is the order line: an order contains several lines, and a return concerns one line. Remember it: any calculation of a "number of orders" must count **distinct** orders, not lines.

### P.3 Step 2: read the raw register file

The register was set up with **European settings**: `cp1252` encoding, `;` separator, decimal comma, `dd/mm/yyyy` dates. The export also has three title lines, a header repeated on every "page", a total line, and empty cells. We open it without guessing anything (book, 4.3 and 2.3).

```python
with open("data/register_export_raw.csv", encoding="cp1252") as f:
    file_lines = f.read().splitlines()
print("lines in the file:", len(file_lines))
print(*file_lines[:5], sep="\n")
print("...")
print(file_lines[-1])
```
<!--output-->
```text
lines in the file: 289
Register export - Shop;;;;;;;
Period: 03/11/2025 to 09/11/2025;;;;;;;
;;;;;;;
Ticket no.;Date;Time;Item;Category;Qty;Unit price;Amount
T33133;03/11/2025;09:00;BOX RUSTIC;Home;2;52,43;104,86
...
;;;;;;Total;11561,47
```

We skip the three title lines, read everything as **text**, remove the total line (which we set aside for the cross-check) and the repeated headers, then convert the types explicitly.

```python
displayed_total = float(file_lines[-1].split(";")[-1].replace(",", "."))
body = "\n".join(file_lines[3:-1])
raw = pd.read_csv(io.StringIO(body), sep=";", dtype=str)
raw = raw[raw["Ticket no."] != "Ticket no."].copy()
raw.columns = ["ticket", "date", "time", "item", "category", "qty", "unit_price", "amount"]
raw["date"] = pd.to_datetime(raw["date"], format="%d/%m/%Y")
raw["qty"] = raw["qty"].astype(int)
for c in ["unit_price", "amount"]:
    raw[c] = raw[c].str.replace(",", ".").astype(float)
raw["item"] = raw["item"].str.capitalize()
raw["category"] = raw["category"].str.capitalize()
print(raw.shape, "| missing amounts:", int(raw["amount"].isna().sum()))
print("sum of the amounts present:", round(raw["amount"].sum(), 2), "| total displayed by the register:", displayed_total)
```
<!--output-->
```text
(280, 8) | missing amounts: 8
sum of the amounts present: 11250.01 | total displayed by the register: 11561.47
```

**Reading the result.** The file has 280 purchase lines, 8 of them with no amount. The amounts present add up to \$11,250.01, while the register displays \$11,561.47: **\$311.46** is missing, or 2.7% of the total.

The sum of the amounts we read **does not match** the displayed total: the gap comes from the empty cells. We do not fill them blindly: we look for the cause, then **reconcile** with a reliable source.

### P.4 Step 3: reconcile the register and the database

The same week exists in the database (the "Shop" channel, orders from November 3 to 9, 2025). We recalculate the total in SQL, line by line, and compare (book, 3.2 and 3.4).

```python
sql_week = """
select o.order_id, o.order_date, l.line_id, p.product_name, p.category, l.quantity, l.unit_price, l.discount_pct, l.amount
from orders o join order_lines l using (order_id) join products p using (product_id)
where o.channel = 'Shop' and o.order_date between '2025-11-03' and '2025-11-09'
"""
db = pd.read_sql(sql_week, con)
print("lines in the database:", len(db), "| lines in the export:", len(raw))
print("revenue in the database:", round(db["amount"].sum(), 2), "| total displayed by the register:", displayed_total)
raw["order_id"] = raw["ticket"].str[1:].astype(int)
missing = raw[raw["amount"].isna()]
print("tickets with a missing amount:", missing["order_id"].nunique())
```
<!--output-->
```text
lines in the database: 280 | lines in the export: 280
revenue in the database: 11561.47 | total displayed by the register: 11561.47
tickets with a missing amount: 8
```

**Reading the result.** The database contains exactly the same 280 lines as the export, and its revenue (\$11,561.47) is **equal to the total displayed by the register**. The 8 empty amounts concern 8 different tickets.

The total displayed by the register is **identical** to the one in the database: the register was right, and it is the **export** that lost some amounts. We can then restore the missing amounts from the database and check that the full sum matches exactly.

```python
key = ["order_id", "product_name", "quantity", "unit_price"]
raw2 = raw.rename(columns={"item": "product_name", "qty": "quantity"}).copy()
b = db.copy()
for d in (raw2, b):
    d["product_name"] = d["product_name"].str.capitalize()
    d["rank"] = d.groupby(key).cumcount()          # tells apart two identical lines of the same ticket
merged = raw2.merge(b[key + ["rank", "amount"]], on=key + ["rank"], how="left", suffixes=("", "_db"))
print("export lines with no match in the database:", int(merged["amount_db"].isna().sum()), "| lines after the merge:", len(merged))
merged["full_amount"] = merged["amount"].fillna(merged["amount_db"])
print("full sum:", round(merged["full_amount"].sum(), 2), "| register total:", displayed_total)
print("gap:", round(merged["full_amount"].sum() - displayed_total, 2))
```
<!--output-->
```text
export lines with no match in the database: 0 | lines after the merge: 280
full sum: 11561.47 | register total: 11561.47
gap: 0.0
```

**Reading the result.** No line of the export is without a match, and the full sum equals the register's total **exactly** (zero gap). The matching key includes a **rank** because two lines of the same ticket can be identical (same item, same quantity, same price): without it, the merge would duplicate lines and the total would be wrong.

> ✅ **Key takeaways.** A reconciliation has three steps: **count** (same lines?), **sum** (same total?), **explain** (where does the gap come from?). Here the gap came from empty cells in the export; the database, the source of truth, let us restore them.

### P.5 Step 4: the last-quarter summary, with three tools

We calculate the revenue and the number of orders for the **fourth quarter** (October to December) of 2024 and of 2025, by channel. The same question, put to **SQL**, to **pandas**, and to **R**, must give the same numbers (book, 3.4, 4.1, and 4.2).

```python
sql_q4 = """
select strftime('%Y', o.order_date) as year, o.channel, count(distinct o.order_id) as orders, round(sum(l.amount), 2) as revenue
from orders o join order_lines l using (order_id)
where strftime('%m', o.order_date) in ('10', '11', '12') and strftime('%Y', o.order_date) in ('2024', '2025')
group by year, o.channel order by o.channel, year
"""
q4_sql = pd.read_sql(sql_q4, con)
print(q4_sql.to_string(index=False))
```
<!--output-->
```text
year channel  orders   revenue
2024    Shop    1834 175280.54
2025    Shop    1846 185292.97
2024  Social     433  39807.02
2025  Social     511  51073.62
2024 Website    1846 175635.46
2025 Website    2155 211433.79
```

```python
orders = pd.read_sql("select * from orders", con, parse_dates=["order_date"])
lines = pd.read_sql("select * from order_lines", con)
x = lines.merge(orders[["order_id", "order_date", "channel", "customer_id", "promo_code"]], on="order_id")
x["year"], x["month"] = x["order_date"].dt.year, x["order_date"].dt.month
q4 = x[(x["month"] >= 10) & x["year"].isin([2024, 2025])]
q4_pd = q4.groupby(["channel", "year"]).agg(orders=("order_id", "nunique"), revenue=("amount", "sum")).round(2).reset_index()
print("pandas = SQL:", np.allclose(q4_pd["revenue"].values, q4_sql["revenue"].values) and (q4_pd["orders"].values == q4_sql["orders"].values).all())
```
<!--output-->
```text
pandas = SQL: True
```

**Reading the result.** SQL and pandas give the same six rows: in the fourth quarter of 2025, revenue is \$185,293 for the shop, \$51,074 for social media, and \$211,434 for the website.

```r
library(dplyr, warn.conflicts = FALSE)
folder <- Sys.getenv("DATA")
lines <- read.csv(file.path(folder, "order_lines.csv")); orders <- read.csv(file.path(folder, "orders.csv"))
x <- lines |> inner_join(orders, by = "order_id") |>
  mutate(year = as.integer(substr(order_date, 1, 4)), month = as.integer(substr(order_date, 6, 7))) |>
  filter(month >= 10, year %in% c(2024, 2025))
r <- x |> group_by(channel, year) |> summarise(orders = n_distinct(order_id), revenue = round(sum(amount), 2), .groups = "drop") |> arrange(channel, year)
print(as.data.frame(r))
```
<!--output-->
```text
  channel year orders   revenue
1    Shop 2024   1834 175280.54
2    Shop 2025   1846 185292.97
3  Social 2024    433  39807.02
4  Social 2025    511  51073.62
5 Website 2024   1846 175635.46
6 Website 2025   2155 211433.79
```

**Reading the result.** R finds the same totals (only the order of the columns and the row numbers differ). Three languages, one result: we can move on.

The three tools give the same totals. This is not a detail: if two tools disagree, **one of the two is calculating something else** (a different date filter, a join that duplicates rows, a rounding).

### P.6 Step 5: the metrics of the summary

We add the **average order value** (revenue divided by the number of orders), the **return rate** (lines returned over lines sold), the **gross margin**, and the change in percent. There are two pitfalls: the average order value of a total is not the average of the channels' average order values, and a margin is calculated **before tax** (book, 1.1 and 1.5).

```python
TAX = 0.20      # fictional sales tax rate, for illustration
products = pd.read_sql("select product_id, purchase_cost from products", con)
returns = pd.read_sql("select line_id, refund_amount from returns", con)
q4 = q4.merge(products, on="product_id").merge(returns, on="line_id", how="left")
q4["returned"] = q4["refund_amount"].notna()
q4["margin_bt"] = q4["amount"] / (1 + TAX) - q4["quantity"] * q4["purchase_cost"]      # bt = before tax
summ = q4.groupby(["channel", "year"]).agg(revenue=("amount", "sum"), orders=("order_id", "nunique"), lines=("line_id", "size"),
                                           returns=("returned", "sum"), margin=("margin_bt", "sum")).reset_index()
summ["average_order"] = summ["revenue"] / summ["orders"]
summ["return_rate"] = summ["returns"] / summ["lines"]
summ["margin_rate"] = summ["margin"] / (summ["revenue"] / (1 + TAX))
print(summ.round(3).to_string(index=False))
```
<!--output-->
```text
channel  year   revenue  orders  lines  returns    margin  average_order  return_rate  margin_rate
   Shop  2024 175280.54    1834   4154      107 53517.907         95.573        0.026        0.366
   Shop  2025 185292.97    1846   4266      150 58902.348        100.375        0.035        0.381
 Social  2024  39807.02     433   1003       81 11998.227         91.933        0.081        0.362
 Social  2025  51073.62     511   1185       90 16315.470         99.948        0.076        0.383
Website  2024 175635.46    1846   4261      371 53514.863         95.144        0.087        0.366
Website  2025 211433.79    2155   4911      419 67718.105         98.113        0.085        0.384
```

**Reading the result.** The website has the highest return rate (8.5% of the lines in 2025, against 3.5% for the shop and 7.6% for social media). The gross margin rate, before tax, is close to 38% for all three channels in 2025, and 36–37% in 2024.

```python
tot = q4.groupby("year").agg(revenue=("amount", "sum"), orders=("order_id", "nunique"), returns=("returned", "sum"), lines=("line_id", "size"))
tot["average_order"] = tot["revenue"] / tot["orders"]
average_of_averages = summ[summ["year"] == 2025]["average_order"].mean()
print("average order value 2025 (total):", round(tot.loc[2025, "average_order"], 2), "| average of the channels' averages:", round(average_of_averages, 2))
chg = summ.pivot(index="channel", columns="year", values="revenue")
print("change in revenue 2025 / 2024:", ((chg[2025] / chg[2024] - 1) * 100).round(1).to_dict(), "| total:", round((tot.loc[2025, "revenue"] / tot.loc[2024, "revenue"] - 1) * 100, 1))
```
<!--output-->
```text
average order value 2025 (total): 99.25 | average of the channels' averages: 99.48
change in revenue 2025 / 2024: {'Shop': 5.7, 'Social': 28.3, 'Website': 20.4} | total: 14.6
```

**Reading the result.** The average order value of the total (\$99.25) differs from the average of the channels' averages (\$99.48): the **weight of the orders** of each channel explains the gap, hence the rule of calculating the average order value on the totals. The quarter's revenue grows by 14.6%; the growth is 5.7% for the shop, 20.4% for the website, and 28.3% for social media. In dollars, the website contributes the most (+\$35,798).

### P.7 Step 6: the summary workbook

The owner wants a **workbook**, with formulas she can inspect. We put the aggregated data (channel × year) on one sheet and the summary on another, with real formulas; then we **have LibreOffice recalculate them** to check that the workbook displays the same numbers as Python (book, 2.1 and 2.4). Excel itself is not installed: the check is done with LibreOffice Calc.

```python
import sys, os, tempfile
sys.path.insert(0, "build")
import tools_xl as X
folder = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"))
data = [["channel", "year", "revenue", "orders", "returns", "lines"]] + [
    [r.channel, int(r.year), round(float(r.revenue), 2), int(r.orders), int(r.returns), int(r.lines)] for r in summ.itertuples()]
summary = [["Channel", "Revenue 2024", "Revenue 2025", "Change", "Average order 2025", "Return rate 2025"]]
for i, channel in enumerate(["Shop", "Social", "Website"], start=2):
    summary.append([channel, f'=SUMIFS(Data!C:C,Data!A:A,A{i},Data!B:B,2024)', f'=SUMIFS(Data!C:C,Data!A:A,A{i},Data!B:B,2025)',
                    f"=C{i}/B{i}-1", f'=C{i}/SUMIFS(Data!D:D,Data!A:A,A{i},Data!B:B,2025)',
                    f'=SUMIFS(Data!E:E,Data!A:A,A{i},Data!B:B,2025)/SUMIFS(Data!F:F,Data!A:A,A{i},Data!B:B,2025)'])
summary.append(["Total", "=SUM(B2:B4)", "=SUM(C2:C4)", "=C5/B5-1", None, None])
path = X.workbook(os.path.join(folder, "summary_Q4.xlsx"), {"Summary": summary, "Data": data})
val = X.values(X.recalculate(path), "Summary")
for row in val:
    print([round(v, 3) if isinstance(v, float) else v for v in row])
```
<!--output-->
```text
['Channel', 'Revenue 2024', 'Revenue 2025', 'Change', 'Average order 2025', 'Return rate 2025']
['Shop', 175280.54, 185292.97, 0.057, 100.375, 0.035]
['Social', 39807.02, 51073.62, 0.283, 99.948, 0.076]
['Website', 175635.46, 211433.79, 0.204, 98.113, 0.085]
['Total', 390723.02, 447800.38, 0.146, None, None]
```

```python
rev25 = summ[summ["year"] == 2025].set_index("channel")["revenue"]
ok = all(abs(val[i][2] - rev25[val[i][0]]) < 0.01 for i in range(1, 4))
print("workbook formulas = pandas results:", ok, "| formula for the change:", X.show("=C2/B2-1"))
print("formula for the 2025 revenue:", X.show(summary[1][2]))
```
<!--output-->
```text
workbook formulas = pandas results: True | formula for the change: =C2/B2-1
formula for the 2025 revenue: =SUMIFS(Data!C:C,Data!A:A,A2,Data!B:B,2025)
```

**Reading the result.** The workbook's formulas give the same values as pandas. The second line shows the formula as you would type it in Excel: `SUMIFS`, with the `,` separator. In an Excel set to another language, the same file would display a translated name, often with the `;` separator.

```python hide
pct = lambda v: f"{v * 100:.1f}%" if isinstance(v, float) else v
shown = [val[0]] + [[l[0], l[1], l[2], pct(l[3]), l[4], pct(l[5])] for l in val[1:]]
X.mockup("figures/ch10-summary-workbook.png", shown, widths=[10, 13, 13, 10, 18, 18], active="C2", formula=X.show(summary[1][2]), highlight=["B2:C4"], tabs=("Summary", "Data"))
```

![Mock-up of the summary workbook: the active cell contains the formula for the shop's 2025 revenue. Mock-up drawn with matplotlib from the values recalculated by LibreOffice, not a screenshot of Excel.](figures/ch10-summary-workbook.png)

> ⚠️ **Pitfall.** A workbook is reliable only if the **inputs** are separated from the **calculations** and the result is cross-checked. Here, the numbers displayed by the formulas are compared with those from pandas: without this comparison, a range error or a mistyped year in a formula would go unnoticed.

### P.8 Step 7: the chart

A single chart, which answers the owner's question: **what changed, and where?** We show the revenue by channel for the two quarters, with the change written above the bars (book, 1.1).

```python
import matplotlib.pyplot as plt
from style import setup, BLUE, ORANGE, MUTED
setup()
channels = ["Shop", "Social", "Website"]
fig, ax = plt.subplots(figsize=(6.4, 3.4))
l = np.arange(3); w = 0.36
r24 = [chg.loc[c, 2024] / 1000 for c in channels]; r25 = [chg.loc[c, 2025] / 1000 for c in channels]
ax.bar(l - w / 2, r24, w, color=MUTED, label="Q4 2024"); ax.bar(l + w / 2, r25, w, color=BLUE, label="Q4 2025")
for i, c in enumerate(channels):
    ax.text(i + w / 2, r25[i] + 3, f"{(r25[i] / r24[i] - 1) * 100:+.0f}%", ha="center", fontsize=9, color=BLUE)
ax.set_xticks(l); ax.set_xticklabels(channels); ax.set_ylabel("Revenue ($ thousand)"); ax.set_ylim(0, 250); ax.legend(frameon=False, loc="upper center", ncol=2)
ax.set_title("Fourth quarter: 2025 against 2024, by channel", loc="left"); ax.grid(axis="x", visible=False); ax.set_axisbelow(True)
fig.savefig("figures/ch10-summary-q4.png", dpi=200, bbox_inches="tight"); plt.close(fig)
print("figure written")
```
<!--output-->
```text
figure written
```

![Fourth-quarter revenue by channel, 2024 and 2025, with the change in percent.](figures/ch10-summary-q4.png)

### P.9 Step 8: the message to the owner

The message fits in five lines, each with **a number and its basis for comparison**, plus what the analysis does not say. Here is the template.

> **Subject: summary of the fourth quarter of 2025.**
> 1. The quarter's revenue is *X* dollars, up *a*% on the same quarter of 2024; the largest increase in dollars comes from channel *Y*.
> 2. The number of orders grows by *b*%; the average order value is *Z* dollars (calculated on the total, not on the average of the channels).
> 3. The return rate is *r*% of the lines, or *R* dollars refunded; it is higher on the website.
> 4. The gross margin (before tax) represents *m*% of revenue before tax.
> 5. The totals were cross-checked with SQL, pandas, and R, and the workbook with LibreOffice: no discrepancy.
>
> **What this analysis does not say:** *why* sales changed (promotions, season, advertising: see Volume III); whether the customers will come back; the margin after staff and delivery costs.

We fill in the template **by calculation**, not by hand, to avoid any copying error.

```python
t25, t24 = tot.loc[2025], tot.loc[2024]
by_channel = summ[(summ["year"] == 2025)].set_index("channel")
num = lambda x, nd=1: f"{x:,.{nd}f}"
gain = (chg[2025] - chg[2024])
refunded = q4.loc[q4["year"] == 2025, "refund_amount"].sum()
print(f"1) Revenue: ${num(t25['revenue'], 0)} ({(t25['revenue'] / t24['revenue'] - 1) * 100:+.1f}%); largest increase in dollars: {gain.idxmax()} (+${num(gain.max(), 0)})")
print(f"2) Orders: {(t25['orders'] / t24['orders'] - 1) * 100:+.1f}%; average order value: ${num(t25['average_order'], 2)}")
print(f"3) Return rate: {num(t25['returns'] / t25['lines'] * 100)}%, or ${num(refunded, 0)} refunded; the highest: {by_channel['return_rate'].idxmax()} ({num(by_channel['return_rate'].max() * 100)}%)")
print(f"4) Gross margin rate (before tax): {num(summ[summ['year'] == 2025]['margin'].sum() / (t25['revenue'] / (1 + TAX)) * 100)}%")
```
<!--output-->
```text
1) Revenue: $447,800 (+14.6%); largest increase in dollars: Website (+$35,798)
2) Orders: +9.7%; average order value: $99.25
3) Return rate: 6.4%, or $28,829 refunded; the highest: Website (8.5%)
4) Gross margin rate (before tax): 38.3%
```

### P.10 The limits of the study

- **A description, not an explanation.** The table says *what happened*, not *why*; promotion, season, and advertising act together (Volume III).
- **Only two quarters.** A change of a few percent over one quarter can be ordinary variation; it is not being compared with a trend over several years.
- **Margin assumptions.** The sales tax rate is fictional and the purchase cost is assumed constant; delivery and staff costs are not counted. Revenue and margin are calculated **before** returns are refunded.
- **Return rate measured on the lines sold** in the quarter, with returns **attached to the sale date**. A return arrives up to twenty days after the sale: here the file runs to January 19, 2026, so it is complete; on the day of a real early-January meeting, the returns of the last sales would be missing and the rate would be **underestimated**.
- **Simulated data.** Reality brings cases that this dataset does not contain (partial refunds, cancellations, duplicate orders).

### P.11 Variant: the satisfaction survey

The same approach applies to `data/satisfaction_survey.csv`: **read**, **clean** (duplicates, responses that are too fast), **calculate** a mean satisfaction and a recommendation metric (*Net Promoter Score*), then **doubt** (who responded?). Here is the short version.

```python
survey = pd.read_csv("data/satisfaction_survey.csv")
n0 = len(survey)
survey = survey.drop_duplicates(subset=[c for c in survey.columns if c != "response_id"])
n1 = len(survey)
survey = survey[survey["response_time_s"] >= 20]
print("raw responses:", n0, "| after duplicates:", n1, "| after responses that are too fast:", len(survey))
reco = survey["recommend_0_10"]
nps = ((reco >= 9).mean() - (reco <= 6).mean()) * 100
print("mean satisfaction:", round(survey["overall_satisfaction"].mean(), 2), "| NPS:", round(nps, 1))
inv = pd.read_sql("select distinct customer_id from orders where order_date >= '2025-01-01'", con)
print("customers invited:", len(inv), "| usable response rate:", round(len(survey) / len(inv) * 100, 1), "%")
```
<!--output-->
```text
raw responses: 958 | after duplicates: 931 | after responses that are too fast: 897
mean satisfaction: 3.58 | NPS: -21.1
customers invited: 3875 | usable response rate: 23.1 %
```

**Reading the result.** From 958 raw rows, we remove 27 duplicates, then 34 responses filled in within less than 20 seconds: 897 responses remain, for 3,875 invited customers, which is a usable response rate of 23.1% (24.0% before removing the responses that are too fast). The mean satisfaction is 3.58 out of 5 and the NPS is −21 points. **Careful**: these numbers describe the **respondents**, and nothing guarantees that they look like the customers (chapter 5, section 5.3); do not announce them as "customer satisfaction".

## Self-assessment

**How to use it.** Answer out loud or in writing **before** reading the solution, in one or two sentences. The solution tells you which sections to reread. Thirty-five correct answers out of forty mean that you have the volume well in hand; the questions on the optional sections (➕ 1.5, 2.5, 2.6, 3.5, 3.6, 4.5, 4.6, 5.4, 5.5) count if you have read them.

### Statistics Essentials (chapter 1)

1. Nine orders are worth 20, 25, 30, 35, 40, 45, 50, 60, and 260 dollars. Calculate the mean and the median. Which one do you give the owner to describe "a typical order", and why?
2. The first quartile of order values is \$20 and the third is \$40. What are the thresholds of the 1.5 interquartile range rule? Is an order of \$95 an "outlier"? Should it be deleted?
3. The average order value is \$100 with a standard deviation of \$40. What is the z-score of a \$180 order? If order values followed a normal distribution, what proportion would exceed \$180? Why is this answer probably wrong for our orders?
4. The return rate is 6%. Out of 200 lines sold, how many returns do you expect, and with what standard deviation?
5. A sample of 400 orders gives an average order value of \$100.40 and a standard deviation of \$85. Give the standard error and a 95% confidence interval for the mean.
6. How many people must be surveyed to estimate a proportion to within plus or minus 3 points, with 95% confidence, in the worst case?
7. Advertising spend and revenue are correlated (0.42), but the correlation falls to almost nothing within the same month. What happened, and what do you conclude?
8. A price rises by 20% then falls by 20%. Is the result the starting price? A return rate goes from 6% to 8%: by how much in points, and in percent? What average annual growth takes you from 100 to 121 in two years?

### Excel (chapter 2)

9. In `C2`, the formula `=B2*$F$1` is copied down to `C3`. What does it become, and why the `$`?
10. Write the formula that gives the revenue of the "Website" channel since October 1, 2025, from the `Lines` sheet (channel in column E, date in C, amount in M).
11. Name two pitfalls of `VLOOKUP` and the function that avoids them.
12. Column `A` contains ticket numbers such as `T33133`. How do you extract the number `33133` (as a number, not as text)?
13. What does `=EOMONTH(DATE(2025,11,15),0)` return? And `=DATE(2025,11,15)+30`?
14. A pivot table does not show yesterday's sales. What are the two most common causes?
15. Which workbook structure separates data, calculations, and presentation? Why avoid merged cells in a data table?
16. What do the "applied steps" of Power Query bring, compared with cleaning done by hand in a sheet?

### SQL (chapter 3)

17. Why can you not write `WHERE SUM(amount) > 1000`? Which clause should you use?
18. A column contains five values: 10, 20, NULL, 30, NULL. What are `COUNT(*)`, `COUNT(column)`, and `AVG(column)`?
19. How many customers in the database have **never** ordered? Write the query.
20. You join the table of days (one row per day, with the advertising spend) to the orders table (several per day), then sum the spend. What is the problem, and how large is the error for 2025?
21. Four products have sales of 90, 80, 80, and 70. Give `ROW_NUMBER`, `RANK`, and `DENSE_RANK`.
22. The revenue of three months is 100, 110, and 99. Which window function gives the change from the previous month? What are the values?
23. What is a CTE (`WITH`) for, and why do we check a SQL result with a second tool?
24. Why should you never build a query by pasting in text typed by a user, and what should you do instead?

### Python and R (chapter 4)

25. What is the difference between `loc` and `iloc`? Why are combined conditions written `(a) & (b)`, with parentheses?
26. Which reading arguments do you need for a European-style CSV file (semicolon, decimal comma, Windows accents)?
27. In 2025, how many order lines are there, and how many distinct orders? Which pandas function counts the distinct orders?
28. When joining two tables with pandas, how do you detect that a key is duplicated in the table you believe has no duplicates?
29. Translate into tidyverse: "keep the website's orders, add the amount before tax, group by month, sum".
30. When do you prefer the wide format, and when the long format? Which functions go from one to the other in pandas and in R?
31. Why might a notebook that "works on my machine" fail to rerun on a colleague's, and which habit avoids the problem?
32. Why is vectorization (NumPy, pandas, polars) preferable to a Python loop over the rows?

### Data Types, Data Collection, and Survey Design (chapter 5)

33. Classify by level of measurement: the satisfaction rating from 1 to 5, the city, the temperature in °C, the revenue. Which operations are allowed on each?
34. What is the grain of the `orders` table? Of the `order_lines` table? What do you risk by joining the two and summing a column of the first?
35. Why read an identifier such as `007421` as text?
36. Only 24% of the invited customers responded, with a mean of 3.64. Between which values can the mean of **all** the customers lie, with no other assumption?
37. Out of 50 recommendation answers (0 to 10), 20 are 9 or 10, 15 are 7 or 8, and 15 are 0 to 6. What is the NPS?
38. How many respondents for a margin of error of 3 points, and for 2 points?
39. Name four survey biases and a remedy for each.
40. An API answers "429": what does this code mean, and how should you behave? Why consult `robots.txt` before collecting a page?

## Solutions to the questions

For the numerical questions, let us **calculate** rather than trust our memory. The Excel formulas are checked with LibreOffice (Excel is not installed) and cross-checked with pandas.

```python
import numpy as np, pandas as pd, sqlite3, datetime as dt
from scipy.stats import norm

order_values = [20, 25, 30, 35, 40, 45, 50, 60, 260]
print("Q1  mean:", round(np.mean(order_values), 1), "| median:", np.median(order_values))
print("Q2  thresholds:", 20 - 1.5 * 20, "and", 40 + 1.5 * 20)
print("Q3  z =", (180 - 100) / 40, "| P(> 180) if normal:", round(1 - norm.cdf(2), 4))
print("Q4  expected returns:", 200 * 0.06, "| standard deviation:", round(np.sqrt(200 * 0.06 * 0.94), 2))
se = 85 / np.sqrt(400)
print("Q5  standard error:", round(se, 2), "| 95% CI:", round(100.4 - 1.96 * se, 1), "to", round(100.4 + 1.96 * se, 1))
print("Q6  n =", int(np.ceil(round(1.96 ** 2 * 0.25 / 0.03 ** 2, 6))))
print("Q8  1.2 x 0.8 =", round(1.2 * 0.8, 2), "| 6% -> 8%:", 2, "points,", round((8 / 6 - 1) * 100, 1), "% | annual growth:", round((1.21 ** 0.5 - 1) * 100, 1), "%")
print("Q36 bounds:", round(0.24 * 3.64 + 0.76 * 1, 2), "to", round(0.24 * 3.64 + 0.76 * 5, 2))
print("Q37 NPS:", (20 - 15) / 50 * 100, "points | Q38 n for 3 points:", int(np.ceil(round(1.96 ** 2 * 0.25 / 0.03 ** 2, 6))), ", for 2 points:", int(np.ceil(round(1.96 ** 2 * 0.25 / 0.02 ** 2, 6))))
```
<!--output-->
```text
Q1  mean: 62.8 | median: 40.0
Q2  thresholds: -10.0 and 70.0
Q3  z = 2.0 | P(> 180) if normal: 0.0228
Q4  expected returns: 12.0 | standard deviation: 3.36
Q5  standard error: 4.25 | 95% CI: 92.1 to 108.7
Q6  n = 1068
Q8  1.2 x 0.8 = 0.96 | 6% -> 8%: 2 points, 33.3 % | annual growth: 10.0 %
Q36 bounds: 1.63 to 4.67
Q37 NPS: 10.0 points | Q38 n for 3 points: 1068 , for 2 points: 2401
```

```python
con = sqlite3.connect("data/shop.db")
print("Q18 COUNT(*), COUNT(col), AVG:", con.execute("with t(v) as (values (10),(20),(NULL),(30),(NULL)) select count(*), count(v), avg(v) from t").fetchone())
print("Q19 customers with no order:", con.execute("select count(*) from customers c left join orders o on o.customer_id = c.customer_id where o.order_id is null").fetchone()[0])
right = con.execute("select round(sum(ad_spend)) from daily_activity where date >= '2025-01-01'").fetchone()[0]
wrong = con.execute("select round(sum(d.ad_spend)) from daily_activity d join orders o on o.order_date = d.date where d.date >= '2025-01-01'").fetchone()[0]
print("Q20 2025 spend:", right, "$ | after the join:", wrong, "$ | ratio:", round(wrong / right, 1))
print("Q21", con.execute("with t(p, v) as (values ('a',90),('b',80),('c',80),('d',70)) select p, row_number() over (order by v desc), rank() over (order by v desc), dense_rank() over (order by v desc) from t").fetchall())
print("Q22", con.execute("with t(m, v) as (values (1,100.0),(2,110.0),(3,99.0)) select m, round(v / lag(v) over (order by m) - 1, 3) from t").fetchall())
print("Q27 lines, distinct orders (2025):", con.execute("select count(*), count(distinct o.order_id) from orders o join order_lines l using (order_id) where o.order_date >= '2025-01-01'").fetchone())
```
<!--output-->
```text
Q18 COUNT(*), COUNT(col), AVG: (5, 3, 20.0)
Q19 customers with no order: 1194
Q20 2025 spend: 75995.0 $ | after the join: 2991731.0 $ | ratio: 39.4
Q21 [('a', 1, 1, 1), ('b', 2, 2, 2), ('c', 3, 2, 2), ('d', 4, 4, 3)]
Q22 [(1, None), (2, 0.1), (3, -0.1)]
Q27 lines, distinct orders (2025): (29827, 12946)
```

```python
import sys, os, tempfile
sys.path.insert(0, "build")
import tools_xl as X
lines = pd.read_excel("data/sales_2025.xlsx", sheet_name="Lines")
rows = [list(lines.columns)] + [[(v.date() if isinstance(v, pd.Timestamp) else (None if pd.isna(v) else (v.item() if hasattr(v, "item") else v))) for v in r] for r in lines.itertuples(index=False)]
f10 = '=SUMIFS(Lines!M:M,Lines!E:E,"Website",Lines!C:C,">="&DATE(2025,10,1))'
calc = [[f10, "=EOMONTH(DATE(2025,11,15),0)", "=DATE(2025,11,15)+30", '=VALUE(MID("T33133",2,10))']]
folder = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"))
res = X.values(X.recalculate(X.workbook(os.path.join(folder, "q.xlsx"), {"Calc": calc, "Lines": rows})), "Calc")[0]
expected = lines[(lines["channel"] == "Website") & (lines["order_date"] >= "2025-10-01")]["amount"].sum()
print("Q10 formula:", X.show(f10))
print("Q10 LibreOffice:", round(res[0], 2), "| pandas:", round(expected, 2))
serial = lambda n: n.date() if hasattr(n, 'date') else dt.date(1899, 12, 30) + dt.timedelta(days=int(n))      # Excel serial number -> date
print("Q12 MID(...):", res[3], "| Q13 EOMONTH:", serial(res[1]), "| +30 days:", serial(res[2]))
```
<!--output-->
```text
Q10 formula: =SUMIFS(Lines!M:M,Lines!E:E,"Website",Lines!C:C,">="&DATE(2025,10,1))
Q10 LibreOffice: 211433.79 | pandas: 211433.79
Q12 MID(...): 33133 | Q13 EOMONTH: 2025-11-30 | +30 days: 2025-12-15
```

**1.** Mean $62.8$ dollars, median **\$40** (code above). Give the **median**: the \$260 order pulls the mean up, while eight orders out of nine are \$60 or less. A skewed distribution is described by the median, together with the quartiles (1.1.1, 1.1.4).

**2.** Interquartile range $=40-20=20$; thresholds $20-1.5\times20=-10$ and $40+1.5\times20=70$. The \$95 order is above \$70: it is **flagged**, not deleted. First find out whether it is a typing error or a genuine large purchase; a genuine value stays in the analysis (and is discussed separately) (1.1.3).

**3.** $z=(180-100)/40=2$: the order is two standard deviations above the mean. For a normal distribution, the proportion above $z=2$ is about 2.3%. But order values are **skewed**, not normal: the rule does not apply, and you have to read the actual distribution (1.2.3, 1.2.4).

**4.** You expect $200\times0.06=12$ returns, with a standard deviation of $\sqrt{200\times0.06\times0.94}\approx3.4$: three or four returns more or fewer are no surprise (1.2.2).

**5.** Standard error $=85/\sqrt{400}=4.25$ dollars; 95% interval $\approx100.4\pm1.96\times4.25$, that is, from **92.1 to 108.7 dollars** (1.3.3).

**6.** $n=1.96^2\times0.25/0.03^2\approx1{,}067.1$, that is, **1,068** respondents, because you always round up (the worst case is $p=0.5$) (1.3.5).

**7.** Advertising spend and sales rise **together in November-December**: the **season** is a confounding variable. Within the same month, the correlation becomes almost zero: the raw number does not prove that advertising increases sales, and it does not prove that it has no effect either. To find out, you need a controlled comparison or an experiment (1.4.3, 1.4.6).

**8.** $1.2\times0.8=0.96$: you lose **4%**, and the starting price is not recovered. Going from 6% to 8% is an increase of **2 points**, or **33%** in relative terms. From 100 to 121 in two years, the average annual rate is $\sqrt{1.21}-1=10\%$ (1.5.1, 1.5.2).

**9.** It becomes `=B3*$F$1`: the reference `B2` is **relative** (it follows the copy), `$F$1` is **absolute** (the rate stays anchored to the same cell) (2.1.2).

**10.** The formula is:

```text
=SUMIFS(Lines!M:M,Lines!E:E,"Website",Lines!C:C,">="&DATE(2025,10,1))
```

Result recalculated by LibreOffice: \$211,433.79, identical to pandas (code above) (2.1.4).

**11.** (1) The lookup column must be the **first one on the left** of the table; (2) the column number is hard-coded and **breaks** when a column is inserted; (3) if you forget the last argument, the match is **approximate** and the result can be wrong without any error. `XLOOKUP` avoids these pitfalls; so does `INDEX` + `MATCH`, provided you write the final 0 of `MATCH` (2.1.6).

**12.** `=VALUE(MID(A2,2,10))`: `MID` extracts the text starting at the second character, `VALUE` converts it into a number. Result: 33133 (code above) (2.1.7).

**13.** `EOMONTH` returns **11/30/2025**; adding 30 to a date gives **12/15/2025**: a date is a number of days (if the cell shows 45991, give it a date format) (2.1.8).

**14.** (1) The pivot table **has not been refreshed** (it keeps a copy of the data); (2) its **source** is a fixed range that does not include the new rows, whereas an Excel table would grow by itself (2.2.5).

**15.** Three layers: raw **data**, **calculations**, **presentation**. Merged cells break sorting, filters, pivot tables, and the copying of formulas: in a data table, a row is an observation and a column a variable (2.4.1, 2.4.2).

**16.** The steps are **recorded and replayable**: you can rerun them on next month's file, reread them, correct them, and explain them. Manual cleaning in a sheet is neither reproducible nor traceable (2.3.1).

**17.** `WHERE` applies **before** aggregation, to rows; the sum does not exist yet. You filter an aggregate with **`HAVING`** (3.1.7).

**18.** `COUNT(*)` $=5$, `COUNT(column)` $=3$ (the `NULL` values are not counted), and `AVG(column)` $=20$ (mean of 10, 20, and 30; the `NULL` values are ignored, not treated as zeros) (3.1.8).

**19.** **1,194** customers.

```sql noexec
SELECT COUNT(*) FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE o.order_id IS NULL;
```

The `LEFT JOIN` keeps all the customers, and the `IS NULL` retains those who have no order (3.2.3).

**20.** Joining "one day" with "several orders" **repeats** the day's row as many times as there are orders on that day; the sum of the spend is therefore multiplied. For 2025, \$75,995 becomes \$2,991,731, about **39 times** too much. Aggregate **before** joining, or join tables with the same grain (3.2.6).

**21.** `ROW_NUMBER`: 1, 2, 3, 4 (the order of the two ties is arbitrary); `RANK`: 1, 2, 2, 4; `DENSE_RANK`: 1, 2, 2, 3 (3.3.3).

**22.** `LAG`: $v/\text{LAG}(v)-1$ gives **+10%** for the second month and **−10%** for the third (code above) (3.3.4).

**23.** A CTE **names a step**: the query reads from top to bottom, and each step can be checked on its own. We cross-check with a second tool because a join that duplicates rows, a shifted date filter, or a rounding falsifies a total **with no visible error** (3.4.1, 3.4.2).

**24.** Typed text can contain SQL (**injection**) and change the query, or even destroy data. Use **parameterized queries**: the query and the values are sent separately (3.5.7).

**25.** `loc` selects by **labels** (both ends included), `iloc` by **positions**. The operators `&` and `|` take precedence over comparisons: without parentheses, `a > 1 & b < 2` does not mean what you want, and `and`/`or` do not work on whole columns (4.1.4, 4.1.5).

**26.** `sep=";"`, `decimal=","`, and `encoding="cp1252"`, possibly with `dtype` (identifiers as text) and `parse_dates` (or an explicit conversion with the `dd/mm/yyyy` format) (4.1.3, 4.3.1).

**27.** **29,827** order lines for **12,946** distinct orders (code above). In pandas: `nunique()` (or `.drop_duplicates()` then `len`) (4.3.2).

**28.** With `merge(..., validate="m:1")`: pandas raises an error if the key on the right is not unique. You can also check beforehand: `table["key"].is_unique` or `table.duplicated("key").sum()` (4.3.3).

**29.** If the `orders` table already holds the amount and the month of each order (4.2.3):

```r noexec
orders |>
  filter(channel == "Website") |>
  mutate(revenue_bt = amount / 1.2) |>
  group_by(month) |>
  summarise(revenue = sum(revenue_bt))
```

**30.** The **wide** format reads well (one column per month) and suits presentation tables; the **long** format (one row per observation) suits calculation, filtering, and charts. In pandas: `melt` (wide to long), `pivot` or `pivot_table` (long to wide); in R: `pivot_longer`, `pivot_wider` (4.3.4).

**31.** A notebook keeps a **hidden state**: you can run the cells out of order, or delete a cell that others depend on. The habit that protects you: **restart and run everything** from top to bottom before sharing, with relative paths and the input data provided (4.4.2, 4.4.3).

**32.** Vectorization applies the operation **to the whole column** in compiled code; a Python loop repeats the interpretation row by row, which is much slower on tens of thousands of rows (4.6.1).

**33.** **Satisfaction from 1 to 5**: ordinal (count, rank, median; the mean is debatable). **City**: nominal (count, mode). **Temperature in °C**: interval (differences and mean, but 20 °C is not "twice as hot" as 10 °C). **Revenue**: ratio (all operations, including ratios) (5.1.2).

**34.** The grain of `orders` is **one order**; that of `order_lines`, **one order line**. Joining the two and then summing a column of `orders` **multiplies** it by the number of lines in each order: this is double counting (5.1.4, 3.2.6).

**35.** An identifier is not a quantity: read as a number, `007421` becomes `7421` and the leading zeros are lost (and two distinct identifiers can become the same). Read identifiers as **text** (5.1.3).

**36.** With no assumption at all, the mean of all the customers lies between $0.24\times3.64+0.76\times1\approx1.63$ (if every nonrespondent were at the bottom) and $0.24\times3.64+0.76\times5\approx4.67$: the interval is very wide, and that is why we study **who** responded (5.3.4).

**37.** Promoters (9–10): $20/50=40\%$; detractors (0–6): $15/50=30\%$; **NPS $=+10$ points** (the 7–8 are "passives" and do not count) (5.3.6).

**38.** **1,068** respondents for ±3 points and **2,401** for ±2 points, in the worst case: dividing the margin of error by 1.5 takes 2.25 times as many responses (5.4.3).

**39.** For example: **selection bias** (draw at random from the population); **nonresponse** (send reminders, compare respondents with those invited, weight); **social desirability** (anonymity, neutral wording); **question wording and order** (pilot test, rotating the order). None of these corrections is perfect (5.4.4).

**40.** Code **429** means "too many requests": you have exceeded the **rate limit**. You wait (following the `Retry-After` header if there is one), space out the calls, and try again with an increasing delay. `robots.txt` states what the publisher allows programs to do; consulting it is a rule of **politeness** and legal prudence, to be completed by the site's terms of use (5.5.2 to 5.5.4).

## Your self-assessment grid

For each row: **I can explain it** / **I can do it** / **to review**.

| Skill | Where to work on it again |
|---|---|
| Summarize a variable: center, spread, shape, outliers | 1.1 |
| Choose a simple distribution and read a normal curve | 1.2 |
| Measure sampling error, calculate a confidence interval | 1.3 |
| Read a correlation and tell it apart from causation | 1.4 |
| Calculate percentages, growth rates, weighted averages, margins | 1.5 |
| Write Excel formulas (conditional, lookup, text, dates) | 2.1 |
| Build a pivot table | 2.2 |
| Import and transform with Power Query | 2.3 |
| Organize a reliable workbook and check it | 2.4 |
| Query a database: SELECT, WHERE, GROUP BY, HAVING | 3.1 |
| Join tables without duplicating rows | 3.2 |
| Use window functions | 3.3 |
| Structure a query with CTEs and check it | 3.4 |
| Work with a pandas DataFrame | 4.1 |
| Do the same thing with the tidyverse | 4.2 |
| Read, group, join, reshape data | 4.3 |
| Deliver a reproducible notebook | 4.4 |
| Recognize data types and levels of measurement, the grain of a table | 5.1 |
| Choose and evaluate a data source | 5.2 |
| Design a survey and correct its biases | 5.3, 5.4 |
| Carry out a first analysis from end to end | Volume project |
