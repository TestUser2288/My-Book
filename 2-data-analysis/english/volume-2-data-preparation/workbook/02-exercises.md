# Chapter 2: Transforming and Merging Data — exercises and applications

> 🧭 This workbook chapter goes with chapter 2 of the book. The **applications** are small guided studies on the shop's data: each one states a goal, moves forward in short steps (at most twenty-five lines per block), and ends with a "**Your turn**" question, answered at the end of the chapter. The **exercises** are rated ⭐ (direct), ⭐⭐ (takes a little method), ⭐⭐⭐ (combines several sections). The solutions follow: try before you open them. Reading the register and website files, the joins, and the matching of the customer file **rely on the module `build/tools_ch02.py`**, which gathers the functions that the book builds step by step: the workbook can then focus on the questions rather than on copying the reading code again.

A single cell loads the libraries and the base tables (order lines, orders, products). The other cells depend on it; run it again if you start from scratch.

```python
import sys, os
import numpy as np, pandas as pd
sys.path.insert(0, "build")
import tools_ch02 as T          # the book's reading functions, gathered (see build/tools_ch02.py)
lines = pd.read_csv("data/order_lines.csv")
orders = pd.read_csv("data/orders.csv", parse_dates=["order_date"])
prod = pd.read_csv("data/products.csv")
print(len(lines), "lines |", len(orders), "orders |", len(prod), "products")
```
<!--output-->
```text
83905 lines | 36395 orders | 120 products
```

```python hide
NUM = T.NUM
```

## Applications

### Application 2.1 — Margin by channel and by quarter (section 2.1)

**Goal.** Compute the gross margin before tax of each line, then the margin rate by channel and by quarter in 2025, following the rule "a ratio for a group is a ratio of sums".

**Step 1: link the three tables.** We join the lines to the products (purchase cost) and to the orders (channel, date), declaring the cardinality of each join.

```python
x = lines.merge(prod[["product_id", "category", "purchase_cost"]], on="product_id", validate="m:1")
x = x.merge(orders[["order_id", "channel", "order_date"]], on="order_id", validate="m:1")
x["revenue_before_tax"] = x["amount"] / (1 + T.SALES_TAX)
x["margin_before_tax"] = x["revenue_before_tax"] - x["quantity"] * x["purchase_cost"]
x["year"], x["quarter"] = x["order_date"].dt.year, x["order_date"].dt.quarter
print(len(lines), "->", len(x), "lines | fictional sales tax:", T.SALES_TAX)
```
<!--output-->
```text
83905 -> 83905 lines | fictional sales tax: 0.2
```

**Step 2: the table.** Margin rate (margin / selling price before tax; Volume I, section 1.5.4) by channel (rows) and by quarter (columns), for 2025.

```python
margin_tab = x[x["year"] == 2025].groupby(["channel", "quarter"]).agg(revenue=("revenue_before_tax", "sum"), margin=("margin_before_tax", "sum"))
margin_tab["rate"] = margin_tab["margin"] / margin_tab["revenue"]
print(margin_tab["rate"].unstack("quarter").round(3).to_string())
```
<!--output-->
```text
quarter      1      2      3      4
channel                            
Shop     0.370  0.384  0.382  0.381
Social   0.369  0.389  0.378  0.383
Website  0.366  0.383  0.377  0.384
```

**Step 3: the check.** The margins of the groups must add up to the total margin of 2025.

```python
total_2025 = x.loc[x["year"] == 2025, "margin_before_tax"].sum()
print("sum of the groups:", round(margin_tab["margin"].sum(), 2), "| total margin:", round(total_2025, 2), "| equal:", bool(np.isclose(margin_tab["margin"].sum(), total_2025)))
```
<!--output-->
```text
sum of the groups: 419016.93 | total margin: 419016.93 | equal: True
```

> **Your turn.** Which pair (channel, quarter) has the lowest margin rate? For that pair, also compute the mean **of the rates of the lines**: is it equal to the margin rate? Why? *(Hint at the end of the chapter.)*

### Application 2.2 — Gaps between orders, dormant customers, and data leakage (sections 2.1.5 and 2.1.7)

**Goal.** Measure the time between a customer's orders, sort customers into classes, then see that a variable that looks into the future **cheats**.

**Step 1: one gap per order.** We build the table of order values (one row per order), sort it by customer and by date, and shift it by one row **within each customer**.

```python
baskets = lines.groupby("order_id", as_index=False)["amount"].sum().rename(columns={"amount": "order_value"})
baskets = baskets.merge(orders[["order_id", "customer_id", "order_date"]], on="order_id", validate="1:1")
baskets = baskets.sort_values(["customer_id", "order_date", "order_id"]).reset_index(drop=True)
g = baskets.groupby("customer_id")["order_date"]
baskets["gap_days"] = (baskets["order_date"] - g.shift()).dt.days
print(baskets["gap_days"].describe().round(1).to_string())
```
<!--output-->
```text
count    31589.0
mean        86.4
std        111.1
min          0.0
25%         17.0
50%         47.0
75%        110.0
max       1014.0
```

**Step 2: classes of customers.** The **average** gap of each customer, cut at bounds that we write down: under 30 days, 30 to 90, 90 to 180, 180 and over. Customers with a single order have **no** gap: they stay apart.

```python
avg_gap = baskets.groupby("customer_id")["gap_days"].mean()
classes = pd.cut(avg_gap, [0, 30, 90, 180, np.inf], right=False, labels=["< 30 d", "30-90 d", "90-180 d", "180 d and over"])
print(classes.value_counts(dropna=False).sort_index().to_string())
print("customers with no gap (a single order):", int(avg_gap.isna().sum()))
```
<!--output-->
```text
gap_days
< 30 d             180
30-90 d           1404
90-180 d          1319
180 d and over    1070
NaN                833
customers with no gap (a single order): 833
```

**Step 3: the leak.** On March 31, 2025, we want to predict who will order **again in 2025**. Two versions of the number of orders: before the cutoff, and in total.

```python
from sklearn.metrics import roc_auc_score
def leak_auc(cutoff):
    c = pd.Timestamp(cutoff)
    before = baskets[baskets["order_date"] <= c].groupby("customer_id").size().rename("before")
    total = baskets.groupby("customer_id").size().rename("total")
    future = baskets[(baskets["order_date"] > c) & (baskets["order_date"].dt.year == 2025)].groupby("customer_id").size().rename("future")
    t = pd.concat([before, total, future], axis=1).dropna(subset=["before"]).fillna(0)
    y = (t["future"] > 0).astype(int)
    return round(roc_auc_score(y, t["before"]), 3), round(roc_auc_score(y, t["total"]), 3), len(t)
print("cutoff on March 31: AUC 'before', AUC 'total', customers ->", leak_auc("2025-03-31"))
```
<!--output-->
```text
cutoff on March 31: AUC 'before', AUC 'total', customers -> (0.787, 0.902, 4225)
```

> **Your turn.** Run `leak_auc("2025-09-30")`. Does the gap between the two AUCs grow or shrink? Why? *(Hint at the end of the chapter.)*

### Application 2.3 — Checking a join (sections 2.2.2 and 2.2.5)

**Goal.** Write a function that checks a join, apply it to two joins, one **healthy** and the other **many-to-many**, and repair the second one.

**Step 1: the function.**

