# Chapter 11: ➕ Operations and Supply Chain Analytics — exercises and applications

> 🧭 This workbook chapter goes with supplementary chapter 11 of the book. The **applications** take up, in small steps, the studies of sections 11.1 to 11.3 on the shop's data; the **exercises** (⭐ easy, ⭐⭐ medium, ⭐⭐⭐ hard) ask for calculations by hand, then code; the **solutions** are at the end. The data are **simulated** (fixed seeds), and the whole chapter is **self-contained**: the next cell loads what you need.

```python
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
from scipy import stats
import tools_ch11 as O

deliv, purch, stk, prod = O.load()
print(len(deliv), "deliveries (store pickups excluded) |",
      len(purch), "purchase orders |", len(stk), "stock rows")
```
<!--output-->
```text
18047 deliveries (store pickups excluded) | 1500 purchase orders | 7300 stock rows
```

```python hide
def NUM(k, v, nd=None):
    if nd is not None:
        v = f"{v:,.{nd}f}"
    elif isinstance(v, (int, np.integer)):
        v = f"{int(v):,}"
    print("NUM", k, v)
```

## Applications

### Application 11.1 — Delivery times, percentiles, and the on-time rate (sections 11.1.1 and 11.1.2)

**Goal.** Measure the service provided each year and see how the choice of promise changes the on-time rate.

**Step 1: times per step and per year.**

```python
by_year = deliv.groupby("year")[["preparation", "transit", "total"]].mean().round(2)
by_year["on_time_%"] = (1 - deliv.groupby("year")["late"].mean()).mul(100).round(1)
print(by_year)
```
<!--output-->
```text
      preparation  transit  total  on_time_%
year                                        
2023         1.61     4.12   5.74       72.6
2024         1.62     4.12   5.74       72.9
2025         1.60     4.14   5.74       73.0
```

```python hide
pa = deliv.groupby("year")[["preparation", "transit", "total"]].mean()
th = (1 - deliv.groupby("year")["late"].mean()) * 100
NUM("a11_ot_23", th.loc[2023], 1); NUM("a11_ot_25", th.loc[2025], 1); NUM("a11_tot_23", pa.loc[2023, "total"], 2); NUM("a11_tot_25", pa.loc[2025, "total"], 2)
```
<!--output-->
```text
NUM a11_ot_23 72.6
NUM a11_ot_25 73.0
NUM a11_tot_23 5.74
NUM a11_tot_25 5.74
```

The on-time rate is 72.6% in 2023 and 73.0% in 2025; the mean total time is 5.74 days in all three years: the quality of service is **stable** over three years, not deteriorating.

**Step 2: the on-time rate according to the promise.** For a promise of $p$ days, the on-time rate is the share of orders whose total time is at most $p$.

```python
for promise in (5, 6, 7, 8, 10):
    print("promise of", promise, "days:", round((deliv["total"] <= promise).mean() * 100, 1), "% on time")
```
<!--output-->
```text
promise of 5 days: 47.0 % on time
promise of 6 days: 72.8 % on time
promise of 7 days: 88.9 % on time
promise of 8 days: 96.1 % on time
promise of 10 days: 99.7 % on time
```

**Your turn.** What time should you promise so that 95% of orders arrive on time? (Think of the 95th percentile of the total time.) What is the commercial consequence of a longer promise?

*Hint: the 95th percentile of the total time is 8 days, so promising 8 days keeps at least 95% of deliveries on time (96.1% exactly). A longer promise is more reliable but less attractive; a shorter one is appealing but gets broken. It is a commercial choice informed by the distribution, not a calculation.*

### Application 11.2 — Carriers, delivery mode, and December (sections 11.1.3 and 11.1.4)

**Goal.** Compare carriers with intervals, then **standardize** to neutralize December.

**Step 1: late rates and Wilson intervals.**

```python
for name, g in deliv.groupby("carrier"):
    p, lo, hi = O.wilson(g["late"].sum(), len(g))
    print(name, len(g), round(p * 100, 1), round(lo * 100, 1), round(hi * 100, 1))
```
<!--output-->
```text
Carrier A 8107 16.4 15.6 17.2
Carrier B 6444 27.3 26.2 28.4
Carrier C 3496 51.9 50.3 53.6
```

