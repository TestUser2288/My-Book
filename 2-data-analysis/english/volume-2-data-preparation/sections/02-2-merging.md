## 2.2 Merging and joining datasets

The owner's request fits in one table, and the data arrive in pieces: twelve register files, a website export, a products table. This section teaches you to **put the pieces back together** without losing or inventing any: understand the types of join and **cardinality**, **check** the row counts before and after each operation, **stack** the register files despite their changing formats, **read** the website export and **harmonize** the two sources into a single sales table, then **look for what is missing**. At the end, you find the same result with three tools (pandas, SQL, R), and you finally open the truth file to judge the work.

### 2.2.1 Four ways to put tables together

There are two families of operations, which do not answer the same question:

- **Joining** (*merge*, *join*) links two tables **side by side**: each row of the first receives, from the second, the columns that correspond to it, according to a **key**. You add **columns**.
- **Stacking** (*concat*, *union*) puts two tables **one below the other**: they must have the same structure. You add **rows**.

For a join, the question that changes everything is: **what do you do with the rows that have no match?** There are four answers, found under the same names in SQL, in R, and in Power Query.

| Type (`how=`) | Keeps… | Rows without a match |
|---|---|---|
| `inner` | only the rows present **on both sides** | lost |
| `left` | **all** the rows of the left table | on the right: empty columns (`NaN`) |
| `right` | all those of the right table | on the left: empty columns |
| `outer` | **all** the rows of both tables | empty columns on one side or the other |

On three product rows and three stock rows, the option `indicator=True` adds a column that says **where each row comes from**: it is the best diagnostic tool for a join.

```python
a = pd.DataFrame({"product_id": [1, 2, 3], "name": ["Bowl", "Vase", "Throw"]})
b = pd.DataFrame({"product_id": [2, 3, 4], "stock": [10, 0, 7]})
print(a.merge(b, on="product_id", how="outer", indicator=True).to_string(index=False))
```
<!--output-->
```text
 product_id  name  stock     _merge
          1  Bowl    NaN  left_only
          2  Vase   10.0       both
          3 Throw    0.0       both
          4   NaN    7.0 right_only
```

Product 1 has no stock (`left_only`), product 4 has no name (`right_only`), products 2 and 3 are present on both sides (`both`). An `inner` join would have kept only these last two; a `left` join, products 1, 2, and 3. **The choice of the type of join is a choice of analysis**: if you want the revenue of **all** the products in the list, including those that sold nothing, you need a `left` join starting from the product list; an `inner` join would make these products **disappear** without the slightest message.

> ⚠️ **Pitfall: the `inner` join that makes rows disappear.** By default, `merge` makes an `inner` join. If the key is badly written on one side (a capital letter, a space), the rows concerned **disappear** without an error. So always check the number of rows before and after.

### 2.2.2 Cardinality and checking the row counts

The **cardinality** of a join says how many rows on the right correspond to one row on the left.

- **1–1**: each key appears at most once on both sides (a customer, their identity record).
- **1–n** (or **n–1** seen from the other side): one key of the "one" table corresponds to several rows of the other (a product, its sales lines). This is the most common case, and the healthiest: you **add columns** without changing the number of rows of the "n" table.
- **n–n**: the key is repeated **on both sides**. Each row on the left is associated with **all** the rows on the right that have the same key: the number of rows **multiplies**. It is almost always an accident.

You test cardinality with the parameter `validate` (`"1:1"`, `"1:m"`, `"m:1"`, `"m:m"`): pandas raises an error if reality does not match what you **declared**. (`"m:m"` is accepted but verifies nothing.) It is the simplest way to turn an unspoken assumption into a check. And four checks, to make after **every** join, sum up the method of the chapter:

1. the **number of rows** before and after (a `left` join starting from the "n" table must not change it);
2. the **sum** of a column of the "n" table before and after;
3. the **number of rows without a match** (`indicator`);
4. the **uniqueness** of the key on the "one" side.

```python
def check_join(left, right, key, how="left"):
    r = left.merge(right, on=key, how=how, indicator=True)
    return {"rows before": len(left), "rows after": len(r),
            "duplicate keys on the right": int(right.duplicated(key).sum()),
            "without a match": int((r["_merge"] == "left_only").sum())}
print(check_join(lines, prod[["product_id", "purchase_cost"]], "product_id"))
```
<!--output-->
```text
{'rows before': 83905, 'rows after': 83905, 'duplicate keys on the right': 0, 'without a match': 0}
```

```python hide
c0 = check_join(lines, prod[["product_id", "purchase_cost"]], "product_id")
NUM("ctrl_before", c0["rows before"]); NUM("ctrl_after", c0["rows after"]); NUM("ctrl_dup", c0["duplicate keys on the right"]); NUM("ctrl_without", c0["without a match"])
```
<!--output-->
```text
NUM ctrl_before 83905
NUM ctrl_after 83905
NUM ctrl_dup 0
NUM ctrl_without 0
```

For the join of the sales lines with the products, the checks made by this function pass: 83,905 rows before and 83,905 after, no duplicate key on the products side (0), no row without a match (0). The fourth check, the sum, then follows by itself: if no row is added or lost, the sum of a column cannot move. **We can go ahead.** Keep this little function: later on, you will see joins that do not pass.

### 2.2.3 Stacking the twelve register files

The shop's register sends **one file per month**. To answer the owner, you have to put them end to end, and that is where the trouble begins: **the format changed during the year**. This phenomenon has a name, **schema drift**: the source evolved (a software update, a change of regional settings) and told nobody.

| Months | File encoding | Separator | Decimal mark | Name of the quantity column | Date | Other differences |
|------------|----------------|---------|---------|--------------|----------------|------------------|
| January to June | `cp1252` (old Windows) | `;` | `,` | "Qty" | `dd/mm/yyyy` | |
| July to September | UTF-8 with a "BOM" | `;` | `,` | "Quantity" | `dd/mm/yy` (2-digit year) | |
| October to December | UTF-8 with a "BOM" | `,` | `.` | "Qty" | `dd/mm/yyyy` | an extra column "Discount (%)", fields in quotation marks |

(The BOM, *byte order mark*, is an invisible signature that some programs place at the start of a UTF-8 file.) Each file begins with **three title rows** (one of them empty), repeats its **header** about every sixty lines (as on each printed "page"), and ends with a **total row**. In all three formats, the day comes before the month: `03/11/2025` is November 3. None of these features is an error; they are **layout conventions** that a program has to know. The most robust approach is to **guess nothing by hand**: **detect** the format of each file, then apply the same steps. First, open the file as bytes and choose the encoding: try UTF-8, and fall back on `cp1252` if the decoding fails.

