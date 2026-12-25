# Chapter 3: Statistics — exercises and applications

> 🧭 This workbook chapter goes with chapter 3 of the book (descriptive statistics, estimation, confidence intervals, tests, power, surveys, nonparametric methods). It contains **seven guided applications** (with the full code of the simulations that the book does not show) and **twelve solved exercises**. All the applications work on the dataset of 400 orders, `data/orders.csv`, described in section 3.1.2 of the book. Try by hand first, then check with code, and only then read the solution. ⭐ = direct application, ⭐⭐ = requires some reasoning, ⭐⭐⭐ = synthesis.

## Setup

The loading step below serves all the applications.

```python
import numpy as np
import pandas as pd
from scipy import stats

df = pd.read_csv("data/orders.csv")      # channel, amount, delivery_days, satisfaction
m = df["amount"]
print(df.shape)
```
<!--output-->
```text
(400, 4)
```

## Applications

### Application 3.1 — Describing a set of orders

*Section 3.1 of the book.*

**Context.** The owner hands you 400 orders and asks for a faithful portrait **before** any analysis. You will summarize, look at the shape, compare the channels, then link delivery time and satisfaction.

**Step 1: location and spread of the amount.**

```python
summary = pd.DataFrame({"mean": m.mean(), "median": m.median(), "std dev": m.std(),
                        "IQR": m.quantile(0.75) - m.quantile(0.25)}, index=["amount"])
print(summary.round(2))
print(m.quantile([0.05, 0.25, 0.5, 0.75, 0.95]).round(1).to_dict())
```
<!--output-->
```text
         mean  median  std dev    IQR
amount  60.25    51.0    38.02  41.65
{0.05: 19.0, 0.25: 34.2, 0.5: 51.0, 0.75: 75.8, 0.95: 128.6}
```

The mean is above the median: this is the sign of right skew, which the next step quantifies.

**Step 2: the shape.** We measure skewness, count the outliers (the $1.5\times\text{IQR}$ rule) and check whether the logarithm restores symmetry.

```python
q1, q3 = m.quantile([0.25, 0.75])
threshold = q3 + 1.5 * (q3 - q1)
print("skewness:", round(stats.skew(m), 2), "  skewness of the logarithm:", round(stats.skew(np.log(m)), 2))
print(f"outliers (> ${threshold:.1f}):", int((m > threshold).sum()))
print(df.loc[m > threshold, "channel"].value_counts().to_dict())
```
<!--output-->
```text
skewness: 1.75   skewness of the logarithm: -0.07
outliers (> $138.3): 17
{'Shop': 9, 'Website': 6, 'Social': 2}
```

**Step 3: compare the channels.**

```python
by_channel = df.groupby("channel").agg(orders=("amount", "size"), mean_amount=("amount", "mean"),
                                       median_amount=("amount", "median"), mean_delivery=("delivery_days", "mean"),
                                       satisfaction=("satisfaction", "mean")).round(2)
print(by_channel)
```
<!--output-->
```text
         orders  mean_amount  median_amount  mean_delivery  satisfaction
channel                                                                 
Shop        114        74.81          64.85           0.00          4.49
Social      138        49.01          41.50           4.49          3.72
Website     148        59.50          49.50           4.70          3.79
```

**Step 4: link delivery time and satisfaction.**

```python
print("Pearson:", round(df["delivery_days"].corr(df["satisfaction"]), 2),
      " Spearman:", round(stats.spearmanr(df["delivery_days"], df["satisfaction"]).statistic, 2))
classes = pd.cut(df["delivery_days"], [-1, 0, 3, 6, 20], labels=["pickup", "1-3 d", "4-6 d", "7 d +"])
print(df.groupby(classes, observed=True)["satisfaction"].agg(["size", "mean"]).round(2))
```
<!--output-->
```text
Pearson: -0.53  Spearman: -0.51
               size  mean
delivery_days            
pickup          114  4.49
1-3 d            88  4.03
4-6 d           156  3.76
7 d +            42  3.17
```

> **Your turn.** Write a five-line portrait of the orders for the owner (one sentence on the center, one on the spread, one on the shape, one on the channels, one on delivery time). Which of the summaries is unreliable if you keep the shop when computing the link between delivery time and satisfaction, and why?

### Application 3.2 — Bias, variance and maximum likelihood by simulation

*Section 3.2 of the book.*

**Context.** We check by simulation what the theory claims, then compare two distributions for the amounts.

**Step 1: divide by $n$ or by $n-1$?** One hundred thousand samples of size 5 from a distribution with variance 1.

```python
rng = np.random.default_rng(3)
x = rng.normal(0, 1, size=(100_000, 5))
v_n, v_n1 = x.var(axis=1, ddof=0), x.var(axis=1, ddof=1)
print("mean, dividing by n   :", round(v_n.mean(), 3), "  (theory 0.8)")
print("mean, dividing by n-1 :", round(v_n1.mean(), 3))
```
<!--output-->
```text
mean, dividing by n   : 0.801   (theory 0.8)
mean, dividing by n-1 : 1.001
```

