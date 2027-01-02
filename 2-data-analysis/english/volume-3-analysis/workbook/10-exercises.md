# Chapter 10: ➕ Marketing and Web Analytics — exercises and applications

> 🧭 This workbook chapter extends chapter 10 of the book. The **applications** are done at the computer, in small steps; the **exercises** (⭐ easy, ⭐⭐ medium, ⭐⭐⭐ hard) have solutions at the end. The data are **simulated**; the multi-touch journeys, the control group, the tool view, and the duplicate events are **made up** by `build/tools_ch10.py` and flagged as such. Google Analytics is not run.

A first cell loads the libraries and the data; the others reuse the names it defines.

```python
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch10 as O

s, camp, orders, lines, prod = O.load()
m = O.order_margins(orders, lines, prod)
w = s[s["order_id"].notna()].merge(m, on="order_id")
print(f"{len(s):,} sessions | {int(s['ordered'].sum()):,} orders | {len(camp)} campaign rows")
```
<!--output-->
```text
127,022 sessions | 6,078 orders | 36 campaign rows
```

## Applications

### Application 10.1 — Conversion by source, with its uncertainty (section 10.1.2)

**Goal.** Compute the conversion rate of each source and say which differences are reliable.

**Step 1: the table.**

```python
g = s.groupby("source").agg(sessions=("ordered", "size"), orders=("ordered", "sum"))
g["conversion_%"] = (g["orders"] / g["sessions"] * 100).round(2)
ci = [O.wilson(k, n) for k, n in zip(g["orders"], g["sessions"])]
g["ci_low_%"], g["ci_high_%"] = [round(a * 100, 2) for a, b in ci], [round(b * 100, 2) for a, b in ci]
print(g.sort_values("conversion_%").to_string())
```
<!--output-->
```text
          sessions  orders  conversion_%  ci_low_%  ci_high_%
source                                                       
social       15243     329          2.16      1.94       2.40
paid         17783     535          3.01      2.77       3.27
referral      6351     239          3.76      3.32       4.26
organic      43187    1736          4.02      3.84       4.21
direct       35566    2467          6.94      6.68       7.21
email         8892     772          8.68      8.11       9.29
```

**Step 2: can two sources be told apart?** Two overlapping intervals do not prove equality, but the absence of any overlap is a clear sign. Compare paid with organic, then referral with organic, using a test of two proportions.

```python
from statsmodels.stats.proportion import proportions_ztest
for a, b in [("paid", "organic"), ("referral", "organic")]:
    ka, na, kb, nb = g.loc[a, "orders"], g.loc[a, "sessions"], g.loc[b, "orders"], g.loc[b, "sessions"]
    z, p = proportions_ztest([ka, kb], [na, nb])
    print(f"{a} against {b}: difference {(ka / na - kb / nb) * 100:+.2f} point | z = {z:.2f} | p = {p:.4f}")
```
<!--output-->
```text
paid against organic: difference -1.01 point | z = -5.99 | p = 0.0000
referral against organic: difference -0.26 point | z = -0.98 | p = 0.3292
```

**Reading the result.** Paid converts 1.01 points less than organic: the difference is **highly significant**. Referral (3.76%) and organic (4.02%) have overlapping intervals, and the test gives a difference of −0.26 point with a p-value of about 0.33: we **cannot** say that they differ.

**Your turn.** Add the comparison of email with direct. What do you conclude, and what size of difference would a test have detected with 6,351 sessions?

### Application 10.2 — The funnel by device (section 10.1.3)

**Goal.** Find the step where we lose the most, according to the device.

```python
f = s.groupby("device")[["add_to_cart", "checkout_started", "ordered"]].sum()
f["sessions"] = s.groupby("device").size()
tab = pd.DataFrame({"cart_%": f["add_to_cart"] / f["sessions"] * 100,
                    "checkout_%": f["checkout_started"] / f["add_to_cart"] * 100,
                    "order_%": f["ordered"] / f["checkout_started"] * 100,
                    "conversion_%": f["ordered"] / f["sessions"] * 100}).round(2)
print(tab.to_string())
```
<!--output-->
```text
         cart_%  checkout_%  order_%  conversion_%
device                                            
desktop   14.11       57.37    58.41          4.73
mobile    14.35       57.17    58.69          4.81
tablet    14.35       56.01    60.23          4.84
```

