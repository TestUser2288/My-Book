# Chapter 4: Risk and Insurance Analytics

> "An insurer sells a promise whose cost it only learns afterward."


Your work at the shop is going well. One morning, the group's chief executive tells you that, for one quarter, the risk department of two neighboring companies (a **small auto insurer** and a **small bank** that lends to individuals and to businesses) needs an analyst. You know neither the vocabulary of insurance nor that of credit. At the very first meeting, the head of risk asks two questions:

> "*Our accounts say that 2025 was a good year for the insurance business. Is that true? And at the bank, where is the next problem hiding, before it shows up in the accounts?*"

These are questions of **risk**: we try to measure what may cost money in the future, from what we see in the past. The two businesses look far apart, but they share a starting point: **the product has already been sold** (an insurance policy, a loan) **and its final cost is not known yet**. A claim reported today may not be fully paid for another three years; a loan granted six months ago may default next year. Risk analysis consists of **estimating this final cost before it is known**, and of **monitoring** the estimate so that it does not drift.

> 💡 **Intuition.** You have already met this situation without naming it. A **development triangle** (section 4.1) is a **cohort analysis** (Volume III, chapter 4): we follow groups of different ages and compare them at equal age. A **loss ratio** is a **KPI** (Volume III, chapter 6) whose numerator is incomplete. **Portfolio monitoring** is a **dashboard** (Volume IV, chapter 2) in which every number must reconcile with the accounts. This chapter applies tools you know to a field where mistakes are expensive.

## The path through this chapter

We follow the head of risk, first at the insurer, then at the bank, then into the art of producing reliable reports.

- **4.1 Claims analysis.** Exposure, frequency, average cost, **loss ratio**; why the latest year is always incomplete; the **development triangle** and the **chain ladder method** to estimate what remains to be paid, then judged against the truth; **large claims**, which distort comparisons between segments.
- **4.2 Portfolio monitoring.** In insurance, the mix and the profitability by segment; in credit, **delinquency buckets**, **nonperforming loans**, **origination cohorts** compared at equal age, the **transition matrix** of delinquencies, **concentration**, and a sector drift that appears in 2025.
- **4.3 Management and regulatory reporting.** What sets the two families of reports apart; the **single definition** of each indicator; **reconciliation with accounting**; the four-eyes review, versions, and the log.
- **4.4 ➕ Frequency, severity, loss ratio, and combined ratio.** A Poisson **generalized linear model** (with exposure) and a Gamma one, to understand **why** some segments lose money, and by how much the rates should change.
- **4.5 ➕ Early warning indicators.** Which signals come before a default, how to build an alert **without cheating with the future**, and how to evaluate it against the credit committee's **workload**.
- **4.6 ➕ Regulatory and management reporting for banks and insurers.** **Generic mock-ups of reports** with their **consistency checks**, their reconciliations, and the justification of gaps. No official format is reproduced.

## The chapter's data

> 📦 **The data.** Two **simulated** portfolios (fixed seed, no real data), described in the docstring of `build/risk_data_a5.py`. **Auto insurance** (2021-2025, as of December 31, 2025): `policies.csv` (30,000 policies), `exposures.csv` (one row per policy and per year, with the earned premium), `claims.csv` (5,113 reported claims), `payments.csv` (7,093 payments). **Credit** (loans granted from January 2022 to June 2025, tracked every month until December 2025): `loans.csv` (12,000 loans), `monthly_tracking.csv` (about 230,000 loan-month rows: balance, days past due, payment incidents, overdraft use). Two **truth** files (`truth_claims.csv`, `truth_loans.csv`) give the final cost of each claim and the month in which each loan defaults: they **would not exist in real life** and only serve to **judge our estimates afterward**. Two small files of the chapter (`ch04-premium-ledger.csv`, `ch04-adjustments.csv`) stand for the insurer's fictional general ledger.

A word about the setting. The insurer and the bank are **fictional**: no name, no country, no supervisory authority, no real law appears. When we mention "international" rules (Basel for banks, IFRS 9 and IFRS 17 for loan loss provisions and insurance contracts, Solvency for insurers), it is **as examples of families of rules**, without reproducing their thresholds or their formats: the thresholds of this chapter are **made up**, and we say so. Your calculations in this chapter are therefore not regulatory calculations.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 to 4.7 and exercises 4.1 to 4.12; each one points to the section of the book that sheds light on it.


## 4.1 Claims analysis

This section answers the head of risk's first question: "Is 2025 a good year?" To answer without getting it wrong, we must first learn to **measure** an insurance portfolio (exposure, frequency, cost, loss ratio), then understand why **the latest year is never comparable with the others**, estimate what remains to be paid with a **development triangle**, and finally be wary of **large claims**, which are enough to blur any comparison between segments.

### 4.1.1 What we measure: exposure, frequency, average cost, and pure premium

An insurance policy gives protection for a period of time. A policy that was in force for only six months had fewer opportunities to have a claim than a policy covered all year: to compare periods or segments, we therefore divide not by the number of policies but by the **exposure**, measured in **policy-years** (one policy-year = one policy covered for one year).

> 📐 **The four basic quantities.**
> - **Frequency** = number of claims ÷ exposure (in claims per policy-year);
> - **average cost** (or severity) = total cost of claims ÷ number of claims;
> - **pure premium** = frequency × average cost = total cost ÷ exposure: what one policy-year costs, on average;
> - **loss ratio** = total cost of claims ÷ earned premium.

An example by hand. An insurer has 1,000 policies: 800 are covered all year and 200 for only six months. The exposure is 800 + 200 × 0.5 = **900 policy-years**. It records 63 claims for a total cost of \$283,500. The frequency is 63 ÷ 900 = **7.0%** per policy-year (and not 63 ÷ 1,000 = 6.3%, which would ignore the fact that some policies are covered for six months only). The average cost is 283,500 ÷ 63 = **\$4,500**. The pure premium is 0.07 × 4,500 = **\$315** per policy-year, which we find again by dividing directly: 283,500 ÷ 900 = \$315. If the insurer charges \$450 per policy-year on average, its loss ratio is 315 ÷ 450 = **70%**.

The **earned premium** is the part of the premium that corresponds to the coverage period already elapsed: the \$600 annual premium of a policy that starts on July 1 is only half earned on December 31 (\$300). Putting the claims of one period in the numerator and the premiums collected for another period in the denominator is a classic mistake: both must cover **the same coverage period**.

Here is our insurer's annual table. The file `exposures.csv` gives the exposure and the earned premium of each policy in each year; `claims.csv` gives the claims, assigned to their **accident year** (the year in which the accident happened, not the one in which it is reported or paid).

```python
t = by_year[["exposure", "premiums", "count", "frequency", "avg_cost", "reported_lr"]].copy()
t["premiums"] = (t["premiums"] / 1e3).round(0)
print(t.round({"exposure": 0, "avg_cost": 0, "frequency": 3, "reported_lr": 3}).to_string())
```
<!--output-->
```text
      exposure  premiums  count  frequency  avg_cost  reported_lr
year                                                             
2021    5408.0    2471.0    350      0.065    4255.0        0.603
2022   11254.0    5226.0    816      0.073    4092.0        0.639
2023   15168.0    7178.0   1088      0.072    4383.0        0.664
2024   18304.0    8847.0   1288      0.070    5157.0        0.751
2025   21355.0   10517.0   1571      0.074    5516.0        0.824
```

Premiums are in thousands of dollars; `reported_lr` is the loss ratio on reported claims. The **cost of a claim** here is its **incurred cost, case by case**: what has already been paid, plus the **case reserve** that the claims handler has set aside for what remains to be paid on open files.

> 🧭 **In practice.** The first thing to check in a table like this one is the **consistency of the periods**: the exposure file has about 9,000 rows for 2021 and 23,000 for 2025 (one per policy and per year), but only 5,408 and 21,355 policy-years, because many policies are covered for only part of the year. It is indeed the exposure, not the number of policies, that goes in the denominator.

### 4.1.2 Loss ratio and combined ratio

The table shows a worrying trend: the reported loss ratio goes from **60%** in 2021 to **82%** in 2025, while the frequency hardly moves (6.5% to 7.4%). So it is the **average cost** that is rising (from \$4,255 to \$5,516) without premiums keeping up.

A loss ratio alone does not say whether the insurer is making or losing money, because the business also has to be run: salaries, commissions to brokers and agents, systems, offices. These are grouped as **expenses**, stated as a proportion of earned premium. In our fictional example, expenses are **28%** of premium. The **combined ratio** adds the two:

> 📐 **Combined ratio** = loss ratio + expense ratio = (claims + expenses) ÷ earned premium.
> Below 100%, the insurance business alone (before investment income) makes money; above 100%, it loses money.

With expenses of 28%, the underwriting break-even point is a loss ratio of **72%**. At 60% (2021), the combined ratio is 88%: 12 cents of underwriting profit per \$1 of premium. At 82% (2025), it is **110%**: 10 cents of loss per \$1 of premium. The answer to the first half of the head of risk's question therefore seems to be **no, 2025 is not a good year**, but it is still provisional. The 2025 numbers, in particular, have two weaknesses that the next sections remove.

### 4.1.3 The trap of the latest year

The claims of a year are never all known on December 31 of that year. Two phenomena add up.

- **Late reporting.** An accident that happens on December 28 may only be reported in mid-January. Claims that have happened but have not been reported yet are called *incurred but not reported* (**IBNR**); in a broad sense, the acronym also covers the future development of files already reported.
- **Late payments and reserves.** A file reported in March may be settled in two months (a windshield) or in three years (a bodily injury). As long as the file is open, its final cost is an **estimate** (the reserve), which can be wrong in either direction.

Our insurer's reporting delays can be measured directly.

```python
s = d["claims"]
delay = (s["report_date"] - s["accident_date"]).dt.days
print(delay.describe(percentiles=[.5, .9, .99]).round(0).to_string())
print("reported after more than 30 days:", O.pct((delay > 30).mean(), 1))
```
<!--output-->
```text
count    5113.0
mean       20.0
std        20.0
min         0.0
50%        14.0
90%        46.0
99%        92.0
max       213.0
reported after more than 30 days: 21.0%
```

Half of the claims are reported within two weeks, but a small part arrives very late (the longest delay observed is more than seven months). This delay has a visible consequence on the last quarter.

```python
s25 = s[s["acc_year"] == 2025]
print(s25.groupby(s25["accident_date"].dt.quarter).size().to_string())
```
<!--output-->
```text
accident_date
1    365
2    399
3    468
4    339
```

