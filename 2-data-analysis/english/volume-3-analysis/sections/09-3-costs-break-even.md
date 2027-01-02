## 9.3 Cost analysis and the break-even point

Why did \$112,751 of additional revenue leave only \$22,280 of income? Because **not all costs react to activity in the same way**: some follow sales, others fall due every month whatever happens. Separating the two is the central move of cost analysis, and it leads to three practical questions: from what revenue do we start making money? What is the margin of safety? Which channel really brings in money?

### 9.3.1 Fixed costs and variable costs

A **variable cost** increases when activity increases (goods, payment fees, delivery); a **fixed cost** does not depend on activity in the short term (rent, depreciation, most salaries). The border is often blurred: a salary can be fixed by contract and variable through overtime; advertising spend is fixed **once it is decided**, but it is chosen according to the season.

Rather than sorting by intuition, we can **measure**: for each cost line, we look at how the monthly spending varies with the month's revenue, using a linear regression on the 36 months:

$$\text{cost}_{\text{month}} = a + b\times \text{revenue}_{\text{month}}.$$

The slope $b$ is the **variable part** (the cents of cost per dollar of revenue), the constant $a$ the **fixed part per month**.

```python
r = reg[["slope", "constant", "r2", "ci_low", "ci_high"]].copy()
r.index = ["Purchases", "Staff", "Rent", "Marketing", "Delivery", "Bank fees", "Depreciation", "Other costs"]
print(r.drop(index="Depreciation").round(3).to_string())
```
<!--output-->
```text
             slope  constant     r2  ci_low  ci_high
Purchases    0.610  1832.130  0.989   0.587    0.633
Staff        0.046  7178.626  0.923   0.042    0.051
Rent         0.002  5070.676  0.057  -0.001    0.004
Marketing    0.043  1524.341  0.595   0.030    0.055
Delivery     0.033  -486.180  0.929   0.029    0.036
Bank fees    0.018    -0.246  1.000   0.018    0.018
Other costs  0.003  1771.860  0.118   0.000    0.006
```

Each line reads as follows: **purchases** follow revenue at \$0.610 per dollar (confidence interval from 0.587 to 0.633) with an $R^2$ of 0.99: these are **almost purely variable** costs. **Bank fees** are \$0.018 per dollar, with no noise at all ($R^2=1.00$): a proportional commission. **Delivery** is variable (\$0.033, $R^2=0.93$). **Staff costs** have a fixed part of \$7,179 a month and a variable part of \$0.046 per dollar (from 0.042 to 0.051), which can be read as bonuses or overtime. **Rent**, **other costs**, and **depreciation** have a zero or negligible slope: they are **fixed**.

```python hide
X25 = sm.add_constant(pd.DataFrame({"revenue": inc["revenue_before_tax"], "in_2025": (inc["year"] == 2025).astype(float)}))
p25 = {c: sm.OLS(inc[c], X25).fit().params for c in ("staff_costs", "rent_utilities")}
assert round(p25["staff_costs"]["revenue"], 3) == 0.044 and abs(p25["rent_utilities"]["revenue"]) < 1e-6
```

**Marketing** calls for caution: its slope is \$0.043 per dollar, but its $R^2$ is only 0.60. This is not a mechanical link between sales and advertising: the spending is **decided according to the calendar** (higher in November, December, and the spring), precisely when sales are strong. Treating it as variable would amount to believing that sales **cause** the spending; we will therefore treat it as a **fixed** cost over the year (a budget decision), while keeping in mind that this is a modeling choice.

> ⚠️ **Pitfall: a slope is not a law.** The regression describes **what happened** over 36 months, with the roundings and the seasons. It assumes that the relationship is linear and stable; a new lease or a renegotiated commission would make it wrong. And, like any estimate, it has a confidence interval: that of staff costs goes from 0.042 to 0.051, a factor of 1.2 between the bounds. Finally, anything that changes **at the same time** as sales gets mixed in: staff costs and rent went up in January 2025, the year in which sales grew. If we isolate that step (with a variable equal to 1 in 2025), the slope of staff costs falls to 0.044 and that of rent to zero.

### 9.3.2 The contribution margin and the break-even point

With this separation, we obtain two quantities:

- the **variable costs** of 2025: purchases net of the stock change, delivery, bank fees, and the variable part of staff costs (\$0.046 per dollar of revenue), which add up to \$789,506, or **71.5%** of revenue;
- the **fixed costs** of 2025: everything else (rent, marketing, depreciation, other costs, and the fixed part of staff costs), or \$274,584.

The **contribution margin** is revenue minus variable costs: it is what is left **to pay the fixed costs**, and then to make the income. Its **rate** is $1-0.715=28.5\%$: out of each dollar sold, 28.5 cents contribute to the fixed costs.

The **break-even point** is the revenue at which the contribution margin exactly covers the fixed costs, in other words at which the income is zero:

$$\text{revenue}^{*}=\frac{\text{fixed costs}}{\text{contribution margin rate}}.$$

Why this formula? Write $S$ for revenue, $m$ for the contribution margin rate, and $F$ for the fixed costs. Operating income is $R=mS-F$. It is zero when $S=F/m$.

