# Chapter 3: Regression for Business Questions

> "All else being equal: the most beautiful phrase in statistics, and the easiest to misuse."

One Tuesday morning in December, the owner puts a sheet of paper on your desk: the schedule for the January sale. She is hesitating between three weeks of promotion and two.

"When we run a promotion, we get more orders, anyone can see that. But in January we always sell little, and in December we always sell a lot. **How many orders a day does the promotion really bring us?** And the advertising: I spend more than \$1,000 a week, does it pay off?"

You already know half of the answer. In Volume I (section 1.4), you learned to measure a **correlation** and to be wary of it: advertising and sales rise together because **the season** makes them rise together. But "being wary" does not answer the owner's question. You need a tool that **separates the effects**: the share due to the promotion, the share due to the day of the week, the share due to the season, the share due to advertising. That tool is **regression**.

Regression is probably the most widely used statistical method in business, for two very different reasons. You can use it to **explain** ("the promotion increases orders by 19%") or to **estimate** and predict ("how many orders tomorrow?"). These two uses do not call for the same precautions, and this chapter teaches you not to confuse them.

## The path through this chapter

The **core path** has two sections:

- **3.1 Linear regression to explain and to estimate**: *how does a line, then a plane, then a model with several variables sum up a relationship?* Least squares by hand, reading a results table, categorical variables (days, months, channels), logarithms, interactions, the checks (residuals, collinearity, influential points), and the difference between explaining and predicting.
- **3.2 Interpreting coefficients for non-specialists**: *how do you say what the model says, without betraying it?* Model sentences, percentage effects, effect plots, what can and cannot be compared, and the wording mistakes that do the most damage.

An optional section (➕) completes the picture: **3.3 Logistic regression for business outcomes**, when the quantity to explain is no longer a number but a yes or a no (is an order line returned?), with odds, odds ratios, and the choice of a decision threshold.

> 🧭 **How to read this chapter.** The common thread is the owner's question. At each step, we compare what the model finds with what we know, since the shop's data are **simulated**: we know the **built-in** effect of the promotion, of advertising, of rain, of the days of the week. This "truth" is how we see when a regression keeps its promise, and when it cannot keep it (for example when the effect is too small to be measured).

## The chapter's data

> 📦 **The data.** Two sets of data from the shop, which you have known since Volume I.
>
> - `daily_activity.csv`: one row per day from January 2023 to December 2025 (1,096 days, of which 1,090 are usable here: the spend of the last seven days does not exist for the first six), with the day's number of orders and revenue, the temperature, the rain, a **promotion** indicator (winter and summer sales, "Black Friday" week), and the day's **ad spend**. We will add the spend of the **last seven days**, which is more telling than that of a single day.
> - `order_lines.csv`, `orders.csv`, `returns.csv`, and `products.csv`: the 83,905 order lines, with their channel, their category, and whether or not they were returned (section 3.3).
>
> The data are already clean (cleaning is the subject of Volume II). They are **simulated** by `build/shop_data_a1.py`.

```python
import pandas as pd
import statsmodels.formula.api as smf
import tools_ch03 as O

days = O.load_days()      # one day per row, with the spend of the last seven days in $ thousand
print(len(days), "days;", days["date"].min().date(), "->", days["date"].max().date())
print("orders per day: mean", round(days["order_count"].mean(), 1), "| promotion days:",
      int(days["promo_active"].sum()))
```
<!--output-->
```text
1090 days; 2023-01-07 -> 2025-12-31
orders per day: mean 33.3 | promotion days: 153
```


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


Two remarks. First, **the residuals cancel out** (their sum is zero): this is a property of the least squares line, not a coincidence. Second, the sum of squared residuals is 1,020.3, to be compared with the total variability of the orders around their mean, $\sum (y_i-\bar y)^2=1{,}137.3$. The ratio measures what the line has **explained**:

