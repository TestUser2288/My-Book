# Volume project and self-assessment — exercises and applications

> 🧭 This workbook chapter closes Volume III. It contains the **volume project** (a complete machine learning pipeline on a **real** dataset, from the baseline to the interpretation), then the **self-assessment**. It asks for no new concept: each step points to the section of the book that explains it. The best way to use it: read the brief, try by yourself, then compare.

## Volume project

### P.1 The brief

A lender has the history of **30,000 customers** who hold a credit card: credit limit, age, personal situation, six months of late payments, bills and payments. For each one, we know whether the customer **defaulted the following month** (22% of the cases). The lender wants a **risk model** to decide whom to contact first (reminder, review of the credit limit).

> 📦 **The data are real.** This is the "Default of Credit Card Clients" dataset from UCI, published under a CC0 license (Yeh and Lien, 2009): 30,000 customers of an Asian bank in 2005. The file `data/credit_default.csv` is supplied, so no connection is needed. The columns are described at the top of `build/download_credit.py`. Unlike the shop's simulated data, **we do not know the truth**: all we can do is measure, compare and stay careful.

The method follows eleven steps, each one supported by a chapter of the book:

| Step | Question | Chapter of the book |
|---|---|---|
| P.2 Frame | Which decision? Which metric? What does an error cost? | 1.1, 5.1 |
| P.3 Audit | Are the data sound? Is there a leak? | 1.1, 4.1 |
| P.4 Split and baselines | What is the score to beat? | 1.1, 1.4 |
| P.5 Features | Can we help the model? | 4.1, 4.2 |
| P.6 Compare | Which model, with what uncertainty? | 1.2, 2.1 to 2.4 |
| P.7 Tune | What do we gain by adjusting the hyperparameters? | 1.5 |
| P.8 Decide | Which threshold, given the costs? | 4.3.5, 5.1.7 |
| P.9 Calibrate | Are the probabilities reliable? | 5.2 |
| P.10 Evaluate once | What is the final model worth, with its margin of error? | 1.1, 1.4, 5.1 |
| P.11 Understand and check fairness | Why these predictions? Are they fair? | 5.3, 5.4 |
| P.12 Report | What do we say, with what limits? | 1.4 |

### P.2 Step 1: frame the problem

Before coding, we write down **what the model will be used to decide**. Here: rank the customers by risk of default in order to **choose whom to contact**, with a limited contact budget. Two consequences:

- we need a **good ranking** (AUC, average precision) and **reliable probabilities** (calibration), not just a label;
- the two errors do not cost the same. We set a **cost assumption**, to be discussed with the business side: missing a default costs **5 units**, an unnecessary reminder costs **1** (book, section 5.1.7).

The main metric will be the **average precision** (section 5.1), because the positive class is the minority, along with the AUC and the **expected cost**. The modeling decisions will be made on **training** and **validation** data; the **test set** will be used **only once**, in step P.10.

### P.3 Step 2: audit the data

```python
import warnings
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
d = pd.read_csv("data/credit_default.csv")
print(d.shape, "| default rate:", round(d["default"].mean(), 4), "| missing values:", int(d.isna().sum().sum()))
for col in ["sex", "education", "marriage"]:
    print(col, d[col].value_counts().sort_index().to_dict())
print("pay_1:", d["pay_1"].value_counts().sort_index().to_dict())
```
<!--output-->
```text
(30000, 24) | default rate: 0.2212 | missing values: 0
sex {1: 11888, 2: 18112}
education {0: 14, 1: 10585, 2: 14030, 3: 4917, 4: 123, 5: 280, 6: 51}
marriage {0: 54, 1: 13659, 2: 15964, 3: 323}
pay_1: {-2: 2759, -1: 5686, 0: 14737, 1: 3688, 2: 2667, 3: 322, 4: 76, 5: 26, 6: 11, 7: 9, 8: 19}
```

Three findings from the audit (book, section 4.1):

1. **No missing value**, but some **undocumented codes**: `education` takes the values 0, 5 and 6, and `marriage` the value 0, which the documentation does not mention. We will merge them with the category "other".
2. `pay_1` to `pay_6` mix **states** (−2, −1, 0: not late) and **months late** (1 to 8): this is an ordinal variable, not a continuous quantity.
3. **No obvious leak**: all the columns describe the history from April to September, and the target is about the following month. However, **the dataset has no date per customer**: we cannot make a time-based split, and we will admit it in the limits.

### P.4 Step 3: split the data and set baselines

We split the data **60% / 20% / 20%** (training, validation, test), keeping the proportion of defaults in each set (stratification), with a fixed seed.

```python
from sklearn.model_selection import train_test_split

X, y = d.drop(columns="default"), d["default"]
X_tv, X_te, y_tv, y_te = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
X_tr, X_va, y_tr, y_va = train_test_split(X_tv, y_tv, test_size=0.25, random_state=42, stratify=y_tv)
print(len(X_tr), len(X_va), len(X_te), "| default rate:", [round(float(v.mean()), 3) for v in (y_tr, y_va, y_te)])
```
<!--output-->
```text
18000 6000 6000 | default rate: [0.221, 0.221, 0.221]
```

The **baselines** (book, section 1.4) set the score to beat: always predict the proportion of defaults, apply a **simple rule** ("default if at least one month late on the latest statement"), and a standardized **logistic regression**.

