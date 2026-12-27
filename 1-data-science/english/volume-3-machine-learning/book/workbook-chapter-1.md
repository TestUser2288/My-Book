# Chapter 1: The Machine Learning Workflow — exercises and applications

> 🧭 This workbook chapter goes with chapter 1 of the book (framing, cross-validation, bias-variance, experimental rigor, tuning). The **applications** go through, with all their code, the experiments of which the book shows only the results; the **exercises** let you work with the ideas by hand. Data: `data/customers_ml.csv` (12,000 simulated customers, see the book). Prerequisites: Python, pandas, scikit-learn.

## Setup

All the applications start from the same lines: load the customers, exclude the columns that are not input features, and set aside 25% of the customers for a final test that we will open only in application 1.7.

```python
import numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier

df = pd.read_csv("data/customers_ml.csv")
CATEG = ["city", "acquisition_channel", "device", "preferred_category"]
EXCLUDED = ["customer_id", "churn_90d", "spend_6m", "true_segment", "orders_after_target"]
NUM = [c for c in df.columns if c not in CATEG + EXCLUDED]
X = df[NUM + CATEG].copy()
X[CATEG] = X[CATEG].astype("category")
y = df["churn_90d"]
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, stratify=y, random_state=0)
print(X_tr.shape, X_te.shape, round(y_tr.mean(), 4))
```
<!--output-->
```text
(9000, 19) (3000, 19) 0.1404
```

Then the two models of the chapter: a logistic regression preceded by preprocessing (median imputation with a missing-value indicator, standardization, encoding of the categories) and a gradient boosting model that handles missing values and categories on its own.

```python
def logit_model(C=1.0):
    prep = ColumnTransformer([
        ("num", make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler()), NUM),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEG)])
    return make_pipeline(prep, LogisticRegression(C=C, max_iter=2000))

def hgb_model(**kw):
    return HistGradientBoostingClassifier(categorical_features="from_dtype", random_state=0, **kw)

cv5 = StratifiedKFold(5, shuffle=True, random_state=0)
for name, m in [("logistic regression", logit_model()), ("gradient boosting", hgb_model())]:
    print(name, cross_val_score(m, X_tr, y_tr, cv=cv5, scoring="roc_auc").mean().round(4))
```
<!--output-->
```text
logistic regression 0.8603
gradient boosting 0.8881
```

## Applications

### Application 1.1 — Detecting data leakage (section 1.1.6)

**Context.** The table contains a column `orders_after_target` (orders of the following three months). An intern has added it to the input features and announces a spectacular gain. You have to quantify it, understand why it is wrong, then study a second type of leakage: preprocessing done before the validation.

**Step 1: measure the "gain".**

```python
Xl = X_tr.copy()
Xl["orders_after_target"] = df.loc[X_tr.index, "orders_after_target"]
without = cross_val_score(hgb_model(), X_tr, y_tr, cv=5, scoring="roc_auc").mean()
with_ = cross_val_score(hgb_model(), Xl, y_tr, cv=5, scoring="roc_auc").mean()
print("without:", round(without, 4), "| with:", round(with_, 4), "| gap:", round(with_ - without, 4))
```
<!--output-->
```text
without: 0.8895 | with: 0.9221 | gap: 0.0325
```

**Step 2: look at the importance of the column** (loss of AUC when we shuffle its values, on a validation set).

```python
from sklearn.inspection import permutation_importance
a, b, ya, yb = train_test_split(Xl, y_tr, test_size=0.3, stratify=y_tr, random_state=1)
m = hgb_model().fit(a, ya)
pi = permutation_importance(m, b, yb, scoring="roc_auc", n_repeats=3, random_state=0)
print(pd.Series(pi.importances_mean, index=b.columns).sort_values(ascending=False).head(4).round(3))
```
<!--output-->
```text
orders_after_target     0.156
age                     0.047
recency_days            0.034
average_satisfaction    0.024
dtype: float64
```

**Step 3: the calendar audit.** We build the table "feature → known on December 31?": this is what settles the matter, not the numbers.

```python
audit = pd.DataFrame({"feature": ["recency_days", "support_tickets_12m", "average_satisfaction", "orders_after_target"],
                      "computed from": ["history up to 12/31", "tickets before 12/31", "surveys before 12/31", "orders from January to March"],
                      "known at t0?": ["yes", "yes", "yes", "NO"]})
print(audit.to_string(index=False))
```
<!--output-->
```text
             feature                computed from known at t0?
        recency_days          history up to 12/31          yes
 support_tickets_12m         tickets before 12/31          yes
average_satisfaction         surveys before 12/31          yes
 orders_after_target orders from January to March           NO
```

**Step 4: contamination through feature selection.** On 100 fictitious customers and 2,000 noise features, compare a selection made *before* the cross-validation with a selection made *inside* the pipeline, for 5 seeds.

