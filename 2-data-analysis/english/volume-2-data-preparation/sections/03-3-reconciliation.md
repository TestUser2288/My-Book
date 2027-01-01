## 3.3 Reconciling sources

The checks of the previous section judge **one** source against its own rules. **Reconciliation** compares **two** sources that claim to describe the same reality (the December sales, the list of products) and seeks to **explain every gap**. It is what accountants do when they compare the bank statement with the ledger: you do not stop at "the two totals are close", you stop at "the gap of \$12,051.53 is exactly these 121 orders exported twice".

### 3.3.1 Two sources, one measure

To reconcile, you must first agree on three things.

- **The measure**: which number are we talking about? (revenue from **all orders** or **without cancellations**? **with tax** or before tax? on which date: that of the order or that of the payment?)
- **The scope**: which rows are concerned? (the Website channel only? the year 2025? the test orders?)
- **The reference source**: if the two say different things, which one do we believe first? We choose the one **closest to the event** (the register records the sale at the moment it takes place) or the one that is **checked the most** (the database feeds the accounts). This choice is a convention, and it must be written down.

We will reconcile three pairs of the shop's sources, in increasing order of difficulty.

| Pair | Measure | Matching key | Difficulty |
|---|---|---|---|
| **Website against database** | revenue of the Website channel in 2025 | order number | the export is messy (unit, duplicates, tests) |
| **Register against database** | revenue of the Shop channel in 2025 | ticket + item + quantity + price | twelve files, three formats, empty amounts |
| **Catalog against products** | list of products and their cost | **none**: a foreign code, a rewritten description | the key has to be built |

### 3.3.2 The method in three steps

A serious reconciliation always follows the same order, from the coarsest to the finest.

1. **Count.** Do the two sources have the same number of rows (of orders, customers, products)? A gap in the counts already tells you whether rows are being lost, duplicated, or invented.
2. **Sum.** Do the two sources have the same total? We compare the totals of the agreed measure, and we note the gap (absolute and relative).
3. **Explain.** We break the gap down into **causes** with numbers, until the sum of the causes equals the gap. Only this step turns "it is more or less right" into "it is right, and here is why".

> 💡 **Intuition.** It is a treasure hunt: the first step says *whether there is* a problem, the second *how big* it is, the third *where it is hiding*. You are done only when the remaining gap is zero (or below a tolerance decided in advance, see 3.4).

The waterfall chart is the tool that makes the third step readable: one bar for the starting total, one bar per cause (upward or downward), and one bar for the final total, which must land exactly on the reference.

### 3.3.3 The website against the database: off by a factor of forty

Let us start with the first two steps on the website's export, for the Website channel in 2025. We count the rows, then we add up the amounts **without precautions** (the text becomes a number, and that is all):

```python
t_export = site["total"].map(T.site_amount_to_number)
db_site = orders[(orders["channel"] == "Website") & (orders["order_date"] >= "2025-01-01")]
db_revenue = db_site["order_id"].map(lines.groupby("order_id")["amount"].sum()).sum()
print("count:", len(site), "export rows against", len(db_site), "orders in the database")
print("sum  :", f"${t_export.sum():,.2f} against ${db_revenue:,.2f}")
```
<!--output-->
```text
count: 6259 export rows against 6078 orders in the database
sum  : $25,012,599.35 against $617,715.45
```

```python hide
num("n_db_site", len(db_site)); num("raw_site", round(float(t_export.sum()), 2)); num("db_revenue_site", round(float(db_revenue), 2)); num("ratio_site", round(float(t_export.sum() / db_revenue), 1))
num("gap_count_site", len(site) - len(db_site))
```
<!--output-->
```text
NUM n_db_site 6078
NUM raw_site 25012599.35
NUM db_revenue_site 617715.45
NUM ratio_site 40.5
NUM gap_count_site 181
```

The export has 181 more rows than the database (6,259 against 6,078), and its total is **40.5 times** that of the database. This gap is no rounding error: several causes are hiding in it, which section 3.2 taught us to recognize. Let us take them in order, starting with the heaviest.

**First cause: the unit.** From September 15 on, the date changes format (it ends with `Z`) and, at the same time, the amounts are expressed in **cents**. We can see it by comparing the average amounts before and after:

```python
after = site["created_at"].str.endswith("Z")                       # date format of the new platform
print(t_export.groupby(after).mean().round(1).to_string())
```
<!--output-->
```text
created_at
False     102.5
True     9781.2
```

