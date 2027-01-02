# Chapter 12: ➕ HR Analytics

> "Behind every row of this table, there is someone who might read it."

> 🧭 **Supplementary chapter.** It is entirely optional: the rest of the volume does not rely on it. It applies the tools of chapters 1 to 3 (confidence intervals, comparisons, regression) to questions about **people**, with one peculiarity: being allowed to compute something says nothing about being **entitled to conclude from it**, or to share it.

The owner of the shop writes to you after the departure of a shop assistant who had been there for seven years: "*I have been losing employees for a few years. Is it a matter of pay, of overtime, or something else? And while we are at it: are my teams paid fairly?*"

These are the questions where an analyst has the most power and the most responsibility. Power, because figures on departures or salaries influence decisions that affect people. Responsibility, because these figures are **fragile** (the headcounts are small), **sensitive** (pay, gender, health), and **easy to misuse** (a "departure risk score" can become a surveillance tool). This chapter therefore does two things at once: it gives you the tools of HR analytics (turnover rate, absenteeism, survival curves, pay gaps, departure models), and it teaches you to **say what these tools do not allow you to conclude**.

Three ideas organize it. The first is that **uncertainty is the rule**: with about fifty people and about twenty departures in five years, a turnover rate is surrounded by a wide interval, and comparing two teams almost always means comparing noise. The second is that **an adjusted gap is not an explanation**: for the same job and the same tenure, a pay gap between women and men may remain; it signals a question, it neither proves nor disproves discrimination. The third is that **predicting is not deciding**: a departure model built on twenty events predicts nothing useful, and even with more data, using it on people raises ethical questions before it raises technical ones.

> ⚠️ **What this chapter is not.** It is neither legal advice nor a course in human resources management. The rules on employee data (what may be collected, kept, and published, and what people may ask for) depend on the country and the sector: we talk about **common principles** and refer you, for your own case, to the people in charge (the legal department, the data protection officer, the employee representatives).

## The path through this chapter

Each section answers part of the owner's message.

| Section | Question | Central idea |
|---|------|------------|
| 12.1 | How many people leave, how much absence is there, and how long do people stay? | Turnover rate with an exact interval, absenteeism, survival curve; caution with small headcounts |
| 12.2 | Are salaries fair? | Raw gap and adjusted gap, compa-ratio; what you can and cannot conclude; do not publish small groups |
| 12.3 | Can departures be predicted? Should they be? | A logistic model, its honest performance, the missing power; the ethical limits |

## The chapter's data

> 📦 **Simulated data.** All the files are **simulated** (fixed seeds, generator `build/analysis_data_a3.py`): the shop, its employees, and their departures are fictional. No identifier refers to a real person, and we know the **built-in truth**, which we will reveal along the way (sections 12.2.4 and 12.3.4).

- `employee_years.csv`: **245 employee-year rows** (2021 to 2025) with the job, site, gender, tenure, monthly gross salary, overtime hours per month, absence days, annual rating, a promotion flag, and a flag for leaving during the year.
- `departures.csv`: the **20 departures** (date and reason).
- `employees.csv`: the **64 employees** (job, site, gender).

A word of honesty: these employees are those of a **group** to which the shop belongs (warehouse and head office included), not just the people paid through the shop's income statement in chapter 9. Above all, the headcounts are **small** (47 to 52 people a year): this is the dominant feature of the whole chapter, and understanding it matters more than any formula.


The file has 245 rows for 64 employees and **20 departures** over five years; the number of people present during a year ranges from 47 to 52.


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


