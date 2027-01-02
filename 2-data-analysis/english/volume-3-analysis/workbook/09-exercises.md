# Chapter 9: ➕ Financial Analysis — exercises and applications

> 🧭 This workbook chapter extends chapter 9 of the book (supplementary). The **applications** are small guided studies on the shop's simulated accounts (monthly income statement, annual balance sheet); you redo them step by step, then go further in the "Your turn" parts. The **exercises** (⭐ easy, ⭐⭐ medium, ⭐⭐⭐ longer) each point to a section of the book; their **solutions** are at the end. The accounts are **simulated and simplified** (example sales tax of 20%, net income approximated at 70% of operating income, balance sheet balanced by construction): nothing here is accounting or tax advice.

A first cell loads the libraries and the files; the others reuse the names it defines.

```python
import os, sys, warnings
import numpy as np, pandas as pd, statsmodels.api as sm
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch09 as O          # loading, accounts, ratios, cost regression, break-even point, channels

pd.options.display.width = 150
pd.options.display.max_columns = 20
inc, bal, orders, lines, prod, camp, bm = O.load()
ann = O.annual(inc)
bs = bal.set_index("year")
fmt = lambda x, nd=0: f"{x:,.{nd}f}"
print(len(inc), "months of accounts |", len(bal), "balance sheets |", fmt(len(orders)), "orders |",
      fmt(len(lines)), "order lines")
```
<!--output-->
```text
36 months of accounts | 3 balance sheets | 36,395 orders | 83,905 order lines
```

## Applications

### Application 9.1 — Cross-checking the accounts with the sales (section 9.1)

**Goal.** Make sure that the revenue in the income statement is found again in the database, then that the balance sheet balances.

**Step 1: rebuild revenue before tax** from the order lines (amounts with tax, divided by 1.2).

```python
sales = O.monthly_sales(orders, lines)
gap = inc.set_index("month")["revenue_before_tax"] - sales
print("largest absolute gap: $" + str(round(gap.abs().max(), 2)),
      "| average gap: $" + str(round(gap.mean(), 3)))
```
<!--output-->
```text
largest absolute gap: $0.49 | average gap: $0.007
```

**Step 2: measure the effect of a wrong tax rate.** If we divided by 1.196 instead of 1.2, what relative gap would we get?

```python
wrong_sales = sales * 1.2 / 1.196
rel = (wrong_sales / inc.set_index("month")["revenue_before_tax"] - 1) * 100
print("average relative gap with a sales tax of 19.6%:", round(rel.mean(), 2), "%")
```
<!--output-->
```text
average relative gap with a sales tax of 19.6%: 0.33 %
```

**Step 3: check that the balance sheet balances.**

```python
assets = bs[["net_fixed_assets", "inventory", "receivables", "cash"]].sum(axis=1)
liab_equity = bs[["equity", "loan", "payables", "other_liabilities"]].sum(axis=1)
print((assets - liab_equity).to_dict())
```
<!--output-->
```text
{2023: 0, 2024: 1, 2025: 0}
```

**Your turn.** (1) In which month is the absolute gap largest, and why is it not zero? (2) Do you trust an income statement whose revenue is 0.35% away from the database? What would you do? (3) Is a \$1 gap between assets and liabilities plus equity an error?

### Application 9.2 — Computing the ratios from the accounts (section 9.2)

**Goal.** Redo the ratios of profitability, operating cycle, and strength **without** the book's function, to understand each denominator.

**Step 1: margins.**

```python
margin = pd.DataFrame({"gross_margin_rate": ann["gross_margin"] / ann["revenue_before_tax"],
                       "operating_margin_rate": ann["operating_income"] / ann["revenue_before_tax"]})
print((margin * 100).round(1).T)
```
<!--output-->
```text
year                   2023  2024  2025
gross_margin_rate      36.4  36.4  37.8
operating_margin_rate   1.8   1.8   3.6
```

**Step 2: inventory, payment periods, and WCR.**

