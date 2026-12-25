## 3.3 Confidence intervals

> 💡 **Intuition.** Saying "the average order value is \$60.25" is misleading: it suggests a precision we do not have. A better statement is: "the average order value lies, with 95% confidence, between 56.5 and 64.0 dollars". The **confidence interval** (CI) turns a point estimate into an **honest range**, whose width reflects the uncertainty.

### 3.3.1 Building an interval for a mean

Recall what we know (2.4): by the central limit theorem, $\bar X_n\approx\mathcal N(\mu,\ \sigma^2/n)$. So the standardized score $\dfrac{\bar X_n-\mu}{\sigma/\sqrt n}$ approximately follows $\mathcal N(0,1)$, and since $P(-1.96\le Z\le1.96)=0.95$:

> 📐 **Construction.**
>
> $$P\Bigl(-1.96\le\frac{\bar X_n-\mu}{\sigma/\sqrt n}\le1.96\Bigr)=0.95.$$
>
> Isolate $\mu$ in the middle: multiply by $\sigma/\sqrt n$, then subtract $\bar X_n$ and multiply by $-1$ (which reverses the inequalities):
>
> $$P\Bigl(\bar X_n-1.96\frac{\sigma}{\sqrt n}\ \le\ \mu\ \le\ \bar X_n+1.96\frac{\sigma}{\sqrt n}\Bigr)=0.95.$$
>
> The **95% confidence interval** is therefore $\bar x\pm1.96\,\dfrac{\sigma}{\sqrt n}$. $\blacksquare$

It has a structure you absolutely must remember, because you will meet it everywhere:

$$\text{estimate}\ \pm\ \text{(critical value)}\times\text{(standard error)}.$$

**Worked by hand.** On 400 orders, $\bar x=60.25$ dollars and $s=38.02$. The standard error is $38.02/\sqrt{400}=1.90$. The 95% CI is $60.25\pm1.96\times1.90=60.25\pm3.73$, or **[56.5, 64.0]** dollars.

### 3.3.2 What does "95% confidence" mean?

This is the most misunderstood phrase in statistics. It does **not** mean "there is a 95% chance that the true mean is in this particular interval". The true mean $\mu$ is a **fixed** (unknown) number: it is either in there or it is not. What is random is the **interval** (it changes with every sample).

> 💡 **The right reading:** *if we repeated the experiment a very large number of times, with a new sample each time, 95% of the intervals built this way would contain the true value.* The confidence is in the **method**, not in one particular interval.

Let us see it. Sixty samples of 40 orders, a 95% interval for each, and the true mean (known here because we treat our 400 orders as the population) as a dashed line:

![60 confidence intervals at 95%, built from 60 different samples of 40 orders. The intervals in red miss the true mean: about 1 in 20 on average (5 out of 60 here, a normal fluctuation).](figures/ch03-coverage.png)

Now let us measure it precisely: over 20,000 samples of 40 orders, **94.5%** of the intervals contain the true mean, with an average width of \$23.9.

```python hide
import numpy as np
import pandas as pd
from scipy import stats

rng = np.random.default_rng(21)
population = df["amount"].to_numpy()
mu = population.mean()
n_sample, trials = 40, 20_000
t_crit = stats.t.ppf(0.975, n_sample - 1)

covered = 0
widths = []
for _ in range(trials):
    e = rng.choice(population, size=n_sample, replace=False)
    se = e.std(ddof=1) / np.sqrt(n_sample)
    lo, hi = e.mean() - t_crit * se, e.mean() + t_crit * se
    covered += (lo <= mu <= hi)
    widths.append(hi - lo)
print("share of intervals containing the true mean:", round(covered / trials, 4))
print("average width: $" + str(round(np.mean(widths), 2)))
```
<!--output-->
```text
share of intervals containing the true mean: 0.9451
average width: $23.88
```

This coverage is close to 95% (slightly less: the distribution of the amounts is skewed and $n=40$ is modest; we will come back to these limits). So the idea holds up.

> ⚠️ **Two misreadings to avoid.**
> 1. "The true value has a 95% chance of being in [56.5, 64.0]": a common way of putting it, strictly wrong in the frequentist approach (in the Bayesian approach, it is correct for a *credible interval*).
> 2. "95% of the **orders** are in this interval": this confuses the precision of the **mean** with the spread of the **data**. The CI of the mean is narrow ([56.5, 64.0]), whereas 90% of the orders lie between 19 and 129 dollars (3.1.3).

### 3.3.3 When the standard deviation is unknown: Student's t distribution