$$R^2=1-\frac{\sum e_i^2}{\sum (y_i-\bar y)^2}=1-\frac{1{,}020.3}{1{,}137.3}\approx 0.103 .$$

$R^2$ is the share of the variability of $y$ that the model reproduces. Here, 10%: ad spend explains **one tenth** of the differences between these six days, and that is exactly the square of the correlation found in Volume I (0.32). A positive slope, a modest $R^2$, six points: nothing can be concluded, and the next section teaches you to say so with numbers.

![Six days in November: ad spend and orders, least squares line, and residuals (vertical segments).](figures/ch03-least-squares.png)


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


The four rows shown are the **effects of interest**. The full table has 22 coefficients, because it also contains the days of the week and the months (section 3.1.4). Let us read them as percentages (we will see in 3.1.5 why $e^{\beta}-1$):

- **The promotion**: +19.2% orders on promotion days, with a confidence interval from +13.5% to +25.1%. The effect is clear: the interval is far from zero.
- **Advertising**: +0.14% orders for \$1,000 more spent over the week, with an interval from −5.1% to +5.7%. The interval **contains zero**: the model **does not detect** an effect of advertising. That is not the same as saying that there is none; we will come back to this.
- **Rain**: −1.7% orders on rainy days, with an interval from −3.8% to +0.5%: rather negative, but close to what chance can produce.
- **Time** (in years): +6.5% orders a year, all else being equal: the shop's underlying trend.

The model explains 78% of the variability of the logarithm of orders (the adjusted $R^2$ is 0.772). But let us look above all at what happened to advertising: the line of the previous section promised a strong increase, and the full model no longer finds anything. To understand why, let us build the model **one step at a time**.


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


### 3.1.4 Categorical variables: days, months, channels

The day of the week and the month are **categories**, not quantities: day "6" is not "twice" day "3". The formula `C(weekday)` asks `statsmodels` to create, for every category except one, a **dummy variable** equal to 1 if the day belongs to that category and 0 otherwise. The category left out is the **reference** (here Monday, day 1, and January): each coefficient is read **relative to it**.

| day | coefficient (log) | effect relative to Monday |
|---|---:|---:|
| Tuesday (2) | −0.057 | −5.6% |
| Saturday (6) | +0.375 | +45.5% |
| Sunday (7) | −0.366 | −30.7% |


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


The p-value is 0.15: nothing allows us to say that the promotion acts differently depending on the day (this does not prove that the effect is identical). So we keep the simple model, and this is a rule of caution: **do not add an interaction because you find it interesting**, but because a business reason or a test calls for it. Each added interaction costs precision and multiplies the results that are "significant by chance" (if you test twenty interactions, on average one will be significant at the 5% level even if none exists).

### 3.1.7 Checking the model: residuals, robustness, collinearity, influential points

A regression model rests on assumptions. You do not "prove" them, you **inspect** them with four checks, in order of seriousness.

**1. Look at the residuals.** If the model fits, the residuals (gaps between actual and predicted) have **no structure**: no curve, no fan shape. The plot of residuals against predicted values is the most useful check.

![Left, residuals of the full model against predicted values; right, quantile-quantile plot of the residuals.](figures/ch03-diagnostics.png)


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


> ✅ **Key takeaways.**
> - Regression fits the line (or the plane) that **minimizes the sum of the squared gaps**; the slope is the covariance divided by the variance of $x$.
> - A coefficient is read "**all else being equal**": it depends on the other variables in the model. Change the controls, and it changes.
> - Always read **the confidence interval**, not just the p-value: a wide interval that contains zero and a narrow interval around zero do not say the same thing.
> - On the logarithm of $y$, $e^{\beta}-1$ is the percentage effect; with a logarithm on each side, $\beta$ is an elasticity.
> - Four checks: residuals, robust standard errors, collinearity (VIF), influential points.
> - **Explaining** requires the right controls; **predicting** requires **data that were set aside**.

