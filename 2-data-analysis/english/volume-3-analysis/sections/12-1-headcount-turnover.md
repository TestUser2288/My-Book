## 12.1 Headcount, turnover, and absenteeism

This section sets up the basic metrics of an HR dashboard: **headcount**, **turnover rate**, **absenteeism**, and **length of stay**. For each one, it gives the formula, the calculation on the shop's data, and above all the **interval of uncertainty**, which small headcounts make wide.

### 12.1.1 Counting people

Before any rate, we must know what we are talking about: who is "in the headcount"? Does someone who left in March count for the year? Someone hired in November? Conventions differ; what matters is to choose **one**, write it down (Volume II, section 4.2), and stick to it. Here, a year's headcount is the number of employees present **at some point** in the year: one row of the file per person and per year.

```python
hc = ey.groupby("year").agg(headcount=("employee_id", "size"), departures=("left_during_year", "sum"))
hc["turnover_%"] = (hc["departures"] / hc["headcount"] * 100).round(1)
print(hc.T)
```
<!--output-->
```text
year        2021  2022  2023  2024  2025
headcount   47.0  48.0  50.0  52.0  48.0
departures   5.0   5.0   2.0   4.0   4.0
turnover_%  10.6  10.4   4.0   7.7   8.3
```

```python hide
for a in (2021, 2022, 2023, 2024, 2025):
    NUM(f"turn_{a}", hc.loc[a, "departures"] / hc.loc[a, "headcount"] * 100, 1)
NUM("turn_pooled", hc["departures"].sum() / hc["headcount"].sum() * 100, 1)
```
<!--output-->
```text
NUM turn_2021 10.6
NUM turn_2022 10.4
NUM turn_2023 4.0
NUM turn_2024 7.7
NUM turn_2025 8.3
NUM turn_pooled 8.2
```

The annual **turnover rate** is the ratio of the year's departures to the year's headcount (many companies divide by the **average** headcount; here the number of people present during the year stands in for it, which gives a slightly lower rate):

$$\text{turnover}=\frac{\text{departures in the year}}{\text{headcount of the year}}.$$

It is 10.6% in 2021, 10.4% in 2022, **4.0% in 2023**, 7.7% in 2024, and 8.3% in 2025, or 8.2% overall. A hasty reading would say: "turnover was more than halved in 2023, the situation improved, then got worse again." We will see that this is a story **the data do not support**.

### 12.1.2 A rate with its interval: the Poisson distribution

