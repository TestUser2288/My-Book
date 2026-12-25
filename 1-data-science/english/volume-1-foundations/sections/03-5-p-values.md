## 3.5 p-values, power and multiple testing

In 3.4, we *used* the p-value. Now let us see how not to misuse it. This is the section that will save you the most real mistakes: a good share of the published "discoveries" that fail to replicate come from what we are about to see.

### 3.5.1 What the p-value really is

> 📐 **Definition.** The **p-value** is the probability, computed **assuming $H_0$ is true**, of getting a test statistic **at least as extreme** as the one observed.

$$p=P\bigl(\text{result as extreme or more so}\ \big|\ H_0\bigr).$$

Notice the direction of the conditioning: it is $P(\text{data}\mid H_0)$ and **not** $P(H_0\mid\text{data})$. We saw in 2.1 that **reversing a condition is the classic mistake**.

To get a feel for it, nothing beats building a world where $H_0$ is true and looking at the p-values you get. Let us simulate 10,000 Student's tests on two groups of 30 individuals **drawn from the same distribution** (so there is no real difference). Result: 4.86% of the p-values are below 0.05, 1.03% below 0.01, and 50.1% below 0.5; their mean is 0.499.

```python hide
import numpy as np
from scipy import stats

rng = np.random.default_rng(1)
pvals_h0 = np.array([stats.ttest_ind(rng.normal(0, 1, 30), rng.normal(0, 1, 30)).pvalue for _ in range(10_000)])

print("proportion of p < 0.05 when H0 is true:", round((pvals_h0 < 0.05).mean(), 4))
print("proportion of p < 0.01                :", round((pvals_h0 < 0.01).mean(), 4))
print("proportion of p < 0.50                :", round((pvals_h0 < 0.50).mean(), 4))
print("mean of the p-values                  :", round(pvals_h0.mean(), 3))
```
<!--output-->
```text
proportion of p < 0.05 when H0 is true: 0.0486
proportion of p < 0.01                : 0.0103
proportion of p < 0.50                : 0.5013
mean of the p-values                  : 0.499
```

When $H_0$ is true, **the p-value follows a uniform distribution on $[0,1]$**: 5% of tests give $p<0.05$, 1% give $p<0.01$, and so on. That is exactly what "level $\alpha=5\%$" means: **one test in twenty cries wolf** when there is nothing there. This is not a flaw of the test, it is its definition.

And when $H_0$ is **false**? With a real effect ($d=0.8$), 86.5% of tests give $p<0.05$, and the p-values crowd toward 0: in 10 bins of width 0.1, the histogram under $H_0$ is flat (980, 1,008, 1,028, 1,006, 991, 985, 1,036, 964, 1,024, 978), whereas under $H_1$ it is piled up on the left (9,248, 419, 160, 62, 47, 25, 16, 9, 7, 7).

```python hide
pvals_h1 = np.array([stats.ttest_ind(rng.normal(0.8, 1, 30), rng.normal(0, 1, 30)).pvalue for _ in range(10_000)])
print("with a real effect (d = 0.8): proportion of p < 0.05:", round((pvals_h1 < 0.05).mean(), 3))
print("histogram (10 bins) under H0:", np.histogram(pvals_h0, bins=10, range=(0, 1))[0])
print("histogram (10 bins) under H1:", np.histogram(pvals_h1, bins=10, range=(0, 1))[0])
```
<!--output-->
```text
with a real effect (d = 0.8): proportion of p < 0.05: 0.865
histogram (10 bins) under H0: [ 980 1008 1028 1006  991  985 1036  964 1024  978]
histogram (10 bins) under H1: [9248  419  160   62   47   25   16    9    7    7]
```

Under $H_0$, the histogram is **flat**; under $H_1$, it is piled up on the left. This is a valuable diagnostic tool: if you test thousands of variables and the histogram of your p-values is flat, there is probably **nothing** to find.

### 3.5.2 What the p-value is not

> ⚠️ **Five common misreadings.** A p-value of 0.03 does **not** mean:
>
> 1. that $H_0$ has a 3% chance of being true;
> 2. that $H_1$ has a 97% chance of being true;
> 3. that the effect is **large** or **important**;
> 4. that you would get $p<0.05$ again if you redid the study (**reproducibility** depends on power);
> 5. that you have a 3% chance of being wrong when you reject $H_0$.

**Point 5 deserves a demonstration**, because its consequences are serious. The real risk of being wrong when you reject depends on the **proportion of hypotheses that are true** to begin with: here again are Bayes' formula from section 2.1 and the base rate fallacy!

