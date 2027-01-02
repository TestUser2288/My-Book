# Chapter 12: ➕ HR Analytics — exercises and applications

> 🧭 This workbook chapter goes with supplementary chapter 12 of the book. The **applications** take up, in small steps, the studies of sections 12.1 to 12.3 on the shop's data; the **exercises** (⭐ easy, ⭐⭐ medium, ⭐⭐⭐ hard) ask for calculations by hand, then code; the **solutions** are at the end. The data are **simulated** (fixed seeds) and **small** (245 rows, 20 departures): keep that size in mind. The chapter is **self-contained**.

```python
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
from scipy import stats
import statsmodels.api as sm
import statsmodels.formula.api as smf
import tools_ch12 as O

ey, dep, emp = O.load()
print(len(ey), "employee-years |", ey["employee_id"].nunique(), "employees |",
      int(ey["left_during_year"].sum()), "departures")
```
<!--output-->
```text
245 employee-years | 64 employees | 20 departures
```

```python hide
def NUM(k, v, nd=None):
    if nd is not None:
        v = f"{v:,.{nd}f}"
    elif isinstance(v, (int, np.integer)):
        v = f"{int(v):,}"
    print("NUM", k, str(v).replace("-", "−", 1) if str(v).startswith("-") else v)
```

## Applications

### Application 12.1 — Turnover, interval, and reasons (sections 12.1.1 to 12.1.3)

**Goal.** Compute the turnover rates by year with their exact interval, then isolate voluntary turnover.

**Step 1: by year.**

```python
rows = []
for year, g in ey.groupby("year"):
    k, E = int(g["left_during_year"].sum()), len(g)
    t, low, high = O.poisson_ci(k, E)
    rows.append((year, E, k, round(t * 100, 1), round(low * 100, 1), round(high * 100, 1)))
cols = ["year", "headcount", "departures", "rate %", "low", "high"]
print(pd.DataFrame(rows, columns=cols).to_string(index=False))
```
<!--output-->
```text
 year  headcount  departures  rate %  low  high
 2021         47           5    10.6  3.5  24.8
 2022         48           5    10.4  3.4  24.3
 2023         50           2     4.0  0.5  14.4
 2024         52           4     7.7  2.1  19.7
 2025         48           4     8.3  2.3  21.3
```

**Step 2: voluntary turnover.** We keep only the resignations.

```python
res = dep[dep["reason"] == "resignation"]
k = len(res); E = len(ey)
t, low, high = O.poisson_ci(k, E)
print(k, "resignations | rate:", round(t * 100, 1),
      "% [", round(low * 100, 1), ";", round(high * 100, 1), "]")
```
<!--output-->
```text
14 resignations | rate: 5.7 % [ 3.1 ; 9.6 ]
```

```python hide
NUM("a1_k", k); NUM("a1_t", t * 100, 1); NUM("a1_low", low * 100, 1); NUM("a1_high", high * 100, 1)
a23 = ey[ey["year"] == 2023]; a21 = ey[ey["year"] == 2021]
t23 = O.poisson_ci(int(a23["left_during_year"].sum()), len(a23)); t21 = O.poisson_ci(int(a21["left_during_year"].sum()), len(a21))
NUM("a1_overlap", 1 if t23[2] > t21[1] else 0)
```
<!--output-->
```text
NUM a1_k 14
NUM a1_t 5.7
NUM a1_low 3.1
NUM a1_high 9.6
NUM a1_overlap 1
```

There are 14 resignations, or a voluntary turnover rate of 5.7% (interval from 3.1% to 9.6%).

**Your turn.** Do the intervals of 2021 and 2023 overlap? What do you conclude about the apparent drop in 2023?

*Hint: yes, the upper bound of 2023 (14.4%) is well above the lower bound of 2021 (3.5%). The drop of 2023 is compatible with chance; it would take more departures to confirm it.*

### Application 12.2 — Comparing teams, and absenteeism (sections 12.1.4 and 12.1.5)

**Goal.** Compute the rates by site, then relate absences to overtime.

**Step 1: by site, with intervals.**

```python
for site, g in ey.groupby("site"):
    t, low, high = O.poisson_ci(int(g["left_during_year"].sum()), len(g))
    print(site, len(g), "person-years |", round(t * 100, 1),
          "% [", round(low * 100, 1), ";", round(high * 100, 1), "]")
```
<!--output-->
```text
Head office 30 person-years | 13.3 % [ 3.6 ; 34.1 ]
Shop 155 person-years | 7.7 % [ 4.0 ; 13.5 ]
Warehouse 60 person-years | 6.7 % [ 1.8 ; 17.1 ]
```

