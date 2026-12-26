## 5.2 The Kaplan-Meier estimator

> 💡 **Intuition.** To find out what share of customers is still there after 24 months, we cannot simply count those who lasted 24 months: many recent customers have not reached that age yet. The idea of Kaplan and Meier (1958) is to **slice up time**: each time someone leaves, we look at what fraction left *among those who were still under observation at that moment*, and we **multiply** the successive survival fractions. Every customer, censored or not, takes part as long as they are observed, then drops cleanly out of the calculation.

### 5.2.1 The principle, by hand

Take our eight customers again (section 5.1.1). The departures happen at months 3, 5, 8 and 12. At each of these times, we ask: *among the customers still present and observed just before, what fraction leaves?*

- Month 3: all 8 customers are there. One leaves (A). The survival over this moment is $1-\tfrac18=\tfrac78=0.875$.
- Month 5: 7 customers are there (A has left). B leaves: $1-\tfrac17=\tfrac67$. The cumulative survival is $\tfrac78\times\tfrac67=0.75$.
- Month 6: C is **censored**. Nobody leaves. The curve does not move, but C **exits the risk set**: from now on, C is no longer counted.
- Month 8: 5 customers remain (D, E, F, G, H). D leaves: $1-\tfrac15=\tfrac45$, cumulative survival $0.75\times0.8=0.6$.
- Month 10: E is censored and exits the risk set.
- Month 12: 3 customers remain (F, G, H). F leaves: $1-\tfrac13=\tfrac23$, cumulative survival $0.6\times\tfrac23=0.4$.
- Month 14: G and H are censored. There are no more departures: the curve stays at 0.4.

The customers under observation just before time $t_j$ form the **risk set**; their number is written $n_j$. The number of departures at $t_j$ is $d_j$. Here is the Kaplan-Meier estimator:

$$\boxed{\ \hat S(t)=\prod_{j:\,t_j\le t}\Big(1-\frac{d_j}{n_j}\Big)\ }$$

where the product runs over all the times $t_j\le t$ at which at least one departure was observed. The censored cases **do not appear** in the formula, but they act *indirectly* by reducing $n_j$: a customer censored at 6 months counts in the $n_j$ of the times before 6 months, but not afterwards.

Here is the same calculation, laid out in a table (one row per departure time):

```python hide
import numpy as np
import pandas as pd

def km_table(y, d):
    """Teaching version: one row per departure time, direct calculation."""
    y, d = np.asarray(y, float), np.asarray(d, int)
    rows, S, gw_sum = [], 1.0, 0.0
    for t in np.unique(y[d == 1]):
        n = int(np.sum(y >= t))                      # risk set: still there just before t
        dj = int(np.sum((y == t) & (d == 1)))        # departures at time t
        cj = int(np.sum((y == t) & (d == 0)))        # censored at time t (counted after the departures)
        S *= 1 - dj / n
        gw_sum += dj / (n * (n - dj)) if n > dj else np.inf
        rows.append((t, n, dj, cj, round(dj / n, 4), round(S, 4), round(gw_sum, 4)))
    return pd.DataFrame(rows, columns=["t_j", "n_j (at risk)", "d_j (departures)", "censored at t_j",
                                       "d_j/n_j", "S(t_j)", "Greenwood sum"])

y8 = np.array([3, 5, 6, 8, 10, 12, 14, 14])
d8 = np.array([1, 1, 0, 1, 0, 1, 0, 0])
print(km_table(y8, d8).to_string(index=False))
```
<!--output-->
```text
 t_j  n_j (at risk)  d_j (departures)  censored at t_j  d_j/n_j  S(t_j)  Greenwood sum
 3.0              8                 1                0   0.1250   0.875         0.0179
 5.0              7                 1                0   0.1429   0.750         0.0417
 8.0              5                 1                0   0.2000   0.600         0.0917
12.0              3                 1                0   0.3333   0.400         0.2583
```

| $t_j$ | $n_j$ (at risk) | $d_j$ (departures) | $d_j/n_j$ | $\hat S(t_j)$ | Greenwood sum |
|---:|---:|---:|---:|---:|---:|
| 3 | 8 | 1 | 0.1250 | 0.875 | 0.0179 |
| 5 | 7 | 1 | 0.1429 | 0.750 | 0.0417 |
| 8 | 5 | 1 | 0.2000 | 0.600 | 0.0917 |
| 12 | 3 | 1 | 0.3333 | 0.400 | 0.2583 |


We find the values worked out by hand: $0.875\to0.75\to0.6\to0.4$. The last column will be used in 5.2.3.

> 📐 **Why this formula, and why is it "the right one"?** Two justifications.
>
> *Through conditional probabilities.* Cut the time axis into intervals around the departure times. Surviving beyond $t$ amounts to surviving each of the earlier departure times, *having survived the ones before*:
> $$S(t)=\prod_{j:\,t_j\le t}P(T>t_j\mid T\ge t_j)=\prod_{j}(1-h_j),\qquad h_j=P(T=t_j\mid T\ge t_j).$$
> The "discrete hazard" $h_j$ can be read directly from the data: among the $n_j$ customers at risk, $d_j$ leave, hence the natural estimate $\hat h_j=d_j/n_j$.
>
> *Through maximum likelihood.* Suppose that the distribution of $T$ puts probability only on the observed times, with free hazards $h_1,\dots,h_J$. At time $t_j$, among the $n_j$ customers at risk, $d_j$ leave (probability $h_j$ each) and $n_j-d_j$ stay (probability $1-h_j$). The censored cases add no factor in $h_j$ beyond their presence in the $n_j$. The likelihood (section 5.1.5) is therefore
> $$L(h_1,\dots,h_J)=\prod_{j=1}^J h_j^{d_j}(1-h_j)^{n_j-d_j}.$$
> Each factor is a binomial likelihood; it is maximized separately at $\hat h_j=d_j/n_j$. Kaplan-Meier is thus the **nonparametric maximum likelihood estimator** of the survival function: we assume *no shape* for $S$.

