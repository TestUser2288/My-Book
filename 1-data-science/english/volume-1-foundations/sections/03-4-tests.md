## 3.4 Hypothesis tests

> 💡 **Intuition: the courtroom.** A hypothesis test works like a trial. We start from the **presumption of innocence** (the hypothesis that "nothing is going on", called $H_0$). We examine the **evidence** (the data). If the evidence is **very unlikely** in a world where the accused is innocent, we **convict** (we reject $H_0$). Otherwise, we **acquit**: that does not prove innocence, it only means that the evidence is not sufficient.

### 3.4.1 Vocabulary and method

- **Null hypothesis $H_0$**: the reference state, "no effect, no difference". For example: "the average order value is \$55".
- **Alternative hypothesis $H_1$**: what we are trying to show. "The average order value is different from \$55" (a **two-sided** test), or "greater than \$55" (a **one-sided** test).
- **Test statistic** $T$: a number computed on the sample that measures the gap between the data and what $H_0$ predicts.
- **Significance level $\alpha$** (often 5%): the risk we accept of being wrong by rejecting $H_0$ when it is true.
- **p-value**: the probability, **if $H_0$ is true**, of getting a result **at least as extreme** as the one observed. Small p-value = the data are surprising under $H_0$.

**The two possible errors.**

| | $H_0$ is true | $H_0$ is false |
|---|---|---|
| **We reject $H_0$** | ❌ **Type I error** (false positive), probability $\alpha$ | ✅ right decision (probability $1-\beta$ = **power**) |
| **We do not reject $H_0$** | ✅ right decision | ❌ **Type II error** (false negative), probability $\beta$ |

We **fix** $\alpha$ in advance, and we try to keep $\beta$ small (this is the question of power, 3.5).

**The recipe in 5 steps**, valid for every test in this chapter:

1. State $H_0$ and $H_1$.
2. Choose $\alpha$ (before looking at the data!).
3. Compute the test statistic.
4. Compute the p-value (or compare with the critical value).
5. Conclude: if $p<\alpha$, **reject** $H_0$; otherwise, **do not reject** it (and never "accept" it).

### 3.4.2 Student's t-test on a mean

> 💡 **The owner's question.** Her target for the average order value was \$55. Do the 400 orders confirm that the average order value **differs** from \$55?

1. $H_0:\mu=55$; $H_1:\mu\neq55$.
2. $\alpha=0.05$.
3. Test statistic (the same construction as in 3.3.3, centered on the value under $H_0$):

$$t=\frac{\bar x-\mu_0}{s/\sqrt n}=\frac{60.25-55}{38.02/\sqrt{400}}=\frac{5.25}{1.90}\approx2.76.$$

Under $H_0$, $t$ follows a Student's t distribution with $n-1=399$ degrees of freedom.

4. The p-value is the probability that such a distribution gives a value **at least as far from 0** as 2.76, on either side: $p=2\,P(T_{399}>2.76)$.

```python hide
import numpy as np
import pandas as pd
from scipy import stats

m = df["amount"]
mu0 = 55
n = len(m)
t_obs = (m.mean() - mu0) / (m.std(ddof=1) / np.sqrt(n))
p_val = 2 * stats.t.sf(abs(t_obs), df=n - 1)
print("observed t:", round(t_obs, 3))
print("p-value   :", round(p_val, 4))
print("critical value at 5%:", round(stats.t.ppf(0.975, n - 1), 3))
res = stats.ttest_1samp(m, popmean=mu0)           # the ready-made function
print("scipy     : t =", round(res.statistic, 3), "  p =", round(res.pvalue, 4))
```
<!--output-->
```text
observed t: 2.76
p-value   : 0.0061
critical value at 5%: 1.966
scipy     : t = 2.76   p = 0.0061
```

The calculation (`scipy.stats.ttest_1samp` does it in one line) gives $t=2.76$ and $p=0.0061$, the two-sided critical value at 5% being 1.966.

5. **Conclusion.** $p=0.006<0.05$: we reject $H_0$. The average order value is significantly higher than \$55 (it is in fact 60.25; the 95% CI in 3.3.3 was [56.5, 64.0], which does not include 55: **a two-sided test at 5% and a 95% CI say the same thing**).