**Step 2: absenteeism and overtime.**

```python
slope, intercept = np.polyfit(ey["monthly_overtime_hours"], ey["absence_days"], 1)
r, p = stats.pearsonr(ey["monthly_overtime_hours"], ey["absence_days"])
print("slope:", round(slope, 2), "days per overtime hour | correlation:", round(r, 2), "| p:", f"{p:.0e}")
```
<!--output-->
```text
slope: 0.47 days per overtime hour | correlation: 0.43 | p: 2e-12
```

```python hide
NUM("a2_slope", slope, 2); NUM("a2_r", r, 2)
NUM("a2_ten", slope * 10, 1)
```
<!--output-->
```text
NUM a2_slope 0.47
NUM a2_r 0.43
NUM a2_ten 4.7
```

Each monthly overtime hour goes with **0.47 more absence days** a year (a correlation of 0.43): ten more hours go with 4.7 more absence days.

**Your turn.** Can we say that overtime *causes* the absences? What information is missing?

*Hint: no, all we have is an observed correlation. We would need to know **who** works overtime and why (understaffing, volunteering), and to follow the same people **before and after** a change in the organization.*

### Application 12.3 — Survival curve (section 12.1.6)

**Goal.** Estimate length of stay and compare two groups.

**Step 1: Kaplan-Meier.**

```python
from lifelines import KaplanMeierFitter
du = O.durations(ey, dep)
km = KaplanMeierFitter().fit(du["end"], du["left"], entry=du["entry"])
print({t: round(float(km.survival_function_at_times([t]).iloc[0]), 2) for t in (1, 3, 5, 8)})
```
<!--output-->
```text
{1: 0.9, 3: 0.73, 5: 0.53, 8: 0.44}
```

**Step 2: two groups, the shop and the other sites.**

```python
du["site"] = emp.set_index("employee_id")["site"].reindex(du.index).values
for name, mask in (("Shop", du["site"] == "Shop"), ("Other sites", du["site"] != "Shop")):
    d_ = du[mask]
    k = KaplanMeierFitter().fit(d_["end"], d_["left"], entry=d_["entry"])
    ci = k.confidence_interval_
    low, high = (ci[ci.index <= 5].iloc[-1] * 100).round()
    s5 = float(k.survival_function_at_times([5]).iloc[0]) * 100
    print(name, len(d_), "| stays 5 years:", round(s5), "% [", int(low), ";", int(high), "]")
```
<!--output-->
```text
Shop 38 | stays 5 years: 56 % [ 32 ; 74 ]
Other sites 26 | stays 5 years: 45 % [ 18 ; 69 ]
```

```python hide
d_s = du[du["site"] == "Shop"]; d_o = du[du["site"] != "Shop"]
ks = KaplanMeierFitter().fit(d_s["end"], d_s["left"], entry=d_s["entry"]); ko = KaplanMeierFitter().fit(d_o["end"], d_o["left"], entry=d_o["entry"])
NUM("a3_s", ks.survival_function_at_times([5]).iloc[0] * 100, 0); NUM("a3_o", ko.survival_function_at_times([5]).iloc[0] * 100, 0)
from lifelines.statistics import logrank_test
lr = logrank_test(d_s["end"], d_o["end"], d_s["left"], d_o["left"])
NUM("a3_p", lr.p_value, 2)
from lifelines import CoxPHFitter
cox = CoxPHFitter().fit(du.assign(shop=(du["site"] == "Shop").astype(int))[["entry", "end", "left", "shop"]], "end", "left", entry_col="entry")
NUM("a3_p_cox", cox.summary.loc["shop", "p"], 2)
```
<!--output-->
```text
NUM a3_s 56
NUM a3_o 45
NUM a3_p 0.69
NUM a3_p_cox 0.70
```

At five years, 56% of the shop's employees and 45% of those at the other sites are still there; the log-rank test (`lifelines.statistics.logrank_test`), which compares two whole curves, gives a p-value of 0.69. This test ignores left truncation; a Cox model, which takes it into account, gives 0.70: same conclusion.

**Your turn.** Are these two curves different? What would a headcount ten times larger change?

*Hint: with a p-value of 0.69, we cannot claim a difference, and the two intervals overlap widely. A headcount ten times larger would divide the width of the intervals by about three (the square root of ten): a gap of eleven points like this one would only just become detectable, a gap of a few points still would not.*