### 5.2.2 The estimator on the 2,000 customers, compared with the libraries

On the 2,000 customers, the calculation is exactly the same; its efficient version (vectorized, and able to handle the **late entries** that we will need in 5.2.6) is detailed in the workbook, application 5.2.

```python hide
def kaplan_meier(y, d, entry=None):
    """Vectorized Kaplan-Meier. Returns (t_j, n_j, d_j, S, greenwood_sum).
    entry: time of entry into observation (left truncation), 0 by default."""
    y, d = np.asarray(y, float), np.asarray(d, int)
    tj = np.unique(y[d == 1])
    y_sorted = np.sort(y)
    departures = np.sort(y[d == 1])
    left_before = np.searchsorted(y_sorted, tj, side="left")                 # customers out strictly before t_j
    entered_before = len(y) if entry is None else np.searchsorted(np.sort(np.asarray(entry, float)), tj, side="left")
    n = entered_before - left_before                                          # at risk: entered before t_j and not yet out
    dj = np.searchsorted(departures, tj, side="right") - np.searchsorted(departures, tj, side="left")
    S = np.cumprod(1 - dj / n)
    with np.errstate(divide="ignore"):
        gw = np.cumsum(dj / (n * (n - dj)))
    return tj, n, dj, S, gw

def surv_at(t, tj, S, before=1.0):
    """Value of the step function S at time t (before = value before the first departure)."""
    i = np.searchsorted(tj, t, side="right") - 1
    return before if i < 0 else S[i]

# 1) the fast version gives exactly the table of the 8 customers
tj8, n8, dj8, S8, gw8 = kaplan_meier(y8, d8)
print("8 customers, S at the departure times:", S8.round(4), "| at risk:", n8)

# 2) on the 2000 customers
c = pd.read_csv("data/customers.csv")
y, d = c["tenure_months"].to_numpy(), c["churn"].to_numpy()
tj, n, dj, S, gw = kaplan_meier(y, d)
print("distinct departure times:", len(tj), "for", int(d.sum()), "departures")
print("times with several simultaneous departures (ties):", int((dj > 1).sum()))
```
<!--output-->
```text
8 customers, S at the departure times: [0.875 0.75  0.6   0.4  ] | at risk: [8 7 5 3]
distinct departure times: 882 for 977 departures
times with several simultaneous departures (ties): 91
```

We find 882 distinct departure times for 977 departures: since the durations are measured to a hundredth of a month, 91 times have several departures (*ties*), which the formula handles in one block: $d_j>1$. We compared this calculation with `statsmodels` and with the reference R package, `survival`, at several times.

```python hide
from statsmodels.duration.survfunc import SurvfuncRight

sf = SurvfuncRight(y, d)
print(f"{'months':>6} {'by hand':>10} {'statsmodels':>12} {'SE (Greenwood)':>15} {'SE statsmodels':>15}")
for t in (12, 24, 36, 48, 60):
    i = np.searchsorted(sf.surv_times, t, side="right") - 1
    s_hand = surv_at(t, tj, S)
    se_hand = s_hand * np.sqrt(surv_at(t, tj, gw, before=0.0))
    print(f"{t:>6} {s_hand:>10.5f} {sf.surv_prob[i]:>12.5f} {se_hand:>15.5f} {sf.surv_prob_se[i]:>15.5f}")
```
<!--output-->
```text
months    by hand  statsmodels  SE (Greenwood)  SE statsmodels
    12    0.82519      0.82519         0.00888         0.00888
    24    0.63376      0.63376         0.01211         0.01211
    36    0.45275      0.45275         0.01396         0.01396
    48    0.30758      0.30758         0.01498         0.01498
    60    0.24754      0.24754         0.01558         0.01558
```

```r hide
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

The three sources give the same curve and the same standard errors (identical to five decimal places):

| Month | Customers at risk | Survival $\hat S(t)$ | Standard error | 95% CI |
|---:|---:|---:|---:|---|
| 12 | 1,378 | 0.825 | 0.0089 | [0.808, 0.843] |
| 24 | 814 | 0.634 | 0.0121 | [0.610, 0.658] |
| 36 | 416 | 0.453 | 0.0140 | [0.426, 0.481] |
| 48 | 186 | 0.308 | 0.0150 | [0.280, 0.338] |
| 60 | 96 | 0.248 | 0.0156 | [0.219, 0.280] |

How to read it: **82.5%** of the customers are still there at 12 months, **63.4%** at 24 months, **45.3%** at 36 months, and **24.8%** at 60 months. The column of customers at risk is instructive: at 60 months, only 96 customers remain under observation, against 1,378 at 12 months. The numbers melt away for two reasons, in almost equal parts: the departures (628 between these two dates) and the **censoring** of the more recent customers (654).

Now let us look at the curve. We overlay the **exponential** model of section 5.1.5 (constant hazard, $\hat\lambda=0.0209$ per month) to judge how relevant it is:

```python hide
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