```python
x = ann.loc[2025]
staff_var = reg.loc["staff_costs", "slope"] * x["revenue_before_tax"]          # variable part of staff costs
vc = (x["purchases"] - x["stock_change"]) + x["delivery"] + x["bank_fees"] + staff_var
fc = x["total_expenses"] - x["delivery"] - x["bank_fees"] - staff_var
be = O.break_even(x["revenue_before_tax"], vc, fc)
vc_share, cm_pct = fmt(vc / x["revenue_before_tax"] * 100, 1), fmt(be["cm_rate"] * 100, 1)
print("variable costs: $" + fmt(vc), "(" + vc_share + "% of revenue) | fixed costs: $" + fmt(fc))
print("contribution margin rate:", cm_pct + "% | break-even point: $" + fmt(be["break_even"]),
      "| check, operating income: $" + fmt(x["revenue_before_tax"] - vc - fc))
```
<!--output-->
```text
variable costs: $789,506 (71.5% of revenue) | fixed costs: $274,584
contribution margin rate: 28.5% | break-even point: $963,968 | check, operating income: $39,879
```

The break-even point of 2025 is **\$963,968** of revenue, against \$1,103,969 achieved. The check does return the operating income (\$39,879). In orders: with an average order value of \$85.27 before tax (\$1,103,969 for 12,946 orders), the break-even point corresponds to about **11,304 orders**, against 12,946 achieved.

```python hide
O.fig_break_even(x["revenue_before_tax"], vc, fc, be, "figures/ch09-break-even-2025.png")
```

![Revenue line (blue) and total cost line (red) against annual revenue in 2025: they cross at the break-even point, at \$964 thousand; the shop achieved \$1,104 thousand, above that point. Fixed costs (dashed), \$275 thousand, are the same whatever the revenue.](figures/ch09-break-even-2025.png)

> 💡 **Intuition.** Below the break-even point, each dollar of revenue **reduces the loss** by 28.5 cents; above it, each dollar **increases the profit** by 28.5 cents. The total cost line is less steep than the revenue line because variable costs take only 71.5% of each dollar: the difference is the margin that builds the income.

### 9.3.3 Margin of safety and operating leverage

Two indicators complete the break-even point.

The **margin of safety** is the share of revenue that could disappear before we reach the break-even point: $(S-S^{*})/S$, where $S^{*}$ is the break-even revenue. In 2025, it is **12.7%**: if revenue falls by more than 12.7% because we sell **fewer items**, the company loses money (with lower selling prices, the break-even point would come much sooner, because purchases would not decrease).

The **operating leverage** (or degree of operating leverage) is the ratio of the contribution margin to operating income: it says **by what percentage income moves when revenue moves by 1%**. In 2025, it is 7.9: +1% of revenue gives about +7.9% of income (and −1% gives −7.9%). The heavier the fixed costs and the closer we are to the break-even point, the larger the effect, in both directions.

```python
comp = {}
for yr in (2023, 2024, 2025):
    y = ann.loc[yr]
    sv_ = reg.loc["staff_costs", "slope"] * y["revenue_before_tax"]
    vc_ = (y["purchases"] - y["stock_change"]) + y["delivery"] + y["bank_fees"] + sv_
    fc_ = y["total_expenses"] - y["delivery"] - y["bank_fees"] - sv_
    comp[yr] = O.break_even(y["revenue_before_tax"], vc_, fc_) | {"fixed_costs": fc_,
                                                                  "revenue": y["revenue_before_tax"]}
print(pd.DataFrame(comp).T[["revenue", "fixed_costs", "break_even", "margin_of_safety",
                            "leverage"]].round(3).to_string())
```
<!--output-->
```text
        revenue  fixed_costs  break_even  margin_of_safety  leverage
2023   949111.0   244648.722  887600.830             0.065    15.430
2024   991218.0   251947.937  926493.471             0.065    15.314
2025  1103969.0   274583.882  963967.803             0.127     7.885
```

The three years can be compared: the break-even point goes from \$887,601 to \$963,968 (+8.6%), fixed costs from \$244,649 to \$274,584 (+12.2%), but revenue grew faster, so that the margin of safety **almost doubles** (from 6.5% to 12.7%) and operating leverage **is halved** (from 15.4 to 7.9). This is the second answer to the owner, and it says more than the margin rate alone: **the company has moved away from the cliff edge**. In 2023 and 2024, a 6.5% fall in sales would have been enough to wipe out the income; in 2025, it would take nearly twice that. What looks like a small profit is in fact a **less fragile** profit.

> 🧭 **In practice.** Operating leverage is a **magnifying glass**: it amplifies the good years and the bad ones. A seasonal business with heavy fixed costs (rent, salaries) is very sensitive: a failed December weighs on the whole year, because December alone brings in nearly half of the income.

### 9.3.4 Profitability by channel: the trap of allocation keys

The owner wants to know which channel (the shop, the website, social media) makes money. For each one, we compute the gross margin (sales before tax minus the purchase cost of the goods sold), then we take away its costs.

