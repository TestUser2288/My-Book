## 1.3 Diagnostics: can we trust the model?

> 💡 **Intuition.** Software produces a table of coefficients whatever you feed it, even if the model is absurd. The p-values and intervals of 1.2 are valid **only if assumptions H1 to H5 are roughly true**. Running diagnostics is giving the model a medical check-up: we look at what is left *after* the fit (the residuals), because the errors of a well-specified model should contain **no structure**. If you see a curve, a funnel or an isolated point in the residuals, the model has missed something.

We take up the data of the previous sections again (the models `m2` on the log of the order value and `m_level` on the order value in dollars), and we also load the shop's **monthly sales** (120 months), which will be our second field of observation.

```python hide
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from statsmodels.stats.outliers_influence import variance_inflation_factor
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, AQUA, INK, MUTED, RED = "#2a78d6", "#eb6834", "#1baf7a", "#0b0b0b", "#898781", "#e34948"
STYLE = {"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e1e0d9",
         "grid.linewidth": 0.6, "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb",
         "savefig.facecolor": "#fcfcfb", "font.size": 10, "axes.edgecolor": "#c3c2b7"}
plt.rcParams.update(STYLE)

customers = pd.read_csv("data/customers.csv")
df = customers[customers["orders_per_year"] > 0].copy()
df["channel"] = pd.Categorical(df["acquisition_channel"], categories=["Shop", "Website", "Social"])
df["a"] = df["age"] - 36
df["log_order"] = np.log(df["average_order"])

m_level = smf.ols("average_order ~ a + C(channel)", data=df).fit()   # order value in $: the "level" model
m2 = smf.ols("log_order ~ a + C(channel)", data=df).fit()            # log of the order value: the model of 1.1 and 1.2

sales = pd.read_csv("data/monthly_sales.csv", parse_dates=["month"])
sales["t"] = np.arange(len(sales))                                   # month number: 0, 1, ..., 119
print(len(df), "active customers |", len(sales), "months of sales")
```
<!--output-->
```text
1740 active customers | 120 months of sales
```

### 1.3.1 Residuals: raw, standardized, studentized

The raw residual $\hat\varepsilon_i=y_i-\hat y_i$ approximates the error $\varepsilon_i$. But be careful: the residuals **do not all have the same variance**, even when the true errors do.

> 📐 **Variance of a residual.** We saw (1.1.5) that $\hat{\boldsymbol\varepsilon}=(\mathbf I-\mathbf H)\boldsymbol\varepsilon$. So
> $$\operatorname{Var}(\hat{\boldsymbol\varepsilon})=(\mathbf I-\mathbf H)\,\sigma^2\mathbf I\,(\mathbf I-\mathbf H)^\top=\sigma^2(\mathbf I-\mathbf H),\qquad\text{that is}\qquad\operatorname{Var}(\hat\varepsilon_i)=\sigma^2(1-h_{ii}),$$
> where $h_{ii}$ is the $i$-th diagonal element of the hat matrix (the **leverage** of observation $i$, studied below).

A high-leverage point "attracts" the line toward itself: its residual is mechanically smaller. To compare residuals with one another, we **standardize** them:

| Residual | Formula | Use |
|---|---|---|
| raw | $\hat\varepsilon_i=y_i-\hat y_i$ | basic calculation |
| **standardized** (*internally studentized*) | $r_i=\dfrac{\hat\varepsilon_i}{s\sqrt{1-h_{ii}}}$ | variance ≈ 1 for all: comparable |
| **externally studentized** | $t_i=\dfrac{\hat\varepsilon_i}{s_{(i)}\sqrt{1-h_{ii}}}$ | $s_{(i)}$ = standard deviation estimated **without** observation $i$; follows exactly a $t_{n-p-1}$ distribution if the model is correct: used to **test** whether $i$ is an outlier |

