# Chapter 3: Regression for Business Questions — exercises and applications

> 🧭 **This workbook chapter** goes with chapter 3 of the book. It contains **seven guided applications** (small studies that you redo on the shop's data) and **fourteen exercises** (from ⭐ to ⭐⭐⭐) with their solutions. The calculations by hand are there to help you understand; the code is there to check and to scale up. Always try **before** reading the solution.

A single cell loads the libraries and the data. All the applications rely on it: if you work in a notebook, run it once.

```python
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
import tools_ch03 as O

# one day per row: spend of the last 7 days in $ thousand (weekly_ads), rain 0/1, month, time t
days = O.load_days()
# one order line per row, with channel, category, and return indicator
lg = O.load_lines()
f = O.FORMULA
print(len(days), "days;", len(lg), "order lines")
```
<!--output-->
```text
1090 days; 83905 order lines
```

```python hide
def NUM(key, value):
    print("NUM", key, value)
```

## Applications

### Application 3.1 — The line by hand, then by machine (sections 3.1.1 and 3.1.2)

**Goal.** Redo the least squares calculation on six days, compare it with `statsmodels`, then read a results table.

**Step 1: six days, direct calculation.** We take the six days from June 2 to June 7, 2025: the day's ad spend and number of orders.

```python
six = days[(days["date"] >= "2025-06-02") & (days["date"] <= "2025-06-07")]
x, y = six["ad_spend"].values, six["order_count"].values.astype(float)
b = ((x - x.mean()) * (y - y.mean())).sum() / ((x - x.mean()) ** 2).sum()
a = y.mean() - b * x.mean()
e = y - (a + b * x)
print("slope:", round(b, 4), "| intercept:", round(a, 2), "| sum of residuals:", round(e.sum(), 6))
print("R2:", round(1 - (e ** 2).sum() / ((y - y.mean()) ** 2).sum(), 3))
```
<!--output-->
```text
slope: 0.1318 | intercept: 21.63 | sum of residuals: 0.0
R2: 0.198
```

**Step 2: the same thing with `statsmodels`.** Check that you get the same slope, intercept, and $R^2$.

```python
m6 = smf.ols("order_count ~ ad_spend", data=six).fit()
print(m6.params.round(4).to_dict(), "| R2 =", round(m6.rsquared, 3))
print("interval of the slope:", m6.conf_int().loc["ad_spend"].round(4).tolist())
```
<!--output-->
```text
{'Intercept': 21.6251, 'ad_spend': 0.1318} | R2 = 0.198
interval of the slope: [-0.2363, 0.4999]
```

**Step 3: on all the days.** Regress the number of orders on the average temperature, and read each column of the table.

```python
mt = smf.ols("order_count ~ avg_temp", data=days).fit()
print(mt.summary2().tables[1].round(3))
print("R2 =", round(mt.rsquared, 3))
```
<!--output-->
```text
            Coef.  Std.Err.       t  P>|t|  [0.025  0.975]
Intercept  38.722     0.838  46.223    0.0  37.078  40.365
avg_temp   -0.415     0.057  -7.328    0.0  -0.526  -0.304
R2 = 0.047
```

**Your turn.** (1) With six days, is the confidence interval of the slope narrow? What do you conclude? (2) The slope of temperature is negative: does heat reduce orders? Which hidden variable (the month) could explain it? (3) Is $R^2$ high? Does a low $R^2$ mean that the coefficient is badly estimated?

### Application 3.2 — Promotion and advertising: from the naive model to the controlled model (section 3.1.3)

**Goal.** Reproduce the "one step at a time" construction, and watch the advertising coefficient collapse once the season is controlled for.

```python
stages = {"A. promo + ads": "np.log(order_count) ~ promo_active + weekly_ads",
          "B. + day of the week": "np.log(order_count) ~ promo_active + weekly_ads + C(weekday)",
          "C. + month": "np.log(order_count) ~ promo_active + weekly_ads + C(weekday) + C(month)",
          "D. full model": f}
rows = []
for name, fm in stages.items():
    m = smf.ols(fm, data=days).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
    ci = m.conf_int().loc["weekly_ads"]
    rows.append((name, O.pct(m.params["promo_active"]), O.pct(m.params["weekly_ads"]), O.pct(ci[0]),
                 O.pct(ci[1])))
print(pd.DataFrame(rows, columns=["model", "promo %", "ads %", "ads low",
                                  "ads high"]).round(1).to_string(index=False))
```
<!--output-->
```text
               model  promo %  ads %  ads low  ads high
      A. promo + ads      2.4   31.4     25.7      37.4
B. + day of the week      2.0   31.5     25.9      37.4
          C. + month     18.8   -0.2     -6.5       6.6
       D. full model     19.2    0.1     -5.1       5.7
```

**Your turn.** (1) At which stage does the effect of advertising disappear? What do advertising and the month have in common? (2) Replace `weekly_ads` with the spend **of the day** (`ad_spend`): does the result change? (3) Add the temperature to the full model: what happens to the rain coefficient, and why is temperature alone a poor substitute for the month as a control?

### Application 3.3 — Dummy variables, logarithms, and interactions (sections 3.1.4 to 3.1.6)

**Goal.** Change the reference category, check that the model does not change, estimate an elasticity, test an interaction.

```python
mod = smf.ols(f, data=days).fit()
f2 = f.replace("C(weekday)", "C(weekday, Treatment(7))")           # Sunday becomes the reference
mod2 = smf.ols(f2, data=days).fit()
print("same predicted values:", np.allclose(mod.fittedvalues, mod2.fittedvalues))
print("Saturday versus Sunday:", f'{O.pct(mod2.params["C(weekday, Treatment(7))[T.6]"]):.1f}%')
```
<!--output-->
```text
same predicted values: True
Saturday versus Sunday: 109.9%
```

```python
from statsmodels.stats.anova import anova_lm
days["weekend"] = days["weekday"].isin([6, 7]).astype(int)
f_int = f + " + promo_active:weekend"                     # the days of the week stay in the model
m_int = smf.ols(f_int, data=days).fit()
print("effect of the promotion on weekdays:", f'{O.pct(m_int.params["promo_active"]):.1f}%')
print("gap for the weekend (interaction coefficient):",
      round(m_int.params["promo_active:weekend"], 3),
      "| p-value:", round(m_int.pvalues["promo_active:weekend"], 3))
```
<!--output-->
```text
effect of the promotion on weekdays: 16.3%
gap for the weekend (interaction coefficient): 0.085 | p-value: 0.012
```

**Your turn.** (1) Why are the predicted values identical despite the change of reference? (2) Is the promotion × weekend interaction significant? The book's overall test (section 3.1.6) gives 0.15, and the data were built **without** any interaction: what do you think of an isolated test, chosen after the fact? (3) Test the interaction promotion × winter months (January and February): what do you notice about the number of days involved?

### Application 3.4 — Diagnostics: residuals, robust errors, collinearity, influential points (section 3.1.7)

**Goal.** Apply the book's four checks to the full model.

```python
from statsmodels.stats.diagnostic import het_breuschpagan
from statsmodels.stats.stattools import durbin_watson
from statsmodels.stats.outliers_influence import variance_inflation_factor as vif
ols = smf.ols(f, data=days).fit()
hac = smf.ols(f, data=days).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
print("Breusch-Pagan p =", round(het_breuschpagan(ols.resid, ols.model.exog)[1], 4),
      "| Durbin-Watson =", round(durbin_watson(ols.resid), 2))
key = ["promo_active", "weekly_ads", "rainy_day", "t"]
print(pd.DataFrame({"classical": ols.bse, "HAC": hac.bse}).loc[key].round(4))
```
<!--output-->
```text
Breusch-Pagan p = 0.0001 | Durbin-Watson = 1.99
              classical     HAC
promo_active     0.0215  0.0248
weekly_ads       0.0234  0.0274
rainy_day        0.0123  0.0112
t                0.0066  0.0061
```

```python
names = ols.model.exog_names
print({n: round(float(vif(ols.model.exog, names.index(n))), 1) for n in key})
cook = ols.get_influence().cooks_distance[0]
print(days.assign(cook=cook).nlargest(5, "cook")[["date", "order_count", "promo_active",
                                                  "cook"]].round(3).to_string(index=False))
```
<!--output-->
```text
{'promo_active': 1.9, 'weekly_ads': 8.7, 'rainy_day': 1.0, 't': 1.1}
      date  order_count  promo_active  cook
2024-01-01           14             0 0.034
2024-01-02           15             0 0.015
2025-02-09            9             0 0.012
2024-01-07           10             0 0.010
2024-04-10           16             0 0.009
```

**Your turn.** (1) Are the robust standard errors larger or smaller than the classical ones? Do the coefficients change? (2) Which variable has the highest VIF, and why? (3) Remove the five most influential days and refit: does the conclusion about the promotion change?

### Application 3.5 — Explain or predict: 2025 set aside (section 3.1.8)

**Goal.** Judge a forecast on days the model has not seen, and compare it with baselines.

```python
train, test = days[days["year"] <= 2024], days[days["year"] == 2025]
m_train = smf.ols(f, data=train).fit()
predicted = np.exp(m_train.predict(test))
mae = (test["order_count"] - predicted).abs().mean()
mape = ((test["order_count"] - predicted).abs() / test["order_count"]).mean() * 100
print("full model: MAE =", round(mae, 2), f"| MAPE = {mape:.1f}%",
      "| R2 on the fitting data =", round(m_train.rsquared, 3))
```
<!--output-->
```text
full model: MAE = 4.44 | MAPE = 12.9% | R2 on the fitting data = 0.757
```

```python
ref = days.set_index("date")["order_count"].shift(364).reindex(test["date"]).values   # same weekday
mae_ref = np.nanmean(np.abs(test["order_count"].values - ref))
print("same day 364 days before: MAE =", round(mae_ref, 2))
for name, fm in {"without the months": f.replace(" + C(month)", ""),
                 "without the day of the week": f.replace(" + C(weekday)", "")}.items():
    m = smf.ols(fm, data=train).fit()
    print(f"{name}: MAE =", round((test["order_count"] - np.exp(m.predict(test))).abs().mean(), 2))
```
<!--output-->
```text
same day 364 days before: MAE = 6.66
without the months: MAE = 6.24
without the day of the week: MAE = 7.35
```

**Your turn.** (1) Which variable costs the forecast the most when it is removed? (2) Does the model do better than the baseline "same day, one year earlier"? (3) Estimate the error on promotion days only: is the model better or worse there?

### Application 3.6 — Presenting to the owner (sections 3.2.1 to 3.2.6)

**Goal.** Automatically produce accurate sentences of interpretation, with effect, uncertainty, and conditions.

```python
mod = smf.ols(f, data=days).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
ci = mod.conf_int()

def sentence(name, label, unit):
    e, lo, hi = (O.pct(v) for v in (mod.params[name], ci.loc[name, 0], ci.loc[name, 1]))
    if lo < 0 < hi:
        return f"{label}: no effect detected ({e:+.1f}%, interval from {lo:+.1f}% to {hi:+.1f}%)."
    return f"{label}: {e:+.1f}% orders {unit}, interval from {lo:+.1f}% to {hi:+.1f}%."

print(sentence("promo_active", "Promotion day", "relative to a comparable day without a promotion"))
print(sentence("weekly_ads", "$1,000 more in weekly advertising", "all else being equal"))
print(sentence("rainy_day", "Rainy day", "all else being equal"))
```
<!--output-->
```text
Promotion day: +19.2% orders relative to a comparable day without a promotion, interval from +13.5% to +25.1%.
$1,000 more in weekly advertising: no effect detected (+0.1%, interval from -5.1% to +5.7%).
Rainy day: no effect detected (-1.7%, interval from -3.8% to +0.5%).
```

**Your turn.** (1) Add the sentence for Saturday versus Monday. (2) Convert the effect of the promotion into orders per day for an average promotion day (see the book, 3.2.1). (3) Write the five lines for the owner.

### Application 3.7 — Returns: logistic regression and threshold (section 3.3)

**Goal.** Estimate odds ratios, judge the model, and choose a threshold with a cost calculation.

```python
fl = "returned ~ C(channel, Treatment('Shop')) + C(category) + np.log(unit_price) + promo + quantity"
mlog = smf.logit(fl, data=lg).fit(disp=0)
ratios = np.exp(pd.concat([mlog.params, mlog.conf_int()], axis=1))
ratios.columns = ["odds ratio", "low", "high"]
print(ratios.drop("Intercept").round(2).head(6))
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
```

```python
from sklearn.metrics import roc_auc_score
lg["p"] = mlog.predict(lg)
print("AUC:", round(roc_auc_score(lg["returned"], lg["p"]), 3),
      f"| return rate: {lg['returned'].mean():.1%}")
return_cost, action_cost, success = 18.0, 0.5, 0.4
b = lg.groupby("channel").agg(lines=("returned", "size"), returns=("returned", "sum"))
b["net gain ($)"] = (b["returns"] * success * return_cost - b["lines"] * action_cost).round(0)
print(b)
```
<!--output-->
```text
AUC: 0.636 | return rate: 6.0%
         lines  returns  net gain ($)
channel                              
Shop     39362     1211      -10962.0
Social    9071      605        -180.0
Website  35472     3186        5203.0
```

**Your turn.** (1) What is the profitable probability threshold? Which channels exceed it? (2) If the action prevents the return in only 25% of cases, what becomes of the decision? (3) Add the month of the order to the model (the date is in `orders.csv`, to be joined on `order_id`): does the season play a role in returns?

## Exercises

### Exercise 3.1 ⭐ — A slope by hand (section 3.1.1)

Four days: ad spend $x$ (in hundreds of dollars) 1, 2, 3, 4 and orders $y$: 20, 26, 29, 37. Calculate the slope and the intercept of the least squares line, then the prediction for a spend of 5.

### Exercise 3.2 ⭐ — An $R^2$ by hand (section 3.1.1)

With the data of exercise 3.1, calculate the residuals, their sum, and the sum of their squares, then $R^2$. What does this value mean?

### Exercise 3.3 ⭐⭐ — Reading a results table (section 3.1.2)

A table gives, for the slope of the day's advertising: coefficient 0.061, standard error 0.003. (1) Calculate $t$ and an approximate 95% confidence interval. (2) A colleague says "the p-value is zero, so advertising is very effective". What do you answer?

### Exercise 3.4 ⭐ — All else being equal (section 3.1.3)

A regression model on daily orders gives: promotion $+0.175$ (in logarithm), Saturday $+0.375$ relative to Monday. A promotion day falls on a Saturday. What does the model predict for that day relative to a Monday without a promotion, in percent?

### Exercise 3.5 ⭐⭐ — From the value of the coefficient to the percentage effect (section 3.1.5)

(1) Convert the following logarithm coefficients to percentages: $0.05$, $0.175$, $-0.017$, $0.754$. (2) From what size does the approximation "the coefficient is the percentage" become misleading? (3) What elasticity is needed for a 10% rise in ad spend to raise orders by 1%?

### Exercise 3.6 ⭐⭐ — Dummy variables (section 3.1.4)

We regress the number of orders per customer on the acquisition channel (Shop, Website, Social), with the Shop as the reference. (1) How many dummy variables are created? (2) What is the Website coefficient if the means of the three groups are 4.0, 5.5, and 3.5 (in the order Shop, Website, Social)? (3) What do the coefficients become if the Website is the reference?

### Exercise 3.7 ⭐⭐ — Collinearity by hand (section 3.1.7)

Two explanatory variables have a correlation of 0.9. With only these two variables, the VIF of each is $1/(1-r^2)$. (1) Calculate it. (2) By how much is the standard error of a coefficient multiplied compared with the independent case? (3) Advertising has a VIF of 8.7 in the book's model: what does that mean?

### Exercise 3.8 ⭐⭐ — Detecting a flaw (section 3.1.7)

For a series of 8 consecutive residuals $+2, +1, +2, -1, -2, -1, +1, +2$, calculate the Durbin-Watson statistic $\sum_{t\ge2}(e_t-e_{t-1})^2/\sum e_t^2$. What does it indicate? And what would a result close to 2 indicate?

### Exercise 3.9 ⭐⭐ — Measuring a forecast (section 3.1.8)

Four days: observed orders 30, 40, 50, 60; predicted 33, 36, 55, 57. Calculate the mean absolute error and the mean relative error (MAPE). Does a model that always predicts 45 do better?

### Exercise 3.10 ⭐⭐⭐ — An experiment to settle the advertising question (section 3.1.9)

The confidence interval of the advertising effect runs from −5% to +6% per thousand dollars. We want to tell an effect of +1.5% from zero. (1) If you could assign the weekly spend **at random** between two levels, how many weeks would it take, assuming that the standard deviation of the logarithm of weekly orders is 0.06 once the season is taken into account? (2) Why does a randomized experiment solve the problem of the season?

### Exercise 3.11 ⭐ — Rewriting sentences (section 3.2.5)

Correct: (a) "Rain does not matter, its coefficient is −1.7%". (b) "Every dollar of advertising brings in 0.06 orders". (c) "p < 0.05, so the promotion is very important".

### Exercise 3.12 ⭐⭐ — Relative or absolute (section 3.2.2)

The promotion increases orders by 19% and revenue by 8%. (1) For a day with 20 orders without a promotion, how many more orders is that? And for a day with 50? (2) How can the effect on revenue be smaller than the effect on orders? (3) Which metric should be added to answer "does it pay off?"

### Exercise 3.13 ⭐ — An odds ratio by hand (section 3.3.1)

Out of 1,000 Website lines, 90 are returned; out of 1,000 Shop lines, 30. Calculate the two probabilities, the two odds, the odds ratio, and the ratio of probabilities.

### Exercise 3.14 ⭐⭐ — A threshold from the costs (section 3.3.5)

A return costs \$25; a check costs \$1 per line and prevents the return in 50% of cases. (1) What is the profitable probability threshold? (2) A line has a 6% probability of being returned: should it be checked? (3) What does the threshold become if the check costs \$2?

## Solutions

### Solution 3.1

$\bar x=2.5$, $\bar y=28$; $S_{xy}=(-1.5)(-8)+(-0.5)(-2)+(0.5)(1)+(1.5)(9)=12+1+0.5+13.5=27$; $S_{xx}=2.25+0.25+0.25+2.25=5$. Slope $b=27/5=5.4$ orders per hundred dollars; intercept $a=28-5.4\times2.5=14.5$. Prediction for $x=5$: $14.5+5.4\times5=41.5$ orders.

```python hide
x_ = np.array([1, 2, 3, 4.]); y_ = np.array([20, 26, 29, 37.])
b_ = ((x_ - x_.mean()) * (y_ - y_.mean())).sum() / ((x_ - x_.mean()) ** 2).sum(); a_ = y_.mean() - b_ * x_.mean()
assert abs(b_ - 5.4) < 1e-9 and abs(a_ - 14.5) < 1e-9 and abs(a_ + 5 * b_ - 41.5) < 1e-9
e_ = y_ - (a_ + b_ * x_); r2_ = 1 - (e_ ** 2).sum() / ((y_ - y_.mean()) ** 2).sum()
assert abs(e_.sum()) < 1e-9 and abs((e_ ** 2).sum() - 4.2) < 1e-9 and abs(r2_ - (1 - 4.2 / 150)) < 1e-9
```

### Solution 3.2

Predicted values: 19.9; 25.3; 30.7; 36.1. Residuals: 0.1; 0.7; −1.7; 0.9 (they sum to zero). Sum of squares: $0.01+0.49+2.89+0.81=4.2$. Total variability: $\sum(y-\bar y)^2=(-8)^2+(-2)^2+1^2+9^2=150$, so $R^2=1-4.2/150=0.972$. The line explains 97% of the variability of these four days (a very high $R^2$ on four points does not prove much).

### Solution 3.3

(1) $t=0.061/0.003\approx20.3$; approximate interval $0.061\pm1.96\times0.003$, that is, from 0.055 to 0.067. (2) A p-value of zero only says that the slope **can be told apart from zero** in this model; it says neither that the effect is large (0.061 orders per dollar) nor that it is **causal**: without controlling for the season, advertising captures the effect of the busy months (book, 3.1.3).

### Solution 3.4

In a model on the logarithm, effects **multiply**: $e^{0.175+0.375}=e^{0.55}\approx1.73$, that is, about **+73%** relative to a Monday without a promotion. Careful: adding the percentages ($+19.1\%+45.5\%=64.6\%$) is wrong, because $1.191\times1.455\approx1.733$.

```python hide
assert abs(np.exp(0.55) - 1.7333) < 1e-3 and abs(np.exp(0.175) * np.exp(0.375) - np.exp(0.55)) < 1e-12
```

### Solution 3.5

(1) $e^{0.05}-1=5.1\%$; $e^{0.175}-1=19.1\%$; $e^{-0.017}-1=-1.7\%$; $e^{0.754}-1=112.5\%$. (2) For a coefficient below 0.05 in absolute value, the approximation is good (a gap of less than 0.2 points); beyond 0.2, it clearly understates increases (0.754 gives 75% instead of 112%) and overstates decreases ($-0.366$ gives $-37\%$ instead of $-31\%$). (3) An elasticity of 0.1: $10\%\times0.1=1\%$ (an approximation valid for small changes).

```python hide
assert [round((np.exp(b) - 1) * 100, 1) for b in (0.05, 0.175, -0.017, 0.754)] == [5.1, 19.1, -1.7, 112.5]
```

### Solution 3.6

(1) **Two** dummy variables (Website and Social); the Shop is the reference. (2) Website coefficient: $5.5-4.0=+1.5$ orders on average; Social: $3.5-4.0=-0.5$. (3) With the Website as the reference: Shop $4.0-5.5=-1.5$ and Social $3.5-5.5=-2.0$; the model (the predicted means) is unchanged.

### Solution 3.7

(1) $\text{VIF}=1/(1-0.81)=1/0.19\approx5.26$. (2) The standard error is multiplied by $\sqrt{\text{VIF}}\approx2.3$. (3) A VIF of 8.7 multiplies the standard error by $\sqrt{8.7}\approx2.9$: the advertising coefficient is nearly **three times more uncertain** than it would be if advertising did not depend on the month; this is one of the reasons why its interval is so wide.

### Solution 3.8

Successive differences: $-1, +1, -3, -1, +1, +2, +1$; squares: $1+1+9+1+1+4+1=18$. Sum of squared residuals: $4+1+4+1+4+1+1+4=20$. $DW=18/20=0.9$. A value clearly **below 2** indicates **positive autocorrelation** (one day's residuals resemble those of the day before): the classical standard errors are too small, hence the robust errors. A result close to 2 indicates the absence of autocorrelation.

```python hide
r_ = np.array([2, 1, 2, -1, -2, -1, 1, 2.]); assert abs((np.diff(r_) ** 2).sum() / (r_ ** 2).sum() - 0.9) < 1e-12
```

### Solution 3.9

Absolute errors: $3, 4, 5, 3$; MAE $=15/4=3.75$. Relative errors: $3/30=0.10$; $4/40=0.10$; $5/50=0.10$; $3/60=0.05$; MAPE $=8.75\%$. The "always 45" model has absolute errors $15, 5, 5, 15$: MAE $=10$: much worse.

```python hide
o_ = np.array([30, 40, 50, 60.]); p_ = np.array([33, 36, 55, 57.])
assert abs(np.abs(o_ - p_).mean() - 3.75) < 1e-12 and abs((np.abs(o_ - p_) / o_).mean() - 0.0875) < 1e-12 and np.abs(o_ - 45).mean() == 10
```

### Solution 3.10

(1) We compare two levels of spend that differ by \$1,000 a week, with $n$ weeks per level; the standard error of the difference between mean logarithms is $0.06\sqrt{2/n}$; we want the effect of 0.015 (about 1.5% in logarithm) to be 2.8 standard errors away (80% power at the 5% level): $0.015\ge2.8\times0.06\sqrt{2/n}$, that is, $n\ge2\times(2.8\times0.06/0.015)^2\approx2\times125.4=250.9$, so **251 weeks per group**. This is unrealistic: it would take nearly **ten years**; you increase the power by experimenting by **geographic area** or **by day** rather than by week (provided that the effect of an ad does not spill over into the following days), or by aiming for a larger effect. (2) Random assignment makes the spend **independent** of the season (on average, each level falls in December as often as in January): the comparison no longer needs to "control for" the season in order to be right. We still keep the calendar in the analysis, for precision: without it, the standard deviation would be much larger than 0.06, and even more weeks would be needed.

```python hide
n_ = 2 * (2.8 * 0.06 / 0.015) ** 2; assert abs(n_ - 250.88) < 0.01 and int(np.ceil(n_)) == 251
```

### Solution 3.11

(a) "No net effect of rain detected (−1.7%, interval from −3.8% to +0.5%); if there is one, it is small." (b) "Without controlling for the season, advertising seemed to bring in 0.06 orders per dollar; after controlling for it, no effect is detected." (c) "On comparable days, promotion days have about 19% more orders (interval from 13.5% to 25.1%); the p-value only says that such a gap would be very unlikely if the effect were zero."

### Solution 3.12

(1) For 20 orders without a promotion: $0.19\times20=3.8$ more orders; for 50: $9.5$. The **absolute** effect depends on the base. (2) On promotion days, about 55% of the orders get a 20% discount: on average, an order yields less, so revenue increases less than the number of orders ($1.19\times(1-r)\approx1.08$ with an average discount $r$ of about 9%; in the data it is 11%, consistent given the uncertainty of the +8%). (3) The **margin** (revenue before tax minus the cost of the products): see chapter 9.

```python hide
assert abs(0.19 * 20 - 3.8) < 1e-12 and abs(0.19 * 50 - 9.5) < 1e-12 and abs(1 - 1.08 / 1.19 - 0.0924) < 1e-3
```

### Solution 3.13

Probabilities: Website $90/1{,}000=9\%$, Shop $3\%$. Odds: Website $90/910\approx0.0989$, Shop $30/970\approx0.0309$. Odds ratio: $0.0989/0.0309\approx3.20$. Ratio of probabilities: $9/3=3.0$. The odds ratio is a little higher than the relative risk, because the event is not infinitely rare.

```python hide
assert abs((90 / 910) / (30 / 970) - 3.198) < 1e-3
```

### Solution 3.14

(1) $p^{*}=c/(q\,s)=1/(0.5\times25)=0.08$, that is, 8%. (2) A line at 6% is **below the threshold**: the check would cost \$1 for an expected gain of $0.06\times0.5\times25=0.75$ dollars: not profitable. (3) With a cost of \$2: $p^{*}=2/12.5=0.16$, that is, 16%: none of the shop's lines exceeds this threshold (the highest predicted probability is about 10%).

```python hide
assert abs(1 / (0.5 * 25) - 0.08) < 1e-12 and abs(0.06 * 0.5 * 25 - 0.75) < 1e-12 and abs(2 / 12.5 - 0.16) < 1e-12
```
