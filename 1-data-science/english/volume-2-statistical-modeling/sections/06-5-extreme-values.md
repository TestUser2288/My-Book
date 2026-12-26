## 6.5 ➕ Going further: extreme value theory

> 🧭 **Optional section.** It assumes only chapter 2 of volume I (distributions, distribution function, law of large numbers) and maximum likelihood from chapter 3. You can read it independently of sections 6.1 to 6.4. It does carry on in their spirit, though: **simulate** to understand, and **check** against a known truth.

> 💡 **Intuition.** Most of statistics is about the **center** of a distribution: the mean, the median, the standard deviation. But some decisions are made in the **tails**: "*what is the longest delivery delay I risk once a year? once every ten years?*", "*what is the largest order I should plan for?*", "*what flood level must a dike withstand?*". These are **rare** events, which often have never been observed. And **the tail of a distribution is not well described by its center**: fitting a normal distribution to data and extrapolating its tail is one of the most expensive mistakes in the history of risk management. Extreme value theory provides models that are **made for the tail**.

### 6.5.1 The problem: the tail of a normal distribution is misleading

Here is a simple example to fix ideas. The owner tracks the **delivery time** of every parcel (in days). She wants to know which delay is "so long that you see it only once in ten years". She has only ten years of data: the event she is looking for is, at best, **at the edge of what she has observed**, and often beyond it. She therefore has to **extrapolate** outside the data, and the shape of the tail decides the result.

**Three tail behaviors.**

| Type of tail | The probability of exceeding $x$ decreases like… | Examples | Index $\xi$ |
|---|---|---|---|
| **Light, bounded** | zero beyond a finite maximum | physical maximum of a travel time | $\xi<0$ (Weibull) |
| **Exponential** | $e^{-x}$: very fast (or even faster) | normal, exponential, gamma distributions | $\xi=0$ (Gumbel) |
| **Heavy** | $x^{-1/\xi}$: slowly, like a power | logistics delays, insurance losses, floods, amounts | $\xi>0$ (Fréchet) |

With a heavy tail, **enormous** values occur far more often than the normal distribution would lead you to imagine. The index $\xi$ (the "tail index" or *shape*) is the key parameter of the theory.

### 6.5.2 The fundamental theorem: the distribution of the maximum

Let $X_1,\dots,X_n$ be independent with the same distribution, and let $M_n=\max(X_1,\dots,X_n)$. What is its distribution? Easy: $P(M_n\le x)=F(x)^n$, where $F$ is the distribution function of each $X_i$. But this depends on $F$ and tends to 0 or 1. We are looking for a **limiting** distribution after normalization.

> 📐 **Worked by hand (exponential distributions).** Let $X_i\sim\mathrm{Exp}(1)$, with distribution function $F(x)=1-e^{-x}$. Normalize the maximum by shifting it by $\ln n$: for every real $x$,
> $$P\bigl(M_n-\ln n\le x\bigr)=F(x+\ln n)^n=\left(1-\frac{e^{-x}}{n}\right)^{n}\ \xrightarrow[n\to\infty]{}\ \exp\!\left(-e^{-x}\right),$$
> because $(1-a/n)^n\to e^{-a}$. The limiting distribution, with distribution function $\exp(-e^{-x})$, is called the **Gumbel** distribution. We have just proved that the maximum of $n$ exponentials, shifted by $\ln n$, approximately follows a Gumbel distribution.

> 📐 **Fisher-Tippett-Gnedenko theorem (stated without proof).** If, after a change of scale $M_n\mapsto(M_n-b_n)/a_n$, the maximum converges in distribution to a nondegenerate distribution, then this limit must have the **GEV** form (*Generalized Extreme Value*):
> $$G(z)=\exp\left\{-\left[1+\xi\,\frac{z-\mu}{\sigma}\right]^{-1/\xi}\right\},\qquad 1+\xi\frac{z-\mu}\sigma>0,$$
> with three parameters: **location** $\mu$, **scale** $\sigma>0$, **shape** $\xi$ (the case $\xi=0$ is read as the limit $\exp\{-e^{-(z-\mu)/\sigma}\}$, the Gumbel distribution).