**Step 2: direct standardization.** We compute each carrier's rate in each month, then weight it by the **monthly distribution of all shipments**: this is the rate each carrier would have if they all had the same calendar.

```python
weights = deliv["month"].value_counts(normalize=True).sort_index()
rate = deliv.pivot_table(index="month", columns="carrier", values="late", aggfunc="mean")
standardized = (rate.mul(weights, axis=0)).sum() * 100
raw = deliv.groupby("carrier")["late"].mean() * 100
print(pd.DataFrame({"raw %": raw.round(1), "standardized %": standardized.round(1)}))
```
<!--output-->
```text
           raw %  standardized %
carrier                         
Carrier A   16.4            16.3
Carrier B   27.3            27.5
Carrier C   51.9            51.8
```

```python hide
for t, k in (("Carrier A", "a"), ("Carrier B", "b"), ("Carrier C", "c")):
    NUM(f"a12_raw_{k}", raw[t], 1); NUM(f"a12_std_{k}", standardized[t], 1)
NUM("a12_gap_max", (raw - standardized).abs().max(), 1)
pm = deliv.pivot_table(index="delivery_mode", columns="carrier", values="late", aggfunc="mean") * 100
for t, k in (("Carrier A", "a"), ("Carrier B", "b"), ("Carrier C", "c")):
    NUM(f"a12_home_{k}", pm.loc["Home delivery", t], 1); NUM(f"a12_pickup_{k}", pm.loc["Pickup point", t], 1)
```
<!--output-->
```text
NUM a12_raw_a 16.4
NUM a12_std_a 16.3
NUM a12_raw_b 27.3
NUM a12_std_b 27.5
NUM a12_raw_c 51.9
NUM a12_std_c 51.8
NUM a12_gap_max 0.2
NUM a12_home_a 11.4
NUM a12_pickup_a 23.5
NUM a12_home_b 20.2
NUM a12_pickup_b 38.0
NUM a12_home_c 42.0
NUM a12_pickup_c 66.9
```

The raw rates (16.4%, 27.3%, 51.9%) and the standardized ones (16.3%, 27.5%, 51.8%) differ by at most 0.2 points: the carriers' calendars are almost the same, so standardization changes practically nothing. It becomes decisive when the calendars differ (exercise 11.4).

**Your turn.** Redo the comparison by **delivery mode** (home delivery or pickup point) instead of month. Does the ranking of the carriers hold?

*Hint: `pivot_table` with `index="delivery_mode"`, as in step 2. The rates are, for home delivery, 11.4% (A), 20.2% (B), and 42.0% (C); for pickup points, 23.5%, 38.0%, and 66.9%. The ranking holds in both modes; and since the split between modes is almost the same for all carriers, the overall comparison was not distorted.*

### Application 11.3 — Damaged parcels, returns, and cost (section 11.1.5)

**Goal.** Put a figure on the damage and test whether late deliveries lead to more returns.

**Step 1: damage by carrier.**

```python
dmg = deliv.groupby("carrier")["damaged"].agg(["sum", "count"])
dmg["rate_%"] = (dmg["sum"] / dmg["count"] * 100).round(2)
print(dmg)
```
<!--output-->
```text
           sum  count  rate_%
carrier                      
Carrier A   72   8107    0.89
Carrier B   93   6444    1.44
Carrier C  147   3496    4.20
```

**Step 2: do late deliveries lead to more returns?** We link each delivery to a possible return and test whether the rates are equal with a chi-square test.

```python
ret = pd.read_csv("data/returns.csv"); lines = pd.read_csv("data/order_lines.csv")
returned = ret.merge(lines[["line_id", "order_id"]], on="line_id")["order_id"].unique()
deliv["returned"] = deliv["order_id"].isin(returned).astype(int)
tab = pd.crosstab(deliv["late"], deliv["returned"])
chi2, p, _, _ = stats.chi2_contingency(tab, correction=False)
print(tab.assign(rate=(tab[1] / tab.sum(axis=1) * 100).round(1)))
print("chi-square p-value:", round(p, 3))
```
<!--output-->
```text
returned      0     1  rate
late                       
0         10757  2387  18.2
1          4022   881  18.0
chi-square p-value: 0.766
```