Take the four orders of 1.1.1: leverages 0.7, 0.3, 0.3, 0.7; raw residuals −0.6, −1.2, +4.2, −2.4; residual standard deviation $s=\sqrt{12.6}\approx3.55$. The formula gives the standardized residuals $-0.309$, $-0.404$, $+1.414$ and $-1.234$, and `statsmodels` finds exactly the same values. Notice that the last point (leverage 0.7) has a raw residual of −2.4 which, once standardized, weighs almost as much as that of point C.

```python hide
x4 = np.array([1, 2, 3, 4]); y4 = np.array([22, 41, 66, 79])
X4 = np.column_stack([np.ones(4), x4])
H4 = X4 @ np.linalg.inv(X4.T @ X4) @ X4.T
h4 = np.diag(H4)
e4 = y4 - H4 @ y4
n4, p4 = X4.shape
s4 = np.sqrt(e4 @ e4 / (n4 - p4))
r4 = e4 / (s4 * np.sqrt(1 - h4))                                         # standardized
infl4 = sm.OLS(y4, X4).fit().get_influence()
print("leverages h_ii         :", h4.round(2))
print("raw residuals          :", e4.round(2))
print("standardized (by hand) :", r4.round(3), "| statsmodels:", infl4.resid_studentized_internal.round(3))
```
<!--output-->
```text
leverages h_ii         : [0.7 0.3 0.3 0.7]
raw residuals          : [-0.6 -1.2  4.2 -2.4]
standardized (by hand) : [-0.309 -0.404  1.414 -1.234] | statsmodels: [-0.309 -0.404  1.414 -1.234]
```

For the externally studentized residual, there is no need to run $n$ regressions: $s_{(i)}^2=\big(\text{RSS}-\hat\varepsilon_i^2/(1-h_{ii})\big)/(n-p-1)$ (a classic result, which `statsmodels` also uses). We will check it in 1.3.4 on a slightly richer example. On these *four* points, by the way, it breaks down for order C: the other three points $(1,22),(2,41),(4,79)$ are **exactly aligned** (slope 19), so $s_{(C)}=0$ and the statistic would be infinite. This is a good illustration of the fact that an outlier test needs more points than that.

### 1.3.2 Residual plots: look before you test

Three plots are enough to spot the essentials:

1. **Residuals against fitted values**: should look like a **cloud with no structure**, centered on 0. A **curve** points to nonlinearity (H1); a **funnel** (spread that increases), to a non-constant variance (H4).
2. **Quantile-quantile (Q-Q) plot of the standardized residuals**: the points should follow the diagonal if the errors are normal (H5). A tail that bends away indicates skewness or extreme values.
3. **Scale-location plot** ($\sqrt{|r_i|}$ against fitted values): an upward trend confirms a non-constant variance.

Let us put **two models of the same phenomenon** in competition: the order value in dollars (`m_level`) and its logarithm (`m2`). The first is the one we would write "naturally"; the second is the one we chose in 1.1.7 because the order value is skewed. The diagnostics will tell us whether that choice was justified.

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

![Diagnostics compared. Top row: model on the order value in \$ (skewed residuals, increasing spread, heavy right tail). Bottom row: model on the log of the order value (even cloud, points aligned on the diagonal). The orange curve is a local smoother; in the Q-Q plots, the orange line is the diagonal.](figures/ch01-diagnostics-level-log.png)

The difference is clear. For the order value in dollars (top row), the residuals are very **skewed**: a scattering of very high points (up to 7 standard deviations) but none that low, and the Q-Q plot shows a **right tail that rises steeply** and a left tail that is too short. The spread also increases with the fitted value: the smoother on the scale-location plot climbs from 0.6 to about 0.85 (the funnel is modest to the eye, but the Breusch-Pagan test below is not fooled). For the log of the order value (bottom row), the cloud is even, the orange smoother stays roughly flat, and the points follow the diagonal. So the logarithmic transformation was no cosmetic detail: it makes the model **valid**.

