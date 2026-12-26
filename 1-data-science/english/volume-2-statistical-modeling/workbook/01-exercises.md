# Chapter 1: Linear Regression — exercises and applications

> 🧭 This workbook chapter goes with chapter 1 of the book. The **applications** go through, step by step and with the code, the studies that the book summarizes; the **exercises** (⭐ direct application, ⭐⭐ reasoning, ⭐⭐⭐ synthesis) have solutions at the end of the chapter. The data (`data/customers.csv`, `data/satisfaction_survey.csv`, `data/monthly_sales.csv`, `data/ch01-pickup-points.csv`) are simulated with fixed seeds. Prerequisite: chapter 1 of the book. Run the code blocks in order: they share the same variables.

## Setup

The whole chapter starts from the same table: the 1,740 customers who placed at least one order, with the log of their average order value, and the three models of the book: `m1` (age), `m2` (age and channel) and `m3` (with the interaction).

```python
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats

customers = pd.read_csv("data/customers.csv")
df = customers[customers["orders_per_year"] > 0].copy()       # the active customers
df["channel"] = pd.Categorical(df["acquisition_channel"], categories=["Shop", "Website", "Social"])
df["a"] = df["age"] - 36                                       # age centered on 36
df["log_order"] = np.log(df["average_order"])

m1 = smf.ols("log_order ~ a", data=df).fit()
m2 = smf.ols("log_order ~ a + C(channel)", data=df).fit()
m3 = smf.ols("log_order ~ a * C(channel)", data=df).fit()
print(len(df), "active customers")
```
<!--output-->
```text
1740 active customers
```

```python hide
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, AQUA, VIOLET, INK, MUTED, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#0b0b0b", "#898781", "#e34948"
STYLE = {"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e1e0d9",
         "grid.linewidth": 0.6, "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb",
         "savefig.facecolor": "#fcfcfb", "font.size": 10, "axes.edgecolor": "#c3c2b7"}
plt.rcParams.update(STYLE)
```

> 💡 **Figures.** The code that draws the figures is in the source files of the repository (blocks marked `hide` in `workbook/01-exercises.md` and `sections/01-*.md`): it runs every time the book is checked, but it is not printed here, to keep only the essentials.

## Applications

### Application 1.1 — Finding least squares again by gradient descent (section 1.1.3)

**Goal.** Check that the line through the four orders (1, 22), (2, 41), (3, 66), (4, 79) can also be obtained by *descending* the function $S(\boldsymbol\beta)=\|\mathbf y-\mathbf X\boldsymbol\beta\|^2$ step by step, as in volume I (section 1.3.3). The gradient is $-2\mathbf X^\top(\mathbf y-\mathbf X\boldsymbol\beta)$; we average it over $n$ to keep a reasonable step size.

**Step 1: the exact solution.** It is the one of section 1.1.1 of the book: $(3,\ 19.6)$.

```python
x = np.array([1, 2, 3, 4]); y = np.array([22, 41, 66, 79])
X = np.column_stack([np.ones(4), x])
print("normal equations:", np.linalg.solve(X.T @ X, X.T @ y))
```
<!--output-->
```text
normal equations: [ 3.  19.6]
```

**Step 2: the descent, with $x$ centered.** Centering $x$ (subtracting its mean) makes the two directions of $\mathbf X^\top\mathbf X$ orthogonal and speeds up convergence; we then recover the original intercept by subtracting $\hat\beta_1\bar x$.

```python
xc = x - x.mean()                                  # centered x: -1.5, -0.5, 0.5, 1.5
Xc = np.column_stack([np.ones(4), xc])
b = np.zeros(2)
step = 0.1                                         # learning rate
for it in range(200):
    gradient = -2 / len(y) * Xc.T @ (y - Xc @ b)   # gradient of the mean of the squares
    b = b - step * gradient
print("gradient descent (centered x):", b.round(4))
print("exact solution               :", np.linalg.solve(Xc.T @ Xc, Xc.T @ y).round(4))
print("back to the original scale   : intercept =", round(b[0] - b[1] * x.mean(), 3), "| slope =", round(b[1], 3))
```
<!--output-->
```text
gradient descent (centered x): [52.  19.6]
exact solution               : [52.  19.6]
back to the original scale   : intercept = 3.0 | slope = 19.6
```

**Going further.** Replace `step = 0.1` with 0.3, then 0.5, then remove the centering: what happens, and why? (Hint: the eigenvalues of $\mathbf X^\top\mathbf X/n$ set the largest step size that guarantees convergence.)

### Application 1.2 — Order value by age and channel, step by step (sections 1.1.7 to 1.1.9)

**Goal.** Redo the study of section 1.1.7: describe the order value, fit `m1`, `m2` and `m3`, read the coefficients (including as percentages), recover "all else being equal" with the Frisch-Waugh-Lovell theorem, and predict an average order value in dollars.

**Step 1: look at the order value.** A variable made of amounts is almost always skewed; the log makes it symmetric.

```python
print("customers with no order:", int((customers["orders_per_year"] == 0).sum()), "out of", len(customers))
print("skewness of the order value:", round(df["average_order"].skew(), 2), "| of its log:", round(df["log_order"].skew(), 2))
```
<!--output-->
```text
customers with no order: 260 out of 2000
skewness of the order value: 1.44 | of its log: 0.11
```

**Step 2: two models.** Read the formula: `log_order ~ a + C(channel)` means "log order value explained by centered age and by channel (a categorical variable)". `statsmodels` builds the intercept and the dummies.

```python
print(m1.summary().tables[1])
print(m2.summary().tables[1])
print("R²:", round(m1.rsquared, 4), "->", round(m2.rsquared, 4), "| adjusted R² of m2:", round(m2.rsquared_adj, 4))
print(m2.model.exog[:6].astype(int), m2.model.exog_names)       # the first six rows of the matrix X
```
<!--output-->
```text
==============================================================================
                 coef    std err          t      P>|t|      [0.025      0.975]
------------------------------------------------------------------------------
Intercept      4.0331      0.009    426.820      0.000       4.015       4.052
a              0.0090      0.001     10.050      0.000       0.007       0.011
==============================================================================
=========================================================================================
                            coef    std err          t      P>|t|      [0.025      0.975]
-----------------------------------------------------------------------------------------
Intercept                 4.2206      0.017    241.369      0.000       4.186       4.255
C(channel)[T.Website]    -0.1571      0.023     -6.807      0.000      -0.202      -0.112
C(channel)[T.Social]     -0.3368      0.022    -14.977      0.000      -0.381      -0.293
a                         0.0092      0.001     10.862      0.000       0.008       0.011
=========================================================================================
R²: 0.0549 -> 0.1657 | adjusted R² of m2: 0.1643
[[  1   0   1 -17]
 [  1   1   0   7]
 [  1   0   0  -1]
 [  1   0   1 -15]
 [  1   1   0  -6]
 [  1   0   1 -10]] ['Intercept', 'C(channel)[T.Website]', 'C(channel)[T.Social]', 'a']
```

*Questions.* What does the intercept of `m2` represent? What is the **median** order value of a 36-year-old customer acquired in the shop?

**Step 3: read a coefficient as a percentage.** The approximation "$100\beta$%" is only correct for small coefficients; the exact change is $100(e^\beta-1)$%.

```python
for name, coef in m2.params.items():
    if name == "Intercept":
        continue
    print(f"{name:22s} coefficient = {coef:+.3f} | approximation 100*beta = {100*coef:+.1f}% | exact 100*(exp(beta)-1) = {100*(np.exp(coef)-1):+.1f}%")
```
<!--output-->
```text
C(channel)[T.Website]  coefficient = -0.157 | approximation 100*beta = -15.7% | exact 100*(exp(beta)-1) = -14.5%
C(channel)[T.Social]   coefficient = -0.337 | approximation 100*beta = -33.7% | exact 100*(exp(beta)-1) = -28.6%
a                      coefficient = +0.009 | approximation 100*beta = +0.9% | exact 100*(exp(beta)-1) = +0.9%
```

**Step 4: Frisch-Waugh-Lovell.** The coefficient of age in `m2` is the slope between two residuals: that of the log order value and that of age, once the channel has been "removed" from both.

```python
res_y = smf.ols("log_order ~ C(channel)", data=df).fit().resid       # log order value, once the channel is "removed"
res_a = smf.ols("a ~ C(channel)", data=df).fit().resid                # age, once the channel is "removed"
slope_fwl = (res_a @ res_y) / (res_a @ res_a)
print("age coefficient in the full model     :", round(m2.params["a"], 6))
print("slope obtained by Frisch-Waugh-Lovell :", round(slope_fwl, 6))
```
<!--output-->
```text
age coefficient in the full model     : 0.00917
slope obtained by Frisch-Waugh-Lovell : 0.00917
```

**Step 5: compute by hand what `statsmodels` does.** The coefficients are the solution of the normal equations on the matrix $\mathbf X$ that the software built; the condition number is large only because centered age and the dummies have very different scales.

```python
Xd = m2.model.exog                      # the design matrix (n x p)
yd = m2.model.endog
beta_hand = np.linalg.solve(Xd.T @ Xd, Xd.T @ yd)
print(pd.DataFrame({"by hand": beta_hand, "statsmodels": m2.params.to_numpy()}, index=m2.params.index).round(6))
print("n =", Xd.shape[0], "| p =", Xd.shape[1])
print("condition number of X'X:", round(np.linalg.cond(Xd.T @ Xd), 1))
```
<!--output-->
```text
                        by hand  statsmodels
Intercept              4.220621     4.220621
C(channel)[T.Website] -0.157139    -0.157139
C(channel)[T.Social]  -0.336759    -0.336759
a                      0.009170     0.009170
n = 1740 | p = 4
condition number of X'X: 1501.8
```

**Step 6: predict a mean in dollars.** The model predicts a log order value; $e^{\hat\mu}$ is the prediction of the **median**. For the **mean**, we need the factor $e^{s^2/2}$ (normal distribution) or Duan's factor $\frac1n\sum e^{\hat\varepsilon_i}$.

```python
target = df[(df["channel"] == "Shop") & (df["age"].between(33, 39))]            # shop customers, aged 33 to 39
mu_hat = m2.predict(pd.DataFrame({"a": [0], "channel": pd.Categorical(["Shop"], categories=["Shop", "Website", "Social"])})).iloc[0]
s2 = m2.scale
duan = np.exp(m2.resid).mean()
print(f"observed mean order value (shop customers, 33-39): ${target['average_order'].mean():.2f}   (n = {len(target)})")
print(f"exp(mu hat)                  [predicted median] : ${np.exp(mu_hat):.2f}")
print(f"exp(mu hat + s²/2)           [mean, normal]     : ${np.exp(mu_hat + s2 / 2):.2f}")
print(f"exp(mu hat) x Duan's factor  [mean, any shape]  : ${np.exp(mu_hat) * duan:.2f}")
```
<!--output-->
```text
observed mean order value (shop customers, 33-39): $74.33   (n = 110)
exp(mu hat)                  [predicted median] : $68.08
exp(mu hat + s²/2)           [mean, normal]     : $72.91
exp(mu hat) x Duan's factor  [mean, any shape]  : $72.96
```

**Step 7: the age × channel interaction.** The two rows `a:C(channel)[…]` measure the difference in the slope of age compared with the shop; they cannot be distinguished from zero.

```python
print(m3.summary().tables[1])
```
<!--output-->
```text
===========================================================================================
                              coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------
Intercept                   4.2205      0.017    241.183      0.000       4.186       4.255
C(channel)[T.Website]      -0.1568      0.023     -6.788      0.000      -0.202      -0.112
C(channel)[T.Social]       -0.3366      0.022    -14.961      0.000      -0.381      -0.292
a                           0.0086      0.002      5.115      0.000       0.005       0.012
a:C(channel)[T.Website]     0.0010      0.002      0.463      0.643      -0.003       0.005
a:C(channel)[T.Social]      0.0005      0.002      0.235      0.814      -0.004       0.005
===========================================================================================
```

### Application 1.3 — Rebuilding the tables of `statsmodels` (sections 1.2.1 to 1.2.4)

**Goal.** Recover by hand the table of `m2` (standard errors, $t$, p-values, intervals), test a combination of coefficients, compare two models with an $F$ test and build a prediction interval.

**Step 1: the full table.** We compute $s^2=\text{RSS}/(n-p)$, the standard error $s\sqrt{c_{jj}}$, $t=\hat\beta_j/\text{se}$, the p-value and the interval $\hat\beta_j\pm t_{n-p,\,0.975}\,\text{se}$.

```python
X = m2.model.exog
y = m2.model.endog
n, p = X.shape
XtX_inv = np.linalg.inv(X.T @ X)
beta = XtX_inv @ X.T @ y
residuals = y - X @ beta
s2 = residuals @ residuals / (n - p)                   # estimate of sigma²
se = np.sqrt(s2 * np.diag(XtX_inv))                     # standard errors
t = beta / se                                           # t statistics for H0: beta_j = 0
pval = 2 * stats.t.sf(np.abs(t), df=n - p)              # two-sided p-value
crit = stats.t.ppf(0.975, df=n - p)                     # 97.5% Student quantile
table = pd.DataFrame({"coef": beta, "std err": se, "t": t, "P>|t|": pval,
                      "CI low": beta - crit * se, "CI high": beta + crit * se}, index=m2.params.index)
```
```python
print(table.round(4))
print()
print("identical to statsmodels:", np.allclose(table["std err"], m2.bse), np.allclose(table["t"], m2.tvalues),
      np.allclose(table[["CI low", "CI high"]].to_numpy(), m2.conf_int().to_numpy()))
print(f"s = {np.sqrt(s2):.4f} | quantile t(n-p, 97.5%) = {crit:.4f}  (almost 1.96: n - p = {n - p} is large)")
```
<!--output-->
```text
                         coef  std err         t  P>|t|  CI low  CI high
Intercept              4.2206   0.0175  241.3693    0.0  4.1863   4.2549
C(channel)[T.Website] -0.1571   0.0231   -6.8065    0.0 -0.2024  -0.1119
C(channel)[T.Social]  -0.3368   0.0225  -14.9770    0.0 -0.3809  -0.2927
a                      0.0092   0.0008   10.8618    0.0  0.0075   0.0108

identical to statsmodels: True True True
s = 0.3705 | quantile t(n-p, 97.5%) = 1.9613  (almost 1.96: n - p = 1736 is large)
```

**Step 2: a test on a combination.** "Do Website and Social have the same order value, at equal age?": $H_0:\beta_{\text{Website}}-\beta_{\text{Social}}=0$; the variance of $\mathbf c^\top\hat{\boldsymbol\beta}$ is $\sigma^2\mathbf c^\top(\mathbf X^\top\mathbf X)^{-1}\mathbf c$.

```python
c = np.array([0, 1, -1, 0])
diff = c @ beta
se_diff = np.sqrt(s2 * c @ XtX_inv @ c)
print(f"beta_Website - beta_Social = {diff:.4f} | standard error = {se_diff:.4f} | t = {diff/se_diff:.2f} | p = {2*stats.t.sf(abs(diff/se_diff), n-p):.2e}")
print(m2.t_test("C(channel)[T.Website] - C(channel)[T.Social] = 0"))
```
<!--output-->
```text
beta_Website - beta_Social = 0.1796 | standard error = 0.0207 | t = 8.69 | p = 8.16e-18
                             Test for Constraints                             
==============================================================================
                 coef    std err          t      P>|t|      [0.025      0.975]
------------------------------------------------------------------------------
c0             0.1796      0.021      8.691      0.000       0.139       0.220
==============================================================================
```

**Step 3: the $F$ test.** Does the channel matter (two coefficients at once)? Then the other uses of the $F$ test: interaction, case $q=1$, overall test.

```python
# Does the channel matter?  M0: log_order ~ a   (m1)    against   M1: log_order ~ a + channel   (m2)
rss0, rss1 = m1.ssr, m2.ssr
q = int(m2.df_model - m1.df_model)
F = ((rss0 - rss1) / q) / (rss1 / m2.df_resid)
pF = stats.f.sf(F, q, m2.df_resid)
print(f"RSS0 = {rss0:.2f} | RSS1 = {rss1:.2f} | q = {q} | F = {F:.2f} | p = {pF:.2e}")
print()
print(sm.stats.anova_lm(m1, m2).round(4))
```
<!--output-->
```text
RSS0 = 269.94 | RSS1 = 238.30 | q = 2 | F = 115.26 | p = 9.98e-48

   df_resid       ssr  df_diff  ss_diff       F  Pr(>F)
0    1738.0  269.9406      0.0      NaN     NaN     NaN
1    1736.0  238.2975      2.0  31.6431  115.26     0.0
```
```python
print("Age x channel interaction (m2 against m3):")
print(sm.stats.anova_lm(m2, m3).round(4))
print()
a_t = m2.tvalues["a"]
print("case q = 1: t² for age =", round(a_t**2, 3), "| F for removing age =", round(sm.stats.anova_lm(smf.ols("log_order ~ C(channel)", df).fit(), m2).loc[1, "F"], 3))
print()
print("overall test (m2): F =", round(m2.fvalue, 2), "| p =", f"{m2.f_pvalue:.2e}")
```
<!--output-->
```text
Age x channel interaction (m2 against m3):
   df_resid       ssr  df_diff  ss_diff       F  Pr(>F)
0    1736.0  238.2975      0.0      NaN     NaN     NaN
1    1734.0  238.2677      2.0   0.0299  0.1087   0.897

case q = 1: t² for age = 117.979 | F for removing age = 117.979

overall test (m2): F = 114.93 | p = 6.88e-68
```

**Step 4: a prediction interval by hand.** On the four orders of section 1.1.1, what amount should we predict for **5 items**? We compare the formulas $\hat y_0\pm t\,s\sqrt{h_0}$ (mean) and $\hat y_0\pm t\,s\sqrt{1+h_0}$ (prediction) with the result of `statsmodels`.

