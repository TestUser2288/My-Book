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

```python hide
v = d["truth"]
unreported = v.loc[~v["reported_by_2025_12_31"], "ultimate_cost"]
print(len(unreported), round(unreported.sum() / 1e3), round(unreported.sum() / O.true_ultimate(d).loc[2025] * 100, 1))
```
<!--output-->
```text
114 414 4.7
```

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

```python hide
O.fig_triangle(d)
```
<!--output-->
```text
figure: ch04-triangle.png
```

![The development triangle of the payments (cumulative, in millions of dollars): each row is an accident year, each column a delay. The lower right part corresponds to future payments, still to be predicted.](figures/ch04-triangle.png)

```python hide
rest = np.cumprod(f[::-1])[::-1]
print(np.round(1 / np.append(rest, 1.0), 3), round(float(rest[0]), 2))
assert round(float(rest[0]), 1) == 3.1 and round(1 / rest[0] * 100) == 32 and round(1 / rest[1] * 100) == 71 and round(1 / rest[2] * 100) == 85
ex_ = d["ex"].groupby("year").size()
assert ex_[2021] == 8987 and ex_[2025] == 23177
```
<!--output-->
```text
[0.32  0.711 0.852 0.937 1.   ] 3.12
```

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

```python hide
O.fig_lr_year_class(d)
```
<!--output-->
```text
figure: ch04-loss-ratio-year-age.png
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

```python hide
cu = d["claims"]["ultimate_cost"]
n1 = int(len(d["claims"]) * 0.01)
print(round(cu.median()), round(cu.max()), int((cu > 100000).sum()), n1, round(cu.nlargest(n1).sum() / cu.sum() * 100, 1))
assert round(cu.median()) == 1962 and round(cu.max()) == 474293 and (cu > 100000).sum() == 31 and n1 == 51
z = d["claims"][d["claims"]["acc_year"] <= 2024].nlargest(1, "ultimate_cost")
print(z[["zone", "ultimate_cost"]].round(0).to_string(index=False))
```
<!--output-->
```text
1962 474293 31 51 28.6
zone  ultimate_cost
   A       311328.0
```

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

```python hide
ci = O.loss_ratio_ci(d, "zone")
ci_capped = O.loss_ratio_ci(d, "zone", cap=50000)
print((ci * 100).round(0).to_string())
print((ci_capped * 100).round(0).to_string())
O.fig_zone_large(d)
rng_, draw_ = np.random.default_rng(45), {}
for z_ in "AD":
    c_ = d["claims"].query("acc_year <= 2024 and zone == @z_")["ultimate_cost"].to_numpy()
    draw_[z_] = rng_.choice(c_, size=(4000, len(c_)), replace=True).sum(axis=1) / d["ex"].query("year <= 2024 and zone == @z_")["earned_premium"].sum()
gap_ = (draw_["A"] - draw_["D"]) * 100
print("A - D:", round(float(gap_.mean())), np.quantile(gap_, [0.05, 0.95]).round(0))
```
<!--output-->
```text
    low   high
A  70.0  102.0
B  50.0   68.0
C  54.0   73.0
D  56.0   80.0
    low  high
A  58.0  73.0
B  46.0  55.0
C  49.0  59.0
D  50.0  63.0
figure: ch04-zone-large-claims.png
A - D: 17 [-3. 37.]
```

![Loss ratio by zone (2021-2024), before and after capping each claim at \$50,000, with the 90% interval obtained by bootstrap.](figures/ch04-zone-large-claims.png)

The raw loss ratio of zone A lies, with 90% confidence, between 70% and 102%; that of zone D, between 56% and 80%. The two intervals **overlap**: with the raw data, we cannot claim that zone A is worse than zone D. (Two overlapping intervals are not enough to prove it; the direct calculation on the difference confirms it: 17 points, with a 90% interval from −3 to +37.) After capping, the interval of zone A (58% to 73%) stays above that of zone B (46% to 55%), but still overlaps those of C and D.

What does the built-in truth say? That there is **nothing special** about zone A: the simulator gives it the same expected loss ratio as zone B, and zones C and D are even slightly more expensive. The whole observed gap, including what remains after capping, comes from chance. That is the danger of naming "the worst" of four zones after looking at the numbers: there is always one, and an interval computed for it alone looks more convincing than it is.

> 🧭 **In practice: three ways to handle large claims.**
> 1. **Cap** each claim at a threshold (for example \$50,000) to compare segments on "ordinary" claims, then **add a loading for large claims**, computed over the whole portfolio (where there are enough of them to be stable).
> 2. **Analyze large claims separately**: how many, of what type, with what trend.
> 3. **Always give a segment's loss ratio with an interval** or, at the very least, with counts (number of claims and number of severe claims).

> ✅ **Key takeaways.** (1) An insurance portfolio is measured by its **frequency** (per policy-year), **average cost**, **loss ratio**, and **combined ratio**; (2) the **latest year is incomplete** (late reporting and late payments): complete it, or refrain from commenting; (3) the **development triangle** and the **chain ladder** method estimate what remains to be paid, assuming a stable pattern, with fragile tail factors; (4) **large claims** make the loss ratios of small segments misleading: cap them, analyze them separately, give an interval.

> 📒 **Practice.** Workbook, chapter 4: application 4.1 (frequency, cost, loss ratio, and combined ratio), application 4.2 (a triangle by hand), exercises 4.1 to 4.3.