> 💡 **Why the log solves the problem.** When effects are **multiplicative** ($y=\mu\cdot\eta$ with $\eta$ a random factor around 1), the standard deviation of $y$ is proportional to its mean $\mu$: large orders fluctuate more than small ones, which is exactly the funnel we observed. Taking logarithms, $\log y=\log\mu+\log\eta$: the noise becomes **additive**, with constant variance.

### 1.3.3 Diagnostic tests (and why they do not replace plots)

Tests put into formal terms what the eye sees.

**Non-constant variance: the Breusch-Pagan test.** The idea: if the variance depends on the explanatory variables, then the squared residuals $\hat\varepsilon_i^2$ (rough estimates of the variance) should be **predictable** from $\mathbf X$. So we regress $\hat\varepsilon_i^2$ on the same variables; if this regression has a non-negligible $R^2$, we reject homoscedasticity. The statistic is $\text{LM}=n\,R^2_{\text{aux}}\sim\chi^2_{p-1}$ under $H_0$ (constant variance), for large $n$. Let us compute it by hand for both models and compare with `statsmodels`:

```python hide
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

For the model in dollars, `LM` is 35.9 (p-value of $8\times10^{-8}$): homoscedasticity is clearly rejected. For the model in logarithms, `LM` is 1.92 (p-value of 0.59): it is not rejected. The calculation by hand agrees with `statsmodels`.

**Normality of the errors.** The Shapiro-Wilk test and the Jarque-Bera test (based on skewness and kurtosis, volume I, section 3.7.5) compare the residuals with a normal distribution. With a large $n$, they detect tiny departures of no practical importance: the Q-Q plot remains the main tool. Here, the skewness of the residuals is 1.40 in dollars (excess kurtosis of 3.84) versus 0.11 (−0.06) in logarithms; both tests very clearly reject normality for the model in dollars (p-values below $10^{-28}$) and do not reject it for the model in logarithms (0.23 and 0.16).

```python hide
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

**Autocorrelation of the errors (H4: uncorrelated errors).** When observations are ordered in time, successive errors may resemble each other. The **Durbin-Watson** test measures this: $\text{DW}=\dfrac{\sum_{i\ge2}(\hat\varepsilon_i-\hat\varepsilon_{i-1})^2}{\sum_i\hat\varepsilon_i^2}\approx2(1-\hat\rho)$, where $\hat\rho$ is the first-order autocorrelation of the residuals. A value close to 2 indicates no autocorrelation; **below 2**, positive autocorrelation. Customers have no natural order, so this test makes no sense for them. Let us use the monthly sales instead, with a **simple trend** model $\text{sales}_t=\beta_0+\beta_1 t+\varepsilon_t$, first in levels and then in logarithms.

```python hide
mv_level = smf.ols("revenue ~ t", data=sales).fit()
mv_log = smf.ols("np.log(revenue) ~ t", data=sales).fit()
for name, m in [("revenue ~ t", mv_level), ("log(revenue) ~ t", mv_log)]:
    dw = sm.stats.durbin_watson(m.resid)
    print(f"{name:16s} R² = {m.rsquared:.3f} | Durbin-Watson = {dw:.2f} (rho ≈ {1 - dw/2:.2f}) | Breusch-Pagan p = {sm.stats.diagnostic.het_breuschpagan(m.resid, m.model.exog)[1]:.3f}")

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
revenue ~ t      R² = 0.464 | Durbin-Watson = 1.56 (rho ≈ 0.22) | Breusch-Pagan p = 0.004
log(revenue) ~ t R² = 0.493 | Durbin-Watson = 1.56 (rho ≈ 0.22) | Breusch-Pagan p = 0.889
figure saved
```

![Left: the residuals of the trend model on log sales form seasonal waves (they are not pure noise). Right: their autocorrelation, with very clear peaks at lags 12, 24 and 36 months.](figures/ch01-sales-residuals.png)

