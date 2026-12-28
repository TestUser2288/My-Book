# Chapter 3: Risk Measures and Stress Tests — exercises and applications

> 🧭 **How to use this chapter.** The **applications** are small guided studies on the chapter's data (market returns, macroeconomy and defaults, yield curve, operational incidents): read the question, try, then run the blocks. The **exercises** are marked ⭐ (direct), ⭐⭐ (needs some reasoning) or ⭐⭐⭐ (longer study); each one points to the section of the book that sheds light on it, and all of them have **solutions** at the end of the chapter. The data are **simulated** (`build/risk_data5.py`); amounts are in millions of dollars and losses are counted as positive.

A single cell loads everything the applications need.

```python
import sys
sys.path.insert(0, "build")
import numpy as np
import pandas as pd
from scipy import stats
import tools_ch03 as T3

r, regime = T3.load_market()            # daily returns of five assets, true regime (calm / stress)
L = T3.portfolio_losses(r)              # loss of the $100M portfolio (35% A, 15% B, 30% bonds, 10% real estate, 10% commodities)
rg = regime.values
print(f"{len(L):,} days; {100 * (rg == 'stress').mean():.1f}% of stress days")
```
<!--output-->
```text
4,000 days; 7.0% of stress days
```

## Applications

### Application 3.1 — The VaR and ES of the portfolio, three ways (sections 3.1.3 to 3.1.7)

**Goal.** Compute the VaR and the ES at 95%, 99% and 99.9% with the historical method and the normal distribution, then the VaR with a fitted Student distribution, and compare.

**Step 1: historical.** We read the empirical quantile and the mean of the losses beyond it.

```python
for a in (0.95, 0.99, 0.999):
    print(a, "VaR", round(T3.hist_var(L, a), 2), "ES", round(T3.hist_es(L, a), 2))
```
<!--output-->
```text
0.95 VaR 0.92 ES 1.6
0.99 VaR 2.04 ES 2.94
0.999 VaR 3.87 ES 4.67
```

**Step 2: normal distribution.** With the observed mean and standard deviation, we apply $\mu+\sigma z_\alpha$ and $\mu+\sigma\varphi(z_\alpha)/(1-\alpha)$.

```python
mu, sd = L.mean(), L.std()
for a in (0.95, 0.99, 0.999):
    print(a, "VaR", round(T3.normal_var(mu, sd, a), 2), "ES", round(T3.normal_es(mu, sd, a), 2))
```
<!--output-->
```text
0.95 VaR 1.12 ES 1.41
0.99 VaR 1.59 ES 1.82
0.999 VaR 2.12 ES 2.31
```

**Step 3: Student.** We fit a Student distribution to the portfolio loss (`stats.t.fit`) and deduce the VaR from it.

```python
nu, loc, scale = stats.t.fit(L)
print("fitted degrees of freedom:", round(nu, 1))
for a in (0.95, 0.99, 0.999):
    q = stats.t.ppf(a, nu, loc, scale)
    print(a, "VaR", round(q, 2))
```
<!--output-->
```text
fitted degrees of freedom: 3.1
0.95 VaR 0.95
0.99 VaR 1.83
0.999 VaR 4.06
```

```python hide
nu_a, loc_a, sc_a = stats.t.fit(L)
T3.num("a1_nu", nu_a, ".1f")
T3.num("a1_t999", stats.t.ppf(0.999, nu_a, loc_a, sc_a), ".2f")
T3.num("a1_h999", T3.hist_var(L, 0.999), ".2f")
T3.num("a1_n999", T3.normal_var(L.mean(), L.std(), 0.999), ".2f")
```
<!--output-->
```text
NUM a1_nu 3.1
NUM a1_t999 4.06
NUM a1_h999 3.87
NUM a1_n999 2.12
```

**Reading the results.** The fitted Student distribution has 3.1 degrees of freedom, that is, much heavier tails than the normal distribution; at 99.9%, it gives \$4.06M, against \$3.87M for the historical method and \$2.12M for the normal distribution. **Going further:** which method seems most reliable to you at 99.9% with 4,000 days? Reread section 3.1.9 before answering.

### Application 3.2 — EWMA and filtered GARCH: coverage by regime (section 3.1.5)

**Goal.** Reproduce the book's comparison and extend it to other confidence levels.

**Step 1: split.** We calibrate on the first 2,000 days and evaluate on the next 2,000.

```python
training, test = L[:2000], L[2000:]
rt = rg[2000:]
v_fixed = T3.hist_var(training, 0.99)
sig, nu_g, _ = T3.filtered_garch(training, test)         # frozen parameters, volatility filtered day after day
v_garch = np.array([T3.student_var(0, s, nu_g, 0.99) for s in sig])
print("fixed VaR:", round(v_fixed, 2), "| GARCH VaR min / median / max:", np.round(np.quantile(v_garch, [0, .5, 1]), 2))
```
<!--output-->
```text
fixed VaR: 1.75 | GARCH VaR min / median / max: [0.91 1.42 8.86]
```

**Step 2: exception rates.** We count the days when the loss exceeds the VaR, by regime.