```python hide
NUM("a13_p", p, 2); NUM("a13_t0", tab.loc[0, 1] / tab.loc[0].sum() * 100, 1); NUM("a13_t1", tab.loc[1, 1] / tab.loc[1].sum() * 100, 1)
```
<!--output-->
```text
NUM a13_p 0.77
NUM a13_t0 18.2
NUM a13_t1 18.0
```

The return rate is 18.2% after an on-time delivery and 18.0% after a late one; the p-value of 0.77 is large: **no detectable difference**. This does not prove that the effect is zero, but with 18,047 deliveries, a large effect would have shown.

**Your turn.** Estimate the annual cost of carrier C's damage if a damaged parcel is assumed to cost \$100. What does the \$100 become if the parcel held a product with an average margin of \$10?

*Hint: about 49 damaged parcels a year for C (147 in three years), or \$4,900 at \$100 per parcel. In terms of margin, the loss is only about \$10 per parcel if the customer is refunded and the product can still be resold; it is much higher if the product is destroyed (its purchase cost is lost too) or has to be replaced. The cost depends on the shop's policy, which must be clarified with the owner.*

### Application 11.4 — Stockouts and reorder point (sections 11.2.2 and 11.2.3)

**Goal.** Compute days of cover, stockouts, and the reorder point for three service levels.

**Step 1: cover and stockouts by product.**

```python
pp = stk.groupby("product_id").agg(d=("demand", "mean"), s=("demand", "std"),
                                   stock=("closing_stock", "mean"), out=("stockout", "mean"))
pp["cover"] = pp["stock"] / pp["d"]
print(pp[["d", "cover", "out"]].describe().loc[["mean", "min", "max"]].round(2))
```
<!--output-->
```text
         d  cover   out
mean  1.54  16.11  0.07
min   1.28  15.14  0.05
max   1.91  17.29  0.10
```

**Step 2: the reconstructed lead time and the reorder point.**

```python
L = O.reconstructed_lead_times(stk)
Lm, Ls = L.mean(), L.std(ddof=1)
results = {}
for level, z in (("90%", 1.2816), ("95%", 1.6449), ("99%", 2.3263)):
    R = np.ceil(pp["d"] * Lm + z * np.sqrt(Lm * pp["s"] ** 2 + pp["d"] ** 2 * Ls ** 2))
    results[level] = float(R.mean().round(1))
current_mean = float(stk.groupby("product_id")["reorder_point"].first().mean())
print(round(Lm, 1), round(Ls, 1), results, "| current:", round(current_mean, 1))
```
<!--output-->
```text
11.1 3.7 {'90%': 27.8, '95%': 30.6, '99%': 36.1} | current: 13.3
```

```python hide
NUM("a14_Lm", Lm, 1); NUM("a14_Ls", Ls, 1); NUM("a14_r90", results["90%"], 1); NUM("a14_r95", results["95%"], 1); NUM("a14_r99", results["99%"], 1)
NUM("a14_cur", stk.groupby("product_id")["reorder_point"].first().mean(), 1); NUM("a14_diff", results["99%"] - results["95%"], 1)
```
<!--output-->
```text
NUM a14_Lm 11.1
NUM a14_Ls 3.7
NUM a14_r90 27.8
NUM a14_r95 30.6
NUM a14_r99 36.1
NUM a14_cur 13.3
NUM a14_diff 5.5
```

The mean lead time is 11.1 days (standard deviation 3.7). The average reorder point would be **27.8**, **30.6**, and **36.1** units for 90%, 95%, and 99% service, against **13.3** today: the current rule is **well below even the 90% level**.

**Your turn.** How many units of safety stock per product does going from 95% to 99% add? Is it proportional to the gain in service?

*Hint: about 5.5 more units per product (36.1 against 30.6) for four points of service, or 1.4 units per point; going from 90% to 95% cost only 2.8 units for five points, or about 0.6 per point. Each additional point costs more than the last: that is the effect of the long tail of the normal distribution.*

### Application 11.5 — Replaying the policy and the economic order quantity (sections 11.2.4 and 11.2.5)

