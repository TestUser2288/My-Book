## 7.2 Breaking down a variance: price, volume, mix

### 7.2.1 Three questions inside one variance

When revenue exceeds the budget, three things may have happened, and they do not call for the same decisions.

- We **sold more units** than planned: this is the **volume** effect.
- We sold them at a **different price** than planned (a price increase, promotions): this is the **price** effect.
- We sold **a different combination** of products or channels, for example more of what is expensive and less of what is cheap: this is the **mix** effect.

The price-volume-mix breakdown splits the variance **exactly** between these three effects, so that their sum gives back the total variance to the dollar. It is the most useful tool of variance analysis, and also the most misunderstood, because its formulas look arbitrary. They are not: each one answers a precise question.

### 7.2.2 An example worked by hand

Three products, a budget, an actual.

| Product | Budget quantity | Budget price | Budget revenue | Actual quantity | Actual price | Actual revenue |
|---|---|---|---|---|---|---|
| A | 100 | \$10 | \$1,000 | 90 | \$10.50 | \$945 |
| B | 50 | \$20 | \$1,000 | 80 | \$20 | \$1,600 |
| C | 50 | \$30 | \$1,500 | 40 | \$33 | \$1,320 |
| **Total** | **200** | **\$17.50 on average** | **\$3,500** | **210** | **\$18.40 on average** | **\$3,865** |

The variance is $3{,}865-3{,}500=+365$ dollars. Let us break it down in three steps.

**Volume.** We sold $210-200=10$ more units. At what price should we value them? At the **average budget price**, \$17.50: $10\times17.5=+175$ dollars. This is the effect the extra units would have had if the product combination and the prices had stayed those of the budget.

**Mix.** With 210 units and the budget's combination (50% of A, 25% of B, 25% of C), we would have sold 105 A, 52.5 B, and 52.5 C. We sold 90, 80, and 40: −15 A, +27.5 B, −12.5 C. Each is valued **at the budget price**: $-15\times10+27.5\times20-12.5\times30=-150+550-375=+25$ dollars. The mix is slightly favorable: we sold proportionally less of A (the cheapest) and more of B, which slightly more than makes up for the drop in C (the most expensive).

**Price.** What is left is the price variance, valued on the **actual quantities**: $90\times(10.5-10)+80\times0+40\times(33-30)=45+0+120=+165$ dollars.

Total: $175+25+165=365$ dollars. Here is the check with the chapter's function (written so that the book and the workbook use the same formulas):

```python
ex = pd.DataFrame({"product": list("ABC"), "quantity_budget": [100, 50, 50],
                   "quantity_actual": [90, 80, 40],
                   "revenue_budget": [1000, 1000, 1500], "revenue_actual": [945, 1600, 1320]})
r = O.pvm_revenue(ex, ["product"])
print({k: round(v, 2) for k, v in r.items()})
print("sum of the effects = total variance:",
      round(r["volume"] + r["mix"] + r["price"], 6) == round(r["variance"], 6))
```
<!--output-->
```text
{'volume': 175.0, 'mix': 25.0, 'price': 165.0, 'total': 365.0, 'variance': 365.0}
sum of the effects = total variance: True
```

> 📐 **The formulas.** Let $Q$ be the quantities, $P$ the prices, $b$ the budget, $a$ the actual, $i$ the product (or the budget line), and $P_b^{\text{avg}}=\sum_i Q_{b,i}P_{b,i}/\sum_i Q_{b,i}$ the average budget price. Then
>
> $$\underbrace{(Q_a-Q_b)\,P_b^{\text{avg}}}_{\text{volume}}\;+\;\underbrace{\sum_i\bigl(Q_{a,i}-Q_a\,s_{b,i}\bigr)P_{b,i}}_{\text{mix}}\;+\;\underbrace{\sum_i Q_{a,i}\,(P_{a,i}-P_{b,i})}_{\text{price}}\;=\;\sum_i Q_{a,i}P_{a,i}-\sum_i Q_{b,i}P_{b,i},$$
>
> where $s_{b,i}=Q_{b,i}/Q_b$ is the share of product $i$ in the budgeted quantities. The sum of the first two terms is $\sum_i Q_{a,i}P_{b,i}-\sum_i Q_{b,i}P_{b,i}$ (because $\sum_i s_{b,i}P_{b,i}=P_b^{\text{avg}}$); adding the third gives the revenue variance. The identity is **exact**: that is what makes it useful.

### 7.2.3 Applying it to the revenue variance

