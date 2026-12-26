# Chapter 5: Survival Analysis — exercises and applications

> 🧭 This workbook chapter goes with chapter 5 of the book (censoring, Kaplan-Meier, Cox, parametric models, competing risks). It contains **six guided applications**, which write the estimators of the chapter by hand and compare them with the libraries, then **thirteen solved exercises**. The data are those of the book: `data/customers.csv` (2,000 customers, simulated) and, for the last application, a competing risks table simulated in the chapter. You should have read sections 5.1 to 5.5 of the book first.

## Setup

The estimators of the chapter are written in `build/tools_ch05.py` (it contains the full code of `kaplan_meier`, `logrank`, `cox_ph`, `test_ph`, `fit_aft`, `cumulative_incidence`, etc.). Each application recalls the idea behind them and uses them; the exercises use them again. Let us start by loading the toolbox and the data.

```python
import sys
sys.path.insert(0, "build")                      # folder of the chapter's toolbox
import numpy as np
import pandas as pd
from scipy import stats
from tools_ch05 import *                         # kaplan_meier, logrank, cox_ph, fit_aft, cumulative_incidence...

c = pd.read_csv("data/customers.csv")
y, d = c["tenure_months"].to_numpy(), c["churn"].to_numpy()       # observed durations and departures of the 2,000 customers
y8 = np.array([3, 5, 6, 8, 10, 12, 14, 14.])                      # the book's eight customers (5.1.1)
d8 = np.array([1, 1, 0, 1, 0, 1, 0, 0])
print(len(c), "customers,", int(d.sum()), "observed departures")
```
<!--output-->
```text
2000 customers, 977 observed departures
```

## Applications

### Application 5.1 — The censoring experiment

*Section 5.1 of the book.* **Goal**: see with your own eyes that the "naive" means are biased, measure the share of losses to follow-up, and estimate a constant departure rate with the censored likelihood.

**Step 1: a controlled experiment.** We simulate 5,000 customers whose true durations we know (Weibull distribution with shape 1.35 and scale 36 months), then we observe them for a random length of time between 6 and 60 months.

```python
from math import gamma

rng = np.random.default_rng(51)
n, k, scale = 5000, 1.35, 36.0
T_true = scale * rng.weibull(k, n)               # complete durations (unknown in practice)
C = rng.uniform(6, 60, n)                        # how long each customer can be observed
yy = np.minimum(T_true, C)                       # what we see
left = (T_true <= C).astype(int)

print(f"share of censored customers              : {100 * (1 - left.mean()):.1f}%")
print(f"TRUE mean duration (exact formula)       : {scale * gamma(1 + 1 / k):.1f} months")
print(f"(1) mean of all the observed durations   : {yy.mean():.1f} months")
print(f"(2) mean of the departed customers only  : {yy[left == 1].mean():.1f} months")
```
<!--output-->
```text
share of censored customers              : 44.8%
TRUE mean duration (exact formula)       : 33.0 months
(1) mean of all the observed durations   : 21.5 months
(2) mean of the departed customers only  : 18.5 months
```

*Reading the result.* Both naive means are far below the truth, and neither gets closer if you add customers: they are biased estimators. *Try this:* observe for 30 to 84 months instead of 6 to 60. What happens to the two means?

**Step 2: where do the censored durations in the file come from?** Observation ends on December 31, 2025. A censored customer whose duration is exactly equal to their possible follow-up is administratively censored; the others are lost to follow-up.

```python
c["signup_date"] = pd.to_datetime(c["signup_date"])
c["possible_followup"] = (pd.Timestamp("2025-12-31") - c["signup_date"]).dt.days / 30.4375

censored = c[c["churn"] == 0]
admin = (censored["tenure_months"] - censored["possible_followup"]).abs() < 0.01
print("administratively censored:", int(admin.sum()), "| lost to follow-up:", int((~admin).sum()))
print("possible follow-up from", round(c["possible_followup"].min(), 1), "to", round(c["possible_followup"].max(), 1), "months")
```
<!--output-->
```text
administratively censored: 660 | lost to follow-up: 363
possible follow-up from 6.0 to 84.0 months
```

**Step 3: the constant departure rate.** For a constant hazard, maximum likelihood gives $\hat\lambda=D/\sum y_i$. Let us check it on the eight customers with an optimizer (the function `exp_log_likelihood` is in the toolbox), then apply it to the 2,000 customers.

```python
from scipy.optimize import minimize_scalar

opt = minimize_scalar(lambda l: -exp_log_likelihood(l, y8, d8), bounds=(1e-4, 1), method="bounded")
print(f"8 customers: λ̂ (optimizer) = {opt.x:.4f} | formula D/Σy = {d8.sum() / y8.sum():.4f}")

lam = d.sum() / y.sum()
se = lam / np.sqrt(d.sum())
print(f"2,000 customers: D = {d.sum()}, exposure = {y.sum():,.0f} customer-months")
print(f"λ̂ = {lam:.5f} per month (95% CI: {lam - 1.96 * se:.5f} to {lam + 1.96 * se:.5f})")
print(f"mean duration 1/λ̂ = {1 / lam:.1f} months | median ln2/λ̂ = {np.log(2) / lam:.1f} months | naive mean: {y.mean():.1f} months")
```
<!--output-->
```text
8 customers: λ̂ (optimizer) = 0.0556 | formula D/Σy = 0.0556
2,000 customers: D = 977, exposure = 46,761 customer-months
λ̂ = 0.02089 per month (95% CI: 0.01958 to 0.02220)
mean duration 1/λ̂ = 47.9 months | median ln2/λ̂ = 33.2 months | naive mean: 23.4 months
```

*Reading the result.* The exponential estimate gives a mean duration of about 48 months, more than double the naive mean. But it assumes a constant hazard: the book (5.2.2) shows that Kaplan-Meier does not confirm this, and the test in application 5.5 will clearly reject it.

### Application 5.2 — Kaplan-Meier written by hand

*Sections 5.2.1 to 5.2.4 and 5.2.7 of the book.* **Goal**: build the Kaplan-Meier estimator, compare it with `statsmodels` and R, and give its uncertainty and two summaries: the median and the restricted mean survival time.

**Step 1: the eight customers.** At each departure time, the table gives the risk set $n_j$, the departures $d_j$ and the cumulative survival. The toolbox function `kaplan_meier(y, d)` returns the times, the numbers at risk, the departures, the survival and the Greenwood sum.

```python
print(km_table(y8, d8).to_string(index=False))
tj8, n8, dj8, S8, gw8 = kaplan_meier(y8, d8)
print("survival at the departure times:", S8.round(4))
```
<!--output-->
```text
 t_j  n_j (at risk)  d_j (departures)  censored at t_j  d_j/n_j  S(t_j)  Greenwood sum
 3.0              8                 1                0   0.1250   0.875         0.0179
 5.0              7                 1                0   0.1429   0.750         0.0417
 8.0              5                 1                0   0.2000   0.600         0.0917
12.0              3                 1                0   0.3333   0.400         0.2583
survival at the departure times: [0.875 0.75  0.6   0.4  ]
```

*Reading the result.* We find the values of the book again: 0.875, 0.75, 0.6, then 0.4. The censored customers leave the risk set without moving the curve.

**Step 2: the 2,000 customers, compared with `statsmodels`.**

```python
from statsmodels.duration.survfunc import SurvfuncRight

tj, n, dj, S, gw = kaplan_meier(y, d)
sf = SurvfuncRight(y, d)
print(f"{'months':>6} {'by hand':>10} {'statsmodels':>12} {'Greenwood SE':>13} {'statsmodels SE':>15}")
for t in (12, 24, 36, 48, 60):
    i = np.searchsorted(sf.surv_times, t, side="right") - 1
    s = surv_at(t, tj, S)
    print(f"{t:>6} {s:>10.5f} {sf.surv_prob[i]:>12.5f} {s * np.sqrt(surv_at(t, tj, gw, before=0.0)):>13.5f} {sf.surv_prob_se[i]:>15.5f}")
```
<!--output-->
```text
months    by hand  statsmodels  Greenwood SE  statsmodels SE
    12    0.82519      0.82519       0.00888         0.00888
    24    0.63376      0.63376       0.01211         0.01211
    36    0.45275      0.45275       0.01396         0.01396
    48    0.30758      0.30758       0.01498         0.01498
    60    0.24754      0.24754       0.01558         0.01558
```

And with the reference tool of the field, the R package `survival`:

```r
library(survival)
customers <- read.csv("data/customers.csv")
km_all <- survfit(Surv(tenure_months, churn) ~ 1, data = customers)
print(summary(km_all, times = c(12, 24, 36, 48, 60)))
```
<!--output-->
```text
Call: survfit(formula = Surv(tenure_months, churn) ~ 1, data = customers)

 time n.risk n.event survival std.err lower 95% CI upper 95% CI
   12   1378     323    0.825 0.00888        0.808        0.843
   24    814     286    0.634 0.01211        0.610        0.658
   36    416     200    0.453 0.01396        0.426        0.481
   48    186     111    0.308 0.01498        0.280        0.338
   60     96      31    0.248 0.01558        0.219        0.280
```