```python
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def scores(name, p):
    return {"model": name, "AUC": roc_auc_score(y_va, p), "average prec.": average_precision_score(y_va, p), "Brier": brier_score_loss(y_va, np.clip(p, 0, 1))}

dummy = DummyClassifier(strategy="prior").fit(X_tr, y_tr)
logit = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)).fit(X_tr, y_tr)
refs = pd.DataFrame([scores("always the proportion", dummy.predict_proba(X_va)[:, 1]),
                     scores("rule: ≥ 1 month late", (X_va["pay_1"] >= 1).astype(float)),
                     scores("logistic regression", logit.predict_proba(X_va)[:, 1])])
print(refs.round(4).to_string(index=False))
```
<!--output-->
```text
                model    AUC  average prec.  Brier
always the proportion 0.5000         0.2212 0.1723
 rule: ≥ 1 month late 0.6793         0.3602 0.2222
  logistic regression 0.7242         0.4978 0.1455
```

The one-line rule already gets an AUC of 0.68; logistic regression reaches 0.72. Any more complex model will have to **justify its extra complexity** with a measured gain.

### P.5 Step 4: features that speak to the business

The book (section 4.2) reminds us that good features are often worth more than a more complex model. Here, **business reasoning** suggests three families:

- the **utilization rate** of the limit: bill divided by credit limit;
- the **repayment rate**: payment divided by the month's bill;
- **summaries of the late payment history**: number of months late, maximum delay, mean delay.

We write them in a **stateless** function (it learns nothing from the data, so there is no risk of leakage), and apply it in the same way to each set.

```python
def add_features(X):
    X = X.copy()
    for k in range(1, 7):
        X[f"util_{k}"] = X[f"bill_amt{k}"] / X["limit_bal"]
        X[f"payment_ratio_{k}"] = X[f"pay_amt{k}"] / (X[f"bill_amt{k}"].abs() + 1)
    delays = [f"pay_{k}" for k in range(1, 7)]
    X["months_late"] = (X[delays] > 0).sum(axis=1)
    X["max_delay"], X["mean_delay"] = X[delays].max(axis=1), X[delays].mean(axis=1)
    X["education"] = X["education"].replace({0: 4, 5: 4, 6: 4})
    X["marriage"] = X["marriage"].replace({0: 3})
    return X

F_tr, F_va = add_features(X_tr), add_features(X_va)
logit_f = make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)).fit(F_tr, y_tr)
print(pd.DataFrame([scores("logistic, raw variables", logit.predict_proba(X_va)[:, 1]),
                    scores("logistic, business features", logit_f.predict_proba(F_va)[:, 1])]).round(4).to_string(index=False))
```
<!--output-->
```text
                      model    AUC  average prec.  Brier
    logistic, raw variables 0.7242         0.4978 0.1455
logistic, business features 0.7525         0.5046 0.1412
```

The **linear** model gains about 0.03 of AUC (0.724 → 0.753); the average precision improves little (0.498 → 0.505). The business features summarize the history in a form that a linear model can use more directly, but most of the signal was already in `pay_1`.

### P.6 Step 5: compare models, with their uncertainty

We compare three families (book, chapter 2) with a **repeated 5-fold cross-validation** on the training set: the same splits for all the models, so that the scores can be compared **fold by fold** (paired comparison, section 1.4).

```python
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.model_selection import RepeatedStratifiedKFold, cross_val_score

cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=2, random_state=0)
models = {
    "logistic": make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)),
    "random forest": RandomForestClassifier(100, min_samples_leaf=5, random_state=0, n_jobs=2),
    "boosting": HistGradientBoostingClassifier(random_state=0),
}
cv_scores = {name: cross_val_score(m, F_tr, y_tr, cv=cv, scoring="average_precision") for name, m in models.items()}
tab = pd.DataFrame({n: [s.mean(), s.std(ddof=1)] for n, s in cv_scores.items()}, index=["mean", "std across folds"]).T
print(tab.round(4).to_string())
```
<!--output-->
```text
                 mean  std across folds
logistic       0.5125            0.0107
random forest  0.5538            0.0119
boosting       0.5585            0.0128
```

The scores of the folds are **correlated** (the training sets overlap): a naive Student's t-test on their difference would be too optimistic. We use the **Nadeau-Bengio correction** (book, section 1.4.2), which inflates the variance by replacing the factor $\frac1k$ with $\frac1k+\frac{n_{test}}{n_{train}}$:

```python
from scipy import stats

def corrected_difference(a, b, test_over_train=0.25):
    diff = np.asarray(a) - np.asarray(b)
    k = len(diff)
    t = diff.mean() / np.sqrt((1 / k + test_over_train) * diff.var(ddof=1))
    return diff.mean(), 2 * stats.t.sf(abs(t), k - 1)

for a, b in [("boosting", "logistic"), ("random forest", "logistic"), ("boosting", "random forest")]:
    gap, p = corrected_difference(cv_scores[a], cv_scores[b])
    print(f"{a:14s} - {b:14s}: difference in average precision = {gap:+.4f}   corrected p = {p:.4f}")
```
<!--output-->
```text
boosting       - logistic      : difference in average precision = +0.0460   corrected p = 0.0000
random forest  - logistic      : difference in average precision = +0.0413   corrected p = 0.0000
boosting       - random forest : difference in average precision = +0.0048   corrected p = 0.0639
```

How to read it: boosting and the forest beat logistic regression by about 0.04 to 0.05 of average precision, a difference **clearly larger than the noise** of the folds (corrected p close to 0). By contrast, the advantage of boosting over the forest (0.005) is **too small to be established**: the corrected p-value (0.064) does not pass the 5% threshold. We will keep boosting because it trains quickly and lends itself better to tuning, not because it has been proven better.

### P.7 Step 6: tune the boosting model on a limited budget

