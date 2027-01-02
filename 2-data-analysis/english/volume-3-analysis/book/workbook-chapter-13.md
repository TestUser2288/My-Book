# Chapter 13: ➕ Sensitivity Analysis, Simulation, and Scenarios — exercises and applications

> 🧭 This workbook chapter extends chapter 13 of the book (supplementary). It contains **six guided applications** (the shop's income model, from its construction to the scenarios), then **ten exercises** ⭐ to ⭐⭐⭐, all with solutions. The data are **simulated** (the 20% sales tax is an example rate). The applications use the functions of `build/tools_ch13.py` (`calibrate`, `income`, `draws`...): read them, they are short.

```python
import sys, os, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
from scipy.optimize import brentq
import tools_ch13 as O

T = O.load()                       # monthly accounts, orders, sessions, returns, deliveries...
b = O.calibrate(T)                 # baseline parameters of 2025
# the model: income after returns, in $, for given changes in the parameters
R = lambda **k: O.income(b, **k)
base = R()
print("baseline operating income (2025, after returns):", round(base), "dollars")
```
<!--output-->
```text
baseline operating income (2025, after returns): 8501 dollars
```

## Applications

### Application 13.1 — Building and checking the model (sections 13.1.1 and 13.1.2 of the book)

**Goal.** Redo a simplified version of the model by hand, compare it with the accounts, then add the returns.

**Step 1: the baseline parameters.** We start from the 2025 figures: sessions, conversions, order values, purchase cost, staff.

```python
for k in ["sessions_paid", "sessions_other", "conv_paid", "conv_other", "order_web", "n_shop",
          "order_shop",
          "n_soc", "order_soc", "unit_cost", "staff_fixed", "staff_var", "cost_per_parcel"]:
    print(f"{k:16s}", round(b[k], 4) if b[k] < 10 else round(b[k], 1))
```
<!--output-->
```text
sessions_paid    33026
sessions_other   93996
conv_paid        0.0262
conv_other       0.0555
order_web        101.6
n_shop           5442
order_shop       103.1
n_soc            1426
order_soc        102.4
unit_cost        19.1
staff_fixed      92603.8
staff_var        0.0439
cost_per_parcel  4.2001
```

**Step 2: revenue through the chain.** Website orders = sessions × conversion; revenue with tax = Σ orders × order value. We compare it with the revenue of the 2025 orders.

```python
n_web = b["sessions_paid"] * b["conv_paid"] + b["sessions_other"] * b["conv_other"]
rev_tax = n_web * b["order_web"] + b["n_shop"] * b["order_shop"] + b["n_soc"] * b["order_soc"]
print("website orders:", round(n_web), "(observed:", b["n_web"], ")")
print("revenue with tax, model:", round(rev_tax), "| revenue with tax, measured:",
      round(b["revenue_with_tax"]))
```
<!--output-->
```text
website orders: 6078 (observed: 6078 )
revenue with tax, model: 1324764 | revenue with tax, measured: 1324764
```

**Step 3: from revenue to operating income, without returns.** Complete the formula with the purchases (items × unit cost), staff, delivery, bank fees, marketing, and fixed costs, then compare with the operating income in the accounts.

```python
d = O.income(b, detail=True)
print("income before returns (model):", round(d["income_before_returns"]), "| accounts:",
      round(b["accounts_income"]))
stock = T["accounts"].loc[T["accounts"]["month"].str.startswith("2025"), "stock_change"].sum()
print("gap:", round(d["income_before_returns"] - b["accounts_income"]), "| stock change:", round(stock))
```
<!--output-->
```text
income before returns (model): 41769 | accounts: 39879
gap: 1890 | stock change: -1888
```

**Step 4: adding the returns.** The net cost is the refund before tax minus the purchase cost recovered on the items put back on sale (85%).

```python
print("refunds with tax (share of revenue):", round(b["refund_share"] * 100, 2), "%")
print("net cost of returns:", round(d["returns_cost"]), "| income after returns:", round(d["income"]))
```
<!--output-->
```text
refunds with tax (share of revenue): 6.38 %
net cost of returns: 33268 | income after returns: 8501
```

**Your turn.** Change the share of items put back on sale (`O.SHARE_BACK_IN_STOCK`, 85% by default) to 60%, then to 100%. What is the baseline income in each case? What does this gap teach you about the reliability of a model that depends on an unmeasured assumption?

### Application 13.2 — Tornado and threshold elasticity (sections 13.1.3 and 13.1.4 of the book)

**Goal.** Rank the parameters by their effect, first with uniform ranges, then with realistic ones; find the threshold elasticity.

**Step 1: the tornado.**

```python
tor, _ = O.tornado(b, O.UNIFORM_RANGES)
print(tor[["label", "low_effect", "high_effect"]].round(0).to_string(index=False))
```
<!--output-->
```text
                            label  low_effect  high_effect
                    Selling price    -33176.0      29260.0
        Purchase cost of products     32391.0     -32391.0
                  Items per order    -15868.0      15868.0
    Footfall in the physical shop    -13639.0      13639.0
       Website traffic (sessions)    -12038.0      12038.0
          Website conversion rate    -12038.0      12038.0
             Return rate (points)     10435.0     -10435.0
Fixed costs (rent, base staff...)     10210.0     -10210.0
         Delivery cost per parcel      6304.0      -6304.0
           Cost of a paid session      4278.0      -2852.0
```

**Step 2: the same parameters, with realistic ranges** (drawn from the data, or declared as assumptions).

```python
tor2, _ = O.tornado(b, O.REALISTIC_RANGES)
print(tor2[["label", "range", "amplitude"]].round(3).to_string(index=False))
print("uniform ranking:", list(tor["parameter"][:4]), "| realistic ranking:",
      list(tor2["parameter"][:4]))
```
<!--output-->
```text
                            label  range  amplitude
                    Selling price  0.050  33176.337
        Purchase cost of products  0.030  19434.885
       Website traffic (sessions)  0.060   7222.519
                  Items per order  0.021   6664.568
    Footfall in the physical shop  0.040   5455.562
          Website conversion rate  0.044   5296.514
             Return rate (points)  0.400   2087.042
Fixed costs (rent, base staff...)  0.010   2041.988
           Cost of a paid session  0.100   1901.288
         Delivery cost per parcel  0.050   1575.876
uniform ranking: ['price', 'purchase_cost', 'order_size', 'footfall'] | realistic ranking: ['price', 'purchase_cost', 'traffic', 'order_size']
```

**Step 3: what is 1% worth?** The effect of +1% on each parameter, in dollars.

```python
one = {k: round(R(**{k: 0.01}) - base) for k in ["price", "purchase_cost", "order_size", "traffic",
                                                 "conv",
                                                 "footfall", "fixed", "delivery", "ad_cost"]}
one["returns_pts (1 point)"] = round(R(returns_pts=1.0) - base)
print(one)
```
<!--output-->
```text
{'price': 6145, 'purchase_cost': -6478, 'order_size': 3174, 'traffic': 1204, 'conv': 1204, 'footfall': 1364, 'fixed': -2042, 'delivery': -315, 'ad_cost': -169, 'returns_pts (1 point)': -5218}
```

**Step 4: the threshold elasticity.** From what elasticity does a 5% price cut stop hurting operating income?

```python
threshold = brentq(lambda e: R(price=-0.05, elasticity=e) - base, 0.1, 15)
print("threshold elasticity:", round(threshold, 2))
print({e: round(R(price=-0.05, elasticity=e) - base) for e in (0.6, 1.2, 1.8, 3.0, 4.0)})
```
<!--output-->
```text
threshold elasticity: 3.61
{0.6: -40834, 1.2: -33176, 1.8: -25279, 3.0: -8737, 4.0: 5847}
```

**Your turn.** Change a range of your choice in `REALISTIC_RANGES` (for example `price` at ±2%) and read the ranking again. What does it say about the difference between a **decision** (the price) and an **uncertainty** (the traffic)?

### Application 13.3 — The distributions of the simulation and a first Monte Carlo (sections 13.2.1 to 13.2.3 of the book)

**Goal.** Justify the distributions with the data, then simulate next year.

**Step 1: the monthly variability of conversion and order value.**

```python
x = T["lines"].merge(T["orders"][["order_id", "order_date", "channel"]], on="order_id")
x = x[x["order_date"] >= "2025-01-01"]
w = T["sessions"].assign(m=lambda d: d["date"].str[:7])
cs = x[x["channel"] == "Website"].assign(m=lambda d: d["order_date"].str[:7])
cs = cs.groupby("m").agg(rev=("amount", "sum"), n=("order_id", "nunique"))
cs["conv"] = cs["n"] / w.groupby("m").size(); cs["order_value"] = cs["rev"] / cs["n"]
for name in ["conv", "order_value"]:
    monthly = cs[name].std() / cs[name].mean()
    print(name, "monthly variation:", round(monthly * 100, 1), "% | of the annual average:",
          round(monthly / np.sqrt(12) * 100, 1), "%")
```
<!--output-->
```text
conv monthly variation: 15.4 % | of the annual average: 4.4 %
order_value monthly variation: 7.2 % | of the annual average: 2.1 %
```

**Step 2: 2,000 draws of next year, prices indexed by 3%.**

```python
P = O.PARAMS_NEXT_YEAR
sims = O.draws(2000, seed=7, params=P)
res = O.income_fast(b, sims, price=0.03)
print("median:", round(np.median(res)), "| 10%:", round(np.quantile(res, 0.1)), "| 90%:",
      round(np.quantile(res, 0.9)),
      "| loss:", round((res < 0).mean() * 100, 1), "%")
```
<!--output-->
```text
median: 17480 | 10%: -12044 | 90%: 47433 | loss: 22.2 %
```

**Step 3: which parameters explain the variance?** A regression of the standardized income on the standardized parameters.

```python
names = list(P)
X = np.column_stack([sims[k] for k in names])
Xs = (X - X.mean(0)) / X.std(0)
rs = (res - res.mean()) / res.std()
beta = np.linalg.lstsq(Xs, rs, rcond=None)[0]
print((pd.Series(beta ** 2, index=names).sort_values(ascending=False) * 100).round(1).to_string())
```
<!--output-->
```text
purchase_cost    66.9
traffic          10.3
order_size        8.9
footfall          5.4
conv              5.3
returns_pts       0.9
fixed             0.8
ad_cost           0.5
delivery          0.4
```

**Your turn.** Replace the standard deviation of the purchase cost (3%) with 5%, then with 1%. What happens to the probability of a loss? What do you conclude for the owner: should you discuss the distribution of the purchase cost or that of the traffic?

### Application 13.4 — Stability and dependence (sections 13.2.4 and 13.2.5 of the book)

**Goal.** Measure how many draws are enough, then the effect of a correlation between traffic and conversion.

**Step 1: spread of the median by number of draws (10 seeds).**

```python
for n in (100, 1000, 10000):
    med = [np.median(O.income_fast(b, O.draws(n, seed=s, params=P), price=0.03)) for s in range(10)]
    print(f"{n:,} draws: spread of the median =", round(max(med) - min(med)), "dollars")
```
<!--output-->
```text
100 draws: spread of the median = 7912 dollars
1,000 draws: spread of the median = 3090 dollars
10,000 draws: spread of the median = 1205 dollars
```

**Step 2: correlation between traffic and conversion.**

```python
for rho in (-0.5, 0.0, 0.5):
    r = O.income_fast(b, O.draws(10000, seed=1, rho=rho, params=P), price=0.03)
    print(f"rho = {rho:+.1f}: standard deviation {r.std():8.0f} dollars | loss {100 * (r < 0).mean():.1f}%")
```
<!--output-->
```text
rho = -0.5: standard deviation    23018 dollars | loss 22.1%
rho = +0.0: standard deviation    23926 dollars | loss 22.6%
rho = +0.5: standard deviation    24816 dollars | loss 23.1%
```

**Step 3: a strong dependence, just to see.** We force a correlation of −0.9: what happens to the standard deviation? And with +0.9?

```python
for rho in (-0.9, 0.9):
    r = O.income_fast(b, O.draws(10000, seed=1, rho=rho, params=P), price=0.03)
    print(f"rho = {rho:+.1f}: standard deviation {r.std():8.0f} dollars")
```
<!--output-->
```text
rho = -0.9: standard deviation    22277 dollars
rho = +0.9: standard deviation    25527 dollars
```

**Your turn.** Why is the effect of the correlation so modest in this model? (Hint: look at the purchase cost's share of the variance in application 13.3.)

### Application 13.5 — Scenarios and what-ifs (sections 13.3.1 and 13.3.2 of the book)

**Goal.** Compute three scenarios, place them in the simulated distribution, then put figures on two what-ifs from the data.

**Step 1: three coherent scenarios.**

```python
res_sc = {k: O.income(b, detail=True, **p) for k, p in O.SCENARIOS.items()}
for k, d in res_sc.items():
    print(f"{k:11s} orders {d['orders']:8.0f} | revenue before tax {d['revenue_before_tax']:10.0f} | "
          f"income {d['income']:9.0f} | percentile in the simulation {100 * (res < d['income']).mean():5.1f}")
```
<!--output-->
```text
central     orders    12793 | revenue before tax    1134860 | income     17979 | percentile in the simulation  51.4
pessimistic orders    11161 | revenue before tax     961002 | income    -53287 | percentile in the simulation   0.2
optimistic  orders    13724 | revenue before tax    1241183 | income     64901 | percentile in the simulation  97.9
```

**Step 2: the effect of a longer promotion, drawn from the data.** A regression gives the effect on orders; the margins per order come from the order lines.

```python
promo = O.longer_promo(T)
print({k: round(v, 3) if isinstance(v, float) else v for k, v in promo.items()})
```
<!--output-->
```text
{'uplift': 0.194, 'uplift_low': 0.148, 'uplift_high': 0.242, 'base_orders': 193, 'sale_share': 0.555, 'normal_margin': 32.542, 'sale_margin': 15.737, 'promo_margin': 23.218, 'delta': -929.054, 'uplift_threshold': 0.402}
```

**Step 3: the loss of a carrier.**

```python
t = O.carriers(T)
c = t.loc["Carrier C"]
print(t.round(3).to_string())
print("extra cost of replacement (+8%):", round(c["parcels"] * b["cost_per_parcel"] * 0.08), "dollars")
```
<!--output-->
```text
           parcels  damaged   late
carrier                           
Carrier A     3363    0.010  0.153
Carrier B     2663    0.015  0.264
Carrier C     1478    0.042  0.522
extra cost of replacement (+8%): 497 dollars
```

**Your turn.** In step 1, which scenario falls in the **middle of the simulation**? In which percentile is the pessimistic scenario, and what do you conclude about the difference between a crisis scenario and the worst year in ten?

### Application 13.6 — Options, regret, and thresholds (sections 13.3.3 and 13.3.4 of the book)

**Goal.** Compare options on the same draws, compute the regret, find the tipping points.

**Step 1: five options on the same draws.**

```python
sim = {name: O.income_fast(b, sims, **opt) for name, opt in O.OPTIONS.items()}
ref = sim["3% indexation"]
for name, v in sim.items():
    print(f"{name:36s} mean {v.mean():9.0f} | loss {100 * (v < 0).mean():5.1f}% | "
          f"beats indexation in {100 * ((v - ref) > 0).mean():5.1f}% of the draws")
```
<!--output-->
```text
Price unchanged                      mean     -1308 | loss  52.8% | beats indexation in   0.0% of the draws
3% indexation                        mean     17654 | loss  22.2% | beats indexation in   0.0% of the draws
5% increase                          mean     29552 | loss  10.5% | beats indexation in 100.0% of the draws
5% cut                               mean    -36254 | loss  93.8% | beats indexation in   0.0% of the draws
3% indexation and +20% advertising   mean      8213 | loss  36.1% | beats indexation in   0.0% of the draws
```

**Step 2: the regret table over the three scenarios.**

```python
M = pd.DataFrame({name: {s: O.income(b, **{**O.SCENARIOS[s], **opt}) for s in O.SCENARIOS}
                  for name, opt in O.OPTIONS.items()})
regret = M.rsub(M.max(axis=1), axis=0)
print(regret.max().round(0).to_string())
```
<!--output-->
```text
Price unchanged                       33237.0
3% indexation                         12807.0
5% increase                               0.0
5% cut                                70924.0
3% indexation and +20% advertising    21415.0
```

**Step 3: the tipping points.**

```python
cen = lambda **k: {**O.SCENARIOS["central"], **k}
print("rise in purchase cost that cancels the 2025 income:",
      round(brentq(lambda x: R(purchase_cost=x), -0.05, 0.2) * 100, 2), "%")
gap = lambda e: R(**cen(price=0.05, elasticity=e)) - R(**cen(price=0.03, elasticity=e))
print("elasticity at which +5% stops beating +3%:", round(brentq(gap, 0.5, 10), 2))
```
<!--output-->
```text
rise in purchase cost that cancels the 2025 income: 1.31 %
elasticity at which +5% stops beating +3%: 3.22
```

**Your turn.** Write in three sentences what you would tell the owner about the pricing policy, including a threshold. Read it again: does someone who does not know the model understand each figure?

## Exercises

### Exercise 13.1 ⭐ — A pocket model, by hand (section 13.1.1 of the book)

A website receives 20,000 sessions a month, converted at 4%. The average order value is \$100 with tax (20% sales tax included), the purchase cost is 50% of revenue before tax, delivery costs \$4 per order, and fixed costs are \$15,000 a month. (a) Compute the monthly operating income. (b) What does it become if conversion rises to 4.4% (+10%)?

### Exercise 13.2 ⭐ — A gap to explain (section 13.1.2 of the book)

A model gives an operating income of \$41,769 when the accounts say \$39,879. What is the gap, in dollars and as a percentage? Which component of the accounts could explain it? What would you do if the gap had **no** explanation at all?

### Exercise 13.3 ⭐⭐ — The contribution margin of an order (section 13.1.4 of the book)

Measure the effect of a 1% rise in traffic on operating income, count the extra website orders, and deduce what **one more website order brings in**. Check the order of magnitude by reasoning by hand (price before tax, purchase cost, delivery, bank fees, variable staff costs, net cost of returns).

### Exercise 13.4 ⭐⭐ — What range would put traffic first? (section 13.1.6 of the book)

With the realistic ranges, the purchase cost (±3%) has an amplitude of \$19,435 and traffic (±6%) of \$7,223. By how much would traffic have to vary to have the same amplitude as the purchase cost? Is this range plausible, given what you know about the monthly sessions?

### Exercise 13.5 ⭐ — A normal distribution for a cost (section 13.2.2 of the book)

The purchase cost changes by +2% on average with a standard deviation of 3%, following a normal distribution. What is the probability that the cost **falls**? Does that seem plausible to you? Suggest a distribution that avoids the problem.

### Exercise 13.6 ⭐⭐ — How many draws to be within \$500? (section 13.2.4 of the book)

The standard deviation of the simulated operating income is about \$23,900. How many draws does it take to know the **mean income** to within ±\$500, with 95% confidence? Check by simulation with 40 seeds.

### Exercise 13.7 ⭐⭐⭐ — Passing on cost increases (sections 13.2.5 and 13.3.3 of the book)

The owner suggests a rule: for each point of difference between the purchase cost and the assumption (+2%), upward or downward, prices move by 0.5 point in the same direction, on top of the 3%. Simulate this rule and compare the mean income, the standard deviation, and the probability of a loss with those of a price fixed at +3%. What does this example show about the difference between **a fixed decision** and **a decision rule**?

### Exercise 13.8 ⭐⭐ — Another carrier scenario (section 13.3.2 of the book)

Carrier C is replaced by a carrier whose cost per parcel is **20%** higher and which damages 1.5% of parcels. Compute the extra cost, the saving on damaged parcels (same refund assumption as in the book), and the net gain. From what extra replacement cost does the operation become a loser?

### Exercise 13.9 ⭐⭐ — Regret as a function of the elasticity (section 13.3.3 of the book)

Compute the operating income of four pricing options (unchanged, +3%, +5%, −5%) in the central scenario for elasticities of 0.6, 1.2, 3.0, and 4.0. Which option is best for each elasticity? Which one minimizes the largest regret?

### Exercise 13.10 ⭐⭐⭐ — The note to the owner (sections 13.3.4 and 13.3.5 of the book)

Write the one-page note: answer, evidence (one table), caveats. Require yourself to include three figures: the **probability of a loss** with indexation, the **threshold rise in the purchase cost** that cancels the 2025 operating income, and the **threshold elasticity** of the price cut. Say clearly which assumptions are not measured.

## Solutions

### Solution 13.1

```python
def mini(s=20000, c=0.04, p=100, tax=0.2, cost=0.5, fixed=15000, deliv=4):
    n = s * c
    rev = n * p / (1 + tax)
    return rev - cost * rev - deliv * n - fixed

print("baseline income:", round(mini()), "dollars | with conversion +10%:", round(mini(c=0.044)),
      "dollars | gap:", round(mini(c=0.044) - mini()), "dollars")
```
<!--output-->
```text
baseline income: 15133 dollars | with conversion +10%: 18147 dollars | gap: 3013 dollars
```

(a) 800 orders; revenue with tax \$80,000, or \$66,667 before tax; purchases \$33,333; delivery \$3,200; fixed costs \$15,000: an **operating income of \$15,133**. (b) With a 4.4% conversion, 880 orders: operating income rises to **\$18,147**, or **+\$3,013**. A useful point of view: ten percent more conversion gives 20% more operating income, because the fixed costs do not move (**operating leverage**).

### Solution 13.2

```python
d = O.income(b, detail=True)
gap = d["income_before_returns"] - b["accounts_income"]
stock = T["accounts"].loc[T["accounts"]["month"].str.startswith("2025"), "stock_change"].sum()
print(round(gap), "dollars,", round(gap / b["accounts_income"] * 100, 1),
      "% | stock change in the accounts:", round(stock), "dollars")
```
<!--output-->
```text
1890 dollars, 4.7 % | stock change in the accounts: -1888 dollars
```

The gap is **\$1,890**, or **4.7%**. To within \$2, it matches the **stock change** of the year (−\$1,888), which the model does not represent. If the gap had had **no** explanation, we would have had to **investigate before using the model**: a badly estimated parameter, a forgotten cost item, a misaligned period. A model whose gap cannot be explained must not be used for decisions.

### Solution 13.3

```python
d_orders = (b["sessions_paid"] * b["conv_paid"] + b["sessions_other"] * b["conv_other"]) * 0.01
effect = R(traffic=0.01) - base
print("effect of +1% traffic:", round(effect), "dollars | extra orders:", round(d_orders, 2),
      "| income per extra order:", round(effect / d_orders, 2), "dollars")
```
<!--output-->
```text
effect of +1% traffic: 1204 dollars | extra orders: 60.78 | income per extra order: 19.81 dollars
```

+1% traffic gives **+\$1,204** for **60.8 more orders**: one more website order brings in about **\$19.81**. By hand: an order of \$101.63 with tax is \$84.69 before tax; the purchase cost of its 2.77 items is about \$52.9; delivery costs \$4.20; bank fees and variable staff costs about \$1.5 + \$3.7; the average net cost of returns about \$2.5. What is left is around \$20, which is what the model gives: the **contribution margin** of an order is almost **a quarter of its revenue before tax**.

### Solution 13.4

We need an amplitude of \$19,435 against \$7,223 at ±6%, or **a factor of 2.7**: traffic would have to vary by about **±16%** (\$19,435 divided by \$1,204 per 1%). For the monthly sessions of 2025, the standard deviation is 18% of the mean (but much of it is seasonal): an annual gap of ±16% is **not very plausible** for a year without an exceptional event. The ranking "purchase cost before traffic" is therefore robust for the shop, which would not be true with any range whatsoever.

### Solution 13.5

```python
from scipy.stats import norm, truncnorm
print("P(fall) =", round(norm.cdf(-0.02 / 0.03), 4))
print("mean of the normal truncated at zero:",
      round(truncnorm.mean(-0.02 / 0.03, np.inf, loc=0.02, scale=0.03) * 100, 2), "%")
```
<!--output-->
```text
P(fall) = 0.2525
mean of the normal truncated at zero: 3.28 %
```

$P(X<0)=\Phi\!\left(\frac{0-0.02}{0.03}\right)=\Phi(-0.667)\approx25.25\%$: one chance in four that the purchase cost **falls**, which is hardly plausible when suppliers are announcing increases. The fix is to choose a distribution whose **change** $\Delta$ is never negative: a **triangular** distribution between 0% and a maximum, a log-normal distribution on $\Delta$ itself, or a normal distribution truncated at zero. Two pitfalls: a log-normal distribution on the factor $1+\Delta$ is not enough (it forbids a negative cost, not a fall); and truncating moves the mean, here from 2% to 3.3%, so the parameters must be readjusted. The main thing is to **write down** why.

### Solution 13.6

```python
sigma = 23926
print("n =", round((1.96 * sigma / 500) ** 2))
P = O.PARAMS_NEXT_YEAR
means = [O.income_fast(b, O.draws(8800, seed=s, params=P), price=0.03).mean() for s in range(40)]
print("standard deviation of the mean over 40 seeds:", round(np.std(means)), "dollars | 95% half-width:",
      round(1.96 * np.std(means)), "dollars")
```
<!--output-->
```text
n = 8797
standard deviation of the mean over 40 seeds: 274 dollars | 95% half-width: 537 dollars
```

The standard error of the mean of $n$ draws is $\sigma/\sqrt n$; for it to equal $500/1.96$, we need $n=(1.96\sigma/500)^2\approx$ **8,797 draws**. The simulation with 8,800 draws and 40 seeds gives a standard deviation of the mean of \$274, hence a 95% half-width of about \$537: in line with the precision we wanted (40 seeds give only an estimate of this standard deviation). This precision is that of the **calculation**: it says nothing about the uncertainty of next year's income, which remains measured by the \$23,900.

### Solution 13.7

```python
P = O.PARAMS_NEXT_YEAR
sims = O.draws(10000, seed=1, params=P)
fixed_price = O.income_fast(b, sims, price=0.03)
rule = O.income_fast(b, sims, price=0.03 + 0.5 * (sims["purchase_cost"] - 0.02))
for name, v in (("price fixed at +3%", fixed_price), ("pass-through rule", rule)):
    print(f"{name:20s} mean {v.mean():7.0f} | standard deviation {v.std():7.0f} | loss {100 * (v < 0).mean():.1f}%")
```
<!--output-->
```text
price fixed at +3%   mean   18213 | standard deviation   23926 | loss 22.6%
pass-through rule    mean   18302 | standard deviation   17204 | loss 14.2%
```

The mean income is almost the same (\$18,213 against \$18,302), but the **standard deviation drops from \$23,926 to \$17,204** and the probability of a loss from **22.6% to 14.2%**. A **decision rule** ("I pass on half of the cost changes") **reduces the risk** without lowering the mean, because it moves the price **in the same direction** as the cost: the effect of one offsets part of the effect of the other. It is a deliberate correlation between an uncertain parameter and a decision. A fixed price does not take advantage of this information. (The rule assumes that the actual cost is known when prices are set. The model also assumes that the elasticity stays the same: a price that moves can unsettle customers too, which the model ignores.)

### Solution 13.8

```python
t = O.carriers(T); c = t.loc["Carrier C"]
extra_cost = c["parcels"] * b["cost_per_parcel"] * 0.20
avoided = c["parcels"] * (c["damaged"] - 0.015)
saving = avoided * b["order_web"] / (1 + O.SALES_TAX)
print("extra cost:", round(extra_cost), "| damaged parcels avoided:", round(avoided, 1),
      "| saving:", round(saving), "| net gain:", round(saving - extra_cost))
print("maximum extra replacement cost:",
      round(saving / (c["parcels"] * b["cost_per_parcel"]) * 100, 1), "%")
```
<!--output-->
```text
extra cost: 1242 | damaged parcels avoided: 39.8 | saving: 3373 | net gain: 2132
maximum extra replacement cost: 54.3 %
```

Extra cost of 20%: **\$1,242**; damaged parcels avoided: 1,478 × (4.2% − 1.5%) ≈ **39.8**; saving (refund before tax of an average order): **\$3,373**; **net gain: \$2,132**. The operation stays a winner as long as the extra replacement cost is below about **54%** (\$3,373 divided by \$6,208, the current delivery cost of Carrier C's parcels). This is a **tipping point** that can be presented to the owner, with the reminder that the assumption "each damaged parcel is refunded in full" is debatable.

### Solution 13.9

```python
opts = {"Price unchanged": 0.0, "3% indexation": 0.03, "5% increase": 0.05, "5% cut": -0.05}
tab = pd.DataFrame({e: pd.Series({k: R(**{**O.SCENARIOS["central"], "price": v,
                                          "elasticity": e}) for k, v in opts.items()})
                    for e in (0.6, 1.2, 3.0, 4.0)})
print(tab.round(0).astype(int).to_string())
regret = tab.rsub(tab.max(axis=0), axis=1)
print("best option by elasticity:", tab.idxmax().to_dict())
print("largest regret by option:", regret.max(axis=1).round(0).astype(int).to_dict())
```
<!--output-->
```text
                   0.6    1.2    3.0    4.0
Price unchanged  -1079  -1079  -1079  -1079
3% indexation    23373  17979   2359  -5966
5% increase      39238  29928   3579 -10090
5% cut          -43717 -36224 -12309   1962
best option by elasticity: {0.6: '5% increase', 1.2: '5% increase', 3.0: '5% increase', 4.0: '5% cut'}
largest regret by option: {'Price unchanged': 40317, '3% indexation': 15865, '5% increase': 12052, '5% cut': 82955}
```

The **5% increase** is best for elasticities of 0.6, 1.2, and 3.0; for 4.0 (beyond all the thresholds), it is the **5% cut**. The largest regret is **\$12,052** for the 5% increase, **\$15,865** for the indexation, \$40,317 for the unchanged price, and \$82,955 for the cut: the 5% increase **minimizes the largest regret** even when high elasticities are covered. We also see that the **recommendation changes only beyond an elasticity of 3.2**: as long as you do not believe in such a value, the increase dominates in this model.

### Solution 13.10

Elements of an answer (an acceptable note contains these three figures, each with its sentence).

- **Probability of a loss with 3% indexation: 22.6%** (10,000 draws, median \$17,834, 80% interval from −\$11,755 to \$49,067). "If our assumptions are right, we have a little more than one chance in five of losing money next year."
- **Purchase cost threshold: +1.31%.** "A 1.3% rise that is not passed on cancels the 2025 operating income."
- **Threshold elasticity of the 5% cut: 3.6.** "Cutting prices pays off only if each 1% cut brings in more than 3.6% extra orders."
- **Caveats**: the model assumes a constant elasticity (not measured), six distributions out of nine are assumptions, returns do not appear in the simulated income statement and are added by the model, the figures are orders of magnitude.
- **Recommendation**: index prices, test a larger increase on a few products (A/B test), secure the purchase cost.

A good note puts the **answer at the top**, the **table** in the middle of the page, and the **caveats** at the bottom, and uses no word the owner would not understand (no "draw" or "percentile" without an explanation).