```python
def check_join(left, right, key, how="left"):
    r = left.merge(right, on=key, how=how, indicator=True)
    return {"before": len(left), "after": len(r), "duplicate keys on the right": int(right.duplicated(key).sum()),
            "no match": int((r["_merge"] == "left_only").sum())}
print("lines x products, on the id:", check_join(lines, prod[["product_id", "purchase_cost"]], "product_id"))
```
<!--output-->
```text
lines x products, on the id: {'before': 83905, 'after': 83905, 'duplicate keys on the right': 0, 'no match': 0}
```

**Step 2: the faulty join.** The register lines, joined to the products on the normalized **name**.

```python
register, ctrl = T.load_register()
products = T.load_products()
register["name_norm"] = register["item"].map(T.norm_text)
print("register x products, on the name:", check_join(register, products[["name_norm", "purchase_cost"]], "name_norm"))
```
<!--output-->
```text
register x products, on the name: {'before': 12678, 'after': 25356, 'duplicate keys on the right': 60, 'no match': 0}
```

**Step 3: the repair.** We add the 2025 price to the key, with a tolerance of one cent (the code writes 0.011 to absorb binary rounding), and count the lines that are unique, ambiguous, and without a candidate.

```python
c = register.reset_index().merge(products[["name_norm", "product_id", "price_2025"]], on="name_norm")
c = c[(c["unit_price"] - c["price_2025"]).abs() < 0.011]
n = c.groupby("index").size()
print("unique:", int((n == 1).sum()), "| ambiguous:", int((n > 1).sum()), "| no candidate:", len(register) - len(n))
```
<!--output-->
```text
unique: 12452 | ambiguous: 226 | no candidate: 0
```

> **Your turn.** Why does the key `(name, price)` not settle every line? What should be done with the remaining lines? *(Hint at the end of the chapter.)*

### Application 2.4 — Reading a January file and a December file (section 2.2.3)

**Goal.** See the schema drift between two register files, read them with the same function, and apply the control total.

**Step 1: look at the bytes.** The encoding and the header row differ.

```python
for f in ["register_2025-01.csv", "register_2025-12.csv"]:
    raw = open(os.path.join("data/register", f), "rb").read()
    header = raw.decode("utf-8-sig" if raw.startswith(b"\xef\xbb\xbf") else "cp1252").splitlines()[3]
    print(f, "| UTF-8 BOM:", raw.startswith(b"\xef\xbb\xbf"), "| header:", header[:70])
```
<!--output-->
```text
register_2025-01.csv | UTF-8 BOM: False | header: Ticket no.;Date;Time;Item;Category;Qty;Unit price;Amount
register_2025-12.csv | UTF-8 BOM: True | header: Ticket,Date,Time,Item,Category,Qty,Unit price,Discount (%),Amount
```

**Step 2: read both with the same function.** `T.read_register_file` detects the encoding, the separator, the decimal mark, and the date format (always day first: the register has European settings).

```python
d1, t1 = T.read_register_file("data/register/register_2025-01.csv")
d12, t12 = T.read_register_file("data/register/register_2025-12.csv")
for name, d, t in [("January", d1, t1), ("December", d12, t12)]:
    print(f"{name:9s} lines: {len(d):5d} | displayed total: {t:10.2f} | sum read: {d['amount'].sum():10.2f} | empty: {int(d['amount'].isna().sum())}")
print("discount filled in for January:", bool(d1["discount_pct"].notna().any()), "| for December:", bool(d12["discount_pct"].notna().any()))
```
<!--output-->
```text
January   lines:   955 | displayed total:   38882.41 | sum read:   37826.31 | empty: 36
December  lines:  1694 | displayed total:   73384.87 | sum read:   70924.34 | empty: 63
discount filled in for January: False | for December: True
```

**Step 3: rebuild.** Quantity × price × (1 − discount), taking the discount as zero when it is not written. What gap is left?

```python
for name, d, t in [("January", d1, t1), ("December", d12, t12)]:
    rebuilt = d["amount"].fillna((d["quantity"] * d["unit_price"] * (1 - d["discount_pct"].fillna(0) / 100)).round(2))
    print(name, "gap to the displayed total after rebuilding:", round(rebuilt.sum() - t, 2))
```
<!--output-->
```text
January gap to the displayed total after rebuilding: 351.63
December gap to the displayed total after rebuilding: 303.48
```

> **Your turn.** Why is the December gap smaller than the January one, in proportion? What is left in each case? *(Hint at the end of the chapter.)*

### Application 2.5 — Cleaning the website export (section 2.2.4)

**Goal.** Apply the book's filters to the website export, compare the monthly revenue with the database, and explain the gap.

**Step 1: read and flag.** `T.read_website` removes nothing: it adds columns that say whether the row is a test, an export duplicate, a canceled order.

```python
website, website_lines = T.read_website()
print("rows:", len(website), "| tests:", int(website["is_test"].sum()), "| duplicates:", int(website["is_duplicate"].sum()), "| canceled:", int((website["status_norm"] == "cancelled").sum()))
valid = website[~website["is_test"] & ~website["is_duplicate"]]
print("valid orders (canceled ones included):", len(valid))
```
<!--output-->
```text
rows: 6259 | tests: 60 | duplicates: 121 | canceled: 186
valid orders (canceled ones included): 6078
```

**Step 2: the monthly revenue.** With and without the canceled orders.

```python
valid = valid.assign(month=valid["datetime"].dt.month)
rev_with = valid.groupby("month")["total_num"].sum()
rev_without = valid[valid["status_norm"] != "cancelled"].groupby("month")["total_num"].sum()
print(pd.DataFrame({"with canceled": rev_with, "without canceled": rev_without}).round(0).T.to_string())
```
<!--output-->
```text
month                  1        2        3        4        5        6        7        8        9        10       11       12
with canceled     41358.0  34084.0  42308.0  43392.0  48614.0  50044.0  53634.0  37311.0  55538.0  56535.0  64851.0  90048.0
without canceled  40221.0  32746.0  40821.0  41828.0  47471.0  48555.0  52340.0  36278.0  54524.0  55000.0  62884.0  87496.0
```

**Step 3: the comparison with the database.**

```python
amt = lines.groupby("order_id")["amount"].sum()
b = orders[(orders["channel"] == "Website") & (orders["order_date"].dt.year == 2025)].assign(revenue=lambda d: d["order_id"].map(amt))
db_month = b.groupby(b["order_date"].dt.month)["revenue"].sum()
print('largest gap between the database and "with canceled":', round((db_month - rev_with).abs().max(), 2), '| with "without canceled":', round((db_month - rev_without).abs().max(), 2))
```
<!--output-->
```text
largest gap between the database and "with canceled": 0.0 | with "without canceled": 2552.4
```

> **Your turn.** What exactly are the monthly gaps between the database and "without canceled"? What do they correspond to? *(Hint at the end of the chapter.)*

### Application 2.6 — The sales table and its check (sections 2.2.6 to 2.2.8)

**Goal.** Build the sales table (register and website) with `T.sales_2025`, check it month by month against the database, and look for what is missing.

**Step 1: the table.**

```python
sales, register_ctrl = T.sales_2025()
sales["month"] = sales["date"].dt.month
print(len(sales), "lines |", sales.groupby("channel")["amount"].sum().round(2).to_dict())
```
<!--output-->
```text
26188 lines | {'Shop': 564472.59, 'Website': 600164.13}
```

**Step 2: the check by channel and by month.**

