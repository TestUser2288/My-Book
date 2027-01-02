## 3.1 Linear regression to explain and to estimate

This section builds regression step by step: first a line through six points, calculated by hand, then a model with several variables on the shop's 1,090 days, with its precautions for use. The common thread is the owner's question: *what does the promotion do, what does advertising do, all else being equal?*

### 3.1.1 A line that passes "as well as possible" through the points

Let us go back to the six days of Volume I (section 1.4.1): the ad spend $x$ (in dollars) and the number of orders $y$ of six days in November 2025, starting on Monday the 3rd. The cloud of points is scattered; yet we want a **rule** that gives, for a level of spend, an **expected** number of orders. The simplest one is a straight line:

$$\hat y = a + b\,x .$$

There are infinitely many lines. Regression keeps the one that **is the least wrong**, in the following sense: for each day, we measure the vertical gap $e_i=y_i-\hat y_i$ between the point and the line (the **residual**), and we choose the $a$ and $b$ that minimize the sum of the **squares** of these gaps. This is the method of **least squares**. Why squares? Because they keep positive and negative gaps from canceling out, and because they punish large errors more. The solution is written with the same sums as the correlation:

$$b=\frac{\sum (x_i-\bar x)(y_i-\bar y)}{\sum (x_i-\bar x)^2}=\frac{S_{xy}}{S_{xx}},\qquad a=\bar y-b\,\bar x .$$

The line always passes through the mean point $(\bar x,\bar y)$, and its **slope** $b$ is the covariance divided by the variance of $x$. With the sums from Volume I ($S_{xy}=2{,}948.7$, $S_{xx}=74{,}298.8$, $\bar x=395.2$, and $\bar y=46.3$):

$$b=\frac{2{,}948.7}{74{,}298.8}\approx 0.0397\ \text{order per dollar},\qquad a=46.3-0.0397\times395.2\approx 30.7.$$

With the unrounded values, the forecast is 30.7 orders for zero spend, plus 4.0 orders for each hundred dollars spent. The following table gives the predicted value and the residual for each day.

```python hide-code
x6 = np.array([242, 358, 374, 583, 325, 489.]); y6 = np.array([32, 45, 32, 41, 58, 70.])
chk = days[days["date"] >= "2025-11-03"].head(6)
assert np.allclose(chk["ad_spend"].round(0).values, x6) and (chk["order_count"].values == y6).all()
sxy, sxx = ((x6 - x6.mean()) * (y6 - y6.mean())).sum(), ((x6 - x6.mean()) ** 2).sum()
b6 = sxy / sxx; a6 = y6.mean() - b6 * x6.mean()
fit6 = a6 + b6 * x6; res6 = y6 - fit6
r2_6 = 1 - (res6 ** 2).sum() / ((y6 - y6.mean()) ** 2).sum()
tab6 = pd.DataFrame({"x (ads, $)": x6.astype(int), "y (orders)": y6.astype(int), "predicted": fit6.round(1), "residual e": res6.round(1), "e squared": (res6 ** 2).round(1)})
print(tab6.to_string(index=False))
print("sum of squared residuals:", round((res6 ** 2).sum(), 1), "| sum of residuals:", round(res6.sum(), 1))
assert round(sxy, 1) == 2948.7 and round(sxx, 1) == 74298.8
```
<!--output-->
```text
 x (ads, $)  y (orders)  predicted  residual e  e squared
        242          32       40.3        -8.3       68.1
        358          45       44.9         0.1        0.0
        374          32       45.5       -13.5      182.1
        583          41       53.8       -12.8      163.5
        325          58       43.5        14.5      208.8
        489          70       50.1        19.9      397.7
sum of squared residuals: 1020.3 | sum of residuals: -0.0
```

```python hide
NUM("slope6", round(b6, 6)); NUM("int6", round(a6, 3)); NUM("slope6x100", round(b6 * 100, 3)); NUM("r2_6", round(r2_6, 4))
NUM("ssr6", round((res6 ** 2).sum(), 1)); NUM("sst6", round(((y6 - y6.mean()) ** 2).sum(), 1))
```
<!--output-->
```text
NUM slope6 0.039687
NUM int6 30.651
NUM slope6x100 3.969
NUM r2_6 0.1029
NUM ssr6 1020.3
NUM sst6 1137.3
```

Two remarks. First, **the residuals cancel out** (their sum is zero): this is a property of the least squares line, not a coincidence. Second, the sum of squared residuals is 1,020.3, to be compared with the total variability of the orders around their mean, $\sum (y_i-\bar y)^2=1{,}137.3$. The ratio measures what the line has **explained**:

$$R^2=1-\frac{\sum e_i^2}{\sum (y_i-\bar y)^2}=1-\frac{1{,}020.3}{1{,}137.3}\approx 0.103 .$$

$R^2$ is the share of the variability of $y$ that the model reproduces. Here, 10%: ad spend explains **one tenth** of the differences between these six days, and that is exactly the square of the correlation found in Volume I (0.32). A positive slope, a modest $R^2$, six points: nothing can be concluded, and the next section teaches you to say so with numbers.