![Test statistic under H₀. Left: the observed value (2.76) falls in the rejection region (orange tails, 5% in total). Right: a value of 1.10 would fall in the non-rejection region.](figures/ch03-test-rejection.png)

> ⚠️ **"Not rejecting" is not "accepting".** If $p$ had been 0.30, we would have said "the data do not allow us to conclude that $\mu\neq55$", not "$\mu=55$". Absence of evidence is not evidence of absence. (A small sample can fail to detect a large effect: this is the problem of power.)

### 3.4.3 Comparing two groups: Welch's test

> 💡 **The owner's question.** Do customers in the **shop** spend more than those from the **Social** channel? The observed means are 74.8 and 49.0 dollars, a gap of \$25.8. Is this gap credible or due to chance?

We test $H_0:\mu_{\text{shop}}=\mu_{\text{social}}$ against $H_1:\mu_{\text{shop}}\neq\mu_{\text{social}}$. We compare the difference of the means with its standard error. Since the two samples are independent, the variances **add up** (2.3.3):

$$t=\frac{\bar x_{\text{shop}}-\bar x_{\text{social}}}{\sqrt{\dfrac{s_{\text{shop}}^2}{n_{\text{shop}}}+\dfrac{s_{\text{social}}^2}{n_{\text{social}}}}}.$$

This is **Welch's test**, which does not require the two groups to have the same variance (it is the version to use by default; the older Student's test with equal variances is less safe). Here, the difference of the means is \$25.8 and its standard error \$4.64, hence $t=25.8/4.64\approx5.565$. In practice, a single `scipy` instruction does the calculation:

```python hide
shop = df.loc[df["channel"] == "Shop", "amount"]
social = df.loc[df["channel"] == "Social", "amount"]

diff = shop.mean() - social.mean()
se_diff = np.sqrt(shop.var(ddof=1) / len(shop) + social.var(ddof=1) / len(social))
print("difference of the means: $" + str(round(diff, 2)))
print("standard error of the difference:", round(se_diff, 2))
print("t by hand:", round(diff / se_diff, 3))

res = stats.ttest_ind(shop, social, equal_var=False)         # equal_var=False -> Welch's test
print("scipy (Welch): t =", round(res.statistic, 3), "  p =", res.pvalue, "  dof =", round(res.df, 1))
```
<!--output-->
```text
difference of the means: $25.8
standard error of the difference: 4.64
t by hand: 5.565
scipy (Welch): t = 5.565   p = 8.016365853327231e-08   dof = 208.4
```

```python
shop = df.loc[df["channel"] == "Shop", "amount"]
social = df.loc[df["channel"] == "Social", "amount"]
res = stats.ttest_ind(shop, social, equal_var=False)     # equal_var=False: Welch's test
print(round(res.statistic, 3), f"{res.pvalue:.1e}", round(res.df, 1))
```
<!--output-->
```text
5.565 8.0e-08 208.4
```

The statistic is $t\approx5.56$ and the p-value is of the order of $10^{-7}$: if the two channels had the same average spending, observing such a large gap would be **almost impossible**. We reject $H_0$.

**A test does not say "by how much".** A tiny p-value says that the effect is *real*, not that it is *large*. A test should always come with a **confidence interval of the difference** and an **effect size**. Here, the 95% CI of the difference is $[16.7,\,34.9]$ dollars and Cohen's $d$ (the gap divided by the pooled standard deviation) is 0.72.

```python hide
t_c = stats.t.ppf(0.975, res.df)
print(f"95% CI of the difference: [{diff - t_c * se_diff:.1f}, {diff + t_c * se_diff:.1f}] dollars")

s_pooled = np.sqrt(((len(shop) - 1) * shop.var(ddof=1) + (len(social) - 1) * social.var(ddof=1))
                   / (len(shop) + len(social) - 2))
print("Cohen's d:", round(diff / s_pooled, 2))
```
<!--output-->
```text
95% CI of the difference: [16.7, 34.9] dollars
Cohen's d: 0.72
```

