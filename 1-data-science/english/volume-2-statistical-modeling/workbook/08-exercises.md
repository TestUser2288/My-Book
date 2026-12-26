# Chapter 8: Design of Experiments — exercises and applications

> 🧭 This workbook chapter goes with chapter 8 of the book (**➕ Design of Experiments**, entirely optional). It contains eleven **guided applications**, with the full code of the simulations and analyses that the book only summarizes, then thirteen **solved exercises**. You should have read the corresponding sections first. The data are those of the book: simulated files `data/ch08-*.csv` (fixed seeds, script `build/data_ch08.py`), for which we know the truth. Applications 8.2 and 8.3 follow on from each other (run them in order); the others are independent.

Common setup: the libraries used throughout the chapter.

```python
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.formula.api as smf
from statsmodels.formula.api import ols
from statsmodels.stats.anova import anova_lm
```

## Applications

### Application 8.1 — Randomize, replicate, compare with a "one factor at a time" design

*Section 8.1 of the book.* Three of the book's results are simulations: naive versus random assignment, pseudoreplication, and the comparison of a "one factor at a time" (OFAT) design with a factorial design. Redo them, then change the parameters (standard deviation of the noise, number of days) to see how the conclusions move.

**Step 1: naive versus random assignment.** Two displays A and B are *equivalent*; the days from Friday to Sunday sell \$60 more. The naive version puts A from Monday to Thursday and B from Friday to Sunday; the random version draws 14 days for A and 14 for B.

```python
import numpy as np
from scipy import stats

rng = np.random.default_rng(81)
days = np.arange(28)                       # 4 weeks; day 0 is a Monday
weekday = days % 7                         # 0 = Monday ... 6 = Sunday
day_effect = np.where(weekday >= 4, 60, 0)         # Friday, Saturday, Sunday: +$60

naive_A = weekday <= 3                     # A: Monday-Thursday (16 days); B: Friday-Sunday (12 days)
diffs = {"naive": [], "random": []}
rejections = {"naive": 0, "random": 0}
n_sim = 2000
for _ in range(n_sim):
    y = 200 + day_effect + rng.normal(0, 25, 28)     # NO effect of the display: A = B
    lab_A = {"naive": naive_A, "random": rng.permutation(np.r_[np.ones(14, bool), np.zeros(14, bool)])}
    for name, A in lab_A.items():
        diffs[name].append(y[~A].mean() - y[A].mean())
        rejections[name] += stats.ttest_ind(y[~A], y[A], equal_var=False).pvalue < 0.05

for name in diffs:
    e = np.array(diffs[name])
    print(f"{name:6s} assignment: mean difference B - A = ${e.mean():5.1f}; std dev = {e.std():5.1f}; "
          f"'significant effect' in {100 * rejections[name] / n_sim:5.1f}% of experiments")
```
<!--output-->
```text
naive  assignment: mean difference B - A = $ 60.3; std dev =   9.4; 'significant effect' in 100.0% of experiments
random assignment: mean difference B - A = $ -0.1; std dev =  14.8; 'significant effect' in   5.2% of experiments
```

Expect a mean difference B − A of about \$60 with the naive assignment (and a "significant effect" in almost every experiment), and of about 0 with the random draw (a test that is wrong in 5% of cases, as its level promises). Check these orders of magnitude on your output.

**Step 2: pseudoreplication.** Two displays with no difference at all, 5 days each, 40 customers per day, with a random effect specific to each day. We compare the test "200 customers against 200 customers" (wrong: customers of the same day are not independent) with the test "5 days against 5 days" (right).

```python
rng = np.random.default_rng(83)

wrong, right = 0, 0
n_sim = 3000
for _ in range(n_sim):
    day_noise = rng.normal(0, 25, (2, 5))                            # one random effect per (display, day)
    y = 200 + day_noise[:, :, None] + rng.normal(0, 40, (2, 5, 40))   # shape: (display, day, customer)
    # (a) treat the 200 customers of each display as independent: WRONG
    wrong += stats.ttest_ind(y[0].ravel(), y[1].ravel()).pvalue < 0.05
    # (b) summarize each day by its mean: the experimental unit is the day (5 against 5)
    right += stats.ttest_ind(y[0].mean(axis=1), y[1].mean(axis=1)).pvalue < 0.05

print(f"Test on 200 customers against 200 customers: 'effect' found in {100 * wrong / n_sim:.1f}% of cases")
print(f"Test on 5 days against 5 days              : 'effect' found in {100 * right / n_sim:.1f}% of cases")
```
<!--output-->
```text
Test on 200 customers against 200 customers: 'effect' found in 56.9% of cases
Test on 5 days against 5 days              : 'effect' found in 5.1% of cases
```

The first test sees an effect that does not exist in more than half of the cases; the second respects its 5% level. *Going further:* move to 20 days per display. What happens to the power of the right test if you add a true effect of \$20?

**Step 3: one factor at a time versus a factorial design.** The table of the four noise-free means, then the comparison, for the same number of runs, of the variance of the estimated effect of the gift packaging.

```python
import pandas as pd

truth = pd.DataFrame({"regular price": [50, 55], "promo -10%": [62, 60]}, index=["standard", "gift"])
print(truth)

effect_A_regular = truth.loc["gift", "regular price"] - truth.loc["standard", "regular price"]
effect_A_promo = truth.loc["gift", "promo -10%"] - truth.loc["standard", "promo -10%"]
effect_B_standard = truth.loc["standard", "promo -10%"] - truth.loc["standard", "regular price"]
effect_B_gift = truth.loc["gift", "promo -10%"] - truth.loc["gift", "regular price"]
print()
print("effect of the gift packaging at the regular price:", effect_A_regular, "| with the promo      :", effect_A_promo)
print("effect of the promo with standard packaging      :", effect_B_standard, "| with gift packaging:", effect_B_gift)

# "main" effects and interaction (definitions made precise in 8.3)
eff_A = (effect_A_regular + effect_A_promo) / 2
eff_B = (effect_B_standard + effect_B_gift) / 2
eff_AB = (effect_A_promo - effect_A_regular) / 2
print(f"main effect of the gift packaging A = {eff_A}, of the promo B = {eff_B}, interaction AB = {eff_AB}")
```
<!--output-->
```text
          regular price  promo -10%
standard             50          62
gift                 55          60

effect of the gift packaging at the regular price: 5 | with the promo      : -2
effect of the promo with standard packaging      : 12 | with gift packaging: 5
main effect of the gift packaging A = 1.5, of the promo B = 8.5, interaction AB = -3.5
```

```python
rng = np.random.default_rng(84)
sigma, n_sim = 4.0, 100000
mu = {"std_regular": 50, "gift_regular": 55, "std_promo": 62, "gift_promo": 60}

# factorial design: 4 runs, one per cell
y = {k: v + rng.normal(0, sigma, n_sim) for k, v in mu.items()}
A_fact = ((y["gift_regular"] + y["gift_promo"]) - (y["std_regular"] + y["std_promo"])) / 2

# OFAT: 4 runs too (start replicated twice, then A changed, then B changed)
start = (mu["std_regular"] + rng.normal(0, sigma, n_sim) + mu["std_regular"] + rng.normal(0, sigma, n_sim)) / 2
A_ofat = (mu["gift_regular"] + rng.normal(0, sigma, n_sim)) - start

print(f"variance of the estimate of A: factorial = {A_fact.var():.1f}  (theory {sigma**2:.1f})")
print(f"                               OFAT      = {A_ofat.var():.1f}  (theory {1.5 * sigma**2:.1f})")
print(f"mean estimate of A           : factorial = {A_fact.mean():.2f} (true main effect 1.5); "
      f"OFAT = {A_ofat.mean():.2f} (effect of A at the regular price: 5)")
```
<!--output-->
```text
variance of the estimate of A: factorial = 16.1  (theory 16.0)
                               OFAT      = 24.0  (theory 24.0)
mean estimate of A           : factorial = 1.48 (true main effect 1.5); OFAT = 5.01 (effect of A at the regular price: 5)
```

The variance is $\sigma^2=16$ for the factorial design and $1.5\,\sigma^2=24$ for OFAT. Check too that OFAT estimates the effect of the gift packaging *at the regular price* (5), whereas the factorial estimates its *average* effect (1.5).

### Application 8.2 — One-factor ANOVA on the window displays

*Sections 8.2.1 to 8.2.4.* We analyze the experiment on the four window display layouts (48 days drawn at random, 12 per layout): from the decomposition of the variance to the $F$ test, then the link with Student's test and with regression.

**Step 1: the data.**

```python
import numpy as np
import pandas as pd
from scipy import stats

df = pd.read_csv("data/ch08-displays.csv")
print(df.head(6).to_string(index=False))
print()
summary = df.groupby("layout")["sales"].agg(n="count", mean="mean", std_dev="std").round(1)
print(summary.sort_values("mean").to_string())
print("\ngrand mean:", round(df["sales"].mean(), 1))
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

              n   mean  std_dev
layout                         
Classic      12  196.2     38.1
Top product  12  215.4     28.3
Color        12  224.6     40.7
Theme        12  237.0     25.5

grand mean: 218.3
```

**Step 2: the decomposition on an example with nine numbers.** Three layouts, three days each. The sums of squares should be $SS_B=2450$ and $SS_W=600$, and their sum should give back the total variability (3050).