```python
turnover = ann["purchases"] / bs["inventory"]
customer_days = bs["receivables"] / ann["revenue_before_tax"] * 365
supplier_days = bs["payables"] / ann["purchases"] * 365
wcr = bs["inventory"] + bs["receivables"] - bs["payables"]
print(pd.DataFrame({"turnover": turnover, "days of inventory": 365 / turnover, "customer period": customer_days,
                    "supplier period": supplier_days, "WCR": wcr}).round(1).T)
```
<!--output-->
```text
year                  2023      2024      2025
turnover               4.4       4.3       4.2
days of inventory     83.0      84.6      86.3
customer period       10.6      10.6      10.6
supplier period       42.6      42.6      42.6
WCR                94583.0  101762.0  114186.0
```

**Step 3: return on equity and its breakdown into three factors** (net margin × asset turnover × financial leverage, known as the DuPont analysis).

```python
net = 0.7 * ann["operating_income"]                     # approximate net income
total_assets = bs[["net_fixed_assets", "inventory", "receivables", "cash"]].sum(axis=1)
roe = net / bs["equity"]
factors = pd.DataFrame({"net margin": net / ann["revenue_before_tax"],
                        "asset turnover": ann["revenue_before_tax"] / total_assets,
                        "leverage": total_assets / bs["equity"]})
factors["product"] = factors.prod(axis=1)
print(pd.concat([factors, roe.rename("ROE")], axis=1).round(3).T)
```
<!--output-->
```text
year             2023   2024   2025
net margin      0.013  0.012  0.025
asset turnover  2.502  2.592  2.704
leverage        2.344  2.196  2.020
product         0.073  0.071  0.138
ROE             0.073  0.071  0.138
```

**Your turn.** (1) Between 2024 and 2025, which of the three factors explains the rise in return on equity? (2) Compute the current ratio assuming that \$30,000 of the loan is due within one year instead of \$15,000: does the conclusion change? (3) Why is the customer payment period of 10.6 days identical in all three years, and what would we say if it increased?

### Application 9.3 — Separating fixed and variable costs (section 9.3)

**Goal.** Estimate, cost line by cost line, the part that follows revenue, then compute the break-even point.

**Step 1: one regression per cost line** (36 months).

```python
X = sm.add_constant(inc["revenue_before_tax"])
cost_lines = ["purchases", "staff_costs", "rent_utilities", "marketing", "delivery", "bank_fees", "other_costs"]
fits = {c: sm.OLS(inc[c], X).fit() for c in cost_lines}
res = {c: (m.params["revenue_before_tax"], m.rsquared) for c, m in fits.items()}
print(pd.DataFrame(res, index=["slope", "R2"]).T.round(3))
```
<!--output-->
```text
                slope     R2
purchases       0.610  0.989
staff_costs     0.046  0.923
rent_utilities  0.002  0.057
marketing       0.043  0.595
delivery        0.033  0.929
bank_fees       0.018  1.000
other_costs     0.003  0.118
```

**Step 2: the 2025 break-even point**, treating marketing as a fixed cost.

```python
x = ann.loc[2025]
b_staff = sm.OLS(inc["staff_costs"], X).fit().params["revenue_before_tax"]
vc = (x["purchases"] - x["stock_change"]) + x["delivery"] + x["bank_fees"] + b_staff * x["revenue_before_tax"]
fc = x["total_expenses"] - x["delivery"] - x["bank_fees"] - b_staff * x["revenue_before_tax"]
be = O.break_even(x["revenue_before_tax"], vc, fc)
print("contribution margin rate:", round(be["cm_rate"] * 100, 1),
      "% | break-even point: $" + fmt(be["break_even"]),
      "| margin of safety:", round(be["margin_of_safety"] * 100, 1), "% | leverage:", round(be["leverage"], 1))
```
<!--output-->
```text
contribution margin rate: 28.5 % | break-even point: $963,968 | margin of safety: 12.7 % | leverage: 7.9
```

