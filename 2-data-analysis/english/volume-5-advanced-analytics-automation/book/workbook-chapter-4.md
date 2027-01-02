# Chapter 4: Risk and Insurance Analytics — exercises and applications

> 🧭 **This workbook chapter** goes with chapter 4 of the book: you **measure** a portfolio, **redo by hand** a development triangle and a transition matrix, **compare cohorts at equal age**, **reconcile** numbers from two sources, **fit** a frequency model, and **choose** an alert threshold given a committee's workload. The workbook stands alone: it reloads its data. The data are **simulated**; the insurer and the bank are **fictional**, and nothing here is a regulatory calculation.

```python
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch04 as O
D = os.environ["DATA"]
d = O.load(D)
by_year = O.annual_summary(d)
print("policies:", len(d["policies"]), "| claims:", len(d["claims"]),
      "| loans:", len(d["loans"]), "| tracking rows:", len(d["tracking"]))
print("2025 reported loss ratio:", O.pct(by_year.loc[2025, "reported_lr"], 1),
      "| assumed expenses:", O.pct(O.EXPENSES, 0))
```
<!--output-->
```text
policies: 30000 | claims: 5113 | loans: 12000 | tracking rows: 229747
2025 reported loss ratio: 82.4% | assumed expenses: 28%
```

## Applications

### Application 4.1 — Frequency, cost, and combined ratio by sales channel (section 4.1)

**Goal.** Redo the book's analysis by segment on two variables that the book did not use: the **use** of the vehicle and the sales **channel** (Agency, Broker, Web).

**Step 1: add the columns.** The exposure and claims tables do not carry the channel or the use yet; we add them from the policies table.

```python
pol = d["policies"][["policy_id", "use", "channel"]]
dd = dict(d)                                   # a copy: d is not modified
dd["ex"] = d["ex"].merge(pol, on="policy_id")
dd["claims"] = d["claims"].drop(columns=["use"]).merge(pol, on="policy_id")
print(len(dd["ex"]), len(dd["claims"]))
```
<!--output-->
```text
84875 5113
```

**Step 2: the table by segment.** For each category, we look at the exposure, the frequency, the average cost, the loss ratio (true ultimate cost over earned premium, 2021-2024), and the combined ratio.

```python
for col in ["use", "channel"]:
    t = O.loss_ratio_table(dd, col)
    cols = ["exposure", "count", "frequency", "avg_cost", "loss_ratio", "combined"]
    print(t[cols].round(3).to_string(), "\n")
```
<!--output-->
```text
               exposure  count  frequency  avg_cost  loss_ratio  combined
use                                                                      
Personal      44048.004   3049      0.069  4566.883       0.685     0.965
Professional   6085.823    493      0.081  4251.604       0.620     0.900 

          exposure  count  frequency  avg_cost  loss_ratio  combined
channel                                                             
Agency   22442.038   1582      0.070  4292.984       0.635     0.915
Broker   15201.394   1075      0.071  4770.971       0.712     0.992
Web      12490.395    885      0.071  4632.964       0.703     0.983 
```

**Step 3: read.** The frequency is almost the same in every channel (7.0% to 7.1%), but the average cost and the loss ratio differ: **Agency** policies have a loss ratio of **63.5%** (combined ratio of 91.5%), **Broker** policies **71.2%** (99.2%), and **Web** policies **70.3%** (98.3%). Policies for **professional** use have a lower loss ratio (62.0%) than those for personal use (68.5%).

**Your turn.** Write, in three sentences, what you would tell the head of risk **and** what you would refuse to claim. Think about the count in each row, about large claims (section 4.1.6), and about the fact that the 28% expenses are **uniform** by assumption (a policy sold by a broker actually costs a commission).

### Application 4.2 — A development triangle by hand, then in hindsight (section 4.1)

**Goal.** Redo the chain ladder method by hand on a small triangle, then **test it in a real situation**: redo the estimate with the data as they were at the end of 2023.

**Step 1: a small triangle.** Four accident years, four delays, cumulative payments in thousands of dollars.

```python
tri = pd.DataFrame([[100, 150, 175, 180], [110, 170, 200, np.nan],
                    [130, 190, np.nan, np.nan], [150, np.nan, np.nan, np.nan]],
                   index=["A", "B", "C", "D"], columns=[0, 1, 2, 3], dtype=float)
f_, res = O.chain_ladder(tri)
print("factors:", np.round(f_, 4))
print(res.round(1).to_string())
print("total reserve:", round(res["to_pay"].sum(), 1))
```
<!--output-->
```text
factors: [1.5    1.1719 1.0286]
    paid  delay  factor  ultimate  to_pay
A  180.0      3     1.0     180.0     0.0
B  200.0      2     1.0     205.7     5.7
C  190.0      1     1.2     229.0    39.0
D  150.0      0     1.8     271.2   121.2
total reserve: 165.9
```