```python hide
t_usd = t_export.where(~after, t_export / 100)
num("mean_before", round(float(t_export[~after].mean()), 1)); num("mean_after", round(float(t_export[after].mean()), 1)); num("n_after", int(after.sum()))
```
<!--output-->
```text
NUM mean_before 102.5
NUM mean_after 9781.2
NUM n_after 2518
```

The average amount is \$102.5 before (the `False` row) and 9,781.2 after (the `True` row): about a hundred times more, for orders that have not changed. We divide by one hundred the amounts of the 2,518 rows in the new format (the result is called `t_usd` below). Note that we **infer** the change of unit from what we observe; we have not read it anywhere: it will have to be **confirmed** by the website team.

**Second and third causes: the tests and the copies.** The test orders are recognized by their address, the copies by their repeated number (the platform exported some orders again). We set them aside and build the waterfall:

```python
test = site["customer_email"].eq("test@example.com")
copy = site["order_ref"].duplicated(keep="first") & ~test
steps = [("Raw sum of the export", t_export.sum()), ("amounts in cents (÷ 100)", t_usd.sum() - t_export.sum()),
         ("test orders", -t_usd[test].sum()), ("export duplicates", -t_usd[copy].sum())]
tab = pd.DataFrame(steps, columns=["step", "amount"]); tab["running_total"] = tab["amount"].cumsum()
print(tab.round(2).to_string(index=False))
print("database:", round(db_revenue, 2), "| remaining gap:", abs(round(tab["running_total"].iloc[-1] - db_revenue, 2)))
```
<!--output-->
```text
                    step       amount  running_total
   Raw sum of the export  25012599.35    25012599.35
amounts in cents (÷ 100) -24382796.13      629803.22
             test orders       -36.24      629766.98
       export duplicates    -12051.53      617715.45
database: 617715.45 | remaining gap: 0.0
```

```python hide
clean = site[~test & ~copy].assign(usd=t_usd[~test & ~copy])
num("unit_site", round(abs(float(t_usd.sum() - t_export.sum())), 2)); num("tests_site", round(float(t_usd[test].sum()), 2)); num("copies_site", round(float(t_usd[copy].sum()), 2))
num("n_test_site", int(test.sum())); num("n_copy_site", int(copy.sum())); num("n_clean_site", len(clean)); num("remaining_site", round(float(tab["running_total"].iloc[-1] - db_revenue), 2) + 0.0)
num("n_test_after", int((test & after).sum()))
fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.4), gridspec_kw={"width_ratios": [1.1, 1.0]})
T.waterfall(axes[0], [("Raw\nexport", t_export.sum() / 1e6, "total"), ("cents", (t_usd.sum() - t_export.sum()) / 1e6, "delta"), ("tests +\nduplicates", -(t_usd[test].sum() + t_usd[copy].sum()) / 1e6, "delta"), ("Database", db_revenue / 1e6, "total")], fmt=lambda v: f"{v:,.3f}")
axes[0].set_ylabel("Millions of dollars"); axes[0].set_title("Overview", loc="left", fontsize=9)
T.waterfall(axes[1], [("After\ncents", t_usd.sum(), "total"), ("tests", -t_usd[test].sum(), "delta"), ("duplicates", -t_usd[copy].sum(), "delta"), ("Database", db_revenue, "total")])
axes[1].set_ylim(605000, 635000); axes[1].set_title("Zoom (truncated axis)", loc="left", fontsize=9); axes[1].set_ylabel("Dollars")
axes[1].yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
fig.tight_layout(); fig.savefig("figures/ch03-website-waterfall.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```
<!--output-->
```text
NUM unit_site 24382796.13
NUM tests_site 36.24
NUM copies_site 12051.53
NUM n_test_site 60
NUM n_copy_site 121
NUM n_clean_site 6078
NUM remaining_site 0.0
NUM n_test_after 24
```

![Reconciliation waterfall of the Website channel: from the raw sum of the export (25 million dollars) to the revenue in the database (618,000 dollars). On the left, the overview; on the right, a zoom on the two small causes (truncated axis: the first and last bars are cut off).](figures/ch03-website-waterfall.png)

