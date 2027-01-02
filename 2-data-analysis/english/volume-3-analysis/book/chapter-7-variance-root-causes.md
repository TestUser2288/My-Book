# Chapter 7: ➕ Variance and Root-Cause Analysis

> "A variance is not an answer: it is a question that the budget puts to reality."

> 🧭 **Supplementary chapter.** It is optional: the rest of the volume does not assume it. It shows how to go from a number that "does not match the budget" to an explanation **in figures** (breaking the variance down), then to a **cause** you can defend (testing hypotheses), or to the honest admission that no conclusion is possible.

At the January meeting, the owner states the problem: "*Revenue for 2025 is 3.6% above budget and margin 8.6% above, and yet the Shop channel is below budget on both. What happened? And what do I change for 2026?*"

That is two questions in one. The first is **descriptive**: *where* are the variances, and *what* are they made of? The second is **causal**: *why*? They do not call for the same methods, and confusing the two is the classic mistake: a variance gets explained by the first plausible story, without anyone having checked it.

## The path through this chapter

- **7.1 Budget versus actual**: reading a variance (absolute, relative, favorable or unfavorable), building the variance table, deciding which variances deserve an explanation, and recognizing the pitfalls (offsetting variances, an unrealistic budget, periods that do not match).
- **7.2 Breaking down a variance (price, volume, mix)**: splitting the revenue variance, then the margin variance, into effects that **add up exactly** to the total variance.
- **7.3 Finding the causes**: the five whys, the fishbone diagram, **testable** hypotheses that we test with the data, and how to write an honest conclusion.

## The chapter's data

The file `budget_actual_2025.csv` gives, for each month of 2025, each category, and each channel, the budget and the actual figures (revenue, quantities, average price, margin). Revenue and prices include the 20% example sales tax, as everywhere in the shop's files; the margin is computed before tax. The budget was built from the **actual figures of 2024**, multiplied by a growth coefficient, with a few planning errors depending on the category: this is what most companies do. To test hypotheses, we also use the shop's database (`orders.csv`, `order_lines.csv`, `products.csv`), the daily activity (`daily_activity.csv`), and the stock of the twenty best-selling products (`daily_stock.csv`). All the data are **simulated**; the built-in truth is in the docstring of `build/analysis_data_a3.py`.

In this chapter, **Shop**, **Website**, and **Social** with a capital letter are the three sales channels; "the shop" is the whole business.


## 7.1 Budget versus actual

### 7.1.1 One variance, three readings

The budget is a **hypothesis in figures** about the coming year; the actual is what happened. The **variance** is the difference between them, and we read it in three ways.

- **Absolute**: actual minus budget, in dollars. This is what weighs on the operating income.
- **Relative**: the variance divided by the budget, as a percentage. This is what lets us compare a big line with a small one.
- **Favorable or unfavorable**: the **direction** matters as much as the sign. Revenue above budget is favorable; **costs** above budget are unfavorable. A variance table mixes the two: each line must be labeled.

> ⚠️ **Pitfall.** Writing "+3.6%" without saying "of revenue" or "compared with the budget" says nothing: a variance has meaning only with its **basis of comparison** and its **measure**.

Here is the shop's overall variance, for revenue and for gross margin.

```python
tot = bud[["revenue_budget", "revenue_actual", "margin_budget", "margin_actual"]].sum()
variance = pd.DataFrame({"budget": [tot["revenue_budget"], tot["margin_budget"]],
                         "actual": [tot["revenue_actual"], tot["margin_actual"]]},
                         index=["revenue", "gross margin"])
variance["variance"] = variance["actual"] - variance["budget"]
variance["variance %"] = (variance["variance"] / variance["budget"] * 100).round(1)
print(variance.round({"budget": 0, "actual": 0, "variance": 0, "variance %": 1}).to_string())
```
<!--output-->
```text
                 budget     actual  variance  variance %
revenue       1278700.0  1324764.0   46064.0         3.6
gross margin   385955.0   419017.0   33062.0         8.6
```