```python
db25 = lines.merge(orders[["order_id", "channel", "order_date"]], on="order_id", validate="m:1")
db25 = db25[db25["order_date"].dt.year == 2025].assign(month=lambda d: d["order_date"].dt.month)
comp = pd.DataFrame({"table": sales.groupby(["channel", "month"])["amount"].sum(), "database": db25.groupby(["channel", "month"])["amount"].sum()}).dropna()
comp["gap_pct"] = (comp["table"] / comp["database"] - 1) * 100
print(comp["gap_pct"].unstack("channel").round(2).to_string())
```
<!--output-->
```text
channel  Shop  Website
month                 
1        0.90    -2.75
2        0.00    -3.93
3        0.37    -3.51
4        1.48    -3.60
5        0.95    -2.35
6        0.67    -2.98
7        0.47    -2.41
8        1.05    -2.77
9        0.72    -1.83
10       0.16    -2.72
11       0.40    -3.03
12       0.41    -2.83
```

**Step 3: anti-joins in both directions.**

```python
db_ids = set(db25.loc[db25["channel"].isin(["Shop", "Website"]), "order_id"])
ids = set(sales["order_id"])
print("orders in the database but not in the table:", len(db_ids - ids), "| in the table but not in the database:", len(ids - db_ids))
```
<!--output-->
```text
orders in the database but not in the table: 181 | in the table but not in the database: 0
```

> **Your turn.** Which months have the largest gap for each channel, and why? What are the orders of the database that the table does not have? For the Shop channel, why is no order missing although the totals differ? *(Hint at the end of the chapter.)*

### Application 2.7 — Aggregating and checking (section 2.3)

**Goal.** Go from the line to the order, compute shares with `transform`, then see which checks detect an error.

**Step 1: the table of orders.**

```python
order_tab = sales.groupby(["channel", "order_id"], as_index=False).agg(revenue=("amount", "sum"), lines=("amount", "size"), month=("month", "first"))
print(len(sales), "lines ->", len(order_tab), "orders | revenue:", round(sales["amount"].sum(), 2), "=", round(order_tab["revenue"].sum(), 2))
print("average order value by channel:", order_tab.groupby("channel")["revenue"].mean().round(2).to_dict())
```
<!--output-->
```text
26188 lines -> 11339 orders | revenue: 1164636.72 = 1164636.72
average order value by channel: {'Shop': 103.73, 'Website': 101.77}
```

**Step 2: each category's share of its month.**

```python
cat_month = sales.groupby(["month", "category"], as_index=False)["amount"].sum()
cat_month["share"] = cat_month["amount"] / cat_month.groupby("month")["amount"].transform("sum")
print(cat_month[cat_month["month"] == 12].sort_values("share", ascending=False).round(3).head(3).to_string(index=False))
print("sum of the shares by month (min, max):", round(cat_month.groupby("month")["share"].sum().min(), 6), round(cat_month.groupby("month")["share"].sum().max(), 6))
```
<!--output-->
```text
 month category   amount  share
    12    Décor 52982.84  0.329
    12     Home 39492.40  0.245
    12 Cookware 29751.27  0.185
sum of the shares by month (min, max): 1.0 1.0
```

**Step 3: which check sees what?** We create two errors: 100 duplicated lines, and 100 amounts multiplied by ten.

```python
ref_total = sales["amount"].sum()
errors = {"100 duplicated lines": pd.concat([sales, sales.head(100)]), "100 amounts x10": sales.assign(amount=np.where(sales.index < 100, sales["amount"] * 10, sales["amount"]))}
for name, t in errors.items():
    internal = np.isclose(t.groupby("channel")["amount"].sum().sum(), t.groupby("month")["amount"].sum().sum())
    print(f"{name:20s} | internal check (channel = month): {bool(internal)} | external check (= reference total): {bool(np.isclose(t['amount'].sum(), ref_total))}")
```
<!--output-->
```text
100 duplicated lines | internal check (channel = month): True | external check (= reference total): False
100 amounts x10      | internal check (channel = month): True | external check (= reference total): False
```

> **Your turn.** What kind of error does the **external** check see that the internal one does not? What would it take to detect an error that leaves the total unchanged (two lines swapped)? *(Hint at the end of the chapter.)*

### Application 2.8 — The stock spreadsheet (section 2.4)

**Goal.** Read the messy spreadsheet, turn it into long format, count the stockouts by category, and check a round trip wide → long → wide.

**Step 1: read and filter.**

```python
import openpyxl
ws = openpyxl.load_workbook("data/stock_spreadsheet.xlsx")["Stock 2025"]
raw = pd.DataFrame(list(ws.iter_rows(min_row=5, values_only=True))).iloc[:, :14]
raw.columns = ["ref", "description"] + list(range(1, 13))
is_product = raw["ref"].astype(str).str.fullmatch(r"P\d{3}")
print(len(raw), "rows read |", int(is_product.sum()), "product rows")
```
<!--output-->
```text
137 rows read | 120 product rows
```

**Step 2: convert and unpivot.** "out" means 0; "ND" and "—" are unknowns.

```python
def to_number(v):
    if isinstance(v, (int, float)): return v
    s = str(v).strip()
    return 0 if s == "out" else (int(s) if s.isdigit() else np.nan)
stock_wide = raw[is_product].copy()
stock_wide[list(range(1, 13))] = stock_wide[list(range(1, 13))].apply(lambda col: col.map(to_number))
stock = stock_wide.melt(id_vars=["ref", "description"], var_name="month", value_name="stock")
stock["product_id"] = stock["ref"].str[1:].astype(int)
stock = stock.merge(prod[["product_id", "category"]], on="product_id", validate="m:1")
print(len(stock), "rows |", int(stock["stock"].isna().sum()), "unknowns |", int((stock["stock"] == 0).sum()), "stockouts")
```
<!--output-->
```text
1440 rows | 71 unknowns | 120 stockouts
```

**Step 3: analysis and round trip.**

```python
outs = stock.assign(out=stock["stock"] == 0).pivot_table(index="category", columns="month", values="out", aggfunc="sum")
print("stockouts by category over the year:", outs.sum(axis=1).astype(int).to_dict())
wide2 = stock.pivot(index="product_id", columns="month", values="stock")
ref = stock_wide.assign(product_id=stock_wide["ref"].str[1:].astype(int)).set_index("product_id")[list(range(1, 13))].astype(float)
print("round trip identical:", bool(wide2.astype(float).equals(ref.astype(float))))
```
<!--output-->
```text
stockouts by category over the year: {'Bath': 13, 'Cookware': 25, 'Décor': 27, 'Garden': 24, 'Home': 22, 'Stationery': 9}
round trip identical: True
```

> **Your turn.** Which category has the most stockouts, and what share of its cells does that represent? What would happen to the average stock if "ND" and "—" were replaced with zero? *(Hint at the end of the chapter.)*

### Application 2.9 — Deduplicating the CRM without the phone number (section 2.5)

**Goal.** Compare three blocking keys, then set the thresholds of a similarity score and measure precision and recall.

**Step 1: load the normalized CRM and the true pairs.**

```python
crm, true_pairs = T.load_crm()
print(len(crm), "rows |", len(true_pairs), "true pairs |", crm["city_norm"].nunique(), "normalized cities")
```
<!--output-->
```text
7000 rows | 1050 true pairs | 20 normalized cities
```

**Step 2: three ways to block.** The recall of the blocking is the ceiling for everything that follows.