The waterfall is exact: **the remaining gap is \$0.0**. The change of unit alone explains \$24,382,796, the 121 export duplicates \$12,051.53, and the 60 test orders \$36.24. What is left, 6,078 orders for \$617,715.45, **equals** the database, cent for cent. Note two details. The test orders weigh almost nothing in dollars (each is entered as `1,00`, which our division by one hundred turns into one cent for the 24 dated after the change), but they are not harmless in a **count** (60 orders that do not exist). And if we had corrected only the unit, we would have kept \$12,000 of duplicates.

> ⚠️ **Pitfall: correcting in the wrong order.** If you remove the duplicates **before** converting the unit, you remove amounts whose size depends on the date: the gap computed for each step changes, even if the final total is still right. Decide on an order and stick to it: here, first the **formats** (unit), then the **stray rows** (tests, duplicates).

There remain three points that are not gaps but matters of **definition**.

**Cancellations.** The export contains canceled orders. The database contains them too (it carries no status): they are therefore **in both totals**, and create no gap. But they matter for the revenue actually **collected**:

```python
canceled = clean["status"].str.lower().eq("cancelled")
print("canceled orders:", int(canceled.sum()), "| amount:", f"${clean.loc[canceled, 'usd'].sum():,.2f}")
```
<!--output-->
```text
canceled orders: 181 | amount: $17,551.32
```

```python hide
num("n_canceled", int(canceled.sum())); num("canceled_amount", round(float(clean.loc[canceled, "usd"].sum()), 2)); num("pct_canceled", round(100 * float(clean.loc[canceled, "usd"].sum() / db_revenue), 1))
num("revenue_without_canceled", round(float(db_revenue - clean.loc[canceled, "usd"].sum()), 2))
```
<!--output-->
```text
NUM n_canceled 181
NUM canceled_amount 17551.32
NUM pct_canceled 2.8
NUM revenue_without_canceled 600164.13
```

181 orders are canceled, for \$17,551.32 (2.8% of revenue). This amount explains **no gap between the sources**, but it does explain the gap between two **definitions** of revenue: \$617,715.45 for all orders, \$600,164.13 without cancellations. When management says "the website gives me one number and accounting another", the first thing to ask is: *with or without cancellations?* (Beware of a coincidence: the export also had 181 rows too many, but those are 60 tests and 121 duplicates, not the canceled orders. Two equal counts do not prove that we are talking about the same rows.)

**Rounding.** Is an order's header total the sum of its lines? Each line is rounded to the cent, and the total adds up these rounded amounts; if we recompute the lines without rounding, small gaps appear.

```python
line_sum = site_l.assign(m=site_l["qty"] * site_l["unit_price"] * (1 - site_l["discount_pct"] / 100)).groupby("order_ref")["m"].sum()
diff = clean["usd"].values - clean["order_ref"].map(line_sum).values
print("sum of the gaps:", f"${diff.sum():.3f}", "| largest gap:", f"${np.abs(diff).max():.3f}", "| orders off by more than half a cent:", int((np.abs(diff) > 0.005).sum()))
```
<!--output-->
```text
sum of the gaps: $0.078 | largest gap: $0.016 | orders off by more than half a cent: 172
```

```python hide
num("rounding_sum", round(float(diff.sum()), 3)); num("rounding_max", round(float(np.abs(diff).max()), 3)); num("rounding_n", int((np.abs(diff) > 0.005).sum()))
```
<!--output-->
```text
NUM rounding_sum 0.078
NUM rounding_max 0.016
NUM rounding_n 172
```

The rounding gaps are quite real (172 orders), but their sum is \$0.078 over more than six thousand orders: they cancel each other out. We do not **explain** them one by one; we set a **tolerance** (for example, one cent per line) and check that they stay below it (3.4.2).

**The time zone.** The new format ends with `Z`, which means "UTC time". If the times really had been converted to UTC, some orders would change date: in New York, an order placed at 11:30 p.m. would be dated the next day; in Paris, one placed at 12:30 a.m. would be dated the day before. The website's **daily** totals would no longer match those of the database. Let us check, order by order, what the database says:

```python
cl = clean.assign(order_id=clean["order_ref"].str.extract(r"WEB-(\d{6})")[0].astype(int)).merge(orders[["order_id", "order_date", "order_time"]], on="order_id")
same_day = (pd.to_datetime(cl["created_at"].str.replace("Z", ""), format="ISO8601").dt.strftime("%Y-%m-%d") == cl["order_date"])
same_time = (cl["created_at"].str[11:16] == cl["order_time"])
print("same day as the database:", round(100 * same_day.mean(), 1), "% | same time as the database:", round(100 * same_time.mean(), 1), "%")
```
<!--output-->
```text
same day as the database: 100.0 % | same time as the database: 100.0 %
```