**Tuning** is an optimization: we do it **on the training set only**, with cross-validation, never on the test set (section 1.5). A budget of **20 trials** with Optuna explores the depth, the learning rate and the regularization of a LightGBM boosting model.

```python
import lightgbm as lgb
import optuna
from sklearn.model_selection import StratifiedKFold

optuna.logging.set_verbosity(optuna.logging.WARNING)
cv3 = StratifiedKFold(n_splits=3, shuffle=True, random_state=1)

def objective(trial):
    params = dict(n_estimators=300, learning_rate=trial.suggest_float("learning_rate", 0.01, 0.2, log=True),
                  num_leaves=trial.suggest_int("num_leaves", 4, 64, log=True), min_child_samples=trial.suggest_int("min_child_samples", 10, 200, log=True),
                  reg_lambda=trial.suggest_float("reg_lambda", 1e-3, 30, log=True), subsample=0.8, subsample_freq=1,
                  colsample_bytree=trial.suggest_float("colsample_bytree", 0.4, 1.0), random_state=0, n_jobs=2, verbose=-1)
    return cross_val_score(lgb.LGBMClassifier(**params), F_tr, y_tr, cv=cv3, scoring="average_precision").mean()

study = optuna.create_study(direction="maximize", sampler=optuna.samplers.TPESampler(seed=0))
study.optimize(objective, n_trials=20)
print("best average precision in cross-validation:", round(study.best_value, 4))
print({k: round(v, 4) if isinstance(v, float) else v for k, v in study.best_params.items()})
```
<!--output-->
```text
best average precision in cross-validation: 0.5648
{'learning_rate': 0.0349, 'num_leaves': 10, 'min_child_samples': 32, 'reg_lambda': 0.0018, 'colsample_bytree': 0.9249}
```

```python
base = cross_val_score(lgb.LGBMClassifier(n_estimators=300, random_state=0, n_jobs=2, verbose=-1), F_tr, y_tr, cv=cv3, scoring="average_precision").mean()
print(f"default LightGBM: {base:.4f}  |  tuned: {study.best_value:.4f}  |  gain: {study.best_value - base:+.4f}")
```
<!--output-->
```text
default LightGBM: 0.5383  |  tuned: 0.5648  |  gain: +0.0265
```

Tuning brings **+0.027 of average precision** (0.538 → 0.565, about 5% better): a real but modest gain, obtained with only 20 trials. Note that the best cross-validation score is **slightly optimistic** (we kept the maximum of 20 trials): this is one of the reasons why we keep a test set intact.

### P.8 Step 7: choose a threshold, based on the costs

We fit the tuned model on the training set and look at the ranking on the **validation** set. To decide **whom to contact**, we need a **threshold**. With our costs (5 for a missed default, 1 for an unnecessary reminder), contacting a customer pays off as soon as their probability of default exceeds $\frac{1}{1+5}\approx 0.167$ (book, section 5.1.7). We check this on the validation set by scanning the thresholds.

```python
model = lgb.LGBMClassifier(n_estimators=300, **{**study.best_params}, subsample=0.8, subsample_freq=1, random_state=0, n_jobs=2, verbose=-1).fit(F_tr, y_tr)
p_va = model.predict_proba(F_va)[:, 1]
cost = lambda threshold, y, p: 5 * np.sum((p < threshold) & (y == 1)) + 1 * np.sum((p >= threshold) & (y == 0))
thresholds = np.linspace(0.05, 0.6, 56)
costs = np.array([cost(s, y_va.to_numpy(), p_va) for s in thresholds])
t_opt = thresholds[costs.argmin()]
print(f"theoretical threshold 1/6 = {1/6:.3f} | threshold that minimizes the cost on the validation set = {t_opt:.2f}")
print(f"cost at this threshold: {costs.min():.0f} | cost of \"contact nobody\": {5 * y_va.sum()} | cost of \"contact everybody\": {(y_va == 0).sum()}")
print(f"at this threshold: {np.mean(p_va >= t_opt):.1%} of customers contacted, {np.mean(p_va[y_va == 1] >= t_opt):.1%} of defaults caught")
nearby = [round(float(t_opt) - 0.05, 2), round(float(t_opt), 2), round(float(t_opt) + 0.05, 2)]
print("costs at the thresholds", nearby, ":", [int(cost(s, y_va.to_numpy(), p_va)) for s in nearby])
print(f"validation AUC of the tuned model: {roc_auc_score(y_va, p_va):.4f}")
```
<!--output-->
```text
theoretical threshold 1/6 = 0.167 | threshold that minimizes the cost on the validation set = 0.17
cost at this threshold: 3205 | cost of "contact nobody": 6635 | cost of "contact everybody": 4673
at this threshold: 41.5% of customers contacted, 74.4% of defaults caught
costs at the thresholds [0.12, 0.17, 0.22] : [3342, 3205, 3392]
validation AUC of the tuned model: 0.7873
```

The threshold that minimizes the cost on the validation set (0.17) coincides with the theoretical threshold (1/6), which is reassuring: it is a sign that the probabilities are right. Contacting customers according to the model divides the cost by more than two compared with contacting nobody (3,205 against 6,635) and cuts it by about a third compared with contacting everybody (4,673). The costs at the neighboring thresholds (0.12 and 0.22: 3,342 and 3,392, against 3,205) show that the curve is fairly flat around the optimum (+4% to +6%): a threshold chosen **from the costs** is better than a 0.5 taken out of habit, but its exact value matters little.

### P.9 Step 8: are the probabilities reliable?

The theoretical threshold $\frac16$ is valid only if the **probabilities are calibrated** (book, section 5.2). Let us check with a **reliability diagnostic**: we group the customers by predicted probability and compare with the observed frequency.

