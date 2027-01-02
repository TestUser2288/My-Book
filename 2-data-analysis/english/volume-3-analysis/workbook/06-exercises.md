# Chapter 6: KPI Design and Metric Frameworks — exercises and applications

> 🧭 This workbook chapter extends chapter 6: you **write** KPI sheets, you **compute** the definition traps, you **break** numbers down into trees, you **measure** the precision of a budget, and you draw **control charts**. The workbook stands alone: each of its chapters reloads its data. The data are **simulated** and the industry figures **fictional**.

```python
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch06 as O
d = O.load(os.environ["DATA"])
x = d["x"]; x24, x25 = x[x["year"] == 2024], x[x["year"] == 2025]
print("lines:", len(x), "| sessions:", len(d["sess"]), "| deliveries:", len(d["deliv"]))
```
<!--output-->
```text
lines: 83905 | sessions: 127022 | deliveries: 19420
```

## Applications

### Application 6.1 — One sheet and one calculation (section 6.1)

**Goal.** Write the sheet of an indicator, then check that three tools give the same number.

**Step 1: the sheet.** We store it in a dictionary: it is already the beginning of a KPI dictionary.

```python
sheet = {"name": "Average order value", "formula": "revenue with tax / distinct orders",
         "scope": "all channels, orders of the period", "period": "month of the order",
         "source": "order_lines, orders", "owner": "the shop's owner", "frequency": "monthly",
         "favorable_direction": "up", "counter_metric": "revenue",
         "limits": "sensitive to promotions and to the channel mix"}
print(pd.Series(sheet).to_string())
```
<!--output-->
```text
name                                              Average order value
formula                            revenue with tax / distinct orders
scope                              all channels, orders of the period
period                                             month of the order
source                                            order_lines, orders
owner                                                the shop's owner
frequency                                                     monthly
favorable_direction                                                up
counter_metric                                                revenue
limits                 sensitive to promotions and to the channel mix
```

**Step 2: three calculations.** pandas, DuckDB (SQL), and the chapter's `kpis` function.

```python
import duckdb
D = os.environ["DATA"]
pd_ = x25["amount"].sum() / x25["order_id"].nunique()
sql = duckdb.sql(f"""select sum(l.amount) / count(distinct c.order_id)
                     from read_csv_auto('{D}/order_lines.csv') l
                     join read_csv_auto('{D}/orders.csv') c using (order_id)
                     where c.order_date >= '2025-01-01'""").fetchone()[0]
print("pandas:", round(pd_, 2), "| SQL:", round(sql, 2), "| the chapter's function:",
      round(O.kpis(d, 2025)["Average order value ($)"], 2))
```
<!--output-->
```text
pandas: 102.33 | SQL: 102.33 | the chapter's function: 102.33
```

**Your turn.** Write the sheet of the **website conversion rate**: what is the denominator? Does a session that adds an item to the cart without ordering count? Compute it with pandas and with DuckDB.

### Application 6.2 — The definition traps (section 6.1)

**Goal.** See that one word covers several numbers.

**Step 1: the return rate, three definitions, by channel.**

```python
def three_rates(g):
    by_order = g.groupby("order_id")["returned"].max()
    return pd.Series({"lines (%)": g["returned"].mean() * 100, "orders (%)": by_order.mean() * 100,
                      "dollars (%)": g.loc[g["returned"], "amount"].sum() / g["amount"].sum() * 100})
print(x25.groupby("channel").apply(three_rates).round(2).to_string())
```
<!--output-->
```text
         lines (%)  orders (%)  dollars (%)
channel                                    
Shop          3.32        7.44         3.29
Social        6.93       15.01         6.46
Website       8.82       18.87         9.16
```

**Step 2: the average of averages.** Compare the simple average of the three "lines" rates with the overall rate.

```python
rc = x25.groupby("channel")["returned"].agg(["mean", "size"])
print("simple average:", round(rc["mean"].mean() * 100, 2),
      "| weighted by lines:", round((rc["mean"] * rc["size"]).sum() / rc["size"].sum() * 100, 2))
```
<!--output-->
```text
simple average: 6.36 | weighted by lines: 6.29
```