### Application 12.4 — Raw gap, adjusted gap, compa-ratio (section 12.2)

**Goal.** Measure the pay gap between women and men before and after adjustment, and read the compa-ratios.

**Step 1: raw, over all five years.**

```python
raw = ey.groupby("gender")["monthly_gross_salary"].mean()
print(raw.round(0).to_dict(), "| raw gap:", round((raw["F"] / raw["M"] - 1) * 100, 1), "%")
```
<!--output-->
```text
{'F': 2147.0, 'M': 2235.0} | raw gap: -3.9 %
```

**Step 2: adjusted, with standard errors grouped by employee.**

```python
formula = "np.log(monthly_gross_salary) ~ C(gender, Treatment('M')) + C(job) + tenure + C(year)"
m = smf.ols(formula, data=ey).fit(cov_type="cluster", cov_kwds={"groups": ey["employee_id"]})
key = "C(gender, Treatment('M'))[T.F]"
gap, lo, hi = [(np.exp(v) - 1) * 100 for v in (m.params[key], *m.conf_int().loc[key])]
print("adjusted gap:", round(gap, 1), "% [", round(lo, 1), ";", round(hi, 1), "]")
```
<!--output-->
```text
adjusted gap: -3.8 % [ -4.5 ; -3.0 ]
```

**Step 3: the compa-ratio by job.**

```python
print(ey.groupby("job")["compa_ratio"].agg(["count", "mean", "min", "max"]).round(2))
```
<!--output-->
```text
                count  mean   min   max
job                                    
Administrative      2  1.00  1.00  1.00
Cashier            45  1.00  0.93  1.16
Logistics          60  1.00  0.90  1.12
Manager            14  1.01  0.92  1.11
Service agent      28  1.01  0.95  1.13
Shop assistant     96  1.00  0.89  1.13
```

```python hide
NUM("a4_raw", abs(raw["F"] / raw["M"] - 1) * 100, 1); NUM("a4_adj", abs(gap), 1)
NUM("a4_low", abs(hi), 1); NUM("a4_high", abs(lo), 1)
m_naive = smf.ols(formula, data=ey).fit()
w = lambda r: r.conf_int().loc[key][1] - r.conf_int().loc[key][0]
NUM("a4_ci_naive", w(m_naive) / w(m), 2)
```
<!--output-->
```text
NUM a4_raw 3.9
NUM a4_adj 3.8
NUM a4_low 3.0
NUM a4_high 4.5
NUM a4_ci_naive 1.08
```

The raw gap is 3.9% and the adjusted gap 3.8%, both to the disadvantage of women (interval of the adjusted gap: from 3.0% to 4.5%). Without grouping by employee, the interval would here be 1.08 times as wide as the grouped one, hence almost the same: in these simulated data, the random part of a salary is redrawn every year. In real data, a person who is paid a little above the others usually stays so from year to year, and the ungrouped interval would be much too narrow: always group.

**Your turn.** In jobs with fewer than five people, what do you do with the compa-ratio? What would you tell the owner about the adjusted gap?

*Hint: do **not publish** the compa-ratios of jobs with fewer than five people (they identify individuals and measure nothing). Here, "Administrative" (one person) and "Manager" (three people in 2025) would be hidden. To the owner: "for the same job and tenure, a gap of 3.8% to the disadvantage of women remains; it is a signal to examine (hiring, promotion, and negotiation policies), not proof of discrimination; our data contain neither part-time work nor any evaluation of the jobs themselves".*

### Application 12.5 — A departure model and its power (section 12.3)

**Goal.** Fit the model, evaluate its performance, then measure power by simulation.

**Step 1: fit and cross-validated AUC.**

```python
from sklearn.model_selection import RepeatedStratifiedKFold, cross_val_score
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
cols = ["monthly_overtime_hours", "compa_ratio", "promo_3y", "rating", "tenure"]
X, y = ey[cols], ey["left_during_year"]
model = make_pipeline(StandardScaler(), LogisticRegression(C=0.5, max_iter=1000))
folds = RepeatedStratifiedKFold(n_splits=5, n_repeats=20, random_state=0)
auc = cross_val_score(model, X, y, cv=folds, scoring="roc_auc")
print(round(auc.mean(), 2), np.percentile(auc, [2.5, 97.5]).round(2))
```
<!--output-->
```text
0.53 [0.3  0.73]
```