```python
from sklearn.calibration import calibration_curve

frac, avg = calibration_curve(y_va, p_va, n_bins=8, strategy="quantile")
print(pd.DataFrame({"mean predicted probability": avg, "observed frequency": frac}).round(3).to_string(index=False))
```
<!--output-->
```text
 mean predicted probability  observed frequency
                      0.041               0.052
                      0.068               0.075
                      0.098               0.091
                      0.131               0.131
                      0.164               0.167
                      0.224               0.235
                      0.355               0.349
                      0.660               0.671
```

The predicted probabilities and the observed frequencies are close in all eight groups (for example 0.164 predicted against 0.167 observed near the threshold of 0.17): the model is **well calibrated**. This is partly because we trained it **without weighting the classes or resampling**: these techniques distort the probabilities (book, section 5.2). If the model had not been calibrated, we would have applied an **isotonic regression** or Platt's method, **inside the cross-validation**.

### P.10 Step 9: evaluate only once on the test set

The model is frozen: features, hyperparameters, threshold. We **fit it on training + validation together** and evaluate it **only once** on the test set. To express the uncertainty, we compute a **bootstrap confidence interval** by resampling the test set (book, section 1.4).

```python
F_tv, F_te = add_features(X_tv), add_features(X_te)
final = lgb.LGBMClassifier(n_estimators=300, **study.best_params, subsample=0.8, subsample_freq=1, random_state=0, n_jobs=2, verbose=-1).fit(F_tv, y_tv)
p_te = final.predict_proba(F_te)[:, 1]
rng = np.random.default_rng(7)
boot = []
for _ in range(500):
    i = rng.integers(0, len(y_te), len(y_te))
    boot.append((roc_auc_score(y_te.iloc[i], p_te[i]), average_precision_score(y_te.iloc[i], p_te[i])))
boot = np.array(boot)
for j, name in enumerate(["AUC", "average precision"]):
    print(f"{name:18s}: {[roc_auc_score, average_precision_score][j](y_te, p_te):.4f}   bootstrap 95% CI [{np.percentile(boot[:, j], 2.5):.4f}, {np.percentile(boot[:, j], 97.5):.4f}]")
print(f"cost at threshold {t_opt:.2f}: {cost(t_opt, y_te.to_numpy(), p_te):.0f}  (baseline \"contact nobody\": {5 * y_te.sum()})")
```
<!--output-->
```text
AUC               : 0.7822   bootstrap 95% CI [0.7680, 0.7972]
average precision : 0.5604   bootstrap 95% CI [0.5343, 0.5887]
cost at threshold 0.17: 3353  (baseline "contact nobody": 6635)
```

The AUC on the test set (0.782) is close to the one measured in validation (line "validation AUC" of step P.8): there is no sign of overfitting to the validation set. Above all, the **confidence interval** reminds us of the uncertainty: it extends about ±0.015, so differences in AUC of a few thousandths between two models would be noise. Finally, the cost at the chosen threshold (3,353) is still about half that of "contact nobody" (6,635).

### P.11 Step 10: understand, then check fairness

**Why** these predictions? Two tools (book, section 5.3): **permutation importance** (global, computed on the test set) and **SHAP values** (global and local).

```python
from sklearn.inspection import permutation_importance

pi = permutation_importance(final, F_te, y_te, scoring="average_precision", n_repeats=5, random_state=0, n_jobs=2)
imp = pd.Series(pi.importances_mean, index=F_te.columns).sort_values(ascending=False)
print(imp.head(8).round(4).to_string())
```
<!--output-->
```text
pay_1          0.0973
max_delay      0.0310
bill_amt1      0.0145
months_late    0.0124
mean_delay     0.0079
pay_amt1       0.0047
limit_bal      0.0040
pay_amt2       0.0037
```

```python
import shap

sample = F_te.sample(500, random_state=0)
values = shap.TreeExplainer(final).shap_values(sample)
values = values[1] if isinstance(values, list) else values
mean_abs = pd.Series(np.abs(values).mean(axis=0), index=F_te.columns).sort_values(ascending=False)
print(mean_abs.head(8).round(3).to_string())
```
<!--output-->
```text
pay_1          0.289
max_delay      0.289
months_late    0.157
bill_amt1      0.124
util_2         0.106
pay_amt2       0.097
limit_bal      0.095
pay_amt1       0.085
```

Both methods put the **late payment history** first: `pay_1` (the September status) and `max_delay`. `months_late` comes third for SHAP and fourth by permutation, just behind `bill_amt1`; the amounts of the bills and payments follow. This is what the business would expect; `pay_1` is far ahead of the others in the permutation importance (0.097 against 0.031 for the next one). Importance **is not causation**: "a late payment in September raises the risk" describes what the model uses, not what would happen if we intervened on the late payment.

**Fairness.** The dataset contains **sensitive** attributes (sex, age, marital status). Even if they are not the model's main source of information, we must **check** whether it treats the groups comparably (book, section 5.4). We did not remove them from the model; we measure three indicators per group, at the chosen threshold: the **share of customers contacted**, the **share of defaults caught** (recall) and the **rate of unnecessary reminders**.