```python
crm["name_start"] = crm["sorted_name"].str[:3]
for keys in (["city_norm"], ["city_norm", "birth_year"], ["birth_year", "name_start"]):
    b = T.pairs(crm, keys, max_size=10_000)       # large groups are accepted too, to see the real number of pairs
    print(f"{' + '.join(keys):24s}", T.judge(b, true_pairs))
```
<!--output-->
```text
city_norm                {'pairs': 1979607, 'precision': 0.001, 'recall': 1.0}
city_norm + birth_year   {'pairs': 42538, 'precision': 0.024, 'recall': 0.984}
birth_year + name_start  {'pairs': 10690, 'precision': 0.085, 'recall': 0.864}
```

**Step 3: the score on the chosen block, and three thresholds.**

```python
block = T.pairs(crm, ["city_norm", "birth_year"])
S = T.score_pairs(crm, block, true_pairs)
for threshold in (70, 80, 90):
    sel = S["score"] >= threshold
    print(f"threshold {threshold} | pairs: {int(sel.sum()):5d} | precision: {S.loc[sel, 'is_true'].mean():.3f} | recall: {S.loc[sel, 'is_true'].sum() / len(true_pairs):.3f}")
```
<!--output-->
```text
threshold 70 | pairs:  1111 | precision: 0.924 | recall: 0.978
threshold 80 | pairs:  1003 | precision: 0.991 | recall: 0.947
threshold 90 | pairs:   921 | precision: 0.999 | recall: 0.876
```

> **Your turn.** Which blocking gives the best trade-off between the number of pairs and the recall? Why is the key "start of the name" fragile here? *(Hint at the end of the chapter.)*

### Application 2.10 — Matching the supplier's catalog (section 2.5.7)

**Goal.** See how the price tolerance affects the matching of the catalog.

**Step 1: the reference matching.** `T.match_catalog` uses the book's method (similar name, penalized by the price gap).

```python
R = T.match_catalog()
tp = pd.read_csv("data/truth_products.csv").rename(columns={"product_id": "true_id"})
J = R.merge(tp, on="supplier_code", validate="1:1")
print("rows:", len(J), "| accepted:", int(J["accepted"].sum()), "| new items (no equivalent):", int((J["true_id"] == -1).sum()))
```
<!--output-->
```text
rows: 118 | accepted: 108 | new items (no equivalent): 10
```

**Step 2: vary the price tolerance.**

```python
for tol in (0.01, 0.035, 0.10, 0.50):
    A = T.match_catalog(price_threshold=tol).merge(tp, on="supplier_code")
    acc = A[A["accepted"]]
    print(f"tolerance {tol:.3f} | accepted: {len(acc):3d} | new items wrongly accepted: {int((acc['true_id'] == -1).sum())} | real products missed: {int((~A['accepted'] & (A['true_id'] != -1)).sum())}")
```
<!--output-->
```text
tolerance 0.010 | accepted:  34 | new items wrongly accepted: 0 | real products missed: 74
tolerance 0.035 | accepted: 108 | new items wrongly accepted: 0 | real products missed: 0
tolerance 0.100 | accepted: 108 | new items wrongly accepted: 0 | real products missed: 0
tolerance 0.500 | accepted: 108 | new items wrongly accepted: 0 | real products missed: 0
```

> **Your turn.** Which tolerance would you choose for the shop, and under what condition would you accept a wider one? *(Hint at the end of the chapter.)*

## Exercises

### Exercise 2.1 ⭐ — The margin by hand (section 2.1.2)

Three sales lines with tax included, sales tax at 20%: (1) \$59.90 for 2 items, purchase cost \$18.40 each; (2) \$24.00 for 1 item, cost \$14.50; (3) \$120.00 for 4 items with a 20% discount **already deducted** from the amount, cost \$18.00 each. Compute by hand the margin before tax of each line and its rate, then the **overall** margin rate of the three lines. Is it the mean of the three rates?

### Exercise 2.2 ⭐ — ISO weeks (section 2.1.3)

Give the ISO year and the ISO week of the following dates: December 30, 2024, January 1, 2025, December 29, 2025, January 1, 2026. Check with pandas.

### Exercise 2.3 ⭐⭐ — The bounds of a class (section 2.1.4)

With `pd.cut(order_values, [0, 50, 100, 200, np.inf], right=False)`, which class do order values of \$50.00, \$99.99, \$100.00, and \$200.00 fall into? Same question with `right=True`. How many orders in the database have a value **exactly** equal to a bound?

### Exercise 2.4 ⭐⭐ — Zero or empty? (section 2.1.7)

For each of the 6,000 customers, compute the **share of their 2025 orders placed on a weekend**. What are this share and its denominator for a customer with no order in 2025? Give the mean of the share leaving the blanks, then replacing them with zero: which one answers "*what share of orders is placed on the weekend?*"?

### Exercise 2.5 ⭐ — The type of join (section 2.2.1)

Let `a` hold products 1, 2, 3, 5 and `b` the stock of products 2, 3, 4, 5, 6. Predict, **without running anything**, the number of rows and the list of products for an `inner`, `left`, `right`, and `outer` join on the id. Check.

### Exercise 2.6 ⭐⭐ — Predicting the number of rows (section 2.2.2)

Without running it, predict the number of rows of: (a) `lines` joined to `orders` on `order_id`; (b) the `sales` table of application 2.6 joined to `prod` on `product_name` (reminder: each name is carried by two products); (c) `orders` joined to `customers` on `customer_id`. Check with `validate=`.

### Exercise 2.7 ⭐⭐ — Mojibake and encoding (section 2.2.3)

The text "Étagère", encoded in UTF-8 and then wrongly read as `cp1252`, gives "Ã‰tagÃ¨re". Write the line of Python that produces this garbled text, then the one that repairs it. Why does the reverse repair not always work?

### Exercise 2.8 ⭐⭐⭐ — Finding a change of unit (section 2.2.4)

In the website export, find the **first day** when the raw amount changes its order of magnitude, by comparing the median of the amounts **per day**, for the orders that are not tests. Show that the break coincides exactly with the appearance of the `Z` in the date, then explain why this coincidence does not **prove** that the platform exports in cents.

### Exercise 2.9 ⭐ — Average order value by channel (section 2.3.2)

Compute the average order value of each channel in 2025 (database) in two ways: (a) revenue divided by the number of orders; (b) mean of the **line** amounts. Why is (b) wrong as an average order value?

### Exercise 2.10 ⭐⭐ — The moving average (section 2.3.6)

Compute the seven-day moving average of the daily revenue of the sales table (a) with `min_periods=7`, (b) with `min_periods=1`, (c) **centered** (`center=True`). How many empty values for each? Which one would you use to describe the level on June 15, and which one to forecast the 16th?

### Exercise 2.11 ⭐⭐ — The pivot round trip (section 2.4.1)

From the sales table, build the table "revenue by category (rows) and by month (columns)" with `pivot_table`, turn it back into long format with `melt`, then rebuild it with `pivot`. Check that the two wide tables are equal, and the totals too. What happens if you use `pivot` directly on the sales table?

### Exercise 2.12 ⭐⭐ — Unknown is not zero (section 2.4.2)

In the stock spreadsheet, count the "ND" and "—" cells. Compute the average stock in October (a) ignoring the unknowns, (b) replacing them with zero. By how much does the second average underestimate the first? Does the reasoning change for "out"?