The fourth quarter has **339** claims against **468** in the third, a drop of 28%. Should we see an improvement in it? No: the insurer does not know yet about the December claims whose report has not arrived. Thanks to the truth file, we know that **114 claims** that occurred in 2025 have not been reported by December 31, for a final cost of \$414,000, or about 5% of the year's cost. Almost all of them date from the fourth quarter: with them, it would have about 450 claims, nearly as many as the third.


> ⚠️ **Pitfall: comparing the raw latest year with the others.** A drop in the number of claims, in the cost paid, or in the loss ratio over the latest period is almost always **an artifact of the delay**. Before commenting on a recent change, ask: "Are the data for this period as complete as those for the earlier ones?" If the answer is no, either **complete** them (with a method like the one in the next section) or **refrain** from commenting.

### 4.1.4 The development triangle

To estimate what remains to be paid, actuaries invented a simple tool: the **development triangle**. Each row is an **accident year**; each column is a **delay** (the number of years between the accident year and the year of the payment). The cell (2022, delay 1) holds the amount paid in 2023 for claims that occurred in 2022. We fill it with **cumulative** payments. Since we stop on December 31, 2025, the lower right part of the table is **empty: it is the future**, hence the triangular shape.

An example by hand, with three years. The cumulative payments (in thousands of dollars) are:

| Accident year | Delay 0 | Delay 1 | Delay 2 |
|---|---|---|---|
| A | 100 | 160 | 176 |
| B | 120 | 190 | *to predict* |
| C | 140 | *to predict* | *to predict* |

The **chain ladder method** rests on one idea: **the payment pattern of past years will repeat itself**. We measure this pattern with **development factors**, that is, the ratio between two consecutive columns, computed over all the years in which both are known.

- Factor from delay 0 to delay 1: (160 + 190) ÷ (100 + 120) = 350 ÷ 220 = **1.59**: at the end of the second year, the total paid is 59% higher than at the end of the first.
- Factor from delay 1 to delay 2: 176 ÷ 160 = **1.10** (only one year has observed it).

We then extend each row to the **ultimate** (the final cost) by multiplying the last observed cumulative payment by the remaining factors: B will give 190 × 1.10 = **209**; C will give 140 × 1.59 × 1.10 = **245**. What remains to be paid is the ultimate minus what has been paid: 0 for A, 19 for B, 105 for C, or **124** in total.

Let us now apply the method to the insurer's triangle.

```python
inc, cum = O.triangle(d)
f, t_cl = O.chain_ladder(cum)
print("factors:", np.round(f, 3))
print((cum / 1e6).round(2).to_string())
```
<!--output-->
```text
factors: [2.222 1.197 1.101 1.067]
delay        0     1     2     3     4
acc_year                              
2021      0.36  1.02  1.25  1.40  1.49
2022      1.20  2.51  3.00  3.28   NaN
2023      1.59  3.36  3.99   NaN   NaN
2024      2.00  4.56   NaN   NaN   NaN
2025      2.60   NaN   NaN   NaN   NaN
```


![The development triangle of the payments (cumulative, in millions of dollars): each row is an accident year, each column a delay. The lower right part corresponds to future payments, still to be predicted.](figures/ch04-triangle.png)


The factors read from left to right: cumulative payments more than double during the second year (factor 2.22), then increase by 20%, 10%, and 7%. The product of the four factors is **3.1**: at the end of the accident year, a little less than a third of the final cost (32%) has been paid. That is why the amount paid for a recent year says almost nothing about its cost.

> 💡 **Why factors and not percentages?** We could reason in terms of "share paid at each delay" (32%, 71%, 85%…). It is equivalent, but factors are computed **directly** on the observed data, with no extra assumption, and combine by simple multiplication.

The method assumes that the **payment pattern is stable**: same types of claims, same settlement practices, same inflation. As soon as one of these changes (a new claims manager settles faster, a reform makes procedures longer), the past no longer looks like the future and the result is wrong, without any calculation warning you.

### 4.1.5 Judging the estimate against the truth

