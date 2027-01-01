## 1.4 Correlation and causation

Here is the question that comes up in every company: "On days when we spend more on advertising, we sell more. So advertising works, right?" The first half of the sentence is an observation about the data (a **correlation**); the second is a **claim about the world** (a **causation**). We move from one to the other far faster than we should. This section teaches you to measure a relationship, to read it correctly, and then to ask what produces it.

### 1.4.1 Measuring a relationship: covariance and correlation

For two quantities measured on the same days (advertising spend $x$ and the number of orders $y$), the **covariance** averages the products of the deviations from the mean:

$$\text{cov}(x,y)=\frac{1}{n-1}\sum_{i=1}^{n}(x_i-\bar x)(y_i-\bar y).$$

It is positive when $x$ and $y$ tend to be above or below their means **together**, negative when one is high while the other is low. But its scale depends on the units (dollars × orders). So we divide it by the two standard deviations to get **Pearson's correlation coefficient**, which has no unit and lies between $-1$ and $+1$:

$$r=\frac{\text{cov}(x,y)}{s_x\,s_y}=\frac{\sum(x_i-\bar x)(y_i-\bar y)}{\sqrt{\sum(x_i-\bar x)^2\;\sum(y_i-\bar y)^2}}.$$

$r=+1$: the points lie exactly on an increasing straight line; $r=-1$: on a decreasing one; $r=0$: no **linear relationship**. The square $r^2$ can be read as the share of the variation of $y$ that is "shared" with that of $x$ along the line.

**By hand on six days.** Let us take six days of November 2025, starting on Monday the 3rd: advertising spend (rounded to the dollar) and number of orders.

| Day | $x$ (ads, \$) | $y$ (orders) | $x-\bar x$ | $y-\bar y$ | product |
|---|---:|---:|---:|---:|---:|
| 1 | 242 | 32 | −153.2 | −14.3 | 2,195.4 |
| 2 | 358 | 45 | −37.2 | −1.3 | 49.6 |
| 3 | 374 | 32 | −21.2 | −14.3 | 303.4 |
| 4 | 583 | 41 | 187.8 | −5.3 | −1,001.8 |
| 5 | 325 | 58 | −70.2 | 11.7 | −818.6 |
| 6 | 489 | 70 | 93.8 | 23.7 | 2,220.7 |
| **Sum** | | | 0 | 0 | **2,948.7** |

(The products are computed before the deviations are rounded.) With $\bar x=395.2$ dollars, $\bar y=46.3$, $\sum(x-\bar x)^2=74{,}298.8$, and $\sum(y-\bar y)^2=1{,}137.3$:

$$r=\frac{2{,}948.7}{\sqrt{74{,}298.8\times1{,}137.3}}=\frac{2{,}948.7}{9{,}192.4}\approx0.32.$$

A moderate positive correlation. But **six days is very little**. Over four six-day periods of 2025 (this one included), we get coefficients of −0.81, −0.24, 0.32, and 0.45: from strongly negative to moderately positive, for the **same** underlying relationship. A correlation coefficient computed on few observations is **very unstable**; the idea of a confidence interval, from section 1.3, applies to $r$ too (with another formula).

```python hide
xs6 = np.array([242, 358, 374, 583, 325, 489.]); ys6 = np.array([32, 45, 32, 41, 58, 70.])
dx6, dy6 = xs6 - xs6.mean(), ys6 - ys6.mean()
chk = days[days["date"] >= "2025-11-03"].head(6)
assert np.allclose(chk["ad_spend"].round(0).values, xs6) and (chk["order_count"].values == ys6).all()
assert round((dx6 * dy6).sum(), 1) == 2948.7 and round((dx6 ** 2).sum(), 1) == 74298.8 and round((dy6 ** 2).sum(), 1) == 1137.3
assert round(np.corrcoef(xs6, ys6)[0, 1], 2) == 0.32
rs = []
for start in ("2025-03-10", "2025-06-02", "2025-09-15", "2025-11-03"):
    w = days[days["date"] >= start].head(6)
    rs.append(np.corrcoef(w["ad_spend"], w["order_count"])[0, 1])
NUM("r6_min", min(rs)); NUM("r6_max", max(rs))
NUM("r6_a", sorted(rs)[1]); NUM("r6_b", sorted(rs)[2])
```
<!--output-->
```text
NUM r6_min -0.8082914314683223
NUM r6_max 0.44517493122368657
NUM r6_a -0.23998599781895685
NUM r6_b 0.3219213746915459
```