**Step 2: check by hand.** The factor from delay 0 to delay 1 is (150 + 170 + 190) ÷ (100 + 110 + 130) = 510 ÷ 340 = **1.5**. The one from delay 1 to delay 2 is (175 + 200) ÷ (150 + 170) = **1.172**, and the one from delay 2 to delay 3 is 180 ÷ 175 = **1.029**. The ultimate of D is 150 × 1.5 × 1.172 × 1.029 = **271.2**: so 121.2 remains to be paid for D, and **165.9** in total.

**Step 3: going back in time.** We put ourselves in the position of the analyst at the **end of 2023**: from the real triangle, we keep only the payments made up to 2023, for the first three accident years and the first three delays, and we compare the estimated ultimate with the truth.

```python
inc, cum = O.triangle(d)
pay_year = np.array(cum.index)[:, None] + np.array(cum.columns)[None, :]
cum23 = cum.where(pay_year <= 2023).loc[[2021, 2022, 2023], [0, 1, 2]]
f23, r23 = O.chain_ladder(cum23)
true23 = O.true_ultimate(d).loc[[2021, 2022, 2023]]
print("factors at the end of 2023:", np.round(f23, 3))
print(pd.DataFrame({"estimated_ultimate": r23["ultimate"].round(0), "true_ultimate": true23.round(0),
                    "gap_%": ((r23["ultimate"] / true23 - 1) * 100).round(1)}).to_string())
```
<!--output-->
```text
factors at the end of 2023: [2.263 1.231]
          estimated_ultimate  true_ultimate  gap_%
acc_year                                          
2021               1254779.0      1489094.0  -15.7
2022               3090926.0      3333803.0   -7.3
2023               4432960.0      4674311.0   -5.2
```

**Your turn.** With only three delays, the "tail" (the payments after delay 2) is ignored: **the estimate is too low**: by 16% for 2021 (the oldest year, whose last payments are ignored), by 7% for 2022, and by 5% for 2023. What tail factor (above 1, applied to all the ultimates) would be needed to bring the 2022 ultimate to the truth? Why can't it be computed from this triangle in real life?

### Application 4.3 — Cohorts at equal age, by segment (section 4.2)

**Goal.** Apply the method of cohorts at equal age no longer to vintages but to **segments**: loans to individuals and loans to professionals.

```python
cs = O.cohort_curves(d, by="segment")
print((cs.loc[[6, 12, 18, 24]] * 100).round(1).to_string())
```
<!--output-->
```text
segment     Individual  Professional
age_months                          
6                  1.7           2.2
12                 5.2           6.0
18                 8.4           9.7
24                 9.7          11.8
```

```python
s = O.enriched_tracking(d)
counts = s[s["age_months"] == 12].groupby("segment").size()
print(counts.to_dict(), "loans observed at 12 months")
```
<!--output-->
```text
{'Individual': 6368, 'Professional': 2058} loans observed at 12 months
```

**Reading the result.** At 12 months, cumulative default is **5.2%** for individuals and **6.0%** for professionals; at 24 months, **9.7%** and **11.8%**. The difference is visible, but **moderate**: with the counts observed (6,368 individuals and 2,058 professionals observed at 12 months), the interval around each curve is wide. **Your turn**: before recommending tighter lending conditions for professionals, what would you compute to say whether the gap is significant?

### Application 4.4 — Transition matrix and probabilities over a horizon, by segment (section 4.2)

**Goal.** Compute the transition matrix separately for individuals and for professionals, then the probability of default at 3 and at 6 months by starting bucket.

```python
for seg in ["Individual", "Professional"]:
    n_, p_ = O.transition_matrix(d, "segment", seg)
    print(seg, "- count in the 30-59 row:", int(n_.loc["30-59"].sum()))
    print((O.default_probability(n_, (3, 6)) * 100).round(1).to_string())
```
<!--output-->
```text
Individual - count in the 30-59 row: 1153
           3      6
0        0.4    1.5
1-29     3.4    4.6
30-59   42.9   43.5
60-89  100.0  100.0
Professional - count in the 30-59 row: 377
           3      6
0        0.8    2.2
1-29     2.7    4.1
30-59   35.1   36.0
60-89  100.0  100.0
```

