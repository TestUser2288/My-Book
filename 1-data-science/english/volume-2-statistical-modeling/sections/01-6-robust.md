## 1.6 ➕ Going further: robust regression

> 🧭 **Optional section.** It extends the discussion of outliers and influential observations in 1.3.4, and builds on the idea, seen in volume I (section 3.1.3), that the median is more robust than the mean.

> 💡 **Intuition.** Least squares takes the **square** of every deviation: a customer whose deviation is ten times the usual size (a misplaced decimal point in an export) weighs **a hundred times** more than an ordinary customer. A few typing errors can be enough to distort the whole model. **Robust** regression limits the influence of extreme points: it looks for the line that fits **the majority** of the data, without being pulled by a few isolated cases. It does for regression what the median does for the mean.

We go back to the clean data of the previous sections: 1,740 active customers and the model `m_clean` (`log_order ~ a + C(channel)`, with coefficients 4.221, −0.157, −0.337 and 0.0092).

```python hide
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, AQUA, VIOLET, INK, MUTED, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#0b0b0b", "#898781", "#e34948"
STYLE = {"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e1e0d9",
         "grid.linewidth": 0.6, "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb",
         "savefig.facecolor": "#fcfcfb", "font.size": 10, "axes.edgecolor": "#c3c2b7"}
plt.rcParams.update(STYLE)

customers = pd.read_csv("data/customers.csv")
df = customers[customers["orders_per_year"] > 0].copy().reset_index(drop=True)
df["channel"] = pd.Categorical(df["acquisition_channel"], categories=["Shop", "Website", "Social"])
df["a"] = df["age"] - 36
df["log_order"] = np.log(df["average_order"])
m_clean = smf.ols("log_order ~ a + C(channel)", data=df).fit()
print(len(df), "customers | coefficients of the model on the clean data:")
print(m_clean.params.round(4).to_string())
```
<!--output-->
```text
1740 customers | coefficients of the model on the clean data:
Intercept                4.2206
C(channel)[T.Website]   -0.1571
C(channel)[T.Social]    -0.3368
a                        0.0092
```

### 1.6.1 The fragility of least squares

Let us return to the example of volume I (3.1.3): five orders of 20, 25, 30, 35 and 400 dollars. The **mean** (\$102) is dragged along by the last value; the **median** (\$30) does not move. We say that the median has a **breakdown point** of 50% (half the data must be corrupted to send it off to infinity), whereas that of the mean is **0%** (a single value is enough). Least squares, which generalizes the mean, inherits this fragility.

> 📐 **Why? The influence function.** An estimator $\hat\theta$ minimizes $\sum_i\rho(e_i)$. Its estimating equation is $\sum_i\psi(e_i)\,\mathbf x_i=\mathbf 0$ where $\psi=\rho'$ (like the normal equations of 1.1.3, which correspond to $\rho(e)=e^2/2$ and $\psi(e)=e$). The function $\psi$ measures the **influence** of a residual on the estimate. For least squares, $\psi(e)=e$ is **not bounded**: the more extreme a point is, the harder it pulls. A robust estimator chooses a $\rho$ whose derivative $\psi$ is **bounded**: beyond a threshold, an ever larger residual has no more influence.

### 1.6.2 M-estimators and the Huber function

The **Huber** function is quadratic for small residuals (like least squares: efficient when all is well) and **linear** for large ones (like the absolute value: the influence is capped). With a threshold $c$ (in units of the standard deviation of the residual):

$$\rho_c(u)=\begin{cases}\tfrac12u^2&\text{if }|u|\le c\\ c|u|-\tfrac12c^2&\text{if }|u|>c\end{cases}\qquad\psi_c(u)=\begin{cases}u&\text{if }|u|\le c\\ c\,\operatorname{sign}(u)&\text{if }|u|>c\end{cases}\qquad u=\frac{e}{s}$$

where $s$ is a **robust** estimate of the scale of the residuals: we use the **MAD** (median absolute deviation): $s=\operatorname{median}(|e_i-\operatorname{median}(e)|)/0.6745$ (the factor 0.6745 makes $s$ consistent with the standard deviation for normal errors). The usual threshold $c=1.345$ guarantees that, **if the errors really are normal**, the Huber estimator keeps **95% of the efficiency** of least squares: we lose very little when all is well, and gain a lot when there are outliers.

**The algorithm: iteratively reweighted least squares (IRLS).** The estimating equations $\sum_i\psi(u_i)\mathbf x_i=\mathbf 0$ can be written $\sum_iw_iu_i\mathbf x_i=\mathbf 0$ with the **weights** $w_i=\psi(u_i)/u_i$: a **weighted** regression. For Huber, $w_i=1$ if $|u_i|\le c$ and $w_i=c/|u_i|$ otherwise: the further a point is from the line, the smaller its weight. Since the weights depend on the residuals, which depend on $\boldsymbol\beta$, we **iterate**: (1) compute the residuals, (2) deduce the weights from them, (3) run a weighted regression again, until nothing moves.