![Six days in November: ad spend and orders, least squares line, and residuals (vertical segments).](figures/ch03-least-squares.png)

```python hide
fig, ax = plt.subplots(figsize=(6.4, 3.6))
ax.scatter(x6, y6, color=BLUE, zorder=3, s=36)
xx = np.linspace(200, 620, 50); ax.plot(xx, a6 + b6 * xx, color=ORANGE, lw=1.8)
for xi, yi, fi in zip(x6, y6, fit6):
    ax.plot([xi, xi], [yi, fi], color=MUTED, lw=1.0, ls="--")
ax.axhline(y6.mean(), color=MUTED, lw=0.8, alpha=0.6); ax.text(205, y6.mean() + 1.2, "mean of orders", fontsize=8, color=MUTED)
ax.set_xlabel("Ad spend of the day ($)"); ax.set_ylabel("Orders of the day")
ax.set_title("The line that minimizes the sum of the squared gaps", loc="left")
fig.savefig("figures/ch03-least-squares.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```

The same calculation, done on the shop's 1,090 days, comes down to one library call. We regress the number of orders on the ad spend **of the day**.

```python
naive = smf.ols("order_count ~ ad_spend", data=days).fit()      # y ~ x: a straight line
print(naive.summary2().tables[1].round(3))
print("R2 =", round(naive.rsquared, 3), "| adjusted R2 =", round(naive.rsquared_adj, 3), "| n =",
      int(naive.nobs))
```
<!--output-->
```text
            Coef.  Std.Err.       t  P>|t|  [0.025  0.975]
Intercept  20.658     0.700  29.530    0.0  19.285  22.031
ad_spend    0.061     0.003  20.528    0.0   0.055   0.066
R2 = 0.279 | adjusted R2 = 0.279 | n = 1090
```

```python hide
NUM("naive_slope", round(naive.params["ad_spend"], 4)); NUM("naive_int", round(naive.params["Intercept"], 2)); NUM("naive_r2", round(naive.rsquared, 3))
NUM("naive_slope100", round(naive.params["ad_spend"] * 100, 2)); NUM("naive_se", round(naive.bse["ad_spend"], 4)); NUM("naive_lo", round(naive.conf_int().loc["ad_spend", 0], 4)); NUM("naive_hi", round(naive.conf_int().loc["ad_spend", 1], 4))
NUM("naive_t", round(naive.tvalues["ad_spend"], 1)); NUM("naive_r2adj", round(naive.rsquared_adj, 3))
```
<!--output-->
```text
NUM naive_slope 0.0605
NUM naive_int 20.66
NUM naive_r2 0.279
NUM naive_slope100 6.05
NUM naive_se 0.0029
NUM naive_lo 0.0547
NUM naive_hi 0.0663
NUM naive_t 20.5
NUM naive_r2adj 0.279
```

### 3.1.2 Reading a results table

The table above contains six numbers for each coefficient. Knowing them all, and knowing what they are for, is the first skill of an analyst who uses regression.

- **`Coef.`**: the estimate. The slope is 0.0605: on average, **one more dollar of advertising on the same day goes with 0.061 more orders**, that is, about 6 orders per \$100. The intercept (20.7) is the number of orders expected for zero spend.
- **`Std.Err.`**: the **standard error**, that is, the uncertainty of the estimate due to the sample (Volume I, section 1.3). The more days there are, the smaller it is; the more scattered the points, the larger it is. Here, 0.0029.
- **`t`**: the coefficient divided by its standard error (20.5). A useful rule of thumb: a $|t|$ above 2 signals a coefficient that sampling chance explains poorly.
- **`P>|t|`**: the **p-value**: the probability of getting a coefficient at least this far from zero **if** the real effect were zero. It is shown here as zero (in fact, it is below 0.0005). Careful: it says neither whether the effect is large nor whether it is causal.
- **`[0.025 ; 0.975]`**: the **95% confidence interval**: from 0.0547 to 0.0663. It is the most useful number to show the owner, because it says **how far off the estimate may be** through chance alone. It does not repair a model that lacks a variable: we are about to see this.

Below the table, two measures of overall quality. **$R^2$** (0.279) is the share of the variability of orders reproduced by the line. The **adjusted $R^2$** (0.279) corrects $R^2$ for the fact that adding a variable, even an absurd one, always makes it go up: a penalty is subtracted that depends on the number of variables $p$,

$$R^2_{\text{adjusted}}=1-(1-R^2)\,\frac{n-1}{n-p-1}.$$

With 1,090 days and a single variable, the correction is tiny; it becomes important when you add dozens of variables (we are going to do so).

> 💡 **Intuition.** A regression is a **summary**: it replaces a cloud of points with a rule and an order of magnitude of its errors. The standard error and the confidence interval answer "if I had observed other days, by how much would the coefficient have changed?". $R^2$ answers a different question: "by how much does the model reduce the uncertainty about the orders of a given day?". A coefficient can be very **precise** (small interval) and yet $R^2$ be **low**.

The line above claims that advertising brings in 6 orders per hundred dollars. Alas, this is the **same** trap as in section 1.4.3 of Volume I, and we are going to undo it by adding variables.