**Reading the result.** For a loan 30 to 59 days past due, the probability of being in default within 6 months is **43.5%** for an individual and **36.0%** for a professional: professionals who are past due **recover a little more often**, whereas their current loans default more often (2.2% against 1.5% at 6 months). **Your turn**: does a bank that sets its provisions from a single matrix for both segments go wrong on one side or on both? Compute the difference in provisions for \$1 million of loans 30 to 59 days past due in each segment, with a loss rate of 45% (fictional assumption).

### Application 4.5 — Reconciliation and a silent join (section 4.3)

**Goal.** Reproduce a join error, **detect** it with a check on row counts and totals, **correct** it, then carry out a second reconciliation between two sources.

```python
ex = d["ex"][["policy_id", "year", "earned_premium"]]
x = ex.merge(d["claims"][["policy_id", "acc_year"]], how="left",
             left_on=["policy_id", "year"], right_on=["policy_id", "acc_year"])
print("before:", len(ex), round(ex["earned_premium"].sum()),
      "| after:", len(x), round(x["earned_premium"].sum()))
```
<!--output-->
```text
before: 84875 34239469 | after: 85216 34555810
```

```python
nb = d["claims"].groupby(["policy_id", "acc_year"]).size().rename("n_claims").reset_index()
nb = nb.rename(columns={"acc_year": "year"})
y = ex.merge(nb, on=["policy_id", "year"], how="left").fillna({"n_claims": 0})
same = round(y["earned_premium"].sum()) == round(ex["earned_premium"].sum())
print("corrected:", len(y), round(y["earned_premium"].sum()), "| equal to the original:", same)
```
<!--output-->
```text
corrected: 84875 34239469 | equal to the original: True
```

**A second reconciliation: the payments.** The amount paid per claim (`claims.csv`) and the list of payments (`payments.csv`) describe the same thing.

```python
a, b = d["claims"]["paid_amount"].sum(), d["pay"]["amount"].sum()
print(round(a, 2), round(b, 2), "| gap:", round(a - b, 2))
still_open = d["claims"][d["claims"]["status"] == "Open"]
print("open claims:", len(still_open),
      "| remaining reserves ($ million):", round(still_open["case_reserve"].sum() / 1e6, 2))
```
<!--output-->
```text
15925640.24 15925640.24 | gap: 0.0
open claims: 848 | remaining reserves ($ million): 8.98
```

**Reading the result.** The naive join goes from 84,875 to 85,216 rows and adds more than \$0.3 million of premium (+0.9%). Once corrected, it gives back exactly the original total. The two sources of payments agree **to the cent**; the 848 open files still carry **\$8.98 million** of reserves, that is, the part "to be paid" that is known case by case (excluding IBNR). **Your turn**: why would a check "number of rows before = number of rows after" have been enough here, when it would be **wrong** if we were joining a detail table on purpose?

### Application 4.6 — A frequency GLM and reading a rating plan (section 4.4)

**Goal.** Fit a frequency model **without** the bonus-malus (or the power, or the use), see what changes for age, then compare it with the rating plan.

```python
import statsmodels.api as sm, statsmodels.formula.api as smf
base = O.policy_years(d)
f_without = "n_claims ~ C(age_class, Treatment('40-59')) + C(zone, Treatment('A'))"
f_with = f_without + " + C(power) + C(use, Treatment('Personal')) + np.log(bonus_malus)"
fam = sm.families.Poisson()
m_without = smf.glm(f_without, data=base, family=fam, offset=np.log(base["exposure"])).fit()
m_with = smf.glm(f_with, data=base, family=fam, offset=np.log(base["exposure"])).fit()
r1 = O.relativities(m_without, "age_class", "40-59")["ratio"]
r2 = O.relativities(m_with, "age_class", "40-59")["ratio"]
print(pd.DataFrame({"age and zone only": r1, "full model": r2, "rating plan": [1.25, 1.19, 2.0, 1.0]},
                   index=r1.index).round(2).to_string())
```
<!--output-->
```text
       age and zone only  full model  rating plan
25-39               1.38        1.20         1.25
60+                 1.16        1.16         1.19
< 25                4.34        2.84         2.00
40-59               1.00        1.00         1.00
```

**Reading the result.** Without the other variables, drivers under 25 appear to have **4.3 times** the frequency of the 40-59 band; with all the variables, the ratio falls to **2.8 times**. The gap has an explanation: **young drivers have a higher bonus-malus coefficient** (less experience), and the model without the bonus-malus attributes to age what belongs to the bonus-malus. The rating plan applies an age coefficient of **2.0**: too low compared with 2.8, **at equal bonus-malus** (the bonus-malus is charged separately: the comparison is about the effect of age alone). **Your turn**: can the direction of causality be read in these coefficients? (No: they are associations, for the same observed characteristics.)