### Exercise 2.13 ⭐⭐ — Levenshtein by hand (section 2.5.3)

Compute by hand the Levenshtein distance between `planner` and `lantern`, filling in the table. Check with `rapidfuzz`. Then compute the similarity (100 × (1 − distance / maximum length)) and compare it with the `token_set_ratio` of "candle nordic" and "nordic candle".

### Exercise 2.14 ⭐⭐⭐ — Choosing a threshold by its costs (section 2.5.6)

In application 2.9, a **wrong merge** costs 5 units and a **missed duplicate** 1 unit. For each threshold from 50 to 100 (in steps of one), compute the total cost (false positives and false negatives, the latter counted against **all** the true pairs, blocking included). Which threshold minimizes the cost? Compare with the threshold obtained for costs of 1 to 1, and explain the difference.

## Hints for the "Your turn" questions

### Hint for application 2.1

```python
rates = margin_tab["rate"].dropna()
worst = rates.idxmin()
sel = x[(x["year"] == 2025) & (x["channel"] == worst[0]) & (x["quarter"] == worst[1])]
print("lowest rate:", (worst[0], int(worst[1])), round(rates.min(), 4), "| mean of the rates of the lines of this pair:", round((sel["margin_before_tax"] / sel["revenue_before_tax"]).mean(), 4))
```
<!--output-->
```text
lowest rate: ('Website', 1) 0.3656 | mean of the rates of the lines of this pair: 0.3623
```

```python hide
NUM("worst_rate", rates.min() * 100); NUM("worst_mean", (sel["margin_before_tax"] / sel["revenue_before_tax"]).mean() * 100); NUM("worst_quarter", worst[1]); NUM("worst_channel", worst[0])
```
<!--output-->
```text
NUM worst_rate 36.56356616106222
NUM worst_mean 36.233453706656434
NUM worst_quarter 1
NUM worst_channel Website
```

The pair (**Website**, quarter 1) has the lowest rate, 36.6%; the mean of the rates of its lines is 36.2%. The two are not equal: the mean gives the same weight to a \$5 line and to a \$150 line, whereas the **ratio of the sums** weighs each line by its revenue. For the ratio of a group, always take the ratio of the sums.

### Hint for application 2.2

```python
for cutoff in ("2025-03-31", "2025-09-30"):
    a_, t_, n_cus = leak_auc(cutoff)
    print(cutoff, "| honest AUC:", a_, "| AUC with the leak:", t_, "| gap:", round(t_ - a_, 3), "| customers:", n_cus)
```
<!--output-->
```text
2025-03-31 | honest AUC: 0.787 | AUC with the leak: 0.902 | gap: 0.115 | customers: 4225
2025-09-30 | honest AUC: 0.756 | AUC with the leak: 0.833 | gap: 0.077 | customers: 4573
```

```python hide
a1, t1_, _ = leak_auc("2025-03-31"); a2, t2_, _ = leak_auc("2025-09-30")
NUM("gap_march", t1_ - a1); NUM("gap_sept", t2_ - a2); NUM("auc_h_march", a1); NUM("auc_h_sept", a2)
```
<!--output-->
```text
NUM gap_march 0.11499999999999999
NUM gap_sept 0.07699999999999996
NUM auc_h_march 0.787
NUM auc_h_sept 0.756
```

The gap between the two AUCs goes from 0.115 (March cutoff) to 0.077 (September cutoff), and the "honest" AUC from 0.787 to 0.756. A plausible explanation: in September only three months of future are left instead of nine, so the total holds fewer orders still to come, and cheating pays less. In both cases, the variable that looks into the future **seems** better than the honest one; the change in the gap is an observation on these two dates, not a general rule, and the right conclusion stays the same: **a predictor is computed only from data that precede the date of the forecast**.

### Hint for application 2.3

```python
amb = c[c["index"].isin(n[n > 1].index)]
print("names concerned:", sorted(amb["name_norm"].unique()), "| candidate products:", sorted(amb["product_id"].astype(int).unique().tolist()), "| 2025 price:", sorted(amb["price_2025"].unique().tolist()))
```
<!--output-->
```text
names concerned: ['notepad matte'] | candidate products: [62, 72] | 2025 price: [2.99]
```

```python hide
NUM("n_amb_c", (n > 1).sum()); NUM("n_names_amb", amb["name_norm"].nunique())
```
<!--output-->
```text
NUM n_amb_c 226
NUM n_names_amb 1
```

The key `(name, price)` leaves **226 lines** ambiguous, all for 1 product name: **two distinct products have the same name and the same price** (and the same purchase cost). Nothing in the register line tells them apart. We leave their `product_id` **empty**, keep the purchase cost (identical) for the margin, and **write down** the ambiguity in the method note.

### Hint for application 2.4

```python
recap = {}
for name, d, t_ in [("January", d1, t1), ("December", d12, t12)]:
    rebuilt = d["amount"].fillna((d["quantity"] * d["unit_price"] * (1 - d["discount_pct"].fillna(0) / 100)).round(2))
    same = d.duplicated(["ticket", "date", "time", "item", "category", "quantity", "unit_price", "amount"])
    recap[name] = (rebuilt.sum() - t_, rebuilt[same].sum())
    print(f"{name} | gap left: ${rebuilt.sum() - t_:.2f} ({(rebuilt.sum() - t_) / t_ * 100:.2f}%) | amount of the identical lines: ${rebuilt[same].sum():.2f} | number: {int(same.sum())}")
```
<!--output-->
```text
January | gap left: $351.63 (0.90%) | amount of the identical lines: $377.40 | number: 8
December | gap left: $303.48 (0.41%) | amount of the identical lines: $775.88 | number: 20
```

```python hide
NUM("gap_jan", recap["January"][0]); NUM("same_jan", recap["January"][1]); NUM("gap_dec", recap["December"][0]); NUM("same_dec", recap["December"][1])
```
<!--output-->
```text
NUM gap_jan 351.6299999999901
NUM same_jan 377.4
NUM gap_dec 303.4800000000105
NUM same_dec 775.8800000000001
```

In December, the discount is **written** in the file: the empty amounts are rebuilt exactly, and the gap left (\$303.48) can only come from the extra lines. It is **smaller** than the amount of all the identical lines (\$775.88): some of these lines are **legitimate** repeats (section 2.2.3), and only the others are real double scans. In January, the discount is not written: the rebuilding assumes a zero discount (wrong for the lines discounted during the sales), and the gap (\$351.63) combines this assumption **and** the extra lines. The two files have the same column name, "Amount", but not **the same quality of information**.

### Hint for application 2.5

```python
gaps = (db_month - rev_without).round(2)
canc = valid[valid["status_norm"] == "cancelled"].groupby("month")["total_num"].sum().round(2)
print(pd.DataFrame({"database - without": gaps, "canceled": canc}).T.to_string())
```
<!--output-->
```text
                         1        2        3       4        5        6        7        8        9        10       11      12
database - without  1136.98  1338.09  1486.97  1563.7  1142.18  1489.61  1293.75  1032.57  1013.75  1535.08  1966.24  2552.4
canceled            1136.98  1338.09  1486.97  1563.7  1142.18  1489.61  1293.75  1032.57  1013.75  1535.08  1966.24  2552.4
```

```python hide
assert np.allclose(gaps.values, canc.reindex(gaps.index).fillna(0).values)
```

