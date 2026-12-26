## 8.2 Analysis of variance (ANOVA)

> 💡 **Intuition.** To compare two groups, we used Student's t-test. To compare **four**, we could run all six pairwise tests, but that multiplies the risk of a false alarm (volume I, section 3.5.5). ANOVA asks a single overall question: **"do the group means differ more than chance alone would make them?"** And it answers by comparing **two sources of variability**: the variability **between** the groups (the treatment effect, if there is one) and the variability **within** the groups (the noise). If the first clearly exceeds the second, the groups are not interchangeable.

### 8.2.1 The problem: four window display layouts

The owner tested four window display layouts ("Classic", "Color", "Theme", "Top product"). Over 48 days of opening, the layout of each day was drawn at random (12 days per layout) and the day's sales were recorded. The experimental units are the days, as discussed in 8.1. Here are the mean sales per layout:

```python hide
import numpy as np
import pandas as pd
from scipy import stats

df = pd.read_csv("data/ch08-displays.csv")
print(df.head(6).to_string(index=False))
summary = df.groupby("layout")["sales"].agg(n="count", mean="mean", std_dev="std").round(1)
```
<!--output-->
```text
 day      layout  sales
   1       Color  226.7
   2 Top product  249.3
   3       Theme  259.0
   4 Top product  272.2
   5       Theme  269.0
   6       Theme  243.2
```

```python hide-code
print(summary.sort_values("mean").to_string())
print("\ngrand mean:", round(df["sales"].mean(), 1))
```
<!--output-->
```text
              n   mean  std_dev
layout                         
Classic      12  196.2     38.1
Top product  12  215.4     28.3
Color        12  224.6     40.7
Theme        12  237.0     25.5

grand mean: 218.3
```

The means differ, but the standard deviations are of the same order as these differences: it is hard to judge by eye. Let us draw the data **before** computing anything at all (volume I, section 3.1).

```python hide
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, AQUA, VIOLET, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#e34948"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e1e0d9", "grid.linewidth": 0.6, "figure.facecolor": "#fcfcfb",
                     "axes.facecolor": "#fcfcfb", "savefig.facecolor": "#fcfcfb", "legend.frameon": False})

order = list(summary.sort_values("mean").index)
rng = np.random.default_rng(1)
fig, ax = plt.subplots(figsize=(7, 4))
for i, a in enumerate(order):
    y = df.loc[df["layout"] == a, "sales"]
    ax.scatter(i + rng.uniform(-0.12, 0.12, len(y)), y, s=22, color=BLUE, alpha=0.6, zorder=3)
    ax.hlines(y.mean(), i - 0.3, i + 0.3, color=ORANGE, lw=3, zorder=4)
ax.axhline(df["sales"].mean(), color="#898781", ls="--", lw=1)
ax.text(len(order) - 0.5, df["sales"].mean() + 3, "grand mean", ha="right", color="#52514e", fontsize=8)
ax.set_xticks(range(len(order)))
ax.set_xticklabels(order)
ax.set_ylabel("day's sales ($)")
ax.set_title("Sales by layout (one point = one day, orange line = mean)")
plt.savefig("figures/ch08-displays.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Daily sales by window display layout: each point is one day, the orange line is the group mean, the dashed line the grand mean.](figures/ch08-displays.png)

The clouds overlap a lot, but they are ordered: "Classic" is at the bottom, "Theme" at the top. Is the difference real, or due to the luck of how the days were allocated?

### 8.2.2 Decomposing the variability: an example with nine numbers

Let us start with a tiny example. Three layouts, three days each:

| | day 1 | day 2 | day 3 | mean |
|---|---|---|---|---|
| Classic | 190 | 200 | 210 | 200 |
| Color | 205 | 215 | 225 | 215 |
| Theme | 230 | 240 | 250 | 240 |

The mean of the nine values is $\bar y=(200+215+240)/3\approx 218.33$. There are two kinds of deviations:

- the deviation **between** groups: each group mean deviates from the grand mean ($-18.33$, $-3.33$, $+21.67$);
- the deviation **within** each group: each value deviates from the mean of *its own* group ($-10$, $0$, $+10$, in all three groups).

We measure each kind of deviation by a **sum of squares** (see volume I, section 3.1.4 for the variance):

$$SS_{\text{between}}=3\left[(-18.33)^2+(-3.33)^2+(21.67)^2\right]=2450,\qquad SS_{\text{within}}=3\times(100+0+100)=600.$$

And the **total** variability of the nine values, $\sum(y-\bar y)^2$, is $3050=2450+600$. This is no coincidence. With the degrees of freedom introduced in 8.2.3, the mean squares are $MS_B=2450/2=1225$ and $MS_W=600/6=100$, hence $F=12.25$ ($p=0.0076$).

```python hide
y = np.array([[190, 200, 210], [205, 215, 225], [230, 240, 250]], dtype=float)   # one row per group
k, n = y.shape
grand_mean, group_means = y.mean(), y.mean(axis=1)

SS_between = n * ((group_means - grand_mean) ** 2).sum()
SS_within = ((y - group_means[:, None]) ** 2).sum()
SS_total = ((y - grand_mean) ** 2).sum()
print(f"SS between = {SS_between:.0f}, SS within = {SS_within:.0f}, sum = {SS_between + SS_within:.0f}, SS total = {SS_total:.0f}")