```python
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

**Step 3: the $F$ test on the owner's data**, by hand, then with `statsmodels` and `scipy`. The three calculations should agree: $F=3.10$ with 3 and 44 degrees of freedom, $p=0.036$.

```python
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

**Step 4: ANOVA is a Student test, and a regression.**

```python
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

```python
print(model.params.round(2).to_string())
print(f"\noverall F of the regression = {model.fvalue:.3f}, p = {model.f_pvalue:.4f}")
print(f"R² = {model.rsquared:.4f}  and  SSB/SST = {SSB / SST:.4f}")
```
<!--output-->
```text
Intercept                   196.25
C(layout)[T.Color]           28.36
C(layout)[T.Theme]           40.72
C(layout)[T.Top product]     19.19

overall F of the regression = 3.097, p = 0.0363
R² = 0.1744  and  SSB/SST = 0.1744
```

With two groups, $F=t^2$. With four, the overall $F$ test of the regression on indicator variables is the ANOVA test, and $R^2=SS_B/SS_T$.

### Application 8.3 — Checking the assumptions, comparing the groups, measuring the effect

*Sections 8.2.5 to 8.2.7.* This application continues the previous one (same variables).

**Step 1: the assumptions.** Normality of the residuals (Shapiro-Wilk), equal variances (Levene, Bartlett), then the two fallback solutions (Welch's ANOVA, Kruskal-Wallis).

```python
residuals = model.resid
groups = [x["sales"].to_numpy() for _, x in df.groupby("layout")]

print("Shapiro-Wilk (normality of the residuals): p =", round(stats.shapiro(residuals).pvalue, 3))
print("Levene/Brown-Forsythe (equal variances)  : p =", round(stats.levene(*groups, center="median").pvalue, 3))
print("Bartlett (equal variances, sensitive to non-normality): p =", round(stats.bartlett(*groups).pvalue, 3))
sd = df.groupby("layout")["sales"].std()
print(f"ratio of largest to smallest standard deviation: {sd.max() / sd.min():.2f}")
```
<!--output-->
```text
Shapiro-Wilk (normality of the residuals): p = 0.521
Levene/Brown-Forsythe (equal variances)  : p = 0.276
Bartlett (equal variances, sensitive to non-normality): p = 0.369
ratio of largest to smallest standard deviation: 1.60
```

```python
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

The Kruskal-Wallis test ($p=0.072$) is a little less clear-cut than the ANOVA ($p=0.036$): the evidence is borderline, and we should say so.

**Step 2: the pairwise comparisons.** We compute Tukey's threshold by hand, then with the library, and compare with Bonferroni.

```python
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
print(tab.round(3).to_string(index=False))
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

 group1      group2  meandiff  p-adj   lower  upper  reject
Classic       Color    28.358  0.183  -8.448 65.165   False
Classic       Theme    40.725  0.025   3.918 77.532    True
Classic Top product    19.192  0.511 -17.615 55.998   False
  Color       Theme    12.367  0.806 -24.440 49.173   False
  Color Top product    -9.167  0.910 -45.973 27.640   False
  Theme Top product   -21.533  0.410 -58.340 15.273   False
```

```python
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

**Step 3: a planned contrast and the effect size.** "Theme" against the mean of the other three, then $\eta^2$, $\omega^2$ and Cohen's $f$.

```python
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

```python
eta2 = SSB / SST
omega2 = (SSB - (k - 1) * MSW) / (SST + MSW)
f_cohen = np.sqrt(eta2 / (1 - eta2))
print(f"eta² = {eta2:.3f}   omega² = {omega2:.3f}   Cohen's f = {f_cohen:.3f}")
```
<!--output-->
```text
eta² = 0.174   omega² = 0.116   Cohen's f = 0.460
```

*Going further:* what is the smallest number of days per layout for which Tukey would detect the observed "Theme − Classic" difference (\$40.7)?

### Application 8.4 — Blocks: how much noise do we remove?

*Section 8.2.8.* The experiment redone over 8 weeks (the blocks), with each layout tested once a week.

**Step 1: the block decomposition on nine numbers.**

```python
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

**Step 2: the real data, with and without blocks.** Same measurement, same 32 sales figures, two analyses.

```python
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

**Step 3: the relative efficiency and Tukey's threshold.**

```python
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

You should find an error mean square divided by ten (1,715, then 174), an $F$ of 1.5, then 15.2, a relative efficiency of about 9 and a Tukey threshold of \$18 (against \$37 without blocks).

### Application 8.5 — Two factors and their interaction

*Section 8.2.9.* The packaging (Kraft, Textile, Gift box) and the channel (Website, Social), 10 orders per combination.

**Step 1: the table of means and reading the interaction.**

```python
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

**Step 2: the analysis of variance table**, and a check by hand of one sum of squares.

```python
mod2 = ols("order_value ~ C(packaging) * C(channel)", data=pc).fit()
aov2 = anova_lm(mod2)
print(aov2.round(3).to_string())
# check by hand: SS_packaging = r * b * sum of (packaging mean - grand mean)²
r, n_channels = 10, 2
mg = pc["order_value"].mean()
ss_pack = r * n_channels * ((pc.groupby("packaging")["order_value"].mean() - mg) ** 2).sum()
print(f"\nSS packaging by hand = {ss_pack:.1f}  (table: {aov2.loc['C(packaging)', 'sum_sq']:.1f})")
```
<!--output-->
```text
                           df    sum_sq   mean_sq       F  PR(>F)
C(packaging)              2.0  4248.196  2124.098  39.749   0.000
C(channel)                1.0    12.513    12.513   0.234   0.630
C(packaging):C(channel)   2.0   569.809   284.905   5.331   0.008
Residual                 54.0  2885.656    53.438     NaN     NaN

SS packaging by hand = 4248.2  (table: 4248.2)
```

**Step 3: the simple effects**, that is, the effect of the packaging at each level of the channel.

```python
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

Interpret: why is the main effect of the channel almost zero, when the channel clearly changes the effect of the Gift box?

### Application 8.6 — Sizing an experiment: the power of an ANOVA

*Section 8.2.10.* Planned true means: 200, 215, 240 and 205 dollars, standard deviation 30 dollars, 12 days per layout.

**Step 1: the power from the noncentral F distribution**, from `statsmodels`, and by simulation.

```python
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

**Step 2: what if the effect were half as large?** The power of the same experiment, then the number of days needed to reach 80%.

```python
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

You should find a planned power of 83%, 27% if the effect is half as large, and 43 days per layout (172 in total) to get back to 80%.

### Application 8.7 — A $2^3$ factorial design from A to Z

*Section 8.3.* Three factors (packaging A, price B, reminder C), eight combinations, two replicates: 16 weeks.

**Step 1: the table of signs and orthogonality.**

```python
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.formula.api as smf
from statsmodels.stats.anova import anova_lm

def design_2k(k):
    """2^k factorial design in standard order: A varies fastest, then B, etc."""
    return np.array([[(1 if (i >> j) & 1 else -1) for j in range(k)] for i in range(2 ** k)])

X = design_2k(3)
S = pd.DataFrame(X, columns=["A", "B", "C"])
S["AB"], S["AC"], S["BC"] = S.A * S.B, S.A * S.C, S.B * S.C
S["ABC"] = S.A * S.B * S.C
S.insert(0, "I", 1)
S.index = ["(1)", "a", "b", "ab", "c", "ac", "bc", "abc"]      # classic notation: we name the letters that are "high"
print(S.to_string())
print("\nS' S (dot product of each pair of columns):")
print((S.T @ S).to_string())
```
<!--output-->
```text
     I  A  B  C  AB  AC  BC  ABC
(1)  1 -1 -1 -1   1   1   1   -1
a    1  1 -1 -1  -1  -1   1    1
b    1 -1  1 -1  -1   1  -1    1
ab   1  1  1 -1   1  -1  -1   -1
c    1 -1 -1  1   1  -1  -1    1
ac   1  1 -1  1  -1   1  -1   -1
bc   1 -1  1  1  -1  -1   1   -1
abc  1  1  1  1   1   1   1    1

S' S (dot product of each pair of columns):
     I  A  B  C  AB  AC  BC  ABC
I    8  0  0  0   0   0   0    0
A    0  8  0  0   0   0   0    0
B    0  0  8  0   0   0   0    0
C    0  0  0  8   0   0   0    0
AB   0  0  0  0   8   0   0    0
AC   0  0  0  0   0   8   0    0
BC   0  0  0  0   0   0   8    0
ABC  0  0  0  0   0   0   0    8
```

**Step 2: the data and the effects by hand.**

```python
f3 = pd.read_csv("data/ch08-factorial-2p3.csv")
print("The first 5 weeks in run order (drawn at random):")
print(f3.head(5)[["run_order", "A", "B", "C", "orders"]].to_string(index=False))

cells = f3.pivot_table(index=["C", "B", "A"], columns="replicate", values="orders")
cells["mean"] = cells.mean(axis=1)
cells.index = S.index                                        # same standard order as the table of signs
print("\nResults by combination:")
print(cells.round(2).to_string())
```
<!--output-->
```text
The first 5 weeks in run order (drawn at random):
 run_order  A  B  C  orders
         1  1 -1 -1    57.1
         2  1  1 -1    56.9
         3  1  1  1    78.1
         4 -1 -1  1    45.8
         5  1  1 -1    68.4

