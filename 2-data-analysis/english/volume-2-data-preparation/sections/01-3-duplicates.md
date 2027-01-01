```python hide
import os, sys, glob
import numpy as np, pandas as pd
sys.path.insert(0, "build")
import tools_ch01 as C
D = os.environ["DATA"]
```

## 1.3 Duplicates

A duplicate is one and the same fact recorded twice: an order exported in double, an item scanned twice, a customer entered under two spellings. It inflates the totals (revenue, number of customers), and it goes unnoticed, since a duplicated row looks like any ordinary row. This section teaches you to **define** duplicates, to **spot** them even when they are not identical, and to decide **which one to keep**.

### 1.3.1 Exact or fuzzy, natural key or surrogate key

An **exact** duplicate is a row identical, character for character, to another one. A **fuzzy** duplicate refers to the same reality written differently: "Mirela Dorvane" and "MIRELA DORVANE", "Mirela" and "M.". To know whether two rows are alike *enough*, you must first decide **what identifies** a record: its **key**.

- A **surrogate key** is a number assigned by the system (`crm_id`, `order_ref`). It is unique **by construction**... and therefore useless for detecting a customer entered twice: two entries of the same customer receive two different numbers.
- A **natural key** is a property of the real world that identifies the thing: a customer's email, the pair (ticket, product) of a register line. It is unique only **if the world is willing**.

pandas offers `duplicated()` (which marks the repeated rows) and `drop_duplicates()` (which removes them). The two arguments to know are `subset` (the columns that form the key) and `keep` (keep the first occurrence, the last one, or none). Let us apply them to the CRM's customer file: 7,140 rows for 6,000 customers.

```python
crm = pd.read_csv(os.path.join(D, "crm_customers.csv"), dtype=str)
without_id = crm.drop(columns="crm_id")
print("rows:", len(crm), "| exact duplicates (leaving out the surrogate key):", int(without_id.duplicated().sum()))
print(crm[without_id.duplicated(keep=False)][["first_name", "last_name", "email"]].drop_duplicates().to_string(index=False))
```
<!--output-->
```text
rows: 7140 | exact duplicates (leaving out the surrogate key): 139
first_name last_name            email
      Test      TEST test@example.com
```

There are 139 exact duplicates, and they are all **test rows** ("Test TEST", address `test@example.com`): 140 identical rows (the first one and its 139 copies) that must be set aside, but that are not customers. The CRM's real duplicates are **fuzzy**: looking for them with `duplicated()` over all the columns finds nothing. Let us take a natural key, the email, normalized (no spaces, no capitals).

```python
crm["email_key"] = crm["email"].str.strip().str.lower()
real = crm[crm["email_key"].notna() & (crm["email_key"] != "test@example.com")].copy()
email_duplicates = real.duplicated("email_key", keep="first")
print("rows with a usable email:", len(real), "| marked as duplicates by the normalized email:", int(email_duplicates.sum()))
```
<!--output-->
```text
rows with a usable email: 6769 | marked as duplicates by the normalized email: 677
```

The normalized email marks 677 rows as duplicates. How many **really** are? This is where the truth, which we do not have in real life, lets us judge the key.

```python
true_crm = pd.read_csv(os.path.join(D, "truth_crm.csv"))
real["crm_id"] = real["crm_id"].astype(int)
real = real.merge(true_crm[["crm_id", "customer_id"]], on="crm_id")
first = real.groupby("email_key")["customer_id"].transform("first")
wrongly = email_duplicates.values & (real["customer_id"] != first).values
print("wrongly marked (two different customers, same email):", int(wrongly.sum()))
actual = true_crm.loc[true_crm["customer_id"] > 0, "customer_id"]
print("real duplicates in the file (without the test rows):", int(actual.duplicated().sum()), "| found by the email:", int(email_duplicates.sum() - wrongly.sum()))
```
<!--output-->
```text
wrongly marked (two different customers, same email): 3
real duplicates in the file (without the test rows): 1000 | found by the email: 674
```

The record of this key: **674 real duplicates found out of 1,000** (a recall of 67%), **3 false alarms** (a precision of 99.6%). Two lessons. First, a natural key is never perfect: here, some different people were given the same address (they have the same name), and a third of the duplicates escape the email because theirs is missing or badly written. Second, no single key is enough: you **combine several** (email, then name and birth date, then phone), or you move on to **fuzzy matching**, the subject of section 2.5 in the next chapter.

> ⚠️ **Pitfall.** Removing duplicates over **all** the columns removes only the perfect copies. Removing them on a key that is **too loose** (the last name alone) merges different people. In both cases you go wrong without seeing it: always measure the number of rows removed, and look at a sample of them.