### Application 4.7 — Which alert threshold for which committee? (section 4.5)

**Goal.** Choose the number of files reviewed each month by comparing the **cost of the review** with the **benefit of the defaults avoided**, based on the measured precision.

**Assumptions (fictional).** A review costs \$120 of committee time; a preventive action avoids the default in 30% of the cases in which the loan **was going to** default, and a default avoided saves \$4,000 (average loss). These numbers are **made up for the exercise**: a real bank measures them.

```python
m, tr, te, coef = O.alert_model(d)
ks = [25, 50, 75, 100, 150, 200, 300, 400]
ev = O.evaluate_topk(te, ks)
ev["net_value"] = ev.index * (ev["precision"] * 0.30 * 4000 - 120)
print(ev.round(2).to_string())
print("best k:", int(ev["net_value"].idxmax()), "| monthly net value:", round(ev["net_value"].max()))
```
<!--output-->
```text
     precision  recall  net_value
k                                
25        1.00    0.16   27000.00
50        1.00    0.31   53933.33
75        0.97    0.46   78733.33
100       0.88    0.54   94066.67
150       0.67    0.61  102066.67
200       0.52    0.64  101600.00
300       0.36    0.67   95133.33
400       0.28    0.69   87466.67
best k: 150 | monthly net value: 102067
```

**Reading the result.** The net value increases as long as **the extra file reviewed brings in more than it costs**, that is, as long as its probability of default exceeds 120 ÷ (0.30 × 4,000) = **10%**. Between 150 and 200 files, the marginal precision (about 9%) falls below this threshold and the net value stops growing: the maximum is reached at around **150 files a month**. One reservation about the amount: a loan that stays on the list for several months is counted each time, as if the same default could be avoided more than once; the net value is therefore an **upper bound**, and what matters is the comparison between the values of *k*. **Your turn**: redo the calculation with a review cost of \$300, then \$60; comment on how sensitive the result is to assumptions that the bank knows only approximately.

## Exercises

### Exercise 4.1 ⭐ — Exposure and frequency (section 4.1.1)

An insurer has 400 policies covered all year, 100 covered for three months, and 50 covered for nine months. It records 42 claims for a total cost of \$168,000. Compute the exposure, the frequency, the average cost, and the pure premium; give the loss ratio if the average premium per policy-year is \$400. Then compare the frequency with the one you would get by dividing by the number of policies.

### Exercise 4.2 ⭐⭐ — Answering the head of risk (section 4.1.5)

The head of risk asks you, in one minute, whether 2025 is a good year. You have three estimates of the ultimate loss ratio for 2025: 77.3% (chain ladder), 82.4% (case files), and 83.0% (truth, which you do not know). Write the answer in five lines (answer, numbers, uncertainty, limitation, follow-up), without using the truth.

### Exercise 4.3 ⭐⭐ — Choosing a cap (section 4.1.6)

Compute the loss ratio of the four zones with a cap of \$20,000, \$50,000, and \$100,000 per claim. For each cap, say which zone looks the worst and by how much it exceeds the average of the other three. What do you say about the stability of the ranking?

### Exercise 4.4 ⭐ — Raw rate against equal age (section 4.2.3)

Vintage X has 2,000 loans tracked for 24 months; 160 are in default, 40 of them within the first 6 months. Vintage Y has 2,000 loans tracked for 6 months; 36 are in default. (a) Compute the raw rate of each vintage. (b) Compute the 6-month rate of vintage X. (c) Which one is riskier?

### Exercise 4.5 ⭐⭐ — Transition matrix by hand (section 4.2.4)

Over one month, we observed: among 1,000 current loans, 950 stay current, 40 move to "1-29 days", and 10 leave (repaid); among 100 loans at "1-29 days", 70 become current again, 20 stay there, and 10 move to "30-59 days". We assume that a loan at "30-59 days" goes into default with a probability of 0.5 the next month and becomes current again otherwise. Write the matrix (states: current, 1-29, 30-59, default, exit; the last two are absorbing) and compute the probability that a current loan is in default in two, three, then four months.

### Exercise 4.6 ⭐⭐ — Concentration (section 4.2.5)

Three portfolios have shares of 50%, 30%, 20%; 25%, 25%, 25%, 25%; 70%, 10%, 10%, 10%. Compute their HHI and rank them. From what share would the Commerce sector of our loan portfolio (keeping the proportions of the other sectors) push the HHI above 0.35?