Results by combination:
replicate     1     2   mean
(1)        49.9  45.9  47.90
a          57.1  65.3  61.20
b          69.4  64.6  67.00
ab         68.4  56.9  62.65
c          45.8  51.5  48.65
ac         62.1  59.8  60.95
bc         70.1  64.4  67.25
abc        73.2  78.1  75.65
```

```python
ybar = cells["mean"].to_numpy()
effects = {c: (S[c].to_numpy() * ybar).sum() / 4 for c in ["A", "B", "C", "AB", "AC", "BC", "ABC"]}
print("Detail for A: mean of the cells with A high =", round(ybar[S.A.to_numpy() == 1].mean(), 2),
      "; A low =", round(ybar[S.A.to_numpy() == -1].mean(), 2))
print(pd.Series(effects).round(2).to_string())
print("\ngrand mean:", round(ybar.mean(), 2))
```
<!--output-->
```text
Detail for A: mean of the cells with A high = 65.11 ; A low = 57.7
A       7.41
B      13.46
C       3.44
AB     -5.39
AC      2.94
BC      3.19
ABC     3.44

grand mean: 61.41
```

**Step 3: Yates's algorithm.** We should find exactly the same effects.

```python
def yates(y):
    cols, col = [np.array(y, float)], np.array(y, float)
    for _ in range(int(np.log2(len(y)))):
        col = np.concatenate([col[0::2] + col[1::2], col[1::2] - col[0::2]])
        cols.append(col)
    return np.array(cols).T

Y = yates(ybar)
names = ["I", "A", "B", "AB", "C", "AC", "BC", "ABC"]
tab = pd.DataFrame(Y, index=names, columns=["means", "step 1", "step 2", "contrast (step 3)"])
tab["effect = contrast / 4"] = tab["contrast (step 3)"] / 4
tab.loc["I", "effect = contrast / 4"] = tab.loc["I", "contrast (step 3)"] / 8       # the mean is divided by 8
print(tab.round(2).to_string())
print("\nIdentical to the effects computed above:", all(np.isclose(tab.loc[c, "effect = contrast / 4"], effects[c]) for c in effects))
```
<!--output-->
```text
     means  step 1  step 2  contrast (step 3)  effect = contrast / 4
I    47.90  109.10  238.75             491.25                  61.41
A    61.20  129.65  252.50              29.65                   7.41
B    67.00  109.60    8.95              53.85                  13.46
AB   62.65  142.90   20.70             -21.55                  -5.39
C    48.65   13.30   20.55              13.75                   3.44
AC   60.95   -4.35   33.30              11.75                   2.94
BC   67.25   12.30  -17.65              12.75                   3.19
ABC  75.65    8.40   -3.90              13.75                   3.44

Identical to the effects computed above: True
```

**Step 4: everything by regression**, with the pure error of the replicates; then the decomposition of the variance.

```python
mod = smf.ols("orders ~ A * B * C", data=f3).fit()          # A*B*C = all main effects and interactions
N = len(f3)
res = pd.DataFrame({"effect": 2 * mod.params, "SE": 2 * mod.bse, "t": mod.tvalues, "p": mod.pvalues}).drop("Intercept")
print(res.round(3).to_string())

# pure error "by hand": deviations of the two replicates from the mean of their combination
cell_mean = f3.groupby(["A", "B", "C"])["orders"].transform("mean")
s2 = ((f3["orders"] - cell_mean) ** 2).sum() / (N - 8)
print(f"\npure error: s² = {s2:.2f} (df = {N - 8}); statsmodels: {mod.mse_resid:.2f}")
print(f"standard error of an effect = 2 s / sqrt(N) = 2 x {np.sqrt(s2):.2f} / {np.sqrt(N):.0f} = {2 * np.sqrt(s2 / N):.3f}")
```
<!--output-->
```text
       effect    SE      t      p
A       7.413  2.28  3.251  0.012
B      13.463  2.28  5.904  0.000
A:B    -5.388  2.28 -2.363  0.046
C       3.437  2.28  1.507  0.170
A:C     2.937  2.28  1.288  0.234
B:C     3.188  2.28  1.398  0.200
A:B:C   3.438  2.28  1.507  0.170

pure error: s² = 20.80 (df = 8); statsmodels: 20.80
standard error of an effect = 2 s / sqrt(N) = 2 x 4.56 / 4 = 2.280
```

```python
aov = anova_lm(mod)
ss = (N * (res["effect"] / 2) ** 2).round(1)
check = pd.DataFrame({"SS (ANOVA table)": aov["sum_sq"].drop("Residual").round(1).to_numpy(),
                      "SS = N x (effect/2)²": ss.to_numpy()}, index=res.index)
print(check.to_string())
print(f"SS pure error = {aov.loc['Residual', 'sum_sq']:.1f}; SS total = {((f3['orders'] - f3['orders'].mean()) ** 2).sum():.1f}; "
      f"sum of the SS of the effects + error = {aov['sum_sq'].sum():.1f}")
```
<!--output-->
```text
       SS (ANOVA table)  SS = N x (effect/2)²
A                 219.8                 219.8
B                 725.0                 725.0
A:B               116.1                 116.1
C                  47.3                  47.3
A:C                34.5                  34.5
B:C                40.6                  40.6
A:B:C              47.3                  47.3
SS pure error = 166.4; SS total = 1396.9; sum of the SS of the effects + error = 1396.9
```

**Step 5: the reduced model and the prediction of the four settings.**

```python
red = smf.ols("orders ~ A + B + A:B", data=f3).fit()
print(red.params.round(3).to_string())
print(f"\nfull R² = {mod.rsquared:.3f}; reduced R² = {red.rsquared:.3f}; s (error) = {np.sqrt(red.mse_resid):.2f} (df {int(red.df_resid)})\n")
grid = pd.DataFrame([(a, b) for b in (-1, 1) for a in (-1, 1)], columns=["A", "B"])
pred = red.get_prediction(grid).summary_frame(alpha=0.05)
grid["prediction"] = pred["mean"].round(1)
grid["95% CI of the mean"] = [f"[{lo:.1f}, {hi:.1f}]" for lo, hi in zip(pred["mean_ci_lower"], pred["mean_ci_upper"])]
print(grid.to_string(index=False))
```
<!--output-->
```text
Intercept    61.406
A             3.706
B             6.731
A:B          -2.694

full R² = 0.881; reduced R² = 0.759; s (error) = 5.29 (df 12)

 A  B  prediction 95% CI of the mean
-1 -1        48.3       [42.5, 54.0]
 1 -1        61.1       [55.3, 66.8]
-1  1        67.1       [61.4, 72.9]
 1  1        69.2       [63.4, 74.9]
```

**Step 6: the power of the design for an effect of 4 orders.**

```python
sigma, delta_effect = 3.5, 4.0
rows = []
for r in (1, 2, 3, 4, 6):
    N_r = 8 * r
    dof = N_r - 8 if r > 1 else None
    if dof is None:                                    # no replication: no pure error; see 8.3.6
        rows.append((r, N_r, None, 2 * sigma / np.sqrt(N_r), None))
        continue
    se = 2 * sigma / np.sqrt(N_r)
    threshold = stats.t.ppf(0.975, dof)
    power = stats.nct.sf(threshold, dof, delta_effect / se) + stats.nct.cdf(-threshold, dof, delta_effect / se)
    rows.append((r, N_r, dof, se, power))
tab = pd.DataFrame(rows, columns=["replicates r", "runs N = 8 r", "pure error df", "SE of an effect", "power (effect = 4)"])
print(tab.round(3).to_string(index=False))
```
<!--output-->
```text
 replicates r  runs N = 8 r  pure error df  SE of an effect  power (effect = 4)
            1             8            NaN            2.475                 NaN
            2            16            8.0            1.750               0.520
            3            24           16.0            1.429               0.748
            4            32           24.0            1.237               0.873
            6            48           40.0            1.010               0.971
```

### Application 8.8 — A $2^4$ design without replication: Lenth's method

*Section 8.3.6.* Four factors (we add D, a personalized message), sixteen runs, no replication: fifteen effects, zero degrees of freedom for the error.

**Step 1: Lenth's method.** We estimate the standard deviation of the noise from the effects themselves (the sparsity principle), then declare "active" those that exceed the simultaneous margin.

```python
g = pd.read_csv("data/ch08-factorial-2p4.csv")
mod4 = smf.ols("orders ~ A * B * C * D", data=g).fit()
eff = (2 * mod4.params).drop("Intercept")
eff.index = [c.replace(":", "") for c in eff.index]
print("Number of effects estimated:", len(eff), "; error df:", int(mod4.df_resid), "(none: saturated model)\n")

abs_eff = eff.abs().sort_values()
m = len(abs_eff)
s0 = 1.5 * np.median(abs_eff)
pse = 1.5 * np.median(abs_eff[abs_eff < 2.5 * s0])
d = m / 3
ME = stats.t.ppf(0.975, d) * pse
SME = stats.t.ppf((1 + 0.95 ** (1 / m)) / 2, d) * pse
print(f"s0 = {s0:.3f}   PSE = {pse:.3f}   ME = {ME:.2f}   SME = {SME:.2f}\n")
tab = pd.DataFrame({"effect": eff[abs_eff.index].round(2), "|effect|": abs_eff.round(2), "active (|effect| > SME)": abs_eff > SME})
print(tab.iloc[::-1].head(8).to_string())
```
<!--output-->
```text
Number of effects estimated: 15 ; error df: 0 (none: saturated model)