```python
import io, glob, os
def read_raw(path):
    raw = open(path, "rb").read()
    try:
        text = raw.decode("utf-8-sig")        # "sig": removes the BOM, the byte order mark
    except UnicodeDecodeError:
        text = raw.decode("cp1252")
    rows = text.splitlines()
    sep = ";" if rows[3].count(";") > rows[3].count(",") else ","
    return rows, sep
```

The separator is detected on the header row (the fourth): it has more semicolons than commas in a semicolon file, and the other way around (decimal commas do not appear in the header). Next, read the body as **text** (never an automatic conversion: we convert explicitly), remove the total and the repeated headers, and harmonize the column names.

```python
RENAME = {"Ticket no.": "ticket", "Ticket": "ticket", "Qty": "quantity", "Quantity": "quantity", "Date": "date", "Time": "time",
          "Item": "item", "Category": "category", "Unit price": "unit_price", "Discount (%)": "discount_pct", "Amount": "amount"}
def open_register(path):
    rows, sep = read_raw(path)
    dec = "," if sep == ";" else "."
    total = float(rows[-1].split(sep)[-1].replace(dec, "."))
    df = pd.read_csv(io.StringIO("\n".join(rows[3:-1])), sep=sep, dtype=str, keep_default_na=False).rename(columns=RENAME)
    return df[~df["ticket"].isin(["Ticket no.", "Ticket"])].copy(), total, dec
```

What remains is to **set the types**: numbers (replacing the local decimal mark with a point), whole quantity, date (the format depends on the length of the text: ten characters for a four-digit year, eight for a two-digit year).

```python
def type_register(df, dec, name):
    for c in ["unit_price", "amount", "discount_pct"]:
        df[c] = pd.to_numeric(df[c].str.replace(dec, "."), errors="coerce") if c in df else np.nan
    df["quantity"] = df["quantity"].astype(int)
    df["date"] = pd.to_datetime(df["date"], format="%d/%m/%Y" if len(df["date"].iloc[0]) == 10 else "%d/%m/%y")
    df["file"] = name
    df["order_id"] = df["ticket"].str.lstrip("T").astype(int)
    return df
```

We then apply the same functions to the twelve files, stack them with `pd.concat`, and build a control table **at the same time**: for each file, the **total displayed at the foot** and the **sum of the amounts read**. The total row of the file serves as a **control total**.

```python
pieces, ctrl = [], []
for f in sorted(glob.glob("data/register/register_2025-*.csv")):
    df, total, dec = open_register(f)
    df = type_register(df, dec, os.path.basename(f))
    pieces.append(df)
    ctrl.append((os.path.basename(f), len(df), total, round(df["amount"].sum(), 2), int(df["amount"].isna().sum())))
register = pd.concat(pieces, ignore_index=True)
ctrl = pd.DataFrame(ctrl, columns=["file", "lines", "displayed_total", "sum_read", "empty_amounts"])
ctrl["gap"] = (ctrl["displayed_total"] - ctrl["sum_read"]).round(2)
print(len(register), "lines |", register["file"].nunique(), "files")
print(ctrl.iloc[[0, 3, 6, 9, 11]].to_string(index=False))
```
<!--output-->
```text
12678 lines | 12 files
                file  lines  displayed_total  sum_read  empty_amounts     gap
register_2025-01.csv    955         38882.41  37826.31             36 1056.10
register_2025-04.csv   1013         45832.57  45426.14             31  406.43
register_2025-07.csv    877         41595.82  41035.68             21  560.14
register_2025-10.csv   1138         51321.48  49839.95             38 1481.53
register_2025-12.csv   1694         73384.87  70924.34             63 2460.53
```

```python hide
# the format described in the table really is that of the files (the prose claims, the code checks)
fmts = {os.path.basename(f): read_raw(f)[1] for f in sorted(glob.glob("data/register/register_2025-*.csv"))}
assert all(fmts[f"register_2025-{m:02d}.csv"] == (";" if m <= 9 else ",") for m in range(1, 13))
enc = {}
for f in sorted(glob.glob("data/register/register_2025-*.csv")):
    try:
        open(f, "rb").read().decode("utf-8-sig"); enc[os.path.basename(f)] = "utf-8"
    except UnicodeDecodeError:
        enc[os.path.basename(f)] = "cp1252"
assert [enc[f"register_2025-{m:02d}.csv"] for m in range(1, 13)] == ["cp1252"] * 6 + ["utf-8"] * 6
for m in range(1, 13):
    header = read_raw(f"data/register/register_2025-{m:02d}.csv")[0][3]
    assert ("Quantity" in header) == (7 <= m <= 9) and ("Qty" in header) == (m <= 6 or m >= 10) and ("Discount (%)" in header) == (m >= 10)
reg_ref, ctrl_ref = T.load_register()
assert (register.loc[register["file"].str[14:16].astype(int).between(7, 9), "date"].dt.year == 2025).all()
assert len(reg_ref) == len(register) and abs(reg_ref["amount"].sum() - register["amount"].sum()) < 0.01
NUM("n_register", len(register)); NUM("empty_total", ctrl["empty_amounts"].sum()); NUM("share_empty", ctrl["empty_amounts"].sum() / len(register) * 100)
NUM("gap_total", ctrl["gap"].sum()); NUM("displayed_total_year", ctrl["displayed_total"].sum()); NUM("sum_read_year", ctrl["sum_read"].sum())
NUM("gap_min", ctrl["gap"].min()); NUM("gap_max", ctrl["gap"].max())
```
<!--output-->
```text
NUM n_register 12678
NUM empty_total 399
NUM share_empty 3.1471840984382395
NUM gap_total 13077.49
NUM displayed_total_year 560973.91
NUM sum_read_year 547896.4199999999
NUM gap_min 406.43
NUM gap_max 2460.53
```

Stacked, the twelve files give 12,678 sales lines. But the control table is **clear**: for each file, the sum of the amounts read is **below** the total displayed by the register, by a gap that ranges from \$406 to \$2,461 depending on the month. Over the year, the register announces \$560,973.91, and our table contains only \$547,896.42, which is **\$13,077.49 less**. A join or a read that "works" without an error can lose money in this way, and it is the **total row of the file**, which we could have thrown away with the titles, that revealed it.

Where does the gap come from? The column `empty_amounts` gives the lead: **399 lines (3.1%) have no amount** (an empty cell in the export). Yet a register line contains what it takes to **rebuild** its amount: quantity × unit price, minus the discount. The discount is written only in the files from October to December; before that, it is unknown, and we assume zero (this is an **assumption** to document, which we will test later). The rebuilt amounts are **flagged**, never silently mixed with the amounts read.

