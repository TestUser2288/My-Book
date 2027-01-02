## 2.3 Correlation analysis

An A/B test is not always possible: you cannot draw at random the weather, the season, or the customers who sign up in a given month. What remains is to **observe** and to measure **relationships** between variables: that is correlation. It is valuable for exploring, for forecasting, for forming hypotheses; it is dangerous as soon as it is read as a cause. This section gives the three coefficients, their limits, and three examples from the shop where a high correlation misleads.

### 2.3.1 Measuring a relationship: Pearson, Spearman, Kendall

The owner asks: "The more I spend on advertising, the more orders I get, right?" Let us take the shop's 1,096 days, with the daily advertising spend and the number of orders of the day. Three coefficients measure the relationship, each in its own way.

- **Pearson's** coefficient $r$ measures the **linear** relationship: it is +1 if the points lie exactly on a rising straight line, −1 on a falling one, 0 if there is no linear trend at all. It is sensitive to extreme values.
- **Spearman's** coefficient is Pearson's computed on the **ranks** (each value is replaced with its position in the ordering): it measures a **monotonic** relationship, not necessarily a linear one, and resists extreme values.
- **Kendall's** coefficient ($\tau$) compares **pairs** of observations: it is the difference between the share of pairs that go in the same direction (when spend goes up, orders go up) and the share of pairs that go in opposite directions. Its value is usually smaller than the other two, but it is more robust for small samples.

```python
x, y = days["ad_spend"], days["order_count"]
print("Pearson:", round(stats.pearsonr(x, y)[0], 3), "| Spearman:", round(stats.spearmanr(x, y)[0], 3),
      "| Kendall:", round(stats.kendalltau(x, y)[0], 3))
```
<!--output-->
```text
Pearson: 0.529 | Spearman: 0.384 | Kendall: 0.265
```

Pearson is 0.53, Spearman 0.38, and Kendall 0.27. All three are positive: days of high spend are, on average, days with more orders. The gap between Pearson and Spearman signals that the relationship is not a neat straight line: a few extreme days weigh on Pearson (the days at the end of the year, when spend and orders are both very high). Kendall's lower value does not indicate a weaker relationship: it simply follows a different scale (do not compare a $\tau$ with an $r$).

> 💡 **Intuition.** A correlation coefficient sums up a scatter plot in a single number. That number hides the shape of the cloud of points: **always look at the scatter plot** (Volume I, section 1.4.2).

### 2.3.2 Always look at the scatter plot, and beware of a single point

A single point can create a correlation. Let us take the first thirty days, where the relationship between spend and orders is weak, and add **one outlier day** (a spend of \$900 and 150 orders, for example a typing error).

```python
x30, y30 = days["ad_spend"].values[:30], days["order_count"].values[:30]
x31, y31 = np.r_[x30, 900], np.r_[y30, 150]
print("30 days: Pearson", round(np.corrcoef(x30, y30)[0, 1], 2),
      "| with the outlier day:", round(np.corrcoef(x31, y31)[0, 1], 2),
      "| Spearman:", round(stats.spearmanr(x31, y31)[0], 2))
```
<!--output-->
```text
30 days: Pearson 0.23 | with the outlier day: 0.89 | Spearman: 0.25
```

A single point takes Pearson from **0.23 to 0.89**; Spearman stays at **0.25**. That is why we compute both: a large gap between them is a warning sign.

### 2.3.3 Significance of a correlation, confidence interval

A coefficient computed on a sample is an **estimate**: it carries uncertainty, as a mean does. Two tools measure it.

- The **test of zero correlation** asks whether a correlation of this size could come from a population where the true correlation is zero. Its p-value depends on $r$, but also heavily on $n$: with 1,096 days, a correlation of **only 0.06** would be enough to fall below 0.05.
- The **confidence interval** is computed with the **Fisher transformation**: $z=\operatorname{arctanh}(r)$, which approximately follows a normal distribution with standard deviation $1/\sqrt{n-3}$; we compute the interval of $z$, then return to the scale of $r$ with $\tanh$.