### Exercise 4.7 ⭐⭐ — Writing a reconciliation check (section 4.3.3)

Here are the monthly premiums (in thousands of dollars) of the management system and of accounting from January to June:

| | Jan. | Feb. | Mar. | Apr. | May | June |
|---|---|---|---|---|---|---|
| Management | 612 | 640 | 655 | 701 | 690 | 722 |
| Accounting | 612 | 640 | 648 | 701 | 689.5 | 722 |

Write a function that returns, for each month, the gap, the relative gap, and a verdict ("within tolerance" or "to explain", with a tolerance of 0.2%), then a sentence that sums up the half-year.

### Exercise 4.8 ⭐⭐⭐ — Critiquing a paragraph of a report (sections 4.1.3, 4.1.6, 4.3)

Here is a paragraph written by a beginner analyst:

> "*Claims in 2025 are down 28% in the fourth quarter, which shows that our prevention measures work. Zone A is the worst (loss ratio of 85%): its rates must be raised by 30%. The coverage ratio is 67.35%, very good. The premium figure is \$8,846,669.*"

Find **at least six flaws** (incomplete period, cause asserted, loss ratio without an interval or a word on large claims, coverage ratio without a definition, excessive precision, number without a source or a reconciliation…) and rewrite the paragraph.

### Exercise 4.9 ⭐⭐ — Breaking down a loss ratio gap (section 4.4.1)

Compare zones D and A (2021-2024): compute the ratios of frequency, average cost, average premium, and loss ratio. Explain why zone D, with a frequency almost twice as high, has a **lower** loss ratio than zone A.

### Exercise 4.10 ⭐⭐⭐ — Sensitivity of the rate increase to expenses (section 4.4.4)

The average rate increase needed to bring the 2025 combined ratio back to 100% is loss ratio ÷ (1 − expenses) − 1. Compute it for expenses of 25%, 28%, and 31%, with the 2025 chain ladder loss ratio (77.3%), then with the 2024 one (72.4%). What do you conclude about the reliability of a "+7%" recommendation?

### Exercise 4.11 ⭐⭐⭐ — Changing the alert's horizon (section 4.5.4)

Fit the alert model with a horizon of **3 months** instead of 6. Compare, for 100 files a month, the precision, the recall, and the median lead time. Why does the recall go up while the precision goes down?

### Exercise 4.12 ⭐⭐⭐ — Checks and justification (section 4.6.3)

Write a function `check_report(ra, rb, ra_prev)` that returns a table of checks: arithmetic (A04), completeness (no empty line), change in A05 of more than 5 points compared with the previous report. Test it by **injecting errors** (empty line, inflated loss ratio) and write the justification of the 2023 → 2024 change in four parts (fact, established cause, likely cause, follow-up).

## Solutions

### Solution 4.1

The exposure is 400 + 100 × 0.25 + 50 × 0.75 = 400 + 25 + 37.5 = **462.5 policy-years**. The frequency is 42 ÷ 462.5 = **9.08%** per policy-year (and not 42 ÷ 550 = 7.6%). The average cost is 168,000 ÷ 42 = **\$4,000**, the pure premium 168,000 ÷ 462.5 = **\$363** (or 0.0908 × 4,000), and the loss ratio 363 ÷ 400 = **90.8%**.

```python
expo = 400 + 100 * 0.25 + 50 * 0.75
print(expo, round(42 / expo * 100, 2), 168000 / 42, round(168000 / expo, 1),
      round(168000 / expo / 400 * 100, 1), round(42 / 550 * 100, 1))
```
<!--output-->
```text
462.5 9.08 4000.0 363.2 90.8 7.6
```

### Solution 4.2

> **Answer**: no, 2025 is not a good year. **Numbers**: even once we complete what is not known yet, the loss ratio is 77% to 82% depending on the method, above the break-even threshold of 72%; with expenses of 28%, the combined ratio is above 100% (105% to 110%). **Uncertainty**: the two estimates differ by 5 points, because the chain ladder sees only \$2.6 million of payments out of the \$8 million expected. **Limitation**: our chain ladder is simple, and some late reports are still missing, which can only be estimated. **Follow-up**: track the loss ratio every quarter and break the gap down by type of claim and by segment.

### Solution 4.3