> 📒 **Practice.** Workbook, chapter 3: application 3.1 and exercises 3.1 to 3.3.

### 3.1.3 Moving to several variables: "all else being equal"

When you add explanatory variables, the line becomes a model with several inputs:

$$y = \beta_0+\beta_1x_1+\beta_2x_2+\dots+\beta_px_p+\varepsilon .$$

Each coefficient $\beta_k$ is then read **"all else being equal"**: it is the average change in $y$ when $x_k$ increases by one unit **and all the other variables in the model stay fixed**. This is the idea that answers the owner: compare days with and without a promotion **that are otherwise alike** (same day of the week, same month, same trend), instead of comparing January sale days with days in December.

We will use a variable that is more telling than the day's spend: the **spend of the last seven days**, `weekly_ads`, in thousands of dollars (an ad works for more than one day). We also take the **logarithm** of the orders as the quantity to explain, which will let us read the coefficients as percentages (section 3.1.5). Here is the full model; the "formula" syntax of `statsmodels` is written almost like the equation.

```python
f = "np.log(order_count) ~ promo_active + weekly_ads + rainy_day + C(weekday) + C(month) + t"
# cov_type="HAC": robust errors (section 3.1.7)
model = smf.ols(f, data=days).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
key = ["promo_active", "weekly_ads", "rainy_day", "t"]
print(model.summary2().tables[1].loc[key, ["Coef.", "Std.Err.", "[0.025", "0.975]"]].round(3))
print("R2 =", round(model.rsquared, 3), "| adjusted R2 =", round(model.rsquared_adj, 3))
```
<!--output-->
```text
              Coef.  Std.Err.  [0.025  0.975]
promo_active  0.175     0.025   0.127   0.224
weekly_ads    0.001     0.027  -0.052   0.055
rainy_day    -0.017     0.011  -0.039   0.005
t             0.063     0.006   0.051   0.075
R2 = 0.777 | adjusted R2 = 0.772
```

```python hide
ols = smf.ols(f, data=days).fit()                       # same coefficients, classical standard errors
ci = model.conf_int()
NUM("promo_pct", round(O.pct(model.params["promo_active"]), 1)); NUM("promo_lo", round(O.pct(ci.loc["promo_active", 0]), 1)); NUM("promo_hi", round(O.pct(ci.loc["promo_active", 1]), 1))
NUM("ads_pct", round(O.pct(model.params["weekly_ads"]), 2)); NUM("ads_lo", round(O.pct(ci.loc["weekly_ads", 0]), 1)); NUM("ads_hi", round(O.pct(ci.loc["weekly_ads", 1]), 1))
NUM("rain_pct", round(O.pct(model.params["rainy_day"]), 1)); NUM("rain_lo", round(O.pct(ci.loc["rainy_day", 0]), 1)); NUM("rain_hi", round(O.pct(ci.loc["rainy_day", 1]), 1))
NUM("trend_pct", round(O.pct(model.params["t"]), 1)); NUM("r2", round(model.rsquared, 3)); NUM("r2adj", round(model.rsquared_adj, 3)); NUM("n_param", len(model.params))
NUM("promo_coef", round(model.params["promo_active"], 3)); NUM("promo_p", round(model.pvalues["promo_active"], 6)); NUM("ads_coef", round(model.params["weekly_ads"], 4)); NUM("ads_p", round(model.pvalues["weekly_ads"], 2))
NUM("weekly_ads_sd", round(days["weekly_ads"].std(), 2)); NUM("weekly_ads_min", round(days["weekly_ads"].min(), 2)); NUM("weekly_ads_max", round(days["weekly_ads"].max(), 2))
```
<!--output-->
```text
NUM promo_pct 19.2
NUM promo_lo 13.5
NUM promo_hi 25.1
NUM ads_pct 0.14
NUM ads_lo -5.1
NUM ads_hi 5.7
NUM rain_pct -1.7
NUM rain_lo -3.8
NUM rain_hi 0.5
NUM trend_pct 6.5
NUM r2 0.777
NUM r2adj 0.772
NUM n_param 22
NUM promo_coef 0.175
NUM promo_p 0.0
NUM ads_coef 0.0014
NUM ads_p 0.96
NUM weekly_ads_sd 0.68
NUM weekly_ads_min 0.67
NUM weekly_ads_max 3.7
```

The four rows shown are the **effects of interest**. The full table has 22 coefficients, because it also contains the days of the week and the months (section 3.1.4). Let us read them as percentages (we will see in 3.1.5 why $e^{\beta}-1$):

- **The promotion**: +19.2% orders on promotion days, with a confidence interval from +13.5% to +25.1%. The effect is clear: the interval is far from zero.
- **Advertising**: +0.14% orders for \$1,000 more spent over the week, with an interval from −5.1% to +5.7%. The interval **contains zero**: the model **does not detect** an effect of advertising. That is not the same as saying that there is none; we will come back to this.
- **Rain**: −1.7% orders on rainy days, with an interval from −3.8% to +0.5%: rather negative, but close to what chance can produce.
- **Time** (in years): +6.5% orders a year, all else being equal: the shop's underlying trend.

