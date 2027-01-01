# Volume project and self-assessment — exercises and applications

> 🧭 This chapter of the workbook closes Volume II. It contains **the volume project**: **clean and reconcile two messy sources** (the shop's cash register and the website's export) into **one reliable dataset** of the 2025 sales, with its cleaning log, its checks, its gap report, and its dictionary; then the **self-assessment** (forty questions). It needs no new ideas: each step relies on a chapter of the book.

## Volume project

### P.1 The brief

The owner writes to you: "*The accountant gives me a revenue figure for 2025 that I cannot get back to from the register and the website. Can you build me a single table of the year's sales, where I can say where each number comes from? And if something is wrong in the files, tell me.*"

You translate this into **six requirements**:

1. **A single table** of the 2025 orders for the two channels we have an export for (Shop from the register, Website from the platform), with one row per order. The third channel, Social, appears in **neither** of the two files: we will report it.
2. **Cleaning that can be replayed**: a script that starts from the raw files, with no manual touch-up.
3. **A log**: each step records its row counts and its totals before and after.
4. **Checks** that fail loudly (types, ranges, uniqueness, totals).
5. **A reconciliation** with the company's database: every gap is **explained**, or reported.
6. **A data dictionary** for the final table.

The method follows nine steps, each relying on a chapter of the book:

| Step | Question | Section of the book |
|---|---|---|
| P.2 Inventory | What does each source contain? What is its grain? | 3.1, 4.1 |
| P.3 Read the register | How do you read twelve files that do not share one format? | 1.4, 2.2 |
| P.4 Clean the register | What do you do with empty amounts and duplicate lines? | 1.1, 1.3 |
| P.5 Clean the website | Export duplicates, tests, cancellations, units: how do you find your way? | 1.3, 1.4 |
| P.6 Reconcile | Do the totals agree with the database? If not, why? | 3.3 |
| P.7 Assemble | How do you build the single table? | 2.2 |
| P.8 Check | Do the checks pass? | 3.2, 3.5 |
| P.9 Document | Which log, which dictionary? | 4.1, 4.2 |
| P.10 Judge | Can you deliver? What gap is left? | 3.4 |

> 📦 **The data.** `data/register/register_2025-01.csv` … `register_2025-12.csv`, `data/site_orders.csv` and `data/site_lines.csv`, plus the reference database (`orders.csv`, `order_lines.csv`). They are **simulated**: errors were **injected**, and the truth about them is in the `truth_*.csv` files, which we will open only at the end (P.10), the way you open an answer key. The register and the platform have **European settings**: day first, decimal comma in part of the files.

### P.2 Step 1: the inventory of the sources

Before cleaning, we look at what we have: how many files, how many rows, which columns, which grain (book, 3.1 and 4.1).

```python
import io, glob, os, re
import numpy as np, pandas as pd

files = sorted(glob.glob("data/register/register_2025-*.csv"))
print("register files:", len(files))
for f in (files[0], files[6], files[10]):
    with open(f, "rb") as h:
        start = h.read(160)
    print(os.path.basename(f), "| BOM:", start.startswith(b"\xef\xbb\xbf"), "| separator detected:", ";" if start.count(b";") > start.count(b",") else ",")
site = pd.read_csv("data/site_orders.csv", dtype=str)
print("website export:", len(site), "rows,", site["order_ref"].nunique(), "distinct references;", list(site.columns))
```
<!--output-->
```text
register files: 12
register_2025-01.csv | BOM: False | separator detected: ;
register_2025-07.csv | BOM: True | separator detected: ;
register_2025-11.csv | BOM: True | separator detected: ,
website export: 6259 rows, 6138 distinct references; ['order_ref', 'created_at', 'status', 'customer_email', 'customer_name', 'total', 'currency', 'promo_code', 'shipping_mode']
```

**Reading the result.** Twelve register files, whose format changes in July (BOM, new date format) and in October (`,` separator). The website's export has 6,259 rows for 6,138 distinct references: 121 rows are repeats.

We can already see that the register changes **format** during the year, and that the website's export contains **more rows than references**: there are repeats to examine.

### P.3 Step 2: read the register, twelve files, three formats

A single reading function, with the month as a **parameter**, rather than twelve copied readings: encoding, separator, decimal mark, date, column names (book, 1.4 and 2.2). We check each file against its own total line.

```python
COLUMNS = {"Ticket no.": "ticket", "Ticket": "ticket", "Date": "date", "Time": "time", "Item": "item", "Category": "category",
           "Qty": "qty", "Quantity": "qty", "Unit price": "unit_price", "Discount (%)": "discount_pct", "Amount": "amount"}

def read_register(path):
    month = int(re.search(r"_2025-(\d\d)", path).group(1))
    enc, sep, dec = ("cp1252", ";", ",") if month <= 6 else (("utf-8-sig", ";", ",") if month <= 9 else ("utf-8-sig", ",", "."))
    with open(path, encoding=enc) as f:
        file_lines = f.read().splitlines()
    total = float(file_lines[-1].split(sep)[-1].replace(dec, "."))
    start = next(i for i, l in enumerate(file_lines) if re.match(r'"?(Ticket no\.|Ticket)"?' + re.escape(sep), l))
    df = pd.read_csv(io.StringIO("\n".join(file_lines[start:-1])), sep=sep, dtype=str)
    df["line_number"] = df.index + start + 2                     # line number in the file (to find an error again)
    df = df[df.iloc[:, 0] != df.columns[0]].rename(columns=COLUMNS)
    for c in ["unit_price", "amount"]:
        df[c] = pd.to_numeric(df[c].str.replace(",", ".") if dec == "," else df[c], errors="coerce")
    df["qty"] = df["qty"].astype(int)
    df["date"] = pd.to_datetime(df["date"], format="%d/%m/%y" if 7 <= month <= 9 else "%d/%m/%Y")
    df["discount_pct"] = pd.to_numeric(df.get("discount_pct"), errors="coerce")
    df["file"] = os.path.basename(path)
    return df, total
```