The monthly gap between the database and "without canceled" is **exactly** the amount of the orders canceled that month: the database records canceled orders among the sales, whereas the website export, with its status, lets us set them aside. The gap with "with canceled" is **zero** (step 3). This is how you recognize a successful reconciliation: each remaining gap is **explained** by a cause that is identified and measured.

### Hint for application 2.6

```python
month_gap = comp["gap_pct"].unstack("channel")
print("month with the largest absolute gap:", month_gap.abs().idxmax().to_dict(), "| gap:", month_gap.abs().max().round(2).to_dict())
print("month with the smallest absolute gap:", month_gap.abs().idxmin().to_dict(), "| gap:", month_gap.abs().min().round(2).to_dict())
website_, _ = T.read_website()
canceled = set(website_.loc[website_["status_norm"] == "cancelled", "order_id"].dropna().astype(int))
print("orders missing from the table = canceled orders of the website:", (db_ids - ids) == canceled)
```
<!--output-->
```text
month with the largest absolute gap: {'Shop': 4, 'Website': 2} | gap: {'Shop': 1.48, 'Website': 3.93}
month with the smallest absolute gap: {'Shop': 2, 'Website': 9} | gap: {'Shop': 0.0, 'Website': 1.83}
orders missing from the table = canceled orders of the website: True
```

For the **Website**, each month's gap is the amount of the canceled orders (the database counts them, the sales table sets them aside): the anti-join confirms it, since the 181 orders of the database that the table does not have are **exactly** the canceled orders of the website (the raw export lists 186, of which 5 are export duplicates). For the **Shop**, the gap comes from the identical lines we kept and from the rebuilding of the empty amounts; no order is missing or made up, and yet the total differs: the **ids** agree, the **amounts** do not. So you need **both** checks.

### Hint for application 2.7

Duplicating lines and multiplying amounts both change the total compared with the reference, which only the **external** check sees; the **internal** check (sum by channel equal to sum by month) stays true in both cases, because the faulty table is consistent with itself. An error that **leaves the total unchanged** (two amounts swapped between two lines) is detected by neither: you need a **finer** check, on a subtotal (by category, by day) compared with an independent reference, or a line-by-line **plausibility** check.

```python
expected = sales["quantity"] * sales["unit_price"] * (1 - sales["discount_pct"].fillna(0) / 100)
line_gap = (sales["amount"] - expected).abs()
print("lines where amount ≠ quantity × price × (1 − discount):", int((line_gap > 0.011).sum()), "of", len(sales), "| of which register lines:", int(((line_gap > 0.011) & (sales["source"] == "register")).sum()))
```
<!--output-->
```text
lines where amount ≠ quantity × price × (1 − discount): 1302 of 26188 | of which register lines: 1302
```

```python hide
NUM("n_incons", (line_gap > 0.011).sum()); NUM("n_sales_c", len(sales)); NUM("n_incons_register", ((line_gap > 0.011) & (sales["source"] == "register")).sum())
```
<!--output-->
```text
NUM n_incons 1302
NUM n_sales_c 26188
NUM n_incons_register 1302
```

This plausibility test flags 1,302 lines out of 26,188, and 1,302 of them (that is, all) come from the register: they are the lines whose amount includes a discount that the calculation does not know about (the register writes the discount only in the October to December files). A check that flags something is useful only if you **can explain** what it flags.

### Hint for application 2.8

```python
cat_out = stock.assign(out=stock["stock"] == 0).groupby("category")["out"].agg(["sum", "mean"]).round(3)
print(cat_out.sort_values("sum", ascending=False).head(3).to_string())
m_ignore = stock.loc[stock["month"] == 10, "stock"].mean()
m_zero = stock.loc[stock["month"] == 10, "stock"].fillna(0).mean()
print("average stock in October: unknowns ignored", round(m_ignore, 2), "| unknowns set to zero", round(m_zero, 2))
```
<!--output-->
```text
          sum   mean
category            
Décor      27  0.112
Cookware   25  0.104
Garden     24  0.100
average stock in October: unknowns ignored 47.59 | unknowns set to zero 44.82
```

```python hide
NUM("underest", (m_ignore - m_zero) / m_ignore * 100); NUM("n_unknown_oct", stock.loc[stock["month"] == 10, "stock"].isna().sum())
```
<!--output-->
```text
NUM underest 5.833333333333326
NUM n_unknown_oct 7
```

**Décor** has the most stockouts: 27 of its 240 cells (20 products × 12 months), or about 11%. Replacing the unknowns with zero **underestimates** the average stock in October by 5.8% (there are 7 unknowns that month): we treat as "empty shelf" something we do not know. For "out", on the contrary, zero is the **true** value: there is no stock, and that is information.

### Hint for application 2.9

```python
for keys in (["city_norm"], ["city_norm", "birth_year"], ["birth_year", "name_start"]):
    r = T.judge(T.pairs(crm, keys, max_size=10_000), true_pairs)
    print(f"{' + '.join(keys):24s} | pairs {r['pairs']:>9,d} | recall {r['recall']}")
```
<!--output-->
```text
city_norm                | pairs 1,979,607 | recall 1.0
city_norm + birth_year   | pairs    42,538 | recall 0.984
birth_year + name_start  | pairs    10,690 | recall 0.864
```

The best trade-off is **city + birth year**: 47 times fewer pairs than the city alone, for a recall of 98.4%. The **city alone** misses nothing, but compares almost two million pairs; the key `birth year + start of the name` compares few pairs but has the lowest recall, because the **start of the name** is precisely what typos, and above all initials, damage (swapped names do no harm here, since `sorted_name` puts the words in alphabetical order). A blocking key must be **reliable** (rarely damaged) and **coarse** (wide enough not to separate the real duplicates).

### Hint for application 2.10

```python
for tol in (0.01, 0.035, 0.10, 0.50):
    A = T.match_catalog(price_threshold=tol).merge(tp, on="supplier_code")
    acc = A[A["accepted"]]
    print(f"{tol:.3f} accepted {len(acc):3d} | wrongly {int((acc['true_id'] == -1).sum())} | missed {int((~A['accepted'] & (A['true_id'] != -1)).sum())}")
```
<!--output-->
```text
0.010 accepted  34 | wrongly 0 | missed 74
0.035 accepted 108 | wrongly 0 | missed 0
0.100 accepted 108 | wrongly 0 | missed 0
0.500 accepted 108 | wrongly 0 | missed 0
```