**Step 3: treat marketing as variable** (slope of \$0.043 per dollar of revenue) and recompute the break-even point.

```python
b_mkt = sm.OLS(inc["marketing"], X).fit().params["revenue_before_tax"]
vc2, fc2 = vc + b_mkt * x["revenue_before_tax"], fc - b_mkt * x["revenue_before_tax"]
be2 = O.break_even(x["revenue_before_tax"], vc2, fc2)
print("break-even point if marketing is variable: $" + fmt(be2["break_even"]), "| margin of safety:",
      round(be2["margin_of_safety"] * 100, 1), "%")
```
<!--output-->
```text
break-even point if marketing is variable: $939,403 | margin of safety: 14.9 %
```

**Your turn.** (1) By how much does the break-even point change between the two treatments of marketing, and which is the more cautious for a budget? (2) Compute the break-even point as a number of orders, with the 2025 average order value before tax. (3) Why is the slope of rent not exactly zero?

### Application 9.4 — Profitability by channel and allocation keys (section 9.3)

**Goal.** See how the choice of an allocation key changes a channel's income, and why the contribution is more reliable.

**Step 1: contribution and income by channel** with the book's two keys.

```python
g, tot = O.channel_profitability(orders, lines, prod, inc, camp)
print(g[["revenue_before_tax", "gross_margin", "contribution", "income_revenue_key",
         "income_orders_key"]].round(0).astype(int))
```
<!--output-->
```text
         revenue_before_tax  gross_margin  contribution  income_revenue_key  income_orders_key
channel                                                                                       
Shop                 467478        177622        169207               62194              62975
Social               121729         46392         15683              -12183             -12154
Website              514763        195003        109595               -8242              -9052
```

**Step 2: a third key, gross margin.** Let us allocate the shared costs in proportion to gross margin.

```python
shared = tot["staff_costs"] + tot["rent_utilities"] + tot["depreciation"] + tot["other_costs"]
g["income_margin_key"] = g["contribution"] - g["gross_margin"] / g["gross_margin"].sum() * shared
print(g[["contribution", "income_revenue_key", "income_orders_key", "income_margin_key"]].round(0).astype(int))
```
<!--output-->
```text
         contribution  income_revenue_key  income_orders_key  income_margin_key
channel                                                                        
Shop           169207               62194              62975              62080
Social          15683              -12183             -12154             -12297
Website        109595               -8242              -9052              -8014
```

**Step 3: reconciliation with the company's income.**

```python
total = g["income_revenue_key"].sum()
oi, sc = ann.loc[2025, "operating_income"], ann.loc[2025, "stock_change"]
print("in dollars: sum of the incomes by channel", fmt(total), "| operating income", fmt(oi),
      "| stock change", fmt(sc), "| remainder", fmt(total + sc - oi))
```
<!--output-->
```text
in dollars: sum of the incomes by channel 41,769 | operating income 39,879 | stock change -1,888 | remainder 2
```

**Your turn.** (1) Does the conclusion "the website loses money" depend on the key? (2) If closing the `Social` channel made it possible to save 30% of the shared costs charged to it, should we close it? (3) Reassign marketing differently (all of it to the website) and look at the contribution of `Social`.

### Application 9.5 — A price increase or a volume increase? (section 9.3)

**Goal.** Put numbers on the effect of a price increase and of a volume increase, then look for the fall in volume that cancels the gain from a price increase.

**Step 1: the two levers.**

```python
rev = x["revenue_before_tax"]
tied_to_rev = x["bank_fees"] + b_staff * rev            # costs proportional to revenue
price = 0.01 * (rev - tied_to_rev)
volume = 0.01 * (rev - vc)
print("+1% of price: $" + fmt(price), "| +1% of volume: $" + fmt(volume), "| ratio:", round(price / volume, 2))
```
<!--output-->
```text
+1% of price: $10,328 | +1% of volume: $3,145 | ratio: 3.28
```