```python
for name, v in (("fixed", v_fixed), ("GARCH", v_garch)):
    e = test > v
    print(f"{name:5s} | all {100 * e.mean():.2f}% | calm {100 * e[rt == 'calm'].mean():.2f}% | stress {100 * e[rt == 'stress'].mean():.2f}%")
```
<!--output-->
```text
fixed | all 1.65% | calm 0.61% | stress 10.43%
GARCH | all 1.15% | calm 0.89% | stress 3.32%
```

**Step 3: EWMA.** The variance of the day is $\lambda\sigma_{t-1}^2+(1-\lambda)L_{t-1}^2$ with $\lambda=0.94$; the function `T3.ewma_vol` returns the standard deviation forecast for each next day.

```python
sig_ew = T3.ewma_vol(L)[1999:-1]                         # forecasts for days 2000 to 3999
v_ew = 2.326 * sig_ew
e = test > v_ew
print(f"EWMA | all {100 * e.mean():.2f}% | stress {100 * e[rt == 'stress'].mean():.2f}%")
```
<!--output-->
```text
EWMA | all 1.90% | stress 3.79%
```

**Going further.** Do step 2 again with the VaR at 95% ($z=1.645$): is the coverage better or worse than at 99%? What does it say about the tail when the gap is larger at 99% than at 95%?

### Application 3.3 — Monte Carlo simulation: the distribution changes the tail (section 3.1.4)

**Goal.** Measure how much the simulated VaR depends on the assumed distribution, for a given covariance matrix.

**Step 1: parameters.** The means and the covariance of the five returns.

```python
Sigma = np.cov(r[T3.ASSETS].values.T)
mu_v = r[T3.ASSETS].values.mean(axis=0)
rng = np.random.default_rng(1)
N = 200000
Z = rng.multivariate_normal(np.zeros(5), Sigma, N)       # normal shocks with covariance Sigma
```

**Step 2: simulate for several distributions.** For a Student with $\nu$ degrees of freedom and the same covariance, we divide the shocks by $\sqrt{W/\nu}$ with $W\sim\chi^2_\nu$ and multiply by $\sqrt{(\nu-2)/\nu}$.

```python
def simulated_var(nu, a=0.99):
    X = mu_v + (Z if nu is None else Z * np.sqrt((nu - 2) / nu) / np.sqrt(rng.chisquare(nu, N) / nu)[:, None])
    return T3.hist_var(-(X @ T3.WEIGHTS) * T3.VALUE, a)

for nu in (None, 30, 10, 6, 4):
    print("normal    " if nu is None else f"Student {nu:>2}", "| VaR 99%:", round(simulated_var(nu), 2), "| VaR 99.9%:", round(simulated_var(nu, 0.999), 2))
```
<!--output-->
```text
normal     | VaR 99%: 1.59 | VaR 99.9%: 2.12
Student 30 | VaR 99%: 1.62 | VaR 99.9%: 2.23
Student 10 | VaR 99%: 1.69 | VaR 99.9%: 2.53
Student  6 | VaR 99%: 1.75 | VaR 99.9%: 2.95
Student  4 | VaR 99%: 1.8 | VaR 99.9%: 3.48
```

**Reading the results.** For the same covariance, the lower the degrees of freedom, the higher the VaR at 99.9%, and it is at this level that the distribution matters most. At 99%, the gap is much more modest. **Going further:** why do the normal distribution and the Student with 30 degrees of freedom give almost the same result?

### Application 3.4 — Bootstrapping a tail figure (section 3.1.9)

**Goal.** See how the uncertainty about the VaR depends on the sample size and on the level.

**Step 1: a function that resamples.** We draw with replacement, compute the VaR again, and take the 95% interval.

```python
rng = np.random.default_rng(5)

def interval(x, a, B=600):
    est = [T3.hist_var(rng.choice(x, len(x)), a) for _ in range(B)]
    return np.quantile(est, [0.025, 0.975])
```

**Step 2: vary the size.** We repeat on the last 500, 1,000, 2,000 and 4,000 days.

```python
for n in (500, 1000, 2000, 4000):
    x = L[-n:]
    lo, hi = interval(x, 0.99)
    print(f"n = {n:>4} | VaR 99% = {T3.hist_var(x, 0.99):.2f} | interval [{lo:.2f}, {hi:.2f}] | relative width {100 * (hi - lo) / T3.hist_var(x, 0.99):.0f}%")
```
<!--output-->
```text
n =  500 | VaR 99% = 2.23 | interval [1.69, 3.31] | relative width 73%
n = 1000 | VaR 99% = 1.84 | interval [1.42, 2.26] | relative width 46%
n = 2000 | VaR 99% = 2.21 | interval [1.84, 2.61] | relative width 35%
n = 4000 | VaR 99% = 2.04 | interval [1.74, 2.36] | relative width 30%
```

**Reading the results.** The interval narrows with the sample size, but slowly (like the square root of $n$). **Going further:** do step 2 again for the VaR at 99.9%; how many days would it take for the relative width to be 10%?

### Application 3.5 — A macroeconomic credit stress (sections 3.2.4 to 3.2.7)

