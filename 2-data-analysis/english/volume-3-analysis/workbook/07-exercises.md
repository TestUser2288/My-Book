# Chapter 7: ➕ Variance and Root-Cause Analysis — exercises and applications

> 🧭 This workbook chapter extends chapter 7 of the book (a supplementary chapter). The **applications** are small guided studies on the budget and the actual figures of 2025; the **exercises** are numbered, with their level (⭐ basic, ⭐⭐ intermediate, ⭐⭐⭐ trickier); the **solutions** are at the end. All the code is run: try before you look.

A first cell loads the libraries and the files; the others reuse the names defined there.

```python
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch07 as O

D = os.environ["DATA"]
read = lambda name, **kw: pd.read_csv(os.path.join(D, name), **kw)
bud = read("budget_actual_2025.csv")
orders = read("orders.csv", parse_dates=["order_date"])
lines, prod = read("order_lines.csv"), read("products.csv")
days = read("daily_activity.csv", parse_dates=["date"])
orders["year"] = orders["order_date"].dt.year
SALES_TAX = 0.20
print(len(bud), "budget lines |", len(orders), "orders |", len(lines), "order lines")
```
<!--output-->
```text
216 budget lines | 36395 orders | 83905 order lines
```

## Applications

### Application 7.1 — Reading a variance and setting a threshold (section 7.1)

**Goal.** Build the variance table by category and decide which variances to explain.

**Step 1: the table by category.**

```python
cat = bud.groupby("category")[["revenue_budget", "revenue_actual", "margin_budget",
                               "margin_actual"]].sum()
cat["revenue var."] = cat["revenue_actual"] - cat["revenue_budget"]
cat["revenue var. %"] = (cat["revenue var."] / cat["revenue_budget"] * 100).round(1)
cat["margin var. %"] = ((cat["margin_actual"] / cat["margin_budget"] - 1) * 100).round(1)
print(cat[["revenue var.", "revenue var. %", "margin var. %"]].round(1).to_string())
```
<!--output-->
```text
            revenue var.  revenue var. %  margin var. %
category                                               
Bath              7157.5             6.5           12.1
Cookware          8267.8             3.7            9.1
Décor           -10410.1            -3.9           -0.3
Garden           27469.2             8.4           15.0
Home             10912.2             3.7            8.0
Stationery        2667.0             4.9           10.8
```

**Step 2: a threshold.** Which categories exceed a 5% revenue variance?

```python
print("categories with a variance above 5%:", list(cat[cat["revenue var. %"].abs() > 5].index))
print("category behind budget:", list(cat[cat["revenue var."] < 0].index))
```
<!--output-->
```text
categories with a variance above 5%: ['Bath', 'Garden']
category behind budget: ['Décor']
```

**Your turn.** Redo the table by **channel** and by **month** (the month furthest ahead, the month furthest behind) and comment on it.

### Application 7.2 — The breakdown by hand (section 7.2)

**Goal.** Redo the price-volume-mix calculation on two products, then compare it with the function.

**Step 1.** Budget: product X, 80 units at \$10; product Y, 20 units at \$40. Actual: X, 70 units at \$10; Y, 40 units at \$42.

```python
x = pd.DataFrame({"p": ["X", "Y"], "quantity_budget": [80, 20], "quantity_actual": [70, 40],
                  "revenue_budget": [800, 800], "revenue_actual": [700, 1680]})
r = O.pvm_revenue(x, ["p"])
print({k: round(v, 2) for k, v in r.items()})
```
<!--output-->
```text
{'volume': 160.0, 'mix': 540.0, 'price': 80.0, 'total': 780.0, 'variance': 780.0}
```

**Step 2: the calculation by hand.** Average budget price: $1{,}600/100=16$ dollars; volume: $(110-100)\times16=160$; mix: $(70-110\times0.8)\times10+(40-110\times0.2)\times40=-180+720=540$; price: $40\times2=80$; total $160+540+80=780=2{,}380-1{,}600$.