**Reading the result.** The three devices have similar pass-through rates, and an overall conversion rate from 4.73% to 4.84%: in these data, **no step is specific to a device**. On a real website, a large gap at checkout on mobile would be the first lead to work on.

**Your turn.** Build the same table by `new_visitor`, then by source **and** device (six sources, three devices). How many cells have fewer than 500 sessions, and how does that change the reading?

### Application 10.3 — Profitability of the sources that cost money (sections 10.2.2 and 10.2.3)

**Goal.** Compute the ROAS, the ROI, the cost per order, and the customer acquisition cost.

**Step 1: spend and margin.**

```python
spend = camp.groupby("source")["spend"].sum()
g2 = w.groupby("source").agg(orders=("revenue", "size"), revenue=("revenue", "sum"),
                             margin=("margin", "sum"), new=("first_order", "sum"))
r = pd.DataFrame({"spend": spend}).join(g2)
r["cost_per_order"] = r["spend"] / r["orders"]
r["roas"] = r["revenue"] / r["spend"]                      # revenue before tax
r["roi_%"] = (r["margin"] - r["spend"]) / r["spend"] * 100
r["cac"] = r["spend"] / r["new"]
print(r[["spend", "orders", "cost_per_order", "roas", "roi_%", "new", "cac"]].round(2).to_string())
```
<!--output-->
```text
           spend  orders  cost_per_order  roas   roi_%  new      cac
source                                                              
email    8239.76     772           10.67  7.51  180.23   42   196.18
paid    42374.19     535           79.20  1.04  -60.69   32  1324.19
social  22528.77     329           68.48  1.28  -50.69   23   979.51
```

**Step 2: the value of a customer.** We compare the CAC with the margin that a customer generates over two years: for the customers who signed up between January and September 2023, we add up the margin of their orders in the 730 days after signing up.

```python
cust = pd.read_csv(os.path.join(O.D, "customers.csv"), parse_dates=["signup_date"])
nv = cust[(cust["signup_date"] >= "2023-01-01") & (cust["signup_date"] < "2023-10-01")]
mm = m.merge(nv[["customer_id", "signup_date"]], on="customer_id")
mm = mm[mm["order_date"] < mm["signup_date"] + pd.Timedelta(days=730)]
value = round(mm["margin"].sum() / len(nv), 1)
print(len(nv), "customers | margin over 24 months per customer: $" + str(value),
      "| orders per customer:", round(len(mm) / len(nv), 2))
```
<!--output-->
```text
515 customers | margin over 24 months per customer: $149.1 | orders per customer: 4.9
```

**Reading the result.** A customer who signed up in 2023 brought in on average **\$149.1 of margin** in 730 days, with 4.9 orders. The CAC of email (\$196) is one third higher; that of paid advertising (\$1,324) and of social media (\$980) is **six to nine times** the value of the customer. But only 345 orders are first orders: the CAC charges all the spend to new customers, which inflates it. Neither the CAC nor the cost per order (\$79) says what the advertising **caused**: **only a test** can.

**Your turn.** Recompute the ROI of paid advertising **month by month**. In which months is it least bad? Does this result come from the spend, the season, or chance?

### Application 10.4 — Attribution and control group (sections 10.2.5 and 10.2.6)

**Goal.** See how the attribution model moves the credit around, then measure what is incremental, with its uncertainty.

**Step 1: compare four models** on 4,000 **made-up** journeys.

```python
journeys = O.made_up_journeys(4000)
cred = pd.DataFrame({mo: O.attribution(journeys, mo) for mo in ["last click", "first click", "linear",
                                                                "U-shaped"]}).mul(100).round(1)
print(cred.loc[["direct", "email", "organic", "paid", "social", "referral"]].to_string())
```
<!--output-->
```text
          last click  first click  linear  U-shaped
direct          40.8         16.6    26.5      27.7
email           24.6         11.6    19.0      18.5
organic         17.8         25.5    22.6      22.0
paid             9.6         21.0    14.8      15.1
social           3.8         20.8    12.9      12.6
referral         3.4          4.6     4.3       4.1
```

**Step 2: the incremental effect with its interval.** In the made-up test, the difference between the purchase rates of the exposed and control groups is a difference of proportions; its uncertainty is computed as in chapter 2.