Let us draw the loss and weight functions of three methods: least squares, Huber, and Tukey's "bisquare" function (more radical: very distant points get a weight of **zero**).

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

![Loss functions (left) and weights (right). Least squares (gray) penalizes quadratically and gives everyone the same weight. Huber (blue) becomes linear beyond 1.345 standard deviations. Tukey (orange) caps the loss and gives zero weight to very distant points.](figures/ch01-robust-functions.png)

Written by hand (workbook, application 1.10), the IRLS algorithm gives the same coefficients as the `RLM` function of `statsmodels` on the clean data, to within $10^{-4}$.

```python hide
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

On **clean** data, Huber and least squares give almost the same coefficients (for Social: −0.333 for Huber against −0.337 for least squares). This is the 95% efficiency in action: robustness costs next to nothing. (The tiny gap, of the order of $10^{-4}$, between our version and `RLM` comes from details in how the scale is estimated.) Notice too that **18% of customers get a weight below 1 even on these clean data**: this is not a sign of trouble, it is exactly the proportion expected for normal errors, since $\mathbb P(|Z|>1.345)\approx17.9\%$. Huber does not throw away 18% of the data: it slightly reduces their weight.

### 1.6.3 A contamination: data entry errors

Now let us corrupt the data, as a badly formatted export would. For **6%** of the customers, drawn at random, the decimal point of the order value is misplaced: the value is **multiplied by 10** (\$54 becomes \$540). We keep the clean version (`df`) and make a contaminated copy (`dfc`).

```python hide
rng = np.random.default_rng(77)
dfc = df.copy()
target = rng.choice(len(df), size=int(0.06 * len(df)), replace=False)       # 6% of customers affected
dfc.loc[target, "average_order"] = dfc.loc[target, "average_order"] * 10
dfc["log_order"] = np.log(dfc["average_order"])
corrupted = np.zeros(len(df), dtype=bool); corrupted[target] = True
print(len(target), "corrupted order values out of", len(df), f"({corrupted.mean():.1%})")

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
104 corrupted order values out of 1740 (6.0%)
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

With `statsmodels`, the Huber model is fitted in one line (`rlm`, for *robust linear model*); let us compare its coefficients with those of least squares on the same contaminated data:

```python
rlm_c = smf.rlm("log_order ~ a + C(channel)", data=dfc, M=sm.robust.norms.HuberT(t=1.345)).fit()
print(pd.DataFrame({"clean OLS": m_clean.params, "contaminated OLS": m_ols_c.params, "contaminated Huber": rlm_c.params}).round(3))
```
<!--output-->
```text
                       clean OLS  contaminated OLS  contaminated Huber
Intercept                  4.221             4.390               4.263
C(channel)[T.Website]     -0.157            -0.185              -0.157
C(channel)[T.Social]      -0.337            -0.392              -0.353
a                          0.009             0.009               0.009
```

The consequences for least squares are of two kinds. (1) A **bias**: the intercept is pulled upward (from 4.22 to 4.39, that is +18% on the predicted median order value: \$80.6 instead of \$68.1; on average we would expect $0.06\times\ln10\approx0.14$, and the rest comes from the way the errors happened to fall among the channels), the Website and Social effects are inflated, and the standard errors grow. (2) Above all, the **residual standard deviation** goes from 0.37 to 0.665: least squares *wrongly attributes a huge noise* to the whole model, hence confidence intervals that are far too wide, less precise forecasts, and real effects (channel, age) that become harder to detect.

Huber, for its part, **gives a low weight to the corrupted customers** (0.24 on average, against 0.97 for the intact ones). Its intercept (4.26) and its Social effect (−0.353) stay close to those of the clean data (4.22 and −0.337), whereas those of least squares drift (4.39 and −0.392). Its scale (0.40) is close to the clean standard deviation (0.37), whereas that of least squares nearly doubles (0.665). Its standard errors (0.020 for the intercept) are close to those of the clean data (0.017) and far from those of contaminated least squares (0.031).

Let us visualize this on a simple model (the log order value against age alone, so that we can draw the lines).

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

![Scatter plot of the log order value against age, with 6% of corrupted order values (red, about 2.3 higher). The least squares line on the contaminated data (orange) is shifted upward compared with the line on the clean data (black); the Huber line on the same contaminated data (dashed blue) stays much closer to the clean line.](figures/ch01-robust-contamination.png)