**Step 2: a 3% price increase: what fall in volume offsets it?** After a price increase of $p$, revenue is multiplied by $(1+p)$ and the cost of the goods does not change; a fall in volume of $q$ removes $q$ from all sales and all variable costs.

```python
p = 0.03
gain = p * (rev - tied_to_rev)
def income(p, q):
    rev_ = rev * (1 + p) * (1 - q)
    goods_delivery = ((x["purchases"] - x["stock_change"]) + x["delivery"]) * (1 - q)
    vc_ = goods_delivery + (x["bank_fees"] + b_staff * rev) * (1 + p) * (1 - q)
    return rev_ - vc_ - fc
q_zero = next(q for q in np.arange(0, 0.2, 0.0005) if income(p, q) <= income(0, 0))
print("gain from a 3% price increase at constant volume: $" + fmt(gain),
      "| fall in volume that cancels it:", round(q_zero * 100, 1), "%")
```
<!--output-->
```text
gain from a 3% price increase at constant volume: $30,985 | fall in volume that cancels it: 9.0 %
```

**Your turn.** (1) What does this threshold become if the price increase is 1%? (2) Comment: "is a 5% fall in volume after a 3% price increase acceptable?" (3) Why is this analysis really a first step toward the sensitivity analysis of chapter 13?

## Exercises

### Exercise 9.1 ⭐ — A waterfall by hand (section 9.1)

A store has revenue before tax of \$240,000, purchases of goods of \$150,000, and a stock change of −\$5,000 (inventory has fallen). Its operating expenses total \$70,000. Compute the gross margin, its rate, and the operating income.

### Exercise 9.2 ⭐ — Margin or markup? (section 9.1)

An item bought for \$60 before tax is sold for \$120 with tax (sales tax of 20%). Compute its selling price before tax, its margin, its markup rate (on the purchase cost), and its margin rate (on the selling price).

### Exercise 9.3 ⭐⭐ — A balance sheet to balance (section 9.1)

A balance sheet shows: net fixed assets \$80,000, inventory \$120,000, receivables \$30,000, equity \$150,000, loan \$50,000, payables \$60,000, other liabilities \$40,000. What cash balances the balance sheet? What is the balance sheet total?

### Exercise 9.4 ⭐ — Turnover and payment periods by hand (section 9.2)

A store has a year-end inventory of \$80,000, annual purchases of \$400,000, receivables of \$20,000 for revenue of \$480,000, and payables of \$50,000. Compute the inventory turnover, the days of inventory, the customer payment period, and the supplier payment period.

### Exercise 9.5 ⭐⭐ — Growth consumes cash (section 9.2)

With the 2025 accounts, suppose that revenue increases by 10% in 2026 and that inventory, receivables, and payables increase in the same proportion. By how much does the WCR increase? What share of the approximate net income of 2025 does this represent?

### Exercise 9.6 ⭐⭐ — Breaking down a return (section 9.2)

A store has revenue of \$800,000, net income of \$24,000, total assets of \$400,000, and equity of \$160,000. Compute its net margin, its asset turnover, its financial leverage, and its return on equity; check that the product of the first three gives the last.

### Exercise 9.7 ⭐ — A break-even point by hand (section 9.3)

A store has fixed costs of \$60,000 a year and a contribution margin rate of 30%. Compute its break-even point. If its revenue is \$250,000, what are its income, its margin of safety, and its operating leverage?

### Exercise 9.8 ⭐⭐⭐ — The cost of a delivery (section 9.3)

Delivery costs concern only the orders of the `Website` and `Social` channels. Estimate by regression the variable cost **per delivered order** from the 36 months of accounts, and compare it with the regression on revenue. Which explanation is the more faithful?

### Exercise 9.9 ⭐⭐ — Close or keep a channel? (section 9.3)

For the `Social` channel in 2025, say what changes in the company's income if we close it, under three assumptions: (a) no shared cost is saved; (b) 30% of the shared costs charged to it ("revenue" key) are really saved; (c) 60% are. From what share of savings does closing become worthwhile?