The model explains 78% of the variability of the logarithm of orders (the adjusted $R^2$ is 0.772). But let us look above all at what happened to advertising: the line of the previous section promised a strong increase, and the full model no longer finds anything. To understand why, let us build the model **one step at a time**.

```python hide
fA = "np.log(order_count) ~ promo_active + weekly_ads"
fB = fA + " + C(weekday)"
fC = fB + " + C(month)"
rows = []
for name, fm in [("A. promotion and advertising alone", fA), ("B. + day of the week", fB), ("C. + month", fC), ("D. + rain and trend (full model)", f)]:
    m = smf.ols(fm, data=days).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
    rows.append((name, O.pct(m.params["promo_active"]), O.pct(m.params["weekly_ads"]), O.pct(m.conf_int().loc["weekly_ads", 0]), O.pct(m.conf_int().loc["weekly_ads", 1]), m.rsquared))
steps = pd.DataFrame(rows, columns=["model", "promo", "ads", "ads_lo", "ads_hi", "r2"])
for i, key_ in enumerate("ABCD"):
    NUM(f"mA_promo".replace("A", key_), round(steps.loc[i, "promo"], 1)); NUM(f"mA_ads".replace("A", key_), round(steps.loc[i, "ads"], 1)); NUM(f"mA_r2".replace("A", key_), round(steps.loc[i, "r2"], 2))
```
<!--output-->
```text
NUM mA_promo 2.4
NUM mA_ads 31.4
NUM mA_r2 0.25
NUM mB_promo 2.0
NUM mB_ads 31.5
NUM mB_r2 0.57
NUM mC_promo 18.8
NUM mC_ads -0.2
NUM mC_r2 0.76
NUM mD_promo 19.2
NUM mD_ads 0.1
NUM mD_r2 0.78
```

```python hide-code
t = steps.copy()
t["promo"] = t["promo"].map("{:+.1f}%".format); t["ads"] = t["ads"].map("{:+.1f}%".format)
t["ads (95% CI)"] = [f"[{lo:+.1f} ; {hi:+.1f}]" for lo, hi in zip(steps["ads_lo"], steps["ads_hi"])]
t["R2"] = t["r2"].map("{:.2f}".format)
print(t[["model", "promo", "ads", "ads (95% CI)", "R2"]].to_string(index=False))
```
<!--output-->
```text
                             model  promo    ads    ads (95% CI)   R2
A. promotion and advertising alone  +2.4% +31.4% [+25.7 ; +37.4] 0.25
              B. + day of the week  +2.0% +31.5% [+25.9 ; +37.4] 0.57
                        C. + month +18.8%  -0.2%   [-6.5 ; +6.6] 0.76
  D. + rain and trend (full model) +19.2%  +0.1%   [-5.1 ; +5.7] 0.78
```

This is the central result of the section. In model A, which controls for nothing, **advertising seems to increase orders by 31% per thousand dollars** a week and **the promotion seems useless** (+2.4%). The additions do not all matter equally: the day of the week (B) changes almost nothing, but the **month** (C) turns everything around. Why? Because ad spend is **higher in November and December and in the spring**, when sales are already high for other reasons, and because promotions fall in the slack periods of January and summer: comparing them without taking the month into account means comparing seasons, not effects.

> ⚠️ **Pitfall.** A coefficient is never "the effect of the variable": it is the effect **conditional on the other variables in the model**. Change the list of variables, and the coefficient changes, sometimes even its sign. Choosing which variables to control for is an analyst's decision (you must control for what influences both the supposed cause and the outcome, such as the season, but not for a consequence of the cause, such as the website visits brought in by the ads), not a technical detail.

![Estimated effect of advertising (per thousand dollars a week) and of the promotion, depending on the control variables added.](figures/ch03-step-by-step.png)

```python hide
fig, axs = plt.subplots(1, 2, figsize=(9, 3.4), sharey=False)
names = ["A", "B", "C", "D"]
axs[0].bar(names, steps["ads"], color=[RED, MUTED, MUTED, BLUE]); axs[0].axhline(0, color=INK2, lw=0.8)
axs[0].errorbar(names, steps["ads"], yerr=[steps["ads"] - steps["ads_lo"], steps["ads_hi"] - steps["ads"]], fmt="none", ecolor=INK2, lw=1, capsize=3)
axs[0].set_title("Effect of advertising (% per $ thousand a week)", loc="left", fontsize=10); axs[0].set_xlabel("model")
axs[1].bar(names, steps["promo"], color=[RED, MUTED, MUTED, BLUE]); axs[1].axhline(0, color=INK2, lw=0.8)
axs[1].set_title("Effect of the promotion (%)", loc="left", fontsize=10); axs[1].set_xlabel("model")
for i, v in enumerate(steps["ads"]):
    axs[0].text(i, steps["ads_hi"].iloc[i] + 1.5, f"{v:+.1f}", ha="center", fontsize=8)
for i, v in enumerate(steps["promo"]):
    axs[1].text(i, v + 0.5, f"{v:+.1f}", ha="center", fontsize=8)
axs[0].set_ylim(-10, 44); axs[1].set_ylim(0, 22)
fig.savefig("figures/ch03-step-by-step.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```