In other words, just as there is a central limit theorem for means (volume I, section 2.4), there is a **universal result for maxima**: whatever the original distribution (or almost), the maximum of a large number of values follows a GEV distribution. Let us check it by simulation on the exponential example: we draw the maximum of 1,000 exponential variables 20,000 times, shift it by $\ln 1000\approx6.908$, and compare it with the Gumbel distribution.

| $x$ | $-1$ | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|---:|
| Simulated $P(M_n-\ln n\le x)$ | 0.0650 | 0.3685 | 0.6922 | 0.8711 | 0.9496 |
| Gumbel $\exp(-e^{-x})$ | 0.0660 | 0.3679 | 0.6922 | 0.8734 | 0.9514 |

```python hide
import numpy as np
import pandas as pd
from scipy import stats

rng = np.random.default_rng(670)
n, reps = 1000, 20_000
maxima = rng.exponential(1.0, size=(reps, n)).max(axis=1) - np.log(n)       # maximum of 1,000 exponentials, shifted by ln n
print(f"{reps} maxima of {n} exponentials, shifted by ln({n}) = {np.log(n):.3f}")
for x in (-1, 0, 1, 2, 3):
    print(f"P(M - ln n <= {x:2d}): simulated {np.mean(maxima <= x):.4f} | Gumbel exp(-exp(-x)) = {np.exp(-np.exp(-x)):.4f}")
print("Kolmogorov-Smirnov test against the Gumbel distribution:", f"statistic {stats.kstest(maxima, stats.gumbel_r.cdf).statistic:.4f}")
```
<!--output-->
```text
20000 maxima of 1000 exponentials, shifted by ln(1000) = 6.908
P(M - ln n <= -1): simulated 0.0650 | Gumbel exp(-exp(-x)) = 0.0660
P(M - ln n <=  0): simulated 0.3685 | Gumbel exp(-exp(-x)) = 0.3679
P(M - ln n <=  1): simulated 0.6922 | Gumbel exp(-exp(-x)) = 0.6922
P(M - ln n <=  2): simulated 0.8711 | Gumbel exp(-exp(-x)) = 0.8734
P(M - ln n <=  3): simulated 0.9496 | Gumbel exp(-exp(-x)) = 0.9514
Kolmogorov-Smirnov test against the Gumbel distribution: statistic 0.0044
```

The Gumbel distribution fits almost perfectly (Kolmogorov-Smirnov statistic: 0.0044). For **another type of tail**, the result is different: the maximum of heavy-tailed variables (Pareto distribution) converges to a Fréchet distribution, with $\xi>0$. The type of the limiting distribution is dictated by the **tail** of the original distribution: this is precisely why we can model a maximum without knowing the distribution of the observations.

### 6.5.3 The data: simulated delivery delays with a heavy tail

So that we can **compare with the truth**, we simulate a dataset of parcels (this really is a **simulation**, with seed 671; these are not real data). Ten years (2016-2025) of deliveries: about 3 parcels per day on average (Poisson distribution), each with a delivery time in days that follows a **generalized Pareto** distribution shifted by 1 day (the minimum time):
$$P(\text{time}>x)=\Bigl(1+\xi\,\frac{x-1}{\sigma}\Bigr)^{-1/\xi},\qquad x\ge1,$$
with $\xi=0.25$ (a moderately heavy tail: the variance is finite, but the fourth moment is not) and $\sigma=1.5$ days. We will keep these values **hidden** from our calculations: we will use them at the end to judge the estimates. The resulting dataset has 10,981 parcels over 3,652 days (3.01 per day on average); the mean delivery time is 3.04 days (standard deviation 2.89), the median 2.14, the maximum 56.32.

