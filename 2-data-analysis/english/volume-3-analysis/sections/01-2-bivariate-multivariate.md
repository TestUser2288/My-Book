## 1.2 Bivariate and multivariate analysis

> **The owner's question.** "On the days I spend more on advertising, I sell more. And my website customers don't buy like the ones in the shop, do they?"

Once each variable is understood on its own, we look at them **two by two** (**bivariate** analysis), then **three or more at a time** (**multivariate** analysis). The goal is not yet to prove a cause, but to spot the **relationships** and to form precise questions. Once again, the method depends on the type of the two variables.

| Variable 1 | Variable 2 | Chart | Summary |
|---|---|---|---|
| Quantitative | Quantitative | scatter plot, smoothed curve | correlation (Pearson, Spearman) |
| Quantitative | Categorical | one box per group, means with intervals | mean and median per group |
| Categorical | Categorical | cross-tabulation, stacked bars | row profiles, rate per group |

### 1.2.1 Two quantitative variables: scatter plot and correlation

Let us take up the owner's remark: do the orders of the day depend on the advertising spend of the day? Each day is a point.

```python
for name, col in [("advertising", "ad_spend"), ("temperature", "avg_temp")]:
    pearson = days[col].corr(days["order_count"])
    spearman = days[col].corr(days["order_count"], method="spearman")
    print(f"correlation orders - {name}: {pearson:.2f} (Pearson), {spearman:.2f} (Spearman)")
```
<!--output-->
```text
correlation orders - advertising: 0.53 (Pearson), 0.38 (Spearman)
correlation orders - temperature: -0.21 (Pearson), -0.15 (Spearman)
```

```python hide
O.fig_scatter()
```
<!--output-->
```text
figure: ch01-scatter.png
```

![Orders of the day against the advertising spend of the day (left) and against temperature (right), with a smoothed curve.](figures/ch01-scatter.png)

On the left, the cloud slopes upward: Pearson's correlation is 0.53. The **smoothed curve** (a local regression, which follows the trend without imposing a straight line) shows that the relationship is not a perfect line: almost flat below \$200 of spend, then rising. On the right, the smoothed curve draws a "mountain": fewer orders, on average, when it is very cold or very hot, with a maximum around 10 °C (50 °F). The correlation is −0.21: a single number is a poor summary of a relationship that goes up and then comes back down.

> 💡 **Pearson, Spearman, and a picture.** **Pearson's** coefficient measures how closely the points line up along a **straight line**. **Spearman's** uses only the **ranks**: it measures whether the relationship is **monotonic** (always increasing or always decreasing), straight or not, and it is less sensitive to extreme values. When the two differ a lot (here 0.53 and 0.38 for advertising), it is a signal: the relationship is not a straight line, or a few extreme days weigh heavily. **Always draw the scatter plot before you believe a coefficient**: Volume I showed it with Anscombe's datasets.

Here is the most important point of this section. The correlation of 0.53 between advertising spend and orders **does not say** that advertising drives sales. Both variables may depend on a third one: **the season**. The owner spends more in November and December, and that is also when the shop sells the most. Let us check by comparing "within the same month": from each variable, we subtract the average of its month.

```python
days_m = days.assign(month=days["date"].dt.month)
for c in ["ad_spend", "order_count", "avg_temp"]:
    days_m[c + "_gap"] = days_m[c] - days_m.groupby("month")[c].transform("mean")
gap = days_m["order_count_gap"]
print("orders - advertising, within the same month:", round(days_m["ad_spend_gap"].corr(gap), 2))
print("orders - temperature, within the same month:", round(days_m["avg_temp_gap"].corr(gap), 2))
```
<!--output-->
```text
orders - advertising, within the same month: 0.1
orders - temperature, within the same month: -0.04
```