**Step 2: power, by simulation.** We simulate 40 companies of the same size and count how many times the effect of overtime is detected.

```python
import analysis_data_a3 as G
ot = "monthly_overtime_hours"

def prepare(p):
    p = p.sort_values(["employee_id", "year"])
    median = p.groupby(["job", "year"])["monthly_gross_salary"].transform("median")
    p["compa_ratio"] = p["monthly_gross_salary"] / median
    promo = p.groupby("employee_id")["promotion"]
    p["promo_3y"] = promo.transform(lambda s: s.rolling(3, min_periods=1).max())
    return p

def detects(p):
    r = sm.Logit(p["left_during_year"], sm.add_constant(p[cols])).fit(disp=0)
    return bool(r.params[ot] > 0 and r.pvalues[ot] < 0.05)

print(sum(detects(prepare(G.hr(seed=9000 + i)[1])) for i in range(40)), "detections out of 40")
```
<!--output-->
```text
5 detections out of 40
```

```python hide
NUM("a5_auc", auc.mean(), 2); NUM("a5_low", np.percentile(auc, 2.5), 2); NUM("a5_high", np.percentile(auc, 97.5), 2)
NUM("a5_det", sum(detects(prepare(G.hr(seed=9000 + i)[1])) for i in range(40)))
```
<!--output-->
```text
NUM a5_auc 0.53
NUM a5_low 0.30
NUM a5_high 0.73
NUM a5_det 5
```

The mean AUC is 0.53 (from 0.30 to 0.73 depending on the split), and the effect of overtime is detected in 5 draws out of 40.

**Your turn.** What do you answer to a management team that wants "a departure risk score for each employee"?

*Hint: with these data, nothing shows that such a score predicts better than chance (AUC close to 0.5); it would take about ten times more departures just to detect the effect of overtime reliably (exercise 12.8). Besides, an individual score raises questions of information, fairness, and use: first propose an **engagement survey** and **interviews**.*

## Exercises

### Exercise 12.1 ⭐ — Turnover by hand (section 12.1.2)

A team has 52 people during the year and records 4 departures, 3 of them resignations. Compute the turnover rate and the voluntary turnover rate.

### Exercise 12.2 ⭐⭐ — An exact Poisson interval (section 12.1.2)

For 4 departures in 52 person-years, compute the 95% Garwood interval of the rate with the chi-square quantiles ($\chi^2_{0.025;\,8}/2$ and $\chi^2_{0.975;\,10}/2$), then check with `O.poisson_ci`.

### Exercise 12.3 ⭐⭐ — Kaplan-Meier by hand (section 12.1.6)

Six employees are observed, with lengths of stay of 0.5 (left), 1 (left), 1 (still there), 2 (left), 3 (still there), and 4 years (left). Compute by hand the survival curve at each departure, then check with `lifelines`.

### Exercise 12.4 ⭐ — Absenteeism and cost (section 12.1.5)

An employee is absent 8.5 days a year on average for 218 scheduled days. Compute the absenteeism rate. If the average monthly gross salary is \$2,100, estimate the annual cost of absences for 50 people (counting only the salary, assuming absences are paid, and leaving out replacements).

### Exercise 12.5 ⭐⭐ — Raw versus adjusted on an example (section 12.2.4)

Two jobs: "A" (salary \$2,000) has 30 men and 10 women; "B" (salary \$3,000) has 10 men and 30 women. In each job, women earn 3% less than men. Compute the overall raw gap, then the gap "for the same job". What does the example show?

### Exercise 12.6 ⭐⭐ — Compa-ratio and small groups (section 12.2.5)

A job has four people with salaries of \$2,000, \$2,100, \$2,200, and \$3,500. Compute the median and the compa-ratios. What do you think of the compa-ratio of the person at \$3,500, and of publishing it?

### Exercise 12.7 ⭐⭐ — How many years of data? (section 12.3.1)

We observe about 8% of departures a year in a team of 50 people. How many years of data would it take to have 10 events per variable with 5 explanatory variables? What do you conclude?

### Exercise 12.8 ⭐⭐⭐ — Power according to size (section 12.3.4)

Simulate the power to detect the effect of overtime for one, three, and ten companies stacked together (same rules, `G.hr`). Plot or tabulate the power against the number of events.

### Exercise 12.9 ⭐⭐⭐ — Auditing a model (section 12.3.5)

Fit the model of section 12.3 and compute the mean predicted risk by gender and by site. Is gender in the model? Does a gap in risk between groups mean anything? Write a five-line recommendation to the owner.