**Goal.** Estimate the macro-default model, build a scenario and compute the loss.

**Step 1: estimate.** Regression of the logit of the default rate on growth, unemployment and the change in house prices.

```python
import statsmodels.api as sm
t = pd.read_csv("data/macro_default_rates.csv")
y = np.log(t["default_rate"] / (1 - t["default_rate"]))
X = sm.add_constant(t[["gdp_growth", "unemployment", "housing_change"]])
macro = sm.OLS(y, X).fit()
print(macro.params.round(3).to_dict())
print("R2 =", round(macro.rsquared, 3), "| residual standard deviation of the logit:", round(macro.resid.std(), 3))
```
<!--output-->
```text
{'const': -5.03, 'gdp_growth': -0.401, 'unemployment': 0.245, 'housing_change': -0.063}
R2 = 0.989 | residual standard deviation of the logit: 0.057
```

**Step 2: a scenario and its loss.** We assume, for one year, a growth of −1%, an unemployment rate of 9.5% and a change in house prices of −3% per quarter. The loss is the default rate multiplied by the exposure (\$300M) and the LGD (45%).

```python
x_scen = np.array([1.0, -1.0, 9.5, -3.0])                # constant, growth, unemployment, house prices
rate = 1 / (1 + np.exp(-x_scen @ macro.params.values))
print(f"default rate: {100 * rate:.1f}% | loss: ${rate * 300 * 0.45:.1f}M")
```
<!--output-->
```text
default rate: 10.8% | loss: $14.6M
```

**Step 3: test the robustness.** Estimate the model again on quarters 1 to 40 only and compare the prediction for the same scenario.

```python
tr = t["quarter"] <= 40
m40 = sm.OLS(y[tr], X[tr]).fit()
rate40 = 1 / (1 + np.exp(-x_scen @ m40.params.values))
print(f"prediction for the scenario with the first 40 quarters: {100 * rate40:.1f}%")
```
<!--output-->
```text
prediction for the scenario with the first 40 quarters: 10.5%
```

**Reading the results.** The two estimates of the same scenario are close, because the simulated relation is stable. Imagine that it is not: what would you do to measure this fragility in practice? (Hint: estimate on shifted sub-periods, and compare the coefficients.)

### Application 3.6 — A rate shock on a small bond portfolio (section 3.2.6)

**Goal.** Compare a parallel shock, a steepening shock and the historical scenario of 3.2.6 on three bonds of \$10M.

**Step 1: the bonds and the curve.** Month 120 is the "current" curve.

```python
cb = pd.read_csv("data/yield_curve.csv")
f = T3.curve_at(120, cb)
bonds = [(2, 0.02), (5, 0.03), (10, 0.035)]
P0 = [T3.bond_price(c, m, f) for m, c in bonds]
print("initial prices:", np.round(P0, 2))
```
<!--output-->
```text
initial prices: [ 99.25 102.57 109.16]
```

**Step 2: three shocks.** Parallel, +100 bp; steepening (+0 bp at 1 year, +150 bp at 30 years, interpolated); historical (change observed between months 60 and 90).

```python
chg_hist = cb[cb["month"] == 90].iloc[0, 1:].values.astype(float) - cb[cb["month"] == 60].iloc[0, 1:].values.astype(float)
shocks = {"parallel +100 bp": lambda tt: 0.01,
          "steepening": lambda tt: np.interp(tt, [1, 30], [0.0, 0.015]),
          "historical 60→90": lambda tt: np.interp(tt, T3.MATS, chg_hist)}
for name, shock in shocks.items():
    losses = [10 * (1 - T3.bond_price(c, m, f, shock=shock) / p0) for (m, c), p0 in zip(bonds, P0)]
    print(f"{name:18s} total loss: ${sum(losses):.2f}M | by bond:", np.round(losses, 2))
```
<!--output-->
```text
parallel +100 bp   total loss: $1.44M | by bond: [0.19 0.45 0.81]
steepening         total loss: $0.46M | by bond: [0.01 0.09 0.36]
historical 60→90   total loss: $2.19M | by bond: [0.25 0.66 1.27]
```

**Reading the results.** Which bond concentrates the loss in each scenario? Does a steepening cost more or less than a parallel shock? **Going further:** do step 2 again with a flattening ($+150$ bp at 1 year, $0$ at 30 years).

### Application 3.7 — Aggregate operational loss: with and without a heavy tail (sections 3.3.1 to 3.3.3)

**Goal.** Measure the effect of the choice of the severity distribution on the VaR at 99% of the annual loss.

**Step 1: the data.**

```python
op = pd.read_csv("data/operational_losses.csv")
net = op["net_loss"].values
lam = len(op) / 10
print("incidents per year:", round(lam, 1), "| mean net loss:", f"${net.mean():,.0f}")
```
<!--output-->
```text
incidents per year: 180.2 | mean net loss: $14,238
```

**Step 2: lognormal severity alone.** We fit a normal distribution to $\ln X$ on all the losses and simulate 20,000 years.

