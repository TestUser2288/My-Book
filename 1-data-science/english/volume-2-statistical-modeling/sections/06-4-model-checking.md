## 6.4 Checking Bayesian models

> 💡 **Intuition.** A pilot does not take off without a checklist: fuel, flaps, instruments. A Bayesian analyst should do the same, because **two things can go wrong**, and they are independent: (1) *the algorithm* may have explored the posterior badly (the chain has not converged), and (2) *the model* may be wrong (the posterior, even perfectly computed, answers a badly posed question). We saw an example of the second in 6.1.8: a Poisson model whose intervals were too narrow. This section gives you the tools to detect both.

In everything that follows, an MCMC sample is never "good by nature": we **show** that it is good, or at least that it gives no sign of ill health. A diagnostic that passes does not prove convergence (we can never prove that a chain has explored everything), but a diagnostic that fails proves there is a problem.

### 6.4.1 Has the algorithm converged? Convergence diagnostics

We go back to the four chains of the logistic regression of 6.3.5, started from **dispersed** points. The first diagnostic, and the most telling, is a picture: the **trace** of each chain, and the distribution of the values taken, chain by chain.

```python hide
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, AQUA, VIOLET, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#e34948"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e1e0d9", "grid.linewidth": 0.6, "axes.facecolor": "#fcfcfb",
                     "figure.facecolor": "#fcfcfb", "savefig.facecolor": "#fcfcfb",
                     "legend.frameon": False, "font.size": 10})

j = names.index("offer")                                          # coefficient of the offer (chains from 6.3.5)
colors = [BLUE, ORANGE, AQUA, VIOLET]
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 3.8), gridspec_kw={"width_ratios": [2.2, 1]})
for c in range(4):
    ax1.plot(chains[c, :, j], color=colors[c], lw=0.6, alpha=0.85)
ax1.axvspan(0, 1000, color="#c3c2b7", alpha=0.35)
ax1.text(500, ax1.get_ylim()[1] - 0.04, "warm-up\n(discarded)", ha="center", va="top", color="#52514e", fontsize=9)
ax1.set_xlabel("iteration")
ax1.set_ylabel(r"$\beta_{\mathrm{offer}}$")
ax1.set_title("Four chains, four starting points")
for c in range(4):
    ax2.hist(kept[c, :, j], bins=40, density=True, histtype="step", color=colors[c], lw=1.4)
ax2.set_xlabel(r"$\beta_{\mathrm{offer}}$ (after warm-up)")
ax2.set_yticks([])
ax2.set_title("The four distributions")
plt.tight_layout()
plt.savefig("figures/ch06-traces-four-chains.png", dpi=200, bbox_inches="tight")
plt.close()
```

![Left: the trace of the offer coefficient for the four chains started from dispersed points. The gray area is the warm-up, which is discarded. Right: after the warm-up, the histograms of the four chains overlap.](figures/ch06-traces-four-chains.png)

What we are looking for (and what we see here): (i) **the four chains, started from very different points, end up in the same region** after a few dozen or a few hundred iterations (this is the *warm-up*, also called *burn-in*, which we discard); (ii) **they mix**: we can no longer tell which chain each point comes from; (iii) the histograms of the four chains **coincide**. Yet the picture is not enough: a trace can look "stationary" to the eye while the chain is exploring barely a corner of the distribution. We put a number on it with the **Gelman-Rubin $\widehat R$**.

> 📐 **The idea of $\widehat R$ (R-hat).** If $m$ chains of length $n$ have converged to the same distribution, the variability **between** the chains should not exceed the variability **within** each chain. Let $\bar\theta_j$ and $s_j^2$ be the mean and variance of chain $j$, and $\bar\theta$ the overall mean. We compute
> $$W=\frac1m\sum_j s_j^2\quad(\text{within-chain variance}),\qquad B=\frac{n}{m-1}\sum_j(\bar\theta_j-\bar\theta)^2\quad(\text{between-chain variance}),$$
> then the best estimate of the variance of the target distribution, $\widehat{\mathrm{var}}^+=\dfrac{n-1}{n}W+\dfrac Bn$, which **overestimates** that variance as long as the chains have not converged. We set
> $$\widehat R=\sqrt{\frac{\widehat{\mathrm{var}}^+}{W}}\ \ge\ 1\ \text{(approximately)}.$$
> If the chains are well mixed, $B/n$ is negligible compared with $W$ and $\widehat R\approx1$; if each one is stuck in a different corner, $B/n$ is no longer negligible compared with $W$ and $\widehat R$ rises clearly above 1. Today we use the **"split"** version (*split*-$\widehat R$): each chain is cut into two halves before the calculation, which also detects a chain that drifts slowly (its two halves do not look alike). The current recommendation is $\widehat R<1.01$ (the old threshold of 1.1 is considered too lax).