```python
r, p = stats.pearsonr(x, y)
n = len(x)
z = np.arctanh(r); se = 1 / np.sqrt(n - 3)
ci = np.tanh([z - 1.96 * se, z + 1.96 * se])
r_min = np.tanh(1.96 * se)                                   # smallest correlation significant at 5% with this n
print("r =", round(r, 3), "| 95% CI:", ci.round(3), "| p =", f"{p:.0e}", "| smallest significant r:", round(r_min, 3))
```
<!--output-->
```text
r = 0.529 | 95% CI: [0.485 0.57 ] | p = 6e-80 | smallest significant r: 0.059
```

The correlation of 0.53 has a confidence interval from **0.49 to 0.57**: it is therefore **fairly well measured**, and chance alone does not explain it. (A little less well than the interval says: the formula assumes independent observations, but neighboring days look alike; the real interval is wider.) But *significant* does not mean *causal* or even *important*: as soon as $n$ is large, a tiny correlation is significant (here, from 0.06 up). The useful question is: "*what produces this relationship?*"

### 2.3.4 Correlation and confounding: advertising, season, temperature

The figure of 0.53 suggests that advertising sells. But advertising spend is **higher in November-December and in spring**, and November-December is also when customers order the most. The **season** pushes both variables in the same direction: it is a **confounder** (Volume I, section 1.4.3). To neutralize it, we compare days **of the same month**: from each day we subtract the mean of its month (36 months, from January 2023 to December 2025), for spend as well as for orders.

```python
month = days["month"]
dx = days["ad_spend"] - days.groupby("month")["ad_spend"].transform("mean")
dy = days["order_count"] - days.groupby("month")["order_count"].transform("mean")
print("raw correlation:", round(np.corrcoef(days["ad_spend"], days["order_count"])[0, 1], 2),
      "| within the same month:", round(np.corrcoef(dx, dy)[0, 1], 2))
```
<!--output-->
```text
raw correlation: 0.53 | within the same month: 0.11
```

Within the same month, the correlation falls from **0.53 to 0.11**. Much of the relationship came from the season. The figure shows the two scatter plots.

```python hide
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.3))
j = days.copy()
month_no = j["date"].dt.month
ax = axes[0]
sc = ax.scatter(j["ad_spend"], j["order_count"], c=month_no, cmap="viridis", s=7, alpha=0.7)
ax.set_xlabel("Advertising spend of the day ($)"); ax.set_ylabel("Orders of the day"); ax.set_title("Raw days: r = %.2f" % np.corrcoef(j["ad_spend"], j["order_count"])[0, 1], loc="left", fontsize=10)
cb = fig.colorbar(sc, ax=ax, ticks=[1, 6, 12]); cb.set_label("month", fontsize=8)
dmx = j["ad_spend"] - j.groupby("month")["ad_spend"].transform("mean"); dmy = j["order_count"] - j.groupby("month")["order_count"].transform("mean")
ax = axes[1]
ax.scatter(dmx, dmy, s=7, alpha=0.5, color=BLUE)
ax.set_xlabel("Spend, gap to the month's mean ($)"); ax.set_ylabel("Orders, gap to the month's mean"); ax.set_title("Within the same month: r = %.2f" % np.corrcoef(dmx, dmy)[0, 1], loc="left", fontsize=10)
fig.tight_layout(); fig.savefig("figures/ch02-ad-month.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```

![Left: advertising spend and orders of each day, colored by month (correlation 0.53); right: the same days after subtracting the mean of their month (correlation 0.11).](figures/ch02-ad-month.png)

A little of the relationship remains: is it real? A **regression** lets us control for several factors at once (the month, the day of the week, the promotion) and read the effect of spend "all else being equal" (chapter 3 comes back to this in detail).

```python
import statsmodels.formula.api as smf
m = smf.ols("order_count ~ ad_spend + promo_active + C(month) + C(weekday)", data=days).fit()
b, s, pv = m.params["ad_spend"], m.bse["ad_spend"], m.pvalues["ad_spend"]
print("orders per dollar of daily spend:", round(b, 4),
      "| 95% CI:", (b - 1.96 * s).round(4), "to", (b + 1.96 * s).round(4), "| p =", round(pv, 3))
```
<!--output-->
```text
orders per dollar of daily spend: 0.006 | 95% CI: -0.0004 to 0.0124 | p = 0.067
```

With the month, the day of the week, and the promotion controlled for, each additional dollar of daily spend is associated with **0.006 more orders** per day, but the interval (from −0.0004 to +0.0124) contains zero (p = 0.067): we cannot conclude.