MS_between, MS_within = SS_between / (k - 1), SS_within / (k * n - k)
F = MS_between / MS_within
print(f"F = ({SS_between:.0f}/{k - 1}) / ({SS_within:.0f}/{k * n - k}) = {MS_between:.0f} / {MS_within:.0f} = {F:.2f}")
print(f"p-value = {stats.f.sf(F, k - 1, k * n - k):.4f}   (scipy f_oneway: {stats.f_oneway(*y).pvalue:.4f})")
```
<!--output-->
```text
SS between = 2450, SS within = 600, sum = 3050, SS total = 3050
F = (2450/2) / (600/6) = 1225 / 100 = 12.25
p-value = 0.0076   (scipy f_oneway: 0.0076)
```

> 📐 **Theorem (decomposition of the variance).** Let $y_{ij}$ be the $j$-th observation of group $i$ ($i=1,\dots,k$; $j=1,\dots,n_i$), $N=\sum n_i$, $\bar y_i$ the group mean and $\bar y$ the grand mean. Then
> $$\underbrace{\sum_{i,j}(y_{ij}-\bar y)^2}_{SS_T}=\underbrace{\sum_i n_i(\bar y_i-\bar y)^2}_{SS_B\ (\text{between})}+\underbrace{\sum_{i,j}(y_{ij}-\bar y_i)^2}_{SS_W\ (\text{within})}.$$
> *Proof.* Write $y_{ij}-\bar y=(y_{ij}-\bar y_i)+(\bar y_i-\bar y)$ and expand the square:
> $$\sum_{i,j}(y_{ij}-\bar y)^2=\sum_{i,j}(y_{ij}-\bar y_i)^2+\sum_{i,j}(\bar y_i-\bar y)^2+2\sum_{i}(\bar y_i-\bar y)\underbrace{\sum_{j}(y_{ij}-\bar y_i)}_{=\,0}.$$
> The cross term vanishes, because the deviations of a group from its own mean sum to zero. And $\sum_{i,j}(\bar y_i-\bar y)^2=\sum_i n_i(\bar y_i-\bar y)^2$ since the term does not depend on $j$. $\square$

The decomposition is exact, whatever the data: there is nothing statistical about it. Its **interpretation** is what is statistical. To turn it into a test, we need a model.

### 8.2.3 The model and the F test

The **one-factor model** assumes that

$$y_{ij}=\mu+\tau_i+\varepsilon_{ij},\qquad \varepsilon_{ij}\ \text{independent},\ \varepsilon_{ij}\sim\mathcal N(0,\sigma^2),\qquad \sum_i n_i\tau_i=0.$$

$\mu$ is the grand mean, $\tau_i$ the **effect** of level $i$ (how far its true mean is from $\mu$) and $\varepsilon_{ij}$ the noise. The null hypothesis "all the layouts are equally good" is written $H_0:\tau_1=\dots=\tau_k=0$.

We now compare the sums of squares **divided by their degrees of freedom**: $MS_B=SS_B/(k-1)$ and $MS_W=SS_W/(N-k)$ (the *mean squares*). Why these divisors?

> 📐 **What the mean squares are worth.**
> 1. **$MS_W$ always estimates $\sigma^2$**, effect or no effect. Indeed, in group $i$, $\sum_j(y_{ij}-\bar y_i)^2/\sigma^2\sim\chi^2_{n_i-1}$ (a classic result for Gaussian observations, which we accept without proof; we met the chi-squared distribution in volume I, section 3.4.6, in a different role); since the $k$ groups are independent, the sum $SS_W/\sigma^2$ follows a $\chi^2_{N-k}$ distribution, with expected value $N-k$. So $\mathbb E[MS_W]=\sigma^2$.
> 2. **$MS_B$ estimates $\sigma^2$ plus a term due to the effects**: a direct calculation gives
> $$\mathbb E[MS_B]=\sigma^2+\frac{\sum_i n_i\tau_i^2}{k-1}.$$
> Under $H_0$ (all the $\tau_i=0$), $\mathbb E[MS_B]=\sigma^2$ as well; otherwise $MS_B$ tends to be larger.
> 3. Under $H_0$, $SS_B/\sigma^2\sim\chi^2_{k-1}$ and **$SS_B$ is independent of $SS_W$** (Cochran's theorem: decomposing into orthogonal sums of squares gives independent $\chi^2$ variables).
>
> The ratio of two independent $\chi^2$ variables, each divided by its degrees of freedom, follows an **F distribution** (Fisher's distribution):
> $$F=\frac{MS_B}{MS_W}\ \underset{H_0}{\sim}\ \mathcal F(k-1,\;N-k).$$
> Under $H_0$, $F$ is around 1; if the effects exist, $F$ is pulled upward. We therefore reject $H_0$ when $F$ is **large** (a one-sided test, on the right).

Let us apply this to the owner's data. The hand calculation gives $SS_B=10{,}595$, $SS_W=50{,}168$ (total $60{,}763$), $MS_B=3{,}532$ and $MS_W=1{,}140$, so $F=3.10$ with 3 and 44 degrees of freedom, that is $p=0.036$. The `statsmodels` library gives the same analysis of variance table:

```python hide
from statsmodels.formula.api import ols
from statsmodels.stats.anova import anova_lm

k, N = df["layout"].nunique(), len(df)
g = df.groupby("layout")["sales"]
grand_mean = df["sales"].mean()
SSB = (g.size() * (g.mean() - grand_mean) ** 2).sum()
SSW = ((df["sales"] - g.transform("mean")) ** 2).sum()
SST = ((df["sales"] - grand_mean) ** 2).sum()
MSB, MSW = SSB / (k - 1), SSW / (N - k)
F = MSB / MSW
print(f"SSB = {SSB:.0f}  SSW = {SSW:.0f}  SST = {SST:.0f}  (SSB + SSW = {SSB + SSW:.0f})")
print(f"MSB = {MSB:.0f}  MSW = {MSW:.0f}  F = {F:.3f}  p = {stats.f.sf(F, k - 1, N - k):.4f}  (df: {k - 1} and {N - k})")
print()
model = ols("sales ~ C(layout)", data=df).fit()
print(anova_lm(model).round(3).to_string())
print("\nscipy f_oneway:", stats.f_oneway(*[x.to_numpy() for _, x in g]))
```
<!--output-->
```text
SSB = 10595  SSW = 50168  SST = 60763  (SSB + SSW = 60763)
MSB = 3532  MSW = 1140  F = 3.097  p = 0.0363  (df: 3 and 44)

             df     sum_sq   mean_sq      F  PR(>F)
C(layout)   3.0  10595.062  3531.687  3.097   0.036
Residual   44.0  50168.171  1140.186    NaN     NaN

scipy f_oneway: F_onewayResult(statistic=np.float64(3.097466867203288), pvalue=np.float64(0.03633773429167083))
```

```python
from statsmodels.formula.api import ols
from statsmodels.stats.anova import anova_lm

model = ols("sales ~ C(layout)", data=df).fit()
print(anova_lm(model).round(3))
```
<!--output-->
```text
             df     sum_sq   mean_sq      F  PR(>F)