In practice, we do **not** know $\sigma$; we replace it with its estimate $s$. But $s$ is itself random, which adds uncertainty: for small samples, we would miss too often with the value 1.96. William Gosset (who signed as "Student" in 1908, while working for a large brewery) showed that the right distribution for $\dfrac{\bar X-\mu}{S/\sqrt n}$ is **Student's t distribution with $n-1$ degrees of freedom** (if the data are roughly normal).

It is a bell like the normal, but with **heavier tails** (more caution), and it approaches $\mathcal N(0,1)$ as $n$ grows. The 95% critical value:

| Degrees of freedom | 2 | 5 | 10 | 30 | 100 | 1,000 | normal distribution |
|-----------------|-----|-----|-----|-----|-----|-----|-----------|
| Critical value | 4.303 | 2.571 | 2.228 | 2.042 | 1.984 | 1.962 | 1.960 |

```python hide
for dof in (2, 5, 10, 30, 100, 1000):
    print(f"degrees of freedom = {dof:>4}: 95% critical value = {stats.t.ppf(0.975, dof):.3f}")
print("normal distribution      :", round(stats.norm.ppf(0.975), 3))
```
<!--output-->
```text
degrees of freedom =    2: 95% critical value = 4.303
degrees of freedom =    5: 95% critical value = 2.571
degrees of freedom =   10: 95% critical value = 2.228
degrees of freedom =   30: 95% critical value = 2.042
degrees of freedom =  100: 95% critical value = 1.984
degrees of freedom = 1000: 95% critical value = 1.962
normal distribution      : 1.96
```

With 2 degrees of freedom (3 observations), the critical value is 4.30: the interval is more than twice as wide as with 1.96. From 30 degrees of freedom on, we are close to 2.04; with 400 observations, the difference from 1.96 is imperceptible.

The interval becomes $\bar x\pm t_{n-1,\,0.975}\dfrac{s}{\sqrt n}$. For our 400 orders: $\bar x=60.25$, standard error $=1.90$, $t_{399,\,0.975}=1.966$, hence $60.25\pm1.966\times1.90$, or **[56.51, 63.98]** dollars. One line of `scipy` gives the same result:

```python hide
m = df["amount"]
n = len(m)
xbar, s = m.mean(), m.std(ddof=1)
se = s / np.sqrt(n)
t_crit = stats.t.ppf(0.975, n - 1)
print(f"mean = {xbar:.2f}   standard error = {se:.2f}   critical t = {t_crit:.3f}")
print(f"95% CI (by hand): [{xbar - t_crit * se:.2f}, {xbar + t_crit * se:.2f}]")
print("95% CI (scipy)  :", np.round(stats.t.interval(0.95, n - 1, loc=xbar, scale=se), 2))
```
<!--output-->
```text
mean = 60.25   standard error = 1.90   critical t = 1.966
95% CI (by hand): [56.51, 63.98]
95% CI (scipy)  : [56.51 63.98]
```

```python
xbar, s, n = m.mean(), m.std(ddof=1), len(m)
print(np.round(stats.t.interval(0.95, n - 1, loc=xbar, scale=s / np.sqrt(n)), 2))
```
<!--output-->
```text
[56.51 63.98]
```

**What about each channel?** We repeat the calculation by group:

| Channel | $n$ | Mean | 95% CI |
|---|---|---|---|
| Social | 138 | \$49.0 | [43.8, 54.2] |
| Website | 148 | \$59.5 | [53.3, 65.7] |
| Shop | 114 | \$74.8 | [67.3, 82.4] |

```python hide
def ci_mean(x, level=0.95):
    x = np.asarray(x)
    se = x.std(ddof=1) / np.sqrt(len(x))
    return stats.t.interval(level, len(x) - 1, loc=x.mean(), scale=se)

for channel in ["Social", "Website", "Shop"]:
    x = df.loc[df["channel"] == channel, "amount"]
    lo, hi = ci_mean(x)
    print(f"{channel:<10} n = {len(x):>3}   mean = {x.mean():5.1f}   95% CI = [{lo:5.1f}, {hi:5.1f}]")
```
<!--output-->
```text
Social     n = 138   mean =  49.0   95% CI = [ 43.8,  54.2]
Website    n = 148   mean =  59.5   95% CI = [ 53.3,  65.7]
Shop       n = 114   mean =  74.8   95% CI = [ 67.3,  82.4]
```