The two $R^2$ values are close (and not directly comparable, since the response is not the same: revenue in one case, its logarithm in the other), but only the log model has a constant variance (Breusch-Pagan: $p=0.889$, versus $0.004$ in levels). The Durbin-Watson value, identical for the two models to two decimals (this is not a copying error: the same time structure persists in both sets of residuals), is clearly below 2: the errors are **positively autocorrelated** ($\hat\rho\approx0.22$ from one month to the next). But the figure tells a much richer story than this single number. The Durbin-Watson test looks only at the **one-month lag**; yet the autocorrelation plot (right) shows three very clear peaks at lags **12, 24 and 36 months** (around 0.6), and negative troughs near 10 and 22 months. The cause can be identified: the **yearly seasonality** (the December peak comes back every year), absent from the trend model, ends up entirely in the residuals. So a single test can miss a massive structure: *always look at the full autocorrelation*.

When H4 (uncorrelated errors) is violated, the estimates remain unbiased, but **the standard errors are wrong** (usually too optimistic): the p-values of 1.2 can no longer be trusted. The remedy is not to patch up an ordinary regression, but to use the **time series models** of chapter 4 (section 4.1: autocorrelation and seasonal decomposition; section 4.2: seasonal ARIMA).

> ⚠️ **A test is not a diagnosis.** (1) With a large sample, a test rejects because of a tiny, harmless departure; with a small sample, it lets serious defects through. (2) A test does not tell you **how to fix things**. (3) Tests themselves rest on assumptions. The right reflex: **plot first**, then test to *confirm what you see*, and finally use your judgment about the size of the departure.

### 1.3.4 Leverage and influential observations

Some observations weigh much more than others in the fit. We must distinguish three notions that are often confused:

- An **outlier** has a **large** residual: the model explains it badly.
- A **high-leverage** point has **unusual** values of $\mathbf x$ (far from the center of the data): it *can* pull the line toward itself.
- An **influential** point changes the results **a lot** when it is removed. It typically has high leverage *and* sits off the trend of the others.

> 📐 **Leverage.** $h_{ii}=\mathbf x_i^\top(\mathbf X^\top\mathbf X)^{-1}\mathbf x_i$ is the $i$-th diagonal element of $\mathbf H$. Since $\hat y_i=\sum_jh_{ij}y_j$, we have $\partial\hat y_i/\partial y_i=h_{ii}$: it is **the weight of $y_i$ in its own prediction**. Properties: $\tfrac1n\le h_{ii}\le1$ (with a constant) and $\sum_ih_{ii}=\operatorname{tr}\mathbf H=p$, so the average leverage is $p/n$. Rule of thumb: a leverage above $2p/n$ is "high".
>
> **Cook's distance** combines residual and leverage:
> $$D_i=\frac{(\hat{\boldsymbol\beta}-\hat{\boldsymbol\beta}_{(i)})^\top\mathbf X^\top\mathbf X\,(\hat{\boldsymbol\beta}-\hat{\boldsymbol\beta}_{(i)})}{p\,s^2}=\frac{r_i^2}{p}\cdot\frac{h_{ii}}{1-h_{ii}},$$
> where $\hat{\boldsymbol\beta}_{(i)}$ is the estimator computed **without** observation $i$ and $r_i$ is the standardized residual. The first expression is the definition ("how far the fit moves if I remove $i$, in units of standard error"); the second is a computational shortcut that avoids $n$ regressions. The shortcut follows from the identity $\hat{\boldsymbol\beta}-\hat{\boldsymbol\beta}_{(i)}=(\mathbf X^\top\mathbf X)^{-1}\mathbf x_i\,\hat\varepsilon_i/(1-h_{ii})$ (the Sherman-Morrison formula for updating a matrix inverse).

**A small example to see it.** Six points: five nicely aligned on a line with a slope of about 2, and a sixth, **far to the right** ($x=12$), which departs from the trend.