> 📒 **Practice.** Workbook, chapter 3: application 3.5 and exercises 3.9 and 3.10.


## 3.2 Interpreting coefficients for non-specialists

A model that stays in a notebook has been of no use to anyone. The owner does not read regression tables: she wants a sentence, an order of magnitude, and an idea of how reliable it is. This section teaches you to translate coefficients into accurate sentences, to show them, to compare variables without abuse, and to avoid the wordings that make the model say what it does not say.

### 3.2.1 One sentence, three ingredients

A good sentence of interpretation contains **three** ingredients: the **effect** (how much?), its **uncertainty** (between what and what?), and its **conditions** (relative to what, with what else held equal?). For the promotion:

> "All else being equal (same day of the week, same month, same level of advertising, same weather, same trend), a promotion day goes with about **19% more orders**, that is, **5.7 more orders** per promotion day, with an uncertainty of between **4.2 and 7.1** orders (95% confidence interval)."

Going from the percentage to the number of orders takes a base: promotion days have 35.4 orders on average, which corresponds to 29.7 without the promotion; the difference is 5.7. For advertising, the sentence is different, because the interval contains zero:

> "The model does not detect an effect of advertising on the number of orders: \$1,000 more in weekly spend corresponds to +0.1% orders, with an uncertainty of −5.1% to +5.7%. Our data do not let us say whether the effect is zero or a few percent."

This is an honest sentence, and it is **useful**: it tells the owner that these data can neither justify the ad spend **nor** show that it is useless.

| Coefficient | What you say | What you do not say |
|---|---|---|
| Promotion: +19% | "A promotion day brings about 19% more orders, all else being equal" | "The promotion causes 19% more sales everywhere and always" |
| Advertising: +0.1% (−5.1; +5.7) | "No effect detected; an effect of a few percent is not ruled out" | "Advertising does not work" |
| Rain: −1.7% (−3.8; +0.5) | "Rainy days may be a little quieter; the effect, if there is one, is small" | "Rain has no effect" |
| Saturday: +46% | "For the same month and comparable conditions, a Saturday brings nearly 46% more orders than a Monday" | "We should stay open longer on Saturdays" |


### 3.2.2 Points or percent? Relative effect, absolute effect, effect on revenue

Three confusions keep coming back.

**Relative or absolute.** "+19%" is a **relative** effect: it is worth 5.7 orders on a promotion day with 35 orders, but far less on a January day with 20 orders. Saying "+19%" requires stating the base; saying "+6 orders" requires stating which days you have in mind.

**Points or percent.** If the return rate goes from 6% to 8%, that is an increase of 2 percentage **points**, but of 33% **in relative terms** (Volume I, section 1.5.1). A regression coefficient on the logarithm is always relative; the coefficient of a linear regression on a rate is in points.

**Orders or revenue.** What the owner calls "paying off" is revenue, or even margin, not the number of orders. Let us redo the estimate on the day's revenue: there the promotion is worth +8.3%, instead of +19.2% for orders. Promotions bring customers in, but with discounts; in dollars, the effect of a promotion day is about **\$252** of extra revenue, with a very wide range, from \$23 to \$464 (leaving aside the effect on margin, which would have to be measured with the cost of the products: see chapter 9).


Here is the answer, in numbers, to the owner's decision (three weeks of promotion in January rather than two): **one more week of promotion**, that is, 7 days, represents about \$1,763 of extra revenue (from \$163 to \$3,251 according to the interval), **provided** that January days behave like the promotion days of the whole dataset (a strong assumption) and that the promotion does not merely bring forward purchases that would have taken place later, and before looking at margin. It is an order of magnitude, not a forecast.

### 3.2.3 Showing the effects

A table of coefficients is a poor medium. Two charts say what matters.

**The effect plot** shows, for each variable of interest, the estimate and its confidence interval, on the same scale (in percent), with a vertical line at zero. You see at a glance what is detected (the interval does not touch zero) and what is not. **The marginal effect plot** shows what the model predicts when **a single** variable changes, the others staying as they are: here, the average number of orders per day as a function of weekly ad spend.