**Goal.** Replay two ordering rules and measure how sensitive the economic order quantity is to the cost assumption.

**Step 1: the replay.** We compare the current rule with the 95% reorder point (`O.replay` replays the demand of 2025 with lead times drawn from the observed ones).

```python
current_rop = stk.groupby("product_id")["reorder_point"].first().to_dict()
sigma = np.sqrt(Lm * pp["s"] ** 2 + pp["d"] ** 2 * Ls ** 2)
R95 = np.ceil(pp["d"] * Lm + 1.6449 * sigma).astype(int).to_dict()
Q = {p: int(pp.loc[p, "d"] * 30) + 5 for p in pp.index}
for name, rule in (("current", current_rop), ("95%", R95)):
    r = O.replay(stk, rule, Q, L, n_rep=10)
    print(name, "| stockouts:", round(r[0] * 100, 1), "% | stock:", round(r[1], 1),
          "days | orders/year:", round(r[2], 1))
```
<!--output-->
```text
current | stockouts: 7.1 % | stock: 16.1 days | orders/year: 9.9
95% | stockouts: 1.4 % | stock: 26.1 days | orders/year: 11.0
```

```python hide
ra = O.replay(stk, current_rop, Q, L, n_rep=10); rb = O.replay(stk, R95, Q, L, n_rep=10)
NUM("a15_out_a", ra[0] * 100, 1); NUM("a15_out_b", rb[0] * 100, 1); NUM("a15_stock_a", ra[1], 1); NUM("a15_stock_b", rb[1], 1)
```
<!--output-->
```text
NUM a15_out_a 7.1
NUM a15_out_b 1.4
NUM a15_stock_a 16.1
NUM a15_stock_b 26.1
```

The current rule gives 7.1% of stockouts for 16.1 days of stock; the 95% rule gives 1.4% for 26.1 days. (The book finds 7.0% and 1.3%: it repeats the replay 20 times, not 10.)

**Step 2: sensitivity of the economic order quantity to the ordering cost.**

```python
unit_cost = prod.set_index("product_id")["purchase_cost"].loc[pp.index]
D = pp["d"] * 365
for S in (10, 25, 50):
    qeoq = np.sqrt(2 * D * S / (0.20 * unit_cost))
    cost = (D / qeoq * S + qeoq / 2 * 0.20 * unit_cost).sum()
    print(f"S = ${S} | mean economic quantity: {qeoq.mean():.0f} units | annual cost: ${cost:,.0f}")
```
<!--output-->
```text
S = $10 | mean economic quantity: 75 units | annual cost: $3,574
S = $25 | mean economic quantity: 119 units | annual cost: $5,651
S = $50 | mean economic quantity: 168 units | annual cost: $7,992
```

**Your turn.** When the cost of an order is multiplied by 5 (from \$10 to \$50), by how much is the economic order quantity multiplied? (Think of the square root.)

*Hint: by $\sqrt{5}\approx 2.2$. The economic order quantity varies as the **square root** of the ordering cost, which makes it not very sensitive to an error on $S$.*

### Application 11.6 — The supplier scorecard (section 11.3)

**Goal.** Build the scorecard with **bootstrap** intervals (no formula) and test the stability of the ranking.

**Step 1: bootstrap interval of the mean gap.** We resample each supplier's orders with replacement.

```python
rng = np.random.default_rng(3)
card = {}
for s, g in purch.groupby("supplier"):
    gaps = g["gap_days"].values
    means = [rng.choice(gaps, len(gaps)).mean() for _ in range(2000)]
    card[s[-1]] = (gaps.mean(), np.percentile(means, 2.5), np.percentile(means, 97.5))
print(pd.DataFrame(card, index=["mean", "low", "high"]).T.round(2))
```
<!--output-->
```text
   mean   low  high
A  0.67  0.25  1.16
B  1.06  0.52  1.64
C  1.08  0.64  1.60
D  1.06  0.55  1.60
E  3.89  3.20  4.59
F  1.29  0.73  1.85
G  0.48  0.09  0.95
H  0.92  0.49  1.36
```

**Step 2: how often does each supplier come first?** At each resampling, we rank the suppliers and count how often each one is first (smallest mean gap).