```python
for cap in [20000, 50000, 100000]:
    lr = O.loss_ratio_by_segment(d, "zone", cap=cap) * 100
    others = lr.drop(lr.idxmax()).mean()
    print(cap, lr.round(1).to_dict(), "| worst:", lr.idxmax(),
          "| gap to the average of the others:", round(lr.max() - others, 1), "points")
```
<!--output-->
```text
20000 {'A': 52.0, 'B': 43.8, 'C': 46.7, 'D': 46.0} | worst: A | gap to the average of the others: 6.5 points
50000 {'A': 65.2, 'B': 50.4, 'C': 54.0, 'D': 56.0} | worst: A | gap to the average of the others: 11.8 points
100000 {'A': 75.6, 'B': 55.4, 'C': 58.7, 'D': 63.4} | worst: A | gap to the average of the others: 16.4 points
```

Zone A remains "the worst" whatever the cap, but **the gap shrinks** as the cap goes down (from 16.4 points with \$100,000 to 6.5 points with \$20,000; the loss ratio of A goes from 85% raw to 52%): part of the difference comes from **a few large claims**. The ranking of the other three zones is **unstable**: C and D swap places when the cap falls to \$20,000, and the gaps between B, C, and D are only a few points. We conclude that there may be a zone A effect, but that an interval is needed (section 4.1.6) before recommending a rate increase. (The built-in truth proves caution right: there is nothing special about zone A, its gap comes from chance.)

### Solution 4.4

(a) Raw rate: X, 160 ÷ 2,000 = **8.0%**; Y, 36 ÷ 2,000 = **1.8%**. (b) At 6 months, X: 40 ÷ 2,000 = **2.0%**. (c) At equal age (6 months), X is at 2.0% and Y at 1.8%: **almost identical**; the raw gap (8.0% against 1.8%) comes only from the length of observation. It would be unwise to say that Y is four times better.

### Solution 4.5

The matrix (rows: current, 1-29, 30-59, default, exit) is:

| from \\ to | current | 1-29 | 30-59 | default | exit |
|---|---|---|---|---|---|
| current | 0.95 | 0.04 | 0 | 0 | 0.01 |
| 1-29 | 0.70 | 0.20 | 0.10 | 0 | 0 |
| 30-59 | 0.50 | 0 | 0 | 0.50 | 0 |
| default | 0 | 0 | 0 | 1 | 0 |
| exit | 0 | 0 | 0 | 0 | 1 |

To be in default, a current loan must go through "1-29", then "30-59", then "default": it takes **at least three months**. At two months, the probability is therefore **zero**; at three months, it is 0.04 × 0.10 × 0.5 = **0.2%**; at four months, the probability rises to **0.43%**, because longer paths are added (one more month current, or one more month slightly past due).

```python
P = np.array([[0.95, 0.04, 0.00, 0.00, 0.01],
              [0.70, 0.20, 0.10, 0.00, 0.00],
              [0.50, 0.00, 0.00, 0.50, 0.00],
              [0.00, 0.00, 0.00, 1.00, 0.00],
              [0.00, 0.00, 0.00, 0.00, 1.00]])
print([round(float(np.linalg.matrix_power(P, h)[0, 3]) * 100, 3) for h in (1, 2, 3, 4)])
```
<!--output-->
```text
[0.0, 0.0, 0.2, 0.43]
```

### Solution 4.6

The HHI of the first portfolio is 0.25 + 0.09 + 0.04 = **0.38**; that of the second, 4 × 0.0625 = **0.25**; that of the third, 0.49 + 3 × 0.01 = **0.52**. In increasing order of concentration: second, first, third. For our loan portfolio, we vary the share *x* of Commerce while keeping the relative proportions of the other sectors.

```python
conc = O.concentration(d, "2025-06-01")
others = conc.drop("Commerce") / conc.drop("Commerce").sum()
grid = np.linspace(0.16, 0.90, 741)
hh = np.array([O.hhi(np.append(others.to_numpy() * (1 - x), x)) for x in grid])
for x in [0.163, 0.30, 0.50, 0.60]:
    print(x, round(O.hhi(np.append(others.to_numpy() * (1 - x), x)), 3))
print("HHI >= 0.35 from a Commerce share of", round(float(grid[np.argmax(hh >= 0.35)]), 2))
```
<!--output-->
```text
0.163 0.298
0.3 0.28
0.5 0.347
0.6 0.422
HHI >= 0.35 from a Commerce share of 0.51
```

With 16.3% in Commerce, the HHI is 0.30. It first **goes down** (minimum of 0.28 at around 30%), because Commerce gets closer to the size of the other sectors, then **goes back up**: it exceeds 0.35 from a share of about **51%** of the balance in a single sector. Concentration is therefore not a worry as long as this sector stays far from half of the portfolio, but the HHI says **nothing** about the health of the sector itself (section 4.2.6).