```python
def by_group(var, groups):
    rows = []
    for g, idx in groups.items():
        y_g, p_g = y_te[idx].to_numpy(), p_te[idx.to_numpy()]
        sel = p_g >= t_opt
        rows.append({var: g, "customers": len(y_g), "default rate": y_g.mean(), "contacted": sel.mean(),
                     "defaults caught": sel[y_g == 1].mean(), "unnecessary": sel[y_g == 0].mean()})
    return pd.DataFrame(rows)

sex = X_te["sex"].map({1: "man", 2: "woman"})
print(by_group("sex", {g: sex == g for g in ["man", "woman"]}).round(3).to_string(index=False))
bracket = pd.cut(X_te["age"], [0, 29, 39, 49, 120], labels=["< 30", "30-39", "40-49", "50 +"])
print(by_group("age", {g: bracket == g for g in bracket.cat.categories}).round(3).to_string(index=False))
```
<!--output-->
```text
  sex  customers  default rate  contacted  defaults caught  unnecessary
  man       2402         0.234      0.463            0.754        0.374
woman       3598         0.213      0.402            0.718        0.316
  age  customers  default rate  contacted  defaults caught  unnecessary
 < 30       1912         0.223      0.439            0.754        0.348
30-39       2198         0.206      0.392            0.717        0.308
40-49       1341         0.233      0.434            0.721        0.347
 50 +        549         0.246      0.497            0.748        0.415
```

Reading the figures. Men are contacted more often than women (46% against 40%), which goes with a higher default rate (23% against 21%); their recall is a little higher (75% against 72%), but they also receive more unnecessary reminders (37% against 32%). By age, the group aged 50 and over is contacted the most (50%) and receives the most unnecessary reminders (42%), but it has only 549 customers: its rates are not very precise.

> ⚠️ **Read with care.** Differences in rates **do not prove** discrimination, and their absence does not prove fairness: the groups have different base rates of default, and the fairness criteria (parity, equal opportunity, calibration) **cannot all be met at the same time** when these rates differ (book, section 5.4). A table like this one is there to **open the discussion** with the lawyers and the business side: which differences are acceptable? Which criterion comes first? Is it lawful to use age or sex in this context? These are not questions that the model can settle alone.

### P.12 Step 11: the report

As in the earlier volumes, the report is **generated from the results already computed**, without a single number copied by hand.

```python
def fmt(x, d=1):
    return f"{x:,.{d}f}"

ci_auc = np.percentile(boot[:, 0], [2.5, 97.5])
report = f"""REPORT: DEFAULT RISK MODEL
{"=" * 60}
Data: {fmt(len(d), 0)} customers, default rate {fmt(100 * d['default'].mean())}%. Split 60/20/20, fixed seed.

1. Baselines (validation)
   - rule "at least 1 month late": AUC {fmt(roc_auc_score(y_va, (X_va['pay_1'] >= 1).astype(float)), 3)}
   - logistic regression         : AUC {fmt(roc_auc_score(y_va, logit.predict_proba(X_va)[:, 1]), 3)}

2. Chosen model: boosting (LightGBM) on business features, tuned hyperparameters (20 trials)
   - test, a single evaluation: AUC {fmt(roc_auc_score(y_te, p_te), 3)} (95% CI: {fmt(ci_auc[0], 3)} to {fmt(ci_auc[1], 3)})
   - contact threshold {fmt(t_opt, 2)} (cost of a missed default = 5, unnecessary reminder = 1): {fmt(100 * np.mean(p_te >= t_opt))}% of customers contacted,
     {fmt(100 * np.mean(p_te[y_te == 1] >= t_opt))}% of defaults caught

3. Limits
   - a single lender, a single period, no date per customer: no out-of-time test;
   - assumed costs of the errors, to be confirmed with the business side;
   - importance and SHAP values describe the model, not causes;
   - fairness indicators computed for sex and age: a matter for discussion, not a conclusion.
"""
print(report)
```
<!--output-->
```text
REPORT: DEFAULT RISK MODEL
============================================================
Data: 30,000 customers, default rate 22.1%. Split 60/20/20, fixed seed.

1. Baselines (validation)
   - rule "at least 1 month late": AUC 0.679
   - logistic regression         : AUC 0.724

2. Chosen model: boosting (LightGBM) on business features, tuned hyperparameters (20 trials)
   - test, a single evaluation: AUC 0.782 (95% CI: 0.768 to 0.797)
   - contact threshold 0.17 (cost of a missed default = 5, unnecessary reminder = 1): 42.6% of customers contacted,
     73.3% of defaults caught

3. Limits
   - a single lender, a single period, no date per customer: no out-of-time test;
   - assumed costs of the errors, to be confirmed with the business side;
   - importance and SHAP values describe the model, not causes;
   - fairness indicators computed for sex and age: a matter for discussion, not a conclusion.
```

> ✅ **Key takeaways.** A solid machine learning project means: **framing** the decision and the costs, **auditing** the data, setting **baselines**, splitting correctly and **touching the test set only once**, **comparing models with their uncertainty**, **choosing the threshold** from the costs, **checking the calibration**, **explaining** and **checking fairness**, then **reporting** the limits. The model itself is only one part of these eleven steps.

### P.13 The limits of the study

- **No time-based split.** The dataset has no date per customer: we cannot check that the model holds up over time (data drift, a change in credit policy). In production, this check is essential.
- **A single lender and a single period.** Performance does not carry over automatically to another country or another year.
- **The costs are an assumption.** The optimal threshold depends entirely on the 5:1 ratio set when we framed the problem; a **sensitivity** analysis of this ratio would be the natural next step.
- **To predict is not to explain, nor to decide.** A risk model does not say **which action** would reduce defaults; for that, we need experiments (Volume II, chapters 7 and 8).
- **The decisions affect people.** Sending a reminder, lowering a limit or refusing credit has consequences: documentation, a right to appeal, monitoring of fairness and human oversight are part of the project.

## Self-assessment

