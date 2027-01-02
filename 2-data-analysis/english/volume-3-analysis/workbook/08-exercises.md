# Chapter 8: ➕ Pareto, ABC Analysis, and Benchmarking — exercises and applications

> 🧭 This workbook chapter extends chapter 8 of the book (a supplementary chapter). The **applications** are small guided studies on the shop's products, customers, and indicators; the **exercises** are numbered, with their level (⭐ basic, ⭐⭐ intermediate, ⭐⭐⭐ trickier); the **solutions** are at the end. All the code is run: try before you look.

A first cell loads the libraries and the files; the others reuse the names defined there.

```python
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch08 as O

D = os.environ["DATA"]
orders, lg, prod, ret, cust = O.load(D)
industry = pd.read_csv(os.path.join(D, "industry_benchmark.csv"))
l25 = lg[lg["year"] == 2025]
product_rev = l25.groupby("product_id")["amount"].sum()
print(len(lg), "order lines |", len(prod), "products |", len(cust), "customers |", len(industry),
      "industry indicators (fictitious)")
```
<!--output-->
```text
83905 order lines | 120 products | 6000 customers | 12 industry indicators (fictitious)
```

## Applications

### Application 8.1 — Pareto from one year to the next (section 8.1)

**Goal.** Compare the concentration of revenue by product in 2023, 2024, and 2025.

```python
for yr in (2023, 2024, 2025):
    d = O.pareto(lg[lg["year"] == yr].groupby("product_id")["amount"].sum())
    top20 = d.loc[d["item_share"] <= 20, "cum_share"].max()
    print(f"{yr} | the top 20% make {top20:.1f}% | Gini {O.gini(d['value']):.3f}")
```
<!--output-->
```text
2023 | the top 20% make 50.5% | Gini 0.479
2024 | the top 20% make 50.3% | Gini 0.476
2025 | the top 20% make 51.0% | Gini 0.479
```

**Reading the result.** The share of the top 20% of products is stable (50.5%, 50.3%, 51.0%), and so is the Gini coefficient (0.479, 0.476, 0.479): over three years, concentration does not move. With 120 products, a difference of half a point is not a signal anyway.

**Your turn.** Is concentration rising or falling? Is that significant, given the number of products?

### Application 8.2 — ABC by category (section 8.1)

**Goal.** Run an ABC analysis **within** each category rather than on the whole catalog, and compare.

```python
global_abc = O.abc_classes(product_rev)
cat_of = prod.set_index("product_id")["category"]
by_cat = product_rev.groupby(cat_of.reindex(product_rev.index))
local = pd.concat([O.abc_classes(s) for _, s in by_cat]).reindex(product_rev.index)
print(pd.crosstab(global_abc.rename("global class"),
                  local.rename("class within the category")).to_string())
```
<!--output-->
```text
class within the category   A   B   C
global class                         
A                          48   8   0
B                          13  15   4
C                           5   8  19
```

**Step 2.** Which category has **no** product in the global class A?

```python
print(pd.crosstab(cat_of.reindex(global_abc.index), global_abc.rename("class")).to_string())
```
<!--output-->
```text
class        A  B   C
category             
Bath         4  9   7
Cookware    12  4   4
Décor       14  4   2
Garden      12  4   4
Home        14  5   1
Stationery   0  6  14
```

**Reading the result.** Stationery has **no** product in class A (14 C products out of 20): its products are inexpensive (between \$3 and \$22). Ranked within their category, 48 of the 56 global A products stay A, but 13 global B products become A in their category: this is useful for judging the place of each product **among its peers**, for example for Stationery.

**Your turn.** When is it better to rank within a category?

### Application 8.3 — Refunds by class (section 8.1)

**Goal.** Cross the ABC classes (revenue) with the share of refunds.

```python
rb = l25[l25["returned"]].merge(ret[["line_id", "refund_amount"]],
                                on="line_id").groupby("product_id")["refund_amount"].sum()
t = pd.DataFrame({"refunds": rb.groupby(global_abc.reindex(rb.index)).sum(),
                  "revenue": product_rev.groupby(global_abc).sum()})
t["refunded / revenue %"] = (t["refunds"] / t["revenue"] * 100).round(2)
t["share of refunds %"] = (t["refunds"] / t["refunds"].sum() * 100).round(1)
print(t.round(1).to_string())
```
<!--output-->
```text
   refunds    revenue  refunded / revenue %  share of refunds %
A  67931.8  1068313.7                   6.4                80.4
B  12250.1   192883.9                   6.4                14.5
C   4287.0    63566.2                   6.7                 5.1
```