The intervals for the Social channel ([43.8, 54.2]) and the shop ([67.3, 82.4]) are **very far apart**: a serious sign that these two channels really do differ. The website's interval ([53.3, 65.7]) slightly overlaps that of Social but not that of the shop. Be careful: "the intervals overlap" does **not** prove that the means are equal, and even intervals that touch can hide a significant difference. The right method is to build an interval (or a test) for the **difference** itself, which we will do in 3.4.

> 💡 **What makes the width vary.** The half-width is $t\times s/\sqrt n$. It **decreases** as $n$ grows (like $1/\sqrt n$), **increases** as the spread $s$ grows, and **increases** when you demand more confidence (99% gives a wider interval than 95%). Nothing comes for free: more certainty costs precision. For the 400 orders:

| Confidence | 80% | 90% | 95% | 99% |
|---|---|---|---|---|
| Interval (\$) | [57.81, 62.69] | [57.11, 63.38] | [56.51, 63.98] | [55.33, 65.17] |
| Width (\$) | 4.88 | 6.27 | 7.47 | 9.84 |

```python hide
for level in (0.80, 0.90, 0.95, 0.99):
    lo, hi = ci_mean(m, level)
    print(f"confidence {level:.0%}: [{lo:.2f}, {hi:.2f}]   width = {hi - lo:.2f}")
```
<!--output-->
```text
confidence 80%: [57.81, 62.69]   width = 4.88
confidence 90%: [57.11, 63.38]   width = 6.27
confidence 95%: [56.51, 63.98]   width = 7.47
confidence 99%: [55.33, 65.17]   width = 9.84
```

### 3.3.4 Interval for a proportion

For a conversion rate $\hat p=k/n$, the standard error seen in 3.2.6 is $\sqrt{\hat p(1-\hat p)/n}$, and the approximate interval (known as the **Wald** interval) is

$$\hat p\pm1.96\sqrt{\frac{\hat p(1-\hat p)}n}.$$

For 1,000 visitors of whom 205 buy: $0.205\pm1.96\times0.0128=0.205\pm0.025$, or **[18.0%, 23.0%]**.

But this interval becomes **poor** for small samples or proportions close to 0 or 1. For example, with 0 purchases from 20 visitors, $\hat p=0$ and the Wald interval is $[0,\,0]$: "we are certain that the conversion rate is exactly zero"! Absurd. The **Wilson interval** corrects this: it is centered not on $\hat p$ but on a value slightly "pulled toward 1/2", and it never leaves $[0,1]$. A comparison on four cases:

| Observed | $\hat p$ | Wald | Wilson |
|---|---|---|---|
| 205 out of 1,000 | 0.205 | [0.180, 0.230] | [0.181, 0.231] |
| 7 out of 20 | 0.350 | [0.141, 0.559] | [0.181, 0.567] |
| 0 out of 20 | 0.000 | [0.000, 0.000] | [0.000, 0.161] |
| 2 out of 15 | 0.133 | [0.000, 0.305] | [0.037, 0.379] |

```python hide
def ci_wald(k, n, level=0.95):
    p = k / n
    z = stats.norm.ppf(1 - (1 - level) / 2)
    d = z * np.sqrt(p * (1 - p) / n)
    return max(0, p - d), min(1, p + d)

def ci_wilson(k, n, level=0.95):
    return stats.binomtest(k, n).proportion_ci(confidence_level=level, method="wilson")[:2]

for k, n_obs in [(205, 1000), (7, 20), (0, 20), (2, 15)]:
    wald, wilson = ci_wald(k, n_obs), ci_wilson(k, n_obs)
    print(f"{k:>3}/{n_obs:<5} p = {k / n_obs:.3f}   Wald = [{wald[0]:.3f}, {wald[1]:.3f}]   Wilson = [{wilson[0]:.3f}, {wilson[1]:.3f}]")
```
<!--output-->
```text
205/1000  p = 0.205   Wald = [0.180, 0.230]   Wilson = [0.181, 0.231]
  7/20    p = 0.350   Wald = [0.141, 0.559]   Wilson = [0.181, 0.567]
  0/20    p = 0.000   Wald = [0.000, 0.000]   Wilson = [0.000, 0.161]
  2/15    p = 0.133   Wald = [0.000, 0.305]   Wilson = [0.037, 0.379]
```

For 1,000 visitors, the two methods agree. For 7/20, the interval is very wide: **[0.18, 0.57]** for Wilson, meaning that 20 visitors allow you to conclude almost nothing. For 0/20, Wilson says that the true rate may be as high as about 16% (the famous "rule of three": with 0 events out of $n$, the upper 95% bound is about $3/n=15\%$).

