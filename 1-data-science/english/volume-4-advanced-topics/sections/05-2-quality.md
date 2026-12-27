## 5.2 Data quality

In 5.1, the pipeline **set aside** 782 rows and 1,700 duplicates. That was the right decision, but it raises a question we avoid too often: **how bad** was the original data, **where**, and **is it getting worse**? A pipeline that cleans without measuring is a bandage; a pipeline that **measures** quality is a steering instrument.

### 5.2.1 The concrete cost of dirty data

Let us start with what speaks to the owner: money. We compute the 2025 revenue **with no checks at all** (multiply quantity by price on each row, then add up), and then remove the defects one by one.

```python hide-code
typ = type_orders(raw)
typ["m"] = typ["quantity"] * typ["unit_price"]
known_customers, known_products = set(crm["crm_id"]), set(catalog["product_id"])
stages = [("Naive calculation, no checks", typ["m"].sum())]
no_dup = typ.drop_duplicates("order_id")
stages.append(("After removing the duplicates", no_dup["m"].sum()))
reason = reject_reason(no_dup, known_customers, known_products)
stages.append(("After removing the rejected rows", no_dup.loc[reason.isna(), "m"].sum()))
t = pd.DataFrame(stages, columns=["stage", "revenue ($)"]).round(2)
t["change ($)"] = t["revenue ($)"].diff().fillna(0).round(2)
print(t.to_string(index=False))
print("overestimate of revenue by the naive calculation ($, %):", (round(float(stages[0][1] - stages[2][1]), 2), round(float(100 * (stages[0][1] / stages[2][1] - 1)), 1)))
```
<!--output-->
```text
                           stage  revenue ($)  change ($)
    Naive calculation, no checks    987829.85        0.00
   After removing the duplicates    903094.46   -84735.39
After removing the rejected rows    893243.24    -9851.22
overestimate of revenue by the naive calculation ($, %): (94586.61, 10.6)
```

The naive calculation **overestimates** revenue by \$94,586.61, or 10.6%. Duplicates weigh the most (\$84,735.39): an order exported twice is counted twice. The rejected rows (\$9,851.22) push in different directions: an unknown customer makes the total go *up* (the sale exists, but we do not know to whom), a negative quantity makes it go *down* (it is probably a return, badly entered). **No error cancels out reliably.** This is why quality is handled with explicit rules, and not with "it should more or less balance out".

### 5.2.2 The dimensions of quality

"Quality" is a vague word. Practitioners break it down into **dimensions**, each answering a precise question that can be measured by a rate.

| Dimension | Question asked | Example in our orders | Measure |
|---|---|---|---|
| **Completeness** | Are the expected values there? | Empty quantity | share of missing values |
| **Validity** | Does the value respect the format and the domain? | Quantity ≥ 1, price between 0 and 1,000 | share of values outside the domain |
| **Uniqueness** | Is one real thing represented only once? | Same `order_id` twice | share of repeated keys |
| **Consistency** | Do the sources contradict each other? | Customer missing from the CRM | share of orphan references |
| **Accuracy** | Does the value match reality? | Cost price above the selling price | gap from a trusted reference |
| **Freshness** | Is the data recent enough? | Latest order 9 days old | age of the last update |

> 💡 **Accuracy, the difficult dimension.** The other five can be measured with the data itself. Accuracy requires an **external reference**: we cannot know that a price is wrong without knowing the right one. So we check it through **cross-checks** (the cost price must be lower than the selling price), **statistical plausibility** (5.2.6) or **samples verified by hand**.

### 5.2.3 Rules written as small functions

A quality rule is a function that returns, for each row, **true if the row breaks it**. A few generic functions are enough to write all our rules.

```python
def empty(d, col):                 return d[col].isna()
def out_of_domain(d, col, lo, hi): return d[col].notna() & ~d[col].between(lo, hi)
def repeated(d, col):              return d.duplicated(col)
def orphan(d, col, ref):           return ~d[col].isin(ref)

rules = [("completeness", "quantity filled in", "blocking", empty(typ, "quantity")),
         ("validity", "quantity ≥ 1", "blocking", out_of_domain(typ, "quantity", 1, 1e6)),
         ("uniqueness", "order_id unique", "blocking", repeated(typ, "order_id")),
         ("consistency", "customer known to the CRM", "blocking", orphan(typ, "customer_id", known_customers))]
```

The **severity** level decides what happens next: a *blocking* rule sets the row aside (it goes to the reject table), a *warning* rule lets it through but flags it. The full table of the pipeline's nine rules, with their violation rates, gives the initial snapshot:

