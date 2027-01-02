# Volume project and self-assessment — exercises and applications

> 🧭 This chapter of the workbook closes Volume III. It contains **the volume project**: answering a real business question **from end to end**, from the owner's question to a recommendation backed by numbers, by way of exploration, a regression, a counterfactual, uncertainty, and a sensitivity analysis; then the **self-assessment** (forty questions). It needs no new ideas: each step relies on a chapter of the book.

## Volume project

### P.1 The question and the brief

The owner writes to you: "*We run promotions three times a year (winter sales, summer sales, and Black Friday week). Sales go up, and people tell me it is a success. I would like to know whether these promotions really **make us money**, and whether I should run them again, exactly as they are, next year.*"

Before any calculation, you **rephrase the question** (book, introduction and 6.1): "making money" is not "selling more". The testable question is:

> **On promotion days, is the gross margin higher than the one we would have made without the promotion?**

It implies a **counterfactual** (what would have happened without the promotion) that nobody will ever see: you will have to **estimate** it, and say with how much uncertainty. The method follows seven steps, each relying on a chapter of the book:

| Step | Question | Chapter of the book |
|---|---|---|
| P.2 Explore | What do promotion days look like? Is the raw comparison fair? | 1 |
| P.3 Effect on orders | How many orders does the promotion add, at equal season? | 3, 5 |
| P.4 Effect on margin | The margin counterfactual: do we gain or lose? | 3, 9 |
| P.5 Uncertainty | Does the result hold if the effect is a little stronger or weaker? | 2, 13 |
| P.6 Tipping point | From what effect on does the promotion become profitable? | 13 |
| P.7 Measure better next time | How would you design a test that settles the question? | 2.5 |
| P.8 The recommendation | What do we write to the owner? | 6 |

> 📦 **The data.** `data/daily_activity.csv` (1,096 days: orders, revenue, weather, promotion, advertising spend) and `data/orders.csv`, `order_lines.csv`, `products.csv`. They are **simulated**, and their truth is built in (Volume I): the promotion increases orders by **18%**; we will compare at the end. The amounts in the data include an example sales tax of 20%; the margins are **before tax**, so we divide the amounts by 1.2.

### P.2 Step 1: explore

We start by looking, with no model: how many promotion days, when, and what the raw comparison says (book, 1.1 and 1.2).

```python
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
import warnings; warnings.filterwarnings("ignore")

d = pd.read_csv("data/daily_activity.csv", parse_dates=["date"])
d["month"], d["year"], d["t"] = d["date"].dt.month, d["date"].dt.year, np.arange(len(d)) / 365.25
print("promotion days:", int(d["promo_active"].sum()), "out of", len(d),
      "| months concerned:", [int(m) for m in sorted(d.loc[d["promo_active"] == 1, "month"].unique())])
raw = d.groupby("promo_active")[["order_count", "revenue"]].mean().round(1)
print(raw)
gap = (raw.loc[1] / raw.loc[0] - 1) * 100
print(f"raw gap in orders: {gap['order_count']:.1f}% | raw gap in revenue: {gap['revenue']:.1f}%")
```
<!--output-->
```text
promotion days: 153 out of 1096 | months concerned: [1, 6, 7, 11]
              order_count  revenue
promo_active                      
0                    32.8   3338.5
1                    35.4   3300.1
raw gap in orders: 7.9% | raw gap in revenue: -1.2%
```

**Reading the result.** 153 promotion days out of 1,096, in January, June and July, and November. The raw comparison gives 7.9% more orders and even **1.2% less revenue**: on average, a promotion day brings in slightly less than an ordinary day, which already points to the question of the margin.

The raw comparison is **misleading**: most of the promotions fall in January and in the summer, two **slow seasons**; comparing sale days with "normal" days also compares different seasons. We have to control for the month, the day of the week, the trend, the rain, and the advertising.

### P.3 Step 2: the effect on orders

A regression on the logarithm of the number of orders gives the effect in **percent**, "all else being equal" (book, 3.1 and 3.2). The days follow one another: we use **standard errors that are robust** to autocorrelation (book, 3.1).

