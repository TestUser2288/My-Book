## 4.2 ARIMA and seasonal models

> 💡 **Intuition.** A time series is a chain: what happens today depends a little on what happened yesterday, and a little on recent **surprises**. ARIMA models turn these two ideas into two building blocks. The **AR** block (*autoregressive*) says: "today's value is an echo of yesterday's". The **MA** block (*moving average*) says: "today's value keeps a trace of yesterday's shocks". We assemble them, add differencing (the **I**, for *integrated*) and a seasonal version, and we get the most widely used family in statistical forecasting.

We start with the blocks on **simulated** series, where the truth is known, to understand what each model produces and how to recognize it. Then we apply them to the shop's sales.

### 4.2.1 The two building blocks: AR and MA

From here on, $\varepsilon_t$ denotes a **white noise** (4.1.5), the "surprises" of the month: independent, centered shocks with variance $\sigma^2$.

- **AR(1)**: $\;Y_t=\varphi\,Y_{t-1}+\varepsilon_t$. Today's value is a fraction $\varphi$ of yesterday's, plus a surprise. If $\varphi=0.7$, 70% of yesterday's level "survives" today.
- **AR($p$)**: $\;Y_t=\varphi_1Y_{t-1}+\dots+\varphi_pY_{t-p}+\varepsilon_t$ (a regression on its own $p$ past values).
- **MA(1)**: $\;Y_t=\varepsilon_t+\theta\,\varepsilon_{t-1}$. Today's value is today's surprise plus a fraction $\theta$ of yesterday's. The effect of a shock therefore lasts **exactly one more step**, then disappears.
- **MA($q$)**: $\;Y_t=\varepsilon_t+\theta_1\varepsilon_{t-1}+\dots+\theta_q\varepsilon_{t-q}$.

> 💡 **Two different memories.** In an AR, a shock **propagates forever** while fading (the day before yesterday influenced yesterday, which influences today, and so on). In an MA($q$), a shock has an effect **limited** to $q$ steps. Think of an AR as a bell that keeps ringing, and of an MA as a rubber stamp that leaves a mark for a fixed time.

How do we recognize one or the other in data? By their **signatures** in the autocorrelation (ACF) and partial autocorrelation (PACF) of 4.1.4:

| Model | ACF | PACF |
|---|---|---|
| AR($p$) | decays gradually (geometrically) | **cuts off after lag $p$** |
| MA($q$) | **cuts off after lag $q$** | decays gradually |
| ARMA($p,q$) | decays gradually | decays gradually |

Here are these signatures for three models: AR(1) with $\varphi=0.7$, AR(2) with $\varphi_1=0.5$ and $\varphi_2=0.3$, MA(1) with $\theta=0.7$. The bars are the **theoretical** autocorrelations of the model; the red dots are those of a simulated trajectory of 500 points.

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
from statsmodels.tsa.arima_process import ArmaProcess, arma_acf, arma_pacf
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.statespace.sarimax import SARIMAX
from statsmodels.tsa.stattools import acf, pacf
from statsmodels.stats.diagnostic import acorr_ljungbox

BLUE, ORANGE, AQUA, VIOLET, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#e34948"
sim_models = {"AR(1), phi = 0.7": ([1, -0.7], [1]),
              "AR(2), phi = (0.5, 0.3)": ([1, -0.5, -0.3], [1]),
              "MA(1), theta = 0.7": ([1], [1, 0.7])}      # statsmodels convention: polynomials in B, AR with a minus sign

fig, axes = plt.subplots(2, 3, figsize=(11, 5.2), sharey=True)
for j, (name, (ar, ma)) in enumerate(sim_models.items()):
    x = ArmaProcess(ar, ma).generate_sample(500, distrvs=np.random.default_rng(10 + j).standard_normal)
    for i, (theo, emp, title, c) in enumerate([(arma_acf(ar, ma, 13), acf(x, nlags=12, fft=False), "ACF", BLUE),
                                               (arma_pacf(ar, ma, 13), pacf(x, nlags=12, method="ols"), "PACF", ORANGE)]):
        ax = axes[i, j]
        ax.vlines(np.arange(13), 0, theo, color=c, lw=2, alpha=0.55)
        ax.plot(np.arange(13), emp, "o", color=RED, ms=3.5)
        ax.axhline(0, color="#898781", lw=0.8)
        ax.axhspan(-1.96 / np.sqrt(500), 1.96 / np.sqrt(500), color=c, alpha=0.10, lw=0)
        ax.set_title(f"{title} - {name}", fontsize=9.5)
        if i == 1:
            ax.set_xlabel("lag")
plt.tight_layout()
plt.savefig("figures/ch04-signatures.png", bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Theoretical (bars) and empirical (red dots, 500 simulated observations) signatures: the AR(1) has an ACF that decays and a PACF that stops at lag 1; the AR(2) has a PACF that stops at lag 2; the MA(1) has an ACF that stops at lag 1 and a PACF that decays.](figures/ch04-signatures.png)