```python
from sklearn.feature_selection import SelectKBest, f_classif
before, inside = [], []
for seed in range(5):
    rng = np.random.default_rng(seed)
    Xn, yn = rng.normal(size=(100, 2000)), rng.integers(0, 2, 100)
    cv = StratifiedKFold(5, shuffle=True, random_state=seed)
    Xs = SelectKBest(f_classif, k=10).fit_transform(Xn, yn)
    before.append(cross_val_score(LogisticRegression(max_iter=1000), Xs, yn, cv=cv, scoring="roc_auc").mean())
    pipe = make_pipeline(SelectKBest(f_classif, k=10), LogisticRegression(max_iter=1000))
    inside.append(cross_val_score(pipe, Xn, yn, cv=cv, scoring="roc_auc").mean())
print("before:", np.round(before, 3), "| inside the pipeline:", np.round(inside, 3))
```
<!--output-->
```text
before: [0.879 0.857 0.895 0.892 0.877] | inside the pipeline: [0.602 0.435 0.599 0.543 0.617]
```

**Your turn.** (a) Why does the "with" AUC not reach 1.0, even though the column is taken from the future? (b) What is the role of a `Pipeline` in the second experiment? (c) Give an example of temporal leakage in a sales forecasting project.

### Application 1.2 — The lottery of the single split (section 1.2.1)

**Goal.** Measure the variability of an estimate based on a single split, and see how it decreases with the size of the validation set.

```python
def split_auc(n, seed):
    sub = X_tr.sample(n, random_state=0)
    ys = y_tr.loc[sub.index]
    a, b, ya, yb = train_test_split(sub, ys, test_size=0.2, stratify=ys, random_state=seed)
    return roc_auc_score(yb, logit_model().fit(a, ya).predict_proba(b)[:, 1])

for n in (500, 2000, 6000):
    aucs = np.array([split_auc(n, s) for s in range(100)])
    print(f"n = {n:5d}: mean AUC {aucs.mean():.3f} | standard deviation {aucs.std():.3f} | min {aucs.min():.3f} | max {aucs.max():.3f}")
```
<!--output-->
```text
n =   500: mean AUC 0.872 | standard deviation 0.046 | min 0.748 | max 0.948
n =  2000: mean AUC 0.862 | standard deviation 0.025 | min 0.790 | max 0.914
n =  6000: mean AUC 0.864 | standard deviation 0.013 | min 0.830 | max 0.890
```

**Your turn.** The number of churners in the validation set is about $0.14\times0.2\,n$. Check that the standard deviation of the AUC decreases roughly like the inverse of the square root of this number. What do you conclude about the minimum size of a validation set?

### Application 1.3 — How many folds? (section 1.2.2)

**Goal.** Compare several values of $k$ by setting each cross-validation estimate against the true performance of the model (measured on customers left aside).

```python
results = {k: [] for k in (2, 5, 10, 20)}
truth = []
for r in range(10):
    sb = X_tr.sample(1000, random_state=100 + r)
    ys = y_tr.loc[sb.index]
    outside = X_tr.drop(sb.index)
    truth.append(roc_auc_score(y_tr.loc[outside.index], logit_model().fit(sb, ys).predict_proba(outside)[:, 1]))
    for k in results:
        cv = StratifiedKFold(k, shuffle=True, random_state=r)
        results[k].append(cross_val_score(logit_model(), sb, ys, cv=cv, scoring="roc_auc").mean())
print("true AUC:", round(np.mean(truth), 4))
for k, v in results.items():
    print(f"k = {k:2d}: estimate {np.mean(v):.4f} | bias {np.mean(v) - np.mean(truth):+.4f} | standard deviation {np.std(v):.4f}")
```
<!--output-->
```text
true AUC: 0.8441
k =  2: estimate 0.8335 | bias -0.0106 | standard deviation 0.0212
k =  5: estimate 0.8454 | bias +0.0013 | standard deviation 0.0139
k = 10: estimate 0.8455 | bias +0.0015 | standard deviation 0.0145
k = 20: estimate 0.8471 | bias +0.0030 | standard deviation 0.0133
```

**Your turn.** Add leave-one-out validation on 100 customers (`LeaveOneOut`): why is it impossible to measure an AUC per fold there, and how can you get around it (hint: `cross_val_predict`)?

### Application 1.4 — Validating a time series without cheating (section 1.2.3)

**Goal.** Show that a random cross-validation is misleading on a time series. We simulate a monthly series (trend, seasonality, correlated noise), build lagged features, and compare three estimates of the error.

```python
from sklearn.model_selection import KFold, TimeSeriesSplit
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error

rng = np.random.default_rng(7)
T = 144
t = np.arange(T)
noise = np.zeros(T)
for i in range(1, T):
    noise[i] = 0.8 * noise[i - 1] + rng.normal(0, 2)
d = pd.DataFrame({"y": 100 + 0.5 * t + 8 * np.sin(2 * np.pi * t / 12) + noise})
for lag in (1, 2, 3, 12):
    d[f"l{lag}"] = d.y.shift(lag)
d["month"] = t % 12
d = d.dropna().reset_index(drop=True)
Xs, ys = d.drop(columns="y"), d.y
```