```python
d["ads7"] = d["ad_spend"].rolling(7, min_periods=1).sum() / 1000
d["rain"] = (d["rain_mm"] > 1).astype(int)
formula = "np.log(order_count) ~ promo_active + C(month) + C(weekday) + t + rain + ads7"
mod = smf.ols(formula, data=d).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
pct = lambda b: (np.exp(b) - 1) * 100
b, ci = mod.params["promo_active"], mod.conf_int().loc["promo_active"]
print("effect of the promotion on orders: %+.1f%% (95%% CI: %+.1f to %+.1f)"
      % (pct(b), pct(ci[0]), pct(ci[1])))
cia = mod.conf_int().loc["ads7"]
print("effect of $1,000 of weekly advertising: %+.2f%% (95%% CI: %+.2f to %+.2f) | R²: %.2f"
      % (pct(mod.params["ads7"]), pct(cia[0]), pct(cia[1]), mod.rsquared))
naive = smf.ols("np.log(order_count) ~ promo_active", data=d).fit()
print("regression with no controls: %+.1f%%" % pct(naive.params["promo_active"]))
```
<!--output-->
```text
effect of the promotion on orders: +19.2% (95% CI: +13.5 to +25.1)
effect of $1,000 of weekly advertising: +0.73% (95% CI: -4.55 to +6.31) | R²: 0.78
regression with no controls: +8.7%
```

**Reading the result.** With the controls, the effect of the promotion on orders is **+19.2%**, with an interval from 13.5% to 25.1%: more than twice the raw gap (7.9%), because most of the promotions fall in a slow season. Without controls, the regression finds only 8.7%. For advertising, the estimate (+0.73% per \$1,000 a week) has an interval from −4.6% to +6.3%, which contains both zero and the built-in effect (+1.5%): the data cannot settle the matter.

### P.4 Step 3: the margin counterfactual

The **gross margin** of a day is the sum, over its order lines, of the amount before tax minus the purchase cost (book, 9.1). During the promotion, two things happen: we sell **more** orders (positive effect), but each order **brings in less** (discounts).

```python
orders = pd.read_csv("data/orders.csv")
lines = pd.read_csv("data/order_lines.csv")
products = pd.read_csv("data/products.csv")
x = (lines.merge(orders[["order_id", "order_date"]], on="order_id")
          .merge(products[["product_id", "purchase_cost"]], on="product_id"))
x["margin"] = x["amount"] / 1.2 - x["quantity"] * x["purchase_cost"]
margin_d = x.groupby("order_date", as_index=False)["margin"].sum().rename(columns={"order_date": "date"})
margin_d["date"] = pd.to_datetime(margin_d["date"])
d = d.merge(margin_d, on="date")
pr, npr = d[d["promo_active"] == 1], d[d["promo_active"] == 0]
mo_np, mo_p = npr["margin"].sum() / npr["order_count"].sum(), pr["margin"].sum() / pr["order_count"].sum()
print(f"margin per order: outside the promotion ${mo_np:.2f} | during the promotion ${mo_p:.2f}")
```
<!--output-->
```text
margin per order: outside the promotion $32.08 | during the promotion $23.62
```

**Reading the result.** An order brings in \$32.08 of margin on average outside the promotion and \$23.62 during it: the discounts (55.5% of the orders placed during a promotion carry the `SALE` code, at −20%; calculation in P.6) wipe out a quarter of the margin per order.

The **counterfactual**: without the promotion, there would have been $N/(1+e)$ orders (where $N$ is the actual number and $e$ the estimated effect), each bringing in the margin of an ordinary order. The **margin increment** is the actual margin minus this counterfactual margin.

```python
def increment(e, order_margin=mo_np):
    orders_without = pr["order_count"].sum() / (1 + e)
    return pr["margin"].sum() - orders_without * order_margin

e_hat, e_low, e_high = np.exp(b) - 1, np.exp(ci[0]) - 1, np.exp(ci[1]) - 1
print(f"actual margin of the promotion days: ${pr['margin'].sum():,.0f}")
for name, e in [("estimated effect", e_hat), ("low end of the CI", e_low), ("high end of the CI", e_high)]:
    without = pr["order_count"].sum() / (1 + e) * mo_np
    print(f"{name:18s} e = {e * 100:5.1f}% | margin without the promotion {without:8,.0f} dollars"
          f" | margin increment {increment(e):8,.0f} dollars")
```
<!--output-->
```text
actual margin of the promotion days: $127,977
estimated effect   e =  19.2% | margin without the promotion  145,861 dollars | margin increment  -17,884 dollars
low end of the CI  e =  13.5% | margin without the promotion  153,101 dollars | margin increment  -25,125 dollars
high end of the CI e =  25.1% | margin without the promotion  138,963 dollars | margin increment  -10,986 dollars
```

The promotion **sells more but earns less**: even at the high end of the confidence interval of the effect, the margin increment is negative. And we have not yet counted the extra advertising on promotion days.

```python
extra_ads = pr["ad_spend"].sum() - len(pr) * npr["ad_spend"].mean()
print(f"extra advertising on promotion days: {extra_ads:,.0f} dollars"
      f" | margin increment after advertising: {increment(e_hat) - extra_ads:,.0f} dollars")
```
<!--output-->
```text
extra advertising on promotion days: 7,132 dollars | margin increment after advertising: -25,016 dollars
```