In 2021, 10.6% with an interval from 3.5% to 24.8%; in 2023, 4.0% with an interval from **0.5% to 14.4%**; in 2025, 8.3%, from 2.3% to 21.3%. These intervals **all overlap**, widely: the drop of 2023 cannot be told apart from chance (Fisher's exact test between 2021 and 2023 confirms it, with a p-value of 0.26). Over five years, the overall rate of 8.2% is estimated between 5.0% and 12.6%.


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


![Kaplan-Meier survival curve of the 64 employees: the probability of staying decreases with tenure; the shaded band is the 95% confidence interval.](figures/ch12-survival.png)

According to the curve, **90% of employees stay at least one year, 73% three years, 53% five years, and 44% eight years**. The uncertainty is large everywhere: at five years, the confidence interval runs from 35% to 68%, and at the end of the observation (maximum tenure 10.8 years) from 28% to 59%, because few people have such a long tenure. The curve provides a result **useful to the owner** (about one employee in two stays five years or more, one in ten is lost in the first year) that the turnover rate alone does not give.

> ✅ **Key takeaways.**
> - A **turnover rate** = departures / headcount; with 50 people, it is known only to within **several points** (exact Poisson interval).
> - **Do not explain** a variation before looking at its interval; do not rank teams of a few people.
> - Separate **resignations** from other departures.
> - Read **absenteeism** by job with caution; a link with overtime is a correlation, not proof.
> - The **survival curve** (Kaplan-Meier) measures length of stay while taking into account the people who are still there.

> 📒 **Practice.** Workbook, chapter 12: applications 12.2 and 12.3, exercises 12.3 and 12.4.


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


For the same job, tenure, and year, women earn on average **3.8%** less than men, with a 95% interval from 3.0% to 4.5%. The adjusted gap is **of the same order as the raw gap** over the whole period (3.9%): the distribution across jobs therefore does not explain the difference. In dollars, it amounts to about \$89 gross per month for an average male salary.

> ⚠️ **What this figure says, and does not say.** It says that **a difference in pay remains** between women and men once job, tenure, and year are taken into account. It does not say **why**: neither that it results from discrimination (that requires another kind of investigation), nor that it does not. Other factors that are not in our data could produce it: part-time work, negotiation at hiring, the actual responsibilities behind the same job title, previous career. The annual rating is in the file, but we did not include it: a rating can itself be biased. In the other direction, adjusting for the job **hides** any unequal access to the better-paid jobs. The word "unexplained" refers to what **our variables** do not explain, not to what **the world** does not explain.

> 🧪 **Remark: the built-in truth.** In these simulated data, women's salaries were programmed 3% lower for the same job, tenure, and year. The analysis finds 3.8%, with an interval whose lower end (3.0%) just reaches that value: the sign and the order of magnitude are right, the decimal is not. Here we know where the gap comes from because we wrote it; with real data, the same result would leave the cause open.

> 💡 **Intuition.** The raw gap answers "how much less do women as a whole earn than men as a whole?"; the adjusted gap answers "how much less does a woman earn than a **comparable** man?". Both questions are legitimate, but they are not the same, and they must not be confused when you communicate.

### 12.2.5 The compa-ratio

A metric widely used in compensation is the **compa-ratio**: a person's salary divided by a **reference salary for their job**. The usual reference is the **midpoint of the job's pay range**. Our shop has no pay ranges, so we divide by the **median salary of the job** (in the same year), which some companies also do: always say which reference you used. It is 1 for a median salary, 0.9 for a salary 10% lower. It lets you compare different jobs on the same scale and spot salaries well below the internal reference.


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


## 12.3 Predicting departures, and what we are entitled to do with it

This section asks the question that comes up in every management team: *can we predict who will leave?* It builds a logistic model on our data, measures its performance honestly, explains why a model built on twenty departures can say almost nothing, **simulates** what would have been detected with more data, and then turns to the questions to ask before using such a model on people.

### 12.3.1 Setting up the problem

The unit of analysis is the **employee-year row** (245 rows), and the target is the flag "leaves during the year" (20 departures). The explanatory variables are those we can reasonably expect to play a part: **overtime hours** per month, the **compa-ratio** (salary relative to the median of the job, section 12.2.5), a **promotion** in the last three years, the year's **rating**, and **tenure**.

Before fitting anything, a common-sense calculation: we have **20 events** for **5 variables**, that is, **4 events per variable**. A rule of thumb from medical statistics, often quoted and much debated, asks for at least ten events per variable for a logistic regression to be stable. We are far below it: the coefficients will be imprecise, and a model that is too complex will learn noise.


### 12.3.2 A logistic model

Logistic regression (section 3.3) models the **logarithm of the odds** of leaving as a linear combination of the variables. We read the coefficients as **odds ratios**: an odds ratio of 1.10 means that the odds of leaving are multiplied by 1.10 when the variable increases by one unit, all else being equal.

```python
ey["compa_10"] = (ey["compa_ratio"] - 1) * 10          # one unit = 10 points of compa-ratio
X = ey[["monthly_overtime_hours", "compa_10", "promo_3y", "rating", "tenure"]]
y = ey["left_during_year"]
res = sm.Logit(y, sm.add_constant(X)).fit(disp=0)
ci = np.exp(res.conf_int())
tab = pd.DataFrame({"odds ratio": np.exp(res.params), "low": ci[0], "high": ci[1],
                    "p": res.pvalues}).drop("const")
print(tab.round(3))
```
<!--output-->
```text
                        odds ratio    low   high      p
monthly_overtime_hours       0.963  0.822  1.129  0.644
compa_10                     0.338  0.096  1.187  0.090
promo_3y                     1.257  0.260  6.069  0.776
rating                       0.765  0.397  1.474  0.423
tenure                       0.964  0.782  1.188  0.731
```


**None of the five variables is significant** (0 out of 5; the smallest p-value is 0.09). The odds ratio for overtime, per monthly hour, is 0.96 with an interval from 0.82 to 1.13: it contains 1 (no effect), but also values that would matter. For relative salary (per 10 points of compa-ratio), the odds ratio of 0.34 runs from 0.10 to 1.19: the direction is plausible (a lower salary goes with more departures), but the interval contains 1. For a recent promotion, the odds ratio of 1.26 comes with an interval from 0.26 to 6.07, **extremely wide** because only 27 rows follow a recent promotion, with 2 departures among them. An interval this wide says: "**we do not know**".

### 12.3.3 Performance measured honestly

A prediction model is judged by its performance **on cases it has not seen**. Since data are scarce, we use **repeated cross-validation** (the data are cut into five pieces, twenty times over, each time keeping the proportion of departures; to go further, see Series 1, Volume III, section 1.2). The metric is the **AUC** (Series 1, Volume III, section 5.1): the probability that the model gives a higher risk to a case that ends in a departure than to one that does not (0.5 = chance, 1 = perfect).

```python
from sklearn.model_selection import RepeatedStratifiedKFold, cross_val_score
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
model = make_pipeline(StandardScaler(), LogisticRegression(C=0.5, max_iter=1000))
folds = RepeatedStratifiedKFold(n_splits=5, n_repeats=20, random_state=0)
auc = cross_val_score(model, X, y, cv=folds, scoring="roc_auc")
print(round(auc.mean(), 2), round(auc.std(), 2), np.percentile(auc, [2.5, 97.5]).round(2))
```
<!--output-->
```text
0.53 0.11 [0.3  0.73]
```


The mean cross-validated AUC is **0.53**, very close to chance (0.5). From one split to another it varies a great deal (standard deviation 0.11; 95% of the values lie between 0.30 and 0.73), because each test piece contains only four departures. To find out whether this score can be told apart from chance, we compare it with what we would get with departures **shuffled at random** (a permutation test): the mean under chance is 0.49, and 33% of the random draws do at least as well as our model. **Nothing shows that this model predicts better than chance**. One more check: the same employee can have rows on both sides of a split; keeping all of a person's rows together gives an AUC of 0.54, hence the same conclusion.

> 🧭 **In practice.** This result is not a failure on the analyst's part: it is **useful information for management**. It tells them that, with these data, an individual "departure risk score" would be a **lottery dressed up as statistics**. Not building it is an analyst's decision.

### 12.3.4 What the built-in truth says: the missing power

The departures were generated by a known rule: the **risk increases** with overtime (a coefficient of 0.07 per monthly hour, that is, an odds ratio of 1.07), **decreases** after a recent promotion (a coefficient of −0.8), decreases with a better rating and with tenure, and decreases when the relative salary is higher. These effects **exist**, and our analysis does not see them. Why? Because with 20 events, statistical **power** is too low. We can measure it: we simulate a hundred other companies of the same size, with the same rule, and look at how many times the analysis would detect the effect of overtime.

```python
import analysis_data_a3 as G

def prepare(panel):
    panel = panel.sort_values(["employee_id", "year"])
    median = panel.groupby(["job", "year"])["monthly_gross_salary"].transform("median")
    panel["compa_10"] = (panel["monthly_gross_salary"] / median - 1) * 10
    promo = panel.groupby("employee_id")["promotion"]
    panel["promo_3y"] = promo.transform(lambda s: s.rolling(3, min_periods=1).max())
    return panel

ot, detected, coefs = "monthly_overtime_hours", 0, []
for seed in range(100):
    panel = prepare(G.hr(seed=9000 + seed)[1])
    r = sm.Logit(panel["left_during_year"], sm.add_constant(panel[X.columns])).fit(disp=0)
    coefs.append(r.params[ot])
    detected += int(r.pvalues[ot] < 0.05 and r.params[ot] > 0)
print(detected, "detections out of 100 | mean coefficient:", round(np.mean(coefs), 3))
```
<!--output-->
```text
18 detections out of 100 | mean coefficient: 0.068
```


![Distribution of the estimated overtime coefficient in one hundred simulated companies of the same size: the mean is close to the truth (0.07), but the spread is such that most draws do not detect the effect.](figures/ch12-power.png)

The analysis detects the effect of overtime in only **18 draws out of 100**. The estimated coefficient averages **0.068**, very close to the truth (0.07): the estimator has practically no **bias**, but it is **so spread out** (a standard deviation of 0.094 from one draw to another, more than the effect itself) that a single sample drowns it. (If you run this code, about twenty fits warn that they did not converge: in those small companies, nobody left after a recent promotion, so the promotion coefficient cannot be estimated. The overtime coefficient is not affected.) The **power** is low: it is the same phenomenon as for the A/B test in section 2.5, applied to regression.

Look at what happens with much more data. Stacking 40 simulated companies (9,839 employee-years, 707 departures), the effect of overtime is estimated at **0.066** (p-value below 0.001), a recent promotion at −0.69, the rating at −0.37, and tenure at −0.055: the programmed effects reappear, with the right signs. The method was suitable, then; what was missing was **data**.

> ⚠️ **Pitfall.** A regression that finds "nothing" has not shown that **nothing** exists. When headcounts are small, "not significant" means "cannot be settled", not "zero". The only honest way to put it to the owner is: *with fifty people, we cannot identify what makes people leave; at most, we can rule out very large effects.*

> 📒 **Practice.** Workbook, chapter 12: application 12.5, exercises 12.7 and 12.8.

### 12.3.5 The ethical limits of a departure score

Suppose we had **much** more data and a model that works. Should we use it on people for all that? Five questions must come before any use.

**What exactly will it be used for?** A departure risk score can guide positive actions (offering a conversation, reviewing a workload or a salary) or negative ones (passing someone over for promotion "because they are going to leave", watching them more closely). The same statistic serves two opposite policies: **building the score is never neutral, and its use must be decided, and limited, before it is computed**.

**What does the person know?** Data protection frameworks generally require that people be **informed** of the processing that concerns them, its purpose, and their rights (Volume II, section 5.1), and several of them also limit decisions made by an algorithm alone (in the European Union, Article 22 of the General Data Protection Regulation, with some exceptions). A score computed in secret is hard to justify.

**Is the model fair?** Even without using gender or age, a model can **reconstruct** them through related variables (job, overtime, part-time work) and produce scores that are systematically higher for one group. The score must be **audited** by group, as we do below. This check is necessary, not sufficient.

**What do we do about an error?** With modest performance, most of the people at "high risk" will not leave, and some of the people at "low risk" will. Treating the former as "future leavers" is an injustice to individuals, which only transparency and **non-punitive** action can avoid.

**Is there a less intrusive alternative?** Almost always: an anonymous **engagement survey**, **exit interviews** and mid-career interviews, **team statistics** (never individual ones, and with the same small-group rule): they answer the owner's question ("why do they leave?") without scoring anyone.


To make this concrete, here is a quick **audit** of the fitted model. The mean predicted risk is 8.2%; it is 9.2% for women and 6.9% for men, and ranges from 7.5% to 8.4% depending on the job. Among the 10% of rows with the highest score (24 employee-years), the actual departure rate is **16.7%**, against 8.2% overall: that is **twice** the overall rate, but it rests on only 4 departures, and it is measured on the very data used to fit the model, which flatters it. Such a result is too fragile to guide a decision.

One point deserves attention: the model does not use gender, and yet the predicted risk is higher for women. The likely reason is their **lower compa-ratio** (section 12.2.5): without this variable, the predicted risk is 8.1% for women and 8.2% for men. A score based on relative salary therefore **reproduces** the pay gap. Above all, remember the principle: **audit by group, look at the actual gap between score and outcome, and do not stop at the AUC**.

> ✅ **Key takeaways.**
> - With **20 events**, a logistic model can only identify enormous effects; look at the **interval** of the coefficients and the **cross-validated AUC**.
> - "Not significant" means "cannot be settled" when **power** is low; a simulation puts a figure on that power.
> - An **individual departure score** raises questions of **use**, of **informing** people, of **fairness**, and of **error** before any technical question.
> - The **alternatives** (engagement survey, interviews, team statistics) answer the real question better, without scoring anyone.
> - The **built-in truth** (real but small effects) shows what a sample that is too small misses.


## Chapter 12 summary

You can now:

- **count** turnover, relate it to headcount, attach an **exact Poisson interval** to it, and resist the temptation to comment on variations that are just noise;
- **separate** resignations from other departures, **compute** an absenteeism rate, and **estimate** length of stay with a **survival curve** that takes into account the people who are still there;
- **measure** a raw and then an adjusted pay gap (regression of log salary, errors grouped by person), **read** a compa-ratio, and **say** what an adjusted gap means and does not mean;
- **protect** people: written definitions, intervals communicated, groups of fewer than five people hidden;
- **fit** a departure model, **measure** its performance by cross-validation, **put a figure** on the missing power by simulation, and **ask** the ethical questions before using a score on people.

The following table sums up what we **measured** on the shop's data.

| Question | Measurement |
|-----|---------|
| Annual turnover | 8.2% (5.0% to 12.6%); from 4.0% in 2023 to 10.6% in 2021, all intervals overlapping |
| Resignations | 14 departures out of 20 (70%) |
| Absenteeism | 8.2 days a year (a rate of 3.7%); about 0.47 more days per monthly overtime hour |
| Length of stay | 90% stay one year, 53% five years (35% to 68%) |
| Pay gap between women and men | raw 2.9% in 2025, 3.9% over five years; adjusted 3.8% (3.0% to 4.5%) over five years; always to the disadvantage of women |
| Departure model | cross-validated AUC of 0.53 (0.30 to 0.73 depending on the split): cannot be told apart from chance |
| Power | the effect of overtime is detected in 18 draws out of 100 |

The thread running through the chapter fits in one sentence: **in HR, headcounts are small, the stakes are high, and caution is an analyst's skill**. A wide interval is not a weakness of the analysis, it is its message; an adjusted gap is not a verdict; an individual score is not a decision.

> 🧭 **In practice: before publishing an HR figure.**
> 1. What is the **number of events** behind this rate, and what is its **interval**?
> 2. Does the **group** have at least five people?
> 3. Is the **definition** (headcount, departure, salary) written down and the same from one year to the next?
> 4. Do we say what we **did not control for**?
> 5. Could a reader **recognize someone** in the table?
> 6. Who **decides**, and on what basis, in place of the analyst?

Chapter 13 closes the volume with another kind of question, turned toward the future: *what would happen if…?* Sensitivity analysis, simulations, and scenarios.

> 📒 **Practice.** Workbook, chapter 12: applications 12.1 to 12.5 (turnover and intervals, absenteeism, survival, adjusted gap, power of a departure model) and exercises 12.1 to 12.9.