### 3.1.4 Categorical variables: days, months, channels

The day of the week and the month are **categories**, not quantities: day "6" is not "twice" day "3". The formula `C(weekday)` asks `statsmodels` to create, for every category except one, a **dummy variable** equal to 1 if the day belongs to that category and 0 otherwise. The category left out is the **reference** (here Monday, day 1, and January): each coefficient is read **relative to it**.

| day | coefficient (log) | effect relative to Monday |
|---|---:|---:|
| Tuesday (2) | −0.057 | −5.6% |
| Saturday (6) | +0.375 | +45.5% |
| Sunday (7) | −0.366 | −30.7% |

```python hide
def coef(name): return model.params[name]
NUM("c_tue", round(coef("C(weekday)[T.2]"), 3)); NUM("p_tue", round(O.pct(coef("C(weekday)[T.2]")), 1))
NUM("c_sat", round(coef("C(weekday)[T.6]"), 3)); NUM("p_sat", round(O.pct(coef("C(weekday)[T.6]")), 1))
NUM("c_sun", round(coef("C(weekday)[T.7]"), 3)); NUM("p_sun", round(O.pct(coef("C(weekday)[T.7]")), 1))
NUM("c_dec", round(coef("C(month)[T.12]"), 3)); NUM("p_dec", round(O.pct(coef("C(month)[T.12]")), 1)); NUM("p_aug", round(O.pct(coef("C(month)[T.8]")), 1))
NUM("n_dummies_day", 6); NUM("n_dummies_month", 11)
```
<!--output-->
```text
NUM c_tue -0.057
NUM p_tue -5.6
NUM c_sat 0.375
NUM p_sat 45.5
NUM c_sun -0.366
NUM p_sun -30.7
NUM c_dec 0.754
NUM p_dec 112.5
NUM p_aug -11.0
NUM n_dummies_day 6
NUM n_dummies_month 11
```

A Saturday brings +45.5% orders compared with a Monday, a Sunday −30.7%, all else being equal; December +112.5% compared with January. The choice of the reference does **not** change the model (the predictions are identical); it only changes how the coefficients are read: take as the reference the most natural or the most frequent category.

There are two pitfalls. The first is the **dummy variable trap**: you cannot include all seven days **and** a constant, because the seven dummies always add up to the constant (the columns would be perfectly redundant); hence the day left out. The second is to believe that a "significant" month or day is a discovery: February and July have no significant coefficient relative to January, and it is the set of months that matters (an overall test, which `statsmodels` gives with `anova_lm`, answers "does the month play a role?").

The channel (Shop, Website, Social) is handled in the same way, and section 3.3 will give an example with returns.

### 3.1.5 Logarithms: percentage effects and elasticities

Why explain the **logarithm** of orders rather than orders? Because in business, effects are almost always **proportional**: a promotion does not bring "6 more orders" every day, it brings "19% more", that is, about 4 on a quiet day with 20 orders and 11 on a busy day with 60. In a model on the logarithm, a coefficient $\beta$ is read as a relative change:

$$\ln y=\beta_0+\beta_1x_1+\dots \;\Longrightarrow\; \text{when }x_1\text{ increases by one unit, }y\text{ is multiplied by }e^{\beta_1}.$$

The percentage effect is therefore $e^{\beta_1}-1$. For a small coefficient, this is almost $\beta_1$ itself (0.1753 for the promotion gives $e^{0.1753}-1=19.2\%$, and not 17.5%); for a larger coefficient, the gap shows (December: coefficient 0.754, effect +112.5%).

> 📐 **Why $e^{\beta}-1$.** If $\ln y$ increases by $\beta$, then $y$ is multiplied by $e^{\beta}$: the percentage change is $e^{\beta}-1$. For $\beta=0.1$: $e^{0.1}=1.105$, that is, $+10.5\%$ and not $+10\%$.

If you also take the logarithm of the explanatory variable, the coefficient becomes an **elasticity**: a 1% change in $x$ goes with a $\beta$% change in $y$. Let us apply this to advertising (replacing `weekly_ads` with its logarithm):

```python
f_log = f.replace("weekly_ads", "np.log(weekly_ads)")
model_log = smf.ols(f_log, data=days).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
el, (lo, hi) = model_log.params["np.log(weekly_ads)"], model_log.conf_int().loc["np.log(weekly_ads)"]
print("advertising elasticity:", round(el, 3), "| 95% confidence interval:", round(lo, 3), "to",
      round(hi, 3))
```
<!--output-->
```text
advertising elasticity: -0.01 | 95% confidence interval: -0.088 to 0.067
```

```python hide
NUM("el", round(el, 3)); NUM("el_lo", round(lo, 3)); NUM("el_hi", round(hi, 3))
```
<!--output-->
```text
NUM el -0.01
NUM el_lo -0.088
NUM el_hi 0.067
```

The estimated elasticity is −0.010 (interval from −0.088 to +0.067): a 10% higher ad spend does not go with any detectable effect on orders. The interval runs from a slight decrease to a slight increase: the message is the same as before, **the data cannot settle the question**.