```python
register["empty_amount"] = register["amount"].isna()
discount = register["discount_pct"].fillna(0)
register["corrected_amount"] = register["amount"].fillna((register["quantity"] * register["unit_price"] * (1 - discount / 100)).round(2))
register["same_as_previous"] = register.duplicated(["ticket", "date", "time", "item", "category", "quantity", "unit_price", "amount"])
by_file = register.groupby("file")["corrected_amount"].sum().round(2).values
print("gap remaining over the year:", round(by_file.sum() - ctrl["displayed_total"].sum(), 2), "$")
print("lines strictly identical to an earlier line:", int(register["same_as_previous"].sum()))
```
<!--output-->
```text
gap remaining over the year: 3498.68 $
lines strictly identical to an earlier line: 154
```

```python hide
gap_left = by_file.sum() - ctrl["displayed_total"].sum()
NUM("gap_left", gap_left); NUM("gap_left_pct", gap_left / ctrl["displayed_total"].sum() * 100)
NUM("n_identical", register["same_as_previous"].sum()); NUM("amount_identical", register.loc[register["same_as_previous"], "corrected_amount"].sum())
without_ident = register.loc[~register["same_as_previous"], "corrected_amount"].sum() - ctrl["displayed_total"].sum()
NUM("gap_without_ident", without_ident); NUM("gap_without_ident_pct", without_ident / ctrl["displayed_total"].sum() * 100)
```
<!--output-->
```text
NUM gap_left 3498.679999999935
NUM gap_left_pct 0.6236796288796986
NUM n_identical 154
NUM amount_identical 7009.279999999999
NUM gap_without_ident -3510.5999999999767
NUM gap_without_ident_pct -0.6258045048832978
```

After the rebuilding, the gap does not disappear: it **changes sign**. Instead of \$13,077 **missing**, there is now \$3,499 **too much** (0.62% of the total). The main cause is the file's second anomaly: lines **strictly identical** to an earlier line, 154 of them, worth \$7,009: some are probably **double scans** at the register.

Should you delete them? The control total says **how many** dollars there are in excess, not **which** lines are, because two identical lines can also be **legitimate**: a customer who buys the same item twice, recorded in two passes. Here is the arithmetic of the two possible decisions.

| Decision | Gap with the register's total |
|---|---|
| keep all the lines (and flag them) | +\$3,499 (+0.62%) |
| delete all the identical lines | −\$3,511 (−0.63%) |

