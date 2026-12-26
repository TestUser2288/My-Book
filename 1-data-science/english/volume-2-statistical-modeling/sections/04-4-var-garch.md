## 4.4 ➕ Going further: multivariate series, cointegration and GARCH

> 🧭 **Optional section.** Sections 4.1 to 4.3 deal with **one** series at a time and are self-contained. Here, we widen the frame in three directions: **several series that influence one another** (VAR), **series that drift but stay linked** (cointegration), and **variability that changes over time** (GARCH). If you only want the essentials, skip to section 4.5 or to the exercises.

### 4.4.1 Several series at once: the VAR model

Revenue and the **number of orders** are two linked series. A **VAR** model (*vector autoregression*) describes each one as a combination of the past of *all* the series. For two series $y_{1,t}$ and $y_{2,t}$, gathered in the vector $\mathbf y_t$, the VAR(1) is written

$$\mathbf y_t=\mathbf c+A\,\mathbf y_{t-1}+\boldsymbol\varepsilon_t,\qquad A=\begin{pmatrix}a_{11}&a_{12}\\a_{21}&a_{22}\end{pmatrix}.$$

It is an AR(1) in which the coefficient $\varphi$ becomes a **matrix**. Each row is an ordinary linear regression (chapter 1) of $y_{i,t}$ on the two lagged series: the coefficient $a_{12}$ says how much the past of series 2 helps to forecast series 1, **beyond** the past of series 1 itself.

> 📐 **Stationarity of a VAR(1).** As for the AR(1) ($|\varphi|<1$), the condition is that **all the eigenvalues of $A$ have modulus strictly less than 1** (volume I, section 1.1.3: an eigenvalue measures how much the matrix stretches a direction; $A^k\to0$ if and only if all these factors are below 1). For a VAR($p$), the same condition applies to the "companion matrix" of the system.

> 💡 **Worked by hand.** Let $A=\begin{pmatrix}0.5&0.2\\0.1&0.4\end{pmatrix}$. Its trace is $0.9$ and its determinant $0.5\times0.4-0.2\times0.1=0.18$. The eigenvalues are the solutions of $\lambda^2-0.9\lambda+0.18=0$, that is $\lambda=\frac{0.9\pm\sqrt{0.81-0.72}}2=\frac{0.9\pm0.3}2$, so $0.6$ and $0.3$: the system is stationary. If a shock of 1 hits series 1 at date 0, the response at step $k$ is the first column of $A^k$: $(1,\,0)$, then $(0.5,\,0.1)$, then $A^2\binom10=(0.27,\,0.09)$… This is the **impulse response function**: a shock to one series spreads to the other.

```python hide
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
import statsmodels.api as sm
from statsmodels.tsa.api import VAR
from statsmodels.tsa.stattools import coint, adfuller
from statsmodels.stats.diagnostic import het_arch, acorr_ljungbox
from arch import arch_model

BLUE, ORANGE, AQUA, VIOLET, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#e34948"
A = np.array([[0.5, 0.2], [0.1, 0.4]])
print("eigenvalues of A:", np.linalg.eigvals(A).round(3), "-> stationary:", bool(np.all(np.abs(np.linalg.eigvals(A)) < 1)))
for k in (1, 2, 3):
    print(f"response to a unit shock on series 1, step {k}:", (np.linalg.matrix_power(A, k) @ np.array([1, 0])).round(3))
```
<!--output-->
```text
eigenvalues of A: [0.6+0.j 0.3+0.j] -> stationary: True
response to a unit shock on series 1, step 1: [0.5 0.1]
response to a unit shock on series 1, step 2: [0.27 0.09]
response to a unit shock on series 1, step 3: [0.153 0.063]
```

#### An example: revenue and orders

The VAR assumes **stationary** series. To make ours stationary, we use the idea of 4.2.7: from each series (in logarithms), we remove its **trend, season, promotion and COVID** effects by regression, and keep the **deviation**: what is left once everything we can explain has been removed. These deviations are stationary (we check it), and they are what carries the joint dynamics. We use the 96 training months.

