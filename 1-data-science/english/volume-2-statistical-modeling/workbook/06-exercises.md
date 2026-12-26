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