*Reading the result.* The three sources give the same curve and the same standard errors. Notice R's `n.risk` column: at 60 months, 96 customers are still under observation, against 1,378 at 12 months.

**Step 3: the confidence intervals.** Three constructions (plain, log, log-log), at 36 and 60 months, then for the eight customers:

```python
for t in (36, 60):
    s, plain, log_, loglog = intervals(t, tj, S, gw)
    print(f"t = {t}: S = {s:.4f} | plain [{plain[0]:.4f}, {plain[1]:.4f}] | log [{log_[0]:.4f}, {log_[1]:.4f}] | log-log [{loglog[0]:.4f}, {loglog[1]:.4f}]")
s8, plain8, log8, ll8 = intervals(12, tj8, S8, gw8)
print(f"8 customers, t = 12: S = {s8:.2f} | plain [{plain8[0]:.2f}, {plain8[1]:.2f}] | log-log [{ll8[0]:.2f}, {ll8[1]:.2f}]")
```
<!--output-->
```text
t = 36: S = 0.4528 | plain [0.4254, 0.4801] | log [0.4262, 0.4810] | log-log [0.4252, 0.4799]
t = 60: S = 0.2475 | plain [0.2170, 0.2781] | log [0.2188, 0.2800] | log-log [0.2176, 0.2786]
8 customers, t = 12: S = 0.40 | plain [0.00, 0.80] | log-log [0.07, 0.73]
```

*Reading the result.* With 2,000 customers, the three intervals are almost identical. With eight customers, the plain interval is huge (from almost 0 to 0.80); the log-log one is more reasonable.

**Step 4: median and restricted mean survival time.**

```python
z = 1.959964
S_low, S_high = S * np.exp(-z * np.sqrt(gw)), S * np.exp(z * np.sqrt(gw))      # "log" band
print(f"median: {tj[S <= 0.5][0]:.2f} months; 95% CI [{tj[S_low <= 0.5][0]:.1f}, {tj[S_high <= 0.5][0]:.1f}]")
print("restricted mean survival time, 8 customers, tau = 14:", round(rmst(tj8, S8, 14), 2), "months")
for tau in (24, 36, 60):
    print(f"2,000 customers, tau = {tau}: {rmst(tj, S, tau):.2f} months")
```
<!--output-->
```text
median: 32.45 months; 95% CI [29.9, 34.2]
restricted mean survival time, 8 customers, tau = 14: 10.2 months
2,000 customers, tau = 24: 19.76 months
2,000 customers, tau = 36: 26.19 months
2,000 customers, tau = 60: 33.94 months
```

**Step 5: what if the losses to follow-up were departures? (sensitivity analysis)** We recount as departures the customers censored before the end of the study: this is the worst case.

```python
c["signup_date"] = pd.to_datetime(c["signup_date"])
followup = (pd.Timestamp("2025-12-31") - c["signup_date"]).dt.days / 30.4375
lost = ((c["churn"] == 0) & (followup - c["tenure_months"] > 0.01)).to_numpy()
tj_p, _, _, S_p, _ = kaplan_meier(y, np.where(lost, 1, d))          # losses to follow-up recounted as departures
print("lost to follow-up:", int(lost.sum()))
for t in (12, 24, 36):
    print(f"{t:>3} months: non-informative censoring {surv_at(t, tj, S):.3f} | worst case {surv_at(t, tj_p, S_p):.3f}")
```
<!--output-->
```text
lost to follow-up: 363
 12 months: non-informative censoring 0.825 | worst case 0.753
 24 months: non-informative censoring 0.634 | worst case 0.526
 36 months: non-informative censoring 0.453 | worst case 0.341
```

*Reading the result.* At 36 months, survival goes from 0.45 to 0.34 in the worst case: the assumption of non-informative censoring weighs more than the statistical uncertainty.

### Application 5.3 — Comparing groups, and the late entry trap

*Sections 5.2.5 and 5.2.6 of the book.* **Goal**: write the log-rank test, compare it with the software, correct for multiple comparisons and measure the effect of late entry.

**Step 1: the log-rank test on the eight customers.** Imagine that C, E, F and G received the offer. `logrank(y, d, group)` returns the observed and expected departures, the $\chi^2$, its degrees of freedom and the p-value.

```python
group8 = np.array(["without", "without", "with", "without", "with", "with", "with", "without"])      # customers A to H
O8, E8, chi8, df8, p8 = logrank(y8, d8, group8)
print(f"observed {O8} | expected {E8.round(3)} | chi2 = {chi8:.2f} | p = {p8:.3f}")
```
<!--output-->
```text
observed [1. 3.] | expected [2.338 1.662] | chi2 = 1.87 | p = 0.171
```

**Step 2: the welcome offer on the 2,000 customers, with three tools.**

```python
from statsmodels.duration.survfunc import survdiff

O, E, chi2, df, p = logrank(y, d, c["welcome_offer"])
print(f"by hand    : observed {O.astype(int)}, expected {E.round(1)}, chi2 = {chi2:.2f}, p = {p:.1e}")
print("statsmodels: chi2 = %.2f, p = %.1e" % survdiff(y, d, c["welcome_offer"]))
```
<!--output-->
```text
by hand    : observed [528 449], expected [435.6 541.4], chi2 = 35.54, p = 2.5e-09
statsmodels: chi2 = 35.54, p = 2.5e-09
```

```r
print(survdiff(Surv(tenure_months, churn) ~ welcome_offer, data = customers))
```
<!--output-->
```text
Call:
survdiff(formula = Surv(tenure_months, churn) ~ welcome_offer, 
    data = customers)

                   N Observed Expected (O-E)^2/E (O-E)^2/V
welcome_offer=0  985      528      436      19.6      35.5
welcome_offer=1 1015      449      541      15.8      35.5

 Chisq= 35.5  on 1 degrees of freedom, p= 3e-09 
```

**Step 3: three channels, then pairwise comparisons with the Holm correction.**

```python
O3, E3, chi3, df3, p3 = logrank(y, d, c["acquisition_channel"])
print(f"3 channels: chi2 = {chi3:.1f} with {df3} df, p = {p3:.1e}")

pairs = [("Shop", "Social"), ("Shop", "Website"), ("Website", "Social")]
raw = []
for a, b in pairs:
    m = c["acquisition_channel"].isin([a, b]).to_numpy()
    raw.append(logrank(y[m], d[m], c["acquisition_channel"].to_numpy()[m])[4])
holm, current = np.empty(3), 0.0
for rank, i in enumerate(np.argsort(raw)):
    current = max(current, min(1.0, (3 - rank) * raw[i]))       # (m - rank) x p, then an increasing sequence
    holm[i] = current
print(pd.DataFrame({"comparison": [f"{a} / {b}" for a, b in pairs], "raw p": raw, "Holm p": holm}).to_string(index=False, float_format=lambda x: f"{x:.2e}"))
```
<!--output-->
```text
3 channels: chi2 = 55.0 with 2 df, p = 1.1e-12
      comparison    raw p   Holm p
   Shop / Social 5.27e-13 1.58e-12
  Shop / Website 8.61e-04 8.61e-04
Website / Social 3.02e-05 6.05e-05
```

**Step 4: other weightings of the log-rank test.**

```python
for name, w, kw in [("log-rank", None, {}), ("Gehan-Breslow", "gb", {}), ("Tarone-Ware", "tw", {}), ("Fleming-Harrington p=1", "fh", {"fh_p": 1})]:
    chi, pv = survdiff(y, d, c["welcome_offer"], weight_type=w, **kw)
    print(f"{name:<24} chi2 = {chi:6.2f}   p = {pv:.1e}")
```
<!--output-->
```text
log-rank                 chi2 =  35.54   p = 2.5e-09
Gehan-Breslow            chi2 =  31.45   p = 2.0e-08
Tarone-Ware              chi2 =  35.12   p = 3.1e-09
Fleming-Harrington p=1   chi2 =  34.98   p = 3.3e-09
```

**Step 5: late entry.** 6,000 customers with Weibull durations are recorded only when they join the loyalty program (uniform between 0 and 30 months after the first purchase), if they are still customers. Ignoring this rule overestimates survival; `kaplan_meier(..., entry=...)` respects it.

