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

```python hide
O.fig_alerts(d)
from sklearn.linear_model import LogisticRegression
b_ = O.snapshots(d)
tr_ = b_[b_["month"].between("2023-01-01", "2023-06-01")]
mu_, sd_ = tr_[O.FEATURES].mean(), tr_[O.FEATURES].std()
te_ = te.copy()
te_["score"] = LogisticRegression(max_iter=1000).fit((tr_[O.FEATURES] - mu_) / sd_, tr_["y"]).predict_proba((te[O.FEATURES] - mu_) / sd_)[:, 1]
print("equal workload:", O.evaluate_topk(te, (68,)).round(3).to_dict("records"), "| training stopped in June 2023:", O.evaluate_topk(te_, (100,)).round(3).to_dict("records"))
```
<!--output-->
```text
figure: ch04-alerts.png
equal workload: [{'precision': 0.993, 'recall': 0.422}] | training stopped in June 2023: [{'precision': 0.88, 'recall': 0.542}]
```

![Left, precision and recall of the alert by number of loans reviewed each month, compared with the "already 30 days past due" rule. Right, number of months between the first alert and the default.](figures/ch04-alerts.png)

With a committee that reviews **100 files a month**, 88% of the files reviewed default within six months (the precision) and we catch 54% of future defaults (the recall). The **reference rule**, "review every loan that is already 30 days or more past due", selects 68 loans a month on average, with a precision of 61% and a recall of 25%: the alert catches twice as many defaults, for a slightly heavier workload. **Even at equal workload** (68 files), it wins clearly: 99% precision and 42% recall. If we remove the loans already past due, the task is harder: the precision at 100 files falls to 58% and the recall to 48%, but the alert remains **useful**, because these are the loans nobody is looking at yet.

Two lessons from the figure. First, **precision and recall pull against each other**: the more files we review, the more defaults we catch (recall rises from 16% to 69% between 25 and 400 files), but the lower the proportion of true cases (from 100% to 28%). The **choice of k is a management decision**, not a statistical one: it depends on the committee's time and on the cost of a needless alert (a customer contacted for no reason, a damaged relationship). Second, recall levels off at **69%**, not at 100%.

### 4.5.5 The lead time and sudden defaults

For the loans that default and were flagged by the alert (in a month's top 100), we measure the **number of months between the first alert and the default**. The median is **4 months**: a committee that is warned generally has four months to act (meet the borrower, renegotiate the payment schedule, ask for security), which is valuable.

Why does recall level off at 69%? Because **29% of defaults are sudden**: the loan goes from "current" to "default" with no earlier signal (fraud, death, the sudden bankruptcy of a customer). We know it because the simulator programs it (22% of defaults among individuals, 42% among professionals); in real life, the share of sudden defaults is **discovered** afterward, by examining what the defaulted loans were showing beforehand. No alert based on behavior can anticipate them: **a ceiling on recall is a property of the problem**, not of the model.

```python hide
vp = d["truth_loans"]
print(round(float(vp["sudden_default"].sum() / vp["default_age"].notna().sum()) * 100, 1))
assert round(float(vp["sudden_default"].sum() / vp["default_age"].notna().sum()) * 100) == 29
```
<!--output-->
```text
28.8
```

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