```python
mu_l, sg_l = np.log(net).mean(), np.log(net).std()
sev_ln = lambda rng, k: np.exp(rng.normal(mu_l, sg_l, k))
tot_ln = T3.aggregate_loss_mc(lam, sev_ln, n_sim=20000, seed=1)
print(f"lognormal alone | mean ${tot_ln.mean() / 1e6:.2f}M | VaR 99% ${np.quantile(tot_ln, 0.99) / 1e6:.2f}M")
```
<!--output-->
```text
lognormal alone | mean $1.51M | VaR 99% $2.70M
```

**Step 3: lognormal body and GPD tail.** We use the fit of the book (threshold of \$100,000).

```python
par = T3.fit_lda(net)
tot_gpd = T3.aggregate_loss_mc(lam, lambda rng, k: T3.draw_lda(rng, k, par), n_sim=20000, seed=1)
print(f"body + GPD      | mean ${tot_gpd.mean() / 1e6:.2f}M | VaR 99% ${np.quantile(tot_gpd, 0.99) / 1e6:.2f}M")
worst = op.groupby(op["event_date"].str[:4])["net_loss"].sum().max()
print(f"worst year observed: ${worst / 1e6:.2f}M")
```
<!--output-->
```text
body + GPD      | mean $10.56M | VaR 99% $31.89M
worst year observed: $6.72M
```

**Reading the results.** The lognormal alone gives a much lower VaR: it does not see the tail. The GPD raises it sharply, but at the price of great uncertainty (section 3.3.3). **Going further:** cap each loss at \$20M (`cap=20e6` in `T3.draw_lda`) and observe the effect on the VaR at 99%.

### Application 3.8 — A complete backtest (sections 3.4.1 to 3.4.6)

**Goal.** Go through the whole check of a VaR: exceptions, Kupiec, Christoffersen, traffic light.

**Step 1: the rolling forecasts.** `T3.rolling_vars` computes the one-day VaR of four methods for each day from the 1,001st on, using only the days before it.

```python
res = T3.rolling_vars(L)
te = L[1000:]
for name, (v, es) in res.items():
    print(f"{name:14s} mean VaR: ${v.mean():.2f}M | exceptions: {int((te > v).sum())} out of {len(te)}")
```
<!--output-->
```text
historical     mean VaR: $1.97M | exceptions: 44 out of 3000
normal         mean VaR: $1.59M | exceptions: 62 out of 3000
EWMA           mean VaR: $1.47M | exceptions: 56 out of 3000
GARCH-Student  mean VaR: $1.66M | exceptions: 36 out of 3000
```

**Step 2: the tests.** Kupiec on the number, Christoffersen on the sequence.

```python
n = len(te)
for name, (v, es) in res.items():
    e = (te > v).astype(int)
    print(f"{name:14s} Kupiec p = {T3.kupiec(int(e.sum()), n, 0.01)[1]:.4f} | Christoffersen p = {T3.christoffersen_ind(e)[1]:.4f}")
```
<!--output-->
```text
historical     Kupiec p = 0.0163 | Christoffersen p = 0.0289
normal         Kupiec p = 0.0000 | Christoffersen p = 0.1840
EWMA           Kupiec p = 0.0000 | Christoffersen p = 0.1443
GARCH-Student  Kupiec p = 0.2858 | Christoffersen p = 0.3496
```

**Step 3: the traffic light on the last year.** We count the exceptions over the last 250 days and read the zone.

```python
zones = T3.traffic_light_zones()
for name, (v, es) in res.items():
    k = int((te[-250:] > v[-250:]).sum())
    print(f"{name:14s} {k} exceptions over 250 days → {zones.loc[k, 'zone']} zone")
```
<!--output-->
```text
historical     2 exceptions over 250 days → green zone
normal         6 exceptions over 250 days → yellow zone
EWMA           5 exceptions over 250 days → yellow zone
GARCH-Student  4 exceptions over 250 days → green zone
```

**Reading the results.** Do the tests over 3,000 days and the traffic light over 250 days reach the same conclusion? Why is the one-year window less discriminating (section 3.4.5)? **Going further:** compute the backtest of a VaR at 95% ($z=1.645$, EWMA); how many exceptions do we expect?

## Exercises

### Exercise 3.1 ⭐ — VaR and ES on twenty losses (sections 3.1.2 and 3.1.7)

We observe twenty daily losses (in \$ million): 0.3; −0.5; 1.2; 0.8; −0.2; 2.9; 0.1; 0.6; −0.9; 1.7; 0.4; 3.8; −0.3; 0.9; 1.1; 0.2; −0.6; 0.7; 5.2; 1.5. Compute by hand the VaR at 90%, 95% and 99%, then the ES at 90% and 95%.

### Exercise 3.2 ⭐ — Normal VaR of a two-asset portfolio (section 3.1.3)

A \$50M portfolio is invested 60% in asset 1 (daily volatility of 1.2%) and 40% in asset 2 (0.8%), with a correlation of 0.3. Assuming normal losses with mean zero, compute the one-day VaR at 99%, then the sum of the VaRs of each asset taken alone: what is the diversification gain?

### Exercise 3.3 ⭐⭐ — Checking the normal ES numerically (section 3.1.7)