```python
fr = {s[-1]: g["gap_days"].values for s, g in purch.groupby("supplier")}
winners = [min(fr, key=lambda k: rng.choice(fr[k], len(fr[k])).mean()) for _ in range(2000)]
firsts = pd.Series(winners).value_counts(normalize=True)
print(firsts.round(2).to_dict())
```
<!--output-->
```text
{'G': 0.65, 'A': 0.25, 'H': 0.04, 'B': 0.02, 'D': 0.02, 'C': 0.01, 'F': 0.0}
```

```python hide
NUM("a16_g", firsts.get("G", 0) * 100, 0); NUM("a16_a", firsts.get("A", 0) * 100, 0); NUM("a16_e", firsts.get("E", 0) * 100, 0)
fs = {s[-1]: g["fill_rate"].values for s, g in purch.groupby("supplier")}
psv = pd.Series([max(fs, key=lambda k: rng.choice(fs[k], len(fs[k])).mean()) for _ in range(2000)]).value_counts(normalize=True)
NUM("a16_fill_max", psv.max() * 100, 0); NUM("a16_fill_e", psv.get("E", 0) * 100, 0); NUM("a16_fill_n", len(psv))
```
<!--output-->
```text
NUM a16_g 65
NUM a16_a 25
NUM a16_e 0
NUM a16_fill_max 50
NUM a16_fill_e 0
NUM a16_fill_n 7
```

Supplier G comes first in 65% of the resamplings, A in 25%, and E in 0%: **nobody is "the best" with certainty**; the only sure thing is that E never is.

**Your turn.** Same question with the fill rate instead of the lead-time gap.

*Hint: with the fill rate, first place is shared among 7 suppliers, the most frequent one being first in only 50% of the resamplings (their fill rates differ by only a few tenths of a point), and E is first in 0% of cases: same conclusion, no certain "best" among the seven ordinary suppliers.*

## Exercises

### Exercise 11.1 ⭐ — The on-time rate according to the promise (section 11.1.2)

On the deliveries file, compute the on-time delivery rate if the shop promised 7 days, then 8 days. Compare with the rate observed for 6 days.

### Exercise 11.2 ⭐⭐ — Mean, median, and 90th percentile (section 11.1.2)

Nine deliveries took 4, 5, 5, 5, 6, 6, 6, 7, and 14 days. Compute by hand the mean, the median, and the 90th percentile (by linear interpolation), then check with NumPy. Which one would you write into a service contract?

### Exercise 11.3 ⭐ — A Wilson interval by hand (section 11.1.3)

A carrier is late on 50 shipments out of 200. Compute by hand the 95% Wilson interval of its late rate, then check with `O.wilson`.

### Exercise 11.4 ⭐⭐ — A Simpson's paradox between carriers (section 11.1.4)

Carrier X handles 100 shipments in December (80 late) and 400 in the other months (100 late). Carrier Y handles 400 shipments in December (300 late) and 100 in the other months (20 late). Compute the rates by stratum and the overall rates. Which carrier is better? Standardize with the common distribution (500 shipments in December, 500 in the other months) to conclude.

### Exercise 11.5 ⭐⭐ — Moving carrier C's shipments (section 11.1.5)

If all of carrier C's shipments were given to carrier A, how many damaged parcels and how many late deliveries would be avoided over three years (assuming A's rates do not change)? What limitation do you see in this calculation?

### Exercise 11.6 ⭐ — Cover and turnover by hand (section 11.2.1)

A product sells 2 units a day and the average stock is 36 units. Compute days of cover and turnover. What do they become if demand doubles while the stock does not change?

### Exercise 11.7 ⭐⭐ — A reorder point by hand (section 11.2.3)

A product has a daily demand with mean 2 and standard deviation 1, and a lead time with mean 9 days and standard deviation 2 days. Compute the reorder point for 90% service ($z=1.28$). What does it become if the standard deviation of the lead time is halved?

### Exercise 11.8 ⭐⭐ — The economic order quantity and an error on the cost (section 11.2.5)

A product sells 1,200 units a year; an order costs \$30, holding costs \$3 per unit per year. Compute the economic order quantity. If the ordering cost is actually \$60, by how much does the optimal quantity change, and by how much does the total cost rise if you keep the quantity computed with \$30?