**Reading the result.** The extra orders do not make up for the margin lost on each order: the margin increment is **−\$17,884** at the estimated effect, −\$10,986 at the high end of the interval, and **−\$25,016** once the extra advertising (\$7,132) is counted. This extra cost is a **raw** comparison with the average of all the other days; within the same month it would be even higher, which would only strengthen the conclusion.

### P.5 Step 4: uncertainty and sensitivity

The estimated effect is uncertain, and the counterfactual assumes that the "normal" margin per order would have been the same. We simulate: the effect is drawn according to the uncertainty of the regression (normal distribution on the coefficient), and the margin per order varies by plus or minus 10% (book, 13.1 and 13.2).

```python
rng = np.random.default_rng(42)
se = (ci[1] - ci[0]) / (2 * 1.96)
sims = np.array([increment(np.exp(rng.normal(b, se)) - 1, mo_np * rng.uniform(0.9, 1.1))
                 for _ in range(5000)])
print(f"simulated margin increment: median {np.median(sims):,.0f} dollars"
      f" | 90% interval: {np.percentile(sims, 5):,.0f} to {np.percentile(sims, 95):,.0f} dollars")
print(f"share of the simulations where the promotion makes money: {(sims > 0).mean():.1%}")
```
<!--output-->
```text
simulated margin increment: median -17,864 dollars | 90% interval: -32,456 to -3,416 dollars
share of the simulations where the promotion makes money: 1.0%
```

**Reading the result.** The simulated margin increment has a median of −\$17,864 (90% of the simulations fall between −\$32,456 and −\$3,416); the promotion makes money in only 1% of the simulations.

The conclusion is **robust** to the two sources of uncertainty we modeled: in almost every simulation, the promotion loses margin. Some uncertainty is **not modeled** (see P.8).

### P.6 Step 5: the tipping point

From what effect on orders would the promotion be neutral for the margin? This is a **tipping point** (book, 13.3): we look for the $e^*$ that makes the increment zero, that is $1+e^*=N\,m_0/M$, where $m_0$ is the margin of an ordinary order and $M$ the actual margin of the promotion days.

```python
e_tip = pr["order_count"].sum() * mo_np / pr["margin"].sum() - 1
print("effect needed to avoid losing margin: %+.1f%% orders (estimated effect: %+.1f%%)"
      % (e_tip * 100, e_hat * 100))
```
<!--output-->
```text
effect needed to avoid losing margin: +35.8% orders (estimated effect: +19.2%)
```

**Reading the result.** It would take **+35.8%** orders to avoid losing margin, against the +19.2% estimated: even the high end of the interval (+25.1%) is far from the tipping point.

```python
flag = d[["date", "promo_active"]].assign(date=lambda t: t["date"].dt.strftime("%Y-%m-%d"))
op = orders.merge(flag, left_on="order_date", right_on="date")
codes = op.loc[op["promo_active"] == 1, "promo_code"].fillna("none").value_counts(normalize=True)
print("promo codes of the orders placed during a promotion (%):", (codes * 100).round(1).to_dict())
```
<!--output-->
```text
promo codes of the orders placed during a promotion (%): {'SALE': 55.5, 'none': 44.5}
```

### P.7 Step 6: measure better next time

We did **not** randomize the promotion: we estimated its effect with a regression, which assumes that the control variables are enough. To settle the question next time, you can test a promotion on **part** of the days or of the customers, and the question becomes: **how many days** do you need (book, 2.5)? We use the standard deviation of the regression's residuals as the measure of the noise.

```python
from statsmodels.stats.power import TTestIndPower
sigma = np.sqrt(mod.scale)
for effect in (0.05, 0.10, 0.20):
    n_days = TTestIndPower().solve_power(effect_size=np.log(1 + effect) / sigma, alpha=0.05, power=0.8)
    print(f"detect +{effect * 100:.0f}% orders: about {np.ceil(n_days):.0f} days per group"
          f" (residual standard deviation of the log: {sigma:.3f})")
```
<!--output-->
```text
detect +5% orders: about 212 days per group (residual standard deviation of the log: 0.179)
detect +10% orders: about 57 days per group (residual standard deviation of the log: 0.179)
detect +20% orders: about 17 days per group (residual standard deviation of the log: 0.179)
```

**Reading the result.** To detect +10% orders with a test on days, you need about 57 days per group; +5% would take 212. A five-week experiment (34 days in all) therefore reliably detects only effects of about 20% and more; it takes almost four months for +10%. These numbers assume that the days are independent once the controls are removed: they are minimums. And to judge **profitability**, compare the effect with the tipping point of P.6, not with zero.

