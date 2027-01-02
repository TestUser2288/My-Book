# Chapter 4: Risk and Insurance Analytics

> "An insurer sells a promise whose cost it only learns afterward."

```python hide
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch04 as O
D = os.environ["DATA"]
d = O.load(D)
by_year = O.annual_summary(d)
assert {k: len(v) for k, v in d.items()} == {"policies": 30000, "ex": 84875, "claims": 5113, "pay": 7093, "truth": 5227, "loans": 12000, "tracking": 229747, "truth_loans": 12000}
print({k: len(v) for k, v in d.items()})
```
<!--output-->
```text
{'policies': 30000, 'ex': 84875, 'claims': 5113, 'pay': 7093, 'truth': 5227, 'loans': 12000, 'tracking': 229747, 'truth_loans': 12000}
```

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
