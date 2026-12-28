# Chapter 1: Credit Risk and Scoring

> "To lend is to bet on a person's future with someone else's money. The score is the way we write down that bet."

The previous volumes taught you how to **build and validate** predictive models. This volume puts them to work in a particular trade: **measuring risks that are paid for in dollars**, by a bank that lends and by a mutual insurer that insures. The first of these risks is the oldest and the best formalized: the risk that a borrower **does not repay**. This is **credit risk**.

Every day, a lender decides on hundreds or thousands of applications: accept or decline, at what rate, with what limit. It cannot examine them one by one; it needs a **rule** that turns the information in an application into a number, the **score**, and a rule that turns that number into a decision. This rule must be **effective** (it separates good payers from bad ones), **stable** (it does not collapse when the customers change), **explainable** (we can tell a customer why they were declined, and the regulator why the model is sound) and **calibrated** (when it announces 3% defaults, about 3% of the loans default). The first three sections of the chapter follow this thread: we **build a scorecard** (1.1), we **compare it with more flexible models** (1.2), then we **measure what it is worth** with the indicators of the trade (1.3): the Gini, the KS and the ROC curve. Three optional sections extend the work toward what accounting and regulation require: **WOE and IV** to bin features properly (1.4), the **expected credit losses** of the IFRS 9 standard with their three components PD, LGD and EAD (1.5), and the **migration matrices** of ratings (1.6).

> 🧭 **What this chapter assumes.** Logistic regression (Volume II, section 2.2), validation and metrics (Volume III, chapters 1 and 5, in particular 5.1 and 5.2 for the AUC and calibration) and the notion of drift (Volume IV, section 4.7). We recall the essentials when they are needed.

## The path of this chapter

| Section | Question | Central idea |
|---|---|---|
| 1.1 | How is a scorecard built? | Frame, bin, estimate on the WOEs, convert into points |
| 1.2 | Is a scorecard as good as a more flexible model? | On these data, almost: the shape of the effects matters more than the algorithm |
| 1.3 | How do we measure a score? | Gini, KS, calibration, stability, uncertainty |
| ➕ 1.4 | How do we bin features without going wrong? | WOE, IV, monotonic merging, pitfalls |
| ➕ 1.5 | How much will the portfolio lose? | PD × LGD × EAD, IFRS 9 stages, scenarios |
| ➕ 1.6 | How do ratings evolve? | Transition matrices, the cycle, PD over several years |

## The data of this chapter

> 📦 **Simulated data.** All the files in this chapter are **simulated** (fixed seeds, generator `build/risk_data5.py`), except for a detour through a **real** dataset in section 1.3 (credit card customers, UCI source, CC0 license, Yeh and Lien, 2009). The bank is fictional. Because the data are simulated, we know the **programmed truth** and reveal it when it sheds light on a study: in real life, nobody gives it to you.

- `consumer_loans.csv`: **40,000 consumer loans**, described **at origination**, with the outcome observed twelve months later (`default_12m`, about 6%).
- `recoveries.csv`: 6,000 loans **in default**, with the loss actually suffered (section 1.5).
- `revolving_defaults.csv`: 8,000 revolving credit lines in default (section 1.5).
- `ifrs9_portfolio.csv`: 20,000 outstanding loans, with their probability of default at origination and today (section 1.5).
- `macro_default_rates.csv`: 80 quarters of economic conditions and portfolio default rates (sections 1.3 and 1.5).
- `ratings_panel.csv`: 5,000 borrowers rated every year for ten years (section 1.6).

```python hide
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import style
from style import BLUE, ORANGE, AQUA, VIOLET, RED, INK, INK2, MUTED
import tools_ch01 as T
style.setup()
tr, te = T.load_loans()
y_tr, y_te = tr["default_12m"].values, te["default_12m"].values
```

Here is what an application looks like: ten pieces of information known **at the time of the application**, and the outcome.

```python
print(tr.drop(columns="loan_id").head(3).T.to_string())
```
<!--output-->
```text
                         37690       20231    31011
age                         30          21       66
annual_income          15010.0     25950.0  41940.0
job_tenure                 7.8         0.8      8.4
housing                   free       lease     free
purpose             renovation  renovation     auto
amount                 18900.0      4000.0   6000.0
term_months                 36          60       60
debt_ratio               0.519        0.06    0.331
incidents_12m                0           0        0
relationship_years        12.7         7.1      4.4
default_12m                  0           0        0
```

The features are those of a consumer loan application: age, annual income, job tenure, housing, purpose of the loan, amount and term, the **debt ratio** (monthly debt payments, including the new installment, divided by income), the number of payment incidents in the last twelve months, and the length of the relationship with the bank. Two features have **missing values**: income (5%) and job tenure (7%). We will see that the second is missing **more often among risky borrowers**: a missing value is not neutral.

The data are split **once and for all** into a **development** sample (70%, 28,000 loans) and a **test** sample (30%, 12,000 loans), both with the same proportion of defaults. We do not touch the test sample during construction (bins, coefficients); it is then used to measure candidates **fixed in advance**, with no tuning done while looking at it.

```python hide
print("NUM n_tr", len(tr)); print("NUM n_te", len(te))
print("NUM rate_tr", round(float(y_tr.mean()), 4)); print("NUM rate_te", round(float(y_te.mean()), 4))
print("NUM n_def_tr", int(y_tr.sum()))
print("NUM missing_job", round(float(tr["job_tenure"].isna().mean()), 3))
print("NUM missing_income", round(float(tr["annual_income"].isna().mean()), 3))
print("NUM missing_job_def", round(float(tr.loc[tr.job_tenure.isna(), "default_12m"].mean()), 3))
print("NUM missing_job_ok", round(float(tr.loc[tr.job_tenure.notna(), "default_12m"].mean()), 3))
```
<!--output-->
```text
NUM n_tr 28000
NUM n_te 12000
NUM rate_tr 0.0597
NUM rate_te 0.0597
NUM n_def_tr 1671
NUM missing_job 0.07
NUM missing_income 0.05
NUM missing_job_def 0.119
NUM missing_job_ok 0.055
```

> 📒 **Practice.** Workbook, chapter 1: all the applications start from these files; begin with application 1.1.