```python
rng = np.random.default_rng(52)
N = 6000
T = 36 * rng.weibull(1.35, N)                    # true durations
E = rng.uniform(0, 30, N)                        # joining date (months after the first purchase)
seen = T > E                                     # only customers still there when they join are recorded
Tv, Ev = T[seen], E[seen]
Cv = Ev + rng.uniform(6, 60, seen.sum())         # end of observation, after joining
Yv, Dv = np.minimum(Tv, Cv), (Tv <= Cv).astype(int)

tj_n, _, _, S_n, _ = kaplan_meier(Yv, Dv)                       # late entries ignored
tj_c, _, _, S_c, _ = kaplan_meier(Yv, Dv, entry=Ev)              # late entries taken into account
sf_e = SurvfuncRight(Yv, Dv, entry=Ev)
print("customers seen:", int(seen.sum()), "out of", N)
print(f"{'months':>6} {'true S(t)':>11} {'ignored':>9} {'with entry':>12} {'statsmodels':>12}")
for t in (6, 12, 24, 36):
    i = np.searchsorted(sf_e.surv_times, t, side="right") - 1
    print(f"{t:>6} {np.exp(-(t / 36) ** 1.35):>11.3f} {surv_at(t, tj_n, S_n):>9.3f} {surv_at(t, tj_c, S_c):>12.3f} {sf_e.surv_prob[i]:>12.3f}")
```
<!--output-->
```text
customers seen: 4417 out of 6000
months   true S(t)   ignored   with entry  statsmodels
     6       0.915     0.988        0.913        0.913
    12       0.797     0.940        0.804        0.804
    24       0.561     0.759        0.577        0.577
    36       0.368     0.490        0.365        0.365
```

*Reading the result.* Ignoring the entry time gives 0.76 at 24 months when the truth is 0.56. Taking it into account brings us within two points of the truth.

### Application 5.4 — The Cox model by hand

*Section 5.3 of the book.* **Goal**: compute the partial likelihood, maximize it with Newton-Raphson, fit Cox on the 2,000 customers, test the proportionality of the hazards and predict curves.

**Step 1: Newton-Raphson on the eight customers.** The function `score_info(beta, y, d, x)` computes the score $U(\beta)$ and the information $I(\beta)$ of one covariate. We assume that C, E, F and G received the offer.

```python
x8 = np.array([0, 0, 1, 0, 1, 1, 1, 0], float)            # 1 = received the offer

U0, I0 = score_info(0.0, y8, d8, x8)
print(f"at beta = 0: U = {U0:.4f}, I = {I0:.4f}, U²/I = {U0 ** 2 / I0:.3f} (log-rank chi2 of the eight customers: 1.87)")
beta = 0.0
for it in range(5):                                        # Newton-Raphson: beta <- beta + U/I
    U, I = score_info(beta, y8, d8, x8)
    beta += U / I
    print(f"iteration {it + 1}: beta = {beta:8.5f}")
print("estimated hazard ratio:", round(np.exp(beta), 3))
```
<!--output-->
```text
at beta = 0: U = -1.3381, I = 0.9571, U²/I = 1.871 (log-rank chi2 of the eight customers: 1.87)
iteration 1: beta = -1.39804
iteration 2: beta = -1.45965
iteration 3: beta = -1.46056
iteration 4: beta = -1.46057
iteration 5: beta = -1.46057
estimated hazard ratio: 0.232
```

*Reading the result.* The score statistic at $\beta=0$ equals the log-rank $\chi^2$ (1.87), and the method converges in four iterations.