### 1.3.2 Export duplicates from the web platform

The shop's website exports its orders to `site_orders.csv`. An export that is launched again after an incident sometimes writes the same orders a second time: here is what that gives, and what it costs. We look only at January to August, before September's change of unit (section 1.4.2), so that the amounts can be compared.

```python
site = pd.read_csv(os.path.join(D, "site_orders.csv"), dtype=str)
print("rows:", len(site), "| distinct orders:", site["order_ref"].nunique(), "| strictly identical rows:", int(site.duplicated().sum()))
before = site[site["created_at"] < "2025-09-01"].copy()
before["total_n"] = before["total"].str.replace("$", "", regex=False).str.replace(" ", "", regex=False).str.replace(",", ".", regex=False).astype(float)
```
<!--output-->
```text
rows: 6259 | distinct orders: 6138 | strictly identical rows: 121
```

There are 121 rows too many: all the repeated rows are **exact copies**, easy to remove. But **two other types of rows must not count** in revenue: the test orders (address `test@example.com`) and the canceled orders (status `cancelled`; the other orders are marked paid, written `paid`, `Paid`, or `PAID`, so the case has to be normalized). Let us chain the three filters, counting at each step.

```python
a = before.drop_duplicates("order_ref")
b = a[~a["customer_email"].str.strip().str.lower().eq("test@example.com")]
c = b[b["status"].str.lower() != "cancelled"]
for name, t in [("raw rows", before), ("without export duplicates", a), ("without test orders", b), ("without canceled orders", c)]:
    print(f"{name:26s} {len(t):5,d} orders ${t['total_n'].sum():12,.2f}")
```
<!--output-->
```text
raw rows                   3,493 orders $  358,029.54
without export duplicates  3,431 orders $  350,778.16
without test orders        3,397 orders $  350,744.16
without canceled orders    3,295 orders $  340,260.31
```

From January to August, the raw total is \$358,029.54 for 3,493 rows. The duplicates inflate the count by 62 (1.8%) and the amount by \$7,251.38 (2.1%), the test orders add \$34, and the canceled orders another \$10,484 (3.1%). In all, **raw revenue overestimates the true figure by 5.2%**. The ultimate check is the truth: the valid orders are exactly 3,295, for \$340,260.31, just as the chain of three filters says.

```python
ts = pd.read_csv(os.path.join(D, "truth_site.csv"))
dates = site.drop_duplicates("order_ref").set_index("order_ref")["created_at"]
ts = ts[ts["defect"].isna() & (ts["order_ref"].map(dates) < "2025-09-01")]
print("truth:", f"{len(ts):,}", "valid orders,", f"${ts['true_total'].sum():,.2f}")
```
<!--output-->
```text
truth: 3,295 valid orders, $340,260.31
```

Remember the **method**: three filters, applied in an explicit order, each one with its count. This is what lets you answer the question "where does the difference between my number and the website's come from?".

### 1.3.3 Scan duplicates at the register: when the copy may be legitimate

The shop's cash register raises a subtler problem. When a cashier scans the same item twice by mistake, you get two identical lines on the same ticket. But **a customer may also buy the same item twice**: two identical, legitimate lines. Nothing in the file tells the two cases apart. Let us read the twelve files (the function `read_register`, which absorbs their different formats, is written in 1.4.6) and look for the identical lines.

```python
reg = pd.concat([C.read_register(f)[0] for f in sorted(glob.glob(os.path.join(D, "register", "*.csv")))], ignore_index=True)
reg["item"] = reg["item"].str.lower()
identical = reg.duplicated(["ticket", "item", "quantity", "unit_price", "amount"], keep="first")
print("lines in the files:", len(reg), "| lines identical to an earlier one:", int(identical.sum()))
```
<!--output-->
```text
lines in the files: 12678 | lines identical to an earlier one: 163
```

163 lines are identical to an earlier line of the same ticket. Should they all be removed? To decide, you need a **reference**: the shop's database does know what each ticket contains. We match each register line with a line of the database, using a key (ticket, item, quantity, price) completed with a **rank**: the first line "Throw, 1, \$22.56" of a ticket corresponds to the first one in the database, the second to the second, and so on. A register line **without a match** is a line too many.

