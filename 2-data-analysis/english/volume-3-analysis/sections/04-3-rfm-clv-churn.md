## 4.3 ➕ Going further: RFM analysis, customer lifetime value, churn analysis

> 🧭 **Supplementary section.** Three everyday tools of customer relations, which extend segments and cohorts: a simple score to rank customers (**RFM**), an estimate of what a customer brings in over their lifetime (**customer lifetime value**), and a serious way of talking about "lost" customers (**churn**). They are not needed for the rest of the volume.

```python hide
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import tools_ch04 as O
T = O.load()
customers, orders, lines, sessions, products = T["customers"], T["orders"], T["lines"], T["sessions"], T["products"]
g = O.customer_table(orders, lines)
sizes, rates, revenue_per_customer = O.cohort_matrix(customers, orders, freq="Q")
```

### 4.3.1 The RFM score: recency, frequency, monetary value

**RFM** sums up a customer in three numbers: **recency** (how many days since the last order?), **frequency** (how many orders?), and **monetary value** (how much did they spend?). The idea is old and robust: the best customers are recent, frequent, and big spenders, and the three measures can be computed in one query.

The procedure takes three steps.

1. **Cut each measure into five groups of the same size** (the quintiles) and give a score from 1 (low) to 5 (high). For recency, the most **recent** customers get the 5.
2. **Combine** the scores into named segments: for example, customers with R ≥ 4 and F ≥ 4 are "champions", those with R ≤ 2 and F ≥ 4 are "big customers at risk" (they were good, and they have gone quiet). Monetary value, closely tied to frequency, plays no part in the names chosen here.
3. **Check** that the segments behave as their names say.

One technical precaution is often forgotten: frequency has many **ties** (17% of our customers have placed only one order). Cutting the raw values into quintiles would give groups of unequal sizes, or even fail. So we sort customers by **rank** before cutting, and ties are broken arbitrarily: you need to know this so as not to read too much into the difference between two customers with the same frequency.

```python
s = O.rfm(g)                                    # R, F, M scores from 1 to 5, by rank quintiles
s["segment"] = [O.rfm_segment_name(r, f) for r, f in zip(s["R"], s["F"])]
t = g.join(s).groupby("segment").agg(customers=("n", "size"), recency_med=("recency", "median"),
                                     orders=("n", "mean"), revenue=("revenue", "sum"))
t["customer_%"] = t["customers"] / t["customers"].sum() * 100
t["revenue_%"] = t["revenue"] / t["revenue"].sum() * 100
print(t.drop(columns="revenue").sort_values("revenue_%", ascending=False).round(1))
```
<!--output-->
```text
                         customers  recency_med  orders  customer_%  revenue_%
segment                                                                       
Champions                     1221         18.0    16.3        25.4       54.6
Loyal                          995         64.0     8.4        20.7       23.0
At risk (big customers)        257        209.0    10.1         5.3        7.3
To watch                       713        176.0     3.6        14.8        7.0
Lost                          1256        422.0     1.8        26.1        6.1
New or recent                  364         21.0     2.1         7.6        2.0
```

```python hide
O.fig_rfm(pd.crosstab(s["R"], s["F"]))
assert [int(x) for x in t.loc[["Champions", "Loyal", "At risk (big customers)", "To watch", "Lost", "New or recent"], "customers"]] == [1221, 995, 257, 713, 1256, 364]
assert round(t.loc["Champions", "revenue_%"], 1) == 54.6 and round(g["n"].eq(1).mean() * 100) == 17
```
<!--output-->
```text
figure: ch04-rfm.png
```

![Number of customers for each pair of scores (recency R, frequency F): the diagonal is dense, the other two corners are sparse.](figures/ch04-rfm.png)

The table speaks for itself: **25% of customers (the champions) make 55% of revenue**, while 26% (the lost ones) make 6%. The grid in the figure also shows a real structure: **recent and frequent** customers (top right) and **old and rare** ones (bottom left) are numerous, and the other two corners are sparse: customers who used to order often and have not been back for a long time are rare, but this group of "big customers at risk" (257 customers, 7% of revenue) deserves a close look.

**The check** is the same as in section 4.1: go back to June 30, 2025, score the customers with the data known on that date, and look at who orders in the second half of the year.