**Step 2: the 2,000 customers.** `cox_ph(y, d, X)` maximizes the partial likelihood (Breslow's method for ties) and returns the coefficients and their covariance matrix.

```python
X = pd.get_dummies(c[["welcome_offer", "age", "acquisition_channel"]], drop_first=True, dtype=float)
fit = cox_ph(y, d, X.to_numpy())
se = np.sqrt(np.diag(fit["cov"]))
table = pd.DataFrame({"coef": fit["beta"], "SE": se, "HR": np.exp(fit["beta"]),
                      "HR low": np.exp(fit["beta"] - 1.96 * se), "HR high": np.exp(fit["beta"] + 1.96 * se)}, index=X.columns)
print(table.round(4).to_string())
```
<!--output-->
```text
                               coef      SE      HR  HR low  HR high
welcome_offer               -0.4061  0.0645  0.6662  0.5871   0.7561
age                         -0.0136  0.0030  0.9865  0.9806   0.9924
acquisition_channel_Social   0.6351  0.0842  1.8872  1.6002   2.2256
acquisition_channel_Website  0.3258  0.0887  1.3851  1.1641   1.6481
```

Comparison with `statsmodels` and with R:

```python
from statsmodels.duration.hazard_regression import PHReg

ph = PHReg(y, X, status=d, ties="breslow").fit()
print("statsmodels:", np.round(ph.params, 5))
print("by hand    :", np.round(fit["beta"], 5))
```
<!--output-->
```text
statsmodels: [-0.40612 -0.01363  0.63508  0.3258 ]
by hand    : [-0.40612 -0.01363  0.63508  0.3258 ]
```

```r
customers$acquisition_channel <- factor(customers$acquisition_channel, levels = c("Shop", "Social", "Website"))
cox_r <- coxph(Surv(tenure_months, churn) ~ welcome_offer + age + acquisition_channel, data = customers, ties = "breslow")
print(round(summary(cox_r)$coefficients[, c("coef", "se(coef)")], 5))
```
<!--output-->
```text
                               coef se(coef)
welcome_offer              -0.40612  0.06454
age                        -0.01363  0.00304
acquisition_channelSocial   0.63508  0.08415
acquisition_channelWebsite  0.32580  0.08869
```

**Step 3: the proportionality of the hazards.** `test_ph` computes the Grambsch-Therneau score test (time is replaced by its rank) for each variable and globally.

```python
chi2_j, chi2_glob = test_ph(y, d, X.to_numpy(), fit)
res_ph = pd.DataFrame({"chi2": chi2_j, "p": stats.chi2.sf(chi2_j, 1)}, index=X.columns)
res_ph.loc["GLOBAL (4 df)"] = [chi2_glob, stats.chi2.sf(chi2_glob, 4)]
print(res_ph.round(4).to_string())
```
<!--output-->
```text
                               chi2       p
welcome_offer                0.5588  0.4548
age                          0.7292  0.3931
acquisition_channel_Social   2.2063  0.1375
acquisition_channel_Website  0.0146  0.9037
GLOBAL (4 df)                4.9502  0.2924
```

```r
print(cox.zph(cox_r, transform = "rank", terms = FALSE))
```
<!--output-->
```text
                            chisq df    p
welcome_offer              0.5588  1 0.45
age                        0.7292  1 0.39
acquisition_channelSocial  2.2063  1 0.14
acquisition_channelWebsite 0.0146  1 0.90
GLOBAL                     4.9502  4 0.29
```

**Step 4: hazards that cross.** Two groups of 750 customers: a decreasing hazard (Weibull with shape 0.8) for A, an increasing one (shape 1.8) for B. Cox gives a single hazard ratio, and the test exposes the problem.

```python
rng = np.random.default_rng(54)
nn = 1500
g = np.repeat([0, 1], nn // 2)
T = np.where(g == 0, 30 * rng.weibull(0.8, nn), 40 * rng.weibull(1.8, nn))
C = rng.uniform(10, 80, nn)
yc, dc = np.minimum(T, C), (T <= C).astype(int)
Xg = g[:, None].astype(float)

fit_c = cox_ph(yc, dc, Xg)
chi2_c, _ = test_ph(yc, dc, Xg, fit_c)
print(f"HR (B versus A) = {np.exp(fit_c['beta'][0]):.2f} | proportionality test: chi2 = {chi2_c[0]:.1f}, p = {stats.chi2.sf(chi2_c[0], 1):.1e}")
```
<!--output-->
```text
HR (B versus A) = 0.73 | proportionality test: chi2 = 216.3, p = 5.7e-49
```

**Step 5: immortal time bias.** The loyalty card (which has no real effect) is given in month 12 to half of the customers who are still there. Treated as a fixed variable, it seems protective; treated as a time-dependent variable, it is neutral.

```python
rng = np.random.default_rng(53)
N = 3000
T = rng.exponential(1 / 0.03, N)                           # constant hazard, independent of the card
C = rng.uniform(24, 60, N)
Y, D = np.minimum(T, C), (T <= C).astype(int)
card = (Y > 12) & (rng.random(N) < 0.5)                     # card given in month 12 to half of the customers still there

naive = PHReg(Y, card.astype(float)[:, None], status=D, ties="efron").fit()
holders = np.where(card)[0]                                # two episodes for the cardholders: 0 to 12, then 12 to Y
start = np.concatenate([np.zeros(N), np.full(len(holders), 12.0)])
end = np.concatenate([np.where(card, 12.0, Y), Y[holders]])
status = np.concatenate([np.where(card, 0, D), D[holders]])
x_card = np.concatenate([np.zeros(N), np.ones(len(holders))])
right = PHReg(end, x_card[:, None], status=status, entry=start, ties="efron").fit()
print(f"naive analysis  : HR = {np.exp(naive.params[0]):.2f}")
print(f"correct analysis: HR = {np.exp(right.params[0]):.2f}")
```
<!--output-->
```text
naive analysis  : HR = 0.46
correct analysis: HR = 1.03
```

**Step 6: predict survival curves.** The cumulative baseline hazard is estimated with Breslow's method; $S(t\mid x)=\exp[-H_0(t)\,e^{x^\top\beta}]$.

```python
H0 = np.cumsum(fit["dj"] / fit["s0"])                      # cumulative baseline hazard
def predicted_survival(t, x):
    i = np.searchsorted(fit["tj"], t, side="right") - 1
    return float(np.exp(-(H0[i] if i >= 0 else 0.0) * np.exp(np.asarray(x, float) @ fit["beta"])))

profiles = {"A: Social, age 25, without offer": [0, 25, 1, 0], "B: Social, age 25, with offer": [1, 25, 1, 0],
            "C: Shop, age 45, with offer": [1, 45, 0, 0]}            # columns: offer, age, Social, Website
for name, x in profiles.items():
    print(f"{name:<34}", [round(predicted_survival(t, x), 3) for t in (12, 24, 36, 60)])
```
<!--output-->
```text
A: Social, age 25, without offer   [0.711, 0.438, 0.23, 0.069]
B: Social, age 25, with offer      [0.797, 0.577, 0.375, 0.168]
C: Shop, age 45, with offer        [0.912, 0.801, 0.673, 0.487]
```

**Step 7: the concordance index.**

```python
print("concordance index:", round(concordance_index(y, d, X.to_numpy() @ fit["beta"]), 4))
```
<!--output-->
```text
concordance index: 0.6052
```

### Application 5.5 — Parametric models and customer lifetime value

*Section 5.4 of the book.* **Goal**: fit four duration distributions by maximum likelihood, choose with the AIC, then put a figure on customer lifetime value with a sensitivity analysis. **The assumptions about the margin, the discount rate and the cost of the offer are made up**: replace them with your own.

**Step 1: four distributions.** `fit_aft(dist, y, d, X)` maximizes the likelihood of an accelerated failure time model; the first column of `X` is the constant.

```python
Xd = pd.get_dummies(c[["welcome_offer", "age", "acquisition_channel"]], drop_first=True, dtype=float)
Xc = np.column_stack([np.ones(len(c)), Xd.to_numpy()])
names = ["(constant)"] + list(Xd.columns)

fits = {dist: fit_aft(dist, y, d, Xc) for dist in ("weibull", "lognormal", "loglogistic")}
fits["exponential"] = fit_aft("weibull", y, d, Xc, fixed_sigma=1.0)

wb = fits["weibull"]
se_w = np.sqrt(np.diag(wb["cov"]))
print(pd.DataFrame({"gamma": wb["theta"][:-1], "SE": se_w[:-1], "e^gamma": np.exp(wb["theta"][:-1])}, index=names).round(4).to_string())
print("sigma =", round(np.exp(wb["theta"][-1]), 4), "-> shape k =", round(1 / np.exp(wb["theta"][-1]), 4), "| log-likelihood:", round(wb["ll"], 3))
```
<!--output-->
```text
                              gamma      SE  e^gamma
(constant)                   3.5257  0.0970  33.9765
welcome_offer                0.3132  0.0489   1.3678
age                          0.0102  0.0023   1.0102
acquisition_channel_Social  -0.4799  0.0636   0.6188
acquisition_channel_Website -0.2452  0.0671   0.7825
sigma = 0.7563 -> shape k = 1.3223 | log-likelihood: -4657.378
```

```r
w_r <- survreg(Surv(tenure_months, churn) ~ welcome_offer + age + acquisition_channel, data = customers, dist = "weibull")
print(round(summary(w_r)$table, 4))
```
<!--output-->
```text
                             Value Std. Error        z     p
(Intercept)                 3.5257     0.0970  36.3418 0e+00
welcome_offer               0.3132     0.0489   6.4037 0e+00
age                         0.0102     0.0023   4.4328 0e+00
acquisition_channelSocial  -0.4799     0.0636  -7.5472 0e+00
acquisition_channelWebsite -0.2452     0.0671  -3.6565 3e-04
Log(scale)                 -0.2794     0.0253 -11.0435 0e+00
```

**Step 2: choose the distribution.**

```python
rows = [{"distribution": dist, "parameters": r["k"], "log-likelihood": round(r["ll"], 2), "AIC": round(2 * r["k"] - 2 * r["ll"], 2)} for dist, r in fits.items()]
print(pd.DataFrame(rows).sort_values("AIC").to_string(index=False))
lr = 2 * (fits["weibull"]["ll"] - fits["exponential"]["ll"])
print(f"exponential versus Weibull: chi2 = {lr:.1f} (1 df), p = {stats.chi2.sf(lr, 1):.1e}")
```
<!--output-->
```text
distribution  parameters  log-likelihood     AIC
     weibull           6        -4657.38 9326.76
 loglogistic           6        -4663.73 9339.45
   lognormal           6        -4697.20 9406.40
 exponential           5        -4710.58 9431.17
exponential versus Weibull: chi2 = 106.4 (1 df), p = 6.0e-25
```

**Step 3: conversion to Cox.** For the Weibull, $\beta=-\gamma/\sigma$: the converted coefficients should be close to those of application 5.4.

```python
sigma = np.exp(wb["theta"][-1])
print(pd.DataFrame({"converted Weibull": -wb["theta"][1:-1] / sigma, "Cox (application 5.4)": fit["beta"]}, index=names[1:]).round(4).to_string())
```
<!--output-->
```text
                             converted Weibull  Cox (application 5.4)
welcome_offer                          -0.4141                -0.4061
age                                    -0.0135                -0.0136
acquisition_channel_Social              0.6346                 0.6351
acquisition_channel_Website             0.3242                 0.3258
```

**Step 4: customer lifetime value.** A margin of \$6 per month and per active customer, a discount rate of 1% per month, a horizon of 240 months (assumptions). The survival of the Weibull model is averaged over each group.

```python
monthly_margin, rate, months = 6.0, 0.01, np.arange(0, 240)
k_hat = 1 / sigma
lam = np.exp(Xc @ wb["theta"][:-1])                         # scale e^{x gamma} of each customer

def S_group(mask):
    return np.array([np.mean(np.exp(-(t / lam[mask]) ** k_hat)) for t in months])

groups = {"all": np.ones(len(c), bool), "without offer": (c["welcome_offer"] == 0).to_numpy(), "with offer": (c["welcome_offer"] == 1).to_numpy()}
for name, mask in groups.items():
    S_g = S_group(mask)
    print(f"{name:<13} survival at 36 months = {S_g[36]:.3f} | CLV = ${monthly_margin * np.sum(S_g / (1 + rate) ** months):.1f}")
```
<!--output-->
```text
all           survival at 36 months = 0.453 | CLV = $186.1
without offer survival at 36 months = 0.384 | CLV = $165.8
with offer    survival at 36 months = 0.521 | CLV = $205.8
```

**Step 5: does the offer pay for itself?** Net gain $=m\sum_t(S_1-S_0)(1+r)^{-t}-\text{cost}$, depending on the margin and the discount rate.

```python
S0, S1 = S_group(groups["without offer"]), S_group(groups["with offer"])
offer_cost = 10.0
res = pd.DataFrame({f"margin ${m}": [m * np.sum((S1 - S0) * (1 + r) ** (-months)) - offer_cost for r in (0.005, 0.01, 0.02)] for m in (3, 6, 9)},
                   index=[f"rate {100 * r:.1f}%/month" for r in (0.005, 0.01, 0.02)])
print(res.round(1).to_string())
```
<!--output-->
```text
                 margin $3  margin $6  margin $9
rate 0.5%/month       16.5       42.9       69.4
rate 1.0%/month       10.0       30.0       50.0
rate 2.0%/month        2.4       14.7       27.1
```

*Reading the result.* The net gain is positive in all nine cases, but its size varies by a factor of about 30: the conclusion "the offer pays for itself" is robust, the figure is not.

### Application 5.6 — Competing risks

*Section 5.5 of the book.* **Goal**: estimate the cumulative incidences of two causes of exit (voluntary departure, forced closure), see why "1 − Kaplan-Meier" misleads, and compare the cause-specific model with the Fine and Gray model.

**Step 1: ten customers.** Outcomes: 0 = censored, 1 = voluntary departure, 2 = forced closure.

```python
t10 = np.array([2, 3, 4, 5, 6, 7, 8, 9, 10, 12.])
c10 = np.array([1, 2, 1, 0, 2, 1, 0, 1, 2, 0])
tj10, S10, (F1_10, F2_10) = cumulative_incidence(t10, c10)
print(pd.DataFrame({"t_j": tj10, "S": S10, "F1": F1_10, "F2": F2_10, "S+F1+F2": S10 + F1_10 + F2_10}).round(3).to_string(index=False))

tj_n, S_n, (F1_naive,) = cumulative_incidence(t10, np.where(c10 == 1, 1, 0))       # cause 2 treated as censoring
print(f"naive 1 - KM at t = 9: {1 - S_n[-1]:.3f} | correct incidence F1(9) = {F1_10[5]:.3f}")
```
<!--output-->
```text
 t_j     S    F1    F2  S+F1+F2
 2.0 0.900 0.100 0.000      1.0
 3.0 0.800 0.100 0.100      1.0
 4.0 0.700 0.200 0.100      1.0
 6.0 0.583 0.200 0.217      1.0
 7.0 0.467 0.317 0.217      1.0
 9.0 0.311 0.472 0.217      1.0
10.0 0.156 0.472 0.372      1.0
naive 1 - KM at t = 9: 0.580 | correct incidence F1(9) = 0.472
```

**Step 2: a simulation with a known truth.** 6,000 customers: voluntary departure with a Weibull distribution (shape 1.3), made later by the offer; forced closure at a constant rate of 0.6% per month, multiplied by 2.2 for the Social channel, with no effect of the offer; uniform censoring between 12 and 72 months.

```python
rng = np.random.default_rng(55)
n = 6000
offer = rng.integers(0, 2, n)
social = (rng.random(n) < 0.45).astype(int)
T1 = 40 * np.exp(0.40 * offer) * rng.weibull(1.3, n)       # voluntary departure
T2 = rng.exponential(1 / (0.006 * np.exp(0.8 * social)))   # forced closure
C = rng.uniform(12, 72, n)
t_obs = np.minimum.reduce([T1, T2, C])
cause = np.where(C <= np.minimum(T1, T2), 0, np.where(T1 <= T2, 1, 2))
rc = pd.DataFrame({"duration": t_obs, "cause": cause, "offer": offer, "social": social})
rc.to_csv("data/ch05-competing-risks.csv", index=False)                   # read again by R below
print("outcomes (0 = censored):", rc["cause"].value_counts().sort_index().to_dict())
```
<!--output-->
```text
outcomes (0 = censored): {0: 2079, 1: 2655, 2: 1266}
```

**Step 3: cumulative incidences, estimated in three ways.**

```python
tj, S, (F1, F2) = cumulative_incidence(rc["duration"], rc["cause"])
tj_1, S_1, (F1_naive,) = cumulative_incidence(rc["duration"], np.where(rc["cause"] == 1, 1, 0))
for t in (12, 24, 36, 48):
    i, i1 = np.searchsorted(tj, t, side="right") - 1, np.searchsorted(tj_1, t, side="right") - 1
    print(f"{t:>3} months: S = {S[i]:.3f} | F1 = {F1[i]:.3f} | F2 = {F2[i]:.3f} | naive 1 - KM = {F1_naive[i1]:.3f}")
```
<!--output-->
```text
 12 months: S = 0.762 | F1 = 0.143 | F2 = 0.095 | naive 1 - KM = 0.151
 24 months: S = 0.538 | F1 = 0.299 | F2 = 0.163 | naive 1 - KM = 0.335
 36 months: S = 0.367 | F1 = 0.422 | F2 = 0.211 | naive 1 - KM = 0.494
 48 months: S = 0.251 | F1 = 0.514 | F2 = 0.235 | naive 1 - KM = 0.627
```

```r
library(cmprsk)
rc <- read.csv("data/ch05-competing-risks.csv")
ci <- cuminc(rc$duration, rc$cause)
print(round(timepoints(ci, c(12, 24, 36, 48))$est, 4))
```
<!--output-->
```text
        12     24     36     48
1 1 0.1428 0.2993 0.4217 0.5141
1 2 0.0948 0.1629 0.2109 0.2350
```

```python
from lifelines import AalenJohansenFitter

aj1 = AalenJohansenFitter(calculate_variance=False, seed=1).fit(rc["duration"], rc["cause"], event_of_interest=1)
print([round(float(aj1.cumulative_density_.loc[:t].iloc[-1, 0]), 4) for t in (12, 24, 36, 48)])
```
<!--output-->
```text
[0.1428, 0.2993, 0.4217, 0.5141]
```

**Step 4: cause-specific model and Fine and Gray model.**

```python
from statsmodels.duration.hazard_regression import PHReg

for k in (1, 2):
    m = PHReg(rc["duration"], rc[["offer", "social"]], status=(rc["cause"] == k).astype(int), ties="efron").fit()
    print(f"cause {k}: cause-specific HR", {name: round(float(v), 3) for name, v in zip(["offer", "social"], np.exp(m.params))})
```
<!--output-->
```text
cause 1: cause-specific HR {'offer': 0.584, 'social': 0.974}
cause 2: cause-specific HR {'offer': 1.033, 'social': 2.316}
```

```r
cov <- cbind(offer = rc$offer, social = rc$social)
for (k in 1:2) {
  f <- crr(rc$duration, rc$cause, cov, failcode = k, cencode = 0)
  cat("Fine-Gray, cause", k, "\n"); print(round(summary(f)$conf.int[, c(1, 3, 4)], 3))
}
```
<!--output-->
```text
Fine-Gray, cause 1 
       exp(coef)  2.5% 97.5%
offer      0.604 0.560 0.652
social     0.792 0.733 0.855
Fine-Gray, cause 2 
       exp(coef)  2.5% 97.5%
offer      1.219 1.091 1.361
social     2.280 2.036 2.554
```

*Reading the result.* In the cause-specific model, the offer reduces the hazard of voluntary departure (HR ≈ 0.58) and has no effect on that of closure. Yet in the Fine and Gray model, it *increases* the incidence of forced closure (≈ 1.22), through the competition between the two causes. In the same way, Social has no direct effect on voluntary departure, but a subdistribution hazard ratio of 0.79: the customers from this channel are more often removed before they can leave.

## Exercises

The exercises are sorted by difficulty: ⭐ (direct application), ⭐⭐ (requires some reasoning), ⭐⭐⭐ (synthesis). **Try on your own first**, by hand when the exercise asks for it, before reading the solution. The functions of `build/tools_ch05.py` (`kaplan_meier`, `logrank`, `cox_ph`, `test_ph`, `fit_aft`, `cumulative_incidence`, etc.), imported in the setup, are used again in the solutions.

### Exercise 5.1 ⭐ — Censoring and Kaplan-Meier by hand (sections 5.1 and 5.2)

The owner follows six customers: $(4,\text{left})$, $(7,\text{censored})$, $(9,\text{left})$, $(12,\text{left})$, $(15,\text{censored})$, $(20,\text{censored})$ (durations in months). (a) Compute the mean of all the durations, then the mean for the departed customers only. (b) Compute the Kaplan-Meier curve by hand. (c) Give the median survival time. (d) Compute the restricted mean survival time up to 20 months.

### Exercise 5.2 ⭐ — Relations between the functions (section 5.1)

At age $t$ of the relationship (in months), a customer has a hazard $h(t)=0.0008\,t$. (a) Deduce $H(t)$ and $S(t)$. (b) Compute $S(24)$ and the median. (c) Which Weibull distribution is this? Give its mean duration.

### Exercise 5.3 ⭐ — Constant rate (section 5.1)

In a sample, we observe 40 departures for a total exposure of 1,600 customer-months. (a) Estimate the monthly departure rate $\lambda$ (exponential), its standard error and a 95% confidence interval. (b) Estimate $S(24)$ and the mean duration. (c) Test $H_0:\lambda=0.03$ with the Wald test and with the likelihood ratio.

### Exercise 5.4 ⭐⭐ — Greenwood (section 5.2)

Eight customers: $(2,1)$, $(3,1)$, $(3,1)$, $(5,0)$, $(6,1)$, $(8,0)$, $(9,1)$, $(11,0)$ (duration, then 1 = left, 0 = censored). Build the Kaplan-Meier table (with the ties), then give $\hat S(6)$, its Greenwood standard error and its 95% log-log confidence interval.

### Exercise 5.5 ⭐⭐ — Log-rank (section 5.2)

Two groups of five customers. Group A: $(3,1)$, $(6,1)$, $(8,0)$, $(10,1)$, $(12,0)$. Group B: $(5,1)$, $(7,1)$, $(9,1)$, $(11,0)$, $(13,0)$. Compute the log-rank test by hand (a table at the departure times: risk sets, expected departures, variances), conclude, then check with `statsmodels`.

### Exercise 5.6 ⭐⭐ — Restricted mean survival time (section 5.2)

The survival curves of two campaigns are step functions. Campaign A: $S=1$ up to 6 months, $0.8$ on $[6,12)$, $0.5$ on $[12,18)$, $0.3$ afterwards. Campaign B: $S=1$ up to 9 months, $0.9$ on $[9,15)$, $0.7$ on $[15,21)$, $0.6$ afterwards. Compute the restricted mean survival time at 24 months for each campaign, and their difference. What does this number mean?

### Exercise 5.7 ⭐⭐ — Reading a Cox output (section 5.3)

A Cox model gives: welcome offer $\hat\beta=-0.40$ (SE $0.065$), age $\hat\beta=-0.0136$ (SE $0.0030$), Social channel (versus Shop) $\hat\beta=0.635$ (SE $0.084$). (a) For each variable, give the hazard ratio, its 95% CI and the Wald $z$. (b) What is the effect of ten more years of age? (c) What is the hazard ratio of a Social customer *with* the offer versus a Shop customer *without* the offer, at the same age? (d) The survival at 24 months of a reference customer is 0.80: what is it for the same customer with the offer? (e) A Weibull AFT model gives $\hat\gamma_{\text{offer}}=0.35$ with $\hat\sigma=0.74$: what is the equivalent hazard ratio?

### Exercise 5.8 ⭐⭐ — Immortal time bias (section 5.3)

Simulate 2,000 customers whose durations are exponential with a rate of 2% per month (seed 8), censored uniformly between 18 and 48 months. A gift is given in month 6 to half of the customers still present. Estimate the effect of the gift (which has none) (a) by treating "received the gift" as a fixed variable, (b) correctly, with a time-dependent variable. Comment.

### Exercise 5.9 ⭐⭐ — Estimating the Weibull shape in two ways (section 5.4)

For all 2,000 customers (without covariates), estimate the shape $k$ of the Weibull distribution (a) with the Weibull plot: regression of $\ln(-\ln\hat S_{KM})$ on $\ln t$ between 6 and 60 months; (b) by maximum likelihood. Compare, and explain the gap with the value $k=1.35$ used to simulate the data.

### Exercise 5.10 ⭐⭐⭐ — Log-rank and Cox (section 5.3)

(a) Show that the score of the Cox model with one binary variable at $\beta=0$ is $O_1-E_1$. (b) Check numerically, on the 2,000 customers (variable `welcome_offer`), that the score statistic $U^2/I$ is very close to the log-rank $\chi^2$. Why is it not *exactly* equal?

### Exercise 5.11 ⭐⭐⭐ — Deciding: the break-even point (section 5.4)

Go back to the mean survival curves with and without the offer in 5.4.5. The welcome offer now costs \$25 per customer. From what **monthly margin** per active customer does it pay for itself, with a discount rate of 1% per month? And with 2%?

### Exercise 5.12 ⭐⭐⭐ — Competing risks by hand (section 5.5)

Eight customers, durations and causes of exit (0 = censored, 1 = voluntary departure, 2 = forced closure): $(1,1)$, $(2,2)$, $(3,1)$, $(4,0)$, $(5,2)$, $(6,1)$, $(7,0)$, $(9,2)$. Compute by hand the cumulative incidences $\hat F_1$ and $\hat F_2$ (Aalen-Johansen estimator) and the overall survival. Check that $\hat S+\hat F_1+\hat F_2=1$. Compare $\hat F_1$ with "$1-\mathrm{KM}$", where cause 2 is treated as censoring.

### Exercise 5.13 ⭐⭐⭐ — Proportional hazards on real data (section 5.3)

Go back to the Rossi repeat offending data (5.3.9). Apply the score test of proportional hazards from 5.3.5 to each of the seven covariates. Which variables are a problem? What would you do?

## Solutions

### Solution 5.1

(a) Mean of all the durations: $(4+7+9+12+15+20)/6\approx11.17$ months; mean for the departed customers only: $(4+9+12)/3\approx8.33$ months. Both are biased (5.1.1). (b) Departures in months 4, 9 and 12. At 4 months, 6 customers at risk: $5/6=0.833$. At 9 months (the customer censored at 7 is out), 4 customers at risk: $0.833\times3/4=0.625$. At 12 months, 3 customers at risk: $0.625\times2/3=0.417$. (c) The curve goes below 0.5 in month 12: **median = 12 months**. (d) $\mathrm{RMST}(20)=4\times1+5\times0.833+3\times0.625+8\times0.417=4+4.167+1.875+3.333=13.375$ months.

```python
import numpy as np
import pandas as pd
from scipy import stats

y1 = np.array([4, 7, 9, 12, 15, 20.]); d1 = np.array([1, 0, 1, 1, 0, 0])
tj1, n1, dj1, S1_, gw1 = kaplan_meier(y1, d1)
print("mean of all the durations:", round(y1.mean(), 2), "| departed only:", round(y1[d1 == 1].mean(), 2))
print("S at the departure times", tj1, ":", S1_.round(4), "| at risk:", n1)
print("median:", tj1[S1_ <= 0.5][0], "| RMST(20):", round(rmst(tj1, S1_, 20), 3))
```
<!--output-->
```text
mean of all the durations: 11.17 | departed only: 8.33
S at the departure times [ 4.  9. 12.] : [0.8333 0.625  0.4167] | at risk: [6 4 3]
median: 12.0 | RMST(20): 13.375
```

### Solution 5.2

(a) $H(t)=\int_0^t0.0008u\,du=0.0004\,t^2$, so $S(t)=\exp(-0.0004\,t^2)$. (b) $S(24)=\exp(-0.0004\times576)=e^{-0.2304}\approx0.794$; the median satisfies $0.0004\,t^2=\ln2$, so $t=\sqrt{\ln2/0.0004}\approx41.6$ months. (c) A Weibull has $H(t)=(t/\sigma)^k$: we read $k=2$ and $\sigma^{-2}=0.0004$, that is $\sigma=50$ months. The mean duration is $\sigma\,\Gamma(1+1/k)=50\,\Gamma(1.5)\approx44.3$ months.

```python
from math import gamma, log
from scipy.integrate import quad
print("S(24) =", round(np.exp(-0.0004 * 24 ** 2), 4), "| median =", round(np.sqrt(log(2) / 0.0004), 2))
print("mean from the formula:", round(50 * gamma(1.5), 2), "| by integrating S:", round(quad(lambda t: np.exp(-0.0004 * t ** 2), 0, np.inf)[0], 2))
```
<!--output-->
```text
S(24) = 0.7942 | median = 41.63
mean from the formula: 44.31 | by integrating S: 44.31
```

### Solution 5.3

(a) $\hat\lambda=D/E=40/1600=0.025$ per month; $\widehat{se}=\hat\lambda/\sqrt D=0.025/\sqrt{40}\approx0.00395$; 95% CI: $0.025\pm1.96\times0.00395$, that is $[0.0173, 0.0327]$. (b) $\hat S(24)=e^{-0.025\times24}=e^{-0.6}\approx0.549$; mean duration $1/\hat\lambda=40$ months. (c) Wald: $z=(0.025-0.03)/0.00395\approx-1.26$, $p\approx0.21$. Likelihood ratio: $2[\ell(\hat\lambda)-\ell(0.03)]=2[D\ln(\hat\lambda/0.03)-(\hat\lambda-0.03)E]=2[40\ln(0.8333)+8]\approx1.41$, $p\approx0.23$. The two tests reach the same conclusion: **we do not reject** $\lambda=0.03$ (the data are compatible with this rate too).

```python
D, E = 40, 1600
lam = D / E; se = lam / np.sqrt(D)
print(f"lambda = {lam:.4f}, SE = {se:.5f}, 95% CI = [{lam - 1.96 * se:.4f}, {lam + 1.96 * se:.4f}]")
print(f"S(24) = {np.exp(-lam * 24):.4f}, mean duration = {1 / lam:.1f} months")
z = (lam - 0.03) / se
lr = 2 * (D * np.log(lam / 0.03) - (lam - 0.03) * E)
print(f"Wald: z = {z:.3f}, p = {2 * stats.norm.sf(abs(z)):.3f} | likelihood ratio: chi2 = {lr:.3f}, p = {stats.chi2.sf(lr, 1):.3f}")
```
<!--output-->
```text
lambda = 0.0250, SE = 0.00395, 95% CI = [0.0173, 0.0327]
S(24) = 0.5488, mean duration = 40.0 months
Wald: z = -1.265, p = 0.206 | likelihood ratio: chi2 = 1.414, p = 0.234
```

### Solution 5.4

Departures: month 2 (1 departure, 8 at risk: $7/8$), month 3 (2 departures, 7 at risk: $5/7$), month 6 (1 departure, 4 at risk, because the customer censored at 5 is out: $3/4$), month 9 (1 departure, 2 at risk: $1/2$). Hence $\hat S(2)=0.875$, $\hat S(3)=0.875\times5/7=0.625$, $\hat S(6)=0.625\times3/4=0.469$, $\hat S(9)=0.234$. Greenwood: $\sum\frac{d_j}{n_j(n_j-d_j)}=\frac1{8\times7}+\frac2{7\times5}+\frac1{4\times3}=0.0179+0.0571+0.0833=0.1583$; the standard error of $\hat S(6)$ is $0.469\times\sqrt{0.1583}\approx0.187$. Log-log interval: $\hat S^{\exp(\pm1.96\sqrt{G}/|\ln\hat S|)}$ with $1.96\times\sqrt{0.1583}/|\ln0.469|=0.780/0.757=1.03$, hence $[0.469^{2.80}, 0.469^{1/2.80}]\approx[0.12, 0.76]$: a huge interval, for lack of data.

```python
y4 = np.array([2, 3, 3, 5, 6, 8, 9, 11.]); d4 = np.array([1, 1, 1, 0, 1, 0, 1, 0])
tj4, n4, dj4, S4, gw4 = kaplan_meier(y4, d4)
print(pd.DataFrame({"t_j": tj4, "at risk": n4, "departures": dj4, "S": S4.round(4), "Greenwood sum": gw4.round(4)}).to_string(index=False))
s, plain, log_, loglog = intervals(6, tj4, S4, gw4)
print(f"S(6) = {s:.4f}; SE = {s * np.sqrt(surv_at(6, tj4, gw4)):.4f}; log-log CI = [{loglog[0]:.3f}, {loglog[1]:.3f}]")
```
<!--output-->
```text
 t_j  at risk  departures      S  Greenwood sum
 2.0        8           1 0.8750         0.0179
 3.0        7           2 0.6250         0.0750
 6.0        4           1 0.4688         0.1583
 9.0        2           1 0.2344         0.6583
S(6) = 0.4688; SE = 0.1865; log-log CI = [0.120, 0.763]
```

### Solution 5.5

At the departure times 3, 5, 6, 7, 9 and 10, there are respectively $n_j=10,9,8,7,5,4$ customers at risk, of whom $n_{Aj}=5,4,4,3,2,2$ are in group A. Each time has a single departure: $E_{Aj}=n_{Aj}/n_j$ and $V_j=\frac{n_{Aj}}{n_j}(1-\frac{n_{Aj}}{n_j})$. The code gives the details:

```python
y5 = np.array([3, 6, 8, 10, 12, 5, 7, 9, 11, 13.]); d5 = np.array([1, 1, 0, 1, 0, 1, 1, 1, 0, 0])
g5 = np.array(["A"] * 5 + ["B"] * 5)
rows, O1, E1, V1 = [], 0, 0.0, 0.0
for t in np.unique(y5[d5 == 1]):
    n_ = int(np.sum(y5 >= t)); nA = int(np.sum((y5 >= t) & (g5 == "A")))
    dd = int(np.sum((y5 == t) & (d5 == 1))); dA = int(np.sum((y5 == t) & (d5 == 1) & (g5 == "A")))
    e = dd * nA / n_; v = dd * (nA / n_) * (1 - nA / n_) * (n_ - dd) / (n_ - 1)
    rows.append((t, n_, nA, dd, dA, round(e, 4), round(v, 4))); O1 += dA; E1 += e; V1 += v
print(pd.DataFrame(rows, columns=["t_j", "n_j", "n_Aj", "d_j", "departure in A", "E_Aj", "V_j"]).to_string(index=False))
chi5 = (O1 - E1) ** 2 / V1
print(f"O_A = {O1}, E_A = {E1:.3f}, V = {V1:.3f}, chi2 = {chi5:.3f}, p = {stats.chi2.sf(chi5, 1):.3f}")
from statsmodels.duration.survfunc import survdiff
print("statsmodels: chi2 = %.3f, p = %.3f" % survdiff(y5, d5, g5))
```
<!--output-->
```text
 t_j  n_j  n_Aj  d_j  departure in A   E_Aj    V_j
 3.0   10     5    1               1 0.5000 0.2500
 5.0    9     4    1               0 0.4444 0.2469
 6.0    8     4    1               1 0.5000 0.2500
 7.0    7     3    1               0 0.4286 0.2449
 9.0    5     2    1               0 0.4000 0.2400
10.0    4     2    1               1 0.5000 0.2500
O_A = 3, E_A = 2.773, V = 1.482, chi2 = 0.035, p = 0.852
statsmodels: chi2 = 0.035, p = 0.852
```

Group A has 3 departures for 2.77 expected: $\chi^2\approx0.03$, $p\approx0.85$. With ten customers, we cannot conclude anything; this is perfectly normal, and it is the reason why we do not compare groups this small.

### Solution 5.6

$\mathrm{RMST}_A(24)=6\times1+6\times0.8+6\times0.5+6\times0.3=6+4.8+3+1.8=15.6$ months; $\mathrm{RMST}_B(24)=9\times1+6\times0.9+6\times0.7+3\times0.6=9+5.4+4.2+1.8=20.4$ months. The difference is **4.8 months**: on average, over the first 24 months, a customer from campaign B remains a customer 4.8 months longer than a customer from campaign A. Unlike the hazard ratio, this quantity can be interpreted without assuming proportional hazards, and it reads directly in units of time (or, multiplied by the monthly margin, in dollars).

```python
tjA, SA = np.array([6, 12, 18.]), np.array([0.8, 0.5, 0.3])
tjB, SB = np.array([9, 15, 21.]), np.array([0.9, 0.7, 0.6])
print("RMST(24) A:", round(rmst(tjA, SA, 24), 2), "| B:", round(rmst(tjB, SB, 24), 2), "| difference:", round(rmst(tjB, SB, 24) - rmst(tjA, SA, 24), 2))
```
<!--output-->
```text
RMST(24) A: 15.6 | B: 20.4 | difference: 4.8
```

### Solution 5.7

(a) $\mathrm{HR}=e^{\hat\beta}$, CI $=e^{\hat\beta\pm1.96\,se}$, $z=\hat\beta/se$: offer $0.670$ ($[0.590, 0.761]$, $z=-6.15$); age $0.986$ ($[0.981, 0.992]$, $z=-4.53$); Social $1.887$ ($[1.60, 2.22]$, $z=7.56$). (b) $e^{10\times(-0.0136)}\approx0.873$: ten more years reduce the hazard by about 13%. (c) The effects multiply: $e^{-0.40+0.635}=e^{0.235}\approx1.26$ (the Social channel outweighs the offer). (d) $S(t\mid x)=S_0(t)^{\exp(x^\top\beta)}$: $0.80^{0.670}\approx0.861$. (e) $\hat\beta=-\hat\gamma/\hat\sigma=-0.35/0.74\approx-0.473$, that is $\mathrm{HR}=e^{-0.473}\approx0.623$.

```python
b = np.array([-0.40, -0.0136, 0.635]); se_ = np.array([0.065, 0.0030, 0.084])
print(pd.DataFrame({"HR": np.exp(b), "CI low": np.exp(b - 1.96 * se_), "CI high": np.exp(b + 1.96 * se_), "z": b / se_}, index=["offer", "age", "Social"]).round(3).to_string())
print("+10 years:", round(np.exp(10 * b[1]), 3), "| Social with offer / Shop without offer:", round(np.exp(b[0] + b[2]), 3))
print("S(24) with offer:", round(0.80 ** np.exp(b[0]), 3), "| HR from the AFT model:", round(np.exp(-0.35 / 0.74), 3))
```
<!--output-->
```text
           HR  CI low  CI high      z
offer   0.670   0.590    0.761 -6.154
age     0.986   0.981    0.992 -4.533
Social  1.887   1.601    2.225  7.560
+10 years: 0.873 | Social with offer / Shop without offer: 1.265
S(24) with offer: 0.861 | HR from the AFT model: 0.623
```

### Solution 5.8

In analysis (a), the gift is given only to those who **survived** until month 6: they have a guaranteed head start, and the model sees a protective effect that does not exist. In analysis (b), the gift is a variable that goes from 0 to 1 in month 6 (two episodes for the customers concerned), and only the customers **present in month 6** are compared with each other.

```python
from statsmodels.duration.hazard_regression import PHReg

rng = np.random.default_rng(8)
N = 2000
T = rng.exponential(1 / 0.02, N)
C = rng.uniform(18, 48, N)
Y, D = np.minimum(T, C), (T <= C).astype(int)
gift = (Y > 6) & (rng.random(N) < 0.5)
naive = PHReg(Y, gift.astype(float)[:, None], status=D, ties="efron").fit()
holders = np.where(gift)[0]
start = np.concatenate([np.zeros(N), np.full(len(holders), 6.0)])
end = np.concatenate([np.where(gift, 6.0, Y), Y[holders]])
status = np.concatenate([np.where(gift, 0, D), D[holders]])
x_tv = np.concatenate([np.zeros(N), np.ones(len(holders))])
right = PHReg(end, x_tv[:, None], status=status, entry=start, ties="efron").fit()
for name, m in (("naive (fixed variable)", naive), ("correct (time-dependent)", right)):
    print(f"{name:<28} HR = {np.exp(m.params[0]):.2f}  95% CI [{np.exp(m.params[0] - 1.96 * m.bse[0]):.2f}, {np.exp(m.params[0] + 1.96 * m.bse[0]):.2f}]")
```
<!--output-->
```text
naive (fixed variable)       HR = 0.64  95% CI [0.56, 0.74]
correct (time-dependent)     HR = 1.00  95% CI [0.86, 1.16]
```

The naive analysis concludes that there is a clear protective effect (an HR well below 1); the correct analysis finds no effect (HR close to 1, interval containing 1). This is **immortal time bias**.

### Solution 5.9

(a) If $S(t)=\exp[-(t/\sigma)^k]$, then $\ln(-\ln S)=k\ln t-k\ln\sigma$: the slope of the line is $k$. (b) Maximum likelihood without covariates is the estimate $k=1/\hat\sigma$ given by `fit_aft` with a single column of 1s.

```python
c = pd.read_csv("data/customers.csv")
y, d = c["tenure_months"].to_numpy(), c["churn"].to_numpy()
tj_, _, _, S_, _ = kaplan_meier(y, d)
keep = (tj_ >= 6) & (tj_ <= 60)
slope, inter, r, _, _ = stats.linregress(np.log(tj_[keep]), np.log(-np.log(S_[keep])))
ml = fit_aft("weibull", y, d, np.ones((len(y), 1)))
print(f"shape from the Weibull plot: k = {slope:.3f} (r = {r:.3f}) | shape by maximum likelihood: k = {1 / np.exp(ml['theta'][-1]):.3f}")
```
<!--output-->
```text
shape from the Weibull plot: k = 1.296 (r = 1.000) | shape by maximum likelihood: k = 1.281
```

The two methods give a shape close to 1.3 (1.30 and 1.28), slightly below the true value of 1.35. The reason is the one given in 5.4.7: when we **ignore the covariates** (offer, channel, age, unobserved service factor), the hazard of the population is a mixture of individual hazards, and it appears to grow more slowly. Adding the measured covariates in the model of 5.4.3 raised the shape to 1.32, and adding the unobserved factor (the "oracle" model of 5.4.7) raised it to 1.40. This downward bias disappears, leaving only sampling error, when we take *all* the covariates into account, including those we do not measure. The two estimation methods (plot, maximum likelihood) agree with each other; it is the *model* that is incomplete, not the method.

### Solution 5.10

(a) At $\beta=0$, $e^{\beta x_k}=1$: the weighted mean of $x$ in the risk set $R_j$ is the proportion $n_{1j}/n_j$ of customers in group 1. The score is $\sum_j\sum_{i\text{ leaving at }t_j}\big(x_i-n_{1j}/n_j\big)=\sum_j\big(d_{1j}-d_j\,n_{1j}/n_j\big)=O_1-E_1$. (b) The information at $\beta=0$ is $\sum_{i}\mathrm{Var}_{R_i}(x)=\sum_i\frac{n_{1}}{n}(1-\frac{n_{1}}{n})$ (a sum over *each* departure), whereas the log-rank test uses the hypergeometric variance, with the factor $\frac{n_j-d_j}{n_j-1}$ that corrects for simultaneous departures. The two coincide exactly when there are **never** any ties.

```python
off = c["welcome_offer"].to_numpy().astype(float)
U0, I0 = score_info(0.0, y, d, off)                       # function from 5.3.2: loop over each departure (Breslow's method for ties)
O, E, chi_lr, _, _ = logrank(y, d, off)
print(f"Cox: score U = {U0:.3f}, information I = {I0:.3f}, U²/I = {U0 ** 2 / I0:.3f}")
print(f"log-rank: O1 - E1 = {O[1] - E[1]:.3f}, chi2 = {chi_lr:.3f}")
```
<!--output-->
```text
Cox: score U = -92.383, information I = 240.231, U²/I = 35.527
log-rank: O1 - E1 = -92.383, chi2 = 35.535
```

The score is exactly $O_1-E_1$ (same value, sign included, since $x=1$ denotes the group with the offer), and the two statistics differ by only 0.008 out of 35.5: the difference comes from the correction for ties in the variance.

### Solution 5.11

The discounted gain of the offer is $\Delta=\sum_t(S_1(t)-S_0(t))(1+r)^{-t}$ "discounted months of presence"; the offer pays for itself if $m\,\Delta>25$, that is $m>m^\star=25/\Delta$.

```python
Xc = np.column_stack([np.ones(len(c)), pd.get_dummies(c[["welcome_offer", "age", "acquisition_channel"]], drop_first=True, dtype=float).to_numpy()])
wb = fit_aft("weibull", y, d, Xc)                             # the book's Weibull (5.4.3): shape k and scale of each customer
k_hat, lam_i, months = 1 / np.exp(wb["theta"][-1]), np.exp(Xc @ wb["theta"][:-1]), np.arange(240)
S_group = lambda mask: np.array([np.mean(np.exp(-(t / lam_i[mask]) ** k_hat)) for t in months])
S0, S1 = S_group((c["welcome_offer"] == 0).to_numpy()), S_group((c["welcome_offer"] == 1).to_numpy())
cost = 25.0
for r in (0.01, 0.02):
    v = (1 + r) ** (-months)
    delta = np.sum((S1 - S0) * v)
    print(f"rate {100 * r:.0f}%/month: gain in discounted months of presence = {delta:.3f} -> break-even margin m* = ${cost / delta:.2f}/month")
```
<!--output-->
```text
rate 1%/month: gain in discounted months of presence = 6.663 -> break-even margin m* = $3.75/month
rate 2%/month: gain in discounted months of presence = 4.124 -> break-even margin m* = $6.06/month
```

With a discount rate of 1% per month, the offer pays for itself as soon as the monthly margin per active customer exceeds about **\$3.75**; with 2%, it takes about **\$6**. The offer is therefore much easier to justify when the margin is high: this is the practical reading of the sensitivity table in 5.4.5.

### Solution 5.12

Exit times: 1, 2, 3, 5, 6, 9 (the censored customers of months 4 and 7 only reduce the risk sets). In month 1 ($n=8$): $d_1=1$; month 2 ($n=7$): $d_2=1$; month 3 ($n=6$): $d_1=1$; month 5 ($n=4$): $d_2=1$; month 6 ($n=3$): $d_1=1$; month 9 ($n=1$): $d_2=1$. We apply $\hat F_k(t)=\sum\hat S(t_j^-)\,d_{kj}/n_j$.

```python
y12 = np.array([1, 2, 3, 4, 5, 6, 7, 9.]); c12 = np.array([1, 2, 1, 0, 2, 1, 0, 2])
tj12, S12, (F1_12, F2_12) = cumulative_incidence(y12, c12)
print(pd.DataFrame({"t_j": tj12, "S": S12, "F1": F1_12, "F2": F2_12, "S + F1 + F2": S12 + F1_12 + F2_12}).round(4).to_string(index=False))
tj_n12, S_n12, (F1_naive12,) = cumulative_incidence(y12, np.where(c12 == 1, 1, 0))
print("1 - KM (cause 2 treated as censoring), at the times of cause 1:", (1 - S_n12).round(4), "| correct F1 at the last time of cause 1:", round(F1_12[-2], 4))
```
<!--output-->
```text
 t_j      S     F1     F2  S + F1 + F2
 1.0 0.8750 0.1250 0.0000          1.0
 2.0 0.7500 0.1250 0.1250          1.0
 3.0 0.6250 0.2500 0.1250          1.0
 5.0 0.4688 0.2500 0.2812          1.0
 6.0 0.3125 0.4062 0.2812          1.0
 9.0 0.0000 0.4062 0.5938          1.0
1 - KM (cause 2 treated as censoring), at the times of cause 1: [0.125  0.2708 0.5139] | correct F1 at the last time of cause 1: 0.4062
```

The sum $\hat S+\hat F_1+\hat F_2$ is 1 at each time. At 6 months, the probability of voluntary departure is $\hat F_1(6)=0.406$; by treating cause 2 as censoring, we would get "$1-\mathrm{KM}$" $=0.514$, which is 11 points too high: the competition from the forced closures that have already happened (in months 2 and 5) is ignored.

### Solution 5.13

We apply `test_ph` to the Cox fit of the Rossi data (the function `cox_ph` from 5.3.3 accepts any covariate matrix).

```python
from lifelines.datasets import load_rossi

rossi = load_rossi()
Xr = rossi.drop(columns=["week", "arrest"])
fit_r = cox_ph(rossi["week"].to_numpy(), rossi["arrest"].to_numpy(), Xr.to_numpy())
chi_r, chi_glob_r = test_ph(rossi["week"].to_numpy(), rossi["arrest"].to_numpy(), Xr.to_numpy(), fit_r)
out = pd.DataFrame({"HR (Breslow)": np.exp(fit_r["beta"]), "chi2 PH": chi_r, "p": stats.chi2.sf(chi_r, 1)}, index=Xr.columns)
print(out.round(3).to_string())
print(f"global test: chi2 = {chi_glob_r:.2f} (7 df), p = {stats.chi2.sf(chi_glob_r, 7):.3f}")
```
<!--output-->
```text
      HR (Breslow)  chi2 PH      p
fin          0.685    1.371  0.242
age          0.944    0.893  0.345
race         1.369    2.245  0.134
wexp         0.860    4.128  0.042
mar          0.649    0.089  0.765
paro         0.919    0.021  0.886
prio         1.095    1.618  0.203
global test: chi2 = 10.93 (7 df), p = 0.142
```

Proportionality is plausible for six of the seven covariates. Only work experience (`wexp`) has a p-value below 0.05 ($p=0.042$), and the **global** test rejects nothing ($p=0.14$). With seven tests, a p-value of 0.04 often appears by chance (Volume I, section 3.5.5): it is not proof of a violation. The careful approach: draw the log-log plot of `wexp`, and if a doubt remains, **stratify** on this variable (it is binary) or add an effect that depends on time, then see whether the other coefficients move, in particular that of the financial aid. If they do not, the main conclusion is robust.

---