A shop customer spends on average between 17 and 35 dollars more (95% CI). **Cohen's d** (the difference in number of standard deviations) is about 0.7: a "medium to large" effect by the usual conventions (0.2 small, 0.5 medium, 0.8 large).

> 🧪 **What about the skewed distribution?** Student's test assumes means that are roughly normal (which the CLT guarantees for groups of more than a hundred or so observations); it remains correct here. For small, very skewed groups, we test $\log(\text{amount})$ instead, or use a nonparametric test (➕ 3.7). On the logarithmic scale, Welch's test gives $t=6.46$ ($p\approx5\times10^{-10}$): the conclusion holds.

```python hide
res_log = stats.ttest_ind(np.log(shop), np.log(social), equal_var=False)
print("test on log(amount)   : t =", round(res_log.statistic, 2), "  p =", res_log.pvalue)
res_ws = stats.ttest_ind(df.loc[df["channel"] == "Website", "amount"], social, equal_var=False)
print("Website versus Social : t =", round(res_ws.statistic, 2), "  p =", round(res_ws.pvalue, 4))
```
<!--output-->
```text
test on log(amount)   : t = 6.46   p = 5.400582683884821e-10
Website versus Social : t = 2.55   p = 0.0113
```

The conclusion is the same. For Website versus Social, $p\approx0.011$: the gap (\$10.5) is also significant at the 5% level, but far less strongly.

**The paired test.** When the two series concern **the same individuals** (before/after), we are not comparing two independent groups: we compute the **difference for each individual** and test whether its mean is zero. Example: 8 parcels whose delivery time was measured before (5, 4, 6, 7, 5, 6, 8, 5 days) and after (4, 4, 5, 6, 5, 5, 6, 4 days) a change of carrier. The differences are 1, 0, 1, 1, 0, 1, 2, 1 (mean 0.875) and the paired test gives $t=3.86$, $p=0.0062$.

```python hide
before = np.array([5, 4, 6, 7, 5, 6, 8, 5])
after = np.array([4, 4, 5, 6, 5, 5, 6, 4])
d = before - after
print("differences:", d, "  mean:", d.mean())
res = stats.ttest_rel(before, after)
print("paired test: t =", round(res.statistic, 2), "  p =", round(res.pvalue, 4))
print("(ttest_1samp on the differences gives the same thing:", round(stats.ttest_1samp(d, 0).pvalue, 4), ")")
```
<!--output-->
```text
differences: [1 0 1 1 0 1 2 1]   mean: 0.875
paired test: t = 3.86   p = 0.0062
(ttest_1samp on the differences gives the same thing: 0.0062 )
```

The new carrier saves 0.875 days on average ($p\approx0.006$). Ignoring the pairing (as if the groups were independent) would give a much less sensitive test, because we would waste the information that each parcel is compared with itself: here the unpaired test would give $p=0.128$, not significant, instead of 0.006.

```python hide
print("(wrongly, unpaired test: p =", round(stats.ttest_ind(before, after).pvalue, 3), ")")
```
<!--output-->
```text
(wrongly, unpaired test: p = 0.128 )
```

### 3.4.4 Test on a proportion

> 💡 **The owner's question.** Historically, the conversion rate was 18%. Out of the last 1,000 visits, 205 led to a purchase (20.5%). Is there a real improvement?

$H_0:p=0.18$ against $H_1:p\neq0.18$. Under $H_0$, the standard error is $\sqrt{p_0(1-p_0)/n}$ (we use the value from $H_0$, not the estimate) and the statistic is

$$z=\frac{\hat p-p_0}{\sqrt{p_0(1-p_0)/n}}=\frac{0.205-0.18}{\sqrt{0.18\times0.82/1000}}=\frac{0.025}{0.01215}\approx2.06.$$

We compare it with the normal distribution (CLT). There is also an **exact** test based on the binomial distribution, with no approximation. The calculation gives $z=2.058$ and $p=0.0396$ with the normal approximation, $p=0.0436$ with the exact test.