```python
volume = (110 - 100) * 16
mix = (70 - 110 * 0.8) * 10 + (40 - 110 * 0.2) * 40
price = 40 * (42 - 40)
print("volume", volume, "| mix", mix, "| price", price, "| total", volume + mix + price)
```
<!--output-->
```text
volume 160 | mix 540.0 | price 80 | total 780.0
```

**Your turn.** What happens if you reverse the order of the calculation (valuing volume at the **actual** price)? Does the total change?

### Application 7.3 — Breaking down the margin by channel (section 7.2)

**Goal.** Apply the margin breakdown to each channel and compare.

**Step 1.** The breakdown, channel by channel.

```python
rows = {channel: O.pvm_margin(d, ["category"]) for channel, d in bud.groupby("channel")}
print(pd.DataFrame(rows).T.round(0).to_string())
```
<!--output-->
```text
          volume    mix  unit_margin    total  variance
Shop    -12514.0  494.0       7936.0  -4084.0   -4084.0
Social    1547.0  232.0       3127.0   4906.0    4906.0
Website  23025.0 -780.0       9995.0  32239.0   32239.0
```

**Step 2.** Is the sum of each channel's three effects equal to its margin variance?

```python
t = pd.DataFrame(rows).T
print("sum of the effects = variance, for each channel:",
      bool(np.allclose(t["volume"] + t["mix"] + t["unit_margin"], t["variance"])))
```
<!--output-->
```text
sum of the effects = variance, for each channel: True
```

**Your turn.** Which channel owes the most of its margin variance to volume? To the unit margin?

### Application 7.4 — The price and the cost behind the unit margin (section 7.2)

**Goal.** For each channel, separate the price effect from the cost effect inside the "unit margin" effect.

```python
res = {}
for channel, d in bud.groupby("channel"):
    rv, mg = O.pvm_revenue(d, ["category"]), O.pvm_margin(d, ["category"])
    price = rv["price"] / (1 + SALES_TAX)
    res[channel] = {"unit margin": mg["unit_margin"], "of which price (before tax)": price,
                    "of which cost": mg["unit_margin"] - price}
print(pd.DataFrame(res).T.round(0).to_string())
```
<!--output-->
```text
         unit margin  of which price (before tax)  of which cost
Shop          7936.0                        541.0         7396.0
Social        3127.0                       1238.0         1888.0
Website       9995.0                       2004.0         7991.0
```

**Your turn.** In which channel is the "cost" effect the largest relative to the units sold?

### Application 7.5 — Testing a hypothesis (section 7.3)

**Goal.** Test "the Website has taken customers from the Shop" by a method other than the share of orders: compare the **average number of Shop orders per customer** in 2024 and in 2025, for the customers active in both years.

**Step 1: the two averages.**

```python
x = orders[orders["year"].isin([2024, 2025])]
both = x.groupby("customer_id")["year"].nunique()
ids = both[both == 2].index
shop = x[x["customer_id"].isin(ids) & (x["channel"] == "Shop")]
nb = shop.groupby(["customer_id", "year"]).size().unstack(fill_value=0).reindex(ids, fill_value=0)
print("Shop orders per customer: 2024", round(nb[2024].mean(), 2), "| 2025", round(nb[2025].mean(), 2),
      "| customers:", len(ids))
```
<!--output-->
```text
Shop orders per customer: 2024 1.81 | 2025 1.62 | customers: 2828
```

**Step 2: a test.** Is the difference between the averages convincing? We compute an interval by resampling.

```python
diff = nb[2025] - nb[2024]
seeds = np.random.default_rng(1).integers(0, 10**6, 400)
boot = np.array([diff.sample(len(diff), replace=True, random_state=int(s)).mean() for s in seeds])
print("average change:", round(diff.mean(), 3), "| 95% CI:",
      np.round(np.percentile(boot, [2.5, 97.5]), 3))
```
<!--output-->
```text
average change: -0.191 | 95% CI: [-0.256 -0.127]
```

**Your turn.** What honest conclusion do you draw (rejected, likely, established, unproven)? What more would it take to establish a cause?

### Application 7.6 — Writing the table of hypotheses (section 7.3)

