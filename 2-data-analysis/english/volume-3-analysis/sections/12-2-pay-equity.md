## 12.2 Pay and equity

This section deals with the most delicate question of the chapter: are salaries fair? It first describes salaries by job and what explains them (the job, tenure), then measures the **raw gap** and the **adjusted gap** between women and men, introduces the **compa-ratio**, and ends with the **precautions** to take when handling pay data.

### 12.2.1 Salaries by job, and the small-group rule

Pay is the most sensitive variable in the file. Let us start with the simplest of descriptions: the monthly gross salary by job for the latest year, 2025. When a group is very small, the summary **identifies** the person: if only one employee holds a job, its median is their salary. This is why we **do not display** groups of fewer than five people.

```python
d25 = ey[ey["year"] == 2025]
t = d25.groupby("job")["monthly_gross_salary"].agg(["count", "median", "min", "max"]).round(0)
t.loc[t["count"] < 5, ["median", "min", "max"]] = np.nan          # small groups: not published
print(t)
```
<!--output-->
```text
                count  median     min     max
job                                          
Cashier             7  2096.0  2021.0  2261.0
Logistics          13  2295.0  2072.0  2571.0
Manager             3     NaN     NaN     NaN
Service agent       6  2313.0  2260.0  2609.0
Shop assistant     19  2256.0  2013.0  2540.0
```

```python hide
NUM("n_25", len(d25))
g = d25.groupby("job")["monthly_gross_salary"].agg(["count", "median"])
NUM("med_assist", g.loc["Shop assistant", "median"], 0)
NUM("n_small", int((g["count"] < 5).sum())); NUM("n_jobs", len(g))
NUM("n_mgr_25", int(g.loc["Manager", "count"]))
```
<!--output-->
```text
NUM n_25 48
NUM med_assist 2,256
NUM n_small 1
NUM n_jobs 5
NUM n_mgr_25 3
```

In 2025, 48 employees are present. The median salary of a shop assistant is \$2,256 gross per month. Of the 5 jobs present, **1 has fewer than five people** ("Manager": 3 people): its salaries are hidden (`NaN`). This is not squeamishness, it is protection for the people concerned, and a direct application of the principles of section 5.4.2 of Volume II. Beware of the minimum and the maximum too: even in a group of seven, each of them is **one person's salary**. We show them because the data are fictional; in a report meant to circulate, keep the median or, in groups large enough, the quartiles.

### 12.2.2 What explains a salary: the job and tenure

Two factors explain most of the salary differences in a small company: the **job** (a manager is paid more than a cashier) and **tenure** (raises accumulate). A regression of the **logarithm** of salary on these two variables and the year (chapter 3) gives coefficients that read as **percentages**: a coefficient of 0.01 means about +1%.

```python
m0 = smf.ols("np.log(monthly_gross_salary) ~ C(job) + tenure + C(year)", data=ey).fit()
print(round(m0.params["tenure"] * 100, 2), "% of salary per year of tenure | R²:", round(m0.rsquared, 2))
```
<!--output-->
```text
1.13 % of salary per year of tenure | R²: 0.93
```

```python hide
NUM("ten_pct", m0.params["tenure"] * 100, 2); NUM("r2_m0", m0.rsquared, 2)
NUM("inflation_pct", (np.exp(m0.params["C(year)[T.2025]"]) - 1) * 100, 1)
```
<!--output-->
```text
NUM ten_pct 1.13
NUM r2_m0 0.93
NUM inflation_pct 9.2
```

Each year of tenure goes with a salary about **1.13%** higher, for the same job and the same year; job, tenure, and year explain 93% of the variance of log salary (an R² of 0.93: the rest is individual "noise"). The coefficient of the year 2025 relative to 2021 corresponds to a general increase of about 9.2% over four years.

### 12.2.3 The raw gap between women and men

The **raw gap** is the difference in average salary between two groups, taking nothing else into account. It is the figure you find in the press, and the one the owner would compute first.

```python
raw = d25.groupby("gender")["monthly_gross_salary"].agg(["count", "mean"]).round(0)
raw_gap = raw.loc["F", "mean"] / raw.loc["M", "mean"] - 1
print(raw)
print("raw gap, women relative to men:", round(raw_gap * 100, 1), "%")
```
<!--output-->
```text
        count    mean
gender               
F          25  2300.0
M          23  2368.0
raw gap, women relative to men: -2.9 %
```