```python
readings = [read_register(f) for f in files]
register = pd.concat([d for d, _ in readings], ignore_index=True)
control = pd.DataFrame({"file": [os.path.basename(f) for f in files], "lines": [len(d) for d, _ in readings],
                        "sum_read": [round(d["amount"].sum(), 2) for d, _ in readings], "displayed_total": [t for _, t in readings]})
control["gap"] = (control["displayed_total"] - control["sum_read"]).round(2)
print(control.head(3).to_string(index=False))
print("lines read:", len(register), "| empty amounts:", int(register["amount"].isna().sum()), "| displayed total of the twelve files:", round(control["displayed_total"].sum(), 2))
print("sum of the amounts present:", round(register["amount"].sum(), 2))
```
<!--output-->
```text
                file  lines  sum_read  displayed_total     gap
register_2025-01.csv    955  37826.31         38882.41 1056.10
register_2025-02.csv    770  32273.46         33079.41  805.95
register_2025-03.csv    916  37863.67         39038.90 1175.23
lines read: 12678 | empty amounts: 399 | displayed total of the twelve files: 560973.91
sum of the amounts present: 547896.42
```

**Reading the result.** 12,678 lines read, 399 of them with no amount. The sum of the amounts present (\$547,896.42) is \$13,077.49 below the total displayed by the register (\$560,973.91): the gap is dominated by the empty amounts, but the duplicate lines **inflate** the sum in the opposite direction.

All twelve files are read by the **same** function, and **none** of them matches its own total: the gap has two possible sources, the **empty amounts** (which lower the sum) and the **duplicate lines** (which raise it).

### P.4 Step 3: clean the register

We handle the two problems **one after the other**, measuring the effect each time (book, 1.1 and 1.3). First the empty amounts: they can be rebuilt as quantity × unit price (minus the discount when the file gives it, from October on).

```python
log = []
def record(step, df, note=""):
    log.append({"step": step, "rows": len(df), "sum": round(float(df["net_amount"].sum()), 2) if "net_amount" in df else None, "note": note})

register["discount_pct"] = register["discount_pct"].fillna(0)
register["computed_amount"] = (register["qty"] * register["unit_price"] * (1 - register["discount_pct"] / 100)).round(2)
register["net_amount"] = register["amount"].fillna(register["computed_amount"])
register["amount_rebuilt"] = register["amount"].isna()
record("register read", register, "twelve files, empty amounts rebuilt as quantity x price")
print("amounts rebuilt:", int(register["amount_rebuilt"].sum()), "| sum after rebuilding:", round(register["net_amount"].sum(), 2))
print("gap with the displayed total:", round(register["net_amount"].sum() - control["displayed_total"].sum(), 2))
```
<!--output-->
```text
amounts rebuilt: 399 | sum after rebuilding: 564472.59
gap with the displayed total: 3498.68
```

**Reading the result.** Once the 399 amounts are rebuilt, the sum exceeds the displayed total by \$3,498.68: the rebuilding did fill the gap, and an **excess** remains to be explained.

The gap that remains is **positive**: it comes from duplicate lines. But be careful: a line identical to another in the same ticket may be a **real double purchase** (two identical items) or a **double scan**. The file alone cannot settle the question; we rely on the **reference database**, which contains the total of each order (book, 3.3).

```python
orders = pd.read_csv("data/orders.csv"); lines = pd.read_csv("data/order_lines.csv")
base = lines.merge(orders[["order_id", "channel", "order_date"]], on="order_id")
base = base[base["order_date"] >= "2025-01-01"]
base_shop = base[base["channel"] == "Shop"].groupby("order_id")["amount"].sum().round(2)
register["order_id"] = register["ticket"].str[1:].astype(int)
tk = register.groupby("order_id")["net_amount"].sum().round(2)
cmp_ = pd.concat([tk.rename("register"), base_shop.rename("base")], axis=1)
cmp_["gap"] = (cmp_["register"] - cmp_["base"]).round(2)
print("tickets in the register:", len(tk), "| Shop orders in the database:", len(base_shop))
print("tickets whose total differs from the database:", int((cmp_["gap"].abs() > 0.005).sum()), "| all positive:", bool((cmp_["gap"] > -0.005).all()))
```
<!--output-->
```text
tickets in the register: 5442 | Shop orders in the database: 5442
tickets whose total differs from the database: 102 | all positive: True
```

**Reading the result.** The register and the database contain the **same** 5,442 orders; 102 tickets have a total higher than the database's, and none is lower. A gap that is always positive suggests extra lines, not missing ones.

```python
suspects = cmp_[cmp_["gap"] > 0.005].index
register["rank"] = register.groupby(["order_id", "item", "qty", "unit_price"]).cumcount()
cand = register[register["order_id"].isin(suspects) & (register["rank"] > 0)]
drop = cand[cand["net_amount"].round(2).values == cmp_.loc[cand["order_id"], "gap"].round(2).values]
register["scan_duplicate"] = register.index.isin(drop.index)
clean = register[~register["scan_duplicate"]].copy()
record("scan duplicates removed", clean, f"{int(register['scan_duplicate'].sum())} lines whose amount equals the ticket's gap exactly")
print("lines removed:", int(register["scan_duplicate"].sum()), "| gap left with the displayed total:", round(clean["net_amount"].sum() - control["displayed_total"].sum(), 2))
```
<!--output-->
```text
lines removed: 68 | gap left with the displayed total: 180.78
```

**Reading the result.** 68 lines are removed, and the gap with the displayed total falls from \$3,498.68 to \$180.78. The remainder is not explained yet: we will come back to it in the judging step (P.10).

> ⚠️ **Careful.** The rule "remove the line whose amount equals the ticket's gap" is **cautious**: it only removes what the database can **support**. A blind `drop_duplicates` would also have deleted real double purchases. The remainder is documented, not hidden.

### P.5 Step 4: clean the website's export

The website's export combines six problems: export duplicates, test orders, cancellations, statuses written in three ways, amounts stored as text, and a **unit that changes during the year** (book, 1.3 and 1.4). We handle them one by one, noting each count.