### 3.1.6 Interactions: does the effect depend on the context?

So far, the effect of the promotion has been assumed to be **the same** on every day of the week. Is that plausible? Perhaps a promotion "works" better on weekends. We test this hypothesis with an **interaction**: we add to the model the product of the promotion and the day of the week, and we look at whether this addition **improves** the model significantly.

```python
from statsmodels.stats.anova import anova_lm
model_int = smf.ols(f.replace("promo_active", "promo_active * C(weekday)"), data=days).fit()
test_int = anova_lm(ols, model_int)                  # F-test: does the interaction add anything?
print("p-value of the promotion x day interaction test:", round(test_int["Pr(>F)"].iloc[1], 3))
```
<!--output-->
```text
p-value of the promotion x day interaction test: 0.152
```

```python hide
NUM("p_inter", round(test_int["Pr(>F)"].iloc[1], 3))
```
<!--output-->
```text
NUM p_inter 0.152
```

The p-value is 0.15: nothing allows us to say that the promotion acts differently depending on the day (this does not prove that the effect is identical). So we keep the simple model, and this is a rule of caution: **do not add an interaction because you find it interesting**, but because a business reason or a test calls for it. Each added interaction costs precision and multiplies the results that are "significant by chance" (if you test twenty interactions, on average one will be significant at the 5% level even if none exists).

### 3.1.7 Checking the model: residuals, robustness, collinearity, influential points

A regression model rests on assumptions. You do not "prove" them, you **inspect** them with four checks, in order of seriousness.

**1. Look at the residuals.** If the model fits, the residuals (gaps between actual and predicted) have **no structure**: no curve, no fan shape. The plot of residuals against predicted values is the most useful check.

![Left, residuals of the full model against predicted values; right, quantile-quantile plot of the residuals.](figures/ch03-diagnostics.png)

```python hide
from statsmodels.stats.diagnostic import het_breuschpagan
from statsmodels.stats.stattools import durbin_watson
from statsmodels.stats.outliers_influence import variance_inflation_factor as vif
res = ols.resid; fitted = ols.fittedvalues
fig, axs = plt.subplots(1, 2, figsize=(9, 3.4), gridspec_kw={"wspace": 0.32})
axs[0].scatter(fitted, res, s=7, color=BLUE, alpha=0.5); axs[0].axhline(0, color=ORANGE, lw=1.2)
axs[0].set_xlabel("Predicted value (log of orders)"); axs[0].set_ylabel("Residual"); axs[0].set_title("Residuals and predicted values", loc="left", fontsize=10)
import scipy.stats as st
th = st.norm.ppf((np.arange(1, len(res) + 1) - 0.5) / len(res)); axs[1].scatter(th, np.sort(res) / res.std(), s=7, color=BLUE, alpha=0.6)
axs[1].plot([-3, 3], [-3, 3], color=ORANGE, lw=1.2); axs[1].set_xlabel("Quantiles of the normal distribution"); axs[1].set_ylabel("Quantiles of the residuals\n(standardized)"); axs[1].set_title("Quantile-quantile plot", loc="left", fontsize=10)
fig.savefig("figures/ch03-diagnostics.png", dpi=200, bbox_inches="tight"); plt.close(fig)
bp = het_breuschpagan(res, ols.model.exog)[1]; dw = durbin_watson(res)
NUM("bp_p", round(bp, 4)); NUM("dw", round(dw, 2))
NUM("se_promo_cl", round(ols.bse["promo_active"], 4)); NUM("se_promo_hac", round(model.bse["promo_active"], 4)); NUM("se_ads_cl", round(ols.bse["weekly_ads"], 4)); NUM("se_ads_hac", round(model.bse["weekly_ads"], 4))
X = ols.model.exog; x_names = ols.model.exog_names
NUM("vif_ads", round(vif(X, x_names.index("weekly_ads")), 1)); NUM("vif_promo", round(vif(X, x_names.index("promo_active")), 1)); NUM("vif_t", round(vif(X, x_names.index("t")), 1))
cd = ols.get_influence().cooks_distance[0]; top = np.argsort(cd)[-3:][::-1]
NUM("cook_threshold", round(4 / len(days), 4)); NUM("cook_max", round(cd[top[0]], 3)); NUM("cook_date1", days.loc[top[0], "date"].date()); NUM("cook_date2", days.loc[top[1], "date"].date()); NUM("n_cook", int((cd > 4 / len(days)).sum()))
NUM("cook_orders1", int(days.loc[top[0], "order_count"]))
```
<!--output-->
```text
NUM bp_p 0.0001
NUM dw 1.99
NUM se_promo_cl 0.0215
NUM se_promo_hac 0.0248
NUM se_ads_cl 0.0234
NUM se_ads_hac 0.0274
NUM vif_ads 8.7
NUM vif_promo 1.9
NUM vif_t 1.1
NUM cook_threshold 0.0037
NUM cook_max 0.034
NUM cook_date1 2024-01-01
NUM cook_date2 2024-01-02
NUM n_cook 59
NUM cook_orders1 14
```