For a standard normal distribution, compute $\varphi(z_\alpha)/(1-\alpha)$ for $\alpha=97.5\%$ and $99\%$, check it by simulation (two million draws) and compare the ES at 97.5% with the VaR at 99%.

### Exercise 3.4 ⭐⭐ — Subadditivity with two loans (section 3.1.8)

Two independent loans of \$1M have a default probability of 3% each, with a loss of \$1M in case of default. Compute by hand, at the 95% level, the VaR and the ES of each loan, then of their sum. Is the VaR subadditive? Is the ES?

### Exercise 3.5 ⭐⭐ — The square-root rule with memory (section 3.1.6)

Daily losses follow $L_t=\varphi L_{t-1}+\varepsilon_t$ with $\varphi=0.2$ and $\varepsilon_t$ normal with standard deviation 1. Compute the standard deviation of the ten-day loss with the exact formula, compare it with $\sqrt{10}$ times the daily standard deviation, and check by simulation. What becomes of the ten-day VaR given by the square-root rule?

### Exercise 3.6 ⭐ — Default rate and loss of a scenario (section 3.2.5)

The following model is estimated on our data:
$$\ln\dfrac{p}{1-p}=-5.03-0.401\,\text{growth}+0.245\,\text{unemployment}-0.063\,\text{housing}.$$
For a growth of −1%, an unemployment rate of 9% and a change in house prices of −2%, compute the default rate, then the annual loss on an exposure of \$200M with an LGD of 45%.

### Exercise 3.7 ⭐⭐ — Duration and convexity of a bond (section 3.2.6)

A 5-year bond with an annual coupon of 4% and a face value of 100 is discounted on a flat curve at 3%. Compute its price, its modified duration and its convexity (by numerical differentiation), then compare, for a parallel shock of +100 bp and of +300 bp, the exact change in price with the approximations by duration alone and by duration with convexity.

### Exercise 3.8 ⭐⭐⭐ — Reverse stress and sensitivity to the LGD (section 3.2.7)

Taking up the family of scenarios of 3.2.7 (from the baseline $s=0$ to the severe scenario $s=1$), find the intensity $s^\star$ that uses up a cushion of \$30M on an exposure of \$500M, for LGDs of 40%, 46% and 55%. How do the growth and the unemployment of the fatal scenario vary? Comment on the role of the LGD, which is not observed at the time of the stress.

### Exercise 3.9 ⭐⭐ — Risk contributions (section 3.3.4)

Three assets with weights 50%, 30% and 20% have daily volatilities of 1.0%, 1.5% and 0.5%, with correlations of 0.6 (assets 1–2), 0.1 (1–3) and 0 (2–3). Compute the volatility of the portfolio and the contribution of each asset (as a share of the total). Which asset contributes most, and how does that compare with its weight?

### Exercise 3.10 ⭐⭐ — Aggregate loss of a frequency-severity model (sections 3.3.1 and 3.3.3)

The incidents of a business line arrive according to a Poisson distribution with parameter 20 per year, with lognormal losses of parameters $\mu=9$ and $\sigma=1.5$ (in \$). Compute the expected value and the standard deviation of the annual loss with the exact formulas, then simulate 200,000 years to estimate the VaR at 99.9%. Compare with the normal approximation, the expected value plus $z_{99.9\%}$ standard deviations.

### Exercise 3.11 ⭐ — Kupiec and the traffic light (sections 3.4.2 and 3.4.6)

A model of the VaR at 99% produced 10 exceptions in 500 days. Compute Kupiec's statistic and its p-value. Over another window of 250 days, it produced 7 exceptions: in which zone of the traffic light is it, and with what cumulative probability?

### Exercise 3.12 ⭐⭐⭐ — Checking an expected shortfall (section 3.4.7)

With the rolling forecasts of section 3.4.4, compute, for the historical method and for GARCH-Student, the mean gap between the realized loss and the forecast ES on exception days. Give a bootstrap confidence interval and say whether the ES is compatible with the realized losses.

## Solutions

### Solution 3.1

Sorted: −0.9; −0.6; −0.5; −0.3; −0.2; 0.1; 0.2; 0.3; 0.4; 0.6; 0.7; 0.8; 0.9; 1.1; 1.2; 1.5; 1.7; 2.9; 3.8; 5.2. The rank of the VaR is $\lceil\alpha n\rceil$ with $n=20$: rank 18 at 90%, 19 at 95%, 20 at 99%.

```python
x = np.array([0.3, -0.5, 1.2, 0.8, -0.2, 2.9, 0.1, 0.6, -0.9, 1.7, 0.4, 3.8, -0.3, 0.9, 1.1, 0.2, -0.6, 0.7, 5.2, 1.5])
for a in (0.90, 0.95, 0.99):
    print(a, "rank", int(np.ceil(a * 20)), "VaR", T3.hist_var(x, a), "ES", round(T3.hist_es(x, a), 3))
```
<!--output-->
```text
0.9 rank 18 VaR 2.9 ES 3.967
0.95 rank 19 VaR 3.8 ES 4.5
0.99 rank 20 VaR 5.2 ES 5.2
```