```python hide
def split_rhat(ch):
    """ch: array (m chains, n iterations). Gelman-Rubin split R-hat."""
    m, n = ch.shape
    half = n // 2
    parts = np.concatenate([ch[:, :half], ch[:, half:2 * half]], axis=0)            # 2m chains of length n/2
    M, N = parts.shape
    W = parts.var(axis=1, ddof=1).mean()
    B = N * parts.mean(axis=1).var(ddof=1)
    var_plus = (N - 1) / N * W + B / N
    return np.sqrt(var_plus / W)

def ess_total(ch):
    return sum(ess(ch[c]) for c in range(ch.shape[0]))                              # sum of the ESS of each chain

rows = []
for jj, name in enumerate(names):
    rows.append({"parameter": name, "R-hat (warm-up included)": round(split_rhat(chains[:, :, jj]), 4),
                 "R-hat (warm-up discarded)": round(split_rhat(kept[:, :, jj]), 4),
                 "ESS": round(ess_total(kept[:, :, jj]))})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
parameter  R-hat (warm-up included)  R-hat (warm-up discarded)  ESS
    const                    1.0037                     1.0010 1281
    offer                    1.0064                     1.0023 1276
    age_c                    1.0163                     1.0009 1114
   Social                    1.0022                     1.0037 1158
  Website                    1.0043                     1.0024 1205
```

The following table gives the $\widehat R$ of each coefficient, with and without the warm-up, and the total ESS:

| coefficient | $\widehat R$ (warm-up included) | $\widehat R$ (warm-up discarded) | ESS |
|---|---:|---:|---:|
| constant | 1.0037 | 1.0010 | 1,281 |
| offer | 1.0064 | 1.0023 | 1,276 |
| age | **1.0163** | 1.0009 | 1,114 |
| Social | 1.0022 | 1.0037 | 1,158 |
| Website | 1.0043 | 1.0024 | 1,205 |

Two lessons. First, **discarding the warm-up improves the diagnostic**: if we keep the first 1,000 iterations, the $\widehat R$ of age is 1.016 (above the threshold of 1.01); once the warm-up is removed, all five $\widehat R$ values are below 1.004: the four chains say the same thing. (The effect is modest here because the distribution is almost Gaussian and the chain settles into it quickly; in a harder model, the warm-up can make the difference between $\widehat R=1.5$ and $\widehat R=1.00$.) Second, the **ESS** values are around 1,100 to 1,300: to estimate a mean or a 95% credible interval, the usual rule is to aim for at least 400 to 1,000, and we are above that. (Extreme quantiles need more.)

> ⚠️ **What our ESS simplifies.** We add up the ESS of each chain. Software packages (Stan, ArviZ) use a version that combines the autocorrelations of all the chains with rank transformations: it is more reliable for heavy-tailed distributions. For our needs, the order of magnitude is the same.

**What happens when convergence fails?** A diagnostic is only worth something if you have seen, at least once, what it looks like when it detects something. Take a target distribution with **two humps**, an equal mixture of $\mathcal N(-4,1)$ and $\mathcal N(4,1)$ (exact mean: 0), and run four Metropolis chains from the starting points $-6,-2,2,6$, with a small step (0.5), then a large one (6):

| step | means of the 4 chains | overall mean | $\widehat R$ | ESS |
|---:|---|---:|---:|---:|
| 0.5 | −4.08, 3.71, 4.06, 3.92 | 1.90 | **3.072** | 546 |
| 6.0 | −0.16, 0.16, −0.28, 0.17 | −0.03 | 1.002 | 1,430 |

```python hide
def log_bimodal(x):
    return np.logaddexp(stats.norm.logpdf(x, -4, 1), stats.norm.logpdf(x, 4, 1))

rows, traces_b = [], {}
for step in (0.5, 6.0):
    rng = np.random.default_rng(641)
    ch = np.array([metropolis_1d(log_bimodal, x0, n=5000, step=step, rng=rng)[0] for x0 in (-6, -2, 2, 6)])
    traces_b[step] = ch
    rows.append({"step": step, "means of the 4 chains": np.round(ch[:, 1000:].mean(axis=1), 2),
                 "overall mean": round(ch[:, 1000:].mean(), 2),
                 "R-hat": round(split_rhat(ch[:, 1000:]), 3), "ESS": round(ess_total(ch[:, 1000:]))})
print(pd.DataFrame(rows).to_string(index=False))
print("exact mean of the target distribution: 0.00")
```
<!--output-->
```text
 step      means of the 4 chains  overall mean  R-hat  ESS
  0.5  [-4.08, 3.71, 4.06, 3.92]          1.90  3.072  546
  6.0 [-0.16, 0.16, -0.28, 0.17]         -0.03  1.002 1430
exact mean of the target distribution: 0.00
```

With the small step, each chain gets **trapped in one hump**: one chain stayed around $-4$, the three others around $+4$; the overall mean is 1.90 instead of 0; and $\widehat R$ is 3.07, very far from 1. Notice that the ESS (546) looks respectable: it is computed chain by chain and does not see that a hump is missing. **Only the comparison between chains (the $\widehat R$) raises the alarm.** Worse still: if we had run *only one chain*, we would have found a mean close to $-4$ or $+4$ with a nice narrow credible interval, **completely wrong**: nothing in a single chain signals that a hump is missing. This is why we always run **several chains from dispersed starting points**. With the large step, the chains jump from one hump to the other: $\widehat R=1.002$ and the overall mean (−0.03) is close to 0.

> 💡 **The most important diagnostic: several dispersed chains.** Almost all convergence problems show up when we compare chains started from different points. **Never settle for a single chain.**

### 6.4.2 Is the model plausible? Posterior predictive checks