The red points form a band shifted by about $\ln10\approx2.3$ above the main cloud. The least squares line (orange) is visibly pulled upward; the Huber line (dashed blue) stays much closer to the line we would obtain without contamination (black): the intercept goes from 4.03 (clean data) to 4.17 for least squares but only to 4.07 for Huber, and the slope is almost intact (0.0092 for Huber, 0.0086 for least squares, 0.0090 without contamination). Huber is not totally insensitive (the corrupted points keep a small weight, 0.24 on average), but most of the damage is avoided.

### 1.6.4 The limit: high-leverage points

Huber's M-estimators protect against **outliers in the response** $y$ ("vertical outliers"), but **not against high-leverage points** (outliers in the *explanatory variables*, 1.3.4). Their function $\psi$ bounds the influence of the residual, but not that of the position $\mathbf x_i$: a point far away in $x$ attracts the line, and ends up with a residual that does not look large. Let us make a second contamination: this time, the **ages** are mistyped. For 1% of customers, the age is written with one digit too many (35 becomes 350).

```python hide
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

Both methods are defeated: the age coefficient is **crushed toward 0** (by least squares and by Huber alike), because these 17 customers, supposedly up to 640 years old, have an ordinary order value: at these points, the line "age ↗, order value ↗" is contradicted, and their very high leverage gives them the power to flatten it. Estimators that are robust **to high leverage** do exist (MM-estimators, least trimmed squares), but in this case the right answer is simpler: **check the data**. An age of 350 is **impossible**: an elementary validation rule (`age <= 100`) eliminates it.

> ⚠️ **Robust does not mean infallible.** (1) A robust method does not replace **checking the data**: an age of 350 must be detected and corrected, not "absorbed" by an estimator. (2) Robust methods protect against a certain **type** of anomaly (here, errors in $y$), not against all of them. (3) They are less efficient than least squares when the data are perfectly clean (slightly: 5% for Huber). (4) Their standard errors require specific formulas; `RLM` provides them, but their properties are asymptotic. (5) If the "outliers" are **real** (a few very big customers), do not hide them: **study them**, because they may be what matters most for the business.

### 1.6.5 Another route: quantile regression

A related approach is to model not the conditional **mean** but the conditional **median**, by minimizing the **sum of the absolute values** of the residuals (loss $\rho(e)=|e|$, whose influence $\psi=\operatorname{sign}(e)$ is bounded): this is **median regression** (LAD, *least absolute deviations*), robust to vertical outliers. It generalizes to any **quantile** $\tau\in(0,1)$ with the asymmetric loss $\rho_\tau(e)=e\,(\tau-\mathbb 1_{e<0})$: we then model the $\tau$-th quantile of the response, which describes **the whole distribution** and not just its center.

Let us see it on the order values (code in the workbook, application 1.11). In the model in **dollars**, what does the Social channel do to low, middling and high order values? And in the **log** model?

```python hide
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
figure saved
```

![Effect of the Social channel by quantile of the order value. On the left (in dollars): the effect is small for small order values and more and more negative for large ones. On the right (in logs): the effect is roughly constant, around −0.34, with a confidence band that contains the least squares value. The blue bands are the 95% confidence intervals.](figures/ch01-quantile-regression.png)

Let us read the figure. In **dollars** (left), the effect of Social is not the same on small and large order values: the shortfall is \$13.5 for small ones (10% quantile) and \$33.9 for large ones (90% quantile), to be compared with the \$20.8 of the average effect from least squares. The mean (least squares) only sees an average effect. In **logs** (right), the effect varies little along the distribution (from −0.31 to −0.37, with confidence intervals that overlap widely and contain the least squares value, −0.337): we can regard it as **constant**. The two readings are **consistent**: a constant **multiplicative** effect ($-29\%$ of the order value, whatever its level) translates in dollars into an effect **proportional** to the level (a large order value loses more dollars than a small one). This is exactly what the simulated model was programmed to do, and it is one more reason to prefer the log: there, the effect is summed up by a **single number**.

> 📒 **Practice.** Workbook, chapter 1: applications 1.10 and 1.11, exercise 1.13.

> ✅ **Key takeaways (1.6).**
> - Least squares has a **breakdown point of 0%**: a single outlier can distort it, because its influence function $\psi(e)=e$ is not bounded.
> - **M-estimators** (Huber, Tukey) minimize $\sum\rho(e_i/s)$ with a $\rho$ of bounded influence; they are computed by **iteratively reweighted least squares** (IRLS), with a robust scale (MAD). Huber with $c=1.345$ keeps 95% efficiency if the errors are normal.
> - On our contaminated data, Huber **almost ignores** the corrupted order values; least squares is biased and believes in a huge noise.
> - M-estimators do **not** protect against **high-leverage** points: check the data first.
> - **Quantile regression** (the median or other quantiles) is robust too, and describes the effect of a variable on **the whole distribution**.
