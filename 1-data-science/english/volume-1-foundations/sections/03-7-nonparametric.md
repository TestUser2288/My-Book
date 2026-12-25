## 3.7 ➕ Going further: nonparametric methods

> 🧭 **Optional section.** The tests of 3.4 (Student, Welch) assume, at least approximately, that means follow a normal distribution. **Nonparametric** (or *distribution-free*) methods avoid assuming a particular shape. They are valuable for small samples, ordinal variables (ratings from 1 to 5) or very skewed data full of extreme values.

### 3.7.1 Replacing values with their ranks

> 💡 **Intuition.** Instead of working on the values, we **sort** them from smallest to largest and work on their **ranks** (1st, 2nd, 3rd…). An extreme value of 1,000,000 simply has the rank "last": it can no longer distort the result. Ranks lose a little information (the size of the gaps), but gain considerable **robustness**.

```python hide
import numpy as np
import pandas as pd
from scipy import stats

x = np.array([12, 15, 14, 10, 13, 40])     # one customer spent 40: an extreme value
print("values:", x)
print("ranks :", stats.rankdata(x))
```
<!--output-->
```text
values: [12 15 14 10 13 40]
ranks : [2. 5. 4. 1. 3. 6.]
```

For six orders of 12, 15, 14, 10, 13 and 40 dollars, the ranks are 2, 5, 4, 1, 3 and 6: the extreme value (40) simply gets rank 6, the same as it would have had if it were 16.

### 3.7.2 The Mann-Whitney test (two independent groups)

This is the nonparametric counterpart of Welch's test. We pool the two groups, rank all the values, then check whether the ranks of one group are systematically higher than those of the other.

> 💡 **A very telling interpretation.** The statistic $U/(n_1n_2)$ is the probability that an observation drawn at random from group A **exceeds** an observation drawn at random from group B. A value of 0.5: no difference; close to 1: A dominates B. (It is also the **AUC** of volume II.)

**A case where Student's test gets it wrong.** Two small groups of 6 orders: 12, 15, 14, 10, 13 and 40 dollars on one side, 9, 8, 11, 10, 7 and 12 dollars on the other (means of 17.3 and 9.5 dollars). In the first, one customer spends an exceptional amount. Welch's test gives $p=0.15$, Mann-Whitney $p=0.02$.

```python hide
ga = np.array([12, 15, 14, 10, 13, 40])
gb = np.array([9, 8, 11, 10, 7, 12])
print("means:", ga.mean().round(1), gb.mean().round(1))
print("Welch          : p =", round(stats.ttest_ind(ga, gb, equal_var=False).pvalue, 3))
print("Mann-Whitney   : p =", round(stats.mannwhitneyu(ga, gb).pvalue, 3))
```
<!--output-->
```text
means: 17.3 9.5
Welch          : p = 0.15
Mann-Whitney   : p = 0.02
```

Almost **all** the customers in the first group spend more than those in the second; the 40 alone inflates the variance and drowns the effect in Student's test ($p\approx0.15$, not significant). The Mann-Whitney test does see the systematic dominance of group A ($p\approx0.02$, significant). This is the power that robustness gains you when data are "dirty".

**On our 400 orders** (shop versus Social), a single `scipy` instruction is enough:

```python hide
shop = df.loc[df["channel"] == "Shop", "amount"]
social = df.loc[df["channel"] == "Social", "amount"]
u = stats.mannwhitneyu(shop, social, alternative="two-sided")
print("U =", u.statistic, "  p-value =", u.pvalue)
print("P(shop order > Social order) =", round(u.statistic / (len(shop) * len(social)), 3))
```
<!--output-->
```text
U = 11246.0   p-value = 4.410098845865466e-09
P(shop order > Social order) = 0.715
```

```python
u = stats.mannwhitneyu(shop, social)        # amounts for the two channels (3.4.3)
print(u.statistic, f"{u.pvalue:.1e}")
```
<!--output-->
```text
11246.0 4.4e-09
```

A shop order exceeds a Social order in 71.5% of the pairs compared ($U/(n_1n_2)=11{,}246/(114\times138)=0.715$; $p\approx4\times10^{-9}$). The conclusion is the same as with Welch's test, with a more intuitive interpretation.