**The built-in truth**: the real effect of advertising is **+1.5% orders for an additional \$1,000 of weekly spend**, that is, about 0.0035 orders per day and per dollar of daily spend: a value **inside the interval**, which the analysis can neither confirm nor rule out. The effect is small, and the daily noise is large. The raw correlation of **0.53** was therefore out of all proportion to the real effect: it mostly measured the season.

```python hide
ord_d = days["order_count"].mean()
true_per_dollar = 0.015 * ord_d / (1000 / 7)
print("average orders per day:", round(ord_d, 1), "| built-in effect (orders per $ of daily spend):", round(true_per_dollar, 4))
```
<!--output-->
```text
average orders per day: 33.2 | built-in effect (orders per $ of daily spend): 0.0035
```

A second example, even clearer: **temperature and garden sales**. On hot days, the shop sells many garden items; the correlation is strong.

```python
gar = (lines.merge(orders[["order_id", "order_date"]], on="order_id")
            .merge(products[["product_id", "category"]], on="product_id"))
per_day = gar.groupby("order_date").apply(lambda g: pd.Series({
    "garden": g.loc[g["category"] == "Garden", "quantity"].sum(), "total": g["quantity"].sum()}))
j2 = days.assign(key=days["date"].dt.strftime("%Y-%m-%d")).set_index("key").join(per_day).fillna(0)
j2["garden_share"] = j2["garden"] / j2["total"].replace(0, np.nan)
dt_ = j2["avg_temp"] - j2.groupby("month")["avg_temp"].transform("mean")
dp_ = j2["garden_share"] - j2.groupby("month")["garden_share"].transform("mean")
print("temperature × garden items sold:", round(j2[["avg_temp", "garden"]].corr().iloc[0, 1], 2),
      "| × garden share:", round(j2[["avg_temp", "garden_share"]].corr().iloc[0, 1], 2),
      "| within the same month:", round(np.corrcoef(dt_[dp_.notna()], dp_.dropna())[0, 1], 2))
```
<!--output-->
```text
temperature × garden items sold: 0.68 | × garden share: 0.83 | within the same month: 0.03
```

Temperature has a correlation of **0.68** with the number of garden items sold and of **0.83** with their share of sales; but **within the same month**, the correlation with the share falls to **0.03**. The **built-in truth**: the garden share depends on the **season** (on the average temperature of the month), not on the temperature of the day. The correlation of 0.83 was entirely due to the calendar.

> ⚠️ **Pitfall.** When two variables have a **common cause** (here, the season), they are correlated without one acting on the other. The four questions to ask in front of a correlation: *is there a third variable pushing both of them? A trend over time? A selection effect? Could the cause run the other way?*

### 2.3.5 Time series: the common trend

Correlations between **time series** are the most misleading of all, because two series that **drift** in the same direction (or in opposite directions) are correlated even if they have nothing to do with each other. A simulation is more convincing than an argument: we draw two independent **random walks** of 36 points (36 months, for example), that is, series obtained by accumulating noise terms that are unrelated to each other.

```python
def two_walks(seed):
    r = np.random.default_rng(seed).normal(size=(2, 36)).cumsum(axis=1)
    return np.corrcoef(r)[0, 1], np.corrcoef(np.diff(r))[0, 1]
pairs = np.array([two_walks(g) for g in range(2000)])
print("two independent series, 1st pair: r =", round(pairs[0, 0], 2), "| on the changes:", round(pairs[0, 1], 2))
print("pairs with |r| > 0.5: raw series", round((np.abs(pairs[:, 0]) > 0.5).mean(), 2),
      "| changes", round((np.abs(pairs[:, 1]) > 0.5).mean(), 3))
```
<!--output-->
```text
two independent series, 1st pair: r = -0.83 | on the changes: -0.08
pairs with |r| > 0.5: raw series 0.41 | changes 0.001
```

Out of 2,000 pairs of series **with no relationship at all**, **41%** have a correlation above 0.5 in absolute value (positive or negative): a figure that we would have taken for a result. If instead we correlate the **changes from one month to the next** (the differences), this percentage falls to almost nothing. That is the remedy: **difference** the series, or work with trend and seasonality removed (chapter 5).