```python
def model():
    return RandomForestRegressor(100, min_samples_leaf=2, random_state=0, n_jobs=1)

def rmse(u, v):
    return np.sqrt(mean_squared_error(u, v))

random_cv = -cross_val_score(model(), Xs, ys, cv=KFold(5, shuffle=True, random_state=0), scoring="neg_root_mean_squared_error").mean()
temporal_cv = -cross_val_score(model(), Xs, ys, cv=TimeSeriesSplit(5), scoring="neg_root_mean_squared_error").mean()
n = len(d)
future = rmse(ys[n - 24:], model().fit(Xs[:n - 24], ys[:n - 24]).predict(Xs[n - 24:]))
print("RMSE: random CV", round(random_cv, 2), "| temporal CV", round(temporal_cv, 2), "| last 24 months", round(future, 2))
```
<!--output-->
```text
RMSE: random CV 3.51 | temporal CV 7.31 | last 24 months 6.75
```

**Your turn.** (a) Add `gap=12` to `TimeSeriesSplit`: what does this space between training and validation change, and in what situation is it useful? (b) Redo the experiment without the feature `l1`: does the difference between random and temporal validation shrink? Why?

### Application 1.5 — Bias and variance by simulation (section 1.3.4)

**Goal.** Estimate, for polynomials of increasing degree, the squared bias and the variance by simulating many training sets, and check the decomposition $\text{error}=\sigma^2+\text{bias}^2+\text{variance}$.

```python
from numpy.polynomial import Polynomial

rng = np.random.default_rng(1)
f = lambda x: np.sin(1.5 * np.pi * x)
sigma, N, R = 0.3, 30, 500
grid = np.linspace(0, 1, 200)
rows = []
for degree in range(1, 8):
    P = np.empty((R, len(grid)))
    for r in range(R):
        x = rng.uniform(0, 1, N)
        P[r] = Polynomial.fit(x, f(x) + rng.normal(0, sigma, N), degree)(grid)
    rows.append((degree, ((P.mean(0) - f(grid)) ** 2).mean(), P.var(0).mean()))
tab = pd.DataFrame(rows, columns=["degree", "bias²", "variance"])
tab["expected error"] = tab["bias²"] + tab["variance"] + sigma ** 2
print(tab.round(4).to_string(index=False))
```
<!--output-->
```text
 degree  bias²  variance  expected error
      1 0.1835    0.0241          0.2976
      2 0.0330    0.0166          0.1396
      3 0.0033    0.0175          0.1108
      4 0.0003    0.0252          0.1155
      5 0.0001    0.0758          0.1659
      6 0.0003    0.1434          0.2337
      7 0.0012    0.4150          0.5062
```

**A direct check of the decomposition.** We measure the squared error on **new** observations (with their noise) for degree 3, and compare it with the sum of the three terms.

```python
errs = []
for r in range(R):
    x = rng.uniform(0, 1, N)
    p = Polynomial.fit(x, f(x) + rng.normal(0, sigma, N), 3)
    xn = rng.uniform(0, 1, 200)
    errs.append(((f(xn) + rng.normal(0, sigma, 200) - p(xn)) ** 2).mean())
print("measured error (degree 3):", round(np.mean(errs), 4), "| sum bias² + variance + noise:", tab.loc[2, "expected error"].round(4))
```
<!--output-->
```text
measured error (degree 3): 0.1086 | sum bias² + variance + noise: 0.1108
```

**Your turn.** Double the sample size ($N=60$): what happens to the bias, the variance and the optimal degree? Prove the decomposition again on a sheet of paper, without looking at the book.

### Application 1.6 — Learning curves and diagnosis (sections 1.3.5 and 1.3.6)

**Goal.** Draw the learning curves of three models and make a diagnosis for each.

```python
from sklearn.model_selection import learning_curve
from sklearn.tree import DecisionTreeClassifier

sizes = [200, 500, 1000, 2000, 4000, 6000]
cv3 = StratifiedKFold(3, shuffle=True, random_state=0)
tree = make_pipeline(SimpleImputer(strategy="median"), DecisionTreeClassifier(random_state=0))
for name, mod, Xm in [("logistic regression", logit_model(), X_tr), ("gradient boosting", hgb_model(), X_tr), ("deep tree", tree, X_tr[NUM])]:
    _, train, val = learning_curve(mod, Xm, y_tr, train_sizes=sizes, cv=cv3, scoring="roc_auc")[:3]
    print(f"{name:20s} training {train.mean(1).round(3)} | validation {val.mean(1).round(3)}")
```
<!--output-->
```text
logistic regression  training [0.974 0.91  0.892 0.883 0.872 0.868] | validation [0.826 0.833 0.845 0.851 0.857 0.86 ]
gradient boosting    training [1.    1.    1.    1.    1.    0.999] | validation [0.827 0.847 0.863 0.869 0.877 0.886]
deep tree            training [1. 1. 1. 1. 1. 1.] | validation [0.657 0.651 0.675 0.686 0.677 0.682]
```