```python hide
NUM("n_f_25", int(raw.loc["F", "count"])); NUM("n_m_25", int(raw.loc["M", "count"]))
NUM("sal_f", raw.loc["F", "mean"], 0); NUM("sal_m", raw.loc["M", "mean"], 0); NUM("raw_gap", abs(raw_gap) * 100, 1)
all_years = ey.groupby("gender")["monthly_gross_salary"].mean()
NUM("raw_gap_all", abs(all_years["F"] / all_years["M"] - 1) * 100, 1)
cp = pd.crosstab(emp["job"], emp["gender"])
NUM("n_small_cells", int((cp < 5).sum().sum())); NUM("n_cells", int(cp.size))
```
<!--output-->
```text
NUM n_f_25 25
NUM n_m_25 23
NUM sal_f 2,300
NUM sal_m 2,368
NUM raw_gap 2.9
NUM raw_gap_all 3.9
NUM n_small_cells 5
NUM n_cells 12
```

In 2025, the 25 women earn on average \$2,300 gross per month and the 23 men \$2,368: a **raw gap of 2.9%** to the disadvantage of women (over all five years: 3.9%). But is the comparison fair? Part of the gap could come from a **different distribution across jobs**: if women held more of the lower-paid jobs, the raw gap would measure that, not a difference "for the same job".

The table of headcounts by job and gender also shows the difficulty: of 12 cells (job × gender), **5 have fewer than five people**. A job-by-job comparison is therefore not workable; we need a model that **adjusts** overall.

### 12.2.4 The adjusted gap: "all else being equal"

The **adjusted gap** compares people who are **comparable**: same job, same tenure, same year. We estimate it with the regression of log salary, adding a gender variable to the previous ones. Since the rows of one employee are usually correlated from one year to the next, we compute the standard errors **grouped by employee** (cluster-robust errors): without this, the interval would generally be too narrow.

```python
formula = "np.log(monthly_gross_salary) ~ C(gender, Treatment('M')) + C(job) + tenure + C(year)"
m1 = smf.ols(formula, data=ey).fit(cov_type="cluster", cov_kwds={"groups": ey["employee_id"]})
key = "C(gender, Treatment('M'))[T.F]"
b = m1.params[key]
low, high = m1.conf_int().loc[key]
gap, g_low, g_high = [round((np.exp(v) - 1) * 100, 1) for v in (b, low, high)]
print(gap, "% [", g_low, ";", g_high, "]")
```
<!--output-->
```text
-3.8 % [ -4.5 ; -3.0 ]
```

```python hide
NUM("adj", abs(np.exp(b) - 1) * 100, 1); NUM("adj_low", abs(np.exp(high) - 1) * 100, 1); NUM("adj_high", abs(np.exp(low) - 1) * 100, 1)
NUM("adj_p", m1.pvalues[key], 4)
NUM("adj_dollars", abs(raw.loc["M", "mean"] * (np.exp(b) - 1)), 0)
```
<!--output-->
```text
NUM adj 3.8
NUM adj_low 3.0
NUM adj_high 4.5
NUM adj_p 0.0000
NUM adj_dollars 89
```

For the same job, tenure, and year, women earn on average **3.8%** less than men, with a 95% interval from 3.0% to 4.5%. The adjusted gap is **of the same order as the raw gap** over the whole period (3.9%): the distribution across jobs therefore does not explain the difference. In dollars, it amounts to about \$89 gross per month for an average male salary.

> ⚠️ **What this figure says, and does not say.** It says that **a difference in pay remains** between women and men once job, tenure, and year are taken into account. It does not say **why**: neither that it results from discrimination (that requires another kind of investigation), nor that it does not. Other factors that are not in our data could produce it: part-time work, negotiation at hiring, the actual responsibilities behind the same job title, previous career. The annual rating is in the file, but we did not include it: a rating can itself be biased. In the other direction, adjusting for the job **hides** any unequal access to the better-paid jobs. The word "unexplained" refers to what **our variables** do not explain, not to what **the world** does not explain.

> 🧪 **Remark: the built-in truth.** In these simulated data, women's salaries were programmed 3% lower for the same job, tenure, and year. The analysis finds 3.8%, with an interval whose lower end (3.0%) just reaches that value: the sign and the order of magnitude are right, the decimal is not. Here we know where the gap comes from because we wrote it; with real data, the same result would leave the cause open.

> 💡 **Intuition.** The raw gap answers "how much less do women as a whole earn than men as a whole?"; the adjusted gap answers "how much less does a woman earn than a **comparable** man?". Both questions are legitimate, but they are not the same, and they must not be confused when you communicate.

### 12.2.5 The compa-ratio