```python hide
rules += [("completeness", "date filled in", "blocking", empty(typ, "date")),
          ("completeness", "price filled in", "blocking", empty(typ, "unit_price")),
          ("validity", "price in (0, 1,000]", "blocking", typ["unit_price"].notna() & ~typ["unit_price"].between(0.01, 1000)),
          ("validity", "date in 2025", "blocking", out_of_domain(typ, "date", pd.Timestamp("2025-01-01"), pd.Timestamp("2025-12-31"))),
          ("consistency", "product known to the catalog", "blocking", orphan(typ, "product_id", known_products))]
snapshot = pd.DataFrame([(d, r, g, int(m.sum()), round(100 * m.mean(), 2)) for d, r, g, m in rules],
                        columns=["dimension", "rule", "severity", "violations", "rate (%)"]).sort_values(["dimension", "rule"])
```
```python hide-code
print(snapshot.to_string(index=False))
viol = np.column_stack([m.to_numpy() for _, _, _, m in rules]).any(axis=1)
print("rows with at least one violation (number, %):", (int(viol.sum()), round(float(100 * viol.mean()), 1)))
```
<!--output-->
```text
   dimension                         rule severity  violations  rate (%)
completeness               date filled in blocking           0      0.00
completeness              price filled in blocking           0      0.00
completeness           quantity filled in blocking         286      1.45
 consistency    customer known to the CRM blocking         359      1.82
 consistency product known to the catalog blocking           0      0.00
  uniqueness              order_id unique blocking        1700      8.63
    validity                 date in 2025 blocking           0      0.00
    validity          price in (0, 1,000] blocking           0      0.00
    validity                 quantity ≥ 1 blocking         226      1.15
rows with at least one violation (number, %): (2482, 12.6)
```

Three observations. First, **only four rules are broken**: the other five, at zero, are useful guarantees (the source system produces no negative price, no date outside the year, no phantom product). Next, **uniqueness** dominates: 8.6% of the rows are repeats. Finally, the total number of rows affected is lower than the sum of the violations, because **a row can break several rules** at once (a duplicate with an empty quantity, for example).

### 5.2.4 A score, thresholds, a decision

To decide what to do, we need to **summarize**. The most common **quality score** is the share of rows that break **no** blocking rule; we also compute it **by dimension** to know where to act.

```python hide-code
by_dim = {}
for dim in sorted({d for d, *_ in rules}):
    mdim = np.column_stack([m.to_numpy() for d, _, _, m in rules if d == dim]).any(axis=1)
    by_dim[dim] = round(100 * (1 - mdim.mean()), 1)
score = round(100 * (1 - viol.mean()), 1)
print(pd.Series({"OVERALL SCORE": score, **by_dim}, name="share of compliant rows (%)").to_string())
```
<!--output-->
```text
OVERALL SCORE    87.4
completeness     98.5
consistency      98.2
uniqueness       91.4
validity         98.9
```

The overall score is a **dashboard** in itself, but it is only worth something **compared** with thresholds agreed with the business team. A simple grid is enough:

| Score | Decision |
|---|---|
| ≥ 95% | we publish |
| 85% to 95% | we publish **and** alert the owner of the source |
| < 85% | we **stop** the load; a human decides |

With 87.4%, we are in the "publish and alert" zone, and it is **uniqueness** (91.4%) that pulls the score down: the data is usable, but the source must be corrected. Setting rows aside **repairs** nothing: it is correction at the source (the cash register that exports twice, the form that accepts an empty quantity) that raises the score for good.

### 5.2.5 Monitoring over time

A snapshot is not enough: what matters is the **trend**. A defect rate that goes from 12% to 30% in a week signals an incident (a modified export, a broken form) long before anyone complains. The dashboard below brings the two views together: the violation rate of each rule, and the monthly evolution of the overall rate with its alert threshold.

```python hide
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.4, 4.0), gridspec_kw={"width_ratios": [1.25, 1]})
b = snapshot.sort_values("rate (%)")
colors = [style.RED if t > 5 else style.ORANGE if t > 0 else style.AQUA for t in b["rate (%)"]]
a1.barh(b["rule"], b["rate (%)"], color=colors)
for y, t in enumerate(b["rate (%)"]):
    a1.text(t + 0.15, y, f"{t:.2f}%", va="center", fontsize=8.5, color=style.INK2)
a1.set_xlim(0, 10.5); a1.set_xlabel("share of rows in violation (%)"); a1.set_title("Violations by rule", fontsize=11)
a1.grid(axis="y", visible=False)
month = typ["date"].dt.month
month_rate = pd.Series(viol, index=typ.index).groupby(month).mean() * 100
a2.plot(month_rate.index, month_rate.values, marker="o", color=style.BLUE, lw=2)
a2.axhline(15, color=style.RED, ls="--", lw=1.4); a2.text(1, 15.4, "alert threshold (15%)", color=style.RED, fontsize=8.5)
a2.set_ylim(0, 20); a2.set_xticks(range(1, 13)); a2.set_xlabel("month of 2025"); a2.set_ylabel("rows with ≥ 1 violation (%)")
a2.set_title("Overall rate by month", fontsize=11)
fig.tight_layout(); style.save(fig, "ch05-quality-dashboard.png")
```
<!--output-->
```text
figure: ch05-quality-dashboard.png
```

![Quality dashboard: left, the violation rate of each rule (four rules broken, five at zero); right, the overall rate by month, stable between 12 and 14% and below the 15% alert threshold.](figures/ch05-quality-dashboard.png)