The correlation with advertising falls from 0.53 to 0.10, and the one with temperature goes from −0.21 to −0.04. **Most of the relationship came from the season.** A weak residual link (0.10) remains for advertising. Is it causal? Volume I raised the question; we will come back to it with the tools of chapter 3. Exploration has done its job: it has turned one question ("does advertising drive sales?") into another, more precise one ("**within the same season**, what is the effect of extra spending?").

### 1.2.2 A quantitative variable and a categorical variable: comparing groups

Comparing an amount across categories is the most common question an analyst gets: order value by channel, delivery time by carrier, spending by segment. We draw **one box per group**, side by side on the same axis, and we sum up with the **mean and its confidence interval**.

```python
def compare(df, group, value):
    g = df.groupby(group)[value].agg(["mean", "median", "std", "count"])
    g["half_width"] = 1.96 * g["std"] / np.sqrt(g["count"])
    return g.round(2).to_string()
print(compare(orders, "channel", "order_value"))
print(compare(deliveries, "carrier", "delivery_days"))
```
<!--output-->
```text
           mean  median    std  count  half_width
channel                                          
Shop     100.90   79.80  80.87  16975        1.22
Social   100.52   79.70  81.48   3957        2.54
Website   99.77   79.76  80.39  15463        1.27
           mean  median   std  count  half_width
carrier                                         
Carrier A  5.21     5.0  1.35   8734        0.03
Carrier B  5.82     6.0  1.32   6915        0.03
Carrier C  6.68     7.0  1.33   3771        0.04
```

```python hide
O.fig_groups()
```
<!--output-->
```text
figure: ch01-groups.png
```

![Order value by channel (left) and delivery time by carrier (right): two group comparisons.](figures/ch01-groups.png)

Two comparisons, two opposite conclusions.

- **Order value by channel.** The three boxes are almost identical. The means (\$100.9 in the shop, \$99.8 on the website, \$100.5 on social media) differ by less than \$1.2, and their intervals (±\$1.2, ±\$1.3, and ±\$2.5) **overlap widely**: we cannot say that the three channels have different order values. This does not prove that they are identical; but since the intervals are narrow, any gap between the shop and the website is hardly more than \$3 per order. That is a useful result: the owner can stop worrying that "website customers spend less".
- **Delivery time by carrier.** The means (5.2, 5.8, and 6.7 days) are more than half a day apart, and the intervals (±0.03 to ±0.04 day) do not overlap at all: the difference is **clear-cut**. Carrier C delivers on average a day and a half later than Carrier A, and 9.1% of its deliveries take more than 8 days, against 1.7% for A. Here is a real lead, which chapter 11 will follow.

> 🧭 **In practice: reading an interval.** When two confidence intervals **do not overlap**, the difference is probably real. When they overlap widely, you cannot claim anything (this is the logic of the tests in chapter 2). The case in between (a slight overlap) calls for a test: do not conclude by eye.

### 1.2.3 Two categorical variables: cross-tabulations and profiles

For two categorical variables, we build a **cross-tabulation**, then read it as **row percentages** (the profile of each group), not as raw counts. Counts depend on the size of the groups; profiles compare them on equal terms.

```python
t = pd.crosstab(orders["channel"], orders["delivery_mode"], normalize="index")
print((t * 100).round(1).to_string())
```
<!--output-->
```text
delivery_mode  Home delivery  Pickup point  Store pickup
channel                                                 
Shop                     0.0           0.0         100.0
Social                  54.7          38.4           6.9
Website                 55.4          37.5           7.1
```

```python hide
O.fig_profiles()
```
<!--output-->
```text
figure: ch01-profiles.png
```