> ✅ **Key takeaways.** When you cannot experiment, you **estimate** a counterfactual; when you can, you **experiment**. In both cases, you report the uncertainty and the tipping point, not just an average.

### P.8 Step 7: the recommendation to the owner

The message fits in five lines, each with a number; we **produce it by calculation**, not by hand.

```python
print(f"1) The {len(pr)} promotion days saw {pct(b):.1f}% more orders than comparable days"
      f" (interval: {pct(ci[0]):.1f}% to {pct(ci[1]):.1f}%).")
print(f"2) The margin per order falls from ${mo_np:.1f} to ${mo_p:.1f} because of the discounts.")
print(f"3) The gross margin of the promotion days is ${-increment(e_hat):,.0f} lower"
      f" than it would have been without the promotion"
      f" (${-increment(e_high):,.0f} to ${-increment(e_low):,.0f}).")
print(f"4) It would have taken {e_tip * 100:.0f}% more orders to avoid losing margin.")
print(f"5) Out of {len(sims):,} simulations, the promotion makes money"
      f" in {(sims > 0).mean():.1%} of the cases.")
```
<!--output-->
```text
1) The 153 promotion days saw 19.2% more orders than comparable days (interval: 13.5% to 25.1%).
2) The margin per order falls from $32.1 to $23.6 because of the discounts.
3) The gross margin of the promotion days is $17,884 lower than it would have been without the promotion ($10,986 to $25,125).
4) It would have taken 36% more orders to avoid losing margin.
5) Out of 5,000 simulations, the promotion makes money in 1.0% of the cases.
```

> **Proposed recommendation.** Do not run the promotion again "exactly as it is": reduce the **depth** of the discounts (the 20% discount is the main lever), **focus** it on high-margin products or on the customers you want to acquire, and **test** the next one on part of the days or of the customers.
>
> **What this analysis does not say:** the **long-term value** of the customers acquired during the sales (perhaps they come back); the effect on the shop's **image** or on **clearing stock**; the effect of the promotion on the **other days** (purchases moved in time); the margin on the sales **lost** if items were out of stock.

### P.9 The limits of the study

- **A counterfactual that is estimated, not observed.** The model assumes that month, day, trend, rain, and advertising control the season properly; a forgotten cause would bias the effect (book, 3.1).
- **An "ordinary" margin per order that is assumed constant**: in reality, the product mix varies with the season. The simulation of P.5 allows for this with ±10%.
- **Shifted purchases and long-term effects not measured**: a promotion can move purchases in time (so we overestimate the effect) or bring in lasting customers (so we underestimate it).
- **Simulated data.** The truth (+18% orders) is known; in real life, no truth is available.

### P.10 The built-in truth

Only afterward do we compare with what was built in. The effect of the promotion on orders is **+18%** in the simulator; the regression with controls finds about **+19%**, with an interval that contains 18%, whereas the raw comparison finds less than half of it. This is what you expect from a good analysis: it recovers the order of magnitude, with its uncertainty, **and** you know why the naive comparison was wrong.

### P.11 Variant: the email subject line

The same approach applies to the A/B test of an email subject line (`data/ab_email.csv`): **measure the gap**, **test it**, **calculate the power** (book, 2.2 and 2.5), then **decide**.

```python
from statsmodels.stats.proportion import proportions_ztest, proportion_confint
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize

ab = pd.read_csv("data/ab_email.csv")
t = ab.groupby("group")["purchase_7d"].agg(["sum", "size"])
p = t["sum"] / t["size"]
stat, pval = proportions_ztest(t["sum"].values, t["size"].values)
print(f"purchase rate: A {p['A']:.2%} | B {p['B']:.2%}"
      f" | gap {(p['B'] - p['A']) * 100:.2f} points | p-value: {pval:.3f}")
pw = NormalIndPower().solve_power(effect_size=proportion_effectsize(0.034, 0.030), nobs1=6000, alpha=0.05)
print(f"power to detect a true gap from 3.0% to 3.4% with 6,000 per group: {pw:.1%}")
n_req = NormalIndPower().solve_power(effect_size=proportion_effectsize(0.034, 0.030), alpha=0.05, power=0.8)
print("recipients per group for 80% power:", int(np.ceil(n_req)))
```
<!--output-->
```text
purchase rate: A 2.92% | B 3.38% | gap 0.47 points | p-value: 0.143
power to detect a true gap from 3.0% to 3.4% with 6,000 per group: 23.8%
recipients per group for 80% power: 30362
```