**Reading the result.** Revenue is \$46,064 above budget (+3.6%) and margin \$33,062 above (+8.6%): relative to the budget, margin is ahead by **more** than revenue, which will need explaining (7.2 and 7.3).

### 7.1.2 The variance table: where are they?

An overall variance does not say **where** to look. We split it along the dimensions of the budget: here, category and channel. The cross table of relative revenue variances gives a first map.

```python
cells = bud.groupby(["category", "channel"])[["revenue_budget", "revenue_actual"]].sum()
rel = ((cells["revenue_actual"] / cells["revenue_budget"] - 1) * 100).unstack().round(1)
print(rel.to_string())
```
<!--output-->
```text
channel     Shop  Social  Website
category                         
Bath        -7.6    14.2     20.8
Cookware    -7.3     3.8     16.0
Décor      -10.3    -2.5      2.7
Garden      -3.8    12.4     21.3
Home        -5.0     5.3     12.7
Stationery  -6.1    -4.7     19.9
```

**Reading the result.** The Shop column is negative for every category (from −3.8% to −10.3%); the Website column is positive for every category (from +2.7% to +21.3%). Décor and Stationery are behind on two channels out of three (Shop and Social). The variances therefore follow the **channel** far more than the category.

We read the map in two passes: first by **row** (a category ahead everywhere?), then by **column** (a channel behind everywhere?). A map in which a channel's column has the same sign from top to bottom suggests a **channel** cause; a uniform row suggests a **product** cause. Here, the variances by channel are clearer than the variances by category:

```python
by_channel = bud.groupby("channel")[["revenue_budget", "revenue_actual", "margin_budget",
                                     "margin_actual"]].sum()
by_channel["revenue var."] = by_channel["revenue_actual"] - by_channel["revenue_budget"]
by_channel["revenue var. %"] = (by_channel["revenue var."] / by_channel["revenue_budget"] * 100).round(1)
by_channel["margin var. %"] = ((by_channel["margin_actual"] / by_channel["margin_budget"] - 1) * 100).round(1)
print(by_channel[["revenue var.", "revenue var. %", "margin var. %"]].round(1).to_string())
```
<!--output-->
```text
         revenue var.  revenue var. %  margin var. %
channel                                             
Shop         -38812.9            -6.5           -2.2
Social         7613.7             5.5           11.8
Website       77262.9            14.3           19.8
```

**Reading the result.** The Shop is at −\$38,813 (−6.5%) in revenue and −2.2% in margin; the Website at +\$77,263 (+14.3%) and +19.8%; Social at +\$7,614 (+5.5%) and +11.8%. The total variance of +\$46,064 is the sum of a **shortfall** of \$38.8 thousand and a **surplus** of \$84.9 thousand: exactly the pitfall of variances that offset each other (7.1.4).

### 7.1.3 Materiality: not every variance deserves an explanation

Across 216 budget lines (twelve months, six categories, three channels), there will always be large relative variances in both directions: the lines are **small** (a few thousand dollars) and chance jostles them. Explaining each one would be exhausting and misleading: you would be inventing a story for noise. So we set a **materiality threshold**: we explain only the variances that are both **large in relative terms** and **large in dollars**, at the **right level of detail**.

```python
bud["rev_var"] = bud["revenue_actual"] - bud["revenue_budget"]
bud["rev_var_pct"] = bud["rev_var"] / bud["revenue_budget"] * 100
fine = bud[(bud["rev_var_pct"].abs() > 10) & (bud["rev_var"].abs() > 800)]
print("monthly grain:", len(bud), "lines;", len(fine), "exceed 10% and $800")
cel = bud.groupby(["category", "channel"])[["revenue_budget", "revenue_actual"]].sum()
cel["variance"] = cel["revenue_actual"] - cel["revenue_budget"]
cel["variance %"] = (cel["variance"] / cel["revenue_budget"] * 100).round(1)
mat = cel[(cel["variance %"].abs() > 5) & (cel["variance"].abs() > 3000)].sort_values("variance")
print("annual grain:", len(cel), "lines;", len(mat), "exceed 5% and $3,000:")
print(mat[["variance", "variance %"]].round(1).to_string())
```
<!--output-->
```text
monthly grain: 216 lines; 79 exceed 10% and $800
annual grain: 18 lines; 9 exceed 5% and $3,000:
                    variance  variance %
category   channel                      
Décor      Shop     -12833.4       -10.3
Cookware   Shop      -7730.7        -7.3
Bath       Shop      -4019.1        -7.6
Garden     Social     4280.3        12.4
Stationery Website    4501.3        19.9
Bath       Website    9479.2        20.8
Cookware   Website   15079.7        16.0
Home       Website   15912.4        12.7
Garden     Website   29138.6        21.3
```