Even if the chain is perfect, the model can be wrong. The common-sense test is this: **if the model were true, would the data it simulates look like the real data?** This is the **posterior predictive check**.

> **Procedure.** (1) Draw a set of parameters $\theta^{(s)}$ from the posterior. (2) Simulate a **replicated dataset** $y^{\mathrm{rep},(s)}$ with this $\theta^{(s)}$, of the same size as the observed data. (3) Compute a **test statistic** $T$ (a feature that worries us: variance, maximum, proportion of zeros…) on each replicated dataset. (4) Compare the observed $T(y)$ with the distribution of the $T(y^{\mathrm{rep}})$. The **Bayesian p-value** $p_B=P\bigl(T(y^{\mathrm{rep}})\ge T(y)\mid y\bigr)$ is the fraction of replicates at or above the observed value: a value close to 0 or 1 signals a disagreement.

*Note:* this is not a test in the sense of volume I: $p_B$ is not uniform when the model is true (it is conservative, because the data are used twice: to fit the model and to test it). We use it as an **indicator of disagreement**, not as a decision threshold.

**Back to the Poisson model of 6.1.8.** We had modeled the annual number of orders `orders_per_year` of the 504 customers acquired through the Shop channel by a Poisson distribution with a common parameter $\lambda$, and obtained the posterior $\mathrm{Gamma}(2{,}087,\ 504.5)$. It looked perfect: a narrow interval. Let us put it to the test: we draw 2,000 values of $\lambda$ from this posterior, simulate for each one a dataset of 504 Poisson counts, and compare three statistics of these replicated datasets with the observed values.

| statistic | observed | replicates: mean | replicates: 2.5% – 97.5% | Bayesian $p$ |
|---|---:|---:|---|---:|
| variance / mean | 3.324 | 1.000 | [0.879, 1.127] | 0.0 |
| share of zeros | 0.109 | 0.016 | [0.006, 0.030] | 0.0 |
| maximum | 21 | 11.541 | [10, 14] | 0.0 |

```python hide
customers = pd.read_csv("data/customers.csv")
b = customers.loc[customers["acquisition_channel"] == "Shop", "orders_per_year"].to_numpy()
n_s = len(b)

def test_stats(yrep):
    """Three statistics on each dataset (rows): variance/mean, share of zeros, maximum."""
    return np.c_[yrep.var(axis=1, ddof=1) / yrep.mean(axis=1), (yrep == 0).mean(axis=1), yrep.max(axis=1)]

T_obs = test_stats(b[None, :])[0]
T_names = ["variance / mean", "share of zeros", "maximum"]

rng = np.random.default_rng(642)
lam = stats.gamma(a=2 + b.sum(), scale=1 / (0.5 + n_s)).rvs(2000, random_state=rng)      # posterior from 6.1.8
yrep_pois = rng.poisson(lam[:, None], size=(2000, n_s))                                    # 2000 replicated datasets
T_pois = test_stats(yrep_pois)

rows = []
for k_, name in enumerate(T_names):
    rows.append({"statistic": name, "observed": round(T_obs[k_], 3), "replicates: mean": round(T_pois[:, k_].mean(), 3),
                 "replicates: 2.5%": round(np.percentile(T_pois[:, k_], 2.5), 3),
                 "replicates: 97.5%": round(np.percentile(T_pois[:, k_], 97.5), 3),
                 "Bayesian p": round((T_pois[:, k_] >= T_obs[k_]).mean(), 3)})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
      statistic  observed  replicates: mean  replicates: 2.5%  replicates: 97.5%  Bayesian p
variance / mean     3.324             1.000             0.879              1.127         0.0
 share of zeros     0.109             0.016             0.006              0.030         0.0
        maximum    21.000            11.541            10.000             14.000         0.0
```

The verdict is final. The observed variance is **3.3 times the mean**, whereas the datasets replicated by the Poisson model have a ratio close to 1. The model simulates **neither as many zeros** (11% observed, about 1.6% replicated) **nor such large values** (observed maximum of 21, versus 11.5 on average in the replicates, with a 95% interval of [10, 14]). All three $p_B$ are 0: not one replicate out of 2,000 reaches the data. **The Poisson model is rejected**, and the reason is the one we suspected: customers are heterogeneous.

**Repair: the negative binomial distribution.** We assume that the Poisson parameter **varies from one customer to another** according to a gamma distribution. When we integrate out this variation (a Gamma-Poisson mixture, already met in chapter 2, section 2.3.3), the number of orders follows a **negative binomial** distribution with mean $\mu$ and dispersion parameter $k$: $\mathrm{Var}=\mu+\mu^2/k$. When $k\to\infty$, we recover Poisson; the smaller $k$ is, the stronger the overdispersion. There is no conjugacy any more, so… we use our MCMC. Let us parametrize $\theta=(\log\mu,\log k)$ to work on real numbers, with wide priors $\log\mu\sim\mathcal N(1,2^2)$ and $\log k\sim\mathcal N(0,2^2)$.