```python hide
k, n_v, p0 = 205, 1000, 0.18
z = (k / n_v - p0) / np.sqrt(p0 * (1 - p0) / n_v)
print("z =", round(z, 3), "  p-value (normal approx.) =", round(2 * stats.norm.sf(abs(z)), 4))
print("exact binomial test: p-value =", round(stats.binomtest(k, n_v, p0).pvalue, 4))
```
<!--output-->
```text
z = 2.058   p-value (normal approx.) = 0.0396
exact binomial test: p-value = 0.0436
```

The two p-values (0.040 and 0.044) are **just below** 0.05. We reject $H_0$, but only just: this is **moderate** evidence, not overwhelming. A Wilson interval for $p$, [18.1%, 23.1%], narrowly excludes 18%. An honest reading: "there are signs of improvement, to be confirmed with more data".

### 3.4.5 The A/B test: comparing two proportions

This is the most widely used test in web and marketing practice. The owner tries two versions of her product page. Version A (1,000 visitors) brings 120 purchases (12%), version B (1,000 visitors) brings 150 purchases (15%). Is B better?

$H_0:p_A=p_B$. Under $H_0$, the two groups have the same rate, estimated by **pooling** the data: $\hat p=\frac{120+150}{2000}=0.135$. The standard error of the difference is $\sqrt{\hat p(1-\hat p)\bigl(\frac1{n_A}+\frac1{n_B}\bigr)}$ and

$$z=\frac{\hat p_B-\hat p_A}{\sqrt{\hat p(1-\hat p)\bigl(\frac1{n_A}+\frac1{n_B}\bigr)}}=\frac{0.03}{0.01528}\approx1.96,\qquad p=0.0496.$$

The confidence interval of the difference, computed with the unpooled standard error, is $[0.0001,\,0.0599]$.

```python hide
kA, nA, kB, nB = 120, 1000, 150, 1000
p_pool = (kA + kB) / (nA + nB)
se = np.sqrt(p_pool * (1 - p_pool) * (1 / nA + 1 / nB))
z = (kB / nB - kA / nA) / se
print("z =", round(z, 3), "  p-value =", round(2 * stats.norm.sf(abs(z)), 4))

# CI of the difference (unpooled standard error)
se_unpooled = np.sqrt((kA / nA) * (1 - kA / nA) / nA + (kB / nB) * (1 - kB / nB) / nB)
d = kB / nB - kA / nA
print(f"difference = {d:.3f}   95% CI = [{d - 1.96 * se_unpooled:.4f}, {d + 1.96 * se_unpooled:.4f}]")
```
<!--output-->
```text
z = 1.963   p-value = 0.0496
difference = 0.030   95% CI = [0.0001, 0.0599]
```

$p\approx0.0496$: **only just** under the 5% threshold, and the interval of the difference ([0.0, 6 points]) brushes against zero. The conclusion "B is better" is **fragile**. This very common case shows why the 0.05 threshold is not a magic border: 0.0496 and 0.0504 are not two different worlds (we come back to this in 3.5).

### 3.4.6 The chi-squared test: are two categorical variables linked?

> 💡 **The owner's question.** Does the proportion of **satisfied** customers (rating ≥ 4) depend on the sales channel?

We arrange the data in a **contingency table** (counts by channel and by satisfaction):

```python hide
df["satisfied"] = df["satisfaction"] >= 4
table = pd.crosstab(df["channel"], df["satisfied"])
print(table)
print()
print(pd.crosstab(df["channel"], df["satisfied"], normalize="index").round(3))
```
<!--output-->
```text
satisfied  False  True 
channel                
Shop           5    109
Social        51     87
Website       45    103

satisfied  False  True 
channel                
Shop       0.044  0.956
Social     0.370  0.630
Website    0.304  0.696
```

```python
df["satisfied"] = df["satisfaction"] >= 4
table = pd.crosstab(df["channel"], df["satisfied"])
print(table)
```
<!--output-->
```text
satisfied  False  True 
channel                
Shop           5    109
Social        51     87
Website       45    103
```

$H_0$: channel and satisfaction are **independent**. If that were true, the proportion of satisfied customers would be the same in every channel (and equal to the overall proportion). For each cell, we then compute the **expected count under $H_0$**:

$$E_{ij}=\frac{(\text{total of row }i)\times(\text{total of column }j)}{\text{grand total}}.$$

The chi-squared statistic measures the gap between observed ($O_{ij}$) and expected counts:

$$\chi^2=\sum_{i,j}\frac{(O_{ij}-E_{ij})^2}{E_{ij}}.$$

Under $H_0$, it follows a chi-squared distribution with $(\text{rows}-1)(\text{columns}-1)$ degrees of freedom. The larger the gaps, the larger $\chi^2$.

```python hide
from scipy.stats import chi2_contingency
chi2, p, dof, expected = chi2_contingency(table)
print("expected counts under H0:")
print(pd.DataFrame(expected, index=table.index, columns=table.columns).round(1))
print(f"\nchi-squared = {chi2:.2f}   dof = {dof}   p-value = {p:.2e}")

n_tot = table.values.sum()
cramer_v = np.sqrt(chi2 / (n_tot * (min(table.shape) - 1)))
print("Cramér's V:", round(cramer_v, 2))
```
<!--output-->
```text
expected counts under H0:
satisfied  False  True 
channel                
Shop        28.8   85.2
Social      34.8  103.2
Website     37.4  110.6

chi-squared = 38.40   dof = 2   p-value = 4.60e-09
Cramér's V: 0.31
```

```python
from scipy.stats import chi2_contingency

chi2, p, dof, expected = chi2_contingency(table)
print(round(chi2, 2), dof, f"{p:.1e}")
```
<!--output-->
```text
38.4 2 4.6e-09
```

The proportions of satisfied customers are 95.6% in the shop, 63.0% on Social and 69.6% on the website. In the shop, there are **109 satisfied customers out of 114** (96%), whereas we would expect about 85 if the channel had no effect (24 more than expected); on Social, only 63% (87 out of 138). The statistic is $\chi^2\approx38$ for 2 degrees of freedom: $p\approx5\times10^{-9}$. We reject independence. **Cramér's V** (0 = independence, 1 = perfect link) is 0.31: a link of medium strength. (Careful: the shop has no delivery time, which probably explains much of the gap; association is not causation.)

> ⚠️ **Condition of validity.** The chi-squared approximation is reliable if **all the expected counts are at least 5**. Otherwise, use Fisher's exact test (`scipy.stats.fisher_exact` for a 2×2 table).

### 3.4.7 How do you choose your test?

| Question | Data | Test |
|---|---|---|
| Is the mean equal to $\mu_0$? | 1 quantitative variable | one-sample Student |
| Do two independent groups have the same mean? | quantitative × 2 groups | **Welch** |
| Before/after on the same individuals? | paired quantitative | paired Student |
| More than 2 groups? | quantitative × $k$ groups | ANOVA (`f_oneway`) or Kruskal-Wallis (➕ 3.7) |
| Is the proportion equal to $p_0$? | 1 binary variable | z (or exact binomial) |
| Are two proportions equal? (A/B) | binary × 2 groups | two-proportion z, or chi-squared |
| Are two categorical variables linked? | categorical × categorical | **chi-squared** (or Fisher) |
| Are two quantitative variables linked? | quantitative × quantitative | correlation test (`pearsonr`, `spearmanr`) |

> ✅ **Key takeaways (hypothesis tests).**
>
> - Set $H_0$ ("nothing is going on"), $H_1$, $\alpha$; compute a test statistic and its **p-value**; reject if $p<\alpha$.
> - Two errors: **type I** (false positive, probability $\alpha$) and **type II** (false negative, probability $\beta$). Power $=1-\beta$.
> - "Not rejecting" ≠ "accepting". A small p-value says that the effect is *real*, not that it is *large*: always give the **CI** of the effect and an **effect size**.
> - Student (one mean), **Welch** (two means), paired, z (proportions), **chi-squared** (two categorical variables).
> - A two-sided test at 5% amounts to checking whether 0 (or the value under $H_0$) is in the 95% CI.
>
> 📒 **Practice.** Workbook, chapter 3: application 3.4, exercises 3.6 to 3.8.