**Reading the result.** The refund rate relative to revenue is almost the same in the three classes (6.4%, 6.4%, and 6.7%): A products concentrate the refunds (80.4%) **in proportion** to their revenue, no more than that. The Pareto of returns therefore reproduces that of sales: returns are a **volume** risk, not the risk of one product in particular.

**Your turn.** Do A products concentrate the refunds in proportion to their revenue?

### Application 8.4 — Irregular products (section 8.1)

**Goal.** Spot the class A products with irregular demand, and estimate the safety stock they need.

```python
mon = l25.groupby(["product_id", "month"])["quantity"].sum().unstack(fill_value=0)
cv = mon.std(axis=1) / mon.mean(axis=1)
irregular = cv[(global_abc == "A") & (cv >= 0.60)].sort_values(ascending=False)
print(len(irregular), "A products with irregular demand (coefficient of variation of at least 0.60)")
top = irregular.iloc[:5]
names = prod.set_index("product_id").loc[top.index, "product_name"].values
print(pd.DataFrame({"product": names, "cv": top.round(2).values}).to_string(index=False))
```
<!--output-->
```text
12 A products with irregular demand (coefficient of variation of at least 0.60)
          product   cv
  Garland compact 0.88
       Vase matte 0.76
    Gloves modern 0.74
  Figurine rustic 0.70
Deck chair nordic 0.69
```

**Step 2.** A simple safety stock is $z\,\sigma\sqrt{L}$ with $z=1.65$ (95%), $\sigma$ the standard deviation of **monthly** demand, and $L$ the replenishment lead time expressed in **months** (here half a month).

```python
sig = mon.std(axis=1)
ss = (1.65 * sig * np.sqrt(0.5)).round(0)
print("safety stock (units) for the first five:", ss.loc[irregular.index[:5]].astype(int).to_dict())
```
<!--output-->
```text
safety stock (units) for the first five: {54: 17, 52: 19, 98: 9, 55: 15, 86: 29}
```

**Reading the result.** Twelve A products have irregular demand; the most irregular, "Garland compact", has a coefficient of variation of 0.88. For the first five, the safety stock ranges from 9 to 29 units, while their average monthly demand ranges from 10 to 36 units. This is a high estimate: the monthly standard deviation mixes chance and season (the garland sells mostly in December), whereas the season can be planned for.

**Your turn.** Why is the safety stock higher for an irregular product than for a regular product with the same volume?

### Application 8.5 — Positioning the shop (section 8.2)

**Goal.** Position the shop relative to the industry (fictitious data), then test how sensitive the verdict is.

```python
pos = O.position(O.shop_indicators(D, 2025), industry)
print(pos[["indicator", "value", "industry_median", "std_gap",
           "verdict"]].round(2).to_string(index=False))
```
<!--output-->
```text
                        indicator  value  industry_median  std_gap             verdict
   Gross margin rate (before tax)  37.96             38.0    -0.01 close to the median
              Return rate (lines)   6.29              5.5     0.21 close to the median
              Average order value 102.33             92.0     0.29           favorable
          Website conversion rate   4.78              2.6     1.47           favorable
         Website share of revenue  46.63             35.0     0.52             neutral
    Inventory turnover (per year)   4.23              4.2     0.01 close to the median
                    Stockout rate   7.36              4.0     0.91         unfavorable
               On-time deliveries  73.47             92.0    -2.50         unfavorable
        Customer acquisition cost 115.37             18.0     8.21         unfavorable
    Customers active at 12 months  64.58             42.0     1.22           favorable
Staff costs as a share of revenue  12.78             24.0    -1.51           favorable
```

**Step 2.** What happens to the verdicts if a gap of less than **0.5** standard deviations counts as "close to the median" (instead of 0.25)?

```python
pos["verdict_05"] = np.where(pos["direction"] == 0, "neutral",
                             np.where(pos["std_gap"].abs() < 0.5, "close to the median",
                                      pos["verdict"]))
print(pos.loc[pos["verdict"] != pos["verdict_05"],
              ["indicator", "std_gap", "verdict", "verdict_05"]].round(2).to_string(index=False))
```
<!--output-->
```text
          indicator  std_gap   verdict          verdict_05
Average order value     0.29 favorable close to the median
```

**Reading the result.** A single verdict changes with the threshold of 0.5 standard deviations: the **average order value** (gap of 0.29), which goes from "favorable" to "close to the median". The other verdicts (stockouts, deliveries, acquisition cost, conversion, active customers, staff costs) are **robust**: their gaps exceed 0.9 standard deviations.

**Your turn.** Which indicator has the verdict that is most **robust** to the choice of threshold?

## Exercises