```python hide
def log_post_nb(theta):
    mu, k = np.exp(theta[0]), np.exp(theta[1])
    log_lik = stats.nbinom.logpmf(b, k, k / (k + mu)).sum()
    log_prior = -0.5 * ((theta[0] - 1) / 2) ** 2 - 0.5 * ((theta[1] - 0) / 2) ** 2
    return log_lik + log_prior

rng = np.random.default_rng(643)
pilot, _ = metropolis_multi(log_post_nb, np.array([np.log(b.mean()), 0.0]), 3000, np.diag([0.003, 0.02]), rng)
cov_nb = np.cov(pilot[500:].T) * (2.38**2 / 2)                        # covariance estimated on a pilot run

chains_nb, rates_nb = [], []
for c in range(4):
    start = np.array([np.log(b.mean()) + rng.normal(0, 0.3), rng.normal(0, 1.0)])
    ch, rt = metropolis_multi(log_post_nb, start, 5000, cov_nb, rng)
    chains_nb.append(ch[1000:]); rates_nb.append(rt)
chains_nb = np.array(chains_nb)
print("acceptance rates:", np.round(rates_nb, 3))
print("R-hat (log mu, log k):", [round(float(split_rhat(chains_nb[:, :, i])), 4) for i in range(2)],
      "| ESS:", [int(round(ess_total(chains_nb[:, :, i]))) for i in range(2)])

mu_s, k_s = np.exp(chains_nb[:, :, 0].ravel()), np.exp(chains_nb[:, :, 1].ravel())
print(f"mu: mean {mu_s.mean():.3f}  95% interval [{np.percentile(mu_s, 2.5):.3f}, {np.percentile(mu_s, 97.5):.3f}]")
print(f"k : median {np.median(k_s):.3f}  95% interval [{np.percentile(k_s, 2.5):.3f}, {np.percentile(k_s, 97.5):.3f}]")
print(f"reminder, Poisson (6.1.8): 95% interval of lambda [3.961, 4.316], width {4.316 - 3.961:.3f} | negative binomial: width for mu {np.diff(np.percentile(mu_s, [2.5, 97.5]))[0]:.3f}")
```
<!--output-->
```text
acceptance rates: [0.365 0.352 0.357 0.354]
R-hat (log mu, log k): [1.0029, 1.0019] | ESS: [1951, 2241]
mu: mean 4.134  95% interval [3.817, 4.457]
k : median 1.817  95% interval [1.513, 2.199]
reminder, Poisson (6.1.8): 95% interval of lambda [3.961, 4.316], width 0.355 | negative binomial: width for mu 0.639
```

The chains are healthy (acceptance rates of 0.35 to 0.37; $\widehat R$ of 1.0029 for $\log\mu$ and 1.0019 for $\log k$; ESS of 1,951 and 2,241). The posterior mean of $\mu$ is 4.134 (95% interval [3.817, 4.457]); the dispersion $k$ has median 1.817 (interval [1.513, 2.199]), far from the infinity of Poisson. Note above all that **the credible interval of the mean is wider than that of the Poisson model** (width 0.639 versus 0.355): the Poisson model **underestimated the uncertainty** by placing it all on a single mean, when customers vary. This is the typical effect of a model that is too simple: intervals that are too narrow. Since the data are simulated, the truth is known: the generator does use a dispersion of $k=2$ (with, in addition, other sources of heterogeneity such as taste for the products and age), so the estimated $k$ is consistent. Let us check the repaired model again with the same statistics:

| statistic | observed | replicates: mean | replicates: 2.5% – 97.5% | Bayesian $p$ |
|---|---:|---:|---|---:|
| variance / mean | 3.324 | 3.287 | [2.653, 4.049] | 0.434 |
| share of zeros | 0.109 | 0.117 | [0.083, 0.155] | 0.667 |
| maximum | 21 | 22.964 | [17, 32] | 0.714 |

```python hide
idx = rng.choice(len(mu_s), 2000, replace=False)
p_nb = k_s[idx] / (k_s[idx] + mu_s[idx])
yrep_nb = rng.negative_binomial(k_s[idx][:, None], p_nb[:, None], size=(2000, n_s))
T_nb = test_stats(yrep_nb)

rows = []
for k_, name in enumerate(T_names):
    rows.append({"statistic": name, "observed": round(T_obs[k_], 3), "replicates: mean": round(T_nb[:, k_].mean(), 3),
                 "replicates: 2.5%": round(np.percentile(T_nb[:, k_], 2.5), 3),
                 "replicates: 97.5%": round(np.percentile(T_nb[:, k_], 97.5), 3),
                 "Bayesian p": round((T_nb[:, k_] >= T_obs[k_]).mean(), 3)})
print(pd.DataFrame(rows).to_string(index=False))

fig, axes = plt.subplots(2, 3, figsize=(10.5, 5.2))
for row, (T_rep, title, color) in enumerate([(T_pois, "Poisson", ORANGE), (T_nb, "negative binomial", BLUE)]):
    for col in range(3):
        ax = axes[row, col]
        ax.hist(T_rep[:, col], bins=30, color=color, alpha=0.75)
        ax.axvline(T_obs[col], color=RED, lw=2.0)
        if row == 0:
            ax.set_title(T_names[col])
        ax.set_yticks([])
        if col == 0:
            ax.set_ylabel(title, color=color, fontsize=11)
        ax.grid(False)
for row in range(2):
    axes[row, 0].text(0.92, 0.95, "red line:\nobserved", transform=axes[row, 0].transAxes, ha="right", va="top", color=RED, fontsize=9)
plt.tight_layout()
plt.savefig("figures/ch06-ppc-poisson-negbin.png", dpi=200, bbox_inches="tight")
plt.close()
```
<!--output-->
```text
      statistic  observed  replicates: mean  replicates: 2.5%  replicates: 97.5%  Bayesian p
variance / mean     3.324             3.287             2.653              4.049       0.434
 share of zeros     0.109             0.117             0.083              0.155       0.667
        maximum    21.000            22.964            17.000             32.000       0.714
```