### 3.7.3 Other rank tests

| Situation | Parametric test | Nonparametric counterpart |
|---|---|---|
| 2 independent groups | Welch | **Mann-Whitney** (`mannwhitneyu`) |
| 2 paired series | paired Student | **Wilcoxon** signed-rank (`wilcoxon`) |
| $k>2$ groups | ANOVA (`f_oneway`) | **Kruskal-Wallis** (`kruskal`) |
| Correlation | Pearson | **Spearman** / **Kendall** (`spearmanr`, `kendalltau`) |

```python hide
# Wilcoxon: the 8 parcels before/after from 3.4.3
before = np.array([5, 4, 6, 7, 5, 6, 8, 5])
after = np.array([4, 4, 5, 6, 5, 5, 6, 4])
print("paired Wilcoxon:", round(stats.wilcoxon(before, after).pvalue, 4))

# Kruskal-Wallis: the three channels together
groups = [df.loc[df["channel"] == c, "amount"] for c in ["Social", "Website", "Shop"]]
print("ANOVA          : p =", f"{stats.f_oneway(*groups).pvalue:.1e}")
print("Kruskal-Wallis : p =", f"{stats.kruskal(*groups).pvalue:.1e}")

# Correlation between delivery time and satisfaction (an ordinal variable)
print("Pearson  :", np.round(stats.pearsonr(df["delivery_days"], df["satisfaction"]), 3))
print("Spearman :", np.round(stats.spearmanr(df["delivery_days"], df["satisfaction"]), 3))
print("Kendall  :", np.round(stats.kendalltau(df["delivery_days"], df["satisfaction"]), 3))
```
<!--output-->
```text
paired Wilcoxon: 0.0312
ANOVA          : p = 3.4e-07
Kruskal-Wallis : p = 9.4e-09
Pearson  : [-0.532  0.   ]
Spearman : [-0.511  0.   ]
Kendall  : [-0.437  0.   ]
```

On our 400 orders, these tests give: Wilcoxon on the 8 parcels of 3.4.3, $p=0.031$; ANOVA on the three channels, $p=3.4\times10^{-7}$, and Kruskal-Wallis, $p=9.4\times10^{-9}$; correlation between delivery time and satisfaction: Pearson $-0.532$, Spearman $-0.511$, Kendall $-0.437$ (p-values that round to 0). For satisfaction (a rating from 1 to 5, hence **ordinal**), Spearman and Kendall are more appropriate than Pearson. In all three cases, the link between delivery time and satisfaction is highly significant.

> ✅ **When should you go nonparametric?** Ordinal data; small samples ($n<20$) that do not look normal; extreme values you do not want to delete. If the data really are normal, Student's test is slightly more powerful (by around 5%): nonparametric methods are a **cheap insurance policy**.

### 3.7.4 Permutation tests: the simplest idea in statistics

> 💡 **Intuition.** $H_0$ says: "the channel has no effect on the amount". If that is true, the "shop" or "Social" label stuck on an order is **arbitrary**: we could have swapped it with any other. So let us **shuffle** the labels at random, recompute the difference of the means, and start again thousands of times. This gives us the **distribution of the difference when $H_0$ is true**, with no assumption about the distribution of the data. The p-value is the frequency of shuffles that give a difference at least as large as the one observed.

```python hide
rng = np.random.default_rng(12)
values = np.concatenate([shop.to_numpy(), social.to_numpy()])
n_shop = len(shop)
diff_obs = shop.mean() - social.mean()

n_perm = 20_000
diffs = np.empty(n_perm)
for k in range(n_perm):
    shuffled = rng.permutation(values)
    diffs[k] = shuffled[:n_shop].mean() - shuffled[n_shop:].mean()

p_perm = (np.sum(np.abs(diffs) >= abs(diff_obs)) + 1) / (n_perm + 1)
print("observed difference: $" + str(round(diff_obs, 2)))
print("largest difference among the 20,000 shuffles: $" + str(round(np.abs(diffs).max(), 2)))
print("permutation p-value:", p_perm)
```
<!--output-->
```text
observed difference: $25.8
largest difference among the 20,000 shuffles: $20.58
permutation p-value: 4.999750012499375e-05
```