```python
t = O.holdout_test()
exp, ctl = t[t["exposed"] == 1]["purchase"], t[t["exposed"] == 0]["purchase"]
p1, p0 = exp.mean(), ctl.mean()
se = np.sqrt(p1 * (1 - p1) / len(exp) + p0 * (1 - p0) / len(ctl))
lo, hi = p1 - p0 - 1.96 * se, p1 - p0 + 1.96 * se
print(f"difference: {(p1 - p0) * 100:.2f} point | 95% interval: from {lo * 100:.2f} to {hi * 100:.2f} point")
print("estimated incremental purchases:", round((p1 - p0) * len(exp)), "| interval:",
      round(lo * len(exp)), "to", round(hi * len(exp)))
```
<!--output-->
```text
difference: 0.36 point | 95% interval: from 0.02 to 0.70 point
estimated incremental purchases: 174 | interval: 10 to 338
```

**Reading the result.** The 0.36-point difference has an interval from **0.02 to 0.70 point** (from 10 to 338 incremental purchases): it barely excludes zero, and it is **very wide**. Last click attributed 683 of them. Even the upper bound of the interval (338 purchases) remains far below.

**Your turn.** How large would the test have to be to halve the interval? (The standard error decreases as $1/\sqrt n$: to halve it, we need four times as many people **in each group**; enlarging the control group alone is hardly enough.)

### Application 10.5 — Reconciling a web analytics tool (section 10.3)

**Goal.** Measure a tool's coverage, then correct a ROAS with the right adjustment.

```python
view = O.tool_view(s)
db_site = orders[(orders["channel"] == "Website") & (orders["order_date"] >= "2025-01-01")]
coverage = view["ordered"].sum() / len(db_site)
print(f"website orders in the database: {len(db_site):,} "
      f"| seen by the tool: {int(view['ordered'].sum()):,} | coverage: {coverage * 100:.1f}%")
by_source = (view.groupby("source")["ordered"].sum() / s.groupby("source")["ordered"].sum() * 100).round(1)
print("coverage by source (%):", by_source.to_dict())
```
<!--output-->
```text
website orders in the database: 6,078 | seen by the tool: 4,821 | coverage: 79.3%
coverage by source (%): {'direct': 84.5, 'email': 95.3, 'organic': 76.1, 'paid': 61.7, 'referral': 66.1, 'social': 58.4}
```

**One overall adjustment, or one per source?** If we divide the orders seen by the **overall** coverage, we correct on average but not by source.

```python
spend = camp.groupby("source")["spend"].sum()
wv = view[view["order_id"].notna()].merge(m, on="order_id")
rev_seen = wv.groupby("source")["revenue"].sum()
actual = w.groupby("source")["revenue"].sum()
tab = pd.DataFrame({"actual_roas": actual / spend, "tool_roas": rev_seen / spend,
                    "roas_overall_adj": rev_seen / coverage / spend}).dropna().round(2)
print(tab.loc[["email", "social", "paid"]].to_string())
```
<!--output-->
```text
        actual_roas  tool_roas  roas_overall_adj
source                                          
email          7.51       7.14              9.01
social         1.28       0.74              0.93
paid           1.04       0.65              0.82
```

**Reading the result.** The overall adjustment gives a ROAS of **0.82** for paid advertising, for a true value of **1.04**, and of **0.93** for social media against **1.28**: we **reduce** the error, but the gap is still 21 to 27%, because coverage is not the same everywhere (about 62% for paid, 58% for social, and 95% for email in this made-up view); email, for its part, is **overestimated** (9.01 against 7.51). To correct source by source, we would need to know the coverage of each: we have it only if we can compare with an independent reference.

**Your turn.** What would the "corrected" ROAS be if we knew the coverage by source? What are the three ROAS values then?

## Exercises

### Exercise 10.1 ⭐ — A conversion rate and its interval, by hand (section 10.1.2)

A source has 2,000 sessions and 90 orders. Compute the conversion rate, the standard error, and the 95% confidence interval (normal approximation).

### Exercise 10.2 ⭐ — Reading a funnel (section 10.1.3)

Out of 10,000 sessions, 1,200 add to the cart, 600 start the checkout, and 400 order. Compute the pass-through rates and the overall conversion rate, and say where the most massive loss and the most actionable loss are.

### Exercise 10.3 ⭐⭐ — Two sources, a real difference? (section 10.1.2)