**Exercise 8.1 ⭐ (section 8.1).** Five products have sales of \$50, \$30, \$10, \$6, and \$4. Calculate the shares, the cumulative shares, and the ABC classes (80% and 95%).

**Exercise 8.2 ⭐⭐ (section 8.1).** Calculate by hand the Gini coefficient of four products with sales of 1, 1, 2, and 6, with the formula $G=\dfrac{2\sum_i i\,x_{(i)}}{n\sum_i x_i}-\dfrac{n+1}{n}$, where $x_{(i)}$ are the values sorted in **increasing** order. Check with `O.gini`.

**Exercise 8.3 ⭐⭐ (section 8.1).** How many products does it take to reach 50%, 70%, and 90% of 2025 revenue? What do you conclude about concentration?

**Exercise 8.4 ⭐⭐ (section 8.1).** Calculate the share of the A products of 2023 that are still A in 2025. Compare with the book's 2024–2025 number.

**Exercise 8.5 ⭐⭐ (section 8.1).** Redo the ABC analysis on 2025 **margin** and compare the products that are A in revenue and A in margin: how many do they have in common? Does Stationery have any A products in margin?

**Exercise 8.6 ⭐⭐⭐ (section 8.1).** Redo the XYZ classification with **weekly** variability instead of monthly variability (coefficient of variation of sales per week). Do the classes change? Why does a finer time step give higher coefficients?

**Exercise 8.7 ⭐ (section 8.2).** The shop's return rate is 6.3%, the industry median 5.5%, the quartiles 3.5% and 8.5%. Calculate the robust standardized gap by hand, and say whether the gap is favorable.

**Exercise 8.8 ⭐⭐ (section 8.2).** Recalculate the acquisition cost with a narrower definition: only **paid and social media** spending (file `campaigns.csv`) divided by the new customers whose acquisition channel is the **Website** or **Social**. Does this indicator get closer to the industry median?

**Exercise 8.9 ⭐⭐ (section 8.2).** On-time deliveries depend on the **promised** time. Calculate the share of 2025 deliveries made within 6, 8, and 10 days (from the order). What do you conclude about comparability with an industry whose promised time is unknown?

## Solutions

**Solution 8.1.** Shares: 50%, 30%, 10%, 6%, 4%; cumulative: 50, 80, 90, 96, 100%. With the rule "A as long as the cumulative share **before** the item is below 80%": product 1 (cumulative share before: 0) is A, product 2 (50) is A, product 3 (80) is B, product 4 (90) is B, product 5 (96) is C.

```python
v = pd.Series([50, 30, 10, 6, 4], index=list("12345"), dtype=float)
print(O.pareto(v)[["value", "cum_share"]].round(1).assign(abc=O.abc_classes(v)).to_string())
```
<!--output-->
```text
   value  cum_share abc
1   50.0       50.0   A
2   30.0       80.0   A
3   10.0       90.0   B
4    6.0       96.0   B
5    4.0      100.0   C
```

**Solution 8.2.** Sorted values 1, 1, 2, 6 ($n=4$, sum 10). $\sum_i i\,x_{(i)}=1\cdot1+2\cdot1+3\cdot2+4\cdot6=33$. $G=\dfrac{2\times33}{4\times10}-\dfrac{5}{4}=1.65-1.25=0.40$.

```python
print("Gini:", round(O.gini([1, 1, 2, 6]), 2))
```
<!--output-->
```text
Gini: 0.4
```

**Solution 8.3.**

```python
d = O.pareto(product_rev)
for part in (50, 70, 90):
    n = int((d["cum_share"] < part).sum() + 1)
    print(f"{part}% of revenue: {n} products out of {len(d)} ({n / len(d) * 100:.0f}%)")
```
<!--output-->
```text
50% of revenue: 24 products out of 120 (20%)
70% of revenue: 43 products out of 120 (36%)
90% of revenue: 74 products out of 120 (62%)
```

It takes 24 products (20% of the catalog) for half of the revenue, 43 (36%) for 70%, and 74 (62%) for 90%: concentration is **moderate** and the curve rises steadily; there is no handful of products that carries the business.

**Solution 8.4.**

```python
abc23 = O.abc_classes(lg[lg["year"] == 2023].groupby("product_id")["amount"].sum())
a23 = abc23[abc23 == "A"].index
still = global_abc.reindex(a23).eq("A")
print(f"A products in 2023: {len(a23)} | still A in 2025: {int(still.sum())} ({still.mean():.1%})")
```
<!--output-->
```text
A products in 2023: 55 | still A in 2025: 54 (98.2%)
```