```python hide
r = np.random.default_rng(3).normal(size=(2, 36)).cumsum(axis=1)
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.1))
axes[0].plot(r[0], color=BLUE, label="series 1"); axes[0].plot(r[1], color=ORANGE, label="series 2")
axes[0].set_xlabel("Month"); axes[0].set_title("Two unrelated series", loc="left", fontsize=10); axes[0].legend(frameon=False, fontsize=8)
axes[1].scatter(r[0], r[1], color=BLUE, s=14); axes[1].set_xlabel("series 1"); axes[1].set_ylabel("series 2")
axes[1].set_title("… and yet r = %.2f" % np.corrcoef(r)[0, 1], loc="left", fontsize=10)
fig.tight_layout(); fig.savefig("figures/ch02-walks.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```

![Left: two independent random walks of 36 months; right: their scatter plot, with a correlation of −0.72.](figures/ch02-walks.png)

A more modest example from the shop: the **cumulative number of customers signed up** and the **monthly orders** (2023 to 2025) both grow over time.

```python
om = orders.assign(m=pd.to_datetime(orders["order_date"]).dt.to_period("M")).groupby("m").size()
cu = pd.read_csv("data/customers.csv", parse_dates=["signup_date"])
cumul = (cu.assign(m=cu["signup_date"].dt.to_period("M")).groupby("m").size()
           .cumsum().reindex(om.index, method="ffill"))
print("correlation of the levels:", round(np.corrcoef(cumul.values, om.values)[0, 1], 2),
      "| of the monthly changes:", round(np.corrcoef(np.diff(cumul.values), np.diff(om.values))[0, 1], 2))
```
<!--output-->
```text
correlation of the levels: 0.41 | of the monthly changes: -0.11
```

The correlation of the levels (0.41) disappears (−0.11) when we look at the changes: both series rise, without sign-ups explaining orders month by month.

### 2.3.6 From correlation to causation

An observed correlation between A and B can have four explanations: **A causes B**, **B causes A**, a **third variable** causes both (the season), or **chance**. Telling these possibilities apart takes more than computing a coefficient. In increasing order of strength, you can:

1. **Control** for the known factors (compare within the same month, on the same day of the week, by regression): this is what we have just done, and it reduces confounding without eliminating it, because you can only control for what you have measured.
2. **Exploit a natural experiment**: an event that changes A without touching B directly (a website outage, a promotion decided for other reasons).
3. **Run an experiment** (an A/B test, section 2.2): the random draw is the only way to break all the common causes at once.

The promotion gives a last example. **The built-in truth**: on promotion days, the shop receives **18% more orders**. Yet the raw correlation between promotion and revenue is **−0.01**: almost zero. With the number of orders, it is only **0.07**. There are two reasons: promotions mostly take place in January and early summer, which are slack periods, and this hides the effect on orders; and the 20% discount reduces the value of the orders that use it, which weighs on revenue as well. Controlling for the month, the day of the week, and advertising:

```python
mp = smf.ols("np.log(order_count) ~ promo_active + ad_spend + C(month) + C(weekday)", data=days).fit()
print("raw correlation promotion × revenue:", round(days[["promo_active", "revenue"]].corr().iloc[0, 1], 2),
      "| promotion × orders:", round(days[["promo_active", "order_count"]].corr().iloc[0, 1], 2))
low, high = np.exp(mp.conf_int().loc["promo_active"]) - 1
print("estimated effect on orders:", f"{np.exp(mp.params['promo_active']) - 1:+.1%}",
      f"| 95% CI: {low:+.0%} to {high:+.0%}")
```
<!--output-->
```text
raw correlation promotion × revenue: -0.01 | promotion × orders: 0.07
estimated effect on orders: +18.7% | 95% CI: +14% to +24%
```

Once the calendar is controlled for, the estimated effect is **+19% orders** (interval from +14% to +24%; the built-in value is +18%), whereas the raw correlations were misleading. The regression recovered an effect that the correlation was hiding; but this worked only because **we knew what to control for**.

> ✅ **Key takeaways.** A correlation says that two variables vary together; it does not say why. Before giving it a meaning: look at the scatter plot, compare at equal trend and season, compute a confidence interval and, to decide whether to act, **test** (section 2.2). A strong correlation is a starting point for an experiment, not a finish line.

> 📒 **Practice.** Workbook, chapter 2: applications 2.5 and 2.6, exercises 2.9 to 2.11.