```python hide
rng = np.random.default_rng(671)
XI0, SIGMA0, PARCELS_PER_DAY, DAYS = 0.25, 1.5, 3.0, 3652
n_d = rng.poisson(PARCELS_PER_DAY, DAYS)
n_tot = n_d.sum()
u = rng.random(n_tot)
duration = 1 + SIGMA0 / XI0 * (u ** (-XI0) - 1)                   # inversion of the survival function (6.2.4)
date = pd.Timestamp("2016-01-01") + pd.to_timedelta(np.repeat(np.arange(DAYS), n_d), unit="D")
parcels = pd.DataFrame({"date": date, "duration": duration})

print(f"{n_tot} parcels over {DAYS} days ({n_tot / DAYS:.2f} per day on average)")
print(parcels["duration"].describe().round(2).to_string())
print(f"share of parcels delivered in more than 5 days: {(duration > 5).mean():.3%}   more than 10 days: {(duration > 10).mean():.3%}   more than 20 days: {(duration > 20).mean():.3%}")
```
<!--output-->
```text
10981 parcels over 3652 days (3.01 per day on average)
count    10981.00
mean         3.04
std          2.89
min          1.00
25%          1.46
50%          2.14
75%          3.53
max         56.32
share of parcels delivered in more than 5 days: 13.114%   more than 10 days: 2.723%   more than 20 days: 0.373%
```

The median is about 2 days, but the tail is long: 13% of the parcels take more than 5 days, 2.7% more than 10 days, and 0.37% (about one parcel in 270) more than 20 days. The longest delay of the decade is 56 days. Let us see how the shape of this tail can be read in the data, and then how to extrapolate.

### 6.5.4 First approach: block maxima

We cut the ten years into **blocks** (here, the months) and keep the **longest delay of each month**, which gives 120 maxima. By the theorem of section 6.5.2, these maxima approximately follow a GEV distribution, whose parameters we estimate by **maximum likelihood** (volume I, section 3.2). (Careful: `scipy` parameterizes the GEV with $c=-\xi$, the opposite sign to the convention of this book.)

```python hide
maxima_m = parcels.groupby(parcels["date"].dt.to_period("M"))["duration"].max().to_numpy()
print(f"{len(maxima_m)} monthly maxima: min {maxima_m.min():.2f}, median {np.median(maxima_m):.2f}, max {maxima_m.max():.2f} days")

c_hat, mu_hat, sig_hat = stats.genextreme.fit(maxima_m)
xi_hat = -c_hat
print(f"GEV fitted by maximum likelihood: mu = {mu_hat:.3f}, sigma = {sig_hat:.3f}, xi = {xi_hat:.3f}")

# Uncertainty: bootstrap (resample the 120 maxima, refit)
rng = np.random.default_rng(672)
boot = np.array([stats.genextreme.fit(rng.choice(maxima_m, len(maxima_m))) for _ in range(300)])
xi_boot = -boot[:, 0]
print(f"xi: 95% bootstrap CI [{np.percentile(xi_boot, 2.5):.3f}, {np.percentile(xi_boot, 97.5):.3f}]  (std dev {xi_boot.std():.3f})")
```
<!--output-->
```text
120 monthly maxima: min 7.68, median 15.54, max 56.32 days
GEV fitted by maximum likelihood: mu = 13.741, sigma = 4.772, xi = 0.324
xi: 95% bootstrap CI [0.213, 0.459]  (std dev 0.066)
```

The 120 monthly maxima range from 7.68 to 56.32 days (median 15.54). The maximum likelihood fit gives $\hat\mu=13.741$, $\hat\sigma=4.772$ and $\hat\xi=0.324$, with a bootstrap confidence interval for $\xi$ (300 resamples of the 120 maxima) of [0.213, 0.459] (standard deviation 0.066).

The estimate of $\xi$ is positive, which points to a heavy tail, but its **uncertainty interval is wide**: with only 120 maxima, the shape of the tail is hard to pin down. This is the major feature of extreme value theory: **by construction, you have very little data** (extremes are rare), and so the uncertainty is large.

**Return levels.** The quantity the owner really wants is the **return level** $z_T$: the value exceeded on average **once every $T$ periods** (here, $T$ months). In other words, the value such that $P(\text{monthly max}>z_T)=1/T$, that is, $G(z_T)=1-1/T$. Solving this equation with the GEV form gives
$$z_T=\mu-\frac\sigma\xi\Bigl[1-\bigl(-\ln(1-1/T)\bigr)^{-\xi}\Bigr].$$
(*Proof*: $G(z)=1-1/T\iff\bigl[1+\xi\frac{z-\mu}\sigma\bigr]^{-1/\xi}=-\ln(1-1/T)$, because $\exp(-y)=1-1/T\iff y=-\ln(1-1/T)$; raise to the power $-\xi$ and isolate $z$.) A **10-year** return level means $T=120$ months; a **100-year** one, $T=1{,}200$ months.