**Your turn.** For each model, answer: bias or variance? Would collecting twice as many customers help? What concrete action do you suggest? Then plot the validation curve of the tree according to `max_depth` (from 1 to 20) with `validation_curve`, and find the optimal depth again.

### Application 1.7 — Comparing two models rigorously (section 1.4)

**Goal.** Compare logistic regression and gradient boosting with a corrected $t$-test, a McNemar test and a bootstrap, then open the test set **only once**.

```python
from scipy import stats
from sklearn.model_selection import ShuffleSplit

J = 15
al, ah = [], []
for a, b in ShuffleSplit(J, test_size=0.25, random_state=0).split(X_tr, y_tr):
    al.append(roc_auc_score(y_tr.iloc[b], logit_model().fit(X_tr.iloc[a], y_tr.iloc[a]).predict_proba(X_tr.iloc[b])[:, 1]))
    ah.append(roc_auc_score(y_tr.iloc[b], hgb_model().fit(X_tr.iloc[a], y_tr.iloc[a]).predict_proba(X_tr.iloc[b])[:, 1]))
d = np.array(ah) - np.array(al)
n1, n2 = len(a), len(b)
t_naive = d.mean() / np.sqrt(d.var(ddof=1) / J)
t_corr = d.mean() / np.sqrt((1 / J + n2 / n1) * d.var(ddof=1))
print("mean difference", d.mean().round(4), "| naive t", t_naive.round(2), "| corrected t", t_corr.round(2), "| corrected p", round(2 * stats.t.sf(abs(t_corr), J - 1), 6))
```
<!--output-->
```text
mean difference 0.0296 | naive t 17.71 | corrected t 7.23 | corrected p 4e-06
```

```python
a, b, ya, yb = train_test_split(X_tr, y_tr, test_size=0.3, stratify=y_tr, random_state=2)
pl = logit_model().fit(a, ya).predict_proba(b)[:, 1]
ph = hgb_model().fit(a, ya).predict_proba(b)[:, 1]
right_l, right_h = (pl > 0.25) == yb.values, (ph > 0.25) == yb.values
bb, cc = int((right_l & ~right_h).sum()), int((~right_l & right_h).sum())
chi2 = (abs(bb - cc) - 1) ** 2 / (bb + cc)
print("McNemar: b =", bb, "c =", cc, "chi2 =", round(chi2, 2), "p =", stats.chi2.sf(chi2, 1))
rng = np.random.default_rng(0)
diffs = []
for _ in range(1000):
    i = rng.choice(len(yb), len(yb))
    diffs.append(roc_auc_score(yb.values[i], ph[i]) - roc_auc_score(yb.values[i], pl[i]))
print("bootstrap: AUC difference", round(roc_auc_score(yb, ph) - roc_auc_score(yb, pl), 4), "| CI95", np.percentile(diffs, [2.5, 97.5]).round(4))
```
<!--output-->
```text
McNemar: b = 120 c = 211 chi2 = 24.47 p = 7.54250626803909e-07
bootstrap: AUC difference 0.0235 | CI95 [0.0112 0.0364]
```

**The test set, only once.**

```python
ml, mh = logit_model().fit(X_tr, y_tr), hgb_model().fit(X_tr, y_tr)
p_l, p_h = ml.predict_proba(X_te)[:, 1], mh.predict_proba(X_te)[:, 1]
rng = np.random.default_rng(1)
bl, bh = [], []
for _ in range(1000):
    i = rng.choice(len(y_te), len(y_te))
    bl.append(roc_auc_score(y_te.values[i], p_l[i]))
    bh.append(roc_auc_score(y_te.values[i], p_h[i]))
for name, v, bs in [("logistic regression", roc_auc_score(y_te, p_l), bl), ("gradient boosting", roc_auc_score(y_te, p_h), bh)]:
    print(f"{name}: test AUC {v:.4f}, CI95 {np.percentile(bs, [2.5, 97.5]).round(4)}")
```
<!--output-->
```text
logistic regression: test AUC 0.8656, CI95 [0.8476 0.8829]
gradient boosting: test AUC 0.8996, CI95 [0.8829 0.9137]
```

**Your turn.** What question does each of the three tools (corrected $t$-test, McNemar, bootstrap) really ask? Why does the naive $t$-test end up with a statistic 2.5 times larger? If you did not like the test result, what would you do *without* using up the test set?

### Application 1.8 — Grid, random search and Optuna (section 1.5)

**Goal.** Compare three strategies for tuning a gradient boosting model, with a budget of at most 20 trials, on a subsample of 3,000 customers.

```python
import optuna
from scipy.stats import loguniform, randint
from sklearn.model_selection import GridSearchCV, RandomizedSearchCV
optuna.logging.set_verbosity(optuna.logging.WARNING)

X3 = X_tr.sample(3000, random_state=0)
y3 = y_tr.loc[X3.index]
cv = StratifiedKFold(3, shuffle=True, random_state=0)
grid = {"learning_rate": [0.03, 0.1, 0.3], "max_leaf_nodes": [8, 31, 63]}
gs = GridSearchCV(hgb_model(), grid, cv=cv, scoring="roc_auc").fit(X3, y3)
print("grid (9 trials):", gs.best_params_, round(gs.best_score_, 4))
```
<!--output-->
```text
grid (9 trials): {'learning_rate': 0.03, 'max_leaf_nodes': 8} 0.894
```