```python hide
num("pct_same_day", round(100 * float(same_day.mean()), 1)); num("pct_same_time", round(100 * float(same_time.mean()), 1)); num("max_time_db", orders["order_time"].max()); num("min_time_site", cl["order_time"].min())
```
<!--output-->
```text
NUM pct_same_day 100.0
NUM pct_same_time 100.0
NUM max_time_db 21:59
NUM min_time_site 08:00
```

The dates and times are **identical** to those in the database, including after September 15. Either the `Z` is a misleading label (the time written is the local time), or the database is in UTC too; in both cases, **the two sources agree on the day of every order**, and the time zone creates no gap in our daily totals. It could still distort an analysis **by hour**, and even by day if both sources were in UTC: the website's orders run from 8:00 a.m. to 9:59 p.m., so a shift of two hours would take none of them past midnight, but the four or five hours of New York would. What matters is to have **checked** it instead of assuming it, and to put the question to the website team.

> 📒 **Practice.** Workbook, chapter 3: application 3.5, exercise 3.11.

### 3.3.4 The register against the database: twelve files, three formats

The shop's cash register sends one file per month. During the year, the software changed format twice. We can see it by grouping the files by their characteristics:

```python
print(files.groupby(["encoding", "separator", "decimal", "columns"]).agg(files=("file", "count"), first=("file", "min"), last=("file", "max")).to_string())
```
<!--output-->
```text
                                     files                 first                  last
encoding  separator decimal columns                                                   
cp1252    ;         ,       8            6  register_2025-01.csv  register_2025-06.csv
utf-8-sig ,         .       9            3  register_2025-10.csv  register_2025-12.csv
          ;         ,       8            3  register_2025-07.csv  register_2025-09.csv
```

Three formats: from January to June, a `cp1252` file with `;` and a decimal comma; from July to September, the same but in UTF-8 (and the header of the quantity column becomes "Quantity", while the date switches to a two-digit year); from October to December, a comma as the separator, a decimal point, fields in quotation marks, and a **ninth column** (the discount). The function `read_register` in `build/tools_ch03.py` absorbs these differences; writing one is a cleaning task, covered in sections 1.4.6 and 2.2.3, and what interests us here is what it returns: a single table of 12,678 lines.

First and second steps:

```python
db_shop = lines.merge(orders[["order_id", "order_date", "channel"]], on="order_id")
db_shop = db_shop[(db_shop["channel"] == "Shop") & (db_shop["order_date"] >= "2025-01-01")]
print("count:", len(register), "lines in the register against", len(db_shop), "in the database")
print("sum  : read", round(register["amount"].sum(), 2), "| printed total", round(files["printed_total"].sum(), 2), "| database", round(db_shop["amount"].sum(), 2))
```
<!--output-->
```text
count: 12678 lines in the register against 12611 in the database
sum  : read 547896.42 | printed total 560973.91 | database 560973.91
```

```python hide
num("n_db_shop", len(db_shop)); num("read_register", round(float(register["amount"].sum()), 2)); num("printed_register", round(float(files["printed_total"].sum()), 2)); num("db_register", round(float(db_shop["amount"].sum()), 2))
num("gap_count_register", len(register) - len(db_shop)); num("gap_sum_register", round(abs(float(register["amount"].sum() - db_shop["amount"].sum())), 2))
```
<!--output-->
```text
NUM n_db_shop 12611
NUM read_register 547896.42
NUM printed_register 560973.91
NUM db_register 560973.91
NUM gap_count_register 67
NUM gap_sum_register 13077.49
```

Two lessons. The register has 67 **more** lines than the database, and the sum of the amounts read is lower by \$13,077.49: two defects that pull in opposite directions (extra lines, missing amounts). And the **total printed** by the register (\$560,973.91) is **equal** to that of the database (\$560,973.91): this total is right, and it is the lines we have read that are at fault.

For the third step, we have to go down to the level of the **line**. The register has no line identifier; we build a key from the ticket number, the item (in lowercase), the quantity, the price, and a **rank** that separates identical lines on the same ticket (the rank is 0 for the first, 1 for the second, and so on). The matching is done with an **outer merge**, which keeps the lines from both sides and indicates where they come from:

```python
r = T.match_register_database(register, orders, lines, products)
print(r["_merge"].value_counts().to_string())
```
<!--output-->
```text
_merge
both          12611
left_only        67
right_only        0
```

```python hide
truth_reg = pd.read_csv(os.path.join(D, "truth_register.csv"))
only = r[r["_merge"] == "left_only"]
by_file = only.groupby("file").size().reindex(sorted(truth_reg["file"].unique()), fill_value=0)
truth_by_file = truth_reg.groupby("file")["is_duplicate"].sum()
num("n_both", int((r["_merge"] == "both").sum())); num("n_left", int((r["_merge"] == "left_only").sum())); num("n_right", int((r["_merge"] == "right_only").sum()))
num("copies_found", "yes" if (by_file.values == truth_by_file.reindex(by_file.index).values).all() else "no")
```
<!--output-->
```text
NUM n_both 12611
NUM n_left 67
NUM n_right 0
NUM copies_found yes
```

12,611 lines are found on both sides, **67** exist only in the register, and **0** only in the database. No line of the database is absent from the register (nothing is lost), but 67 register lines have no counterpart: they are **copies**, that is, lines scanned twice. The rank shows it: the copy takes rank 1 (or 2, if the customer really had bought the item on two lines), and the database has no line of that rank for this ticket.

> 💡 **Intuition.** Without the rank, the merge would have matched both copies to the **same** line of the database, and we would have seen nothing: the duplicates would simply have doubled the rows after the join (the trap of Volume I, section 3.2.6). The key must be **fine enough for each line to have only one possible match**.

We can now explain the gap in the sum. We remove the copies, fill in the empty amounts (a register line without an amount, but which exists in the database), then take the discounts into account:

```python
copies = r[r["_merge"] == "left_only"]
empty = r[(r["_merge"] == "both") & r["amount"].isna()]
qp = empty["qty"] * empty["unit_price"]
steps = [("Sum of the amounts read", register["amount"].sum()), ("scan copies", -copies["amount"].sum()),
         ("empty amounts filled in (qty × price)", qp.sum()), ("discounts on the empty lines", -(qp - empty["amount_db"]).sum())]
tab_r = pd.DataFrame(steps, columns=["step", "amount"]); tab_r["running_total"] = tab_r["amount"].cumsum()
print(tab_r.round(2).to_string(index=False))
```
<!--output-->
```text
                                 step    amount  running_total
              Sum of the amounts read 547896.42      547896.42
                          scan copies  -3126.29      544770.13
empty amounts filled in (qty × price)  16518.59      561288.72
         discounts on the empty lines   -314.81      560973.91
```

```python hide
num("copies_register", round(float(copies["amount"].sum()), 2)); num("n_empty", int(len(empty))); num("filled_qp", round(float(qp.sum()), 2)); num("discounts_empty", round(float((qp - empty["amount_db"]).sum()), 2))
num("remaining_register", round(float(tab_r["running_total"].iloc[-1] - db_shop["amount"].sum()), 2) + 0.0); num("n_empty_total", int(register["amount"].isna().sum()))
fig, ax = plt.subplots(figsize=(6.6, 3.3))
T.waterfall(ax, [("Sum of the\namounts read", tab_r["amount"].iloc[0], "total"), ("scan\ncopies", tab_r["amount"].iloc[1], "delta"), ("empty amounts\n(qty × price)", tab_r["amount"].iloc[2], "delta"), ("discounts on\nempty lines", tab_r["amount"].iloc[3], "delta"), ("Printed total\n= database", float(db_shop["amount"].sum()), "total")])
ax.set_ylim(540000, 566000); ax.set_ylabel("Dollars (truncated axis)")
ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
fig.tight_layout(); fig.savefig("figures/ch03-register-waterfall.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```
<!--output-->
```text
NUM copies_register 3126.29
NUM n_empty 398
NUM filled_qp 16518.59
NUM discounts_empty 314.81
NUM remaining_register 0.0
NUM n_empty_total 399
```

![Reconciliation waterfall of the register: from the sum of the amounts read in the twelve files to the total printed by the register, equal to that of the database. Truncated vertical axis.](figures/ch03-register-waterfall.png)

The remaining gap is \$0.0: the explanation is **complete**. The 398 empty amounts found in the database are worth \$16,518.59 at full price; the discounts (which the register prints only from October on) bring them back to their exact value, \$314.81 less. Remember the mechanics: **each step of the waterfall is a number that we have computed, not a remainder that we have "filed away somewhere"**. A gap that can be explained only by a "miscellaneous" item is not explained.