### Exercise 11.9 ⭐⭐ — Two suppliers: is there a difference? (section 11.3)

Supplier X is late on 30 of its 100 orders, supplier Y on 20 of its 100. Are the two rates significantly different? How many orders per supplier would it take to detect this 10-point gap with a power of 80%?

### Exercise 11.10 ⭐⭐⭐ — A multi-criteria score and its sensitivity (section 11.3)

Build for each supplier a score from 0 to 100 based on the rate of orders 3 days late or more, the fill rate, and the standard deviation of the lead time, with weights of your choice (justify them). Vary the weights by ±20 points: which suppliers change rank? What do you recommend to the owner?

## Solutions

### Solution 11.1

```python
for promise in (6, 7, 8):
    print("promise of", promise, "days:", round((deliv["total"] <= promise).mean() * 100, 1), "% on time")
```
<!--output-->
```text
promise of 6 days: 72.8 % on time
promise of 7 days: 88.9 % on time
promise of 8 days: 96.1 % on time
```

```python hide
for p in (6, 7, 8):
    NUM(f"c1_{p}", (deliv["total"] <= p).mean() * 100, 1)
NUM("c1_gain1", (deliv["total"] <= 7).mean() * 100 - (deliv["total"] <= 6).mean() * 100, 1); NUM("c1_gain2", (deliv["total"] <= 8).mean() * 100 - (deliv["total"] <= 7).mean() * 100, 1)
```
<!--output-->
```text
NUM c1_6 72.8
NUM c1_7 88.9
NUM c1_8 96.1
NUM c1_gain1 16.0
NUM c1_gain2 7.2
```

For 6 days, **72.8%**; for 7 days, **88.9%**; for 8 days, **96.1%**. Extending the promise by one day adds 16.0 points of service (computed before rounding), and a second day only 7.2 more: the further we go into the tail of the distribution, the fewer orders there are to win back, and the gain **shrinks**.

### Solution 11.2

By hand: sum $=4+5+5+5+6+6+6+7+14=58$, mean $58/9\approx6.44$; median (5th value in order) $=6$; position of the 90th percentile $=0.9\times(9-1)=7.2$ steps after the first value, that is, between the 8th value (7) and the 9th (14): $7+0.2\times7=8.4$.

```python
d = np.array([4, 5, 5, 5, 6, 6, 6, 7, 14])
print(round(d.mean(), 2), np.median(d), round(np.percentile(d, 90), 1))
```
<!--output-->
```text
6.44 6.0 8.4
```

Write a **percentile** into the contract (for example the 90th: 8.4 days, that is, "nine orders out of ten in 9 days or less"), not the mean, which the 14-day delivery pulls upward. With only nine deliveries, though, this percentile rests on the last two values alone: a real contract needs a much longer history.

### Solution 11.3

By hand, with $p=0.25$, $n=200$, $z=1.96$, the center is

$$\frac{0.25+1.96^2/400}{1+1.96^2/200}=\frac{0.25+0.0096}{1.0192}\approx0.2547,$$

and the half-width is

$$\frac{1.96\sqrt{0.25\times0.75/200+1.96^2/(4\times200^2)}}{1.0192}\approx0.0596.$$

The interval therefore runs from about 19.5% to 31.4%.

```python
p, lo, hi = O.wilson(50, 200)
print(round(p * 100, 1), round(lo * 100, 1), round(hi * 100, 1))
```
<!--output-->
```text
25.0 19.5 31.4
```

### Solution 11.4

```python
x = {"Dec": (100, 80), "other": (400, 100)}           # (shipments, late)
y = {"Dec": (400, 300), "other": (100, 20)}
for name, t in (("X", x), ("Y", y)):
    n = sum(v[0] for v in t.values()); k = sum(v[1] for v in t.values())
    by_stratum = {s: round(v[1] / v[0] * 100) for s, v in t.items()}
    std = 0.5 * t["Dec"][1] / t["Dec"][0] + 0.5 * t["other"][1] / t["other"][0]
    print(name, by_stratum, "overall:", round(k / n * 100), "% | standardized:", round(std * 100, 1), "%")
```
<!--output-->
```text
X {'Dec': 80, 'other': 25} overall: 36 % | standardized: 52.5 %
Y {'Dec': 75, 'other': 20} overall: 64 % | standardized: 47.5 %
```