```python hide
tr = XX[:"2023-12"]                                       # trend, months, promo, covid (object defined in 4.3)
deviations = pd.DataFrame({"d_rev": sm.OLS(np.log(sales["revenue"][:"2023-12"]), tr).fit().resid,
                           "d_ord": sm.OLS(np.log(sales["orders"][:"2023-12"]), tr).fit().resid})
print("standard deviations:", deviations.std().round(3).to_dict(), "| same-month correlation:", round(deviations.corr().iloc[0, 1], 3))
for c in deviations:
    print(f"ADF test of {c}: p-value = {adfuller(deviations[c], regression='n', autolag='AIC')[1]:.1e}")

model = VAR(deviations)
print(model.select_order(4).summary())
var1 = model.fit(maxlags=1)
print(pd.concat({"coefficient": var1.params, "p-value": var1.pvalues}, axis=1).round(3).to_string())
print("moduli of the eigenvalues of the estimated matrix A:", np.abs(np.linalg.eigvals(var1.coefs[0])).round(3))
```
<!--output-->
```text
standard deviations: {'d_rev': 0.072, 'd_ord': 0.226} | same-month correlation: 0.235
ADF test of d_rev: p-value = 2.6e-07
ADF test of d_ord: p-value = 7.5e-08
 VAR Order Selection (* highlights the minimums) 
=================================================
      AIC         BIC         FPE         HQIC   
-------------------------------------------------
0      -8.241      -8.186   0.0002636      -8.219
1     -8.515*     -8.351*  0.0002004*     -8.449*
2      -8.479      -8.205   0.0002077      -8.369
3      -8.493      -8.109   0.0002051      -8.338
4      -8.466      -7.973   0.0002107      -8.267
-------------------------------------------------
         coefficient        p-value       
               d_rev  d_ord   d_rev  d_ord
const         -0.001 -0.005   0.930  0.825
L1.d_rev       0.520  0.675   0.000  0.036
L1.d_ord       0.026 -0.003   0.368  0.976
moduli of the eigenvalues of the estimated matrix A: [0.552 0.035]
```

Both deviations are stationary (ADF tests: p-values of the order of $10^{-7}$). The criteria (AIC, BIC) choose **a single lag**. Here is the estimation of the VAR(1) (a single call; `deviations` contains the two deviations, `d_rev` for revenue and `d_ord` for orders):

```python
from statsmodels.tsa.api import VAR
var1 = VAR(deviations).fit(maxlags=1)      # each deviation is regressed on the lags of both deviations
print(var1.params.round(3))
```
<!--output-->
```text
          d_rev  d_ord
const    -0.001 -0.005
L1.d_rev  0.520  0.675
L1.d_ord  0.026 -0.003
```

Reading the coefficients: the revenue deviation of one month influences that of the next month (a coefficient of about $0.52$, like the AR(1) of model C), and it **also predicts** the deviation of the number of orders ($\approx0.68$, p-value $\approx0.04$). The reverse effect (orders $\to$ revenue) is close to zero.

> 📐 **Granger causality.** We say that $x$ **Granger-causes** $y$ if the past of $x$ improves the forecast of $y$ beyond its own past; we test it with an F test on the coefficients of the lags of $x$ in the equation for $y$ (null hypothesis: they are all zero). Here, revenue "precedes" the number of orders ($F=4.41$, $p=0.037$), but not the reverse ($F=0.81$, $p=0.37$); the figure below shows the impulse responses.