```python
x4 = np.array([1, 2, 3, 4]); y4 = np.array([22, 41, 66, 79])
d4 = pd.DataFrame({"x": x4, "y": y4})
mp = smf.ols("y ~ x", d4).fit()
new_order = pd.DataFrame({"x": [5]})
pred = mp.get_prediction(new_order).summary_frame(alpha=0.05)
print(pred.round(2).to_string())
x0 = np.array([1, 5]); X4 = np.column_stack([np.ones(4), x4])
h0 = x0 @ np.linalg.inv(X4.T @ X4) @ x0
s2_4 = mp.scale; tq = stats.t.ppf(0.975, 2)
print("by hand: h0 =", round(h0, 3), "| CI for the mean ±", round(tq*np.sqrt(s2_4*h0), 2), "| prediction interval ±", round(tq*np.sqrt(s2_4*(1+h0)), 2))
```
<!--output-->
```text
    mean  mean_se  mean_ci_lower  mean_ci_upper  obs_ci_lower  obs_ci_upper
0  101.0     4.35          82.29         119.71         76.85        125.15
by hand: h0 = 1.5 | CI for the mean ± 18.71 | prediction interval ± 24.15
```

**Step 5: the confidence and prediction bands.** For the customers who came from social media, we plot the line of `m2` with the two bands; the prediction band should contain about 95% of the points.

```python hide
grid = pd.DataFrame({"age": np.arange(18, 76)})
grid["a"] = grid["age"] - 36
grid["channel"] = pd.Categorical(["Social"] * len(grid), categories=["Shop", "Website", "Social"])
pf = m2.get_prediction(grid).summary_frame(alpha=0.05)

social = df[df["channel"] == "Social"]
fig, ax = plt.subplots(figsize=(7.4, 4.6))
ax.scatter(social["age"], social["log_order"], s=9, color=MUTED, alpha=0.55, label="Social customers")
ax.fill_between(grid["age"], pf["obs_ci_lower"], pf["obs_ci_upper"], color=ORANGE, alpha=0.15, label="95% prediction interval (one customer)")
ax.fill_between(grid["age"], pf["mean_ci_lower"], pf["mean_ci_upper"], color=BLUE, alpha=0.45, label="95% confidence interval (the mean)")
ax.plot(grid["age"], pf["mean"], color=BLUE, lw=2)
ax.set_xlabel("age (years)")
ax.set_ylabel("log of the average order value")
ax.legend(frameon=False, loc="upper left", fontsize=8.5)
ax.set_ylim(2.3, 5.9)
plt.savefig("figures/ch01-prediction-bands.png", dpi=200, bbox_inches="tight")
inside = ((social["log_order"] >= np.interp(social["age"], grid["age"], pf["obs_ci_lower"])) &
          (social["log_order"] <= np.interp(social["age"], grid["age"], pf["obs_ci_upper"]))).mean()
print(f"share of the {len(social)} Social customers inside the 95% prediction interval: {100*inside:.1f}%")
```
<!--output-->
```text
share of the 687 Social customers inside the 95% prediction interval: 94.8%
```

![Social customers: log order value against age. The blue band (confidence interval for the mean) is narrow; the orange band (prediction for one customer) is much wider and contains about 95% of the points.](figures/ch01-prediction-bands.png)

### Application 1.4 — Checking the theory by simulation: coverage of the intervals and bootstrap (sections 1.2.5 and 1.2.6)

**Goal.** Check that "95% confidence" really means 95% coverage when the model is correct, then compare with a pairs bootstrap, which does not assume normality.

**Step 1: the coverage.** We keep the real design matrix of `m2`, set "true" coefficients, simulate 4,000 datasets and count how many intervals contain the truth.

```python
rng = np.random.default_rng(12)
beta_star = np.array([4.22, -0.17, -0.34, 0.009])                 # our "true" coefficients
sigma_v = 0.37
R = 4000
Ysim = X @ beta_star + rng.normal(0, sigma_v, size=(R, n))         # R datasets of n customers (rows)
B = Ysim @ (XtX_inv @ X.T).T                                       # R estimates of beta (each row = one dataset)
E = Ysim - B @ X.T
S2 = (E**2).sum(axis=1) / (n - p)
SE = np.sqrt(S2[:, None] * np.diag(XtX_inv)[None, :])
Tst = (B - beta_star) / SE                                         # R x p "true" t statistics (centered on the truth)
low, high = B - crit * SE, B + crit * SE
coverage = ((low <= beta_star) & (beta_star <= high)).mean(axis=0)
print("empirical coverage of the 95% CI:")
print(pd.Series(coverage, index=m2.params.index).round(3).to_string())
print("t statistic for Social: mean =", Tst[:, 2].mean().round(3), "| standard deviation =", Tst[:, 2].std().round(3),
      "| theoretical standard deviation of t(n-p) =", round(np.sqrt((n - p) / (n - p - 2)), 3))
print("share of |t| > 1.96 when H0 is true (type I error) for age:", (np.abs(Tst[:, 3]) > 1.96).mean().round(3))
```
<!--output-->
```text
empirical coverage of the 95% CI:
Intercept                0.944
C(channel)[T.Website]    0.951
C(channel)[T.Social]     0.948
a                        0.950
t statistic for Social: mean = 0.008 | standard deviation = 1.01 | theoretical standard deviation of t(n-p) = 1.001
share of |t| > 1.96 when H0 is true (type I error) for age: 0.05
```

**Step 2: the pairs bootstrap.** We draw whole customers with replacement, refit, and observe the variability of the coefficients: no formula, no normality assumption.

```python
rng = np.random.default_rng(5)
B_boot = 2000
coefs = np.empty((B_boot, p))
for b in range(B_boot):
    idx = rng.integers(0, n, n)
    coefs[b] = np.linalg.lstsq(X[idx], y[idx], rcond=None)[0]
ci_boot = np.percentile(coefs, [2.5, 97.5], axis=0)
comp = pd.DataFrame({"t CI (low)": m2.conf_int()[0].to_numpy(), "t CI (high)": m2.conf_int()[1].to_numpy(),
                     "bootstrap CI (low)": ci_boot[0], "bootstrap CI (high)": ci_boot[1],
                     "se (formula)": m2.bse.to_numpy(), "se (bootstrap)": coefs.std(axis=0, ddof=1)}, index=m2.params.index)
print(comp.round(4).to_string())
```
<!--output-->
```text
                       t CI (low)  t CI (high)  bootstrap CI (low)  bootstrap CI (high)  se (formula)  se (bootstrap)
Intercept                  4.1863       4.2549              4.1868               4.2545        0.0175          0.0172
C(channel)[T.Website]     -0.2024      -0.1119             -0.2021              -0.1131        0.0231          0.0227
C(channel)[T.Social]      -0.3809      -0.2927             -0.3794              -0.2931        0.0225          0.0216
a                          0.0075       0.0108              0.0075               0.0108        0.0008          0.0008
```

*Going further.* Redo step 1 with strongly skewed errors (for example $\varepsilon$ drawn from a centered exponential distribution). What happens to the coverage for $n=1{,}740$? For $n=30$?

### Application 1.5 — The full diagnosis of `m2` (section 1.3)

**Goal.** Give the model on the order value in dollars, then the one on its logarithm, a full check-up: residual plots, Breusch-Pagan and normality tests, autocorrelation on the monthly sales, leverage and Cook's distance, collinearity, robust standard errors.

**Step 1: the two models and the three plots.** The plots are those of the book (residuals versus fitted values, Q-Q, scale-location).

```python
from statsmodels.stats.outliers_influence import variance_inflation_factor

m_level = smf.ols("average_order ~ a + C(channel)", data=df).fit()    # order value in $: the "level" model
sales = pd.read_csv("data/monthly_sales.csv", parse_dates=["month"])
sales["t"] = np.arange(len(sales))                                    # month number: 0, 1, ..., 119
```
```python hide
def diagnostics(model, axes, title):
    fitted = model.fittedvalues
    r = model.get_influence().resid_studentized_internal
    ax1, ax2, ax3 = axes
    ax1.scatter(fitted, r, s=7, color=BLUE, alpha=0.45)
    smooth = sm.nonparametric.lowess(r, fitted, frac=0.4)
    ax1.plot(smooth[:, 0], smooth[:, 1], color=ORANGE, lw=2)
    ax1.axhline(0, color=MUTED, lw=1)
    ax1.set_xlabel("fitted values"); ax1.set_ylabel("standardized residual"); ax1.set_title(title + ": residuals vs fitted", fontsize=10)
    th, emp = stats.probplot(r, dist="norm")[0]               # theoretical quantiles, observed quantiles
    ax2.scatter(th, emp, s=7, color=BLUE, alpha=0.45)
    lim = [min(th.min(), emp.min()), max(th.max(), emp.max())]
    ax2.plot(lim, lim, color=ORANGE, lw=2)
    ax2.set_xlabel("theoretical quantiles (normal distribution)"); ax2.set_ylabel("observed quantiles"); ax2.set_title(title + ": Q-Q", fontsize=10)
    ax3.scatter(fitted, np.sqrt(np.abs(r)), s=7, color=BLUE, alpha=0.45)
    smooth = sm.nonparametric.lowess(np.sqrt(np.abs(r)), fitted, frac=0.4)
    ax3.plot(smooth[:, 0], smooth[:, 1], color=ORANGE, lw=2)
    ax3.set_xlabel("fitted values"); ax3.set_ylabel("square root of |standardized residual|"); ax3.set_title(title + ": scale-location", fontsize=10)

fig, axes = plt.subplots(2, 3, figsize=(12.5, 7.2))
diagnostics(m_level, axes[0], "order value in $")
diagnostics(m2, axes[1], "log order value")
plt.tight_layout()
plt.savefig("figures/ch01-diagnostics-level-log.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Diagnostics compared. Top row: model on the order value in \$; bottom row: model on the log of the order value.](figures/ch01-diagnostics-level-log.png)

**Step 2: Breusch-Pagan, by hand then with `statsmodels`.** We regress the squared residuals on $\mathbf X$: $\text{LM}=n\,R^2_{\text{aux}}\sim\chi^2_{p-1}$.

```python
def breusch_pagan_by_hand(model):
    e2 = model.resid.to_numpy() ** 2
    Xm = model.model.exog
    aux = sm.OLS(e2, Xm).fit()                       # regression of the squared residuals on X
    LM = len(e2) * aux.rsquared
    return LM, stats.chi2.sf(LM, Xm.shape[1] - 1)

for name, m in [("order value ($)", m_level), ("log order value", m2)]:
    LM, p = breusch_pagan_by_hand(m)
    LM_sm, p_sm = sm.stats.diagnostic.het_breuschpagan(m.resid, m.model.exog)[:2]
    print(f"{name:15s} LM (by hand) = {LM:6.2f}  p = {p:.2e} | statsmodels: LM = {LM_sm:6.2f}  p = {p_sm:.2e}")
```
<!--output-->
```text
order value ($) LM (by hand) =  35.90  p = 7.86e-08 | statsmodels: LM =  35.90  p = 7.86e-08
log order value LM (by hand) =   1.92  p = 5.90e-01 | statsmodels: LM =   1.92  p = 5.90e-01
```

**Step 3: normality.** Skewness, kurtosis, and the Shapiro and Jarque-Bera tests.

```python
for name, m in [("order value ($)", m_level), ("log order value", m2)]:
    r = m.resid
    jb, pjb, sk, ku = sm.stats.jarque_bera(r)
    print(f"{name:15s} skewness = {sk:5.2f} | excess kurtosis = {ku-3:5.2f} | Shapiro p = {stats.shapiro(r).pvalue:.2e} | Jarque-Bera p = {pjb:.2e}")
```
<!--output-->
```text
order value ($) skewness =  1.40 | excess kurtosis =  3.84 | Shapiro p = 1.25e-29 | Jarque-Bera p = 0.00e+00
log order value skewness =  0.11 | excess kurtosis = -0.06 | Shapiro p = 2.34e-01 | Jarque-Bera p = 1.63e-01
```

**Step 4: autocorrelation.** On the monthly sales, with a simple trend in levels then in logarithms: Durbin-Watson and the full autocorrelation of the residuals.

```python
mv_level = smf.ols("revenue ~ t", data=sales).fit()
mv_log = smf.ols("np.log(revenue) ~ t", data=sales).fit()
for name, m in [("revenue ~ t", mv_level), ("log(revenue) ~ t", mv_log)]:
    dw = sm.stats.durbin_watson(m.resid)
    print(f"{name:16s} R² = {m.rsquared:.3f} | Durbin-Watson = {dw:.2f} (rho ≈ {1 - dw/2:.2f}) | Breusch-Pagan p = {sm.stats.diagnostic.het_breuschpagan(m.resid, m.model.exog)[1]:.3f}")