The two errors are of the same size and of opposite sign: neither decision is exact, and the right answer is to **delete nothing without proof**: you **keep** the lines, you **flag** them (`same_as_previous`), and you **write down** the remaining uncertainty (about 0.6% of the register's revenue). At the end of the section, we will open the truth file to find out what really happened.

```python hide
from style import setup, BLUE, ORANGE, RED, MUTED, AQUA, VIOLET, save
import matplotlib.pyplot as plt
setup()
fig, ax = plt.subplots(figsize=(7.2, 3.2))
month = np.arange(12)
ax.bar(month - 0.2, ctrl["gap"].values, 0.4, color=ORANGE, label="before: displayed total − sum of the amounts read")
ax.bar(month + 0.2, ctrl["displayed_total"].values - by_file, 0.4, color=BLUE, label="after rebuilding the empty amounts")
ax.axhline(0, color=MUTED, lw=0.8)
ax.set_xticks(month); ax.set_xticklabels(["Jan.", "Feb.", "Mar.", "Apr.", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec."], fontsize=8)
ax.set_ylabel("dollars"); ax.yaxis.set_major_formatter(lambda v, p: f"{v:,.0f}"); ax.set_ylim(-900, 3300); ax.legend(loc="upper left", fontsize=8)
ax.set_title("Gap between the register's displayed total and the sum of the lines", loc="left")
save(fig, "ch02-register-gaps.png")
```
<!--output-->
```text
figure: ch02-register-gaps.png
```

![Monthly gap between the total displayed at the foot of each register file and the sum of the amounts read: before correction, the empty amounts make money "go missing" (orange bars, positive); after rebuilding, the duplicated lines make too much appear (blue bars, mostly negative).](figures/ch02-register-gaps.png)

### 2.2.4 Reading the website export

The website export is of another kind: one file of order headers (`site_orders.csv`) and one file of lines (`site_lines.csv`), linked by the reference `order_ref`. Everything is written **as text**, and the method is the same: convert nothing automatically, **look** first.

```python
site = pd.read_csv("data/site_orders.csv", dtype=str, keep_default_na=False)
site_lines = pd.read_csv("data/site_lines.csv")
print(site[["order_ref", "created_at", "status", "total", "currency"]].head(4).to_string(index=False))
print(site["status"].value_counts().to_dict())
print(site["currency"].value_counts().to_dict())
```
<!--output-->
```text
 order_ref          created_at status    total currency
WEB-023473 2025-01-01 09:27:00   PAID  34,92 $      USD
WEB-023450 2025-01-01 11:44:00   paid  63,66 $      usd
WEB-023464 2025-01-01 13:14:00   paid 195,40 $      USD
WEB-023465 2025-01-01 14:22:00   paid  81,07 $      USD
{'paid': 3629, 'PAID': 1537, 'Paid': 907, 'cancelled': 186}
{'USD': 4987, 'usd': 643, '$': 629}
```

Three remarks. The **status** of a paid order is written in three ways (`paid`, `PAID`, `Paid`): a comparison with `== "paid"` would leave out 40% of the paid orders. The **currency** is written in three ways too (`USD`, `usd`, `$`): a single currency in reality, but a `groupby` on the raw column would make three groups of it. And the **amount** is a text, with or without a symbol, with a comma or a point depending on the row: `"34,92 $"`, `"158.42"`. The sneakiest problem is elsewhere: let us look at the order of magnitude of the amount month by month, after a conversion that ignores any exotic format for now.

```python
site["raw"] = pd.to_numeric(site["total"].str.replace("$", "").str.replace(" ", "").str.replace(",", "."), errors="coerce")
site["datetime"] = pd.to_datetime(site["created_at"].str.replace("Z", "", regex=False), format="ISO8601")
site["month"] = site["datetime"].dt.month
medians = site[site["customer_email"].str.lower() != "test@example.com"].groupby("month")["raw"].median().round(0)
print(medians.loc[7:11].to_string())
```
<!--output-->
```text
month
7       91.0
8       87.0
9     1741.0
10    8426.0
11    7190.0
```

```python hide
st = site["status"].value_counts(); paid = st[st.index.str.lower() == "paid"]
NUM("share_paid_out", (1 - st["paid"] / paid.sum()) * 100)
NUM("med_aug", medians.loc[8]); NUM("med_sept", medians.loc[9]); NUM("med_oct", medians.loc[10])
sp = site[site["customer_email"].str.lower() != "test@example.com"]
sp = sp.assign(utc=sp["created_at"].str.endswith("Z"))
NUM("med_not_utc", sp.loc[~sp["utc"], "raw"].median()); NUM("med_utc", sp.loc[sp["utc"], "raw"].median())
NUM("first_utc", sp.loc[sp["utc"], "datetime"].min().day)
```
<!--output-->
```text
NUM share_paid_out 40.243701630166306
NUM med_aug 87.0
NUM med_sept 1741.0
NUM med_oct 8426.0
NUM med_not_utc 83.23
NUM med_utc 7901.0
NUM first_utc 15
```

Here is an anomaly that **only an order-of-magnitude check** detects: the **median amount** is \$87 in August, \$1,741 in September, and \$8,426 in October. Nobody sold \$8,000 worth of candles in a typical order: from a certain date on, the platform exports the amounts **in cents**. The break coincides with another change, a discreet one: from September 15, the text of the date ends with a `Z` (ISO 8601, UTC time), which it did not before. An update of the website changed **two things at once**, and announced neither. The hypothesis to test: *the amounts are in cents exactly when the date carries the `Z`*. The raw median is \$83 without the `Z` and \$7,901 with it.

We **test the hypothesis** in the only convincing way: correct, then **compare with another source**, here the sum of the detail lines of each order, which is independent of the total amount in the header.

```python
site["in_utc"] = site["created_at"].str.endswith("Z")
site["total_num"] = np.where(site["in_utc"], site["raw"] / 100, site["raw"])
site_lines["amount"] = (site_lines["qty"] * site_lines["unit_price"] * (1 - site_lines["discount_pct"] / 100)).round(2)
sum_lines = site_lines.groupby("order_ref")["amount"].sum().rename("sum_lines")
test = site[site["customer_email"].str.lower() != "test@example.com"].drop_duplicates("order_ref").merge(sum_lines, on="order_ref", how="left")
print("orders whose total equals the sum of the lines:", round(((test["total_num"] - test["sum_lines"]).abs() < 0.011).mean() * 100, 1), "%")
```
<!--output-->
```text
orders whose total equals the sum of the lines: 100.0 %
```

```python hide
NUM("share_total_equal", ((test["total_num"] - test["sum_lines"]).abs() < 0.011).mean() * 100); NUM("n_test_ctrl", len(test))
```
<!--output-->
```text
NUM share_total_equal 100.0
NUM n_test_ctrl 6078
```

Of 6,078 orders, **100%** have a total equal to the sum of their lines: the hypothesis "cents if and only if `Z`" is confirmed, to the cent. The **date** itself remains to be examined. A `Z` means "UTC time": if that were really the case, the order times should shift by one or more hours compared with those before the update, since the shop is not on UTC time. Let us compare the average hour of the orders before and after.

```python
mean_hour = site.assign(h=site["datetime"].dt.hour).groupby("in_utc")["h"].mean().round(2)
print(mean_hour.to_dict())
```
<!--output-->
```text
{False: 15.45, True: 15.37}
```

```python hide
NUM("h_before", mean_hour.loc[False]); NUM("h_after", mean_hour.loc[True])
```
<!--output-->
```text
NUM h_before 15.45
NUM h_after 15.37
```

The average hour (in decimal hours) is 15.45 before and 15.37 after: **no shift**. So the `Z` is a label with no effect on the times: the timestamps stayed in local time despite the label. We will treat them as local times, **documenting** the assumption (and reporting it to the person in charge of the website). This way of reasoning, testing a hypothesis on the distribution rather than believing it, is worth more than any time zone conversion made "just in case".

What remains is to **filter**. Three categories of rows are not sales: the **test orders** (address `test@example.com`), the **export duplicates** (the same reference twice: the export was run again), and the **canceled orders**. We remove them **in this order, counting what we remove**, so that we can account for it.

```python
site["email_norm"] = site["customer_email"].str.strip().str.lower()
n0 = len(site)
s1 = site[site["email_norm"] != "test@example.com"]
s2 = s1.drop_duplicates("order_ref")
s3 = s2[s2["status"].str.lower() != "cancelled"]
print("raw export:", n0, "| without tests:", len(s1), "| without duplicates:", len(s2), "| without canceled:", len(s3))
site_orders = site.assign(is_test=site["email_norm"] == "test@example.com", is_duplicate=site.duplicated("order_ref"), status_norm=site["status"].str.lower())
```
<!--output-->
```text
raw export: 6259 | without tests: 6199 | without duplicates: 6078 | without canceled: 5897
```

```python hide
NUM("site_raw", n0); NUM("site_tests", n0 - len(s1)); NUM("site_duplicates", len(s1) - len(s2)); NUM("site_cancelled", len(s2) - len(s3)); NUM("site_net", len(s3))
NUM("revenue_cancelled", s2.loc[s2["status"].str.lower() == "cancelled", "total_num"].sum()); NUM("revenue_site_net", s3["total_num"].sum())
ord_ref, lines_ref = T.read_website()
assert abs(ord_ref.loc[~ord_ref.is_test & ~ord_ref.is_duplicate & (ord_ref.status_norm != "cancelled"), "total_num"].sum() - s3["total_num"].sum()) < 0.01
```
<!--output-->
```text
NUM site_raw 6259
NUM site_tests 60
NUM site_duplicates 121
NUM site_cancelled 181
NUM site_net 5897
NUM revenue_cancelled 17551.32
NUM revenue_site_net 600164.1299999999
```

The export contains 6,259 rows; we remove 60 tests, 121 duplicates, and 181 canceled orders, which leaves **5,897 orders** (\$600,164.13 of revenue). The canceled orders amounted to \$17,551.32: they were not sold, and counting them would inflate revenue.

> 💡 **Intuition.** An export is not a fact, it is a **document** produced by a piece of software, with its conventions and its accidents. Before calculating with it, **read it as you would read a report**: what does it contain, what does each row mean, what has changed? The two accidents of this export (the cents, the duplicates) are detected by **orders of magnitude** and by **counting**, not by reading row after row.

### 2.2.5 Linking the sales to the products: the join that multiplies

The register records neither a product number nor a purchase cost, only the **name of the item** and its unit price. To compute a margin, we have to find the product in the products table. The first idea is to join **on the name**, normalized with the function `text_key` from section 2.1.6.

```python
products = pd.read_csv("data/products.csv")
register["name_key"] = register["item"].map(text_key)
products["name_key"] = products["product_name"].map(text_key)
by_name = register.merge(products[["name_key", "product_id", "purchase_cost"]], on="name_key", how="left")
print("lines before:", len(register), "| after the join on the name:", len(by_name))
try:
    register.merge(products[["name_key", "product_id"]], on="name_key", validate="m:1")
except Exception as e:
    print(type(e).__name__, ":", str(e).splitlines()[0])
```
<!--output-->
```text
lines before: 12678 | after the join on the name: 25356
MergeError : Merge keys are not unique in right dataset; not a many-to-one merge
```

```python hide
NUM("n_before_name", len(register)); NUM("n_after_name", len(by_name)); NUM("revenue_by_name", by_name["amount"].fillna(0).sum()); NUM("revenue_without_name", register["amount"].fillna(0).sum())
```
<!--output-->
```text
NUM n_before_name 12678
NUM n_after_name 25356
NUM revenue_by_name 1095792.8399999999
NUM revenue_without_name 547896.4199999999
```

The number of rows **doubles**: from 12,678 to 25,356. The cause, seen in 2.1.6: **each product name is carried by two products**, so each register line ends up associated with both. Revenue, recomputed on this table, would go from \$547,896 to \$1,095,793. This is the classic trap of the **n–n** join: no error, a result that is **twice too large**. The parameter `validate="m:1"` catches it, with a clear message (the last line displayed above); that is why you should **always** declare it.

What can we do? Look for a **second element for the key**. The two products that share a name have **different prices** (with one exception, see below): the price of the register line should equal the price in the product list plus the 3% rise of January 1, 2025, which lets us decide between them. Joining on a **price** raises a technical problem: decimal numbers are not always exactly equal (rounding). So we join on the name, then **filter** the candidates whose price is "close enough" (within one cent).

```python
products["price_2025"] = (products["selling_price"] * 1.03).round(2)
c = register.reset_index().merge(products[["name_key", "product_id", "price_2025", "purchase_cost"]], on="name_key")
c = c[(c["unit_price"] - c["price_2025"]).abs() < 0.011]
n = c.groupby("index").size()
print("lines matched to a single product:", int((n == 1).sum()), "| ambiguous:", int((n > 1).sum()), "| without a candidate:", len(register) - len(n))
```
<!--output-->
```text
lines matched to a single product: 12452 | ambiguous: 226 | without a candidate: 0
```

```python hide
NUM("n_unique", (n == 1).sum()); NUM("n_ambiguous", (n > 1).sum()); NUM("n_without_cand", len(register) - len(n))
twins = products[products["name_key"].map(products.groupby("name_key")["price_2025"].nunique()) == 1]
NUM("n_twin_products", len(twins)); NUM("id_t1", twins["product_id"].iloc[0]); NUM("id_t2", twins["product_id"].iloc[1])
NUM("price_twins", twins["selling_price"].iloc[0]); NUM("cost_twins", twins["purchase_cost"].iloc[0]); NUM("cost_twins_2", twins["purchase_cost"].iloc[1])
```
<!--output-->
```text
NUM n_unique 12452
NUM n_ambiguous 226
NUM n_without_cand 0
NUM n_twin_products 2
NUM id_t1 62
NUM id_t2 72
NUM price_twins 2.9
NUM cost_twins 1.53
NUM cost_twins_2 1.53
```

With the price, **12,452 lines** find a **single** product, none is without a candidate, and 226 remain **ambiguous**. These correspond to one pair of products, numbers 62 and 72 (both called "Notepad matte"), which have **exactly the same price** (\$2.90) **and the same purchase cost** (\$1.53 for both): **nothing** in the register line can tell which product it is. Two consequences:

- the identity of the product remains **unknown** for these 226 lines: we leave `product_id` **empty** rather than drawing lots;
- but the **margin is not affected**, since the two products have the same cost: we can fill in the mean of the candidates' costs. This is an **ambiguity with no consequence for the question asked**, and that is what you should write (it would have one for a question about the stock of each product).

We store this result in the register table: the product number when it is unique, the purchase cost in every case.

```python
unique = n[n == 1].index
register["product_id"] = np.nan
register.loc[unique, "product_id"] = c[c["index"].isin(unique)].set_index("index")["product_id"]
register["purchase_cost"] = c.groupby("index")["purchase_cost"].mean()
print(register[["item", "unit_price", "product_id", "purchase_cost"]].head(3).to_string(index=False))
print("lines without product_id:", int(register["product_id"].isna().sum()), "| without a cost:", int(register["purchase_cost"].isna().sum()))
```
<!--output-->
```text
         item  unit_price  product_id  purchase_cost
Skillet matte       40.07         2.0          21.47
   Rug nordic       64.79        26.0          28.56
Teapot rustic       52.43         5.0          24.65
lines without product_id: 226 | without a cost: 0
```

```python hide
ref_prod = T.match_register_products(reg_ref, T.load_products())
assert (ref_prod["product_id"].fillna(-1).values == register["product_id"].fillna(-1).values).all()
```

For the website, the question does not arise: the lines carry a **product reference** (`sku`, such as `P043`) that directly contains the product number. A real key is worth more than the best reconstruction: if you can get an identifier from the source rather than a label, **ask for it**.

> ⚠️ **Pitfall: items with the same name.** In our data, this is a by-product of how they were made; in real life, it is common (two customers named "Smith", two items called "Blue cushion" in different sizes). **A name is never a key.** When you are forced to join on a label, test the uniqueness of the key (`validate=`), add a second criterion, and **count** what remains ambiguous.

```python hide
fig, ax = plt.subplots(figsize=(7.2, 2.6))
labels = ["register lines", "after joining on\nthe name alone", "after joining on\nname + price (unique)", "ambiguous (same name,\nsame price)"]
vals = [len(register), len(by_name), int((n == 1).sum()), int((n > 1).sum())]
ax.barh(labels[::-1], vals[::-1], color=[MUTED, ORANGE, RED, BLUE])
for i, v in enumerate(vals[::-1]):
    ax.text(v + 300, i, f"{v:,.0f}", va="center", fontsize=8)
ax.set_xlim(0, 30000); ax.set_xlabel("number of lines"); ax.grid(axis="y", visible=False)
ax.xaxis.set_major_formatter(lambda v, p: f"{v:,.0f}")
ax.set_title("A join on the name alone doubles the number of lines", loc="left")
save(fig, "ch02-join-row-counts.png")
```
<!--output-->
```text
figure: ch02-join-row-counts.png
```

![Number of register lines before and after the join with the products: the join on the name alone doubles the lines; adding the price to the key restores a single product, except for one pair of indistinguishable products.](figures/ch02-join-row-counts.png)

### 2.2.6 Harmonizing and stacking: the sales table

The two sources are now clean. To stack them, they must have the **same schema**: same column names, same types, same units. You **design it first**, like a contract.

| Common column | Definition | Register | Website |
|------------------------------|---------------------|------------------------------|------------------------------|
| `source`, `channel` | where the line comes from | `register`, `Shop` | `website`, `Website` |
| `order_id` | order number | ticket number without the `T` | reference without `WEB-` |
| `date` | day of the sale | date of the ticket | date of the timestamp |
| `product_id`, `product_name`, `category` | product, in normalized writing | rebuilt (2.2.5); name and category taken from the product list | `sku` converted; name and category taken from the product list |
| `quantity`, `unit_price`, `discount_pct` | as in the source | discount known only in the last quarter | `qty`, `unit_price`, `discount_pct` |
| `amount` | amount paid, with tax, **in dollars** | read, or rebuilt | quantity × price × (1 − discount) |
| `purchase_cost` | unit purchase cost | from the product list | from the product list |
| `rebuilt_amount`, `same_as_previous` | **quality flags** | yes / line identical to an earlier one | no |

The schema is the **contract** between the sources and the analysis: if a column cannot be filled honestly, you leave it **empty** rather than giving it a plausible value. Let us build the register part first. The name and the category come from the **product list** (a single way of writing each product, where the register sometimes uses capitals).

```python
name_ref = products.drop_duplicates("name_key").set_index("name_key")[["product_name", "category"]]
s_register = register.drop(columns=["category"]).join(name_ref, on="name_key")
s_register = s_register.assign(source="register", channel="Shop", amount=s_register["corrected_amount"], rebuilt_amount=s_register["empty_amount"])
print(s_register[["order_id", "product_name", "category", "quantity", "amount", "rebuilt_amount"]].head(3).to_string(index=False))
```
<!--output-->
```text
 order_id  product_name category  quantity  amount  rebuilt_amount
    23468 Skillet matte Cookware         1   40.07           False
    23468    Rug nordic     Home         1   64.79           False
    23458 Teapot rustic Cookware         1   52.43           False
```

Then the website part: keep only the valid orders, link the lines to their order, convert the product reference, compute the amount, and add the name, category, and cost from the product list with an **m:1** join (verified).

```python
ok = site_orders[~site_orders["is_test"] & ~site_orders["is_duplicate"] & (site_orders["status_norm"] != "cancelled")]
ls = site_lines.merge(ok[["order_ref", "datetime"]].assign(order_id=ok["order_ref"].str[4:].astype(int)), on="order_ref", validate="m:1")
ls = ls.assign(product_id=ls["sku"].str[1:].astype(int), quantity=ls["qty"])      # unit_price and discount_pct already have the right name
s_website = ls.merge(products[["product_id", "product_name", "category", "purchase_cost"]], on="product_id", validate="m:1")
s_website = s_website.assign(source="website", channel="Website", date=s_website["datetime"].dt.normalize(), rebuilt_amount=False, same_as_previous=False)
print("lines of valid orders:", len(ls), "| lines after the product join:", len(s_website))
```
<!--output-->
```text
lines of valid orders: 13510 | lines after the product join: 13510
```

All that is left is to **stack** the two parts, keeping only the columns of the contract, in the same order, then to compute the margin (2.1.2).

```python
cols = ["source", "channel", "order_id", "date", "product_id", "product_name", "category", "quantity", "unit_price", "discount_pct", "amount",
        "purchase_cost", "rebuilt_amount", "same_as_previous"]
sales = pd.concat([s_register[cols], s_website[cols]], ignore_index=True)
sales["margin_before_tax"] = sales["amount"] / 1.20 - sales["quantity"] * sales["purchase_cost"]
summary = sales.groupby("channel").agg(lines=("amount", "size"), orders=("order_id", "nunique"), revenue=("amount", "sum"), margin=("margin_before_tax", "sum"))
print(summary.round(0).to_string())
```
<!--output-->
```text
         lines  orders   revenue    margin
channel                                   
Shop     12678    5442  564473.0  178813.0
Website  13510    5897  600164.0  189431.0
```

```python hide
ref_s, _ = T.sales_2025()
assert len(ref_s) == len(sales) and abs(ref_s["amount"].sum() - sales["amount"].sum()) < 0.01 and abs(ref_s["margin_before_tax"].sum() - sales["margin_before_tax"].sum()) < 0.01
NUM("n_sales", len(sales)); NUM("n_orders_shop", summary.loc["Shop", "orders"]); NUM("n_orders_site", summary.loc["Website", "orders"])
NUM("revenue_shop", summary.loc["Shop", "revenue"]); NUM("revenue_site", summary.loc["Website", "revenue"]); NUM("margin_shop", summary.loc["Shop", "margin"]); NUM("margin_site", summary.loc["Website", "margin"])
NUM("margin_rate_sales", sales["margin_before_tax"].sum() / (sales["amount"].sum() / 1.2) * 100)
NUM("n_lines_site", len(s_website)); NUM("n_lines_register_s", len(s_register))
```
<!--output-->
```text
NUM n_sales 26188
NUM n_orders_shop 5442
NUM n_orders_site 5897
NUM revenue_shop 564472.59
NUM revenue_site 600164.13
NUM margin_shop 178813.49500000002
NUM margin_site 189431.14500000002
NUM margin_rate_sales 37.94260994965023
NUM n_lines_site 13510
NUM n_lines_register_s 12678
```

**The table the owner asked for exists**: 26,188 sales lines for 2025, with the product, the category, the amount, the purchase cost, and the margin (37.9% of revenue before tax overall). The register has 5,442 orders for \$564,473 and the website 5,897 orders for \$600,164. But **a table is not reliable just because it was built without an error**: it now has to be checked.

![Preparation pipeline of the 2025 sales.](figures/ch02-pipeline.png)

```python hide
from matplotlib.patches import FancyBboxPatch
fig, ax = plt.subplots(figsize=(8.4, 3.4)); ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 40)
def box(x, y, w, h, txt, c=BLUE, fs=7.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.5", fc="white", ec=c, lw=1.6))
    ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=fs)
def arrow(x1, y1, x2, y2, c=MUTED):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="->", color=c, lw=1.4))
box(1, 27, 20, 9, "12 register\nfiles\n(changing formats)")
box(1, 14, 20, 9, "website export\n(amounts as text,\ncents from Sept.)", ORANGE)
box(1, 1, 20, 9, "product list\n(purchase cost)", MUTED)
box(30, 20, 17, 12, "read, type,\nharmonize\n(2.2.3 to 2.2.5)")
box(58, 20, 17, 12, "sales table in the\ncommon schema\n(2.2.6)")
box(84, 20, 15, 12, "aggregates,\nanalyses\n(2.3)", AQUA)
for y in (31.5, 18.5):
    arrow(21.8, y, 29.3, 26 + (y - 25) * 0.3)
arrow(21.8, 5.5, 29.3, 22)
arrow(47.8, 26, 57.3, 26); arrow(75.8, 26, 83.3, 26)
ax.text(52.5, 14, "checks: file totals, sum of the lines,\ncounts before/after, comparison with the database", ha="center", va="top", fontsize=8, color=RED)
arrow(52.5, 15, 52.5, 19.4, RED)
save(fig, "ch02-pipeline.png")
```
<!--output-->
```text
figure: ch02-pipeline.png
```

### 2.2.7 Checking: compare with the database, then open the truth

To check the sales table, you need an **independent point of comparison**. Here, we have one: the database of Volume I (`orders` and `order_lines`), which contains the same sales as the management system recorded them. We compare, **channel by channel**, the revenue of our table with that of the database.

```python
ord_b = pd.read_csv("data/orders.csv", parse_dates=["order_date"])
base = lines.merge(ord_b[["order_id", "order_date", "channel"]], on="order_id", validate="m:1")
base = base[base["order_date"].dt.year == 2025]
comp = pd.DataFrame({"sales_table": sales.groupby("channel")["amount"].sum(), "database": base.groupby("channel")["amount"].sum()}).dropna()
comp["gap"] = comp["sales_table"] - comp["database"]
comp["gap_pct"] = comp["gap"] / comp["database"] * 100
print(comp.round(2).to_string())
```
<!--output-->
```text
         sales_table   database       gap  gap_pct
channel                                           
Shop       564472.59  560973.91   3498.68     0.62
Website    600164.13  617715.45 -17551.32    -2.84
```

```python hide
NUM("gap_shop", comp.loc["Shop", "gap"]); NUM("gap_shop_pct", comp.loc["Shop", "gap_pct"])
NUM("gap_site", comp.loc["Website", "gap"]); NUM("gap_site_pct", comp.loc["Website", "gap_pct"]); NUM("gap_site_abs", -comp.loc["Website", "gap"]); NUM("gap_site_pct_abs", -comp.loc["Website", "gap_pct"])
NUM("base_shop", comp.loc["Shop", "database"]); NUM("base_site", comp.loc["Website", "database"])
```
<!--output-->
```text
NUM gap_shop 3498.679999999935
NUM gap_shop_pct 0.6236796288796986
NUM gap_site -17551.31999999995
NUM gap_site_pct -2.841327669560467
NUM gap_site_abs 17551.31999999995
NUM gap_site_pct_abs 2.841327669560467
NUM base_shop 560973.91
NUM base_site 617715.45
```

Two gaps, **two explanations** to produce. For the **Shop**, the table exceeds the database by \$3,498.68 (+0.62%): this is exactly the gap with the control total in 2.2.3, that is, the identical lines **and** the approximate rebuilding of the amounts. For the **Website**, the table is **below** the database by \$17,551.32 (2.8%): this is the sum of the canceled orders removed in 2.2.4 (\$17,551.32), which exist in the database but are not sales. A gap is acceptable only **if it is explained**.

Now let us open the **truth**. The file `truth_register.csv` gives, for each line of each file, the number of the original order line and whether it is a real double scan. This tells us **what our decisions were worth**, something impossible in real life.

```python
truth = pd.read_csv("data/truth_register.csv")
register["position"] = register.groupby("file").cumcount(); truth["position"] = truth.groupby("file").cumcount()
rt = register.merge(truth[["file", "position", "line_id", "is_duplicate"]], on=["file", "position"], validate="1:1")
rt["true_amount"] = rt["line_id"].map(lines.set_index("line_id")["amount"])
ident = rt[rt["same_as_previous"]]
print("identical lines:", len(ident), "| real double scans:", int(ident["is_duplicate"].sum()), "| legitimate repeats:", int((ident["is_duplicate"] == 0).sum()))
empty = rt[rt["empty_amount"] & (rt["is_duplicate"] == 0)]
print("empty amounts: rebuilt", round(empty["corrected_amount"].sum(), 2), "$ | true", round(empty["true_amount"].sum(), 2), "$")
```
<!--output-->
```text
identical lines: 154 | real double scans: 67 | legitimate repeats: 87
empty amounts: rebuilt 16445.46 $ | true 16203.78 $
```

```python hide
NUM("ident_total", len(ident)); NUM("ident_real", ident["is_duplicate"].sum()); NUM("ident_legit", (ident["is_duplicate"] == 0).sum())
NUM("empty_rebuilt", empty["corrected_amount"].sum()); NUM("empty_true", empty["true_amount"].sum())
NUM("dup_dollars", rt.loc[rt["is_duplicate"] == 1, "corrected_amount"].sum()); NUM("rebuild_err", empty["corrected_amount"].sum() - empty["true_amount"].sum())
NUM("n_real_duplicates", rt["is_duplicate"].sum())
assert abs(rt.loc[rt["is_duplicate"] == 1, "corrected_amount"].sum() + (empty["corrected_amount"].sum() - empty["true_amount"].sum()) - comp.loc["Shop", "gap"]) < 0.01
```
<!--output-->
```text
NUM ident_total 154
NUM ident_real 67
NUM ident_legit 87
NUM empty_rebuilt 16445.46
NUM empty_true 16203.779999999999
NUM dup_dollars 3257.0
NUM rebuild_err 241.6800000000003
NUM n_real_duplicates 67
```

The truth sheds light on our choice. Of the 154 identical lines, only **67** are real double scans; **87** are legitimate repeats. Deleting all the identical lines would therefore have removed 87 real sales. By deleting nothing, we kept 67 lines too many, worth \$3,257: this is the bulk of the Shop's \$3,499 gap. The rest, \$242, comes from rebuilding the empty amounts: we assumed a discount of zero before October, and the rebuilt amount (\$16,445.46) slightly exceeds the true one (\$16,203.78), because there were discounts. **Neither of our two assumptions was perfect, and the total error stays at 0.62%**: that is what you write in the method note, and it is enough for the owner's question (the margin by category), but it would not be acceptable for an accounting reconciliation to the cent (chapter 3).

### 2.2.8 Looking for what is missing: anti-joins

A join tells you not only what **is found**, but also what **is not**. The **anti-join** (the rows of a table that have **no** match in the other) is the tool for finding what is missing. You get it with `indicator=True` and then a filter on `left_only`; `isin`, negated, does the same job on a single column. Three questions, in this spirit.

**Do all the website's references exist in the database?** We join the references of the export to those of the database (which are written `WEB-` followed by the number on six digits).

```python
refs_base = "WEB-" + ord_b["order_id"].astype(str).str.zfill(6)
anti = site[["order_ref"]].drop_duplicates().merge(refs_base.rename("order_ref"), on="order_ref", how="left", indicator=True)
print("export references absent from the database:", int((anti["_merge"] == "left_only").sum()), "| examples:", anti.loc[anti["_merge"] == "left_only", "order_ref"].head(3).tolist())
reverse = ord_b[(ord_b["channel"] == "Website") & (ord_b["order_date"].dt.year == 2025)]
print("2025 Website orders of the database absent from the export:", int((~("WEB-" + reverse["order_id"].astype(str).str.zfill(6)).isin(site["order_ref"])).sum()))
```
<!--output-->
```text
export references absent from the database: 60 | examples: ['WEB-T0011', 'WEB-T0015', 'WEB-T0014']
2025 Website orders of the database absent from the export: 0
```

```python hide
NUM("n_refs_absent", (anti["_merge"] == "left_only").sum())
```
<!--output-->
```text
NUM n_refs_absent 60
```

The 60 references absent from the database are **test orders** (their number begins with `WEB-T`): the anti-join would have found them even without the email address. In the other direction, **no** order of the database is absent from the export: nothing was lost in the extraction.

**What share of the business is in neither of the two files?** The owner asked for "the register and the website". Yet the shop also sells through a third channel, social media: the database shows it.

```python
revenue_channels = base.groupby("channel")["amount"].sum()
covered = revenue_channels[["Shop", "Website"]].sum()
print("share of 2025 revenue covered by the register and the website:", round(covered / revenue_channels.sum() * 100, 1), "%")
print("revenue of the Social channel, absent from both sources:", round(revenue_channels["Social"], 0), "$")
```
<!--output-->
```text
share of 2025 revenue covered by the register and the website: 89.0 %
revenue of the Social channel, absent from both sources: 146074.0 $
```

```python hide
NUM("share_covered", covered / revenue_channels.sum() * 100); NUM("revenue_social", revenue_channels["Social"]); NUM("share_social", revenue_channels["Social"] / revenue_channels.sum() * 100)
```
<!--output-->
```text
NUM share_covered 88.97355371416722
NUM revenue_social 146074.36
NUM share_social 11.026446285832767
```

The two sources cover **89%** of 2025 revenue: the Social channel, \$146,074 (11%), has **no source** in the files we were given. This is something to **tell the owner** before she presents the table as "all the sales".

**Do the website's email addresses find the customers of the CRM?** Joining the website's orders to the customers of the CRM goes through the email address. Let us first try on the **raw** spelling, then on a **normalized** one (spaces removed, lowercase).

```python
crm = pd.read_csv("data/crm_customers.csv", dtype=str, keep_default_na=False)
valid = site[site["email_norm"] != "test@example.com"].drop_duplicates("order_ref")
raw_ok = valid["customer_email"].isin(set(crm["email"]))
norm_ok = valid["email_norm"].isin(set(crm["email"].str.strip().str.lower()))
print("emails found in the CRM: raw", round(raw_ok.mean() * 100, 1), "% | normalized", round(norm_ok.mean() * 100, 1), "%")
```
<!--output-->
```text
emails found in the CRM: raw 87.7 % | normalized 100.0 %
```

```python hide
NUM("share_raw_ok", raw_ok.mean() * 100); NUM("n_raw_ko", (~raw_ok).sum()); NUM("share_norm_ok", norm_ok.mean() * 100); NUM("n_valid", len(valid))
```
<!--output-->
```text
NUM share_raw_ok 87.6604146100691
NUM n_raw_ko 750
NUM share_norm_ok 100.0
NUM n_valid 6078
```

On the raw spelling, **750 orders** out of 6,078 do not find their customer (an 87.7% success rate): capital letters, extra spaces. After a normalization in two operations, everything is found (100%). This difference illustrates the principle of any join on text: **normalize before joining**, then measure the match rate.

> ✅ **Key takeaways.** The search for what is absent, with an **anti-join** or a comparison by group, is not an accessory: it is the way to answer "*what is missing?*", the question the owner did not think of asking (the Social channel), and "*what should not be there?*" (the test orders).

### 2.2.9 The same result with three tools

A sales table of this importance is cross-checked with **another tool**, not with the same code run again. We write the table to a file, then compute the same summary (lines and revenue by channel and by month) with **DuckDB** (SQL) and with **R**, and compare with pandas.

```python
sales["month"] = sales["date"].dt.strftime("%Y-%m")
sales.to_csv(os.path.join(TMP2, "sales.csv"), index=False)
os.environ["TMP2"] = TMP2
q = f"select channel, strftime(date, '%Y-%m') as month, count(*) as lines, round(sum(amount), 2) as revenue from '{TMP2}/sales.csv' group by 1, 2 order by 1, 2"
sql = duckdb.sql(q).df()
pdm = sales.groupby(["channel", "month"]).agg(lines=("amount", "size"), revenue=("amount", "sum")).round(2).reset_index()
print("DuckDB = pandas:", bool((sql["lines"].values == pdm["lines"].values).all() and np.allclose(sql["revenue"].values, pdm["revenue"].values)))
```
<!--output-->
```text
DuckDB = pandas: True
```

And the same calculation in **R**, with `dplyr` (joins and groupings are written much as in pandas: Volume I, section 4.2); R writes its result to a file, which Python reads back to compare.

```r
library(dplyr, warn.conflicts = FALSE)
v <- read.csv(file.path(Sys.getenv("TMP2"), "sales.csv"))
r <- v |> group_by(channel, month) |> summarise(lines = n(), revenue = round(sum(amount), 2), .groups = "drop")
write.csv(r, file.path(Sys.getenv("TMP2"), "sales_r.csv"), row.names = FALSE)
print(as.data.frame(r |> group_by(channel) |> summarise(lines = sum(lines), revenue = round(sum(revenue), 0))))
```
<!--output-->
```text
  channel lines revenue
1    Shop 12678  564473
2 Website 13510  600164
```

```python
r = pd.read_csv(os.path.join(TMP2, "sales_r.csv"))
print("R = pandas:", bool((r["lines"].values == pdm["lines"].values).all() and np.allclose(r["revenue"].values, pdm["revenue"].values)))
```
<!--output-->
```text
R = pandas: True
```

```python hide
assert (sql["lines"].values == pdm["lines"].values).all() and (r["lines"].values == pdm["lines"].values).all()
```

Three tools, one and the same result. If DuckDB or R had given a gap, the first hypothesis would not have been "the tool is wrong" but "*I did not ask both for the same thing*": a different date filter, a join that duplicates, a rounding. It is this search for the **difference in the question** that makes a cross-check valuable.

> ✅ **Key takeaways.**
> - **Joining** adds columns, **stacking** adds rows; the **type** of join is a choice of analysis, and `indicator=True` is its diagnostic.
> - At each join, **four checks**: rows before and after, sum before and after, rows without a match, uniqueness of the key. `validate=` turns the assumption about cardinality into a **check**.
> - An **n–n** join multiplies the rows **without an error**: a name is never a key; add a criterion and **count** the ambiguities that remain.
> - A source that **drifts** (encoding, separator, decimal mark, unit) is read by **detecting** its format, not by guessing it; the **total row** of a file is a free control total.
> - **Delete nothing without proof**: keep, flag, and document the remaining uncertainty (here less than 1%).
> - A gap is acceptable only when it is **explained**; an **anti-join** looks for what is missing or extra (test orders, lost orders).
> - Two tools are better than one: DuckDB and R found the pandas numbers again.

> 📒 **Practice.** Workbook, chapter 2: applications 2.3 to 2.6, exercises 2.5 to 2.8.