To show the danger of the normal distribution, we compare three calculations: (i) the fitted GEV; (ii) a **normal** distribution fitted to the same 120 maxima; (iii) the **truth**. We can compute the truth because we know the generator: the monthly maximum of a number of parcels with mean $\lambda_m=3\times30.4375$ follows exactly a GEV with parameters $\xi=\xi_0$, $\sigma=\sigma_0\lambda_m^{\xi_0}$ and $\mu=1+\sigma_0(\lambda_m^{\xi_0}-1)/\xi_0$, that is, $\mu=13.547$, $\sigma=4.637$, $\xi=0.25$. The return levels, in days, are:

| return period | truth | fitted GEV | bootstrap interval of the GEV | fitted normal |
|---|---:|---:|---|---:|
| 1 year | 29.1 | 31.5 | [27, 37] | 31.5 |
| 10 years | 56.3 | 68.5 | [51, 101] | 41.1 |
| 100 years | 104.2 | 145.8 | [89, 289] | 48.2 |

```python hide
lam_m = PARCELS_PER_DAY * 30.4375                                  # parcels per month, on average
sig_true = SIGMA0 * lam_m ** XI0
mu_true = 1 + SIGMA0 * (lam_m ** XI0 - 1) / XI0
print(f"truth: GEV(mu = {mu_true:.3f}, sigma = {sig_true:.3f}, xi = {XI0})")

def gev_level(T, mu, sigma, xi):
    return mu - sigma / xi * (1 - (-np.log(1 - 1 / T)) ** (-xi))

m_norm, s_norm = maxima_m.mean(), maxima_m.std(ddof=1)
rows = []
for T, name in ((12, "1 year"), (120, "10 years"), (1200, "100 years")):
    level_boot = np.array([gev_level(T, b[1], b[2], -b[0]) for b in boot])
    rows.append({"return": name, "truth": round(gev_level(T, mu_true, sig_true, XI0), 1),
                 "fitted GEV": round(gev_level(T, mu_hat, sig_hat, xi_hat), 1),
                 "95% bootstrap CI GEV": f"[{np.percentile(level_boot, 2.5):.0f}, {np.percentile(level_boot, 97.5):.0f}]",
                 "fitted normal": round(stats.norm.ppf(1 - 1 / T, m_norm, s_norm), 1)})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
truth: GEV(mu = 13.547, sigma = 4.637, xi = 0.25)
   return  truth  fitted GEV 95% bootstrap CI GEV  fitted normal
   1 year   29.1        31.5             [27, 37]           31.5
 10 years   56.3        68.5            [51, 101]           41.1
100 years  104.2       145.8            [89, 289]           48.2
```

The table delivers the central message. At 1 year, both fits give the same value (31.5 days, for a truth of 29.1): we are **inside** the range of the data. But at 10 years and then at 100 years, **the normal distribution collapses**: it predicts 41 and then 48 days, when the truth is 56 and then 104 days. At 100 years it is off by more than half, and in the **reassuring** direction. The GEV errs on the high side instead: 68.5 days at 10 years (truth 56) and 146 at 100 years (truth 104), because its $\hat\xi=0.32$ is a little above the true $0.25$ (a small error on $\xi$ is amplified by extrapolation). But **its confidence interval contains the truth** ([51, 101] at 10 years, [89, 289] at 100 years), and it is **very wide** at 100 years: this is honest, because we are extrapolating to ten times the length of the data. Remember: the normal distribution does not just produce errors, it produces **reassuring** errors, and **without warning** (an interval computed with this model would stay narrow, very far from the truth).