```python
site = pd.read_csv("data/site_orders.csv", dtype=str)
n0 = len(site)
site = site.drop_duplicates("order_ref")
n1 = len(site)
test = site["customer_email"].str.strip().str.lower().eq("test@example.com")
site = site[~test].copy()
site["status_clean"] = site["status"].str.lower()
print("raw rows:", n0, "| after duplicates:", n1, "| after test orders:", len(site))
print("normalized statuses:", site["status_clean"].value_counts().to_dict())
```
<!--output-->
```text
raw rows: 6259 | after duplicates: 6138 | after test orders: 6078
normalized statuses: {'paid': 5897, 'cancelled': 181}
```

**Reading the result.** 6,259 raw rows, 6,138 after deleting the 121 repeats, 6,078 after removing the 60 test orders. The three spellings of the status (`paid`, `PAID`, `Paid`) come down to a single status, `paid`; there are 181 canceled orders.

```python
def to_number(t):
    return float(t.replace("$", "").replace(" ", "").strip().replace(",", "."))

site["total_num"] = site["total"].map(to_number)
site["date"] = pd.to_datetime(site["created_at"].str.replace("Z", "", regex=False).str.replace("T", " "))
before = site.loc[site["date"] < "2025-09-15", "total_num"]
after = site.loc[site["date"] >= "2025-09-15", "total_num"]
print("average total before September 15:", round(before.mean(), 2), "| after:", round(after.mean(), 2), "| ratio:", round(after.mean() / before.mean(), 1))
```
<!--output-->
```text
average total before September 15: 103.3 | after: 9913.89 | ratio: 96.0
```

The average amount **is multiplied by nearly one hundred** from September 15 on: this is not a commercial miracle, it is an unannounced **change of unit** (cents). We correct it **from the break date on**, then check that the distribution becomes continuous again.

```python
site.loc[site["date"] >= "2025-09-15", "total_num"] /= 100
print("average total before:", round(site.loc[site["date"] < "2025-09-15", "total_num"].mean(), 2), "| after the correction:", round(site.loc[site["date"] >= "2025-09-15", "total_num"].mean(), 2))
site["order_id"] = site["order_ref"].str[4:].astype(int)
site["cancelled"] = site["status_clean"].eq("cancelled")
print("website orders after cleaning:", len(site), "| of which canceled:", int(site["cancelled"].sum()), "| sum:", round(site["total_num"].sum(), 2))
```
<!--output-->
```text
average total before: 103.3 | after the correction: 99.14
website orders after cleaning: 6078 | of which canceled: 181 | sum: 617715.45
```

**Reading the result.** The average order is \$103.30 before September 15 and \$9,913.89 after: a ratio of 96. Divided by one hundred from that date on, it becomes \$99.14, consistent with the months before. There are 6,078 orders left, 181 of them canceled, worth \$617,715.45 before the cancellations are taken out.

### P.6 Step 5: reconcile with the database

With the database, we build the "staircase of gaps": we start from the database's revenue for the Website channel and work our way to the export's, step by step (book, 3.3).

```python
base_site = base[base["channel"] == "Website"].groupby("order_id")["amount"].sum().round(2)
revenue_base_site = base_site.sum()
m = site.set_index("order_id")["total_num"].round(2)
joined = pd.concat([m.rename("export"), base_site.rename("base")], axis=1)
print("orders in the database:", len(base_site), "| in the cleaned export:", len(m), "| common keys:", int(joined.dropna().shape[0]))
print("largest gap per order:", round((joined["export"] - joined["base"]).abs().max(), 2))
cancelled = site.loc[site["cancelled"], "total_num"].sum()
print("database revenue:", round(revenue_base_site, 2), "| cleaned export:", round(m.sum(), 2), "| of which cancellations:", round(cancelled, 2), "| export without cancellations:", round(m.sum() - cancelled, 2))
```
<!--output-->
```text
orders in the database: 6078 | in the cleaned export: 6078 | common keys: 6078
largest gap per order: 0.0
database revenue: 617715.45 | cleaned export: 617715.45 | of which cancellations: 17551.32 | export without cancellations: 600164.13
```

**Reading the result.** The website's 6,078 orders are all found in the database, **to the cent** (the largest gap per order is zero). The \$17,551.32 difference between the database and the revenue "without cancellations" (\$600,164.13) is not an error: it is the value of the 181 canceled orders, which the database counts and the platform excludes.

```python
revenue_channel = base.groupby("channel")["amount"].sum()
print("share of the database's 2025 revenue, by channel (%):", (revenue_channel / revenue_channel.sum() * 100).round(1).to_dict())
```
<!--output-->
```text
share of the database's 2025 revenue, by channel (%): {'Shop': 42.3, 'Social': 11.0, 'Website': 46.6}
```

A **coverage** check: the two exports cover only two channels out of three. The Social channel, which accounts for about one-ninth of revenue, is in neither file: we therefore **cannot** get back to the accountant's total revenue with these sources, and we will have to say so.

The two sources **agree order by order** once the duplicates, the tests, and the unit are dealt with. What remains is a **decision**, not a gap: the database counts canceled orders as sales, the platform marks them "cancelled". What is the owner's revenue? The answer depends on the definition, which must be **written down** (book, 4.2); here, a canceled order is not a sale.

### P.7 Step 6: assemble the single table

We bring the two channels to the **same grain** (one row per order) and the **same columns** (book, 2.2 and 2.3).

```python
c_register = clean.groupby("order_id").agg(date=("date", "first"), amount=("net_amount", "sum"), line_count=("item", "size"),
                                           rebuilt=("amount_rebuilt", "max")).reset_index()
c_register["channel"], c_register["source"] = "Shop", "register"
c_site = site[~site["cancelled"]][["order_id", "date", "total_num"]].rename(columns={"total_num": "amount"})
c_site["date"] = c_site["date"].dt.normalize()
c_site["channel"], c_site["source"], c_site["rebuilt"] = "Website", "site", False
sales = pd.concat([c_register, c_site[c_register.columns.drop("line_count")]], ignore_index=True)
sales["amount"] = sales["amount"].round(2)
sales["month"] = sales["date"].dt.to_period("M").astype(str)
print(sales.groupby("channel").agg(orders=("order_id", "nunique"), revenue=("amount", "sum")).round(2))
print("unique keys:", sales["order_id"].is_unique, "| rows:", len(sales))
```
<!--output-->
```text
         orders    revenue
channel                   
Shop       5442  561154.69
Website    5897  600164.13
unique keys: True | rows: 11339
```