In real life, it would take years to find out whether the estimate was good. Here, the truth file gives us the **actual final cost** of each year. Let us compare three things, year by year: the **case-by-case** estimate (paid + the handlers' reserves), the **chain ladder** estimate, and the **truth**.

```python
f, cmp = O.compare_reserves(d)
print((cmp[["paid", "case_incurred", "cl_ultimate", "true_ultimate"]] / 1e6).round(2).to_string())
print((cmp[["cl_gap", "case_gap"]] * 100).round(1).to_string())
```
<!--output-->
```text
      paid  case_incurred  cl_ultimate  true_ultimate
2021  1.49           1.49         1.49           1.49
2022  3.28           3.34         3.50           3.33
2023  3.99           4.77         4.68           4.67
2024  4.56           6.64         6.41           6.52
2025  2.60           8.67         8.13           8.73
      cl_gap  case_gap
2021     0.0       0.0
2022     5.1       0.2
2023     0.2       2.0
2024    -1.7       1.8
2025    -6.9      -0.7
```


![Left: the loss ratio by accident year according to three estimates (case files, chain ladder, truth). Right: the loss ratio by driver's age band, over 2021-2024.](figures/ch04-loss-ratio-year-age.png)

Three lessons.

1. **Both methods are only slightly wrong, and not always in the same direction.** For 2024, the chain ladder is 1.7% below the truth and the case files 1.8% above it. For 2025, the chain ladder **underestimates by 6.9%** (\$8.13 million against \$8.73 million), whereas the case estimate is off by −0.7%: the chain ladder sees only payments, there have been only \$2.6 million of them for 2025, and every dollar paid more or less moves the estimate by more than three dollars. The case files' good result in 2025 also owes something to luck: they miss the 114 unreported claims (4.7% of the cost), but their reserves are a little too high on average, and the two errors almost cancel out.
2. **The factors of the tail are fragile.** For 2022, the chain ladder **overestimates by 5.1%**: the last factor (1.07, from delay 3 to delay 4) was observed in **only one year** (2021), and a single point says nothing about variability. When a factor rests on a single observation, you must say so, or replace it with a judgment.
3. **No method replaces looking at the open files.** The chain ladder gives an overall order of magnitude; the claims handlers know each file. Good practice is to compare the two and explain the gap, not to pick one arbitrarily.

> ⚠️ **Pitfall: a single number for the reserves.** A reserve is an **estimate**, not a measurement. Presented without a range, it gives a false impression of precision. Actuaries use richer methods to produce a distribution (a bootstrap on the triangle, for example); our simple chain ladder gives none, and that is a limitation to state explicitly in the report.

With the completed estimates, we can go back to the original question. The ultimate loss ratio of 2025 is **77%** by the chain ladder, 82% by the case files, 83% according to the truth. In every case, it is well above the 72% threshold. So the **answer** to the head of risk is: "*No, 2025 is not a good year: even allowing for what is not known yet, the combined ratio is above 100%. And the loss ratio has been rising since 2021.*"

### 4.1.6 Large claims, misleading segments

The costs of claims are not spread like people's heights: they are **very unequal**. In our portfolio, the median claim costs \$1,962 but the most expensive one exceeds \$474,000; **31 claims** exceed \$100,000; and the 51 largest claims (1% of the number) make up **28.6%** of the total cost. This is called a **heavy tail**.


A direct consequence: comparing the loss ratios of fairly small segments is **dangerous**. Let us compare the loss ratios of the four zones over 2021-2024 (the numerator is the ultimate cost from the truth file; in real life, we would use the case-by-case incurred cost).

```python
raw = O.loss_ratio_by_segment(d, "zone")
capped = O.loss_ratio_by_segment(d, "zone", cap=50000)
print((pd.DataFrame({"raw": raw, "capped": capped}) * 100).round(1).to_string())
```
<!--output-->
```text
       raw  capped
zone              
A     84.6    65.2
B     58.4    50.4
C     63.0    54.0
D     67.5    56.0
```

Zone A is the worst (loss ratio of **85%**, against 58% for zone B). It would be tempting to recommend a 30% rate increase in zone A. But zone A is also the one with the largest file of the period (\$311,000). When we **cap** each claim at \$50,000, the loss ratio of zone A falls to **65%**, and the gap with the other zones narrows without disappearing. To find out whether this gap is real or due to chance, we compute a **bootstrap confidence interval**: we redraw the claims of each zone at random (with replacement), recompute the loss ratio, and repeat a thousand times.


![Loss ratio by zone (2021-2024), before and after capping each claim at \$50,000, with the 90% interval obtained by bootstrap.](figures/ch04-zone-large-claims.png)

The raw loss ratio of zone A lies, with 90% confidence, between 70% and 102%; that of zone D, between 56% and 80%. The two intervals **overlap**: with the raw data, we cannot claim that zone A is worse than zone D. (Two overlapping intervals are not enough to prove it; the direct calculation on the difference confirms it: 17 points, with a 90% interval from −3 to +37.) After capping, the interval of zone A (58% to 73%) stays above that of zone B (46% to 55%), but still overlaps those of C and D.

What does the built-in truth say? That there is **nothing special** about zone A: the simulator gives it the same expected loss ratio as zone B, and zones C and D are even slightly more expensive. The whole observed gap, including what remains after capping, comes from chance. That is the danger of naming "the worst" of four zones after looking at the numbers: there is always one, and an interval computed for it alone looks more convincing than it is.

> 🧭 **In practice: three ways to handle large claims.**
> 1. **Cap** each claim at a threshold (for example \$50,000) to compare segments on "ordinary" claims, then **add a loading for large claims**, computed over the whole portfolio (where there are enough of them to be stable).
> 2. **Analyze large claims separately**: how many, of what type, with what trend.
> 3. **Always give a segment's loss ratio with an interval** or, at the very least, with counts (number of claims and number of severe claims).

> ✅ **Key takeaways.** (1) An insurance portfolio is measured by its **frequency** (per policy-year), **average cost**, **loss ratio**, and **combined ratio**; (2) the **latest year is incomplete** (late reporting and late payments): complete it, or refrain from commenting; (3) the **development triangle** and the **chain ladder** method estimate what remains to be paid, assuming a stable pattern, with fragile tail factors; (4) **large claims** make the loss ratios of small segments misleading: cap them, analyze them separately, give an interval.

> 📒 **Practice.** Workbook, chapter 4: application 4.1 (frequency, cost, loss ratio, and combined ratio), application 4.2 (a triangle by hand), exercises 4.1 to 4.3.


## 4.2 Portfolio monitoring

A **portfolio** is the set of policies (or loans) that a company holds at a given moment. **Monitoring** means reading it regularly, by segment and over time, to spot what is deteriorating before the accounts show it. We start with insurance (where the question is "Which segments lose money?"), then move on to credit, which needs tools of its own: **delinquency buckets**, **cohorts** read at equal age, the **transition matrix**, and **concentration**.

### 4.2.1 In insurance: mix and profitability by segment

The **mix** is the way the portfolio is split among its segments (age, zone, use, sales channel…). A portfolio is profitable if **each segment** pays its way, or if the segments that lose money are small enough to be offset. To find out, we put side by side, for each segment, its **share of exposure**, its **share of premium**, its **frequency**, its **loss ratio** (on the true ultimate cost, as in 4.1.6), and its **combined ratio**.

```python
t = O.loss_ratio_table(d, "age_class").loc[["< 25", "25-39", "40-59", "60+"]]
t["exposure_share"] = t["exposure"] / t["exposure"].sum()
t["premium_share"] = t["premiums"] / t["premiums"].sum()
t["result_k"] = t["premiums"] * (1 - t["combined"]) / 1e3
cols = ["exposure_share", "premium_share", "frequency", "loss_ratio", "combined"]
print((t[cols] * 100).round(1).join(t["result_k"].round(0)).to_string())
```
<!--output-->
```text
           exposure_share  premium_share  frequency  loss_ratio  combined  result_k
age_class                                                                          
< 25                  7.4           18.2       22.5       102.1     130.1   -1301.0
25-39                25.6           28.3        7.1        62.7      90.7     626.0
40-59                48.4           36.8        5.1        57.5      85.5    1267.0
60+                  18.5           16.7        6.0        60.2      88.2     468.0
```

The ratios are in percent; `result_k` is the underwriting result in thousands of dollars. Drivers under 25 make up **7.4%** of the exposure and **18%** of the premium: they pay a lot, but not enough. Their frequency is **22.5%** per policy-year, against 5.1% for the 40-59 band, or **4.4 times as many** claims; their loss ratio reaches **102%** and their combined ratio **130%**. This segment alone loses about **\$1.3 million** over four years, which the other segments make up for. The rates correct for the risk in the right direction, but **not enough**: we will measure this with a model in section 4.4.

> ⚠️ **Pitfall: reading a segment's ratio without looking at its volume.** A segment with a very bad ratio but 3% of the exposure is not handled like a segment that weighs 30%. And, as we saw in 4.1.6, the ratio of a small segment may be nothing but chance: a serious portfolio table gives, for each row, **the count and an interval**.

### 4.2.2 In credit: balances, delinquency buckets, and nonperforming loans

The bank lends to individuals (consumer loans) and to professionals (retail businesses, service companies, building firms, restaurants, manufacturers). In total, **12,000 loans** were granted from January 2022 to June 2025, for **\$180.7 million** (9,062 loans to individuals, 2,938 to professionals; the median loan is \$9,900). Each month, for each loan still active, we know the **outstanding balance** (the principal still owed) and the **number of days past due** on the latest installment.

Loans are sorted into five **delinquency buckets**: **0** (current), **1 to 29 days**, **30 to 59 days**, **60 to 89 days**, and **90 days or more** past due. The last one is conventional: a loan is said to be in **default** from 90 days past due, and **nonperforming loans** are the balances of the loans in default. This convention is a management choice; the international regulatory frameworks offer more detailed definitions, which are not reproduced here.

Three indicators follow from this classification.

- The **nonperforming loan ratio** = nonperforming loans ÷ (performing balance + nonperforming loans).
- The **provisions** (loan loss provisions): money set aside to absorb expected losses. Each bucket gets a **provision rate**: the longer the delinquency, the greater the probability of a loss. For the example, we use **fictional** rates (0.5% for current loans, 2%, 10%, 30%, then 55% for the 90+ bucket).
- The **coverage ratio** = total provisions ÷ nonperforming loans: it says what share of the nonperforming loans is "already covered" by provisions.


One limitation of the dataset must be stated before we compute anything. The monthly tracking of a loan stops **in the month of the default**: we do not know what happens next (recovery, write-off). To measure the stock of nonperforming loans, we therefore make a **simplifying assumption**: a loan that defaults stays nonperforming for **twelve months** before being written off. It is a textbook choice; a real bank tracks its nonperforming loans until they are closed.

```python
st = O.monthly_stock(d)
cols = ["balance", "npl", "npl_ratio", "coverage"]
sel = st.loc[pd.to_datetime(["2024-12-01", "2025-06-01", "2025-12-01"]), cols]
sel[["balance", "npl"]] = (sel[["balance", "npl"]] / 1e6).round(1)
print(sel.round(3).to_string())
```
<!--output-->
```text
            balance  npl  npl_ratio  coverage
2024-12-01     70.7  2.9      0.039     0.745
2025-06-01     76.2  4.3      0.054     0.674
2025-12-01     56.7  4.5      0.073     0.625
```

Amounts are in millions of dollars; `npl` stands for nonperforming loans. The nonperforming loan ratio goes from **3.9%** (December 2024) to **5.4%** (June 2025), then to **7.3%** (December 2025), and the coverage ratio falls from 75% to 62%. Should we be alarmed? We must first look at the **denominator**: the performing balance **falls** from \$76.2 million to \$56.7 million between June and December 2025. The reason is specific to our dataset: **no loan was granted after June 2025**, so the portfolio is running off as loans are repaid, whereas nonperforming loans (those that defaulted over the last twelve months) are not decreasing: they even rise a little, from \$4.3 million to \$4.5 million. Part of the rise in the ratio is therefore **mechanical**.

> 💡 **Intuition.** A ratio can go up because its numerator increases **or** because its denominator decreases. On a portfolio in runoff, or on a young portfolio that is growing fast, the nonperforming loan ratio is a poor thermometer. It is one more reason to follow **origination cohorts** at equal age, which do not depend on the size of the portfolio on the measurement date.

### 4.2.3 Origination cohorts: comparing at equal age

An **origination cohort** (or **vintage**) groups the loans granted during the same period: here, a half-year. To find out whether one vintage is riskier than another, the simplest comparison is to compute, for each vintage, **the share of loans that have defaulted**. It is misleading, as an example by hand shows.

> The "2023 H1" vintage has 1,000 loans tracked for 24 months: 90 are in default, or **9.0%**. The "2025 H1" vintage has 1,000 loans tracked for 6 months: 18 are in default, or **1.8%**. Is the second one five times better? No: it has had **four times less time** to deteriorate. At six months, the first vintage had 20 out of 1,000, or 2.0%: almost the same.

So we must compare **at equal age**: for each vintage and each age (in months since origination), we compute the **default risk of the month** (defaults of the month ÷ loans still tracked at that age), then we **accumulate**: the probability of having defaulted by age *a* is 1 − Π(1 − risk of the month). The curve stops when fewer than 300 loans are still tracked: this is **right censoring** (Volume III, chapter 4).

```python
cc = O.cohort_curves(d)
raw = O.raw_defaults_by_vintage(d)
print(pd.DataFrame({"raw": raw * 100}).join(cc.loc[[12, 18]].T * 100, how="left").round(1).to_string())
```
<!--output-->
```text
          raw   12    18
vintage                 
2022 H1   8.3  4.1   7.6
2022 H2   8.9  5.2   7.9
2023 H1   9.2  5.0   8.1
2023 H2   9.1  5.3   8.3
2024 H1  11.3  6.7  11.4
2024 H2   6.2  5.7   NaN
2025 H1   2.9  NaN   NaN
```


![Left, the raw share of loans in default by vintage (misleading: the recent ones have had less time). Right, cumulative default at equal age: the 2024 H1 vintage stands out.](figures/ch04-cohorts.png)

The raw rate ranks the vintages absurdly: 2025 H1 looks the best (2.9%), and 2024 H2 looks good too (6.2%). At equal age, the picture is different: at 12 months, the **2024 H1** vintage is at **6.7%** default against 4.1% to 5.3% for the first four vintages; at 18 months, it is at **11.4%** against 7.6% to 8.3%. It is a **riskier** vintage, which has a plausible explanation (looser lending criteria in the first half of 2024: we know it because the simulator programmed it, but an analyst would *discover* it through this analysis and go and check with the credit department). The next vintage (2024 H2) goes back to a curve closer to the others (5.7% at 12 months).

> ⚠️ **Pitfall: do not judge a recent cohort by its raw rate.** A vintage that is only three months old says nothing about its defaults at eighteen months. Curves at equal age are the only honest tool, **with their counts** (we keep only the ages at which enough loans are still observed).

### 4.2.4 The transition matrix of delinquencies

Will a loan that is 15 days past due this month be current, still past due, or further past due next month? The **transition matrix** answers: each row is the starting bucket, each column the bucket one month later, each cell the **share of loans** that make this move. These shares are also called **roll rates**.

An example by hand. Out of 100 current loans, 95 stay current, 4 move to "1-29 days", and 1 leaves (repaid). Out of 50 loans in the "1-29 days" bucket, 40 become current again, 5 stay there, and 5 roll to "30-59 days". Row "0" is therefore (95%, 4%, 0%, …, 1%) and row "1-29" is (80%, 10%, 10%, …).

```python
n, p = O.transition_matrix(d)
print((p * 100).round(1).to_string())
```
<!--output-->
```text
next       0  1-29  30-59  60-89    90+  Exit
bucket                                       
0       94.2   3.7    0.4    0.0    0.1   1.7
1-29    81.1   9.8    7.4    0.0    0.0   1.8
30-59   55.9   2.3    0.1   40.8    0.0   0.8
60-89    0.0   0.0    0.0    0.0  100.0   0.0
```


![Monthly transition matrix between delinquency buckets (as a percentage of the row). The "Exit" column groups the loans that were repaid early or reached maturity.](figures/ch04-transitions.png)

Read it row by row. A current loan stays current in **94.2%** of cases; it moves to 1 to 29 days past due in 3.7% of cases; 0.1% of current loans go **straight** into default (these are "sudden" defaults, with no earlier delinquency). A loan that is **30 to 59 days** past due becomes current again in 55.9% of cases, but rolls to 60-89 days in **40.8%** of cases. A loan in the 60-89 day bucket goes into default in **100% of cases**.

> ⚠️ **This last value is a simplification of the simulator.** In our simulated data, no loan that is 60 to 89 days past due ever recovers: it comes from the way the simulator builds the delinquencies before a default. In reality, some loans are brought current, and the 100% rate would be markedly lower. Remember the **method**, not this number.

This matrix lets us move from one month to a longer **horizon**. By multiplying it by itself (with "90+" and "Exit" made absorbing, meaning that there is no way back), we get the probability of being in default in 1, 3, 6, or 12 months, depending on the starting bucket.

> 📐 **For those who want the formula.** If $P$ is the monthly matrix (with the absorbing states), the probability of being in state $j$ in $h$ months starting from $i$ is the element $(i, j)$ of $P^h$. This is the principle of Markov chains; the assumption is that a month's transitions depend only on the current state and are stable over time.

```python
print(O.default_probability(n).mul(100).round(1).to_string())
```
<!--output-->
```text
          1      3      6      12
0        0.1    0.5    1.6    3.7
1-29     0.0    3.2    4.5    6.5
30-59    0.0   41.0   41.6   42.9
60-89  100.0  100.0  100.0  100.0
```

A current loan defaults within 6 months with a probability of **1.6%**; a loan less than 30 days past due, **4.5%**; a loan 30 to 59 days past due, **41.6%**. This gives us both a **provisioning tool** (provision rates by bucket should increase like these probabilities, multiplied by the share of the balance that is lost when a loan defaults) and a **warning tool** (the 30-59 day bucket is a strong signal). Section 4.5 goes further by looking for signals **before** the first missed payments.

### 4.2.5 The concentration of the portfolio

Even if each loan is healthy, a portfolio can be **fragile** because it depends too much on one sector, one region, one customer. **Concentration** measures this dependence. The simplest measure is the **share** of each category in the outstanding balance; a summary indicator is the **Herfindahl-Hirschman index** (HHI), the **sum of the squared shares**.

> 📐 **HHI.** For $n$ categories with shares $s_1, \dots, s_n$ (adding up to 1): $\text{HHI} = \sum s_i^2$. It equals $1/n$ when all the shares are equal (maximum diversification) and 1 when everything is in a single category. (You will also find it on a scale from 0 to 10,000, when the shares are written as percentages.)

For example, with four categories at 40%, 30%, 20%, and 10%: 0.16 + 0.09 + 0.04 + 0.01 = **0.30**, to be compared with 1/4 = 0.25 for an equal split.

```python
conc = O.concentration(d, "2025-06-01")
reg = O.concentration(d, "2025-06-01", "region")
pro = conc.drop("Individuals") / conc.drop("Individuals").sum()
print((conc * 100).round(1).to_dict())
print("sector HHI:", round(O.hhi(conc), 3), "| professionals only:", round(O.hhi(pro), 3),
      "| regions:", round(O.hhi(reg), 3))
```
<!--output-->
```text
{'Individuals': 48.7, 'Commerce': 16.3, 'Services': 13.1, 'Building': 9.9, 'Restaurants': 7.0, 'Industry': 5.0}
sector HHI: 0.298 | professionals only: 0.232 | regions: 0.26
```

On June 30, 2025, individuals make up **48.7%** of the performing balance; the largest sector among professionals is **Commerce** (16.3% of the balance, or **32%** of the professional balance). The HHI of the sectors is **0.30** (the minimum possible with six categories: 0.17), that of professionals alone **0.23** (minimum 0.20), and that of the regions **0.26** (minimum 0.25 for four regions): the regions are **very well spread**, the sectors a little less so.

Concentration is a risk only when it meets a **shock**: a sector that deteriorates. That is what the next subsection shows.

### 4.2.6 A drift to spot: Commerce and Restaurants in 2025

To detect a drift, we compare the **default rate** of each sector over two periods. Since the loans are of different ages, we compute a rate per **loan-month** (defaults ÷ number of loans tracked each month), which we annualize (multiply by 12), and we add an **interval** based on the number of defaults (Poisson distribution).

```python
g = O.sector_risk(d)
a = g.pivot(index="sector", columns="period", values=["defaults", "rate"])
a["rate"] = (a["rate"] * 100).round(1)
print(a.loc[["Commerce", "Restaurants", "Building", "Services", "Industry", "Individuals"]].to_string())
```
<!--output-->
```text
            defaults         rate       
period         after before after before
sector                                  
Commerce        53.0   27.0   8.8    6.0
Restaurants     22.0   10.0   7.7    4.3
Building        20.0   17.0   5.4    6.0
Services        17.0   13.0   3.4    3.3
Industry        10.0    4.0   5.1    2.7
Individuals    285.0  214.0   4.7    4.5
```


![Left, annual default rate per 100 loans by sector in 2024 and in 2025, with a 95% interval. Right, each sector's share of the performing balance and the concentration index.](figures/ch04-sectors.png)

In the table, "before" is 2024 and "after" is 2025. The default rate of **Commerce** goes from **6.0** to **8.8** defaults per year per 100 loans, that of **Restaurants** from **4.3** to **7.7**. Taken separately, each sector has a wide interval (only ten defaults for Restaurants in 2024). When we group them, the comparison becomes clearer: 37 defaults in 2024 and 75 in 2025 for the two sectors together, or **5.5 then 8.5** defaults per year per 100 loans (a factor of 1.5). A test on how the defaults split between the two periods (a binomial test that takes into account the loan-months of each period) gives a **p-value of 0.03**: the rise is probably not due to chance alone. Two cautions. We picked these two sectors **after** looking at the table, which makes the p-value too optimistic (Volume III, chapter 2, multiple comparisons): it is a signal to follow, not a proof. And the loans of 2025 are not the same age as those of 2024; but individuals, whose loans have aged in a comparable way, hardly move (from 4.5 to 4.7), which makes this explanation unlikely. Other sectors also show changes (Industry goes from 4 to 10 defaults), but with **too few defaults** to conclude.


The drift of these two sectors meets a **concentration**: they make up 23% of the performing balance. It is exactly the kind of situation that a monitoring table should bring to the attention of the head of risk: "*Two sectors that weigh almost a quarter of the portfolio see their default rate rise by half; we recommend reviewing new lending in these sectors and revisiting the provisions.*" This sentence **does not claim to know the cause**: the simulator tells us (a shock programmed in 2025: risk multiplied by 1.6 for Commerce and by 1.4 for Restaurants), but in reality the analyst would report the fact, suggest hypotheses (the economy, seasonality, a particular batch of loans), and ask the credit department to check them.

> ✅ **Key takeaways.** (1) In insurance, the **mix** and the **ratio by segment** (with counts and intervals) show where the portfolio loses money; (2) in credit, loans are sorted into **delinquency buckets**, and we follow **nonperforming loans**, the **coverage ratio**, and their **denominators**; (3) **origination cohorts** are compared **at equal age**, never on the raw rate; (4) the **transition matrix** gives default probabilities by bucket and at different horizons; (5) **concentration** (shares, HHI) measures a fragility that becomes a risk when a shock hits it.

> 📒 **Practice.** Workbook, chapter 4: application 4.3 (cohorts at equal age), application 4.4 (transition matrix and probabilities over a horizon), exercises 4.4 to 4.6.


## 4.3 Management and regulatory reporting

An analyst in a bank or an insurance company spends a large part of their time producing **reports** (or returns): tables of indicators, sent every month or every quarter to management, sometimes to the supervisor. What they have in common with everything you have seen in this book is that each number is read by someone who **decides**. What sets them apart is that a mistake is **costly**: a wrong decision, a penalty, a loss of trust. This section describes what distinguishes the two main families of reports, then the four habits that make them reliable: a **single definition**, a **reconciliation** with accounting, a **four-eyes review**, a **log**.

### 4.3.1 Two families of reports

**Management reporting** is for steering the business: it is read by management, the credit committee, the underwriting teams. Its form and its indicators are **chosen by the company**. **Regulatory reporting** is required by a **supervisory authority** (the "supervisor"): its form, its definitions, and its deadlines are **imposed from outside**.

| | Management reporting | Regulatory reporting |
|----------------------|------------------------------|------------------------------------|
| **Who reads it** | management, committees, team leaders | the supervisor, sometimes the public |
| **Who sets the definitions** | the company | an external rule, to be applied to the letter |
| **Frequency** | suited to steering (weekly, monthly) | imposed (quarterly, annual…) |
| **Form** | free, readable | imposed templates, numbered lines |
| **Deadline** | "as soon as possible" | firm deadline |
| **Tolerance for errors** | an error is corrected in the next issue | an error can lead to an official correction, or even a penalty |
| **Evidence to keep** | useful | **mandatory**: calculation, version, approval, source data |

Internationally, a few large **families of rules** come up in these reports. For banks, rules on **capital** and **liquidity** (the Basel family); for the measurement of **expected credit losses** and the classification of loans by level of risk, the accounting standard IFRS 9; for **insurance contracts**, the standard IFRS 17; for **insurers' capital**, "Solvency"-type regimes. We mention them **as examples**. No calculation in this chapter is a regulatory calculation: definitions, thresholds, and formats vary from one country to another and change over time, and it is up to your company's **compliance function** to give them to you. Your role as an analyst is to **produce numbers that stand up to verification**.

> 🧭 **In practice: the two families are more alike than people think.** A good management report has the same discipline as a regulatory report (written definitions, checks, a log); it is simply less constrained. Bringing the habits of the second to the first is good protection: today's management numbers often become tomorrow's supervisory numbers.

### 4.3.2 One indicator, one definition, one calculation, one owner

Two people who compute "the nonperforming balance" can find two numbers (from 90 days past due, or from 91? the balance on the date of the default, or the principal still owed on the date of the report? with or without interest?). To avoid this, we keep an **indicator dictionary**. Each row answers five questions: *what definition* (written, unambiguous), *what source*, *who owns it*, *what check* validates it, *what reference date*.

| Indicator | Written definition | Source | Owner | Check |
|---------------|--------------------------|----------------|---------------|------------------------|
| Earned premium | annual premium × exposure of the period | policy management system | technical department | reconciliation with accounting |
| Frequency | number of claims of the accident year ÷ exposure | policy and claims management | technical department | nonzero exposure; count consistent with the previous month |
| Ultimate loss ratio | estimated ultimate cost ÷ earned premium | triangle and case files | actuarial team | gap between methods explained |
| Combined ratio | ultimate loss ratio + (expenses ÷ earned premium) | cost accounting | finance department | recomputed by another person |
| Performing balance | principal owed on loans less than 90 days past due on the report date | loan system | credit department | sum of the buckets = total |
| Nonperforming loans | balance of the loans in default (90 days or more) | loan system | risk department | reconciliation with accounting |
| Coverage ratio | provisions ÷ nonperforming loans | accounting | risk department | provisions = sum by bucket |
| Concentration (HHI) | sum of the squared shares of the balance by sector | loan system | risk department | shares add up to 1 |

> 💡 **Intuition.** This dictionary is to a report what the **data dictionary** is to a database (Volume II, section 4.2): without it, each reader makes their own reading, and two numbers diverge without anyone knowing which one to believe. It is also the rule "one number, one calculation" (Volume III, section 6.3.6) applied to the organization.

Here is the "pack" of numbers that the dictionary lets us produce, for the insurer (accident year 2024) and for the bank (June 30, 2025). The functions that compute them are **written once** and called by all the reports.

```python
ka, kb = O.insurer_kpis(d, 2024), O.bank_kpis(d, "2025-06-01")
print("insurer:", {k: round(float(ka[k]), 3) for k in ("frequency", "loss_ratio", "combined")})
print("bank   :", {"npl_$M": round(float(kb["npl"]) / 1e6, 2),
                   "npl_ratio": round(float(kb["npl_ratio"]), 3),
                   "coverage": round(float(kb["coverage"]), 3)})
```
<!--output-->
```text
insurer: {'frequency': 0.07, 'loss_ratio': 0.724, 'combined': 1.004}
bank   : {'npl_$M': 4.35, 'npl_ratio': 0.054, 'coverage': 0.674}
```

### 4.3.3 Reconciliation with accounting

**Reconciliation** (Volume II, chapter 3) is the most important check: we compare a management number with **another number that is supposed to represent the same thing**, taken from another system, in this case accounting. If the two do not agree, **one of them is wrong**, or else the difference is **explained** (a different booking date, for example).

In our example, the insurer's fictional accounting gives the booked premium of each year (`ch04-premium-ledger.csv`). We compare it with the earned premium of the management system and set a **tolerance**: a relative gap of 0.1% is accepted without explanation.

```python
ledger = pd.read_csv(os.path.join(D, "ch04-premium-ledger.csv"))
rec = O.reconcile(d, ledger, tolerance=0.001)
print(rec.assign(rel_gap=(rec["rel_gap"] * 100).round(2)).to_string())
```
<!--output-->
```text
      management      ledger      gap  rel_gap           verdict
year                                                            
2021   2470714.0   2470714.0      0.0     0.00  within tolerance
2022   5226472.0   5226472.0      0.0     0.00  within tolerance
2023   7178339.0   7178339.0      0.0     0.00  within tolerance
2024   8846669.0   8767049.0  79620.0     0.91        to explain
2025  10517276.0  10517276.0      0.0     0.00  within tolerance
```

Four years agree to the dollar. In **2024**, the management system gives \$8,846,669 and accounting \$8,767,049, a **gap of \$79,620** (0.91%), nine times the tolerance: it must be **explained** before publishing. The file of accounting adjustments contains six rows, all dated January 2025 (premium adjustments, late endorsements, one late cancellation): management recorded them in the 2024 year, but accounting recorded them in January 2025, on a separate line reserved for prior years (which is why the 2025 total above, which does not include them, still agrees).

```python
adj = pd.read_csv(os.path.join(D, "ch04-adjustments.csv"))
explained = adj["amount"].sum() == rec.loc[2024, "gap"]
print(adj["amount"].sum(), "=", rec.loc[2024, "gap"], "->",
      "gap fully explained" if explained else "residual gap")
```
<!--output-->
```text
79620.0 = 79620.0 -> gap fully explained
```

The six adjustments explain **the whole** gap. An honest report says so in one line ("gap of \$79,620 between management and accounting, explained by six adjustments booked in January 2025") and keeps the list. An **unexplained** gap, even a small one, must block publication: investigate it first.

Reconciliation does not only catch timing differences: it also catches **your own calculation errors**. One of the most frequent is **row multiplication** after a join. If we join premiums (one row per policy and per year) to claims (one row per claim) to compute a ratio, a policy that has had two claims sees its premium **counted twice**.

```python
x = d["ex"].merge(d["claims"][["policy_id", "acc_year"]], how="left",
                  left_on=["policy_id", "year"], right_on=["policy_id", "acc_year"])
print("rows before:", len(d["ex"]), "| after:", len(x))
before, after = d["ex"]["earned_premium"].sum() / 1e6, x["earned_premium"].sum() / 1e6
print(f"premium before: ${before:.2f} million | after: ${after:.2f} million")
```
<!--output-->
```text
rows before: 84875 | after: 85216
premium before: $34.24 million | after: $34.56 million
```

The number of rows goes from 84,875 to 85,216 and total premium from \$34.24 million to \$34.56 million (+0.9%, nine times the tolerance). No error message appears, no chart looks suspicious; only the **reconciliation with accounting** (or a simple check "number of rows before = number of rows after") reveals the problem. The right way is to **summarize the claims first** at the policy-year level (one row per policy and per year), then join.

> ⚠️ **Pitfall: a silent join.** A join between a table of unique keys and a table in which the key is repeated **multiplies** the rows of the first. The numbers look plausible (a little too large). The checks to make every time: **compare the row counts and the totals before and after** each join, and **reconcile** the final total with an independent source.

### 4.3.4 Four-eyes review, versions, and log

Even with automatic checks, a second person reviews the work. This is the **four-eyes** rule: whoever produces a report is not the one who approves it. The reviewer does not redo everything; they check four things: the **definitions** (they are indeed those of the dictionary), the **checks** (they have run and passed), the **changes** (those above a threshold come with a comment), and the **consistency with the previous report**. Their approval is **recorded**, with the date.


![The chain behind a reliable report: extraction and input checks, versioned calculations, reconciliation and four-eyes review, publication; the run log keeps track of each step.](figures/ch04-reporting-flow.png)

The **run log** keeps what is needed to **redo and prove** a number: the **version of the code** that computed it, the **cutoff date of the data** ("as of December 31, 2025"), the **result of each check**, the **name of the reviewer**. A simple test: redoing the calculation from the same data and the same code must give **exactly the same numbers**. This can be proven with a **fingerprint** (a hash) of all the published numbers.

```python
import hashlib, json
pack = {"insurer": {k: round(float(v), 4) for k, v in ka.items()},
        "bank": {k: round(float(v), 4) for k, v in kb.items()}}
print(hashlib.sha256(json.dumps(pack, sort_keys=True).encode()).hexdigest()[:16])
```
<!--output-->
```text
907ca23f353ff3f4
```

This fingerprint (sixteen characters of a cryptographic digest) changes **as soon as a single number changes**. It does not say that the number is right; it says that **we find exactly the same one again**. When the next month's report is computed, we keep the fingerprint of the previous one: if it is disputed, we redo the calculation and compare.

### 4.3.5 Calendar, corrections, and tolerance

Three practical rules complete the system.

- **One cutoff date per report.** Every number is "as of…". Data that arrive after the cutoff go into the next report: we **do not slip them silently** into a report that has already been approved.
- **One version per report.** When an error is discovered after publication, we **publish a corrected version** ("v2") with the list of what changed and why, rather than editing the existing file. Readers must be able to know **which number was seen when**.
- **A tolerance set in advance.** Saying "a 0.1% reconciliation gap needs no explanation" before computing keeps you from rationalizing afterward. The tolerance depends on what is at stake: at the bank, a tolerance on a regulatory report will be much tighter than on a team dashboard.

> ✅ **Key takeaways.** (1) **Management reporting** is chosen by the company, **regulatory reporting** is imposed: the discipline is the same, the tolerance for error is not; (2) each indicator has a **written definition, a source, an owner, a check** (the dictionary); (3) management numbers are **reconciled** with accounting, with a tolerance set in advance, and an unexplained gap blocks publication; (4) a **second person** approves, a **log** is kept (version, cutoff date, checks, reviewer) along with a **fingerprint** to prove that the same numbers are found again; (5) the most frequent errors are **silent joins**: compare the row counts and the totals before and after.

> 📒 **Practice.** Workbook, chapter 4: application 4.5 (reconciliation and join), exercises 4.7 and 4.8.


## 4.4 ➕ Going further: frequency, severity, loss ratio, and combined ratio

> 🧭 **Optional section.**

Section 4.2 showed that drivers under 25 lose money. It did not say **why**, or **by how much** the rates should change. To answer, we split the cost into two pieces (**frequency** and **severity**), explain each one with a **generalized linear model** (GLM) that takes several characteristics into account at once, and compare what the model says about the risk with what the rating plan charges.

### 4.4.1 Why separate frequency and average cost

A segment's loss ratio follows from three quantities.

> 📐 **Loss ratio = frequency × average cost ÷ average premium.**
> Comparing two segments means comparing three ratios: that of the frequencies, that of the average costs, that of the premiums.

Let us apply this to the under-25 and 40-59 bands (2021-2024).

```python
t = O.loss_ratio_table(d, "age_class")
t["avg_premium"] = t["premiums"] / t["exposure"]
j, r = t.loc["< 25"], t.loc["40-59"]
q = {c: j[c] / r[c] for c in ["frequency", "avg_cost", "avg_premium", "loss_ratio"]}
print("frequency x", round(q["frequency"], 2), "| average cost x", round(q["avg_cost"], 2),
      "| premium x", round(q["avg_premium"], 2))
print("loss ratio: x", round(q["loss_ratio"], 2), "=",
      round(q["frequency"] * q["avg_cost"] / q["avg_premium"], 2))
```
<!--output-->
```text
frequency x 4.39 | average cost x 1.31 | premium x 3.23
loss ratio: x 1.78 = 1.78
```

A young driver has **4.4 times as many claims** as a driver aged 40-59, each claim costs **1.3 times as much** on average, and their premium is only **3.2 times** as high: the loss ratio is therefore **1.8 times** that of the other segment (102% against 57.5%). Frequency explains most of the gap; average cost adds a little (mostly through a few large claims: section 4.4.3 finds no effect of age on property damage claims); **the premium does not make up** for enough of it.

### 4.4.2 The Poisson GLM with exposure

A number of claims is a **count** (0, 1, 2…): we model it with a **Poisson distribution**. The Poisson GLM links the expected frequency to the characteristics of the policy through an **exponential**: each characteristic **multiplies** the frequency by a coefficient. This is exactly what a rating plan does: a base price multiplied by coefficients for age, zone, and power.

> 📐 **For those who want the formula.** For a policy-year $i$ with exposure $e_i$ and characteristics $x_i$, we assume that the number of claims $N_i$ follows a Poisson distribution with mean $e_i \exp(\beta_0 + \beta \cdot x_i)$. In other words, $\ln E[N_i] = \ln(e_i) + \beta_0 + \beta \cdot x_i$: the term $\ln(e_i)$, which has no coefficient to estimate, is called an ***offset***. It says that **at equal risk, twice the exposure gives twice the claims**. The value $\exp(\beta)$ for a level is a **frequency ratio**, with all the other characteristics held fixed.

An example by hand. If the base frequency (40-59, zone A, personal use, power 1) is 4.0% per policy-year, and if the coefficients are 2.8 for drivers under 25 and 1.5 for zone C, the frequency of a young driver in zone C is 4.0% × 2.8 × 1.5 = **16.8%**: one claim every six years on average.

The library call takes a few lines. The starting table has **one row per policy and per year** (2021-2024, which leaves out the incomplete year 2025) with the number of reported claims.

```python
import statsmodels.api as sm, statsmodels.formula.api as smf
base = O.policy_years(d)
f = ("n_claims ~ C(age_class, Treatment('40-59')) + C(zone, Treatment('A')) + C(power)"
     " + C(use, Treatment('Personal')) + np.log(bonus_malus)")
mod = smf.glm(f, data=base, family=sm.families.Poisson(), offset=np.log(base["exposure"])).fit()
print(O.relativities(mod, "age_class", "40-59").round(2).to_string())
print(O.relativities(mod, "zone", "A").round(2).to_string())
```
<!--output-->
```text
       ratio   low  high
25-39   1.20  1.10  1.31
60+     1.16  1.05  1.29
< 25    2.84  2.56  3.16
40-59   1.00  1.00  1.00
   ratio   low  high
B   1.19  1.08  1.30
C   1.51  1.38  1.66
D   1.80  1.63  1.99
A   1.00  1.00  1.00
```


![Frequency ratio of each age band to the 40-59 band (Poisson GLM, 95% interval) and the corresponding price difference in the rating plan.](figures/ch04-glm-age.png)

Drivers under 25 have a frequency **2.84 times** that of the 40-59 band (interval from 2.56 to 3.16), for the same zone, power, use, and bonus-malus; the simulator programs 2.3 ÷ 0.8 = 2.9. The 25-39 band is at 1.20 and the 60+ band at 1.16. As for the zones, zone D has 1.80 times the frequency of zone A, zone C 1.51 times, and zone B 1.19 times. The bonus-malus is a coefficient that rises after claims and falls after claim-free years; its elasticity (the coefficient of its logarithm) is estimated at 1.36, while the simulator programs 1.5. The **dispersion statistic** (Pearson's statistic divided by the degrees of freedom is 1.02) shows that a Poisson distribution is a good choice here: had it been well above 1, the model would have understated the uncertainty, and a more flexible distribution would have been needed (negative binomial, for example).

> 💡 **Why "all else being equal" matters.** Young drivers also have a higher bonus-malus coefficient (fewer years of driving without an accident): the raw comparison of frequencies mixes the effect of age with that of the bonus-malus. The GLM separates the two, like the multiple regression of Volume III, chapter 3.

### 4.4.3 Severity: a Gamma model

The **cost of a claim** is a positive number, skewed, with a long tail: we model it with a **Gamma distribution** and a logarithmic link function, which gives, as for frequency, **multiplicative coefficients**. So that the large bodily injury claims do not dominate the estimate, we limit ourselves here to **property damage claims**, which are more homogeneous, and we test whether zone or age changes their cost, along with a yearly trend (inflation).

```python
mod_s = O.severity_glm(d)
ci = np.exp(mod_s.conf_int()).round(2)
ci.columns = ["low", "high"]
res = pd.concat([np.exp(mod_s.params).round(3).rename("ratio"), ci], axis=1).iloc[1:]
res.index = [i.split("[T.")[-1].rstrip("]") for i in res.index]
print(res.to_string())
```
<!--output-->
```text
          ratio   low  high
B         0.987  0.91  1.07
C         0.998  0.92  1.08
D         1.024  0.94  1.12
25-39     0.962  0.89  1.04
60+       0.990  0.91  1.08
< 25      0.980  0.91  1.06
rel_year  1.024  0.99  1.05
```

**No effect is detectable**: all the intervals contain 1. Zone D is estimated at +2% (from −6% to +12%), while the simulator programs +5% for zones C and D: the interval contains this value, but **also zero**. The yearly trend is **+2.4%** a year (from −1% to +5%), which is compatible with the programmed inflation of 4% a year, and with zero. With about 3,300 property damage claims and a wide spread, **the data do not let us draw a conclusion about severity**, whereas frequency reads very clearly. It is a general lesson: the cost of a claim is much harder to explain than its frequency, and a model that claims otherwise with little data is suspect.

> ⚠️ **Pitfall: concluding that there is no effect.** An interval that contains 1 does not say "there is no effect": it says "the data cannot settle the question". Here, a 4% rise in cost per year is perfectly compatible with the estimate, and it is precisely a gap of this kind that makes the loss ratio slip from year to year.

### 4.4.4 Are the rates adequate?

Let us compare, age band by age band, **what a policy-year costs** (the observed pure premium) and **what the rating plan charges**.

```python
t = O.loss_ratio_table(d, "age_class").loc[["< 25", "25-39", "40-59", "60+"]]
t["avg_premium"] = t["premiums"] / t["exposure"]
t["pure_premium"] = t["loss_ratio"] * t["avg_premium"]
t["required_change"] = t["loss_ratio"] / (1 - O.EXPENSES) - 1
print(t[["avg_premium", "pure_premium"]].round(0).join((t["required_change"] * 100).round(0)).to_string())
```
<!--output-->
```text
           avg_premium  pure_premium  required_change
age_class                                            
< 25            1159.0        1183.0             42.0
25-39            524.0         329.0            -13.0
40-59            359.0         206.0            -20.0
60+              426.0         256.0            -16.0
```

The last column is in percent. For drivers under 25, the average premium (\$1,159) is almost **equal** to the pure premium (\$1,183): **nothing** is left for expenses, which are 28% of the premium. To bring the combined ratio to 100%, the loss ratio would have to be 72%, hence an increase of **42%** in their premium (if expenses stay proportional to the premium). Conversely, the premium of the 25-39 band could fall by about **13%** without dropping below break-even, that of the 40-59 band by **20%**, and that of the 60+ band by **16%**: they **subsidize** drivers under 25.

> ⚠️ **Pitfall: turning this into a raw recommendation.** Raising a segment's premium by 42% drives customers away, and it is **often the best risks in the segment that leave first** (this is **adverse selection**): the loss ratio of those who stay may even **get worse**. A serious recommendation therefore presents several scenarios (a gradual increase, a partial increase combined with a deductible, action on the bonus-malus), with their likely effect on volume, and acknowledges that **the analysis shows the need**, not the **market's reaction**.

As for the overall drift, it can be read in the ratio of the whole portfolio. The ultimate loss ratio estimated by the chain ladder goes from 72.4% (2024) to **77.3%** (2025); to bring the combined ratio back to 100% for 2025, premiums would have to rise by about **7%** on average (**14%** with the case estimate), **if** costs stop rising. But cost inflation of 4% a year, against a 2% yearly rate increase, pushes the loss ratio up by about **2% a year in relative terms** (nearly one and a half points of loss ratio).

This drift explains only part of the rise, though: over four years, it would take the loss ratio from 60% to 65%, not to 82%. A good part of the rest comes from **large claims**: 4 files above \$50,000 for 2021, 24 for 2025, in a portfolio four times as large. When each claim is capped at \$50,000, the reported loss ratio only rises from 52% to 62%. Another signal deserves watching: in **zone C**, the frequency goes from 8.3% in 2024 to 9.9% in 2025, while it moves little elsewhere (the simulator programs +25% there in 2025).


### 4.4.5 The combined ratio by segment, with caution

A segment's combined ratio is computed like that of the whole (loss ratio + expenses). But **expenses are not spread evenly**: a policy sold by a broker does not cost the same to acquire as a policy sold in an agency, and a young driver requires more claims handling. Our dataset assumes a **uniform** expense ratio of 28%, which is a simplification: a combined ratio by segment is therefore only an **order of magnitude**. The three precautions of section 4.1.6 apply: counts, intervals, large claims.

> ✅ **Key takeaways.** (1) A segment's loss ratio breaks down into **frequency × average cost ÷ average premium**; (2) a **Poisson GLM with an exposure offset** gives frequency ratios **all else being equal**; the Gamma GLM does the same for cost, but cost is much harder to estimate; (3) an interval that contains 1 means "we do not know", not "no effect"; (4) comparing the pure premium with the premium charged shows **which segments are underpriced**, but says nothing about the **market's reaction**; (5) a combined ratio by segment depends on an **allocation of expenses** that is itself an assumption.

> 📒 **Practice.** Workbook, chapter 4: application 4.6 (a frequency GLM and reading a rating plan), exercises 4.9 and 4.10.


## 4.5 ➕ Going further: early warning indicators

> 🧭 **Optional section.**

The head of risk had asked a second question: "*Where is the next problem hiding, before it shows up in the accounts?*" The transition matrix of section 4.2 gives part of the answer (a loan that reaches 30 days past due is a strong signal), but **thirty days past due is already late**. An **early warning indicator** looks for signals **further upstream**: behaviors that come before the delinquencies. The challenge is to build them **without cheating with the future** and to evaluate them honestly.

### 4.5.1 Lagging signals and leading signals

There are two families.

- **Lagging indicators** describe an event that **has already happened**: days past due, the default itself. They are useful for measuring, but they warn too late.
- **Leading indicators** describe a behavior that **comes before** the event: payment incidents (a rejected direct debit, an installment paid in two parts), growing use of the overdraft, less money coming into the account.

Our monthly tracking contains three signals: `days_past_due` (lagging), `incidents_3m` (number of payment incidents over the last three months), and `overdraft_use` (share of the authorized overdraft that is used, between 0 and 1), the last two being leading. A fourth item is known when the loan is granted: the **origination score**.

### 4.5.2 Looking at the months before the default

Before building a model, we **look**. For the loans that default, we place ourselves *x* months before the default (*x* = 0 is the month of the default) and compute the average value of each signal; we compare it with the loans that never default. Here we use the date of the default, **known after the fact**, only to **describe**: we will not use it to predict.

```python
sg = O.signals_before_default(d)
print(sg.round(2).to_string())
```
<!--output-->
```text
             days_past_due  incidents_3m  overdraft_use
months_left                                            
0.0                  99.52          0.10           0.13
1.0                  51.69          1.38           0.46
2.0                  30.39          1.25           0.44
3.0                  12.49          1.17           0.42
4.0                   9.04          0.93           0.40
5.0                   0.00          0.87           0.37
6.0                   0.56          0.67           0.34
7.0                   0.76          0.10           0.13
8.0                   0.78          0.10           0.13
never                 0.71          0.10           0.13
```

Loans that never default have, on average, 0.71 days past due, 0.10 incidents, and 13% of the overdraft used. Six months before the default, the **days past due** have not moved (0.6), but **incidents** are already 6.7 times as frequent (0.67) and the **overdraft** used is at 34%: the leading signals stand out **from the sixth month**. At 4 months, a delay of about 9 days appears; at 2 months, 30 days; at 1 month, 52 days. Days past due are therefore a **late signal**, whereas incidents and the overdraft give **several months' notice**. (In row 0, incidents and the overdraft fall back to their ordinary level: this is an artifact of the simulator, which does not produce these signals in the month of the default.)

### 4.5.3 Building the alert without cheating

Now we want to **predict**; three rules prevent the classic mistakes.

1. **One row per loan and per month, with only what is known that month.** For a loan in month *t*, the variables are computed from the rows **up to and including *t*** (the days past due in *t*, the average overdraft use over three months, the change in overdraft use over three months, the incidents over three months). Using the future (even by accident, for example an average overdraft use computed over the loan's whole history, default included) would give a model that is superb in testing and useless in real life.
2. **A clear target.** We set a **six-month horizon**: the target is 1 if the loan defaults within the next six months (and is not already in default), 0 otherwise. We keep only the months whose horizon is **fully observed** (up to June 2025); otherwise, a default that would occur after December 2025 would be counted as no default for a loan observed in October.
3. **A split in time.** We train on **2023** and test on **2024 and the first half of 2025**, as we would in real life: no row from the test period is used for training.

The model is a simple **logistic regression** (Volume III, chapter 3), on standardized variables.

> 🧭 **A discreet leak, and how to check it.** For a loan observed in December 2023, the six-month target is only known in **June 2024**: on January 1, 2024, some of our labels did not exist yet. Strictly speaking, you should leave a gap equal to the horizon and stop training in June 2023. We redid the calculation this way: for 100 files a month, the precision (88%) and the recall (54%) given below do not change. Always make this check: elsewhere, the difference can be large.

```python
m, tr, te, coef = O.alert_model(d)
print(f"{len(tr):,} training rows (2023) | {len(te):,} test rows (2024 to June 2025)")
print("share of positive cases:", O.pct(tr["y"].mean(), 1), "|", O.pct(te["y"].mean(), 1))
print(coef.round(2).to_dict())
```
<!--output-->
```text
44,787 training rows (2023) | 122,609 test rows (2024 to June 2025)
share of positive cases: 2.6% | 2.4%
{'days_past_due': 0.36, 'incidents_3m': 0.6, 'overdraft_avg3': 0.99, 'overdraft_delta': 0.26, 'origination_score': -0.72}
```

In the training table, **2.6%** of the rows are positive cases: the class is **rare**. The coefficients (the variables being standardized) show that overdraft use is the strongest signal (0.99), ahead of incidents (0.60), while the origination score works in the expected direction (−0.72: a better score when the loan is granted, less risk) and days past due count for less (0.36), once the other signals are taken into account.

> 💡 **A row is not a loan.** A loan that will default in five months appears as a positive case in each of the five months before the default. The "2.4% of positive cases" counts **loan-months**, not loans. Keep this in mind when talking about the number of alerts.

### 4.5.4 Evaluating against the committee's workload

A credit committee cannot review every loan: it reviews, for example, **the hundred riskiest files according to the alert score, each month**. So we evaluate the alert **under this constraint**.

- **Precision** is the share of the files reviewed that really do default within six months (how much time does the committee waste?).
- **Recall** is the share of **all future defaults** that are among the files reviewed (how many defaults does it miss?).

We compute both each month for a number *k* of files, and take the average. We redo the calculation **keeping only the loans that are not yet 30 days past due**: these are the ones the committee would not see otherwise, since the loans already past due are already being followed.

```python
ev = O.evaluate_topk(te)
ev2 = O.evaluate_topk(te[te["days_past_due"] < 30])
print((pd.concat([ev, ev2], axis=1, keys=["all loans", "not yet at 30 days"]) * 100).round(0).to_string())
```
<!--output-->
```text
    all loans        not yet at 30 days       
    precision recall          precision recall
k                                             
25      100.0   16.0               99.0   21.0
50      100.0   31.0               90.0   37.0
100      88.0   54.0               58.0   48.0
200      52.0   64.0               33.0   54.0
400      28.0   69.0               18.0   59.0
```

```python
rule = te[te["days_past_due"] >= 30]
print("loans flagged per month:", round(len(rule) / te["month"].nunique(), 1))
print("precision:", O.pct(rule["y"].mean(), 1), "| recall:", O.pct(rule["y"].sum() / te["y"].sum(), 1))
```
<!--output-->
```text
loans flagged per month: 67.5
precision: 60.8% | recall: 24.8%
```


![Left, precision and recall of the alert by number of loans reviewed each month, compared with the "already 30 days past due" rule. Right, number of months between the first alert and the default.](figures/ch04-alerts.png)

With a committee that reviews **100 files a month**, 88% of the files reviewed default within six months (the precision) and we catch 54% of future defaults (the recall). The **reference rule**, "review every loan that is already 30 days or more past due", selects 68 loans a month on average, with a precision of 61% and a recall of 25%: the alert catches twice as many defaults, for a slightly heavier workload. **Even at equal workload** (68 files), it wins clearly: 99% precision and 42% recall. If we remove the loans already past due, the task is harder: the precision at 100 files falls to 58% and the recall to 48%, but the alert remains **useful**, because these are the loans nobody is looking at yet.

Two lessons from the figure. First, **precision and recall pull against each other**: the more files we review, the more defaults we catch (recall rises from 16% to 69% between 25 and 400 files), but the lower the proportion of true cases (from 100% to 28%). The **choice of k is a management decision**, not a statistical one: it depends on the committee's time and on the cost of a needless alert (a customer contacted for no reason, a damaged relationship). Second, recall levels off at **69%**, not at 100%.

### 4.5.5 The lead time and sudden defaults

For the loans that default and were flagged by the alert (in a month's top 100), we measure the **number of months between the first alert and the default**. The median is **4 months**: a committee that is warned generally has four months to act (meet the borrower, renegotiate the payment schedule, ask for security), which is valuable.

Why does recall level off at 69%? Because **29% of defaults are sudden**: the loan goes from "current" to "default" with no earlier signal (fraud, death, the sudden bankruptcy of a customer). We know it because the simulator programs it (22% of defaults among individuals, 42% among professionals); in real life, the share of sudden defaults is **discovered** afterward, by examining what the defaulted loans were showing beforehand. No alert based on behavior can anticipate them: **a ceiling on recall is a property of the problem**, not of the model.


> ⚠️ **Pitfall: promising better than the ceiling.** If someone presents a recall of 95% to management, ask whether information from the future has been used. A result that is **too good** is a result to check before celebrating.

### 4.5.6 From alert to action

An alert is useful only if it triggers something. Three practices make the difference.

- **A planned action for each alert level**: a call from the account manager, an offer to reschedule, a review of the file. Without action, the model is useless.
- **Feedback.** Record what happened to each file reviewed (brought current, default avoided, default despite the action). This feedback is what makes it possible to **recalibrate the threshold** and to measure how effective the actions are.
- **Monitoring the model.** The model was trained in 2023. The top-100 precision is computed **each quarter**: it is 80% in the first quarter of 2024 and 94% to 98% in early 2025. It is rising, which is not a sign of aging, but it depends on the **number of positive cases** and on the **size of the portfolio** (which grows between 2024 and 2025). An alert model is therefore monitored like an indicator: **every quarter, compare** the precision, the recall, and the number of alerts, and retrain when they drift.

```python
print({str(k): int(round(v * 100)) for k, v in O.precision_by_quarter(te).items()})
```
<!--output-->
```text
{'2024Q1': 80, '2024Q2': 81, '2024Q3': 84, '2024Q4': 93, '2025Q1': 98, '2025Q2': 94}
```

> ✅ **Key takeaways.** (1) **Leading indicators** (incidents, overdraft) give several months' notice, days past due arrive too late; (2) the alert is built **without the future**, with a **horizon**, a **split in time**, and months whose horizon is fully observed; (3) precision and recall are evaluated **against the committee's workload** (top *k*) and compared with a **simple rule**; (4) the **lead time** (4 months in median) is what makes the alert valuable; (5) **sudden defaults** put a ceiling on recall: it is a limit of the problem; (6) the alert must trigger an action, and the model is **monitored** quarter after quarter.

> 📒 **Practice.** Workbook, chapter 4: application 4.7 (alert threshold and committee workload), exercise 4.11.


## 4.6 ➕ Going further: regulatory and management reporting for banks and insurers

> 🧭 **Optional section.**

Section 4.3 set out the principles. This one puts them into practice on two **reports** built from start to finish: a management report for the insurer and one for the bank, with their **consistency checks** and the way to **justify a gap**. They are **generic mock-ups**: no official format of any authority is reproduced, the line numbers (A01, B03…) are made up, and the thresholds (a change of 5 points, a tolerance of 0.1%) are example choices.

### 4.6.1 A report is a table of numbered lines

A report does not have the freedom of a chart. Each **line** has a **stable number**, a **label**, a **written definition** (the one in the dictionary, section 4.3.2), and a **check**. A well-made report reads from top to bottom like a small calculation: the first lines are **amounts taken from the systems**, the next ones are **lines computed** from the first, and the last ones give the **ratios**. The reader (or the supervisor) can thus **redo the arithmetic**.


![Generic mock-up of a management report for the insurer, year 2024: each line has a number, a label, and a value; lines A04 to A06 are computed from lines A01 to A03.](figures/ch04-report-mockup.png)

The stable number is essential: when a report is **changed** from one period to the next (a line added, a definition clarified), the numbering makes it possible to compare **this year's line A05 with last year's line A05**, and to keep a **change history**.

### 4.6.2 Two management reports

Here is the insurer's report for accident year 2024 and the bank's report on June 30, 2025. All the values come from the functions written **once** for the dictionary (section 4.3.2).

```python
ra, rb = O.insurer_report(d, 2024), O.bank_report(d, "2025-06-01")
print(O.show_report(ra).to_string())
print(O.show_report(rb).to_string())
```
<!--output-->
```text
                                  label            value
line                                                    
A01                      Earned premium  $8,847 thousand
A02   Estimated ultimate cost of claims  $6,409 thousand
A03                            Expenses  $2,477 thousand
A04                 Underwriting result    -$40 thousand
A05                          Loss ratio            72.4%
A06                      Combined ratio           100.4%
                             label             value
line                                                
B01             Performing balance  $76,171 thousand
B02            Nonperforming loans   $4,347 thousand
B03       Nonperforming loan ratio              5.4%
B04   Provisions (fictional rates)   $2,928 thousand
B05                 Coverage ratio             67.4%
B06      Concentration index (HHI)             0.298
B07     Number of performing loans             8,315
```

The insurer shows **\$8.85 million** of earned premium, **\$6.41 million** of estimated claims, and **\$2.48 million** of expenses, hence an underwriting result of **−\$40,000**: a combined ratio of **100.4%**, just above break-even. The bank shows a performing balance of **\$76.2 million**, **\$4.3 million** of nonperforming loans (**5.4%**), a coverage ratio of **67%** (with our fictional provision rates), and a concentration index of **0.30**. Every line can be found in sections 4.1, 4.2, and 4.3.

### 4.6.3 Consistency checks

There are four families of checks, from the simplest to the most demanding.

1. **Internal arithmetic checks**: the computed lines are indeed equal to what their definition gives. These checks are almost trivial, but they catch layout errors (a broken formula in a spreadsheet, a misplaced rounding).
2. **Completeness checks**: all the policies or all the loans of the source system are indeed represented (no loan without a record, no claim without a policy).
3. **Checks between sources** (the reconciliations of section 4.3.3): the management number and the accounting number agree, or the gap is explained.
4. **Change checks**: a line that changes by more than a threshold compared with the previous period must come with a **comment**.

```python
print(O.report_checks(ra, rb).to_string())
```
<!--output-->
```text
A04 = A01 - A02 - A03      True
A05 = A02 / A01            True
A06 = A05 + A03 / A01      True
B03 = B02 / (B01 + B02)    True
B05 = B04 / B02            True
0 < HHI <= 1               True
```

The six arithmetic checks pass. **A check that can never fail is useless**: to make sure ours work, we **inject an error** and verify that they detect it. Here, we increase the expenses by 10% without updating the computed lines.

```python
ra_wrong = ra.copy()
ra_wrong.loc["A03", "value"] *= 1.10
print(O.report_checks(ra_wrong, rb).loc[lambda s: ~s].to_string())
```
<!--output-->
```text
A04 = A01 - A02 - A03    False
A06 = A05 + A03 / A01    False
```

Two checks turn red: A04 (the underwriting result no longer equals A01 − A02 − A03) and A06 (the combined ratio no longer equals A05 plus expenses divided by premium). The report's checks work.

```python
prev, curr = O.insurer_kpis(d, 2023), O.insurer_kpis(d, 2024)
change = (curr["loss_ratio"] - prev["loss_ratio"]) * 100
print(round(change, 1), "points of loss ratio:", "comment required" if abs(change) > 5 else "ordinary change")
loans_ok = d["tracking"]["loan_id"].isin(d["loans"]["loan_id"]).all()
claims_ok = d["claims"]["policy_id"].isin(d["policies"]["policy_id"]).all()
print("completeness:", bool(loans_ok), bool(claims_ok))
```
<!--output-->
```text
7.2 points of loss ratio: comment required
completeness: True True
```


The ultimate loss ratio goes from 65.3% (2023) to 72.4% (2024), or **+7.2 points**: above the 5-point threshold, **a comment is required**. The completeness checks pass: each loan in the tracking file has its record, each claim has its policy.

> 🧭 **In practice: where to put the checks.** Write them **in the code that produces the report**, not in a spreadsheet on the side. Each run **fails** (or at the very least **warns**) if a blocking check fails, and the result of all the checks goes into the log (section 4.3.4). It is the same approach as a program's automated tests.

### 4.6.4 Justifying a gap or a change

A change check or a reconciliation that fails calls for a **written justification**. It always follows the same four-part plan: **the fact** (what changed, by how much), **the established cause** (what we have verified), **the likely cause** (what we suppose, stated as such), **the follow-up** (what has been decided). For the change in the loss ratio above:

> **A05, 2024 loss ratio: +7.2 points (65.3% → 72.4%).** *Fact*: the estimated average cost of a claim goes from \$4,305 to \$4,976 (+15.6%), while the frequency stays stable (7.2% → 7.0%) and the average premium increases by only 2%. *Established cause*: the rise comes from the average cost, not from the frequency (the annual table of section 4.1.1 shows it). *Likely cause*: mostly large claims (22 files above \$50,000, against 12 in 2023; capped at \$50,000, the average cost rises by only 3%), and cost inflation above the yearly rate increase; to be confirmed with the claims department, because we have not broken the change down by type of claim. *Follow-up*: a breakdown by type and by segment, then a review of the rates at the next committee.

The text **does not claim to know the cause** when it does not: it separates what has been verified from what is supposed (this is the rule of section 4.2.6: a drift is **reported**, its causes are **suggested**). The materiality threshold ("from what size do we justify a gap?") is set in advance.

### 4.6.5 What regulatory reporting adds

A report meant for a supervisor takes up everything above and **adds constraints** that we do not simulate.

- **An imposed template**: lines, definitions, and groupings set by the applicable text; the analyst **no longer chooses** the definitions, but **applies** them and documents their interpretation when the text leaves room for doubt.
- **A firm deadline and a calendar**: the report must go out on a given date, which means planning the production, the checks, and the approval backward from it.
- **An audit trail**: it must be possible to **redo the calculation** several years later (data, code, and parameters kept), and to show who approved what.
- **An attestation**: a manager signs the report and vouches for its accuracy, hence the emphasis on checks and on the four-eyes review.
- **A correction procedure**: an error discovered after submission is corrected according to a set procedure, with supporting evidence.

> ⚠️ **An honest reminder.** This chapter does not prepare you to fill in a real regulatory report: the applicable texts (their definitions, their thresholds, their formats) depend on your country, your business, and the version in force; they do not appear here, and you will have to get them from the compliance function. What you take away is the **discipline**: written definitions, checks that can really fail, reconciliation, approval, a log.

> ✅ **Key takeaways.** (1) A report is a table of **numbered lines** that reads like a small calculation; (2) four families of checks: **arithmetic**, **completeness**, **between sources**, **change**; (3) **test your checks** by injecting an error; (4) **justify** a gap by separating the fact, the established cause, the likely cause, and the follow-up; (5) regulatory reporting adds an **imposed template, a deadline, an audit trail, an attestation, a correction procedure**, which we do not simulate.

> 📒 **Practice.** Workbook, chapter 4: exercise 4.12 (writing checks and justifying a gap).


## Chapter 4 summary


You can now:

- **measure an insurance portfolio**: exposure in policy-years, frequency, average cost, pure premium, **loss ratio**, and **combined ratio** (loss ratio + expenses), and **explain why the latest year is incomplete** (late reporting and late payments);
- **build a development triangle**, compute **factors** and an **ultimate** with the **chain ladder** method, and **judge the estimate against the truth** (from +5.1% for 2022 to −6.9% for 2025), knowing that a tail factor based on a single year is fragile;
- **be wary of large claims**: 1% of the claims carry 28.6% of the cost, and a segment's loss ratio without an interval can wrongly name "the worst zone" (85% raw, 65% capped);
- **read the mix and the profitability by segment** (drivers under 25: frequency ×4.4, loss ratio of 102%, combined ratio of 130%) and **monitor a loan portfolio** by delinquency buckets, nonperforming loans, and coverage ratio, while looking at **the denominator**;
- **compare origination cohorts at equal age** (the 2024 H1 vintage at 11.4% default at 18 months against 7.6% to 8.3%), **build a transition matrix** and derive default probabilities over a horizon, **measure concentration** (HHI), and **spot a sector drift** (Commerce and Restaurants, from 5.5 to 8.5 defaults per year per 100 loans);
- **produce a reliable report**: one indicator, one definition, one owner; a **reconciliation** with accounting (a gap of \$79,620 explained by six adjustments); checks **tested by injecting errors**; a four-eyes review, a log, and a fingerprint;
- ➕ **explain** frequency with a **Poisson GLM with exposure** (2.84 times as many claims for drivers under 25, for the same characteristics), recognize that severity is **not** explained with these data, and **quantify inadequate rates** (+42% for drivers under 25);
- ➕ **build an early warning without the future** (trained on 2023, tested on 2024-2025), evaluate it **against the committee's workload** (88% precision and 54% recall for a hundred files a month, against 61% and 25% for the "30 days past due" rule), measure its **lead time** (4 months) and its **ceiling** (29% of defaults are sudden, hence a recall of about 70% at best);
- ➕ **justify a gap** by separating the fact, the established cause, the likely cause, and the follow-up.

The following table sums up what we measured in this chapter.

| Question | Result |
|--------------------------------------|----------------------------------------------|
| Reported loss ratio in 2021 and 2025 | 60% then 82% (2025 combined ratio above 100%, even once completed: loss ratio of 77% to 83%) |
| Development factors of the payments | 2.22; 1.20; 1.10; 1.07 (32% of the final cost is paid in the first year) |
| Gap between the chain ladder and the truth | +5.1% (2022), +0.2% (2023), −1.7% (2024), −6.9% (2025) |
| Share of the 1% most expensive claims | 28.6% of the total cost |
| Loss ratio of zone A, raw then capped at \$50,000 | 85% then 65% (raw interval from 70% to 102%) |
| Drivers under 25: frequency, loss ratio, combined ratio | ×4.4; 102%; 130% (required rate increase: 42%) |
| Poisson GLM: under 25 against 40-59 | 2.84 (from 2.56 to 3.16) |
| Nonperforming loan ratio | 3.9% (Dec. 2024), 5.4% (June 2025) |
| Cumulative default at 18 months, 2024 H1 vintage against the others | 11.4% against 7.6% to 8.3% |
| Probability of default within 6 months, by bucket | 1.6% (current), 4.5% (1-29 days), 41.6% (30-59 days) |
| Commerce and Restaurants, defaults per year per 100 loans | 5.5 then 8.5 (p = 0.03) |
| Early warning, 100 files a month | precision 88%, recall 54%, median lead time 4 months (recall of 69% with 400 files) |
| Reconciliation of 2024 premium | gap of \$79,620 (0.91%), explained |

The thread running through the chapter fits in one sentence: **we do not know yet the cost of what we have already sold, and the analyst's job is to estimate it honestly, to monitor it, and to say what we do not know**. Three habits to remember:

> 🧭 **In practice: three habits.**
> 1. **Compare equal periods, at equal age.** Never put a complete year next to an incomplete one, or a twenty-four-month cohort next to a six-month one.
> 2. **Give an interval and a count.** A segment ratio, a reserve, a default rate without an interval are numbers without humility.
> 3. **Check, test the checks, keep a record.** A report is not reliable because it looks right, but because it reconciles with another source, its checks can fail, and it can be redone identically.

> ⚠️ **An honest reminder.** Everything is **simulated**, and the "truths" (final costs, default months, sudden defaults, the looser vintage, the sector shock) are known only because we wrote the simulator. Several numbers rest on **simplifying assumptions** that we have stated: a loan in default stays "nonperforming" for twelve months, the provision rates are **fictional**, expenses are a uniform 28%, no loan 60 to 89 days past due ever recovers, and the loan portfolio runs off after June 2025. No calculation in this chapter is a regulatory calculation: official rules and formats are not reproduced.

Chapter 5, a supplementary chapter, deals with a tool that many analysts have already tried: **large language models** (LLMs). We will see what they can do for an analysis (write a SQL query, draft a comment, make up test data) and, above all, **how to check** what they produce, with the same spirit of verification as in this chapter.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 to 4.7 (frequency and combined ratio, a triangle by hand, cohorts at equal age, transition matrix, reconciliation, GLM and rating plan, alert threshold) and exercises 4.1 to 4.12.