```python hide
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, AQUA, VIOLET, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#e34948"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e1e0d9", "grid.linewidth": 0.6, "axes.facecolor": "#fcfcfb",
                     "figure.facecolor": "#fcfcfb", "savefig.facecolor": "#fcfcfb",
                     "legend.frameon": False, "font.size": 10})

n_m = len(maxima_m)
ordered = np.sort(maxima_m)
T_emp = (n_m + 1) / (n_m + 1 - np.arange(1, n_m + 1))                 # empirical return period (Weibull positions)
Tg = np.logspace(np.log10(1.2), np.log10(3000), 200)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.2), gridspec_kw={"width_ratios": [1.25, 1]})
ax1.semilogx(Tg, gev_level(Tg, mu_true, sig_true, XI0), color="#0b0b0b", lw=1.4, ls="--")
ax1.semilogx(Tg, gev_level(Tg, mu_hat, sig_hat, xi_hat), color=BLUE, lw=2.0)
ax1.semilogx(Tg, stats.norm.ppf(1 - 1 / Tg, m_norm, s_norm), color=ORANGE, lw=2.0)
ax1.semilogx(T_emp, ordered, "o", color="#52514e", ms=3.5)
ax1.axvline(120, color="#898781", lw=0.8, ls=":")
ax1.text(125, 5, "10 years", color="#52514e", fontsize=9)
ax1.text(1.3, 66, "fitted GEV", color=BLUE, fontsize=10)
ax1.text(1.3, 60, "fitted normal", color=ORANGE, fontsize=10)
ax1.text(1.3, 54, "truth (dashed)", color="#0b0b0b", fontsize=10)
ax1.text(1.3, 48, "dots: observed maxima", color="#52514e", fontsize=9)
ax1.set_xlabel("return period (in months, logarithmic scale)")
ax1.set_ylabel("maximum delay (days)")
ax1.set_title("Return levels")
ax1.set_ylim(0, 70)

# Right panel: mean excess function (choice of the threshold, see 6.5.5)
x_all = parcels["duration"].to_numpy()
thresholds = np.quantile(x_all, np.linspace(0.70, 0.995, 60))
mean_excess = np.array([x_all[x_all > s_].mean() - s_ for s_ in thresholds])
ax2.plot(thresholds, mean_excess, color=BLUE, lw=1.8)
ax2.set_xlabel("threshold $u$ (days)")
ax2.set_ylabel("mean excess above $u$ (days)")
ax2.set_title("Mean excess: nearly linear if the tail is GPD")
plt.tight_layout()
plt.savefig("figures/ch06-extremes-return-levels.png", dpi=200, bbox_inches="tight")
plt.close()
```

![Left: return levels estimated from the 120 monthly maxima of (simulated) delivery delays. The fitted normal distribution (orange) strongly underestimates the return levels of long periods, while the GEV (blue) keeps the right order of magnitude, with a slight tendency to overestimate and a confidence interval that contains the truth (black dashes). Right: the mean excess of the delays above a threshold, as a function of the threshold; a roughly linear relationship points to a GPD-type tail.](figures/ch06-extremes-return-levels.png)

### 6.5.5 Second approach: excesses over a threshold (POT)

Keeping a single maximum per month **throws away** a lot of information: the second longest delay of one month may be longer than the maximum of another. The **POT** approach (*peaks over threshold*) uses **all the values that exceed a high threshold $u$**.

> 📐 **Pickands-Balkema-de Haan theorem (stated without proof).** For a high enough threshold $u$, the distribution of the **excesses** $X-u$ given $X>u$ is approximately a **generalized Pareto** distribution (GPD):
> $$P(X-u>y\mid X>u)\approx\Bigl(1+\xi\,\frac y{\sigma_u}\Bigr)^{-1/\xi},\qquad y>0,$$
> **with the same index $\xi$ as the GEV of the maxima** (the scale parameter $\sigma_u$ depends on the threshold).

A threshold that is too low makes the GPD approximation wrong (bias); one that is too high leaves too few points (variance). This is the usual tradeoff. Two tools guide the choice (here the threshold goes from the 80th to the 98th percentile):

- the **mean excess plot** (*mean residual life plot*, right panel above): for a GPD, the mean excess above $u$ equals $\dfrac{\sigma_u}{1-\xi}$ and grows **linearly** with $u$. We choose the smallest threshold from which the curve is roughly a straight line;
- the **stability of $\hat\xi$**: estimate $\xi$ for several thresholds; beyond the right threshold, the estimate should settle down.