![Posterior predictive check of two models for the annual number of orders of customers from the Shop channel. Top, the Poisson model: the histograms of the three replicated statistics (variance over mean, share of zeros, maximum) are far from the observed value (red line). Bottom, the negative binomial: the observed value sits in the middle of the replicates.](figures/ch06-ppc-poisson-negbin.png)

This time, the three observed statistics fall **in the middle** of the replicates (the $p_B$ are far from 0 and 1). The figure sums up the moral: at the top, the data (red line) are outside the cloud of Poisson replicates; at the bottom, they are inside that of the negative binomial. **The model is not "proved true"** (none ever is), but it has passed three tests that the other failed.

> ⚠️ **Choosing your test statistics.** A predictive check only detects the flaws you thought of testing. Choose statistics that **are not directly fitted** by the model (the mean, which the model reproduces by construction, would reveal nothing) and that match your **worries**: tails, zeros, skewness, dependence over time, etc.

### 6.4.3 Is the prior reasonable? The *prior* predictive check

Even before looking at the data, we can ask what **the prior alone implies**. We simulate parameters from the prior, then data from the model: this gives the **prior predictive** distribution. If it gives huge probabilities to absurd scenarios, the prior is badly chosen.

For the logistic regression of repurchase, let us look at what wider and wider priors $\beta_j\sim\mathcal N(0,s^2)$ mean, by computing, for each draw of $\beta$, the **predicted proportion of customers who buy again** (the actual observed repurchase rate is 0.509):

| standard deviation $s$ of the prior | predicted rate (5% – 95%) | draws with rate $<5$% or $>95$% | customers with $p<1$% or $>99$% (on average) |
|---:|---|---:|---:|
| 0.5 | [0.28, 0.71] | 0.0% | 0.0% |
| 1.5 | [0.12, 0.90] | 2.8% | 8.6% |
| 2.5 | [0.05, 0.94] | 9.2% | 28.7% |
| 10 | [0.01, 0.99] | 19.3% | 79.2% |

```python hide
rng = np.random.default_rng(644)
sigmoid = lambda u: 1 / (1 + np.exp(-u))
results, rows = {}, []
for s in (0.5, 1.5, 2.5, 10.0):
    betas = rng.normal(0, s, size=(3000, Xm.shape[1]))
    p_ind = sigmoid(betas @ Xm.T)                                     # (3000 draws, 2000 customers)
    rate = p_ind.mean(axis=1)                                         # repurchase rate predicted for each draw
    results[s] = rate
    rows.append({"prior std dev s": s, "predicted rate: 5%-95%": f"[{np.percentile(rate, 5):.2f}, {np.percentile(rate, 95):.2f}]",
                 "draws with rate < 5% or > 95%": f"{np.mean((rate < 0.05) | (rate > 0.95)):.1%}",
                 "customers with p < 1% or > 99% (on average)": f"{np.mean((p_ind < 0.01) | (p_ind > 0.99)):.1%}"})
print(pd.DataFrame(rows).to_string(index=False))
print("\nactual observed repurchase rate:", y.mean().round(3))
```
<!--output-->
```text
 prior std dev s predicted rate: 5%-95% draws with rate < 5% or > 95% customers with p < 1% or > 99% (on average)
             0.5           [0.28, 0.71]                          0.0%                                        0.0%
             1.5           [0.12, 0.90]                          2.8%                                        8.6%
             2.5           [0.05, 0.94]                          9.2%                                       28.7%
            10.0           [0.01, 0.99]                         19.3%                                       79.2%

actual observed repurchase rate: 0.509
```

How to read it: with $s=0.5$, the prior is **too tight**: it allows practically only rates between 30% and 70%, although we do not know in advance that they lie in this range. With $s=10$, the prior is **absurd**: on average, **79% of the customers** have an individual repurchase probability below 1% or above 99%, and in one draw out of five the overall rate is below 5% or above 95%. There is nothing "ignorant" about that: it is a very strong opinion, which we have no reason to hold. The choice $s=2.5$ of section 6.3.5 is already **generous** (29% of customers with an extreme individual probability), and $s=1.5$ more cautious (9%). Both allow a **wide range of overall rates** without tipping into the extreme; we will check in 6.4.4 that the choice between them does not influence our conclusions. Here is the picture:

```python hide
fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.2), sharey=True)
for ax, s, col in zip(axes, (0.5, 2.5, 10.0), (ORANGE, BLUE, VIOLET)):
    ax.hist(results[s], bins=np.linspace(0, 1, 41), color=col, alpha=0.8)
    ax.axvline(y.mean(), color="#0b0b0b", lw=1.0, ls="--")
    ax.set_title(f"prior $\\mathcal{{N}}(0, {s:g}^2)$", color=col)
    ax.set_xlabel("predicted repurchase rate (prior draw)")
    ax.set_yticks([])
    ax.grid(False)
axes[0].text(0.03, 0.97, "dashed line:\nobserved rate\n(0.51)", transform=axes[0].transAxes, ha="left", va="top", fontsize=9)
plt.tight_layout()
plt.savefig("figures/ch06-prior-predictive.png", dpi=200, bbox_inches="tight")
plt.close()
```