![Left, estimated effects as a percentage of orders, with 95% confidence intervals (orange dot: the interval contains zero). Right, mean orders per day predicted by the model according to weekly ad spend, with the uncertainty band.](figures/ch03-effects.png)


On the right, the curve is almost **flat**: from \$0.7 thousand to \$3.7 thousand of weekly spend, mean orders go from 32.8 to 32.9 a day, and the uncertainty band at the right edge (29.2 to 37.2) covers an increase as well as a decrease. Showing this band to the owner is worth more than a long speech: the model has no answer about advertising.

> 💡 **Intuition.** Effect plots make visible something that tables hide: a "non-significant" effect is not a zero effect, it is an **interval that contains zero**, and its width matters. An interval running from −5% to +6% does not say "zero"; it says "we do not know". A narrow interval, like that of rain, says more: if there is an effect, it is small.

### 3.2.4 Comparing variables: standardization and importance

"Which variable matters most?" is a natural question. The trap is that coefficients **cannot** be compared directly, because the units differ: a coefficient for the promotion (0 or 1) and a coefficient for advertising (per thousand dollars) do not measure the same "step".

A first approach is to **standardize**: measure the effect of one standard deviation of the variable. Weekly ad spend has a standard deviation of \$0.68 thousand (between \$0.7 thousand and \$3.7 thousand); one standard deviation of advertising corresponds to +0.1% orders. This is no more telling than the coefficient per thousand dollars, but it allows a comparison with the standard deviation of another continuous variable.

A second approach measures the **contribution of each variable to the explained variance**: by how much does $R^2$ fall when the variable or the group of variables (day of the week, month, and so on) is removed from the model?