**Goal.** Write the conclusion of a variance analysis: a table of hypotheses with their status, built from computed results.

```python
q_budget = bud["quantity_budget"].sum()
budget_cost = (bud["revenue_budget"].sum() / q_budget / (1 + SALES_TAX)
               - bud["margin_budget"].sum() / q_budget)
ln = lines.merge(orders[["order_id", "year"]],
                 on="order_id").merge(prod[["product_id", "purchase_cost"]], on="product_id")
cu = ln.assign(c=ln["quantity"] * ln["purchase_cost"]).groupby("year").agg(c=("c", "sum"),
                                                                           q=("quantity", "sum"))
cu["u"] = cu["c"] / cu["q"]
days["year"] = days["date"].dt.year
rain = days[days["rain_mm"] > 1].groupby("year").size()
tab = pd.DataFrame([
    ["Rain held the Shop back", f"rainy days: {rain[2024]} (2024) then {rain[2025]} (2025)",
     "rejected" if rain[2025] < rain[2024] else "to be examined"],
    ["The budget expected too high a purchase cost",
     f"assumed ${budget_cost:.2f}, actual ${cu.loc[2025, 'u']:.2f}",
     "established" if budget_cost > cu.loc[2025, "u"] * 1.02 else "to be examined"],
], columns=["hypothesis", "result", "status"])
print(tab.to_string(index=False))
```
<!--output-->
```text
                                  hypothesis                                result      status
                     Rain held the Shop back rainy days: 111 (2024) then 92 (2025)    rejected
The budget expected too high a purchase cost         assumed $19.58, actual $19.13 established
```

**Your turn.** Add a line for "the January price increase", based on the ratio of list prices from one year to the next.

## Exercises

**Exercise 7.1 ⭐ (section 7.1).** A channel's revenue budget is \$80,000 and the actual is \$72,000. Compute the absolute variance and the relative variance, and say whether it is favorable. Same question for **costs** budgeted at \$30,000 with an actual of \$33,000.

**Exercise 7.2 ⭐⭐ (section 7.1).** Three budget lines have variances of +\$9,000, −\$8,500, and −\$400. The total is +\$100. What do you conclude about reading a total variance? What complementary measure do you suggest (for example, the sum of the absolute variances)?

**Exercise 7.3 ⭐⭐ (section 7.1).** In our data, count the monthly lines (out of 216) whose relative variance exceeds 15% and whose absolute variance exceeds \$1,500. Compare with a threshold of 10% and \$800: what do you conclude about the choice of threshold?

**Exercise 7.4 ⭐ (section 7.2).** Budget: A, 50 units at \$20; B, 50 units at \$40. Actual: A, 60 units at \$20; B, 40 units at \$40. Compute the three effects by hand, then check with `O.pvm_revenue`. What does the fact that prices do not move reveal?

**Exercise 7.5 ⭐⭐ (section 7.2).** Same budget as in exercise 7.4; actual: A, 50 units at \$22; B, 50 units at \$40. What is the price effect? Is there a volume or a mix effect?