BLUE, ORANGE, AQUA, VIOLET, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#e34948"
z = 1.959964
low = S ** np.exp(z * np.sqrt(gw) / np.abs(np.log(S)))        # log-log CI, see 5.2.3
high = S ** np.exp(-z * np.sqrt(gw) / np.abs(np.log(S)))
times = np.concatenate([[0], tj])

fig, ax = plt.subplots(figsize=(7.4, 4.2))
ax.step(times, np.concatenate([[1], S]), where="post", color=BLUE, lw=2)
ax.fill_between(times, np.concatenate([[1], low]), np.concatenate([[1], high]), step="post", color=BLUE, alpha=0.18, lw=0)
grid = np.linspace(0, 84, 200)
ax.plot(grid, np.exp(-(d.sum() / y.sum()) * grid), color=ORANGE, lw=1.8, ls="--")
ax.axhline(0.5, color="#c3c2b7", lw=0.8)
ax.legend(handles=[Line2D([0], [0], color=BLUE, lw=2, label="Kaplan-Meier (band: 95% CI)"),
                   Line2D([0], [0], color=ORANGE, lw=1.8, ls="--", label="exponential model (constant hazard)")],
          loc="lower left", frameon=False, fontsize=10)
ax.set_xlabel("months since signup")
ax.set_ylabel("proportion of customers still there")
ax.set_xlim(0, 84)
ax.set_ylim(0, 1.02)
plt.tight_layout()
plt.savefig("figures/ch05-km-overall.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Kaplan-Meier curve of the shop's 2,000 customers, with its 95% confidence interval, and curve of the exponential model fitted by maximum likelihood.](figures/ch05-km-overall.png)

The exponential curve runs **below** Kaplan-Meier for about the first 28 months (it predicts too many early departures), crosses it around month 30, then stays **above** it (it predicts too few late departures). This pattern is the signature of a hazard that **increases** with tenure: a constant hazard cannot reproduce it. Section 5.4 will confirm it. This is a decisive advantage of Kaplan-Meier: it does not bet on any shape.

### 5.2.3 Precision: Greenwood's variance and confidence intervals

A curve without a measure of uncertainty is a drawing, not a result. How much is $\hat S(t)$ worth? Let us return to the binomial reasoning.

> 📐 **Greenwood's formula.** At time $t_j$, among $n_j$ customers at risk, the fraction that survives is $\hat p_j=1-d_j/n_j$. Conditionally on $n_j$, $d_j$ is binomial: $\mathrm{Var}(\hat p_j)\approx p_j(1-p_j)/n_j$. Since $\ln\hat S(t)=\sum_j\ln\hat p_j$, the **delta method** (which approximates the variance of a smooth function $g$ of a random quantity: $\mathrm{Var}\,g(X)\approx g'(E[X])^2\,\mathrm{Var}\,X$) gives
> $$\mathrm{Var}(\ln\hat p_j)\approx\frac{\mathrm{Var}(\hat p_j)}{p_j^2}=\frac{1-p_j}{n_jp_j}\approx\frac{d_j}{n_j(n_j-d_j)}.$$
> The factors at the different times are (conditionally) uncorrelated, so the variances add up:
> $$\mathrm{Var}\big(\ln\hat S(t)\big)\approx\sum_{j:\,t_j\le t}\frac{d_j}{n_j(n_j-d_j)},\qquad\mathrm{Var}\big(\hat S(t)\big)\approx\hat S(t)^2\sum_{j:\,t_j\le t}\frac{d_j}{n_j(n_j-d_j)}.$$
> This is **Greenwood's formula**: the last column of our table (the "Greenwood sum") is its running sum.

On our eight customers at $t=12$: $\hat S=0.4$ and the sum is $0.2583$, so the standard error is $0.4\sqrt{0.2583}\approx0.20$: huge, which is no surprise with eight customers.

For a confidence interval, we can take $\hat S\pm1.96\,\widehat{se}$ (the **plain** interval), but it can go outside $[0,1]$ and behaves badly when $\hat S$ is close to 0 or 1. It is better to transform first:

- the **"log" interval** (R's default): $\hat S\,\exp\!\big(\pm1.96\sqrt{G(t)}\big)$, with $G(t)=\sum d_j/[n_j(n_j-d_j)]$;
- the **"log-log" interval**, often recommended: we work on $\ln(-\ln\hat S)$, whose variance is $G(t)/(\ln\hat S)^2$, which gives $\hat S^{\,\exp(\pm1.96\sqrt{G(t)}/|\ln\hat S|)}$ (the bounds always stay within $[0,1]$).

```python hide
def intervals(t, tj, S, gw, z=1.959964):
    s, g = surv_at(t, tj, S), surv_at(t, tj, gw, before=0.0)
    se = s * np.sqrt(g)
    plain = (s - z * se, s + z * se)
    log_ = (s * np.exp(-z * np.sqrt(g)), s * np.exp(z * np.sqrt(g)))
    expo = np.exp(z * np.sqrt(g) / abs(np.log(s)))
    loglog = (s ** expo, s ** (1 / expo))
    return s, plain, log_, loglog

for t in (36, 60):
    s, plain, log_, loglog = intervals(t, tj, S, gw)
    print(f"t = {t} months: S = {s:.4f}")
    print(f"   plain   [{plain[0]:.4f}, {plain[1]:.4f}]")
    print(f"   log     [{log_[0]:.4f}, {log_[1]:.4f}]")
    print(f"   log-log [{loglog[0]:.4f}, {loglog[1]:.4f}]")
print()
s8, plain8, log8, ll8 = intervals(12, tj8, S8, gw8)
print(f"8 customers, t = 12: S = {s8:.2f}; plain [{plain8[0]:.2f}, {plain8[1]:.2f}]; log-log [{ll8[0]:.2f}, {ll8[1]:.2f}]")
```
<!--output-->
```text
t = 36 months: S = 0.4528
   plain   [0.4254, 0.4801]
   log     [0.4262, 0.4810]
   log-log [0.4252, 0.4799]
t = 60 months: S = 0.2475
   plain   [0.2170, 0.2781]
   log     [0.2188, 0.2800]
   log-log [0.2176, 0.2786]

8 customers, t = 12: S = 0.40; plain [0.00, 0.80]; log-log [0.07, 0.73]
```

```r hide
for (ct in c("plain", "log", "log-log")) {
  f <- survfit(Surv(tenure_months, churn) ~ 1, data = customers, conf.type = ct)
  s <- summary(f, times = c(36, 60))
  cat(sprintf("%-8s t=36 [%.4f, %.4f]   t=60 [%.4f, %.4f]\n", ct, s$lower[1], s$upper[1], s$lower[2], s$upper[2]))
}
```
<!--output-->
```text
plain    t=36 [0.4254, 0.4801]   t=60 [0.2170, 0.2781]
log      t=36 [0.4262, 0.4810]   t=60 [0.2188, 0.2800]
log-log  t=36 [0.4252, 0.4799]   t=60 [0.2176, 0.2786]
```

At 36 months ($\hat S=0.4528$), the three intervals are:

| Interval | Lower bound | Upper bound |
|---|---:|---:|
| plain | 0.4254 | 0.4801 |
| log | 0.4262 | 0.4810 |
| log-log | 0.4252 | 0.4799 |

They agree with R's to the fourth decimal place. On 2,000 customers, they are almost identical; the difference shows on small samples: with the eight customers, the plain interval is wide (from almost 0 to 0.80), and the log-log one is more reasonable. These intervals are interpreted as in Volume I (section 3.3.2): the *method* captures the true value in 95% of samples.

### 5.2.4 Median, quantiles and "restricted" mean duration

**The median survival time** is the first time at which the curve falls to 0.5 or below. It is the right summary of the "typical duration": unlike the mean, it is defined as soon as the curve goes below 0.5, even if some customers never left. Its confidence interval is found by looking at where the **confidence band** of the curve crosses the level 0.5 (the method of Brookmeyer and Crowley).

```python hide
z = 1.959964
S_low, S_high = S * np.exp(-z * np.sqrt(gw)), S * np.exp(z * np.sqrt(gw))      # "log" band
med = tj[S <= 0.5][0]
print(f"median survival: {med:.2f} months; 95% CI [{tj[S_low <= 0.5][0]:.1f}, {tj[S_high <= 0.5][0]:.1f}]")
print("statsmodels    :", round(sf.quantile(0.5), 2))
```
<!--output-->
```text
median survival: 32.45 months; 95% CI [29.9, 34.2]
statsmodels    : 32.45
```

```r hide
print(km_all)
```
<!--output-->
```text
Call: survfit(formula = Surv(tenure_months, churn) ~ 1, data = customers)

        n events median 0.95LCL 0.95UCL
[1,] 2000    977   32.5    29.9    34.2
```

With the library, everything fits in two lines (`c` is the table of customers):

```python
from statsmodels.duration.survfunc import SurvfuncRight

km = SurvfuncRight(c["tenure_months"], c["churn"])        # Kaplan-Meier estimator
print(f"median survival: {km.quantile(0.5):.2f} months")
```
<!--output-->
```text
median survival: 32.45 months
```


The median is about **32.5 months** (95% CI: 29.9 to 34.2). Half of the customers have left the shop after two years and eight and a half months. Notice that this figure is well above the "naive" mean of 23 months in section 5.1.

**And the mean duration?** We know that $E[T]=\int_0^\infty S(t)\,dt$. But Kaplan-Meier does not go down to zero: the last customer is censored, and the curve stops at 0.11 (last departure at month 80.2). The total area is not defined; it depends on what we assume *beyond* the data. So we compute the **restricted mean survival time** (RMST) up to a chosen horizon $\tau$:
$$\mathrm{RMST}(\tau)=\int_0^{\tau}\hat S(t)\,dt.$$
This is the **average number of months spent as a customer during the first $\tau$ months**. Since $\hat S$ is a step function, the integral is a sum of rectangles. By hand, for our eight customers and $\tau=14$: $3\times1+2\times0.875+3\times0.75+4\times0.6+2\times0.4=3+1.75+2.25+2.4+0.8=10.2$ months. (Neither 9 months nor 7 months: we did use the information from the censored customers.)

```python hide
def rmst(tj, S, tau):
    """Area under the step curve from 0 to tau."""
    bounds = np.concatenate([[0.0], tj[tj < tau], [tau]])
    values = np.concatenate([[1.0], S[tj < tau]])
    return float(np.sum(values * np.diff(bounds)))

print("8 customers, tau = 14:", round(rmst(tj8, S8, 14), 2), "months")
for tau in (24, 36, 60):
    print(f"2000 customers, tau = {tau}: {rmst(tj, S, tau):.2f} months spent on average in the first {tau} months")
```
<!--output-->
```text
8 customers, tau = 14: 10.2 months
2000 customers, tau = 24: 19.76 months spent on average in the first 24 months
2000 customers, tau = 36: 26.19 months spent on average in the first 36 months
2000 customers, tau = 60: 33.94 months spent on average in the first 60 months
```

Over 24 months, a new customer spends on average 19.8 months as a customer of the shop; over 36 months, a little more than 26 months (out of a possible maximum of 36); over 60 months, 33.9 months. This quantity speaks clearly to decision makers (we will meet it again in 5.4 for the customer lifetime value), and it does not depend on any assumption about shape.

### 5.2.5 Comparing groups: curves and the log-rank test

The owner sent a **welcome offer** to half of her customers, **drawn at random**. Does this offer prolong the relationship? And does the acquisition channel play a role? Let us plot Kaplan-Meier by group, with the log-log confidence bands.

```python hide
def group_curve(y, d, mask):
    t_, n_, d_, S_, g_ = kaplan_meier(y[mask], d[mask])
    lo = S_ ** np.exp(1.959964 * np.sqrt(g_) / np.abs(np.log(S_)))
    hi = S_ ** np.exp(-1.959964 * np.sqrt(g_) / np.abs(np.log(S_)))
    return t_, S_, lo, hi

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
off = c["welcome_offer"].to_numpy()
for val, color, name in [(0, VIOLET, "without offer"), (1, AQUA, "with offer")]:
    t_, S_, lo, hi = group_curve(y, d, off == val)
    x = np.concatenate([[0], t_])
    ax1.step(x, np.concatenate([[1], S_]), where="post", color=color, lw=2)
    ax1.fill_between(x, np.concatenate([[1], lo]), np.concatenate([[1], hi]), step="post", color=color, alpha=0.15, lw=0)
ax1.legend(handles=[Line2D([0], [0], color=AQUA, lw=2, label="with offer"), Line2D([0], [0], color=VIOLET, lw=2, label="without offer")],
           loc="lower left", frameon=False, fontsize=10)
ax1.set_title("By welcome offer (assigned at random)")
channels = [("Shop", AQUA), ("Website", BLUE), ("Social", ORANGE)]
for name, color in channels:
    t_, S_, lo, hi = group_curve(y, d, (c["acquisition_channel"] == name).to_numpy())
    x = np.concatenate([[0], t_])
    ax2.step(x, np.concatenate([[1], S_]), where="post", color=color, lw=2)
    ax2.fill_between(x, np.concatenate([[1], lo]), np.concatenate([[1], hi]), step="post", color=color, alpha=0.15, lw=0)
ax2.legend(handles=[Line2D([0], [0], color=c_, lw=2, label=n_) for n_, c_ in channels], loc="lower left", frameon=False, fontsize=10)
ax2.set_title("By acquisition channel")
for ax in (ax1, ax2):
    ax.axhline(0.5, color="#c3c2b7", lw=0.8)
    ax.set_xlabel("months since signup")
    ax.set_xlim(0, 84)
    ax.set_ylim(0, 1.02)
ax1.set_ylabel("proportion of customers still there")
plt.tight_layout()
plt.savefig("figures/ch05-km-groups.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Kaplan-Meier curves by group, with 95% confidence bands: on the left by welcome offer, on the right by acquisition channel.](figures/ch05-km-groups.png)

The curves with and without the offer separate clearly and durably; on the right, Shop is above Website, which is itself above Social (the Shop and Website bands overlap in places). Let us summarize each group (median survival and mean duration restricted to 36 months):

```python hide
summary = []
for var in ["welcome_offer", "acquisition_channel"]:
    for value, g in c.groupby(var):
        t_, n_, d_, S_, gw_ = kaplan_meier(g["tenure_months"], g["churn"])
        m = t_[S_ <= 0.5]
        summary.append({"variable": var, "group": value, "customers": len(g), "departures": int(g["churn"].sum()),
                        "median (months)": round(m[0], 1) if len(m) else np.nan, "RMST 36 months": round(rmst(t_, S_, 36), 2)})
print(pd.DataFrame(summary).to_string(index=False))
```
<!--output-->
```text
           variable   group  customers  departures  median (months)  RMST 36 months
      welcome_offer       0        985         528             28.2           24.62
      welcome_offer       1       1015         449             36.6           27.69
acquisition_channel    Shop        504         212             41.2           29.10
acquisition_channel  Social        816         443             26.4           23.93
acquisition_channel Website        680         322             34.1           26.67
```

| Variable | Group | Customers | Departures | Median (months) | Mean duration restricted to 36 months |
|---|---|---:|---:|---:|---:|
| Welcome offer | without offer | 985 | 528 | 28.2 | 24.62 |
| | with offer | 1,015 | 449 | 36.6 | 27.69 |
| Acquisition channel | Shop | 504 | 212 | 41.2 | 29.10 |
| | Social | 816 | 443 | 26.4 | 23.93 |
| | Website | 680 | 322 | 34.1 | 26.67 |


The figures speak for themselves: without the offer, the median is 28 months; with the offer, almost 37. But is this a real effect or the luck of the draw? We need a **test**.

**The log-rank test.** This is the reference test for comparing two (or more) survival curves. Its principle is that of Volume I (section 3.4), applied *at each departure time*: at time $t_j$, $d_j$ departures occur among $n_j$ customers at risk, of whom $n_{1j}$ are in group 1. If the two groups had **the same hazard** (null hypothesis), the $d_j$ departures would be spread "at random" among the customers at risk, and the number of departures in group 1 would follow a **hypergeometric** distribution:
$$E_{1j}=d_j\frac{n_{1j}}{n_j},\qquad V_j=d_j\,\frac{n_{1j}}{n_j}\Big(1-\frac{n_{1j}}{n_j}\Big)\frac{n_j-d_j}{n_j-1}.$$
Over all the times, we add up the gaps between observed departures $O_1$ and expected departures $E_1=\sum_jE_{1j}$:
$$\chi^2=\frac{(O_1-E_1)^2}{\sum_jV_j}\ \approx\ \chi^2_1\quad\text{under }H_0.$$
For $K$ groups, we use the quadratic form of the vector $(O_k-E_k)_{k<K}$ with the corresponding covariance matrix: $\chi^2_{K-1}$.

**By hand, on the eight customers.** Imagine that C, E, F and G received the offer, and A, B, D and H did not. At the four departure times:

| $t_j$ | $n_j$ | $n_{1j}$ (with offer) | $d_j$ | who leaves | $E_{1j}=d_jn_{1j}/n_j$ | $V_j$ |
|---|---|---|---|---|---|---|
| 3 | 8 | 4 | 1 | A (without offer) | 0.500 | 0.250 |
| 5 | 7 | 4 | 1 | B (without offer) | 0.571 | 0.245 |
| 8 | 5 | 3 | 1 | D (without offer) | 0.600 | 0.240 |
| 12 | 3 | 2 | 1 | F (with offer) | 0.667 | 0.222 |

The "with offer" group had $O_1=1$ departure for $E_1=2.338$ expected; $\sum V_j=0.957$; $\chi^2=(1-2.338)^2/0.957=1.87$, that is $p\approx0.17$: with eight customers, no conclusion, of course. The formula generalizes to $K$ groups (the code is in the workbook, application 5.3).

```python hide
from scipy import stats

def logrank(y, d, group):
    """Log-rank test for K groups. Returns (observed, expected, chi2, df, p)."""
    y, d, group = np.asarray(y, float), np.asarray(d, int), np.asarray(group)
    levels = np.unique(group)
    K = len(levels)
    O, E, V = np.zeros(K), np.zeros(K), np.zeros((K, K))
    for t in np.unique(y[d == 1]):
        r = np.array([np.sum((y >= t) & (group == g)) for g in levels], float)
        o = np.array([np.sum((y == t) & (d == 1) & (group == g)) for g in levels], float)
        n_, dj_ = r.sum(), o.sum()
        O += o
        E += dj_ * r / n_
        if n_ > 1:
            V += dj_ * (n_ - dj_) / (n_ - 1) * (np.diag(r) / n_ - np.outer(r, r) / n_**2)
    x = (O - E)[:-1]
    chi2 = float(x @ np.linalg.solve(V[:-1, :-1], x))
    return O, E, chi2, K - 1, stats.chi2.sf(chi2, K - 1)

group8 = np.array(["without", "without", "with", "without", "with", "with", "with", "without"])      # A..H
O8, E8, chi8, df8, p8 = logrank(y8, d8, group8)
print(f"8 customers: observed {O8} | expected {E8.round(3)} | chi2 = {chi8:.2f} | p = {p8:.3f}")
```
<!--output-->
```text
8 customers: observed [1. 3.] | expected [2.338 1.662] | chi2 = 1.87 | p = 0.171
```

Now let us apply the test to the shop's data (we computed it by hand, with `statsmodels` and with R: the three results agree).

```python hide
from statsmodels.duration.survfunc import survdiff

O, E, chi2, df, p = logrank(y, d, c["welcome_offer"])
print(f"By hand     : observed (without, with) = {O.astype(int)}, expected = {E.round(1)}, chi2 = {chi2:.2f}, p = {p:.1e}")
print("statsmodels : chi2 = %.2f, p = %.1e" % survdiff(y, d, c["welcome_offer"]))
```
<!--output-->
```text
By hand     : observed (without, with) = [528 449], expected = [435.6 541.4], chi2 = 35.54, p = 2.5e-09
statsmodels : chi2 = 35.54, p = 2.5e-09
```

```r hide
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

The three calculations give $\chi^2\approx35.5$ ($p\approx3\times10^{-9}$): in the group with the offer, we observe 449 departures where 541 would be expected if the offer changed nothing; in the group without the offer, 528 instead of 436. Since the offer was assigned **at random**, the difference can be read as **the causal effect of the offer** on the length of the relationship (we will come back to how to measure this effect in 5.3).

Now the acquisition channel (three groups, $\chi^2_2$), then the pairwise comparisons, with the **Holm** correction of Volume I (section 3.5.5).

```python hide
O3, E3, chi3, df3, p3 = logrank(y, d, c["acquisition_channel"])
print(f"3 channels: chi2 = {chi3:.1f} with {df3} df, p = {p3:.1e}")
print(pd.DataFrame({"observed": O3.astype(int), "expected": E3.round(1)}, index=np.unique(c["acquisition_channel"])).T.to_string())

pairs = [("Shop", "Social"), ("Shop", "Website"), ("Website", "Social")]
raw = []
for a, b in pairs:
    m = c["acquisition_channel"].isin([a, b]).to_numpy()
    raw.append(logrank(y[m], d[m], c["acquisition_channel"].to_numpy()[m])[4])
order = np.argsort(raw)
holm, current = np.empty(3), 0.0
for rank, i in enumerate(order):
    current = max(current, min(1.0, (3 - rank) * raw[i]))
    holm[i] = current
print(pd.DataFrame({"comparison": [f"{a} / {b}" for a, b in pairs], "raw p": raw, "Holm p": holm}).to_string(index=False,
      float_format=lambda x: f"{x:.2e}"))
```
<!--output-->
```text
3 channels: chi2 = 55.0 with 2 df, p = 1.1e-12
           Shop  Social  Website
observed  212.0   443.0    322.0
expected  296.5   342.4    338.1
      comparison    raw p   Holm p
   Shop / Social 5.27e-13 1.58e-12
  Shop / Website 8.61e-04 8.61e-04
Website / Social 3.02e-05 6.05e-05
```

The three channels differ ($\chi^2_2=55.0$). Taken two at a time, all the comparisons remain significant after the Holm correction: the clearest is Shop against Social (p of the order of $10^{-12}$), the weakest Shop against Website (p $\approx9\times10^{-4}$). The customers who arrived through the shop stay the longest, and those from Social leave the fastest: 212 departures observed for Shop against 296 expected under the "no difference" hypothesis, but 443 against 342 for Social.

**Other weightings.** The log-rank test gives the **same weight** to all times; it is most powerful when the hazards of the groups are **proportional** (section 5.3). Other tests give more weight to the beginning (Gehan-Breslow, Tarone-Ware, Fleming-Harrington); they are more sensitive to early differences and less sensitive to late ones.

```python hide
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

```r hide
print(survdiff(Surv(tenure_months, churn) ~ welcome_offer, data = customers, rho = 1)$chisq)
```
<!--output-->
```text
[1] 34.97764
```

On the welcome offer, the four tests give $\chi^2=35.5$ (log-rank), $31.5$ (Gehan-Breslow), $35.1$ (Tarone-Ware) and $35.0$ (Fleming-Harrington, which R reproduces with `rho = 1`): all the weightings reach the same conclusion. When they diverge, it is a sign that **something different is happening depending on the age of the relationship** (for example, curves that cross): we then look at the curves rather than picking the test that suits us.

> ⚠️ **The test is not chosen after seeing the results.** Decide on the weighting *beforehand* (by default, the log-rank). Trying several tests and keeping only the best one is a case of multiple testing (Volume I, section 3.5.5).

### 5.2.6 When customers enter late: left truncation

We promised (5.1.4) to show how to handle **late entries**. Imagine that the owner only recorded customers from the moment they **joined the loyalty program**, which can happen long after the first purchase. We measure the duration from the first purchase, but a customer appears in the database only if they were **still a customer** on the date they joined. The customers who left before were never seen.

The rule is simple: **a customer is in the risk set at time $t$ only if they entered observation before $t$ and have not yet left it**:
$$n_j=\#\{i:\ e_i<t_j\le y_i\}.$$
Ignoring this rule (taking $e_i=0$ for everyone) amounts to counting, in the risk sets of the first months, customers who *could not yet be observed*; we underestimate the early hazard and **overestimate survival**. We checked this by simulation, with a known truth: 6,000 customers whose durations follow a Weibull distribution, and who enter the database only when they join (uniform between 0 and 30 months after the first purchase); the simulation is taken up again in the workbook, application 5.3.

```python hide
rng = np.random.default_rng(52)
N = 6000
T = 36 * rng.weibull(1.35, N)                 # true durations (Weibull, as in 5.1)
E = rng.uniform(0, 30, N)                     # date of joining the program (months after the 1st purchase)
seen = T > E                                  # only the customers still there when joining are recorded
Tv, Ev = T[seen], E[seen]
Cv = Ev + rng.uniform(6, 60, seen.sum())      # end of observation after joining
Yv, Dv = np.minimum(Tv, Cv), (Tv <= Cv).astype(int)

tj_n, _, _, S_n, _ = kaplan_meier(Yv, Dv)                       # late entries ignored
tj_c, _, _, S_c, _ = kaplan_meier(Yv, Dv, entry=Ev)             # late entries taken into account
sf_e = SurvfuncRight(Yv, Dv, entry=Ev)
print(f"customers seen: {seen.sum()} out of {N}")
print(f"{'months':>6} {'true S(t)':>11} {'entry ignored':>15} {'with entry':>12} {'statsmodels':>12}")
for t in (6, 12, 24, 36):
    i = np.searchsorted(sf_e.surv_times, t, side="right") - 1
    print(f"{t:>6} {np.exp(-(t / 36) ** 1.35):>11.3f} {surv_at(t, tj_n, S_n):>15.3f} {surv_at(t, tj_c, S_c):>12.3f} {sf_e.surv_prob[i]:>12.3f}")
```
<!--output-->
```text
customers seen: 4417 out of 6000
months   true S(t)   entry ignored   with entry  statsmodels
     6       0.915           0.988        0.913        0.913
    12       0.797           0.940        0.804        0.804
    24       0.561           0.759        0.577        0.577
    36       0.368           0.490        0.365        0.365
```

The estimates that **ignore** entry greatly overestimate survival: 0.76 instead of 0.56 at 24 months, for example. Those that **take it into account** (by hand and with `statsmodels`, which give exactly the same values) stay within about two points of the truth at every horizon. This example is not just academic: it explains why **the survival of customers "still active when we start counting", or of "prevalent" patients, always looks better than reality**.

### 5.2.7 Pitfalls and sensitivity analyses

> ⚠️ **The tail of the curve is fragile.** When the risk set becomes small (here: fewer than 100 customers beyond 60 months, 7 just before the last departure), a single departure makes the curve drop by several points. Always show the **number of customers at risk** below the curve, and stop interpreting where it becomes too small.

```python hide
instants = [0, 12, 24, 36, 48, 60, 72]
tab = {}
for name, mask in [("without offer", off == 0), ("with offer", off == 1)]:
    tab[name] = [int(np.sum(y[mask] >= t)) for t in instants]
print(pd.DataFrame(tab, index=[f"{t} months" for t in instants]).T.to_string())
```
<!--output-->
```text
               0 months  12 months  24 months  36 months  48 months  60 months  72 months
without offer       985        647        359        179         70         29         13
with offer         1015        731        455        237        116         67         24
```

| Customers at risk | 0 months | 12 months | 24 months | 36 months | 48 months | 60 months | 72 months |
|---|---:|---:|---:|---:|---:|---:|---:|
| without offer | 985 | 647 | 359 | 179 | 70 | 29 | 13 |
| with offer | 1,015 | 731 | 455 | 237 | 116 | 67 | 24 |


> ⚠️ **Non-informative censoring is an assumption, not a fact.** In section 5.1.4, we saw that 363 customers are *losses to follow-up*. What if, in reality, they had all left without telling us? A **worst-case sensitivity analysis** consists in recounting them as departures, on the date when we lose sight of them: the true curve then lies between the two.

```python hide
c["signup_date"] = pd.to_datetime(c["signup_date"])
possible_followup = (pd.Timestamp("2025-12-31") - c["signup_date"]).dt.days / 30.4375
lost = ((c["churn"] == 0) & (possible_followup - c["tenure_months"] > 0.01)).to_numpy()

d_worst = np.where(lost, 1, d)
tj_p, _, _, S_p, _ = kaplan_meier(y, d_worst)
print(f"losses to follow-up recounted as departures: {lost.sum()}")
print(f"{'months':>6} {'non-informative censoring':>26} {'worst case':>11}")
for t in (12, 24, 36):
    print(f"{t:>6} {surv_at(t, tj, S):>26.3f} {surv_at(t, tj_p, S_p):>11.3f}")
chi_worst = logrank(y, d_worst, c["welcome_offer"])[2]
print(f"log-rank with / without offer, worst case: chi2 = {chi_worst:.1f} (standard: 35.5)")
```
<!--output-->
```text
losses to follow-up recounted as departures: 363
months  non-informative censoring  worst case
    12                      0.825       0.753
    24                      0.634       0.526
    36                      0.453       0.341
log-rank with / without offer, worst case: chi2 = 27.4 (standard: 35.5)
```

At 36 months, survival is **45%** under the standard assumption and **34%** in the worst case: the uncertainty due to our 363 losses to follow-up weighs eleven points, far more than the statistical uncertainty (the half-width of the 95% interval was less than three points). The true survival lies between the two; it is closer to the first if the losses to follow-up are really independent of the risk of leaving, which is the case in our simulation. And the **conclusion about the offer** survives the test: the log-rank remains highly significant even in the worst case (last line: $\chi^2=27.4$ against 35.5), which is consistent with the fact that, in our simulation, the losses to follow-up do not depend on the offer. This kind of check is precious: it separates the **robust** results (the conclusion does not move) from the **fragile** figures (the level of survival does depend on the assumption).

> 📒 **Practice.** Workbook, chapter 5: applications 5.2 and 5.3, exercises 5.4 to 5.6.

> ✅ **Key takeaways**
> - **Kaplan-Meier**: $\hat S(t)=\prod_{t_j\le t}(1-d_j/n_j)$, where $n_j$ is the size of the risk set (censored customers stay in it until they are censored, then exit). It is the **nonparametric** maximum likelihood estimator.
> - **Greenwood**: $\mathrm{Var}\,\hat S\approx\hat S^2\sum d_j/[n_j(n_j-d_j)]$; prefer the **log-log** intervals, which stay within $[0,1]$.
> - The **median** is read off the curve; the **mean duration** is not defined if the curve does not go down to 0, hence the **RMST** (area up to a horizon $\tau$).
> - The **log-rank** test compares groups by accumulating, time after time, observed departures and those expected under $H_0$; it is most powerful under proportional hazards.
> - A **late entry** requires including a customer in the risk set only **after** they enter; forgetting this overestimates survival.
> - The tail of the curve is fragile (few customers at risk), and non-informative censoring is an assumption that can be put to the test with a sensitivity analysis.