**Reading the result.** The table has 11,339 orders: 5,442 for the Shop (\$561,154.69) and 5,897 for the Website (\$600,164.13), with unique keys.

### P.8 Step 7: the checks

A table delivered without checks is a table you **hope** is right. We write checks that **fail loudly**: `pandera` for the schema (type, range, uniqueness), and checks of totals against the sources (book, 3.2 and 3.5).

```python
import pandera.pandas as pa

schema = pa.DataFrameSchema({
    "order_id": pa.Column(int, unique=True),
    "date": pa.Column("datetime64[us]", pa.Check.in_range(pd.Timestamp("2025-01-01"), pd.Timestamp("2025-12-31"))),
    "amount": pa.Column(float, pa.Check.in_range(0.01, 5000)),
    "channel": pa.Column(str, pa.Check.isin(["Shop", "Website"])),
}, coerce=True)
try:
    schema.validate(sales[["order_id", "date", "amount", "channel"]], lazy=True)
    print("pandera schema: OK")
except pa.errors.SchemaErrors as e:
    print("schema failures:", len(e.failure_cases))
```
<!--output-->
```text
pandera schema: OK
```

```python
expected_site = base_site.sum() - cancelled
expected_shop = base_shop.sum()
checks = {"unique keys": sales["order_id"].is_unique,
          "Website = database without cancellations (within 1 cent)": abs(sales.loc[sales["channel"] == "Website", "amount"].sum() - expected_site) < 0.01,
          "Shop = total displayed by the register (within 0.1%)": abs(sales.loc[sales["channel"] == "Shop", "amount"].sum() - control["displayed_total"].sum()) < 0.001 * control["displayed_total"].sum(),
          "no sale above $5,000": bool((sales["amount"] < 5000).all()),
          "twelve months present": sales["month"].nunique() == 12}
for k, v in checks.items():
    print("OK  " if v else "FAIL", k)
```
<!--output-->
```text
OK   unique keys
OK   Website = database without cancellations (within 1 cent)
OK   Shop = total displayed by the register (within 0.1%)
OK   no sale above $5,000
OK   twelve months present
```

### P.9 Step 8: the log and the dictionary

The log is **already written** during the cleaning; we complete it and lay it out as a table. The dictionary is **generated** from the table, then we add by hand what the machine does not know (definitions, units, rules) (book, 4.1 and 4.2).

```python
record("website export read", pd.DataFrame({"net_amount": site["total_num"]}), "duplicates, tests removed; amounts in dollars (unit corrected after Sept. 15)")
record("sales table", sales.rename(columns={"amount": "net_amount"}), "register + website without cancellations, one row per order")
print(pd.DataFrame(log).to_string(index=False))
```
<!--output-->
```text
                   step  rows        sum                                                                          note
          register read 12678  564472.59                       twelve files, empty amounts rebuilt as quantity x price
scan duplicates removed 12610  561154.69                         68 lines whose amount equals the ticket's gap exactly
    website export read  6078  617715.45 duplicates, tests removed; amounts in dollars (unit corrected after Sept. 15)
            sales table 11339 1161318.82                   register + website without cancellations, one row per order
```

```python
descriptions = {"order_id": "Order number (unique key, shared by register, website, database)", "date": "Order date (day)",
                "amount": "Amount with tax, in dollars, discounts deducted", "line_count": "Number of purchase lines (register only)",
                "rebuilt": "True if a line amount was rebuilt as quantity x price", "channel": "Shop or Website", "source": "Source file: register or site",
                "month": "Month of the order (YYYY-MM)"}
dictionary = pd.DataFrame({"column": sales.columns, "type": [str(t) for t in sales.dtypes], "missing": sales.isna().sum().values,
                           "distinct": sales.nunique().values, "description": [descriptions[c] for c in sales.columns]})
print(dictionary.to_string(index=False))
```
<!--output-->
```text
    column           type  missing  distinct                                                      description
  order_id          int64        0     11339 Order number (unique key, shared by register, website, database)
      date datetime64[us]        0       365                                                 Order date (day)
    amount        float64        0      2606                  Amount with tax, in dollars, discounts deducted
line_count        float64     5897         8                         Number of purchase lines (register only)
   rebuilt           bool        0         2            True if a line amount was rebuilt as quantity x price
   channel            str        0         2                                                  Shop or Website
    source            str        0         2                                    Source file: register or site
     month            str        0        12                                     Month of the order (YYYY-MM)
```

### P.10 Step 9: judge, then open the answer key

We set the delivery criteria **before** opening the truth files, then measure what is left (book, 3.4).

```python
ts = pd.read_csv("data/truth_site.csv"); tr = pd.read_csv("data/truth_register.csv")
true_site = ts[ts["defect"].fillna("") == ""].drop_duplicates("order_ref")
true_revenue_shop = base_shop.sum()
revenue_shop = sales.loc[sales["channel"] == "Shop", "amount"].sum()
removed = register.loc[register["scan_duplicate"], ["file", "line_number"]].merge(tr, left_on=["file", "line_number"], right_on=["file", "file_line_number"], how="left")
print("real scan duplicates:", int(tr["is_duplicate"].sum()), "| lines removed:", len(removed), "| of which real duplicates:", int(removed["is_duplicate"].sum()))
print("Shop revenue: table", round(revenue_shop, 2), "| truth", round(true_revenue_shop, 2), "| gap", round(revenue_shop - true_revenue_shop, 2))
print("Website revenue: table", round(sales.loc[sales["channel"] == "Website", "amount"].sum(), 2), "| truth without cancellations", round(true_site["true_total"].sum(), 2))
```
<!--output-->
```text
real scan duplicates: 67 | lines removed: 68 | of which real duplicates: 67
Shop revenue: table 561154.69 | truth 560973.91 | gap 180.78
Website revenue: table 600164.13 | truth without cancellations 600164.13
```