```python
products = pd.read_csv(os.path.join(D, "products.csv"))[["product_id", "product_name"]]
base = pd.read_csv(os.path.join(D, "order_lines.csv")).merge(pd.read_csv(os.path.join(D, "orders.csv"))[["order_id", "channel", "order_date"]], on="order_id").merge(products, on="product_id")
base = base[(base["channel"] == "Shop") & (base["order_date"] >= "2025-01-01")].copy()
base["item"] = base["product_name"].str.lower()
key = ["order_id", "item", "quantity", "unit_price"]
for t in (reg, base):
    t["rank"] = t.groupby(key).cumcount()
matched = reg.merge(base[key + ["rank", "amount"]].rename(columns={"amount": "base_amount"}), on=key + ["rank"], how="left", indicator=True)
extra = matched["_merge"] == "left_only"
print("lines in the database:", len(base), "| register lines without a match:", int(extra.sum()))
```
<!--output-->
```text
lines in the database: 12611 | register lines without a match: 67
```

The database has 12,611 lines for the same tickets: there are **67 lines too many**, not 163. The **96 other "identical" lines** are real sales of two units of the same item. Let us measure the mistake that removing duplicates without a reference would make.

```python
usd = lambda x: f"${x:,.2f}"
print("with the reference:   ", int(extra.sum()), "lines removed, amount", usd(matched.loc[extra, "amount"].sum()))
print("without the reference:", int(identical.sum()), "lines removed, amount", usd(reg.loc[identical, "amount"].sum()))
```
<!--output-->
```text
with the reference:    67 lines removed, amount $3,126.29
without the reference: 163 lines removed, amount $7,576.01
```

With the reference, you remove exactly 67 lines (\$3,126.29). Without it, you remove 163 (\$7,576.01): **\$4,449.72 of real sales** would have disappeared. Reconciliation (chapter 3) generalizes this idea: a duplicate is proven against an **independent source**.

> 🧪 **Remark.** The last line of each monthly register file contains a **total**. The sum of these twelve totals (\$560,973.91) is **exactly** the database's revenue for these tickets: the register was right, and it is the export that lost some amounts and added duplicates (section 1.4.6). A displayed total is an excellent checkpoint, well worth keeping.

### 1.3.4 Which record to keep?

Once the duplicates are identified, you must keep **one**. Four criteria are common.

| Criterion | Principle | Suitable when |
|------------------------|------------------------------|------------------------------|
| **The most recent** | keep the last entry | the data change (address, phone) |
| **The most complete** | keep the row with the fewest holes | the copies differ in what they contain |
| **The most reliable source** | keep the record of the system of reference | one source is authoritative (the register software rather than the spreadsheet) |
| **The merge** | keep, column by column, the first value filled in | each copy has useful pieces |

Let us look at a pair from the CRM, found by the normalized email: records 3921 and 3922.

```python
pair = real[real["crm_id"].isin([3921, 3922])].sort_values("crm_id")[["crm_id", "first_name", "last_name", "city", "postal_code", "birth_date"]]
print(pair.to_string(index=False))
```
<!--output-->
```text
 crm_id first_name last_name   city postal_code birth_date
   3921     Ardare  Brentier  Cty A         NaN 05/02/1960
   3922     ARDARE  BRENTIER City A       01601 1960-05-02
```

The two rows describe the same person. The first has a typo in the city ("Cty A") and no postal code; the second has everything, but the name in capitals. The birth dates are not written in the same way: the second, `1960-05-02`, is May 2, 1960 without any doubt, and it reveals that the first, `05/02/1960`, was typed American style, month first, in a file that is supposed to put the day first (section 1.4.3 comes back to this trap). Keeping **the most complete row** and filling its holes with the other one gives the best record. In pandas, `groupby(...).first()` does exactly that: it takes, column by column, the first **non-empty** value.

```python
real["missing"] = real.isna().sum(axis=1)
merged = real.sort_values(["email_key", "missing"]).groupby("email_key", as_index=False).first()
print("rows before:", len(real), "| after merging by email:", len(merged))
print("postal codes missing before:", int(real["postal_code"].isna().sum()), "| after:", int(merged["postal_code"].isna().sum()))
```
<!--output-->
```text
rows before: 6769 | after merging by email: 6092
postal codes missing before: 408 | after: 328
```

We go from 6,769 rows to 6,092 records, and the number of missing postal codes from 408 to 328: **80 fewer holes**, because the code missing from one copy was almost always present in another. Two cautions. Three of these merges join two different customers (the three false alarms above): before merging for good, you would also require a similar name or birth date. And the 231 rows without an email are not merged (they escape this key): they will be matched in another way in the next chapter (section 2.5).

> ✅ **Key takeaways.** Dealing with duplicates takes **four acts**: (1) define the key; (2) spot the duplicates, **measuring** what is found and what is wrongly flagged; (3) choose the record to keep; (4) **log** what you removed (keep a table of the rows set aside, with the reason). A total that changes after duplicates are removed must be explainable line by line.

> 📒 **Practice.** Workbook, chapter 1: application 1.4, exercises 1.6 and 1.7.