![Overall repurchase rate predicted by the prior alone, for three widths of the prior on the logistic regression coefficients. Too tight (left): all the models predict roughly the same rate. Reasonable (middle): a broad range of plausible rates. Too wide (right): the mass piles up near 0 and 1, absurd scenarios.](figures/ch06-prior-predictive.png)

> 💡 **Rule of thumb.** We cannot check a prior against the data (that would be using them twice), but we can check its **consequences** for quantities we understand (a rate, a mean, a duration). If the prior produces scenarios you would find ridiculous, tighten it.

### 6.4.4 Comparing models: Bayes factor and WAIC

**The Bayes factor.** Let us compare two models (or two hypotheses) $H_0$ and $H_1$ with Bayes' theorem applied to models:
$$\frac{P(H_1\mid y)}{P(H_0\mid y)}=\underbrace{\frac{p(y\mid H_1)}{p(y\mid H_0)}}_{\text{Bayes factor }\mathrm{BF}_{10}}\times\frac{P(H_1)}{P(H_0)},$$
where $p(y\mid H)=\int p(y\mid\theta,H)\,p(\theta\mid H)\,d\theta$ is the **marginal likelihood** (the average of the likelihood over the prior). The $\mathrm{BF}_{10}$ measures how far the data shift the odds in favor of $H_1$.

*Worked by hand.* A coin (or an offer) gives $y$ successes in $n$ trials. $H_0$: $\theta=0.5$ exactly. $H_1$: $\theta$ is unknown, with a uniform prior on $[0,1]$. Then $p(y\mid H_0)=\binom ny0.5^n$ and
$$p(y\mid H_1)=\binom ny\int_0^1\theta^y(1-\theta)^{n-y}d\theta=\binom ny B(y+1,n-y+1)=\frac1{n+1}.$$
(A remarkable result: with a uniform prior, **every** value of $y$ between 0 and $n$ is equally probable a priori.) For $n=10,\ y=7$: $p(y\mid H_0)=120/1024=0.1172$ and $p(y\mid H_1)=1/11=0.0909$. So $\mathrm{BF}_{10}=0.0909/0.1172=0.776$: the data are **slightly more probable under $H_0$** than under $H_1$. Seven successes out of ten are not enough to give up on the fair coin! The two-sided frequentist p-value is 0.34: the same message. Applied to three cases (uniform prior under $H_1$, prior probabilities 50/50):

| case | frequency | p-value (two-sided) | $\mathrm{BF}_{10}$ | $P(H_1\mid\text{data})$ |
|---|---:|---:|---:|---:|
| 7 repurchases out of 10 | 0.7000 | 0.34 | 0.776 | 0.437 |
| offer: 578 out of 1,015 | 0.5695 | $1.1\times10^{-5}$ | 720 | 0.999 |
| 50,400 out of 100,000 | 0.5040 | 0.012 | 0.0972 | 0.089 |

```python hide
from scipy.special import gammaln

def log_bf10(y_, n_):
    """log of the Bayes factor of H1 (theta ~ U(0,1)) against H0 (theta = 0.5)."""
    log_m1 = -np.log(n_ + 1)
    log_m0 = gammaln(n_ + 1) - gammaln(y_ + 1) - gammaln(n_ - y_ + 1) + n_ * np.log(0.5)
    return log_m1 - log_m0

cases = [("7 repurchases out of 10", 7, 10), ("offer: 578 out of 1,015", 578, 1015), ("50,400 out of 100,000", 50_400, 100_000)]
rows = []
for name, yy_, nn in cases:
    bf = np.exp(log_bf10(yy_, nn))
    rows.append({"case": name, "frequency": round(yy_ / nn, 4), "p-value (two-sided)": f"{stats.binomtest(yy_, nn, 0.5).pvalue:.2g}",
                 "BF10": f"{bf:.3g}", "P(H1 | data) if prior 50/50": f"{bf / (1 + bf):.3f}"})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
                   case  frequency p-value (two-sided)   BF10 P(H1 | data) if prior 50/50
7 repurchases out of 10     0.7000                0.34  0.776                       0.437
offer: 578 out of 1,015     0.5695             1.1e-05    720                       0.999
  50,400 out of 100,000     0.5040               0.012 0.0972                       0.089
```

Three cases, three lessons. (1) *Few data*: the Bayes factor of 0.78 and the p-value of 0.34 agree: we cannot conclude. (2) *Lots of data and a large gap* (578 out of 1,015): both approaches firmly reject $H_0$. (3) The last case is **Lindley's paradox**: with 100,000 observations and a frequency of 50.4%, the frequentist p-value is small (0.012: "significant at the 5% level", even at 2%), whereas the Bayes factor ($0.097$) **favors $H_0$ by a factor of 10**: a gap of 0.4 points is ridiculous compared with what hypothesis $H_1$ predicts (it spreads its probability over the whole interval $[0,1]$). The p-value lets itself be impressed by the sample size; the Bayes factor penalizes the hypothesis that needlessly "dilutes" its probability. This is also the **weak point** of the Bayes factor: it **depends strongly on the prior** (here, the uniform spread under $H_1$). A prior more concentrated around 0.5 would give a different result.

