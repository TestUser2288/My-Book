# Chapter 3: Introduction to Predictive Analytics — exercises and applications

> 🧭 **This workbook chapter** goes with chapter 3 of the book. You will **put a number on the value of a forecast**, **forecast week by week**, **measure the coverage of a range**, **change the window of a target**, vary the **assumptions of a campaign**, **compare a simple model and a powerful one**, **monitor** a model, and **write your own AutoML**. The chapter stands on its own: it reloads its data. The data are **simulated** (those of the shop); the functions in `build/tools_ch03.py` make the book's tables (monthly series, customer snapshots, rolling-origin forecasts).

```python
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch03 as O
from sklearn.metrics import roc_auc_score, brier_score_loss

d = O.load(os.environ["DATA"])
M, j, orders = d["M"], d["j"], d["orders"]
R = O.rolling_origins(d)              # rolling origin 2025: 12 forecasts at 1 month, 10 at 3 months
inst_tr, inst_te = O.snapshot(d, "2024-06-30"), O.snapshot(d, "2025-06-30")
print("months:", len(M), "| forecasts:", len(R),
      "| customers (2024, 2025):", len(inst_tr), len(inst_te))
```
<!--output-->
```text
months: 36 | forecasts: 22 | customers (2024, 2025): 3605 4409
```

## Applications

### Application 3.1 — The best safety margin (section 3.1.3)

**Goal.** Find by calculation the rule of section 3.1.3: with asymmetric costs, the right capacity is the forecast **plus a margin** equal to a quantile of the error.

**Step 1: different costs.** One order of unused capacity now costs **\$6**, one order without capacity **\$10**. For the one-month Poisson regression (the twelve months of 2025), compute the annual cost with a margin from 0% to 8%, in steps of 1 point.

```python
r = R[R["h"] == 1]
def cost(capacity, actual, idle=6, short=10):
    return idle * np.maximum(capacity - actual, 0) + short * np.maximum(actual - capacity, 0)

margins = np.arange(0, 0.09, 0.01)
costs = [cost(r["Poisson regression"] * (1 + m_), r["actual"]).sum() for m_ in margins]
print(pd.Series(costs, index=[f"{m_:.0%}" for m_ in margins]).round(0).to_string())
```
<!--output-->
```text
0%    3667.0
1%    2715.0
2%    2162.0
3%    2081.0
4%    2456.0
5%    2931.0
6%    3591.0
7%    4358.0
8%    5124.0
```

**Step 2: the theoretical rule.** The target quantile is $10 / (10 + 6)$. Compute the corresponding quantile of the regression's relative errors and compare it with the margin that minimizes the cost.

```python
q = 10 / (10 + 6)
err = r["actual"] / r["Poisson regression"] - 1
print(f"target quantile: {q:.3f} | quantile of the relative error: {err.quantile(q):.1%}")
print(f"margin that minimizes the cost: {margins[int(np.argmin(costs))]:.0%}")
```
<!--output-->
```text
target quantile: 0.625 | quantile of the relative error: 3.0%
margin that minimizes the cost: 3%
```

**Your turn.** Are the two numbers close? Why is the cost curve flat near its minimum? (Hints at the end of the chapter.)

### Application 3.2 — Forecasting week by week (sections 3.2.1 to 3.2.4)

**Goal.** Redo case A with **one forecast per week** instead of one per month, and measure what that changes.