**Step 2: the mean squared error.** Bias is a flaw, but it is not the only criterion (3.2.2). Let us compute the MSE of the two estimators of the variance (the true value is 1):

```python
print("MSE, dividing by n   :", round(((v_n - 1) ** 2).mean(), 3), "  (theory 0.36)")
print("MSE, dividing by n-1 :", round(((v_n1 - 1) ** 2).mean(), 3), "  (theory 0.50)")
```
<!--output-->
```text
MSE, dividing by n   : 0.358   (theory 0.36)
MSE, dividing by n-1 : 0.497   (theory 0.50)
```

The **biased** estimator has a lower MSE: it is a little off-center but much less variable. This illustrates the decomposition $\text{MSE}=\text{Var}+\text{Bias}^2$.

**Step 3: numerical maximum likelihood for a Gamma distribution.**

```python
from scipy import optimize

def neg_loglik(params, x):
    k, theta = params
    return np.inf if k <= 0 or theta <= 0 else -stats.gamma.logpdf(x, a=k, scale=theta).sum()

xbar, s2 = m.mean(), m.var()
start = [xbar**2 / s2, s2 / xbar]                      # estimate by moments
res = optimize.minimize(neg_loglik, start, args=(m.to_numpy(),), method="Nelder-Mead")
print("moments:", np.round(start, 3), "  log-likelihood =", round(-neg_loglik(start, m.to_numpy()), 1))
print("MLE    :", np.round(res.x, 3), "  log-likelihood =", round(-res.fun, 1))
```
<!--output-->
```text
moments: [ 2.511 23.991]   log-likelihood = -1942.2
MLE    : [ 3.001 20.074]   log-likelihood = -1938.9
```

**Step 4: Gamma or log-normal?** Both distributions have two parameters, so we can compare their maximum log-likelihoods directly.

```python
k, _, theta = stats.gamma.fit(m, floc=0)
s, _, scale = stats.lognorm.fit(m, floc=0)
print("Gamma     :", round(stats.gamma.logpdf(m, k, 0, theta).sum(), 1))
print("Log-normal:", round(stats.lognorm.logpdf(m, s, 0, scale).sum(), 1))
```
<!--output-->
```text
Gamma     : -1938.9
Log-normal: -1931.0
```

