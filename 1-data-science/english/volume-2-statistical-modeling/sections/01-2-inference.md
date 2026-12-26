## 1.2 Inference on the coefficients

> 💡 **Intuition.** The coefficients of `m2` (−0.34 for Social, +0.009 per year of age…) are computed from **one** sample of 1,740 customers. With another sample, we would have obtained other values. The question of inference is: *by how much could these figures move?* and therefore *what can we say about the true value?* This is exactly the spirit of chapter 3 of volume I (confidence intervals, tests), now applied to each coefficient of a model.

We start from the same data as in 1.1: the 1,740 active customers, and the models `m1` (age), `m2` (age and channel) and `m3` (with interaction), already fitted.

```python hide
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, AQUA, INK, MUTED = "#2a78d6", "#eb6834", "#1baf7a", "#0b0b0b", "#898781"
STYLE = {"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e1e0d9",
         "grid.linewidth": 0.6, "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb",
         "savefig.facecolor": "#fcfcfb", "font.size": 10, "axes.edgecolor": "#c3c2b7"}
plt.rcParams.update(STYLE)

customers = pd.read_csv("data/customers.csv")
df = customers[customers["orders_per_year"] > 0].copy()
df["channel"] = pd.Categorical(df["acquisition_channel"], categories=["Shop", "Website", "Social"])
df["a"] = df["age"] - 36
df["log_order"] = np.log(df["average_order"])

m1 = smf.ols("log_order ~ a", data=df).fit()
m2 = smf.ols("log_order ~ a + C(channel)", data=df).fit()
m3 = smf.ols("log_order ~ a * C(channel)", data=df).fit()
print(len(df), "customers | n - p for m2 =", int(m2.df_resid))
```
<!--output-->
```text
1740 customers | n - p for m2 = 1736
```

### 1.2.1 The distribution of the estimators under normality

In 1.1.5, we established the expected value and the variance of $\hat{\boldsymbol\beta}$. To build exact tests and intervals, we need its whole **distribution**: this is the role of assumption H5 (normal errors).