```
<!--output-->
```text
revenue ~ t      R² = 0.464 | Durbin-Watson = 1.56 (rho ≈ 0.22) | Breusch-Pagan p = 0.004
log(revenue) ~ t R² = 0.493 | Durbin-Watson = 1.56 (rho ≈ 0.22) | Breusch-Pagan p = 0.889
```
```python hide
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 3.8))
ax1.plot(sales["month"], mv_log.resid, color=BLUE, lw=1.2)
ax1.axhline(0, color=MUTED, lw=1)
ax1.set_ylabel("residual of log(revenue) ~ t"); ax1.set_title("Residuals over time: a seasonal pattern remains", fontsize=10)
pd.plotting.autocorrelation_plot(pd.Series(mv_log.resid.to_numpy()), ax=ax2, color=BLUE)
ax2.set_xlim(0, 36); ax2.set_title("Autocorrelation of the residuals (lags in months)", fontsize=10)
plt.tight_layout()
plt.savefig("figures/ch01-sales-residuals.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Residuals of log(revenue) ~ t: seasonal waves (left) and autocorrelation with peaks at lags 12, 24 and 36 (right).](figures/ch01-sales-residuals.png)

**Step 5: leverage and influence, first a small example, then the customers.** Six points, one of them far to the right: its leverage and its Cook's distance give it away, not its raw residual.

```python
xs = np.array([1, 2, 3, 4, 5, 12.0])
ys = np.array([2.1, 3.9, 6.2, 7.8, 10.1, 14.0])          # the last point should be around 24 if the trend continued
Xs = np.column_stack([np.ones(6), xs])
ms = sm.OLS(ys, Xs).fit()
m5 = sm.OLS(ys[:5], Xs[:5]).fit()                         # without the sixth point
infl = ms.get_influence()
print("slope with all 6 points:", round(ms.params[1], 3), "| without the sixth point:", round(m5.params[1], 3))
print("leverages h_ii:", infl.hat_matrix_diag.round(3), "(mean p/n =", round(2/6, 3), ")")
print("raw residuals:", ms.resid.round(2))
print("standardized residuals:", infl.resid_studentized_internal.round(2))
print("Cook's distances:", infl.cooks_distance[0].round(2))
print("prediction at x = 12 without the sixth point:", round(m5.params[0] + m5.params[1] * 12, 1), "| observed:", ys[5])
# externally studentized residual: formula without refitting, compared with statsmodels
h6, e6 = infl.hat_matrix_diag, ms.resid
s_without = np.sqrt((e6 @ e6 - e6**2 / (1 - h6)) / (6 - 2 - 1))
print("externally studentized (by hand)    :", (e6 / (s_without * np.sqrt(1 - h6))).round(2))
print("externally studentized (statsmodels):", infl.resid_studentized_external.round(2))
# check of Cook's formula by refitting without observation i
cook_hand = []
for i in range(6):
    mi = sm.OLS(np.delete(ys, i), np.delete(Xs, i, axis=0)).fit()
    d = ms.params - mi.params
    cook_hand.append(d @ Xs.T @ Xs @ d / (2 * ms.scale))
print("Cook by refitting:", np.round(cook_hand, 2))
```
<!--output-->
```text
slope with all 6 points: 1.029 | without the sixth point: 1.99
leverages h_ii: [0.325 0.247 0.196 0.17  0.17  0.892] (mean p/n = 0.333 )
raw residuals: [-1.65 -0.88  0.39  0.96  2.24 -1.07]
standardized residuals: [-1.23 -0.62  0.27  0.65  1.5  -1.99]
Cook's distances: [3.600e-01 6.000e-02 1.000e-02 4.000e-02 2.300e-01 1.643e+01]
prediction at x = 12 without the sixth point: 23.9 | observed: 14.0
externally studentized (by hand)    : [ -1.34  -0.56   0.23   0.59   1.96 -17.24]
externally studentized (statsmodels): [ -1.34  -0.56   0.23   0.59   1.96 -17.24]
Cook by refitting: [3.600e-01 6.000e-02 1.000e-02 4.000e-02 2.300e-01 1.643e+01]
```
```python hide
fig, ax = plt.subplots(figsize=(6.6, 4.2))
xx = np.linspace(0, 13, 50)
ax.plot(xx, ms.params[0] + ms.params[1] * xx, color=ORANGE, lw=2, label="line with all 6 points")
ax.plot(xx, m5.params[0] + m5.params[1] * xx, color=BLUE, lw=2, label="line without the sixth point")
ax.scatter(xs[:5], ys[:5], color=INK, s=36, zorder=3)
ax.scatter(xs[5:], ys[5:], color=RED, s=60, zorder=3)
ax.annotate("high-leverage point", (12, 14.0), textcoords="offset points", xytext=(-95, -35), color=RED,
            arrowprops=dict(arrowstyle="->", color=RED))
ax.set_xlabel("x"); ax.set_ylabel("y"); ax.legend(frameon=False, loc="upper left")
ax.set_xlim(0, 13); ax.set_ylim(0, 27)
plt.savefig("figures/ch01-leverage.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![A high-leverage point (red, x = 12) pulls the orange line toward it.](figures/ch01-leverage.png)

```python
infl = m2.get_influence()
h = infl.hat_matrix_diag
cook = infl.cooks_distance[0]
n, p = m2.model.exog.shape
print(f"n = {n}, p = {p} | average leverage p/n = {p/n:.4f} | maximum leverage = {h.max():.4f} | threshold 2p/n = {2*p/n:.4f}")
print(f"maximum Cook's distance = {cook.max():.4f} | usual threshold 4/n = {4/n:.4f} | strong warning threshold: 1")
print(f"number of customers above 4/n: {(cook > 4/n).sum()} out of {n} ({100*(cook > 4/n).mean():.1f}%)")
print()
top = pd.DataFrame({"age": df["age"].to_numpy(), "channel": df["channel"].to_numpy(), "order value": df["average_order"].to_numpy(),
                    "ext. stud. resid.": infl.resid_studentized_external, "leverage": h, "Cook": cook}).sort_values("Cook", ascending=False).head(5)
print(top.round(4).to_string())
print()
print(m2.outlier_test().sort_values("unadj_p").head(3).round(4))
```
<!--output-->
```text
n = 1740, p = 4 | average leverage p/n = 0.0023 | maximum leverage = 0.0089 | threshold 2p/n = 0.0046
maximum Cook's distance = 0.0067 | usual threshold 4/n = 0.0023 | strong warning threshold: 1
number of customers above 4/n: 84 out of 1740 (4.8%)

      age  channel  order value  ext. stud. resid.  leverage    Cook
864    43  Website       245.06             3.7254    0.0019  0.0067
747    48     Shop        25.53            -2.9552    0.0030  0.0066
1060   66   Social       131.04             1.9415    0.0061  0.0058
140    50  Website       189.89             2.8562    0.0027  0.0055
439    22   Social       124.39             2.8921    0.0025  0.0052

      student_resid  unadj_p  bonf(p)
1001         3.7254   0.0002   0.3502
180          3.3254   0.0009   1.0000
1741         3.2648   0.0011   1.0000
```

**Step 6: multicollinearity.** We add to `m2` the age in months, almost redundant with the age in years: predictions intact, coefficients ruined; then the case of uncentered polynomial terms.

```python
rng = np.random.default_rng(3)
df["age_months"] = 12 * df["age"] + rng.normal(0, 3, len(df))       # almost redundant with age in years
print("correlation age (years) / age (months):", round(np.corrcoef(df["age"], df["age_months"])[0, 1], 4))

mc = smf.ols("log_order ~ a + C(channel) + age_months", data=df).fit()
print(pd.DataFrame({"m2: coef": m2.params, "m2: se": m2.bse, "with age_months: coef": mc.params, "with age_months: se": mc.bse}).round(4).to_string())
Xc = mc.model.exog
vif = pd.Series([variance_inflation_factor(Xc, i) for i in range(Xc.shape[1])], index=mc.params.index)
print()
print("VIF:", vif.round(1).to_dict())
print("R² of m2:", round(m2.rsquared, 4), "| R² with age_months:", round(mc.rsquared, 4), " (predictions just as good)")
```
<!--output-->
```text
correlation age (years) / age (months): 0.9997
                       m2: coef  m2: se  with age_months: coef  with age_months: se
C(channel)[T.Social]    -0.3368  0.0225                -0.3377               0.0225
C(channel)[T.Website]   -0.1571  0.0231                -0.1580               0.0231
Intercept                4.2206  0.0175                 3.2552               1.2998
a                        0.0092  0.0008                -0.0176               0.0361
age_months                  NaN     NaN                 0.0022               0.0030

VIF: {'Intercept': 1.0, 'C(channel)[T.Website]': 1.5, 'C(channel)[T.Social]': 1.5, 'a': 1828.5, 'age_months': 1828.6}
R² of m2: 0.1657 | R² with age_months: 0.166  (predictions just as good)
```
```python
df["age2_raw"] = df["age"] ** 2
df["a2"] = df["a"] ** 2
mq_raw = smf.ols("log_order ~ age + age2_raw + C(channel)", data=df).fit()
mq_centered = smf.ols("log_order ~ a + a2 + C(channel)", data=df).fit()
for name, m in [("uncentered (age, age²)", mq_raw), ("centered (a, a²)", mq_centered)]:
    Xq = m.model.exog
    v = [round(float(variance_inflation_factor(Xq, i)), 1) for i in range(Xq.shape[1])]
    print(f"{name:24s} VIF = {v} | p-value of the quadratic term = {m.pvalues.iloc[-1]:.3f}")
```
<!--output-->
```text
uncentered (age, age²)   VIF = [1.0, 1.5, 1.5, 33.9, 33.9] | p-value of the quadratic term = 0.580
centered (a, a²)         VIF = [1.0, 1.5, 1.5, 1.0, 1.0] | p-value of the quadratic term = 0.580
```

**Step 7: robust standard errors.** For `m_level`, we compare classical, robust (HC3) and bootstrap standard errors.

```python
m_hc3 = smf.ols("average_order ~ a + C(channel)", data=df).fit(cov_type="HC3")
Xn, yn = m_level.model.exog, m_level.model.endog
rng = np.random.default_rng(8)
cb = np.array([np.linalg.lstsq(Xn[idx], yn[idx], rcond=None)[0] for idx in (rng.integers(0, len(yn), len(yn)) for _ in range(2000))])
print(pd.DataFrame({"classical se": m_level.bse, "robust se (HC3)": m_hc3.bse, "bootstrap se": cb.std(axis=0, ddof=1)}).round(3).to_string())
```
<!--output-->
```text
                       classical se  robust se (HC3)  bootstrap se
Intercept                     1.149            1.306         1.274
C(channel)[T.Website]         1.518            1.688         1.659
C(channel)[T.Social]          1.478            1.511         1.522
a                             0.055            0.055         0.055
```

**Step 8: partial residuals.** A systematic curvature would suggest adding a term in age²; here, the smooth curve follows the line.

```python hide
fig, ax = plt.subplots(figsize=(6.6, 4.0))
partial = m2.resid + m2.params["a"] * df["a"]
ax.scatter(df["age"], partial, s=7, color=MUTED, alpha=0.45)
smooth = sm.nonparametric.lowess(partial, df["age"], frac=0.5)
ax.plot(smooth[:, 0], smooth[:, 1], color=ORANGE, lw=2.2, label="local smoother")
xa = np.linspace(18, 75, 50)
ax.plot(xa, m2.params["a"] * (xa - 36), color=BLUE, lw=2, ls="--", label="line of the model")
ax.set_xlabel("age (years)"); ax.set_ylabel("partial residual (effect of age)")
ax.legend(frameon=False, loc="upper left")
plt.savefig("figures/ch01-partial-residuals.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Partial residuals for age: the local smooth follows the line of the model.](figures/ch01-partial-residuals.png)

### Application 1.6 — Overfitting, then eight competing models (sections 1.4.1 to 1.4.4)

**Goal.** See overfitting, check AIC, BIC and PRESS by hand, write a 10-fold cross-validation and compare eight candidate models on the customers who answered the survey.

**Step 1: the survey data.** We average questions q1–q4 (products) and q5–q8 (service) and attach them to the active customers.

```python
from sklearn.model_selection import KFold

survey = pd.read_csv("data/satisfaction_survey.csv")
survey["product_score"] = survey[["q1", "q2", "q3", "q4"]].mean(axis=1)
survey["service_score"] = survey[["q5", "q6", "q7", "q8"]].mean(axis=1)
dfs = df.merge(survey[["customer_id", "product_score", "service_score"]], on="customer_id")     # active customers who answered
print(len(survey), "respondents |", len(dfs), "active customers who answered")
```
<!--output-->
```text
1212 respondents | 1076 active customers who answered
```

**Step 2: overfitting.** We draw 40 customers to train a polynomial in age of degree 0 to 8, measure the error on the others, and repeat 300 times.

```python
z = ((df["age"] - 36) / 10).to_numpy()                 # age centered and scaled (avoids numerical trouble with powers)
yy = df["log_order"].to_numpy()
rng = np.random.default_rng(21)
degrees = np.arange(0, 9)
err_train, err_test = np.zeros((300, len(degrees))), np.zeros((300, len(degrees)))
for r in range(300):
    idx = rng.permutation(len(z))
    tr, te = idx[:40], idx[40:]
    for j, d in enumerate(degrees):
        coef = np.polyfit(z[tr], yy[tr], d)
        err_train[r, j] = np.mean((yy[tr] - np.polyval(coef, z[tr])) ** 2)
        err_test[r, j] = np.mean((yy[te] - np.polyval(coef, z[te])) ** 2)
res = pd.DataFrame({"degree": degrees, "training error": err_train.mean(axis=0), "error on new customers": err_test.mean(axis=0)})
print(res.round(4).to_string(index=False))
```
<!--output-->
```text
 degree  training error  error on new customers
      0          0.1610                  0.1684
      1          0.1490                  0.1629
      2          0.1454                  0.1696
      3          0.1423                  0.1853
      4          0.1389                  0.2958
      5          0.1353                  1.4399
      6          0.1311                 50.3002
      7          0.1261                612.0571
      8          0.1220              12583.0488
```
```python hide
fig, ax = plt.subplots(figsize=(6.8, 4.2))
ax.plot(degrees, err_train.mean(axis=0), "o-", color=BLUE, lw=2)
ax.plot(degrees, err_test.mean(axis=0), "o-", color=ORANGE, lw=2)
ax.text(3.0, 0.108, "error on the training customers", color=BLUE, ha="left", va="center")
ax.text(0.1, 0.228, "error on\nnew customers", color=ORANGE, ha="left", va="center")
ax.text(4.5, 0.33, "beyond degree 4, the error\nexplodes (axis cut off):\n1.44 at degree 5,\nmore than 12,000 at degree 8", color=ORANGE, ha="left", va="center")
ax.set_xlabel("degree of the polynomial in age (model complexity)")
ax.set_ylabel("mean squared error")
ax.set_xlim(-0.3, 8.5)
ax.set_ylim(0.10, 0.42)
plt.savefig("figures/ch01-overfitting.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Training error and error on new customers against the degree of the polynomial.](figures/ch01-overfitting.png)

**Step 3: AIC and BIC by hand.** The maximized log-likelihood of the Gaussian model is $-\frac n2(\log 2\pi+\log(\text{RSS}/n)+1)$; we penalize with $k=p$ (the convention of `statsmodels`).

```python
m_ex = smf.ols("log_order ~ a + C(channel)", data=dfs).fit()
n, p = m_ex.model.exog.shape
rss = m_ex.ssr
ll = -n / 2 * (np.log(2 * np.pi) + np.log(rss / n) + 1)
k = p                                                   # statsmodels convention: sigma² is not counted
print(f"log-likelihood: by hand = {ll:.3f} | statsmodels = {m_ex.llf:.3f}")
print(f"AIC: by hand = {-2*ll + 2*k:.3f} | statsmodels = {m_ex.aic:.3f}")
print(f"BIC: by hand = {-2*ll + k*np.log(n):.3f} | statsmodels = {m_ex.bic:.3f}")
```
<!--output-->
```text
log-likelihood: by hand = -431.472 | statsmodels = -431.472
AIC: by hand = 870.944 | statsmodels = 870.944
BIC: by hand = 890.868 | statsmodels = 890.868
```

**Step 4: PRESS, leave-one-out without $n$ refits.** The formula $\hat\varepsilon_i/(1-h_{ii})$ is compared with an explicit loop.

```python
Xb, yb = m_ex.model.exog, m_ex.model.endog
h = m_ex.get_influence().hat_matrix_diag
press_formula = np.sum((m_ex.resid / (1 - h)) ** 2)
loo = np.empty(len(yb))
for i in range(len(yb)):                                           # n fits, one per customer left out
    mask = np.arange(len(yb)) != i
    b_i = np.linalg.lstsq(Xb[mask], yb[mask], rcond=None)[0]
    loo[i] = yb[i] - Xb[i] @ b_i
print(f"PRESS (formula, 1 fit)   = {press_formula:.4f}")
print(f"PRESS (loop, {len(yb)} fits) = {np.sum(loo**2):.4f}")
print(f"training sum of squares (RSS) = {rss:.4f}  <- more optimistic")
```
<!--output-->
```text
PRESS (formula, 1 fit)   = 141.5167
PRESS (loop, 1076 fits) = 141.5167
training sum of squares (RSS) = 140.4879  <- more optimistic
```

**Step 5: a $K$-fold cross-validation.** The same folds for all the models compared.

```python
def cv_rmse(formula, data, K=10, seed=0):
    """K-fold cross-validation RMSE (on the log order value scale), same folds for every model."""
    kf = KFold(n_splits=K, shuffle=True, random_state=seed)
    errors = []
    for tr, te in kf.split(data):
        m = smf.ols(formula, data=data.iloc[tr]).fit()
        pred = np.asarray(m.predict(data.iloc[te]))
        if pred.size == 1:                                       # constant-only model: predict returns a single number
            pred = np.repeat(pred, len(te))
        errors.append(data.iloc[te]["log_order"].to_numpy() - pred)
    e = np.concatenate(errors)
    return np.sqrt(np.mean(e ** 2))

print("10-fold cross-validation RMSE, model log_order ~ a + C(channel):", round(cv_rmse("log_order ~ a + C(channel)", dfs), 4))
print("training RMSE                                                  :", round(np.sqrt(rss / n), 4))
```
<!--output-->
```text
10-fold cross-validation RMSE, model log_order ~ a + C(channel): 0.3629
training RMSE                                                  : 0.3613
```

**Step 6: eight candidate models.** M0 intercept only; M1 age; M2 age + channel; M3 + product score; M4 + service score; M5 M3 + city + offer; M6 M3 + age² + interaction; M7 everything.

```python
dfs = dfs.copy()
dfs["a2"] = dfs["a"] ** 2
candidates = {
    "M0": "log_order ~ 1",
    "M1": "log_order ~ a",
    "M2": "log_order ~ a + C(channel)",
    "M3": "log_order ~ a + C(channel) + product_score",
    "M4": "log_order ~ a + C(channel) + product_score + service_score",
    "M5": "log_order ~ a + C(channel) + product_score + C(city) + welcome_offer",
    "M6": "log_order ~ a * C(channel) + a2 + product_score",
    "M7": "log_order ~ a * C(channel) + a2 + C(city) + welcome_offer + product_score + service_score",
}
```
```python
rows, fits = [], {}
for name, f in candidates.items():
    m = smf.ols(f, data=dfs).fit()
    fits[name] = m
    h = m.get_influence().hat_matrix_diag
    rows.append({"model": name, "parameters p": int(m.df_model) + 1, "R²": m.rsquared, "adj. R²": m.rsquared_adj,
                 "AIC": m.aic, "BIC": m.bic, "RMSE train": np.sqrt(m.mse_resid * m.df_resid / m.nobs),
                 "RMSE LOO (PRESS)": np.sqrt(np.mean((m.resid / (1 - h)) ** 2)), "RMSE CV10": cv_rmse(f, dfs)})
table = pd.DataFrame(rows).set_index("model")
with pd.option_context("display.width", 200):
    print(table.round(4).to_string())
print()
for crit in ["adj. R²", "AIC", "BIC", "RMSE LOO (PRESS)", "RMSE CV10"]:
    best = table[crit].idxmax() if crit == "adj. R²" else table[crit].idxmin()
    print(f"best model according to {crit:18s}: {best}")
```
<!--output-->
```text
       parameters p      R²  adj. R²        AIC        BIC  RMSE train  RMSE LOO (PRESS)  RMSE CV10
model                                                                                              
M0                1  0.0000   0.0000  1082.3441  1087.3251      0.3997            0.4001     0.4005
M1                2  0.0663   0.0654  1010.5132  1020.4752      0.3863            0.3870     0.3872
M2                4  0.1829   0.1807   870.9438   890.8679      0.3613            0.3627     0.3629
M3                5  0.2542   0.2514   774.7862   799.6912      0.3452            0.3469     0.3478
M4                6  0.2567   0.2532   773.1610   803.0470      0.3446            0.3466     0.3474
M5               11  0.2548   0.2478   785.8815   840.6726      0.3451            0.3487     0.3503
M6                8  0.2549   0.2500   779.7843   819.6323      0.3451            0.3476     0.3485
M7               15  0.2582   0.2484   788.9871   863.7021      0.3443            0.3491     0.3506

best model according to adj. R²           : M4
best model according to AIC               : M4
best model according to BIC               : M3
best model according to RMSE LOO (PRESS)  : M4
best model according to RMSE CV10         : M4
```

**Step 7: the nested tests.** The same questions, asked with $F$ tests.

```python
print("M2 -> M3 (adding the product score):")
print(sm.stats.anova_lm(fits["M2"], fits["M3"]).round(4).iloc[:, [0, 2, 4, 5]].to_string())
print("\nM3 -> M4 (adding the service score):")
print(sm.stats.anova_lm(fits["M3"], fits["M4"]).round(4).iloc[:, [0, 2, 4, 5]].to_string())
print("\nM3 -> M5 (adding the city and the welcome offer, 6 parameters):")
print(sm.stats.anova_lm(fits["M3"], fits["M5"]).round(4).iloc[:, [0, 2, 4, 5]].to_string())
print("\nM3 -> M6 (age² and interactions, 3 parameters):")
print(sm.stats.anova_lm(fits["M3"], fits["M6"]).round(4).iloc[:, [0, 2, 4, 5]].to_string())
```
<!--output-->
```text
M2 -> M3 (adding the product score):
   df_resid  df_diff         F  Pr(>F)
0    1072.0      0.0       NaN     NaN
1    1071.0      1.0  102.2966     0.0

M3 -> M4 (adding the service score):
   df_resid  df_diff       F  Pr(>F)
0    1071.0      0.0     NaN     NaN
1    1070.0      1.0  3.6111  0.0577

M3 -> M5 (adding the city and the welcome offer, 6 parameters):
   df_resid  df_diff       F  Pr(>F)
0    1071.0      0.0     NaN     NaN
1    1065.0      6.0  0.1493  0.9892

M3 -> M6 (age² and interactions, 3 parameters):
   df_resid  df_diff       F  Pr(>F)
0    1071.0      0.0     NaN     NaN
1    1068.0      3.0  0.3316  0.8025
```

**Step 8: recovering the truth.** Since the data are simulated (`build/shop_data2.py`), we compare model M3 with the true values, then predict the expected effect per rating point of the product score.

```python
m3 = fits["M3"]
ci = m3.conf_int()
true_website, true_social = 0.05 - 0.22, -0.12 - 0.22            # Website and Social effects RELATIVE to the Shop
true = {"Intercept": np.nan, "C(channel)[T.Website]": true_website, "C(channel)[T.Social]": true_social, "a": 0.008}
comp = pd.DataFrame({"estimate (M3)": m3.params, "95% CI low": ci[0], "95% CI high": ci[1]})
comp["truth"] = pd.Series(true)
comp["CI contains the truth?"] = [("yes" if (lo <= v <= hi) else "no") if not np.isnan(v) else "—" for lo, hi, v in zip(comp["95% CI low"], comp["95% CI high"], comp["truth"])]
print(comp.round(4).to_string())
print()
print("Variables kept in M3: age, channel, product score. Discarded by the criteria: city, offer, service score, age², interactions.")
print("In M7 (the \"everything\" model), p-values of the variables with no real effect:")
print(fits["M7"].pvalues[["C(city)[T.City A]", "C(city)[T.City B]", "C(city)[T.City C]", "C(city)[T.City D]", "C(city)[T.City E]", "welcome_offer", "a2", "a:C(channel)[T.Website]", "a:C(channel)[T.Social]", "service_score"]].round(3).to_string())
```
<!--output-->
```text
                       estimate (M3)  95% CI low  95% CI high  truth CI contains the truth?
Intercept                     3.6543      3.5385       3.7701    NaN                      —
C(channel)[T.Website]        -0.1573     -0.2114      -0.1032 -0.170                    yes
C(channel)[T.Social]         -0.3519     -0.4045      -0.2993 -0.340                    yes
a                             0.0097      0.0078       0.0117  0.008                    yes
product_score                 0.1557      0.1255       0.1859    NaN                      —

Variables kept in M3: age, channel, product score. Discarded by the criteria: city, offer, service score, age², interactions.
In M7 (the "everything" model), p-values of the variables with no real effect:
C(city)[T.City A]          0.901
C(city)[T.City B]          0.934
C(city)[T.City C]          0.526
C(city)[T.City D]          0.808
C(city)[T.City E]          0.883
welcome_offer              0.788
a2                         0.300
a:C(channel)[T.Website]    0.826
a:C(channel)[T.Social]     0.972
service_score              0.051
```
```python
lam = np.array([0.80, 0.70, 0.75, 0.60])
var_noise = np.mean(1 - lam**2) / 4                       # noise variance of the mean of 4 questions (in units of F1)
loading = lam.mean()                                       # average weight of F1 in the mean of the questions
reliability = loading**2 / (loading**2 + var_noise)        # share of the variance of the score that comes from F1
cov_F_score = 0.95 * loading
var_score = 0.95**2 * (loading**2 + var_noise)
slope_F_on_score = cov_F_score / var_score                 # E[F1 | score] = slope * (score - mean)
print(f"reliability of the product score: {reliability:.2f}")
print(f"expected effect per rating point: 0.12 x {slope_F_on_score:.3f} = {0.12 * slope_F_on_score:.3f}   | estimated in M3: {m3.params['product_score']:.3f}  (95% CI: [{ci.loc['product_score', 0]:.3f}, {ci.loc['product_score', 1]:.3f}])")
```
<!--output-->
```text
reliability of the product score: 0.81
expected effect per rating point: 0.12 x 1.192 = 0.143   | estimated in M3: 0.156  (95% CI: [0.125, 0.186])
```

### Application 1.7 — Automatic selection manufactures discoveries (section 1.4.5)

**Goal.** Show by simulation that forward selection by p-value "discovers" variables in pure noise, and that an honest procedure (choose on one half, test on the other) restores the right error rate.

**Step 1: forward selection.** At each step we add the most significant variable, as long as its p-value is below 0.05.

```python
def forward_selection(X, y, alpha=0.05):
    """Forward selection by p-value. X: n x q matrix without a constant. Returns the list of selected columns."""
    n, q = X.shape
    selected = []
    while len(selected) < q:
        best, p_min = None, 1.0
        for j in range(q):
            if j in selected:
                continue
            Z = np.column_stack([np.ones(n), X[:, selected + [j]]])
            b, _, _, _ = np.linalg.lstsq(Z, y, rcond=None)
            e = y - Z @ b
            s2 = e @ e / (n - Z.shape[1])
            se = np.sqrt(s2 * np.linalg.inv(Z.T @ Z)[-1, -1])
            pj = 2 * stats.t.sf(abs(b[-1] / se), n - Z.shape[1])
            if pj < p_min:
                best, p_min = j, pj
        if best is None or p_min >= alpha:
            break
        selected.append(best)
    return selected
```

**Step 2: a function that returns the p-values and the $R^2$ of a model.**

```python
def ols_pvalues(X, y):
    Z = np.column_stack([np.ones(len(y)), X])
    b = np.linalg.lstsq(Z, y, rcond=None)[0]
    e = y - Z @ b
    s2 = e @ e / (len(y) - Z.shape[1])
    se = np.sqrt(s2 * np.diag(np.linalg.inv(Z.T @ Z)))
    return 2 * stats.t.sf(np.abs(b / se), len(y) - Z.shape[1])[1:], 1 - (e @ e) / np.sum((y - y.mean()) ** 2)
```

**Step 3: the simulation.** $y$ is independent of the 20 variables; 500 repetitions.

```python
rng = np.random.default_rng(99)
R, n_obs, q = 500, 100, 20
n_selected, r2_final, sig_final, sig_honest, n_honest = [], [], [], [], []
for _ in range(R):
    X = rng.normal(size=(n_obs, q)); y = rng.normal(size=n_obs)            # y is independent of all of X
    sel = forward_selection(X, y)
    n_selected.append(len(sel))
    if sel:
        pv, r2 = ols_pvalues(X[:, sel], y)
        r2_final.append(r2); sig_final.append(np.mean(pv < 0.05))
    # honest procedure: choose on the first 50, test on the other 50
    sel_h = forward_selection(X[:50], y[:50])
    if sel_h:
        pv_h, _ = ols_pvalues(X[50:][:, sel_h], y[50:])
        sig_honest.append(np.sum(pv_h < 0.05)); n_honest.append(len(sel_h))
n_selected = np.array(n_selected)
print(f"y is pure noise, independent of the {q} explanatory variables (n = {n_obs}).")
print(f"share of datasets where at least one variable is \"discovered\": {np.mean(n_selected > 0):.1%}  (theory for a single step: 1 - 0.95^20 = {1 - 0.95**20:.1%})")
print(f"average number of variables selected: {n_selected.mean():.2f}")
print(f"average R² of the final model (when it is not empty): {np.mean(r2_final):.3f}  although the true R² is 0")
print(f"share of coefficients \"significant at 5%\" in the final model: {np.mean(sig_final):.1%}  (misleading: they were chosen FOR being so)")
print(f"honest procedure (choose on half A, test on half B): {np.sum(sig_honest) / np.sum(n_honest):.1%} significant among the selected variables (≈ 5% expected)")
```
<!--output-->
```text
y is pure noise, independent of the 20 explanatory variables (n = 100).
share of datasets where at least one variable is "discovered": 63.4%  (theory for a single step: 1 - 0.95^20 = 64.2%)
average number of variables selected: 1.09
average R² of the final model (when it is not empty): 0.093  although the true R² is 0
share of coefficients "significant at 5%" in the final model: 100.0%  (misleading: they were chosen FOR being so)
honest procedure (choose on half A, test on half B): 5.6% significant among the selected variables (≈ 5% expected)
```

*Questions.* Why is the proportion of "discoveries" close to $1-0.95^{20}$? What is the rate of "significant" coefficients in the final model, and why is it not a type I error rate?

### Application 1.8 — Ridge and Lasso by hand (sections 1.5.1 and 1.5.2)

**Goal.** Check by simulation that Ridge can beat least squares in mean squared error, then write the formulas of Ridge and the Lasso and compare them with `scikit-learn`.

**Step 1: the MSE of Ridge.** Two variables with correlation 0.98, $n=30$, two equal true coefficients (about 0.55 each) and $\sigma=1$: bias², variance and MSE for several values of $\lambda$.

```python
from sklearn.linear_model import Ridge, RidgeCV, Lasso, LassoCV, ElasticNetCV, lasso_path, LinearRegression
from sklearn.preprocessing import StandardScaler
```
```python
rng = np.random.default_rng(4)
n_s, rho = 30, 0.98
cov = np.array([[1, rho], [rho, 1]])
Xs = rng.multivariate_normal([0, 0], cov, size=n_s)
Xs = (Xs - Xs.mean(axis=0)) / Xs.std(axis=0)                     # centered and standardized variables, FIXED for the whole experiment
beta_true = np.array([1.0, 1.0]) / np.sqrt(n_s) * 3              # true coefficients (small relative to the noise)
R = 4000
results = {}
for lam in [0, 0.5, 1, 2, 5, 10, 20, 50]:
    M = np.linalg.solve(Xs.T @ Xs + lam * np.eye(2), Xs.T)       # (X'X + lambda I)^-1 X'
    errors = np.empty((R, 2))
    for r in range(R):
        y_s = Xs @ beta_true + rng.normal(0, 1, n_s)
        errors[r] = M @ y_s - beta_true
    if lam == 0:
        errors_ols = errors.copy()
    results[lam] = (np.mean(np.sum(errors**2, axis=1)), np.sum(errors.mean(axis=0)**2), np.sum(errors.var(axis=0)))
table = pd.DataFrame(results, index=["total MSE", "total bias²", "total variance"]).T
table.index.name = "lambda"
print("correlation between the two variables:", round(np.corrcoef(Xs.T)[0, 1], 3))
print(table.round(4).to_string())
print("correlation between the two OLS estimates from the same sample:", round(np.corrcoef(errors_ols.T)[0, 1], 3))
```
<!--output-->
```text
correlation between the two variables: 0.984
        total MSE  total bias²  total variance
lambda                                        
0.0        2.0874       0.0002          2.0872
0.5        0.5132       0.0001          0.5131
1.0        0.2281       0.0003          0.2278
2.0        0.0899       0.0007          0.0892
5.0        0.0332       0.0038          0.0294
10.0       0.0292       0.0128          0.0164
20.0       0.0487       0.0378          0.0109
50.0       0.1310       0.1259          0.0052
correlation between the two OLS estimates from the same sample: -0.984
```

**Step 2: the Ridge formula versus `scikit-learn`.** We standardize, leave the intercept unpenalized (by centering $\mathbf y$), and compare with `Ridge`.

```python
customers = pd.read_csv("data/customers.csv")
df = customers[customers["orders_per_year"] > 0].copy()
df["channel"] = pd.Categorical(df["acquisition_channel"], categories=["Shop", "Website", "Social"])
df["a"] = df["age"] - 36
df["log_order"] = np.log(df["average_order"])
survey = pd.read_csv("data/satisfaction_survey.csv")
survey["product_score"] = survey[["q1", "q2", "q3", "q4"]].mean(axis=1)
survey["service_score"] = survey[["q5", "q6", "q7", "q8"]].mean(axis=1)
dfs = df.merge(survey[["customer_id", "product_score", "service_score"]], on="customer_id").reset_index(drop=True)

# A small set of variables: age, channel, scores
Xp = pd.DataFrame({"age": dfs["a"], "Website": (dfs["channel"] == "Website").astype(float), "Social": (dfs["channel"] == "Social").astype(float),
                   "product_score": dfs["product_score"], "service_score": dfs["service_score"]})
yv = dfs["log_order"].to_numpy()
sc = StandardScaler().fit(Xp)
Z = sc.transform(Xp)
yc = yv - yv.mean()
lam = 50.0
beta_hand = np.linalg.solve(Z.T @ Z + lam * np.eye(Z.shape[1]), Z.T @ yc)
sk = Ridge(alpha=lam).fit(Z, yv)
print(pd.DataFrame({"by hand": beta_hand, "scikit-learn": sk.coef_, "OLS (λ = 0)": LinearRegression().fit(Z, yv).coef_}, index=Xp.columns).round(5).to_string())
```
<!--output-->
```text
               by hand  scikit-learn  OLS (λ = 0)
age            0.09800       0.09800      0.10255
Website       -0.06342      -0.06342     -0.07490
Social        -0.15797      -0.15797     -0.17241
product_score  0.09827       0.09827      0.10322
service_score  0.02016       0.02016      0.02035
```

**Step 3: coordinate descent for the Lasso.** The update of each coefficient is a soft thresholding $S(\rho_j,\alpha)=\operatorname{sign}(\rho_j)\max(|\rho_j|-\alpha,0)$.

```python
def lasso_coordinate_descent(Z, y, alpha, n_iter=500):
    n_, p_ = Z.shape
    beta = np.zeros(p_)
    for _ in range(n_iter):
        for j in range(p_):
            r_partial = y - Z @ beta + Z[:, j] * beta[j]              # residual after removing the effect of every variable except j
            rho = Z[:, j] @ r_partial / n_
            beta[j] = np.sign(rho) * max(abs(rho) - alpha, 0.0)        # soft thresholding
    return beta

alpha = 0.05
b_hand = lasso_coordinate_descent(Z, yc, alpha)
b_sk = Lasso(alpha=alpha, max_iter=100000, tol=1e-12).fit(Z, yv).coef_
print(pd.DataFrame({"by hand": b_hand, "scikit-learn": b_sk, "OLS": LinearRegression().fit(Z, yv).coef_}, index=Xp.columns).round(5).to_string())
print("coefficients exactly zero (by hand):", list(Xp.columns[b_hand == 0]))
```
<!--output-->
```text
               by hand  scikit-learn      OLS
age            0.05297       0.05297  0.10255
Website       -0.00000      -0.00000 -0.07490
Social        -0.07486      -0.07486 -0.17241
product_score  0.05465       0.05465  0.10322
service_score  0.00000       0.00000  0.02035
coefficients exactly zero (by hand): ['Website', 'service_score']
```

**Step 4: the geometry.** The point of contact between a growing ellipse and the feasible region: a corner of the diamond for the Lasso (hence the zeros), a smooth point for Ridge.

```python hide
def constrained_solution(center, A, region, r, n_pts=4000):
    """Point on the boundary of the region (norm p = 1 or 2, radius r) that minimizes (b-c)'A(b-c)."""
    t = np.linspace(0, 2 * np.pi, n_pts)
    if region == 2:
        pts = r * np.column_stack([np.cos(t), np.sin(t)])
    else:
        c, s_ = np.cos(t), np.sin(t)
        pts = r * np.column_stack([c, s_]) / (np.abs(c) + np.abs(s_))[:, None]
    d = pts - center
    val = np.einsum("ij,jk,ik->i", d, A, d)
    k = np.argmin(val)
    return pts[k], val[k]

center = np.array([2.0, 0.30])                                  # least squares solution
theta = np.deg2rad(-30)
Rot = np.array([[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]])
A = Rot @ np.diag([1.0, 3.0]) @ Rot.T                           # elongated ellipses
fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
for ax, region, title in zip(axes, [2, 1], ["Ridge: disk constraint", "Lasso: diamond constraint"]):
    r = 1.15
    t = np.linspace(0, 2 * np.pi, 400)
    if region == 2:
        ax.fill(r * np.cos(t), r * np.sin(t), color=BLUE, alpha=0.18)
        ax.plot(r * np.cos(t), r * np.sin(t), color=BLUE, lw=1.8)
    else:
        corners = np.array([[r, 0], [0, r], [-r, 0], [0, -r], [r, 0]])
        ax.fill(corners[:, 0], corners[:, 1], color=BLUE, alpha=0.18)
        ax.plot(corners[:, 0], corners[:, 1], color=BLUE, lw=1.8)
    sol, val = constrained_solution(center, A, region, r)
    for level in [val * 0.25, val * 0.6, val, val * 2.4, val * 5]:           # contour ellipses
        u = np.linspace(0, 2 * np.pi, 400)
        w, V = np.linalg.eigh(A)
        el = np.sqrt(level) * (V @ np.diag(1 / np.sqrt(w)) @ np.vstack([np.cos(u), np.sin(u)])).T + center
        ax.plot(el[:, 0], el[:, 1], color=ORANGE if np.isclose(level, val) else MUTED, lw=1.6 if np.isclose(level, val) else 0.9)
    ax.scatter(*center, color=INK, zorder=5, s=30); ax.annotate("least squares", center, textcoords="offset points", xytext=(6, 6), fontsize=9)
    ax.scatter(*sol, color=RED, zorder=6, s=45); ax.annotate("penalized\nsolution", sol, textcoords="offset points", xytext=(14, -40) if region == 2 else (16, -42), color=RED, fontsize=9)
    ax.axhline(0, color=MUTED, lw=0.8); ax.axvline(0, color=MUTED, lw=0.8)
    ax.set_xlim(-1.6, 3.1); ax.set_ylim(-1.6, 1.9); ax.set_aspect("equal")
    ax.set_xlabel("coefficient β₁"); ax.set_ylabel("coefficient β₂"); ax.set_title(title, fontsize=10.5)
    print(f"{title}: solution = ({sol[0]:.3f}, {sol[1]:.3f})")
plt.tight_layout()
plt.savefig("figures/ch01-ridge-lasso-geometry.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
Ridge: disk constraint: solution = (1.071, 0.420)
Lasso: diamond constraint: solution = (1.150, 0.000)
figure saved
```

![The geometry of regularization: disk (Ridge) and diamond (Lasso).](figures/ch01-ridge-lasso-geometry.png)

### Application 1.9 — Many variables, few customers (section 1.5.4)

**Goal.** Reproduce the experiment of the book: 35 candidate variables (4 true ones, some with no effect and 20 of pure noise) for 120 training customers; compare least squares, a benchmark model that knows the true variables, Ridge, Lasso and Elastic Net on 956 test customers.

**Step 1: build the 35 variables.**

```python
rng = np.random.default_rng(31)
city = dfs["customer_id"].map(customers.set_index("customer_id")["city"])
cities = pd.get_dummies(city, prefix="city", drop_first=True, dtype=float)       # 5 dummies (Another city = reference)
F = pd.DataFrame({
    "age": dfs["a"].astype(float), "age_squared": dfs["a"].astype(float) ** 2, "age_cubed": dfs["a"].astype(float) ** 3,
    "channel_Website": (dfs["channel"] == "Website").astype(float), "channel_Social": (dfs["channel"] == "Social").astype(float),
    "welcome_offer": dfs["customer_id"].map(customers.set_index("customer_id")["welcome_offer"]).astype(float),
    "product_score": dfs["product_score"], "service_score": dfs["service_score"],
    "age_x_Website": dfs["a"] * (dfs["channel"] == "Website").astype(float), "age_x_Social": dfs["a"] * (dfs["channel"] == "Social").astype(float),
})
F = pd.concat([F, cities], axis=1)
noise = pd.DataFrame(rng.normal(size=(len(F), 20)), columns=[f"noise_{i+1:02d}" for i in range(20)])
F = pd.concat([F, noise], axis=1)
signal = ["age", "channel_Website", "channel_Social", "product_score"]         # the variables that have a REAL effect in the simulation
print("number of candidate variables:", F.shape[1], "| of which pure noise:", 20, "| customers:", len(F))
```
<!--output-->
```text
number of candidate variables: 35 | of which pure noise: 20 | customers: 1076
```
```python
order = rng.permutation(len(F))
tr, te = order[:120], order[120:]
sc = StandardScaler().fit(F.iloc[tr])
Ztr, Zte = sc.transform(F.iloc[tr]), sc.transform(F.iloc[te])
ytr, yte = yv[tr], yv[te]
print("training:", len(tr), "customers | test:", len(te), "customers")
```
<!--output-->
```text
training: 120 customers | test: 956 customers
```

**Step 2: train and compare.** $\lambda$ is chosen by 10-fold cross-validation, on the training sample only.

```python
def rmse(y, p):
    return float(np.sqrt(np.mean((y - p) ** 2)))

names = list(F.columns)
idx_signal = [names.index(v) for v in signal]
models = {}
models["OLS, 35 variables"] = LinearRegression().fit(Ztr, ytr)
ref = LinearRegression().fit(Ztr[:, idx_signal], ytr)
ridge = RidgeCV(alphas=np.logspace(-1, 3.5, 60), cv=10).fit(Ztr, ytr)
lasso = LassoCV(alphas=100, cv=10, random_state=0, max_iter=100000).fit(Ztr, ytr)
enet = ElasticNetCV(l1_ratio=[0.2, 0.5, 0.8, 0.95], alphas=60, cv=10, random_state=0, max_iter=100000).fit(Ztr, ytr)
models.update({"Ridge (λ by CV)": ridge, "Lasso (α by CV)": lasso, "Elastic Net (CV)": enet})
```
```python
rows = [{"model": "intercept only", "RMSE train": rmse(ytr, np.full(len(ytr), ytr.mean())), "RMSE test": rmse(yte, np.full(len(yte), ytr.mean())),
         "nonzero variables": 0, "of which noise": 0}]
rows.append({"model": "benchmark: 4 true variables", "RMSE train": rmse(ytr, ref.predict(Ztr[:, idx_signal])),
             "RMSE test": rmse(yte, ref.predict(Zte[:, idx_signal])), "nonzero variables": 4, "of which noise": 0})
for name, m in models.items():
    coef = m.coef_
    nonzero = np.abs(coef) > 1e-10
    rows.append({"model": name, "RMSE train": rmse(ytr, m.predict(Ztr)), "RMSE test": rmse(yte, m.predict(Zte)),
                 "nonzero variables": int(nonzero.sum()), "of which noise": int(sum(nonzero[i] for i, n in enumerate(names) if n.startswith("noise")))})
res = pd.DataFrame(rows).set_index("model")
print(res.round(4).to_string())
print()
print(f"Ridge: chosen lambda = {ridge.alpha_:.1f} | Lasso: chosen alpha = {lasso.alpha_:.4f} | Elastic Net: alpha = {enet.alpha_:.4f}, rho = {enet.l1_ratio_}")
```
<!--output-->
```text
                             RMSE train  RMSE test  nonzero variables  of which noise
model                                                                                
intercept only                   0.3803     0.4039                  0               0
benchmark: 4 true variables      0.3093     0.3612                  4               0
OLS, 35 variables                0.2728     0.4152                 35              20
Ridge (λ by CV)                  0.3200     0.3765                 35              20
Lasso (α by CV)                  0.3032     0.3609                 15               7
Elastic Net (CV)                 0.3038     0.3608                 15               7

Ridge: chosen lambda = 134.0 | Lasso: chosen alpha = 0.0250 | Elastic Net: alpha = 0.0266, rho = 0.95
```

**Step 3: read the coefficients and the regularization paths.**

```python
coef = pd.DataFrame({"OLS": models["OLS, 35 variables"].coef_, "Ridge": ridge.coef_, "Lasso": lasso.coef_, "Elastic Net": enet.coef_}, index=names)
shown = coef[(coef["Lasso"].abs() > 1e-10) | coef.index.isin(signal)]
print("coefficients (standardized variables) for the variables kept by the Lasso or truly useful:")
print(shown.round(3).to_string())
print()
print("noise variables: largest |coefficient| OLS =", round(coef.loc[coef.index.str.startswith("noise"), "OLS"].abs().max(), 3),
      "| Ridge =", round(coef.loc[coef.index.str.startswith("noise"), "Ridge"].abs().max(), 3),
      "| Lasso =", round(coef.loc[coef.index.str.startswith("noise"), "Lasso"].abs().max(), 3))
```
<!--output-->
```text
coefficients (standardized variables) for the variables kept by the Lasso or truly useful:
                   OLS  Ridge  Lasso  Elastic Net
age              0.165  0.033  0.050        0.050
age_squared      0.052  0.015  0.011        0.010
channel_Website -0.174 -0.033 -0.091       -0.090
channel_Social  -0.218 -0.056 -0.132       -0.131
product_score    0.106  0.053  0.096        0.095
age_x_Social    -0.005  0.022  0.026        0.026
city_City D     -0.067 -0.021 -0.013       -0.013
city_City E     -0.037  0.013  0.004        0.003
noise_01         0.073  0.024  0.025        0.024
noise_02         0.060  0.012  0.013        0.012
noise_11        -0.034 -0.016 -0.005       -0.004
noise_13        -0.052 -0.013 -0.004       -0.003
noise_14         0.020  0.020  0.021        0.021
noise_19         0.013  0.015  0.004        0.003
noise_20        -0.054 -0.021 -0.014       -0.014

noise variables: largest |coefficient| OLS = 0.073 | Ridge = 0.024 | Lasso = 0.025
```
```python hide
alphas_l, coefs_l, _ = lasso_path(Ztr, ytr - ytr.mean(), alphas=80)
alphas_r = np.logspace(-1, 4, 80)
coefs_r = np.array([np.linalg.solve(Ztr.T @ Ztr + a * np.eye(Ztr.shape[1]), Ztr.T @ (ytr - ytr.mean())) for a in alphas_r]).T
colors = {"age": VIOLET, "channel_Website": AQUA, "channel_Social": ORANGE, "product_score": BLUE}
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.4), sharey=True)
for ax, al, cf, title, chosen in [(ax1, alphas_r, coefs_r, "Ridge", ridge.alpha_), (ax2, alphas_l, coefs_l, "Lasso", lasso.alpha_)]:
    for i, name in enumerate(names):
        if name in colors:
            continue
        ax.plot(np.log10(al), cf[i], color=MUTED, lw=0.7, alpha=0.55)
    for i, name in enumerate(names):
        if name in colors:
            ax.plot(np.log10(al), cf[i], color=colors[name], lw=2.2, label=name.replace("_", " "))
    ax.axvline(np.log10(chosen), color=INK, ls="--", lw=1)
    ax.text(np.log10(chosen), ax.get_ylim()[1] * 0.92, " chosen by\n cross-validation", fontsize=8.5, va="top")
    ax.axhline(0, color=MUTED, lw=0.8)
    ax.set_xlabel("penalty: log10(λ)" if title == "Ridge" else "penalty: log10(α)")
    ax.set_title(title + ": coefficients (standardized variables)", fontsize=10.5)
ax1.set_ylabel("value of the coefficient")
ax1.legend(frameon=False, fontsize=8.5, loc="lower left")
ax1.invert_xaxis(); ax2.invert_xaxis()
plt.tight_layout()
plt.savefig("figures/ch01-regularization-paths.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Regularization paths: Ridge (left) and Lasso (right).](figures/ch01-regularization-paths.png)

### Application 1.10 — Huber by hand and contaminated data (sections 1.6.1 to 1.6.4)

**Goal.** Write the iteratively reweighted least squares algorithm (IRLS) for the Huber function, then measure the damage that a contamination (6% of the order values multiplied by 10) does to least squares and to Huber; finally, see the limit: high-leverage points.

**Step 1: the clean data and the loss functions.**

```python
import statsmodels.api as sm
df = customers[customers["orders_per_year"] > 0].copy().reset_index(drop=True)
df["channel"] = pd.Categorical(df["acquisition_channel"], categories=["Shop", "Website", "Social"])
df["a"] = df["age"] - 36
df["log_order"] = np.log(df["average_order"])
m_clean = smf.ols("log_order ~ a + C(channel)", data=df).fit()
```
```python hide
u = np.linspace(-6, 6, 400)
c_h, c_t = 1.345, 4.685
rho_ols = u**2 / 2
rho_huber = np.where(np.abs(u) <= c_h, u**2 / 2, c_h * np.abs(u) - c_h**2 / 2)
rho_tukey = np.where(np.abs(u) <= c_t, c_t**2 / 6 * (1 - (1 - (u / c_t)**2)**3), c_t**2 / 6)
w_ols = np.ones_like(u)
w_huber = np.where(np.abs(u) <= c_h, 1.0, c_h / np.abs(u))
w_tukey = np.where(np.abs(u) <= c_t, (1 - (u / c_t)**2)**2, 0.0)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.0))
for rho, name, col in [(rho_ols, "least squares", MUTED), (rho_huber, "Huber (c = 1.345)", BLUE), (rho_tukey, "Tukey bisquare (c = 4.685)", ORANGE)]:
    ax1.plot(u, rho, color=col, lw=2.2, label=name)
ax1.set_ylim(0, 9); ax1.set_xlabel("standardized residual u"); ax1.set_ylabel("loss ρ(u)"); ax1.set_title("Loss assigned to a residual", fontsize=10.5)
ax1.legend(frameon=False, loc="upper center", fontsize=9)
for w, col, name in [(w_ols, MUTED, "least squares: constant weight of 1"), (w_huber, BLUE, "Huber: weight c/|u| beyond 1.345"), (w_tukey, ORANGE, "Tukey: zero weight beyond 4.685")]:
    ax2.plot(u, w, color=col, lw=2.2, label=name)
ax2.set_ylim(-0.05, 1.15); ax2.set_xlabel("standardized residual u"); ax2.set_ylabel("weight w(u)"); ax2.set_title("Weight given to the observation", fontsize=10.5)
ax2.legend(frameon=False, loc="lower center", fontsize=8.5, bbox_to_anchor=(0.5, 0.08))
plt.tight_layout()
plt.savefig("figures/ch01-robust-functions.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Loss and weight functions: least squares, Huber, Tukey.](figures/ch01-robust-functions.png)

**Step 2: Huber's IRLS versus `RLM`.**

```python
def huber_irls(X, y, c=1.345, n_iter=100, tol=1e-10):
    beta = np.linalg.lstsq(X, y, rcond=None)[0]                  # starting point: least squares
    for _ in range(n_iter):
        e = y - X @ beta
        s = np.median(np.abs(e - np.median(e))) / 0.6745        # robust scale (MAD)
        u = e / s
        w = np.where(np.abs(u) <= c, 1.0, c / np.abs(u))        # Huber weights
        W = X.T * w                                              # X' diag(w)
        beta_new = np.linalg.solve(W @ X, W @ y)                 # weighted regression
        if np.max(np.abs(beta_new - beta)) < tol:
            beta = beta_new
            break
        beta = beta_new
    return beta, w, s

Xp, yp = m_clean.model.exog, m_clean.model.endog
b_hand, w_hand, s_hand = huber_irls(Xp, yp)
rlm = sm.RLM(yp, Xp, M=sm.robust.norms.HuberT(t=1.345)).fit()
print(pd.DataFrame({"OLS": m_clean.params, "Huber (by hand)": b_hand, "statsmodels RLM": rlm.params}).round(4).to_string())
print(f"robust scale s: {s_hand:.4f} | residual standard deviation of OLS: {np.sqrt(m_clean.scale):.4f}")
print(f"share of customers with a weight below 1: {np.mean(w_hand < 1):.1%}")
```
<!--output-->
```text
                          OLS  Huber (by hand)  statsmodels RLM
Intercept              4.2206           4.2171           4.2172
C(channel)[T.Website] -0.1571          -0.1602          -0.1602
C(channel)[T.Social]  -0.3368          -0.3331          -0.3332
a                      0.0092           0.0090           0.0090
robust scale s: 0.3667 | residual standard deviation of OLS: 0.3705
share of customers with a weight below 1: 18.1%
```

**Step 3: contaminating the order values.** 6% of the order values are multiplied by 10 (a misplaced decimal point).

```python
rng = np.random.default_rng(77)
dfc = df.copy()
target = rng.choice(len(df), size=int(0.06 * len(df)), replace=False)       # 6% of customers affected
dfc.loc[target, "average_order"] = dfc.loc[target, "average_order"] * 10
dfc["log_order"] = np.log(dfc["average_order"])
corrupted = np.zeros(len(df), dtype=bool); corrupted[target] = True
print(len(target), "corrupted order values out of", len(df), f"({corrupted.mean():.1%})")
```
<!--output-->
```text
104 corrupted order values out of 1740 (6.0%)
```
```python
m_ols_c = smf.ols("log_order ~ a + C(channel)", data=dfc).fit()
rlm_c = smf.rlm("log_order ~ a + C(channel)", data=dfc, M=sm.robust.norms.HuberT(t=1.345)).fit()
table = pd.DataFrame({"OLS clean data": m_clean.params, "OLS contaminated": m_ols_c.params, "Huber contaminated": rlm_c.params})
table_se = pd.DataFrame({"OLS clean data": m_clean.bse, "OLS contaminated": m_ols_c.bse, "Huber contaminated": rlm_c.bse})
print("Coefficients:"); print(table.round(4).to_string())
print("\nStandard errors:"); print(table_se.round(4).to_string())
print(f"\nresidual standard deviation: clean OLS = {np.sqrt(m_clean.scale):.3f} | contaminated OLS = {np.sqrt(m_ols_c.scale):.3f} | robust Huber scale = {rlm_c.scale:.3f}")
print(f"predicted median order value for a 36-year-old Shop customer: clean = ${np.exp(m_clean.params['Intercept']):.1f} | contaminated OLS = ${np.exp(m_ols_c.params['Intercept']):.1f} | contaminated Huber = ${np.exp(rlm_c.params['Intercept']):.1f}")
weights = rlm_c.weights
print(f"mean Huber weight: corrupted customers = {weights[corrupted].mean():.2f} | intact customers = {weights[~corrupted].mean():.2f}")
```
<!--output-->
```text
Coefficients:
                       OLS clean data  OLS contaminated  Huber contaminated
Intercept                      4.2206            4.3898              4.2628
C(channel)[T.Website]         -0.1571           -0.1853             -0.1573
C(channel)[T.Social]          -0.3368           -0.3919             -0.3527
a                              0.0092            0.0088              0.0091

Standard errors:
                       OLS clean data  OLS contaminated  Huber contaminated
Intercept                      0.0175            0.0314              0.0201
C(channel)[T.Website]          0.0231            0.0414              0.0265
C(channel)[T.Social]           0.0225            0.0403              0.0258
a                              0.0008            0.0015              0.0010

residual standard deviation: clean OLS = 0.370 | contaminated OLS = 0.665 | robust Huber scale = 0.402
predicted median order value for a 36-year-old Shop customer: clean = $68.1 | contaminated OLS = $80.6 | contaminated Huber = $71.0
mean Huber weight: corrupted customers = 0.24 | intact customers = 0.97
```
```python hide
fig, ax = plt.subplots(figsize=(7.4, 4.6))
ax.scatter(dfc.loc[~corrupted, "age"], dfc.loc[~corrupted, "log_order"], s=7, color=MUTED, alpha=0.5, label="correct order values")
ax.scatter(dfc.loc[corrupted, "age"], dfc.loc[corrupted, "log_order"], s=14, color=RED, alpha=0.8, label="corrupted order values (× 10)")
s1 = smf.ols("log_order ~ a", data=df).fit()
s2 = smf.ols("log_order ~ a", data=dfc).fit()
s3 = smf.rlm("log_order ~ a", data=dfc, M=sm.robust.norms.HuberT(t=1.345)).fit()
xa = np.linspace(18, 75, 50)
for m, col, name, ls in [(s1, INK, "OLS, clean data", "-"), (s2, ORANGE, "OLS, contaminated data", "-"), (s3, BLUE, "Huber, contaminated data", "--")]:
    ax.plot(xa, m.params["Intercept"] + m.params["a"] * (xa - 36), color=col, lw=2.2, ls=ls, label=name)
ax.set_xlabel("age (years)"); ax.set_ylabel("log of the average order value")
ax.legend(frameon=False, fontsize=8.5, loc="lower right", ncol=2)
ax.set_ylim(1.5, 7.6)
plt.savefig("figures/ch01-robust-contamination.png", dpi=200, bbox_inches="tight")
print("slope (clean OLS) =", round(s1.params["a"], 4), "| (contaminated OLS) =", round(s2.params["a"], 4), "| (contaminated Huber) =", round(s3.params["a"], 4))
print("intercept (clean OLS) =", round(s1.params["Intercept"], 3), "| (contaminated OLS) =", round(s2.params["Intercept"], 3), "| (contaminated Huber) =", round(s3.params["Intercept"], 3))
```
<!--output-->
```text
slope (clean OLS) = 0.009 | (contaminated OLS) = 0.0086 | (contaminated Huber) = 0.0092
intercept (clean OLS) = 4.033 | (contaminated OLS) = 4.171 | (contaminated Huber) = 4.07
```

![Log order value against age with 6% of corrupted order values: least squares and Huber lines.](figures/ch01-robust-contamination.png)

**Step 4: the limit, mistyped ages.** They create points with very high leverage, against which Huber offers no protection.

```python
rng = np.random.default_rng(78)
dfl = df.copy()
target_l = rng.choice(len(df), size=int(0.01 * len(df)), replace=False)
dfl.loc[target_l, "age"] = dfl.loc[target_l, "age"] * 10
dfl["a"] = dfl["age"] - 36
print(len(target_l), "corrupted ages; maximum age after contamination:", int(dfl["age"].max()), "years")
m_ols_l = smf.ols("log_order ~ a + C(channel)", data=dfl).fit()
rlm_l = smf.rlm("log_order ~ a + C(channel)", data=dfl, M=sm.robust.norms.HuberT(t=1.345)).fit()
print(pd.DataFrame({"clean OLS": m_clean.params, "OLS corrupted ages": m_ols_l.params, "Huber corrupted ages": rlm_l.params}).round(4).to_string())
print(f"age coefficient: clean = {m_clean.params['a']:.4f} | corrupted OLS = {m_ols_l.params['a']:.4f} | corrupted Huber = {rlm_l.params['a']:.4f}")
print(f"maximum leverage: {m_ols_l.get_influence().hat_matrix_diag.max():.3f} (mean leverage = {4/len(dfl):.4f})")
```
<!--output-->
```text
17 corrupted ages; maximum age after contamination: 640 years
                       clean OLS  OLS corrupted ages  Huber corrupted ages
Intercept                 4.2206              4.2156                4.2126
C(channel)[T.Website]    -0.1571             -0.1575               -0.1603
C(channel)[T.Social]     -0.3368             -0.3349               -0.3338
a                         0.0092              0.0008                0.0009
age coefficient: clean = 0.0092 | corrupted OLS = 0.0008 | corrupted Huber = 0.0009
maximum leverage: 0.126 (mean leverage = 0.0023)
```

### Application 1.11 — Quantile regression (section 1.6.5)

**Goal.** Describe the effect of the Social channel on the whole distribution of the order value, in dollars then in logarithms.

```python
taus = [0.1, 0.25, 0.5, 0.75, 0.9]
res_level, res_log = [], []
for tau in taus:
    qn = smf.quantreg("average_order ~ a + C(channel)", data=df).fit(q=tau)
    ql = smf.quantreg("log_order ~ a + C(channel)", data=df).fit(q=tau)
    res_level.append((tau, qn.params["C(channel)[T.Social]"], *qn.conf_int().loc["C(channel)[T.Social]"]))
    res_log.append((tau, ql.params["C(channel)[T.Social]"], *ql.conf_int().loc["C(channel)[T.Social]"]))
rn = pd.DataFrame(res_level, columns=["tau", "coef", "low", "high"]).set_index("tau")
rl = pd.DataFrame(res_log, columns=["tau", "coef", "low", "high"]).set_index("tau")
ols_n = smf.ols("average_order ~ a + C(channel)", data=df).fit()
print("Effect of Social (compared with Shop) on the order value in $, by quantile:")
print(rn.round(2).to_string())
print(f"(OLS, effect on the mean: {ols_n.params['C(channel)[T.Social]']:.2f} $)")
print("\nEffect of Social on the log order value, by quantile:")
print(rl.round(3).to_string())
print(f"(OLS, effect on the mean of the log: {m_clean.params['C(channel)[T.Social]']:.3f})")
```
<!--output-->
```text
Effect of Social (compared with Shop) on the order value in $, by quantile:
       coef    low   high
tau                      
0.10 -13.50 -16.18 -10.82
0.25 -14.40 -16.92 -11.89
0.50 -18.27 -21.44 -15.09
0.75 -24.22 -28.42 -20.02
0.90 -33.87 -40.70 -27.04
(OLS, effect on the mean: -20.81 $)

Effect of Social on the log order value, by quantile:
       coef    low   high
tau                      
0.10 -0.373 -0.448 -0.298
0.25 -0.331 -0.387 -0.275
0.50 -0.310 -0.369 -0.252
0.75 -0.339 -0.400 -0.278
0.90 -0.372 -0.446 -0.299
(OLS, effect on the mean of the log: -0.337)
```
```python hide
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.0))
for ax, r, ref, title, yl in [(ax1, rn, ols_n.params["C(channel)[T.Social]"], "Order value in $", "effect of Social ($)"),
                              (ax2, rl, m_clean.params["C(channel)[T.Social]"], "Log order value", "effect of Social (log)")]:
    ax.fill_between(r.index, r["low"], r["high"], color=BLUE, alpha=0.2)
    ax.plot(r.index, r["coef"], "o-", color=BLUE, lw=2, label="quantile regression")
    ax.axhline(ref, color=ORANGE, lw=1.8, ls="--", label="least squares (mean)")
    ax.set_xlabel("quantile τ of the order value (0.1 = small; 0.9 = large)"); ax.set_ylabel(yl); ax.set_title(title, fontsize=10.5)