The VaR is 2.9 (90%), 3.8 (95%) and 5.2 (99%). The ES at 90% is the mean of the three largest losses, $(2.9+3.8+5.2)/3=3.967$; at 95%, the mean of the two largest, $(3.8+5.2)/2=4.5$. At 99%, the VaR and the ES coincide (5.2): with twenty observations, the 1% tail contains only one value. The moral: we cannot speak of a 99% quantile without enough data.

### Solution 3.2

With $w=(0.6,\,0.4)$ and $V=50$, the variance of the return is
$$\sigma_p^2=0.36\times1.44\times10^{-4}+0.16\times0.64\times10^{-4}+2\times0.6\times0.4\times0.3\times(0.012\times0.008)=7.59\times10^{-5},$$
so $\sigma_p=0.871\%$ and the daily loss has a standard deviation of $0.871\%\times50=0.436$ million dollars. The VaR at 99% is $2.326\times0.436\approx1.01$ million dollars.

```python
w, vol, rho, V = np.array([0.6, 0.4]), np.array([0.012, 0.008]), 0.3, 50.0
S = np.array([[vol[0] ** 2, rho * vol[0] * vol[1]], [rho * vol[0] * vol[1], vol[1] ** 2]])
sp = np.sqrt(w @ S @ w) * V
z = stats.norm.ppf(0.99)
total = z * (w * vol).sum() * V
print("standard deviation", round(sp, 4), "| VaR 99%", round(z * sp, 3), "| sum of the VaRs", round(total, 3), "| gain", round(total - z * sp, 3))
```
<!--output-->
```text
standard deviation 0.4356 | VaR 99% 1.013 | sum of the VaRs 1.21 | gain 0.196
```

The VaR of the portfolio (\$1.01M) is lower than the sum of the individual VaRs (\$1.21M): the diversification gain is about \$0.2M, or 16% of the sum. It would disappear if the correlation were 1.

### Solution 3.3

```python
for a in (0.975, 0.99):
    z = stats.norm.ppf(a)
    print(a, "z =", round(z, 4), "| phi(z)/(1-a) =", round(stats.norm.pdf(z) / (1 - a), 4))
rng = np.random.default_rng(0)
Z = rng.standard_normal(2_000_000)
for a in (0.975, 0.99):
    q = np.quantile(Z, a)
    print(a, "simulated ES:", round(Z[Z >= q].mean(), 4))
```
<!--output-->
```text
0.975 z = 1.96 | phi(z)/(1-a) = 2.3378
0.99 z = 2.3263 | phi(z)/(1-a) = 2.6652
0.975 simulated ES: 2.341
0.99 simulated ES: 2.6663
```

The formula and the simulation agree (2.338 at 97.5%; 2.665 at 99%). The VaR at 99% of the standard normal distribution is $z=2.326$: the ES at 97.5% (2.338) is almost identical. **Interpretation.** For normal losses, moving from the 99% VaR to the 97.5% ES changes almost nothing; with heavy tails, the ES is larger, because it averages the extreme losses that the VaR ignores.

### Solution 3.4

At 95%, for one loan, $P(L=0)=0.97\ge0.95$, so $\mathrm{VaR}=0$; the sum of the VaRs is 0. For the two loans, $P(L=0)=0.97^2=0.9409<0.95$, so $\mathrm{VaR}=1$. The VaR of the total (1) **exceeds** the sum (0): it is **not** subadditive.

For the ES, one loan gives $\mathrm{ES}=(0.03\times1)/0.05=0.6$, that is, 1.2 for two. The total, with $P(L=1)=0.0582$ and $P(L=2)=0.0009$, gives
$$\mathrm{ES}=\frac{(0.9991-0.95)\times1+0.0009\times2}{0.05}=1.018\le1.2:$$
the ES **is** subadditive here.

```python
p = 0.03
pr = {0: (1 - p) ** 2, 1: 2 * p * (1 - p), 2: p ** 2}
print("P(L=0), P(L=1), P(L=2):", {k: round(v, 4) for k, v in pr.items()})
es_sum = 2 * (p * 1) / 0.05
es_total = ((0.9991 - 0.95) * 1 + 0.0009 * 2) / 0.05
print("ES each", round(p / 0.05, 3), "| sum of the ES", es_sum, "| ES of the total", round(es_total, 3))
```
<!--output-->
```text
P(L=0), P(L=1), P(L=2): {0: 0.9409, 1: 0.0582, 2: 0.0009}
ES each 0.6 | sum of the ES 1.2 | ES of the total 1.018
```

### Solution 3.5

For an AR(1), $\mathrm{Var}(L_t)=\sigma_\varepsilon^2/(1-\varphi^2)$ and
$$\mathrm{Var}(S_h)=\mathrm{Var}(L)\left[h+2\sum_{k=1}^{h-1}(h-k)\varphi^k\right].$$