**Your turn.** Is the return rate higher on the website than in the shop **in every category**? Compute it by channel and category: is a mix effect possible?

### Application 6.3 — A tree for the margin (section 6.2)

**Goal.** Split the change in margin between two years and see the effect of a convention.

**Step 1: the factors.**

```python
def factors(g):
    n = g["order_id"].nunique(); revenue = g["amount"].sum()
    return n, revenue / 1.2 / n, g["margin_bt"].sum() / (revenue / 1.2)
(n0, h0, t0), (n1, h1, t1) = factors(x24), factors(x25)
print("2024:", n0, round(h0, 2), round(t0 * 100, 2), "| 2025:", n1, round(h1, 2), round(t1 * 100, 2))
```
<!--output-->
```text
2024: 12031 82.39 36.17 | 2025: 12946 85.27 37.96
```

**Step 2: two conventions.** Value the effects in order (orders, order value, rate) or in reverse order.

```python
order1 = ((n1 - n0) * h0 * t0, n1 * (h1 - h0) * t0, n1 * h1 * (t1 - t0))
order2 = ((n1 - n0) * h1 * t1, n0 * (h1 - h0) * t1, n0 * h0 * (t1 - t0))
print("order 1:", [round(v) for v in order1], "| sum", round(sum(order1)))
print("order 2:", [round(v) for v in order2], "| sum", round(sum(order2)))
```
<!--output-->
```text
order 1: [27270, 13517, 19662] | sum 60450
order 2: [29615, 13180, 17654] | sum 60450
```

**Your turn.** The two conventions give the **same sum** but **different shares**. Why? Which convention seems more natural to you for a non-specialist reader, and how would you write it in a note?

### Application 6.4 — Funnel and AARRR framework (section 6.2)

**Goal.** Locate the step of the journey where you lose the most, by device and by type of visitor.

```python
s = d["sess"]
for col in ["device", "new_visitor"]:
    f = s.groupby(col)[["add_to_cart", "checkout_started", "ordered"]].mean().mul(100).round(1)
    f["checkout → order (%)"] = (f["ordered"] / f["checkout_started"] * 100).round(0)
    print(f.to_string(), "\n")
```
<!--output-->
```text
         add_to_cart  checkout_started  ordered  checkout → order (%)
device                                                               
desktop         14.1               8.1      4.7                  58.0
mobile          14.3               8.2      4.8                  59.0
tablet          14.4               8.0      4.8                  60.0 

             add_to_cart  checkout_started  ordered  checkout → order (%)
new_visitor                                                              
0                   14.6               8.5      5.0                  59.0
1                   14.0               7.9      4.5                  57.0 
```

**Your turn.** Is there a device or a type of visitor to deal with first? What do you tell the owner if the gaps between groups are about the size of the noise (compare them with what chance produces on counts like these)?

### Application 6.5 — Baselines and budget (section 6.3)

**Goal.** Measure the precision of the budget by category and derive a tolerance from it.

```python
b = d["budget"]
cat = b.groupby("category")[["revenue_budget", "revenue_actual"]].sum()
cat["variance (%)"] = (cat["revenue_actual"] / cat["revenue_budget"] - 1) * 100
month_cat = b.groupby(["month", "category"])[["revenue_budget", "revenue_actual"]].sum()
gap = (month_cat["revenue_actual"] / month_cat["revenue_budget"] - 1) * 100
cat["monthly std. dev. (pts)"] = gap.groupby("category").std()
print(cat[["variance (%)", "monthly std. dev. (pts)"]].round(1).to_string())
print("suggested tolerance (2 standard deviations, all categories):", round(2 * gap.std(), 1), "%")
```
<!--output-->
```text
            variance (%)  monthly std. dev. (pts)
category                                         
Bath                 6.5                     11.2
Cookware             3.7                      7.1
Décor               -3.9                     10.5
Garden               8.4                      9.8
Home                 3.7                     12.7
Stationery           4.9                     10.8
suggested tolerance (2 standard deviations, all categories): 21.3 %
```