**Reading the result.** The observed gap (0.47 points, p = 0.14) is **not significant**; this does not prove that there is no effect: with 6,000 recipients per group, the power is only 24% for a true gap of 0.4 points, and it would take about 30,000 per group to reach 80%. A reasonable decision: do not conclude, or run the test again with more people.

## Self-assessment

**How to use it.** Answer aloud or in writing **before** you read the solution, in one or two sentences. The solution names the sections to reread. Thirty-five correct answers out of forty are the sign of a volume well absorbed; the questions on the optional sections and chapters (➕ 1.4, 2.4, 2.5, 3.3, 4.3, 4.4, 5.3, and chapters 7 to 13) count if you have read them.

### Exploration (chapter 1)

1. The average order value is \$100.40 and the median is \$79.80; 61% of the orders are below the mean. What does this pair of numbers tell you, and which one do you report?
2. On average, a promotion day brings in **less** revenue than an ordinary day, and yet, month by month, it brings in **more**. How is that possible?
3. Why does the rule of 1.5 interquartile ranges, applied to daily revenue, flag mostly days in November and December? What should you do instead?
4. Distinguish an anomaly, an error, and an event, with an example of each.

### Tests, A/B, and correlation (chapter 2)

5. What does a p-value measure, and what does it not measure? Give two common wrong interpretations.
6. An email test compares 2.92% of purchases (A) with 3.38% (B), with 6,000 recipients per group and a p-value of 0.14. What do you conclude? What do you do next?
7. A page redesign is split 50/50, but you observe 20,048 sessions in A and 18,574 in B. Is it chance? What should you do before you read the conversions?
8. Why is it dangerous to look at the results of an A/B test every day and stop as soon as p < 0.05?
9. How many people per group do you need to detect, with 80% power and a 5% significance level, a move from a rate of 4.0% to 4.6%?
10. The correlation between advertising spend and orders is 0.53 over the whole period, and 0.11 within the same month. What happened?

### Regression (chapter 3)

11. In a regression of $\ln(\text{orders})$ on a promotion indicator and controls, the coefficient of the promotion is 0.176. What does it mean in percent?
12. What does "all else being equal" mean when you interpret a coefficient? Why do simple regression and multiple regression give different effects?
13. Why do we use robust standard errors on daily data?
14. The odds ratio of a return for the Website against the Shop is 3.11; the probability of a return in the Shop is 3%. What is the probability for the Website?
15. A model that explains orders has an R² of 0.78. Can you say that it "explains the cause" of 78% of sales? What is the difference between explaining and predicting?

### Segmentation and cohorts (chapter 4)

16. Why do we standardize the variables before a k-means segmentation?
17. A segmentation into four groups has a silhouette of 0.28. What should you make of it?
18. Why do the most recent cohorts look "less loyal" in a retention matrix?
19. A customer ordered 20 days ago, 12 times during the year, for \$1,200: what does their RFM score say?
20. Annual margin per customer of \$69, annual retention of 80%, discount rate of 10%: what is the customer lifetime value with the simple formula $m\,r/(1+d-r)$?

### Time series (chapter 5)

21. The seasonal index of January is 0.82: what does it mean?
22. Why do we often compare a month with the same month of the previous year rather than with the previous month?
23. Which baseline forecast do you have to beat for a seasonal series, and why is MAPE an imperfect metric?
24. The sales of four months are 100, 110, 90, and 120. Calculate the three-month moving average for the third and fourth months.

### KPIs (chapter 6)

25. What should a KPI's definition sheet contain?
26. Give an example of Goodhart's law with one of the shop's metrics.
27. The website's revenue breaks down into sessions × conversion × order value: check it with 127,022 sessions, a conversion of 4.785%, and an order value of \$101.63.
28. An on-time delivery rate fluctuates around 92% with a weekly standard deviation of 2 points. What are the control limits at ±3 standard deviations? Is a week at 87% a signal?

### Supplementary chapters (7 to 13)

29. Budget: 100 units at \$10; actual: 110 units at \$9.50. Break the revenue variance down into a volume effect and a price effect.
30. What are the "five whys", and why should you test a supposed cause rather than assert it?
31. The 20% best-selling products make 51% of revenue, not 80%: what do you say about the "80/20 rule"? What does an ABC analysis measure?
32. Your customer acquisition cost is \$98.60, against an industry median of \$18. Can you conclude that you spend five times too much?
33. Annual fixed costs of \$400,000 and a contribution margin rate of 38%: what is the break-even point?
34. Operating income of \$39,879 for revenue before tax of \$1,103,969: what is the operating margin, and how does it differ from the gross margin?
35. What is the break-even point of an advertising spend, expressed as a ROAS (revenue before tax divided by spend), if the margin is 38% of that revenue?
36. 127,022 sessions, 6,078 orders: what is the conversion rate? Why does it depend on the traffic source?
37. Average demand of 12 units a day, daily standard deviation of 4, lead time of 10 days, target service level of 95% ($z=1.65$): what are the safety stock and the reorder point?
38. Seven departures for an average headcount of 64: what is the turnover rate? Why should you be careful with this rate?
39. What does a tornado chart bring you? What is its limit?
40. A Monte Carlo simulation gives a median result of \$17,834 and a probability of a loss of 22.6%. How do you present it, and what does it not say?