The threshold is a **choice**, to be written down and justified. Too low, it drowns the analyst; too high, it lets a growing problem through. And the **grain** matters: at the monthly level, more than a third of the lines exceed 10% and \$800, and most of them have no story of their own to tell, whereas at the annual level nine lines out of eighteen remain, with a sign that is **consistent by channel** (every Shop line retained is behind, every Website line ahead).

### 7.1.4 Three pitfalls when reading variances

**Variances that offset each other.** A total variance close to zero can hide large variances of opposite signs. Here, the revenue variances of the Shop and of the Website go in opposite directions; the total (+3.6%) is the sum of a shortfall and a surplus. Looking only at the total, you would see nothing.

**An unrealistic budget.** An unfavorable variance can come from a **badly built** budget, not from poor performance. This budget was made by raising each line of 2024 by a growth coefficient that depends on the category but **not on the channel**. What were the channels doing before 2025? If the Website is rising and the Shop is already falling, the same coefficient for both is a **fragile** assumption.

```python
orders_year = orders.groupby(["year", "channel"]).size().unstack()
change = (orders_year.pct_change() * 100).round(1).loc[[2024, 2025]]
print("yearly change in the number of orders (%):")
print(change.to_string())
```
<!--output-->
```text
yearly change in the number of orders (%):
channel  Shop  Social  Website
year                          
2024     -5.1     5.8     19.7
2025     -3.1     9.6     18.9
```

**Reading the result.** The Shop's orders have been **falling** for two years (−5.1% in 2024, −3.1% in 2025), while the Website's are growing by almost 20% a year. A budget that applies the same growth to every channel is betting against this trend: we will check it in 7.3.

**Periods that do not match.** Comparing a budgeted month with an actual month assumes that both cover the same thing: the same number of days, of Saturdays, the same holidays. **Monthly** variances are far more volatile than the **cumulative** variance since January: a variance of +11% in July is not a signal, it is one month.

```python
monthly = bud.groupby("month")[["revenue_budget", "revenue_actual"]].sum()
monthly["variance %"] = ((monthly["revenue_actual"] / monthly["revenue_budget"] - 1) * 100).round(1)
running = monthly[["revenue_budget", "revenue_actual"]].cumsum()
monthly["cumulative %"] = ((running["revenue_actual"] / running["revenue_budget"] - 1) * 100).round(1)
print(monthly[["variance %", "cumulative %"]].T.to_string())
```
<!--output-->
```text
month          1    2    3    4    5    6     7    8    9    10   11   12
variance %    9.6  5.5 -3.5  6.0 -7.9 -3.3  11.0  3.7  4.6  9.9  1.4  7.5
cumulative %  9.6  7.7  3.4  4.1  1.1  0.2   1.9  2.1  2.4  3.2  3.0  3.6
```

**Reading the result.** The monthly variance ranges from −7.9% (May) to +11.0% (July), while the **cumulative** variance settles down: it goes from +9.6% in January to +0.2% in June, then climbs back toward +3.6% in December. A single month means almost nothing; the trajectory is what informs you.

> ✅ **Key takeaways.** A variance is read with its **measure**, its **basis**, and its **direction**; we split it by dimension to know where to look; we **set a threshold** so as not to explain noise; and we watch out for three things: offsetting variances, a fragile budget, and periods that cannot be compared.

> 📒 **Practice.** Workbook, chapter 7: application 7.1 and exercises 7.1 to 7.3.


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


## 7.3 Finding the causes

### 7.3.1 From "where" to "why"