```python hide
tx = lambda t: (sum(v[1] for v in t.values()) / sum(v[0] for v in t.values()) * 100, (0.5 * t["Dec"][1] / t["Dec"][0] + 0.5 * t["other"][1] / t["other"][0]) * 100)
NUM("c4_gx", tx(x)[0], 0); NUM("c4_gy", tx(y)[0], 0); NUM("c4_sx", tx(x)[1], 1); NUM("c4_sy", tx(y)[1], 1)
```
<!--output-->
```text
NUM c4_gx 36
NUM c4_gy 64
NUM c4_sx 52.5
NUM c4_sy 47.5
```

By stratum, X is **worse** than Y (80% late against 75% in December, 25% against 20% in the other months). Yet overall, X looks **much better** (36% against 64%): this is a Simpson's paradox, because Y mostly handled the shipments of December, a difficult month. Standardized on the same distribution, X is at 52.5% and Y at 47.5%: **Y is the better carrier**, and the overall ranking was misleading.

### Solution 11.5

```python
n_c = int((deliv["carrier"] == "Carrier C").sum())
a = deliv[deliv["carrier"] == "Carrier A"]; c = deliv[deliv["carrier"] == "Carrier C"]
damaged = c["damaged"].sum() - n_c * a["damaged"].mean()
late = c["late"].sum() - n_c * a["late"].mean()
print(n_c, round(damaged), round(late))
```
<!--output-->
```text
3496 116 1243
```

```python hide
NUM("c5_n", n_c); NUM("c5_dmg", damaged, 0); NUM("c5_late", late, 0)
```
<!--output-->
```text
NUM c5_n 3,496
NUM c5_dmg 116
NUM c5_late 1,243
```

On carrier C's 3,496 shipments, about **116 damaged parcels** and **1,243 late deliveries** would be avoided. Limitations: carrier A **may not have the capacity** to absorb this volume (its performance could drop); its rates are measured on its current shipments, which may differ from C's; and A's price may be higher: the **full cost** (transport, damage, service) would have to be compared.

### Solution 11.6

Cover $=36/2=18$ days; turnover $=365/18\approx20.3$ times a year. If demand doubles while the stock does not change, cover falls to $36/4=9$ days and turnover rises to about 40.6: the stock is "more efficient", but **far more exposed to a stockout**, since it lasts half as long.

### Solution 11.7

By hand: $\sigma_{DL}=\sqrt{9\times1^2+2^2\times2^2}=\sqrt{9+16}=5$; safety stock $=1.28\times5=6.4$; demand during the lead time $=2\times9=18$; $R=18+6.4=24.4$, or 25 units. With $\sigma_L=1$: $\sigma_{DL}=\sqrt{9+4}\approx3.61$, safety stock $\approx4.6$, $R\approx22.6$, or 23 units.

```python
for sL in (2, 1):
    s = np.sqrt(9 * 1 + 2 ** 2 * sL ** 2)
    print(sL, round(s, 2), round(1.28 * s, 1), round(18 + 1.28 * s, 1))
```
<!--output-->
```text
2 5.0 6.4 24.4
1 3.61 4.6 22.6
```

Halving the uncertainty on the **lead time** reduces the safety stock from $6.4$ to $4.6$, or about 28%: a supplier's lack of reliability is paid for in stock.

### Solution 11.8

By hand: $Q^{*}=\sqrt{2\times1200\times30/3}=\sqrt{24{,}000}\approx155$. With $S=60$: $Q^{*}=\sqrt{2\times1200\times60/3}=\sqrt{48{,}000}\approx219$, that is, $\sqrt2$ times more. Keeping $Q=155$ when the optimum is 219 costs

$$\frac{1200}{155}\times60+\frac{155}{2}\times3\approx 464.5+232.5=697\text{ dollars},$$

against $\sqrt{2\times1200\times60\times3}\approx657$ dollars at the optimum: only **6% more**, even though the true ordering cost is twice the one used in the calculation.

