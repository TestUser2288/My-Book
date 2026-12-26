# How to use this workbook

> "You understand by reading, you remember by practicing."

This workbook is the **companion to the book** of Volume II (*Statistical Modeling*). The book explains the ideas; the workbook puts them to work. It contains, chapter by chapter, **guided applications** on data, **exercises** and their **solutions**, then the **volume project** and the self-assessment.

## How to work with this workbook

1. **Read the section of the book first.** Each section that is continued here ends with a line like this one:
   > 📒 **Practice.** Workbook, chapter 2: application 2.1, exercises 2.1 to 2.4.
2. **Try before you look at the solution.** The statements are gathered under *Exercises*, the solutions under *Solutions* in the same chapter: this way you can search without seeing the answer.
3. **Type the code yourself** rather than copying it: change it, break it, read the error messages. It is the only way to learn to program.
4. **Do the applications in order**: each one tells the story of a small study, with a question, steps, code and a reading of the results.

## Numbering and levels

Each chapter of the workbook goes with the chapter of the book that has the same number.

| Item | Numbering | Example |
|---|---|---|
| Application | `Application N.k` | Application 2.1: first application of chapter 2 |
| Exercise | `Exercise N.k` | Exercise 2.3: third exercise of chapter 2 |
| Solution | `Solution N.k` | Solution 2.3: solution to exercise 2.3 |

The difficulty of the exercises is shown by stars:

| Level | Meaning |
|---|---|
| ⭐ | direct application of a formula or an idea seen in the section |
| ⭐⭐ | asks you to combine two ideas, or for a short piece of reasoning |
| ⭐⭐⭐ | asks for some thought, a proof or a small simulation |

An exercise names the section of the book it puts into practice, for example "(section 1.2)".

## Data and environment

The data are those of the book, in the `data/` folder:

| File | Contents |
|---|---|
| `customers.csv` | 2,000 customers: age, city, acquisition channel, welcome offer (assigned at random), orders, spend, repurchase, tenure |
| `satisfaction_survey.csv` | eight satisfaction questions for 1,212 respondents |
| `monthly_sales.csv` | monthly revenue, 2016 to 2025 |

Some chapters add their own datasets (for example `ch07-*.csv`): they are supplied, and the script that produces them is in `build/`. All the data are **simulated**, with fixed seeds: your results will be identical to those of the book.

Each chapter of the workbook **stands alone**: it starts by reloading its data and redoing its imports, so you can do it without having run anything else. The installation you need is described at the beginning of the book, in the section "The working environment".

## Running the code

Work from the volume's folder (the one that contains `data/`), because the paths are relative (`data/customers.csv`). You can work in a Jupyter notebook, in an editor with the `python` command, or in an interactive terminal. The R blocks are run from the same folder.

> ⚠️ **Paths.** If Python answers `FileNotFoundError`, it is almost always because you are not in the right folder: check with `import os; print(os.getcwd())`.

## Checking your installation

Before you start, this short block checks that the data can be found and that the main libraries are installed.

```python
import pandas as pd, numpy as np, scipy, statsmodels, sklearn
customers = pd.read_csv("data/customers.csv")
print(customers.shape)
print("statsmodels", statsmodels.__version__)
```
<!--output-->
```text
(2000, 12)
statsmodels 0.15.0
```

You should read `(2000, 12)`, then a version of `statsmodels`. If the loading fails, reread the box above; if a library is missing, install it with `pip install statsmodels scikit-learn` (see the book).

## Contents of the workbook

| Chapter | Contents |
|---|---|
| 1. Linear regression | applications and exercises on least squares, inference, diagnostics, variable selection, regularization |
| 2. Generalized linear models | logistic regression, counts, positive amounts, deviance |
| 3. Multivariate analysis | PCA, factor analysis, clustering |
| 4. Time series | stationarity, ARIMA, forecasting |
| 5. Survival analysis | Kaplan-Meier, Cox, parametric models |
| 6. Bayesian statistics and simulation | priors, Monte Carlo, MCMC |
| 7 to 9 (optional) | causal inference, design of experiments, spatial statistics |
| Project and self-assessment | the shop's plan for the coming year, then 42 questions to check what you have learned |


---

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


---

# Chapter 2: Generalized Linear Models — exercises and applications

> 🧭 This workbook chapter goes with chapter 2 of the book. The **applications** go through, step by step, the calculations that the book only summarizes (the IRLS algorithm written by hand, the numerical checks, the model evaluations); the **exercises** are solved at the end. The data are those of the book: `data/customers.csv` (2,000 customers), `data/satisfaction_survey.csv` (scores from 1 to 5) and `data/ch02-sessions.csv` (1,500 browsing sessions, simulated). All the cells of this chapter run **in order** and share their variables.

## Setup

A single cell loads the libraries and the three files; the applications that follow use them.


```python
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
from scipy.special import expit

customers = pd.read_csv("data/customers.csv")
customers["channel"] = pd.Categorical(customers["acquisition_channel"], categories=["Shop", "Social", "Website"])  # reference: Shop
survey = pd.read_csv("data/satisfaction_survey.csv")
survey["product_score"] = survey[["q1", "q2", "q3", "q4"]].mean(axis=1)
survey["service_score"] = survey[["q5", "q6", "q7", "q8"]].mean(axis=1)
respondents = customers.merge(survey[["customer_id", "product_score", "service_score"]], on="customer_id")
sessions = pd.read_csv("data/ch02-sessions.csv")
print(len(customers), "customers,", len(respondents), "survey respondents,", len(sessions), "sessions")
```
<!--output-->
```text
2000 customers, 1212 survey respondents, 1500 sessions
```

## Applications

### Application 2.1 — The IRLS algorithm written by hand

*Sections 2.1.5 and 2.2.5 of the book.* **Goal**: program iteratively reweighted least squares, check that they give the known solution on a tiny example, then that they reproduce `statsmodels` on the repurchase model.

**Step 0: the four rows of the table in 2.1.3.** For each distribution, $b'(\theta)$ and $\phi\,b''(\theta)$ (numerical derivatives of $b$) must match the mean and the variance of a large simulated sample.

```python
rng = np.random.default_rng(21)

def d1(f, x):
    h = 1e-4 * abs(x)          # relative step: theta ranges from 1/60 to 5 depending on the distribution
    return (f(x + h) - f(x - h)) / (2 * h)

def d2(f, x):
    h = 1e-4 * abs(x)
    return (f(x + h) - 2 * f(x) + f(x - h)) / h**2

N = 400_000
cases = [
    # name, theta, b, phi, simulated sample
    ("Normal(5, sigma²=4)", 5.0, lambda t: t**2 / 2, 4.0, rng.normal(5, 2, N)),
    ("Bernoulli(0.3)", np.log(0.3 / 0.7), lambda t: np.log1p(np.exp(t)), 1.0, rng.binomial(1, 0.3, N)),
    ("Poisson(3)", np.log(3.0), lambda t: np.exp(t), 1.0, rng.poisson(3, N)),
    ("Gamma(mean 60, shape 4)", -1 / 60, lambda t: -np.log(-t), 1 / 4, rng.gamma(4, 60 / 4, N)),
]
rows = []
for name, theta, b, phi, sample in cases:
    rows.append({"distribution": name, "b'(theta)": d1(b, theta), "phi * b''(theta)": phi * d2(b, theta),
                 "simulated mean": sample.mean(), "simulated variance": sample.var()})
print(pd.DataFrame(rows).round(3).to_string(index=False))
```
<!--output-->
```text
           distribution  b'(theta)  phi * b''(theta)  simulated mean  simulated variance
    Normal(5, sigma²=4)        5.0              4.00           4.998               4.005
         Bernoulli(0.3)        0.3              0.21           0.300               0.210
             Poisson(3)        3.0              3.00           3.002               2.991
Gamma(mean 60, shape 4)       60.0            900.00          60.024             900.824
```

**Step 1: four customers, one parameter.** Four customers, three of whom bought again: $y=(1,0,1,1)$, logistic model with no variable. The exact solution is $\hat\beta=\log3\approx1.0986$. At each iteration, compute $\mu$, the weight $W=\mu(1-\mu)$, the working response $z=\eta+(y-\mu)/W$, then the weighted mean of $z$.

```python
y = np.array([1, 0, 1, 1])
beta = 0.0
for it in range(1, 6):
    eta = beta                      # model with no variable: eta = beta for everyone
    mu = 1 / (1 + np.exp(-eta))
    w = np.full(len(y), mu * (1 - mu))   # one weight per customer: (dmu/deta)² / V(mu) = mu(1-mu)
    z = eta + (y - mu) / w          # working response
    beta = np.sum(w * z) / np.sum(w)
    print(f"iteration {it}: mu = {mu:.4f}   W = {w[0]:.4f}   beta = {beta:.6f}")
print("exact value: log(3) =", round(np.log(3), 6))
```
<!--output-->
```text
iteration 1: mu = 0.5000   W = 0.2500   beta = 1.000000
iteration 2: mu = 0.7311   W = 0.1966   beta = 1.096339
iteration 3: mu = 0.7496   W = 0.1877   beta = 1.098611
iteration 4: mu = 0.7500   W = 0.1875   beta = 1.098612
iteration 5: mu = 0.7500   W = 0.1875   beta = 1.098612
exact value: log(3) = 1.098612
```

The first two values must be those of the book's calculation by hand (1.000 then 1.0963). Watch the number of correct decimals grow at each step.

**Step 2: the algorithm in general.** A family is described by its link, its inverse link, the derivative $d\mu/d\eta$ and its variance function. The first cell defines the families, the second the `irls` function.

```python
from scipy.special import expit

FAMILIES = {
    # link, inverse link, dmu/deta (as a function of eta), variance function V(mu), initial value of mu
    "binomial": dict(link=lambda m: np.log(m / (1 - m)), inverse=expit,
                     dmu_deta=lambda e: expit(e) * (1 - expit(e)), variance=lambda m: m * (1 - m),
                     init=lambda y: (y + 0.5) / 2),
    "poisson": dict(link=np.log, inverse=np.exp, dmu_deta=np.exp, variance=lambda m: m,
                    init=lambda y: y + 0.5),
    "gamma_log": dict(link=np.log, inverse=np.exp, dmu_deta=np.exp, variance=lambda m: m**2,
                      init=lambda y: y),
}
```
```python
def irls(X, y, family, tol=1e-10, max_iter=50):
    """Iteratively reweighted least squares. Returns the coefficients, their covariance matrix (phi = 1) and the details."""
    f = FAMILIES[family]
    mu = f["init"](y)
    eta = f["link"](mu)
    for it in range(1, max_iter + 1):
        w = f["dmu_deta"](eta) ** 2 / f["variance"](mu)          # weights W_i
        z = eta + (y - mu) / f["dmu_deta"](eta)                  # working response z_i
        XtW = X.T * w
        beta = np.linalg.solve(XtW @ X, XtW @ z)                 # weighted regression of z on X
        new_eta = X @ beta
        converged = np.max(np.abs(new_eta - eta)) < tol
        eta, mu = new_eta, f["inverse"](new_eta)
        if converged:
            break
    w = f["dmu_deta"](eta) ** 2 / f["variance"](mu)
    cov = np.linalg.inv((X.T * w) @ X)                           # (X'WX)^-1: covariance if phi = 1
    return dict(beta=beta, cov=cov, mu=mu, eta=eta, w=w, iterations=it)
```

**Step 3: two tests.** (1) The four customers: IRLS must find $\log 3$ again. (2) Poisson with no variable on the 2,000 customers: the solution must be $\log\bar y$.

```python
# Test 1: the four-customer example
ones = np.ones((4, 1))
r = irls(ones, y.astype(float), "binomial")
print("logistic, 4 customers: beta =", r["beta"].round(6), "in", r["iterations"], "iterations")

# Test 2: Poisson with no variable on the real data: the solution must be log(mean)
nb = customers["orders_per_year"].to_numpy(dtype=float)
r = irls(np.ones((len(nb), 1)), nb, "poisson")
print("Poisson, 2000 customers: beta =", r["beta"].round(6), "| log(mean) =", round(float(np.log(nb.mean())), 6), "| iterations:", r["iterations"])
```
<!--output-->
```text
logistic, 4 customers: beta = [1.098612] in 5 iterations
Poisson, 2000 customers: beta = [1.356608] | log(mean) = 1.356608 | iterations: 6
```

**Step 4: comparison with `statsmodels` on the repurchase model.** Build the matrix $X$ with `patsy`, as `statsmodels` does, then compare coefficients and standard errors.

```python
from patsy import dmatrices

formula = "repurchase_12m ~ welcome_offer + age + channel"
model = smf.glm(formula, customers, family=sm.families.Binomial()).fit()
Y, X = dmatrices(formula, customers, return_type="dataframe")
r = irls(X.to_numpy(), Y.to_numpy().ravel(), "binomial")
comparison = pd.DataFrame({
    "coef (our IRLS)": r["beta"], "coef (statsmodels)": model.params.to_numpy(),
    "se (our IRLS)": np.sqrt(np.diag(r["cov"])), "se (statsmodels)": model.bse.to_numpy(),
}, index=X.columns)
print(comparison.round(6).to_string())
print("iterations:", r["iterations"], "| largest gap on the coefficients:", f"{np.max(np.abs(r['beta'] - model.params.to_numpy())):.2e}")
```
<!--output-->
```text
                    coef (our IRLS)  coef (statsmodels)  se (our IRLS)  se (statsmodels)
Intercept                  0.588499            0.588499       0.185372          0.185372
channel[T.Social]         -0.462955           -0.462955       0.115509          0.115509
channel[T.Website]        -0.167719           -0.167719       0.119619          0.119619
welcome_offer              0.493258            0.493258       0.090953          0.090953
age                       -0.015498           -0.015498       0.004351          0.004351
iterations: 5 | largest gap on the coefficients: 3.13e-14
```

**Step 5: a property of the canonical link.** For logistic regression, $\sum_i(y_i-\hat p_i)\,x_{ij}=0$ for each column $x_j$, intercept included. Check it, then explain why the sum of the predicted probabilities equals the number of "yes" answers.

```python
residuals = customers["repurchase_12m"] - model.fittedvalues
print("sum of the residuals (y - p̂)             :", round(float(residuals.sum()), 8))
print("sum of the p̂ =", round(float(model.fittedvalues.sum()), 3), "| number of 1s observed =", int(customers["repurchase_12m"].sum()))
for col in ["welcome_offer", "age"]:
    print(f"sum of the residuals × {col:18s}:", round(float((residuals * customers[col]).sum()), 6))
```
<!--output-->
```text
sum of the residuals (y - p̂)             : 0.0
sum of the p̂ = 1019.0 | number of 1s observed = 1019
sum of the residuals × welcome_offer     : 0.0
sum of the residuals × age               : 0.0
```

### Application 2.2 — The welcome offer: from the crosstab to marginal effects

*Sections 2.2.1 to 2.2.7 of the book.* **Goal**: redo the repurchase study step by step: odds, odds ratio, full model, predicted probabilities, marginal effects, then the survey scores.

**Step 1: probability, odds, logit, and the effect of a coefficient on the probability.** Compute the table (probability, odds, logit) for a few values, then show that the same effect of $+0.5$ on the logit does not give the same gain in percentage points depending on the starting point.

```python
p = np.array([0.05, 0.10, 0.25, 0.50, 0.60, 0.75, 0.90, 0.95])
print(pd.DataFrame({"probability p": p, "odds p/(1-p)": p / (1 - p), "logit": np.log(p / (1 - p))}).round(3).to_string(index=False))
```
<!--output-->
```text
 probability p  odds p/(1-p)  logit
          0.05         0.053 -2.944
          0.10         0.111 -2.197
          0.25         0.333 -1.099
          0.50         1.000  0.000
          0.60         1.500  0.405
          0.75         3.000  1.099
          0.90         9.000  2.197
          0.95        19.000  2.944
```
```python
beta = 0.5                     # an effect of +0.5 on the logit: OR = exp(0.5) ≈ 1.65
p0 = np.array([0.02, 0.10, 0.30, 0.50, 0.70, 0.90, 0.98])
p1 = expit(np.log(p0 / (1 - p0)) + beta)
print("OR =", round(float(np.exp(beta)), 3))
print(pd.DataFrame({"p before": p0, "p after": p1, "gain (points)": 100 * (p1 - p0)}).round(3).to_string(index=False))
```
<!--output-->
```text
OR = 1.649
 p before  p after  gain (points)
     0.02    0.033          1.255
     0.10    0.155          5.483
     0.30    0.414         11.404
     0.50    0.622         12.246
     0.70    0.794          9.369
     0.90    0.937          3.686
     0.98    0.988          0.777
```

**Step 2: a single binary predictor.** Before fitting anything, everything can be computed by hand from the crosstab. Check that the coefficient of the offer is exactly the logarithm of the odds ratio (saturated model).

```python
crosstab = pd.crosstab(customers["welcome_offer"], customers["repurchase_12m"])
print(crosstab)
without, with_ = crosstab.loc[0], crosstab.loc[1]
p_without, p_with = without[1] / without.sum(), with_[1] / with_.sum()
odds_without, odds_with = without[1] / without[0], with_[1] / with_[0]
print()
print(f"without the offer: {p_without:.4f} bought again | odds = {odds_without:.4f} | logit = {np.log(odds_without):.4f}")
print(f"with the offer   : {p_with:.4f} bought again | odds = {odds_with:.4f} | logit = {np.log(odds_with):.4f}")
print(f"odds ratio (a*d)/(b*c) = {odds_with / odds_without:.4f} | log = {np.log(odds_with / odds_without):.4f}")
print(f"risk difference = {p_with - p_without:.4f} | relative risk = {p_with / p_without:.4f}")

m_offer = smf.glm("repurchase_12m ~ welcome_offer", customers, family=sm.families.Binomial()).fit()
print()
print(m_offer.params.round(4).to_string())
print("exp(coefficient of the offer) =", round(float(np.exp(m_offer.params["welcome_offer"])), 4))
```
<!--output-->
```text
repurchase_12m    0    1
welcome_offer           
0               544  441
1               437  578

without the offer: 0.4477 bought again | odds = 0.8107 | logit = -0.2099
with the offer   : 0.5695 bought again | odds = 1.3227 | logit = 0.2796
odds ratio (a*d)/(b*c) = 1.6316 | log = 0.4895
risk difference = 0.1217 | relative risk = 1.2719

Intercept       -0.2099
welcome_offer    0.4895
exp(coefficient of the offer) = 1.6316
```

**Step 3: the full model and its odds ratios.**

```python
model = smf.glm("repurchase_12m ~ welcome_offer + age + channel", customers, family=sm.families.Binomial()).fit()
print(model.summary().tables[1])
print()
print("log-likelihood:", round(model.llf, 2), "| deviance:", round(model.deviance, 2), "| AIC:", round(model.aic, 2), "| n =", int(model.nobs))
```
<!--output-->
```text
======================================================================================
                         coef    std err          z      P>|z|      [0.025      0.975]
--------------------------------------------------------------------------------------
Intercept              0.5885      0.185      3.175      0.001       0.225       0.952
channel[T.Social]     -0.4630      0.116     -4.008      0.000      -0.689      -0.237
channel[T.Website]    -0.1677      0.120     -1.402      0.161      -0.402       0.067
welcome_offer          0.4933      0.091      5.423      0.000       0.315       0.672
age                   -0.0155      0.004     -3.562      0.000      -0.024      -0.007
======================================================================================

log-likelihood: -1355.42 | deviance: 2710.83 | AIC: 2720.83 | n = 2000
```
```python
ci = model.conf_int()
ratios = pd.DataFrame({"OR": np.exp(model.params), "CI95 low": np.exp(ci[0]), "CI95 high": np.exp(ci[1]), "p-value": model.pvalues})
print(ratios.round(3).to_string())
print()
print("OR for +10 years of age:", round(float(np.exp(10 * model.params["age"])), 3))
```
<!--output-->
```text
                       OR  CI95 low  CI95 high  p-value
Intercept           1.801     1.253      2.590    0.001
channel[T.Social]   0.629     0.502      0.789    0.000
channel[T.Website]  0.846     0.669      1.069    0.161
welcome_offer       1.638     1.370      1.957    0.000
age                 0.985     0.976      0.993    0.000

OR for +10 years of age: 0.856
```

**Step 4: predicted probabilities for a profile, and average marginal effects.** For a 36-year-old customer who came through social media, predict the repurchase probability with and without the offer (then check your calculation with `expit`). Next compute the average marginal effect of the offer and of age, and compare with `get_margeff`.

```python
profile = pd.DataFrame({"welcome_offer": [0, 1], "age": [36, 36],
                        "channel": pd.Categorical(["Social", "Social"], categories=["Shop", "Social", "Website"])})
p_profile = model.predict(profile)
b = model.params
by_hand = expit(b["Intercept"] + b["channel[T.Social]"] + 36 * b["age"] + b["welcome_offer"] * np.array([0, 1]))
print("predicted probabilities (without, with the offer):", p_profile.round(4).to_numpy(), "| by hand:", by_hand.round(4))
print("gain in percentage points for this profile       :", round(100 * float(p_profile.iloc[1] - p_profile.iloc[0]), 2))
```
<!--output-->
```text
predicted probabilities (without, with the offer): [0.3936 0.5152] | by hand: [0.3936 0.5152]
gain in percentage points for this profile       : 12.17
```
```python
with_offer = customers.assign(welcome_offer=1)
without_offer = customers.assign(welcome_offer=0)
average_effect = (model.predict(with_offer) - model.predict(without_offer)).mean()
print(f"average marginal effect of the offer (model): {100 * average_effect:.2f} points")
print(f"raw difference in repurchase rates          : {100 * (p_with - p_without):.2f} points")

# average marginal effect of age: +1 year
age_effect = (model.predict(customers.assign(age=customers["age"] + 1)) - model.predict(customers)).mean()
print(f"average marginal effect of one more year    : {100 * age_effect:.3f} points  (that is, {100 * 10 * age_effect:.2f} points for 10 years)")

# check with the statsmodels function (Logit model)
logit = smf.logit("repurchase_12m ~ welcome_offer + age + channel", customers).fit(disp=0)
print()
print(logit.get_margeff(at="overall", dummy=True).summary_frame().round(4).to_string())
```
<!--output-->
```text
average marginal effect of the offer (model): 12.07 points
raw difference in repurchase rates          : 12.17 points
average marginal effect of one more year    : -0.376 points  (that is, -3.76 points for 10 years)

                     dy/dx  Std. Err.       z  Pr(>|z|)  Conf. Int. Low  Cont. Int. Hi.
channel[T.Social]  -0.1126     0.0277 -4.0625    0.0000         -0.1669         -0.0583
channel[T.Website] -0.0405     0.0287 -1.4108    0.1583         -0.0967          0.0158
welcome_offer       0.1207     0.0220  5.4768    0.0000          0.0775          0.1640
age                -0.0038     0.0010 -3.6063    0.0003         -0.0058         -0.0017
```

**Step 5: adding the survey scores (respondents only).** Compare the base model and the enriched model (AIC, odds ratios). The odds ratio of the offer changes between the two, even though the offer is assigned at random: this is **noncollapsibility**.

```python
m_base = smf.glm("repurchase_12m ~ welcome_offer + age + channel", respondents, family=sm.families.Binomial()).fit()
m_rich = smf.glm("repurchase_12m ~ welcome_offer + age + channel + product_score + service_score", respondents,
                 family=sm.families.Binomial()).fit()
ci = m_rich.conf_int()
print(pd.DataFrame({"coef": m_rich.params, "OR": np.exp(m_rich.params), "CI95 low": np.exp(ci[0]), "CI95 high": np.exp(ci[1]),
                    "p": m_rich.pvalues}).round(3).to_string())
print()
print("respondents:", int(m_rich.nobs), "| AIC of the base model:", round(m_base.aic, 1), "| AIC of the model with scores:", round(m_rich.aic, 1))
print("standard deviations of the scores:", respondents[["product_score", "service_score"]].std().round(2).to_dict())
print("OR of the offer, on these same respondents: without the scores =", round(float(np.exp(m_base.params["welcome_offer"])), 3), "| with the scores =", round(float(np.exp(m_rich.params["welcome_offer"])), 3))
```
<!--output-->
```text
                     coef     OR  CI95 low  CI95 high      p
Intercept          -3.626  0.027     0.010      0.069  0.000
channel[T.Social]  -0.474  0.622     0.458      0.845  0.002
channel[T.Website] -0.244  0.783     0.570      1.075  0.131
welcome_offer       0.607  1.834     1.442      2.334  0.000
age                -0.018  0.983     0.971      0.994  0.003
product_score       0.764  2.148     1.781      2.589  0.000
service_score       0.420  1.522     1.285      1.803  0.000

respondents: 1212 | AIC of the base model: 1652.3 | AIC of the model with scores: 1545.2
standard deviations of the scores: {'product_score': 0.69, 'service_score': 0.73}
OR of the offer, on these same respondents: without the scores = 1.749 | with the scores = 1.834
```

### Application 2.3 — Evaluating a classification model

*Sections 2.2.8 and 2.2.9 of the book.* **Goal**: confusion matrix, ROC curve, AUC computed in three ways, calibration, out-of-sample evaluation, and a case of perfect separation.

**Step 1: confusion matrix at several thresholds.**

```python
y = respondents["repurchase_12m"].to_numpy()
score = m_rich.fittedvalues.to_numpy()

def confusion(y, score, threshold):
    pred = (score >= threshold).astype(int)
    tp, fp = int(((pred == 1) & (y == 1)).sum()), int(((pred == 1) & (y == 0)).sum())
    fn, tn = int(((pred == 0) & (y == 1)).sum()), int(((pred == 0) & (y == 0)).sum())
    return tp, fp, fn, tn

for threshold in (0.5, 0.4, 0.6):
    tp, fp, fn, tn = confusion(y, score, threshold)
    print(f"threshold {threshold}: TP={tp} FP={fp} FN={fn} TN={tn} | accuracy={(tp + tn) / len(y):.3f} | "
          f"sensitivity={tp / (tp + fn):.3f} | specificity={tn / (tn + fp):.3f} | precision={tp / (tp + fp):.3f}")
```
<!--output-->
```text
threshold 0.5: TP=406 FP=228 FN=206 TN=372 | accuracy=0.642 | sensitivity=0.663 | specificity=0.620 | precision=0.640
threshold 0.4: TP=512 FP=353 FN=100 TN=247 | accuracy=0.626 | sensitivity=0.837 | specificity=0.412 | precision=0.592
threshold 0.6: TP=270 FP=112 FN=342 TN=488 | accuracy=0.625 | sensitivity=0.441 | specificity=0.813 | precision=0.707
```

**Step 2: the AUC in three ways** (comparison of pairs, area under the ROC curve, scikit-learn): the three values must agree.

```python
from sklearn.metrics import roc_auc_score

def auc_pairs(y, s):
    pos, neg = s[y == 1], s[y == 0]
    return (pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean()

# ROC curve "by hand": sort the customers by decreasing score and accumulate
order = np.argsort(-score)
y_sorted = y[order]
tpr = np.concatenate([[0], np.cumsum(y_sorted) / y.sum()])
fpr = np.concatenate([[0], np.cumsum(1 - y_sorted) / (1 - y).sum()])
auc_trapezoid = np.trapezoid(tpr, fpr)

print("AUC by comparing pairs     :", round(float(auc_pairs(y, score)), 4))
print("AUC as area under the curve:", round(float(auc_trapezoid), 4))
print("AUC from scikit-learn      :", round(float(roc_auc_score(y, score)), 4))
print("AUC of the base model (without the scores):", round(float(roc_auc_score(y, m_base.fittedvalues)), 4))
```
<!--output-->
```text
AUC by comparing pairs     : 0.6975
AUC as area under the curve: 0.6975
AUC from scikit-learn      : 0.6975
AUC of the base model (without the scores): 0.599
```

**Step 3: calibration.** Group the respondents by tenth of the score and compare the predicted probability with the observed frequency. The hidden cell that follows draws the ROC curve and the calibration plot (the book's figure).

```python
dec = pd.qcut(score, 10, labels=False)
calib = pd.DataFrame({"predicted p": score, "observed": y, "tenth": dec}).groupby("tenth").agg(
    p_predicted=("predicted p", "mean"), observed=("observed", "mean"), n=("observed", "size"))
print(calib.round(3).to_string())
```
<!--output-->
```text
       p_predicted  observed    n
tenth                            
0            0.212     0.287  122
1            0.308     0.207  121
2            0.377     0.397  121
3            0.433     0.421  121
4            0.485     0.537  121
5            0.537     0.479  121
6            0.582     0.595  121
7            0.635     0.628  121
8            0.698     0.661  121
9            0.783     0.836  122
```

**Step 4: evaluating out of sample.** Split 70% / 30%, fit on the first part, evaluate on the second. Repeat with other seeds: does the test AUC vary more than its gap with the training AUC?

```python
rng = np.random.default_rng(5)
idx = rng.permutation(len(respondents))
n_train = int(0.7 * len(respondents))
train, test = respondents.iloc[idx[:n_train]], respondents.iloc[idx[n_train:]]
m_train = smf.glm("repurchase_12m ~ welcome_offer + age + channel + product_score + service_score", train, family=sm.families.Binomial()).fit()
print("training AUC:", round(float(roc_auc_score(train["repurchase_12m"], m_train.fittedvalues)), 4), "(", len(train), "customers )")
print("test AUC    :", round(float(roc_auc_score(test["repurchase_12m"], m_train.predict(test))), 4), "(", len(test), "customers )")
```
<!--output-->
```text
training AUC: 0.6841 ( 848 customers )
test AUC    : 0.7193 ( 364 customers )
```

**Step 5: perfect separation.** Six customers: the first three did not buy again, the last three did. Read the warning and the value of the slope carefully.

```python
import warnings
x_sep = np.array([1.0, 2, 3, 4, 5, 6])
y_sep = np.array([0, 0, 0, 1, 1, 1])
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    try:
        res = sm.GLM(y_sep, sm.add_constant(x_sep), family=sm.families.Binomial()).fit()
        print("estimated slope:", round(float(res.params[1]), 1), "| standard error of the slope:", round(float(res.bse[1]), 1))
        print("predicted probabilities (rounded):", res.fittedvalues.round(3).tolist())
    except Exception as e:
        print(type(e).__name__, ":", e)
    for message in sorted({str(a.message) for a in caught}):
        print("WARNING:", message)
```
<!--output-->
```text
estimated slope: 41.2 | standard error of the slope: 25719.8
predicted probabilities (rounded): [0.0, 0.0, 0.0, 1.0, 1.0, 1.0]
WARNING: Perfect separation or prediction detected, parameter may not be identified
```

### Application 2.4 — Counts: Poisson, exposure, overdispersion

*Sections 2.3.1 to 2.3.3 of the book.* **Goal**: model the number of orders, see what happens when exposure is forgotten, measure overdispersion and correct for it.

**Step 1: a Poisson model with one categorical variable, then the full model.** The exponentials of the coefficients are rate ratios.

```python
means = customers.groupby("channel", observed=True)["orders_per_year"].mean()
m_channel = smf.glm("orders_per_year ~ channel", customers, family=sm.families.Poisson()).fit()
print("observed means by channel:", means.round(4).to_dict())
print("ratios of means / Shop:", (means / means["Shop"]).round(4).to_dict())
print("exp(Poisson coefficients):", np.exp(m_channel.params).round(4).to_dict())
print("exp(Intercept) = mean of the shop:", round(float(np.exp(m_channel.params["Intercept"])), 4))
```
<!--output-->
```text
observed means by channel: {'Shop': 4.1369, 'Social': 3.4645, 'Website': 4.1971}
ratios of means / Shop: {'Shop': 1.0, 'Social': 0.8375, 'Website': 1.0145}
exp(Poisson coefficients): {'Intercept': 4.1369, 'channel[T.Social]': 0.8375, 'channel[T.Website]': 1.0145}
exp(Intercept) = mean of the shop: 4.1369
```
```python
poisson = smf.glm("orders_per_year ~ age + channel + welcome_offer", customers, family=sm.families.Poisson()).fit()
ci = poisson.conf_int()
rr = pd.DataFrame({"coef": poisson.params, "RR": np.exp(poisson.params), "CI95 low": np.exp(ci[0]), "CI95 high": np.exp(ci[1]),
                   "p": poisson.pvalues})
print(rr.round(4).to_string())
```
<!--output-->
```text
                      coef      RR  CI95 low  CI95 high       p
Intercept           1.4637  4.3218    3.9509     4.7275  0.0000
channel[T.Social]  -0.1762  0.8385    0.7923     0.8873  0.0000
channel[T.Website]  0.0151  1.0152    0.9594     1.0742  0.6008
age                -0.0010  0.9990    0.9969     1.0011  0.3675
welcome_offer      -0.0189  0.9813    0.9385     1.0259  0.4051
```

**Step 2: exposure.** We simulate 1,500 customers observed for 3, 6, 9 or 12 months; long-standing customers subscribe to the newsletter more often; the true effect of the newsletter is to multiply the rate by 1.2. Compare the naive model, the model with the offset $\log(\text{months})$ and the model where $\log(\text{months})$ is a free variable.

```python
rng = np.random.default_rng(23)
n = 1500
months_obs = rng.choice([3, 6, 9, 12], size=n)
p_newsletter = pd.Series(months_obs).map({3: 0.15, 6: 0.30, 9: 0.45, 12: 0.65}).to_numpy()
newsletter = rng.binomial(1, p_newsletter)
monthly_rate = 0.4 * 1.2 ** newsletter                     # orders per month: true RR = 1.2
sim = pd.DataFrame({"months": months_obs, "newsletter": newsletter, "orders": rng.poisson(monthly_rate * months_obs)})

naive = smf.glm("orders ~ newsletter", sim, family=sm.families.Poisson()).fit()
with_offset = smf.glm("orders ~ newsletter", sim, family=sm.families.Poisson(), offset=np.log(sim["months"])).fit()
free = smf.glm("orders ~ newsletter + np.log(months)", sim, family=sm.families.Poisson()).fit()

print("share of customers who subscribe to the newsletter:", round(float(sim["newsletter"].mean()), 3))
print("mean exposure: without newsletter =", round(sim.loc[sim.newsletter == 0, "months"].mean(), 2), "months | with newsletter =", round(sim.loc[sim.newsletter == 1, "months"].mean(), 2), "months")
g = sim.groupby("newsletter").agg(orders=("orders", "sum"), customer_months=("months", "sum"))
g["rate per customer-month"] = g["orders"] / g["customer_months"]
print(g.round(4).to_string())
print()
print("true RR of the newsletter         : 1.2")
print("RR ignoring the length of time    :", round(float(np.exp(naive.params["newsletter"])), 3))
print("RR with the offset log(months)    :", round(float(np.exp(with_offset.params["newsletter"])), 3),
      "  CI95 [", ", ".join(str(round(float(v), 3)) for v in np.exp(with_offset.conf_int().loc["newsletter"])), "]")
print("RR with log(months) left free     :", round(float(np.exp(free.params["newsletter"])), 3),
      "| coefficient of log(months):", round(float(free.params["np.log(months)"]), 3), "(expected: 1)")
```
<!--output-->
```text
share of customers who subscribe to the newsletter: 0.381
mean exposure: without newsletter = 6.44 months | with newsletter = 9.05 months
            orders  customer_months  rate per customer-month
newsletter                                                  
0             2360             5979                   0.3947
1             2451             5166                   0.4744

true RR of the newsletter         : 1.2
RR ignoring the length of time    : 1.69
RR with the offset log(months)    : 1.202   CI95 [ 1.136, 1.272 ]
RR with log(months) left free     : 1.196 | coefficient of log(months): 1.017 (expected: 1)
```

**Step 3: measuring overdispersion**, with the ratio $X^2/\text{df}$ and the Cameron-Trivedi test.

```python
y = customers["orders_per_year"].to_numpy()
mu = poisson.fittedvalues.to_numpy()
print("Pearson X² =", round(poisson.pearson_chi2, 1), "| degrees of freedom =", int(poisson.df_resid), "| estimated phi =", round(poisson.pearson_chi2 / poisson.df_resid, 3))
print("deviance   =", round(poisson.deviance, 1), "| deviance / df =", round(poisson.deviance / poisson.df_resid, 3))

# Cameron and Trivedi test (1990): under Poisson, E[(y-mu)² - y] = 0; under "variance = mu + alpha mu²", E[(y-mu)² - y] = alpha mu²
aux = ((y - mu) ** 2 - y) / mu
reg = sm.OLS(aux, mu).fit()        # regression of ((y-mu)²-y)/mu on mu, without intercept: the slope estimates alpha
print("alpha estimated by Cameron-Trivedi:", round(float(reg.params[0]), 3), "| t =", round(float(reg.tvalues[0]), 2))
```
<!--output-->
```text
Pearson X² = 6774.2 | degrees of freedom = 1995 | estimated phi = 3.396
deviance   = 6293.0 | deviance / df = 3.154
alpha estimated by Cameron-Trivedi: 0.609 | t = 12.47
```

**Step 4: three remedies**: quasi-Poisson, robust standard errors, negative binomial. Along the way, check by simulation that the variance of the Poisson-Gamma mixture is indeed $\mu+\alpha\mu^2$.

```python
rng = np.random.default_rng(3)
mu0, alpha0, N = 4.0, 0.6, 400_000
lam = rng.gamma(shape=1 / alpha0, scale=mu0 * alpha0, size=N)       # Gamma with mean mu0 and variance alpha0 * mu0²
draws = rng.poisson(lam)
print(f"simulation: mean = {draws.mean():.3f} | variance = {draws.var():.3f}")
print(f"formula   : mean = {mu0:.3f} | variance = {mu0 + alpha0 * mu0**2:.3f}")
```
<!--output-->
```text
simulation: mean = 4.004 | variance = 13.640
formula   : mean = 4.000 | variance = 13.600
```
```python
formula = "orders_per_year ~ age + channel + welcome_offer"
quasi = smf.glm(formula, customers, family=sm.families.Poisson()).fit(scale="X2")
robust = smf.glm(formula, customers, family=sm.families.Poisson()).fit(cov_type="HC0")
nb = smf.negativebinomial(formula, customers).fit(disp=0)

comp = pd.DataFrame({
    "coef Poisson": poisson.params, "coef NB": nb.params[poisson.params.index],
    "se Poisson": poisson.bse, "se quasi-Poisson": quasi.bse, "se robust": robust.bse, "se NB": nb.bse[poisson.params.index],
})
print()
print(comp.round(4).to_string())
print()
print("ratio se quasi-Poisson / se Poisson:", round(float((quasi.bse / poisson.bse).mean()), 3), "| square root of phi =", round(float(np.sqrt(poisson.pearson_chi2 / poisson.df_resid)), 3))
print("alpha (negative binomial) =", round(float(nb.params["alpha"]), 3), "| CI95:", [round(float(v), 3) for v in nb.conf_int().loc["alpha"]])
lr = 2 * (nb.llf - poisson.llf)
log10_p = stats.norm.logsf(np.sqrt(lr)) / np.log(10)      # 0.5 × P(chi-squared with 1 df > lr) = P(N(0,1) > sqrt(lr)); on the log scale to avoid underflow
print(f"AIC Poisson = {poisson.aic:.1f} | AIC negative binomial = {nb.aic:.1f} | LR: 2(l_NB - l_Poisson) = {lr:.1f}, log10(p) = {log10_p:.0f}")
```
<!--output-->
```text

                    coef Poisson  coef NB  se Poisson  se quasi-Poisson  se robust   se NB
Intercept                 1.4637   1.4681      0.0458            0.0844     0.0837  0.0840
channel[T.Social]        -0.1762  -0.1765      0.0289            0.0532     0.0529  0.0520
channel[T.Website]        0.0151   0.0148      0.0288            0.0531     0.0529  0.0534
age                      -0.0010  -0.0011      0.0011            0.0020     0.0019  0.0020
welcome_offer            -0.0189  -0.0156      0.0227            0.0419     0.0419  0.0411

ratio se quasi-Poisson / se Poisson: 1.843 | square root of phi = 1.843
alpha (negative binomial) = 0.584 | CI95: [0.528, 0.639]
AIC Poisson = 11715.5 | AIC negative binomial = 9768.7 | LR: 2(l_NB - l_Poisson) = 1948.8, log10(p) = -425
```

**Step 5: which distribution describes the whole shape?** Compare the observed frequencies with those predicted by Poisson and by the negative binomial (the hidden cell produces the book's figure).

```python
values = np.arange(0, 16)
obs = np.array([(y == k).mean() for k in values])
mu_p = poisson.fittedvalues.to_numpy()
mu_nb = np.asarray(nb.predict())
a = float(nb.params["alpha"])
pred_p = np.array([stats.poisson.pmf(k, mu_p).mean() for k in values])
pred_nb = np.array([stats.nbinom.pmf(k, 1 / a, (1 / a) / ((1 / a) + mu_nb)).mean() for k in values])
print(pd.DataFrame({"observed": obs, "Poisson": pred_p, "negative binomial": pred_nb}, index=values).round(3).head(8).to_string())
print()
print("mean absolute gap to the observed frequencies: Poisson =", round(float(np.abs(obs - pred_p).mean()), 4), "| negative binomial =", round(float(np.abs(obs - pred_nb).mean()), 4))
```
<!--output-->
```text
   observed  Poisson  negative binomial
0     0.130    0.022              0.133
1     0.154    0.082              0.157
2     0.158    0.156              0.147
3     0.130    0.199              0.126
4     0.096    0.192              0.103
5     0.088    0.149              0.081
6     0.060    0.097              0.063
7     0.048    0.055              0.048

mean absolute gap to the observed frequencies: Poisson = 0.033 | negative binomial = 0.0035
```

### Application 2.5 — Amounts: Gamma regression versus regression on the logarithm

*Section 2.3.4 of the book.* **Goal**: fit a Gamma regression with a log link on the buyers, reproduce it with IRLS, then compare its predictions in dollars with those of a regression on $\log y$ (the median, not the mean).

```python
buyers = customers[customers["annual_spend"] > 0].copy()
print("buyers:", len(buyers), "out of", len(customers), "| mean spend = $" + str(round(buyers["annual_spend"].mean(), 1)), "| median = $" + str(round(buyers["annual_spend"].median(), 1)))

formula_s = "annual_spend ~ age + channel + welcome_offer"
gamma = smf.glm(formula_s, buyers, family=sm.families.Gamma(sm.families.links.Log())).fit(scale="X2")
print()
print(gamma.summary().tables[1])
phi = gamma.scale
print()
print("estimated dispersion phi =", round(phi, 3), "| implied coefficient of variation =", round(float(np.sqrt(phi)), 3))
```
<!--output-->
```text
buyers: 1740 out of 2000 | mean spend = $283.9 | median = $193.4

======================================================================================
                         coef    std err          z      P>|z|      [0.025      0.975]
--------------------------------------------------------------------------------------
Intercept              5.6086      0.098     57.234      0.000       5.417       5.801
channel[T.Social]     -0.4988      0.061     -8.181      0.000      -0.618      -0.379
channel[T.Website]    -0.1518      0.063     -2.425      0.015      -0.275      -0.029
age                    0.0075      0.002      3.295      0.001       0.003       0.012
welcome_offer         -0.0098      0.048     -0.203      0.839      -0.104       0.085
======================================================================================

estimated dispersion phi = 1.009 | implied coefficient of variation = 1.004
```

**Reproducing it with our IRLS** (Application 2.1): the dispersion $\phi$ is unknown, so estimate it by $X^2/(n-p)$ and multiply the covariance by $\hat\phi$.

```python
from patsy import dmatrices

Ys, Xs_ = dmatrices(formula_s, buyers, return_type="dataframe")
r = irls(Xs_.to_numpy(), Ys.to_numpy().ravel(), "gamma_log")
mu_s = r["mu"]
phi_hand = np.sum((Ys.to_numpy().ravel() - mu_s) ** 2 / mu_s**2) / (len(buyers) - Xs_.shape[1])
se_hand = np.sqrt(np.diag(r["cov"]) * phi_hand)
print(pd.DataFrame({"coef by hand": r["beta"], "coef statsmodels": gamma.params.to_numpy(), "se by hand": se_hand, "se statsmodels": gamma.bse.to_numpy()},
                   index=Xs_.columns).round(5).to_string())
print("phi (by hand) =", round(float(phi_hand), 4), "| phi (statsmodels) =", round(phi, 4), "| iterations:", r["iterations"])
```
<!--output-->
```text
                    coef by hand  coef statsmodels  se by hand  se statsmodels
Intercept                5.60858           5.60858     0.09799         0.09799
channel[T.Social]       -0.49879          -0.49879     0.06097         0.06097
channel[T.Website]      -0.15181          -0.15181     0.06260         0.06260
age                      0.00754           0.00754     0.00229         0.00229
welcome_offer           -0.00980          -0.00980     0.04819         0.04819
phi (by hand) = 1.0088 | phi (statsmodels) = 1.0088 | iterations: 11
```

**Gamma versus OLS on $\log y$**: the ratios of means are close, but the predictions in dollars are not. Try Duan's correction too.

```python
ols_log = smf.ols("np.log(annual_spend) ~ age + channel + welcome_offer", buyers).fit()
print(pd.DataFrame({"effect (Gamma, log)": gamma.params, "effect (OLS on log y)": ols_log.params}).round(4).to_string())
print()
y_s = buyers["annual_spend"]
naive_log = np.exp(ols_log.fittedvalues)
smearing = naive_log * np.mean(np.exp(ols_log.resid))                  # Duan's correction ("smearing")
print("observed mean spend                                        : $" + str(round(float(y_s.mean()), 1)))
print("mean of the Gamma predictions (log link)                   : $" + str(round(float(gamma.fittedvalues.mean()), 1)))
print("mean of the predictions exp(OLS on log y), uncorrected     : $" + str(round(float(naive_log.mean()), 1)))
print("same with Duan's correction                                : $" + str(round(float(smearing.mean()), 1)))
print()
by_channel = pd.DataFrame({"observed": y_s.groupby(buyers["channel"], observed=True).mean(),
                           "Gamma": gamma.fittedvalues.groupby(buyers["channel"], observed=True).mean(),
                           "exp(OLS log)": naive_log.groupby(buyers["channel"], observed=True).mean()})
print(by_channel.round(1).to_string())
```
<!--output-->
```text
                    effect (Gamma, log)  effect (OLS on log y)
Intercept                        5.6086                 5.1977
channel[T.Social]               -0.4988                -0.4608
channel[T.Website]              -0.1518                -0.1381
age                              0.0075                 0.0075
welcome_offer                   -0.0098                -0.0238

observed mean spend                                        : $283.9
mean of the Gamma predictions (log link)                   : $284.0
mean of the predictions exp(OLS on log y), uncorrected     : $189.9
same with Duan's correction                                : $283.1

         observed  Gamma  exp(OLS log)
channel                               
Shop        355.0  356.6         234.6
Social      216.8  217.0         148.2
Website     307.2  306.1         204.1
```

### Application 2.6 — Checking a model: deviance, residuals, calibration, influence

*Sections 2.4.1 to 2.4.6 of the book.* **Goal**: compute the deviance by hand, compare nested models, produce randomized quantile residuals, test the calibration, compare models by AIC/BIC and spot influential observations.

**Step 1: unit deviance, by hand.** Four customers with $y=(2,5,3,8)$ orders; compare with `statsmodels`, then do the same on the three models of the chapter.

```python
from scipy.special import xlogy

def unit_deviance(family, y, mu):
    """Unit deviance d(y, mu) for each observation (xlogy handles the convention 0 log 0 = 0)."""
    if family == "normal":
        return (y - mu) ** 2
    if family == "poisson":
        return 2 * (xlogy(y, y / mu) - (y - mu))
    if family == "bernoulli":
        return 2 * (xlogy(y, y / mu) + xlogy(1 - y, (1 - y) / (1 - mu)))
    if family == "gamma":
        return 2 * (-np.log(y / mu) + (y - mu) / mu)
```
```python
y4 = np.array([2.0, 5, 3, 8])
mu4 = np.full(4, y4.mean())
print("deviance by hand     :", round(float(unit_deviance("poisson", y4, mu4).sum()), 4))
print("Pearson X² by hand   :", round(float((((y4 - mu4) ** 2) / mu4).sum()), 4))
m4 = sm.GLM(y4, np.ones((4, 1)), family=sm.families.Poisson()).fit()
print("deviance statsmodels :", round(float(m4.deviance), 4), "| Pearson statsmodels:", round(float(m4.pearson_chi2), 4))
```
<!--output-->
```text
deviance by hand     : 4.5829
Pearson X² by hand   : 4.6667
deviance statsmodels : 4.5829 | Pearson statsmodels: 4.6667
```
```python
# The three models of sections 2.2 and 2.3, on the real data
customers = pd.read_csv("data/customers.csv")
customers["channel"] = pd.Categorical(customers["acquisition_channel"], categories=["Shop", "Social", "Website"])
logi = smf.glm("repurchase_12m ~ welcome_offer + age + channel", customers, family=sm.families.Binomial()).fit()
poi = smf.glm("orders_per_year ~ age + channel + welcome_offer", customers, family=sm.families.Poisson()).fit()
buyers = customers[customers["annual_spend"] > 0]
gam = smf.glm("annual_spend ~ age + channel + welcome_offer", buyers, family=sm.families.Gamma(sm.families.links.Log())).fit(scale="X2")

rows = []
for name, fam, res, y in [("logistic", "bernoulli", logi, customers["repurchase_12m"]), ("Poisson", "poisson", poi, customers["orders_per_year"]),
                          ("Gamma", "gamma", gam, buyers["annual_spend"])]:
    d_hand = unit_deviance(fam, y.to_numpy(float), res.fittedvalues.to_numpy()).sum()
    mu_null = np.full(len(y), y.mean())
    d_null = unit_deviance(fam, y.to_numpy(float), mu_null).sum()
    rows.append({"model": name, "deviance (by hand)": d_hand, "deviance (statsmodels)": res.deviance, "null deviance (by hand)": d_null,
                 "null deviance (statsmodels)": res.null_deviance, "share of deviance explained": 1 - d_hand / d_null})
print()
print(pd.DataFrame(rows).round(3).to_string(index=False))
```
<!--output-->
```text

   model  deviance (by hand)  deviance (statsmodels)  null deviance (by hand)  null deviance (statsmodels)  share of deviance explained
logistic            2710.830                2710.830                 2771.867                     2771.867                        0.022
 Poisson            6292.954                6292.954                 6357.639                     6357.639                        0.010
   Gamma            1389.349                1389.349                 1473.452                     1473.452                        0.057
```

**Step 2: likelihood ratio** between nested models (logistic, then the $F$ test for the Gamma regression).

```python
def lr_test(full, reduced, df):
    delta = reduced.deviance - full.deviance
    return delta, df, stats.chi2.sf(delta, df)

formula_f = "repurchase_12m ~ welcome_offer + age + channel"
full = smf.glm(formula_f, customers, family=sm.families.Binomial()).fit()
trials = [("channel (2 df)", "repurchase_12m ~ welcome_offer + age", 2),
          ("age (1 df)", "repurchase_12m ~ welcome_offer + channel", 1),
          ("welcome_offer (1 df)", "repurchase_12m ~ age + channel", 1)]
wald = full.wald_test_terms(scalar=True).table
rows = []
for name, f_reduced, df in trials:
    reduced = smf.glm(f_reduced, customers, family=sm.families.Binomial()).fit()
    delta, q, p_lr = lr_test(full, reduced, df)
    term = name.split(" ")[0]
    rows.append({"variable removed": name, "D reduced - D full": delta, "p (likelihood ratio)": p_lr,
                 "p (Wald)": wald.loc[term, "pvalue"]})
print(pd.DataFrame(rows).round(4).to_string(index=False))
print()
print("deviance of the full model:", round(full.deviance, 2), "| deviance without the offer:", round(smf.glm("repurchase_12m ~ age + channel", customers, family=sm.families.Binomial()).fit().deviance, 2))
```
<!--output-->
```text
    variable removed  D reduced - D full  p (likelihood ratio)  p (Wald)
      channel (2 df)             17.7355                0.0001    0.0001
          age (1 df)             12.7919                0.0003    0.0004
welcome_offer (1 df)             29.6401                0.0000    0.0000

deviance of the full model: 2710.83 | deviance without the offer: 2740.47
```
```python
f_gamma = "annual_spend ~ age + channel + welcome_offer"
g_full = smf.glm(f_gamma, buyers, family=sm.families.Gamma(sm.families.links.Log())).fit(scale="X2")
phi_g = g_full.scale
for name, f_reduced, df in [("channel (2 df)", "annual_spend ~ age + welcome_offer", 2), ("welcome_offer (1 df)", "annual_spend ~ age + channel", 1)]:
    g_reduced = smf.glm(f_reduced, buyers, family=sm.families.Gamma(sm.families.links.Log())).fit(scale="X2")
    F = (g_reduced.deviance - g_full.deviance) / df / phi_g
    print(f"{name:21s}: F = {F:7.2f} on ({df}, {int(g_full.df_resid)}) df | p = {stats.f.sf(F, df, g_full.df_resid):.2e}")
```
<!--output-->
```text
channel (2 df)       : F =   37.09 on (2, 1735) df | p = 1.69e-16
welcome_offer (1 df) : F =    0.04 on (1, 1735) df | p = 8.39e-01
```

**Step 3: Pearson and deviance residuals** of the Poisson model: their standard deviation should be close to 1 if the model were correct.

```python
r_p = poi.resid_pearson.to_numpy()
r_d = poi.resid_deviance.to_numpy()
print("Poisson: sum of squares of the Pearson residuals  =", round(float((r_p ** 2).sum()), 1), "| X² =", round(poi.pearson_chi2, 1))
print("Poisson: sum of squares of the deviance residuals =", round(float((r_d ** 2).sum()), 1), "| D  =", round(poi.deviance, 1))
print("Pearson residuals: mean =", round(float(r_p.mean()), 3), "| standard deviation =", round(float(r_p.std()), 3), "(expected: about 1 if the model is correct)")
print("share of |Pearson residuals| > 2:", round(float((np.abs(r_p) > 2).mean()), 3), "(expected for a normal distribution: about 0.046)")
```
<!--output-->
```text
Poisson: sum of squares of the Pearson residuals  = 6774.2 | X² = 6774.2
Poisson: sum of squares of the deviance residuals = 6293.0 | D  = 6293.0
Pearson residuals: mean = -0.0 | standard deviation = 1.84 (expected: about 1 if the model is correct)
share of |Pearson residuals| > 2: 0.175 (expected for a normal distribution: about 0.046)
```

**Step 4: randomized quantile residuals** (Dunn and Smyth) for four models. For the logistic regression, compare with the model with no variable: what do you notice?

```python
rng = np.random.default_rng(44)

def quantile_residuals(u_low, u_high):
    u = rng.uniform(u_low, u_high)
    return stats.norm.ppf(np.clip(u, 1e-12, 1 - 1e-12))

y_b = customers["repurchase_12m"].to_numpy()
p_b = logi.fittedvalues.to_numpy()
rq_logi = quantile_residuals(np.where(y_b == 1, 1 - p_b, 0.0), np.where(y_b == 1, 1.0, 1 - p_b))
```

**Negative binomial and Gamma**: their quantile residuals are computed with the cumulative distribution function specific to each model.

```python
y_c = customers["orders_per_year"].to_numpy()
mu_p = poi.fittedvalues.to_numpy()
rq_poi = quantile_residuals(stats.poisson.cdf(y_c - 1, mu_p), stats.poisson.cdf(y_c, mu_p))

nbm = smf.negativebinomial("orders_per_year ~ age + channel + welcome_offer", customers).fit(disp=0)
a_nb, mu_nb = float(nbm.params["alpha"]), np.asarray(nbm.predict())
n_nb, p_nb = 1 / a_nb, (1 / a_nb) / ((1 / a_nb) + mu_nb)
rq_nb = quantile_residuals(stats.nbinom.cdf(y_c - 1, n_nb, p_nb), stats.nbinom.cdf(y_c, n_nb, p_nb))
```

**Summary**: the model with no variable is the point of comparison for the logistic regression; summarize the mean, the standard deviation, the share of $|r|>2$ and the Kolmogorov-Smirnov test.

```python
y_g = buyers["annual_spend"].to_numpy()
mu_g = gam.fittedvalues.to_numpy()
u_g = stats.gamma.cdf(y_g, a=1 / gam.scale, scale=mu_g * gam.scale)
rq_gam = stats.norm.ppf(np.clip(u_g, 1e-12, 1 - 1e-12))

# Even the model with NO variable (constant probability) gives "perfect" quantile residuals for a 0/1
p_null = np.full(len(y_b), y_b.mean())
rq_null = quantile_residuals(np.where(y_b == 1, 1 - p_null, 0.0), np.where(y_b == 1, 1.0, 1 - p_null))

summary = []
for name, r in [("logistic", rq_logi), ("logistic with no variable", rq_null), ("Poisson", rq_poi), ("negative binomial", rq_nb), ("Gamma", rq_gam)]:
    summary.append({"model": name, "mean": r.mean(), "std dev": r.std(), "share of |r| > 2": (np.abs(r) > 2).mean(),
                    "p (Kolmogorov-Smirnov)": stats.kstest(r, "norm").pvalue})
print(pd.DataFrame(summary).round(3).to_string(index=False))
```
<!--output-->
```text
                    model   mean  std dev  share of |r| > 2  p (Kolmogorov-Smirnov)
                 logistic  0.010    1.009             0.048                   0.896
logistic with no variable -0.020    1.008             0.040                   0.257
                  Poisson -0.148    1.675             0.228                   0.000
        negative binomial  0.004    0.991             0.045                   0.849
                    Gamma  0.087    0.833             0.023                   0.000
```

**Step 5: dispersion and calibration.** The ratio $X^2/\text{df}$ for the negative binomial, then the Hosmer-Lemeshow test (on the repurchase model, then on browsing sessions where the effect of the duration is hump-shaped).

```python
x2_nb = np.sum((y_c - mu_nb) ** 2 / (mu_nb + a_nb * mu_nb ** 2))
df_nb = len(y_c) - len(nbm.params) + 1          # the alpha parameter is left out of the count of coefficients
print("Poisson          : X²/df =", round(poi.pearson_chi2 / poi.df_resid, 3))
print("negative binomial: X²/df =", round(float(x2_nb / df_nb), 3))
```
<!--output-->
```text
Poisson          : X²/df = 3.396
negative binomial: X²/df = 1.044
```
```python
def hosmer_lemeshow(y, p, g=10):
    classes = pd.qcut(p, g, labels=False, duplicates="drop")
    d = pd.DataFrame({"y": y, "p": p, "k": classes}).groupby("k").agg(O=("y", "sum"), E=("p", "sum"), n=("y", "size"))
    d["pbar"] = d["E"] / d["n"]
    hl = (((d["O"] - d["E"]) ** 2) / (d["E"] * (1 - d["pbar"]))).sum()
    df = len(d) - 2
    return hl, df, stats.chi2.sf(hl, df), d

hl, df, p_hl, tab = hosmer_lemeshow(customers["repurchase_12m"].to_numpy(), logi.fittedvalues.to_numpy())
print(f"repurchase model: HL = {hl:.2f} on {df} df, p = {p_hl:.3f}")

# A misspecified model: browsing sessions (simulated), hump-shaped effect of the duration but a model that is linear on the logit
sessions = pd.read_csv("data/ch02-sessions.csv")
linear = smf.glm("purchase ~ duration_min", sessions, family=sm.families.Binomial()).fit()
hump = smf.glm("purchase ~ duration_min + I(duration_min**2)", sessions, family=sm.families.Binomial()).fit()
for name, res in [("linear on the logit", linear), ("with quadratic term", hump)]:
    hl_s, df_s, p_s, _ = hosmer_lemeshow(sessions["purchase"].to_numpy(), res.fittedvalues.to_numpy())
    print(f"sessions, {name:20s}: HL = {hl_s:6.2f} on {df_s} df, p = {p_s:.4f} | AIC = {res.aic:.1f}")
```
<!--output-->
```text
repurchase model: HL = 6.15 on 8 df, p = 0.631
sessions, linear on the logit : HL = 243.18 on 8 df, p = 0.0000 | AIC = 1960.3
sessions, with quadratic term : HL =  54.33 on 8 df, p = 0.0000 | AIC = 1787.7
```

**Step 6: binned residuals.** In each duration bin, compare the observed frequency with the probabilities of the linear model and of the quadratic model. (The hidden cell produces the figure.)

```python
bins = pd.cut(sessions["duration_min"], bins=[0, 3, 5, 7, 9, 11, 13, 15, 18, 22, 40])
g = sessions.assign(p_lin=linear.fittedvalues, p_hump=hump.fittedvalues, bin=bins).groupby("bin", observed=True).agg(
    duration=("duration_min", "mean"), observed=("purchase", "mean"), p_linear=("p_lin", "mean"), p_hump=("p_hump", "mean"), n=("purchase", "size"))
print(g.round(3).to_string())
```
<!--output-->
```text
          duration  observed  p_linear  p_hump    n
bin                                                
(0, 3]       2.265     0.189     0.630   0.174   37
(3, 5]       4.240     0.333     0.584   0.343  114
(5, 7]       6.113     0.381     0.539   0.489  231
(7, 9]       8.100     0.650     0.490   0.581  240
(9, 11]     10.051     0.740     0.443   0.600  223
(11, 13]    11.930     0.566     0.398   0.553  182
(13, 15]    14.071     0.320     0.350   0.422  147
(15, 18]    16.367     0.140     0.301   0.226  171
(18, 22]    19.996     0.079     0.232   0.037  101
(22, 40]    26.831     0.019     0.139   0.001   54
```

**Step 7: AIC and BIC, influential observations.** Five repurchase models, from "no variable" to "with interactions": do the two criteria choose the same one? Then the leverage and Cook's distance of the logistic model.

```python
formulas = {
    "no variable": "repurchase_12m ~ 1",
    "+ offer": "repurchase_12m ~ welcome_offer",
    "+ offer + age": "repurchase_12m ~ welcome_offer + age",
    "+ offer + age + channel": "repurchase_12m ~ welcome_offer + age + channel",
    "+ offer × channel (interactions)": "repurchase_12m ~ welcome_offer * channel + age",
}
rows = []
fits = {}
for name, f in formulas.items():
    r = smf.glm(f, customers, family=sm.families.Binomial()).fit()
    fits[name] = r
    rows.append({"model": name, "parameters": len(r.params), "deviance": r.deviance, "AIC": r.aic, "BIC": r.bic_llf})
res = pd.DataFrame(rows)
res["ΔAIC"] = res["AIC"] - res["AIC"].min()
res["ΔBIC"] = res["BIC"] - res["BIC"].min()
print(res.round(1).to_string(index=False))
delta_inter = fits["+ offer + age + channel"].deviance - fits["+ offer × channel (interactions)"].deviance
print(f"\nlikelihood ratio test for the 2 interactions: difference in deviance = {delta_inter:.2f}, p = {stats.chi2.sf(delta_inter, 2):.3f}")
```
<!--output-->
```text
                           model  parameters  deviance    AIC    BIC  ΔAIC  ΔBIC
                     no variable           1    2771.9 2773.9 2779.5  57.8  30.6
                         + offer           2    2742.1 2746.1 2757.3  30.1   8.5
                   + offer + age           3    2728.6 2734.6 2751.4  18.5   2.5
         + offer + age + channel           5    2710.8 2720.8 2748.8   4.8   0.0
+ offer × channel (interactions)           7    2702.1 2716.1 2755.3   0.0   6.4

likelihood ratio test for the 2 interactions: difference in deviance = 8.77, p = 0.012
```
```python
infl = logi.get_influence()
leverage = infl.hat_matrix_diag
cook = infl.cooks_distance[0]
print("mean leverage =", round(float(leverage.mean()), 4), "(= p/n =", round(5 / len(customers), 4), ") | maximum leverage =", round(float(leverage.max()), 4))
print("maximum Cook's distance =", round(float(cook.max()), 4), "| usual threshold 4/n =", round(4 / len(customers), 4), "| customers above the threshold:", int((cook > 4 / len(customers)).sum()))
worst = customers.loc[int(np.argmax(cook)), ["age", "acquisition_channel", "welcome_offer", "repurchase_12m"]]
print("most influential customer:", worst.to_dict())
print("predicted repurchase probability for this customer:", round(float(logi.fittedvalues.iloc[int(np.argmax(cook))]), 3))
```
<!--output-->
```text
mean leverage = 0.0025 (= p/n = 0.0025 ) | maximum leverage = 0.0076
maximum Cook's distance = 0.0023 | usual threshold 4/n = 0.002 | customers above the threshold: 3
most influential customer: {'age': 68, 'acquisition_channel': 'Shop', 'welcome_offer': 0, 'repurchase_12m': 1}
predicted repurchase probability for this customer: 0.386
```

### Application 2.7 — A GAM for the duration of the sessions

*Section 2.5 of the book.* **Goal**: understand a function basis (the "hat" basis by hand), compare splines with 3, 6 and 15 functions, penalize the curvature, then pass the calibration test.

**Step 1: a "hat" basis, by hand.** Four knots, four coefficients: compute $f(5)$, $f(10)$, $f(14)$, $f(25)$.

```python
knots = np.array([0.0, 10.0, 20.0, 30.0])
def hat(x, k):
    return np.maximum(0.0, 1 - np.abs(x - knots[k]) / 10)

gamma = np.array([-1.8, 1.0, -1.2, -2.8])
for x in (5.0, 10.0, 14.0, 25.0):
    weights = [round(float(hat(x, k)), 2) for k in range(4)]
    f = sum(gamma[k] * hat(x, k) for k in range(4))
    print(f"x = {x:4.1f}: weights of the 4 basis functions = {weights} -> f(x) = {f:.3f}")
```
<!--output-->
```text
x =  5.0: weights of the 4 basis functions = [0.5, 0.5, 0.0, 0.0] -> f(x) = -0.400
x = 10.0: weights of the 4 basis functions = [0.0, 1.0, 0.0, 0.0] -> f(x) = 1.000
x = 14.0: weights of the 4 basis functions = [0.0, 0.6, 0.4, 0.0] -> f(x) = 0.120
x = 25.0: weights of the 4 basis functions = [0.0, 0.0, 0.5, 0.5] -> f(x) = -2.000
```

**Step 2: unpenalized splines** of increasing flexibility, compared with the truth (known, because the sessions are simulated).

```python
sessions = pd.read_csv("data/ch02-sessions.csv")
def true_p(d):
    return expit(-1.8 + 3 * np.exp(-((d - 10) / 5) ** 2) - 0.04 * d)

grid = np.linspace(1, 35, 200)
p_true_obs = true_p(sessions["duration_min"].to_numpy())             # true probability of each session
rmse = lambda p_hat: float(np.sqrt(np.mean((p_hat - p_true_obs) ** 2)))

models = {
    "linear": "purchase ~ duration_min",
    "quadratic": "purchase ~ duration_min + I(duration_min**2)",
    "spline, 3 basis functions": "purchase ~ bs(duration_min, df=3, lower_bound=0, upper_bound=40)",
    "spline, 6 basis functions": "purchase ~ bs(duration_min, df=6, lower_bound=0, upper_bound=40)",
    "spline, 15 basis functions": "purchase ~ bs(duration_min, df=15, lower_bound=0, upper_bound=40)",
}
curves, rows = {}, []
for name, f in models.items():
    r = smf.glm(f, sessions, family=sm.families.Binomial()).fit()
    curves[name] = r.predict(pd.DataFrame({"duration_min": grid})).to_numpy()
    rows.append({"model": name, "parameters": len(r.params), "AIC": r.aic, "root mean squared error vs truth": rmse(r.fittedvalues.to_numpy())})
print(pd.DataFrame(rows).round(4).to_string(index=False))
```
<!--output-->
```text
                     model  parameters       AIC  root mean squared error vs truth
                    linear           2 1960.2911                            0.1962
                 quadratic           3 1787.7267                            0.0776
 spline, 3 basis functions           4 1739.8372                            0.0630
 spline, 6 basis functions           7 1703.4622                            0.0306
spline, 15 basis functions          16 1708.0771                            0.0491
```

**Step 3: penalizing the curvature.** Take 12 basis functions and sweep the smoothing parameter $\lambda$ (`alpha`), keeping the lowest AIC. Watch how the effective degrees of freedom shrink as $\lambda$ increases.

```python
from statsmodels.gam.api import GLMGam, BSplines

basis = BSplines(sessions[["duration_min"]], df=[12], degree=[3])      # 12 basis functions: generous, the penalty will sort them out
y_s = sessions["purchase"].to_numpy()
X0 = np.ones((len(sessions), 1))                                       # intercept only: everything else is in the smooth term

rows, fits = [], {}
for alpha in [0.01, 0.1, 1, 10, 30, 100, 1000, 10000]:
    res = GLMGam(y_s, exog=X0, smoother=basis, alpha=alpha, family=sm.families.Binomial()).fit()
    fits[alpha] = res
    rows.append({"alpha (lambda)": alpha, "edf of the smooth": res.edf.sum() - 1, "AIC": res.aic,
                 "root mean squared error vs truth": rmse(res.fittedvalues)})
tab_alpha = pd.DataFrame(rows)
print(tab_alpha.round(4).to_string(index=False))
alpha_opt = float(tab_alpha.loc[tab_alpha["AIC"].idxmin(), "alpha (lambda)"])
gam = fits[alpha_opt]
print("\nalpha selected (lowest AIC):", alpha_opt, "| edf of the smooth =", round(float(gam.edf.sum() - 1), 2))
```
<!--output-->
```text
 alpha (lambda)  edf of the smooth       AIC  root mean squared error vs truth
           0.01            10.9622 1709.0463                            0.0347
           0.10            10.6634 1708.4685                            0.0343
           1.00             9.2056 1705.9029                            0.0325
          10.00             6.5311 1702.7064                            0.0269
          30.00             5.1937 1704.1220                            0.0264
         100.00             3.8272 1711.9038                            0.0380
        1000.00             1.9769 1773.7390                            0.0995
       10000.00             1.2678 1900.7931                            0.1715

alpha selected (lowest AIC): 10.0 | edf of the smooth = 6.53
```

**Step 4: does the GAM pass the Hosmer-Lemeshow test?** (The `hosmer_lemeshow` function is defined in Application 2.6.) The hidden cell produces the book's figure.

```python
for name, p in [("linear", smf.glm("purchase ~ duration_min", sessions, family=sm.families.Binomial()).fit().fittedvalues.to_numpy()),
                ("quadratic", smf.glm("purchase ~ duration_min + I(duration_min**2)", sessions, family=sm.families.Binomial()).fit().fittedvalues.to_numpy()),
                ("penalized GAM", gam.fittedvalues)]:
    hl, df, p_val, _ = hosmer_lemeshow(y_s, p)
    print(f"{name:14s}: HL = {hl:7.2f} on {df} df, p = {p_val:.4f}")
```
<!--output-->
```text
linear        : HL =  243.18 on 8 df, p = 0.0000
quadratic     : HL =   54.33 on 8 df, p = 0.0000
penalized GAM : HL =    6.29 on 8 df, p = 0.6146
```

**Step 5: with R and `mgcv`.** The reference package chooses $\lambda$ by REML and gives confidence intervals.

```r
suppressPackageStartupMessages(library(mgcv))
sessions <- read.csv("data/ch02-sessions.csv")
m <- gam(purchase ~ s(duration_min), family = binomial, data = sessions, method = "REML")
print(summary(m))
```
<!--output-->
```text

Family: binomial 
Link function: logit 

Formula:
purchase ~ s(duration_min)

Parametric coefficients:
            Estimate Std. Error z value Pr(>|z|)    
(Intercept)  -0.4779     0.0696  -6.867 6.58e-12 ***
---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

Approximate significance of smooth terms:
                edf Ref.df Chi.sq p-value    
s(duration_min) 6.5  7.429  243.6  <2e-16 ***
---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

R-sq.(adj) =  0.211   Deviance explained = 17.5%
-REML = 858.59  Scale est. = 1         n = 1500
```

**Step 6: testing whether the effect of age is linear** in the repurchase model: compare the linear model with the `s(age)` model.

```r
library(mgcv)
customers <- read.csv("data/customers.csv")
customers$channel <- factor(customers$acquisition_channel, levels = c("Shop", "Social", "Website"))
linear <- gam(repurchase_12m ~ welcome_offer + channel + age, family = binomial, data = customers, method = "REML")
smooth <- gam(repurchase_12m ~ welcome_offer + channel + s(age), family = binomial, data = customers, method = "REML")
print(round(summary(smooth)$s.table, 3))
print(anova(linear, smooth, test = "Chisq"))
print(AIC(linear, smooth))
```
<!--output-->
```text
         edf Ref.df Chi.sq p-value
s(age) 1.579  1.971  13.87   0.001
Analysis of Deviance Table

Model 1: repurchase_12m ~ welcome_offer + channel + age
Model 2: repurchase_12m ~ welcome_offer + channel + s(age)
  Resid. Df Resid. Dev    Df Deviance Pr(>Chi)
1    1995.0     2710.8                        
2    1993.6     2709.4 1.364   1.4133   0.3311
             df     AIC
linear 5.000000 2720.83
smooth 5.971442 2721.36
```

### Application 2.8 — Excess zeros, Tweedie and the two-part model

*Section 2.6 of the book.* **Goal**: simulate a ZIP, see that our counts have no excess zeros but do have overdispersion, look at a case where the inflation is real, estimate the Tweedie power and compare Tweedie with the two-part model.

**Step 1: a simulated ZIP.** Compare the probability of zero, the mean and the variance with the theory.

```python
rng = np.random.default_rng(26)
pi, mu = 0.2, 3.0
active = rng.random(400_000) >= pi
y = np.where(active, rng.poisson(mu, 400_000), 0)
print(f"simulated ZIP  : P(0) = {np.mean(y == 0):.4f} | mean = {y.mean():.3f} | variance = {y.var():.3f} | variance / mean = {y.var() / y.mean():.3f}")
print(f"theoretical ZIP: P(0) = {pi + (1 - pi) * np.exp(-mu):.4f} | mean = {(1 - pi) * mu:.3f} | variance = {(1 - pi) * mu * (1 + pi * mu):.3f} | variance / mean = {1 + pi * mu:.3f}")
print(f"Poisson(3)     : P(0) = {np.exp(-mu):.4f}")
```
<!--output-->
```text
simulated ZIP  : P(0) = 0.2407 | mean = 2.398 | variance = 3.836 | variance / mean = 1.600
theoretical ZIP: P(0) = 0.2398 | mean = 2.400 | variance = 3.840 | variance / mean = 1.600
Poisson(3)     : P(0) = 0.0498
```

**Step 2: do our counts have too many zeros?** Poisson, ZIP, negative binomial, ZINB.

```python
customers = pd.read_csv("data/customers.csv")
customers["channel"] = pd.Categorical(customers["acquisition_channel"], categories=["Shop", "Social", "Website"])
X = sm.add_constant(pd.get_dummies(customers[["age", "channel"]], drop_first=True, dtype=float))
y_c = customers["orders_per_year"]
infl = np.ones((len(customers), 1))

poi = sm.Poisson(y_c, X).fit(disp=0)
zip_ = sm.ZeroInflatedPoisson(y_c, X, exog_infl=infl).fit(disp=0, maxiter=300)
nb = sm.NegativeBinomial(y_c, X).fit(disp=0)
zinb = sm.ZeroInflatedNegativeBinomialP(y_c, X, exog_infl=infl, p=2).fit(disp=0, maxiter=500)

rows = []
for name, r in [("Poisson", poi), ("ZIP", zip_), ("negative binomial", nb), ("ZINB", zinb)]:
    pi_hat = float(expit(r.params["inflate_const"])) if "inflate_const" in r.params.index else 0.0
    rows.append({"model": name, "parameters": len(r.params), "log-likelihood": r.llf, "AIC": r.aic, "estimated pi": pi_hat})
print(pd.DataFrame(rows).round(4).to_string(index=False))
print()
print("observed share of zeros:", round(float((y_c == 0).mean()), 4))
print("alpha (NB) =", round(float(nb.params["alpha"]), 3), "| alpha (ZINB) =", round(float(zinb.params["alpha"]), 3))
```
<!--output-->
```text
            model  parameters  log-likelihood        AIC  estimated pi
          Poisson           4      -5853.0778 11714.1557        0.0000
              ZIP           5      -5536.1403 11082.2806        0.1181
negative binomial           5      -4878.4227  9766.8453        0.0000
             ZINB           6      -4878.4227  9768.8453        0.0000

observed share of zeros: 0.13
alpha (NB) = 0.584 | alpha (ZINB) = 0.584
```

**Step 3: a case where the inflation is real**: 25% of dormant accounts.

```python
rng = np.random.default_rng(27)
n = 1500
x = rng.normal(size=n)
dormant = rng.random(n) < 0.25
y_sim = np.where(dormant, 0, rng.poisson(np.exp(0.9 + 0.4 * x)))
Xs = sm.add_constant(pd.DataFrame({"x": x}))
inf1 = np.ones((n, 1))

poi_s = sm.Poisson(y_sim, Xs).fit(disp=0)
nb_s = sm.NegativeBinomial(y_sim, Xs).fit(disp=0)
zip_s = sm.ZeroInflatedPoisson(y_sim, Xs, exog_infl=inf1).fit(disp=0, maxiter=300)

print("observed share of zeros:", round(float((y_sim == 0).mean()), 3), "| simulated share of dormant accounts:", round(float(dormant.mean()), 3))
for name, r in [("Poisson", poi_s), ("negative binomial", nb_s), ("ZIP", zip_s)]:
    print(f"{name:18s}: AIC = {r.aic:8.1f}")
print()
print("ZIP: estimated pi =", round(float(expit(zip_s.params["inflate_const"])), 3), "| proportion of dormant accounts actually simulated:", round(float(dormant.mean()), 3), "(programmed probability: 0.25)")
print("ZIP: count coefficients (const, x) =", zip_s.params[["const", "x"]].round(3).to_numpy(), "(true: 0.9, 0.4)")
print("negative binomial: coefficients (const, x) =", nb_s.params[["const", "x"]].round(3).to_numpy(), "| alpha =", round(float(nb_s.params["alpha"]), 3))
```
<!--output-->
```text
observed share of zeros: 0.316 | simulated share of dormant accounts: 0.23
Poisson           : AIC =   5786.0
negative binomial : AIC =   5505.3
ZIP               : AIC =   5292.1

ZIP: estimated pi = 0.233 | proportion of dormant accounts actually simulated: 0.23 (programmed probability: 0.25)
ZIP: count coefficients (const, x) = [0.871 0.418] (true: 0.9, 0.4)
negative binomial: coefficients (const, x) = [0.606 0.407] | alpha = 0.448
```

**Step 4: the Tweedie distribution.** Check by simulation the probability of zero, the mean and the variance for two values of $\mu$.

```python
rng = np.random.default_rng(28)
p_tw, phi_tw, N = 1.5, 20.0, 400_000
rows = []
for mu_tw in (50.0, 200.0):
    lam = mu_tw ** (2 - p_tw) / (phi_tw * (2 - p_tw))
    alpha = (2 - p_tw) / (p_tw - 1)
    theta = phi_tw * (p_tw - 1) * mu_tw ** (p_tw - 1)
    n_orders = rng.poisson(lam, N)
    y_tw = np.where(n_orders > 0, rng.gamma(np.maximum(n_orders, 1) * alpha, theta), 0.0)
    rows.append({"mean mu": mu_tw, "lambda": lam, "shape alpha": alpha, "scale theta": theta,
                 "simulated P(0)": np.mean(y_tw == 0), "P(0) = exp(-lambda)": np.exp(-lam),
                 "simulated mean": y_tw.mean(), "simulated variance": y_tw.var(), "phi * mu^p": phi_tw * mu_tw ** p_tw})
print(pd.DataFrame(rows).round(3).T.to_string(header=False))
```
<!--output-->
```text
mean mu                50.000    200.000
lambda                  0.707      1.414
shape alpha             1.000      1.000
scale theta            70.711    141.421
simulated P(0)          0.492      0.243
P(0) = exp(-lambda)     0.493      0.243
simulated mean         49.984    200.039
simulated variance   7048.066  56394.773
phi * mu^p           7071.068  56568.542
```

**Step 5: estimating the power $p$ with R (`mgcv`).**

```r
suppressPackageStartupMessages(library(mgcv))
customers <- read.csv("data/customers.csv")
customers$channel <- factor(customers$acquisition_channel, levels = c("Shop", "Social", "Website"))
f <- annual_spend ~ age + channel + welcome_offer

powers <- c(1.2, 1.3, 1.4, 1.45, 1.5, 1.6, 1.7, 1.8)
loglik <- sapply(powers, function(p) as.numeric(logLik(gam(f, family = Tweedie(p = p, link = "log"), data = customers, method = "REML"))))
print(data.frame(p = powers, log_likelihood = round(loglik, 1)))

m <- gam(f, family = tw(), data = customers, method = "REML")          # tw() estimates p along with the coefficients
p_hat <- m$family$getTheta(TRUE)
cat("estimated power p:", round(p_hat, 3), "| dispersion phi:", round(m$scale, 2), "\n")
print(round(summary(m)$p.table, 4))

mu <- fitted(m)
zeros_pred <- mean(exp(-mu^(2 - p_hat) / (m$scale * (2 - p_hat))))
cat("share of zeros predicted by the Tweedie model:", round(zeros_pred, 3), "| observed:", round(mean(customers$annual_spend == 0), 3), "\n")
```
<!--output-->
```text
     p log_likelihood
1 1.20       -12492.1
2 1.30       -12352.9
3 1.40       -12304.5
4 1.45       -12299.8
5 1.50       -12306.0
6 1.60       -12352.6
7 1.70       -12460.1
8 1.80       -12680.0
estimated power p: 1.447 | dispersion phi: 19.78 
               Estimate Std. Error  t value Pr(>|t|)
(Intercept)      5.4730     0.0877  62.4383   0.0000
age              0.0081     0.0021   3.9372   0.0001
channelSocial   -0.5553     0.0547 -10.1570   0.0000
channelWebsite  -0.1509     0.0542  -2.7858   0.0054
welcome_offer   -0.0142     0.0435  -0.3260   0.7444
share of zeros predicted by the Tweedie model: 0.153 | observed: 0.13 
```

**Step 6: Tweedie versus the two-part model** (logistic $\times$ Gamma): means by channel, calibration by tenth, predicted share of zeros.

```python
f_rhs = "age + channel + welcome_offer"
customers["buys"] = (customers["annual_spend"] > 0).astype(int)
part1 = smf.glm("buys ~ " + f_rhs, customers, family=sm.families.Binomial()).fit()
buyers = customers[customers["buys"] == 1]
part2 = smf.glm("annual_spend ~ " + f_rhs, buyers, family=sm.families.Gamma(sm.families.links.Log())).fit(scale="X2")
mu_two = part1.predict(customers) * part2.predict(customers)                  # E[Y|x] = P(buys|x) × E[amount|buys, x]

tw = smf.glm("annual_spend ~ " + f_rhs, customers, family=sm.families.Tweedie(var_power=1.45, link=sm.families.links.Log())).fit(scale="X2")
mu_tw = tw.fittedvalues

print("Tweedie coefficients (p = 1.45):", tw.params.round(4).to_dict())
print()
tab = pd.DataFrame({"observed": customers.groupby("channel", observed=True)["annual_spend"].mean(),
                    "Tweedie": mu_tw.groupby(customers["channel"], observed=True).mean(),
                    "two-part": mu_two.groupby(customers["channel"], observed=True).mean()})
tab.loc["all customers"] = [customers["annual_spend"].mean(), mu_tw.mean(), mu_two.mean()]
print(tab.round(1).to_string())
```
<!--output-->
```text
Tweedie coefficients (p = 1.45): {'Intercept': 5.4729, 'channel[T.Social]': -0.5553, 'channel[T.Website]': -0.151, 'age': 0.0081, 'welcome_offer': -0.0142}

               observed  Tweedie  two-part
channel                                   
Shop              316.3    316.7     317.2
Social            182.5    182.8     183.0
Website           272.9    272.3     271.7
all customers     247.0    247.0     247.0
```

**Calibration**: finally, by tenth of predicted spend, compare the two models with the observed spend, along with the predicted share of zeros.

```python
# calibration by tenth of predicted spend
classes = pd.qcut(mu_two, 10, labels=False)
dec = pd.DataFrame({"observed": customers["annual_spend"], "Tweedie": mu_tw, "two-part": mu_two, "tenth": classes}).groupby("tenth").mean()
print()
print(dec.round(1).to_string())
print()
print("mean absolute gap, by tenth: Tweedie =", round(float((dec["Tweedie"] - dec["observed"]).abs().mean()), 2),
      "| two-part =", round(float((dec["two-part"] - dec["observed"]).abs().mean()), 2))
print("share of zeros predicted by the two-part model:", round(float(1 - part1.fittedvalues.mean()), 3))
```
<!--output-->
```text

       observed  Tweedie  two-part
tenth                             
0         170.6    163.0     162.4
1         173.0    175.8     175.7
2         199.4    186.9     187.4
3         192.2    202.6     203.7
4         205.4    244.2     243.5
5         268.8    266.7     266.1
6         316.1    280.3     280.0
7         280.8    294.8     294.7
8         338.7    313.1     313.3
9         331.8    345.3     345.9

mean absolute gap, by tenth: Tweedie = 16.3 | two-part = 16.49
share of zeros predicted by the two-part model: 0.13
```

### Application 2.9 — The truth revealed

*Section of the book: chapter summary.* **Goal**: for the three models of the chapter (repurchase, orders, spend), compare the estimates with the truth programmed in `build/shop_data2.py`, in standard errors, then explain the apparent gap in the number of orders by channel.

```python
customers = pd.read_csv("data/customers.csv")
customers["channel"] = pd.Categorical(customers["acquisition_channel"], categories=["Shop", "Social", "Website"])

# (1) repurchase: logistic (truth on the logit scale, channel relative to the shop)
logi = smf.glm("repurchase_12m ~ welcome_offer + age + channel", customers, family=sm.families.Binomial()).fit()
# (2) number of orders: negative binomial (log of the mean)
nbm = smf.negativebinomial("orders_per_year ~ welcome_offer + age + channel", customers).fit(disp=0)
# (3) mean spend of all customers: Tweedie p = 1.45 (log of the mean)
twd = smf.glm("annual_spend ~ welcome_offer + age + channel", customers, family=sm.families.Tweedie(var_power=1.45, link=sm.families.links.Log())).fit(scale="X2")
```

**The gaps to the truth**, estimate by estimate, for the three models:

```python
truth = {
    "repurchase (logit)": (logi, {"welcome_offer": 0.55, "age": -0.015, "channel[T.Social]": -0.30, "channel[T.Website]": -0.30}),
    "orders (log mean)": (nbm, {"welcome_offer": 0.0, "age": -0.005, "channel[T.Social]": -0.05, "channel[T.Website]": 0.10}),
    "spend (log mean)": (twd, {"welcome_offer": 0.0, "age": 0.003, "channel[T.Social]": -0.39, "channel[T.Website]": -0.07}),
}
rows = []
for name, (res, true_values) in truth.items():
    for param, v in true_values.items():
        est, se = float(res.params[param]), float(res.bse[param])
        rows.append({"model": name, "parameter": param, "estimate": est, "std error": se, "truth": v, "gap (in std errors)": (est - v) / se})
print(pd.DataFrame(rows).round(3).to_string(index=False))
print()
print("alpha (negative binomial):", round(float(nbm.params["alpha"]), 3), "| 95% CI:", nbm.conf_int().loc["alpha"].round(3).tolist())
```
<!--output-->
```text
             model          parameter  estimate  std error  truth  gap (in std errors)
repurchase (logit)      welcome_offer     0.493      0.091  0.550               -0.624
repurchase (logit)                age    -0.015      0.004 -0.015               -0.114
repurchase (logit)  channel[T.Social]    -0.463      0.116 -0.300               -1.411
repurchase (logit) channel[T.Website]    -0.168      0.120 -0.300                1.106
 orders (log mean)      welcome_offer    -0.016      0.041  0.000               -0.379
 orders (log mean)                age    -0.001      0.002 -0.005                1.938
 orders (log mean)  channel[T.Social]    -0.176      0.052 -0.050               -2.430
 orders (log mean) channel[T.Website]     0.015      0.053  0.100               -1.597
  spend (log mean)      welcome_offer    -0.014      0.051  0.000               -0.277
  spend (log mean)                age     0.008      0.002  0.003                2.112
  spend (log mean)  channel[T.Social]    -0.555      0.064 -0.390               -2.570
  spend (log mean) channel[T.Website]    -0.151      0.064 -0.070               -1.270

alpha (negative binomial): 0.584 | 95% CI: [0.528, 0.639]
```

**One more check**: do the mean numbers of orders by channel agree with the programmed truth?

```python
# Gaps of the "orders" model: do the means by channel agree with the programmed truth?
var_f = 0.22 ** 2 + 0.10 ** 2 + 2 * 0.22 * 0.10 * 0.3                          # variance of 0.22 F1 + 0.10 F2
channel_effect = {"Shop": 0.05, "Social": 0.0, "Website": 0.15}
rows = []
for channel, e in channel_effect.items():
    g = customers[customers["channel"] == channel]["orders_per_year"]
    ages = customers.loc[customers["channel"] == channel, "age"]
    expected = np.exp(1.25 + e + var_f / 2) * np.mean(np.exp(-0.005 * (ages - 36)))   # E[N] under the programmed truth
    rows.append({"channel": channel, "customers": len(g), "expected orders": expected, "observed orders": g.mean(),
                 "gap (in std errors of the mean)": (g.mean() - expected) / (g.std() / np.sqrt(len(g)))})
print()
print(pd.DataFrame(rows).round(3).to_string(index=False))
print()
print("expected heterogeneity: (1 + 0.5) × (1 + relative variance of exp(0.22 F1 + 0.10 F2)) - 1 =", round((1 + 0.5) * np.exp(0.22 ** 2 + 0.10 ** 2 + 2 * 0.22 * 0.10 * 0.3) - 1, 3))
```
<!--output-->
```text

channel  customers  expected orders  observed orders  gap (in std errors of the mean)
   Shop        504            3.818            4.137                            1.930
 Social        816            3.620            3.464                           -1.293
Website        680            4.219            4.197                           -0.154

expected heterogeneity: (1 + 0.5) × (1 + relative variance of exp(0.22 F1 + 0.10 F2)) - 1 = 0.611
```

## Exercises

> 🧭 Try by hand first (or on paper), then check with code, and only then read the solution. ⭐ = direct application, ⭐⭐ = requires some reasoning, ⭐⭐⭐ = synthesis or proof.

### Exercise 2.1 ⭐ — Odds and logit (sections 2.2.1 and 2.2.2)

(a) A customer has a repurchase probability of $0.8$: what are the odds, and what is the logit? (b) A logistic model gives $\operatorname{logit}(p)=-0.4+0.9\,x$, where $x$ is the number of orders placed last year. Compute $p$ for $x=0,1,2$. (c) What is the odds ratio associated with one more order? By how many percentage points does the probability increase from $x=0$ to $x=1$, then from $x=1$ to $x=2$? Why are the two gains not equal?

### Exercise 2.2 ⭐ — Odds ratio, relative risk (section 2.2.3)

Out of 200 customers who subscribe to the newsletter, 60 made a purchase; out of 300 who do not, 45 did. Compute by hand the risk difference, the relative risk and the odds ratio, then a 95% confidence interval for the odds ratio (standard error of the log-OR: $\sqrt{1/a+1/b+1/c+1/d}$). Check with a logistic regression.

### Exercise 2.3 ⭐ — Poisson regression (section 2.3.1)

A Poisson model for the number of orders per year gives $\log\mu=1.2-0.01\times\text{age}+0.2\times\text{website}$ (the "website" variable is 1 for a customer acquired through the website, 0 for the shop). (a) Give the mean number of orders of a 40-year-old customer acquired through the website, and of a 40-year-old customer acquired in the shop. (b) By what factor is the mean number multiplied for 10 more years of age? (c) What is the probability that a 40-year-old customer acquired through the website places **no** order at all, if the Poisson distribution is correct?

### Exercise 2.4 ⭐⭐ — IRLS by hand (section 2.1.5)

Three customers: $x=(0,1,2)$ and $y=(1,3,5)$ orders. We fit a Poisson model, $\log\mu=\beta_0+\beta_1x$. (a) Starting from $\beta^{(0)}=(0,0)$, compute by hand **one iteration** of IRLS (weights, working response, weighted regression). (b) Write the full code of the algorithm up to convergence and compare with `statsmodels`.

### Exercise 2.5 ⭐⭐ — Deviance and likelihood ratio (sections 2.4.1 and 2.4.2)

With the data of Exercise 2.4: (a) compute by hand the deviance of the model **with no variable** ($\hat\mu=\bar y$) and the Pearson statistic. (b) What is the deviance of the model with $x$? Use the likelihood ratio to test whether $x$ is useful (1 degree of freedom).

### Exercise 2.6 ⭐⭐ — Offset (section 2.3.2)

Three carriers delivered parcels and recorded some late deliveries: A delivered 200 thousand parcels with 30 late deliveries; B, 50 thousand with 12 late; C, 400 thousand with 40 late. (a) Compute the late delivery rates per thousand parcels and the rate ratios B/A and C/A. (b) Fit a Poisson regression with and without an offset: what would you conclude in each case?

### Exercise 2.7 ⭐⭐ — Overdispersion (section 2.3.3)

A Poisson regression on $n=305$ customers with 5 parameters gives a Pearson statistic $X^2=540$. The coefficient of the "Social" variable is $0.30$ with a standard error of $0.12$. (a) Estimate the dispersion $\hat\phi$. (b) Correct the standard error and the $z$ statistic. Does the conclusion change at the 5% level?

### Exercise 2.8 ⭐⭐ — Regression on $\log y$ (section 2.3.4)

The logarithm of spend is regressed on explanatory variables; for a given customer, the model predicts $\log\hat y=5.0$, and the residual standard deviation is $\hat\sigma=0.9$. (a) What is $e^{5.0}$? Is it the predicted mean spend? (b) If the residuals are normal, what is the predicted mean spend? Check by simulation.

### Exercise 2.9 ⭐⭐ — Comparing models (section 2.4.5)

The deviances of three repurchase models are $D_{\text{full}}=2{,}710.83$ (offer, age, channel: 5 parameters), $D_{\text{no offer}}=2{,}740.47$ (4 parameters) and $D_{\text{no channel}}=2{,}728.57$ (3 parameters), for $n=2{,}000$. (a) Use the likelihood ratio to test whether the offer is useful, then the channel. (b) Compute the difference in AIC and in BIC in each case. Do the criteria agree with the tests?

### Exercise 2.10 ⭐⭐⭐ — On the data: the city (section 2.4.2)

The file `customers.csv` contains the city of each customer. Does the city improve the repurchase model `offer + age + channel`? Use the likelihood ratio test, the AIC and the BIC, and interpret.

### Exercise 2.11 ⭐⭐ — Choosing a threshold (section 2.2.8)

With the repurchase model enriched with the survey scores (section 2.2.7), find the threshold that maximizes the **Youden index** $J=\text{sensitivity}+\text{specificity}-1$, and compare it with the threshold of 0.5.

### Exercise 2.12 ⭐⭐ — GAM: choosing the flexibility (section 2.5.2)

On the browsing sessions (`ch02-sessions.csv`), fit logistic regressions on B-splines with 4 to 12 basis functions and choose the number that minimizes the AIC. What advantage does penalization have over this search?

### Exercise 2.13 ⭐⭐ — Excess zeros (section 2.6.1)

In a ZIP model whose Poisson part has mean $\mu=4$, which inflation probability $\pi$ gives a variance/mean ratio equal to 2? What is then the probability of observing a zero? Check by simulation.

### Exercise 2.14 ⭐⭐⭐ — A proof, and Tweedie (sections 2.1.3 and 2.6.3)

(a) Show that the Gamma distribution with mean $\mu$ and shape $\nu$ belongs to the exponential family, with $\theta=-1/\mu$, $b(\theta)=-\log(-\theta)$ and $\phi=1/\nu$, and recover $\mathrm{Var}(Y)=\mu^2/\nu$ with the proposition of 2.1.3. (b) For a Tweedie distribution with mean $\mu=100$, $\phi=15$, $p=1.3$, compute the probability of zero, then the parameters $(\lambda,\alpha,\theta)$ of the corresponding Poisson-Gamma sum, and check by simulation.

## Solutions

### Solution 2.1

(a) Odds $=0.8/0.2=4$; logit $=\log4\approx1.386$. (b) $p(0)=\operatorname{expit}(-0.4)=0.401$; $p(1)=\operatorname{expit}(0.5)=0.622$; $p(2)=\operatorname{expit}(1.4)=0.802$. (c) The odds ratio is $e^{0.9}=2.46$ for one more order. The probability rises by $22.1$ points and then by $18.0$ points: the effect is **constant on the logit** but not on the probability (it is largest around $p=0.5$ and shrinks as you move away from it: 2.2.2).

```python
print("odds =", 0.8 / 0.2, "| logit =", round(float(np.log(4)), 4))
p_x = expit(-0.4 + 0.9 * np.array([0, 1, 2]))
print("probabilities:", p_x.round(4), "| OR =", round(float(np.exp(0.9)), 4))
print("gains in points:", (100 * np.diff(p_x)).round(2))
```
<!--output-->
```text
odds = 4.0 | logit = 1.3863
probabilities: [0.4013 0.6225 0.8022] | OR = 2.4596
gains in points: [22.11 17.97]
```

### Solution 2.2

$\hat p_1=60/200=0.30$ and $\hat p_0=45/300=0.15$. Risk difference $=0.15$ (15 points); relative risk $=0.30/0.15=2.0$; odds ratio $=\dfrac{0.30/0.70}{0.15/0.85}=\dfrac{0.4286}{0.1765}=2.43$. Standard error of the log-OR: $\sqrt{\frac1{60}+\frac1{140}+\frac1{45}+\frac1{255}}=0.2235$; interval for $\log$ OR: $0.887\pm1.96\times0.2235$, that is $[0.449,\ 1.325]$, so the OR lies in $[1.57,\ 3.76]$. The RR (2.0) is smaller than the OR (2.43): the OR exaggerates the relative risk because the event is not rare (15% to 30%).

```python
a, b, c, d = 60, 140, 45, 255                              # with: purchase / no purchase; without: purchase / no purchase
p1, p0 = a / (a + b), c / (c + d)
or_ = (a * d) / (b * c)
se = np.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
print(f"risk difference = {p1 - p0:.3f} | RR = {p1 / p0:.3f} | OR = {or_:.4f}")
print(f"95% CI of the OR: [{np.exp(np.log(or_) - 1.96 * se):.3f}, {np.exp(np.log(or_) + 1.96 * se):.3f}]  (standard error of the log-OR = {se:.4f})")
tab2 = pd.DataFrame({"newsletter": [1] * 200 + [0] * 300, "purchase": [1] * 60 + [0] * 140 + [1] * 45 + [0] * 255})
m2 = smf.glm("purchase ~ newsletter", tab2, family=sm.families.Binomial()).fit()
print("logistic regression: OR =", round(float(np.exp(m2.params["newsletter"])), 4), "| 95% CI:", np.exp(m2.conf_int().loc["newsletter"]).round(3).tolist())
```
<!--output-->
```text
risk difference = 0.150 | RR = 2.000 | OR = 2.4286
95% CI of the OR: [1.567, 3.764]  (standard error of the log-OR = 0.2235)
logistic regression: OR = 2.4286 | 95% CI: [1.567, 3.764]
```

### Solution 2.3

(a) Website, age 40: $\mu=e^{1.2-0.4+0.2}=e^{1.0}=2.718$ orders; shop: $e^{0.8}=2.226$. (b) For 10 more years: $e^{-0.1}=0.905$, or 9.5% fewer orders. The website is associated with $e^{0.2}=1.221$ times as many orders as the shop. (c) $P(Y=0)=e^{-\mu}=e^{-2.718}=0.066$: 6.6% of zeros expected (under Poisson).

```python
mu_website, mu_shop = np.exp(1.2 - 0.01 * 40 + 0.2), np.exp(1.2 - 0.01 * 40)
print("means (website, shop):", round(float(mu_website), 3), round(float(mu_shop), 3))
print("factor for +10 years:", round(float(np.exp(-0.1)), 4), "| website/shop factor:", round(float(np.exp(0.2)), 4))
print("P(Y = 0 | website, age 40) =", round(float(stats.poisson.pmf(0, mu_website)), 4))
```
<!--output-->
```text
means (website, shop): 2.718 2.226
factor for +10 years: 0.9048 | website/shop factor: 1.2214
P(Y = 0 | website, age 40) = 0.066
```

### Solution 2.4

(a) With $\beta^{(0)}=(0,0)$: $\eta=0$ and $\mu=e^0=1$ for everyone, so $W_i=\mu_i=1$ (for Poisson with a log link, $W=\mu$) and $z_i=\eta_i+(y_i-\mu_i)/\mu_i=(0,2,4)$. The regression of $z$ on $x$ (all weights equal to 1) has slope $\frac{\sum(x-1)(z-2)}{\sum(x-1)^2}=\frac{(-1)(-2)+0+(1)(2)}{2}=2$ and intercept $\bar z-2\bar x=2-2=0$: so $\beta^{(1)}=(0,\ 2)$. (b) The second iteration, with $\mu=(1,\,e^2,\,e^4)$, already gives much more reasonable values; the algorithm converges in a few steps (see the code).

```python
x4 = np.array([0.0, 1, 2]); y4 = np.array([1.0, 3, 5])
X4 = np.column_stack([np.ones(3), x4])
beta = np.zeros(2)
for it in range(1, 9):
    eta = X4 @ beta
    mu = np.exp(eta)
    w = mu                                           # Poisson weights (log link)
    z = eta + (y4 - mu) / mu                          # working response
    beta = np.linalg.solve(X4.T @ (w[:, None] * X4), X4.T @ (w * z))
    if it <= 4:
        print(f"iteration {it}: beta = {beta.round(5)}")
m4 = sm.GLM(y4, X4, family=sm.families.Poisson()).fit()
print("after 8 iterations:", beta.round(6), "| statsmodels:", m4.params.round(6))
```
<!--output-->
```text
iteration 1: beta = [0. 2.]
iteration 2: beta = [-0.17925  1.63377]
iteration 3: beta = [0.00434 1.15568]
iteration 4: beta = [0.1661  0.82978]
after 8 iterations: [0.207929 0.723349] | statsmodels: [0.207929 0.723349]
```

### Solution 2.5

(a) With no variable, $\hat\mu=3$: $D=2\big[1\log\frac13+3\log1+5\log\frac53-(9-9)\big]=2[-1.0986+0+2.5541]=2.911$; Pearson $=\frac{(1-3)^2+0+(5-3)^2}{3}=2.667$. (b) The deviance of the model with $x$, computed below, is much smaller: the difference $D_0-D_1$ is compared with $\chi^2_1$.

```python
mu0 = np.full(3, y4.mean())
d0 = 2 * np.sum(y4 * np.log(y4 / mu0) - (y4 - mu0))
print("deviance with no variable:", round(float(d0), 4), "| Pearson:", round(float(np.sum((y4 - mu0) ** 2 / mu0)), 4))
m0 = sm.GLM(y4, np.ones((3, 1)), family=sm.families.Poisson()).fit()
print("statsmodels: null deviance =", round(float(m0.deviance), 4), "| deviance with x =", round(float(m4.deviance), 4))
delta = m0.deviance - m4.deviance
print(f"likelihood ratio: {delta:.4f} on 1 df, p = {stats.chi2.sf(delta, 1):.4f}")
```
<!--output-->
```text
deviance with no variable: 2.911 | Pearson: 2.6667
statsmodels: null deviance = 2.911 | deviance with x = 0.1363
likelihood ratio: 2.7748 on 1 df, p = 0.0958
```

The deviance of the model with $x$ is 0.136: it follows the three points almost perfectly (the estimated slope is $0.7233$, a factor of $e^{0.7233}=2.06$ per unit of $x$). Yet the difference $2.911-0.136=2.77$ gives $p=0.096$: at the 5% level, we **do not reject** the absence of an effect of $x$. With only 3 observations, the test has very little power (and the $\chi^2$ approximation is doubtful anyway for such a small sample): a huge slope is not "significant", for lack of data.

### Solution 2.6

(a) Rates per thousand parcels: A $=30/200=0.15$; B $=12/50=0.24$; C $=40/400=0.10$. Rate ratios: B/A $=1.6$, C/A $=0.667$: B is the worst carrier, C the best. (b) With the offset $\log(\text{exposure})$, the model (saturated: 3 parameters for 3 carriers) reproduces these ratios exactly. **Without** the offset, it compares raw numbers of late deliveries (30, 12, 40): it concludes that B has $12/30=0.4$ times as many late deliveries as A, and C $1.33$ times as many. The ranking is completely reversed, because C delivers far more parcels.

```python
carriers = pd.DataFrame({"carrier": ["A", "B", "C"], "thousands": [200, 50, 400], "late": [30, 12, 40]})
carriers["rate"] = carriers["late"] / carriers["thousands"]
print(carriers.to_string(index=False))
with_o = smf.glm("late ~ carrier", carriers, family=sm.families.Poisson(), offset=np.log(carriers["thousands"])).fit()
without_o = smf.glm("late ~ carrier", carriers, family=sm.families.Poisson()).fit()
print("rate ratios with the offset (B/A, C/A):", np.exp(with_o.params[["carrier[T.B]", "carrier[T.C]"]]).round(3).tolist())
print("ratios without the offset (B/A, C/A)  :", np.exp(without_o.params[["carrier[T.B]", "carrier[T.C]"]]).round(3).tolist())
```
<!--output-->
```text
carrier  thousands  late  rate
      A        200    30  0.15
      B         50    12  0.24
      C        400    40  0.10
rate ratios with the offset (B/A, C/A): [1.6, 0.667]
ratios without the offset (B/A, C/A)  : [0.4, 1.333]
```

### Solution 2.7

(a) $\hat\phi=X^2/(n-p)=540/(305-5)=1.8$. (b) The corrected standard error is $0.12\times\sqrt{1.8}=0.161$, and $z=0.30/0.161=1.86$ instead of $2.5$. The p-value goes from $0.012$ to $0.062$: the effect is **significant** at the 5% level with the Poisson distribution, but **no longer is** after the correction. This is exactly the danger of uncorrected overdispersion.

```python
phi = 540 / (305 - 5)
se_c = 0.12 * np.sqrt(phi)
z_nc, z_c = 0.30 / 0.12, 0.30 / se_c
print(f"phi = {phi:.2f} | corrected standard error = {se_c:.4f}")
print(f"uncorrected z = {z_nc:.2f} (p = {2 * stats.norm.sf(z_nc):.4f}) | corrected z = {z_c:.2f} (p = {2 * stats.norm.sf(z_c):.4f})")
```
<!--output-->
```text
phi = 1.80 | corrected standard error = 0.1610
uncorrected z = 2.50 (p = 0.0124) | corrected z = 1.86 (p = 0.0624)
```

### Solution 2.8

(a) $e^{5.0}=148.4$ dollars: this is the predicted **median** (if the residuals of $\log y$ are symmetric), not the mean. (b) For $\log Y\sim\mathcal N(5,\,0.9^2)$, $E[Y]=e^{5+\sigma^2/2}=e^{5+0.405}=148.4\times1.499=222.5$ dollars: the mean is **50% larger** than $e^{5}$. Transforming back without a correction means systematically underestimating the mean spend (2.3.4).

```python
rng = np.random.default_rng(8)
y_sim = rng.lognormal(mean=5.0, sigma=0.9, size=1_000_000)
print("exp(5.0) =", round(float(np.exp(5.0)), 1), "| simulated median:", round(float(np.median(y_sim)), 1))
print("exp(5 + sigma²/2) =", round(float(np.exp(5.0 + 0.9 ** 2 / 2)), 1), "| simulated mean:", round(float(y_sim.mean()), 1))
```
<!--output-->
```text
exp(5.0) = 148.4 | simulated median: 148.6
exp(5 + sigma²/2) = 222.5 | simulated mean: 222.6
```

### Solution 2.9

(a) Offer: $\Delta D=2{,}740.47-2{,}710.83=29.64$ on 1 df, $p=5.2\times10^{-8}$; channel: $\Delta D=2{,}728.57-2{,}710.83=17.74$ on 2 df, $p=1.4\times10^{-4}$. Both variables are needed. (b) $\Delta\mathrm{AIC}=\Delta D-2q$ and $\Delta\mathrm{BIC}=\Delta D-q\log n$ (with $\log2000=7.60$): for the offer, $\Delta\mathrm{AIC}=27.64$ and $\Delta\mathrm{BIC}=22.04$; for the channel, $\Delta\mathrm{AIC}=13.74$ and $\Delta\mathrm{BIC}=2.54$. All the gaps are positive: the criteria keep each variable, in agreement with the tests; the BIC is much less enthusiastic about the channel ($+2.5$ only), which is the closest call.

```python
n = 2000
for name, d_red, d_full, q in [("offer", 2740.47, 2710.83, 1), ("channel", 2728.57, 2710.83, 2)]:
    dd = d_red - d_full
    print(f"{name:8s}: ΔD = {dd:6.2f} on {q} df | p = {stats.chi2.sf(dd, q):.2e} | ΔAIC = {dd - 2 * q:6.2f} | ΔBIC = {dd - q * np.log(n):6.2f}")
```
<!--output-->
```text
offer   : ΔD =  29.64 on 1 df | p = 5.20e-08 | ΔAIC =  27.64 | ΔBIC =  22.04
channel : ΔD =  17.74 on 2 df | p = 1.41e-04 | ΔAIC =  13.74 | ΔBIC =   2.54
```

### Solution 2.10

Let us add the city (6 levels, so 5 more parameters) to the repurchase model and test it.

```python
customers = pd.read_csv("data/customers.csv")
customers["channel"] = pd.Categorical(customers["acquisition_channel"], categories=["Shop", "Social", "Website"])
base = smf.glm("repurchase_12m ~ welcome_offer + age + channel", customers, family=sm.families.Binomial()).fit()
with_city = smf.glm("repurchase_12m ~ welcome_offer + age + channel + C(city)", customers, family=sm.families.Binomial()).fit()
dd = base.deviance - with_city.deviance
print(f"ΔD = {dd:.2f} on 5 df | p (likelihood ratio) = {stats.chi2.sf(dd, 5):.3f}")
print(f"AIC: without city = {base.aic:.1f} | with city = {with_city.aic:.1f} | BIC: without = {base.bic_llf:.1f} | with = {with_city.bic_llf:.1f}")
ci = with_city.conf_int()
print(pd.DataFrame({"OR": np.exp(with_city.params), "CI95 low": np.exp(ci[0]), "CI95 high": np.exp(ci[1])}).filter(like="city", axis=0).round(3).to_string())
```
<!--output-->
```text
ΔD = 1.13 on 5 df | p (likelihood ratio) = 0.952
AIC: without city = 2720.8 | with city = 2729.7 | BIC: without = 2748.8 | with = 2785.7
                      OR  CI95 low  CI95 high
C(city)[T.City A]  0.985     0.687      1.411
C(city)[T.City B]  1.002     0.713      1.407
C(city)[T.City C]  0.901     0.648      1.253
C(city)[T.City D]  1.062     0.774      1.457
C(city)[T.City E]  1.023     0.773      1.354
```

The city does not improve the model: $\Delta D=1.13$ for 5 degrees of freedom ($p=0.95$, a perfectly ordinary result if the city has no effect). The AIC **gets worse** (from 2,720.8 to 2,729.7) and the BIC even more so (from 2,748.8 to 2,785.7): the five extra parameters bring almost nothing in likelihood. The odds ratios of all the cities relative to the reference level ("Another city") lie between 0.90 and 1.06, with confidence intervals that all contain 1. **Conclusion: the city has no detectable effect on repurchase**, and we keep the model without it. (In the simulation, the city does indeed play no role: it is drawn at random, independently of everything else.)

### Solution 2.11

Sweep the thresholds from 0.05 to 0.95 and keep the one that maximizes $J$.

```python
survey = pd.read_csv("data/satisfaction_survey.csv")
survey["product_score"] = survey[["q1", "q2", "q3", "q4"]].mean(axis=1)
survey["service_score"] = survey[["q5", "q6", "q7", "q8"]].mean(axis=1)
resp = customers.merge(survey[["customer_id", "product_score", "service_score"]], on="customer_id")
rich = smf.glm("repurchase_12m ~ welcome_offer + age + channel + product_score + service_score", resp, family=sm.families.Binomial()).fit()
yr, sr = resp["repurchase_12m"].to_numpy(), rich.fittedvalues.to_numpy()

thresholds = np.arange(0.05, 0.96, 0.01)
sens = np.array([((sr >= s) & (yr == 1)).sum() / (yr == 1).sum() for s in thresholds])
spec = np.array([((sr < s) & (yr == 0)).sum() / (yr == 0).sum() for s in thresholds])
J = sens + spec - 1
k = int(np.argmax(J))
print(f"best threshold (Youden) = {thresholds[k]:.2f} | sensitivity = {sens[k]:.3f} | specificity = {spec[k]:.3f} | J = {J[k]:.3f}")
k5 = int(np.argmin(np.abs(thresholds - 0.5)))
print(f"threshold 0.50          : sensitivity = {sens[k5]:.3f} | specificity = {spec[k5]:.3f} | J = {J[k5]:.3f}")
print("repurchase rate in the sample:", round(float(yr.mean()), 3))
```
<!--output-->
```text
best threshold (Youden) = 0.57 | sensitivity = 0.526 | specificity = 0.772 | J = 0.298
threshold 0.50          : sensitivity = 0.663 | specificity = 0.620 | J = 0.283
repurchase rate in the sample: 0.505
```

The Youden threshold is **0.57**: sensitivity 0.526, specificity 0.772, $J=0.298$. At the 0.5 threshold, $J=0.283$. The gain is tiny: the curve of $J$ is very flat around its maximum. Keep two ideas in mind. (1) A "best" threshold chosen on the data used to fit the model is a little optimistic (2.2.8). (2) The Youden index gives the same weight to both types of error; in practice, the right threshold depends on their **costs** (here, contacting a customer for nothing costs little, while letting a valuable customer leave costs a lot).

### Solution 2.12

Fit one spline for each `df` and compare the AICs.

```python
sessions = pd.read_csv("data/ch02-sessions.csv")
rows = []
for k in range(4, 13):
    r = smf.glm(f"purchase ~ bs(duration_min, df={k}, lower_bound=0, upper_bound=40)", sessions, family=sm.families.Binomial()).fit()
    rows.append({"basis functions": k, "parameters": len(r.params), "AIC": r.aic})
res = pd.DataFrame(rows)
res["ΔAIC"] = res["AIC"] - res["AIC"].min()
print(res.round(1).to_string(index=False))
print("number of basis functions selected:", int(res.loc[res["AIC"].idxmin(), "basis functions"]))
```
<!--output-->
```text
 basis functions  parameters    AIC  ΔAIC
               4           5 1722.1  18.7
               5           6 1704.2   0.8
               6           7 1703.5   0.0
               7           8 1703.6   0.1
               8           9 1703.9   0.4
               9          10 1705.7   2.2
              10          11 1707.4   4.0
              11          12 1709.1   5.7
              12          13 1707.7   4.2
number of basis functions selected: 6
```

The AIC is lowest for 6 basis functions (1,703.5), but the values for 5, 7 and 8 functions are only 0.8, 0.1 and 0.4 points away: a **plateau**, not a sharp minimum. With 4 functions the curve is too rigid ($+18.7$); from 9 functions on, the AIC climbs back by 2 to 6 points. The advantage of **penalization** is precisely that it avoids this trial and error: you take a generous basis, and the smoothing parameter $\lambda$, chosen automatically, sets the flexibility (we had obtained 6.5 effective degrees of freedom, in the middle of this plateau).

### Solution 2.13

The variance/mean ratio of a ZIP is $1+\pi\mu$. With $\mu=4$: $1+4\pi=2$, so $\pi=0.25$. The probability of a zero is $\pi+(1-\pi)e^{-\mu}=0.25+0.75\,e^{-4}=0.25+0.75\times0.0183=0.2637$.

```python
rng = np.random.default_rng(13)
N = 1_000_000
y_zip = np.where(rng.random(N) < 0.25, 0, rng.poisson(4, N))
print(f"simulated variance / mean = {y_zip.var() / y_zip.mean():.3f} (expected 2) | simulated P(0) = {np.mean(y_zip == 0):.4f} | formula = {0.25 + 0.75 * np.exp(-4):.4f}")
```
<!--output-->
```text
simulated variance / mean = 2.001 (expected 2) | simulated P(0) = 0.2641 | formula = 0.2637
```

### Solution 2.14

(a) The density of the Gamma distribution with mean $\mu$ and shape $\nu$ is

$$f(y)=\frac{1}{\Gamma(\nu)}\Big(\frac\nu\mu\Big)^\nu y^{\nu-1}e^{-\nu y/\mu},$$

so $\log f=\nu\big(-\tfrac y\mu-\log\mu\big)+(\nu-1)\log y+\nu\log\nu-\log\Gamma(\nu)$. With $\theta=-1/\mu$, $\phi=1/\nu$ and $b(\theta)=-\log(-\theta)=\log\mu$, we get $\dfrac{y\theta-b(\theta)}{\phi}=\nu\big(-\tfrac y\mu-\log\mu\big)$: the rest does not depend on $\theta$, it is $c(y,\phi)$. Then $b'(\theta)=-1/\theta=\mu$ and $b''(\theta)=1/\theta^2=\mu^2$, hence $\mathrm{Var}(Y)=\phi\,b''(\theta)=\mu^2/\nu$: the coefficient of variation $1/\sqrt\nu$ is constant. (b) $P(Y=0)=\exp\big(-\mu^{2-p}/(\phi(2-p))\big)$ with $\mu^{0.7}=100^{0.7}=25.12$, so $\lambda=25.12/(15\times0.7)=2.392$ and $P(Y=0)=e^{-2.392}=0.091$. Then $\alpha=\frac{2-p}{p-1}=\frac{0.7}{0.3}=2.333$ and $\theta=\phi(p-1)\mu^{p-1}=15\times0.3\times100^{0.3}=4.5\times3.981=17.91$; as a check, $\lambda\alpha\theta=2.392\times2.333\times17.91\approx100$.

```python
mu_t, phi_t, p_t = 100.0, 15.0, 1.3
lam = mu_t ** (2 - p_t) / (phi_t * (2 - p_t)); alpha = (2 - p_t) / (p_t - 1); theta = phi_t * (p_t - 1) * mu_t ** (p_t - 1)
print(f"lambda = {lam:.3f} | alpha = {alpha:.3f} | theta = {theta:.3f} | lambda*alpha*theta = {lam * alpha * theta:.2f} | P(0) = exp(-lambda) = {np.exp(-lam):.4f}")
rng = np.random.default_rng(14)
N = 500_000
n_orders = rng.poisson(lam, N)
y_t = np.where(n_orders > 0, rng.gamma(np.maximum(n_orders, 1) * alpha, theta), 0.0)
print(f"simulation: P(0) = {np.mean(y_t == 0):.4f} | mean = {y_t.mean():.2f} | variance = {y_t.var():.1f} | phi * mu^p = {phi_t * mu_t ** p_t:.1f}")
```
<!--output-->
```text
lambda = 2.392 | alpha = 2.333 | theta = 17.915 | lambda*alpha*theta = 100.00 | P(0) = exp(-lambda) = 0.0914
simulation: P(0) = 0.0918 | mean = 99.82 | variance = 5962.3 | phi * mu^p = 5971.6
```

The simulation confirms the calculation: $P(Y=0)=0.0918$ simulated against $0.0914$ in theory, mean $99.82$ against 100, variance $5{,}962$ against $\phi\mu^p=5{,}972$. The parameters $(\lambda,\alpha,\theta)=(2.392,\ 2.333,\ 17.91)$ are therefore consistent with the Tweedie distribution as stated.


---

# Chapter 3: Multivariate Analysis — exercises and applications

> 🧭 This workbook chapter goes with chapter 3 of the book (PCA, factor analysis, clustering, and the optional sections on correspondence analysis and discriminant analysis). The **applications** go through, with the full code, the studies that the book summarizes; the **exercises** (14, from ⭐ to ⭐⭐⭐) have solutions at the end. The data are `satisfaction_survey.csv` and `customers.csv` from the `data/` folder, entirely simulated. Each application reloads its data. Run the code in order the first time: the imports are made only once, and solutions 3.4, 3.10 and 3.12 reuse variables from solutions 3.3 and 3.9.

## Applications

> 🧭 The applications go step by step, with the full code, through the studies that the book only summarizes. The functions written in one application may be reused later in the workbook.

### Application 3.1 — A satisfaction index for each respondent

*Section 3.1 of the book.*

**Context.** The owner wanted "one or two numbers per customer" instead of the eight ratings of the questionnaire. The first two components of a PCA are those numbers. It remains to check that they say something about buying behavior.

**Step 1: the PCA on the eight standardized ratings.** We impose a sign convention (the largest loading of each axis is positive), so that a "high score" means a "more satisfied customer".

```python
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA

q = pd.read_csv("data/satisfaction_survey.csv")
c = pd.read_csv("data/customers.csv")
items = [f"q{j}" for j in range(1, 9)]
Z = (q[items] - q[items].mean()) / q[items].std()

pca = PCA(n_components=2).fit(Z)
sign = np.sign(pca.components_[np.arange(2), np.abs(pca.components_).argmax(axis=1)])
V = pca.components_.T * sign                       # directions, with the sign imposed
scores = pd.DataFrame(Z.to_numpy() @ V, columns=["PC1", "PC2"])
print("shares of variance:", pca.explained_variance_ratio_.round(3))
```
<!--output-->
```text
shares of variance: [0.35  0.237]
```

**Step 2: read the axes.** For standardized variables, the correlation of a question with a component is $v_{ij}\sqrt{\lambda_j}$.

```python
loadings = pd.DataFrame(V * np.sqrt(pca.explained_variance_), index=items, columns=["PC1", "PC2"])
print(loadings.round(2).T.to_string())
```
<!--output-->
```text
       q1    q2    q3    q4    q5    q6    q7    q8
PC1  0.56  0.52  0.57  0.48  0.68  0.64  0.64  0.61
PC2  0.58  0.54  0.51  0.47 -0.45 -0.39 -0.48 -0.44
```

**Step 3: link the scores to behavior.** We join the scores to the customer file and compare the mean scores of the customers who bought again and of those who did not.

```python
scores["customer_id"] = q["customer_id"].to_numpy()
merged = scores.merge(c[["customer_id", "repurchase_12m", "tenure_months", "average_order"]], on="customer_id")
print(merged.groupby("repurchase_12m")[["PC1", "PC2"]].mean().round(2).to_string())
print()
print(merged[["PC1", "PC2", "tenure_months", "average_order"]].corr().round(2).loc[["PC1", "PC2"]].to_string())
```
<!--output-->
```text
                 PC1   PC2
repurchase_12m            
0              -0.47 -0.11
1               0.46  0.10

     PC1  PC2  tenure_months  average_order
PC1  1.0 -0.0           0.14           0.21
PC2 -0.0  1.0          -0.09           0.13
```

**Reading the results.** The first component is an **overall satisfaction**: all the questions have the same sign on it. Its mean score is clearly higher among the customers who buy again. The second contrasts products and service. It barely separates the repurchases (a gap of about 0.2 for a standard deviation of 1.4), but its correlations with the average order value (weakly positive) and with tenure (weakly negative) have opposite signs. The two dimensions therefore seem to play distinct roles, which factor analysis (application 3.2) will help to untangle.

> **Going further.** Redo step 3 with the "products" and "service" parts computed as the means of `q1`–`q4` and of `q5`–`q8`: do you find the same tendencies as with PC1 and PC2?

### Application 3.2 — Two measurement scales and their link with behavior

*Section 3.2 of the book.*

**Context.** The practical goal of a factor analysis of a questionnaire is to build **scales**: a "products" score and a "service" score, each the mean of the questions in its group. We must then check that they are consistent (Cronbach's alpha) and see what they are good for.

**Step 1: Cronbach's alpha.** For $k$ questions, $\alpha=\frac{k}{k-1}\bigl(1-\frac{\sum\operatorname{Var}(x_i)}{\operatorname{Var}(\sum x_i)}\bigr)$.

```python
q = pd.read_csv("data/satisfaction_survey.csv")
c = pd.read_csv("data/customers.csv")

def cronbach_alpha(D):
    D = np.asarray(D, dtype=float)
    k = D.shape[1]
    return k / (k - 1) * (1 - D.var(axis=0, ddof=1).sum() / D.sum(axis=1).var(ddof=1))

products, service = q[["q1", "q2", "q3", "q4"]], q[["q5", "q6", "q7", "q8"]]
print("alpha, products scale   :", round(cronbach_alpha(products), 3))
print("alpha, service scale    :", round(cronbach_alpha(service), 3))
print("alpha of the 8 questions:", round(cronbach_alpha(q[[f"q{j}" for j in range(1, 9)]]), 3))
```
<!--output-->
```text
alpha, products scale   : 0.741
alpha, service scale    : 0.784
alpha of the 8 questions: 0.732
```

**Step 2: build the two scores and measure their correlation.**

```python
scores = pd.DataFrame({"customer_id": q["customer_id"], "product_score": products.mean(axis=1),
                       "service_score": service.mean(axis=1)})
print("correlation between the two scales:", round(scores["product_score"].corr(scores["service_score"]), 3))
```
<!--output-->
```text
correlation between the two scales: 0.19
```

**Step 3: link the scales to the behavior** of the customers who have placed an order.

```python
f = scores.merge(c[["customer_id", "repurchase_12m", "average_order", "tenure_months", "orders_per_year", "age"]], on="customer_id")
f = f[f["average_order"] > 0]
target = ["average_order", "tenure_months", "orders_per_year", "age"]
print(f[["product_score", "service_score"] + target].corr().round(2).loc[["product_score", "service_score"], target].to_string())
print()
print(f.groupby("repurchase_12m")[["product_score", "service_score"]].mean().round(2).to_string())
```
<!--output-->
```text
               average_order  tenure_months  orders_per_year   age
product_score           0.24           0.04             0.20  0.03
service_score           0.09           0.16             0.16 -0.00

                product_score  service_score
repurchase_12m                              
0                        3.46           3.41
1                        3.80           3.68
```

**Reading the results.** Both scales are consistent (alphas of 0.74 and 0.78, above the 0.7 benchmark). Their correlation (0.19) is weaker than that of the underlying factors (0.30): this is **attenuation by measurement error**. The "products" score is the one more correlated with the average order value, the "service" score with tenure; the customers who buy again are more satisfied on both counts. These correlations are modest (0.24 at most) and prove no causality.

> **Going further.** Alpha increases with the number of questions: compute the alpha of the "products" scale after removing each question in turn. Which one is the least useful?

### Application 3.3 — Segmenting the customers: k-means written by hand, choice of k, stability

*Section 3.3 of the book.*

**Context.** The owner would like to know whether her customers form "families". We write the k-means algorithm, check that it finds clusters that really exist, then run it on the real customers and ask honestly whether their clusters exist.

**Step 1: the full algorithm** (Lloyd, k-means++ initialization, several restarts).

```python
def kmeans(X, k, rng, n_init=10, max_iter=100):
    best = None
    for _ in range(n_init):
        centers = [X[rng.integers(len(X))]]                                   # k-means++
        for _ in range(k - 1):
            d2 = ((X[:, None, :] - np.array(centers)[None, :, :]) ** 2).sum(axis=2).min(axis=1)
            centers.append(X[rng.choice(len(X), p=d2 / d2.sum())])
        centers = np.array(centers)
        for iteration in range(max_iter):
            d = ((X[:, None, :] - centers[None, :, :]) ** 2).sum(axis=2)
            labels = d.argmin(axis=1)                                         # assignment
            new = np.array([X[labels == j].mean(axis=0) if (labels == j).any() else centers[j]
                            for j in range(k)])
            if np.allclose(new, centers):
                break
            centers = new                                                     # update
        W = ((X - centers[labels]) ** 2).sum()
        if best is None or W < best["W"]:
            best = {"W": W, "labels": labels, "centers": centers}
    return best
```

**Step 2: a dataset with real clusters.** Three simulated profiles (occasional, loyal, gifts), described by the number of orders and the average order value.

```python
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score

rng = np.random.default_rng(11)
profiles = {"occasional": (300, (1.5, 35), (0.7, 8)), "loyal": (200, (6.0, 50), (1.4, 10)),
            "gifts": (100, (3.0, 110), (0.9, 15))}
chunks, truth = [], []
for number, (name, (n_p, means, sds)) in enumerate(profiles.items()):
    chunks.append(rng.normal(means, sds, size=(n_p, 2)))
    truth += [number] * n_p
sim = np.vstack(chunks)
sim[:, 0] = np.clip(sim[:, 0], 0, None)
truth = np.array(truth)
Zs = (sim - sim.mean(axis=0)) / sim.std(axis=0)

result = kmeans(Zs, 3, np.random.default_rng(0))
km = KMeans(n_clusters=3, n_init=10, random_state=0).fit(Zs)
print("inertia: my k-means =", round(result["W"], 1), "| scikit-learn =", round(km.inertia_, 1))
print("adjusted Rand index against the true profiles:", round(adjusted_rand_score(truth, result["labels"]), 3))
```
<!--output-->
```text
inertia: my k-means = 188.1 | scikit-learn = 188.1
adjusted Rand index against the true profiles: 0.941
```

**Step 3: choose k.** For each $k$, the within-cluster variance $W$ (the elbow) and the average silhouette.

```python
rows = []
for k in range(1, 8):
    r = kmeans(Zs, k, np.random.default_rng(0))
    sil = silhouette_score(Zs, r["labels"]) if k > 1 else np.nan
    rows.append({"k": k, "W": r["W"], "average silhouette": sil})
print(pd.DataFrame(rows).set_index("k").round(3).to_string())
```
<!--output-->
```text
          W  average silhouette
k                              
1  1200.000                 NaN
2   607.380               0.533
3   188.103               0.676
4   140.201               0.582
5   123.191               0.402
6   108.734               0.387
7    97.185               0.396
```

**Step 4: the real customers.** We keep the customers who have placed an order, described by four standardized variables.

```python
c = pd.read_csv("data/customers.csv")
act = c[c["orders_per_year"] > 0].copy()
var = ["orders_per_year", "average_order", "tenure_months", "age"]
Zc = ((act[var] - act[var].mean()) / act[var].std()).to_numpy()

rows = []
for k in range(1, 9):
    r = kmeans(Zc, k, np.random.default_rng(0), n_init=5)
    sil = silhouette_score(Zc, r["labels"]) if k > 1 else np.nan
    rows.append({"k": k, "W": r["W"], "average silhouette": sil})
print("customers kept:", len(act), "of", len(c))
print(pd.DataFrame(rows).set_index("k").round(3).to_string())
```
<!--output-->
```text
customers kept: 1740 of 2000
          W  average silhouette
k                              
1  6956.000                 NaN
2  5526.143               0.224
3  4607.880               0.228
4  3812.099               0.242
5  3243.262               0.246
6  3029.588               0.232
7  2826.824               0.223
8  2658.348               0.201
```

**Step 5: describe four segments, then test their stability.**

```python
r4 = kmeans(Zc, 4, np.random.default_rng(0), n_init=10)
act["segment"] = r4["labels"]
profile = act.groupby("segment").agg(size=("customer_id", "size"), orders=("orders_per_year", "mean"),
                                     order_value=("average_order", "mean"), tenure=("tenure_months", "mean"),
                                     age=("age", "mean")).round(1)
print(profile.sort_values("order_value").to_string())
```
<!--output-->
```text
         size  orders  order_value  tenure   age
segment                                         
3         695     3.2         46.8    16.8  28.8
1         282     4.0         63.0    52.9  36.6
2         237    11.2         67.9    20.8  34.3
0         526     3.4         76.4    17.5  45.4
```

```python
def stability(X, k, ref, rng, B=30):
    ari = []
    for _ in range(B):
        idx = rng.integers(0, len(X), len(X))                                  # bootstrap sample
        r = kmeans(X[idx], k, rng, n_init=3)
        d = ((X[:, None, :] - r["centers"][None, :, :]) ** 2).sum(axis=2)       # assign ALL the customers
        ari.append(adjusted_rand_score(ref, d.argmin(axis=1)))
    return np.mean(ari), np.min(ari)

print("simulated customers (k = 3): mean and minimum ARI =", np.round(stability(Zs, 3, result["labels"], np.random.default_rng(1)), 3))
print("real customers (k = 4)     : mean and minimum ARI =", np.round(stability(Zc, 4, r4["labels"], np.random.default_rng(1)), 3))
```
<!--output-->
```text
simulated customers (k = 3): mean and minimum ARI = [0.994 0.985]
real customers (k = 4)     : mean and minimum ARI = [0.864 0.51 ]
```

**Reading the results.** On the simulated customers, the elbow and the silhouette (highest at $k=3$) find the right number of clusters, and stability is almost perfect. On the real customers, there is neither an elbow nor a silhouette above 0.25: the segments obtained (young with small orders, older with large orders, regulars, long-standing customers) are **convenient slices** of a continuous cloud. They are useful for choosing a message, but they are not "types" of customers. Nor does their stability (good on average, bad in the worst case) prove that these clusters exist.

> **Going further.** Redo step 4 with only two variables (number of orders and average order value): compare the silhouette with that of a cloud without clusters (exercise 3.12).

### Application 3.4 — Mapping associations: CA and MCA

*Section 3.4 of the book.*

**Context.** How do you "draw" the link between categorical variables (channel, order tier, city…)? Correspondence analysis (CA) turns a contingency table into a map; MCA extends the idea to several variables. We write the method (an SVD of the standardized residuals), then apply it to a real link and to a nonexistent one.

**Step 1: the channel × order tier contingency table.**

```python
from scipy import stats

c = pd.read_csv("data/customers.csv")
a = c[c["orders_per_year"] > 0].copy()
a["order_tier"] = pd.qcut(a["average_order"], 4, labels=["T1 very small", "T2 small", "T3 large", "T4 very large"])
a["age_group"] = pd.cut(a["age"], [0, 29, 39, 200], labels=["under 30", "30-39", "40 and over"])

N = pd.crosstab(a["acquisition_channel"], a["order_tier"])
chi2, p, df, _ = stats.chi2_contingency(N, correction=False)
print(N.to_string())
print(f"chi-squared = {chi2:.1f}, df = {df}, chi-squared / n = {chi2 / N.values.sum():.4f}")
```
<!--output-->
```text
order_tier           T1 very small  T2 small  T3 large  T4 very large
acquisition_channel                                                  
Shop                            46        93       126            184
Social                         258       184       158             87
Website                        132       157       152            163
chi-squared = 180.7, df = 6, chi-squared / n = 0.1038
```

**Step 2: the method.** The squared norm of the standardized residuals $S_{ij}=(p_{ij}-r_ic_j)/\sqrt{r_ic_j}$ is $\chi^2/n$; their SVD gives the axes.

```python
def correspondence_analysis(N):
    N = np.asarray(N, dtype=float)
    P = N / N.sum()
    r, cc = P.sum(axis=1), P.sum(axis=0)
    S = (P - np.outer(r, cc)) / np.sqrt(np.outer(r, cc))
    U, sv, Vt = np.linalg.svd(S, full_matrices=False)
    F = (U / np.sqrt(r)[:, None]) * sv             # principal coordinates of the rows
    G = (Vt.T / np.sqrt(cc)[:, None]) * sv         # principal coordinates of the columns
    return {"inertia": sv**2, "F": F, "G": G}

print("2x2 example:", correspondence_analysis([[30, 10], [10, 30]])["inertia"].round(4))
ca = correspondence_analysis(N.values)
print("inertia per axis:", ca["inertia"].round(4), "| sum:", ca["inertia"].sum().round(4))
```
<!--output-->
```text
2x2 example: [0.25 0.  ]
inertia per axis: [0.1031 0.0007 0.    ] | sum: 0.1038
```

**Step 3: read the map.** Coordinates of the channels, then of the tiers, on the first two axes.

```python
row_points = pd.DataFrame(ca["F"][:, :2], index=N.index, columns=["axis 1", "axis 2"])
col_points = pd.DataFrame(ca["G"][:, :2], index=N.columns, columns=["axis 1", "axis 2"])
print(pd.concat([row_points, col_points]).round(3).to_string())
```
<!--output-->
```text
               axis 1  axis 2
Shop            0.448  -0.026
Social         -0.354  -0.015
Website         0.070   0.036
T1 very small  -0.440  -0.024
T2 small       -0.090   0.046
T3 large        0.079  -0.010
T4 very large   0.452  -0.012
```

**Step 4: the opposite experiment**, with two variables that have no link at all (channel and city): a map always looks as if it is saying something.

```python
N2 = pd.crosstab(a["acquisition_channel"], a["city"])
chi2_b, p_b, df_b, _ = stats.chi2_contingency(N2, correction=False)
ca2 = correspondence_analysis(N2.values)
print(f"channel x city: chi-squared = {chi2_b:.1f}, df = {df_b}, p = {p_b:.2f}")
print("total inertia:", round(chi2_b / N2.values.sum(), 4), "| share of axis 1:", f"{100 * ca2['inertia'][0] / ca2['inertia'].sum():.0f}%")
```
<!--output-->
```text
channel x city: chi-squared = 8.1, df = 10, p = 0.62
total inertia: 0.0047 | share of axis 1: 74%
```

**Step 5: the MCA** on six categorical variables (complete indicator matrix), with Benzécri's correction.

```python
cols = ["acquisition_channel", "city", "age_group", "order_tier", "welcome_offer", "repurchase_12m"]
D = pd.get_dummies(a[cols].astype(str), dtype=float)
Q_, J = len(cols), D.shape[1]
mca = correspondence_analysis(D.values)
lam = mca["inertia"]
kept = lam[lam > 1 / Q_]
corrected = (Q_ / (Q_ - 1)) ** 2 * (kept - 1 / Q_) ** 2
print("total inertia =", lam.sum().round(4), "| (J - Q) / Q =", round((J - Q_) / Q_, 4))
print("raw shares of the first two axes (%):", (100 * lam[:2] / lam.sum()).round(1))
print("corrected shares, Benzécri (%)      :", (100 * corrected[:2] / corrected.sum()).round(1))
```
<!--output-->
```text
total inertia = 2.3333 | (J - Q) / Q = 2.3333
raw shares of the first two axes (%): [10.1  8.4]
corrected shares, Benzécri (%)      : [77.7 15.1]
```

**Reading the results.** The channel–order value link is massively significant ($\chi^2/n\approx0.10$) and lies almost entirely on the first axis: Social on one side with the small orders, the shop on the other with the large ones. No channel–city link is detected (p = 0.62), and yet the map gives "74%" to axis 1: a percentage of inertia never proves anything; look at the total inertia and the test first. In MCA, the total inertia is always $(J-Q)/Q$ ($2.33$ here) and the raw percentages are low by construction; Benzécri's correction gives a more realistic picture.

> **Going further.** Compute the contributions of each variable to the axes of the MCA (that of category $j$ to axis $k$ is $c_j G_{jk}^2/\sigma_k^2$): which variable builds axis 2?

### Application 3.5 — Predicting repurchase with discriminant analysis

*Section 3.5 of the book.*

**Context.** We know the groups (repurchase or not) and want to classify new customers from their satisfaction scores and their age. We write LDA, compare it with `scikit-learn` and with QDA on test data, then with logistic regression.

**Step 1: prepare the data** and set aside 362 respondents for the test.

```python
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis, QuadraticDiscriminantAnalysis
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score

q = pd.read_csv("data/satisfaction_survey.csv")
c = pd.read_csv("data/customers.csv")
q["product_score"] = q[["q1", "q2", "q3", "q4"]].mean(axis=1)
q["service_score"] = q[["q5", "q6", "q7", "q8"]].mean(axis=1)
d = q[["customer_id", "product_score", "service_score"]].merge(c[["customer_id", "age", "repurchase_12m"]], on="customer_id")

X = d[["product_score", "service_score", "age"]].to_numpy()
y = d["repurchase_12m"].to_numpy()
order = np.random.default_rng(5).permutation(len(d))
train, test = order[:850], order[850:]
print("training:", len(train), "| test:", len(test))
```
<!--output-->
```text
training: 850 | test: 362
```

**Step 2: LDA in three functions.** Estimate (priors, means, pooled within-group covariance), compute the scores $\delta_k$, deduce the probabilities.

```python
def lda_fit(X, y):
    classes = np.unique(y)
    n, K = len(X), len(classes)
    pi = np.array([(y == k).mean() for k in classes])
    mu = np.array([X[y == k].mean(axis=0) for k in classes])
    Sw = sum((X[y == k] - mu[i]).T @ (X[y == k] - mu[i]) for i, k in enumerate(classes)) / (n - K)
    return classes, pi, mu, Sw

def lda_scores(X, model):
    classes, pi, mu, Sw = model
    Sinv = np.linalg.inv(Sw)
    return np.column_stack([X @ Sinv @ mu[i] - 0.5 * mu[i] @ Sinv @ mu[i] + np.log(pi[i])
                            for i in range(len(classes))])

def lda_probs(X, model):
    s = lda_scores(X, model)
    e = np.exp(s - s.max(axis=1, keepdims=True))          # stabilized softmax
    return e / e.sum(axis=1, keepdims=True)

model = lda_fit(X[train], y[train])
classes, pi, mu, Sw = model
print("priors:", pi.round(3))
print(pd.DataFrame(mu, index=["no repurchase", "repurchase"], columns=["product_score", "service_score", "age"]).round(2).to_string())
```
<!--output-->
```text
priors: [0.499 0.501]
               product_score  service_score    age
no repurchase           3.46           3.42  36.82
repurchase              3.78           3.68  35.60
```

**Step 3: evaluate on the test data**, and compare with the library and with QDA.

```python
proba = lda_probs(X[test], model)
pred = classes[proba.argmax(axis=1)]
lda_sk = LinearDiscriminantAnalysis().fit(X[train], y[train])
qda_sk = QuadraticDiscriminantAnalysis().fit(X[train], y[train])
print("same predictions as scikit-learn:", np.array_equal(pred, lda_sk.predict(X[test])))
print("largest gap between the probabilities:", np.abs(proba[:, 1] - lda_sk.predict_proba(X[test])[:, 1]).max().round(4))
tab = pd.DataFrame({"accuracy (test)": [accuracy_score(y[test], pred), accuracy_score(y[test], qda_sk.predict(X[test]))],
                    "AUC (test)": [roc_auc_score(y[test], proba[:, 1]), roc_auc_score(y[test], qda_sk.predict_proba(X[test])[:, 1])]},
                   index=["LDA", "QDA"])
print(tab.round(3).to_string())
print(pd.crosstab(pd.Series(y[test], name="actual"), pd.Series(pred, name="predicted")).to_string())
```
<!--output-->
```text
same predictions as scikit-learn: True
largest gap between the probabilities: 0.0005
     accuracy (test)  AUC (test)
LDA            0.657       0.705
QDA            0.638       0.708
predicted    0    1
actual             
0          121   55
1           69  117
```

**Step 4: LDA and logistic regression, same boundary, two routes.** The log-odds of LDA are linear, with coefficients $\boldsymbol\beta=\Sigma^{-1}(\boldsymbol\mu_1-\boldsymbol\mu_0)$.

```python
beta = np.linalg.solve(Sw, mu[1] - mu[0])
beta0 = np.log(pi[1] / pi[0]) - 0.5 * (mu[1] + mu[0]) @ beta
logit = LogisticRegression(C=1e6, max_iter=1000).fit(X[train], y[train])       # very large C: no regularization
coef = pd.DataFrame({"LDA (formula)": np.r_[beta0, beta],
                     "LDA (scikit-learn)": np.r_[lda_sk.intercept_, lda_sk.coef_.ravel()],
                     "logistic regression": np.r_[logit.intercept_, logit.coef_.ravel()]},
                    index=["intercept", "product_score", "service_score", "age"])
print(coef.round(3).to_string())
```
<!--output-->
```text
               LDA (formula)  LDA (scikit-learn)  logistic regression
intercept             -3.345              -3.353               -3.341
product_score          0.663               0.664                0.663
service_score          0.401               0.402                0.399
age                   -0.013              -0.013               -0.013
```

**Reading the results.** The rule written by hand reproduces the library's. The accuracy (about two out of three) is better than chance but far from a reliable prediction: repurchase is inherently uncertain and satisfaction is only one of its determinants. QDA does no better than LDA. The three sets of coefficients are almost identical: the same form, estimated differently (generative versus discriminative model).

> **Going further.** Change the prior probabilities (for example 0.7 / 0.3) and watch how the boundary and the confusion matrix move (see the example worked by hand in the book).

## Exercises

> 🧭 Try by hand first (or on paper), then check with code, and only then read the solution. ⭐ = direct application, ⭐⭐ = requires some reasoning, ⭐⭐⭐ = synthesis. Exercises 3.13 and 3.14 cover the optional sections 3.5 and 3.4 of the book.

### Exercise 3.1 ⭐ — PCA by hand (section 3.1)

Five customers placed $4,\,5,\,6,\,7,\,8$ orders in the year, with average order values of $4,\,3,\,6,\,7,\,5$ tens of dollars respectively. (a) Center the data and compute the covariance matrix. (b) Find its eigenvalues and its unit eigenvectors. (c) What share of the variance does the first component explain? (d) Compute the scores of the five customers on this component. (e) Check with code.

### Exercise 3.2 ⭐ — Reading a scree plot (section 3.1)

A standardized PCA on 5 variables gave the eigenvalues $2.6,\ 1.1,\ 0.7,\ 0.4,\ 0.2$. (a) What is the total variance? (b) Compute the share of variance of each component and the cumulative shares. (c) How many components does the Kaiser rule keep? How many are needed to reach 80% of the variance? (d) Why do the two criteria not give the same answer, and which one do you prefer?

### Exercise 3.3 ⭐ — Units (section 3.1)

In the `customers.csv` table, annual spending is expressed in **cents** instead of dollars. (a) What happens to the share of variance of the first component in a **non-standardized** PCA? (b) And in a **standardized** PCA? Justify, then check with code.

### Exercise 3.4 ⭐⭐ — Properties of the scores (section 3.1)

Let $Z$ be a table of standardized variables, $R$ its correlation matrix, $\lambda_j$ and $\mathbf v_j$ its eigenvalues and eigenvectors, and $\mathbf t_j=Z\mathbf v_j$ the scores. (a) Prove that $\operatorname{Var}(\mathbf t_j)=\lambda_j$ and that $\operatorname{Cov}(\mathbf t_i,\mathbf t_j)=0$ for $i\neq j$. (b) Prove that the correlation between the variable $z_i$ and the score $\mathbf t_j$ is $v_{ij}\sqrt{\lambda_j}$. (c) Check both properties numerically on the five standardized numerical variables of `customers.csv`.

### Exercise 3.5 ⭐⭐ — Reconstruction (section 3.1)

On the eight standardized questions of the questionnaire: (a) how many components are needed to capture at least 80% of the variance? (b) Compute the root mean squared error per cell (RMSE) of the reconstruction with 2 components, and compare it with the error of a **trivial** reconstruction by the mean (that is, with 0 components). (c) Check that the total error is $(n-1)\sum_{j>k}\lambda_j$.

### Exercise 3.6 ⭐⭐ — A one-factor model (section 3.2)

Three questions about delivery speed have the correlations $r_{12}=0.48$, $r_{13}=0.40$, $r_{23}=0.30$. (a) Compute the loadings of a one-factor model, the communalities and the uniquenesses. (b) Which question is the best indicator of the factor? (c) What would happen if $r_{23}$ were $0.15$? What does this mean for the model?

### Exercise 3.7 ⭐⭐ — Invariance under rotation (section 3.2)

The loadings of a two-factor model for four questions are

$$\Lambda=\begin{pmatrix}0.7&0.3\\0.6&0.4\\0.2&0.8\\0.3&0.7\end{pmatrix}.$$

(a) Compute the communalities. (b) We apply a rotation of angle $\theta=30^\circ$: $\Lambda^*=\Lambda T$ with $T=\begin{pmatrix}\cos\theta&-\sin\theta\\\sin\theta&\cos\theta\end{pmatrix}$. Compute $\Lambda^*$ and check that the communalities and the matrix $\Lambda\Lambda^\top$ are unchanged. (c) Why does this prevent us from speaking of "the true value" of a loading?

### Exercise 3.8 ⭐⭐ — Cronbach's alpha (section 3.2)

A scale of three standardized questions has an average correlation of $0.5$ between questions. (a) Compute the variance of the sum of the three questions, then Cronbach's alpha. (b) How many questions with the same average correlation are needed to reach $\alpha\geq0.9$? Recall the Spearman–Brown formula: for standardized questions, $\alpha=\dfrac{k\,\bar r}{1+(k-1)\bar r}$.

### Exercise 3.9 ⭐⭐ — K-means: the local minimum trap (section 3.3)

Six order values (in tens of dollars): $2,\ 3,\ 4,\ 10,\ 12,\ 20$. We look for $k=2$ clusters. (a) Run Lloyd's algorithm from the centers $(2,\,20)$ and compute the final within-cluster variance $W$. (b) Start again from the centers $(2,\,10)$. (c) Compare the two solutions: what do you conclude about the algorithm?

### Exercise 3.10 ⭐⭐ — Silhouette (section 3.3)

For the partition $\{2,3,4\}$ and $\{10,12,20\}$ of exercise 3.9, compute by hand the silhouette of points $4$, $10$ and $20$, then the average silhouette (with code). Which point is the least well classified?

### Exercise 3.11 ⭐⭐ — Linkage criteria (section 3.3)

Four customers $A,B,C,D$ have the following pairwise distances: $AB=2$, $AC=5$, $AD=9$, $BC=3$, $BD=7$, $CD=4.5$. Build by hand the hierarchical clustering tree for **single**, **complete** and **average** linkage, giving the successive merges and their heights. Check with `scipy`.

### Exercise 3.12 ⭐⭐⭐ — Segments, or not? (section 3.3)

The owner wants customer segments based on only two criteria: the number of orders per year and the average order value (customers who have placed an order, standardized variables). (a) Compute the average silhouette of k-means for $k=2,\dots,6$. (b) Assess the stability of the split into $k=3$ (adjusted Rand index between the reference partition and those re-estimated on bootstrap samples). (c) What do you advise the owner? Write her a few sentences, without jargon.

### Exercise 3.13 ⭐⭐ — Discriminant analysis (section 3.5)

"Small" orders average \$40 and "large" orders \$55, with a standard deviation of \$10 in each group, and large orders make up 20% of all orders. (a) Above what amount does Bayes' rule (LDA with one variable) classify an order as "large"? (b) What is the posterior probability that a \$55 order is a large order? (c) Comment: is an order of \$55, equal to the mean of the "large" group, classified in that group?

### Exercise 3.14 ⭐⭐⭐ — Correspondence analysis (section 3.4)

A table crosses the channel (Social, Shop) with three classes of delivery time (short, medium, long):

| | short | medium | long |
|---|---|---|---|
| Social | 40 | 30 | 10 |
| Shop | 10 | 30 | 30 |

(a) Compute $\chi^2$ and the total inertia $\chi^2/n$. (b) How many nontrivial axes will the CA have? (c) Check with code that the sum of the inertias of the axes equals $\chi^2/n$, and say which class of delivery time is most associated with Social.

## Solutions

### Solution 3.1

(a) Means: $\bar x=6$, $\bar y=5$. Deviations: $x_c=(-2,-1,0,1,2)$ and $y_c=(-1,-2,1,2,0)$. Variances: $s_{xx}=10/4=2.5$, $s_{yy}=(1+4+1+4+0)/4=2.5$; covariance: $s_{xy}=(2+2+0+2+0)/4=1.5$. So $S=\begin{pmatrix}2.5&1.5\\1.5&2.5\end{pmatrix}$.

(b) $\det(S-\lambda I)=(2.5-\lambda)^2-1.5^2=0$ gives $\lambda=2.5\pm1.5$, that is, $\lambda_1=4$ and $\lambda_2=1$. For $\lambda_1=4$: $-1.5v_1+1.5v_2=0$, so $\mathbf v_1=(1,1)/\sqrt2$. For $\lambda_2=1$: $\mathbf v_2=(1,-1)/\sqrt2$.

(c) Total variance $=5$; the first component explains $4/5=80\%$ of it.

(d) $t_{i1}=(x_{c,i}+y_{c,i})/\sqrt2$: the sums $x_c+y_c$ are $(-3,-3,1,3,2)$, so the scores are

$$(-3,-3,1,3,2)/\sqrt2\approx(-2.12,\,-2.12,\,0.71,\,2.12,\,1.41).$$

Their variance is indeed $(9+9+1+9+4)/(2\times4)=32/8=4=\lambda_1$ ✓.

```python
import numpy as np
X = np.array([[4, 4], [5, 3], [6, 6], [7, 7], [8, 5]], dtype=float)
Xc = X - X.mean(axis=0)
S = np.cov(Xc, rowvar=False)
w, V = np.linalg.eigh(S)
o = np.argsort(w)[::-1]
w, V = w[o], V[:, o]
print("S =", S.tolist())
print("eigenvalues:", w.round(3), "| shares:", (w / w.sum()).round(3))
print("scores on PC1 (absolute values):", np.abs(Xc @ V[:, 0]).round(2))
```
<!--output-->
```text
S = [[2.5, 1.5], [1.5, 2.5]]
eigenvalues: [4. 1.] | shares: [0.8 0.2]
scores on PC1 (absolute values): [2.12 2.12 0.71 2.12 1.41]
```

### Solution 3.2

(a) For a standardized PCA, the total variance is the number of variables: $5$ (and it is indeed the sum $2.6+1.1+0.7+0.4+0.2=5$). (b) Shares: $52\%$, $22\%$, $14\%$, $8\%$, $4\%$; cumulative: $52,\ 74,\ 88,\ 96,\ 100\%$. (c) Kaiser keeps the eigenvalues $>1$: **two** components ($2.6$ and $1.1$). To reach 80%, **three** are needed (74% with two, 88% with three). (d) The two criteria answer different questions: Kaiser compares each component with "one original variable"; the 80% rule sets a target for how much variance to capture. Here the second component ($1.1$) is only just above the threshold of 1: this is where **parallel analysis** is useful, because it compares with what noise would do (noise often exceeds 1 for the second eigenvalue, as in 3.1.6).

```python
w = np.array([2.6, 1.1, 0.7, 0.4, 0.2])
print("total variance:", w.sum())
print("shares (%)    :", (100 * w / w.sum()).round(0))
print("cumulative (%):", (100 * w.cumsum() / w.sum()).round(0))
print("Kaiser (> 1)  :", int((w > 1).sum()), "| components for 80%:", int(np.argmax(w.cumsum() / w.sum() >= 0.8)) + 1)
```
<!--output-->
```text
total variance: 5.000000000000001
shares (%)    : [52. 22. 14.  8.  4.]
cumulative (%): [ 52.  74.  88.  96. 100.]
Kaiser (> 1)  : 2 | components for 80%: 3
```

### Solution 3.3

(a) Multiplying a variable by 100 multiplies its variance by $10{,}000$: spending, which already dominated, **crushes** everything else. The first component, which already explained $98.8\%$ of the variance in dollars, now explains practically $100\%$ (the code rounds to $1.0$) and points at spending. (b) With standardization, each variable is divided by its standard deviation: **changing the unit changes nothing** (the standardized variable is the same). The shares of variance are identical to those of 3.1.5.

```python
import pandas as pd
c = pd.read_csv("data/customers.csv")
cols = ["age", "orders_per_year", "average_order", "annual_spend", "tenure_months"]
X0 = c[cols].copy()
X1 = X0.copy(); X1["annual_spend"] = X1["annual_spend"] * 100        # in cents

def shares(M, standardize):
    M = (M - M.mean()) / M.std() if standardize else M - M.mean()
    w = np.sort(np.linalg.eigvalsh(np.cov(M.to_numpy(), rowvar=False)))[::-1]
    return w / w.sum()

print("not standardized, dollars:", shares(X0, False)[0].round(5))
print("not standardized, cents  :", shares(X1, False)[0].round(5))
print("standardized, dollars    :", shares(X0, True).round(3))
print("standardized, cents      :", shares(X1, True).round(3))
```
<!--output-->
```text
not standardized, dollars: 0.98789
not standardized, cents  : 1.0
standardized, dollars    : [0.442 0.214 0.194 0.125 0.025]
standardized, cents      : [0.442 0.214 0.194 0.125 0.025]
```

### Solution 3.4

(a) The columns of $Z$ are centered, so

$$\operatorname{Cov}(\mathbf t_i,\mathbf t_j)=\frac1{n-1}\mathbf v_i^\top Z^\top Z\,\mathbf v_j=\mathbf v_i^\top R\,\mathbf v_j=\lambda_j\,\mathbf v_i^\top\mathbf v_j$$

(because $R\mathbf v_j=\lambda_j\mathbf v_j$). The eigenvectors of a symmetric matrix can be chosen orthonormal: $\mathbf v_i^\top\mathbf v_j=\delta_{ij}$. Hence $\operatorname{Cov}(\mathbf t_i,\mathbf t_j)=\lambda_j\delta_{ij}$.

(b) $\operatorname{Cov}(\mathbf z_i,\mathbf t_j)=\frac1{n-1}\mathbf z_i^\top Z\mathbf v_j=(R\mathbf v_j)_i=\lambda_jv_{ij}$. Since $\operatorname{Var}(\mathbf z_i)=1$ and $\operatorname{Var}(\mathbf t_j)=\lambda_j$, the correlation is $\dfrac{\lambda_jv_{ij}}{1\times\sqrt{\lambda_j}}=v_{ij}\sqrt{\lambda_j}$.

(c)

```python
Z = ((X0 - X0.mean()) / X0.std()).to_numpy()
R = np.corrcoef(Z, rowvar=False)
w, V = np.linalg.eigh(R)
o = np.argsort(w)[::-1]
w, V = w[o], V[:, o]
T = Z @ V
print("variances of the scores:", T.var(axis=0, ddof=1).round(4))
print("eigenvalues            :", w.round(4))
corr_scores = np.corrcoef(T, rowvar=False)
print("largest correlation between two different scores:", np.abs(corr_scores - np.eye(5)).max().round(10))
cor_var_comp = np.array([[np.corrcoef(Z[:, i], T[:, j])[0, 1] for j in range(5)] for i in range(5)])
print("cor(variable, component) = v * sqrt(lambda)?", np.allclose(cor_var_comp, V * np.sqrt(w)))
```
<!--output-->
```text
variances of the scores: [2.2115 1.0702 0.9684 0.6256 0.1242]
eigenvalues            : [2.2115 1.0702 0.9684 0.6256 0.1242]
largest correlation between two different scores: 0.0
cor(variable, component) = v * sqrt(lambda)? True
```

### Solution 3.5

(a) We read the cumulative shares: $0.748$ with four components, $0.818$ with five: **five** are needed. That is a lot for eight questions, and it is instructive: here the 80% rule keeps far more components than Kaiser and parallel analysis, which keep two. The questionnaire contains two clear dimensions, but each question also has a large share of variance of its own (3.2). (b) The reconstruction with $k$ components has an error of $(n-1)\sum_{j>k}\lambda_j$; the RMSE per cell is $\sqrt{\text{error}/(np)}$. With $0$ components, we rebuild each cell as $0$ (the mean of the standardized variables) and the error is the total variance $(n-1)p$; the RMSE is then almost exactly $1$ (the standard deviation of the standardized variables). (c) Check with code: with two components, the RMSE falls from $1.000$ to $0.643$, and the total error ($4{,}007.5$) matches the formula exactly.

```python
q = pd.read_csv("data/satisfaction_survey.csv")
Q = q[[f"q{j}" for j in range(1, 9)]]
Zq = ((Q - Q.mean()) / Q.std()).to_numpy()
n, p = Zq.shape
w, V = np.linalg.eigh(np.corrcoef(Zq, rowvar=False))
o = np.argsort(w)[::-1]
w, V = w[o], V[:, o]

cumulative = (w / w.sum()).cumsum()
print("components for at least 80%:", int(np.argmax(cumulative >= 0.8)) + 1, "(cumulative shares:", cumulative.round(3).tolist(), ")")

for k in (0, 2):
    Vk = V[:, :k]
    error = ((Zq - Zq @ Vk @ Vk.T) ** 2).sum()
    print(f"k = {k}: total error = {error:.1f}, theory (n-1) x sum(discarded eigenvalues) = {(n - 1) * w[k:].sum():.1f}, RMSE per cell = {np.sqrt(error / (n * p)):.3f}")
```
<!--output-->
```text
components for at least 80%: 5 (cumulative shares: [0.35, 0.586, 0.675, 0.748, 0.818, 0.887, 0.946, 1.0] )
k = 0: total error = 9688.0, theory (n-1) x sum(discarded eigenvalues) = 9688.0, RMSE per cell = 1.000
k = 2: total error = 4007.5, theory (n-1) x sum(discarded eigenvalues) = 4007.5, RMSE per cell = 0.643
```

### Solution 3.6

(a) $\ell_1^2=\dfrac{r_{12}r_{13}}{r_{23}}=\dfrac{0.48\times0.40}{0.30}=0.64$, so $\ell_1=0.8$; $\ell_2=0.48/0.8=0.6$; $\ell_3=0.40/0.8=0.5$. Communalities: $0.64,\ 0.36,\ 0.25$. Uniquenesses: $0.36,\ 0.64,\ 0.75$. Check: $\ell_2\ell_3=0.30=r_{23}$ ✓. (b) Question 1: the highest loading ($0.8$) and the lowest uniqueness. (c) With $r_{23}=0.15$: $\ell_1^2=0.48\times0.40/0.15=1.28>1$. A communality greater than 1 is **impossible** (it would exceed the variance of the variable, giving a negative uniqueness $1-1.28=-0.28$): this is a **Heywood case**. It signals that the one-factor model is incompatible with these correlations (question 1 is too correlated with the other two, given how weakly they are correlated with each other), or that the sample is too small.

```python
for r23 in (0.30, 0.15):
    l1_squared = 0.48 * 0.40 / r23
    print(f"r23 = {r23}: l1^2 = {l1_squared:.2f}", "-> impossible (Heywood case)" if l1_squared > 1 else f"-> l1 = {np.sqrt(l1_squared):.2f}")
```
<!--output-->
```text
r23 = 0.3: l1^2 = 0.64 -> l1 = 0.80
r23 = 0.15: l1^2 = 1.28 -> impossible (Heywood case)
```

### Solution 3.7

(a) Communalities: $0.49+0.09=0.58$; $0.36+0.16=0.52$; $0.04+0.64=0.68$; $0.09+0.49=0.58$. (b) See the code: $\Lambda^*$ differs from $\Lambda$, but the communalities and $\Lambda\Lambda^\top$ are identical, since $\Lambda^*\Lambda^{*\top}=\Lambda TT^\top\Lambda^\top=\Lambda\Lambda^\top$. (c) Since the fit is strictly the same for every angle, the data **cannot choose** between "the loading of question 1 on factor 1 is $0.70$" and "it is $0.76$": only the rotation convention (varimax, etc.) fixes a value.

```python
Lam = np.array([[0.7, 0.3], [0.6, 0.4], [0.2, 0.8], [0.3, 0.7]])
th = np.deg2rad(30)
T = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
Lam2 = Lam @ T
print("communalities before:", (Lam**2).sum(axis=1).round(3))
print("communalities after :", (Lam2**2).sum(axis=1).round(3))
print("Lambda* =\n", Lam2.round(3))
print("same Lambda Lambda':", np.allclose(Lam @ Lam.T, Lam2 @ Lam2.T))
```
<!--output-->
```text
communalities before: [0.58 0.52 0.68 0.58]
communalities after : [0.58 0.52 0.68 0.58]
Lambda* =
 [[ 0.756 -0.09 ]
 [ 0.72   0.046]
 [ 0.573  0.593]
 [ 0.61   0.456]]
same Lambda Lambda': True
```

### Solution 3.8

(a) The variance of the sum of $k=3$ variables with variance 1 and covariance $0.5$ is $3+3\times2\times0.5=6$. Alpha: $\dfrac{3}{2}\Bigl(1-\dfrac36\Bigr)=0.75$. This agrees with Spearman–Brown: $\dfrac{3\times0.5}{1+2\times0.5}=0.75$ ✓. (b) Solve $\dfrac{0.5k}{1+0.5(k-1)}=0.9$, that is, $0.5k=0.9\,(0.5+0.5k)=0.45+0.45k$, so $0.05k=0.45$ and $k=9$. It takes **nine** questions with an average correlation of $0.5$ to reach $\alpha=0.9$: alpha increases with the length of the scale, which makes any comparison between scales of different lengths delicate.

```python
def alpha_std(k, r): return k * r / (1 + (k - 1) * r)
print("alpha, k = 3:", alpha_std(3, 0.5))
print("k for alpha >= 0.9:", next(k for k in range(2, 50) if alpha_std(k, 0.5) >= 0.9), "| alpha(k = 9) =", round(alpha_std(9, 0.5), 3))
```
<!--output-->
```text
alpha, k = 3: 0.75
k for alpha >= 0.9: 9 | alpha(k = 9) = 0.9
```

### Solution 3.9

(a) Centers $(2,\,20)$. *Assignment*: $2,3,4$ go with $2$; $10$ is $8$ away from $2$ and $10$ away from $20$: it goes with $2$; $12$ is $10$ away from $2$ and $8$ away from $20$: it goes with $20$. Clusters $\{2,3,4,10\}$ and $\{12,20\}$. *Update*: centers $4.75$ and $16$. *Assignment*: $10$ is $5.25$ away from $4.75$ and $6$ away from $16$; $12$ is $7.25$ and $4$ away: nothing changes. The end. The within-cluster variance is

$$W=(2.75^2+1.75^2+0.75^2+5.25^2)+(4^2+4^2)=38.75+32=70.75.$$

(b) Centers $(2,\,10)$: clusters $\{2,3,4\}$ and $\{10,12,20\}$; centers $3$ and $14$; nothing changes after that. $W=(1+0+1)+(16+4+36)=58$. (c) Both runs **converge**, but to two different solutions ($70.75$ and $58$): the second is better. Lloyd's algorithm finds only a **local minimum**, which depends on the initialization: hence the multiple restarts and k-means++.

```python
pts = np.array([2, 3, 4, 10, 12, 20.0])
for init in ([2.0, 20.0], [2.0, 10.0]):
    centers = np.array(init)
    while True:
        g = np.abs(pts[:, None] - centers[None, :]).argmin(axis=1)
        new = np.array([pts[g == j].mean() for j in range(2)])
        if np.allclose(new, centers):
            break
        centers = new
    W = sum(((pts[g == j] - centers[j]) ** 2).sum() for j in range(2))
    print(f"start {init} -> clusters {g.tolist()}, centers {centers.round(2).tolist()}, W = {W:.2f}")
```
<!--output-->
```text
start [2.0, 20.0] -> clusters [0, 0, 0, 0, 1, 1], centers [4.75, 16.0], W = 70.75
start [2.0, 10.0] -> clusters [0, 0, 0, 1, 1, 1], centers [3.0, 14.0], W = 58.00
```

### Solution 3.10

*Point 4* (cluster $\{2,3,4\}$): $a=(2+1)/2=1.5$; $b=(6+8+16)/3=10$; $s=(10-1.5)/10=0.85$. *Point 10* (cluster $\{10,12,20\}$): $a=(2+10)/2=6$; $b=(8+7+6)/3=7$; $s=(7-6)/7\approx0.143$. *Point 20*: $a=(10+8)/2=9$; $b=(18+17+16)/3=17$; $s=(17-9)/17\approx0.471$. Point **10** is the least well classified: it is almost equally far from the two clusters (its own cluster is stretched by the extreme point 20).

```python
from sklearn.metrics import silhouette_samples
s = silhouette_samples(pts.reshape(-1, 1), np.array([0, 0, 0, 1, 1, 1]))
print("silhouettes:", dict(zip(pts.astype(int).tolist(), s.round(3).tolist())))
print("average silhouette:", s.mean().round(3))
```
<!--output-->
```text
silhouettes: {2: 0.875, 3: 0.909, 4: 0.85, 10: 0.143, 12: 0.444, 20: 0.471}
average silhouette: 0.615
```

### Solution 3.11

*Single linkage* (smallest distance between clusters): merge $\{A,B\}$ at $2$; then $\{A,B\}$–$C$ is $\min(5,3)=3$, $\{A,B\}$–$D$ is $\min(9,7)=7$, $C$–$D$ is $4.5$: we merge $C$ with $\{A,B\}$ at height $3$; finally $D$ at height $\min(9,7,4.5)=4.5$. Heights: $2,\,3,\,4.5$ (a **chaining** effect: $A,B,C,D$ link up one after another).

*Complete linkage* (largest distance): $\{A,B\}$ at $2$; then $\{A,B\}$–$C$ is $\max(5,3)=5$, $\{A,B\}$–$D$ is $9$, $C$–$D$ is $4.5$: we merge $\{C,D\}$ at $4.5$; finally $\{A,B\}$–$\{C,D\}$ is $\max(5,9,3,7)=9$. Heights: $2,\,4.5,\,9$.

*Average linkage*: $\{A,B\}$ at $2$; $\{A,B\}$–$C$ is $(5+3)/2=4$, $\{A,B\}$–$D$ is $8$, $C$–$D$ is $4.5$: we merge $C$ with $\{A,B\}$ at $4$; then $D$ at $(9+7+4.5)/3\approx6.83$. Heights: $2,\,4,\,6.83$.

The **three trees differ**: single and average linkage attach $C$ to $\{A,B\}$ (at different heights), while complete linkage prefers to form $\{C,D\}$.

```python
from scipy.cluster.hierarchy import linkage
from scipy.spatial.distance import squareform
D = np.array([[0, 2, 5, 9], [2, 0, 3, 7], [5, 3, 0, 4.5], [9, 7, 4.5, 0]], dtype=float)
for m in ["single", "complete", "average"]:
    L = linkage(squareform(D), method=m)
    print(f"{m:9s}: merges (indices) = {L[:, :2].astype(int).tolist()}, heights = {L[:, 2].round(3).tolist()}")
```
<!--output-->
```text
single   : merges (indices) = [[0, 1], [2, 4], [3, 5]], heights = [2.0, 3.0, 4.5]
complete : merges (indices) = [[0, 1], [2, 3], [4, 5]], heights = [2.0, 4.5, 9.0]
average  : merges (indices) = [[0, 1], [2, 4], [3, 5]], heights = [2.0, 4.0, 6.833]
```

### Solution 3.12

Parts (a) and (b) are done with code, along with an indispensable point of comparison: the silhouette that a cloud **without any cluster** would obtain, with the same size and strong right skew (log-normal variables, skewed like the number of orders and the average order value). For (c), see the discussion below the code.

```python
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score

act = c[c["orders_per_year"] > 0]
Z2 = ((act[["orders_per_year", "average_order"]] - act[["orders_per_year", "average_order"]].mean())
      / act[["orders_per_year", "average_order"]].std()).to_numpy()

# control cloud: same size, skewed (log-normal) and correlated variables, but NO clusters
rng = np.random.default_rng(0)
control = np.exp(rng.multivariate_normal([0, 0], [[0.4, 0.15], [0.15, 0.3]], len(Z2)))
control = (control - control.mean(axis=0)) / control.std(axis=0)

rows = []
for k in range(2, 7):
    sil_real = silhouette_score(Z2, KMeans(n_clusters=k, n_init=10, random_state=0).fit(Z2).labels_)
    sil_control = silhouette_score(control, KMeans(n_clusters=k, n_init=10, random_state=0).fit(control).labels_)
    rows.append({"k": k, "silhouette (customers)": sil_real, "silhouette (cloud without clusters)": sil_control})
print(pd.DataFrame(rows).set_index("k").round(3).to_string())
```
<!--output-->
```text
   silhouette (customers)  silhouette (cloud without clusters)
k                                                             
2                   0.422                                0.511
3                   0.450                                0.496
4                   0.392                                0.420
5                   0.375                                0.416
6                   0.358                                0.390
```

Then the stability of the split into three clusters:

```python
ref = KMeans(n_clusters=3, n_init=10, random_state=0).fit(Z2)
rng = np.random.default_rng(4)
ari = []
for _ in range(30):
    idx = rng.integers(0, len(Z2), len(Z2))
    km = KMeans(n_clusters=3, n_init=3, random_state=int(rng.integers(10**6))).fit(Z2[idx])
    ari.append(adjusted_rand_score(ref.labels_, km.predict(Z2)))
print(f"stability (k = 3): mean ARI = {np.mean(ari):.3f}, minimum = {np.min(ari):.3f}")
```
<!--output-->
```text
stability (k = 3): mean ARI = 0.920, minimum = 0.824
```

(a) The average silhouette of the customers is highest at $k=3$ ($0.450$). This value falls in the "weak structure" zone ($0.25$ to $0.50$), and we might be tempted to conclude that there are three families. But the **control cloud**, which contains **no** clusters, gets a **higher silhouette at every $k$** ($0.511$ at $k=2$, $0.496$ at $k=3$). The explanation: strongly **skewed** variables (a long tail toward large values) lead k-means to cut the cloud into "dense core" / "tail" slices, and the silhouette rewards this split. **The moral: never read a silhouette on its own; you need a comparison value obtained on structureless data.** Here, the customers show no cluster structure beyond what simple skewness produces.

(b) The stability of the split into three clusters is good (mean ARI $0.92$, minimum $0.82$): the partition is reproducible. As in 3.3.5, **stability is not existence**: these are reproducible slices of a continuous cloud.

(c) *Advice to the owner:* "Your customers do not form distinct families based on their number of orders and order value: they are spread along a continuum, with many small customers and a few very big ones. For your follow-ups, you can still use three practical bands (low activity, regular, very active), as long as you see them as convenient markers, not as types of customers that really exist."

### Solution 3.13

(a) The threshold, in dollars, is

$$\frac{40+55}{2}+\frac{10^2}{55-40}\ln\frac{0.8}{0.2}=47.5+6.667\times1.386\approx56.74.$$

(b) The posterior probability, computed by the code, is about $0.435$:

$$\mathbb P(\text{large}\mid55)=\dfrac{0.2\,f_{55}(55)}{0.8\,f_{40}(55)+0.2\,f_{55}(55)}\approx0.435.$$

(c) **No**: although its amount equals the mean of the "large" group, the order is classified as "small" ($0.435<0.5$). Since large orders are four times rarer, it takes a higher amount (above \$56.74) to tip the decision: this is the effect of the prior probability (3.5.1).

```python
from scipy.stats import norm
mu0, mu1, sig, pi0 = 40, 55, 10, 0.8
threshold = (mu0 + mu1) / 2 + sig**2 / (mu1 - mu0) * np.log(pi0 / (1 - pi0))
print(f"decision threshold: ${threshold:.2f}")
for x in (50, 55, 60):
    a = pi0 * norm.pdf(x, mu0, sig); b = (1 - pi0) * norm.pdf(x, mu1, sig)
    print(f"order of ${x}: P(large order | x) = {b / (a + b):.3f}")
```
<!--output-->
```text
decision threshold: $56.74
order of $50: P(large order | x) = 0.267
order of $55: P(large order | x) = 0.435
order of $60: P(large order | x) = 0.620
```

### Solution 3.14

(a) $n=150$; row margins $80$ and $70$; column margins $50$, $60$, $40$. Expected counts: $\frac{80\times50}{150}\approx26.67$, $\frac{80\times60}{150}=32$, $\frac{80\times40}{150}\approx21.33$ for Social, and $23.33$, $28$, $18.67$ for the shop. Then

$$\chi^2=\frac{13.33^2}{26.67}+\frac{2^2}{32}+\frac{11.33^2}{21.33}+\frac{13.33^2}{23.33}+\frac{2^2}{28}+\frac{11.33^2}{18.67}$$

$$\approx6.67+0.13+6.02+7.62+0.14+6.88\approx27.5,$$

and the total inertia is $\chi^2/n\approx0.183$. (b) A $2\times3$ table has $\min(2,3)-1=1$ nontrivial axis. (c) See the code; the class of delivery time closest to the Social channel on the axis is "short" (Social has $50\%$ short delivery times, versus $14\%$ for the shop).

```python
from scipy import stats
N = np.array([[40, 30, 10], [10, 30, 30]], dtype=float)
chi2 = stats.chi2_contingency(N, correction=False)[0]
P = N / N.sum(); r, cc = P.sum(axis=1), P.sum(axis=0)
S = (P - np.outer(r, cc)) / np.sqrt(np.outer(r, cc))
U, sv, Vt = np.linalg.svd(S, full_matrices=False)
F = (U / np.sqrt(r)[:, None]) * sv
G = (Vt.T / np.sqrt(cc)[:, None]) * sv
print("chi-squared =", round(chi2, 2), "| chi-squared / n =", round(chi2 / N.sum(), 4))
print("inertias of the axes:", (sv**2).round(4), "| sum:", (sv**2).sum().round(4))
print("axis 1, rows   :", pd.Series(F[:, 0], index=["Social", "Shop"]).round(3).to_dict())
print("axis 1, columns:", pd.Series(G[:, 0], index=["short", "medium", "long"]).round(3).to_dict())
```
<!--output-->
```text
chi-squared = 27.46 | chi-squared / n = 0.183
inertias of the axes: [0.183 0.   ] | sum: 0.183
axis 1, rows   : {'Social': -0.4, 'Shop': 0.457}
axis 1, columns: {'short': -0.535, 'medium': 0.067, 'long': 0.568}
```


---

# Chapter 4: Time Series — exercises and applications

> 🧭 This workbook chapter goes with chapter 4 of the book. It contains **four guided applications** (forecasting 2026, programming the Kalman filter, writing a Prophet-style model, rolling-origin validation) and **thirteen solved exercises**. The data are those of the book: `data/monthly_sales.csv` (120 months of revenue and number of orders, with the indicators `promo` and `covid`). Try by hand or on paper first, then check with code, and only then read the solution. ⭐ = direct application, ⭐⭐ = requires some reasoning, ⭐⭐⭐ = synthesis.

The chapter is **self-contained**: the block below prepares the data and the imports shared by everything that follows.

```python
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import statsmodels.api as sm
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.statespace.sarimax import SARIMAX

sales = pd.read_csv("data/monthly_sales.csv", parse_dates=["month"]).set_index("month")
sales.index.freq = "MS"
y = np.log(sales["revenue"])                         # we model the logarithm of revenue
X = sales[["promo", "covid"]].astype(float)          # known explanatory variables
train, test = y[:"2023-12"], y["2024-01":]           # 96 months to learn from, 24 test months
```

## Applications

### Application 4.1 — The sales of 2026

**Context.** The owner is preparing the budget for 2026, and wants the forecast **month by month**, with a range, and the **total for the year** with its uncertainty. We take up the model selected in section 4.3 of the book, the SARIMAX$(1,0,0)(0,1,1)_{12}$ with a linear trend and the variables `promo` and `covid`, fitted this time on all **120** available months.

**Step 1: forecast 2026 month by month.** A model with explanatory variables requires their future values: we assume no crisis (`covid` at zero) and one promotion in December (decided by the owner).

```python
X_2026 = pd.DataFrame({"promo": [0.0] * 11 + [1.0], "covid": [0.0] * 12},
                      index=pd.date_range("2026-01-01", periods=12, freq="MS"))
final = SARIMAX(y, exog=X, order=(1, 0, 0), seasonal_order=(0, 1, 1, 12), trend="ct").fit(disp=False, maxiter=300)
pf = final.get_forecast(12, exog=X_2026)
ci = np.asarray(pf.conf_int(alpha=0.05))                 # 95% interval, on the log scale
summary = pd.DataFrame({"forecast ($)": np.exp(pf.predicted_mean.values), "95% CI low": np.exp(ci[:, 0]), "95% CI high": np.exp(ci[:, 1])},
                       index=X_2026.index.strftime("%Y-%m")).round(0).astype(int)
print(summary.to_string())
```
<!--output-->
```text
         forecast ($)  95% CI low  95% CI high
2026-01          1414        1214         1648
2026-02          1694        1434         2001
2026-03          2130        1799         2522
2026-04          2207        1863         2614
2026-05          2495        2106         2956
2026-06          2881        2431         3413
2026-07          2864        2418         3393
2026-08          2637        2226         3124
2026-09          2067        1745         2449
2026-10          1873        1581         2219
2026-11          2602        2197         3083
2026-12          4195        3541         4970
```

We return to dollars through the exponential (section 4.3.2 of the book: this gives the **median**, and the bounds transform without difficulty). The January dip, the summer plateau and the December peak stand out clearly.

**Step 2: the total for the year, by simulation.** The errors of the twelve months are **correlated**, but not perfectly: we can neither add up the monthly bounds nor treat the months as independent. So we draw 2,000 plausible future trajectories from the model (drawing the initial state and the shocks ourselves, so that the result is reproducible) and add up the 12 months of each.

```python
a_end = final.predicted_state[:, -1]                      # distribution of the hidden state just after the last observation
P_end = final.predicted_state_cov[:, :, -1]
sigma = np.sqrt(final.params["sigma2"])

def one_trajectory(seed):
    rng = np.random.default_rng(seed)
    state0 = rng.multivariate_normal(a_end, P_end, method="eigh")
    shocks = rng.normal(0, sigma, size=(12, 1))
    return final.simulate(12, measurement_shocks=np.zeros((12, 1)), state_shocks=shocks, initial_state=state0,
                          anchor="end", exog=X_2026).values

totals = np.exp(np.array([one_trajectory(k) for k in range(2000)]).T).sum(axis=0)
total_2025 = sales["revenue"]["2025-01":"2025-12"].sum()
p10, p50, p90 = np.percentile(totals, [10, 50, 90])
p025, p975 = np.percentile(totals, [2.5, 97.5])
print(f"observed 2025 total: ${total_2025:,.0f}")
print(f"forecast 2026 total: median ${p50:,.0f} | 80% interval [{p10:,.0f}, {p90:,.0f}] | 95% interval [{p025:,.0f}, {p975:,.0f}]")
print(f"forecast growth over 2025: {100 * (p50 / total_2025 - 1):+.1f}%")
```
<!--output-->
```text
observed 2025 total: $27,630
forecast 2026 total: median $29,169 | 80% interval [27,823, 30,597] | 95% interval [27,073, 31,397]
forecast growth over 2025: +5.6%
```

The 80% range is a good budgeting tool: "in eight cases out of ten, the year will fall between these two amounts". It assumes that the structure observed from 2016 to 2025 continues.

**Step 3: a scenario.** What happens to December if the owner gives up the promotion? We only need to change the future explanatory variable.

```python
X_without = X_2026.copy()
X_without.loc["2026-12-01", "promo"] = 0.0
without = final.get_forecast(12, exog=X_without).predicted_mean
with_promo = pf.predicted_mean
print(f"December 2026: ${np.exp(with_promo.iloc[-1]):,.0f} with the promotion, ${np.exp(without.iloc[-1]):,.0f} without")
print(f"ratio without / with: {np.exp(without.iloc[-1] - with_promo.iloc[-1]):.3f}")
```
<!--output-->
```text
December 2026: $4,195 with the promotion, $3,896 without
ratio without / with: 0.929
```

> **Your turn.** (1) Redo step 1 assuming **two** promotions (June and December). (2) Is a new COVID-like shock lasting three months in 2026 inside the intervals? What would you have to change to handle it? (3) Compare the yearly median with the one given by the seasonal naive with drift (section 4.3.4 of the book).

### Application 4.2 — The Kalman filter in numpy

**Context.** The book (section 4.5) describes the Kalman filter of a local level: a belief $\mathcal N(a,P)$ about the level, which alternates **prediction** (the uncertainty grows) and **update** (we correct by a fraction $K$ of the surprise). You will program it, compare it with `statsmodels`, estimate variances, and find exponential smoothing again.

**Step 1: the function.** It also handles missing observations (`NaN`): in that case, we predict without updating. It accumulates the Gaussian log-likelihood of the innovations.

```python
def kalman_local_level(y, s2_eps, s2_eta, a0, P0):
    """Kalman filter of the local level. (a0, P0) = belief about the level BEFORE the first observation."""
    n = len(y)
    out = {k: np.zeros(n) for k in ["a_pred", "P_pred", "F", "K", "v", "a_filt", "P_filt"]}
    a, P, loglik = a0, P0, 0.0
    for t in range(n):
        out["a_pred"][t], out["P_pred"][t] = a, P
        if np.isnan(y[t]):                                    # missing observation: no update
            out["F"][t] = out["K"][t] = out["v"][t] = np.nan
            a_f, P_f = a, P
        else:
            F = P + s2_eps                                    # variance of the innovation
            v_t = y[t] - a                                    # innovation (surprise)
            K = P / F                                         # Kalman gain
            a_f, P_f = a + K * v_t, P * (1 - K)
            loglik += -0.5 * (np.log(2 * np.pi * F) + v_t ** 2 / F)
            out["F"][t], out["K"][t], out["v"][t] = F, K, v_t
        out["a_filt"][t], out["P_filt"][t] = a_f, P_f
        a, P = a_f, P_f + s2_eta                              # prediction for the next date
    out["loglik"] = loglik
    return out
```

**Step 2: check it.** First on the book's example worked by hand ($\sigma_\varepsilon^2=4$, $\sigma_\eta^2=1$, initial belief $\mathcal N(100,5)$, observations 103, 101, 106), then against `statsmodels`.

```python
from statsmodels.tsa.statespace.structural import UnobservedComponents

obs = np.array([103.0, 101.0, 106.0])
r = kalman_local_level(obs, s2_eps=4.0, s2_eta=1.0, a0=100.0, P0=5.0)
print(pd.DataFrame({k: r[k] for k in ["a_pred", "P_pred", "F", "K", "v", "a_filt", "P_filt"]}, index=[1, 2, 3]).round(4).to_string())

mod = UnobservedComponents(obs, level="llevel")
mod.ssm.initialize_known(np.array([100.0]), np.array([[5.0]]))
mod.ssm.loglikelihood_burn = 0                    # by default, statsmodels ignores the first term of the likelihood
res_sm = mod.smooth([4.0, 1.0])                   # variances: irregular (4), level (1)
print("\nstatsmodels filtered state:", res_sm.filtered_state[0].round(4))
print("log-likelihood: numpy =", round(r["loglik"], 4), "| statsmodels =", round(res_sm.llf, 4))
```
<!--output-->
```text
     a_pred  P_pred       F       K       v    a_filt  P_filt
1  100.0000  5.0000  9.0000  0.5556  3.0000  101.6667  2.2222
2  101.6667  3.2222  7.2222  0.4462 -0.6667  101.3692  1.7846
3  101.3692  2.7846  6.7846  0.4104  4.6308  103.2698  1.6417

statsmodels filtered state: [101.6667 101.3692 103.2698]
log-likelihood: numpy = -7.9124 | statsmodels = -7.9124
```

**Step 3: estimate the variances.** On a simulated local level of 200 points (programmed variances: 4 for the observation noise, 1 for the level), we estimate them by maximum likelihood.

```python
rng = np.random.default_rng(5)
n = 200
level = 100 + np.cumsum(rng.normal(0, 1.0, n))                # sigma_eta = 1
y_sim = level + rng.normal(0, 2.0, n)                         # sigma_eps = 2
fitted = UnobservedComponents(y_sim, level="llevel").fit(disp=False)
print(pd.DataFrame({"programmed": [4.0, 1.0], "estimated": fitted.params, "std error": fitted.bse},
                   index=["variance of the observation noise", "variance of the level"]).round(3).to_string())
```
<!--output-->
```text
                                   programmed  estimated  std error
variance of the observation noise         4.0      3.051      0.445
variance of the level                     1.0      1.453      0.382
```

**Step 4: the steady state and exponential smoothing.** The gain $K_t$ settles; once it is constant, the filter is exponential smoothing with parameter $\alpha=K_\infty$. For $\sigma_\varepsilon^2=4$ and $\sigma_\eta^2=1$, the steady-state predicted variance is $p=(1+\sqrt{17})/2$ and $K_\infty=p/(p+4)$.

```python
r = kalman_local_level(y_sim, 4.0, 1.0, a0=100.0, P0=25.0)
p = (1 + np.sqrt(17)) / 2
alpha = p / (p + 4)
print("final gain of the filter:", round(r["K"][-1], 5), "| theory p/(p+4):", round(alpha, 5))

smoothed = np.zeros(n)
smoothed[0] = r["a_filt"][0]
for t in range(1, n):
    smoothed[t] = alpha * y_sim[t] + (1 - alpha) * smoothed[t - 1]
print("largest gap between exponential smoothing and filter, after 30 steps:", f"{np.abs(smoothed[30:] - r['a_filt'][30:]).max():.1e}")
```
<!--output-->
```text
final gain of the filter: 0.39039 | theory p/(p+4): 0.39039
largest gap between exponential smoothing and filter, after 30 steps: 2.2e-07
```

> **Your turn.** (1) Erase 20 consecutive observations of `y_sim` (replace them with `np.nan`) and look at how the uncertainty `P_filt` evolves in the gap. (2) Vary the ratio $q=\sigma_\eta^2/\sigma_\varepsilon^2$ and plot $K_\infty$ as a function of $q$.

### Application 4.3 — A Prophet-style model written by hand

**Context.** Prophet (section 4.6 of the book) is an additive model: piecewise linear trend, Fourier seasonality, regressors. It is not installed here, but the same model can be written as a **penalized regression**: least squares with a term $\lambda\sum\delta_j^2$ on the changes of slope. You will build it and choose its two settings (the number $K$ of harmonics and the penalty $\lambda$) **on the training data alone**.

**Step 1: the design matrix.** Unpenalized columns: constant, time, Fourier harmonics, `promo`, `covid`; penalized columns: one change of slope at each of the 20 candidate changepoints.

```python
time = np.arange(120.0)                                        # 0 = January 2016
month_num = sales.index.month.values.astype(float)
Xv = X.values

def design_columns(i_t, i_month, K, changepoints, promo, covid):
    t = i_t / 120.0
    fourier = []
    for k in range(1, K + 1):
        for f in (np.sin, np.cos):
            c = f(2 * np.pi * k * i_month / 12)
            if np.abs(c).max() > 1e-9:                         # for k = 6, sin(pi m) is zero: drop it
                fourier.append(c)
    base = [np.ones_like(t), t] + fourier + [promo, covid]
    hinges = [np.maximum(0.0, t - s / 120.0) for s in changepoints]
    return np.column_stack(base + hinges), len(base)          # (matrix, number of UNpenalized columns)
```

**Step 2: the penalized fit and the forecast.** We stack $\sqrt{\lambda}$ times the penalty under the design matrix: ordinary least squares on the stacked matrix is penalized least squares (a stable method, with no matrix to invert).

```python
def fit_predict(y_tr, i_tr, i_fc, m_tr, m_fc, X_tr, X_fc, K, lam, n_cp=20):
    changepoints = np.linspace(6, 0.85 * len(i_tr), n_cp)     # candidate changepoints
    A, nb = design_columns(i_tr, m_tr, K, changepoints, X_tr[:, 0], X_tr[:, 1])
    B, _ = design_columns(i_fc, m_fc, K, changepoints, X_fc[:, 0], X_fc[:, 1])
    pen = np.zeros(A.shape[1])
    pen[nb:] = 1.0                                             # only the changes of slope are penalized
    A_aug = np.vstack([A, np.sqrt(lam) * np.diag(pen)])
    y_aug = np.r_[y_tr, np.zeros(A.shape[1])]
    beta = np.linalg.lstsq(A_aug, y_aug, rcond=None)[0]
    return B @ beta, A @ beta
```

**Step 3: choose $K$ and $\lambda$ by validation.** We train on the first 72 months and evaluate on the next 24 (the 2024-2025 test stays untouched).

```python
import itertools
rows = []
for K, lam in itertools.product((1, 2, 3, 4, 5, 6), (0.001, 0.01, 0.1, 1, 10)):
    f, _ = fit_predict(train.values[:72], time[:72], time[72:96], month_num[:72], month_num[72:96], Xv[:72], Xv[72:96], K, lam)
    rows.append({"K": K, "lambda": lam, "RMSE": np.sqrt(np.mean((train.values[72:96] - f) ** 2))})
grid = pd.DataFrame(rows)
print(grid.pivot(index="K", columns="lambda", values="RMSE").round(3).to_string())
best = grid.sort_values("RMSE").iloc[0]
K_opt, lam_opt = int(best["K"]), float(best["lambda"])
print(f"\nselected setting: K = {K_opt}, lambda = {lam_opt} (validation RMSE: {best['RMSE']:.3f})")
```
<!--output-->
```text
lambda  0.001   0.010   0.100   1.000   10.000
K                                             
1        0.386   0.347   0.323   0.307   0.293
2        0.294   0.284   0.277   0.271   0.260
3        0.183   0.190   0.197   0.199   0.192
4        0.133   0.125   0.133   0.145   0.141
5        0.139   0.096   0.099   0.112   0.110
6        0.153   0.094   0.090   0.104   0.103

selected setting: K = 6, lambda = 0.1 (validation RMSE: 0.090)
```

**Step 4: fit on the 96 months and forecast the test set.**

```python
f_test, fitted_train = fit_predict(train.values, time[:96], time[96:], month_num[:96], month_num[96:], Xv[:96], Xv[96:], K_opt, lam_opt)
print("RMSE (log) over the 24 test months:", round(np.sqrt(np.mean((test.values - f_test) ** 2)), 4),
      "| bias (y - forecast):", round(float(np.mean(test.values - f_test)), 4))
print("fitting RMSE on the training data:", round(np.sqrt(np.mean((train.values - fitted_train) ** 2)), 4))
```
<!--output-->
```text
RMSE (log) over the 24 test months: 0.0801 | bias (y - forecast): 0.0173
fitting RMSE on the training data: 0.0679
```

> **Your turn.** (1) Why does $K=6$ leave "nothing to smooth" on monthly data? (How many seasonal parameters does that make?) (2) Remove the penalty (`lam=0`): what happens to the forecast? (3) Replace the penalty with $\lambda\sum|\delta_j|$ (like the Lasso in section 1.5 of the book), with the help of `sklearn.linear_model.Lasso`.

### Application 4.4 — Rolling-origin validation

**Context.** A single 24-month split gives a noisy ranking. **Rolling-origin validation** (section 4.3.6 of the book) starts over several times, moving the origin forward: at each date $T$, we fit on the data up to $T$, forecast the next 12 months and measure the error. You will compare the seasonal naive, the naive with drift and two models of section 4.2.

**Step 1: the forecasters.** Each function takes the origin `i` (number of known months) and returns the forecast for the next 12 months, on the log scale.

```python
H = 12
origins = list(range(96, 109))                          # 13 origins: end of December 2023, ..., end of December 2024

def fc_naive(i):                                        # same month last year
    return y.iloc[i - 12:i - 12 + H].values

def fc_drift(i):                                        # the same, plus the mean yearly growth
    tr = y.iloc[:i]
    gi = (tr - tr.shift(12)).mean()
    return np.array([tr.iloc[-12 + (h % 12)] + gi * (1 + h // 12) for h in range(H)])

def fc_model_A(i):
    m = SARIMAX(y.iloc[:i], exog=X.iloc[:i], order=(1, 1, 1), seasonal_order=(0, 1, 1, 12)).fit(disp=False)
    return m.forecast(H, exog=X.iloc[i:i + H]).values

def fc_model_B(i):
    m = SARIMAX(y.iloc[:i], exog=X.iloc[:i], order=(1, 0, 0), seasonal_order=(0, 1, 1, 12), trend="ct").fit(disp=False, maxiter=300)
    return m.forecast(H, exog=X.iloc[i:i + H]).values
```

**Step 2: the contest.** We compute the forecasts at each origin, then the error (RMSE on the log scale), overall and at horizons 1 and 12.

```python
functions = {"seasonal naive": fc_naive, "seasonal naive + drift": fc_drift,
             "A: SARIMAX(1,1,1)(0,1,1)": fc_model_A, "B: (1,0,0)(0,1,1) + trend": fc_model_B}
P = {name: np.array([f(i) for i in origins]) for name, f in functions.items()}      # shape (13 origins, 12 horizons)
actual = np.array([y.iloc[i:i + H].values for i in origins])

rows = []
for name, f in P.items():
    e = actual - f
    rows.append({"model": name, "overall RMSE": np.sqrt((e ** 2).mean()), "h = 1": np.sqrt((e[:, 0] ** 2).mean()),
                 "h = 12": np.sqrt((e[:, 11] ** 2).mean()), "bias": e.mean()})
print(pd.DataFrame(rows).set_index("model").sort_values("overall RMSE").round(4).to_string())
```
<!--output-->
```text
                           overall RMSE   h = 1  h = 12    bias
model                                                          
B: (1,0,0)(0,1,1) + trend        0.0670  0.0712  0.0889  0.0037
A: SARIMAX(1,1,1)(0,1,1)         0.0763  0.0737  0.0890 -0.0416
seasonal naive + drift           0.0839  0.0753  0.1052 -0.0175
seasonal naive                   0.1081  0.1213  0.1264  0.0707
```

**Step 3: a combination.** Is the average of the forecasts of A and B better than each of them?

```python
comb = (P["A: SARIMAX(1,1,1)(0,1,1)"] + P["B: (1,0,0)(0,1,1) + trend"]) / 2
print("RMSE of the combination A+B:", round(np.sqrt(((actual - comb) ** 2).mean()), 4))
```
<!--output-->
```text
RMSE of the combination A+B: 0.0662
```

> **Your turn.** (1) Add model C of section 4.2.7 of the book (regression on trend, months and explanatory variables, AR(1) errors). (2) The chosen origins are those of the test period: what precaution does the book recommend? (3) Plot the RMSE by horizon for each method.


## Exercises

### Exercise 4.1 ⭐ — Autocorrelation by hand (section 4.1.4)

Six weekly revenue figures (in hundreds of \$): $8,\ 6,\ 9,\ 5,\ 7,\ 4$. Compute by hand the autocorrelations $r_1$ and $r_2$. What sign did you expect for $r_1$ from looking at the series, and why?

### Exercise 4.2 ⭐ — Stationary or not? (section 4.1.3)

For each process ($\varepsilon_t$ is a white noise), say whether it is stationary and, if not, which remedy to apply: (a) $Y_t=5+\varepsilon_t$; (b) $Y_t=Y_{t-1}+\varepsilon_t$; (c) $Y_t=0.9\,Y_{t-1}+\varepsilon_t$; (d) $Y_t=2t+\varepsilon_t$; (e) $Y_t=1.1\,Y_{t-1}+\varepsilon_t$.

### Exercise 4.3 ⭐ — Forecasting with an AR(1) (sections 4.2.2 and 4.3.1)

A process follows $Y_t-10=0.8\,(Y_{t-1}-10)+\varepsilon_t$ with $\sigma=2$. (a) What are its variance and the autocorrelations $\rho(1),\rho(2),\rho(3)$? (b) We observe $Y_T=14$: give the forecasts 1, 2 and 3 steps ahead, with the half-widths of the 95% intervals.

### Exercise 4.4 ⭐⭐ — MA(1) and invertibility (section 4.2.2)

(a) Compute $\rho(1)$ for $\theta=0.8$, then for $\theta=1.25$. What do you notice? (b) Show that an MA(1) can never have $|\rho(1)|>0.5$. If you observe $r_1=0.6$ on a long series, what do you conclude?

### Exercise 4.5 ⭐⭐ — Ljung-Box by hand (section 4.1.5)

On $n=50$ residuals, we find $r_1=0.30$ and $r_2=0.20$. Compute $Q(2)$ and its p-value (hint: for 2 degrees of freedom, $P(\chi^2_2>x)=e^{-x/2}$). What do you conclude?

### Exercise 4.6 ⭐⭐ — From logarithms to dollars (section 4.3.2)

A model forecasts $\log(\text{revenue})=7.60$ for December, with a forecast standard error of $0.08$. Give the **median** forecast in dollars, the forecast of the **mean**, and the 95% forecast interval.

### Exercise 4.7 ⭐⭐ — MASE and MAPE (section 4.3.4)

On the training data, the seasonal naive has an MAE of \$150. Model A has an MAE of \$120 on the test set, and model B of \$160. (a) Compute the MASEs. (b) Why is the MAPE dangerous when an actual value is zero? (c) Why does it favor forecasts that are too low?

### Exercise 4.8 ⭐⭐ — Identifying a model (sections 4.2.1 and 4.2.4)

Three series of 300 points, $X$, $Y$ and $Z$, were simulated with different ARMA models. Here are their autocorrelations and partial autocorrelations. For each one, **identify** the most likely model (type and order), then check with the information criteria. (To play fair, do not read the line `mystery = ...` of the code: it contains the answer.)

```python
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.api as sm
from statsmodels.tsa.arima_process import ArmaProcess
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.stattools import acf, pacf

mystery = {"X": ([1, -0.75], [1]), "Y": ([1], [1, 0.7, 0.5]), "Z": ([1, -0.5, -0.3], [1])}
series = {name: ArmaProcess(ar, ma).generate_sample(300, distrvs=np.random.default_rng(100 + j).standard_normal)
          for j, (name, (ar, ma)) in enumerate(mystery.items())}
band = 1.96 / np.sqrt(300)
print("confidence band: +/-", round(band, 3))
for name, s in series.items():
    print(f"series {name}: ACF  lags 1-6:", acf(s, nlags=6, fft=False)[1:].round(2))
    print(f"          PACF lags 1-6:", pacf(s, nlags=6, method="ols")[1:].round(2))
```
<!--output-->
```text
confidence band: +/- 0.113
series X: ACF  lags 1-6: [0.73 0.58 0.43 0.28 0.2  0.12]
          PACF lags 1-6: [ 0.74  0.1  -0.05 -0.1   0.03 -0.03]
series Y: ACF  lags 1-6: [ 0.6   0.17 -0.19 -0.25 -0.23 -0.17]
          PACF lags 1-6: [ 0.6  -0.28 -0.27  0.1  -0.12 -0.12]
series Z: ACF  lags 1-6: [0.69 0.57 0.48 0.36 0.29 0.28]
          PACF lags 1-6: [ 0.69  0.19  0.08 -0.07 -0.    0.09]
```

### Exercise 4.9 ⭐⭐⭐ — Over-differencing, in theory (section 4.1.6)

Let $Y_t$ be a stationary AR(1) with coefficient $\varphi$, and $W_t=Y_t-Y_{t-1}$. (a) Compute $\operatorname{Var}(W_t)$ and $\operatorname{Cov}(W_t,W_{t-1})$ in terms of $\gamma(0)$ and $\varphi$, then show that $\rho_W(1)=-\dfrac{1-\varphi}{2}$. (b) What does this give for $\varphi=0$? for $\varphi\to1$? Interpret. (c) Check by simulation for $\varphi=0.5$ and $\varphi=0.9$.

### Exercise 4.10 ⭐⭐⭐ — The Kalman filter by hand (section 4.5.2)

A local level has variances $\sigma_\varepsilon^2=9$ (observation) and $\sigma_\eta^2=3$ (level), with an initial belief $\mathcal N(50,\,12)$ before the first measurement. We observe $y_1=56$, then $y_2=52$. (a) Compute by hand the gains $K_1,K_2$, the filtered levels $a_{1|1},a_{2|2}$ and their variances. (b) What is the steady-state gain? (c) Which exponential smoothing parameter does this correspond to?

### Exercise 4.11 ⭐⭐⭐ — Spurious regression and its remedy (section 4.4.2)

Two independent random walks of 200 points are regressed on each other. (a) What share of regressions "significant" at 5% do you expect, in levels? (b) Show by simulation that the regression **of the differences** $\Delta a_t$ on $\Delta b_t$ gives back the correct 5% rate. (c) Why does this remedy work, and what information do we lose?

### Exercise 4.12 ⭐⭐ — GARCH by hand (section 4.4.3)

A GARCH(1,1) has parameters $\omega=0.1$, $\alpha=0.2$, $\beta=0.7$. (a) What is the long-run variance? (b) Yesterday, $\varepsilon_{t-1}=2$ and $\sigma_{t-1}^2=1.5$: what is $\sigma_t^2$? (c) What is the forecast of $\sigma_{t+1}^2$? (d) In how many steps is the excess variance (above the long-run variance) halved?

### Exercise 4.13 ⭐⭐⭐ — The full contest on another series (section 4.3)

Apply the approach of 4.3 to the series `orders` (number of orders per month): work on the log scale, train on 2016-2023, forecast 2024-2025 with (i) the seasonal naive with drift and (ii) a SARIMAX$(1,0,0)(0,1,1)_{12}$ with trend and the variables `promo` and `covid`. Compute the MASE (in number of orders) of each. Does the model beat the benchmark? What do you think of the accuracy that can be reached on this series, which is noisier than revenue?

## Solutions

### Solution 4.1

Mean $=39/6=6.5$; deviations: $1.5,\ -0.5,\ 2.5,\ -1.5,\ 0.5,\ -2.5$; sum of squares: $2.25+0.25+6.25+2.25+0.25+6.25=17.5$. **Lag 1**: products $(-0.5)(1.5)=-0.75$; $(2.5)(-0.5)=-1.25$; $(-1.5)(2.5)=-3.75$; $(0.5)(-1.5)=-0.75$; $(-2.5)(0.5)=-1.25$; sum $-7.75$, so $r_1=-7.75/17.5\approx-0.443$. **Lag 2**: $(2.5)(1.5)=3.75$; $(-1.5)(-0.5)=0.75$; $(0.5)(2.5)=1.25$; $(-2.5)(-1.5)=3.75$; sum $9.5$, so $r_2\approx0.543$. We expected a **negative** $r_1$: the series zigzags (high, low, high, low) around its mean, and a zigzag means a negative correlation between two consecutive weeks and a positive one two weeks apart. With only six points, these values are very uncertain (a band of $\pm0.8$).

```python
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd

def manual_acf(x, k):
    d = np.asarray(x, float) - np.mean(x)
    return (d[:len(d) - k] * d[k:]).sum() / (d ** 2).sum()

x = [8, 6, 9, 5, 7, 4]
print("r1 =", round(manual_acf(x, 1), 4), "| r2 =", round(manual_acf(x, 2), 4), "| band 1.96/sqrt(6) =", round(1.96 / np.sqrt(6), 2))
```
<!--output-->
```text
r1 = -0.4429 | r2 = 0.5429 | band 1.96/sqrt(6) = 0.8
```

### Solution 4.2

(a) **Stationary**: mean 5, variance $\sigma^2$, no memory. (b) **Random walk**: not stationary ($\operatorname{Var}=t\sigma^2$); remedy: **take differences**. (c) **Stationary** ($|\varphi|=0.9<1$), but very persistent: the memory decays slowly ($\rho(k)=0.9^k$), and on a short sample it is easily mistaken for a unit root (this is the low power of 4.1.6). (d) **Not stationary**: the mean $2t$ changes; remedy: **remove the trend** (regression on $t$), because the trend is deterministic, not stochastic (differencing would work too, but would over-difference). (e) **Explosive** ($|\varphi|>1$): not stationary, and no simple transformation "repairs" it; this is rare in practice.

```python
rng = np.random.default_rng(3)
n = 400
e = rng.normal(size=n)
def generate(phi, trend=0.0, start=0.0):
    y = np.zeros(n); y[0] = start
    for t in range(1, n):
        y[t] = phi * y[t - 1] + e[t] + trend * t
    return y
cases = {"(a) 5 + noise": 5 + e, "(b) random walk": generate(1.0), "(c) AR(1), phi = 0.9": generate(0.9),
         "(d) 2t + noise": 2 * np.arange(n) + e}
rows = [{"process": k, "mean 1st half": s[:n // 2].mean(), "mean 2nd half": s[n // 2:].mean(),
         "std 1st half": s[:n // 2].std(), "std 2nd half": s[n // 2:].std()} for k, s in cases.items()]
print(pd.DataFrame(rows).round(1).to_string(index=False))
```
<!--output-->
```text
             process  mean 1st half  mean 2nd half  std 1st half  std 2nd half
       (a) 5 + noise            5.0            5.0           1.0           1.0
     (b) random walk           -2.8            7.4           4.3           4.1
(c) AR(1), phi = 0.9            0.3            0.2           2.2           2.3
      (d) 2t + noise          199.0          599.0         115.6         115.5
```

The simulation shows that the means differ clearly from one half to the other for (b) and (d), whereas (a) and (c) look alike. (For the random walk (b), it is the variance **across trajectories** that grows with $t$ (4.1.3); on a single trajectory, comparing the standard deviations of two halves proves nothing, and indeed the table does not show it. It is the shift of the sample mean that betrays the non-stationarity.)

### Solution 4.3

(a) $\gamma(0)=\dfrac{\sigma^2}{1-\varphi^2}=\dfrac4{1-0.64}=11.11$ (standard deviation $3.33$); $\rho(1)=0.8$, $\rho(2)=0.64$, $\rho(3)=0.512$. (b) $\hat y_{T+h}=10+0.8^h\times(14-10)$: $13.2$; $12.56$; $12.048$. Half-widths: $1.96\,\sigma\sqrt{\sum_{j<h}\varphi^{2j}}$: $h=1$: $1.96\times2=3.92$; $h=2$: $3.92\times\sqrt{1.64}=5.02$; $h=3$: $3.92\times\sqrt{1.64+0.4096}=5.61$. Limit: $1.96\times3.33=6.53$.

```python
from statsmodels.tsa.arima.model import ARIMA
phi, mu, sigma, yT = 0.8, 10.0, 2.0, 14.0
print("variance:", round(sigma ** 2 / (1 - phi ** 2), 2), "| rho(1..3):", [round(phi ** k, 3) for k in (1, 2, 3)])
print("forecasts:", [round(mu + phi ** h * (yT - mu), 3) for h in (1, 2, 3)])
print("half-widths:", np.round([1.96 * sigma * np.sqrt(sum(phi ** (2 * j) for j in range(h))) for h in (1, 2, 3)], 2),
      "| limit:", round(1.96 * sigma / np.sqrt(1 - phi ** 2), 2))
# check with statsmodels (fixed parameters: constant, phi, sigma2)
fixed = ARIMA(np.r_[np.full(50, mu), yT], order=(1, 0, 0), trend="c").filter([mu, phi, sigma ** 2])
p = fixed.get_forecast(3)
print("statsmodels:", p.predicted_mean.round(3), ((p.conf_int()[:, 1] - p.conf_int()[:, 0]) / 2).round(2))
```
<!--output-->
```text
variance: 11.11 | rho(1..3): [0.8, 0.64, 0.512]
forecasts: [13.2, 12.56, 12.048]
half-widths: [3.92 5.02 5.61] | limit: 6.53
statsmodels: [13.2   12.56  12.048] [3.92 5.02 5.61]
```

### Solution 4.4

(a) $\rho(1)=\dfrac{0.8}{1+0.64}=0.488$ and $\rho(1)=\dfrac{1.25}{1+1.5625}=0.488$: **the two values give the same autocorrelation** ($\theta$ and $1/\theta$). We keep the **invertible** value $\theta=0.8$. (b) $1+\theta^2\ge2|\theta|$ (because $(1-|\theta|)^2\ge0$), so $|\rho(1)|=\dfrac{|\theta|}{1+\theta^2}\le\dfrac12$, with equality for $\theta=\pm1$. If we observe $r_1=0.6$ on a long series (long enough for $0.6$ not to be sampling noise), **it is not an MA(1)**: we need an AR (whose memory can produce a lag-1 autocorrelation close to 1), or an ARMA.

```python
from statsmodels.tsa.arima_process import arma_acf
for th in (0.8, 1.25):
    print(f"theta = {th}: rho(1) = {arma_acf([1], [1, th], 2)[1]:.4f}")
thetas = np.linspace(-5, 5, 100001)
rho1 = thetas / (1 + thetas ** 2)
print("maximum of |rho(1)| over theta in [-5, 5]:", round(np.abs(rho1).max(), 4), "reached at |theta| =", round(abs(thetas[np.abs(rho1).argmax()]), 3))
```
<!--output-->
```text
theta = 0.8: rho(1) = 0.4878
theta = 1.25: rho(1) = 0.4878
maximum of |rho(1)| over theta in [-5, 5]: 0.5 reached at |theta| = 1.0
```

### Solution 4.5

$Q(2)=n(n+2)\left[\dfrac{r_1^2}{n-1}+\dfrac{r_2^2}{n-2}\right]=50\times52\times\left[\dfrac{0.09}{49}+\dfrac{0.04}{48}\right]=2600\times(0.001837+0.000833)=6.94$. For 2 degrees of freedom, $p=e^{-6.94/2}=e^{-3.47}\approx0.031$. **p < 0.05**: we reject the "white noise" hypothesis; the model has not explained everything. (If the residuals came from a model with two estimated AR/MA parameters, we would have to compare with a chi-squared with $2-2=0$ degrees of freedom: the test would be unusable at 2 lags, and we would use more lags.)

```python
from scipy import stats
n, r = 50, np.array([0.30, 0.20])
Q = n * (n + 2) * np.sum(r ** 2 / (n - np.arange(1, 3)))
print("Q(2) =", round(Q, 3), "| p-value =", round(np.exp(-Q / 2), 4), "| via scipy:", round(1 - stats.chi2.cdf(Q, 2), 4))
```
<!--output-->
```text
Q(2) = 6.942 | p-value = 0.0311 | via scipy: 0.0311
```

### Solution 4.6

The **median** is $e^{7.60}$, about \$1,998. The **mean** is $e^{7.60+0.08^2/2}=e^{7.6032}$, about \$2,005 (a factor $e^{0.0032}\approx1.003$: negligible). The 95% interval is $\exp(7.60\pm1.96\times0.08)=\exp(7.60\pm0.1568)$, that is from \$1,708 to \$2,337: about $\pm16\%$ around the median, and **asymmetric** in dollars (the interval extends a little further upward: \$339 above the median against \$290 below).

```python
m, s = 7.60, 0.08
print("median:", round(np.exp(m), 1), "| mean:", round(np.exp(m + s ** 2 / 2), 1))
print("95% CI:", round(np.exp(m - 1.96 * s), 1), "to", round(np.exp(m + 1.96 * s), 1),
      "| distances from the median:", round(np.exp(m - 1.96 * s) - np.exp(m), 1), "and +", round(np.exp(m + 1.96 * s) - np.exp(m), 1))
```
<!--output-->
```text
median: 1998.2 | mean: 2004.6
95% CI: 1708.2 to 2337.4 | distances from the median: -290.0 and + 339.2
```

### Solution 4.7

(a) $\text{MASE}_A=120/150=0.80$ (the model does **20% better** than the seasonal naive on the training data); $\text{MASE}_B=160/150\approx1.07$ (**worse** than the naive). (b) The MAPE divides by $|y_t|$: if $y_t=0$ (a month without sales), the term is undefined (division by zero), and for very small actual values it explodes. (c) An underforecast cannot exceed **100%** error (forecasting 0 for a value of 100 gives 100%), whereas an overestimate is **unlimited** (forecasting 300 for 100 gives 200%). By minimizing the MAPE, a model is therefore encouraged to forecast **too low**.

```python
actual_value = 100
for predicted in (0, 50, 150, 300):
    print(f"actual = {actual_value}, forecast = {predicted:3d} -> error in % of the actual = {100 * abs(actual_value - predicted) / actual_value:.0f}%")
print("MASE A =", 120 / 150, "| MASE B =", round(160 / 150, 3))
```
<!--output-->
```text
actual = 100, forecast =   0 -> error in % of the actual = 100%
actual = 100, forecast =  50 -> error in % of the actual = 50%
actual = 100, forecast = 150 -> error in % of the actual = 50%
actual = 100, forecast = 300 -> error in % of the actual = 200%
MASE A = 0.8 | MASE B = 1.067
```

### Solution 4.8

**Rule** (4.2.1): AR($p$) $\Rightarrow$ PACF that stops after $p$, ACF that decays; MA($q$) $\Rightarrow$ ACF that stops after $q$, PACF that decays. Reading the outputs of the exercise (band of $\pm0.113$):

- **$X$**: an ACF that decays slowly (0.73, 0.58, 0.43, 0.28…), a PACF with **a single** clear spike, at lag 1 (0.74), then values inside the band: an **AR(1)**, with a coefficient near 0.74.
- **$Z$**: an ACF that decays, a PACF of 0.69 then 0.19 (above the band), then inside the band: an **AR(2)** is plausible (an AR(1) is possible: the second spike is weak).
- **$Y$**: a PACF that decays while changing sign ($0.60$, $-0.28$, $-0.27$, then values at the edge of the band): a signature of an **MA**; but the ACF ($0.60$, $0.17$, then $-0.19$, $-0.25$, $-0.23$, beyond the band) does **not** stop cleanly after lag 2. This series is **ambiguous** to the eye: an MA(2), but perhaps a longer MA or an ARMA.

This is what identification is really like: with 300 points, the estimated autocorrelations fluctuate by about $\pm0.11$, and the theoretical signatures of the figure in 4.2.1 get blurred. Hence the role of the information criteria, which compare the candidate models **with one another**:

```python
candidates = {"AR(1)": (1, 0, 0), "AR(2)": (2, 0, 0), "MA(1)": (0, 0, 1), "MA(2)": (0, 0, 2), "ARMA(1,1)": (1, 0, 1)}
fits = {name: {c: ARIMA(s, order=o, trend="n").fit() for c, o in candidates.items()} for name, s in series.items()}
aic = pd.DataFrame({name: {c: m.aic for c, m in d.items()} for name, d in fits.items()})
bic = pd.DataFrame({name: {c: m.bic for c, m in d.items()} for name, d in fits.items()})
print("AIC by model (one column per series):")
print(aic.round(1).to_string())
print("\nBIC by model:")
print(bic.round(1).to_string())
print("\nbest model by AIC:", aic.idxmin().to_dict())
print("best model by BIC:", bic.idxmin().to_dict())
print("truth: X = AR(1), phi = 0.75 | Y = MA(2), theta = (0.7, 0.5) | Z = AR(2), phi = (0.5, 0.3)")
```
<!--output-->
```text
AIC by model (one column per series):
               X      Y      Z
AR(1)      850.5  906.2  882.7
AR(2)      849.5  883.7  873.3
MA(1)      944.1  929.2  964.5
MA(2)      897.8  864.3  930.8
ARMA(1,1)  850.0  896.0  871.9

BIC by model:
               X      Y      Z
AR(1)      858.0  913.6  890.2
AR(2)      860.6  894.8  884.4
MA(1)      951.5  936.6  971.9
MA(2)      908.9  875.4  941.9
ARMA(1,1)  861.1  907.1  883.0

best model by AIC: {'X': 'AR(2)', 'Y': 'MA(2)', 'Z': 'ARMA(1,1)'}
best model by BIC: {'X': 'AR(1)', 'Y': 'MA(2)', 'Z': 'ARMA(1,1)'}
truth: X = AR(1), phi = 0.75 | Y = MA(2), theta = (0.7, 0.5) | Z = AR(2), phi = (0.5, 0.3)
```

**Reading the criteria.** For **$Y$**, the MA(2) wins clearly, by AIC as by BIC: the criterion settles the ambiguity that the eye could not. For **$X$** and **$Z$**, **neighboring** models compete for first place, one or two points apart: an AR(2) whose second coefficient is small looks like an AR(1), and an ARMA(1,1) imitates an AR(2). **An AIC gap of about 1 to 2 cannot decide** (the rule of thumb is that it takes a gap of more than 2 to 4 points to prefer one model). The BIC, which is harsher on complexity, finds the truth for $X$ (AR(1)) and for $Y$ (MA(2)), but still prefers the ARMA(1,1) to the AR(2) for $Z$, by 1.4 points (883.0 against 884.4): for these two neighboring models, the data do not contain enough to decide. In practice, we then keep the **simplest** of the tied models, and validate with the residuals and with forecasts.

### Solution 4.9

(a) Let $\gamma(k)=\varphi^k\gamma(0)$. $\operatorname{Var}(W_t)=2\gamma(0)-2\gamma(1)=2\gamma(0)(1-\varphi)$. $\operatorname{Cov}(W_t,W_{t-1})=\operatorname{Cov}(Y_t-Y_{t-1},Y_{t-1}-Y_{t-2})=\gamma(1)-\gamma(2)-\gamma(0)+\gamma(1)=\gamma(0)(2\varphi-\varphi^2-1)=-\gamma(0)(1-\varphi)^2$. So $\rho_W(1)=\dfrac{-\gamma(0)(1-\varphi)^2}{2\gamma(0)(1-\varphi)}=-\dfrac{1-\varphi}2$. (b) For $\varphi=0$ ($Y$ is a white noise), we get back $-0.5$ (section 4.1.6 of the book). For $\varphi\to1$ (almost a random walk), $\rho_W(1)\to0$: the difference of a random walk is a white noise, so **differencing is then the right remedy**. In between, the "farther" the series is from a unit root, the more differencing manufactures an artificial negative autocorrelation. (c) Simulation:

```python
from statsmodels.tsa.arima_process import ArmaProcess
for phi in (0.0, 0.5, 0.9):
    x = ArmaProcess([1, -phi], [1]).generate_sample(300000, distrvs=np.random.default_rng(7).standard_normal)
    print(f"phi = {phi}: simulated rho_W(1) = {manual_acf(np.diff(x), 1):+.3f}   | theory -(1-phi)/2 = {-(1 - phi) / 2:+.3f}")
```
<!--output-->
```text
phi = 0.0: simulated rho_W(1) = -0.502   | theory -(1-phi)/2 = -0.500
phi = 0.5: simulated rho_W(1) = -0.252   | theory -(1-phi)/2 = -0.250
phi = 0.9: simulated rho_W(1) = -0.052   | theory -(1-phi)/2 = -0.050
```

### Solution 4.10

(a) **Date 1.** $P_{1|0}=12$, $F_1=12+9=21$, $K_1=12/21=0.5714$, $v_1=56-50=6$, $a_{1|1}=50+0.5714\times6=53.43$, $P_{1|1}=12\times\dfrac{9}{21}=5.143$. **Date 2.** $P_{2|1}=5.143+3=8.143$, $F_2=17.143$, $K_2=8.143/17.143=0.475$, $v_2=52-53.43=-1.43$, $a_{2|2}=53.43+0.475\times(-1.43)=52.75$, $P_{2|2}=8.143\times\dfrac{9}{17.143}=4.275$. (b) In the steady state, the predicted variance $p$ satisfies $p=\dfrac{p\sigma_\varepsilon^2}{p+\sigma_\varepsilon^2}+\sigma_\eta^2$, that is $p^2=\sigma_\eta^2\,p+\sigma_\eta^2\sigma_\varepsilon^2$, so $p=\dfrac{3+\sqrt{9+4\times27}}2=\dfrac{3+\sqrt{117}}2\approx6.908$ and $K_\infty=\dfrac{p}{p+9}\approx0.434$. (c) Simple exponential smoothing with parameter $\alpha=K_\infty\approx0.43$.

```python
r = kalman_local_level(np.array([56.0, 52.0]), s2_eps=9.0, s2_eta=3.0, a0=50.0, P0=12.0)     # function of application 4.2
print(pd.DataFrame({k: r[k] for k in ["P_pred", "F", "K", "v", "a_filt", "P_filt"]}, index=[1, 2]).round(4).to_string())
p_inf = (3 + np.sqrt(9 + 4 * 27)) / 2
print("steady state: p =", round(p_inf, 4), "| K_inf =", round(p_inf / (p_inf + 9), 4))
long_run = kalman_local_level(np.random.default_rng(1).normal(100, 3, 300), 9.0, 3.0, 100.0, 12.0)
print("gain after 300 observations:", round(long_run["K"][-1], 4))
```
<!--output-->
```text
    P_pred        F       K       v   a_filt  P_filt
1  12.0000  21.0000  0.5714  6.0000  53.4286  5.1429
2   8.1429  17.1429  0.4750 -1.4286  52.7500  4.2750
steady state: p = 6.9083 | K_inf = 0.4343
gain after 300 observations: 0.4343
```

### Solution 4.11

(a) In levels, the slope is "significant" in **more than three quarters** of cases (77% with 100 points in 4.4.2; even more with 200 points, see the output: the longer the series, the more frequent the illusion), not 5%. (b) On the differences (which are independent white noises), the rate falls back to around 5% (the output gives a value close to it, up to simulation uncertainty). (c) Differencing makes the series **stationary**: the assumptions of chapter 1 apply again, so the p-values are right. We **lose the long-run information**: if the series are cointegrated (4.4.2), a regression on the differences ignores the equilibrium relationship; we then need the error correction model.

```python
import statsmodels.api as sm
rng = np.random.default_rng(55)
in_levels, in_differences = [], []
for _ in range(2000):
    a = np.cumsum(rng.normal(size=200))
    b = np.cumsum(rng.normal(size=200))
    in_levels.append(abs(sm.OLS(a, sm.add_constant(b)).fit().tvalues[1]) > 1.96)
    in_differences.append(abs(sm.OLS(np.diff(a), sm.add_constant(np.diff(b))).fit().tvalues[1]) > 1.96)
print("share of slopes 'significant' at 5%: in levels =", np.mean(in_levels).round(3), "| on the differences =", np.mean(in_differences).round(3))
```
<!--output-->
```text
share of slopes 'significant' at 5%: in levels = 0.824 | on the differences = 0.052
```

### Solution 4.12

(a) $\sigma^2=\dfrac{0.1}{1-0.2-0.7}=1$. (b) $\sigma_t^2=0.1+0.2\times2^2+0.7\times1.5=0.1+0.8+1.05=1.95$. (c) $\mathbb E[\sigma_{t+1}^2]=\omega+(\alpha+\beta)\sigma_t^2=0.1+0.9\times1.95=1.855$ (because $\mathbb E[\varepsilon_t^2\mid\text{past}]=\sigma_t^2$). (d) The excess $\sigma^2_{t+h}-1$ is multiplied by $\alpha+\beta=0.9$ at each step: it is halved when $0.9^h=0.5$, that is $h=\ln0.5/\ln0.9\approx6.6$: **about 7 days**.

```python
omega, alpha, beta = 0.1, 0.2, 0.7
var_lr = omega / (1 - alpha - beta)
sig2_t = omega + alpha * 2 ** 2 + beta * 1.5
fc = [omega + (alpha + beta) * sig2_t]
for _ in range(19):
    fc.append(omega + (alpha + beta) * fc[-1])
print("long-run variance:", round(var_lr, 4), "| sigma_t^2 =", round(sig2_t, 3), "| forecast of sigma_{t+1}^2 =", round(fc[0], 3))
print("excess over the long-run variance at steps 1, 5, 10, 20:", np.round(np.array(fc)[[0, 4, 9, 19]] - var_lr, 3))
print("half-life of the excess:", round(np.log(0.5) / np.log(alpha + beta), 2), "steps")
```
<!--output-->
```text
long-run variance: 1.0 | sigma_t^2 = 1.95 | forecast of sigma_{t+1}^2 = 1.855
excess over the long-run variance at steps 1, 5, 10, 20: [0.855 0.561 0.331 0.115]
half-life of the excess: 6.58 steps
```

### Solution 4.13

We apply the approach of 4.3 to $\log(\text{orders})$: same split, a seasonal naive with drift, a SARIMAX, and the MASE in **number of orders** (scale: MAE of the seasonal naive on the training data).

```python
from statsmodels.tsa.statespace.sarimax import SARIMAX
sales = pd.read_csv("data/monthly_sales.csv", parse_dates=["month"]).set_index("month")
sales.index.freq = "MS"
z = np.log(sales["orders"])
train_z, test_z = z[:"2023-12"], z["2024-01":]
Xe = sales[["promo", "covid"]].astype(float)

g = (train_z - train_z.shift(12)).mean()
naive_drift = pd.Series([train_z.iloc[-12 + (h % 12)] + g * (1 + h // 12) for h in range(24)], index=test_z.index)
model = SARIMAX(train_z, exog=Xe[:"2023-12"], order=(1, 0, 0), seasonal_order=(0, 1, 1, 12), trend="ct").fit(disp=False, maxiter=300)
predicted = pd.Series(model.get_forecast(24, exog=Xe["2024-01":]).predicted_mean.values, index=test_z.index)

orders_train = np.exp(train_z)
scale = np.mean(np.abs(orders_train.values[12:] - orders_train.values[:-12]))
rows = {}
for name, f in [("seasonal naive + drift", naive_drift), ("SARIMAX(1,0,0)(0,1,1)12 + trend", predicted)]:
    mae = np.mean(np.abs(np.exp(test_z) - np.exp(f)))
    rows[name] = {"MAE (orders)": mae, "MASE": mae / scale, "RMSE (log)": np.sqrt(np.mean((test_z - f) ** 2)), "bias (log)": float(np.mean(test_z - f))}
print("MAE of the seasonal naive on the training data:", round(scale, 2), "orders")
print(pd.DataFrame(rows).T.round(3).to_string())
print("standard deviation of the SARIMAX residuals (log):", round(float(np.sqrt(model.params['sigma2'])), 3), "| compare with that of revenue (4.2): about 0.06 to 0.07")
```
<!--output-->
```text
MAE of the seasonal naive on the training data: 7.92 orders
                                 MAE (orders)   MASE  RMSE (log)  bias (log)
seasonal naive + drift                  7.786  0.983       0.273      -0.139
SARIMAX(1,0,0)(0,1,1)12 + trend         6.146  0.776       0.216       0.023
standard deviation of the SARIMAX residuals (log): 0.262 | compare with that of revenue (4.2): about 0.06 to 0.07
```

The result reads in three steps. (1) The **noise** of this series is clearly larger than that of revenue: a number of orders is a **count** (from a Poisson distribution, whose variance equals its mean), so its relative error, of the order of $1/\sqrt{\text{mean}}$ (about 19% for 28 orders per month), cannot be reduced. The standard deviation of the SARIMAX residuals is about 0.26 on the log scale, nearly four times that of revenue. (2) The SARIMAX does **better than the simple benchmark** (a MASE of 0.78 against 0.98, that is about 20% less error; its MAE is 6.1 orders per month), but the benchmark itself is **barely better than the seasonal naive on the training data** (a MASE close to 1): at this level of noise, a good model trims some tens of percent off an error that stays high in any case; it does not bring precision. (3) So the right conclusion is less "which model?" than "what accuracy can we hope for?": a forecast of monthly orders must come with a **wide range**.


---

# Chapter 5: Survival Analysis — exercises and applications

> 🧭 This workbook chapter goes with chapter 5 of the book (censoring, Kaplan-Meier, Cox, parametric models, competing risks). It contains **six guided applications**, which write the estimators of the chapter by hand and compare them with the libraries, then **thirteen solved exercises**. The data are those of the book: `data/customers.csv` (2,000 customers, simulated) and, for the last application, a competing risks table simulated in the chapter. You should have read sections 5.1 to 5.5 of the book first.

## Setup

The estimators of the chapter are written in `build/tools_ch05.py` (it contains the full code of `kaplan_meier`, `logrank`, `cox_ph`, `test_ph`, `fit_aft`, `cumulative_incidence`, etc.). Each application recalls the idea behind them and uses them; the exercises use them again. Let us start by loading the toolbox and the data.

```python
import sys
sys.path.insert(0, "build")                      # folder of the chapter's toolbox
import numpy as np
import pandas as pd
from scipy import stats
from tools_ch05 import *                         # kaplan_meier, logrank, cox_ph, fit_aft, cumulative_incidence...

c = pd.read_csv("data/customers.csv")
y, d = c["tenure_months"].to_numpy(), c["churn"].to_numpy()       # observed durations and departures of the 2,000 customers
y8 = np.array([3, 5, 6, 8, 10, 12, 14, 14.])                      # the book's eight customers (5.1.1)
d8 = np.array([1, 1, 0, 1, 0, 1, 0, 0])
print(len(c), "customers,", int(d.sum()), "observed departures")
```
<!--output-->
```text
2000 customers, 977 observed departures
```

## Applications

### Application 5.1 — The censoring experiment

*Section 5.1 of the book.* **Goal**: see with your own eyes that the "naive" means are biased, measure the share of losses to follow-up, and estimate a constant departure rate with the censored likelihood.

**Step 1: a controlled experiment.** We simulate 5,000 customers whose true durations we know (Weibull distribution with shape 1.35 and scale 36 months), then we observe them for a random length of time between 6 and 60 months.

```python
from math import gamma

rng = np.random.default_rng(51)
n, k, scale = 5000, 1.35, 36.0
T_true = scale * rng.weibull(k, n)               # complete durations (unknown in practice)
C = rng.uniform(6, 60, n)                        # how long each customer can be observed
yy = np.minimum(T_true, C)                       # what we see
left = (T_true <= C).astype(int)

print(f"share of censored customers              : {100 * (1 - left.mean()):.1f}%")
print(f"TRUE mean duration (exact formula)       : {scale * gamma(1 + 1 / k):.1f} months")
print(f"(1) mean of all the observed durations   : {yy.mean():.1f} months")
print(f"(2) mean of the departed customers only  : {yy[left == 1].mean():.1f} months")
```
<!--output-->
```text
share of censored customers              : 44.8%
TRUE mean duration (exact formula)       : 33.0 months
(1) mean of all the observed durations   : 21.5 months
(2) mean of the departed customers only  : 18.5 months
```

*Reading the result.* Both naive means are far below the truth, and neither gets closer if you add customers: they are biased estimators. *Try this:* observe for 30 to 84 months instead of 6 to 60. What happens to the two means?

**Step 2: where do the censored durations in the file come from?** Observation ends on December 31, 2025. A censored customer whose duration is exactly equal to their possible follow-up is administratively censored; the others are lost to follow-up.

```python
c["signup_date"] = pd.to_datetime(c["signup_date"])
c["possible_followup"] = (pd.Timestamp("2025-12-31") - c["signup_date"]).dt.days / 30.4375

censored = c[c["churn"] == 0]
admin = (censored["tenure_months"] - censored["possible_followup"]).abs() < 0.01
print("administratively censored:", int(admin.sum()), "| lost to follow-up:", int((~admin).sum()))
print("possible follow-up from", round(c["possible_followup"].min(), 1), "to", round(c["possible_followup"].max(), 1), "months")
```
<!--output-->
```text
administratively censored: 660 | lost to follow-up: 363
possible follow-up from 6.0 to 84.0 months
```

**Step 3: the constant departure rate.** For a constant hazard, maximum likelihood gives $\hat\lambda=D/\sum y_i$. Let us check it on the eight customers with an optimizer (the function `exp_log_likelihood` is in the toolbox), then apply it to the 2,000 customers.

```python
from scipy.optimize import minimize_scalar

opt = minimize_scalar(lambda l: -exp_log_likelihood(l, y8, d8), bounds=(1e-4, 1), method="bounded")
print(f"8 customers: λ̂ (optimizer) = {opt.x:.4f} | formula D/Σy = {d8.sum() / y8.sum():.4f}")

lam = d.sum() / y.sum()
se = lam / np.sqrt(d.sum())
print(f"2,000 customers: D = {d.sum()}, exposure = {y.sum():,.0f} customer-months")
print(f"λ̂ = {lam:.5f} per month (95% CI: {lam - 1.96 * se:.5f} to {lam + 1.96 * se:.5f})")
print(f"mean duration 1/λ̂ = {1 / lam:.1f} months | median ln2/λ̂ = {np.log(2) / lam:.1f} months | naive mean: {y.mean():.1f} months")
```
<!--output-->
```text
8 customers: λ̂ (optimizer) = 0.0556 | formula D/Σy = 0.0556
2,000 customers: D = 977, exposure = 46,761 customer-months
λ̂ = 0.02089 per month (95% CI: 0.01958 to 0.02220)
mean duration 1/λ̂ = 47.9 months | median ln2/λ̂ = 33.2 months | naive mean: 23.4 months
```

*Reading the result.* The exponential estimate gives a mean duration of about 48 months, more than double the naive mean. But it assumes a constant hazard: the book (5.2.2) shows that Kaplan-Meier does not confirm this, and the test in application 5.5 will clearly reject it.

### Application 5.2 — Kaplan-Meier written by hand

*Sections 5.2.1 to 5.2.4 and 5.2.7 of the book.* **Goal**: build the Kaplan-Meier estimator, compare it with `statsmodels` and R, and give its uncertainty and two summaries: the median and the restricted mean survival time.

**Step 1: the eight customers.** At each departure time, the table gives the risk set $n_j$, the departures $d_j$ and the cumulative survival. The toolbox function `kaplan_meier(y, d)` returns the times, the numbers at risk, the departures, the survival and the Greenwood sum.

```python
print(km_table(y8, d8).to_string(index=False))
tj8, n8, dj8, S8, gw8 = kaplan_meier(y8, d8)
print("survival at the departure times:", S8.round(4))
```
<!--output-->
```text
 t_j  n_j (at risk)  d_j (departures)  censored at t_j  d_j/n_j  S(t_j)  Greenwood sum
 3.0              8                 1                0   0.1250   0.875         0.0179
 5.0              7                 1                0   0.1429   0.750         0.0417
 8.0              5                 1                0   0.2000   0.600         0.0917
12.0              3                 1                0   0.3333   0.400         0.2583
survival at the departure times: [0.875 0.75  0.6   0.4  ]
```

*Reading the result.* We find the values of the book again: 0.875, 0.75, 0.6, then 0.4. The censored customers leave the risk set without moving the curve.

**Step 2: the 2,000 customers, compared with `statsmodels`.**

```python
from statsmodels.duration.survfunc import SurvfuncRight

tj, n, dj, S, gw = kaplan_meier(y, d)
sf = SurvfuncRight(y, d)
print(f"{'months':>6} {'by hand':>10} {'statsmodels':>12} {'Greenwood SE':>13} {'statsmodels SE':>15}")
for t in (12, 24, 36, 48, 60):
    i = np.searchsorted(sf.surv_times, t, side="right") - 1
    s = surv_at(t, tj, S)
    print(f"{t:>6} {s:>10.5f} {sf.surv_prob[i]:>12.5f} {s * np.sqrt(surv_at(t, tj, gw, before=0.0)):>13.5f} {sf.surv_prob_se[i]:>15.5f}")
```
<!--output-->
```text
months    by hand  statsmodels  Greenwood SE  statsmodels SE
    12    0.82519      0.82519       0.00888         0.00888
    24    0.63376      0.63376       0.01211         0.01211
    36    0.45275      0.45275       0.01396         0.01396
    48    0.30758      0.30758       0.01498         0.01498
    60    0.24754      0.24754       0.01558         0.01558
```

And with the reference tool of the field, the R package `survival`:

```r
library(survival)
customers <- read.csv("data/customers.csv")
km_all <- survfit(Surv(tenure_months, churn) ~ 1, data = customers)
print(summary(km_all, times = c(12, 24, 36, 48, 60)))
```
<!--output-->
```text
Call: survfit(formula = Surv(tenure_months, churn) ~ 1, data = customers)

 time n.risk n.event survival std.err lower 95% CI upper 95% CI
   12   1378     323    0.825 0.00888        0.808        0.843
   24    814     286    0.634 0.01211        0.610        0.658
   36    416     200    0.453 0.01396        0.426        0.481
   48    186     111    0.308 0.01498        0.280        0.338
   60     96      31    0.248 0.01558        0.219        0.280
```

*Reading the result.* The three sources give the same curve and the same standard errors. Notice R's `n.risk` column: at 60 months, 96 customers are still under observation, against 1,378 at 12 months.

**Step 3: the confidence intervals.** Three constructions (plain, log, log-log), at 36 and 60 months, then for the eight customers:

```python
for t in (36, 60):
    s, plain, log_, loglog = intervals(t, tj, S, gw)
    print(f"t = {t}: S = {s:.4f} | plain [{plain[0]:.4f}, {plain[1]:.4f}] | log [{log_[0]:.4f}, {log_[1]:.4f}] | log-log [{loglog[0]:.4f}, {loglog[1]:.4f}]")
s8, plain8, log8, ll8 = intervals(12, tj8, S8, gw8)
print(f"8 customers, t = 12: S = {s8:.2f} | plain [{plain8[0]:.2f}, {plain8[1]:.2f}] | log-log [{ll8[0]:.2f}, {ll8[1]:.2f}]")
```
<!--output-->
```text
t = 36: S = 0.4528 | plain [0.4254, 0.4801] | log [0.4262, 0.4810] | log-log [0.4252, 0.4799]
t = 60: S = 0.2475 | plain [0.2170, 0.2781] | log [0.2188, 0.2800] | log-log [0.2176, 0.2786]
8 customers, t = 12: S = 0.40 | plain [0.00, 0.80] | log-log [0.07, 0.73]
```

*Reading the result.* With 2,000 customers, the three intervals are almost identical. With eight customers, the plain interval is huge (from almost 0 to 0.80); the log-log one is more reasonable.

**Step 4: median and restricted mean survival time.**

```python
z = 1.959964
S_low, S_high = S * np.exp(-z * np.sqrt(gw)), S * np.exp(z * np.sqrt(gw))      # "log" band
print(f"median: {tj[S <= 0.5][0]:.2f} months; 95% CI [{tj[S_low <= 0.5][0]:.1f}, {tj[S_high <= 0.5][0]:.1f}]")
print("restricted mean survival time, 8 customers, tau = 14:", round(rmst(tj8, S8, 14), 2), "months")
for tau in (24, 36, 60):
    print(f"2,000 customers, tau = {tau}: {rmst(tj, S, tau):.2f} months")
```
<!--output-->
```text
median: 32.45 months; 95% CI [29.9, 34.2]
restricted mean survival time, 8 customers, tau = 14: 10.2 months
2,000 customers, tau = 24: 19.76 months
2,000 customers, tau = 36: 26.19 months
2,000 customers, tau = 60: 33.94 months
```

**Step 5: what if the losses to follow-up were departures? (sensitivity analysis)** We recount as departures the customers censored before the end of the study: this is the worst case.

```python
c["signup_date"] = pd.to_datetime(c["signup_date"])
followup = (pd.Timestamp("2025-12-31") - c["signup_date"]).dt.days / 30.4375
lost = ((c["churn"] == 0) & (followup - c["tenure_months"] > 0.01)).to_numpy()
tj_p, _, _, S_p, _ = kaplan_meier(y, np.where(lost, 1, d))          # losses to follow-up recounted as departures
print("lost to follow-up:", int(lost.sum()))
for t in (12, 24, 36):
    print(f"{t:>3} months: non-informative censoring {surv_at(t, tj, S):.3f} | worst case {surv_at(t, tj_p, S_p):.3f}")
```
<!--output-->
```text
lost to follow-up: 363
 12 months: non-informative censoring 0.825 | worst case 0.753
 24 months: non-informative censoring 0.634 | worst case 0.526
 36 months: non-informative censoring 0.453 | worst case 0.341
```

*Reading the result.* At 36 months, survival goes from 0.45 to 0.34 in the worst case: the assumption of non-informative censoring weighs more than the statistical uncertainty.

### Application 5.3 — Comparing groups, and the late entry trap

*Sections 5.2.5 and 5.2.6 of the book.* **Goal**: write the log-rank test, compare it with the software, correct for multiple comparisons and measure the effect of late entry.

**Step 1: the log-rank test on the eight customers.** Imagine that C, E, F and G received the offer. `logrank(y, d, group)` returns the observed and expected departures, the $\chi^2$, its degrees of freedom and the p-value.

```python
group8 = np.array(["without", "without", "with", "without", "with", "with", "with", "without"])      # customers A to H
O8, E8, chi8, df8, p8 = logrank(y8, d8, group8)
print(f"observed {O8} | expected {E8.round(3)} | chi2 = {chi8:.2f} | p = {p8:.3f}")
```
<!--output-->
```text
observed [1. 3.] | expected [2.338 1.662] | chi2 = 1.87 | p = 0.171
```

**Step 2: the welcome offer on the 2,000 customers, with three tools.**

```python
from statsmodels.duration.survfunc import survdiff

O, E, chi2, df, p = logrank(y, d, c["welcome_offer"])
print(f"by hand    : observed {O.astype(int)}, expected {E.round(1)}, chi2 = {chi2:.2f}, p = {p:.1e}")
print("statsmodels: chi2 = %.2f, p = %.1e" % survdiff(y, d, c["welcome_offer"]))
```
<!--output-->
```text
by hand    : observed [528 449], expected [435.6 541.4], chi2 = 35.54, p = 2.5e-09
statsmodels: chi2 = 35.54, p = 2.5e-09
```

```r
print(survdiff(Surv(tenure_months, churn) ~ welcome_offer, data = customers))
```
<!--output-->
```text
Call:
survdiff(formula = Surv(tenure_months, churn) ~ welcome_offer, 
    data = customers)

                   N Observed Expected (O-E)^2/E (O-E)^2/V
welcome_offer=0  985      528      436      19.6      35.5
welcome_offer=1 1015      449      541      15.8      35.5

 Chisq= 35.5  on 1 degrees of freedom, p= 3e-09 
```

**Step 3: three channels, then pairwise comparisons with the Holm correction.**

```python
O3, E3, chi3, df3, p3 = logrank(y, d, c["acquisition_channel"])
print(f"3 channels: chi2 = {chi3:.1f} with {df3} df, p = {p3:.1e}")

pairs = [("Shop", "Social"), ("Shop", "Website"), ("Website", "Social")]
raw = []
for a, b in pairs:
    m = c["acquisition_channel"].isin([a, b]).to_numpy()
    raw.append(logrank(y[m], d[m], c["acquisition_channel"].to_numpy()[m])[4])
holm, current = np.empty(3), 0.0
for rank, i in enumerate(np.argsort(raw)):
    current = max(current, min(1.0, (3 - rank) * raw[i]))       # (m - rank) x p, then an increasing sequence
    holm[i] = current
print(pd.DataFrame({"comparison": [f"{a} / {b}" for a, b in pairs], "raw p": raw, "Holm p": holm}).to_string(index=False, float_format=lambda x: f"{x:.2e}"))
```
<!--output-->
```text
3 channels: chi2 = 55.0 with 2 df, p = 1.1e-12
      comparison    raw p   Holm p
   Shop / Social 5.27e-13 1.58e-12
  Shop / Website 8.61e-04 8.61e-04
Website / Social 3.02e-05 6.05e-05
```

**Step 4: other weightings of the log-rank test.**

```python
for name, w, kw in [("log-rank", None, {}), ("Gehan-Breslow", "gb", {}), ("Tarone-Ware", "tw", {}), ("Fleming-Harrington p=1", "fh", {"fh_p": 1})]:
    chi, pv = survdiff(y, d, c["welcome_offer"], weight_type=w, **kw)
    print(f"{name:<24} chi2 = {chi:6.2f}   p = {pv:.1e}")
```
<!--output-->
```text
log-rank                 chi2 =  35.54   p = 2.5e-09
Gehan-Breslow            chi2 =  31.45   p = 2.0e-08
Tarone-Ware              chi2 =  35.12   p = 3.1e-09
Fleming-Harrington p=1   chi2 =  34.98   p = 3.3e-09
```

**Step 5: late entry.** 6,000 customers with Weibull durations are recorded only when they join the loyalty program (uniform between 0 and 30 months after the first purchase), if they are still customers. Ignoring this rule overestimates survival; `kaplan_meier(..., entry=...)` respects it.

```python
rng = np.random.default_rng(52)
N = 6000
T = 36 * rng.weibull(1.35, N)                    # true durations
E = rng.uniform(0, 30, N)                        # joining date (months after the first purchase)
seen = T > E                                     # only customers still there when they join are recorded
Tv, Ev = T[seen], E[seen]
Cv = Ev + rng.uniform(6, 60, seen.sum())         # end of observation, after joining
Yv, Dv = np.minimum(Tv, Cv), (Tv <= Cv).astype(int)

tj_n, _, _, S_n, _ = kaplan_meier(Yv, Dv)                       # late entries ignored
tj_c, _, _, S_c, _ = kaplan_meier(Yv, Dv, entry=Ev)              # late entries taken into account
sf_e = SurvfuncRight(Yv, Dv, entry=Ev)
print("customers seen:", int(seen.sum()), "out of", N)
print(f"{'months':>6} {'true S(t)':>11} {'ignored':>9} {'with entry':>12} {'statsmodels':>12}")
for t in (6, 12, 24, 36):
    i = np.searchsorted(sf_e.surv_times, t, side="right") - 1
    print(f"{t:>6} {np.exp(-(t / 36) ** 1.35):>11.3f} {surv_at(t, tj_n, S_n):>9.3f} {surv_at(t, tj_c, S_c):>12.3f} {sf_e.surv_prob[i]:>12.3f}")
```
<!--output-->
```text
customers seen: 4417 out of 6000
months   true S(t)   ignored   with entry  statsmodels
     6       0.915     0.988        0.913        0.913
    12       0.797     0.940        0.804        0.804
    24       0.561     0.759        0.577        0.577
    36       0.368     0.490        0.365        0.365
```

*Reading the result.* Ignoring the entry time gives 0.76 at 24 months when the truth is 0.56. Taking it into account brings us within two points of the truth.

### Application 5.4 — The Cox model by hand

*Section 5.3 of the book.* **Goal**: compute the partial likelihood, maximize it with Newton-Raphson, fit Cox on the 2,000 customers, test the proportionality of the hazards and predict curves.

**Step 1: Newton-Raphson on the eight customers.** The function `score_info(beta, y, d, x)` computes the score $U(\beta)$ and the information $I(\beta)$ of one covariate. We assume that C, E, F and G received the offer.

```python
x8 = np.array([0, 0, 1, 0, 1, 1, 1, 0], float)            # 1 = received the offer

U0, I0 = score_info(0.0, y8, d8, x8)
print(f"at beta = 0: U = {U0:.4f}, I = {I0:.4f}, U²/I = {U0 ** 2 / I0:.3f} (log-rank chi2 of the eight customers: 1.87)")
beta = 0.0
for it in range(5):                                        # Newton-Raphson: beta <- beta + U/I
    U, I = score_info(beta, y8, d8, x8)
    beta += U / I
    print(f"iteration {it + 1}: beta = {beta:8.5f}")
print("estimated hazard ratio:", round(np.exp(beta), 3))
```
<!--output-->
```text
at beta = 0: U = -1.3381, I = 0.9571, U²/I = 1.871 (log-rank chi2 of the eight customers: 1.87)
iteration 1: beta = -1.39804
iteration 2: beta = -1.45965
iteration 3: beta = -1.46056
iteration 4: beta = -1.46057
iteration 5: beta = -1.46057
estimated hazard ratio: 0.232
```

*Reading the result.* The score statistic at $\beta=0$ equals the log-rank $\chi^2$ (1.87), and the method converges in four iterations.

**Step 2: the 2,000 customers.** `cox_ph(y, d, X)` maximizes the partial likelihood (Breslow's method for ties) and returns the coefficients and their covariance matrix.

```python
X = pd.get_dummies(c[["welcome_offer", "age", "acquisition_channel"]], drop_first=True, dtype=float)
fit = cox_ph(y, d, X.to_numpy())
se = np.sqrt(np.diag(fit["cov"]))
table = pd.DataFrame({"coef": fit["beta"], "SE": se, "HR": np.exp(fit["beta"]),
                      "HR low": np.exp(fit["beta"] - 1.96 * se), "HR high": np.exp(fit["beta"] + 1.96 * se)}, index=X.columns)
print(table.round(4).to_string())
```
<!--output-->
```text
                               coef      SE      HR  HR low  HR high
welcome_offer               -0.4061  0.0645  0.6662  0.5871   0.7561
age                         -0.0136  0.0030  0.9865  0.9806   0.9924
acquisition_channel_Social   0.6351  0.0842  1.8872  1.6002   2.2256
acquisition_channel_Website  0.3258  0.0887  1.3851  1.1641   1.6481
```

Comparison with `statsmodels` and with R:

```python
from statsmodels.duration.hazard_regression import PHReg

ph = PHReg(y, X, status=d, ties="breslow").fit()
print("statsmodels:", np.round(ph.params, 5))
print("by hand    :", np.round(fit["beta"], 5))
```
<!--output-->
```text
statsmodels: [-0.40612 -0.01363  0.63508  0.3258 ]
by hand    : [-0.40612 -0.01363  0.63508  0.3258 ]
```

```r
customers$acquisition_channel <- factor(customers$acquisition_channel, levels = c("Shop", "Social", "Website"))
cox_r <- coxph(Surv(tenure_months, churn) ~ welcome_offer + age + acquisition_channel, data = customers, ties = "breslow")
print(round(summary(cox_r)$coefficients[, c("coef", "se(coef)")], 5))
```
<!--output-->
```text
                               coef se(coef)
welcome_offer              -0.40612  0.06454
age                        -0.01363  0.00304
acquisition_channelSocial   0.63508  0.08415
acquisition_channelWebsite  0.32580  0.08869
```

**Step 3: the proportionality of the hazards.** `test_ph` computes the Grambsch-Therneau score test (time is replaced by its rank) for each variable and globally.

```python
chi2_j, chi2_glob = test_ph(y, d, X.to_numpy(), fit)
res_ph = pd.DataFrame({"chi2": chi2_j, "p": stats.chi2.sf(chi2_j, 1)}, index=X.columns)
res_ph.loc["GLOBAL (4 df)"] = [chi2_glob, stats.chi2.sf(chi2_glob, 4)]
print(res_ph.round(4).to_string())
```
<!--output-->
```text
                               chi2       p
welcome_offer                0.5588  0.4548
age                          0.7292  0.3931
acquisition_channel_Social   2.2063  0.1375
acquisition_channel_Website  0.0146  0.9037
GLOBAL (4 df)                4.9502  0.2924
```

```r
print(cox.zph(cox_r, transform = "rank", terms = FALSE))
```
<!--output-->
```text
                            chisq df    p
welcome_offer              0.5588  1 0.45
age                        0.7292  1 0.39
acquisition_channelSocial  2.2063  1 0.14
acquisition_channelWebsite 0.0146  1 0.90
GLOBAL                     4.9502  4 0.29
```

**Step 4: hazards that cross.** Two groups of 750 customers: a decreasing hazard (Weibull with shape 0.8) for A, an increasing one (shape 1.8) for B. Cox gives a single hazard ratio, and the test exposes the problem.

```python
rng = np.random.default_rng(54)
nn = 1500
g = np.repeat([0, 1], nn // 2)
T = np.where(g == 0, 30 * rng.weibull(0.8, nn), 40 * rng.weibull(1.8, nn))
C = rng.uniform(10, 80, nn)
yc, dc = np.minimum(T, C), (T <= C).astype(int)
Xg = g[:, None].astype(float)

fit_c = cox_ph(yc, dc, Xg)
chi2_c, _ = test_ph(yc, dc, Xg, fit_c)
print(f"HR (B versus A) = {np.exp(fit_c['beta'][0]):.2f} | proportionality test: chi2 = {chi2_c[0]:.1f}, p = {stats.chi2.sf(chi2_c[0], 1):.1e}")
```
<!--output-->
```text
HR (B versus A) = 0.73 | proportionality test: chi2 = 216.3, p = 5.7e-49
```

**Step 5: immortal time bias.** The loyalty card (which has no real effect) is given in month 12 to half of the customers who are still there. Treated as a fixed variable, it seems protective; treated as a time-dependent variable, it is neutral.

```python
rng = np.random.default_rng(53)
N = 3000
T = rng.exponential(1 / 0.03, N)                           # constant hazard, independent of the card
C = rng.uniform(24, 60, N)
Y, D = np.minimum(T, C), (T <= C).astype(int)
card = (Y > 12) & (rng.random(N) < 0.5)                     # card given in month 12 to half of the customers still there

naive = PHReg(Y, card.astype(float)[:, None], status=D, ties="efron").fit()
holders = np.where(card)[0]                                # two episodes for the cardholders: 0 to 12, then 12 to Y
start = np.concatenate([np.zeros(N), np.full(len(holders), 12.0)])
end = np.concatenate([np.where(card, 12.0, Y), Y[holders]])
status = np.concatenate([np.where(card, 0, D), D[holders]])
x_card = np.concatenate([np.zeros(N), np.ones(len(holders))])
right = PHReg(end, x_card[:, None], status=status, entry=start, ties="efron").fit()
print(f"naive analysis  : HR = {np.exp(naive.params[0]):.2f}")
print(f"correct analysis: HR = {np.exp(right.params[0]):.2f}")
```
<!--output-->
```text
naive analysis  : HR = 0.46
correct analysis: HR = 1.03
```

**Step 6: predict survival curves.** The cumulative baseline hazard is estimated with Breslow's method; $S(t\mid x)=\exp[-H_0(t)\,e^{x^\top\beta}]$.

```python
H0 = np.cumsum(fit["dj"] / fit["s0"])                      # cumulative baseline hazard
def predicted_survival(t, x):
    i = np.searchsorted(fit["tj"], t, side="right") - 1
    return float(np.exp(-(H0[i] if i >= 0 else 0.0) * np.exp(np.asarray(x, float) @ fit["beta"])))

profiles = {"A: Social, age 25, without offer": [0, 25, 1, 0], "B: Social, age 25, with offer": [1, 25, 1, 0],
            "C: Shop, age 45, with offer": [1, 45, 0, 0]}            # columns: offer, age, Social, Website
for name, x in profiles.items():
    print(f"{name:<34}", [round(predicted_survival(t, x), 3) for t in (12, 24, 36, 60)])
```
<!--output-->
```text
A: Social, age 25, without offer   [0.711, 0.438, 0.23, 0.069]
B: Social, age 25, with offer      [0.797, 0.577, 0.375, 0.168]
C: Shop, age 45, with offer        [0.912, 0.801, 0.673, 0.487]
```

**Step 7: the concordance index.**

```python
print("concordance index:", round(concordance_index(y, d, X.to_numpy() @ fit["beta"]), 4))
```
<!--output-->
```text
concordance index: 0.6052
```

### Application 5.5 — Parametric models and customer lifetime value

*Section 5.4 of the book.* **Goal**: fit four duration distributions by maximum likelihood, choose with the AIC, then put a figure on customer lifetime value with a sensitivity analysis. **The assumptions about the margin, the discount rate and the cost of the offer are made up**: replace them with your own.

**Step 1: four distributions.** `fit_aft(dist, y, d, X)` maximizes the likelihood of an accelerated failure time model; the first column of `X` is the constant.

```python
Xd = pd.get_dummies(c[["welcome_offer", "age", "acquisition_channel"]], drop_first=True, dtype=float)
Xc = np.column_stack([np.ones(len(c)), Xd.to_numpy()])
names = ["(constant)"] + list(Xd.columns)

fits = {dist: fit_aft(dist, y, d, Xc) for dist in ("weibull", "lognormal", "loglogistic")}
fits["exponential"] = fit_aft("weibull", y, d, Xc, fixed_sigma=1.0)

wb = fits["weibull"]
se_w = np.sqrt(np.diag(wb["cov"]))
print(pd.DataFrame({"gamma": wb["theta"][:-1], "SE": se_w[:-1], "e^gamma": np.exp(wb["theta"][:-1])}, index=names).round(4).to_string())
print("sigma =", round(np.exp(wb["theta"][-1]), 4), "-> shape k =", round(1 / np.exp(wb["theta"][-1]), 4), "| log-likelihood:", round(wb["ll"], 3))
```
<!--output-->
```text
                              gamma      SE  e^gamma
(constant)                   3.5257  0.0970  33.9765
welcome_offer                0.3132  0.0489   1.3678
age                          0.0102  0.0023   1.0102
acquisition_channel_Social  -0.4799  0.0636   0.6188
acquisition_channel_Website -0.2452  0.0671   0.7825
sigma = 0.7563 -> shape k = 1.3223 | log-likelihood: -4657.378
```

```r
w_r <- survreg(Surv(tenure_months, churn) ~ welcome_offer + age + acquisition_channel, data = customers, dist = "weibull")
print(round(summary(w_r)$table, 4))
```
<!--output-->
```text
                             Value Std. Error        z     p
(Intercept)                 3.5257     0.0970  36.3418 0e+00
welcome_offer               0.3132     0.0489   6.4037 0e+00
age                         0.0102     0.0023   4.4328 0e+00
acquisition_channelSocial  -0.4799     0.0636  -7.5472 0e+00
acquisition_channelWebsite -0.2452     0.0671  -3.6565 3e-04
Log(scale)                 -0.2794     0.0253 -11.0435 0e+00
```

**Step 2: choose the distribution.**

```python
rows = [{"distribution": dist, "parameters": r["k"], "log-likelihood": round(r["ll"], 2), "AIC": round(2 * r["k"] - 2 * r["ll"], 2)} for dist, r in fits.items()]
print(pd.DataFrame(rows).sort_values("AIC").to_string(index=False))
lr = 2 * (fits["weibull"]["ll"] - fits["exponential"]["ll"])
print(f"exponential versus Weibull: chi2 = {lr:.1f} (1 df), p = {stats.chi2.sf(lr, 1):.1e}")
```
<!--output-->
```text
distribution  parameters  log-likelihood     AIC
     weibull           6        -4657.38 9326.76
 loglogistic           6        -4663.73 9339.45
   lognormal           6        -4697.20 9406.40
 exponential           5        -4710.58 9431.17
exponential versus Weibull: chi2 = 106.4 (1 df), p = 6.0e-25
```

**Step 3: conversion to Cox.** For the Weibull, $\beta=-\gamma/\sigma$: the converted coefficients should be close to those of application 5.4.

```python
sigma = np.exp(wb["theta"][-1])
print(pd.DataFrame({"converted Weibull": -wb["theta"][1:-1] / sigma, "Cox (application 5.4)": fit["beta"]}, index=names[1:]).round(4).to_string())
```
<!--output-->
```text
                             converted Weibull  Cox (application 5.4)
welcome_offer                          -0.4141                -0.4061
age                                    -0.0135                -0.0136
acquisition_channel_Social              0.6346                 0.6351
acquisition_channel_Website             0.3242                 0.3258
```

**Step 4: customer lifetime value.** A margin of \$6 per month and per active customer, a discount rate of 1% per month, a horizon of 240 months (assumptions). The survival of the Weibull model is averaged over each group.

```python
monthly_margin, rate, months = 6.0, 0.01, np.arange(0, 240)
k_hat = 1 / sigma
lam = np.exp(Xc @ wb["theta"][:-1])                         # scale e^{x gamma} of each customer

def S_group(mask):
    return np.array([np.mean(np.exp(-(t / lam[mask]) ** k_hat)) for t in months])

groups = {"all": np.ones(len(c), bool), "without offer": (c["welcome_offer"] == 0).to_numpy(), "with offer": (c["welcome_offer"] == 1).to_numpy()}
for name, mask in groups.items():
    S_g = S_group(mask)
    print(f"{name:<13} survival at 36 months = {S_g[36]:.3f} | CLV = ${monthly_margin * np.sum(S_g / (1 + rate) ** months):.1f}")
```
<!--output-->
```text
all           survival at 36 months = 0.453 | CLV = $186.1
without offer survival at 36 months = 0.384 | CLV = $165.8
with offer    survival at 36 months = 0.521 | CLV = $205.8
```

**Step 5: does the offer pay for itself?** Net gain $=m\sum_t(S_1-S_0)(1+r)^{-t}-\text{cost}$, depending on the margin and the discount rate.

```python
S0, S1 = S_group(groups["without offer"]), S_group(groups["with offer"])
offer_cost = 10.0
res = pd.DataFrame({f"margin ${m}": [m * np.sum((S1 - S0) * (1 + r) ** (-months)) - offer_cost for r in (0.005, 0.01, 0.02)] for m in (3, 6, 9)},
                   index=[f"rate {100 * r:.1f}%/month" for r in (0.005, 0.01, 0.02)])
print(res.round(1).to_string())
```
<!--output-->
```text
                 margin $3  margin $6  margin $9
rate 0.5%/month       16.5       42.9       69.4
rate 1.0%/month       10.0       30.0       50.0
rate 2.0%/month        2.4       14.7       27.1
```

*Reading the result.* The net gain is positive in all nine cases, but its size varies by a factor of about 30: the conclusion "the offer pays for itself" is robust, the figure is not.

### Application 5.6 — Competing risks

*Section 5.5 of the book.* **Goal**: estimate the cumulative incidences of two causes of exit (voluntary departure, forced closure), see why "1 − Kaplan-Meier" misleads, and compare the cause-specific model with the Fine and Gray model.

**Step 1: ten customers.** Outcomes: 0 = censored, 1 = voluntary departure, 2 = forced closure.

```python
t10 = np.array([2, 3, 4, 5, 6, 7, 8, 9, 10, 12.])
c10 = np.array([1, 2, 1, 0, 2, 1, 0, 1, 2, 0])
tj10, S10, (F1_10, F2_10) = cumulative_incidence(t10, c10)
print(pd.DataFrame({"t_j": tj10, "S": S10, "F1": F1_10, "F2": F2_10, "S+F1+F2": S10 + F1_10 + F2_10}).round(3).to_string(index=False))

tj_n, S_n, (F1_naive,) = cumulative_incidence(t10, np.where(c10 == 1, 1, 0))       # cause 2 treated as censoring
print(f"naive 1 - KM at t = 9: {1 - S_n[-1]:.3f} | correct incidence F1(9) = {F1_10[5]:.3f}")
```
<!--output-->
```text
 t_j     S    F1    F2  S+F1+F2
 2.0 0.900 0.100 0.000      1.0
 3.0 0.800 0.100 0.100      1.0
 4.0 0.700 0.200 0.100      1.0
 6.0 0.583 0.200 0.217      1.0
 7.0 0.467 0.317 0.217      1.0
 9.0 0.311 0.472 0.217      1.0
10.0 0.156 0.472 0.372      1.0
naive 1 - KM at t = 9: 0.580 | correct incidence F1(9) = 0.472
```

**Step 2: a simulation with a known truth.** 6,000 customers: voluntary departure with a Weibull distribution (shape 1.3), made later by the offer; forced closure at a constant rate of 0.6% per month, multiplied by 2.2 for the Social channel, with no effect of the offer; uniform censoring between 12 and 72 months.

```python
rng = np.random.default_rng(55)
n = 6000
offer = rng.integers(0, 2, n)
social = (rng.random(n) < 0.45).astype(int)
T1 = 40 * np.exp(0.40 * offer) * rng.weibull(1.3, n)       # voluntary departure
T2 = rng.exponential(1 / (0.006 * np.exp(0.8 * social)))   # forced closure
C = rng.uniform(12, 72, n)
t_obs = np.minimum.reduce([T1, T2, C])
cause = np.where(C <= np.minimum(T1, T2), 0, np.where(T1 <= T2, 1, 2))
rc = pd.DataFrame({"duration": t_obs, "cause": cause, "offer": offer, "social": social})
rc.to_csv("data/ch05-competing-risks.csv", index=False)                   # read again by R below
print("outcomes (0 = censored):", rc["cause"].value_counts().sort_index().to_dict())
```
<!--output-->
```text
outcomes (0 = censored): {0: 2079, 1: 2655, 2: 1266}
```

**Step 3: cumulative incidences, estimated in three ways.**

```python
tj, S, (F1, F2) = cumulative_incidence(rc["duration"], rc["cause"])
tj_1, S_1, (F1_naive,) = cumulative_incidence(rc["duration"], np.where(rc["cause"] == 1, 1, 0))
for t in (12, 24, 36, 48):
    i, i1 = np.searchsorted(tj, t, side="right") - 1, np.searchsorted(tj_1, t, side="right") - 1
    print(f"{t:>3} months: S = {S[i]:.3f} | F1 = {F1[i]:.3f} | F2 = {F2[i]:.3f} | naive 1 - KM = {F1_naive[i1]:.3f}")
```
<!--output-->
```text
 12 months: S = 0.762 | F1 = 0.143 | F2 = 0.095 | naive 1 - KM = 0.151
 24 months: S = 0.538 | F1 = 0.299 | F2 = 0.163 | naive 1 - KM = 0.335
 36 months: S = 0.367 | F1 = 0.422 | F2 = 0.211 | naive 1 - KM = 0.494
 48 months: S = 0.251 | F1 = 0.514 | F2 = 0.235 | naive 1 - KM = 0.627
```

```r
library(cmprsk)
rc <- read.csv("data/ch05-competing-risks.csv")
ci <- cuminc(rc$duration, rc$cause)
print(round(timepoints(ci, c(12, 24, 36, 48))$est, 4))
```
<!--output-->
```text
        12     24     36     48
1 1 0.1428 0.2993 0.4217 0.5141
1 2 0.0948 0.1629 0.2109 0.2350
```

```python
from lifelines import AalenJohansenFitter

aj1 = AalenJohansenFitter(calculate_variance=False, seed=1).fit(rc["duration"], rc["cause"], event_of_interest=1)
print([round(float(aj1.cumulative_density_.loc[:t].iloc[-1, 0]), 4) for t in (12, 24, 36, 48)])
```
<!--output-->
```text
[0.1428, 0.2993, 0.4217, 0.5141]
```

**Step 4: cause-specific model and Fine and Gray model.**

```python
from statsmodels.duration.hazard_regression import PHReg

for k in (1, 2):
    m = PHReg(rc["duration"], rc[["offer", "social"]], status=(rc["cause"] == k).astype(int), ties="efron").fit()
    print(f"cause {k}: cause-specific HR", {name: round(float(v), 3) for name, v in zip(["offer", "social"], np.exp(m.params))})
```
<!--output-->
```text
cause 1: cause-specific HR {'offer': 0.584, 'social': 0.974}
cause 2: cause-specific HR {'offer': 1.033, 'social': 2.316}
```

```r
cov <- cbind(offer = rc$offer, social = rc$social)
for (k in 1:2) {
  f <- crr(rc$duration, rc$cause, cov, failcode = k, cencode = 0)
  cat("Fine-Gray, cause", k, "\n"); print(round(summary(f)$conf.int[, c(1, 3, 4)], 3))
}
```
<!--output-->
```text
Fine-Gray, cause 1 
       exp(coef)  2.5% 97.5%
offer      0.604 0.560 0.652
social     0.792 0.733 0.855
Fine-Gray, cause 2 
       exp(coef)  2.5% 97.5%
offer      1.219 1.091 1.361
social     2.280 2.036 2.554
```

*Reading the result.* In the cause-specific model, the offer reduces the hazard of voluntary departure (HR ≈ 0.58) and has no effect on that of closure. Yet in the Fine and Gray model, it *increases* the incidence of forced closure (≈ 1.22), through the competition between the two causes. In the same way, Social has no direct effect on voluntary departure, but a subdistribution hazard ratio of 0.79: the customers from this channel are more often removed before they can leave.

## Exercises

The exercises are sorted by difficulty: ⭐ (direct application), ⭐⭐ (requires some reasoning), ⭐⭐⭐ (synthesis). **Try on your own first**, by hand when the exercise asks for it, before reading the solution. The functions of `build/tools_ch05.py` (`kaplan_meier`, `logrank`, `cox_ph`, `test_ph`, `fit_aft`, `cumulative_incidence`, etc.), imported in the setup, are used again in the solutions.

### Exercise 5.1 ⭐ — Censoring and Kaplan-Meier by hand (sections 5.1 and 5.2)

The owner follows six customers: $(4,\text{left})$, $(7,\text{censored})$, $(9,\text{left})$, $(12,\text{left})$, $(15,\text{censored})$, $(20,\text{censored})$ (durations in months). (a) Compute the mean of all the durations, then the mean for the departed customers only. (b) Compute the Kaplan-Meier curve by hand. (c) Give the median survival time. (d) Compute the restricted mean survival time up to 20 months.

### Exercise 5.2 ⭐ — Relations between the functions (section 5.1)

At age $t$ of the relationship (in months), a customer has a hazard $h(t)=0.0008\,t$. (a) Deduce $H(t)$ and $S(t)$. (b) Compute $S(24)$ and the median. (c) Which Weibull distribution is this? Give its mean duration.

### Exercise 5.3 ⭐ — Constant rate (section 5.1)

In a sample, we observe 40 departures for a total exposure of 1,600 customer-months. (a) Estimate the monthly departure rate $\lambda$ (exponential), its standard error and a 95% confidence interval. (b) Estimate $S(24)$ and the mean duration. (c) Test $H_0:\lambda=0.03$ with the Wald test and with the likelihood ratio.

### Exercise 5.4 ⭐⭐ — Greenwood (section 5.2)

Eight customers: $(2,1)$, $(3,1)$, $(3,1)$, $(5,0)$, $(6,1)$, $(8,0)$, $(9,1)$, $(11,0)$ (duration, then 1 = left, 0 = censored). Build the Kaplan-Meier table (with the ties), then give $\hat S(6)$, its Greenwood standard error and its 95% log-log confidence interval.

### Exercise 5.5 ⭐⭐ — Log-rank (section 5.2)

Two groups of five customers. Group A: $(3,1)$, $(6,1)$, $(8,0)$, $(10,1)$, $(12,0)$. Group B: $(5,1)$, $(7,1)$, $(9,1)$, $(11,0)$, $(13,0)$. Compute the log-rank test by hand (a table at the departure times: risk sets, expected departures, variances), conclude, then check with `statsmodels`.

### Exercise 5.6 ⭐⭐ — Restricted mean survival time (section 5.2)

The survival curves of two campaigns are step functions. Campaign A: $S=1$ up to 6 months, $0.8$ on $[6,12)$, $0.5$ on $[12,18)$, $0.3$ afterwards. Campaign B: $S=1$ up to 9 months, $0.9$ on $[9,15)$, $0.7$ on $[15,21)$, $0.6$ afterwards. Compute the restricted mean survival time at 24 months for each campaign, and their difference. What does this number mean?

### Exercise 5.7 ⭐⭐ — Reading a Cox output (section 5.3)

A Cox model gives: welcome offer $\hat\beta=-0.40$ (SE $0.065$), age $\hat\beta=-0.0136$ (SE $0.0030$), Social channel (versus Shop) $\hat\beta=0.635$ (SE $0.084$). (a) For each variable, give the hazard ratio, its 95% CI and the Wald $z$. (b) What is the effect of ten more years of age? (c) What is the hazard ratio of a Social customer *with* the offer versus a Shop customer *without* the offer, at the same age? (d) The survival at 24 months of a reference customer is 0.80: what is it for the same customer with the offer? (e) A Weibull AFT model gives $\hat\gamma_{\text{offer}}=0.35$ with $\hat\sigma=0.74$: what is the equivalent hazard ratio?

### Exercise 5.8 ⭐⭐ — Immortal time bias (section 5.3)

Simulate 2,000 customers whose durations are exponential with a rate of 2% per month (seed 8), censored uniformly between 18 and 48 months. A gift is given in month 6 to half of the customers still present. Estimate the effect of the gift (which has none) (a) by treating "received the gift" as a fixed variable, (b) correctly, with a time-dependent variable. Comment.

### Exercise 5.9 ⭐⭐ — Estimating the Weibull shape in two ways (section 5.4)

For all 2,000 customers (without covariates), estimate the shape $k$ of the Weibull distribution (a) with the Weibull plot: regression of $\ln(-\ln\hat S_{KM})$ on $\ln t$ between 6 and 60 months; (b) by maximum likelihood. Compare, and explain the gap with the value $k=1.35$ used to simulate the data.

### Exercise 5.10 ⭐⭐⭐ — Log-rank and Cox (section 5.3)

(a) Show that the score of the Cox model with one binary variable at $\beta=0$ is $O_1-E_1$. (b) Check numerically, on the 2,000 customers (variable `welcome_offer`), that the score statistic $U^2/I$ is very close to the log-rank $\chi^2$. Why is it not *exactly* equal?

### Exercise 5.11 ⭐⭐⭐ — Deciding: the break-even point (section 5.4)

Go back to the mean survival curves with and without the offer in 5.4.5. The welcome offer now costs \$25 per customer. From what **monthly margin** per active customer does it pay for itself, with a discount rate of 1% per month? And with 2%?

### Exercise 5.12 ⭐⭐⭐ — Competing risks by hand (section 5.5)

Eight customers, durations and causes of exit (0 = censored, 1 = voluntary departure, 2 = forced closure): $(1,1)$, $(2,2)$, $(3,1)$, $(4,0)$, $(5,2)$, $(6,1)$, $(7,0)$, $(9,2)$. Compute by hand the cumulative incidences $\hat F_1$ and $\hat F_2$ (Aalen-Johansen estimator) and the overall survival. Check that $\hat S+\hat F_1+\hat F_2=1$. Compare $\hat F_1$ with "$1-\mathrm{KM}$", where cause 2 is treated as censoring.

### Exercise 5.13 ⭐⭐⭐ — Proportional hazards on real data (section 5.3)

Go back to the Rossi repeat offending data (5.3.9). Apply the score test of proportional hazards from 5.3.5 to each of the seven covariates. Which variables are a problem? What would you do?

## Solutions

### Solution 5.1

(a) Mean of all the durations: $(4+7+9+12+15+20)/6\approx11.17$ months; mean for the departed customers only: $(4+9+12)/3\approx8.33$ months. Both are biased (5.1.1). (b) Departures in months 4, 9 and 12. At 4 months, 6 customers at risk: $5/6=0.833$. At 9 months (the customer censored at 7 is out), 4 customers at risk: $0.833\times3/4=0.625$. At 12 months, 3 customers at risk: $0.625\times2/3=0.417$. (c) The curve goes below 0.5 in month 12: **median = 12 months**. (d) $\mathrm{RMST}(20)=4\times1+5\times0.833+3\times0.625+8\times0.417=4+4.167+1.875+3.333=13.375$ months.

```python
import numpy as np
import pandas as pd
from scipy import stats

y1 = np.array([4, 7, 9, 12, 15, 20.]); d1 = np.array([1, 0, 1, 1, 0, 0])
tj1, n1, dj1, S1_, gw1 = kaplan_meier(y1, d1)
print("mean of all the durations:", round(y1.mean(), 2), "| departed only:", round(y1[d1 == 1].mean(), 2))
print("S at the departure times", tj1, ":", S1_.round(4), "| at risk:", n1)
print("median:", tj1[S1_ <= 0.5][0], "| RMST(20):", round(rmst(tj1, S1_, 20), 3))
```
<!--output-->
```text
mean of all the durations: 11.17 | departed only: 8.33
S at the departure times [ 4.  9. 12.] : [0.8333 0.625  0.4167] | at risk: [6 4 3]
median: 12.0 | RMST(20): 13.375
```

### Solution 5.2

(a) $H(t)=\int_0^t0.0008u\,du=0.0004\,t^2$, so $S(t)=\exp(-0.0004\,t^2)$. (b) $S(24)=\exp(-0.0004\times576)=e^{-0.2304}\approx0.794$; the median satisfies $0.0004\,t^2=\ln2$, so $t=\sqrt{\ln2/0.0004}\approx41.6$ months. (c) A Weibull has $H(t)=(t/\sigma)^k$: we read $k=2$ and $\sigma^{-2}=0.0004$, that is $\sigma=50$ months. The mean duration is $\sigma\,\Gamma(1+1/k)=50\,\Gamma(1.5)\approx44.3$ months.

```python
from math import gamma, log
from scipy.integrate import quad
print("S(24) =", round(np.exp(-0.0004 * 24 ** 2), 4), "| median =", round(np.sqrt(log(2) / 0.0004), 2))
print("mean from the formula:", round(50 * gamma(1.5), 2), "| by integrating S:", round(quad(lambda t: np.exp(-0.0004 * t ** 2), 0, np.inf)[0], 2))
```
<!--output-->
```text
S(24) = 0.7942 | median = 41.63
mean from the formula: 44.31 | by integrating S: 44.31
```

### Solution 5.3

(a) $\hat\lambda=D/E=40/1600=0.025$ per month; $\widehat{se}=\hat\lambda/\sqrt D=0.025/\sqrt{40}\approx0.00395$; 95% CI: $0.025\pm1.96\times0.00395$, that is $[0.0173, 0.0327]$. (b) $\hat S(24)=e^{-0.025\times24}=e^{-0.6}\approx0.549$; mean duration $1/\hat\lambda=40$ months. (c) Wald: $z=(0.025-0.03)/0.00395\approx-1.26$, $p\approx0.21$. Likelihood ratio: $2[\ell(\hat\lambda)-\ell(0.03)]=2[D\ln(\hat\lambda/0.03)-(\hat\lambda-0.03)E]=2[40\ln(0.8333)+8]\approx1.41$, $p\approx0.23$. The two tests reach the same conclusion: **we do not reject** $\lambda=0.03$ (the data are compatible with this rate too).

```python
D, E = 40, 1600
lam = D / E; se = lam / np.sqrt(D)
print(f"lambda = {lam:.4f}, SE = {se:.5f}, 95% CI = [{lam - 1.96 * se:.4f}, {lam + 1.96 * se:.4f}]")
print(f"S(24) = {np.exp(-lam * 24):.4f}, mean duration = {1 / lam:.1f} months")
z = (lam - 0.03) / se
lr = 2 * (D * np.log(lam / 0.03) - (lam - 0.03) * E)
print(f"Wald: z = {z:.3f}, p = {2 * stats.norm.sf(abs(z)):.3f} | likelihood ratio: chi2 = {lr:.3f}, p = {stats.chi2.sf(lr, 1):.3f}")
```
<!--output-->
```text
lambda = 0.0250, SE = 0.00395, 95% CI = [0.0173, 0.0327]
S(24) = 0.5488, mean duration = 40.0 months
Wald: z = -1.265, p = 0.206 | likelihood ratio: chi2 = 1.414, p = 0.234
```

### Solution 5.4

Departures: month 2 (1 departure, 8 at risk: $7/8$), month 3 (2 departures, 7 at risk: $5/7$), month 6 (1 departure, 4 at risk, because the customer censored at 5 is out: $3/4$), month 9 (1 departure, 2 at risk: $1/2$). Hence $\hat S(2)=0.875$, $\hat S(3)=0.875\times5/7=0.625$, $\hat S(6)=0.625\times3/4=0.469$, $\hat S(9)=0.234$. Greenwood: $\sum\frac{d_j}{n_j(n_j-d_j)}=\frac1{8\times7}+\frac2{7\times5}+\frac1{4\times3}=0.0179+0.0571+0.0833=0.1583$; the standard error of $\hat S(6)$ is $0.469\times\sqrt{0.1583}\approx0.187$. Log-log interval: $\hat S^{\exp(\pm1.96\sqrt{G}/|\ln\hat S|)}$ with $1.96\times\sqrt{0.1583}/|\ln0.469|=0.780/0.757=1.03$, hence $[0.469^{2.80}, 0.469^{1/2.80}]\approx[0.12, 0.76]$: a huge interval, for lack of data.

```python
y4 = np.array([2, 3, 3, 5, 6, 8, 9, 11.]); d4 = np.array([1, 1, 1, 0, 1, 0, 1, 0])
tj4, n4, dj4, S4, gw4 = kaplan_meier(y4, d4)
print(pd.DataFrame({"t_j": tj4, "at risk": n4, "departures": dj4, "S": S4.round(4), "Greenwood sum": gw4.round(4)}).to_string(index=False))
s, plain, log_, loglog = intervals(6, tj4, S4, gw4)
print(f"S(6) = {s:.4f}; SE = {s * np.sqrt(surv_at(6, tj4, gw4)):.4f}; log-log CI = [{loglog[0]:.3f}, {loglog[1]:.3f}]")
```
<!--output-->
```text
 t_j  at risk  departures      S  Greenwood sum
 2.0        8           1 0.8750         0.0179
 3.0        7           2 0.6250         0.0750
 6.0        4           1 0.4688         0.1583
 9.0        2           1 0.2344         0.6583
S(6) = 0.4688; SE = 0.1865; log-log CI = [0.120, 0.763]
```

### Solution 5.5

At the departure times 3, 5, 6, 7, 9 and 10, there are respectively $n_j=10,9,8,7,5,4$ customers at risk, of whom $n_{Aj}=5,4,4,3,2,2$ are in group A. Each time has a single departure: $E_{Aj}=n_{Aj}/n_j$ and $V_j=\frac{n_{Aj}}{n_j}(1-\frac{n_{Aj}}{n_j})$. The code gives the details:

```python
y5 = np.array([3, 6, 8, 10, 12, 5, 7, 9, 11, 13.]); d5 = np.array([1, 1, 0, 1, 0, 1, 1, 1, 0, 0])
g5 = np.array(["A"] * 5 + ["B"] * 5)
rows, O1, E1, V1 = [], 0, 0.0, 0.0
for t in np.unique(y5[d5 == 1]):
    n_ = int(np.sum(y5 >= t)); nA = int(np.sum((y5 >= t) & (g5 == "A")))
    dd = int(np.sum((y5 == t) & (d5 == 1))); dA = int(np.sum((y5 == t) & (d5 == 1) & (g5 == "A")))
    e = dd * nA / n_; v = dd * (nA / n_) * (1 - nA / n_) * (n_ - dd) / (n_ - 1)
    rows.append((t, n_, nA, dd, dA, round(e, 4), round(v, 4))); O1 += dA; E1 += e; V1 += v
print(pd.DataFrame(rows, columns=["t_j", "n_j", "n_Aj", "d_j", "departure in A", "E_Aj", "V_j"]).to_string(index=False))
chi5 = (O1 - E1) ** 2 / V1
print(f"O_A = {O1}, E_A = {E1:.3f}, V = {V1:.3f}, chi2 = {chi5:.3f}, p = {stats.chi2.sf(chi5, 1):.3f}")
from statsmodels.duration.survfunc import survdiff
print("statsmodels: chi2 = %.3f, p = %.3f" % survdiff(y5, d5, g5))
```
<!--output-->
```text
 t_j  n_j  n_Aj  d_j  departure in A   E_Aj    V_j
 3.0   10     5    1               1 0.5000 0.2500
 5.0    9     4    1               0 0.4444 0.2469
 6.0    8     4    1               1 0.5000 0.2500
 7.0    7     3    1               0 0.4286 0.2449
 9.0    5     2    1               0 0.4000 0.2400
10.0    4     2    1               1 0.5000 0.2500
O_A = 3, E_A = 2.773, V = 1.482, chi2 = 0.035, p = 0.852
statsmodels: chi2 = 0.035, p = 0.852
```

Group A has 3 departures for 2.77 expected: $\chi^2\approx0.03$, $p\approx0.85$. With ten customers, we cannot conclude anything; this is perfectly normal, and it is the reason why we do not compare groups this small.

### Solution 5.6

$\mathrm{RMST}_A(24)=6\times1+6\times0.8+6\times0.5+6\times0.3=6+4.8+3+1.8=15.6$ months; $\mathrm{RMST}_B(24)=9\times1+6\times0.9+6\times0.7+3\times0.6=9+5.4+4.2+1.8=20.4$ months. The difference is **4.8 months**: on average, over the first 24 months, a customer from campaign B remains a customer 4.8 months longer than a customer from campaign A. Unlike the hazard ratio, this quantity can be interpreted without assuming proportional hazards, and it reads directly in units of time (or, multiplied by the monthly margin, in dollars).

```python
tjA, SA = np.array([6, 12, 18.]), np.array([0.8, 0.5, 0.3])
tjB, SB = np.array([9, 15, 21.]), np.array([0.9, 0.7, 0.6])
print("RMST(24) A:", round(rmst(tjA, SA, 24), 2), "| B:", round(rmst(tjB, SB, 24), 2), "| difference:", round(rmst(tjB, SB, 24) - rmst(tjA, SA, 24), 2))
```
<!--output-->
```text
RMST(24) A: 15.6 | B: 20.4 | difference: 4.8
```

### Solution 5.7

(a) $\mathrm{HR}=e^{\hat\beta}$, CI $=e^{\hat\beta\pm1.96\,se}$, $z=\hat\beta/se$: offer $0.670$ ($[0.590, 0.761]$, $z=-6.15$); age $0.986$ ($[0.981, 0.992]$, $z=-4.53$); Social $1.887$ ($[1.60, 2.22]$, $z=7.56$). (b) $e^{10\times(-0.0136)}\approx0.873$: ten more years reduce the hazard by about 13%. (c) The effects multiply: $e^{-0.40+0.635}=e^{0.235}\approx1.26$ (the Social channel outweighs the offer). (d) $S(t\mid x)=S_0(t)^{\exp(x^\top\beta)}$: $0.80^{0.670}\approx0.861$. (e) $\hat\beta=-\hat\gamma/\hat\sigma=-0.35/0.74\approx-0.473$, that is $\mathrm{HR}=e^{-0.473}\approx0.623$.

```python
b = np.array([-0.40, -0.0136, 0.635]); se_ = np.array([0.065, 0.0030, 0.084])
print(pd.DataFrame({"HR": np.exp(b), "CI low": np.exp(b - 1.96 * se_), "CI high": np.exp(b + 1.96 * se_), "z": b / se_}, index=["offer", "age", "Social"]).round(3).to_string())
print("+10 years:", round(np.exp(10 * b[1]), 3), "| Social with offer / Shop without offer:", round(np.exp(b[0] + b[2]), 3))
print("S(24) with offer:", round(0.80 ** np.exp(b[0]), 3), "| HR from the AFT model:", round(np.exp(-0.35 / 0.74), 3))
```
<!--output-->
```text
           HR  CI low  CI high      z
offer   0.670   0.590    0.761 -6.154
age     0.986   0.981    0.992 -4.533
Social  1.887   1.601    2.225  7.560
+10 years: 0.873 | Social with offer / Shop without offer: 1.265
S(24) with offer: 0.861 | HR from the AFT model: 0.623
```

### Solution 5.8

In analysis (a), the gift is given only to those who **survived** until month 6: they have a guaranteed head start, and the model sees a protective effect that does not exist. In analysis (b), the gift is a variable that goes from 0 to 1 in month 6 (two episodes for the customers concerned), and only the customers **present in month 6** are compared with each other.

```python
from statsmodels.duration.hazard_regression import PHReg

rng = np.random.default_rng(8)
N = 2000
T = rng.exponential(1 / 0.02, N)
C = rng.uniform(18, 48, N)
Y, D = np.minimum(T, C), (T <= C).astype(int)
gift = (Y > 6) & (rng.random(N) < 0.5)
naive = PHReg(Y, gift.astype(float)[:, None], status=D, ties="efron").fit()
holders = np.where(gift)[0]
start = np.concatenate([np.zeros(N), np.full(len(holders), 6.0)])
end = np.concatenate([np.where(gift, 6.0, Y), Y[holders]])
status = np.concatenate([np.where(gift, 0, D), D[holders]])
x_tv = np.concatenate([np.zeros(N), np.ones(len(holders))])
right = PHReg(end, x_tv[:, None], status=status, entry=start, ties="efron").fit()
for name, m in (("naive (fixed variable)", naive), ("correct (time-dependent)", right)):
    print(f"{name:<28} HR = {np.exp(m.params[0]):.2f}  95% CI [{np.exp(m.params[0] - 1.96 * m.bse[0]):.2f}, {np.exp(m.params[0] + 1.96 * m.bse[0]):.2f}]")
```
<!--output-->
```text
naive (fixed variable)       HR = 0.64  95% CI [0.56, 0.74]
correct (time-dependent)     HR = 1.00  95% CI [0.86, 1.16]
```

The naive analysis concludes that there is a clear protective effect (an HR well below 1); the correct analysis finds no effect (HR close to 1, interval containing 1). This is **immortal time bias**.

### Solution 5.9

(a) If $S(t)=\exp[-(t/\sigma)^k]$, then $\ln(-\ln S)=k\ln t-k\ln\sigma$: the slope of the line is $k$. (b) Maximum likelihood without covariates is the estimate $k=1/\hat\sigma$ given by `fit_aft` with a single column of 1s.

```python
c = pd.read_csv("data/customers.csv")
y, d = c["tenure_months"].to_numpy(), c["churn"].to_numpy()
tj_, _, _, S_, _ = kaplan_meier(y, d)
keep = (tj_ >= 6) & (tj_ <= 60)
slope, inter, r, _, _ = stats.linregress(np.log(tj_[keep]), np.log(-np.log(S_[keep])))
ml = fit_aft("weibull", y, d, np.ones((len(y), 1)))
print(f"shape from the Weibull plot: k = {slope:.3f} (r = {r:.3f}) | shape by maximum likelihood: k = {1 / np.exp(ml['theta'][-1]):.3f}")
```
<!--output-->
```text
shape from the Weibull plot: k = 1.296 (r = 1.000) | shape by maximum likelihood: k = 1.281
```

The two methods give a shape close to 1.3 (1.30 and 1.28), slightly below the true value of 1.35. The reason is the one given in 5.4.7: when we **ignore the covariates** (offer, channel, age, unobserved service factor), the hazard of the population is a mixture of individual hazards, and it appears to grow more slowly. Adding the measured covariates in the model of 5.4.3 raised the shape to 1.32, and adding the unobserved factor (the "oracle" model of 5.4.7) raised it to 1.40. This downward bias disappears, leaving only sampling error, when we take *all* the covariates into account, including those we do not measure. The two estimation methods (plot, maximum likelihood) agree with each other; it is the *model* that is incomplete, not the method.

### Solution 5.10

(a) At $\beta=0$, $e^{\beta x_k}=1$: the weighted mean of $x$ in the risk set $R_j$ is the proportion $n_{1j}/n_j$ of customers in group 1. The score is $\sum_j\sum_{i\text{ leaving at }t_j}\big(x_i-n_{1j}/n_j\big)=\sum_j\big(d_{1j}-d_j\,n_{1j}/n_j\big)=O_1-E_1$. (b) The information at $\beta=0$ is $\sum_{i}\mathrm{Var}_{R_i}(x)=\sum_i\frac{n_{1}}{n}(1-\frac{n_{1}}{n})$ (a sum over *each* departure), whereas the log-rank test uses the hypergeometric variance, with the factor $\frac{n_j-d_j}{n_j-1}$ that corrects for simultaneous departures. The two coincide exactly when there are **never** any ties.

```python
off = c["welcome_offer"].to_numpy().astype(float)
U0, I0 = score_info(0.0, y, d, off)                       # function from 5.3.2: loop over each departure (Breslow's method for ties)
O, E, chi_lr, _, _ = logrank(y, d, off)
print(f"Cox: score U = {U0:.3f}, information I = {I0:.3f}, U²/I = {U0 ** 2 / I0:.3f}")
print(f"log-rank: O1 - E1 = {O[1] - E[1]:.3f}, chi2 = {chi_lr:.3f}")
```
<!--output-->
```text
Cox: score U = -92.383, information I = 240.231, U²/I = 35.527
log-rank: O1 - E1 = -92.383, chi2 = 35.535
```

The score is exactly $O_1-E_1$ (same value, sign included, since $x=1$ denotes the group with the offer), and the two statistics differ by only 0.008 out of 35.5: the difference comes from the correction for ties in the variance.

### Solution 5.11

The discounted gain of the offer is $\Delta=\sum_t(S_1(t)-S_0(t))(1+r)^{-t}$ "discounted months of presence"; the offer pays for itself if $m\,\Delta>25$, that is $m>m^\star=25/\Delta$.

```python
Xc = np.column_stack([np.ones(len(c)), pd.get_dummies(c[["welcome_offer", "age", "acquisition_channel"]], drop_first=True, dtype=float).to_numpy()])
wb = fit_aft("weibull", y, d, Xc)                             # the book's Weibull (5.4.3): shape k and scale of each customer
k_hat, lam_i, months = 1 / np.exp(wb["theta"][-1]), np.exp(Xc @ wb["theta"][:-1]), np.arange(240)
S_group = lambda mask: np.array([np.mean(np.exp(-(t / lam_i[mask]) ** k_hat)) for t in months])
S0, S1 = S_group((c["welcome_offer"] == 0).to_numpy()), S_group((c["welcome_offer"] == 1).to_numpy())
cost = 25.0
for r in (0.01, 0.02):
    v = (1 + r) ** (-months)
    delta = np.sum((S1 - S0) * v)
    print(f"rate {100 * r:.0f}%/month: gain in discounted months of presence = {delta:.3f} -> break-even margin m* = ${cost / delta:.2f}/month")
```
<!--output-->
```text
rate 1%/month: gain in discounted months of presence = 6.663 -> break-even margin m* = $3.75/month
rate 2%/month: gain in discounted months of presence = 4.124 -> break-even margin m* = $6.06/month
```

With a discount rate of 1% per month, the offer pays for itself as soon as the monthly margin per active customer exceeds about **\$3.75**; with 2%, it takes about **\$6**. The offer is therefore much easier to justify when the margin is high: this is the practical reading of the sensitivity table in 5.4.5.

### Solution 5.12

Exit times: 1, 2, 3, 5, 6, 9 (the censored customers of months 4 and 7 only reduce the risk sets). In month 1 ($n=8$): $d_1=1$; month 2 ($n=7$): $d_2=1$; month 3 ($n=6$): $d_1=1$; month 5 ($n=4$): $d_2=1$; month 6 ($n=3$): $d_1=1$; month 9 ($n=1$): $d_2=1$. We apply $\hat F_k(t)=\sum\hat S(t_j^-)\,d_{kj}/n_j$.

```python
y12 = np.array([1, 2, 3, 4, 5, 6, 7, 9.]); c12 = np.array([1, 2, 1, 0, 2, 1, 0, 2])
tj12, S12, (F1_12, F2_12) = cumulative_incidence(y12, c12)
print(pd.DataFrame({"t_j": tj12, "S": S12, "F1": F1_12, "F2": F2_12, "S + F1 + F2": S12 + F1_12 + F2_12}).round(4).to_string(index=False))
tj_n12, S_n12, (F1_naive12,) = cumulative_incidence(y12, np.where(c12 == 1, 1, 0))
print("1 - KM (cause 2 treated as censoring), at the times of cause 1:", (1 - S_n12).round(4), "| correct F1 at the last time of cause 1:", round(F1_12[-2], 4))
```
<!--output-->
```text
 t_j      S     F1     F2  S + F1 + F2
 1.0 0.8750 0.1250 0.0000          1.0
 2.0 0.7500 0.1250 0.1250          1.0
 3.0 0.6250 0.2500 0.1250          1.0
 5.0 0.4688 0.2500 0.2812          1.0
 6.0 0.3125 0.4062 0.2812          1.0
 9.0 0.0000 0.4062 0.5938          1.0
1 - KM (cause 2 treated as censoring), at the times of cause 1: [0.125  0.2708 0.5139] | correct F1 at the last time of cause 1: 0.4062
```

The sum $\hat S+\hat F_1+\hat F_2$ is 1 at each time. At 6 months, the probability of voluntary departure is $\hat F_1(6)=0.406$; by treating cause 2 as censoring, we would get "$1-\mathrm{KM}$" $=0.514$, which is 11 points too high: the competition from the forced closures that have already happened (in months 2 and 5) is ignored.

### Solution 5.13

We apply `test_ph` to the Cox fit of the Rossi data (the function `cox_ph` from 5.3.3 accepts any covariate matrix).

```python
from lifelines.datasets import load_rossi

rossi = load_rossi()
Xr = rossi.drop(columns=["week", "arrest"])
fit_r = cox_ph(rossi["week"].to_numpy(), rossi["arrest"].to_numpy(), Xr.to_numpy())
chi_r, chi_glob_r = test_ph(rossi["week"].to_numpy(), rossi["arrest"].to_numpy(), Xr.to_numpy(), fit_r)
out = pd.DataFrame({"HR (Breslow)": np.exp(fit_r["beta"]), "chi2 PH": chi_r, "p": stats.chi2.sf(chi_r, 1)}, index=Xr.columns)
print(out.round(3).to_string())
print(f"global test: chi2 = {chi_glob_r:.2f} (7 df), p = {stats.chi2.sf(chi_glob_r, 7):.3f}")
```
<!--output-->
```text
      HR (Breslow)  chi2 PH      p
fin          0.685    1.371  0.242
age          0.944    0.893  0.345
race         1.369    2.245  0.134
wexp         0.860    4.128  0.042
mar          0.649    0.089  0.765
paro         0.919    0.021  0.886
prio         1.095    1.618  0.203
global test: chi2 = 10.93 (7 df), p = 0.142
```

Proportionality is plausible for six of the seven covariates. Only work experience (`wexp`) has a p-value below 0.05 ($p=0.042$), and the **global** test rejects nothing ($p=0.14$). With seven tests, a p-value of 0.04 often appears by chance (Volume I, section 3.5.5): it is not proof of a violation. The careful approach: draw the log-log plot of `wexp`, and if a doubt remains, **stratify** on this variable (it is binary) or add an effect that depends on time, then see whether the other coefficients move, in particular that of the financial aid. If they do not, the main conclusion is robust.

---


---

# Chapter 6: Bayesian Statistics and Simulation — exercises and applications

> 🧭 This workbook chapter goes with chapter 6 of the book. It contains six guided **applications** (one per section of the book) and fourteen solved **exercises**. The data are those of the volume: `data/customers.csv` (2,000 simulated customers); some applications simulate their own data with a fixed seed. Prerequisite: having read the matching section of the book.

## Applications

### Setup (run this first)

All the applications and solutions share the tools below: imports, data, and a few small functions (random walk Metropolis in dimension 1 and in any dimension, effective sample size, split $\widehat R$). The algorithms are explained in sections 6.3 and 6.4 of the book.

```python
import numpy as np
import pandas as pd
from scipy import stats

customers = pd.read_csv("data/customers.csv")
print(customers.shape, "| channels:", sorted(customers["acquisition_channel"].unique()))
```
<!--output-->
```text
(2000, 12) | channels: ['Shop', 'Social', 'Website']
```

```python
def metropolis_1d(logp, x0, n, step, rng):
    """Random walk Metropolis in dimension 1: proposal x' = x + step * N(0, 1)."""
    x, lp = x0, logp(x0)
    chain, accepted = np.empty(n), 0
    for i in range(n):
        prop = x + step * rng.standard_normal()
        lpp = logp(prop)
        if np.log(rng.random()) < lpp - lp:               # acceptance rule, in logarithms
            x, lp = prop, lpp
            accepted += 1
        chain[i] = x                                      # the same value is counted again after a rejection
    return chain, accepted / n

def metropolis_multi(logp, x0, n, cov_prop, rng):
    """Same algorithm in any dimension: Gaussian proposal with covariance cov_prop."""
    L = np.linalg.cholesky(cov_prop)
    x, lp = x0.copy(), logp(x0)
    chain, accepted = np.empty((n, len(x0))), 0
    for i in range(n):
        prop = x + L @ rng.standard_normal(len(x0))
        lpp = logp(prop)
        if np.log(rng.random()) < lpp - lp:
            x, lp = prop, lpp
            accepted += 1
        chain[i] = x
    return chain, accepted / n
```

```python
def autocorr(x, max_lag):
    x = np.asarray(x, dtype=float) - np.mean(x)
    n = len(x)
    f = np.fft.rfft(x, 2 * n)                               # Fourier transform with zero padding
    ac = np.fft.irfft(f * np.conj(f))[:n]
    return (ac / ac[0])[: max_lag + 1]

def ess(x):
    """Effective sample size; the sum of autocorrelations stops at the first negative one."""
    rho = autocorr(x, max_lag=min(len(x) // 2, 1000))
    total = 0.0
    for r in rho[1:]:
        if r < 0:
            break
        total += r
    return len(x) / (1 + 2 * total)

def split_rhat(ch):
    """ch: array (m chains, n iterations). Gelman-Rubin split R-hat."""
    m, n = ch.shape
    parts = np.concatenate([ch[:, : n // 2], ch[:, n // 2 : 2 * (n // 2)]], axis=0)   # 2m chains of length n/2
    N = parts.shape[1]
    W = parts.var(axis=1, ddof=1).mean()
    B = N * parts.mean(axis=1).var(ddof=1)
    return np.sqrt(((N - 1) / N * W + B / N) / W)
```

### Application 6.1 — Does the welcome offer work? (section 6.1)

**Goal.** Quantify, with posterior distributions, the effect of the welcome offer (assigned at random) on repurchase within 12 months, then test how solid the conclusion is (different priors) and make a prediction.

**Step 1: the counts.** How many customers and repurchases are there in each group?

```python
counts = customers.groupby("welcome_offer")["repurchase_12m"].agg(customers="size", repurchases="sum")
counts["frequency"] = (counts["repurchases"] / counts["customers"]).round(4)
print(counts)
```
<!--output-->
```text
               customers  repurchases  frequency
welcome_offer                                   
0                    985          441     0.4477
1                   1015          578     0.5695
```

**Step 2: one posterior per group.** With a $\mathrm{Beta}(1,1)$ prior, the posterior of each group is $\mathrm{Beta}(1+y,\,1+n-y)$.

```python
post = {}
for group, row in counts.iterrows():
    a_post = 1 + row["repurchases"]
    b_post = 1 + row["customers"] - row["repurchases"]
    post[group] = stats.beta(a_post, b_post)
    low, high = post[group].ppf([0.025, 0.975])
    print(f"offer = {group}: Beta({a_post:.0f}, {b_post:.0f}) | mean {post[group].mean():.4f} | "
          f"95% credible interval: [{low:.4f}, {high:.4f}]")
```
<!--output-->
```text
offer = 0: Beta(442, 545) | mean 0.4478 | 95% credible interval: [0.4169, 0.4789]
offer = 1: Beta(579, 438) | mean 0.5693 | 95% credible interval: [0.5388, 0.5996]
```

**Step 3: the distribution of the difference.** Draw from both distributions and subtract.

```python
rng = np.random.default_rng(61)
S = 200_000
theta1 = post[1].rvs(S, random_state=rng)
theta0 = post[0].rvs(S, random_state=rng)
delta = theta1 - theta0
print(f"mean of the difference           : {delta.mean():.4f}")
print(f"95% credible interval            : [{np.percentile(delta, 2.5):.4f}, {np.percentile(delta, 97.5):.4f}]")
print(f"P(the offer raises repurchase)   : {(delta > 0).mean():.5f}")
print(f"P(the effect exceeds 5 points)   : {(delta > 0.05).mean():.4f}")
print(f"P(the effect exceeds 10 points)  : {(delta > 0.10).mean():.4f}")
```
<!--output-->
```text
mean of the difference           : 0.1214
95% credible interval            : [0.0778, 0.1647]
P(the offer raises repurchase)   : 1.00000
P(the effect exceeds 5 points)   : 0.9993
P(the effect exceeds 10 points)  : 0.8346
```

*Reading.* None of the 200,000 draws gives a negative difference: the offer almost certainly raises repurchase, by about 12 points (between 8 and 16 with 95% probability). The probability that the effect exceeds 10 points is 83%.

**Step 4: equal-tailed interval or HPD?** For a skewed distribution (a new channel tested on 20 customers, a single repurchase), the two intervals differ.

```python
def hpd(dist, mass=0.95, steps=2000):
    """Shortest interval with probability `mass`: slide a window of quantiles."""
    low = np.linspace(0, 1 - mass, steps)
    widths = dist.ppf(low + mass) - dist.ppf(low)
    i = widths.argmin()
    return dist.ppf(low[i]), dist.ppf(low[i] + mass)

skewed = stats.beta(1 + 1, 1 + 19)
print("Beta(2, 20)  mean:", round(skewed.mean(), 4))
print("equal-tailed: [%.4f, %.4f]  width %.4f" % (*skewed.ppf([0.025, 0.975]), np.diff(skewed.ppf([0.025, 0.975]))[0]))
h = hpd(skewed)
print("HPD         : [%.4f, %.4f]  width %.4f" % (*h, h[1] - h[0]))
```
<!--output-->
```text
Beta(2, 20)  mean: 0.0909
equal-tailed: [0.0117, 0.2382]  width 0.2264
HPD         : [0.0026, 0.2080]  width 0.2054
```

**Step 5: sensitivity to the prior.** Redo the calculation for four priors and three sample sizes.

```python
with_offer = customers.loc[customers["welcome_offer"] == 1, "repurchase_12m"].to_numpy()
priors = {"Uniform Beta(1,1)": (1, 1), "Jeffreys Beta(.5,.5)": (0.5, 0.5),
          "Informative Beta(20,20)": (20, 20), "Informative wrong Beta(2,18)": (2, 18)}
rows = []
for n in (10, 100, len(with_offer)):
    y = with_offer[:n].sum()
    for name, (a, b) in priors.items():
        dist = stats.beta(a + y, b + n - y)
        low, high = dist.ppf([0.025, 0.975])
        rows.append({"n": n, "prior": name, "mean": round(dist.mean(), 3), "95% CI": f"[{low:.3f}, {high:.3f}]"})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
   n                        prior  mean         95% CI
  10            Uniform Beta(1,1) 0.333 [0.109, 0.610]
  10         Jeffreys Beta(.5,.5) 0.318 [0.093, 0.606]
  10      Informative Beta(20,20) 0.460 [0.325, 0.598]
  10 Informative wrong Beta(2,18) 0.167 [0.058, 0.317]
 100            Uniform Beta(1,1) 0.549 [0.452, 0.644]
 100         Jeffreys Beta(.5,.5) 0.550 [0.452, 0.645]
 100      Informative Beta(20,20) 0.536 [0.453, 0.617]
 100 Informative wrong Beta(2,18) 0.475 [0.387, 0.564]
1015            Uniform Beta(1,1) 0.569 [0.539, 0.600]
1015         Jeffreys Beta(.5,.5) 0.569 [0.539, 0.600]
1015      Informative Beta(20,20) 0.567 [0.537, 0.597]
1015 Informative wrong Beta(2,18) 0.560 [0.530, 0.590]
```

*Reading.* With $n=10$ the four priors give very different answers (the wrong prior pulls the mean down to 0.167); with $n=1{,}015$ they all lie between 0.560 and 0.569.

**Step 6: the predictive distribution.** Out of 100 new customers who get the offer, how many will buy again? Compare the plug-in, the exact beta-binomial distribution and the simulation.

```python
n_new = 100
plug = stats.binom(n_new, with_offer.mean())
pred = stats.betabinom(n_new, post[1].args[0], post[1].args[1])
for name, dist in (("plug-in  Bin(100, θ̂)", plug), ("beta-binomial predictive", pred)):
    print(f"{name:28s} mean {dist.mean():6.2f} | std dev {dist.std():5.2f} | "
          f"95% interval [{dist.ppf(0.025):.0f}, {dist.ppf(0.975):.0f}]")
rng = np.random.default_rng(63)
theta_s = post[1].rvs(100_000, random_state=rng)
y_s = rng.binomial(n_new, theta_s)
print(f"simulation: mean {y_s.mean():.2f}, std dev {y_s.std():.2f}, "
      f"95% interval [{np.percentile(y_s, 2.5):.0f}, {np.percentile(y_s, 97.5):.0f}]")
```
<!--output-->
```text
plug-in  Bin(100, θ̂)        mean  56.95 | std dev  4.95 | 95% interval [47, 67]
beta-binomial predictive     mean  56.93 | std dev  5.19 | 95% interval [47, 67]
simulation: mean 56.94, std dev 5.20, 95% interval [47, 67]
```

**Going further: coverage.** Does a 95% credible interval cover the true value in 95% of samples? Simulate 20,000 samples of size 30 for four true values of $\theta$ and compare Wald, Wilson and the credible interval.

```python
from statsmodels.stats.proportion import proportion_confint

def coverage(true_theta, n=30, reps=20_000, seed=62):
    rng = np.random.default_rng(seed)
    y = rng.binomial(n, true_theta, reps)
    res = {}
    for method in ("normal", "wilson"):
        low, high = proportion_confint(y, n, alpha=0.05, method=method)
        res[method] = np.mean((low <= true_theta) & (true_theta <= high))
    dist = stats.beta(1 + y, 1 + n - y)
    res["credible"] = np.mean((dist.ppf(0.025) <= true_theta) & (true_theta <= dist.ppf(0.975)))
    return res

print(pd.DataFrame([{"true θ": th, **{k: round(v, 3) for k, v in coverage(th).items()}} for th in (0.05, 0.10, 0.30, 0.50)]).to_string(index=False))
```
<!--output-->
```text
 true θ  normal  wilson  credible
   0.05   0.781   0.940     0.940
   0.10   0.806   0.974     0.974
   0.30   0.954   0.930     0.930
   0.50   0.958   0.958     0.958
```

### Application 6.2 — Should you send the offer to everyone? (section 6.2)

**Goal.** Carry all the uncertainty (two repurchase rates, a margin) through to a decision, with Monte Carlo. Assumptions (made up, to be replaced by the real values): a margin of 30% of the order value, an offer that costs \$1.50 per customer, and a customer who buys again generates an order value drawn from the observed ones.

**Step 1: the ingredients.**

```python
summary = customers.groupby("welcome_offer")["repurchase_12m"].agg(["size", "sum"])
post0 = stats.beta(1 + summary.loc[0, "sum"], 1 + summary.loc[0, "size"] - summary.loc[0, "sum"])
post1 = stats.beta(1 + summary.loc[1, "sum"], 1 + summary.loc[1, "size"] - summary.loc[1, "sum"])
order_values = customers.loc[customers["average_order"] > 0, "average_order"].to_numpy()
margin, cost = 0.30, 1.50
print(f"average order value of the buyers: ${order_values.mean():.2f}; average margin per repurchase: ${margin * order_values.mean():.2f}")
```
<!--output-->
```text
average order value of the buyers: $61.23; average margin per repurchase: $18.37
```

**Step 2: scenarios.** In each of the 100,000 scenarios, draw the two rates and an average margin (bootstrap), then compute $G=(\theta_1-\theta_0)\,m-c$.

```python
rng = np.random.default_rng(625)
S = 100_000
theta1 = post1.rvs(S, random_state=rng)
theta0 = post0.rvs(S, random_state=rng)
m_boot = margin * np.array([rng.choice(order_values, len(order_values)).mean() for _ in range(S // 20)])
m = rng.choice(m_boot, S)
G = (theta1 - theta0) * m - cost                           # net gain per customer, S scenarios
print(f"average net gain per customer: {G.mean():+.3f} dollars")
print(f"90% interval                 : [{np.percentile(G, 5):+.3f}, {np.percentile(G, 95):+.3f}] dollars")
print(f"P(the offer is profitable)   : {(G > 0).mean():.3f}")
print(f"for 5,000 new customers: expected gain {5000 * G.mean():+.0f} dollars; "
      f"in 95% of the scenarios the gain exceeds {5000 * np.percentile(G, 5):+.0f} dollars")
```
<!--output-->
```text
average net gain per customer: +0.731 dollars
90% interval                 : [+0.062, +1.400] dollars
P(the offer is profitable)   : 0.964
for 5,000 new customers: expected gain +3656 dollars; in 95% of the scenarios the gain exceeds +312 dollars
```

*Reading.* The offer is very probably profitable (96%), but the gain per customer stays modest (\$0.73) and the 90% interval comes close to zero. **Your turn:** redo the calculation with a cost of \$2 and a margin of 25%; what happens to the probability of being profitable?

**Step 3: the simulation methods.** Two versions of the same calculation, the probability $P(Z>4)$ of a standard normal, to compare their precision.

```python
rng = np.random.default_rng(628)
n, reps = 10_000, 300
naive = np.array([(rng.standard_normal(n) > 4).mean() for _ in range(reps)])
def importance(n, rng):
    x = rng.normal(4, 1, n)                                    # draw around 4
    return np.mean((x > 4) * stats.norm.pdf(x) / stats.norm.pdf(x, loc=4, scale=1))
imp = np.array([importance(n, rng) for _ in range(reps)])
print(f"exact: {stats.norm.sf(4):.3e} | naive: std dev {naive.std():.3e} ({(naive == 0).mean():.0%} of the estimates are zero) "
      f"| importance: std dev {imp.std():.3e}")
```
<!--output-->
```text
exact: 3.167e-05 | naive: std dev 5.798e-05 (69% of the estimates are zero) | importance: std dev 6.752e-07
```

### Application 6.3 — Bayesian logistic regression of repurchase (section 6.3)

**Goal.** Estimate with Metropolis the five coefficients of a logistic regression of repurchase (offer, standardized age, Social and Website channels; Shop as the reference), with a $\mathcal N(0,2.5^2)$ prior.

**Step 1: the design matrix.**

```python
import statsmodels.api as sm
d = customers.copy()
d["age_c"] = (d["age"] - d["age"].mean()) / d["age"].std()
X = pd.get_dummies(d[["welcome_offer", "acquisition_channel", "age_c"]], columns=["acquisition_channel"], drop_first=True, dtype=float)
X = X.rename(columns={"acquisition_channel_Social": "Social", "acquisition_channel_Website": "Website", "welcome_offer": "offer"})
X = sm.add_constant(X)
names = list(X.columns)
Xm, y = X.to_numpy(), d["repurchase_12m"].to_numpy()
print("columns:", names, "| n =", len(y), "| mean repurchase:", y.mean().round(3))
```
<!--output-->
```text
columns: ['const', 'offer', 'age_c', 'Social', 'Website'] | n = 2000 | mean repurchase: 0.509
```

**Step 2: the log-posterior** (all the modeling is here), and maximum likelihood as a reference point.

```python
def log_post(beta):
    eta = Xm @ beta
    log_lik = np.sum(y * eta - np.logaddexp(0, eta))       # sum of y*eta - log(1 + exp(eta))
    log_prior = -0.5 * np.sum(beta**2) / 2.5**2            # centered normal prior, standard deviation 2.5
    return log_lik + log_prior

mle = sm.Logit(y, Xm).fit(disp=0)
print("log-posterior at the MLE:", round(log_post(mle.params), 2))
```
<!--output-->
```text
log-posterior at the MLE: -1355.46
```

**Step 3: four chains.** Gaussian proposal with covariance $\frac{2.38^2}{d}\hat\Sigma$ ($\hat\Sigma$: covariance of the MLE), dispersed starting points.

```python
dim = len(names)
cov_prop = (2.38**2 / dim) * mle.cov_params()
rng = np.random.default_rng(633)
chains, rates = [], []
for c in range(4):
    start = mle.params + rng.normal(0, 1.0, dim)
    ch, rate = metropolis_multi(log_post, start, n=6000, cov_prop=cov_prop, rng=rng)
    chains.append(ch); rates.append(rate)
chains = np.array(chains)                                  # shape (4 chains, 6000 iterations, 5 parameters)
print("acceptance rates:", np.round(rates, 3), "| shape:", chains.shape)
```
<!--output-->
```text
acceptance rates: [0.284 0.297 0.293 0.274] | shape: (4, 6000, 5)
```

**Step 4: posterior summary** (a warm-up of 1,000 iterations is discarded), next to maximum likelihood.

```python
kept = chains[:, 1000:, :]
draws = kept.reshape(-1, dim)
summary = pd.DataFrame({
    "MLE": mle.params, "post. mean": draws.mean(axis=0), "post. std dev": draws.std(axis=0),
    "2.5%": np.percentile(draws, 2.5, axis=0), "97.5%": np.percentile(draws, 97.5, axis=0),
    "ESS": [sum(ess(kept[c, :, j]) for c in range(4)) for j in range(dim)]}, index=names)
print(summary.round(3).to_string())
```
<!--output-->
```text
           MLE  post. mean  post. std dev   2.5%  97.5%       ESS
const    0.034       0.033          0.098 -0.162  0.227  1280.705
offer    0.493       0.493          0.089  0.316  0.663  1276.029
age_c   -0.163      -0.163          0.045 -0.256 -0.076  1114.281
Social  -0.463      -0.459          0.113 -0.681 -0.232  1158.399
Website -0.168      -0.163          0.118 -0.393  0.073  1205.256
```

**Step 5: everything becomes an average.** Odds ratio of the offer, and effect on the repurchase probability of a reference customer (Shop, average age).

```python
b0, b1 = draws[:, 0], draws[:, 1]
odds_ratio = np.exp(b1)
print(f"odds ratio of the offer: median {np.median(odds_ratio):.3f}, 95% CI [{np.percentile(odds_ratio, 2.5):.3f}, {np.percentile(odds_ratio, 97.5):.3f}]")
print(f"P(odds ratio > 1) = {(odds_ratio > 1).mean():.4f} | P(odds ratio > 1.5) = {(odds_ratio > 1.5).mean():.4f}")
sigmoid = lambda u: 1 / (1 + np.exp(-u))
effect = sigmoid(b0 + b1) - sigmoid(b0)
print(f"effect of the offer on the repurchase probability: {effect.mean():+.3f}  95% CI [{np.percentile(effect, 2.5):+.3f}, {np.percentile(effect, 97.5):+.3f}]")
raw = customers.groupby("welcome_offer")["repurchase_12m"].mean()
print(f"reminder: raw difference of frequencies = {raw[1] - raw[0]:+.3f}")
```
<!--output-->
```text
odds ratio of the offer: median 1.639, 95% CI [1.372, 1.940]
P(odds ratio > 1) = 1.0000 | P(odds ratio > 1.5) = 0.8357
effect of the offer on the repurchase probability: +0.120  95% CI [+0.078, +0.161]
reminder: raw difference of frequencies = +0.122
```

**Step 6: why 0.49 and not 0.55?** The data generator uses an offer effect of 0.55 on the logit, but also two latent factors that our model does not see. Check on a very large sample that omitting variables *attenuates* the coefficient.

```python
rng = np.random.default_rng(636)
N = 400_000
F1 = rng.normal(size=N)
F2 = 0.3 * F1 + np.sqrt(1 - 0.3**2) * rng.normal(size=N)         # two correlated latent factors
offer = rng.integers(0, 2, N).astype(float)
eta = -0.35 + 0.45 * F1 + 0.35 * F2 + 0.55 * offer              # true model: the offer is worth 0.55
yy = rng.binomial(1, 1 / (1 + np.exp(-eta)))
marginal = sm.Logit(yy, sm.add_constant(offer)).fit(disp=0).params[1]
conditional = sm.Logit(yy, sm.add_constant(np.c_[offer, F1, F2])).fit(disp=0).params[1]
print(f"offer coefficient without the latent factors: {marginal:.3f}")
print(f"offer coefficient with the latent factors   : {conditional:.3f}   (true: 0.55)")
```
<!--output-->
```text
offer coefficient without the latent factors: 0.499
offer coefficient with the latent factors   : 0.548   (true: 0.55)
```

### Application 6.4 — Checking a model: Poisson versus negative binomial (section 6.4)

**Goal.** Show with a posterior predictive check that the Poisson model is wrong for the yearly number of orders of the Shop channel customers, replace it with a negative binomial estimated by MCMC, and check again. (We reuse `metropolis_multi`, `ess` and `split_rhat` from the setup.)

**Step 1: the Poisson model and its replicates.** Posterior $\mathrm{Gamma}(2+\sum y,\ 0.5+n)$; three test statistics: variance/mean, share of zeros, maximum.

```python
b = customers.loc[customers["acquisition_channel"] == "Shop", "orders_per_year"].to_numpy()
n_s = len(b)

def test_stats(yrep):
    """Three statistics on each dataset (rows): variance/mean, share of zeros, maximum."""
    return np.c_[yrep.var(axis=1, ddof=1) / yrep.mean(axis=1), (yrep == 0).mean(axis=1), yrep.max(axis=1)]

T_obs = test_stats(b[None, :])[0]
T_names = ["variance / mean", "share of zeros", "maximum"]
rng = np.random.default_rng(642)
lam = stats.gamma(a=2 + b.sum(), scale=1 / (0.5 + n_s)).rvs(2000, random_state=rng)
yrep_pois = rng.poisson(lam[:, None], size=(2000, n_s))
T_pois = test_stats(yrep_pois)

def ppc_table(T_rep):
    return pd.DataFrame({"statistic": T_names, "observed": T_obs.round(3), "replicates: mean": T_rep.mean(axis=0).round(3),
                         "2.5%": np.percentile(T_rep, 2.5, axis=0).round(3), "97.5%": np.percentile(T_rep, 97.5, axis=0).round(3),
                         "Bayesian p": (T_rep >= T_obs).mean(axis=0).round(3)})
print(ppc_table(T_pois).to_string(index=False))
```
<!--output-->
```text
      statistic  observed  replicates: mean   2.5%  97.5%  Bayesian p
variance / mean     3.324             1.000  0.879  1.127         0.0
 share of zeros     0.109             0.016  0.006  0.030         0.0
        maximum    21.000            11.541 10.000 14.000         0.0
```

*Reading.* The Poisson model is rejected on all three statistics ($p_B=0$): the customers are heterogeneous.

**Step 2: the negative binomial by MCMC.** The parameterization is $\theta=(\log\mu,\log k)$, with priors $\mathcal N(1,2^2)$ and $\mathcal N(0,2^2)$.

```python
def log_post_nb(theta):
    mu, k = np.exp(theta[0]), np.exp(theta[1])
    log_lik = stats.nbinom.logpmf(b, k, k / (k + mu)).sum()
    log_prior = -0.5 * ((theta[0] - 1) / 2) ** 2 - 0.5 * ((theta[1] - 0) / 2) ** 2
    return log_lik + log_prior

rng = np.random.default_rng(643)
pilot, _ = metropolis_multi(log_post_nb, np.array([np.log(b.mean()), 0.0]), 3000, np.diag([0.003, 0.02]), rng)
cov_nb = np.cov(pilot[500:].T) * (2.38**2 / 2)              # covariance estimated on a pilot run
```

**Step 3: four chains and diagnostics.**

```python
chains_nb, rates_nb = [], []
for c in range(4):
    start = np.array([np.log(b.mean()) + rng.normal(0, 0.3), rng.normal(0, 1.0)])
    ch, rate = metropolis_multi(log_post_nb, start, 5000, cov_nb, rng)
    chains_nb.append(ch[1000:]); rates_nb.append(rate)
chains_nb = np.array(chains_nb)
print("acceptance rates:", np.round(rates_nb, 3))
print("R-hat (log mu, log k):", [round(float(split_rhat(chains_nb[:, :, i])), 4) for i in range(2)])
mu_s, k_s = np.exp(chains_nb[:, :, 0].ravel()), np.exp(chains_nb[:, :, 1].ravel())
print(f"mu: mean {mu_s.mean():.3f}    95% CI [{np.percentile(mu_s, 2.5):.3f}, {np.percentile(mu_s, 97.5):.3f}]")
print(f"k : median {np.median(k_s):.3f}  95% CI [{np.percentile(k_s, 2.5):.3f}, {np.percentile(k_s, 97.5):.3f}]")
```
<!--output-->
```text
acceptance rates: [0.365 0.352 0.357 0.354]
R-hat (log mu, log k): [1.0029, 1.0019]
mu: mean 4.134    95% CI [3.817, 4.457]
k : median 1.817  95% CI [1.513, 2.199]
```

**Step 4: check again.** Does the repaired model reproduce the three statistics?

```python
idx = rng.choice(len(mu_s), 2000, replace=False)
p_nb = k_s[idx] / (k_s[idx] + mu_s[idx])
yrep_nb = rng.negative_binomial(k_s[idx][:, None], p_nb[:, None], size=(2000, n_s))
print(ppc_table(test_stats(yrep_nb)).to_string(index=False))
```
<!--output-->
```text
      statistic  observed  replicates: mean   2.5%  97.5%  Bayesian p
variance / mean     3.324             3.287  2.653  4.049       0.434
 share of zeros     0.109             0.117  0.083  0.155       0.667
        maximum    21.000            22.964 17.000 32.000       0.714
```

**Going further: a case where convergence fails.** Take the two-hump distribution (a mixture of $\mathcal N(-4,1)$ and $\mathcal N(4,1)$) and four chains with step 0.5, then 6; compare the means of the chains and the $\widehat R$.

```python
def log_bimodal(x):
    return np.logaddexp(stats.norm.logpdf(x, -4, 1), stats.norm.logpdf(x, 4, 1))

for step in (0.5, 6.0):
    rng = np.random.default_rng(641)
    ch = np.array([metropolis_1d(log_bimodal, x0, n=5000, step=step, rng=rng)[0] for x0 in (-6, -2, 2, 6)])
    print(f"step {step}: means {np.round(ch[:, 1000:].mean(axis=1), 2)} | R-hat {split_rhat(ch[:, 1000:]):.3f}")
```
<!--output-->
```text
step 0.5: means [-4.08  3.71  4.06  3.92] | R-hat 3.072
step 6.0: means [-0.16  0.16 -0.28  0.17] | R-hat 1.002
```

### Application 6.5 — Return levels of delivery delays (section 6.5)

**Goal.** Estimate return levels with monthly maxima (GEV) and with excesses over a threshold (GPD), and compare them with the truth, which we know because the data are simulated (seed 671; a Poisson number of parcels with mean 3 per day over 3,652 days; delivery time = generalized Pareto shifted by 1 day, $\xi=0.25$, $\sigma=1.5$).

**Step 1: generate the parcels.**

```python
rng = np.random.default_rng(671)
XI0, SIGMA0, PARCELS_PER_DAY, DAYS = 0.25, 1.5, 3.0, 3652
n_d = rng.poisson(PARCELS_PER_DAY, DAYS)
n_tot = n_d.sum()
u = rng.random(n_tot)
duration = 1 + SIGMA0 / XI0 * (u ** (-XI0) - 1)                   # inversion of the survival function
date = pd.Timestamp("2016-01-01") + pd.to_timedelta(np.repeat(np.arange(DAYS), n_d), unit="D")
parcels = pd.DataFrame({"date": date, "duration": duration})
print(f"{n_tot} parcels; median delivery time {parcels['duration'].median():.2f} d; maximum {duration.max():.2f} d")
print(f"> 5 days: {(duration > 5).mean():.3%} | > 10 days: {(duration > 10).mean():.3%} | > 20 days: {(duration > 20).mean():.3%}")
```
<!--output-->
```text
10981 parcels; median delivery time 2.14 d; maximum 56.32 d
> 5 days: 13.114% | > 10 days: 2.723% | > 20 days: 0.373%
```

**Step 2: block maxima, GEV.** (`scipy` parameterizes the GEV with $c=-\xi$.)

```python
maxima_m = parcels.groupby(parcels["date"].dt.to_period("M"))["duration"].max().to_numpy()
c_hat, mu_hat, sig_hat = stats.genextreme.fit(maxima_m)
xi_hat = -c_hat
print(f"{len(maxima_m)} monthly maxima; GEV: mu = {mu_hat:.3f}, sigma = {sig_hat:.3f}, xi = {xi_hat:.3f}")
rng = np.random.default_rng(672)
boot = np.array([stats.genextreme.fit(rng.choice(maxima_m, len(maxima_m))) for _ in range(300)])
xi_boot = -boot[:, 0]
print(f"xi: 95% bootstrap CI [{np.percentile(xi_boot, 2.5):.3f}, {np.percentile(xi_boot, 97.5):.3f}]")
```
<!--output-->
```text
120 monthly maxima; GEV: mu = 13.741, sigma = 4.772, xi = 0.324
xi: 95% bootstrap CI [0.213, 0.459]
```

**Step 3: return levels**, compared with the normal distribution and with the truth.

```python
def gev_level(T, mu, sigma, xi):
    return mu - sigma / xi * (1 - (-np.log(1 - 1 / T)) ** (-xi))

lam_m = PARCELS_PER_DAY * 30.4375
sig_true = SIGMA0 * lam_m ** XI0
mu_true = 1 + SIGMA0 * (lam_m ** XI0 - 1) / XI0
m_norm, s_norm = maxima_m.mean(), maxima_m.std(ddof=1)
rows = []
for T, name in ((12, "1 year"), (120, "10 years"), (1200, "100 years")):
    level_boot = np.array([gev_level(T, bb[1], bb[2], -bb[0]) for bb in boot])
    rows.append({"return": name, "truth": round(gev_level(T, mu_true, sig_true, XI0), 1),
                 "GEV": round(gev_level(T, mu_hat, sig_hat, xi_hat), 1),
                 "95% CI GEV": f"[{np.percentile(level_boot, 2.5):.0f}, {np.percentile(level_boot, 97.5):.0f}]",
                 "normal": round(stats.norm.ppf(1 - 1 / T, m_norm, s_norm), 1)})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
   return  truth   GEV 95% CI GEV  normal
   1 year   29.1  31.5   [27, 37]    31.5
 10 years   56.3  68.5  [51, 101]    41.1
100 years  104.2 145.8  [89, 289]    48.2
```

**Step 4: excesses over a threshold, GPD.** Vary the threshold, then compute the return levels.

```python
x_all = parcels["duration"].to_numpy()

def fit_gpd(x, threshold):
    excess = x[x > threshold] - threshold
    xi_, loc_, sc_ = stats.genpareto.fit(excess, floc=0)            # loc = 0: excesses counted from the threshold
    return xi_, sc_, len(excess)

for q in (0.80, 0.90, 0.95, 0.98):
    u_ = np.quantile(x_all, q)
    xi_, sc_, k_ = fit_gpd(x_all, u_)
    print(f"threshold at the {q:.0%} quantile: u = {u_:5.2f} d, {k_:4d} excesses, xi = {xi_:.3f}, sigma_u = {sc_:.3f}")
```
<!--output-->
```text
threshold at the 80% quantile: u =  4.02 d, 2196 excesses, xi = 0.273, sigma_u = 2.237
threshold at the 90% quantile: u =  5.69 d, 1098 excesses, xi = 0.252, sigma_u = 2.795
threshold at the 95% quantile: u =  7.73 d,  549 excesses, xi = 0.239, sigma_u = 3.440
threshold at the 98% quantile: u = 11.16 d,  220 excesses, xi = 0.289, sigma_u = 4.073
```

```python
u_ = np.quantile(x_all, 0.95)
xi_p, sc_p, k_p = fit_gpd(x_all, u_)
zeta = (x_all > u_).mean()
pot_level = lambda m, xi_, sc_, u_, zeta_: u_ + sc_ / xi_ * ((m * zeta_) ** xi_ - 1)
true_level = lambda m: 1 + SIGMA0 / XI0 * (m ** XI0 - 1)
for years, name in ((1, "1 year"), (10, "10 years"), (100, "100 years")):
    m = n_tot * years / 10.0                                       # number of parcels in the return period
    print(f"{name:9s} truth {true_level(m):6.1f} d | POT {pot_level(m, xi_p, sc_p, u_, zeta):6.1f} d")
```
<!--output-->
```text
1 year    truth   29.5 d | POT   30.8 d
10 years  truth   56.4 d | POT   58.3 d
100 years truth  104.2 d | POT  105.9 d
```

*Reading.* At 100 years, the normal distribution announces less than 50 days when the truth is 104; the GEV and above all the POT come closer, with wide intervals. **Your turn:** add a bootstrap to the POT to get its intervals (300 resamples of the parcels) and compare them with those of the GEV.

### Application 6.6 — Two carriers at the same time (section 6.6)

**Goal.** Show that with the same Kendall's tau, the choice of the copula changes the probability of two extreme delays on the same day by a factor of 3. The delays of two carriers are simulated (seed 683) with generalized Pareto marginals and a true *flipped* Clayton dependence ($\theta=1.5$).

**Step 1: the copula simulators.**

```python
from scipy.stats import norm, kendalltau, multivariate_normal

def sim_gauss(rho, n, rng):
    z = rng.multivariate_normal([0, 0], [[1, rho], [rho, 1]], n)
    return norm.cdf(z)

def sim_clayton(theta, n, rng):
    v = rng.gamma(1 / theta, 1.0, n)                      # common factor
    e = rng.exponential(size=(n, 2))
    return (1 + e / v[:, None]) ** (-1 / theta)

tau = 0.5
rho, theta = np.sin(np.pi * tau / 2), 2 * tau / (1 - tau)
rng = np.random.default_rng(680)
ug, uc = sim_gauss(rho, 200_000, rng), sim_clayton(theta, 200_000, rng)
for q in (0.10, 0.05, 0.01):
    print(f"q = {q:.2f}: P(both below q) Gaussian {np.mean((ug < q).all(axis=1)):.5f} | Clayton {np.mean((uc < q).all(axis=1)):.5f}")
```
<!--output-->
```text
q = 0.10: P(both below q) Gaussian 0.04682 | Clayton 0.07184
q = 0.05: P(both below q) Gaussian 0.01959 | Clayton 0.03565
q = 0.01: P(both below q) Gaussian 0.00281 | Clayton 0.00681
```

**Step 2: the carriers' data.**

```python
def gpd_inv(u_, xi_, sg):                                  # inverse distribution function of the GPD shifted by 1
    return 1 + sg / xi_ * ((1 - u_) ** (-xi_) - 1)

theta_v = 1.5
rng = np.random.default_rng(683)
n_days = 1500
u_true = 1 - sim_clayton(theta_v, n_days, rng)              # flipped Clayton: dependence in the upper tail
A = gpd_inv(u_true[:, 0], 0.25, 1.5)
B = gpd_inv(u_true[:, 1], 0.20, 2.0)
print(f"mean delay A: {A.mean():.2f} d, B: {B.mean():.2f} d; maximum delay A: {A.max():.1f} d, B: {B.max():.1f} d")
```
<!--output-->
```text
mean delay A: 2.94 d, B: 3.39 d; maximum delay A: 23.1 d, B: 31.4 d
```

**Step 3: fit the copulas** on the pseudo-observations (ranks divided by $n+1$).

```python
def pseudo_obs(x, y):
    n_ = len(x)
    return stats.rankdata(x) / (n_ + 1), stats.rankdata(y) / (n_ + 1)

def ll_gauss(u, v, rho_):
    x, y = norm.ppf(u), norm.ppf(v)
    return np.sum(-0.5 * np.log(1 - rho_**2) - (rho_**2 * (x**2 + y**2) - 2 * rho_ * x * y) / (2 * (1 - rho_**2)))

def ll_clayton(u, v, th):
    return np.sum(np.log1p(th) - (th + 1) * (np.log(u) + np.log(v)) - (2 + 1 / th) * np.log(u**-th + v**-th - 1))

u, v = pseudo_obs(A, B)
tau_h = kendalltau(A, B).statistic
rho_h, th_h = np.sin(np.pi * tau_h / 2), 2 * tau_h / (1 - tau_h)
print(f"estimated tau: {tau_h:.3f} -> rho = {rho_h:.3f} (Gaussian); theta = {th_h:.2f} (Clayton)")
print(f"log-likelihood: Gaussian {ll_gauss(u, v, rho_h):.1f} | Clayton {ll_clayton(u, v, th_h):.1f} | "
      f"flipped Clayton {ll_clayton(1 - u, 1 - v, th_h):.1f}")
```
<!--output-->
```text
estimated tau: 0.416 -> rho = 0.608 (Gaussian); theta = 1.42 (Clayton)
log-likelihood: Gaussian 332.6 | Clayton 11.0 | flipped Clayton 431.7
```

**Step 4: the probability that matters.** The probability that both delays exceed their 99th percentile on the same day.

```python
qq = 0.99
p_indep = (1 - qq) ** 2
p_gauss = multivariate_normal([0, 0], [[1, rho_h], [rho_h, 1]]).cdf([-norm.ppf(qq), -norm.ppf(qq)])
p_clay_flip = (2 * (1 - qq) ** (-th_h) - 1) ** (-1 / th_h)
p_true = (2 * (1 - qq) ** (-theta_v) - 1) ** (-1 / theta_v)
p_emp = np.mean((u > qq) & (v > qq))
for name, p in (("independence", p_indep), ("Gaussian copula", p_gauss), ("flipped Clayton", p_clay_flip), ("truth", p_true), ("observed", p_emp)):
    print(f"{name:16s} {p:.5f}  ({p / p_indep:5.1f} times independence; once every {round(1 / p):6d} days)")
```
<!--output-->
```text
independence     0.00010  (  1.0 times independence; once every  10000 days)
Gaussian copula  0.00193  ( 19.3 times independence; once every    518 days)
flipped Clayton  0.00615  ( 61.5 times independence; once every    163 days)
truth            0.00630  ( 63.0 times independence; once every    159 days)
observed         0.00533  ( 53.3 times independence; once every    188 days)
```

*Reading.* The Gaussian copula predicts double extreme delays 3.3 times less often than the truth. **Your turn:** redo step 3 with the weak dependence of `customers.csv` (average order value and number of orders of the buyers, breaking ties with uniform noise on $[-0.5,\,0.5]$): is tail dependence an issue here?

## Exercises

> 🧭 Try by hand first (or on paper), then check with code, and only then read the solution. ⭐ = direct application, ⭐⭐ = requires some reasoning, ⭐⭐⭐ = synthesis. Exercises 6.9 and 6.10 reuse the functions of the setup (`metropolis_1d`, `ess`, `split_rhat`).

### Exercise 6.1 ⭐ — Beta-binomial (section 6.1)

The owner tests a new packaging: 3 customers out of 8 rate it "excellent". With the prior $\mathrm{Beta}(2,2)$ ("I expect something around 50%"), give (a) the posterior, (b) its mean, (c) the weight of the prior in this mean, (d) the comparison with the maximum likelihood estimate.

### Exercise 6.2 ⭐ — Gamma-Poisson (section 6.1)

The website receives 2, 4 and 1 orders on three evenings. Prior: $\lambda\sim\mathrm{Gamma}(3,\ \text{rate }1)$ (mean of 3 orders per evening). Give the posterior of $\lambda$, its mean, and a 95% credible interval.

### Exercise 6.3 ⭐⭐ — Normal-normal (section 6.1)

We model the log of the order value with known $\sigma=0.35$ and the prior $\mathcal N(4.0,\ 0.5^2)$. From how many observations does the weight of the data in the posterior mean exceed 90%? Compute it by hand, then check with code.

### Exercise 6.4 ⭐⭐ — Bayesian A/B test (section 6.1)

Version A of a page converts 30 visitors out of 100, version B 42 out of 110. With $\mathrm{Beta}(1,1)$ priors, compute by simulation the probability that B is better than A, the expected gain in percentage points, and the probability that the gain exceeds 5 points. Compare with the frequentist test of proportions.

### Exercise 6.5 ⭐ — Monte Carlo (section 6.2)

Let $U_1,U_2$ be independent and uniform on $[0,1]$. (a) Compute $\mathbb E[\max(U_1,U_2)]$ by hand. (b) Estimate it by Monte Carlo with 100,000 draws, with its standard error and its confidence interval. (c) Estimate $P(U_1+U_2>1.5)$ and compare with the exact value $1/8$.

### Exercise 6.6 ⭐⭐ — Importance sampling (section 6.2)

Let $X\sim\mathrm{Exp}(1)$. We want $P(X>5)=e^{-5}$. (a) Estimate it naively with $n=10{,}000$ draws. (b) Use the proposal "$5+\mathrm{Exp}(1)$". What are the weights? What do you notice about the variance of the estimator?

### Exercise 6.7 ⭐⭐ — Inversion (section 6.2)

The lifetime $T$ (in months) of a subscription follows a Weibull distribution with distribution function $F(t)=1-\exp\bigl(-(t/\lambda)^k\bigr)$, with $\lambda=24$ and $k=1.5$. (a) Find $F^{-1}$. (b) Simulate 100,000 lifetimes. (c) Check the theoretical median and the theoretical mean $\lambda\,\Gamma(1+1/k)$.

### Exercise 6.8 ⭐⭐ — Metropolis by hand (section 6.3)

We want a chain on three states $\{1,2,3\}$ whose stationary distribution is proportional to $(1,2,1)$. The proposal picks one of the two other states with probability $\tfrac12$ each. (a) Write the Metropolis transition matrix. (b) Check detailed balance. (c) Check with code, and by simulation.

### Exercise 6.9 ⭐⭐ — Metropolis on a logarithmic scale (section 6.3)

Six weeks of orders: 3, 5, 4, 6, 2, 5. Model: Poisson$(\lambda)$, prior $\mathrm{Gamma}(2,\ \text{rate }0.5)$. (a) Give the exact posterior. (b) Write a Metropolis sampler on $\theta=\log\lambda$ (watch out for the transformation of the density) and compare it with the exact distribution.

### Exercise 6.10 ⭐⭐ — Diagnostics (section 6.4)

An autoregressive chain $x_t=\varphi\,x_{t-1}+\sqrt{1-\varphi^2}\,\varepsilon_t$ ($\varepsilon_t\sim\mathcal N(0,1)$) has stationary distribution $\mathcal N(0,1)$ and autocorrelation $\rho_k=\varphi^k$. (a) Show that its theoretical ESS is about $n\,\dfrac{1-\varphi}{1+\varphi}$. (b) For $\varphi=0.9$ and $n=20{,}000$, compare with the computed ESS. (c) Four chains with $\varphi=0.99$ start from $-10,-3,3,10$: compute the $\widehat R$ with and without discarding the first 300 points.

### Exercise 6.11 ⭐⭐ — Predictive check (section 6.4)

Model the order values of the Shop channel buyers (a) with a normal distribution on the order value in \$, (b) with a normal distribution on the **logarithm** of the order value. With skewness and the smallest order value as test statistics, which model passes the posterior predictive check?

### Exercise 6.12 ⭐⭐ — Bayes factor (section 6.4)

Nine customers out of ten prefer the new packaging. $H_0$: $\theta=0.5$; $H_1$: $\theta\sim\mathcal U(0,1)$. Compute $\mathrm{BF}_{10}$ by hand, compare it with the exact two-sided p-value, then compute the posterior probability of $H_1$ if you believe at the start that there is 1 chance in 4 that the packaging has an effect.

### Exercise 6.13 ⭐⭐ — Extreme values (section 6.5)

For parcel delays, the chosen threshold is $u=5$ days; 5% of the parcels exceed it ($\zeta_u=0.05$) and the excesses follow a GPD with $\xi=0.2$ and $\sigma_u=2$ days. (a) Compute by hand the delay exceeded on average once every 1,000 parcels. (b) And once every 10,000 parcels? (c) What happens to (b) if $\xi=0.4$ instead of 0.2? What do you conclude?

### Exercise 6.14 ⭐⭐⭐ — Clayton tail dependence (section 6.6)

(a) Prove that, for the Clayton copula, $P(V\le q\mid U\le q)=(2-q^{\theta})^{-1/\theta}$, then that this quantity tends to $2^{-1/\theta}$ as $q\to0$. (b) Check it numerically with $\theta=2$ for $q=0.1$, $0.01$ and $0.001$. (c) Using the flip, what is $P(U>1-q,\,V>1-q)$ for the *flipped* Clayton copula? Compare with a Gaussian copula with the same tau.

## Solutions

### Solution 6.1

(a) Successes $y=3$, failures $n-y=5$: $\mathrm{Beta}(2+3,\,2+5)=\mathrm{Beta}(5,7)$. (b) Mean $5/12=0.4167$. (c) The weight of the prior is $\dfrac{a+b}{a+b+n}=\dfrac4{4+8}=\dfrac13$: one third from the prior (mean 0.5), two thirds from the data (frequency 0.375): $\tfrac13\times0.5+\tfrac23\times0.375=0.4167$ ✓. (d) The maximum likelihood estimate is $3/8=0.375$; the posterior is **pulled toward 0.5**. With only 8 observations, the prior counts a lot (see 6.1.6).

```python
post = stats.beta(2 + 3, 2 + 5)
print(f"posterior Beta(5, 7): mean {post.mean():.4f} | 95% CI [{post.ppf(0.025):.3f}, {post.ppf(0.975):.3f}]")
print(f"weight of the prior: {4 / 12:.3f} | MLE: {3 / 8:.3f} | weighted mean: {4 / 12 * 0.5 + 8 / 12 * 3 / 8:.4f}")
```
<!--output-->
```text
posterior Beta(5, 7): mean 0.4167 | 95% CI [0.167, 0.692]
weight of the prior: 0.333 | MLE: 0.375 | weighted mean: 0.4167
```

### Solution 6.2

$\sum y_i=7$, $n=3$: $\lambda\mid y\sim\mathrm{Gamma}(3+7,\ 1+3)=\mathrm{Gamma}(10,\ \text{rate }4)$, with mean $10/4=2.5$ orders per evening. It lies **between the prior mean (3) and the data mean ($7/3=2.33$)**, as a compromise should; it is closer to the data because they weigh $3/4$ (3 observations against a prior worth "1 observation": the rate of the prior is 1).

```python
post = stats.gamma(a=10, scale=1 / 4)
print(f"Gamma(10, rate 4): mean {post.mean():.3f} | 95% CI [{post.ppf(0.025):.3f}, {post.ppf(0.975):.3f}]")
```
<!--output-->
```text
Gamma(10, rate 4): mean 2.500 | 95% CI [1.199, 4.271]
```

### Solution 6.3

The weight of the data is $w=\dfrac{n/\sigma^2}{1/\tau_0^2+n/\sigma^2}$. We want $w>0.9\iff n/\sigma^2>9/\tau_0^2\iff n>9\sigma^2/\tau_0^2=9\times0.1225/0.25=4.41$. So you need **$n\ge5$** observations (with $n=5$, $w=0.911$). The prior is thus already 90% "forgotten" with only five customers: it is fairly wide compared with $\sigma$.

```python
sigma, tau0 = 0.35, 0.5
for n in range(1, 8):
    w = (n / sigma**2) / (1 / tau0**2 + n / sigma**2)
    print(f"n = {n}: weight of the data = {w:.3f}" + ("   <- first n above 90%" if w > 0.9 and (n == 1 or (((n - 1) / sigma**2) / (1 / tau0**2 + (n - 1) / sigma**2)) <= 0.9) else ""))
```
<!--output-->
```text
n = 1: weight of the data = 0.671
n = 2: weight of the data = 0.803
n = 3: weight of the data = 0.860
n = 4: weight of the data = 0.891
n = 5: weight of the data = 0.911   <- first n above 90%
n = 6: weight of the data = 0.924
n = 7: weight of the data = 0.935
```

### Solution 6.4

A: $\mathrm{Beta}(31,71)$, B: $\mathrm{Beta}(43,69)$. Draw from each distribution and compare.

```python
rng = np.random.default_rng(690)
S = 400_000
pA = stats.beta(1 + 30, 1 + 70).rvs(S, random_state=rng)
pB = stats.beta(1 + 42, 1 + 68).rvs(S, random_state=rng)
gain = pB - pA
print(f"P(B > A) = {(gain > 0).mean():.4f} | mean gain = {100 * gain.mean():.1f} points | P(gain > 5 points) = {(gain > 0.05).mean():.4f}")
print(f"95% credible interval of the gain: [{100 * np.percentile(gain, 2.5):.1f}, {100 * np.percentile(gain, 97.5):.1f}] points")

from statsmodels.stats.proportion import proportions_ztest
z, p = proportions_ztest([42, 30], [110, 100])
print(f"frequentist test: z = {z:.3f}, two-sided p-value = {p:.4f} (one-sided: {p / 2:.4f})")
```
<!--output-->
```text
P(B > A) = 0.8925 | mean gain = 8.0 points | P(gain > 5 points) = 0.6800
95% credible interval of the gain: [-4.7, 20.6] points
frequentist test: z = 1.248, two-sided p-value = 0.2122 (one-sided: 0.1061)
```

The Bayesian probability that B is better is 89%; the frequentist test gives a two-sided p-value of 0.21 (one-sided 0.106), **not significant** at 5%. Notice that $1-0.106=0.894$ is almost equal to the Bayesian probability of 0.8925: with a flat prior and enough data, the one-sided p-value and the posterior probability of the "opposite" hypothesis **almost coincide** (this is a classic result for proportions). But **the p-value does not say "the probability that B is better"** (volume I, section 3.5.2), while the Bayesian probability does: "an 89% chance that B is better, a likely gain of 8 points, with a 68% probability that the gain exceeds 5 points". The 95% credible interval of the gain, [−4.7, +20.6] points, is very wide: with about a hundred visitors per version, we do not know much, and this is exactly what the non-significant test says.

### Solution 6.5

(a) $P(\max\le x)=x^2$, with density $2x$: $\mathbb E[\max]=\int_0^1x\cdot2x\,dx=2/3$. (b), (c):

```python
rng = np.random.default_rng(691)
n = 100_000
u = rng.random((n, 2))
g = u.max(axis=1)
est, se = g.mean(), g.std(ddof=1) / np.sqrt(n)
print(f"E[max] estimated: {est:.4f}  ± {1.96 * se:.4f} (95% CI) | exact: {2 / 3:.4f}")
h = (u.sum(axis=1) > 1.5)
est, se = h.mean(), h.std(ddof=1) / np.sqrt(n)
print(f"P(U1 + U2 > 1.5) estimated: {est:.4f} ± {1.96 * se:.4f} | exact: {1 / 8:.4f}")
```
<!--output-->
```text
E[max] estimated: 0.6682  ± 0.0015 (95% CI) | exact: 0.6667
P(U1 + U2 > 1.5) estimated: 0.1265 ± 0.0021 | exact: 0.1250
```

For (c), the Monte Carlo confidence interval contains the exact value. For (b), it misses it by a hair: its lower bound is 0.66670, the exact value 0.66667. Nothing abnormal here: a 95% interval misses the truth in about 5% of the repetitions of the experiment.

### Solution 6.6

(a) The naive estimator has variance $p(1-p)/n\approx6.7\times10^{-7}$, that is, a standard deviation of $8.2\times10^{-4}$ for a value of $6.7\times10^{-3}$: a relative error of about 12%. (b) Draw $Y=5+E$, $E\sim\mathrm{Exp}(1)$ (density $h(y)=e^{-(y-5)}$ for $y>5$). Then $f(y)/h(y)=e^{-y}/e^{-(y-5)}=e^{-5}$ **for every $y>5$**: all the draws land in the region of interest (the indicator equals 1) and **all the weights equal $e^{-5}$**. The estimator therefore equals $e^{-5}$ **exactly**, with **zero variance**: this is the ideal proposal, the one *proportional to $g\times f$*. In practice you do not know it (otherwise you would not simulate), but you try to get close to it.

```python
rng = np.random.default_rng(692)
n = 10_000
naive = (rng.exponential(1, n) > 5).mean()
y = 5 + rng.exponential(1, n)
weights = np.exp(-y) / np.exp(-(y - 5))                    # f / h
imp = np.mean((y > 5) * weights)
print(f"exact: {np.exp(-5):.6f} | naive: {naive:.6f} | importance: {imp:.6f} | weights min / max: {weights.min():.6f} / {weights.max():.6f}")
```
<!--output-->
```text
exact: 0.006738 | naive: 0.006700 | importance: 0.006738 | weights min / max: 0.006738 / 0.006738
```

### Solution 6.7

(a) Solve $u=1-\exp(-(t/\lambda)^k)$: $t=\lambda\bigl[-\ln(1-u)\bigr]^{1/k}$. (b) and (c): the theoretical median is $\lambda(\ln2)^{1/k}$.

```python
from math import gamma, log
lam, k = 24, 1.5
rng = np.random.default_rng(693)
u = rng.random(100_000)
t = lam * (-np.log(1 - u)) ** (1 / k)
print(f"simulated median {np.median(t):.3f} | theoretical {lam * log(2) ** (1 / k):.3f}")
print(f"simulated mean {t.mean():.3f} | theoretical {lam * gamma(1 + 1 / k):.3f}")
print(f"simulated P(T > 36) {np.mean(t > 36):.4f} | theoretical {np.exp(-(36 / lam) ** k):.4f}")
```
<!--output-->
```text
simulated median 18.892 | theoretical 18.797
simulated mean 21.713 | theoretical 21.666
simulated P(T > 36) 0.1587 | theoretical 0.1593
```

### Solution 6.8

Target $\pi=(0.25,\,0.5,\,0.25)$. (a) $P_{12}=\tfrac12\min(1,2)=\tfrac12$; $P_{13}=\tfrac12\min(1,1)=\tfrac12$; $P_{11}=0$. From 2: $P_{21}=\tfrac12\cdot\tfrac12=\tfrac14$, $P_{23}=\tfrac14$, $P_{22}=\tfrac12$. From 3: $P_{31}=\tfrac12$, $P_{32}=\tfrac12\min(1,2)=\tfrac12$, $P_{33}=0$. (b) $\pi_1P_{12}=0.25\times\tfrac12=0.125=\pi_2P_{21}=0.5\times\tfrac14$ ✓; $\pi_1P_{13}=0.125=\pi_3P_{31}$ ✓; $\pi_2P_{23}=0.5\times\tfrac14=0.125=\pi_3P_{32}=0.25\times\tfrac12$ ✓.

```python
weights = np.array([1.0, 2.0, 1.0]); pi = weights / weights.sum(); k3 = 3
P = np.zeros((k3, k3))
for i in range(k3):
    for j in range(k3):
        if i != j:
            P[i, j] = 0.5 * min(1, weights[j] / weights[i])
    P[i, i] = 1 - P[i].sum()
print(P)
print("detailed balance (max gap):", np.abs(pi[:, None] * P - (pi[:, None] * P).T).max())
rng = np.random.default_rng(694)
state, visits = 0, np.zeros(3)
for _ in range(60_000):
    state = rng.choice(3, p=P[state]); visits[state] += 1
print("simulated frequencies:", (visits / 60_000).round(3), "| target:", pi)
```
<!--output-->
```text
[[0.   0.5  0.5 ]
 [0.25 0.5  0.25]
 [0.5  0.5  0.  ]]
detailed balance (max gap): 0.0
simulated frequencies: [0.251 0.5   0.249] | target: [0.25 0.5  0.25]
```

### Solution 6.9

(a) $\sum y=25$, $n=6$: $\lambda\mid y\sim\mathrm{Gamma}(2+25,\ 0.5+6)=\mathrm{Gamma}(27,\ \text{rate }6.5)$, with mean $27/6.5=4.154$. (b) If $\theta=\log\lambda$, the density of $\theta$ is that of $\lambda$ multiplied by the Jacobian $|d\lambda/d\theta|=\lambda=e^\theta$. The **unnormalized** posterior of $\theta$ is therefore $\propto e^{(27-1)\theta}e^{-6.5e^{\theta}}\cdot e^{\theta}=e^{27\theta-6.5e^\theta}$, so $\log\pi(\theta)=27\theta-6.5\,e^\theta$. **Forgetting the Jacobian is the classic mistake**: you would then be sampling another distribution.

```python
def log_target(theta):
    return 27 * theta - 6.5 * np.exp(theta)

rng = np.random.default_rng(695)
chain, rate = metropolis_1d(log_target, x0=np.log(4.0), n=30_000, step=0.5, rng=rng)
lam_s = np.exp(chain[2000:])
exact = stats.gamma(a=27, scale=1 / 6.5)
print(f"acceptance rate {rate:.3f}")
print(f"MH: mean {lam_s.mean():.4f}, std dev {lam_s.std():.4f}, quantiles 2.5 / 50 / 97.5% {np.percentile(lam_s, [2.5, 50, 97.5]).round(3)}")
print(f"exact: mean {exact.mean():.4f}, std dev {exact.std():.4f}, quantiles {exact.ppf([0.025, 0.5, 0.975]).round(3)}")
```
<!--output-->
```text
acceptance rate 0.420
MH: mean 4.1457, std dev 0.8114, quantiles 2.5 / 50 / 97.5% [2.712 4.076 5.874]
exact: mean 4.1538, std dev 0.7994, quantiles [2.737 4.103 5.861]
```

### Solution 6.10

(a) $\mathrm{ESS}=n/\bigl(1+2\sum_{k\ge1}\rho_k\bigr)$ and $\sum_{k\ge1}\varphi^k=\dfrac\varphi{1-\varphi}$, so $1+2\dfrac\varphi{1-\varphi}=\dfrac{1+\varphi}{1-\varphi}$ and $\mathrm{ESS}=n\dfrac{1-\varphi}{1+\varphi}$. For $\varphi=0.9$: $n/19$, or about 1,053 out of 20,000. (b), (c):

```python
def ar1(phi, n, x0, rng):
    x = np.empty(n); x[0] = x0
    for t in range(1, n):
        x[t] = phi * x[t - 1] + np.sqrt(1 - phi**2) * rng.standard_normal()
    return x

rng = np.random.default_rng(696)
x = ar1(0.9, 20_000, 0.0, rng)
print(f"theoretical ESS {20_000 * (1 - 0.9) / (1 + 0.9):.0f} | computed ESS {ess(x):.0f}")
chains4 = np.array([ar1(0.99, 1500, x0, rng) for x0 in (-10, -3, 3, 10)])
print(f"R-hat with all 1,500 points: {split_rhat(chains4):.3f} | without the first 300: {split_rhat(chains4[:, 300:]):.3f}")
print(f"theoretical ESS per chain (phi = 0.99): {1200 * (1 - 0.99) / (1 + 0.99):.0f} out of 1,200 points")
```
<!--output-->
```text
theoretical ESS 1053 | computed ESS 1111
R-hat with all 1,500 points: 1.142 | without the first 300: 1.063
theoretical ESS per chain (phi = 0.99): 6 out of 1,200 points
```

The computed ESS is close to the theory. For $\varphi=0.99$, the chain is so slow that the ESS of a chain of 1,200 points is only about 6: the $\widehat R$ **detects the problem** (a value clearly above 1.01, with or without the first points), because no chain has had time to explore the whole distribution. This is exactly the situation where you must **run longer** or **reparameterize**.

### Solution 6.11

Data: the order values of the 449 buyers of the Shop channel. Under the normal model with prior $p(\mu,\sigma^2)\propto1/\sigma^2$, the posterior is $\sigma^2\mid y\sim(n-1)s^2/\chi^2_{n-1}$, then $\mu\mid\sigma^2,y\sim\mathcal N(\bar y,\sigma^2/n)$, which gives draws directly (without MCMC).

```python
shop = customers[(customers["acquisition_channel"] == "Shop") & (customers["average_order"] > 0)]["average_order"].to_numpy()

def ppc_normal(y_, seed, S=2000):
    rng = np.random.default_rng(seed)
    n_, ybar, s2 = len(y_), y_.mean(), y_.var(ddof=1)
    sig2 = (n_ - 1) * s2 / rng.chisquare(n_ - 1, S)
    mu = rng.normal(ybar, np.sqrt(sig2 / n_))
    yrep = rng.normal(mu[:, None], np.sqrt(sig2)[:, None], size=(S, n_))
    T = lambda a: np.c_[stats.skew(a, axis=-1), a.min(axis=-1)]
    To, Tr = T(y_[None, :])[0], T(yrep)
    return To, Tr, (Tr >= To).mean(axis=0)

for name, data in (("normal on the order value ($)", shop), ("normal on the log order value", np.log(shop))):
    To, Tr, pb = ppc_normal(data, 697)
    print(f"{name:30s} skewness: obs. {To[0]:6.3f}, rep. {Tr[:, 0].mean():6.3f} (p {pb[0]:.3f}) | "
          f"minimum: obs. {To[1]:7.3f}, rep. {Tr[:, 1].mean():7.3f} (p {pb[1]:.3f})")
```
<!--output-->
```text
normal on the order value ($)  skewness: obs.  1.037, rep.  0.003 (p 0.000) | minimum: obs.  25.530, rep. -11.756 (p 0.000)
normal on the log order value  skewness: obs.  0.046, rep.  0.003 (p 0.360) | minimum: obs.   3.240, rep.   3.094 (p 0.144)
```

The model on the raw order value fails: the data have a skewness of 1.04 (tail on the right) that the symmetric model never reproduces (replicated skewness: 0.00; $p_B=0$), and it predicts **negative order values** (the replicated minimum averages −\$11.8, which is absurd), whereas the smallest observed order value is \$25.5. The model on the logarithm (that is, a log-normal distribution for the order value) passes both checks ($p_B=0.36$ for the skewness and $0.14$ for the minimum). This is why positive amounts are modeled on a logarithmic scale.

### Solution 6.12

$n=10$, $y=9$. $p(y\mid H_0)=\binom{10}9\,0.5^{10}=10/1024=0.00977$; $p(y\mid H_1)=1/11=0.0909$. $\mathrm{BF}_{10}=\dfrac{1/11}{10/1024}=\dfrac{1024}{110}=9.31$: the data are about 9 times more probable under $H_1$. The exact two-sided p-value is $2\bigl[\binom{10}9+\binom{10}{10}\bigr]/1024=22/1024=0.0215$. With prior odds of $\dfrac{1/4}{3/4}=\dfrac13$ in favor of $H_1$, the posterior odds are $9.31\times\tfrac13=3.10$, that is, a probability of $3.10/4.10=0.756$ for $H_1$: it has gained credibility but we are far from certain, whereas the p-value of 0.02 "rejects $H_0$ at the 5% level". This is the difference in language between "rejecting" and "updating your beliefs".

```python
from scipy.special import comb
m0 = comb(10, 9) * 0.5**10
m1 = 1 / 11
bf = m1 / m0
print(f"p(y|H0) = {m0:.5f} | p(y|H1) = {m1:.5f} | BF10 = {bf:.3f} (by hand: 1024/110 = {1024 / 110:.3f})")
print(f"exact two-sided p-value: {stats.binomtest(9, 10, 0.5).pvalue:.4f} (by hand: 22/1024 = {22 / 1024:.4f})")
post_odds = bf * (0.25 / 0.75)
print(f"posterior odds {post_odds:.3f} -> P(H1 | data) = {post_odds / (1 + post_odds):.3f}")
```
<!--output-->
```text
p(y|H0) = 0.00977 | p(y|H1) = 0.09091 | BF10 = 9.309 (by hand: 1024/110 = 9.309)
exact two-sided p-value: 0.0215 (by hand: 22/1024 = 0.0215)
posterior odds 3.103 -> P(H1 | data) = 0.756
```

### Solution 6.13

Use $x_m=u+\dfrac{\sigma_u}\xi\bigl[(m\zeta_u)^\xi-1\bigr]$. (a) $m=1{,}000$: $m\zeta_u=50$ and $50^{0.2}=e^{0.2\ln50}=e^{0.7824}=2.187$, so $x=5+\dfrac2{0.2}(2.187-1)=5+10\times1.187=16.87$ days. (b) $m=10{,}000$: $m\zeta_u=500$ and $500^{0.2}=e^{0.2\ln500}=3.466$, so $x=5+10\times2.466=29.66$ days. (c) With $\xi=0.4$: $x_{10{,}000}=5+\dfrac2{0.4}\bigl(500^{0.4}-1\bigr)=5+5\times(12.01-1)=60.1$ days. **Doubling $\xi$ (roughly) doubles the return level at 10,000 parcels**: a small error on the tail index has an enormous effect on the extrapolation.

```python
def pot_level_ex(m, xi, sc, u, zeta):
    return u + sc / xi * ((m * zeta) ** xi - 1)

for xi_ in (0.2, 0.4):
    print(f"xi = {xi_}: " + " | ".join(f"1 parcel in {m:>6,}: {pot_level_ex(m, xi_, 2.0, 5.0, 0.05):6.2f} days" for m in (1_000, 10_000)))
```
<!--output-->
```text
xi = 0.2: 1 parcel in  1,000:  16.87 days | 1 parcel in 10,000:  29.66 days
xi = 0.4: 1 parcel in  1,000:  23.91 days | 1 parcel in 10,000:  60.06 days
```

### Solution 6.14

(a) $P(V\le q\mid U\le q)=\dfrac{C_\theta(q,q)}{q}=\dfrac{(2q^{-\theta}-1)^{-1/\theta}}q$. Now $(2q^{-\theta}-1)^{-1/\theta}=\bigl[q^{-\theta}(2-q^{\theta})\bigr]^{-1/\theta}=q\,(2-q^\theta)^{-1/\theta}$; dividing by $q$ gives $(2-q^\theta)^{-1/\theta}$. As $q\to0$, $q^\theta\to0$ (because $\theta>0$) and we get $2^{-1/\theta}$. $\square$ (c) For the flipped Clayton, $(U,V)=(1-U',1-V')$ with $(U',V')$ following Clayton: $P(U>1-q,V>1-q)=P(U'<q,V'<q)=C_\theta(q,q)=(2q^{-\theta}-1)^{-1/\theta}$. With $\theta=2$ ($\tau=0.5$, and $\rho=\sin(\pi/4)=0.7071$ for the Gaussian), here is the numerical check of (b) and the comparison.

```python
theta, rho = 2.0, np.sin(np.pi / 4)
rows = []
for q in (0.1, 0.01, 0.001):
    cond = (2 - q**theta) ** (-1 / theta)
    c_qq = (2 * q ** (-theta) - 1) ** (-1 / theta)
    gauss = multivariate_normal([0, 0], [[1, rho], [rho, 1]]).cdf([norm.ppf(q), norm.ppf(q)])
    rows.append({"q": q, "P(V<=q | U<=q)": round(cond, 4), "limit": round(2 ** (-1 / theta), 4),
                 "flipped Clayton": f"{c_qq:.3e}", "Gaussian": f"{gauss:.3e}", "ratio": round(c_qq / gauss, 1)})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
    q  P(V<=q | U<=q)  limit flipped Clayton  Gaussian  ratio
0.100          0.7089 0.7071       7.089e-02 4.739e-02    1.5
0.010          0.7071 0.7071       7.071e-03 2.735e-03    2.6
0.001          0.7071 0.7071       7.071e-04 1.654e-04    4.3
```

The Clayton conditional probability converges to $2^{-1/2}=0.707$ (the limit $\lambda_L$), while that of the Gaussian copula tends to 0 as $q\to0$. The ratio between the joint probabilities of the flipped Clayton and of the Gaussian **keeps growing** as $q$ decreases: this is the signature of tail dependence.


---

# Chapter 7: ➕ Causal Inference — exercises and applications

> 🧭 This workbook chapter goes with chapter 7 of the book (causal inference, entirely optional). The **applications** redo, with their full code, the analyses for which the book gives only the reasoning and the results: they use `customers.csv` (the randomized experiment) and the simulated files `ch07-*.csv` produced by `build/sim_ch07.py`. The **exercises** (12 of them, rated ⭐ to ⭐⭐⭐) are to be done by hand first; the solutions follow. Since the data are simulated, we know the truth and can judge each method.

## Applications

### Common setup

All the blocks of this workbook chapter share the same namespace: run them in order.

```python
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
from scipy.special import expit
```

### Application 7.1 — Potential outcomes for eight customers (section 7.1.2)

**Goal.** See the "fundamental problem" on a small table where we know, exceptionally, both potential amounts of each customer, then compute the ATE, the ATT, the ATU and the decomposition of the naive difference.

**Step 1: the table and the individual effects.**

```python
import itertools
import numpy as np
import pandas as pd

customers = pd.DataFrame({
    "customer": list("ABCDEFGH"),
    "y0": [100, 150, 180, 130, 50, 80, 60, 90],      # spend WITHOUT the offer ($)
    "y1": [120, 165, 190, 145, 60, 85, 75, 100],     # spend WITH the offer ($)
    "offer": [1, 1, 1, 1, 0, 0, 0, 0],               # what the owner decided
})
customers["effect"] = customers["y1"] - customers["y0"]
print("The table as God sees it:")
print(customers.to_string(index=False))
print()
print("The table as the owner sees it (half of the table is always missing):")
seen = customers.assign(y0=customers["y0"].where(customers["offer"] == 0),
                        y1=customers["y1"].where(customers["offer"] == 1))
print(seen[["customer", "offer", "y0", "y1"]].to_string(index=False))
```
<!--output-->
```text
The table as God sees it:
customer  y0  y1  offer  effect
       A 100 120      1      20
       B 150 165      1      15
       C 180 190      1      10
       D 130 145      1      15
       E  50  60      0      10
       F  80  85      0       5
       G  60  75      0      15
       H  90 100      0      10

The table as the owner sees it (half of the table is always missing):
customer  offer   y0    y1
       A      1  NaN 120.0
       B      1  NaN 165.0
       C      1  NaN 190.0
       D      1  NaN 145.0
       E      0 50.0   NaN
       F      0 80.0   NaN
       G      0 60.0   NaN
       H      0 90.0   NaN
```

**Step 2: ATE, ATT, ATU, naive difference.** The individual effects are known here; the owner, for her part, observes only one column per customer.

```python
ate = customers["effect"].mean()
att = customers.loc[customers["offer"] == 1, "effect"].mean()
atu = customers.loc[customers["offer"] == 0, "effect"].mean()
print(f"ATE = {ate}   ATT = {att}   ATU = {atu}")

observed = np.where(customers["offer"] == 1, customers["y1"], customers["y0"])
mean_offer = observed[customers["offer"] == 1].mean()
mean_no_offer = observed[customers["offer"] == 0].mean()
print(f"\nObserved average spend with offer: {mean_offer}   without offer: {mean_no_offer}")
print(f"Naive difference (what the owner computes): {mean_offer - mean_no_offer}")
```
<!--output-->
```text
ATE = 12.5   ATT = 15.0   ATU = 10.0

Observed average spend with offer: 155.0   without offer: 70.0
Naive difference (what the owner computes): 85.0
```

**Step 3: the selection bias.** We check that "naive difference = ATT + selection bias" (section 7.1.2).

```python
y0_treated = customers.loc[customers["offer"] == 1, "y0"].mean()
y0_untreated = customers.loc[customers["offer"] == 0, "y0"].mean()
print("Without the offer, the treated would have spent:", y0_treated, "| the untreated spend:", y0_untreated)
print("Selection bias:", y0_treated - y0_untreated)
print("ATT + bias =", att + (y0_treated - y0_untreated), "= naive difference", mean_offer - mean_no_offer)
```
<!--output-->
```text
Without the offer, the treated would have spent: 140.0 | the untreated spend: 70.0
Selection bias: 70.0
ATT + bias = 85.0 = naive difference 85.0
```

**Reading the results.** The ATT is 15, the ATU 10, the ATE 12.5; the naive difference is 85 because the chosen customers would have spent \$70 more than the others **even without the offer**: 15 + 70 = 85.

> **Going further.** Change the `offer` column (for example by giving the offer to customers A, C, E, G): what is the new selection bias?

### Application 7.2 — Randomization, exhaustively and then on 4,000 customers (section 7.1.3)

**Goal.** Check that the naive difference is unbiased when the assignment is drawn at random, first by listing the 70 possible assignments of the eight customers, then by simulation on the observational study (`ch07-observational.csv`, **targeted** offer).

**Step 1: the 70 possible assignments** (we reuse the table of application 7.1).

```python
estimates = []
for offer_group in itertools.combinations(range(8), 4):
    T = np.zeros(8, dtype=int)
    T[list(offer_group)] = 1
    y = np.where(T == 1, customers["y1"], customers["y0"])
    estimates.append(y[T == 1].mean() - y[T == 0].mean())
estimates = np.array(estimates)
print(len(estimates), "possible assignments")
print("mean of the 70 naive differences:", estimates.mean(), "  | true ATE:", ate)
print("smallest / largest:", estimates.min(), "/", estimates.max())
```
<!--output-->
```text
70 possible assignments
mean of the 70 naive differences: 12.5   | true ATE: 12.5
smallest / largest: -60.0 / 85.0
```

**Step 2: the observational study, the owner's targeting versus random assignments.** The file `ch07-observational-truth.csv` contains the two potential amounts (information that is out of reach in practice).

```python
obs = pd.read_csv("data/ch07-observational.csv")
truth = pd.read_csv("data/ch07-observational-truth.csv")
d = obs.merge(truth, on="customer_id")
true_ate = (d["y1"] - d["y0"]).mean()
true_att = (d["y1"] - d["y0"])[d["offer"] == 1].mean()
print(f"{len(d)} customers; {d['offer'].mean():.1%} received the offer")
print(f"true ATE = ${true_ate:.2f}   true ATT = ${true_att:.2f}")

naive = d.loc[d["offer"] == 1, "spend"].mean() - d.loc[d["offer"] == 0, "spend"].mean()
print(f"Naive difference with the owner's targeting: ${naive:.2f}")

rng = np.random.default_rng(1)
random_diffs = []
for _ in range(2000):
    T = rng.permutation(d["offer"].to_numpy())           # same proportion of treated, but drawn at random
    y = np.where(T == 1, d["y1"], d["y0"])
    random_diffs.append(y[T == 1].mean() - y[T == 0].mean())
random_diffs = np.array(random_diffs)
print(f"With random assignment: mean {random_diffs.mean():.2f}, standard deviation {random_diffs.std():.2f}")
print(f"  95% of the draws between {np.percentile(random_diffs, 2.5):.1f} and {np.percentile(random_diffs, 97.5):.1f}")
```
<!--output-->
```text
4000 customers; 46.2% received the offer
true ATE = $15.53   true ATT = $16.64
Naive difference with the owner's targeting: $50.50
With random assignment: mean 15.46, standard deviation 2.26
  95% of the draws between 11.1 and 19.9
```

**Reading the results.** With the owner's targeting, the naive difference is \$50.5 whereas the true ATE is \$15.5; with assignments drawn at random, it spreads around 15.5 (standard deviation 2.3). The table `d` built here is used in applications 7.5 to 7.7.

### Application 7.3 — Analyzing the welcome offer experiment (section 7.1.4)

**Goal.** Analyze a randomized experiment the way a data scientist would: check the balance, estimate the effect on repurchase and on spend, with confidence intervals, then compare with the truth.

**Step 1: did the randomization "work"?** Balance table (standardized mean differences, SMD) and tests.

```python
from scipy import stats

c = pd.read_csv("data/customers.csv")
treated = c[c["welcome_offer"] == 1]
control = c[c["welcome_offer"] == 0]
print("group sizes: offer =", len(treated), "| no offer =", len(control))

def smd(x1, x0):
    return (x1.mean() - x0.mean()) / np.sqrt((x1.var(ddof=1) + x0.var(ddof=1)) / 2)

rows = [("age", smd(treated["age"], control["age"]), treated["age"].mean(), control["age"].mean())]
for category in ["Social", "Website", "Shop"]:
    u1 = (treated["acquisition_channel"] == category).astype(float)
    u0 = (control["acquisition_channel"] == category).astype(float)
    rows.append((f"channel = {category}", smd(u1, u0), u1.mean(), u0.mean()))
for v in sorted(c["city"].unique()):
    u1 = (treated["city"] == v).astype(float)
    u0 = (control["city"] == v).astype(float)
    rows.append((f"city = {v}", smd(u1, u0), u1.mean(), u0.mean()))
balance = pd.DataFrame(rows, columns=["variable", "SMD", "mean offer", "mean control"]).round(3)
print(balance.to_string(index=False))
print()
print("p-value (Welch) for age:", round(stats.ttest_ind(treated["age"], control["age"], equal_var=False).pvalue, 3))
print("p-value (chi-squared) for channel:", round(stats.chi2_contingency(pd.crosstab(c["acquisition_channel"], c["welcome_offer"]))[1], 3))
print("p-value (chi-squared) for city:", round(stats.chi2_contingency(pd.crosstab(c["city"], c["welcome_offer"]))[1], 3))
```
<!--output-->
```text
group sizes: offer = 1015 | no offer = 985
           variable    SMD  mean offer  mean control
                age -0.068      35.397        36.114
   channel = Social  0.020       0.413         0.403
  channel = Website  0.029       0.347         0.333
     channel = Shop -0.054       0.240         0.264
city = Another city -0.021       0.147         0.154
      city = City A  0.016       0.106         0.102
      city = City B -0.011       0.124         0.128
      city = City C -0.012       0.139         0.143
      city = City D -0.011       0.167         0.171
      city = City E  0.032       0.317         0.303

p-value (Welch) for age: 0.128
p-value (chi-squared) for channel: 0.473
p-value (chi-squared) for city: 0.976
```

**Step 2: the effect on repurchase within 12 months** (difference in proportions and Wald interval).

```python
n1, n0 = len(treated), len(control)
p1, p0 = treated["repurchase_12m"].mean(), control["repurchase_12m"].mean()
ate_repurchase = p1 - p0
se = np.sqrt(p1 * (1 - p1) / n1 + p0 * (1 - p0) / n0)
print(f"repurchase with offer: {p1:.3f}   without offer: {p0:.3f}")
print(f"average effect: {ate_repurchase:.3f}  (95% CI: {ate_repurchase - 1.96 * se:.3f} to {ate_repurchase + 1.96 * se:.3f})")
print(f"relative effect: {ate_repurchase / p0:+.1%}   | one more offer = {ate_repurchase:.3f} more repurchases on average,")
print(f"that is, about 1 more customer buying again for every {1 / ate_repurchase:.1f} offers sent")
```
<!--output-->
```text
repurchase with offer: 0.569   without offer: 0.448
average effect: 0.122  (95% CI: 0.078 to 0.165)
relative effect: +27.2%   | one more offer = 0.122 more repurchases on average,
that is, about 1 more customer buying again for every 8.2 offers sent
```

**Step 3: the same effect by logistic regression**, going from the odds ratio to a difference in probabilities (average marginal effect).

```python
import statsmodels.formula.api as smf

logit = smf.logit("repurchase_12m ~ welcome_offer", data=c).fit(disp=0)
print("coefficient (log-odds):", round(logit.params["welcome_offer"], 3), "| odds ratio:", round(np.exp(logit.params["welcome_offer"]), 2))
marg = logit.get_margeff(dummy=True).summary_frame().iloc[0]      # dummy=True: true difference in probabilities 1 - 0
print(f"average marginal effect: {marg['dy/dx']:.3f}  (95% CI: {marg['Conf. Int. Low']:.3f} to {marg['Cont. Int. Hi.']:.3f})")
```
<!--output-->
```text
coefficient (log-odds): 0.49 | odds ratio: 1.63
average marginal effect: 0.122  (95% CI: 0.078 to 0.165)
```

**Step 4: the effect on annual spend** (Welch's test), then **adjusting for covariates**, which here improves only the precision.

```python
d1, d0 = treated["annual_spend"], control["annual_spend"]
res = stats.ttest_ind(d1, d0, equal_var=False)
ci = res.confidence_interval(0.95)
print(f"average spend with offer: ${d1.mean():.1f}   without offer: ${d0.mean():.1f}")
print(f"average effect: {d1.mean() - d0.mean():+.1f} $  (95% CI: {ci.low:.1f} to {ci.high:.1f})   p = {res.pvalue:.2f}")
```
<!--output-->
```text
average spend with offer: $243.5   without offer: $250.5
average effect: -7.0 $  (95% CI: -33.1 to 19.0)   p = 0.60
```

```python
simple = smf.ols("repurchase_12m ~ welcome_offer", data=c).fit(cov_type="HC1")
adjusted = smf.ols("repurchase_12m ~ welcome_offer + age + C(acquisition_channel) + C(city)", data=c).fit(cov_type="HC1")
for name, m in [("without covariates", simple), ("with covariates   ", adjusted)]:
    b, s = m.params["welcome_offer"], m.bse["welcome_offer"]
    print(f"{name}: effect = {b:.3f}   standard error = {s:.4f}   95% CI = [{b - 1.96 * s:.3f}, {b + 1.96 * s:.3f}]")
```
<!--output-->
```text
without covariates: effect = 0.122   standard error = 0.0222   95% CI = [0.078, 0.165]
with covariates   : effect = 0.121   standard error = 0.0221   95% CI = [0.077, 0.164]
```

**Step 5: the truth.** In the simulator, the offer adds 0.55 to the log-odds of repurchase and has no effect on spend. We compute the true average effect on the probability scale over a large simulated population.

```python
rng = np.random.default_rng(1)
N = 400_000
age = np.clip(np.round(rng.normal(36, 11, N)), 18, 75)
channel = rng.choice(["Social", "Website", "Shop"], N, p=[0.40, 0.35, 0.25])
z = rng.normal(size=(N, 2))
F1 = z[:, 0]                                    # latent factors of the simulator (correlation 0.3)
F2 = 0.3 * z[:, 0] + np.sqrt(1 - 0.3 ** 2) * z[:, 1]
eta = -0.35 + 0.45 * F1 + 0.35 * F2 - 0.015 * (age - 36) + 0.3 * (channel == "Shop")
expit = lambda x: 1 / (1 + np.exp(-x))
print(f"true average effect on the probability of repurchase: {(expit(eta + 0.55) - expit(eta)).mean():.4f}")
print("true effect on annual spend: 0 (by construction of the simulator)")
```
<!--output-->
```text
true average effect on the probability of repurchase: 0.1239
true effect on annual spend: 0 (by construction of the simulator)
```

**Reading the results.** The experimental estimate (0.122) is very close to the truth (0.124); the effect on spend (−\$7.0, interval from −33.1 to +19.0) is compatible with zero, and here we know that it is zero.

> **Going further.** Estimate the effect of the offer on repurchase in each channel (this is exercise 7.2), and ask yourself what the comparison between channels is worth.

### Application 7.4 — Simpson, mediator and collider: simulating the three traps (sections 7.1.6 to 7.1.8)

**Goal.** See the three elementary structures of a causal graph at work on simulated data, and what regression adjustment does (or does not do).

**Step 1: the fork (Simpson's paradox).** The table of section 7.1.6 (240 customers), analyzed with and without adjustment for the channel.

```python
simpson = pd.DataFrame({
    "channel": ["Shop", "Shop", "Social", "Social"],
    "offer": [1, 0, 1, 0],
    "customers": [20, 100, 100, 20],
    "repurchases": [18, 80, 40, 6],
})
simpson["rate"] = simpson["repurchases"] / simpson["customers"]
overall = simpson.groupby("offer")[["customers", "repurchases"]].sum()
print("overall:", (overall["repurchases"] / overall["customers"]).round(3).to_dict())

by_channel = simpson.pivot(index="channel", columns="offer", values="rate")
by_channel["effect"] = by_channel[1] - by_channel[0]
weights = simpson.groupby("channel")["customers"].sum() / simpson["customers"].sum()
print(by_channel.round(3))
print("channel weights:", weights.round(2).to_dict())
print("standardized effect:", round((by_channel["effect"] * weights).sum(), 3))

# The same thing with a logistic regression on the 240 customers (one row per customer)
rows = pd.DataFrame([{"channel": r.channel, "offer": r.offer, "repurchase": int(k < r.repurchases)}
                     for r in simpson.itertuples() for k in range(r.customers)])
print(len(rows), "customers, overall repurchase rate:", round(rows["repurchase"].mean(), 3))
m_raw = smf.logit("repurchase ~ offer", rows).fit(disp=0)
m_adjusted = smf.logit("repurchase ~ offer + C(channel)", rows).fit(disp=0)
print(f"\noffer coefficient WITHOUT adjusting for channel: {m_raw.params['offer']:+.2f}")
print(f"offer coefficient WITH adjustment for channel  : {m_adjusted.params['offer']:+.2f}")
```
<!--output-->
```text
overall: {0: 0.717, 1: 0.483}
offer      0    1  effect
channel                  
Shop     0.8  0.9     0.1
Social   0.3  0.4     0.1
channel weights: {'Shop': 0.5, 'Social': 0.5}
standardized effect: 0.1
240 customers, overall repurchase rate: 0.6

offer coefficient WITHOUT adjusting for channel: -0.99
offer coefficient WITH adjustment for channel  : +0.56
```

**Step 2: the chain, do not adjust for a mediator.** The offer is randomized; it acts through a promotional code (\$30) and directly (\$8).

```python
rng = np.random.default_rng(71)
n = 100_000
motivation = rng.normal(size=n)                               # unobserved in real life
offer = rng.integers(0, 2, n)                                 # randomized
p_code = expit(0.4 + 0.9 * motivation)                        # a code exists only if the offer was received
code_if_offer = rng.random(n) < p_code
code = offer * code_if_offer                                  # mediator: 1 if offer AND code used
noise = rng.normal(0, 25, n)
spend = 100 + 8 * offer + 30 * code + 20 * motivation + noise

y1 = 100 + 8 + 30 * code_if_offer + 20 * motivation + noise
y0 = 100 + 20 * motivation + noise
print(f"true total effect: ${(y1 - y0).mean():.2f}   (= 8 + 30 x {code_if_offer.mean():.2f}, where {code_if_offer.mean():.0%} of customers use the code if they receive the offer)")

df_m = pd.DataFrame({"spend": spend, "offer": offer, "code": code})
total = smf.ols("spend ~ offer", df_m).fit()
over_adjusted = smf.ols("spend ~ offer + code", df_m).fit()
print(f"without adjusting for the mediator: effect of the offer = {total.params['offer']:.2f}  (standard error {total.bse['offer']:.2f})")
print(f"adjusting for the mediator        : effect of the offer = {over_adjusted.params['offer']:.2f}  (standard error {over_adjusted.bse['offer']:.2f})")

# Why? Among the customers WITHOUT a code, the treated and the untreated do not have the same motivation:
m_treated_no_code = motivation[(offer == 1) & (code == 0)].mean()
m_controls = motivation[offer == 0].mean()
print(f"average motivation, offer received but code not used: {m_treated_no_code:+.2f}   | no offer: {m_controls:+.2f}")
print(f"gap in spend due to this difference in motivation alone: {20 * (m_treated_no_code - m_controls):+.1f} $")
```
<!--output-->
```text
true total effect: $25.47   (= 8 + 30 x 0.58, where 58% of customers use the code if they receive the offer)
without adjusting for the mediator: effect of the offer = 25.62  (standard error 0.22)
adjusting for the mediator        : effect of the offer = -0.80  (standard error 0.26)
average motivation, offer received but code not used: -0.45   | no offer: -0.00
gap in spend due to this difference in motivation alone: -9.0 $
```

**Step 3: the collider, do not condition on a common effect.** Quality and appeal are independent, but only the successful prototypes are kept in the catalog.

```python
rng = np.random.default_rng(72)
n = 6000
quality = rng.normal(size=n)
appeal = rng.normal(size=n)                                   # independent by construction
score = quality + appeal + rng.normal(0, 0.5, n)
kept = score > 0.8                                            # only the successful prototypes are kept

print(f"quality-appeal correlation, all prototypes : {np.corrcoef(quality, appeal)[0, 1]:+.3f}")
print(f"quality-appeal correlation, products kept  : {np.corrcoef(quality[kept], appeal[kept])[0, 1]:+.3f}")
print(f"({kept.sum()} products kept out of {n})")

# What an analyst would do if they saw ONLY the catalog:
cat = pd.DataFrame({"quality": quality, "appeal": appeal, "kept": kept})
raw = smf.ols("quality ~ appeal", cat).fit()
in_catalog = smf.ols("quality ~ appeal", cat[cat.kept]).fit()
print(f"slope of quality on appeal, all: {raw.params['appeal']:+.3f} | catalog only: {in_catalog.params['appeal']:+.3f}")
```
<!--output-->
```text
quality-appeal correlation, all prototypes : +0.011
quality-appeal correlation, products kept  : -0.479
(1811 products kept out of 6000)
slope of quality on appeal, all: +0.012 | catalog only: -0.494
```

**Reading the results.** Without adjusting for the channel, the offer coefficient is −0.99; with the channel, +0.56. When we adjust for the mediator, the estimate falls to −\$0.8 whereas the total effect is \$25.5 and the direct effect \$8. On the products kept only, the quality-appeal correlation goes from +0.01 to −0.48.

### Application 7.5 — The adjustment ladder on the observational study (section 7.1.9)

**Goal.** Show, with a series of regressions, that only the adjustment set that blocks all the confounding paths (age, channel **and** engagement) recovers the truth. We reuse the table `d` of application 7.2.

```python
models = [
    ("no adjustment", "spend ~ offer"),
    ("+ age", "spend ~ offer + age"),
    ("+ age + channel", "spend ~ offer + age + C(channel)"),
    ("+ age + channel + engagement", "spend ~ offer + age + C(channel) + engagement"),
]
rows = []
for name, formula in models:
    m = smf.ols(formula, d).fit()
    b, s = m.params["offer"], m.bse["offer"]
    rows.append({"adjustment set": name, "estimated effect": b, "CI95 low": b - 1.96 * s, "CI95 high": b + 1.96 * s})
tab = pd.DataFrame(rows).round(1)
print(tab.to_string(index=False))
print(f"\ntruth: ATE = {true_ate:.1f}   ATT = {true_att:.1f}")
```
<!--output-->
```text
              adjustment set  estimated effect  CI95 low  CI95 high
               no adjustment              50.5      46.3       54.7
                       + age              46.1      41.9       50.3
             + age + channel              47.0      42.8       51.2
+ age + channel + engagement              14.8      11.0       18.7

truth: ATE = 15.5   ATT = 16.6
```

**Reading the results.** As long as engagement is missing, the estimate stays between \$46 and \$51 (truth: ATE = \$15.5); with the three variables, it falls to \$14.8 with an interval from 11.0 to 18.7.

### Application 7.6 — The propensity score: estimation, overlap, matching (sections 7.2.1 to 7.2.3)

**Goal.** Estimate the effect of the targeted offer with a propensity score: curse of dimensionality, score estimation, overlap diagnostic, nearest-neighbor matching with a caliper, bootstrap and covariate balance.

**Step 1: why a score?** With only three covariates, how many customers have a "twin" in the other group?

```python
cells = d.groupby(["age", "channel", "engagement"])["offer"].agg(["size", "sum"])
mixed = cells[(cells["sum"] > 0) & (cells["sum"] < cells["size"])]
print(f"{len(d)} customers spread over {len(cells)} cells (age x channel x engagement)")
print(f"cells containing both a customer with the offer and one without: {len(mixed)}")
print(f"customers who are in such a cell: {int(mixed['size'].sum())} out of {len(d)}")
```
<!--output-->
```text
4000 customers spread over 2923 cells (age x channel x engagement)
cells containing both a customer with the offer and one without: 413
customers who are in such a cell: 1035 out of 4000
```

**Step 2: estimate the score and look at the overlap.**

```python
from sklearn.metrics import roc_auc_score

ps_model = smf.logit("offer ~ age + C(channel) + engagement", data=d).fit(disp=0)
print(ps_model.params.round(3).to_string())
d["ps"] = ps_model.predict(d)
print(f"\nAUC of the assignment model: {roc_auc_score(d['offer'], d['ps']):.3f}")
print(d.groupby("offer")["ps"].describe().round(3).to_string())
```
<!--output-->
```text
Intercept               -2.462
C(channel)[T.Social]     0.454
C(channel)[T.Website]   -0.060
age                     -0.032
engagement               0.063

AUC of the assignment model: 0.761
        count   mean    std    min    25%    50%    75%    max
offer                                                         
0      2150.0  0.368  0.198  0.021  0.207  0.342  0.502  0.966
1      1850.0  0.572  0.204  0.049  0.423  0.582  0.731  0.969
```

```python
common_low = max(d.loc[d.offer == 1, "ps"].min(), d.loc[d.offer == 0, "ps"].min())
common_high = min(d.loc[d.offer == 1, "ps"].max(), d.loc[d.offer == 0, "ps"].max())
outside = ((d["ps"] < common_low) | (d["ps"] > common_high)).sum()
print(f"common support: [{common_low:.3f}, {common_high:.3f}]  -> {outside} customers outside")
```
<!--output-->
```text
common support: [0.049, 0.966]  -> 22 customers outside
```

**Step 3: matching** (nearest neighbor on the logit of the score, with replacement and a caliper of 0.2 standard deviations).

```python
from sklearn.neighbors import NearestNeighbors

def match(df, caliper=0.2):
    """Returns (ATT effect, number of matched treated, indices of the matched treated, indices of the matched controls)."""
    logit_ps = np.log(df["ps"] / (1 - df["ps"])).to_numpy()
    T = df["offer"].to_numpy()
    treated, controls = np.where(T == 1)[0], np.where(T == 0)[0]
    nn = NearestNeighbors(n_neighbors=1).fit(logit_ps[controls].reshape(-1, 1))
    dist, pos = nn.kneighbors(logit_ps[treated].reshape(-1, 1))
    ok = dist[:, 0] <= caliper * logit_ps.std()
    matched_t = treated[ok]
    matched_c = controls[pos[ok, 0]]
    y = df["spend"].to_numpy()
    return (y[matched_t] - y[matched_c]).mean(), ok.sum(), matched_t, matched_c

att_match, n_match, idx_t, idx_c = match(d)
print(f"{n_match} treated customers matched out of {int(d['offer'].sum())}")
print(f"distinct controls used: {len(np.unique(idx_c))} (each one is used {len(idx_c) / len(np.unique(idx_c)):.1f} times on average)")
print(f"effect estimated by matching (ATT): ${att_match:.2f}   | true ATT: {true_att:.2f}")
```
<!--output-->
```text
1843 treated customers matched out of 1850
distinct controls used: 814 (each one is used 2.3 times on average)
effect estimated by matching (ATT): $14.41   | true ATT: 16.64
```

**Step 4: the uncertainty by bootstrap.** We redo the *whole* procedure (score estimation included) on each resample. For nearest-neighbor matching, the bootstrap is only an approximation (Abadie and Imbens, 2008; see section 7.2.3 of the book): read the interval as an order of magnitude.

```python
def ps_and_matching(df):
    m = smf.logit("offer ~ age + C(channel) + engagement", data=df).fit(disp=0)
    df = df.assign(ps=m.predict(df))
    return match(df)[0]

rng = np.random.default_rng(2)
boot = []
for _ in range(200):
    resample = d.sample(len(d), replace=True, random_state=int(rng.integers(1_000_000_000))).reset_index(drop=True)
    boot.append(ps_and_matching(resample))
boot = np.array(boot)
print(f"bootstrap standard error: {boot.std():.2f}   95% CI (percentiles): [{np.percentile(boot, 2.5):.1f}, {np.percentile(boot, 97.5):.1f}]")
```
<!--output-->
```text
bootstrap standard error: 3.66   95% CI (percentiles): [6.6, 20.2]
```

**Step 5: the balance before and after matching** (weighted standardized mean differences).

```python
def weighted_smd(x, T, w):
    """Standardized mean difference between treated (T=1) and controls (T=0), with weights w."""
    x, T, w = np.asarray(x, float), np.asarray(T), np.asarray(w, float)
    m1 = np.average(x[T == 1], weights=w[T == 1])
    m0 = np.average(x[T == 0], weights=w[T == 0])
    v1 = np.average((x[T == 1] - m1) ** 2, weights=w[T == 1])
    v0 = np.average((x[T == 0] - m0) ** 2, weights=w[T == 0])
    return (m1 - m0) / np.sqrt((v1 + v0) / 2)

covariates = pd.DataFrame({
    "age": d["age"], "engagement": d["engagement"],
    "channel = Social": (d["channel"] == "Social").astype(float),
    "channel = Website": (d["channel"] == "Website").astype(float),
    "channel = Shop": (d["channel"] == "Shop").astype(float)})

match_weights = np.zeros(len(d))
match_weights[idx_t] += 1                                 # each matched treated customer counts once
np.add.at(match_weights, idx_c, 1)                        # each control counts as many times as it is used
before = {c: weighted_smd(covariates[c], d["offer"], np.ones(len(d))) for c in covariates}
after_match = {c: weighted_smd(covariates[c], d["offer"], match_weights) for c in covariates}
print(pd.DataFrame({"SMD before": before, "SMD after matching": after_match}).round(3).to_string())
```
<!--output-->
```text
                   SMD before  SMD after matching
age                    -0.336               0.003
engagement              0.915               0.006
channel = Social        0.306              -0.013
channel = Website      -0.204               0.041
channel = Shop         -0.118              -0.028
```

**Reading the results.** 1,843 of the 1,850 treated customers are matched; the estimated ATT is \$14.4 (truth: \$16.6) with a bootstrap interval from \$6.6 to \$20.2; after matching, all the SMDs are below 0.05 in absolute value.

### Application 7.7 — Weighting, the doubly robust estimator and badly measured confounding (sections 7.2.4 to 7.2.6)

**Goal.** Estimate the ATE and the ATT by inverse probability weighting (IPW), check the weights, build the doubly robust estimator, test it by making one of the two models wrong, or both, and measure the effect of a badly measured confounder. We reuse the objects of applications 7.2 and 7.6.

**Step 1: IPW, ATE (Horvitz-Thompson and normalized version) and ATT.**

```python
e = d["ps"].to_numpy()
T = d["offer"].to_numpy()
Y = d["spend"].to_numpy()

w_ate = np.where(T == 1, 1 / e, 1 / (1 - e))
ht = np.mean(T * Y / e - (1 - T) * Y / (1 - e))                                  # Horvitz-Thompson
hajek = np.average(Y[T == 1], weights=w_ate[T == 1]) - np.average(Y[T == 0], weights=w_ate[T == 0])
w_att = np.where(T == 1, 1.0, e / (1 - e))
att_ipw = np.average(Y[T == 1]) - np.average(Y[T == 0], weights=w_att[T == 0])

print(f"ATE by IPW (Horvitz-Thompson): {ht:.2f}")
print(f"ATE by IPW (normalized)      : {hajek:.2f}   | true ATE: {true_ate:.2f}")
print(f"ATT by IPW                   : {att_ipw:.2f}   | true ATT: {true_att:.2f}")
```
<!--output-->
```text
ATE by IPW (Horvitz-Thompson): 13.44
ATE by IPW (normalized)      : 14.36   | true ATE: 15.53
ATT by IPW                   : 11.84   | true ATT: 16.64
```

**Step 2: are the weights reasonable?** Effective sample size and truncation of the weights.

```python
def effective_size(w):
    return w.sum() ** 2 / (w ** 2).sum()

for name, mask in [("with offer", T == 1), ("without offer", T == 0)]:
    w = w_ate[mask]
    print(f"{name}: n = {mask.sum()}, min/median/max weight = {w.min():.2f} / {np.median(w):.2f} / {w.max():.1f}, effective sample size = {effective_size(w):.0f}")

# Truncation: we cap the weights at the 1st and 99th percentiles
low, high = np.percentile(w_ate, [1, 99])
w_truncated = np.clip(w_ate, low, high)
hajek_truncated = np.average(Y[T == 1], weights=w_truncated[T == 1]) - np.average(Y[T == 0], weights=w_truncated[T == 0])
print(f"\nATE by IPW with weights truncated to [{low:.2f}, {high:.1f}]: {hajek_truncated:.2f}")
```
<!--output-->
```text
with offer: n = 1850, min/median/max weight = 1.03 / 1.72 / 20.5, effective sample size = 1261
without offer: n = 2150, min/median/max weight = 1.02 / 1.52 / 29.3, effective sample size = 1508

ATE by IPW with weights truncated to [1.06, 7.4]: 17.52
```

**Step 3: the uncertainty by bootstrap, then the balance after weighting.**

```python
def ipw_ate_att(df):
    e_b = smf.logit("offer ~ age + C(channel) + engagement", data=df).fit(disp=0).predict(df).to_numpy()
    Tb, Yb = df["offer"].to_numpy(), df["spend"].to_numpy()
    w = np.where(Tb == 1, 1 / e_b, 1 / (1 - e_b))
    ate_b = np.average(Yb[Tb == 1], weights=w[Tb == 1]) - np.average(Yb[Tb == 0], weights=w[Tb == 0])
    att_b = Yb[Tb == 1].mean() - np.average(Yb[Tb == 0], weights=(e_b / (1 - e_b))[Tb == 0])
    return ate_b, att_b

rng = np.random.default_rng(4)
boot_ipw = np.array([ipw_ate_att(d.sample(len(d), replace=True, random_state=int(rng.integers(1_000_000_000))).reset_index(drop=True))
                     for _ in range(200)])
for name, i, true_value in [("ATE", 0, true_ate), ("ATT", 1, true_att)]:
    b = boot_ipw[:, i]
    print(f"IPW {name}: bootstrap standard error {b.std():.2f}   95% CI: [{np.percentile(b, 2.5):.1f}, {np.percentile(b, 97.5):.1f}]   (truth {true_value:.1f})")
```
<!--output-->
```text
IPW ATE: bootstrap standard error 2.50   95% CI: [9.6, 19.1]   (truth 15.5)
IPW ATT: bootstrap standard error 3.37   95% CI: [4.7, 17.8]   (truth 16.6)
```

```python
after_ipw = {c: weighted_smd(covariates[c], T, w_ate) for c in covariates}
print(pd.DataFrame({"SMD before": before, "SMD after IPW": after_ipw}).round(3).to_string())
```
<!--output-->
```text
                   SMD before  SMD after IPW
age                    -0.336         -0.030
engagement              0.915         -0.022
channel = Social        0.306         -0.003
channel = Website      -0.204         -0.001
channel = Shop         -0.118          0.004
```

**Step 4: the doubly robust estimator, put to the test.** We deliberately make one of the two models wrong, or both (an outcome model without covariates, a constant score).

```python
X = np.column_stack([np.ones(len(d)), d["age"], (d["channel"] == "Social"), (d["channel"] == "Website"), d["engagement"]]).astype(float)

def mu_hat(X, Y, T, good_model):
    """Predictions of E[Y | X, T=t] for t = 0 and 1, by separate least squares in each group."""
    outputs = []
    for t in (0, 1):
        cols = slice(None) if good_model else slice(0, 1)          # bad model = constant only
        beta, *_ = np.linalg.lstsq(X[T == t][:, cols], Y[T == t], rcond=None)
        outputs.append(X[:, cols] @ beta)
    return outputs

def e_hat(X, T, good_model):
    if not good_model:
        return np.full(len(T), T.mean())
    m = smf.logit("offer ~ age + C(channel) + engagement", data=d).fit(disp=0)
    return m.predict(d).to_numpy()

```

```python
def estimators(good_outcome, good_score):
    mu0, mu1 = mu_hat(X, Y, T, good_outcome)
    e = e_hat(X, T, good_score)
    regression = np.mean(mu1 - mu0)
    ipw = np.average(Y[T == 1], weights=1 / e[T == 1]) - np.average(Y[T == 0], weights=1 / (1 - e[T == 0]))
    aipw = np.mean(mu1 - mu0 + T * (Y - mu1) / e - (1 - T) * (Y - mu0) / (1 - e))
    return regression, ipw, aipw

rows = []
for go in (True, False):
    for gs in (True, False):
        reg, ipw, aipw = estimators(go, gs)
        rows.append({"outcome model": "correct" if go else "wrong", "assignment model": "correct" if gs else "wrong",
                     "regression": reg, "IPW": ipw, "doubly robust": aipw})
print(pd.DataFrame(rows).round(1).to_string(index=False))
print(f"\ntrue ATE: {true_ate:.1f}   (naive difference: {Y[T == 1].mean() - Y[T == 0].mean():.1f})")
```
<!--output-->
```text
outcome model assignment model  regression  IPW  doubly robust
      correct          correct        15.0 14.4           14.9
      correct            wrong        15.0 50.5           15.0
        wrong          correct        50.5 14.4           14.3
        wrong            wrong        50.5 50.5           50.5

true ATE: 15.5   (naive difference: 50.5)
```

**Step 5: the main estimate by AIPW, with its bootstrap.**

```python
def full_aipw(df):
    Xb = np.column_stack([np.ones(len(df)), df["age"], (df["channel"] == "Social"), (df["channel"] == "Website"), df["engagement"]]).astype(float)
    Tb, Yb = df["offer"].to_numpy(), df["spend"].to_numpy()
    mu0, mu1 = mu_hat(Xb, Yb, Tb, True)
    eb = smf.logit("offer ~ age + C(channel) + engagement", data=df).fit(disp=0).predict(df).to_numpy()
    return np.mean(mu1 - mu0 + Tb * (Yb - mu1) / eb - (1 - Tb) * (Yb - mu0) / (1 - eb))

est = full_aipw(d)
rng = np.random.default_rng(3)
boot = np.array([full_aipw(d.sample(len(d), replace=True, random_state=int(rng.integers(1_000_000_000))).reset_index(drop=True))
                 for _ in range(200)])
print(f"doubly robust ATE: {est:.2f}   bootstrap standard error: {boot.std():.2f}   95% CI: [{est - 1.96 * boot.std():.1f}, {est + 1.96 * boot.std():.1f}]")
print(f"true ATE: {true_ate:.2f}")
```
<!--output-->
```text
doubly robust ATE: 14.89   bootstrap standard error: 2.44   95% CI: [10.1, 19.7]
true ATE: 15.53
```

**Step 6: summary table, then badly measured confounding.** We hide engagement, or measure it only with noise.

```python
recap = pd.DataFrame({
    "method": ["naive difference", "regression (7.1.9)", "IPW (ATE)", "doubly robust (ATE)", "matching (ATT)", "IPW (ATT)"],
    "estimate": [Y[T == 1].mean() - Y[T == 0].mean(),
                 smf.ols("spend ~ offer + age + C(channel) + engagement", d).fit().params["offer"],
                 hajek, est, att_match, att_ipw],
    "truth": [true_ate, true_ate, true_ate, true_ate, true_att, true_att]}).round(1)
print(recap.to_string(index=False))
```
<!--output-->
```text
             method  estimate  truth
   naive difference      50.5   15.5
 regression (7.1.9)      14.8   15.5
          IPW (ATE)      14.4   15.5
doubly robust (ATE)      14.9   15.5
     matching (ATT)      14.4   16.6
          IPW (ATT)      11.8   16.6
```

```python
def aipw_with_engagement(noise_sd, seed=5):
    """AIPW when engagement is known only up to Gaussian noise of standard deviation noise_sd (None = engagement hidden)."""
    df = d.copy()
    if noise_sd is None:
        ps_formula = "offer ~ age + C(channel)"
        cols = [np.ones(len(df)), df["age"], (df["channel"] == "Social"), (df["channel"] == "Website")]
    else:
        r = np.random.default_rng(seed)
        df["eng_measured"] = df["engagement"] + r.normal(0, noise_sd, len(df))
        ps_formula = "offer ~ age + C(channel) + eng_measured"
        cols = [np.ones(len(df)), df["age"], (df["channel"] == "Social"), (df["channel"] == "Website"), df["eng_measured"]]
    Xb = np.column_stack(cols).astype(float)
    Tb, Yb = df["offer"].to_numpy(), df["spend"].to_numpy()
    mu0, mu1 = mu_hat(Xb, Yb, Tb, True)
    eb = smf.logit(ps_formula, data=df).fit(disp=0).predict(df).to_numpy()
    return np.mean(mu1 - mu0 + Tb * (Yb - mu1) / eb - (1 - Tb) * (Yb - mu0) / (1 - eb))

results = [("engagement measured perfectly", aipw_with_engagement(0.0))]
for sd in (15, 30, 60):
    results.append((f"engagement measured with noise (std dev {sd})", aipw_with_engagement(sd)))
results.append(("engagement not observed", aipw_with_engagement(None)))
print(pd.DataFrame(results, columns=["situation", "doubly robust ATE"]).round(1).to_string(index=False))
print(f"\ntrue ATE: {true_ate:.1f}")
print(f"standard deviation of engagement itself: {d['engagement'].std():.1f}")
```
<!--output-->
```text
                                  situation  doubly robust ATE
              engagement measured perfectly               14.9
engagement measured with noise (std dev 15)               32.5
engagement measured with noise (std dev 30)               41.8
engagement measured with noise (std dev 60)               45.6
                    engagement not observed               46.9

true ATE: 15.5
standard deviation of engagement itself: 15.5
```

**Reading the results.** The estimates of the ATE lie between \$14.4 and \$14.9 (truth: 15.5), against \$50.5 for the naive difference. When the outcome model and the score are both wrong, AIPW fails too; and when engagement is measured with a noise of 15 (as much as its own standard deviation), the "doubly robust" estimate is already at \$32.5.

### Application 7.8 — Difference-in-differences on the city panel (section 7.3)

**Goal.** Estimate the effect of a campaign launched in 8 cities out of 20, with the DiD by hand, in logarithms, and by fixed effects regression (clustered standard errors), then diagnose the parallel trends assumption (event study, placebo test) and see it violated.

**Step 1: the data.** The simulator `city_panel` is in `build/sim_ch07.py`; the file is loaded and checked.

```python
import sys
sys.path.insert(0, "build")
from sim_ch07 import city_panel, iv                         # the chapter's simulators (fixed seeds)

p = pd.read_csv("data/ch07-city-panel.csv", parse_dates=["month"])
regen = city_panel()
regen["month"] = pd.to_datetime(regen["month"])
print("the simulator reproduces the file exactly:", p.equals(regen))
p["after"] = (p["t"] >= 18).astype(int)
p["cid"] = pd.factorize(p["city"])[0]                        # numeric city identifier (clustered standard errors)
print(f"{p['city'].nunique()} cities, {p['t'].nunique()} months, {len(p)} rows; {p.groupby('city')['treated_group'].first().sum()} treated cities")
```
<!--output-->
```text
the simulator reproduces the file exactly: True
20 cities, 24 months, 480 rows; 8 treated cities
```

**Step 2: the DiD by hand**, with the before/after means in each group, in levels and then in logarithms, and the diagnostic of the scale.

```python
means = p.groupby(["treated_group", "after"])["orders"].mean().unstack().round(1)
means.index = ["controls (12 cities)", "treated (8 cities)"]
means.columns = ["before", "after"]
print(means)
```
<!--output-->
```text
                      before  after
controls (12 cities)    30.6   36.1
treated (8 cities)      46.9   63.0
```

```python
monthly_mean = p.groupby(["treated_group", "month"])["orders"].mean().unstack(0)
monthly_mean.columns = ["controls", "treated"]
launch = pd.Timestamp("2025-07-01")
```

```python
pre_launch = monthly_mean[monthly_mean.index < launch]
gap = pre_launch["treated"] - pre_launch["controls"]
ratio = pre_launch["treated"] / pre_launch["controls"]
print(f"gap in level between the groups: from {gap.min():.1f} to {gap.max():.1f} orders depending on the month (mean {gap.mean():.1f})")
print(f"treated / controls ratio       : from {ratio.min():.2f} to {ratio.max():.2f} depending on the month (mean {ratio.mean():.2f})")
print(f"relative variability (standard deviation / mean): gap {gap.std() / gap.mean():.0%}, ratio {ratio.std() / ratio.mean():.0%}")
```
<!--output-->
```text
gap in level between the groups: from 5.7 to 24.5 orders depending on the month (mean 16.3)
treated / controls ratio       : from 1.25 to 1.77 depending on the month (mean 1.54)
relative variability (standard deviation / mean): gap 30%, ratio 9%
```

```python
lm = p.assign(log_orders=np.log(p["orders"])).groupby(["treated_group", "after"])["log_orders"].mean().unstack()
did_log = (lm.loc[1, 1] - lm.loc[1, 0]) - (lm.loc[0, 1] - lm.loc[0, 0])
print("means of the logarithm of orders:")
print(lm.round(3).rename(index={0: "controls", 1: "treated"}, columns={0: "before", 1: "after"}))
print(f"\nDiD in logarithms: {did_log:.3f}   that is, a relative effect of {np.exp(did_log) - 1:+.1%}")
print(f"(reminder: DiD in levels = {(means.iloc[1, 1] - means.iloc[1, 0]) - (means.iloc[0, 1] - means.iloc[0, 0]):.1f} orders per month)")
```
<!--output-->
```text
means of the logarithm of orders:
after          before  after
treated_group               
controls        3.369  3.537
treated         3.784  4.089

DiD in logarithms: 0.138   that is, a relative effect of +14.8%
(reminder: DiD in levels = 10.6 orders per month)
```

**Step 3: the fixed effects regression (TWFE)**, in logarithms and as a Poisson model, with standard errors clustered by city.

```python
def twfe(df, start=18, end=None, group_trend=False, poisson=False):
    """DiD by regression with city + month fixed effects; standard errors clustered by city."""
    d = df if end is None else df[df["t"] < end]
    d = d.assign(camp=((d["treated_group"] == 1) & (d["t"] >= start)).astype(int))
    formula = "orders ~ camp + C(city) + C(t)" + (" + treated_group:t" if group_trend else "")
    if poisson:
        m = smf.glm(formula, d, family=sm.families.Poisson()).fit(cov_type="cluster", cov_kwds={"groups": d["cid"]})
    else:
        m = smf.ols(formula.replace("orders", "np.log(orders)"), d).fit(cov_type="cluster", cov_kwds={"groups": d["cid"]})
    return m.params["camp"], m.bse["camp"]

b, se = twfe(p)
print(f"TWFE (log): effect = {b:.3f}  standard error = {se:.3f}  95% CI = [{b - 1.96 * se:.3f}, {b + 1.96 * se:.3f}]   ({np.exp(b) - 1:+.1%})")
b_p, se_p = twfe(p, poisson=True)
print(f"Poisson   : effect = {b_p:.3f}  standard error = {se_p:.3f}  95% CI = [{b_p - 1.96 * se_p:.3f}, {b_p + 1.96 * se_p:.3f}]   ({np.exp(b_p) - 1:+.1%})")
print(f"(reminder of the calculation by hand: {did_log:.3f})")
```
<!--output-->
```text
TWFE (log): effect = 0.138  standard error = 0.032  95% CI = [0.076, 0.200]   (+14.8%)
Poisson   : effect = 0.131  standard error = 0.028  95% CI = [0.076, 0.186]   (+14.0%)
(reminder of the calculation by hand: 0.138)
```

**Step 4: the event study**, with one coefficient per month relative to the launch (reference: the month before).

```python
def event_study(df, ref=-1):
    """Month-by-month coefficient (treated vs controls), relative to the launch month (t = 18); reference: k = -1."""
    d = df.copy()
    d["rel"] = d["t"] - 18
    terms = []
    for k in sorted(d["rel"].unique()):
        if k == ref:
            continue
        name = f"ev_{'m' if k < 0 else 'p'}{abs(k)}"
        d[name] = ((d["treated_group"] == 1) & (d["rel"] == k)).astype(int)
        terms.append((k, name))
    formula = "np.log(orders) ~ " + " + ".join(n for _, n in terms) + " + C(city) + C(t)"
    m = smf.ols(formula, d).fit(cov_type="cluster", cov_kwds={"groups": d["cid"]})
    return pd.DataFrame({"k": [k for k, _ in terms], "coef": [m.params[n] for _, n in terms],
                         "se": [m.bse[n] for _, n in terms]})

es = event_study(p)
before = es[es["k"] < 0]
after = es[es["k"] >= 0]
print(f"before the launch: average coefficient = {before['coef'].mean():+.3f}; largest deviation in absolute value = {before['coef'].abs().max():.3f}")
print(f"number of 'before' months whose 95% CI excludes 0: {int(((before['coef'].abs() - 1.96 * before['se']) > 0).sum())} out of {len(before)}")
print(f"after the launch: average coefficient = {after['coef'].mean():+.3f}   (true effect: 0.150)")
```
<!--output-->
```text
before the launch: average coefficient = +0.054; largest deviation in absolute value = 0.188
number of 'before' months whose 95% CI excludes 0: 0 out of 17
after the launch: average coefficient = +0.189   (true effect: 0.150)
```

**Step 5: when the trends are not parallel.** The large cities grow 1% faster per month, campaign aside. We look at the estimate, the placebo, then the group trend remedy.

```python
q = city_panel(trend_diff=0.01)
q["cid"] = pd.factorize(q["city"])[0]

b_q, se_q = twfe(q)
print(f"Effect estimated by DiD with NON-parallel trends: {b_q:.3f}  (standard error {se_q:.3f})   | true effect: 0.150")
es_q = event_study(q)
before_q = es_q[es_q["k"] < 0]
print(f"'before' months whose 95% CI excludes 0: {int(((before_q['coef'].abs() - 1.96 * before_q['se']) > 0).sum())} out of {len(before_q)}")
```
<!--output-->
```text
Effect estimated by DiD with NON-parallel trends: 0.315  (standard error 0.031)   | true effect: 0.150
'before' months whose 95% CI excludes 0: 2 out of 17
```

```python
for name, df in [("parallel trends", p), ("non-parallel trends", q)]:
    b_pl, se_pl = twfe(df, start=9, end=18)
    print(f"placebo ({name}): 'fictitious' effect = {b_pl:+.3f}  (standard error {se_pl:.3f}, ratio {b_pl / se_pl:+.1f})")
```
<!--output-->
```text
placebo (parallel trends): 'fictitious' effect = -0.062  (standard error 0.038, ratio -1.6)
placebo (non-parallel trends): 'fictitious' effect = +0.097  (standard error 0.042, ratio +2.3)
```

```python
b_t, se_t = twfe(q, group_trend=True)
print(f"with a linear trend specific to the treated group: effect = {b_t:.3f}  (standard error {se_t:.3f})   | true: 0.150")
b_t2, se_t2 = twfe(p, group_trend=True)
print(f"(the same model on the original data, where it was not needed: effect = {b_t2:.3f}, standard error {se_t2:.3f})")
```
<!--output-->
```text
with a linear trend specific to the treated group: effect = 0.185  (standard error 0.063)   | true: 0.150
(the same model on the original data, where it was not needed: effect = 0.181, standard error 0.062)
```

**Reading the results.** The DiD in logarithms is 0.138 (+14.8%; truth: 0.15, or +16.2%). With non-parallel trends, the estimate rises to 0.315, about double the truth, while its standard error stays at 0.031: it is the event study (2 "before" months out of 17 already significant) and the placebo (ratio +2.3) that raise the alarm.

### Application 7.9 — The instrumental variable: Wald, 2SLS, compliers, weak instrument (section 7.4)

**Goal.** Estimate the effect of "following the shop's account" on spend despite an unobserved confounder (passion), with a reminder sent at random as the instrument: first stage, Wald estimator, two-stage least squares, effect for the compliers, weak instrument and violated exclusion.

**Step 1: the data and the naive comparison** (`ch07-iv.csv`, simulator `iv` of `build/sim_ch07.py`).

```python
from statsmodels.sandbox.regression.gmm import IV2SLS

d = pd.read_csv("data/ch07-iv.csv")
print("the simulator reproduces the file exactly:", d.equals(iv()))
print(d.head(5).to_string(index=False))
print(f"\n{len(d)} customers; {d['follows_account'].mean():.1%} follow the account; {d['reminder'].mean():.1%} received the reminder")
print(d.groupby("follows_account")["spend"].agg(["count", "mean"]).round(1).rename(index={0: "does not follow", 1: "follows"}))
```
<!--output-->
```text
the simulator reproduces the file exactly: True
 customer_id  age  reminder  follows_account  spend
           1   39         1                1   5.76
           2   40         0                0 124.21
           3   37         1                1 142.74
           4   35         0                1  69.39
           5   58         1                1  51.32

5000 customers; 62.3% follow the account; 48.8% received the reminder
                 count   mean
follows_account              
does not follow   1886   68.7
follows           3114  109.8
```

```python
ols = smf.ols("spend ~ follows_account + age", d).fit(cov_type="HC1")
b_ols, se_ols = ols.params["follows_account"], ols.bse["follows_account"]
print(f"OLS: effect of following the account = ${b_ols:.1f}  (standard error {se_ols:.1f}, 95% CI: [{b_ols - 1.96 * se_ols:.1f}, {b_ols + 1.96 * se_ols:.1f}])")
```
<!--output-->
```text
OLS: effect of following the account = $41.9  (standard error 1.4, 95% CI: [39.1, 44.7])
```

**Step 2: the instrument, with its independence (balance) and its relevance (first stage, F statistic).**

```python
print("average age with reminder:", round(d.loc[d.reminder == 1, "age"].mean(), 2), "| without reminder:", round(d.loc[d.reminder == 0, "age"].mean(), 2))
print(f"SMD of age: {(d.loc[d.reminder == 1, 'age'].mean() - d.loc[d.reminder == 0, 'age'].mean()) / np.sqrt((d.loc[d.reminder == 1, 'age'].var() + d.loc[d.reminder == 0, 'age'].var()) / 2):+.3f}")
```
<!--output-->
```text
average age with reminder: 36.47 | without reminder: 36.38
SMD of age: +0.008
```

```python
stage1 = smf.ols("follows_account ~ reminder + age", d).fit(cov_type="HC1")
print("share of customers who follow the account, without reminder:", round(d.loc[d.reminder == 0, "follows_account"].mean(), 3),
      "| with reminder:", round(d.loc[d.reminder == 1, "follows_account"].mean(), 3))
print(f"first stage: effect of the reminder on the probability of following = {stage1.params['reminder']:.3f}  (standard error {stage1.bse['reminder']:.3f})")
print(f"F statistic of the instrument: {stage1.tvalues['reminder'] ** 2:.0f}")
```
<!--output-->
```text
share of customers who follow the account, without reminder: 0.441 | with reminder: 0.813
first stage: effect of the reminder on the probability of following = 0.372  (standard error 0.013)
F statistic of the instrument: 874
```

**Step 3: the Wald estimator**, the ratio of two differences in means.

```python
means = d.groupby("reminder")[["follows_account", "spend"]].mean().round(3)
means.index = ["without reminder", "with reminder"]
print(means)
pi_hat = means.loc["with reminder", "follows_account"] - means.loc["without reminder", "follows_account"]
rho_hat = means.loc["with reminder", "spend"] - means.loc["without reminder", "spend"]
print(f"\nfirst stage   pi  = {pi_hat:.3f}")
print(f"reduced form  rho = ${rho_hat:.2f}")
print(f"Wald estimator  rho / pi = ${rho_hat / pi_hat:.1f}")
```
<!--output-->
```text
                  follows_account   spend
without reminder            0.441  90.020
with reminder               0.813  98.825

first stage   pi  = 0.372
reduced form  rho = $8.81
Wald estimator  rho / pi = $23.7
```

**Step 4: two-stage least squares**, written three times (two regressions, matrix formula, IV estimator), then the right standard errors and the check against `statsmodels`.

```python
n = len(d)
y = d["spend"].to_numpy()
X = np.column_stack([np.ones(n), d["follows_account"], d["age"]]).astype(float)       # regressors, including the treatment
Z = np.column_stack([np.ones(n), d["reminder"], d["age"]]).astype(float)               # instruments + exogenous covariates

# Stage 1: treatment explained by the instrument
pi = np.linalg.lstsq(Z, X[:, 1], rcond=None)[0]
T_hat = Z @ pi
X_hat = X.copy()
X_hat[:, 1] = T_hat
# Stage 2: regression of Y on the "predicted" treatment
beta = np.linalg.lstsq(X_hat, y, rcond=None)[0]

# Same result with the matrix formula (X' Pz X)^-1 X' Pz y
PzX = Z @ np.linalg.solve(Z.T @ Z, Z.T @ X)
beta_matrix = np.linalg.solve(PzX.T @ X, PzX.T @ y)
# "Just identified" case (one instrument for one treatment): (Z' X)^-1 Z' y
beta_iv = np.linalg.solve(Z.T @ X, Z.T @ y)
print("2SLS in two regressions    :", beta.round(3))
print("2SLS, matrix formula       :", beta_matrix.round(3))
print("IV estimator (Z'X)^-1 Z'y  :", beta_iv.round(3))
```
<!--output-->
```text
2SLS in two regressions    : [107.609  23.839  -0.773]
2SLS, matrix formula       : [107.609  23.839  -0.773]
IV estimator (Z'X)^-1 Z'y  : [107.609  23.839  -0.773]
```

```python
k = X.shape[1]
sigma2_correct = np.sum((y - X @ beta) ** 2) / (n - k)               # residuals with the REAL treatment
sigma2_naive = np.sum((y - X_hat @ beta) ** 2) / (n - k)             # residuals with the "predicted" treatment (wrong)
var = np.linalg.inv(X_hat.T @ X_hat)
se_correct = np.sqrt(sigma2_correct * var[1, 1])
se_naive = np.sqrt(sigma2_naive * var[1, 1])
print(f"effect of following (2SLS): ${beta[1]:.2f}")
print(f"correct standard error: {se_correct:.2f}   | 'naive' standard error from the second regression: {se_naive:.2f}")

# Check against the statsmodels implementation
res = IV2SLS(y, X, Z).fit()
print(f"statsmodels IV2SLS: coefficient = {res.params[1]:.2f}  standard error = {res.bse[1]:.2f}")
print(f"95% CI: [{beta[1] - 1.96 * se_correct:.1f}, {beta[1] + 1.96 * se_correct:.1f}]")
```
<!--output-->
```text
effect of following (2SLS): $23.84
correct standard error: 3.80   | 'naive' standard error from the second regression: 4.03
statsmodels IV2SLS: coefficient = 23.84  standard error = 3.80
95% CI: [16.4, 31.3]
```

**Step 5: what we really estimate, the effect for the compliers.**

```python
rng = np.random.default_rng(74)
n = 400_000
u = rng.normal(size=n)                                        # passion
z = rng.integers(0, 2, n)                                     # random reminder
v = rng.logistic(size=n)                                      # same individual "noise" in both worlds
d0 = (-0.3 + 0.8 * u + v > 0).astype(int)                     # would they follow WITHOUT a reminder?
d1 = (-0.3 + 2.0 + 0.8 * u + v > 0).astype(int)               # would they follow WITH a reminder?
tau = 25 + 20 * u                                             # individual effect: stronger among the passionate
T = np.where(z == 1, d1, d0)
Y = 80 + tau * T + 30 * u + rng.normal(0, 40, n)

compliers = (d0 == 0) & (d1 == 1)
print(f"always-takers: {(d0 == 1).mean():.1%} | never-takers: {(d1 == 0).mean():.1%} | compliers: {compliers.mean():.1%}")
print(f"average effect over all customers (ATE)     : ${tau.mean():.2f}")
print(f"average effect on the compliers (true LATE) : ${tau[compliers].mean():.2f}")
print(f"Wald estimator                              : ${(Y[z == 1].mean() - Y[z == 0].mean()) / (T[z == 1].mean() - T[z == 0].mean()):.2f}")
print(f"average passion: compliers {u[compliers].mean():+.2f}, always-takers {u[d0 == 1].mean():+.2f}, never-takers {u[d1 == 0].mean():+.2f}")
```
<!--output-->
```text
always-takers: 43.4% | never-takers: 18.1% | compliers: 38.4%
average effect over all customers (ATE)     : $24.99
average effect on the compliers (true LATE) : $21.64
Wald estimator                              : $21.75
average passion: compliers -0.17, always-takers +0.40, never-takers -0.60
```

**Step 6: weak instrument, then violated exclusion.**

```python
dw = iv(strength=0.25)
st1 = smf.ols("follows_account ~ reminder + age", dw).fit(cov_type="HC1")
Xw = np.column_stack([np.ones(len(dw)), dw["follows_account"], dw["age"]]).astype(float)
Zw = np.column_stack([np.ones(len(dw)), dw["reminder"], dw["age"]]).astype(float)
rw = IV2SLS(dw["spend"].to_numpy(), Xw, Zw).fit()
print(f"share of followers without reminder: {dw.loc[dw.reminder == 0, 'follows_account'].mean():.3f}   with reminder: {dw.loc[dw.reminder == 1, 'follows_account'].mean():.3f}")
print(f"F statistic of the instrument: {st1.tvalues['reminder'] ** 2:.1f}")
print(f"IV: effect = ${rw.params[1]:.1f}   standard error = {rw.bse[1]:.1f}   95% CI: [{rw.params[1] - 1.96 * rw.bse[1]:.0f}, {rw.params[1] + 1.96 * rw.bse[1]:.0f}]")
```
<!--output-->
```text
share of followers without reminder: 0.441   with reminder: 0.484
F statistic of the instrument: 9.2
IV: effect = $14.9   standard error = 33.8   95% CI: [-51, 81]
```

```python
def simple_iv_estimate(df):
    """IV (Wald) estimator and its robust standard error, without covariates. Returns (estimate, standard error, F statistic)."""
    zc = df["reminder"].to_numpy(float) - df["reminder"].mean()
    xc = df["follows_account"].to_numpy(float) - df["follows_account"].mean()
    yc = df["spend"].to_numpy(float) - df["spend"].mean()
    b = (zc @ yc) / (zc @ xc)
    e = yc - b * xc
    se = np.sqrt(np.sum(zc ** 2 * e ** 2)) / abs(zc @ xc)
    r = np.corrcoef(zc, xc)[0, 1]
    F = r ** 2 * (len(df) - 2) / (1 - r ** 2)
    return b, se, F

cases = [("strong (strength 2.0, n = 5000)", 5000, 2.0), ("medium (strength 0.25, n = 5000)", 5000, 0.25), ("weak (strength 0.25, n = 1000)", 1000, 0.25)]
results = {}
for name, n_mc, strength in cases:
    est = np.array([simple_iv_estimate(iv(n=n_mc, seed=10_000 + k, strength=strength)) for k in range(500)])
    coverage = np.mean(np.abs(est[:, 0] - 25) <= 1.96 * est[:, 1])
    results[name] = est[:, 0]
    q5, q25, q50, q75, q95 = np.percentile(est[:, 0], [5, 25, 50, 75, 95])
    print(f"{name:32s} median F {np.median(est[:, 2]):6.1f} | median estimate {q50:5.1f}, 5%-95%: [{q5:7.1f}, {q95:6.1f}] | the CI contains 25 in {coverage:.0%} of cases")
```
<!--output-->
```text
strong (strength 2.0, n = 5000)  median F  936.7 | median estimate  25.1, 5%-95%: [   19.3,   31.1] | the CI contains 25 in 97% of cases
medium (strength 0.25, n = 5000) median F   14.7 | median estimate  25.5, 5%-95%: [  -24.7,   67.5] | the CI contains 25 in 98% of cases
weak (strength 0.25, n = 1000)   median F    3.0 | median estimate  30.8, 5%-95%: [ -185.0,  159.1] | the CI contains 25 in 99% of cases
```

```python
dv = iv()
dv["spend"] = dv["spend"] + 15 * dv["reminder"]                  # direct effect of the reminder on spend: violates exclusion
Xv = np.column_stack([np.ones(len(dv)), dv["follows_account"], dv["age"]]).astype(float)
Zv = np.column_stack([np.ones(len(dv)), dv["reminder"], dv["age"]]).astype(float)
rv = IV2SLS(dv["spend"].to_numpy(), Xv, Zv).fit()
print(f"IV with exclusion violated: effect = ${rv.params[1]:.1f}  (standard error {rv.bse[1]:.1f}, 95% CI: [{rv.params[1] - 1.96 * rv.bse[1]:.0f}, {rv.params[1] + 1.96 * rv.bse[1]:.0f}])   | truth: 25")
print(f"theoretical bias: direct effect / first stage = 15 / {pi_hat:.3f} = ${15 / pi_hat:.1f}")
```
<!--output-->
```text
IV with exclusion violated: effect = $64.2  (standard error 3.8, 95% CI: [57, 72])   | truth: 25
theoretical bias: direct effect / first stage = 15 / 0.372 = $40.3
```

**Reading the results.** Ordinary regression gives \$41.9 (biased by passion); Wald and 2SLS give \$23.7 and \$23.8 (truth: \$25) with a standard error of \$3.8 against \$1.4. With a weak instrument (F = 9.2), the interval goes from −\$51 to +\$81; if the reminder contained a discount voucher (violated exclusion), the estimate would rise to \$64.2 for a truth of \$25.

> **Going further.** Vary `strength` in `iv(strength=...)` and plot the width of the interval against the F statistic.

## Exercises

> 🧭 Try **by hand** first, then check with code, and only then read the solution. ⭐ = direct application, ⭐⭐ = requires combining two ideas, ⭐⭐⭐ = proof or critical analysis. The solutions follow all the exercises.

```python
customers = pd.read_csv("data/customers.csv")
panel = pd.read_csv("data/ch07-city-panel.csv")
panel["cid"] = pd.factorize(panel["city"])[0]
print(customers.shape, panel.shape)
```
<!--output-->
```text
(2000, 12) (480, 7)
```

### Exercise 7.1 ⭐ — Potential outcomes (section 7.1.2)

Six customers have the following potential amounts (in dollars): A ($Y(0)=60$, $Y(1)=75$), B (40, 50), C (100, 105), D (80, 100), E (30, 40), F (90, 95). The first three received the offer, the last three did not. (a) Compute the ATE, the ATT and the ATU by hand. (b) What is the naive difference between the observed means? (c) Decompose it into ATT plus selection bias.

### Exercise 7.2 ⭐ — Subgroups (section 7.1.4)

In the `customers.csv` experiment, compute the effect of the offer on repurchase (`repurchase_12m`) **in each acquisition channel**, with a 95% confidence interval. The owner remarks: "the offer works almost five times better on Social than on the website". (a) Test this difference. (b) What should you answer her?

### Exercise 7.3 ⭐ — Simpson (section 7.1.6)

An e-mail campaign was sent to customers in town (1,000 customers, of whom 600 received it) and in the country (1,000 customers, of whom 200 received it). In town, the repurchase rate is 50% among recipients and 40% among the others; in the country, 30% among recipients and 20% among the others. (a) Compute the overall repurchase rate among recipients and among non-recipients. (b) What does the overall difference say? What does the difference by area say? (c) Which one should you believe if the area is a common cause of the decision to send and of repurchase? And if the area were a consequence of the e-mail?

### Exercise 7.4 ⭐⭐ — Choosing the adjustment set (sections 7.1.7 to 7.1.9)

We simulate: a confounder $C$; a treatment $T$ that depends on it; a mediator $M$ affected by $T$; an outcome $Y=5T+3M+4C+\varepsilon$; and a common effect $K=T+Y+\varepsilon'$. (a) What is the **total** effect of $T$ on $Y$? (b) Estimate the effect by regression with four adjustment sets: $\varnothing$, $\{C\}$, $\{C,M\}$, $\{C,K\}$. (c) Which one is correct, and what do the others measure?

### Exercise 7.5 ⭐⭐ — Stratifying on the score (section 7.2.4)

Customers have been sorted into three propensity score strata. Stratum A: 400 customers, probability of the offer 0.2, average spend 130 (with the offer) and 100 (without). Stratum B: 400 customers, probability 0.5, averages 150 and 115. Stratum C: 200 customers, probability 0.8, averages 190 and 150. (a) Compute the naive difference. (b) Compute the ATE by weighting the effects by stratum. (c) Recover it by IPW.

### Exercise 7.6 ⭐⭐ — Overlap (section 7.2.2)

Go back to the observational study of 7.2 (`ch07-observational.csv`). (a) Restrict the analysis to the customers whose propensity score lies between 0.1 and 0.9: how many are left? (b) Re-estimate the ATE by IPW on this sample, and compare it with the estimate on all the customers. (c) What quantity are we now estimating?

### Exercise 7.7 ⭐⭐ — DiD by hand (section 7.3.1)

Average revenue per city (in thousands of dollars): treated cities 120 before, 150 after; control cities 80 before, 92 after. (a) Compute the DiD in levels. (b) Compute it in logarithms and interpret it as a percentage. (c) Which of the two parallel trends assumptions is more plausible if revenue moves in percentage terms?

### Exercise 7.8 ⭐⭐ — Inference with few clusters (section 7.3.3)

In the panel, keep only the 12 control cities, and assign **at random** a "fake campaign" to 4 of them from `t = 18` onward: there is **no effect** to find. Repeat 300 times (seed 81) and count how often the DiD with clustered standard errors looks "significant" at 5%. (a) With the normal threshold $|t|>1.96$. (b) With the Student threshold with 11 degrees of freedom. (c) What do you conclude?

### Exercise 7.9 ⭐⭐ — An instrument by hand (section 7.4.3)

In a study, we observe: with the instrument ($Z=1$), 60% of the customers follow the account and average spend is \$52; without it ($Z=0$), 30% follow it and average spend is \$46. (a) Compute the Wald estimator. (b) What proportion of compliers can we estimate, and under which assumption? (c) If the instrument actually had a direct effect of \$1.5 on spend, how far off would the estimate be?

### Exercise 7.10 ⭐⭐⭐ — A proof (section 7.4.3)

Let $Z$ be binary with probability $q=\mathbb P(Z=1)$. (a) Show that

$$\operatorname{Cov}(Z,Y)=q(1-q)\big(\mathbb E[Y\mid Z=1]-\mathbb E[Y\mid Z=0]\big).$$

(b) Deduce that $\operatorname{Cov}(Z,Y)/\operatorname{Cov}(Z,T)$ is equal to the Wald ratio. (c) Check it numerically on `ch07-iv.csv`.

### Exercise 7.11 ⭐⭐⭐ — Mediation (section 7.1.7)

Go back to the simulation of 7.1.7 (randomized offer; mediator "code used"; motivation, which influences both the use of the code and spend). This time, **suppose that motivation is observed**. (a) Estimate the direct effect of the offer by adjusting for the code **and** motivation. (b) Deduce the indirect effect (through the code), and compare it with the true value $30\times\mathbb P(\text{code}\mid\text{offer})$. (c) Why does adjusting for the mediator work here and not in 7.1.7?

### Exercise 7.12 ⭐⭐⭐ — Critique of a study (section 7.4.7)

A colleague wants to estimate the effect of "visiting the shop" (treatment) on annual spend (outcome). As an instrument, they propose the **distance** between the customer's home and the shop. Discuss each of the three conditions for an instrument, propose a check or an adjustment for each, and say what we would be estimating if the instrument were valid.

## Solutions

### Solution 7.1

(a) Individual effects: A $+15$, B $+10$, C $+5$, D $+20$, E $+10$, F $+5$. ATT $=(15+10+5)/3=10$; ATU $=(20+10+5)/3=11.67$; ATE $=65/6=10.83$.

(b) Observed: treated (the $Y(1)$ of the first three) $75$, $50$ and $105$, mean $76.67$; untreated (the $Y(0)$ of the last three) $80$, $30$ and $90$, mean $66.67$; naive difference $=10$.

(c) $\mathbb E[Y(0)\mid T=1]=(60+40+100)/3=66.67$ and $\mathbb E[Y(0)\mid T=0]=66.67$: the selection bias is **zero** (by chance in this small example), so the naive difference equals the ATT (10). Let us check:

```python
ex1 = pd.DataFrame({"customer": ["A", "B", "C", "D", "E", "F"],
                    "y0": [60, 40, 100, 80, 30, 90], "y1": [75, 50, 105, 100, 40, 95], "offer": [1, 1, 1, 0, 0, 0]})
ex1["effect"] = ex1["y1"] - ex1["y0"]
obs = np.where(ex1.offer == 1, ex1.y1, ex1.y0)
print(f"ATE = {ex1.effect.mean():.2f}  ATT = {ex1.effect[ex1.offer == 1].mean():.2f}  ATU = {ex1.effect[ex1.offer == 0].mean():.2f}")
print(f"naive difference = {obs[ex1.offer == 1].mean() - obs[ex1.offer == 0].mean():.2f}")
print(f"selection bias = {ex1.y0[ex1.offer == 1].mean() - ex1.y0[ex1.offer == 0].mean():.2f}")
```
<!--output-->
```text
ATE = 10.83  ATT = 10.00  ATU = 11.67
naive difference = 10.00
selection bias = 0.00
```

The moral: a selection bias of **zero** is not impossible, but we can never know it without knowing the $Y(0)$ of the treated; the naive difference is therefore reliable only if we have a reason to believe that the selection is ignorable.

### Solution 7.2

(a) In each channel, the difference in proportions and its Wald interval:

```python
rows = []
for channel, g in customers.groupby("acquisition_channel"):
    t, u = g[g.welcome_offer == 1]["repurchase_12m"], g[g.welcome_offer == 0]["repurchase_12m"]
    diff = t.mean() - u.mean()
    se = np.sqrt(t.var() / len(t) + u.var() / len(u))
    rows.append({"channel": channel, "customers": len(g), "effect": diff, "CI95 low": diff - 1.96 * se, "CI95 high": diff + 1.96 * se})
print(pd.DataFrame(rows).round(3).to_string(index=False))

full = smf.logit("repurchase_12m ~ welcome_offer * C(acquisition_channel)", customers).fit(disp=0)
reduced = smf.logit("repurchase_12m ~ welcome_offer + C(acquisition_channel)", customers).fit(disp=0)
lr = 2 * (full.llf - reduced.llf)
print(f"\ntest of the offer x channel interaction (likelihood ratio, 2 df): p = {stats.chi2.sf(lr, 2):.4f}")
```
<!--output-->
```text
channel  customers  effect  CI95 low  CI95 high
   Shop        504   0.116     0.029      0.202
 Social        816   0.196     0.129      0.263
Website        680   0.042    -0.033      0.117

test of the offer x channel interaction (likelihood ratio, 2 df): p = 0.0105
```

The effect is $+19.6$ points on Social against $+4.2$ on the website, with wide intervals; the interaction test (likelihood ratio, chapter 2) gives $p\approx0.01$.

(b) What should you answer? **Caution.** This subgroup analysis is *exploratory*: if the owner had looked at five different breakdowns (channel, city, age, signup year…), the Bonferroni threshold would be $0.05/5=0.01$, which $p=0.0105$ does not pass (Volume I, section 3.5.5). And the experiment was **not sized** to detect differences between subgroups (each channel has only a few hundred customers per arm).

**The truth, revealed**: in the simulator, the effect of the offer is **the same** in the three channels (12.3 to 12.4 points, as you can check with the same integration as in 7.1.4); the observed gap is only a sampling fluctuation, of the kind that happens about one time in a hundred. The right answer: "it is a lead, not a conclusion; we can **confirm** it with a new experiment designed for that".

### Solution 7.3

(a) Recipients: $600\times0.5+200\times0.3=300+60=360$ repurchases out of $800$, or $45\%$. Non-recipients: $400\times0.4+800\times0.2=160+160=320$ repurchases out of $1{,}200$, or $26.7\%$.

(b) Overall, the e-mail is associated with **+18.3 points**; by area, with **+10 points** in each area. The overall gap **overstates** the effect, because the recipients are mostly town dwellers, who buy again more often anyway (here the direction is the opposite of the paradox in 7.1.6, but the mechanism is the same).

(c) If the area is a common cause of the sending and of repurchase, we must **adjust**: the standardized effect is $0.5\times10+0.5\times10=10$ points. If the area were a **consequence** of the e-mail (the e-mail would be pushing customers to move to town!), adjusting for it would be a mistake: the overall difference would become the total effect.

```python
ex3 = pd.DataFrame({"area": ["town", "town", "country", "country"], "mail": [1, 0, 1, 0],
                    "n": [600, 400, 200, 800], "rate": [0.5, 0.4, 0.3, 0.2]})
ex3["repurchases"] = ex3["n"] * ex3["rate"]
overall = ex3.groupby("mail")[["n", "repurchases"]].sum()
print("overall rate:", (overall.repurchases / overall.n).round(3).to_dict())
by_area = ex3.pivot(index="area", columns="mail", values="rate")
weights = ex3.groupby("area")["n"].sum() / ex3["n"].sum()
print("effect by area:", (by_area[1] - by_area[0]).round(2).to_dict(), "| weights:", weights.round(2).to_dict())
print("standardized effect:", round(((by_area[1] - by_area[0]) * weights).sum(), 3))
```
<!--output-->
```text
overall rate: {0: 0.267, 1: 0.45}
effect by area: {'country': 0.1, 'town': 0.1} | weights: {'country': 0.5, 'town': 0.5}
standardized effect: 0.1
```

### Solution 7.4

(a) $T$ acts directly (5) and through $M$ (which is $2T$ on average, and has a weight of 3 in $Y$): total effect $=5+3\times2=11$. (b) and (c):

```python
rng = np.random.default_rng(401)
n = 50_000
conf = rng.normal(size=n)                                      # confounder (named "conf" so as not to hide patsy's C())
T = (conf + rng.normal(size=n) > 0).astype(int)
M = 2 * T + rng.normal(size=n)
Y = 5 * T + 3 * M + 4 * conf + rng.normal(size=n)
K = T + Y + rng.normal(size=n)
df4 = pd.DataFrame({"Y": Y, "T": T, "M": M, "conf": conf, "K": K})
for name, f in [("∅", "Y ~ T"), ("{C}", "Y ~ T + conf"), ("{C, M}", "Y ~ T + conf + M"), ("{C, K}", "Y ~ T + conf + K")]:
    print(f"set {name:7s}: estimated effect of T = {smf.ols(f, df4).fit().params['T']:.2f}")
```
<!--output-->
```text
set ∅      : estimated effect of T = 15.50
set {C}    : estimated effect of T = 11.00
set {C, M} : estimated effect of T = 5.01
set {C, K} : estimated effect of T = 0.08
```

Only $\{C\}$ gives the **total** effect (11). Without adjustment, the **confounding** remains (15.5: $C$ pushes both $T$ and $Y$); with $\{C,M\}$, we remove the path through the mediator and measure the **direct** effect (5), which may be what we want but does not answer the question "what does $T$ do?"; with $\{C,K\}$, we condition on a common effect: the estimate collapses toward 0, **creating a bias**, even though $K$ looks like a "useful" covariate.

### Solution 7.5

(a) Number of treated per stratum: $0.2\times400=80$, $0.5\times400=200$, $0.8\times200=160$ (total 440); of controls: $320$, $200$, $40$ (total 560). Mean of the treated:

$$(80\times130+200\times150+160\times190)/440=160.9;$$

mean of the controls:

$$(320\times100+200\times115+40\times150)/560=108.9;$$

naive difference $=52.0$.

(b) Effects by stratum: $30$, $35$ and $40$; ATE $=(400\times30+400\times35+200\times40)/1000=34.0$.

(c) IPW: weights $1/e$ for the treated, $1/(1-e)$ for the controls. In each stratum, the total weight of the treated is $n$, and so is that of the controls; the pseudo-population therefore has the same composition in both groups. The ATE by IPW coincides with 34.

```python
ex5 = pd.DataFrame({"stratum": ["A", "B", "C"], "n": [400, 400, 200], "e": [0.2, 0.5, 0.8],
                    "m1": [130, 150, 190], "m0": [100, 115, 150]})
ex5["n1"], ex5["n0"] = ex5.n * ex5.e, ex5.n * (1 - ex5.e)
naive = (ex5.n1 * ex5.m1).sum() / ex5.n1.sum() - (ex5.n0 * ex5.m0).sum() / ex5.n0.sum()
ate = ((ex5.m1 - ex5.m0) * ex5.n).sum() / ex5.n.sum()
m1_ipw = (ex5.n1 * ex5.m1 / ex5.e).sum() / (ex5.n1 / ex5.e).sum()
m0_ipw = (ex5.n0 * ex5.m0 / (1 - ex5.e)).sum() / (ex5.n0 / (1 - ex5.e)).sum()
print(f"naive difference = {naive:.1f} | ATE by stratum = {ate:.1f} | ATE by IPW = {m1_ipw - m0_ipw:.1f}")
```
<!--output-->
```text
naive difference = 52.0 | ATE by stratum = 34.0 | ATE by IPW = 34.0
```

### Solution 7.6

(a)-(b) We redo the estimation of the score, then restrict:

```python
obs = pd.read_csv("data/ch07-observational.csv")
truth = pd.read_csv("data/ch07-observational-truth.csv")
d6 = obs.merge(truth, on="customer_id")
d6["ps"] = smf.logit("offer ~ age + C(channel) + engagement", d6).fit(disp=0).predict(d6)
true_ate = (d6.y1 - d6.y0).mean()

def ipw_ate(df):
    w = np.where(df.offer == 1, 1 / df.ps, 1 / (1 - df.ps))
    return (np.average(df.spend[df.offer == 1], weights=w[df.offer == 1])
            - np.average(df.spend[df.offer == 0], weights=w[df.offer == 0]))

restricted = d6[(d6.ps >= 0.1) & (d6.ps <= 0.9)]
true_ate_restricted = (restricted.y1 - restricted.y0).mean()
print(f"customers kept: {len(restricted)} out of {len(d6)} ({len(restricted) / len(d6):.1%})")
print(f"IPW, all customers        : {ipw_ate(d6):.2f}   (true ATE of the population: {true_ate:.2f})")
print(f"IPW, scores in [0.1, 0.9] : {ipw_ate(restricted):.2f}   (true ATE of this subsample: {true_ate_restricted:.2f})")
```
<!--output-->
```text
customers kept: 3778 out of 4000 (94.5%)
IPW, all customers        : 14.36   (true ATE of the population: 15.53)
IPW, scores in [0.1, 0.9] : 14.73   (true ATE of this subsample: 15.59)
```

(c) By restricting, we change the **target population**: we estimate the effect for the customers whose probability of the offer is neither very low nor very high (the "overlap" population), and no longer for everyone. Here, the difference is **tiny**: 94.5% of the customers remain, and the true ATE of the subsample (15.59) is almost that of the population (15.53), because the overlap was already good; the estimate moves from 14.36 to 14.73.

It would be much larger if we had to discard many of the customers: the true ATE of the subsample could then differ noticeably from that of the population, as soon as the effect varies with the score (here, it varies with the channel, and the channel influences the score). In every case, the estimate answers a slightly different question (that of the overlap population), which the report must **state explicitly**.

### Solution 7.7

(a) In levels: $(150-120)-(92-80)=30-12=18$ thousand dollars.

(b) In logarithms:

$$\ln(150/120)-\ln(92/80)=\ln1.25-\ln1.15=0.2231-0.1398=0.0833$$

(the code gives 0.0834, without the intermediate rounding), or a relative effect of about $+8.7\%$ ($e^{0.0833}-1$). The treated cities grew by $25\%$, the controls by $15\%$. Without the campaign, the treated cities would have grown by $15\%$ too, to $138$, which gives an effect of $150-138=12$ thousand, not 18.

(c) If revenue moves in **percentage** terms, parallel trends are plausible **in logarithms**: the effect of 18 thousand in levels overstates the real effect. It assumes that the treated cities, which are bigger, would have grown by $12$ thousand like the small ones, whereas a growth of $15\%$ on 120 is $18$: the "natural" rise of large cities is bigger in levels.

```python
c_b, c_a, t_b, t_a = 80, 92, 120, 150
print(f"DiD in levels: {(t_a - t_b) - (c_a - c_b)} | DiD in logs: {np.log(t_a / t_b) - np.log(c_a / c_b):.4f} (or {np.exp(np.log(t_a / t_b) - np.log(c_a / c_b)) - 1:+.1%})")
print(f"multiplicative counterfactual for the treated cities: {t_b * c_a / c_b:.0f}  -> effect {t_a - t_b * c_a / c_b:.0f}")
```
<!--output-->
```text
DiD in levels: 18 | DiD in logs: 0.0834 (or +8.7%)
multiplicative counterfactual for the treated cities: 138  -> effect 12
```

### Solution 7.8

```python
controls = panel[panel["treated_group"] == 0]
cities = controls["city"].unique()
rng = np.random.default_rng(81)
t_stats = []
for _ in range(300):
    fake = set(rng.choice(cities, 4, replace=False))
    d8 = controls.assign(camp=(controls["city"].isin(fake) & (controls["t"] >= 18)).astype(int))
    m = smf.ols("np.log(orders) ~ camp + C(city) + C(t)", d8).fit(cov_type="cluster", cov_kwds={"groups": d8["cid"]})
    t_stats.append(m.params["camp"] / m.bse["camp"])
t_stats = np.array(t_stats)
print(f"normal threshold 1.96       : {np.mean(np.abs(t_stats) > 1.96):.1%} of 'discoveries'")
print(f"Student threshold (11 df)   : {np.mean(np.abs(t_stats) > stats.t.ppf(0.975, 11)):.1%} of 'discoveries'")
```
<!--output-->
```text
normal threshold 1.96       : 8.0% of 'discoveries'
Student threshold (11 df)   : 4.7% of 'discoveries'
```

(a)-(b) With the normal threshold, the test "discovers" an effect where there is none in about 8% of the simulations instead of the advertised 5%; with the Student threshold with 11 degrees of freedom, the rate falls back to nearly 5% (4.7%).

(c) When the number of clusters (here 12 cities, 4 of them "treated") is small, clustered standard errors are **too optimistic** and the normal threshold is too lenient: we get too many false positives. Remedies: a Student threshold with few degrees of freedom, a cluster bootstrap, or permutation tests (Volume I, section 3.7). The last of these is exactly what we have just done, since the distribution of the "fake" effect is the reference distribution of a permutation test.

### Solution 7.9

(a) $\hat\beta=\dfrac{52-46}{0.60-0.30}=\dfrac{6}{0.3}=20$ dollars.

(b) The share of **compliers** is $\pi=0.60-0.30=30\%$ (under monotonicity): the effect of \$20 is the effect **for these 30%** of customers.

(c) The observed reduced form (6) would contain a direct effect $\gamma_Z=1.5$, which does not go through following the account: only $6-1.5=4.5$ would come from following. The real effect would be $4.5/0.3=15$ dollars, and the estimate of \$20 would be too high by $\gamma_Z/\pi=1.5/0.3=5$ dollars.

```python
pi, rho = 0.60 - 0.30, 52 - 46
print(f"Wald = {rho / pi:.1f} | real effect if the direct effect is 1.5: {(rho - 1.5) / pi:.1f} | bias = {1.5 / pi:.1f}")
```
<!--output-->
```text
Wald = 20.0 | real effect if the direct effect is 1.5: 15.0 | bias = 5.0
```

### Solution 7.10

(a) Since $Z\in\{0,1\}$, we have $\operatorname{Cov}(Z,Y)=\mathbb E[ZY]-\mathbb E[Z]\,\mathbb E[Y]$. Let $\mu_z=\mathbb E[Y\mid Z=z]$. Then $\mathbb E[ZY]=q\,\mu_1$ and $\mathbb E[Y]=q\,\mu_1+(1-q)\,\mu_0$. So

$$\operatorname{Cov}(Z,Y)=q\,\mu_1-q\big(q\mu_1+(1-q)\mu_0\big)=q(1-q)(\mu_1-\mu_0).$$

(b) The same formula holds with $T$ in place of $Y$; in the ratio, the factor $q(1-q)$ **cancels**, and what remains is the Wald ratio:

$$\dfrac{\mathbb E[Y\mid Z=1]-\mathbb E[Y\mid Z=0]}{\mathbb E[T\mid Z=1]-\mathbb E[T\mid Z=0]}.$$

(c) Check:

```python
iv_data = pd.read_csv("data/ch07-iv.csv")
z, tt, yy = iv_data["reminder"].to_numpy(float), iv_data["follows_account"].to_numpy(float), iv_data["spend"].to_numpy()
q = z.mean()
cov_zy, cov_zt = np.cov(z, yy, ddof=0)[0, 1], np.cov(z, tt, ddof=0)[0, 1]
rho = yy[z == 1].mean() - yy[z == 0].mean()
pi = tt[z == 1].mean() - tt[z == 0].mean()
print(f"Cov(Z,Y) = {cov_zy:.4f}  vs  q(1-q) x rho = {q * (1 - q) * rho:.4f}")
print(f"Cov(Z,Y)/Cov(Z,T) = {cov_zy / cov_zt:.4f}  |  Wald ratio rho/pi = {rho / pi:.4f}")
```
<!--output-->
```text
Cov(Z,Y) = 2.2000  vs  q(1-q) x rho = 2.2000
Cov(Z,Y)/Cov(Z,T) = 23.6563  |  Wald ratio rho/pi = 23.6563
```

### Solution 7.11

(a)-(b) We reuse the simulation of 7.1.7 (same seed), but with motivation in the regression:

```python
rng = np.random.default_rng(71)
n = 100_000
motivation = rng.normal(size=n)
offer = rng.integers(0, 2, n)
code_if_offer = rng.random(n) < 1 / (1 + np.exp(-(0.4 + 0.9 * motivation)))
code = offer * code_if_offer
spend = 100 + 8 * offer + 30 * code + 20 * motivation + rng.normal(0, 25, n)
d11 = pd.DataFrame({"spend": spend, "offer": offer, "code": code, "motivation": motivation})

total = smf.ols("spend ~ offer", d11).fit().params["offer"]
direct = smf.ols("spend ~ offer + code + motivation", d11).fit().params["offer"]
print(f"estimated total effect (offer alone)                : {total:.2f}")
print(f"estimated direct effect (offer + code + motivation) : {direct:.2f}   (true: 8)")
print(f"indirect effect = total - direct = {total - direct:.2f}   (true: 30 x {code_if_offer.mean():.2f} = {30 * code_if_offer.mean():.2f})")
```
<!--output-->
```text
estimated total effect (offer alone)                : 25.62
estimated direct effect (offer + code + motivation) : 8.27   (true: 8)
indirect effect = total - direct = 17.35   (true: 30 x 0.58 = 17.47)
```

(c) In 7.1.7, motivation was **hidden**: conditioning on the mediator opened a biased path,

$$\text{offer}\to\text{code}\leftarrow\text{motivation}\to\text{spend}$$

(the code is a common effect of the offer and of motivation). When motivation is **observed and included**, this path is blocked, and the offer coefficient becomes the **direct** effect again. The moral: mediation analysis requires controlling for **all** the confounders between the mediator and the outcome. This is an extra assumption, more demanding than for the total effect (which needs none of this kind in a randomized experiment).

### Solution 7.12

There is no code here: this is a critical analysis.

*Relevance*: distance must really influence visits (plausible: the farther away people live, the less they come); we **check** it with the first stage and its $F$ statistic.

*Independence*: customers **choose** where to live, and this choice depends on income, lifestyle and age: distance is not drawn at random. Well-off town dwellers may live near the center, where the shop is, and spend more for that reason: the instrument is correlated with a confounder. We can reduce the problem by **adjusting** for the observed socio-economic variables and for the city, but never completely.

*Exclusion*: distance must affect spend **only** through visits to the shop; yet it can affect spend in other ways (a customer who lives far away buys more online, or makes bigger purchases per trip). We can look for **plausibility checks** (the effect of distance on online spend should be zero among those who never visit the shop) without being able to prove exclusion.

*What we would estimate if the instrument were valid*: the average effect of visiting the shop for the **compliers**, that is, the customers whose visits **depend** on distance (those who would come if they lived nearby and would not if they lived far away): not for the regulars, nor for those who would never come. For a continuous variable such as distance, the interpretation is a weighted average of such effects, harder to put into words.


---

# Chapter 8: Design of Experiments — exercises and applications

> 🧭 This workbook chapter goes with chapter 8 of the book (**➕ Design of Experiments**, entirely optional). It contains eleven **guided applications**, with the full code of the simulations and analyses that the book only summarizes, then thirteen **solved exercises**. You should have read the corresponding sections first. The data are those of the book: simulated files `data/ch08-*.csv` (fixed seeds, script `build/data_ch08.py`), for which we know the truth. Applications 8.2 and 8.3 follow on from each other (run them in order); the others are independent.

Common setup: the libraries used throughout the chapter.

```python
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.formula.api as smf
from statsmodels.formula.api import ols
from statsmodels.stats.anova import anova_lm
```

## Applications

### Application 8.1 — Randomize, replicate, compare with a "one factor at a time" design

*Section 8.1 of the book.* Three of the book's results are simulations: naive versus random assignment, pseudoreplication, and the comparison of a "one factor at a time" (OFAT) design with a factorial design. Redo them, then change the parameters (standard deviation of the noise, number of days) to see how the conclusions move.

**Step 1: naive versus random assignment.** Two displays A and B are *equivalent*; the days from Friday to Sunday sell \$60 more. The naive version puts A from Monday to Thursday and B from Friday to Sunday; the random version draws 14 days for A and 14 for B.

```python
import numpy as np
from scipy import stats

rng = np.random.default_rng(81)
days = np.arange(28)                       # 4 weeks; day 0 is a Monday
weekday = days % 7                         # 0 = Monday ... 6 = Sunday
day_effect = np.where(weekday >= 4, 60, 0)         # Friday, Saturday, Sunday: +$60

naive_A = weekday <= 3                     # A: Monday-Thursday (16 days); B: Friday-Sunday (12 days)
diffs = {"naive": [], "random": []}
rejections = {"naive": 0, "random": 0}
n_sim = 2000
for _ in range(n_sim):
    y = 200 + day_effect + rng.normal(0, 25, 28)     # NO effect of the display: A = B
    lab_A = {"naive": naive_A, "random": rng.permutation(np.r_[np.ones(14, bool), np.zeros(14, bool)])}
    for name, A in lab_A.items():
        diffs[name].append(y[~A].mean() - y[A].mean())
        rejections[name] += stats.ttest_ind(y[~A], y[A], equal_var=False).pvalue < 0.05

for name in diffs:
    e = np.array(diffs[name])
    print(f"{name:6s} assignment: mean difference B - A = ${e.mean():5.1f}; std dev = {e.std():5.1f}; "
          f"'significant effect' in {100 * rejections[name] / n_sim:5.1f}% of experiments")
```
<!--output-->
```text
naive  assignment: mean difference B - A = $ 60.3; std dev =   9.4; 'significant effect' in 100.0% of experiments
random assignment: mean difference B - A = $ -0.1; std dev =  14.8; 'significant effect' in   5.2% of experiments
```

Expect a mean difference B − A of about \$60 with the naive assignment (and a "significant effect" in almost every experiment), and of about 0 with the random draw (a test that is wrong in 5% of cases, as its level promises). Check these orders of magnitude on your output.

**Step 2: pseudoreplication.** Two displays with no difference at all, 5 days each, 40 customers per day, with a random effect specific to each day. We compare the test "200 customers against 200 customers" (wrong: customers of the same day are not independent) with the test "5 days against 5 days" (right).

```python
rng = np.random.default_rng(83)

wrong, right = 0, 0
n_sim = 3000
for _ in range(n_sim):
    day_noise = rng.normal(0, 25, (2, 5))                            # one random effect per (display, day)
    y = 200 + day_noise[:, :, None] + rng.normal(0, 40, (2, 5, 40))   # shape: (display, day, customer)
    # (a) treat the 200 customers of each display as independent: WRONG
    wrong += stats.ttest_ind(y[0].ravel(), y[1].ravel()).pvalue < 0.05
    # (b) summarize each day by its mean: the experimental unit is the day (5 against 5)
    right += stats.ttest_ind(y[0].mean(axis=1), y[1].mean(axis=1)).pvalue < 0.05

print(f"Test on 200 customers against 200 customers: 'effect' found in {100 * wrong / n_sim:.1f}% of cases")
print(f"Test on 5 days against 5 days              : 'effect' found in {100 * right / n_sim:.1f}% of cases")
```
<!--output-->
```text
Test on 200 customers against 200 customers: 'effect' found in 56.9% of cases
Test on 5 days against 5 days              : 'effect' found in 5.1% of cases
```

The first test sees an effect that does not exist in more than half of the cases; the second respects its 5% level. *Going further:* move to 20 days per display. What happens to the power of the right test if you add a true effect of \$20?

**Step 3: one factor at a time versus a factorial design.** The table of the four noise-free means, then the comparison, for the same number of runs, of the variance of the estimated effect of the gift packaging.

```python
import pandas as pd

truth = pd.DataFrame({"regular price": [50, 55], "promo -10%": [62, 60]}, index=["standard", "gift"])
print(truth)

effect_A_regular = truth.loc["gift", "regular price"] - truth.loc["standard", "regular price"]
effect_A_promo = truth.loc["gift", "promo -10%"] - truth.loc["standard", "promo -10%"]
effect_B_standard = truth.loc["standard", "promo -10%"] - truth.loc["standard", "regular price"]
effect_B_gift = truth.loc["gift", "promo -10%"] - truth.loc["gift", "regular price"]
print()
print("effect of the gift packaging at the regular price:", effect_A_regular, "| with the promo      :", effect_A_promo)
print("effect of the promo with standard packaging      :", effect_B_standard, "| with gift packaging:", effect_B_gift)

# "main" effects and interaction (definitions made precise in 8.3)
eff_A = (effect_A_regular + effect_A_promo) / 2
eff_B = (effect_B_standard + effect_B_gift) / 2
eff_AB = (effect_A_promo - effect_A_regular) / 2
print(f"main effect of the gift packaging A = {eff_A}, of the promo B = {eff_B}, interaction AB = {eff_AB}")
```
<!--output-->
```text
          regular price  promo -10%
standard             50          62
gift                 55          60

effect of the gift packaging at the regular price: 5 | with the promo      : -2
effect of the promo with standard packaging      : 12 | with gift packaging: 5
main effect of the gift packaging A = 1.5, of the promo B = 8.5, interaction AB = -3.5
```

```python
rng = np.random.default_rng(84)
sigma, n_sim = 4.0, 100000
mu = {"std_regular": 50, "gift_regular": 55, "std_promo": 62, "gift_promo": 60}

# factorial design: 4 runs, one per cell
y = {k: v + rng.normal(0, sigma, n_sim) for k, v in mu.items()}
A_fact = ((y["gift_regular"] + y["gift_promo"]) - (y["std_regular"] + y["std_promo"])) / 2

# OFAT: 4 runs too (start replicated twice, then A changed, then B changed)
start = (mu["std_regular"] + rng.normal(0, sigma, n_sim) + mu["std_regular"] + rng.normal(0, sigma, n_sim)) / 2
A_ofat = (mu["gift_regular"] + rng.normal(0, sigma, n_sim)) - start

print(f"variance of the estimate of A: factorial = {A_fact.var():.1f}  (theory {sigma**2:.1f})")
print(f"                               OFAT      = {A_ofat.var():.1f}  (theory {1.5 * sigma**2:.1f})")
print(f"mean estimate of A           : factorial = {A_fact.mean():.2f} (true main effect 1.5); "
      f"OFAT = {A_ofat.mean():.2f} (effect of A at the regular price: 5)")
```
<!--output-->
```text
variance of the estimate of A: factorial = 16.1  (theory 16.0)
                               OFAT      = 24.0  (theory 24.0)
mean estimate of A           : factorial = 1.48 (true main effect 1.5); OFAT = 5.01 (effect of A at the regular price: 5)
```

The variance is $\sigma^2=16$ for the factorial design and $1.5\,\sigma^2=24$ for OFAT. Check too that OFAT estimates the effect of the gift packaging *at the regular price* (5), whereas the factorial estimates its *average* effect (1.5).

### Application 8.2 — One-factor ANOVA on the window displays

*Sections 8.2.1 to 8.2.4.* We analyze the experiment on the four window display layouts (48 days drawn at random, 12 per layout): from the decomposition of the variance to the $F$ test, then the link with Student's test and with regression.

**Step 1: the data.**

```python
import numpy as np
import pandas as pd
from scipy import stats

df = pd.read_csv("data/ch08-displays.csv")
print(df.head(6).to_string(index=False))
print()
summary = df.groupby("layout")["sales"].agg(n="count", mean="mean", std_dev="std").round(1)
print(summary.sort_values("mean").to_string())
print("\ngrand mean:", round(df["sales"].mean(), 1))
```
<!--output-->
```text
 day      layout  sales
   1       Color  226.7
   2 Top product  249.3
   3       Theme  259.0
   4 Top product  272.2
   5       Theme  269.0
   6       Theme  243.2

              n   mean  std_dev
layout                         
Classic      12  196.2     38.1
Top product  12  215.4     28.3
Color        12  224.6     40.7
Theme        12  237.0     25.5

grand mean: 218.3
```

**Step 2: the decomposition on an example with nine numbers.** Three layouts, three days each. The sums of squares should be $SS_B=2450$ and $SS_W=600$, and their sum should give back the total variability (3050).

```python
y = np.array([[190, 200, 210], [205, 215, 225], [230, 240, 250]], dtype=float)   # one row per group
k, n = y.shape
grand_mean, group_means = y.mean(), y.mean(axis=1)

SS_between = n * ((group_means - grand_mean) ** 2).sum()
SS_within = ((y - group_means[:, None]) ** 2).sum()
SS_total = ((y - grand_mean) ** 2).sum()
print(f"SS between = {SS_between:.0f}, SS within = {SS_within:.0f}, sum = {SS_between + SS_within:.0f}, SS total = {SS_total:.0f}")

MS_between, MS_within = SS_between / (k - 1), SS_within / (k * n - k)
F = MS_between / MS_within
print(f"F = ({SS_between:.0f}/{k - 1}) / ({SS_within:.0f}/{k * n - k}) = {MS_between:.0f} / {MS_within:.0f} = {F:.2f}")
print(f"p-value = {stats.f.sf(F, k - 1, k * n - k):.4f}   (scipy f_oneway: {stats.f_oneway(*y).pvalue:.4f})")
```
<!--output-->
```text
SS between = 2450, SS within = 600, sum = 3050, SS total = 3050
F = (2450/2) / (600/6) = 1225 / 100 = 12.25
p-value = 0.0076   (scipy f_oneway: 0.0076)
```

**Step 3: the $F$ test on the owner's data**, by hand, then with `statsmodels` and `scipy`. The three calculations should agree: $F=3.10$ with 3 and 44 degrees of freedom, $p=0.036$.

```python
from statsmodels.formula.api import ols
from statsmodels.stats.anova import anova_lm

k, N = df["layout"].nunique(), len(df)
g = df.groupby("layout")["sales"]
grand_mean = df["sales"].mean()
SSB = (g.size() * (g.mean() - grand_mean) ** 2).sum()
SSW = ((df["sales"] - g.transform("mean")) ** 2).sum()
SST = ((df["sales"] - grand_mean) ** 2).sum()
MSB, MSW = SSB / (k - 1), SSW / (N - k)
F = MSB / MSW
print(f"SSB = {SSB:.0f}  SSW = {SSW:.0f}  SST = {SST:.0f}  (SSB + SSW = {SSB + SSW:.0f})")
print(f"MSB = {MSB:.0f}  MSW = {MSW:.0f}  F = {F:.3f}  p = {stats.f.sf(F, k - 1, N - k):.4f}  (df: {k - 1} and {N - k})")
print()
model = ols("sales ~ C(layout)", data=df).fit()
print(anova_lm(model).round(3).to_string())
print("\nscipy f_oneway:", stats.f_oneway(*[x.to_numpy() for _, x in g]))
```
<!--output-->
```text
SSB = 10595  SSW = 50168  SST = 60763  (SSB + SSW = 60763)
MSB = 3532  MSW = 1140  F = 3.097  p = 0.0363  (df: 3 and 44)

             df     sum_sq   mean_sq      F  PR(>F)
C(layout)   3.0  10595.062  3531.687  3.097   0.036
Residual   44.0  50168.171  1140.186    NaN     NaN

scipy f_oneway: F_onewayResult(statistic=np.float64(3.097466867203288), pvalue=np.float64(0.03633773429167083))
```

**Step 4: ANOVA is a Student test, and a regression.**

```python
two = df[df["layout"].isin(["Classic", "Theme"])]
t = stats.ttest_ind(two.loc[two["layout"] == "Theme", "sales"],
                    two.loc[two["layout"] == "Classic", "sales"], equal_var=True)
F2 = stats.f_oneway(*[x["sales"].to_numpy() for _, x in two.groupby("layout")])
print(f"Student: t = {t.statistic:.4f}, t² = {t.statistic ** 2:.4f}, p = {t.pvalue:.5f}")
print(f"ANOVA  : F = {F2.statistic:.4f},              p = {F2.pvalue:.5f}")
```
<!--output-->
```text
Student: t = 3.0796, t² = 9.4837, p = 0.00548
ANOVA  : F = 9.4837,              p = 0.00548
```

```python
print(model.params.round(2).to_string())
print(f"\noverall F of the regression = {model.fvalue:.3f}, p = {model.f_pvalue:.4f}")
print(f"R² = {model.rsquared:.4f}  and  SSB/SST = {SSB / SST:.4f}")
```
<!--output-->
```text
Intercept                   196.25
C(layout)[T.Color]           28.36
C(layout)[T.Theme]           40.72
C(layout)[T.Top product]     19.19

overall F of the regression = 3.097, p = 0.0363
R² = 0.1744  and  SSB/SST = 0.1744
```

With two groups, $F=t^2$. With four, the overall $F$ test of the regression on indicator variables is the ANOVA test, and $R^2=SS_B/SS_T$.

### Application 8.3 — Checking the assumptions, comparing the groups, measuring the effect

*Sections 8.2.5 to 8.2.7.* This application continues the previous one (same variables).

**Step 1: the assumptions.** Normality of the residuals (Shapiro-Wilk), equal variances (Levene, Bartlett), then the two fallback solutions (Welch's ANOVA, Kruskal-Wallis).

```python
residuals = model.resid
groups = [x["sales"].to_numpy() for _, x in df.groupby("layout")]

print("Shapiro-Wilk (normality of the residuals): p =", round(stats.shapiro(residuals).pvalue, 3))
print("Levene/Brown-Forsythe (equal variances)  : p =", round(stats.levene(*groups, center="median").pvalue, 3))
print("Bartlett (equal variances, sensitive to non-normality): p =", round(stats.bartlett(*groups).pvalue, 3))
sd = df.groupby("layout")["sales"].std()
print(f"ratio of largest to smallest standard deviation: {sd.max() / sd.min():.2f}")
```
<!--output-->
```text
Shapiro-Wilk (normality of the residuals): p = 0.521
Levene/Brown-Forsythe (equal variances)  : p = 0.276
Bartlett (equal variances, sensitive to non-normality): p = 0.369
ratio of largest to smallest standard deviation: 1.60
```

```python
from statsmodels.stats.oneway import anova_oneway

welch = anova_oneway(groups, use_var="unequal", welch_correction=True)
print(f"Welch's ANOVA   : F = {welch.statistic:.3f}, p = {welch.pvalue:.4f}")
print(f"Kruskal-Wallis  : H = {stats.kruskal(*groups).statistic:.3f}, p = {stats.kruskal(*groups).pvalue:.4f}")
```
<!--output-->
```text
Welch's ANOVA   : F = 3.259, p = 0.0390
Kruskal-Wallis  : H = 7.009, p = 0.0716
```

The Kruskal-Wallis test ($p=0.072$) is a little less clear-cut than the ANOVA ($p=0.036$): the evidence is borderline, and we should say so.

**Step 2: the pairwise comparisons.** We compute Tukey's threshold by hand, then with the library, and compare with Bonferroni.

```python
from statsmodels.stats.multicomp import pairwise_tukeyhsd

n_per = N // k
q = stats.studentized_range.ppf(0.95, k, N - k)
hsd = q * np.sqrt(MSW / n_per)
print(f"q(0.95; k={k}, df={N - k}) = {q:.3f}  ->  HSD = {q:.3f} x sqrt({MSW:.0f}/{n_per}) = ${hsd:.1f}")
lsd = stats.t.ppf(0.975, N - k) * np.sqrt(2 * MSW / n_per)
print(f"(threshold of an uncorrected Student test, for a single pair: ${lsd:.1f})\n")

means = g.mean()
pairs = [(a, b) for i, a in enumerate(means.index) for b in means.index[i + 1:]]
for a, b in pairs:
    diff = means[b] - means[a]
    print(f"{b:12s} - {a:12s}: difference = {diff:6.1f} $   {'> HSD: significant' if abs(diff) > hsd else '<= HSD'}")

tukey = pairwise_tukeyhsd(df["sales"], df["layout"], alpha=0.05)
tab = pd.DataFrame(tukey._results_table.data[1:], columns=tukey._results_table.data[0])
print()
print(tab.round(3).to_string(index=False))
```
<!--output-->
```text
q(0.95; k=4, df=44) = 3.776  ->  HSD = 3.776 x sqrt(1140/12) = $36.8
(threshold of an uncorrected Student test, for a single pair: $27.8)

Color        - Classic     : difference =   28.4 $   <= HSD
Theme        - Classic     : difference =   40.7 $   > HSD: significant
Top product  - Classic     : difference =   19.2 $   <= HSD
Theme        - Color       : difference =   12.4 $   <= HSD
Top product  - Color       : difference =   -9.2 $   <= HSD
Top product  - Theme       : difference =  -21.5 $   <= HSD

 group1      group2  meandiff  p-adj   lower  upper  reject
Classic       Color    28.358  0.183  -8.448 65.165   False
Classic       Theme    40.725  0.025   3.918 77.532    True
Classic Top product    19.192  0.511 -17.615 55.998   False
  Color       Theme    12.367  0.806 -24.440 49.173   False
  Color Top product    -9.167  0.910 -45.973 27.640   False
  Theme Top product   -21.533  0.410 -58.340 15.273   False
```

```python
raw = {}
for a, b in pairs:
    raw[(a, b)] = stats.ttest_ind(g.get_group(b), g.get_group(a), equal_var=True).pvalue
for (a, b), p in raw.items():
    print(f"{b:12s} - {a:12s}: raw p = {p:.4f}; Bonferroni p (x6) = {min(1, 6 * p):.4f}")
```
<!--output-->
```text
Color        - Classic     : raw p = 0.0919; Bonferroni p (x6) = 0.5514
Theme        - Classic     : raw p = 0.0055; Bonferroni p (x6) = 0.0329
Top product  - Classic     : raw p = 0.1752; Bonferroni p (x6) = 1.0000
Theme        - Color       : raw p = 0.3823; Bonferroni p (x6) = 1.0000
Top product  - Color       : raw p = 0.5288; Bonferroni p (x6) = 1.0000
Top product  - Theme       : raw p = 0.0632; Bonferroni p (x6) = 0.3794
```

**Step 3: a planned contrast and the effect size.** "Theme" against the mean of the other three, then $\eta^2$, $\omega^2$ and Cohen's $f$.

```python
weights = pd.Series({"Classic": -1 / 3, "Color": -1 / 3, "Theme": 1.0, "Top product": -1 / 3})
estim = (weights * means).sum()
se = np.sqrt(MSW * (weights ** 2 / g.size()).sum())
t_c = estim / se
ci = (estim - stats.t.ppf(0.975, N - k) * se, estim + stats.t.ppf(0.975, N - k) * se)
print(f"contrast theme - mean of the others = ${estim:.1f}  (standard error {se:.1f})")
print(f"t = {t_c:.2f}, p = {2 * stats.t.sf(abs(t_c), N - k):.4f}, 95% CI = [{ci[0]:.1f}, {ci[1]:.1f}]")
```
<!--output-->
```text
contrast theme - mean of the others = $24.9  (standard error 11.3)
t = 2.21, p = 0.0324, 95% CI = [2.2, 47.6]
```

```python
eta2 = SSB / SST
omega2 = (SSB - (k - 1) * MSW) / (SST + MSW)
f_cohen = np.sqrt(eta2 / (1 - eta2))
print(f"eta² = {eta2:.3f}   omega² = {omega2:.3f}   Cohen's f = {f_cohen:.3f}")
```
<!--output-->
```text
eta² = 0.174   omega² = 0.116   Cohen's f = 0.460
```

*Going further:* what is the smallest number of days per layout for which Tukey would detect the observed "Theme − Classic" difference (\$40.7)?

### Application 8.4 — Blocks: how much noise do we remove?

*Section 8.2.8.* The experiment redone over 8 weeks (the blocks), with each layout tested once a week.

**Step 1: the block decomposition on nine numbers.**

```python
Y = np.array([[10, 12, 14],      # week 1: treatments A, B, C
              [20, 22, 27],      # week 2
              [30, 31, 35]], dtype=float)
b_, k_ = Y.shape
mg = Y.mean()
SS_blocks = k_ * ((Y.mean(axis=1) - mg) ** 2).sum()
SS_treat = b_ * ((Y.mean(axis=0) - mg) ** 2).sum()
SS_err = ((Y - Y.mean(axis=1, keepdims=True) - Y.mean(axis=0, keepdims=True) + mg) ** 2).sum()
SS_tot = ((Y - mg) ** 2).sum()
print(f"blocks: {SS_blocks:.2f}   treatments: {SS_treat:.2f}   error: {SS_err:.2f}")
print(f"sum = {SS_blocks + SS_treat + SS_err:.2f}   total = {SS_tot:.2f}")
print(f"df: blocks {b_ - 1}, treatments {k_ - 1}, error {(b_ - 1) * (k_ - 1)}")
```
<!--output-->
```text
blocks: 602.00   treatments: 44.67   error: 3.33
sum = 650.00   total = 650.00
df: blocks 2, treatments 2, error 4
```

**Step 2: the real data, with and without blocks.** Same measurement, same 32 sales figures, two analyses.

```python
bl = pd.read_csv("data/ch08-displays-blocks.csv")
print(bl.pivot(index="week", columns="layout", values="sales").round(0).astype(int).to_string())

without_blocks = anova_lm(ols("sales ~ C(layout)", bl).fit())
with_blocks = anova_lm(ols("sales ~ C(layout) + C(week)", bl).fit())
print("\n--- ignoring the weeks (one-factor ANOVA) ---")
print(without_blocks.round(3).to_string())
print("\n--- taking the weeks into account (blocks) ---")
print(with_blocks.round(3).to_string())
```
<!--output-->
```text
layout  Classic  Color  Theme  Top product
week                                      
1           202    191    236          208
2           130    167    192          162
3           226    256    276          219
4           142    114    164          134
5           234    261    272          231
6           184    220    230          195
7           132    153    191          174
8           185    210    217          203

--- ignoring the weeks (one-factor ANOVA) ---
             df     sum_sq   mean_sq      F  PR(>F)
C(layout)   3.0   7932.631  2644.210  1.542   0.225
Residual   28.0  48007.159  1714.541    NaN     NaN

--- taking the weeks into account (blocks) ---
             df     sum_sq   mean_sq       F  PR(>F)
C(layout)   3.0   7932.631  2644.210  15.228     0.0
C(week)     7.0  44360.712  6337.245  36.496     0.0
Residual   21.0   3646.447   173.640     NaN     NaN
```

**Step 3: the relative efficiency and Tukey's threshold.**

```python
b, kk = bl["week"].nunique(), bl["layout"].nunique()
MSE_block = with_blocks.loc["Residual", "mean_sq"]
MS_blocks = with_blocks.loc["C(week)", "mean_sq"]
RE = ((b - 1) * MS_blocks + b * (kk - 1) * MSE_block) / ((b * kk - 1) * MSE_block)
print(f"relative efficiency of the block design = {RE:.1f}")

# comparison of the layouts within blocks (Tukey with the error mean square of the block model)
layout_means = bl.groupby("layout")["sales"].mean()
hsd_block = stats.studentized_range.ppf(0.95, kk, (b - 1) * (kk - 1)) * np.sqrt(MSE_block / b)
print(f"HSD (blocks) = ${hsd_block:.1f}")
print((layout_means - layout_means["Classic"]).round(1).to_string())
```
<!--output-->
```text
relative efficiency of the block design = 9.0
HSD (blocks) = $18.4
layout
Classic         0.0
Color          17.1
Theme          42.9
Top product    11.3
```

You should find an error mean square divided by ten (1,715, then 174), an $F$ of 1.5, then 15.2, a relative efficiency of about 9 and a Tukey threshold of \$18 (against \$37 without blocks).

### Application 8.5 — Two factors and their interaction

*Section 8.2.9.* The packaging (Kraft, Textile, Gift box) and the channel (Website, Social), 10 orders per combination.

**Step 1: the table of means and reading the interaction.**

```python
pc = pd.read_csv("data/ch08-packaging-channel.csv")
table = pc.pivot_table(index="packaging", columns="channel", values="order_value", aggfunc="mean").loc[["Kraft", "Textile", "Gift box"]]
table["row mean"] = table.mean(axis=1)
table.loc["column mean"] = table.mean()
print(table.round(1).to_string())
```
<!--output-->
```text
channel      Social  Website  row mean
packaging                             
Kraft          43.5     48.0      45.7
Textile        48.0     50.3      49.2
Gift box       69.8     60.3      65.0
column mean    53.8     52.9      53.3
```

**Step 2: the analysis of variance table**, and a check by hand of one sum of squares.

```python
mod2 = ols("order_value ~ C(packaging) * C(channel)", data=pc).fit()
aov2 = anova_lm(mod2)
print(aov2.round(3).to_string())
# check by hand: SS_packaging = r * b * sum of (packaging mean - grand mean)²
r, n_channels = 10, 2
mg = pc["order_value"].mean()
ss_pack = r * n_channels * ((pc.groupby("packaging")["order_value"].mean() - mg) ** 2).sum()
print(f"\nSS packaging by hand = {ss_pack:.1f}  (table: {aov2.loc['C(packaging)', 'sum_sq']:.1f})")
```
<!--output-->
```text
                           df    sum_sq   mean_sq       F  PR(>F)
C(packaging)              2.0  4248.196  2124.098  39.749   0.000
C(channel)                1.0    12.513    12.513   0.234   0.630
C(packaging):C(channel)   2.0   569.809   284.905   5.331   0.008
Residual                 54.0  2885.656    53.438     NaN     NaN

SS packaging by hand = 4248.2  (table: 4248.2)
```

**Step 3: the simple effects**, that is, the effect of the packaging at each level of the channel.

```python
for channel in ["Website", "Social"]:
    sub = pc[pc["channel"] == channel]
    a = anova_lm(ols("order_value ~ C(packaging)", sub).fit())
    m = sub.groupby("packaging")["order_value"].mean()
    print(f"{channel:10s}: F packaging = {a.loc['C(packaging)', 'F']:.1f}, p = {a.loc['C(packaging)', 'PR(>F)']:.4f}; "
          f"Gift box - Kraft gain = ${m['Gift box'] - m['Kraft']:.1f}")
```
<!--output-->
```text
Website   : F packaging = 7.1, p = 0.0032; Gift box - Kraft gain = $12.3
Social    : F packaging = 42.1, p = 0.0000; Gift box - Kraft gain = $26.3
```

Interpret: why is the main effect of the channel almost zero, when the channel clearly changes the effect of the Gift box?

### Application 8.6 — Sizing an experiment: the power of an ANOVA

*Section 8.2.10.* Planned true means: 200, 215, 240 and 205 dollars, standard deviation 30 dollars, 12 days per layout.

**Step 1: the power from the noncentral F distribution**, from `statsmodels`, and by simulation.

```python
from statsmodels.stats.power import FTestAnovaPower

mu_true = np.array([200, 215, 240, 205])
sigma = 30
f_plan = np.sqrt(((mu_true - mu_true.mean()) ** 2).mean()) / sigma
print(f"planned Cohen effect: f = {f_plan:.3f}")

def power(n_per_group, f=f_plan, k=4, alpha=0.05):
    N = n_per_group * k
    df1, df2 = k - 1, N - k
    threshold = stats.f.ppf(1 - alpha, df1, df2)
    return stats.ncf.sf(threshold, df1, df2, N * f ** 2)       # lambda = N f²

print(f"power with 12 days per layout: {power(12):.3f}")
print(f"(statsmodels: {FTestAnovaPower().power(effect_size=f_plan, nobs=48, alpha=0.05, k_groups=4):.3f})")

# check by simulation: replay the experiment 5,000 times
rng = np.random.default_rng(85)
rejections = 0
for _ in range(5000):
    samples = [m + rng.normal(0, sigma, 12) for m in mu_true]
    rejections += stats.f_oneway(*samples).pvalue < 0.05
print(f"simulated rejection rate: {rejections / 5000:.3f}")
```
<!--output-->
```text
planned Cohen effect: f = 0.514
power with 12 days per layout: 0.826
(statsmodels: 0.826)
simulated rejection rate: 0.820
```

**Step 2: what if the effect were half as large?** The power of the same experiment, then the number of days needed to reach 80%.

```python
f_half = f_plan / 2
print(f"effect half as large: f = {f_half:.3f} -> power with 12 days per layout = {power(12, f_half):.3f}")

def days_for_80(f):
    for n_g in range(3, 400):
        if power(n_g, f) >= 0.80:
            return n_g

for f, name in [(f_plan, "planned effect"), (f_half, "effect half as large")]:
    n_req = days_for_80(f)
    print(f"{name:22s} (f = {f:.3f}): {n_req} days per layout for 80% power, i.e. {4 * n_req} days in total")
print("statsmodels (total N, before rounding to equal groups):",
      int(np.ceil(FTestAnovaPower().solve_power(effect_size=f_plan, power=0.8, alpha=0.05, k_groups=4))))
```
<!--output-->
```text
effect half as large: f = 0.257 -> power with 12 days per layout = 0.266
planned effect         (f = 0.514): 12 days per layout for 80% power, i.e. 48 days in total
effect half as large   (f = 0.257): 43 days per layout for 80% power, i.e. 172 days in total
statsmodels (total N, before rounding to equal groups): 46
```

You should find a planned power of 83%, 27% if the effect is half as large, and 43 days per layout (172 in total) to get back to 80%.

### Application 8.7 — A $2^3$ factorial design from A to Z

*Section 8.3.* Three factors (packaging A, price B, reminder C), eight combinations, two replicates: 16 weeks.

**Step 1: the table of signs and orthogonality.**

```python
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.formula.api as smf
from statsmodels.stats.anova import anova_lm

def design_2k(k):
    """2^k factorial design in standard order: A varies fastest, then B, etc."""
    return np.array([[(1 if (i >> j) & 1 else -1) for j in range(k)] for i in range(2 ** k)])

X = design_2k(3)
S = pd.DataFrame(X, columns=["A", "B", "C"])
S["AB"], S["AC"], S["BC"] = S.A * S.B, S.A * S.C, S.B * S.C
S["ABC"] = S.A * S.B * S.C
S.insert(0, "I", 1)
S.index = ["(1)", "a", "b", "ab", "c", "ac", "bc", "abc"]      # classic notation: we name the letters that are "high"
print(S.to_string())
print("\nS' S (dot product of each pair of columns):")
print((S.T @ S).to_string())
```
<!--output-->
```text
     I  A  B  C  AB  AC  BC  ABC
(1)  1 -1 -1 -1   1   1   1   -1
a    1  1 -1 -1  -1  -1   1    1
b    1 -1  1 -1  -1   1  -1    1
ab   1  1  1 -1   1  -1  -1   -1
c    1 -1 -1  1   1  -1  -1    1
ac   1  1 -1  1  -1   1  -1   -1
bc   1 -1  1  1  -1  -1   1   -1
abc  1  1  1  1   1   1   1    1

S' S (dot product of each pair of columns):
     I  A  B  C  AB  AC  BC  ABC
I    8  0  0  0   0   0   0    0
A    0  8  0  0   0   0   0    0
B    0  0  8  0   0   0   0    0
C    0  0  0  8   0   0   0    0
AB   0  0  0  0   8   0   0    0
AC   0  0  0  0   0   8   0    0
BC   0  0  0  0   0   0   8    0
ABC  0  0  0  0   0   0   0    8
```

**Step 2: the data and the effects by hand.**

```python
f3 = pd.read_csv("data/ch08-factorial-2p3.csv")
print("The first 5 weeks in run order (drawn at random):")
print(f3.head(5)[["run_order", "A", "B", "C", "orders"]].to_string(index=False))

cells = f3.pivot_table(index=["C", "B", "A"], columns="replicate", values="orders")
cells["mean"] = cells.mean(axis=1)
cells.index = S.index                                        # same standard order as the table of signs
print("\nResults by combination:")
print(cells.round(2).to_string())
```
<!--output-->
```text
The first 5 weeks in run order (drawn at random):
 run_order  A  B  C  orders
         1  1 -1 -1    57.1
         2  1  1 -1    56.9
         3  1  1  1    78.1
         4 -1 -1  1    45.8
         5  1  1 -1    68.4

Results by combination:
replicate     1     2   mean
(1)        49.9  45.9  47.90
a          57.1  65.3  61.20
b          69.4  64.6  67.00
ab         68.4  56.9  62.65
c          45.8  51.5  48.65
ac         62.1  59.8  60.95
bc         70.1  64.4  67.25
abc        73.2  78.1  75.65
```

```python
ybar = cells["mean"].to_numpy()
effects = {c: (S[c].to_numpy() * ybar).sum() / 4 for c in ["A", "B", "C", "AB", "AC", "BC", "ABC"]}
print("Detail for A: mean of the cells with A high =", round(ybar[S.A.to_numpy() == 1].mean(), 2),
      "; A low =", round(ybar[S.A.to_numpy() == -1].mean(), 2))
print(pd.Series(effects).round(2).to_string())
print("\ngrand mean:", round(ybar.mean(), 2))
```
<!--output-->
```text
Detail for A: mean of the cells with A high = 65.11 ; A low = 57.7
A       7.41
B      13.46
C       3.44
AB     -5.39
AC      2.94
BC      3.19
ABC     3.44

grand mean: 61.41
```

**Step 3: Yates's algorithm.** We should find exactly the same effects.

```python
def yates(y):
    cols, col = [np.array(y, float)], np.array(y, float)
    for _ in range(int(np.log2(len(y)))):
        col = np.concatenate([col[0::2] + col[1::2], col[1::2] - col[0::2]])
        cols.append(col)
    return np.array(cols).T

Y = yates(ybar)
names = ["I", "A", "B", "AB", "C", "AC", "BC", "ABC"]
tab = pd.DataFrame(Y, index=names, columns=["means", "step 1", "step 2", "contrast (step 3)"])
tab["effect = contrast / 4"] = tab["contrast (step 3)"] / 4
tab.loc["I", "effect = contrast / 4"] = tab.loc["I", "contrast (step 3)"] / 8       # the mean is divided by 8
print(tab.round(2).to_string())
print("\nIdentical to the effects computed above:", all(np.isclose(tab.loc[c, "effect = contrast / 4"], effects[c]) for c in effects))
```
<!--output-->
```text
     means  step 1  step 2  contrast (step 3)  effect = contrast / 4
I    47.90  109.10  238.75             491.25                  61.41
A    61.20  129.65  252.50              29.65                   7.41
B    67.00  109.60    8.95              53.85                  13.46
AB   62.65  142.90   20.70             -21.55                  -5.39
C    48.65   13.30   20.55              13.75                   3.44
AC   60.95   -4.35   33.30              11.75                   2.94
BC   67.25   12.30  -17.65              12.75                   3.19
ABC  75.65    8.40   -3.90              13.75                   3.44

Identical to the effects computed above: True
```

**Step 4: everything by regression**, with the pure error of the replicates; then the decomposition of the variance.

```python
mod = smf.ols("orders ~ A * B * C", data=f3).fit()          # A*B*C = all main effects and interactions
N = len(f3)
res = pd.DataFrame({"effect": 2 * mod.params, "SE": 2 * mod.bse, "t": mod.tvalues, "p": mod.pvalues}).drop("Intercept")
print(res.round(3).to_string())

# pure error "by hand": deviations of the two replicates from the mean of their combination
cell_mean = f3.groupby(["A", "B", "C"])["orders"].transform("mean")
s2 = ((f3["orders"] - cell_mean) ** 2).sum() / (N - 8)
print(f"\npure error: s² = {s2:.2f} (df = {N - 8}); statsmodels: {mod.mse_resid:.2f}")
print(f"standard error of an effect = 2 s / sqrt(N) = 2 x {np.sqrt(s2):.2f} / {np.sqrt(N):.0f} = {2 * np.sqrt(s2 / N):.3f}")
```
<!--output-->
```text
       effect    SE      t      p
A       7.413  2.28  3.251  0.012
B      13.463  2.28  5.904  0.000
A:B    -5.388  2.28 -2.363  0.046
C       3.437  2.28  1.507  0.170
A:C     2.937  2.28  1.288  0.234
B:C     3.188  2.28  1.398  0.200
A:B:C   3.438  2.28  1.507  0.170

pure error: s² = 20.80 (df = 8); statsmodels: 20.80
standard error of an effect = 2 s / sqrt(N) = 2 x 4.56 / 4 = 2.280
```

```python
aov = anova_lm(mod)
ss = (N * (res["effect"] / 2) ** 2).round(1)
check = pd.DataFrame({"SS (ANOVA table)": aov["sum_sq"].drop("Residual").round(1).to_numpy(),
                      "SS = N x (effect/2)²": ss.to_numpy()}, index=res.index)
print(check.to_string())
print(f"SS pure error = {aov.loc['Residual', 'sum_sq']:.1f}; SS total = {((f3['orders'] - f3['orders'].mean()) ** 2).sum():.1f}; "
      f"sum of the SS of the effects + error = {aov['sum_sq'].sum():.1f}")
```
<!--output-->
```text
       SS (ANOVA table)  SS = N x (effect/2)²
A                 219.8                 219.8
B                 725.0                 725.0
A:B               116.1                 116.1
C                  47.3                  47.3
A:C                34.5                  34.5
B:C                40.6                  40.6
A:B:C              47.3                  47.3
SS pure error = 166.4; SS total = 1396.9; sum of the SS of the effects + error = 1396.9
```

**Step 5: the reduced model and the prediction of the four settings.**

```python
red = smf.ols("orders ~ A + B + A:B", data=f3).fit()
print(red.params.round(3).to_string())
print(f"\nfull R² = {mod.rsquared:.3f}; reduced R² = {red.rsquared:.3f}; s (error) = {np.sqrt(red.mse_resid):.2f} (df {int(red.df_resid)})\n")
grid = pd.DataFrame([(a, b) for b in (-1, 1) for a in (-1, 1)], columns=["A", "B"])
pred = red.get_prediction(grid).summary_frame(alpha=0.05)
grid["prediction"] = pred["mean"].round(1)
grid["95% CI of the mean"] = [f"[{lo:.1f}, {hi:.1f}]" for lo, hi in zip(pred["mean_ci_lower"], pred["mean_ci_upper"])]
print(grid.to_string(index=False))
```
<!--output-->
```text
Intercept    61.406
A             3.706
B             6.731
A:B          -2.694

full R² = 0.881; reduced R² = 0.759; s (error) = 5.29 (df 12)

 A  B  prediction 95% CI of the mean
-1 -1        48.3       [42.5, 54.0]
 1 -1        61.1       [55.3, 66.8]
-1  1        67.1       [61.4, 72.9]
 1  1        69.2       [63.4, 74.9]
```

**Step 6: the power of the design for an effect of 4 orders.**

```python
sigma, delta_effect = 3.5, 4.0
rows = []
for r in (1, 2, 3, 4, 6):
    N_r = 8 * r
    dof = N_r - 8 if r > 1 else None
    if dof is None:                                    # no replication: no pure error; see 8.3.6
        rows.append((r, N_r, None, 2 * sigma / np.sqrt(N_r), None))
        continue
    se = 2 * sigma / np.sqrt(N_r)
    threshold = stats.t.ppf(0.975, dof)
    power = stats.nct.sf(threshold, dof, delta_effect / se) + stats.nct.cdf(-threshold, dof, delta_effect / se)
    rows.append((r, N_r, dof, se, power))
tab = pd.DataFrame(rows, columns=["replicates r", "runs N = 8 r", "pure error df", "SE of an effect", "power (effect = 4)"])
print(tab.round(3).to_string(index=False))
```
<!--output-->
```text
 replicates r  runs N = 8 r  pure error df  SE of an effect  power (effect = 4)
            1             8            NaN            2.475                 NaN
            2            16            8.0            1.750               0.520
            3            24           16.0            1.429               0.748
            4            32           24.0            1.237               0.873
            6            48           40.0            1.010               0.971
```

### Application 8.8 — A $2^4$ design without replication: Lenth's method

*Section 8.3.6.* Four factors (we add D, a personalized message), sixteen runs, no replication: fifteen effects, zero degrees of freedom for the error.

**Step 1: Lenth's method.** We estimate the standard deviation of the noise from the effects themselves (the sparsity principle), then declare "active" those that exceed the simultaneous margin.

```python
g = pd.read_csv("data/ch08-factorial-2p4.csv")
mod4 = smf.ols("orders ~ A * B * C * D", data=g).fit()
eff = (2 * mod4.params).drop("Intercept")
eff.index = [c.replace(":", "") for c in eff.index]
print("Number of effects estimated:", len(eff), "; error df:", int(mod4.df_resid), "(none: saturated model)\n")

abs_eff = eff.abs().sort_values()
m = len(abs_eff)
s0 = 1.5 * np.median(abs_eff)
pse = 1.5 * np.median(abs_eff[abs_eff < 2.5 * s0])
d = m / 3
ME = stats.t.ppf(0.975, d) * pse
SME = stats.t.ppf((1 + 0.95 ** (1 / m)) / 2, d) * pse
print(f"s0 = {s0:.3f}   PSE = {pse:.3f}   ME = {ME:.2f}   SME = {SME:.2f}\n")
tab = pd.DataFrame({"effect": eff[abs_eff.index].round(2), "|effect|": abs_eff.round(2), "active (|effect| > SME)": abs_eff > SME})
print(tab.iloc[::-1].head(8).to_string())
```
<!--output-->
```text
Number of effects estimated: 15 ; error df: 0 (none: saturated model)

s0 = 1.012   PSE = 0.900   ME = 2.31   SME = 4.70

     effect  |effect|  active (|effect| > SME)
B     12.20     12.20                     True
A      9.53      9.53                     True
AB    -5.68      5.68                     True
D      5.20      5.20                     True
ABC    1.30      1.30                    False
ACD   -1.10      1.10                    False
ABD   -0.92      0.92                    False
CD    -0.67      0.67                    False
```

**Step 2: confirm on the active effects alone.**

```python
red4 = smf.ols("orders ~ A + B + A:B + D", data=g).fit()
t4 = pd.DataFrame({"effect": 2 * red4.params, "SE": 2 * red4.bse, "p": red4.pvalues}).drop("Intercept")
print(t4.round(3).to_string())
print(f"s = {np.sqrt(red4.mse_resid):.2f} with {int(red4.df_resid)} df; R² = {red4.rsquared:.3f}")
```
<!--output-->
```text
     effect     SE    p
A     9.525  0.727  0.0
B    12.200  0.727  0.0
A:B  -5.675  0.727  0.0
D     5.200  0.727  0.0
s = 1.45 with 11 df; R² = 0.981
```

Four active effects should stand out: B, A, AB and D.

### Application 8.9 — Fractional designs: aliases, resolution, fold-over

*Sections 8.4.1 to 8.4.4.*

**Step 1: how many effects, of what order?**

```python
import numpy as np
import pandas as pd
from math import comb
from scipy import stats
import statsmodels.formula.api as smf
from statsmodels.stats.anova import anova_lm

rows = []
for k in (3, 4, 5, 7):
    orders_k = [comb(k, j) for j in range(1, k + 1)]
    rows.append({"factors k": k, "runs 2^k": 2 ** k, "main": orders_k[0], "2-factor interactions": orders_k[1],
                 "order 3": orders_k[2], "order 4 and up": sum(orders_k[3:]), "total effects": sum(orders_k)})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
 factors k  runs 2^k  main  2-factor interactions  order 3  order 4 and up  total effects
         3         8     3                      3        1               0              7
         4        16     4                      6        4               1             15
         5        32     5                     10       10               6             31
         7       128     7                     21       35              64            127
```

**Step 2: the $2^{4-1}$ half-fraction with $D=ABC$.** Among the 16 runs of the previous application, we take the 8 that satisfy $ABCD=+1$, and compare with what the full design gives: each contrast estimates the *sum* of two confounded effects.

```python
def design_2k(k):
    return np.array([[(1 if (i >> j) & 1 else -1) for j in range(k)] for i in range(2 ** k)])

xa, xb, xc = design_2k(3).T
xd = xa * xb * xc                                       # generator: D = ABC
print("A = BCD:", np.array_equal(xa, xb * xc * xd), "| AB = CD:", np.array_equal(xa * xb, xc * xd))

g4 = pd.read_csv("data/ch08-factorial-2p4.csv")
full = (2 * smf.ols("orders ~ A * B * C * D", data=g4).fit().params).drop("Intercept")
half = g4[g4.A * g4.B * g4.C * g4.D == 1]               # the half-fraction I = ABCD: 8 runs out of 16
eff_half = (2 * smf.ols("orders ~ A * B * C", data=half).fit().params).drop("Intercept")
alias = {"A": ["A", "B:C:D"], "B": ["B", "A:C:D"], "C": ["C", "A:B:D"], "A:B": ["A:B", "C:D"],
         "A:C": ["A:C", "B:D"], "B:C": ["B:C", "A:D"], "A:B:C": ["A:B:C", "D"]}
tab = pd.DataFrame({"half-fraction": eff_half.round(2),
                    "sum of the aliases (full design)": [round(sum(full[e] for e in alias[i]), 2) for i in eff_half.index]})
print(tab)
```
<!--output-->
```text
A = BCD: True | AB = CD: True
       half-fraction  sum of the aliases (full design)
A               9.00                              9.00
B              11.10                             11.10
A:B            -6.35                             -6.35
C              -1.20                             -1.20
A:C            -0.45                             -0.45
B:C             0.15                              0.15
A:B:C           6.50                              6.50
```

The two columns should be equal to the nearest hundredth.

**Step 3: the alias classes of the $2^{5-2}$ design** ($D=AB$, $E=AC$), computed by a program: the product of two sets of letters is their symmetric difference.

```python
def product(u, v):
    return "".join(sorted(set(u) ^ set(v)))          # shared letters cancelled

words = ["ABD", "ACE", "BCDE"]
all_effects = ["A", "B", "C", "D", "E", "AB", "AC", "AD", "AE", "BC", "BD", "BE", "CD", "CE", "DE", "ABC", "ABD", "ABE",
               "ACD", "ACE", "ADE", "BCD", "BCE", "BDE", "CDE", "ABCD", "ABCE", "ABDE", "ACDE", "BCDE", "ABCDE"]
classes = {}
for e in all_effects:
    alias_class = tuple(sorted({e} | {product(e, w) for w in words}, key=lambda s: (len(s), s)))
    classes[alias_class] = classes.get(alias_class, 0) + 1
print(len(all_effects), "possible effects, spread over", len(classes), "alias classes (8 runs = 7 contrasts + the mean):\n")
for c in sorted(classes, key=lambda c: (len(c[0]), c[0])):
    print("  " + " = ".join(x or "I" for x in c))
```
<!--output-->
```text
31 possible effects, spread over 8 alias classes (8 runs = 7 contrasts + the mean):

  I = ABD = ACE = BCDE
  A = BD = CE = ABCDE
  B = AD = CDE = ABCE
  C = AE = BDE = ABCD
  D = AB = BCE = ACDE
  E = AC = BCD = ABDE
  BC = DE = ABE = ACD
  BE = CD = ABC = ADE
```

**Step 4: the resolution III trap, then the fold-over.** We assume A = +6, B = +4, AB = +8 and *no* effect of D. The 8 runs wrongly attribute an effect of about 8 to D (= AB); the fold-over (all signs reversed) corrects it.

```python
rng = np.random.default_rng(87)
xa, xb, xc = design_2k(3).T
xd, xe = xa * xb, xa * xc                                # generators D = AB and E = AC
truth = lambda a, b, c, d, e: 50 + 3 * a + 2 * b + 4 * a * b         # effects: A = 6, B = 4, AB = 8, the rest 0
y = truth(xa, xb, xc, xd, xe) + rng.normal(0, 0.8, 8)
contrasts = {"A": xa, "B": xb, "C": xc, "D (= AB)": xd, "E (= AC)": xe, "BC (= DE)": xb * xc, "ABC (= CD = BE)": xa * xb * xc}
print(pd.Series({name: (col * y).sum() / 4 for name, col in contrasts.items()}).round(2))
```
<!--output-->
```text
A                  5.95
B                  4.76
C                 -0.56
D (= AB)           8.17
E (= AC)          -0.23
BC (= DE)          0.09
ABC (= CD = BE)   -0.51
dtype: float64
```

```python
X1 = design_2k(3)
block1 = pd.DataFrame({"A": X1[:, 0], "B": X1[:, 1], "C": X1[:, 2]})
block2 = -block1                                              # fold-over: all signs reversed
plan = pd.concat([block1.assign(block=1), block2.assign(block=2)], ignore_index=True)
plan["D"] = np.where(plan.block == 1, plan.A * plan.B, -plan.A * plan.B)
plan["E"] = np.where(plan.block == 1, plan.A * plan.C, -plan.A * plan.C)
# check: over the 16 runs, only the relation BCDE = + 1 remains
print("BCDE = +1 on all runs:", bool((plan.B * plan.C * plan.D * plan.E == 1).all()),
      "| ABD = +1:", bool((plan.A * plan.B * plan.D == 1).all()), "| ACE = +1:", bool((plan.A * plan.C * plan.E == 1).all()))

plan["y"] = truth(plan.A, plan.B, plan.C, plan.D, plan.E) + rng.normal(0, 0.8, 16)
formula = "y ~ A + B + C + D + E + A:B + A:C + A:D + A:E + B:C + B:D + B:E"        # BC=DE, BD=CE, BE=CD remain confounded in pairs
fo = smf.ols(formula, data=plan).fit()
t = pd.DataFrame({"effect": 2 * fo.params, "p": fo.pvalues}).drop("Intercept")
print()
print(t.round(3).to_string())
print(f"\n(error df: {int(fo.df_resid)}; s = {np.sqrt(fo.mse_resid):.2f})")
```
<!--output-->
```text
BCDE = +1 on all runs: True | ABD = +1: False | ACE = +1: False

     effect      p
A     6.157  0.001
B     3.624  0.004
C     0.337  0.490
D    -0.098  0.834
E    -0.107  0.820
A:B   8.082  0.000
A:C   0.686  0.209
A:D  -0.381  0.441
A:E  -0.223  0.640
B:C  -0.329  0.500
B:D  -0.281  0.560
B:E  -0.780  0.167

(error df: 3; s = 0.86)
```

The effect of D falls close to zero and the A:B interaction reappears at about 8: the two, confounded in the 8-run design, are now separated.

### Application 8.10 — Response surface: finding the best kiln setting

*Sections 8.4.5 to 8.4.7.* Temperature (around 1,000 °C) and duration (around 6 h); response: percentage of defect-free pieces. A central composite design with 13 runs: 4 factorial points, 4 axial points, 5 center replicates.

**Step 1: is there any curvature?**

```python
cc = pd.read_csv("data/ch08-ccd-firing.csv")
print(cc.sort_values("run_order").to_string(index=False))
```
<!--output-->
```text
 run_order      x1      x2  temperature_C  duration_h  success
         1  0.0000  0.0000         1000.0        6.00     85.5
         2 -1.0000 -1.0000          960.0        5.00     73.8
         3  1.0000 -1.0000         1040.0        5.00     73.0
         4 -1.0000  1.0000          960.0        7.00     69.9
         5  0.0000  0.0000         1000.0        6.00     84.0
         6 -1.4142  0.0000          943.4        6.00     71.4
         7  1.0000  1.0000         1040.0        7.00     79.8
         8  1.4142  0.0000         1056.6        6.00     81.2
         9  0.0000  0.0000         1000.0        6.00     83.0
        10  0.0000  0.0000         1000.0        6.00     84.0
        11  0.0000  1.4142         1000.0        7.41     72.1
        12  0.0000 -1.4142         1000.0        4.59     70.9
        13  0.0000  0.0000         1000.0        6.00     82.5
```

```python
center = cc[(cc.x1 == 0) & (cc.x2 == 0)]
fact = cc[(cc.x1.abs() == 1) & (cc.x2.abs() == 1)]
ss_pe = ((center.success - center.success.mean()) ** 2).sum()
df_pe = len(center) - 1
s_pe = np.sqrt(ss_pe / df_pe)
curvature = fact.success.mean() - center.success.mean()
se_c = s_pe * np.sqrt(1 / len(fact) + 1 / len(center))
t_c = curvature / se_c
print(f"factorial mean = {fact.success.mean():.2f}; center mean = {center.success.mean():.2f}; difference = {curvature:.2f}")
print(f"pure error: s = {s_pe:.2f} ({df_pe} df); t = {t_c:.2f}; p = {2 * stats.t.sf(abs(t_c), df_pe):.4f}")
b1 = (fact.x1 * fact.success).sum() / len(fact)
b2 = (fact.x2 * fact.success).sum() / len(fact)
print(f"first-order slopes (factorial points): b1 = {b1:.2f}, b2 = {b2:.2f}")
```
<!--output-->
```text
factorial mean = 74.12; center mean = 83.80; difference = -9.67
pure error: s = 1.15 (4 df); t = -12.53; p = 0.0002
first-order slopes (factorial points): b1 = 2.27, b2 = 0.72
```

**Step 2: the quadratic model and the lack of fit.**

```python
q = smf.ols("success ~ x1 + x2 + I(x1**2) + I(x2**2) + x1:x2", data=cc).fit()
names = {"Intercept": "β0", "x1": "β1 (x1)", "x2": "β2 (x2)", "I(x1 ** 2)": "β11 (x1²)", "I(x2 ** 2)": "β22 (x2²)", "x1:x2": "β12 (x1 x2)"}
coef = pd.DataFrame({"estimate": q.params, "SE": q.bse, "t": q.tvalues, "p": q.pvalues}).rename(index=names)
print(coef.round(3).to_string())
print(f"\nR² = {q.rsquared:.3f}; adjusted R² = {q.rsquared_adj:.3f}; s = {np.sqrt(q.mse_resid):.2f} ({int(q.df_resid)} df)")
```
<!--output-->
```text
             estimate     SE        t      p
β0             83.800  0.490  170.916  0.000
β1 (x1)         2.870  0.388    7.404  0.000
β2 (x2)         0.575  0.388    1.482  0.182
β11 (x1²)      -3.694  0.416   -8.886  0.000
β22 (x2²)      -6.094  0.416  -14.660  0.000
β12 (x1 x2)     2.675  0.548    4.880  0.002

R² = 0.980; adjusted R² = 0.966; s = 1.10 (7 df)
```

```python
ss_lack, df_lack = q.ssr - ss_pe, q.df_resid - df_pe
F_lack = (ss_lack / df_lack) / (ss_pe / df_pe)
print(f"SS residual = {q.ssr:.2f} = SS pure error {ss_pe:.2f} ({df_pe} df) + SS lack of fit {ss_lack:.2f} ({int(df_lack)} df)")
print(f"lack-of-fit F = {F_lack:.2f}; p = {stats.f.sf(F_lack, df_lack, df_pe):.3f}")
```
<!--output-->
```text
SS residual = 8.41 = SS pure error 5.30 (4 df) + SS lack of fit 3.11 (3 df)
lack-of-fit F = 0.78; p = 0.562
```

**Step 3: the stationary point, its nature, its precision.**

```python
pq = q.params
bq = np.array([pq["x1"], pq["x2"]])
Bq = np.array([[pq["I(x1 ** 2)"], pq["x1:x2"] / 2], [pq["x1:x2"] / 2, pq["I(x2 ** 2)"]]])
xs = -0.5 * np.linalg.solve(Bq, bq)
ys = pq["Intercept"] + 0.5 * bq @ xs
lam, vecs = np.linalg.eigh(Bq)
print(f"stationary point (coded): x1 = {xs[0]:.3f}, x2 = {xs[1]:.3f}; distance from the center = {np.linalg.norm(xs):.2f}")
print(f"in natural units: temperature = {1000 + 40 * xs[0]:.0f} °C, duration = {6 + xs[1]:.2f} h; predicted response: {ys:.2f}%")
print(f"eigenvalues of B: {lam.round(2)} -> {'maximum' if (lam < 0).all() else 'minimum' if (lam > 0).all() else 'saddle point'}")
pred = q.get_prediction(pd.DataFrame({"x1": [xs[0]], "x2": [xs[1]]})).summary_frame(alpha=0.05)
print(f"95% CI of the mean response: [{pred['mean_ci_lower'][0]:.1f}, {pred['mean_ci_upper'][0]:.1f}]")
print(f"95% prediction interval: [{pred['obs_ci_lower'][0]:.1f}, {pred['obs_ci_upper'][0]:.1f}]")
```
<!--output-->
```text
stationary point (coded): x1 = 0.441, x2 = 0.144; distance from the center = 0.46
in natural units: temperature = 1018 °C, duration = 6.14 h; predicted response: 84.47%
eigenvalues of B: [-6.69 -3.1 ] -> maximum
95% CI of the mean response: [83.3, 85.6]
95% prediction interval: [81.6, 87.3]
```

**Step 4: confirm with new runs.** Three batches simulated at the estimated peak, with the true process (which we know).

```python
def true_rate(x1, x2):
    return 84 + 3 * x1 + 1 * x2 - 4 * x1 ** 2 - 6 * x2 ** 2 + 2.5 * x1 * x2

rng = np.random.default_rng(88)
confirm = true_rate(xs[0], xs[1]) + rng.normal(0, 0.9, 3)
inside = ((confirm >= pred["obs_ci_lower"][0]) & (confirm <= pred["obs_ci_upper"][0])).all()
print("three confirmation batches:", confirm.round(1), "| all inside the prediction interval:", bool(inside))
```
<!--output-->
```text
three confirmation batches: [84.1 84.2 83.8] | all inside the prediction interval: True
```

The peak should be at about 1,018 °C and 6.14 h, with 84.5% of defect-free pieces; the true optimum is at 1,017 °C and 6.17 h (84.7%).

### Application 8.11 — A D-optimal design with an exchange algorithm

*Section 8.4.8 (optional).* We look for the 9 runs that maximize $\det(X^\top X)$ for the quadratic model, first on the square, then under a constraint that makes one corner impossible.

**Step 1: the criterion and the exchange algorithm.**

```python
def info(points):
    x1, x2 = points[:, 0], points[:, 1]
    Xm = np.column_stack([np.ones(len(points)), x1, x2, x1 ** 2, x2 ** 2, x1 * x2])      # quadratic model
    return np.linalg.det(Xm.T @ Xm)

def exchange(candidates, n, rng, starts=20):
    best = (-1, None)
    for _ in range(starts):
        idx = list(rng.choice(len(candidates), n, replace=True))
        change = True
        while change:
            change = False
            for pos in range(n):
                best_j, best_d = idx[pos], info(candidates[idx])
                for j in range(len(candidates)):
                    trial = idx.copy()
                    trial[pos] = j
                    d = info(candidates[trial])
                    if d > best_d * (1 + 1e-9):
                        best_j, best_d, change = j, d, True
                idx[pos] = best_j
        d = info(candidates[idx])
        if d > best[0]:
            best = (d, idx.copy())
    return best
```

**Step 2: on the square, then with the constraint** $x_1+x_2\le 1$.

```python
rng = np.random.default_rng(89)
grid = np.array([(a, b) for a in np.linspace(-1, 1, 5) for b in np.linspace(-1, 1, 5)])
d_opt, idx = exchange(grid, 9, rng)
factorial_3x3 = np.array([(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)])
at_random = np.median([info(grid[rng.choice(25, 9, replace=False)]) for _ in range(2000)])
print("9 runs chosen from the 5 x 5 grid:")
print(pd.Series([tuple(grid[i]) for i in idx]).value_counts().sort_index().to_string())
print(f"\ndet(X'X): D-optimal = {d_opt:.0f}; 3x3 factorial = {info(factorial_3x3):.0f}; "
      f"9 random points (median over 2,000 draws) = {at_random:.0f}")

# with a constraint: the "all high" combination (x1 + x2 > 1) is impossible (the kiln does not allow it)
possible = grid[grid.sum(axis=1) <= 1.0]
d_c, idx_c = exchange(possible, 9, rng)
print(f"\nUnder the constraint x1 + x2 <= 1 ({len(possible)} candidates), D-optimal design with 9 runs (det = {d_c:.0f}):")
print(pd.Series([tuple(possible[i]) for i in idx_c]).value_counts().sort_index().to_string())
```
<!--output-->
```text
9 runs chosen from the 5 x 5 grid:
(-1.0, -1.0)    1
(-1.0, 0.0)     1
(-1.0, 1.0)     1
(0.0, -1.0)     1
(0.0, 0.0)      1
(0.0, 1.0)      1
(1.0, -1.0)     1
(1.0, 0.0)      1
(1.0, 1.0)      1

det(X'X): D-optimal = 5184; 3x3 factorial = 5184; 9 random points (median over 2,000 draws) = 94

Under the constraint x1 + x2 <= 1 (22 candidates), D-optimal design with 9 runs (det = 1920):
(-1.0, -1.0)    2
(-1.0, 0.0)     1
(-1.0, 1.0)     1
(0.0, -1.0)     1
(0.0, 0.0)      1
(0.0, 1.0)      1
(1.0, -1.0)     1
(1.0, 0.0)      1
```

On the square, the algorithm recovers the classic $3\times3$ grid (same determinant, 5,184); with the constraint, it proposes the grid without the impossible corner, with the opposite corner repeated.

## Exercises

> 🧭 Try by hand first (or on paper), then check with code, and only then read the solution. ⭐ = direct application, ⭐⭐ = requires some reasoning, ⭐⭐⭐ = synthesis. Exercises 2 to 4 use the same three groups; 7, 9 and 10 can be done entirely by hand.

### Exercise 8.1 ⭐ — Designing an experiment (section 8.1)

The owner wants to compare two versions of the website's home page, A and B, and suggests: "version A next week, version B the week after, and I compare the orders". (a) What is the experimental unit? (b) Give two reasons why the comparison cannot be trusted. (c) Propose a design that applies Fisher's three principles (randomization, replication, blocking).

### Exercise 8.2 ⭐ — ANOVA by hand (section 8.2)

Three suppliers of wrapping paper, four batches each; we measure the tear resistance (in newtons):
Supplier 1: $52,\,48,\,50,\,50$; Supplier 2: $56,\,58,\,54,\,56$; Supplier 3: $62,\,60,\,64,\,62$.
Compute the means, $SS_B$, $SS_W$, the mean squares and the $F$ statistic. How many degrees of freedom? What do you conclude?

### Exercise 8.3 ⭐⭐ — Effect size (section 8.2)

With the data of exercise 2, compute $\eta^2$ and $\omega^2$. Why is $\omega^2<\eta^2$? Then check that the regression on indicator variables gives the same $F$ and the same $R^2$.

### Exercise 8.4 ⭐⭐ — Multiple comparisons (section 8.2)

Still with the data of exercise 2, compute Tukey's HSD threshold (use $q_{0.95;\,3,\,9}\approx3.95$) and say which pairs of suppliers differ. Why not simply run three Student tests at 5%?

### Exercise 8.5 ⭐⭐ — Blocks (section 8.2)

Four treatments are tested in three blocks (three weeks); sales in tens of dollars:

| | treatment 1 | treatment 2 | treatment 3 | treatment 4 |
|---|---|---|---|---|
| week 1 | 10 | 14 | 12 | 16 |
| week 2 | 20 | 25 | 22 | 27 |
| week 3 | 31 | 33 | 32 | 36 |

(a) Compute $SS_{\text{blocks}}$, $SS_{\text{treat}}$, $SS_E$ and their degrees of freedom. (b) Compare the $F$ of the treatments with and without the blocks. (c) What happened?

### Exercise 8.6 ⭐⭐ — Interaction (section 8.3)

We test two factors, A and B, at two levels; the mean responses are $\bar y_{A-B-}=20$, $\bar y_{A+B-}=30$, $\bar y_{A-B+}=25$, $\bar y_{A+B+}=15$. Compute the main effect of A, that of B and the interaction AB. The main effect of A is zero: does A therefore have no influence? What is the best setting?

### Exercise 8.7 ⭐⭐ — Yates's algorithm (section 8.3)

A $2^3$ design without replication, runs in standard order: $(1)=10$, $a=14$, $b=12$, $ab=20$, $c=11$, $ac=15$, $bc=13$, $abc=21$. Compute the seven effects and the mean with Yates's algorithm, then with the contrasts. Which effects are nonzero?

### Exercise 8.8 ⭐⭐⭐ — Power of a factorial design (section 8.3)

In a $2^3$ design replicated $r$ times, the standard deviation of the noise is $\sigma=3$. We want to detect an effect of $\Delta=4$ with a power of at least 80%, at the 5% level. (a) Give the standard error of an effect as a function of $r$. (b) Estimate an order of magnitude of $r$ by hand with the normal approximation. (c) Compute the exact value with the noncentral Student distribution.

### Exercise 8.9 ⭐⭐ — Confounding (section 8.4)

We want a $2^{4-1}$ design (8 runs, 4 factors). (a) With the generator $D=ABC$, give the defining relation, the resolution and the aliases of $AB$. (b) With $D=AB$, same questions. (c) Which one should we choose, and why?

### Exercise 8.10 ⭐⭐⭐ — A $2^{6-2}$ design (section 8.4)

We build 6 factors in 16 runs with the generators $E=ABC$ and $F=BCD$. (a) Give the complete defining relation. (b) What is the resolution? (c) Give the aliases of $A$ and of $AB$. (d) Can we separate the interactions $AB$ and $CE$?

### Exercise 8.11 ⭐⭐ — Response surface (section 8.4)

A second-order model fitted on a central composite design with 2 factors ($\alpha=\sqrt2$) is $\hat y=70+4x_1+2x_2-3x_1^2-x_2^2+x_1x_2$. (a) Find the stationary point and the predicted response. (b) Is it a maximum? (c) Can we trust this point?

### Exercise 8.12 ⭐⭐⭐ — Simulating the effect of blocks (section 8.2)

We compare two treatments with 12 units. The true treatment effect is $+15$, the standard deviation of the noise is $10$ and the standard deviation between blocks (the weeks) is $30$. Simulate 3,000 experiments and compare the power (a) of a **completely randomized** design (12 units from 12 different blocks, 6 per treatment, analyzed with a two-sample Student test) and (b) of a **block** design (6 blocks, each containing one unit of each treatment, analyzed with a paired Student test).

### Exercise 8.13 ⭐⭐ — Lenth's method (section 8.3)

An unreplicated $2^3$ design gives the seven effects $12.0$, $-1.0$, $0.5$, $8.0$, $-0.8$, $0.4$, $0.6$. Compute Lenth's $s_0$ and PSE, and say which effects are active (margin of error $ME=t_{0.975;\,7/3}\times\text{PSE}$).

## Solutions

### Solution 8.1

(a) The experimental unit is **the week** (all the visitors of a given week see the same version): the experiment has only **two units**, one per treatment. (b) First, the version is **confounded with the week**: if week 1 contains a holiday or a promotion, we will credit A with what comes from the period; second, there is **no replication**: we cannot estimate the noise between weeks, so no test is possible. (c) A **block** design: take 8 weeks, for example; **within each week** (the block), show A on three or four days and B on the others, **drawing the days at random**; if possible, show A and B at the same time to visitors drawn at random (the unit then becomes the visitor, which is finer, and replication is immediate). We compare A and B **within each week** (paired test), which removes the week effect, and we have several replicates to estimate the noise.

### Solution 8.2

Means: $50$, $56$, $62$; grand mean $56$. $SS_B=4\left[(50-56)^2+0+(62-56)^2\right]=4\times72=288$. In each group, the sum of squared deviations is $4+4+0+0=8$ (group 1), $0+4+4+0=8$ (group 2), $0+4+4+0=8$ (group 3): $SS_W=24$. Degrees of freedom: $k-1=2$ and $N-k=12-3=9$. $MS_B=144$, $MS_W=24/9\approx2.667$ and $F=144/2.667=54$. This is far above the threshold of the $\mathcal F(2,9)$ distribution (4.26 at 5%, and $p\approx10^{-5}$): the suppliers clearly differ.

```python
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.formula.api as smf
from statsmodels.stats.anova import anova_lm

dat = {"S1": [52, 48, 50, 50], "S2": [56, 58, 54, 56], "S3": [62, 60, 64, 62]}
y = np.array(list(dat.values()), dtype=float)
k, n = y.shape
mg = y.mean()
SSB = n * ((y.mean(axis=1) - mg) ** 2).sum()
SSW = ((y - y.mean(axis=1, keepdims=True)) ** 2).sum()
MSB, MSW = SSB / (k - 1), SSW / (k * n - k)
print("means:", y.mean(axis=1), "; grand mean:", mg)
print(f"SSB = {SSB:.0f}, SSW = {SSW:.0f}, MSB = {MSB:.0f}, MSW = {MSW:.3f}, F = {MSB / MSW:.1f}")
print(f"F(2, 9) threshold at 5% = {stats.f.ppf(0.95, k - 1, k * n - k):.2f}; p = {stats.f.sf(MSB / MSW, k - 1, k * n - k):.1e}")
```
<!--output-->
```text
means: [50. 56. 62.] ; grand mean: 56.0
SSB = 288, SSW = 24, MSB = 144, MSW = 2.667, F = 54.0
F(2, 9) threshold at 5% = 4.26; p = 9.7e-06
```

### Solution 8.3

$\eta^2=SS_B/SS_T=288/312\approx0.923$: the supplier explains 92% of the variance.

$$\omega^2=\frac{SS_B-(k-1)MS_W}{SS_T+MS_W}=\frac{288-2\times2.667}{312+2.667}\approx0.898.$$

$\omega^2<\eta^2$ because $\eta^2$ credits the factor with a share of the **sampling noise** (even with no real effect, $SS_B>0$ in general); $\omega^2$ subtracts this expected share, $(k-1)MS_W$, and is therefore less optimistic.

```python
SST = SSB + SSW
print(f"eta² = {SSB / SST:.4f}; omega² = {(SSB - (k - 1) * MSW) / (SST + MSW):.4f}")
long = pd.DataFrame({"supplier": np.repeat(list(dat), n), "resistance": y.ravel()})
mod = smf.ols("resistance ~ supplier", data=long).fit()          # (the text column is treated as a factor)
print(f"regression: F = {mod.fvalue:.1f}, R² = {mod.rsquared:.4f} (= eta²)")
```
<!--output-->
```text
eta² = 0.9231; omega² = 0.8983
regression: F = 54.0, R² = 0.9231 (= eta²)
```

### Solution 8.4

$MS_W=2.667$, $n=4$: $\sqrt{MS_W/n}=\sqrt{0.667}\approx0.816$, so $\text{HSD}=3.95\times0.816\approx3.22$ N. The differences in means are $|56-50|=6$, $|62-56|=6$ and $|62-50|=12$, all greater than 3.22: **all three suppliers differ from one another**, the third being the most resistant. Three Student tests at 5% would give an overall risk of a false alarm close to $1-0.95^3\approx14\%$; Tukey controls this risk at 5% for the comparisons **as a whole**.

```python
from statsmodels.stats.multicomp import pairwise_tukeyhsd
q = stats.studentized_range.ppf(0.95, k, k * n - k)
print(f"q = {q:.3f}; HSD = {q * np.sqrt(MSW / n):.2f}")
res = pairwise_tukeyhsd(long["resistance"], long["supplier"])
print(pd.DataFrame(res._results_table.data[1:], columns=res._results_table.data[0]).round(3).to_string(index=False))
```
<!--output-->
```text
q = 3.948; HSD = 3.22
group1 group2  meandiff  p-adj  lower  upper  reject
    S1     S2       6.0  0.002  2.776  9.224    True
    S1     S3      12.0  0.000  8.776 15.224    True
    S2     S3       6.0  0.002  2.776  9.224    True
```

### Solution 8.5

Block means: $13$, $23.5$, $33$; treatment means: $20.33$, $24$, $22.0$, $26.33$; grand mean $23.17$.

(a) $SS_{\text{blocks}}=4\sum(\bar y_{j}-\bar y)^2$, $SS_{\text{treat}}=3\sum(\bar y_i-\bar y)^2$, and $SS_E$ by subtraction, with $2$, $3$ and $(2)(3)=6$ degrees of freedom; we get $SS_{\text{blocks}}\approx800.7$, $SS_{\text{treat}}\approx60.3$ and $SS_E\approx2.67$ (they add up to the total sum of squares, check it).

(b) With the blocks: $F=\dfrac{60.3/3}{2.67/6}\approx45.3$, highly significant ($p=0.0002$). Without the blocks, the residual absorbs the variability between weeks: $F=\dfrac{60.3/3}{(800.7+2.67)/8}\approx0.20$ ($p=0.89$), no visible effect.

(c) The weeks differ enormously (13, 23.5, 33), while the treatments differ little: the "week" factor dominates, and without the blocks, the treatment effect is invisible.

```python
Y = np.array([[10, 14, 12, 16], [20, 25, 22, 27], [31, 33, 32, 36]], dtype=float)     # rows = blocks
b, t = Y.shape
mg = Y.mean()
SSbl = t * ((Y.mean(axis=1) - mg) ** 2).sum()
SStr = b * ((Y.mean(axis=0) - mg) ** 2).sum()
SSe = ((Y - Y.mean(axis=1, keepdims=True) - Y.mean(axis=0, keepdims=True) + mg) ** 2).sum()
print(f"SS blocks = {SSbl:.1f} (df {b - 1}); SS treatments = {SStr:.1f} (df {t - 1}); SS error = {SSe:.2f} (df {(b - 1) * (t - 1)})")
F_with = (SStr / (t - 1)) / (SSe / ((b - 1) * (t - 1)))
F_without = (SStr / (t - 1)) / ((SSbl + SSe) / (b * t - t))
print(f"treatment F with blocks    = {F_with:.2f} (p = {stats.f.sf(F_with, t - 1, (b - 1) * (t - 1)):.4f})")
print(f"treatment F without blocks = {F_without:.2f} (p = {stats.f.sf(F_without, t - 1, b * t - t):.4f})")
```
<!--output-->
```text
SS blocks = 800.7 (df 2); SS treatments = 60.3 (df 3); SS error = 2.67 (df 6)
treatment F with blocks    = 45.25 (p = 0.0002)
treatment F without blocks = 0.20 (p = 0.8933)
```

### Solution 8.6

$\text{effect}(A)=\frac{(30+15)-(20+25)}{2}=0$; $\text{effect}(B)=\frac{(25+15)-(20+30)}{2}=-5$; $\text{AB}=\frac{(15-25)-(30-20)}{2}=-10$. The main effect of A is zero **because two effects of opposite sign cancel out**: A **raises** the response by $10$ when B is low ($20\to30$) and **lowers** it by $10$ when B is high ($25\to15$). A therefore has a major influence, but it **depends** on B: this is exactly the trap of an interaction that cancels a main effect. The best setting is $(A+,B-)$, with $30$.

```python
m = {("-", "-"): 20, ("+", "-"): 30, ("-", "+"): 25, ("+", "+"): 15}
eff_A = ((m[("+", "-")] + m[("+", "+")]) - (m[("-", "-")] + m[("-", "+")])) / 2
eff_B = ((m[("-", "+")] + m[("+", "+")]) - (m[("-", "-")] + m[("+", "-")])) / 2
eff_AB = ((m[("+", "+")] - m[("-", "+")]) - (m[("+", "-")] - m[("-", "-")])) / 2
print("A =", eff_A, "; B =", eff_B, "; AB =", eff_AB, "; best setting:", max(m, key=m.get))
```
<!--output-->
```text
A = 0.0 ; B = -5.0 ; AB = -10.0 ; best setting: ('+', '-')
```

### Solution 8.7

Mean $=116/8=14.5$. Effects (contrast / 4):

- $A=(14+20+15+21-10-12-11-13)/4=24/4=6$;
- $B=(12+20+13+21-10-14-11-15)/4=16/4=4$;
- $C=(11+15+13+21-10-14-12-20)/4=4/4=1$;
- $AB$, with $+$ signs for $(1),ab,c,abc$: $(10+20+11+21-14-12-15-13)/4=8/4=2$;
- $AC=BC=ABC=0$.

The nonzero effects are therefore A, B, C and AB, with $A>B>AB>C$.

```python
def yates(y):
    col = np.array(y, float)
    for _ in range(int(np.log2(len(y)))):
        col = np.concatenate([col[0::2] + col[1::2], col[1::2] - col[0::2]])
    return col

y = [10, 14, 12, 20, 11, 15, 13, 21]
contr = yates(y)
names = ["I", "A", "B", "AB", "C", "AC", "BC", "ABC"]
print({name: float(v) for name, v in zip(names, np.round(np.r_[contr[0] / 8, contr[1:] / 4], 2))})
```
<!--output-->
```text
{'I': 14.5, 'A': 6.0, 'B': 4.0, 'AB': 2.0, 'C': 1.0, 'AC': 0.0, 'BC': 0.0, 'ABC': 0.0}
```

### Solution 8.8

(a) $N=8r$, so the standard error of an effect is $\text{SE}=2\sigma/\sqrt{8r}=6/\sqrt{8r}$. (b) With the normal approximation, a power of 80% requires $\Delta/\text{SE}\approx1.96+0.84=2.8$, so $\text{SE}\le4/2.8=1.43$ and $8r\ge(6/1.43)^2\approx17.6$, hence $r\ge2.2$: about **3 replicates**. (c) With the Student distribution, which has few degrees of freedom when $r$ is small (8 for $r=2$), a little more margin is needed. The exact calculation confirms what the approximation announces:

```python
sigma, delta = 3.0, 4.0
for r in (2, 3, 4):
    N = 8 * r
    dof = N - 8
    se = 2 * sigma / np.sqrt(N)
    threshold = stats.t.ppf(0.975, dof)
    power = stats.nct.sf(threshold, dof, delta / se) + stats.nct.cdf(-threshold, dof, delta / se)
    print(f"r = {r}: N = {N}, SE = {se:.3f}, df = {dof}, power = {power:.3f}")
```
<!--output-->
```text
r = 2: N = 16, SE = 1.500, df = 8, power = 0.648
r = 3: N = 24, SE = 1.225, df = 16, power = 0.865
r = 4: N = 32, SE = 1.061, df = 24, power = 0.951
```

The power is $65\%$ for $r=2$, $86.5\%$ for $r=3$ and $95\%$ for $r=4$: the 80% threshold is reached from $r=3$ (24 runs), as the normal approximation announced. The Student distribution, which accounts for the small number of degrees of freedom of the pure error, makes the exact calculation a little more demanding for small values of $r$.

### Solution 8.9

(a) $D=ABC\Rightarrow I=ABCD$. A single word of 4 letters: **resolution IV**. $AB=AB\cdot ABCD=CD$. (b) $D=AB\Rightarrow I=ABD$ (a word of 3 letters): **resolution III**; $AB=AB\cdot ABD=D$: the AB interaction is confounded with the **main effect of D**, which is the worst case; moreover, $A=BD$ and $B=AD$. (c) The first one: for the same number of runs, resolution IV guarantees that the main effects are confounded only with three-factor interactions; resolution III confounds them with two-factor interactions, which are often not negligible.

```python
def product(u, v):
    return "".join(sorted(set(u) ^ set(v)))
for gen, words in [("D = ABC", ["ABCD"]), ("D = AB", ["ABD"])]:
    print(f"{gen}: I = {' = '.join(words)}; resolution {min(len(w) for w in words)}; "
          f"AB = {' = '.join(product('AB', w) for w in words)}; A = {' = '.join(product('A', w) for w in words)}")
```
<!--output-->
```text
D = ABC: I = ABCD; resolution 4; AB = CD; A = BCD
D = AB: I = ABD; resolution 3; AB = D; A = BD
```

### Solution 8.10

(a) The generating words: $E=ABC\Rightarrow I=ABCE$; $F=BCD\Rightarrow I=BCDF$. Their product is also a word: $ABCE\cdot BCDF=A\,D\,E\,F$ (the shared letters B and C cancel). Complete relation: $I=ABCE=BCDF=ADEF$. (b) Words of length 4, 4 and 4: **resolution IV**. (c) $A=A\cdot ABCE=BCE$; $A\cdot BCDF=ABCDF$; $A\cdot ADEF=DEF$: $A=BCE=ABCDF=DEF$ (effects of order 3 or more: **A is clear**). $AB=CE=ACDF=BDEF$. (d) No: $AB$ is confounded with $CE$ (through the word $ABCE$): at resolution IV, some two-factor interactions are confounded with each other; to separate them, we would need a resolution V design (more runs) or a well-chosen fold-over.

```python
words = ["ABCE", "BCDF", product("ABCE", "BCDF")]
print("defining relation: I = " + " = ".join(words))
for e in ["A", "AB"]:
    print(f"{e} = " + " = ".join(product(e, w) for w in words))
```
<!--output-->
```text
defining relation: I = ABCE = BCDF = ADEF
A = BCE = ABCDF = DEF
AB = CE = ACDF = BDEF
```

### Solution 8.11

(a) $b=(4,2)^\top$ and $B=\begin{pmatrix}-3&0.5\\0.5&-1\end{pmatrix}$ (the cross term $1\cdot x_1x_2$ is split into $0.5+0.5$). $\det B=3-0.25=2.75$ and $B^{-1}=\frac1{2.75}\begin{pmatrix}-1&-0.5\\-0.5&-3\end{pmatrix}$, so $B^{-1}b=\frac1{2.75}(-5,-8)^\top$ and $x_s=-\tfrac12B^{-1}b\approx(0.909,\ 1.455)$. The predicted response is
$$\hat y_s=70+\tfrac12b^\top x_s=70+\tfrac12(4\times0.909+2\times1.455)\approx73.27.$$

(b) The trace of $B$ is $-4$ and its determinant $2.75>0$: the eigenvalues are $\frac{-4\pm\sqrt{16-11}}{2}\approx-0.88$ and $-3.12$, **both negative**: it is a **maximum**.

(c) The distance from the center is $\sqrt{0.909^2+1.455^2}\approx1.72$, **greater** than the radius $\sqrt2\approx1.41$ of the axial points: the peak is **outside the experimental region**. This is an extrapolation: we should not trust it, but move the design in that direction and start again.

```python
b2 = np.array([4.0, 2.0])
B2 = np.array([[-3.0, 0.5], [0.5, -1.0]])
xs = -0.5 * np.linalg.solve(B2, b2)
print("stationary point:", xs.round(3), "; response:", round(70 + 0.5 * b2 @ xs, 2))
print("eigenvalues of B:", np.linalg.eigvalsh(B2).round(2))
print(f"distance from the center = {np.linalg.norm(xs):.2f}; radius of the region (axial points) = {np.sqrt(2):.2f}")
```
<!--output-->
```text
stationary point: [0.909 1.455] ; response: 73.27
eigenvalues of B: [-3.12 -0.88]
distance from the center = 1.72; radius of the region (axial points) = 1.41
```

### Solution 8.12

In a completely randomized design, each unit comes from a different block: the variability between blocks (standard deviation 30) adds to the noise (10), giving a standard deviation of $\sqrt{30^2+10^2}\approx31.6$ per unit. The standard error of the difference between two means of 6 units is $31.6\sqrt{2/6}\approx18.3$, for an effect of $15$: the signal-to-noise ratio is about $0.8$ and the test has little power. In the block design, the **difference** between the two treatments within the same block removes the block effect: the standard deviation of one difference is $10\sqrt2\approx14.1$, and the standard error of the mean of the 6 differences is $14.1/\sqrt6\approx5.8$, a signal-to-noise ratio of $2.6$: much better. The simulation puts figures on it.

```python
rng = np.random.default_rng(90)
effect, sig, sig_block, n_per_treat, n_sim = 15.0, 10.0, 30.0, 6, 3000
rej_crd, rej_blocks = 0, 0
for _ in range(n_sim):
    # (a) completely randomized design: 12 units, each with ITS OWN block effect (independent)
    y1 = rng.normal(0, sig_block, n_per_treat) + rng.normal(0, sig, n_per_treat)
    y2 = effect + rng.normal(0, sig_block, n_per_treat) + rng.normal(0, sig, n_per_treat)
    rej_crd += stats.ttest_ind(y2, y1).pvalue < 0.05
    # (b) block design: 6 blocks, one unit of each treatment per block (the block effect is SHARED)
    blocks = rng.normal(0, sig_block, n_per_treat)
    z1 = blocks + rng.normal(0, sig, n_per_treat)
    z2 = blocks + effect + rng.normal(0, sig, n_per_treat)
    rej_blocks += stats.ttest_rel(z2, z1).pvalue < 0.05
print(f"power, completely randomized design (Student, 6 against 6): {rej_crd / n_sim:.3f}")
print(f"power, block design (paired Student, 6 blocks)            : {rej_blocks / n_sim:.3f}")
```
<!--output-->
```text
power, completely randomized design (Student, 6 against 6): 0.112
power, block design (paired Student, 6 blocks)            : 0.552
```

Both designs use **the same number of units** (12) and the same effect, but the block design detects it in about 55% of the experiments, against about 11% for the completely randomized design: five times the power, obtained **without a single extra unit**, simply by organizing the experiment. (A trap to avoid: if we applied a two-sample Student test to data **paired by a shared block**, we would be treating correlated measurements as independent; the test would become too conservative, with a power even below its 5% level. That is an error of analysis, not a completely randomized design.)

### Solution 8.13

Sorted absolute values: $0.4$, $0.5$, $0.6$, $0.8$, $1.0$, $8.0$, $12.0$; median $=0.8$, so $s_0=1.5\times0.8=1.2$ and the cutoff is $2.5\,s_0=3.0$. We keep only the $|c|<3$: $0.4$, $0.5$, $0.6$, $0.8$, $1.0$, with median $0.6$: $\text{PSE}=1.5\times0.6=0.9$. With $d=7/3\approx2.33$ degrees of freedom, $t_{0.975}\approx3.76$ (very large, for want of degrees of freedom): $ME\approx3.39$. The effects $12$ and $8$ far exceed the margin; the other five come nowhere near it: **two active effects**.

```python
c = np.array([12.0, -1.0, 0.5, 8.0, -0.8, 0.4, 0.6])
a = np.abs(c)
s0 = 1.5 * np.median(a)
pse = 1.5 * np.median(a[a < 2.5 * s0])
d = len(c) / 3
ME = stats.t.ppf(0.975, d) * pse
print(f"s0 = {s0:.2f}; PSE = {pse:.2f}; d = {d:.2f}; t = {stats.t.ppf(0.975, d):.2f}; ME = {ME:.2f}")
print("active effects (|c| > ME):", c[a > ME])
```
<!--output-->
```text
s0 = 1.20; PSE = 0.90; d = 2.33; t = 3.76; ME = 3.39
active effects (|c| > ME): [12.  8.]
```


---

# Chapter 9: ➕ Spatial Statistics — exercises and applications

> 🧭 This workbook chapter goes with chapter 9 of the book. It contains the **full code** that the book runs "behind the scenes" (seven guided applications, which rebuild step by step the distances, Moran's I and Geary's C, the variogram, kriging and the point processes), then **twelve solved exercises**. No mapping library: NumPy, SciPy, matplotlib (and `mgcv` in R for one comparison). The data are **simulated** and the setting is a **fictional region** (invented cities, zones and coordinates). The files are in `data/`: `ch09-zones.csv` and `ch09-deliveries.csv`, generated by `build/data_ch09.py`, and the volume's `customers.csv`.
>
> The file runs **in one go, from top to bottom**: the functions defined in one application are used in the following ones and in the solutions. If you work in a notebook, run the cells in order. ⭐ = direct application, ⭐⭐ = requires some reasoning, ⭐⭐⭐ = synthesis.

## Applications

### Application 9.1 — Distances and maps (section 9.1)

**Goal.** Locate cities by their coordinates, compute distances on the sphere (haversine), measure the error of two shortcuts, and draw maps without a base map.

**Step 1: the cities and the haversine formula.** Ten fictional cities; the function accepts arrays thanks to NumPy broadcasting.

```python
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

cities = pd.DataFrame({
    "city": ["City A", "City B", "City C", "City D", "City E", "City F", "City G", "City H", "City I", "City J"],
    "lat":  [47.30, 46.90, 46.40, 45.80, 45.30, 44.70, 47.00, 46.00, 45.20, 44.30],
    "lon":  [ 3.20,  4.60,  3.60,  4.90,  3.40,  5.30,  6.40,  6.70,  6.60,  3.70],
})
```

```python
R = 6371.0   # mean radius of the Earth, in km

def haversine(lat1, lon1, lat2, lon2):
    """Great-circle distance in km (arguments in degrees; NumPy broadcasts over arrays)."""
    p1, p2 = np.radians(lat1), np.radians(lat2)
    a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(np.radians(lon2 - lon1) / 2) ** 2
    return 2 * R * np.arcsin(np.sqrt(a))

print("1 degree of latitude          :", round(float(haversine(46.0, 4.0, 47.0, 4.0)), 1), "km")
print("1 degree of longitude at 45° N:", round(float(haversine(45.0, 4.0, 45.0, 5.0)), 1), "km")
print("City A - City B               :", round(float(haversine(47.30, 3.20, 46.90, 4.60)), 1), "km  (by hand: 114.9)")
```
<!--output-->
```text
1 degree of latitude          : 111.2 km
1 degree of longitude at 45° N: 78.6 km
City A - City B               : 114.9 km  (by hand: 114.9)
```

**Step 2: the distance matrix.** Turning the vectors into columns and rows computes the $10\times10$ pairs at once. The matrix is symmetric, with a zero diagonal; the largest distance is between G and J (366 km), the smallest between H and I (89 km).

```python
lat, lon = cities["lat"].to_numpy(), cities["lon"].to_numpy()
D = haversine(lat[:, None], lon[:, None], lat[None, :], lon[None, :])     # (10, 10)
letters = [c[-1] for c in cities["city"]]
print(pd.DataFrame(D.round(0).astype(int), index=letters, columns=letters).to_string())
print("symmetric matrix:", np.allclose(D, D.T), "| zero diagonal:", np.allclose(np.diag(D), 0))
```
<!--output-->
```text
     A    B    C    D    E    F    G    H    I    J
A    0  115  105  211  223  331  244  304  350  336
B  115    0   94  124  201  251  137  189  244  297
C  105   94    0  120  123  231  224  243  268  234
D  211  124  120    0  129  126  176  141  148  192
E  223  201  123  129    0  164  299  268  251  114
F  331  251  231  126  164    0  270  181  116  134
G  244  137  224  176  299  270    0  114  201  366
H  304  189  243  141  268  181  114    0   89  302
I  350  244  268  148  251  116  201   89    0  250
J  336  297  234  192  114  134  366  302  250    0
symmetric matrix: True | zero diagonal: True
```

**Step 3: the error of the shortcuts.** (a) Treating degrees as equal units; (b) the equirectangular projection centered on the mean latitude $\varphi_0$. Shortcut (a) is off by 1% to 46% depending on the direction of the trip, shortcut (b) by less than 2.5%.

```python
def naive(lat1, lon1, lat2, lon2):
    return 111.19 * np.hypot(lat2 - lat1, lon2 - lon1)

def equirect(lat1, lon1, lat2, lon2, lat0):
    c = np.cos(np.radians(lat0))
    return R * np.radians(1) * np.hypot(lat2 - lat1, (lon2 - lon1) * c)

lat0 = cities["lat"].mean()
pairs = [("City A", "City B"), ("City A", "City J"), ("City A", "City G"), ("City G", "City J"), ("City C", "City H")]
rows = []
for a, b in pairs:
    ra, rb = cities.set_index("city").loc[a], cities.set_index("city").loc[b]
    true = float(haversine(ra.lat, ra.lon, rb.lat, rb.lon))
    n = float(naive(ra.lat, ra.lon, rb.lat, rb.lon))
    e = float(equirect(ra.lat, ra.lon, rb.lat, rb.lon, lat0))
    rows.append({"pair": f"{a[-1]}-{b[-1]}", "haversine_km": true, "raw_degrees_km": n, "error_%": 100 * (n / true - 1),
                 "equirect_km": e, "error_eq_%": 100 * (e / true - 1)})
print(pd.DataFrame(rows).round(1).to_string(index=False))
```
<!--output-->
```text
pair  haversine_km  raw_degrees_km  error_%  equirect_km  error_eq_%
 A-B         114.9           161.9     40.9        117.1         1.9
 A-J         335.8           338.2      0.7        335.8        -0.0
 A-G         244.3           357.4     46.3        249.9         2.3
 G-J         366.3           424.6     15.9        365.8        -0.1
 C-H         242.7           347.5     43.2        244.0         0.6
```

**Step 4: a map with proportional symbols.** The area of the disks is proportional to the number of customers (Cities A to E in the `customers.csv` file). On the left, degrees are drawn as equal units; on the right, the aspect ratio $1/\cos\varphi_0$ restores the proportions.

```python
customers = pd.read_csv("data/customers.csv")
by_city = customers.groupby("city").agg(customers=("customer_id", "size"), spend=("annual_spend", "mean")).round(1)
print(by_city.to_string())

city_map = cities.merge(by_city, left_on="city", right_index=True, how="left")   # F to J: no customers in this file
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
```
<!--output-->
```text
              customers  spend
city                          
Another city        301  274.0
City A              208  217.9
City B              252  243.6
City C              282  245.6
City D              337  247.0
City E              620  245.5
```

```python
fig, axes = plt.subplots(1, 2, figsize=(10.5, 5.2))
for ax, title, corrected in zip(axes, ["Degrees treated as equal units", "Corrected aspect (1 / cos of the latitude)"], [False, True]):
    ax.scatter(city_map["lon"], city_map["lat"], s=18, color=ORANGE, zorder=3)
    ax.scatter(city_map["lon"], city_map["lat"], s=city_map["customers"].fillna(0) * 1.5, color=BLUE, alpha=0.35, zorder=2)
    for _, r in city_map.iterrows():
        ax.annotate(r["city"][-1], (r["lon"], r["lat"]), xytext=(6, 5), ha="left", textcoords="offset points", fontsize=9)
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("longitude (°E)")
    ax.set_xlim(2.4, 7.6)
    ax.set_ylim(43.8, 47.8)
    ax.set_aspect(1 / np.cos(np.radians(lat0)) if corrected else 1.0)
axes[0].set_ylabel("latitude (°N)")
plt.tight_layout()
plt.savefig("figures/ch09-city-map.png", dpi=200, bbox_inches="tight")
```

**Step 5: the two datasets of the chapter, side by side.** A choropleth map for the zones (areal data) and a colored scatter plot for the deliveries (geostatistical data).

```python
zones = pd.read_csv("data/ch09-zones.csv")
deliv = pd.read_csv("data/ch09-deliveries.csv")
print("zones:", zones.shape, "| deliveries:", deliv.shape)
print(deliv["delivery_days"].describe().round(2).to_string())
```
<!--output-->
```text
zones: (144, 8) | deliveries: (200, 4)
count    200.00
mean       4.27
std        1.10
min        1.59
25%        3.62
50%        4.26
75%        5.07
max        7.53
```

```python
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.6))
grid = zones["sales_per_capita"].to_numpy().reshape(12, 12)               # one cell = 5 km x 5 km
im = ax1.imshow(grid, origin="lower", extent=(0, 60, 0, 60), cmap="Blues")
ax1.set_title("Sales per capita ($) by zone")
ax1.set_xlabel("x (km)"); ax1.set_ylabel("y (km)")
fig.colorbar(im, ax=ax1, shrink=0.8, label="$ per capita")

sc = ax2.scatter(deliv["x"], deliv["y"], c=deliv["delivery_days"], cmap="Oranges", s=46, edgecolor="#555555", linewidth=0.3)
ax2.set_title("Delivery time (days) at 200 addresses")
ax2.set_xlabel("x (km)"); ax2.set_ylabel("y (km)")
ax2.set_aspect("equal")
fig.colorbar(sc, ax=ax2, shrink=0.8, label="days")
plt.tight_layout()
plt.savefig("figures/ch09-chapter-data.png", dpi=200, bbox_inches="tight")
```

**Going further.** Replace the straight-line distance with an invented (non-symmetric) matrix of travel times and redo the calculations: which properties of distances are essential to the tools of the chapter?

### Application 9.2 — Sales by zone: Moran, Geary and local indicators (section 9.2)

**Goal.** Build the neighborhood matrices, program Moran's I (checked by hand on a $3\times3$ grid), test it with a normal approximation and by permutations, measure its sensitivity to the choice of $W$, then compute Geary's C and the local indicators (LISA) with the Benjamini–Hochberg correction.

**Step 1: the $3\times3$ grid and row standardization.** The corners have 2 neighbors, the edges 3, the center 4: $S_0=24$.

```python
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

def rook_contiguity(n_rows, n_cols):
    """Binary matrix of neighbors that share a side (up, down, left, right)."""
    n = n_rows * n_cols
    W = np.zeros((n, n))
    for i in range(n_rows):
        for j in range(n_cols):
            for di, dj in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                if 0 <= i + di < n_rows and 0 <= j + dj < n_cols:
                    W[i * n_cols + j, (i + di) * n_cols + (j + dj)] = 1
    return W

W3 = rook_contiguity(3, 3)
print(W3.astype(int))
print("number of neighbors per zone:", W3.sum(axis=1).astype(int))
print("S0 (sum of all the weights):", int(W3.sum()))
```
<!--output-->
```text
[[0 1 0 1 0 0 0 0 0]
 [1 0 1 0 1 0 0 0 0]
 [0 1 0 0 0 1 0 0 0]
 [1 0 0 0 1 0 1 0 0]
 [0 1 0 1 0 1 0 1 0]
 [0 0 1 0 1 0 0 0 1]
 [0 0 0 1 0 0 0 1 0]
 [0 0 0 0 1 0 1 0 1]
 [0 0 0 0 0 1 0 1 0]]
number of neighbors per zone: [2 3 2 3 4 3 2 3 2]
S0 (sum of all the weights): 24
```

```python
def standardize_rows(W):
    """Row standardization: each row sums to 1 (rows of zeros are left untouched)."""
    s = W.sum(axis=1, keepdims=True)
    return np.divide(W, s, out=np.zeros_like(W), where=s > 0)

W3s = standardize_rows(W3)
print(np.round(W3s[4], 2), "<- row of the center: 1/4 for each of its 4 neighbors")
print("sum of each row:", W3s.sum(axis=1))
```
<!--output-->
```text
[0.   0.25 0.   0.25 0.   0.25 0.   0.25 0.  ] <- row of the center: 1/4 for each of its 4 neighbors
sum of each row: [1. 1. 1. 1. 1. 1. 1. 1. 1.]
```

**Step 2: Moran's I.** On the progression 1..9 we recover the hand result $I=0.5$, and on the checkerboard $-1$; with standardized weights, $0.556$. The expected value under chance is $-1/(n-1)=-0.125$.

```python
def moran(y, W):
    """Moran's I of y for the weight matrix W (standardized or not)."""
    z = np.asarray(y, dtype=float) - np.mean(y)
    return len(z) / W.sum() * (z @ W @ z) / (z @ z)

progression = np.arange(1, 10)
checkerboard = np.array([1, 9, 1, 9, 1, 9, 1, 9, 1], dtype=float)
print("progression 1..9, binary weights      :", round(moran(progression, W3), 4))
print("checkerboard,     binary weights      :", round(moran(checkerboard, W3), 4))
print("progression 1..9, standardized weights:", round(moran(progression, W3s), 4))
print("E[I] without autocorrelation, n = 9   :", round(-1 / (9 - 1), 4))
```
<!--output-->
```text
progression 1..9, binary weights      : 0.5
checkerboard,     binary weights      : -1.0
progression 1..9, standardized weights: 0.5556
E[I] without autocorrelation, n = 9   : -0.125
```

**Step 3: the generator of the sales (spatial autoregressive model).** We propagate independent noise with $z=(I-\rho W)^{-1}e$ and $\rho=0.9$; the result is identical to the file provided. The variable `sales_noise` has no spatial structure: it is the control.

```python
def queen_contiguity(n_rows, n_cols):
    """Neighbors that share a side or a corner (8 directions)."""
    n = n_rows * n_cols
    W = np.zeros((n, n))
    for i in range(n_rows):
        for j in range(n_cols):
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    if (di, dj) != (0, 0) and 0 <= i + di < n_rows and 0 <= j + dj < n_cols:
                        W[i * n_cols + j, (i + di) * n_cols + (j + dj)] = 1
    return W
```

*The generator itself:*

```python
def zone_grid(seed=9, n_rows=12, n_cols=12, rho=0.9):
    rng = np.random.default_rng(seed)
    W = standardize_rows(queen_contiguity(n_rows, n_cols))
    n = n_rows * n_cols
    e = rng.normal(size=n)
    z = np.linalg.solve(np.eye(n) - rho * W, e)               # z = (I - rho W)^-1 e
    pop = np.round(rng.lognormal(8.5, 0.5, n)).astype(int)
    row, col = np.divmod(np.arange(n), n_cols)
    return pd.DataFrame({"id": np.arange(n), "row": row, "col": col, "x": col * 5.0 + 2.5, "y": row * 5.0 + 2.5,
                         "population": pop, "sales_per_capita": np.round(50 + 8 * z, 2),
                         "sales_noise": np.round(rng.normal(50, 8, n), 2)})

zones = zone_grid()
file = pd.read_csv("data/ch09-zones.csv")
print("identical to the file provided:", np.allclose(zones[["sales_per_capita", "sales_noise"]], file[["sales_per_capita", "sales_noise"]]))
print(zones[["sales_per_capita", "sales_noise"]].describe().round(2).to_string())
```
<!--output-->
```text
identical to the file provided: True
       sales_per_capita  sales_noise
count            144.00       144.00
mean              52.89        50.22
std               13.51         8.15
min               19.29        29.97
25%               44.29        43.90
50%               53.43        50.36
75%               62.67        56.50
max               81.49        71.64
```

**Step 4: Moran's test, with the normal formula and by permutations.** For `sales_per_capita`: $I=0.621$, $z=14.2$, permutation p-value $10^{-4}$ (the minimum with 9,999 permutations); for the control: $I=-0.021$, p-value $0.61$.

```python
W = standardize_rows(queen_contiguity(12, 12))
n = len(zones)

def weight_sums(W):
    S0 = W.sum()
    S1 = 0.5 * ((W + W.T) ** 2).sum()
    S2 = ((W.sum(axis=1) + W.sum(axis=0)) ** 2).sum()
    return S0, S1, S2

def moran_normal(y, W):
    """I, E[I], standard deviation under normality and z_I."""
    n = len(y)
    S0, S1, S2 = weight_sums(W)
    E = -1 / (n - 1)
    var = (n**2 * S1 - n * S2 + 3 * S0**2) / ((n**2 - 1) * S0**2) - E**2
    I = moran(y, W)
    return I, E, np.sqrt(var), (I - E) / np.sqrt(var)
```

*The permutation test, then both tests applied to the two variables:*

```python
def moran_permutations(y, W, B=9999, seed=1):
    """B values of I obtained by shuffling y over the zones."""
    rng = np.random.default_rng(seed)
    z = np.asarray(y, dtype=float) - np.mean(y)
    idx = np.argsort(rng.random((B, len(z))), axis=1)          # B permutations of 0..n-1
    Z = z[idx]                                                  # each row is a shuffle of z
    return len(z) / W.sum() * (((Z @ W) * Z).sum(axis=1)) / (z @ z)

rows = []
for name in ["sales_per_capita", "sales_noise"]:
    y = zones[name].to_numpy()
    I, E, sd, zI = moran_normal(y, W)
    sim = moran_permutations(y, W)
    p_perm = (1 + (sim >= I).sum()) / (len(sim) + 1)
    rows.append({"variable": name, "I": I, "E[I]": E, "std_dev": sd, "z": zI, "p_normal": stats.norm.sf(zI),
                 "p_permutation": p_perm, "sd_perm": sim.std()})
res = pd.DataFrame(rows)
with pd.option_context("display.float_format", "{:.4g}".format, "display.width", 150):
    print(res.to_string(index=False))
```
<!--output-->
```text
        variable       I      E[I]  std_dev       z  p_normal  p_permutation  sd_perm
sales_per_capita  0.6207 -0.006993  0.04429   14.17 6.802e-46         0.0001  0.04468
     sales_noise -0.0214 -0.006993  0.04429 -0.3253    0.6275         0.6132  0.04445
```

**Step 5: the Moran scatter plot** ($Wz$ against $z$; the slope is $I$) and the distribution of $I$ obtained by shuffling the values.

```python
BLUE, ORANGE, AQUA, RED = "#2a78d6", "#eb6834", "#1baf7a", "#e34948"
y = zones["sales_per_capita"].to_numpy()
zc = y - y.mean()
lag = W @ zc
I_obs = moran(y, W)
sim = moran_permutations(y, W)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.4))
ax1.scatter(zc, lag, s=16, color=BLUE, alpha=0.7)
slope, intercept = np.polyfit(zc, lag, 1)
xs = np.array([zc.min(), zc.max()])
ax1.plot(xs, slope * xs + intercept, color=ORANGE, lw=2)
ax1.axhline(0, color="#999999", lw=0.8); ax1.axvline(0, color="#999999", lw=0.8)
ax1.set_xlabel("deviation of the zone from the mean  z"); ax1.set_ylabel("average deviation of its neighbors  W z")
ax1.set_title(f"Moran scatter plot (slope = I = {slope:.3f})")
```

*The permutation distribution of $I$:*

```python
ax2.hist(sim, bins=50, color="#b9d0f0", edgecolor="white")
ax2.axvline(I_obs, color=ORANGE, lw=2)
ax2.annotate(f"observed I = {I_obs:.3f}", (I_obs, 400), xytext=(-8, 0), textcoords="offset points", ha="right", color=ORANGE)
ax2.set_xlabel("I after shuffling the values (9999 permutations)"); ax2.set_ylabel("count")
ax2.set_title("What chance would produce")
plt.tight_layout()
plt.savefig("figures/ch09-moran.png", dpi=200, bbox_inches="tight")
print("slope of the scatter plot:", round(slope, 4), "| I:", round(I_obs, 4), "| identical:", np.isclose(slope, I_obs))
```
<!--output-->
```text
slope of the scatter plot: 0.6207 | I: 0.6207 | identical: True
```

**Step 6: sensitivity to the choice of $W$.** Five definitions of the neighborhood: $I$ ranges from 0.57 to 0.63, the conclusion does not change, and the control stays close to zero.

```python
xy = zones[["x", "y"]].to_numpy()
Dd = np.sqrt(((xy[:, None, :] - xy[None, :, :]) ** 2).sum(axis=2))      # Euclidean distances (km)

def band_weights(D, d):
    W = ((D > 0) & (D <= d)).astype(float)
    return W

def knn_weights(D, k):
    W = np.zeros_like(D)
    for i in range(len(D)):
        neighbors = np.argsort(D[i])[1:k + 1]                       # skip the zero distance (the zone itself)
        W[i, neighbors] = 1
    return W
```

*The five matrices and the calculation of $I$:*

```python
variants = {
    "rook (distance <= 5 km)": band_weights(Dd, 5.0),
    "queen (distance <= 7.1 km)": band_weights(Dd, 7.1),
    "10 km band": band_weights(Dd, 10.0),
    "4 nearest neighbors": knn_weights(Dd, 4),
    "8 nearest neighbors": knn_weights(Dd, 8),
}
rows = []
for name, Wv in variants.items():
    Ws = standardize_rows(Wv)
    sim_v = moran_permutations(y, Ws, B=999, seed=3)
    I_v = moran(y, Ws)
    rows.append({"definition": name, "mean_neighbors": Wv.sum(axis=1).mean(), "I": I_v,
                 "I_control": moran(zones["sales_noise"].to_numpy(), Ws),
                 "p_permutation": (1 + (sim_v >= I_v).sum()) / 1000})
with pd.option_context("display.float_format", "{:.3f}".format, "display.width", 150):
    print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
                definition  mean_neighbors     I  I_control  p_permutation
   rook (distance <= 5 km)           3.667 0.627     -0.034          0.001
queen (distance <= 7.1 km)           7.028 0.621     -0.021          0.001
                10 km band          10.361 0.572      0.009          0.001
       4 nearest neighbors           4.000 0.618     -0.013          0.001
       8 nearest neighbors           8.000 0.607      0.011          0.001
```

**Step 7: Geary's C.** $C=0.395$ for `sales_per_capita` (well below 1), $0.991$ for the control.

```python
def geary(y, W):
    y = np.asarray(y, dtype=float)
    z = y - y.mean()
    diff2 = (y[:, None] - y[None, :]) ** 2
    return (len(y) - 1) * (W * diff2).sum() / (2 * W.sum() * (z @ z))

def geary_permutations(y, W, B=999, seed=4):
    rng = np.random.default_rng(seed)
    return np.array([geary(rng.permutation(y), W) for _ in range(B)])

rows = []
for name in ["sales_per_capita", "sales_noise"]:
    yy = zones[name].to_numpy()
    C = geary(yy, W)
    sim_c = geary_permutations(yy, W)
    rows.append({"variable": name, "C": C, "mean_perm": sim_c.mean(), "p_perm (small C)": (1 + (sim_c <= C).sum()) / (len(sim_c) + 1)})
with pd.option_context("display.float_format", "{:.4f}".format, "display.width", 150):
    print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
        variable      C  mean_perm  p_perm (small C)
sales_per_capita 0.3950     1.0033            0.0010
     sales_noise 0.9909     0.9997            0.4030
```

**Step 8: the local indicators (LISA).** A conditional permutation for each zone, then the Benjamini–Hochberg correction: 35 significant zones for `sales_per_capita` (11 HH, 22 LL, 2 LH), none for the control (5 zones with $p<0.05$ without correction).

```python
def lisa(y, W, B=999, seed=2):
    """Local Moran, quadrant, and two-sided p-value by conditional permutation."""
    rng = np.random.default_rng(seed)
    y = np.asarray(y, dtype=float)
    n = len(y)
    z = y - y.mean()
    m2 = (z @ z) / n
    lag = W @ z
    Ii = z * lag / m2
    pv = np.empty(n)
    for i in range(n):
        neighbors = np.flatnonzero(W[i])
        weights = W[i, neighbors]
        r = rng.random((B, n))
        r[:, i] = 2.0                                           # excludes zone i from the draw
        drawn = np.argsort(r, axis=1)[:, :len(neighbors)]       # values drawn for the neighbors
        sim = z[i] * (z[drawn] * weights).sum(axis=1) / m2
        p_high = (1 + (sim >= Ii[i]).sum()) / (B + 1)
        p_low = (1 + (sim <= Ii[i]).sum()) / (B + 1)
        pv[i] = min(1.0, 2 * min(p_high, p_low))
    quadrant = np.where(z > 0, np.where(lag > 0, "HH", "HL"), np.where(lag > 0, "LH", "LL"))
    return Ii, quadrant, pv
```

*The Benjamini–Hochberg correction:*

```python
def benjamini_hochberg(p, alpha=0.05):
    """Returns a boolean array of the rejected hypotheses (FDR controlled at alpha)."""
    p = np.asarray(p)
    m = len(p)
    order = np.argsort(p)
    ok = p[order] <= (np.arange(1, m + 1) / m) * alpha
    rejected = np.zeros(m, dtype=bool)
    if ok.any():
        rejected[order[: np.max(np.flatnonzero(ok)) + 1]] = True
    return rejected
```

*Application to the two variables:*

```python
rows = []
results = {}
for name in ["sales_per_capita", "sales_noise"]:
    Ii, quad, pv = lisa(zones[name].to_numpy(), W)
    rej = benjamini_hochberg(pv)
    results[name] = (Ii, quad, pv, rej)
    counts = pd.Series(np.where(rej, quad, "not significant")).value_counts()
    rows.append({"variable": name, "sum_Ii/n": Ii.sum() / len(Ii), "I_global": moran(zones[name].to_numpy(), W),
                 "raw p<0.05": int((pv < 0.05).sum()), "significant (BH)": int(rej.sum()),
                 "HH": int(counts.get("HH", 0)), "LL": int(counts.get("LL", 0)),
                 "HL": int(counts.get("HL", 0)), "LH": int(counts.get("LH", 0))})
with pd.option_context("display.float_format", "{:.4f}".format, "display.width", 170):
    print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
        variable  sum_Ii/n  I_global  raw p<0.05  significant (BH)  HH  LL  HL  LH
sales_per_capita    0.6207    0.6207          49                35  11  22   0   2
     sales_noise   -0.0214   -0.0214           5                 0   0   0   0   0
```

**Step 9: the map of the significant zones.**

```python
colors = {"HH": RED, "LL": BLUE, "HL": ORANGE, "LH": AQUA, "ns": "#e8e6df"}
fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.8))
for ax, name in zip(axes, ["sales_per_capita", "sales_noise"]):
    Ii, quad, pv, rej = results[name]
    cat = np.where(rej, quad, "ns").reshape(12, 12)
    for i in range(12):
        for j in range(12):
            ax.add_patch(plt.Rectangle((j * 5, i * 5), 5, 5, facecolor=colors[cat[i, j]], edgecolor="white", linewidth=0.8))
    ax.set_xlim(0, 60); ax.set_ylim(0, 60); ax.set_aspect("equal")
    ax.set_title("sales per capita (structured)" if name == "sales_per_capita" else "control (noise without structure)", fontsize=10)
    ax.set_xlabel("x (km)")
axes[0].set_ylabel("y (km)")
handles = [plt.Rectangle((0, 0), 1, 1, facecolor=colors[k]) for k in ["HH", "LL", "HL", "LH", "ns"]]
fig.legend(handles, ["HH: high surrounded by high", "LL: low surrounded by low", "HL: high surrounded by low", "LH: low surrounded by high", "not significant"],
           loc="lower center", ncol=5, frameon=False, fontsize=8)
plt.tight_layout(rect=(0, 0.07, 1, 1))
plt.savefig("figures/ch09-lisa.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

**Going further.** Start again with $\rho=0.5$, then $\rho=0.95$: how do $I$, the number of significant zones, and the gap between the normal and permutation p-values change?

### Application 9.3 — When space misleads regression (section 9.2.5)

**Goal.** Measure how badly ignoring autocorrelation distorts a test, then restore the level with generalized least squares (the SAR model makes the whitening explicit). We reuse `W`, `n`, `moran` and `moran_permutations` from application 9.2.

**Step 1: two fields with no link at all.** We simulate 1,000 pairs of independent SAR fields ($\rho=0.9$), regress one on the other by ordinary least squares and test the slope at 5%. Result: **46%** of rejections instead of 5%, and 5.5 "effective" independent observations out of 144.

```python
from scipy import stats

A = np.linalg.inv(np.eye(n) - 0.9 * W)                         # (I - rho W)^-1, rho = 0.9
rng = np.random.default_rng(5)
reps = 1000
Y = A @ rng.normal(size=(n, reps))                             # 1000 "y" fields, independent of one another
X = A @ rng.normal(size=(n, reps))                             # 1000 "x" fields, independent of y

# Vectorized OLS: slope and Student test on the slope, for each of the 1000 pairs
xc, yc = X - X.mean(axis=0), Y - Y.mean(axis=0)
b = (xc * yc).sum(axis=0) / (xc ** 2).sum(axis=0)
res = yc - b * xc
s2 = (res ** 2).sum(axis=0) / (n - 2)
t = b / np.sqrt(s2 / (xc ** 2).sum(axis=0))
p_ols = 2 * stats.t.sf(np.abs(t), n - 2)
print("OLS: proportion of rejections at 5% although there is NO link:", round((p_ols < 0.05).mean(), 3))
```
<!--output-->
```text
OLS: proportion of rejections at 5% although there is NO link: 0.459
```

*(code, continued)*

```python
# "Effective" number of independent observations for estimating a mean
var_y = Y.var()                                                # variance of one zone
var_mean = Y.mean(axis=0).var()                                # variance of the mean of the 144 zones
print("variance of one zone:", round(var_y, 2), "| variance of the mean of 144 zones:", round(var_mean, 3),
      "| if independent, it would be", round(var_y / n, 3))
print("effective number of independent observations:", round(var_y / var_mean, 1), "out of", n)
```
<!--output-->
```text
variance of one zone: 3.9 | variance of the mean of 144 zones: 0.706 | if independent, it would be 0.027
effective number of independent observations: 5.5 out of 144
```

**Step 2: the remedy.** Generalized least squares, with $\rho$ known, brings the level back to 5.3%; Moran's I of the residuals of the ordinary regression (0.425, $p=0.001$) is the warning signal to compute in a real analysis.

```python
T = np.eye(n) - 0.9 * W                                        # whitening operator (rho known)
ones = np.ones(n)
rejections = 0
for r in range(reps):
    ys = T @ Y[:, r]
    Xs = np.column_stack([T @ ones, T @ X[:, r]])             # constant and x, whitened
    coef, *_ = np.linalg.lstsq(Xs, ys, rcond=None)
    resid = ys - Xs @ coef
    s2 = resid @ resid / (n - 2)
    cov = s2 * np.linalg.inv(Xs.T @ Xs)
    tt = coef[1] / np.sqrt(cov[1, 1])
    rejections += 2 * stats.t.sf(abs(tt), n - 2) < 0.05
print("GLS with known rho: proportion of rejections at 5%:", rejections / reps)
```
<!--output-->
```text
GLS with known rho: proportion of rejections at 5%: 0.053
```

*(code, continued)*

```python
# And within a single pair (the first one): the OLS residuals reveal the problem
Xd = np.column_stack([np.ones(n), X[:, 0]])
beta = np.linalg.lstsq(Xd, Y[:, 0], rcond=None)[0]
residuals = Y[:, 0] - Xd @ beta
sim_r = moran_permutations(residuals, W, B=999, seed=6)
print("Moran's I of the OLS residuals (first pair):", round(moran(residuals, W), 3),
      "| permutation p-value:", round((1 + (sim_r >= moran(residuals, W)).sum()) / 1000, 3))
```
<!--output-->
```text
Moran's I of the OLS residuals (first pair): 0.425 | permutation p-value: 0.001
```

**Going further.** Estimate $\rho$ instead of assuming it known (maximum likelihood over a grid of values) and check that the level of the test stays close to 5%.

### Application 9.4 — From the variogram to kriging: delivery times (section 9.3)

**Goal.** Estimate the empirical variogram, fit three models, measure the uncertainty of the fit, predict by ordinary kriging with its variance, compare with other methods and validate by cross-validation.

**Step 1: the empirical variogram**, validated on four points on a line (by hand, $\hat\gamma=1.0$, $2.5$ and $2.0$).

```python
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats, optimize

def distances(P, Q=None):
    Q = P if Q is None else Q
    return np.sqrt(((P[:, None, :] - Q[None, :, :]) ** 2).sum(axis=2))
```

*The estimator by distance bins, then its validation on the four points:*

```python
def empirical_variogram(coords, z, width=5.0, hmax=50.0, angle=None, tol=22.5):
    """Empirical semivariogram by distance bins. If `angle` (in degrees, 0 = east, 90 = north)
    is given, only the pairs oriented in that direction are kept (within +/- tol degrees)."""
    n = len(z)
    i, j = np.triu_indices(n, 1)
    h = distances(coords)[i, j]
    g = 0.5 * (z[i] - z[j]) ** 2
    keep = np.ones(len(h), dtype=bool)
    if angle is not None:
        theta = np.degrees(np.arctan2(coords[j, 1] - coords[i, 1], coords[j, 0] - coords[i, 0])) % 180
        gap = np.abs(theta - angle)
        keep = np.minimum(gap, 180 - gap) <= tol
    bins = np.arange(0, hmax + width, width)
    rows = []
    for a, b in zip(bins[:-1], bins[1:]):
        m = keep & (h > a) & (h <= b)
        if m.any():
            rows.append({"h": h[m].mean(), "gamma": g[m].mean(), "pairs": int(m.sum())})
    return pd.DataFrame(rows)

# Validation on the four points of the hand example (1 km bins)
P4 = np.array([[0.0, 0], [1, 0], [2, 0], [3, 0]])
z4 = np.array([2.0, 3, 5, 4])
print(empirical_variogram(P4, z4, width=1.0, hmax=3.0).to_string(index=False))
```
<!--output-->
```text
  h  gamma  pairs
1.0    1.0      3
2.0    2.5      2
3.0    2.0      1
```

**Step 2: the 200 deliveries** and their generator (a Gaussian field with exponential covariance, nugget 0.4). The result is identical to the file provided (mean 4.27 days, variance 1.21).

```python
def deliveries(seed=27, n=200, side=100.0, sill=1.0, a=12.0, nugget=0.4, mean=4.0):
    rng = np.random.default_rng(seed)
    g = np.linspace(2, side - 2, 25)                          # 25 x 25 prediction grid
    gx, gy = np.meshgrid(g, g)
    grid = np.column_stack([gx.ravel(), gy.ravel()])
    obs = rng.uniform(0, side, size=(n, 2))
    pts = np.vstack([obs, grid])
    C = sill * np.exp(-distances(pts) / a)                     # exponential covariance C(h) = sill * exp(-h/a)
    field = mean + np.linalg.cholesky(C + 1e-8 * np.eye(len(pts))) @ rng.normal(size=len(pts))
    z = field[:n] + rng.normal(0, np.sqrt(nugget), n)         # field + measurement noise (the nugget)
    df = pd.DataFrame({"x": np.round(obs[:, 0], 2), "y": np.round(obs[:, 1], 2), "delivery_days": np.round(z, 3)})
    df["fold"] = rng.permutation(np.arange(n) % 5)            # 5 folds for cross-validation
    truth = pd.DataFrame({"x": grid[:, 0], "y": grid[:, 1], "field": field[n:]})
    return df, truth
```

*(code, continued)*

```python
deliv, truth = deliveries()
file = pd.read_csv("data/ch09-deliveries.csv")
print("identical to the file provided:", np.allclose(deliv[["x", "y", "delivery_days"]], file[["x", "y", "delivery_days"]]))
coords = deliv[["x", "y"]].to_numpy()
z = deliv["delivery_days"].to_numpy()
print(f"n = {len(z)} | mean = {z.mean():.2f} days | variance = {z.var(ddof=1):.2f}")
```
<!--output-->
```text
identical to the file provided: True
n = 200 | mean = 4.27 days | variance = 1.21
```

**Step 3: the empirical variogram of the deliveries** (5 km bins up to 50 km).

```python
emp = empirical_variogram(coords, z, width=5.0, hmax=50.0)
print(emp.round(3).to_string(index=False))
```
<!--output-->
```text
     h  gamma  pairs
 3.328  0.473    139
 7.817  0.784    384
12.655  1.057    683
17.572  1.265    849
22.550  1.250    992
27.537  1.190   1193
32.569  1.150   1278
37.539  1.211   1237
42.466  1.373   1332
47.408  1.426   1343
```

**Step 4: three fitted models**, by weighted least squares (Cressie weights). All three give a similar total sill (1.28 to 1.32), but split it differently between nugget and range.

```python
def gamma_sph(h, c0, c, a):
    h = np.asarray(h, dtype=float)
    g = np.where(h < a, c0 + c * (1.5 * h / a - 0.5 * (h / a) ** 3), c0 + c)
    return np.where(h > 0, g, 0.0)

def gamma_exp(h, c0, c, a):
    h = np.asarray(h, dtype=float)
    return np.where(h > 0, c0 + c * (1 - np.exp(-h / a)), 0.0)

def gamma_gau(h, c0, c, a):
    h = np.asarray(h, dtype=float)
    return np.where(h > 0, c0 + c * (1 - np.exp(-(h / a) ** 2)), 0.0)
```

*The fitting function:*

```python
MODELS = {"spherical": gamma_sph, "exponential": gamma_exp, "Gaussian": gamma_gau}
PRACTICAL_RANGE = {"spherical": lambda a: a, "exponential": lambda a: 3 * a, "Gaussian": lambda a: np.sqrt(3) * a}

def fit_variogram(emp, model, v0=None):
    """Fits (c0, c, a) by weighted least squares (Cressie weights); returns the parameters and the criterion."""
    h, g, N = emp["h"].to_numpy(), emp["gamma"].to_numpy(), emp["pairs"].to_numpy()
    v = g.max() if v0 is None else v0
    def residuals(p):
        return np.sqrt(N) * (g / np.maximum(model(h, *p), 1e-9) - 1)
    best = None
    for a0 in (h.max() / 6, h.max() / 3, h.max() / 1.5):          # several starts: the criterion is not convex
        r = optimize.least_squares(residuals, x0=[0.1 * v, v, a0], bounds=([0, 1e-6, 1e-3], [10 * v, 10 * v, 10 * h.max()]))
        if best is None or r.cost < best.cost:
            best = r
    return best.x, 2 * best.cost
```

*Fitting the three models:*

```python
rows, fits = [], {}
for name, f in MODELS.items():
    p, crit = fit_variogram(emp, f)
    fits[name] = p
    rows.append({"model": name, "nugget": p[0], "partial_sill": p[1], "total_sill": p[0] + p[1],
                 "param_a": p[2], "practical_range_km": PRACTICAL_RANGE[name](p[2]), "criterion": crit})
with pd.option_context("display.float_format", "{:.3f}".format, "display.width", 150):
    print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
      model  nugget  partial_sill  total_sill  param_a  practical_range_km  criterion
  spherical   0.215         1.065       1.280   20.792              20.792     48.096
exponential   0.038         1.277       1.315    8.136              24.407     47.196
   Gaussian   0.390         0.893       1.283   10.436              18.075     48.425
```

**Step 5: the figure.**

```python
BLUE, ORANGE, AQUA, VIOLET, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#e34948"
hh = np.linspace(0.01, 50, 300)
fig, ax = plt.subplots(figsize=(7.4, 4.6))
ax.scatter(emp["h"], emp["gamma"], s=np.sqrt(emp["pairs"]) * 3, color="#444444", zorder=3, label="empirical (size = no. of pairs)")
for (name, f), color in zip(MODELS.items(), [AQUA, ORANGE, VIOLET]):
    ax.plot(hh, f(hh, *fits[name]), color=color, lw=2, label=name)
ax.axhline(z.var(ddof=1), color="#999999", lw=0.8, ls="--")
ax.annotate("empirical variance of the data", (0.5, z.var(ddof=1)), xytext=(4, 4), textcoords="offset points", ha="left", fontsize=8, color="#666666")
ax.set_xlabel("distance h (km)"); ax.set_ylabel("semivariance  γ(h)  (days²)")
ax.set_title("Empirical variogram of the delivery times and three fitted models")
ax.set_xlim(0, 52); ax.set_ylim(0, None)
ax.legend(frameon=False, loc="lower right", fontsize=8)
plt.tight_layout()
plt.savefig("figures/ch09-variogram.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

**Step 6: is this fit typical?** Thirty other seeds: the nugget varies from 0.10 to 0.54 and the practical range from 16 to 52 km (true values: 0.4 and 36 km).

```python
draws = []
for s in range(100, 130):
    d_s, _ = deliveries(seed=s)
    e_s = empirical_variogram(d_s[["x", "y"]].to_numpy(), d_s["delivery_days"].to_numpy())
    p, _ = fit_variogram(e_s, gamma_exp)
    draws.append({"nugget": p[0], "partial_sill": p[1], "param_a": p[2], "practical_range": 3 * p[2], "total_sill": p[0] + p[1]})
draws = pd.DataFrame(draws)
truth_p = {"nugget": 0.4, "partial_sill": 1.0, "param_a": 12.0, "practical_range": 36.0, "total_sill": 1.4}
summary = pd.DataFrame({"truth": pd.Series(truth_p), "median": draws.median(), "10th pct": draws.quantile(0.10), "90th pct": draws.quantile(0.90)})
print(summary.round(2).to_string())
```
<!--output-->
```text
                 truth  median  10th pct  90th pct
nugget             0.4    0.35      0.10      0.54
partial_sill       1.0    1.04      0.78      1.38
param_a           12.0    9.64      5.29     17.33
practical_range   36.0   28.92     15.88     52.00
total_sill         1.4    1.38      1.05      1.63
```

**Step 7: ordinary kriging.** The function solves the bordered system $\begin{pmatrix}\Gamma&\mathbf 1\\\mathbf 1^\top&0\end{pmatrix}$; we test it on the hand example (weights $\tfrac23,\tfrac13$, prediction 12, variance $\tfrac43$).

```python
def ordinary_kriging(coords, z, targets, model, params):
    """Ordinary kriging: returns predictions, kriging variances and weights (one column per target)."""
    n = len(z)
    G = model(distances(coords), *params)                        # Gamma (zero diagonal)
    A = np.zeros((n + 1, n + 1))
    A[:n, :n] = G
    A[:n, n] = 1.0
    A[n, :n] = 1.0
    g0 = model(distances(coords, targets), *params)              # gamma_0, one column per target
    B = np.vstack([g0, np.ones((1, targets.shape[0]))])
    sol = np.linalg.solve(A, B)
    lam, m = sol[:n], sol[n]
    pred = lam.T @ z
    var = (lam * g0).sum(axis=0) + m
    return pred, var, lam

linear = lambda h, slope: np.where(np.asarray(h) > 0, slope * np.asarray(h), 0.0)
pred, var, lam = ordinary_kriging(np.array([[0.0, 0], [3, 0]]), np.array([10.0, 16.0]), np.array([[1.0, 0]]), linear, (1.0,))
print("weights:", lam.ravel().round(4), "| prediction:", pred.round(4), "| variance:", var.round(4))
```
<!--output-->
```text
weights: [0.6667 0.3333] | prediction: [12.] | variance: [1.3333]
```

**Step 8: a prediction at the point $(40,\,60)$**: 4.75 days, kriging standard deviation 0.77; 29 negative weights out of 200 (screening effect).

```python
mod, par = gamma_exp, fits["exponential"]
target = np.array([[40.0, 60.0]])
pred, var, lam = ordinary_kriging(coords, z, target, mod, par)
lam = lam.ravel()
dist = distances(coords, target).ravel()
order = np.argsort(-np.abs(lam))[:6]
print(f"prediction at (40, 60): {pred[0]:.2f} days | kriging standard deviation: {np.sqrt(var[0]):.2f} days")
print("sum of the weights:", round(lam.sum(), 6), "| negative weights:", int((lam < 0).sum()), "out of", len(lam),
      f"| smallest: {lam.min():.3f} | largest: {lam.max():.3f}")
print(pd.DataFrame({"distance_km": dist[order], "weight": lam[order], "delivery_days": z[order]}).round(3).to_string(index=False))
```
<!--output-->
```text
prediction at (40, 60): 4.75 days | kriging standard deviation: 0.77 days
sum of the weights: 1.0 | negative weights: 29 out of 200 | smallest: -0.026 | largest: 0.532
 distance_km  weight  delivery_days
       2.724   0.532          4.753
       4.740   0.158          4.849
       6.420   0.105          3.997
       8.405   0.102          5.156
      11.762   0.054          5.439
      11.745   0.032          3.196
```

**Step 9: prediction and uncertainty maps.** RMSE against the true field: mean 0.916, inverse distance 0.671, kriging 0.645.

```python
grid = truth[["x", "y"]].to_numpy()
pred_k, var_k, _ = ordinary_kriging(coords, z, grid, mod, par)

def idw(coords, z, targets, power=2.0):
    d = np.maximum(distances(targets, coords), 1e-9)
    w = 1.0 / d ** power
    return (w * z).sum(axis=1) / w.sum(axis=1)

pred_i = idw(coords, z, grid)
true = truth["field"].to_numpy()
rmse = lambda a, b: float(np.sqrt(np.mean((a - b) ** 2)))
print("RMSE against the TRUE field on the 625 grid points:")
print(f"  global mean        : {rmse(np.full_like(true, z.mean()), true):.3f}")
print(f"  inverse distance^2 : {rmse(pred_i, true):.3f}")
print(f"  ordinary kriging   : {rmse(pred_k, true):.3f}")
print(f"kriging standard deviation: from {np.sqrt(var_k.min()):.2f} to {np.sqrt(var_k.max()):.2f} days (mean {np.sqrt(var_k).mean():.2f})")
```
<!--output-->
```text
RMSE against the TRUE field on the 625 grid points:
  global mean        : 0.916
  inverse distance^2 : 0.671
  ordinary kriging   : 0.645
kriging standard deviation: from 0.35 to 1.08 days (mean 0.77)
```

```python
fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.4))
vmin, vmax = min(true.min(), pred_k.min()), max(true.max(), pred_k.max())
maps = [(true, "True field (known by simulation)", "Oranges", dict(vmin=vmin, vmax=vmax)),
        (pred_k, "Kriging: prediction", "Oranges", dict(vmin=vmin, vmax=vmax)),
        (np.sqrt(var_k), "Kriging: error standard deviation", "Purples", {})]
for ax, (field, title, cmap, kw) in zip(axes, maps):
    im = ax.imshow(field.reshape(25, 25), origin="lower", extent=(0, 100, 0, 100), cmap=cmap, **kw)
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("x (km)")
    fig.colorbar(im, ax=ax, shrink=0.78)
    if "standard deviation" in title:
        ax.scatter(coords[:, 0], coords[:, 1], s=5, color="#222222", alpha=0.6)
axes[0].set_ylabel("y (km)")
plt.tight_layout()
plt.savefig("figures/ch09-kriging.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

**Step 10: what does the uncertainty depend on?** The kriging standard deviation grows with the distance to the nearest measurement (correlation 0.92).

```python
dmin = distances(grid, coords).min(axis=1)                       # distance to the nearest measured point
sd_k = np.sqrt(var_k)
edge = np.minimum.reduce([grid[:, 0], 100 - grid[:, 0], grid[:, 1], 100 - grid[:, 1]])
print("correlation between the kriging standard deviation and the distance to the nearest point:", round(np.corrcoef(sd_k, dmin)[0, 1], 3))
for a_, b_ in [(0, 2), (2, 4), (4, 6), (6, 10)]:
    m = (dmin >= a_) & (dmin < b_)
    print(f"  grid points {a_}-{b_} km from a measurement: {int(m.sum()):3d} points, mean standard deviation {sd_k[m].mean():.2f} days")
print(f"mean standard deviation within 8 km of an edge: {sd_k[edge < 8].mean():.3f} | in the interior: {sd_k[edge >= 8].mean():.3f}")
```
<!--output-->
```text
correlation between the kriging standard deviation and the distance to the nearest point: 0.924
  grid points 0-2 km from a measurement: 145 points, mean standard deviation 0.59 days
  grid points 2-4 km from a measurement: 252 points, mean standard deviation 0.77 days
  grid points 4-6 km from a measurement: 173 points, mean standard deviation 0.87 days
  grid points 6-10 km from a measurement:  54 points, mean standard deviation 0.97 days
mean standard deviation within 8 km of an edge: 0.779 | in the interior: 0.770
```

**Step 11: honest cross-validation** (variogram refitted for each fold). RMSE: 1.097 for the mean, 0.994 for IDW, 0.969 for kriging. The variance of the standardized residuals is 1.71, and the coverage 89.5% instead of 95%.

```python
folds = deliv["fold"].to_numpy()
pred_cv = {"mean": np.empty(len(z)), "IDW": np.empty(len(z)), "kriging": np.empty(len(z))}
sig_cv = np.empty(len(z))
for k in range(5):
    tr, te = folds != k, folds == k
    emp_k = empirical_variogram(coords[tr], z[tr])
    p_k, _ = fit_variogram(emp_k, gamma_exp)                      # variogram refitted on the training data
    pk, vk, _ = ordinary_kriging(coords[tr], z[tr], coords[te], gamma_exp, p_k)
    pred_cv["kriging"][te] = pk
    sig_cv[te] = np.sqrt(vk)
    pred_cv["IDW"][te] = idw(coords[tr], z[tr], coords[te])
    pred_cv["mean"][te] = z[tr].mean()
```

*The table of errors and the check of the error bars:*

```python
tab = pd.DataFrame({name: {"RMSE (days)": rmse(p, z), "mean bias": float(np.mean(p - z))} for name, p in pred_cv.items()}).T
print(tab.round(3).to_string())
std_res = (z - pred_cv["kriging"]) / sig_cv
covered = np.mean(np.abs(z - pred_cv["kriging"]) <= 1.96 * sig_cv)
print(f"\nstandardized kriging residuals: mean = {std_res.mean():.3f}, variance = {std_res.var(ddof=1):.3f}  (target: 0 and 1)")
print(f"coverage of the 95% kriging intervals: {covered:.3f}")
```
<!--output-->
```text
         RMSE (days)  mean bias
mean           1.097      0.000
IDW            0.994      0.040
kriging        0.969      0.023

standardized kriging residuals: mean = -0.021, variance = 1.710  (target: 0 and 1)
coverage of the 95% kriging intervals: 0.895
```

**Step 12: an alternative without a variogram, the thin plate spline** (R, `mgcv`): RMSE 0.974, almost identical to kriging.

```r
library(mgcv)
d <- read.csv("data/ch09-deliveries.csv")
pred <- numeric(nrow(d))
for (k in 0:4) {
  tr <- d[d$fold != k, ]
  te <- d[d$fold == k, ]
  g <- gam(delivery_days ~ s(x, y, k = 60), data = tr, method = "REML")
  pred[d$fold == k] <- predict(g, newdata = te)
}
cat("Cross-validation RMSE (thin plate spline, mgcv):", round(sqrt(mean((d$delivery_days - pred)^2)), 3), "\n")
cat("mean bias:", round(mean(pred - d$delivery_days), 3), "\n")
```
<!--output-->
```text
Loading required package: nlme
This is mgcv 1.9-1. For overview type 'help("mgcv-package")'.
Cross-validation RMSE (thin plate spline, mgcv): 0.974 
mean bias: 0.009 
```

**Going further.** Replace the exponential model with the spherical one in the cross-validation: does the error change? And the coverage of the intervals?

### Application 9.5 — The limits of the variogram: trend and anisotropy (section 9.3.7)

**Goal.** See a trend make the variogram keep rising, remove it by regression, then calibrate by simulation an apparent gap between two directions.

**Step 1: a trend of $0.04$ days/km toward the east.** The regression recovers a slope of 0.042 (true value 0.04); once the trend is removed, the curve goes back to that of the process without a trend.

```python
z_trend = z + 0.04 * coords[:, 0]                                 # added trend: +0.04 days/km toward the east
X = np.column_stack([np.ones(len(z)), coords])
beta = np.linalg.lstsq(X, z_trend, rcond=None)[0]
z_res = z_trend - X @ beta                                        # residuals of the regression on (x, y)
e_trend = empirical_variogram(coords, z_trend, width=5.0, hmax=70.0)
e_res = empirical_variogram(coords, z_res, width=5.0, hmax=70.0)
e_ref = empirical_variogram(coords, z, width=5.0, hmax=70.0)
print("trend estimated by regression: ", beta.round(3), "(constant, slope in x, slope in y)")
print(pd.DataFrame({"h": e_ref["h"].round(1), "no_trend": e_ref["gamma"], "with_trend": e_trend["gamma"],
                    "trend_removed": e_res["gamma"]}).round(2).iloc[[1, 3, 5, 7, 9, 11, 13]].to_string(index=False))
```
<!--output-->
```text
trend estimated by regression:  [ 4.325e+00  4.200e-02 -3.000e-03] (constant, slope in x, slope in y)
   h  no_trend  with_trend  trend_removed
 7.8      0.78        0.84           0.78
17.6      1.27        1.41           1.27
27.5      1.19        1.50           1.19
37.5      1.21        1.79           1.22
47.4      1.43        2.36           1.42
57.4      1.35        2.64           1.35
67.4      1.21        3.29           1.19
```

**Step 2: the figure** (the trend, then the east-west and north-south directional variograms).

```python
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))
ax1.plot(e_ref["h"], e_ref["gamma"], "o-", color=AQUA, label="no trend")
ax1.plot(e_trend["h"], e_trend["gamma"], "o-", color=RED, label="with a linear trend left in")
ax1.plot(e_res["h"], e_res["gamma"], "o-", color=BLUE, label="trend removed by regression")
ax1.set_xlabel("distance h (km)"); ax1.set_ylabel("semivariance (days²)"); ax1.set_title("A trend makes the variogram keep rising")
ax1.legend(frameon=False, fontsize=8, loc="upper left")
for angle, color, name in [(0, ORANGE, "east-west (0°)"), (90, VIOLET, "north-south (90°)")]:
    e_dir = empirical_variogram(coords, z, width=7.5, hmax=45.0, angle=angle, tol=22.5)
    ax2.plot(e_dir["h"], e_dir["gamma"], "o-", color=color, label=name)
e_om = empirical_variogram(coords, z, width=7.5, hmax=45.0)
ax2.plot(e_om["h"], e_om["gamma"], "--", color="#444444", label="all directions")
ax2.set_xlabel("distance h (km)"); ax2.set_ylabel("semivariance (days²)"); ax2.set_title("Directional variograms")
ax2.legend(frameon=False, fontsize=8, loc="lower right")
plt.tight_layout()
plt.savefig("figures/ch09-variogram-limits.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

**Step 3: calibrating the apparent gap.** The observed ratio $\gamma_{\text{N-S}}/\gamma_{\text{E-W}}$ (1.24) is compared with that of 60 simulated isotropic datasets: about 5% reach it. This is a borderline case, which a chart cannot settle.

```python
def ratio_ns_ew(c, zz):
    ns_ = empirical_variogram(c, zz, width=7.5, hmax=45.0, angle=90, tol=22.5)["gamma"].to_numpy()
    ew_ = empirical_variogram(c, zz, width=7.5, hmax=45.0, angle=0, tol=22.5)["gamma"].to_numpy()
    m_ = min(len(ns_), len(ew_))
    return float(np.mean(ns_[:m_] / ew_[:m_]))

r_obs = ratio_ns_ew(coords, z)
r_sim = []
for s_ in range(100, 160):
    d_s, _ = deliveries(seed=s_)
    r_sim.append(ratio_ns_ew(d_s[["x", "y"]].to_numpy(), d_s["delivery_days"].to_numpy()))
r_sim = np.array(r_sim)
print(f"observed N-S / E-W ratio: {r_obs:.3f}")
print(f"ratio on 60 isotropic datasets: median {np.median(r_sim):.3f}, 10th-90th percentiles {np.percentile(r_sim, 10):.3f} - {np.percentile(r_sim, 90):.3f}")
print(f"share of isotropic datasets with a ratio at least as large: {np.mean(r_sim >= r_obs):.3f}")
```
<!--output-->
```text
observed N-S / E-W ratio: 1.243
ratio on 60 isotropic datasets: median 1.020, 10th-90th percentiles 0.908 - 1.167
share of isotropic datasets with a ratio at least as large: 0.050
```

**Going further.** Double the number of seeds (120 datasets) and follow the share of isotropic datasets that are at least as extreme: does it stabilize?

### Application 9.6 — Three point patterns: quadrats, nearest neighbor, K function (section 9.4)

**Goal.** Produce three patterns (complete randomness, Thomas clusters, regular), then tell them apart with the quadrat test, the Clark–Evans index (with Donnelly's edge correction and a Monte Carlo p-value), the $G$ function and Ripley's $K$ function with envelopes.

**Step 1: the three patterns** (a window 10 km on a side; 100, 75 and 100 points).

```python
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

SIDE = 10.0                                  # square window, 10 km on a side
AREA = SIDE ** 2                             # 100 km²
```

*The random and clustered generators:*

```python
def distances(P, Q=None):
    Q = P if Q is None else Q
    return np.sqrt(((P[:, None, :] - Q[None, :, :]) ** 2).sum(axis=2))

def poisson_pattern(n, rng):
    """CSR given n: n independent, uniform points."""
    return rng.uniform(0, SIDE, size=(n, 2))

def thomas_pattern(kappa, mu, sigma, rng):
    """Thomas clusters: Poisson centers (density kappa), mu offspring on average, spread sigma."""
    margin = 3 * sigma                                           # centers are also generated outside the window
    n_centers = rng.poisson(kappa * (SIDE + 2 * margin) ** 2)
    centers = rng.uniform(-margin, SIDE + margin, size=(n_centers, 2))
    nb = rng.poisson(mu, size=n_centers)
    pts = np.repeat(centers, nb, axis=0) + rng.normal(0, sigma, size=(nb.sum(), 2))
    return pts[((pts >= 0) & (pts <= SIDE)).all(axis=1)]         # keep only what falls inside the window
```

*The regular generator, then the draw of the three patterns:*

```python
def inhibition_pattern(n, rmin, rng):
    """Simple sequential inhibition: uniform points rejected if they are less than rmin from an accepted point."""
    pts = []
    while len(pts) < n:
        p = rng.uniform(0, SIDE, size=2)
        if not pts or (np.hypot(*(np.array(pts) - p).T) >= rmin).all():
            pts.append(p)
    return np.array(pts)

rng = np.random.default_rng(2025)
patterns = {
    "random (CSR)": poisson_pattern(100, rng),
    "clustered (Thomas)": thomas_pattern(kappa=0.08, mu=12, sigma=0.4, rng=rng),
    "regular (inhibition)": inhibition_pattern(100, 0.7, rng),
}
for name, pts in patterns.items():
    print(f"{name:24s} n = {len(pts):3d} points  (estimated intensity {len(pts) / AREA:.2f} per km²)")
```
<!--output-->
```text
random (CSR)             n = 100 points  (estimated intensity 1.00 per km²)
clustered (Thomas)       n =  75 points  (estimated intensity 0.75 per km²)
regular (inhibition)     n = 100 points  (estimated intensity 1.00 per km²)
```

*The figure:*

```python
BLUE, ORANGE, AQUA, VIOLET, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#e34948"
fig, axes = plt.subplots(1, 3, figsize=(12.5, 4.3))
for ax, (name, pts), color in zip(axes, patterns.items(), [BLUE, ORANGE, AQUA]):
    ax.scatter(pts[:, 0], pts[:, 1], s=16, color=color, edgecolor="white", linewidth=0.4)
    ax.set_xlim(0, SIDE); ax.set_ylim(0, SIDE); ax.set_aspect("equal")
    ax.set_title(f"{name}: {len(pts)} addresses", fontsize=10)
    ax.set_xlabel("x (km)")
axes[0].set_ylabel("y (km)")
plt.tight_layout()
plt.savefig("figures/ch09-point-patterns.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

**Step 2: the quadrat test.** $\chi^2=8.8$ (random), $143.7$ (clustered), $4.0$ (regular) for 15 degrees of freedom.

```python
def quadrat_counts(pts, m=4):
    """Counts per cell of an m x m grid laid over the window."""
    bounds = np.linspace(0, SIDE, m + 1)
    H, _, _ = np.histogram2d(pts[:, 0], pts[:, 1], bins=[bounds, bounds])
    return H.ravel()

def quadrat_test(pts, m=4):
    c = quadrat_counts(pts, m)
    chi2 = ((c - c.mean()) ** 2).sum() / c.mean()
    df = len(c) - 1
    return {"chi2": chi2, "df": df, "VMR": c.var(ddof=1) / c.mean(),
            "p_clustered (large chi2)": stats.chi2.sf(chi2, df), "p_regular (small chi2)": stats.chi2.cdf(chi2, df)}
```

*(code, continued)*

```python
# the hand example
print("example (1, 1, 1, 9):", round(((np.array([1, 1, 1, 9]) - 3) ** 2).sum() / 3, 2), "| chi2(3) critical value at 5%:", round(stats.chi2.ppf(0.95, 3), 2))
res = pd.DataFrame({name: quadrat_test(pts) for name, pts in patterns.items()}).T
with pd.option_context("display.float_format", "{:.4g}".format, "display.width", 160):
    print(res.to_string())
print("\ncounts per cell of the clustered pattern (4 x 4):")
print(quadrat_counts(patterns["clustered (Thomas)"]).reshape(4, 4).astype(int))
```
<!--output-->
```text
example (1, 1, 1, 9): 16.0 | chi2(3) critical value at 5%: 7.81
                      chi2  df    VMR  p_clustered (large chi2)  p_regular (small chi2)
random (CSR)           8.8  15 0.5867                    0.8877                  0.1123
clustered (Thomas)   143.7  15  9.578                 4.342e-23                       1
regular (inhibition)     4  15 0.2667                    0.9977                0.002263

counts per cell of the clustered pattern (4 x 4):
[[ 1  0  1 11]
 [19  0  0  0]
 [12  2 14  1]
 [ 0  0  0 14]]
```

**Step 3: the edge effect on the nearest neighbor.** The naive formula underestimates the mean (0.500 versus 0.522 simulated); Donnelly's matches the simulation closely.

```python
def nearest_distances(pts):
    D = distances(pts)
    np.fill_diagonal(D, np.inf)
    return D.min(axis=1)

rng = np.random.default_rng(1)
n0 = 100
dbar = np.array([nearest_distances(poisson_pattern(n0, rng)).mean() for _ in range(4000)])
P = 4 * SIDE
naive_mean = 0.5 * np.sqrt(AREA / n0)
don = 0.5 * np.sqrt(AREA / n0) + (0.0514 + 0.041 / np.sqrt(n0)) * P / n0
sd_naive = np.sqrt((4 - np.pi) / (4 * np.pi * n0 * (n0 / AREA)))
sd_don = np.sqrt(0.070 * AREA / n0 ** 2 + 0.037 * P * np.sqrt(AREA / n0 ** 5))
print(f"{'':30s}{'mean of d':>12s}{'std dev of d':>16s}")
print(f"{'simulation (4000 CSR patterns)':30s}{dbar.mean():12.4f}{dbar.std():16.4f}")
print(f"{'naive formula (infinite plane)':30s}{naive_mean:12.4f}{sd_naive:16.4f}")
print(f"{'Donnelly formula':30s}{don:12.4f}{sd_don:16.4f}")
```
<!--output-->
```text
                                 mean of d    std dev of d
simulation (4000 CSR patterns)      0.5224          0.0288
naive formula (infinite plane)      0.5000          0.0261
Donnelly formula                    0.5222          0.0291
```

**Step 4: the Clark–Evans index**, by three routes: naive $R$, corrected $R$ and Monte Carlo p-value.

```python
def clark_evans(pts, B=999, seed=7):
    n = len(pts)
    d = nearest_distances(pts).mean()
    R_naive = d / (0.5 * np.sqrt(AREA / n))
    E_don = 0.5 * np.sqrt(AREA / n) + (0.0514 + 0.041 / np.sqrt(n)) * P / n
    s_don = np.sqrt(0.070 * AREA / n ** 2 + 0.037 * P * np.sqrt(AREA / n ** 5))
    z_don = (d - E_don) / s_don
    rng = np.random.default_rng(seed)
    sim = np.array([nearest_distances(poisson_pattern(n, rng)).mean() for _ in range(B)])
    p_mc = 2 * (1 + min((sim <= d).sum(), (sim >= d).sum())) / (B + 1)      # two-sided
    return {"n": n, "mean_d": d, "R (naive)": R_naive, "R (Donnelly)": d / E_don, "z (Donnelly)": z_don,
            "p (Donnelly)": 2 * stats.norm.sf(abs(z_don)), "p (Monte Carlo)": min(1.0, p_mc)}

res = pd.DataFrame({name: clark_evans(pts) for name, pts in patterns.items()}).T
with pd.option_context("display.float_format", "{:.4g}".format, "display.width", 170):
    print(res.to_string())
```
<!--output-->
```text
                       n  mean_d  R (naive)  R (Donnelly)  z (Donnelly)  p (Donnelly)  p (Monte Carlo)
random (CSR)         100  0.5353      1.071         1.025        0.4506        0.6523            0.628
clustered (Thomas)    75  0.2026     0.3509        0.3336        -10.28     8.252e-25            0.002
regular (inhibition) 100   0.829      1.658         1.587         10.53     6.024e-26            0.002
```

**Step 5: the $G$ function and its Monte Carlo envelope** (499 random patterns of the same size).

```python
def G_emp(pts, rs):
    d = nearest_distances(pts)
    return np.array([(d <= r).mean() for r in rs])

rs_G = np.linspace(0, 1.6, 81)
rng = np.random.default_rng(11)
fig, axes = plt.subplots(1, 3, figsize=(12.5, 3.9), sharey=True)
rows = []
for ax, (name, pts), color in zip(axes, patterns.items(), [BLUE, ORANGE, AQUA]):
    n = len(pts)
    sims = np.array([G_emp(poisson_pattern(n, rng), rs_G) for _ in range(499)])
    low, high = np.percentile(sims, [2.5, 97.5], axis=0)
    theory = 1 - np.exp(-(n / AREA) * np.pi * rs_G ** 2)
    ax.fill_between(rs_G, low, high, color="#cfcfc8", alpha=0.8, label="CSR envelope (95%)")
    ax.plot(rs_G, theory, color="#555555", lw=1, ls="--", label="theory (infinite plane)")
    ax.plot(rs_G, G_emp(pts, rs_G), color=color, lw=2.2, label="observed")
    ax.set_title(name, fontsize=10); ax.set_xlabel("distance r (km)")
    outside = (G_emp(pts, rs_G) < low) | (G_emp(pts, rs_G) > high)
    rows.append({"pattern": name, "share of r outside envelope": outside.mean()})
axes[0].set_ylabel("G(r)")
axes[0].legend(frameon=False, fontsize=8, loc="lower right")
plt.tight_layout()
plt.savefig("figures/ch09-G-function.png", dpi=200, bbox_inches="tight")
print(pd.DataFrame(rows).round(3).to_string(index=False))
```
<!--output-->
```text
             pattern  share of r outside envelope
        random (CSR)                        0.000
  clustered (Thomas)                        0.741
regular (inhibition)                        0.531
```

**Step 6: Ripley's $K$ function**: the estimator with edge correction (border method), a check on the hand example ($0.333$), then a measurement of the edge bias (10.4 without correction, 12.3 with it, 12.6 in theory at $r=2$ km).

```python
def ripley_K(pts, rs, border=True):
    """Estimator of K, with or without edge correction (border method)."""
    n = len(pts)
    D = distances(pts)
    np.fill_diagonal(D, np.inf)
    b = np.minimum.reduce([pts[:, 0], SIDE - pts[:, 0], pts[:, 1], SIDE - pts[:, 1]])
    K = np.full(len(rs), np.nan)
    for k, r in enumerate(rs):
        keep = (b >= r) if border else np.ones(n, dtype=bool)
        nr = keep.sum()
        if nr > 0:
            K[k] = AREA * (D[keep] <= r).sum() / ((n - 1) * nr)
    return K
```

*(code, continued)*

```python
# Check on the hand example (unit window): the edge is ignored, to recover 0.333
P4 = np.array([[0.1, 0.1], [0.2, 0.1], [0.8, 0.8], [0.85, 0.9]])
D4 = distances(P4); np.fill_diagonal(D4, np.inf)
print("K(0.2) of the hand example:", round(1.0 * (D4 <= 0.2).sum() / (4 * 3), 4), "| pi r^2 =", round(np.pi * 0.2 ** 2, 4))

# The edge effect, measured: mean of K over 300 CSR patterns, with and without correction, at r = 2 km
rs = np.linspace(0.1, 2.0, 20)
rng = np.random.default_rng(3)
Kn, Kc = [], []
for _ in range(300):
    pts_sim = poisson_pattern(100, rng)                         # the same pattern serves both estimators
    Kn.append(ripley_K(pts_sim, rs, border=False))
    Kc.append(ripley_K(pts_sim, rs, border=True))
Kn, Kc = np.array(Kn), np.array(Kc)
print(f"at r = 2 km  ->  pi r^2 = {np.pi * 4:.2f} | mean without correction: {Kn[:, -1].mean():.2f} | mean with correction: {np.nanmean(Kc[:, -1]):.2f}")
```
<!--output-->
```text
K(0.2) of the hand example: 0.3333 | pi r^2 = 0.1257
at r = 2 km  ->  pi r^2 = 12.57 | mean without correction: 10.42 | mean with correction: 12.30
```

**Step 7: $L(r)-r$, envelopes and global test** ($T=\max_r|\hat L(r)-r|$).

```python
def L_centered(pts, rs):
    return np.sqrt(ripley_K(pts, rs) / np.pi) - rs

rng = np.random.default_rng(21)
fig, axes = plt.subplots(1, 3, figsize=(12.5, 3.9), sharey=True)
rows = []
```

*The loop: one envelope, one statistic $T$ and one curve per pattern:*

```python
for ax, (name, pts), color in zip(axes, patterns.items(), [BLUE, ORANGE, AQUA]):
    n = len(pts)
    sims = np.array([L_centered(poisson_pattern(n, rng), rs) for _ in range(499)])
    low, high = np.nanpercentile(sims, [2.5, 97.5], axis=0)
    obs = L_centered(pts, rs)
    T_obs = np.nanmax(np.abs(obs))
    T_sim = np.nanmax(np.abs(sims), axis=1)
    rows.append({"pattern": name, "observed T": T_obs, "simulated T (median)": np.median(T_sim),
                 "global p (Monte Carlo)": (1 + (T_sim >= T_obs).sum()) / (len(T_sim) + 1),
                 "mean L-r": np.nanmean(obs)})
    ax.fill_between(rs, low, high, color="#cfcfc8", alpha=0.8, label="CSR envelope (95%, pointwise)")
    ax.axhline(0, color="#555555", lw=1, ls="--")
    ax.plot(rs, obs, color=color, lw=2.2, label="observed")
    ax.set_title(name, fontsize=10); ax.set_xlabel("distance r (km)")
```

*The legends, then the summary:*

```python
axes[0].set_ylabel("L(r) - r  (0 = complete randomness)")
axes[0].legend(frameon=False, fontsize=8, loc="lower left")
plt.tight_layout()
plt.savefig("figures/ch09-ripley.png", dpi=200, bbox_inches="tight")
with pd.option_context("display.float_format", "{:.4g}".format, "display.width", 170):
    print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
             pattern  observed T  simulated T (median)  global p (Monte Carlo)  mean L-r
        random (CSR)       0.092                0.1002                   0.672  -0.03473
  clustered (Thomas)       1.095                 0.133                   0.002    0.7666
regular (inhibition)         0.7                0.1023                   0.002   -0.2289
```

**Going further.** Vary the spread $\sigma$ of the clusters (0.2, 0.4 and 0.8 km) and note the scale $r$ at which $L(r)-r$ is largest: does it follow $\sigma$?

### Application 9.7 — Clustering or varying density? (section 9.4.5)

**Goal.** Show that a density that varies, with no interaction between the points, leads us to reject complete randomness. We reuse the functions of application 9.6.

**Step 1: one hundred independent addresses, denser in the center.** The global test rejects complete randomness ($T=0.687$, $p=0.002$) although no point attracts the others.

```python
def inhomogeneous_pattern(n, rng, spread=2.5):
    """n independent points, but with a density that decreases from the center to the edges."""
    pts = []
    while len(pts) < n:
        p = rng.uniform(0, SIDE, size=2)
        if rng.random() < np.exp(-((p - SIDE / 2) ** 2).sum() / (2 * spread ** 2)):
            pts.append(p)
    return np.array(pts)

rng = np.random.default_rng(31)
inho = inhomogeneous_pattern(100, rng)
obs = L_centered(inho, rs)
sims = np.array([L_centered(poisson_pattern(100, rng), rs) for _ in range(499)])
T_obs, T_sim = np.nanmax(np.abs(obs)), np.nanmax(np.abs(sims), axis=1)
print(f"pattern with varying density, WITHOUT interaction: T = {T_obs:.3f} | global CSR p = {(1 + (T_sim >= T_obs).sum()) / 500:.3f}")
q = quadrat_counts(inho, 4).reshape(4, 4)
print("counts per cell (4 x 4):")
print(q.astype(int))
```
<!--output-->
```text
pattern with varying density, WITHOUT interaction: T = 0.687 | global CSR p = 0.002
counts per cell (4 x 4):
[[ 3  8  2  1]
 [ 4 13 15  7]
 [ 5 10 11  6]
 [ 1  8  5  1]]
```

*The figure:*

```python
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.2))
ax1.scatter(inho[:, 0], inho[:, 1], s=16, color=VIOLET, edgecolor="white", linewidth=0.4)
ax1.set_xlim(0, SIDE); ax1.set_ylim(0, SIDE); ax1.set_aspect("equal")
ax1.set_title("100 independent addresses, denser in the center", fontsize=10); ax1.set_xlabel("x (km)"); ax1.set_ylabel("y (km)")
low, high = np.nanpercentile(sims, [2.5, 97.5], axis=0)
ax2.fill_between(rs, low, high, color="#cfcfc8", alpha=0.8, label="CSR envelope (95%)")
ax2.axhline(0, color="#555555", lw=1, ls="--")
ax2.plot(rs, obs, color=VIOLET, lw=2.2, label="observed")
ax2.set_xlabel("distance r (km)"); ax2.set_ylabel("L(r) - r"); ax2.set_title('The K function sees "clustering" that is not there', fontsize=10)
ax2.legend(frameon=False, fontsize=8, loc="upper left")
plt.tight_layout()
plt.savefig("figures/ch09-inhomogeneous.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

**Going further.** Divide the window into two halves with different but homogeneous densities: does the $K$ test on each half still reject randomness? What do you conclude about the scale of analysis?

## Exercises

> 🧭 Try by hand first (or on paper), then check with code, and only then read the solution. The solutions reuse the functions defined in applications 9.1 to 9.7 above (`haversine`, `moran`, `empirical_variogram`, `ordinary_kriging`, `thomas_pattern`, `ripley_K`…).

### Exercise 9.1 ⭐ — What type of data? (section 9.1.2)

For each situation, say whether the data are **geostatistical**, **areal** or a **point pattern**, and name the tool from this chapter that answers the question. (a) The owner records the **outdoor temperature** in front of 40 warehouses spread over the region and wants to estimate it in front of a warehouse where no reading was taken. (b) The owner has the **parcel return rate** of each of the region's 24 districts and wonders whether neighboring districts have similar rates. (c) The owner has the **addresses** of all the customers in one neighborhood and wonders whether they are clustered. (d) A carrier measures the **delivery time** at 300 addresses and wants to map the expected delivery time over the whole area.

### Exercise 9.2 ⭐ — Haversine by hand (section 9.1.3)

Compute by hand the distance between City C $(46.40^\circ\text{N},\ 3.60^\circ\text{E})$ and City D $(45.80^\circ\text{N},\ 4.90^\circ\text{E})$ of the fictional region, using the mean latitude for the $\cos\varphi$ factor. Compare with the result of the haversine formula.

### Exercise 9.3 ⭐⭐ — Moran on four zones (section 9.2.2)

Four zones in a line, A–B–C–D (each a neighbor of the previous one and of the next one), have the values $1,\,2,\,3,\,4$. (a) Compute Moran's I by hand with binary weights, then with row-standardized weights. (b) What is its expected value under the null hypothesis? (c) There are only $4!=24$ ways to arrange these values over the zones: compute the **exact** distribution of $I$ and the p-value of the observed arrangement.

### Exercise 9.4 ⭐⭐ — Reading a local indicator (section 9.2.4)

On a map, zone $i$ has a deviation from the mean $z_i=+12$, and the average deviation of its neighbors is $(Wz)_i=-8$. The empirical variance is $m_2=100$. (a) Which quadrant is the zone in? (b) What is its local indicator $I_i$? (c) Can we conclude that it is a significant outlier? What would we need to do?

### Exercise 9.5 ⭐⭐ — A variogram by hand (section 9.3.2)

Five measurements on a line, at positions 0, 1, 2, 3 and 4 km, have the values $3,\,5,\,4,\,8,\,7$. Compute the empirical variogram at distances 1, 2, 3 and 4 km. What can you say about the shape of the curve and the reliability of these estimates?

### Exercise 9.6 ⭐⭐ — Kriging by hand (section 9.3.4)

In one dimension, with the linear variogram $\gamma(h)=0.5\,h$, we measured 20 at $x=0$ and 30 at $x=4$. (a) Write and solve the ordinary kriging system to predict at $x=1$; give the prediction and the variance. (b) If the measured values were 0 and 100 instead of 20 and 30, would the kriging variance change? Why?

### Exercise 9.7 ⭐⭐ — The modifiable areal unit problem (section 9.1.4)

We build a variable $x$ correlated with the `sales_per_capita` of the 144 zones (the seed is given in the solution). We then **aggregate** the zones into blocks of $2\times2$, $3\times3$, $4\times4$ and $6\times6$ cells (average per block). How do the correlation between $x$ and sales, the standard deviation of sales and Moran's I change? What should we conclude about interpreting a correlation computed on zones?

### Exercise 9.8 ⭐⭐ — The edge effect on local indicators (section 9.2.4)

On the $12\times12$ grid with queen contiguity, cells have 3 neighbors (corners), 5 (edges) or 8 (interior). Without autocorrelation, the variance of the local indicator $I_i$ should vary as $1/k$, where $k$ is the number of neighbors. Check this by simulation, and explain why edge zones are "significant" more often with a naive p-value.

### Exercise 9.9 ⭐⭐ — Effective number of observations (section 9.2.5)

For a SAR model on the $12\times12$ grid with $\rho$ equal to $0.3$, $0.5$, $0.7$, $0.9$ and $0.95$, estimate by simulation the **effective number of independent observations** for estimating a mean, defined by $n_{\text{eff}}=\operatorname{Var}(y_i)/\operatorname{Var}(\bar y)$. Comment.

### Exercise 9.10 ⭐⭐ — Empty cells (section 9.4.2)

We scatter 100 points at random (CSR) in a $10\times10$ km window divided into $4\times4$ cells. (a) By hand, what is the probability that a given cell is empty, and the average number of empty cells? (b) Check by simulation, then compare with the number of empty cells in the clustered pattern of section 9.4. What does this tell us?

### Exercise 9.11 ⭐⭐⭐ — Is the variogram estimator unbiased? (section 9.3.2)

The empirical variogram is an average of $\frac12(z_i-z_j)^2$. Show that $\mathbb E\big[\tfrac12(Z(s+h)-Z(s))^2\big]=\gamma(h)$ for a stationary process with mean $\mu$. Then check by simulation: average the empirical variogram over 60 independent delivery datasets (the same process as in 9.3) and compare it with the **true** variogram $\gamma(h)=0.4+1.0\,(1-e^{-h/12})$.

### Exercise 9.12 ⭐⭐⭐ — The $K$ function of a Thomas process (section 9.4.4)

For a Thomas process with center density $\kappa$ and spread $\sigma$ (per coordinate), we accept that the pair correlation function is $g(r)=1+\dfrac{1}{4\pi\kappa\sigma^2}e^{-r^2/(4\sigma^2)}$. (a) Show that $K(r)=\pi r^2+\dfrac1\kappa\big(1-e^{-r^2/(4\sigma^2)}\big)$. (b) Check by simulation for $\kappa=0.5$, $\mu=2$, $\sigma=0.4$, then for $\kappa=0.08$, $\mu=12$, $\sigma=0.4$. What do you notice?

## Solutions

### Solution 9.1

(a) **Geostatistical**: the outdoor temperature exists at every point of the region and we measure it at 40 locations; we want to predict elsewhere: variogram and **kriging**. (b) **Areal**: one value per zone, and the question is whether neighboring zones resemble each other: weight matrix and **Moran's I** (with only 24 zones, test by permutations and report the definition of the neighborhood). (c) **Point pattern**: the positions are the phenomenon; we compare them with complete randomness using quadrats, the nearest neighbor and **Ripley's $K$** function, keeping in mind that population density may vary (9.4.5). (d) **Geostatistical**: a delivery time defined at every point and measured at 300 addresses; the **variogram and kriging** give the map of the expected delivery time and an uncertainty map.

### Solution 9.2

$\Delta\varphi=0.60^\circ$ gives $0.60\times111.2\approx66.7$ km to the south. $\Delta\lambda=1.30^\circ$: with $\cos(46.1^\circ)\approx0.693$, $1.30\times111.2\times0.693\approx100.2$ km to the east. The distance is $\sqrt{66.7^2+100.2^2}\approx120.4$ km.

```python
print("haversine C - D :", round(float(haversine(46.40, 3.60, 45.80, 4.90)), 1), "km")
print("hand estimate   :", round(float(np.hypot(0.60 * 111.2, 1.30 * 111.2 * np.cos(np.radians(46.1)))), 1), "km")
```
<!--output-->
```text
haversine C - D : 120.4 km
hand estimate   : 120.4 km
```

### Solution 9.3

(a) The deviations from the mean $\bar y=2.5$ are $z=(-1.5,\ -0.5,\ 0.5,\ 1.5)$ and $\sum z^2=5$. The borders are A–B, B–C and C–D: products $(-1.5)(-0.5)=0.75$, $(-0.5)(0.5)=-0.25$, $(0.5)(1.5)=0.75$, with sum $1.25$.

**Binary weights** ($S_0=6$ directed links): $\sum_{ij}w_{ij}z_iz_j=2\times1.25=2.5$ and $I=\frac46\times\frac{2.5}{5}=\frac13$.

**Standardized weights** ($S_0=4$): A and D have only one neighbor (weight 1), B and C have two (weight $\frac12$ each), so
$$z^\top Wz=z_Az_B+\tfrac12z_B(z_A+z_C)+\tfrac12z_C(z_B+z_D)+z_Dz_C=0.75+0.25+0.25+0.75=2$$
and $I=\frac{2}{5}=0.4$.

(b) $\mathbb E[I]=-1/(n-1)=-\frac13$: with only $n=4$ zones, the expected value under chance is far from zero. (c) We list the 24 permutations.

```python
from itertools import permutations

W4 = standardize_rows(np.array([[0, 1, 0, 0], [1, 0, 1, 0], [0, 1, 0, 1], [0, 0, 1, 0]], dtype=float))
W4b = np.array([[0, 1, 0, 0], [1, 0, 1, 0], [0, 1, 0, 1], [0, 0, 1, 0]], dtype=float)
vals = np.array([1.0, 2, 3, 4])
print("I (binary weights):", round(moran(vals, W4b), 4), "| I (standardized weights):", round(moran(vals, W4), 4))
all_I = np.array([moran(np.array(p), W4) for p in permutations(vals)])
print("number of permutations:", len(all_I), "| distinct values of I:", np.unique(all_I.round(4)).tolist())
print("mean of I over the 24 permutations:", round(all_I.mean(), 4), "(= -1/(n-1) =", round(-1 / 3, 4), ")")
print("exact p-value (I >= observed):", round(float((all_I >= moran(vals, W4) - 1e-12).mean()), 4))
```
<!--output-->
```text
I (binary weights): 0.3333 | I (standardized weights): 0.4
number of permutations: 24 | distinct values of I: [-0.9, -0.6, -0.5, -0.3, 0.0, 0.3, 0.4]
mean of I over the 24 permutations: -0.3333 (= -1/(n-1) = -0.3333 )
exact p-value (I >= observed): 0.0833
```

The exact mean over the permutations is indeed $-\frac13$. The observed arrangement (1, 2, 3, 4) and its mirror image (4, 3, 2, 1) are the only two that reach this maximum value: the exact p-value is $2/24\approx0.083$, **above 5%**. With four zones, no autocorrelation, however perfect, can be significant: this is the price of having so few permutations.

### Solution 9.4

(a) $z_i>0$ (a high zone) and $(Wz)_i<0$ (low neighbors): quadrant **HL** (high surrounded by low). (b) $I_i=\dfrac{z_i\,(Wz)_i}{m_2}=\dfrac{12\times(-8)}{100}=-0.96$: negative, because the zone is the opposite of its neighbors. (c) No: a negative local indicator says nothing about its significance. We need a **conditional permutation** (keep $z_i$ fixed, shuffle the other values) to get a p-value, then a **correction** for multiple testing (Benjamini–Hochberg), as in 9.2.4.

### Solution 9.5

- Distance 1: pairs (3, 5), (5, 4), (4, 8), (8, 7); squared differences 4, 1, 16, 1, total 22; $\hat\gamma(1)=\frac{22}{2\times4}=2.75$.
- Distance 2: (3, 4), (5, 8), (4, 7); squares 1, 9, 9, total 19; $\hat\gamma(2)=\frac{19}{2\times3}\approx3.17$.
- Distance 3: (3, 8), (5, 7); squares 25, 4; $\hat\gamma(3)=\frac{29}{2\times2}=7.25$.
- Distance 4: (3, 7); $\hat\gamma(4)=\frac{16}{2}=8$.

```python
P5 = np.array([[0.0, 0], [1, 0], [2, 0], [3, 0], [4, 0]])
z5 = np.array([3.0, 5, 4, 8, 7])
print(empirical_variogram(P5, z5, width=1.0, hmax=4.0).round(3).to_string(index=False))
```
<!--output-->
```text
  h  gamma  pairs
1.0  2.750      4
2.0  3.167      3
3.0  7.250      2
4.0  8.000      1
```

The curve is **increasing** (2.75, 3.17, 7.25, 8) and shows no sill: we cannot estimate a range. There are two reasons: there are very few data, and these values show a **trend** (they increase with position), which makes the variogram rise (9.3.7). Above all, the number of pairs **decreases** with distance (4, 3, 2, 1): the estimate at 4 km rests on **a single pair** and has almost no reliability. This is the opposite of what happens in two dimensions, where distant pairs are numerous, but it is a reminder to read a variogram with an eye on the counts.

### Solution 9.6

(a) $\Gamma=\begin{pmatrix}0&2\\2&0\end{pmatrix}$ (because $\gamma(4)=2$) and $\gamma_0=(\gamma(1),\gamma(3))^\top=(0.5,\,1.5)^\top$. The equations are $2\lambda_2+m=0.5$, $2\lambda_1+m=1.5$ and $\lambda_1+\lambda_2=1$. Subtracting the first from the second, $2(\lambda_1-\lambda_2)=1$, so $\lambda_1=0.75$, $\lambda_2=0.25$ and $m=0$. The prediction is $0.75\times20+0.25\times30=22.5$ and the variance $\lambda^\top\gamma_0+m=0.75\times0.5+0.25\times1.5=0.75$. This is linear interpolation (from 20 to 30 over 4 km, hence 22.5 at 1 km).

(b) **No**: the kriging variance $\lambda^\top\gamma_0+m$ depends only on the **geometry** (the distances) and the variogram, never on the measured values. The weights are the same, so the prediction would be $0.75\times0+0.25\times100=25$ and the variance would still be $0.75$. Kriging says how informative the *sampling design* is, not whether the observed data are "surprising".

```python
for values in ([20.0, 30.0], [0.0, 100.0]):
    pred, var, lam = ordinary_kriging(np.array([[0.0, 0], [4, 0]]), np.array(values), np.array([[1.0, 0]]), linear, (0.5,))
    print("values", values, "-> weights", lam.ravel().round(3), "| prediction", pred.round(3), "| variance", var.round(3))
```
<!--output-->
```text
values [20.0, 30.0] -> weights [0.75 0.25] | prediction [22.5] | variance [0.75]
values [0.0, 100.0] -> weights [0.75 0.25] | prediction [25.] | variance [0.75]
```

### Solution 9.7

We build $x$ as a mixture of standardized `sales_per_capita` and another, independent SAR field, then we aggregate.

```python
Wr = standardize_rows(queen_contiguity(12, 12))
rng7 = np.random.default_rng(5)
A7 = np.linalg.inv(np.eye(144) - 0.9 * Wr)
y7 = zones["sales_per_capita"].to_numpy()
field = A7 @ rng7.normal(size=144)
x7 = 0.5 * (y7 - y7.mean()) / y7.std() + 0.87 * field / field.std()

def aggregate(v, k):
    m = 12 // k
    return v.reshape(12, 12).reshape(m, k, m, k).mean(axis=(1, 3)).ravel()

rows = []
for k in (1, 2, 3, 4, 6):
    m = 12 // k
    ya, xa = aggregate(y7, k), aggregate(x7, k)
    I_k = moran(ya, standardize_rows(queen_contiguity(m, m))) if m >= 3 else np.nan
    rows.append({"block": f"{k} x {k}", "zones": m * m, "corr(x, sales)": np.corrcoef(xa, ya)[0, 1],
                 "std_dev_sales": ya.std(), "Moran_sales": I_k, "E[I]": -1 / (m * m - 1) if m >= 3 else np.nan})
with pd.option_context("display.float_format", "{:.3f}".format, "display.width", 150):
    print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
block  zones  corr(x, sales)  std_dev_sales  Moran_sales   E[I]
1 x 1    144           0.597         13.468        0.621 -0.007
2 x 2     36           0.619         11.142        0.570 -0.029
3 x 3     16           0.646         10.010        0.291 -0.067
4 x 4      9           0.774          9.350       -0.054 -0.125
6 x 6      4           0.869          8.431          NaN    NaN
```

The **correlation increases** with aggregation (from 0.60 on the 144 zones to 0.87 on the 4 blocks of $6\times6$), and the **standard deviation** of sales decreases (from 13.5 to 8.4: block averages smooth out the fluctuations). **Moran's I** drops: from 0.62 to 0.57 ($2\times2$ blocks), to 0.29 ($3\times3$, that is, 16 zones), then to $-0.05$ ($4\times4$, that is, 9 zones), to be compared with $-0.125$ under chance for 9 zones. At this scale, the autocorrelation has practically disappeared (and with 9 zones, a test would have very little power anyway).

The same people, the same sales, and a different "result" for each partition: this is the **modifiable areal unit problem** (MAUP). A correlation computed on zones is true only for **that partition**: it cannot be carried over to individuals (the ecological fallacy), or to another partition, without caution.

### Solution 9.8

We simulate chance by shuffling the values of `sales_noise`, and for each cell we compute the local indicator $I_i=z_i(Wz)_i/m_2$.

```python
rng8 = np.random.default_rng(8)
zb = zones["sales_noise"].to_numpy() - zones["sales_noise"].mean()
m2 = zb @ zb / 144
perms = np.argsort(rng8.random((3000, 144)), axis=1)
Zs = zb[perms]
Ii_sim = Zs * (Zs @ Wr.T) / m2                                   # (3000, 144): local indicators under H0
k_neigh = queen_contiguity(12, 12).sum(axis=1)
rows = []
for kk in (3, 5, 8):
    cols = k_neigh == kk
    rows.append({"neighbors": kk, "cells": int(cols.sum()), "variance of I_i": Ii_sim[:, cols].var(), "variance x k": Ii_sim[:, cols].var() * kk})
print(pd.DataFrame(rows).round(3).to_string(index=False))
```
<!--output-->
```text
 neighbors  cells  variance of I_i  variance x k
         3      4            0.333         1.000
         5     40            0.191         0.957
         8    100            0.117         0.936
```

The variance of $I_i$ is about **2.8 times larger** for a corner (3 neighbors) than for an interior cell (8 neighbors), to be compared with the theoretical ratio $8/3\approx2.67$. The "variance x k" column is roughly constant, which confirms the $1/k$ law: the average of the neighbors is noisier when there are fewer of them. An edge zone therefore looks like an extreme value by chance more easily, and a p-value computed with the **same** distribution for all zones would declare it significant too often. The **conditional permutations** of 9.2.4 avoid this trap, because they draw exactly the right number of neighbors for each zone. As a precaution, examine the edge zones separately.

### Solution 9.9

For each $\rho$, we simulate 4,000 SAR fields and compare the variance of one zone with that of the mean of the 144 zones.

```python
rng9 = np.random.default_rng(9)
rows = []
for rho in (0.3, 0.5, 0.7, 0.9, 0.95):
    Y9 = np.linalg.inv(np.eye(144) - rho * Wr) @ rng9.normal(size=(144, 4000))
    rows.append({"rho": rho, "variance of one zone": Y9.var(), "variance of the mean": Y9.mean(axis=0).var(), "n_eff": Y9.var() / Y9.mean(axis=0).var()})
print(pd.DataFrame(rows).round(3).to_string(index=False))
```
<!--output-->
```text
 rho  variance of one zone  variance of the mean  n_eff
0.30                 1.052                 0.014 75.715
0.50                 1.179                 0.028 42.577
0.70                 1.555                 0.077 20.203
0.90                 3.917                 0.708  5.532
0.95                 8.383                 2.805  2.989
```

The effective number of observations **collapses** as $\rho$ increases: from about 76 for $\rho=0.3$, it falls to 43 for $\rho=0.5$, to 20 for $\rho=0.7$, to 5.5 for $\rho=0.9$ (the value in section 9.2.5) and to 3 for $\rho=0.95$. Even with moderate dependence ($\rho=0.5$), the 144 zones carry only as much information as about 43 independent observations. This is why the usual tests are overconfident.

### Solution 9.10

(a) The cells have an area of $2.5\times2.5=6.25$ km² and the intensity is $\lambda=1$ per km²: the number of points in a cell approximately follows a Poisson distribution with mean $6.25$, so $\mathbb P(\text{empty})=e^{-6.25}\approx0.0019$. More exactly, given $n=100$ points, each point falls outside a given cell with probability $\frac{15}{16}$: $\mathbb P(\text{empty})=(15/16)^{100}\approx0.0016$. For 16 cells, the average number of empty cells is $16\times0.0016\approx0.025$: under complete randomness, we expect **almost never** to see an empty cell.

```python
print("e^-6.25 =", round(float(np.exp(-6.25)), 5), "| (15/16)^100 =", round((15 / 16) ** 100, 5), "| 16 x (15/16)^100 =", round(16 * (15 / 16) ** 100, 4))
rng10 = np.random.default_rng(10)
empty = [(quadrat_counts(poisson_pattern(100, rng10)) == 0).sum() for _ in range(5000)]
print("mean number of empty cells over 5000 CSR patterns:", round(float(np.mean(empty)), 4), "| share of patterns with at least one empty cell:", round(float(np.mean(np.array(empty) > 0)), 4))
print("empty cells in the clustered pattern:", int((quadrat_counts(patterns["clustered (Thomas)"]) == 0).sum()), "out of 16")
```
<!--output-->
```text
e^-6.25 = 0.00193 | (15/16)^100 = 0.00157 | 16 x (15/16)^100 = 0.0252
mean number of empty cells over 5000 CSR patterns: 0.0226 | share of patterns with at least one empty cell: 0.0224
empty cells in the clustered pattern: 7 out of 16
```

(b) The simulation confirms the calculation (0.023 empty cells on average, versus 0.025 calculated). The clustered pattern of 9.4 has **7 empty cells out of 16**: a nearly impossible event under chance, and another face of clustering. (Note that this pattern has 75 points, not 100, which makes empty cells a little more plausible without changing the conclusion.)

### Solution 9.11

Let $\delta=Z(s+h)-Z(s)$. By stationarity, $\mathbb E[Z(s+h)]=\mathbb E[Z(s)]=\mu$, so $\mathbb E[\delta]=0$ and $\mathbb E[\delta^2]=\operatorname{Var}(\delta)$. By definition of the semivariogram, $\gamma(h)=\frac12\mathbb E[\delta^2]$. The estimator $\hat\gamma(h)$ is an average of $\frac12\delta^2$ over pairs **whose distance is $h$**, so its expected value is $\gamma(h)$: it is unbiased **with $\mu$ unknown** (unlike the empirical covariance, which requires estimating the mean). The only bias comes from grouping into bins (we compare with $\gamma$ at the mean distance of the bin) and from possible trends. Let us check by simulation.

```python
collected = []
for seed in range(300, 360):
    d_sim, _ = deliveries(seed=seed)
    collected.append(empirical_variogram(d_sim[["x", "y"]].to_numpy(), d_sim["delivery_days"].to_numpy()))
h_mean = np.mean([e["h"].to_numpy() for e in collected], axis=0)
g_mean = np.mean([e["gamma"].to_numpy() for e in collected], axis=0)
g_se = np.std([e["gamma"].to_numpy() for e in collected], axis=0, ddof=1) / np.sqrt(len(collected))
true_g = gamma_exp(h_mean, 0.4, 1.0, 12.0)
print(pd.DataFrame({"h": h_mean, "mean_gamma": g_mean, "se_of_mean": g_se, "true_gamma": true_g, "gap_%": 100 * (g_mean / true_g - 1)}).round(3).to_string(index=False))
```
<!--output-->
```text
     h  mean_gamma  se_of_mean  true_gamma  gap_%
 3.324       0.632       0.011       0.642 -1.592
 7.745       0.867       0.014       0.876 -0.956
12.636       1.033       0.019       1.051 -1.751
17.593       1.164       0.022       1.169 -0.416
22.548       1.242       0.027       1.247 -0.389
27.549       1.303       0.030       1.299  0.277
32.529       1.329       0.032       1.334 -0.326
37.509       1.367       0.037       1.356  0.809
42.512       1.404       0.036       1.371  2.385
47.503       1.405       0.037       1.381  1.719
```

The average over 60 datasets matches the true variogram at every distance, to within 2.5%, and the gaps stay of the order of the standard error of the mean (the `se_of_mean` column): nothing suggests a bias. But look at that column of standard errors: it **grows with distance**. This is the sign of a strong correlation between neighboring distance bins and of large fluctuations from one dataset to another at long distances. An average of 60 datasets is precise, but **a single** real dataset is a single draw, hence the spread of the fitted parameters seen in 9.3.3.

### Solution 9.12

(a) By definition, $K(r)=\int_0^r 2\pi s\,g(s)\,ds$ (the average number of other points within $r$, divided by $\lambda$, is the integral of the pair correlation function over the disk). So
$$K(r)=\pi r^2+\frac{2\pi}{4\pi\kappa\sigma^2}\int_0^r s\,e^{-s^2/(4\sigma^2)}\,ds.$$
Now $\int_0^r s\,e^{-s^2/(4\sigma^2)}ds=2\sigma^2\big(1-e^{-r^2/(4\sigma^2)}\big)$, hence
$$K(r)=\pi r^2+\frac{1}{2\kappa\sigma^2}\cdot2\sigma^2\big(1-e^{-r^2/(4\sigma^2)}\big)=\pi r^2+\frac1\kappa\big(1-e^{-r^2/(4\sigma^2)}\big).$$
Notice that $K$ depends neither on $\mu$ nor on the total intensity: the excess over chance is $\frac1\kappa(1-e^{-r^2/(4\sigma^2)})$, and it tends to $1/\kappa$ (the average number of centers per km² is $\kappa$, so $1/\kappa$ is the average area per center). (b) Let us simulate.

```python
def K_thomas_theory(r, kappa, sigma):
    return np.pi * r ** 2 + (1 / kappa) * (1 - np.exp(-r ** 2 / (4 * sigma ** 2)))

rs12 = np.array([0.25, 0.5, 1.0, 1.5, 2.0])
for kappa, mu, sigma, B in [(0.5, 2, 0.4, 500), (0.08, 12, 0.4, 300)]:
    rng12 = np.random.default_rng(12)
    Ks, sizes = [], []
    while len(Ks) < B:
        pts12 = thomas_pattern(kappa, mu, sigma, rng12)
        if len(pts12) > 10:
            Ks.append(ripley_K(pts12, rs12))
            sizes.append(len(pts12))
    Ks = np.array(Ks)
    theory = K_thomas_theory(rs12, kappa, sigma)
    tab = pd.DataFrame({"r": rs12, "pi r^2 (random)": np.pi * rs12 ** 2, "theoretical K": theory, "simulated K (mean)": np.nanmean(Ks, axis=0)})
    tab["gap_%"] = 100 * (tab["simulated K (mean)"] / tab["theoretical K"] - 1)
    print(f"kappa = {kappa}, mu = {mu}, sigma = {sigma}  ({B} patterns) | number of points: mean {np.mean(sizes):.0f}, "
          f"std dev {np.std(sizes):.0f}, coefficient of variation {np.std(sizes) / np.mean(sizes):.0%}")
    print(tab.round(2).to_string(index=False))
    print()
```
<!--output-->
```text
kappa = 0.5, mu = 2, sigma = 0.4  (500 patterns) | number of points: mean 101, std dev 17, coefficient of variation 16%
   r  pi r^2 (random)  theoretical K  simulated K (mean)  gap_%
0.25             0.20           0.38                0.38  -0.15
0.50             0.79           1.43                1.43  -0.19
1.00             3.14           4.72                4.68  -0.82
1.50             7.07           9.01                8.81  -2.25
2.00            12.57          14.56               13.96  -4.13

kappa = 0.08, mu = 12, sigma = 0.4  (300 patterns) | number of points: mean 97, std dev 31, coefficient of variation 32%
   r  pi r^2 (random)  theoretical K  simulated K (mean)  gap_%
0.25             0.20           1.36                1.46   7.63
0.50             0.79           4.83                5.16   6.94
1.00             3.14          13.02               13.67   4.95
1.50             7.07          19.20               19.05  -0.77
2.00            12.57          25.04               23.21  -7.34
```

For the first setting (weak, numerous clusters: 2 offspring per center on average), the simulation recovers the theory to within 1% up to $r=1$ km, then falls below it by 2.3% at 1.5 km and by 4.1% at 2 km. For the second (strong clusters: 12 offspring per center), the gaps are much larger and of **varying sign**: $+7.6\%$ at 0.25 km, $+5\%$ at 1 km, $-7.3\%$ at 2 km.

**This does not mean that the formula is wrong**, but that the **estimator** $\hat K$ is biased when the total number of points varies a lot from one pattern to another: the coefficient of variation of $n$ is 16% for the first setting and 32% for the second (see the line printed above each table). A probable cause is that the estimator divides by a random number of points, itself correlated with the neighbor counts: the expected value of a ratio is not the ratio of the expected values. In addition, at long distances, the border method uses only a small fraction of the points (at 2 km, only those more than 2 km from the edge, that is, 36%). The moral: **do not overinterpret $\hat K$ for strongly clustered patterns or at long distances**, which is what the rule of not going beyond a quarter of the side of the window sums up.


---

# Volume project and self-assessment — exercises and applications

> 🧭 This workbook chapter closes Volume II. It contains the **volume project** (a complete modeling study: forecast the sales, understand who buys again, put a value on a customer, measure their lifetime, then decide) and **forty-two self-assessment questions** with their answers. It goes with the key points of the book and uses the data `customers.csv` and `monthly_sales.csv` from the `data/` folder: these data are **simulated**, which lets us reveal at the end what had been programmed.

## Volume project

> "Forecasting is easy: you only have to be wrong honestly, and say by how much."

In the workbook of Volume I, the closing project put simple measurements together. Here, we put **models** together: a time series to forecast, a generalized linear model to understand who buys again and how much each customer spends, a survival model to know how long a customer stays. In the end, these three results combine into a **decision**: is the welcome offer worth its cost?

> 🧭 **How to read this project.** It introduces no new concept: each step points to the section where the method is explained. The best way to use it: read the brief (P.1), close the book, try to answer by yourself, then compare. The data are **simulated** (see the introduction of the volume): in P.8, we will reveal what had been programmed and see how much of it our models recovered.

### P.1 The brief

Early January 2026, the owner writes to you:

> *"Hello! 2025 is closed and I am preparing the budget for 2026. I have four questions.*
>
> *1. How much am I going to sell in 2026, month by month? I need a range, not just a figure: I have to plan my cash flow.*
>
> *2. The welcome offer that I give at random to new customers: does it make them come back? And by how much?*
>
> *3. How much does a customer bring me per year? Does it depend on age, on the channel?*
>
> *4. And how long does a customer stay? What I would really like to know is what a customer is worth, and whether the welcome offer (it costs me about \$10 per customer) is worth it. Thank you!"*

The method follows six steps. Each one relies on a chapter of the volume.

| Step | Question | Tool | Chapter |
|---|---|---|---|
| **1. Check** | Are the data reliable? | checks, assertions | workbook of Volume I (project) |
| **2. Forecast** | The sales of 2026 | SARIMA with exogenous variables, backtest | 4 |
| **3. Understand repurchase** | Effect of the welcome offer | logistic regression | 2 (2.2, 2.4) |
| **4. Put a value** | How much does a customer bring in? | Tweedie / Gamma model | 2 (2.3, 2.6), 1 |
| **5. Last** | How long does a customer stay? | Kaplan-Meier, Cox | 5 |
| **6. Decide** | What is a customer worth? Does the offer pay for itself? | combining the models + uncertainty | 5, 6 (bootstrap: Volume I, section 3.3.5) |

### P.2 Step 1: load and check

```python
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore")        # convergence warnings are examined one by one in the text

customers = pd.read_csv("data/customers.csv", parse_dates=["signup_date"])
sales = pd.read_csv("data/monthly_sales.csv", parse_dates=["month"], index_col="month")
sales.index.freq = "MS"
```

Before any analysis, we **test** the data: each check is a question whose expected answer we already know.

```python
checks = {
    "2,000 customers, unique identifiers": customers["customer_id"].is_unique and len(customers) == 2000,
    "no missing value (customers)": int(customers.isna().sum().sum()) == 0,
    "welcome_offer is only 0 or 1": set(customers["welcome_offer"]) == {0, 1},
    "spend is zero if and only if there is no order": bool(((customers["annual_spend"] == 0) == (customers["orders_per_year"] == 0)).all()),
    "tenure is zero or positive": bool((customers["tenure_months"] >= 0).all()),
    "120 consecutive months with no gap": len(sales) == 120 and bool((sales.index == pd.date_range("2016-01-01", periods=120, freq="MS")).all()),
    "revenue strictly positive": bool((sales["revenue"] > 0).all()),
}
for name, ok in checks.items():
    print("OK  " if ok else "FAIL", name)
assert all(checks.values())
```
<!--output-->
```text
OK   2,000 customers, unique identifiers
OK   no missing value (customers)
OK   welcome_offer is only 0 or 1
OK   spend is zero if and only if there is no order
OK   tenure is zero or positive
OK   120 consecutive months with no gap
OK   revenue strictly positive
```

As in the project of Volume I, a check that fails **stops** the program: a noisy crash is better than a wrong report.

### P.3 Step 2: forecast the sales of 2026 (question 1)

#### P.3.1 Look first, then set benchmarks

A time series is **drawn** before it is modeled (chapter 4, section 4.1). On the log scale, the seasonality becomes additive and the trend almost linear:

```python
y = np.log(sales["revenue"])
fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
ax[0].plot(sales.index, sales["revenue"], color="#2a78d6", lw=1.6)
ax[0].axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2020-06-30"), color="#e34948", alpha=0.15)
ax[0].text(pd.Timestamp("2020-03-15"), sales["revenue"].max() * 0.93, "2020", color="#e34948", fontsize=9)
ax[0].set_title("Monthly revenue ($)")
ax[0].set_ylabel("$")
ax[1].plot(sales.index, y, color="#2a78d6", lw=1.6)
ax[1].set_title("Same series on the log scale")
ax[1].set_ylabel("log($)")
plt.tight_layout()
plt.savefig("figures/ch10-sales-series.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Left: the shop's monthly revenue from 2016 to 2025 (the red band marks the shutdown of spring 2020). Right: the same series on the log scale, where the seasonality has the same amplitude at every level.](figures/ch10-sales-series.png)

To judge a forecasting model, we need a **benchmark**: a method so simple that failing to beat it would be worrying. The most useful one here is the **seasonal naive forecast**: "each month will look like the same month of the last known year". Its variant **with drift** adds the mean yearly growth observed so far.

We train on 2016-2023 and test on 2024-2025: neither the model nor the benchmarks see the months they have to forecast (chapter 4, section 4.3). The error measure is the **MAPE**, the mean absolute percentage error.

```python
X = sales[["promo", "covid"]].astype(float)
train, test = slice(None, "2023-12-01"), slice("2024-01-01", None)

def mape(actual, forecast):
    return float(np.mean(np.abs(actual - forecast) / actual) * 100)

last_year = sales["revenue"]["2023"].to_numpy()                # the last known year
growth = (y[train] - y[train].shift(12)).mean()                # mean yearly growth, on the log scale
seasonal_naive = np.tile(last_year, 2)
naive_drift = np.concatenate([last_year * np.exp(growth), last_year * np.exp(2 * growth)])
print(f"MAPE of the seasonal naive over 2024-2025            : {mape(sales['revenue'][test], seasonal_naive):.2f}%")
print(f"MAPE of the seasonal naive with drift over 2024-2025 : {mape(sales['revenue'][test], naive_drift):.2f}%")
```
<!--output-->
```text
MAPE of the seasonal naive over 2024-2025            : 13.49%
MAPE of the seasonal naive with drift over 2024-2025 : 6.70%
```

#### P.3.2 Fit and compare SARIMA models

Four candidates, all with a yearly seasonal component and the two exogenous variables `promo` (promotion this month) and `covid` (the 2020 shutdown):

```python
candidates = {
    "SARIMA(1,1,0)(0,1,1)12": dict(order=(1, 1, 0), seasonal_order=(0, 1, 1, 12), trend="n"),
    "SARIMA(1,1,1)(0,1,1)12": dict(order=(1, 1, 1), seasonal_order=(0, 1, 1, 12), trend="n"),
    "SARIMA(1,0,0)(0,1,1)12 + constant": dict(order=(1, 0, 0), seasonal_order=(0, 1, 1, 12), trend="c"),
    "SARIMA(2,0,0)(0,1,1)12 + constant": dict(order=(2, 0, 0), seasonal_order=(0, 1, 1, 12), trend="c"),
}
rows, fits = [], {}
for name, spec in candidates.items():
    res = sm.tsa.SARIMAX(y[train], exog=X[train], **spec).fit(disp=False)
    forecast = np.exp(res.get_forecast(24, exog=X[test]).predicted_mean)
    fits[name] = res
    rows.append({"model": name, "AIC": round(res.aic, 1), "test MAPE (%)": round(mape(sales["revenue"][test], forecast), 2)})
comparison = pd.DataFrame(rows)
print(comparison.to_string(index=False))
```
<!--output-->
```text
                            model    AIC  test MAPE (%)
           SARIMA(1,1,0)(0,1,1)12 -164.5           6.93
           SARIMA(1,1,1)(0,1,1)12 -176.7           8.23
SARIMA(1,0,0)(0,1,1)12 + constant -185.0           8.36
SARIMA(2,0,0)(0,1,1)12 + constant -184.0           8.29
```

> ⚠️ **AIC values can only be compared between models with the same order of differencing.** The two models "with a constant" received only the seasonal difference (d = 0), while the first two also received an ordinary difference (d = 1): their AICs are about different series. Comparing the AICs of one group with those of the other makes no sense, even if the table puts them side by side. It is the **MAPE over the test period**, measured on data the model has not seen, that decides here (chapter 4, section 4.3).

We keep the model that does best on the test. Its MAPE, 6.93%, clearly beats the seasonal naive (13.49%), but it is only level with the naive with drift (6.70%): over this window, most of the gain comes from growth (chapter 4, section 4.3). What the model adds is the effect of promotions and forecast intervals. We then look at whether its residuals resemble white noise: if they do not, the model has left some signal behind.

```python
best = comparison.sort_values("test MAPE (%)").iloc[0]["model"]
res = fits[best]
print("model kept:", best)
from statsmodels.stats.diagnostic import acorr_ljungbox
residuals = res.resid[13:]          # we drop the first residuals, dominated by the initialization
lb = acorr_ljungbox(residuals, lags=[12, 24], model_df=2, return_df=True)    # 2 AR/MA parameters estimated
print(lb.round(3).to_string())
```
<!--output-->
```text
model kept: SARIMA(1,1,0)(0,1,1)12
    lb_stat  lb_pvalue
12   13.760      0.184
24   25.206      0.287
```

The Ljung-Box p-values (chapter 4, section 4.1) are high: we detect no residual autocorrelation. The model has captured the structure.

#### P.3.3 Forecast 2026

We refit the chosen model on **all 120 months**, then forecast the 12 months of 2026. We have to supply the future values of the exogenous variables: no new shutdown (`covid` = 0), and an assumption about promotions. The owner plans a promotion in December, as in 2025:

```python
spec = candidates[best]
final = sm.tsa.SARIMAX(y, exog=X, **spec).fit(disp=False)
future = pd.date_range("2026-01-01", periods=12, freq="MS")
X_future = pd.DataFrame({"promo": 0.0, "covid": 0.0}, index=future)
X_future.loc["2026-12-01", "promo"] = 1.0
pred = final.get_forecast(12, exog=X_future)
ci = pred.conf_int(alpha=0.05)
outlook = pd.DataFrame({
    "forecast": np.exp(pred.predicted_mean),
    "low_95": np.exp(ci.iloc[:, 0]),
    "high_95": np.exp(ci.iloc[:, 1]),
}).round(0)
outlook.index = outlook.index.strftime("%Y-%m")
print(outlook.to_string())
print()
total_2025 = sales.loc["2025", "revenue"].sum()
total_2026 = outlook["forecast"].sum()
print(f"2025 total: ${total_2025:,.0f}   2026 forecast total: ${total_2026:,.0f}   ({100 * (total_2026 / total_2025 - 1):+.1f}%)")
```
<!--output-->
```text
         forecast  low_95  high_95
2026-01    1517.0  1306.0   1762.0
2026-02    1835.0  1504.0   2241.0
2026-03    2407.0  1893.0   3060.0
2026-04    2531.0  1923.0   3331.0
2026-05    2838.0  2091.0   3852.0
2026-06    3087.0  2212.0   4309.0
2026-07    3215.0  2245.0   4603.0
2026-08    2972.0  2026.0   4360.0
2026-09    2324.0  1549.0   3487.0
2026-10    2023.0  1320.0   3101.0
2026-11    2681.0  1714.0   4194.0
2026-12    4599.0  2883.0   7335.0

2025 total: $27,630   2026 forecast total: $32,029   (+15.9%)
```

The 95% bounds move apart as we go further into the future: the uncertainty accumulates. Here is the forecast as a picture:

```python
fig, ax = plt.subplots(figsize=(10, 3.9))
recent = sales.loc["2023":]
ax.plot(recent.index, recent["revenue"], color="#2a78d6", lw=1.8, label="observed")
ax.plot(future, np.exp(pred.predicted_mean), color="#eb6834", lw=1.8, label="2026 forecast")
ax.fill_between(future, np.exp(ci.iloc[:, 0]), np.exp(ci.iloc[:, 1]), color="#eb6834", alpha=0.18, label="95% interval")
ax.set_ylabel("revenue ($)")
ax.set_title("Forecast of monthly revenue for 2026")
ax.legend(frameon=False, loc="upper left")
plt.tight_layout()
plt.savefig("figures/ch10-forecast-2026.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Revenue observed since 2023 and month-by-month forecast for 2026, with a 95% prediction interval.](figures/ch10-forecast-2026.png)

> ⚠️ **What the interval does not cover.** The 95% interval assumes that the **mechanism stays the same** in 2026. It covers neither a new crisis, nor new competition, nor a change of strategy. Moreover, the forecast is made on the logarithm and then brought back to the original scale: it is a forecast of the **median** of the month, slightly below its mean (chapter 4, section 4.3: the expected value of an exponential is greater than the exponential of the expected value). For cash flow, it is therefore wiser to look at the lower bound than at the central value.

> 🧪 **Two forecasts for the same year: which one should we believe?** In chapter 4 (section 4.3.7), the chosen model combines a seasonal difference and a deterministic trend; it forecasts **\$29,169** for 2026 (+5.6%), with a 95% interval from \$27,073 to \$31,397. The model chosen here (ordinary and seasonal differences, no trend) forecasts **\$32,029** (+15.9%), **above** the upper bound of that interval. The two models describe the same series and both can be defended, but their assumptions about the trend differ. The gap is a reminder that, on top of the statistical uncertainty that each interval measures, there is a **model uncertainty** that no interval measures. In practice, we deal with it by comparing several models, by looking at how far apart they are in a backtest (which is what this step does), and by presenting a **range** rather than a single figure.

### P.4 Step 3: does the welcome offer bring customers back? (question 2)

The variable to be explained is binary (`repurchase_12m`): a **logistic regression** (chapter 2, section 2.2). Above all, the offer was **assigned at random**: this is the ideal situation, in which the effect can be read as a **causal** effect (chapter 7 explains why). The other variables (age, channel) are there to refine, not to identify.

First the raw comparison, then the model:

```python
print(customers.groupby("welcome_offer")["repurchase_12m"].agg(customers="count", repurchase_rate="mean").round(3).to_string())
print()
logit = smf.logit("repurchase_12m ~ welcome_offer + I(age - 36) + C(acquisition_channel)", customers).fit(disp=0)
tab = pd.DataFrame({"coef": logit.params, "odds_ratio": np.exp(logit.params),
                    "CI95_low": np.exp(logit.conf_int()[0]), "CI95_high": np.exp(logit.conf_int()[1]),
                    "p": logit.pvalues}).round(3)
print(tab.to_string())
```
<!--output-->
```text
               customers  repurchase_rate
welcome_offer                            
0                    985            0.448
1                   1015            0.569

                                    coef  odds_ratio  CI95_low  CI95_high      p
Intercept                          0.031       1.031     0.847      1.255  0.761
C(acquisition_channel)[T.Social]  -0.463       0.629     0.502      0.789  0.000
C(acquisition_channel)[T.Website] -0.168       0.846     0.669      1.069  0.161
welcome_offer                      0.493       1.638     1.370      1.957  0.000
I(age - 36)                       -0.015       0.985     0.976      0.993  0.000
```

A coefficient is interpreted on the **logit** scale; we make it readable by taking its exponential, which gives an **odds ratio**. But an odds ratio is not a difference in probability, and the difference is what the owner wants: "by how much does the offer raise the probability of buying again?". We compute it by **predicting two worlds**: the world where every customer received the offer, and the one where nobody did (the "average marginal effect"). We then give it a confidence interval with the **bootstrap** (Volume I, section 3.3.5).

```python
def offer_effect(df):
    m = smf.logit("repurchase_12m ~ welcome_offer + I(age - 36) + C(acquisition_channel)", df).fit(disp=0)
    return float((m.predict(df.assign(welcome_offer=1)) - m.predict(df.assign(welcome_offer=0))).mean())

ame = offer_effect(customers)
rng = np.random.default_rng(2026)
boot = np.array([offer_effect(customers.sample(len(customers), replace=True, random_state=int(s)))
                 for s in rng.integers(0, 2**31 - 1, 300)])
ame_low, ame_high = np.percentile(boot, [2.5, 97.5])
print(f"average effect of the offer on the probability of buying again: {100 * ame:+.1f} points")
print(f"95% confidence interval (bootstrap, 300 resamples): [{100 * ame_low:+.1f}, {100 * ame_high:+.1f}] points")
```
<!--output-->
```text
average effect of the offer on the probability of buying again: +12.1 points
95% confidence interval (bootstrap, 300 resamples): [+7.6, +16.3] points
```

It remains to check that the model is **usable**. Two checks (chapter 2, section 2.4): its power to discriminate (the area under the ROC curve) and its **calibration** (when the model says "60%", do we see about 60% of repurchases?).

```python
from sklearn.metrics import roc_auc_score
p = logit.predict(customers)
print(f"AUC: {roc_auc_score(customers['repurchase_12m'], p):.3f}")
fifth = pd.qcut(p, 5, labels=False)
calib = customers.assign(p=p, group=fifth).groupby("group").agg(
    customers=("p", "size"), mean_predicted_prob=("p", "mean"), observed_rate=("repurchase_12m", "mean")).round(3)
print(calib.to_string())
```
<!--output-->
```text
AUC: 0.597
       customers  mean_predicted_prob  observed_rate
group                                               
0            410                0.386          0.371
1            394                0.462          0.497
2            398                0.512          0.515
3            400                0.560          0.538
4            398                0.630          0.631
```

> 💡 **Reading a modest AUC.** An AUC close to 0.6 means that the model does not rank customers very well one by one: knowing that a customer is young, came from social media and received the offer helps little to predict **their** repurchase, because most of the variability comes from factors that we do not observe. This does not contradict the quality of the estimate of the **average effect** of the offer: you can estimate an average difference very precisely and still predict each individual badly. Predicting and explaining are two different tasks.

### P.5 Step 4: how much does a customer bring in? (question 3)

Annual spend is positive, skewed, with **13% of zeros** (the customers without an order): neither the normal distribution nor the Gamma model alone (which requires strictly positive values) is suitable. Two solutions from chapter 2:

1. the **Tweedie** model (section 2.6), which handles the zeros and the positive part in one go;
2. a **two-part model** (sections 2.3 and 2.6): a logistic regression for "does the customer place at least one order?", then a Gamma on the spend of the buyers.

```python
customers["buys"] = (customers["orders_per_year"] > 0).astype(int)
formula = "~ I(age - 36) + C(acquisition_channel) + welcome_offer"

tweedie = smf.glm("annual_spend " + formula, customers,
                  family=sm.families.Tweedie(var_power=1.5, link=sm.families.links.Log())).fit()
part1 = smf.logit("buys " + formula, customers).fit(disp=0)
part2 = smf.glm("annual_spend " + formula, customers[customers["buys"] == 1],
                family=sm.families.Gamma(sm.families.links.Log())).fit()

two_parts = part1.predict(customers) * part2.predict(customers)
print(f"mean annual spend observed              : ${customers['annual_spend'].mean():.1f}")
print(f"predicted by the Tweedie model          : ${tweedie.predict(customers).mean():.1f}")
print(f"predicted by the two-part model         : ${two_parts.mean():.1f}")
print(f"correlation between the two predictions : {np.corrcoef(tweedie.predict(customers), two_parts)[0, 1]:.3f}")
print()
coefs = pd.DataFrame({"Tweedie": tweedie.params, "Gamma (buyers)": part2.params}).round(3)
coefs["Tweedie effect (%)"] = ((np.exp(coefs["Tweedie"]) - 1) * 100).round(1)
coefs.loc["Intercept", "Tweedie effect (%)"] = np.nan      # the intercept is not read as a percentage
print(coefs.to_string())
print()
print(f"effect of the offer on the probability of at least one order: logit coef = {part1.params['welcome_offer']:+.3f}, p = {part1.pvalues['welcome_offer']:.2f}")
```
<!--output-->
```text
mean annual spend observed              : $247.0
predicted by the Tweedie model          : $247.0
predicted by the two-part model         : $247.0
correlation between the two predictions : 1.000

                                   Tweedie  Gamma (buyers)  Tweedie effect (%)
Intercept                            5.766           5.880                 NaN
C(acquisition_channel)[T.Social]    -0.555          -0.499               -42.6
C(acquisition_channel)[T.Website]   -0.151          -0.152               -14.0
I(age - 36)                          0.008           0.008                 0.8
welcome_offer                       -0.014          -0.010                -1.4

effect of the offer on the probability of at least one order: logit coef = -0.027, p = 0.84
```

The two approaches give practically identical predictions. The coefficients of a model with a log link are read as **percentages**: `exp(coef) - 1` is the relative change in mean spend for one unit of the variable. The table shows a result that is **nuanced, and important for what follows**: the welcome offer has practically **no effect** on annual spend (nor on the probability of placing an order), whereas the acquisition channel has a clear one.

```python
profiles = pd.DataFrame({"age": [25, 25, 40, 40], "acquisition_channel": ["Social", "Shop", "Social", "Shop"],
                         "welcome_offer": [0, 0, 0, 0]})
profiles["annual_value_$"] = tweedie.predict(profiles).round(1)
print(profiles.to_string(index=False))
```
<!--output-->
```text
 age acquisition_channel  welcome_offer  annual_value_$
  25              Social              0           167.5
  25                Shop              0           291.8
  40              Social              0           189.2
  40                Shop              0           329.8
```

### P.6 Step 5: how long does a customer stay? (question 4)

Here, the duration is **censored**: for 1,023 customers out of 2,000, no departure was observed (they are still here in December 2025, or were lost to follow-up before that). Ignoring them, or treating them as departures, would bias everything (chapter 5, section 5.1). We start with the **Kaplan-Meier estimator** of the survival function, written by hand (section 5.2): at each departure date, we multiply the survival by the proportion of customers who survived among those who were still here.

```python
def kaplan_meier(durations, events):
    """Returns the departure times and the matching survival S(t)."""
    durations, events = np.asarray(durations, float), np.asarray(events, int)
    times = np.unique(durations[events == 1])
    s, curve = 1.0, []
    for t in times:
        at_risk = np.sum(durations >= t)
        departures = np.sum((durations == t) & (events == 1))
        s *= 1 - departures / at_risk
        curve.append(s)
    return times, np.array(curve)

def survival_at(t, times, curve):
    """S(t): value of the step function at t (1 before the first departure)."""
    i = np.searchsorted(times, t, side="right") - 1
    return 1.0 if i < 0 else curve[i]

def median_survival(times, curve):
    below = np.where(curve <= 0.5)[0]
    return float(times[below[0]]) if len(below) else np.nan

for name, g in customers.groupby("welcome_offer"):
    t, s = kaplan_meier(g["tenure_months"], g["churn"])
    print(f"offer = {name}: median = {median_survival(t, s):.1f} months;  "
          f"survival at 12, 24, 36 months = {survival_at(12, t, s):.3f}, {survival_at(24, t, s):.3f}, {survival_at(36, t, s):.3f}")
```
<!--output-->
```text
offer = 0: median = 28.1 months;  survival at 12, 24, 36 months = 0.790, 0.573, 0.393
offer = 1: median = 36.6 months;  survival at 12, 24, 36 months = 0.858, 0.691, 0.509
```

Let us check our implementation against the one in `statsmodels`, then fit the **Cox model** (section 5.3), which estimates the effect of several variables at once on the hazard of leaving:

```python
from statsmodels.duration.survfunc import SurvfuncRight
g1 = customers[customers["welcome_offer"] == 1]
sf = SurvfuncRight(g1["tenure_months"], g1["churn"])
t_h, s_h = kaplan_meier(g1["tenure_months"], g1["churn"])
gaps = [abs(survival_at(t, t_h, s_h) - float(sf.surv_prob[max(np.searchsorted(sf.surv_times, t, side="right") - 1, 0)]))
        for t in range(6, 61, 6)]
print(f"largest gap with statsmodels on the grid 6, 12, ..., 60 months: {max(gaps):.1e}")

from statsmodels.duration.hazard_regression import PHReg
exog = pd.get_dummies(customers[["welcome_offer", "age", "acquisition_channel"]], columns=["acquisition_channel"], drop_first=True, dtype=float)
cox = PHReg(customers["tenure_months"], exog, status=customers["churn"]).fit()
summary = pd.DataFrame({"coef": cox.params, "hazard_ratio": np.exp(cox.params),
                        "CI95_low": np.exp(cox.params - 1.96 * cox.bse), "CI95_high": np.exp(cox.params + 1.96 * cox.bse),
                        "p": cox.pvalues}, index=exog.columns).round(3)
print(summary.to_string())
```
<!--output-->
```text
largest gap with statsmodels on the grid 6, 12, ..., 60 months: 2.2e-16
                              coef  hazard_ratio  CI95_low  CI95_high    p
welcome_offer               -0.406         0.666     0.587      0.756  0.0
age                         -0.014         0.986     0.981      0.992  0.0
acquisition_channel_Social   0.635         1.887     1.600      2.226  0.0
acquisition_channel_Website  0.326         1.385     1.164      1.648  0.0
```

A **hazard ratio** below 1 means that the variable *reduces* the hazard of leaving. The welcome offer reduces the hazard of leaving by about a third; the customers who arrived through social media or the website leave faster than those of the shop (the reference).

### P.7 Step 6: what is a customer worth, and does the offer pay for itself?

Let us put the pieces together. The **value of a customer** over a given horizon is the sum of what they will spend as long as they stay, **discounted** (a dollar in five years is worth less than a dollar today). Let $A$ be the yearly **margin** (the part of the spend that is left after the cost of the products: this is what pays for the offer, not the revenue) and $S(t)$ the probability of staying at least $t$ years. Then, with a discount rate $\delta$:

$$\text{value}=A\int_0^{\tau}S(t)\,e^{-\delta t}\,dt$$

The integral is the **discounted restricted mean lifetime**: the number of weighted years that a customer spends with us within the horizon $\tau$. We take $\tau=5$ years and $\delta=8\%$ (working assumptions, to be discussed with the owner), and a gross margin rate of 40% (a working assumption, to be checked with the accountant), applied to the mean annual spend predicted by the Tweedie model.

```python
def discounted_lifetime(times, curve, horizon_months=60, rate=0.08):
    """Integrates S(t) e^(-rate t) over [0, horizon] (t in years), with the trapezoidal rule on a fine grid."""
    grid = np.linspace(0, horizon_months, 6001)
    S = np.array([survival_at(t, times, curve) for t in grid])
    f = S * np.exp(-rate * grid / 12)
    return float(np.sum((f[:-1] + f[1:]) / 2 * np.diff(grid)) / 12)

annual_spend = tweedie.predict(customers).mean()
margin_rate = 0.40
annual_margin = margin_rate * annual_spend
offer_cost = 10.0
results = {}
for name, g in customers.groupby("welcome_offer"):
    t, s = kaplan_meier(g["tenure_months"], g["churn"])
    d = discounted_lifetime(t, s)
    results[name] = d
    print(f"offer = {name}: discounted lifetime over 5 years = {d:.2f} years;  customer value = ${annual_margin * d:.0f}")
gain = annual_margin * (results[1] - results[0])
print(f"\ngross gain from the offer: ${gain:.0f} per customer; cost: ${offer_cost:.0f}; net gain: ${gain - offer_cost:.0f} per customer")
```
<!--output-->
```text
offer = 0: discounted lifetime over 5 years = 2.23 years;  customer value = $220
offer = 1: discounted lifetime over 5 years = 2.65 years;  customer value = $262

gross gain from the offer: $42 per customer; cost: $10; net gain: $32 per customer
```

Is the net gain really positive, or could the luck of the sample explain it? The **bootstrap** gives an answer: we resample the customers, we recompute the survival curves and the gain (the annual margin itself stays fixed), and we look at the spread of the net gain.

```python
def net_gain(df):
    d = {}
    for name, g in df.groupby("welcome_offer"):
        t, s = kaplan_meier(g["tenure_months"], g["churn"])
        d[name] = discounted_lifetime(t, s)
    return annual_margin * (d[1] - d[0]) - offer_cost

rng = np.random.default_rng(99)
sim = np.array([net_gain(customers.sample(len(customers), replace=True, random_state=int(s))) for s in rng.integers(0, 2**31 - 1, 200)])
gain_low, gain_high = np.percentile(sim, [2.5, 97.5])
print(f"net gain per customer: ${net_gain(customers):.0f}   bootstrap 95% CI (200 resamples): [{gain_low:.0f}, {gain_high:.0f}]")
print(f"share of the resamples in which the offer pays for itself: {np.mean(sim > 0):.2f}")
```
<!--output-->
```text
net gain per customer: $32   bootstrap 95% CI (200 resamples): [18, 44]
share of the resamples in which the offer pays for itself: 1.00
```

### P.8 The report for the owner, and what had been programmed

As in the project of Volume I, the report is **generated** from the results already computed, without a single number copied by hand.

```python
def fmt(x, d=0):
    return f"{x:,.{d}f}"

t_2025 = sales.loc["2025", "revenue"].sum()
report = f"""2026 PLAN: THE SHOP
{"=" * 60}

1. Sales in 2026
   - Forecast revenue: ${fmt(total_2026)} (2025: ${fmt(t_2025)}, that is {100 * (total_2026 / t_2025 - 1):+.1f}%).
   - Strongest month: December (${fmt(outlook['forecast'].iloc[-1])}); weakest: {outlook['forecast'].idxmin()}.
   - Expected accuracy: an average error of about {mape(sales['revenue'][test], np.exp(fits[best].get_forecast(24, exog=X[test]).predicted_mean)):.0f}% month by month in the backtest.

2. The welcome offer
   - It raises the probability of buying again by {100 * ame:.0f} points (95% interval: {100 * ame_low:.0f} to {100 * ame_high:.0f} points).
   - It reduces the risk of leaving by about {100 * (1 - np.exp(cox.params[0])):.0f}%.
   - It does not change a customer's annual spend.

3. Value of a customer (5-year horizon, discounted at 8%)
   - Mean annual spend: ${fmt(annual_spend)} (assumed margin of 40%).
   - Customers of the Shop channel are more profitable than those of the Social channel.
   - Net gain from the offer: ${fmt(net_gain(customers))} per customer (95% interval: ${fmt(gain_low)} to ${fmt(gain_high)}).

Assumptions and limits: annual spend assumed constant as long as the customer stays; gross margin of 40%;
offer cost of $10; no new shutdown in 2026; data from a single shop.
"""
print(report)
```
<!--output-->
```text
2026 PLAN: THE SHOP
============================================================

1. Sales in 2026
   - Forecast revenue: $32,029 (2025: $27,630, that is +15.9%).
   - Strongest month: December ($4,599); weakest: 2026-01.
   - Expected accuracy: an average error of about 7% month by month in the backtest.

2. The welcome offer
   - It raises the probability of buying again by 12 points (95% interval: 8 to 16 points).
   - It reduces the risk of leaving by about 33%.
   - It does not change a customer's annual spend.

3. Value of a customer (5-year horizon, discounted at 8%)
   - Mean annual spend: $247 (assumed margin of 40%).
   - Customers of the Shop channel are more profitable than those of the Social channel.
   - Net gain from the offer: $32 per customer (95% interval: $18 to $44).

Assumptions and limits: annual spend assumed constant as long as the customer stays; gross margin of 40%;
offer cost of $10; no new shutdown in 2026; data from a single shop.
```

> 🛠️ **Reread this report as if you were the owner**: no technical word should bother her. The technical appendix is the rest of this project.

#### What had been programmed

Since the data are simulated, we can now compare what our models **recovered** with what the generator contained (script `build/shop_data2.py`):

| Quantity | Programmed value | Estimated here |
|---|---|---|
| Effect of the offer on the logit of repurchase | +0.55 | see P.4 (≈ +0.49, compatible interval) |
| Effect of the Social channel on the logit of repurchase (ref. Shop) | −0.30 | see P.4 (≈ −0.46, compatible interval) |
| Effect of the offer on spend (log) | 0 | see P.5 (≈ −0.01) |
| Weibull shape of the tenure | 1.35 | not estimated here (chapter 5, section 5.4) |
| Trend of the series (log, per month) | +0.0075 | consistent with the growth from 2016 to 2025 |

> 💡 **Why are the estimates not exactly the programmed values?** Two reasons, which hold well beyond this project. First, **sampling variation**: the confidence intervals of P.4 contain the programmed values (for example, the one for the effect of Social contains −0.30), which is exactly what the theory promises. Then, **unobserved variability**: the generator makes repurchase depend on two latent "tastes" (products and service, those that the factor analysis of chapter 3 reveals) that our model does not contain. Omitting variables that influence the response **attenuates** the coefficients of a logistic regression, even if these variables have nothing to do with the offer: the estimated effect of the offer (+0.49) is slightly below the programmed +0.55. This phenomenon, the *non-collapsibility* of the odds ratio (chapter 2, section 2.2), does not exist in linear regression. In real life, you never have the programmed value to compare with: you have to know the trap.

### P.9 A detour through real data

The models above were tested on simulated data. One last check: do these methods work on **real data**? Two datasets ship with the libraries, so they are available offline: the concentration of CO₂ in the atmosphere measured at Mauna Loa (Hawaii), and a study of reoffending among released prisoners (the "Rossi" dataset, a classic of survival analysis).

```python
co2 = sm.datasets.co2.load_pandas().data["co2"].resample("MS").mean().interpolate()
yc = np.log(co2)
m = sm.tsa.SARIMAX(yc[:"1999-12"], order=(1, 1, 1), seasonal_order=(0, 1, 1, 12)).fit(disp=False)
f = np.exp(m.get_forecast(len(yc["2000-01":])).predicted_mean)
actual = co2["2000-01":]
print(f"CO2: {len(co2)} months ({co2.index[0]:%Y-%m} to {co2.index[-1]:%Y-%m}), out-of-sample forecast of {len(actual)} months")
print(f"mean percentage error: {mape(actual.values, f.values):.2f}%")
print(f"seasonal naive: {mape(actual.values, np.tile(co2['1999'].values, 2)):.2f}%")
```
<!--output-->
```text
CO2: 526 months (1958-03 to 2001-12), out-of-sample forecast of 24 months
mean percentage error: 0.13%
seasonal naive: 0.51%
```

Same method, same code as in P.3: a seasonal SARIMA (1,1,1)(0,1,1)₁₂ on the log series, trained on the data up to 1999 and evaluated on what follows.

The Rossi dataset: 432 released prisoners were followed for one year; the event is a new arrest (`arrest`), the durations are in weeks (`week`), censored at 52 weeks for those who were not arrested again.

```python
from lifelines.datasets import load_rossi
rossi = load_rossi()
X_r = rossi[["fin", "age", "race", "wexp", "mar", "paro", "prio"]].astype(float)
cox_r = PHReg(rossi["week"], X_r, status=rossi["arrest"]).fit()
res_r = pd.DataFrame({"hazard_ratio": np.exp(cox_r.params), "p": cox_r.pvalues}, index=X_r.columns).round(3)
print(f"{len(rossi)} released prisoners, {int(rossi['arrest'].sum())} new arrests observed ({100 * (1 - rossi['arrest'].mean()):.0f}% censored)")
print(res_r.to_string())
```
<!--output-->
```text
432 released prisoners, 114 new arrests observed (74% censored)
      hazard_ratio      p
fin          0.685  0.048
age          0.944  0.009
race         1.369  0.308
wexp         0.860  0.476
mar          0.649  0.257
paro         0.919  0.664
prio         1.095  0.001
```

The hazard ratios are read as in P.6: financial aid (`fin`) is associated with a hazard of a new arrest about 31% lower (hazard ratio of 0.685, p = 0.048, at the edge of significance), each extra year of age with a hazard 5.6% lower, and each prior conviction (`prio`) with a hazard about 9.5% higher.

> ⚠️ **Read with caution.** In this study, only the financial aid (`fin`) was assigned **at random**; the other variables (age, prior record, marriage…) are merely observed. So only the effect of the aid can be read causally; the other coefficients describe associations. This example is here to show that the code seen in this volume works as it is on real data, not to draw conclusions about criminal justice policy.

### P.10 Limits, and what comes next

- **One shop, one simulated dataset.** Real life has forgotten variables, data entry errors, and phenomena that we did not program.
- **Strong assumptions in the customer value**: spend constant over time, margin rate (40%) and discount rate (8%) fixed, cost of the offer (\$10) known. Whether the offer pays for itself depends on these choices: a serious study would vary these assumptions (sensitivity analysis).
- **The forecast is conditional.** It assumes that the future resembles the past, including for the exogenous variables that we had to set (`promo`, `covid`).
- **Predicting is not explaining.** The modest AUC of P.4 is a reminder: a model can estimate an average effect correctly without predicting each case well.

> ✅ **Key takeaways.** A complete modeling study goes through these steps: *check → look → model → validate the model out of sample → quantify the uncertainty → turn it into a decision → acknowledge the limits*. Volume III, devoted to machine learning, takes up this cycle with other, more flexible models, for **prediction**, and with the same demand: to know by how much we are wrong.

## Self-assessment

**How to use it.** Answer out loud or in writing **before** reading the solution, in one or two sentences. The sections of the book to reread are given in the answers. Thirty correct answers out of the first thirty-six are the sign of a volume well learned.

### Linear regression (chapter 1)

1. What are the normal equations, and what does the least squares solution represent geometrically?
2. In a regression of $\ln(\text{order value})$ on the channel, the coefficient of "Shop" (relative to "Social") is $0.22$. By what percentage is the order value higher in the shop?
3. What is the difference between a confidence interval for the **mean response** and a **prediction** interval? Which one is wider, and why?
4. Two explanatory variables have a correlation of $0.95$. What is the variance inflation factor (VIF) of each one, and what does it mean?
5. Why should you not choose the model with the largest $R^2$?
6. Which of Ridge and Lasso can set coefficients exactly to zero, and why?

### Generalized linear models (chapter 2)

7. What are the three ingredients of a GLM?
8. A logistic regression gives a coefficient of $0.49$ for the welcome offer. The repurchase rate without the offer is $44.8\%$. What is the rate with the offer, according to the model?
9. What is overdispersion in a count, and what should you do about it?
10. Why is a Gamma regression with a log link suited to positive amounts?
11. What does the deviance measure, and how do we compare two nested models?
12. Your annual spend data contain 13% of exact zeros and a skewed positive part. Name two suitable models.

### Multivariate analysis (chapter 3)

13. The eigenvalues of the correlation matrix of four variables are $2.4$, $1$, $0.4$ and $0.2$. What share of the variance does the first component summarize?
14. When should you standardize the variables before a PCA?
15. What is the difference in nature between PCA and factor analysis?
16. How do you choose the number of components or factors?
17. What does the k-means algorithm minimize, and why do we run it several times?
18. Why is a high silhouette not enough to prove that there are clusters?

### Time series (chapter 4)

19. What is a weakly stationary series?
20. What does the ACF of an AR(1) with $\varphi=0.8$ look like? What is its value at lag 3?
21. In an augmented Dickey-Fuller test, what is the null hypothesis, and what do we conclude from a p-value of $0.40$?
22. Why can we not use the AIC to compare a differenced model with one that is not?
23. What is a *rolling-origin* backtest, and why do we always compare with a naive benchmark?
24. The Ljung-Box statistic of the residuals of a SARIMA model gives $p=0.002$. What should you do?

### Survival analysis (chapter 5)

25. Why is the mean duration computed only on the customers who left biased?
26. A customer leaves at a constant rate of $0.05$ per month. What is the median length of the relationship?
27. Five customers have the observed durations $2,\ 3^+,\ 5,\ 7,\ 8^+$ months ($^+$: censored). Compute the Kaplan-Meier estimator by hand at 2, 5 and 7 months.
28. A hazard ratio of $0.67$ for the welcome offer: what does it mean, and what assumption does the Cox model make?
29. What is the null hypothesis of the log-rank test?
30. Why does "$1-$ Kaplan-Meier" overestimate the incidence of a cause when there are competing risks?

### Bayesian statistics and simulation (chapter 6)

31. A Beta(1, 1) prior, then 12 repurchases among 20 customers: what is the posterior distribution, and its mean?
32. What is the difference between a 95% credible interval and a 95% confidence interval?
33. A simulation has a standard deviation of $0.5$: how many Monte Carlo draws are needed for the standard error of the mean to be $0.001$?
34. In Metropolis-Hastings, with a symmetric proposal, what is the probability of accepting a candidate $x'$ from $x$? Why is the normalizing constant of the target distribution not needed?
35. Four MCMC chains give an $\hat R$ of $1.4$. What should you do?
36. What is a posterior predictive check?

### Optional chapters (7, 8, 9)

37. Should you adjust for a common cause? For a common effect (a collider)? Why?
38. Why does randomization allow a causal reading of the difference in means?
39. An instrumental variable (a reminder sent at random) raises the mean spend by \$3 and the probability of opening the email by $0.6$. What is the Wald estimator?
40. Three groups of 10 observations: $SS_{\text{between}}=24$ and $SS_{\text{within}}=60$. What is the $F$ statistic of the ANOVA?
41. How many runs does a full factorial design with three factors at two levels need, and what do we compute for the main effect of a factor?
42. A Moran's I of $+0.4$ with $n=50$: what does it indicate, and what is its expected value under spatial independence?

## Solutions to the questions

### Checking the numerical answers

For the numerical questions, let us **compute** rather than trust our memory.

**Chapters 1 and 2:**

```python
import numpy as np
from scipy import stats

# Q2: coefficient of a model on the log scale
print(f"Q2  exp(0.22) - 1 = {100 * (np.exp(0.22) - 1):.1f}%")

# Q4: VIF for two variables with a correlation of 0.95
r = 0.95
print(f"Q4  VIF = 1 / (1 - r^2) = {1 / (1 - r**2):.2f}")

# Q8: odds ratio -> probability
p0, coef = 0.448, 0.49
odds = p0 / (1 - p0) * np.exp(coef)
print(f"Q8  odds ratio = {np.exp(coef):.3f}; probability with the offer = {odds / (1 + odds):.3f}")
```
<!--output-->
```text
Q2  exp(0.22) - 1 = 24.6%
Q4  VIF = 1 / (1 - r^2) = 10.26
Q8  odds ratio = 1.632; probability with the offer = 0.570
```

**Chapters 3 and 4:**

```python
# Q13: share of variance of the first component (correlation matrix: sum of the eigenvalues = number of variables)
ev = np.array([2.4, 1.0, 0.4, 0.2])
print(f"Q13 {ev[0] / ev.sum():.0%} of the variance")

# Q20: ACF of the AR(1)
print("Q20 ACF at lags 1, 2, 3:", [round(0.8**k, 3) for k in (1, 2, 3)])
```
<!--output-->
```text
Q13 60% of the variance
Q20 ACF at lags 1, 2, 3: [0.8, 0.64, 0.512]
```

**Chapter 5:**

```python
# Q26: median of an exponential duration
print(f"Q26 ln(2) / 0.05 = {np.log(2) / 0.05:.2f} months")

# Q27: Kaplan-Meier by hand
durations = np.array([2, 3, 5, 7, 8]); events = np.array([1, 0, 1, 1, 0])
S = 1.0
for t in sorted(durations[events == 1]):
    at_risk = np.sum(durations >= t)
    S *= 1 - 1 / at_risk
    print(f"Q27 t = {t}: {at_risk} at risk, S = {S:.4f}")
```
<!--output-->
```text
Q26 ln(2) / 0.05 = 13.86 months
Q27 t = 2: 5 at risk, S = 0.8000
Q27 t = 5: 3 at risk, S = 0.5333
Q27 t = 7: 2 at risk, S = 0.2667
```

**Chapters 6 to 9:**

```python
# Q31: beta-binomial
a, b = 1 + 12, 1 + 8
print(f"Q31 posterior Beta({a}, {b}), mean = {a / (a + b):.3f}, 95% credible interval = [{stats.beta.ppf(0.025, a, b):.3f}, {stats.beta.ppf(0.975, a, b):.3f}]")

# Q33: size of the simulation
print(f"Q33 n = (0.5 / 0.001)^2 = {(0.5 / 0.001) ** 2:,.0f}")

# Q39: Wald
print(f"Q39 3 / 0.6 = ${3 / 0.6:.1f}")

# Q40: F of the ANOVA
k, n = 3, 30
F = (24 / (k - 1)) / (60 / (n - k))
print(f"Q40 F = {F:.2f}, p = {stats.f.sf(F, k - 1, n - k):.4f}")

# Q42: expected value of Moran's I
print(f"Q42 E[I] = -1/(n-1) = {-1 / 49:.4f}")
```
<!--output-->
```text
Q31 posterior Beta(13, 9), mean = 0.591, 95% credible interval = [0.384, 0.782]
Q33 n = (0.5 / 0.001)^2 = 250,000
Q39 3 / 0.6 = $5.0
Q40 F = 5.40, p = 0.0106
Q42 E[I] = -1/(n-1) = -0.0204
```

### Answers

**1.** The **normal equations** $\mathbf X^\top\mathbf X\,\boldsymbol\beta=\mathbf X^\top\mathbf y$ say that the residual is **orthogonal** to all the columns of $\mathbf X$. Geometrically, $\mathbf X\hat{\boldsymbol\beta}$ is the **orthogonal projection** of $\mathbf y$ onto the subspace spanned by the columns of $\mathbf X$. (1.1)

**2.** $e^{0.22}-1\approx 24.6\%$: in the shop, the order value is about **a quarter higher**, all else being equal. In a model on the log scale, a coefficient $\beta$ is read as a **multiplicative** effect $e^\beta$, not as a difference in dollars. (1.1)

**3.** The interval for the **mean response** brackets the mean value of $y$ for given values of $x$; the **prediction** interval brackets a single **new observation**. The second is wider: it adds the variance of the individual noise $\sigma^2$ to the uncertainty about the mean. (1.2)

**4.** $\text{VIF}=1/(1-r^2)\approx10.26$: the variance of the coefficient is multiplied by more than ten because of the collinearity. Each coefficient is hard to interpret on its own, even if the predictions remain correct. (1.3)

**5.** $R^2$ **never goes down** when we add variables, even pure noise: it rewards overfitting. We choose with the AIC, the BIC, the adjusted $R^2$ or, better, a **cross-validation** on data not used for the fit. (1.4)

**6.** The **Lasso** ($\ell_1$ penalty), because the geometry of the constraint $\sum|\beta_j|\le t$ has **corners** on the axes: the solution often lands on them. Ridge ($\ell_2$ penalty, spherical constraint) shrinks all the coefficients without ever setting them exactly to zero. (1.5)

**7.** A **distribution** from the exponential family for the response, a **linear predictor** $\eta=\mathbf x^\top\boldsymbol\beta$, and a **link function** $g$ that connects the mean to the predictor: $g(\mu)=\eta$. (2.1)

**8.** About **57%**: the odds without the offer are $0.448/0.552\approx0.81$, multiplied by $e^{0.49}\approx1.63$, then converted back into a probability. The odds ratio of $1.63$ is **not** a ratio of probabilities: odds multiplied by $1.63$ do not multiply the probability by $1.63$. (2.2)

**9.** There is **overdispersion** when the observed variance exceeds the mean, whereas the Poisson distribution imposes variance = mean. The standard errors are then too optimistic. We move to a **negative binomial** distribution, or to a Poisson with robust standard errors (quasi-likelihood). (2.3)

**10.** Amounts are **strictly positive** and their variability **grows with the level** (standard deviation proportional to the mean), which is what the Gamma distribution does ($\operatorname{Var}=\phi\mu^2$). The log link guarantees positive means and gives **multiplicative** effects. (2.3)

**11.** The **deviance** is $2\phi(\ell_{\text{saturated}}-\ell_{\text{model}})$: the gap in log-likelihood to the perfect model ($\phi=1$ for Bernoulli and Poisson). For two **nested** models, and if $\phi=1$, the difference in deviance approximately follows a $\chi^2$ distribution whose degrees of freedom equal the number of extra parameters (likelihood ratio test). (2.4)

**12.** A **Tweedie** model (with $1<p<2$), which combines a mass at zero and a continuous positive part; or a **two-part model** (logistic for "zero spend or not", then Gamma on the positive spends). (2.6)

**13.** $2.4/4=60\%$ (the eigenvalues of a correlation matrix add up to the number of variables). (3.1)

**14.** When the variables have **different units or scales** (dollars, ages, ratings): without standardization, the variable with the largest variance dominates the PCA. With variables of the same nature and on the same scale, we can work on the covariance matrix. (3.1)

**15.** PCA **summarizes**: it looks for the combinations of variables with maximum variance, without a model. Factor analysis **models**: it assumes that the correlations come from hidden factors, with a share of noise specific to each variable ($\Sigma=\Lambda\Lambda^\top+\Psi$). (3.2)

**16.** The scree plot of the eigenvalues (the elbow), Kaiser's criterion (eigenvalues $>1$, to be handled with caution), and above all **parallel analysis** (comparison with data that have no structure), together with interpretability. In factor analysis, we also have a **goodness-of-fit test**. (3.1 and 3.2)

**17.** The **within-cluster sum of squares** (within-cluster inertia). The algorithm converges to a **local minimum** that depends on the initialization: we run it several times (with k-means++) and keep the best result. (3.3)

**18.** Because a cloud of points **without structure** but skewed can also get a high silhouette: a clustering method always returns clusters. We must compare with a reference that has no clusters and test the **stability** (resampling, adjusted Rand index). (3.3)

**19.** A series whose **expected value** is constant, whose **variance** is constant, and whose **autocovariance** depends only on the gap between the dates, not on the dates themselves. (4.1)

**20.** A **geometric** decay: $\rho(k)=\varphi^k$, that is $0.8$, $0.64$ and $0.512$ at lags 1, 2 and 3. (4.1 and 4.2)

**21.** The null hypothesis is the **presence of a unit root** (non-stationarity). A p-value of $0.40$ does not allow us to reject it: the series is compatible with a random walk; we difference it. ("Not rejecting" is not "proving".) (4.1)

**22.** Because the likelihood is about **different data**: the differenced series has fewer observations and another scale. The AIC can only be compared between models fitted **to the same series**. To decide between orders of differencing, we compare **out-of-sample forecasts**. (4.2 and 4.3)

**23.** We forecast from several **successive origins**: we fit on the past up to $t$, forecast $t+1,\dots,t+h$, move $t$ forward and start again, to measure errors on data never seen before. The **naive benchmark** (the last value, or the same season last year) sets the bar: a sophisticated model that does not beat it is useless. (4.3)

**24.** A p-value of $0.002$ signals **residual autocorrelation**: the model has left some signal behind. We add AR/MA or seasonal terms, handle a break or a shock that was not modeled, then run the diagnostics again. (4.2)

**25.** Because we only look at the customers who **left early**: the loyal customers, who are still here at the time of the analysis, are excluded, although they are the ones with the longest durations. The mean is therefore underestimated. (5.1)

**26.** For a constant hazard $\lambda$, $S(t)=e^{-\lambda t}$, and the median is $\ln 2/\lambda\approx13.86$ months. (5.1)

**27.** At 2 months, 5 customers at risk, 1 departure: $S=0.8$. At 5 months, 3 customers are still at risk (5, 7 and $8^+$), 1 departure: $S=0.8\times\tfrac23\approx0.5333$. At 7 months, 2 are still at risk, 1 departure: $S=0.5333\times\tfrac12\approx0.2667$. The customer censored at 3 months is no longer at risk afterwards, but **they did count** in the denominator until they left the study. (5.2)

**28.** The hazard of leaving of customers with the offer is **67% of that** of customers without the offer, at every moment, that is **33% lower**. The Cox model assumes **proportional hazards**: this ratio is the same at all times. We check it (log-log plot, Grambsch-Therneau test). (5.3)

**29.** That the **survival functions of the groups are equal** at all times. (5.2)

**30.** Because "$1-$ Kaplan-Meier" treats departures from the **other causes** as censoring, as if these customers could still leave from the cause under study. But they no longer can: the incidence is therefore overestimated. We use the **Aalen-Johansen** estimator of the cumulative incidence. (5.5)

**31.** $\text{Beta}(13,\,9)$: we add the successes to $a$ and the failures to $b$. The mean is $13/22\approx0.591$; the 95% credible interval is given by the code above. (6.1)

**32.** The **credible** interval says: "*given the data and the prior*, the parameter has a 95% chance of being in this interval". The **confidence** interval says: "the *method* brackets the true value in 95% of possible samples". The first is a probability about the parameter, the second a property of the procedure. (6.1)

**33.** $(0.5/0.001)^2=250{,}000$ draws: the error decreases as $1/\sqrt n$, so dividing it by ten takes a hundred times more draws. (6.2)

**34.** We accept with probability $\min\!\left(1,\ \pi(x')/\pi(x)\right)$. In the ratio $\pi(x')/\pi(x)$, **the normalizing constant cancels out**: it is unknown in general (it is the integral of the product likelihood × prior), but it appears in both the numerator and the denominator. (6.3)

**35.** An $\hat R$ of $1.4$ (well above $1.01$) shows that the chains **have not converged to the same distribution**. Do not use the results: run longer chains, review the parametrization, the step of the proposal, the starting values, or the model itself (multimodality). (6.4)

**36.** We **simulate datasets** from the fitted model (drawing the parameters from their posterior distribution), and look at whether the observed data resemble these replicates on a well-chosen statistic (variance, number of zeros, maximum). If the real data fall outside the distribution of the replicates, the model fails to reproduce an important feature. (6.4)

**37.** For a **common cause** (a confounder): yes, we adjust, to block the confounding path. For a **common effect** (a collider): **no**, because conditioning on a common effect **opens** an artificial path between its two causes and creates an association that does not exist. (7.1)

**38.** Because, with assignment at random, the groups are **comparable on average in every respect**, including what we do not observe. The difference in means then measures only the effect of the treatment: the **selection bias** is zero in expectation. (7.1)

**39.** $3/0.6=5$ dollars: the effect of the reminder on spend (reduced form) divided by its effect on opening the email (first stage). It is the average effect **for the "compliers"**, that is, those whose behavior changes because of the reminder. (7.4)

**40.** $F=\dfrac{24/2}{60/27}=5.40$, with 2 and 27 degrees of freedom; the p-value is given by the code. (8.2)

**41.** $2^3=8$ runs. The main effect of a factor is the **difference between the mean response at the high level and the mean response at the low level**, each computed over the 4 runs at that level. (8.3)

**42.** A **positive** value indicates **positive spatial autocorrelation**: neighboring zones resemble each other more than chance would have it. Its expected value under independence is $-1/(n-1)=-1/49\approx-0.0204$. We then test the gap with **permutations**. (9.2)

### Your self-assessment grid

For each line: **I can explain it** / **I can do it** / **to review**.

| Skill | Where to work on it again |
|---|---|
| Write a linear model, estimate it and prove its properties | 1.1 |
| Interpret the coefficients (indicator variables, logarithms) | 1.1 |
| Test, compute confidence and prediction intervals | 1.2 |
| Diagnose a model (residuals, leverage, collinearity) | 1.3 |
| Choose a model without cheating | 1.4 |
| Regularize, resist outliers, model groups | 1.5, 1.6, 1.7 |
| Choose the distribution and the link of a GLM, estimate and check | 2.1 to 2.4 |
| Make an effect more flexible, model excess zeros | 2.5, 2.6 |
| Reduce the dimension (PCA, factor analysis) | 3.1, 3.2 |
| Cluster without labels and check that there are clusters | 3.3 |
| Diagnose stationarity, read an ACF | 4.1 |
| Fit a SARIMA model and evaluate forecasts | 4.2, 4.3 |
| Handle censored durations (Kaplan-Meier, Cox) | 5.1, 5.2, 5.3 |
| Fit parametric duration models | 5.4 |
| Reason the Bayesian way, choose a prior | 6.1 |
| Simulate (Monte Carlo, MCMC) and diagnose | 6.2, 6.3, 6.4 |
| Frame a causal question and choose a method | 7.1 to 7.4 |
| Design an experiment, analyze a design | 8.1 to 8.4 |
| Measure spatial autocorrelation, kriging | 9.2, 9.3 |
| Carry out a modeling study from start to finish | Volume project |