**How to use it.** Answer out loud or in writing **before** reading the solution, in one or two sentences. The sections to reread are given in the answers. Thirty-five correct answers out of forty are the sign of a volume well learned; questions 33 to 40 are about the optional chapters (6 to 9) and count only if you have read them.

### The workflow (chapter 1)

1. Why is the error measured on the training data a poor indicator of future performance?
2. What is "data leakage"? Give two typical forms.
3. With a 5-fold cross-validation on 1,000 observations, how many observations are used for training and for evaluation in each fold, and how many models do we fit?
4. Why is the standard deviation of the fold scores not a valid error bar for the performance of the model?
5. How does the expected squared error of a model decompose? What happens when we increase the complexity?
6. A model gets an AUC of 0.99 in training and 0.80 in validation. What is your diagnosis, and what do you try?
7. Why do we always compare with a simple baseline, and why do we open the test set only once?

### Supervised models (chapter 2)

8. Why do we minimize a "logistic" loss rather than the classification error rate?
9. What is the Gini impurity of a node containing 30 customers who churned and 70 who did not?
10. What is the variance of the mean of $B=100$ predictors with variance $\sigma^2=1$ and correlation $\rho=0.3$? What does this result show about random forests?
11. What does each new tree "learn" in gradient boosting?
12. Why is the "impurity" importance of a forest misleading? What do we prefer to it?
13. What is the role of the learning rate in boosting, and what is early stopping for?
14. Which models require features on the same scale, and which ones do without?

### Unsupervised learning (chapter 3)

15. How do you validate a clustering when you have no labels?
16. For a point, the mean distance to the other points of its cluster is 2 and the mean distance to the nearest neighboring cluster is 5. What is its silhouette?
17. Why do we standardize the variables before k-means?
18. PCA keeps 70% of the variance with its first three components. What is the relative reconstruction error?
19. What must you never read on a t-SNE or UMAP map?

### Features and imbalance (chapter 4)

20. Why is a naively computed target encoding misleading, and how do you fix it?
21. Do trees need scaling? And penalized logistic regression?
22. What is an "MNAR" missing value? What should you do?
23. An unnecessary reminder costs \$1 and a missed default \$5. From what probability of default do we contact the customer?
24. What effect do class weights and resampling have on the predicted probabilities and on the ranking of the customers?
25. Why should you never apply SMOTE before cross-validation?

### Evaluation, calibration, interpretability (chapter 5)

26. A confusion matrix gives TP = 40, FP = 60, FN = 10, TN = 890. Compute the accuracy, the precision, the recall and $F_1$.
27. What is the probabilistic interpretation of the AUC?
28. Why is the average precision more informative than the AUC when the positive class is rare?
29. What is a calibrated model? How do we check calibration, and how do we repair it?
30. Compute the Brier score of the predictions 0.9, 0.2, 0.7 for the labels 1, 0, 0.
31. What does the efficiency property of Shapley values guarantee? Does SHAP establish causes?
32. Name three fairness criteria. Can we meet them all?

### The optional chapters (6 to 9)