```python hide
def fit_gpd(x, threshold):
    excess = x[x > threshold] - threshold
    xi_, loc_, sc_ = stats.genpareto.fit(excess, floc=0)            # loc is fixed at 0: excesses are counted from the threshold
    return xi_, sc_, len(excess)

rows = []
for q in (0.80, 0.90, 0.93, 0.95, 0.97, 0.98):
    u_ = np.quantile(x_all, q)
    xi_, sc_, k_ = fit_gpd(x_all, u_)
    rows.append({"threshold quantile": q, "threshold u (days)": round(u_, 2), "excesses": k_, "estimated xi": round(xi_, 3), "estimated sigma_u": round(sc_, 3)})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
 threshold quantile  threshold u (days)  excesses  estimated xi  estimated sigma_u
               0.80                4.02      2196         0.273              2.237
               0.90                5.69      1098         0.252              2.795
               0.93                6.76       769         0.265              2.990
               0.95                7.73       549         0.239              3.440
               0.97                9.62       330         0.301              3.550
               0.98               11.16       220         0.289              4.073
```

For six thresholds, we get:

| threshold percentile | threshold $u$ (days) | number of excesses | $\hat\xi$ | $\hat\sigma_u$ |
|---:|---:|---:|---:|---:|
| 80% | 4.02 | 2,196 | 0.273 | 2.237 |
| 90% | 5.69 | 1,098 | 0.252 | 2.795 |
| 93% | 6.76 | 769 | 0.265 | 2.990 |
| 95% | 7.73 | 549 | 0.239 | 3.440 |
| 97% | 9.62 | 330 | 0.301 | 3.550 |
| 98% | 11.16 | 220 | 0.289 | 4.073 |

The estimate of $\xi$ stays between 0.24 and 0.30 for every reasonable threshold (the true value is 0.25): a threshold at the 95th percentile, which leaves about 550 excesses, is a good compromise. Now let us estimate the return level. If $\zeta_u=P(X>u)$ is the probability of exceeding the threshold, the distribution of $X$ above $u$ is $P(X>x)=\zeta_u\bigl(1+\xi(x-u)/\sigma_u\bigr)^{-1/\xi}$. The level $x_m$ exceeded **on average once every $m$ parcels** satisfies $P(X>x_m)=1/m$, hence
$$x_m=u+\frac{\sigma_u}{\xi}\Bigl[(m\,\zeta_u)^{\xi}-1\Bigr].$$
A return period of 10 years corresponds to $m=$ the number of parcels in 10 years (about 11,000), and 100 years to ten times more. With the threshold at the 95th percentile ($u=7.73$ days, 549 excesses, or 5.0% of the parcels), we get $\hat\xi=0.239$ (bootstrap interval [0.148, 0.330]) and $\hat\sigma_u=3.440$, hence the return levels:

| return period | truth | POT (GPD) | bootstrap interval of the POT |
|---|---:|---:|---|
| 1 year | 29.5 | 30.8 | [27, 35] |
| 10 years | 56.4 | 58.3 | [45, 73] |
| 100 years | 104.2 | 105.9 | [71, 159] |