```python
dist = {"learning_rate": loguniform(0.01, 0.5), "max_leaf_nodes": randint(4, 128),
        "l2_regularization": loguniform(1e-3, 10), "min_samples_leaf": randint(5, 100)}
rs = RandomizedSearchCV(hgb_model(), dist, n_iter=20, cv=cv, scoring="roc_auc", random_state=0).fit(X3, y3)
print("random (20 trials):", round(rs.best_score_, 4))

def objective(trial):
    p = {"learning_rate": trial.suggest_float("learning_rate", 0.01, 0.5, log=True),
         "max_leaf_nodes": trial.suggest_int("max_leaf_nodes", 4, 128),
         "l2_regularization": trial.suggest_float("l2_regularization", 1e-3, 10, log=True),
         "min_samples_leaf": trial.suggest_int("min_samples_leaf", 5, 100)}
    return cross_val_score(hgb_model(**p), X3, y3, cv=cv, scoring="roc_auc").mean()

study = optuna.create_study(direction="maximize", sampler=optuna.samplers.TPESampler(seed=0))
study.optimize(objective, n_trials=20)
print("TPE (20 trials):", round(study.best_value, 4))
```
<!--output-->
```text
random (20 trials): 0.8932
TPE (20 trials): 0.8928
```

**Early stopping.**

```python
m = hgb_model(early_stopping=True, validation_fraction=0.15, n_iter_no_change=10, max_iter=500).fit(X_tr, y_tr)
print("stopped after", m.n_iter_, "iterations; cross-validated AUC of the parameters kept:",
      round(cross_val_score(hgb_model(max_iter=m.n_iter_), X_tr, y_tr, cv=cv5, scoring="roc_auc").mean(), 4))
```
<!--output-->
```text
stopped after 55 iterations; cross-validated AUC of the parameters kept: 0.8892
```

**Your turn.** Repeat the random search with 10 seeds: is the scatter of the best scores larger than the difference between the three methods? What do you conclude about "the best method"?

### Application 1.9 — The optimism of tuning and nested validation (section 1.5.5)

**Goal.** Measure how the optimism of tuning grows with the number of trials, on random labels (no signal), and check that nested validation corrects it.

```python
from sklearn.tree import DecisionTreeClassifier

rng = np.random.default_rng(0)
Xb = X_tr[NUM].fillna(X_tr[NUM].median()).sample(1150, random_state=1).values
yb_ = rng.integers(0, 2, 1150)
Xa, Xh, ya_, yh = Xb[:150], Xb[150:], yb_[:150], yb_[150:]
tree_dist = {"max_depth": randint(1, 12), "min_samples_leaf": randint(1, 20), "max_features": randint(1, len(NUM))}
for n_trials in (1, 10, 100, 300):
    r = RandomizedSearchCV(DecisionTreeClassifier(random_state=0), tree_dist, n_iter=n_trials, cv=5, scoring="roc_auc", random_state=0).fit(Xa, ya_)
    fresh = roc_auc_score(yh, r.predict_proba(Xh)[:, 1])
    print(f"{n_trials:4d} trials: best cross-validated AUC {r.best_score_:.3f} | AUC on 1000 fresh customers {fresh:.3f}")
```
<!--output-->
```text
   1 trials: best cross-validated AUC 0.503 | AUC on 1000 fresh customers 0.514
  10 trials: best cross-validated AUC 0.623 | AUC on 1000 fresh customers 0.493
 100 trials: best cross-validated AUC 0.651 | AUC on 1000 fresh customers 0.533
 300 trials: best cross-validated AUC 0.661 | AUC on 1000 fresh customers 0.533
```

```python
search = RandomizedSearchCV(DecisionTreeClassifier(random_state=0), tree_dist, n_iter=30, cv=3, scoring="roc_auc", random_state=0)
nested = cross_val_score(search, Xa, ya_, cv=StratifiedKFold(5, shuffle=True, random_state=0), scoring="roc_auc")
print("nested validation:", nested.mean().round(3))
```
<!--output-->
```text
nested validation: 0.483
```

**Your turn.** Plot the optimism (best validation score minus score on fresh data) against the number of trials. How fast does it grow? What is the link with the expected value of the maximum of $n$ random variables?

## Exercises

### Exercise 1.1 ⭐ — Empirical risk by hand (section 1.1.1)

Five customers have outcomes $y=(1,0,0,1,0)$ and predicted probabilities $\hat p=(0.8,\ 0.3,\ 0.6,\ 0.4,\ 0.1)$. Compute the accuracy (threshold 0.5), the log loss, the Brier score (mean of $(\hat p-y)^2$) and the AUC.

### Exercise 1.2 ⭐ — The accuracy trap (section 1.1.3)