- Some costs are **direct**: delivery (the website and social media only), bank fees (in proportion to sales), marketing (we assign paid advertising and email spending to the website, and social media spending to the `Social` channel: this is an **assumption** of the chapter).
- Others are **shared**: staff, rent, depreciation, other costs. To charge them to the channels, we need an **allocation key**, in other words a choice.

The **contribution** of a channel is its gross margin minus its direct costs: it is what the channel brings toward paying the shared costs. The **income** of a channel is its contribution minus its share of the shared costs, which depends on the key.

```python
g, tot = O.channel_profitability(orders, lines, prod, inc, camp)
t = g[["revenue_before_tax", "gross_margin", "contribution", "income_revenue_key",
       "income_orders_key"]].round(0).astype(int)
t.columns = ["Revenue", "Gross margin", "Contribution", "Income (revenue key)", "Income (orders key)"]
print(t.to_string())
```
<!--output-->
```text
         Revenue  Gross margin  Contribution  Income (revenue key)  Income (orders key)
channel                                                                                
Shop      467478        177622        169207                 62194                62975
Social    121729         46392         15683                -12183               -12154
Website   514763        195003        109595                 -8242                -9052
```

```python hide
O.fig_channels(g, "figures/ch09-channels.png")
```

![Contribution and income by channel in 2025, with two allocation keys for the shared costs. The shop makes money in every case; the Social and Website channels show a loss with each key, while bringing in a positive contribution.](figures/ch09-channels.png)

The **shop** brings in \$169,207 of contribution and \$62,194 of income with the "revenue" key (\$62,975 with the "orders" key). **Social media** and the **website** each have a positive contribution (\$15,683 and \$109,595) but a **negative income** once their share of the shared costs is charged (−\$12,183 and −\$8,242 with the "revenue" key). The choice of key changes the numbers by a few hundred dollars (here, a loss of \$9,052 for the website with the "orders" key), but **not the conclusion**, because the two keys allocate the shared costs in almost the same way: the average order value is similar from one channel to the next (about \$85 before tax).

The question "should we close the social media channel?" shows the danger of reading income by channel: closing it **would remove its contribution of \$15,683**; the shared costs charged to it (\$27,866) would not disappear for all that (the rent stays the same). The company's income **would fall** by \$15,683 (less if some of these customers then bought through another channel), and would not rise by \$12,183. Conversely, if a reorganization makes it possible to remove a real part of the shared costs, the calculation changes. The practical rule: **to decide whether to keep or close a channel, look at the contribution (and what can really be saved), not at the income after allocation.**

The sum of the incomes by channel (\$41,769) differs from the company's operating income (\$39,879) by \$1,890: this is the **stock change** of −\$1,888, which is not assigned to any channel, plus \$2 of rounding.

> ⚠️ **Pitfall: allocation keys manufacture results.** Allocating by revenue amounts to saying that each dollar sold costs the same in staff and rent; allocating by orders says that each order costs the same. No key is "true." If two reasonable keys give opposite conclusions, the right question is not "which one should we choose?" but "**what does the contribution, which depends on no key, tell me?**".

### 9.3.5 A price increase or a volume increase?

The fixed cost / variable cost model lets us put numbers on two very different levers. A **1% price increase** at constant volume adds 1% to revenue **without adding** any purchases or deliveries; only the costs proportional to sales (bank fees, variable part of staff costs) increase. A **1% volume increase** adds 1% to revenue **and** 1% to all variable costs.

```python
rev25 = x["revenue_before_tax"]
tied_to_rev = x["bank_fees"] + reg.loc["staff_costs", "slope"] * rev25          # costs proportional to revenue
price = 0.01 * rev25 - 0.01 * tied_to_rev
volume = 0.01 * (rev25 - vc)
pct = lambda v: "(+" + fmt(v / x["operating_income"] * 100, 1) + "%)"
print("effect on operating income: +1% of price: $" + fmt(price), pct(price),
      "| +1% of volume: $" + fmt(volume), pct(volume))
```
<!--output-->
```text
effect on operating income: +1% of price: $10,328 (+25.9%) | +1% of volume: $3,145 (+7.9%)
```

**One point of price is worth three points of volume**: +1% of price brings in \$10,328 (+25.9% of income), +1% of volume \$3,145 (+7.9%), a ratio of 3.3. This is the most useful result of the chapter for a discussion with the owner: the 3% price increase made in 2025 probably contributed more to income than the rise in the number of orders. Be careful, though: a price increase **is not free**, because it can reduce volume; we then look for the fall in volume that cancels the gain, and that is the subject of sensitivity analysis (chapter 13).

> ✅ **Key takeaways.** Separating **fixed** and **variable** costs (by regression, with an interval) gives the **break-even point**, the **margin of safety**, and the **operating leverage**. To judge a channel or a product, look at its **contribution** rather than its income after an allocation key, and keep in mind that **one point of price is worth far more than one point of volume** when variable costs are high.

> 📒 **Practice.** Workbook, chapter 9: applications 9.3 to 9.5 and exercises 9.7 to 9.9.