C(layout)   3.0  10595.062  3531.687  3.097   0.036
Residual   44.0  50168.171  1140.186    NaN     NaN
```

The three calculations (by hand, `statsmodels` and `scipy`) agree. The test rejects the hypothesis "all the layouts are equally good" at the 5% level, though the evidence is not overwhelming: $p\approx0.036$ is close to the 5% threshold. We will come back to the power of this experiment in 8.2.10.

> ⚠️ **What ANOVA does not say.** A significant $F$ says that **at least one** layout differs from the others; it does not say **which**. For that, we need *corrected* pairwise comparisons (8.2.6).

### 8.2.4 ANOVA, Student's t-test and regression are the same tool

**With two groups**, ANOVA gives back Student's t-test with equal variances: $F=t^2$, with the same p-value. Between "Classic" and "Theme": $t=3.08$, $t^2=9.48=F$, and $p=0.0055$ in both cases.

```python hide
two = df[df["layout"].isin(["Classic", "Theme"])]
t = stats.ttest_ind(two.loc[two["layout"] == "Theme", "sales"],
                    two.loc[two["layout"] == "Classic", "sales"], equal_var=True)
F2 = stats.f_oneway(*[x["sales"].to_numpy() for _, x in two.groupby("layout")])
print(f"Student: t = {t.statistic:.4f}, t² = {t.statistic ** 2:.4f}, p = {t.pvalue:.5f}")
print(f"ANOVA  : F = {F2.statistic:.4f},              p = {F2.pvalue:.5f}")
```
<!--output-->
```text
Student: t = 3.0796, t² = 9.4837, p = 0.00548
ANOVA  : F = 9.4837,              p = 0.00548
```

**With $k$ groups**, it is a **linear regression** (chapter 1) on indicator variables: we take one group as the reference and code the others as $0/1$. The intercept is then the mean of the reference group, and each coefficient is the difference in means from that group. The overall $F$ test of the regression (section 1.2) *is* the ANOVA $F$ test, and the $R^2$ of the regression is $SS_B/SS_T$. Here: $F=3.097$ ($p=0.036$) and $R^2=SS_B/SS_T=0.174$.

```python hide-code
print(model.params.round(2).to_string())
```
<!--output-->
```text
Intercept                   196.25
C(layout)[T.Color]           28.36
C(layout)[T.Theme]           40.72
C(layout)[T.Top product]     19.19
```

```python hide
print(f"overall F of the regression = {model.fvalue:.3f}, p = {model.f_pvalue:.4f}")
print(f"R² = {model.rsquared:.4f}  and  SSB/SST = {SSB / SST:.4f}")
```
<!--output-->
```text
overall F of the regression = 3.097, p = 0.0363
R² = 0.1744  and  SSB/SST = 0.1744
```

The intercept is the mean of the reference group (the first in alphabetical order, "Classic"), and the other coefficients are the differences from this group. ANOVA is therefore not a separate tool: it is a **special case of the linear model** in which the explanatory variables are categorical. This unified view will be valuable for factorial designs (8.3), where the "effects" will be coefficients, up to a factor of 2.

### 8.2.5 Checking the assumptions

The $F$ test assumes that the errors are **independent** (guaranteed by randomization and the right choice of unit, 8.1), **Gaussian** and of **equal variance** in all the groups. We check these assumptions on the **residuals** $e_{ij}=y_{ij}-\bar y_i$.

```python hide
residuals = model.resid
groups = [x["sales"].to_numpy() for _, x in df.groupby("layout")]