**Step 1: the weekly series.** We take 156 seven-day weeks starting on the first day of the series. (January 1, 2023 was a Sunday: these weeks run from Sunday to Saturday, unlike the shop's reports, which run from Monday to Sunday.)

```python
jj = j.iloc[:156 * 7].copy()
jj["week"] = np.arange(len(jj)) // 7
S_w = jj.groupby("week")["order_count"].sum()
print("weeks:", len(S_w), "| average:", round(S_w.mean()), "orders per week")
```
<!--output-->
```text
weeks: 156 | average: 232 orders per week
```

**Step 2: seasonal baseline and Poisson regression.** For each week `o` from 104 to 154 (December 29, 2024 to December 20, 2025), we stand on the day before it starts and forecast it. Baseline: the week 52 weeks earlier, multiplied by the growth of the last 52 weeks over the 52 before. Regression: the book's model, fitted on the days already known, then added up over the seven days of the week.

```python
import statsmodels.api as sm
import statsmodels.formula.api as smf
formula = "order_count ~ C(month) + C(dow) + promo_active + t"
rows = []
for o in range(104, 155):
    g = S_w.iloc[o - 52:o].sum() / S_w.iloc[o - 104:o - 52].sum()
    ref = S_w.iloc[o - 52] * g
    mod = smf.glm(formula, jj[jj["week"] < o], family=sm.families.Poisson()).fit()
    rows.append((S_w.iloc[o], ref, mod.predict(jj[jj["week"] == o]).sum()))
H = pd.DataFrame(rows, columns=["actual", "season×growth", "poisson"])
for c in ["season×growth", "poisson"]:
    e = H[c] - H["actual"]
    print(f"{c:13s} MAE {e.abs().mean():5.1f} | MAPE {(e.abs() / H['actual']).mean():5.1%}"
          f" | bias {e.mean():+5.1f}")
```
<!--output-->
```text
season×growth MAE  19.8 | MAPE  8.4% | bias  -6.3
poisson       MAE  12.3 | MAPE  5.3% | bias  -3.1
```

**Your turn.** Compare with the monthly case: is the **relative** error larger or smaller at the weekly level? Why? (See the level of detail, section 3.1.4.)

### Application 3.3 — Does a range keep its promises? (section 3.2.5)

**Goal.** Check whether the "10th to 90th percentile of past errors" range really covers eight outcomes out of ten, without cheating: each error is judged by a range **it did not help to build**.

**Step 1: the range, out of sample.** For each of the 22 past forecasts, we build the range with the **21 other** relative errors, then we see whether the error of the forecast falls inside.

```python
e = (R["actual"] / R["Poisson regression"] - 1).values
inside = []
for i in range(len(e)):
    others = np.delete(e, i)
    lo, hi = np.quantile(others, [0.10, 0.90])
    inside.append(lo <= e[i] <= hi)
print(f"coverage: {sum(inside)} out of {len(e)} = {np.mean(inside):.0%}")
```
<!--output-->
```text
coverage: 16 out of 22 = 73%
```

**Step 2: the width.** Compute the range for a forecast of 1,000 orders, and that of a 95% range (2.5th to 97.5th percentile). What does the second add that is reliable, and what does it add that is misleading, with only 22 errors?

```python
for level in (0.80, 0.95):
    lo, hi = np.quantile(e, [(1 - level) / 2, 1 - (1 - level) / 2])
    print(f"{level:.0%}: from {1000 * (1 + lo):,.0f} to {1000 * (1 + hi):,.0f}")
```
<!--output-->
```text
80%: from 965 to 1,044
95%: from 918 to 1,053
```

### Application 3.4 — Changing the window of the target (section 3.2.6)

**Goal.** Measure how much the **definition** of the target changes the problem: repurchase within 60, 90, 120, or 180 days.

**Step 1: the rate and the AUC for each horizon.** For each horizon, we build the 2024 and 2025 snapshots, fit the logistic regression on the first, and measure the AUC on the second.

```python
rows = []
for h in (60, 90, 120, 180):
    a, b = O.snapshot(d, "2024-06-30", horizon=h), O.snapshot(d, "2025-06-30", horizon=h)
    p = O.log_model().fit(a[O.VARS], a["y"]).predict_proba(b[O.VARS])[:, 1]
    rows.append((h, a["y"].mean(), b["y"].mean(), roc_auc_score(b["y"], p)))
table = pd.DataFrame(rows, columns=["days", "rate 2024", "rate 2025", "AUC 2025"])
print(table.round(3).to_string(index=False))
```
<!--output-->
```text
 days  rate 2024  rate 2025  AUC 2025
   60      0.289      0.268     0.709
   90      0.408      0.374     0.724
  120      0.495      0.462     0.743
  180      0.655      0.620     0.771
```

**Your turn.** When the window gets longer, the repurchase rate goes up and the AUC moves. Why? Which window would you choose for a campaign that takes three weeks to prepare?

### Application 3.5 — The assumptions of a campaign (section 3.2.12)

**Goal.** Vary the **cost of a contact** and the assumed **effect** of the message, and see when the campaign stops being worth it.

**Step 1: the grid.** We take the book's regression on the test set. For each pair (relative effect, cost), we contact the customers whose expected gain is positive and add up the expected margin.

```python
p = O.log_model().fit(inst_tr[O.VARS], inst_tr["y"]).predict_proba(inst_te[O.VARS])[:, 1]
margin = orders["margin"].mean()
grid = {}
for effect in (0.05, 0.10, 0.15, 0.20):
    row = {}
    for cost_c in (1.0, 1.5, 2.0, 3.0):
        g = effect * p * margin - cost_c
        row[f"${cost_c:.2f}"] = round(g[g > 0].sum())
    grid[f"+{effect:.0%}"] = row
print("expected margin ($), by effect of the message (rows) and cost of a contact (columns)")
print(pd.DataFrame(grid).T.to_string())
```
<!--output-->
```text
expected margin ($), by effect of the message (rows) and cost of a contact (columns)
      $1.00  $1.50  $2.00  $3.00
+5%      74      0      0      0
+10%   1513    592    148      0
+15%   3730   2270   1261    221
+20%   6306   4409   3026   1185
```

**Step 2: the number of contacts.** For the +10% effect and the cost of \$1.50, find the book's number of customers contacted and expected margin again, then recompute them keeping only the customers who gave their consent.

```python
g = 0.10 * p * margin - 1.5
yes = g > 0
consent = inst_te["consent"].values == 1
print(f"contacted: {yes.sum():,} | margin: ${g[yes].sum():.0f}"
      f" | with consent: {(yes & consent).sum()} contacts, ${g[yes & consent].sum():.0f}")
```
<!--output-->
```text
contacted: 1,322 | margin: $592 | with consent: 806 contacts, $355
```

**Your turn.** In which cells of the grid should the campaign not be launched at all? What does the grid say about the **value of an experiment** that would measure the real effect of the message? (See section 3.2.12.)

### Application 3.6 — Simple against powerful, with an interval (section 3.3.2)

**Goal.** Repeat the book's honest test on **another pair of cutoffs** (March 31, 2024 to learn, March 31, 2025 to test) and compare logistic regression, a shallow tree, and boosting.

**Step 1: the three models on the March pair.** All three are fitted on the March 2024 snapshot and measured on the March 2025 one.

```python
a, b = O.snapshot(d, "2024-03-31"), O.snapshot(d, "2025-03-31")
yb = b["y"].values
models = {"logistic": (O.log_model(), O.VARS), "tree (depth 3)": (O.tree_model(3, 100), O.VARS_RAW),
          "boosting": (O.boost_model(), O.VARS)}
P = {name: m.fit(a[v], a["y"]).predict_proba(b[v])[:, 1] for name, (m, v) in models.items()}
for name, p_ in P.items():
    print(f"{name:14s} AUC {roc_auc_score(yb, p_):.3f}")
```
<!--output-->
```text
logistic       AUC 0.734
tree (depth 3) AUC 0.719
boosting       AUC 0.727
```

**Step 2: the gap with its interval.** Compute, by bootstrap (500 draws), the AUC gap between the logistic regression and each of the other two.

```python
rng = np.random.default_rng(0)
draws = [rng.integers(0, len(yb), len(yb)) for _ in range(500)]
for name in ("tree (depth 3)", "boosting"):
    gaps = [roc_auc_score(yb[i], P["logistic"][i]) - roc_auc_score(yb[i], P[name][i]) for i in draws]
    print(f"logistic − {name:14s}: {np.mean(gaps):+.3f}"
          f" [{np.percentile(gaps, 2.5):+.3f}, {np.percentile(gaps, 97.5):+.3f}]")
```
<!--output-->
```text
logistic − tree (depth 3): +0.015 [+0.009, +0.021]
logistic − boosting      : +0.006 [-0.000, +0.012]
```

**Your turn.** Do you find the book's conclusions again? What would you do if boosting won by 0.003 with an interval that contains zero?

### Application 3.7 — A monitoring table (section 3.3.4)

**Goal.** Build the monitoring table of section 3.3.4 for the model trained in June 2024, and trigger its alerts.

**Step 1: the indicators at each cutoff.** For each following quarterly cutoff, we compute the drift of three features (in standard deviations of the training set), the average announced probability, the observed share, and the AUC.

```python
S = O.panel(d)
model = O.log_model().fit(inst_tr[O.VARS], inst_tr["y"])
ref = inst_tr[["l_orders_12m", "l_recency", "order_rate"]]
rows = []
for c in ["2024-12-31", "2025-03-31", "2025-06-30", "2025-09-30"]:
    s = S[c]
    p_ = model.predict_proba(s[O.VARS])[:, 1]
    drift = ((s[ref.columns].mean() - ref.mean()) / ref.std()).abs().max()
    rows.append((c, round(drift, 2), round(p_.mean(), 3), round(s["y"].mean(), 3),
                 round(roc_auc_score(s["y"], p_), 3)))
T = pd.DataFrame(rows, columns=["cutoff", "max drift (σ)", "announced", "observed", "AUC"])
T["gap (points)"] = ((T["observed"] - T["announced"]) * 100).round(1)
print(T.to_string(index=False))
```
<!--output-->
```text
    cutoff  max drift (σ)  announced  observed   AUC  gap (points)
2024-12-31           0.14      0.399     0.379 0.727          -2.0
2025-03-31           0.19      0.396     0.408 0.735           1.2
2025-06-30           0.23      0.394     0.374 0.724          -2.0
2025-09-30           0.27      0.392     0.486 0.747           9.4
```

**Step 2: the alerts.** Apply the thresholds of section 3.3.4: drift of a feature by more than one standard deviation; gap of more than 3 points between announced and observed; AUC down by more than 0.03 from 0.724.

```python
T["input alert"] = T["max drift (σ)"] > 1
T["calibration alert"] = T["gap (points)"].abs() > 3
T["AUC alert"] = T["AUC"] < 0.724 - 0.03
print(T[["cutoff", "input alert", "calibration alert", "AUC alert"]].to_string(index=False))
```
<!--output-->
```text
    cutoff  input alert  calibration alert  AUC alert
2024-12-31        False              False      False
2025-03-31        False              False      False
2025-06-30        False              False      False
2025-09-30        False               True      False
```

**Your turn.** Which alerts go off, and at which cutoff? Is it a **seasonal** effect or a real **deterioration** of the model? What would you write to the model's owner?

### Application 3.8 — Your own AutoML (section 3.4.2)

**Goal.** Write a small search, choose by the one-standard-deviation rule, and open the test **only once**.

**Step 1: the search.** Twelve random configurations, validated by three temporal folds, then scored on the sealed cutoff of June 2025.

```python
cfgs = O.configurations(12, seed=21)
res = O.search(S, cfgs)
ranking = res.sort_values("cv", ascending=False)
print(ranking[["id", "family", "cv", "cv_sd", "test"]].round(4).to_string(index=False))
```
<!--output-->
```text
 id   family     cv  cv_sd   test
 10 boosting 0.7341 0.0056 0.7321
  7   forest 0.7340 0.0061 0.7290
  1 boosting 0.7338 0.0066 0.7318
  8 boosting 0.7336 0.0066 0.7317
  4 boosting 0.7331 0.0050 0.7317
  6 boosting 0.7329 0.0042 0.7312
  2 boosting 0.7324 0.0059 0.7303
  5 logistic 0.7291 0.0080 0.7273
  3 logistic 0.7291 0.0080 0.7273
 11 boosting 0.7254 0.0052 0.7230
 12     tree 0.7216 0.0055 0.7227
  9     tree 0.7160 0.0070 0.7189
```

**Step 2: the one-standard-deviation rule.** Among the configurations within one standard deviation of the best validation score, keep the simplest (order of simplicity: logistic, tree, boosting, forest) and compare it with the top of the leaderboard.

```python
best = res.loc[res["cv"].idxmax()]
ok = res[res["cv"] >= best["cv"] - best["cv_sd"]].copy()
ok["simplicity"] = ok["family"].map({"logistic": 0, "tree": 1, "boosting": 2, "forest": 3})
choice = ok.sort_values(["simplicity", "cv"], ascending=[True, False]).iloc[0]
print("first:", best["family"], round(best["test"], 4), "| chosen:", choice["family"],
      round(choice["test"], 4), "| candidates within one standard deviation:", len(ok))
```
<!--output-->
```text
first: boosting 0.7321 | chosen: logistic 0.7273 | candidates within one standard deviation: 9
```

**Your turn.** What do we lose on the test by choosing the simplest? What do we gain, apart from the score?

## Exercises

### Exercise 3.1 ⭐ — Four kinds of questions (section 3.1.1)

Classify each question as **descriptive, diagnostic, predictive, or prescriptive**, and say why in one sentence.

1. "What was our revenue by channel in 2025?"
2. "Why does the social media channel convert less than email?"
3. "How many parcels will we ship in December 2026?"
4. "Which customers should I call this week?"
5. "Will this customer buy again within three months?"
6. "Did the new checkout page improve conversion?"
7. "Which advertising budget maximizes the margin in March?"
8. "How many returns did we have in 2025?"

### Exercise 3.2 ⭐ — Predict, explain, or decide? (section 3.1.2)

For each of these three sentences taken from a report, say whether it **predicts**, **explains**, or **decides**, and what is missing for it to be defensible.

- (a) "The model forecasts 1,014 orders in January 2026."
- (b) "The sales make us sell 19% more orders."
- (c) "The model shows that the sales make us sell 19% more, so let's run the sales again."

### Exercise 3.3 ⭐⭐ — The naive baseline by hand (section 3.1.5)

The quarterly sales (in units) of a product are, in 2024: 120, 90, 80, 210; in 2025: 130, 95, 85, 225. Each quarter of 2025 is forecast in two ways: by **the previous quarter** and by **the same quarter of the previous year**. Compute the mean absolute error of each method and the **relative gain** of the second over the first.

### Exercise 3.4 ⭐ — MAE, MAPE, and bias (section 3.2.4)

Six actual months: 900, 1,000, 800, 950, 1,100, 1,250. Six forecasts: 950, 980, 760, 1,000, 1,050, 1,200. Compute by hand the MAE, the MAPE, and the bias. What does the sign of the bias say?

### Exercise 3.5 ⭐⭐ — A range from ten errors (section 3.2.5)

Ten past relative errors of a forecast: +3%, −2%, +7%, 0%, −4%, +1%, +5%, −1%, +2%, +2%. Compute the 10th and 90th percentiles (linear interpolation), then the range for a forecast of 500. Why is this range fragile?

### Exercise 3.6 ⭐ — AUC and gain by hand (section 3.2.10)

Six customers: P1 (score 0.8), P2 (0.55), and P3 (0.35) bought again; N1 (0.6), N2 (0.4), and N3 (0.1) did not. Compute the AUC (nine pairs), then the share of buyers reached by contacting half of the customers.

### Exercise 3.7 ⭐⭐ — Hunting for leaks (section 3.2.11)

We are predicting repurchase within 90 days for a cutoff of June 30, 2024. For each candidate feature, say **safe**, **leak**, or **to be checked**, and what you would ask.

- (a) the number of orders in the last twelve months;
- (b) the "active customer" status, refreshed every night by the customer relationship management (CRM) tool;
- (c) the amount of the first order;
- (d) the number of returns, without looking at the return date;
- (e) the satisfaction score from the survey run in 2025;
- (f) the acquisition channel;
- (g) "received the third-quarter win-back email".

### Exercise 3.8 ⭐⭐ — The threshold from the costs (section 3.2.12)

A contact costs \$2, an order brings in \$40 of margin, and the message raises the probability of repurchase by 20% of its value. What is the **probability threshold**? Ten customers have the scores 0.05, 0.12, 0.20, 0.24, 0.26, 0.31, 0.45, 0.52, 0.66, and 0.80. Which ones should be contacted, and what total gain can we expect?

### Exercise 3.9 ⭐⭐ — A handover file for case A (section 3.3.3)

Write the handover file for the **monthly forecast of orders**: question and decision, population (or series), target and horizon, split, variables known in advance, baselines and metrics, what was tried, constraints, success criteria, risks. Rely on the chapter's numbers.

### Exercise 3.10 ⭐⭐⭐ — To hand over, or not? (section 3.3.1)

For each situation, decide whether to **hand over** to a data science team, and justify your answer with the signs of section 3.3.1: (a) forecasting monthly sales by channel for 2026; (b) classifying 30,000 customer reviews by topic and sentiment; (c) assessing every payment on the website in real time to detect fraud; (d) choosing the recipients of a quarterly newsletter.

### Exercise 3.11 ⭐⭐ — Reading a leaderboard (section 3.4.3)

A no-code tool ranks six models by validation AUC (mean ± standard deviation across folds): A boosting with 500 trees 0.742 ± 0.010; B forest 0.741 ± 0.012; C logistic regression 0.739 ± 0.006; D tree of depth 3 0.735 ± 0.004; E stack of five models 0.744 ± 0.015; F sorting by recency alone 0.725 ± 0.003. Which model do you choose by the one-standard-deviation rule, and what do you ask about the tool before trusting this leaderboard?

### Exercise 3.12 ⭐⭐⭐ — Answering a software vendor (section 3.4.4)

A vendor offers a no-code tool to "predict customer churn" and advertises "94% accuracy". Write the reply you send: what information do you ask for, and why does "94% accuracy" tell you nothing?

## Solutions

### Solution 3.1

1. **Descriptive**: a past total. 2. **Diagnostic**: we are looking for a cause. 3. **Predictive**: a future count. 4. **Prescriptive**: "whom to call" requires the prediction **and** a cost **and** the effect of the call. 5. **Predictive**: a probability for a dated event. 6. **Diagnostic**: a causal effect, measured by an A/B test. 7. **Prescriptive**: we compare actions (budgets) to maximize a result. 8. **Descriptive**: a past count.

### Solution 3.2

(a) **Predicts**: the range is missing, as are the assumptions (sales from January 8 to 28) and the date when we will check. (b) **Explains**: it is an estimated effect; its interval is missing, and so are the words "for the same season, day of the week, and trend". (c) **Decides**, by a shortcut: it goes from the effect on orders to the decision without looking at the **margin** (which falls in spite of the extra orders, Volume III) or at the range; moreover, "the model shows that the sales make us sell" is a causal reading of a model built to predict.

### Solution 3.3

```python
actual = np.array([130, 95, 85, 225])
naive, season = np.array([210, 130, 95, 85]), np.array([120, 90, 80, 210])
mae_n, mae_s = np.abs(naive - actual).mean(), np.abs(season - actual).mean()
print(mae_n, mae_s, f"{1 - mae_s / mae_n:.1%}")
```
<!--output-->
```text
66.25 8.75 86.8%
```

The "previous quarter" is off by 80, 35, 10, and 140: an MAE of **66.25**. The "same quarter last year" is off by 10, 5, 5, and 15: an MAE of **8.75**. The relative gain is 1 − 8.75 / 66.25 = **87%**: on a very seasonal series, the seasonal baseline is by far the more honest one.

### Solution 3.4

```python
actual = np.array([900, 1000, 800, 950, 1100, 1250])
forecast = np.array([950, 980, 760, 1000, 1050, 1200])
e = forecast - actual
print(np.abs(e).mean().round(1), (np.abs(e) / actual).mean().round(4), e.mean())
```
<!--output-->
```text
43.3 0.0439 -10.0
```

The errors (forecast − actual) are +50, −20, −40, +50, −50, −50: MAE = 260 / 6 ≈ **43.3**; MAPE = (5.56 + 2 + 5 + 5.26 + 4.55 + 4) / 6 ≈ **4.4%**; bias = −60 / 6 = **−10**. The negative bias means that, **on average**, we forecast ten orders a month too few; it is small compared with the MAE (43), so the forecast is not systematically too low: its errors almost cancel out.

### Solution 3.5

```python
e = np.array([0.03, -0.02, 0.07, 0.0, -0.04, 0.01, 0.05, -0.01, 0.02, 0.02])
lo, hi = np.quantile(e, [0.10, 0.90])
print(round(lo, 3), round(hi, 3), round(500 * (1 + lo)), round(500 * (1 + hi)))
```
<!--output-->
```text
-0.022 0.052 489 526
```

Sorted: −4, −2, −1, 0, +1, +2, +2, +3, +5, +7%. Counting positions from 0 to 9, the 10th percentile is at position 0.9: −4 + 0.9 × 2 = **−2.2%**; the 90th is at position 8.1: 5 + 0.1 × 2 = **+5.2%**. The range for 500 is **489 to 526**. It is fragile because it rests on **ten** errors: a single point (the +7%) shifts it, and the extremes (which are what we fear) are not in it.

### Solution 3.6

```python
y = np.array([1, 1, 1, 0, 0, 0]); s = np.array([0.8, 0.55, 0.35, 0.6, 0.4, 0.1])
print(f"AUC: {O.manual_auc(y, s):.3f}")
print(O.gain(y, s, (0.5,)).round(3).to_string(index=False))
```
<!--output-->
```text
AUC: 0.667
 contacted  buyers reached  lift
       0.5           0.667 1.333
```

Pairs (buyer, non-buyer) ranked correctly: P1 beats N1, N2, N3 (3); P2 (0.55) beats N2 and N3 but not N1 (0.6) (2); P3 (0.35) beats only N3 (1): **6 out of 9, AUC = 0.67**. By contacting half of them (the three highest scores: P1, N1, P2), we reach P1 and P2: **2 buyers out of 3, or 67%** (a lift of 1.33).

### Solution 3.7

(a) **Safe** if it is computed on the orders placed up to the cutoff (that is the principle). (b) **Probable leak**: the status is refreshed every night, so it is read **after** the cutoff; it may encode "has not bought for a long time" or even "bought again". Ask for the dated history of the statuses. (c) **Safe**: fixed in the past. (d) **To be checked**: if returns dated after the cutoff are counted, it is a **leak**; filter on `return_date <= cutoff`. (e) **Leak**: the 2025 survey comes after the 2024 cutoff, and only customers who ordered in 2025 were invited to answer it. (f) **Safe**: fixed at acquisition. (g) **Leak**: the email had not been sent before the cutoff, and it is **triggered by** inactivity: it contains information about the target.

### Solution 3.8

```python
threshold = 2 / (0.20 * 40)
sc = np.array([0.05, 0.12, 0.20, 0.24, 0.26, 0.31, 0.45, 0.52, 0.66, 0.80])
g = 0.20 * sc * 40 - 2
print(threshold, sc[g > 0], g[g > 0].round(2), g[g > 0].sum().round(2))
```
<!--output-->
```text
0.25 [0.26 0.31 0.45 0.52 0.66 0.8 ] [0.08 0.48 1.6  2.16 3.28 4.4 ] 12.0
```

The expected gain of a contact is $0.20 \times p \times 40 - 2 = 8p - 2$, positive for $p > 2/8 = 0.25$. We contact the **six** customers with scores 0.26, 0.31, 0.45, 0.52, 0.66, and 0.80, with gains of \$0.08, \$0.48, \$1.60, \$2.16, \$3.28, and \$4.40: **\$12 in total**. The four others, including the customer at 0.24 (a gain of −\$0.08), are not contacted.

### Solution 3.9

One possible file (the numbers come from section 3.2):

| Heading | Content |
|----------------|--------------------------------------------------|
| Question and decision | How many orders next month? Decision: the capacity of the packing teams, set one month ahead. |
| Series and horizon | Monthly orders, 36 months (2023-2025); horizons of 1 and 3 months. |
| Split | Rolling origin over 2025: 12 forecasts at 1 month, 10 at 3 months, each made with earlier data only. |
| Variables | Known in advance: month, day of the week, trend, sales calendar (January 8-28, June 24-July 14, November 22-30). **Excluded**: weather and advertising (unknown in advance). |
| Baselines and metrics | Naive (MAE 211), seasonal (81), seasonal × growth (47), Holt-Winters (40). Poisson regression: MAE 35, MAPE 3.4%, bias −14. |
| What was tried | Five methods; only the regression that knows the calendar keeps its error at three months (MAPE 3.4%). |
| Constraints | Forecast recomputed at the start of each month; two scenarios (with and without the sales). |
| Success criteria | One-month MAPE below 4% over the next twelve months, bias below 2%, 80% range covering at least seven outcomes out of ten. |
| Risks and limits | Only 22 errors for the range; rare events not covered (outage, closure); assumption that the promotion calendar does not change. |

### Solution 3.10

(a) **Do not hand over**: few series, simple methods and a calendar are enough; a more powerful model would gain little (section 3.3.2). (b) **Hand over**: **text** data, high volume, need for specialized methods. (c) **Hand over**: **real-time** decision, volume, control, monitoring, and accountability. (d) **Do not hand over**: a quarterly decision, a regression or a business rule, explainable; the effort is not justified.

### Solution 3.11

```python
t = pd.DataFrame({"m": [0.742, 0.741, 0.739, 0.735, 0.744, 0.725],
                  "sd": [0.010, 0.012, 0.006, 0.004, 0.015, 0.003]}, index=list("ABCDEF"))
print((t["m"] >= 0.744 - 0.015).to_dict())
```
<!--output-->
```text
{'A': True, 'B': True, 'C': True, 'D': True, 'E': True, 'F': False}
```

The best is E (0.744), with a standard deviation of 0.015: the threshold of the rule is 0.729. **A, B, C, D, E** are above it, F (0.725) is not. Among the five, **C (logistic regression)** is the simplest and the easiest to explain: we choose it, 0.005 below E, well under the noise (0.015). **F is excluded**: sorting by recency alone, it is the naive baseline that all the others beat. Questions about the tool: how are the folds formed (by time?), is the cutoff date fixed, is a feature leaking (E, a stack, can hide one), are the probabilities calibrated, was the final test used to choose?

### Solution 3.12

One possible message: "Thank you for the demonstration. Before any decision, we need to know: (1) what "churn" means (a dated window, and which one?); (2) the churn rate of the population: if only 6% of customers leave, a model that announces **"nobody leaves"** has 94% accuracy, so "94% accuracy" **says nothing without the baseline**; (3) the decision metric (recall at 20%, gain in dollars, AUC), with an **interval**; (4) how the data are split (by time, with a fixed cutoff); (5) the features used and the safeguards against **data leakage**; (6) the **calibration** of the probabilities; (7) where our data go, and the customers' **consent**; (8) monitoring in service, and whether the result can be reproduced. We will compare your model with sorting by recency and with a logistic regression on the same data." The central idea: an accuracy is read **against the base rate**; on a rare target, it is almost always high.

## Hints for the applications

*The numbers quoted come from the runs above.*

**Application 3.1.** The annual cost goes from \$3,667 with no margin to **\$2,081 with 3%**, then goes up again (\$2,456 at 4%, \$5,124 at 8%). The target quantile is 10 / 16 = 0.625; the 62.5th percentile of the relative errors is 3.0%: the **margin that minimizes the cost (3%) agrees with the rule** of the book. The curve is flat near the minimum (\$2,162, \$2,081, \$2,456 for 2%, 3%, and 4%) because, around the optimum, the costs of a shortage and of a surplus almost offset each other: **the exact margin matters little, its order of magnitude matters a lot**. With these costs, the best safety margin is lower than with \$12 and \$4 (3.2%, section 3.1.3), because the gap between the two costs is smaller.

**Application 3.2.** At the weekly level, the seasonal × growth baseline is off by **8.4%** on average (an MAE of 19.8 orders for 232 a week), the Poisson regression by **5.3%** (an MAE of 12.3), with a small bias (−3 orders a week). The **relative** error is larger than at the monthly level (4.5% and 3.4%): the finer the slicing, the more the **chance** of a single week weighs (with few orders, ups and downs cancel out less). The regression keeps its advantage (nearly 40% less error than the baseline), again thanks to the calendar. The moral: forecast **at the level where the decision is made**.

**Application 3.3.** Tested out of sample, the 80% range covers only **16 forecasts out of 22 (73%)**: it is **a little too narrow**. And this is not a feature of our model: with 21 errors, the 10th and 90th percentiles are exactly the 3rd smallest and the 3rd largest, so the three lowest and the three highest of the 22 errors always fall outside, whatever their values. A range made from few errors is too narrow **by construction**. The 95% range is wider (918 to 1,053 for 1,000), but its outer limits rest on one or two errors only: they are **unstable**. The lesson: with 22 errors, say "about seven or eight times out of ten", and widen the range a little to be safe.

**Application 3.4.** The longer the window, the higher the repurchase rate (from 27% to 62% in 2025 between 60 and 180 days) and the higher the AUC (from 0.709 to 0.771): over a long window, the event mostly reflects the **customer's temperament** (a regular buyer almost always buys again within six months), so it is easier to predict; but it is also **less useful**, because it does not help choose whom to contact this month. For a campaign that takes three weeks to prepare, a window of 60 to 90 days is the most telling; **the AUC cannot be compared between different targets**.

**Application 3.5.** The campaign stops being worth it (expected margin of zero: nobody is worth contacting) when the effect is **+5%** with a contact at \$1.50 or more, or +10% with a contact at \$3. It brings in up to \$6,306 if the effect is +20% with a contact at \$1. The **value of an experiment** that would measure the effect can be read in the grid: between "+5%" (zero) and "+20%" (\$4,409 at \$1.50), the uncertainty about the effect changes the decision, with several thousand dollars at stake; measuring the effect before launching is therefore worth it as long as the experiment costs clearly less than that.

**Application 3.6.** On the March pair, the logistic regression (0.734) beats the tree (0.719) by **0.015 [0.009, 0.021]**, and boosting (0.727) by **0.006 [−0.000, 0.012]**, a gap whose interval touches zero. The book's conclusions hold: the regression is not beaten. If boosting won by 0.003 with an interval that contains zero, we would **not hand over** for that: it would be chasing noise; we would rather go and look for new features.

**Application 3.7.** The inputs drift little (at most 0.27 standard deviations) and the AUC stays between 0.72 and 0.75: **neither the input alert nor the AUC alert goes off**. Only the **calibration** alert does, at the cutoff of September 30, 2025 (a gap of 9.4 points: 39.2% announced, 48.6% observed). It is a **seasonal** and **known** effect (the end-of-year rise), not a deterioration of the model: treat it by adding the quarter as a feature (section 3.3.4), not by retraining in a hurry. The message to the owner of the model: "the ranking of customers is still good; the probabilities underestimate repurchases from October to December by nearly ten points; use the version that knows the season for any cost calculation."

**Application 3.8.** The top of the leaderboard is a boosting model (validation 0.7341; test 0.7321); **nine configurations out of twelve** (itself included) are within one standard deviation of it (0.0056). The simplest is a logistic regression (validation 0.7291, test 0.7273): on the test it is **0.005** behind the first, a small price compared with what maintaining a boosting model would cost. In return, we get **explainability** (coefficients to read), **stability**, and simpler **monitoring**. Another random draw of twelve configurations would probably give another winner: this is the message of section 3.4.3.