The signatures of the table show up clearly: the PACF of the AR(1) has a single bar, that of the AR(2) has two, and the ACF of the MA(1) has only one. Remember this figure: **it is the tool for identifying models** that we will use in 4.2.4.

### 4.2.2 The AR(1) and the MA(1) in depth

#### The AR(1): stationarity, variance, autocorrelations

> 📐 **Proposition.** Let $Y_t=\varphi Y_{t-1}+\varepsilon_t$ with $|\varphi|<1$. Then the series has the representation $Y_t=\sum_{j=0}^{\infty}\varphi^j\varepsilon_{t-j}$, it is stationary, with mean $0$ and variance $\gamma(0)=\dfrac{\sigma^2}{1-\varphi^2}$, and its autocorrelation is $\rho(k)=\varphi^{k}$.
>
> **Proof.** Replacing $Y_{t-1}$ by $\varphi Y_{t-2}+\varepsilon_{t-1}$, then $Y_{t-2}$, and so on, we get $Y_t=\varepsilon_t+\varphi\varepsilon_{t-1}+\varphi^2\varepsilon_{t-2}+\dots$. The series $\sum\varphi^{2j}$ converges if and only if $|\varphi|<1$, to $1/(1-\varphi^2)$. Since the $\varepsilon$ are uncorrelated, $\operatorname{Var}(Y_t)=\sigma^2\sum_j\varphi^{2j}=\sigma^2/(1-\varphi^2)$, which does not depend on $t$; the mean is zero. For the autocovariance, multiply the equation by $Y_{t-k}$ ($k\ge1$) and take the expected value: $\gamma(k)=\varphi\,\gamma(k-1)$ (because $\varepsilon_t$ is uncorrelated with $Y_{t-k}$). So $\gamma(k)=\varphi^k\gamma(0)$ and $\rho(k)=\varphi^k$. $\blacksquare$
>
> If $|\varphi|\ge1$, the sum diverges: the series is **not stationary** (for $\varphi=1$, it is the random walk of 4.1.3; for $|\varphi|>1$, it explodes).

> 💡 **Worked by hand.** With $\varphi=0.5$ and $\sigma=1$: $\gamma(0)=1/(1-0.25)=1.333$; $\rho(1)=0.5$, $\rho(2)=0.25$, $\rho(3)=0.125$. The memory is halved at each step, and a shock from three months ago has only 12.5% of its influence left.

```python hide
ar, ma = [1, -0.5], [1]
print("theoretical autocorrelations of the AR(1), phi = 0.5:", arma_acf(ar, ma, 4).round(4))
x = ArmaProcess(ar, ma).generate_sample(200000, distrvs=np.random.default_rng(3).standard_normal)
print("variance: theory", round(1 / (1 - 0.25), 3), "| simulation", round(x.var(), 3))
print("simulated autocorrelations (lags 1 to 3):", np.round([np.corrcoef(x[:-k], x[k:])[0, 1] for k in (1, 2, 3)], 3))
```
<!--output-->
```text
theoretical autocorrelations of the AR(1), phi = 0.5: [1.    0.5   0.25  0.125]
variance: theory 1.333 | simulation 1.328
simulated autocorrelations (lags 1 to 3): [0.498 0.248 0.125]
```

A simulation of 200,000 points confirms it: a variance of 1.328 (theory: 1.333) and autocorrelations of 0.498, 0.248 and 0.125 at lags 1 to 3.

What does the condition $|\varphi|<1$ become for an AR($p$)? We write the equation with the **lag operator** $B$ (defined by $BY_t=Y_{t-1}$): $\varphi(B)Y_t=\varepsilon_t$ with $\varphi(z)=1-\varphi_1z-\dots-\varphi_pz^p$. The series is stationary if and only if **all the roots of the polynomial $\varphi(z)$ lie outside the unit circle** ($|z|>1$). For the AR(1), the only root is $z=1/\varphi$, and $|1/\varphi|>1\iff|\varphi|<1$: we recover the condition. Let us check two AR(2) models: for $\varphi=(0.5,\,0.3)$, the roots have moduli 2.84 and 1.17 (both greater than 1: stationary); for $\varphi=(0.5,\,0.6)$, they have moduli 1.77 and 0.94 (**not stationary**).

```python hide
for name, (phi1, phi2) in {"phi = (0.5, 0.3)": (0.5, 0.3), "phi = (0.5, 0.6)": (0.5, 0.6)}.items():
    roots = np.roots([-phi2, -phi1, 1])                     # polynomial 1 - phi1 z - phi2 z^2
    verdict = "stationary" if np.all(np.abs(roots) > 1) else "NOT stationary"
    print(f"AR(2) {name}: moduli of the roots = {np.abs(roots).round(3)}  ->  {verdict}")
```
<!--output-->
```text
AR(2) phi = (0.5, 0.3): moduli of the roots = [2.84  1.174]  ->  stationary
AR(2) phi = (0.5, 0.6): moduli of the roots = [1.773 0.94 ]  ->  NOT stationary
```

The second model has a root of modulus $0.94<1$: its trajectory diverges, even though each coefficient "looks reasonable".