## Solutions to the questions

For the numerical questions, let us **calculate** rather than trust our memory.

```python
import numpy as np
from scipy.stats import chi2, norm
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize

c2 = ((20048 - 19311) ** 2 / 19311) * 2
print("Q7  chi-square of the split:", round(c2, 1), "| p =", f"{chi2.sf(c2, 1):.1e}",
      "| share of B:", f"{18574 / 38622:.1%}")
n9 = NormalIndPower().solve_power(effect_size=proportion_effectsize(0.046, 0.040), alpha=0.05, power=0.8)
print("Q9  n per group:", int(np.ceil(n9)))
print("Q11 effect:", f"{np.exp(0.176) - 1:.1%}")
odds = 0.03 / 0.97 * 3.11
print("Q14 probability for the Website:", f"{odds / (1 + odds):.1%}")
print("Q20 customer lifetime value:", round(69 * 0.8 / (1 + 0.10 - 0.8), 1), "dollars")
v = [100, 110, 90, 120]
print("Q24 3-month moving averages:", [round(float(np.mean(v[i - 2:i + 1])), 1) for i in (2, 3)])
print("Q27 website revenue:", round(127022 * 0.04785 * 101.63))
print("Q28 limits:", 92 - 3 * 2, "to", 92 + 3 * 2, "| z of 87%:", (87 - 92) / 2)
print("Q29 volume:", (110 - 100) * 10, "| price:", round((9.5 - 10) * 110, 2),
      "| total:", 110 * 9.5 - 100 * 10)
print("Q33 break-even:", round(400000 / 0.38))
print("Q34 operating margin:", f"{39879 / 1103969:.1%}")
print("Q35 break-even ROAS:", round(1 / 0.38, 2))
print("Q36 conversion:", f"{round(6078 / 127022 * 100, 2)}%")
ss = 1.65 * 4 * np.sqrt(10)
print("Q37 safety stock:", round(ss, 1), "| reorder point:", round(12 * 10 + ss, 1))
print("Q38 turnover:", f"{7 / 64:.1%}")
```
<!--output-->
```text
Q7  chi-square of the split: 56.3 | p = 6.4e-14 | share of B: 48.1%
Q9  n per group: 17923
Q11 effect: 19.2%
Q14 probability for the Website: 8.8%
Q20 customer lifetime value: 184.0 dollars
Q24 3-month moving averages: [100.0, 106.7]
Q27 website revenue: 617707
Q28 limits: 86 to 98 | z of 87%: -2.5
Q29 volume: 100 | price: -55.0 | total: 45.0
Q33 break-even: 1052632
Q34 operating margin: 3.6%
Q35 break-even ROAS: 2.63
Q36 conversion: 4.78%
Q37 safety stock: 20.9 | reorder point: 140.9
Q38 turnover: 10.9%
```

**1.** The mean is 26% above the median, and 61% of the orders are below the mean: the distribution is **right-skewed** (a few large orders). Report the **median** (\$79.80) with the quartiles; you can quote the mean when you talk about total revenue (1.1.1, 1.1.6).

**2.** This is **Simpson's paradox**: the promotions fall mostly in slow seasons (January, summer), so the overall average compares different months; **within each comparable month**, the promotion brings in more. Compare over the **same period**, never on the overall average (1.2.5).

**3.** Because revenue is **seasonal**: November and December are naturally high, and the global rule takes them for extremes. Compare each day with a **local baseline** (same season, same day of the week) and use a robust measure of spread (1.3.3, 1.3.4).

**4.** An **anomaly** is a departure from what was expected (a day with sales down 55%); an **error** has a technical cause (revenue multiplied by 10 by a typing mistake); an **event** has a real cause (a website outage, a closure, a large business order). They are not handled in the same way: correct, annotate, or keep (1.3.5).

**5.** The p-value is the probability, if the null hypothesis is true, of observing a gap at least as large as the one measured. It is **not** the probability that the null hypothesis is true, nor the probability that the result is due to chance, nor a measure of the **size** or **importance** of the effect (2.1.2, 2.1.3).

**6.** The gap (0.47 points) is **not significant** (p = 0.14); this does not prove that there is no effect: with 6,000 per group, the power for a true gap of 0.4 points is only about 24%. Do not conclude, and run the test again with more people (about 30,000 per group for 80% power) (2.2.2, 2.5).