```python hide
g1 = var1.test_causality("d_ord", ["d_rev"], kind="f")
g2 = var1.test_causality("d_rev", ["d_ord"], kind="f")
print(f"revenue precedes the number of orders: F = {g1.test_statistic:.2f}, p = {g1.pvalue:.3f}")
print(f"the number of orders precedes revenue: F = {g2.test_statistic:.2f}, p = {g2.pvalue:.3f}")

irf = var1.irf(8)
fig, axes = plt.subplots(1, 2, figsize=(10, 3.4), sharey=False)
for ax, (j, name) in zip(axes, [(0, "shock to the revenue deviation"), (1, "shock to the orders deviation")]):
    ax.plot(range(9), irf.irfs[:, 0, j], "o-", color=BLUE, lw=1.6, ms=4, label="response of revenue")
    ax.plot(range(9), irf.irfs[:, 1, j], "o-", color=ORANGE, lw=1.6, ms=4, label="response of the number of orders")
    ax.axhline(0, color="#898781", lw=0.8)
    ax.set_title(name, fontsize=10)
    ax.set_xlabel("months after the shock")
    ax.grid(True, color="#e1e0d9", lw=0.6)
    ax.spines[["top", "right"]].set_visible(False)
axes[0].legend(fontsize=8)
plt.tight_layout()
plt.savefig("figures/ch04-var-irf.png", bbox_inches="tight")
```
<!--output-->
```text
revenue precedes the number of orders: F = 4.41, p = 0.037
the number of orders precedes revenue: F = 0.81, p = 0.369
```

![Impulse response functions of the VAR(1): a shock of 1 to the revenue deviation (left) passes on to the orders deviation with a larger effect, then fades; a shock to orders (right) has very little effect on revenue.](figures/ch04-var-irf.png)

> ⚠️ **"Granger-causes" does not mean "causes".** The test says only that the past of revenue **helps to forecast** the number of orders. Here, the reason is known, since we made the data: the number of orders is drawn from a Poisson distribution whose mean is the month's revenue divided by 58 (the average order value). The number of orders is therefore a **noisy measurement** of the revenue *of the same month*; since revenue is itself autocorrelated, its past helps to forecast this measurement, and a past number of orders says nothing more about future revenue than past revenue itself does. No "influence" passes from orders to revenue or back from one month to the next: this is **information**, not causality. To talk about causality, you need a study design, not a precedence test (chapter 7).

### 4.4.2 Cointegration: series that drift together

Let us move on to another, more dangerous trap. Two series that both climb **seem** linked, even if they have nothing to do with each other. Take two **independent** random walks (4.1.3), regress one on the other, and look at what the regression of chapter 1 says. We repeated the experiment 1,000 times (figure below):

```python hide
rng = np.random.default_rng(31)
n_sim = 1000
t_stats, r2, dw = [], [], []
for _ in range(n_sim):
    a = np.cumsum(rng.normal(size=100))
    b = np.cumsum(rng.normal(size=100))                      # independent of a by construction
    f = sm.OLS(a, sm.add_constant(b)).fit()
    t_stats.append(f.tvalues[1])
    r2.append(f.rsquared)
    dw.append(sm.stats.durbin_watson(f.resid))
t_stats = np.array(t_stats)
print("regressions of a random walk on ANOTHER, independent one (100 points):")
print("share of slopes 'significant' at 5%:", round(np.mean(np.abs(t_stats) > 1.96), 3), " (we would expect 0.05)")
print("mean R2:", round(np.mean(r2), 3), "| mean Durbin-Watson statistic:", round(np.mean(dw), 3), " (2 = no autocorrelation)")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 3.4))
a = np.cumsum(np.random.default_rng(5).normal(size=100))
b = np.cumsum(np.random.default_rng(6).normal(size=100))
ax1.plot(a, color=BLUE, lw=1.5, label="series 1")
ax1.plot(b, color=ORANGE, lw=1.5, label="series 2")
ax1.set_title("two independent random walks", fontsize=10)
ax1.legend(fontsize=8)
ax2.hist(t_stats, bins=50, color=BLUE, alpha=0.75)
ax2.axvline(-1.96, color=RED, ls="--", lw=1.2)
ax2.axvline(1.96, color=RED, ls="--", lw=1.2)
ax2.set_title("t statistic of the slope, 1,000 regressions", fontsize=10)
ax2.set_xlabel("value of t (dashed lines at ±1.96)")
for ax in (ax1, ax2):
    ax.grid(True, color="#e1e0d9", lw=0.6)
    ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.savefig("figures/ch04-spurious-regression.png", bbox_inches="tight")
```
<!--output-->
```text
regressions of a random walk on ANOTHER, independent one (100 points):
share of slopes 'significant' at 5%: 0.769  (we would expect 0.05)
mean R2: 0.244 | mean Durbin-Watson statistic: 0.172  (2 = no autocorrelation)
```