The breakdown located the variance: a lot of **volume**, coming from the **Website**; a better **unit margin** than planned; a **Shop** channel lagging behind. It did not say why. Moving from one to the other is the moment when the analyst is most tempted to **tell a story** rather than to **demonstrate**: a plausible story ("it is the weather", "customers prefer the web") is always available, and it is often wrong.

A simple method avoids this trap:

1. **State the variance** precisely (what, where, by how much).
2. **List the possible causes** without judging them (the fishbone diagram, below).
3. **Turn each cause into a testable hypothesis**: a statement that can be **false**, with the test and the data that would make it possible to refute it.
4. **Test**, with the data available, and record the result as it is.
5. **Conclude with the right level of certainty**, and propose proportionate actions.

### 7.3.2 The five whys

The **five whys** technique consists in asking "why?" repeatedly, until you reach a cause you can **act** on or **test**. For the Shop, which is 6.5% below its revenue budget:

| Level | Question | Answer | Evidence |
|----|----------------|----------------|----------------|
| 1 | Why is the Shop's revenue below budget? | Fewer units sold than planned | breakdown: the volume effect dominates |
| 2 | Why fewer units? | Fewer orders: −3.1% compared with 2024 | count of orders (7.1.4); the budget gives no number of orders |
| 3 | Why fewer orders? | Hypotheses: weather, promotions, stockouts, shift to the Website | to be tested (7.3.4) |
| 4 | Why did the budget expect more? | It applied the same growth to every channel | rule used to build the budget, past trend |
| 5 | Why this rule? | It is simple and ignores the migration to the Website | to be documented, to be corrected |

Whys 1 and 2 can be checked in the figures. The third opens up **hypotheses**, which must be sorted out. The last two concern the **budgeting method**: a frequent root cause of a variance is that the budget itself rested on an assumption that turned out to be wrong.

> ⚠️ **Pitfall.** The five whys method is a **guiding thread**, not a proof: at each step, you are the one who chooses "the" answer. The rule is to back each step with **evidence** (a figure, a test), or to state that it is missing.

### 7.3.3 The fishbone diagram

The fishbone diagram (or Ishikawa diagram, after its inventor) arranges the possible causes by **family** around an effect, to make sure none is forgotten. It demonstrates nothing: it is a tool for **exploration**, which comes before the tests.


![Fishbone diagram of the "Shop below budget" variance: six families of possible causes.](figures/ch07-fishbone.png)

### 7.3.4 Hypotheses you can test

Each branch of the diagram becomes a **refutable statement**. Let us take the most plausible ones and test them with the shop's data. Since the budget starts from 2024, that is the year we compare with.

**H1. "Rain held the Shop back."** If it did, 2025 must have **more** rainy days than 2024. **H2. "There were fewer promotions."** Then the number of promotion days must have dropped.

```python
days["year"] = days["date"].dt.year
days["rainy"] = days["rain_mm"] > 1
table = days.groupby("year").agg(days=("date", "size"), rainy_days=("rainy", "sum"),
                                 promo_days=("promo_active", "sum"), temperature=("avg_temp", "mean"))
print(table.round(1).loc[[2024, 2025]].to_string())
```
<!--output-->
```text
      days  rainy_days  promo_days  temperature
year                                           
2024   366         111          51         12.9
2025   365          92          51         13.1
```

**Reading the result.** 2025 has **92** rainy days against **111** in 2024, 19 fewer, and **51** promotion days in both years; the average temperature is almost the same. **H1** and **H2** do not hold: if anything, the drier weather should have helped the Shop.

**H3. "Stockouts on the flagship products lost us sales."** We have the daily stock only for **2025** and for **twenty products**: we can measure the stockouts, not compare them with the previous year.