On a set of transactions of which 2% are fraudulent, model A always answers "not fraudulent". Model B detects 60% of the frauds but raises a false alarm on 3% of the legitimate transactions. Compute the accuracy of each. Which one is useful? Which metric would you choose?

### Exercise 1.3 ⭐⭐ — Calendar audit (section 1.1.6)

On December 31, we predict whether a customer will leave within 90 days. For each of the following features, say whether we can use it, and explain why: (a) the number of orders over the past year; (b) the amount of the last refund requested, recorded in February; (c) the satisfaction reported in the November survey; (d) the "account closed" flag (value on March 31); (e) the average order value of each city, computed over all the customers (including those of the future test set); (f) the customer's number (increasing with the signup date).

### Exercise 1.4 ⭐ — Leave-one-out, by hand (section 1.2.2)

Three amounts: $y=(1,4,10)$. The "model" is the mean of the training observations. Compute the training squared error and the LOO (leave-one-out) error, and check the ratio $\left(\frac n{n-1}\right)^2$.

### Exercise 1.5 ⭐⭐ — Building folds (section 1.2.3)

(a) We have 23 observations and run a 5-fold cross-validation (without shuffling): give the size of each fold, the number of models trained and the size of the training set in each round. (b) With 50 customers, 7 of whom left, and 5 **stratified** folds: how many churners are there in each fold?

### Exercise 1.6 ⭐⭐ — Temporal split (section 1.2.3)

We have 12 months numbered from 0 to 11 and use `TimeSeriesSplit(n_splits=3)`. Write by hand the training and validation indices of each round, then check with the code. Why is this split better than randomly drawn folds for forecasting sales?

### Exercise 1.7 ⭐⭐ — The best biased estimator (section 1.3.2)

We estimate a mean $\mu=3$ with $n=9$ observations of variance $\sigma^2=9$. Show that the estimator $c\,\bar y$ has squared error $(c-1)^2\mu^2+c^2\sigma^2/n$, find $c^\star$, compute the minimum error, and compare it with that of $\bar y$.

### Exercise 1.8 ⭐⭐⭐ — Reading learning curves (section 1.3.6)

Two models, A and B, were evaluated with increasing amounts of data. **A**: training 0.99 / 0.97 / 0.94 / 0.92; validation 0.70 / 0.76 / 0.80 / 0.82 (for 100, 300, 1,000 and 3,000 customers). **B**: training 0.76 / 0.75 / 0.74 / 0.74; validation 0.70 / 0.72 / 0.73 / 0.73. Make a diagnosis for each (bias or variance), say whether collecting data would help, and suggest two actions for each model.

### Exercise 1.9 ⭐⭐ — The corrected $t$-test (section 1.4.2)

Over $J=10$ splits (800 training observations and 200 validation observations), the accuracy differences between two models are, in percentage points: $2,\ 4,\ 3,\ 5,\ 1,\ 3,\ 4,\ 2,\ 3,\ 3$. Compute the naive $t$ statistic, the corrected statistic, and the corrected 95% confidence interval (you are given $t_{0.975,\,9}=2.262$).

### Exercise 1.10 ⭐⭐ — McNemar (section 1.4.2)

Two classifiers are compared on 500 customers. They disagree on 35 of them: A is right and B wrong for 25 customers, A is wrong and B right for 10. Compute McNemar's statistic with the continuity correction, and the p-value. Is the difference significant at 5%? at 1%?

### Exercise 1.11 ⭐⭐ — How many random trials? (section 1.5.2)

A zone of "excellent" settings takes up 2% of the search space. (a) What is the probability of hitting it at least once with 50 random draws? (b) How many draws for 90%? (c) How many points are there in a grid with 5 values for each of 4 hyperparameters? If only 2 hyperparameters matter, how many distinct values does each one get in the grid? and in 50 random draws?

### Exercise 1.12 ⭐⭐⭐ — The optimism of the maximum (section 1.5.5)

We evaluate 100 models **with no skill at all** (random scores) on a validation set of 200 customers, 28 of whom left. (a) Estimate by simulation the expected AUC of the best of the 100. (b) What, then, is the "announced" AUC of the selected model, and the one it will have on new data? (c) Relate this result to nested validation.

## Solutions

### Solution 1.1

*Accuracy*: predictions at 0.5: $(1,0,1,0,0)$ against $y=(1,0,0,1,0)$: right for customers 1, 2 and 5, so $3/5=0.6$.
*Log loss*: the terms $-\ln$(probability given to what happened) are $0.223$, $0.357$, $0.916$, $0.916$, $0.105$, with sum $2.518$, that is, $2.518/5=0.504$.
*Brier*: $(0.04+0.09+0.36+0.36+0.01)/5=0.172$.
*AUC*: positives (0.8, 0.4), negatives (0.3, 0.6, 0.1): 6 pairs. 0.8 beats the three negatives (3); 0.4 beats 0.3 and 0.1 but not 0.6 (2): $5/6\approx0.833$.