```python hide
u_ = np.quantile(x_all, 0.95)
xi_p, sc_p, k_p = fit_gpd(x_all, u_)
zeta = (x_all > u_).mean()

def pot_level(m, xi_, sc_, u_, zeta_):
    return u_ + sc_ / xi_ * ((m * zeta_) ** xi_ - 1)

# Uncertainty: bootstrap on the parcels (resample all the parcels, refit)
rng = np.random.default_rng(673)
boot_pot = []
for _ in range(300):
    xb = rng.choice(x_all, len(x_all))
    ub = np.quantile(xb, 0.95)
    xib, scb, _ = fit_gpd(xb, ub)
    boot_pot.append((xib, scb, ub, (xb > ub).mean()))
boot_pot = np.array(boot_pot)

print(f"POT: threshold u = {u_:.2f} d ({k_p} excesses, {zeta:.3f} of the parcels); GPD: xi = {xi_p:.3f}, sigma_u = {sc_p:.3f}")
print(f"xi: 95% bootstrap CI [{np.percentile(boot_pot[:, 0], 2.5):.3f}, {np.percentile(boot_pot[:, 0], 97.5):.3f}]  (block GEV: [{np.percentile(xi_boot, 2.5):.3f}, {np.percentile(xi_boot, 97.5):.3f}])")

def true_parcel_level(m):
    return 1 + SIGMA0 / XI0 * (m ** XI0 - 1)                       # S(x) = 1/m for the true shifted GPD

rows = []
for years, name in ((1, "1 year"), (10, "10 years"), (100, "100 years")):
    m = n_tot * years / 10.0                                       # number of parcels in the return period
    lv = np.array([pot_level(m, b[0], b[1], b[2], b[3]) for b in boot_pot])
    rows.append({"return": name, "truth": round(true_parcel_level(m), 1), "POT (GPD)": round(pot_level(m, xi_p, sc_p, u_, zeta), 1),
                 "95% bootstrap CI POT": f"[{np.percentile(lv, 2.5):.0f}, {np.percentile(lv, 97.5):.0f}]"})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
POT: threshold u = 7.73 d (549 excesses, 0.050 of the parcels); GPD: xi = 0.239, sigma_u = 3.440
xi: 95% bootstrap CI [0.148, 0.330]  (block GEV: [0.213, 0.459])
   return  truth  POT (GPD) 95% bootstrap CI POT
   1 year   29.5       30.8             [27, 35]
 10 years   56.4       58.3             [45, 73]
100 years  104.2      105.9            [71, 159]
```

The POT method gives estimates very close to the truth (58 days at 10 years for a truth of 56; 106 at 100 years for 104) and **narrower** uncertainty intervals than block maxima (at 100 years: [71, 159] versus [89, 289]), because it uses 549 values instead of 120. The interval for $\xi$ is narrower too ([0.15, 0.33] versus [0.21, 0.46]). A remark on the two "truth" columns: they barely differ (56.3 versus 56.4 at 10 years), because they measure two neighboring things. The first is the level that the *monthly maximum* exceeds once every 120 months; the second is the level that an *individual parcel* exceeds once every 11,000 parcels or so. For a long return period, these two notions are almost identical.

> ⚠️ **The traps of extrapolation.**
> 1. **The threshold**: always examine how sensitive the result is to its choice. A conclusion that changes radically with the threshold is not reliable.
> 2. **Independence**: the theorems assume (roughly) independent observations. **Clustered** extremes (a storm that gives ten extreme days in a row) must be "declustered": keep only the largest value of each cluster.
> 3. **Stationarity**: if the distribution changes over time (season, trend), yesterday's return levels are no longer valid tomorrow. You can let $\mu$ or $\sigma$ depend on time (trend, covariates).
> 4. **Extrapolation is still extrapolation**: a 100-year return level estimated from 10 years of data is a **projection**, with enormous uncertainty. The interval, much more than the point estimate, is the result to communicate.
> 5. **The moments**: for $\xi\ge1/2$ the variance is infinite; for $\xi\ge1$ so is the mean. The usual summaries then become misleading, and "the average delay" no longer has a stable statistical meaning.

> 💡 **Link with the Bayesian approach.** When data are scarce, extremes lend themselves very well to the Bayesian approach: an informative prior on $\xi$ ("the tails of logistics delays typically have $0<\xi<0.5$") stabilizes the estimate, and Monte Carlo (6.2) directly provides a **posterior distribution of the return levels**. This approach is common in hydrology.

> ✅ **Key takeaways (6.5).**
> - **Risk** decisions depend on the **tail** of the distribution, and the normal distribution paints a **dangerously optimistic** picture of it.
> - **Fisher-Tippett-Gnedenko theorem**: the (normalized) maximum of $n$ observations follows a **GEV** distribution, with location $\mu$, scale $\sigma$ and shape $\xi$; $\xi>0$ signals a heavy tail.
> - **Two approaches**: block maxima (GEV) or excesses over a threshold (**POT**, generalized Pareto distribution). POT uses more data; it requires you to choose a threshold.
> - The **return level** $z_T$ is the value exceeded on average once every $T$ periods; it is estimated by an explicit formula in the parameters.
> - **The uncertainty is large by construction**: always give an interval (bootstrap, profile likelihood, or Bayesian posterior).

> 📒 **Practice.** Workbook, chapter 6: application 6.5, exercise 6.13.
