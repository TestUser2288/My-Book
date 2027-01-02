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

```python hide
O.fishbone("ch07-fishbone.png", {"Customers and channels": ["Migration to the Website", "Store traffic"], "Prices and promotions": ["January price increase", "Promotion calendar"],
           "Products and stock": ["Stockouts", "Product range"], "Budget and method": ["Uniform growth", "Expected purchase cost"],
           "Environment": ["Weather (rain)", "Calendar (Saturdays)"], "Data": ["Definitions", "Late recording"]}, "Shop below budget")
```
<!--output-->
```text
figure: ch07-fishbone.png
```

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