One last check of the reconciliation: are the copies we found really the duplicates of the double scan? The built-in truth gives, for each file, the number of duplicated lines: the twelve counts **coincide** with those of our matching. In a real study, you do not have this truth: you would replace it with a question to the register team ("could you have a double scan?") and with the fact that the printed total is met.

> 📒 **Practice.** Workbook, chapter 3: application 3.6, exercise 3.10.

### 3.3.5 The catalog against the products: building the key

The third case is the most frequent in practice and the most delicate: two lists **without a common key**. The supplier's catalog has its own codes (`F-1497`) and its own descriptions; the shop has its product numbers. Only the **description** brings them together, and it is written differently: capitals, accents removed, word order, abbreviations, stray spaces.

We start with a **normalization** that removes differences of pure form (accents, case, spaces), then we join on the name:

```python
def name_key(s):
    return s.map(lambda x: T.strip_accents(str(x)).lower().strip())
catalog["key"], products["key"] = name_key(catalog["description"]), name_key(products["product_name"])
m = catalog.merge(products[["product_id", "key", "purchase_cost"]], on="key", how="left")
print("rows after joining on the name:", len(m), "for", len(catalog), "catalog rows | without a match:", int(m["product_id"].isna().sum()))
```
<!--output-->
```text
rows after joining on the name: 196 for 118 catalog rows | without a match: 40
```

```python hide
num("n_after_join", len(m)); num("n_cat_without", int(m["product_id"].isna().sum())); num("n_prod_names", int(products["key"].nunique())); num("n_prod", len(products))
```
<!--output-->
```text
NUM n_after_join 196
NUM n_cat_without 40
NUM n_prod_names 60
NUM n_prod 120
```

Two surprises. First, the join produced 196 rows for 118 catalog rows: the shop's products have only 60 distinct names for 120 products (each name is carried by two products, at different prices), so each catalog row that finds its name is doubled: this is **the trap of Volume I** (section 3.2.6). Second, 40 catalog rows have no match at all.

To separate products with the same name, we add a **second key**: the **price**. The catalog's purchase price must be close to the shop's purchase cost, within a few percent; we keep the pairs whose relative gap is at most 3.5% (an example threshold, whose effect application 3.7 of the workbook measures):

```python
m["price_gap"] = (m["purchase_price_before_tax"] / m["purchase_cost"] - 1).abs()
ok = m[m["price_gap"] <= 0.035]
print("codes matched by name + price:", ok["supplier_code"].nunique(), "| codes that still point to two products:", int(ok["supplier_code"].duplicated().sum()))
rest = catalog[~catalog["supplier_code"].isin(ok["supplier_code"])]
print(rest[["supplier_code", "description", "purchase_price_before_tax"]].head(5).to_string(index=False))
```
<!--output-->
```text
codes matched by name + price: 78 | codes that still point to two products: 2
supplier_code       description  purchase_price_before_tax
       F-1707     Diffu. modern                       4.86
       F-1798 New item 6 Glossy                      31.38
       F-1553     Glove. modern                       9.77
       F-1147  compact Étagère                       14.76
       F-1280   compact Garland                      13.98
```

```python hide
g = ok.merge(truth_products, on="supplier_code", suffixes=("", "_true"))
amb = ok["supplier_code"].duplicated(keep=False)
num("n_matched", int(ok["supplier_code"].nunique())); num("n_ambiguous", int(ok.loc[amb, "supplier_code"].nunique()))
unamb = g[~g["supplier_code"].isin(ok.loc[amb, "supplier_code"])]
num("n_exact", int((unamb["product_id"] == unamb["product_id_true"]).sum())); num("n_false", int((unamb["product_id"] != unamb["product_id_true"]).sum()))
nr = rest.merge(truth_products, on="supplier_code")
num("n_rest", len(rest)); num("n_rest_new", int((nr["product_id"] == -1).sum())); num("n_rest_known", int((nr["product_id"] != -1).sum()))
num("n_prod_without_cat", int((~products["product_id"].isin(ok["product_id"])).sum())); num("n_prod_absent", int((~products["product_id"].isin(truth_products["product_id"])).sum()))
```
<!--output-->
```text
NUM n_matched 78
NUM n_ambiguous 2
NUM n_exact 76
NUM n_false 0
NUM n_rest 40
NUM n_rest_new 10
NUM n_rest_known 30
NUM n_prod_without_cat 41
NUM n_prod_absent 12
```