ax1.legend(frameon=False, fontsize=8.5, loc="lower left")
plt.tight_layout()
plt.savefig("figures/ch01-quantile-regression.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Effect of the Social channel by quantile of the order value, in dollars (left) and in logs (right).](figures/ch01-quantile-regression.png)

### Application 1.12 — Pickup points: a mixed model from start to finish (section 1.7)

**Goal.** Simulate 30 pickup points of uneven sizes, compare three treatments of the groups (complete, no and partial pooling), fit a model with a random intercept, then with a random slope, check the shrinkage formula and measure by simulation the danger of ignoring the groups.

**Step 1: simulate the pickup points.** The true model: $\text{rating}_{ij}=12+1.2\,\text{urban}_j+u_{0j}+(-0.7+u_{1j})(\text{days}_{ij}-5)+\varepsilon_{ij}$.

```python
import warnings
```
```python
# Simulation of the 30 pickup points (fixed seed)
rng = np.random.default_rng(41)
J = 30
sizes = np.clip(np.round(rng.lognormal(np.log(12), 0.8, J)), 3, 60).astype(int)      # orders per pickup point (very uneven)
urban = (rng.random(J) < 0.5).astype(int)
u0 = rng.normal(0, 1.6, J)                                                           # true baseline level of each pickup point
u1 = rng.normal(0, 0.3, J)                                                           # true sensitivity to delay of each pickup point
rows = []
for j in range(J):
    days = rng.integers(1, 11, sizes[j])
    rating = 12 + 1.2 * urban[j] + u0[j] + (-0.7 + u1[j]) * (days - 5) + rng.normal(0, 1.8, sizes[j])
    for d, y in zip(days, rating):
        rows.append((f"P{j + 1:02d}", urban[j], int(d), round(float(y), 2)))
rel = pd.DataFrame(rows, columns=["pickup_point", "urban", "delivery_days", "rating"])
rel.to_csv("data/ch01-pickup-points.csv", index=False)     # file supplied with the book (also read by R below)
rel["dc"] = rel["delivery_days"] - 5                        # centered delivery time: 0 = delivery in 5 days
print(rel.shape, "| pickup points:", rel["pickup_point"].nunique(), "| urban pickup points:", int(urban.sum()))
print("orders per pickup point: min =", sizes.min(), "| median =", int(np.median(sizes)), "| max =", sizes.max())
print("REALIZED standard deviation of the 30 true baseline levels u0:", round(u0.std(ddof=1), 2), "(the distribution they are drawn from has a standard deviation of 1.6)")
print(rel.head(5).to_string(index=False))
```
<!--output-->
```text
(484, 5) | pickup points: 30 | urban pickup points: 14
orders per pickup point: min = 4 | median = 11 | max = 58
REALIZED standard deviation of the 30 true baseline levels u0: 1.31 (the distribution they are drawn from has a standard deviation of 1.6)
pickup_point  urban  delivery_days  rating  dc
         P01      0              6   12.57   1
         P01      0              4   11.23  -1
         P01      0              8    4.98   3
         P01      0             10    7.56   5
         P02      1              6    9.91   1
```

**Step 2: complete pooling or no pooling.**

```python
m_pooled = smf.ols("rating ~ dc + urban", data=rel).fit()                           # ignores the groups
m_separate = smf.ols("rating ~ dc + C(pickup_point)", data=rel).fit()                # one dummy per pickup point (urban is absorbed by them)
print("Complete pooling (OLS, groups ignored):")
print(pd.DataFrame({"coef": m_pooled.params, "std err": m_pooled.bse, "CI low": m_pooled.conf_int()[0], "CI high": m_pooled.conf_int()[1]}).round(3).to_string())
print(f"\nresidual: s = {np.sqrt(m_pooled.scale):.2f}")
print("\nNo pooling: the \"urban\" effect can no longer be estimated (it is confounded with the pickup point dummies).")
print(f"delivery time coefficient with pickup point dummies: {m_separate.params['dc']:.3f} (standard error {m_separate.bse['dc']:.3f})")
```
<!--output-->
```text
Complete pooling (OLS, groups ignored):
             coef  std err  CI low  CI high
Intercept  12.644    0.152  12.345   12.943
dc         -0.721    0.039  -0.796   -0.645
urban       0.482    0.224   0.043    0.922

residual: s = 2.44

No pooling: the "urban" effect can no longer be estimated (it is confounded with the pickup point dummies).
delivery time coefficient with pickup point dummies: -0.703 (standard error 0.034)
```

**Step 3: the ICC, do the groups matter?** First the six cities (answer: no), then the pickup points (answer: yes).

```python
customers = pd.read_csv("data/customers.csv")
cl = customers[customers["orders_per_year"] > 0].copy().reset_index(drop=True)
cl["channel"] = pd.Categorical(cl["acquisition_channel"], categories=["Shop", "Website", "Social"])
cl["a"] = cl["age"] - 36
cl["log_order"] = np.log(cl["average_order"])
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    m_city = smf.mixedlm("log_order ~ a + C(channel)", cl, groups=cl["city"]).fit(reml=True)
tau2_v, sigma2_v = m_city.cov_re.iloc[0, 0], m_city.scale
print(f"customers grouped by city: between-city variance tau² = {tau2_v:.5f} | residual variance sigma² = {sigma2_v:.4f}")
print(f"ICC = tau²/(tau² + sigma²) = {tau2_v / (tau2_v + sigma2_v):.4f}")
```
<!--output-->
```text
customers grouped by city: between-city variance tau² = 0.00000 | residual variance sigma² = 0.1373
ICC = tau²/(tau² + sigma²) = 0.0000
```
```python
m_ri = smf.mixedlm("rating ~ dc + urban", rel, groups=rel["pickup_point"]).fit(reml=True)
tau2, sigma2 = m_ri.cov_re.iloc[0, 0], m_ri.scale
print(m_ri.summary().tables[1])
print(f"\nvariance between pickup points tau² = {tau2:.3f} (standard deviation {np.sqrt(tau2):.2f}) | residual variance sigma² = {sigma2:.3f} (standard deviation {np.sqrt(sigma2):.2f})")
print(f"ICC = {tau2 / (tau2 + sigma2):.3f}: about {100 * tau2 / (tau2 + sigma2):.0f}% of the variance of the ratings (after the effect of delivery time and type of pickup point) is due to the pickup point")
```
<!--output-->
```text
            Coef. Std.Err.        z  P>|z|  [0.025  0.975]
Intercept  12.489    0.364   34.284  0.000  11.775  13.202
dc         -0.710    0.034  -21.047  0.000  -0.776  -0.644
urban       0.377    0.534    0.705  0.481  -0.671   1.424
Group Var   1.711    0.280                                

variance between pickup points tau² = 1.711 (standard deviation 1.31) | residual variance sigma² = 4.350 (standard deviation 2.09)
ICC = 0.282: about 28% of the variance of the ratings (after the effect of delivery time and type of pickup point) is due to the pickup point
```

**Step 4: shrinkage (BLUP).** For a pickup point with $n_j$ orders, $\hat u_j=\frac{\tau^2}{\tau^2+\sigma^2/n_j}\,\bar r_j$; we check this, then compare with the truth.

```python
beta_ri = m_ri.fe_params
rel["r"] = rel["rating"] - (beta_ri["Intercept"] + beta_ri["dc"] * rel["dc"] + beta_ri["urban"] * rel["urban"])      # "fixed" residuals
groups = rel.groupby("pickup_point")["r"].agg(["mean", "size"]).rename(columns={"mean": "r_bar", "size": "n_j"})
groups["B"] = tau2 / (tau2 + sigma2 / groups["n_j"])
groups["u_formula"] = groups["B"] * groups["r_bar"]
groups["u_statsmodels"] = [m_ri.random_effects[g]["Group"] for g in groups.index]
groups["u_true"] = u0
print("BLUP formula = statsmodels:", np.allclose(groups["u_formula"], groups["u_statsmodels"]))
print(groups.sort_values("n_j").iloc[[0, 1, 2, 14, 27, 28, 29]].round(3).to_string())
error_none = np.sqrt(np.mean((groups["r_bar"] - groups["u_true"])**2))
error_part = np.sqrt(np.mean((groups["u_statsmodels"] - groups["u_true"])**2))
print(f"\nRMSE with respect to the true levels u0:  no pooling = {error_none:.3f} | partial pooling = {error_part:.3f}")
small = groups["n_j"] <= 8
print(f"  for the {small.sum()} small pickup points (8 orders or fewer):   no pooling = {np.sqrt(np.mean((groups.loc[small, 'r_bar'] - groups.loc[small, 'u_true'])**2)):.3f} | partial = {np.sqrt(np.mean((groups.loc[small, 'u_statsmodels'] - groups.loc[small, 'u_true'])**2)):.3f}")
```
<!--output-->
```text
BLUP formula = statsmodels: True
              r_bar  n_j      B  u_formula  u_statsmodels  u_true
pickup_point                                                     
P01          -1.983    4  0.611     -1.213         -1.213  -0.937
P05           0.997    4  0.611      0.610          0.610  -0.683
P10          -2.442    4  0.611     -1.493         -1.493   0.413
P19          -0.426   11  0.812     -0.346         -0.346   0.624
P12          -0.644   31  0.924     -0.595         -0.595  -0.548
P16           1.386   56  0.957      1.326          1.326   1.867
P29           1.257   58  0.958      1.204          1.204   0.725

RMSE with respect to the true levels u0:  no pooling = 0.900 | partial pooling = 0.765
  for the 10 small pickup points (8 orders or fewer):   no pooling = 1.273 | partial = 1.031
```
```python hide
ranked = groups.sort_values("n_j").reset_index()
fig, ax = plt.subplots(figsize=(8.8, 4.8))
x = np.arange(len(ranked))
for i, row in ranked.iterrows():
    ax.plot([i, i], [row["r_bar"], row["u_statsmodels"]], color=MUTED, lw=1.2, zorder=1)
ax.scatter(x, ranked["r_bar"], facecolors="none", edgecolors=ORANGE, s=45, lw=1.6, zorder=3, label="no pooling (mean of the pickup point)")
ax.scatter(x, ranked["u_statsmodels"], color=BLUE, s=32, zorder=4, label="partial pooling (BLUP)")
ax.scatter(x, ranked["u_true"], marker="_", color=INK, s=130, lw=2, zorder=5, label="truth (known because simulated)")
ax.axhline(0, color=MUTED, lw=1)
ax.set_xticks(x); ax.set_xticklabels(ranked["n_j"], fontsize=7.5)
ax.set_xlabel("number of orders of the pickup point (sorted from smallest to largest)")
ax.set_ylabel("baseline level (deviation from the mean, in points)")
ax.set_ylim(-3.3, 3.8)                                    # room at the top for the legend
ax.legend(frameon=False, loc="upper left", fontsize=8.5)
plt.savefig("figures/ch01-shrinkage.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Baseline level of the 30 pickup points: raw means, shrunken estimates and truth.](figures/ch01-shrinkage.png)

**Step 5: the random slope and the likelihood ratio test.** Under $H_0$ the variance is on the boundary of the parameter space: a 50/50 mixture of $\chi^2_1$ and $\chi^2_2$.

```python
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    m_rs = smf.mixedlm("rating ~ dc + urban", rel, groups=rel["pickup_point"], re_formula="~dc").fit(reml=True, method="lbfgs")
print("Converged:", m_rs.converged)
print(m_rs.summary().tables[1])
G = m_rs.cov_re
print(f"\nstandard deviation of the baseline levels: {np.sqrt(G.iloc[0, 0]):.3f} (true: 1.6) | standard deviation of the slopes: {np.sqrt(G.iloc[1, 1]):.3f} (true: 0.3)")
print(f"correlation baseline level / slope: {G.iloc[0, 1] / np.sqrt(G.iloc[0, 0] * G.iloc[1, 1]):.2f} (true: 0) | residual standard deviation: {np.sqrt(m_rs.scale):.3f} (true: 1.8)")
```
<!--output-->
```text
Converged: True
                 Coef. Std.Err.        z  P>|z|  [0.025  0.975]
Intercept       12.596    0.339   37.166  0.000  11.932  13.260
dc              -0.760    0.064  -11.806  0.000  -0.886  -0.634
urban            0.277    0.501    0.553  0.581  -0.705   1.259
Group Var        1.427    0.252                                
Group x dc Cov   0.072    0.044                                
dc Var           0.079    0.017                                

standard deviation of the baseline levels: 1.195 (true: 1.6) | standard deviation of the slopes: 0.281 (true: 0.3)
correlation baseline level / slope: 0.21 (true: 0) | residual standard deviation: 1.930 (true: 1.8)
```
```python
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    ml_ri = smf.mixedlm("rating ~ dc + urban", rel, groups=rel["pickup_point"]).fit(reml=False)      # default optimizer (see the remark below)
    ml_rs = smf.mixedlm("rating ~ dc + urban", rel, groups=rel["pickup_point"], re_formula="~dc").fit(reml=False, method="lbfgs")
LR = 2 * (ml_rs.llf - ml_ri.llf)
# Under H0, the variance of the slope is on the boundary of the parameter space (>= 0): limiting distribution = 50/50 mixture of chi²(1) and chi²(2)
p_val = 0.5 * stats.chi2.sf(LR, 1) + 0.5 * stats.chi2.sf(LR, 2)
print(f"log-likelihood (ML): random intercept = {ml_ri.llf:.2f} | random intercept + slope = {ml_rs.llf:.2f}")
print(f"LR = {LR:.2f} | p-value (chi² mixture) = {p_val:.2e}")
print(f"AIC: {-2 * ml_ri.llf + 2 * 5:.1f} (random intercept, 5 parameters) against {-2 * ml_rs.llf + 2 * 7:.1f} (intercept + slope, 7 parameters)")
```
<!--output-->
```text
log-likelihood (ML): random intercept = -1067.99 | random intercept + slope = -1047.41
LR = 41.15 | p-value (chi² mixture) = 6.50e-10
AIC: 2146.0 (random intercept, 5 parameters) against 2108.8 (intercept + slope, 7 parameters)
```
```python hide
fig, ax = plt.subplots(figsize=(8.0, 4.8))
dd = np.arange(-4, 5.01, 1.0)
for j, g in enumerate(sorted(rel["pickup_point"].unique())):
    re = m_rs.random_effects[g]
    u_urb = urban[j]
    y_g = m_rs.fe_params["Intercept"] + m_rs.fe_params["urban"] * u_urb + re["Group"] + (m_rs.fe_params["dc"] + re["dc"]) * dd
    ax.plot(dd + 5, y_g, color=ORANGE if u_urb else AQUA, lw=0.9, alpha=0.55)
ax.plot(dd + 5, m_rs.fe_params["Intercept"] + m_rs.fe_params["dc"] * dd, color=INK, lw=3, label="average effect (fixed effects), non-urban pickup point")
ax.scatter(rel["delivery_days"], rel["rating"], s=6, color=MUTED, alpha=0.35)
ax.plot([], [], color=ORANGE, lw=1.4, label="urban pickup points"); ax.plot([], [], color=AQUA, lw=1.4, label="non-urban pickup points")
ax.set_xlabel("delivery time (days)"); ax.set_ylabel("satisfaction rating (out of 20)")
ax.legend(frameon=False, fontsize=8.5, loc="lower left")
ax.set_xlim(0.7, 10.3)
plt.savefig("figures/ch01-lines-by-pickup-point.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Regression lines specific to each pickup point around the average effect.](figures/ch01-lines-by-pickup-point.png)

**Step 6: the same thing with `lme4` in R.**

```r
suppressMessages(library(lme4))
d <- read.csv("data/ch01-pickup-points.csv")
d$dc <- d$delivery_days - 5
m <- lmer(rating ~ dc + urban + (1 + dc | pickup_point), data = d)
print(round(fixef(m), 4))
print(VarCorr(m), digits = 4)
cat("REML log-likelihood:", round(as.numeric(logLik(m)), 3), "\n")
```
<!--output-->
```text
(Intercept)          dc       urban 
    12.5960     -0.7598      0.2769 
 Groups       Name        Std.Dev. Corr
 pickup_point (Intercept) 1.1948       
              dc          0.2812   0.21
 Residual                 1.9299       
REML log-likelihood: -1049.555 
```

**Step 7: why ignoring the groups is dangerous.** We simulate 300 datasets in which the type of pickup point has **no** effect: ordinary regression rejects in more than half of the cases.

```python
rng2 = np.random.default_rng(2024)
R = 300
rej_ols, rej_mixed, z_mixed, tau2_est = 0, 0, [], []
degenerate_lbfgs, degenerate_default = 0, 0
group = np.repeat(np.arange(J), sizes)
urb_obs = urban[group]
dc_obs = rel["dc"].to_numpy()
for r in range(R):
    u = rng2.normal(0, 1.6, J)
    y = 12 + u[group] - 0.7 * dc_obs + rng2.normal(0, 1.8, len(group))                   # NO effect of the type of pickup point
    d_sim = pd.DataFrame({"rating": y, "dc": dc_obs, "urban": urb_obs, "g": group})
    p_ols = sm.OLS(y, sm.add_constant(d_sim[["dc", "urban"]])).fit().pvalues["urban"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        f = smf.mixedlm("rating ~ dc + urban", d_sim, groups=d_sim["g"]).fit(reml=True)                # default optimizer
        if r < 60:                                                                                   # same fit with lbfgs, on 60 repetitions
            f2 = smf.mixedlm("rating ~ dc + urban", d_sim, groups=d_sim["g"]).fit(reml=True, method="lbfgs")
            degenerate_lbfgs += f2.cov_re.iloc[0, 0] < 1e-6
            degenerate_default += f.cov_re.iloc[0, 0] < 1e-6
    rej_ols += p_ols < 0.05
    rej_mixed += f.pvalues["urban"] < 0.05
    z_mixed.append(f.params["urban"] / f.bse["urban"])
    tau2_est.append(f.cov_re.iloc[0, 0])
```
```python
print(f"when NO effect exists, share of tests \"significant at 5%\" on the urban variable, over {R} simulations:")
print(f"  ordinary regression (groups ignored): {rej_ols / R:.1%}")
print(f"  mixed model (random intercept)      : {rej_mixed / R:.1%}   | standard deviation of the z statistic: {np.std(z_mixed):.2f} (theory: 1)")
print(f"average estimated variance between pickup points: {np.mean(tau2_est):.2f} (true value: {1.6**2:.2f})")
print(f"over 60 repetitions, degenerate fits (estimated variance = 0): default optimizer = {degenerate_default}/60 | lbfgs = {degenerate_lbfgs}/60")
```
<!--output-->
```text
when NO effect exists, share of tests "significant at 5%" on the urban variable, over 300 simulations:
  ordinary regression (groups ignored): 55.3%
  mixed model (random intercept)      : 6.7%   | standard deviation of the z statistic: 1.04 (theory: 1)
average estimated variance between pickup points: 2.54 (true value: 2.56)
over 60 repetitions, degenerate fits (estimated variance = 0): default optimizer = 0/60 | lbfgs = 43/60
```

## Exercises

> 🧭 Try by hand first (or on paper), then check with the code, and only after that read the solution. Exercises 1.1 to 1.8, 1.11 and 1.12 are solved mostly by hand; exercises 1.9, 1.10 and 1.13 need code.

### Exercise 1.1 ⭐ — Least squares by hand (section 1.1)

Three orders have $x$ items and an amount $y$ in dollars: $(1,\,2),\ (2,\,3),\ (4,\,7)$. (a) Write $\mathbf X$ and $\mathbf y$, compute $\mathbf X^\top\mathbf X$ and $\mathbf X^\top\mathbf y$, then $\hat{\boldsymbol\beta}=(\hat\beta_0,\hat\beta_1)$. (b) Compute the fitted values and the residuals, and check that $\mathbf X^\top\hat{\boldsymbol\varepsilon}=\mathbf 0$. (c) Compute the $R^2$. (d) What amount do we predict for 3 items?

### Exercise 1.2 ⭐ — Reading a log model (section 1.1)

The model `log_order ~ a + C(channel)` of 1.1.7 gives: intercept $4.2206$, Website $-0.1571$, Social $-0.3368$, centered age $0.0092$ per year. (a) Express **exactly** (as a percentage) the effect of Website and of Social compared with the shop. (b) What is the effect of 10 more years of age? (c) What is the predicted **median** order value of a 46-year-old customer acquired through the Website? (d) Why do we say "median" and not "mean"?

### Exercise 1.3 ⭐⭐ — Simple regression (section 1.1)

In the simple regression $y=\beta_0+\beta_1x+\varepsilon$, prove that $\hat\beta_1=r\,\dfrac{s_y}{s_x}$ and that $R^2=r^2$, where $r$ is the Pearson correlation coefficient between $x$ and $y$. Check it on the four orders of 1.1.1 ($x=1,2,3,4$; $y=22,41,66,79$).

### Exercise 1.4 ⭐⭐ — Test and interval by hand (section 1.2)

For Social, `statsmodels` gives the coefficient $-0.3368$ and its standard error $0.0225$, with $n-p=1736$ degrees of freedom (97.5% Student quantile: $1.961$). (a) Compute the $t$ statistic and say whether we reject $H_0:\beta=0$ at the 5% level. (b) Give the 95% confidence interval of $\beta$, then of the multiplicative effect $e^\beta$ expressed as a percentage. (c) For age: coefficient $0.0092$, standard error $0.00085$: what is the $t$ statistic?

### Exercise 1.5 ⭐⭐ — $F$ test (section 1.2)

The reduced model `log_order ~ a` has a residual sum of squares $\text{RSS}_0=269.94$; the full model `log_order ~ a + C(channel)` has $\text{RSS}_1=238.30$, with $n-p_1=1736$. (a) Compute the $F$ statistic of the test "the channel is useless". How many constraints $q$ are there? (b) The 5% critical value of $F_{2,\,1736}$ is about 3.0: conclude. (c) If $\text{RSS}_1$ were 269.70 instead of 238.30 (the channel barely improved the fit), what would $F$ be? What would you conclude?

### Exercise 1.6 ⭐⭐ — Leverage (section 1.3)

Four customers have centered ages $x=(1,\,2,\,3,\,10)$. (a) Compute the leverage $h_{ii}=\frac1n+\frac{(x_i-\bar x)^2}{\sum_k(x_k-\bar x)^2}$ of each. Check that they sum to $p=2$. (b) Which customer has the most potential influence? (c) If $y_4$ increases by 1, by how much does the fitted value $\hat y_4$ increase?

### Exercise 1.7 ⭐⭐ — PRESS (section 1.4)

Take the three points of exercise 1.1 again. (a) Compute the leverages $h_{ii}$. (b) Compute the "leave-this-point-out" prediction errors $\hat\varepsilon_i/(1-h_{ii})$ and the PRESS sum. (c) Check one of them by refitting the line on the two other points. (d) Compare PRESS with the residual sum of squares: what do you notice?

### Exercise 1.8 ⭐⭐ — Multicollinearity (section 1.3)

(a) An explanatory variable $x_j$ is 99.5% explained by the others ($R_j^2=0.995$): give its VIF and the factor by which its standard error is multiplied. (b) With two explanatory variables whose correlation is 0.9, what is their VIF? (c) **Code.** Are the eight questions of the satisfaction survey (`q1` to `q8`) severely collinear with one another? Compute their VIFs.

### Exercise 1.9 ⭐⭐ — Predicting a mean in dollars (section 1.1)

With the model `log_order ~ a + C(channel)`: (a) give the predicted median order value for a **25-year-old Social customer**; (b) compute a prediction of the **mean** order value with Duan's correction; (c) compare with the observed mean of the Social customers aged 23 to 27. Which of the two predictions is closer, and why?

### Exercise 1.10 ⭐⭐⭐ — Regression on the monthly sales (section 1.3)

With `data/monthly_sales.csv` (120 months), fit `log(revenue) ~ t + C(month) + promo + covid`, where `t` is the month number (0 to 119), `month` the calendar month (1 to 12), `promo` marks a month with a promotion and `covid` the months from March to June 2020. (a) What is the estimated annual growth? (b) What is the estimated effect of December compared with January (as a multiplicative factor)? (c) What is the effect of the 2020 lockdown on sales, as a percentage? (d) What do the $R^2$ and the Durbin-Watson test say about this model? Is there any structure left in the residuals?

### Exercise 1.11 ⭐⭐⭐ — Ridge, orthonormal case (section 1.5)

The columns of $\mathbf X$ are orthonormal ($\mathbf X^\top\mathbf X=\mathbf I$). (a) Show that $\hat\beta_j^{\text{ridge}}=\hat\beta_j^{\text{OLS}}/(1+\lambda)$. (b) For a true coefficient $\beta=2$ and $\sigma=1$, compute the mean squared error $\text{MSE}(\lambda)=\dfrac{\lambda^2\beta^2+\sigma^2}{(1+\lambda)^2}$ for $\lambda=0$, $0.25$ and $1$. (c) Which $\lambda$ minimizes it? Check with code on a grid.

### Exercise 1.12 ⭐⭐ — Mixed model, calculation by hand (section 1.7)

In a random-intercept model, $\tau^2=2.0$ (between-group variance) and $\sigma^2=6.0$ (residual variance). (a) Compute the ICC. (b) A pickup point has $n_j=9$ orders and a mean of "fixed" residuals $\bar r_j=3.2$: compute the shrinkage factor $B_j$ and the BLUP $\hat u_j$. (c) Same question for a pickup point with $n_j=2$ orders and the same mean residual. (d) With $J=20$ pickup points of 9 orders each, what is the effective sample size for estimating a variable that only varies between pickup points?

### Exercise 1.13 ⭐⭐ — Robustness, simulation (section 1.6)

Simulate $n=100$ points $y=2+1.5x+\varepsilon$ ($x$ uniform on $[0,10]$, $\varepsilon\sim\mathcal N(0,1)$, seed 5), then add 25 to $y$ for 5 points drawn at random. Compare the coefficients of least squares, Huber and median regression on the clean and corrupted data. What do you notice?


## Solutions

### Solution 1.1

(a) $\mathbf X=\begin{pmatrix}1&1\\1&2\\1&4\end{pmatrix}$, $\mathbf y=(2,3,7)^\top$. $\mathbf X^\top\mathbf X=\begin{pmatrix}3&7\\7&21\end{pmatrix}$ (determinant $63-49=14$), $\mathbf X^\top\mathbf y=(12,\ 2+6+28)^\top=(12,\,36)^\top$. So $\hat{\boldsymbol\beta}=\frac1{14}\begin{pmatrix}21&-7\\-7&3\end{pmatrix}\begin{pmatrix}12\\36\end{pmatrix}=\frac1{14}\begin{pmatrix}252-252\\-84+108\end{pmatrix}=\begin{pmatrix}0\\12/7\end{pmatrix}$: the line passes **exactly through the origin**: $\hat y=\frac{12}7x\approx1.714\,x$. (b) Fitted values: $\frac{12}7,\ \frac{24}7,\ \frac{48}7$; residuals: $\frac27,\ -\frac37,\ \frac17$ (that is $0.286;\ -0.429;\ 0.143$). Sum: $0$ ✓. $\sum x_i\hat\varepsilon_i=\frac27-\frac67+\frac47=0$ ✓. (c) $\text{RSS}=\frac{4+9+1}{49}=\frac27$; $\bar y=4$, $\text{TSS}=4+1+9=14$; $R^2=1-\frac{2/7}{14}=\frac{48}{49}\approx0.980$. (d) $\hat y(3)=\frac{36}7\approx5.14$ dollars.

```python
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
import matplotlib
matplotlib.use("Agg")

x = np.array([1.0, 2, 4]); y = np.array([2.0, 3, 7])
X = np.column_stack([np.ones(3), x])
beta = np.linalg.solve(X.T @ X, X.T @ y)
res = y - X @ beta
print("beta =", beta.round(4), "| 12/7 =", round(12 / 7, 4))
print("residuals =", res.round(4), "| X'e =", (X.T @ res).round(10))
print("RSS =", round(res @ res, 4), "| R² =", round(1 - res @ res / ((y - y.mean())**2).sum(), 4), "| prediction at x = 3:", round(beta[0] + 3 * beta[1], 4))
```
<!--output-->
```text
beta = [0.     1.7143] | 12/7 = 1.7143
residuals = [ 0.2857 -0.4286  0.1429] | X'e = [-0.  0.]
RSS = 0.2857 | R² = 0.9796 | prediction at x = 3: 5.1429
```

### Solution 1.2

(a) Website: $e^{-0.1571}-1=-14.5\%$; Social: $e^{-0.3368}-1=-28.6\%$ (and not −15.7% and −33.7%: the approximation $100\beta$ is poor for large coefficients, 1.1.8). (b) $e^{10\times0.0092}-1=+9.6\%$. (c) At age 46, $a=10$: $\hat\mu=4.2206-0.1571+10\times0.0092=4.1555$, so $e^{4.1555}\approx63.8$ dollars. (d) Because $e^{\hat\mu}$ is the prediction of the **median** of $y$: for the mean, we would need the correction $e^{s^2/2}$ or Duan's (1.1.8, and exercise 1.9).

```python
for name, b in [("Website", -0.1571), ("Social", -0.3368)]:
    print(f"{name:10s}: {100 * (np.exp(b) - 1):+.1f}%")
print(f"10 years of age: {100 * (np.exp(10 * 0.0092) - 1):+.1f}%")
print(f"predicted median order value, age 46, Website: ${np.exp(4.2206 - 0.1571 + 10 * 0.0092):.1f}")
```
<!--output-->
```text
Website   : -14.5%
Social    : -28.6%
10 years of age: +9.6%
predicted median order value, age 46, Website: $63.8
```

### Solution 1.3

We know (1.1.1, normal equations) that $\hat\beta_1=\dfrac{S_{xy}}{S_{xx}}$ with $S_{xy}=\sum(x_i-\bar x)(y_i-\bar y)$ and $S_{xx}=\sum(x_i-\bar x)^2$. Now $r=\dfrac{S_{xy}}{\sqrt{S_{xx}S_{yy}}}$ and $\dfrac{s_y}{s_x}=\sqrt{S_{yy}/S_{xx}}$, so $r\dfrac{s_y}{s_x}=\dfrac{S_{xy}}{\sqrt{S_{xx}S_{yy}}}\sqrt{\dfrac{S_{yy}}{S_{xx}}}=\dfrac{S_{xy}}{S_{xx}}=\hat\beta_1$. For the $R^2$: $\hat y_i-\bar y=\hat\beta_1(x_i-\bar x)$, so $\text{ESS}=\hat\beta_1^2S_{xx}=\dfrac{S_{xy}^2}{S_{xx}}$ and $R^2=\dfrac{\text{ESS}}{\text{TSS}}=\dfrac{S_{xy}^2}{S_{xx}S_{yy}}=r^2$. $\square$

```python
x4 = np.array([1.0, 2, 3, 4]); y4 = np.array([22.0, 41, 66, 79])
r = np.corrcoef(x4, y4)[0, 1]
b1 = np.polyfit(x4, y4, 1)[0]
print(f"r = {r:.5f} | r·sy/sx = {r * y4.std(ddof=1) / x4.std(ddof=1):.4f} | OLS slope = {b1:.4f}")
print(f"r² = {r**2:.5f} | R² of the model = {sm.OLS(y4, sm.add_constant(x4)).fit().rsquared:.5f}")
```
<!--output-->
```text
r = 0.99350 | r·sy/sx = 19.6000 | OLS slope = 19.6000
r² = 0.98705 | R² of the model = 0.98705
```

### Solution 1.4

(a) $t=-0.3368/0.0225=-14.97$; $|t|\gg1.961$: we reject $H_0$ (p-value of the order of $10^{-47}$). (b) $-0.3368\pm1.961\times0.0225=[-0.381,\,-0.293]$; as percentages: $e^{-0.381}-1=-31.7\%$ and $e^{-0.293}-1=-25.4\%$: an effect of **−25% to −32%**. (c) $t=0.0092/0.00085\approx10.8$.

```python
b, se, crit = -0.3368, 0.0225, stats.t.ppf(0.975, 1736)
print(f"t = {b / se:.2f} | p = {2 * stats.t.sf(abs(b / se), 1736):.1e} | quantile = {crit:.3f}")
lo, hi = b - crit * se, b + crit * se
print(f"CI for beta: [{lo:.3f}, {hi:.3f}] | CI for the effect: [{100 * (np.exp(lo) - 1):.1f}%, {100 * (np.exp(hi) - 1):.1f}%]")
print(f"t for age = {0.0092 / 0.00085:.2f}")
```
<!--output-->
```text
t = -14.97 | p = 9.8e-48 | quantile = 1.961
CI for beta: [-0.381, -0.293] | CI for the effect: [-31.7%, -25.4%]
t for age = 10.82
```

### Solution 1.5

(a) $q=2$ (the two channel coefficients). $F=\dfrac{(269.94-238.30)/2}{238.30/1736}=\dfrac{15.82}{0.1373}\approx115.3$. (b) $115\gg3.0$: we reject the hypothesis "the channel is useless" (p-value of the order of $10^{-47}$). (c) $F=\dfrac{(269.94-269.70)/2}{269.70/1736}=\dfrac{0.12}{0.1554}\approx0.77$, less than 3.0 (and even less than 1): the channel brings nothing more than noise, we do not reject $H_0$.

```python
def F_stat(rss0, rss1, q, dof):
    F = ((rss0 - rss1) / q) / (rss1 / dof)
    return F, stats.f.sf(F, q, dof)
print("observed case: F = %.2f, p = %.1e" % F_stat(269.94, 238.30, 2, 1736))
print("case (c)     : F = %.2f, p = %.2f" % F_stat(269.94, 269.70, 2, 1736))
print("5% critical value of F(2, 1736):", round(stats.f.ppf(0.95, 2, 1736), 3))
```
<!--output-->
```text
observed case: F = 115.25, p = 1.0e-47
case (c)     : F = 0.77, p = 0.46
5% critical value of F(2, 1736): 3.001
```

### Solution 1.6

(a) $\bar x=4$, $\sum(x_k-\bar x)^2=9+4+1+36=50$. $h_{11}=\frac14+\frac9{50}=0.43$; $h_{22}=\frac14+\frac4{50}=0.33$; $h_{33}=\frac14+\frac1{50}=0.27$; $h_{44}=\frac14+\frac{36}{50}=0.97$. Sum: $2.00=p$ ✓. (b) The customer at $x=10$, far from the others: leverage of 0.97 (almost 1). (c) $\partial\hat y_4/\partial y_4=h_{44}=0.97$: the line is almost **forced** to pass through this point; $\hat y_4$ increases by 0.97.

```python
x6 = np.array([1.0, 2, 3, 10]); X6 = np.column_stack([np.ones(4), x6])
h6 = np.diag(X6 @ np.linalg.inv(X6.T @ X6) @ X6.T)
print("leverages:", h6.round(3), "| sum =", h6.sum().round(3))
y6 = np.array([2.1, 3.9, 6.2, 20.0]); y6b = y6 + np.array([0, 0, 0, 1.0])
f1, f2 = sm.OLS(y6, X6).fit(), sm.OLS(y6b, X6).fit()
print("change in the fitted value of the 4th point when y4 increases by 1:", round(f2.fittedvalues[3] - f1.fittedvalues[3], 3))
```
<!--output-->
```text
leverages: [0.43 0.33 0.27 0.97] | sum = 2.0
change in the fitted value of the 4th point when y4 increases by 1: 0.97
```

### Solution 1.7

(a) $\bar x=7/3$, $S_{xx}=\frac{16}9+\frac19+\frac{25}9=\frac{42}9=\frac{14}3$: $h_{11}=\frac13+\frac{16/9}{14/3}=\frac5{7}\approx0.714$; $h_{22}=\frac13+\frac{1/9}{14/3}=\frac5{14}\approx0.357$; $h_{33}=\frac13+\frac{25/9}{14/3}=\frac{13}{14}\approx0.929$ (sum $=2$ ✓). (b) Leave-one-out errors: $\frac{2/7}{2/7}=1$; $\frac{-3/7}{9/14}=-\frac23$; $\frac{1/7}{1/14}=2$. $\text{PRESS}=1+\frac49+4=\frac{49}9\approx5.44$. (c) Without the point $(1,2)$: the line passes through $(2,3)$ and $(4,7)$, its equation is $y=2x-1$, and it predicts $1$ at $x=1$: the error is $2-1=1$ ✓. (d) PRESS ($5.44$) is nearly **twenty times** larger than the residual sum of squares ($2/7\approx0.286$): with only 3 points, the "training" fit is deceptively optimistic, especially for the high-leverage point $x=4$ (0.93), whose error when it is left out is 2 against a residual of 0.14.

```python
Xa = np.column_stack([np.ones(3), np.array([1.0, 2, 4])]); ya = np.array([2.0, 3, 7])
H = Xa @ np.linalg.inv(Xa.T @ Xa) @ Xa.T
e = ya - H @ ya; h = np.diag(H)
print("leverages:", h.round(3))
print("leave-one-out errors (formula):", (e / (1 - h)).round(4), "| PRESS =", round(np.sum((e / (1 - h))**2), 4), "| 49/9 =", round(49 / 9, 4))
loo = []
for i in range(3):
    m = np.arange(3) != i
    b = np.linalg.lstsq(Xa[m], ya[m], rcond=None)[0]
    loo.append(ya[i] - Xa[i] @ b)
print("leave-one-out errors (refitting):", np.round(loo, 4), "| RSS =", round(e @ e, 4))
```
<!--output-->
```text
leverages: [0.714 0.357 0.929]
leave-one-out errors (formula): [ 1.     -0.6667  2.    ] | PRESS = 5.4444 | 49/9 = 5.4444
leave-one-out errors (refitting): [ 1.     -0.6667  2.    ] | RSS = 0.2857
```

### Solution 1.8

(a) $\text{VIF}=\frac1{1-0.995}=200$; the standard error is multiplied by $\sqrt{200}\approx14$. (b) With two variables, $R_j^2=r^2=0.81$, so $\text{VIF}=\frac1{0.19}\approx5.3$: worth watching (rule of thumb: > 5). (c) See the code below.

```python
from statsmodels.stats.outliers_influence import variance_inflation_factor
print("VIF (a):", 1 / (1 - 0.995), "| square root:", round(np.sqrt(200), 1), "| VIF (b):", round(1 / (1 - 0.9**2), 2))
survey = pd.read_csv("data/satisfaction_survey.csv")
Q = sm.add_constant(survey[[f"q{i}" for i in range(1, 9)]])
vif = pd.Series([variance_inflation_factor(Q.to_numpy(), i) for i in range(1, Q.shape[1])], index=Q.columns[1:])
print(vif.round(2).to_string())
```
<!--output-->
```text
VIF (a): 199.99999999999983 | square root: 14.1 | VIF (b): 5.26
q1    1.60
q2    1.42
q3    1.47
q4    1.27
q5    1.71
q6    1.47
q7    1.63
q8    1.46
```

The VIFs of the eight questions remain **modest** (below 2): the questions of one block (products on one side, service on the other) are correlated, but not to the point of making a model unstable. We can therefore use them together, or sum them up with an average score as in 1.4 (which the factor analysis of chapter 3 will formalize: section 3.2).

### Solution 1.9

(a) Predicted median order value: $e^{\hat\mu}$, where $\hat\mu$ is the prediction of the model. (b) The prediction of the mean is obtained by multiplying by Duan's factor $\frac1n\sum_ie^{\hat\varepsilon_i}$. (c) We compare with the observed mean.

```python
customers = pd.read_csv("data/customers.csv")
df = customers[customers["orders_per_year"] > 0].copy()
df["channel"] = pd.Categorical(df["acquisition_channel"], categories=["Shop", "Website", "Social"])
df["a"] = df["age"] - 36
df["log_order"] = np.log(df["average_order"])
m = smf.ols("log_order ~ a + C(channel)", data=df).fit()
profile = pd.DataFrame({"a": [25 - 36], "channel": pd.Categorical(["Social"], categories=["Shop", "Website", "Social"])})
mu = float(m.predict(profile).iloc[0])
duan = float(np.exp(m.resid).mean())
obs = df[(df["channel"] == "Social") & (df["age"].between(23, 27))]["average_order"]
print(f"(a) predicted median order value     : ${np.exp(mu):.2f}")
print(f"(b) predicted mean order value (Duan): ${np.exp(mu) * duan:.2f}   [Duan's factor = {duan:.4f}; factor exp(s²/2) = {np.exp(m.scale / 2):.4f}]")
print(f"(c) observed mean (Social, aged 23-27, n = {len(obs)}): ${obs.mean():.2f} (standard error of this mean: {obs.std() / np.sqrt(len(obs)):.2f}) | observed median: ${obs.median():.2f}")
# Decisive test: over ALL the customers, which prediction reproduces the observed mean?
median_pred = np.exp(m.fittedvalues)
print(f"all customers (n = {len(df)}): observed mean = {df['average_order'].mean():.2f} | mean of exp(mu) = {median_pred.mean():.2f} | mean of exp(mu) x Duan = {(median_pred * duan).mean():.2f}")
```
<!--output-->
```text
(a) predicted median order value     : $43.95
(b) predicted mean order value (Duan): $47.10   [Duan's factor = 1.0718; factor exp(s²/2) = 1.0710]
(c) observed mean (Social, aged 23-27, n = 86): $44.49 (standard error of this mean: 1.40) | observed median: $42.69
all customers (n = 1740): observed mean = 61.23 | mean of exp(mu) = 57.12 | mean of exp(mu) x Duan = 61.22
```

In this small group (86 customers), **the observed mean (44.49) falls closer to the median prediction (43.95) than to the corrected prediction (47.10)**: this does not contradict the theory, it is sampling noise. The standard error of this observed mean is \$1.40 (standard deviation of the order values of about \$13, divided by $\sqrt{86}$): the corrected prediction (47.10) is 1.9 standard errors away from the observed mean, the median prediction 0.4: in such a small group, both gaps could plausibly be due to chance. To really **decide between them**, we need a large sample: over the 1,740 customers, the observed mean is \$61.23; the mean of the predictions $e^{\hat\mu}$ (each customer's median) only gives \$57.12, a shortfall of 7%, whereas the corrected predictions $e^{\hat\mu}\times$Duan give \$61.22. This confirms the theory of 1.1.8: the **naive back-transformation targets the median, not the mean**, and systematically underestimates the average order value; Duan's correction restores it. (In the meantime, remember that a comparison on 86 observations cannot settle gaps of 7%.)

### Solution 1.10

```python
v = pd.read_csv("data/monthly_sales.csv", parse_dates=["month"])
v["t"] = np.arange(len(v))
v["m"] = v["month"].dt.month
mv = smf.ols("np.log(revenue) ~ t + C(m) + promo + covid", data=v).fit()
ci = mv.conf_int()
print(f"(a) annual growth: exp(12 x {mv.params['t']:.4f}) - 1 = {100 * (np.exp(12 * mv.params['t']) - 1):.1f}% per year   (95% CI of the monthly coefficient: [{ci.loc['t', 0]:.4f}, {ci.loc['t', 1]:.4f}])")
print(f"(b) December / January: x {np.exp(mv.params['C(m)[T.12]']):.2f}")
print(f"(c) lockdown: {100 * (np.exp(mv.params['covid']) - 1):.0f}% on sales   (95% CI: [{100 * (np.exp(ci.loc['covid', 0]) - 1):.0f}%, {100 * (np.exp(ci.loc['covid', 1]) - 1):.0f}%])")
print(f"    promotion: {100 * (np.exp(mv.params['promo']) - 1):+.1f}%   (95% CI: [{100 * (np.exp(ci.loc['promo', 0]) - 1):+.1f}%, {100 * (np.exp(ci.loc['promo', 1]) - 1):+.1f}%])")
r = mv.resid.to_numpy()
print(f"(d) R² = {mv.rsquared:.3f} (against 0.493 for the trend alone) | residual standard deviation = {np.sqrt(mv.scale):.3f} | Durbin-Watson = {sm.stats.durbin_watson(r):.2f} | first-order autocorrelation of the residuals = {np.corrcoef(r[1:], r[:-1])[0, 1]:.2f}")
```
<!--output-->
```text
(a) annual growth: exp(12 x 0.0072) - 1 = 9.0% per year   (95% CI of the monthly coefficient: [0.0068, 0.0076])
(b) December / January: x 2.57
(c) lockdown: -42% on sales   (95% CI: [-46%, -37%])
    promotion: +5.9%   (95% CI: [+1.3%, +10.7%])
(d) R² = 0.964 (against 0.493 for the trend alone) | residual standard deviation = 0.078 | Durbin-Watson = 0.93 | first-order autocorrelation of the residuals = 0.54
```

(a) Sales grow by about **9% per year** (0.72% per month). (b) December is about **2.6 times** as strong as January, for the same trend (the seasonality is massive). (c) The 2020 lockdown corresponds to a drop of about **42%** in sales over the four months concerned (wide interval, from −46% to −37%). The effect of promotions is estimated at about +6%, with a **wide** confidence interval (from +1% to +11%): a month with a promotion is a rare event (some fifteen months out of 120), and the dependence between months makes the interval even more uncertain. (d) The $R^2$ rises to **0.96**: trend, seasonality and shocks explain almost everything. But the **Durbin-Watson statistic is 0.93**: the first-order autocorrelation of the residuals is **0.54**. So some structure remains: successive errors resemble each other, and the p-values and intervals above are **too optimistic** (1.3.3). This is exactly the subject of chapter 4: modeling this dependence (ARIMA models, section 4.2). *(One last remark: since the data were simulated, we can check that the estimates recover the truth: growth of 0.75% per month, December/January seasonal factor of $1.55/0.62=2.5$, lockdown effect of $-0.55$ in logs (that is $-42\%$), promotion effect of $+0.10$ in logs (that is $+10.5\%$: inside the interval, but close to its upper bound), autocorrelation of the errors of 0.5.)*

### Solution 1.11

(a) With $\mathbf X^\top\mathbf X=\mathbf I$, the Ridge formula $(\mathbf X^\top\mathbf X+\lambda\mathbf I)^{-1}\mathbf X^\top\mathbf y$ becomes $\frac1{1+\lambda}\mathbf X^\top\mathbf y=\frac1{1+\lambda}\hat{\boldsymbol\beta}^{\text{OLS}}$. (b) For $\beta=2,\sigma=1$: $\text{MSE}(0)=1$; $\text{MSE}(0.25)=\dfrac{0.0625\times4+1}{1.5625}=\dfrac{1.25}{1.5625}=0.8$; $\text{MSE}(1)=\dfrac{4+1}{4}=1.25$. (c) The derivative is zero at $\lambda^\star=\sigma^2/\beta^2=0.25$; at this point the MSE is 0.8 (a drop of 20% compared with least squares), and it rises above 1 again for $\lambda>2/3$ ($\lambda=1$ gives 1.25).

```python
beta_v, sigma_v = 2.0, 1.0
mse = lambda lam: (lam**2 * beta_v**2 + sigma_v**2) / (1 + lam)**2
for lam in [0, 0.25, 0.5, 1]:
    print(f"lambda = {lam:4.2f}: MSE = {mse(lam):.4f}")
grid = np.linspace(0, 3, 30001)
print("optimal lambda on the grid:", round(grid[np.argmin(mse(grid))], 4), "| sigma²/beta² =", sigma_v**2 / beta_v**2)
rng = np.random.default_rng(1)
est = beta_v + rng.normal(0, sigma_v, 200000)                      # simulated OLS estimates
print("simulated MSE: OLS =", round(np.mean((est - beta_v)**2), 3), "| Ridge (lambda = 0.25) =", round(np.mean((est / 1.25 - beta_v)**2), 3))
```
<!--output-->
```text
lambda = 0.00: MSE = 1.0000
lambda = 0.25: MSE = 0.8000
lambda = 0.50: MSE = 0.8889
lambda = 1.00: MSE = 1.2500
optimal lambda on the grid: 0.25 | sigma²/beta² = 0.25
simulated MSE: OLS = 0.998 | Ridge (lambda = 0.25) = 0.8
```

### Solution 1.12

(a) $\text{ICC}=\dfrac{2}{2+6}=0.25$. (b) $B_j=\dfrac{\tau^2}{\tau^2+\sigma^2/n_j}=\dfrac{2}{2+6/9}=\dfrac{2}{2.667}=0.75$; $\hat u_j=0.75\times3.2=2.4$: we keep 75% of the observed deviation. (c) With $n_j=2$: $B_j=\dfrac{2}{2+3}=0.4$ and $\hat u_j=0.4\times3.2=1.28$: a small pickup point is shrunk much more (60% of the deviation is discarded, against 25% for the large one). (d) Design effect $1+(m-1)\rho=1+8\times0.25=3$; $n=20\times9=180$ orders are worth $180/3=60$ independent observations.

```python
tau2, sigma2 = 2.0, 6.0
print("ICC =", tau2 / (tau2 + sigma2))
for n_j in [9, 2]:
    B = tau2 / (tau2 + sigma2 / n_j)
    print(f"n_j = {n_j}: B = {B:.3f} | BLUP = {B * 3.2:.3f}")
deff = 1 + (9 - 1) * tau2 / (tau2 + sigma2)
print("design effect =", deff, "| effective sample size =", 180 / deff)
```
<!--output-->
```text
ICC = 0.25
n_j = 9: B = 0.750 | BLUP = 2.400
n_j = 2: B = 0.400 | BLUP = 1.280
design effect = 3.0 | effective sample size = 60.0
```

### Solution 1.13

```python
rng = np.random.default_rng(5)
n = 100
x = rng.uniform(0, 10, n)
y_clean = 2 + 1.5 * x + rng.normal(0, 1, n)
y_corr = y_clean.copy()
idx = rng.choice(n, 5, replace=False)
y_corr[idx] += 25
X = sm.add_constant(x)
rows = {}
for name, y in [("clean data", y_clean), ("corrupted data", y_corr)]:
    rows[(name, "OLS")] = sm.OLS(y, X).fit().params
    rows[(name, "Huber")] = sm.RLM(y, X, M=sm.robust.norms.HuberT()).fit().params
    rows[(name, "median")] = sm.QuantReg(y, X).fit(q=0.5).params
table = pd.DataFrame(rows, index=["intercept", "slope"]).T
print("true coefficients: intercept = 2, slope = 1.5")
print(table.round(3).to_string())
```
<!--output-->
```text
true coefficients: intercept = 2, slope = 1.5
                       intercept  slope
clean data     OLS         2.356  1.450
               Huber       2.375  1.441
               median      2.297  1.436
corrupted data OLS         2.633  1.637
               Huber       2.424  1.451
               median      2.297  1.450
```

On the **clean** data, the three methods give very similar results. After 5% of the points are corrupted, **least squares drifts** (the slope goes from 1.45 to 1.64 and the intercept from 2.36 to 2.63), whereas **Huber and median regression** barely change (slope between 1.44 and 1.45 in both cases). This is the intuition of 1.6: robust methods cap the influence of outliers.