#### The MA(1): autocorrelation and invertibility

> 📐 **Proposition.** For $Y_t=\varepsilon_t+\theta\varepsilon_{t-1}$: $\gamma(0)=\sigma^2(1+\theta^2)$, $\gamma(1)=\theta\sigma^2$, $\gamma(k)=0$ for $k\ge2$. So $\rho(1)=\dfrac{\theta}{1+\theta^2}$ and $\rho(k)=0$ beyond. An MA is always stationary.
>
> **Proof.** $\operatorname{Var}(Y_t)=\sigma^2+\theta^2\sigma^2$. And $\operatorname{Cov}(Y_t,Y_{t-1})=\operatorname{Cov}(\varepsilon_t+\theta\varepsilon_{t-1},\varepsilon_{t-1}+\theta\varepsilon_{t-2})=\theta\sigma^2$ (only the term $\theta\varepsilon_{t-1}\cdot\varepsilon_{t-1}$ survives). $\blacksquare$

A surprising subtlety: **two values of $\theta$ give exactly the same autocorrelation**, because $\theta/(1+\theta^2)$ is unchanged when we replace $\theta$ by $1/\theta$. For $\theta=0.5$ as for $\theta=2$, we have $\rho(1)=0.4$ (a program confirms it).

```python hide
for th in (0.5, 2.0):
    print(f"theta = {th}: rho(1) = {arma_acf([1], [1, th], 3)[1]:.3f}  (formula: {th / (1 + th ** 2):.3f})")
```
<!--output-->
```text
theta = 0.5: rho(1) = 0.400  (formula: 0.400)
theta = 2.0: rho(1) = 0.400  (formula: 0.400)
```

The data therefore cannot tell the two apart. By convention, we keep the one that is **invertible**: $|\theta|<1$. Why? An invertible MA(1) can be rewritten as $\varepsilon_t=\sum_{j\ge0}(-\theta)^jY_{t-j}$: we can **reconstruct past shocks from the observations**, which is essential for estimating and forecasting. If $|\theta|>1$, this sum diverges. The condition is the same as for the AR, on the MA side: the roots of $\theta(z)=1+\theta_1z+\dots$ must lie outside the unit circle.

### 4.2.3 ARMA, ARIMA and SARIMA

Let us assemble the blocks. With the lag operator $B$:

- **ARMA($p,q$)**: $\varphi(B)\,Y_t=\theta(B)\,\varepsilon_t$.
- **ARIMA($p,d,q$)**: first apply $d$ differences: $\varphi(B)(1-B)^d\,Y_t=\theta(B)\,\varepsilon_t$. The "I" means that we must *integrate* $d$ times to get back from the differenced series to $Y$.
- **SARIMA($p,d,q)(P,D,Q)_s$**: add **seasonal** blocks and differences, of period $s$ ($s=12$ for monthly data):
$$\varphi(B)\,\Phi(B^s)\,(1-B)^d(1-B^s)^D\,Y_t=\theta(B)\,\Theta(B^s)\,\varepsilon_t.$$

> 📐 **The "airline model".** The SARIMA$(0,1,1)(0,1,1)_{12}$, made popular by Box and Jenkins on airline passenger data, is written $(1-B)(1-B^{12})Y_t=(1+\theta B)(1+\Theta B^{12})\varepsilon_t$. Expanding, $Y_t-Y_{t-1}-Y_{t-12}+Y_{t-13}=\varepsilon_t+\theta\varepsilon_{t-1}+\Theta\varepsilon_{t-12}+\theta\Theta\varepsilon_{t-13}$. The left-hand side compares the current month with the previous month, **and** compares that change with the change observed one year earlier. With only two parameters, this model describes a trend, a slowly evolving season, and noise: it is the natural starting point for monthly series.

#### How do we estimate these models?

For an AR(1), it is a regression. Estimating $\varphi$ amounts to regressing $y_t$ on $y_{t-1}$ by least squares (the *conditional least squares* method), which gives $\hat\varphi=\sum y_ty_{t-1}/\sum y_{t-1}^2$ for a centered series. For models with an MA part, the shocks $\varepsilon_t$ are not observed, and we maximize the **Gaussian likelihood**: at each date, we compute the one-step forecast, and we assume that the forecast error follows a normal distribution; the likelihood is the product of these densities. The recursive calculation uses the **Kalman filter**, which we will see in 4.5. On a simulated AR(1) of 300 points (true $\varphi=0.7$), least squares gives $0.712$ and maximum likelihood $0.710$.

```python hide
x = ArmaProcess([1, -0.7], [1]).generate_sample(300, distrvs=np.random.default_rng(21).standard_normal)
phi_ls = (x[1:] * x[:-1]).sum() / (x[:-1] ** 2).sum()           # least squares (the series is centered in theory)
phi_ml = ARIMA(x, order=(1, 0, 0), trend="n").fit().params[0]    # maximum likelihood
print("true value: 0.7 | least squares:", round(phi_ls, 4), "| maximum likelihood:", round(phi_ml, 4))
```
<!--output-->
```text
true value: 0.7 | least squares: 0.7119 | maximum likelihood: 0.7097
```