## Solutions

### Solution 12.1

Turnover rate $=4/52\approx7.7\%$; voluntary turnover $=3/52\approx5.8\%$. With so few departures, a single departure more or less changes the rate by almost two points.

```python
print(round(4 / 52 * 100, 1), round(3 / 52 * 100, 1), round(1 / 52 * 100, 1))
```
<!--output-->
```text
7.7 5.8 1.9
```

### Solution 12.2

By hand: lower limit $=\chi^2_{0.025;\,8}/2/52=2.18/2/52\approx0.0210$; upper limit $=\chi^2_{0.975;\,10}/2/52=20.48/2/52\approx0.1969$. The interval therefore runs from about 2.1% to 19.7%.

```python
t, low, high = O.poisson_ci(4, 52)
print(round(stats.chi2.ppf(0.025, 8) / 2, 2), round(stats.chi2.ppf(0.975, 10) / 2, 2), "|",
      round(t * 100, 1), round(low * 100, 1), round(high * 100, 1))
```
<!--output-->
```text
1.09 10.24 | 7.7 2.1 19.7
```

```python hide
t, low, high = O.poisson_ci(4, 52)
NUM("c2_low", low * 100, 1); NUM("c2_high", high * 100, 1); NUM("c2_ratio", high / low, 0)
```
<!--output-->
```text
NUM c2_low 2.1
NUM c2_high 19.7
NUM c2_ratio 9
```

Four departures among 52 people give a rate of 7.7% **with an interval from 2.1% to 19.7%**: the upper bound is 9 times the lower bound.

### Solution 12.3

By hand. At 0.5 years: 6 people at risk, 1 departure, $S=5/6\approx0.833$. At 1 year: 5 at risk, 1 departure (the person "still there" at 1 year leaves the risk set afterward), $S=0.833\times4/5\approx0.667$. At 2 years: 3 at risk (the durations 2, 3, and 4), 1 departure, $S=0.667\times2/3\approx0.444$. At 4 years: 1 at risk, 1 departure, $S=0.444\times0=0$.

Remark: at 1 year, the convention is to count the departures **before** the people who drop out of observation at the same duration; we therefore keep 5 people at risk.

```python
from lifelines import KaplanMeierFitter
kmf = KaplanMeierFitter().fit([0.5, 1, 1, 2, 3, 4], [1, 1, 0, 1, 0, 1])
print(kmf.survival_function_.round(3).T.to_string())
```
<!--output-->
```text
timeline     0.0    0.5    1.0    2.0    3.0  4.0
KM_estimate  1.0  0.833  0.667  0.444  0.444  0.0
```

### Solution 12.4

Absenteeism rate $=8.5/218\approx3.9\%$. One day's salary is about $2{,}100\times12/218\approx115.6$ dollars; the average absence costs $8.5\times115.6\approx983$ dollars per person per year, or about \$49,000 for 50 people. This is a **minimum** cost (it ignores replacements, lost business, and the workload shifted onto others).

```python
day = 2100 * 12 / 218
print(round(8.5 / 218 * 100, 1), round(day, 1), round(8.5 * day), round(8.5 * day * 50))
```
<!--output-->
```text
3.9 115.6 983 49128
```

### Solution 12.5

Men's average salary: job A, \$2,000 (30 men); job B, \$3,000 (10 men); average $=(30\times2000+10\times3000)/40=2250$ dollars. Women's: job A, $0.97\times2000=1940$ dollars (10 women); job B, $0.97\times3000=2910$ dollars (30 women); average $=(10\times1940+30\times2910)/40=2667.5$ dollars. The raw gap is $2667.5/2250-1\approx+18.6\%$: women seem **better paid**, whereas **for the same job** they earn 3% **less**.

```python
m_avg = (30 * 2000 + 10 * 3000) / 40
f_avg = (10 * 0.97 * 2000 + 30 * 0.97 * 3000) / 40
print(round(m_avg), round(f_avg), round((f_avg / m_avg - 1) * 100, 1), "% raw | -3% for the same job")
```
<!--output-->
```text
2250 2668 18.6 % raw | -3% for the same job
```

The example is a Simpson's paradox: the **distribution across jobs** (women are more numerous in the better-paid job) hides the gap for the same job. Hence the value of **looking at both**, raw and adjusted, and of never communicating one without the other.

### Solution 12.6