**7.** No: $\chi^2\approx56$, $p\approx6\times10^{-14}$ (code above); 48.1% of the sessions in B instead of 50%. This is a **sample ratio mismatch** (here, the bot filter was applied only to group B). You first have to understand and fix the split: as long as it is distorted, so is the comparison (2.2.4).

**8.** Each look is **one more test**: the risk of a false positive accumulates. In a simulation with no effect at all, looking every day leads to a wrong conclusion in 27% of the cases, instead of 5%. Set the size and the duration in advance, or use sequential methods (2.2.6).

**9.** About **17,900** people per group (code above): going from 4.0% to 4.6% is a small effect (0.6 points), and it takes a lot of people to see it (2.5.2).

**10.** Advertising and orders rise **together in November and December**: the season is a **confounding variable**. Within the same month, the correlation falls to 0.11, and a model with controls does not allow any conclusion about the effect of advertising (2.3.4).

**11.** $e^{0.176}-1\approx19.2\%$: at equal controls, a promotion day comes with about **19% more orders** (3.1.5, 3.2.2).

**12.** It is the effect of one variable when **the other variables in the model are held constant**. A simple regression credits the promotion with what comes from the season, the day of the week, and so on: multiple regression **separates** these effects, hence the different coefficients (3.1.3).

**13.** The errors of consecutive days can be **correlated** (autocorrelation), and their variance is not always constant: the classical standard errors are then often too small, and the intervals too narrow. Robust standard errors (HAC) take both effects into account (3.1.7).

**14.** Odds in the Shop $=0.03/0.97\approx0.031$; odds for the Website $\approx0.031\times3.11\approx0.096$, which is a probability of about **8.8%** (code above). An odds ratio of 3 does not triple the probability, except when it is small (3.3.1).

**15.** No. A high R² says that the model **reproduces** the observed variations well, not that it identifies their **cause**. **Explaining** calls for a model you can interpret and for causal assumptions; **predicting** calls for good forecasts on new data (a test set), whatever the interpretation of the coefficients (3.1.8).

**16.** Because k-means relies on **distances**: a variable in dollars (thousands) would crush a variable in number of orders (tens). You bring the variables to comparable scales, for example by centering them and dividing by the standard deviation (4.1.4).

**17.** A silhouette of 0.28 points to a **weak structure**: the groups overlap. The segmentation can still be **useful** if it is stable and if the groups behave differently (repurchase), but you should not present it as "natural families" of customers (4.1.5, 4.1.7).

**18.** Because observation is **right-censored**: a recent cohort has not yet lived through as many months as the older ones; its far cells are empty, or rest on few data. Compare cohorts at **equal age**, never at the same date (4.2.6).

**19.** A **high** score on all three axes: recency (very recent), frequency (12 orders), and amount (\$1,200) put them in the top quintiles. The score ranks customers **relative** to the others; it does not say why (4.3.1).

**20.** $69\times0.8/(1+0.10-0.8)=184$ dollars (code above). This formula counts only the years **to come**; the book's formula, which also counts the current year, would give $184+69=253$ dollars. Both assume a constant retention and an infinite horizon: they give an order of magnitude, not a value to guarantee (4.3.2).

**21.** In January, sales are on average **82% of an average month** (18% less): the index is the ratio between the level of January and the reference level of the trend (5.1.4).

**22.** Because the **season** is the same: comparing January with December compares a dip with a peak. The comparison with the same month last year neutralizes seasonality and measures yearly growth (5.1.3).

**23.** The baseline to beat is the **seasonal naive forecast** ("the same as in the same period last year"). MAPE is imperfect: it explodes when the actual value is close to zero, and it penalizes overestimates and underestimates differently (5.2.2, 5.2.3).

**24.** Third month: $(100+110+90)/3=100$; fourth month: $(110+90+120)/3\approx106.7$ (code above) (5.2.1).

**25.** The **name**, the exact **formula**, the **scope** (what is included), the **period**, the **source**, the **owner**, the update **frequency**, the **decision** it informs, and possibly its target and its thresholds (6.1.2).

**26.** If you set a target for the **number of orders** during the promotion, people push the discounts: orders rise, the margin falls. Another example: setting a minimum order for free delivery raises the average order value but can lower revenue. As soon as a metric becomes a target, it stops being a good metric (6.1.6).

**27.** $127{,}022\times0.04785\times101.63\approx617{,}707$ dollars with the rounded values of the question (code above), and exactly \$617,715.45 with the unrounded values: the equality then holds to the cent. The tree is there to **locate** where a change comes from (6.2.1).