![Drop in the model's R2 when each group of variables is removed.](figures/ch03-importance.png)


The **day of the week** alone explains 32 points of $R^2$, the month 15, the trend 2, the promotion 1, advertising and rain almost nothing. Should we conclude that the promotion is "not very important"? No, and that is the lesson of this section: **importance for explaining variance is not a lever for action**. The day of the week explains a lot of the variation, but you cannot switch it on; the promotion explains little of it because it concerns only 153 days out of 1,090, but it is **the** variable that the owner can decide on. For a decision, look at the **effect of the variable you can control**, with its interval, not at its rank in a league table of importance.

> ⚠️ **Pitfall.** Rankings of importance depend on the **variability** of each variable in the data (a variable that hardly varies explains little) and on the **method** when variables are linked to one another (what advertising and the month explain in common is credited to neither of them here), and they say nothing about **causation**. Use them to understand the structure of the model, not to rank actions.

### 3.2.5 Wordings to avoid

Here are the sentences you will hear most often, and their corrected version.

| Faulty wording | Why it is faulty | Correct version |
|---|---|---|
| "The promotion **causes** 19% of orders." | A regression on observational data measures an association, adjusted for the variables included: forgotten factors may remain. | "On comparable days, promotion days have 19% more orders." |
| "The rain coefficient is small, **so rain does not matter**." | An interval that contains zero says "uncertain", not "zero". And the effect is offset between channels. | "No net effect of rain detected; it may be small." |
| "p < 0.05: **the effect is important**." | The p-value says whether the effect can be told apart from chance, not whether it is large. | "The effect is X%, with an interval from … to …." |
| "$R^2$ of 78%: **the model is excellent for predicting**." | $R^2$ is calculated on the data used for fitting; it says nothing about the error made on new days. | "On 2025, which the model has not seen, the average error is 4.4 orders a day." |
| "Every dollar of advertising brings in 0.06 orders." | This is the coefficient of the model with no controls (section 3.1.2), where the season hides inside advertising. | "After controlling for the season, we do not detect an effect of advertising." |
| "All else being equal, a promotion on a Sunday…" | If the combination does not exist in the data (or hardly), the model extrapolates. | Check that comparable days exist before projecting. |

### 3.2.6 Presenting the model to the owner in five lines

Here is what you can write to her, without a single technical term, with the numbers calculated above. Each of the five lines answers a question she is asking herself.

> **Subject: what 3 years of sales say about promotions and advertising.**
> 1. **Promotion**: on comparable days (same day of the week, same month, same trend), a promotion day brings about 19% more orders, that is, 6 a day, with a range of 4 to 7.
> 2. **Revenue**: because of the discounts, the effect on revenue is smaller (+8%), that is, about \$252 per promotion day, and poorly known (between \$23 and \$464); the margin remains to be checked.
> 3. **Advertising**: our data do not let us detect an effect; a deliberate experiment (changing the spend at random over a number of weeks) would be needed to settle the question.
> 4. **Calendar**: the day of the week and the month weigh far more than everything else; a Saturday brings nearly 46% more orders than a Monday.
> 5. **Reliability**: as a forecast, the model is off by 4.4 orders a day on average in 2025, that is, 13%; this is useful for planning, not for steering day by day.

> ✅ **Key takeaways.**
> - A sentence of interpretation contains the **effect**, its **uncertainty**, and its **conditions**.
> - An interval that contains zero says "**we do not know whether there is an effect**", not "zero"; its width says how large the effect could be.
> - Distinguish **relative from absolute**, **points from percent**, **orders from revenue**.
> - Show **effect plots** with their intervals rather than tables.
> - **Importance for the variance** is not a **lever for action**.
> - Avoid "causes", "does not matter", "significant, therefore important": a regression on observational data does not establish causation.

> 📒 **Practice.** Workbook, chapter 3: application 3.6 and exercises 3.11 and 3.12.


## 3.3 ➕ Going further: logistic regression for business outcomes

> 🧭 **Supplementary section.** It deals with the case where you no longer explain a number, but a **yes or no**: is an order line returned? Does a customer buy again? Is an email opened? It is not needed for the rest of the volume.

The owner has another worry: "Returns cost us a lot in shipping and handling. **Which lines come back the most?** Can we see it coming?" The quantity to explain is binary here (returned or not): an ordinary linear regression can predict "probabilities" that are negative or greater than 1. We use **logistic regression** instead.

### 3.3.1 Probabilities, odds, and odds ratios

Let us start with the simplest calculation, a table with two rows and two columns: the lines sold on the **Website** and in the **Shop**, returned or not.

```text
          kept  returned  total return rate
channel                                    
Website  32286      3186  35472        9.0%
Shop     38151      1211  39362        3.1%
```


There are three ways to compare the two channels:

- **Difference in probabilities**: 9.0% against 3.1%, a gap of 5.9 points.
- **Ratio of probabilities** (relative risk): 2.92: a Website line is about 2.9 times as likely to be returned.
- **Odds ratio**: the **odds** of an event with probability $p$ are $p/(1-p)$, the number of "yes" for one "no". Here, 0.0987 returns per line kept for the Website (about 1 to 10) and 0.0317 in the Shop (1 to 32). The odds ratio is 3.11.


Why bother with odds, which are less intuitive than probabilities? Because they have a property that probabilities lack: a probability is confined between 0 and 1, odds run from 0 to infinity, and the **logarithm of the odds** (the *logit*) runs from minus infinity to plus infinity, like any quantity you can model with a straight line. The logistic model is written:

$$\ln\frac{p}{1-p}=\beta_0+\beta_1x_1+\dots+\beta_px_p .$$

Each coefficient is therefore an effect on the **logarithm of the odds**, and $e^{\beta}$ is an **odds ratio**: the factor by which the odds are multiplied when $x$ increases by one unit, the other variables staying fixed. When the event is rare (less than 10%), the odds and the probability are almost equal, and the odds ratio resembles the ratio of probabilities (3.11 against 2.92 here); when the event is frequent, they move apart, and reading an odds ratio as "three times as likely" becomes wrong.

> ⚠️ **Pitfall.** "The odds ratio is 3" does not mean "three times as likely" unless the event is rare. To tell the owner something accurate, prefer the **difference in probabilities** (in points), or give both probabilities.

### 3.3.2 The logistic model

We explain the return of a line with several variables at once: the channel, the product's category, the price (as a logarithm), whether there is a discount, and the quantity. The formula is written as for linear regression, with `logit` in place of `ols`.

```python
fl = "returned ~ C(channel, Treatment('Shop')) + C(category) + np.log(unit_price) + promo + quantity"
mlog = smf.logit(fl, data=lg).fit(disp=0)
ratios = np.exp(pd.concat([mlog.params, mlog.conf_int()], axis=1))
ratios.columns = ["odds ratio", "low", "high"]
print(ratios.drop("Intercept").round(2))
```
<!--output-->
```text
                                          odds ratio   low  high
C(channel, Treatment('Shop'))[T.Social]         2.25  2.04  2.49
C(channel, Treatment('Shop'))[T.Website]        3.11  2.91  3.33
C(category)[T.Cookware]                         1.01  0.90  1.12
C(category)[T.Décor]                            0.99  0.89  1.10
C(category)[T.Garden]                           1.01  0.91  1.13
C(category)[T.Home]                             0.95  0.85  1.06
C(category)[T.Stationery]                       0.89  0.79  1.00
np.log(unit_price)                              1.01  0.96  1.05
promo                                           0.99  0.92  1.07
quantity                                        1.02  0.97  1.08
```


### 3.3.3 Reading odds ratios

Let us read the table, row by row.

- **Website**: odds ratio of 3.11 (95% interval from 2.91 to 3.33). For the same category, price, discount, and quantity, the odds of a return for a Website line are about **3.1 times** those of a Shop line. The interval is far from 1: the effect is clear.
- **Social**: 2.25 (2.04 to 2.49): a clear effect too, weaker than the Website's.
- **Discount**: 0.99 (p-value 0.82); **price**: 1.01 (0.76); **quantity**: 1.02 (0.49). An odds ratio of 1 means "no effect": for these three variables, no effect is detected, and the intervals are narrow.
- **Categories**: all the ratios are close to 1. Only one strays a little: stationery (0.89, p-value of 0.059), close to the usual 5% level. Should we see it as a category that comes back less often? Not without caution: with five comparisons, **a p-value of 6% is expected by chance** about one time in four. The overall test (does the category, **taken as a whole**, improve the model?) gives a p-value of 0.27: nothing suggests it does.

These intervals assume independent lines, whereas several lines may belong to the same order. We checked: standard errors grouped by order are almost identical here (0.035 in both cases for the Website). With your own data, run the same check.

Odds ratios are read on a **logarithmic** scale (3 times more and 3 times less are symmetric), and the following figure shows them with their intervals.

![Odds ratios for the return of a line, with 95% confidence intervals (logarithmic scale). The vertical line at 1 means "no effect".](figures/ch03-odds-ratios.png)


For the owner, an odds ratio is translated into **probabilities**. The **average marginal effects** directly give the average change in the probability when a variable changes: going from the Shop to the Website increases the probability of a return by about 5.9 points on average, all else being equal. To get it, we calculate two probabilities for **each** line, as if it came from the Website and then as if it came from the Shop, and we average the differences. It is also the raw gap (5.9 points), because the other variables play almost no role. And the probabilities predicted by the model are on average 3.1% in the Shop, 6.7% on Social, and 9.0% on the Website.


#### What the built-in truth said

In the data generator, the probability that a line is returned depends **only on the channel**: 9% on the Website, 7% for Social, 3% in the Shop. Neither the price, nor the category, nor the discount, nor the quantity plays any part. The model recovers this: a clear effect of the channel, and no detected effect of the other variables. This is a useful example: a logistic regression that **finds nothing** where there is nothing is a result in its own right, and the false alarm about stationery shows why you should be wary of a single isolated p-value.

> 📒 **Practice.** Workbook, chapter 3: exercise 3.13.

### 3.3.4 Measuring quality: accuracy misleads

A classification model is judged on a simple question: can it **separate** the lines that come back from those that stay? The first reflex, accuracy (the share of right answers), is misleading when the event is rare. Here, 6.0% of the lines are returned: a "model" that always answers "kept" is right 94.0% of the time, without knowing anything.

It is better to look at what happens when you **trigger an action** for the lines whose predicted probability exceeds a threshold. The **confusion matrix** counts the four cases: returns detected (true positives), needless alerts (false positives), returns missed (false negatives), lines rightly ignored (true negatives).

```python
from sklearn.metrics import confusion_matrix, roc_auc_score
threshold = 0.08              # flag the lines whose predicted probability exceeds 8%
tn, fp, fn, tp = confusion_matrix(lg["returned"], (lg["p_hat"] >= threshold).astype(int)).ravel()
print("detected:", tp, "| needless alerts:", fp, "| missed:", fn, "| rightly ignored:", tn)
print("AUC:", round(roc_auc_score(lg["returned"], lg["p_hat"]), 3))
```
<!--output-->
```text
detected: 3186 | needless alerts: 32286 | missed: 1816 | rightly ignored: 46617
AUC: 0.636
```


At the 8% threshold, the model flags 35,472 lines (42% of the total), exactly those of the Website; among them, 3,186 are actually returned (**precision** of 9.0%, to be compared with the base rate of 6.0%), and it misses 1,816 (**recall** of 64%). Accuracy is 59.4%, **worse** than that of the model that does nothing (94.0%), even though the model brings real information. This is the flaw of accuracy for a rare event.

The **AUC** is the standard measure of separation: it is the probability that a returned line drawn at random has a higher predicted probability than a kept line drawn at random; 0.5 means "no information", 1 "perfect separation". Here, 0.636: the model separates a little, **only because it knows the channel**. It cannot sort the lines **within** a given channel, since nothing else sets them apart. An AUC of this order is typical of a model that has only one real signal. (This is measured on the data used for fitting; with the same model fitted on 2023-2024 and judged on 2025, the AUC is 0.62: same message.)

One last check is **calibration**: when the model announces 9%, do we observe 9%?

```text
         lines  predicted (%)  observed (%)
channel                                    
Shop     39362            3.1           3.1
Social    9071            6.7           6.7
Website  35472            9.0           9.0
```

Calibration is excellent, which is to be expected: a logistic model with the channel as a variable reproduces the average rate of each channel. But remember that good calibration **says nothing** about the ability to sort.

### 3.3.5 Choosing a threshold from the costs

Which threshold should you choose? There is **no** universally right threshold: the right one is the one that makes the action you trigger **profitable**. Suppose (assumptions for illustration) that a returned line costs the shop \$18 (two-way shipping, handling, loss on resale), that a check before shipping (inspecting the parcel, a message to the customer) costs \$0.50 per line, and that it prevents the return in 40% of the cases where it would have happened.


Flagging a line with probability $p$ costs \$0.50 and brings in, in expected value, $p\times q\times s$, where $q$ is the success rate and $s$ the cost of a return. With $c$ the cost of the action, it is profitable if $p\,q\,s\ge c$, that is, for a threshold of

$$p^{*}=\frac{c}{q\,s}=\frac{0.50}{0.4\times18}\approx 0.069 .$$

With these assumptions, the threshold is about 6.9%: you should flag the lines whose probability of return exceeds 6.9%. Here this comes down to flagging **the Website lines** (9.0%) but not those of the Shop (3.1%). Social (6.7% on average) is just below the threshold: about 8% of its lines exceed it, only because of the noise in the other variables; so we decide by channel. The following table gives the balance, by channel, over the three years.

```text
         lines  returns  action cost ($)  returns avoided ($)  net gain ($) flagged
channel                                                                            
Shop     39362     1211          19681.0               8719.0      -10962.0      no
Social    9071      605           4536.0               4356.0        -180.0      no
Website  35472     3186          17736.0              22939.0        5203.0     yes
```

The Website yields a positive net gain, Social is borderline, and the Shop would lose money. But the **number** depends entirely on the assumptions: if the action prevents the return in only 25% of cases, the threshold rises to 11.1% and nothing is profitable any more. This reasoning is the real conclusion: the threshold is derived **from a cost calculation**, which you show the owner with its assumptions, not from a "default" value of 0.5.

> ✅ **Key takeaways.**
> - Logistic regression explains a **yes/no**: it models the logarithm of the **odds**; $e^{\beta}$ is an **odds ratio**.
> - An odds ratio of 1 means "no effect"; for a **rare** event, it resembles the relative risk, otherwise **it exaggerates it**.
> - An isolated p-value among several comparisons may be due to chance: look at the **overall test**.
> - **Accuracy misleads** for a rare event; look at the confusion matrix, the AUC, and calibration.
> - The decision **threshold** is derived from a **cost calculation**, with its assumptions in writing.

> 📒 **Practice.** Workbook, chapter 3: application 3.7 and exercise 3.14.


## Chapter 3 summary

You can now:

- **fit a line by least squares** (the slope is the covariance divided by the variance of $x$, $R^2$ the share of variability explained), and **read a results table**: coefficient, standard error, $t$, p-value, confidence interval, adjusted $R^2$;
- **move to several variables** and read a coefficient "all else being equal", knowing that it **changes with the control variables** (advertising goes from +31% to +0.1% once the season is controlled for);
- **handle categories** with dummy variables and a reference, **read percentage effects** ($e^{\beta}-1$) and elasticities, and **test an interaction** rather than assume it;
- **inspect a model**: residuals, robust standard errors (HAC), collinearity (VIF), Cook's distance;
- **tell explaining from predicting**: a model judged on days that were set aside;
- **translate into plain language**: sentences with effect, uncertainty, and conditions; relative and absolute; orders and revenue; effect plots; warnings about relative importance;
- (optionally) **model a yes/no**: odds, odds ratios, marginal effects, confusion matrix, AUC, calibration, and a **threshold** derived from a cost calculation.

The following table sums up **what we measured**, with the built-in truth:

| Question | Result | Built-in truth |
|---|---|---|
| Effect of a promotion day on orders | +19.2% (+13.5; +25.1) | +18% |
| Effect on revenue | +8.3% (+0.7; +16.4) | (20% off on 55% of orders) |
| Effect of \$1,000 of weekly advertising | +0.1% (−5.1; +5.7): not detected | +1.5% |
| Rain | −1.7% | about −1.7% |
| 2025 forecast (average error per day) | 4.4 orders (13%) | naive baseline: 6.7 |
| Odds ratio of a return, Website versus Shop | 3.1 (2.9; 3.3) | ≈ 3.2 (9% against 3%) |
| Other variables (price, category, discount, quantity) | no effect detected | no effect |

The thread running through the chapter fits in one sentence: **a coefficient is not a fact of nature, it is a model's answer to a precise question, with an uncertainty.** The effect of the promotion stands out clearly because it is large and there are many promotion days; that of advertising does not, because it is small and drowned in the season. In both cases, the right conduct is the same: **control for what misleads, show the interval, and say what the data cannot say.**

Regression explains **average** effects over all the days or all the customers. Chapter 4 turns to the **differences between groups** of customers (segmentation) and to their **evolution over time** (cohorts); chapter 5 comes back to time in order to **forecast** with specialized methods.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.7 (the line by hand, reading a table, the promotion and advertising model, diagnostics, forecasting, presenting to the owner, returns) and exercises 3.1 to 3.14.