> ✅ **Practical advice.** For a proportion, use **Wilson** (or an exact method) rather than Wald, unless $n$ is very large and $p$ is far from 0 and 1.

### 3.3.5 When there is no formula: the bootstrap

What if you want an interval for the **median**, a quantile, a ratio, or any other statistic for which you know no standard error formula? The **bootstrap** (Efron, 1979) offers a surprisingly simple and general solution.

> 💡 **Idea.** We cannot draw new samples from the real population, but we can **resample from the sample itself**. We draw $n$ values **with replacement** from our $n$ observations (some appear several times, others not at all), recompute the statistic, and start again thousands of times. The spread of the values obtained mimics the spread we would have seen by sampling the real population.

**The algorithm ("percentile" interval).** It takes only a few lines of code, but the idea is enough:

1. Repeat $B$ times (for example 10,000): draw a sample of size $n$ with replacement; compute the statistic.
2. The 95% interval is formed by the 2.5% and 97.5% percentiles of the $B$ values obtained.

```python hide
rng = np.random.default_rng(42)
x = df["amount"].to_numpy()
B = 10_000

medians = np.array([np.median(rng.choice(x, size=len(x), replace=True)) for _ in range(B)])
means = np.array([rng.choice(x, size=len(x), replace=True).mean() for _ in range(B)])

print("observed median:", np.median(x))
print("95% bootstrap CI of the median:", np.percentile(medians, [2.5, 97.5]).round(1))
print("95% bootstrap CI of the mean  :", np.percentile(means, [2.5, 97.5]).round(1))
print("(compare with Student's CI of the mean:", np.round(stats.t.interval(0.95, len(x) - 1, loc=x.mean(), scale=x.std(ddof=1) / np.sqrt(len(x))), 1), ")")
```
<!--output-->
```text
observed median: 51.0
95% bootstrap CI of the median: [47.3 55.1]
95% bootstrap CI of the mean  : [56.7 64. ]
(compare with Student's CI of the mean: [56.5 64. ] )
```

On our 400 orders (10,000 resamples), the bootstrap gives the interval [56.7, 64.0] for the mean, practically the one from Student's formula ([56.5, 64.0]): reassuring. For the **median**, which has no simple formula, it provides an interval (the observed median is \$51.0; 95% CI: [47.3, 55.1] dollars) that we could not have obtained by hand.

> 🧪 **Limits.** The bootstrap assumes that the sample is representative of the population; it works poorly for "extreme" statistics (the maximum), with very small samples, or when observations depend strongly on one another. It remains a basic tool of the data scientist, because it extends to **any** statistic with no mathematical derivation.

### 3.3.6 Choosing a sample size

We can turn the reasoning around: *what precision do we want?* If the owner wants to estimate the average order value to within ±\$2, with 95% confidence and assuming $s\approx38$ dollars, she needs $1.96\times38/\sqrt n\le2$, or

$$n\ge\Bigl(\frac{1.96\,s}{\varepsilon}\Bigr)^2=\Bigl(\frac{1.96\times38}2\Bigr)^2\approx1{,}387\ \text{orders}.$$

For a margin of ±\$1, the same calculation gives 5,548 orders.

```python hide
s, eps = 38, 2
print("n for a margin of ±$2:", int(np.ceil((1.96 * s / eps) ** 2)))
print("n for a margin of ±$1:", int(np.ceil((1.96 * s / 1) ** 2)))
```
<!--output-->
```text
n for a margin of ±$2: 1387
n for a margin of ±$1: 5548
```

Halving the margin takes **4 times more data** (the $1/\sqrt n$ law of 2.4). That is why extra precision quickly becomes very expensive.

> ✅ **Key takeaways (confidence intervals).**
>
> - Universal structure: **estimate ± critical value × standard error**.
> - CI of the mean: $\bar x\pm t_{n-1}\,s/\sqrt n$ (Student). CI of a proportion: prefer **Wilson** to Wald.
> - "95% confidence" means: **the method** captures the true value in 95% of possible samples. It is not a probability about the true value.
> - Width: $\downarrow$ with $n$ (like $1/\sqrt n$); $\uparrow$ with the spread and with the confidence level.
> - **Bootstrap**: resample with replacement to get a CI for any statistic.
> - $n\ge(z\,s/\varepsilon)^2$ to aim for a margin $\varepsilon$.
>
> 📒 **Practice.** Workbook, chapter 3: application 3.3, exercises 3.4 and 3.5.