## Solutions

### Solution 9.1

Gross margin $=240{,}000-150{,}000+(-5{,}000)=85{,}000$ dollars (a falling inventory means that we sold items bought earlier: their cost is added to the cost of the year's purchases). Gross margin rate $=85{,}000/240{,}000=35.4\%$. Operating income $=85{,}000-70{,}000=15{,}000$ dollars, or an operating margin rate of $6.25\%$.

### Solution 9.2

Selling price before tax $=120/1.2=100$ dollars. Margin $=100-60=40$ dollars. Markup rate (on the cost) $=40/60=66.7\%$; margin rate (on the selling price) $=40/100=40\%$. Both say the same thing with different denominators: always state which one.

### Solution 9.3

Assets without cash are $80{,}000+120{,}000+30{,}000=230{,}000$ dollars; liabilities and equity are $150{,}000+50{,}000+60{,}000+40{,}000=300{,}000$ dollars. The cash that balances is therefore $300{,}000-230{,}000=70{,}000$ dollars, and the balance sheet total is \$300,000.

### Solution 9.4

Turnover $=400{,}000/80{,}000=5$; days of inventory $=365/5=73$; customer payment period $=20{,}000/480{,}000\times365=15.2$ days; supplier payment period $=50{,}000/400{,}000\times365=45.6$ days. The store pays its suppliers 45.6 days after delivery and sells its inventory in 73 days: it therefore finances about 27 days of inventory with its own money (not counting the customer payment period).

### Solution 9.5

The 2025 WCR is \$114,186; if its three components increase by 10%, it increases by 10%, or \$11,419, which is 40.9% of the approximate net income of \$27,915. **Growth costs financing**: even a profitable company must find the money to pay for the additional inventory.

```python
wcr25 = bs.loc[2025, "inventory"] + bs.loc[2025, "receivables"] - bs.loc[2025, "payables"]
print(round(wcr25), round(0.10 * wcr25), round(0.10 * wcr25 / (0.7 * ann.loc[2025,
                                                                             "operating_income"]) * 100, 1))
```
<!--output-->
```text
114186 11419 40.9
```

### Solution 9.6

Net margin $=24{,}000/800{,}000=3.0\%$; asset turnover $=800{,}000/400{,}000=2.0$; financial leverage $=400{,}000/160{,}000=2.5$; return on equity $=24{,}000/160{,}000=15\%$. Product: $0.03\times2.0\times2.5=0.15$. We read that the return comes from three distinct sources: what we earn per dollar sold, the speed at which assets produce sales, and the share of debt in the financing.

### Solution 9.7

Break-even point $=60{,}000/0.30=200{,}000$ dollars. For \$250,000 of revenue, the contribution margin is $0.30\times250{,}000=75{,}000$ dollars, hence an income of $75{,}000-60{,}000=15{,}000$ dollars. Margin of safety $=(250{,}000-200{,}000)/250{,}000=20\%$. Operating leverage $=75{,}000/15{,}000=5$: +1% of revenue gives +5% of income.

### Solution 9.8

We regress monthly delivery costs on the number of orders delivered in the month (`Website` and `Social`).

```python
deliv = orders[orders["channel"] != "Shop"].assign(month=lambda d: d["order_date"].str[:7])
deliv = deliv.groupby("month").size().rename("delivered_orders")
d = inc.set_index("month").join(deliv)
m_ord = sm.OLS(d["delivery"], sm.add_constant(d["delivered_orders"])).fit()
m_rev = sm.OLS(d["delivery"], sm.add_constant(d["revenue_before_tax"])).fit()
print("cost per delivered order: $" + f"{m_ord.params['delivered_orders']:.2f}", "| R2:",
      round(m_ord.rsquared, 3), "| R2 on revenue:", round(m_rev.rsquared, 3))
```
<!--output-->
```text
cost per delivered order: $4.20 | R2: 1.0 | R2 on revenue: 0.929
```

The cost per delivered order is \$4.20 with an $R^2$ of 1.00 (the built-in truth is \$4.20 per delivered order), against an $R^2$ of 0.93 for the regression on revenue. Delivery follows the **number of orders delivered**, not revenue: it is a variable cost **per order**, which weighs more heavily on small orders. It is a good example of how a badly chosen *cost driver* (revenue) gives a less faithful explanation than the right one (delivered orders).

### Solution 9.9

The contribution of `Social` is \$15,683; the share of shared costs charged to it ("revenue" key) is \$27,866. If we close the channel: (a) no shared cost saved: the company's income falls by \$15,683; (b) 30% saved (\$8,360): it falls by $15{,}683-8{,}360=7{,}323$ dollars; (c) 60% saved (\$16,719): it rises by $16{,}719-15{,}683=1{,}036$ dollars. Closing becomes worthwhile from a saving of $15{,}683/27{,}866=56.3\%$ of the shared costs charged: that is the question to ask the teams ("which costs really disappear?"), not the allocation key.

```python
g, tot = O.channel_profitability(orders, lines, prod, inc, camp)
contrib, common = g.loc["Social", "contribution"], g.loc["Social", "shared_by_revenue"]
print(round(contrib), round(common), {p: round(p * common - contrib) for p in (0, 0.3, 0.6)},
      round(contrib / common * 100, 1))
```
<!--output-->
```text
15683 27866 {0: -15683, 0.3: -7323, 0.6: 1036} 56.3
```

## Hints for the applications

**Application 9.1.** (1) The month with the largest gap is October 2024, with \$0.49: the accounts are rounded to the dollar, and the sales in the database are divided by 1.2 without rounding. (2) With a tax rate of 19.6% instead of 20%, the average relative gap is 0.33%: it is a **systematic** gap, with the same sign every month, which points to a wrong rate. Look for the cause of a gap of this size (tax rate, sales at a reduced rate, forgotten channel) before analyzing. (3) A one-dollar balance gap comes from rounding; there is no error.

**Application 9.2.** (1) Between 2024 and 2025, the net margin doubles (from 1.2% to 2.5%), asset turnover improves (from 2.59 to 2.70), and leverage falls (from 2.20 to 2.02): the rise in the return comes from the **margin**, despite less debt. (2) With \$30,000 of the loan due within one year, the current ratio falls from 2.04 to 1.87: it stays above 1, and the conclusion is the same. (3) The customer payment period is constant because receivables were made proportional to sales; if it increased, customers would be paying later and the working capital requirement would grow.

**Application 9.3.** (1) The break-even point goes from \$963,968 to \$939,403 (−2.5%) when marketing is treated as variable; treating marketing as fixed is more **cautious** for a budget (higher break-even point, margin of safety of 12.7% instead of 14.9%). (2) 963,968 / 85.27 ≈ 11,304 orders. (3) Rent went up in a single step, in January 2025 (from \$5,100 to \$5,400 a month), the year in which sales grew: the slope (\$0.002) is an artifact, with an $R^2$ of 0.06.

**Application 9.4.** (1) No: the website shows a loss with all three keys (−\$8,242, −\$9,052, and −\$8,014). (2) The saving must exceed 56.3% of the shared costs charged (exercise 9.9): 30% is not enough. (3) If all marketing is assigned to the website, the contribution of the website falls to \$87,066 and that of `Social` rises to \$38,212: the contribution **depends on the direct assignment**, which must therefore be justified.

**Application 9.5.** (1) For a 1% price increase, the fall in volume that cancels the gain is 3.2%; for 3%, 9.0% (a loss of volume equal to about three times the price increase). (2) After +3% of price and −5% of volume, income is **still \$13,712 higher** than at the start: the increase is worthwhile as long as volume does not fall by more than 9%. (3) Because we vary **two uncertain parameters** (price, volume) and look for the tipping point: this is exactly a sensitivity calculation.