Almost all of them: 54 products out of 55, that is, 98.2%, the same proportion as in the book for a gap of a single year (2024–2025). The classes are therefore as stable over two years as over one, because the popularity of the products was built to be constant.

**Solution 8.5.**

```python
abc_margin = O.abc_classes(l25.groupby("product_id")["margin"].sum())
a_rev, a_mar = set(global_abc[global_abc == "A"].index), set(abc_margin[abc_margin == "A"].index)
print("A in revenue:", len(a_rev), "| A in margin:", len(a_mar), "| in common:", len(a_rev & a_mar))
print("A products in margin in Stationery:", int(sum(cat_of[p] == "Stationery" for p in a_mar)))
```
<!--output-->
```text
A in revenue: 56 | A in margin: 54 | in common: 50
A products in margin in Stationery: 0
```

Fifty products are common to the two A classes. Stationery still has no A product in margin: its margin rate is close to that of the other categories (36.9%), but its prices are too low for the margin in dollars to be high.

**Solution 8.6.**

```python
l25b = l25.merge(orders[["order_id", "order_date"]], on="order_id")
l25b["week"] = l25b["order_date"].dt.isocalendar().week
wk = l25b.groupby(["product_id", "week"])["quantity"].sum().unstack(fill_value=0)
cv_w = wk.std(axis=1) / wk.mean(axis=1)
print("median coefficient of variation: monthly", round(cv.median(), 2), "| weekly",
      round(cv_w.median(), 2))
xyz_w = pd.cut(cv_w, [0, 0.45, 0.6, 10], labels=["X", "Y", "Z"], right=False)
print(pd.crosstab(global_abc.rename("ABC"), xyz_w.rename("weekly XYZ")).to_string())
```
<!--output-->
```text
median coefficient of variation: monthly 0.48 | weekly 0.66
weekly XYZ  X   Y   Z
ABC                  
A           1  19  36
B           0  10  22
C           0   3  29
```

With a finer time step, the same average demand is spread over few units per period: **Poisson chance** (an ordinary week has sometimes 3 sales, sometimes 7) then makes the coefficient vary a lot. So the XYZ class depends on the time step; choose it in line with how often you replenish.

**Solution 8.7.** Robust standard deviation $=(8.5-3.5)/1.349\approx3.71$; standardized gap $=(6.3-5.5)/3.71\approx0.22$. A **lower** return rate is favorable: here it is **higher** than the median (slightly unfavorable), but the gap is less than a quarter of a standard deviation: we call it "close to the median".

```python
print("robust standard deviation:", round((8.5 - 3.5) / 1.349, 2), "| standardized gap:",
      round((6.3 - 5.5) / ((8.5 - 3.5) / 1.349), 2))
```
<!--output-->
```text
robust standard deviation: 3.71 | standardized gap: 0.22
```

**Solution 8.8.**

```python
camp = pd.read_csv(os.path.join(D, "campaigns.csv"))
spend = camp.loc[camp["source"].isin(["paid", "social"]), "spend"].sum()
new = cust[(pd.to_datetime(cust["signup_date"]).dt.year == 2025)
           & cust["acquisition_channel"].isin(["Website", "Social"])]
print(f"paid + social spend: ${spend:,.0f} | new Website or Social customers: {len(new)} | "
      f"cost: ${spend / len(new):.1f} | industry median: $18")
```
<!--output-->
```text
paid + social spend: $64,903 | new Website or Social customers: 337 | cost: $192.6 | industry median: $18
```

With this definition, the cost is **\$193**, and therefore **higher** than the \$115 of the broad indicator: we remove the emails (which cost little), but also nearly half of the new customers (the 297, out of 634, who come from the Shop). Neither of these two definitions brings the indicator closer to \$18: **the gap with the industry does not seem to be only a matter of definition**, and the file does not say which new customers really come from advertising. The right conduct: adjust the definition, measure what remains, and conclude that the data needed to settle the question are missing.

**Solution 8.9.**

```python
dlv = pd.read_csv(os.path.join(D, "deliveries.csv"))
dlv = dlv[dlv["order_date"].str[:4] == "2025"]
days_taken = (pd.to_datetime(dlv["delivery_date"]) - pd.to_datetime(dlv["order_date"])).dt.days
for j in (6, 8, 10):
    print(f"delivered within {j} days: {(days_taken <= j).mean() * 100:.1f}%")
```
<!--output-->
```text
delivered within 6 days: 73.5%
delivered within 8 days: 96.3%
delivered within 10 days: 99.7%
```

The share of deliveries "on time" goes from **73.5%** (six days) to **96.3%** (eight days) and **99.7%** (ten days), **without delivering any faster**: without knowing the time promised by the industry, comparing with a median of 92% makes no sense.