```python
out = stock.groupby(stock["date"].dt.month)["stockout"].mean().mul(100).round(1)
print("product-days out of stock by month (%):", out.to_dict())
print("over the year:", round(stock["stockout"].mean() * 100, 1), "% of the", len(stock),
      "product-days; products affected:",
      stock.loc[stock["stockout"] == 1, "product_id"].nunique(), "out of 20")
```
<!--output-->
```text
product-days out of stock by month (%): {1: 6.0, 2: 3.6, 3: 5.6, 4: 7.3, 5: 2.7, 6: 3.7, 7: 6.3, 8: 2.1, 9: 6.0, 10: 7.6, 11: 12.8, 12: 24.2}
over the year: 7.4 % of the 7300 product-days; products affected: 20 out of 20
```

**Reading the result.** 7.4% of the 7,300 product-days are out of stock, and all twenty products are affected at least once; the stockouts are concentrated in November (12.8%) and December (24.2%). This is a real problem, but the test cannot link these stockouts to the Shop's variance: 2024 is missing for a comparison, and **lost** sales are not observed. **H3 remains unproven.**

**H4. "The Shop's customers have moved to the Website."** If this is true, customers who buy in **both years** must have shifted part of their purchases from the Shop to the Website. For each customer present in both 2024 and 2025, we compare the share of their orders placed in the Shop, with a confidence interval obtained by resampling the customers.

```python
x = orders[orders["year"].isin([2024, 2025])]
both = x.groupby("customer_id")["year"].nunique()
ids = both[both == 2].index
y = x[x["customer_id"].isin(ids)].assign(shop=lambda d: (d["channel"] == "Shop").astype(int))
share = y.groupby(["customer_id", "year"])["shop"].mean().unstack()
diff = share[2025] - share[2024]
seeds = np.random.default_rng(0).integers(0, 10**6, 500)
boot = np.array([diff.sample(len(diff), replace=True, random_state=int(s)).mean() for s in seeds])
print(len(ids), "customers present in both years | Shop share: 2024",
      round(share[2024].mean() * 100, 1),
      "%; 2025", round(share[2025].mean() * 100, 1), "%")
print("change:", round(diff.mean() * 100, 1), "points | 95% CI:",
      np.round(np.percentile(boot, [2.5, 97.5]) * 100, 1))
```
<!--output-->
```text
2828 customers present in both years | Shop share: 2024 46.8 %; 2025 42.9 %
change: -3.9 points | 95% CI: [-5.7 -2. ]
```

**Reading the result.** Among the 2,828 customers present in both years, the average share of orders placed in the Shop falls from 46.8% to 42.9%: −3.9 percentage points, with a 95% interval from −5.7 to −2.0, which **excludes zero**. **H4** has survived a test that could have refuted it.

**H5. "The budget assumed growth for the Shop that its history did not justify."** We compare the growth **assumed** by the budget with the growth **observed** before 2025.

```python
ln = lines.merge(orders[["order_id", "year", "channel"]], on="order_id")
ln = ln.merge(prod[["product_id", "purchase_cost"]], on="product_id")
qty = ln.groupby(["year", "channel"])["quantity"].sum().unstack()
hist = ((qty.loc[2024] / qty.loc[2023] - 1) * 100).round(1)
assumed = ((bud.groupby("channel")["quantity_budget"].sum() / qty.loc[2024] - 1) * 100).round(1)
actual = ((qty.loc[2025] / qty.loc[2024] - 1) * 100).round(1)
print(pd.DataFrame({"2024 versus 2023": hist, "assumed by the budget": assumed,
                    "2025 actual": actual}).to_string())
```
<!--output-->
```text
         2024 versus 2023  assumed by the budget  2025 actual
channel                                                      
Shop                 -5.6                    4.1         -3.0
Social                8.1                    4.1          8.0
Website              19.2                    4.2         18.9
```

**Reading the result.** The budget assumed +4% in quantities for **every** channel. Yet the Shop had **lost** 5.6% in quantities in 2024 (and would lose 3.0% in 2025), while the Website was gaining 19.2% (and 18.9% in 2025). **H5** is established: the Shop's variance is, to a large extent, a budgeting error.

**H6. "The budget expected an increase in purchase costs that did not happen."** This would explain the "cost" effect on the margin. The unit purchase cost is known for 2024 and 2025; the one the budget assumes can be deduced from the budget itself (average price before tax minus unit margin).

