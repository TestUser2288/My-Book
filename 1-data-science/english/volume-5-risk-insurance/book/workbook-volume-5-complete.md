# How to use this workbook

> "You understand by reading, you remember by calculating."

This workbook is the **companion to the book** of Volume V (*Risk and Insurance*). The book explains the ideas; the workbook puts them to work. It contains, chapter by chapter, **guided applications**, **exercises** and their **solutions**, then the **volume project** (building a pricing model with validation and regulatory notes) and the self-assessment.

## How to work with this workbook

1. **Read the section of the book first.** Each section that is continued here ends with a line like this one:
   > 📒 **Practice.** Workbook, chapter 1: application 1.1, exercises 1.1 to 1.4.
2. **Try before you look at the solution.** The statements are gathered under *Exercises*, the solutions under *Solutions* in the same chapter: this way you can search without seeing the answer.
3. **Calculate by hand first.** In this volume, almost every formula can be checked on three or four contracts: do it with a pencil before you write any code. The code confirms; it does not replace understanding.
4. **Do the applications in order**: each one tells the story of a small study, with a question, steps, code and a reading of the results.
5. **Compare with the programmed truth.** The data of this volume are simulated: when the workbook suggests it, reread the estimate in the light of the mechanism that produced the data. In practice, you will never have this chance: that is exactly what makes validation indispensable.
6. **State the uncertainty.** A risk figure without an interval, without assumptions and without a period is not a result.

## Numbering and levels

Each chapter of the workbook goes with the chapter of the book that has the same number.

| Item | Numbering | Example |
|---|---|---|
| Application | `Application N.k` | Application 2.1: first application of chapter 2 |
| Exercise | `Exercise N.k` | Exercise 2.3: third exercise of chapter 2 |
| Solution | `Solution N.k` | Solution 2.3: solution to exercise 2.3 |

The difficulty of the exercises is shown by stars:

| Level | Meaning |
|----------|----------------------------------------|
| ⭐ | direct application of a formula or an idea seen in the section |
| ⭐⭐ | asks you to combine two ideas, or for a short piece of reasoning |
| ⭐⭐⭐ | asks for some thought, a proof or a small experiment |

An exercise names the section of the book it puts into practice, for example "(section 1.2)".

## Data and environment

The data are those of the book, in the `data/` folder. All the datasets are **simulated** with fixed seeds (script `build/risk_data5.py`), except `credit_default.csv` (real dataset, UCI, CC0 license): your results will be identical to those of the book. The full catalog, with the columns of each file, is in the section "The volume's map, data, and environment" of the book; here are the essentials.

| Family | Files | Chapters |
|---|---|---|
| Credit | `credit_default`, `consumer_loans`, `recoveries`, `revolving_defaults`, `ifrs9_portfolio`, `ratings_panel`, `macro_default_rates` | 1, 3, 4 |
| Non-life and health insurance | `auto_policies`, `auto_claims`, `triangle_liability`, `triangle_property`, `triangle_shock`, `health_members` | 2, project |
| Markets and losses | `market_returns`, `yield_curve`, `operational_losses` | 3, 7 |
| Life insurance and reinsurance | `population_mortality`, `life_portfolio`, `large_claims`, `annual_cat` | 5, 6, 7 |
| Fraud and Takaful | `aml_transactions`, `aml_accounts`, `takaful_funds` | 4 |

> ⚠️ **The truth files are not inputs.** `triangle_*_truth`, `market_truth`, `mortality_truth`, `mortality_true_kt` and `aml_truth` contain the right answer that the model is supposed to find, or the reality still to come. They serve to **judge** a result afterwards, never to obtain it. Using them as input features would be data leakage (Volume III, section 1.1).

Each chapter of the workbook **stands alone**: it starts with its imports and reloads its data. The applications are sized to run in **a few tens of seconds** on an ordinary computer, with no graphics card and no network.

## Running the code

Work from the volume's folder (the one that contains `data/`), because the paths are relative (`data/consumer_loans.csv`). You can work in a Jupyter notebook, in an editor with the `python` command, or in an interactive terminal.

> ⚠️ **Paths.** If Python answers `FileNotFoundError`, it is almost always because you are not in the right folder: check with `import os; print(os.getcwd())`.

> ⚠️ **Seeds.** The simulations of the workbook set their seed (`np.random.default_rng(42)`, for example). If you change the seed, your figures will change a little: it is an excellent way to **see the uncertainty** of a tail estimate, but then do not compare your results with those of the solution to the last decimal.

## Checking your installation

Two short blocks check that the libraries are installed and that the data load. The version numbers may differ from ours (see the book), as long as everything runs.

**1. The libraries.**

```python
import sys
from importlib import import_module
from importlib.metadata import version
print("python", sys.version.split()[0])
for p in ["numpy", "pandas", "scipy", "sklearn", "statsmodels", "arch", "lifelines", "matplotlib"]:
    import_module(p)                              # fails if the library is missing
    print(f"{p:12s}", version("scikit-learn" if p == "sklearn" else p))
```
<!--output-->
```text
python 3.13.3
numpy        2.5.3
pandas       3.0.6
scipy        1.18.1
sklearn      1.9.1
statsmodels  0.15.0
arch         8.0.0
lifelines    0.30.3
matplotlib   3.11.2
```

**2. The data and a first model.** We load the loan portfolio, check the default rate, then fit the simplest frequency model in insurance (a single coefficient, with the exposure as an offset):

```python
import numpy as np
import pandas as pd
import statsmodels.api as sm

loans = pd.read_csv("data/consumer_loans.csv")
auto = pd.read_csv("data/auto_policies.csv")
print("loans:", len(loans), "| 12-month default rate:", round(loans["default_12m"].mean(), 4))

X = np.ones((len(auto), 1))
model = sm.GLM(auto["n_claims"], X, family=sm.families.Poisson(), offset=np.log(auto["exposure"])).fit()
print("estimated annual frequency:", round(float(np.exp(model.params.iloc[0])), 4))
```
<!--output-->
```text
loans: 40000 | 12-month default rate: 0.0597
estimated annual frequency: 0.0661
```

You should read a version for each library, **40,000 loans with a default rate of about 6%**, and an **annual frequency of about 6.6%** (the number of claims divided by the total exposure, which is what the GLM finds).

## A quick starting check

Eight questions to check that the tools of the earlier volumes are in place. Answer in writing, then compare with the solutions below; each solution names the volume to reread if you hesitated. There is no grade: the aim is to know **where to go back** before you start.

1. A loan has a probability of default of 2%. Out of 100 **independent** loans, what is the probability that at least one defaults?
2. Out of 10,000 independent loans with a probability of default of 2%, what are the expected value and the standard deviation of the number of defaults?
3. A contract has an annual claim frequency of 0.065 and was in force for half a year. In the Poisson model, what is the probability that it had no claim?
4. In a logistic regression, $\text{logit}(p) = -3 + 0.5\,x$. What is the probability of default for $x=2$, and by what factor are the **odds** multiplied when $x$ increases by one unit?
5. In a Poisson GLM with a log link, the coefficient of a zone is 0.20 relative to the reference zone. By what factor is the frequency multiplied?
6. Why is a **random** split between training and test misleading when the contracts are observed over three successive years?
7. A model announces "no default" for every loan of a portfolio in which 6% of the loans default. What is its accuracy? What is the AUC of a model that ranks at random?
8. Property damage claims have a standard deviation of about \$1,800. What is the standard deviation of the **mean** of 5,000 independent claims?

```python
from math import exp, sqrt

print("Q1:", round(1 - 0.98**100, 4))
print("Q2:", 10000 * 0.02, "and", round(sqrt(10000 * 0.02 * 0.98), 2))
print("Q3:", round(exp(-0.065 * 0.5), 4))
p = 1 / (1 + exp(-(-3 + 0.5 * 2)))
print("Q4:", round(p, 4), "and", round(exp(0.5), 3))
print("Q5:", round(exp(0.20), 3))
print("Q7:", 1 - 0.06)
print("Q8:", round(1800 / sqrt(5000), 1))
```
<!--output-->
```text
Q1: 0.8674
Q2: 200.0 and 14.0
Q3: 0.968
Q4: 0.1192 and 1.649
Q5: 1.221
Q7: 0.94
Q8: 25.5
```

**Solutions to the starting check.**

1. $1-0.98^{100}\approx 0.8674$: almost certain, despite a small individual probability (Volume I, section 2.1).
2. Binomial: expected value $10{,}000\times 0.02=200$, standard deviation $\sqrt{10{,}000\times0.02\times0.98}\approx 14.0$ (Volume I, section 2.2).
3. $e^{-0.065\times0.5}\approx 0.968$: the number of claims follows a Poisson distribution with mean $\lambda\times\text{exposure}$ (Volume II, section 2.3).
4. $\text{logit}(p)=-2$, so $p=1/(1+e^{2})\approx 0.119$; the odds are multiplied by $e^{0.5}\approx 1.649$ (Volume II, section 2.2).
5. $e^{0.20}\approx 1.221$: a coefficient in a GLM with a log link is the **logarithm of a multiplicative factor** (Volume II, section 2.3).
6. A random split puts contracts that come **after** those of the test into the training set: the model "sees the future", and its performance is overestimated. We validate **out of time** (learn on 2022-2023, test on 2024) (Volume III, section 1.1).
7. The accuracy is 94%, and yet the model detects nothing: accuracy is misleading when the event is rare. A random ranking has an **AUC of 0.5** (Volume III, section 5.1).
8. $1800/\sqrt{5000}\approx 25.5$ dollars: the standard deviation of the mean decreases as $1/\sqrt n$ (Volume I, section 2.4).

If more than two questions gave you trouble, first reread the sections of Volumes I and II named above: they are the foundation of this volume.

## Contents of the workbook

| Chapter | Contents |
|----------|----------------------------------------|
| 1. Credit risk and scoring | build and evaluate a scorecard, compare default models, measure Gini and KS; ➕ WOE and IV, IFRS 9 expected loss, transition matrices |
| 2. Actuarial modeling | frequency and severity, building a tariff, reserving with triangles; ➕ pricing GLMs and credibility, *chain ladder* and Mack, health insurance |
| 3. Risk measures and stress tests | VaR and ES by three methods, stress scenarios; ➕ operational risk, backtesting |
| 4. Regulatory frameworks | Basel capital, the Solvency SCR, sharing the surplus of a Takaful fund; ➕ fraud and anti-money laundering |
| ➕ 5. Life insurance | life table, premiums and reserves, Lee–Carter model |
| ➕ 6. Reinsurance | pricing an excess of loss treaty, comparing covers |
| ➕ 7. Asset-liability management and portfolios | duration and matching, efficient frontier |
| Project and self-assessment | a pricing model with out-of-time validation and regulatory notes, then questions to check what you have learned |


---

# Chapter 1: Credit Risk and Scoring — exercises and applications

> 🧭 **This workbook chapter** goes with chapter 1 of the book. It contains **eight guided applications** (small studies that you redo on the volume's data) and **fourteen exercises** of increasing difficulty (⭐ calculation by hand, ⭐⭐ calculation then code, ⭐⭐⭐ a more open study), all **solved** at the end of the chapter. The data are **simulated** (generator `build/risk_data5.py`, programmed truth in its docstring), except for the real dataset `credit_default.csv` (UCI, CC0). The file is **self-contained**: a single cell reloads everything.

```python
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import tools_ch01 as T
import risk_data5
from sklearn.linear_model import LogisticRegression
import statsmodels.api as sm

tr, te = T.load_loans()                           # 28,000 development loans, 12,000 test loans (fixed seed)
y_tr, y_te = tr["default_12m"].values, te["default_12m"].values
print(len(tr), len(te), round(y_tr.mean(), 4), round(y_te.mean(), 4))
```
<!--output-->
```text
28000 12000 0.0597 0.0597
```

## Applications

### Application 1.1 — Building the full scorecard (section 1.1)

**Goal.** Redo the book's scorecard step by step: WOE tables, regression, points, card, score of each test application, and check the PDO property.

**Step 1: the WOE tables and the IV.** `T.woe_tables` applies the bins of `T.EDGES` (edges chosen by hand) and computes, for each feature, counts, default rates, WOE (smoothed by half an observation) and IV.

```python
tables = T.woe_tables(tr)
iv = pd.Series({v: t["iv"].sum() for v, t in tables.items()}).sort_values(ascending=False)
print(iv.round(3).to_string())
print(tables["annual_income"][["count", "default_rate", "woe", "iv"]].round(3).to_string())
```
<!--output-->
```text
debt_ratio            0.403
job_tenure            0.258
incidents_12m         0.240
annual_income         0.236
age                   0.145
amount                0.071
housing               0.054
relationship_years    0.051
term_months           0.029
purpose               0.015
                count  default_rate    woe     iv
bin                                              
1: <20000        3963         0.117 -0.731  0.105
2: 20000-26000   4594         0.072 -0.208  0.008
3: 26000-32000   4800         0.058  0.036  0.000
4: 32000-40000   5041         0.051  0.163  0.004
5: 40000-50000   4004         0.034  0.574  0.037
6: 50000+        4200         0.025  0.884  0.081
missing          1398         0.069 -0.153  0.001
```

**Step 2: the regression on the WOEs.** We predict "good" (1 − default) from the WOEs; coefficients close to 1 correspond to nearly independent features.

```python
W_tr = T.to_woe(tr, tables)
lr = LogisticRegression(max_iter=2000).fit(W_tr, 1 - y_tr)
print(pd.Series(lr.coef_[0], index=W_tr.columns).round(2).to_string())
print("intercept:", round(float(lr.intercept_[0]), 3))
```
<!--output-->
```text
age                   0.85
debt_ratio            0.72
job_tenure            0.80
annual_income         0.65
amount                0.25
term_months           0.35
incidents_12m         0.85
relationship_years    1.04
housing               1.01
purpose               0.98
intercept: 2.746
```

**Step 3: the scorecard.** The class `T.Scorecard` redoes both steps and converts to points (base of 600 for odds of 50 to 1, PDO of 20).

```python
G = T.Scorecard(tr, base=600, base_odds=50, pdo=20)
card = G.points_table()
print("factor", round(G.factor, 2), " offset", round(G.offset, 2), " rows in the card:", len(card))
print(card[card.feature.isin(["annual_income", "housing", "purpose"])].drop(columns="feature").to_string(index=False))
```
<!--output-->
```text
factor 28.85  offset 487.12  rows in the card: 50
           bin  count  default_rate    woe  points
     1: <20000   3963        0.1166 -0.731    42.9
2: 20000-26000   4594        0.0725 -0.208    52.7
3: 26000-32000   4800        0.0577  0.036    57.3
4: 32000-40000   5041        0.0512  0.163    59.7
5: 40000-50000   4004        0.0345  0.574    67.4
     6: 50000+   4200        0.0255  0.884    73.3
       missing   1398        0.0687 -0.153    53.8
          free   5700        0.0744 -0.236    49.7
         lease  11747        0.0668 -0.120    53.1
           own  10553        0.0438  0.326    66.2
          auto  11071        0.0557  0.073    58.7
      personal   9900        0.0690 -0.155    52.3
    renovation   7029        0.0528  0.130    60.3
```

**Step 4: scores and performance on the test set.** A high score signals a safe application: for the AUC, we switch to risk by changing the sign.

```python
s_te = G.score(te)
print("AUC", round(T.auc(y_te, -s_te), 4), " Gini", round(T.gini(y_te, -s_te), 4), " KS", round(T.ks(y_te, -s_te), 4))
print("score: min", round(s_te.min()), " median", round(np.median(s_te)), " max", round(s_te.max()))
```
<!--output-->
```text
AUC 0.7712  Gini 0.5425  KS 0.4058
score: min 442  median 583  max 659
```

**Step 5: checking the PDO.** If the scaling is right, the observed log-odds are an affine function of the score with slope $1/\text{factor}$: let us group the test set into twenty score bands, compute the observed log-odds (goods against bads) and run a regression.

```python
g = pd.DataFrame({"s": s_te, "y": y_te}); g["q"] = pd.qcut(g["s"], 20, labels=False)
t = g.groupby("q").agg(s=("s", "mean"), bads=("y", "sum"), n=("y", "size"))
t["log_odds"] = np.log((t["n"] - t["bads"] + 0.5) / (t["bads"] + 0.5))
slope = np.polyfit(t["s"], t["log_odds"], 1)[0]
print("observed slope", round(slope, 4), " expected slope 1/factor =", round(1 / G.factor, 4))
print("points to double the odds, observed:", round(np.log(2) / slope, 1), "(target PDO: 20)")
```
<!--output-->
```text
observed slope 0.0336  expected slope 1/factor = 0.0347
points to double the odds, observed: 20.7 (target PDO: 20)
```

*Your turn.* (a) Redo the scorecard with a base of 650 points for odds of 30 to 1 and a PDO of 40: does the performance change? (b) Remove the three features with the lowest IV: what does the AUC lose?

### Application 1.2 — Reject inference (section 1.1.7)

**Goal.** Measure the bias of a scorecard built only on accepted applicants, then test a correction by **parceling** (labels imputed to the declined), comparing it with what full observation would have given (which we have here, by construction).

**Step 1: the acceptance policy.** We decline debt ratios above 50% and customers with more than one incident.

```python
def accepted(d):
    return (d["debt_ratio"] <= 0.5) & (d["incidents_12m"] <= 1)
ok = accepted(tr)
print("share accepted:", round(ok.mean(), 3), " default rate, accepted:", round(tr.loc[ok, "default_12m"].mean(), 4),
      " default rate, declined (unknown in practice):", round(tr.loc[~ok, "default_12m"].mean(), 4))
```
<!--output-->
```text
share accepted: 0.885  default rate, accepted: 0.0449  default rate, declined (unknown in practice): 0.1738
```

**Step 2: a scorecard on accepted applicants only**, measured on all the applicants of the test set.

```python
Ga = T.Scorecard(tr[ok])
def results(G_, name):
    return {"scorecard": name, "AUC (all)": round(T.auc(y_te, -G_.score(te)), 4), "announced PD": round(float(G_.predicted_pd(te).mean()), 4)}
res = [results(T.Scorecard(tr), "all applicants (oracle)"), results(Ga, "accepted only")]
```

**Step 3: parceling.** We score the declined applicants with the scorecard of the accepted ones, we impute to them a label drawn at random with probability $\min(1,\ m\times\text{announced PD})$, where $m$ is a prudence coefficient (we test 1 and 2), then we rebuild the scorecard on accepted + labeled declined applicants.

```python
rng = np.random.default_rng(0)
p_rej = Ga.predicted_pd(tr[~ok])
for m in (1, 2):
    aug = tr.copy()
    aug.loc[~ok, "default_12m"] = (rng.random((~ok).sum()) < np.minimum(1, m * p_rej)).astype(int)
    res.append(results(T.Scorecard(aug), f"parceling, coefficient {m}"))
print(pd.DataFrame(res).to_string(index=False)); print("actual default rate of the test set:", round(y_te.mean(), 4))
```
<!--output-->
```text
               scorecard  AUC (all)  announced PD
 all applicants (oracle)     0.7712        0.0593
           accepted only     0.7156        0.0439
parceling, coefficient 1     0.7198        0.0439
parceling, coefficient 2     0.7634        0.0494
actual default rate of the test set: 0.0597
```

*Your turn.* Which value of $m$ brings the announced PD closest to the actual default rate? Why can't you choose it this way in practice?

### Application 1.3 — Three models, one verdict (section 1.2)

**Goal.** Compare the scorecard, the raw logistic regression and monotonic boosting, with uncertainty, calibration and reasons for refusal.

**Step 1: the three models** (same data, no tuning on the test set).

```python
import lightgbm as lgb
def raw(d):
    X = d[["age", "annual_income", "job_tenure", "amount", "term_months", "debt_ratio", "incidents_12m", "relationship_years"]].copy()
    for k in ["annual_income", "job_tenure"]:
        X[k + "_missing"] = X[k].isna().astype(int)
    return pd.concat([X, pd.get_dummies(d[["housing", "purpose"]]).astype(int)], axis=1)
Xb_tr, Xb_te = raw(tr), raw(te)
med = Xb_tr.median(); mu, sd = Xb_tr.fillna(med).mean(), Xb_tr.fillna(med).std()
p_lr = LogisticRegression(max_iter=3000).fit((Xb_tr.fillna(med) - mu) / sd, y_tr).predict_proba((Xb_te.fillna(med) - mu) / sd)[:, 1]
signs = {"debt_ratio": 1, "incidents_12m": 1, "annual_income": -1, "job_tenure": -1, "relationship_years": -1}
gbm = lgb.LGBMClassifier(n_estimators=300, learning_rate=0.03, num_leaves=8, min_child_samples=200, subsample=0.8, subsample_freq=1,
                         colsample_bytree=0.8, monotone_constraints=[signs.get(c, 0) for c in Xb_tr.columns], random_state=0, verbose=-1).fit(Xb_tr, y_tr)
p_gbm = gbm.predict_proba(Xb_te)[:, 1]
r_card = -T.Scorecard(tr).score(te)
print({k: round(T.auc(y_te, v), 4) for k, v in {"logistic": p_lr, "scorecard": r_card, "monotonic boosting": p_gbm}.items()})
```
<!--output-->
```text
{'logistic': 0.7618, 'scorecard': 0.7712, 'monotonic boosting': 0.7737}
```

**Step 2: separate and paired intervals.**

```python
for name, v in {"logistic": p_lr, "scorecard": r_card, "monotonic boosting": p_gbm}.items():
    print(name, np.round(T.bootstrap_auc(y_te, v, 300), 3))
for a, b, na, nb in [(r_card, p_lr, "scorecard", "logistic"), (r_card, p_gbm, "scorecard", "boosting")]:
    m_, ci = T.bootstrap_auc_diff(y_te, a, b, 300, 1)
    print(f"AUC {na} - AUC {nb}: {m_:+.4f}  [{ci[0]:+.4f}, {ci[1]:+.4f}]")
```
<!--output-->
```text
logistic [0.743 0.78 ]
scorecard [0.751 0.791]
monotonic boosting [0.754 0.791]
AUC scorecard - AUC logistic: +0.0097  [+0.0009, +0.0182]
AUC scorecard - AUC boosting: -0.0022  [-0.0089, +0.0040]
```

**Step 3: calibration by decile** (probabilities announced by boosting and by the logistic regression, against the observed default rate), and the Brier score.

```python
from sklearn.metrics import brier_score_loss
cal = pd.DataFrame({"logistic": p_lr, "boosting": p_gbm, "default": y_te})
cal["group"] = pd.qcut(cal["boosting"], 10, labels=False) + 1
print(cal.groupby("group").mean().round(4).to_string())
print({k: round(brier_score_loss(y_te, v), 5) for k, v in {"logistic": p_lr, "boosting": p_gbm}.items()})
```
<!--output-->
```text
       logistic  boosting  default
group                             
1        0.0082    0.0075   0.0092
2        0.0146    0.0130   0.0192
3        0.0205    0.0177   0.0175
4        0.0271    0.0231   0.0225
5        0.0346    0.0296   0.0258
6        0.0431    0.0379   0.0450
7        0.0554    0.0493   0.0508
8        0.0716    0.0665   0.0675
9        0.1036    0.1004   0.1000
10       0.2185    0.2523   0.2392
{'logistic': 0.05041, 'boosting': 0.04997}
```

*Your turn.* (a) Recalibrate the boosting model with a logistic regression on its output (Volume III, section 5.2) on a separate sample, and compare the Brier scores. (b) Impose monotonicity in age on the boosting model too: what happens, and why is it a mistake?

### Application 1.4 — Performance, cutoff and stability (section 1.3)

**Goal.** Choose an acceptance cutoff **by profit**, compute a PSI and see that the binomial test rejects a correct PD when defaults are correlated.

**Step 1: the profit of a cutoff.** Assumptions of the exercise (illustrative): a good loan brings in a margin of \$450, a default costs a net loss of \$4,000. For each score cutoff, the expected profit is the sum, over the accepted applications, of the margin on the goods minus the loss on the bads.

```python
G = T.Scorecard(tr); s_te = G.score(te)
cutoffs = np.arange(500, 640, 10)
profit = [(450 * ((y_te == 0) & (s_te >= c)).sum() - 4000 * ((y_te == 1) & (s_te >= c)).sum()) / 1e3 for c in cutoffs]
tab = pd.DataFrame({"cutoff": cutoffs, "accepted (%)": [100 * (s_te >= c).mean() for c in cutoffs], "profit ($ thousand)": profit}).round(1)
print(tab.to_string(index=False))
print("best cutoff:", int(cutoffs[int(np.argmax(profit))]), "points")
```
<!--output-->
```text
 cutoff  accepted (%)  profit ($ thousand)
    500          98.9               2457.9
    510          98.0               2570.4
    520          96.8               2716.0
    530          94.7               2810.9
    540          91.2               2893.4
    550          85.7               2920.8
    560          78.3               2923.4
    570          67.6               2703.9
    580          53.9               2328.6
    590          39.0               1745.6
    600          24.3               1112.4
    610          12.5                599.4
    620           5.2                256.4
    630           1.7                 86.4
best cutoff: 560 points
```

**Step 2: the PSI.** Let us simulate a new population, younger and more indebted (a weighted draw from the test set), and compare.

```python
w = np.exp(1.2 * (te["age"] < 30) + 0.8 * (te["debt_ratio"] > 0.4)); w = w / w.sum()
nv = te.sample(6000, replace=True, weights=w, random_state=3)
print("PSI score:", round(T.psi(G.score(tr), G.score(nv), 10), 3), " PSI age:", round(T.psi(tr["age"], nv["age"], 10), 3),
      " observed default:", round(nv["default_12m"].mean(), 4), " announced PD:", round(float(G.predicted_pd(nv).mean()), 4))
```
<!--output-->
```text
PSI score: 0.129  PSI age: 0.246  observed default: 0.0893  announced PD: 0.0873
```

**Step 3: the binomial test and correlation.** We simulate a portfolio of 20,000 loans whose **true** PD is 3%, with a common factor (asset correlation $\rho$, Vasicek model): the conditional PD is

$$\Phi\bigl((\Phi^{-1}(0.03)-\sqrt\rho\,Z)/\sqrt{1-\rho}\bigr),$$

with $Z$ Gaussian. We count the rejections of the binomial test at the 5% level.

```python
from scipy.stats import binomtest, norm
rng = np.random.default_rng(0)
for rho in (0.0, 0.01, 0.03):
    rej = 0
    for _ in range(1000):
        pc = norm.cdf((norm.ppf(0.03) - np.sqrt(rho) * rng.normal()) / np.sqrt(1 - rho))
        rej += binomtest(int(rng.binomial(20000, pc)), 20000, 0.03).pvalue < 0.05
    print(f"correlation {rho:.2f}: the test wrongly rejects {rej / 1000:.1%} of the portfolios")
```
<!--output-->
```text
correlation 0.00: the test wrongly rejects 5.1% of the portfolios
correlation 0.01: the test wrongly rejects 73.4% of the portfolios
correlation 0.03: the test wrongly rejects 84.4% of the portfolios
```

*Your turn.* Plot the profit against the cutoff (with a step of 2 points) if the loss on a default goes from \$4,000 to \$6,000: does the optimal cutoff go up or down?

### Application 1.5 — WOE, IV and monotonic merging (section 1.4)

**Goal.** Learn to look at a binning: monotonic merging, development IV against test IV, effect of a forced binning on performance.

**Step 1: monotonic merging** on four features (expected direction: the risk decreases with the feature).

```python
for name in ("annual_income", "relationship_years", "job_tenure", "age"):
    b, n, m = T.monotonic_merge(tr[name], y_tr, 10, -1)
    print(f"{name:20s} {len(b):2d} bins, IV {T.partition_iv(n, m):.3f}, rate (%) {np.round(100 * m / n, 1)}")
```
<!--output-->
```text
annual_income         9 bins, IV 0.267, rate (%) [13.2  8.1  7.6  5.7  5.7  4.4  3.7  3.1  2.2]
relationship_years    9 bins, IV 0.054, rate (%) [8.2 7.  6.7 6.3 6.  5.5 5.3 4.6 3.5]
job_tenure            7 bins, IV 0.262, rate (%) [10.2  8.6  6.6  5.3  4.6  3.2  2.8]
age                   5 bins, IV 0.127, rate (%) [13.4  6.3  5.8  5.1  5. ]
```

**Step 2: noise.** The IV of a feature with no link at all to default grows with the number of bins; on the test set, it should not.

```python
rng = np.random.default_rng(0)
noise_tr, noise_te = rng.normal(size=len(tr)), rng.normal(size=len(te))
def iv_dev_test(x, y, x2, y2, k):
    q = np.unique(np.quantile(x, np.linspace(0, 1, k + 1)[1:-1])); i = np.searchsorted(q, x, side="right")
    n = np.bincount(i, minlength=len(q) + 1); m = np.bincount(i, weights=y, minlength=len(q) + 1)
    g = n - m; pg = (g + .5) / (g.sum() + .5 * len(n)); pb = (m + .5) / (m.sum() + .5 * len(n)); woe = np.log(pg / pb)
    j = np.searchsorted(q, x2, side="right"); n2 = np.bincount(j, minlength=len(q) + 1); m2 = np.bincount(j, weights=y2, minlength=len(q) + 1); g2 = n2 - m2
    return round(T.partition_iv(n, m), 4), round(float(((g2 / g2.sum() - m2 / m2.sum()) * woe).sum()), 4)
for k in (3, 10, 30, 100):
    print(k, "bins (noise): development IV, test IV =", iv_dev_test(noise_tr, y_tr, noise_te, y_te, k))
```
<!--output-->
```text
3 bins (noise): development IV, test IV = (0.0001, 0.0008)
10 bins (noise): development IV, test IV = (0.0022, 0.0008)
30 bins (noise): development IV, test IV = (0.0194, -0.0025)
100 bins (noise): development IV, test IV = (0.0553, -0.0155)
```

**Step 3: does forcing age to be monotonic cost performance?** We replace the age bins with those of the monotonic merging (lower edges returned by `monotonic_merge`) and recompute the test AUC. The edges of the module are **restored** afterwards.

```python
import copy
E0 = copy.deepcopy(T.EDGES)
b_age, _, _ = T.monotonic_merge(tr["age"], y_tr, 10, -1)
base = T.auc(y_te, -T.Scorecard(tr).score(te))
T.EDGES["age"] = list(b_age) + [np.inf]
forced = T.auc(y_te, -T.Scorecard(tr).score(te))
T.EDGES.clear(); T.EDGES.update(E0)
print("age edges forced to be monotonic:", np.round(b_age[1:], 0), "\ntest AUC, hand-made bins:", round(base, 4), " monotonic bins:", round(forced, 4))
```
<!--output-->
```text
age edges forced to be monotonic: [26. 32. 36. 39.] 
test AUC, hand-made bins: 0.7712  monotonic bins: 0.7668
```

*Your turn.* Make the same comparison for income (where monotonicity is justified) and for the debt ratio.

### Application 1.6 — LGD and CCF (section 1.5)

**Goal.** Model the LGD (four models) and the CCF, then compute an exposure.

**Step 1: the distribution and the segments.**

```python
lg = pd.read_csv("data/recoveries.csv")
print(lg["realized_lgd"].describe().round(3).to_string())
print(lg.groupby("security")["realized_lgd"].agg(["mean", "count"]).round(3).to_string())
print("zero losses:", round((lg["realized_lgd"] == 0).mean(), 3), " losses > 95%:", round((lg["realized_lgd"] > 0.95).mean(), 3))
```
<!--output-->
```text
count    6000.000
mean        0.459
std         0.342
min         0.000
25%         0.124
50%         0.450
75%         0.772
max         1.000
                     mean  count
security                        
none                0.609   2993
personal_guarantee  0.269   1852
pledge              0.373   1155
zero losses: 0.12  losses > 95%: 0.091
```

**Step 2: four models** (mean, linear, fractional, two steps), on 70% of the loans, judged on 30%.

```python
from sklearn.model_selection import train_test_split
ltr, lte = train_test_split(lg, test_size=0.3, random_state=1)
def design(d): return pd.get_dummies(d[["security", "purpose"]], drop_first=True).astype(float).assign(ead=np.log(d["ead"]) - 9)
Xl = sm.add_constant(design(ltr)); Xt = sm.add_constant(design(lte)).reindex(columns=Xl.columns); yl = lte["realized_lgd"].values
p_ols = np.clip(sm.OLS(ltr["realized_lgd"], Xl).fit().predict(Xt), 0, 1)
p_fr = sm.GLM(ltr["realized_lgd"], Xl, family=sm.families.Binomial()).fit().predict(Xt)
pz = sm.Logit((ltr["realized_lgd"] == 0).astype(int), Xl).fit(disp=0).predict(Xt)
pos = ltr[ltr["realized_lgd"] > 0]
p_2 = (1 - pz) * sm.GLM(pos["realized_lgd"], Xl.loc[pos.index], family=sm.families.Binomial()).fit().predict(Xt)
r2 = lambda p: 1 - np.sum((p - yl) ** 2) / np.sum((yl - yl.mean()) ** 2)
for name, p in [("mean", np.full(len(yl), ltr["realized_lgd"].mean())), ("linear", p_ols), ("fractional", p_fr), ("two steps", p_2)]:
    print(f"{name:12s} absolute error {np.mean(np.abs(p - yl)):.4f}   R² {r2(np.asarray(p)):.4f}")
```
<!--output-->
```text
mean         absolute error 0.3063   R² -0.0003
linear       absolute error 0.2591   R² 0.2165
fractional   absolute error 0.2591   R² 0.2163
two steps    absolute error 0.2591   R² 0.2163
```

**Step 3: the CCF and the exposure.**

```python
rv = pd.read_csv("data/revolving_defaults.csv"); rv["util"] = rv["drawn_12m_before"] / rv["limit"]
print(rv.groupby(pd.qcut(rv["util"], 5))["observed_ccf"].mean().round(3).to_string())
ccf = rv["observed_ccf"].mean()
ead = rv["drawn_12m_before"] + ccf * (rv["limit"] - rv["drawn_12m_before"])
print(f"mean CCF {ccf:.3f} | actual EAD ${rv['ead'].sum() / 1e6:.1f}M | EAD by CCF ${ead.sum() / 1e6:.1f}M | drawn amounts only ${rv['drawn_12m_before'].sum() / 1e6:.1f}M")
```
<!--output-->
```text
util
(0.00441, 0.214]    0.495
(0.214, 0.328]      0.443
(0.328, 0.441]      0.414
(0.441, 0.577]      0.357
(0.577, 0.966]      0.299
mean CCF 0.402 | actual EAD $23.8M | EAD by CCF $23.4M | drawn amounts only $14.5M
```

*Your turn.* Estimate an LGD by **segment** (security × purpose) and compare its error with that of the models: what do you conclude about the value of more complicated models?

### Application 1.7 — IFRS 9 expected loss (section 1.5)

**Goal.** Compute the stages and the expected loss of a portfolio, check one loan by hand, then measure the sensitivity to the transfer rules and to the scenarios.

**Step 1: stages and expected loss by stage.**

```python
pf = pd.read_csv("data/ifrs9_portfolio.csv")
pf["stage"] = T.ifrs9_stage(pf); pf["ecl"] = T.ifrs9_ecl(pf, pf["stage"].values)
t = pf.groupby("stage").agg(loans=("ead", "size"), ead_M=("ead", lambda s: s.sum() / 1e6), ecl_M=("ecl", lambda s: s.sum() / 1e6))
t["coverage_%"] = 100 * t["ecl_M"] / t["ead_M"]
print(t.round(2).to_string()); print("total ECL ($M):", round(t["ecl_M"].sum(), 2))
```
<!--output-->
```text
       loans   ead_M  ecl_M  coverage_%
stage                                  
1      16607  251.65   2.92        1.16
2       2923   43.43   1.78        4.09
3        470    7.32   2.89       39.48
total ECL ($M): 7.59
```

**Step 2: checking one loan by hand.** Let us take a stage 2 loan and recompute its lifetime loss: the sum over the years $t$ of

$$(1-h)^{t-1}h\times\text{LGD}\times\text{EAD}_t/(1+r)^{t-0.5},\qquad\text{with }\text{EAD}_t=\text{EAD}\,(1-(t-0.5)/T)$$

and a pro rata share for the last year.

```python
p1 = pf[pf["stage"] == 2].iloc[0]
h, lgd, E, r, M_ = p1["current_pd"], p1["estimated_lgd"], p1["ead"], p1["effective_rate"], p1["residual_maturity"]     # M_: maturity T
tot = 0.0
for t_ in range(1, int(np.ceil(M_)) + 1):
    frac = min(1, M_ - (t_ - 1)); e_t = E * max(0, 1 - (t_ - 0.5) / M_)
    tot += (1 - h) ** (t_ - 1) * h * frac * lgd * e_t / (1 + r) ** (t_ - 0.5)
print("by hand:", round(tot, 2), "| function:", round(float(p1["ecl"]), 2), "| (h, LGD, EAD, r, T) =", tuple(float(v) for v in (h, lgd, E, r, M_)))
```
<!--output-->
```text
by hand: 49.18 | function: 49.18 | (h, LGD, EAD, r, T) = (0.04207, 0.243, 7610.0, 0.0342, 1.4)
```

**Step 3: sensitivity to the threshold for a significant increase in risk.**

```python
rows = []
for threshold in (2.0, 2.5, 3.0, 4.0):
    st = T.ifrs9_stage(pf, ratio_threshold=threshold)
    rows.append((threshold, int((st == 2).sum()), T.ifrs9_ecl(pf, st).sum() / 1e6))
print(pd.DataFrame(rows, columns=["PD ratio threshold", "loans in stage 2", "ECL ($M)"]).round(2).to_string(index=False))
```
<!--output-->
```text
 PD ratio threshold  loans in stage 2  ECL ($M)
                2.0              4431      7.90
                2.5              2923      7.59
                3.0              2174      7.40
                4.0              1489      7.23
```

**Step 4: scenarios.** We translate three macroeconomic scenarios into PD multipliers with a regression of the logit of the default rate on the economy (80 quarters of historical data).

```python
mac = pd.read_csv("data/macro_default_rates.csv"); mac["logit"] = np.log(mac["default_rate"] / (1 - mac["default_rate"]))
mod = sm.OLS(mac["logit"], sm.add_constant(mac[["gdp_growth", "unemployment", "housing_change"]])).fit()
sc = {"central": (1.4, 8.2, 0.6), "adverse": (-1.0, 9.5, -2.5), "favorable": (2.4, 7.4, 2.5)}; weights = {"central": .5, "adverse": .3, "favorable": .2}
rates = {k: 1 / (1 + np.exp(-(mod.params["const"] + v[0] * mod.params["gdp_growth"] + v[1] * mod.params["unemployment"] + v[2] * mod.params["housing_change"]))) for k, v in sc.items()}
ecl = {k: T.ifrs9_ecl(pf, pf["stage"].values, mult=rates[k] / rates["central"]).sum() / 1e6 for k in sc}
for k in sc: print(f"{k:12s} default rate {100 * rates[k]:5.2f}%   ECL ${ecl[k]:.2f}M")
print(f"weighted ECL: ${sum(weights[k] * ecl[k] for k in sc):.2f}M")
```
<!--output-->
```text
central      default rate  2.61%   ECL $7.59M
adverse      default rate 10.51%   ECL $19.89M
favorable    default rate  1.29%   ECL $5.27M
weighted ECL: $10.82M
```

*Your turn.* What does the weighted ECL become with weights of 40 / 40 / 20? And what if the adverse scenario tips into stage 2 all the loans at least 15 days past due (use `past_due_2=15`)?

### Application 1.8 — Migration matrix (section 1.6)

**Goal.** Estimate the transition matrix, measure its uncertainty, see the effect of the economy, compute PDs over several years and check by simulation.

**Step 1: the counts and the cohort matrix.**

```python
panel = pd.read_csv("data/ratings_panel.csv"); P_true = risk_data5.true_matrix()
N = T.count_transitions(panel); M = T.cohort_matrix(N)
print(pd.DataFrame(N, index=range(1, 8), columns=["withdrawn"] + list(range(1, 8)) + ["default"]).to_string())
print("estimated PD (%):", np.round(100 * M[:, 7], 2), "\ntrue PD      (%):", np.round(100 * P_true[:, 7], 2))
```
<!--output-->
```text
   withdrawn     1     2     3     4     5     6    7  default
1         96  2150   205    29     1     2     0    0        1
2        280   254  5669   447    91    31    16    6        6
3        404    55   605  8401   625   174    46   26       23
4        390    26    91   653  7770   650   163   75       55
5        215     2     8    56   416  4179   439  141      109
6        115     0     5     3    44   174  1977  279      186
7         37     0     0     0     5    20    87  702      387
estimated PD (%): [ 0.04  0.09  0.23  0.58  2.04  6.97 32.22] 
true PD      (%): [ 0.1  0.1  0.2  0.5  1.7  5.9 28.3]
```

**Step 2: a confidence interval by bootstrapping the borrowers.**

```python
C = np.zeros((5000, 7, 9), dtype=np.int32)
np.add.at(C, (panel["borrower_id"].values - 1, panel["start_rating"].values - 1, panel["end_rating"].values), 1)
rng = np.random.default_rng(0)
sim = []
for _ in range(200):
    Nb = C[rng.integers(0, 5000, 5000)].sum(axis=0); sim.append((Nb[:, 8] / Nb[:, 1:].sum(axis=1)))
lo, hi = np.percentile(sim, [2.5, 97.5], axis=0)
print(pd.DataFrame({"estimated PD": M[:, 7], "low": lo, "high": hi}, index=range(1, 8)).round(4).to_string())
```
<!--output-->
```text
   estimated PD     low    high
1        0.0004  0.0000  0.0013
2        0.0009  0.0003  0.0020
3        0.0023  0.0015  0.0033
4        0.0058  0.0044  0.0074
5        0.0204  0.0167  0.0245
6        0.0697  0.0614  0.0800
7        0.3222  0.2941  0.3462
```

**Step 3: calm against recession.**

```python
calm = T.cohort_matrix(T.count_transitions(panel, [0, 1, 2, 3, 8, 9])); rec = T.cohort_matrix(T.count_transitions(panel, [5, 6]))
print(pd.DataFrame({"calm PD (%)": 100 * calm[:, 7], "recession PD (%)": 100 * rec[:, 7]}, index=range(1, 8)).round(2).to_string())
```
<!--output-->
```text
   calm PD (%)  recession PD (%)
1         0.07              0.00
2         0.08              0.08
3         0.13              0.49
4         0.45              1.11
5         1.39              4.71
6         4.95             14.07
7        24.49             51.55
```

**Step 4: 5-year PD, by matrix power and by simulation.** We simulate 20,000 paths per starting rating with the estimated matrix and count the defaults within five years.

```python
M_abs = np.vstack([M, np.r_[np.zeros(7), 1.0]]); PD_5 = np.linalg.matrix_power(M_abs, 5)[:7, 7]
rng = np.random.default_rng(1); cum = np.cumsum(M_abs, axis=1); sim5 = []
for rating in range(7):
    state = np.full(20000, rating)
    for _ in range(5):
        state = (rng.random(20000)[:, None] > cum[state]).sum(axis=1).clip(max=7)
    sim5.append((state == 7).mean())
print(pd.DataFrame({"matrix power": PD_5, "simulation": sim5}, index=range(1, 8)).round(4).to_string())
```
<!--output-->
```text
   matrix power  simulation
1        0.0037      0.0028
2        0.0120      0.0118
3        0.0270      0.0282
4        0.0649      0.0663
5        0.1696      0.1699
6        0.3926      0.3944
7        0.7648      0.7607
```

*Your turn.* Estimate the matrix on the **first five years** only, then predict the defaults observed in the two recession years that follow (years 5 and 6): how badly is the prediction misled by the economy?

## Exercises

### Exercise 1.1 ⭐ — Points scale (section 1.1.5)
A lender sets a score of **650 points for odds of 30 to 1** and a **PDO of 40**. (a) Compute the factor and the offset. (b) What score corresponds to odds of 120 to 1? (c) What probability of default corresponds to a score of 600?

### Exercise 1.2 ⭐ — WOE and IV by hand (section 1.1.4)
A feature has three bins. Bin A: 4,000 goods, 40 bads; bin B: 5,000 goods, 150 bads; bin C: 1,000 goods, 110 bads. Compute the WOE of each bin and the IV of the feature (without smoothing). What do you conclude about the usual reading of the IV?

### Exercise 1.3 ⭐⭐ — Windows and data leakage (section 1.1.2)
(a) Classify as "allowed" or "forbidden" for an origination score: age at application, the number of late payments on the loan in its first six months, declared income, the number of payment incidents in the twelve months before the application, the account balance six months after origination, the purpose of the loan. (b) A loan is observed for only six months instead of twelve: if the risk of default is spread uniformly over the twelve months, what default rate do we measure? Check by simulation.

### Exercise 1.4 ⭐ — Expected loss and minimum rate (section 1.5)
A loan of \$8,000 has a one-year PD of 4% and an LGD of 50%. (a) What is its expected loss over the year? (b) By how many percentage points must the refinancing cost be increased to cover it, at constant exposure? (c) If the actual LGD is 61% (a loan with no security), what does the increase become?

### Exercise 1.5 ⭐⭐ — Monotonicity constraints (section 1.2.4)
Train a free boosting model and a monotonic one (see application 1.3), then compute, on a grid of debt ratios from 0.05 to 0.95, the predicted probability for a "median" application by varying only this ratio. Count the **reversals** (places where the probability falls when the ratio rises) for each model.

### Exercise 1.6 ⭐ — AUC by counting (section 1.3.1)
Eight applications, with their risk score and their outcome: (0.95, B), (0.85, G), (0.70, B), (0.65, G), (0.55, B), (0.40, G), (0.30, G), (0.10, G) (B = bad, G = good). Compute the AUC by counting pairs, the Gini, then the KS by hand.

### Exercise 1.7 ⭐⭐ — The Gini does not depend on the proportion of bads (section 1.3.2)
Simulate Gaussian scores (mean 0 for the goods, 1 for the bads, standard deviation 1) with a proportion of bads $\pi=2\%$ then $30\%$. Compute the AUC, then the accuracy ratio from the area under the CAP, and compare with $2\,\text{AUC}-1$.

### Exercise 1.8 ⭐⭐ — PSI by hand (section 1.3.6)
The distribution of the score over four classes was (30%, 30%, 25%, 15%) at development and is (20%, 25%, 30%, 25%) today. Compute the PSI and interpret it with the usual benchmarks. Which class contributes the most?

### Exercise 1.9 ⭐ — IV with a bin that has no bads (section 1.4.4)
A bin contains 300 goods and 0 bads; the sample has 20,000 goods and 400 bads. What is its WOE without smoothing? With a smoothing of half an observation per bin (the feature has five bins)? What rule should we adopt?

### Exercise 1.10 ⭐⭐ — IV of a noise feature (section 1.4.2)
Repeat 30 times the experiment of a pure noise feature cut into 50 equal-count bins. Give the mean and the maximum of the development IV. From this result, propose a **threshold** below which the IV of a 50-bin feature proves nothing.

### Exercise 1.11 ⭐ — Expected loss of a loan (section 1.5.4)
A loan of \$20,000 has an annual PD of 2%, an LGD of 40%, a residual maturity of 3 years and an effective rate of 5%. (a) 12-month expected loss (stage 1) with mid-year discounting. (b) Lifetime loss (stage 2) with a linearly amortizing exposure ($\text{EAD}_t=\text{EAD}\,(1-(t-0.5)/T)$) and mid-year discounting. (c) Ratio of the two.

### Exercise 1.12 ⭐⭐ — The cliff effect (section 1.5.4)
On `ifrs9_portfolio.csv`, vary the **past-due threshold of stage 2** (15, 30, 45, 60 days, with the PD ratio at 2.5) and measure the number of loans in stage 2 and the total expected loss. How sensitive is the provision to this convention?

### Exercise 1.13 ⭐ — A three-state matrix (section 1.6.4)
Three states: A (healthy), B (on watch), D (absorbing default). Each year: A→A 0.90, A→B 0.08, A→D 0.02; B→A 0.10, B→B 0.75, B→D 0.15. Compute by hand the 2-year then the 3-year PD of A and of B, and check with `numpy`.

### Exercise 1.14 ⭐⭐⭐ — Chapman–Kolmogorov and the economy (section 1.6.5)
On `ratings_panel.csv`, compare, for each starting rating, the observed probability of default **within two years** (rating at the start of year $t$, default before the end of $t+1$, observed directly on the borrowers followed for two years) with the one given by $P^2$ of the estimated matrix. Why is the gap not zero? Start again, computing $P^2$ with separate *calm* and *recession* matrices and weighting by the frequency of these years.

## Solutions

### Solution 1.1
(a) $\text{factor}=40/\ln2=57.71$; $\text{offset}=650-57.71\times\ln30=650-196.28=453.72$. (b) $453.72+57.71\times\ln120=453.72+276.28=730$: we can check it without a calculation, since $120=30\times4$ is two doublings of the odds, that is, $650+2\times40=730$. (c) $\text{odds}=\exp((600-453.72)/57.71)=\exp(2.535)=12.6$; $\text{PD}=1/(1+12.6)=7.3\%$.

```python
f = 40 / np.log(2); d = 650 - f * np.log(30)
print(round(f, 2), round(d, 2), round(d + f * np.log(120), 1), round(1 / (1 + np.exp((600 - d) / f)), 4))
```
<!--output-->
```text
57.71 453.72 730.0 0.0735
```

### Solution 1.2
Totals: 10,000 goods, 300 bads.

- Bin A: $g=0.40$, $b=40/300=0.1333$, WOE $=\ln(0.40/0.1333)=\ln3=1.099$.
- Bin B: $g=0.50$, $b=0.50$, WOE $=0$.
- Bin C: $g=0.10$, $b=110/300=0.3667$, WOE $=\ln(0.2727)=-1.299$.

$$\text{IV}=(0.40-0.1333)\times1.099+0+(0.10-0.3667)\times(-1.299)=0.293+0.346=0.639.$$

Above 0.5: the reading is "suspicious" or, here, simply a **very** discriminating feature; we first check whether it is known on the application date.

```python
n = np.array([[4000, 40], [5000, 150], [1000, 110]]); g = n[:, 0] / n[:, 0].sum(); b = n[:, 1] / n[:, 1].sum()
print(np.round(np.log(g / b), 3), round(float(((g - b) * np.log(g / b)).sum()), 3))
```
<!--output-->
```text
[ 1.099  0.    -1.299] 0.639
```

### Solution 1.3
(a) **Allowed**: age at application, declared income, incidents in the twelve months **before** the application, purpose. **Forbidden**: late payments on the loan in its first six months and the account balance six months after origination (both later than the application). (b) If default is spread uniformly over the twelve months, observing six months reveals only **half** of the defaults: we measure about $0.5\times$ the true rate; with a rate of 6%, we read 3%, and we take for "goods" some loans that will default later.

```python
rng = np.random.default_rng(0); n = 200000
moment = np.where(rng.random(n) < 0.06, rng.uniform(0, 12, n), np.inf)           # date of default (months), ∞ = no default
print("rate over 12 months:", round(float((moment <= 12).mean()), 4), " rate over 6 months:", round(float((moment <= 6).mean()), 4))
```
<!--output-->
```text
rate over 12 months: 0.0598  rate over 6 months: 0.0299
```

### Solution 1.4
(a) $0.04\times0.5\times8{,}000=160$ dollars. (b) $160/8{,}000=2\%$ of the exposure: an increase of **2 percentage points** in the rate (at constant exposure over the year). (c) With an LGD of 61%: $0.04\times0.61=2.44\%$, that is, 0.44 point more: using the average LGD of 50% underprices loans with no security.

### Solution 1.5
```python
d_med = {c: (te[c].median() if pd.api.types.is_numeric_dtype(te[c]) else te[c].mode()[0]) for c in te.columns if c not in ("loan_id", "default_12m")}
dti_grid = np.arange(0.05, 0.96, 0.01)
ref = pd.DataFrame([d_med] * len(dti_grid)); ref["debt_ratio"] = dti_grid
signs = {"debt_ratio": 1, "incidents_12m": 1, "annual_income": -1, "job_tenure": -1, "relationship_years": -1}
def raw(d_):
    X = d_[["age", "annual_income", "job_tenure", "amount", "term_months", "debt_ratio", "incidents_12m", "relationship_years"]].copy()
    for k in ["annual_income", "job_tenure"]: X[k + "_missing"] = X[k].isna().astype(int)
    return pd.concat([X, pd.get_dummies(d_[["housing", "purpose"]]).astype(int)], axis=1)
Xa = raw(tr); mc = [signs.get(c, 0) for c in Xa.columns]
par = dict(n_estimators=300, learning_rate=0.03, num_leaves=8, min_child_samples=200, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, random_state=0, verbose=-1)
free = lgb.LGBMClassifier(**par).fit(Xa, y_tr); mono = lgb.LGBMClassifier(monotone_constraints=mc, **par).fit(Xa, y_tr)
Xr = raw(ref).reindex(columns=Xa.columns, fill_value=0)
for name, m in [("free", free), ("monotonic", mono)]:
    p = m.predict_proba(Xr)[:, 1]
    print(name, "reversals:", int((np.diff(p) < -1e-12).sum()), "out of", len(p) - 1, "steps; largest fall:", round(float(np.diff(p).min()), 5))
```
<!--output-->
```text
free reversals: 7 out of 90 steps; largest fall: -0.00166
monotonic reversals: 0 out of 90 steps; largest fall: 0.0
```
The monotonic boosting model has **no reversal**, by construction; the free one generally has a few: small local falls, accidents of the sample that we could not justify to a customer or an auditor.

### Solution 1.6
Bads: 0.95, 0.70, 0.55. Goods: 0.85, 0.65, 0.40, 0.30, 0.10. Pairs (3 × 5 = 15): 0.95 beats all 5 goods; 0.70 beats 0.65, 0.40, 0.30, 0.10, that is, 4 (not 0.85); 0.55 beats 0.40, 0.30, 0.10, that is, 3. The total is $5+4+3=12$ out of 15: AUC $=0.8$, Gini $=0.6$. KS: we sort by decreasing score; cumulative TPR and FPR: after 0.95: (1/3, 0); 0.85: (1/3, 1/5); 0.70: (2/3, 1/5); 0.65: (2/3, 2/5); 0.55: (1, 2/5); 0.40: (1, 3/5); … The largest difference TPR − FPR is $1-\frac25=0.6$ (after 0.55). KS $=0.6$.

```python
y = np.array([1, 0, 1, 0, 1, 0, 0, 0]); s = np.array([.95, .85, .70, .65, .55, .40, .30, .10])
print(T.auc(y, s), T.gini(y, s), T.ks(y, s))
```
<!--output-->
```text
0.8 0.6000000000000001 0.6
```

### Solution 1.7
```python
from sklearn.metrics import roc_auc_score
rng = np.random.default_rng(0)
for pi in (0.02, 0.30):
    n = 400000; y = (rng.random(n) < pi).astype(int); s = rng.normal(y, 1.0)
    o = np.argsort(-s); cap = np.cumsum(y[o]) / y.sum(); x = np.arange(1, n + 1) / n
    area = np.trapezoid(cap, x); ar = (area - 0.5) / ((1 - y.mean() / 2) - 0.5)
    print(f"π = {y.mean():.3f}  AUC {roc_auc_score(y, s):.4f}  2·AUC−1 {2 * roc_auc_score(y, s) - 1:.4f}  accuracy ratio {ar:.4f}")
```
<!--output-->
```text
π = 0.020  AUC 0.7600  2·AUC−1 0.5201  accuracy ratio 0.5201
π = 0.300  AUC 0.7587  2·AUC−1 0.5174  accuracy ratio 0.5174
```
Both accuracy ratios match $2\,\text{AUC}-1$ (≈ 0.52, since the theoretical AUC is $\Phi(1/\sqrt2)=0.760$), **whatever the proportion of bads**: this is the book's proof, checked.

### Solution 1.8
Contributions $(p_c-p_d)\ln(p_c/p_d)$, where $p_c$ is the current share and $p_d$ the development share:

- class 1: $(0.20-0.30)\ln(0.20/0.30)=(-0.10)(-0.405)=0.0405$;
- class 2: $(-0.05)\ln(0.25/0.30)=(-0.05)(-0.182)=0.0091$;
- class 3: $(0.05)\ln(0.30/0.25)=0.05\times0.182=0.0091$;
- class 4: $(0.10)\ln(0.25/0.15)=0.10\times0.511=0.0511$.

PSI $=0.1099$: above 0.10, a change **to examine**. Class 4 contributes the most (0.051, almost half): its share has gone from 15% to 25%, ten points of the population that have changed class.

```python
pc, pd_ = np.array([.20, .25, .30, .25]), np.array([.30, .30, .25, .15])
c = (pc - pd_) * np.log(pc / pd_); print(np.round(c, 4), round(float(c.sum()), 4))
```
<!--output-->
```text
[0.0405 0.0091 0.0091 0.0511] 0.1099
```

### Solution 1.9
Without smoothing: $b_j=0$, $\text{WOE}=\ln(g_j/0)=+\infty$: unusable (and the IV is infinite). With smoothing: $g=(300+0.5)/(20{,}000+0.5\times5)=0.015$; $b=0.5/(400+2.5)=0.00124$; $\text{WOE}=\ln(0.015/0.00124)=2.49$: finite, but **very large** and based on 300 observations without a single bad. The rule: smooth, but above all **merge** a bin that has no bads with its neighbor (or cap it), because the absence of bads in a finite sample does not prove that there never will be any (the "rule of three over n": zero defaults out of 300 is compatible with a true rate of up to 1%).

```python
g, b = 300.5 / 20002.5, 0.5 / 402.5; print(round(g, 4), round(b, 5), round(float(np.log(g / b)), 2))
```
<!--output-->
```text
0.015 0.00124 2.49
```

### Solution 1.10
```python
rng = np.random.default_rng(0); ivs = []
for _ in range(30):
    x = rng.normal(size=len(tr)); q = np.unique(np.quantile(x, np.linspace(0, 1, 51)[1:-1])); i = np.searchsorted(q, x, side="right")
    n = np.bincount(i, minlength=len(q) + 1); m = np.bincount(i, weights=y_tr, minlength=len(q) + 1); ivs.append(T.partition_iv(n, m))
print("IV of noise with 50 bins: mean", round(float(np.mean(ivs)), 4), " maximum", round(float(np.max(ivs)), 4))
```
<!--output-->
```text
IV of noise with 50 bins: mean 0.0299  maximum 0.0417
```
The development IV of pure noise with 50 bins is **0.030** on average, with a maximum of 0.042 over 30 repetitions: a 50-bin feature with an IV of 0.03 proves **nothing**. A reasonable threshold is around the maximum observed on noise (≈ 0.04 to 0.05), which an order of magnitude confirms: the IV of a noise feature with $k$ bins is about $(k-1)\,(1/B+1/G)$ (with $B$ bads and $G$ goods), here $49\times(1/1{,}671+1/26{,}329)\approx0.03$.

### Solution 1.11
(a) $0.02\times0.40\times20{,}000/1.05^{0.5}=160/1.0247=156.14$ dollars. (b) $h=0.02$; $\text{EAD}_1=20{,}000(1-0.5/3)=16{,}667$, $\text{EAD}_2=10{,}000$, $\text{EAD}_3=3{,}333$; marginal probabilities $0.02$, $0.0196$, $0.019208$; discount factors $1.05^{-0.5}=0.97590$, $1.05^{-1.5}=0.92943$, $1.05^{-2.5}=0.88517$. The terms:

- $0.02\times0.4\times16{,}667\times0.9759=130.12$;
- $0.0196\times0.4\times10{,}000\times0.92943=72.87$;
- $0.019208\times0.4\times3{,}333\times0.88517=22.67$.

The sum is $\approx225.66$ dollars. (c) Ratio $225.66/156.14=1.45$.

```python
d1 = pd.DataFrame({"current_pd": [0.02], "estimated_lgd": [0.40], "ead": [20000.0], "effective_rate": [0.05], "residual_maturity": [3.0]})
print(T.ifrs9_ecl(d1, np.array([1])), T.ifrs9_ecl(d1, np.array([2])))
```
<!--output-->
```text
[156.14401167] [225.65701242]
```

### Solution 1.12
```python
pf = pd.read_csv("data/ifrs9_portfolio.csv"); rows = []
for days in (15, 30, 45, 60):
    st = T.ifrs9_stage(pf, past_due_2=days); rows.append((days, int((st == 2).sum()), T.ifrs9_ecl(pf, st).sum() / 1e6))
print(pd.DataFrame(rows, columns=["past due (days)", "loans in stage 2", "ECL ($M)"]).round(2).to_string(index=False))
```
<!--output-->
```text
 past due (days)  loans in stage 2  ECL ($M)
              15              3195      7.62
              30              2923      7.59
              45              2768      7.57
              60              2618      7.55
```
Going from 30 to 15 days brings more loans into stage 2, hence into lifetime provisioning: the expected loss **rises** by 0.4% (\$7.62M against \$7.59M), and it falls by 0.5% when going from 30 to 60 days (\$7.55M). The sensitivity is **low** (less than 1%) because loans 15 to 60 days past due are few, and because other criteria (PD ratio, restructuring) already feed stage 2; it is much stronger for the **PD ratio threshold** (application 1.7, step 3: from \$7.23M to \$7.90M between thresholds of 4 and 2). The general conclusion stands: the provision depends on transfer **conventions** that must be documented and monitored.

### Solution 1.13
Matrix $P$ (A, B, D): [[0.90, 0.08, 0.02], [0.10, 0.75, 0.15], [0, 0, 1]].

At 2 years:

- $P^2_{A\to D}=0.90\times0.02+0.08\times0.15+0.02\times1=0.018+0.012+0.02=0.050$;
- $P^2_{B\to D}=0.10\times0.02+0.75\times0.15+0.15=0.002+0.1125+0.15=0.2645$;
- $P^2_{A\to A}=0.90^2+0.08\times0.10=0.818$ and $P^2_{A\to B}=0.90\times0.08+0.08\times0.75=0.132$;
- $P^2_{B\to A}=0.10\times0.90+0.75\times0.10=0.165$ and $P^2_{B\to B}=0.10\times0.08+0.75^2=0.5705$.

At 3 years:

- $P^3_{A\to D}=0.818\times0.02+0.132\times0.15+0.050=0.01636+0.0198+0.050=0.0862$;
- $P^3_{B\to D}=0.165\times0.02+0.5705\times0.15+0.2645=0.0033+0.0856+0.2645=0.3534$.

```python
P = np.array([[.90, .08, .02], [.10, .75, .15], [0, 0, 1.0]])
for n in (2, 3): print(n, np.round(np.linalg.matrix_power(P, n)[:2, 2], 4))
```
<!--output-->
```text
2 [0.05   0.2645]
3 [0.0862 0.3534]
```

### Solution 1.14
```python
panel = pd.read_csv("data/ratings_panel.csv"); N = T.count_transitions(panel); M = T.cohort_matrix(N)
absorb = lambda M_: np.vstack([M_, np.r_[np.zeros(7), 1.0]])
P2 = np.linalg.matrix_power(absorb(M), 2)[:7, 7]
calm = absorb(T.cohort_matrix(T.count_transitions(panel, [0, 1, 2, 3, 4, 7, 8, 9]))); rec = absorb(T.cohort_matrix(T.count_transitions(panel, [5, 6])))
regime = lambda t: rec if t in (5, 6) else calm                                       # matrix of year t according to the regime
a = panel.set_index(["borrower_id", "year"]); rows = []
for k in range(1, 8):
    start = panel[(panel["start_rating"] == k) & (panel["year"] <= 8) & (panel["end_rating"] > 0)]    # rated k in t, not withdrawn at the end of t
    nxt = a.reindex(list(zip(start["borrower_id"], start["year"] + 1)))
    obs = ((start["end_rating"].values == 8) | (nxt["end_rating"].values == 8)).mean()                # default in t or in t+1
    w = start.groupby("year").size()
    p_reg = sum(w[t] * (regime(t) @ regime(t + 1))[k - 1, 7] for t in w.index) / w.sum()
    rows.append((k, len(start), obs, P2[k - 1], p_reg))
print(pd.DataFrame(rows, columns=["rating", "n", "observed", "P² (average matrix)", "P² by regime"]).round(4).to_string(index=False))
```
<!--output-->
```text
 rating    n  observed  P² (average matrix)  P² by regime
      1 2163    0.0014               0.0009        0.0009
      2 6022    0.0033               0.0025        0.0026
      3 9304    0.0060               0.0062        0.0065
      4 8860    0.0157               0.0159        0.0164
      5 4960    0.0512               0.0510        0.0528
      6 2426    0.1645               0.1565        0.1612
      7 1084    0.5148               0.5160        0.5162
```
The **observed** two-year probability of default is very close to $P^2$ for all the ratings (for example 0.0512 against 0.0510 for rating 5): the **Chapman–Kolmogorov** relation $P^{(2)}=P\cdot P$ is verified, which is consistent with data simulated by a Markov chain. The gaps that remain are small and come from two sources: sampling noise (especially for the extreme ratings, 1,084 observations for rating 7) and the fact that the average matrix does not take into account **the order of the years**: the "by regime" column, which uses the recession matrix for years 5 and 6 and weights by the counts actually observed, brings the prediction closer to the observation for rating 6 (0.1612 against 0.1645 observed, instead of 0.1565). On real data, this test is a good way to detect a momentum effect or a dependence on the time spent in the rating: a $P^2$ clearly below the observed value would signal a persistence that the model ignores.

## Hints for the "Your turn" questions of the applications

- **1.1** A different base score changes all the points, but **not the ranking**: the AUC is identical (it is an affine transformation of the log-odds). Removing the three features with the lowest IV (purpose, term, length of the relationship) costs 0.006 of AUC (0.765 against 0.771): the card is shorter for a modest loss, to be compared with the interval of the AUC (± 0.02).
- **1.2** Coefficient 2 brings the announced PD closer to the actual default rate (0.049 against 0.060), coefficient 1 corrects almost nothing: but we can choose it this way only **here**, because we know the outcome of the declined applicants. In practice, the coefficient is a judgment, validated with external data or an acceptance experiment.
- **1.3** (a) A logistic regression on the output of a boosting model trained on 70% of the development sample, fitted on the 30% set aside, lowers the Brier score very slightly (from 0.0504 to 0.0502): this boosting model is already almost calibrated. (b) A monotonicity constraint on age is a **mistake**: the truth is a U; the model could no longer represent the extra risk of the over-65s.
- **1.4** With a loss of \$6,000 per default, the optimal cutoff goes **up** (we become more selective): from 556 points to 560 (and to 570 for a loss of \$8,000) on a grid with a step of 2; with the step of 10 used in step 1, the difference between \$4,000 and \$6,000 is invisible. The profit at the optimal cutoff falls from \$2,958 thousand to \$2,337 thousand.
- **1.5** For income, monotonic merging costs almost nothing (AUC 0.7709 against 0.7712, nine bins); for the debt ratio, it costs 0.004 (0.767, seven bins): monotonicity holds there, but the equal-count bins put all the ratios above about 0.49 in a single bin, where the risk varies most.
- **1.6** The LGDs by segment (security × purpose) do as well as the models: the error does not fall, which confirms that the mean by segment is what we can predict.
- **1.7** With weights of 40 / 40 / 20, the weighted ECL goes from \$10.8M to \$12.0M (the adverse scenario weighs more). A past-due threshold of 15 days adds 272 loans to stage 2 (3,195 against 2,923), but the ECL of the adverse scenario moves by only \$0.07M (\$19.96M against \$19.89M).
- **1.8** Estimated on the first five years (0 to 4, without a recession), the matrix predicts 1.8% defaults for years 5 and 6, against 3.9% observed: it **underestimates by more than half**: an average matrix cannot foresee the economy.


---

# Chapter 2: Actuarial Modeling — exercises and applications

> 🧭 This workbook chapter goes with chapter 2 of the book. The **applications** redo, step by step and with the code, the studies of the book (counting, tail, collective risk model, pricing GLMs, validation, reserving, credibility, health); the **exercises** are first worked by hand, then checked by computation. Data: `auto_policies.csv`, `auto_claims.csv`, the triangles and `health_members.csv`, all **simulated**. The workbook is self-contained: it reloads its data.

## Applications

### Common setup

Run this once: it loads the data, restates the amounts in 2024 dollars and separates **estimation (2022–2023)** from **test (2024)**.

```python
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
from tools_ch02 import *

pol, clm = load_policies()
clm = clm.merge(pol[["policy_id", "power", "zone", "age_class"]], on="policy_id")
clm["adj"] = clm["amount"] * 1.04 ** (2024 - clm["year"])          # 2024 dollars
tr, te = pol[pol["year"] <= 2023].copy(), pol[pol["year"] == 2024].copy()
print(len(pol), "policy-year rows;", len(clm), "claims; 2024 exposure:", round(te["exposure"].sum()))
```
<!--output-->
```text
100000 policy-year rows; 5722 claims; 2024 exposure: 32081
```


### Application 2.1 — Counting claims: exposure and Poisson (section 2.1.2)

**Goal.** Estimate the annual frequency per year of exposure, measure its uncertainty, and measure the bias of a "per contract" estimate.

**Step 1: the rate and its standard error.** The estimated rate is $\hat\lambda=\sum N_i/\sum e_i$ and its standard error $\sqrt{\hat\lambda/\sum e_i}$.

```python
N, E = pol["n_claims"].sum(), pol["exposure"].sum()
lam = N / E
print(f"rate = {lam:.4f} ± {np.sqrt(lam / E):.4f}  (per contract: {N / len(pol):.4f})")
```
<!--output-->
```text
rate = 0.0661 ± 0.0009  (per contract: 0.0572)
```

**Step 2: by zone.** We compute the rate of each zone, with Garwood's exact 95% confidence interval for a Poisson mean, derived from the $\chi^2$ distribution: from $\chi^2_{0.025}(2n)/2$ to $\chi^2_{0.975}(2n+2)/2$ for $n$ claims, divided by the exposure.

```python
g = pol.groupby("zone").agg(n=("n_claims", "sum"), e=("exposure", "sum"))
low, high = stats.chi2.ppf(0.025, 2 * g["n"]) / 2, stats.chi2.ppf(0.975, 2 * g["n"] + 2) / 2
g["rate %"] = 100 * g["n"] / g["e"]
g["low %"], g["high %"] = 100 * low / g["e"], 100 * high / g["e"]
print(g[["e", "n", "rate %", "low %", "high %"]].round(2))
```
<!--output-->
```text
               e     n  rate %  low %  high %
zone                                         
Zone A  10358.32   559    5.40   4.96    5.86
Zone B  17463.34  1066    6.10   5.74    6.48
Zone C  21637.76  1311    6.06   5.74    6.40
Zone D  17471.88  1168    6.69   6.31    7.08
Zone E  11917.69   953    8.00   7.50    8.52
Zone F   7752.55   665    8.58   7.94    9.26
```

**Reading.** The overall rate is 6.61%, with a standard error of 0.09 points; the "per contract" estimate (5.72%) underestimates it by 13%. The intervals of neighboring zones overlap (B, C and D), but those of the extreme zones are disjoint (zone A goes from 5.0% to 5.9%, zone F from 7.9% to 9.3%): the differences in frequency between zones **exist**, but a zone-by-zone comparison, without a model, lacks precision.


**Going further.** Redo the calculation on 2022 alone, then on 2024 alone: compare the standard error with the difference between the two rates (is it statistically significant?).

### Application 2.2 — Overdispersion and the negative binomial (section 2.1.3)

**Goal.** Show, by simulation and then on the data, that unobserved heterogeneity produces a variance larger than the mean.

**Step 1: Poisson–Gamma by simulation.** We draw $\Theta\sim\mathrm{Gamma}$ with mean 1 and variance $\alpha$, then $N\mid\Theta\sim\mathrm{Poisson}(\mu\Theta)$.

```python
rng = np.random.default_rng(0)
mu, alpha = 0.2, 0.8
theta = rng.gamma(1 / alpha, alpha, 1_000_000)         # shape 1/alpha, scale alpha: mean 1, variance alpha
n_sim = rng.poisson(mu * theta)
print("mean", n_sim.mean().round(4), "; variance", n_sim.var().round(4), "; theory:", mu + alpha * mu ** 2)
```
<!--output-->
```text
mean 0.1997 ; variance 0.2318 ; theory: 0.232
```

**Step 2: the same thing on the data.** We fit a Poisson model, then a negative binomial model with the same variables and the exposure as an offset.

```python
F = "n_claims ~ C(age_class) + power + C(zone) + bonus_malus + C(use) + C(fuel) + vehicle_age"
poi = smf.glm(F, pol, family=sm.families.Poisson(), offset=np.log(pol["exposure"])).fit()
nbm = smf.negativebinomial(F, pol, offset=np.log(pol["exposure"])).fit(disp=0)
print("Pearson dispersion:", round(poi.pearson_chi2 / poi.df_resid, 3))
print("alpha =", round(nbm.params["alpha"], 3), "± ", round(nbm.bse["alpha"], 3))
```
<!--output-->
```text
Pearson dispersion: 1.027
alpha = 0.473 ±  0.09
```

**Reading.** The simulation gives a variance of 0.232 for a theoretical value of 0.232. On the data, the Pearson dispersion is 1.027 and $\hat\alpha=0.47$ (0.09): the overdispersion is discreet (the rate is low) but **significant** (5.3 standard errors from zero). Compare with the programmed truth, 0.4.


### Application 2.3 — The tail and the annual claims cost (sections 2.1.5 and 2.1.6)

**Goal.** Fit a generalized Pareto distribution, cap the claims, add a large-claims charge, then simulate the claims cost of a year.

**Step 1: the GPD at \$100,000.** The excesses over the threshold are fitted with `genpareto`, with the location fixed at zero.

```python
u = 100_000
excess = clm.loc[clm["adj"] > u, "adj"] - u
xi, _, scale = stats.genpareto.fit(excess, floc=0)
print(len(excess), "excesses; xi =", round(xi, 3), "; scale =", round(scale))
print("share of the cost beyond the threshold:", round((clm["adj"] - u).clip(lower=0).sum() / clm["adj"].sum(), 3))
```
<!--output-->
```text
91 excesses; xi = 0.664 ; scale = 72867
share of the cost beyond the threshold: 0.337
```

**Step 2: capping and charge.** We cap each claim at \$100,000 and compute the common large-claims charge per year of exposure.

```python
capped = clm["adj"].clip(upper=u)
charge = (clm["adj"] - u).clip(lower=0).sum() / pol["exposure"].sum()
print("capped mean:", round(capped.mean()), "; raw mean:", round(clm["adj"].mean()), "; charge:", round(charge, 1), "$ per year of exposure")
```
<!--output-->
```text
capped mean: 5328 ; raw mean: 8033 ; charge: 178.7 $ per year of exposure
```

**Step 3: the annual claims cost of a 2024 portfolio.** The number of claims is Poisson with mean $\hat\lambda\times$ 2024 exposure; the amounts are resampled from the (restated) history.

```python
rng = np.random.default_rng(1)
lam24 = pol["n_claims"].sum() / pol["exposure"].sum() * te["exposure"].sum()
x = clm["adj"].values
S = np.array([rng.choice(x, n).sum() for n in rng.poisson(lam24, 2000)])
print("in $ million: mean", round(S.mean() / 1e6, 2), "; standard deviation", round(S.std() / 1e6, 2), "; 99.5% quantile", round(np.quantile(S, 0.995) / 1e6, 2))
```
<!--output-->
```text
in $ million: mean 17.0 ; standard deviation 2.41 ; 99.5% quantile 23.9
```

**Reading.** At \$100,000, $\hat\xi=0.66$ on 91 excesses: a value above 0.5 (infinite variance), but a very uncertain one. The share of the cost **beyond** \$100,000 (the excess) represents 34% of the total cost. Capping brings the mean down from \$8,033 to \$5,328 and leaves a charge of \$179 per year of exposure. The simulated annual claims cost has a mean of \$17.0M, a standard deviation of \$2.41M and a 99.5% quantile of \$23.9M.


**Going further.** Redo step 3, replacing the resampling with a simulation in which the amounts above \$100,000 are drawn from the fitted GPD: does the 99.5% quantile change? By how much?

### Application 2.4 — A tariff with two GLMs (section 2.2.2)

**Goal.** Estimate a frequency GLM (2022–2023) and a severity GLM for property damage claims, then compute a pure premium for three profiles.

**Step 1: the frequency.**

```python
F = ("n_claims ~ C(age_class, Treatment('40-49')) + power + C(zone, Treatment('Zone C'))"
     " + bonus_malus + C(use) + C(fuel) + vehicle_age")
freq = smf.glm(F, tr, family=sm.families.Poisson(), offset=np.log(tr["exposure"])).fit()
rel = np.exp(freq.params).round(3)
print(rel[["power", "bonus_malus", "C(use)[T.professional]"]])
```
<!--output-->
```text
power                     1.058
bonus_malus               1.006
C(use)[T.professional]    1.153
dtype: float64
```

**Step 2: the severity, by type.** Property damage: Gamma GLM; bodily injury: a single mean after capping at \$100,000; plus the large-claims charge.

```python
st = clm[clm["year"] <= 2023]
sev = smf.glm("adj ~ power + C(zone, Treatment('Zone C'))", st[st["type"] == "property"],
              family=sm.families.Gamma(sm.families.links.Log())).fit(scale="X2")
q = (st["type"] == "bodily").mean(); m_bod = st.loc[st["type"] == "bodily", "adj"].clip(upper=100_000).mean()
charge = (st["adj"] - 100_000).clip(lower=0).sum() / tr["exposure"].sum()
print("bodily injury share", round(q, 3), "; capped mean", round(m_bod), "; charge", round(charge, 1))
```
<!--output-->
```text
bodily injury share 0.101 ; capped mean 29686 ; charge 234.0
```

**Step 3: three profiles.** Pure premium $=\hat\lambda(x)\,[(1-q)\hat\mu_{\text{prop}}(x)+q\,m_{\text{bod}}]+$ charge.

```python
prof = pd.DataFrame({"age_class": ["18-24", "40-49", "70+"], "power": [7, 5, 3], "zone": ["Zone F", "Zone C", "Zone A"],
                     "bonus_malus": [100, 70, 60], "use": ["private"] * 3, "fuel": ["gasoline", "diesel", "hybrid_electric"],
                     "vehicle_age": [3.0, 6.0, 2.0]})
lam_p = freq.predict(prof, offset=np.zeros(3)); sev_p = (1 - q) * sev.predict(prof) + q * m_bod
prof["pure premium"] = (lam_p * sev_p + charge).round(0)
print(prof[["age_class", "zone", "pure premium"]])
```
<!--output-->
```text
  age_class    zone  pure premium
0     18-24  Zone F        1319.0
1     40-49  Zone C         508.0
2       70+  Zone A         460.0
```

**Reading.** The estimated relativities for power (1.058 per level), the bonus-malus (1.006 per point) and professional use (1.153) can be compared with their programmed values (1.041, 1.006 and 1.105). The three profiles are priced at \$1,319, \$508 and \$460: the first costs 2.9 times as much as the third.


### Application 2.5 — Validating out of time and measuring adverse selection (sections 2.2.5 and 2.2.6)

**Goal.** Compute the 2024 pricing Gini of a flat tariff and of the tariff of application 2.4, then simulate a better-segmented competitor.

**Step 1: the 2024 premiums and the observed (capped) costs.**

```python
te["lam"] = freq.predict(te, offset=np.zeros(len(te)))
te["pp"] = te["lam"] * ((1 - q) * sev.predict(te) + q * m_bod) + charge
s24 = clm[clm["year"] == 2024]
c24 = cost_by_policy(te, s24[["policy_id"]].assign(amount=s24["adj"].clip(upper=100_000).values))
e24, y24 = te["exposure"].values, c24["cost"].values
base = st["adj"].clip(upper=100_000).sum() / tr["exposure"].sum() + charge
print("mean premium of the tariff:", round((te["pp"] * e24).sum() / e24.sum()), "; flat tariff:", round(base))
```
<!--output-->
```text
mean premium of the tariff: 591 ; flat tariff: 592
```

**Step 2: the Gini of each tariff, with a noise benchmark.** The flat tariff has no ranking power; a random tariff shows the size of the noise.

```python
tariffs = {"flat": np.full(len(te), base) * e24, "full": te["pp"].values * e24}
gini = {k: lorenz_gini(v, y24, e24)[2] for k, v in tariffs.items()}
rng = np.random.default_rng(0)
noise = np.std([lorenz_gini(rng.random(len(y24)) * e24, y24, e24)[2] for _ in range(50)])
print({k: round(v, 3) for k, v in gini.items()}, "; noise of a random tariff:", round(noise, 3))
```
<!--output-->
```text
{'flat': 0.018, 'full': 0.178} ; noise of a random tariff: 0.037
```

**Step 3: adverse selection.** A competitor applies the full tariff; we apply a flat tariff. Our policyholders stay if they pay less with us; the large-claims charge is set at its planned level.

```python
stay = tariffs["flat"] <= tariffs["full"]
lr0 = (y24.sum() + charge * e24.sum()) / tariffs["flat"].sum()
lr1 = (y24[stay].sum() + charge * e24[stay].sum()) / tariffs["flat"][stay].sum()
print("share kept", round(stay.mean(), 3), "; loss ratio:", round(lr0, 3), "->", round(lr1, 3))
```
<!--output-->
```text
share kept 0.375 ; loss ratio: 0.975 -> 1.145
```

**Reading.** The Gini is 0.02 for the flat tariff (the noise of a random tariff is 0.037) and 0.18 for the full tariff. After adverse selection, the mutual insurer keeps only 38% of its exposure and its loss ratio goes from 97% to 114%.


**Going further.** Replace the rule "a policyholder leaves if the competitor is cheaper" with a probability of leaving that grows with the price gap (for example, a logistic function with slope 10 on the relative gap): is adverse selection as strong?

### Application 2.6 — Chain ladder, from hand to code (section 2.3)

**Goal.** Redo the book's chain ladder on the liability triangle, estimate a tail and compare with the actual payments.

```python
tri = pd.read_csv("data/triangle_liability.csv"); tru = pd.read_csv("data/triangle_liability_truth.csv")
Cum = cumulative_triangle(tri).values
V = tru.pivot(index="accident_year", columns="delay", values="cumulative_payment").values
f = chain_ladder_factors(Cum)
paid = latest_cumulative(Cum)
print("factors:", f.round(3))
```
<!--output-->
```text
factors: [2.52  1.612 1.304 1.206 1.129 1.087 1.043 1.038 1.017]
```

```python
tail, rate = tail_factor(f, start=4)
res = {}
for name, ft in (("no tail", 1.0), ("extrapolated tail", tail)):
    _, ult = project(Cum, f, ft); res[name] = (ult - paid).sum() / 1e6
res["actual"] = (V[:, -1] - paid).sum() / 1e6
print(round(tail, 4), {k: round(float(v), 1) for k, v in res.items()})
```
<!--output-->
```text
1.0293 {'no tail': 230.2, 'extrapolated tail': 249.3, 'actual': 242.1}
```

**Reading.** The factors go from 2.52 to 1.017. The extrapolated tail factor is 1.029 (the $f_j-1$ are multiplied by 0.61 at each delay). The reserves are \$230.2M without a tail and \$249.3M with the extrapolated tail, for \$242.1M actually paid later.


**Going further.** Start again with `tail_factor(f, start=6)`: by how much does the reserve move? What do you conclude about the choice of the tail?

### Application 2.7 — Deviance and credibility (section 2.4)

**Goal.** Test the contribution of a variable with the likelihood ratio, then estimate a Bühlmann–Straub credibility on pricing cells.

**Step 1: the test of the zone.**

```python
F0 = "n_claims ~ C(age_class, Treatment('40-49')) + power + bonus_malus + C(use) + C(fuel) + vehicle_age"
m0 = smf.glm(F0, tr, family=sm.families.Poisson(), offset=np.log(tr["exposure"])).fit()
dd = m0.deviance - freq.deviance
print("drop in deviance:", round(dd, 1), "for 5 parameters; p =", stats.chi2.sf(dd, 5))
```
<!--output-->
```text
drop in deviance: 80.0 for 5 parameters; p = 8.567383518416896e-16
```

**Step 2: credibility on 108 cells** (zone × power × use), estimated on 2022–2023 and judged on 2024.

```python
pol["cell"] = pol["zone"] + "|" + pol["power"].astype(str) + "|" + pol["use"]
g = pol[pol["year"] <= 2023].groupby(["cell", "year"]).agg(n=("n_claims", "sum"), e=("exposure", "sum")).reset_index()
fr = g.pivot(index="cell", columns="year", values="n") / g.pivot(index="cell", columns="year", values="e")
w = g.pivot(index="cell", columns="year", values="e").fillna(0)
cs = buhlmann_straub(fr.values, w.values)
print({k: round(cs[k], 4) for k in ("mu", "s2", "a", "k")}, "; median Z", round(np.median(cs["Z"]), 3))
```
<!--output-->
```text
{'mu': 0.0658, 's2': 0.074, 'a': 0.0001, 'k': 502.6088} ; median Z 0.325
```

**Step 3: the judgment on 2024.**

```python
t24 = pol[pol["year"] == 2024].groupby("cell").agg(n=("n_claims", "sum"), e=("exposure", "sum"))
d = pd.DataFrame({"raw": cs["xi"], "credibility": cs["Z"] * cs["xi"] + (1 - cs["Z"]) * cs["mu"], "mean": cs["mu"]}, index=fr.index).join(t24, how="inner")
print({k: round(poisson_deviance(d["n"], (d[k] * d["e"]).clip(lower=1e-6)), 1) for k in ("raw", "credibility", "mean")})
```
<!--output-->
```text
{'raw': 276.9, 'credibility': 140.7, 'mean': 195.0}
```

**Reading.** Adding the zone lowers the deviance by 80.0 for 5 parameters: the test keeps it without hesitation ($p\approx8.6\times10^{-16}$). The credibility point is 503 years of exposure; on 2024, the deviance of the cells is 276.9 for the raw experience, 195.0 for the mean and 140.7 for credibility: credibility is the best of the three.


### Application 2.8 — Bornhuetter–Ferguson, Mack and bootstrap (section 2.5)

**Goal.** Apply BF and Cape Cod, compute Mack's error and run the bootstrap on the liability triangle.

**Step 1: BF and Cape Cod.**

```python
premium = tri.groupby("accident_year")["earned_premium"].first().values
last = [int(np.max(np.where(~np.isnan(Cum[i]))[0])) for i in range(Cum.shape[0])]
pct = np.array([1 / (np.prod(f[d:]) * tail) for d in last])                 # expected share already paid
rho_cc = paid.sum() / (premium * pct).sum()                                 # Cape Cod: prior learned from the data
bf = bornhuetter_ferguson(Cum, f, premium, 0.80, tail); cc = bornhuetter_ferguson(Cum, f, premium, rho_cc, tail)
print("Cape Cod prior:", round(rho_cc, 3), "; BF / CC reserves ($ million):", round((bf - paid).sum() / 1e6, 1), round((cc - paid).sum() / 1e6, 1))
```
<!--output-->
```text
Cape Cod prior: 0.919 ; BF / CC reserves ($ million): 207.4 238.3
```

**Step 2: Mack's error.**

```python
mk, se, sig2 = mack(Cum)
print("in $ million: CL reserve", round(mk["reserve"].sum() / 1e6, 1), "; Mack's standard error", round(se / 1e6, 2))
```
<!--output-->
```text
in $ million: CL reserve 230.2 ; Mack's standard error 5.36
```

**Step 3: the ODP bootstrap (500 simulations).**

```python
inc = cumulative_triangle(tri, "incremental_payment").values
sims, central, phi = odp_bootstrap(inc, n_boot=500, seed=1)
print("central:", round(central / 1e6, 1), "; standard deviation:", round(sims.std() / 1e6, 2), "; 99.5% quantile:", round(np.quantile(sims, 0.995) / 1e6, 1))
```
<!--output-->
```text
central: 230.2 ; standard deviation: 5.68 ; 99.5% quantile: 246.3
```

**Reading.** The Cape Cod prior is 92% (the mean programmed ratio is about 92%); BF with 80% gives \$207.4M, Cape Cod \$238.3M, for an actual reserve of \$242.1M. Mack's error is \$5.4M; the bootstrap gives \$5.7M and a central reserve of \$230.2M, **identical** to that of the chain ladder (\$230.2M).


### Application 2.9 — A health portfolio (section 2.6)

**Goal.** Measure the concentration of the cost, identify its main factors, and separate adverse selection from moral hazard.

**Step 1: concentration and factors.**

```python
health = pd.read_csv("data/health_members.csv")
health["cpe"] = health["total_cost"] / health["exposure"]
cs = np.sort(health["total_cost"].values)[::-1]
print("costliest 5%:", round(cs[: int(0.05 * len(cs))].sum() / cs.sum(), 3), "of the cost")
print(health.groupby("chronic").apply(lambda g: g["total_cost"].sum() / g["exposure"].sum()).round(0).to_dict())
```
<!--output-->
```text
costliest 5%: 0.456 of the cost
{0: 982.0, 1: 3464.0}
```

**Step 2: adjusting the effect of the level.**

```python
fo = "cpe ~ age + I(age ** 2) + chronic + C(level, Treatment('basic')) + C(sex)"
mg = smf.glm(fo, health, family=sm.families.Gamma(sm.families.links.Log()), freq_weights=health["exposure"]).fit()
raw = health.groupby("level").apply(lambda g: g["total_cost"].sum() / g["exposure"].sum())
print("raw premium/basic:", round(raw["premium"] / raw["basic"], 2), "; adjusted:",
      round(float(np.exp(mg.params["C(level, Treatment('basic'))[T.premium]"])), 2))
```
<!--output-->
```text
raw premium/basic: 2.14 ; adjusted: 1.48
```

**Reading.** The costliest 5% carry 46% of the cost; a chronic condition multiplies the cost by 3.5. The raw ratio between "premium" and "basic" is 2.14, the adjusted ratio 1.48: only part of the raw difference comes from behavior; the rest is **selection**.


## Exercises

### Exercise 2.1 ⭐ — Mean and variance of the claims cost (section 2.1.6)

The annual number of claims of a portfolio follows a Poisson distribution with mean 0.5 per contract, and a claim costs \$1,000 with probability 0.7 or \$3,000 with probability 0.3. Compute $E[S]$, $\mathrm{Var}(S)$ and the standard deviation of the claims cost of a contract, then check by simulation.

### Exercise 2.2 ⭐⭐ — Estimating a frequency with exposure (section 2.1.2)

Four contracts have exposures $(1,\,0.5,\,0.25,\,1)$ and numbers of claims $(0,\,1,\,0,\,1)$. Compute the estimator $\hat\lambda$ of the annual rate and its approximate standard error, and compare it with the "per contract" estimate. What is the exact 95% confidence interval (Garwood) for the mean number of claims, then for the annual rate?

### Exercise 2.3 ⭐⭐ — Poisson versus negative binomial (section 2.1.3)

For a contract with mean $\mu=0.1$ and an overdispersion $\alpha=0.5$, compute, under a Poisson distribution and then under a negative binomial with the same mean, $P(N=0)$ and $P(N=2)$, and the variance-to-mean ratio. What do you conclude about predicting contracts with several claims?

### Exercise 2.4 ⭐ — From the pure premium to the price (sections 2.2.1 and 2.2.4)

A segment has a frequency of 8% and a mean severity of \$2,500. Fixed expenses are \$40 per contract, proportional expenses (commissions, taxes) 14% of the price, and the margin 5%. Compute the pure premium, the commercial price and the expected loss ratio. By how much must the price increase if the severity increases by 4%?

### Exercise 2.5 ⭐⭐ — Reading relativities (section 2.2.2)

A frequency GLM has the following coefficients (reference: zone C, age 40-49): intercept $-3.00$; zone F $+0.30$; age 18-24 $+0.60$; professional use $+0.10$. Compute the frequency of a 20-year-old driver, in zone F, with professional use, then the same with an exposure of 0.5 year. What is the relativity of zone F with respect to zone C? What does it become if zone F is taken as the reference?

### Exercise 2.6 ⭐⭐⭐ — A Gini by hand (section 2.2.5)

Six contracts with exposure 1 have predicted premiums $(100,\,200,\,150,\,300,\,250,\,120)$ and observed costs $(0,\,500,\,0,\,400,\,100,\,0)$. Rank them, draw the ordered Lorenz curve, and compute the Gini with the trapezoidal rule. Compare with the diagonal and comment.

### Exercise 2.7 ⭐ — Chain ladder on a small triangle (section 2.3.3)

Take the cumulative triangle (in thousands of dollars): year 1: 120, 180, 198; year 2: 130, 195; year 3: 140. Compute the factors $\hat f_0$, $\hat f_1$, then the ultimates and the total reserve. Redo the calculation with the **simple average** of the individual ratios instead of the weighted average. Do the results differ?

### Exercise 2.8 ⭐⭐ — The tail factor (section 2.3.4)

The last factors of a triangle are $\hat f_5=1.120$, $\hat f_6=1.060$, $\hat f_7=1.030$. Assuming that $\hat f_j-1$ decreases geometrically with a ratio $r$ estimated on these three values, compute $r$, then the tail factor (infinite product). What does it become if $r$ goes from 0.5 to 0.6? Comment on the sensitivity.

### Exercise 2.9 ⭐⭐ — Likelihood ratio test (section 2.4.1)

Two nested models have deviances of 1,250.0 (8 parameters) and 1,238.5 (11 parameters) on the same data. Compute the drop in deviance and the p-value of the test, and say whether the three extra parameters are justified. Compare with the AIC criterion (which adds $2\times$ the number of parameters to the deviance, up to a constant).

### Exercise 2.10 ⭐⭐⭐ — Bühlmann–Straub credibility (section 2.4.4)

The process variance is $s^2=0.07$ (for a frequency per year of exposure) and the between-group variance $a=0.00014$. Compute $k$. Three groups have exposures of 100, 600 and 4,000 years, and observed frequencies of 9%, 5% and 6.4%, the overall mean being 6.6%. Compute the credibility factors and the estimates. Then check numerically that credibility is exact in the Poisson–Gamma model ($\alpha=0.4$, $\lambda=0.066$).

### Exercise 2.11 ⭐ — Bornhuetter–Ferguson and chain ladder (section 2.5.2)

An accident year has already paid \$20M, the expected share paid is 40%, the earned premium is \$100M and the prior ratio is 80%. Compute the ultimate by chain ladder, the ultimate by BF, and check the weighted-average relation between the two.

### Exercise 2.12 ⭐⭐ — Mack's development variance (section 2.5.3)

Three years have cumulative payments $(100,\,120,\,110)$ at delay 0 and $(160,\,170,\,180)$ at delay 1. Compute $\hat f_0$, the individual ratios, then $\hat\sigma_0^2=\frac{1}{n-1}\sum_iC_{i,0}(r_i-\hat f_0)^2$. How does this parameter enter the error of a reserve?

### Exercise 2.13 ⭐⭐⭐ — Diagnosing a calendar shock (section 2.5.5)

Redo the diagnosis of the Pearson residuals by calendar year **on the triangle `triangle_property.csv`** (which has no shock), then on `triangle_shock.csv`. Compare the largest diagonal means. Can the diagnosis be used on a short triangle with six delays?

### Exercise 2.14 ⭐⭐ — Selection and behavior in health insurance (section 2.6.3)

In the "basic" level, 10% of the members have a chronic condition (mean annual cost \$3,000) and 90% do not (\$900). In the "premium" level, 36% have a chronic condition and 64% do not, and the premium coverage increases everyone's consumption by 40%. Compute the mean cost of each level and the raw ratio, then decompose it into a **selection** effect (composition) and a **behavior** effect (+40%).

## Solutions

### Solution 2.1

$E[X]=0.7\times1{,}000+0.3\times3{,}000=1{,}600$ dollars and $E[X^2]=0.7\times10^6+0.3\times9\times10^6=3.4\times10^6$. For a Poisson with mean $\lambda=0.5$, $E[S]=\lambda E[X]=800$ dollars and $\mathrm{Var}(S)=\lambda E[X^2]=1.7\times10^6$, that is a standard deviation of \$1,304. The simulation of 1,000,000 contracts confirms it.

```python
rng = np.random.default_rng(0)
n = rng.poisson(0.5, 1_000_000)
tot = np.zeros(len(n)); k = n.max()
for j in range(1, k + 1):
    tot += np.where(n >= j, rng.choice([1000, 3000], len(n), p=[0.7, 0.3]), 0)
print(tot.mean().round(1), tot.std().round(1))
```
<!--output-->
```text
799.9 1302.7
```


The simulated mean is \$799.9 and the standard deviation \$1,302.7, in agreement with the theory.

### Solution 2.2

$\hat\lambda=\sum N_i/\sum e_i=2/2.75=0.727$ per year. The standard error is $\sqrt{\hat\lambda/\sum e_i}=\sqrt{0.727/2.75}=0.514$: the uncertainty is enormous with only two claims. The "per contract" estimate gives $2/4=0.5$: it underestimates by 31%, because two of the contracts are not full years. Garwood's exact 95% interval for 2 observed claims goes from 0.24 to 7.22 claims, that is, per year of exposure, from 0.09 to 2.63: a factor of nearly 30 between the two bounds.

```python
N, E = 2, 2.75
low, high = stats.chi2.ppf(0.025, 2 * N) / 2, stats.chi2.ppf(0.975, 2 * N + 2) / 2
print(round(N / E, 3), round(np.sqrt(N / E / E), 3), round(low, 2), round(high, 2))
```
<!--output-->
```text
0.727 0.514 0.24 7.22
```


### Solution 2.3

With $r=1/\alpha=2$ and $p=r/(r+\mu)=2/2.1$, the negative binomial gives $P(N=0)=p^r=(2/2.1)^2=0.9070$; the Poisson distribution gives $e^{-0.1}=0.9048$: the zeros are almost identical. For $N=2$, the negative binomial gives $\frac{\Gamma(4)}{2!\,\Gamma(2)}p^2(1-p)^2=0.00617$; the Poisson gives $\frac{0.1^2}{2}e^{-0.1}=0.00452$, or 1.4 times less. The variance-to-mean ratio is $1+\alpha\mu=1.05$. **Poisson clearly underestimates the contracts with several claims**, even though the zeros are almost identical: the difference is in the tail.

```python
mu, alpha = 0.1, 0.5; r = 1 / alpha
print(stats.nbinom.pmf([0, 2], r, r / (r + mu)).round(5), stats.poisson.pmf([0, 2], mu).round(5))
```
<!--output-->
```text
[0.90703 0.00617] [0.90484 0.00452]
```


### Solution 2.4

Pure premium: $\pi=0.08\times2{,}500=200$ dollars. Price: $P=(\pi+F)/(1-\tau-m)=(200+40)/(1-0.14-0.05)=240/0.81=296.3$ dollars. Expected loss ratio: $200/296.3=67.5$%. If the severity increases by 4%, $\pi'=208$ and $P'=248/0.81=306.2$ dollars, an increase of 3.3%: **less than 4%**, because the fixed expenses (\$40) do not increase with the severity.


### Solution 2.5

For the 20-year-old driver, zone F, professional use, $\ln\lambda=-3.00+0.30+0.60+0.10=-2.00$, that is $\lambda=e^{-2}=0.1353$ claims per year; with an exposure of 0.5 year, $\mu=0.5\lambda=0.0677$ (we add $\ln 0.5$ to the predictor). The relativity of zone F with respect to C is $e^{0.30}=1.350$. With F as the reference, the relativity of C becomes $e^{-0.30}=0.741$ ($=1/1.350$): **changing the reference inverts the relativity** but does not change any premium. The value of the intercept changes too: the exponential of the intercept is the frequency of the reference levels.


### Solution 2.6

We rank by increasing premium: 100 (cost 0), 120 (0), 150 (0), 200 (500), 250 (100), 300 (400). The total cost is 1,000; the cumulative shares of the cost after each contract are 0, 0, 0, 0.5, 0.6, 1.0 for cumulative shares of exposure of 1/6, 2/6, …, 1. The area under the curve by trapezoids is
$$\tfrac16\bigl[\tfrac{0+0}{2}+\tfrac{0+0}{2}+\tfrac{0+0}{2}+\tfrac{0+0.5}{2}+\tfrac{0.5+0.6}{2}+\tfrac{0.6+1}{2}\bigr]=\tfrac16(0.25+0.55+0.8)=0.2667.$$
The Gini is $1-2\times0.2667=0.467$: the curve is well below the diagonal (area 0.5 for a blind tariff), because the three cheapest contracts cost nothing. With six contracts, the figure is very noisy.

```python
prem = np.array([100, 200, 150, 300, 250, 120.]); cost = np.array([0, 500, 0, 400, 100, 0.])
print(round(lorenz_gini(prem, cost, np.ones(6))[2], 3))
```
<!--output-->
```text
0.467
```


The code gives 0.467 again.

### Solution 2.7

Weighted average: $\hat f_0=(180+195)/(120+130)=1.5$ and $\hat f_1=198/180=1.1$. Ultimates: year 1 = 198; year 2 = $195\times1.1=214.5$; year 3 = $140\times1.5\times1.1=231$. Reserve: $0+19.5+91=110.5$ thousand dollars. With the **simple average**, the individual ratios at delay 0 are $180/120=1.5$ and $195/130=1.5$, whose mean is also 1.5; at delay 1, there is a single ratio, $1.1$. The results are **identical** because the two individual ratios at delay 0 are equal (the two averages differ only if the ratios differ). On the book's triangle, where they do differ, the weighted average gives more weight to the large years.

```python
Ct = np.array([[120, 180, 198], [130, 195, np.nan], [140, np.nan, np.nan]])
f = chain_ladder_factors(Ct); _, u = project(Ct, f); print(f.round(3), (u - latest_cumulative(Ct)).sum())
```
<!--output-->
```text
[1.5 1.1] 110.50000000000006
```


### Solution 2.8

The gaps to 1 are $0.120$, $0.060$, $0.030$: the successive ratios are $0.5$ and $0.5$, so $r=0.5$. The tail factor is
$$\prod_{k\ge1}\bigl(1+0.030\,r^{k}\bigr)\approx\exp\Bigl(\sum_k0.030\,r^k\Bigr)=\exp\Bigl(0.030\,\frac{r}{1-r}\Bigr).$$
For $r=0.5$, $\exp(0.030)=1.0305$ (exact value of the product: 1.0303). For $r=0.6$, $\exp(0.030\times1.5)=1.0460$ (exact: 1.0458). **Going from 0.5 to 0.6 moves the tail factor by 1.5 points, or about \$10M on total ultimates of \$650M**: the tail is both small and decisive.


### Solution 2.9

Drop in deviance: $1{,}250.0-1{,}238.5=11.5$ for 3 parameters. $P(\chi^2_3>11.5)=9.3\times10^{-3}$: **we reject** the simple model at the 1% level, the three parameters are justified. For the AIC, the penalty adds $2\times3=6$ and the deviance removes 11.5: the net gain is $11.5-6=5.5$ in favor of the large model. The two criteria reach the same conclusion; if the drop had been 5, for example, the AIC would have preferred the small model (net gain $-1$) and the test, with $p\approx0.17$, would not have rejected it either: the two criteria almost always agree, but not by construction.


### Solution 2.10

$k=s^2/a=0.07/0.00014=500$ years. Factors: $Z_1=100/600=0.167$, $Z_2=600/1{,}100=0.545$, $Z_3=4{,}000/4{,}500=0.889$. Estimates: $0.167\times9+0.833\times6.6=7.00$%, $0.545\times5+0.455\times6.6=5.73$%, $0.889\times6.4+0.111\times6.6=6.42$%. The small group is pulled back almost to the level of the mean (from 9% to 7.0%), the large one is almost fully believed.

For the Poisson–Gamma exactness, $k=1/(\alpha\lambda)=37.9$; let us check that $Z\,(N/e)+(1-Z)\lambda=\lambda(r+N)/(r+\lambda e)$ for $e=100$ and $N=9$ ($r=1/\alpha=2.5$): both sides equal 0.0834 (a gap below $10^{-15}$).

```python
r, lam, e, N = 2.5, 0.066, 100, 9
k = r / lam; Z = e / (e + k)
print(round(Z * N / e + (1 - Z) * lam, 5), round(lam * (r + N) / (r + lam * e), 5))
```
<!--output-->
```text
0.08341 0.08341
```


### Solution 2.11

Chain ladder: ultimate $=20/0.4=50.0$ million dollars. BF: $20+100\times0.8\times(1-0.4)=68.0$ million dollars. Relation: $\hat p\,\hat U^{\text{CL}}+(1-\hat p)P\rho=0.4\times50+0.6\times80=68.0$ million dollars, identical to BF. BF is **closer to the prior** (80) than to the extrapolation (50) because the year is only 40% paid: we trust the prior information for the remaining 60%.


### Solution 2.12

$\hat f_0=(160+170+180)/(100+120+110)=510/330=1.5455$. Individual ratios: $1.6$, $1.4167$ and $1.6364$. Gaps to $\hat f_0$: 0.0545, −0.1288, 0.0909. Hence $\hat\sigma_0^2=\frac12\bigl[100\,e_1^2+120\,e_2^2+110\,e_3^2\bigr]=1.598$. This parameter measures the **residual variability** of the development ratios around $\hat f_0$: it enters the process variance ($\hat\sigma_0^2/(\hat f_0^2\hat C_{i,0})$) and the estimation variance ($\hat\sigma_0^2/(\hat f_0^2\sum_jC_{j,0})$) of Mack's formula, for all the years that still have to go through this delay.


### Solution 2.13

The diagnosis takes a few lines of code: we fit the Poisson GLM with row and column effects, compute the standardized Pearson residuals, and average them by calendar year $i+j$.

```python
def diag_residuals(I):
    n, m = I.shape; ii, jj = np.indices((n, m)); obs = ~np.isnan(I)
    X = np.zeros((obs.sum(), n + m - 1)); X[np.arange(obs.sum()), ii[obs]] = 1
    mc = jj[obs] > 0; X[np.arange(obs.sum())[mc], n + jj[obs][mc] - 1] = 1
    y = I[obs]; mod = sm.GLM(y, X, family=sm.families.Poisson()).fit(); mu = mod.fittedvalues
    phi = np.sum((y - mu) ** 2 / mu) / (len(y) - len(mod.params))
    r = (y - mu) / np.sqrt(phi * mu); d = (ii + jj)[obs]
    return pd.Series(r).groupby(d).mean()
for name in ("property", "shock"):
    t_ = pd.read_csv(f"data/triangle_{name}.csv")
    rd = diag_residuals(cumulative_triangle(t_, "incremental_payment").values)
    print(name, rd.round(2).to_dict())
```
<!--output-->
```text
property {0: 0.33, 1: -0.46, 2: 0.5, 3: -0.33, 4: 0.52, 5: -0.62, 6: -0.08, 7: 0.04, 8: -0.03, 9: 0.34}
shock {0: 0.22, 1: 0.19, 2: -0.35, 3: 0.02, 4: -0.07, 5: -0.17, 6: -0.38, 7: 1.41, 8: -0.6, 9: -0.13}
```


On the property triangle, the largest diagonal mean in absolute value is 0.62; on the "shock" triangle, it reaches 1.41 (diagonal 7, that of the shock). The diagnosis **works**, but on a triangle with six delays the shortest diagonals contain only a few cells and their means are noisy: we look only at the diagonals that have enough cells, and we also rely on residual plots (book, section 2.5.5).

### Solution 2.14

Mean cost in basic: $0.10\times3{,}000+0.90\times900=1{,}110$ dollars. In premium, the consumption costs are increased by 40%: $1.4\times(0.36\times3{,}000+0.64\times900)=1.4\times1{,}656=2{,}318.4$ dollars. Raw ratio: $2{,}318.4/1{,}110=2.09$. **Selection**: the cost of the premium members if they had the basic behavior, compared with the cost of the basic members: $1{,}656/1{,}110=1.492$. **Behavior**: $1.4$. And $1.492\times1.4=2.09$, the multiplicative decomposition of the book. About 54% of the log of the raw ratio comes from selection and 46% from behavior: **pricing on the raw ratio would amount to charging everyone for a behavior that is, in part, a difference in health.**



---

# Chapter 3: Risk Measures and Stress Tests — exercises and applications

> 🧭 **How to use this chapter.** The **applications** are small guided studies on the chapter's data (market returns, macroeconomy and defaults, yield curve, operational incidents): read the question, try, then run the blocks. The **exercises** are marked ⭐ (direct), ⭐⭐ (needs some reasoning) or ⭐⭐⭐ (longer study); each one points to the section of the book that sheds light on it, and all of them have **solutions** at the end of the chapter. The data are **simulated** (`build/risk_data5.py`); amounts are in millions of dollars and losses are counted as positive.

A single cell loads everything the applications need.

```python
import sys
sys.path.insert(0, "build")
import numpy as np
import pandas as pd
from scipy import stats
import tools_ch03 as T3

r, regime = T3.load_market()            # daily returns of five assets, true regime (calm / stress)
L = T3.portfolio_losses(r)              # loss of the $100M portfolio (35% A, 15% B, 30% bonds, 10% real estate, 10% commodities)
rg = regime.values
print(f"{len(L):,} days; {100 * (rg == 'stress').mean():.1f}% of stress days")
```
<!--output-->
```text
4,000 days; 7.0% of stress days
```

## Applications

### Application 3.1 — The VaR and ES of the portfolio, three ways (sections 3.1.3 to 3.1.7)

**Goal.** Compute the VaR and the ES at 95%, 99% and 99.9% with the historical method and the normal distribution, then the VaR with a fitted Student distribution, and compare.

**Step 1: historical.** We read the empirical quantile and the mean of the losses beyond it.

```python
for a in (0.95, 0.99, 0.999):
    print(a, "VaR", round(T3.hist_var(L, a), 2), "ES", round(T3.hist_es(L, a), 2))
```
<!--output-->
```text
0.95 VaR 0.92 ES 1.6
0.99 VaR 2.04 ES 2.94
0.999 VaR 3.87 ES 4.67
```

**Step 2: normal distribution.** With the observed mean and standard deviation, we apply $\mu+\sigma z_\alpha$ and $\mu+\sigma\varphi(z_\alpha)/(1-\alpha)$.

```python
mu, sd = L.mean(), L.std()
for a in (0.95, 0.99, 0.999):
    print(a, "VaR", round(T3.normal_var(mu, sd, a), 2), "ES", round(T3.normal_es(mu, sd, a), 2))
```
<!--output-->
```text
0.95 VaR 1.12 ES 1.41
0.99 VaR 1.59 ES 1.82
0.999 VaR 2.12 ES 2.31
```

**Step 3: Student.** We fit a Student distribution to the portfolio loss (`stats.t.fit`) and deduce the VaR from it.

```python
nu, loc, scale = stats.t.fit(L)
print("fitted degrees of freedom:", round(nu, 1))
for a in (0.95, 0.99, 0.999):
    q = stats.t.ppf(a, nu, loc, scale)
    print(a, "VaR", round(q, 2))
```
<!--output-->
```text
fitted degrees of freedom: 3.1
0.95 VaR 0.95
0.99 VaR 1.83
0.999 VaR 4.06
```


**Reading the results.** The fitted Student distribution has 3.1 degrees of freedom, that is, much heavier tails than the normal distribution; at 99.9%, it gives \$4.06M, against \$3.87M for the historical method and \$2.12M for the normal distribution. **Going further:** which method seems most reliable to you at 99.9% with 4,000 days? Reread section 3.1.9 before answering.

### Application 3.2 — EWMA and filtered GARCH: coverage by regime (section 3.1.5)

**Goal.** Reproduce the book's comparison and extend it to other confidence levels.

**Step 1: split.** We calibrate on the first 2,000 days and evaluate on the next 2,000.

```python
training, test = L[:2000], L[2000:]
rt = rg[2000:]
v_fixed = T3.hist_var(training, 0.99)
sig, nu_g, _ = T3.filtered_garch(training, test)         # frozen parameters, volatility filtered day after day
v_garch = np.array([T3.student_var(0, s, nu_g, 0.99) for s in sig])
print("fixed VaR:", round(v_fixed, 2), "| GARCH VaR min / median / max:", np.round(np.quantile(v_garch, [0, .5, 1]), 2))
```
<!--output-->
```text
fixed VaR: 1.75 | GARCH VaR min / median / max: [0.91 1.42 8.86]
```

**Step 2: exception rates.** We count the days when the loss exceeds the VaR, by regime.

```python
for name, v in (("fixed", v_fixed), ("GARCH", v_garch)):
    e = test > v
    print(f"{name:5s} | all {100 * e.mean():.2f}% | calm {100 * e[rt == 'calm'].mean():.2f}% | stress {100 * e[rt == 'stress'].mean():.2f}%")
```
<!--output-->
```text
fixed | all 1.65% | calm 0.61% | stress 10.43%
GARCH | all 1.15% | calm 0.89% | stress 3.32%
```

**Step 3: EWMA.** The variance of the day is $\lambda\sigma_{t-1}^2+(1-\lambda)L_{t-1}^2$ with $\lambda=0.94$; the function `T3.ewma_vol` returns the standard deviation forecast for each next day.

```python
sig_ew = T3.ewma_vol(L)[1999:-1]                         # forecasts for days 2000 to 3999
v_ew = 2.326 * sig_ew
e = test > v_ew
print(f"EWMA | all {100 * e.mean():.2f}% | stress {100 * e[rt == 'stress'].mean():.2f}%")
```
<!--output-->
```text
EWMA | all 1.90% | stress 3.79%
```

**Going further.** Do step 2 again with the VaR at 95% ($z=1.645$): is the coverage better or worse than at 99%? What does it say about the tail when the gap is larger at 99% than at 95%?

### Application 3.3 — Monte Carlo simulation: the distribution changes the tail (section 3.1.4)

**Goal.** Measure how much the simulated VaR depends on the assumed distribution, for a given covariance matrix.

**Step 1: parameters.** The means and the covariance of the five returns.

```python
Sigma = np.cov(r[T3.ASSETS].values.T)
mu_v = r[T3.ASSETS].values.mean(axis=0)
rng = np.random.default_rng(1)
N = 200000
Z = rng.multivariate_normal(np.zeros(5), Sigma, N)       # normal shocks with covariance Sigma
```

**Step 2: simulate for several distributions.** For a Student with $\nu$ degrees of freedom and the same covariance, we divide the shocks by $\sqrt{W/\nu}$ with $W\sim\chi^2_\nu$ and multiply by $\sqrt{(\nu-2)/\nu}$.

```python
def simulated_var(nu, a=0.99):
    X = mu_v + (Z if nu is None else Z * np.sqrt((nu - 2) / nu) / np.sqrt(rng.chisquare(nu, N) / nu)[:, None])
    return T3.hist_var(-(X @ T3.WEIGHTS) * T3.VALUE, a)

for nu in (None, 30, 10, 6, 4):
    print("normal    " if nu is None else f"Student {nu:>2}", "| VaR 99%:", round(simulated_var(nu), 2), "| VaR 99.9%:", round(simulated_var(nu, 0.999), 2))
```
<!--output-->
```text
normal     | VaR 99%: 1.59 | VaR 99.9%: 2.12
Student 30 | VaR 99%: 1.62 | VaR 99.9%: 2.23
Student 10 | VaR 99%: 1.69 | VaR 99.9%: 2.53
Student  6 | VaR 99%: 1.75 | VaR 99.9%: 2.95
Student  4 | VaR 99%: 1.8 | VaR 99.9%: 3.48
```

**Reading the results.** For the same covariance, the lower the degrees of freedom, the higher the VaR at 99.9%, and it is at this level that the distribution matters most. At 99%, the gap is much more modest. **Going further:** why do the normal distribution and the Student with 30 degrees of freedom give almost the same result?

### Application 3.4 — Bootstrapping a tail figure (section 3.1.9)

**Goal.** See how the uncertainty about the VaR depends on the sample size and on the level.

**Step 1: a function that resamples.** We draw with replacement, compute the VaR again, and take the 95% interval.

```python
rng = np.random.default_rng(5)

def interval(x, a, B=600):
    est = [T3.hist_var(rng.choice(x, len(x)), a) for _ in range(B)]
    return np.quantile(est, [0.025, 0.975])
```

**Step 2: vary the size.** We repeat on the last 500, 1,000, 2,000 and 4,000 days.

```python
for n in (500, 1000, 2000, 4000):
    x = L[-n:]
    lo, hi = interval(x, 0.99)
    print(f"n = {n:>4} | VaR 99% = {T3.hist_var(x, 0.99):.2f} | interval [{lo:.2f}, {hi:.2f}] | relative width {100 * (hi - lo) / T3.hist_var(x, 0.99):.0f}%")
```
<!--output-->
```text
n =  500 | VaR 99% = 2.23 | interval [1.69, 3.31] | relative width 73%
n = 1000 | VaR 99% = 1.84 | interval [1.42, 2.26] | relative width 46%
n = 2000 | VaR 99% = 2.21 | interval [1.84, 2.61] | relative width 35%
n = 4000 | VaR 99% = 2.04 | interval [1.74, 2.36] | relative width 30%
```

**Reading the results.** The interval narrows with the sample size, but slowly (like the square root of $n$). **Going further:** do step 2 again for the VaR at 99.9%; how many days would it take for the relative width to be 10%?

### Application 3.5 — A macroeconomic credit stress (sections 3.2.4 to 3.2.7)

**Goal.** Estimate the macro-default model, build a scenario and compute the loss.

**Step 1: estimate.** Regression of the logit of the default rate on growth, unemployment and the change in house prices.

```python
import statsmodels.api as sm
t = pd.read_csv("data/macro_default_rates.csv")
y = np.log(t["default_rate"] / (1 - t["default_rate"]))
X = sm.add_constant(t[["gdp_growth", "unemployment", "housing_change"]])
macro = sm.OLS(y, X).fit()
print(macro.params.round(3).to_dict())
print("R2 =", round(macro.rsquared, 3), "| residual standard deviation of the logit:", round(macro.resid.std(), 3))
```
<!--output-->
```text
{'const': -5.03, 'gdp_growth': -0.401, 'unemployment': 0.245, 'housing_change': -0.063}
R2 = 0.989 | residual standard deviation of the logit: 0.057
```

**Step 2: a scenario and its loss.** We assume, for one year, a growth of −1%, an unemployment rate of 9.5% and a change in house prices of −3% per quarter. The loss is the default rate multiplied by the exposure (\$300M) and the LGD (45%).

```python
x_scen = np.array([1.0, -1.0, 9.5, -3.0])                # constant, growth, unemployment, house prices
rate = 1 / (1 + np.exp(-x_scen @ macro.params.values))
print(f"default rate: {100 * rate:.1f}% | loss: ${rate * 300 * 0.45:.1f}M")
```
<!--output-->
```text
default rate: 10.8% | loss: $14.6M
```

**Step 3: test the robustness.** Estimate the model again on quarters 1 to 40 only and compare the prediction for the same scenario.

```python
tr = t["quarter"] <= 40
m40 = sm.OLS(y[tr], X[tr]).fit()
rate40 = 1 / (1 + np.exp(-x_scen @ m40.params.values))
print(f"prediction for the scenario with the first 40 quarters: {100 * rate40:.1f}%")
```
<!--output-->
```text
prediction for the scenario with the first 40 quarters: 10.5%
```

**Reading the results.** The two estimates of the same scenario are close, because the simulated relation is stable. Imagine that it is not: what would you do to measure this fragility in practice? (Hint: estimate on shifted sub-periods, and compare the coefficients.)

### Application 3.6 — A rate shock on a small bond portfolio (section 3.2.6)

**Goal.** Compare a parallel shock, a steepening shock and the historical scenario of 3.2.6 on three bonds of \$10M.

**Step 1: the bonds and the curve.** Month 120 is the "current" curve.

```python
cb = pd.read_csv("data/yield_curve.csv")
f = T3.curve_at(120, cb)
bonds = [(2, 0.02), (5, 0.03), (10, 0.035)]
P0 = [T3.bond_price(c, m, f) for m, c in bonds]
print("initial prices:", np.round(P0, 2))
```
<!--output-->
```text
initial prices: [ 99.25 102.57 109.16]
```

**Step 2: three shocks.** Parallel, +100 bp; steepening (+0 bp at 1 year, +150 bp at 30 years, interpolated); historical (change observed between months 60 and 90).

```python
chg_hist = cb[cb["month"] == 90].iloc[0, 1:].values.astype(float) - cb[cb["month"] == 60].iloc[0, 1:].values.astype(float)
shocks = {"parallel +100 bp": lambda tt: 0.01,
          "steepening": lambda tt: np.interp(tt, [1, 30], [0.0, 0.015]),
          "historical 60→90": lambda tt: np.interp(tt, T3.MATS, chg_hist)}
for name, shock in shocks.items():
    losses = [10 * (1 - T3.bond_price(c, m, f, shock=shock) / p0) for (m, c), p0 in zip(bonds, P0)]
    print(f"{name:18s} total loss: ${sum(losses):.2f}M | by bond:", np.round(losses, 2))
```
<!--output-->
```text
parallel +100 bp   total loss: $1.44M | by bond: [0.19 0.45 0.81]
steepening         total loss: $0.46M | by bond: [0.01 0.09 0.36]
historical 60→90   total loss: $2.19M | by bond: [0.25 0.66 1.27]
```

**Reading the results.** Which bond concentrates the loss in each scenario? Does a steepening cost more or less than a parallel shock? **Going further:** do step 2 again with a flattening ($+150$ bp at 1 year, $0$ at 30 years).

### Application 3.7 — Aggregate operational loss: with and without a heavy tail (sections 3.3.1 to 3.3.3)

**Goal.** Measure the effect of the choice of the severity distribution on the VaR at 99% of the annual loss.

**Step 1: the data.**

```python
op = pd.read_csv("data/operational_losses.csv")
net = op["net_loss"].values
lam = len(op) / 10
print("incidents per year:", round(lam, 1), "| mean net loss:", f"${net.mean():,.0f}")
```
<!--output-->
```text
incidents per year: 180.2 | mean net loss: $14,238
```

**Step 2: lognormal severity alone.** We fit a normal distribution to $\ln X$ on all the losses and simulate 20,000 years.

```python
mu_l, sg_l = np.log(net).mean(), np.log(net).std()
sev_ln = lambda rng, k: np.exp(rng.normal(mu_l, sg_l, k))
tot_ln = T3.aggregate_loss_mc(lam, sev_ln, n_sim=20000, seed=1)
print(f"lognormal alone | mean ${tot_ln.mean() / 1e6:.2f}M | VaR 99% ${np.quantile(tot_ln, 0.99) / 1e6:.2f}M")
```
<!--output-->
```text
lognormal alone | mean $1.51M | VaR 99% $2.70M
```

**Step 3: lognormal body and GPD tail.** We use the fit of the book (threshold of \$100,000).

```python
par = T3.fit_lda(net)
tot_gpd = T3.aggregate_loss_mc(lam, lambda rng, k: T3.draw_lda(rng, k, par), n_sim=20000, seed=1)
print(f"body + GPD      | mean ${tot_gpd.mean() / 1e6:.2f}M | VaR 99% ${np.quantile(tot_gpd, 0.99) / 1e6:.2f}M")
worst = op.groupby(op["event_date"].str[:4])["net_loss"].sum().max()
print(f"worst year observed: ${worst / 1e6:.2f}M")
```
<!--output-->
```text
body + GPD      | mean $10.56M | VaR 99% $31.89M
worst year observed: $6.72M
```

**Reading the results.** The lognormal alone gives a much lower VaR: it does not see the tail. The GPD raises it sharply, but at the price of great uncertainty (section 3.3.3). **Going further:** cap each loss at \$20M (`cap=20e6` in `T3.draw_lda`) and observe the effect on the VaR at 99%.

### Application 3.8 — A complete backtest (sections 3.4.1 to 3.4.6)

**Goal.** Go through the whole check of a VaR: exceptions, Kupiec, Christoffersen, traffic light.

**Step 1: the rolling forecasts.** `T3.rolling_vars` computes the one-day VaR of four methods for each day from the 1,001st on, using only the days before it.

```python
res = T3.rolling_vars(L)
te = L[1000:]
for name, (v, es) in res.items():
    print(f"{name:14s} mean VaR: ${v.mean():.2f}M | exceptions: {int((te > v).sum())} out of {len(te)}")
```
<!--output-->
```text
historical     mean VaR: $1.97M | exceptions: 44 out of 3000
normal         mean VaR: $1.59M | exceptions: 62 out of 3000
EWMA           mean VaR: $1.47M | exceptions: 56 out of 3000
GARCH-Student  mean VaR: $1.66M | exceptions: 36 out of 3000
```

**Step 2: the tests.** Kupiec on the number, Christoffersen on the sequence.

```python
n = len(te)
for name, (v, es) in res.items():
    e = (te > v).astype(int)
    print(f"{name:14s} Kupiec p = {T3.kupiec(int(e.sum()), n, 0.01)[1]:.4f} | Christoffersen p = {T3.christoffersen_ind(e)[1]:.4f}")
```
<!--output-->
```text
historical     Kupiec p = 0.0163 | Christoffersen p = 0.0289
normal         Kupiec p = 0.0000 | Christoffersen p = 0.1840
EWMA           Kupiec p = 0.0000 | Christoffersen p = 0.1443
GARCH-Student  Kupiec p = 0.2858 | Christoffersen p = 0.3496
```

**Step 3: the traffic light on the last year.** We count the exceptions over the last 250 days and read the zone.

```python
zones = T3.traffic_light_zones()
for name, (v, es) in res.items():
    k = int((te[-250:] > v[-250:]).sum())
    print(f"{name:14s} {k} exceptions over 250 days → {zones.loc[k, 'zone']} zone")
```
<!--output-->
```text
historical     2 exceptions over 250 days → green zone
normal         6 exceptions over 250 days → yellow zone
EWMA           5 exceptions over 250 days → yellow zone
GARCH-Student  4 exceptions over 250 days → green zone
```

**Reading the results.** Do the tests over 3,000 days and the traffic light over 250 days reach the same conclusion? Why is the one-year window less discriminating (section 3.4.5)? **Going further:** compute the backtest of a VaR at 95% ($z=1.645$, EWMA); how many exceptions do we expect?

## Exercises

### Exercise 3.1 ⭐ — VaR and ES on twenty losses (sections 3.1.2 and 3.1.7)

We observe twenty daily losses (in \$ million): 0.3; −0.5; 1.2; 0.8; −0.2; 2.9; 0.1; 0.6; −0.9; 1.7; 0.4; 3.8; −0.3; 0.9; 1.1; 0.2; −0.6; 0.7; 5.2; 1.5. Compute by hand the VaR at 90%, 95% and 99%, then the ES at 90% and 95%.

### Exercise 3.2 ⭐ — Normal VaR of a two-asset portfolio (section 3.1.3)

A \$50M portfolio is invested 60% in asset 1 (daily volatility of 1.2%) and 40% in asset 2 (0.8%), with a correlation of 0.3. Assuming normal losses with mean zero, compute the one-day VaR at 99%, then the sum of the VaRs of each asset taken alone: what is the diversification gain?

### Exercise 3.3 ⭐⭐ — Checking the normal ES numerically (section 3.1.7)

For a standard normal distribution, compute $\varphi(z_\alpha)/(1-\alpha)$ for $\alpha=97.5\%$ and $99\%$, check it by simulation (two million draws) and compare the ES at 97.5% with the VaR at 99%.

### Exercise 3.4 ⭐⭐ — Subadditivity with two loans (section 3.1.8)

Two independent loans of \$1M have a default probability of 3% each, with a loss of \$1M in case of default. Compute by hand, at the 95% level, the VaR and the ES of each loan, then of their sum. Is the VaR subadditive? Is the ES?

### Exercise 3.5 ⭐⭐ — The square-root rule with memory (section 3.1.6)

Daily losses follow $L_t=\varphi L_{t-1}+\varepsilon_t$ with $\varphi=0.2$ and $\varepsilon_t$ normal with standard deviation 1. Compute the standard deviation of the ten-day loss with the exact formula, compare it with $\sqrt{10}$ times the daily standard deviation, and check by simulation. What becomes of the ten-day VaR given by the square-root rule?

### Exercise 3.6 ⭐ — Default rate and loss of a scenario (section 3.2.5)

The following model is estimated on our data:
$$\ln\dfrac{p}{1-p}=-5.03-0.401\,\text{growth}+0.245\,\text{unemployment}-0.063\,\text{housing}.$$
For a growth of −1%, an unemployment rate of 9% and a change in house prices of −2%, compute the default rate, then the annual loss on an exposure of \$200M with an LGD of 45%.

### Exercise 3.7 ⭐⭐ — Duration and convexity of a bond (section 3.2.6)

A 5-year bond with an annual coupon of 4% and a face value of 100 is discounted on a flat curve at 3%. Compute its price, its modified duration and its convexity (by numerical differentiation), then compare, for a parallel shock of +100 bp and of +300 bp, the exact change in price with the approximations by duration alone and by duration with convexity.

### Exercise 3.8 ⭐⭐⭐ — Reverse stress and sensitivity to the LGD (section 3.2.7)

Taking up the family of scenarios of 3.2.7 (from the baseline $s=0$ to the severe scenario $s=1$), find the intensity $s^\star$ that uses up a cushion of \$30M on an exposure of \$500M, for LGDs of 40%, 46% and 55%. How do the growth and the unemployment of the fatal scenario vary? Comment on the role of the LGD, which is not observed at the time of the stress.

### Exercise 3.9 ⭐⭐ — Risk contributions (section 3.3.4)

Three assets with weights 50%, 30% and 20% have daily volatilities of 1.0%, 1.5% and 0.5%, with correlations of 0.6 (assets 1–2), 0.1 (1–3) and 0 (2–3). Compute the volatility of the portfolio and the contribution of each asset (as a share of the total). Which asset contributes most, and how does that compare with its weight?

### Exercise 3.10 ⭐⭐ — Aggregate loss of a frequency-severity model (sections 3.3.1 and 3.3.3)

The incidents of a business line arrive according to a Poisson distribution with parameter 20 per year, with lognormal losses of parameters $\mu=9$ and $\sigma=1.5$ (in \$). Compute the expected value and the standard deviation of the annual loss with the exact formulas, then simulate 200,000 years to estimate the VaR at 99.9%. Compare with the normal approximation, the expected value plus $z_{99.9\%}$ standard deviations.

### Exercise 3.11 ⭐ — Kupiec and the traffic light (sections 3.4.2 and 3.4.6)

A model of the VaR at 99% produced 10 exceptions in 500 days. Compute Kupiec's statistic and its p-value. Over another window of 250 days, it produced 7 exceptions: in which zone of the traffic light is it, and with what cumulative probability?

### Exercise 3.12 ⭐⭐⭐ — Checking an expected shortfall (section 3.4.7)

With the rolling forecasts of section 3.4.4, compute, for the historical method and for GARCH-Student, the mean gap between the realized loss and the forecast ES on exception days. Give a bootstrap confidence interval and say whether the ES is compatible with the realized losses.

## Solutions

### Solution 3.1

Sorted: −0.9; −0.6; −0.5; −0.3; −0.2; 0.1; 0.2; 0.3; 0.4; 0.6; 0.7; 0.8; 0.9; 1.1; 1.2; 1.5; 1.7; 2.9; 3.8; 5.2. The rank of the VaR is $\lceil\alpha n\rceil$ with $n=20$: rank 18 at 90%, 19 at 95%, 20 at 99%.

```python
x = np.array([0.3, -0.5, 1.2, 0.8, -0.2, 2.9, 0.1, 0.6, -0.9, 1.7, 0.4, 3.8, -0.3, 0.9, 1.1, 0.2, -0.6, 0.7, 5.2, 1.5])
for a in (0.90, 0.95, 0.99):
    print(a, "rank", int(np.ceil(a * 20)), "VaR", T3.hist_var(x, a), "ES", round(T3.hist_es(x, a), 3))
```
<!--output-->
```text
0.9 rank 18 VaR 2.9 ES 3.967
0.95 rank 19 VaR 3.8 ES 4.5
0.99 rank 20 VaR 5.2 ES 5.2
```

The VaR is 2.9 (90%), 3.8 (95%) and 5.2 (99%). The ES at 90% is the mean of the three largest losses, $(2.9+3.8+5.2)/3=3.967$; at 95%, the mean of the two largest, $(3.8+5.2)/2=4.5$. At 99%, the VaR and the ES coincide (5.2): with twenty observations, the 1% tail contains only one value. The moral: we cannot speak of a 99% quantile without enough data.

### Solution 3.2

With $w=(0.6,\,0.4)$ and $V=50$, the variance of the return is
$$\sigma_p^2=0.36\times1.44\times10^{-4}+0.16\times0.64\times10^{-4}+2\times0.6\times0.4\times0.3\times(0.012\times0.008)=7.59\times10^{-5},$$
so $\sigma_p=0.871\%$ and the daily loss has a standard deviation of $0.871\%\times50=0.436$ million dollars. The VaR at 99% is $2.326\times0.436\approx1.01$ million dollars.

```python
w, vol, rho, V = np.array([0.6, 0.4]), np.array([0.012, 0.008]), 0.3, 50.0
S = np.array([[vol[0] ** 2, rho * vol[0] * vol[1]], [rho * vol[0] * vol[1], vol[1] ** 2]])
sp = np.sqrt(w @ S @ w) * V
z = stats.norm.ppf(0.99)
total = z * (w * vol).sum() * V
print("standard deviation", round(sp, 4), "| VaR 99%", round(z * sp, 3), "| sum of the VaRs", round(total, 3), "| gain", round(total - z * sp, 3))
```
<!--output-->
```text
standard deviation 0.4356 | VaR 99% 1.013 | sum of the VaRs 1.21 | gain 0.196
```

The VaR of the portfolio (\$1.01M) is lower than the sum of the individual VaRs (\$1.21M): the diversification gain is about \$0.2M, or 16% of the sum. It would disappear if the correlation were 1.

### Solution 3.3

```python
for a in (0.975, 0.99):
    z = stats.norm.ppf(a)
    print(a, "z =", round(z, 4), "| phi(z)/(1-a) =", round(stats.norm.pdf(z) / (1 - a), 4))
rng = np.random.default_rng(0)
Z = rng.standard_normal(2_000_000)
for a in (0.975, 0.99):
    q = np.quantile(Z, a)
    print(a, "simulated ES:", round(Z[Z >= q].mean(), 4))
```
<!--output-->
```text
0.975 z = 1.96 | phi(z)/(1-a) = 2.3378
0.99 z = 2.3263 | phi(z)/(1-a) = 2.6652
0.975 simulated ES: 2.341
0.99 simulated ES: 2.6663
```

The formula and the simulation agree (2.338 at 97.5%; 2.665 at 99%). The VaR at 99% of the standard normal distribution is $z=2.326$: the ES at 97.5% (2.338) is almost identical. **Interpretation.** For normal losses, moving from the 99% VaR to the 97.5% ES changes almost nothing; with heavy tails, the ES is larger, because it averages the extreme losses that the VaR ignores.

### Solution 3.4

At 95%, for one loan, $P(L=0)=0.97\ge0.95$, so $\mathrm{VaR}=0$; the sum of the VaRs is 0. For the two loans, $P(L=0)=0.97^2=0.9409<0.95$, so $\mathrm{VaR}=1$. The VaR of the total (1) **exceeds** the sum (0): it is **not** subadditive.

For the ES, one loan gives $\mathrm{ES}=(0.03\times1)/0.05=0.6$, that is, 1.2 for two. The total, with $P(L=1)=0.0582$ and $P(L=2)=0.0009$, gives
$$\mathrm{ES}=\frac{(0.9991-0.95)\times1+0.0009\times2}{0.05}=1.018\le1.2:$$
the ES **is** subadditive here.

```python
p = 0.03
pr = {0: (1 - p) ** 2, 1: 2 * p * (1 - p), 2: p ** 2}
print("P(L=0), P(L=1), P(L=2):", {k: round(v, 4) for k, v in pr.items()})
es_sum = 2 * (p * 1) / 0.05
es_total = ((0.9991 - 0.95) * 1 + 0.0009 * 2) / 0.05
print("ES each", round(p / 0.05, 3), "| sum of the ES", es_sum, "| ES of the total", round(es_total, 3))
```
<!--output-->
```text
P(L=0), P(L=1), P(L=2): {0: 0.9409, 1: 0.0582, 2: 0.0009}
ES each 0.6 | sum of the ES 1.2 | ES of the total 1.018
```

### Solution 3.5

For an AR(1), $\mathrm{Var}(L_t)=\sigma_\varepsilon^2/(1-\varphi^2)$ and
$$\mathrm{Var}(S_h)=\mathrm{Var}(L)\left[h+2\sum_{k=1}^{h-1}(h-k)\varphi^k\right].$$

```python
phi, h = 0.2, 10
var_L = 1 / (1 - phi ** 2)
factor = h + 2 * sum((h - k) * phi ** k for k in range(1, h))
print("10-day standard deviation (exact):", round(np.sqrt(var_L * factor), 4), "| root of 10 times the daily standard deviation:", round(np.sqrt(h * var_L), 4))
rng = np.random.default_rng(2)
eps = rng.standard_normal((100000, 60))
x = np.zeros_like(eps)
for t_ in range(1, 60):
    x[:, t_] = phi * x[:, t_ - 1] + eps[:, t_]
S = x[:, 49:59].sum(axis=1)
print("simulated standard deviation:", round(S.std(), 4))
```
<!--output-->
```text
10-day standard deviation (exact): 3.8696 | root of 10 times the daily standard deviation: 3.2275
simulated standard deviation: 3.8623
```


The exact ten-day standard deviation is 3.87, against 3.23 with the square-root rule: the rule **underestimates** the risk, which is in reality 20% higher than it says, and so the (normal) ten-day VaR is underestimated in the same proportion. Positive autocorrelation makes losses pile up. With $\varphi<0$ (mean reversion), the rule would instead overestimate.

### Solution 3.6

The logit is $-5.03+0.401+0.245\times9+0.063\times2=-2.298$; the rate is $1/(1+e^{2.298})\approx9.1\%$; the annual loss is $0.091\times200\times0.45\approx8.2$ million dollars.

```python
logit = -5.03 - 0.401 * (-1) + 0.245 * 9 - 0.063 * (-2)
p = 1 / (1 + np.exp(-logit))
print(f"logit {logit:.3f} | rate {100 * p:.2f}% | loss ${p * 200 * 0.45:.2f}M")
```
<!--output-->
```text
logit -2.298 | rate 9.13% | loss $8.22M
```

### Solution 3.7

```python
y0 = 0.03
flat = lambda tt: y0
price = lambda ch=0.0: T3.bond_price(0.04, 5, flat, shock=lambda tt: ch)
P, h = price(), 1e-4
D = -(price(h) - price(-h)) / (2 * h * P)
C = (price(h) + price(-h) - 2 * P) / (h * h * P)
print("price", round(P, 3), "| modified duration", round(D, 3), "| convexity", round(C, 2))
for ch in (0.01, 0.03):
    print(f"+{int(ch * 1e4)} bp | exact {100 * (price(ch) / P - 1):.2f}% | duration {100 * (-D * ch):.2f}% | duration + convexity {100 * (-D * ch + 0.5 * C * ch ** 2):.2f}%")
```
<!--output-->
```text
price 104.58 | modified duration 4.504 | convexity 25.57
+100 bp | exact -4.38% | duration -4.50% | duration + convexity -4.38%
+300 bp | exact -12.43% | duration -13.51% | duration + convexity -12.36%
```

Duration alone overestimates the fall; adding convexity clearly reduces the gap, which stays tiny at +100 bp and is more visible at +300 bp (a Taylor expansion is a local expansion). With a face value of 100, a coupon of 4% and a rate of 3%, the price is above par, which is consistent with a coupon higher than the yield.

### Solution 3.8

```python
from scipy import optimize
import statsmodels.api as sm
t = pd.read_csv("data/macro_default_rates.csv")
y = np.log(t["default_rate"] / (1 - t["default_rate"]))
macro = sm.OLS(y, sm.add_constant(t[["gdp_growth", "unemployment", "housing_change"]])).fit()
base = t.iloc[-4:][["gdp_growth", "unemployment", "housing_change"]].mean().values
sev = np.array([-3.0, 11.0, -6.0])

def loss(s, lgd, ead=500.0):
    gdp, unemp_end, housing = base + s * (sev - base)
    unemp = np.linspace(base[1], unemp_end, 5)[1:]
    Xs = np.column_stack([np.ones(4), np.full(4, gdp), unemp, np.full(4, housing)])
    return (1 / (1 + np.exp(-Xs @ macro.params.values))).mean() * ead * lgd

for lgd in (0.40, 0.46, 0.55):
    s = optimize.brentq(lambda s: loss(s, lgd) - 30.0, 0, 1.5)
    gdp, unemp_end, housing = base + s * (sev - base)
    print(f"LGD {lgd:.2f} | s* = {s:.2f} | growth {gdp:.2f}% | unemployment {unemp_end:.2f}%")
```
<!--output-->
```text
LGD 0.40 | s* = 0.71 | growth -1.74% | unemployment 10.20%
LGD 0.46 | s* = 0.65 | growth -1.46% | unemployment 10.02%
LGD 0.55 | s* = 0.57 | growth -1.11% | unemployment 9.80%
```

The higher the LGD, the fewer defaults it takes to use up the cushion: the fatal scenario moves closer to the baseline, which means that a **milder** recession is enough. The LGD itself is not observed at the time of a crisis (recoveries spread over several years) and **it increases in a recession** (collateral loses value): a stress that sets the LGD at its calm-period mean underestimates the loss. This is why we also test "crisis" LGDs.

### Solution 3.9

```python
w = np.array([0.5, 0.3, 0.2])
vol = np.array([0.010, 0.015, 0.005])
corr = np.array([[1, 0.6, 0.1], [0.6, 1, 0.0], [0.1, 0.0, 1]])
S = corr * np.outer(vol, vol)
sp = np.sqrt(w @ S @ w)
contrib = w * (S @ w) / sp ** 2
print(f"portfolio volatility: {100 * sp:.4f}% | contributions (%):", np.round(100 * contrib, 1), "| sum:", round(contrib.sum(), 6))
```
<!--output-->
```text
portfolio volatility: 0.8617% | contributions (%): [52.5 45.5  2. ] | sum: 1.0
```

Asset 1 weighs 50% and supplies about 52% of the risk; asset 2, which weighs only 30%, supplies about 45% of it because it is the most volatile and is correlated with asset 1; asset 3 weighs 20% but contributes only 2% (very low volatility, correlations close to zero): **the weight is not the contribution**. The contributions sum to 1 by construction (Euler's theorem).

### Solution 3.10

For a compound Poisson distribution, $\mathbb E[S]=\lambda\,\mathbb E[X]$ and $\mathrm{Var}(S)=\lambda\,\mathbb E[X^2]$, with $\mathbb E[X]=e^{\mu+\sigma^2/2}$ and $\mathbb E[X^2]=e^{2\mu+2\sigma^2}$.

```python
lam_, mu_, sg_ = 20, 9.0, 1.5
mean = lam_ * np.exp(mu_ + sg_ ** 2 / 2)
std = np.sqrt(lam_ * np.exp(2 * mu_ + 2 * sg_ ** 2))
tot = T3.aggregate_loss_mc(lam_, lambda rng, k: np.exp(rng.normal(mu_, sg_, k)), n_sim=200000, seed=4)
print(f"exact mean {mean:,.0f} | simulated {tot.mean():,.0f} | exact standard deviation {std:,.0f} | simulated {tot.std():,.0f}")
print(f"simulated VaR 99.9%: {np.quantile(tot, 0.999):,.0f} | normal approximation: {mean + 3.0902 * std:,.0f}")
```
<!--output-->
```text
exact mean 499,185 | simulated 498,919 | exact standard deviation 343,817 | simulated 345,670
simulated VaR 99.9%: 3,418,811 | normal approximation: 1,561,650
```


The simulation gives back the exact values of the mean and the standard deviation, to within the simulation error. The simulated VaR at 99.9% is 2.19 times the normal approximation: the annual loss is very asymmetric, and a bell curve with the same mean and the same standard deviation does not describe it.

### Solution 3.11

```python
lr, p = T3.kupiec(10, 500, 0.01)
print("Kupiec: LR =", round(lr, 3), "| p-value =", round(p, 4))
zt = T3.traffic_light_zones()
print("7 exceptions over 250 days:", zt.loc[7, "zone"], "| cumulative probability", round(zt.loc[7, "cumulative_prob"], 4))
```
<!--output-->
```text
Kupiec: LR = 3.914 | p-value = 0.0479
7 exceptions over 250 days: yellow | cumulative probability 0.996
```

With 10 exceptions for 5 expected, the statistic exceeds 3.84 and the test rejects the hypothesis of a 1% rate at the 5% level (the p-value is below 0.05). Over 250 days, 7 exceptions put the model in the **yellow zone** (the cumulative probability of 7 or fewer under the right model is about 99.6%, above 95% but below 99.99%).

### Solution 3.12

```python
res = T3.rolling_vars(L)
te = L[1000:]
rng = np.random.default_rng(8)
for name in ("historical", "GARCH-Student"):
    v, es = res[name]
    exc = te > v
    gap = te[exc] - es[exc]
    avg = gap.mean()
    b = [rng.choice(gap, len(gap)).mean() for _ in range(2000)]
    lo, hi = np.quantile(b, [0.025, 0.975])
    print(f"{name:14s} | {exc.sum()} exceptions | mean gap ${avg:.2f}M | 95% interval [{lo:.2f}, {hi:.2f}]")
```
<!--output-->
```text
historical     | 44 exceptions | mean gap $0.27M | 95% interval [0.02, 0.55]
GARCH-Student  | 36 exceptions | mean gap $0.16M | 95% interval [-0.05, 0.40]
```

If the ES were perfect, the mean gap between the realized loss and the forecast ES on exception days would be close to zero. An interval that contains zero does not allow us to reject the forecast; a strictly positive interval indicates that the ES **underestimates** the loss. Here, the interval of the historical method ([0.02, 0.55]) just excludes zero: its ES is too low; that of GARCH-Student contains zero: its ES remains compatible with the realized losses. With around forty exceptions, the precision is low: we can only conclude on large gaps, a reminder of why checking an ES is more delicate than checking a VaR (section 3.4.7).


---

# Chapter 4: Regulatory Frameworks — exercises and applications

> 🧭 This workbook chapter goes with chapter 4 of the book. The **applications** redo step by step what the book summarized: the IRB capital of a loan portfolio, the simulation of the loss at the 99.9% quantile, the procyclicality of capital, the aggregation of an insurer's solvency capital, its risk margin and its resistance to shocks, the contractual service margin of IFRS 17, the comparison of Takaful models, and the detection of suspicious transactions. The **exercises** (⭐ to ⭐⭐⭐) rely on the sections of the book; each has its solution at the end of the file. All the parameters (coefficients, correlation matrix, fee rates, alert thresholds) are **illustrative values**; nothing here is legal, accounting, or financial advice, and the regulatory texts in force in your jurisdiction take precedence.

## Setup

A single cell reloads the data and refits the book's probability of default model (a logistic regression estimated on one half of the sample, applied to the other half), along with the functions of the chapter, kept in `build/tools_ch04.py`: IRB formula, aggregation of the solvency capital, simulation of a Takaful fund, features per account for anti-money laundering. All the data are **simulated** (fixed seeds).

```python
import os, sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np
import pandas as pd
from scipy.stats import norm
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from tools_ch04 import *

loans = load("consumer_loans.csv")
recov = load("recoveries.csv")
Xc = pd.get_dummies(loans.drop(columns=["loan_id", "default_12m"]), drop_first=True).astype(float)
Xc = Xc.fillna(Xc.median())
Xa, Xb, ya, yb = train_test_split(Xc, loans["default_12m"], test_size=0.5, random_state=0)
mu_c, sd_c = Xa.mean(), Xa.std()
pd_hat = LogisticRegression(max_iter=3000).fit((Xa - mu_c) / sd_c, ya).predict_proba((Xb - mu_c) / sd_c)[:, 1]
LGD = round(recov["realized_lgd"].mean(), 2)
pf = pd.DataFrame({"pd": np.clip(pd_hat, 0.0003, 0.60), "ead": loans.loc[Xb.index, "amount"].values * 0.7, "default": yb.values})
EAD = pf["ead"].sum()
print("loans:", len(pf), "| exposure ($ million):", round(EAD / 1e6, 1), "| LGD:", LGD, "| average PD:", round(pf["pd"].mean(), 4))
```
<!--output-->
```text
loans: 20000 | exposure ($ million): 135.5 | LGD: 0.46 | average PD: 0.0582
```

## Applications

### Application 4.1 — The IRB capital of a portfolio, from PD to risk weight

*Sections 4.1.4 and 4.1.5 of the book.* **Goal**: compute the expected loss, the capital, and the risk-weighted assets of a loan portfolio, then look at **where** the capital is concentrated.

**Step 1: the capital of each loan.** `k_retail` applies the "other retail exposures" formula: asset correlation as a function of the PD, no maturity adjustment, PD floor at 0.03% (the Basel II value; finalized Basel III raised it, to be checked in the text in force).

```python
pf["k"] = k_retail(pf["pd"], LGD)                 # capital per dollar of exposure
pf["rwa"] = 12.5 * pf["k"] * pf["ead"]            # risk-weighted assets
EL = (pf["pd"] * LGD * pf["ead"]).sum()
print("expected loss: $%.2fM (%.2f%%)" % (EL / 1e6, 100 * EL / EAD))
print("IRB capital  : $%.2fM (%.2f%%)" % ((pf["k"] * pf["ead"]).sum() / 1e6, 100 * (pf["k"] * pf["ead"]).sum() / EAD))
print("IRB RWA      : $%.1fM (average weight %.1f%%) against $%.1fM standardized at 75%%" % (
    pf["rwa"].sum() / 1e6, 100 * pf["rwa"].sum() / EAD, 0.75 * EAD / 1e6))
```
<!--output-->
```text
expected loss: $4.47M (3.30%)
IRB capital  : $7.44M (5.49%)
IRB RWA      : $93.0M (average weight 68.6%) against $101.6M standardized at 75%
```

**Step 2: where is the capital?** We split the portfolio into five PD classes of equal size (quintiles) and look, for each class, at the average PD, the IRB risk weight, and the share of the total capital.

```python
pf["class"] = pd.qcut(pf["pd"], 5, labels=["C1 (safe)", "C2", "C3", "C4", "C5 (risky)"])
g = pf.groupby("class", observed=True)
tab = pd.DataFrame({"average PD (%)": 100 * g["pd"].mean(), "exposure ($M)": g["ead"].sum() / 1e6,
                    "IRB weight (%)": 100 * g["rwa"].sum() / g["ead"].sum(),
                    "share of capital (%)": 100 * g["rwa"].sum() / pf["rwa"].sum(),
                    "observed defaults (%)": 100 * g["default"].mean()})
print(tab.round(1).to_string())
```
<!--output-->
```text
            average PD (%)  exposure ($M)  IRB weight (%)  share of capital (%)  observed defaults (%)
class                                                                                                 
C1 (safe)              1.0           22.7            44.3                  10.8                    1.0
C2                     2.2           24.2            60.3                  15.7                    2.7
C3                     3.6           25.5            65.7                  18.0                    4.0
C4                     6.0           27.6            69.4                  20.6                    6.2
C5 (risky)            16.3           35.5            91.3                  34.9                   16.2
```

**Step 3: IRB against standardized, class by class.** The standardized weight (75%) does not depend on the class: in which classes is the internal model more favorable, and in which is it more severe?

```python
tab["IRB gain vs standardized (points of weight)"] = 75 - tab["IRB weight (%)"]
print(tab[["IRB weight (%)", "IRB gain vs standardized (points of weight)"]].round(1).to_string())
```
<!--output-->
```text
            IRB weight (%)  IRB gain vs standardized (points of weight)
class                                                                  
C1 (safe)             44.3                                         30.7
C2                    60.3                                         14.7
C3                    65.7                                          9.3
C4                    69.4                                          5.6
C5 (risky)            91.3                                        -16.3
```

**Reading the result.** The expected loss is \$4.47M (3.3% of the exposure) and the capital \$7.44M (5.5%), an average risk weight of 68.6% against 75% in the standardized approach. **Capital is concentrated on the bad borrowers**: the riskiest class (C5, average PD 16%) makes up only 26% of the exposure but carries **35% of the capital**; its risk weight (91%) is the only one to exceed the standardized 75% (16 points more), while the safest class (C1, PD 1%) is at 44%, 31 points less. The internal model is therefore **more favorable for good borrowers and more severe for bad ones**: this is what a risk-sensitive framework does. The defaults observed by class (1.0%, 2.7%, 4.0%, 6.2%, 16.2%) follow the average PD: the PD model is well calibrated, which the capital takes for granted.

**Going further.** (1) Replace the average LGD with an LGD by type of security (`recoveries.csv`): what happens to the capital? (2) Apply the "corporates" formula (`k_corporate`, maturity 2.5 years) to the same portfolio: by how much does the capital increase? Does it make sense for loans to individuals? (3) The PDs exceed 0.5 for a few loans: cap them at 0.30 and measure the effect.

### Application 4.2 — Simulating the loss at the 99.9% quantile: granularity and correlation

*Sections 4.1.4 and 4.1.6 of the book.* **Goal**: recover the IRB formula by simulation, and measure the effect of the size of the portfolio and of the asset correlation.

**Step 1: a simulation.** We draw 200,000 "years" for a portfolio of 20,000 loans with a PD of 6% and an asset correlation of 4.6%.

```python
p0, rho0 = 0.06, float(rho_other_retail(0.06))
losses = vasicek_portfolio_loss(p0, rho0, 20000, 200000, seed=3)
q_sim = np.quantile(losses, 0.999)
q_for = float(k_vasicek(p0, 1.0, rho0)) + p0
print("rho = %.4f | simulated mean loss = %.4f | simulated quantile = %.4f | formula = %.4f" % (rho0, losses.mean(), q_sim, q_for))
```
<!--output-->
```text
rho = 0.0459 | simulated mean loss = 0.0600 | simulated quantile = 0.1811 | formula = 0.1804
```

**Step 2: granularity.** The formula assumes infinitely many small loans. What happens to the quantile with 50, 200, 1,000, or 20,000 loans?

```python
res = {}
for n in (50, 200, 1000, 20000):
    L = vasicek_portfolio_loss(p0, rho0, n, 200000, seed=4)
    res[n] = round(float(np.quantile(L, 0.999)), 4)
print("99.9% quantile by number of loans:", res, "| formula:", round(q_for, 4))
```
<!--output-->
```text
99.9% quantile by number of loans: {50: 0.24, 200: 0.2, 1000: 0.183, 20000: 0.1795} | formula: 0.1804
```

**Step 3: the correlation.** The correlation is imposed by the text; what happens if the true one is twice as large?

```python
for r in (0.02, rho0, 0.09, 0.18):
    L = vasicek_portfolio_loss(p0, r, 20000, 200000, seed=5)
    print("rho = %.3f: simulated 99.9%% quantile = %.4f | by the formula = %.4f" % (r, np.quantile(L, 0.999), float(k_vasicek(p0, 1.0, r)) + p0))
```
<!--output-->
```text
rho = 0.020: simulated 99.9% quantile = 0.1287 | by the formula = 0.1294
rho = 0.046: simulated 99.9% quantile = 0.1793 | by the formula = 0.1804
rho = 0.090: simulated 99.9% quantile = 0.2529 | by the formula = 0.2553
rho = 0.180: simulated 99.9% quantile = 0.3897 | by the formula = 0.3939
```

**Reading the result.** For 20,000 loans, the simulated quantile (0.1811) is within 0.4% of the formula (0.1804): the gap is simulation noise. **Granularity** matters much more: with 50 loans the 99.9% quantile is 0.24, with 200 loans 0.20, with 1,000 loans 0.183; it meets the formula (0.1795 for 20,000 loans, 0.1804 by the formula) only with many loans. A portfolio of a few dozen large loans therefore cannot be handled by the IRB formula without a concentration adjustment: this is the purpose of Pillar 2. As for the **correlation**, it is the most influential parameter: the quantile goes from 0.129 for $\rho=0.02$ to 0.390 for $\rho=0.18$, a factor of 3. The simulation confirms the formula for each of the values.

**Going further.** Plot the histogram of `losses` and mark the expected loss and the quantile on it; compute the **99% quantile** and the **99.99% quantile**: by how much would the capital change if the regulator changed the confidence level?

### Application 4.3 — The procyclicality of capital

*Section 4.1.6 of the book.* **Goal**: measure what happens when the PD used is that of the moment (*point in time*) rather than the average over the cycle (*through the cycle*).

**Step 1: the data.** `macro_default_rates.csv` gives the default rate of a portfolio over 80 quarters. We take it as the PD of the moment.

```python
macro = load("macro_default_rates.csv")
macro["pd_pit"] = macro["default_rate"]
macro["pd_ttc"] = macro["pd_pit"].mean()
print("default rate: mean %.2f%% | minimum %.2f%% | maximum %.2f%% (quarter %d)" % (
    100 * macro["pd_pit"].mean(), 100 * macro["pd_pit"].min(), 100 * macro["pd_pit"].max(), macro.loc[macro["pd_pit"].idxmax(), "quarter"]))
```
<!--output-->
```text
default rate: mean 3.06% | minimum 0.99% | maximum 12.83% (quarter 52)
```

**Step 2: capital depending on the PD.** For an LGD of 46%, we compute the capital per dollar of exposure with the PD of the moment, with the average PD, and with a **smoothed** PD (moving average over 16 quarters).

```python
macro["k_pit"] = k_retail(macro["pd_pit"], LGD)
macro["k_ttc"] = k_retail(macro["pd_ttc"], LGD)
macro["pd_smooth"] = macro["pd_pit"].rolling(16, min_periods=1).mean()
macro["k_smooth"] = k_retail(macro["pd_smooth"], LGD)
peak = macro["pd_pit"].idxmax()
print("capital at the peak of the crisis: moment %.2f%% | cycle average %.2f%% | smoothed %.2f%%" % (
    100 * macro.loc[peak, "k_pit"], 100 * macro.loc[peak, "k_ttc"], 100 * macro.loc[peak, "k_smooth"]))
print("minimum / maximum capital (moment): %.2f%% / %.2f%%" % (100 * macro["k_pit"].min(), 100 * macro["k_pit"].max()))
```
<!--output-->
```text
capital at the peak of the crisis: moment 6.78% | cycle average 5.15% | smoothed 5.04%
minimum / maximum capital (moment): 3.73% / 6.78%
```

**Step 3: the bank's ratio.** Suppose the bank holds capital equal to 1.3 times the **average** IRB requirement (computed with the average PD) and does not increase it. What ratio of "capital held / capital required" does it get, quarter after quarter?

```python
held = 1.3 * macro["k_ttc"].iloc[0]
for name in ("k_pit", "k_smooth"):
    ratio = held / macro[name]
    print("%-8s: minimum ratio %.2f (quarter %d) | quarters below 1.00: %d" % (name, ratio.min(), macro.loc[ratio.idxmin(), "quarter"], int((ratio < 1).sum())))
```
<!--output-->
```text
k_pit   : minimum ratio 0.99 (quarter 52) | quarters below 1.00: 1
k_smooth: minimum ratio 1.23 (quarter 65) | quarters below 1.00: 0
```

**Reading the result.** At the peak of the crisis (quarter 52, default rate of 12.8%), the capital computed with the PD of the moment is 6.78% of the exposure, against 5.15% with the average PD of the cycle: **+32%** in the middle of a crisis; from trough (3.73%) to peak (6.78%), it increases by **82%**. A bank holding capital equal to 1.3 times the average requirement would see its ratio fall to 0.99: for one quarter it goes **below the requirement**, although the capital it holds has not moved. With a PD smoothed over 16 quarters, the ratio does not fall below 1.23, but the requirement **reacts late** (the minimum comes in quarter 65, after the crisis): smoothing removes procyclicality at the price of capital that is underestimated when the crisis breaks out. Neither solution is free: hence countercyclical buffers, which ask for more capital **before** the crisis.

**Going further.** A **countercyclical buffer** means requiring more capital when credit is growing fast. Define a buffer proportional to the gap between the smoothed PD and its mean, and see whether it flattens the ratio.

### Application 4.4 — Aggregating the modules of the solvency capital

*Sections 4.2.4 and 4.2.5 of the book.* **Goal**: compute an insurer's solvency capital requirement by aggregating modules, measure diversification, and test the sensitivity to the correlation matrix.

**Step 1: the reference calculation.** The modules are those of the book (in \$ million): market 110, counterparty default 20, life 30, health 45, non-life 140.

```python
modules = ["market", "default", "life", "health", "non-life"]
charges = np.array([110, 20, 30, 45, 140.])
corr = np.array([[1, .25, .25, .25, .25], [.25, 1, .25, .25, .5], [.25, .25, 1, .25, 0],
                 [.25, .25, .25, 1, .5], [.25, .5, 0, .5, 1]])
bscr = aggregate(charges, corr)
print("sum %.0f | basic SCR %.1f | diversification %.1f (%.1f%%)" % (charges.sum(), bscr, charges.sum() - bscr, 100 * (charges.sum() - bscr) / charges.sum()))
```
<!--output-->
```text
sum 345 | basic SCR 241.8 | diversification 103.2 (29.9%)
```

**Step 2: extreme cases and a variant.** Correlation 1 everywhere (no diversification), 0 everywhere (independent modules), the reference matrix, and the same matrix with a correlation of 0.5 between market and non-life (a great storm that also brings the markets down).

```python
R1 = np.ones((5, 5))
R0 = np.eye(5)
Rv = corr.copy(); Rv[0, 4] = Rv[4, 0] = 0.5
for name, R in (("correlation 1", R1), ("reference", corr), ("market/non-life at 0.5", Rv), ("correlation 0", R0)):
    print("%-22s basic SCR %.1f" % (name, aggregate(charges, R)))
```
<!--output-->
```text
correlation 1          basic SCR 345.0
reference              basic SCR 241.8
market/non-life at 0.5 basic SCR 257.2
correlation 0          basic SCR 187.1
```

**Step 3: the contribution of each module.** The derivative of the basic SCR with respect to a charge is called its **marginal contribution**; the sum of the contributions (charge × derivative) gives back the basic SCR (Euler's theorem).

```python
contrib = charges * (corr @ charges) / bscr
print(pd.DataFrame({"module": modules, "charge": charges, "contribution": contrib.round(1), "share (%)": (100 * contrib / bscr).round(1)}).to_string(index=False))
print("sum of the contributions:", round(contrib.sum(), 1), "= basic SCR", round(bscr, 1))
```
<!--output-->
```text
  module  charge  contribution  share (%)
  market   110.0          76.8       31.7
 default    20.0          11.3        4.7
    life    30.0           9.1        3.8
  health    45.0          28.8       11.9
non-life   140.0         115.8       47.9
sum of the contributions: 241.8 = basic SCR 241.8
```

**Reading the result.** Diversification is considerable but **depends on the matrix**: the basic SCR is \$345M if everything is perfectly correlated, \$241.8M with the reference matrix, \$187.1M if the modules were independent. Changing a **single** correlation (market/non-life from 0.25 to 0.5) takes it to \$257.2M (+\$15.4M, +6%). The contributions show that **the two largest modules carry 80% of the basic SCR** (non-life 47.9%, market 31.7%) although they represent 72.5% of the sum of the charges: the small modules benefit more from diversification, the large ones less. The sum of the contributions gives back exactly the basic SCR (homogeneity of degree 1).

**Going further.** The non-life module itself aggregates sub-modules (premiums and reserves, catastrophes): split the \$140M into 120 and 60 with a correlation of 0.25, and check whether the overall total stays consistent.

### Application 4.5 — Risk margin and resistance to shocks

*Sections 4.2.3 and 4.2.6 of the book.* **Goal**: compute the risk margin with the cost of capital method, see how it depends on the run-off pattern, then test the solvency ratio after market shocks.

**Step 1: the risk margin.** We take the SCR of the book (\$253.8M), a cost of capital of 6%, and discounting at 2%. Three run-off patterns for the commitments: fast, central, slow.

```python
scr = bscr + 12.0                                       # with $12M of operational risk
def risk_margin(scr0, pattern, rate=0.02, c=0.06):
    return c * sum(scr0 * m / (1 + rate) ** (t + 1) for t, m in enumerate(pattern))
patterns = {"fast": [1, .5, .2, .05], "central": [1, .7, .45, .25, .1], "slow": [1, .85, .7, .55, .4, .28, .18, .1, .05]}
RM = {name: risk_margin(scr, m) for name, m in patterns.items()}
print({name: round(v, 1) for name, v in RM.items()})
```
<!--output-->
```text
{'fast': 25.8, 'central': 36.5, 'slow': 58.8}
```

**Step 2: the ratio after a shock.** With \$1,270M of assets and \$900M of best estimate, own funds are assets − best estimate − risk margin. A market shock lowers the assets; we also assume (a simple hypothesis) that the SCR rises by 10% for every \$50M of shock, because the investment portfolio becomes more concentrated.

```python
OF0 = 1270 - 900 - RM["central"]
rows = []
for shock in (0, 50, 100, 150, 200):
    of = OF0 - shock
    scr_c = scr * (1 + 0.10 * shock / 50)
    rows.append({"shock ($M)": shock, "own funds": round(of, 1), "ratio, fixed SCR (%)": round(100 * of / scr, 1),
                 "ratio, rising SCR (%)": round(100 * of / scr_c, 1)})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
 shock ($M)  own funds  ratio, fixed SCR (%)  ratio, rising SCR (%)
          0      333.5                 131.4                  131.4
         50      283.5                 111.7                  101.5
        100      233.5                  92.0                   76.7
        150      183.5                  72.3                   55.6
        200      133.5                  52.6                   37.6
```

**Reading the result.** The risk margin depends on the **run-off pattern**: \$25.8M for a portfolio that runs off in four years, \$36.5M for the central pattern (five years), \$58.8M for a slow pattern (nine years), that is **2.3 times** the fast one: long-tail lines tie up capital for longer. As for the ratio, with a constant SCR the mutual insurer withstands a shock of \$79.7M before going below 100%; if the SCR rises too (here +10% for every \$50M), the limit falls to **about \$53M**, and at \$100M of shock the ratio is 76.7% instead of 92%. **The ratio is squeezed from above and from below at once**: own funds decrease and the capital required increases.

**Going further.** What is the largest shock the mutual insurer can withstand without going below 100%? Find it with a search (bisection) under both assumptions.

### Application 4.6 — The contractual service margin, year by year

*Section 4.4.1 of the book.* **Goal**: program the life of the CSM of a group of contracts over three years, with an experience variance and a revision of assumptions.

**Step 1: the function.** It takes the premium, the present value of the expected claims, the risk adjustment, the coverage period, the claims actually observed each year, and the revisions of the present value of **future claims** (positive = more claims). Zero discount rate, as in the book.

```python
def ifrs17(premium, pv_claims, ra, years, obs_claims=None, revisions=None):
    csm = premium - (pv_claims + ra)
    if csm < 0:                                          # onerous contract: immediate loss
        return pd.DataFrame([{"year": 0, "opening CSM": 0.0, "release": 0.0, "revenue": 0.0, "claims expense": 0.0, "service result": csm}])
    exp_claims, ra_year, rows = pv_claims / years, ra / years, []
    for a in range(1, years + 1):
        rev = (revisions or {}).get(a, 0.0)
        csm -= rev                                       # a rise in future claims reduces the CSM...
        exp_claims += rev / (years - a + 1)              # ... and raises the expected claims of the remaining years
        rel = csm / (years - a + 1)
        obs = (obs_claims or {}).get(a, exp_claims)
        rows.append({"year": a, "opening CSM": round(csm, 2), "release": round(rel, 2), "revenue": round(exp_claims + ra_year + rel, 2),
                     "claims expense": round(obs, 2), "service result": round(exp_claims + ra_year + rel - obs, 2)})
        csm -= rel
    return pd.DataFrame(rows)
print(ifrs17(100, 70, 8, 3).to_string(index=False))
```
<!--output-->
```text
 year  opening CSM  release  revenue  claims expense  service result
    1        22.00     7.33    33.33           23.33            10.0
    2        14.67     7.33    33.33           23.33            10.0
    3         7.33     7.33    33.33           23.33            10.0
```

**Step 2: bad news.** The claims of year 1 are 28 (instead of 23.33) and, at the start of year 2, the present value of future claims is revised by +6.

```python
print(ifrs17(100, 70, 8, 3, obs_claims={1: 28.0}, revisions={2: 6.0}).to_string(index=False))
```
<!--output-->
```text
 year  opening CSM  release  revenue  claims expense  service result
    1        22.00     7.33    33.33           28.00            5.33
    2         8.67     4.33    33.33           26.33            7.00
    3         4.33     4.33    33.33           26.33            7.00
```

**Step 3: an onerous contract.** Expected claims of 95.

```python
print(ifrs17(100, 95, 8, 3).to_string(index=False))
```
<!--output-->
```text
 year  opening CSM  release  revenue  claims expense  service result
    0          0.0      0.0      0.0             0.0              -3
```

**Reading the result.** Without surprises, the service result is 10 per year and the revenue 33.33 (one third of the premium). With the bad news of year 1, that year's result falls to 5.33 (the experience variance of 4.67 hits the result **immediately**); the revision of +6 in future claims, for its part, **reduces the CSM** and lowers the release in years 2 and 3 from 7.33 to 4.33. Revenue stays at 33.33 (3 more of expected claims, 3 less of CSM), but the claims expense rises to 26.33: the result of those two years is 7 (10 minus 3) instead of 10. Over three years, the cumulative result is $19.33=30-4.67-6$: **the past variance and the future variance are both paid for, but at different dates**. The onerous contract, finally, triggers a loss of 3 **on day one** and has no CSM to release.

**Going further.** Add a discount rate of 3% on the fulfillment cash flows and the **accretion of interest** on the CSM at the rate locked in at inception: by how much does the CSM released change?

### Application 4.7 — Comparing Takaful models: where both sides come out ahead

*Sections 4.3.2 and 4.5.2 to 4.5.5 of the book.* **Goal**: explore the parameters of the hybrid model for the auto fund, and find those for which neither the operator nor the participants systematically lose.

**Step 1: one fund, one model.** `simulate_fund` runs the fifteen years of a fund and returns a yearly table: surplus, interest-free loan, repayment, distribution, reserve, operator's result.

```python
tk = load("takaful_funds.csv")
auto = tk[tk["fund"] == "auto"]
r = simulate_fund(auto, "hybrid", wakala=0.12, mudaraba_share=0.30)
print((r.set_index("year")[["surplus", "new_qard", "distributed", "closing_reserve", "operator_result"]].tail(5) / 1e6).round(2).to_string())
```
<!--output-->
```text
      surplus  new_qard  distributed  closing_reserve  operator_result
year                                                                  
2020     4.68       0.0         3.28            14.91             1.40
2021     6.07       0.0         4.25            16.73             1.30
2022     7.28       0.0         5.10            18.91             1.43
2023    11.51       0.0         8.06            22.36             1.62
2024     4.96       0.0         3.48            23.85             1.76
```

**Step 2: a grid of parameters.** We vary the wakala rate (from 10% to 22%) and the mudaraba share (0, 30%, 60%) and record, for each pair, the operator's cumulative result, the years in deficit, and the amounts distributed.

```python
rows = []
for w in (0.10, 0.12, 0.14, 0.16, 0.18, 0.20, 0.22):
    for m in (0.0, 0.30, 0.60):
        r = simulate_fund(auto, "hybrid", wakala=w, mudaraba_share=m)
        rows.append({"wakala (%)": round(100 * w), "mudaraba (%)": round(100 * m), "operator ($M)": r["operator_result"].sum() / 1e6,
                     "deficit years": int((r["surplus"] < 0).sum()), "distributed ($M)": r["distributed"].sum() / 1e6})
grid = pd.DataFrame(rows)
print(grid.pivot(index="wakala (%)", columns="mudaraba (%)", values="operator ($M)").round(1).to_string())
```
<!--output-->
```text
mudaraba (%)    0     30    60
wakala (%)                    
10            -0.0   2.3   4.5
12            15.1  17.0  18.9
14            30.2  31.7  33.2
16            45.3  46.4  47.5
18            60.4  61.0  61.6
20            75.5  75.7  75.9
22            90.6  90.6  90.7
```

**Step 3: the viable region.** We look for the pairs where the operator earns at least \$5M over fifteen years, the fund has at most 2 years in deficit, and the participants receive at least \$40M.

```python
viable = grid[(grid["operator ($M)"] >= 5) & (grid["deficit years"] <= 2) & (grid["distributed ($M)"] >= 40)]
print(viable.round(1).to_string(index=False) if len(viable) else "no viable pair")
print(grid[grid["mudaraba (%)"] == 30][["wakala (%)", "deficit years", "distributed ($M)"]].round(1).to_string(index=False))
```
<!--output-->
```text
 wakala (%)  mudaraba (%)  operator ($M)  deficit years  distributed ($M)
         12             0           15.1              0              57.1
         12            30           17.0              0              55.7
         12            60           18.9              0              54.3
         14             0           30.2              0              45.6
         14            30           31.7              0              44.5
         14            60           33.2              0              43.4
 wakala (%)  deficit years  distributed ($M)
         10              0              66.9
         12              0              55.7
         14              0              44.5
         16              1              33.4
         18              2              23.1
         20              6              13.9
         22              8               2.4
```

**Reading the result.** The operator's result is **almost linear** in the wakala rate: \$15M more for every two points (at 10%, the operator only just covers its actual expenses), while the mudaraba share adds little (\$4.5M at most for 60 points). On the participants' side, the distribution falls by about \$11M with each 2-point rise in the wakala rate (from \$67M at 10% to \$2M at 22%, for a mudaraba share of 30%), and deficit years appear from 16% on (one year), then 18% (two), 20% (six), 22% (eight). The **viable region** (operator ≥ \$5M, at most 2 years in deficit, participants ≥ \$40M) is narrow: it comes down to wakala rates of **12% to 14%** (with any of the mudaraba shares tested). Above, the condition on the participants is violated; below, the operator earns too little. **The rate of a Takaful contract is therefore a negotiation between two constraints, and the fund's ratio of claims to contributions sets its window.**

**Going further.** Add a performance fee of 10% of the positive surplus for the operator and see whether it widens the viable region. Draw no conclusion from **a single** draw of fifteen years: simulate the claims (gamma distribution with a mean of 78% of contributions and a standard deviation of 4.5 points) and look at the **distribution** of the operator's result.

### Application 4.8 — Detecting suspicious transactions, from end to end

*Sections 4.6.2 to 4.6.7 of the book.* **Goal**: chain together features per account, rules, graph, anomalies, and supervised learning, then choose the number of alerts to examine with a cost calculation.

**Step 1: features per account and rules.**

```python
tx, accounts, truth = load("aml_transactions.csv"), load("aml_accounts.csv"), load("aml_truth.csv")
F = account_features(tx, accounts).merge(truth, on="account_id")
y = F["suspicious"].values
rule = (F["max_deposits_below_14d"] >= 5) | ((F["max_transfers_in_3d"] >= 8) & (F["risk_outflow_share"] >= 0.5)) | (F["n_out_risk_country"] >= 4)
print("accounts:", len(F), "| suspicious:", int(y.sum()), "| alerts from the rules:", int(rule.sum()), "| true cases found:", int((rule & (y == 1)).sum()))
```
<!--output-->
```text
accounts: 3000 | suspicious: 57 | alerts from the rules: 42 | true cases found: 42
```

**Step 2: the graph.** Transfers of at least \$2,000, cycles of length at most 4.

```python
import networkx as nx
large = tx[(tx["type"] == "transfer") & (tx["direction"] == "debit") & (tx["counterparty"] > 0) & (tx["amount"] >= 2000)]
G = nx.DiGraph(); G.add_edges_from(zip(large["account_id"], large["counterparty"]))
F["in_cycle"] = F["account_id"].isin(set(c for cyc in nx.simple_cycles(G, length_bound=4) for c in cyc)).astype(int)
print("accounts in a cycle:", int(F["in_cycle"].sum()), "| of which suspicious:", int(F.loc[F["in_cycle"] == 1, "suspicious"].sum()))
```
<!--output-->
```text
accounts in a cycle: 12 | of which suspicious: 12
```

**Step 3: anomalies and supervised learning.** An isolation forest (no labels) and a boosting (labels, stratified cross-validation), with the graph feature.

```python
from sklearn.ensemble import IsolationForest
from sklearn.model_selection import StratifiedKFold, cross_val_predict
import lightgbm as lgb
cols = ["n_tx", "total_amount", "n_deposits_below", "max_deposits_below_14d", "max_transfers_in_3d", "n_out_risk_country", "amount_risk_country", "risk_outflow_share"]
Xl = np.log1p(F[cols].values)
score_if = -IsolationForest(n_estimators=200, random_state=0, contamination=0.02).fit(Xl).score_samples(Xl)
gbm = lgb.LGBMClassifier(n_estimators=150, learning_rate=0.05, num_leaves=8, min_child_samples=5, verbose=-1, random_state=0, n_jobs=1)
score_gbm = cross_val_predict(gbm, np.column_stack([Xl, F["in_cycle"]]), y, cv=StratifiedKFold(5, shuffle=True, random_state=0), method="predict_proba")[:, 1]
```

**Step 4: choosing the number of alerts.** An examination costs \$200; a missed case costs \$15,000 (illustrative values). The total cost of $k$ alerts examined is $200k+15{,}000\times(\text{cases not found})$.

```python
def cost(score, k):
    found = y[np.argsort(-score)[:k]].sum()
    return 200 * k + 15000 * (y.sum() - found)
for name, s in (("isolation forest", score_if), ("boosting + cycle", score_gbm)):
    ks = np.arange(0, 601)
    c = np.array([cost(s, k) for k in ks])
    print("%-17s optimal k = %3d | minimum cost = $%.0f | cost with no alert at all = $%.0f" % (name, ks[c.argmin()], c.min(), c[0]))
```
<!--output-->
```text
isolation forest  optimal k = 292 | minimum cost = $58400 | cost with no alert at all = $855000
boosting + cycle  optimal k =  61 | minimum cost = $12200 | cost with no alert at all = $855000
```

**Reading the result.** The rules raise 42 alerts, all correct (a recall of 74%), and the graph points to 12 accounts in cycles, all suspicious: the two methods complement each other. For the choice of the number of alerts, **boosting enriched with the graph** has a minimum cost of \$12,200, examining 61 accounts (barely more than the 57 real cases), against \$855,000 with no alert at all (57 missed cases × \$15,000). The **isolation forest** needs 292 alerts to reach its optimum, and its minimum cost is \$58,400, almost five times more: its alerts are less precise, and more of them have to be examined to find the same cases. The **optimal threshold** depends directly on the ratio between the cost of a missed case and that of an examination (here 75 to 1): the more a missed case costs, the more unnecessary alerts we accept.

**Going further.** Vary the cost of a missed case (\$1,000, \$15,000, \$150,000): how does the optimal number of alerts change? What does the comparison with the team's actual capacity teach you?

## Exercises

### Exercise 4.1 ⭐ — The IRB formula by hand (section 4.1.4)

A retail exposure has a PD of 1%, an LGD of 45%, and an asset correlation of 12%. Compute the capital per dollar of exposure $K$ and the risk weight. You are given $\Phi^{-1}(0.01)=-2.3263$, $\Phi^{-1}(0.999)=3.0902$, and $\Phi(-1.34)\approx 0.0901$.

### Exercise 4.2 ⭐ — Ratios and buffers (section 4.1.2)

A bank has \$200M of risk-weighted assets, \$12M of Common Equity Tier 1 (CET1), \$2M of hybrid Tier 1 instruments, and \$4M of Tier 2. With minimums of 4.5%, 6%, and 8% and a conservation buffer of 2.5%, what are the requirements and the shortfall, if any? How much CET1 must be raised to satisfy everything?

### Exercise 4.3 ⭐⭐ — The expected loss of the Vasicek model (section 4.1.4)

Check numerically that the expected value of the conditional PD $p(Z)$ equals the PD, for two pairs (PD, $\rho$) of your choice. Why does this property justify subtracting the expected loss to obtain the capital?

### Exercise 4.4 ⭐⭐ — From which PD does IRB become more severe than the standardized approach? (section 4.1.5)

With an LGD of 46%, for which PD does the risk weight of the "other retail exposures" formula exceed 75%? Compare with the weight of the corporate formula (maturity 2.5 years) at this PD.

### Exercise 4.5 ⭐⭐ — Sensitivities of the capital (sections 4.1.5, 4.1.6)

For a homogeneous portfolio (PD 6%, LGD 46%), compute the capital per dollar of exposure: (a) with the correlation of the formula; (b) with a doubled correlation; (c) with a downturn LGD of 56%; (d) with both changes. Which parameter weighs the most?

### Exercise 4.6 ⭐⭐ — An SCR with three modules, by hand (section 4.2.4)

Modules: market 100, non-life 60, life 40 (\$ million). Correlations: market/non-life 0.25, market/life 0.25, non-life/life 0. Compute the basic SCR and the diversification.

### Exercise 4.7 ⭐⭐ — A risk margin, by hand (section 4.2.3)

The future capital required for a portfolio in run-off is \$60M, \$30M, and \$10M at the next three dates; the discount rate is 3% and the cost of capital 6%. Compute the risk margin. What does it become if the run-off is twice as slow (60, 60, 30, 30, 10, 10)?

### Exercise 4.8 ⭐⭐⭐ — Tails and aggregation (section 4.2.5)

Take the five modules of application 4.4 again. Simulate the 99.5% quantile of the total loss with a Student t copula with 3, 4, 8, and 30 degrees of freedom, and normal margins calibrated on the same stand-alone charges. What do you observe when the number of degrees of freedom increases?

### Exercise 4.9 ⭐ — A CSM by hand (section 4.4.1)

A group of four-year contracts collects 200 of premiums; expected claims have a present value of 130, and the risk adjustment is 20. Zero discount rate, constant coverage. Compute the initial CSM, its annual release, and the annual revenue. Then: at the end of year 2, the present value of future claims is revised by +10; what does the release of years 3 and 4 become?

### Exercise 4.10 ⭐⭐ — The wakala rate that suits both sides (section 4.5.2)

For each of the three funds, compute the interval of wakala rates between the operator's actual expenses (10% of contributions) and the rate that brings the participants' average surplus to zero. What can you say about the fund with the narrowest interval?

### Exercise 4.11 ⭐⭐ — Tuning a structuring rule (section 4.6.3)

For the rule "at least $n$ cash deposits between \$9,000 and \$10,000 in a window of $w$ days", vary $n$ (3 to 8) and $w$ (7, 14, 30). Which pair would you choose if the team cannot examine more than 30 accounts?

### Exercise 4.12 ⭐⭐⭐ — The full graph points to nobody (section 4.6.4)

Build the graph of **all** transfers between accounts and measure the size of its largest strongly connected component. Then keep only the transfers of at least \$500, \$1,000, \$2,000, and \$3,000, and give, for each threshold, the number of cycles of length at most 4 and the share of the accounts found that are true circular transfers.

## Solutions

### Solution 4.1

We first compute $\sqrt{\rho}=\sqrt{0.12}=0.3464$ and $\sqrt{1-\rho}=\sqrt{0.88}=0.9381$. The numerator of the argument of $\Phi$ is $-2.3263+0.3464\times3.0902=-1.2558$; divided by $0.9381$, it gives $-1.3386$, and $\Phi(-1.3386)\approx0.0903$. So $K=0.45\times(0.0903-0.01)=0.45\times0.0803\approx0.0361$: about **3.6% of the exposure** (with the rounded value given in the exercise, $\Phi(-1.34)\approx0.0901$, we find 3.60%), that is a risk weight of about **45%** ($12.5\times0.0361\approx45.2\%$). Check:

```python
print(round(float(k_vasicek(0.01, 0.45, 0.12)), 4), "| risk weight:", round(12.5 * float(k_vasicek(0.01, 0.45, 0.12)), 3))
```
<!--output-->
```text
0.0361 | risk weight: 0.452
```

### Solution 4.2

Requirements in \$ million for \$200M of RWA:

- CET1: $4.5+2.5=7\%$, that is 14;
- Tier 1: $6+2.5=8.5\%$, that is 17;
- total: $8+2.5=10.5\%$, that is 21.

Available: CET1 12, Tier 1 $12+2=14$, total $14+4=18$. Shortfalls: $14-12=2$, $17-14=3$, $21-18=3$. Raising **\$3M of CET1** solves everything: CET1 15 (≥ 14), Tier 1 17 (≥ 17), total 21 (≥ 21). Raising only \$2M (the CET1 shortfall) would not be enough, because Tier 1 and the total would remain \$1M short: CET1 that is raised counts **in all three ratios at once**.

### Solution 4.3

```python
rng = np.random.default_rng(0)
Z = rng.standard_normal(2_000_000)
for p_, r_ in ((0.02, 0.10), (0.15, 0.04)):
    pc = norm.cdf((norm.ppf(p_) - np.sqrt(r_) * Z) / np.sqrt(1 - r_))
    print("PD = %.2f, rho = %.2f: mean of p(Z) = %.4f" % (p_, r_, pc.mean()))
```
<!--output-->
```text
PD = 0.02, rho = 0.10: mean of p(Z) = 0.0200
PD = 0.15, rho = 0.04: mean of p(Z) = 0.1500
```

The expected value of $p(Z)$ is the PD: this is the **identity** $E[\Phi((c-\sqrt\rho Z)/\sqrt{1-\rho})]=\Phi(c)$, which says that the unconditional probability of default is the PD. Since the mean loss rate is therefore LGD × PD, it is the **expected loss**; the quantile of $p(Z)$ minus this mean is the excess loss, the **unexpected loss**.

### Solution 4.4

```python
from scipy.optimize import brentq
pd_crit = brentq(lambda p_: 12.5 * float(k_retail(p_, 0.46)) - 0.75, 0.001, 0.5)
print("critical PD (retail): %.4f | corporate weight at this PD: %.3f" % (pd_crit, 12.5 * float(k_corporate(pd_crit, 0.46))))
```
<!--output-->
```text
critical PD (retail): 0.0908 | corporate weight at this PD: 1.904
```

The retail formula becomes more severe than the standardized 75% for a PD of about **9%**; below that, it is more favorable. For the same PD, the corporate formula gives a much higher weight (stronger correlation, maturity adjustment): **the class of the exposure matters as much as its PD**, hence the importance of classifying exposures correctly.

### Solution 4.5

```python
rho_h = float(rho_other_retail(0.06))
for name, r_, l_ in (("reference", rho_h, 0.46), ("doubled correlation", 2 * rho_h, 0.46), ("downturn LGD 56%", rho_h, 0.56), ("both", 2 * rho_h, 0.56)):
    print("%-20s K = %.4f" % (name, float(k_vasicek(0.06, l_, r_))))
```
<!--output-->
```text
reference            K = 0.0554
doubled correlation  K = 0.0912
downturn LGD 56%     K = 0.0674
both                 K = 0.1110
```

Raising the LGD by 10 points (+22%) increases the capital **in the same proportion** (+22%); doubling the correlation increases it by about **65%** (from 5.54% to 9.12%). Of these two changes, then, the doubled correlation weighs the most (for the same relative change, the LGD would weigh more, since its effect is proportional). It is easy to see why the regulator **imposes** the correlation: left to the banks' choice, it would be the most tempting variable to adjust. The two effects multiply (the last case).

### Solution 4.6

$$\text{BSCR}^2=100^2+60^2+40^2+2(0.25)(100)(60)+2(0.25)(100)(40)+2(0)(60)(40)$$

$$=10{,}000+3{,}600+1{,}600+3{,}000+2{,}000=20{,}200,$$

so $\text{BSCR}=\sqrt{20{,}200}\approx142.1$ million dollars. The sum of the charges is 200: **diversification** removes $200-142.1\approx57.9$ million dollars (29%).

```python
print(round(aggregate([100, 60, 40], [[1, .25, .25], [.25, 1, 0], [.25, 0, 1]]), 1))
```
<!--output-->
```text
142.1
```

### Solution 4.7

$$\text{RM}=0.06\,(60/1.03+30/1.03^2+10/1.03^3)=0.06\,(58.25+28.28+9.15)=0.06\times95.68\approx5.74$$

million dollars. With a run-off twice as slow, the discounted sum is

$$60/1.03+60/1.03^2+30/1.03^3+30/1.03^4+10/1.03^5+10/1.03^6$$

and the margin is **\$11.16M**, almost double (×1.9).

```python
def rm_(srs, rate=0.03, c=0.06):
    return c * sum(s / (1 + rate) ** (t + 1) for t, s in enumerate(srs))
print(round(rm_([60, 30, 10]), 2), round(rm_([60, 60, 30, 30, 10, 10]), 2))
```
<!--output-->
```text
5.74 11.16
```

### Solution 4.8

```python
from scipy.stats import t as t_dist
corr5 = np.array([[1, .25, .25, .25, .25], [.25, 1, .25, .25, .5], [.25, .25, 1, .25, 0], [.25, .25, .25, 1, .5], [.25, .5, 0, .5, 1]])
c5 = np.array([110, 20, 30, 45, 140.])
rng = np.random.default_rng(0)
Z = rng.standard_normal((300000, 5)) @ np.linalg.cholesky(corr5).T
for df in (3, 4, 8, 30):
    W = rng.chisquare(df, 300000) / df
    T = Z / np.sqrt(W)[:, None]
    tot = (norm.ppf(t_dist.cdf(T, df)) * c5 / norm.ppf(0.995)).sum(axis=1)
    print("Student t copula, %2d df: 99.5%% quantile = %.1f" % (df, np.quantile(tot, 0.995)))
print("standard formula:", round(aggregate(c5, corr5), 1))
```
<!--output-->
```text
Student t copula,  3 df: 99.5% quantile = 266.5
Student t copula,  4 df: 99.5% quantile = 258.5
Student t copula,  8 df: 99.5% quantile = 252.0
Student t copula, 30 df: 99.5% quantile = 243.9
standard formula: 241.8
```

The **smaller** the number of degrees of freedom, the stronger the tail dependence, and the more the loss at the 99.5% quantile exceeds the standard formula. At 30 degrees of freedom the Student t copula is almost Gaussian, and the quantile comes back close to the formula: **it is dependence in the tails, not linear correlation, that makes the difference** (section 4.2.5).

### Solution 4.9

Initial CSM: $200-(130+20)=50$. Annual release: $50/4=12.5$. Annual revenue: expected claims $130/4=32.5$, plus risk adjustment $20/4=5$, plus CSM $12.5$: **50** per year, one quarter of the premium. After year 2, the remaining CSM is $50-2\times12.5=25$; the revision of +10 in future claims brings it down to 15, released half in year 3 and half in year 4: **7.5 per year** instead of 12.5 (revenue stays at 50, because expected claims rise by 5 per year). Check:

```python
print(ifrs17(200, 130, 20, 4, revisions={3: 10.0}).to_string(index=False))
```
<!--output-->
```text
 year  opening CSM  release  revenue  claims expense  service result
    1         50.0     12.5     50.0            32.5            17.5
    2         37.5     12.5     50.0            32.5            17.5
    3         15.0      7.5     50.0            37.5            12.5
    4          7.5      7.5     50.0            37.5            12.5
```

### Solution 4.10

```python
for fund in ("family", "auto", "health"):
    d = tk[tk["fund"] == fund]
    lr = (d["claims"] / d["contributions"]).mean()
    fr = (d["management_fees"] / d["contributions"]).mean()
    print("%-7s actual expenses %.1f%% | rate that zeroes the average surplus %.1f%% | width of the interval %.1f points" % (fund, 100 * fr, 100 * (1 - lr), 100 * (1 - lr - fr)))
```
<!--output-->
```text
family  actual expenses 10.0% | rate that zeroes the average surplus 26.4% | width of the interval 16.4 points
auto    actual expenses 10.0% | rate that zeroes the average surplus 21.9% | width of the interval 11.9 points
health  actual expenses 10.0% | rate that zeroes the average surplus 24.3% | width of the interval 14.3 points
```

The interval is narrowest for the **auto fund** (from 10% to 21.9%, that is 11.9 points): its ratio of claims to contributions is the highest. A wakala rate inside this interval makes the operator earn money but leaves little room for the yearly variations in claims (standard deviation of 4.5 points): **the narrower the interval, the more delicate it is to set the rate**, and the more the fund will depend on an interest-free loan from the operator.

### Solution 4.11

```python
tx, accounts, truth = load("aml_transactions.csv"), load("aml_accounts.csv"), load("aml_truth.csv")
dep = tx[(tx["type"] == "cash") & (tx["direction"] == "credit") & (tx["amount"] >= 9000) & (tx["amount"] < 10000)].copy()
dep["day"] = (pd.to_datetime(dep["date"]) - pd.to_datetime("2024-01-01")).dt.days
susp = set(truth.loc[truth["suspicious"] == 1, "account_id"])
rows = []
for w in (7, 14, 30):
    mx = dep.groupby("account_id")["day"].apply(lambda s: max_window(np.sort(s.values), w))
    for n in range(3, 9):
        al = set(mx[mx >= n].index)
        rows.append({"window (d)": w, "n": n, "alerts": len(al), "true cases": len(al & susp), "precision": round(len(al & susp) / max(len(al), 1), 2)})
res = pd.DataFrame(rows)
print(res[res["n"].isin([3, 5, 8])].to_string(index=False))
```
<!--output-->
```text
 window (d)  n  alerts  true cases  precision
          7  3      23          15       0.65
          7  5      15          15       1.00
          7  8       9           9       1.00
         14  3      40          15       0.38
         14  5      15          15       1.00
         14  8      15          15       1.00
         30  3      46          15       0.33
         30  5      19          15       0.79
         30  8      15          15       1.00
```

For a capacity of 30 accounts, the rule **(14 days, at least 5 deposits)** raises 15 alerts, all true cases (the 15 structurers): precision and recall of 100% **on this scheme**. A lower threshold (3 deposits) raises 40 alerts with a precision of 38% (beyond capacity); a wider window (30 days) lets legitimate businesses in (19 alerts, precision of 79% for $n=5$); a 7-day window is suitable for $n=5$ (15 cases out of 15) but loses 6 cases out of 15 for $n=8$. The best pair is therefore one that is **selective without losing any cases**.

### Solution 4.12

```python
import networkx as nx
tr = tx[(tx["type"] == "transfer") & (tx["direction"] == "debit") & (tx["counterparty"] > 0)]
Gall = nx.DiGraph(); Gall.add_edges_from(zip(tr["account_id"], tr["counterparty"]))
cc = max(nx.strongly_connected_components(Gall), key=len)
print("full graph: %d distinct transfers, largest strongly connected component: %d accounts" % (Gall.number_of_edges(), len(cc)))
rings = set(truth.loc[truth["scheme"] == "circular", "account_id"])
for threshold in (500, 1000, 2000, 3000):
    e = tr[tr["amount"] >= threshold]
    Gs = nx.DiGraph(); Gs.add_edges_from(zip(e["account_id"], e["counterparty"]))
    cyc = list(nx.simple_cycles(Gs, length_bound=4))
    cs = set(c for cy in cyc for c in cy)
    print("threshold $%4d: %4d transfers | %2d cycles | %3d accounts | share of true rings %.2f" % (threshold, Gs.number_of_edges(), len(cyc), len(cs), len(cs & rings) / max(len(cs), 1)))
```
<!--output-->
```text
full graph: 17652 distinct transfers, largest strongly connected component: 2969 accounts
threshold $ 500: 2669 transfers |  4 cycles |  13 accounts | share of true rings 0.92
threshold $1000:  904 transfers |  3 cycles |  12 accounts | share of true rings 1.00
threshold $2000:  226 transfers |  3 cycles |  12 accounts | share of true rings 1.00
threshold $3000:   80 transfers |  3 cycles |  12 accounts | share of true rings 1.00
```

The full graph has 17,652 distinct transfers and a strongly connected component of **2,969 accounts out of 3,000**: almost every account can be reached from all the others, and looking for cycles in this graph identifies nobody. With a threshold of \$500, we find 4 cycles and 13 accounts, 92% of which are true circular transfers (one chance cycle is added); from \$1,000 on, the 12 accounts found are all circular transfers. **Restricting the graph** (by amount, by period, by length of the cycles) is the condition for pattern detection to mean anything.


---

# Chapter 5: ➕ Life Insurance — exercises and applications

> 🧭 This workbook chapter goes with chapter 5 of the book (life tables, life insurance mathematics, the Lee–Carter model). It contains **eight guided applications** (small studies on the volume's data), then **twelve graded exercises** (⭐ direct, ⭐⭐ requires some reasoning, ⭐⭐⭐ more delicate), all solved at the end. The data are **simulated** (`build/risk_data5.py`): the programmed truth is known and serves as the judge. The file is **self-contained**: it reloads its data and its tools (`build/tools_ch05.py`). Try each question before reading the solution.

```python
import os, sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
from tools_ch05 import *

pop = load()                                                      # deaths and exposures (sex, age, year)
M = {s: surface(pop, s) for s in "FM"}; E = {s: surface(pop, s, "exposure") for s in "FM"}; D = {s: surface(pop, s, "deaths") for s in "FM"}
AX, BX, KT = truth()                                             # programmed truth (a_x, b_x, k_t)
pf = pd.read_csv(os.path.join(DATA, "life_portfolio.csv"))
ages = np.arange(100)
I = 0.02; V_, D_ = 1 / (1 + I), I / (1 + I)                       # technical rate for illustration
a30 = np.arange(30, 100)
P_GM = {s: gm_fit(a30, D[s][2019].loc[a30].to_numpy(), E[s][2019].loc[a30].to_numpy()) for s in "FM"}      # Gompertz–Makeham 2019
Q = {s: extend(q_from_m(M[s][2019].to_numpy()), P_GM[s]) for s in "FM"}                                 # 2019 q_x closed at age 120
T = {s: life_table(Q[s]) for s in "FM"}
print({s: (round(float(T[s].e[0]), 2), round(float(T[s].e[65]), 2)) for s in "FM"})
```
<!--output-->
```text
{'F': (74.39, 14.45), 'M': (71.54, 12.68)}
```


## Applications

### Application 5.1 — Period table for men and comparison with the truth (section 5.1)

**Goal.** Build the 2019 table for men, compare the life expectancies of the two sexes, and judge the estimation error against the programmed truth.

**Step 1: the table.** The setup cell has already built `T["M"]` (and `T["F"]`): observed rates, $q=1-e^{-m}$, closure at age 120 by the Gompertz–Makeham law fitted on ages 30 to 99.

**Step 2: compare with the true table.** Compute the table obtained with the true rates $m_x=\exp(a_x+b_xk_t)$ of 2019 (function `true_m`) and compare $e_0$ and $e_{65}$ for both sexes.

```python
true_tab = {s: life_table(extend(q_from_m(true_m(s, 2019)), P_GM[s])) for s in "FM"}
for s in "FM":
    print(s, "e0 estimated", round(T[s].e[0], 2), "true", round(true_tab[s].e[0], 2), "| e65 estimated", round(T[s].e[65], 2), "true", round(true_tab[s].e[65], 2))
```
<!--output-->
```text
F e0 estimated 74.39 true 74.37 | e65 estimated 14.45 true 14.5
M e0 estimated 71.54 true 71.53 | e65 estimated 12.68 true 12.66
```

**Step 3: the excess mortality of men.** Does the men/women ratio of rates vary with age? A ratio computed age by age is very noisy (a few dozen deaths per cell): group by ten-year age bands, dividing the total deaths by the total exposures of the band.

```python
def decade_rate(s, a0):
    cols = slice(a0, a0 + 9)
    return D[s][2019].loc[cols].sum() / E[s][2019].loc[cols].sum()
ratios = {f"{a0}–{a0 + 9}": round(float(decade_rate("M", a0) / decade_rate("F", a0)), 2) for a0 in range(30, 90, 10)}
print(ratios)
print("gap in life expectancy at age 65 (F − M):", round(T["F"].e[65] - T["M"].e[65], 2), "years")
```
<!--output-->
```text
{'30–39': 1.47, '40–49': 1.23, '50–59': 1.32, '60–69': 1.32, '70–79': 1.3, '80–89': 1.33}
gap in life expectancy at age 65 (F − M): 1.77 years
```

**Conclusion.** The gaps between estimated and true values are a few hundredths of a year (a population of several million people). The men/women ratio is **roughly constant** around 1.3: this is a property of the simulation (male mortality programmed at 1.35 times female mortality, attenuated by a more favorable trend). On real data, it varies markedly with age, with a maximum among young adults.


### Application 5.2 — Smoothing the rates of a portfolio: raw, Gompertz–Makeham, Whittaker–Henderson (section 5.1.4)

**Goal.** Compare three estimates of the mortality of the insured by age and judge which one comes closest to the programmed truth (0.75 × the population).

**Step 1: the raw rates.** We rebuild the contract-year rows, then deaths and exposures by age.

```python
L = policy_year_rows(pf)
L["m_ref"] = [M[s].loc[a, t] for s, a, t in zip(L["sex"], L["age"], L["year"])]
L["expected"] = L["expo"] * L["m_ref"]
g = L.groupby("age").agg(D=("deaths", "sum"), E=("expo", "sum"), exp_d=("expected", "sum")).reset_index()
g = g[(g["age"] >= 30) & (g["age"] <= 79) & (g["E"] > 0)].reset_index(drop=True)
g["raw"] = g["D"] / g["E"]
g["true"] = 0.75 * g["exp_d"] / g["E"]         # expected rate from the population table × 0.75 (by age, with the actual composition)
print(g[["age", "D", "E", "raw", "true"]].head(4).round(4).to_string(index=False))
```
<!--output-->
```text
 age  D      E    raw   true
  30  0 1042.0 0.0000 0.0007
  31  1 1176.5 0.0008 0.0008
  32  2 1301.0 0.0015 0.0009
  33  2 1499.0 0.0013 0.0009
```

**Step 2: Gompertz–Makeham.** Fit the law by Poisson maximum likelihood on these ages and evaluate it.

```python
p_pf = gm_fit(g["age"], g["D"], g["E"])
g["gm"] = gm_mu(g["age"] + 0.5, p_pf)
print("doubling every", round(np.log(2) / np.exp(p_pf[2]), 2), "years")
```
<!--output-->
```text
doubling every 6.41 years
```

**Step 3: Whittaker–Henderson.** We look for the vector $\hat g=\ln \hat m$ that minimizes the **penalized Poisson likelihood** $\sum_x\big(E_xe^{g_x}-D_xg_x\big)+\tfrac{\lambda}{2}\sum_x(\Delta^3g_x)^2$: fidelity to the data, plus a penalty on the third differences (a parabola is not penalized). The criterion is convex: we solve it with Newton iterations, with gradient $E e^{g}-D+\lambda\Delta^{3\top}\Delta^3 g$ and Hessian $\mathrm{diag}(Ee^{g})+\lambda\Delta^{3\top}\Delta^3$.

```python
def whittaker(D, E, lam, order=3, it=40):
    n = len(D)
    Dm = np.diff(np.eye(n), order, axis=0)                  # matrix of third-order differences
    P = lam * Dm.T @ Dm
    g = np.full(n, np.log(D.sum() / E.sum()))              # start: constant rate
    for _ in range(it):
        mu = E * np.exp(g)
        g = g - np.linalg.solve(np.diag(mu) + P, mu - D + P @ g)
    return np.exp(g)
g["wh"] = whittaker(g["D"].to_numpy(float), g["E"].to_numpy(float), lam=100.0)
```

**Step 4: judge.** For each method, compute the mean relative error (absolute value) with respect to `true`. Then try $\lambda=1$, $10$, $100$, $10^4$.

```python
for col in ("raw", "gm", "wh"):
    print(col, round(float(np.mean(np.abs(g[col] / g["true"] - 1))), 3))
for lam in (1, 10, 100, 1e4):
    h = whittaker(g["D"].to_numpy(float), g["E"].to_numpy(float), lam)
    print("lambda", lam, round(float(np.mean(np.abs(h / g["true"] - 1))), 3))
```
<!--output-->
```text
raw 0.332
gm 0.069
wh 0.134
lambda 1 0.206
lambda 10 0.143
lambda 100 0.134
lambda 10000.0 0.095
```

**Conclusion.** The mean relative error with respect to the truth is 33% for the raw rates, 7% for Gompertz–Makeham and 13% for Whittaker–Henderson ($\lambda=100$). Both smoothing methods bring us much closer to the truth. Whittaker–Henderson depends on $\lambda$ (21% for $\lambda=1$, 10% for $\lambda=10^4$: too small, it sticks to the noise; very large, it tends to a parabola of the logarithm), whereas Gompertz–Makeham has nothing to tune but **imposes a shape**: here that shape is exactly the one used in the simulation, which works in its favor.


### Application 5.3 — Actual-to-expected ratio by sex, contract and sum insured (section 5.1.5)

**Goal.** Break down the actual-to-expected ratio and **weight it by the sum insured**.

**Step 1: by sex and by contract.** Compute $D$, the expected deaths and the ratio with its Poisson interval for each sex, then for each type of contract.

```python
L["expected"] = L["expo"] * L["m_ref"]
def ae_table(by):
    rows = []
    for k, h in L.groupby(by):
        r, b, hi = ae_ci(int(h["deaths"].sum()), h["expected"].sum())
        rows.append((k, int(h["deaths"].sum()), round(h["expected"].sum(), 1), round(r, 3), round(b, 3), round(hi, 3)))
    return pd.DataFrame(rows, columns=[by, "deaths", "expected", "A/E", "low", "high"])
print(ae_table("sex").to_string(index=False)); print(ae_table("contract").to_string(index=False))
```
<!--output-->
```text
sex  deaths  expected   A/E   low  high
  F     326     424.2 0.768 0.687 0.857
  M     506     664.0 0.762 0.697 0.831
  contract  deaths  expected   A/E   low  high
   term_10     255     328.8 0.776 0.683 0.877
   term_20     303     379.1 0.799 0.712 0.895
whole_life     274     380.3 0.720 0.638 0.811
```

**Step 2: weight by the sum insured.** The cost of a death is the sum insured: the ratio that matters for the result is $\sum C_i\delta_i / \sum C_iE_i m^{\text{ref}}_i$. Compute it and compare it with the ratio by number.

```python
ae_n = L["deaths"].sum() / L["expected"].sum()
ae_c = (L["sum_insured"] * L["deaths"]).sum() / (L["sum_insured"] * L["expected"]).sum()
print(f"A/E by number {ae_n:.3f}   A/E weighted by sum insured {ae_c:.3f}")
```
<!--output-->
```text
A/E by number 0.765   A/E weighted by sum insured 0.768
```

**Step 3: precision.** The Poisson interval no longer applies as it stands to the weighted ratio. Suggest a method (hint: a *bootstrap* over contracts) and apply it with 500 resamples.

```python
rng = np.random.default_rng(1)
by_contract = L.groupby("contract_id").agg(dth=("deaths", "sum"), exp_d=("expected", "sum"), cap=("sum_insured", "first"))
n = len(by_contract); vals = []
for _ in range(500):
    h = by_contract.iloc[rng.integers(0, n, n)]
    vals.append((h["cap"] * h["dth"]).sum() / (h["cap"] * h["exp_d"]).sum())
print("weighted A/E: 95% bootstrap CI =", np.percentile(vals, [2.5, 97.5]).round(3))
```
<!--output-->
```text
weighted A/E: 95% bootstrap CI = [0.704 0.831]
```

**Conclusion.** By sex or by contract, **no subgroup stands apart** from 0.75 (the programmed selection is the same everywhere); the ratio weighted by the sum insured is very close to the ratio by number, but its interval is **wider**, because one death with a large sum insured weighs a lot.


### Application 5.4 — Premium grid and the cost of unisex pricing (section 5.2)

**Goal.** Build a grid of pure premiums and measure the effect of a single premium for both sexes.

**Step 1: the grid.** For term insurance of 10, 20 and 30 years taken out at ages 30, 40 and 50, compute the annual pure premium for a sum insured of \$1,000, for each sex (2019 table, 2%).

```python
def premium_per_1000(q, x, n):
    At, at = term_values(q, I, x, n)
    return 1000 * At / at
rows = [(x, n, round(premium_per_1000(Q["F"], x, n), 2), round(premium_per_1000(Q["M"], x, n), 2)) for x in (30, 40, 50) for n in (10, 20, 30)]
print(pd.DataFrame(rows, columns=["age", "term", "women", "men"]).to_string(index=False))
```
<!--output-->
```text
 age  term  women   men
  30    10   0.98  1.43
  30    20   1.74  2.26
  30    30   3.11  4.06
  40    10   2.68  3.30
  40    20   4.59  5.90
  40    30   8.23 10.55
  50    10   7.03  9.26
  50    20  12.31 16.04
  50    30  20.66 25.58
```

**Step 2: the unisex premium.** If the insurer offers **the same premium** to both sexes, the equivalence holds over the whole insured population: the unisex premium is $P_u=\dfrac{w_M A^M+w_F A^F}{w_M\,\ddot a^M+w_F\,\ddot a^F}$, where $w_M,w_F$ are the shares of each sex (we take 55% men, as in the portfolio). Compute it for a 20-year term insurance at age 40, and the implicit transfer between the sexes.

```python
x, n, wM = 40, 20, 0.55
AF_, aF_ = term_values(Q["F"], I, x, n); AM_, aM_ = term_values(Q["M"], I, x, n)
Pu = 1000 * (wM * AM_ + (1 - wM) * AF_) / (wM * aM_ + (1 - wM) * aF_)
Pf, Pm = premium_per_1000(Q["F"], x, n), premium_per_1000(Q["M"], x, n)
print(f"F {Pf:.2f}  M {Pm:.2f}  unisex {Pu:.2f}   → women pay {100 * (Pu / Pf - 1):.0f}% more, men {100 * (1 - Pu / Pm):.0f}% less")
```
<!--output-->
```text
F 4.59  M 5.90  unisex 5.31   → women pay 16% more, men 10% less
```

**Conclusion.** A single premium **redistributes**: women subsidize men. If the composition of the portfolio changes (more men, who find the offer attractive, and fewer women, who find it expensive), the unisex premium becomes insufficient: this is **adverse selection**.


### Application 5.5 — Reserves: prospective, retrospective, change of basis (section 5.2.4)

**Goal.** Compute the reserve of a whole life insurance and measure what happens when the table changes during the contract.

**Step 1: whole life at age 40.** Sum insured \$100,000, annual pure premium payable for life. Compute the premium, then the reserve at durations 10, 20 and 30 years.

```python
A_, a_ = actuarial_values(Q["F"], I)
x = 40; C = 100000.0
P = C * A_[x] / a_[x]
for t in (10, 20, 30):
    print(f"t = {t:2d}   reserve = ${C * A_[x + t] - P * a_[x + t]:,.0f}   ({100 * (C * A_[x + t] - P * a_[x + t]) / C:.1f}% of the sum insured)")
print("annual premium:", round(P, 1))
```
<!--output-->
```text
t = 10   reserve = $19,253   (19.3% of the sum insured)
t = 20   reserve = $39,997   (40.0% of the sum insured)
t = 30   reserve = $60,144   (60.1% of the sum insured)
annual premium: 1961.7
```

**Step 2: change of basis.** The premium was set with the **1980** table (2%). Ten years later, the reserve is valued with the **2019** table: this gives the **gain or loss from the change of basis**. Compute it for a 20-year term insurance at age 40, sum insured \$100,000, after 10 years.

```python
q80 = extend(q_from_m(M["F"][1980].to_numpy()), P_GM["F"])
At, at = term_values(q80, I, 40, 20); P80 = 100000 * At / at
V80 = prospective_reserve(q80, I, 40, 20, 100000, P80, 10)           # reserve on the old basis
V19 = prospective_reserve(Q["F"], I, 40, 20, 100000, P80, 10)         # same contract, new basis
print(f"premium {P80:,.1f}   reserve on old basis {V80:,.0f}   new basis {V19:,.0f}   difference {V19 - V80:,.0f} (dollars)")
```
<!--output-->
```text
premium 815.6   reserve on old basis 3,730   new basis -1,004   difference -4,734 (dollars)
```

**Conclusion.** The reserve of a whole life insurance climbs to 19.3%, 40.0% and then 60.1% of the sum insured at durations 10, 20 and 30 years. For the term insurance, mortality has fallen since 1980: the reserve of the same policy is \$3,730 on the old basis and -\$1,004 on the new one (a **negative** amount: the future premiums are worth more than the future claims, since the 1980 premium overpays the risk of 2019). In practice, no negative reserve is recorded (it is floored at zero) and a gain is released; for an annuity it would be the opposite: a **loss** to fund.


### Application 5.6 — Lee–Carter for men: fit, truth and projection (section 5.3)

**Goal.** Redo the book's analysis for men, from start to finish.

**Step 1: fit.** Fit the model (SVD, then readjustment) and measure the gap from the truth.

```python
M_, E_, D_m = M["M"], E["M"], D["M"]
ax_, bx_, kt_, sv = lc_fit(M_)
kt_r = lc_refit(ax_, bx_, kt_, D_m.to_numpy(), E_.to_numpy())
ktv = KT["kt_M"].to_numpy()
print(f"first component: {100 * sv[0] ** 2 / (sv ** 2).sum():.1f}%   rmse k: SVD {np.sqrt(np.mean((kt_ - ktv) ** 2)):.2f}  readjusted {np.sqrt(np.mean((kt_r - ktv) ** 2)):.2f}")
print("correlation of estimated and true b:", round(np.corrcoef(bx_, BX)[0, 1], 3), "   max |a_x − true a_x|:", round(np.abs(ax_ - AX["M"]).max(), 3))
```
<!--output-->
```text
first component: 72.3%   rmse k: SVD 1.16  readjusted 0.50
correlation of estimated and true b: 0.961    max |a_x − true a_x|: 0.054
```

**Step 2: drift and standard deviation.** Estimate the drift and σ, with the raw 2018 value, then with 2018 replaced by interpolation.

```python
i18 = list(YEARS).index(2018)
k_i = kt_r.copy(); k_i[i18] = (k_i[i18 - 1] + k_i[i18 + 1]) / 2
print("raw:", np.round(drift_sigma(kt_r), 3), "  2018 interpolated:", np.round(drift_sigma(k_i), 3))
```
<!--output-->
```text
raw: [-1.335  1.876]   2018 interpolated: [-1.335  1.497]
```

**Step 3: project.** Simulate 1,000 paths over 30 years and give life expectancy at age 65 in 2049 (median and 90% interval). Life expectancy is computed from $k$ with $a_x+b_xk$ and the Gompertz–Makeham closure fitted on men.

```python
delta, sigma = drift_sigma(k_i)
sim = lc_project(ax_, bx_, kt_r, 30, 1000, delta, sigma, np.random.default_rng(5))
e65 = lambda k: life_table(extend(q_from_m(np.exp(ax_ + bx_ * k)), P_GM["M"])).e[65]
k49 = np.percentile(sim[:, -1], [5, 50, 95])
print("e65 2019:", round(e65(kt_r[-1]), 2), "   e65 2049 (5%, median, 95%):", [round(float(e65(k)), 2) for k in k49[::-1]])
```
<!--output-->
```text
e65 2019: 12.68    e65 2049 (5%, median, 95%): [13.86, 14.48, 15.02]
```

**Conclusion.** For men as for women, the drift is well estimated (true drift: −1.2 × 1.1 = −1.32 for men, since $k^M=1.1\,k^F$ in the dataset) and σ is inflated by the 2018 shock and by the estimation error.


### Application 5.7 — Annuities: trend risk against individual risk (section 5.3.4)

**Goal.** Put a number on the longevity risk of a portfolio of annuitants aged 65 (men), with and without parameter uncertainty.

**Step 1: the cost of an annuity for each path.** For each path of $k$, we compute the cost of an annuity of \$1 per year paid in advance at age 65 (2% rate), following the cohort: the mortality of year $2019+j$ applies to age $65+j$.

```python
def annuity_cost(paths):
    n = paths.shape[0]; pv = np.zeros(n); surv = np.ones(n)
    kk = np.column_stack([np.full(n, kt_r[-1]), paths[:, :54]])
    for j in range(55):
        age = 65 + j; pv += V_ ** j * surv
        m = np.exp(ax_[age] + bx_[age] * kk[:, j]) if age < 100 else gm_mu(age + 0.5, P_GM["M"])
        surv = surv * np.exp(-m)
    return pv
rng = np.random.default_rng(3)
sim55 = lc_project(ax_, bx_, kt_r, 55, 2000, delta, sigma, rng)
pv_without = annuity_cost(sim55)
print("without parameter uncertainty: mean", round(pv_without.mean(), 2), " 99.5% quantile", round(np.quantile(pv_without, 0.995), 2))
```
<!--output-->
```text
without parameter uncertainty: mean 11.7  99.5% quantile 11.99
```

**Step 2: with parameter uncertainty.** Draw the drift of each path from $\mathcal N(\hat\delta,\ \sigma/\sqrt{T-1})$ (mean and standard deviation).

```python
sd_d = sigma / np.sqrt(len(kt_r) - 1)
paths = kt_r[-1] + np.cumsum(rng.normal(delta, sd_d, 2000)[:, None] + rng.normal(0, sigma, (2000, 55)), axis=1)
pv_with = annuity_cost(paths)
print("with parameter uncertainty: mean", round(pv_with.mean(), 2), " 99.5% quantile", round(np.quantile(pv_with, 0.995), 2), " relative standard deviation", round(100 * pv_with.std() / pv_with.mean(), 2), "%")
```
<!--output-->
```text
with parameter uncertainty: mean 11.71  99.5% quantile 12.03  relative standard deviation 1.13 %
```

**Step 3: the diversification threshold.** A single annuitant has a coefficient of variation of cost (from the distribution of lifetimes) of about 45%. From how many annuitants does trend risk dominate? Use $N^*=(cv_{\text{indiv}}/cv_{\text{trend}})^2$.

```python
cv_t = pv_with.std() / pv_with.mean()
print("N* ≈", round((0.45 / cv_t) ** 2, -2))
```
<!--output-->
```text
N* ≈ 1600.0
```

**Conclusion.** Parameter uncertainty widens the distribution a little, but **does not change the order of magnitude** of trend risk (about 1.13%), far below a flat shock of 20% on death rates (which raises the cost of the annuity by 9.9%). Beyond about 1,600 annuitants, the remaining risk is that of the trend: **it cannot be pooled away**.


### Application 5.8 — Out-of-time validation: several cutoff dates (section 5.3.4)

**Goal.** Repeat the book's test for several cutoff dates, and judge whether the Lee–Carter projection consistently beats the frozen table.

**Step 1: the loop.** For each cutoff date $c\in\{2004, 2009, 2014\}$, fit the model on the years up to $c$, project the median to 2019 and compare the predicted life expectancy at age 65 with that of the **observed** 2019 table; compare with the table of year $c$ kept frozen.

```python
e65_obs = T["F"].e[65]
e65_of = lambda a_, b_, k: life_table(extend(q_from_m(np.exp(a_ + b_ * k)), P_GM["F"])).e[65]
rows = []
for c in (2004, 2009, 2014):
    cols = [t for t in YEARS if t <= c]
    Mc = M["F"].loc[:, cols]
    a_, b_, k_, _ = lc_fit(Mc)
    k_ = lc_refit(a_, b_, k_, D["F"].loc[:, cols].to_numpy(), E["F"].loc[:, cols].to_numpy())
    dl, sg = drift_sigma(k_)
    h = 2019 - c
    pred = e65_of(a_, b_, k_[-1] + h * dl); frozen = e65_of(a_, b_, k_[-1])
    rows.append((c, h, round(pred, 2), round(frozen, 2), round(abs(pred - e65_obs), 2), round(abs(frozen - e65_obs), 2)))
print(pd.DataFrame(rows, columns=["cutoff", "horizon", "projected e65", "frozen e65", "projection error", "frozen error"]).to_string(index=False))
```
<!--output-->
```text
 cutoff  horizon  projected e65  frozen e65  projection error  frozen error
   2004       15          14.51       13.63              0.06          0.82
   2009       10          14.33       13.79              0.12          0.66
   2014        5          14.36       14.09              0.09          0.36
```

**Step 2: conclude.** Compute the average ratio of the errors. A single cutoff date is not enough to conclude: why?

**Conclusion.** For all three dates, the projection has a smaller error than the frozen table (7.7 times smaller on average), and the advantage **grows with the horizon**: the error of the frozen table increases with the horizon, while that of the projection stays small. But the three fits share the same 2019 data as their judge (and the projection error is itself uncertain, of the order of the precision of the observed life expectancy): the **robustness** of a conclusion is judged over several dates.


## Exercises

### Exercise 5.1 ⭐ — From rate to probability (section 5.1.1)

In a cell for age 70, we observe 1,850 deaths for 63,000 person-years. (1) Compute the central rate $m_{70}$ and the death probability $q_{70}$ under both conventions (constant force, uniform deaths). (2) Give the relative error of $\hat m$ and an approximate 95% interval for $m$. (3) From what value of $m$ do the two conventions differ by more than 1% (in relative terms)? What age does this correspond to in the 2019 table for women?

### Exercise 5.2 ⭐ — A table by hand (section 5.1.2)

Let $q_{60}=0.010$, $q_{61}=0.012$, $q_{62}=0.014$, $q_{63}=0.017$. Starting from $\ell_{60}=100{,}000$, compute $\ell_{61},\dots,\ell_{64}$, the deaths $d_x$, the 4-year survival probability ${}_4p_{60}$ and the probability of dying **between ages 62 and 64** (that is, ${}_{2|2}q_{60}$).

### Exercise 5.3 ⭐⭐ — Gompertz and doubling (section 5.1.4)

Take the law $\mu(x)=B\,e^{c\,x}$ (we neglect $A$), with $c=0.10$ and $\mu(60)=0.012$. (1) Compute $\mu(70)$ and $\mu(80)$. (2) Show that mortality doubles every $\ln 2/c$ years and give this number. (3) Compute the probability of surviving from 60 to 70, $\exp\!\big(-\int_{60}^{70}\mu\big)$, in closed form, then numerically.

### Exercise 5.4 ⭐⭐ — How many deaths for a precise A/E? (section 5.1.5)

A portfolio shows 120 deaths for 160 expected. (1) Give the actual-to-expected ratio and an approximate 95% interval from the normal distribution. (2) Compute the exact Poisson interval with `ae_ci`. (3) For the same ratio, how many deaths would be needed for the half-width of the interval to be 5% of the ratio? (4) What do you conclude about the possibility of producing ratios by age band and by sum insured for this portfolio?

### Exercise 5.5 ⭐ — Premium of a 3-year term insurance (section 5.2.1)

Redo the book's calculation by hand with $q_{60}=0.012$, $q_{61}=0.013$, $q_{62}=0.015$, $i=3\%$ and a sum insured of \$50,000. Give the pure single premium, then the annual level premium paid in advance.

### Exercise 5.6 ⭐⭐ — Death benefit and annuity with constant mortality (section 5.2.2)

Suppose that $q_x=q$ is constant at all ages. (1) Show that $\ddot a=\dfrac{1}{1-v(1-q)}$ and $A=\dfrac{vq}{1-v(1-q)}$. (2) Check that $A=1-d\,\ddot a$. (3) Numerical application: $q=0.02$ and $i=2\%$.

### Exercise 5.7 ⭐⭐ — Sensitivity of the annuity to the technical rate (section 5.2.5)

(1) Compute the cost of a life annuity of \$1,000 per year at age 65 (women, 2019 table) for technical rates of 0%, 1%, 2%, 3% and 4%. (2) For which interest rate does the annuity cost exactly the average remaining lifetime (counted in payments, undiscounted), and what is this duration? (3) By how much does the cost fall when the rate goes from 1% to 2%? Compare with changing the table from 2019 to 1980.

### Exercise 5.8 ⭐⭐ — Reserve after one year, two methods (section 5.2.4)

Take a 3-year term insurance at age 60, $q=(0.013,\,0.014,\,0.015)$, $i=2\%$, sum insured \$100,000 and the book's level premium (\$1,370.4). Compute ${}_1V$ with the prospective method, then with the retrospective method, and check the recursion $(\,{}_0V+P)(1+i)=q_{60}C+p_{60}\,{}_1V$.

### Exercise 5.9 ⭐⭐⭐ — Identifiability and constraints of Lee–Carter (section 5.3.1)

(1) Show that the two transformations $(a_x,b_x,k_t)\mapsto(a_x+c\,b_x,\,b_x,\,k_t-c)$ and $(a_x,b_x,k_t)\mapsto(a_x,\,\lambda b_x,\,k_t/\lambda)$ leave all the rates unchanged. (2) Are the constraints $\sum_tk_t=0$ and $\sum_xb_x=1$ enough to fix a unique solution? (3) Numerically: take the $k_t$ estimated for women in the dataset, apply the transformation with $c=5$, then $\lambda=2$, and check that the fitted rates do not change; what do $\sum b_x$ and $\sum k_t$ become?

### Exercise 5.10 ⭐⭐ — A rank-1 SVD on a small matrix (section 5.3.2)

Here is the matrix of the $\ln m$ centered by row, for 3 ages and 4 years:

$$
Z=\begin{pmatrix}0.30&0.10&-0.10&-0.30\\0.15&0.05&-0.05&-0.15\\0.33&0.08&-0.12&-0.29\end{pmatrix}.
$$

(1) Compute the SVD with `numpy` and give the share of variation of the first component. (2) Deduce $b_x$ (sum 1) and $k_t$, and check that $b_xk_t$ reproduces $Z$ to within a few hundredths. (3) Why does this matrix factor almost perfectly, unlike the data of the chapter?

### Exercise 5.11 ⭐⭐ — Uncertainty on the drift (section 5.3.3)

We estimate $\hat\delta=(k_T-k_1)/(T-1)$ with $T=40$ years and a standard deviation of the increments $\sigma=1.57$. (1) What is the standard deviation of $\hat\delta$ if the $k_t$ were observed without error? (2) Give a 95% interval for $\delta$ around $-1.29$. (3) How many years would be needed to reduce the standard deviation of $\hat\delta$ to 0.10? What do you think of that?

### Exercise 5.12 ⭐⭐⭐ — Diversification and trend (section 5.3.4)

A single annuitant has a coefficient of variation $cv_1=0.45$ of discounted cost; trend risk has a coefficient of variation $cv_t=0.010$ for any portfolio. (1) Write the coefficient of variation of the **average** cost of a portfolio of $N$ annuitants, assuming that the two risks are independent and adding the variances. (2) Compute it for $N=100$, $1{,}000$, $10{,}000$, $100{,}000$. (3) From what $N$ does trend risk provide more than half of the total variance? (4) What management decision does this suggest?

## Solutions

### Solution 5.1

```python
from scipy.optimize import brentq
D1, E1 = 1850, 63000
m1 = D1 / E1
print("m70 =", round(m1, 5), "  q (constant force) =", round(1 - np.exp(-m1), 5), "  q (uniform) =", round(m1 / (1 + m1 / 2), 5))
print("relative error =", round(100 / np.sqrt(D1), 2), "%   95% CI for m:", np.round([m1 * (1 - 1.96 / np.sqrt(D1)), m1 * (1 + 1.96 / np.sqrt(D1))], 5))
gap = lambda m: (m / (1 + m / 2)) / (1 - np.exp(-m)) - 1
m_crit = brentq(lambda m: gap(m) - 0.01, 0.01, 2.0)
age_crit = int(np.argmax(M["F"][2019].to_numpy() > m_crit))
print("relative gap at m = 0.1:", round(100 * gap(0.1), 2), "%  at m = 0.2:", round(100 * gap(0.2), 2), "%  1% threshold: m =", round(m_crit, 3), " reached at age", age_crit)
```
<!--output-->
```text
m70 = 0.02937   q (constant force) = 0.02894   q (uniform) = 0.02894
relative error = 2.32 %   95% CI for m: [0.02803 0.0307 ]
relative gap at m = 0.1: 0.08 %  at m = 0.2: 0.3 %  1% threshold: m = 0.378  reached at age 93
```

(1) $m_{70}=0.02937$; $q^{\text{const}}=0.02894$ and $q^{\text{unif}}=0.02894$, almost identical. (2) The relative error is $1/\sqrt{1850}\approx2.32\%$, which gives a 95% interval of [0.02803, 0.0307]. (3) The relative gap between the two conventions is 0.08% at $m=0.1$ and 0.3% at $m=0.2$; it reaches 1% for $m\approx0.38$, a value that the 2019 table for women crosses at age 93. The two conventions therefore differ only at very old ages.


### Solution 5.2

$\ell_{61}=100{,}000\times0.990=99{,}000$; $\ell_{62}=99{,}000\times0.988=97{,}812$; $\ell_{63}=97{,}812\times0.986=96{,}442.6$; $\ell_{64}=96{,}442.6\times0.983=94{,}803.1$. Deaths: $d_{60}=1{,}000$, $d_{61}=1{,}188$, $d_{62}=1{,}369.4$, $d_{63}=1{,}639.5$. Survival: ${}_4p_{60}=0.99\times0.988\times0.986\times0.983=0.94803$. Finally,

$$
{}_{2|2}q_{60}=({}_2p_{60})\,(1-{}_2p_{62})=\dfrac{\ell_{62}-\ell_{64}}{\ell_{60}}=0.97812-0.94803=0.03009 :
$$

a person aged 60 has about a 3% chance of dying between ages 62 and 64.

```python
q = np.array([0.010, 0.012, 0.014, 0.017]); l = 100000 * np.concatenate([[1], np.cumprod(1 - q)])
print(np.round(l, 1), np.round(l[:-1] * q, 1), round(l[4] / l[0], 5), round((l[2] - l[4]) / l[0], 5))
assert abs(l[3] - 96442.6) < 0.1 and abs(l[4] - 94803.1) < 0.1 and abs((l[2] - l[4]) / l[0] - 0.03009) < 1e-5
```
<!--output-->
```text
[100000.   99000.   97812.   96442.6  94803.1] [1000.  1188.  1369.4 1639.5] 0.94803 0.03009
```

### Solution 5.3

(1) $\mu(70)=0.012\,e^{1}=0.03262$ and $\mu(80)=0.012\,e^{2}=0.08867$. (2) $\mu(x+h)/\mu(x)=e^{c h}=2\iff h=\ln2/c=6.93$ years. (3) $\int_{60}^{70}\mu=\frac{\mu(60)}{c}(e^{c\cdot10}-1)=0.12\,(e-1)\approx0.2062$, so the survival probability is $e^{-0.2062}=0.8137$.

```python
c, mu60 = 0.10, 0.012
from scipy.integrate import quad
I_ = quad(lambda x: mu60 * np.exp(c * (x - 60)), 60, 70)[0]
print(round(mu60 * np.exp(c * 10), 5), round(mu60 * np.exp(c * 20), 5), round(np.log(2) / c, 2), round(I_, 5), round(np.exp(-I_), 4))
```
<!--output-->
```text
0.03262 0.08867 6.93 0.20619 0.8137
```


### Solution 5.4

```python
ae0, b0, h0 = ae_ci(120, 160)
print("A/E =", round(ae0, 3), " normal:", round(ae0 * (1 - 1.96 / np.sqrt(120)), 3), round(ae0 * (1 + 1.96 / np.sqrt(120)), 3), " exact:", round(b0, 3), round(h0, 3))
print("deaths needed for ±5%:", int(np.ceil((1.96 / 0.05) ** 2)))
```
<!--output-->
```text
A/E = 0.75  normal: 0.616 0.884  exact: 0.622 0.897
deaths needed for ±5%: 1537
```

(1) The ratio is $120/160=0.75$; the normal interval is [0.616, 0.884]. (2) The exact interval is [0.622, 0.897], slightly **asymmetric** and wider on the upper side (the Poisson distribution is asymmetric for a small number of deaths). (3) $1.96/\sqrt{D}\le0.05\iff D\ge1{,}537$. (4) With 120 deaths, **no subgroup analysis is possible**: if we split into three age bands, each would have about 40 deaths, that is, a precision of ±31%. We must group, or give up on the detailed analysis.


### Solution 5.5

With $i=3\%$, $v=0.970874$, $v^2=0.942596$ and $v^3=0.915142$; $p_{60}=0.988$ and $p_{61}=0.987$. Deaths: $q_{60}=0.012$; $p_{60}q_{61}=0.988\times0.013=0.012844$; $p_{60}p_{61}q_{62}=0.988\times0.987\times0.015=0.014627$. Hence

$$
\begin{aligned}
A^1&=0.970874\times0.012+0.942596\times0.012844+0.915142\times0.014627\\
&=0.011650+0.012107+0.013386=0.037143 .
\end{aligned}
$$

The **single premium** is $50{,}000\times0.037143=1{,}857.2$ dollars. For the temporary annuity,

$$
\begin{aligned}
\ddot a&=1+0.970874\times0.988+0.942596\times0.988\times0.987\\
&=1+0.959223+0.919178=2.878401 ,
\end{aligned}
$$

and the **annual premium** is $1{,}857.2/2.8784=645.2$ dollars.

```python
qq = np.array([0.012, 0.013, 0.015]); v3 = 1 / 1.03
pp = np.cumprod(np.r_[1, 1 - qq[:-1]])
A1 = sum(v3 ** (k + 1) * pp[k] * qq[k] for k in range(3)); a1 = sum(v3 ** k * pp[k] for k in range(3))
print(round(A1, 6), round(50000 * A1, 1), round(a1, 6), round(50000 * A1 / a1, 1))
assert abs(50000 * A1 - 1857.2) < 0.1 and abs(a1 - 2.878401) < 1e-5 and abs(50000 * A1 / a1 - 645.2) < 0.1
```
<!--output-->
```text
0.037143 1857.2 2.878401 645.2
```

### Solution 5.6

(1) With $q$ constant, ${}_kp=(1-q)^k$ and $\ddot a=\sum_{k\ge0}\big(v(1-q)\big)^k=\dfrac{1}{1-v(1-q)}$; $A=\sum_{k\ge0}v^{k+1}(1-q)^kq=vq\,\ddot a$. (2) $1-d\,\ddot a=\dfrac{1-v(1-q)-(1-v)}{1-v(1-q)}=\dfrac{vq}{1-v(1-q)}=A$ (since $d=1-v$). (3) With $q=0.02$ and $v=1/1.02$: $1-v(1-q)=1-0.960784=0.039216$, so $\ddot a=25.5$ and $A=0.5$.

```python
q0, v0 = 0.02, 1 / 1.02
a0 = 1 / (1 - v0 * (1 - q0)); A0 = v0 * q0 * a0
print(round(a0, 4), round(A0, 4), round(1 - (1 - v0) * a0, 4))
```
<!--output-->
```text
25.5 0.5 0.5
```


### Solution 5.7

```python
for ii in (0.0, 0.01, 0.02, 0.03, 0.04):
    print(ii, round(1000 * actuarial_values(Q["F"], ii)[1][65]))
a0_ = actuarial_values(Q["F"], 0.0)[1][65]
q80 = extend(q_from_m(M["F"][1980].to_numpy()), P_GM["F"])
print("average duration (ä at 0%):", round(a0_, 2), "  1980 vs 2019 at 2%:", round(actuarial_values(q80, 0.02)[1][65], 3), round(actuarial_values(Q["F"], 0.02)[1][65], 3))
```
<!--output-->
```text
0.0 14951
0.01 13720
0.02 12653
0.03 11723
0.04 10907
average duration (ä at 0%): 14.95   1980 vs 2019 at 2%: 10.948 12.653
```

(1) The costs are \$14,951, \$13,720, \$12,653, \$11,723 and \$10,907 for 0%, 1%, 2%, 3% and 4%. (2) At 0%, the annuity simply costs the **average number of payments** (the first being paid in advance): 14.95, that is, about $e_{65}+\tfrac12$; this is the average remaining lifetime, to within half a year. (3) From 1% to 2%, the cost falls by 7.8%; moving from the 2019 table to the 1980 table at 2% would lower the cost by 13.5%: **a table some forty years old weighs more than one point of technical rate**.


### Solution 5.8

Prospective: ${}_1V=C\,A^1_{61:\overline2|}-P\,\ddot a_{61:\overline2|}$ with $A^1_{61:\overline 2|}=vq_{61}+v^2p_{61}q_{62}=0.013725+0.014215=0.027941$ (rounded at the end) and $\ddot a_{61:\overline2|}=1+v\,p_{61}=1.966667$, so ${}_1V=2{,}794.1-1{,}370.4\times1.966667\approx99$ dollars. Retrospective: ${}_1V=\dfrac{P(1+i)-C\,q_{60}}{p_{60}}$ (a single year has elapsed). Thiele's recursion: $({}_0V+P)(1+i)=q_{60}C+p_{60}\,{}_1V$ with ${}_0V=0$: this is exactly the retrospective formula.

```python
qq3 = [0.013, 0.014, 0.015]; C3, P3 = 100000, 1370.4
Q3 = np.zeros(65); Q3[60:63] = qq3; Q3[63] = 1.0
V1_pro = prospective_reserve(Q3, I, 60, 3, C3, P3, 1)
V1_retro = (P3 * (1 + I) - C3 * qq3[0]) / (1 - qq3[0])
print(round(V1_pro, 2), round(V1_retro, 2), round((0 + P3) * (1 + I) - (qq3[0] * C3 + (1 - qq3[0]) * V1_pro), 3))
```
<!--output-->
```text
99.0 99.1 0.097
```

The two methods give ${}_1V=99.0$ dollars (prospective) and $99.1$ dollars (retrospective); the gap of about ten cents comes from rounding the premium to \$1,370.4 (the exact premium is about \$1,370.36).


### Solution 5.9

(1) For the first transformation: $a_x+c\,b_x+b_x(k_t-c)=a_x+b_xk_t$; for the second: $a_x+(\lambda b_x)(k_t/\lambda)=a_x+b_xk_t$. (2) The first degree of freedom is removed by $\sum k_t=0$ (we can no longer move a constant), the second by $\sum b_x=1$ (we can no longer trade a scale): **the solution is unique**. Even the common sign ($b\to-b$, $k\to-k$, same rates), which the SVD leaves free, is fixed: with $-b_x$, the sum would be $-1$. (3) Check:

```python
ax_f, bx_f, kt_f, _ = lc_fit(M["F"])
base = np.exp(ax_f[:, None] + bx_f[:, None] * kt_f[None, :])
c_, lam = 5.0, 2.0
a2, b2, k2 = ax_f + c_ * bx_f, bx_f, kt_f - c_
a3, b3, k3 = a2, lam * b2, k2 / lam
print(np.abs(np.exp(a3[:, None] + b3[:, None] * k3[None, :]) / base - 1).max(), round(b3.sum(), 2), round(k3.sum(), 1))
```
<!--output-->
```text
1.887379141862766e-15 2.0 -100.0
```

The rates are identical (maximum relative gap of the order of $10^{-15}$), but $\sum b_x=2.0$ and $\sum k_t=-100.0$: we have left the normalization. This is why we **always compare estimates with values normalized in the same way**.


### Solution 5.10

```python
Z = np.array([[0.30, 0.10, -0.10, -0.30], [0.15, 0.05, -0.05, -0.15], [0.33, 0.08, -0.12, -0.29]])
U, S, Vt = np.linalg.svd(Z, full_matrices=False)
b = U[:, 0] / U[:, 0].sum(); k = S[0] * Vt[0] * U[:, 0].sum()
print("share of the 1st component:", round(S[0] ** 2 / (S ** 2).sum(), 4), " b =", b.round(3), " k =", k.round(3))
print("maximum gap |Z − b k|:", np.abs(Z - np.outer(b, k)).max().round(3))
```
<!--output-->
```text
share of the 1st component: 0.9981  b = [0.395 0.197 0.408]  k = [ 0.783  0.227 -0.272 -0.737]
maximum gap |Z − b k|: 0.013
```

(1) The first component explains 99.81% of the variation. (2) We get $b=(0.395, 0.197, 0.408)$ and $k=(0.783, 0.227, -0.272, -0.737)$, and the product $b_xk_t$ reproduces $Z$ to within 0.013. (3) This matrix was **constructed** (almost exactly of rank 1, up to small deviations): there is no Poisson noise. The data of the chapter contain random deaths: there, the first component explains only 64%.


### Solution 5.11

(1) The increments are independent with variance $\sigma^2$, so $\mathrm{Var}(\hat\delta)=\sigma^2(T-1)/(T-1)^2=\sigma^2/(T-1)$ and the standard deviation is $\sigma/\sqrt{T-1}=0.25$. (2) 95% interval: $-1.29\pm1.96\times0.25$, that is, [-1.78, -0.8]: the drift is known to within about ±38%. (3) We would need $T-1=\sigma^2/0.10^2\approx246$ years, almost two and a half centuries of annual data: **this uncertainty cannot be reduced by collecting data**, only acknowledged and carried into the projections.

```python
sg, T_ = 1.57, 40
sd = sg / np.sqrt(T_ - 1)
print(round(sd, 3), np.round([-1.29 - 1.96 * sd, -1.29 + 1.96 * sd], 2), round(100 * 1.96 * sd / 1.29), "%", round(sg ** 2 / 0.10 ** 2))
```
<!--output-->
```text
0.251 [-1.78 -0.8 ] 38 % 246
```


### Solution 5.12

(1) The variances add up: $cv^2(N)=cv_1^2/N+cv_t^2$. (2) The code gives the values below. (3) Trend risk provides more than half of the total variance when $cv_t^2>cv_1^2/N$, that is, $N>(cv_1/cv_t)^2=2{,}025$. (4) Beyond a few thousand annuitants, **growing no longer reduces the risk**: it must be transferred (longevity reinsurance, chapter 6) or covered by a margin or capital, rather than waiting for pooling to do the job.

```python
cv1, cvt = 0.45, 0.010
for N in (100, 1000, 10000, 100000):
    print(N, round(100 * np.sqrt(cv1 ** 2 / N + cvt ** 2), 2), "%   share of the trend:", round(100 * cvt ** 2 / (cv1 ** 2 / N + cvt ** 2)), "%")
print("N* =", round((cv1 / cvt) ** 2))
```
<!--output-->
```text
100 4.61 %   share of the trend: 5 %
1000 1.74 %   share of the trend: 33 %
10000 1.1 %   share of the trend: 83 %
100000 1.01 %   share of the trend: 98 %
N* = 2025
```



---

# Chapter 6: ➕ Reinsurance — exercises and applications

> 🧭 **How it works.** This workbook chapter goes with chapter 6 of the book (reinsurance and its pricing). The **applications** go back, in small commented steps, over the book's studies on the data `large_claims.csv` and `annual_cat.csv` (simulated: we know the truth). The **exercises** (⭐ direct, ⭐⭐ needs some reasoning, ⭐⭐⭐ a small study) are solved at the end, with the calculation by hand whenever it is feasible. A single cell loads the libraries and the data; every block after it builds on it.

```python
import sys
import numpy as np, pandas as pd
from scipy import stats, integrate, optimize
sys.path.insert(0, "build")
import tools_ch06 as T           # layer(), burning_cost(), gpd_price(), simulate()…
claims, cat = T.load()
x = claims["amount"].values      # 2,898 claims, 2010-2024
c = cat["cat_loss"].values       # 40 years of catastrophe losses
```


## Applications

### Application 6.1 — Sharing eight claims between three treaties (sections 6.1.2 and 6.1.3)

**Goal.** Reproduce the book's table, then find which retained line cedes as much as the excess of loss.

**Step 1 — The three ways of sharing.** We take again eight claims (in thousands of dollars) and their sums insured.

```python
X = np.array([30, 45, 80, 120, 250, 600, 900, 2000.])        # claims
V = np.array([200, 300, 500, 800, 1000, 2500, 3000, 5000.])  # sums insured
t = pd.DataFrame({"claim": X, "sum_insured": V})
t["quota_share_30"] = 0.3 * X                                 # 30% of each claim
t["surplus_1000"] = np.maximum(0, 1 - 1000 / V) * X           # cession in proportion to the excess over 1,000
t["xl_500_xs_500"] = T.layer(X, 500, 500)                     # per risk layer
print(t.sum().round(1).to_string())
```
<!--output-->
```text
claim              4025.0
sum_insured       13300.0
quota_share_30     1207.5
surplus_1000       2560.0
xl_500_xs_500      1000.0
```

**Step 2 — A retained line that cedes as much as the excess of loss.** We look for $R$ such that the surplus share cedes 1,000.

```python
ceded = lambda R: (np.maximum(0, 1 - R / V) * X).sum()
R_eq = optimize.brentq(lambda R: ceded(R) - 1000, 1000, 5000)
print(f"equivalent retained line: {R_eq:,.0f}  (cedes {ceded(R_eq):.0f})")
```
<!--output-->
```text
equivalent retained line: 2,714  (cedes 1000)
```

**What we see.** The retained line that cedes as much as the layer "500 xs 500" is 2,714 thousand dollars. In other words, the cedent would have to **keep** nearly \$2.7 million per risk in order to cede only 1,000: the layer, which comes into play only above 500 on each claim, is a **much more precise** way of cutting the tail. For the same amount ceded, the two treaties do not protect against the same years: the surplus share also cedes parts of small claims on large risks.


### Application 6.2 — The coefficient of variation and the retention (section 6.1.1)

**Goal.** Measure what the cedent gains by capping each claim.

**Step 1 — CV of a capped claim.** We cap each claim at a retention $r$ and calculate the CV of the net claim, then that of the annual loss, $\sqrt{(1+\mathrm{CV}^2)/\lambda}$.

```python
lam = T.LAMBDA_2025
rows = []
for r in [1e5, 2.5e5, 5e5, 1e6, 2e6, np.inf]:
    xn = np.minimum(x, r)
    cv = xn.std() / xn.mean()
    rows.append({"retention": r, "cv_claim": cv, "cv_annual": np.sqrt((1 + cv ** 2) / lam)})
print(pd.DataFrame(rows).round(3).to_string(index=False))
```
<!--output-->
```text
 retention  cv_claim  cv_annual
  100000.0     0.851      0.083
  250000.0     1.202      0.099
  500000.0     1.547      0.117
 1000000.0     1.902      0.136
 2000000.0     2.258      0.156
       inf     2.508      0.171
```

**Step 2 — Equivalent portfolio size.** What portfolio (number of claims) would give, without reinsurance, the annual CV obtained with a retention of \$500,000?

```python
cv0 = x.std() / x.mean(); cv5 = np.minimum(x, 5e5).std() / np.minimum(x, 5e5).mean()
lam_equiv = lam * (1 + cv0 ** 2) / (1 + cv5 ** 2)
print(f"{lam_equiv:,.0f} claims a year, that is, {lam_equiv / lam:.1f} times the portfolio")
```
<!--output-->
```text
535 claims a year, that is, 2.1 times the portfolio
```

**What we see.** Capping at \$500,000 brings the CV of a claim from 2.51 down to 1.55 and that of the annual loss to 11.7%; getting the same regularity without reinsurance would take a portfolio **2.1 times larger**. Going lower (\$100,000) reduces the CV further, but at the price of a much higher ceded premium: this is the same trade-off as in section 6.3.


### Application 6.3 — The burning cost of a layer (section 6.2.1)

**Goal.** Calculate step by step (with pandas) the burning cost of the layer "\$1M xs \$1M", then measure the effect of each correction.

**Step 1 — Annual loss of the layer.** We apply the layer to each claim, then add up by year.

```python
a, L = 1e6, 1e6
per_year = claims.assign(loss=T.layer(claims["amount"], a, L)).groupby("accident_year")["loss"].sum()
t = pd.DataFrame({"raw": per_year, "factor": T.factor_2025(per_year.index.values)})
t["adjusted"] = t["raw"] * t["factor"]
print(t.assign(raw=t["raw"] / 1e6, adjusted=t["adjusted"] / 1e6).round(2).head(6).to_string())   # amounts in $ million
```
<!--output-->
```text
                raw  factor  adjusted
accident_year                        
2010           1.56    1.56      2.43
2011           3.18    1.51      4.81
2012           2.25    1.47      3.31
2013           2.10    1.43      2.99
2014           3.00    1.38      4.15
2015           0.84    1.34      1.13
```

**Step 2 — Averages and comparison with the truth.**

```python
truth = T.true_price(a, L)
for name in ["raw", "adjusted"]:
    print(f"{name:9s} ${t[name].mean()/1e6:.2f}M  ({t[name].mean()/truth - 1:+.0%} compared with the truth, ${truth/1e6:.2f}M)")
```
<!--output-->
```text
raw       $1.95M  (-26% compared with the truth, $2.63M)
adjusted  $2.50M  (-5% compared with the truth, $2.63M)
```

**Step 3 — Indexing at 4% out of habit.** We start again, inflating each claim by $1.04^{2025-t}$ before the layer.

```python
infl = np.array([T.layer(claims.loc[claims["accident_year"] == y, "amount"].values * 1.04 ** (2025 - y), a, L).sum() for y in t.index])
print(f"with 4% inflation: ${(infl * t['factor']).mean()/1e6:.2f}M")
```
<!--output-->
```text
with 4% inflation: $4.55M
```

**What we see.** The raw figure is \$1.95 million, the adjusted one \$2.50 million, the truth \$2.63 million: the exposure adjustment closes most of a 26% gap. The needless indexation at 4% gives \$4.55 million, **73% too much**: the layer amplifies inflation assumptions.


### Application 6.4 — The exposure curve (section 6.2.2)

**Goal.** Estimate $G(d)=E[\min(X,d)]/E[X]$ and deduce the price of layers from it.

**Step 1 — The curve.**

```python
G = lambda d: T.empirical_lev(x, d) / x.mean()
for d in [1e5, 2.5e5, 5e5, 1e6, 2e6, 3e6]:
    print(f"G(${d/1e6:g}M) = {G(d):.3f}")
```
<!--output-->
```text
G($0.1M) = 0.378
G($0.25M) = 0.569
G($0.5M) = 0.735
G($1M) = 0.877
G($2M) = 0.964
G($3M) = 0.993
```

**Step 2 — Price by frequency × severity.** The expected loss of "$L$ xs $a$" is $\lambda\,E[X]\,(G(a+L)-G(a))$.

```python
for a, L in T.LAYERS:
    price = T.LAMBDA_2025 * x.mean() * (G(a + L) - G(a))
    print(f"{L/1e6:g} xs {a/1e6:g}: ${price/1e6:.2f}M  (truth ${T.true_price(a, L)/1e6:.2f}M)")
```
<!--output-->
```text
0.5 xs 0.5: $4.11M  (truth $4.47M)
1 xs 1: $2.52M  (truth $2.63M)
2 xs 2: $1.00M  (truth $1.42M)
```

**What we see.** The curve approach gives \$4.11, \$2.52 and \$1.00 million for the three layers, against true values of \$4.47, \$2.63 and \$1.42 million: the gaps are of the same order as those of the adjusted burning cost, because both use the same claims. 3.6% of the expected loss lies above \$2 million per claim, but these claims are only **15 out of 2,898**: the precision of $G$ at large values is low.


### Application 6.5 — Fitting a GPD: stability across thresholds (section 6.2.3)

**Goal.** See how the tail index and the price of a layer vary with the threshold.

**Step 1 — The fits.**

```python
rows = []
for u in [2e5, 3e5, 5e5, 7.5e5, 1e6]:
    xi, beta, n = T.fit_gpd(claims, u)
    lam_u = T.exceedance_rate(claims, u)
    rows.append({"threshold": u, "n": n, "xi": xi, "beta": beta, "price_1xs1": T.gpd_price(1e6, 1e6, u, xi, beta, lam_u)})
print(pd.DataFrame(rows).round(3).to_string(index=False))
```
<!--output-->
```text
 threshold   n     xi       beta  price_1xs1
  200000.0 366  0.318 306656.347 2329996.465
  300000.0 259  0.217 397435.465 2403833.599
  500000.0 177  0.416 312974.734 2208253.719
  750000.0  87  0.205 539176.465 2440414.159
 1000000.0  49 -0.153 973149.529 2529452.430
```

**Step 2 — Confidence interval for $\xi$.** The approximate standard error of the estimator is $(1+\xi)/\sqrt n$.

```python
for r in rows:
    se = (1 + r["xi"]) / np.sqrt(r["n"])
    print(f"u = {r['threshold']:>9,.0f}  xi = {r['xi']:+.2f}  [{r['xi'] - 1.96*se:+.2f}, {r['xi'] + 1.96*se:+.2f}]")
```
<!--output-->
```text
u =   200,000  xi = +0.32  [+0.18, +0.45]
u =   300,000  xi = +0.22  [+0.07, +0.37]
u =   500,000  xi = +0.42  [+0.21, +0.62]
u =   750,000  xi = +0.20  [-0.05, +0.46]
u = 1,000,000  xi = -0.15  [-0.39, +0.08]
```

**What we see.** $\hat\xi$ goes from -0.15 to 0.42 depending on the threshold, and the price of "\$1M xs \$1M" from \$2.21 to \$2.53 million (truth \$2.63 million). The interval for $\hat\xi$ at the \$1 million threshold (49 excesses) contains **zero**: we do not even know whether the tail is heavy or light. No threshold gives a "stable" result; the report has to say so.


### Application 6.6 — Bootstrap: by years or by claims? (section 6.2.4)

**Goal.** Compare two ways of resampling and understand which one underestimates the uncertainty.

**Step 1 — By years (the book's method).**

```python
a, L = 2e6, 2e6
b_years = T.year_bootstrap(claims, a, L, B=1000)
print(f"by years: [{np.percentile(b_years, 2.5)/1e6:.2f}, {np.percentile(b_years, 97.5)/1e6:.2f}] $ million")
```
<!--output-->
```text
by years: [0.54, 1.53] $ million
```

**Step 2 — By claims.** We draw 2,898 claims with replacement, whatever their year, and calculate the adjusted average loss of the layer, each claim keeping its own year.

```python
rng = np.random.default_rng(3)
yr = claims["accident_year"].values; w = T.factor_2025(yr)
b_claims = []
for _ in range(1000):
    i = rng.integers(0, len(x), len(x))
    b_claims.append((T.layer(x[i], a, L) * w[i]).sum() / 15)
print(f"by claims: [{np.percentile(b_claims, 2.5)/1e6:.2f}, {np.percentile(b_claims, 97.5)/1e6:.2f}] $ million")
```
<!--output-->
```text
by claims: [0.45, 1.66] $ million
```

**What we see.** The two intervals are \$0.99 and \$1.21 million wide. The bootstrap by claims fixes the total number of claims and **ignores how much the number of claims varies from one year to the next**; it treats claims from different years as interchangeable. Its assumptions differ from those of the bootstrap by years, and so does its result: an interval 123% as wide as the one by years. Neither is "the right one": we choose the one whose assumptions match the way the data are produced (here, years with different exposures). In both cases, the truth (\$1.42 million) falls inside the interval.


### Application 6.7 — A catastrophe layer (section 6.2.5)

**Goal.** Estimate a catastrophe layer with 40 years of data, and measure what we do not know.

**Step 1 — Fitted Pareto distribution.**

```python
alpha, p = T.pareto_cat(cat)
print(f"alpha = {alpha:.2f}  frequency of years with an event = {p:.1%}  ({(c > 0).sum()} years)")
```
<!--output-->
```text
alpha = 1.33  frequency of years with an event = 42.5%  (17 years)
```

**Step 2 — The layer "\$10M xs \$10M".**

```python
a, L = 1e7, 1e7
emp = T.layer(c, a, L).mean()
par = T.pareto_price(a, L, p, alpha)
print(f"empirical ${emp/1e6:.2f}M | Pareto ${par/1e6:.2f}M | truth ${T.true_cat_price(a, L)/1e6:.2f}M")
print(f"years hit in the history: {(c > a).sum()} out of {len(c)}")
```
<!--output-->
```text
empirical $0.26M | Pareto $0.31M | truth $0.50M
years hit in the history: 2 out of 40
```

**What we see.** In the history, the layer is hit in only 2 years out of 40; the empirical expected loss is \$0.26 million and rests on those years alone. The true price of \$0.50 million corresponds to a ROL of 5.0% and a payback period of 20 years: **40 years of history are not enough to check it**.


### Application 6.8 — The risk loading (section 6.2.6)

**Goal.** Calculate the technical premium of a layer under two principles, and measure how sensitive it is to their parameters.

**Step 1 — The distribution of the annual loss of the layer "\$1M xs \$1M".**

```python
ch = T.true_annual_loss(1e6, 1e6, N=20000, seed=5)
E, sd, var995 = ch.mean(), ch.std(), np.percentile(ch, 99.5)
K = var995 - E
print(f"E = {E/1e6:.2f}  standard deviation = {sd/1e6:.2f}  99.5% VaR = {var995/1e6:.2f}  K = {K/1e6:.2f} ($ million)")
```
<!--output-->
```text
E = 2.61  standard deviation = 1.43  99.5% VaR = 7.04  K = 4.43 ($ million)
```

**Step 2 — Grids of parameters.**

```python
print("Standard deviation principle: relative loading for each k")
print({k: f"{k*sd/E:.0%}" for k in [0.05, 0.10, 0.15, 0.20, 0.30]})
print("Cost of capital: relative loading for each i")
print({i: f"{i*K/E:.0%}" for i in [0.04, 0.06, 0.08, 0.10, 0.12]})
```
<!--output-->
```text
Standard deviation principle: relative loading for each k
{0.05: '3%', 0.1: '5%', 0.15: '8%', 0.2: '11%', 0.3: '16%'}
Cost of capital: relative loading for each i
{0.04: '7%', 0.06: '10%', 0.08: '14%', 0.1: '17%', 0.12: '20%'}
```

**What we see.** The expected loss is \$2.61 million, the standard deviation \$1.43 million, the unexpected loss $K$ \$4.43 million. The relative loading goes from 3% to 16% with the standard deviation principle ($k$ from 0.05 to 0.30), from 7% to 20% with the cost of capital (from 4% to 12%): **the parameters matter as much as the principle**.


### Application 6.9 — Comparing programs (section 6.3.2)

**Goal.** Redo the book's comparison with your own parameters.

**Step 1 — The gross result.**

```python
simu = T.simulate(N=10000, seed=11)
gross = simu["gross"]
premium = gross.mean() / 0.70
result = 0.75 * premium - gross
q = lambda r: np.percentile(r, 0.5)
K0 = result.mean() - q(result)
print(f"K without reinsurance: ${K0/1e6:.2f}M  ruin at $8M: {(result < -8e6).mean():.2%}")
```
<!--output-->
```text
K without reinsurance: $13.94M  ruin at $8M: 3.03%
```

**Step 2 — A function that evaluates a program.**

```python
def assess(recoveries, ceded_premium):
    r = result + recoveries - ceded_premium
    K = r.mean() - q(r)
    return {"cost": ceded_premium - recoveries.mean(), "K": K, "saving": K0 - K, "ruin": (r < -8e6).mean()}
```

**Step 3 — Quota share: what share to cede?** With a 25% commission, we vary $\alpha$.

```python
for alpha in [0.1, 0.2, 0.3, 0.4]:
    b = assess(alpha * gross + 0.25 * alpha * premium, alpha * premium)
    print(f"alpha {alpha:.0%}: cost ${b['cost']/1e6:.2f}M  K ${b['K']/1e6:.1f}M  cost per $ saved {b['cost']/b['saving']:.3f}")
```
<!--output-->
```text
alpha 10%: cost $0.21M  K $12.5M  cost per $ saved 0.148
alpha 20%: cost $0.41M  K $11.2M  cost per $ saved 0.148
alpha 30%: cost $0.62M  K $9.8M  cost per $ saved 0.148
alpha 40%: cost $0.82M  K $8.4M  cost per $ saved 0.148
```

**Step 4 — Excess of loss: what retention?** The same 35% loading for a layer with a limit of \$1 million.

```python
for a in [2.5e5, 5e5, 1e6, 2e6]:
    rec = T.aggregate(simu, T.layer(simu["claims"], a, 1e6))
    b = assess(rec, 1.35 * rec.mean())
    print(f"retention ${a/1e6:g}M: cost {b['cost']/1e6:.2f}  capital saved {b['saving']/1e6:.2f}  per $ {b['cost']/b['saving']:.2f}")
```
<!--output-->
```text
retention $0.25M: cost 3.43  capital saved 5.49  per $ 0.63
retention $0.5M: cost 1.99  capital saved 4.53  per $ 0.44
retention $1M: cost 0.88  capital saved 2.96  per $ 0.30
retention $2M: cost 0.29  capital saved 1.38  per $ 0.21
```

**What we see.** The quota share costs \$0.41 million for 20% and \$0.82 million for 40%: its cost and its effect on $K$ are **proportional** to $\alpha$, so the cost per dollar stays constant (0.148). For the excess of loss, the retention changes everything: with a retention of \$250,000 the cedent pays a premium of \$13.24 million to recover 34% of its average claims; with a retention of \$2 million it pays \$1.10 million for a protection that is hit far less often (about 1.3 expected claims a year above \$2 million, against 26 above \$250,000).


### Application 6.10 — Counterparty and exhaustion (section 6.3.4)

**Goal.** Vary the reinsurer's probability of default, then the number of reinstatements.

**Step 1 — Reinsurer's default on a stop-loss.**

```python
rec = T.layer(gross, 38e6, 10e6); cost_sl = 1.4 * rec.mean()
rng = np.random.default_rng(5)
ruins = {}
for pd_def in [0.0, 0.005, 0.02, 0.05]:
    d = rng.random(len(gross)) < pd_def
    r = result + np.where(d, 0.5 * rec, rec) - cost_sl
    ruins[pd_def] = (r < -8e6).mean()
    print(f"default {pd_def:.1%} (independent): ruin {ruins[pd_def]:.3%}")
```
<!--output-->
```text
default 0.0% (independent): ruin 0.020%
default 0.5% (independent): ruin 0.020%
default 2.0% (independent): ruin 0.040%
default 5.0% (independent): ruin 0.140%
```

**Step 2 — Annual limit of a layer "\$2M xs \$2M".** The annual loss `ch2` is that of the truth; we vary the number of reinstatements $k$ (annual limit of $(1+k)\times2$ million dollars).

```python
ch2 = T.true_annual_loss(2e6, 2e6)
for k in [0, 1, 2, 3]:
    cap = (1 + k) * 2e6
    print(f"{k} reinstatement(s): cap reached in {(ch2 >= cap).mean():.1%} of years; covers {np.minimum(ch2, cap).mean() / ch2.mean():.1%} of the expected loss")
```
<!--output-->
```text
0 reinstatement(s): cap reached in 36.6% of years; covers 73.7% of the expected loss
1 reinstatement(s): cap reached in 7.7% of years; covers 95.3% of the expected loss
2 reinstatement(s): cap reached in 1.1% of years; covers 99.4% of the expected loss
3 reinstatement(s): cap reached in 0.1% of years; covers 99.9% of the expected loss
```

**What we see.** An **independent** default at 5% a year takes the probability of ruin from 0.02% to 0.14%: little in percentage points, but much more in proportion (these probabilities rest on only a few simulated years: read them as orders of magnitude). The annual limit matters more: with no reinstatement, the cover **honors only 74% of the expected loss**, with one reinstatement 95%, with three 100%.


## Exercises

### Exercise 6.1 ⭐ — Quota share with commission (section 6.1.2)

A cedent collects \$10 million of premiums, has \$3 million of expenses (30%) and suffers \$7 million of claims. It cedes **40%** under a quota share with a ceding commission of **30%** of the ceded premium. Calculate the ceded premium, the ceded claims, the commission, then the result of the cedent and of the reinsurer before and after. What happens if the claims amount to \$8 million?

### Exercise 6.2 ⭐ — Surplus share (section 6.1.2)

A retained line of \$500,000 is set. A risk with a sum insured of \$2 million suffers a claim of \$1.2 million; its premium is \$20,000. A second risk of \$400,000 suffers a claim of \$300,000. Calculate the ceded shares of claim and premium.

### Exercise 6.3 ⭐ — A per risk layer (section 6.1.3)

The layer "300 xs 200" (in thousands of dollars) applies to the claims 150, 250, 400 and 700. Calculate the recoveries and the net amount. Same question with an annual limit of 400.

### Exercise 6.4 ⭐⭐ — Reinstatements (section 6.1.3)

A layer "1,000 xs 1,000" (in thousands of dollars) costs 400 a year. It has **two** reinstatements: the first at 100% pro rata as to amount, the second at 50%. The year's claims hit the layer for 600, 1,000, 1,000 then 500. Calculate the reinsurer's payments (annual limit $3\times1{,}000$), the reinstatement premiums and the net cost.

### Exercise 6.5 ⭐⭐ — Capping beats growing (section 6.1.1)

A portfolio has $\lambda=100$ claims a year, with coefficient of variation $\mathrm{CV}(X)=3$. Calculate the CV of the annual loss. What would it be with a portfolio four times larger? With a cap that brings the CV of a claim down to 1? What do you conclude?

### Exercise 6.6 ⭐ — Burning cost by hand (section 6.2.1)

The annual losses (in millions of dollars) of a layer over five years are 0.8, 0, 2.4, 0.5 and 1.2, for exposures of 100, 110, 120, 130 and 140 respectively. What is the pure premium for an exposure of 150? How far is it from the raw average?

### Exercise 6.7 ⭐⭐ — The leverage of inflation (section 6.2.1)

Four claims of \$0.9, \$1.2, \$1.5 and \$2.5 million go through the layer "\$1M xs \$1M". With 5% inflation a year for three years, by how much does the cost of the layer increase? Compare with the increase in the claims.

### Exercise 6.8 ⭐⭐ — Pareto and layer prices (section 6.2.2)

There are 10 claims a year above \$1 million, and they follow a Pareto distribution with parameter $\alpha$: $P(X>x\mid X>10^6)=(10^6/x)^{\alpha}$, with $x$ in dollars. Calculate the expected annual loss of "\$2M xs \$1M" for $\alpha=2.5$, then $\alpha=1.5$. Comment.

### Exercise 6.9 ⭐⭐ — The GPD formula (section 6.2.3)

With $u=500{,}000$, $\xi=0.3$, $\beta=400{,}000$ and $\lambda_u=12$ a year, calculate the expected annual loss of "\$1M xs \$1M" with the closed formula, then by numerical integration of the survival function. What does the price become if $\xi$ goes to 0.5?

### Exercise 6.10 ⭐⭐⭐ — Do bootstrap intervals cover the truth? (section 6.2.4)

Replay "fifteen years of observation" 200 times under the truth, calculate the bootstrap interval by years for the layer "\$2M xs \$2M", and measure the **share of the intervals that contain the truth**. Is it 95%?

### Exercise 6.11 ⭐⭐⭐ — Quota share or excess of loss? (section 6.3.2)

In the study of application 6.9 (25% commission), what quota share $\alpha$ saves as much capital as the excess of loss "\$1M xs \$1M" with a 35% loading? What does it cost? At what commission would the quota share cost as much as the excess of loss?

### Exercise 6.12 ⭐⭐⭐ — Sizing a stop-loss (section 6.3.2)

With the book's limit of \$10 million and loading of 40%, what is the **highest retention** (and so the cheapest) that keeps the probability of ruin at \$8 million below 1%? Give the corresponding cost.

## Solutions

### Solution 6.1

All amounts are in millions of dollars. Ceded premium $0.4\times10=4$; ceded claims $0.4\times7=2.8$; commission $0.3\times4=1.2$. **Before**: $10-3-7=0$. **After**, the cedent keeps a premium of 6, claims of $4.2$ and expenses of $3-1.2=1.8$: $6-4.2-1.8=0$. The reinsurer: $4-2.8-1.2=0$. The commission covers the expenses exactly: with a loss ratio of 70%, everyone breaks even. With \$8 million of claims: before, $10-3-8=-1$; after, the cedent has $6-4.8-1.8=-0.6$ and the reinsurer $4-3.2-1.2=-0.4$: the loss is **shared 60/40**, like the premium.


### Solution 6.2

First risk: cession rate $\tau=1-500{,}000/2{,}000{,}000=75\%$; ceded claim $0.75\times1.2=0.9$ million dollars, kept $0.3$ million; ceded premium $0.75\times20{,}000=15{,}000$ dollars. Second risk: the sum insured (400,000) is below the retained line: $\tau=0$; nothing is ceded, and the claim of \$300,000 stays with the cedent.

### Solution 6.3

Payments: $150\to0$; $250\to50$; $400\to200$ (the claim exceeds 200 by 200, limit 300); $700\to300$ (exceeds by 500, capped at 300). Total **550**, net $1{,}500-550=950$. With an annual limit of 400, the reinsurer pays $\min(550,\,400)=400$ and the net amount is $1{,}100$.


### Solution 6.4

Annual limit $3{,}000$. First claim on the layer: 600 paid; 600 restored at 100%: premium $400\times600/1000=240$ (400 of capacity left at 100%). Second: 1,000 paid (total 1,600); 400 restored at 100% ($400\times400/1000=160$), then 600 at 50% ($0.5\times400\times600/1000=120$). Third: 1,000 paid (total 2,600); the remaining capacity of the second reinstatement is 400 at 50%: $0.5\times400\times400/1000=80$. Fourth: 500 claimed, but only $3{,}000-2{,}600=400$ of the annual limit is left: 400 paid, nothing restored.

**Payments: $600+1{,}000+1{,}000+400=3{,}000$; reinstatement premiums: $240+160+120+80=600$**; net cost $400+600-3{,}000=-2{,}000$, that is, a gain of 2,000.

```python
def reinstatements(losses, L, premium, reinst_rates, cap):
    """reinst_rates: list of rates (one per reinstatement); each one has a capacity of L"""
    left = [L] * len(reinst_rates); paid = reinst_premium = 0.0
    for p in losses:
        p = min(p, L, cap - paid)
        paid += p; to_restore = p
        for j, t in enumerate(reinst_rates):
            r = min(to_restore, left[j]); reinst_premium += t * premium * r / L; left[j] -= r; to_restore -= r
    return paid, reinst_premium
print(reinstatements([600, 1000, 1000, 500], 1000, 400, [1.0, 0.5], 3000))
```
<!--output-->
```text
(3000.0, 600.0)
```


### Solution 6.5

$\mathrm{CV}(S)=\sqrt{(1+9)/100}=0.316$. With four times more claims: $\sqrt{10/400}=0.158$, half as much. With a cap that brings the CV of a claim down to 1: $\sqrt{(1+1)/100}=0.141$, **better** than the quadrupled portfolio. The ratio of equivalent sizes is $(1+9)/(1+1)=5$: capping is equivalent to multiplying the portfolio by 5. Conclusion: non-proportional reinsurance brings a regularity that pooling alone cannot give.


### Solution 6.6

Factors $150/E_t$: 1.5, 1.364, 1.25, 1.154 and 1.071. Adjusted losses: $0.8\times1.5=1.2$; $0$; $2.4\times1.25=3.0$; $0.5\times1.154=0.577$; $1.2\times1.071=1.286$. Their sum is 6.063, and the **average is \$1.213 million**. The raw average is $4.9/5=0.98$ million dollars: the gap (+24%) comes from the growing exposure.


### Solution 6.7

Inflation coefficient: $1.05^3=1.1576$. Claims, in millions of dollars: $0.9\to1.042$; $1.2\to1.389$; $1.5\to1.736$; $2.5\to2.894$. Losses of the layer (limit of 1): before, $0+0.2+0.5+1=1.7$; after, $0.042+0.389+0.736+1=2.167$. The cost of the layer rises by **27.5%**, while the claims rise by 15.8%: this is the leverage effect (the last claim was already capped, and the first one enters the layer).


### Solution 6.8

With $\lambda_u=10$ and $u=10^6$, the expected loss is
$$10\int_{10^6}^{3\times10^6}\Bigl(\frac{10^6}{x}\Bigr)^\alpha dx=10\cdot\frac{10^{6\alpha}}{\alpha-1}\bigl[(10^6)^{1-\alpha}-(3\cdot10^6)^{1-\alpha}\bigr].$$
For $\alpha=2.5$: \$5.38 million. For $\alpha=1.5$: \$8.45 million, **1.6 times more**: with a somewhat heavier tail, the price of the same layer goes up by more than half, hence the importance of $\alpha$.


### Solution 6.9

The formula is
$$\lambda_u\frac{\beta}{1-\xi}\Bigl[\Bigl(1+\xi\,\frac{a-u}{\beta}\Bigr)^{1-1/\xi}-\Bigl(1+\xi\,\frac{a+L-u}{\beta}\Bigr)^{1-1/\xi}\Bigr],$$
with $a=10^6$ and $L=10^6$.

```python
u, beta, lam_u = 5e5, 4e5, 12
for xi in [0.3, 0.5]:
    formula = T.gpd_price(1e6, 1e6, u, xi, beta, lam_u)
    numerical = integrate.quad(lambda t: lam_u * (1 + xi * (t - u) / beta) ** (-1 / xi), 1e6, 2e6)[0]
    print(f"xi = {xi}: formula ${formula/1e6:.4f}M  integration ${numerical/1e6:.4f}M")
```
<!--output-->
```text
xi = 0.3: formula $2.0805M  integration $2.0805M
xi = 0.5: formula $2.5686M  integration $2.5686M
```

The two calculations agree (\$2.080 million for $\xi=0.3$); when we go to $\xi=0.5$, the price becomes \$2.569 million, **23% more** for a change of 0.2 in the tail index.


### Solution 6.10

```python
rng = np.random.default_rng(2026)
a, L, B_out, truth = 2e6, 2e6, 200, T.true_price(2e6, 2e6)
inside = 0
for _ in range(B_out):
    per_year = np.array([T.layer(T.draw_true_claims(rng, rng.poisson(160 * 1.03 ** i)), a, L).sum() * 1.03 ** (14 - i) * 1.03 for i in range(15)])
    boot = per_year[rng.integers(0, 15, (300, 15))].mean(axis=1)
    inside += np.percentile(boot, 2.5) <= truth <= np.percentile(boot, 97.5)
print(f"empirical coverage: {inside / B_out:.1%}")
```
<!--output-->
```text
empirical coverage: 91.0%
```

The coverage is 91%, **below the 95% announced**: with fifteen observations of a heavy-tailed variable, the bootstrap by years underestimates the uncertainty (a resample cannot invent a year worse than those observed). A bootstrap interval is a **minimum** of uncertainty.


### Solution 6.11

Under a quota share, $K$ is proportional to the share kept: a quota share $\alpha$ saves $\alpha K_0$. The excess of loss "\$1M xs \$1M" saves \$2.96 million, hence $\alpha^\star=21.2\%$. The cost of the quota share is $\alpha(0.75\,P-E[S])$ with $P=E[S]/0.7$, that is, \$0.44 million, against \$0.88 million for the excess of loss. The commission that would make the quota share cost as much as the excess of loss is 20.0% (instead of 25%): **the quota share is cheaper only because the commission pays back the expenses**.


### Solution 6.12

We scan the retention of a stop-loss with a limit of \$10 million and keep the highest one for which ruin stays below 1%.

```python
res = []
for a in np.arange(34, 42, 0.5):
    rec = T.layer(gross, a * 1e6, 10e6)
    b = assess(rec, 1.4 * rec.mean()); res.append((a, b["cost"], b["ruin"]))
ok = [r for r in res if r[2] < 0.01]
print("retention $%.1fM | cost $%.3fM | ruin %.2f%%" % (ok[-1][0], ok[-1][1] / 1e6, 100 * ok[-1][2]) if ok else "no retention is enough")
```
<!--output-->
```text
retention $38.5M | cost $0.032M | ruin 0.02%
```

The highest retention is \$38.5 million, for a cost of \$0.032 million a year and a ruin probability of 0.02%. Above it, some of the years in which the capital of \$8 million is used up (gross loss above \$38.9 million) are no longer covered: **the retention must stay below the point where the capital is exhausted**.



---

# Chapter 7: ➕ Asset-Liability Management and Portfolio Theory — exercises and applications

> 🧭 This workbook chapter goes with chapter 7 of the book (asset-liability management, portfolio theory, surplus). Like the chapter, it is **optional**. The **applications** go back over the book's calculations in code, in small steps; the **exercises** (⭐ direct, ⭐⭐ needs some thought, ⭐⭐⭐ a proof or a small study) end with **solutions**: try first, look afterward.

> ⚠️ **Simulated data, toy model.** The yield curves and the market returns are simulated and **independent**; the liability is a fixed schedule without lapses or options. Nothing here is investment advice.

## Setup

The whole chapter rests on a module written by hand, `build/tools_ch07.py` (life table, cash flows of a life liability, present value, duration, efficient frontier, surplus scenarios). The applications **depend on it only to load the data** and for the long parts; the basic calculations are rewritten here.

```python
import sys
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.optimize import minimize

sys.path.insert(0, "build")
import tools_ch07 as T

pd.set_option("display.width", 200)
b = T.BalanceSheet(surplus=0.10)   # toy balance sheet: liability of a life portfolio, asset = 110% of the liability
c, rets, regimes, lp, mo = T.load()
print(f"liability: ${b.L0/1e6:.1f}M; asset: ${b.A0/1e6:.1f}M; {b.n_contracts} contracts")
```
<!--output-->
```text
liability: $460.2M; asset: $506.2M; 16908 contracts
```


## Applications

### Application 7.1 — Price, duration, and convexity of a bond

*Section 7.1.2 of the book.* **Goal**: write the price, the duration and the convexity yourself, check them by finite differences and measure the error of the approximations.

**Step 1: price and duration by hand.** A 10-year bond, coupon 5%, face value 100, rate 3% (annual compounding).

```python
def price(flows, y):
    t = np.arange(1, len(flows) + 1)
    return float((flows / (1 + y) ** t).sum())

def duration_mac(flows, y):
    t = np.arange(1, len(flows) + 1)
    pv = flows / (1 + y) ** t
    return float((t * pv).sum() / pv.sum())

flows = np.r_[np.full(9, 5.0), 105.0]
P0 = price(flows, 0.03)
print(round(P0, 3), round(duration_mac(flows, 0.03), 3), round(duration_mac(flows, 0.03) / 1.03, 3))
```
<!--output-->
```text
117.06 8.272 8.031
```

**Step 2: check by finite differences.** The modified duration is $-\frac1P\frac{dP}{dy}$, the convexity $\frac1P\frac{d^2P}{dy^2}$.

```python
h = 1e-4
Pm, Pp = price(flows, 0.03 - h), price(flows, 0.03 + h)
dmod_num = -(Pp - Pm) / (2 * h) / P0
conv_num = (Pp - 2 * P0 + Pm) / h**2 / P0
print(round(dmod_num, 4), round(conv_num, 3))
```
<!--output-->
```text
8.0308 80.023
```

**Step 3: error of the approximations.** We compare the exact price after a shock $\Delta y$ with the approximations "duration alone" and "duration + convexity".

```python
dm, cv = duration_mac(flows, 0.03) / 1.03, conv_num
rows = []
for dy in (-0.03, -0.01, -0.005, 0.005, 0.01, 0.03):
    exact = price(flows, 0.03 + dy) / P0 - 1
    rows.append([100 * dy, 100 * exact, 100 * (-dm * dy), 100 * (-dm * dy + 0.5 * cv * dy**2)])
print(pd.DataFrame(rows, columns=["shock (pt)", "exact (%)", "duration (%)", "with convexity (%)"]).round(3).to_string(index=False))
```
<!--output-->
```text
 shock (pt)  exact (%)  duration (%)  with convexity (%)
       -3.0     28.139        24.092              27.693
       -1.0      8.446         8.031               8.431
       -0.5      4.117         4.015               4.115
        0.5     -3.917        -4.015              -3.915
        1.0     -7.645        -8.031              -7.631
        3.0    -20.861       -24.092             -20.491
```

**What we see.** For ±0.5 points, duration alone is almost exact; at 3 points it is off by several percentage points, and convexity corrects most of the error. The error of duration alone is **always in the same direction** (it underestimates the price): this is the sign of positive convexity.


Here $P=117.06$, $D_{\text{mod}}=8.03$ and $C=80.0$; at +3 points, the gap between the exact price and the approximation by duration alone is 3.23 percentage points, brought down to −0.37 with convexity.

**Going further.** Redo the calculation for a 10-year zero-coupon bond ($D_{\text{mod}}=10/1.03$): its convexity is larger than that of the coupon bond of the same maturity. Why?

### Application 7.2 — Building the liability of a life insurance portfolio

*Section 7.1.3 of the book.* **Goal**: go from the life table to the duration of the liability, and measure how sensitive the result is to the assumptions.

**Step 1: the life table.** Total deaths over 2015–2019 divided by the exposures, by sex and age, then $q=1-e^{-m}$.

```python
d = mo[mo["year"].between(2015, 2019)].groupby(["sex", "age"])[["deaths", "exposure"]].sum()
q = {s: 1 - np.exp(-(d.loc[s, "deaths"] / d.loc[s, "exposure"]).clip(upper=0.9)) for s in ("F", "M")}
tab = pd.DataFrame(q)
print(tab.loc[[0, 30, 50, 70, 90]].round(5))
```
<!--output-->
```text
           F        M
age                  
0    0.00337  0.00439
30   0.00080  0.00105
50   0.00497  0.00610
70   0.03620  0.04804
90   0.25820  0.32794
```

**Step 2: the ratio of actual to expected deaths of the portfolio.** We apply the table to each contract (age reached in 2017) and compare with the number of observed deaths.

```python
age_mid = np.clip(lp["issue_age"] + (2017 - lp["issue_year"]).clip(lower=0), 0, 99)
expected = np.array([tab.loc[a, s] for a, s in zip(age_mid, lp["sex"])]) * lp["exposure_2015_2019"]
ae = lp["deaths"].sum() / expected.sum()
print(lp["deaths"].sum(), "observed deaths;", round(expected.sum(), 1), "expected; A/E =", round(ae, 3))
```
<!--output-->
```text
832 observed deaths; 1061.9 expected; A/E = 0.783
```

**Step 3: cash flows, present value, and duration.** `T.liability_flows` builds the schedule of the contracts in force on January 1, 2020 (no death in 2015–2019, not expired).

```python
flows, n = T.liability_flows(lp, tab, ae)
y = T.annual_rates(b.c0)
print(f"{n} contracts; total cash flow ${flows.sum() / 1e6:.1f}M; PV ${T.present_value(flows, y) / 1e6:.1f}M")
print("Macaulay duration", round(T.macaulay_duration(flows, y), 2), "; modified", round(T.modified_duration(flows, y), 2))
```
<!--output-->
```text
16908 contracts; total cash flow $716.4M; PV $460.2M
Macaulay duration 16.57 ; modified 16.18
```

**Step 4: sensitivity to the assumptions.** We vary the A/E ratio (lower or higher mortality) and add **lapses** (each year, 3% of the contracts still in force disappear).

```python
def liability(ratio, lapse=0.0):
    f, _ = T.liability_flows(lp, tab, ratio)
    f = f * (1 - lapse) ** np.arange(len(f))            # survival of the contract to lapses
    return f, T.present_value(f, y), T.modified_duration(f, y)
rows = {f"A/E = {r:.2f}, lapses {100*k:.0f}%": (liability(r, k)[1] / 1e6, liability(r, k)[2]) for r, k in ((ae, 0), (0.6, 0), (1.0, 0), (ae, 0.03))}
print(pd.DataFrame(rows, index=["PV ($M)", "modified duration"]).T.round(2).to_string())
```
<!--output-->
```text
                       PV ($M)  modified duration
A/E = 0.78, lapses 0%   460.23              16.18
A/E = 0.60, lapses 0%   412.18              17.51
A/E = 1.00, lapses 0%   507.14              14.96
A/E = 0.78, lapses 3%   303.70              12.58
```

**What we see.** Higher mortality brings deaths forward: the present value goes up and the duration goes down. Lapses remove the distant cash flows: the duration falls a lot. A duration calculated on a liability without lapses therefore **overstates** the sensitivity to rates.


Here, A/E = 0.783 and $D_{\text{mod}}=16.2$; it is 17.5 with A/E = 0.6, 15.0 with A/E = 1, and 12.6 with lapses of 3% a year.

### Application 7.3 — Matching the asset to the liability

*Section 7.1.4 of the book.* **Goal**: calculate the dollar duration gap, build a matched portfolio of zero-coupon bonds, and test Redington's conditions by full revaluation.

**Step 1: revaluation functions.** We revalue the liability and a portfolio of zero-coupon bonds (weights by maturity, initial value $A_0$) after a parallel shift.

```python
y0 = b.y0
def asset_value(w, ys):
    return sum(b.A0 * wk * (1 + ys[m - 1]) ** (-m) / (1 + y0[m - 1]) ** (-m) for m, wk in w.items())
def dS(w, dy):
    ys = y0 + dy
    return (asset_value(w, ys) - b.A0 - (T.present_value(b.flows, ys) - b.L0)) / 1e6
D_L = T.modified_duration(b.flows, y0)
D_target = D_L * b.L0 / b.A0
print("D_L =", round(D_L, 2), "; target duration of the asset =", round(D_target, 2))
```
<!--output-->
```text
D_L = 16.18 ; target duration of the asset = 14.71
```

**Step 2: two zero-coupon bonds, at 10 and 20 years.** We look for the weights $(1-w,w)$ that give the target duration.

```python
d10, d20 = 10 / (1 + y0[9]), 20 / (1 + y0[19])
w20 = (D_target - d10) / (d20 - d10)
w_match = {10: 1 - w20, 20: w20}
print({k: round(float(v), 3) for k, v in w_match.items()})
print(pd.Series({f"{100*dy:+.0f} pt": round(dS(w_match, dy), 1) for dy in (-0.03, -0.01, 0.01, 0.03)}).to_string())
```
<!--output-->
```text
{10: 0.493, 20: 0.507}
-3 pt   -48.3
-1 pt    -3.6
+1 pt    -2.5
+3 pt   -15.6
```

**Step 3: which pair of maturities protects best?** For each pair $(m_1,m_2)$, we match the target duration, then measure the **worst change in the surplus** over parallel shocks between −3 and +3 points.

```python
shocks = np.linspace(-0.03, 0.03, 13)
res = []
for m1 in (2, 3, 5, 7, 10):
    for m2 in (15, 20, 25, 30, 40):
        d1, d2 = m1 / (1 + y0[m1 - 1]), m2 / (1 + y0[m2 - 1])
        w2 = (D_target - d1) / (d2 - d1)
        if 0 <= w2 <= 1:
            w = {m1: 1 - w2, m2: w2}
            res.append((m1, m2, min(dS(w, dy) for dy in shocks)))
res = sorted(res, key=lambda r: -r[2])
print(pd.DataFrame(res[:5], columns=["m1", "m2", "worst change in the surplus ($M)"]).round(2).to_string(index=False))
print(pd.DataFrame(res[-3:], columns=["m1", "m2", "worst change in the surplus ($M)"]).round(2).to_string(index=False))
```
<!--output-->
```text
 m1  m2  worst change in the surplus ($M)
  2  30                               0.0
  2  40                               0.0
  3  40                               0.0
  5  40                               0.0
  7  40                               0.0
 m1  m2  worst change in the surplus ($M)
  5  20                            -40.47
  7  20                            -43.52
 10  20                            -48.31
```

**What we see.** The best pairs are the most **distant** ones (a barbell with a very short and a very long end): this is Redington's convexity condition (the dollar convexity of the asset must exceed that of the liability). Pairs close to the liability (10 and 20 years, for example, the pair of step 2) leave a loss of tens of millions of dollars for a 3 point shock.


Here, the pair (2, 30) years comes first, tied with the four other pairs displayed: their worst change, \$0.00M, is that of the zero shock, so the surplus does not fall under any of the shocks we tried. The least good pair is (10, 20) years, at −\$48.3M.

### Application 7.4 — Curve shocks and key rate durations

*Sections 7.1.5 and 7.1.7 of the book.* **Goal**: read the exposure of the liability node by node and test it on shocks that are not parallel, then on the worst movements of the history.

**Step 1: key rate durations.** We move one node of the nine-point curve by 1 basis point and measure the change in the value of the liability.

```python
nodes = [0.25, 1, 2, 3, 5, 7, 10, 20, 30]
kr = {}
for k, m in enumerate(nodes):
    cc = b.c0.copy(); cc[k] += 0.0001
    kr[m] = (T.present_value(b.flows, T.annual_rates(cc)) - b.L0) / 1e3
print("change in the liability for +1 bp ($ thousand)")
print(pd.Series(kr).round(0).to_string())
```
<!--output-->
```text
change in the liability for +1 bp ($ thousand)
0.25       0.0
1.00      -2.0
2.00      -4.0
3.00      -9.0
5.00     -19.0
7.00     -32.0
10.00   -111.0
20.00   -196.0
30.00   -373.0
```

**Step 2: three shocks.** Parallel (+1 pt), steepening (short rates −0.5 pt, long rates +1 pt) and flattening. We measure the change in the surplus of the matched portfolio of application 7.3.

```python
def dS_curve(w, ys):
    return (asset_value(w, ys) - b.A0 - (T.present_value(b.flows, ys) - b.L0)) / 1e6
for name, ys in (("parallel +1", y0 + 0.01), ("steepening", T.slope_shock(y0, -0.005, 0.01)),
                 ("flattening", T.slope_shock(y0, 0.01, -0.005))):
    print(f"{name:12s} change in the surplus = {dS_curve(w_match, ys):6.1f} ($M)")
```
<!--output-->
```text
parallel +1  change in the surplus =   -2.5 ($M)
steepening   change in the surplus =   -7.2 ($M)
flattening   change in the surplus =    4.2 ($M)
```

**Step 3: the worst movements of the history.** From `yield_curve.csv`, we calculate the changes in the curve over rolling 12-month periods, then revalue the balance sheet with the change that is **worst** for the surplus.

```python
C = b.curve
var12 = C[12:] - C[:-12]
losses = []
for v in var12:
    ys = T.annual_rates(np.maximum(b.c0 + v, 0.0))
    losses.append(dS_curve(w_match, ys))
i = int(np.argmin(losses))
print("worst 12-month change:", round(losses[i], 1), "($M); change in the 5-year rate:", round(100 * var12[i][4], 2), "pt")
```
<!--output-->
```text
worst 12-month change: -11.2 ($M); change in the 5-year rate: -1.28 pt
```

**What we see.** The steepening costs about three times more than the parallel shock: the asset (10 and 20 years) loses as much in both cases, but the liability falls less, because its near cash flows **gain** value when short rates fall. The worst 12-month movement is a **fall** in rates: the risk identified in 7.1.7.


Here, the 30-year node carries \$373,000 per basis point against \$111,000 for the 10-year node; the steepening costs \$7.2M against \$2.5M for the parallel shock; the worst 12-month movement costs \$11.2M (5-year rate: −1.28 points).

### Application 7.5 — The efficient frontier with five assets

*Sections 7.2.1 to 7.2.3 of the book.* **Goal**: estimate $\mu$ and $\Sigma$, draw the frontier, compare the minimum-variance and tangency portfolios, with and without short sales.

**Step 1: annualized parameters.**

```python
ASSETS = list(rets.columns)
mu, S = T.annual_stats(rets)
sd = np.sqrt(np.diag(S))
print(pd.DataFrame({"return (%)": 100 * mu, "volatility (%)": 100 * sd}, index=ASSETS).round(1).to_string())
```
<!--output-->
```text
             return (%)  volatility (%)
equities_A          5.6            18.7
equities_B          4.3            22.8
bonds               4.0             4.4
real_estate         5.7            13.2
commodities        -2.9            22.0
```

**Step 2: minimum variance, closed formula and optimization.** With no sign constraint, $w=\Sigma^{-1}\mathbf 1/(\mathbf 1^\top\Sigma^{-1}\mathbf 1)$. With the constraint that weights cannot be negative, we use the optimizer.

```python
ones = np.ones(5)
w_free = np.linalg.solve(S, ones); w_free /= w_free.sum()
w_pos = T.min_variance(S)
print(pd.DataFrame({"unconstrained": w_free, "no short sales": w_pos}, index=ASSETS).round(3).to_string())
print("volatility:", round(100 * T.portfolio_vol(w_free, S), 3), "%", round(100 * T.portfolio_vol(w_pos, S), 3), "%")
```
<!--output-->
```text
             unconstrained  no short sales
equities_A           0.019           0.019
equities_B           0.012           0.012
bonds                0.888           0.888
real_estate          0.062           0.062
commodities          0.019           0.019
volatility: 4.09 % 4.09 %
```

**Step 3: the frontier.** For 30 target returns, we look for the minimum-variance weights (no short sales); we draw the frontier with the assets.

```python
targets = np.linspace(w_pos @ mu, mu.max(), 30)
W = T.frontier(mu, S, targets)
vols = np.sqrt(np.einsum("ij,jk,ik->i", W, S, W))
fig, ax = plt.subplots(figsize=(6, 3.6))
ax.plot(100 * vols, 100 * targets); ax.scatter(100 * sd, 100 * mu, color="black")
for i, a in enumerate(ASSETS): ax.annotate(a, (100 * sd[i], 100 * mu[i]), fontsize=7)
ax.set_xlabel("standard deviation (%)"); ax.set_ylabel("return (%)")
plt.close(fig)                     # in a notebook: plt.show()
print("points on the frontier:", len(W), "; min. vol.", round(100 * vols[0], 2), "%; max. vol.", round(100 * vols[-1], 2), "%")
```
<!--output-->
```text
points on the frontier: 30 ; min. vol. 4.09 %; max. vol. 13.2 %
```

**Step 4: the tangency portfolio.** Highest Sharpe ratio for a risk-free rate of 1.5%, with and without short sales.

```python
w_t = T.tangency(mu, S, 0.015)
w_t_free = np.linalg.solve(S, mu - 0.015); w_t_free /= w_t_free.sum()
print(pd.DataFrame({"no short sales": w_t, "unconstrained": w_t_free}, index=ASSETS).round(3).to_string())
sh = lambda w: (w @ mu - 0.015) / T.portfolio_vol(w, S)
print("Sharpe:", round(sh(w_t), 3), "(no short sales),", round(sh(w_t_free), 3), "(unconstrained)")
```
<!--output-->
```text
             no short sales  unconstrained
equities_A            0.038          0.069
equities_B            0.000         -0.001
bonds                 0.840          0.880
real_estate           0.122          0.151
commodities           0.000         -0.099
Sharpe: 0.666 (no short sales), 0.734 (unconstrained)
```

**What we see.** With no sign constraint, the optimizer sells short the assets whose estimated return is low and uses leverage on those it finds attractive; the Sharpe ratio goes up, **on the history**, at the price of short positions (here in commodities) that many managers are not allowed to take. Forbidding short sales is a form of **regularization**.


Here, the minimum variance is **the same** with or without the sign constraint (4.09% volatility), because all the weights of the closed formula are positive (1% to 89%). The unconstrained tangency portfolio has a Sharpe ratio of 0.73 against 0.67 without short sales, but its weights range from −10% to 88%.

### Application 7.6 — Risk contributions and risk parity

*Section 7.2.4 of the book.* **Goal**: calculate the Euler contributions, check that they add up, and find the risk parity portfolio with a simple algorithm.

**Step 1: contributions of an equally weighted portfolio.**

```python
we = np.full(5, 0.2)
def rc(w): return w * (S @ w) / np.sqrt(w @ S @ w)
r = rc(we)
print(pd.DataFrame({"contribution": r, "share (%)": 100 * r / r.sum()}, index=ASSETS).round(4).to_string())
print("sum =", round(r.sum(), 6), "; volatility =", round(T.portfolio_vol(we, S), 6))
```
<!--output-->
```text
             contribution  share (%)
equities_A         0.0305    26.1926
equities_B         0.0381    32.7021
bonds              0.0002     0.1310
real_estate        0.0186    15.9192
commodities        0.0292    25.0551
sum = 0.116558 ; volatility = 0.116558
```

**Step 2: risk parity by iterations.** We bring each contribution closer to the target $\sigma/n$ by multiplying the weights by $(\text{target}/\text{contribution})^{0.5}$, then normalize again.

```python
w = np.full(5, 0.2)
for it in range(2000):
    r = rc(w)
    if np.abs(r / r.sum() - 0.2).max() < 1e-8:          # contributions equal to within 1e-8: stop
        break
    w = w * (r.mean() / r) ** 0.5
    w /= w.sum()
print("iterations:", it, "; weights:", w.round(3))
print("contributions (%):", (100 * rc(w) / rc(w).sum()).round(2))
```
<!--output-->
```text
iterations: 18 ; weights: [0.087 0.073 0.623 0.128 0.089]
contributions (%): [20. 20. 20. 20. 20.]
```

**Step 3: comparison.** Return, volatility and Sharpe ratio of the three portfolios (equal weights, minimum variance, risk parity).

```python
w_min = T.min_variance(S)
tab = {name: [100 * (v @ mu), 100 * T.portfolio_vol(v, S), (v @ mu - 0.015) / T.portfolio_vol(v, S)] for name, v in
       (("equal", we), ("min. variance", w_min), ("parity", w))}
print(pd.DataFrame(tab, index=["return (%)", "volatility (%)", "Sharpe"]).T.round(2).to_string())
```
<!--output-->
```text
               return (%)  volatility (%)  Sharpe
equal                3.36           11.66    0.16
min. variance        4.03            4.09    0.62
parity               3.78            5.78    0.40
```

**What we see.** The risk parity portfolio is a compromise: more risk than minimum variance, far less than equal weights, and it uses no estimate of returns (only $\Sigma$): this is its main appeal.


Here, parity asks for 62% in bonds, for a volatility of 5.8%, reached in 18 iterations; in the equally weighted portfolio, bonds produce 0.1% of the risk.

### Application 7.7 — Estimation, instability, and shrinkage

*Section 7.2.6 of the book.* **Goal**: measure the uncertainty of the optimal weights by resampling, then the effect of shrinkage as the number of assets changes.

**Step 1: resampling by one-year blocks.** We draw 15 blocks of 250 days (with replacement), recalculate the tangency portfolio, and repeat 100 times.

```python
rng = np.random.default_rng(0)
blocks = [rets.iloc[s:s + 250] for s in range(0, len(rets) - 250, 250)]
W = []
for _ in range(100):
    sample = pd.concat([blocks[i] for i in rng.integers(0, len(blocks), len(blocks))])
    m_, S_ = T.annual_stats(sample)
    W.append(T.tangency(m_, S_, 0.015))
W = np.array(W)
print(pd.DataFrame({"mean": W.mean(axis=0), "std. dev.": W.std(axis=0), "min": W.min(axis=0), "max": W.max(axis=0)}, index=ASSETS).round(2).to_string())
```
<!--output-->
```text
             mean  std. dev.   min   max
equities_A   0.05       0.06  0.00  0.21
equities_B   0.02       0.03  0.00  0.12
bonds        0.81       0.12  0.36  1.00
real_estate  0.12       0.13  0.00  0.64
commodities  0.00       0.01  0.00  0.07
```

**Step 2: the same thing for minimum variance.**

```python
Wm = np.array([T.min_variance(T.annual_stats(pd.concat([blocks[i] for i in rng.integers(0, len(blocks), len(blocks))]))[1]) for _ in range(100)])
print("standard deviation of the weights (min. variance):", Wm.std(axis=0).round(3))
```
<!--output-->
```text
standard deviation of the weights (min. variance): [0.011 0.007 0.015 0.01  0.006]
```

**Step 3: shrinkage and the number of assets.** True volatility of the unconstrained minimum-variance portfolio, built on 120 observations, for $n$ simulated assets (factor model): sample covariance, shrunk covariance (Ledoit–Wolf), equal weights, and optimum.

```python
rows = {}
for n in (10, 30, 60, 100):
    rows[n] = 100 * T.shrinkage_experiment(n=n, T=120, reps=40, seed=1)
print(pd.DataFrame(rows, index=["sample", "Ledoit–Wolf", "equal weights", "optimum"]).T.round(2).to_string())
```
<!--output-->
```text
     sample  Ledoit–Wolf  equal weights  optimum
10     1.98         1.98           5.39     1.91
30     1.35         1.30           9.92     1.18
60     1.03         0.90          10.28     0.73
100    1.60         0.80          11.25     0.64
```

**What we see.** The weights of the tangency portfolio vary enormously from one resample to the next; those of minimum variance much less. When $n$ grows with $T=120$ fixed, the sample covariance gets worse (once $n$ reaches $T$, it is no longer even invertible) and shrinkage becomes very useful.


Here, the standard deviation of the weight of bonds is 0.12 for the tangency portfolio and 0.01 for minimum variance. At $n=10$, the sample covariance and the shrunk covariance are close (1.98% and 1.98%); at $n=100$, the gap is clear (1.60% against 0.80%).

### Application 7.8 — Surplus, VaR, and a ten-year simulation

*Section 7.3 of the book.* **Goal**: measure the risk of the surplus for several allocations, optimize under a risk budget, simulate the funding ratio, then test the effect of a correlation between rates and equities.

**Step 1: one-year scenarios.** Curve and markets drawn from the history; dollar gain of six instruments and change in the liability.

```python
dY, ann = T.annual_draws(b, 5000, 21)
X, dliab = T.instrument_pnl(b, dY, ann)
S0 = b.A0 - b.L0
w_match_v = T.weight_vector(w_match)
w_market = T.weight_vector({5: 0.40, "eq": 0.45, "re": 0.15})
print("amounts in $ million")
for name, w in (("matched", w_match_v), ("market", w_market)):
    dSs = X @ w - dliab
    v, e = T.var_es(dSs)
    print(f"{name:8s} sd {dSs.std()/1e6:6.1f}  VaR 99.5% {v/1e6:6.1f}  ES 99% {e/1e6:6.1f}  S0/VaR {S0/v:5.2f}")
```
<!--output-->
```text
amounts in $ million
matched  sd    2.0  VaR 99.5%    5.1  ES 99%    5.9  S0/VaR  8.94
market   sd   58.2  VaR 99.5%  134.1  ES 99%  138.6  S0/VaR  0.34
```

**Step 2: optimal allocation under a risk budget.** We look for the allocation with the largest expected gain among those whose surplus has a standard deviation of at most \$15M.

```python
w_opt = T.surplus_frontier(X, dliab, [15e6])[0]
d_opt = X @ w_opt - dliab
print({k: round(float(v), 2) for k, v in zip(T.INSTR_NAMES, w_opt)})
print(f"expected gain ${d_opt.mean() / 1e6:.1f}M; sd ${d_opt.std() / 1e6:.1f}M; VaR ${T.var_es(d_opt)[0] / 1e6:.1f}M")
```
<!--output-->
```text
{'5-year zero': 0.29, '10-year zero': 0.0, '20-year zero': 0.0, '30-year zero': 0.55, 'equities': 0.07, 'real estate': 0.09}
expected gain $5.0M; sd $15.0M; VaR $28.4M
```

**Step 3: funding ratio over ten years.** 1,000 paths, three allocations.

```python
w_market_d = {5: 0.40, "eq": 0.45, "re": 0.15}
w_opt_d = {k: v for k, v in zip(T.INSTR, w_opt) if v > 1e-6}
rows = {}
for name, w in (("market", w_market_d), ("matched", w_match), ("optimized", w_opt_d)):
    FR = T.simulate_alm(b, w, N=1000, years=10, seed=3)
    rows[name] = [np.median(FR[:, 10]), 100 * (FR.min(axis=1) < 1).mean()]
print(pd.DataFrame(rows, index=["median A/L at 10 years", "P(A/L < 1 ever) %"]).T.round(2).to_string())
```
<!--output-->
```text
           median A/L at 10 years  P(A/L < 1 ever) %
market                       1.43               46.0
matched                      1.14                0.2
optimized                    1.26                6.0
```

**Step 4: what if rates and equities were correlated?** The draws are independent. We impose a correlation $\rho$ between the change in the **level** of the curve (10-year rate) and the returns of equities and real estate, by reordering their scenarios (Gaussian copula), then recalculate the VaR of the "market" allocation.

```python
from scipy.stats import norm, rankdata
def with_correlation(rho, seed=0):
    rng = np.random.default_rng(seed)
    u = norm.ppf(rankdata(dY[:, 6]) / (len(dY) + 1))                 # ranks of the changes in the 10-year rate, on a normal scale
    z = rho * u + np.sqrt(1 - rho**2) * rng.normal(size=len(dY))
    target = np.argsort(np.argsort(z))                               # target rank of the equity returns
    ann2 = ann.copy()
    ann2[:, :2] = np.sort(ann[:, :2], axis=0)[target]
    ann2[:, 3] = np.sort(ann[:, 3])[target]
    return T.instrument_pnl(b, dY, ann2)
for rho in (-0.5, 0.0, 0.5):
    X2, dl2 = with_correlation(rho)
    print(f"correlation {rho:+.1f}: 99.5% VaR of the market portfolio = {T.var_es(X2 @ w_market - dl2)[0] / 1e6:6.1f} ($M)")
```
<!--output-->
```text
correlation -0.5: 99.5% VaR of the market portfolio =  110.0 ($M)
correlation +0.0: 99.5% VaR of the market portfolio =  144.8 ($M)
correlation +0.5: 99.5% VaR of the market portfolio =  166.5 ($M)
```

**What we see.** The "matched" allocation has a tiny surplus risk, the "market" allocation a risk far above the initial surplus. In step 4, the correlation between rates and equities changes the VaR: when it is **positive**, falls in rates (which inflate the liability) coincide with falls in equities, which piles the bad news on the liability on top of the bad news on the asset; when it is negative, they offset each other. The independence assumption of the book is therefore not neutral. (At $\rho=0$, we do not get back exactly the VaR of step 1: the reordering puts equities and real estate in the same order, and so removes the diversification between them.)


Here, the initial surplus is \$46M; the VaR of the matched allocation is \$5.1M, that of the market allocation \$134M. The allocation optimized at \$15M of risk has an expected gain of \$5.0M and a VaR of \$28M. With a correlation of −0.5, the "market" VaR is \$110M; with +0.5, it is \$167M.

## Exercises

### Exercise 7.1 ⭐ — Price and duration by hand (section 7.1.2 of the book)

A two-year bond with a face value of \$100 pays a coupon of \$5 a year. The rate is 4%. Calculate by hand its price, its Macaulay duration and its modified duration.

### Exercise 7.2 ⭐ — Change in the price: duration and convexity (section 7.1.2)

For the bond of exercise 7.1, calculate the convexity, then the relative change in the price for a 1 point rise in the rate: with duration alone, with duration and convexity, and exactly.

### Exercise 7.3 ⭐⭐ — Remarkable durations (sections 7.1.2 and 7.1.3)

(a) Show that the Macaulay duration of a zero-coupon bond of maturity $m$ is $m$. (b) Show that that of a perpetuity with annual coupon $c$, at the rate $y$, is $(1+y)/y$. (c) What is it at 2%? What do you conclude for a liability with a very long duration?

### Exercise 7.4 ⭐⭐ — The dollar duration gap (section 7.1.4)

An insurer has an asset of \$110M and a liability of \$100M, with a modified duration of 8 years. (a) What modified duration must the asset have for the surplus to be insensitive to a parallel shift in rates? (b) If the durations are made equal (8 and 8), by how much does the surplus change for a 1 point rise? For a 1 point fall?

### Exercise 7.5 ⭐⭐ — Redington's conditions in numbers (section 7.1.4)

The liability is a single payment of \$1,000 in 5 years; the curve is flat at 5%. We cover it with zero-coupon bonds of maturities 3 and 7 years. (a) What values should be invested in each to match the present value **and** the duration? (b) Check the convexity condition. (c) Calculate the change in the surplus after a shift in the rate of +2 points and of −2 points. Interpret.

### Exercise 7.6 ⭐ — Return and risk of a portfolio (section 7.2.1)

Two assets: $\mu=(8\%,4\%)$, $\sigma=(25\%,8\%)$, correlation 0.3. For the 40%/60% portfolio, calculate the expected return and the standard deviation. What would the standard deviation be with a correlation of 1?

### Exercise 7.7 ⭐⭐ — Minimum variance with two assets (section 7.2.2)

With the numbers of exercise 7.6: (a) calculate the minimum-variance weight of the risky asset with the book's formula. (b) From what correlation does this weight become negative? (c) For $\rho=0.5$, what is the minimum-variance portfolio with and without short sales, and what are the volatilities?

### Exercise 7.8 ⭐⭐ — Risk contributions by hand (section 7.2.4)

Three assets with volatilities 10%, 20%, and 30%, and correlations $\rho_{12}=0.5$, $\rho_{13}=0.2$, $\rho_{23}=0.1$, are held at 50%, 30%, and 20%. Calculate the volatility of the portfolio and the contribution of each asset; check that the contributions add up to the volatility.

### Exercise 7.9 ⭐⭐⭐ — The tangency portfolio (section 7.2.3)

(a) Show, by maximizing the Sharpe ratio, that the tangency portfolio with no sign constraint is proportional to $\Sigma^{-1}(\mu-r_f\mathbf 1)$. (b) Check it numerically on the five assets (risk-free rate of 1.5%) by comparing with the result of the optimizer with `long_only=False`.

### Exercise 7.10 ⭐⭐ — How many years to tell two assets apart? (section 7.2.6)

Two assets have the same volatility of 15% and a correlation of 0.5. Their expected returns differ by 3 points. How many years of observation are needed for this difference to exceed two standard errors? Compare with the length of the chapter's history, and check by simulation the probability of estimating the right sign with 16 years.

### Exercise 7.11 ⭐⭐⭐ — Precision of a 99.5% VaR (section 7.3.3)

For the "Mixed" allocation (80% matched, 14% equities, 6% real estate), estimate the 99.5% VaR of the surplus with $N=500$, 2,000, and 8,000 scenarios, repeating each estimate with 8 seeds. Calculate the standard deviation of the estimates and comment on how it decreases with $N$.

### Exercise 7.12 ⭐⭐ — A bank's repricing schedule (sections 7.1.5 and 7.1.6)

Take again the book's schedule (assets of \$200M, \$150M, \$400M, and \$250M; liabilities of \$430M, \$250M, \$170M, and \$100M; shares of the year left 0.875, 0.375, 0, 0). (a) Calculate the change in net interest income for −1 point and +1 point. (b) What additional amount of variable-rate assets (band "under 3 months") cancels the sensitivity to a parallel shift? (c) What is the effect, for this bank, of a steepening (short rates +0.5 points, long rates +1.5 points, the band "3 to 12 months" at +1 point)?

## Solutions

### Solution 7.1

Cash flows: 5 at $t=1$, 105 at $t=2$. Present values: $5/1.04=4.8077$ and $105/1.04^2=97.0784$, so **$P$ = \$101.8861**. Macaulay duration: $(1\times4.8077+2\times97.0784)/101.8861=198.9645/101.8861\approx$ **1.953 years**. Modified duration: $1.953/1.04\approx$ **1.878**.

```python
f = np.array([5.0, 105.0]); t = np.array([1, 2]); pv = f / 1.04 ** t
P = pv.sum(); D = (t * pv).sum() / P
print(round(P, 4), round(D, 4), round(D / 1.04, 4))
```
<!--output-->
```text
101.8861 1.9528 1.8777
```

### Solution 7.2

Convexity:
$$C=\frac{\sum_t t(t+1)\,\mathrm{PV}_t}{(1+y)^2P}=\frac{2\times4.8077+6\times97.0784}{1.0816\times101.8861}\approx5.373 .$$
For $\Delta y=+0.01$:

- **duration alone**: −1.878 × 0.01 = −1.878%;
- **with convexity**: −1.878% + ½ × 5.373 × 0.0001 = −1.851%;
- **exact**: at 5%, the price is $5/1.05+105/1.05^2=100$ dollars, and $100/101.8861-1=$ **−1.851%**.

At two years, convexity is enough to recover the exact result to within a thousandth of a point.

```python
D_mod = D / 1.04
C = (t * (t + 1) * pv).sum() / (1.04 ** 2 * P)
exact = (f / 1.05 ** t).sum() / P - 1
print(round(C, 3), round(-D_mod * 0.01, 5), round(-D_mod * 0.01 + 0.5 * C * 0.01**2, 5), round(exact, 5))
```
<!--output-->
```text
5.373 -0.01878 -0.01851 -0.01851
```

### Solution 7.3

(a) A single cash flow $F$ at date $m$: with $v=1/(1+y)$, $D=m\,Fv^m/(Fv^m)=m$. (b) $P=c\sum_{t\ge1} v^t=c/y$ and $\sum_{t\ge1} t\,v^t=v/(1-v)^2=(1+y)/y^2$. Hence
$$D=\frac{c\,(1+y)/y^2}{c/y}=\frac{1+y}{y}.$$
(c) At 2%: $1.02/0.02=$ **51 years**. A commitment with no fixed term (life annuity, whole life contract) can have a very long duration when rates are low: for the perpetuity, a 1 point fall (from 2% to 1%) **doubles** the value, and a 1 point rise takes away a third of it. This is what makes life insurers so sensitive to interest rate risk.

```python
y = 0.02
t = np.arange(1, 5000)
pv = 1 / (1 + y) ** t
print(round((t * pv).sum() / pv.sum(), 3), round((1 + y) / y, 3))
```
<!--output-->
```text
51.0 51.0
```

### Solution 7.4

(a) $D_A=D_L\times L/A=8\times100/110=$ **7.27 years**. (b) With $D_A=D_L=8$: $\Delta A\approx-8\times110\times0.01=-8.8$ and $\Delta L\approx-8\times100\times0.01=-8.0$ (in millions of dollars), so $\Delta S\approx$ **−\$0.8M** for +1 point, and **+\$0.8M** for −1 point (to first order). Equal durations leave a sensitivity of \$0.8M per point, or 10% of the sensitivity of the liability.

```python
A, L, D = 110.0, 100.0, 8.0
print(round(D * L / A, 3), round(-D * A * 0.01 + D * L * 0.01, 3))
```
<!--output-->
```text
7.273 -0.8
```

### Solution 7.5

(a) Present value of the liability: $1{,}000/1.05^5=783.53$ dollars. Modified duration of the liability: $5/1.05=4.762$. The modified duration of a zero-coupon bond of maturity $m$ is $m/1.05$. With values $x_3$ and $x_7$, we need
$$x_3+x_7=783.53,\qquad \frac{3x_3+7x_7}{1.05}=4.762\times783.53,$$
hence $3x_3+7x_7=3{,}917.6$. With $x_3=783.53-x_7$: $2{,}350.6+4x_7=3{,}917.6$, so $x_7=391.76$ and $x_3=391.76$: **half and half**.

(b) The convexity of a zero-coupon bond of maturity $m$ is $m(m+1)/1.05^2$: 10.884 and 50.794 for 3 and 7 years, an average of 30.839 with equal weights; for the liability, $5\times6/1.05^2=27.211$. The asset is **more convex**: condition (iii) is satisfied.

(c) The asset is worth
$$x_3\left(\frac{1.05}{1.05+\Delta y}\right)^3+x_7\left(\frac{1.05}{1.05+\Delta y}\right)^7$$
and the liability $1{,}000/(1.05+\Delta y)^5$ (see the code). The surplus **increases** in both directions (+\$0.51 for +2 points and +\$0.64 for −2 points, on a liability of \$784): exactly what Redington promises.

```python
y, dy = 0.05, 0.02
L0 = 1000 / (1 + y) ** 5
x3 = x7 = L0 / 2
for d_ in (-dy, dy):
    A1 = x3 * ((1 + y) / (1 + y + d_)) ** 3 + x7 * ((1 + y) / (1 + y + d_)) ** 7
    L1 = 1000 / (1 + y + d_) ** 5
    print(f"Δy = {d_:+.2f}: ΔS = {A1 - L1:+.3f} dollars")
```
<!--output-->
```text
Δy = -0.02: ΔS = +0.638 dollars
Δy = +0.02: ΔS = +0.508 dollars
```


### Solution 7.6

Expected return: 0.4 × 8 + 0.6 × 4 = **5.6%**. Variance:
$$0.4^2\times0.0625+0.6^2\times0.0064+2\times0.4\times0.6\times0.3\times0.25\times0.08=0.01+0.002304+0.00288=0.015184,$$
a standard deviation of **12.32%**. With $\rho=1$: 0.4 × 25 + 0.6 × 8 = **14.8%**: diversification removes 2.5 points of volatility.

```python
w = np.array([0.4, 0.6]); s = np.array([0.25, 0.08])
for rho in (0.3, 1.0):
    Sg = np.array([[s[0]**2, rho * s[0] * s[1]], [rho * s[0] * s[1], s[1]**2]])
    print(rho, round(100 * np.sqrt(w @ Sg @ w), 2))
```
<!--output-->
```text
0.3 12.32
1.0 14.8
```

### Solution 7.7

(a) The formula gives
$$w^\star=\frac{\sigma_2^2-\rho\sigma_1\sigma_2}{\sigma_1^2+\sigma_2^2-2\rho\sigma_1\sigma_2}=\frac{0.0064-0.006}{0.0625+0.0064-0.012}=\frac{0.0004}{0.0569},$$
or about **0.7%**. (b) The numerator is zero for $\rho=\sigma_2/\sigma_1=0.08/0.25=$ **0.32**; beyond that, $w^\star<0$. (c) For $\rho=0.5$: numerator $0.0064-0.01=-0.0036$; denominator $0.0625+0.0064-0.02=0.0489$; $w^\star=$ **−7.4%** (a short sale of the risky asset). With this position, the volatility is 7.83%, against 8% for 100% in the second asset (the solution without short sales). Short selling gains 0.17 points of volatility here.

```python
s1, s2 = 0.25, 0.08
for rho in (0.3, 0.32, 0.5):
    w = (s2**2 - rho * s1 * s2) / (s1**2 + s2**2 - 2 * rho * s1 * s2)
    v = np.sqrt(w**2 * s1**2 + (1 - w)**2 * s2**2 + 2 * w * (1 - w) * rho * s1 * s2)
    print(rho, round(w, 4), round(100 * v, 3))
```
<!--output-->
```text
0.3 0.007 7.998
0.32 0.0 8.0
0.5 -0.0736 7.833
```

### Solution 7.8

Covariances: $\sigma_{12}=0.5\times0.1\times0.2=0.01$; $\sigma_{13}=0.2\times0.1\times0.3=0.006$; $\sigma_{23}=0.1\times0.2\times0.3=0.006$; variances 0.01, 0.04, 0.09. Hence $\Sigma w=(0.0092,\ 0.0182,\ 0.0228)$. Variance:
$$0.5\times0.0092+0.3\times0.0182+0.2\times0.0228=0.01462,$$
a standard deviation of **12.09%**. Contributions $w_i(\Sigma w)_i/\sigma$: 0.0046/0.1209 = **3.80 points**, 0.00546/0.1209 = **4.52 points**, 0.00456/0.1209 = **3.77 points**; they add up to 12.09 points. Shares: 31.5%, 37.3%, 31.2%. The contributions are almost equal although the weights are not (50, 30, 20%): this portfolio is close to risk parity.

```python
sg = np.array([0.1, 0.2, 0.3]); R = np.array([[1, .5, .2], [.5, 1, .1], [.2, .1, 1]])
Sg = R * np.outer(sg, sg); w = np.array([0.5, 0.3, 0.2])
vol = np.sqrt(w @ Sg @ w); rcs = w * (Sg @ w) / vol
print(round(100 * vol, 3), (100 * rcs).round(3), round(100 * rcs.sum(), 3), (100 * rcs / rcs.sum()).round(1))
```
<!--output-->
```text
12.091 [3.804 4.516 3.771] 12.091 [31.5 37.3 31.2]
```

### Solution 7.9

(a) We maximize $f(w)=(w^\top m)/\sqrt{w^\top\Sigma w}$ with $m=\mu-r_f\mathbf 1$ (the ratio does not change when $w$ is multiplied by a positive number: the constraint that the weights add up to 1 is imposed again afterward). The gradient vanishes when
$$\frac{m}{w^\top m}=\frac{\Sigma w}{w^\top\Sigma w},$$
that is, $\Sigma w=\lambda m$ with $\lambda=(w^\top\Sigma w)/(w^\top m)$. Hence $w\propto\Sigma^{-1}m$, normalized to add up to 1. (b) The code compares the two calculations; the unconstrained optimizer recovers the weights of the formula (to numerical tolerance).

```python
mu, S = T.annual_stats(rets)
w_f = np.linalg.solve(S, mu - 0.015); w_f /= w_f.sum()
w_o = T.tangency(mu, S, 0.015, long_only=False)
print(w_f.round(3)); print(w_o.round(3)); print("largest gap:", float(np.abs(w_f - w_o).max()))
```
<!--output-->
```text
[ 0.069 -0.001  0.88   0.151 -0.099]
[ 0.069 -0.001  0.88   0.151 -0.099]
largest gap: 1.0728843480301009e-08
```

### Solution 7.10

The standard deviation of the difference between the two annual returns is $\sigma_d=\sigma\sqrt{2(1-\rho)}=0.15\times\sqrt{2\times0.5}=$ **15%**. The standard error of the mean difference over $T$ years is $\sigma_d/\sqrt T$. The 3 point difference exceeds two standard errors when $3\%\ge2\times15\%/\sqrt T$, that is, $\sqrt T\ge10$ and **$T\ge100$ years**. With 16 years, the standard error is 15/4 = 3.75 points: the 3 point difference is **smaller than one standard error**. The estimated difference follows a normal distribution with mean 3 and standard deviation 3.75, so the probability of estimating the right sign is $\Phi(3/3.75)=\Phi(0.8)\approx$ **79%**: we are wrong one time in five.

```python
rng = np.random.default_rng(0)
sim = rng.normal(0.03, 0.15 / np.sqrt(16), 200000)
print(round((sim > 0).mean(), 3), round(0.15 / 4, 4))
```
<!--output-->
```text
0.787 0.0375
```

### Solution 7.11

The 99.5% VaR rests on the tail of the sample (0.5% of the scenarios: 2.5 observations for $N=500$, 40 for $N=8{,}000$). The standard deviation of the estimates decreases roughly like $1/\sqrt N$, that is, **slowly**: multiplying $N$ by 16 (from 500 to 8,000) divides the standard deviation by about 4 (eight repetitions do not let us say it more precisely). The code below measures it (the exact values depend on the seeds).

```python
w_mix = T.weight_vector({k: 0.8 * v for k, v in w_match.items()} | {"eq": 0.14, "re": 0.06})
rows = {}
for N in (500, 2000, 8000):
    v = []
    for seed in range(8):
        dY_, ann_ = T.annual_draws(b, N, 100 + seed)
        X_, dl_ = T.instrument_pnl(b, dY_, ann_)
        v.append(T.var_es(X_ @ w_mix - dl_)[0] / 1e6)
    rows[N] = [np.mean(v), np.std(v)]
print(pd.DataFrame(rows, index=["mean VaR ($M)", "std. dev. ($M)"]).T.round(2).to_string())
```
<!--output-->
```text
      mean VaR ($M)  std. dev. ($M)
500           38.87            3.65
2000          39.81            1.74
8000          40.33            0.59
```


Result: the standard deviation of the estimate goes from \$3.65M ($N=500$) to \$0.59M ($N=8{,}000$), for a VaR of about \$40M.

### Solution 7.12

(a) $\Delta\text{NII}=\sum_i\text{gap}_i\times\text{share}_i\times\Delta y$. For +1 point, $(-230\times0.875-100\times0.375)\times0.01=-2.39$: a loss of **\$2.39M**; for −1 point, a gain of **\$2.39M**.

(b) A variable-rate asset of amount $x$ in the band "under 3 months" adds $x\times0.875\times0.01$: to cancel −2.39, we need $x=2.3875/(0.875\times0.01)=272.9$, or **\$272.9M**. (In practice, an interest rate swap is used rather than an asset on the balance sheet.)

(c) Shocks by band: +0.5 points (under 3 months), +1 point (3 to 12 months):
$$\Delta\text{NII}=-230\times0.875\times0.005-100\times0.375\times0.01=-1.006-0.375=-1.38,$$
a loss of **\$1.38M**. Long rates (+1.5 points) do not affect the year's income (they concern bands that do not reprice within the year), but they would affect the economic value.

```python
gap = np.array([200 - 430, 150 - 250, 400 - 170, 250 - 100]); share = np.array([0.875, 0.375, 0, 0])
print(round((gap * share).sum() * 0.01, 4), round(-(gap * share).sum() * 0.01 / (0.875 * 0.01), 1))
shock = np.array([0.005, 0.01, 0.015, 0.015])
print(round((gap * share * shock).sum(), 4))
```
<!--output-->
```text
-2.3875 272.9
-1.3812
```


---

# Volume project and self-assessment — exercises and applications

> 🧭 This workbook chapter closes Volume V. It contains the **volume project**: build the **tariff of a car insurance product** for the mutual insurer, from the dataset to the report, **validating** each step out of time and writing the **regulatory notes** that would accompany the model; a **variant** applies the same approach to a **credit score**. It asks for no new concept: each step rests on a chapter of the book. Then comes the **self-assessment** (forty questions).

## Volume project

### P.1 The brief

The mutual insurer is preparing its **2025 tariff** for car insurance. The technical department sets six requirements:

1. **A readable tariff**: a premium = a base premium × a few coefficients (age, zone, use...) that the advisers can explain.
2. **A tariff validated out of time**: the model is fitted on 2022–2023 and judged on 2024, never on its own data.
3. **A balanced tariff**: the expected loss ratio (claims over premiums) must be close to the target (72%), so that the premiums as a whole cover claims, expenses and margin.
4. **A robust tariff**: we know the effect of higher inflation or a higher frequency, and the capital needed to absorb a bad year.
5. **A tariff we can justify**: permitted features, no dubious proxy, documentation, an independent validation opinion.
6. **An honest tariff**: we say what the model does not know.

The method follows eight steps, each one supported by a chapter of the book:

| Step | Question | Chapter of the book |
|---|---|---|
| P.2 Audit and split | Are the data sound? How do we validate out of time? | 2.1, 2.2 |
| P.3 Frequency | How many claims per policy-year? | 2.1, 2.4 |
| P.4 Severity | How much does a claim cost? What do we do with the large ones? | 2.1, 6.2 |
| P.5 Pure premium and validation | Does the pure premium rank the policies well? | 2.2 |
| P.6 From model to tariff | Which gross premiums, which coefficients? | 2.2, 2.4 |
| P.7 Robustness and capital | What happens if the year is bad? | 3.1, 3.2, 4.2 |
| P.8 Regulatory notes | Can the model be documented, is it fair, can it be validated? | 3.4, 4.2 |
| P.9 The report | Can we publish this tariff? | all |

> 📦 **The data.** `data/auto_policies.csv` (100,000 policy-year rows, 2022 to 2024) and `data/auto_claims.csv` (one claim per row). They are **simulated**: the truth is programmed (docstring of `build/risk_data5.py`) and we will reveal it at the end of the study. They contain no protected feature (sex, origin...).

### P.2 Step 1: audit the data and split out of time

First we check what we have: volumes per year, exposures, observed frequency, inconsistent values. Then we **split in time**: 2022 and 2023 to fit, 2024 to judge (Volume III, section 1.1).

```python
import numpy as np, pandas as pd, statsmodels.api as sm, statsmodels.formula.api as smf
import warnings; warnings.filterwarnings("ignore")

pol = pd.read_csv("data/auto_policies.csv")
clm = pd.read_csv("data/auto_claims.csv")
audit = pol.groupby("year").agg(rows=("policy_id", "size"), exposure=("exposure", "sum"), claims=("n_claims", "sum"))
audit["frequency"] = (audit["claims"] / audit["exposure"]).round(4)
print(audit.round(0).astype({"rows": int, "exposure": int, "claims": int}).assign(frequency=audit["frequency"]))
print("rows in the claims file == sum of n_claims:", len(clm) == pol["n_claims"].sum())
print("exposures outside (0, 1]:", int(((pol["exposure"] <= 0) | (pol["exposure"] > 1)).sum()))
```
<!--output-->
```text
       rows  exposure  claims  frequency
year                                    
2022  30244     26200    1679     0.0641
2023  32741     28321    1907     0.0673
2024  37015     32081    2136     0.0666
rows in the claims file == sum of n_claims: True
exposures outside (0, 1]: 0
```

> ✅ **Key takeaways.** The frequency is **stable** from one year to the next (around 6.6%): this is what allows us to judge on 2024 a model fitted on 2022–2023. The **severity**, on the other hand, drifts with inflation: we come back to it in P.4.

We also group the continuous features into **classes** (age, vehicle age, bonus-malus). The classes are business choices, which we document; they make the tariff readable and capture the nonlinear effects.

```python
pol["age_class"] = pd.cut(pol["driver_age"], [17, 24, 34, 49, 64, 70, 120], labels=["18-24", "25-34", "35-49", "50-64", "65-70", "71+"]).astype(str)
pol["veh_class"] = pd.cut(pol["vehicle_age"], [-1, 2, 5, 10, 30], labels=["0-2", "3-5", "6-10", "11+"]).astype(str)
pol["bm_class"] = pd.cut(pol["bonus_malus"], [0, 60, 80, 100, 200], labels=["<=60", "61-80", "81-100", ">100"]).astype(str)
clm = clm.merge(pol.drop(columns=["year", "exposure", "n_claims"]), on="policy_id", how="left")
fit_set = pol[pol["year"] <= 2023].copy()
test = pol[pol["year"] == 2024].copy()
print("rows for fitting:", len(fit_set), "| rows for testing:", len(test))
```
<!--output-->
```text
rows for fitting: 62985 | rows for testing: 37015
```

### P.3 Step 2: the frequency

The frequency follows a Poisson distribution whose mean is proportional to the **exposure** (the time during which the policy is at risk): this is the **offset** $\ln(\text{exposure})$ of the GLM (Volume II, section 2.3; book, 2.1). We compare with a baseline, the constant mean frequency.

```python
formula_f = "n_claims ~ C(age_class) + C(zone) + C(bm_class) + power + C(use) + C(fuel) + C(veh_class)"
mod_f = smf.glm(formula_f, data=fit_set, family=sm.families.Poisson(), offset=np.log(fit_set["exposure"])).fit()
print("Pearson dispersion:", round(mod_f.pearson_chi2 / mod_f.df_resid, 3))

def poisson_deviance(y, mu):
    y, mu = np.asarray(y, float), np.asarray(mu, float)
    return 2 * (np.where(y > 0, y * np.log(np.where(y > 0, y / mu, 1.0)), 0) - (y - mu)).sum()

mu_test = mod_f.predict(test, offset=np.log(test["exposure"]))
mu_ref = (fit_set["n_claims"].sum() / fit_set["exposure"].sum()) * test["exposure"]
print("test deviance: model", round(poisson_deviance(test["n_claims"], mu_test)), "| baseline", round(poisson_deviance(test["n_claims"], mu_ref)))
print("claims predicted for 2024:", round(mu_test.sum()), "| observed:", int(test["n_claims"].sum()))
```
<!--output-->
```text
Pearson dispersion: 1.028
test deviance: model 12056 | baseline 12226
claims predicted for 2024: 2109 | observed: 2136
```

A Pearson dispersion close to 1 tells us that a Poisson is enough **at the level of the policy** (the unobserved heterogeneity exists, but its variance is small next to the mean when the annual frequency is 6.6%); it matters more at the level of a **portfolio** (step P.7).

```python
rel_f = np.exp(mod_f.params).round(3)
rel_f = rel_f[rel_f.index != "Intercept"]
print(rel_f.to_string())
```
<!--output-->
```text
C(age_class)[T.25-34]         0.559
C(age_class)[T.35-49]         0.516
C(age_class)[T.50-64]         0.554
C(age_class)[T.65-70]         0.578
C(age_class)[T.71+]           0.692
C(zone)[T.Zone B]             1.057
C(zone)[T.Zone C]             1.122
C(zone)[T.Zone D]             1.229
C(zone)[T.Zone E]             1.501
C(zone)[T.Zone F]             1.543
C(bm_class)[T.81-100]         1.117
C(bm_class)[T.<=60]           0.912
C(bm_class)[T.>100]           1.300
C(use)[T.professional]        1.152
C(fuel)[T.gasoline]           0.968
C(fuel)[T.hybrid_electric]    0.904
C(veh_class)[T.11+]           0.790
C(veh_class)[T.3-5]           0.922
C(veh_class)[T.6-10]          0.863
power                         1.058
```

**Reading.** The coefficients are **multipliers** of the frequency of the reference level (18 to 24 years old, zone A, bonus-malus from 61 to 80, private use, diesel, new vehicle). A driver aged 35 to 49 has a frequency of about half (0.52) that of a young driver; zone F weighs 1.54 against 1 for zone A; professional use adds 15%. The programmed truth (docstring of `build/risk_data5.py`) gave a ratio of 1.73 between young drivers and adults (that is, 0.58 in this direction) and of 1.65 between zones F and A: the model recovers the order of magnitude, with the estimation error we expect on 63,000 rows.

### P.4 Step 3: the severity and the large claims

A claim costs a few thousand dollars on average, but some bodily injury claims cost several hundred thousand: the mean is **pulled up by the tail**. So we split the cost in two: a part **capped** at \$100,000, which we model, and the part **above it**, which we pool through a single **large-claims coefficient** (book, 2.1 and 6.2). Let us first look at how the tail behaves from one year to the next.

```python
CAP = 100_000
clm["capped_cost"] = clm["amount"].clip(upper=CAP)
clm["excess_cost"] = clm["amount"] - clm["capped_cost"]
expo_year = pol.groupby("year")["exposure"].sum()
by_year = clm.groupby("year").agg(claims=("amount", "size"), large=("amount", lambda m: int((m > CAP).sum())), excess=("excess_cost", "sum"))
by_year["excess_per_policy_year"] = (by_year["excess"] / expo_year).round(1)
print(by_year[["claims", "large", "excess_per_policy_year"]])
```
<!--output-->
```text
      claims  large  excess_per_policy_year
year                                       
2022    1679     28                   187.4
2023    1907     29                   240.4
2024    2136     28                    84.8
```

The **number** of large claims is stable, but their **cost per policy-year** varies by a factor of almost three: the tail is volatile, and that is what makes the severity hard to estimate.

We also bring the amounts to a **common price level**: costs increase over time, so a 2022 claim is "cheaper" than a 2024 claim. Can we estimate this **trend** on the fitting years? Let us try, without touching 2024.

```python
clm_fit = clm[clm["year"] <= 2023]
trend = smf.glm("capped_cost ~ year", data=clm_fit, family=sm.families.Gamma(sm.families.links.Log())).fit()
ci = np.exp(trend.conf_int().loc["year"])
print("estimated trend:", round(float(np.exp(trend.params["year"])) - 1, 3), "| 95% interval: [", round(ci[0] - 1, 3), ",", round(ci[1] - 1, 3), "]")
infl = 1.04      # assumption used: external index of claim costs (the programmed truth is also 0.04)
clm["cost_2024"] = clm["capped_cost"] * infl ** (2024 - clm["year"])
clm["excess_2024"] = clm["excess_cost"] * infl ** (2024 - clm["year"])
clm_fit = clm[clm["year"] <= 2023]
```
<!--output-->
```text
estimated trend: -0.092 | 95% interval: [ -0.239 , 0.085 ]
```

Two years of noisy claims are not enough to measure a trend: the **interval is wide** and contains absurd values. So we use an **external index** (a written assumption, to be documented in the file), as an actuary would.

It remains to choose the **complexity of the severity model**. We compare three candidates by their Gamma deviance, fitting on 2022 and judging on 2023 (the 2024 test stays untouched).

```python
def gamma_deviance(y, mu):
    y, mu = np.asarray(y, float), np.asarray(mu, float)
    return 2 * (-np.log(y / mu) + (y - mu) / mu).sum()

candidates = {"constant": "cost_2024 ~ 1", "zone + power": "cost_2024 ~ C(zone) + power",
              "full": "cost_2024 ~ C(age_class) + C(zone) + power + C(use) + C(veh_class)"}
c22, c23 = clm[clm["year"] == 2022], clm[clm["year"] == 2023]
devs = {}
for name, f in candidates.items():
    m = smf.glm(f, data=c22, family=sm.families.Gamma(sm.families.links.Log())).fit()
    devs[name] = round(gamma_deviance(c23["cost_2024"], m.predict(c23)))
print(devs)
# parsimony rule: we only add complexity if the deviance falls by at least 1%
choice = next(name for name in candidates if devs[name] <= 1.01 * min(devs.values()))
mod_s = smf.glm(candidates[choice], data=clm_fit, family=sm.families.Gamma(sm.families.links.Log())).fit()
print("severity model chosen:", choice, "| mean capped severity (2024 prices):", round(mod_s.predict(clm_fit).mean()))
```
<!--output-->
```text
{'constant': 2837, 'zone + power': 2834, 'full': 2815}
severity model chosen: constant | mean capped severity (2024 prices): 5538
```

The three deviances differ by less than 1%: no added complexity **stands out from the noise**. The parsimony rule keeps the **constant**: the severity is **pooled**, and the segmentation of the tariff rests on the frequency.

> ⚠️ **Pitfall.** With a few thousand claims, a rich severity model **does not always beat a constant mean**: the estimated coefficients are noise, and we pay for that noise out of time. In practice, many tariffs pool the severity and segment mostly the **frequency**, which is far easier to estimate.

### P.5 Step 4: the pure premium and its out-of-time validation

The **pure premium** of a policy is the expected value of its annual claims cost: predicted frequency × predicted capped severity × (1 + large-claims coefficient). The coefficient is the ratio of the excess to the capped cost over the fitting years, at 2024 prices. We first validate the **capped** part, which carries most of the signal, then we look at the large claims separately.

```python
large_coef = clm_fit["excess_2024"].sum() / clm_fit["cost_2024"].sum()
sev_test = mod_s.predict(test.assign(cost_2024=1.0))
test["capped_premium"] = mu_test.values * sev_test.values
test["pure_premium"] = test["capped_premium"] * (1 + large_coef)
clm24 = clm[clm["year"] == 2024]
test["capped_actual"] = test["policy_id"].map(clm24.groupby("policy_id")["capped_cost"].sum()).fillna(0.0)
test["actual_cost"] = test["policy_id"].map(clm24.groupby("policy_id")["amount"].sum()).fillna(0.0)
print("large-claims coefficient:", round(large_coef, 3))
print("capped cost per policy-year: predicted", round(test["capped_premium"].sum() / test["exposure"].sum(), 1), "| actual", round(test["capped_actual"].sum() / test["exposure"].sum(), 1))
print("total cost per policy-year: predicted", round(test["pure_premium"].sum() / test["exposure"].sum(), 1), "| actual", round(test["actual_cost"].sum() / test["exposure"].sum(), 1))
```
<!--output-->
```text
large-claims coefficient: 0.624
capped cost per policy-year: predicted 364.1 | actual 342.7
total cost per policy-year: predicted 591.3 | actual 427.5
```

**Reading.** On the capped part, the prediction is close to reality: \$364 predicted against \$343 per policy-year, a gap of 6%. The **total** cost is much further off (\$591 predicted against \$428) for a single reason: in 2024, the large claims cost \$85 per policy-year, whereas the two previous years had cost \$187 and \$240. This is not a model error, it is the **volatility of the tail**: a single validation year does not allow us to judge the large-claims coefficient.

Next we judge the **ranking** of the capped part: we sort the policies by **annual** pure premium (the premium divided by the exposure: otherwise we would mostly be ranking contract durations), we group them into deciles of exposure and compare the actual cost with the predicted cost (lift curve), then we summarize with a **Gini coefficient** of the ordered Lorenz curve (book, 2.2).

```python
def decile_table(df, score, actual, k=10):
    d = df.assign(rate=df[score] / df["exposure"]).sort_values("rate")      # we sort by annual premium
    d["decile"] = np.minimum((d["exposure"].cumsum() / d["exposure"].sum() * k).astype(int), k - 1) + 1
    t = d.groupby("decile").agg(expo=("exposure", "sum"), predicted=(score, "sum"), actual=(actual, "sum"))
    return t.assign(ratio=t["actual"] / t["predicted"])

def lorenz_gini(df, score, actual):
    d = df.assign(rate=df[score] / df["exposure"]).sort_values("rate")
    x = np.r_[0, (d["exposure"].cumsum() / d["exposure"].sum()).values]
    y = np.r_[0, (d[actual].cumsum() / d[actual].sum()).values]
    return 1 - 2 * np.trapezoid(y, x)

dec = decile_table(test, "capped_premium", "capped_actual")
print(dec["ratio"].round(2).to_dict())
print("Gini of the capped premium (2024):", round(lorenz_gini(test, "capped_premium", "capped_actual"), 3))
```
<!--output-->
```text
{1: 0.84, 2: 0.98, 3: 0.94, 4: 1.05, 5: 0.91, 6: 1.0, 7: 0.95, 8: 0.86, 9: 0.96, 10: 0.93}
Gini of the capped premium (2024): 0.173
```

**Reading.** The Gini of 0.17 is modest, and that is normal: a claims cost is dominated by **chance** (94.5% of the policies have no claim during the year), so the signal to be ranked is weak next to the noise. The actual/predicted ratios by decile differ from 1 by at most 16%; these gaps do not exceed the noise simulated below.

A decile is a small sample (roughly 140 to 350 claims): its actual/predicted ratio fluctuates by **plus or minus 20%** around 1 by pure chance. To know whether a gap is noise, we **simulate** it: we replay the cost of each decile 300 times with the observed costs and the predicted frequency (book, 2.2).

```python
rng0 = np.random.default_rng(7)
capped_costs = clm_fit["cost_2024"].values
sim = []
for k in range(1, 11):
    lam_k = dec.loc[k, "predicted"] / capped_costs.mean()          # mean number of claims in the decile
    cost_k = np.array([rng0.choice(capped_costs, rng0.poisson(lam_k)).sum() for _ in range(300)])
    sim.append(cost_k.std() / cost_k.mean())
print("typical relative gap due to chance, by decile:", np.round(sim, 2))
```
<!--output-->
```text
typical relative gap due to chance, by decile: [0.25 0.23 0.22 0.22 0.22 0.2  0.2  0.18 0.16 0.15]
```

The typical noise of a decile goes from **15 to 25%**: the gaps in the previous table are therefore **compatible with chance**. A tariff is not judged decile by decile on one year; we look at the overall ranking (Gini), the overall calibration and the trend over several years.

Finally, we compare with a **more flexible alternative**, a gradient boosting model with a Poisson loss on the frequency alone (Volume III, section 2.4), to check that the GLM leaves no signal on the table.

```python
import lightgbm as lgb
num_vars = ["driver_age", "vehicle_age", "power", "bonus_malus", "license_years"]
Xa = pd.concat([fit_set[num_vars], pd.get_dummies(fit_set[["zone", "use", "fuel"]], dtype=float)], axis=1)
Xt = pd.concat([test[num_vars], pd.get_dummies(test[["zone", "use", "fuel"]], dtype=float)], axis=1)
gbm = lgb.LGBMRegressor(objective="poisson", n_estimators=150, learning_rate=0.03, num_leaves=6, min_child_samples=300,
                        subsample=0.8, subsample_freq=1, random_state=0, verbose=-1)
gbm.fit(Xa, fit_set["n_claims"] / fit_set["exposure"], sample_weight=fit_set["exposure"])
mu_gbm = gbm.predict(Xt) * test["exposure"].values
print("Poisson test deviance: GLM", round(poisson_deviance(test["n_claims"], mu_test)), "| boosting", round(poisson_deviance(test["n_claims"], mu_gbm)))
test = test.assign(freq_glm=mu_test.values, freq_gbm=mu_gbm)
print("Gini of the frequency (2024): GLM", round(lorenz_gini(test, "freq_glm", "n_claims"), 3), "| boosting", round(lorenz_gini(test, "freq_gbm", "n_claims"), 3))
```
<!--output-->
```text
Poisson test deviance: GLM 12056 | boosting 12073
Gini of the frequency (2024): GLM 0.152 | boosting 0.143
```

**Reading.** Boosting does no better than the GLM (deviance 12,073 against 12,056, Gini 0.143 against 0.152): the tariff has **not missed any signal**, and the GLM keeps the advantage of being **readable**. This is the result we expect here: the programmed truth is log-linear.

### P.6 Step 5: from the model to the tariff

The gross premium adds **expenses** (acquisition, administration) and a **margin** to the pure premium. With 25% expenses and a 3% margin, both computed on the gross premium: $\text{premium} = \dfrac{\text{pure premium}}{1-0.25-0.03}$, that is, a target loss ratio of 72% (book, 2.2). We check this ratio on 2024, **without** the large claims and then **with** them, and we look at the **spread** of the premiums (premiums that are too uneven drive away the good risks).

```python
EXPENSES, MARGIN = 0.25, 0.03
test["premium"] = test["pure_premium"] / (1 - EXPENSES - MARGIN)
lr_capped = test["capped_actual"].sum() / (test["capped_premium"].sum() / (1 - EXPENSES - MARGIN))
lr_total = test["actual_cost"].sum() / test["premium"].sum()
print("target loss ratio: 0.72 | achieved in 2024 without large claims:", round(lr_capped, 3), "| with large claims:", round(lr_total, 3))
ap = test["premium"] / test["exposure"]
print("annualized premium: min", round(ap.min()), "| median", round(ap.median()), "| max", round(ap.max()), "| max/min ratio", round(ap.max() / ap.min(), 1))
```
<!--output-->
```text
target loss ratio: 0.72 | achieved in 2024 without large claims: 0.678 | with large claims: 0.521
annualized premium: min 351 | median 747 | max 3289 | max/min ratio 9.4
```

**Reading.** Without the large claims, the ratio achieved (0.68) is close to the target of 0.72 (the gap reflects the 6% of the capped part). With the large claims, it falls to 0.52, for the reason we have already seen: 2024 was a good year for the tail. The annualized premiums go from \$351 to \$3,289 (median \$747): a ratio of 9.4 between the most and the least expensive, a spread that the sales department will have to find acceptable.

A tariff is published as **rounded coefficients**: each level receives a multiplier relative to the reference level, rounded to two decimals, and then we rebalance the base premium so that the **total of the premiums stays the same**.

```python
rel = np.exp(mod_f.params).drop("Intercept")
rel_rounded = rel.round(2)
print("coefficients (extracts):", rel_rounded.loc[[i for i in rel_rounded.index if "Zone F" in i or "professional" in i]].to_dict())
print("largest gap due to rounding:", round((rel_rounded / rel - 1).abs().max(), 3))
```
<!--output-->
```text
coefficients (extracts): {'C(zone)[T.Zone F]': 1.54, 'C(use)[T.professional]': 1.15}
largest gap due to rounding: 0.009
```

> ⚠️ **Pitfall.** Rounding is an act of **pricing**: a gap of 0.5 points on a coefficient moves the premium of thousands of customers. We measure it (less than 1% here) and we rebalance; we do not ignore it.

### P.7 Step 6: robustness and capital

A premium that is sufficient **on average** does not tell us what happens in **a bad year**. We simulate the annual claims cost of the 2025 portfolio (with the same exposure as in 2024). The number of claims is **negative binomial**, and its variance adds up three sources: the Poisson randomness, the unobserved heterogeneity between policies (variance 0.4, programmed truth) and a **common shock** of 5% that hits all the policies at once (an assumption). The cost of each claim is drawn from the observed costs, restated at the **2025 price level** (book, 2.1; collective risk model). We compare two situations: **without reinsurance**, and with an **excess of loss treaty** that pays, for each claim, the part above \$250,000 in exchange for a premium equal to 135% of the expected ceded cost (an example loading; book, 6.2 and 6.3).

```python
rng = np.random.default_rng(2025)
lam = test["freq_glm"].sum()                                  # mean number of claims in 2025 (same exposure)
theta, COMMON_SHOCK, RETENTION, REINS_LOADING = 0.4, 0.05, 250_000, 1.35
var_n = lam + theta * (test["freq_glm"] ** 2).sum() + (COMMON_SHOCK * lam) ** 2
print("number of claims in 2025: mean", round(lam), "| standard deviation", round(var_n ** 0.5), "| of which Poisson alone", round(lam ** 0.5))
total_premium = test["premium"].sum() * infl                  # 2025 premium = indexed 2024 tariff: a simple assumption

def simulate(freq_mult=1.0, extra_infl=0.0, n_sim=3000, seed=11):
    r = np.random.default_rng(seed)
    m_, v_ = lam * freq_mult, lam * freq_mult + theta * (test["freq_glm"] ** 2).sum() * freq_mult ** 2 + (COMMON_SHOCK * lam * freq_mult) ** 2
    nb = r.negative_binomial(m_ ** 2 / (v_ - m_), m_ / v_, n_sim)
    cs = clm["amount"].values * (infl + extra_infl) ** (2025 - clm["year"].values)
    gross = np.empty(n_sim); net = np.empty(n_sim)
    for i, k in enumerate(nb):
        c = r.choice(cs, k)
        gross[i], net[i] = c.sum(), np.minimum(c, RETENTION).sum()
    mean_ceded = lam * freq_mult * np.maximum(cs - RETENTION, 0).mean()
    return gross, net + REINS_LOADING * mean_ceded            # net cost = retained + reinsurance premium

gross, net = simulate()
for name, x in [("without reinsurance", gross), ("with excess of loss", net)]:
    print(f"{name:20s} mean ${x.mean()/1e6:5.2f}M | 99.5% quantile ${np.quantile(x, 0.995)/1e6:5.2f}M | capital (99.5% - mean) ${(np.quantile(x, 0.995) - x.mean())/1e6:5.2f}M")
```
<!--output-->
```text
number of claims in 2025: mean 2109 | standard deviation 115 | of which Poisson alone 46
without reinsurance  mean $17.57M | 99.5% quantile $25.60M | capital (99.5% - mean) $ 8.03M
with excess of loss  mean $18.79M | 99.5% quantile $22.29M | capital (99.5% - mean) $ 3.50M
```

**Reading.** At the 99.5% quantile, the annual claims cost is about \$25.6M for a mean of \$17.6M: the **risk capital** (the difference) is \$8.0M without reinsurance and \$3.5M with the excess of loss treaty, which costs about \$1.2M more on average (the reinsurance premium, loaded at 135%). The treaty **stabilizes**: it cuts the capital by more than half for an average extra cost of about 7%.

Then we **worsen** the assumptions: severity inflation 6 points higher, frequency 15% higher. We compare the resulting loss ratios (cost net of reinsurance), on average and at the 99.5% quantile.

```python
for name, fm, ei in [("central", 1.0, 0.0), ("inflation +6 pts", 1.0, 0.06), ("frequency +15%", 1.15, 0.0), ("both", 1.15, 0.06)]:
    g_, n_ = simulate(fm, ei)
    print(f"{name:18s} mean net loss ratio {n_.mean()/total_premium:.3f} | net, at the 99.5% quantile {np.quantile(n_, 0.995)/total_premium:.3f} | without reinsurance: {np.quantile(g_, 0.995)/total_premium:.3f}")
```
<!--output-->
```text
central            mean net loss ratio 0.686 | net, at the 99.5% quantile 0.813 | without reinsurance: 0.934
inflation +6 pts   mean net loss ratio 0.775 | net, at the 99.5% quantile 0.910 | without reinsurance: 1.050
frequency +15%     mean net loss ratio 0.788 | net, at the 99.5% quantile 0.936 | without reinsurance: 1.063
both               mean net loss ratio 0.891 | net, at the 99.5% quantile 1.049 | without reinsurance: 1.194
```

**Reading.** In the central scenario, the mean net cost represents 69% of the premiums, and 81% at the 99.5% quantile. If inflation is 6 points higher **and** the frequency 15% higher, the mean ratio rises to 89% and exceeds 100% at the 99.5% quantile (105% with the treaty, 119% without): the mutual insurer loses money in bad years. These scenarios are **not forecasts**: they show which assumptions weigh the most, here the frequency (+15%) a little more than inflation (+6 points).

> ⚠️ **Pitfall.** The tail capital depends **entirely** on how the tail is fitted. With about thirty large claims a year and a distribution with infinite variance, the simulated bad year reflects only the large claims we observed; another sample would give another quantile. This is what reinsurance buys: **stability**, and the possibility of **putting a bound** on what we do not know how to measure.

### P.8 Step 7: the regulatory notes

The model is not finished when the fitting is done: we have to be able to **defend** it. This step produces three documents. The first two are **checked by calculation**.

**Permitted features and proxies.** No protected feature is in the model, but a permitted feature can be a **substitute** for one (a proxy). We measure the dependence of each rating feature on age, which many texts regulate, to find out what the tariff passes on indirectly (Volume III, section 5.4).

```python
cor_age = pol[["driver_age", "vehicle_age", "power", "bonus_malus", "license_years"]].corr()["driver_age"].drop("driver_age").round(2)
print(cor_age.to_string())
```
<!--output-->
```text
vehicle_age      0.00
power            0.00
bonus_malus     -0.26
license_years    0.99
```

**Reading.** The **number of years since the license** has a correlation of 0.99 with age: it is an **almost perfect substitute**. It is left out of the tariff we chose (which already contains age); adding it to a model that did not have age would amount to letting age in **through the back door**. The correlation of the bonus-malus with age (−0.26) is moderate: this feature is **behavioral** (it summarizes past claims), but it also passes on age, in part.

**Stability of the portfolio.** We compare the distribution of the 2024 age classes with that of the fitting set using the **PSI** (Volume IV, section 4.7): a portfolio that changes shape invalidates the coefficients.

```python
def psi(expected, current, eps=1e-4):
    p = np.clip(expected / expected.sum(), eps, None); q = np.clip(current / current.sum(), eps, None)
    return float(((q - p) * np.log(q / p)).sum())

for col in ["age_class", "zone", "bm_class"]:
    a = fit_set.groupby(col)["exposure"].sum(); t = test.groupby(col)["exposure"].sum().reindex(a.index)
    print(f"PSI {col:11s}", round(psi(a.values, t.values), 4))
```
<!--output-->
```text
PSI age_class   0.0004
PSI zone        0.0001
PSI bm_class    0.0
```

**Reading.** The PSIs are almost zero (≪ 0.10): the 2024 portfolio has the same shape as the fitting one. This is too good to be true in real life: here the simulation draws every year from the same population. A PSI close to 0.25 would be the signal to redo the study (Volume IV, section 4.7).

**The validation sheet.** A second look, independent of the team that built the model, answers a grid of questions. Here is ours, to be filled in with the figures of the previous steps (book, 3.4 and 4.2).

| Question | Answer drawn from the project |
|---|---|
| Are the data complete and consistent? | P.2: consistent files, valid exposures |
| Was the model judged out of time? | P.3 and P.5: fitted on 2022–2023, judged on 2024 |
| Does it beat a simple baseline? | P.3: test deviance lower than the constant frequency |
| Does a more flexible model do better? | P.5: comparison with boosting |
| Is the tariff balanced? | P.6: target and achieved loss ratios |
| What happens under stress? | P.7: four scenarios |
| Are the features defensible? | P.8: no protected feature; correlations with age |
| Who is responsible, and when do we validate again? | to be decided: model owner, yearly review, drift thresholds |

> ⚠️ **Reminder.** These notes illustrate an **approach**; they are not a legal, accounting or actuarial opinion. The exact requirements depend on the country and on the text in force: have them checked by the competent functions.

### P.9 Step 8: the report

We gather the criteria in a **decision table**, each criterion being set **before** we look at the results.

```python
criteria = {
    "test deviance below the constant baseline": poisson_deviance(test["n_claims"], mu_test) < poisson_deviance(test["n_claims"], mu_ref),
    "claims predicted for 2024 within ±3% of those observed": abs(mu_test.sum() / test["n_claims"].sum() - 1) < 0.03,
    "Gini of the capped premium > 0.10": lorenz_gini(test, "capped_premium", "capped_actual") > 0.10,
    "2024 loss ratio without large claims in [0.65, 0.80]": 0.65 <= lr_capped <= 0.80,
    "2024 loss ratio with large claims below 0.90": lr_total < 0.90,
    "net loss ratio at the 99.5% quantile (central scenario) < 1.30": np.quantile(net, 0.995) / total_premium < 1.30,
    "PSI of each feature < 0.10": all(psi(fit_set.groupby(c)["exposure"].sum().values, test.groupby(c)["exposure"].sum().reindex(fit_set.groupby(c)["exposure"].sum().index).values) < 0.10 for c in ["age_class", "zone", "bm_class"]),
}
for k, v in criteria.items():
    print("OK  " if v else "FAIL", k)
print("\nDecision:", "GO for the 2025 tariff" if all(criteria.values()) else "NO-GO: rework the tariff")
```
<!--output-->
```text
OK   test deviance below the constant baseline
OK   claims predicted for 2024 within ±3% of those observed
OK   Gini of the capped premium > 0.10
OK   2024 loss ratio without large claims in [0.65, 0.80]
OK   2024 loss ratio with large claims below 0.90
OK   net loss ratio at the 99.5% quantile (central scenario) < 1.30
OK   PSI of each feature < 0.10

Decision: GO for the 2025 tariff
```

**Reading.** All seven criteria are met: the decision is **GO**. Notice what the decision does not say: it does not say that the tariff is "right", it says that it meets criteria set **in advance**. Notice too that the 2024 ratio "with large claims" (0.52) is low **by luck** (the tail was mild), and that the tail criterion is met even without a treaty (0.93), but with more than twice as much capital (\$8.0M against \$3.5M).

**What the programmed truth says.** Frequency: the model recovered the effects of age, zone, use and bonus-malus (up to estimation error); severity: the true effects (power, zone) concern only the property damage claims and are lost in the noise of the bodily injury claims, which here justifies pooling the severity; inflation: 4% a year, which two years of data could not estimate; tail: the large-claims coefficient is volatile because the simulated Pareto tail has infinite variance. In a real study, we do not have this truth: only the out-of-time checks and the scenarios protect us.

> ✅ **Key takeaways.** A tariff is not a prediction: it is a **decision** (a price) taken under uncertainty and defended by a file. The quality of a pricing model is judged on three levels at once: **ranking** the risks, **balancing** the total, **withstanding** the bad scenario.

### P.10 The limits of the study

- **Simulated data.** Frequency, severity and inflation follow simple laws; reality brings breaks (mass claims, changes in behavior, fraud) that this dataset does not contain.
- **A single line of business.** There is no link with the mutual insurer's other products, with reinsurance (chapter 6) or with full solvency (4.2): the "risk capital" of P.7 is an indicator, not an SCR.
- **An imprecise severity.** A few thousand claims, few large ones: capping at \$100,000 is a choice that should be validated again every year.
- **Inflation assumed constant.** The indexation of P.7 is an assumption, not a forecast.
- **Fairness not studied in detail.** We checked that no protected feature is used and measured correlations; a complete fairness audit requires data on the groups concerned (Volume III, section 5.4).

### P.11 Variant: a credit score

The same approach applies to a credit **score** (chapter 1). With `data/consumer_loans.csv` (loans at origination, 12-month default), here is a short version: split, fit a logistic regression, judge by the **Gini** and the **KS**, then check the **calibration**.

```python
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, roc_curve

cr = pd.read_csv("data/consumer_loans.csv")
cr["income_missing"] = cr["annual_income"].isna().astype(int)
cr["job_missing"] = cr["job_tenure"].isna().astype(int)
cr["age_u"] = (cr["age"] - 47) ** 2 / 100
cr["dti_kink"] = np.maximum(0, cr["debt_ratio"] - 0.5)
X = pd.concat([cr.drop(columns=["loan_id", "default_12m", "housing", "purpose"]), pd.get_dummies(cr[["housing", "purpose"]], drop_first=True, dtype=float)], axis=1)
Xa, Xt, ya, yt = train_test_split(X, cr["default_12m"], test_size=0.3, random_state=0, stratify=cr["default_12m"])
med = Xa[["annual_income", "job_tenure"]].median()          # medians learned on the training set only
Xa, Xt = Xa.fillna(med), Xt.fillna(med)
mu_, sd_ = Xa.mean(), Xa.std()
lr = LogisticRegression(max_iter=2000).fit((Xa - mu_) / sd_, ya)
p = lr.predict_proba((Xt - mu_) / sd_)[:, 1]
fpr, tpr, _ = roc_curve(yt, p)
print("AUC:", round(roc_auc_score(yt, p), 3), "| Gini:", round(2 * roc_auc_score(yt, p) - 1, 3), "| KS:", round((tpr - fpr).max(), 3))
print("observed default rate:", round(yt.mean(), 4), "| mean predicted default rate:", round(p.mean(), 4))
```
<!--output-->
```text
AUC: 0.782 | Gini: 0.563 | KS: 0.421
observed default rate: 0.0597 | mean predicted default rate: 0.0596
```

The **Gini** (0.56) and the **KS** (0.42) measure the ranking; the match between the predicted default rate (5.96%) and the observed one (5.97%) measures the overall calibration. Adding to the logistic regression the two transformations (`age_u`, `dti_kink`) that the programmed truth contained is an act of **business knowledge**: without them, the linear logistic regression misses the U-shaped age effect and the kink in the debt ratio (chapter 1, 1.1 and 1.2).

## Self-assessment

**How to use it.** Answer out loud or in writing **before** reading the solution, in one or two sentences. The sections to reread are given in the solutions. Thirty-five correct answers out of forty are the sign of a volume well learned; the questions on the optional parts (➕ sections 1.4 to 1.6, 2.4 to 2.6, 3.3, 3.4, 4.4 to 4.6, chapters 5 to 7) count if you have read them. The parameters in the examples are **illustrative**.

### Credit risk (chapter 1)

1. What Gini coefficient corresponds to an AUC of 0.78? What does it measure, and what does it not measure?
2. In a dataset of 9,400 good payers and 600 bad payers, one class contains 300 goods and 50 bads. What is its weight of evidence (WOE), and what does its sign tell us?
3. A scorecard is set at 600 points for odds of 50 to 1, with 20 points to double the odds. How many points for odds of 100 to 1? Of 200 to 1?
4. Why does a binned scorecard sometimes beat a "raw" logistic regression on the same features?
5. An expected loss is PD × LGD × EAD. Compute it for a twelve-month PD of 2%, an LGD of 45% and an exposure of \$10,000, then (without discounting) for a lifetime PD of 5%. Which IFRS 9 stage does each figure correspond to?
6. A model predicts 1% defaults for 1,000 loans; we observe 18. Is the model well calibrated? Compute the standardized gap.
7. Take the annual transition matrix (3 states: good, medium, default) whose rows are (0.90, 0.08, 0.02), (0.10, 0.80, 0.10) and (0, 0, 1). What is the two-year probability of default of a "good" borrower?
8. Why does a transition matrix estimated over ten years not describe what will happen during a recession?

### Actuarial modeling (chapter 2)

9. A mutual insurer observes 120 claims over 2,000 years of exposure. What is the frequency? How many claims do we expect for a policy exposed for six months?
10. The mean frequency of a policy is 0.07 a year and the unobserved heterogeneity has a variance of 0.4. What are the variance of the number of claims and the ratio of variance to mean? What does this ratio say about the choice between Poisson and negative binomial at the level of the policy?
11. A frequency of 0.066 and a mean severity of \$5,500: what is the pure premium? What gross premium for a target loss ratio of 72%?
12. In the cumulative triangle (year 1: 100, 150, 165; year 2: 110, 168; year 3: 120), what are the chain ladder development factors and the total reserve?
13. Why do we validate a tariff on a period that comes **after** the fitting period rather than on a sample drawn at random?
14. A group with 500 years of exposure has a frequency of 5%; the overall mean is 6.6% and the credibility constant is $k=1{,}000$ years. What is the credibility-weighted frequency?
15. Why do we cap claims before modeling their severity, and what do we do with the part above the cap?
16. In health insurance, what are adverse selection and moral hazard? Give one symptom of each in the data.

### Risk measures and stress tests (chapter 3)

17. The daily losses of a portfolio follow a normal distribution with mean zero and a standard deviation of 2%. Compute the 99% VaR and the 99% expected shortfall.
18. What is the ten-day VaR by the square-root rule? When does the rule become wrong?
19. Why do we say that VaR is not a "coherent" risk measure while expected shortfall is?
20. A 99% VaR model has 5 exceptions in 250 days. Which traffic light zone is it in? Does the Kupiec test reject the model? And with 10 exceptions?
21. What is a reverse stress test, and how does it differ from an ordinary stress test?
22. Why is the 99.9% VaR of an operational loss, estimated on ten years of data, not very reliable?

### Regulatory frameworks (chapter 4)

23. With the IRB formula for "other retail exposures" (correlation given by the formula in the text), compute the capital requirement K and the risk weight for a PD of 2% and an LGD of 45% (99.9% quantile).
24. What is a capital ratio, and what risk is the IRB formula meant to cover?
25. Three risk modules have charges of 100, 60 and 40; their correlations are 0.25 between the first and each of the others and 0.5 between the last two. What is the aggregate charge? What assumptions does this formula hide?
26. Eligible own funds are worth \$330M and the solvency capital requirement is \$254M. What is the solvency ratio? What would happen below 100%?
27. In Takaful, what are the two funds, and who bears a deficit of the participants' fund?
28. In the wakala model, the year's contributions are \$10M, the management fee is 20% and the claims are \$6M: what is the underwriting surplus, and who does it belong to?
29. A money laundering detection rule raises 54 alerts, 38 of which are false. What is its precision? Why does a time window improve the rule?

### Life insurance (chapter 5)

30. With an interest rate of 3% and a life annuity-due of $\ddot a_x=18$, what is the value $A_x$ of the death benefit?
31. A portfolio has 38 deaths against 50 expected: what is the actual-to-expected ratio, and can we conclude that the insured live longer than the population?
32. Which identification constraints do we impose on the Lee–Carter model, and why?
33. Is a fall in mortality good news for an insurer that sells annuities? For an insurer that sells death benefits?

### Reinsurance (chapter 6)

34. A layer of \$200,000 in excess of \$100,000 applies to three claims of \$50,000, \$150,000 and \$400,000. How much is ceded?
35. A quota share cession of 30% applies to \$10M of premiums and \$7M of claims: what are the retained premiums and claims?
36. Why can the burning cost of a high layer be very far from the true cost, even with fifteen years of history?

### Asset-liability management and portfolios (chapter 7)

37. A zero-coupon bond with a maturity of 5 years, at a rate of 5%: what are its duration and its modified duration? How much does its price change if rates rise by one point?
38. A portfolio is made up of 60% of an asset with a volatility of 10% and 40% of an asset with a volatility of 20%; their correlation is 0.3. What is the volatility of the portfolio? Compare it with the weighted average of the volatilities.
39. Why is making the durations of assets and liabilities equal not enough to immunize the surplus when the assets are not worth the same as the liabilities?
40. Why will the diversification of an equity portfolio disappoint in a crisis?

## Solutions to the questions

For the numerical questions, let us **compute** rather than trust our memory.

```python
import numpy as np
from scipy.stats import norm, binom, chi2

print("Q1  Gini =", round(2 * 0.78 - 1, 2))
print("Q2  WOE =", round(np.log((300 / 9400) / (50 / 600)), 3))
f = 20 / np.log(2); off = 600 - f * np.log(50)
print("Q3  points for 100:", round(off + f * np.log(100), 1), "| for 200:", round(off + f * np.log(200), 1))
print(f"Q5  12-month ECL: ${0.02 * 0.45 * 10000:.0f} | lifetime: ${0.05 * 0.45 * 10000:.0f}")
mu6, sd6 = 1000 * 0.01, np.sqrt(1000 * 0.01 * 0.99)
print("Q6  standardized gap:", round((18 - mu6) / sd6, 2), "| one-sided p:", round(binom.sf(17, 1000, 0.01), 4))
P = np.array([[0.90, 0.08, 0.02], [0.10, 0.80, 0.10], [0, 0, 1.0]])
print("Q7  2-year PD:", round((P @ P)[0, 2], 3))
print("Q9  frequency:", 120 / 2000, "| six months:", 0.5 * 120 / 2000)
print("Q10 variance:", round(0.07 + 0.4 * 0.07 ** 2, 5), "| ratio:", round((0.07 + 0.4 * 0.07 ** 2) / 0.07, 3))
print("Q11 pure premium:", 0.066 * 5500, "| gross:", round(0.066 * 5500 / 0.72, 1))
f1, f2 = (150 + 168) / (100 + 110), 165 / 150
u = [165, 168 * f2, 120 * f1 * f2]
print("Q12 factors:", round(f1, 4), f2, "| reserve:", round(u[1] - 168 + u[2] - 120, 1))
Z = 500 / (500 + 1000)
print("Q14 Z =", round(Z, 3), "| credibility-weighted frequency:", round(Z * 0.05 + (1 - Z) * 0.066, 4))
z99 = norm.ppf(0.99)
print(f"Q17 VaR: {z99 * 2:.2f}% | ES: {2 * norm.pdf(z99) / 0.01:.2f}%")
print(f"Q18 ten-day VaR: {z99 * 2 * np.sqrt(10):.1f}%")
def kupiec(x, n=250, p=0.01):
    ph = x / n
    lr = -2 * ((n - x) * np.log(1 - p) + x * np.log(p) - (n - x) * np.log(1 - ph) - x * np.log(ph))
    return round(float(lr), 2), round(float(chi2.sf(lr, 1)), 4)
print("Q20 Kupiec (LR, p): 5 exceptions", kupiec(5), "| 10 exceptions", kupiec(10))
pd_, lgd = 0.02, 0.45
w = (1 - np.exp(-35 * pd_)) / (1 - np.exp(-35)); rho = 0.03 * w + 0.16 * (1 - w)
K = lgd * (norm.cdf((norm.ppf(pd_) + np.sqrt(rho) * norm.ppf(0.999)) / np.sqrt(1 - rho)) - pd_)
print("Q23 correlation:", round(rho, 4), "| K:", round(K, 4), "| risk weight:", round(K * 12.5, 3))
c = np.array([100, 60, 40.]); R = np.array([[1, .25, .25], [.25, 1, .5], [.25, .5, 1]])
print("Q25 aggregate charge:", round(float(np.sqrt(c @ R @ c)), 1), "| sum:", c.sum())
print(f"Q26 ratio: {330 / 254:.0%}")
print(f"Q28 surplus: ${10 - 0.2 * 10 - 6:.1f}M")
print("Q29 precision:", round((54 - 38) / 54, 3))
d = 0.03 / 1.03
print("Q30 A_x =", round(1 - d * 18, 4))
print("Q31 A/E =", round(38 / 50, 2), "| 95% Poisson interval:", round(chi2.ppf(0.025, 76) / 2 / 50, 2), "-", round(chi2.ppf(0.975, 78) / 2 / 50, 2))
cl = np.array([50e3, 150e3, 400e3])
print("Q34 ceded:", np.clip(cl - 100e3, 0, 200e3).tolist(), "= total", np.clip(cl - 100e3, 0, 200e3).sum())
print(f"Q35 retained premiums: ${10 * 0.7:.1f}M | retained claims: ${7 * 0.7:.1f}M")
print(f"Q37 modified duration: {5 / 1.05:.2f} | price change: {-5 / 1.05:.2f}%")
wp, sg = np.array([.6, .4]), np.array([.10, .20])
var = (wp ** 2 * sg ** 2).sum() + 2 * wp[0] * wp[1] * 0.3 * sg[0] * sg[1]
print(f"Q38 volatility: {np.sqrt(var) * 100:.2f}% | weighted average: {wp @ sg * 100:.1f}%")
```
<!--output-->
```text
Q1  Gini = 0.56
Q2  WOE = -0.96
Q3  points for 100: 620.0 | for 200: 640.0
Q5  12-month ECL: $90 | lifetime: $225
Q6  standardized gap: 2.54 | one-sided p: 0.0138
Q7  2-year PD: 0.046
Q9  frequency: 0.06 | six months: 0.03
Q10 variance: 0.07196 | ratio: 1.028
Q11 pure premium: 363.0 | gross: 504.2
Q12 factors: 1.5143 1.1 | reserve: 96.7
Q14 Z = 0.333 | credibility-weighted frequency: 0.0607
Q17 VaR: 4.65% | ES: 5.33%
Q18 ten-day VaR: 14.7%
Q20 Kupiec (LR, p): 5 exceptions (1.96, 0.1619) | 10 exceptions (12.96, 0.0003)
Q23 correlation: 0.0946 | K: 0.0464 | risk weight: 0.58
Q25 aggregate charge: 150.3 | sum: 200.0
Q26 ratio: 130%
Q28 surplus: $2.0M
Q29 precision: 0.296
Q30 A_x = 0.4757
Q31 A/E = 0.76 | 95% Poisson interval: 0.54 - 1.04
Q34 ceded: [0.0, 50000.0, 200000.0] = total 250000.0
Q35 retained premiums: $7.0M | retained claims: $4.9M
Q37 modified duration: 4.76 | price change: -4.76%
Q38 volatility: 11.35% | weighted average: 14.0%
```

**1.** $\text{Gini}=2\times0.78-1=0.56$. It measures the **ranking power**: the probability that a bad payer receives a riskier score than a good one, rescaled between 0 and 1. It says nothing about the **calibration** (are the predicted probabilities the right ones?) or about the economic value of a cutoff. (1.3.2)

**2.** $\text{WOE}=\ln\dfrac{300/9{,}400}{50/600}\approx-0.96$ (code above). A **negative** WOE means that the class weighs less among the goods (3.2%) than among the bads (8.3%): it is **riskier** than the whole. (1.1.4)

**3.** 620 points for 100 to 1 and 640 for 200 to 1: each doubling of the odds is worth one PDO of 20 points. (1.1.5)

**4.** Because the real effects are **nonlinear** (U-shaped age, kinked debt ratio): binning captures them, whereas a linear logistic regression on the raw feature imposes a single slope. (1.2.3)

**5.** \$90 over twelve months (**stage 1**), \$225 over the lifetime (**stage 2**, after a significant increase in risk since origination). In stage 3 (defaulted loan), the PD is 100%. (1.5.1, 1.5.4)

**6.** We expect 10 defaults, with a standard deviation of 3.15; 18 defaults give a standardized gap of 2.54 (a one-sided probability of about 1.4%): the model **underestimates** the risk. One qualification: the binomial test assumes that defaults are independent; a common factor (the economy) increases the variance and makes the gap less surprising. (1.3.7)

**7.** $0.90\times0.02+0.08\times0.10+0.02\times1=0.046$, that is, 4.6%: default is an **absorbing** state, which can also be reached by way of "medium". (1.6.4)

**8.** A matrix estimated over ten years is an **average** over calm and troubled years. The economy distorts the matrix (downgrades are more frequent in a recession): the assumption of **homogeneity** over time is false, and we have to condition on the state of the economy. (1.6.3, 1.6.5)

**9.** $120/2{,}000=6\%$; $0.5\times0.06=0.03$ claims for six months: the **exposure** multiplies the frequency. (2.1.2)

**10.** Variance $=0.07+0.4\times0.07^2=0.07196$; ratio $1.028$. At the level of a policy, overdispersion is **slight**: a Poisson is almost enough, and the negative binomial brings a correction of only a few percent. (2.1.3)

**11.** Pure premium $=0.066\times5{,}500=363$ dollars; gross premium $=363/0.72\approx504$ dollars. (2.2.1, 2.2.4)

**12.** $f_1=(150+168)/(100+110)\approx1.514$, $f_2=165/150=1.1$; ultimate amounts 165, 184.8 and 199.9, hence a reserve of $0+16.8+79.9\approx96.7$. (2.3.3)

**13.** Because a tariff is meant to **predict the future**. A sample drawn at random mixes past and future, and ignores what changes over time (inflation, the make-up of the portfolio): it makes the model look better than it will be. (2.2.5)

**14.** $Z=500/(500+1{,}000)=1/3$; credibility-weighted frequency $=\tfrac13\times5\%+\tfrac23\times6.6\%\approx6.07\%$: a group of modest size is pulled back toward the mean. (2.4.4)

**15.** A few very large claims dominate the mean and make the severity **unstable**. We model the **capped** part (stable) and we **pool the excess** through a coefficient, or transfer it to a reinsurance treaty. (2.1.5, 6.2)

**16.** **Adverse selection**: the members who expect to use a lot of care choose the rich levels of cover (in the data, the share of members with a chronic condition grows with the level). **Moral hazard**: at equal health, better cover leads people to use more care (the mean cost grows with the level, even without a chronic condition). (2.6.3)

**17.** $\text{VaR}_{99\%}=2.326\times2\%\approx4.65\%$; $\text{ES}_{99\%}=\sigma\,\varphi(z)/(1-\alpha)\approx5.33\%$. (3.1.3, 3.1.7)

**18.** $4.65\%\times\sqrt{10}\approx14.7\%$. The rule assumes losses that are **independent and identically distributed** from one day to the next; it fails when they are autocorrelated or when the volatility changes. (3.1.6)

**19.** VaR is not **subadditive**: we can build two positions for which the VaR of the sum exceeds the sum of the VaRs (the counterexample with two loans in 3.1.8). Expected shortfall always is, which guarantees that merging two portfolios does not **create** risk.

**20.** 5 exceptions: **yellow** zone (green goes up to 4); Kupiec: $LR=1.96$, $p\approx0.16$: we **do not reject**. With 10: **red** zone, $LR\approx12.96$, $p<0.001$: we reject. A test on 250 days has low **power**. (3.4.2, 3.4.5, 3.4.6)

**21.** We start from an **unacceptable event** (capital below the minimum, for example) and look for the scenarios that lead to it, instead of taking a scenario and measuring its loss. (3.2.7)

**22.** The 99.9% quantile of an aggregate loss depends on the **tail**, fitted on a few dozen large losses: the tail index has a very wide interval, and the VaR varies by more than 50% depending on the Monte Carlo seed. (3.3.3)

**23.** $\rho\approx9.5\%$, $K\approx4.6\%$, that is, a risk weight of about **58%** ($K\times12.5$). The formula covers the **unexpected loss** at the one-year 99.9% quantile; the expected loss is covered by provisions. (4.1.4, 4.1.5)

**24.** The **capital ratio** is the ratio of capital to risk-weighted assets; it must stay above minimums set by the framework (4.1.2). The IRB formula is used to calculate the **capital** that absorbs unexpected credit losses in extreme cases (4.1.4).

**25.** $\sqrt{c^\top R\,c}\approx150.3$, against 200 for the sum: the **diversification benefit** is worth nearly 25%. The formula assumes **linear and constant** dependence and is exact only for normal losses; with a tail dependence, the charge can be higher. (4.2.4, 4.2.5)

**26.** $330/254\approx130\%$. Below 100%, own funds no longer cover the capital requirement: the framework provides for **intervention measures** by the supervisor (a recovery plan, for example) (4.2.6); the exact thresholds are a matter for the applicable text.

**27.** The **participants' fund** (contributions, claims) and the **operator's fund** (fees, capital). A deficit of the participants' fund is covered by an **interest-free loan** (*qard hasan*) from the operator, repaid out of future surpluses. (4.3.2, 4.5.4)

**28.** Underwriting surplus $=10-0.2\times10-6=2$ million dollars: the \$2M fee goes to the operator, and the surplus belongs to the **participants' fund** (distributed or put in reserve according to the rules of the contract). (4.5.1, 4.5.2)

**29.** Precision $=(54-38)/54\approx0.30$. Structuring is a **behavior concentrated in time**: without a window, the rule adds up the deposits of the whole year and goes off for legitimate businesses; limited to 14 days, it targets the scheme. (4.6.3)

**30.** $A_x=1-d\,\ddot a_x=1-0.0291\times18\approx0.476$, that is, a present value of \$0.476 per dollar of sum insured. (5.2.2)

**31.** $38/50=0.76$, but the 95% Poisson interval (from 0.54 to 1.04) **contains 1**: with so few deaths, we cannot conclude that mortality is higher or lower than expected. (5.1.5)

**32.** $\sum_x b_x=1$ and $\sum_t k_t=0$: without these constraints, we can multiply $b_x$ by a constant and divide $k_t$ by it, or shift $k_t$ and correct $a_x$ (**non-identifiability**). (5.3.1)

**33.** Bad news for an insurer that sells **annuities** (it pays for longer), good news for an insurer that sells **death benefits** (it pays later and less often). (5.2.5)

**34.** The three claims cede 0, \$50,000 and \$200,000: **\$250,000** in total (the third one exhausts the layer: 400,000 − 100,000 > 200,000). (6.1.3)

**35.** We retain 70%: **\$7M** of premiums and **\$4.9M** of claims (proportional reinsurance does not change the loss ratio, leaving commissions aside). (6.1.2)

**36.** For two reasons. A **bias**: without an adjustment for exposure, a growing portfolio makes us underestimate the cost (by 26 to 45% depending on the layer in the chapter); we correct it. A **noise**: a high layer is hit only by **rare** claims; the corrected estimate is not biased, but its typical error is around 30% on the highest layer. We then also rely on a tail distribution and on exposure rating. (6.2.1 to 6.2.4)

**37.** A 5-year zero-coupon bond has a duration of **5 years** and a modified duration of $5/1.05\approx4.76$; if rates rise by one point, the price falls by about **4.76%** (first-order approximation). (7.1.2)

**38.** The variance is
$$\sigma_p^2=0.6^2\times0.1^2+0.4^2\times0.2^2+2\times0.6\times0.4\times0.3\times0.1\times0.2=0.01288,$$
hence $\sigma_p\approx11.35\%$, against 14% for the weighted average: this is **diversification**. (7.2.1)

**39.** For a rate shock $\Delta y$, the change in the surplus is about $-(A\,D_A-L\,D_L)\,\Delta y$: it vanishes if $D_A\,A=D_L\,L$, that is, if the **dollar sensitivities** are equal, not the durations. (7.1.4)

**40.** In a crisis, **correlations rise**: equities fall together, and the diversification promised by correlations estimated in calm times disappears. (7.2.7, 3.2.8)

## Your self-assessment grid

For each line: **I can explain it** / **I can do it** / **to review**.

| Skill | Where to work on it again |
|---|---|
| Build a scorecard and read it | 1.1 |
| Compare default models and explain a refusal | 1.2 |
| Measure a score: Gini, KS, calibration, stability | 1.3 |
| Compute a WOE and an IV, merge bins monotonically | 1.4 |
| Put a figure on an expected loss (PD, LGD, EAD, IFRS 9 stages) | 1.5 |
| Estimate and use a transition matrix | 1.6 |
| Model frequency and severity, handle the tail | 2.1 |
| Build and validate a tariff | 2.2, 2.4 |
| Reserve with chain ladder and judge the uncertainty | 2.3, 2.5 |
| Reason about health insurance | 2.6 |
| Compute and compare VaR and ES | 3.1 |
| Design a stress test | 3.2 |
| Put figures on operational, market and liquidity risk | 3.3 |
| Backtest and validate a model | 3.4 |
| Apply the logic of Basel (IRB) | 4.1 |
| Apply the logic of Solvency (SCR, solvency ratio) | 4.2 |
| Explain Takaful and share out a surplus | 4.3, 4.5 |
| Place IFRS 17 and the Basel reforms | 4.4 |
| Detect money laundering and fraud | 4.6 |
| Build a life table, compute life premiums and reserves | 5.1, 5.2 |
| Model mortality with Lee–Carter | 5.3 |
| Price and choose a reinsurance treaty | 6 |
| Manage assets and liabilities, optimize a portfolio | 7 |
| Carry out a validated pricing project from start to finish | Volume project |