33. A fraud detector shows an accuracy of 99.19% on data where 0.81% of the orders are fraudulent. What is this 99.19% worth?
34. In an isolation forest, what is the anomaly score when the mean path length of a point equals $c(n)$?
35. Three customers buy product A, four buy product B, and two customers buy both. What is their cosine similarity?
36. A ranking lists products with relevances (1, 0, 1). Compute its NDCG@3.
37. Why is popularity so hard to beat in recommendation?
38. When can semi-supervised learning do harm?
39. What is the pitfall of a labeled dataset built by active learning?
40. An agent updates $Q(s,a)=2$ with $\alpha=0.5$, a reward of 1, $\gamma=0.9$ and $\max_{a'}Q(s',a')=4$. What is the new value? Why is a bandit not an A/B test?

## Solutions to the questions

For the numerical questions, let us **compute** rather than trust our memory.

```python
import numpy as np

print("Q3  folds of 1000/5:", 1000 * 4 // 5, "for training,", 1000 // 5, "for evaluation, 5 models")
print("Q9  Gini =", round(1 - (0.3**2 + 0.7**2), 3))
rho, sigma2, B = 0.3, 1.0, 100
print("Q10 variance of the mean =", round(rho * sigma2 + (1 - rho) * sigma2 / B, 4))
print("Q16 silhouette =", round((5 - 2) / max(2, 5), 3))
print("Q18 relative reconstruction error =", round(1 - 0.70, 2))
print("Q23 threshold = 1 / (1 + 5) =", round(1 / 6, 4))
TP, FP, FN, TN = 40, 60, 10, 890
prec, rec = TP / (TP + FP), TP / (TP + FN)
print("Q26 accuracy", (TP + TN) / (TP + FP + FN + TN), "| precision", prec, "| recall", rec, "| F1", round(2 * prec * rec / (prec + rec), 4))
print("Q30 Brier =", round(np.mean((np.array([0.9, 0.2, 0.7]) - np.array([1, 0, 0])) ** 2), 4))
print("Q34 score = 2^(-1) =", 2 ** -1)
print("Q35 cosine =", round(2 / np.sqrt(3 * 4), 4))
dcg = lambda rel: sum(r / np.log2(i + 2) for i, r in enumerate(rel))
print("Q36 NDCG@3 =", round(dcg([1, 0, 1]) / dcg([1, 1, 0]), 4))
print("Q40 new value of Q =", 2 + 0.5 * (1 + 0.9 * 4 - 2))
```
<!--output-->
```text
Q3  folds of 1000/5: 800 for training, 200 for evaluation, 5 models
Q9  Gini = 0.42
Q10 variance of the mean = 0.307
Q16 silhouette = 0.6
Q18 relative reconstruction error = 0.3
Q23 threshold = 1 / (1 + 5) = 0.1667
Q26 accuracy 0.93 | precision 0.4 | recall 0.8 | F1 0.5333
Q30 Brier = 0.18
Q34 score = 2^(-1) = 0.5
Q35 cosine = 0.5774
Q36 NDCG@3 = 0.9197
Q40 new value of Q = 3.3
```

**1.** The model was fitted to explain **these** data well: it also follows their noise. The training error is therefore, on average, **too optimistic**; we must measure on data that the fit has not seen. (1.1)

**2.** Information that **would not be available at prediction time** slips into the training. Typical forms: a variable computed **after** the prediction date (for example, the orders of the following three months used to predict churn); a preprocessing step (imputation, scaling, feature selection, target encoding) **fitted on all the data before** the split. The result is a flattering score that collapses in production. (1.1, 1.2)

**3.** 800 observations for training and 200 for evaluation in each fold, and **5 models** fitted (code above). (1.2.2)

**4.** The training sets of two folds **overlap heavily**: the scores are not independent, and the standard deviation across folds (or the "standard error" we would draw from it) **does not measure** the real uncertainty about the performance; it can be too small or too large. To compare two models, we use paired differences with a correction (corrected $t$ test), or a bootstrap. (1.2.4, 1.4.2)

**5.** $E[(y-\hat f)^2]=\text{noise}+\text{bias}^2+\text{variance}$. When the complexity increases, the bias goes down and the variance goes up: the validation error draws a U-shaped curve, whose minimum is the right tradeoff. (1.3)

**6.** A large gap between training and validation is the sign of **overfitting** (the variance is too high). Remedies: simplify the model (depth, regularization), **more data**, fewer features, early stopping, averaging models (forests). A learning curve confirms the diagnosis. (1.3)

**7.** The baseline (predict the majority class, a business rule, a simple model) gives **the score to beat**: a sophisticated model that does not beat it is useless. The test set is used only **once**, at the end, because each look that influences a decision turns it into a validation set, and its score becomes optimistic. (1.4.1, 1.4.4)

**8.** The error rate is **neither convex nor differentiable**: we do not know how to optimize it efficiently. The logistic loss is a **convex**, differentiable **surrogate**, which bounds the error from above (up to a constant factor) and provides **probabilities**. (2.1)

**9.** $1-(0.3^2+0.7^2)=0.42$ (code above). A pure node scores 0; the maximum for two classes is 0.5. (2.2.2)

**10.** $\rho\sigma^2+\frac{1-\rho}{B}\sigma^2=0.3+0.007=0.307$. Averaging many trees removes almost all of the "individual" variance, but **not** the common part $\rho\sigma^2$: hence the idea of **decorrelating** the trees (a random subset of features at each split). (2.3.2, 2.3.3)

**11.** It fits the **pseudo-residual**, that is, the negative gradient of the loss with respect to the current predictions: for the squared loss, these are the ordinary residuals. Boosting is a gradient descent **in the space of functions**. (2.4)

**12.** Impurity importance **favors continuous variables and those with many categories** (they offer more possible splits) and is computed on the training data. We prefer **permutation** importance on unseen data, or SHAP. (2.3.6, 5.3.2)

**13.** A small learning rate makes each tree less influential: the model learns more **slowly** but generalizes better, at the price of more trees. **Early stopping** stops adding trees when the validation error no longer improves, which sets the number of trees automatically. (2.4)

**14.** Scaling is required by models based on **distances** (k-NN, SVM, k-means), models with a **penalty** (Ridge, Lasso) and gradient descent. **Trees** and their ensembles do without, because they only compare the order of the values. (2.1, 4.1)

**15.** With **several tests that agree**: internal criteria (silhouette, Calinski-Harabasz, Davies-Bouldin), comparison with a **reference without structure**, **stability** under subsampling, and, if a truth is available, external indices (adjusted Rand index, normalized mutual information). Never with a single figure. (3.1)

**16.** $s=\frac{b-a}{\max(a,b)}=\frac{5-2}{5}=0.6$: the point sits well in its cluster. A silhouette close to 0 signals a point on the border, a negative value a point that is probably in the wrong cluster. (3.1.2)

**17.** K-means uses **distances**: a variable in dollars crushes a variable between 0 and 1. In our study, the adjusted Rand index goes from 0.49 with standardized variables to 0.08 without standardization. (3.1.6)

**18.** $1-0.70=0.30$: the relative reconstruction error is the variance **not** kept (Eckart-Young theorem). (3.2)

**19.** The **distances between clusters**, the **size** of the clusters and their fine shapes. These projections preserve the local neighborhood, not the global geometry. (3.4)

**20.** Replacing a category with the mean of the target computed **on its own rows** lets the target leak: on a code that is nothing but noise, we get an AUC of 0.678 in training and 0.510 on the test set. Remedy: compute the encoding **out-of-fold**, with smoothing, inside the pipeline. (4.1)

**21.** Trees, **no**. Penalized logistic regression, **yes**: the penalty depends on the scale of the coefficients, hence on that of the variables. (4.1, 2.1)

**22.** A value that is missing **not at random**: the probability of being missing depends on the value itself (for example, unhappy customers answer the satisfaction survey less often). We add a **missing-value indicator**, impute only inside the pipeline, and admit that imputation does not recover the lost information. (4.1)

**23.** $\frac{c_{FP}}{c_{FP}+c_{FN}}=\frac{1}{1+5}\approx0.167$: we contact the customer as soon as the probability of default exceeds about 17%, far from the 0.5 threshold taken out of habit. (4.3.5)

**24.** They **shift the probabilities** (which become too high for the rare class) and move the right threshold, but in general they **do not improve the ranking** of the customers. If we need probabilities, we recalibrate; if we need a ranking, they are rarely useful. (4.3.2, 5.2)

**25.** The synthetic points are created from points that will end up **in the evaluation folds**: we evaluate on points that look like copies of the training set, and the score becomes absurd (up to 0.999 of average precision). Resampling must be done on the training folds only, inside a pipeline. (4.5)

**26.** Accuracy $=\frac{40+890}{1000}=0.93$; precision $=\frac{40}{100}=0.4$; recall $=\frac{40}{50}=0.8$; $F_1=\frac{2\times0.4\times0.8}{1.2}\approx0.533$ (code above). An accuracy of 93% hides a precision of 40%: only 5% of the cases are positive. (5.1.2)

**27.** The AUC is the **probability that a positive customer drawn at random gets a higher score than a negative customer** drawn at random (0.5: no ranking power). It is linked to the Mann-Whitney statistic. (5.1.4)

**28.** The AUC is insensitive to the prevalence and can stay high while almost all the alerts are false; the **average precision** measures what we get in the useful region (the top ranks), and its reference level is the prevalence. On our credit data, a random ranking gives an average precision of 0.22 (the prevalence), and our model reaches 0.56. (5.1.5)

**29.** A model is **calibrated** when, among the customers to whom it gives 30%, about 30% have the event. We check it with a **reliability diagram** (and the calibration error), and repair it with **Platt's** method (a logistic regression on the score) or **isotonic regression**, on a set separate from the one used for the fit. (5.2)

**30.** $\frac{(0.9-1)^2+(0.2-0)^2+(0.7-0)^2}{3}=\frac{0.01+0.04+0.49}{3}=0.18$ (code above). The lower, the better; 0 would be perfect. (5.1.6)

**31.** **Efficiency**: the contributions of the features add up **exactly** to the difference between the customer's prediction and the mean prediction. But SHAP **describes the model**, not the world: a large contribution does not say that acting on the variable would change the outcome. (5.3.5, 5.3.7)

**32.** For example **demographic parity** (same rate of positive decisions in each group), **equal opportunity** (same recall), **predictive parity** (same precision) or **calibration by group**. When the base rates differ between groups, we **cannot** meet them all at the same time (impossibility result): we have to choose, and justify the choice. (5.4)

**33.** It is worth **nothing**: a detector that never flags anything gets 99.19%. We judge a detector by the **average precision**, the **recall at a fixed alert budget** or the precision@k, never by the accuracy. (6.1)

**34.** $s=2^{-E[h]/c(n)}=2^{-1}=0.5$: a point of average difficulty to isolate, neither clearly abnormal ($s$ close to 1) nor clearly normal ($s$ below 0.5). (6.3.2)

**35.** $\cos=\frac{n_{AB}}{\sqrt{n_An_B}}=\frac{2}{\sqrt{3\times4}}\approx0.577$. (7.1)

**36.** $\text{DCG}=\frac1{\log_22}+0+\frac1{\log_24}=1.5$; the ideal ranking (1, 1, 0) gives $1+\frac1{\log_23}\approx1.631$; NDCG@3 $\approx0.920$ (code above). (7.4.1)

**37.** In a catalog, a few products attract a large share of the purchases: recommending the **best sellers** already pleases many people, and personalization adds only a few points, which can be measured only with a rigorous protocol. (7.1, 7.4)

**38.** When the **assumptions** that turn unlabeled data into useful information are **violated**: classes that overlap, a graph where neighbors do not share the same label (for example the shop's customers: 80.5% of neighbors with the same label against 75.9% by chance), or labels that are not representative. (8.1, 8.2)

**39.** The labeled set is **not representative**: we labeled mostly ambiguous or rare cases (38% of churners against 14% in reality), and the model's probabilities are **distorted** (0.078 predicted against 0.14 in reality). We need a test set drawn at random and, if necessary, a recalibration. (8.3)

**40.** $Q\leftarrow 2+0.5\,(1+0.9\times4-2)=3.3$ (code above). A **bandit** is meant to **earn while learning**: it gives more and more trials to what works (and pays a "regret"), whereas an A/B test is meant to **conclude** with a known power, and splits the trials equally. (9.2, 9.3.3)

## Your self-assessment grid

For each line: **I can explain it** / **I can do it** / **to review**.

| Skill | Where to work on it again |
|---|---|
| Frame a problem, split the data, avoid leakage | 1.1 |
| Validate by cross-validation and estimate its uncertainty | 1.2 |
| Diagnose bias, variance, overfitting | 1.3 |
| Compare with a baseline, compare two models | 1.4 |
| Tune hyperparameters without fooling yourself | 1.5 |
| Compute a tree, explain forests and boosting | 2.2, 2.3, 2.4 |
| Validate a clustering without labels | 3.1 |
| Choose a dimensionality reduction | 3.2 |
| Encode, scale, handle missing values | 4.1 |
| Create and select features | 4.2 |
| Handle imbalanced classes, choose a threshold from the costs | 4.3 |
| Choose and read metrics | 5.1 |
| Check and repair the calibration | 5.2 |
| Explain a model (permutation, PDP, LIME, SHAP) | 5.3 |
| Audit fairness, quantify the uncertainty | 5.4, 5.5 |
| Detect anomalies, recommend, learn with few labels, decide in sequence | 6, 7, 8, 9 |
| Carry out a machine learning project from start to finish | Volume project |