**Reading the result.** The Website's revenue is **exact** (zero gap). The Shop's is \$180.78 (0.03%) above the truth. There are two causes, and we can put a number on each: the 398 amounts rebuilt as quantity × price ignore the discounts from January to September (+\$241.68 in all), and a \$60.90 line (a "Planter design" from ticket 34537) was wrongly removed: the ticket holds three identical ones, two real purchases and one double scan, and the rule removed two (−\$60.90): $241.68-60.90=180.78$. Out of 67 real scan duplicates, the rule removed 67 (and one line too many).

```python
criteria = {"unique keys": checks["unique keys"], "Website equal to the database without cancellations": checks["Website = database without cancellations (within 1 cent)"],
            "Shop gap below 0.1% of revenue": abs(revenue_shop - true_revenue_shop) < 0.001 * true_revenue_shop,
            "at least 95% of the lines removed are real duplicates": removed["is_duplicate"].sum() >= 0.95 * len(removed),
            "log and dictionary produced": len(log) >= 3 and len(dictionary) == len(sales.columns)}
for k, v in criteria.items():
    print("OK  " if v else "FAIL", k)
print("\nDecision:", "DELIVER the table, with the gap report" if all(criteria.values()) else "DO NOT DELIVER: go back to the cleaning")
```
<!--output-->
```text
OK   unique keys
OK   Website equal to the database without cancellations
OK   Shop gap below 0.1% of revenue
OK   at least 95% of the lines removed are real duplicates
OK   log and dictionary produced

Decision: DELIVER the table, with the gap report
```

One of these criteria can be measured only here: the share of real duplicates among the lines removed comes from the truth file. In real life, you replace it by checking a sample of the removed lines by hand.

> ✅ **Key takeaways.** A clean table is not a "corrected" table: it is a table in which you know **every transformation**, whose **totals** agree with a reference source, and whose **remaining gaps** are written down. Cleaning is finished when you can **explain** the numbers, not when they "look right".

### P.11 The limits of the study

- **A reference database that is itself a source.** Here, the database agrees with both exports once they are cleaned; in reality, it is the **reconciliation** that decides which source is the most reliable.
- **Discounts before October.** The register files from January to September do not contain the discount: an amount rebuilt as quantity × price **ignores** a possible discount.
- **A missing channel.** The Social channel (about 11% of the 2025 revenue in the database) is exported by neither file: the single table covers only two channels out of three, and the revenue it gives **cannot** be compared as is with the accountant's. A coverage check (which channels, what share of the database's total) is part of any reconciliation.
- **Cancellations.** The decision "a cancellation is not a sale" depends on the shop's accounting definition, not on a cleaning rule.
- **No matching of customers.** The table is at the grain of the order; connecting the orders to the CRM requires the fuzzy matching of chapter 2 (section 2.5).
- **Simulated data.** The injected errors are neater than real ones (typography, corrupted files, undocumented changes).

### P.12 Variant: deduplicate the CRM

The same approach applies to the CRM (`data/crm_customers.csv`, 140 test rows, 1,000 duplicates): **normalize**, **match**, **judge** by precision (the share of the pairs found that are right) and recall (the share of the real pairs that are found). Here is a short version, with exact keys on normalized text (book, 2.5).

```python
from unidecode import unidecode

crm = pd.read_csv("data/crm_customers.csv", dtype=str)
crm = crm[crm["email"].fillna("") != "test@example.com"].copy()
simple = lambda s: re.sub(r"[^a-z]", "", unidecode(str(s)).lower())
valid = crm["email"].str.contains(r"^[^@\s]+@[^@\s]+\.[a-z]+$", na=False, case=False)
keys = {"email": crm["email"].str.strip().str.lower().where(valid),
        "name + initial + year": crm["last_name"].map(simple) + "|" + crm["first_name"].map(lambda s: simple(s)[:1]) + "|" + crm["birth_date"].str.extract(r"(\d{4})")[0]}
def pairs(key):
    g = crm.assign(k=key).dropna(subset=["k"]).groupby("k")["crm_id"].apply(list)
    return {(a, b) for ids in g if len(ids) > 1 for i, a in enumerate(ids) for b in ids[i + 1:]}
tcrm = pd.read_csv("data/truth_crm.csv", dtype={"crm_id": str}); tcrm = tcrm[tcrm["customer_id"] >= 0]
true = tcrm.set_index("crm_id")["customer_id"]
n_true = int(tcrm.groupby("customer_id").size().pipe(lambda s: (s * (s - 1) / 2).sum()))
results = {name: pairs(c) for name, c in keys.items()}
results["union"] = results["email"] | results["name + initial + year"]
print("real pairs of duplicates:", n_true)
for name, p in results.items():
    good = sum(true[a] == true[b] for a, b in p)
    print(f"{name:24s} pairs {len(p):4d} | precision {good / len(p):.3f} | recall {good / n_true:.3f}")
```
<!--output-->
```text
real pairs of duplicates: 1050
email                    pairs  698 | precision 0.994 | recall 0.661
name + initial + year    pairs  757 | precision 0.906 | recall 0.653
union                    pairs  992 | precision 0.924 | recall 0.873
```

**Reading the result.** There are 1,050 real pairs of duplicates. The **email** is very precise (99.4%) but finds only 66% of the pairs, because the address is sometimes missing or altered; the key "name + initial + year" finds 65% of them with 91% precision (the year is looked for anywhere in the date, because the column mixes several formats). Their **union** gains a lot of recall (87.3%) and loses precision (92.4%). To go further (typos, swapped first and last names), you need a similarity measure and thresholds: that is the subject of section 2.5.

## Self-assessment