```python
f = lambda q, S: 1200 / q * S + q / 2 * 3
q30, q60 = np.sqrt(2 * 1200 * 30 / 3), np.sqrt(2 * 1200 * 60 / 3)
print(round(q30, 1), round(q60, 1), round(f(155, 60)), round(f(q60, 60)))
```
<!--output-->
```text
154.9 219.1 697 657
```

### Solution 11.9

```python
from statsmodels.stats.proportion import proportions_ztest, proportion_confint, proportion_effectsize
from statsmodels.stats.power import NormalIndPower
z, pv = proportions_ztest([30, 20], [100, 100])
size = NormalIndPower().solve_power(proportion_effectsize(0.30, 0.20), power=0.8, alpha=0.05)
print("z =", round(z, 2), "| p-value =", round(pv, 3), "| orders per supplier:", round(size))
for k in (30, 20):
    print(k, "late out of 100:", [round(v, 3) for v in proportion_confint(k, 100, method="wilson")])
```
<!--output-->
```text
z = 1.63 | p-value = 0.102 | orders per supplier: 292
30 late out of 100: [0.219, 0.396]
20 late out of 100: [0.133, 0.289]
```

```python hide
NUM("c9_z", z, 2); NUM("c9_p", pv, 3); NUM("c9_n", size, 0)
```
<!--output-->
```text
NUM c9_z 1.63
NUM c9_p 0.102
NUM c9_n 292
```

The statistic is 1.63 and the p-value 0.102: **not significant** at the 5% level. This does not show that the suppliers are equal, only that these data cannot settle the question. It would take about **292 orders per supplier** to detect a 10-point gap with 80% power: three times what we have. The moral: with a hundred orders each, you usually cannot separate two suppliers that differ by ten points.

### Solution 11.10

As an example, we start from 40/40/20 (punctuality and quantity first, because they are what empties the shelves; regularity as a complement), then move the weights.

```python
purch["late_3d"] = (purch["gap_days"] >= 3).astype(int)
by_s = purch.groupby("supplier")
crit = pd.DataFrame({"late": by_s["late_3d"].mean(), "fill": by_s["fill_rate"].mean(),
                     "reg": by_s["actual_days"].std()})
scaled = (crit - crit.min()) / (crit.max() - crit.min())
norm = scaled.assign(late=1 - scaled["late"], reg=1 - scaled["reg"])      # 1 = best, 0 = worst
ranks = {}
for w in ((0.4, 0.4, 0.2), (0.6, 0.2, 0.2), (0.2, 0.6, 0.2), (0.2, 0.2, 0.6)):
    score = (norm @ pd.Series(w, index=norm.columns) * 100).round(0)
    ranks[str(w)] = score.rank(ascending=False).astype(int)               # ties share a rank
print(pd.DataFrame(ranks).T.rename(columns=lambda s: s[-1]))
```
<!--output-->
```text
supplier         A  B  C  D  E  F  G  H
(0.4, 0.4, 0.2)  3  5  4  7  8  5  1  2
(0.6, 0.2, 0.2)  4  4  4  7  8  6  1  2
(0.2, 0.6, 0.2)  3  6  5  7  8  4  1  2
(0.2, 0.2, 0.6)  3  6  4  7  8  4  1  2
```

```python hide
tab = pd.DataFrame(ranks)
NUM("c10_e_min", int(tab.loc["Supplier E"].min())); NUM("c10_e_max", int(tab.loc["Supplier E"].max()))
NUM("c10_var_max", int((tab.max(axis=1) - tab.min(axis=1)).drop("Supplier E").max()))
```
<!--output-->
```text
NUM c10_e_min 8
NUM c10_e_max 8
NUM c10_var_max 2
```

Supplier E is at rank 8 whatever the weights: it is **always last**. Among the others, the same supplier can move by **2 ranks** depending on the weights (and the standard deviation of the actual lead time also mixes in the promised times: computed on the gap, regularity would give yet other ranks, section 11.3.4). Recommendation: **treat E separately** (an improvement plan or a replacement; in the meantime, an adapted safety stock, section 11.2.3), and do not invent a ranking among the other seven, whose differences are within the noise; if the owner wants a score, give it to her with the weights **she** chooses, and publish the intervals.