The overall rate is **stable**, between 12 and 14% every month: the problem is **structural** (the source always produces the same defects), not an incident. An isolated spike would have told another story and triggered the alert.

### 5.2.6 Profiling: letting the data give itself away

Before writing rules, we **profile**: we look at the most frequent values, the extremes, the values that are "too good to be true". Profiling reveals what no rule had foreseen. Let us look, for example, at **which** customers are unknown to the CRM.

```python hide-code
unknown = typ.loc[orphan(typ, "customer_id", known_customers), "customer_id"]
print(unknown.value_counts().rename("rows").to_frame().to_string())
print("distinct identifiers among the unknown customers:", int(unknown.nunique()))
```
<!--output-->
```text
             rows
customer_id      
999999        359
distinct identifiers among the unknown customers: 1
```

The 359 "orphan" rows are **not** customers entered incorrectly: they **all carry the same identifier**, 999999. This is the **cash register's default value** when a sale is made without a customer account. So the "known customer" rule was too strict in substance: these sales are **real**, and rejecting them (as in 5.1) removes legitimate revenue. The right decision depends on the question asked: for a **revenue** figure, we keep them with an "anonymous" customer; for a **loyalty analysis**, we exclude them. A quality rule is never purely technical: it encodes a **business decision**.

A second family of checks is **statistical**: a value that is plausible in absolute terms can be **abnormal for its product**. We flag, as a warning, any price greater than five times the median of its product.

```python hide-code
median = typ.groupby("product_id")["unit_price"].transform("median")
suspect = typ["unit_price"] > 5 * median
print(typ.loc[suspect, ["order_id", "product_id", "unit_price"]].assign(product_median=median[suspect].round(2)).head(5).to_string(index=False))
print("suspicious prices (number, %):", (int(suspect.sum()), round(float(100 * suspect.mean()), 2)))
```
<!--output-->
```text
 order_id product_id  unit_price  product_median
    11747       P015      157.27           24.56
    10197       P040      150.33           26.92
     2706       P047      161.12           28.23
    17725       P033      254.81           28.78
     9283       P047      150.95           28.23
suspicious prices (number, %): (57, 0.29)
```

These 57 rows (0.3%) are not rejected: they are **submitted for review**. This is the difference between a blocking rule (the value is impossible) and a warning (the value is unlikely).

### 5.2.7 Data contracts

The best time to deal with a defect is **before** it enters the pipeline. A **data contract** is a written agreement between the producer of the data (the cash register) and its consumers (the pipeline): which columns, of which type, with which guarantees. We make it **executable**, so that a violation is detected when the file arrives rather than in the director's report.

```python
contract = {"columns": ["order_id", "date", "customer_id", "product_id", "quantity", "unit_price"],
            "not_null": ["order_id", "date", "customer_id", "product_id"],
            "max_empty_rate": {"quantity": 0.02}}

def verify(batch, contract):
    missing = [c for c in contract["columns"] if c not in batch.columns]
    extra = [c for c in batch.columns if c not in contract["columns"]]
    empties = [c for c in contract["not_null"] if c in batch.columns and batch[c].isna().any()]
    over = [c for c, m in contract["max_empty_rate"].items() if c in batch.columns and batch[c].isna().mean() > m]
    return {"missing columns": missing, "extra columns": extra, "forbidden empties": empties, "thresholds exceeded": over}
```

Let us apply it to today's batch, then to a batch where the cash register has **renamed** one column and **added** another, as in 5.1.8.

```python hide-code
todays_batch = raw
modified_batch = raw.rename(columns={"quantity": "qty"}).assign(channel="Shop")
for name, batch in [("today's batch", todays_batch), ("modified batch", modified_batch)]:
    print(name, "->", verify(batch, contract))
```
<!--output-->
```text
today's batch -> {'missing columns': [], 'extra columns': [], 'forbidden empties': [], 'thresholds exceeded': []}
modified batch -> {'missing columns': ['quantity'], 'extra columns': ['qty', 'channel'], 'forbidden empties': [], 'thresholds exceeded': []}
```

The first batch passes every check: its rate of empty quantities (1.45%) stays below the 2% threshold, the contract's margin of tolerance. The second is **refused before any processing**, with a message that says exactly what to correct: the `quantity` column is missing, `qty` and `channel` are unexpected. A contract turns a silent failure into a clear message, addressed to the right person.

> ✅ **Key takeaways (data quality).**
> - Quality is **measured** by dimension (completeness, validity, uniqueness, consistency, accuracy, freshness), each with a rate.
> - A rule is a **function** that points out the faulty rows; we distinguish **blocking** rules from **warnings**.
> - A **score**, overall and by dimension, compared with **thresholds** agreed with the business, triggers an action: publish, alert, stop.
> - We monitor the **trend**: a stable rate is a structural defect, a spike is an incident.
> - **Profiling** reveals what the rules had not foreseen (here, a default customer identifier); a rule encodes a **business decision**.
> - An executable **data contract** detects structural changes **on arrival**, before any calculation.

> 📒 **Practice.** Workbook, chapter 5: applications 5.4 and 5.5 (rules and score, data contract) and exercises 5.4 to 5.6.