A metric widely used in compensation is the **compa-ratio**: a person's salary divided by a **reference salary for their job**. The usual reference is the **midpoint of the job's pay range**. Our shop has no pay ranges, so we divide by the **median salary of the job** (in the same year), which some companies also do: always say which reference you used. It is 1 for a median salary, 0.9 for a salary 10% lower. It lets you compare different jobs on the same scale and spot salaries well below the internal reference.

```python hide
cr = ey["compa_ratio"]
NUM("cr_q10", cr.quantile(0.10), 2); NUM("cr_q90", cr.quantile(0.90), 2)
NUM("cr_under", (cr < 0.95).mean() * 100, 0)
crg = ey.groupby("gender")["compa_ratio"].agg(["mean", lambda s: (s < 0.95).mean() * 100])
NUM("cr_f", crg.loc["F", "mean"], 3); NUM("cr_m", crg.loc["M", "mean"], 3)
NUM("under_f", crg.loc["F"].iloc[1], 0); NUM("under_m", crg.loc["M"].iloc[1], 0)
fig, ax = plt.subplots(figsize=(6.6, 3.3))
bins = np.linspace(0.85, 1.2, 25)
ax.hist(ey.loc[ey["gender"] == "M", "compa_ratio"], bins=bins, alpha=0.75, color=BLUE, label="Men")
ax.hist(ey.loc[ey["gender"] == "F", "compa_ratio"], bins=bins, alpha=0.75, color=ORANGE, label="Women")
ax.axvline(1, color=INK2, lw=1, ls="--")
ax.set_xlabel("Compa-ratio (salary / median of the job and year)"); ax.set_ylabel("Employee-years"); ax.legend(frameon=False)
ax.set_title("Women are concentrated slightly below the median of their job", loc="left")
fig.savefig("figures/ch12-compa-ratio.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```
<!--output-->
```text
NUM cr_q10 0.94
NUM cr_q90 1.07
NUM cr_under 14
NUM cr_f 0.985
NUM cr_m 1.024
NUM under_f 22
NUM under_m 5
```

Eight employee-years in ten have a compa-ratio between 0.94 (10% of salaries are below it) and 1.07 (10% are above it); 14% have a compa-ratio **below 0.95**. The average is 0.985 for women and 1.024 for men; the share of salaries below 0.95 times the median is 22% for women against 5% for men.

![Distribution of the compa-ratio by gender: the distributions overlap widely, with a slight shift to the left for women.](figures/ch12-compa-ratio.png)

> 🧪 **Remark.** A person's compa-ratio depends on the reference group (their job and the year): for a job held by two people, the compa-ratio means nothing. As always in HR, a metric is readable only if the group is **large enough**.

> 📒 **Practice.** Workbook, chapter 12: application 12.4, exercises 12.5 and 12.6.

### 12.2.6 Precautions to take

A pay gap is a figure that can change someone's life, for better or for worse. Six precautions are required of the analyst.

**State the definition.** Gross or net? With or without bonuses? Full-time equivalent or actual? Any comparison assumes salaries defined in the same way (Volume II, section 4.2).

**Give the uncertainty.** The 3.8% gap is known to lie between 3.0% and 4.5% (at the 95% level): communicate the range, and the size of the sample (here 64 people over five years).

**Name what is missing.** Say explicitly that part-time work, individual ratings, negotiation at hiring, and the actual content of the jobs are not controlled for.

**Protect small groups.** Never publish a salary, a gap, or a rate for a group of fewer than five people (section 12.2.1; Volume II, section 5.4.2). In a small company, results by department or by team often identify people. Also check that a hidden cell cannot be recovered by subtraction from a published total.

**Limit access.** Individual pay data are shared only within the planned framework (management, the person in charge of payroll); whenever possible, the analyst works on **pseudonymized** data (Volume II, section 5.2).

**Do not conclude in place of the people in charge.** An adjusted gap is a starting point for an **investigation** (a review of hiring, promotion, and negotiation policies), not a verdict. The legal or disciplinary conclusion does not belong to the analyst.

> ✅ **Key takeaways.**
> - **Job** and **tenure** explain most of the salaries; the coefficients of a regression of **log salary** read as percentages.
> - The **raw gap** compares groups; the **adjusted gap** compares comparable people, with standard errors **grouped by person**.
> - An adjusted gap **signals** a question; it neither proves nor disproves discrimination.
> - The **compa-ratio** (salary / median of the job) compares different jobs, provided the groups are large enough.
> - **Protect**: written definitions, interval communicated, small groups hidden, limited access.
