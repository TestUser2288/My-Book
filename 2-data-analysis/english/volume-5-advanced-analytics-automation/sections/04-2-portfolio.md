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

```python hide
pr = d["loans"]
print(len(pr), round(pr["amount"].sum() / 1e6, 1), pr["segment"].value_counts().to_dict(), pr["amount"].median(), pr["origination_date"].min().date(), pr["origination_date"].max().date())
assert round(pr["amount"].sum() / 1e6, 1) == 180.7 and pr["amount"].median() == 9900 and pr["origination_date"].max() <= pd.Timestamp("2025-06-30")
```
<!--output-->
```text
12000 180.7 {'Individual': 9062, 'Professional': 2938} 9900.0 2022-01-01 2025-06-28
```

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

```python hide
O.fig_cohorts(d)
```
<!--output-->
```text
figure: ch04-cohorts.png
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

```python hide
O.fig_transitions(d)
```
<!--output-->
```text
figure: ch04-transitions.png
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

```python hide
O.fig_sectors(d)
```
<!--output-->
```text
figure: ch04-sectors.png
```

![Left, annual default rate per 100 loans by sector in 2024 and in 2025, with a 95% interval. Right, each sector's share of the performing balance and the concentration index.](figures/ch04-sectors.png)

In the table, "before" is 2024 and "after" is 2025. The default rate of **Commerce** goes from **6.0** to **8.8** defaults per year per 100 loans, that of **Restaurants** from **4.3** to **7.7**. Taken separately, each sector has a wide interval (only ten defaults for Restaurants in 2024). When we group them, the comparison becomes clearer: 37 defaults in 2024 and 75 in 2025 for the two sectors together, or **5.5 then 8.5** defaults per year per 100 loans (a factor of 1.5). A test on how the defaults split between the two periods (a binomial test that takes into account the loan-months of each period) gives a **p-value of 0.03**: the rise is probably not due to chance alone. Two cautions. We picked these two sectors **after** looking at the table, which makes the p-value too optimistic (Volume III, chapter 2, multiple comparisons): it is a signal to follow, not a proof. And the loans of 2025 are not the same age as those of 2024; but individuals, whose loans have aged in a comparable way, hardly move (from 4.5 to 4.7), which makes this explanation unlikely. Other sectors also show changes (Industry goes from 4 to 10 defaults), but with **too few defaults** to conclude.

```python hide
from scipy.stats import binomtest
cr = g[g["sector"].isin(["Commerce", "Restaurants"])].groupby("period")[["loan_months", "defaults"]].sum()
pv = binomtest(int(cr.loc["after", "defaults"]), int(cr["defaults"].sum()), cr.loc["after", "loan_months"] / cr["loan_months"].sum()).pvalue
print(cr.to_dict(), round(pv, 3), (12 * cr["defaults"] / cr["loan_months"] * 100).round(2).to_dict())
```
<!--output-->
```text
{'loan_months': {'after': 10651, 'before': 8149}, 'defaults': {'after': 75, 'before': 37}} 0.028 {'after': 8.45, 'before': 5.45}
```

The drift of these two sectors meets a **concentration**: they make up 23% of the performing balance. It is exactly the kind of situation that a monitoring table should bring to the attention of the head of risk: "*Two sectors that weigh almost a quarter of the portfolio see their default rate rise by half; we recommend reviewing new lending in these sectors and revisiting the provisions.*" This sentence **does not claim to know the cause**: the simulator tells us (a shock programmed in 2025: risk multiplied by 1.6 for Commerce and by 1.4 for Restaurants), but in reality the analyst would report the fact, suggest hypotheses (the economy, seasonality, a particular batch of loans), and ask the credit department to check them.

> ✅ **Key takeaways.** (1) In insurance, the **mix** and the **ratio by segment** (with counts and intervals) show where the portfolio loses money; (2) in credit, loans are sorted into **delinquency buckets**, and we follow **nonperforming loans**, the **coverage ratio**, and their **denominators**; (3) **origination cohorts** are compared **at equal age**, never on the raw rate; (4) the **transition matrix** gives default probabilities by bucket and at different horizons; (5) **concentration** (shares, HHI) measures a fragility that becomes a risk when a shock hits it.

> 📒 **Practice.** Workbook, chapter 4: application 4.3 (cohorts at equal age), application 4.4 (transition matrix and probabilities over a horizon), exercises 4.4 to 4.6.