```python
s = np.array([2000, 2100, 2200, 3500])
print(np.median(s), (s / np.median(s)).round(2))
```
<!--output-->
```text
2150.0 [0.93 0.98 1.02 1.63]
```

The median is $(2100+2200)/2=2{,}150$; the compa-ratios are 0.93, 0.98, 1.02, and **1.63**. The compa-ratio of the person at \$3,500 is high but measures almost nothing: the median of four people is unstable. Above all, **publishing** this compa-ratio in a table by job **identifies** this person (their pay can be deduced from the median and the ratio): groups of fewer than five people are hidden.

### Solution 12.7

We need $10\times5=50$ events. With about $50\times0.08=4$ departures a year, it would take **12 to 13 years** of data (not to mention that headcounts and conditions change over twelve years).

```python
print(10 * 5, 50 * 0.08, round(10 * 5 / (50 * 0.08), 1))
```
<!--output-->
```text
50 4.0 12.5
```

Conclusion: with a small team, we cannot fit a reliable model with five variables; we must either **pool companies or sites**, or **reduce the model** to one or two variables (for example, overtime alone), or settle for **descriptive statistics with intervals**.

### Solution 12.8

We reuse `prepare` and `detects` from application 12.5.

```python
def stack(seed, size):
    panels = [prepare(G.hr(seed=seed + j)[1]) for j in range(size)]
    return pd.concat([p.assign(employee_id=p["employee_id"] + 1000 * j) for j, p in enumerate(panels)])

results = {}
for size in (1, 3, 10):
    samples = [stack(9500 + rep * 20, size) for rep in range(25)]
    events = np.mean([g["left_during_year"].sum() for g in samples])
    results[size] = (round(float(events)), sum(detects(g) for g in samples) / 25 * 100)
print(results)
```
<!--output-->
```text
{1: (19, 12.0), 3: (58, 36.0), 10: (190, 80.0)}
```

```python hide
for t, (e, pw) in results.items():
    NUM(f"c8_e{t}", e); NUM(f"c8_p{t}", pw, 0)
```
<!--output-->
```text
NUM c8_e1 19
NUM c8_p1 12
NUM c8_e3 58
NUM c8_p3 36
NUM c8_e10 190
NUM c8_p10 80
```

With one company (19 departures on average), the power is 12%; with three (58 departures), 36%; with ten (190 departures), **80%**. Power grows with the **number of events**: with so few departures among the rows, it is the departures that limit the analysis. (With only 25 repetitions, each power is known to within fifteen points or so: keep the order of magnitude.)

### Solution 12.9

```python
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
cols = ["monthly_overtime_hours", "compa_ratio", "promo_3y", "rating", "tenure"]
mod = make_pipeline(StandardScaler(), LogisticRegression(C=0.5, max_iter=1000))
mod.fit(ey[cols], ey["left_during_year"])
ey["risk"] = mod.predict_proba(ey[cols])[:, 1]
for key in ("gender", "site"):
    print((ey.groupby(key)["risk"].mean() * 100).round(1).to_dict())
```
<!--output-->
```text
{'F': 9.2, 'M': 6.9}
{'Head office': 7.9, 'Shop': 8.1, 'Warehouse': 8.4}
```

```python hide
g_ = ey.groupby("gender")["risk"].mean() * 100; s_ = ey.groupby("site")["risk"].mean() * 100
NUM("c9_f", g_["F"], 1); NUM("c9_m", g_["M"], 1); NUM("c9_smin", s_.min(), 1); NUM("c9_smax", s_.max(), 1)
```
<!--output-->
```text
NUM c9_f 9.2
NUM c9_m 6.9
NUM c9_smin 7.9
NUM c9_smax 8.4
```

**Gender is not a variable of the model**. The mean predicted risk is 9.2% for women and 6.9% for men, and from 7.9% to 8.4% depending on the site: these gaps are **small and statistically fragile** (20 departures in all). The gap between women and men comes mostly from the compa-ratio, which is lower for women: the score reproduces the pay gap (section 12.3.5). In any case, a gap in predicted risk would mean nothing without knowing whether it corresponds to a **real** gap in departures.

A typical recommendation to the owner, in five lines: (1) *the data (245 rows, 20 departures) do not allow us to predict individual departures: the AUC is close to chance*; (2) *we therefore do not recommend an individual score*; (3) *we propose an anonymous engagement survey and systematic exit interviews*; (4) *on pay equity, an adjusted gap of about 3% to 4.5% calls for a review of the policies, with the people in charge*; (5) *any table by team of fewer than five people will be hidden*.