The **1%** tolerance misses legitimate products (the catalog's prices are within ±3% of the costs); at 3.5%, all the real products are accepted and all the new items rejected. Beyond that, widening the tolerance changes nothing here, because the new items are already rejected by their **name** (similarity too low). You would widen the tolerance only if you **knew** that the price gaps were larger (a change in the price list), while keeping a demanding name threshold: the tolerance must reflect what you know about the **supplier**, not be chosen from the results. Watch the words, too: "accepted" does not mean "right". Of the 108 rows accepted, 107 point to the right product; the last one picks product 62 instead of 72, its indistinguishable twin (section 2.5.7).

## Solutions

### Solution 2.1

Line 1: 59.90 / 1.20 = \$49.92 before tax; cost 2 × 18.40 = \$36.80; margin \$13.12; rate 26.3%. Line 2: 24.00 / 1.20 = \$20.00; cost \$14.50; margin \$5.50; rate 27.5%. Line 3: 120.00 / 1.20 = \$100.00; cost 4 × 18.00 = \$72.00; margin \$28.00; rate 28.0% (the 20% discount is **already** in the amount: do not take it off a second time). Overall: a margin of \$46.62 on \$169.92 of revenue before tax, or 27.4%; the mean of the three rates is 27.3%, slightly different, because the three lines do not have the same weight.

```python
l3 = pd.DataFrame({"with_tax": [59.90, 24.00, 120.00], "cost": [2 * 18.40, 14.50, 4 * 18.00]})
l3["before_tax"] = l3["with_tax"] / 1.2; l3["margin"] = l3["before_tax"] - l3["cost"]; l3["rate"] = l3["margin"] / l3["before_tax"]
print(l3.round(3).to_string(index=False)); print("overall:", round(l3["margin"].sum() / l3["before_tax"].sum(), 4), "| mean of the rates:", round(l3["rate"].mean(), 4))
```
<!--output-->
```text
 with_tax  cost  before_tax  margin  rate
     59.9  36.8      49.917  13.117 0.263
     24.0  14.5      20.000   5.500 0.275
    120.0  72.0     100.000  28.000 0.280
overall: 0.2744 | mean of the rates: 0.2726
```

### Solution 2.2

December 30, 2024: ISO year 2025, week 1. January 1, 2025: ISO year 2025, week 1. December 29, 2025: ISO year 2026, week 1. January 1, 2026: ISO year 2026, week 1. The last days of December can belong to week 1 of the **following** year.

```python
for j in ["2024-12-30", "2025-01-01", "2025-12-29", "2026-01-01"]:
    i = pd.Timestamp(j).isocalendar(); print(j, "-> ISO year", i.year, "week", i.week)
```
<!--output-->
```text
2024-12-30 -> ISO year 2025 week 1
2025-01-01 -> ISO year 2025 week 1
2025-12-29 -> ISO year 2026 week 1
2026-01-01 -> ISO year 2026 week 1
```

### Solution 2.3

With `right=False` (intervals closed on the left, open on the right): 50.00 → "50 to 100"; 99.99 → "50 to 100"; 100.00 → "100 to 200"; 200.00 → "200 and over". With `right=True` (open on the left, closed on the right): 50.00 → "< 50"; 99.99 → "50 to 100"; 100.00 → "50 to 100"; 200.00 → "100 to 200".

```python
order_values = lines.groupby("order_id")["amount"].sum()
bounds = [0, 50, 100, 200, np.inf]; lab = ["< 50", "50 to 100", "100 to 200", "200 and over"]
test = pd.Series([50.00, 99.99, 100.00, 200.00])
print(pd.cut(test, bounds, right=False, labels=lab).tolist()); print(pd.cut(test, bounds, right=True, labels=lab).tolist())
print("order values exactly equal to a bound:", int(order_values.round(2).isin([50, 100, 200]).sum()), "of", len(order_values))
```
<!--output-->
```text
['50 to 100', '50 to 100', '100 to 200', '200 and over']
['< 50', '50 to 100', '50 to 100', '100 to 200']
order values exactly equal to a bound: 0 of 36395
```

No order value falls exactly on a bound: here, the choice of `right` changes no count. We write it down all the same, because other data (round prices, whole ages) would fall on the bounds.

### Solution 2.4

```python
w = orders[orders["order_date"].dt.year == 2025].assign(we=lambda d: d["order_date"].dt.dayofweek >= 5)
cus_we = w.groupby("customer_id")["we"].agg(share="mean", n="size")
everyone = pd.read_csv("data/customers.csv")[["customer_id"]].merge(cus_we, on="customer_id", how="left")
print("customers with no order in 2025:", int(everyone["n"].isna().sum()), "| mean leaving the blanks:", round(everyone["share"].mean(), 3), "| with zeros:", round(everyone["share"].fillna(0).mean(), 3))
print("share of orders placed on the weekend (all orders):", round(w["we"].mean(), 3))
```
<!--output-->
```text
customers with no order in 2025: 2125 | mean leaving the blanks: 0.296 | with zeros: 0.191
share of orders placed on the weekend (all orders): 0.295
```

For a customer with no order, the share is **undefined** (zero divided by zero): it is not zero. Leaving the blanks gives a mean **per customer**; replacing them with zero drags it down. Neither answers "what share of orders is placed on the weekend?": that question is asked **at the level of orders** (last line printed), not of customers. The level of aggregation must match the question.

### Solution 2.5

`a` holds products 1, 2, 3, 5; `b` products 2, 3, 4, 5, 6. `inner`: products 2, 3, 5 (3 rows); `left`: 1, 2, 3, 5 (4 rows); `right`: 2, 3, 4, 5, 6 (5 rows); `outer`: 1, 2, 3, 4, 5, 6 (6 rows).

```python
a = pd.DataFrame({"id": [1, 2, 3, 5], "name": list("wxyz")}); b = pd.DataFrame({"id": [2, 3, 4, 5, 6], "stock": [10, 0, 7, 3, 9]})
print({how: len(a.merge(b, on="id", how=how)) for how in ["inner", "left", "right", "outer"]})
```
<!--output-->
```text
{'inner': 3, 'left': 4, 'right': 5, 'outer': 6}
```

### Solution 2.6

(a) as many rows as `lines`: an m:1 join, each line has a single order; (b) **twice as many**: many-to-many, each name has two products; (c) as many as `orders`: m:1.

```python
customers = pd.read_csv("data/customers.csv")
print("(a)", len(lines), "->", len(lines.merge(orders, on="order_id", validate="m:1")))
print("(b)", len(sales), "->", len(sales.merge(prod[["product_name", "selling_price"]], on="product_name")))
print("(c)", len(orders), "->", len(orders.merge(customers[["customer_id"]], on="customer_id", validate="m:1")))
```
<!--output-->
```text
(a) 83905 -> 83905
(b) 26188 -> 52376
(c) 36395 -> 36395
```

### Solution 2.7

```python
garbled = "Étagère".encode("utf-8").decode("cp1252")
repaired = garbled.encode("cp1252").decode("utf-8")
import ftfy
print(garbled, "->", repaired, "| ftfy:", ftfy.fix_text(garbled))
```
<!--output-->
```text
Ã‰tagÃ¨re -> Étagère | ftfy: Étagère
```

The reverse repair (encode again in `cp1252`, then decode as UTF-8) works only if **all** the garbled characters exist in `cp1252`: some UTF-8 sequences produce bytes that `cp1252` cannot represent, and the information is then **lost**. `ftfy` tries several repairs and keeps the one that gives plausible text.

### Solution 2.8

```python
s = website[~website["is_test"]].assign(day=lambda d: d["datetime"].dt.date)
s["raw"] = pd.to_numeric(s["total"].str.replace("$", "").str.replace(" ", "").str.replace(",", "."))
med = s.groupby("day")["raw"].median()
first = med[med > 500].index.min()
print("first day whose median exceeds 500:", first, "| first day with Z:", s.loc[s["in_utc"], "day"].min())
print("rows with Z and amount < 500:", int((s["in_utc"] & (s["raw"] < 500)).sum()), "| rows without Z and amount ≥ 500:", int((~s["in_utc"] & (s["raw"] >= 500)).sum()))
```
<!--output-->
```text
first day whose median exceeds 500: 2025-09-15 | first day with Z: 2025-09-15
rows with Z and amount < 500: 23 | rows without Z and amount ≥ 500: 7
```

```python hide
NUM("n_z_small", (s["in_utc"] & (s["raw"] < 500)).sum()); NUM("n_noz_large", (~s["in_utc"] & (s["raw"] >= 500)).sum()); NUM("n_z", s["in_utc"].sum())
```
<!--output-->
```text
NUM n_z_small 23
NUM n_noz_large 7
NUM n_z 2494
```

The break in the median **starts on the day** the `Z` appears (output above). The two conditions do not coincide row by row: 23 rows with a `Z` have a raw amount below 500 (**small** orders: \$5 in cents makes 500) and 7 rows without a `Z` exceed 500 (**large** orders in dollars): a threshold on the amount is **not** a test of the format. And the matching dates do not **prove** that the amounts are in cents: they show that **two changes happen on the same day**. What proves it is the **other source**: the total of each order equals the sum of its lines (in dollars) after division by one hundred (section 2.2.4), for the 2,494 rows with a `Z`, as the undivided total does for the others.

### Solution 2.9

```python
m = lines.merge(orders[["order_id", "channel", "order_date"]], on="order_id", validate="m:1")
m = m[m["order_date"].dt.year == 2025]
aov = m.groupby(["channel", "order_id"])["amount"].sum().groupby("channel").mean()
per_line = m.groupby("channel")["amount"].mean()
print(pd.DataFrame({"average order value (a)": aov, "average line amount (b)": per_line}).round(2).to_string())
```
<!--output-->
```text
         average order value (a)  average line amount (b)
channel                                                  
Shop                      103.08                    44.48
Social                    102.44                    44.43
Website                   101.63                    44.35
```

The mean of the **lines** (b) measures the average amount of a line (one item, in one or several units); the **average order value** (a) is the revenue per order. An order has several lines: (b) is smaller, by a factor equal to the average number of lines per order.

### Solution 2.10

```python
rev_d = sales.groupby("date")["amount"].sum()
v7 = rev_d.rolling(7, min_periods=7).mean(); v1 = rev_d.rolling(7, min_periods=1).mean(); vc = rev_d.rolling(7, center=True, min_periods=7).mean()
print("empty values:", int(v7.isna().sum()), int(v1.isna().sum()), int(vc.isna().sum()))
d15 = pd.Timestamp("2025-06-15")
print("June 15:", round(v7[d15]), round(v1[d15]), round(vc[d15]))
```
<!--output-->
```text
empty values: 6 0 6
June 15: 3208 3208 2971
```

`min_periods=7`: 6 empty values at the start; `min_periods=1`: none, but the first six values rest on **fewer** than seven days (so they are noisier); centered: 3 empty at the start **and** 3 at the end. To **describe** the level on June 15, the **centered** average is the most accurate (it looks as far back as ahead); to **forecast** the 16th, only the **trailing** average (`min_periods=7`) can be used: the centered one would use future days, which is data leakage.

### Solution 2.11

```python
sales["month"] = sales["date"].dt.strftime("%Y-%m")
wide = sales.pivot_table(index="category", columns="month", values="amount", aggfunc="sum")
long = wide.reset_index().melt(id_vars="category", var_name="month", value_name="revenue")
back = long.pivot(index="category", columns="month", values="revenue")
print("round trip identical:", bool(back.equals(wide)), "| wide total:", round(wide.sum().sum(), 2), "| long total:", round(long["revenue"].sum(), 2))
try:
    sales.pivot(index="category", columns="month", values="amount")
except ValueError as e:
    print("direct pivot:", e)
```
<!--output-->
```text
round trip identical: True | wide total: 1164636.72 | long total: 1164636.72
direct pivot: Index contains duplicate entries, cannot reshape
```

`pivot` refuses because the sales table has **several lines** per pair (category, month): it does not know how to **aggregate**. `pivot_table` lets you say how (`aggfunc`); a spreadsheet pivot table aggregates too, but without telling you.

### Solution 2.12

```python
n_nd = int(raw.loc[is_product].iloc[:, 2:].map(lambda v: str(v).strip() in ("ND", "—")).sum().sum())
print("ND or — cells:", n_nd, "| average stock in October, unknowns ignored / set to zero:", round(m_ignore, 2), "/", round(m_zero, 2))
```
<!--output-->
```text
ND or — cells: 71 | average stock in October, unknowns ignored / set to zero: 47.59 / 44.82
```

Replacing with zero **underestimates** the average stock by 2.77 units, or 5.8% (see the hint for application 2.8): an unknown is not a zero. For "out", zero is exact: we know that there is no stock, and that is what the word means.

### Solution 2.13

The distance between `planner` and `lantern` is **3**: we delete the `p` (1 deletion), keep `lan`, replace the second `n` of `planner` with a `t` (1 replacement), keep `er`, then insert a final `n` (1 insertion). The dynamic programming table of section 2.5.3 gives this minimum in its last cell.

```python
from rapidfuzz.distance import Levenshtein
from rapidfuzz import fuzz
dist = Levenshtein.distance("planner", "lantern")
print("distance:", dist, "| similarity:", round(100 * (1 - dist / max(len("planner"), len("lantern"))), 1), "| rapidfuzz ratio:", round(fuzz.ratio("planner", "lantern"), 1))
print('token_set_ratio "candle nordic" / "nordic candle":', round(fuzz.token_set_ratio("candle nordic", "nordic candle")), "| simple ratio:", round(fuzz.ratio("candle nordic", "nordic candle"), 1))
```
<!--output-->
```text
distance: 3 | similarity: 57.1 | rapidfuzz ratio: 71.4
token_set_ratio "candle nordic" / "nordic candle": 100 | simple ratio: 46.2
```

Two lessons. `planner` and `lantern` are two **different** products, and yet their letters are alike: a middling similarity of letters is not enough to conclude. Conversely, "candle nordic" and "nordic candle" name the same product: the simple ratio misses it (46.2), `token_set_ratio` sees it (100), because it ignores the order of the words. Finally, the `ratio` of `rapidfuzz` (71.4) is not our similarity (57.1): it counts a replacement as two operations and divides the distance by the sum of the two lengths.

### Solution 2.14

```python
def total_cost(threshold, c_fp, c_fn):
    sel = S["score"] >= threshold
    fp = int((sel & ~S["is_true"]).sum()); fn = len(true_pairs) - int((sel & S["is_true"]).sum())
    return c_fp * fp + c_fn * fn
scenarios = {"5 to 1": (5, 1), "1 to 1": (1, 1)}
opt = {name: min(range(50, 101), key=lambda t: total_cost(t, *h)) for name, h in scenarios.items()}
print("optimal threshold:", opt, "| costs:", {name: total_cost(t, *scenarios[name]) for name, t in opt.items()})
```
<!--output-->
```text
optimal threshold: {'5 to 1': 83, '1 to 1': 77} | costs: {'5 to 1': 76, '1 to 1': 37}
```

```python hide
NUM("threshold_5", opt["5 to 1"]); NUM("threshold_1", opt["1 to 1"])
```
<!--output-->
```text
NUM threshold_5 83
NUM threshold_1 77
```

When a **wrong merge costs five times as much** as a missed duplicate, the optimal threshold is **83**; when the two costs are equal, it is **77**. A higher cost for wrong merges pushes the threshold up: we accept fewer pairs and tolerate more missed duplicates, to avoid merging two different people. A threshold is a **choice about costs**, not a statistical fact.