On our data, with 20,000 shuffles, not one reaches the observed difference of \$25.8: the largest difference obtained by chance is much smaller. We therefore bound the p-value above by $1/20{,}001\approx5\times10^{-5}$ (the "+1" avoids declaring p = 0). Now let us do the same on the small experiment with 6 + 6 orders, where we can even list all the possible permutations: there are 924 of them, and the exact p-value is 0.0173.

```python hide
from itertools import combinations
everything = np.concatenate([ga, gb])
obs = everything[:6].mean() - everything[6:].mean()
n_more_extreme, total = 0, 0
for idx in combinations(range(12), 6):                 # the 924 ways of choosing 6 orders out of 12
    mask = np.zeros(12, dtype=bool)
    mask[list(idx)] = True
    d = everything[mask].mean() - everything[~mask].mean()
    n_more_extreme += abs(d) >= abs(obs) - 1e-12
    total += 1
print("number of permutations:", total)
print("exact permutation p-value:", round(n_more_extreme / total, 4))
```
<!--output-->
```text
number of permutations: 924
exact permutation p-value: 0.0173
```

There are $\binom{12}{6}=924$ ways of splitting the 12 values into two groups (a nod to 1.6!); the p-value is the proportion of these 924 splits whose gap between means is at least as large as the one observed. The test is **exact** and needs no assumption. It is very flexible: you can apply it to **any statistic** (median, ratio, correlation), like the bootstrap.

### 3.7.5 Testing for normality

How do you know whether the normality assumption of Student's test is reasonable? Two tools.

**The quantile-quantile plot (QQ plot)**: compare the quantiles of the data with those of a normal distribution; if the points follow the line, the data are normal. **The Shapiro-Wilk test**: $H_0$ = "the data are normal". On our amounts, it clearly rejects normality ($p=3\times10^{-18}$); on their logarithm, it does not reject ($p=0.846$, and the Kolmogorov-Smirnov test gives $p=0.879$, a slightly optimistic value because the mean and standard deviation were estimated from the same data).

```python hide
print("Shapiro-Wilk on the amount       : p =", f"{stats.shapiro(df['amount']).pvalue:.1e}")
print("Shapiro-Wilk on log(amount)      : p =", round(stats.shapiro(np.log(df["amount"])).pvalue, 3))
z = stats.zscore(np.log(df["amount"]))
print("Kolmogorov-Smirnov (log, normal) : p =", round(stats.kstest(z, "norm").pvalue, 3))
```
<!--output-->
```text
Shapiro-Wilk on the amount       : p = 3.0e-18
Shapiro-Wilk on log(amount)      : p = 0.846
Kolmogorov-Smirnov (log, normal) : p = 0.879
```

The raw amount is **clearly not normal** ($p\approx10^{-18}$), whereas its logarithm is perfectly compatible with normality (no rejection: $p\approx0.85$), which confirms the **log-normal** structure seen in 3.1.5. The **Kolmogorov-Smirnov test** compares the observed cumulative distribution function with that of a given distribution (or two samples with each other).

> ⚠️ **Pitfall: testing for normality is not always useful.** With a lot of data, these tests reject normality for tiny deviations of no consequence; with little data, they detect nothing. Rely above all on **charts** and on the **CLT**: the normality of the **mean** (which is what matters for Student) is guaranteed as soon as $n$ is large, even if the data are not normal.

> ✅ **Key takeaways (nonparametric).**
>
> - Working on **ranks** makes a method robust to extreme values and applicable to ordinal data.
> - **Mann-Whitney** (2 groups), **Wilcoxon** (paired), **Kruskal-Wallis** ($k$ groups), **Spearman/Kendall** (correlation).
> - **Permutation test**: shuffle the labels to build the distribution of the statistic under $H_0$; valid for any statistic.
> - **Shapiro-Wilk** and **Kolmogorov-Smirnov** test a distribution, but prefer charts and the CLT.
>
> 📒 **Practice.** Workbook, chapter 3: application 3.7, exercise 3.12.