> **Your turn.** Which of the two distributions describes the amounts better? Is the gap large? How would you decide if the two models had different numbers of parameters (Akaike's criterion)?

### Application 3.3 — Confidence intervals: coverage and bootstrap

*Section 3.3 of the book.*

**Step 1: what does "95%" mean?** We treat the 400 orders as the population, draw 20,000 samples of 40 orders (without replacement) and count the Student intervals that contain the true mean.

```python
rng = np.random.default_rng(21)
population, mu, n_sample = m.to_numpy(), m.mean(), 40
t_crit = stats.t.ppf(0.975, n_sample - 1)
covered, widths = 0, []
for _ in range(20_000):
    e = rng.choice(population, size=n_sample, replace=False)
    half = t_crit * e.std(ddof=1) / np.sqrt(n_sample)
    covered += abs(e.mean() - mu) <= half
    widths.append(2 * half)
print("coverage:", round(covered / 20_000, 4), "  average width: $" + str(round(np.mean(widths), 2)))
```
<!--output-->
```text
coverage: 0.9451   average width: $23.88
```

**Step 2: the bootstrap.** A "percentile" interval for the median and for the 90th percentile of the amounts.

```python
rng = np.random.default_rng(42)
B = 10_000
draws = rng.choice(population, size=(B, len(population)), replace=True)
for name, stat in [("median", np.median), ("90th percentile", lambda a, axis: np.percentile(a, 90, axis=axis))]:
    values = stat(draws, axis=1)
    print(f"{name:15s} observed = {stat(population, axis=0):6.1f}   95% CI = {np.percentile(values, [2.5, 97.5]).round(1)}")
```
<!--output-->
```text
median          observed =   51.0   95% CI = [47.3 55.1]
90th percentile observed =  107.4   95% CI = [ 98.1 119.1]
```

**Step 3: Wald versus Wilson, exact coverage.** For a true proportion $p$ and a sample of size $n$, we can compute the coverage **without simulation**: we add up the binomial probabilities of the results $k$ whose interval contains $p$.

```python
def coverage(n, p, method):
    k = np.arange(n + 1); ph = k / n; z = 1.96
    if method == "Wald":
        half = z * np.sqrt(ph * (1 - ph) / n); lo, hi = ph - half, ph + half
    else:
        center = (k + z**2 / 2) / (n + z**2)
        half = z / (n + z**2) * np.sqrt(k * (n - k) / n + z**2 / 4); lo, hi = center - half, center + half
    return float((stats.binom.pmf(k, n, p) * ((lo <= p) & (p <= hi))).sum())

for n, p in [(20, 0.05), (20, 0.30), (100, 0.05), (1000, 0.20)]:
    print(f"n = {n:>4}, p = {p:.2f}: Wald {coverage(n, p, 'Wald'):.3f}   Wilson {coverage(n, p, 'Wilson'):.3f}")
```
<!--output-->
```text
n =   20, p = 0.05: Wald 0.639   Wilson 0.925
n =   20, p = 0.30: Wald 0.947   Wilson 0.975
n =  100, p = 0.05: Wald 0.877   Wilson 0.966
n = 1000, p = 0.20: Wald 0.947   Wilson 0.947
```

> **Your turn.** For which $(n,p)$ is the Wald method far below 95%? Is this consistent with the book's advice (3.3.4)?

### Application 3.4 — Comparing the three channels

*Section 3.4 of the book.*

**Context.** There are three possible comparisons between channels. For each one: Welch's test, a confidence interval of the difference and Cohen's $d$; then a Holm correction to account for the three tests (3.5.5).

```python
from itertools import combinations
groups = {c: g["amount"].to_numpy() for c, g in df.groupby("channel")}
rows = []
for a, b in combinations(["Shop", "Website", "Social"], 2):
    x, y = groups[a], groups[b]
    t = stats.ttest_ind(x, y, equal_var=False)
    ci = t.confidence_interval()
    s_pooled = np.sqrt(((len(x) - 1) * x.var(ddof=1) + (len(y) - 1) * y.var(ddof=1)) / (len(x) + len(y) - 2))
    rows.append({"comparison": f"{a} - {b}", "gap": x.mean() - y.mean(), "CI_low": ci.low,
                 "CI_high": ci.high, "p": t.pvalue, "Cohen_d": (x.mean() - y.mean()) / s_pooled})
tab = pd.DataFrame(rows)
```

```python
# Holm: sort the p-values, multiply the k-th smallest by (m - k + 1), then make the sequence increasing
order = tab["p"].argsort().to_numpy()
raw, adjusted, current = tab["p"].to_numpy(), np.empty(3), 0.0
for rank, i in enumerate(order):
    current = max(current, min(1.0, (3 - rank) * raw[i]))
    adjusted[i] = current
tab["p_Holm"] = adjusted
with pd.option_context("display.float_format", "{:.4g}".format, "display.width", 120):
    print(tab.to_string(index=False))
```
<!--output-->
```text
      comparison   gap  CI_low  CI_high         p  Cohen_d    p_Holm
  Shop - Website 15.31   5.571    25.04  0.002188   0.3889  0.004377
   Shop - Social  25.8   16.66    34.94 8.016e-08   0.7222 2.405e-07
Website - Social 10.49   2.393    18.59    0.0113   0.2996    0.0113
```

**A test of independence.** Does satisfaction (rating $\ge4$) depend on the channel?

```python
df["satisfied"] = df["satisfaction"] >= 4
table = pd.crosstab(df["channel"], df["satisfied"])
chi2, p, dof, expected = stats.chi2_contingency(table)
cramer_v = np.sqrt(chi2 / (table.values.sum() * (min(table.shape) - 1)))
print(table, f"\nchi-squared = {chi2:.2f}, dof = {dof}, p = {p:.1e}, Cramér's V = {cramer_v:.2f}", sep="")
```
<!--output-->
```text
satisfied  False  True 
channel                
Shop           5    109
Social        51     87
Website       45    103
chi-squared = 38.40, dof = 2, p = 4.6e-09, Cramér's V = 0.31
```

> **Your turn.** Do the three gaps remain significant after the Holm correction? Which one matters most in practice (look at $d$ and the interval)? Why can we not conclude that the channel *causes* the difference in satisfaction (reminder: the shop has no delivery time)?

### Application 3.5 — Power, stopping early and multiple testing

*Section 3.5 of the book.*

**Step 1: the p-value under $H_0$ is uniform.**

```python
rng = np.random.default_rng(1)
p0 = np.array([stats.ttest_ind(rng.normal(0, 1, 30), rng.normal(0, 1, 30)).pvalue for _ in range(5_000)])
print("share of p < 0.05:", round((p0 < 0.05).mean(), 3), "  share of p < 0.50:", round((p0 < 0.50).mean(), 3))
print("histogram (10 bins):", np.histogram(p0, bins=10, range=(0, 1))[0])
```
<!--output-->
```text
share of p < 0.05: 0.05   share of p < 0.50: 0.489
histogram (10 bins): [493 483 487 506 476 493 535 480 538 509]
```

**Step 2: the power of the A/B test (12% versus 15%, 1,000 visitors per version)**, by the formula and then by simulation.

```python
def power(p1, p2, n, alpha=0.05):
    se = np.sqrt(p1 * (1 - p1) / n + p2 * (1 - p2) / n)
    return stats.norm.cdf(abs(p2 - p1) / se - stats.norm.ppf(1 - alpha / 2))

rng = np.random.default_rng(2)
a, b = rng.binomial(1000, 0.12, 10_000), rng.binomial(1000, 0.15, 10_000)
pp = (a + b) / 2000
z = (b - a) / 1000 / np.sqrt(pp * (1 - pp) * 2 / 1000)
print("formula:", round(power(0.12, 0.15, 1000), 3), "  simulation:", round((np.abs(z) > 1.96).mean(), 3))
n_required = next(n for n in range(100, 20_000, 50) if power(0.12, 0.15, n) >= 0.80)
print("visitors per version for 80% power:", n_required)
```
<!--output-->
```text
formula: 0.502   simulation: 0.5
visitors per version for 80% power: 2050
```

**Step 3: stopping early (*peeking*).** There is no real difference (12% on both sides). We look at the results after each batch of 100 visitors per version (20 looks in total) and stop as soon as $p<0.05$.

```python
rng = np.random.default_rng(7)
trials, looks, step = 4_000, 20, 100
a = rng.binomial(1, 0.12, (trials, looks * step)).cumsum(axis=1)[:, step - 1::step]
b = rng.binomial(1, 0.12, (trials, looks * step)).cumsum(axis=1)[:, step - 1::step]
n = step * np.arange(1, looks + 1)
pp = (a + b) / (2 * n)
z = (b - a) / n / np.sqrt(np.maximum(pp * (1 - pp) * 2 / n, 1e-12))
print("false positives with a single final look:", round((np.abs(z[:, -1]) > 1.96).mean(), 3))
print("false positives when stopping at the first p < 0.05:", round((np.abs(z) > 1.96).any(axis=1).mean(), 3))
```
<!--output-->
```text
false positives with a single final look: 0.054
false positives when stopping at the first p < 0.05: 0.24
```

**Step 4: multiple testing.** One hundred comparisons, ten of them with a real effect ($d=1$), 40 observations per group.

```python
rng = np.random.default_rng(5)
real = np.array([True] * 10 + [False] * 90)
p = np.array([stats.ttest_ind(rng.normal(float(v), 1, 40), rng.normal(0, 1, 40)).pvalue for v in real])
order = np.argsort(p); ranks = np.arange(1, 101)
holm = np.zeros(100, bool); holm[order[np.cumprod(p[order] < 0.05 / (101 - ranks)).astype(bool)]] = True
ok = p[order] <= ranks / 100 * 0.05
bh = np.zeros(100, bool)
if ok.any():
    bh[order[: np.max(np.where(ok)[0]) + 1]] = True
for name, r in [("no correction", p < 0.05), ("Bonferroni", p < 0.05 / 100), ("Holm", holm), ("Benjamini-Hochberg", bh)]:
    print(f"{name:20s} discoveries = {r.sum():>2}   true = {(r & real).sum():>2}   false = {(r & ~real).sum():>2}")
```
<!--output-->
```text
no correction        discoveries = 12   true =  9   false =  3
Bonferroni           discoveries =  7   true =  7   false =  0
Holm                 discoveries =  7   true =  7   false =  0
Benjamini-Hochberg   discoveries =  9   true =  9   false =  0
```

> **Your turn.** How many looks does it take for the false positive rate to exceed 20%? What happens to Benjamini-Hochberg if you raise the number of real effects to 30?

### Application 3.6 — Stratifying and weighting

*Section 3.6 of the book.*

**Step 1: the gain from stratification.** A database of 10,000 customers in three channels (4,000, 3,500 and 2,500); we estimate average spending with 200 customers, either at random or by proportional strata.

```python
rng = np.random.default_rng(50)
sizes = {"Social": 4000, "Website": 3500, "Shop": 2500}
base = {"Social": 3.7, "Website": 3.9, "Shop": 4.1}
strata = {c: np.exp(rng.normal(base[c], 0.55, size=n)) for c, n in sizes.items()}
pop = np.concatenate(list(strata.values())); N = len(pop)
n_h = {c: round(200 * n / N) for c, n in sizes.items()}          # 80, 70, 50
srs, strat = [], []
for _ in range(5_000):
    srs.append(rng.choice(pop, 200, replace=False).mean())
    strat.append(sum(sizes[c] / N * rng.choice(strata[c], n_h[c], replace=False).mean() for c in sizes))
print("true mean:", round(pop.mean(), 2))
print("SRS        : standard error =", round(np.std(srs), 2), "\nstratified : standard error =", round(np.std(strat), 2))
```
<!--output-->
```text
true mean: 56.4
SRS        : standard error = 2.46 
stratified : standard error = 2.36
```

**Step 2: correct an unbalanced sample.** Among 300 replies to a questionnaire, 150 come from Social, 120 from the website and 30 from the shop, whereas the customer base is split 40%, 35% and 25%. The satisfaction rates by channel are 63%, 70% and 96%.

```python
rate = pd.Series({"Social": 0.63, "Website": 0.70, "Shop": 0.96})
replies = pd.Series({"Social": 150, "Website": 120, "Shop": 30})
population = pd.Series({"Social": 0.40, "Website": 0.35, "Shop": 0.25})
weights = population / (replies / replies.sum())
print("weights:", weights.round(2).to_dict())
print("naive mean:", round((replies * rate).sum() / replies.sum(), 3),
      "  weighted:", round((replies * weights * rate).sum() / (replies * weights).sum(), 3))
```
<!--output-->
```text
weights: {'Social': 0.8, 'Website': 0.87, 'Shop': 2.5}
naive mean: 0.691   weighted: 0.737
```

> **Your turn.** What happens to the standard error of the stratified estimator if you survey the **same number** of customers in each stratum (equal allocation)? Why can weighting not correct a nonresponse bias *within* a channel?

### Application 3.7 — Tests without assuming a distribution: ranks and permutations

*Section 3.7 of the book.*

**Step 1: Welch or Mann-Whitney?** Two small groups, one of which contains an extreme value.

```python
ga = np.array([12, 15, 14, 10, 13, 40]); gb = np.array([9, 8, 11, 10, 7, 12])
print("Welch:", round(stats.ttest_ind(ga, gb, equal_var=False).pvalue, 3),
      "  Mann-Whitney:", round(stats.mannwhitneyu(ga, gb).pvalue, 3))
```
<!--output-->
```text
Welch: 0.15   Mann-Whitney: 0.02
```

**Step 2: a permutation test on the median**, a statistic for which there is no simple formula (shop versus Social).

```python
rng = np.random.default_rng(12)
shop = df.loc[df["channel"] == "Shop", "amount"].to_numpy()
social = df.loc[df["channel"] == "Social", "amount"].to_numpy()
values, n_shop = np.concatenate([shop, social]), len(shop)
obs = np.median(shop) - np.median(social)
diffs = np.empty(20_000)
for k in range(20_000):
    shuffled = rng.permutation(values)
    diffs[k] = np.median(shuffled[:n_shop]) - np.median(shuffled[n_shop:])
print("observed difference of medians: $" + str(round(obs, 2)))
print("permutation p-value:", (np.sum(np.abs(diffs) >= abs(obs)) + 1) / (len(diffs) + 1))
```
<!--output-->
```text
observed difference of medians: $23.35
permutation p-value: 4.999750012499375e-05
```

**Step 3: normality, channel by channel.**

```python
for c, g in df.groupby("channel"):
    print(f"{c:8s} Shapiro (amount) p = {stats.shapiro(g['amount']).pvalue:.1e}   Shapiro (log) p = {stats.shapiro(np.log(g['amount'])).pvalue:.3f}")
```
<!--output-->
```text
Shop     Shapiro (amount) p = 4.0e-07   Shapiro (log) p = 0.301
Social   Shapiro (amount) p = 5.9e-09   Shapiro (log) p = 0.710
Website  Shapiro (amount) p = 2.0e-13   Shapiro (log) p = 0.243
```

> **Your turn.** Does the conclusion of the permutation test on the median differ from that of Welch's test on the mean? Why can the p-value never be exactly zero?

## Exercises

### Exercise 3.1 ⭐ — Summarizing eight orders (section 3.1)

Eight orders in dollars: $12,\,15,\,15,\,18,\,20,\,22,\,25,\,60$. Compute the mean, the median, the mode, the standard deviation (with $n-1$) and the interquartile range. Which measure of location is the most representative, and why?

### Exercise 3.2 ⭐ — The unbiased variance (section 3.2)

A sample of 5 delivery times: $4,\,8,\,6,\,5,\,7$ days. Compute the variance dividing by $n$, then by $n-1$. Which one should you use to estimate the variance of **all** delivery times?

### Exercise 3.3 ⭐⭐ — Maximum likelihood of an arrival rate (section 3.2)

The number of orders per hour was recorded 8 times: $2,\,3,\,1,\,4,\,0,\,3,\,2,\,5$. We model it with a Poisson$(\lambda)$ distribution. (a) Write the log-likelihood and find $\hat\lambda$ by differentiating. (b) With this estimate, what is the probability of receiving no orders in an hour?

### Exercise 3.4 ⭐ — Confidence interval of a mean (section 3.3)

On $n=36$ orders: $\bar x=52$ dollars, $s=12$ dollars. Give a 95% confidence interval of the mean, then a 99% one. What does the "95%" mean?

### Exercise 3.5 ⭐⭐ — Confidence interval of a proportion (section 3.3)

A questionnaire sent to 60 customers gives 18 "very satisfied". Compute the 95% CI of the true proportion with the Wald method and with the Wilson method. Why are they different?

### Exercise 3.6 ⭐⭐ — Does the carrier keep its promise? (section 3.4)

The carrier promises an average delivery time of 3 days. On 25 parcels, we measure an average of 3.6 days with a standard deviation of 1.5 days. (a) Test $H_0:\mu=3$ against $H_1:\mu\neq3$ at 5%. (b) What does a one-sided test $H_1:\mu>3$ change? (c) Can we say that the carrier keeps its promise?

### Exercise 3.7 ⭐⭐ — An A/B test (sections 3.4 and 3.5)

Version A: 45 purchases from 500 visitors. Version B: 66 purchases from 500 visitors. (a) Is B better, at 5%? (b) Give a CI of the difference. (c) What was the power of this test if the true gap is the one observed?

### Exercise 3.8 ⭐⭐ — Does a promo code have an effect? (section 3.4)

Of 100 customers who received a promo code, 30 made a purchase; of 100 customers without a code, 45 made a purchase. Does the code have an effect? Build the table, compute the expected counts and the chi-squared test. Compare with the two-proportion test.

### Exercise 3.9 ⭐⭐⭐ — Sizing an experiment (section 3.5)

The current conversion rate is 20%. The owner wants to detect a rise to 24% with 80% power and $\alpha=5\%$. (a) How many visitors per version? (b) And to detect 22%? (c) Explain the ratio between the two results.

### Exercise 3.10 ⭐⭐⭐ — Multiple testing (section 3.5)

An analyst tests 8 hypotheses and obtains the p-values 0.001, 0.008, 0.012, 0.030, 0.040, 0.200, 0.500 and 0.700. Which are rejected at 5% (a) without correction, (b) with Bonferroni, (c) with Holm, (d) with Benjamini-Hochberg?

### Exercise 3.11 ⭐ — Margin of error of a survey (section 3.6)

A satisfaction survey collects 625 replies drawn at random from the customer base. (a) What is the maximum 95% margin of error on a proportion? (b) How many replies are needed for a margin of ±2 points? (c) What does this margin not tell you?

### Exercise 3.12 ⭐⭐ — Mann-Whitney by hand (section 3.7)

Three orders from the website: $12,\,15,\,14$ dollars; three orders from the shop: $9,\,8,\,11$ dollars. (a) Rank the six values and compute the sum of the ranks of the first group. (b) What is the probability that an order drawn at random from the first group exceeds an order drawn from the second? (c) Among the $\binom{6}{3}=20$ possible ways of splitting the six values into two groups of three, how many give a result at least as extreme? What is the smallest two-sided p-value attainable with groups of 3?

## Solutions

### Solution 3.1

Mean: $187/8=23.375$. Sorted: $12,15,15,18,20,22,25,60$: the median is $(18+20)/2=19$. Mode: 15. Standard deviation ($n-1$): see the code (≈ 15.4). The quartiles (NumPy's method) give an IQR of 7.75. The **median** (19) is the most representative: the mean (23.4) is pulled upward by the \$60 order (an extreme value), more than twice as large as any other.

```python
import numpy as np
from scipy import stats
x = np.array([12, 15, 15, 18, 20, 22, 25, 60])
print("mean:", x.mean(), " median:", np.median(x), " mode:", stats.mode(x).mode)
print("standard deviation (n-1):", round(x.std(ddof=1), 2))
print("IQR:", np.percentile(x, 75) - np.percentile(x, 25))
```
<!--output-->
```text
mean: 23.375  median: 19.0  mode: 15
standard deviation (n-1): 15.38
IQR: 7.75
```

### Solution 3.2

$\bar x=6$; deviations: $-2,2,0,-1,1$; squares: $4,4,0,1,1$; sum $=10$. Dividing by $n$: $10/5=2$. Dividing by $n-1$: $10/4=2.5$. To estimate the variance of the **population**, use $n-1$ (the unbiased estimator, 3.2.3).

```python
d = np.array([4, 8, 6, 5, 7])
print("var (n)   :", d.var(ddof=0), "   var (n-1) :", d.var(ddof=1))
```
<!--output-->
```text
var (n)   : 2.0    var (n-1) : 2.5
```

### Solution 3.3

(a) $\ell(\lambda)=\sum_i\bigl(-\lambda+x_i\ln\lambda-\ln x_i!\bigr)=-n\lambda+\ln\lambda\sum x_i-\sum\ln x_i!$. $\ell'(\lambda)=-n+\dfrac{\sum x_i}{\lambda}=0\Rightarrow\hat\lambda=\bar x=\dfrac{20}8=2.5$ (it is a maximum because $\ell''=-\sum x_i/\lambda^2<0$). (b) $P(N=0)=e^{-2.5}\approx0.082$.

```python
x = np.array([2, 3, 1, 4, 0, 3, 2, 5])
lam = x.mean()
print("lambda hat =", lam, "  P(0 orders) =", round(np.exp(-lam), 4))
grid = np.linspace(0.5, 6, 1101)
print("maximum on a grid:", round(grid[np.argmax([stats.poisson.logpmf(x, g).sum() for g in grid])], 2))
```
<!--output-->
```text
lambda hat = 2.5   P(0 orders) = 0.0821
maximum on a grid: 2.5
```

### Solution 3.4

Standard error: $12/\sqrt{36}=2$. Student's critical value with 35 degrees of freedom: 2.030 (95%) and 2.724 (99%). 95% CI: $52\pm2.030\times2=[47.9,\,56.1]$. 99% CI: $52\pm2.724\times2=[46.6,\,57.4]$ (wider: more confidence costs precision). "95%": if we repeated the survey many times, about 95% of the intervals built this way would contain the true mean.

```python
n, xbar, s = 36, 52, 12
se = s / np.sqrt(n)
for level in (0.95, 0.99):
    t = stats.t.ppf(1 - (1 - level) / 2, n - 1)
    print(f"{level:.0%}: t = {t:.3f}   CI = [{xbar - t * se:.1f}, {xbar + t * se:.1f}]")
```
<!--output-->
```text
95%: t = 2.030   CI = [47.9, 56.1]
99%: t = 2.724   CI = [46.6, 57.4]
```

### Solution 3.5

$\hat p=18/60=0.30$. Wald: standard error $\sqrt{0.3\times0.7/60}=0.0592$, CI $0.30\pm0.116=[0.184,\,0.416]$. Wilson (see the code) gives about $[0.199,\,0.425]$: shifted slightly toward the center and extending further on the right. Wilson is more reliable because it takes into account that the standard error depends on $p$ itself, hence better coverage for modest $n$.

```python
k, n = 18, 60
p = k / n
d = 1.96 * np.sqrt(p * (1 - p) / n)
print(f"Wald  : [{p - d:.3f}, {p + d:.3f}]")
w = stats.binomtest(k, n).proportion_ci(confidence_level=0.95, method="wilson")
print(f"Wilson: [{w.low:.3f}, {w.high:.3f}]")
```
<!--output-->
```text
Wald  : [0.184, 0.416]
Wilson: [0.199, 0.425]
```

### Solution 3.6

(a) $t=\dfrac{3.6-3}{1.5/\sqrt{25}}=\dfrac{0.6}{0.3}=2.0$ with 24 degrees of freedom. Two-sided critical value at 5%: 2.064. Since $2.0<2.064$ (and $p\approx0.057$), we narrowly **fail to reject** $H_0$. (b) One-sided, $p\approx0.028<0.05$: we reject. But you may choose the direction of the test only **before** seeing the data, and only if you truly care about an overrun alone; deciding afterward would be cheating. (c) Honestly, the data are **borderline**: the estimated average delay is 0.6 days, and the 95% CI ($3.6\pm2.064\times0.3=[2.98,\,4.22]$) only just includes 3. We can claim neither that the promise is kept nor that it is not; more parcels are needed.

```python
n, xbar, s, mu0 = 25, 3.6, 1.5, 3
t = (xbar - mu0) / (s / np.sqrt(n))
print("t =", t, "  two-sided p =", round(2 * stats.t.sf(t, n - 1), 4), "  one-sided p =", round(stats.t.sf(t, n - 1), 4))
tc = stats.t.ppf(0.975, n - 1)
print(f"95% CI: [{xbar - tc * s / np.sqrt(n):.2f}, {xbar + tc * s / np.sqrt(n):.2f}]")
```
<!--output-->
```text
t = 2.0000000000000004   two-sided p = 0.0569   one-sided p = 0.0285
95% CI: [2.98, 4.22]
```

### Solution 3.7

(a) $\hat p_A=0.09$, $\hat p_B=0.132$, $\hat p=\frac{111}{1000}=0.111$. $z=\dfrac{0.042}{\sqrt{0.111\times0.889\times(2/500)}}=\dfrac{0.042}{0.01987}\approx2.11$, $p\approx0.035$: significant at 5%. (b) Unpooled standard error $\approx0.0198$, so CI $=0.042\pm0.039=[0.003,\,0.081]$: the gap is positive, but very imprecise (from 0.3 to 8 points!). (c) Power, if the true gap is the one observed, is about 56%: the experiment was undersized (see the code).

```python
kA, kB, n = 45, 66, 500
pA, pB = kA / n, kB / n
pp = (kA + kB) / (2 * n)
z = (pB - pA) / np.sqrt(pp * (1 - pp) * 2 / n)
print("z =", round(z, 3), "  p =", round(2 * stats.norm.sf(z), 4))
se = np.sqrt(pA * (1 - pA) / n + pB * (1 - pB) / n)
print(f"95% CI of the difference: [{pB - pA - 1.96 * se:.4f}, {pB - pA + 1.96 * se:.4f}]")
print("power:", round(stats.norm.cdf((pB - pA) / se - 1.96), 3))
```
<!--output-->
```text
z = 2.114   p = 0.0345
95% CI of the difference: [0.0031, 0.0809]
power: 0.563
```

### Solution 3.8

Table: promo code: 30 purchases, 70 none; no code: 45 purchases, 55 none. Totals: columns 75 and 125; rows 100 and 100. Expected counts (under independence): purchases $100\times75/200=37.5$ in each row; non-purchases $62.5$. Each cell differs from its expected count by $7.5$, so $\chi^2=\sum\frac{(O-E)^2}{E}=2\times\dfrac{7.5^2}{37.5}+2\times\dfrac{7.5^2}{62.5}=3.0+1.8=4.8$ (without continuity correction), 1 degree of freedom, $p\approx0.029$ (0.041 with the Yates correction, which is more cautious). **Careful: the promo code is associated with *fewer* purchases** (30% versus 45%): the test signals a difference, not its direction. (And the two-proportion test gives $z^2=\chi^2$: the same $p$.)

```python
from scipy.stats import chi2_contingency
tab = np.array([[30, 70], [45, 55]])
chi2, p, dof, expected = chi2_contingency(tab, correction=False)
print("expected:\n", expected)
print("chi-squared =", round(chi2, 3), " p =", round(p, 4), " (with Yates correction:", round(chi2_contingency(tab)[1], 4), ")")
pp = 75 / 200
z = (0.45 - 0.30) / np.sqrt(pp * (1 - pp) * 2 / 100)
print("z =", round(z, 3), " z^2 =", round(z**2, 3), " p =", round(2 * stats.norm.sf(abs(z)), 4))
```
<!--output-->
```text
expected:
 [[37.5 62.5]
 [37.5 62.5]]
chi-squared = 4.8  p = 0.0285  (with Yates correction: 0.0409 )
z = 2.191  z^2 = 4.8  p = 0.0285
```

### Solution 3.9

(a) $n=\dfrac{(1.96+0.8416)^2\,[0.2\times0.8+0.24\times0.76]}{0.04^2}\approx1{,}680$ per version. (b) For 22%, the effect is half as large: $n\approx6{,}500$. (c) Dividing the effect by 2 multiplies $n$ by **about 4**: $n\propto1/\text{effect}^2$.

```python
za, zb = stats.norm.ppf(0.975), stats.norm.ppf(0.80)
def n_group(p1, p2):
    return (za + zb) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2)) / (p2 - p1) ** 2
print("20 -> 24%:", int(np.ceil(n_group(0.20, 0.24))), "  20 -> 22%:", int(np.ceil(n_group(0.20, 0.22))))
print("ratio:", round(n_group(0.20, 0.22) / n_group(0.20, 0.24), 2))
```
<!--output-->
```text
20 -> 24%: 1680   20 -> 22%: 6507
ratio: 3.87
```

### Solution 3.10

(a) Without correction: $p<0.05$ for the first 5. (b) Bonferroni: threshold $0.05/8=0.00625$: only 0.001 is rejected. (c) Holm: thresholds $0.05/8=0.00625$, $0.05/7=0.00714$, $0.05/6=0.00833$, …: $0.001<0.00625$ ✓; $0.008>0.00714$ ✗: we stop. A single rejection, like Bonferroni. (d) BH: thresholds $\frac k8\times0.05$: $0.00625;\ 0.0125;\ 0.01875;\ 0.025;\ 0.03125;\dots$; $p_{(1)}=0.001\le0.00625$ ✓, $p_{(2)}=0.008\le0.0125$ ✓, $p_{(3)}=0.012\le0.01875$ ✓, $p_{(4)}=0.030>0.025$ ✗, $p_{(5)}=0.040>0.03125$ ✗. The largest $k$ that works is 3: the first **three** are rejected.

```python
p = np.array([0.001, 0.008, 0.012, 0.030, 0.040, 0.200, 0.500, 0.700])
m = len(p)
print("no correction     :", int((p < 0.05).sum()), "rejected")
print("Bonferroni        :", int((p < 0.05 / m).sum()), "rejected")
rank = np.arange(1, m + 1)
holm = np.cumprod(p < 0.05 / (m - rank + 1))     # stop at the first failure
print("Holm              :", int(holm.sum()), "rejected")
ok = p <= rank / m * 0.05
print("Benjamini-Hochberg:", int(np.max(np.where(ok)[0]) + 1) if ok.any() else 0, "rejected")
```
<!--output-->
```text
no correction     : 5 rejected
Bonferroni        : 1 rejected
Holm              : 1 rejected
Benjamini-Hochberg: 3 rejected
```

### Solution 3.11

(a) $1.96\sqrt{0.25/625}=1.96\times0.02=0.0392$: about **±3.9 points**. (b) $n\ge(1.96/0.02)^2\times0.25\approx2{,}401$ replies. (c) This margin covers only the **sampling error**; it says nothing about selection bias or nonresponse (3.6.1), which are often larger.

```python
print("margin for n = 625:", round(1.96 * np.sqrt(0.25 / 625) * 100, 2), "points")
print("n for ±2 points   :", int(np.ceil((1.96 / 0.02) ** 2 * 0.25)))
```
<!--output-->
```text
margin for n = 625: 3.92 points
n for ±2 points   : 2401
```

### Solution 3.12

(a) Sorted values: $8,9,11,12,14,15$; ranks $1$ to $6$. The first group ($12,15,14$) holds ranks $4,6,5$: sum $=15$. (b) Every order in the first group exceeds every order in the second: $U=9$ out of $3\times3=9$ pairs, so the probability is $1$. (c) Only one split puts the first group right at the top, and only one other puts it right at the bottom: **2** splits out of 20 are as extreme (in either direction), hence an exact two-sided p-value of $2/20=0.10$. With groups of 3, the smallest possible p-value is therefore 0.10: **no test of this kind can reject at 5%**, even with perfect separation. Small samples lack power by their very structure.

```python
A, B = np.array([12, 15, 14]), np.array([9, 8, 11])
print("sum of the ranks of group A:", stats.rankdata(np.concatenate([A, B]))[:3].sum())
print("exact Mann-Whitney p:", stats.mannwhitneyu(A, B, method="exact").pvalue)
```
<!--output-->
```text
sum of the ranks of group A: 15.0
exact Mann-Whitney p: 0.1
```