The two estimates are very close to each other (a gap of about 0.002) and to the true value. What about their **precision**? A classic result (Kendall, 1954) says that the least squares estimator of an AR(1) is **biased toward zero**: $\mathbb E[\hat\varphi]\approx\varphi-\dfrac{1+3\varphi}{n}$. A simulation of 4,000 series of 100 points with $\varphi=0.6$ gives a mean estimate of $0.571$ (the formula predicts $0.572$), with a standard deviation of $0.084$.

```python hide
rng = np.random.default_rng(11)
estimates = []
for _ in range(4000):
    e = rng.normal(size=150)
    s = np.zeros(150)
    for t in range(1, 150):
        s[t] = 0.6 * s[t - 1] + e[t]
    s = s[50:]                                     # discard 50 "warm-up" points
    d = s - s.mean()
    estimates.append((d[1:] * d[:-1]).sum() / (d[:-1] ** 2).sum())
print("phi = 0.6, n = 100: mean of the estimates =", round(np.mean(estimates), 4),
      "| formula 0.6 - (1 + 3 x 0.6)/100 =", round(0.6 - (1 + 3 * 0.6) / 100, 4),
      "| standard deviation =", round(np.std(estimates), 3))
```
<!--output-->
```text
phi = 0.6, n = 100: mean of the estimates = 0.571 | formula 0.6 - (1 + 3 x 0.6)/100 = 0.572 | standard deviation = 0.084
```

The bias is small (about $-0.03$ for $n=100$) but real: with little data, an estimated AR looks **less persistent** than it is. Now let us study an ARMA(1,1) ($\varphi=0.6$, $\theta=0.4$): on a series of 500 points, the estimation gives $\hat\varphi=0.58$ (standard error $0.04$) and $\hat\theta=0.45$ (standard error $0.05$); over 200 series of 200 points, the mean estimates are $0.59$ and $0.41$, with a standard deviation of $0.08$ for each.

```python hide
x = ArmaProcess([1, -0.6], [1, 0.4]).generate_sample(500, distrvs=np.random.default_rng(12).standard_normal)
fitted = ARIMA(x, order=(1, 0, 1), trend="n").fit()
print(pd.DataFrame({"estimate": fitted.params, "std error": fitted.bse}, index=["phi", "theta", "sigma2"]).round(3))
print()
trials = []
for k in range(200):
    s = ArmaProcess([1, -0.6], [1, 0.4]).generate_sample(200, distrvs=np.random.default_rng(1000 + k).standard_normal)
    trials.append(ARIMA(s, order=(1, 0, 1), trend="n").fit().params[:2])
trials = np.array(trials)
print("200 series of 200 points: mean of the estimates (phi, theta) =", trials.mean(0).round(3),
      "| standard deviation =", trials.std(0).round(3))
```
<!--output-->
```text
        estimate  std error
phi        0.582      0.044
theta      0.447      0.053
sigma2     0.951      0.062

200 series of 200 points: mean of the estimates (phi, theta) = [0.591 0.408] | standard deviation = [0.076 0.08 ]
```

On the series of 500 points, the estimates are close to the true values (0.6 and 0.4), within their margins of error. Over 200 series of 200 points, the mean is close to the truth, but the **spread** is large (about 0.08 for each parameter): estimating the two parameters of an ARMA is clearly more uncertain than estimating an AR alone, because $\varphi$ and $\theta$ play similar roles.

> ⚠️ **A classic pitfall: redundancy.** An ARMA(1,1) with $\theta=-\varphi$ (the MA is the "opposite" of the AR) simplifies: $(1-\varphi B)Y_t=(1-\varphi B)\varepsilon_t$ gives $Y_t=\varepsilon_t$. When the two roots are almost equal, the parameters are no longer identifiable. If your model estimates $\varphi\approx0.9$ and $\theta\approx-0.9$, it is probably too big: **simplify**.

### 4.2.4 The Box-Jenkins method applied to the shop's sales

Box and Jenkins proposed a four-step cycle: **(1) identify** the structure from the ACF and the PACF, **(2) estimate** the parameters, **(3) diagnose** the residuals and, if all is well, **(4) forecast**. Let us apply it to our training series (96 months, in logarithms).

**Step 1: make the series stationary.** According to 4.1.6, the series has a trend and a season. The two differences ($d=1$ and $D=1$, $s=12$) remove a **stochastic** trend and season. Let us look at what is left:

```python hide
sales = pd.read_csv("data/monthly_sales.csv", parse_dates=["month"]).set_index("month")
sales.index.freq = "MS"
y = np.log(sales["revenue"])
train, test = y[:"2023-12"], y["2024-01":]
X = sales[["promo", "covid"]].astype(float)
Xtr = X[:"2023-12"]

def plot_acf(ax, values, n, title, color=BLUE):
    k = np.arange(len(values))
    ax.vlines(k, 0, values, color=color, lw=2)
    ax.plot(k, values, "o", color=color, ms=3.5)
    ax.axhline(0, color="#898781", lw=0.8)
    b = 1.96 / np.sqrt(n)
    ax.axhspan(-b, b, color=color, alpha=0.10, lw=0)
    ax.set_title(title)
    ax.set_xlabel("lag (months)")
    ax.set_ylim(-1, 1)

w = train.diff().diff(12).dropna()
print("differenced series (1 and 12):", len(w), "observations; confidence band +/-", round(1.96 / np.sqrt(len(w)), 3))
print("ACF  lags 1 to 14:", acf(w, nlags=14, fft=False)[1:].round(2))
print("PACF lags 1 to 14:", pacf(w, nlags=14, method="ols")[1:].round(2))

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 3.4))
plot_acf(ax1, acf(w, nlags=24, fft=False), len(w), "ACF of the differenced series (1 and 12)")
plot_acf(ax2, pacf(w, nlags=24, method="ols"), len(w), "PACF of the differenced series (1 and 12)", ORANGE)
plt.tight_layout()
plt.savefig("figures/ch04-acf-diff.png", bbox_inches="tight")
```
<!--output-->
```text
differenced series (1 and 12): 83 observations; confidence band +/- 0.215
ACF  lags 1 to 14: [-0.01 -0.12  0.   -0.23 -0.17 -0.08  0.15  0.02  0.04  0.14 -0.03 -0.43
 -0.02 -0.01]
PACF lags 1 to 14: [-0.01 -0.12  0.   -0.25 -0.19 -0.18  0.09 -0.08 -0.02  0.06  0.01 -0.5
 -0.02 -0.14]
```

![ACF and PACF of the differenced series (first difference and seasonal difference): a clear negative bar at lag 12 in both plots; the other bars stay within the band or barely touch it.](figures/ch04-acf-diff.png)

**Reading.** The differenced series no longer has any long-term memory. Only **one clear structure** remains: a strong negative bar at lag 12 in the ACF (about $-0.43$) and in the PACF (about $-0.50$). According to the table in 4.2.1, an ACF that stops at lag 12 (a single seasonal spike) suggests a **seasonal MA of order 1** ($Q=1$). At short lags (1 to 3), nothing leaves the band; lag 4 barely crosses it (one bar out of fourteen: do not over-interpret it). The non-seasonal part is therefore modest, perhaps nonexistent. So we start from the airline model, SARIMA$(0,1,1)(0,1,1)_{12}$, and its neighbors.

**Step 2: estimate, with explanatory variables.** We know that there was an accident (COVID) and that there were promotions. We add them as **explanatory variables** (*exogenous*): the model becomes a regression whose errors follow a SARIMA. (We detail this idea in 4.2.5.) Let us fit a small grid of models with $d=1$, $D=1$, $p,q\in\{0,1,2\}$ and $Q\in\{0,1\}$, and compare them by **AIC** and **BIC** (chapter 1, section 1.4: these criteria measure the fit while penalizing complexity; smaller = better).

```python hide-code
import itertools

rows = []
for p, q, Q in itertools.product((0, 1, 2), (0, 1, 2), (0, 1)):
    m = SARIMAX(train, exog=Xtr, order=(p, 1, q), seasonal_order=(0, 1, Q, 12)).fit(disp=False, maxiter=200)
    rows.append({"p": p, "q": q, "Q": Q, "AIC": m.aic, "BIC": m.bic, "converged": m.mle_retvals["converged"]})
grid = pd.DataFrame(rows).sort_values("AIC").reset_index(drop=True)
print("the 8 best models by AIC (d = 1, D = 1, s = 12):")
print(grid.head(8).round(1).to_string())
print()
print("all converged:", bool(grid["converged"].all()), "| best by BIC: (p, q, Q) =", tuple(grid.sort_values("BIC").iloc[0][["p", "q", "Q"]].astype(int)))
```
<!--output-->
```text
the 8 best models by AIC (d = 1, D = 1, s = 12):
   p  q  Q    AIC    BIC  converged
0  1  1  1 -176.7 -162.2       True
1  2  1  1 -175.5 -158.6       True
2  1  2  1 -175.5 -158.6       True
3  0  2  1 -173.3 -158.8       True
4  2  2  1 -172.9 -153.5       True
5  2  0  1 -166.4 -151.9       True
6  0  1  1 -165.9 -153.8       True
7  0  0  1 -164.7 -155.1       True

all converged: True | best by BIC: (p, q, Q) = (1, 1, 1)
```

The model SARIMAX$(1,1,1)(0,1,1)_{12}$ comes first by both AIC and BIC. Here is its fit (`Xtr` contains the columns `promo` and `covid` for the training period) and its coefficients:

```python
mod_A = SARIMAX(train, exog=Xtr, order=(1, 1, 1), seasonal_order=(0, 1, 1, 12)).fit(disp=False)
print(mod_A.summary().tables[1])
```
<!--output-->
```text
==============================================================================
                 coef    std err          z      P>|z|      [0.025      0.975]
------------------------------------------------------------------------------
promo          0.1061      0.022      4.887      0.000       0.064       0.149
covid         -0.5371      0.037    -14.464      0.000      -0.610      -0.464
ar.L1          0.5583      0.115      4.870      0.000       0.334       0.783
ma.L1         -0.9919      0.331     -3.001      0.003      -1.640      -0.344
ma.S.L12      -0.8889      0.262     -3.389      0.001      -1.403      -0.375
sigma2         0.0047      0.002      2.383      0.017       0.001       0.009
==============================================================================
```

> ⚠️ **Both MA coefficients are close to $-1$: a warning sign.** `ma.L1` is about $-0.99$ and `ma.S.L12` about $-0.89$, with very large uncertainties (standard errors of about $0.3$). Remember the over-differencing of 4.1.6: differencing a series that did not need it creates an MA whose coefficient is $-1$. A non-seasonal MA close to $-1$ suggests that the **first difference** is one too many (the trend would be **deterministic**, a straight line, and not an accumulation of shocks); a **seasonal** MA close to $-1$ suggests that the **seasonal difference** is too (the season would be **deterministic**: the same profile every year, fixed once and for all, and not a profile that evolves). The model has found the best fit *among differenced models*, but its own coefficients tell us that it is compensating for excessive differencing. We will put this hypothesis to the test in 4.2.7.

### 4.2.5 Explanatory variables: regression with ARMA errors

The model that `SARIMAX` has just fitted is a **regression with ARIMA errors**:

$$\log y_t=\beta_1\,\text{promo}_t+\beta_2\,\text{covid}_t+\eta_t,\qquad \eta_t\sim\text{SARIMA}(1,1,1)(0,1,1)_{12}.$$

The explanatory variables enter **in levels** (not differenced), and the ARIMA describes what is left. This is the right way to combine a regression (chapter 1) with memory over time: if we ignored the memory of the errors, the standard errors of the regression would be wrong (volume I, section 2.4, assumes independence).

The coefficients read as percentages, since the dependent variable is a logarithm: a coefficient $\beta$ corresponds to a factor $e^\beta$, that is a change of $100\,(e^\beta-1)\,\%$. Here, the promotion corresponds to $+11.2\%$ (95% interval: from $+6.6$ to $+16.0\%$) and COVID to $-41.6\%$ (from $-45.7$ to $-37.1\%$).

```python hide
for name in ("promo", "covid"):
    b = mod_A.params[name]
    lo, hi = mod_A.conf_int().loc[name]
    print(f"{name:6s}: coefficient = {b:+.3f}  ->  effect = {100 * (np.exp(b) - 1):+.1f}%   (95% CI: {100 * (np.exp(lo) - 1):+.1f}% to {100 * (np.exp(hi) - 1):+.1f}%)")
```
<!--output-->
```text
promo : coefficient = +0.106  ->  effect = +11.2%   (95% CI: +6.6% to +16.0%)
covid : coefficient = -0.537  ->  effect = -41.6%   (95% CI: -45.7% to -37.1%)
```

A promotion is associated with sales about 11% higher in the month when it takes place, and the four COVID months with sales about 42% lower, all else being equal. Without these two variables, the model would have had to "explain" COVID as noise, which would have degraded all the parameters: the AIC goes from $-98.1$ without explanatory variables to $-176.7$ with them, and the estimated standard deviation of the shocks from $0.107$ to $0.068$.

```python hide
without = SARIMAX(train, order=(1, 1, 1), seasonal_order=(0, 1, 1, 12)).fit(disp=False)
print("AIC without explanatory variables:", round(without.aic, 1), "| with promo and COVID:", round(mod_A.aic, 1))
print("estimated standard deviation of the shocks (sigma): without =", round(np.sqrt(without.params['sigma2']), 3), "| with =", round(np.sqrt(mod_A.params['sigma2']), 3))
```
<!--output-->
```text
AIC without explanatory variables: -98.1 | with promo and COVID: -176.7
estimated standard deviation of the shocks (sigma): without = 0.107 | with = 0.068
```

> 💡 **Explanatory variables must be known in order to forecast.** To forecast 2026, we will have to supply the future value of `promo` (promotions are decided by the owner: we can assume they are known, or reason in scenarios) and of `covid` (zero). An explanatory variable whose future is unknown cannot be used as it stands: we would have to forecast it too.

### 4.2.6 Residual diagnostics

A model is not finished once it is fitted: we must check that it has **explained everything**, meaning that its residuals look like Gaussian white noise. We look at four things: the residuals over time (no structure, stable variance), the ACF of the residuals (no bar outside the band), normality (histogram and QQ plot) and the Ljung-Box test. The first residuals of a SARIMA with differences (here 13) are meaningless (they serve to initialize the calculation): we ignore them.