```python hide-code
t0 = pd.Timestamp("2025-06-30")
c0 = orders[orders["order_date"] <= t0]
g0 = O.customer_table(c0, lines[lines["order_id"].isin(c0["order_id"])], t0)
s0 = O.rfm(g0)
s0["segment"] = [O.rfm_segment_name(r, f) for r, f in zip(s0["R"], s0["F"])]
h2 = orders[orders["order_date"] > t0].groupby("customer_id").agg(n2=("order_id", "size"), rev2=("revenue", "sum"))
j = g0.join(s0).join(h2)
j[["n2", "rev2"]] = j[["n2", "rev2"]].fillna(0)
v = j.groupby("segment").agg(customers=("n", "size"), bought=("n2", lambda x: (x > 0).mean() * 100), rev2=("rev2", "mean")).sort_values("bought", ascending=False)
print(v.round(1).to_string())
assert round(v.loc["Champions", "bought"], 1) == 89.9 and round(v.loc["Lost", "bought"], 1) == 35.5
```
<!--output-->
```text
                         customers  bought   rev2
segment                                          
Champions                     1102    89.9  305.4
At risk (big customers)        268    78.0  178.5
Loyal                          963    71.9  173.2
To watch                       567    51.5   90.5
New or recent                  325    47.7  104.0
Lost                          1184    35.5   51.7
```

The two ends are **ordered as announced**: 90% of the champions order again within six months (\$305 of revenue per customer), against 36% of the lost ones (\$52). One surprise: the "big customers at risk" order again in 78% of cases, **more than the "loyal" ones** (72%); most of them come back on their own, and their name calls for a check, not an alarm. Note the "Lost" row as well: **one in three customers labeled "lost" orders again within six months**. We come back to this in section 4.3.3.

> ⚠️ **Pitfall.** RFM is **simple, and therefore fragile**: the three scores carry the same weight for no good reason, rank quintiles are relative to the customer base of the moment (a recency of "5" does not mean the same thing after a slow month), and the names of the segments depend on arbitrary thresholds. Use it to **prioritize actions**, not to establish a truth. And do not confuse it with a statistical segmentation: RFM ranks on **three** variables fixed in advance.

### 4.3.2 Customer lifetime value

**Customer lifetime value** (CLV) is everything a customer brings in while they are a customer. It is used to decide how much you can spend to acquire one (a customer who brings in \$70 of margin justifies less advertising than one who brings in \$400) and to compare segments.

**The simple formula.** It assumes that the customer brings in the same **margin** every year and remains a customer with a constant probability $\rho$ from one year to the next:

$$\text{CLV}=m\sum_{t\ge0}\left(\frac{\rho}{1+i}\right)^t=\frac{m}{1-\rho/(1+i)},$$

where $m$ is the annual margin of an active customer, $\rho$ the **annual retention rate**, and $i$ a discount rate (a dollar in one year is worth less than a dollar today). Without discounting ($i=0$), it is simply $m$ multiplied by the **average lifetime** $1/(1-\rho)$.

With the figures of 2025: there are 3,875 active customers; the year's gross margin before tax is \$419,017 (returns not deducted), that is, **\$108 per active customer**; of the 3,479 customers active in 2024, 2,828 are still active in 2025, a retention rate of 81.3% (a loss of 18.7%), which gives a lifetime of 5.3 years. Without discounting, $\text{CLV}=108.13\times5.344\approx578$ dollars; with a made-up rate of 8%, \$437.

```python hide-code
c25 = orders[orders["order_date"].dt.year == 2025]
act25 = c25["customer_id"].nunique()
x = lines.merge(orders[["order_id", "order_date"]], on="order_id").merge(products[["product_id", "purchase_cost"]], on="product_id")
x = x[x["order_date"].dt.year == 2025]
margin25 = (x["amount"] / 1.2 - x["quantity"] * x["purchase_cost"]).sum()
a24 = set(orders.loc[orders["order_date"].dt.year == 2024, "customer_id"]); a25 = set(c25["customer_id"])
rho = len(a24 & a25) / len(a24)
m = margin25 / act25
print("active customers 2025:", act25, "| gross margin before tax 2025:", round(margin25), "dollars | margin per active customer:", round(m, 1), "dollars")
print("retention 2024 -> 2025:", len(a24 & a25), "of", len(a24), "=", round(rho * 100, 1), "% | lifetime:", round(1 / (1 - rho), 2), "years")
print("CLV without discounting:", round(m / (1 - rho)), "dollars | at 8%:", round(m / (1 - rho / 1.08)), "dollars")
assert (act25, len(a24), len(a24 & a25), round(margin25), round(m, 1)) == (3875, 3479, 2828, 419017, 108.1)
assert (round(m / (1 - rho)), round(m / (1 - rho / 1.08))) == (578, 437)
```
<!--output-->
```text
active customers 2025: 3875 | gross margin before tax 2025: 419017 dollars | margin per active customer: 108.1 dollars
retention 2024 -> 2025: 2828 of 3479 = 81.3 % | lifetime: 5.34 years
CLV without discounting: 578 dollars | at 8%: 437 dollars
```