**How to use it.** Answer out loud or in writing **before** reading the solution, in one or two sentences. The solution tells you which sections to reread. Thirty-five correct answers out of forty mean that you have the volume well in hand; the questions on the optional sections (➕ 1.5, 1.6, 2.4, 2.5, 3.4, 3.5, 4.3, and chapter 5) count if you have read them.

### Data Cleaning (chapter 1)

1. Income is missing more often among people under 30; satisfaction is missing more often when it is low; spending is missing at random for 5% of the customers. Name the mechanism of each gap (MCAR, MAR, MNAR) and say what it changes when you delete the incomplete rows.
2. An amount is 9999 in three rows out of 6,000. What does this number probably stand for, and what is the effect on the mean of the three values 20, 30, and 9999?
3. Why is an outlier not always an error? Name three ways to spot one.
4. A register contains 154 lines identical to another line of the same ticket. Can you delete them with a `drop_duplicates`? What should you do?
5. The average order on the website goes from \$103.30 to \$9,913.89 on September 15. What is the most likely explanation, how do you confirm it, and how do you correct it?
6. A date is written `03/04/2025`. Is it March 4 or April 3? How do you remove the doubt?
7. The "city" column contains `City A`, `CITY A`, `city a`, `Cty A`, `City A.`, and `المدينة أ`. Which spellings does a simple normalization (case, spaces, period) fix, and which ones need a lookup table?
8. The text `rÃ©sumÃ©` appears in a file. Where does this error come from, and how do you fix it?
9. You replace all the missing incomes with the mean. What is the effect on the mean and on the spread? Does this method repair an MNAR gap?

### Transforming and Merging Data (chapter 2)

10. Joining 12,678 register lines to a product catalog **on the name** gives 25,356 rows. What happened, how do you detect it before adding anything up, and how do you fix it?
11. Name two checks to make **before** and **after** a join.
12. Twelve register files do not share the same format. How do you stack them without errors?
13. An item priced at \$50 with tax (20% sales tax) costs \$22 to buy. What is its gross margin before tax, and its margin rate (margin divided by the selling price before tax)?
14. What is the difference between `cut` and `qcut`?
15. You go from the grain "order line" to the grain "order". Which check guarantees that nothing was lost?
16. In the stock spreadsheet, the cells contain `ND`, `—`, `out`, and `28 ` (with a space). How do you get to a tidy table (one row, one product, one month)?
17. The name `Dormar` is entered as `Dorrmar`. What is the Levenshtein distance, and what similarity score (0 to 100) does `fuzz.ratio` give? Why not merge automatically above a single threshold?

### Data Quality and Reconciliation (chapter 3)

18. Give a numerical indicator for each of these four dimensions: accuracy, completeness, consistency, timeliness.
19. What is a check that "returns its failures", and why is it more useful than a simple yes or no?
20. Explain the three-step method of reconciliation.
21. The database counts 181 more orders than the platform (\$17,551.32). Is it an error? What has to be decided?
22. A tolerance of 0.1% applies to a total of \$560,973.91. Above what absolute gap does a check fail? Is a gap of \$180.78 tolerated?
23. How do you sort an exception report so as to act first where there is the most to gain?
24. When do you choose pandera, Great Expectations, or simple functions?
25. A column is "100% complete": all its cells are filled with `N/A`. What does this example show about quality indicators?

### Documentation and Data Dictionaries (chapter 4)

26. What should a dataset sheet contain? Name six items.
27. A cleaning log says: 7,140 rows read, 140 tests removed, 677 duplicates removed, 6,323 rows left. Why record the row counts before and after each step?
28. The Website's fourth-quarter revenue is \$211,434 in one place and \$176,195 in another. What is the simplest explanation, and what must you write to avoid the confusion?
29. What does a data dictionary contain, and how do you check automatically that it is not out of date?
30. "Active customer" gives 2,654, 3,148, or 3,875 depending on the definition. What do you do?
31. Does a file's fingerprint (hash) prove that the data are **correct**?
32. What does "redo it from the raw files" mean, and why is it the best documentation?

### Data Privacy and Anonymization (chapter 5)

33. Classify as direct identifier, quasi-identifier, or sensitive data: email address, year of birth, city, state of health, customer number.
34. Name three principles shared by data protection frameworks.
35. Does hashing email addresses without a key protect people? What does a secret key add?
36. Is pseudonymized data anonymous?
37. A table has four groups of 3, 2, 5, and 4 people on the quasi-identifiers. What is its k-anonymity, and what do you do to reach k = 5?
38. Why are 26% of customers "unique" on city, birth year, channel, and loyalty card a problem?
39. Can you publish a table in which the small counts are hidden, but with the row and column totals?
40. In differential privacy, with Laplace noise of scale $1/\varepsilon$, what is the median error for $\varepsilon=0.1$ and for $\varepsilon=1$?

## Solutions to the questions

For the numerical questions, let us **calculate** rather than trust our memory.

```python
import numpy as np, pandas as pd
from unidecode import unidecode
import ftfy
from rapidfuzz import fuzz
from rapidfuzz.distance import Levenshtein

print("Q2  mean of 20, 30, 9999:", round(np.mean([20, 30, 9999]), 1), "| without the placeholder:", np.mean([20, 30]))
print("Q8  mojibake repaired:", ftfy.fix_text("rÃ©sumÃ©"), "| mojibake made:", "résumé".encode("utf-8").decode("cp1252"))
print("Q13 margin before tax:", round(50 / 1.2 - 22, 2), "| margin rate:", round((50 / 1.2 - 22) / (50 / 1.2) * 100, 1), "%")
print("Q17 Levenshtein:", Levenshtein.distance("Dormar", "Dorrmar"), "| fuzz.ratio:", round(fuzz.ratio("Dormar", "Dorrmar"), 1))
print("Q22 tolerance threshold:", round(0.001 * 560973.91, 2), "$ | 180.78 $ tolerated:", 180.78 < 0.001 * 560973.91)
print("Q28 with tax -> before tax:", round(211433.79 / 1.2, 2))
groups = pd.Series([3, 2, 5, 4], index=list("ABCD"))
print("Q37 k-anonymity:", groups.min(), "| groups to suppress or merge for k = 5:", list(groups[groups < 5].index))
print("Q40 median Laplace error: eps = 0.1 ->", round(np.log(2) / 0.1, 2), "| eps = 1 ->", round(np.log(2) / 1, 2))
```
<!--output-->
```text
Q2  mean of 20, 30, 9999: 3349.7 | without the placeholder: 25.0
Q8  mojibake repaired: résumé | mojibake made: rÃ©sumÃ©
Q13 margin before tax: 19.67 | margin rate: 47.2 %
Q17 Levenshtein: 1 | fuzz.ratio: 92.3
Q22 tolerance threshold: 560.97 $ | 180.78 $ tolerated: True
Q28 with tax -> before tax: 176194.83
Q37 k-anonymity: 2 | groups to suppress or merge for k = 5: ['A', 'B', 'D']
Q40 median Laplace error: eps = 0.1 -> 6.93 | eps = 1 -> 0.69
```