Pearson's coefficient measures a **linear** relationship. When the relationship is monotonic (always increasing, or always decreasing) without being linear, or when there are extreme values, we prefer **Spearman's** coefficient, which is simply Pearson's coefficient computed on the **ranks** (each value is replaced by its position in increasing order): it depends only on the order, not on the scale, and it resists outliers.

> 📒 **Practice.** Workbook, chapter 1: exercise 1.11.

### 1.4.2 Always look at the scatter plot

A single number cannot sum up a relationship. The classic example comes from the statistician Francis Anscombe (1973): **four sets of eleven points** that have practically the same means, the same variances, and **the same correlation coefficient** ($r=0.816$), but very different shapes.

```python hide
ax1 = np.array([10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5.])
ay = [np.array([8.04, 6.95, 7.58, 8.81, 8.33, 9.96, 7.24, 4.26, 10.84, 4.82, 5.68]),
      np.array([9.14, 8.14, 8.74, 8.77, 9.26, 8.10, 6.13, 3.10, 9.13, 7.26, 4.74]),
      np.array([7.46, 6.77, 12.74, 7.11, 7.81, 8.84, 6.08, 5.39, 8.15, 6.42, 5.73]),
      np.array([6.58, 5.76, 7.71, 8.84, 8.47, 7.04, 5.25, 12.50, 5.56, 7.91, 6.89])]
ax4 = np.array([8, 8, 8, 8, 8, 8, 8, 19, 8, 8, 8.])
xx = [ax1, ax1, ax1, ax4]
rr = [np.corrcoef(a, b)[0, 1] for a, b in zip(xx, ay)]
assert all(abs(v - 0.816) < 0.001 for v in rr)
NUM("r_anscombe", rr[0])
fig, axs = plt.subplots(1, 4, figsize=(11.5, 2.9), sharex=True, sharey=True)
for k, (ax, a, b) in enumerate(zip(axs, xx, ay)):
    ax.plot(a, b, "o", color=BLUE, ms=5)
    slope, icpt = np.polyfit(a, b, 1)
    gx = np.array([3, 20]); ax.plot(gx, slope * gx + icpt, color=ORANGE, lw=1.6)
    ax.set_title(["A: linear relationship", "B: curve", "C: one isolated point", "D: a single point decides"][k], fontsize=9.5)
    ax.set_xlim(2, 20); ax.set_ylim(2, 14)
style.save(fig, "ch01-anscombe.png")
```
<!--output-->
```text
NUM r_anscombe 0.81642051634484
figure: ch01-anscombe.png
```