> ⚠️ **Caution.** The Bayes factor is very sensitive to the choice of the prior on the parameters. It is hard to compute for complex models (an integral in high dimension). Many Bayesian practitioners prefer predictive tools such as the WAIC below.

**The WAIC: judging a model by its predictions.** The idea: a good model is one that **predicts new data well**. The **WAIC** (*widely applicable information criterion*) estimates out-of-sample predictive quality from the posterior draws alone:
$$\mathrm{lppd}=\sum_{i=1}^n\log\!\Big(\frac1S\sum_{s=1}^S p(y_i\mid\theta^{(s)})\Big),\qquad p_{\mathrm{WAIC}}=\sum_{i=1}^n\mathrm{Var}_s\big[\log p(y_i\mid\theta^{(s)})\big],\qquad \mathrm{WAIC}=-2\,(\mathrm{lppd}-p_{\mathrm{WAIC}}).$$
The first term measures the fit to the data (the larger it is, the better the model fits); $p_{\mathrm{WAIC}}$ is the **effective number of parameters**, a penalty that punishes complexity (it is the Bayesian analogue of the AIC penalty, section 1.4). **The smaller the WAIC, the better the model.** Let us compare four models of repurchase, from the simplest to the most complete, all estimated with our MCMC (the criterion is computed from the posterior draws, with no additional fitting):

| model | parameters | $p_{\mathrm{WAIC}}$ | WAIC | AIC (maximum likelihood) |
|---|---:|---:|---:|---:|
| M0: constant | 1 | 1.00 | 2,773.9 | 2,773.9 |
| M1: + offer | 2 | 1.89 | 2,745.9 | 2,746.1 |
| M2: + channel | 4 | 4.26 | 2,732.1 | 2,731.6 |
| M3: + age | 5 | 4.95 | **2,720.8** | 2,720.8 |

```python hide
def fit_mcmc_logit(columns, seed, n_chains=4, n_iter=3000, warmup=500, s=2.5):
    Xs = X[columns].to_numpy()
    mle_ = sm.Logit(y, Xs).fit(disp=0)
    dim_ = Xs.shape[1]
    cov_ = (2.38**2 / dim_) * np.atleast_2d(mle_.cov_params())
    def lp(beta):
        eta = Xs @ beta
        return np.sum(y * eta - np.logaddexp(0, eta)) - 0.5 * np.sum(beta**2) / s**2
    rng_ = np.random.default_rng(seed)
    dr = []
    for _ in range(n_chains):
        start = mle_.params + rng_.normal(0, 0.5, dim_)
        ch, _ = metropolis_multi(lp, start, n_iter, cov_, rng_)
        dr.append(ch[warmup:])
    return np.concatenate(dr)[::5], Xs, mle_                           # thinning: 1 draw out of 5

def waic(dr, Xs):
    eta = dr @ Xs.T                                                   # (S draws, n customers)
    ll = y * eta - np.logaddexp(0, eta)                               # log p(y_i | theta_s)
    S = ll.shape[0]
    lppd_i = np.logaddexp.reduce(ll, axis=0) - np.log(S)
    pw_i = ll.var(axis=0, ddof=1)
    elpd_i = lppd_i - pw_i
    return -2 * elpd_i.sum(), pw_i.sum(), -2 * elpd_i

models = {"M0: constant": ["const"], "M1: + offer": ["const", "offer"],
          "M2: + channel": ["const", "offer", "Social", "Website"], "M3: + age": ["const", "offer", "Social", "Website", "age_c"]}
res, pointwise = [], {}
for i, (name, cols) in enumerate(models.items()):
    dr, Xs, mle_ = fit_mcmc_logit(cols, seed=650 + i)
    w, pw, pt = waic(dr, Xs)
    pointwise[name] = pt
    res.append({"model": name, "parameters": len(cols), "p_WAIC": round(pw, 2), "WAIC": round(w, 1), "AIC (MLE)": round(mle_.aic, 1)})
tab = pd.DataFrame(res)
tab["WAIC - min"] = (tab["WAIC"] - tab["WAIC"].min()).round(1)
print(tab.to_string(index=False))

for a, b_ in (("M0: constant", "M1: + offer"), ("M1: + offer", "M2: + channel"), ("M2: + channel", "M3: + age")):
    diff = pointwise[a] - pointwise[b_]
    print(f"{a[:2]} - {b_[:2]}: difference in WAIC = {diff.sum():6.1f}, standard error = {np.sqrt(len(diff) * diff.var(ddof=1)):.1f}")
```
<!--output-->
```text
        model  parameters  p_WAIC   WAIC  AIC (MLE)  WAIC - min
 M0: constant           1    1.00 2773.9     2773.9        53.1
  M1: + offer           2    1.89 2745.9     2746.1        25.1
M2: + channel           4    4.26 2732.1     2731.6        11.3
    M3: + age           5    4.95 2720.8     2720.8         0.0
M0 - M1: difference in WAIC =   27.9, standard error = 10.9
M1 - M2: difference in WAIC =   13.8, standard error = 8.5
M2 - M3: difference in WAIC =   11.4, standard error = 7.0
```