The residuals are centered on zero, with no curvature, but their spread is **larger for days with few orders** (left part of the cloud): this is normal for counts, whose relative variability decreases as the level rises. The quantile-quantile plot (right) compares the residuals with a normal distribution: the points follow the diagonal, with slight departures at the ends. A formal test (Breusch-Pagan) confirms that the variance is not constant (p-value of 0.0001, that is, practically zero).

**2. Correct the standard errors.** A variance that changes does not invalidate the coefficients, but it distorts their **standard errors** and therefore the intervals. Likewise, in a series of consecutive days, one day's residuals may resemble those of the day before (**autocorrelation**). The Durbin-Watson statistic is 1.99 (close to 2: no notable autocorrelation), but we take the precaution of using **robust** standard errors (of the "HAC" type, which take both phenomena into account): this is what the option `cov_type="HAC"` used above does. The effect is modest here: the standard error of the promotion goes from 0.0215 to 0.0248, that of advertising from 0.0234 to 0.0274. Remember the principle: **the coefficients do not move, the intervals change**. Most often they widen, but not always: those of rain and of the trend narrow slightly here (workbook, application 3.4).

**3. Look for collinearity.** When two explanatory variables vary almost together, the model cannot attribute the effect to each of them separately: the coefficients become **unstable** and their intervals very wide. The **variance inflation factor** (VIF) measures this redundancy: it is 1 for a variable unrelated to the others, and people start to worry above 5 to 10. Here, ad spend has a VIF of 8.7 (it is closely tied to the months), the promotion 1.9, and time 1.1. Advertising is therefore the variable that the model finds **hardest to isolate**, which partly explains the width of its interval.

**4. Spot the influential days.** A single day can pull the line toward itself. **Cook's distance** measures how much the coefficients would change if that day were removed. A common threshold is $4/n$, that is, 0.0037 here; 59 days exceed it. The most influential is January 1, 2024 (distance 0.034), a day with very few orders (14) at the very start of January; the second is January 2, 2024. Nothing alarming: we look at these days, we understand why, and we check that the conclusions do not rest on them alone.

> ✅ **Key takeaways.** Four checks: (1) **residuals** with no structure, (2) **robust standard errors** when working with consecutive days, (3) **collinearity** (VIF), (4) **influential days**. None of them "validates" a model; they let you rule out the gross defects, and say honestly how much trust the intervals deserve.

> 📒 **Practice.** Workbook, chapter 3: applications 3.2 to 3.4 and exercises 3.4 to 3.8.

### 3.1.8 Explain or predict?

The same model can serve two purposes, which do not call for the same precautions.

- **Explain**: estimate the effect of a variable (promotion, advertising). What matters: the **right choice of control variables** and the **precision** of the coefficients (intervals). $R^2$ matters little: a model that explains little variance can still estimate an effect reliably.
- **Predict**: announce tomorrow's orders. What matters: the **error on days the model has not seen**. The $R^2$ calculated on the data used for fitting is misleading, since the model was tuned to stick to them.

So a forecast is judged on data that were **set aside**: we fit the model on 2023 and 2024, then we predict each day of 2025. As baselines, two naive forecasts: "the same day of the week, 364 days earlier" and model A of section 3.1.3 (promotion and advertising only).

```python
train, test = days[days["year"] <= 2024], days[days["year"] == 2025]   # past, then future
m_train = smf.ols(f, data=train).fit()
predicted = np.exp(m_train.predict(test))               # back from logarithms to orders
mae = (test["order_count"] - predicted).abs().mean()
print("mean absolute error in 2025:", round(mae, 2), "orders a day (observed mean:",
      round(test["order_count"].mean(), 1), ")")
```
<!--output-->
```text
mean absolute error in 2025: 4.44 orders a day (observed mean: 35.5 )
```

```python hide
mape = ((test["order_count"] - predicted).abs() / test["order_count"]).mean()
ref364 = days.set_index("date")["order_count"].shift(364).reindex(test["date"]).values
mae_naive364 = np.nanmean(np.abs(test["order_count"].values - ref364))
m_noseason = smf.ols(fA, data=train).fit()
mae_noseason = (test["order_count"] - np.exp(m_noseason.predict(test))).abs().mean()
NUM("mae", round(mae, 2)); NUM("mape", round(mape * 100, 1)); NUM("mae_364", round(mae_naive364, 2)); NUM("mae_noseason", round(mae_noseason, 2)); NUM("mean_test", round(test["order_count"].mean(), 1)); NUM("r2_train", round(m_train.rsquared, 3))
NUM("gain_364", round((1 - mae / mae_naive364) * 100, 0)); NUM("n_train", len(train)); NUM("n_test", len(test))
wk = test.assign(predicted=predicted.values, week_=test["date"].dt.to_period("W")).groupby("week_").agg(actual=("order_count", "mean"), predicted=("predicted", "mean"))
fig, ax = plt.subplots(figsize=(9, 3.4))
ax.plot(wk.index.to_timestamp(), wk["actual"], color=BLUE, lw=1.4, label="observed (weekly mean)")
ax.plot(wk.index.to_timestamp(), wk["predicted"], color=ORANGE, lw=1.4, label="predicted by the model (fitted on 2023-2024)")
ax.set_ylabel("Orders per day"); ax.legend(frameon=False, fontsize=8, loc="upper left"); ax.set_title("Forecasts for 2025 from a model that has never seen 2025", loc="left")
fig.savefig("figures/ch03-forecasts-2025.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```
<!--output-->
```text
NUM mae 4.44
NUM mape 12.9
NUM mae_364 6.66
NUM mae_noseason 8.98
NUM mean_test 35.5
NUM r2_train 0.757
NUM gain_364 33.0
NUM n_train 725
NUM n_test 365
```