What are the "products" of the breakdown? The **lines** of the budget: here, a line is a *category × channel* pair. We apply the function to the 2025 budget.

```python
rev = O.pvm_revenue(bud, ["category", "channel"])
print({k: round(v) for k, v in rev.items()})
q_budget, q_actual = bud["quantity_budget"].sum(), bud["quantity_actual"].sum()
print("quantities: budget", int(q_budget), "| actual", int(q_actual), "| variance",
      round((q_actual / q_budget - 1) * 100, 1), "%")
```
<!--output-->
```text
{'volume': 40344, 'mix': 1180, 'price': 4540, 'total': 46064, 'variance': 46064}
quantities: budget 34706 | actual 35801 | variance 3.2 %
```

**Reading the result.** Of the \$46,064 revenue variance, **volume** accounts for \$40,344 (about 88%), **price** for \$4,540 (10%), and **mix** for \$1,180 (3%: because of rounding, the shares add up to 101%). The shop sold 3.2% more units than planned; the rest is modest.

Most of the revenue variance is a **volume effect**: more units were sold than planned, at roughly the expected price. The price effect is modest, the mix effect almost negligible.

We can also break the variance down **channel by channel**: we replace "category × channel" with "category" inside each channel. It turns out that the overall breakdown was hiding very different stories.

```python
pvm_by_channel = {channel: O.pvm_revenue(d, ["category"]) for channel, d in bud.groupby("channel")}
print(pd.DataFrame(pvm_by_channel).T.round(0).to_string())
```
<!--output-->
```text
          volume     mix   price    total  variance
Shop    -41306.0  1845.0   649.0 -38813.0  -38813.0
Social    5162.0   966.0  1486.0   7614.0    7614.0
Website  76454.0 -1596.0  2405.0  77263.0   77263.0
```

**Reading the result.** The Shop is \$38,813 short, including **\$41,306** of unfavorable volume effect (price and mix offset \$2,494 of it); the Website is \$77,263 ahead, including **\$76,454** of volume effect. In both channels, the variance is almost entirely a matter of **number of units**, not of price: what sets the channels apart is not the price list but the quantity sold.

Each channel's volume is valued here at **its own** average price, so the three volume effects add up to \$40,310 and not \$40,344: the missing −\$34 is the mix effect *between* channels (it comes back in 7.2.6). The total variances, on the other hand, do add up to \$46,064.

### 7.2.4 Applying it to the margin variance

Margin breaks down in the same way, with the price replaced by the **unit margin**: volume (more units at the same profit per unit), mix (a more or less profitable combination), and unit margin (each unit brings in more or less).

```python
mg = O.pvm_margin(bud, ["category", "channel"])
print({k: round(v) for k, v in mg.items()})
```
<!--output-->
```text
{'volume': 12177, 'mix': -173, 'unit_margin': 21058, 'total': 33062, 'variance': 33062}
```

The "unit margin" effect is the largest: each unit sold brings in more than planned. But it mixes two distinct things: a higher **price** (of which the margin, computed before tax, keeps $1/(1+\text{tax})$) and a lower **purchase cost**. Let us separate them, remembering that the margin is counted before tax: $\text{unit margin}=P/(1+\text{tax})-c$, where $c$ is the purchase cost per unit and "tax" the sales tax rate.

```python
# the price effect, before tax: all of it goes into the margin
price_margin = rev["price"] / (1 + SALES_TAX)
cost_margin = mg["unit_margin"] - price_margin       # the rest: a purchase cost lower than planned
print("price effect on the margin:", round(price_margin), "| cost effect:", round(cost_margin),
      "| per unit sold:", round(cost_margin / q_actual, 2), "dollars")
```
<!--output-->
```text
price effect on the margin: 3783 | cost effect: 17275 | per unit sold: 0.48 dollars
```

**Reading the result.** Of the \$33,062 margin variance, volume brings in \$12,177, mix takes away \$173, and the unit margin brings in \$21,058. The latter splits into \$3,783 from the **price** (before tax) and \$17,275 from a **purchase cost** lower than planned, or \$0.48 per unit sold. So more than half of the margin surplus (52%) comes from the purchase cost, not from the extra revenue.

### 7.2.5 The waterfall

A table of effects is easier to read as a **waterfall** (or *bridge*): we start from the budget, add each effect, and arrive at the actual.