The "name + price" key matches 78 catalog codes, 2 of which still point to **two** products (two products with the same name whose costs are too close to be told apart); these cases are **exceptions**, to be handed to someone, not to be guessed. There remain 40 rows without a match, and the top of the list shows why ("Diffu. modern" is an abbreviation, "compact Étagère" has its words in reverse order).

What does the built-in truth say? Among the codes matched without ambiguity, **76** are exact and 0 wrong: the key is reliable when it decides. Among the 40 remaining rows, 10 are genuinely new products from the supplier (which do not exist in the shop: they **must not** be matched), and 30 are products that we **do have** and that the simple normalization failed to recognize. On the shop's side, 41 products have no matched catalog row: 12 are absent from the supplier's catalog, and the others are hidden among the unrecognized rows. The 30 hard cases are a matter for **fuzzy matching** (section 2.5 of this volume): measures of resemblance between texts rather than strict equality.

> ⚠️ **Pitfall: a manufactured key is not a key.** A manufactured key (normalized name + price) matches things that look alike, not things that are identical. It can be wrong, and the error is silent: if one of two products with the same name and similar costs is missing from our list, the catalog row will be attached to the other without any alert. So we measure **three numbers**: how many certain matches, how many ambiguous, how many unmatched, and we treat each category separately.

> 📒 **Practice.** Workbook, chapter 3: application 3.7.

### 3.3.6 A catalog of the causes of gaps

The three examples showed the most common causes of gaps. Knowing them in advance saves time: go through them **in this order**, from those that weigh on the whole total to those that affect a few rows.

| Cause | Symptom | Where we saw it |
|---|---|---|
| **Unit or scale** | constant ratio (×100, ×1,000) between the two totals | website export, cents from September 15 on |
| **Duplicates** | more rows in one source than in the other | export duplicates of the website; double scan at the register |
| **Stray rows** | rows without a counterpart: tests, orphans | the website's test orders |
| **Missing values** | total lower than the printed total | the register's empty amounts |
| **Scope and definition** | gap equal to a known subset | canceled orders (with or without) |
| **Calendar and time zone** | gaps that move from one day to the next | checked: none here |
| **Rounding** | gaps of a few cents, which cancel out | header total against sum of the lines |
| **Discounts, taxes, fees** | gap proportional to the rows concerned | discounts not printed before October |
| **Badly built key** | false or multiple matches | products with the same name in the catalog |

### 3.3.7 When to stop?

A reconciliation stops when the remaining gap is **explained or tolerable**, and not before. There are three exit criteria.

- **Zero gap**: as for the website and the register, the waterfall lands exactly on the reference. This is the ideal case.
- **Explained but nonzero gap**: a known cause cannot be quantified precisely (the discounts before October, if we had not had the database). We write it down, with a **range**.
- **Tolerable gap**: below a threshold set in advance (3.4.2), and with causes of the same nature as rounding.

There are also reasons **not** to stop: a gap that changes sign from one month to the next, a cause whose weight is growing, a "miscellaneous" item that exceeds the threshold. In all these cases, the reconciliation is not finished.

Always finish with a **reconciliation note** of half a page: the sources and their extraction dates, the measure and the scope, the three steps with their numbers, the waterfall, the decisions made ("the website's amounts are divided by one hundred from September 15 on, to be confirmed"), and the remaining exceptions with a person in charge. It is this note, far more than the code, that allows someone else to **redo and believe** your result (chapter 4 of this volume turns it into a standard document).

> ✅ **Key takeaways from section 3.3.**
> - To reconcile is to compare two sources on **the same measure and the same scope**, and to **explain every gap** by causes with numbers.
> - The method: **count, sum, explain**; the waterfall makes the third step readable, and must land **exactly** on the reference.
> - The common causes: unit, duplicates, stray rows, missing values, definitions, calendar, rounding, discounts, badly built keys.
> - Without a common key, we **build** one (normalization, price, rank) and distinguish certain, ambiguous, and unmatched cases.
> - A reconciliation ends with a **note**: the numbers, the decisions, the exceptions, and the person in charge of each.

> 📒 **Practice.** Workbook, chapter 3: applications 3.5 to 3.7, exercises 3.10 and 3.11.