**Exercise 7.6 ⭐⭐ (section 7.2).** Prove that the sum volume + mix + price equals the total variance, whatever the number of products (use the book's formula and the relation $\sum_i s_{b,i}P_{b,i}=P_b^{\text{avg}}$).

**Exercise 7.7 ⭐⭐⭐ (section 7.2).** Break down the revenue variance of the **Garden category** alone, with the channels as lines. Which effect dominates? What do you learn by comparing it with the breakdown of the Décor category?

**Exercise 7.8 ⭐⭐ (section 7.3).** Write a refutable hypothesis for each of the following causes of the Shop's variance: (a) the weather; (b) stockouts; (c) a shift to the Website. For each one, give the test and the result that would refute it.

**Exercise 7.9 ⭐⭐ (section 7.3).** Carry out the "five whys" on the company's **favorable** margin variance (+8.6%), relying on the figures of sections 7.2 and 7.3.

**Exercise 7.10 ⭐⭐⭐ (section 7.3).** A colleague claims: "the Website made the Shop lose sales because online advertising increased". What are the reasoning risks in this sentence? What data would you ask for to test it?

## Solutions

**Solution 7.1.** Absolute variance $72{,}000-80{,}000=-8{,}000$ dollars, relative variance $-10\%$: **unfavorable** for revenue. Costs: $+3{,}000$ dollars, or $+10\%$: **unfavorable** too (costs above budget). The two variances have opposite signs, and yet both are unfavorable: the sign alone is not enough, you need to know what is being measured.

```python
print("revenue:", 72000 - 80000, round((72000 / 80000 - 1) * 100, 1), "% | costs:",
      33000 - 30000, round((33000 / 30000 - 1) * 100, 1), "%")
```
<!--output-->
```text
revenue: -8000 -10.0 % | costs: 3000 10.0 %
```

**Solution 7.2.** The total of +\$100 hides two large variances that almost cancel out. The complementary measure: the sum of the **absolute variances** ($9{,}000+8{,}500+400=17{,}900$ dollars), which gives the size of the variances regardless of sign. A total variance close to zero does not prove that the budget was good: it may be two large variances of opposite signs.

```python
e = np.array([9000, -8500, -400])
print("total:", e.sum(), "| sum of the absolute variances:", np.abs(e).sum())
```
<!--output-->
```text
total: 100 | sum of the absolute variances: 17900
```

**Solution 7.3.** We count the lines that exceed both limits at once.

```python
bud["e"] = bud["revenue_actual"] - bud["revenue_budget"]
bud["p"] = bud["e"] / bud["revenue_budget"] * 100
for pc, dollars in ((15, 1500), (10, 800)):
    print(f"more than {pc}% and ${dollars:,}:",
          int(((bud["p"].abs() > pc) & (bud["e"].abs() > dollars)).sum()),
          "lines out of", len(bud))
```
<!--output-->
```text
more than 15% and $1,500: 34 lines out of 216
more than 10% and $800: 79 lines out of 216
```

The number of lines to explain **more than doubles** when the thresholds are lowered: the threshold is a choice that sets the workload, and it must be written down and justified (and preferably applied to an aggregated grain, where there is less noise).

**Solution 7.4.** Average budget price: \$30. Volume: $(100-100)\times30=0$. Mix: $(60-50)\times20+(40-50)\times40=200-400=-200$. Price: 0. Total $-200$; check: actual $1{,}200+1{,}600=2{,}800$ against a budget of $1{,}000+2{,}000=3{,}000$, or $-200$. Neither the prices nor the total number of units move, so the **whole** variance is a mix effect: more of the cheap product was sold, and less of the expensive one.

```python
ex = pd.DataFrame({"p": ["A", "B"], "quantity_budget": [50, 50], "quantity_actual": [60, 40],
                   "revenue_budget": [1000, 2000], "revenue_actual": [1200, 1600]})
print({k: round(v, 1) for k, v in O.pvm_revenue(ex, ["p"]).items()})
```
<!--output-->
```text
{'volume': 0.0, 'mix': -200.0, 'price': 0.0, 'total': -200.0, 'variance': -200.0}
```

**Solution 7.5.** Only the price of A changes ($+2$ dollars on 50 units): price effect $=50\times2=+100$ dollars. The quantities are unchanged: no volume effect and no mix effect.

```python
ex2 = pd.DataFrame({"p": ["A", "B"], "quantity_budget": [50, 50], "quantity_actual": [50, 50],
                    "revenue_budget": [1000, 2000], "revenue_actual": [1100, 2000]})
print({k: round(v, 1) for k, v in O.pvm_revenue(ex2, ["p"]).items()})
```
<!--output-->
```text
{'volume': 0.0, 'mix': 0.0, 'price': 100.0, 'total': 100.0, 'variance': 100.0}
```

**Solution 7.6.** We start from volume + mix:

$$(Q_a-Q_b)P_b^{\text{avg}}+\sum_i(Q_{a,i}-Q_as_{b,i})P_{b,i}.$$

Since $\sum_i Q_as_{b,i}P_{b,i}=Q_aP_b^{\text{avg}}$, the mix equals $\sum_iQ_{a,i}P_{b,i}-Q_aP_b^{\text{avg}}$. The sum is therefore

$$\sum_iQ_{a,i}P_{b,i}-Q_bP_b^{\text{avg}}=\sum_iQ_{a,i}P_{b,i}-\sum_iQ_{b,i}P_{b,i},$$

because $Q_bP_b^{\text{avg}}=\sum_iQ_{b,i}P_{b,i}$. Adding the price effect $\sum_iQ_{a,i}(P_{a,i}-P_{b,i})$, we get $\sum_iQ_{a,i}P_{a,i}-\sum_iQ_{b,i}P_{b,i}$: the total variance. $\square$ A numerical check on 1,000 random draws of three products:

```python
rng = np.random.default_rng(3)
ok = True
for _ in range(1000):
    d = pd.DataFrame({"p": [0, 1, 2], "quantity_budget": rng.integers(10, 100, 3),
                      "quantity_actual": rng.integers(10, 100, 3)})
    d["revenue_budget"] = d["quantity_budget"] * rng.uniform(5, 50, 3)
    d["revenue_actual"] = d["quantity_actual"] * rng.uniform(5, 50, 3)
    r = O.pvm_revenue(d, ["p"])
    ok &= abs(r["total"] - r["variance"]) < 1e-6
print("identity verified on 1,000 draws:", bool(ok))
```
<!--output-->
```text
identity verified on 1,000 draws: True
```

**Solution 7.7.** We apply the function to each category, channel by channel.

```python
for c in ("Garden", "Décor"):
    r = O.pvm_revenue(bud[bud["category"] == c], ["channel"])
    print(f"{c:7s}", {k: round(v) for k, v in r.items()})
```
<!--output-->
```text
Garden  {'volume': 23042, 'mix': 217, 'price': 4211, 'total': 27469, 'variance': 27469}
Décor   {'volume': -9576, 'mix': -87, 'price': -747, 'total': -10410, 'variance': -10410}
```

For **Garden**, the variance is positive and mostly a volume effect; for **Décor**, it is negative and the volume effect is again the largest, with a very small price effect. The conclusion is that Décor's variance is a matter of **quantities** (customers buy less of it than planned, especially in the Shop: −10.3% in section 7.1), not of price.

**Solution 7.8.** (a) *Weather*: "there were more rainy days in 2025 than in 2024"; test: compare the number of rainy days; refuted if 2025 has fewer (which is the case). (b) *Stockouts*: "product-days out of stock are more frequent in 2025 than in 2024"; test: compare the rates; refuted if the rate did not go up; impossible here for lack of 2024 data. (c) *Shift*: "among customers active in both years, the share of orders placed in the Shop has fallen"; test: compare the shares, with an interval; refuted if the share has not fallen (an interval above zero, or tight around zero). Here the interval lies entirely below zero: the hypothesis holds. Careful: a **wide** interval containing zero would not have refuted anything; it would have left the question open.

**Solution 7.9.** (1) Why does margin exceed the budget by 8.6%? Because volume is higher and the margin per unit is larger. (2) Why is the margin per unit larger? Because of the price (\$3,783 before tax) and above all the cost (\$17,275). (3) Why is the cost lower than planned? Because the budget assumed +3.1% and the cost rose by only 0.8%. (4) Why that assumption? The budget raised the margin of 2024 by the same percentage as revenue, which amounts to assuming a rising cost; nothing says whether that was intended (unproven). (5) Why did nobody notice? To be asked, and documented. The first three levels rest on figures; the last two do not.

**Solution 7.10.** Risks: (1) **after this, therefore because of this**: advertising increased *and* the Shop declined, with no proven link; (2) a possible **common cause** (season, changing habits); (3) the claim is **causal** whereas the data are observational; (4) only one mechanism is put forward. Data to ask for: the **advertising spend** by month compared with the Website's **share**, the **behavior of the same customers** before and after a campaign, and ideally an **experiment** (a campaign tested in one region or period and not in the other). The test would be: does the share of orders placed in the Shop by exposed customers fall more than the share for unexposed customers?