```python
phi, h = 0.2, 10
var_L = 1 / (1 - phi ** 2)
factor = h + 2 * sum((h - k) * phi ** k for k in range(1, h))
print("10-day standard deviation (exact):", round(np.sqrt(var_L * factor), 4), "| root of 10 times the daily standard deviation:", round(np.sqrt(h * var_L), 4))
rng = np.random.default_rng(2)
eps = rng.standard_normal((100000, 60))
x = np.zeros_like(eps)
for t_ in range(1, 60):
    x[:, t_] = phi * x[:, t_ - 1] + eps[:, t_]
S = x[:, 49:59].sum(axis=1)
print("simulated standard deviation:", round(S.std(), 4))
```
<!--output-->
```text
10-day standard deviation (exact): 3.8696 | root of 10 times the daily standard deviation: 3.2275
simulated standard deviation: 3.8623
```

```python hide
T3.num("c5_exact", np.sqrt(var_L * factor), ".2f")
T3.num("c5_root", np.sqrt(h * var_L), ".2f")
T3.num("c5_gap", 100 * (np.sqrt(var_L * factor) / np.sqrt(h * var_L) - 1), ".0f")
```
<!--output-->
```text
NUM c5_exact 3.87
NUM c5_root 3.23
NUM c5_gap 20
```

The exact ten-day standard deviation is 3.87, against 3.23 with the square-root rule: the rule **underestimates** the risk, which is in reality 20% higher than it says, and so the (normal) ten-day VaR is underestimated in the same proportion. Positive autocorrelation makes losses pile up. With $\varphi<0$ (mean reversion), the rule would instead overestimate.

### Solution 3.6

The logit is $-5.03+0.401+0.245\times9+0.063\times2=-2.298$; the rate is $1/(1+e^{2.298})\approx9.1\%$; the annual loss is $0.091\times200\times0.45\approx8.2$ million dollars.

```python
logit = -5.03 - 0.401 * (-1) + 0.245 * 9 - 0.063 * (-2)
p = 1 / (1 + np.exp(-logit))
print(f"logit {logit:.3f} | rate {100 * p:.2f}% | loss ${p * 200 * 0.45:.2f}M")
```
<!--output-->
```text
logit -2.298 | rate 9.13% | loss $8.22M
```

### Solution 3.7

```python
y0 = 0.03
flat = lambda tt: y0
price = lambda ch=0.0: T3.bond_price(0.04, 5, flat, shock=lambda tt: ch)
P, h = price(), 1e-4
D = -(price(h) - price(-h)) / (2 * h * P)
C = (price(h) + price(-h) - 2 * P) / (h * h * P)
print("price", round(P, 3), "| modified duration", round(D, 3), "| convexity", round(C, 2))
for ch in (0.01, 0.03):
    print(f"+{int(ch * 1e4)} bp | exact {100 * (price(ch) / P - 1):.2f}% | duration {100 * (-D * ch):.2f}% | duration + convexity {100 * (-D * ch + 0.5 * C * ch ** 2):.2f}%")
```
<!--output-->
```text
price 104.58 | modified duration 4.504 | convexity 25.57
+100 bp | exact -4.38% | duration -4.50% | duration + convexity -4.38%
+300 bp | exact -12.43% | duration -13.51% | duration + convexity -12.36%
```

Duration alone overestimates the fall; adding convexity clearly reduces the gap, which stays tiny at +100 bp and is more visible at +300 bp (a Taylor expansion is a local expansion). With a face value of 100, a coupon of 4% and a rate of 3%, the price is above par, which is consistent with a coupon higher than the yield.

### Solution 3.8

```python
from scipy import optimize
import statsmodels.api as sm
t = pd.read_csv("data/macro_default_rates.csv")
y = np.log(t["default_rate"] / (1 - t["default_rate"]))
macro = sm.OLS(y, sm.add_constant(t[["gdp_growth", "unemployment", "housing_change"]])).fit()
base = t.iloc[-4:][["gdp_growth", "unemployment", "housing_change"]].mean().values
sev = np.array([-3.0, 11.0, -6.0])

def loss(s, lgd, ead=500.0):
    gdp, unemp_end, housing = base + s * (sev - base)
    unemp = np.linspace(base[1], unemp_end, 5)[1:]
    Xs = np.column_stack([np.ones(4), np.full(4, gdp), unemp, np.full(4, housing)])
    return (1 / (1 + np.exp(-Xs @ macro.params.values))).mean() * ead * lgd

for lgd in (0.40, 0.46, 0.55):
    s = optimize.brentq(lambda s: loss(s, lgd) - 30.0, 0, 1.5)
    gdp, unemp_end, housing = base + s * (sev - base)
    print(f"LGD {lgd:.2f} | s* = {s:.2f} | growth {gdp:.2f}% | unemployment {unemp_end:.2f}%")
```
<!--output-->
```text
LGD 0.40 | s* = 0.71 | growth -1.74% | unemployment 10.20%
LGD 0.46 | s* = 0.65 | growth -1.46% | unemployment 10.02%
LGD 0.55 | s* = 0.57 | growth -1.11% | unemployment 9.80%
```

The higher the LGD, the fewer defaults it takes to use up the cushion: the fatal scenario moves closer to the baseline, which means that a **milder** recession is enough. The LGD itself is not observed at the time of a crisis (recoveries spread over several years) and **it increases in a recession** (collateral loses value): a stress that sets the LGD at its calm-period mean underestimates the loss. This is why we also test "crisis" LGDs.