```python
from sklearn.metrics import log_loss, brier_score_loss
yy, pp = np.array([1, 0, 0, 1, 0]), np.array([0.8, 0.3, 0.6, 0.4, 0.1])
print((pp > 0.5).astype(int).tolist(), round(((pp > 0.5) == yy).mean(), 3), round(log_loss(yy, pp), 4), round(brier_score_loss(yy, pp), 4), round(roc_auc_score(yy, pp), 4))
```
<!--output-->
```text
[1, 0, 1, 0, 0] 0.6 0.5036 0.172 0.8333
```

### Solution 1.2

Model A: accuracy $=98\%$ (it is wrong only on the frauds), but it detects **no** fraud: it is useless. Model B: accuracy $=0.02\times0.60+0.98\times0.97=0.012+0.9506=96.3\%$, **below** that of A, even though it detects 60% of the frauds. Accuracy ranks these two models wrongly. It is better to choose the **recall** (share of the frauds detected), the **precision** (share of the alerts that are justified) and above all the **cost**: the cost of a missed fraud against the cost of a false alarm. The precision of B is $\frac{0.012}{0.012+0.0294}\approx29\%$: about three alerts out of ten are real frauds.

### Solution 1.3

(a) **Yes**: computed on the past. (b) **No**: recorded in February, so after $t_0$ (target leakage: a late refund is a consequence of future behavior). (c) **Yes**: the November survey comes before $t_0$. (d) **No**: it is the target in disguise (account closed on March 31). (e) **To be avoided as it stands**: a mean computed over *all* the customers, including those of the future test set, lets information from the test into the training (contamination); it must be computed **on the training set only**, inside the pipeline. (f) **Caution**: an increasing number encodes the signup date (tenure), which may be legitimate, but it has no causal meaning and degrades if the numbering changes; the explicit tenure is preferable.

### Solution 1.4

Mean $\bar y=5$; training error $\frac{(1-5)^2+(4-5)^2+(10-5)^2}3=\frac{16+1+25}3=14$. LOO: remove 1, predict $\frac{4+10}2=7$, error $-6$; remove 4, predict $\frac{1+10}2=5.5$, error $-1.5$; remove 10, predict $\frac{1+4}2=2.5$, error $7.5$. LOO error: $\frac{36+2.25+56.25}3=31.5$. Ratio: $31.5/14=2.25=(3/2)^2$ ✓.

```python
yv = np.array([1., 4., 10.])
loo = np.array([yv[i] - np.delete(yv, i).mean() for i in range(3)])
print(loo, (loo ** 2).mean(), ((yv - yv.mean()) ** 2).mean(), (loo ** 2).mean() / ((yv - yv.mean()) ** 2).mean())
```
<!--output-->
```text
[-6.  -1.5  7.5] 31.5 14.0 2.25
```

### Solution 1.5

(a) $23=5\times4+3$: three folds of 5 observations and two of 4 (in whatever order): sizes $(5,5,5,4,4)$. **5 models** are trained; in each round the training set has $23-5=18$ or $23-4=19$ observations. (b) $50/5=10$ customers per fold; the 7 churners are spread as evenly as possible: two folds contain 2 of them and three folds contain 1.

```python
from sklearn.model_selection import KFold
print([len(v) for _, v in KFold(5).split(np.arange(23))])
yy50 = np.array([1] * 7 + [0] * 43)
print([int(yy50[v].sum()) for _, v in StratifiedKFold(5, shuffle=True, random_state=0).split(np.zeros(50), yy50)])
```
<!--output-->
```text
[5, 5, 5, 4, 4]
[2, 2, 1, 1, 1]
```

### Solution 1.6

The validation size is $12\,/\,(3+1)=3$. Round 1: training $\{0,1,2\}$, validation $\{3,4,5\}$; round 2: training $\{0,\dots,5\}$, validation $\{6,7,8\}$; round 3: training $\{0,\dots,8\}$, validation $\{9,10,11\}$. Each validation comes **after** the training, as in production; randomly drawn folds would train on months that come after those to be forecast (temporal leakage, application 1.4).

```python
from sklearn.model_selection import TimeSeriesSplit
for tr, va in TimeSeriesSplit(3).split(np.arange(12)):
    print(tr.tolist(), va.tolist())
```
<!--output-->
```text
[0, 1, 2] [3, 4, 5]
[0, 1, 2, 3, 4, 5] [6, 7, 8]
[0, 1, 2, 3, 4, 5, 6, 7, 8] [9, 10, 11]
```

### Solution 1.7

$\mathbb E[c\bar y]=c\mu$, so the bias is $(c-1)\mu$; the variance is $c^2\sigma^2/n$; the squared error is the sum of the squared bias and the variance: $(c-1)^2\mu^2+c^2\sigma^2/n$. Its derivative in $c$ is $2(c-1)\mu^2+2c\sigma^2/n$, which is zero for $c^\star=\dfrac{\mu^2}{\mu^2+\sigma^2/n}$. Here $\mu^2=9$ and $\sigma^2/n=1$: $c^\star=0.9$. The minimum error is $(0.1)^2\times9+0.81\times1=0.09+0.81=0.90$, against $1$ for $\bar y$: a gain of 10%.