![Left, two independent random walks: each one drifts for long stretches, as if it had a trend. Right, the t statistics of the slope in 1,000 regressions of this kind: they are far more spread out than Student's t distribution, and a majority cross the ±1.96 thresholds.](figures/ch04-spurious-regression.png)

The result: nearly **four regressions out of five** (76.9%) declare "significant" a link that does not exist (instead of 5%), with a mean $R^2$ of 0.244 and a mean Durbin-Watson statistic of 0.17, which is very low (the residuals are highly autocorrelated). This is **spurious regression** (Granger and Newbold, 1974): when the series are not stationary, the p-values of the regression are **wrong** (the assumptions of chapter 1 no longer hold). A rule of caution: if $R^2$ is larger than the Durbin-Watson statistic, be suspicious.

How do we tell a real relationship from an illusion? With **cointegration**. Two non-stationary series (integrated of order 1) are **cointegrated** if there is a linear combination $y_t-\beta x_t$ that is itself **stationary**: the two series drift, but **they drift together**, like two walkers tied by an elastic rope. A plausible example for the shop: an index of raw material costs ($x_t$, a random walk) and the average selling price ($y_t$), which follows the cost with a temporary gap. We **simulate** them: $x_t$ is a random walk, $y_t=2+1.5\,x_t+u_t$ with $u_t$ an AR(1) with coefficient $0.6$.

The **Engle-Granger method** has two steps: (1) regress $y$ on $x$; (2) test for a **unit root in the residuals** (the ADF test of 4.1.6, with adapted thresholds because the residuals are estimated). If they are stationary, there is cointegration.

```python hide
rng = np.random.default_rng(31)
n = 150
x = np.cumsum(rng.normal(size=n))
u = np.zeros(n)
for t in range(1, n):
    u[t] = 0.6 * u[t - 1] + rng.normal(0, 0.5)
y_coint = 2 + 1.5 * x + u
y_indep = np.cumsum(rng.normal(size=n))                      # a series that has nothing to do with x

for name, series in [("y cointegrated with x", y_coint), ("y independent of x", y_indep)]:
    stat, p, _ = coint(series, x, trend="c")
    print(f"{name:22s}: Engle-Granger statistic = {stat:6.2f} | p-value = {p:.3f}")

reg = sm.OLS(y_coint, sm.add_constant(x)).fit()
print("regression of y on x: constant =", round(reg.params[0], 3), "| slope =", round(reg.params[1], 3), "  (programmed: 2 and 1.5)")
```
<!--output-->
```text
y cointegrated with x : Engle-Granger statistic =  -4.54 | p-value = 0.001
y independent of x    : Engle-Granger statistic =  -2.55 | p-value = 0.257
regression of y on x: constant = 2.118 | slope = 1.494   (programmed: 2 and 1.5)
```

With `statsmodels`, the test takes one line:

```python
from statsmodels.tsa.stattools import coint
stat, p, _ = coint(y_coint, x, trend="c")          # Engle-Granger test; y_coint and x: the two simulated series
print(round(stat, 2), round(p, 3))
```
<!--output-->
```text
-4.54 0.001
```

On our two cointegrated series, the statistic is $-4.54$ ($p=0.001$); for a series independent of $x$, $-2.55$ ($p=0.26$). The regression of $y$ on $x$ gives a constant of $2.118$ and a slope of $1.494$ (programmed: 2 and 1.5).

For the cointegrated series, the test rejects "no cointegration" (p-value close to 0.001) and the estimated slope is very close to 1.5 (cointegration estimators are *super-consistent*: they converge at rate $n$ instead of $\sqrt n$). For the independent series, the test does not reject.

> 📐 **The error correction model.** If $y_t-\beta x_t-c=u_t$ with $u_t=\varphi u_{t-1}+e_t$ stationary ($|\varphi|<1$), then differencing $y_t=\beta x_t+c+u_t$ gives $\Delta y_t=\beta\,\Delta x_t+\Delta u_t=\beta\,\Delta x_t+(\varphi-1)\,u_{t-1}+e_t$. Replacing $u_{t-1}$ by the **deviation from equilibrium** $y_{t-1}-\beta x_{t-1}-c$, we get
> $$\Delta y_t=\gamma\,\Delta x_t+\alpha\,(y_{t-1}-\beta x_{t-1}-c)+e_t,\qquad \gamma=\beta,\quad\alpha=\varphi-1<0.$$
> The coefficient $\alpha$ is the **speed of adjustment**: a fraction $|\alpha|=1-\varphi$ of the deviation from equilibrium is absorbed in each period. Here, we expect $\alpha=-0.4$ and $\gamma=1.5$.

```python hide
gap = (y_coint - reg.params[1] * x - reg.params[0])[:-1]              # deviation from equilibrium at date t-1
dy, dx = np.diff(y_coint), np.diff(x)
ecm = sm.OLS(dy, sm.add_constant(np.column_stack([gap, dx]))).fit()
print(pd.DataFrame({"estimate": ecm.params[1:], "std error": ecm.bse[1:], "theory": [0.6 - 1, 1.5]},
                   index=["alpha (adjustment)", "gamma (immediate effect)"]).round(3).to_string())
```
<!--output-->
```text
                          estimate  std error  theory
alpha (adjustment)          -0.417      0.068    -0.4
gamma (immediate effect)     1.524      0.040     1.5
```

The estimates are close to the theory ($\hat\alpha\approx-0.42$ for $-0.4$; $\hat\gamma\approx1.52$ for $1.5$): about 40% of the gap between the selling price and its equilibrium is absorbed each period, and a rise in cost is passed on to the price at once and in full (one more unit of cost, about 1.5 more units of price).

### 4.4.3 When variability changes: the GARCH model

The models so far assume that the shocks $\varepsilon_t$ have a **constant variance**. Some series violate this assumption blatantly: in finance, calm returns alternate with turbulent periods (**volatility clusters**). This is the case, for example, of an exchange rate that worries the owner when paying a foreign supplier: the daily change in the rate is hard to forecast **on average**, but its *absolute* changes come in clusters.

> 🧭 **The data in this subsection are simulated**: a set of 1,500 "daily returns" (in %) drawn from a GARCH(1,1) model with known parameters (seed 41). We have no real exchange rate series available offline; this is therefore **not** a real history.

The **GARCH(1,1)** model (Bollerslev, 1986) writes the return as $r_t=\mu+\varepsilon_t$, with $\varepsilon_t=\sigma_tz_t$ ($z_t$ distributed as $\mathcal N(0,1)$) and a variance that **evolves**:

$$\sigma_t^2=\omega+\alpha\,\varepsilon_{t-1}^2+\beta\,\sigma_{t-1}^2.$$

A big shock yesterday (large $\varepsilon_{t-1}^2$) increases today's variance (the $\alpha$ term), and the variance is persistent (the $\beta$ term).

> 📐 **Unconditional variance.** If $\alpha+\beta<1$, the long-run mean variance exists: taking the expected value of the equation (with $\mathbb E[\varepsilon_{t-1}^2]=\mathbb E[\sigma_{t-1}^2]=\sigma^2$), we get $\sigma^2=\omega+(\alpha+\beta)\sigma^2$, hence $\sigma^2=\dfrac{\omega}{1-\alpha-\beta}$. The quantity $\alpha+\beta$ measures the **persistence** of volatility.

> 💡 **Worked by hand.** With $\omega=0.05$, $\alpha=0.10$, $\beta=0.85$: the long-run variance is $0.05/(1-0.95)=1$. If yesterday's return deviated from its mean by $\varepsilon_{t-1}=3$ (a shock of 3 standard deviations) while the variance was 1, today's variance will be $0.05+0.10\times9+0.85\times1=1.8$: almost double, in one go.

```python hide
omega, alpha, beta, mu = 0.05, 0.10, 0.85, 0.02
print("long-run variance:", round(omega / (1 - alpha - beta), 3), "| variance after a shock of 3:", round(omega + alpha * 9 + beta * 1, 3))

rng = np.random.default_rng(41)
n = 1500
sig2 = np.zeros(n)
r = np.zeros(n)
sig2[0] = omega / (1 - alpha - beta)
for t in range(n):
    if t > 0:
        sig2[t] = omega + alpha * (r[t - 1] - mu) ** 2 + beta * sig2[t - 1]
    r[t] = mu + np.sqrt(sig2[t]) * rng.normal()

print("(excess) kurtosis of the returns:", round(pd.Series(r).kurt(), 2), "(0 for a normal distribution)")
print("Ljung-Box (10 lags) on the returns: p =", round(float(acorr_ljungbox(r, lags=[10])["lb_pvalue"].iloc[0]), 4))
print("Ljung-Box (10 lags) on the squares: p =", f"{float(acorr_ljungbox((r - r.mean()) ** 2, lags=[10])['lb_pvalue'].iloc[0]):.1e}")
print("ARCH-LM test (5 lags)             : p =", f"{het_arch(r - r.mean(), nlags=5)[1]:.1e}")
```
<!--output-->
```text
long-run variance: 1.0 | variance after a shock of 3: 1.8
(excess) kurtosis of the returns: 0.25 (0 for a normal distribution)
Ljung-Box (10 lags) on the returns: p = 0.0019
Ljung-Box (10 lags) on the squares: p = 4.7e-22
ARCH-LM test (5 lags)             : p = 1.1e-08
```

The returns themselves have, by construction, **no** memory in their mean; their **squares** (the variance) have a lot: the Ljung-Box test applied to the squares, and the ARCH-LM test (which regresses $\varepsilon_t^2$ on its lags), massively reject the constant variance hypothesis (p-values of the order of $10^{-22}$ and $10^{-8}$); the excess kurtosis of the returns is modest (0.25). Notice that the Ljung-Box test applied to the raw returns *also* rejects (p-value of about 0.002), although there is no memory in the mean: this test assumes a constant variance, and it is itself disturbed when the variance is not constant. One more reason to test the squares. Let us fit the GARCH(1,1) with the `arch` library:

```python
from arch import arch_model
fit = arch_model(r, mean="Constant", vol="GARCH", p=1, q=1).fit(disp="off")      # r: the 1,500 returns
```

```python hide-code
res = pd.DataFrame({"programmed": [mu, omega, alpha, beta], "estimated": fit.params.values, "std error": fit.std_err.values},
                   index=["mu", "omega", "alpha", "beta"])
print(res.round(3).to_string())
```
<!--output-->
```text
       programmed  estimated  std error
mu           0.02      0.010      0.024
omega        0.05      0.041      0.013
alpha        0.10      0.070      0.014
beta         0.85      0.891      0.020
```

```python hide
a_hat, b_hat, w_hat = fit.params["alpha[1]"], fit.params["beta[1]"], fit.params["omega"]
print("\npersistence alpha + beta:", round(a_hat + b_hat, 3), "(programmed 0.95) | estimated long-run variance:", round(w_hat / (1 - a_hat - b_hat), 3), "(programmed 1)")

fv = fit.forecast(horizon=20).variance.iloc[-1].values
print("variance forecast at horizons 1, 5, 10 and 20 days:", fv[[0, 4, 9, 19]].round(3))
z = fit.resid / fit.conditional_volatility
print("diagnostic: Ljung-Box of the SQUARED standardized residuals, p =", round(float(acorr_ljungbox(z ** 2, lags=[10])["lb_pvalue"].iloc[0]), 3))
```
<!--output-->
```text

persistence alpha + beta: 0.961 (programmed 0.95) | estimated long-run variance: 1.054 (programmed 1)
variance forecast at horizons 1, 5, 10 and 20 days: [0.735 0.782 0.83  0.903]
diagnostic: Ljung-Box of the SQUARED standardized residuals, p = 0.548
```

The estimates come close to the true values, with gaps of up to about two standard errors ($\alpha$ is underestimated by about two standard errors, $\beta$ overestimated by as much: they play similar roles, like $\varphi$ and $\theta$ in 4.2.3, and their errors offset each other). It is the **persistence** $\alpha+\beta$ (0.961 for 0.95) that is well estimated. After the fit, the squared standardized residuals no longer have any memory: the model has absorbed the volatility clustering. The variance forecast **climbs slowly back to its long-run value** (from about 0.74 at one day to 0.90 at twenty days, for a target of 1.05): like the forecast of an AR(1) (4.3.1), it returns to its mean, but slowly, because the persistence is close to 1.

```python hide
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 5.4), sharex=True)
ax1.plot(r, color=BLUE, lw=0.7)
ax1.set_ylabel("return (%)")
ax2.plot(np.sqrt(sig2), color="#898781", lw=1.6, label="programmed volatility")
ax2.plot(fit.conditional_volatility, color=ORANGE, lw=1.2, label="volatility estimated by the GARCH")
ax2.set_ylabel("conditional standard deviation")
ax2.set_xlabel("day")
ax2.legend(loc="upper right", fontsize=8)
for ax in (ax1, ax2):
    ax.grid(True, color="#e1e0d9", lw=0.6)
    ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.savefig("figures/ch04-garch.png", bbox_inches="tight")
```

![Simulated returns (top), with calm and turbulent periods, and conditional volatility (bottom): the programmed volatility (gray) and the one estimated by the GARCH (orange) almost coincide.](figures/ch04-garch.png)

> ⚠️ **What GARCH models, and what it does not.** It forecasts the **variance** (hence uncertainty, forecast intervals, risk), not the level. It is fundamental in financial risk management (volume V will come back to it). Its validity rests on the distribution assumed for the $z_t$ (here normal); on real data, the tails are often heavier, and we use a Student distribution.

> 📒 **Practice.** Workbook, chapter 4: exercises 4.11 and 4.12.

> ✅ **Key takeaways.**
> - A **VAR($p$)** regresses each series on the lags of **all** the series; it is stationary if the eigenvalues of the (companion) matrix have modulus $<1$; **impulse responses** follow the spread of a shock.
> - **Granger causality** is predictive precedence, **not** causality.
> - **Regression between non-stationary series is misleading**: about four times out of five, two independent random walks look "significantly" linked. Be suspicious when $R^2>$ Durbin-Watson.
> - **Cointegration**: two integrated series with a stationary combination; Engle-Granger test; the **error correction model** has adjustment coefficient $\alpha=\varphi-1$.
> - **GARCH(1,1)**: $\sigma_t^2=\omega+\alpha\varepsilon_{t-1}^2+\beta\sigma_{t-1}^2$; long-run variance $\omega/(1-\alpha-\beta)$; it models clustered volatility. Returns have little memory, their **squares** a lot.