The WAIC **decreases** as we add the offer, then the channel, then age. The $p_{\mathrm{WAIC}}$ is very close to the number of parameters (as it should be for a regular model with plenty of data), and the WAIC is almost equal to the AIC computed by maximum likelihood: with a diffuse prior and plenty of data, the two criteria tell the same story. The last lines compare the gains with their **uncertainty** (a WAIC on its own means nothing: only the **differences between models** matter, along with their standard errors). A difference is considered "clear" if it exceeds about two standard errors. Here, the offer brings a clear gain (27.9 ± 10.9, or 2.6 standard errors); the channel (13.8 ± 8.5) and age (11.4 ± 7.0) bring gains of about 1.6 standard errors: **plausible but not settled** by the WAIC alone. This does not contradict section 6.3.5, where the credible intervals of age and of the Social channel exclude 0: the WAIC answers the question "*does this coefficient improve the prediction of new customers?*", not "*is this coefficient different from zero?*".

**Sensitivity to the prior (6.1.6, done at last).** Let us finish with the promised sensitivity analysis: does the offer coefficient change if we modify the standard deviation $s$ of the prior? (Posterior mean and 95% credible interval; maximum likelihood gives 0.493.)

| $s$ | posterior mean of $\beta_{\text{offer}}$ | 95% interval |
|---:|---:|---|
| 0.5 | 0.476 | [0.291, 0.653] |
| 1.5 | 0.488 | [0.296, 0.672] |
| 2.5 | 0.492 | [0.314, 0.665] |
| 10 | 0.494 | [0.321, 0.658] |

```python hide
rows = []
for i, s_ in enumerate((0.5, 1.5, 2.5, 10.0)):
    dr, Xs, mle_ = fit_mcmc_logit(["const", "offer", "Social", "Website", "age_c"], seed=660 + i, s=s_)
    bo = dr[:, 1]
    rows.append({"prior s": s_, "posterior mean of beta_offer": round(bo.mean(), 3),
                 "95% low": round(np.percentile(bo, 2.5), 3), "95% high": round(np.percentile(bo, 97.5), 3)})
print(pd.DataFrame(rows).to_string(index=False))
print("reminder: MLE of beta_offer =", round(mle.params[1], 3))
```
<!--output-->
```text
 prior s  posterior mean of beta_offer  95% low  95% high
     0.5                         0.476    0.291     0.653
     1.5                         0.488    0.296     0.672
     2.5                         0.492    0.314     0.665
    10.0                         0.494    0.321     0.658
reminder: MLE of beta_offer = 0.493
```

The results are almost identical for the four priors (posterior mean from 0.476 to 0.494, versus 0.493 for maximum likelihood), including the very tight prior ($s=0.5$, which pulls the coefficient slightly toward 0) and the very wide one ($s=10$): **our conclusions do not depend on the prior**, because 2,000 observations are enough to dominate it. This is the comfortable situation described in 6.1.6, but it would not have happened with 20 customers.

### 6.4.5 The Bayesian workflow on one page

Here is the checklist that sums up this section. It is the Bayesian extension of the approach of volume I ("describe, draw, check").

1. **Write the model**: likelihood and prior. Say why.
2. **Check the prior** (6.4.3): does the prior predictive distribution produce plausible scenarios?
3. **Fit** with several dispersed chains (6.3), warm-up discarded.
4. **Diagnose the algorithm** (6.4.1): "hairy caterpillar" traces, $\widehat R<1.01$, an ESS of at least a few hundred for each parameter of interest. If it fails: change the step, reparametrize, run longer.
5. **Check the model** (6.4.2): replicated datasets comparable with the data on statistics that worry you. If it fails: enrich the model (as with the negative binomial).
6. **Analyze the sensitivity** (6.1.6): redo it with other reasonable priors; does the conclusion change?
7. **Compare** models if needed (WAIC, or the Bayes factor in full knowledge of its limits).
8. **Report**: the model, the priors, the diagnostics, the credible intervals, the limitations.

> ✅ **Key takeaways (6.4).**
> - Two independent risks: **the algorithm** has not converged, or **the model** is wrong. A diagnostic that passes proves nothing; a diagnostic that fails signals a problem.
> - **Convergence**: several dispersed chains, warm-up discarded, "hairy caterpillar" traces, $\widehat R<1.01$, sufficient ESS. A single chain trapped in one mode signals nothing: it is the comparison between chains that detects the problem.
> - **Posterior predictive check**: simulate replicated data with the fitted model and compare them with the data on targeted statistics. The Poisson model fails (overdispersion), the negative binomial passes.
> - **Prior predictive check**: examine what the prior implies. A badly chosen "vague" prior (standard deviation 10 on a logit) is anything but neutral.
> - **Bayes factor** (ratio of marginal likelihoods): an intuitive measure, but very sensitive to the prior (Lindley's paradox). **WAIC**: predictive quality estimated from the draws; compare models by their **differences** and the standard errors of those differences.
> - A posterior is only valid **conditionally on the model**: checking the model is a step in its own right, never optional.

> 📒 **Practice.** Workbook, chapter 6: application 6.4, exercises 6.10 to 6.12.