> 📐 **Theorem 3.** Under H1 to H5:
> 1. $\hat{\boldsymbol\beta}\sim\mathcal N\big(\boldsymbol\beta,\ \sigma^2(\mathbf X^\top\mathbf X)^{-1}\big)$;
> 2. $\dfrac{(n-p)\,s^2}{\sigma^2}=\dfrac{\text{RSS}}{\sigma^2}\sim\chi^2_{n-p}$;
> 3. $\hat{\boldsymbol\beta}$ and $s^2$ are **independent**.
>
> *Proof.* (1) We saw that $\hat{\boldsymbol\beta}=\boldsymbol\beta+\mathbf A\boldsymbol\varepsilon$ with $\mathbf A=(\mathbf X^\top\mathbf X)^{-1}\mathbf X^\top$: it is a linear transformation of a Gaussian vector, hence a Gaussian vector, with expected value $\boldsymbol\beta$ and variance $\sigma^2\mathbf A\mathbf A^\top=\sigma^2(\mathbf X^\top\mathbf X)^{-1}$.
> (3) The residual is $\hat{\boldsymbol\varepsilon}=(\mathbf I-\mathbf H)\boldsymbol\varepsilon$. The pair $(\hat{\boldsymbol\beta},\hat{\boldsymbol\varepsilon})$ is Gaussian (a linear transformation of $\boldsymbol\varepsilon$), and its cross-covariance is $\operatorname{Cov}(\mathbf A\boldsymbol\varepsilon,(\mathbf I-\mathbf H)\boldsymbol\varepsilon)=\sigma^2\mathbf A(\mathbf I-\mathbf H)^\top=\sigma^2(\mathbf X^\top\mathbf X)^{-1}\mathbf X^\top(\mathbf I-\mathbf H)=\mathbf 0$, because $\mathbf X^\top(\mathbf I-\mathbf H)=\mathbf 0$ (1.1.4). For **jointly** Gaussian vectors, zero covariance ⇔ independence. Since $s^2$ depends only on $\hat{\boldsymbol\varepsilon}$, we get (3).
> (2) $\text{RSS}/\sigma^2=(\boldsymbol\varepsilon/\sigma)^\top(\mathbf I-\mathbf H)(\boldsymbol\varepsilon/\sigma)$, where $\boldsymbol\varepsilon/\sigma\sim\mathcal N(\mathbf 0,\mathbf I_n)$ and $\mathbf I-\mathbf H$ is an orthogonal projection of rank $n-p$. In an orthonormal basis adapted to the projection, this is the sum of the squares of $n-p$ independent $\mathcal N(0,1)$ variables: a $\chi^2_{n-p}$ distribution (Cochran's theorem). $\square$

For one coefficient $\beta_j$, formula (1) gives $\hat\beta_j\sim\mathcal N(\beta_j,\ \sigma^2c_{jj})$, where $c_{jj}$ is the $j$-th diagonal element of $(\mathbf X^\top\mathbf X)^{-1}$. Since $\sigma$ is unknown, we replace it with $s$: the **standard error** of $\hat\beta_j$ is $\operatorname{se}(\hat\beta_j)=s\sqrt{c_{jj}}$. And the ratio of a standard normal variable to the square root of an independent $\chi^2$ divided by its degrees of freedom follows a Student distribution (volume I, section 3.3.3):

$$\boxed{\;T_j=\frac{\hat\beta_j-\beta_j}{\operatorname{se}(\hat\beta_j)}\;\sim\;t_{n-p}\;}$$

Rebuilding the `statsmodels` table for `m2` by hand, column by column, is an excellent exercise (workbook, application 1.3). With $s=0.3705$ and the Student quantile $t_{1736,\,0.975}=1.961$ (almost 1.96: $n-p=1{,}736$ is large), we get exactly the software's table:

```python hide-code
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

Each column now has a clear origin: the standard error comes from $s\sqrt{c_{jj}}$; the $t$ statistic is the ratio coefficient / standard error; the p-value is the probability that a Student variable with $n-p$ degrees of freedom exceeds $|t|$ in absolute value; and the confidence interval is $\hat\beta_j\pm t_{n-p,\,0.975}\operatorname{se}(\hat\beta_j)$ (the construction of volume I, section 3.3.3, applied to each coefficient).

### 1.2.2 Testing a coefficient, reading an interval

The **Student test** of a coefficient tests $H_0:\beta_j=0$ against $H_1:\beta_j\neq0$: "once the other variables are taken into account, does this variable add any information?" The statistic is $t_j=\hat\beta_j/\operatorname{se}(\hat\beta_j)$, and we reject $H_0$ at the 5% level if $|t_j|>t_{n-p,\,0.975}\approx1.96$.

In the table above, the three coefficients for channel and age have $|t|$ values far above 1.96 (the smallest, for the Website, is about 7), so the p-values are tiny. They are displayed as `0.000` in the `statsmodels` table (which means "less than 0.0005", not "exactly zero"), and as `0.0` in our table rounded to four decimals.

> ⚠️ **Reminders from volume I, applied here.** (1) A p-value is **not** the probability that $H_0$ is true (3.5.2). (2) "Significant" does not mean "important" (3.5.3): with 1,740 customers, even a very small effect would be detected. So always read **the estimate and its interval**, not just the test. (3) If you test many coefficients, beware of false positives (3.5.5): we will come back to this in 1.4.

The **confidence interval** is far more informative than the p-value. For Social, the interval on the log order value is about $[-0.381,\ -0.293]$. Taking the exponential (an increasing function preserves the bounds), we get a **range for the multiplicative effect**: for the Website, −14.5% (95% interval: −18.3% to −10.6%); for Social, −28.6% (−31.7% to −25.4%); and for ten more years of age, +9.6% (+7.8% to +11.4%).

```python hide
ci = m2.conf_int()
for name in ["C(channel)[T.Website]", "C(channel)[T.Social]"]:
    lo, hi = ci.loc[name]
    print(f"{name:24s} effect on order value: {100*(np.exp(m2.params[name])-1):+.1f}%   95% CI: [{100*(np.exp(lo)-1):+.1f}%, {100*(np.exp(hi)-1):+.1f}%]")
lo, hi = ci.loc["a"]
print(f"{'a (10 more years)':24s} effect on order value: {100*(np.exp(10*m2.params['a'])-1):+.1f}%   95% CI: [{100*(np.exp(10*lo)-1):+.1f}%, {100*(np.exp(10*hi)-1):+.1f}%]")
```
<!--output-->
```text
C(channel)[T.Website]    effect on order value: -14.5%   95% CI: [-18.3%, -10.6%]
C(channel)[T.Social]     effect on order value: -28.6%   95% CI: [-31.7%, -25.4%]
a (10 more years)        effect on order value: +9.6%   95% CI: [+7.8%, +11.4%]
```

So the honest sentence to pass on to the owner is: "*at equal age, a customer who came through Social spends about 29% less per order than a shop customer; with 95% confidence, the true difference lies between 25% and 32% less*". And for age: "*ten more years are associated with an order value 8 to 11% higher*".

**A test can also bear on a combination of coefficients.** For example: "do the Website and Social have the same order value (at equal age)?" The hypothesis is $H_0:\beta_{\text{Website}}-\beta_{\text{Social}}=0$, that is $H_0:\mathbf c^\top\boldsymbol\beta=0$ with $\mathbf c=(0,1,-1,0)^\top$. The variance of $\mathbf c^\top\hat{\boldsymbol\beta}$ is $\sigma^2\mathbf c^\top(\mathbf X^\top\mathbf X)^{-1}\mathbf c$: the covariances between coefficients **matter** (reading the two standard errors in the table is not enough). Here, the estimated difference is 0.180 (standard error 0.021), so $t\approx8.7$: at equal age, Website customers spend significantly more than Social customers.

```python hide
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

### 1.2.3 The $F$ test: testing several coefficients at once

How can we test whether the **channel** matters, when it appears as *two* coefficients (`Website` and `Social`)? Two separate $t$ tests do not answer the question (and they multiply the risk of a false positive). We use an **$F$ test for nested models**: we compare the full model $M_1$ (with $p_1$ parameters) with the reduced model $M_0$ (with $p_0<p_1$ parameters, obtained by imposing $q=p_1-p_0$ constraints, for example "both channel coefficients are zero").

> 📐 **Fisher's statistic.** Let $\text{RSS}_0$ and $\text{RSS}_1$ be the residual sums of squares of the two models (the reduced model never fits better: $\text{RSS}_0\ge\text{RSS}_1$). Then
> $$F=\frac{(\text{RSS}_0-\text{RSS}_1)/q}{\text{RSS}_1/(n-p_1)}\ \sim\ F_{q,\;n-p_1}\quad\text{under }H_0 .$$
> *Why this distribution?* Let $\mathbf H_0$ and $\mathbf H_1$ be the hat matrices of the two models (the image of $\mathbf H_0$ is contained in that of $\mathbf H_1$). Under $H_0$, the true mean $\mathbf X\boldsymbol\beta$ belongs to the small subspace, so $\text{RSS}_0-\text{RSS}_1=\boldsymbol\varepsilon^\top(\mathbf H_1-\mathbf H_0)\boldsymbol\varepsilon$ and $\text{RSS}_1=\boldsymbol\varepsilon^\top(\mathbf I-\mathbf H_1)\boldsymbol\varepsilon$. The matrices $\mathbf H_1-\mathbf H_0$ and $\mathbf I-\mathbf H_1$ are projections orthogonal to each other, of ranks $q$ and $n-p_1$: by Cochran's theorem, these are two **independent** variables with distributions $\sigma^2\chi^2_q$ and $\sigma^2\chi^2_{n-p_1}$. Their ratio, once each is divided by its degrees of freedom, follows a Fisher distribution by definition. $\square$
>
> The intuition is crystal clear: the numerator measures **how much the fit gets worse** (per constraint) when the variables are removed; the denominator is the noise scale of the full model. If removing the variables makes things no worse than noise would, $F$ is close to 1.

```python hide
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

We find $\text{RSS}_0=269.94$, $\text{RSS}_1=238.30$ and $q=2$, so $F\approx115.3$ (a p-value of the order of $10^{-47}$): the calculation by hand agrees with the `anova_lm` function of `statsmodels`. Taken as a whole, the channel is therefore **highly significant**.

The same tool answers other questions:

- **The overall test** of the results table (`F-statistic` in `summary()`) compares the full model with the model reduced to the **constant alone**: "is at least one explanatory variable useful?"
- **The age × channel interaction** (1.1.9): `m3` against `m2`, with $q=2$ constraints ("both slope differences are zero").
- **A special case**: when $q=1$, $F=t^2$ (the $F$ test of a single coefficient is the square of the $t$ test).

```python hide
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

For the interaction, $F\approx0.11$ and the p-value is 0.90: nothing suggests that the effect of age differs from one channel to another, and the simpler model `m2` is enough. The other two checks work out as expected: for $q=1$, the square of the $t$ statistic for age (117.98) is exactly the $F$ for removing it, and the overall test of `m2` gives $F\approx114.9$.

> 🧪 **What happens if the errors are not normal?** For a large sample, the central limit theorem (volume I, section 2.4.3) ensures that $\hat{\boldsymbol\beta}$ is approximately normal even if the errors are not, so the $t$ and $F$ tests remain *approximately* valid (with their asymptotic distributions). For a small sample with very skewed errors, it is better to use the **bootstrap** (see below).

### 1.2.4 Confidence interval and prediction interval

Two very different questions hide behind the word "predict":

1. **What is the mean order value** of 25-year-old Social customers? Here we estimate an **expected value** $\mathbf x_0^\top\boldsymbol\beta$: we want a **confidence interval for the mean**.
2. **What will the order value be** for *one* new 25-year-old Social customer? Here we forecast an **observation** $y_0=\mathbf x_0^\top\boldsymbol\beta+\varepsilon_0$: we want a **prediction interval**, which is wider, because we must add the individual noise $\varepsilon_0$.

> 📐 **The two formulas.** The predicted value is $\hat y_0=\mathbf x_0^\top\hat{\boldsymbol\beta}$, with variance $\sigma^2\,\mathbf x_0^\top(\mathbf X^\top\mathbf X)^{-1}\mathbf x_0$. Let $h_0=\mathbf x_0^\top(\mathbf X^\top\mathbf X)^{-1}\mathbf x_0$ (the "leverage" of the point $\mathbf x_0$). Then
> $$\text{CI for the mean:}\ \ \hat y_0\pm t_{n-p,\,0.975}\;s\sqrt{h_0},\qquad\text{prediction interval:}\ \ \hat y_0\pm t_{n-p,\,0.975}\;s\sqrt{1+h_0}.$$
> In the second case, the forecast error is $y_0-\hat y_0=\varepsilon_0-\mathbf x_0^\top(\hat{\boldsymbol\beta}-\boldsymbol\beta)$: a combination of two **independent** terms ($\varepsilon_0$ is a new noise, independent of the sample), hence the variance $\sigma^2(1+h_0)$.

**By hand, on the four orders of 1.1.1.** What amount should we predict for an order of **5 items**? We have $\hat y_0=3+19.6\times5=101$ dollars, $s^2=\text{RSS}/(n-p)=25.2/2=12.6$, and $\mathbf x_0=(1,5)^\top$ gives $h_0=\frac1{20}(30-2\cdot10\cdot5+4\cdot25)=\frac{30}{20}=1.5$ (using $(\mathbf X^\top\mathbf X)^{-1}=\frac1{20}\begin{pmatrix}30&-10\\-10&4\end{pmatrix}$). With $n-p=2$ degrees of freedom, $t_{2,\,0.975}\approx4.303$. The CI for the mean is $101\pm4.303\sqrt{12.6\times1.5}\approx101\pm18.7$; the prediction interval is $101\pm4.303\sqrt{12.6\times2.5}\approx101\pm24.1$. The software gives the same bounds: from 82.3 to 119.7 for the mean, from 76.9 to 125.1 for one observation.

```python hide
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

These intervals are huge because $n=4$ and because $x_0=5$ lies **outside the range** of the data ($1$ to $4$): $h_0=1.5$ is large. This is a general property: $h_0$ **grows as $\mathbf x_0$ moves away from the center of the data**, so uncertainty explodes when you **extrapolate**.

**On the shop's customers.** For customers who came through Social, let us draw the scatter plot of log order value against age, with the line fitted by `m2`, the confidence band for the mean and the prediction band.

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

![Social customers: log order value by age. The blue band (confidence interval for the mean) is narrow; the orange band (prediction for one customer) is much wider and contains about 95% of the points.](figures/ch01-prediction-bands.png)

Two observations. The **confidence** band is narrow and tightens around the average age (where $h_0$ is smallest), while it flares out at the extreme ages. The **prediction** band is almost parallel to the line and very wide: it is dominated by the "$1$" term (the individual noise), which **nothing** can reduce, not even an infinite sample. Remember: *you can know the mean order value of a group very precisely, and still predict the order value of one person very poorly*.

In dollars, we simply apply the exponential to the bounds (the transformation is increasing). For a 25-year-old Social customer, here is the `statsmodels` call that provides everything:

```python
profile = pd.DataFrame({"a": [25 - 36], "channel": pd.Categorical(["Social"], categories=["Shop", "Website", "Social"])})
pred = m2.get_prediction(profile).summary_frame(alpha=0.05)
print(pred.round(3).T)      # mean_ci_*: confidence for the mean; obs_ci_*: prediction for one customer
```
<!--output-->
```text
                   0
mean           3.783
mean_se        0.017
mean_ci_lower  3.750
mean_ci_upper  3.816
obs_ci_lower   3.056
obs_ci_upper   4.510
```

```python hide
r = pred.iloc[0]
print(f"predicted log order value: {r['mean']:.3f}")
print(f"predicted median order value: ${np.exp(r['mean']):.1f} | 95% CI for the median: [${np.exp(r['mean_ci_lower']):.1f}, ${np.exp(r['mean_ci_upper']):.1f}]")
print(f"a new 25-year-old Social customer: order value between ${np.exp(r['obs_ci_lower']):.1f} and ${np.exp(r['obs_ci_upper']):.1f} with 95% confidence")
```
<!--output-->
```text
predicted log order value: 3.783
predicted median order value: $43.9 | 95% CI for the median: [$42.5, $45.4]
a new 25-year-old Social customer: order value between $21.2 and $91.0 with 95% confidence
```

The predicted log order value is 3.783, that is a **median** order value of \$43.9 (95% confidence interval: \$42.5 to \$45.4). A new 25-year-old Social customer will have, with 95% confidence, an order value between \$21.2 and \$91.0. Notice the vocabulary: the exponential of the bounds of the CI for $\mathbb E[\log y]$ gives an interval for the **median** of $y$ (not for its mean, see 1.1.8). The prediction interval transforms without any difficulty, because it concerns an observation.

### 1.2.5 Checking the theory by simulation: the coverage of the intervals

All of this rests on H1-H5. What is "95% confidence" really worth? Let us check it the way we check a theorem experimentally: by **repeating the experiment** a large number of times when we know the truth. We use the actual design matrix $\mathbf X$ of `m2` (the same 1,740 customers), true coefficients $\boldsymbol\beta^\star$ of our own choosing, and normal noise with standard deviation 0.37, and we generate 4,000 datasets. For each one, we build the 95% interval of every coefficient and check whether it contains the true value.

```python hide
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

The 95% intervals cover the true value in about 95% of the datasets (94.4%, 95.1%, 94.8% and 95.0% for the four coefficients), and the $t$ statistic centered on the truth behaves like a Student distribution (zero mean, standard deviation close to 1). When the null hypothesis is true, the 5% $t$ test is wrong in about 5% of cases: exactly what the theory promises. **But** do not forget that this simulation **satisfies** H1 to H5 by construction. In real life, coverage depends on the quality of the model: that is the whole subject of section 1.3.

### 1.2.6 When you do not want to assume normality: the pairs bootstrap

The bootstrap of volume I (section 3.3.5) extends to regression: we draw **whole customers** at random, **with replacement** (the vector $(y_i,\mathbf x_i)$, hence the name "pairs bootstrap"), we refit the model on each resample, and we observe how much the coefficients vary. No formula, no normality assumption.

```python hide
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

The two approaches give almost identical intervals (for Social: a standard error of 0.0225 from the formula versus 0.0216 from the bootstrap; an interval from −0.381 to −0.293 versus −0.379 to −0.293): here, the theoretical formula is reliable. The bootstrap becomes precious when the assumptions are doubtful (very skewed errors, a small sample, a complicated quantity of interest such as a ratio of coefficients).

### 1.2.7 Back to the owner's questions

We can now give honest answers to the three questions in the introduction to the chapter:

1. **"How much does a 50-year-old Social customer spend compared with a 30-year-old shop customer?"** This is a linear combination of coefficients: the channel effect (−0.34) plus 20 years of age (+20 × 0.009). Its confidence interval comes from the variance formula for a combination (1.2.2).
2. **"Is it the channel or age?"** The $F$ test for the channel is highly significant **at equal age** (1.2.3): age is not the explanation. And vice versa.
3. **"What order value should we predict for a new customer?"** A prediction interval, and a wide one (1.2.4).

```python hide
c1 = np.array([0, 0, 1, 20.0])              # coef_Social + 20 * coef_age  (relative to the reference "Shop, age 30")
est = c1 @ beta
se_c = np.sqrt(s2 * c1 @ XtX_inv @ c1)
lo, hi = est - crit * se_c, est + crit * se_c
print(f"estimated effect: {est:+.3f} (log) -> order value {100*(np.exp(est)-1):+.1f}%   95% CI: [{100*(np.exp(lo)-1):+.1f}%, {100*(np.exp(hi)-1):+.1f}%]")
print(m2.t_test("C(channel)[T.Social] + 20*a = 0").summary_frame().round(4).to_string())
```
<!--output-->
```text
estimated effect: -0.153 (log) -> order value -14.2%   95% CI: [-18.8%, -9.4%]
      coef  std err       t  P>|t|  Conf. Int. Low  Conf. Int. Upp.
c0 -0.1534    0.028 -5.4802    0.0         -0.2083          -0.0985
```

So a 50-year-old Social customer spends, in terms of the geometric mean, about **14% less** per order than a 30-year-old shop customer: the 20 extra years of age make up for slightly more than half of the channel gap. This comparison of two precise profiles, with its interval (from −19% to −9%), is typically what a simple comparison of group means cannot give you.

> 📒 **Practice.** Workbook, chapter 1: applications 1.3 and 1.4, exercises 1.4 and 1.5.

> ✅ **Key takeaways (1.2).**
> - Under H1-H5, $\hat{\boldsymbol\beta}\sim\mathcal N(\boldsymbol\beta,\sigma^2(\mathbf X^\top\mathbf X)^{-1})$, $\text{RSS}/\sigma^2\sim\chi^2_{n-p}$, and the two are independent. Hence $T_j=(\hat\beta_j-\beta_j)/\operatorname{se}(\hat\beta_j)\sim t_{n-p}$ with $\operatorname{se}(\hat\beta_j)=s\sqrt{c_{jj}}$.
> - The **$t$ test** tests one coefficient; the **$F$ test** for nested models, $F=\frac{(\text{RSS}_0-\text{RSS}_1)/q}{\text{RSS}_1/(n-p_1)}$, tests $q$ constraints at once (for example a whole categorical factor, or an interaction). For $q=1$, $F=t^2$.
> - Prefer **confidence intervals** to p-values alone; on the log scale, transform the bounds with $e^{(\cdot)}$ to speak in percentages.
> - The **confidence interval for the mean** ($\hat y_0\pm t\,s\sqrt{h_0}$) and the **prediction interval** ($\hat y_0\pm t\,s\sqrt{1+h_0}$) answer two different questions; the second cannot shrink below the individual noise, and both **widen when you extrapolate**.
> - A simulation confirms that "95%" really does mean 95% coverage… **when the model is correct**; the pairs bootstrap is an alternative without a normality assumption.