> 💡 **Example.** The owner tests 1,000 ideas for improvement (the color of a button, the wording of a promotion, the order of the products…). Realistically, only **10%** have a real effect (100 good ideas, 900 useless ones). Her test has a level of $\alpha=5\%$ and a power of 80%.
>
> - Good ideas detected: $100\times0.80=80$.
> - Useless ideas wrongly "detected": $900\times0.05=45$.
> - In total, 125 "significant" results, of which **45 are false positives**.

$$P(\text{false discovery}\mid\text{significant})=\frac{45}{125}=36\%.$$

More than one "significant" result in three is false, even though $\alpha$ is only 5%! It is the same mechanism as the fraud alert in 2.1.6. This is why we demand stronger evidence for hypotheses that are implausible to begin with ("extraordinary claims require extraordinary evidence").

### 3.5.3 Statistical significance ≠ practical importance

With enough data, **any** difference, however ridiculous, becomes "significant". An extreme example: two versions of a page have conversion rates of 20.00% and 20.10%, measured on 10 million visitors each. The two-proportion test gives $z=5.58$ and $p=2.3\times10^{-8}$: the gap is highly "significant", although the gain is only **0.1 percentage points**.

```python hide
nA = nB = 10_000_000
pA, pB = 0.2000, 0.2010
p_pool = (pA + pB) / 2
z = (pB - pA) / np.sqrt(p_pool * (1 - p_pool) * (2 / nA))
print("z =", round(z, 2), "   p-value =", f"{2 * stats.norm.sf(z):.1e}")
print("absolute gain:", round((pB - pA) * 100, 2), "percentage points")
```
<!--output-->
```text
z = 5.58    p-value = 2.3e-08
absolute gain: 0.1 percentage points
```

The p-value is tiny, but the gain is **0.1 points** of conversion. Is it useful? That depends on the cost of the change, not on the p-value. **Always report the effect size and its confidence interval**, never just "$p<0.05$".

### 3.5.4 Power: knowing whether you can see what you are looking for

> 💡 **Intuition.** A test is like a metal detector. A weak detector gives no signal for a small object buried deep: **no signal does not prove there is no object**. **Power** $1-\beta$ is the probability that the test detects an effect (of a given size) **if it really exists**.

Power depends on four things that are linked together:

| Factor | If it... | ...then power |
|---|---|---|
| **Effect size** | grows | increases |
| **Sample size** $n$ | grows | increases |
| **Spread** of the data | shrinks | increases |
| **Level** $\alpha$ | is relaxed (0.10 instead of 0.05) | increases (at the price of more false positives) |

**Back to our A/B test in 3.4.5** (12% versus 15%, 1,000 visitors per version). What was the power of that experiment? Under $H_1$ with $p_A=0.12$ and $p_B=0.15$, the standard error of the difference is $\sqrt{\frac{0.12\times0.88}{1000}+\frac{0.15\times0.85}{1000}}=0.01527$, and the test statistic is centered on $0.03/0.01527\approx1.965$. Power is therefore the probability that this statistic exceeds 1.96:

$$\text{power}=P\bigl(Z>1.96-1.965\bigr)\approx0.50.$$

The exact calculation gives 0.502, and a simulation of 10,000 identical experiments finds 0.495: the formula is right.

```python hide
def power_ab(p1, p2, n, alpha=0.05):
    se = np.sqrt(p1 * (1 - p1) / n + p2 * (1 - p2) / n)
    return stats.norm.cdf(abs(p2 - p1) / se - stats.norm.ppf(1 - alpha / 2))

print("power of the A/B experiment in 3.4.5:", round(power_ab(0.12, 0.15, 1000), 3))

# check by simulation
rng = np.random.default_rng(2)
rejections = 0
for _ in range(10_000):
    a, b = rng.binomial(1000, 0.12), rng.binomial(1000, 0.15)
    pp = (a + b) / 2000
    z = (b / 1000 - a / 1000) / np.sqrt(pp * (1 - pp) * 2 / 1000)
    rejections += abs(z) > 1.96
print("simulated power                     :", rejections / 10_000)
```
<!--output-->
```text
power of the A/B experiment in 3.4.5: 0.502
simulated power                     : 0.4954
```

Power was only **50%**: even if B really is 3 points better, the experiment had only **one chance in two** of detecting it. The "only just significant" result was therefore as much luck as information. An undersized test is a gamble.

**Sizing the experiment before launching it.** Fix the smallest effect of interest (here +3 points), $\alpha=5\%$ and the desired power (80% is customary), then compute $n$:

$$n\ \text{per group}=\frac{(z_{1-\alpha/2}+z_{1-\beta})^2\,\bigl[p_1(1-p_1)+p_2(1-p_2)\bigr]}{(p_2-p_1)^2}.$$

