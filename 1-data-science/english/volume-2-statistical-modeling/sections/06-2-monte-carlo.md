## 6.2 Monte Carlo methods

> 💡 **Intuition.** How can we find the probability of rolling a "double six" with two dice? We can reason ($1/36$). Or else… **roll the dice** ten thousand times and count. The second method is less elegant, but it has one priceless quality: it **also** works when reasoning is impossible. Not everyone can calculate the probability that a portfolio loses more than 10%, or the probability that a complicated *posterior* exceeds a threshold. But everyone can **simulate** and count. The name comes from the Monte Carlo casino, where chance is the business. The method was developed at Los Alamos in the 1940s.

### 6.2.1 The principle: compute an expected value by averaging simulations

Almost everything we want to compute in probability and statistics is an **expected value**:
- a probability is the expected value of an indicator: $P(X\in A)=\mathbb E[\mathbf 1_{A}(X)]$;
- an integral $\int g(x)f(x)\,dx$ is the expected value $\mathbb E[g(X)]$ for $X$ with density $f$;
- a posterior mean, a risk, a price, a probability of ruin…

The law of large numbers (volume I, section 2.4) says that the sample mean converges to the expected value. Hence the idea:

> **Monte Carlo estimator.** To estimate $\theta=\mathbb E[g(X)]$, simulate independent $X_1,\dots,X_n$ with the same distribution as $X$, and take
> $$\hat\theta_n=\frac1n\sum_{i=1}^n g(X_i).$$

**Worked by hand: estimating $\pi$ with darts.** We throw darts uniformly into the square $[0,1]^2$. The probability of landing in the quarter disk $x^2+y^2<1$ is its area, $\pi/4$. So $\pi=4\,\mathbb E[\mathbf 1\{X^2+Y^2<1\}]$. Here are ten darts (chosen once and for all); for each one we check by hand whether $x^2+y^2<1$:

| dart | $(x,y)$ | $x^2+y^2$ | inside? |
|---|---|---|---|
| 1 | (0.10, 0.90) | 0.82 | yes |
| 2 | (0.80, 0.70) | 1.13 | no |
| 3 | (0.35, 0.20) | 0.1625 | yes |
| 4 | (0.95, 0.30) | 0.9925 | yes |
| 5 | (0.60, 0.55) | 0.6625 | yes |
| 6 | (0.05, 0.15) | 0.025 | yes |
| 7 | (0.90, 0.90) | 1.62 | no |
| 8 | (0.45, 0.85) | 0.925 | yes |
| 9 | (0.70, 0.10) | 0.50 | yes |
| 10 | (0.25, 0.65) | 0.485 | yes |

Eight darts out of ten are inside: $\hat\pi=4\times0.8=3.2$. Not very precise, but the idea is there. Now let the computer throw a million darts. The Monte Carlo estimator fits in three lines:

```python
rng = np.random.default_rng(640)
xy = rng.random((1_000_000, 2))                        # a million darts in the square
print(4 * ((xy**2).sum(axis=1) < 1).mean())            # 4 times the proportion in the quarter disk
```
<!--output-->
```text
3.140556
```
With a million darts, we find $3.1406$: the error is about one thousandth (the exact figure depends on the generator's seed).

```python hide
import numpy as np
import pandas as pd
from scipy import stats

pts = np.array([(0.10, 0.90), (0.80, 0.70), (0.35, 0.20), (0.95, 0.30), (0.60, 0.55),
                (0.05, 0.15), (0.90, 0.90), (0.45, 0.85), (0.70, 0.10), (0.25, 0.65)])
inside = (pts**2).sum(axis=1) < 1
print("ten darts by hand: inside =", int(inside.sum()), "-> estimated pi =", 4 * inside.mean())

rng = np.random.default_rng(620)
rows = []
for n in (100, 1_000, 10_000, 100_000, 1_000_000):
    xy = rng.random((n, 2))
    hits = ((xy**2).sum(axis=1) < 1)
    est = 4 * hits.mean()
    se_th = np.sqrt(np.pi * (4 - np.pi) / n)           # theoretical standard deviation of the estimator (see below)
    rows.append({"n": n, "estimate": round(est, 5), "error": round(est - np.pi, 5), "theoretical std dev": round(se_th, 5)})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
ten darts by hand: inside = 8 -> estimated pi = 3.2
      n  estimate    error  theoretical std dev
    100   3.12000 -0.02159              0.16422
   1000   3.15200  0.01041              0.05193
  10000   3.13000 -0.01159              0.01642
 100000   3.13760 -0.00399              0.00519
1000000   3.14366  0.00207              0.00164
```

As we increase the number of darts $n$, the estimate approaches $\pi$, **without ever being exact**:

| $n$ | estimate | error | theoretical standard deviation of the estimator |
|---:|---:|---:|---:|
| 100 | 3.12000 | −0.02159 | 0.16422 |
| 1,000 | 3.15200 | 0.01041 | 0.05193 |
| 10,000 | 3.13000 | −0.01159 | 0.01642 |
| 100,000 | 3.13760 | −0.00399 | 0.00519 |
| 1,000,000 | 3.14366 | 0.00207 | 0.00164 |

But how fast does the error decrease? That is the next question.

### 6.2.2 The rate of convergence: $1/\sqrt n$

Each term $g(X_i)$ is a random variable with variance $\sigma^2=\mathrm{Var}(g(X))$. The estimator $\hat\theta_n$ is unbiased and, since the $X_i$ are independent (volume I, section 2.3):
$$\mathrm{Var}(\hat\theta_n)=\frac{\sigma^2}{n},\qquad\text{so}\qquad \text{standard error}=\frac{\sigma}{\sqrt n}.$$
The central limit theorem (volume I, section 2.4) adds that, for large $n$, $\hat\theta_n\approx\mathcal N(\theta,\sigma^2/n)$. This gives us a Monte Carlo **confidence interval**, $\hat\theta_n\pm1.96\,\hat\sigma/\sqrt n$, where $\hat\sigma$ is the sample standard deviation of the $g(X_i)$. For $\pi$, $g=4\cdot\mathbf 1\{\dots\}$ is a variable that equals 4 with probability $p=\pi/4$ and 0 otherwise, hence $\sigma^2=16\,p(1-p)=\pi(4-\pi)$: this is the theoretical value in the table above.

**Practical consequence.** To **divide the error by 10**, we need **100 times more simulations**. One more decimal of precision costs 100 times more computation. That is slow. Let us check it with an experiment: for each $n$, we repeat the estimation of $\pi$ 300 times and measure the observed standard deviation of the estimates. The result:

| $n$ | observed standard deviation | theory $\sigma/\sqrt n$ |
|---:|---:|---:|
| 100 | 0.16832 | 0.16422 |
| 1,000 | 0.05164 | 0.05193 |
| 10,000 | 0.01591 | 0.01642 |
| 100,000 | 0.00503 | 0.00519 |

```python hide
rng = np.random.default_rng(621)
sizes = [100, 1_000, 10_000, 100_000]
reps = 300
spreads = []
for n in sizes:
    estimates = np.array([4 * ((rng.random((n, 2))**2).sum(axis=1) < 1).mean() for _ in range(reps)])
    spreads.append(estimates.std(ddof=1))
spreads = np.array(spreads)
th = np.sqrt(np.pi * (4 - np.pi) / np.array(sizes))
slope = np.polyfit(np.log10(sizes), np.log10(spreads), 1)[0]

print(pd.DataFrame({"n": sizes, "observed std dev": spreads.round(5), "theory σ/√n": th.round(5)}).to_string(index=False))
print(f"\nslope of log(std dev) against log(n): {slope:.3f}   (theory: -0.5)")
```
<!--output-->
```text
     n  observed std dev  theory σ/√n
   100           0.16832      0.16422
  1000           0.05164      0.05193
 10000           0.01591      0.01642
100000           0.00503      0.00519

slope of log(std dev) against log(n): -0.508   (theory: -0.5)
```

The slope of $\log(\text{standard deviation})$ against $\log n$ is $-0.508$, almost exactly $-1/2$: gaining two decimals costs a factor of $10^4$ in simulations.

```python hide
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, AQUA, VIOLET, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#e34948"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e1e0d9", "grid.linewidth": 0.6, "axes.facecolor": "#fcfcfb",
                     "figure.facecolor": "#fcfcfb", "savefig.facecolor": "#fcfcfb",
                     "legend.frameon": False, "font.size": 10})

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.0), gridspec_kw={"width_ratios": [1, 1.1]})

# Left panel: 1,000 darts
rng = np.random.default_rng(622)
xy = rng.random((1000, 2))
in_ = (xy**2).sum(axis=1) < 1
ax1.scatter(xy[in_, 0], xy[in_, 1], s=7, color=BLUE, alpha=0.8, label="inside")
ax1.scatter(xy[~in_, 0], xy[~in_, 1], s=7, color=ORANGE, alpha=0.8, label="outside")
t = np.linspace(0, np.pi / 2, 200)
ax1.plot(np.cos(t), np.sin(t), color="#0b0b0b", lw=1.0)
ax1.set_aspect("equal")
ax1.set_xlim(0, 1)
ax1.set_ylim(0, 1)
ax1.grid(False)
ax1.set_title(f"1,000 darts: {in_.sum()} inside, so π ≈ {4 * in_.mean():.3f}")
ax1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.06), ncol=2, markerscale=2.5)

# Right panel: standard deviation against n (log-log scales)
ax2.loglog(sizes, spreads, "o-", color=BLUE, lw=1.8)
ax2.loglog(sizes, th, "--", color="#898781", lw=1.4)
ax2.text(110, 0.0075, "blue points: observed standard deviation\ngray dashes: theory σ/√n (slope −1/2)", color="#52514e", va="center")
ax2.set_xlabel("number of simulations n")
ax2.set_ylabel("standard deviation of the estimator of π")
ax2.set_title("Error of the estimator as n grows")
plt.tight_layout()
plt.savefig("figures/ch06-monte-carlo-pi.png", dpi=200, bbox_inches="tight")
plt.close()
```

![Left: 1,000 darts in the square, blue if they land in the quarter disk, orange otherwise. Right: the standard deviation of the estimator of π against the number of simulations, on logarithmic scales; it follows the line of slope −1/2.](figures/ch06-monte-carlo-pi.png)

> 💡 **Why use such a slow method?** In dimension 1, a deterministic method (the rectangles of volume I, section 1.2) is far more efficient: the error of the trapezoidal rule decreases like $1/n^2$. But the $1/\sqrt n$ rate of Monte Carlo has an extraordinary property: **it does not depend on the dimension**. A grid of 10 points per axis requires $10^{d}$ evaluations in dimension $d$; Monte Carlo keeps the same pace. An illustration: the volume of the unit ball in dimension 10, whose exact value is $\pi^{5}/5!\approx2.5502$. We draw a million points in the cube $[-1,1]^{10}$ (of volume $2^{10}$) and count those that land in the ball: the estimate is $2.602\pm0.101$ (95% interval), compatible with the exact value. A grid of 10 points per axis would have required ten billion evaluations.

```python hide
from math import gamma, pi

d = 10
rng = np.random.default_rng(624)
n = 1_000_000
pts_d = rng.uniform(-1, 1, size=(n, d))                  # points in the cube [-1, 1]^10 (volume 2^10)
in_ball = (pts_d**2).sum(axis=1) < 1
vol_est = 2**d * in_ball.mean()
se = 2**d * in_ball.std(ddof=1) / np.sqrt(n)
vol_exact = pi**(d / 2) / gamma(d / 2 + 1)
print(f"unit ball, dimension {d}")
print(f"Monte Carlo estimate: {vol_est:.4f}  ± {1.96 * se:.4f} (95% CI)   | exact value: {vol_exact:.4f}")
print(f"fraction of points that landed in the ball: {in_ball.mean():.5f}  ({in_ball.sum()} out of {n})")
print(f"a grid of 10 points per axis would have required {10**d:,} evaluations")
```
<!--output-->
```text
unit ball, dimension 10
Monte Carlo estimate: 2.6020  ± 0.1010 (95% CI)   | exact value: 2.5502
fraction of points that landed in the ball: 0.00254  (2541 out of 1000000)
a grid of 10 points per axis would have required 10,000,000,000 evaluations
```

> ⚠️ **The other side of the coin.** Notice that only a tiny fraction of the points lands in the ball in dimension 10 (2,541 out of a million, or 0.25%): the cube is "almost empty of ball". This inefficiency gets worse as the dimension grows. Sections 6.2.5 (importance sampling) and 6.3 (MCMC) are the answers to this problem: put the points **where they matter**.

### 6.2.3 Carrying all the uncertainty through to a decision

In 6.1.4, we showed that the welcome offer raises the repurchase probability by about 12 points. But it **costs** something: the discount granted. Should it be offered to all future customers?

Let us set the assumptions of the study (invented for the exercise, to be replaced by the shop's real values):
- the owner's margin is **30%** of the order value;
- the offer costs **\$1.50 per customer** (the discount, whoever the customer is);
- a customer who buys again generates an order value drawn at random from those of the observed buyers (the empirical distribution, which is our best picture of the distribution of order values).

The net gain **per customer** of the policy "send the offer" is therefore
$$G=(\theta_1-\theta_0)\times m-c,\qquad m=0.30\times\text{average order value of a buyer},\quad c=1.50.$$
The unknowns are $\theta_1,\theta_0$ (we have their posteriors, 6.1.4) and $m$ (we "simulate" it by resampling the observed order values, which is a bootstrap). Monte Carlo lets us carry **all** the uncertainty through to the result, which no simple formula would do. In practice, we build 100,000 "scenarios": in each one, we draw $\theta_1$ and $\theta_0$ from their posteriors, draw an average margin $m$ by resampling the order values, and compute $G$. The distribution of the $G$ values is the answer. The average margin is \$18.37 per repurchase (average order value of buyers: \$61.23).

```python hide
customers = pd.read_csv("data/customers.csv")
# Reminder from 6.1.4: posteriors Beta(1 + successes, 1 + failures) for each group
summary = customers.groupby("welcome_offer")["repurchase_12m"].agg(["size", "sum"])
post0 = stats.beta(1 + summary.loc[0, "sum"], 1 + summary.loc[0, "size"] - summary.loc[0, "sum"])
post1 = stats.beta(1 + summary.loc[1, "sum"], 1 + summary.loc[1, "size"] - summary.loc[1, "sum"])

order_values = customers.loc[customers["average_order"] > 0, "average_order"].to_numpy()
margin, cost = 0.30, 1.50

rng = np.random.default_rng(625)
S = 100_000
theta1 = post1.rvs(S, random_state=rng)
theta0 = post0.rvs(S, random_state=rng)
# uncertainty about the average margin: bootstrap of the mean order value
m_boot = margin * np.array([rng.choice(order_values, len(order_values)).mean() for _ in range(S // 20)])
m = rng.choice(m_boot, S)                                  # draw S values from it
G = (theta1 - theta0) * m - cost                           # net gain per customer, S scenarios

print(f"average margin per repurchase: ${margin * order_values.mean():.2f} (average order value of buyers: ${order_values.mean():.2f})")
print(f"mean net gain per customer   : {G.mean():+.3f} $")
print(f"90% interval                 : [{np.percentile(G, 5):+.3f}, {np.percentile(G, 95):+.3f}] $")
print(f"P(the offer is profitable)   : {(G > 0).mean():.3f}")
print(f"for 5,000 new customers: expected gain {5000 * G.mean():+,.0f} $; "
      f"in 95% of the scenarios the gain exceeds {5000 * np.percentile(G, 5):+,.0f} $")
```
<!--output-->
```text
average margin per repurchase: $18.37 (average order value of buyers: $61.23)
mean net gain per customer   : +0.731 $
90% interval                 : [+0.062, +1.400] $
P(the offer is profitable)   : 0.964
for 5,000 new customers: expected gain +3,656 $; in 95% of the scenarios the gain exceeds +312 $
```

The calculation gives a mean net gain of \$0.731 per customer (90% interval: [\$0.062, \$1.400]), a probability of 0.964 that the offer is profitable and, for 5,000 new customers, an expected gain of \$3,656 (more than \$312 in 95% of the scenarios). This is the kind of answer a decision-maker is really waiting for: not "the effect is significant" but "*the offer is very probably profitable (about a 96% chance), the expected gain is \$0.73 per customer, or \$3,700 for 5,000 customers, and in 95% of the scenarios we gain at least \$300*". Notice that the gain per customer remains **modest** and that the 90% interval ([\$0.06, \$1.40]) comes close to zero: the offer is no gold mine, and a cost of \$2 (instead of \$1.50) would make it doubtful. Since the cost and margin figures are invented, the right practice is to redo the calculation for several values. Observe too that **all** the sources of uncertainty (the two rates, the margin) are carried through in one go, simply by simulating them together.

> 🧪 **A point of rigor.** The calculation assumes that the effect of the offer on repurchase translates, for each extra customer who buys again, into an "average" order value. In the simulated data, the offer acts on the *probability* of repurchase (this is true by construction); a real study would also check whether the customers "nudged" by the offer spend as much as the others. A model only answers the question it was asked.

### 6.2.4 Making draws: inversion and rejection

So far, we have used `rng.random`, `stats.beta.rvs` and so on as black boxes. How does a computer produce a draw from a given distribution? Here are the two basic methods, which also explain why complicated *posteriors* are a problem.

**Method 1: inversion.** We start from a uniform distribution $U\sim\mathcal U(0,1)$, which the computer knows how to produce.

> 📐 **Theorem (inversion).** Let $F$ be a continuous, strictly increasing cumulative distribution function, with inverse $F^{-1}$. Then $X=F^{-1}(U)$ has cumulative distribution function $F$.
>
> *Proof.* For all $x$, $P(X\le x)=P(F^{-1}(U)\le x)=P(U\le F(x))=F(x)$, because $F$ is increasing and $P(U\le u)=u$ for $u\in[0,1]$. $\square$

*Example.* The waiting time for a parcel follows an exponential distribution with mean 3 days, $F(x)=1-e^{-x/3}$. Solving $u=1-e^{-x/3}$ gives $x=-3\ln(1-u)$. So we simulate waiting times with `-3 * np.log(1 - u)`, where `u` is a uniform draw. With 100,000 draws, the simulated mean is 3.007 (theory: 3) and the standard deviation 3.001 (theory: 3); the simulated probability of a wait of at most 3 days is 0.6311, versus 0.6321 exactly.

```python hide
rng = np.random.default_rng(626)
u = rng.random(100_000)
waits = -3 * np.log(1 - u)                        # inversion: F^{-1}(u) for F(x) = 1 - exp(-x/3)
print(f"simulated mean: {waits.mean():.3f} (theory: 3)   standard deviation: {waits.std():.3f} (theory: 3)")
for x in (1, 3, 6, 9):
    print(f"P(wait ≤ {x}): simulated {np.mean(waits <= x):.4f} | exact {1 - np.exp(-x / 3):.4f}")
```
<!--output-->
```text
simulated mean: 3.007 (theory: 3)   standard deviation: 3.001 (theory: 3)
P(wait ≤ 1): simulated 0.2832 | exact 0.2835
P(wait ≤ 3): simulated 0.6311 | exact 0.6321
P(wait ≤ 6): simulated 0.8642 | exact 0.8647
P(wait ≤ 9): simulated 0.9499 | exact 0.9502
```

Inversion is perfect when we know $F^{-1}$ (exponential, Weibull, Cauchy…), but this is **almost never** the case for a *posterior*: we cannot even compute $F$.

**Method 2: rejection.** Suppose we know the target density $f$ (even up to a constant) and can simulate from a simpler distribution with density $g$, where $f(x)\le M\,g(x)$ for all $x$. The algorithm:

1. draw $X\sim g$ and $U\sim\mathcal U(0,1)$, independent;
2. **accept** $X$ if $U\le \dfrac{f(X)}{M\,g(X)}$, otherwise start again.

> 📐 **Theorem.** The accepted values have density $f$, and the probability of acceptance is $1/M$ (for a normalized $f$).
>
> *Proof.* The probability of drawing $X\in dx$ and accepting it is $g(x)\,dx\cdot\dfrac{f(x)}{Mg(x)}=\dfrac{f(x)}{M}dx$. Summed over $x$, it equals $\int\dfrac{f}{M}=\dfrac1M$: this is the probability of acceptance. The density of $X$ **given that it is accepted** is therefore $\dfrac{f(x)/M}{1/M}=f(x)$. $\square$

*Example.* Let us simulate the posterior $\mathrm{Beta}(8,4)$ from 6.1 with a uniform proposal on $[0,1]$ ($g=1$). We need $M\ge\max f$: the maximum of the density is reached at $\theta=(8-1)/(8+4-2)=0.7$ and equals $M\approx2.9351$, hence a theoretical acceptance probability of $1/M=0.3407$. Over 200,000 trials, the observed acceptance rate is 0.3428 (68,564 draws kept), the mean of the draws kept is 0.6665 (exact: 0.6667) and their standard deviation 0.1305 (exact: 0.1307).

```python hide
target = stats.beta(8, 4)
M = target.pdf(0.7)
print(f"maximum of the Beta(8,4) density: M = {M:.4f}   -> theoretical acceptance probability 1/M = {1 / M:.4f}")

rng = np.random.default_rng(627)
n_trials = 200_000
x = rng.random(n_trials)                              # proposal: uniform, g = 1
accepted = rng.random(n_trials) <= target.pdf(x) / M  # acceptance test
sample = x[accepted]
print(f"observed acceptance rate: {accepted.mean():.4f}   |  draws kept: {len(sample)}")
print(f"mean: {sample.mean():.4f} (exact {target.mean():.4f})  |  standard deviation: {sample.std():.4f} (exact {target.std():.4f})")
print("5%, 50%, 95% quantiles:", np.percentile(sample, [5, 50, 95]).round(4), "| exact:", target.ppf([0.05, 0.5, 0.95]).round(4))
```
<!--output-->
```text
maximum of the Beta(8,4) density: M = 2.9351   -> theoretical acceptance probability 1/M = 0.3407
observed acceptance rate: 0.3428   |  draws kept: 68564
mean: 0.6665 (exact 0.6667)  |  standard deviation: 0.1305 (exact 0.1307)
5%, 50%, 95% quantiles: [0.4361 0.6763 0.8641] | exact: [0.4356 0.6762 0.8649]
```

Rejection works, but it is wasteful: about two draws out of three are thrown away. In dimension 10 or 100, the constant $M$ becomes astronomical and acceptance falls to almost zero: this is the **curse of dimensionality** (which the volume of the ball hinted at). We need another idea: Markov chains, in 6.3.

### 6.2.5 Importance sampling

When we want the probability of a **rare** event, naive simulation is hopeless: we wait a long time for a single success. Example: $P(Z>4)$ for $Z\sim\mathcal N(0,1)$, which equals $3.17\times10^{-5}$ (about one chance in 31,600). With 10,000 draws, we expect $0.3$ successes: most of the time, the naive estimator is 0.

The idea of importance sampling: **draw where the event happens**, then **correct** the bias with weights. To estimate $\mathbb E_f[g(X)]=\int g(x)f(x)dx$, we draw $X_i\sim h$ (another density, which puts more mass on the region of interest) and write
$$\int g(x)f(x)dx=\int g(x)\frac{f(x)}{h(x)}h(x)dx=\mathbb E_h\!\left[g(X)\,w(X)\right],\qquad w=\frac fh .$$
The estimator $\hat\theta=\frac1n\sum g(X_i)w(X_i)$ is therefore **unbiased** (the line above is the proof: we multiply and divide by $h$ inside the integral), provided that $h>0$ wherever $gf\ne0$. For $P(Z>4)$, we choose $h=\mathcal N(4,1)$: half of the draws exceed 4.

```python hide
def naive(n, rng):
    return (rng.standard_normal(n) > 4).mean()

def importance(n, rng):
    x = rng.normal(4, 1, n)                                    # draw around 4
    w = stats.norm.pdf(x) / stats.norm.pdf(x, loc=4, scale=1)  # weights f/h
    return np.mean((x > 4) * w)

exact = stats.norm.sf(4)
rng = np.random.default_rng(628)
n, reps = 10_000, 300
a = np.array([naive(n, rng) for _ in range(reps)])
b = np.array([importance(n, rng) for _ in range(reps)])
print(f"exact value P(Z>4)  : {exact:.3e}")
print(f"naive estimator     : mean {a.mean():.3e} | std dev {a.std():.3e} | estimates equal to zero: {(a == 0).mean():.0%}")
print(f"importance sampling : mean {b.mean():.3e} | std dev {b.std():.3e}")
print(f"gain in std dev: factor {a.std() / b.std():.0f}  ->  gain in number of draws: factor {(a.std() / b.std())**2:,.0f}")
```
<!--output-->
```text
exact value P(Z>4)  : 3.167e-05
naive estimator     : mean 3.567e-05 | std dev 5.798e-05 | estimates equal to zero: 69%
importance sampling : mean 3.172e-05 | std dev 6.752e-07
gain in std dev: factor 86  ->  gain in number of draws: factor 7,372
```

The standard deviation of the naive estimator ($5.8\times10^{-5}$) is larger than the very quantity we want to estimate ($3.2\times10^{-5}$), and 69% of the naive estimates are exactly 0. That of importance sampling ($6.8\times10^{-7}$) is 86 times smaller, which is equivalent to $86^2\approx7{,}400$ times more draws for the same precision. When we know the shape of the region of interest, the gain is colossal.

> ⚠️ **Choose $h$ with care.** A badly placed proposal can be as bad as the naive method: too far from the region of interest, a few draws carry almost all the weight and the estimate becomes unstable. We measure this degeneracy with the **effective sample size** (ESS), computed on the contributions $c_i=g(X_i)\,w(X_i)$:
> $$\mathrm{ESS}=\frac{\left(\sum_i c_i\right)^2}{\sum_i c_i^{2}},$$
> which equals $n$ if all the contributions are equal and 1 if a single draw carries everything. We will meet this idea of ESS again in 6.4. Let us vary the center $c$ of the proposal $h=\mathcal N(c,1)$ (the case $c=0$ is the naive method), with 300 repetitions of 10,000 draws:

| center $c$ | share of draws $>4$ | mean ESS | standard deviation of the estimator | relative error |
|---:|---:|---:|---:|---:|
| 0 | 0.0000 | 0.3 | $6.16\times10^{-5}$ | 1.946 |
| 2 | 0.0228 | 187.1 | $2.34\times10^{-6}$ | 0.074 |
| 3 | 0.1584 | 965.9 | $1.04\times10^{-6}$ | 0.033 |
| **4** | 0.4996 | **1,814.0** | $6.81\times10^{-7}$ | **0.022** |
| 5 | 0.8413 | 1,235.0 | $8.03\times10^{-7}$ | 0.025 |
| 6 | 0.9771 | 304.9 | $1.68\times10^{-6}$ | 0.053 |
| 8 | 1.0000 | 3.2 | $3.53\times10^{-5}$ | 1.114 |

```python hide
def ess(v):
    return v.sum()**2 / (v**2).sum() if v.sum() > 0 else 0.0

rng = np.random.default_rng(629)
rows = []
for center in (0, 2, 3, 4, 5, 6, 8):
    estim, ess_, hit = [], [], []
    for _ in range(300):
        x = rng.normal(center, 1, 10_000)
        contrib = (x > 4) * stats.norm.pdf(x) / stats.norm.pdf(x, loc=center, scale=1)
        estim.append(contrib.mean()); ess_.append(ess(contrib)); hit.append((x > 4).mean())
    estim = np.array(estim)
    rows.append({"center c": center, "share of draws > 4": round(np.mean(hit), 4), "mean ESS": round(np.mean(ess_), 1),
                 "std dev of the estimator": f"{estim.std():.2e}", "relative error": round(estim.std() / exact, 3)})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
 center c  share of draws > 4  mean ESS std dev of the estimator  relative error
        0              0.0000       0.3                 6.16e-05           1.946
        2              0.0228     187.1                 2.34e-06           0.074
        3              0.1584     965.9                 1.04e-06           0.033
        4              0.4996    1814.0                 6.81e-07           0.022
        5              0.8413    1235.0                 8.03e-07           0.025
        6              0.9771     304.9                 1.68e-06           0.053
        8              1.0000       3.2                 3.53e-05           1.114
```

The table tells the whole story. With $c=0$ (the naive method), practically no draw exceeds 4: the ESS is below 1 and the relative error is around 200%. As we move toward 4, the share of useful draws grows, the ESS reaches **its maximum around $c=4$** (about 1,800 "effective" draws out of 10,000) and the relative error falls to about 2%. But if we place the proposal **too far away** ($c=8$), all the draws exceed 4 and yet the estimator becomes bad again: the weights $f/h$ are tiny for almost all the draws and huge for rare values close to 4. The ESS collapses (about 3), and the relative error climbs back above 100%. **Centering the proposal right on the region of interest**, neither short of it nor beyond it, is the whole art.

### 6.2.6 Reducing the variance: doing better with the same draws

The error is $\sigma/\sqrt n$; rather than multiply $n$, we can **reduce $\sigma$**. Take an integral that we can compute by other means (to have a reference): $I=\int_0^1e^{-x^2}dx\approx0.746824$. Naive estimator: $f(U)=e^{-U^2}$ with $U\sim\mathcal U(0,1)$.

**Antithetic variates.** For each draw $U$, we also use $1-U$ (which is uniform too) and average the two: $\frac12[f(U)+f(1-U)]$.

> 📐 **Why it works.** If $\rho=\mathrm{Corr}(f(U),f(1-U))$, the variance of the mean of these two values is $\frac{\sigma^2}{2}(1+\rho)$ (volume I, section 2.3). For a **monotonic** function (decreasing here), $f(U)$ and $f(1-U)$ move in opposite directions: $\rho<0$, and the variance goes down (it would even be zero if $\rho=-1$). But be careful: we used **two** evaluations of $f$; an honest comparison is made with an equal number of evaluations.

**Control variate.** We know the exact expected value of a variable $h(U)$ correlated with $f(U)$ (here $h(U)=U$, with expected value $1/2$). We correct the estimator:
$$\hat I_c=\frac1n\sum\Big[f(U_i)-c\,\big(h(U_i)-\mathbb E[h]\big)\Big].$$
It remains unbiased for any fixed $c$, and its variance is smallest for $c^{*}=\mathrm{Cov}(f,h)/\mathrm{Var}(h)$, where it equals $(1-\rho^2)\,\sigma^2/n$ with $\rho=\mathrm{Corr}(f(U),h(U))$: the more $h$ resembles $f$, the more we gain.

**Stratification.** We cut $[0,1]$ into $K$ equal slices and draw the same number of points in each, which guarantees even coverage of the interval.

We compare the four methods on an equal budget ($n=1{,}000$ evaluations of $f$), repeating the experiment 500 times:

| method | mean | bias | standard deviation | variance gain |
|---|---:|---:|---:|---:|
| naive | 0.747244 | 0.000420 | 0.006639 | 1 |
| antithetic | 0.746821 | −0.000003 | 0.001311 | 25.6 |
| control variate | 0.746816 | −0.000008 | 0.000942 | 49.7 |
| stratified | 0.746838 | 0.000013 | 0.000645 | 105.9 |

```python hide
f = lambda x: np.exp(-x**2)
I_exact = 0.7468241328124270                                       # reference value (error function)
rng = np.random.default_rng(630)
n, reps, K = 1000, 500, 10

def naive(rng):
    return f(rng.random(n)).mean()

def antithetic(rng):
    u = rng.random(n // 2)                                         # n/2 draws -> n evaluations
    return 0.5 * (f(u) + f(1 - u)).mean()

def control(rng):
    u = rng.random(n)
    fu = f(u)
    c = np.cov(fu, u)[0, 1] / u.var(ddof=1)                        # estimated optimal coefficient
    return (fu - c * (u - 0.5)).mean()

def stratified(rng):
    m = n // K
    u = (np.arange(K)[:, None] + rng.random((K, m))) / K           # m points in each of the K slices
    return f(u).mean()

res = {}
for name, fct in (("naive", naive), ("antithetic", antithetic), ("control variate", control), ("stratified", stratified)):
    est = np.array([fct(rng) for _ in range(reps)])
    res[name] = {"mean": est.mean(), "bias": est.mean() - I_exact, "std dev": est.std(ddof=1)}
tab = pd.DataFrame(res).T
tab["variance gain"] = (tab.loc["naive", "std dev"] / tab["std dev"])**2
with pd.option_context("display.float_format", "{:.6f}".format):
    print(tab.to_string())
```
<!--output-->
```text
                    mean      bias  std dev  variance gain
naive           0.747244  0.000420 0.006639       1.000000
antithetic      0.746821 -0.000003 0.001311      25.626675
control variate 0.746816 -0.000008 0.000942      49.671695
stratified      0.746838  0.000013 0.000645     105.946234
```

All four methods are (almost) **unbiased** (the `bias` column is of the order of the simulation error: for the naive method, the standard deviation of a mean of 500 repetitions is about 0.0003), but their standard deviations differ: the `variance gain` column says how many times fewer draws we could have used for the same precision. Antithetic variates gain a factor of 26 (standard deviation divided by 5), the control variate a factor of 50, and stratification a factor of 106 (standard deviation divided by 10). They are very effective here because the function is smooth and monotonic. In real high-dimensional problems, the gain is more modest, and it can vanish if the technique does not suit the function. The lesson remains: **a little thought before simulating is often worth more than 100 times more computation**.

### 6.2.7 The bootstrap and the Bayesian bootstrap: two Monte Carlo methods you already know

The bootstrap of volume I (section 3.3.5) *is* a Monte Carlo method: instead of simulating from a theoretical distribution, we simulate from the **empirical distribution** (we resample the data with replacement). There is a "Bayesian" version: rather than drawing integers (the number of times each observation appears), we draw **continuous weights** $w\sim\mathrm{Dirichlet}(1,\dots,1)$ and compute the weighted statistic. The two give very similar results; the Bayesian bootstrap has the advantage of a direct interpretation: it is the *posterior* of a model with no parametric form, with a very diffuse prior.

Example: the **median** order value of the buyers acquired through the Shop channel (a statistic with no simple error formula). For 449 buyers, the observed median is \$67.92; the classic bootstrap gives a 95% interval of [64.62, 70.61] (standard deviation 1.56), the Bayesian bootstrap [64.66, 70.61] (standard deviation 1.55), practically the same.

```python hide
shop = customers[(customers["acquisition_channel"] == "Shop") & (customers["average_order"] > 0)]["average_order"].to_numpy()
n_s = len(shop)
rng = np.random.default_rng(631)
B = 5000

med_boot = np.array([np.median(rng.choice(shop, n_s)) for _ in range(B)])

def weighted_median(x, w):
    order = np.argsort(x)
    cw = np.cumsum(w[order]) / w.sum()
    return x[order][np.searchsorted(cw, 0.5)]

med_bayes = np.array([weighted_median(shop, rng.dirichlet(np.ones(n_s))) for _ in range(B)])

print(f"{n_s} Shop buyers; observed median: ${np.median(shop):.2f}")
print(f"classic bootstrap : 95% interval [{np.percentile(med_boot, 2.5):.2f}, {np.percentile(med_boot, 97.5):.2f}]  (std dev {med_boot.std():.2f})")
print(f"Bayesian bootstrap: 95% interval [{np.percentile(med_bayes, 2.5):.2f}, {np.percentile(med_bayes, 97.5):.2f}]  (std dev {med_bayes.std():.2f})")
```
<!--output-->
```text
449 Shop buyers; observed median: $67.92
classic bootstrap : 95% interval [64.62, 70.61]  (std dev 1.56)
Bayesian bootstrap: 95% interval [64.66, 70.61]  (std dev 1.55)
```

> ✅ **Key takeaways (6.2).**
> - An expected value is computed by **averaging simulations**: $\hat\theta=\frac1n\sum g(X_i)$. Probabilities, integrals and posterior means are all expected values.
> - The error decreases like $\sigma/\sqrt n$: **100 times more draws for 10 times less error**. This rate does not depend on the dimension, hence the value of the method for complex problems.
> - To simulate a given distribution: **inversion** ($F^{-1}(U)$) if we know $F^{-1}$; **rejection** otherwise (efficient only in low dimension).
> - **Importance sampling** estimates rare events by drawing where they happen and correcting with weights $f/h$; the **ESS** detects degenerate weights.
> - **Antithetic variates, control variates and stratification** reduce the variance for the same number of draws.
> - The **bootstrap** is Monte Carlo on the empirical distribution; its Bayesian version draws Dirichlet weights.
> - When neither inversion nor rejection works (the general case for a posterior), **Markov chains** remain: section 6.3.

> 📒 **Practice.** Workbook, chapter 6: application 6.2, exercises 6.5 to 6.7.