```python hide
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
slope with all 6 points: 1.029 | without the sixth point: 1.99
leverages h_ii: [0.325 0.247 0.196 0.17  0.17  0.892] (mean p/n = 0.333 )
raw residuals: [-1.65 -0.88  0.39  0.96  2.24 -1.07]
standardized residuals: [-1.23 -0.62  0.27  0.65  1.5  -1.99]
Cook's distances: [3.600e-01 6.000e-02 1.000e-02 4.000e-02 2.300e-01 1.643e+01]
prediction at x = 12 without the sixth point: 23.9 | observed: 14.0
externally studentized (by hand)    : [ -1.34  -0.56   0.23   0.59   1.96 -17.24]
externally studentized (statsmodels): [ -1.34  -0.56   0.23   0.59   1.96 -17.24]
Cook by refitting: [3.600e-01 6.000e-02 1.000e-02 4.000e-02 2.300e-01 1.643e+01]
figure saved
```

On these six points, the slope is 1.03 with all six points and 1.99 without the sixth. The leverage of the sixth point is 0.89 (average leverage $p/n=0.33$), its standardized residual only −1.99, and its Cook's distance 16.4 (versus 0.36 at most for the other five). Without it, the trend predicted 23.9 at $x=12$, whereas we observed 14.0. The calculation of the externally studentized residual without refitting agrees with `statsmodels`.

![A high-leverage point (red, x = 12) pulls the orange line toward itself. Without this point, the blue line follows the rest of the cloud and predicts about 24 at x = 12.](figures/ch01-leverage.png)

Note the lesson, which always comes as a surprise: **the influential point has a small raw residual**. Because the line is pulled toward it, its raw residual is modest (−1.07, smaller in size than those of two of the other points), even though the point is very far from what the trend of the other five predicted. It is given away by its **leverage** (close to 0.9, well above the average $p/n\approx0.33$) and its **Cook's distance**. A diagnosis based on raw residuals alone would have missed it. And Cook's formula, recovered here by refitting without each point, confirms the shortcut.

**On the shop's customers.** Let us apply these tools to the model `m2`. With 1,740 customers, a single customer weighs almost nothing:

```python
infl = m2.get_influence()
h, cook = infl.hat_matrix_diag, infl.cooks_distance[0]
print(f"max leverage = {h.max():.4f} | max Cook = {cook.max():.4f} | customers with Cook > 4/n: {(cook > 4 / len(h)).sum()}")
```
<!--output-->
```text
max leverage = 0.0089 | max Cook = 0.0067 | customers with Cook > 4/n: 84
```