Source A: 40 orders out of 1,000 sessions. Source B: 50 orders out of 1,000 sessions. Is the 1-point difference significant at the 5% level? Same question with ten times as many sessions (400 against 500 orders). What can we conclude?

### Exercise 10.4 ⭐⭐ — The mix effect (section 10.1.5)

The website has 100,000 sessions and 5,000 orders. We add 10,000 sessions from a source that converts at 2%. Compute the new overall conversion rate and the number of orders added. Is the campaign "bad"?

### Exercise 10.5 ⭐ — ROAS and ROI (section 10.2.2)

We spend \$2,000 and attribute \$5,000 of revenue before tax to it, with a gross margin of 38% of revenue before tax. Compute the ROAS, the margin generated, and the ROI, and say whether the channel is profitable.

### Exercise 10.6 ⭐⭐ — The break-even ROAS (section 10.2.2)

Compute the minimum ROAS (before tax) needed to cover an advertising spend when the gross margin is 30%, 38%, and 45% of revenue before tax. Why can a ROAS of 2.5 be profitable for one product and ruinous for another?

### Exercise 10.7 ⭐⭐ — CAC and payback period (section 10.2.3)

We spend \$4,000 to acquire 25 new customers. A customer generates \$20 of gross margin on the first order and \$50 more on average over the next two years. Compute the CAC and the ratio of customer value to CAC, and say whether the acquisition is profitable with or without the later orders.

### Exercise 10.8 ⭐⭐⭐ — Attribution by hand (section 10.2.5)

Three purchase journeys: (social, organic, direct), (paid, email), (direct). Compute the credit of each source under last click, first click, and the linear model. Which source gains or loses the most depending on the model?

### Exercise 10.9 ⭐⭐ — A tool's coverage (section 10.3.4)

A tool sees 4,821 orders when the database has 6,078 for the website. Compute the coverage. If the tool reports \$90,000 of revenue, what estimate would you give of the actual revenue, and what assumption are you making?

### Exercise 10.10 ⭐⭐⭐ — Duplicate events (section 10.3.5)

A tool receives 6,262 "purchase" events for 6,078 distinct orders, with an average amount of \$100. By how much is the tool's revenue inflated? How can it be corrected, and what happens if the duplicates do not concern the same amounts as the other orders?

## Solutions

### Solution 10.1

Rate $p=90/2{,}000=4.5\%$; standard error $\sqrt{p(1-p)/n}=\sqrt{0.045\times0.955/2{,}000}\approx0.0046$; interval $4.5\%\pm1.96\times0.46\%$, that is, from **3.6% to 5.4%**.

```python
p, n = 90 / 2000, 2000
se = np.sqrt(p * (1 - p) / n)
print(round(p * 100, 2), round(se * 100, 3), round((p - 1.96 * se) * 100, 2), round((p + 1.96 * se) * 100, 2))
```
<!--output-->
```text
4.5 0.464 3.59 5.41
```

### Solution 10.2

Pass-through rates: $1{,}200/10{,}000=12\%$; $600/1{,}200=50\%$; $400/600\approx66.7\%$; overall conversion $400/10{,}000=4\%$. The most **massive** loss is the first one (88% of sessions add nothing); the most **actionable** is often the last: a third of those who start to pay stop.

### Solution 10.3

With 1,000 sessions: $p_A=4\%$, $p_B=5\%$, pooled proportion $4.5\%$. Standard error:

$$\sqrt{0.045\times0.955\times(2/1{,}000)}\approx0.0093.$$

So $z\approx1.08$ in absolute value, $p\approx0.28$: **not significant**. With ten times as many sessions, the standard error is divided by $\sqrt{10}$, $z\approx3.4$, and $p<0.001$: **highly significant**.

```python
from statsmodels.stats.proportion import proportions_ztest
for k, n in [([40, 50], [1000, 1000]), ([400, 500], [10000, 10000])]:
    z, p = proportions_ztest(k, n)
    print(f"z = {z:.2f}, p = {p:.4f}")
```
<!--output-->
```text
z = -1.08, p = 0.2807
z = -3.41, p = 0.0006
```

The same one-point difference is compatible with chance on 1,000 sessions and no longer is on 10,000. "Not significant" does not mean "no difference": **the sample size decides what we can conclude**.

### Solution 10.4