```python hide
res = mod_A.resid.iloc[13:]                       # ignore the first 13 (initialization of the differences)
sig = res.std()
fig, axes = plt.subplots(2, 2, figsize=(11, 6))
axes[0, 0].plot(res.index, res / sig, color=BLUE, lw=1.2)
axes[0, 0].axhline(0, color="#898781", lw=0.8)
axes[0, 0].set_title("Standardized residuals")
axes[0, 1].hist(res / sig, bins=18, density=True, color=BLUE, alpha=0.7)
xs = np.linspace(-4, 4, 200)
axes[0, 1].plot(xs, stats.norm.pdf(xs), color=ORANGE, lw=2)
axes[0, 1].set_title("Histogram and normal distribution")
sm.qqplot(res / sig, line="45", ax=axes[1, 0], markerfacecolor=BLUE, markeredgecolor=BLUE, ms=4)
axes[1, 0].set_title("QQ plot")
axes[1, 0].set_xlabel("theoretical quantiles")
axes[1, 0].set_ylabel("observed quantiles")
plot_acf(axes[1, 1], acf(res, nlags=24, fft=False), len(res), "ACF of the residuals", ORANGE)
plt.tight_layout()
plt.savefig("figures/ch04-diagnostics.png", bbox_inches="tight")

n_params = 3                                     # phi, theta, Theta: the estimated AR/MA parameters
lb = acorr_ljungbox(res, lags=[12, 24], model_df=n_params)
print("Ljung-Box on the residuals (degrees of freedom reduced by", n_params, "):")
print(lb.round(3).to_string())
print("Shapiro-Wilk (normality): p =", round(stats.shapiro(res).pvalue, 3))
print("largest standardized residual in absolute value:", round((res / sig).abs().max(), 2), "in", (res / sig).abs().idxmax().strftime("%Y-%m"))
```
<!--output-->
```text
Ljung-Box on the residuals (degrees of freedom reduced by 3 ):
    lb_stat  lb_pvalue
12    8.923      0.444
24   22.329      0.381
Shapiro-Wilk (normality): p = 0.334
largest standardized residual in absolute value: 2.37 in 2017-12
```

![Residual diagnostics of the SARIMAX(1,1,1)(0,1,1)12: standardized residuals without structure, histogram close to the normal distribution, QQ plot close to the line, ACF with no bar outside the band.](figures/ch04-diagnostics.png)

The residuals show no structure: the ACF stays within the band, the Ljung-Box p-values are large ($0.44$ and $0.38$ at lags 12 and 24: we do not reject "white noise"), and normality is not rejected (Shapiro-Wilk: $p=0.33$). The model has therefore **captured most of the linear dynamics** of the training series.

> ⚠️ **Good diagnostics do not prove a good model.** White residuals show that no **exploitable autocorrelation** remains, not that the model **will forecast well**: an overly flexible model can have perfect residuals on the training data and forecast badly (overfitting). Only out-of-sample forecasting (4.3) will tell.

### 4.2.7 Two views of the world: stochastic or deterministic season?

We have suspected several times that the trend and the season are **deterministic** (4.1.6: ambiguous tests; 4.2.4: two MA coefficients close to $-1$). Let us build two alternative models that **difference less**:

- **Model B**: SARIMAX$(1,0,0)(0,1,1)_{12}$ with a linear trend (`trend="ct"`): we keep the seasonal difference but model the trend with a straight line.
- **Model C**: regression on **a linear trend + 11 month dummies + promo + COVID**, with **AR(1) errors**. Here, the season is a fixed profile (11 coefficients) and no differencing is applied.

```python hide-code
month_dummies = pd.get_dummies(pd.Series(sales.index.month, index=sales.index).astype(str).str.zfill(2), prefix="m", drop_first=True, dtype=float)
XX = pd.concat([pd.Series(1.0, index=sales.index, name="const"),
                pd.Series(np.arange(len(sales), dtype=float), index=sales.index, name="t"), month_dummies, X], axis=1)

mod_B = SARIMAX(train, exog=Xtr, order=(1, 0, 0), seasonal_order=(0, 1, 1, 12), trend="ct").fit(disp=False, maxiter=300)
mod_C = ARIMA(train, exog=XX[:"2023-12"], order=(1, 0, 0), trend="n").fit()

table = pd.DataFrame({
    "model A: SARIMAX(1,1,1)(0,1,1)": [mod_A.params["promo"], mod_A.params["covid"]],
    "model B: (1,0,0)(0,1,1) + trend": [mod_B.params["promo"], mod_B.params["covid"]],
    "model C: regression + AR(1)": [mod_C.params["promo"], mod_C.params["covid"]]}, index=["promo", "covid"])
print(table.round(3).T.to_string())
print()
print("model C: slope of the trend =", round(mod_C.params["t"], 4), "per month, i.e.", round(100 * (np.exp(12 * mod_C.params["t"]) - 1), 1), "% per year;",
      "AR(1): phi =", round(mod_C.params["ar.L1"], 3), "| sigma =", round(np.sqrt(mod_C.params["sigma2"]), 3))
print("AIC: A =", round(mod_A.aic, 1), "| B =", round(mod_B.aic, 1), "| C =", round(mod_C.aic, 1))
```
<!--output-->
```text
                                 promo  covid
model A: SARIMAX(1,1,1)(0,1,1)   0.106 -0.537
model B: (1,0,0)(0,1,1) + trend  0.100 -0.506
model C: regression + AR(1)      0.106 -0.541

model C: slope of the trend = 0.0077 per month, i.e. 9.7 % per year; AR(1): phi = 0.539 | sigma = 0.06
AIC: A = -176.7 | B = -174.3 | C = -232.5
```