s0 = 1.012   PSE = 0.900   ME = 2.31   SME = 4.70

     effect  |effect|  active (|effect| > SME)
B     12.20     12.20                     True
A      9.53      9.53                     True
AB    -5.68      5.68                     True
D      5.20      5.20                     True
ABC    1.30      1.30                    False
ACD   -1.10      1.10                    False
ABD   -0.92      0.92                    False
CD    -0.67      0.67                    False
```

**Step 2: confirm on the active effects alone.**

```python
red4 = smf.ols("orders ~ A + B + A:B + D", data=g).fit()
t4 = pd.DataFrame({"effect": 2 * red4.params, "SE": 2 * red4.bse, "p": red4.pvalues}).drop("Intercept")
print(t4.round(3).to_string())
print(f"s = {np.sqrt(red4.mse_resid):.2f} with {int(red4.df_resid)} df; R² = {red4.rsquared:.3f}")
```
<!--output-->
```text
     effect     SE    p
A     9.525  0.727  0.0
B    12.200  0.727  0.0
A:B  -5.675  0.727  0.0
D     5.200  0.727  0.0
s = 1.45 with 11 df; R² = 0.981
```

Four active effects should stand out: B, A, AB and D.

### Application 8.9 — Fractional designs: aliases, resolution, fold-over

*Sections 8.4.1 to 8.4.4.*

**Step 1: how many effects, of what order?**

```python
import numpy as np
import pandas as pd
from math import comb
from scipy import stats
import statsmodels.formula.api as smf
from statsmodels.stats.anova import anova_lm

rows = []
for k in (3, 4, 5, 7):
    orders_k = [comb(k, j) for j in range(1, k + 1)]
    rows.append({"factors k": k, "runs 2^k": 2 ** k, "main": orders_k[0], "2-factor interactions": orders_k[1],
                 "order 3": orders_k[2], "order 4 and up": sum(orders_k[3:]), "total effects": sum(orders_k)})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
 factors k  runs 2^k  main  2-factor interactions  order 3  order 4 and up  total effects
         3         8     3                      3        1               0              7
         4        16     4                      6        4               1             15
         5        32     5                     10       10               6             31
         7       128     7                     21       35              64            127
```

**Step 2: the $2^{4-1}$ half-fraction with $D=ABC$.** Among the 16 runs of the previous application, we take the 8 that satisfy $ABCD=+1$, and compare with what the full design gives: each contrast estimates the *sum* of two confounded effects.

```python
def design_2k(k):
    return np.array([[(1 if (i >> j) & 1 else -1) for j in range(k)] for i in range(2 ** k)])

xa, xb, xc = design_2k(3).T
xd = xa * xb * xc                                       # generator: D = ABC
print("A = BCD:", np.array_equal(xa, xb * xc * xd), "| AB = CD:", np.array_equal(xa * xb, xc * xd))

g4 = pd.read_csv("data/ch08-factorial-2p4.csv")
full = (2 * smf.ols("orders ~ A * B * C * D", data=g4).fit().params).drop("Intercept")
half = g4[g4.A * g4.B * g4.C * g4.D == 1]               # the half-fraction I = ABCD: 8 runs out of 16
eff_half = (2 * smf.ols("orders ~ A * B * C", data=half).fit().params).drop("Intercept")
alias = {"A": ["A", "B:C:D"], "B": ["B", "A:C:D"], "C": ["C", "A:B:D"], "A:B": ["A:B", "C:D"],
         "A:C": ["A:C", "B:D"], "B:C": ["B:C", "A:D"], "A:B:C": ["A:B:C", "D"]}
tab = pd.DataFrame({"half-fraction": eff_half.round(2),
                    "sum of the aliases (full design)": [round(sum(full[e] for e in alias[i]), 2) for i in eff_half.index]})
print(tab)
```
<!--output-->
```text
A = BCD: True | AB = CD: True
       half-fraction  sum of the aliases (full design)
A               9.00                              9.00
B              11.10                             11.10
A:B            -6.35                             -6.35
C              -1.20                             -1.20
A:C            -0.45                             -0.45
B:C             0.15                              0.15
A:B:C           6.50                              6.50
```

The two columns should be equal to the nearest hundredth.

**Step 3: the alias classes of the $2^{5-2}$ design** ($D=AB$, $E=AC$), computed by a program: the product of two sets of letters is their symmetric difference.

```python
def product(u, v):
    return "".join(sorted(set(u) ^ set(v)))          # shared letters cancelled

words = ["ABD", "ACE", "BCDE"]
all_effects = ["A", "B", "C", "D", "E", "AB", "AC", "AD", "AE", "BC", "BD", "BE", "CD", "CE", "DE", "ABC", "ABD", "ABE",
               "ACD", "ACE", "ADE", "BCD", "BCE", "BDE", "CDE", "ABCD", "ABCE", "ABDE", "ACDE", "BCDE", "ABCDE"]
classes = {}
for e in all_effects:
    alias_class = tuple(sorted({e} | {product(e, w) for w in words}, key=lambda s: (len(s), s)))
    classes[alias_class] = classes.get(alias_class, 0) + 1
print(len(all_effects), "possible effects, spread over", len(classes), "alias classes (8 runs = 7 contrasts + the mean):\n")
for c in sorted(classes, key=lambda c: (len(c[0]), c[0])):
    print("  " + " = ".join(x or "I" for x in c))
```
<!--output-->
```text
31 possible effects, spread over 8 alias classes (8 runs = 7 contrasts + the mean):

  I = ABD = ACE = BCDE
  A = BD = CE = ABCDE
  B = AD = CDE = ABCE
  C = AE = BDE = ABCD
  D = AB = BCE = ACDE
  E = AC = BCD = ABDE
  BC = DE = ABE = ACD
  BE = CD = ABC = ADE
```

**Step 4: the resolution III trap, then the fold-over.** We assume A = +6, B = +4, AB = +8 and *no* effect of D. The 8 runs wrongly attribute an effect of about 8 to D (= AB); the fold-over (all signs reversed) corrects it.

```python
rng = np.random.default_rng(87)
xa, xb, xc = design_2k(3).T
xd, xe = xa * xb, xa * xc                                # generators D = AB and E = AC
truth = lambda a, b, c, d, e: 50 + 3 * a + 2 * b + 4 * a * b         # effects: A = 6, B = 4, AB = 8, the rest 0
y = truth(xa, xb, xc, xd, xe) + rng.normal(0, 0.8, 8)
contrasts = {"A": xa, "B": xb, "C": xc, "D (= AB)": xd, "E (= AC)": xe, "BC (= DE)": xb * xc, "ABC (= CD = BE)": xa * xb * xc}
print(pd.Series({name: (col * y).sum() / 4 for name, col in contrasts.items()}).round(2))
```
<!--output-->
```text
A                  5.95
B                  4.76
C                 -0.56
D (= AB)           8.17
E (= AC)          -0.23
BC (= DE)          0.09
ABC (= CD = BE)   -0.51
dtype: float64
```

```python
X1 = design_2k(3)
block1 = pd.DataFrame({"A": X1[:, 0], "B": X1[:, 1], "C": X1[:, 2]})
block2 = -block1                                              # fold-over: all signs reversed
plan = pd.concat([block1.assign(block=1), block2.assign(block=2)], ignore_index=True)
plan["D"] = np.where(plan.block == 1, plan.A * plan.B, -plan.A * plan.B)
plan["E"] = np.where(plan.block == 1, plan.A * plan.C, -plan.A * plan.C)
# check: over the 16 runs, only the relation BCDE = + 1 remains
print("BCDE = +1 on all runs:", bool((plan.B * plan.C * plan.D * plan.E == 1).all()),
      "| ABD = +1:", bool((plan.A * plan.B * plan.D == 1).all()), "| ACE = +1:", bool((plan.A * plan.C * plan.E == 1).all()))

plan["y"] = truth(plan.A, plan.B, plan.C, plan.D, plan.E) + rng.normal(0, 0.8, 16)
formula = "y ~ A + B + C + D + E + A:B + A:C + A:D + A:E + B:C + B:D + B:E"        # BC=DE, BD=CE, BE=CD remain confounded in pairs
fo = smf.ols(formula, data=plan).fit()
t = pd.DataFrame({"effect": 2 * fo.params, "p": fo.pvalues}).drop("Intercept")
print()
print(t.round(3).to_string())
print(f"\n(error df: {int(fo.df_resid)}; s = {np.sqrt(fo.mse_resid):.2f})")
```
<!--output-->
```text
BCDE = +1 on all runs: True | ABD = +1: False | ACE = +1: False

     effect      p
A     6.157  0.001
B     3.624  0.004
C     0.337  0.490
D    -0.098  0.834
E    -0.107  0.820
A:B   8.082  0.000
A:C   0.686  0.209
A:D  -0.381  0.441
A:E  -0.223  0.640
B:C  -0.329  0.500
B:D  -0.281  0.560
B:E  -0.780  0.167