![Anscombe's four datasets: same means, same standard deviations, same regression line, and same correlation (0.816). A: a genuine linear relationship. B: a curved relationship, which the line describes poorly. C: a perfectly linear relationship, distorted by one isolated point. D: no relationship, except for one extreme point that creates the correlation all by itself.](figures/ch01-anscombe.png)

In set B, the relationship is **perfect but curved**; in C, a single isolated point lowers a perfect alignment; in D, there is **no** relationship, apart from one extreme point that manufactures the correlation on its own. The coefficient $r$ is **blind** to these differences. The rules that follow from this:

- **Always draw** the scatter plot before computing $r$.
- An $r$ close to 0 does not imply the **absence** of a relationship, only the absence of a *linear* one (a U-shaped relationship gives $r\approx0$).
- A high $r$ can be the work of a **single point**: remove it to see.
- The $r$ computed on **averages** (by month, by city) is generally stronger than the one computed on individuals, because averaging smooths out the noise: drawing conclusions about individuals from it is called the **ecological fallacy**.

### 1.4.3 Advertising and sales: a misleading correlation

Back to the owner. Over the shop's 1,096 days, the Pearson correlation between **the day's advertising spend** and **the day's revenue** is **0.42** (Spearman: 0.29). That is a clear positive relationship. Let us look at the scatter plot.

```python hide
import statsmodels.formula.api as smf
jj = days.copy()
jj["ads7k"] = jj["ad_spend"].rolling(7, min_periods=1).sum() / 1000
jj["rainy"] = (jj["rain_mm"] > 1).astype(int)
jj["t"] = np.arange(len(jj)) / 365.25
jj["lc"] = np.log(jj["order_count"])
n_days = len(jj)
NUM("n_days", n_days)
NUM("r_ads_rev", jj["ad_spend"].corr(jj["revenue"])); NUM("rho_ads_rev", jj["ad_spend"].corr(jj["revenue"], method="spearman"))
NUM("r2_ads_rev", jj["ad_spend"].corr(jj["revenue"]) ** 2 * 100)
jj["group"] = np.select([jj["month"].isin([11, 12]), jj["month"].isin([3, 4, 5])], ["November-December", "March to May"], "All other months")
for g, c_ in jj.groupby("group"):
    NUM("ads_" + g[:3], c_["ad_spend"].mean()); NUM("rev_" + g[:3], c_["revenue"].mean())
jj["ads_res"] = jj["ad_spend"] - jj.groupby("month")["ad_spend"].transform("mean")
jj["rev_res"] = jj["revenue"] - jj.groupby("month")["revenue"].transform("mean")
NUM("r_within", jj["ads_res"].corr(jj["rev_res"]))
fig, axs = plt.subplots(1, 2, figsize=(10.4, 3.9), constrained_layout=True)
colors = {"November-December": ORANGE, "March to May": AQUA, "All other months": BLUE}
ax = axs[0]
for g, c_ in jj.groupby("group"):
    ax.plot(c_["ad_spend"], c_["revenue"], ".", color=colors[g], ms=3.5, alpha=0.6, label=g)
ax.set_xlabel("advertising spend of the day ($)"); ax.set_ylabel("revenue of the day ($)"); ax.set_title(f"All days: r = {jj['ad_spend'].corr(jj['revenue']):.2f}")
ax.legend(fontsize=8, markerscale=3, loc="upper left")
ax = axs[1]
for g, c_ in jj.groupby("group"):
    ax.plot(c_["ads_res"], c_["rev_res"], ".", color=colors[g], ms=3.5, alpha=0.6)
ax.axhline(0, color=MUTED, lw=0.8); ax.axvline(0, color=MUTED, lw=0.8)
ax.set_xlabel("spend minus the month's average ($)"); ax.set_ylabel("revenue minus the month's average ($)")
ax.set_title(f"Within the same month: r = {jj['ads_res'].corr(jj['rev_res']):.2f}")
style.save(fig, "ch01-advertising.png")
```
<!--output-->
```text
NUM n_days 1096
NUM r_ads_rev 0.41517601017459865
NUM rho_ads_rev 0.2860107180039987
NUM r2_ads_rev 17.237111942449847
NUM ads_All 140.51475667189953
NUM rev_All 3006.2855886970174
NUM ads_Mar 236.37644927536232
NUM rev_Mar 3051.8109057971014
NUM ads_Nov 400.46393442622957
NUM rev_Nov 4895.374590163935
NUM r_within 0.04898908594976713
figure: ch01-advertising.png
```

![Left, each point is a day: advertising spend (horizontal) and revenue (vertical), colored by time of year. The November-December points (orange) are at the top right: high spend and high sales. Right, the same data after subtracting each month's average: within the same month, the relationship almost disappears.](figures/ch01-advertising.png)

The cloud on the left has a structure: the days of **November-December** (orange) have both the highest spend (\$400 a day on average, against \$141 in the other months outside spring) and the highest sales (\$4,895 a day against \$3,006). The **season** pushes up the spend (the shop advertises more before the holidays) and the sales (customers buy more before the holidays) **at the same time**. Advertising and sales are correlated because they **have a common cause**, the season.

To test this explanation, we compare days **of the same month**: from each day we subtract the average of its month, for spend and for revenue, and we look at the correlation between the **deviations**. It falls from 0.42 to **0.05** (right-hand chart): within a given month, a high-spend day is not noticeably better than a low-spend day. The initial coefficient was mostly measuring the **effect of the calendar**.

> 💡 **The confounder.** When a third quantity $Z$ (here the season) influences both $X$ (the spend) and $Y$ (the sales), $X$ and $Y$ are correlated **even if $X$ has no effect on $Y$**. We say that $Z$ is a **confounder** (or confounding factor). This is the fundamental reason why an observed correlation does not prove causation.

Can we go further, and put a number on the **true** effect of advertising? We compare days that differ only by their spend, holding constant at the same time the month, the day of the week, the promotion, the rain, and the trend (a **multiple regression**, covered in detail in Volume III of this series). Here is the result for the spend accumulated over the last seven days, in thousands of dollars, and the relative change in the number of orders:

| Effect of \$1,000 of weekly spend on the number of orders | Estimate | 95% interval |
|---|---:|---:|
| **Naive**: nothing held constant | +32% | from +28% to +36% |
| **Adjusted**: same month, day, promotion, rain, and trend | +0.7% | from −3.7% to +5.4% |
| **Built-in truth** | +1.5% | |

The naive estimate claims that an extra \$1,000 a week increases orders by **32%**: a huge result, which is an artifact of the season. Its interval is narrow and far from the truth: an interval says nothing about a confounder. The adjusted estimate is around **0.7%**, with an interval that contains both **zero** and the truth (+1.5%). Honestly: with three years of data and such a small effect, we **cannot tell** useful advertising from useless advertising. It is a modest conclusion, and it is the right one: to settle the matter, we would have to **vary the spend on purpose** (an experiment), not wait for the calendar to vary it for us.

```python hide
m_naive = smf.ols("lc ~ ads7k", data=jj).fit()
m_adj = smf.ols("lc ~ ads7k + C(month) + C(day_of_week) + promo_active + t + rainy", data=jj).fit()
ci_naive, ci_adj = (np.exp(m.conf_int().loc["ads7k"]) - 1 for m in (m_naive, m_adj))
NUM("ads_naive", (np.exp(m_naive.params["ads7k"]) - 1) * 100)
NUM("ads_naive_low", ci_naive[0] * 100); NUM("ads_naive_high", ci_naive[1] * 100)
NUM("ads_adj", (np.exp(m_adj.params["ads7k"]) - 1) * 100)
NUM("ads_adj_low", ci_adj[0] * 100); NUM("ads_adj_high", ci_adj[1] * 100)
NUM("promo_adj", (np.exp(m_adj.params["promo_active"]) - 1) * 100)
NUM("promo_low", (np.exp(m_adj.conf_int().loc["promo_active", 0]) - 1) * 100); NUM("promo_high", (np.exp(m_adj.conf_int().loc["promo_active", 1]) - 1) * 100)
NUM("trend_adj", (np.exp(m_adj.params["t"]) - 1) * 100)
assert m_adj.conf_int().loc["ads7k", 0] < 0.015 < m_adj.conf_int().loc["ads7k", 1]
```
<!--output-->
```text
NUM ads_naive 31.908406760730635
NUM ads_naive_low 28.245184475928898
NUM ads_naive_high 35.67626609340833
NUM ads_adj 0.7315144144337093
NUM ads_adj_low -3.68701279435798
NUM ads_adj_high 5.352749308463611
NUM promo_adj 19.175378725848002
NUM promo_low 14.270542134151022
NUM promo_high 24.290745709209773
NUM trend_adj 6.526876583838548
```

> 📒 **Practice.** Workbook, chapter 1: application 1.7.

### 1.4.4 Temperature and garden sales

A second, subtler example. In its `Garden` category, the shop sells watering cans, parasols, and deck chairs. Over the 1,096 days, the number of `Garden` lines sold in the day is correlated with the average temperature of the day (correlation coefficient of 0.69). Does the day's heat or cold drive garden purchases?

We repeat the previous test: comparing days **of the same month**. Within the same month, the correlation between the temperature deviation and the deviation in `Garden` lines is **0.00** to two decimals: nothing. Once again, it is **the season** that produces the relationship: in summer it is hot *and* people buy deck chairs; but a July day cooler than average does not sell fewer of them. (In this simulation, temperature affects the *choice of categories* through the typical climate of the month, never through the day's weather. In reality, the day's weather may have a real effect: the only way to know would be to measure it within the same season, as we have just done.)

```python hide
lj = li.assign(garden=(li["category"] == "Garden").astype(int)).groupby("order_date")["garden"].sum()
jj["garden"] = lj.reindex(jj["date"]).fillna(0).values
jj["temp_res"] = jj["avg_temp"] - jj.groupby("month")["avg_temp"].transform("mean")
jj["gar_res"] = jj["garden"] - jj.groupby("month")["garden"].transform("mean")
NUM("r_temp_garden", jj["avg_temp"].corr(jj["garden"])); NUM("r_temp_within", jj["temp_res"].corr(jj["gar_res"]))
```
<!--output-->
```text
NUM r_temp_garden 0.6912599496681746
NUM r_temp_within -0.00018640305890668435
```

### 1.4.5 Spurious correlations

Third pitfall: if you search long enough, you **find**. With 100 variables, there are $100\times99/2=4{,}950$ pairs. If each is tested at the usual 5% risk level, we expect to see about 5% of the pairs "significantly" correlated **by pure chance**, that is, some 250. Let us check with 100 series of 30 numbers drawn at random, **independent** by construction.

```python
import numpy as np
rng = np.random.default_rng(7)
series = rng.normal(size=(30, 100))                   # 100 unrelated variables, 30 observations
r = np.corrcoef(series.T)[np.triu_indices(100, 1)]    # the 4,950 correlations
print("pairs:", len(r), "| |r| > 0.36:", int((abs(r) > 0.36).sum()), "| largest |r|:", round(abs(r).max(), 2))
```
<!--output-->
```text
pairs: 4950 | |r| > 0.36: 271 | largest |r|: 0.63
```

```python hide
rng_f = np.random.default_rng(7)
ser = rng_f.normal(size=(30, 100)); rf = np.corrcoef(ser.T)[np.triu_indices(100, 1)]
NUM("n_pairs", len(rf)); NUM("n_spurious", (abs(rf) > 0.36).sum()); NUM("max_spurious", abs(rf).max()); NUM("share_spurious", (abs(rf) > 0.36).mean() * 100)
```
<!--output-->
```text
NUM n_pairs 4950
NUM n_spurious 271
NUM max_spurious 0.6337187308858852
NUM share_spurious 5.474747474747475
```

With 30 observations, a coefficient exceeds 0.36 in absolute value in about 5% of cases **when the variables are independent**; here we find **271 out of 4,950** (5.5%), and the largest reaches **0.63**, a number that would make a lovely chart in a presentation. None of these relationships is real. The lesson is that of **data dredging** (*p-hacking*): the more relationships you test, the surer you are to find a "remarkable" one. The remedy is to **state the hypothesis before** looking at the data, to **correct** for the number of comparisons (Volume III comes back to this), and above all to **check on new data**: a real relationship survives, a spurious one disappears.

### 1.4.6 From correlation to causation

When we observe that $X$ and $Y$ are correlated, there are **four** possible explanations:

1. **$X$ causes $Y$** (advertising sells).
2. **$Y$ causes $X$**: **reverse causation**. The owner sets the December budget according to the sales they expect: sales "cause" the spend.
3. **A third factor $Z$ causes both**: the **confounder** (the season).
4. **Chance**: a spurious correlation, especially when you went looking for one or when $n$ is small.

These explanations can combine, and the data alone do not say which is the right one. Drawing the situation helps: one arrow per supposed influence.

```python hide
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
fig, ax = plt.subplots(figsize=(7.6, 2.9)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 4)
def box(x_, y_, txt, col):
    ax.add_patch(FancyBboxPatch((x_ - 1.35, y_ - 0.34), 2.7, 0.68, boxstyle="round,pad=0.05", fc="white", ec=col, lw=1.8))
    ax.text(x_, y_, txt, ha="center", va="center", fontsize=9.5, color=INK)
def arrow(a, b, col, txt=None, ls="-", lw=1.8, dy=0.0, dx=0.0):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=14, color=col, lw=lw, ls=ls, shrinkA=2, shrinkB=2))
    if txt:
        ax.text((a[0] + b[0]) / 2 + dx, (a[1] + b[1]) / 2 + dy, txt, ha="center", fontsize=8.5, color=col)
box(5, 3.3, "Season", MUTED); box(1.7, 1.0, "Advertising spend", BLUE); box(8.3, 1.0, "Sales", ORANGE)
arrow((4.3, 2.95), (2.3, 1.4), MUTED, "strong influence", dx=-0.9, dy=0.1); arrow((5.7, 2.95), (7.7, 1.4), MUTED, "strong influence", dx=0.9, dy=0.1)
arrow((3.1, 1.0), (6.9, 1.0), RED, "real effect (small)", ls="--", dy=0.22)
style.save(fig, "ch01-confounder.png")
```
<!--output-->
```text
figure: ch01-confounder.png
```

![The confounder diagram for the shop. The season strongly influences both advertising spend and sales (gray arrows); the direct effect of spend on sales (dashed red arrow) is small. The observed correlation between spend and sales mixes the two paths.](figures/ch01-confounder.png)

How can we establish that a relationship is **causal**? The most solid method is the **randomized experiment**: we **decide at random** which customers (or which days) receive the "treatment" (the advertising, the promotion, the email) and we compare the groups. The random draw ensures that all confounders, known or unknown, are spread evenly between the groups on average; a difference larger than what chance can explain can then only come from the treatment. This is the **A/B test**, covered in detail in Volume III. When an experiment is impossible (we cannot draw the season at random), we **adjust** for measured factors, as we did; but the adjustment only neutralizes what we **thought** of measuring.

Because the shop's data are simulated, they allow a rare check: comparing what we estimate with what was **really** built in.

| Effect | Naive estimate | Adjusted estimate | Built-in truth |
|------------------------|---------:|------------------:|---------:|
| Promotion on the day's number of orders | +8% | +19% (from +14 to +24%) | +18% |
| Weekly spend (+\$1,000) on orders | +32% | +0.7% (from −3.7 to +5.4%) | +1.5% |
| Yearly trend in orders | | +6.5% | +6% |

For the **promotion**, the naive comparison (average number of orders on promotion days and on other days) gives +8%: most promotion days fall **in a seasonal dip** (the January and summer sales), which shrinks the apparent gap. Comparing at the same month, day of the week, and trend, we find +19%, very close to the +18% built in. Same method as for advertising, same confounder (the calendar), but **here** the effect is large enough to emerge from the noise, and **there** it is not. Adjusting for the measured factors therefore **recovered the effect of the promotion** and **deflated the effect of advertising**, without managing to measure it: two honest conclusions from the same tools.

```python hide
jj["promo_active"] = jj["promo_active"].astype(int)
NUM("promo_naive", (jj[jj["promo_active"] == 1]["order_count"].mean() / jj[jj["promo_active"] == 0]["order_count"].mean() - 1) * 100)
```
<!--output-->
```text
NUM promo_naive 7.800284461526474
```

> ⚠️ **Words matter.** "Advertising **increases** sales" is a causal claim; "sales are **higher** on days of heavy advertising" is an observation. In a report, write the observation, unless your method (experiment, careful adjustment, argument about the mechanism) justifies the claim, and **say which method it is**.

> ✅ **Key takeaways.** (1) $r$ measures a **linear** relationship, between −1 and +1; it is unstable on few data and blind to shape (Anscombe): **draw**. (2) A correlation has four explanations: cause, reverse cause, confounder, chance. (3) Comparing **within the same season** often makes a correlation disappear: the season, the calendar, and the size of customers are the usual confounders. (4) If you search long enough, you find: state the hypothesis first, check on new data. (5) The most solid causal evidence is the randomized experiment; failing that, adjust honestly and say what you could not measure.

> 📒 **Practice.** Workbook, chapter 1: application 1.7, exercises 1.11 and 1.12.