![Delivery mode by channel, as a percentage of each channel's orders.](figures/ch01-profiles.png)

The contrast is sharp: **all** the shop's orders are store pickups (by definition of the channel), while the website and social media have nearly identical profiles (55% home delivery, 37 to 38% pickup point, 7% store pickup). This relationship is **structural**: it teaches us nothing new, it checks that the data follow a rule of the business. That, too, is a job of exploration.

Two other cross-tabulations are more instructive.

```python
lc = lines.merge(orders[["order_id", "channel"]], on="order_id")
lc["returned"] = lc["line_id"].isin(returns["line_id"])
print((lc.groupby("channel")["returned"].mean() * 100).round(1).to_dict())
t = pd.crosstab(orders["channel"], orders["promo_code"].replace("", "none"), normalize="index")
print((t * 100).round(1).to_string())
```
<!--output-->
```text
{'Shop': 3.1, 'Social': 6.7, 'Website': 9.0}
promo_code  HELLO  LOYALTY  SALE  none
channel                               
Shop          0.9      6.4   8.3  84.4
Social        0.7      6.6   8.8  83.9
Website       0.9      7.0   8.1  84.1
```

The **return rate** (share of lines sent back) depends strongly on the channel: 3.1% in the shop, 6.7% on social media, 9.0% on the website. **Promo codes**, on the other hand, are used the same way everywhere: about 84% of orders without a code in each channel, `SALE` between 8.1% and 8.8%. How can we say, without a test, whether a gap is "large"? We sum up the **strength** of the relationship between two categorical variables with a measure that goes from 0 (independence) to 1 (perfect association), *Cramér's V*, built from the **chi-square**:

```python
from scipy.stats import chi2_contingency
def cramer(t):
    chi2 = chi2_contingency(t)[0]
    return (chi2 / (t.values.sum() * (min(t.shape) - 1))) ** 0.5
print("channel and return:", round(cramer(pd.crosstab(lc["channel"], lc["returned"])), 3),
      "| channel and promo code:", round(cramer(pd.crosstab(orders["channel"], orders["promo_code"])), 3))
```
<!--output-->
```text
channel and return: 0.118 | channel and promo code: 0.01
```

The channel-return relationship (0.118) is **more than ten times** as strong as the channel-promo one (0.010): the channel matters for understanding returns, not for understanding the use of codes. The chi-square test, which tells whether a relationship is larger than chance would produce, is presented in chapter 2; for now, remember that **the larger the counts, the smaller the relationships the test detects**: to judge how **important** a relationship is, a measure of strength such as Cramér's V tells you more than the probability (the p-value) that the test returns.

### 1.2.4 Three variables or more

As soon as you cross three variables, two tools take over: **colors and facets** (small charts side by side, one per group) to **see**; the **correlation matrix** to **scan** many variables at once.

```python
cols = ["order_count", "revenue", "avg_temp", "rain_mm", "promo_active", "ad_spend"]
print(days[cols].corr().round(2).to_string())
```
<!--output-->
```text
              order_count  revenue  avg_temp  rain_mm  promo_active  ad_spend
order_count          1.00     0.92     -0.21    -0.03          0.07      0.53
revenue              0.92     1.00     -0.07    -0.04         -0.01      0.42
avg_temp            -0.21    -0.07      1.00    -0.03         -0.08     -0.36
rain_mm             -0.03    -0.04     -0.03     1.00          0.03      0.03
promo_active         0.07    -0.01     -0.08     0.03          1.00      0.14
ad_spend             0.53     0.42     -0.36     0.03          0.14      1.00
```

```python hide
O.fig_correlations()
```
<!--output-->
```text
figure: ch01-correlations.png
```

![Correlation matrix of the daily indicators.](figures/ch01-correlations.png)

You read the matrix by looking for the **dark** cells, and by distrusting each of them. Here:

- `order_count` and `revenue` are almost redundant (0.92): one explains the other, so there is no point in putting both in the same analysis.
- **Advertising** is related to orders (0.53) and to **temperature** (−0.36): the owner spends more when it is cold, that is, at the end of the year. This is the path of confounding: temperature does not act on advertising, it is the **season** that acts on both.
- **Rain** is related to nothing (from −0.04 to 0.03): at this scale (the day, all categories together), it does not show.
- The **promotion** seems unrelated to revenue (−0.01); the next section shows that this absence is deceptive.

> ⚠️ **Pitfall: a correlation matrix does not show nonlinear relationships.** A "mountain" relationship (temperature) can give a coefficient close to zero. A matrix **scans**, it does not **conclude**: every cell that interests you deserves its scatter plot.

### 1.2.5 Simpson's paradox in the real data

Here is the most disconcerting pitfall of bivariate analysis. Let us compare average daily revenue on days **with** and **without** a promotion.

```python
print("average revenue per day ($):", days.groupby("promo_active")["revenue"].mean().round(0).to_dict(),
      "| share of promotion days:", round(days["promo_active"].mean() * 100, 1), "%")
four = days_m[days_m["month"].isin([1, 6, 7, 11])]
m = four.groupby(["month", "promo_active"])["revenue"].mean().unstack().round(0)
m["gap ($)"] = m[1] - m[0]
print(m.rename(columns={0: "without promotion", 1: "with promotion"}).to_string())
```
<!--output-->
```text
average revenue per day ($): {0: 3339.0, 1: 3300.0} | share of promotion days: 14.0 %
promo_active  without promotion  with promotion  gap ($)
month                                                   
1                        2253.0          2601.0    348.0
6                        3338.0          3411.0     73.0
7                        3078.0          3283.0    205.0
11                       4224.0          4872.0    648.0
```

```python hide
O.fig_simpson()
```
<!--output-->
```text
figure: ch01-simpson.png
```

![Average daily revenue with and without a promotion: all days together (left), then within the same month (right).](figures/ch01-simpson.png)

All days together, promotion days bring in slightly **less** (\$3,300) than the others (\$3,339). It is tempting to conclude that the promotion **destroys** revenue. But look month by month: in **each** of the four months that contain both promotion days and days without one (January, June, July, November), promotion days bring in **more**: +\$348, +\$73, +\$205, and +\$648. Taken one by one, these gaps remain uncertain (the one in June may well be due to chance); it is the fact that they all point the same way that should catch your attention.

How can both readings be true at once? Because **promotions are not spread at random over the year**. They fall mostly in January and July (seasonal sales), two slow months: 105 of the 153 promotion days, against 21 in June and 27 in November. The days "without promotion" include December, the best month of the year, which has **no** promotion day at all. Comparing promotion days (mostly in low season) with days without a promotion (high season included) compares **different populations**. This is **Simpson's paradox**: a relationship observed on the whole reverses (or disappears) when you look at it **within each subgroup**.

> 💡 **Which number should you believe?** To answer "does the promotion drive sales?", you must compare **comparable** days: here, within the same month, because the season is the variable that weighs on everything else. The aggregate number is accurate, but it answers another question ("on average, are promotion days better?"), and it is a **bad** answer to the first one. The general rule: when a group is not formed at random, **look for the variable that determines both membership in the group and the outcome**. It is called a **confounder**.

The **built-in truth** of these data is that the promotion increases the number of orders on a given day by 18%. Over the four comparable months, exploration finds a rise in the same direction (for example, from 24 to 30 orders a day in January, from 44 to 55 in November), but not yet its exact size: isolating an effect takes a regression model, the subject of chapter 3.

### 1.2.6 What multivariate exploration allows, and what it does not

Three habits to keep from this section.

1. **A coefficient does not replace a picture.** Draw the scatter plot, the box, the profile.
2. **A relationship is not a cause.** Before you interpret, ask which third variable could act on both (the season, the channel, the size).
3. **Compare like with like.** When the groups are not formed at random, compare **at the same level of the confounder** (within the same month, within the same channel…), or adjust with a model.

> ✅ **Key takeaways.** The type of the two variables decides the chart and the summary: scatter plot and correlation (two quantitative), boxes and means with intervals (one of each), cross-tabulations and profiles (two categorical). Three variables: facets and a correlation matrix. The season explains most of the link between advertising and sales; Simpson's paradox shows that an aggregate number can say the opposite of every subgroup.

> 📒 **Practice.** Workbook, chapter 1: applications 1.3 and 1.4, exercises 1.5 to 1.8.