(error df: 3; s = 0.86)
```

The effect of D falls close to zero and the A:B interaction reappears at about 8: the two, confounded in the 8-run design, are now separated.

### Application 8.10 — Response surface: finding the best kiln setting

*Sections 8.4.5 to 8.4.7.* Temperature (around 1,000 °C) and duration (around 6 h); response: percentage of defect-free pieces. A central composite design with 13 runs: 4 factorial points, 4 axial points, 5 center replicates.

**Step 1: is there any curvature?**

```python
cc = pd.read_csv("data/ch08-ccd-firing.csv")
print(cc.sort_values("run_order").to_string(index=False))
```
<!--output-->
```text
 run_order      x1      x2  temperature_C  duration_h  success
         1  0.0000  0.0000         1000.0        6.00     85.5
         2 -1.0000 -1.0000          960.0        5.00     73.8
         3  1.0000 -1.0000         1040.0        5.00     73.0
         4 -1.0000  1.0000          960.0        7.00     69.9
         5  0.0000  0.0000         1000.0        6.00     84.0
         6 -1.4142  0.0000          943.4        6.00     71.4
         7  1.0000  1.0000         1040.0        7.00     79.8
         8  1.4142  0.0000         1056.6        6.00     81.2
         9  0.0000  0.0000         1000.0        6.00     83.0
        10  0.0000  0.0000         1000.0        6.00     84.0
        11  0.0000  1.4142         1000.0        7.41     72.1
        12  0.0000 -1.4142         1000.0        4.59     70.9
        13  0.0000  0.0000         1000.0        6.00     82.5
```

```python
center = cc[(cc.x1 == 0) & (cc.x2 == 0)]
fact = cc[(cc.x1.abs() == 1) & (cc.x2.abs() == 1)]
ss_pe = ((center.success - center.success.mean()) ** 2).sum()
df_pe = len(center) - 1
s_pe = np.sqrt(ss_pe / df_pe)
curvature = fact.success.mean() - center.success.mean()
se_c = s_pe * np.sqrt(1 / len(fact) + 1 / len(center))
t_c = curvature / se_c
print(f"factorial mean = {fact.success.mean():.2f}; center mean = {center.success.mean():.2f}; difference = {curvature:.2f}")
print(f"pure error: s = {s_pe:.2f} ({df_pe} df); t = {t_c:.2f}; p = {2 * stats.t.sf(abs(t_c), df_pe):.4f}")
b1 = (fact.x1 * fact.success).sum() / len(fact)
b2 = (fact.x2 * fact.success).sum() / len(fact)
print(f"first-order slopes (factorial points): b1 = {b1:.2f}, b2 = {b2:.2f}")
```
<!--output-->
```text
factorial mean = 74.12; center mean = 83.80; difference = -9.67
pure error: s = 1.15 (4 df); t = -12.53; p = 0.0002
first-order slopes (factorial points): b1 = 2.27, b2 = 0.72
```

**Step 2: the quadratic model and the lack of fit.**

```python
q = smf.ols("success ~ x1 + x2 + I(x1**2) + I(x2**2) + x1:x2", data=cc).fit()
names = {"Intercept": "β0", "x1": "β1 (x1)", "x2": "β2 (x2)", "I(x1 ** 2)": "β11 (x1²)", "I(x2 ** 2)": "β22 (x2²)", "x1:x2": "β12 (x1 x2)"}
coef = pd.DataFrame({"estimate": q.params, "SE": q.bse, "t": q.tvalues, "p": q.pvalues}).rename(index=names)
print(coef.round(3).to_string())
print(f"\nR² = {q.rsquared:.3f}; adjusted R² = {q.rsquared_adj:.3f}; s = {np.sqrt(q.mse_resid):.2f} ({int(q.df_resid)} df)")
```
<!--output-->
```text
             estimate     SE        t      p
β0             83.800  0.490  170.916  0.000
β1 (x1)         2.870  0.388    7.404  0.000
β2 (x2)         0.575  0.388    1.482  0.182
β11 (x1²)      -3.694  0.416   -8.886  0.000
β22 (x2²)      -6.094  0.416  -14.660  0.000
β12 (x1 x2)     2.675  0.548    4.880  0.002

R² = 0.980; adjusted R² = 0.966; s = 1.10 (7 df)
```

```python
ss_lack, df_lack = q.ssr - ss_pe, q.df_resid - df_pe
F_lack = (ss_lack / df_lack) / (ss_pe / df_pe)
print(f"SS residual = {q.ssr:.2f} = SS pure error {ss_pe:.2f} ({df_pe} df) + SS lack of fit {ss_lack:.2f} ({int(df_lack)} df)")
print(f"lack-of-fit F = {F_lack:.2f}; p = {stats.f.sf(F_lack, df_lack, df_pe):.3f}")
```
<!--output-->
```text
SS residual = 8.41 = SS pure error 5.30 (4 df) + SS lack of fit 3.11 (3 df)
lack-of-fit F = 0.78; p = 0.562
```

**Step 3: the stationary point, its nature, its precision.**

```python
pq = q.params
bq = np.array([pq["x1"], pq["x2"]])
Bq = np.array([[pq["I(x1 ** 2)"], pq["x1:x2"] / 2], [pq["x1:x2"] / 2, pq["I(x2 ** 2)"]]])
xs = -0.5 * np.linalg.solve(Bq, bq)
ys = pq["Intercept"] + 0.5 * bq @ xs
lam, vecs = np.linalg.eigh(Bq)
print(f"stationary point (coded): x1 = {xs[0]:.3f}, x2 = {xs[1]:.3f}; distance from the center = {np.linalg.norm(xs):.2f}")
print(f"in natural units: temperature = {1000 + 40 * xs[0]:.0f} °C, duration = {6 + xs[1]:.2f} h; predicted response: {ys:.2f}%")
print(f"eigenvalues of B: {lam.round(2)} -> {'maximum' if (lam < 0).all() else 'minimum' if (lam > 0).all() else 'saddle point'}")
pred = q.get_prediction(pd.DataFrame({"x1": [xs[0]], "x2": [xs[1]]})).summary_frame(alpha=0.05)
print(f"95% CI of the mean response: [{pred['mean_ci_lower'][0]:.1f}, {pred['mean_ci_upper'][0]:.1f}]")
print(f"95% prediction interval: [{pred['obs_ci_lower'][0]:.1f}, {pred['obs_ci_upper'][0]:.1f}]")
```
<!--output-->
```text
stationary point (coded): x1 = 0.441, x2 = 0.144; distance from the center = 0.46
in natural units: temperature = 1018 °C, duration = 6.14 h; predicted response: 84.47%
eigenvalues of B: [-6.69 -3.1 ] -> maximum
95% CI of the mean response: [83.3, 85.6]
95% prediction interval: [81.6, 87.3]
```

**Step 4: confirm with new runs.** Three batches simulated at the estimated peak, with the true process (which we know).

```python
def true_rate(x1, x2):
    return 84 + 3 * x1 + 1 * x2 - 4 * x1 ** 2 - 6 * x2 ** 2 + 2.5 * x1 * x2

rng = np.random.default_rng(88)
confirm = true_rate(xs[0], xs[1]) + rng.normal(0, 0.9, 3)
inside = ((confirm >= pred["obs_ci_lower"][0]) & (confirm <= pred["obs_ci_upper"][0])).all()
print("three confirmation batches:", confirm.round(1), "| all inside the prediction interval:", bool(inside))
```
<!--output-->
```text
three confirmation batches: [84.1 84.2 83.8] | all inside the prediction interval: True
```

The peak should be at about 1,018 °C and 6.14 h, with 84.5% of defect-free pieces; the true optimum is at 1,017 °C and 6.17 h (84.7%).

### Application 8.11 — A D-optimal design with an exchange algorithm

*Section 8.4.8 (optional).* We look for the 9 runs that maximize $\det(X^\top X)$ for the quadratic model, first on the square, then under a constraint that makes one corner impossible.

**Step 1: the criterion and the exchange algorithm.**

```python
def info(points):
    x1, x2 = points[:, 0], points[:, 1]
    Xm = np.column_stack([np.ones(len(points)), x1, x2, x1 ** 2, x2 ** 2, x1 * x2])      # quadratic model
    return np.linalg.det(Xm.T @ Xm)

def exchange(candidates, n, rng, starts=20):
    best = (-1, None)
    for _ in range(starts):
        idx = list(rng.choice(len(candidates), n, replace=True))
        change = True
        while change:
            change = False
            for pos in range(n):
                best_j, best_d = idx[pos], info(candidates[idx])
                for j in range(len(candidates)):
                    trial = idx.copy()
                    trial[pos] = j
                    d = info(candidates[trial])
                    if d > best_d * (1 + 1e-9):
                        best_j, best_d, change = j, d, True
                idx[pos] = best_j
        d = info(candidates[idx])
        if d > best[0]:
            best = (d, idx.copy())
    return best
```

**Step 2: on the square, then with the constraint** $x_1+x_2\le 1$.

```python
rng = np.random.default_rng(89)
grid = np.array([(a, b) for a in np.linspace(-1, 1, 5) for b in np.linspace(-1, 1, 5)])
d_opt, idx = exchange(grid, 9, rng)
factorial_3x3 = np.array([(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)])
at_random = np.median([info(grid[rng.choice(25, 9, replace=False)]) for _ in range(2000)])
print("9 runs chosen from the 5 x 5 grid:")
print(pd.Series([tuple(grid[i]) for i in idx]).value_counts().sort_index().to_string())
print(f"\ndet(X'X): D-optimal = {d_opt:.0f}; 3x3 factorial = {info(factorial_3x3):.0f}; "
      f"9 random points (median over 2,000 draws) = {at_random:.0f}")