```python hide
n, p = m2.model.exog.shape
print(f"n = {n}, p = {p} | average leverage p/n = {p/n:.4f} | maximum leverage = {h.max():.4f} | threshold 2p/n = {2*p/n:.4f}")
print(f"maximum Cook's distance = {cook.max():.4f} | usual threshold 4/n = {4/n:.4f} | strong warning threshold: 1")
print(f"number of customers above 4/n: {(cook > 4/n).sum()} out of {n} ({100*(cook > 4/n).mean():.1f}%)")
top = pd.DataFrame({"age": df["age"].to_numpy(), "channel": df["channel"].to_numpy(), "order value": df["average_order"].to_numpy(),
                    "ext. stud. resid.": infl.resid_studentized_external, "leverage": h, "Cook": cook}).sort_values("Cook", ascending=False).head(5)
print(top.round(4).to_string())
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

No customer has a worrying leverage or Cook's distance. The largest leverage (0.0089) is admittedly about four times the average leverage (0.0023), but it is still below 1% (no customer weighs even 1% in their own prediction), and the maximum Cook's distance (0.0067) is more than a hundred times below the warning threshold of 1. Two remarks on method:

- The threshold "$D_i>4/n$" is a **screening rule**, not a test: with a large $n$ it always flags some points (here about 5% of the customers), simply because some points are always a little further out than others. What matters is that **none** stands apart from the pack. Look at the values, not just the threshold.
- The test on externally studentized residuals, adjusted for the number of tests (**Bonferroni** correction, volume I, section 3.5.5), is a genuine outlier test. The largest absolute value (about 3.73) has a raw p-value of 0.0002, but among 1,740 observations we expect to see such values: after the Bonferroni correction, the adjusted p-value is 0.35, nothing significant.

> 💡 **What should you do with an influential observation?** Do **not** delete it automatically. (1) Check that it is not a **data entry error** (an order value of \$5,000 instead of \$50). (2) If it is genuine, look at how the conclusions change **with and without** it, and report both. (3) If it reflects a real but rare phenomenon, consider a **robust** method (section 1.6). Removing a point "because it is in the way" is one of the most common forms of unintentional falsification.

### 1.3.5 Multicollinearity: when two variables say the same thing

If two explanatory variables are almost redundant, the model cannot **tell their effects apart**. The predictions stay good, but the individual coefficients become **unstable** and their standard errors explode.

> 📐 **Why the standard errors explode.** By the Frisch-Waugh-Lovell theorem (1.1.7), the coefficient of the variable $\mathbf x_j$ is the slope of the regression on the part of $\mathbf x_j$ that the other variables do not explain, namely $\tilde{\mathbf x}_j=\mathbf M_{-j}\mathbf x_j$ (the residuals of the regression of $\mathbf x_j$ on the other columns). So
> $$\operatorname{Var}(\hat\beta_j)=\frac{\sigma^2}{\|\tilde{\mathbf x}_j\|^2}=\frac{\sigma^2}{\text{TSS}_j\,(1-R_j^2)},$$
> where $\text{TSS}_j=\sum_i(x_{ij}-\bar x_j)^2$ and $R_j^2$ is the $R^2$ of the regression of $\mathbf x_j$ on the other explanatory variables. When $R_j^2\to1$ (collinearity), the part of $\mathbf x_j$ that is "its own" vanishes and the variance explodes. The **variance inflation factor** is
> $$\text{VIF}_j=\frac{1}{1-R_j^2}.$$
> Rules of thumb: $\text{VIF}>5$: keep an eye on it; $\text{VIF}>10$: a problem.

**Let us provoke the problem.** We add to the model `m2` the age **expressed in months**, measured with a little noise (customers give their age "roughly"; the age in months is almost exactly $12\times$ the age in years):

```python hide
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

The predictions are just as good (the $R^2$ barely moves), but look at the age coefficients: the standard error of `a` is multiplied by more than forty, and the coefficient itself has become **negative** and non-significant, even though we know that the effect of age is positive. The two variables are "fighting" over the same effect. Their VIFs, around 1,800, say so unambiguously, while those of the channel variables stay low (1.5). The **channel** coefficients, for their part, are almost untouched, because they are not correlated with this pair: multicollinearity damages only the coefficients of the variables involved.

**A sneakier collinearity: uncentered polynomial terms.** If we add the square of age to test for curvature, $\text{age}$ and $\text{age}^2$ are highly correlated (both grow together). **Centering** solves the problem:

```python hide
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

The quadratic term is not significant in either case (its p-value is the same with or without centering, as it should be: we are describing the *same* model), but the VIFs drop from more than 30 to 1 after centering, which makes the coefficients readable. Age shows no detectable curvature: its relationship with the log order value does look linear (H1 is plausible).

> 💡 **What should you do about multicollinearity?** (1) **Remove** one of the redundant variables, or **combine** them into one (a mean, an index). (2) **Center** the variables before creating powers or interactions. (3) If you want to keep all the variables and the goal is **prediction**, **regularization** (Ridge, section 1.5) stabilizes the coefficients. (4) If the goal is to **interpret** one particular effect, you must accept that the effects of two almost identical variables cannot be separated: it is more honest to say so.

### 1.3.6 Non-constant variance: what can we do?

For `m_level`, we saw that the defect is clear. There are three remedies:

1. **Transform the response** (the logarithm, here: this is the preferred solution, because it makes the model more natural).
2. **Change the family of distributions** (generalized linear models, chapter 2: for example a Gamma regression, which assumes precisely that the standard deviation is proportional to the mean).
3. **Keep the model in levels and correct the standard errors** with the "heteroscedasticity-robust" method. This is useful when you want to stay on the original scale.

> 📐 **White's standard errors (the "sandwich").** If $\operatorname{Var}(\boldsymbol\varepsilon)=\boldsymbol\Omega$ is diagonal but with different $\sigma_i^2$, then $\hat{\boldsymbol\beta}$ remains unbiased, but its variance becomes
> $$\operatorname{Var}(\hat{\boldsymbol\beta})=(\mathbf X^\top\mathbf X)^{-1}\Big(\sum_i\sigma_i^2\,\mathbf x_i\mathbf x_i^\top\Big)(\mathbf X^\top\mathbf X)^{-1}$$
> (the "sandwich": two slices of bread $(\mathbf X^\top\mathbf X)^{-1}$ around the filling). We replace $\sigma_i^2$ with an estimator: $\hat\varepsilon_i^2$ (version **HC0**), or, more cautious for samples of moderate size, $\hat\varepsilon_i^2/(1-h_{ii})^2$ (version **HC3**). The classical formula $\sigma^2(\mathbf X^\top\mathbf X)^{-1}$ is just a special case (equal variances).

For `m_level`, let us compare the classical standard errors, the robust ones (HC3), and those of a pairs bootstrap (which makes no assumption about the variance):

```python hide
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