**28.** Limits: $92\pm6$, that is **86% to 98%**. A week at 87% stays **within the limits** ($z=-2.5$): it is not a signal on its own, but it falls in the orange zone (between 2 and 3 standard deviations), to be watched; a week below 86%, or a long run of weeks below the average, would be a signal (6.3.4, 6.3.5).

**29.** Volume effect $=(110-100)\times10=+100$ dollars; price effect $=(9.5-10)\times110=-55$ dollars; total $+45$ dollars $=1{,}045-1{,}000$ (code above). The convention used (volume at the budgeted price, price on the actual quantities) makes the two effects **add up** to the variance (7.2).

**30.** The "five whys" consist in asking "why?" again and again to work back from a symptom to a cause. Each supposed cause is a **hypothesis**: you test it with the data (correlation, comparison, experiment); otherwise, all you can write is "likely cause" (7.3).

**31.** The 80/20 rule is an **order of magnitude** that does not always hold: here it takes 56 products out of 120 to reach 80% of revenue. An **ABC analysis** ranks the items in three groups according to their cumulative contribution (for example 80 / 15 / 5%), so that you can manage each class in its own way (8.1).

**32.** No, not before you understand the gap: the **definitions** may differ (which costs are counted, which customers are "new"?), and so may the period and the size of the business. A gap with a benchmark is a **question**, not a conclusion (8.2).

**33.** $400{,}000/0.38\approx1{,}052{,}632$ dollars of revenue (code above): below that, the business loses money (9.3).

**34.** $39{,}879/1{,}103{,}969\approx3.6\%$. The **gross margin** subtracts only the cost of goods sold (purchases corrected for the change in inventory); the **operating margin** also subtracts staff, rent, marketing, delivery, and the other costs (9.2).

**35.** You need a ROAS of at least $1/0.38\approx2.6$: below that, each dollar of advertising brings in less than a dollar of margin (10.2).

**36.** $6{,}078/127{,}022\approx4.78\%$. Conversion depends on the **source** (traffic from an email, sent to people who already know the shop, converts much better than social media traffic): the overall conversion varies with the traffic **mix**, not only with the quality of the website (10.1).

**37.** Safety stock $=1.65\times4\times\sqrt{10}\approx20.9$; reorder point $=12\times10+20.9\approx140.9$, that is about **141 units** (code above), assuming a lead time that is always 10 days (11.2).

**38.** $7/64\approx10.9\%$. With **few events** (7 departures), the confidence interval is very wide: a rate of 11% cannot be told apart from 5% or 20%; compare jobs or sites with caution (12.1).

**39.** A tornado chart ranks the parameters by the **effect on the result** of varying each of them, **one at a time**: it shows where uncertainty matters most. Its limit: it ignores the **dependencies** between parameters and relies on ranges chosen by hand (13.1).

**40.** You present the **median**, an **interval** (for example 80%), and the **probability of a loss**: "in a little more than one simulated case out of five, the year would end in the red". The simulation does not predict anything: it is worth only what the **assumptions** that feed it are worth (distributions, ranges, dependencies) (13.2, 13.3).

## Your self-assessment grid

For each row: **I can explain it** / **I can do it** / **to review**.

| Skill | Where to work on it again |
|---|---|
| Explore a variable and spot patterns | 1.1, 1.3 |
| Cross variables without falling into Simpson's paradox | 1.2 |
| Choose and read a test, interpret a p-value | 2.1, 2.4 |
| Design and read an A/B test | 2.2 |
| Calculate a sample size, a power | 2.5 |
| Read a correlation and tell it from causation | 2.3 |
| Fit and diagnose a regression | 3.1 |
| Interpret coefficients for non-specialists | 3.2 |
| Model a probability (logistic regression) | 3.3 |
| Segment customers and validate the segmentation | 4.1 |
| Read a cohort matrix without getting it wrong | 4.2, 4.4 |
| Calculate an RFM score, a customer lifetime value, a churn rate | 4.3 |
| Decompose a series, compare with last year | 5.1 |
| Smooth and forecast honestly | 5.2, 5.3 |
| Define a good KPI and a metric tree | 6.1, 6.2 |
| Set targets, baselines, and thresholds | 6.3 |
| Break down a variance and work back to the causes | 7 |
| Do a Pareto analysis, an ABC analysis, a benchmark | 8 |
| Read accounts, ratios, a break-even point | 9 |
| Analyze acquisition and marketing profitability | 10 |
| Analyze deliveries, inventory, and suppliers | 11 |
| Analyze headcount and equity with care | 12 |
| Measure sensitivity, simulate, compare scenarios | 13 |
| Answer a business question from end to end | Volume project |