### Solution 3.9

```python
w = np.array([0.5, 0.3, 0.2])
vol = np.array([0.010, 0.015, 0.005])
corr = np.array([[1, 0.6, 0.1], [0.6, 1, 0.0], [0.1, 0.0, 1]])
S = corr * np.outer(vol, vol)
sp = np.sqrt(w @ S @ w)
contrib = w * (S @ w) / sp ** 2
print(f"portfolio volatility: {100 * sp:.4f}% | contributions (%):", np.round(100 * contrib, 1), "| sum:", round(contrib.sum(), 6))
```
<!--output-->
```text
portfolio volatility: 0.8617% | contributions (%): [52.5 45.5  2. ] | sum: 1.0
```

Asset 1 weighs 50% and supplies about 52% of the risk; asset 2, which weighs only 30%, supplies about 45% of it because it is the most volatile and is correlated with asset 1; asset 3 weighs 20% but contributes only 2% (very low volatility, correlations close to zero): **the weight is not the contribution**. The contributions sum to 1 by construction (Euler's theorem).

### Solution 3.10

For a compound Poisson distribution, $\mathbb E[S]=\lambda\,\mathbb E[X]$ and $\mathrm{Var}(S)=\lambda\,\mathbb E[X^2]$, with $\mathbb E[X]=e^{\mu+\sigma^2/2}$ and $\mathbb E[X^2]=e^{2\mu+2\sigma^2}$.

```python
lam_, mu_, sg_ = 20, 9.0, 1.5
mean = lam_ * np.exp(mu_ + sg_ ** 2 / 2)
std = np.sqrt(lam_ * np.exp(2 * mu_ + 2 * sg_ ** 2))
tot = T3.aggregate_loss_mc(lam_, lambda rng, k: np.exp(rng.normal(mu_, sg_, k)), n_sim=200000, seed=4)
print(f"exact mean {mean:,.0f} | simulated {tot.mean():,.0f} | exact standard deviation {std:,.0f} | simulated {tot.std():,.0f}")
print(f"simulated VaR 99.9%: {np.quantile(tot, 0.999):,.0f} | normal approximation: {mean + 3.0902 * std:,.0f}")
```
<!--output-->
```text
exact mean 499,185 | simulated 498,919 | exact standard deviation 343,817 | simulated 345,670
simulated VaR 99.9%: 3,418,811 | normal approximation: 1,561,650
```

```python hide
T3.num("c10_ratio", np.quantile(tot, 0.999) / (mean + 3.0902 * std), ".2f")
```
<!--output-->
```text
NUM c10_ratio 2.19
```

The simulation gives back the exact values of the mean and the standard deviation, to within the simulation error. The simulated VaR at 99.9% is 2.19 times the normal approximation: the annual loss is very asymmetric, and a bell curve with the same mean and the same standard deviation does not describe it.

### Solution 3.11

```python
lr, p = T3.kupiec(10, 500, 0.01)
print("Kupiec: LR =", round(lr, 3), "| p-value =", round(p, 4))
zt = T3.traffic_light_zones()
print("7 exceptions over 250 days:", zt.loc[7, "zone"], "| cumulative probability", round(zt.loc[7, "cumulative_prob"], 4))
```
<!--output-->
```text
Kupiec: LR = 3.914 | p-value = 0.0479
7 exceptions over 250 days: yellow | cumulative probability 0.996
```

With 10 exceptions for 5 expected, the statistic exceeds 3.84 and the test rejects the hypothesis of a 1% rate at the 5% level (the p-value is below 0.05). Over 250 days, 7 exceptions put the model in the **yellow zone** (the cumulative probability of 7 or fewer under the right model is about 99.6%, above 95% but below 99.99%).

### Solution 3.12

```python
res = T3.rolling_vars(L)
te = L[1000:]
rng = np.random.default_rng(8)
for name in ("historical", "GARCH-Student"):
    v, es = res[name]
    exc = te > v
    gap = te[exc] - es[exc]
    avg = gap.mean()
    b = [rng.choice(gap, len(gap)).mean() for _ in range(2000)]
    lo, hi = np.quantile(b, [0.025, 0.975])
    print(f"{name:14s} | {exc.sum()} exceptions | mean gap ${avg:.2f}M | 95% interval [{lo:.2f}, {hi:.2f}]")
```
<!--output-->
```text
historical     | 44 exceptions | mean gap $0.27M | 95% interval [0.02, 0.55]
GARCH-Student  | 36 exceptions | mean gap $0.16M | 95% interval [-0.05, 0.40]
```

If the ES were perfect, the mean gap between the realized loss and the forecast ES on exception days would be close to zero. An interval that contains zero does not allow us to reject the forecast; a strictly positive interval indicates that the ES **underestimates** the loss. Here, the interval of the historical method ([0.02, 0.55]) just excludes zero: its ES is too low; that of GARCH-Student contains zero: its ES remains compatible with the realized losses. With around forty exceptions, the precision is low: we can only conclude on large gaps, a reminder of why checking an ES is more delicate than checking a VaR (section 3.4.7).