Orders added: $10{,}000\times2\%=200$. New conversion rate: $(5{,}000+200)/110{,}000\approx4.73\%$, against 5.00% before. The overall conversion rate **falls** by 0.27 point while orders **increase** by 200: the campaign is not "bad", it is less good than the average; its profitability is judged on its cost and its margin (section 10.2).

```python
print(round(5200 / 110000 * 100, 2), 10000 * 0.02)
```
<!--output-->
```text
4.73 200.0
```

### Solution 10.5

ROAS $=5{,}000/2{,}000=2.5$. Margin $=0.38\times5{,}000=1{,}900$ dollars. ROI $=(1{,}900-2{,}000)/2{,}000=-5\%$: the channel **loses** \$100. A ROAS of 2.5 looks good but does not cover the spend: the break-even ROAS is $1/0.38\approx2.63$.

### Solution 10.6

Break-even ROAS $=1/\text{margin rate}$: $1/0.30\approx3.33$; $1/0.38\approx2.63$; $1/0.45\approx2.22$. A ROAS of 2.5 is profitable for a product with a 45% margin (above 2.22), not enough for a product at 38% (break-even 2.63), and ruinous for a product at 30% (break-even 3.33).

```python
print([round(1 / x, 2) for x in (0.30, 0.38, 0.45)])
```
<!--output-->
```text
[3.33, 2.63, 2.22]
```

### Solution 10.7

CAC $=4{,}000/25=160$ dollars. Customer value: \$20 on the first order, \$70 in total over two years. Value/CAC ratio: $70/160\approx0.44$, so the acquisition **does not pay for itself**, even with the later orders (the payback period exceeds the two years observed); on the first order alone, the ratio is $20/160=0.125$. We would need a customer who brings in more than \$160 of margin over a lifetime, or a lower acquisition cost.

### Solution 10.8

Last click: direct 2 (journeys 1 and 3), email 1; social, organic, paid 0. First click: social 1, paid 1, direct 1; organic, email 0. Linear: journey 1 gives one third each to social, organic, and direct; journey 2 gives ½ to paid and ½ to email; journey 3 gives 1 to direct; totals: direct $1.33$, social $0.33$, organic $0.33$, paid $0.5$, email $0.5$. **Direct** gains the most with last click (2 out of 3) and the least with first click (1 out of 3); **social** and **paid** go from 0 to 1 depending on whether we look at the end or the beginning.

```python
journeys = [["social", "organic", "direct"], ["paid", "email"], ["direct"]]
for mo in ["last click", "first click", "linear"]:
    print(mo, {k: round(v * 3, 2) for k, v in O.attribution(journeys, mo).items() if v > 0})
```
<!--output-->
```text
last click {'direct': 2.0, 'email': 1.0}
first click {'direct': 1.0, 'paid': 1.0, 'social': 1.0}
linear {'direct': 1.33, 'organic': 0.33, 'paid': 0.5, 'email': 0.5, 'social': 0.33}
```

### Solution 10.9

Coverage $=4{,}821/6{,}078\approx79.3\%$. Estimate of the actual revenue: $90{,}000/0.793\approx113{,}500$ dollars, **assuming** that the orders not seen have the same average amount as the orders seen and that coverage is the same for all sources (an assumption that is false in our made-up view, where it varies from 55% to 95% depending on the source). The number is therefore a **rough estimate**, not an exact adjustment.

```python
print(round(4821 / 6078 * 100, 1), round(90000 / (4821 / 6078)))
```
<!--output-->
```text
79.3 113466
```

### Solution 10.10

The surplus of events is $6{,}262-6{,}078=184$ purchases, or 3.0%. If each event is worth \$100, the tool's revenue is inflated by **\$18,400** (3.0%). We correct it by **removing duplicates** on the order identifier, present in the event. If the duplicates concern orders of a different amount from the average (for example larger orders, because people with large carts reload the confirmation page more often), the inflation of revenue is **not** 3%: it may be higher or lower than the surplus in number. One more reason to remove duplicates by identifier rather than correct with a coefficient.

```python
ev = O.duplicate_events(s)
extra = len(ev) - ev["order_id"].nunique()
print(extra, extra * 100, round((len(ev) / ev["order_id"].nunique() - 1) * 100, 1))
```
<!--output-->
```text
184 18400 3.0
```