The robust standard errors are closer to the bootstrap than the classical ones for the constant, the Website coefficient and the Social coefficient: the classical formula **underestimated** the uncertainty of these coefficients (by 10 to 12% for the constant and the Website; for the Website, 1.52 with the classical formula, 1.69 robust and 1.66 by bootstrap). For the age coefficient, everything agrees. The gap is not huge, but it goes in the direction the bootstrap confirms. In models where heteroscedasticity is stronger, it can be considerable.

### 1.3.7 Curvature and missing terms: reading partial residual plots

To detect a **nonlinear** relationship with one particular variable $x_j$, we plot the **partial residuals**: $\hat\varepsilon_i+\hat\beta_jx_{ij}$ against $x_{ij}$. If the relationship is linear, the cloud follows the line of slope $\hat\beta_j$; a systematic curvature suggests adding a term (a square, a logarithm, or a more flexible transformation, see the GAMs of section 2.5).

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

![Partial residuals for age: the local smoother (orange) follows the line of the model (dashed blue): no detectable curvature.](figures/ch01-partial-residuals.png)

The orange smoother hugs the blue line: linearity in age is acceptable (which the test of the quadratic term, above, confirmed). Note that the smoother drifts away slightly at the extreme ages, where there are few customers: this is sampling noise, not structure.

**Verdict on `m2`.** The model `log_order ~ a + C(channel)` passes the checks: plausible linearity, constant variance (Breusch-Pagan not significant), residuals close to normal, no influential observation, no collinearity between its variables. The intervals of 1.2 are therefore reliable. This is **not** proof that the model is "true" (important variables may be missing), only that its assumptions are not obviously violated.

> 📒 **Practice.** Workbook, chapter 1: application 1.5, exercises 1.6, 1.8 and 1.10.

> ✅ **Key takeaways (1.3).**
> - The residuals of a good model contain **no structure**. Look at: residuals against fitted values (curvature, funnel), Q-Q (normality), scale-location (variance).
> - $\operatorname{Var}(\hat\varepsilon_i)=\sigma^2(1-h_{ii})$: **standardize** (or studentize) the residuals before comparing them. A high-leverage point tends to have a **small** raw residual: do not trust residuals alone.
> - **Leverage** $h_{ii}$ (unusual values of $\mathbf x$), **residual** (gap from the prediction) and **influence** (how much the results change if the point is removed, **Cook's distance**) are three distinct notions. Never delete a point without investigating.
> - **VIF** $=1/(1-R_j^2)$ measures the variance inflation due to collinearity; **center** before creating powers.
> - If the variance is not constant: transform (log), change the family (GLM), or correct the standard errors (**sandwich**, HC3). If the errors are **autocorrelated** (time series): chapter 4.
> - A test (Breusch-Pagan, Shapiro, Durbin-Watson) **complements** a plot; it does not replace it.