```python
cu = ln.assign(c=ln["quantity"] * ln["purchase_cost"]).groupby("year").agg(c=("c", "sum"),
                                                                           q=("quantity", "sum"))
cu["unit_cost"] = cu["c"] / cu["q"]
budget_cost = (bud["revenue_budget"].sum() / q_budget / (1 + SALES_TAX)
               - bud["margin_budget"].sum() / q_budget)
print("purchase cost per unit: 2024", round(cu.loc[2024, "unit_cost"], 2),
      "| assumed by the budget", round(budget_cost, 2),
      "| actual 2025", round(cu.loc[2025, "unit_cost"], 2))
print("assumed increase:", round((budget_cost / cu.loc[2024, "unit_cost"] - 1) * 100, 1),
      "% | actual increase:",
      round((cu.loc[2025, "unit_cost"] / cu.loc[2024, "unit_cost"] - 1) * 100, 1), "%")
```
<!--output-->
```text
purchase cost per unit: 2024 18.99 | assumed by the budget 19.58 | actual 2025 19.13
assumed increase: 3.1 % | actual increase: 0.8 %
```

**Reading the result.** The purchase cost per unit went from \$18.99 to \$19.13 (+0.8%), whereas the budget assumed \$19.58 (+3.1%). **H6** is established: the gap of \$0.45 per unit explains almost all of the \$0.48 of the "cost" effect (the rest comes from the combination of products, which changed between budget and actual).

> ⚠️ **Pitfall.** The file `products.csv` holds **a single purchase cost per product**, with no date. The 0.8% increase therefore reflects only a change in the products sold: if a supplier had raised its prices during 2025, neither this calculation nor the margin in the file would show it. Before telling the owner that "costs did not go up", check the invoices.

**H7. "The price effect comes from a price increase on January 1."** If the price list changed, the list price **of a given product** must have increased from one year to the next, across the whole catalog.

```python
price_list = ln.groupby(["product_id", "year"])["unit_price"].median().unstack()
ratio = (price_list[2025] / price_list[2024]).dropna()
print("products sold in both years:", len(ratio), "| price ratio 2025 / 2024: median",
      round(ratio.median(), 3),
      "| min", round(ratio.min(), 3), "| max", round(ratio.max(), 3))
```
<!--output-->
```text
products sold in both years: 120 | price ratio 2025 / 2024: median 1.03 | min 1.03 | max 1.031
```

**Reading the result.** The 120 products sold in both years have a list price multiplied by 1.03 (from 1.030 to 1.031): the price increase is **across the board**. **H7** is established; it is also what the budget expected (about +3% on the average price), hence a modest price effect.

### 7.3.5 Correlation, cause: what these tests let us say

None of these tests is an **experiment**: nobody drew lots to decide which customers would move to the Website. Each test leaves its hypothesis at one of four levels (chapter 2 introduced the underlying distinction between correlation and causation):

- a hypothesis **rejected** by the data is set aside cleanly (its prediction did not come true);
- a **likely** hypothesis has survived a test that could have refuted it, but other explanations remain possible;
- an **established** hypothesis is a fact that can be read directly in the files (the growth assumed by the budget, the price list);
- a hypothesis that **cannot be tested with the available data** remains, honestly, **unproven**.

A test that cannot fail proves nothing. Test H4 could have shown that the Shop's share did **not** move among the same customers; it shows the opposite. It does not prove that the Website "takes" the Shop's customers (we have no control group), but it makes the hypothesis **likely**, and it shows that the decline is not only a matter of customers who left: even those who stayed place a smaller share of their orders there.

### 7.3.6 Five pitfalls of causal reasoning

Even with good tests, five mistakes keep coming back.

- **Confirmation bias.** You look for figures that support the story already chosen, and stop as soon as you find some. The remedy is to **state first** what would refute the hypothesis, as we did for H1 and H2.
- **"After this, therefore because of this."** The Website grew **at the same time** as the Shop declined: a coincidence in time does not prove that one caused the other. Both may share a common cause (a change in habits, a season).
- **Multiple causes.** A variance almost always has **several** causes, of different weights. Looking for "the" cause is a trap; look for **the main causes** and put a figure on their share when possible (that is the role of the breakdown).
- **The comforting single cause.** "It is the weather" is comfortable because it calls for no action. A cause nobody can do anything about is suspect: it must pass the same tests as the others.
- **Missing data.** Absence of evidence is not evidence of absence: for the stockouts, we did not conclude that "this is not the cause", we concluded that **the test is impossible** with the current data.