```python hide
za, zb = stats.norm.ppf(0.975), stats.norm.ppf(0.80)
def n_per_group(p1, p2):
    return (za + zb) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2)) / (p2 - p1) ** 2

for delta in (0.05, 0.03, 0.02, 0.01):
    print(f"detect 12% -> {12 + delta * 100:.0f}%: {int(np.ceil(n_per_group(0.12, 0.12 + delta))):>6} visitors per version")
```
<!--output-->
```text
detect 12% -> 17%:    775 visitors per version
detect 12% -> 15%:   2033 visitors per version
detect 12% -> 14%:   4435 visitors per version
detect 12% -> 13%:  17166 visitors per version
```

| Effect to detect | 12% → 17% | 12% → 15% | 12% → 14% | 12% → 13% |
|---|---|---|---|---|
| Visitors per version | 775 | 2,033 | 4,435 | 17,166 |

To detect 3 points with 80% power, you need **about 2,000 visitors per version**, twice what the owner had. To detect 1 point, you need **more than 17,000**. The $1/\text{effect}^2$ law is merciless: dividing the effect by 3 multiplies the requirement by about 9.

![Left: power of an A/B test as a function of the number of visitors, for three effect sizes. Right: if you "peek" at the results more and more often and stop as soon as p < 0.05, the false positive rate explodes (under H₀).](figures/ch03-power.png)

> ⚠️ **Stopping early (*peeking*).** In an online experiment, it is very tempting to look at the results every day and stop as soon as $p<0.05$. The right-hand figure shows what happens: by looking 20 times, **the false positive rate goes from 5% to about 25%**, even though there is *no* real effect. Rule: **fix the sample size in advance and conclude only at the end** (or use sequential methods designed for this).

### 3.5.5 Multiple testing: the trap of endless comparisons

> 💡 **Intuition.** If you roll a die 20 times, you will almost surely get a 6 somewhere. If you run 20 tests at 5%, there are nearly two chances in three that at least one of them will be "significant" by pure luck.

Let us reason as in 2.1.4 ("at least one"): if the 20 tests are independent and all the null hypotheses are true, the probability of getting **at least one false positive** is

$$1-(1-\alpha)^m=1-0.95^{20}\approx0.64.$$

| Number of tests $m$ | 1 | 5 | 10 | 20 | 50 | 100 |
|------------------------------------|-----|-----|-----|-----|-----|-----|
| $P(\text{at least one false positive})$ | 0.050 | 0.226 | 0.401 | 0.642 | 0.923 | 0.994 |

```python hide
for m_tests in (1, 5, 10, 20, 50, 100):
    print(f"{m_tests:>3} tests: P(at least one false positive) = {1 - 0.95 ** m_tests:.3f}")
```
<!--output-->
```text
  1 tests: P(at least one false positive) = 0.050
  5 tests: P(at least one false positive) = 0.226
 10 tests: P(at least one false positive) = 0.401
 20 tests: P(at least one false positive) = 0.642
 50 tests: P(at least one false positive) = 0.923
100 tests: P(at least one false positive) = 0.994
```

With 100 tests, it is almost certain (99.4%). As soon as you test several variables, segments or metrics, you have to take this into account. It is exactly what happens when people "dig" through a dataset: they look at 40 subgroups and report the one that stands out ("women aged 25 to 34 buy more on Thursdays").

**The classic corrections.** We test $m$ null hypotheses, with p-values $p_1,\dots,p_m$.

- **Bonferroni**: reject $H_i$ if $p_i<\alpha/m$. Simple and very cautious (the **FWER**, the probability of at least one false positive, stays ≤ $\alpha$), but it loses a lot of power when $m$ is large.
- **Holm**: sorts the p-values and applies the thresholds $\alpha/m,\ \alpha/(m-1),\dots$; **always** at least as powerful as Bonferroni, with the same guarantee. The one to prefer.
- **Benjamini–Hochberg (BH)**: no longer controls the risk of *a single* false positive, but the **proportion of false discoveries** among the rejections (the **FDR**, *false discovery rate*). Less strict, much more powerful. Ideal for exploration (screening hundreds of variables).

> 📐 **The Benjamini–Hochberg procedure.** Sort the p-values: $p_{(1)}\le\dots\le p_{(m)}$. Find the largest $k$ such that $p_{(k)}\le\dfrac km\,\alpha$. Reject the hypotheses corresponding to $p_{(1)},\dots,p_{(k)}$.

Let us put them to the test in a realistic simulation: the owner compares 100 product categories between two periods. Among them, **10** have really changed (effect $d=1$) and **90** have not moved. Each comparison uses 40 observations per period. The results are:

| Method | Discoveries | True | False |
|---|---|---|---|
| No correction ($p<0.05$) | 12 | 9 | 3 |
| Bonferroni | 7 | 7 | 0 |
| Holm | 7 | 7 | 0 |
| Benjamini-Hochberg | 9 | 9 | 0 |

```python hide
rng = np.random.default_rng(5)
m_tests, n_true, n_obs = 100, 10, 40
true_diff = np.array([1.0] * n_true + [0.0] * (m_tests - n_true))
pvals = np.array([stats.ttest_ind(rng.normal(d, 1, n_obs), rng.normal(0, 1, n_obs)).pvalue for d in true_diff])

def bonferroni(p, alpha=0.05):
    return p < alpha / len(p)

def holm(p, alpha=0.05):
    order = np.argsort(p)
    reject = np.zeros(len(p), dtype=bool)
    for rank, idx in enumerate(order):
        if p[idx] < alpha / (len(p) - rank):
            reject[idx] = True
        else:
            break
    return reject

def benjamini_hochberg(p, alpha=0.05):
    m = len(p)
    order = np.argsort(p)
    thresholds = (np.arange(1, m + 1) / m) * alpha
    ok = p[order] <= thresholds
    reject = np.zeros(m, dtype=bool)
    if ok.any():
        k = np.max(np.where(ok)[0])
        reject[order[: k + 1]] = True
    return reject

real = true_diff > 0
for name, reject in [("no correction (p < 0.05)", pvals < 0.05), ("Bonferroni", bonferroni(pvals)),
                     ("Holm", holm(pvals)), ("Benjamini-Hochberg", benjamini_hochberg(pvals))]:
    tp, fp = int((reject & real).sum()), int((reject & ~real).sum())
    print(f"{name:<26} discoveries = {tp + fp:>2}   true = {tp:>2}   false = {fp:>2}")
```
<!--output-->
```text
no correction (p < 0.05)   discoveries = 12   true =  9   false =  3
Bonferroni                 discoveries =  7   true =  7   false =  0
Holm                       discoveries =  7   true =  7   false =  0
Benjamini-Hochberg         discoveries =  9   true =  9   false =  0
```

How to read this (for this seed): without correction, we "discover" 12 effects, of which **3 are false alarms** (out of 90 null hypotheses, we expect about 4.5 false positives at 5%). Bonferroni and Holm keep only 7, **all true**, but at the cost of having **missed** 3 real effects. Benjamini-Hochberg finds 9 real ones with no false ones here; by construction, it only guarantees that on average the share of false discoveries stays below 5%. The trade-off is clear: the stricter the correction, the fewer mistakes you make, but the more real effects you miss.

> ✅ **Which one in practice?**
> - An important decision, few hypotheses, a costly false positive (launching a product, a treatment): **Holm** (or Bonferroni).
> - Exploring many hypotheses, where the candidates will be checked afterward: **Benjamini-Hochberg**.
> - Best of all: **decide in advance** which question or questions you will test. An exploratory analysis is a source of hypotheses, not a proof.

### 3.5.6 Good practice, in ten lines

1. Write down $H_0$, $H_1$, $\alpha$ and the analysis plan **before** looking at the data.
2. Size the sample for a power of at least 80%.
3. Do not stop as soon as $p<0.05$ (*peeking*).
4. Count **all** the tests you ran, not only the ones that "work", and correct if necessary.
5. Report the **effect size** and a **confidence interval**, not only the p-value.
6. Distinguish statistical significance from practical importance.
7. Do not say "accept $H_0$": say "not enough evidence".
8. Be wary of a "just significant" result (0.04): it is fragile.
9. Clearly mark what is **exploratory** and what is **confirmatory**.
10. Redo the experiment if the decision is important: **replication** is the best evidence.

> ✅ **Key takeaways (p-values, power, multiple testing).**
>
> - $p=P(\text{data as extreme}\mid H_0)$. Under $H_0$, it is **uniform** on $[0,1]$; 5% of tests give $p<0.05$ by chance.
> - It is neither $P(H_0\mid\text{data})$ nor the size of the effect. The false discovery rate depends on the proportion of true hypotheses (Bayes).
> - **Power** $=1-\beta$: depends on the effect, on $n$, on the spread and on $\alpha$. Size the experiment beforehand: $n\propto1/\text{effect}^2$.
> - **Multiple testing**: $1-(1-\alpha)^m$; correct with **Holm** (FWER) or **Benjamini-Hochberg** (FDR). No *peeking*, no *p-hacking*.
>
> 📒 **Practice.** Workbook, chapter 3: application 3.5, exercises 3.9 and 3.10.