### Solution 4.7

```python
mgmt = np.array([612, 640, 655, 701, 690, 722.0])
acct = np.array([612, 640, 648, 701, 689.5, 722.0])

def reconcile(g, c, tol=0.002):
    t = pd.DataFrame({"management": g, "accounting": c}, index=["Jan", "Feb", "Mar", "Apr", "May", "Jun"])
    t["gap"] = t["management"] - t["accounting"]
    t["rel_gap"] = t["gap"] / t["accounting"]
    t["verdict"] = np.where(t["rel_gap"].abs() <= tol, "within tolerance", "to explain")
    return t

r = reconcile(mgmt, acct)
ok = r["verdict"] == "within tolerance"
print(r.assign(rel_gap=(r["rel_gap"] * 100).round(2)).to_string())
print(f"{ok.sum()} months out of 6 within tolerance; to explain: {', '.join(r.index[~ok])}")
```
<!--output-->
```text
     management  accounting  gap  rel_gap           verdict
Jan       612.0       612.0  0.0     0.00  within tolerance
Feb       640.0       640.0  0.0     0.00  within tolerance
Mar       655.0       648.0  7.0     1.08        to explain
Apr       701.0       701.0  0.0     0.00  within tolerance
May       690.0       689.5  0.5     0.07  within tolerance
Jun       722.0       722.0  0.0     0.00  within tolerance
5 months out of 6 within tolerance; to explain: Mar
```

Four months agree exactly, **May** is within tolerance with a gap of 0.07% (below 0.2%), and **March** has to be explained: a gap of \$7,000 (1.08%). The sentence for the half-year: "*Five months out of six agree with accounting; March shows a gap of \$7,000 (1.1%) to be justified before publication.*"

### Solution 4.8

**Flaws.** (1) The 28% drop in the fourth quarter compares an **incomplete** quarter (late reporting) with a complete one. (2) "Our prevention measures work" is a **cause asserted without proof**. (3) Zone A's loss ratio of 85% is given **without a count, without an interval**, and without saying that it is dominated by a very large claim. (4) The "+30%" recommendation follows from this fragile number and says nothing about the **market's reaction**. (5) The coverage ratio has no **definition**, no **date**, and no mention of the **provisioning assumptions**, and the verdict "very good" has no reference. (6) Precision to two decimals (67.35%) is **excessive** for an estimate. (7) The premium figure has no **definition** (earned? written?), no **period**, and no **reconciliation**.

> *The number of claims reported for the fourth quarter of 2025 (339) is lower than that of the third (468), but this drop mainly reflects the reporting delay (21% of claims are reported more than 30 days later); it says nothing about prevention. The 2021-2024 loss ratio of zone A is the highest (85%), but it rests on a small number of large files: capped at \$50,000 per claim, it is 65% (90% interval from 58% to 73%). We do not recommend an increase before studying the large claims. On June 30, 2025, the coverage ratio (provisions ÷ nonperforming loans, with example provision rates) is about 67%. The 2024 earned premium of the management system is \$8.85 million and agrees with accounting to within 0.9%, a gap explained by six adjustments made in January 2025.*

### Solution 4.9

```python
t = O.loss_ratio_table(d, "zone")
t["avg_premium"] = t["premiums"] / t["exposure"]
a, z = t.loc["A"], t.loc["D"]
pairs = [("frequency", "frequency"), ("average cost", "avg_cost"), ("premium", "avg_premium"), ("loss ratio", "loss_ratio")]
print({k: round(float(z[c] / a[c]), 2) for k, c in pairs})
```
<!--output-->
```text
{'frequency': 1.83, 'average cost': 0.85, 'premium': 1.96, 'loss ratio': 0.8}
```

Zone D has **1.83 times** the frequency of zone A, but a **lower** average cost (×0.85) and an average premium **1.96 times** as high: its loss ratio is therefore **0.80 times** that of A. Two reasons: the rating plan follows the frequency well (the zone D coefficient is that of the actual risk), and zone A's average cost is **pulled up** by a few large files (section 4.1.6). Comparing raw loss ratios points to the wrong zone; the breakdown shows it.

### Solution 4.10

```python
for lr_ in (0.773, 0.724):
    needed = {int(e * 100): round((lr_ / (1 - e) - 1) * 100, 1) for e in (0.25, 0.28, 0.31)}
    print("loss ratio", lr_, needed)
print("with the true 2025 loss ratio (83.0%) and 28% expenses:", round((0.830 / 0.72 - 1) * 100, 1))
```
<!--output-->
```text
loss ratio 0.773 {25: 3.1, 28: 7.4, 31: 12.0}
loss ratio 0.724 {25: -3.5, 28: 0.6, 31: 4.9}
with the true 2025 loss ratio (83.0%) and 28% expenses: 15.3
```