The three models agree on the effects of the promotion (a coefficient of about 0.10 to 0.11, that is +10 to +11%) and of COVID (a coefficient of about −0.51 to −0.54, that is −40 to −42%). They differ on the **dynamics**. Model C describes steady growth of 0.0077 per month (9.7% per year) and a moderate AR(1) ($\varphi=0.54$), and it gets by far the lowest AIC ($-232.5$, against $-176.7$ and $-174.3$). Careful, though: **this comparison of AICs is meaningless**.

> ⚠️ **Never compare the AICs of models with different differencing.** The AIC is computed from the likelihood of the **data being modeled**. Model A models a series differenced twice, model B a series differenced once, model C the undifferenced series: the likelihoods are about different objects, and their values are not comparable (even if the software displays them without protest). The AIC can only separate models with the **same $d$ and the same $D$** (as in the grid of 4.2.4). To compare A, B and C, there is **only one** legitimate judge: their **forecasts** on data they have not seen. That is the subject of 4.3.

### 4.2.8 The same work in R: `auto.arima`

Statisticians also use R, where the `forecast` package offers `auto.arima`, which automates the grid of 4.2.4 (and even chooses the differences: with a unit root test for $d$, and a measure of seasonal strength for $D$). Here is what the function gives on the same training series, with the same explanatory variables:

```r
suppressPackageStartupMessages(library(forecast))
d <- read.csv("data/monthly_sales.csv")
d <- d[1:96, ]                                       # the 96 training months
y <- ts(log(d$revenue), start = c(2016, 1), frequency = 12)
xreg <- as.matrix(d[, c("promo", "covid")])
model <- auto.arima(y, xreg = xreg, seasonal = TRUE, ic = "aicc")
print(model)
```
<!--output-->
```text
Series: y 
Regression with ARIMA(0,0,1)(0,1,1)[12] errors 

Coefficients:
         ma1     sma1   drift   promo    covid
      0.4942  -0.8836  0.0078  0.0976  -0.5425
s.e.  0.0798   0.2637  0.0004  0.0210   0.0459

sigma^2 = 0.005107:  log likelihood = 96.73
AIC=-181.47   AICc=-180.38   BIC=-166.88
```

R selected an **ARIMA$(0,0,1)(0,1,1)_{12}$ with drift** (a linear trend, `drift`): no first difference, one seasonal difference, an MA(1) with a coefficient of about 0.49 and a seasonal MA of about $-0.88$. The estimated effects are close to ours (promo: $0.098$; COVID: $-0.54$). This automatic choice, in which a unit root test sets $d$, **points in the same direction as our suspicions**: the trend is well modeled by a deterministic drift, without a first difference. It differs from the grid of 4.2.4, where we had *imposed* $d=1$; `auto.arima` also uses the AICc (a version of the AIC corrected for small samples). This is not a contradiction but a reminder: **automatic selection is not the truth**, only a starting point to be confronted with diagnostics and forecasts.

> 📒 **Practice.** Workbook, chapter 4: exercises 4.3, 4.4 and 4.8.

> ✅ **Key takeaways.**
> - **AR**: today's value is an echo of its own past values; **MA**: it keeps a trace of recent shocks. Signatures: an AR($p$) has a PACF that stops at $p$, an MA($q$) an ACF that stops at $q$.
> - **AR(1) stationary $\iff|\varphi|<1$**, with $\gamma(0)=\sigma^2/(1-\varphi^2)$ and $\rho(k)=\varphi^k$. **MA(1) invertible $\iff|\theta|<1$**; the two values $\theta$ and $1/\theta$ have the same ACF. For an AR($p$) or MA($q$), the roots of the polynomial must lie outside the unit circle.
> - **SARIMA$(p,d,q)(P,D,Q)_s$**: $\varphi(B)\Phi(B^s)(1-B)^d(1-B^s)^DY_t=\theta(B)\Theta(B^s)\varepsilon_t$. Estimation is by maximum likelihood; the estimator of an AR(1) is biased toward zero by about $(1+3\varphi)/n$.
> - **Box-Jenkins**: make the series stationary, identify with the ACF/PACF, estimate several candidates, compare by AIC/BIC (**only with the same $d$ and $D$**), diagnose the residuals (Ljung-Box with degrees of freedom reduced by the number of AR and MA parameters).
> - A **regression with ARIMA errors** (`SARIMAX` with explanatory variables) combines the effects of known variables and the memory of the errors; coefficients on the log scale read as percentages.
> - An MA coefficient close to $-1$ often signals **over-differencing**: here, a trend and a season that could be deterministic.
> - White residuals do not guarantee good forecasts. **The final judge is out-of-sample forecasting** (4.3).