print("Shapiro-Wilk (normality of the residuals): p =", round(stats.shapiro(residuals).pvalue, 3))
print("Levene/Brown-Forsythe (equal variances)  : p =", round(stats.levene(*groups, center="median").pvalue, 3))
print("Bartlett (equal variances, sensitive to non-normality): p =", round(stats.bartlett(*groups).pvalue, 3))
sd = df.groupby("layout")["sales"].std()
print(f"ratio of largest to smallest standard deviation: {sd.max() / sd.min():.2f}")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 3.6))
(osm, osr), (slope, intercept, _) = stats.probplot(residuals, dist="norm")
ax1.scatter(osm, osr, s=20, color=BLUE)
ax1.plot(osm, slope * np.asarray(osm) + intercept, color=ORANGE, lw=1.5)
ax1.set_xlabel("theoretical quantiles of the normal distribution")
ax1.set_ylabel("residuals ($)")
ax1.set_title("Quantile-quantile plot")
ax2.scatter(model.fittedvalues, residuals, s=20, color=BLUE)
ax2.axhline(0, color="#898781", lw=1)
ax2.set_xlabel("fitted value = group mean ($)")
ax2.set_ylabel("residuals ($)")
ax2.set_title("Residuals against the fitted value")
plt.tight_layout()
plt.savefig("figures/ch08-anova-diagnostics.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
Shapiro-Wilk (normality of the residuals): p = 0.521
Levene/Brown-Forsythe (equal variances)  : p = 0.276
Bartlett (equal variances, sensitive to non-normality): p = 0.369
ratio of largest to smallest standard deviation: 1.60
figure saved
```

![Left: quantile-quantile plot of the ANOVA residuals, which roughly follow the line. Right: residuals against the group mean, with no visible structure and no spread that clearly changes from one group to another.](figures/ch08-anova-diagnostics.png)

The tests confirm the visual impression: Shapiro-Wilk gives $p=0.52$ for the normality of the residuals, Levene $p=0.28$ and Bartlett $p=0.37$ for equal variances, and the largest standard deviation is only 1.6 times the smallest. Nothing worrying: the quantile-quantile plot follows the line, and the spread of the residuals is comparable from group to group. If this were not the case:

- **unequal variances**: use **Welch's** ANOVA (which does not require equal variances);
- **strongly non-Gaussian residuals**: transform the response (logarithm for amounts, volume I, section 3.1.5) or use the **Kruskal-Wallis** test (volume I, section 3.7.3);
- **dependence** between units: this is a flaw in the **design**, and no correction after the fact can repair it.

```python hide
from statsmodels.stats.oneway import anova_oneway

welch = anova_oneway(groups, use_var="unequal", welch_correction=True)
print(f"Welch's ANOVA   : F = {welch.statistic:.3f}, p = {welch.pvalue:.4f}")
print(f"Kruskal-Wallis  : H = {stats.kruskal(*groups).statistic:.3f}, p = {stats.kruskal(*groups).pvalue:.4f}")
```
<!--output-->
```text
Welch's ANOVA   : F = 3.259, p = 0.0390
Kruskal-Wallis  : H = 7.009, p = 0.0716
```

The classic ANOVA and Welch's reach the same conclusion ($p=0.036$ and $p=0.039$). The Kruskal-Wallis test, which works on ranks, is a little less clear-cut ($p=0.072$): it lands just above the 5% threshold. There is no contradiction, but an **honest warning**: the evidence is **borderline**, and the conclusion "at least one layout differs" should not be presented as established beyond all doubt. This is the kind of nuance that a single p-value would make us forget.

### 8.2.6 Which groups differ? Multiple comparisons

With $k=4$ levels, there are $\binom42=6$ pairs. If we ran six tests at 5%, the probability of at least one false alarm would no longer be 5% but close to $1-0.95^6\approx26\%$ (volume I, section 3.5.5). We need a procedure that controls the **overall** risk (*familywise* error rate). Two classics:

- **Bonferroni**: reject if $p<\alpha/m$ ($m$ = number of comparisons). Simple but conservative.
- **Tukey's HSD** (*Honestly Significant Difference*), designed precisely to compare **all pairs of means**: two means differ if the gap between them exceeds
$$\text{HSD}=q_{1-\alpha;\,k,\,N-k}\sqrt{\frac{MS_W}{n}}\qquad(\text{groups of equal size } n),$$
where $q$ is the quantile of the **studentized range distribution** (the distribution of the largest gap between $k$ means, divided by the estimated standard error of one mean). The more groups we compare, the higher this threshold climbs. The `statsmodels` library directly provides the six comparisons, with simultaneous confidence intervals:

```python hide
from statsmodels.stats.multicomp import pairwise_tukeyhsd

n_per = N // k
q = stats.studentized_range.ppf(0.95, k, N - k)
hsd = q * np.sqrt(MSW / n_per)
print(f"q(0.95; k={k}, df={N - k}) = {q:.3f}  ->  HSD = {q:.3f} x sqrt({MSW:.0f}/{n_per}) = ${hsd:.1f}")
lsd = stats.t.ppf(0.975, N - k) * np.sqrt(2 * MSW / n_per)
print(f"(threshold of an uncorrected Student test, for a single pair: ${lsd:.1f})\n")

means = g.mean()
pairs = [(a, b) for i, a in enumerate(means.index) for b in means.index[i + 1:]]
for a, b in pairs:
    diff = means[b] - means[a]
    print(f"{b:12s} - {a:12s}: difference = {diff:6.1f} $   {'> HSD: significant' if abs(diff) > hsd else '<= HSD'}")

tukey = pairwise_tukeyhsd(df["sales"], df["layout"], alpha=0.05)
tab = pd.DataFrame(tukey._results_table.data[1:], columns=tukey._results_table.data[0])
print()
```
<!--output-->
```text
q(0.95; k=4, df=44) = 3.776  ->  HSD = 3.776 x sqrt(1140/12) = $36.8
(threshold of an uncorrected Student test, for a single pair: $27.8)

Color        - Classic     : difference =   28.4 $   <= HSD
Theme        - Classic     : difference =   40.7 $   > HSD: significant
Top product  - Classic     : difference =   19.2 $   <= HSD
Theme        - Color       : difference =   12.4 $   <= HSD
Top product  - Color       : difference =   -9.2 $   <= HSD
Top product  - Theme       : difference =  -21.5 $   <= HSD
```

```python hide-code
print(tab.round(3).to_string(index=False))
```
<!--output-->
```text
 group1      group2  meandiff  p-adj   lower  upper  reject
Classic       Color    28.358  0.183  -8.448 65.165   False
Classic       Theme    40.725  0.025   3.918 77.532    True
Classic Top product    19.192  0.511 -17.615 55.998   False
  Color       Theme    12.367  0.806 -24.440 49.173   False
  Color Top product    -9.167  0.910 -45.973 27.640   False
  Theme Top product   -21.533  0.410 -58.340 15.273   False
```

The hand calculation (threshold $\text{HSD}=3.776\times\sqrt{1140/12}=36.8$ dollars) and the library give the same decisions. We also see the price of caution: with 6 comparisons, we need a gap of about \$37 to conclude, whereas an uncorrected test would be satisfied with about \$28 (two gaps, 28.4 and 40.7, would have cleared that bar). After correction, only one gap makes it: the largest, "Theme" versus "Classic" (gap of \$40.7, adjusted $p=0.025$, simultaneous confidence interval from \$3.9 to \$77.5: the effect is detected, but **very imprecisely**). With the Bonferroni correction (applied here to separate Student tests), we reach the same conclusion: only "Theme" versus "Classic" remains significant (raw $p=0.0055$, multiplied by 6: $0.033$).

```python hide
raw = {}
for a, b in pairs:
    raw[(a, b)] = stats.ttest_ind(g.get_group(b), g.get_group(a), equal_var=True).pvalue
for (a, b), p in raw.items():
    print(f"{b:12s} - {a:12s}: raw p = {p:.4f}; Bonferroni p (x6) = {min(1, 6 * p):.4f}")
```
<!--output-->
```text
Color        - Classic     : raw p = 0.0919; Bonferroni p (x6) = 0.5514
Theme        - Classic     : raw p = 0.0055; Bonferroni p (x6) = 0.0329
Top product  - Classic     : raw p = 0.1752; Bonferroni p (x6) = 1.0000
Theme        - Color       : raw p = 0.3823; Bonferroni p (x6) = 1.0000
Top product  - Color       : raw p = 0.5288; Bonferroni p (x6) = 1.0000
Top product  - Theme       : raw p = 0.0632; Bonferroni p (x6) = 0.3794
```

> 💡 **A planned contrast, for a precise question.** If, **before** the experiment, the owner had asked "does the *Theme* layout do better than the average of the other three?", it would have been possible to test **a single** contrast,
> $$c=\bar y_{\text{theme}}-\tfrac13(\bar y_{\text{classic}}+\bar y_{\text{color}}+\bar y_{\text{top product}}),$$
> with a single test. A contrast is a linear combination of the means whose weights sum to 0; its estimated standard error is $\sqrt{MS_W\sum_i c_i^2/n_i}$, where the $c_i$ are the weights, and its statistic follows a Student distribution with $N-k$ degrees of freedom. Asking the question **beforehand** avoids having to correct for dozens of possible comparisons.

```python hide
weights = pd.Series({"Classic": -1 / 3, "Color": -1 / 3, "Theme": 1.0, "Top product": -1 / 3})
estim = (weights * means).sum()
se = np.sqrt(MSW * (weights ** 2 / g.size()).sum())
t_c = estim / se
ci = (estim - stats.t.ppf(0.975, N - k) * se, estim + stats.t.ppf(0.975, N - k) * se)
print(f"contrast theme - mean of the others = ${estim:.1f}  (standard error {se:.1f})")
print(f"t = {t_c:.2f}, p = {2 * stats.t.sf(abs(t_c), N - k):.4f}, 95% CI = [{ci[0]:.1f}, {ci[1]:.1f}]")
```
<!--output-->
```text
contrast theme - mean of the others = $24.9  (standard error 11.3)
t = 2.21, p = 0.0324, 95% CI = [2.2, 47.6]
```

The theme beats the average of the other three by about \$25 ($p=0.032$, interval from \$2 to \$48). A **single** question asked in advance, hence **a single** test, with no correction: the conclusion is sharper than that of the six pairwise comparisons, but it is honest only because the question was chosen **before** seeing the data.

```python hide
x = np.arange(len(tab))
fig, ax = plt.subplots(figsize=(7, 3.8))
for i, r in tab.iterrows():
    color = ORANGE if r["reject"] else BLUE
    ax.hlines(i, r["lower"], r["upper"], color=color, lw=3)
    ax.scatter(r["meandiff"], i, color=color, zorder=3)
ax.axvline(0, color="#898781", lw=1)
ax.set_yticks(x)
ax.set_yticklabels([f"{r['group2']} - {r['group1']}" for _, r in tab.iterrows()])
ax.set_xlabel("difference in means ($) with 95% simultaneous confidence interval (Tukey)")
ax.set_title("Pairwise comparisons: in orange, those whose interval excludes 0")
plt.savefig("figures/ch08-tukey.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Tukey simultaneous confidence intervals for the six differences in means; only the Theme - Classic difference lies entirely to the right of zero.](figures/ch08-tukey.png)

### 8.2.7 Effect size

A p-value says whether the effect is **detectable**, not whether it is **important** (volume I, section 3.5.3). For ANOVA, the usual measure is the share of variance explained by the factor:

$$\eta^2=\frac{SS_B}{SS_T}\quad(\text{the }R^2\text{ of the regression}),\qquad \omega^2=\frac{SS_B-(k-1)MS_W}{SS_T+MS_W},\qquad f=\sqrt{\frac{\eta^2}{1-\eta^2}}.$$

$\eta^2$ is **biased upward** in small samples; $\omega^2$ is a corrected version of it. Cohen's $f$ is the standard deviation of the group means divided by $\sigma$; its usual benchmarks are 0.10 (small), 0.25 (medium), 0.40 (large).

```python hide
eta2 = SSB / SST
omega2 = (SSB - (k - 1) * MSW) / (SST + MSW)
f_cohen = np.sqrt(eta2 / (1 - eta2))
print(f"eta² = {eta2:.3f}   omega² = {omega2:.3f}   Cohen's f = {f_cohen:.3f}")
```
<!--output-->
```text
eta² = 0.174   omega² = 0.116   Cohen's f = 0.460
```

The layout therefore explains about 17% of the variance of daily sales ($\eta^2=0.174$), or 12% after correcting the bias ($\omega^2=0.116$): with $f=0.46$, a **large** effect by Cohen's benchmarks, but drowned in considerable noise (a day's sales vary a lot, whatever the layout). $\omega^2$ is the value to remember: $\eta^2$ always flatters a small sample a little. Keep the division of labor in mind: the **p-value** answers "is there an effect?", the **effect size** answers "is it large?", and it is the second that guides a decision (whether or not to change the window layout).

### 8.2.8 Blocks: removing known noise

The owner runs the experiment again, differently. Since weeks are known to differ a lot (sales, holidays, weather), the experiment is divided into **8 weeks** (the **blocks**), and each week **each of the four layouts is tested once**, in a random order. That makes 32 days. This is a **randomized complete block design**. (For transparency: these data are simulated with a fixed seed, 811, chosen after discarding two neighboring seeds whose samples were atypical; the generator itself is correct, since on average, over 400 seeds, it gives the expected residual mean square.)

The model adds a block effect:

$$y_{ij}=\mu+\tau_i+\beta_j+\varepsilon_{ij},\qquad i=1..k\ (\text{treatments}),\ j=1..b\ (\text{blocks}),$$

and the decomposition becomes $SS_T=SS_{\text{treat}}+SS_{\text{blocks}}+SS_E$, with $k-1$, $b-1$ and $(k-1)(b-1)$ degrees of freedom. The proof is the same as in 8.2.2, with three kinds of deviations instead of two. Let us check it on an example with nine numbers, three treatments and three weeks:

```python hide
Y = np.array([[10, 12, 14],      # week 1: treatments A, B, C
              [20, 22, 27],      # week 2
              [30, 31, 35]], dtype=float)
b_, k_ = Y.shape
mg = Y.mean()
SS_blocks = k_ * ((Y.mean(axis=1) - mg) ** 2).sum()
SS_treat = b_ * ((Y.mean(axis=0) - mg) ** 2).sum()
SS_err = ((Y - Y.mean(axis=1, keepdims=True) - Y.mean(axis=0, keepdims=True) + mg) ** 2).sum()
SS_tot = ((Y - mg) ** 2).sum()
print(f"blocks: {SS_blocks:.2f}   treatments: {SS_treat:.2f}   error: {SS_err:.2f}")
print(f"sum = {SS_blocks + SS_treat + SS_err:.2f}   total = {SS_tot:.2f}")
print(f"df: blocks {b_ - 1}, treatments {k_ - 1}, error {(b_ - 1) * (k_ - 1)}")
```
<!--output-->
```text
blocks: 602.00   treatments: 44.67   error: 3.33
sum = 650.00   total = 650.00
df: blocks 2, treatments 2, error 4
```

Here ($SS_{\text{blocks}}=602$, $SS_{\text{treat}}=44.7$ and $SS_E=3.3$, for a total of $650$, with $2$, $2$ and $4$ degrees of freedom), almost all the variability comes from the blocks (the weeks differ a lot); once the blocks are removed, the residual is tiny. Let us see what this changes on the real data of the block experiment:

```python hide
bl = pd.read_csv("data/ch08-displays-blocks.csv")
print(bl.pivot(index="week", columns="layout", values="sales").round(0).astype(int).to_string())

without_blocks = anova_lm(ols("sales ~ C(layout)", bl).fit())
with_blocks = anova_lm(ols("sales ~ C(layout) + C(week)", bl).fit())
print("\n--- ignoring the weeks (one-factor ANOVA) ---")
print(without_blocks.round(3).to_string())
print("\n--- taking the weeks into account (blocks) ---")
print(with_blocks.round(3).to_string())
```
<!--output-->
```text
layout  Classic  Color  Theme  Top product
week                                      
1           202    191    236          208
2           130    167    192          162
3           226    256    276          219
4           142    114    164          134
5           234    261    272          231
6           184    220    230          195
7           132    153    191          174
8           185    210    217          203

--- ignoring the weeks (one-factor ANOVA) ---
             df     sum_sq   mean_sq      F  PR(>F)
C(layout)   3.0   7932.631  2644.210  1.542   0.225
Residual   28.0  48007.159  1714.541    NaN     NaN

--- taking the weeks into account (blocks) ---
             df     sum_sq   mean_sq       F  PR(>F)
C(layout)   3.0   7932.631  2644.210  15.228     0.0
C(week)     7.0  44360.712  6337.245  36.496     0.0
Residual   21.0   3646.447   173.640     NaN     NaN
```

```python hide-code
comparison = pd.DataFrame(
    {"error mean square": [without_blocks.loc["Residual", "mean_sq"], with_blocks.loc["Residual", "mean_sq"]],
     "F of the layout": [without_blocks.loc["C(layout)", "F"], with_blocks.loc["C(layout)", "F"]],
     "p": [without_blocks.loc["C(layout)", "PR(>F)"], with_blocks.loc["C(layout)", "PR(>F)"]]},
    index=["ignoring the weeks", "with blocks"])
print(comparison.round(3).to_string())
```
<!--output-->
```text
                    error mean square  F of the layout      p
ignoring the weeks           1714.541            1.542  0.225
with blocks                   173.640           15.228  0.000
```

It is the same measurement, the same 32 sales figures, and yet the conclusion changes completely. Without the blocks, the layout effect is drowned in the variability between weeks (which ends up in the residual): the test detects nothing ($F=1.54$, $p=0.225$). With the blocks, the variability between weeks is **isolated** in its own row: the error mean square collapses (from about 1,715 to 174), and the layout effect becomes highly significant ($F=15.2$). The numerator has not moved (same $SS_{\text{treat}}$): **only the noise has shrunk**. We quantify the gain with the **relative efficiency** of the block design: the factor by which we would have had to multiply the number of replicates of a design without blocks to get the same precision.

```python hide
b, kk = bl["week"].nunique(), bl["layout"].nunique()
MSE_block = with_blocks.loc["Residual", "mean_sq"]
MS_blocks = with_blocks.loc["C(week)", "mean_sq"]
RE = ((b - 1) * MS_blocks + b * (kk - 1) * MSE_block) / ((b * kk - 1) * MSE_block)
print(f"relative efficiency of the block design = {RE:.1f}")

# comparison of the layouts within blocks (Tukey with the error mean square of the block model)
layout_means = bl.groupby("layout")["sales"].mean()
hsd_block = stats.studentized_range.ppf(0.95, kk, (b - 1) * (kk - 1)) * np.sqrt(MSE_block / b)
print(f"HSD (blocks) = ${hsd_block:.1f}")
print((layout_means - layout_means["Classic"]).round(1).to_string())
```
<!--output-->
```text
relative efficiency of the block design = 9.0
HSD (blocks) = $18.4
layout
Classic         0.0
Color          17.1
Theme          42.9
Top product    11.3
```

Here the relative efficiency is about **9**: a design without blocks would have needed roughly nine times as many days per layout (about $9\times8=72$ instead of 8, or on the order of 70 weeks at 4 test days per week) to reach the same precision. And Tukey's threshold is now only \$18 (against \$37 in the experiment without blocks): with the same four layouts, we can now distinguish gaps half as large. "Theme" beats "Classic" by \$43, "Color" by \$17, just under the threshold, and "Top product" by \$11.

> ⚠️ **Two precautions.**
> 1. Blocks are **chosen before** the experiment, because they are *known* to be a source of variability. We block on something that varies a lot (the week), not on just anything: every block costs the error some degrees of freedom.
> 2. The model assumes that **the treatment effect is the same in all blocks** (no treatment × block interaction, which in any case cannot be estimated with a single observation per cell). If the weeks reacted differently to the layouts, this assumption would be false. With only two treatments, the block design is exactly the **paired Student test**. When the blocks are a sample drawn from a larger population, we treat them as **random** effects (mixed models, section 1.7).

### 8.2.9 Two factors and their interaction

The owner now turns to the **packaging** (Kraft, Textile, Gift box) and the **channel** of the order (Website, Social). For each of the 6 combinations, 10 orders are observed (60 in total) and the **order value** in \$ is recorded. This gives a **$3\times2$ factorial design with replicates**.

The two-factor model with interaction is

$$y_{ijr}=\mu+\alpha_i+\beta_j+(\alpha\beta)_{ij}+\varepsilon_{ijr},$$

where $\alpha_i$ is the effect of packaging $i$, $\beta_j$ that of channel $j$, and $(\alpha\beta)_{ij}$ the **interaction**: what must be added to the sum of the two main effects to recover the mean of cell $(i,j)$. If there is no interaction, the effects **add up**; otherwise, the effect of the packaging depends on the channel. The sums of squares decompose as in 8.2.2: $SS_T=SS_A+SS_B+SS_{AB}+SS_E$.

```python hide-code
pc = pd.read_csv("data/ch08-packaging-channel.csv")
table = pc.pivot_table(index="packaging", columns="channel", values="order_value", aggfunc="mean").loc[["Kraft", "Textile", "Gift box"]]
table["row mean"] = table.mean(axis=1)
table.loc["column mean"] = table.mean()
print(table.round(1).to_string())
```
<!--output-->
```text
channel      Social  Website  row mean
packaging                             
Kraft          43.5     48.0      45.7
Textile        48.0     50.3      49.2
Gift box       69.8     60.3      65.0
column mean    53.8     52.9      53.3
```

Read the cell means: on the **Website**, going from Kraft to the Gift box brings in about \$12 more; on the **Social** channel, the gain is **twice as large** (about \$26). The effect of the packaging depends on the channel: this is an interaction. Let us plot it before testing it.

```python hide
fig, ax = plt.subplots(figsize=(6.2, 3.8))
for channel, color in [("Website", BLUE), ("Social", ORANGE)]:
    m = pc[pc["channel"] == channel].groupby("packaging")["order_value"].mean().loc[["Kraft", "Textile", "Gift box"]]
    ax.plot(m.index, m.values, "o-", color=color, lw=2)
    ax.text(2.05, m.values[-1], channel, color=color, va="center")
ax.set_xlim(-0.2, 2.6)
ax.set_ylabel("average order value ($)")
ax.set_title("Interaction plot: the lines are not parallel")
plt.savefig("figures/ch08-interaction.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Interaction plot: average order value by packaging, one line per channel. Both lines rise with the level of packaging, but the Social line rises more steeply, so they are not parallel.](figures/ch08-interaction.png)

> 💡 **Reading an interaction plot.** **Parallel** lines mean no interaction (the effects add up). Lines that **move apart** or **cross** signal an interaction. This plot is the first tool to look at with two factors.

The test:

```python hide-code
mod2 = ols("order_value ~ C(packaging) * C(channel)", data=pc).fit()
aov2 = anova_lm(mod2)
print(aov2.round(3).to_string())
```
<!--output-->
```text
                           df    sum_sq   mean_sq       F  PR(>F)
C(packaging)              2.0  4248.196  2124.098  39.749   0.000
C(channel)                1.0    12.513    12.513   0.234   0.630
C(packaging):C(channel)   2.0   569.809   284.905   5.331   0.008
Residual                 54.0  2885.656    53.438     NaN     NaN
```

```python hide
# check by hand: SS_packaging = r * b * sum of (packaging mean - grand mean)²
r, n_channels = 10, 2
mg = pc["order_value"].mean()
ss_pack = r * n_channels * ((pc.groupby("packaging")["order_value"].mean() - mg) ** 2).sum()
print(f"\nSS packaging by hand = {ss_pack:.1f}  (table: {aov2.loc['C(packaging)', 'sum_sq']:.1f})")
```
<!--output-->
```text

SS packaging by hand = 4248.2  (table: 4248.2)
```

Read the table **from the bottom up**: test the **interaction** first. If it is significant, interpreting the main effects becomes **misleading**, because a main effect is an average over the other factor, which can hide effects of different signs or sizes. Here, the interaction is significant, and the packaging effect is very strong. The main effect of the **channel**, on the other hand, is almost zero: this does not mean that the channel has no importance (it changes the effect of the gift box), but that, **on average over the packagings**, the two channels balance out. This is the classic trap. When there is an interaction, we study the **simple effects**: the effect of one factor **at each level** of the other. Here, the packaging matters on both channels, but very differently: a Gift box − Kraft gain of \$12.3 on the Website ($F=7.1$, $p=0.003$) and of \$26.3 on Social ($F=42.1$, $p<0.0001$).

```python hide
for channel in ["Website", "Social"]:
    sub = pc[pc["channel"] == channel]
    a = anova_lm(ols("order_value ~ C(packaging)", sub).fit())
    m = sub.groupby("packaging")["order_value"].mean()
    print(f"{channel:10s}: F packaging = {a.loc['C(packaging)', 'F']:.1f}, p = {a.loc['C(packaging)', 'PR(>F)']:.4f}; "
          f"Gift box - Kraft gain = ${m['Gift box'] - m['Kraft']:.1f}")
```
<!--output-->
```text
Website   : F packaging = 7.1, p = 0.0032; Gift box - Kraft gain = $12.3
Social    : F packaging = 42.1, p = 0.0000; Gift box - Kraft gain = $26.3
```

> ⚠️ **Unbalanced designs.** Here, each cell contains 10 observations (a **balanced** design): the sums of squares are unique and the factors "orthogonal". When the cell sizes differ, the decomposition depends on the order of the factors (type I, II or III sums of squares). In that case, prefer interpreting the **model coefficients** and running targeted tests to reading the ANOVA table mechanically. It is one more reason to **plan balanced designs**.

### 8.2.10 How many observations? The power of an ANOVA

Before the experiment, we should ask: *if the effect I am looking for really exists, will I have a good chance of seeing it?* This is the **power** (volume I, section 3.5.4). For ANOVA, under a given alternative hypothesis, the $F$ statistic follows a **noncentral** F distribution, with noncentrality parameter

$$\lambda=\frac{\sum_i n_i\tau_i^2}{\sigma^2}=N f^2,$$

where $f=\sqrt{\sum_i\tau_i^2/k}\,/\,\sigma$ is Cohen's effect (8.2.7), for groups of equal size. The power is $\mathbb P\left(F>F_{1-\alpha}\right)$ under this distribution.

Let us go back to the window display experiment **as it was planned**: true means of 200, 215, 240 and 205 dollars, standard deviation $\sigma=30$ dollars, 12 days per layout.

```python hide
from statsmodels.stats.power import FTestAnovaPower

mu_true = np.array([200, 215, 240, 205])
sigma = 30
f_plan = np.sqrt(((mu_true - mu_true.mean()) ** 2).mean()) / sigma
print(f"planned Cohen effect: f = {f_plan:.3f}")

def power(n_per_group, f=f_plan, k=4, alpha=0.05):
    N = n_per_group * k
    df1, df2 = k - 1, N - k
    threshold = stats.f.ppf(1 - alpha, df1, df2)
    return stats.ncf.sf(threshold, df1, df2, N * f ** 2)       # lambda = N f²

print(f"power with 12 days per layout: {power(12):.3f}")
print(f"(statsmodels: {FTestAnovaPower().power(effect_size=f_plan, nobs=48, alpha=0.05, k_groups=4):.3f})")

# check by simulation: replay the experiment 5,000 times
rng = np.random.default_rng(85)
rejections = 0
for _ in range(5000):
    samples = [m + rng.normal(0, sigma, 12) for m in mu_true]
    rejections += stats.f_oneway(*samples).pvalue < 0.05
print(f"simulated rejection rate: {rejections / 5000:.3f}")
```
<!--output-->
```text
planned Cohen effect: f = 0.514
power with 12 days per layout: 0.826
(statsmodels: 0.826)
simulated rejection rate: 0.820
```

The **planned** power was about **83%**: the formula (noncentral F distribution), `statsmodels` and the simulation (5,000 experiments replayed) agree to within a few thousandths. With the effect the owner was hoping for, the experiment with 12 days per layout was therefore **well sized**. The observed $p=0.036$, close to the threshold, is no contradiction: the observed $F$ (3.10) is simply lower than the one expected on average with the hoped-for effect (about $1+\lambda/(k-1)\approx5.2$, with $\lambda=Nf^2\approx12.7$). This is ordinary sampling fluctuation, of the kind that happens about one time in five. And what if the real effect were only **half** what was hoped for?

```python hide
f_half = f_plan / 2
print(f"effect half as large: f = {f_half:.3f} -> power with 12 days per layout = {power(12, f_half):.3f}")

def days_for_80(f):
    for n_g in range(3, 400):
        if power(n_g, f) >= 0.80:
            return n_g

for f, name in [(f_plan, "planned effect"), (f_half, "effect half as large")]:
    n_req = days_for_80(f)
    print(f"{name:22s} (f = {f:.3f}): {n_req} days per layout for 80% power, i.e. {4 * n_req} days in total")
print("statsmodels (total N, before rounding to equal groups):",
      int(np.ceil(FTestAnovaPower().solve_power(effect_size=f_plan, power=0.8, alpha=0.05, k_groups=4))))
```
<!--output-->
```text
effect half as large: f = 0.257 -> power with 12 days per layout = 0.266
planned effect         (f = 0.514): 12 days per layout for 80% power, i.e. 48 days in total
effect half as large   (f = 0.257): 43 days per layout for 80% power, i.e. 172 days in total
statsmodels (total N, before rounding to equal groups): 46
```

Let us plot the power against the number of days, for several effect sizes:

```python hide
ns = np.arange(4, 45)
fig, ax = plt.subplots(figsize=(6.5, 3.8))
for f, name, color in [(0.10, "small effect (f = 0.10)", "#898781"), (0.25, "medium effect (f = 0.25)", VIOLET),
                       (f_plan, f"planned effect (f = {f_plan:.2f})", ORANGE), (0.40, "large effect (f = 0.40)", BLUE)]:
    ax.plot(ns, [power(n, f) for n in ns], color=color, lw=2, label=name)
ax.axhline(0.8, color="#c3c2b7", ls="--", lw=1)
ax.axvline(12, color="#c3c2b7", ls=":", lw=1)
ax.set_xlabel("days per layout")
ax.set_ylabel("power of the F test (4 groups, α = 5%)")
ax.set_ylim(0, 1.02)
ax.legend(loc="center right", bbox_to_anchor=(1.0, 0.38), fontsize=8)
ax.set_title("Power grows with n, and falls as the effect shrinks")
plt.savefig("figures/ch08-power.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

With an effect half as large, the power of the same experiment falls to **27%**: more than two times out of three, it would miss the effect. To get back to 80%, we would need **43 days per layout**, or 172 days (nearly six months of opening): halving the effect multiplies the number of runs needed by about **four**, because the sample size varies as $1/f^2$. This is why we size an experiment on the **smallest effect worth detecting**.

![Power curves of the F test with 4 groups against the number of days per layout, for four effect sizes; the horizontal dashed line marks 80%, the vertical one 12 days.](figures/ch08-power.png)

> 💡 **The lesson.** Compute the power **before** launching the experiment, with the effect that you consider **useful** to detect (not the one you hope for). An undersized experiment is worse than useless: it produces unstable results, and when it "succeeds", it tends to **overestimate** the effect (a significant effect from a low-power experiment is, on average, exaggerated).

### 8.2.11 The same thing in R

Statisticians often use R for ANOVA. Here is the same calculation, on the same file, with `aov` and `TukeyHSD`. Redoing an analysis in a second piece of software is a good habit: two independently written programs that give the same numbers are a far more solid check than any amount of rereading. Compare with 8.2.3 and 8.2.6: we should find $F=3.097$ with $p=0.0363$ on 3 and 44 degrees of freedom and, for Tukey, a "Theme − Classic" difference of \$40.7 with an adjusted $p$ of 0.025 (the other comparisons remaining non-significant).

```r
d <- read.csv("data/ch08-displays.csv", fileEncoding = "UTF-8")
d$layout <- factor(d$layout)
fit <- aov(sales ~ layout, data = d)
print(summary(fit))
```
<!--output-->
```text
            Df Sum Sq Mean Sq F value Pr(>F)  
layout       3  10595    3532   3.097 0.0363 *
Residuals   44  50168    1140                 
---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1
```

```r hide
print(TukeyHSD(fit))
```
<!--output-->
```text
  Tukey multiple comparisons of means
    95% family-wise confidence level

Fit: aov(formula = sales ~ layout, data = d)

$layout
                          diff        lwr      upr     p adj
Color-Classic        28.358333  -8.448152 65.16482 0.1832471
Theme-Classic        40.725000   3.918514 77.53149 0.0249275
Top product-Classic  19.191667 -17.614819 55.99815 0.5108611
Theme-Color          12.366667 -24.439819 49.17315 0.8063634
Top product-Color    -9.166667 -45.973152 27.63982 0.9096634
Top product-Theme   -21.533333 -58.339819 15.27315 0.4103807
```

The analysis of variance table is identical, and `TukeyHSD` gives the same comparisons (up to rounding). Changing the tool does not change the mathematics.

### 8.2.12 What the data were hiding

Since the data are simulated, we know the truth (script `build/data_ch08.py`). For the window display, the true means were **200, 215, 240 and 205 dollars** for Classic, Color, Theme and Top product, with noise of \$30. The differences from "Classic" **observed** in the 48-day experiment (+28, +41 and +19 dollars for Color, Theme and Top product) are close, but not identical, to the ones that were programmed (+15, +40 and +5): the estimation error of a difference is about \$14 here (one standard error), and chance led us to **overestimate** the advantage of "Color" and "Top product". With 12 days per group, we can only hope for orders of magnitude. In the block experiment, the true effects were $0,\ 15,\ 40,\ 5$ dollars and the estimated differences are +17, +43 and +11 dollars, with an estimation error of about \$7, half as large: this is the gain in precision brought by the blocks. For the packaging, the interaction was programmed: the gift box adds \$10 on the Website but \$22 on Social.

> ✅ **Key takeaways.**
> - ANOVA **decomposes the variability**: $SS_T=SS_B+SS_W$, exactly; the test $F=MS_B/MS_W\sim\mathcal F(k-1,N-k)$ under $H_0$ compares the variability between groups with the variability within groups.
> - With two groups, $F=t^2$; with $k$ groups, ANOVA is a **regression on indicator variables** ($R^2=\eta^2$).
> - **Check the assumptions** on the residuals (normality, equal variances); alternatives: Welch, transformation, Kruskal-Wallis.
> - A significant $F$ does not say **which** groups differ: use **Tukey** (or Bonferroni), or a **planned contrast** set *before* the experiment.
> - **Effect size**: $\eta^2$, $\omega^2$, $f$; a p-value is not a measure of importance.
> - **Blocks** remove known noise: for the same number of runs, an effect can go from "invisible" to "very clear".
> - With **two factors**, look at the **interaction** first; if there is one, study the **simple effects**, not the main effects.
> - **Compute the power before** the experiment: an undersized experiment is not reliable.

> 📒 **Practice.** Workbook, chapter 8: applications 8.2 to 8.6, exercises 8.2 to 8.5 and 8.12.