With the 2025 loss ratio (77.3%), the increase needed goes from **3.1%** (expenses of 25%) to **12.0%** (expenses of 31%), and it is **7.4%** at 28%. With the 2024 loss ratio, it goes from −3.5% to +4.9%. With the true 2025 loss ratio (which we do not know), it would be **15.3%**. The "+7%" recommendation therefore depends on three choices (which loss ratio, how it is estimated, what expense assumption): present a **range** (from 3% to 15%) and explain what drives it, not a single number.

### Solution 4.11

```python
m3, tr3, te3, c3 = O.alert_model(d, horizon=3)
e3, e6 = O.evaluate_topk(te3, (100,)), O.evaluate_topk(te, (100,))
print("positive cases:", O.pct(te3["y"].mean(), 1), "against", O.pct(te["y"].mean(), 1))
print("3-month horizon:", (e3 * 100).round(0).to_dict("records")[0],
      "| 6-month horizon:", (e6 * 100).round(0).to_dict("records")[0])
print("median lead time:", O.lead_time(te3).median(), "months against", O.lead_time(te).median())
```
<!--output-->
```text
positive cases: 1.2% against 2.4%
3-month horizon: {'precision': 60.0, 'recall': 71.0} | 6-month horizon: {'precision': 88.0, 'recall': 54.0}
median lead time: 3.0 months against 4.0
```

With a 3-month horizon, the precision at 100 files falls to **60%** (against 88%) and the recall rises to **71%** (against 54%). The target is **rarer** (1.2% of the rows against 2.4%): there are half as many positive cases, so 100 files are enough to catch a larger share of them (higher recall), but the committee also reviews files that will default **later** (which now count as errors), hence a lower precision. The median lead time is naturally shorter (3 months at most). **The choice of horizon is a management choice**: the shorter it is, the better the alert catches what is imminent, and the less time it leaves to act.

### Solution 4.12

```python
def check_report(ra, rb, ra_prev):
    v = ra["value"]
    return pd.Series({
        "A04 = A01 - A02 - A03": bool(abs(v["A04"] - (v["A01"] - v["A02"] - v["A03"])) < 1),
        "no empty line": bool(ra["value"].notna().all() and rb["value"].notna().all()),
        "change in A05 <= 5 points": bool(abs(v["A05"] - ra_prev.loc["A05", "value"]) * 100 <= 5)})

ra, rb, ra0 = O.insurer_report(d, 2024), O.bank_report(d), O.insurer_report(d, 2023)
print("real report against 2023 :", check_report(ra, rb, ra0).to_dict())
print("report against itself    :", check_report(ra, rb, ra).to_dict())
empty = ra.copy(); empty.loc["A02", "value"] = np.nan
inflated = ra.copy(); inflated.loc["A05", "value"] *= 1.2
print("empty line               :", check_report(empty, rb, ra).to_dict())
print("inflated loss ratio      :", check_report(inflated, rb, ra).to_dict())
```
<!--output-->
```text
real report against 2023 : {'A04 = A01 - A02 - A03': True, 'no empty line': True, 'change in A05 <= 5 points': False}
report against itself    : {'A04 = A01 - A02 - A03': True, 'no empty line': True, 'change in A05 <= 5 points': True}
empty line               : {'A04 = A01 - A02 - A03': False, 'no empty line': False, 'change in A05 <= 5 points': True}
inflated loss ratio      : {'A04 = A01 - A02 - A03': True, 'no empty line': True, 'change in A05 <= 5 points': False}
```

On the real report compared with 2023, two checks pass and **the change in A05 fails** (+7.2 points): this is the expected behavior, since a comment is needed. Compared with **itself**, the report passes all the checks, which gives a clean baseline for the error injection. With an **empty line**, "no empty line" and "A04" fail; with a **loss ratio inflated by 20%**, "change" fails (+14.5 points). The checks **work**. The justification: *fact*: the ultimate loss ratio goes from 65.3% to 72.4% (+7.2 points); *established cause*: the rise comes from the estimated average cost (\$4,305 to \$4,976, +15.6%), with a stable frequency (7.2% then 7.0%) and an average premium up by 2.1%; *likely cause*: mostly large claims (22 files above \$50,000, against 12 in 2023), and cost inflation above the yearly rate increase (to be confirmed with the claims department); *follow-up*: break the gap down by type of claim and by segment before the next committee.