**Your turn.** How many times, out of 72 cells (12 months × 6 categories), would an alert "variance from budget above 5%" go off for one category and one month? Which tolerance would you choose for an alert that goes off about one time in twenty?

### Application 6.6 — Control charts and dashboard (section 6.3)

**Goal.** Apply the control chart to another indicator and sum up the status of the weekly indicators.

```python
th = O.weekly_thresholds(d)
print(pd.DataFrame(th).T[["p", "orange", "red", "n"]].round(1).to_string())
```
<!--output-->
```text
                        p  orange   red       n
Return rate (lines)   6.3     8.3   9.3   568.2
On-time deliveries   78.2    71.1  67.5   134.0
Website conversion    4.8     3.9   3.5  2396.6
Stockouts             7.2    11.6  13.8   139.2
```

Status of the **last complete week** for each indicator (z computed with the week's count):

```python
def last_status(w, p, direction, k=(2, 3)):
    row = w.iloc[-1]; z = (row["mean"] - p) / np.sqrt(p * (1 - p) / row["size"]) * direction
    color = "green" if z > -k[0] else ("orange" if z > -k[1] else "red")
    return round(float(row["mean"]) * 100, 1), round(float(z), 1), color
deliv = d["deliv"][d["deliv"]["order_date"] >= "2025-01-01"].assign(ok=lambda t: 1 - t["late"])
wl = O.weekly(deliv, "order_date", "ok"); wl = wl[wl["size"] >= 100]
print("on-time deliveries, last week kept:", wl.index[-1].date(),
      last_status(wl, th["On-time deliveries"]["p"] / 100, 1))
```
<!--output-->
```text
on-time deliveries, last week kept: 2025-12-22 (44.7, -13.2, 'red')
```

**Your turn.** Do the same for **website conversion** and **stockouts** (they are in `th`). Which week ranks worst on each of them?

## Exercises

### Exercise 6.1 ⭐ — Which number should you keep? (section 6.1.1)

For each of the following numbers, say whether it is a **steering** indicator, an **outcome** indicator, a **context** number, or a number **to remove**, and justify in one sentence: (a) the number of website page views; (b) the month's revenue; (c) the week's on-time delivery rate; (d) the number of customers signed up for the newsletter; (e) the quarter's gross margin; (f) the week's average shipping time.

### Exercise 6.2 ⭐ — A sheet for the stockout rate (section 6.1.2)

Write the sheet of the **stockout rate** (name, decision tied to it, formula, scope, period, source, owner, frequency, favorable direction, limit). The table `daily_stock.csv` follows 20 products: what is the natural **denominator**? Compute the rate for 2025 with your definition.

### Exercise 6.3 ⭐ — The average of averages (section 6.1.5)

Two channels: the first has 200 orders and 5% of returns, the second 800 orders and 1% of returns. (a) What is the simple average of the two rates? (b) What is the overall rate? (c) Find it again with `numpy.average` and weights.

### Exercise 6.4 ⭐⭐ — Targeting an indicator without breaking it (section 6.1.6)

The owner wants "90% of deliveries on time". A carrier suggests extending the **promised delivery time** from 6 to 8 days. With the order and delivery dates in `deliveries.csv` (2025), compute the on-time delivery rate for promised times of 6, 7, 8, 9, and 10 days. What is the 90% objective worth in these conditions? Which counter-metric do you suggest?

### Exercise 6.5 ⭐⭐ — The "active customer" (section 6.1.5)

For the 6,000 customers, compute the share of "active customers" under three definitions: at least one order in the 12 months of 2025, at least one order in the last 6 months of 2025, at least two orders during the year. What do you conclude about the need for a single definition?

### Exercise 6.6 ⭐⭐ — Breaking down the average order value (section 6.2.2)

The average order value is the product of the average number of **lines per order** and the **average amount of a line**. Check the equality for 2024 and 2025, then split the rise in the average order value between these two factors.

### Exercise 6.7 ⭐⭐ — Price, volume, and mix by category (section 6.2.3)

For each category, compute the change in revenue between 2024 and 2025 and separate a **quantity effect** from an **average price effect** (average price = revenue ÷ quantities). Which category raised its average prices the most? What part of that rise comes from a change of **mix** within the category, rather than from an increase in catalog prices (which is 3% on January 1, 2025 for every product)?

### Exercise 6.8 ⭐⭐⭐ — An OKR on stockouts (sections 6.2.4 and 6.3.1)

Write one objective and two key results to reduce stockouts. With `daily_stock.csv`, compute the stockout rate by product: how many products account for half of the stockout days? If the five worst products had the median rate of the others, what would the overall rate be? Can this target be reached with that lever alone?

### Exercise 6.9 ⭐ — Reading a benchmark (section 6.3.2)

Starting from `O.industry_position(d)`, list the indicators that are "better", "within the norm", and "worse". For two of them, give one reason why the comparison could be **misleading** (definition, scope, season).

### Exercise 6.10 ⭐⭐ — The precision of the budget by channel (section 6.3.3)

Compute the monthly variance from budget by channel (Shop, Website, Social) and its standard deviation. Which channel is the hardest to forecast? Which monthly tolerance do you suggest for each channel?

### Exercise 6.11 ⭐⭐ — The noise in a stockout rate (section 6.3.4)

For a weekly stockout rate of 7.2% on 140 product-days, what is the standard deviation of the noise? Simulate 100,000 weeks at a constant rate: what share is off by more than 2 points? Compare with the observed standard deviation of the weekly rates of 2025.

### Exercise 6.12 ⭐⭐⭐ — A control chart for conversion (section 6.3.5)

Draw (or compute) the control chart of the website's **weekly conversion** in 2025, with limits at ±3 standard deviations based on the first 40 weeks. How many weeks fall outside the limits? If some do, suggest an explanation to check (season, traffic source) and say whether the signal would be **actionable**.

## Solutions

### Solution 6.1

(a) **To remove**, or to relegate to context: no decision depends on a number of page views alone. (b) **Outcome**: to be followed every month; it arrives late. (c) **Steering**: a drop triggers a call to the carrier. (d) **To remove**, or **to replace** with active customers: a cumulative number of sign-ups almost never goes down and says nothing about their activity. (e) **Outcome**. (f) **Steering**: a shipping time that lengthens announces late deliveries.

### Solution 6.2

```python
st = d["stock"]
print("product-days:", len(st), "| stockout days:", int(st["stockout"].sum()), "| rate:",
      round(st["stockout"].mean() * 100, 2), "%")
```
<!--output-->
```text
product-days: 7300 | stockout days: 537 | rate: 7.36 %
```

The sheet: **name**: stockout rate; **decision**: order earlier, change supplier; **formula**: product-days when demand exceeds stock ÷ product-days; **scope**: 20 main products; **period**: week; **source**: `daily_stock`; **owner**: purchasing manager; **frequency**: weekly; **favorable direction**: down; **limit**: it does not measure **lost demand** (the quantity missing), nor the products outside the main 20. The natural denominator is the number of **product-days** (20 × 365 = 7,300).

### Solution 6.3

```python
print("simple average:", (5 + 1) / 2, "% | overall rate:", round((200 * 0.05 + 800 * 0.01) / 1000 * 100, 2),
      "% | numpy:", round(float(np.average([5, 1], weights=[200, 800])), 2))
```
<!--output-->
```text
simple average: 3.0 % | overall rate: 1.8 % | numpy: 1.8
```

The simple average (3%) **overestimates** the overall rate (1.8%): the channel that counts most has the lowest rate. Weight by the denominators.

### Solution 6.4

```python
l = d["deliv"][d["deliv"]["order_date"] >= "2025-01-01"].copy()
duration = (pd.to_datetime(l["delivery_date"]) - pd.to_datetime(l["order_date"])).dt.days
print({j: round(float((duration <= j).mean()) * 100, 1) for j in (6, 7, 8, 9, 10)})
```
<!--output-->
```text
{6: 73.5, 7: 89.1, 8: 96.3, 9: 98.9, 10: 99.7}
```

With 6 days promised, 73.5% of parcels arrive on time; with 7 days, 89.1%; with 8 days, 96.3%. The 90% objective is therefore "met" as soon as you promise **eight days** (seven days fall one point short), without a single parcel arriving any earlier. The rate climbs mechanically with the promised time: a longer promise "wins" the indicator **while nothing changes for the customer**, who waits just as long. This is Goodhart's law. A good counter-metric: the **actual average delivery time**, or the rate of "late delivery" returns.

### Solution 6.5

```python
c = d["orders"]; c25 = c[c["order_date"] >= "2025-01-01"]
active12 = c25["customer_id"].nunique()
active6 = c25[c25["order_date"] >= "2025-07-01"]["customer_id"].nunique()
two = int((c25.groupby("customer_id").size() >= 2).sum())
print("12 months:", active12, round(active12 / 6000 * 100, 1), "% | 6 months:", active6,
      round(active6 / 6000 * 100, 1), "% | at least two orders:", two, round(two / 6000 * 100, 1), "%")
```
<!--output-->
```text
12 months: 3875 64.6 % | 6 months: 3156 52.6 % | at least two orders: 2654 44.2 %
```

Three definitions, three very different numbers (64.6%, 52.6%, and 44.2%): the definition must be **written once** in the glossary and used everywhere.

### Solution 6.6

```python
def lpo(g):
    n = g["order_id"].nunique(); return len(g) / n, g["amount"].sum() / len(g), g["amount"].sum() / n
(l0, m0, p0), (l1, m1, p1) = lpo(x24), lpo(x25)
print("2024:", round(l0, 3), "x", round(m0, 2), "=", round(l0 * m0, 2), "| 2025:", round(l1, 3), "x",
      round(m1, 2), "=", round(l1 * m1, 2))
print("rise in order value: $", round(p1 - p0, 2), "= lines", round((l1 - l0) * m0, 2),
      "+ amount per line", round(l1 * (m1 - m0), 2))
```
<!--output-->
```text
2024: 2.3 x 42.98 = 98.87 | 2025: 2.304 x 44.41 = 102.33
rise in order value: $ 3.46 = lines 0.16 + amount per line 3.3
```

The two factors are 2.300 lines per order and \$42.98 per line in 2024, 2.304 and \$44.41 in 2025: their product gives back \$98.87 and \$102.33. Of the \$3.46 rise in the average order value, **only \$0.16** comes from a larger number of lines per order; **\$3.30 comes from the amount per line**. Customers are not buying more items (the quantity per line stays at 1.20), they are buying more expensive ones (catalog prices up 3% on January 1, 2025, and mix).

### Solution 6.7

```python
a = x24.groupby("category").agg(rev0=("amount", "sum"), q0=("quantity", "sum"))
b = x25.groupby("category").agg(rev1=("amount", "sum"), q1=("quantity", "sum"))
t = a.join(b); t["p0"], t["p1"] = t["rev0"] / t["q0"], t["rev1"] / t["q1"]
t["quantity effect"] = (t["q1"] - t["q0"]) * t["p0"]
t["average price effect"] = t["q1"] * (t["p1"] - t["p0"])
t["average price rise (%)"] = (t["p1"] / t["p0"] - 1) * 100
print(t[["quantity effect", "average price effect", "average price rise (%)"]].round(1).to_string())
```
<!--output-->
```text
            quantity effect  average price effect  average price rise (%)
category                                                                 
Bath                 6668.7                3524.8                     3.1
Cookware             9130.7                6996.7                     3.1
Décor               17268.1                6400.9                     2.5
Garden              30096.1               14148.6                     4.2
Home                27192.3                8822.2                     3.0
Stationery           3417.8                1635.8                     3.0
```

**Garden** has the largest rise in average price (+4.2%): since catalog prices went up by 3%, about **1.2 points** come from the **mix** (more expensive products within the category) or from smaller discounts. Conversely, **Décor** (+2.5%) is below the 3% of the catalog: its mix shifted toward cheaper products, or its discounts grew. The other categories (between +3.0% and +3.1%) follow the catalog: their rise is mostly a **price** effect.

### Solution 6.8

```python
st = d["stock"]; r = st.groupby("product_id")["stockout"].sum().sort_values(ascending=False)
half = int((r.cumsum() / r.sum() < 0.5).sum() + 1)
worst = r.index[:5]
med = st[~st["product_id"].isin(worst)].groupby("product_id")["stockout"].mean().median()
others = st[~st["product_id"].isin(worst)]["stockout"].sum()
new = (others + med * st["product_id"].isin(worst).sum()) / len(st)
print("products accounting for half of the stockouts:", half, "| current rate:",
      round(st["stockout"].mean() * 100, 2), "% | with the 5 worst at the median:", round(new * 100, 2), "%")
```
<!--output-->
```text
products accounting for half of the stockouts: 9 | current rate: 7.36 % | with the 5 worst at the median: 6.86 %
```

An example of an OKR: **objective** "Never run out of our flagship products again"; **KR1** stockout rate from 7.4% to 4% (the industry median); **KR2** no product with a stockout rate above 10%. Nine products out of twenty account for half of the stockout days, but bringing the five worst back to the median of the others only takes the overall rate from **7.4% to 6.9%**: this lever **is not enough** to reach 4%. You need a second one: supplier lead times, the reorder point (chapter 11).

### Solution 6.9

```python
pos = O.industry_position(d)
for name, g in pos.groupby("position", sort=False):
    print(f"{name}:\n  " + "\n  ".join(g["indicator"]))
```
<!--output-->
```text
within the norm:
  Gross margin rate (before tax, %)
  Return rate (lines, %)
  Average order value ($)
  Website share of revenue (%)
  Inventory turnover (per year)
better:
  Website conversion rate (%)
  Customers active over 12 months (%)
worse:
  Stockout rate (%)
  On-time deliveries (%)
  Customer acquisition cost ($)
to be interpreted:
  Staff costs / revenue before tax (%)
```

Some reasons for caution: **conversion** depends on the definition of a session and on the quality of the traffic; the **acquisition cost** depends on what you count as spend and on what a "new" customer is; the **website's** share of revenue depends on the activity of the other channels. What is more, the industry values are **made up**.

### Solution 6.10

```python
bc = d["budget"].groupby(["month", "channel"])[["revenue_budget", "revenue_actual"]].sum()
ec = ((bc["revenue_actual"] / bc["revenue_budget"] - 1) * 100).groupby("channel")
print(pd.DataFrame({"mean (%)": ec.mean(), "std. dev. (pts)": ec.std(),
                    "tolerance, 2 std. dev. (%)": 2 * ec.std()}).round(1).to_string())
```
<!--output-->
```text
         mean (%)  std. dev. (pts)  tolerance, 2 std. dev. (%)
channel                                                       
Shop         -6.2              8.9                        17.9
Social        4.3             19.3                        38.6
Website      16.0             12.8                        25.6
```

The **Social** channel is the hardest to forecast (a standard deviation of 19.3 points, hence a tolerance of ±39%), ahead of Website (12.8 points, ±26%) and Shop (8.9 points, ±18%). Notice the **means** too: on average, actual revenue **exceeds the budget by 16% on the website** and **falls 6% short of it in the shop**; in other words, the budget did not anticipate the shift of sales toward the website. A symmetric tolerance around a biased budget produces false alerts on one side and hides real ones on the other: first, **correct the bias**.

### Solution 6.11

```python
rng = np.random.default_rng(11); n, p = 140, 0.072
sim = (rng.binomial(n, p, 100000) / n - p) * 100
print("standard deviation of the noise:", round(float(np.sqrt(p * (1 - p) / n) * 100), 2),
      "pts | share off by more than 2 points:", round((abs(sim) > 2).mean() * 100, 1), "%")
sw = O.weekly(d["stock"].assign(date=d["stock"]["date"]), "date", "stockout"); sw = sw[sw["size"] >= 100]
print("observed standard deviation:", round(sw["mean"].std() * 100, 2), "pts over", len(sw), "weeks")
```
<!--output-->
```text
standard deviation of the noise: 2.18 pts | share off by more than 2 points: 41.2 %
observed standard deviation: 7.18 pts over 52 weeks
```

The noise of a week of 140 product-days is 2.2 points: **a light set at ±2 points would come on about two weeks in five (41%)** with no cause at all. The **observed** standard deviation of the weekly rates of 2025 is **7.2 points**, more than three times that of the noise: stockouts are therefore not stable, they rise sharply at the end of the year; here, the observed variability goes far beyond chance, and there is a **signal** to investigate. (One qualification: a stockout often lasts several days, so the product-days are not independent and the true noise is above 2.2 points; before November, the observed standard deviation is already 4.2 points.)

### Solution 6.12

```python
cw = O.weekly(d["sess"], "date", "ordered"); cw = cw[cw["size"] >= 500]
base = cw.iloc[:40]; pb = base["sum"].sum() / base["size"].sum()
lo, hi = O.p_limits(pb, cw["size"])
out = cw[(cw["mean"] < lo) | (cw["mean"] > hi)]
print("center:", round(pb * 100, 2), "% | weeks:", len(cw), "| outside the limits:", len(out))
print([str(i.date()) for i in out.index])
```
<!--output-->
```text
center: 4.49 % | weeks: 53 | outside the limits: 6
['2025-09-29', '2025-11-24', '2025-12-01', '2025-12-08', '2025-12-15', '2025-12-22']
```

The center is at 4.5%; **6 weeks out of 53** leave the limits: the week of September 29 and the **last five full weeks of the year** (November 24 to December 22). All of them leave **at the top**. The first is isolated and belongs to the base period: look for a cause, without concluding. At the end of the year, conversion rises **in every traffic source**, while the weight of each source barely moves: this is not a mix effect. The most plausible explanation is a **seasonal effect** (gifts, Black Friday), but a single year is not enough to prove it. A control chart on a seasonal indicator must be **computed by season**, or on the comparison with last year; a signal is actionable only once it has been **cross-checked** (by traffic source, by promotion period) before any decision.

```python hide
ss = d["sess"].assign(end=d["sess"]["date"] >= "2025-11-24"); cs = ss.groupby(["end", "source"])["ordered"].mean().unstack()
ps = ss.groupby("end")["source"].value_counts(normalize=True).unstack()
assert (cs.loc[True] > cs.loc[False]).all() and (ps.loc[True] - ps.loc[False]).abs().max() < 0.01 and (out["mean"] > pb).all()
assert round(x24["quantity"].mean(), 2) == round(x25["quantity"].mean(), 2) == 1.20
wr_ = O.weekly(d["stock"], "date", "stockout"); wr_ = wr_[(wr_["size"] >= 100) & (wr_.index < "2025-11-01")]; assert round(wr_["mean"].std() * 100, 1) == 4.2
```

## Hints for the applications

Here are some hints for the "Your turn" parts of the applications.

**Application 6.1 (conversion).** The denominator is the number of **sessions**; a session that adds an item without ordering counts in the denominator, not in the numerator.

```python
sess = d["sess"]
q = f"select 100.0 * sum(ordered) / count(*) from read_csv_auto('{D}/web_sessions.csv')"
sql = duckdb.sql(q).fetchone()[0]
print("pandas:", round(sess["ordered"].mean() * 100, 3), "% | SQL:", round(sql, 3), "%")
```
<!--output-->
```text
pandas: 4.785 % | SQL: 4.785 %
```

**Application 6.2 (returns by channel and category).** We are looking for a mix effect: if the website sells more from high-return categories, its overall rate is pulled up.

```python
t = x25.groupby(["category", "channel"])["returned"].mean().unstack().mul(100).round(1)
t["Website - Shop (pts)"] = (t["Website"] - t["Shop"]).round(1)
print(t.to_string())
```
<!--output-->
```text
channel     Shop  Social  Website  Website - Shop (pts)
category                                               
Bath         3.4     9.1      8.2                   4.8
Cookware     3.7     5.4      8.6                   4.9
Décor        3.4     6.7      8.8                   5.4
Garden       3.2     5.9     10.0                   6.8
Home         3.2     7.4      8.9                   5.7
Stationery   3.0     7.8      8.3                   5.3
```

The website is above the shop **in every category**: the overall gap therefore does not come from a mix effect but from something specific to the channel (probably because you cannot handle a product before ordering it online).

**Application 6.3 (conventions).** The two orders give the same sum because the breakdown is **exhaustive** (each convention splits the total change exactly), but the "cross term" (the simultaneous effect of volume and price) is attributed differently: to volume or to price, depending on the order. The most readable convention: value the **volume at the starting price**, then the price at the final volume, and say so in one sentence in the note.

**Application 6.4 (device and type of visitor).** Compare the gap in conversion with its standard error, $\sqrt{p_1(1-p_1)/n_1+p_2(1-p_2)/n_2}$.

```python
for col, a, b in [("device", "mobile", "desktop"), ("new_visitor", 0, 1)]:
    g = sess.groupby(col)["ordered"].agg(["mean", "size"])
    gap_ = g.loc[a, "mean"] - g.loc[b, "mean"]
    se = np.sqrt((g["mean"] * (1 - g["mean"]) / g["size"]).loc[[a, b]].sum())
    print(col, "| gap:", round(gap_ * 100, 2), "pt | standard error:", round(se * 100, 2), "pt")
```
<!--output-->
```text
device | gap: 0.09 pt | standard error: 0.13 pt
new_visitor | gap: 0.49 pt | standard error: 0.12 pt
```

Between mobile and desktop, the gap is smaller than its standard error: it is noise, and no device comes first. Between returning and new visitors, it is about four standard errors: it is real, but small (half a point). The gaps between **sources** (from 2.2% to 8.7%, section 6.2.4) are much larger: that is where to start.

**Application 6.5 (alerts at 5%).**

```python
mc = d["budget"].groupby(["month", "category"])[["revenue_budget", "revenue_actual"]].sum()
e = (mc["revenue_actual"] / mc["revenue_budget"] - 1) * 100
print("cells outside ±5%:", int((e.abs() > 5).sum()), "of", len(e),
      "| 95th percentile of the absolute variance:", round(float(e.abs().quantile(0.95)), 1), "%")
```
<!--output-->
```text
cells outside ±5%: 46 of 72 | 95th percentile of the absolute variance: 20.1 %
```

An alert at ±5% goes off on **46 cells out of 72 (64%)**: in other words, all the time. For it to go off only **one time in twenty**, you need a tolerance around the 95th percentile of the absolute variances, that is, **20.1%**: at this level of detail (month × category), the budget is not an instrument for fine steering.

**Application 6.6 (conversion and stockouts).**

```python
st = d["stock"]; wr = O.weekly(st, "date", "stockout"); wr = wr[wr["size"] >= 100]
wc = O.weekly(d["sess"], "date", "ordered"); wc = wc[wc["size"] >= 500]
for name, w, direction in [("stockouts", wr, -1), ("conversion", wc, 1)]:
    for base, w0 in [("whole year", w), ("before November", w[w.index < "2025-11-01"])]:
        p = w0["sum"].sum() / w0["size"].sum()
        z = (w["mean"] - p) / np.sqrt(p * (1 - p) / w["size"]) * direction
        print(name, f"| center, {base}:", round(p * 100, 1), "% | worst week:", w.index[z.argmin()].date(),
              "| z =", round(float(z.min()), 1), "| red (z < -3):", int((z < -3).sum()), "of", len(w))
```
<!--output-->
```text
stockouts | center, whole year: 7.2 % | worst week: 2025-12-22 | z = -12.7 | red (z < -3): 6 of 52
stockouts | center, before November: 5.1 % | worst week: 2025-12-22 | z = -16.2 | red (z < -3): 12 of 52
conversion | center, whole year: 4.8 % | worst week: 2025-08-25 | z = -3.4 | red (z < -3): 2 of 53
conversion | center, before November: 4.6 % | worst week: 2025-08-25 | z = -2.9 | red (z < -3): 0 of 53
```

Computing the center value **over the whole year** is a **mistake of method** (6.3.5) when the indicator changes level at the end of the year: the limits are shifted. With only the weeks before November, conversion has **no red week left**: its two alerts came from a center pulled up by the end of the year. Stockouts, on the other hand, have **twelve** instead of six, five of them before November: because a stockout lasts several days, the formula underestimates the noise and the chart raises too many alerts.