A number of departures is a **count** of rare events: it is naturally modeled by a **Poisson distribution** (Volume I, section 1.2.2) whose parameter is the departure rate per person-year. If $k$ departures are observed for an exposure of $E$ person-years, the estimated rate is $k/E$, and its **exact interval** (known as Garwood's) comes from the chi-square distribution: the `poisson_ci` function in `build/tools_ch12.py` computes it. We count each row of the file as one person-year, a simplification for people who arrived or left during the year.

```python
for year in (2021, 2023, 2025):
    k, E = int(hc.loc[year, "departures"]), int(hc.loc[year, "headcount"])
    t, low, high = O.poisson_ci(k, E)
    print(year, k, "departures for", E, "people:",
          round(t * 100, 1), "% [", round(low * 100, 1), ";", round(high * 100, 1), "]")
```
<!--output-->
```text
2021 5 departures for 47 people: 10.6 % [ 3.5 ; 24.8 ]
2023 2 departures for 50 people: 4.0 % [ 0.5 ; 14.4 ]
2025 4 departures for 48 people: 8.3 % [ 2.3 ; 21.3 ]
```

```python hide
for a in (2021, 2023, 2025):
    k, E = int(hc.loc[a, "departures"]), int(hc.loc[a, "headcount"])
    t, low, high = O.poisson_ci(k, E)
    NUM(f"ci_{a}_low", low * 100, 1); NUM(f"ci_{a}_high", high * 100, 1)
k, E = int(hc["departures"].sum()), int(hc["headcount"].sum())
t, low, high = O.poisson_ci(k, E)
NUM("ci_tot_low", low * 100, 1); NUM("ci_tot_high", high * 100, 1)
NUM("fisher_21_23", stats.fisher_exact([[5, 42], [2, 48]])[1], 2)
```
<!--output-->
```text
NUM ci_2021_low 3.5
NUM ci_2021_high 24.8
NUM ci_2023_low 0.5
NUM ci_2023_high 14.4
NUM ci_2025_low 2.3
NUM ci_2025_high 21.3
NUM ci_tot_low 5.0
NUM ci_tot_high 12.6
NUM fisher_21_23 0.26
```

In 2021, 10.6% with an interval from 3.5% to 24.8%; in 2023, 4.0% with an interval from **0.5% to 14.4%**; in 2025, 8.3%, from 2.3% to 21.3%. These intervals **all overlap**, widely: the drop of 2023 cannot be told apart from chance (Fisher's exact test between 2021 and 2023 confirms it, with a p-value of 0.26). Over five years, the overall rate of 8.2% is estimated between 5.0% and 12.6%.

```python hide
fig, ax = plt.subplots(figsize=(6.6, 3.3))
for i, a in enumerate((2021, 2022, 2023, 2024, 2025)):
    k, E = int(hc.loc[a, "departures"]), int(hc.loc[a, "headcount"])
    t, low, high = O.poisson_ci(k, E)
    ax.vlines(a, low * 100, high * 100, color=BLUE, lw=3)
    ax.scatter([a], [t * 100], color=ORANGE if a == 2023 else BLUE, zorder=3, s=40)
ax.axhline(hc["departures"].sum() / hc["headcount"].sum() * 100, color=MUTED, ls=":", lw=1)
ax.set_xticks([2021, 2022, 2023, 2024, 2025]); ax.set_ylabel("Turnover rate (%)"); ax.set_ylim(0, 25)
ax.set_title("Five turnover rates, five intervals that overlap", loc="left")
fig.savefig("figures/ch12-turnover.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```

![Annual turnover rate with its exact 95% confidence interval: all the intervals overlap and contain the five-year average rate (dotted line).](figures/ch12-turnover.png)

> 💡 **Intuition.** With about fifty people, one departure more or less changes the rate by two points. The "noise" comes from the **small size** of the team, not from how it is managed. Before explaining a variation, ask: *how many departures are we talking about?*

> ⚠️ **Pitfall.** Comparing monthly or quarterly turnover rates is even worse: with twenty departures in sixty months, most months have **no** departure at all. With headcounts like these, **a year is the shortest readable period**.

### 12.1.3 Voluntary turnover, by reason

Not all departures are equal. A retirement or the end of a fixed-term contract is predictable and rarely a signal; a **resignation** is the departure a company wants to understand. The departures file gives the reason.

```python
reasons = dep["reason"].value_counts()
print(reasons.to_frame("departures").assign(share_pct=(reasons / reasons.sum() * 100).round(0)))
```
<!--output-->
```text
                 departures  share_pct
reason                                
resignation              14       70.0
end of contract           3       15.0
retirement                2       10.0
dismissal                 1        5.0
```

```python hide
NUM("n_res", int(reasons["resignation"])); NUM("share_res", reasons["resignation"] / reasons.sum() * 100, 0)
NUM("turn_vol", reasons["resignation"] / hc["headcount"].sum() * 100, 1)
t, low, high = O.poisson_ci(int(reasons["resignation"]), int(hc["headcount"].sum()))
NUM("turn_vol_low", low * 100, 1); NUM("turn_vol_high", high * 100, 1)
```
<!--output-->
```text
NUM n_res 14
NUM share_res 70
NUM turn_vol 5.7
NUM turn_vol_low 3.1
NUM turn_vol_high 9.6
```

**14 of the 20 departures (70%) are resignations.** The **voluntary turnover** rate (resignations only) is 5.7% (3.1% to 9.6%). It is the one that matters to the owner, more than the overall rate: the other reasons mostly have to do with contract end dates, retirement age, or a decision by the employer.

> 📒 **Practice.** Workbook, chapter 12: application 12.1, exercises 12.1 and 12.2.

### 12.1.4 Comparing teams: caution

The owner naturally asks: *where is the problem, in which job, at which site?* The temptation is to compute the turnover rate by job and point at the highest. Let us do it, but **with the intervals**.

```python
by_job = ey.groupby("job").agg(person_years=("employee_id", "size"), departures=("left_during_year", "sum"))
rows = []
for job, r in by_job.iterrows():
    k, E = int(r["departures"]), int(r["person_years"])
    rows.append([job, E, k] + [round(100 * v, 1) for v in O.poisson_ci(k, E)])
cols = ["job", "person-years", "departures", "rate %", "low", "high"]
print(pd.DataFrame(rows, columns=cols).to_string(index=False))
```
<!--output-->
```text
           job  person-years  departures  rate %  low  high
Administrative             2           1    50.0  1.3 278.6
       Cashier            45           5    11.1  3.6  25.9
     Logistics            60           4     6.7  1.8  17.1
       Manager            14           0     0.0  0.0  26.3
 Service agent            28           3    10.7  2.2  31.3
Shop assistant            96           7     7.3  2.9  15.0
```

```python hide
pp = by_job.copy()
pp["rate"] = pp["departures"] / pp["person_years"] * 100
print("NUM job_max_name", pp["rate"].idxmax()); NUM("job_max_rate", pp["rate"].max(), 1)
NUM("admin_dep", int(pp.loc[pp["rate"].idxmax(), "departures"]))
big = pp[pp["person_years"] >= 20]
print("NUM big_max_name", big["rate"].idxmax()); NUM("big_max_rate", big["rate"].max(), 1); NUM("big_min_rate", big["rate"].min(), 1)
NUM("n_mgr", int(pp.loc["Manager", "person_years"])); NUM("n_admin", int(pp.loc["Administrative", "person_years"]))
sites = ey.groupby("site").agg(pa=("employee_id", "size"), d=("left_during_year", "sum"))
for s, k in (("Shop", "shop"), ("Warehouse", "wh"), ("Head office", "ho")):
    t, low, high = O.poisson_ci(int(sites.loc[s, "d"]), int(sites.loc[s, "pa"]))
    NUM(f"site_{k}", t * 100, 1); NUM(f"site_{k}_low", low * 100, 1); NUM(f"site_{k}_high", high * 100, 1)
```
<!--output-->
```text
NUM job_max_name Administrative
NUM job_max_rate 50.0
NUM admin_dep 1
NUM big_max_name Cashier
NUM big_max_rate 11.1
NUM big_min_rate 6.7
NUM n_mgr 14
NUM n_admin 2
NUM site_shop 7.7
NUM site_shop_low 4.0
NUM site_shop_high 13.5
NUM site_wh 6.7
NUM site_wh_low 1.8
NUM site_wh_high 17.1
NUM site_ho 13.3
NUM site_ho_low 3.6
NUM site_ho_high 34.1
```

The highest apparent rate is that of the "Administrative" job (**50.0%**), but it rests on **2 person-years** and 1 departure: its interval covers the whole scale and beyond (when the exposure is tiny, the exact interval of a rate per person-year runs past 100%, which simply says that we know nothing). Among the jobs with at least twenty person-years, the rates go from 6.7% to 11.1%, with intervals that overlap widely. By site, the Shop is at 7.7% (4.0% to 13.5%), the Warehouse at 6.7% (1.8% to 17.1%), and the Head office at 13.3% (3.6% to 34.1%): **no difference can be demonstrated**.

> 🧭 **In practice.** For small headcounts, do not publish rates by team without an interval, **and** leave out teams of fewer than ten people or so (the rate is meaningless, and the person who leaves can be identified: section 12.2.6). Combine (similar jobs, two years) to gain precision. We keep the "Administrative" row here, and in the next table, because the data are fictional and the row teaches something; in a real report it would be hidden or merged, since it describes **a single person**, their departure, and their absences.

### 12.1.5 Absenteeism

**Absenteeism** measures lost working time. Two common metrics: the average number of **absence days** per person per year, and the **absenteeism rate**, the ratio of absence days to the days that should in theory have been worked. The file gives the absence days per employee and per year; for the illustration, we assume **218 scheduled days** a year (a reference value for a full-time job, to be adjusted to the real contracts).

```python
SCHEDULED_DAYS = 218
ab = ey.groupby("job")["absence_days"].agg(["mean", "median", "std", "count"])
ab["rate_%"] = (ab["mean"] / SCHEDULED_DAYS * 100).round(1)
print(ab.round(1))
```
<!--output-->
```text
                mean  median  std  count  rate_%
job                                             
Administrative   8.5     8.5  0.7      2     3.9
Cashier          7.5     7.0  2.5     45     3.4
Logistics        8.8     9.0  3.8     60     4.0
Manager          9.0     9.0  4.2     14     4.1
Service agent    7.8     9.0  3.1     28     3.6
Shop assistant   8.1     8.0  3.1     96     3.7
```

```python hide
NUM("abs_mean", ey["absence_days"].mean(), 1); NUM("abs_med", ey["absence_days"].median(), 0)
NUM("abs_rate", ey["absence_days"].mean() / SCHEDULED_DAYS * 100, 1)
ci = stats.t.interval(0.95, len(ey) - 1, ey["absence_days"].mean(), stats.sem(ey["absence_days"]))
NUM("abs_ci_low", ci[0], 1); NUM("abs_ci_high", ci[1], 1)
r = np.corrcoef(ey["monthly_overtime_hours"], ey["absence_days"])[0, 1]
NUM("corr_ot_abs", r, 2)
slope = np.polyfit(ey["monthly_overtime_hours"], ey["absence_days"], 1)[0]
NUM("slope_ot_abs", slope, 2)
```
<!--output-->
```text
NUM abs_mean 8.2
NUM abs_med 8
NUM abs_rate 3.7
NUM abs_ci_low 7.8
NUM abs_ci_high 8.6
NUM corr_ot_abs 0.43
NUM slope_ot_abs 0.47
```

An employee is absent on average **8.2 days a year** (median 8; interval from 7.8 to 8.6 days, computed as if the 245 rows were independent), or an **absenteeism rate of 3.7%**. The averages by job are close to one another; a single link stands out in these data: employees who work more **overtime** are absent more often. The correlation is 0.43, and the regression line shows about **0.47 more absence days a year for each monthly overtime hour**: ten more hours a month go with about five more absence days a year.

> ⚠️ **Pitfall.** Correlation is not causation (Volume I, section 1.4). Overtime may **tire people out** (and cause absences), but employees who are often absent may also work **fewer** hours, or understaffed teams may combine both. Here the relationship was programmed from hours to absences; in real life, we would not know.

### 12.1.6 Length of stay: the survival curve

How long does an employee stay? Computing "the average tenure of the people who left" is a classic trap: it only takes into account the people who have **left**, and ignores those who are still there. The right method is that of **survival analysis**: the **Kaplan-Meier** curve estimates, for each duration $t$, the probability of **staying longer than $t$ years**, using both the people who left and those who are still present (they are said to be "censored").

> 📐 **The principle, on five people.** Suppose we observe these lengths of stay (in years): 1 (left), 2 (left), 2.5 (still there), 3 (left), 4 (still there). At $t=1$, 5 people are at risk and 1 leaves: the probability of staying becomes $4/5=0.8$. At $t=2$, 4 are at risk, 1 leaves: we multiply by $3/4$, which gives $0.6$. The person at 2.5 years, still present, **drops out of the calculation** without counting as a departure. At $t=3$, 2 are at risk (those at 3 and 4 years), 1 leaves: we multiply by $1/2$, which gives $0.3$. The curve is the product of the "probabilities of staying at each departure", where $d_i$ is the number of departures at time $t_i$ and $n_i$ the number of people at risk just before:
> $$\hat S(t)=\prod_{t_i\le t}\Bigl(1-\frac{d_i}{n_i}\Bigr).$$

Our file only observes employees from 2021 onward: those hired earlier were already in the company at that date (this is **left truncation**), and the method takes it into account by counting them at risk only **from their tenure on entering the observation**. The `lifelines` library does this with the `entry` argument. The durations are approximate: the file gives tenure on January 1, not the hiring date. All reasons for leaving are combined.

```python
from lifelines import KaplanMeierFitter
du = O.durations(ey, dep)
km = KaplanMeierFitter().fit(du["end"], du["left"], entry=du["entry"])
for t in (1, 3, 5, 8):
    s = km.survival_function_at_times([t]).iloc[0]
    print("still there after", t, "year(s):", round(s * 100), "%")
```
<!--output-->
```text
still there after 1 year(s): 90 %
still there after 3 year(s): 73 %
still there after 5 year(s): 53 %
still there after 8 year(s): 44 %
```

```python hide
for t in (1, 3, 5, 8):
    NUM(f"km_{t}", km.survival_function_at_times([t]).iloc[0] * 100, 0)
ci = km.confidence_interval_
NUM("km_ci_low", ci.iloc[-1, 0] * 100, 0); NUM("km_ci_high", ci.iloc[-1, 1] * 100, 0); NUM("km_end", du["end"].max(), 1)
ci5 = ci[ci.index <= 5].iloc[-1]
NUM("km5_ci_low", ci5.iloc[0] * 100, 0); NUM("km5_ci_high", ci5.iloc[1] * 100, 0)
NUM("n_du", len(du))
fig, ax = plt.subplots(figsize=(6.6, 3.5))
km.plot_survival_function(ax=ax, ci_show=True, color=BLUE, legend=False)
ax.set_xlabel("Tenure (years)"); ax.set_ylabel("Probability of staying")
ax.set_ylim(0, 1.02); ax.set_title("About one employee in two stays five years or more", loc="left")
fig.savefig("figures/ch12-survival.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```
<!--output-->
```text
NUM km_1 90
NUM km_3 73
NUM km_5 53
NUM km_8 44
NUM km_ci_low 28
NUM km_ci_high 59
NUM km_end 10.8
NUM km5_ci_low 35
NUM km5_ci_high 68
NUM n_du 64
```

![Kaplan-Meier survival curve of the 64 employees: the probability of staying decreases with tenure; the shaded band is the 95% confidence interval.](figures/ch12-survival.png)

According to the curve, **90% of employees stay at least one year, 73% three years, 53% five years, and 44% eight years**. The uncertainty is large everywhere: at five years, the confidence interval runs from 35% to 68%, and at the end of the observation (maximum tenure 10.8 years) from 28% to 59%, because few people have such a long tenure. The curve provides a result **useful to the owner** (about one employee in two stays five years or more, one in ten is lost in the first year) that the turnover rate alone does not give.

> ✅ **Key takeaways.**
> - A **turnover rate** = departures / headcount; with 50 people, it is known only to within **several points** (exact Poisson interval).
> - **Do not explain** a variation before looking at its interval; do not rank teams of a few people.
> - Separate **resignations** from other departures.
> - Read **absenteeism** by job with caution; a link with overtime is a correlation, not proof.
> - The **survival curve** (Kaplan-Meier) measures length of stay while taking into account the people who are still there.

> 📒 **Practice.** Workbook, chapter 12: applications 12.2 and 12.3, exercises 12.3 and 12.4.