**1.** Income missing according to age: **MAR** (the gap depends on an observed variable). Satisfaction missing when it is low: **MNAR** (the gap depends on the value itself). Spending missing at random: **MCAR**. Deleting the incomplete rows is unbiased only in the MCAR case; under MAR and MNAR, the deletion **distorts** the population (for example, fewer young people, fewer unhappy customers) (1.1.3, 1.1.4).

**2.** 9999 is a **special code** (a placeholder typed in to fill the field), not an amount. The mean of 20, 30, and 9999 is 3,349.7, against 25 without the code: a single placeholder ruins the mean. You replace it with a missing value before any calculation (1.1.2).

**3.** An extreme value may be **real** (a very large purchase): an error is judged by the **business rule** (an amount must equal quantity × price, minus the discount), not only by the distance to the mean. Three ways to spot an outlier: the **1.5 interquartile range** rule, the **robust z-score** (median and MAD), and a **business rule** or a cross-check with a reference table (1.2.1 to 1.2.3).

**4.** No. Among these 154 identical lines, the truth points to 67 real double scans and 87 **legitimate** repeats (two identical items bought together). A blind `drop_duplicates` would delete 87 real sales. You compare with a reference source (the ticket's total) and remove only what you can prove (1.3.3, which ignores capitals and therefore counts 163 identical lines; 2.2.7).

**5.** An average amount multiplied by 96 from one day to the next is not a commercial miracle: it is a **change of unit** (cents). You confirm it by the **break in time** (the jump is sharp on September 15) and by a check against a reference source; you correct it by dividing by one hundred **from the break date on**, which brings the average back to \$99.14 (1.4.2).

**6.** Without more information, it is ambiguous: March 4 for an American reader, April 3 for a European one. You remove the doubt with the **source** (does the platform write day/month?), with the **other values of the column** (in `13/04/2025`, the 13 cannot be a month), and by documenting the format you settle on. The month and the day are never guessed row by row without a rule (1.4.3).

**7.** Normalization (case, spaces, final period) brings `CITY A`, `city a`, and `City A.` back to `City A`. The **typo** (`Cty A`) and the **Arabic** spelling cannot be fixed by a general rule: you need a verified **lookup table**, which is also a decision to document (1.4.4, 1.5.6).

**8.** The text was written in **UTF-8**, then read as **cp1252**: each accented letter becomes two characters (this is "mojibake"). You repair it by reading the file again with the right encoding, or with a library such as `ftfy` (code above: `ftfy.fix_text("rÃ©sumÃ©")` returns "résumé") (1.5.2, 1.5.5).

**9.** The mean stays the same, but the **spread shrinks** (you add values that are all equal) and the correlations are weakened. Imputation does not repair an MNAR gap: if the gap depends on the value, the other columns do not let you recover it. In our data, the share of very dissatisfied customers is 4.08% in truth, 2.81% among the observed values, and 2.55% after imputation (1.6.1, 1.6.4).

**10.** Two products carry the same name: the join on the name **multiplies** the rows (12,678 becomes 25,356). You detect it **before adding anything up** by checking the row counts (before and after) and with `validate="m:1"`; you fix it by adding a key that tells the two products apart (here the price), then checking the row counts (2.2.2, 2.2.5).

**11.** **Before**: is the key unique in the right-hand table, and what cardinality do you expect? **After**: is the number of rows the one you expect (unchanged for an n–1 join), and is the total of a numeric column preserved? (2.2.2).

**12.** With **one reading function that takes parameters** for each file (encoding, separator, decimal mark, column names, date format), applied to the twelve files, then a `concat`; each file is checked against its own total line (2.2.3).

**13.** Price before tax $=50/1.2\approx41.67$ dollars; gross margin $=41.67-22=19.67$ dollars; margin rate $=19.67/41.67\approx47.2\%$ (code above). Amounts before tax are compared with costs before tax (2.1.2).

**14.** `cut` splits according to **fixed bounds** (classes whose width you choose, such as age bands); `qcut` splits according to **quantiles** (classes with roughly equal counts) (2.1.4).

**15.** A **control total**: the total amount at the order grain must equal the total at the line grain, and the number of distinct orders must stay the same (2.3.7).

**16.** You read the cells as text, convert `ND` and `—` to **missing** values and `out` to **zero**, strip the spaces before converting, drop the titles and subtotals, then **unpivot** the month columns into rows (`melt`) (2.4.2).

**17.** The Levenshtein distance is **1** (one character to add), and `fuzz.ratio` gives 92.3 (code above). A single threshold mixes two errors with different costs: merging two distinct people cannot be undone, while a missed duplicate can be corrected later. So you use **three zones**: accept, review by hand, reject (2.5.3, 2.5.5, 2.5.6).

**18.** For example: **accuracy**: the gap between the source's total and a reference's; **completeness**: the share of cells filled in; **consistency**: the share of rows that respect a rule between columns (birth before signup); **timeliness**: the age of the latest data (days since the extraction) (3.1.2 to 3.1.6).

**19.** It is a rule that **returns the rows that fail** (and not a simple Boolean): you see **what** to fix and how much of it, and you can sort, count, and attach the exceptions to a report (3.2.1, 3.2.6).

**20.** (1) **Compare the row counts** (same rows, same keys?); (2) **compare the totals** (same sum?); (3) **explain the gap line by line** down to zero (duplicates, units, cancellations, rounding) (3.3.2).

**21.** It is not a data error: the database counts canceled orders as orders, the platform marks them "cancelled". You have to **decide** on the definition of revenue (ordered or collected), then **write it** in the dictionary (3.3.6).

**22.** A tolerance of 0.1% is \$560.97; **\$180.78 is tolerated** (code above), but the gap stays recorded in the report: a tolerance accepts a gap, it does not erase it (3.4.2).

**23.** You **sort by amount** (or by effect on the total) and group by **cause**: 5 exceptions that make up 80% of the gap come before 100 exceptions of a few cents (3.4.5).

**24.** **Homemade functions** are enough for a one-off analysis; **pandera** suits the validation of a DataFrame's schema, declared in the code; **Great Expectations** is worth its weight for a **recurring pipeline** with shared reports (3.5.5).

**25.** A completeness indicator looks only for **empty** cells: `N/A` is text, so the cell counts as filled. An indicator does not replace **validity** and a look at the values; it is always read together with the other dimensions (3.1.8).

**26.** For example: the **source** and the owner, the **extraction date**, the **scope**, the **grain**, the **key**, the **description of the columns**, the **known limits**, the **version**, and the **license or the rights** (4.1.1).

**27.** Because a log with row counts lets you **check each step** (is the number of rows removed the one you expect?) and **trace** an unexplained loss. Here: $7{,}140-140-677=6{,}323$; you can then compare with the truth and see that 674 of the 677 removals were real duplicates (4.1.3 to 4.1.5).

**28.** The first number is **with tax**, the second **before tax**: $211{,}433.79/1.2\approx176{,}194.83$ (code above). In the dictionary and on the report, you must write the **definition** of the amount (with or before tax, discounts deducted or not, exact period) (4.2.6).

**29.** For each column: name, label, type, unit, allowed values, whether it is required, how missing values are coded, example, calculation rule, source, and sensitivity. You test it automatically by comparing its columns, types, and domains with those of the real file: any difference makes the test fail (4.2.1, 4.2.5).

**30.** You do not pick one at random: you **write a single definition** (for example, "at least one order in the last 12 months") in the business glossary, use it everywhere, and state which definition goes with which published number (4.2.6).

**31.** No: a fingerprint proves that the file is **identical** to the one you documented, not that it is **correct**. It protects against silent changes, not against errors that were there from the start (4.3.4).

**32.** It means having a script that, from the **raw files** and a configuration, reproduces the tables and the numbers **with no manual touch-up**. It documents better than any description: if the script gives the same number, the documentation is accurate (4.1.7, 4.3.8).

**33.** **Email address**: direct identifier; **customer number**: direct identifier (indirect if the lookup table is kept separately); **year of birth** and **city**: quasi-identifiers; **state of health**: sensitive data (5.1.2).

**34.** For example: **purpose** (you collect for a declared use), **minimization** (only what is needed), **storage limitation**, **security**, **consent or another legal basis**, and **people's rights** (5.1.3).

**35.** No: the addresses can be found again with a **dictionary** (you hash the plausible addresses and compare: 85.7% recovered in our dataset). A **secret key** (HMAC) kept separately makes this attack impossible without the key, while keeping the same identifier for joining files (5.2.2, 5.2.3).

**36.** No: **pseudonymized** data remain personal data, since the person can in principle be found again (lookup table, cross-referencing). Only irreversible anonymization takes data out of the scope of personal data, and it is hard to guarantee (5.2.5).

**37.** K-anonymity is the **size of the smallest group**: **2** (group B). To reach $k=5$, you have to **generalize** (age bands, regions) or **suppress** the rows of groups A (3), B (2), and D (4), until every group has at least five people (code above) (5.3.2, 5.3.3).

**38.** A person who is **unique** on these four columns can be identified by anyone who knows these four facts (by cross-referencing with another source). A quarter of unique customers means that the table, even with no names, is **not anonymous** (5.3.1, 5.3.5).

**39.** No, not without precautions: if you also publish the row and column totals, the **hidden cells can be recovered by subtraction** (in our example, the seven values that are the only hidden ones in their row are all recovered). You need complementary suppression, or you must leave out the detailed totals (5.4.2).

**40.** The median error is $\ln 2/\varepsilon$: about **6.93** for $\varepsilon=0.1$ and **0.69** for $\varepsilon=1$ (code above): the stronger the protection (small ε), the noisier the count (5.3.7).

## Your self-assessment grid

For each row: **I can explain it** / **I can do it** / **to review**.

| Skill | Where to work on it again |
|---|---|
| Spot and handle missing values according to their mechanism | 1.1 |
| Tell an outlier from an error, choose a rule | 1.2 |
| Detect and handle exact and fuzzy duplicates | 1.3 |
| Correct formats, units, dates, categories, schemas | 1.4 |
| Clean text, encoding, and dates (➕) | 1.5 |
| Impute, and measure the impact (➕) | 1.6 |
| Derive variables and document them | 2.1 |
| Join without multiplying rows, stack files | 2.2 |
| Aggregate and change the grain, with a check | 2.3 |
| Go from wide to long, read a messy spreadsheet (➕) | 2.4 |
| Match records approximately (➕) | 2.5 |
| Measure quality along several dimensions | 3.1 |
| Write validation checks | 3.2 |
| Reconcile two sources and explain the gaps | 3.3 |
| Set tolerances and an exception report (➕) | 3.4 |
| Use pandera or Great Expectations (➕) | 3.5 |
| Document a dataset and its transformations | 4.1 |
| Build and test a data dictionary | 4.2 |
| Trace lineage and replay a number (➕) | 4.3 |
| Pseudonymize, anonymize, measure a re-identification risk | 5.1 to 5.4 |
| Carry out a cleaning and a reconciliation from end to end | Volume project |