![Mean orders per day, week by week, in 2025: observed, and predicted by a model fitted on 2023 and 2024.](figures/ch03-forecasts-2025.png)

The mean absolute error is 4.44 orders a day (12.9% on average), for a mean of 35.5 orders a day. Two comparisons put this in perspective: the forecast "same day, 364 days earlier" is off by 6.66 orders a day; model A, with no season, by 8.98. The full model therefore cuts the error of the naive baseline by about 33%. And the $R^2$ on the fitting data (0.76) does not tell you that: you have to measure **on days that were set aside**. One reservation: we gave the model the actual rain and ad spend of 2025. In real life, the calendar, the promotions, and the budget are known in advance, but not the rain; its effect is so small here that this changes almost nothing.

> ⚠️ **Pitfall.** A model can very well **explain** (reliable coefficients) and **predict** badly (a lot of noise around the mean), and the other way around. A good $R^2$ is neither necessary nor sufficient for estimating the effect of a promotion, and a "significant" coefficient does not guarantee a good forecast. Always say **which of the two uses** you are aiming for.

### 3.1.9 What the built-in truth said

Comparing with what was built into the data is the best way to know whether the method did its job. Here is what the full model recovered.

| Effect | Estimate (95% interval) | Built-in truth |
|---|---|---|
| Promotion | +19.2% (+13.5; +25.1) | +18% orders |
| Advertising, per \$1,000 a week | +0.1% (−5.1; +5.7) | +1.5% |
| Rain | −1.7% (−3.8; +0.5) | about −1.7% on average (−8% in the shop, +5% on the website, depending on the weight of each channel) |
| Saturday relative to Monday | +45.5% | +47% (1.40 against 0.95) |
| Trend per year | +6.5% | +6% |

The promotion is **recovered** (the built-in effect of +18% is inside the interval). So are the days of the week and the trend. Rain, whose effect is small and offset between channels, stays uncertain. As for advertising, **the built-in effect (+1.5%) is inside the interval, but the interval is too wide to measure it**: we cannot tell +1.5% from zero, nor from +5%. This is an important lesson: the absence of a detected effect is not proof of the absence of an effect. It would have taken many more days, or a deliberate experiment (varying the spend at random), to settle the question.

Finally, a word on **revenue**. If we redo the same model on revenue rather than on the number of orders, the effect of the promotion falls to +8.3%, instead of +19.2% on orders, with a wide interval, from +0.7% to +16.4%: the reason is that, on promotion days, a little more than half of the orders (55%) use the `SALE` code, which takes 20% off the price. The promotion **brings in** more orders, but each one **yields less**; the owner's question ("does it pay off?") does not come down to the number of orders.

```python hide
promo_orders = pd.read_csv("data/orders.csv", parse_dates=["order_date"]).merge(days.loc[days["promo_active"] == 1, ["date"]], left_on="order_date", right_on="date")
NUM("sale_share", round((promo_orders["promo_code"] == "SALE").mean() * 100, 1))
model_rev = smf.ols(f.replace("np.log(order_count)", "np.log(revenue)"), data=days).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
ci_rev = model_rev.conf_int().loc["promo_active"]
NUM("promo_rev_lo", round(O.pct(ci_rev[0]), 1)); NUM("promo_rev_hi", round(O.pct(ci_rev[1]), 1))
NUM("promo_rev", round(O.pct(model_rev.params["promo_active"]), 1)); NUM("ads_rev", round(O.pct(model_rev.params["weekly_ads"]), 1))
```
<!--output-->
```text
NUM sale_share 55.5
NUM promo_rev_lo 0.7
NUM promo_rev_hi 16.4
NUM promo_rev 8.3
NUM ads_rev -0.0
```

> ✅ **Key takeaways.**
> - Regression fits the line (or the plane) that **minimizes the sum of the squared gaps**; the slope is the covariance divided by the variance of $x$.
> - A coefficient is read "**all else being equal**": it depends on the other variables in the model. Change the controls, and it changes.
> - Always read **the confidence interval**, not just the p-value: a wide interval that contains zero and a narrow interval around zero do not say the same thing.
> - On the logarithm of $y$, $e^{\beta}-1$ is the percentage effect; with a logarithm on each side, $\beta$ is an elasticity.
> - Four checks: residuals, robust standard errors, collinearity (VIF), influential points.
> - **Explaining** requires the right controls; **predicting** requires **data that were set aside**.

> 📒 **Practice.** Workbook, chapter 3: application 3.5 and exercises 3.9 and 3.10.