When you **can** act, the best evidence of causation is an **experiment**: an A/B test (chapter 2) assigns the customers or the stores at random, and removes selection bias in one stroke. An after-the-fact variance analysis cannot do that: it **informs** a decision, it does not **prove** it right.

### 7.3.7 Writing the conclusion

The conclusion of a variance analysis is presented as a **table of hypotheses**, with a **status** for each one, so that the reader sees what is established and what is not.

| Hypothesis | Test | Result | Status |
|---|---|---|---|
| H1 rain | rainy days, 2025 versus 2024 | fewer rainy days in 2025 | **rejected** (it would have worked the other way) |
| H2 promotions | promotion days | identical | **rejected** |
| H3 stockouts | stockout rate in 2025 | 7.4% of product-days; no comparison possible | **unproven** |
| H4 shift to the Website | Shop share among the same customers | −3.9 points, interval from −5.7 to −2.0 | **likely** |
| H5 unrealistic budget | assumed growth versus history | +4% assumed, −5.6% observed the year before | **established** (it is a fact about the budget) |
| H6 purchase cost | assumed versus actual increase | +3.1% assumed, +0.8% actual | **established** (with the costs in the file) |
| H7 price increase | price ratio for a given product | ratio of 1.03 for the whole catalog | **established** |

To this we add **what we do not know** and **what it would take to know it**: a history of stockouts for 2024, purchase costs with their dates, a breakdown of the shift (which customers, which products), a control group if an action is tested.

### 7.3.8 From finding to action

A variance analysis that leads to no decision was useless. We propose **actions proportionate to the level of certainty**: an established cause justifies a change of method; a likely cause, a test or some monitoring; an unproven cause, data collection.

| Action | Cause addressed | Metric to follow | When |
|---|---|---|---|
| Budget by channel, with a growth rate specific to each | H5 | each channel's variance from budget | next budget |
| Assume the previous year's purchase cost, unless a contract says otherwise | H6 | actual unit cost versus budget | next budget |
| Track the share of orders by channel and by customer | H4 | the Shop's share among repeat customers | every month |
| Keep a history of stockouts | H3 | stockout rate by product | starting now |

> ✅ **Key takeaways.** Going from "where" to "why" takes **refutable hypotheses** and **tests**, not stories. An honest conclusion classifies each hypothesis (rejected, likely, established, unproven), says what is missing, and proposes actions **proportionate** to the certainty. Often, the root cause of a variance lies in the **budget** itself.

> 📒 **Practice.** Workbook, chapter 7: applications 7.5 and 7.6, exercises 7.8 to 7.10.


## Chapter 7 summary

You can now:

- **read a variance** with its measure, its basis, and its direction (favorable or unfavorable), **split it** by category and by channel, set a **materiality threshold**, and recognize the pitfalls (offsetting variances, a fragile budget, periods that do not match);
- **break down** a revenue or margin variance into **volume, mix, and price** (or cost) effects that add up exactly to the total variance, **check** the identity, present it as a **waterfall**, and know how much the convention and the level of detail matter;
- **find the causes**: state the variance, list the causes (fishbone diagram, five whys), formulate **refutable hypotheses**, **test** them with the data, classify them (rejected, likely, established, unproven), conclude honestly, and propose proportionate actions.

> 📒 **Practice.** Workbook, chapter 7: applications 7.1 to 7.6 and exercises 7.1 to 7.10.

The thread running through the chapter fits in one sentence: **a variance is located by calculation, but it is explained only by tested hypotheses**, and the root cause is sometimes the budget itself. Chapter 8 changes the question: instead of explaining a variance, it asks **which items really matter** (Pareto and ABC analysis) and **how to see where you stand** compared with others (benchmarking).