```python hide
O.waterfall("ch07-revenue-waterfall.png", [("Budget", bud["revenue_budget"].sum()), ("Volume", rev["volume"]), ("Mix", rev["mix"]), ("Price", rev["price"]), ("Actual", 0)], "Revenue 2025: from budget to actual")
O.waterfall("ch07-margin-waterfall.png", [("Budget", bud["margin_budget"].sum()), ("Volume", mg["volume"]), ("Mix", mg["mix"]), ("Price", price_margin), ("Purchase cost", cost_margin), ("Actual", 0)], "Gross margin 2025: from budget to actual")
```
<!--output-->
```text
figure: ch07-revenue-waterfall.png
figure: ch07-margin-waterfall.png
```

![Revenue waterfall: the budget, the volume, mix, and price effects, then the actual. Green bars increase, red ones decrease. The axis is truncated so that the effects can be seen: do not compare the heights of the two end bars.](figures/ch07-revenue-waterfall.png)

![Gross margin waterfall: volume, mix, price, and purchase cost (truncated axis).](figures/ch07-margin-waterfall.png)

### 7.2.6 Conventions: what changes, what does not

The breakdown is not unique. There are several **valid** ways to split the variance, depending on the **order** in which the effects are brought in: volume valued at the budget price or at the actual price, the price variance valued on the budget quantities or on the actual ones. Each complete convention gives an exact sum, but different shares. Here is an example on our data.

```python
g = bud.groupby(["category", "channel"])[["quantity_budget", "quantity_actual", "revenue_budget",
                                          "revenue_actual"]].sum()
Pb, Pa = g["revenue_budget"] / g["quantity_budget"], g["revenue_actual"] / g["quantity_actual"]
# the chapter's convention: on the actual quantities
price_qa = (g["quantity_actual"] * (Pa - Pb)).sum()
price_qb = (g["quantity_budget"] * (Pa - Pb)).sum()       # variant: on the budget quantities
print("price effect: actual quantities", round(price_qa), "| budget quantities", round(price_qb),
      "| difference", round(price_qa - price_qb))
```
<!--output-->
```text
price effect: actual quantities 4540 | budget quantities 4049 | difference 491
```

The difference (the cross term "change in price × change in quantity") is about 11% of the price effect and 1% of the total variance. In the variant, it does not disappear: it has to go into the volume or the mix, or be shown on a line of its own, for the sum to stay exact. It is modest here, because the prices changed little, but it would not be negligible with a budget far from the actual. Remember the practical rule: **choose a convention, write it down, and keep it from one period to the next**. Comparing two breakdowns made with different conventions is a classic source of pointless arguments.

The **level of detail** matters more. The volume effect does not depend on it: it uses only the totals. What the level of detail changes is the split of the remainder between mix and price: a shift between two lines is mix if the breakdown sees both of them, and it ends up in the "price" if they are merged into one.

```python
for key in (["channel"], ["category"], ["category", "channel"], ["category", "channel", "month"]):
    r = O.pvm_revenue(bud, key)
    print(f"{' x '.join(key):28s} volume {r['volume']:9.0f} | mix {r['mix']:8.0f} | "
          f"price {r['price']:8.0f} | total {r['total']:9.0f}")
```
<!--output-->
```text
channel                      volume     40344 | mix      -34 | price     5753 | total     46064
category                     volume     40344 | mix     1099 | price     4621 | total     46064
category x channel           volume     40344 | mix     1180 | price     4540 | total     46064
category x channel x month   volume     40344 | mix     -190 | price     5910 | total     46064
```

**Reading the result.** The total never changes (\$46,064), nor does the volume effect (\$40,344), nor, therefore, the sum mix + price (about \$5,720). Mix goes from −\$34 (by channel) to +\$1,099 (by category), +\$1,180 (by category and channel), then −\$190 (at the monthly grain): its **value depends on how fine** the breakdown is, and even its sign can change.

> ⚠️ **Pitfall.** A price-volume-mix breakdown is **not a cause**. The "price" effect says that the average price moved, not **why** (a price increase, fewer promotions, a change of mix inside the line). A "mix" effect that is large at one grain and small at another warns you to look at the finest line before concluding.

> ✅ **Key takeaways.** Volume (more or fewer units, at the average budget price), mix (a different combination, at budget prices), and price (the price variance on the actual quantities) **add up to the total variance**. The convention and the level of detail change the split, not the total. The breakdown **locates** the variance; it does not **explain** it.

> 📒 **Practice.** Workbook, chapter 7: applications 7.2 to 7.4 and exercises 7.4 to 7.7.