**The empirical version, with cohorts.** But these \$578 overestimate what a **new** customer brings in: the formula follows **active** customers, a group that is already filtered (a customer who has never ordered is not in it). Let us look instead at what **registered** customers bring in, thanks to the cohorts of section 4.2: over the first four quarters, a registered customer brings in **\$219** of revenue on average, or about **\$69** of gross margin before tax (the shop's prices include the sales tax, and the margin before tax of 2025 is 31.6% of that tax-included revenue); over the first eight quarters, \$446 of revenue, or about \$141 of margin.

Brought back to one year, the two measures do not contradict each other: \$69 is roughly **\$108 × 3,875 / 6,000** (\$70), that is, the margin per active customer, spread over **all** registered customers (in 2025, 3,875 of the 6,000 registered customers ordered, or 65%). The difference between \$108 and \$69 is a matter of **denominator** (the \$578 add a matter of horizon: five years instead of one), and this is the number one pitfall of customer lifetime value: *per customer of what kind?*

> ⚠️ **The pitfalls of customer lifetime value.**
> 1. **Revenue or margin?** A lifetime value in revenue is not a lifetime value in margin; only the second can be compared with an acquisition cost.
> 2. **The horizon.** Saying "\$578" assumes that customers last 5.3 years on average, whereas our data cover only three years of history: the rest is an **extrapolation**. Prefer a value over a stated horizon ("\$141 of margin over two years").
> 3. **The assumption of constant retention.** It is wrong if customers differ (and they do: section 4.3.3).
> 4. **The average.** The mean revenue of a customer over the period is \$760, the median \$474: the top 10% of customers make 36% of revenue, the top 20% make 55%. An average lifetime value hides this concentration; give the median and the share of the top customers.
> 5. **Discounting**: a rate of 8% is an example, not a truth; the value goes from \$578 to \$437 depending on whether you discount or not.

```python hide
assert (round(g["revenue"].mean()), round(g["revenue"].median())) == (760, 474)
srt = g["revenue"].sort_values(ascending=False)
assert (round(srt.head(int(0.1 * len(g))).sum() / g["revenue"].sum() * 100), round(srt.head(int(0.2 * len(g))).sum() / g["revenue"].sum() * 100)) == (36, 55)
assert round(revenue_per_customer.iloc[:5, :8].sum(axis=1).mean()) == 446 and round(margin25 / (c25["revenue"].sum()) * 100, 1) == 31.6
```

### 4.3.3 Churn: is a silent customer a lost customer?

**Churn** (or attrition) is the loss of customers. The word looks simple, but it hides a question of **definition**: in a shop, **where is the line between a "sleeping" customer and a "gone" one?** With a subscription, the answer is given (the customer cancels); with free purchases, it is not: there is no cancellation, only silence.

**First approach: an annual rate.** You count the customers active in one year and look at how many no longer are in the next: **18.7%** of the customers active in 2024 ordered nothing in 2025 (3,479 active, 2,828 still active), and 18.8% between 2023 and 2024. It is stable, and therefore usable. But it is a rate **of silence over twelve months**, not a departure rate: a customer silent in 2025 may order in 2026.

**Second approach: the probability of coming back.** Rather than decreeing someone "lost", let us ask the data how likely a customer is to order again **depending on the time elapsed since their last order**. We go back to June 30, 2025: for each customer already known, we note the number of days since their last order, then we look at whether they order again in the following six months.

```python
# recency on June 30, 2025, and an order within the next 184 days
r = O.repurchase(orders, "2025-06-30")
r["group"] = pd.cut(r["recency"], [-1, 30, 90, 180, 365, 2000],
                    labels=["0-30 d", "31-90 d", "91-180 d", "181-365 d", "over 365 d"])
tb = r.groupby("group").agg(n=("reordered", "size"), p=("reordered", "mean"))
tb["p"] = (tb["p"] * 100).round(1)
print(tb)
```
<!--output-->
```text
               n     p
group                 
0-30 d       847  77.6
31-90 d     1070  74.3
91-180 d     771  67.1
181-365 d    961  53.6
over 365 d   760  36.2
```

```python hide
O.fig_repurchase(tb)
assert [int(x) for x in tb["n"]] == [847, 1070, 771, 961, 760] and [round(x, 1) for x in tb["p"]] == [77.6, 74.3, 67.1, 53.6, 36.2]
assert round(760 * 36.2 / 100) == 275
a23 = set(orders.loc[orders["order_date"].dt.year == 2023, "customer_id"]); a24b = set(orders.loc[orders["order_date"].dt.year == 2024, "customer_id"])
assert round((1 - len(a23 & a24b) / len(a23)) * 100, 1) == 18.8 and round(3875 / 6000 * 100) == 65 and round(108.1 * 3875 / 6000) == 70
```
<!--output-->
```text
figure: ch04-repurchase.png
```

![Share of customers who order within the following six months, by number of days since their last order on June 30, 2025.](figures/ch04-repurchase.png)

The probability of coming back **falls steadily with silence**, but **never drops to zero**: **36% of the customers silent for more than a year order again within six months**. Decreeing "lost after twelve months" would have written off 760 customers, 275 of whom came back. Churn is a **probability**, not a state.

Two reference points help you choose a reasonable threshold. The **usual** time between two orders of the same customer is 47 days at the median, but 213 days at the 90th percentile and 306 days at the 95th (all intervals pooled, so frequent customers weigh more): a silence of 200 days is nothing special for part of the customer base. And past frequency changes everything: on June 30, among the customers who had ordered **only once**, 33% order again within six months; among those who had ordered **ten times or more**, 94% do. A silence threshold must therefore **depend on the customer's rhythm** (a big customer who stops for three months is more worrying than a once-a-year buyer who stops for eight).

```python hide
cs = orders.sort_values(["customer_id", "order_date"])
gap = cs.groupby("customer_id")["order_date"].diff().dt.days.dropna()
assert (gap.median(), gap.quantile(0.9), gap.quantile(0.95)) == (47.0, 213.0, 306.0)
c0 = orders[orders["order_date"] <= "2025-06-30"]
nb = c0.groupby("customer_id").size()
r["nb"] = nb.reindex(r.index)
rb = r.groupby(pd.cut(r["nb"], [0, 1, 4, 9, 1000]))["reordered"].mean() * 100
assert [round(x) for x in rb.values] == [33, 50, 74, 94]
```

### 4.3.4 From churn to action

A probability of coming back is there to **decide whom to contact**. The logic is that of a trade-off: a win-back message costs money (a promo code, a mailing), and pays off if the customer comes back *because of* it. Three practical consequences.

- **Do not chase those who will come back on their own.** Customers at 0–30 days come back in 78% of cases without your doing anything: offering them a discount is, for the most part, wasted money. Conversely, the 181–365 days group (54%) and the over 365 days group (36%) are where an action can change something, provided that the value of a recovered customer exceeds the cost of the action.
- **Predict with several variables.** To go beyond recency alone, you estimate the probability of ordering again with a **logistic regression** (recency, frequency, order value, channel, promo share…): this is exactly the tool of section 3.3. The gain over the recency grid is measured on data **that were not used** for the estimation (as above: you build on one date, and evaluate afterward).
- **Measure the real effect of the win-back action** with an A/B test (chapter 2, section 2.2), because the correlation "the customers we contacted come back more" does not prove that contacting them is the cause: they are often chosen because they are already more active.

> ✅ **Key takeaways.** **RFM** ranks customers on three simple measures (rank quintiles, named segments) and is checked by looking at what the segments do next. **Customer lifetime value** depends on the denominator (active or registered customers), the horizon, the margin, and the discounting: state it with these four details, and over a finite horizon. **Churn** is a probability that depends on the length of the silence and on the customer's rhythm: a silent customer is not a lost customer.

> 📒 **Practice.** Workbook, chapter 4: applications 4.6 and 4.7, exercises 4.9 and 4.10.