# with a constraint: the "all high" combination (x1 + x2 > 1) is impossible (the kiln does not allow it)
possible = grid[grid.sum(axis=1) <= 1.0]
d_c, idx_c = exchange(possible, 9, rng)
print(f"\nUnder the constraint x1 + x2 <= 1 ({len(possible)} candidates), D-optimal design with 9 runs (det = {d_c:.0f}):")
print(pd.Series([tuple(possible[i]) for i in idx_c]).value_counts().sort_index().to_string())
```
<!--output-->
```text
9 runs chosen from the 5 x 5 grid:
(-1.0, -1.0)    1
(-1.0, 0.0)     1
(-1.0, 1.0)     1
(0.0, -1.0)     1
(0.0, 0.0)      1
(0.0, 1.0)      1
(1.0, -1.0)     1
(1.0, 0.0)      1
(1.0, 1.0)      1

det(X'X): D-optimal = 5184; 3x3 factorial = 5184; 9 random points (median over 2,000 draws) = 94

Under the constraint x1 + x2 <= 1 (22 candidates), D-optimal design with 9 runs (det = 1920):
(-1.0, -1.0)    2
(-1.0, 0.0)     1
(-1.0, 1.0)     1
(0.0, -1.0)     1
(0.0, 0.0)      1
(0.0, 1.0)      1
(1.0, -1.0)     1
(1.0, 0.0)      1
```

On the square, the algorithm recovers the classic $3\times3$ grid (same determinant, 5,184); with the constraint, it proposes the grid without the impossible corner, with the opposite corner repeated.

## Exercises

> 🧭 Try by hand first (or on paper), then check with code, and only then read the solution. ⭐ = direct application, ⭐⭐ = requires some reasoning, ⭐⭐⭐ = synthesis. Exercises 2 to 4 use the same three groups; 7, 9 and 10 can be done entirely by hand.

### Exercise 8.1 ⭐ — Designing an experiment (section 8.1)

The owner wants to compare two versions of the website's home page, A and B, and suggests: "version A next week, version B the week after, and I compare the orders". (a) What is the experimental unit? (b) Give two reasons why the comparison cannot be trusted. (c) Propose a design that applies Fisher's three principles (randomization, replication, blocking).

### Exercise 8.2 ⭐ — ANOVA by hand (section 8.2)

Three suppliers of wrapping paper, four batches each; we measure the tear resistance (in newtons):
Supplier 1: $52,\,48,\,50,\,50$; Supplier 2: $56,\,58,\,54,\,56$; Supplier 3: $62,\,60,\,64,\,62$.
Compute the means, $SS_B$, $SS_W$, the mean squares and the $F$ statistic. How many degrees of freedom? What do you conclude?

### Exercise 8.3 ⭐⭐ — Effect size (section 8.2)

With the data of exercise 2, compute $\eta^2$ and $\omega^2$. Why is $\omega^2<\eta^2$? Then check that the regression on indicator variables gives the same $F$ and the same $R^2$.

### Exercise 8.4 ⭐⭐ — Multiple comparisons (section 8.2)

Still with the data of exercise 2, compute Tukey's HSD threshold (use $q_{0.95;\,3,\,9}\approx3.95$) and say which pairs of suppliers differ. Why not simply run three Student tests at 5%?

### Exercise 8.5 ⭐⭐ — Blocks (section 8.2)

Four treatments are tested in three blocks (three weeks); sales in tens of dollars:

| | treatment 1 | treatment 2 | treatment 3 | treatment 4 |
|---|---|---|---|---|
| week 1 | 10 | 14 | 12 | 16 |
| week 2 | 20 | 25 | 22 | 27 |
| week 3 | 31 | 33 | 32 | 36 |

(a) Compute $SS_{\text{blocks}}$, $SS_{\text{treat}}$, $SS_E$ and their degrees of freedom. (b) Compare the $F$ of the treatments with and without the blocks. (c) What happened?

### Exercise 8.6 ⭐⭐ — Interaction (section 8.3)

We test two factors, A and B, at two levels; the mean responses are $\bar y_{A-B-}=20$, $\bar y_{A+B-}=30$, $\bar y_{A-B+}=25$, $\bar y_{A+B+}=15$. Compute the main effect of A, that of B and the interaction AB. The main effect of A is zero: does A therefore have no influence? What is the best setting?

### Exercise 8.7 ⭐⭐ — Yates's algorithm (section 8.3)

A $2^3$ design without replication, runs in standard order: $(1)=10$, $a=14$, $b=12$, $ab=20$, $c=11$, $ac=15$, $bc=13$, $abc=21$. Compute the seven effects and the mean with Yates's algorithm, then with the contrasts. Which effects are nonzero?

### Exercise 8.8 ⭐⭐⭐ — Power of a factorial design (section 8.3)

In a $2^3$ design replicated $r$ times, the standard deviation of the noise is $\sigma=3$. We want to detect an effect of $\Delta=4$ with a power of at least 80%, at the 5% level. (a) Give the standard error of an effect as a function of $r$. (b) Estimate an order of magnitude of $r$ by hand with the normal approximation. (c) Compute the exact value with the noncentral Student distribution.

### Exercise 8.9 ⭐⭐ — Confounding (section 8.4)

We want a $2^{4-1}$ design (8 runs, 4 factors). (a) With the generator $D=ABC$, give the defining relation, the resolution and the aliases of $AB$. (b) With $D=AB$, same questions. (c) Which one should we choose, and why?

### Exercise 8.10 ⭐⭐⭐ — A $2^{6-2}$ design (section 8.4)

We build 6 factors in 16 runs with the generators $E=ABC$ and $F=BCD$. (a) Give the complete defining relation. (b) What is the resolution? (c) Give the aliases of $A$ and of $AB$. (d) Can we separate the interactions $AB$ and $CE$?

### Exercise 8.11 ⭐⭐ — Response surface (section 8.4)

A second-order model fitted on a central composite design with 2 factors ($\alpha=\sqrt2$) is $\hat y=70+4x_1+2x_2-3x_1^2-x_2^2+x_1x_2$. (a) Find the stationary point and the predicted response. (b) Is it a maximum? (c) Can we trust this point?

### Exercise 8.12 ⭐⭐⭐ — Simulating the effect of blocks (section 8.2)

We compare two treatments with 12 units. The true treatment effect is $+15$, the standard deviation of the noise is $10$ and the standard deviation between blocks (the weeks) is $30$. Simulate 3,000 experiments and compare the power (a) of a **completely randomized** design (12 units from 12 different blocks, 6 per treatment, analyzed with a two-sample Student test) and (b) of a **block** design (6 blocks, each containing one unit of each treatment, analyzed with a paired Student test).

### Exercise 8.13 ⭐⭐ — Lenth's method (section 8.3)

An unreplicated $2^3$ design gives the seven effects $12.0$, $-1.0$, $0.5$, $8.0$, $-0.8$, $0.4$, $0.6$. Compute Lenth's $s_0$ and PSE, and say which effects are active (margin of error $ME=t_{0.975;\,7/3}\times\text{PSE}$).

## Solutions

### Solution 8.1

(a) The experimental unit is **the week** (all the visitors of a given week see the same version): the experiment has only **two units**, one per treatment. (b) First, the version is **confounded with the week**: if week 1 contains a holiday or a promotion, we will credit A with what comes from the period; second, there is **no replication**: we cannot estimate the noise between weeks, so no test is possible. (c) A **block** design: take 8 weeks, for example; **within each week** (the block), show A on three or four days and B on the others, **drawing the days at random**; if possible, show A and B at the same time to visitors drawn at random (the unit then becomes the visitor, which is finer, and replication is immediate). We compare A and B **within each week** (paired test), which removes the week effect, and we have several replicates to estimate the noise.

### Solution 8.2

Means: $50$, $56$, $62$; grand mean $56$. $SS_B=4\left[(50-56)^2+0+(62-56)^2\right]=4\times72=288$. In each group, the sum of squared deviations is $4+4+0+0=8$ (group 1), $0+4+4+0=8$ (group 2), $0+4+4+0=8$ (group 3): $SS_W=24$. Degrees of freedom: $k-1=2$ and $N-k=12-3=9$. $MS_B=144$, $MS_W=24/9\approx2.667$ and $F=144/2.667=54$. This is far above the threshold of the $\mathcal F(2,9)$ distribution (4.26 at 5%, and $p\approx10^{-5}$): the suppliers clearly differ.

```python
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.formula.api as smf
from statsmodels.stats.anova import anova_lm

dat = {"S1": [52, 48, 50, 50], "S2": [56, 58, 54, 56], "S3": [62, 60, 64, 62]}
y = np.array(list(dat.values()), dtype=float)
k, n = y.shape
mg = y.mean()
SSB = n * ((y.mean(axis=1) - mg) ** 2).sum()
SSW = ((y - y.mean(axis=1, keepdims=True)) ** 2).sum()
MSB, MSW = SSB / (k - 1), SSW / (k * n - k)
print("means:", y.mean(axis=1), "; grand mean:", mg)
print(f"SSB = {SSB:.0f}, SSW = {SSW:.0f}, MSB = {MSB:.0f}, MSW = {MSW:.3f}, F = {MSB / MSW:.1f}")
print(f"F(2, 9) threshold at 5% = {stats.f.ppf(0.95, k - 1, k * n - k):.2f}; p = {stats.f.sf(MSB / MSW, k - 1, k * n - k):.1e}")
```
<!--output-->
```text
means: [50. 56. 62.] ; grand mean: 56.0
SSB = 288, SSW = 24, MSB = 144, MSW = 2.667, F = 54.0
F(2, 9) threshold at 5% = 4.26; p = 9.7e-06
```

### Solution 8.3

$\eta^2=SS_B/SS_T=288/312\approx0.923$: the supplier explains 92% of the variance.

$$\omega^2=\frac{SS_B-(k-1)MS_W}{SS_T+MS_W}=\frac{288-2\times2.667}{312+2.667}\approx0.898.$$

$\omega^2<\eta^2$ because $\eta^2$ credits the factor with a share of the **sampling noise** (even with no real effect, $SS_B>0$ in general); $\omega^2$ subtracts this expected share, $(k-1)MS_W$, and is therefore less optimistic.

```python
SST = SSB + SSW
print(f"eta² = {SSB / SST:.4f}; omega² = {(SSB - (k - 1) * MSW) / (SST + MSW):.4f}")
long = pd.DataFrame({"supplier": np.repeat(list(dat), n), "resistance": y.ravel()})
mod = smf.ols("resistance ~ supplier", data=long).fit()          # (the text column is treated as a factor)
print(f"regression: F = {mod.fvalue:.1f}, R² = {mod.rsquared:.4f} (= eta²)")
```
<!--output-->
```text
eta² = 0.9231; omega² = 0.8983
regression: F = 54.0, R² = 0.9231 (= eta²)
```

### Solution 8.4

$MS_W=2.667$, $n=4$: $\sqrt{MS_W/n}=\sqrt{0.667}\approx0.816$, so $\text{HSD}=3.95\times0.816\approx3.22$ N. The differences in means are $|56-50|=6$, $|62-56|=6$ and $|62-50|=12$, all greater than 3.22: **all three suppliers differ from one another**, the third being the most resistant. Three Student tests at 5% would give an overall risk of a false alarm close to $1-0.95^3\approx14\%$; Tukey controls this risk at 5% for the comparisons **as a whole**.

```python
from statsmodels.stats.multicomp import pairwise_tukeyhsd
q = stats.studentized_range.ppf(0.95, k, k * n - k)
print(f"q = {q:.3f}; HSD = {q * np.sqrt(MSW / n):.2f}")
res = pairwise_tukeyhsd(long["resistance"], long["supplier"])
print(pd.DataFrame(res._results_table.data[1:], columns=res._results_table.data[0]).round(3).to_string(index=False))
```
<!--output-->
```text
q = 3.948; HSD = 3.22
group1 group2  meandiff  p-adj  lower  upper  reject
    S1     S2       6.0  0.002  2.776  9.224    True
    S1     S3      12.0  0.000  8.776 15.224    True
    S2     S3       6.0  0.002  2.776  9.224    True
```

### Solution 8.5

Block means: $13$, $23.5$, $33$; treatment means: $20.33$, $24$, $22.0$, $26.33$; grand mean $23.17$.

(a) $SS_{\text{blocks}}=4\sum(\bar y_{j}-\bar y)^2$, $SS_{\text{treat}}=3\sum(\bar y_i-\bar y)^2$, and $SS_E$ by subtraction, with $2$, $3$ and $(2)(3)=6$ degrees of freedom; we get $SS_{\text{blocks}}\approx800.7$, $SS_{\text{treat}}\approx60.3$ and $SS_E\approx2.67$ (they add up to the total sum of squares, check it).

(b) With the blocks: $F=\dfrac{60.3/3}{2.67/6}\approx45.3$, highly significant ($p=0.0002$). Without the blocks, the residual absorbs the variability between weeks: $F=\dfrac{60.3/3}{(800.7+2.67)/8}\approx0.20$ ($p=0.89$), no visible effect.

(c) The weeks differ enormously (13, 23.5, 33), while the treatments differ little: the "week" factor dominates, and without the blocks, the treatment effect is invisible.

```python
Y = np.array([[10, 14, 12, 16], [20, 25, 22, 27], [31, 33, 32, 36]], dtype=float)     # rows = blocks
b, t = Y.shape
mg = Y.mean()
SSbl = t * ((Y.mean(axis=1) - mg) ** 2).sum()
SStr = b * ((Y.mean(axis=0) - mg) ** 2).sum()
SSe = ((Y - Y.mean(axis=1, keepdims=True) - Y.mean(axis=0, keepdims=True) + mg) ** 2).sum()
print(f"SS blocks = {SSbl:.1f} (df {b - 1}); SS treatments = {SStr:.1f} (df {t - 1}); SS error = {SSe:.2f} (df {(b - 1) * (t - 1)})")
F_with = (SStr / (t - 1)) / (SSe / ((b - 1) * (t - 1)))
F_without = (SStr / (t - 1)) / ((SSbl + SSe) / (b * t - t))
print(f"treatment F with blocks    = {F_with:.2f} (p = {stats.f.sf(F_with, t - 1, (b - 1) * (t - 1)):.4f})")
print(f"treatment F without blocks = {F_without:.2f} (p = {stats.f.sf(F_without, t - 1, b * t - t):.4f})")
```
<!--output-->
```text
SS blocks = 800.7 (df 2); SS treatments = 60.3 (df 3); SS error = 2.67 (df 6)
treatment F with blocks    = 45.25 (p = 0.0002)
treatment F without blocks = 0.20 (p = 0.8933)
```

### Solution 8.6

$\text{effect}(A)=\frac{(30+15)-(20+25)}{2}=0$; $\text{effect}(B)=\frac{(25+15)-(20+30)}{2}=-5$; $\text{AB}=\frac{(15-25)-(30-20)}{2}=-10$. The main effect of A is zero **because two effects of opposite sign cancel out**: A **raises** the response by $10$ when B is low ($20\to30$) and **lowers** it by $10$ when B is high ($25\to15$). A therefore has a major influence, but it **depends** on B: this is exactly the trap of an interaction that cancels a main effect. The best setting is $(A+,B-)$, with $30$.

```python
m = {("-", "-"): 20, ("+", "-"): 30, ("-", "+"): 25, ("+", "+"): 15}
eff_A = ((m[("+", "-")] + m[("+", "+")]) - (m[("-", "-")] + m[("-", "+")])) / 2
eff_B = ((m[("-", "+")] + m[("+", "+")]) - (m[("-", "-")] + m[("+", "-")])) / 2
eff_AB = ((m[("+", "+")] - m[("-", "+")]) - (m[("+", "-")] - m[("-", "-")])) / 2
print("A =", eff_A, "; B =", eff_B, "; AB =", eff_AB, "; best setting:", max(m, key=m.get))
```
<!--output-->
```text
A = 0.0 ; B = -5.0 ; AB = -10.0 ; best setting: ('+', '-')
```

### Solution 8.7

Mean $=116/8=14.5$. Effects (contrast / 4):

- $A=(14+20+15+21-10-12-11-13)/4=24/4=6$;
- $B=(12+20+13+21-10-14-11-15)/4=16/4=4$;
- $C=(11+15+13+21-10-14-12-20)/4=4/4=1$;
- $AB$, with $+$ signs for $(1),ab,c,abc$: $(10+20+11+21-14-12-15-13)/4=8/4=2$;
- $AC=BC=ABC=0$.

The nonzero effects are therefore A, B, C and AB, with $A>B>AB>C$.

```python
def yates(y):
    col = np.array(y, float)
    for _ in range(int(np.log2(len(y)))):
        col = np.concatenate([col[0::2] + col[1::2], col[1::2] - col[0::2]])
    return col

y = [10, 14, 12, 20, 11, 15, 13, 21]
contr = yates(y)
names = ["I", "A", "B", "AB", "C", "AC", "BC", "ABC"]
print({name: float(v) for name, v in zip(names, np.round(np.r_[contr[0] / 8, contr[1:] / 4], 2))})
```
<!--output-->
```text
{'I': 14.5, 'A': 6.0, 'B': 4.0, 'AB': 2.0, 'C': 1.0, 'AC': 0.0, 'BC': 0.0, 'ABC': 0.0}
```

### Solution 8.8

(a) $N=8r$, so the standard error of an effect is $\text{SE}=2\sigma/\sqrt{8r}=6/\sqrt{8r}$. (b) With the normal approximation, a power of 80% requires $\Delta/\text{SE}\approx1.96+0.84=2.8$, so $\text{SE}\le4/2.8=1.43$ and $8r\ge(6/1.43)^2\approx17.6$, hence $r\ge2.2$: about **3 replicates**. (c) With the Student distribution, which has few degrees of freedom when $r$ is small (8 for $r=2$), a little more margin is needed. The exact calculation confirms what the approximation announces:

```python
sigma, delta = 3.0, 4.0
for r in (2, 3, 4):
    N = 8 * r
    dof = N - 8
    se = 2 * sigma / np.sqrt(N)
    threshold = stats.t.ppf(0.975, dof)
    power = stats.nct.sf(threshold, dof, delta / se) + stats.nct.cdf(-threshold, dof, delta / se)
    print(f"r = {r}: N = {N}, SE = {se:.3f}, df = {dof}, power = {power:.3f}")
```
<!--output-->
```text
r = 2: N = 16, SE = 1.500, df = 8, power = 0.648
r = 3: N = 24, SE = 1.225, df = 16, power = 0.865
r = 4: N = 32, SE = 1.061, df = 24, power = 0.951
```

The power is $65\%$ for $r=2$, $86.5\%$ for $r=3$ and $95\%$ for $r=4$: the 80% threshold is reached from $r=3$ (24 runs), as the normal approximation announced. The Student distribution, which accounts for the small number of degrees of freedom of the pure error, makes the exact calculation a little more demanding for small values of $r$.

### Solution 8.9

(a) $D=ABC\Rightarrow I=ABCD$. A single word of 4 letters: **resolution IV**. $AB=AB\cdot ABCD=CD$. (b) $D=AB\Rightarrow I=ABD$ (a word of 3 letters): **resolution III**; $AB=AB\cdot ABD=D$: the AB interaction is confounded with the **main effect of D**, which is the worst case; moreover, $A=BD$ and $B=AD$. (c) The first one: for the same number of runs, resolution IV guarantees that the main effects are confounded only with three-factor interactions; resolution III confounds them with two-factor interactions, which are often not negligible.

```python
def product(u, v):
    return "".join(sorted(set(u) ^ set(v)))
for gen, words in [("D = ABC", ["ABCD"]), ("D = AB", ["ABD"])]:
    print(f"{gen}: I = {' = '.join(words)}; resolution {min(len(w) for w in words)}; "
          f"AB = {' = '.join(product('AB', w) for w in words)}; A = {' = '.join(product('A', w) for w in words)}")
```
<!--output-->
```text
D = ABC: I = ABCD; resolution 4; AB = CD; A = BCD
D = AB: I = ABD; resolution 3; AB = D; A = BD
```

### Solution 8.10

(a) The generating words: $E=ABC\Rightarrow I=ABCE$; $F=BCD\Rightarrow I=BCDF$. Their product is also a word: $ABCE\cdot BCDF=A\,D\,E\,F$ (the shared letters B and C cancel). Complete relation: $I=ABCE=BCDF=ADEF$. (b) Words of length 4, 4 and 4: **resolution IV**. (c) $A=A\cdot ABCE=BCE$; $A\cdot BCDF=ABCDF$; $A\cdot ADEF=DEF$: $A=BCE=ABCDF=DEF$ (effects of order 3 or more: **A is clear**). $AB=CE=ACDF=BDEF$. (d) No: $AB$ is confounded with $CE$ (through the word $ABCE$): at resolution IV, some two-factor interactions are confounded with each other; to separate them, we would need a resolution V design (more runs) or a well-chosen fold-over.

```python
words = ["ABCE", "BCDF", product("ABCE", "BCDF")]
print("defining relation: I = " + " = ".join(words))
for e in ["A", "AB"]:
    print(f"{e} = " + " = ".join(product(e, w) for w in words))
```
<!--output-->
```text
defining relation: I = ABCE = BCDF = ADEF
A = BCE = ABCDF = DEF
AB = CE = ACDF = BDEF
```

### Solution 8.11

(a) $b=(4,2)^\top$ and $B=\begin{pmatrix}-3&0.5\\0.5&-1\end{pmatrix}$ (the cross term $1\cdot x_1x_2$ is split into $0.5+0.5$). $\det B=3-0.25=2.75$ and $B^{-1}=\frac1{2.75}\begin{pmatrix}-1&-0.5\\-0.5&-3\end{pmatrix}$, so $B^{-1}b=\frac1{2.75}(-5,-8)^\top$ and $x_s=-\tfrac12B^{-1}b\approx(0.909,\ 1.455)$. The predicted response is
$$\hat y_s=70+\tfrac12b^\top x_s=70+\tfrac12(4\times0.909+2\times1.455)\approx73.27.$$

(b) The trace of $B$ is $-4$ and its determinant $2.75>0$: the eigenvalues are $\frac{-4\pm\sqrt{16-11}}{2}\approx-0.88$ and $-3.12$, **both negative**: it is a **maximum**.

(c) The distance from the center is $\sqrt{0.909^2+1.455^2}\approx1.72$, **greater** than the radius $\sqrt2\approx1.41$ of the axial points: the peak is **outside the experimental region**. This is an extrapolation: we should not trust it, but move the design in that direction and start again.

```python
b2 = np.array([4.0, 2.0])
B2 = np.array([[-3.0, 0.5], [0.5, -1.0]])
xs = -0.5 * np.linalg.solve(B2, b2)
print("stationary point:", xs.round(3), "; response:", round(70 + 0.5 * b2 @ xs, 2))
print("eigenvalues of B:", np.linalg.eigvalsh(B2).round(2))
print(f"distance from the center = {np.linalg.norm(xs):.2f}; radius of the region (axial points) = {np.sqrt(2):.2f}")
```
<!--output-->
```text
stationary point: [0.909 1.455] ; response: 73.27
eigenvalues of B: [-3.12 -0.88]
distance from the center = 1.72; radius of the region (axial points) = 1.41
```

### Solution 8.12

In a completely randomized design, each unit comes from a different block: the variability between blocks (standard deviation 30) adds to the noise (10), giving a standard deviation of $\sqrt{30^2+10^2}\approx31.6$ per unit. The standard error of the difference between two means of 6 units is $31.6\sqrt{2/6}\approx18.3$, for an effect of $15$: the signal-to-noise ratio is about $0.8$ and the test has little power. In the block design, the **difference** between the two treatments within the same block removes the block effect: the standard deviation of one difference is $10\sqrt2\approx14.1$, and the standard error of the mean of the 6 differences is $14.1/\sqrt6\approx5.8$, a signal-to-noise ratio of $2.6$: much better. The simulation puts figures on it.

```python
rng = np.random.default_rng(90)
effect, sig, sig_block, n_per_treat, n_sim = 15.0, 10.0, 30.0, 6, 3000
rej_crd, rej_blocks = 0, 0
for _ in range(n_sim):
    # (a) completely randomized design: 12 units, each with ITS OWN block effect (independent)
    y1 = rng.normal(0, sig_block, n_per_treat) + rng.normal(0, sig, n_per_treat)
    y2 = effect + rng.normal(0, sig_block, n_per_treat) + rng.normal(0, sig, n_per_treat)
    rej_crd += stats.ttest_ind(y2, y1).pvalue < 0.05
    # (b) block design: 6 blocks, one unit of each treatment per block (the block effect is SHARED)
    blocks = rng.normal(0, sig_block, n_per_treat)
    z1 = blocks + rng.normal(0, sig, n_per_treat)
    z2 = blocks + effect + rng.normal(0, sig, n_per_treat)
    rej_blocks += stats.ttest_rel(z2, z1).pvalue < 0.05
print(f"power, completely randomized design (Student, 6 against 6): {rej_crd / n_sim:.3f}")
print(f"power, block design (paired Student, 6 blocks)            : {rej_blocks / n_sim:.3f}")
```
<!--output-->
```text
power, completely randomized design (Student, 6 against 6): 0.112
power, block design (paired Student, 6 blocks)            : 0.552
```

Both designs use **the same number of units** (12) and the same effect, but the block design detects it in about 55% of the experiments, against about 11% for the completely randomized design: five times the power, obtained **without a single extra unit**, simply by organizing the experiment. (A trap to avoid: if we applied a two-sample Student test to data **paired by a shared block**, we would be treating correlated measurements as independent; the test would become too conservative, with a power even below its 5% level. That is an error of analysis, not a completely randomized design.)

### Solution 8.13

Sorted absolute values: $0.4$, $0.5$, $0.6$, $0.8$, $1.0$, $8.0$, $12.0$; median $=0.8$, so $s_0=1.5\times0.8=1.2$ and the cutoff is $2.5\,s_0=3.0$. We keep only the $|c|<3$: $0.4$, $0.5$, $0.6$, $0.8$, $1.0$, with median $0.6$: $\text{PSE}=1.5\times0.6=0.9$. With $d=7/3\approx2.33$ degrees of freedom, $t_{0.975}\approx3.76$ (very large, for want of degrees of freedom): $ME\approx3.39$. The effects $12$ and $8$ far exceed the margin; the other five come nowhere near it: **two active effects**.

```python
c = np.array([12.0, -1.0, 0.5, 8.0, -0.8, 0.4, 0.6])
a = np.abs(c)
s0 = 1.5 * np.median(a)
pse = 1.5 * np.median(a[a < 2.5 * s0])
d = len(c) / 3
ME = stats.t.ppf(0.975, d) * pse
print(f"s0 = {s0:.2f}; PSE = {pse:.2f}; d = {d:.2f}; t = {stats.t.ppf(0.975, d):.2f}; ME = {ME:.2f}")
print("active effects (|c| > ME):", c[a > ME])
```
<!--output-->
```text
s0 = 1.20; PSE = 0.90; d = 2.33; t = 3.76; ME = 3.39
active effects (|c| > ME): [12.  8.]
```