```python
c = np.linspace(0.5, 1.2, 8); mu, s2, n = 3.0, 9.0, 9
print(np.round((c - 1) ** 2 * mu ** 2 + c ** 2 * s2 / n, 3), "| optimum", mu ** 2 / (mu ** 2 + s2 / n), "| minimum error", (0.9 - 1) ** 2 * 9 + 0.81)
```
<!--output-->
```text
[2.5 1.8 1.3 1.  0.9 1.  1.3 1.8] | optimum 0.9 | minimum error 0.9
```

### Solution 1.8

**A**: training stays well above validation (0.92 against 0.82 at 3,000 customers), but the gap is **narrowing** and the validation is **still rising** (0.70 → 0.82): this is **variance**. Collecting data would help. Actions: regularize or simplify the model (depth, penalty), average several models (forests). **B**: the two curves **meet** at a low level (0.74 and 0.73) and level off: this is **bias**. More data will hardly help. Actions: a more flexible model (more depth, interactions), better features (chapter 4).

### Solution 1.9

Mean $\bar d=3$; deviations from the mean: $-1,1,0,2,-2,0,1,-1,0,0$, whose squares sum to $12$, so $s_d^2=12/9=1.333$. Naive: $t=\dfrac3{\sqrt{1.333/10}}=\dfrac3{0.365}=8.2$. Correction factor $\frac1{10}+\frac{200}{800}=0.35$: $t=\dfrac3{\sqrt{0.35\times1.333}}=\dfrac3{0.683}=4.4$. Corrected standard error $0.683$; interval: $3\pm2.262\times0.683=3\pm1.55$, that is, $[1.5,\ 4.5]$ points: the difference is significant, but only about half as clearly as the naive test suggested.

```python
d = np.array([2, 4, 3, 5, 1, 3, 4, 2, 3, 3], float)
tn = d.mean() / np.sqrt(d.var(ddof=1) / 10); tc = d.mean() / np.sqrt(0.35 * d.var(ddof=1)); se = np.sqrt(0.35 * d.var(ddof=1))
print(round(tn, 2), round(tc, 2), round(d.mean() - 2.262 * se, 2), round(d.mean() + 2.262 * se, 2))
```
<!--output-->
```text
8.22 4.39 1.45 4.55
```

### Solution 1.10

$\chi^2=\dfrac{(|25-10|-1)^2}{35}=\dfrac{14^2}{35}=\dfrac{196}{35}=5.6$ (1 degree of freedom), that is, a p-value of $0.018$: significant at 5%, **not significant at 1%**. (The exact test, binomial with parameter $1/2$ on the 35 disagreements, gives a similar value.)

```python
from scipy import stats
print(round((abs(25 - 10) - 1) ** 2 / 35, 2), round(stats.chi2.sf(5.6, 1), 4), round(stats.binomtest(10, 35, 0.5).pvalue, 4))
```
<!--output-->
```text
5.6 0.018 0.0167
```

### Solution 1.11

(a) $1-0.98^{50}=1-0.364=0.636$. (b) $n\ge\dfrac{\ln0.1}{\ln0.98}\approx114$ draws. (c) $5^4=625$ grid points. If only 2 hyperparameters matter, each one gets only **5 distinct values** in the grid (the 625 points make only 25 useful combinations, repeated 25 times), whereas 50 random draws give it **50 distinct values**: this is the argument of Bergstra and Bengio.

```python
print(round(1 - 0.98 ** 50, 3), int(np.ceil(np.log(0.1) / np.log(0.98))), 5 ** 4)
```
<!--output-->
```text
0.636 114 625
```

### Solution 1.12

We simulate 100 random scorers on 200 customers (28 churners) and keep the best; we repeat this 300 times.

```python
rng = np.random.default_rng(0)
yv = np.array([1] * 28 + [0] * 172)
maxima = [max(roc_auc_score(yv, rng.random(200)) for _ in range(100)) for _ in range(300)]
print("AUC of the best of 100: mean", np.mean(maxima).round(3), "| 5th-95th percentiles", np.percentile(maxima, [5, 95]).round(3))
```
<!--output-->
```text
AUC of the best of 100: mean 0.647 | 5th-95th percentiles [0.614 0.688]
```

(a) The best of 100 models with no skill gets on average an AUC close to **0.65** (from 0.61 to 0.69 for 90% of the repetitions), whereas each of them is worth 0.5 in expectation: the standard deviation of an AUC measured on 28 positives and 172 negatives is $\sqrt{201/(12\times28\times172)}\approx0.06$, and the maximum of 100 nearly normal variables exceeds their mean by about 2.5 standard deviations, that is, $0.5+2.5\times0.06\approx0.65$. (b) The AUC **announced** by the validation is therefore about 0.65; on new data, the selected model falls back to **0.5**. (c) Nested validation evaluates the *procedure* "try 100 models, keep the best" on customers that the selection has not seen; it gives 0.5, which is the truth.
