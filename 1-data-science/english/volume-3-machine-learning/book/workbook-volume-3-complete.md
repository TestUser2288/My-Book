# How to use this workbook

> "You understand by reading, you remember by practicing."

This workbook is the **companion to the book** of Volume III (*Machine Learning*). The book explains the ideas; the workbook puts them to work. It contains, chapter by chapter, **guided applications** on data, **exercises** and their **solutions**, then the **volume project** (a complete pipeline on a real dataset) and the self-assessment.

## How to work with this workbook

1. **Read the section of the book first.** Each section that is continued here ends with a line like this one:
   > 📒 **Practice.** Workbook, chapter 2: application 2.1, exercises 2.1 to 2.4.
2. **Try before you look at the solution.** The statements are gathered under *Exercises*, the solutions under *Solutions* in the same chapter: this way you can search without seeing the answer.
3. **Type the code yourself** rather than copying it: change it, break it, read the error messages. In machine learning, you learn mostly by changing a setting and watching what happens to the score.
4. **Do the applications in order**: each one tells the story of a small study, with a question, steps, code and a reading of the results.
5. **Keep the test set for the end.** This is the rule of the whole volume: in the applications, when you are asked to tune something, do it with cross-validation on the training set, never by looking at the test set.

## Numbering and levels

Each chapter of the workbook goes with the chapter of the book that has the same number.

| Item | Numbering | Example |
|---|---|---|
| Application | `Application N.k` | Application 2.1: first application of chapter 2 |
| Exercise | `Exercise N.k` | Exercise 2.3: third exercise of chapter 2 |
| Solution | `Solution N.k` | Solution 2.3: solution to exercise 2.3 |

The difficulty of the exercises is shown by stars:

| Level | Meaning |
|---|---|
| ⭐ | direct application of a formula or an idea seen in the section |
| ⭐⭐ | asks you to combine two ideas, or for a short piece of reasoning |
| ⭐⭐⭐ | asks for some thought, a proof or a small experiment |

An exercise names the section of the book it puts into practice, for example "(section 1.2)".

## Data and environment

The data are those of the book, in the `data/` folder. All the shop's data are **simulated** with fixed seeds; your results will be identical to those of the book.

| File | Contents |
|---|---|
| `customers_ml.csv` | 12,000 customers: 19 input features and 3 targets (`churn_90d`, `spend_6m`, `true_segment`) |
| `transactions.csv` | 60,000 online orders, 0.81% of them fraudulent |
| `interactions.csv`, `products_ml.csv` | "customer × product" purchases and description of the 150 products |
| `credit_default.csv` | **real dataset**: 30,000 customers of a bank (UCI, CC0 license); target `default` |

These five files are enough for the whole workbook; the scripts that produce them are in `build/`. Each chapter of the workbook **stands alone**: it starts by reloading its data and redoing its imports.

### Data dictionary of `customers_ml.csv`

The status of a column decides what we are allowed to do with it. Here it is for the 24 columns of the file:

| Column | Status | Remark |
|---|---|---|
| `customer_id` | identifier | never to be used as an input feature |
| `age`, `city`, `acquisition_channel`, `device`, `tenure_months`, `orders_12m`, `average_order`, `spend_12m`, `recency_days`, `returns_12m`, `average_satisfaction`, `support_tickets_12m`, `loyalty_program`, `promos_received_12m`, `promo_share`, `email_open_rate`, `average_delivery_days`, `preferred_category`, `area_income` | **input** (19 features) | observed on 2025-12-31; some have missing values |
| `churn_90d` | **target** (classification) | 1 if the customer places no order in the following 90 days |
| `spend_6m` | **target** (regression) | spend, in \$, over the following 6 months |
| `true_segment` | truth of the simulation | latent class used to generate the data; used only to **validate** the unsupervised methods (chapter 3); does not exist in real life |
| `orders_after_target` | **⚠️ not to be used as an input** | number of orders in the 3 months **after** the observation date: information that we do not have yet when we predict. It is used to study **data leakage** (chapter 1) |

The dictionaries of `transactions.csv`, `interactions.csv` and `credit_default.csv` are in the section "The data and the environment of the volume" of the book.

## Running the code

Work from the volume's folder (the one that contains `data/`), because the paths are relative (`data/customers_ml.csv`). You can work in a Jupyter notebook, in an editor with the `python` command, or in an interactive terminal.

> ⚠️ **Paths.** If Python answers `FileNotFoundError`, it is almost always because you are not in the right folder: check with `import os; print(os.getcwd())`.

> ⚠️ **Computing time.** The models in this volume are slower than those of Volume II (forests, boosting, cross-validation). The applications are sized to run in a few tens of seconds on an ordinary computer; if one of them is too slow on yours, reduce `n_estimators` or work on a subsample of the customers.

## Checking your installation

Before you start, this short block checks that the data can be found, that the libraries are installed and that a model gives the expected result.

```python
from importlib import import_module
from importlib.metadata import version
packages = [("numpy", "numpy"), ("pandas", "pandas"), ("scipy", "scipy"), ("scikit-learn", "sklearn"), ("xgboost", "xgboost"),
            ("lightgbm", "lightgbm"), ("catboost", "catboost"), ("shap", "shap"), ("lime", "lime"), ("optuna", "optuna"),
            ("imbalanced-learn", "imblearn"), ("umap-learn", "umap")]
for package, module in packages:
    import_module(module)                       # fails if the library is not installed
    print(f"{package:17s}", version(package))
import pandas as pd
print(pd.read_csv("data/customers_ml.csv").shape)
```
<!--output-->
```text
numpy             2.5.3
pandas            3.0.6
scipy             1.18.1
scikit-learn      1.9.1
xgboost           3.4.1
lightgbm          4.7.0
catboost          1.2.10
shap              0.52.0
lime              0.2.0.1
optuna            5.0.0
imbalanced-learn  0.14.2
umap-learn        0.5.12
(12000, 24)
```

You should read a version for each library (the book uses those of the section "The working environment"), then `(12000, 24)`. If a library is missing, install it with `pip` (see the book).

```python
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
X, y = load_breast_cancer(return_X_y=True)
print(round(LogisticRegression(max_iter=5000).fit(X, y).score(X, y), 4))
```
<!--output-->
```text
0.9578
```

This second check should print an accuracy of 0.9578 (give or take the last decimal, depending on the version of the library): it is the sign that the numerical computation behaves as expected.

## Contents of the workbook

| Chapter | Contents |
|---|---|
| 1. The machine learning workflow | splitting the data, cross-validation, bias-variance, baselines, data leakage; ➕ hyperparameter tuning |
| 2. Supervised learning | linear and logistic models, trees, forests, gradient boosting; ➕ SVM, k-nearest neighbors, naive Bayes, stacking |
| 3. Unsupervised learning | validating a clustering, dimensionality reduction; ➕ DBSCAN, Gaussian mixtures, t-SNE and UMAP |
| 4. Features and imbalance | encoding, transformations, creating features, rare classes; ➕ feature selection, SMOTE |
| 5. Evaluation and interpretability | metrics, calibration, SHAP and LIME; ➕ fairness, conformal prediction |
| 6 to 9 (optional) | anomalies and fraud, recommendation, semi-supervised and active learning, reinforcement learning |
| Project and self-assessment | a complete pipeline on the real credit default dataset, then questions to check what you have learned |


---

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


---

# Chapter 2: Supervised Learning — exercises and applications

> 🧭 This workbook chapter goes with chapter 2 of the book. The **applications** go through, step by step and with code, the calculations that the book only summarized (gradient descent, tree, bagging and boosting written by hand, model comparisons); the **exercises** are solved at the end. It reads **from top to bottom**: the objects created in the "Setup" section are used everywhere, and some applications reuse the previous ones. The data are those of the chapter: `customers_ml.csv`, the customers of a simulated shop, with 90-day churn `churn_90d` as the target.

## Setup

A single cell loads the libraries, the data and the training/test split (identical to the one in the book). The columns `spend_6m`, `true_segment` and `orders_after_target` are **never** input features (the last one contains the future: it is data leakage).

```python
import warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

warnings.filterwarnings("ignore")
customers = pd.read_csv("data/customers_ml.csv")
y = customers["churn_90d"]
X = customers.drop(columns=["customer_id", "churn_90d", "spend_6m", "true_segment", "orders_after_target"])
cat = ["city", "acquisition_channel", "device", "preferred_category"]
num = [c for c in X.columns if c not in cat]
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=0, stratify=y)
Xtr_o = pd.get_dummies(Xtr, columns=cat, dtype=float)                                   # categories as dummies (trees, forests)
Xte_o = pd.get_dummies(Xte, columns=cat, dtype=float).reindex(columns=Xtr_o.columns, fill_value=0.0)
Xtr_c, Xte_c = Xtr.copy(), Xte.copy()                                                    # pandas categories (boosting)
for c in cat:
    Xtr_c[c] = pd.Categorical(Xtr[c], categories=sorted(Xtr[c].dropna().unique()))
    Xte_c[c] = pd.Categorical(Xte[c], categories=Xtr_c[c].cat.categories)
pre_lin = ColumnTransformer([("num", make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler()), num),
                             ("cat", OneHotEncoder(handle_unknown="ignore"), cat)])
cv5 = StratifiedKFold(5, shuffle=True, random_state=0)
print(len(Xtr), "training customers,", len(Xte), "test customers; churn rate:", round(y.mean(), 3))
```
<!--output-->
```text
9000 training customers, 3000 test customers; churn rate: 0.14
```


## Applications

### Application 2.1 — Gradient descent written by hand

*Sections 2.1.2 to 2.1.4 of the book.* **Goal**: program logistic regression "from scratch", check that it matches `scikit-learn`, and see the effect of the learning rate and of scaling.

**Step 1: one step on the book's four customers.** We take again $x=(-2,-1,1,3)$, $y=(0,0,1,1)$, $w=b=0$ and a learning rate of 0.5. The gradient is $\frac1n\sum(p_i-y_i)x_i$.

```python
x4 = np.array([-2.0, -1.0, 1.0, 3.0]); y4 = np.array([0, 0, 1, 1])
w, b, step = 0.0, 0.0, 0.5
p = 1 / (1 + np.exp(-(w * x4 + b)))
grad_w, grad_b = np.mean((p - y4) * x4), np.mean(p - y4)
print("gradient:", grad_w, grad_b, "-> new w:", w - step * grad_w)
```
<!--output-->
```text
gradient: -0.875 0.0 -> new w: 0.4375
```

We find $-0.875$ and $w=0.4375$: the book's calculation by hand.

**Step 2: the full descent on three features.** We standardize recency, the number of orders and satisfaction (missing values replaced with the median) and iterate 500 times.

```python
cols = ["recency_days", "orders_12m", "average_satisfaction"]
A = Xtr[cols].fillna(Xtr[cols].median()); mu, sd = A.mean(), A.std()
Z = ((A - mu) / sd).to_numpy(); Z1 = np.column_stack([np.ones(len(Z)), Z]); yy = ytr.to_numpy(float)

def descent(step, n_iter=500, batch_size=None, seed=0):
    rng = np.random.default_rng(seed); th = np.zeros(Z1.shape[1]); hist = []
    for _ in range(n_iter):
        idx = np.arange(len(Z1)) if batch_size is None else rng.choice(len(Z1), batch_size, replace=False)
        p = 1 / (1 + np.exp(-Z1[idx] @ th))
        th = th - step * Z1[idx].T @ (p - yy[idx]) / len(idx)
        pc = 1 / (1 + np.exp(-Z1 @ th)); hist.append(-np.mean(yy * np.log(pc + 1e-12) + (1 - yy) * np.log(1 - pc + 1e-12)))
    return th, np.array(hist)

th, hist = descent(0.5)
sk = LogisticRegression(C=1e6, max_iter=5000).fit(Z, yy)
print("by hand     :", th.round(3))
print("scikit-learn:", np.r_[sk.intercept_, sk.coef_[0]].round(3))
```
<!--output-->
```text
by hand     : [-2.343  0.554 -0.711 -0.538]
scikit-learn: [-2.342  0.553 -0.713 -0.537]
```


The two sets of coefficients agree to within 0.002: the logistic regression of `scikit-learn` is nothing other than a (more sophisticated) descent on this loss. The loss reached is 0.328.

**Step 3: the learning rate.** Let us compare three learning rates, then **stochastic** gradient descent (mini-batches of 64 customers). (With standardized features, the curvature of the loss is moderate: a learning rate of 0.5 is comfortable, a learning rate of 60 is far too large.)

```python
res = {}
for name, kw in {"rate 0.02": dict(step=0.02), "rate 0.5": dict(step=0.5), "rate 60 (too large)": dict(step=60.0), "SGD, batches of 64, rate 0.2": dict(step=0.2, batch_size=64)}.items():
    res[name] = descent(**kw)[1]
print(pd.DataFrame({"loss at 50 iterations": {k: v[49] for k, v in res.items()}, "loss at 500": {k: v[-1] for k, v in res.items()}}).round(4))
```
<!--output-->
```text
                              loss at 50 iterations  loss at 500
rate 0.02                                    0.5711       0.3544
rate 0.5                                     0.3321       0.3285
rate 60 (too large)                          3.4504       2.1627
SGD, batches of 64, rate 0.2                 0.3536       0.3285
```


With a learning rate that is too small (0.02), the descent has not finished moving after 500 iterations; with a well-chosen one (0.5), it comes close to the minimum in a few dozen; with one that is **too large** (60), it oscillates and does not converge (loss at 500 iterations: 2.16). SGD, though noisy, arrives near the minimum while looking at only 64 customers per iteration.

> **Going further.** Redo step 2 **without standardizing** (use `A.to_numpy()` instead of `Z`) with the largest learning rate that does not diverge: measure the loss after 500 iterations.

### Application 2.2 — Regularization paths

*Section 2.1.5 of the book.* **Goal**: see how the $\ell_1$ penalty selects features, and whether this selection is **stable**.

**Step 1: the path.** For a grid of values of `C` (small = strong penalty), we count the nonzero coefficients and measure the cross-validated AUC.

```python
grid = np.logspace(-2.5, 0.5, 7)
rows = []
for C in grid:
    mod = make_pipeline(pre_lin, LogisticRegression(C=C, penalty="l1", solver="liblinear", max_iter=2000, random_state=0))
    auc = cross_val_score(mod, Xtr, ytr, cv=cv5, scoring="roc_auc").mean()
    rows.append({"C": round(C, 4), "nonzero coefficients": int((mod.fit(Xtr, ytr)[-1].coef_ != 0).sum()), "CV AUC": round(auc, 4)})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
     C  nonzero coefficients  CV AUC
0.0032                     5  0.8244
0.0100                     9  0.8487
0.0316                    12  0.8561
0.1000                    25  0.8587
0.3162                    40  0.8604
1.0000                    42  0.8604
3.1623                    43  0.8602
```

**Step 2: stability.** We repeat the selection on 12 bootstrap samples with `C=0.05` and count, for each feature, how often it is kept.

```python
rng = np.random.default_rng(1)
names = pre_lin.fit(Xtr, ytr).get_feature_names_out()
freq = np.zeros(len(names))
for b in range(12):
    idx = rng.integers(0, len(Xtr), len(Xtr))
    m = make_pipeline(pre_lin, LogisticRegression(C=0.05, penalty="l1", solver="liblinear", max_iter=2000, random_state=0)).fit(Xtr.iloc[idx], ytr.iloc[idx])
    freq += (m[-1].coef_[0] != 0)
st = pd.Series(freq / 12, index=names).sort_values(ascending=False)
print(st.head(8).round(2).to_string()); print("...\nfeatures kept every time:", int((st == 1).sum()), "; kept sometimes:", int(((st > 0) & (st < 1)).sum()))
```
<!--output-->
```text
num__age                                      1.0
num__tenure_months                            1.0
num__orders_12m                               1.0
num__average_order                            1.0
num__recency_days                             1.0
num__average_satisfaction                     1.0
num__missingindicator_average_satisfaction    1.0
num__promo_share                              1.0
...
features kept every time: 10 ; kept sometimes: 24
```


Over the 12 draws, 10 features are kept **every time** and 24 only **sometimes**: the Lasso is reliable for **strong** signals and **hesitant** about weak signals and features that are correlated with one another (which one to choose?). Never present "the features selected by the Lasso" as *the* important features without this check.

### Application 2.3 — Building a tree by hand, then with `scikit-learn`

*Sections 2.2.1 to 2.2.5 of the book.* **Goal**: write the search for the best split, then the recursion.

**Step 1: the best threshold of a feature.**

```python
ex = pd.DataFrame({"recency": [15, 30, 45, 70, 95, 120, 160, 200, 260, 320], "satisfaction": [4.5, 3.0, 4.0, 4.1, 3.1, 4.4, 3.0, 4.3, 2.9, 3.8],
                   "left": [0, 0, 0, 0, 0, 0, 1, 0, 1, 1]})
gini = lambda v: 1 - np.mean(v) ** 2 - (1 - np.mean(v)) ** 2 if len(v) else 0.0

def best_split(df, features, target="left"):
    best = (0.0, None, None); g0 = gini(df[target])
    for var in features:
        v = np.sort(df[var].unique())
        for s in (v[:-1] + v[1:]) / 2:
            lo, hi = df[df[var] <= s], df[df[var] > s]
            gain = g0 - (len(lo) * gini(lo[target]) + len(hi) * gini(hi[target])) / len(df)
            if gain > best[0] + 1e-12: best = (gain, var, s)
    return best
print(best_split(ex, ["recency", "satisfaction"]))
```
<!--output-->
```text
(np.float64(0.27000000000000013), 'recency', np.float64(140.0))
```

**Step 2: the recursion.** We build the tree until the groups are pure or a maximum depth is reached.

```python
def build(df, features, depth=0, max_depth=3):
    if df["left"].nunique() == 1 or depth == max_depth: return {"class": round(df["left"].mean(), 2), "n": len(df)}
    gain, var, s = best_split(df, features)
    if var is None: return {"class": round(df["left"].mean(), 2), "n": len(df)}
    return {"if": f"{var} <= {s:g}", "yes": build(df[df[var] <= s], features, depth + 1, max_depth), "no": build(df[df[var] > s], features, depth + 1, max_depth)}

def show(tree, indent=0):
    pad = "   " * indent
    if "class" in tree: print(f"{pad}-> probability of churn {tree['class']} (customers: {tree['n']})")
    else:
        print(f"{pad}if {tree['if']}:"); show(tree["yes"], indent + 1); print(f"{pad}else:"); show(tree["no"], indent + 1)
show(build(ex, ["recency", "satisfaction"]))
```
<!--output-->
```text
if recency <= 140:
   -> probability of churn 0.0 (customers: 6)
else:
   if satisfaction <= 4.05:
      -> probability of churn 1.0 (customers: 3)
   else:
      -> probability of churn 0.0 (customers: 1)
```

We find the book's two questions again (recency ≤ 140, then satisfaction ≤ 4.05).

**Step 3: on the shop's data, depth and pruning.**

```python
from sklearn.tree import DecisionTreeClassifier
depths = [2, 3, 4, 5, 6, 8, 12]
for d in depths:
    m = DecisionTreeClassifier(max_depth=d, min_samples_leaf=5, random_state=0)
    print(d, round(cross_val_score(m, Xtr_o, ytr, cv=cv5, scoring="roc_auc").mean(), 4))
path = DecisionTreeClassifier(min_samples_leaf=5, random_state=0).cost_complexity_pruning_path(Xtr_o, ytr)
print("number of possible values of alpha:", len(path.ccp_alphas))
```
<!--output-->
```text
2 0.7926
3 0.8385
4 0.8613
5 0.863
6 0.8579
8 0.813
12 0.7631
number of possible values of alpha: 273
```


Cross-validation selects depth 5 (AUC 0.863): beyond that, the tree memorizes.

### Application 2.4 — Bagging written by hand

*Sections 2.3.1 to 2.3.4 of the book.* **Goal**: build a bagging forest with a loop, compute the out-of-bag error yourself, and compare a single tree with the average.

```python
rng = np.random.default_rng(0)
B, n = 60, len(Xtr_o)
Xn, yn = Xtr_o.to_numpy(), ytr.to_numpy()
trees, in_bag = [], np.zeros((B, n), dtype=bool)
for b in range(B):
    idx = rng.integers(0, n, n); in_bag[b, np.unique(idx)] = True
    trees.append(DecisionTreeClassifier(max_depth=8, min_samples_leaf=5, random_state=b).fit(Xn[idx], yn[idx]))
P_train = np.array([t.predict_proba(Xn)[:, 1] for t in trees])                 # B x n
oob = np.where(~in_bag, P_train, np.nan); p_oob = np.nanmean(oob, axis=0)
print("share of out-of-bag customers per tree:", round(float((~in_bag).mean()), 3))
print("out-of-bag AUC (by hand):", round(roc_auc_score(yn[~np.isnan(p_oob)], p_oob[~np.isnan(p_oob)]), 4))
P_test = np.array([t.predict_proba(Xte_o.to_numpy())[:, 1] for t in trees])
print("test AUC, 1 tree:", round(roc_auc_score(yte, P_test[0]), 4), "; 60 trees:", round(roc_auc_score(yte, P_test.mean(0)), 4))
```
<!--output-->
```text
share of out-of-bag customers per tree: 0.369
out-of-bag AUC (by hand): 0.8853
test AUC, 1 tree: 0.8174 ; 60 trees: 0.8962
```


Each tree leaves aside 37% of the customers (theory: 36.8%). The out-of-bag AUC computed by hand (0.885) estimates the performance without touching the test set, and the average of 60 trees (0.896) clearly beats a single tree (0.817).

> **Going further.** Replace `DecisionTreeClassifier(...)` with `DecisionTreeClassifier(..., max_features="sqrt")`: you get a true random forest. Compare the test AUC of 60 trees.

### Application 2.5 — Importances and noise features

*Section 2.3.6 of the book.* **Goal**: observe the biases of impurity importance and the dilution between correlated features.

```python
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
rb = np.random.default_rng(5)
Xb, Xbt = Xtr_o.copy(), Xte_o.copy()
Xb["noise_continuous"], Xbt["noise_continuous"] = rb.normal(size=len(Xb)), rb.normal(size=len(Xbt))
Xb["noise_id"], Xbt["noise_id"] = rb.integers(0, 2000, len(Xb)).astype(float), rb.integers(0, 2000, len(Xbt)).astype(float)
Xb["recency_bis"], Xbt["recency_bis"] = Xb["recency_days"] + rb.normal(0, 3, len(Xb)), Xbt["recency_days"] + rb.normal(0, 3, len(Xbt))   # near duplicate
f = RandomForestClassifier(150, min_samples_leaf=5, max_features="sqrt", n_jobs=1, random_state=0).fit(Xb, ytr)
mdi = pd.Series(f.feature_importances_, index=Xb.columns)
perm = pd.Series(permutation_importance(f, Xbt, yte, scoring="roc_auc", n_repeats=3, random_state=0, n_jobs=1).importances_mean, index=Xb.columns)
shown = ["recency_days", "recency_bis", "noise_continuous", "noise_id", "average_satisfaction"]
print(pd.DataFrame({"impurity": mdi[shown], "permutation": perm[shown]}).round(4))
```
<!--output-->
```text
                      impurity  permutation
recency_days            0.0946       0.0118
recency_bis             0.0975       0.0073
noise_continuous        0.0366      -0.0005
noise_id                0.0323      -0.0004
average_satisfaction    0.1221       0.0276
```

Read the table: (1) the two **noise** features receive a non-negligible impurity importance and a permutation importance close to zero; (2) `recency_days` and its near duplicate `recency_bis` **share** the importance: each one looks less useful than it is. To measure the importance *of a group* of correlated features, we permute the whole group, or we remove the group and measure the performance again (drop-column importance).

### Application 2.6 — Gradient boosting written by hand

*Sections 2.4.1 and 2.4.2 of the book.* **Goal**: program boosting for the squared loss (predicting the spend `spend_6m`), then for the logistic loss (churn), and compare it with `scikit-learn`.

**Step 1: squared loss, the residuals.**

```python
from sklearn.tree import DecisionTreeRegressor
sp_tr = customers.loc[Xtr.index, "spend_6m"].to_numpy(); sp_te = customers.loc[Xte.index, "spend_6m"].to_numpy()
Xn_te = Xte_o.to_numpy()
F, F_te, nu, hist = np.full(len(Xn), sp_tr.mean()), np.full(len(Xn_te), sp_tr.mean()), 0.1, []
for m in range(150):
    t = DecisionTreeRegressor(max_depth=3, min_samples_leaf=20, random_state=m).fit(Xn, sp_tr - F)       # we fit the RESIDUALS
    F += nu * t.predict(Xn); F_te += nu * t.predict(Xn_te)
    hist.append((m + 1, np.sqrt(np.mean((sp_tr - F) ** 2)), np.sqrt(np.mean((sp_te - F_te) ** 2))))
h = pd.DataFrame(hist, columns=["trees", "training RMSE", "test RMSE"]).set_index("trees")
print(h.loc[[1, 10, 50, 100, 150]].round(2)); print("RMSE of the constant prediction:", round(float(np.sqrt(np.mean((sp_te - sp_tr.mean()) ** 2))), 2))
```
<!--output-->
```text
       training RMSE  test RMSE
trees                          
1             118.41     120.71
10             97.83     100.45
50             88.40      94.09
100            85.26      94.00
150            82.51      94.25
RMSE of the constant prediction: 125.62
```

The test RMSE goes from 125.6 (constant prediction) to 94.0 after 100 trees; after that it no longer improves and rises slightly (94.25 at 150 trees) while the training RMSE keeps falling (82.5): the model starts to fit the noise, hence the value of early stopping.

**Step 2: logistic loss, $y-p$.** We work on the log-odds $F$, with trees of depth 3.

```python
F, F_te, hist = np.full(len(Xn), np.log(yn.mean() / (1 - yn.mean()))), np.full(len(Xn_te), np.log(yn.mean() / (1 - yn.mean()))), []
for m in range(200):
    p = 1 / (1 + np.exp(-F))
    t = DecisionTreeRegressor(max_depth=3, min_samples_leaf=20, random_state=m).fit(Xn, yn - p)         # pseudo-residual: y - p
    F += 0.1 * t.predict(Xn); F_te += 0.1 * t.predict(Xn_te)
    if (m + 1) in (1, 25, 50, 100, 200): hist.append((m + 1, roc_auc_score(yte, F_te), log_loss(yte, 1 / (1 + np.exp(-F_te)))))
print(pd.DataFrame(hist, columns=["trees", "test AUC", "test logistic loss"]).round(4).to_string(index=False))
```
<!--output-->
```text
 trees  test AUC  test logistic loss
     1    0.8412              0.4018
    25    0.8779              0.3374
    50    0.8821              0.3072
   100    0.8912              0.2830
   200    0.8969              0.2650
```


Our homemade boosting reaches 0.897 after 200 trees; `HistGradientBoostingClassifier`, with comparable settings, 0.901. The two differ only in the details (histograms, Newton leaf values, treatment of missing values).

### Application 2.7 — XGBoost and LightGBM: settings, missing values, categories

*Sections 2.4.3 to 2.4.6 of the book.* **Goal**: explore the main hyperparameters and the native treatments.

```python
import lightgbm as lgb
Xa, Xv, ya, yv = train_test_split(Xtr_c, ytr, test_size=0.2, stratify=ytr, random_state=1)
rows = []
for lr in (0.1, 0.03):
    for nl in (7, 15, 31):
        m = lgb.LGBMClassifier(n_estimators=800, learning_rate=lr, num_leaves=nl, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, n_jobs=1, random_state=0, verbose=-1)
        m.fit(Xa, ya, eval_set=[(Xv, yv)], callbacks=[lgb.early_stopping(30, verbose=False)])
        rows.append({"rate": lr, "leaves": nl, "trees kept": m.best_iteration_, "test AUC": round(roc_auc_score(yte, m.predict_proba(Xte_c)[:, 1]), 4)})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
 rate  leaves  trees kept  test AUC
 0.10       7         115    0.9013
 0.10      15          57    0.9013
 0.10      31          58    0.8991
 0.03       7         305    0.9037
 0.03      15         246    0.9019
 0.03      31         229    0.8987
```


The six settings give test AUCs between 0.899 and 0.904: boosting is **not very sensitive** to fine tuning once early stopping is used.

**Missing values and categories.** Let us compare the native treatment with median imputation and with encoding the categories as arbitrary integer codes.

```python
def auc_lgb(A, B):
    m = lgb.LGBMClassifier(n_estimators=800, learning_rate=0.05, num_leaves=15, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, n_jobs=1, random_state=0, verbose=-1)
    Aa, Av, ya_, yv_ = train_test_split(A, ytr, test_size=0.2, stratify=ytr, random_state=1)
    m.fit(Aa, ya_, eval_set=[(Av, yv_)], callbacks=[lgb.early_stopping(30, verbose=False)])
    return round(roc_auc_score(yte, m.predict_proba(B)[:, 1]), 4)
Ai, Bi = Xtr_c.copy(), Xte_c.copy(); Ai[num] = Ai[num].fillna(Xtr[num].median()); Bi[num] = Bi[num].fillna(Xtr[num].median())
Ak, Bk = Xtr_c.copy(), Xte_c.copy()
for c in cat: Ak[c], Bk[c] = Xtr_c[c].cat.codes, Xte_c[c].cat.codes
print({"native": auc_lgb(Xtr_c, Xte_c), "missing values imputed": auc_lgb(Ai, Bi), "categories as integer codes": auc_lgb(Ak, Bk)})
```
<!--output-->
```text
{'native': 0.9026, 'missing values imputed': 0.9028, 'categories as integer codes': 0.9027}
```

The gaps are small on these data, but the native treatment costs nothing. Try **deliberately deleting** 40% of the values of `recency_days` at random, then at random **for the churners only** (an informative absence): imputation loses the "missing" information, the native treatment keeps it.

### Application 2.8 — The match of the models, with a paired comparison

*Section 2.4.7 of the book.* **Goal**: compare three models properly: **repeated** cross-validation, **paired** differences, corrected test.

**Step 1: repeated cross-validation, 5 folds × 3 repetitions** (the same folds for all the models).

```python
from sklearn.model_selection import RepeatedStratifiedKFold
rcv = RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=0)
mods = {"logistic": (make_pipeline(pre_lin, LogisticRegression(C=0.3, max_iter=1000)), Xtr),
        "forest": (RandomForestClassifier(100, min_samples_leaf=5, max_features="sqrt", n_jobs=1, random_state=0), Xtr_o),
        "boosting": (HistGradientBoostingClassifier(learning_rate=0.05, max_iter=200, early_stopping=False, categorical_features="from_dtype", random_state=0), Xtr_c)}
S = {k: cross_val_score(m, A, ytr, cv=rcv, scoring="roc_auc") for k, (m, A) in mods.items()}
print(pd.DataFrame({k: [v.mean(), v.std()] for k, v in S.items()}, index=["mean", "std (15 folds)"]).round(4))
```
<!--output-->
```text
                logistic  forest  boosting
mean              0.8603  0.8856    0.8898
std (15 folds)    0.0117  0.0131    0.0096
```

**Step 2: the paired differences.** For each fold, we compute the difference in AUC between two models; a **corrected** Student's t-test (Nadeau and Bengio) takes into account the fact that the training sets overlap: to get the variance of the mean difference, we multiply the variance of the differences by $\frac1k+\frac{n_{test}}{n_{train}}$ instead of $\frac1k$ ($k=15$ folds here).

```python
from scipy import stats
def compare(a, b):
    d = S[a] - S[b]; k = len(d); n_test, n_train = len(ytr) // 5, len(ytr) - len(ytr) // 5
    var_corr = d.var(ddof=1) * (1 / k + n_test / n_train)
    t = d.mean() / np.sqrt(var_corr); p = 2 * stats.t.sf(abs(t), k - 1)
    return {"mean AUC gap": round(d.mean(), 4), "corrected t": round(t, 2), "p": round(p, 4)}
print("boosting - logistic:", compare("boosting", "logistic")); print("boosting - forest  :", compare("boosting", "forest"))
```
<!--output-->
```text
boosting - logistic: {'mean AUC gap': np.float64(0.0295), 'corrected t': np.float64(9.35), 'p': np.float64(0.0)}
boosting - forest  : {'mean AUC gap': np.float64(0.0042), 'corrected t': np.float64(0.99), 'p': np.float64(0.3392)}
```


Boosting clearly beats logistic regression (gap 0.0295, $p<0.001$). Against the forest, the gap is 0.004 with $p=0.339$: at this level of precision, the difference is not established.

> ⚠️ **The ordinary Student's t-test** on these 15 differences would ignore the overlap between the training sets and would be **too optimistic** (it would reject equality too often). The correction above is the recommended practice.

### Application 2.9 — Classic models and the curse of dimensionality

*Section 2.5 of the book.* **Goal**: measure how k-NN and boosting react when **useless** features are added.

```python
from sklearn.neighbors import KNeighborsClassifier
rng = np.random.default_rng(2)
rows = []
for k_noise in (0, 20, 100, 300):
    noise_tr, noise_te = rng.normal(size=(len(Xtr), k_noise)), rng.normal(size=(len(Xte), k_noise))
    pre = pre_lin.fit(Xtr, ytr); A, B = pre.transform(Xtr), pre.transform(Xte)
    A = np.hstack([A.toarray() if hasattr(A, "toarray") else A, noise_tr]); B = np.hstack([B.toarray() if hasattr(B, "toarray") else B, noise_te])
    knn = KNeighborsClassifier(75).fit(A, ytr)
    hgb = HistGradientBoostingClassifier(learning_rate=0.1, max_iter=100, early_stopping=False, random_state=0).fit(np.hstack([Xtr_o.fillna(Xtr_o.median()).to_numpy(), noise_tr]), ytr)
    rows.append({"noise features added": k_noise, "k-NN AUC": round(roc_auc_score(yte, knn.predict_proba(B)[:, 1]), 4),
                 "boosting AUC": round(roc_auc_score(yte, hgb.predict_proba(np.hstack([Xte_o.fillna(Xtr_o.median()).to_numpy(), noise_te]))[:, 1]), 4)})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
 noise features added  k-NN AUC  boosting AUC
                    0    0.8562        0.9011
                   20    0.8442        0.9015
                  100    0.8166        0.8981
                  300    0.7975        0.9024
```


k-NN goes from 0.856 to 0.797 when 300 pure noise features are added: the distances are drowned. Boosting, which **chooses** the features at each split, goes from 0.901 to 0.902. This illustrates, on the shop's customers, the difference between a model that **measures distances** and a model that **selects**.

### Application 2.10 — Ordered encoding and stacking without leakage

*Section 2.6 of the book.* **Goal**: implement the ordered encoding of a category, compare it with naive encoding, then stack two models while respecting out-of-fold validation.

**Step 1: a feature with many levels, encoded in two ways.** We cross the city with the ten-year age group: about 140 "neighborhoods" of a few dozen customers. We encode them with the mean of the target, **naively** (including the customer) and then in an **ordered** way (only the customers who come before them in a random order), and we measure the AUC of a logistic model on this single column, on the training set **and** on the test set.

```python
rng = np.random.default_rng(0)
q_tr = (Xtr["city"] + "_" + (Xtr["age"] // 10).astype(int).astype(str)).to_numpy()
q_te = (Xte["city"] + "_" + (Xte["age"] // 10).astype(int).astype(str)).to_numpy()
prior, a = ytr.mean(), 20
stat = pd.DataFrame({"q": q_tr, "y": ytr.to_numpy()}).groupby("q")["y"].agg(["sum", "count"])
enc_naive = pd.Series(q_tr).map(stat["sum"] / stat["count"]).to_numpy()               # mean of the target, customer included
enc_te = pd.Series(q_te).map((stat["sum"] + a * prior) / (stat["count"] + a)).fillna(prior).to_numpy()
total, nb, enc_ord = {}, {}, np.zeros(len(q_tr))
for i in rng.permutation(len(q_tr)):                                                  # ORDERED encoding: only the customers who come before
    z = q_tr[i]; enc_ord[i] = (total.get(z, 0.0) + a * prior) / (nb.get(z, 0) + a)
    total[z] = total.get(z, 0.0) + ytr.iloc[i]; nb[z] = nb.get(z, 0) + 1
def auc_tr_te(e_tr):
    m = LogisticRegression().fit(e_tr.reshape(-1, 1), ytr)
    return round(roc_auc_score(ytr, m.predict_proba(e_tr.reshape(-1, 1))[:, 1]), 4), round(roc_auc_score(yte, m.predict_proba(enc_te.reshape(-1, 1))[:, 1]), 4)
print(len(stat), "levels; naive (training AUC, test AUC):", auc_tr_te(enc_naive), "; ordered:", auc_tr_te(enc_ord))
```
<!--output-->
```text
134 levels; naive (training AUC, test AUC): (0.7545, 0.7135) ; ordered: (0.7019, 0.7135)
```


With 134 levels (about 67 customers each), naive encoding gives an AUC of 0.754 on the training set but only 0.714 on the test set: the gap is the **leakage** (the customer contributed to the value that describes them). Ordered encoding gives 0.702 on the training set and 0.714 on the test set: **training and test tell the same story**, which is the sign of an honest feature. The rarer the levels, the wider the gap (see the book's zone identifier, 2.6.1).

**Step 2: out-of-fold stacking of two models.**

```python
from sklearn.model_selection import cross_val_predict
from scipy.special import logit
bases = [(make_pipeline(pre_lin, LogisticRegression(C=0.3, max_iter=1000)), Xtr, Xte),
         (HistGradientBoostingClassifier(learning_rate=0.05, max_iter=200, early_stopping=False, categorical_features="from_dtype", random_state=0), Xtr_c, Xte_c)]
oof = np.column_stack([cross_val_predict(m, A, ytr, cv=cv5, method="predict_proba")[:, 1] for m, A, _ in bases])
pte = np.column_stack([m.fit(A, ytr).predict_proba(B)[:, 1] for m, A, B in bases])
L = lambda P: logit(np.clip(P, 1e-4, 1 - 1e-4))
meta = LogisticRegression().fit(L(oof), ytr)
print("coefficients of the meta-model (logistic, boosting):", meta.coef_[0].round(2))
print("test AUC: logistic", round(roc_auc_score(yte, pte[:, 0]), 4), "| boosting", round(roc_auc_score(yte, pte[:, 1]), 4), "| stack", round(roc_auc_score(yte, meta.predict_proba(L(pte))[:, 1]), 4))
```
<!--output-->
```text
coefficients of the meta-model (logistic, boosting): [0.2  0.68]
test AUC: logistic 0.8659 | boosting 0.9032 | stack 0.9028
```


The stack learns to give most of the weight to boosting (0.68) and a smaller weight to the linear model (0.20). But its test AUC (0.903) is not higher than that of boosting alone (0.903): the linear model brings almost nothing new (remember the high correlations between models, section 2.6.2). Check that, if you train the meta-model on predictions **made on the training set** (`m.fit(A, ytr).predict_proba(A)`), the weight of the most "overfitted" model swells.

## Exercises

### Exercise 2.1 ⭐ — Which loss for which margin? (section 2.1.1)

For margins $m=-1$, $0.5$ and $3$, compute the hinge loss $\max(0,1-m)$, the logistic loss $\ln(1+e^{-m})$ and the squared loss $(1-m)^2$. Which one punishes a **very well classified** customer? Which one completely ignores the examples with a margin above 1?

### Exercise 2.2 ⭐⭐ — One gradient step (section 2.1.3)

Three customers: $x=(0,\,1,\,2)$, $y=(0,\,1,\,1)$. Starting from $w=0$, $b=0$, compute the gradient of the average logistic loss with respect to $w$ and $b$, then the new parameters after a step with $\eta=0.4$. Compute the loss before and after.

### Exercise 2.3 ⭐⭐ — Thresholding versus shrinkage (section 2.1.5)

In the orthonormal case, the unpenalized estimates are $z=(2.4,\ -0.7,\ 0.2)$. Give the coefficients of the Lasso ($\operatorname{sign}(z)(|z|-\lambda)_+$) and of Ridge ($z/(1+\lambda)$) for $\lambda=0.5$. How many features does the Lasso keep? From what value of $\lambda$ does it eliminate the second feature?

### Exercise 2.4 ⭐ — Which split should we choose? (section 2.2.3)

A node contains 100 customers, 30 of whom left. Split A sends 40 customers (25 of whom left) to the left and 60 (5 of whom left) to the right. Split B sends 70 customers (20 of whom left) to the left and 30 (10 of whom left) to the right. Compute the Gini impurity of the node and the gain of each split. Which one does the tree choose?

### Exercise 2.5 ⭐⭐ — A regression tree (section 2.2.4)

Eight customers: $x=(1,2,3,4,5,6,7,8)$, spend $y=(5,7,6,8,30,28,33,31)$. Find the best split of the form "$x\le s$" in terms of the sum of squared deviations, then the prediction of each leaf and the residual sum of squares.

### Exercise 2.6 ⭐⭐⭐ — Cost-complexity pruning (section 2.2.5)

A sequence of nested trees has the following numbers of leaves and training errors: $T_0$ (7 leaves, error 10), $T_1$ (5, 12), $T_2$ (3, 18), $T_3$ (1, 30). For each tree, compute $R_\alpha(T)=R(T)+\alpha|T|$ with $\alpha=0.5$, $2$ and $5$. Which tree is optimal for each $\alpha$? From what value of $\alpha$ do we move from $T_0$ to $T_1$, from $T_1$ to $T_2$, from $T_2$ to $T_3$?

### Exercise 2.7 ⭐⭐ — How many trees? (section 2.3.2)

Some trees have variance $\sigma^2=4$ and correlation $\rho=0.2$. (a) What is the variance of the average of $B=25$ trees? (b) What is the limit as $B\to\infty$? (c) How many trees are needed for the "avoidable" part $\frac{1-\rho}{B}\sigma^2$ to be at most 10% of the irreducible part? (d) What does the limit become if a random forest brings $\rho$ down to 0.1?

### Exercise 2.8 ⭐⭐ — Out-of-bag customers (section 2.3.4)

A forest has $B=300$ trees on $n=9{,}000$ customers. (a) How many distinct customers does a bootstrap sample contain on average? (b) For a given customer, how many trees have never seen them, on average? (c) With only $B=10$ trees, what is the probability that a given customer is **out-of-bag for none** of the trees?

### Exercise 2.9 ⭐⭐ — Two rounds of boosting (section 2.4.1)

Five customers, $x=(1,2,3,4,5)$ and $y=(2,4,3,11,15)$. With stumps and a learning rate $\nu=0.5$: compute $F_0$, the residuals, the first stump (best split by sum of squares), $F_1$, then the new residuals.

### Exercise 2.10 ⭐⭐⭐ — XGBoost leaf value and gain (section 2.4.3)

A node contains six customers with gradients $g=(-0.5,\ -0.5,\ -0.4,\ 0.5,\ 0.4,\ -0.6)$ and Hessians $h=(0.25,\ 0.25,\ 0.24,\ 0.25,\ 0.24,\ 0.24)$, $\lambda=2$, $\gamma=0.1$. (a) The leaf value if we do not split. (b) The gain of split C1, which separates customers $\{1,2,3\}$ from customers $\{4,5,6\}$, and of split C2, which separates $\{1,2,6\}$ from $\{3,4,5\}$. (c) Which one should we choose, and is it made?

### Exercise 2.11 ⭐⭐ — Naive Bayes with smoothing (section 2.5.3)

Among 20 customers (8 left, 12 stayed), we observe: $P(\text{no ticket}\mid\text{left})=2/8$, $P(\text{no ticket}\mid\text{stayed})=9/12$, $P(\text{email never opened}\mid\text{left})=0/8$, $P(\text{email never opened}\mid\text{stayed})=3/12$. (a) The probability of churn of a customer with no ticket who never opened the email, without smoothing. (b) What problem does the 0 raise? (c) Redo the calculation with Laplace smoothing (add 1 to the numerator and 2 to the denominator of each conditional probability).

### Exercise 2.12 ⭐⭐⭐ — Why averaging correlated models brings little (section 2.6.2)

Two models have the same error variance $\sigma^2=1$ and an error correlation $\rho_e$. (a) What is the error variance of their average? Compute it for $\rho_e=0$, $0.5$ and $0.9$. (b) If the second model has an error variance $\sigma_2^2=4$ (it is clearly less good) and $\rho_e=0$, is the **equal** average better than the first model alone? Which optimal weighting $(w,1-w)$ minimizes the variance? (c) Simulate (b) with 100,000 draws.

## Solutions

### Solution 2.1

```python
m = np.array([-1.0, 0.5, 3.0])
print(pd.DataFrame({"margin": m, "hinge": np.maximum(0, 1 - m), "logistic": np.log1p(np.exp(-m)), "squared": (1 - m) ** 2}).round(3).to_string(index=False))
```
<!--output-->
```text
 margin  hinge  logistic  squared
   -1.0    2.0     1.313     4.00
    0.5    0.5     0.474     0.25
    3.0    0.0     0.049     4.00
```

The **squared** loss punishes the very well classified customer ($m=3$: $(1-3)^2=4$): this is absurd for classification. The **hinge** loss is exactly 0 as soon as $m\ge1$: examples that are classified correctly with a sufficient margin are **ignored** (the others are the support vectors). The logistic loss stays slightly positive (0.049 for $m=3$) and keeps pushing towards larger margins.

### Solution 2.2

With $w=b=0$, $p_i=0.5$; errors $p_i-y_i=(0.5,\ -0.5,\ -0.5)$. So $\partial L/\partial w=\frac13[0.5\times0+(-0.5)\times1+(-0.5)\times2]=-0.5$ and $\partial L/\partial b=\frac13(0.5-0.5-0.5)=-\frac16\approx-0.1667$. After the step $\eta=0.4$: $w=0.2$, $b=0.0667$.

```python
x3, y3 = np.array([0.0, 1.0, 2.0]), np.array([0, 1, 1])
def loss3(w, b):
    p = 1 / (1 + np.exp(-(w * x3 + b))); return -np.mean(y3 * np.log(p) + (1 - y3) * np.log(1 - p))
print("gradient:", np.mean((0.5 - y3) * x3), np.mean(0.5 - y3), "| parameters:", 0.4 * 0.5, 0.4 / 6, "| losses:", round(loss3(0, 0), 4), "->", round(loss3(0.2, 0.4 / 6), 4))
```
<!--output-->
```text
gradient: -0.5 -0.16666666666666666 | parameters: 0.2 0.06666666666666667 | losses: 0.6931 -> 0.5942
```

### Solution 2.3

Lasso: $(2.4-0.5,\ -(0.7-0.5),\ 0)=(1.9,\ -0.2,\ 0)$: **two** features kept (the third, $|0.2|<0.5$, is set to zero). Ridge: $z/1.5=(1.6,\ -0.467,\ 0.133)$: none is set to zero. The Lasso eliminates the second feature as soon as $\lambda\ge0.7$.

### Solution 2.4

$G(\text{node})=1-0.3^2-0.7^2=0.42$. Split A: left $p=\frac{25}{40}=0.625$, $G=1-0.625^2-0.375^2=0.469$; right $p=\frac5{60}$, $G=0.153$; impurity $=0.4\times0.469+0.6\times0.153=0.279$; **gain $0.141$**. Split B: left $p=\frac{20}{70}$, $G=0.408$; right $p=\frac13$, $G=0.444$; impurity $=0.7\times0.408+0.3\times0.444=0.419$; gain $0.001$. The tree chooses **A**: B separates almost nothing (the two groups stay about as mixed as the node).

```python
def gini2(p): return 1 - p ** 2 - (1 - p) ** 2
g0 = gini2(0.3)
print({"A": round(g0 - 0.4 * gini2(25 / 40) - 0.6 * gini2(5 / 60), 4), "B": round(g0 - 0.7 * gini2(20 / 70) - 0.3 * gini2(10 / 30), 4)})
```
<!--output-->
```text
{'A': 0.1408, 'B': 0.001}
```

### Solution 2.5

The $y$ go from 5-8 (customers 1 to 4) to 28-33 (customers 5 to 8): the natural split is $x\le4.5$.

```python
xr, yr = np.arange(1, 9), np.array([5, 7, 6, 8, 30, 28, 33, 31.0])
sse = lambda v: ((v - v.mean()) ** 2).sum()
res = {s + 0.5: sse(yr[xr <= s]) + sse(yr[xr > s]) for s in range(1, 8)}
best = min(res, key=res.get)
print({k: round(v, 1) for k, v in res.items()}); print("best split: x <=", best, "| leaves:", yr[xr <= best].mean(), yr[xr > best].mean(), "| SSE:", round(res[best], 1), "| SSE before:", sse(yr))
```
<!--output-->
```text
{1.5: np.float64(961.7), 2.5: np.float64(753.3), 3.5: np.float64(420.0), 4.5: np.float64(18.0), 5.5: np.float64(459.5), 6.5: np.float64(684.0), 7.5: np.float64(991.4)}
best split: x <= 4.5 | leaves: 6.5 30.5 | SSE: 18.0 | SSE before: 1170.0
```

On the left the mean is $\frac{5+7+6+8}4=6.5$ (sum of squares $2.25+0.25+0.25+2.25=5$), on the right $\frac{30+28+33+31}4=30.5$ (sum $0.25+6.25+6.25+0.25=13$): residual sum $18$, against 1,170 before the split (overall mean 18.5).

### Solution 2.6

```python
trees = {"T0": (7, 10), "T1": (5, 12), "T2": (3, 18), "T3": (1, 30)}
tab = pd.DataFrame({f"alpha = {a}": {k: R + a * L for k, (L, R) in trees.items()} for a in (0.5, 2, 5)})
print(tab.round(1)); print(tab.idxmin().to_dict())
```
<!--output-->
```text
    alpha = 0.5  alpha = 2  alpha = 5
T0         13.5         24         45
T1         14.5         22         37
T2         19.5         24         33
T3         30.5         32         35
{'alpha = 0.5': 'T0', 'alpha = 2': 'T1', 'alpha = 5': 'T2'}
```

$\alpha=0.5$: $T_0$ ($10+3.5=13.5$); $\alpha=2$: $T_1$ ($12+10=22$ against $24$ for $T_0$ and $24$ for $T_2$); $\alpha=5$: $T_2$ ($18+15=33$ against $37$ for $T_1$ and $35$ for $T_3$). The switching thresholds are $\frac{R(T_{k+1})-R(T_k)}{|T_k|-|T_{k+1}|}$: from $T_0$ to $T_1$, $\frac{12-10}{7-5}=1$; from $T_1$ to $T_2$, $\frac{18-12}{5-3}=3$; from $T_2$ to $T_3$, $\frac{30-18}{3-1}=6$.

### Solution 2.7

(a) $\rho\sigma^2+\frac{1-\rho}B\sigma^2=0.2\times4+\frac{0.8\times4}{25}=0.8+0.128=0.928$. (b) $\rho\sigma^2=0.8$. (c) We want $\frac{(1-\rho)\sigma^2}{B}\le0.1\,\rho\sigma^2$, that is, $B\ge\frac{1-\rho}{0.1\rho}=\frac{0.8}{0.02}=40$ trees. (d) The limit falls to $0.1\times4=0.4$: decorrelation halves the floor.

```python
f = lambda B, rho, s2=4: rho * s2 + (1 - rho) * s2 / B
print(f(25, 0.2), f(10**9, 0.2), f(40, 0.2) - 0.8, 0.1 * 0.8, f(10**9, 0.1))
```
<!--output-->
```text
0.928 0.8000000032000001 0.07999999999999996 0.08000000000000002 0.40000000360000004
```

### Solution 2.8

(a) $n\bigl(1-(1-\frac1n)^n\bigr)\approx0.632\times9{,}000\approx5{,}689$ distinct customers. (b) A tree does not see a given customer with probability $0.368$: $300\times0.368\approx110$ trees on average. (c) The customer is out-of-bag for a tree with probability $0.368$, so for **none** of the 10 with probability $(1-0.368)^{10}=0.632^{10}\approx0.0102$: about **1 customer in 100** would have no out-of-bag prediction.

```python
n = 9000; p_out = (1 - 1 / n) ** n
print(round(n * (1 - p_out)), round(300 * p_out, 1), round((1 - p_out) ** 10, 4))
```
<!--output-->
```text
5689 110.4 0.0102
```

### Solution 2.9

$F_0=\frac{2+4+3+11+15}5=7$; residuals $r=(-5,\ -3,\ -4,\ 4,\ 8)$. Best split: $x\le3$ (means of the residuals $-4$ on the left and $+6$ on the right; the code gives the details of all the splits). Stump: $-4$ on the left, $+6$ on the right; with $\nu=0.5$: $F_1=7-2=5$ for $x\le3$ and $7+3=10$ for $x\ge4$. New residuals: $y-F_1=(-3,\ -1,\ -2,\ 1,\ 5)$.

```python
xs5, ys5 = np.arange(1, 6), np.array([2, 4, 3, 11, 15.0])
r = ys5 - ys5.mean(); sse5 = lambda v: ((v - v.mean()) ** 2).sum()
print("F0 =", ys5.mean(), "| residuals:", r, "| sum of squares by split:", {s + 0.5: round(sse5(r[:s]) + sse5(r[s:]), 2) for s in range(1, 5)})
F1 = np.where(xs5 <= 3, ys5.mean() + 0.5 * r[:3].mean(), ys5.mean() + 0.5 * r[3:].mean()); print("F1 =", F1, "| residuals 2:", ys5 - F1)
```
<!--output-->
```text
F0 = 7.0 | residuals: [-5. -3. -4.  4.  8.] | sum of squares by split: {1.5: np.float64(98.75), 2.5: np.float64(76.67), 3.5: np.float64(10.0), 4.5: np.float64(50.0)}
F1 = [ 5.  5.  5. 10. 10.] | residuals 2: [-3. -1. -2.  1.  5.]
```


The split $x\le3$ is the best: the sum of squares of the residuals falls to 10 (left: $(-5+4)^2+(-3+4)^2+0=2$; right: $(4-6)^2+(8-6)^2=8$), against 98.8 for $x\le1$, 76.7 for $x\le2$ and 50 for $x\le4$. At round 2, customer 5, whose residual is still 5, would be the target of the next stump.

### Solution 2.10

(a) $G=\sum g=-0.5-0.5-0.4+0.5+0.4-0.6=-1.1$; $H=1.47$; $w^*=-\frac{G}{H+\lambda}=\frac{1.1}{3.47}\approx0.317$.

```python
g = np.array([-0.5, -0.5, -0.4, 0.5, 0.4, -0.6]); h = np.array([0.25, 0.25, 0.24, 0.25, 0.24, 0.24]); lam, gam = 2.0, 0.1
def gain(left):
    gl, hl = g[left].sum(), h[left].sum(); gr, hr = g.sum() - gl, h.sum() - hl
    return 0.5 * (gl ** 2 / (hl + lam) + gr ** 2 / (hr + lam) - g.sum() ** 2 / (h.sum() + lam)) - gam
print("w* =", round(-g.sum() / (h.sum() + lam), 4), "| gain C1 =", round(gain([0, 1, 2]), 4), "| gain C2 =", round(gain([0, 1, 5]), 4))
```
<!--output-->
```text
w* = 0.317 | gain C1 = 0.0998 | gain C2 = 0.2386
```


(b) Split C1 separates $\{1,2,3\}$ ($G=-1.4$, $H=0.74$) from $\{4,5,6\}$ ($G=0.3$, $H=0.73$): gain 0.100. Split C2 separates $\{1,2,6\}$ ($G=-1.6$) from $\{3,4,5\}$ ($G=+0.5$): gain 0.239. (c) We choose the split with the **largest gain**, here C2: it gathers almost all the negative gradients on one side and puts the positive gradients together on the other. It is **made**, because its gain is positive after subtracting $\gamma$.

### Solution 2.11

(a) "Left" score: $\frac8{20}\times\frac28\times\frac08=0$; "stayed" score: $\frac{12}{20}\times\frac9{12}\times\frac3{12}=0.1125$; probability of churn $=0$. (b) A **zero** in a conditional probability cancels the whole product: the model claims that no customer who left can ever have "email never opened", and so rules out churn **for good**, on the basis of only 8 observations. (c) With smoothing: $P(\text{no ticket}\mid\text{left})=\frac{2+1}{8+2}=0.3$, $P(\text{email}\mid\text{left})=\frac{0+1}{8+2}=0.1$, $P(\text{no ticket}\mid\text{stayed})=\frac{10}{14}=0.714$, $P(\text{email}\mid\text{stayed})=\frac{4}{14}=0.286$. Scores: left $0.4\times0.3\times0.1=0.012$; stayed $0.6\times0.714\times0.286=0.1224$; probability of churn $\frac{0.012}{0.1344}\approx0.089$.

```python
sp = 8 / 20 * 3 / 10 * 1 / 10; sr = 12 / 20 * 10 / 14 * 4 / 14
print(round(sp, 4), round(sr, 4), round(sp / (sp + sr), 3))
```
<!--output-->
```text
0.012 0.1224 0.089
```

### Solution 2.12

(a) The variance of $\frac{e_1+e_2}2$ is $\frac{\sigma^2+\sigma^2+2\rho_e\sigma^2}4=\frac{(1+\rho_e)\sigma^2}2$: $0.5$ for $\rho_e=0$, $0.75$ for $\rho_e=0.5$, $0.95$ for $\rho_e=0.9$: the more correlated the errors, the less we gain (with independent errors, we divide by 2). (b) The equal average has variance $\frac{1+4}4=1.25$, **more** than the first model alone (1): blending with a clearly worse model makes us **lose**. The weighting $(w,1-w)$ minimizes $w^2\cdot1+(1-w)^2\cdot4$ at $w=\frac{4}{5}=0.8$ (weights inversely proportional to the variances), with a variance of $0.8$.

```python
rng = np.random.default_rng(0); e1, e2 = rng.normal(0, 1, 100000), rng.normal(0, 2, 100000)
print("alone:", round(e1.var(), 3), "| equal average:", round(((e1 + e2) / 2).var(), 3), "| weighted 0.8/0.2:", round((0.8 * e1 + 0.2 * e2).var(), 3))
```
<!--output-->
```text
alone: 1.0 | equal average: 1.256 | weighted 0.8/0.2: 0.802
```


---

# Chapter 3: Unsupervised Learning and Dimensionality Reduction — exercises and applications

> 🧭 This workbook chapter goes with chapter 3 of the book. The **applications** go through the studies of the book (segmenting, validating, reducing, drawing), step by step and with the code; the **exercises** are first worked by hand, then checked by computer. Data: the shop's 12,000 simulated customers (`data/customers_ml.csv`) and the handwritten digits of `scikit-learn` (a **real** dataset, built in). Prerequisites: chapter 3 of the book; Python with NumPy, pandas, scikit-learn.

## Applications

### Common setup

Run this once: it loads the customers, prepares the seven behavioral features (the logarithm of spend, then standardization) and imports the tools. All the applications reuse it. Run the cells in order: application 3.6 reuses the sample of 3.3, and applications 3.7 and 3.8 reuse the imports and the digits of 3.4.

```python
import warnings
import numpy as np
import pandas as pd
warnings.filterwarnings("ignore")
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import (silhouette_score, calinski_harabasz_score, davies_bouldin_score,
                             adjusted_rand_score, normalized_mutual_info_score)

c = pd.read_csv("data/customers_ml.csv")
cols = ["age", "orders_12m", "spend_12m", "recency_days",
        "promo_share", "email_open_rate", "promos_received_12m"]
X = c[cols].copy()
X["spend_12m"] = np.log1p(X["spend_12m"])          # very skewed amount: logarithm
Z = StandardScaler().fit_transform(X)
print(Z.shape, "| means ~ 0:", Z.mean(0).round(2).max(), "| standard deviations = 1:", Z.std(0).round(2).min())
```
<!--output-->
```text
(12000, 7) | means ~ 0: -0.0 | standard deviations = 1: 1.0
```

### Application 3.1 — Segmenting the customers from end to end (sections 3.1.1 to 3.1.7)

**Context.** The owner wants groups of customers so as to adapt her mailings. **Goal.** Go from the raw table to a justified segmentation: choice of $k$ with several criteria, stability, profiles, usefulness.

**Step 1 — Sweep $k$ with three internal criteria.** For each $k$ from 2 to 8, we fit k-means and compute the silhouette (on 4,000 customers), Calinski–Harabasz and Davies–Bouldin.

```python
rows, models = [], {}
for k in range(2, 9):
    km = KMeans(k, n_init=10, random_state=0).fit(Z)
    models[k] = km
    rows.append({"k": k, "silhouette": round(silhouette_score(Z, km.labels_, sample_size=4000, random_state=0), 3),
                 "CH": round(calinski_harabasz_score(Z, km.labels_)), "DB": round(davies_bouldin_score(Z, km.labels_), 3)})
criteria = pd.DataFrame(rows)
print(criteria.to_string(index=False))
```
<!--output-->
```text
 k  silhouette   CH    DB
 2       0.304 4041 1.193
 3       0.331 5040 1.118
 4       0.284 5135 1.271
 5       0.261 4678 1.311
 6       0.244 4241 1.321
 7       0.231 3825 1.428
 8       0.226 3520 1.334
```

**Reading.** The silhouette and Davies–Bouldin prefer $k=3$ ($0.331$ and $1.118$); Calinski–Harabasz peaks at $k=4$ ($5{,}135$). No criterion decides alone: keep a range ($3$ to $5$) and choose within it using stability and usefulness.

**Step 2 — Stability.** We draw 15 subsamples of 80%, refit, and compare with the reference model using the ARI.

```python
def stability(A, k, B=15):
    r = np.random.default_rng(0)
    ref = KMeans(k, n_init=10, random_state=0).fit(A)
    sc = []
    for b in range(B):
        idx = r.choice(len(A), int(0.8 * len(A)), replace=False)
        km = KMeans(k, n_init=5, random_state=b).fit(A[idx])
        sc.append(adjusted_rand_score(ref.predict(A[idx]), km.labels_))
    return round(float(np.mean(sc)), 3), round(float(np.std(sc)), 3)
print({k: stability(Z, k) for k in (3, 4, 5, 6)})
```
<!--output-->
```text
{3: (0.996, 0.004), 4: (0.986, 0.007), 5: (0.981, 0.016), 6: (0.964, 0.029)}
```

**Step 3 — Profiles and usefulness.** We keep $k=4$ and look, for each cluster, at its size, three behavioral features and its 90-day churn (which the segmentation has not seen).

```python
c["cluster"] = models[4].labels_
profile = c.groupby("cluster").agg(share=("age", lambda s: len(s) / len(c)), orders=("orders_12m", "mean"),
                                   recency=("recency_days", "mean"), promo_share=("promo_share", "mean"),
                                   churn=("churn_90d", "mean"), spend_6m=("spend_6m", "mean")).round(3)
print(profile.to_string())
```
<!--output-->
```text
         share  orders  recency  promo_share  churn  spend_6m
cluster                                                      
0        0.186   4.283   62.151        0.746  0.198    52.372
1        0.296   7.305   39.021        0.191  0.010   168.239
2        0.145   0.108  363.855        0.187  0.413    22.161
3        0.374   2.276   91.661        0.158  0.110    57.801
```

**Reading.** Four clear profiles. Cluster 1 (30% of the customers) gathers the loyal customers: $7.3$ orders, a recency of $39$ days, a churn of $1.0\%$, a 6-month spend of \$168. Cluster 2 (14.5%) gathers the dormant customers: $0.11$ orders, a recency of $364$ days, a churn of $41.3\%$. Cluster 0 is that of the bargain hunters ($74.6\%$ of purchases on promotion) and cluster 3, the largest ($37.4\%$), that of the regular occasional customers. Stability (step 2): the mean ARI is $0.996$, $0.986$, $0.981$ and $0.964$ for $k=3,\dots,6$: all these partitions are reproducible, so stability does not decide between $3$, $4$, $5$ and $6$.

**Going further.** Redo step 1 with `random_state=1`: do the criteria and the chosen $k$ change? Start again with only `age`, `recency_days` and `orders_12m`: what happens to the profiles?

### Application 3.2 — Validating against the hidden truth: initialization, scaling, transformation (sections 3.1.5 and 3.1.6)

**Goal.** Measure, with `true_segment`, what changes the ARI: the randomness of the initialization, the scaling, the transformation of spend.

**Step 1 — The randomness of the initialization.** Twenty seeds, with a single initialization per fit (`n_init=1`), then five seeds with ten initializations.

```python
def ari_seeds(A, n_init, seeds=range(20)):
    out = [adjusted_rand_score(c["true_segment"], KMeans(4, n_init=n_init, random_state=s).fit_predict(A)) for s in seeds]
    return round(float(np.mean(out)), 3), round(float(np.min(out)), 3), round(float(np.max(out)), 3)
print("n_init=1  (mean, min, max):", ari_seeds(Z, 1))
print("n_init=10 (mean, min, max):", ari_seeds(Z, 10, range(5)))
```
<!--output-->
```text
n_init=1  (mean, min, max): (0.486, 0.482, 0.489)
n_init=10 (mean, min, max): (0.487, 0.486, 0.489)
```

**Reading.** A surprise: on these well-structured data, the initialization matters **very little**: with a single initialization, the mean ARI is $0.486$ (from $0.482$ to $0.489$ over 20 seeds); with ten, $0.487$. Do not generalize: on messier data, `n_init=1` gives far more scattered results. Keep `n_init=10` (it is cheap insurance).

**Step 2 — Scaling and transformation.** We compare four preparations of the same features.

```python
from sklearn.preprocessing import RobustScaler, MinMaxScaler
raw = c[cols].to_numpy(dtype=float)
preparations = {"standardization (log of spend)": Z,
                "min-max (log of spend)": MinMaxScaler().fit_transform(X),
                "robust (log of spend)": RobustScaler().fit_transform(X),
                "standardization, raw spend": StandardScaler().fit_transform(raw)}
for name, A in preparations.items():
    lab = KMeans(4, n_init=10, random_state=0).fit_predict(A)
    print(f"{name:36s} ARI = {adjusted_rand_score(c['true_segment'], lab):.3f}   NMI = {normalized_mutual_info_score(c['true_segment'], lab):.3f}")
```
<!--output-->
```text
standardization (log of spend)       ARI = 0.487   NMI = 0.535
min-max (log of spend)               ARI = 0.502   NMI = 0.545
robust (log of spend)                ARI = 0.397   NMI = 0.498
standardization, raw spend           ARI = 0.354   NMI = 0.490
```

**Reading.** Scaling weighs much more than initialization: the ARI ranges from $0.354$ (raw spend) to $0.502$ (min-max). Standardization ($0.487$) is not the best here: min-max does slightly better ($0.502$) and **robust** scaling clearly worse ($0.397$), because it does not tame the extreme values of `promos_received_12m` and `orders_12m`. There is no universal scaling: **try several preparations** and judge them with the tests of 3.1.

### Application 3.3 — The gap statistic, written by hand (section 3.1.3)

**Goal.** Program the gap statistic and compare two references. To limit the computing time, we work on 3,000 customers drawn at random.

**Step 1 — The function.** For each $k$ from 1 to 8, we compute $\log W_k$ on the data, then on $B$ reference datasets; the gap is the mean over the references minus the value on the data, and Tibshirani's rule chooses the smallest $k$ such that $\mathrm{Gap}(k)\ge\mathrm{Gap}(k+1)-s_{k+1}$.

```python
def log_w(A, k):
    return np.log(KMeans(k, n_init=3, random_state=0).fit(A).inertia_)

def gap_statistic(A, reference, ks=range(1, 9), B=10, seed=0):
    r = np.random.default_rng(seed)
    lw = np.array([log_w(A, k) for k in ks])
    ref = np.array([[log_w(reference(A, r), k) for k in ks] for _ in range(B)])
    gap, s = ref.mean(0) - lw, ref.std(0) * np.sqrt(1 + 1 / B)
    ks = list(ks)
    choice = next((k for i, k in enumerate(ks[:-1]) if gap[i] >= gap[i + 1] - s[i + 1]), ks[-1])
    return gap.round(3), choice
```

**Step 2 — Two references.** Permuting the columns keeps the marginal distributions; the uniform box does not.

```python
subset = Z[np.random.default_rng(0).choice(len(Z), 3000, replace=False)]
perm = lambda A, r: np.column_stack([r.permutation(A[:, j]) for j in range(A.shape[1])])
unif = lambda A, r: r.uniform(A.min(0), A.max(0), A.shape)
for name, ref in (("permutation", perm), ("uniform box", unif)):
    gap, choice = gap_statistic(subset, ref)
    print(f"{name:15s} gap = {gap}  -> k selected: {choice}")
```
<!--output-->
```text
permutation     gap = [0.    0.17  0.374 0.486 0.503 0.484 0.447 0.44 ]  -> k selected: 5
uniform box     gap = [0.838 0.806 1.011 1.122 1.177 1.207 1.2   1.217]  -> k selected: 1
```

**Reading.** With the permutation, the gap increases then flattens out: it peaks at $k=5$ ($0.503$) and the rule selects $5$. With the uniform box, the gap is already $0.838$ for **a single cluster** and shows no clear maximum; here the rule stops at $k=1$ (in the book, with other reference draws, it stops at $k=6$: the choice **is not stable**). This proves that this reference is unsuited to skewed and correlated features.

**Going further.** Write a third reference: draw uniform points in the box that encloses the data **after rotation by PCA** (Tibshirani's variant), then rotate back. Does it change the $k$ selected?

### Application 3.4 — Reducing the handwritten digits: PCA, kernel, NMF, random projection (sections 3.2.2 to 3.2.6)

**Goal.** Compare five reductions with the same number of dimensions, through the accuracy of a classifier (5 nearest neighbors) in cross-validation. **Precaution**: the reduction is part of the model; we therefore put it **inside** a `Pipeline`, so that it is refitted on each training fold.

```python
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA, KernelPCA, NMF, TruncatedSVD
from sklearn.random_projection import GaussianRandomProjection
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import cross_val_score
d = load_digits(); Xd, yd = d.data / 16.0, d.target
reductions = {"PCA": lambda m: PCA(m), "truncated SVD": lambda m: TruncatedSVD(m, random_state=0),
              "kernel PCA (rbf, gamma=0.02)": lambda m: KernelPCA(m, kernel="rbf", gamma=0.02),
              "NMF": lambda m: NMF(m, init="nndsvda", random_state=0, max_iter=400),
              "random projection": lambda m: GaussianRandomProjection(m, random_state=0)}
rows = []
for name, f in reductions.items():
    row = {"method": name}
    for m in (5, 10, 20, 40):
        row[f"m={m}"] = round(cross_val_score(make_pipeline(f(m), KNeighborsClassifier(5)), Xd, yd, cv=5).mean(), 3)
    rows.append(row)
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
                      method   m=5  m=10  m=20  m=40
                         PCA 0.884 0.940 0.958 0.962
               truncated SVD 0.844 0.935 0.959 0.962
kernel PCA (rbf, gamma=0.02) 0.883 0.943 0.957 0.962
                         NMF 0.795 0.824 0.843 0.851
           random projection 0.586 0.757 0.905 0.934
```

**Reading.** At $m=40$, PCA, truncated SVD and kernel PCA reach the same accuracy ($0.962$); for $m=5$, PCA ($0.884$) and kernel PCA ($0.883$) are ahead of truncated SVD ($0.844$), which wastes one direction on the mean. **NMF** levels off at $0.851$: its positivity constraint makes the components readable, at the price of less well preserved information. The **random projection** is the weakest in low dimension ($0.586$ at $m=5$) but catches up as $m$ grows ($0.934$ at $40$): in line with Johnson–Lindenstrauss, which asks for many dimensions.

**Going further.** Vary the `gamma` of kernel PCA ($0.002$, $0.02$, $0.2$): from what value does the method deteriorate, and why?

### Application 3.5 — When clusters are not balls: DBSCAN and linkages (sections 3.3.1 and 3.3.2)

**Goal.** Explore the $(\varepsilon, m)$ grid of DBSCAN on two classic shapes, and compare with the hierarchical linkages.

```python
from sklearn.datasets import make_moons, make_circles
from sklearn.cluster import DBSCAN, AgglomerativeClustering
shapes = {"moons": make_moons(600, noise=0.07, random_state=0), "circles": make_circles(600, factor=0.4, noise=0.05, random_state=0)}
for name, (A, y) in shapes.items():
    print(name, "| k-means:", round(adjusted_rand_score(y, KMeans(2, n_init=10, random_state=0).fit_predict(A)), 3))
    for eps in (0.08, 0.12, 0.18, 0.25):
        row = [round(adjusted_rand_score(y, DBSCAN(eps=eps, min_samples=m).fit_predict(A)), 2) for m in (3, 5, 10, 20)]
        print(f"   epsilon = {eps:4.2f}  ARI for min_samples = 3, 5, 10, 20:", row)
```
<!--output-->
```text
moons | k-means: 0.252
   epsilon = 0.08  ARI for min_samples = 3, 5, 10, 20: [0.73, 0.54, 0.07, 0.0]
   epsilon = 0.12  ARI for min_samples = 3, 5, 10, 20: [1.0, 1.0, 0.97, 0.08]
   epsilon = 0.18  ARI for min_samples = 3, 5, 10, 20: [1.0, 1.0, 1.0, 0.99]
   epsilon = 0.25  ARI for min_samples = 3, 5, 10, 20: [1.0, 1.0, 1.0, 1.0]
circles | k-means: -0.001
   epsilon = 0.08  ARI for min_samples = 3, 5, 10, 20: [0.55, 0.52, 0.97, 0.01]
   epsilon = 0.12  ARI for min_samples = 3, 5, 10, 20: [0.99, 0.99, 0.54, 1.0]
   epsilon = 0.18  ARI for min_samples = 3, 5, 10, 20: [1.0, 1.0, 1.0, 0.88]
   epsilon = 0.25  ARI for min_samples = 3, 5, 10, 20: [1.0, 1.0, 1.0, 1.0]
```

**Reading.** On the moons as on the circles, k-means fails ($0.252$ and $-0.001$). DBSCAN succeeds (ARI $\approx1$) as soon as $\varepsilon$ is large enough, but the right value depends on `min_samples`: on the moons, $\varepsilon=0.12$ works for $m\le10$ but collapses at $m=20$ ($0.08$); on the circles, $\varepsilon=0.08$ with $m=10$ gives $0.97$ whereas $m=20$ gives $0.01$. Asking too much of the neighborhood makes the core points disappear: the larger $m$ is, the larger $\varepsilon$ must be.

```python
for name, (A, y) in shapes.items():
    res = {l: round(adjusted_rand_score(y, AgglomerativeClustering(2, linkage=l).fit_predict(A)), 3) for l in ("single", "complete", "average", "ward")}
    print(name, res)
```
<!--output-->
```text
moons {'single': 1.0, 'complete': 0.426, 'average': 0.557, 'ward': 0.557}
circles {'single': 1.0, 'complete': 0.236, 'average': 0.115, 'ward': 0.001}
```

**Reading.** **Single** linkage recovers both shapes perfectly ($1.0$ in both cases); the others fail, especially on the circles, where Ward linkage gives $0.001$. Single linkage follows chains of nearby points; it would be ruined by a little noise connecting the two shapes (try it by adding 20 random points).

### Application 3.6 — The EM algorithm, from pencil to library (section 3.3.3)

**Goal.** Write EM for a mixture of two normal distributions in dimension 1, check that the likelihood never goes down, then compare with `GaussianMixture`.

**Step 1 — Data and algorithm.** One hundred values drawn from $\mathcal N(0,\,1)$ (40%) and $\mathcal N(4,\,1.5^2)$ (60%).

```python
from scipy.stats import norm
r = np.random.default_rng(1)
x = np.concatenate([r.normal(0, 1, 40), r.normal(4, 1.5, 60)])
def em(x, mu, sd, pi, iterations=40):
    ll = []
    for _ in range(iterations):
        dens = pi * norm.pdf(x[:, None], mu, sd)                       # E step
        ll.append(np.log(dens.sum(1)).sum()); g = dens / dens.sum(1, keepdims=True)
        N = g.sum(0); mu = (g * x[:, None]).sum(0) / N                  # M step
        sd = np.sqrt((g * (x[:, None] - mu) ** 2).sum(0) / N); pi = N / len(x)
    return mu, sd, pi, np.array(ll)
mu, sd, pi, ll = em(x, np.array([1.0, 3.0]), np.array([1.0, 1.0]), np.array([0.5, 0.5]))
print("mu =", mu.round(3), "sd =", sd.round(3), "pi =", pi.round(3), "| the likelihood never goes down:", bool(np.all(np.diff(ll) >= -1e-9)))
```
<!--output-->
```text
mu = [0.358 4.135] sd = [1.166 0.933] pi = [0.489 0.511] | the likelihood never goes down: True
```

**Step 2 — Comparison with the library.**

```python
from sklearn.mixture import GaussianMixture
g = GaussianMixture(2, n_init=5, random_state=0).fit(x.reshape(-1, 1))
o = np.argsort(g.means_.ravel())
print("sklearn (default tol=1e-3, %d iterations): mu =" % g.n_iter_, g.means_.ravel()[o].round(3), "sd =", np.sqrt(g.covariances_.ravel())[o].round(3), "pi =", g.weights_[o].round(3))
g = GaussianMixture(2, n_init=5, random_state=0, tol=1e-9, max_iter=2000).fit(x.reshape(-1, 1)); o = np.argsort(g.means_.ravel())
print("sklearn (tol=1e-9, %d iterations)      : mu =" % g.n_iter_, g.means_.ravel()[o].round(3), "sd =", np.sqrt(g.covariances_.ravel())[o].round(3), "pi =", g.weights_[o].round(3))
print("EM written by hand, 2,000 iterations    : mu =", em(x, np.array([1.0, 3.0]), np.array([1.0, 1.0]), np.array([0.5, 0.5]), 2000)[0].round(3))
```
<!--output-->
```text
sklearn (default tol=1e-3, 3 iterations): mu = [0.331 4.115] sd = [1.147 0.947] pi = [0.483 0.517]
sklearn (tol=1e-9, 132 iterations)      : mu = [0.386 4.157] sd = [1.186 0.917] pi = [0.495 0.505]
EM written by hand, 2,000 iterations    : mu = [0.387 4.157]
```

**Reading.** After 40 iterations, the EM written by hand gives $\mu=(0.358,\ 4.135)$ and the likelihood never goes down, as the theory guarantees. The library gives $(0.331,\ 4.115)$ with its default tolerance (it stops after three iterations, as soon as the improvement drops below $10^{-3}$); with `tol=1e-9`, it converges to $\mu=(0.386,\ 4.157)$, **which is, to within a thousandth, what our EM gives after 2,000 iterations** $(0.387,\ 4.157)$. The true means were $0$ and $4$: the estimate is reasonable, with the error to be expected from a sample of 100 points. As for the BIC on the customers (step 3), the fall is steep from $k=3$ to $k=4$ ($31{,}244\to28{,}484$), then slow; the minimum is reached at $k=7$ ($27{,}577$) on this subsample of 3,000 customers: the BIC does not point to the same number as the criteria of 3.1, which illustrates once again that **a criterion is not a truth**.

**Step 3 — BIC on the customers.** We fit full-covariance mixtures, with 1 to 8 components, on the 3,000 customers of application 3.3.

```python
for k in range(1, 9):
    gm = GaussianMixture(k, n_init=3, random_state=0).fit(subset)
    print(k, round(gm.bic(subset)))
```
<!--output-->
```text
1 52124
2 45583
3 31244
4 28484
5 28113
6 27944
7 27577
8 27620
```

### Application 3.7 — t-SNE and UMAP: perplexity, neighbors, trustworthiness (sections 3.4.1 to 3.4.4)

**Goal.** Measure the effect of the hyperparameters on trustworthiness and on the accuracy of a classifier trained on the coordinates of the drawing. We work on 600 digits to keep the calculation short.

```python
from sklearn.manifold import TSNE, trustworthiness
import umap
idx = np.random.default_rng(0).choice(len(Xd), 600, replace=False)
Xs, ys = Xd[idx], yd[idx]
def assess(E):
    return round(trustworthiness(Xs, E, n_neighbors=10), 3), round(cross_val_score(KNeighborsClassifier(5), E, ys, cv=5).mean(), 3)
rows = []
for perp in (5, 30, 60):
    rows.append({"method": f"t-SNE, perplexity {perp}", "trustworthiness, accuracy": assess(TSNE(2, perplexity=perp, random_state=0, init="pca").fit_transform(Xs))})
for nv in (5, 15, 40):
    rows.append({"method": f"UMAP, {nv} neighbors", "trustworthiness, accuracy": assess(umap.UMAP(n_neighbors=nv, random_state=0).fit_transform(Xs))})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
              method trustworthiness, accuracy
 t-SNE, perplexity 5            (0.984, 0.985)
t-SNE, perplexity 30             (0.985, 0.97)
t-SNE, perplexity 60            (0.984, 0.975)
   UMAP, 5 neighbors            (0.982, 0.982)
  UMAP, 15 neighbors            (0.983, 0.968)
  UMAP, 40 neighbors            (0.983, 0.962)
```

**Reading.** Trustworthiness is almost identical everywhere ($0.982$ to $0.985$): all the settings preserve the neighborhoods well. Accuracy, on the other hand, is highest for the smallest neighborhoods ($0.985$ for t-SNE at perplexity $5$ against $0.970$ at $30$ and $0.975$ at $60$; $0.982$ for UMAP with $5$ neighbors, then $0.968$ and $0.962$ with $15$ and $40$): a small neighborhood separates the classes better **on the drawing**, even if the global structure is less well rendered. Remember: these accuracies are optimistic (transductive embedding).

**A word of caution.** The accuracy of a classifier on the coordinates of a drawing is **optimistic**: the embedding has seen **all** the data, including those of the test fold (it is a *transductive* embedding). For an honest measurement, fit UMAP on the training fold only and project the test fold with `transform`.

### Application 3.8 — Reducing before clustering: a pipeline on the customers (section 3.2.8)

**Goal.** Measure the effect of the number of components kept on the segmentation, with three tests: the silhouette in the reduced space, the ARI with the hidden truth and the **separation of churn** between clusters (usefulness).

```python
from sklearn.pipeline import make_pipeline
rows = []
for m in (2, 3, 4, 5, 7):
    pipe = make_pipeline(PCA(m), KMeans(4, n_init=10, random_state=0)).fit(Z)
    lab = pipe.predict(Z); R = pipe[0].transform(Z)
    churn = c.groupby(lab)["churn_90d"].mean()
    rows.append({"components": m, "variance kept": round(pipe[0].explained_variance_ratio_.sum(), 3),
                 "silhouette": round(silhouette_score(R, lab, sample_size=4000, random_state=0), 3),
                 "ARI": round(adjusted_rand_score(c["true_segment"], lab), 3),
                 "churn min - max": f"{churn.min():.3f} - {churn.max():.3f}"})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
 components  variance kept  silhouette   ARI churn min - max
          2          0.641       0.467 0.480   0.009 - 0.418
          3          0.762       0.381 0.489   0.013 - 0.409
          4          0.857       0.342 0.502   0.012 - 0.414
          5          0.932       0.312 0.479   0.010 - 0.412
          7          1.000       0.284 0.487   0.010 - 0.413
```

**Reading.** Keeping $4$ components ($85.7\%$ of the variance) gives the best ARI ($0.502$); $2$ components are almost enough ($0.480$). The separation of churn between clusters remains **stable** whatever $m$ (from about $1\%$ to about $41\%$): for the decision, the reduction costs nothing. Be careful with the `silhouette` column: it **decreases** with $m$ ($0.467\to0.284$), not because the clusters deteriorate, but because distances get closer to one another in higher dimension (3.2.1): we do not compare silhouettes computed in spaces of different dimensions.

## Exercises

### Exercise 3.1 ⭐ — Silhouette by hand (section 3.1.2)

Five points on a line: $1,\ 3,\ 7,\ 9,\ 11$, split into $A=\{1,3\}$ and $B=\{7,9,11\}$. Compute the silhouette of each point and the average silhouette.

### Exercise 3.2 ⭐⭐ — Calinski–Harabasz and Davies–Bouldin by hand (section 3.1.2)

For the same partition as in exercise 3.1, compute the within-cluster dispersion $W$, the between-cluster dispersion $B$, the Calinski–Harabasz index and the Davies–Bouldin index (with the average distance to the center as $s_j$).

### Exercise 3.3 ⭐⭐ — The adjusted Rand index from a cross table (section 3.1.5)

An algorithm sorts 70 customers into three clusters, while the truth has three classes. The cross table (rows: clusters found; columns: true classes) is

$$\begin{pmatrix}20&5&0\\3&15&2\\0&4&21\end{pmatrix}.$$

Compute the ARI and the purity.

### Exercise 3.4 ⭐⭐ — Inertia can only decrease (section 3.1.1)

Show that the minimal inertia $W_k^*$ of k-means satisfies $W_{k+1}^*\le W_k^*$, then explain why this monotonicity forbids choosing $k$ by minimizing the inertia. Check it numerically on the customers.

### Exercise 3.5 ⭐⭐ — Applying Tibshirani's rule (section 3.1.3)

A gap statistic gave, for $k=1,\dots,6$:
$\mathrm{Gap}=(0,\ 0.30,\ 0.62,\ 0.75,\ 0.77,\ 0.74)$ and $s=(0.01,\ 0.01,\ 0.01,\ 0.02,\ 0.04,\ 0.02)$.
Which $k$ does the rule "smallest $k$ such that $\mathrm{Gap}(k)\ge\mathrm{Gap}(k+1)-s_{k+1}$" select? What is the argmax of the gap? Why do the two differ?

### Exercise 3.6 ⭐ — Share of variance and reconstruction error (section 3.2.2)

The eigenvalues of the covariance matrix of six variables are $4.2,\ 2.1,\ 0.9,\ 0.5,\ 0.2,\ 0.1$. What share of the variance do $1$, $2$ and $3$ components keep? How many components does it take to keep at least $90\%$? What is the relative reconstruction error with $2$ components?

### Exercise 3.7 ⭐⭐ — The Johnson–Lindenstrauss lemma in numbers (section 3.2.6)

We have $n=10{,}000$ observations described by $p=50{,}000$ features. According to the bound in the book, what dimension $k$ guarantees that squared distances are preserved to within $\pm\varepsilon$ for $\varepsilon=0.25$, then for $\varepsilon=0.1$? Comment on the result in relation to $p$ and $n$.

### Exercise 3.8 ⭐⭐⭐ — The concentration of distances, proved (section 3.2.1)

Let $\mathbf X,\mathbf Y$ be two independent points, uniform in $[0,1]^d$. (a) Compute the expected value and the variance of $D^2=\|\mathbf X-\mathbf Y\|^2$. (b) Show that $\sqrt{\operatorname{Var}(D^2)}/\mathbb E[D^2]=\sqrt{1.4/d}$. (c) Deduce, by the delta method, the relative spread of $D$, and compare it with that of the book in dimensions 50 and 1,000.

### Exercise 3.9 ⭐⭐ — DBSCAN by hand in dimension 2 (section 3.3.1)

Nine points: $P_1(0,0)$, $P_2(1,0)$, $P_3(0,1)$, $P_4(1,1)$, $P_5(2,\,1.5)$, $P_6(5,5)$, $P_7(5.5,\,5)$, $P_8(5,\,5.5)$, $P_9(10,0)$. With $\varepsilon=1.2$ and $m=3$ (a point counts in its own neighborhood), classify each point (core, border, noise) and give the clusters.

### Exercise 3.10 ⭐⭐ — One EM iteration (section 3.3.3)

Four values $0,\ 2,\ 3,\ 6$, a mixture of two normal distributions with the same standard deviation $1$ and equal weights, with initial means $\mu_1=0$ and $\mu_2=6$. Compute the responsibilities, then the new means and weights after one iteration.

### Exercise 3.11 ⭐⭐ — Counting parameters, computing a BIC (section 3.3.3)

(a) How many free parameters does a Gaussian mixture with full covariances have, with $K$ components in dimension $p$? Evaluate for $p=7$, $K=4$, then $K=5$. (b) With $n=12{,}000$, $\ln\hat L_4=-52{,}500$ and $\ln\hat L_5=-51{,}300$, which $K$ minimizes the BIC? (c) By how much, at least, should the log-likelihood increase from $K=4$ to $K=5$ for the BIC to prefer $K=5$?

### Exercise 3.12 ⭐⭐ — The perplexity of t-SNE (section 3.4.1)

The probabilities of choosing each of the four neighbors of a point are $(0.5,\ 0.25,\ 0.125,\ 0.125)$. (a) Compute the entropy in bits, then the perplexity. (b) What is the perplexity of a uniform distribution over $m$ neighbors? (c) Interpret: what does "choosing perplexity $30$" mean?

## Solutions

### Solution 3.1

- Point $1$: $a=|1-3|=2$; $b=(6+8+10)/3=8$; $s=1-2/8=0.75$.
- Point $3$: $a=2$; $b=(4+6+8)/3=6$; $s=1-2/6\approx0.667$.
- Point $7$: $a=(|7-9|+|7-11|)/2=(2+4)/2=3$; $b=(|7-1|+|7-3|)/2=(6+4)/2=5$; $s=1-3/5=0.4$.
- Point $9$: $a=(2+2)/2=2$; $b=(8+6)/2=7$; $s=1-2/7\approx0.714$.
- Point $11$: $a=(4+2)/2=3$; $b=(10+8)/2=9$; $s=1-3/9\approx0.667$.

Average silhouette: $(0.75+0.667+0.4+0.714+0.667)/5\approx0.640$. Check:

```python
from sklearn.metrics import silhouette_samples
pts = np.array([[1.], [3.], [7.], [9.], [11.]]); lab = np.array([0, 0, 1, 1, 1])
print(silhouette_samples(pts, lab).round(3), silhouette_samples(pts, lab).mean().round(3))
```
<!--output-->
```text
[0.75  0.667 0.4   0.714 0.667] 0.64
```

### Solution 3.2

The means are $2$ (cluster $A$) and $9$ (cluster $B$); the overall mean is $31/5=6.2$.
$W=(1+1)+(4+0+4)=10$; $B=2(2-6.2)^2+3(9-6.2)^2=35.28+23.52=58.8$ (we check that $W+B=68.8=\sum(x_i-6.2)^2$).
$\mathrm{CH}=\dfrac{58.8/(2-1)}{10/(5-2)}=17.64$. Average distances to the center: $s_A=1$, $s_B=(2+0+2)/3\approx1.333$; distance between centers: $7$; $\mathrm{DB}=(1+1.333)/7\approx0.333$.

```python
print(round(calinski_harabasz_score(pts, lab), 2), round(davies_bouldin_score(pts, lab), 3))
```
<!--output-->
```text
17.64 0.333
```

### Solution 3.3

$\sum_{ij}\binom{n_{ij}}2=\binom{20}2+\binom52+\binom32+\binom{15}2+\binom22+\binom42+\binom{21}2=190+10+3+105+1+6+210=525$.
Row totals $25,20,25$: $\sum_i\binom{a_i}2=300+190+300=790$. Column totals $23,24,23$: $\sum_j\binom{b_j}2=253+276+253=782$. $\binom{70}2=2{,}415$.
Value expected by chance: $790\times782/2{,}415\approx255.8$; maximum: $(790+782)/2=786$.
$\mathrm{ARI}=\dfrac{525-255.8}{786-255.8}\approx0.508$. Purity: $(20+15+21)/70=0.8$: the purity (80%) looks much better than the ARI, which removes the part due to chance.

```python
M = np.array([[20, 5, 0], [3, 15, 2], [0, 4, 21]])
row, col = np.indices((3, 3))
found, true = np.repeat(row.ravel(), M.ravel()), np.repeat(col.ravel(), M.ravel())   # one row per customer
print(round(adjusted_rand_score(true, found), 3), M.max(axis=1).sum() / M.sum())
```
<!--output-->
```text
0.508 0.8
```

(Careful: purity takes the maximum of each **row**; here $20,15,21$.)

### Solution 3.4

*Proof.* Let $(C_1,\dots,C_k;\boldsymbol\mu_1,\dots,\boldsymbol\mu_k)$ be an optimal solution with $k$ clusters, of inertia $W_k^*$. If no cluster contains two distinct points, $W_k^*=0$ and there is nothing to prove. Otherwise, take a cluster $j$ with at least two distinct points and remove a point $\mathbf x$ from it to make a cluster of its own, with center $\mathbf x$: the inertia of this point becomes $0$, and that of cluster $j$, recomputed with its new mean, cannot increase (the mean minimizes the sum of squares). We obtain a partition into $k+1$ clusters of inertia $\le W_k^*$, so $W_{k+1}^*\le W_k^*$. In the extreme case ($k=n$), the inertia is zero. *Consequence*: minimizing the inertia over $k$ would always lead to the largest possible $k$; it can only be used to spot an **elbow**, or must be replaced by a criterion that penalizes $k$.

```python
print([round(KMeans(k, n_init=5, random_state=0).fit(Z).inertia_) for k in range(1, 9)])
```
<!--output-->
```text
[84000, 62970, 45645, 36775, 32812, 30349, 28889, 27542]
```

### Solution 3.5

Rule: $k=1$: $0\ge0.30-0.01$? no. $k=2$: $0.30\ge0.62-0.01$? no. $k=3$: $0.62\ge0.75-0.02=0.73$? no. $k=4$: $0.75\ge0.77-0.04=0.73$? **yes**: the rule selects $k=4$. The argmax is $k=5$ ($0.77$). The two differ because the rule accepts a smaller $k$ as soon as the next gain ($0.02$) is below the uncertainty of the estimate ($s_5=0.04$): it prefers the simpler model when the gain is statistically indistinguishable.

### Solution 3.6

Sum of the eigenvalues: $8$ (the total variance). Share of variance: $1$ component: $4.2/8=52.5\%$; $2$: $6.3/8=78.75\%$; $3$: $7.2/8=90\%$. So it takes **3** components to keep at least $90\%$. Relative reconstruction error with $2$ components: $1-0.7875=0.2125$, that is, $21.25\%$ (Eckart–Young theorem).

```python
ev = np.array([4.2, 2.1, 0.9, 0.5, 0.2, 0.1]); print(np.cumsum(ev) / ev.sum())
```
<!--output-->
```text
[0.525  0.7875 0.9    0.9625 0.9875 1.    ]
```

### Solution 3.7

$k\ge4\ln n/(\varepsilon^2/2-\varepsilon^3/3)$ with $\ln10{,}000\approx9.21$. For $\varepsilon=0.25$: denominator $0.03125-0.00521=0.02604$, so $k\ge1{,}415$ (the library gives $1{,}414$, because it truncates). For $\varepsilon=0.1$: $0.005-0.00033=0.00467$, so $k\ge7{,}895$ (the library gives $7{,}894$). We go from $50{,}000$ features to about $1{,}400$ (a reduction by a factor of 35) for $\pm25\%$ on the squared distances, but to $7{,}900$ (a factor of 6) for $\pm10\%$. The bound does not depend on $p$, and only logarithmically on $n$: it is precious when $p$ is huge, but it becomes **worse than trivial** when $\varepsilon$ is very small (it then asks for more than $p$ dimensions).

```python
from sklearn.random_projection import johnson_lindenstrauss_min_dim
print(johnson_lindenstrauss_min_dim(10_000, eps=0.25), johnson_lindenstrauss_min_dim(10_000, eps=0.1))
```
<!--output-->
```text
1414 7894
```

### Solution 3.8

(a) For one coordinate, $U=X_j-Y_j$ is triangular on $[-1,1]$: $\mathbb E[U^2]=\mathbb E[X^2]-2\mathbb E[X]\mathbb E[Y]+\mathbb E[Y^2]=\tfrac13-\tfrac12+\tfrac13=\tfrac16$ and $\mathbb E[U^4]=\tfrac1{15}$ (integral against the triangular density). Hence $\operatorname{Var}(U^2)=\tfrac1{15}-\tfrac1{36}=\tfrac7{180}$. Since the coordinates are independent, $\mathbb E[D^2]=d/6$ and $\operatorname{Var}(D^2)=7d/180$.
(b) $\dfrac{\sqrt{7d/180}}{d/6}=\sqrt{\dfrac{7\times36}{180\,d}}=\sqrt{\dfrac{1.4}{d}}$.
(c) By the delta method, the relative spread of $D=\sqrt{D^2}$ is half as large: $\approx0.5\sqrt{1.4/d}\approx0.5916/\sqrt d$. For $d=50$: $0.0837$; for $d=1{,}000$: $0.0187$. The book measures $0.086$ and $0.018$ (table of 3.2.1): the agreement is good.

```python
for d in (50, 1000): print(d, round(0.5 * np.sqrt(1.4 / d), 4))
```
<!--output-->
```text
50 0.0837
1000 0.0187
```

### Solution 3.9

Useful distances: $P_1P_2=P_1P_3=P_2P_4=P_3P_4=1$; $P_2P_3=P_1P_4=\sqrt2\approx1.414>1.2$; $P_4P_5=\sqrt{1+0.25}\approx1.118\le1.2$; $P_6P_7=P_6P_8=0.5$; $P_7P_8\approx0.707$.
Neighborhoods (including the point itself): $P_1:\{P_1,P_2,P_3\}$ (3, **core**); $P_2:\{P_2,P_1,P_4\}$ (3, core); $P_3:\{P_3,P_1,P_4\}$ (3, core); $P_4:\{P_4,P_2,P_3,P_5\}$ (4, core); $P_5:\{P_5,P_4\}$ (2, not a core point, but a neighbor of the core point $P_4$: **border**); $P_6,P_7,P_8$: each has 3 points: **core**; $P_9$: alone, **noise**. Clusters: $\{P_1,\dots,P_5\}$ and $\{P_6,P_7,P_8\}$; noise: $P_9$.

```python
P = np.array([[0, 0], [1, 0], [0, 1], [1, 1], [2, 1.5], [5, 5], [5.5, 5], [5, 5.5], [10, 0]])
db = DBSCAN(eps=1.2, min_samples=3).fit(P); print(db.labels_, [int(i) + 1 for i in sorted(db.core_sample_indices_)])
```
<!--output-->
```text
[ 0  0  0  0  0  1  1  1 -1] [1, 2, 3, 4, 6, 7, 8]
```

### Solution 3.10

Responsibility of cluster 1: $\gamma_1(x)=1/\big(1+e^{-[(x-6)^2-x^2]/2}\big)$. $x=0$: $(36-0)/2=18$, $\gamma_1\approx1$; $x=2$: $(16-4)/2=6$, $\gamma_1=1/(1+e^{-6})\approx0.9975$; $x=3$: $(9-9)/2=0$, $\gamma_1=0.5$; $x=6$: $(0-36)/2=-18$, $\gamma_1\approx0$.
New means: $\mu_1=\dfrac{0\times1+2\times0.9975+3\times0.5}{1+0.9975+0.5}\approx1.399$; with $\gamma_2=1-\gamma_1$: $\mu_2=\dfrac{2\times0.0025+3\times0.5+6\times1}{0+0.0025+0.5+1}\approx4.995$. Weights: $\pi_1=2.4975/4\approx0.624$ and $\pi_2\approx0.376$.

```python
xx = np.array([0.0, 2.0, 3.0, 6.0]); g = 1 / (1 + np.exp(-((xx - 6) ** 2 - xx ** 2) / 2)); G = np.column_stack([g, 1 - g])
print(g.round(4), (G * xx[:, None]).sum(0) / G.sum(0), G.sum(0) / 4)
```
<!--output-->
```text
[1.     0.9975 0.5    0.    ] [1.39940602 4.99506283] [0.62438184 0.37561816]
```

### Solution 3.11

(a) $q=Kp+K\dfrac{p(p+1)}2+(K-1)$: $p=7$ gives $K\times(7+28)+(K-1)=35K+K-1=36K-1$: $q=143$ for $K=4$, $q=179$ for $K=5$. (b) $\ln n=\ln12{,}000\approx9.393$. $\mathrm{BIC}_4=105{,}000+143\times9.393\approx106{,}343$; $\mathrm{BIC}_5=102{,}600+179\times9.393\approx104{,}281$: the BIC selects $K=5$. (c) We need $2\Delta\ln\hat L>(179-143)\ln n$, that is, $\Delta\ln\hat L>36\times9.393/2\approx169$: going to $K=5$ must gain **at least 169 units** of log-likelihood. Here, the gain is $1{,}200$: far beyond the threshold.

```python
n = 12000
print(round(105000 + 143 * np.log(n)), round(102600 + 179 * np.log(n)), round(36 * np.log(n) / 2, 1))
```
<!--output-->
```text
106343 104281 169.1
```

### Solution 3.12

(a) $H=-\sum p\log_2p=0.5\times1+0.25\times2+2\times0.125\times3=0.5+0.5+0.75=1.75$ bits; perplexity $2^{1.75}\approx3.36$. (b) For the uniform distribution over $m$ neighbors, $H=\log_2m$, so the perplexity is exactly $m$. (c) Choosing perplexity $30$ amounts to setting, for **each** point, the width $\sigma_i$ so that its neighborhood distribution has the same entropy as a uniform distribution over about $30$ neighbors: it is an **effective** number of neighbors, which adapts to the local density.

```python
p = np.array([0.5, 0.25, 0.125, 0.125]); print(2 ** (-(p * np.log2(p)).sum()))
```
<!--output-->
```text
3.363585661014858
```


---

# Chapter 4: Feature Engineering and Imbalanced Data — exercises and applications

> 🧭 This workbook chapter goes with chapter 4 of the book. The **applications** go through, step by step, what the book only summarized: a complete pipeline, target encoding written by hand, the comparison of strategies for missing values, the creation of features, the strategies for rare classes, feature selection and SMOTE. The **exercises** (by hand first, then with code) are solved at the end. Data: `customers_ml.csv` (customer churn, 14%) and `transactions.csv` (fraud, 0.8%). Prerequisites: sections 4.1 to 4.5 of the book, depending on the exercise.

## Setup

A single cell loads the data and makes the split of the book again (75% / 25%, stratified, seed 0); the applications use it.

```python
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split, cross_val_score, cross_validate, StratifiedKFold, cross_val_predict
from sklearn.metrics import roc_auc_score, average_precision_score, precision_score, recall_score, f1_score
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline

customers = pd.read_csv("data/customers_ml.csv")
y = customers["churn_90d"]
tr, te = train_test_split(customers.index, test_size=0.25, random_state=0, stratify=y)
ytr, yte = y[tr], y[te]
NUM = ["age", "tenure_months", "orders_12m", "spend_12m", "recency_days", "returns_12m",
       "support_tickets_12m", "loyalty_program", "promos_received_12m", "promo_share",
       "email_open_rate", "average_satisfaction", "average_delivery_days", "average_order"]
CAT = ["city", "acquisition_channel", "device", "preferred_category"]

trans = pd.read_csv("data/transactions.csv")
Xt = pd.get_dummies(trans.drop(columns=["order_id", "fraud", "fraud_type"]), dtype=float)
yt = trans["fraud"]
Xa, Xb, ya, yb = train_test_split(Xt, yt, test_size=0.3, random_state=0, stratify=yt)
print(len(customers), "customers, share of churners", round(y.mean(), 3), "|", len(trans), "orders, share of frauds", round(yt.mean(), 4))
```
<!--output-->
```text
12000 customers, share of churners 0.14 | 60000 orders, share of frauds 0.0081
```

## Applications

### Application 4.1 — A complete pipeline, step by step (section 4.1.6)

**Goal.** Build a churn model that takes the **raw** table as input and does all its preprocessing by itself, then use it on a new customer.

**Step 1: which columns, of which type?** Fourteen numerical features (three of them with missing values) and four categorical ones.

```python
print("missing values by numerical feature:")
print(customers[NUM].isna().sum()[lambda s: s > 0].to_dict())
print("levels by categorical feature:", customers[CAT].nunique().to_dict())
```
<!--output-->
```text
missing values by numerical feature:
{'average_satisfaction': 1533, 'average_delivery_days': 1434, 'average_order': 1630}
levels by categorical feature: {'city': 20, 'acquisition_channel': 3, 'device': 3, 'preferred_category': 4}
```

**Step 2: the preprocessing.** For the numerical features: median imputation with missingness indicators, then standardization. For the categorical ones: imputation by the most frequent level, then one-hot encoding.

```python
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder

numerical = make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler())
categorical = make_pipeline(SimpleImputer(strategy="most_frequent"), OneHotEncoder(handle_unknown="ignore"))
prep = ColumnTransformer([("num", numerical, NUM), ("cat", categorical, CAT)])
model = make_pipeline(prep, LogisticRegression(max_iter=3000))
cv = cross_val_score(model, customers.loc[tr], ytr, cv=5, scoring="roc_auc")
print(f"cross-validation: AUC {cv.mean():.3f} (± {cv.std():.3f})")
```
<!--output-->
```text
cross-validation: AUC 0.860 (± 0.013)
```

**Step 3: what did the preprocessing produce?** We fit on the whole training set and look at the columns created.

```python
model.fit(customers.loc[tr], ytr)
names = model[:-1].get_feature_names_out()
print(len(names), "columns going into the model:", sum(n.startswith("num__") for n in names), "numerical (including indicators),",
      sum(n.startswith("cat__") for n in names), "from the one-hot encoding")
print("examples:", list(names[:3]), "...", list(names[-3:]))
print(f"test AUC: {roc_auc_score(yte, model.predict_proba(customers.loc[te])[:, 1]):.3f}")
```
<!--output-->
```text
47 columns going into the model: 17 numerical (including indicators), 30 from the one-hot encoding
examples: ['num__age', 'num__tenure_months', 'num__orders_12m'] ... ['cat__preferred_category_B', 'cat__preferred_category_C', 'cat__preferred_category_D']
test AUC: 0.866
```

**Step 4: the same problem with boosting.** Boosting requires neither scaling nor imputation, and can handle levels directly if we declare the categorical columns to it (type `category`).

```python
raw = customers[NUM + CAT].copy()
for col in CAT:
    raw[col] = raw[col].astype("category")
gb = HistGradientBoostingClassifier(random_state=0, max_iter=100, categorical_features="from_dtype").fit(raw.loc[tr], ytr)
print(f"boosting without any preprocessing: test AUC {roc_auc_score(yte, gb.predict_proba(raw.loc[te])[:, 1]):.3f}")
```
<!--output-->
```text
boosting without any preprocessing: test AUC 0.900
```

**Step 5: a single object for production.** The pipeline accepts a raw row, with its missing values.

```python
new = pd.DataFrame([{"age": 33, "tenure_months": 20, "orders_12m": 1, "spend_12m": 40.0, "recency_days": 210,
                     "returns_12m": 0, "support_tickets_12m": 3, "loyalty_program": 0, "promos_received_12m": 5,
                     "promo_share": 0.7, "email_open_rate": 0.1, "average_satisfaction": np.nan, "average_delivery_days": 4.0,
                     "average_order": 40.0, "city": "City C", "acquisition_channel": "Social", "device": np.nan,
                     "preferred_category": "B"}])
print("churn probability of the new customer:", round(float(model.predict_proba(new)[0, 1]), 3))
```
<!--output-->
```text
churn probability of the new customer: 0.367
```

**Going further.** Replace `OneHotEncoder` with frequency encoding, then compare the two pipelines by cross-validation: is the difference larger than the standard deviation from one fold to another?

### Application 4.2 — Target encoding, out of fold, written by hand (section 4.1.2)

**Goal.** Write the three variants of target encoding and measure their leakage on a feature of **pure noise**, a zip code with 400 levels drawn at random.

**Step 1: the noise feature.**

```python
rng = np.random.default_rng(4)
zip_code = pd.Series(rng.integers(0, 400, len(customers)), index=customers.index)
print("customers per code (training), on average:", round(len(tr) / 400, 1))
```
<!--output-->
```text
customers per code (training), on average: 22.5
```

**Step 2: naive encoding and smoothed encoding.** The smoothing $\frac{n_m\bar y_m+k\mu}{n_m+k}$ pulls the small levels towards the overall mean.

```python
def naive_encoding(col_tr, y_tr, col_te, k=0):
    mu = y_tr.mean()
    g = y_tr.groupby(col_tr).agg(["sum", "count"])
    means = (g["sum"] + k * mu) / (g["count"] + k)
    return col_tr.map(means), col_te.map(means).fillna(mu)

for k in (0, 20):
    a, b = naive_encoding(zip_code[tr], ytr, zip_code[te], k)
    print(f"smoothing k = {k:2d}: training AUC {roc_auc_score(ytr, a):.3f} | test AUC {roc_auc_score(yte, b):.3f}")
```
<!--output-->
```text
smoothing k =  0: training AUC 0.678 | test AUC 0.510
smoothing k = 20: training AUC 0.678 | test AUC 0.510
```

**Step 3: the out-of-fold computation.** The rows of fold $j$ are encoded with the statistics of the other folds.

```python
from sklearn.model_selection import KFold

def out_of_fold_encoding(col_tr, y_tr, folds=5, seed=0):
    out = pd.Series(index=col_tr.index, dtype=float)
    for i, j in KFold(folds, shuffle=True, random_state=seed).split(col_tr):
        means = y_tr.iloc[i].groupby(col_tr.iloc[i]).mean()
        out.iloc[j] = col_tr.iloc[j].map(means).fillna(y_tr.iloc[i].mean()).values
    return out

oof = out_of_fold_encoding(zip_code[tr], ytr)
print("out of fold, training AUC:", round(roc_auc_score(ytr, oof), 3))
```
<!--output-->
```text
out of fold, training AUC: 0.509
```

**Step 4: the "leave-one-out" trap.** We remove only the current row. Within the same level, the encoded value then depends on **the row's own label**: let us check it on the real city.

```python
city = customers.loc[tr, "city"]
total, count = ytr.groupby(city).transform("sum"), ytr.groupby(city).transform("count")
loo = (total - ytr) / (count - 1)
centered = loo - loo.groupby(city).transform("mean")           # remove the city effect: only the within-city gap remains
print("mean within-city gap, customers who LEFT:  ", round(centered[ytr == 1].mean(), 4))
print("mean within-city gap, customers who STAYED:", round(centered[ytr == 0].mean(), 4))
print("AUC of -(centered LOO encoding) for recovering the target:", round(roc_auc_score(ytr, -centered), 3))
```
<!--output-->
```text
mean within-city gap, customers who LEFT:   -0.0018
mean within-city gap, customers who STAYED: 0.0003
AUC of -(centered LOO encoding) for recovering the target: 1.0
```

**Reading the results.** The naive computation, even smoothed (the two rows are identical: smoothing dampens the extreme values but does not remove the leak), gives a training AUC of 0.678 for a feature with no link to the target, which falls back to 0.510 on the test set. The out-of-fold computation does not leak (0.509). Leave-one-out leaks **backwards**: within the same city, a customer who left receives a *lower* value than one who stayed, since their own label was taken away. Once the city effect is removed, this gap is **exact** and separates the two groups perfectly: a tree can exploit it to recover the target.

### Application 4.3 — Missing values: when the missingness indicator matters (section 4.1.5)

**Goal.** Compare imputation strategies by cross-validation, then measure how the value of the missingness indicator changes with the strength of the link between being missing and the target.

**Step 1: five strategies, with their uncertainty.**

```python
from sklearn.experimental import enable_iterative_imputer
from sklearn.impute import KNNImputer, IterativeImputer

strategies = {"mean": SimpleImputer(strategy="mean"), "median": SimpleImputer(strategy="median"),
              "median + indicators": SimpleImputer(strategy="median", add_indicator=True),
              "kNN (k = 5)": KNNImputer(n_neighbors=5), "iterative": IterativeImputer(random_state=0, max_iter=5)}
cv = StratifiedKFold(5, shuffle=True, random_state=0)
for name, imp in strategies.items():
    m = make_pipeline(imp, StandardScaler(), LogisticRegression(max_iter=3000))
    s = cross_val_score(m, customers.loc[tr, NUM], ytr, cv=cv, scoring="roc_auc")
    print(f"{name:24s} AUC {s.mean():.3f} (± {s.std():.3f})")
```
<!--output-->
```text
mean                     AUC 0.857 (± 0.009)
median                   AUC 0.856 (± 0.009)
median + indicators      AUC 0.857 (± 0.009)
kNN (k = 5)              AUC 0.855 (± 0.010)
iterative                AUC 0.855 (± 0.009)
```

**Step 2: the simulated case, with a link of varying strength.** The feature $x$ is linked to the target; it is missing with probability $q_1$ for the churners and $q_0=0.10$ for the others.

```python
def auc_by_missingness(q1, seed=11, n=6000):
    r = np.random.default_rng(seed)
    x = r.normal(size=n)
    yy = r.binomial(1, 1 / (1 + np.exp(-(-1.5 + 0.8 * x))))
    is_missing = r.random(n) < np.where(yy == 1, q1, 0.10)
    X = pd.DataFrame({"x": np.where(is_missing, np.nan, x)})
    a, b, ya_, yb_ = train_test_split(X, yy, test_size=0.3, random_state=0, stratify=yy)
    out = []
    for ind in (False, True):
        m = make_pipeline(SimpleImputer(strategy="mean", add_indicator=ind), LogisticRegression()).fit(a, ya_)
        out.append(roc_auc_score(yb_, m.predict_proba(b)[:, 1]))
    return out

for q1 in (0.10, 0.25, 0.40, 0.55, 0.70):
    without, with_ = auc_by_missingness(q1)
    print(f"missing among churners {q1:.2f}: AUC without indicator {without:.3f}, with indicator {with_:.3f}")
```
<!--output-->
```text
missing among churners 0.10: AUC without indicator 0.714, with indicator 0.715
missing among churners 0.25: AUC without indicator 0.688, with indicator 0.732
missing among churners 0.40: AUC without indicator 0.644, with indicator 0.778
missing among churners 0.55: AUC without indicator 0.610, with indicator 0.819
missing among churners 0.70: AUC without indicator 0.569, with indicator 0.864
```

**Reading the results.** In the real shop data, all the strategies are indistinguishable. In the simulation, the gap between "without" and "with" indicator **grows with the link between being missing and the target**, and it is zero when values go missing at random ($q_1=0.10$, as for the others). The indicator costs almost nothing: add it as soon as you are in doubt.

### Application 4.4 — Creating RFM features and measuring what they bring (section 4.2)

**Goal.** Build business features, discover thresholds on the training set, and check by permutation that the new features are really useful.

**Step 1: generic features and RFM profiles.**

```python
def build(df):
    f = df[NUM].copy()
    f["monthly_frequency"] = df["orders_12m"] / np.minimum(df["tenure_months"], 12)
    f["return_rate"] = (df["returns_12m"] / df["orders_12m"].replace(0, np.nan)).fillna(0)
    f["tickets_per_order"] = df["support_tickets_12m"] / (df["orders_12m"] + 1)
    f["never_ordered"] = (df["orders_12m"] == 0).astype(int)
    f["log_recency"] = np.log1p(df["recency_days"])
    return f

F = build(customers)
print(F[["monthly_frequency", "return_rate", "tickets_per_order"]].describe().loc[["mean", "50%", "max"]].round(2))
```
<!--output-->
```text
      monthly_frequency  return_rate  tickets_per_order
mean               0.37         0.07               0.22
50%                0.25         0.00               0.00
max               12.00         1.00               8.00
```

**Step 2: recency classes, with boundaries read on the training set.** We cut recency into quintiles **of the training set** and apply the same boundaries to the test set.

```python
bounds = customers.loc[tr, "recency_days"].quantile([0.2, 0.4, 0.6, 0.8]).values
F["recency_class"] = np.digitize(customers["recency_days"], bounds)
print("boundaries (days):", bounds.round(0))
print(customers.loc[tr].assign(cls=F.loc[tr, "recency_class"]).groupby("cls")["churn_90d"].mean().round(3).to_dict())
```
<!--output-->
```text
boundaries (days): [ 15.  38.  76. 203.]
{0: 0.062, 1: 0.055, 2: 0.079, 3: 0.137, 4: 0.367}
```

**Step 3: the discovered rules.** The thresholds (160 days, satisfaction 3.15, promotions 0.60) come from a tree of depth 3 fitted on the training set (book, 4.2.2).

```python
F["inactive_and_unhappy"] = ((customers["recency_days"] > 160) & (customers["average_satisfaction"] < 3.15)).astype(int)
F["promo_without_loyalty"] = ((customers["promo_share"] > 0.60) & (customers["loyalty_program"] == 0)).astype(int)
plain, rich = NUM, [c for c in F.columns if c != "recency_class"]
for name, cols in [("14 raw features", plain), ("enriched features", rich)]:
    m = make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler(), LogisticRegression(max_iter=3000))
    m.fit(F.loc[tr, cols], ytr)
    print(f"{name:18s} ({len(cols):2d} columns) test AUC {roc_auc_score(yte, m.predict_proba(F.loc[te, cols])[:, 1]):.3f}")
```
<!--output-->
```text
14 raw features    (14 columns) test AUC 0.858
enriched features  (21 columns) test AUC 0.886
```

**Step 4: are the new features useful?** Permutation importance, on a part of the training set put aside.

```python
from sklearn.inspection import permutation_importance

a_in, a_val, y_in, y_val = train_test_split(F.loc[tr, rich], ytr, test_size=0.3, random_state=0, stratify=ytr)
m = make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler(), LogisticRegression(max_iter=3000)).fit(a_in, y_in)
perm = permutation_importance(m, a_val, y_val, scoring="roc_auc", n_repeats=5, random_state=0, n_jobs=1)
top = pd.Series(perm.importances_mean, index=rich).sort_values(ascending=False).head(6)
print(top.round(4).to_string())
```
<!--output-->
```text
age                      0.0596
orders_12m               0.0560
promo_without_loyalty    0.0516
inactive_and_unhappy     0.0416
recency_days             0.0214
average_order            0.0028
```

**Reading the results.** The enriched features take the AUC from 0.858 to 0.886 (the complete version of the book, with one more rule and the squared age gap, reaches 0.900). Permutation importance shows that the **rule indicators** are really useful: `promo_without_loyalty` (0.052) and `inactive_and_unhappy` (0.042) are in the top four, ahead of raw recency (0.021). Age comes first (0.060): a U-shaped relationship, which the logistic regression has to make do with approximating by a straight line.

### Application 4.5 — All the strategies for rare classes, on the frauds (sections 4.3.1 to 4.3.3)

**Goal.** Compare on the same folds logistic regression and boosting with: nothing, balanced weights and, for the logistic regression, undersampling, reporting the PR-AUC with its standard deviation (oversampling is compared in section 4.5.4 of the book). The resampling is **inside the pipeline**.

```python
from imblearn.pipeline import Pipeline as PipeIB
from imblearn.over_sampling import RandomOverSampler
from imblearn.under_sampling import RandomUnderSampler

cv = StratifiedKFold(5, shuffle=True, random_state=0)
lg = lambda **k: LogisticRegression(max_iter=3000, **k)
gb = lambda **k: HistGradientBoostingClassifier(random_state=0, max_iter=100, **k)
models = {
    "logistic": PipeIB([("sc", StandardScaler()), ("m", lg())]),
    "logistic + weights": PipeIB([("sc", StandardScaler()), ("m", lg(class_weight="balanced"))]),
    "logistic + undersampling (1:5)": PipeIB([("sc", StandardScaler()), ("u", RandomUnderSampler(sampling_strategy=0.2, random_state=0)), ("m", lg())]),
    "boosting": PipeIB([("m", gb())]),
    "boosting + weights": PipeIB([("m", gb(class_weight="balanced"))]),
}
for name, mod in models.items():
    r = cross_validate(mod, Xa, ya, cv=cv, scoring={"auc": "roc_auc", "ap": "average_precision"})
    print(f"{name:30s} AUC {r['test_auc'].mean():.3f} (± {r['test_auc'].std():.3f}) | PR-AUC {r['test_ap'].mean():.3f} (± {r['test_ap'].std():.3f})")
```
<!--output-->
```text
logistic                       AUC 0.907 (± 0.019) | PR-AUC 0.280 (± 0.059)
logistic + weights             AUC 0.910 (± 0.018) | PR-AUC 0.219 (± 0.041)
logistic + undersampling (1:5) AUC 0.910 (± 0.017) | PR-AUC 0.255 (± 0.040)
boosting                       AUC 0.950 (± 0.010) | PR-AUC 0.575 (± 0.040)
boosting + weights             AUC 0.966 (± 0.013) | PR-AUC 0.544 (± 0.072)
```

**Reading the results.** The ranking of the models is stable (boosting dominates the logistic regression by a very wide margin: PR-AUC of 0.54 to 0.58 against 0.22 to 0.28). The **treatments** for imbalance do not improve the PR-AUC; they even degrade it a little (by 0.03 to 0.06), a gap of the same order as the standard deviation between folds (0.04 to 0.07). The ROC-AUC stays stable or rises (0.950 to 0.966 for boosting). To decide between two close treatments, you need a **paired test** or a bootstrap (book, 4.3.6).

### Application 4.6 — Choosing a threshold from the costs (section 4.3.5)

**Goal.** For three cost ratios, compute the theoretical threshold $s^\star=\frac{c_{FP}}{c_{FP}+c_{FN}}$, compare it with the empirical optimal threshold found on **out-of-fold** predictions, then evaluate the cost on the test set.

**Step 1: out-of-fold predictions and final model.**

```python
model = HistGradientBoostingClassifier(random_state=0, max_iter=100)
oof = cross_val_predict(model, Xa, ya, cv=StratifiedKFold(5, shuffle=True, random_state=0), method="predict_proba")[:, 1]
p_test = model.fit(Xa, ya).predict_proba(Xb)[:, 1]
```

**Step 2: a cost function and three scenarios.**

```python
def cost(p, truth, s, c_fn, c_fp):
    blocked = p >= s
    return int(((~blocked) & (truth == 1)).sum() * c_fn + (blocked & (truth == 0)).sum() * c_fp)

grid = np.linspace(0.005, 0.95, 190)
for c_fn, c_fp in [(10, 5), (100, 5), (500, 5)]:
    s_theo = c_fp / (c_fp + c_fn)
    s_emp = grid[int(np.argmin([cost(oof, ya.values, s, c_fn, c_fp) for s in grid]))]
    print(f"c_FN = {c_fn:3d}, c_FP = {c_fp}: theoretical threshold {s_theo:.3f} | out-of-fold threshold {s_emp:.3f}")
    print(f"    test cost at 0.5: {cost(p_test, yb.values, 0.5, c_fn, c_fp):6d} | at the theoretical threshold: "
          f"{cost(p_test, yb.values, s_theo, c_fn, c_fp):6d} | at the out-of-fold threshold: {cost(p_test, yb.values, s_emp, c_fn, c_fp):6d}")
```
<!--output-->
```text
c_FN =  10, c_FP = 5: theoretical threshold 0.333 | out-of-fold threshold 0.515
    test cost at 0.5:    855 | at the theoretical threshold:    860 | at the out-of-fold threshold:    855
c_FN = 100, c_FP = 5: theoretical threshold 0.048 | out-of-fold threshold 0.025
    test cost at 0.5:   7155 | at the theoretical threshold:   5575 | at the out-of-fold threshold:   5420
c_FN = 500, c_FP = 5: theoretical threshold 0.010 | out-of-fold threshold 0.005
    test cost at 0.5:  35155 | at the theoretical threshold:  16495 | at the out-of-fold threshold:  14865
```

**Reading the results.** The more a fraud costs compared with a false alarm, the lower the optimal threshold and the more expensive the 0.5 threshold: from \$855 (ratio 2) to \$35,155 (ratio 100), against \$16,495 at the theoretical threshold and \$14,865 at the out-of-fold threshold. The two computed thresholds give **similar costs** (860 against 855; 5,575 against 5,420; 16,495 against 14,865) even when they differ (0.333 against 0.515 in the first scenario, where the model is so confident that many thresholds are equivalent): as long as the probabilities of the model are roughly calibrated, the formula is enough.

### Application 4.7 — Feature selection: three families and a trap (section 4.4)

**Goal.** Compare a filter, a wrapper and an embedded method on the customers enriched with noise features, then measure how the selection bias depends on the number of features and of customers.

**Step 1: the customers, plus five noise features.**

```python
from sklearn.feature_selection import mutual_info_classif, RFE

rng = np.random.default_rng(5)
Xs = customers[NUM].copy()
for k in range(3):
    Xs[f"noise_continuous_{k + 1}"] = rng.normal(size=len(Xs))
for k in range(2):
    Xs[f"noise_discrete_{k + 1}"] = rng.integers(0, 12, len(Xs))
A = pd.DataFrame(SimpleImputer(strategy="median").fit_transform(Xs.loc[tr]), columns=Xs.columns, index=tr)
As = pd.DataFrame(StandardScaler().fit_transform(A), columns=A.columns, index=tr)
noises = [c for c in A.columns if c.startswith("noise")]
```

**Step 2: three selections, two of them of 8 features.**

```python
mi = pd.Series(mutual_info_classif(A, ytr, random_state=0), index=A.columns).sort_values(ascending=False)
sel_mi = list(mi.index[:8])
sel_rfe = list(As.columns[RFE(LogisticRegression(max_iter=3000), n_features_to_select=8).fit(As, ytr).support_])
l1 = LogisticRegression(penalty="l1", solver="liblinear", C=0.05, max_iter=5000).fit(As, ytr)
sel_l1 = list(As.columns[l1.coef_[0] != 0])
for name, sel in [("mutual information", sel_mi), ("RFE", sel_rfe), ("L1 penalty", sel_l1)]:
    print(f"{name:20s} {len(sel):2d} features, noise kept: {[v for v in sel if v in noises]}")
```
<!--output-->
```text
mutual information    8 features, noise kept: []
RFE                   8 features, noise kept: []
L1 penalty           14 features, noise kept: ['noise_continuous_1', 'noise_continuous_2', 'noise_discrete_1']
```

**Step 3: the selection bias as a function of $p$ and $n$.** Random target; we select the 10 best features, before or inside the cross-validation.

```python
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.pipeline import Pipeline

def bias_auc(n, p, seeds=15):
    before, inside = [], []
    cv = StratifiedKFold(5, shuffle=True, random_state=0)
    for g in range(seeds):
        r = np.random.default_rng(g)
        X, yy = r.normal(size=(n, p)), r.integers(0, 2, n)
        Xk = SelectKBest(f_classif, k=10).fit_transform(X, yy)
        before.append(cross_val_score(LogisticRegression(max_iter=2000), Xk, yy, cv=cv, scoring="roc_auc").mean())
        pipe = Pipeline([("sel", SelectKBest(f_classif, k=10)), ("lr", LogisticRegression(max_iter=2000))])
        inside.append(cross_val_score(pipe, X, yy, cv=cv, scoring="roc_auc").mean())
    return np.mean(before), np.mean(inside)

for n, p in [(150, 50), (150, 500), (150, 2000), (600, 500), (2000, 500)]:
    a, d = bias_auc(n, p)
    print(f"n = {n:4d}, p = {p:4d}: AUC, selection before the validation {a:.3f} | inside the validation {d:.3f}")
```
<!--output-->
```text
n =  150, p =   50: AUC, selection before the validation 0.652 | inside the validation 0.481
n =  150, p =  500: AUC, selection before the validation 0.790 | inside the validation 0.474
n =  150, p = 2000: AUC, selection before the validation 0.836 | inside the validation 0.475
n =  600, p =  500: AUC, selection before the validation 0.656 | inside the validation 0.498
n = 2000, p =  500: AUC, selection before the validation 0.594 | inside the validation 0.503
```

**Reading the results.** The bias grows with the number of candidate features $p$ and shrinks with the number of customers $n$: it is huge when $p\gg n$ (genomics, text), and it fades with many rows, without disappearing (still 0.594 with 2,000 customers). The selection made inside the validation is always honest (around 0.5).

### Application 4.8 — SMOTE and its variants in a pipeline (section 4.5)

**Goal.** Compare SMOTE, Borderline-SMOTE, ADASYN and SMOTE-NC in a pipeline; measure the effect of $k$; reproduce the resampling leak.

**Step 1: the SMOTE pipeline with the number of neighbors.**

```python
from imblearn.over_sampling import SMOTE, BorderlineSMOTE, ADASYN

cv = StratifiedKFold(5, shuffle=True, random_state=0)
for k in (2, 5, 15):
    pipe = PipeIB([("sc", StandardScaler()), ("o", SMOTE(k_neighbors=k, random_state=0)), ("m", LogisticRegression(max_iter=3000))])
    s = cross_val_score(pipe, Xa, ya, cv=cv, scoring="average_precision")
    print(f"SMOTE, k = {k:2d}: PR-AUC {s.mean():.3f} (± {s.std():.3f})")
```
<!--output-->
```text
SMOTE, k =  2: PR-AUC 0.220 (± 0.043)
SMOTE, k =  5: PR-AUC 0.214 (± 0.039)
SMOTE, k = 15: PR-AUC 0.215 (± 0.037)
```

**Step 2: three variants, with boosting.**

```python
for name, o in [("SMOTE", SMOTE(random_state=0)), ("Borderline-SMOTE", BorderlineSMOTE(random_state=0)), ("ADASYN", ADASYN(random_state=0))]:
    pipe = PipeIB([("o", o), ("m", HistGradientBoostingClassifier(random_state=0, max_iter=100))])
    s = cross_val_score(pipe, Xa, ya, cv=cv, scoring="average_precision")
    print(f"{name:18s} + boosting: PR-AUC {s.mean():.3f} (± {s.std():.3f})")
```
<!--output-->
```text
SMOTE              + boosting: PR-AUC 0.500 (± 0.033)
Borderline-SMOTE   + boosting: PR-AUC 0.573 (± 0.043)
ADASYN             + boosting: PR-AUC 0.495 (± 0.038)
```

**Step 3: SMOTE-NC with a categorical feature.** We make churners rare (3%) by keeping all the customers who stayed and only some of those who left, and we treat `city` as a nominal feature.

```python
from imblearn.over_sampling import SMOTENC

rare = pd.concat([customers[customers.churn_90d == 0], customers[customers.churn_90d == 1].sample(frac=0.2, random_state=0)])
Xr = rare[["age", "recency_days", "orders_12m", "spend_12m"]].copy()
Xr["city_code"] = rare["city"].astype("category").cat.codes
yr = rare["churn_90d"]
pipe = PipeIB([("o", SMOTENC(categorical_features=[4], random_state=0)), ("m", HistGradientBoostingClassifier(random_state=0, max_iter=100))])
s = cross_val_score(pipe, Xr, yr, cv=cv, scoring="average_precision")
s0 = cross_val_score(HistGradientBoostingClassifier(random_state=0, max_iter=100), Xr, yr, cv=cv, scoring="average_precision")
print("share of churners:", round(yr.mean(), 3))
print("SMOTE-NC + boosting: PR-AUC", round(s.mean(), 3), "(± %.3f)" % s.std())
print("without resampling : PR-AUC", round(s0.mean(), 3), "(± %.3f)" % s0.std())
```
<!--output-->
```text
share of churners: 0.032
SMOTE-NC + boosting: PR-AUC 0.207 (± 0.035)
without resampling : PR-AUC 0.187 (± 0.008)
```

**Step 4: the leak.** Oversampling **before** the cross-validation.

```python
Xo, yo = RandomOverSampler(random_state=0).fit_resample(Xr, yr)
leak = cross_val_score(HistGradientBoostingClassifier(random_state=0, max_iter=100), Xo, yo, cv=cv, scoring="average_precision")
honest = cross_val_score(HistGradientBoostingClassifier(random_state=0, max_iter=100), Xr, yr, cv=cv, scoring="average_precision")
print(f"PR-AUC with the leak (resampling before the validation): {leak.mean():.3f} | without resampling: {honest.mean():.3f}")
```
<!--output-->
```text
PR-AUC with the leak (resampling before the validation): 0.972 | without resampling: 0.187
```

**Reading the results.** With the logistic regression, the number of neighbors $k$ changes nothing (0.214 to 0.220). With boosting, **Borderline-SMOTE (0.573) equals boosting without treatment (0.575)**, while SMOTE (0.500) and ADASYN (0.495) degrade it by about 0.08: a plausible explanation is that, by making points only at the boundary, Borderline alters the central zone of the classes less (this is a hypothesis, which these data do not prove). SMOTE-NC gets 0.207 against 0.187 without resampling: an apparent gap, but **smaller than its standard deviation between folds (0.035)**, hence of no evidential value. The leak gives 0.972 against 0.187: an absurd score for a difficult problem.

## Exercises

The exercises are graded by difficulty (⭐ direct calculation, ⭐⭐ reasoning, ⭐⭐⭐ synthesis or experiment). Try them **by hand first**; the solutions follow.

### Exercise 4.1 ⭐ — Target encoding by hand (section 4.1.2)

Eight customers live in three cities. The target is 1 if the customer left: city P, four customers: 1, 1, 0, 0; city Q, three customers: 1, 0, 0; city R, one customer: 1.

(a) Compute the naive target encoding of each city, and the overall mean.
(b) Compute the smoothed encoding with $k=4$: $\frac{n_m\bar y_m+k\mu}{n_m+k}$.
(c) Which city is the most suspicious, and why?
(d) What value should be given to a customer from a city S that does not appear in the training set?

### Exercise 4.2 ⭐ — Scaling (section 4.1.3)

Five amounts: 2, 4, 6, 8, 10.

(a) Standardize them (population standard deviation).
(b) Apply min-max, then the robust transformation (median, interquartile range $Q_3-Q_1$ with $Q_1=4$ and $Q_3=8$).
(c) Replace the last amount with 100. Which transformations change for the first four values?

### Exercise 4.3 ⭐⭐ — Box-Cox and Yeo-Johnson (section 4.1.4)

(a) Apply the Box-Cox transformation with $\lambda=\frac12$ then with $\lambda=0$ to the values 1, 4, 9, 16. What do you notice for $\lambda=\frac12$?
(b) Compute the Yeo-Johnson transformation of $x=-3$ then of $x=5$ for $\lambda=1$. What does this transformation do for $\lambda=1$?

### Exercise 4.4 ⭐⭐ — Missingness mechanisms (section 4.1.5)

For each situation, give the mechanism (MCAR, MAR, MNAR or structural) and the treatment you recommend.

(a) A temperature sensor breaks down from time to time, with no relation to the temperature.
(b) In a questionnaire, the people with the highest incomes refuse more often to state their income.
(c) Blood pressure is only measured for patients over 60 (age is always filled in).
(d) The "average order value" is empty for customers who have never ordered.

### Exercise 4.5 ⭐⭐⭐ — Finding the leaks (section 4.1.6)

Here is a script that claims to evaluate a churn model:

```python
X = SimpleImputer(strategy="median").fit_transform(df.drop(columns="y"))
X = StandardScaler().fit_transform(X)
X = SelectKBest(f_classif, k=10).fit_transform(X, df["y"])
Xtr, Xte, ytr, yte = train_test_split(X, df["y"], stratify=df["y"], random_state=0)
Xtr, ytr = SMOTE(random_state=0).fit_resample(Xtr, ytr)
model = LogisticRegression().fit(Xtr, ytr)
print(roc_auc_score(yte, model.predict_proba(Xte)[:, 1]))
```

(a) Identify the steps that leak and those that are correct.
(b) Rewrite the script with a `Pipeline`.
(c) Measure the gap on data of pure noise (200 rows, 100 features, random target).

### Exercise 4.6 ⭐ — Creating features (section 4.2.1)

Three customers: A (4 orders, 1 return, 2 tickets, tenure 30 months, \$200 over 12 months), B (no order, no ticket, tenure 8 months) and C (10 orders, 4 returns, 5 tickets, tenure 5 months, \$800). For each of them compute: the return rate (0 if there is no order), the tickets per order $\frac{\text{tickets}}{\text{orders}+1}$, the monthly frequency $\frac{\text{orders}}{\min(\text{tenure},12)}$ and the amount per order. For which customer is a feature undefined?

### Exercise 4.7 ⭐⭐ — Encoding an hour on a circle (section 4.2.4)

(a) Give the coordinates $(\sin\frac{2\pi h}{24},\cos\frac{2\pi h}{24})$ for $h=23$, $h=1$ and $h=12$.
(b) Compute the Euclidean distances between 11 p.m. ($h=23$) and 1 a.m. ($h=1$), then between 11 p.m. and noon ($h=12$), and compare them with the distances on the integer $h$.

### Exercise 4.8 ⭐⭐ — Available feature or leak? (section 4.2.6)

We want to predict, on the 1st of the month, whether a subscriber **will cancel during the month**. For each feature, say whether it can be used or whether it is a leak: (a) the number of support tickets over the previous six months; (b) the cancellation date (empty if the subscriber stays); (c) the amount billed during the month; (d) the score of a satisfaction survey sent at the end of the month; (e) the tenure on the 1st of the month; (f) a "customer segment" computed with a model trained on the full history, including the month to predict.

### Exercise 4.9 ⭐ — Reading a confusion matrix (section 4.3.1)

Out of 1,000 orders: 40 frauds detected, 60 false alarms, 10 frauds missed, 890 normal orders let through. Compute the accuracy, the precision, the recall and F1. Compare the accuracy with that of a model that always answers "not a fraud".

### Exercise 4.10 ⭐⭐ — What weights do (section 4.3.2)

The frequency of the rare class is $\pi=0.02$; we weight the rare class by $w=10$.

(a) What are the odds of the rare class, and those estimated by a model with no input feature after weighting?
(b) What probability does this give?
(c) A weighted model announces $p_w=0.5$ for a customer. What is the corrected probability?
(d) To what real probability does the 0.5 threshold of the weighted model correspond?

### Exercise 4.11 ⭐⭐⭐ — A threshold from the costs (section 4.3.5)

A missed fraud costs $c_{FN}=50$ dollars and a false alarm $c_{FP}=2$ dollars.

(a) Compute the theoretical threshold.
(b) Ten orders, with their predicted (calibrated) probability $p$ and their true class $y$:

| order | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| $p$ | 0.9 | 0.6 | 0.3 | 0.2 | 0.1 | 0.08 | 0.05 | 0.04 | 0.02 | 0.01 |
| $y$ | 1 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |

Compute the total cost at the 0.5 threshold, then at the theoretical threshold.
(c) The probabilities come from a weighted model with $w=20$. What threshold must be applied to these inflated probabilities to get the same decision as the theoretical threshold?

### Exercise 4.12 ⭐⭐ — Measuring the selection bias (section 4.4)

Simulate 100 customers, 1,000 noise features and a random target. Select the 10 best features, then evaluate by cross-validation, (a) selecting **before** the validation and (b) **inside** the validation (20 draws). (c) How does the gap change with 1,000 customers? Explain.

### Exercise 4.13 ⭐⭐ — SMOTE by hand (section 4.5.1)

(a) Two neighboring frauds are $x=(2,\,10)$ and $x'=(6,\,18)$. Which synthetic point does SMOTE create for $\lambda=0.25$, then for $\lambda=0.9$?
(b) Why are the synthetic points always on the segment $[x,x']$?
(c) For a categorical feature `channel`, the five neighbors of a fraud have the channels: Website, Website, Social, Shop, Website. What does SMOTE-NC do?

### Exercise 4.14 ⭐⭐⭐ — The resampling leak, on real data (section 4.5.4)

The `load_breast_cancer` dataset of scikit-learn (569 real tumors) ships with the library. Keep all the benign tumors and only 30 malignant ones (the rare class, to be detected). Measure the PR-AUC of a nearest-neighbor classifier ($k=1$) by cross-validation: (a) with the oversampling **inside** a pipeline, (b) with the oversampling **before** the cross-validation. Explain why $k=1$ makes the leak so spectacular.

## Solutions

### Solution 4.1

(a) City P: $\frac24=0.5$; city Q: $\frac13\approx0.333$; city R: $\frac11=1$. Overall mean: $\frac48=0.5$.
(b) With $k=4$: P: $\frac{4\times0.5+4\times0.5}{4+4}=0.5$; Q: $\frac{3\times\frac13+4\times0.5}{3+4}=\frac37\approx0.429$; R: $\frac{1\times1+4\times0.5}{1+4}=0.6$.
(c) **City R**: it contains a single customer, and its naive encoding (1.0) is exactly that customer's label. Smoothing brings the value back to 0.6.
(d) The overall mean, 0.5 (fallback value).

```python
y_ex = pd.Series([1, 1, 0, 0, 1, 0, 0, 1], index=list("PPPPQQQR"))
g = y_ex.groupby(level=0).agg(["mean", "count"])
smooth = (g["count"] * g["mean"] + 4 * y_ex.mean()) / (g["count"] + 4)
print(pd.DataFrame({"naive": g["mean"], "smoothed (k = 4)": smooth}).round(3).T.to_string())
print("overall mean:", y_ex.mean())
```
<!--output-->
```text
                    P      Q    R
naive             0.5  0.333  1.0
smoothed (k = 4)  0.5  0.429  0.6
overall mean: 0.5
```

### Solution 4.2

(a) Mean 6, population standard deviation $\sqrt{8}\approx2.828$: $z=(-1.414,\ -0.707,\ 0,\ 0.707,\ 1.414)$.
(b) Min-max: $(0,\ 0.25,\ 0.5,\ 0.75,\ 1)$. Robust: $(x-6)/4=(-1,\ -0.5,\ 0,\ 0.5,\ 1)$.
(c) With 100, the mean is 24 and the standard deviation about 38.05: standardization gives $(-0.578,\ -0.526,\ -0.473,\ -0.420,\ 2.0)$ and min-max $(0,\ 0.020,\ 0.041,\ 0.061,\ 1)$: the first four values are **crushed**. The robust transformation leaves the first four **unchanged** $(-1,\ -0.5,\ 0,\ 0.5)$ and sends the last one to $23.5$.

```python
for values in ([2, 4, 6, 8, 10], [2, 4, 6, 8, 100]):
    v = np.array(values, float)
    q1, q3 = np.percentile(v, [25, 75])
    print(values, "\n  standardized", ((v - v.mean()) / v.std()).round(3), "\n  min-max     ", ((v - v.min()) / (v.max() - v.min())).round(3),
          "\n  robust      ", ((v - np.median(v)) / (q3 - q1)).round(3))
```
<!--output-->
```text
[2, 4, 6, 8, 10] 
  standardized [-1.414 -0.707  0.     0.707  1.414] 
  min-max      [0.   0.25 0.5  0.75 1.  ] 
  robust       [-1.  -0.5  0.   0.5  1. ]
[2, 4, 6, 8, 100] 
  standardized [-0.578 -0.526 -0.473 -0.42   1.997] 
  min-max      [0.    0.02  0.041 0.061 1.   ] 
  robust       [-1.  -0.5  0.   0.5 23.5]
```

### Solution 4.3

(a) For $\lambda=\frac12$: $\frac{\sqrt x-1}{1/2}=2(\sqrt x-1)$, that is, $(0,\ 2,\ 4,\ 6)$: the gap between values becomes **constant** (2). This is no surprise: 1, 4, 9, 16 are perfect squares, and the square root brings them back to 1, 2, 3, 4, evenly spaced. For $\lambda=0$: $\ln x=(0,\ 1.386,\ 2.197,\ 2.773)$: the gaps shrink, the right tail is pulled in.
(b) For $\lambda=1$: if $x=5\ge0$, $\frac{(5+1)^1-1}{1}=5$; if $x=-3<0$, $-\frac{(1+3)^{2-1}-1}{2-1}=-3$. For $\lambda=1$ the Yeo-Johnson transformation is the **identity**: nothing changes, which is the "neutral" value of the parameter.

```python
x = np.array([1, 4, 9, 16.0])
print("Box-Cox lambda = 0.5:", (np.sqrt(x) - 1) / 0.5, "| lambda = 0:", np.log(x).round(3))
from scipy.stats import yeojohnson
print("Yeo-Johnson, lambda = 1:", yeojohnson(np.array([-3.0, 5.0]), lmbda=1.0))
```
<!--output-->
```text
Box-Cox lambda = 0.5: [0. 2. 4. 6.] | lambda = 0: [0.    1.386 2.197 2.773]
Yeo-Johnson, lambda = 1: [-3.  5.]
```

### Solution 4.4

(a) **MCAR** (at random, with no link to the value): dropping the rows does not introduce bias, and median imputation is fine if few values are missing; the missingness indicator is not needed.
(b) **MNAR**: being missing depends on the missing value itself. We cannot fully correct for it; we add a **missingness indicator** and report it as a limitation of the study.
(c) **MAR**: being missing depends on an **observed** variable (age). We can impute by relying on age (conditional imputation) and keep the indicator, but with caution: no blood pressure is measured below 60, so there the imputation is an extrapolation.
(d) **Structural**: the value does not exist (no order, hence no order value). Do not impute with the mean: create an indicator ("never ordered") and treat these customers as a separate group.

### Solution 4.5

(a) **Leaks**: the imputation, the standardization and above all the **feature selection** are done before the split, so they also use the rows of the test set (and, for the selection, **the labels of the test set**). **Correct**: SMOTE is only applied after the split, on the training set.
(b) The following pipeline learns all the steps on the training data only.
(c) On pure noise, the AUC should be 0.5. The faulty script gives a deceptively high value.

```python
from sklearn.feature_selection import SelectKBest, f_classif
from imblearn.over_sampling import SMOTE

def faulty(X, yy):
    Z = StandardScaler().fit_transform(SimpleImputer(strategy="median").fit_transform(X))
    Z = SelectKBest(f_classif, k=10).fit_transform(Z, yy)
    ztr, zte, ytr_, yte_ = train_test_split(Z, yy, stratify=yy, random_state=0)
    ztr, ytr_ = SMOTE(random_state=0).fit_resample(ztr, ytr_)
    return roc_auc_score(yte_, LogisticRegression().fit(ztr, ytr_).predict_proba(zte)[:, 1])

def correct(X, yy):
    Xtr_, Xte_, ytr_, yte_ = train_test_split(X, yy, stratify=yy, random_state=0)
    pipe = PipeIB([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler()), ("sel", SelectKBest(f_classif, k=10)),
                   ("smote", SMOTE(random_state=0)), ("lr", LogisticRegression())]).fit(Xtr_, ytr_)
    return roc_auc_score(yte_, pipe.predict_proba(Xte_)[:, 1])

before, after = [], []
for g in range(20):
    r = np.random.default_rng(g)
    X, yy = r.normal(size=(200, 100)), r.integers(0, 2, 200)
    before.append(faulty(X, yy)); after.append(correct(X, yy))
print(f"Test AUC on pure noise: faulty script {np.mean(before):.3f} | pipeline {np.mean(after):.3f}")
```
<!--output-->
```text
Test AUC on pure noise: faulty script 0.714 | pipeline 0.485
```

The difference comes from the selection: choosing the 10 best features on **all** the rows (labels of the test set included) finds features that, by chance, resemble the target on the test set too.

### Solution 4.6

| customer | return rate | tickets per order | monthly frequency | amount per order |
|---|---|---|---|---|
| A | $\frac14=0.25$ | $\frac{2}{4+1}=0.4$ | $\frac4{12}\approx0.333$ | $\frac{200}{4}=50$ |
| B | $0$ (convention) | $\frac0{0+1}=0$ | $\frac08=0$ | **undefined** (division by zero) |
| C | $\frac4{10}=0.4$ | $\frac5{11}\approx0.455$ | $\frac{10}5=2$ | $\frac{800}{10}=80$ |

For customer B, the **amount per order** is undefined: leave it missing (with a "never ordered" indicator), do not replace it with 0, which would mean "they place orders worth \$0".

```python
t = pd.DataFrame({"orders": [4, 0, 10], "returns": [1, 0, 4], "tickets": [2, 0, 5], "tenure": [30, 8, 5], "spend": [200, 0, 800]}, index=list("ABC"))
print(pd.DataFrame({"return_rate": (t.returns / t.orders.replace(0, np.nan)).fillna(0), "tickets_per_order": t.tickets / (t.orders + 1),
                    "monthly_freq": t.orders / np.minimum(t.tenure, 12), "amount_per_order": t.spend / t.orders.replace(0, np.nan)}).round(3))
```
<!--output-->
```text
   return_rate  tickets_per_order  monthly_freq  amount_per_order
A         0.25              0.400         0.333              50.0
B         0.00              0.000         0.000               NaN
C         0.40              0.455         2.000              80.0
```

### Solution 4.7

(a) Angles of $15^\circ\times h$. $h=23$: $345^\circ$, $(\sin,\cos)=(-0.2588,\ 0.9659)$; $h=1$: $15^\circ$, $(0.2588,\ 0.9659)$; $h=12$: $180^\circ$, $(0,\ -1)$.
(b) The two distances on the circle are

$$d(23,1)=\sqrt{(0.2588+0.2588)^2+0^2}=0.518,$$
$$d(23,12)=\sqrt{0.2588^2+1.9659^2}\approx1.983.$$

On the integer, the distances are 22 and 11: 1 a.m. looks **farther** from 11 p.m. than noon does. On the circle, 11 p.m. and 1 a.m. are close (0.518) and 11 p.m. and noon almost opposite (1.983), as in reality.

```python
h = np.array([23, 1, 12])
pts = np.c_[np.sin(2 * np.pi * h / 24), np.cos(2 * np.pi * h / 24)]
print(pts.round(4))
print("d(23, 1) =", np.linalg.norm(pts[0] - pts[1]).round(3), "| d(23, 12) =", np.linalg.norm(pts[0] - pts[2]).round(3))
```
<!--output-->
```text
[[-0.2588  0.9659]
 [ 0.2588  0.9659]
 [ 0.     -1.    ]]
d(23, 1) = 0.518 | d(23, 12) = 1.983
```

### Solution 4.8

(a) **Usable**: known on the 1st of the month (history). (b) **Leak**: the cancellation date is precisely what we want to predict. (c) **Leak**: the amount billed during the month depends on the cancellation (a subscriber who cancels does not receive a full bill). (d) **Leak**: a survey sent at the end of the month comes after the cancellation and may depend on it. (e) **Usable**: known on the 1st of the month. (f) **Possible leak**: the model saw the month to predict during its training; the feature contains information from the future. The control question for every feature: *on what date is this value known, compared with the prediction date?*

### Solution 4.9

Accuracy: $\frac{40+890}{1{,}000}=0.93$. Precision: $\frac{40}{40+60}=0.4$. Recall: $\frac{40}{40+10}=0.8$. F1: $\frac{2\times0.4\times0.8}{0.4+0.8}\approx0.533$. The lazy model has an accuracy of $\frac{950}{1{,}000}=0.95$, **higher** than that of the useful model (0.93), although its recall is zero: accuracy is misleading.

```python
tp, fp, fn, tn = 40, 60, 10, 890
prec, rec = tp / (tp + fp), tp / (tp + fn)
print("accuracy", (tp + tn) / 1000, "| precision", prec, "| recall", rec, "| F1", round(2 * prec * rec / (prec + rec), 3), "| lazy model:", (tn + fp) / 1000)
```
<!--output-->
```text
accuracy 0.93 | precision 0.4 | recall 0.8 | F1 0.533 | lazy model: 0.95
```

### Solution 4.10

(a) Odds of the rare class: $\frac{0.02}{0.98}\approx0.0204$. After weighting, the estimated odds are multiplied by $w$: $0.204$.
(b) $p^\star=\frac{0.204}{1+0.204}\approx0.169$: a probability of 2% has become 16.9%.
(c) Weighted odds $\frac{0.5}{0.5}=1$, divided by $w=10$: $0.1$, that is, $p=\frac{0.1}{1.1}\approx0.0909$.
(d) The same: a threshold of 0.5 on the weighted model amounts to a threshold of **9.1%** on the real probability.

```python
pi, w = 0.02, 10
odds = pi / (1 - pi)
print("odds", round(odds, 4), "-> weighted", round(w * odds, 4), "-> probability", round(w * odds / (1 + w * odds), 4))
pw = 0.5
print("corrected probability of p_w = 0.5:", round(pw / (pw + (1 - pw) * w), 4))
```
<!--output-->
```text
odds 0.0204 -> weighted 0.2041 -> probability 0.1695
corrected probability of p_w = 0.5: 0.0909
```

### Solution 4.11

(a) $s^\star=\frac{2}{2+50}\approx0.0385$.
(b) At the 0.5 threshold, we block orders 1 and 2 (probabilities 0.9 and 0.6). Order 2 is a false alarm (\$2); frauds 3 and 7 get through (2 missed frauds, \$100): cost **\$102**. At the 0.0385 threshold, we block the eight orders with $p\ge0.04$: no missed fraud, five false alarms (orders 2, 4, 5, 6, 8): cost **\$10**.
(c) The threshold on the inflated probability is

$$\frac{s^\star w}{1-s^\star+s^\star w}=\frac{0.0385\times20}{1-0.0385+0.769}\approx0.444:$$

we block as soon as the weighted model exceeds **0.444**.

```python
p = np.array([0.9, 0.6, 0.3, 0.2, 0.1, 0.08, 0.05, 0.04, 0.02, 0.01]); v = np.array([1, 0, 1, 0, 0, 0, 1, 0, 0, 0])
cost_ex = lambda s: int(((p < s) & (v == 1)).sum() * 50 + ((p >= s) & (v == 0)).sum() * 2)
s_star = 2 / 52
print("theoretical threshold", round(s_star, 4), "| cost at 0.5:", cost_ex(0.5), "| cost at the theoretical threshold:", cost_ex(s_star))
print("equivalent threshold for a weighted model (w = 20):", round(s_star * 20 / (1 - s_star + s_star * 20), 3))
```
<!--output-->
```text
theoretical threshold 0.0385 | cost at 0.5: 102 | cost at the theoretical threshold: 10
equivalent threshold for a weighted model (w = 20): 0.444
```

### Solution 4.12

```python
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.pipeline import Pipeline

def bias(n, p, seeds=20):
    before, inside = [], []
    cv = StratifiedKFold(5, shuffle=True, random_state=0)
    for g in range(seeds):
        r = np.random.default_rng(g)
        X, yy = r.normal(size=(n, p)), r.integers(0, 2, n)
        before.append(cross_val_score(LogisticRegression(max_iter=2000), SelectKBest(f_classif, k=10).fit_transform(X, yy), yy, cv=cv, scoring="roc_auc").mean())
        inside.append(cross_val_score(Pipeline([("s", SelectKBest(f_classif, k=10)), ("m", LogisticRegression(max_iter=2000))]), X, yy, cv=cv, scoring="roc_auc").mean())
    return np.mean(before), np.mean(inside)

for n in (100, 1000):
    a, d = bias(n, 1000)
    print(f"n = {n:4d}, p = 1000: AUC, selection before {a:.3f} | inside the validation {d:.3f}")
```
<!--output-->
```text
n =  100, p = 1000: AUC, selection before 0.866 | inside the validation 0.489
n = 1000, p = 1000: AUC, selection before 0.639 | inside the validation 0.492
```

(a)-(b) With 100 customers and 1,000 features, selecting **before** the validation gives an AUC of 0.866 on pure noise, selecting **inside** the validation 0.489 (chance level). (c) With 1,000 customers the bias decreases (0.639 instead of 0.866) without disappearing: among 1,000 random features, it is harder than with 100 customers to find 10 that resemble the target **by chance**, because the accidental correlation of a feature with the target decreases as $1/\sqrt n$.

### Solution 4.13

(a) $x+\lambda(x'-x)$ with $x'-x=(4,\,8)$: for $\lambda=0.25$: $(2+1,\ 10+2)=(3,\ 12)$; for $\lambda=0.9$: $(2+3.6,\ 10+7.2)=(5.6,\ 17.2)$.
(b) Because $x+\lambda(x'-x)=(1-\lambda)x+\lambda x'$ with $\lambda\in[0,1]$ is a **convex combination** of $x$ and $x'$: it describes exactly the segment that joins them.
(c) SMOTE-NC cannot interpolate a category: the synthetic point receives the level that is **most frequent among the neighbors**, here "Website" (3 neighbors out of 5).

### Solution 4.14

```python
from sklearn.datasets import load_breast_cancer
from sklearn.neighbors import KNeighborsClassifier

d = load_breast_cancer(as_frame=True)
X_bc, y_bc = d.data, (d.target == 0).astype(int)                  # 1 = malignant tumor (the rare class)
r = np.random.default_rng(0)
idx = np.r_[np.where(y_bc == 0)[0], r.choice(np.where(y_bc == 1)[0], 30, replace=False)]
Xr, yr = X_bc.iloc[idx], y_bc.iloc[idx]
cv = StratifiedKFold(5, shuffle=True, random_state=0)
inside = cross_val_score(PipeIB([("sc", StandardScaler()), ("o", RandomOverSampler(random_state=0)), ("m", KNeighborsClassifier(1))]), Xr, yr, cv=cv, scoring="average_precision")
Xo, yo = RandomOverSampler(random_state=0).fit_resample(StandardScaler().fit_transform(Xr), yr)
before = cross_val_score(KNeighborsClassifier(1), Xo, yo, cv=cv, scoring="average_precision")
print("share of malignant tumors:", round(yr.mean(), 3))
print(f"oversampling INSIDE the pipeline: PR-AUC {inside.mean():.3f} | BEFORE the cross-validation: {before.mean():.3f}")
```
<!--output-->
```text
share of malignant tumors: 0.078
oversampling INSIDE the pipeline: PR-AUC 0.881 | BEFORE the cross-validation: 0.994
```

Oversampling before the validation copies each malignant tumor several times: one copy falls in the training fold, another in the validation fold. With $k=1$, the classifier finds **the exact copy** of the point to evaluate (distance 0) and takes its label: the score is artificially almost perfect. Here, 7.8% of the tumors kept are malignant; the PR-AUC goes from 0.881 (correct pipeline) to 0.994 (leak). The case $k=1$ is the extreme one, because this classifier does nothing but retrieve the nearest point.


---

# Chapter 5: Evaluation, Calibration, and Interpretability — exercises and applications

> 🧭 This workbook chapter goes with chapter 5 of the book. The **applications** redo step by step, on the shop's data and on the real credit dataset, the calculations that the book only summarizes (metrics, thresholds, calibration, importances, SHAP, fairness, conformal prediction); work through the **exercises** by hand first: their **solutions** come at the end. Each exercise names the section of the book it puts into practice.

## Setup

A single cell loads the libraries and the data, splits the customers into three sets (training 7,200, calibration 2,400, test 2,400, stratified on `churn_90d`) and fits the three models of the chapter: logistic regression, random forest and gradient boosting. The applications that follow reuse its names: `P` (test probabilities of the three models), `p` (those of boosting), `yt` (the churn observed on the test set).


```python
import numpy as np, pandas as pd, warnings, math, itertools
warnings.filterwarnings("ignore")
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sklearn import metrics as M
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.preprocessing import StandardScaler

c = pd.read_csv("data/customers_ml.csv")
X = pd.get_dummies(c.drop(columns=["churn_90d", "spend_6m", "true_segment", "orders_after_target", "customer_id"]),
                   columns=["city", "acquisition_channel", "device", "preferred_category"], dtype=float)
X["average_order_missing"] = c["average_order"].isna().astype(float); X["satisfaction_missing"] = c["average_satisfaction"].isna().astype(float)
y = c["churn_90d"]
Xa, Xte, ya, yte = train_test_split(X, y, test_size=0.2, random_state=0, stratify=y)
Xtr, Xca, ytr, yca = train_test_split(Xa, ya, test_size=0.25, random_state=0, stratify=ya)
med = Xtr.median(); Xtr, Xca, Xte = Xtr.fillna(med), Xca.fillna(med), Xte.fillna(med)       # medians of the training set alone
sc = StandardScaler().fit(Xtr)
lr = LogisticRegression(max_iter=3000).fit(sc.transform(Xtr), ytr)
rf = RandomForestClassifier(150, min_samples_leaf=5, random_state=0, n_jobs=1).fit(Xtr, ytr)
gb = HistGradientBoostingClassifier(random_state=0).fit(Xtr, ytr)
P = {"logistic": lr.predict_proba(sc.transform(Xte))[:, 1], "forest": rf.predict_proba(Xte)[:, 1], "boosting": gb.predict_proba(Xte)[:, 1]}
yt = yte.to_numpy(); p = P["boosting"]
print(len(Xtr), len(Xca), len(Xte), round(yt.mean(), 3), {k: round(M.roc_auc_score(yt, v), 4) for k, v in P.items()})
```
<!--output-->
```text
7200 2400 2400 0.14 {'logistic': 0.8593, 'forest': 0.8881, 'boosting': 0.8971}
```
We recover the AUCs of the chapter (0.859, 0.888 and 0.897): the splits and the seeds are the same as in the book.

## Applications

### Application 5.1 — From score to decision: thresholds, costs and gain

*Sections 5.1.2 to 5.1.7 of the book.* **Goal**: turn the boosting probabilities into a campaign decision, and check how far the threshold formula $t^\star=c/(sV)$ can be trusted. A contact costs $c=5$ dollars and saves a churner with probability $s=0.4$; a saved customer is worth $V=60$ dollars.

**Step 1: the gain of the campaign for a few thresholds.** For the customers whose score reaches the threshold, the function `net_gain` adds up the expected gain (`s * V` for a churner) and subtracts the contact cost.


```python
def net_gain(score, t, c_contact=5.0, s=0.4, V=60.0):
    contacted = score >= t
    return float((s * V * yt[contacted]).sum() - c_contact * contacted.sum())

for t in [0.05, 0.1, 0.2, 0.3, 0.5]:
    yh = (p >= t).astype(int)
    print(f"t={t:.2f}  alerts={yh.sum():4d}  precision={M.precision_score(yt, yh):.3f}  recall={M.recall_score(yt, yh):.3f}  gain=${net_gain(p, t):7.1f}")
```
<!--output-->
```text
t=0.05  alerts= 954  precision=0.322  recall=0.911  gain=$ 2598.0
t=0.10  alerts= 692  precision=0.399  recall=0.819  gain=$ 3164.0
t=0.20  alerts= 460  precision=0.517  recall=0.706  gain=$ 3412.0
t=0.30  alerts= 350  precision=0.603  recall=0.626  gain=$ 3314.0
t=0.50  alerts= 230  precision=0.709  recall=0.484  gain=$ 2762.0
```
Among the five thresholds tried, the best is 0.2 (\$3,412); the usual threshold of 0.5 brings in only \$2,762, because it detects only 48% of the churners.

**Step 2: the best threshold on a fine grid.**


```python
grid = np.round(np.arange(0.02, 0.8, 0.01), 2)
g = np.array([net_gain(p, t) for t in grid])
print("best threshold:", grid[g.argmax()], "| gain:", round(g.max(), 1), "| theoretical threshold c/(sV):", round(5 / (0.4 * 60), 3))
```
<!--output-->
```text
best threshold: 0.18 | gain: 3473.0 | theoretical threshold c/(sV): 0.208
```
The observed maximum is \$3,473 at the threshold 0.18. The theoretical threshold $5/24=0.208$ gives \$3,391: \$82 less (2.4%), because the gain on a set of 2,400 customers is noisy and the curve is flat around the optimum.

**Step 3: sensitivity to the economics of the problem.** Vary the probability of success $s$ and the contact cost $c$, and compare the theoretical threshold with the best threshold of the grid.


```python
rows = []
for s in [0.2, 0.4, 0.6]:
    for cc in [2.0, 5.0, 10.0]:
        gg = np.array([net_gain(p, t, cc, s) for t in grid])
        rows.append((s, cc, round(cc / (s * 60), 3), grid[gg.argmax()], round(gg.max(), 0)))
print(pd.DataFrame(rows, columns=["success s", "cost c", "theoretical threshold", "best threshold (grid)", "max gain"]).to_string(index=False))
```
<!--output-->
```text
 success s  cost c  theoretical threshold  best threshold (grid)  max gain
       0.2     2.0                  0.167                   0.12    1988.0
       0.2     5.0                  0.417                   0.40     832.0
       0.2    10.0                  0.833                   0.79      58.0
       0.4     2.0                  0.083                   0.05    5460.0
       0.4     5.0                  0.208                   0.18    3473.0
       0.4    10.0                  0.417                   0.40    1664.0
       0.6     2.0                  0.056                   0.05    9144.0
       0.6     5.0                  0.139                   0.12    6596.0
       0.6    10.0                  0.278                   0.30    4096.0
```
In all nine cases, the best observed threshold stays close to the theoretical one (largest gap: 0.05 with this grid). The logic is the expected one: the more a contact costs, or the less often it succeeds, the higher the threshold and the fewer customers we contact. In the extreme case ($s=0.2$, $c=10$ dollars), the theoretical threshold is 0.83 and the maximum gain falls to \$58: almost no customer justifies a contact.

**Step 4: the formula assumes good probabilities, so it depends on the model.** Apply the same theoretical threshold to the three models.


```python
t_th = 5 / (0.4 * 60)
for k, pk in P.items():
    print(f"{k:11s} contacts {int((pk >= t_th).sum()):4d}  gain at the theoretical threshold ${net_gain(pk, t_th):7.1f}  | best gain on the grid ${max(net_gain(pk, t) for t in grid):7.1f}")
```
<!--output-->
```text
logistic    contacts  568  gain at the theoretical threshold $ 2776.0  | best gain on the grid $ 2829.0
forest      contacts  550  gain at the theoretical threshold $ 3226.0  | best gain on the grid $ 3352.0
boosting    contacts  445  gain at the theoretical threshold $ 3391.0  | best gain on the grid $ 3473.0
```
At the same threshold, the models do not contact the same number of customers (568, 550 and 445) and do not bring in as much: \$2,776 for the logistic model, \$3,226 for the forest, \$3,391 for boosting. A gap of 0.04 in AUC therefore represents, here, about \$600 of gain per campaign of 2,400 customers. Notice too that, for all three models, the theoretical threshold does slightly worse than the best threshold of the grid (by \$53, \$126 and \$82): that best threshold is chosen after the fact, on the test set itself, and no set of predicted probabilities is perfectly right (see application 5.5).

*Going further.* Add a budget constraint ("at most 300 contacts"): the best threshold becomes the one that selects exactly 300 customers. Compare the gain with that of the theoretical threshold (445 contacts).

### Application 5.2 — The ROC curve, the AUC and the average precision rebuilt by hand

*Sections 5.1.4 and 5.1.5 of the book.* **Goal**: stop seeing the AUC as a black box by recomputing it in several ways, then see with your own eyes why it does not react to prevalence.

**Step 1: the ROC curve by sorting the scores.** Sort the customers by decreasing score; going down the list, the recall (among the positives) and the false alarm rate (among the negatives) increase. The area is computed with trapezoids.


```python
def manual_roc(y_true, score):
    order = np.argsort(-score, kind="stable"); ys, ss = y_true[order], score[order]
    tp, fp = np.cumsum(ys), np.cumsum(1 - ys)
    keep = np.r_[np.diff(ss) != 0, True]                       # one point per distinct value of the score
    return np.r_[0, fp[keep] / fp[-1]], np.r_[0, tp[keep] / tp[-1]]

fpr, tpr = manual_roc(yt, p)
auc_trapezoid = np.sum(np.diff(fpr) * (tpr[1:] + tpr[:-1]) / 2)
print("AUC by trapezoids:", round(auc_trapezoid, 4), "| scikit-learn:", round(M.roc_auc_score(yt, p), 4), "| points on the curve:", len(fpr))
```
<!--output-->
```text
AUC by trapezoids: 0.8971 | scikit-learn: 0.8971 | points on the curve: 2401
```
The area by trapezoids (0.8971) is that of `scikit-learn`. The curve has 2,401 points: one per distinct value of the score, plus the origin.

**Step 2: the AUC as a Mann-Whitney statistic.** Through ranks: add up the ranks of the positives, subtract the smallest possible sum, and divide by the number of pairs.


```python
from scipy.stats import rankdata
ranks = rankdata(p)
n_pos, n_neg = int(yt.sum()), int((1 - yt).sum())
U = ranks[yt == 1].sum() - n_pos * (n_pos + 1) / 2                # Mann-Whitney statistic
print("U / (n+ n-) =", round(U / (n_pos * n_neg), 4), "| number of pairs:", n_pos * n_neg)
```
<!--output-->
```text
U / (n+ n-) = 0.8971 | number of pairs: 695231
```
The result is the same, 0.8971, computed on 695,231 pairs (337 churners times 2,063 customers who stay): the AUC is the probability that a churner has a higher score than a customer who stays (volume I, section 3.7.2).

**Step 3: the average precision.**


```python
prec, rec, _ = M.precision_recall_curve(yt, p)                     # recall is decreasing in these arrays
manual_ap = -np.sum(np.diff(rec) * prec[:-1])
print("AP by hand:", round(manual_ap, 4), "| scikit-learn:", round(M.average_precision_score(yt, p), 4))
```
<!--output-->
```text
AP by hand: 0.6496 | scikit-learn: 0.6496
```
**Step 4: the effect of prevalence.** Give each staying customer a weight $m$: it is as if there were $m$ times more of them, with the same scores.


```python
rows = []
for m in [1, 3, 10, 30]:
    w = np.where(yt == 0, float(m), 1.0)
    rows.append((m, round((w * yt).sum() / w.sum(), 3), round(M.roc_auc_score(yt, p, sample_weight=w), 4), round(M.average_precision_score(yt, p, sample_weight=w), 4)))
print(pd.DataFrame(rows, columns=["negatives x m", "prevalence", "AUC", "AP"]).to_string(index=False))
```
<!--output-->
```text
 negatives x m  prevalence    AUC     AP
             1       0.140 0.8971 0.6496
             3       0.052 0.8971 0.4399
            10       0.016 0.8971 0.2343
            30       0.005 0.8971 0.1152
```
The AUC stays frozen at 0.8971 whatever $m$; the average precision collapses from 0.650 to 0.115 when the prevalence goes from 14% to 0.5%. For a fraud detector (prevalence of around one percent), it is the last column that describes the user's real experience.

### Application 5.3 — Lift, gain and uncertainty when comparing two models

*Section 5.1.8 of the book.* **Goal**: think in terms of budget ("I can contact only 20% of the customers"), then ask whether the advantage of one model over another is larger than the noise.

**Step 1: share of churners reached and lift, for three budgets.**


```python
def capture(score, share):
    k = int(share * len(score)); o = np.argsort(-score)[:k]
    return yt[o].sum() / yt.sum(), yt[o].mean() / yt.mean()          # share of churners reached, lift

rows = [(k, share, *np.round(capture(pk, share), 3)) for k, pk in P.items() for share in (0.1, 0.2, 0.3)]
print(pd.DataFrame(rows, columns=["model", "share contacted", "churners reached", "lift"]).to_string(index=False))
```
<!--output-->
```text
   model  share contacted  churners reached  lift
logistic              0.1             0.412 4.125
logistic              0.2             0.641 3.205
logistic              0.3             0.760 2.532
  forest              0.1             0.481 4.807
  forest              0.2             0.706 3.531
  forest              0.3             0.813 2.710
boosting              0.1             0.499 4.985
boosting              0.2             0.724 3.620
boosting              0.3             0.831 2.770
```
By contacting 10% of the customers, boosting reaches 49.9% of the churners (lift 4.99), the forest 48.1% and the logistic model 41.2%. With a 20% budget: 72.4%, 70.6% and 64.1%. The two tree-based models are close; the logistic model is clearly behind.

**Step 2: from the budget to the gain in dollars.** With the same economics as in application 5.1 (an expected \$24 per churner contacted, \$5 per contact), compare the gain of the model with that of random targeting.


```python
for share in [0.05, 0.1, 0.2, 0.3, 0.5]:
    k = int(share * len(p)); o = np.argsort(-p)[:k]
    model = 24 * yt[o].sum() - 5 * k                                 # 24 = 0.4 x 60: expected gain of a contacted churner; $5 per contact
    chance = 24 * yt.mean() * k - 5 * k                              # expected value with random targeting
    print(f"{share:4.0%} contacted ({k:4d}): gain of the model ${model:7.1f} | gain of random targeting ${chance:7.1f}")
```
<!--output-->
```text
  5% contacted ( 120): gain of the model $ 1776.0 | gain of random targeting $ -195.6
 10% contacted ( 240): gain of the model $ 2832.0 | gain of random targeting $ -391.2
 20% contacted ( 480): gain of the model $ 3456.0 | gain of random targeting $ -782.4
 30% contacted ( 720): gain of the model $ 3120.0 | gain of random targeting $-1173.6
 50% contacted (1200): gain of the model $ 1608.0 | gain of random targeting $-1956.0
```
Random targeting loses money at every budget (each contact costs \$5 and brings in only $24\times0.14=3.4$ dollars on average). The model reaches its maximum around a 20% budget (\$3,456), then declines, since the extra contacts go to customers whose risk is below the break-even threshold.

**Step 3: the noise of the test set.** The AUC of boosting exceeds that of the logistic model by 0.038: is this gap larger than chance? Resample the customers of the test set 300 times (*bootstrap*, volume I, section 3.3.5) and recompute the gap each time, **for both models on the same customers** (a paired comparison).


```python
rng = np.random.default_rng(0); n = len(yt); diffs = []
for _ in range(300):
    i = rng.integers(0, n, n)                                        # resampling of the customers of the test set
    diffs.append(M.roc_auc_score(yt[i], P["boosting"][i]) - M.roc_auc_score(yt[i], P["logistic"][i]))
obs = M.roc_auc_score(yt, P["boosting"]) - M.roc_auc_score(yt, P["logistic"])
print("observed AUC gap:", round(obs, 4), "| 95% interval (paired bootstrap):", np.round(np.percentile(diffs, [2.5, 97.5]), 4))
```
<!--output-->
```text
observed AUC gap: 0.0378 | 95% interval (paired bootstrap): [0.0254 0.05  ]
```
The 95% interval of the AUC gap is $[0.025,\ 0.050]$: it excludes 0, so the advantage of boosting over the logistic model is real, at least on this type of data. *Going further:* redo the exercise for the forest against boosting. The observed gap is 0.009: does the interval contain 0?

### Application 5.4 — Regression: which loss for which decision?

*Section 5.1.10 of the book.* **Goal**: see that the "best" model depends on the metric, and therefore on the decision. A stock must be prepared for each customer's spend over the coming six months. Missing \$1 of demand (a stockout) costs \$3; planning \$1 too much (overstock) costs \$1.

**Step 1: three models, three training losses.** One boosting model trained to minimize the squared error (it predicts the mean), another the absolute error (the median), a third the pinball loss of level 0.75 (the third quartile).


```python
from sklearn.ensemble import HistGradientBoostingRegressor as HGBR
yr = c["spend_6m"]; ytr_r, yte_r = yr.loc[Xtr.index].to_numpy(), yr.loc[Xte.index].to_numpy()
models = {"mean (squared)": HGBR(max_iter=150, random_state=0), "median (absolute)": HGBR(loss="absolute_error", max_iter=150, random_state=0),
          "0.75 quantile": HGBR(loss="quantile", quantile=0.75, max_iter=150, random_state=0)}
pred = {k: np.clip(m.fit(Xtr, ytr_r).predict(Xte), 0, None) for k, m in models.items()}
def pinball(yv, q, tau): return float(np.mean(np.maximum(tau * (yv - q), (tau - 1) * (yv - q))))
for k, q in pred.items():
    print(f"{k:17s} MAE {M.mean_absolute_error(yte_r, q):6.2f}  RMSE {M.mean_squared_error(yte_r, q) ** 0.5:6.2f}  pinball(0.75) {pinball(yte_r, q, 0.75):6.2f}  share of y <= forecast {np.mean(yte_r <= q):.3f}")
```
<!--output-->
```text
mean (squared)    MAE  59.21  RMSE  98.61  pinball(0.75)  29.23  share of y <= forecast 0.612
median (absolute) MAE  55.42  RMSE  97.14  pinball(0.75)  31.41  share of y <= forecast 0.558
0.75 quantile     MAE  67.10  RMSE 104.40  pinball(0.75)  25.94  share of y <= forecast 0.729
```
The median model has the smallest absolute error (\$55.4) and the quantile model the smallest pinball loss of level 0.75 (25.9): each wins on the metric that is its own loss. The exception is the mean model: the median model has a slightly better RMSE (97.1 against 98.6). The gap is small, and training on a loss does not guarantee the best score for that loss on new data. The quantile model has the **worst** absolute error (\$67.1), and it is not biased "by mistake": it deliberately aims at the third quartile; 72.9% of the customers spend less than its forecast (the target is 75%).

**Step 2: the loss that matters, the cost of the stock.** A stockout costs three times as much as an overstock: the optimal level is the quantile of level $\tau=\dfrac{c_{\text{stockout}}}{c_{\text{stockout}}+c_{\text{overstock}}}=0.75$ (this is the "newsvendor" problem).


```python
c_stockout, c_overstock = 3.0, 1.0            # missing $1 of demand costs $3; planning $1 too much costs $1
print("optimal level tau = c_stockout / (c_stockout + c_overstock) =", c_stockout / (c_stockout + c_overstock))
for k, q in pred.items():
    cost = np.mean(np.where(yte_r > q, c_stockout * (yte_r - q), c_overstock * (q - yte_r)))
    print(f"{k:17s} average cost per customer: ${cost:6.2f}")
```
<!--output-->
```text
optimal level tau = c_stockout / (c_stockout + c_overstock) = 0.75
mean (squared)    average cost per customer: $116.92
median (absolute) average cost per customer: $125.64
0.75 quantile     average cost per customer: $103.75
```
The average cost per customer is **\$103.8** with the quantile model, against **\$116.9** with the mean model and **\$125.6** with the median model: an 11% saving compared with the mean model, although this model has the worst absolute error of the list. The right model is the one whose **loss is the loss of the decision**.

### Application 5.5 — Diagnosing and repairing calibration

*Sections 5.2.1 to 5.2.6 of the book.* **Goal**: measure the calibration of several models, repair a weighted logistic model, and put a dollar figure on the cost of bad calibration.

**Step 1: diagnosis.** Add the weighted logistic model (`class_weight="balanced"`) to the three models, then display the Brier score, the ECE and the mean predicted probability. Finally, look at the reliability diagram of the forest as a table.


```python
def reliability(yv, pv, n_bins=10):
    groups = np.array_split(np.argsort(pv), n_bins)                  # bins of equal size
    return np.array([[pv[g].mean(), yv[g].mean(), len(g)] for g in groups])
def ece(yv, pv, n_bins=10):
    t = reliability(yv, pv, n_bins); return float(np.sum(t[:, 2] * np.abs(t[:, 0] - t[:, 1])) / t[:, 2].sum())

lr_weighted = LogisticRegression(max_iter=3000, class_weight="balanced").fit(sc.transform(Xtr), ytr)
P["weighted logistic"] = lr_weighted.predict_proba(sc.transform(Xte))[:, 1]
for k, pk in P.items():
    print(f"{k:21s} Brier {M.brier_score_loss(yt, pk):.4f}  ECE {ece(yt, pk):.4f}  mean probability {pk.mean():.3f}")
print(pd.DataFrame(reliability(yt, P["forest"]), columns=["mean prob.", "observed rate", "size"]).round(3).to_string(index=False))
```
<!--output-->
```text
logistic              Brier 0.0872  ECE 0.0120  mean probability 0.136
forest                Brier 0.0808  ECE 0.0314  mean probability 0.139
boosting              Brier 0.0758  ECE 0.0137  mean probability 0.128
weighted logistic     Brier 0.1542  ECE 0.2087  mean probability 0.349
 mean prob.  observed rate  size
      0.003          0.004 240.0
      0.011          0.000 240.0
      0.022          0.008 240.0
      0.040          0.033 240.0
      0.062          0.038 240.0
      0.093          0.079 240.0
      0.135          0.100 240.0
      0.193          0.150 240.0
      0.284          0.317 240.0
      0.543          0.675 240.0
```
The weighted logistic model ranks well (see its AUC in the book) but announces 35% of churners on average when there are 14%: Brier score of 0.154, ECE of 0.209. The forest is underconfident: in the last bin, it announces 54% for 68% observed.

**Step 2: Platt scaling and isotonic regression, fitted on the calibration set.**


```python
from sklearn.isotonic import IsotonicRegression
def logit(s): s = np.clip(s, 1e-4, 1 - 1e-4); return np.log(s / (1 - s)).reshape(-1, 1)

yc = yca.to_numpy(); s_cal = lr_weighted.predict_proba(sc.transform(Xca))[:, 1]       # calibrate on the CALIBRATION set
platt = LogisticRegression(C=1e6, max_iter=1000).fit(logit(s_cal), yc)
iso = IsotonicRegression(out_of_bounds="clip").fit(s_cal, yc)
s_te = P["weighted logistic"]
versions = {"raw": s_te, "Platt": platt.predict_proba(logit(s_te))[:, 1], "isotonic": iso.predict(s_te)}
for k, pk in versions.items(): print(f"{k:11s} Brier {M.brier_score_loss(yt, pk):.4f}  ECE {ece(yt, pk):.4f}")
print("Platt: slope", round(float(platt.coef_[0, 0]), 3), "| intercept", round(float(platt.intercept_[0]), 3), "| ln(pi/(1-pi)) =", round(float(np.log(ytr.mean() / (1 - ytr.mean()))), 3))
```
<!--output-->
```text
raw         Brier 0.1542  ECE 0.2087
Platt       Brier 0.0881  ECE 0.0145
isotonic    Brier 0.0887  ECE 0.0191
Platt: slope 1.063 | intercept -1.789 | ln(pi/(1-pi)) = -1.812
```
Both methods bring the Brier score from 0.154 down to 0.088-0.089 (that of an ordinary logistic model is 0.087) and the ECE from 0.209 down to 0.014-0.019. The Platt intercept, $-1.789$, is close to $\ln\frac{\pi}{1-\pi}=-1.812$: without being told, the method found the prevalence shift created by the class weights (exercise 5.8).

**Step 3: what this changes for the decision.** Apply the theoretical threshold of application 5.1 ($0.208$) to the raw probabilities, then to the recalibrated ones.


```python
t_th = 5 / (0.4 * 60)                       # theoretical threshold of the campaign (application 5.1): valid for CALIBRATED probabilities
for k, pk in versions.items():
    print(f"{k:11s} contacts {int((pk >= t_th).sum()):4d}  net gain ${net_gain(pk, t_th):8.1f}")
```
<!--output-->
```text
raw         contacts 1363  net gain $   937.0
Platt       contacts  589  net gain $  2671.0
isotonic    contacts  571  net gain $  2617.0
```
With the raw probabilities, the theoretical threshold leads to contacting **1,363 customers** and brings in only **\$937**; with the Platt-recalibrated probabilities, 589 customers and **\$2,671** (571 customers and \$2,617 for the isotonic version). Yet Platt scaling does not change the ranking of the customers at all: bad calibration cost more than \$1,700 **without the AUC moving**.

### Application 5.6 — Three importances, three questions

*Sections 5.3.2 and 5.3.6 of the book.* **Goal**: compare permutation importance, the mean of the absolute SHAP values and the "gain" importance of LightGBM, and understand why they differ.

**Step 1: the three measures in a single table.**


```python
import lightgbm as lgb, shap
from sklearn.inspection import permutation_importance
mg = lgb.LGBMClassifier(n_estimators=150, learning_rate=0.05, num_leaves=15, min_child_samples=40, subsample=0.8, subsample_freq=1,
                        colsample_bytree=0.8, random_state=0, verbose=-1, n_jobs=1).fit(Xtr, ytr)
perm = permutation_importance(mg, Xte, yte, scoring="roc_auc", n_repeats=5, random_state=0, n_jobs=1).importances_mean
sv = shap.TreeExplainer(mg).shap_values(Xte.iloc[:500]); sv = sv[1] if isinstance(sv, list) else sv
gain = mg.booster_.feature_importance("gain")
tab = pd.DataFrame({"permutation": perm, "mean SHAP": np.abs(sv).mean(axis=0), "gain (share)": gain / gain.sum()}, index=Xte.columns)
print(tab.sort_values("mean SHAP", ascending=False).head(8).round(4).to_string())
```
<!--output-->
```text
                      permutation  mean SHAP  gain (share)
age                        0.0655     0.6834        0.1962
spend_12m                  0.0403     0.6476        0.1271
recency_days               0.0612     0.5583        0.1909
promo_share                0.0200     0.2780        0.0744
average_satisfaction       0.0409     0.2666        0.1380
orders_12m                 0.0072     0.2179        0.0402
loyalty_program            0.0088     0.2036        0.0281
email_open_rate           -0.0008     0.1394        0.0347
```
Age and recency are in the top three for all three measures; annual spend, 2nd for SHAP, is only 4th for the other two, just behind satisfaction. But look at `email_open_rate`: its permutation importance is negative (−0.0008, that is, zero up to noise), while its mean SHAP contribution (0.139) and its share of the gain (3.5%) are substantial.

**Step 2: the ranks.**


```python
ranks = tab.rank(ascending=False)
print(ranks.corr(method="spearman").round(3))
print(ranks.loc[["email_open_rate", "average_order", "tenure_months"]].astype(int))
```
<!--output-->
```text
              permutation  mean SHAP  gain (share)
permutation         1.000      0.642         0.618
mean SHAP           0.642      1.000         0.951
gain (share)        0.618      0.951         1.000
                 permutation  mean SHAP  gain (share)
email_open_rate           47          8             7
average_order             45         10            10
tenure_months             11         11             8
```
The two measures that look **inside the model** (SHAP and gain) agree almost perfectly (Spearman rank correlation 0.951); permutation, which measures the **loss of performance on the test set**, agrees less with them (0.64 and 0.62). The clearest gap: `email_open_rate`, 7th or 8th for the first two measures and 47th for permutation. Each measure answers its own question.

**Step 3: correlated features share the importance.** Add to `recency_days` a noisy copy (standard deviation of the noise: 0, 15, then 50 days) and measure the permutation importance of the original and of the copy.


```python
for noise in [0, 15, 50]:
    rng = np.random.default_rng(0)                                   # same seed for each noise level
    A, B = Xtr.copy(), Xte.copy()
    A["copy"] = A["recency_days"] + rng.normal(0, noise, len(A)); B["copy"] = B["recency_days"] + rng.normal(0, noise, len(B))
    m = lgb.LGBMClassifier(n_estimators=150, learning_rate=0.05, num_leaves=15, min_child_samples=40, subsample=0.8, subsample_freq=1,
                           colsample_bytree=0.8, random_state=0, verbose=-1, n_jobs=1).fit(A, ytr)
    imp = pd.Series(permutation_importance(m, B, yte, scoring="roc_auc", n_repeats=5, random_state=0, n_jobs=1).importances_mean, index=B.columns)
    print(f"noise of {noise:2d} days: recency {imp['recency_days']:.4f}  copy {imp['copy']:.4f}  sum {imp['recency_days'] + imp['copy']:.4f}")
```
<!--output-->
```text
noise of  0 days: recency 0.0551  copy -0.0002  sum 0.0549
noise of 15 days: recency 0.0189  copy 0.0126  sum 0.0315
noise of 50 days: recency 0.0330  copy 0.0026  sum 0.0356
```
Without noise (an exact copy), LightGBM uses in practice only one of the two columns: recency keeps 0.0551 and the copy gets 0. With a noise of 15 days, the importance is **shared** (0.0189 and 0.0126) and the sum (0.0315) is well below the importance of recency alone (0.0612 in the book). With a noise of 50 days, the copy counts for little by itself (0.0026), yet its presence is enough to bring the importance of the original down to 0.0330. The moral: the way importance is **split** between similar features is neither stable nor interpretable on its own.

### Application 5.7 — Explaining one customer: SHAP, LIME and stability

*Sections 5.3.4 to 5.3.6 of the book.* **Goal**: explain an individual prediction in several ways, and check what is exact and what is approximate.

**Step 1: SHAP and efficiency.** Choose a customer whose predicted risk is close to 55%.


```python
pm = mg.predict_proba(Xte)[:, 1]; idx = int(np.argsort(np.abs(pm - 0.55))[0])     # a customer whose predicted risk is close to 55%
phi = shap.TreeExplainer(mg).shap_values(Xte.iloc[[idx]]); phi = (phi[1] if isinstance(phi, list) else phi)[0]
top = np.argsort(-np.abs(phi))[:5]
print("customer", idx, "| predicted probability", round(float(pm[idx]), 3), "| observed churn", int(yte.iloc[idx]))
print([(Xte.columns[j], round(float(phi[j]), 3), float(Xte.iloc[idx, j])) for j in top])
base = float(np.ravel(shap.TreeExplainer(mg).expected_value)[-1])
print("base + sum of the SHAP values =", round(base + phi.sum(), 4), "| raw output of the model =", round(float(mg.predict(Xte.iloc[[idx]], raw_score=True)[0]), 4))
```
<!--output-->
```text
customer 961 | predicted probability 0.548 | observed churn 0
[('age', 1.019, 26.0), ('recency_days', 0.848, 365.0), ('promo_share', 0.622, 0.804), ('spend_12m', 0.565, 0.0), ('average_satisfaction', -0.485, 5.0)]
base + sum of the SHAP values = 0.1945 | raw output of the model = 0.1945
```
Customer number 961 has a risk of 0.548 (in the end, they stayed). Their five strongest contributions: age (26, $+1.02$), a recency of 365 days, that is, no order for a year ($+0.85$), a promotion share of 80% ($+0.62$), an annual spend of zero ($+0.57$), and a satisfaction of 5, which lowers the risk ($-0.49$). The base value plus the sum of the 47 contributions gives back the raw output of the model, 0.1945 in log-odds: this is Shapley efficiency, and it is exact.

**Step 2: the instability of LIME depends on the number of samples.** For 300, 1,500 and 6,000 fictitious customers, run LIME with five seeds and measure the overlap of the five most important features.


```python
from lime.lime_tabular import LimeTabularExplainer
def vars_lime(seed, n_samples):
    ex = LimeTabularExplainer(Xtr.to_numpy(), feature_names=list(Xtr.columns), mode="classification", random_state=seed)
    e = ex.explain_instance(Xte.iloc[idx].to_numpy(), mg.predict_proba, num_features=5, num_samples=n_samples)
    return {max((v for v in Xtr.columns if v in t), key=len) for t, _ in e.as_list()}      # longest match: "age" is also part of "average_order"
for n_samples in [300, 1500, 6000]:
    sets = [vars_lime(g, n_samples) for g in range(5)]
    jac = [len(sets[i] & sets[j]) / len(sets[i] | sets[j]) for i in range(5) for j in range(i + 1, 5)]
    print(f"{n_samples:5d} samples: mean overlap {np.mean(jac):.2f}, minimum {min(jac):.2f}")
```
<!--output-->
```text
  300 samples: mean overlap 0.63, minimum 0.43
 1500 samples: mean overlap 0.80, minimum 0.67
 6000 samples: mean overlap 1.00, minimum 1.00
```
With 300 samples, the mean overlap (Jaccard index) between two seeds is 63% (minimum 43%); with 1,500, 80% (minimum 67%); with 6,000, **100%**. LIME becomes stable when you give it enough samples; the price is computing time. A LIME explanation that does not state the number of samples and the seed is not reproducible.

**Step 3: exact Shapley values by enumeration.** For a simple model (a logistic regression on three features, output in log-odds), compute the Shapley values of the same customer by enumerating all the coalitions (with a background of 300 customers), then compare them with the formula $\beta_j(x_j-\bar x_j)$.


```python
cols = ["recency_days", "satisfaction_missing", "support_tickets_12m"]
m3 = LogisticRegression(max_iter=1000).fit(Xtr[cols], ytr)
background = Xtr[cols].sample(300, random_state=0).to_numpy(); x0 = Xte[cols].iloc[idx].to_numpy()
def v(S):                                    # value of a coalition S: set the features of S to the customer's values, the others follow the background
    Z = background.copy(); Z[:, list(S)] = x0[list(S)]
    return float((Z @ m3.coef_[0] + m3.intercept_[0]).mean())
phi_exact = [sum(math.factorial(len(S)) * math.factorial(2 - len(S)) / 6 * (v(S + (j,)) - v(S))
                 for r in range(3) for S in itertools.combinations([k for k in range(3) if k != j], r)) for j in range(3)]
print("exact Shapley:", np.round(phi_exact, 4), "| formula beta_j (x_j - mean):", np.round(m3.coef_[0] * (x0 - background.mean(axis=0)), 4))
```
<!--output-->
```text
exact Shapley: [ 1.6919  0.0497 -0.1831] | formula beta_j (x_j - mean): [ 1.6919  0.0497 -0.1831]
```
The two calculations agree to the last digit (1.6919, 0.0497 and −0.1831): for a linear model, the Shapley value of a feature is exactly its coefficient times the customer's deviation from the mean (exercise 5.10).

### Application 5.8 — A fairness audit on the real credit dataset

*Sections 5.4.1 to 5.4.4 of the book.* **Goal**: audit a default model by group, measure the uncertainty of the gaps, then test fairness "through unawareness". The data are **real** (UCI, CC0 license) and the study is a methodological illustration (see the warning in section 5.4.1).

**Step 1: the model.**


```python
cr = pd.read_csv("data/credit_default.csv")
cr["age_group"] = pd.cut(cr["age"], [0, 29, 44, 200], labels=["under 30", "30 to 44", "45 and over"]).astype(str)
cr["sex_label"] = cr["sex"].map({1: "male", 2: "female"})
vars_with = [k for k in cr.columns if k not in ("default", "age_group", "sex_label")]
tr, te = train_test_split(cr, test_size=0.3, random_state=0, stratify=cr["default"])
m_with = HistGradientBoostingClassifier(max_iter=150, random_state=0).fit(tr[vars_with], tr["default"])
s = m_with.predict_proba(te[vars_with])[:, 1]; y5 = te["default"].to_numpy(); t_alert = float(np.quantile(s, 0.75))
print(cr.shape, "| default rate", round(cr["default"].mean(), 4), "| test AUC", round(M.roc_auc_score(y5, s), 4), "| threshold (25% of alerts)", round(t_alert, 3))
```
<!--output-->
```text
(30000, 26) | default rate 0.2212 | test AUC 0.7765 | threshold (25% of alerts) 0.271
```
The dataset has 30,000 customers and 26 columns (24 original ones plus two group columns), with a default rate of 22.1%. The model reaches an AUC of 0.7765; we flag the riskiest 25% of the cases (score above 0.271).

**Step 2: the audit by group.**


```python
def by_group(score, y, g, t):
    rows = {}
    for name in np.unique(g):
        m = g == name; al = score[m] >= t; yy = y[m]
        tp, fp = (al & (yy == 1)).sum(), (al & (yy == 0)).sum(); fn, tn = (~al & (yy == 1)).sum(), (~al & (yy == 0)).sum()
        rows[name] = dict(size=int(m.sum()), default_rate=yy.mean(), alert_rate=al.mean(), recall=tp / (tp + fn), false_alarms=fp / (fp + tn), precision=tp / (tp + fp))
    return pd.DataFrame(rows).T
for var in ["sex_label", "age_group"]:
    print(by_group(s, y5, te[var].to_numpy(), t_alert).round(3).to_string(), "\n")
```
<!--output-->
```text
          size  default_rate  alert_rate  recall  false_alarms  precision
female  5353.0         0.206       0.234   0.571         0.147      0.502
male    3647.0         0.244       0.273   0.574         0.176      0.513 

               size  default_rate  alert_rate  recall  false_alarms  precision
30 to 44     4497.0         0.212       0.234   0.533         0.154      0.483
45 and over  1618.0         0.255       0.279   0.610         0.165      0.559
under 30     2885.0         0.216       0.258   0.608         0.162      0.509 
```
By sex, the recall is almost identical (0.571 for women and 0.574 for men), but the alert rate (0.234 against 0.273) and the false alarm rate (0.147 against 0.176) differ. By age, the recall ranges from 0.533 (30 to 44) to 0.61 (the other two classes).

**Step 3: are the gaps larger than the noise?** Resample the 9,000 cases of the test set 300 times and recompute the largest gaps by sex.


```python
def gaps(score, y, g, t):
    tab = by_group(score, y, g, t); return np.array([np.ptp(tab["alert_rate"]), np.ptp(tab["recall"])])
g_sex = te["sex_label"].to_numpy(); rng = np.random.default_rng(0); n = len(y5); b = []
for _ in range(300):
    i = rng.integers(0, n, n); b.append(gaps(s[i], y5[i], g_sex[i], t_alert))
b = np.array(b); obs = gaps(s, y5, g_sex, t_alert)
print("alert rate gap:", round(obs[0], 3), "95% CI", np.round(np.percentile(b[:, 0], [2.5, 97.5]), 3), "| recall gap:", round(obs[1], 3), "95% CI", np.round(np.percentile(b[:, 1], [2.5, 97.5]), 3))
```
<!--output-->
```text
alert rate gap: 0.039 95% CI [0.023 0.057] | recall gap: 0.003 95% CI [0.001 0.053]
```
The gap in alert rate (0.039) has a 95% interval of $[0.023,\ 0.057]$: it is solidly positive. The gap in recall (0.003) has an interval of $[0.001,\ 0.053]$: equal opportunity is "almost achieved" on the sample, but **the data do not let us rule out** a gap of about 5 points. (A largest gap between groups is always positive by construction: its bootstrap interval never contains 0.)

**Step 4: removing sex, and looking for proxies.**


```python
vars_without = [k for k in vars_with if k != "sex"]
m_without = HistGradientBoostingClassifier(max_iter=150, random_state=0).fit(tr[vars_without], tr["default"])
s2 = m_without.predict_proba(te[vars_without])[:, 1]; t2 = float(np.quantile(s2, 0.75))
print("AUC without sex:", round(M.roc_auc_score(y5, s2), 4), "| gaps (alert, recall) without sex:", np.round(gaps(s2, y5, g_sex, t2), 4), "| with:", np.round(obs, 4))
from sklearn.model_selection import cross_val_predict
proxy = cross_val_predict(HistGradientBoostingClassifier(max_iter=100, random_state=0), cr[vars_without], (cr["sex"] == 2).astype(int), cv=3, method="predict_proba")[:, 1]
print("AUC for recovering sex from the other variables:", round(M.roc_auc_score((cr["sex"] == 2).astype(int), proxy), 4))
```
<!--output-->
```text
AUC without sex: 0.7741 | gaps (alert, recall) without sex: [0.0301 0.0009] | with: [0.0393 0.0029]
AUC for recovering sex from the other variables: 0.6441
```
Without the sex variable, the AUC goes from 0.7765 to 0.7741; the gaps in alert rate and recall by sex go from (0.0393, 0.0029) to (0.0301, 0.0009): they shrink a little without disappearing. And the other variables are enough to recover sex with an AUC of 0.644: they are proxies for it.

### Application 5.9 — Thresholds by group, and what they cost

*Section 5.4.5 of the book.* **Goal**: compare three decision policies (single threshold, equal opportunity, demographic parity) on sex and on age, with a cost of errors (a missed default costs 5, a false alarm 1).

**Step 1: the three policies.**


```python
def policy(score, y, g, mode, t0):
    target = ((score >= t0) & (y == 1)).sum() / (y == 1).sum(); al = np.zeros(len(y), dtype=bool)
    for name in np.unique(g):
        m = g == name
        if mode == "single": t = t0
        elif mode == "opportunity": t = np.quantile(score[m & (y == 1)], 1 - target)     # same recall in all groups
        else: t = np.quantile(score[m], 0.75)                                            # same alert rate (25%) in all groups
        al[m] = score[m] >= t
    return al
c_fn, c_fp = 5.0, 1.0
for var in ["sex_label", "age_group"]:
    g = te[var].to_numpy()
    for mode in ["single", "opportunity", "parity"]:
        al = policy(s, y5, g, mode, t_alert); tab = by_group(al.astype(float), y5, g, 0.5)
        cost = (c_fn * (~al & (y5 == 1)).sum() + c_fp * (al & (y5 == 0)).sum()) / len(y5) * 1000
        print(f"{var:10s} {mode:11s} cost {cost:6.1f} | gaps: alert {np.ptp(tab['alert_rate']):.3f}  recall {np.ptp(tab['recall']):.3f}  precision {np.ptp(tab['precision']):.3f}  false alarms {np.ptp(tab['false_alarms']):.3f}")
```
<!--output-->
```text
sex_label  single      cost  596.1 | gaps: alert 0.039  recall 0.003  precision 0.011  false alarms 0.030
sex_label  opportunity cost  597.0 | gaps: alert 0.036  recall 0.001  precision 0.016  false alarms 0.025
sex_label  parity      cost  594.9 | gaps: alert 0.000  recall 0.040  precision 0.052  false alarms 0.009
age_group  single      cost  596.1 | gaps: alert 0.044  recall 0.077  precision 0.076  false alarms 0.011
age_group  opportunity cost  601.1 | gaps: alert 0.036  recall 0.002  precision 0.143  false alarms 0.054
age_group  parity      cost  598.3 | gaps: alert 0.000  recall 0.051  precision 0.121  false alarms 0.031
```
These are the results of the table in 5.4.5. For age, for example, equal opportunity brings the recall gap from 0.077 down to 0.002, but raises the precision gap from 0.076 to 0.143 and the false alarm gap from 0.011 to 0.054. The average cost (595 to 601 per 1,000 cases) varies little.

**Step 2: other groups, and the trap of small sizes.**


```python
te2 = te.copy()
te2["marital_status"] = te2["marriage"].map({1: "married", 2: "single"}).fillna("other")
te2["education_level"] = te2["education"].map({1: "graduate school", 2: "university", 3: "high school"}).fillna("other")
for var in ["marital_status", "education_level"]:
    print(by_group(s, y5, te2[var].to_numpy(), t_alert).round(3).to_string(), "\n")
```
<!--output-->
```text
           size  default_rate  alert_rate  recall  false_alarms  precision
married  4098.0         0.241       0.268   0.578         0.169      0.520
other     122.0         0.197       0.221   0.500         0.153      0.444
single   4780.0         0.205       0.235   0.569         0.149      0.495 

                   size  default_rate  alert_rate  recall  false_alarms  precision
graduate school  3170.0         0.190       0.216   0.564         0.134      0.496
high school      1450.0         0.268       0.300   0.624         0.182      0.556
other             139.0         0.108       0.043   0.133         0.032      0.333
university       4241.0         0.232       0.265   0.564         0.174      0.495 
```
By marital status, the alert rates (0.235 for single people, 0.268 for married people) follow the default rates (0.205 and 0.241). By education level, the "high school" customers have the highest default rate (0.268). The "other" group (139 customers, 10.8% of defaults, recall 0.133) is too small for its rates to be interpretable: **a gap measured on a handful of positive cases (15 here) is essentially noise**, and a serious audit says so.

### Application 5.10 — Conformal prediction: classification and regression

*Sections 5.5.1 to 5.5.6 of the book.* **Goal**: build prediction sets with a guarantee, see that the guarantee is marginal, check it by simulation for two models and several calibration sizes, then move on to regression.

**Step 1: LAC sets and the Mondrian correction.** (LAC is the global method of the book, with a single quantile for all customers.)


```python
alpha = 0.10
def q_conf(sc_, alpha):
    sc_ = np.sort(sc_); k = int(np.ceil((len(sc_) + 1) * (1 - alpha)))          # k-th smallest score, k = ceil((n+1)(1-alpha))
    return float(sc_[k - 1]) if k <= len(sc_) else float("inf")
pcal, ptest = gb.predict_proba(Xca), gb.predict_proba(Xte); ycal = yca.to_numpy()
s_cal = 1 - pcal[np.arange(len(ycal)), ycal]; q = q_conf(s_cal, alpha)
sets = (1 - ptest) <= q; cover = sets[np.arange(len(yt)), yt]
print("q =", round(q, 4), "| coverage", round(cover.mean(), 4), "| churners", round(cover[yt == 1].mean(), 4), "| stayers", round(cover[yt == 0].mean(), 4), "| mean size", round(sets.sum(1).mean(), 3))
qk = [q_conf(s_cal[ycal == k], alpha) for k in (0, 1)]                            # Mondrian: one quantile per class
sets_m = np.column_stack([(1 - ptest[:, 0]) <= qk[0], (1 - ptest[:, 1]) <= qk[1]]); cm = sets_m[np.arange(len(yt)), yt]
print("Mondrian: churners", round(cm[yt == 1].mean(), 4), "| stayers", round(cm[yt == 0].mean(), 4), "| mean size", round(sets_m.sum(1).mean(), 3))
```
<!--output-->
```text
q = 0.5221 | coverage 0.9025 | churners 0.4955 | stayers 0.969 | mean size 1.006
Mondrian: churners 0.9021 | stayers 0.9157 | mean size 1.213
```
The overall coverage is 90.25%, but it is only 49.6% for the churners. With one quantile per class (Mondrian), it becomes valid within each class (90.2% and 91.6%) at the price of slightly larger sets (1.21 classes on average against 1.01).

**Step 2: the guarantee does not depend on the model.** Draw a calibration set of $n$ customers from the pool (calibration + test) 400 times and measure the coverage on the others, for boosting then for logistic regression, to be compared with the theoretical Beta distribution.


```python
from scipy.stats import beta as beta_
def simulate(scores, n_cal, reps=400, seed=1):
    rng = np.random.default_rng(seed); cov = []
    for _ in range(reps):
        perm = rng.permutation(len(scores)); q = q_conf(scores[perm[:n_cal]], alpha); cov.append((scores[perm[n_cal:]] <= q).mean())
    return np.mean(cov), np.std(cov)
yy = np.concatenate([ycal, yt]); Z = pd.concat([Xca, Xte])
pools = {"boosting": gb.predict_proba(Z), "logistic": lr.predict_proba(sc.transform(Z))}
for name, pp in pools.items():
    sp = 1 - pp[np.arange(len(yy)), yy]
    for n_cal in [50, 100, 300, 1000]:
        m_, sd_ = simulate(sp, n_cal); k = int(np.ceil((n_cal + 1) * (1 - alpha))); th = beta_(k, n_cal + 1 - k)
        print(f"{name:10s} n = {n_cal:4d}: coverage {m_:.4f} (standard deviation {sd_:.4f}) | theory {th.mean():.4f} ({th.std():.4f})")
```
<!--output-->
```text
boosting   n =   50: coverage 0.9009 (standard deviation 0.0416) | theory 0.9020 (0.0412)
boosting   n =  100: coverage 0.8994 (standard deviation 0.0303) | theory 0.9010 (0.0296)
boosting   n =  300: coverage 0.9001 (standard deviation 0.0171) | theory 0.9003 (0.0172)
boosting   n = 1000: coverage 0.8998 (standard deviation 0.0104) | theory 0.9001 (0.0095)
logistic   n =   50: coverage 0.9030 (standard deviation 0.0400) | theory 0.9020 (0.0412)
logistic   n =  100: coverage 0.9000 (standard deviation 0.0294) | theory 0.9010 (0.0296)
logistic   n =  300: coverage 0.9004 (standard deviation 0.0175) | theory 0.9003 (0.0172)
logistic   n = 1000: coverage 0.8998 (standard deviation 0.0105) | theory 0.9001 (0.0095)
```
For both models, the mean coverage is 90% to within 0.3 points, **whatever the size $n$** of the calibration set, and the standard deviation sticks to the theory (0.0416 against 0.0412 for $n=50$; 0.0171 against 0.0172 for $n=300$). The model matters for the **size of the sets**, not for the validity. (At $n=1{,}000$, the observed standard deviation, 0.0104, is slightly larger than the theoretical one, 0.0095: the remaining test set has only 3,800 customers, and its own fluctuations add up.)

**Step 3: regression, constant width against CQR.**


```python
yr = c["spend_6m"]; ytr_r, ycal_r, yte_r = (yr.loc[X_.index].to_numpy() for X_ in (Xtr, Xca, Xte))
reg = HGBR(max_iter=150, random_state=0).fit(Xtr, ytr_r)
q_r = q_conf(np.abs(ycal_r - reg.predict(Xca)), alpha); mu = reg.predict(Xte); lo, hi = np.maximum(mu - q_r, 0), mu + q_r
gl, gh = (HGBR(loss="quantile", quantile=a, max_iter=150, random_state=0).fit(Xtr, ytr_r) for a in (alpha / 2, 1 - alpha / 2))
q_c = q_conf(np.maximum(gl.predict(Xca) - ycal_r, ycal_r - gh.predict(Xca)), alpha)
lo2, hi2 = np.maximum(gl.predict(Xte) - q_c, 0), gh.predict(Xte) + q_c
tert = pd.qcut(mu, 3, labels=["low", "medium", "high"])
for name, (l, h) in {"constant width": (lo, hi), "CQR": (lo2, hi2)}.items():
    ok = (yte_r >= l) & (yte_r <= h)
    print(f"{name:18s} coverage {ok.mean():.3f}  mean width {np.mean(h - l):6.1f}  by third of the forecast:", {t: round(float(ok[tert == t].mean()), 3) for t in tert.categories})
```
<!--output-->
```text
constant width     coverage 0.910  mean width  210.1  by third of the forecast: {'low': 0.994, 'medium': 0.975, 'high': 0.76}
CQR                coverage 0.910  mean width  185.3  by third of the forecast: {'low': 0.922, 'medium': 0.916, 'high': 0.892}
```
Both methods cover 91% of the customers, but conformalized quantile regression is narrower on average (\$185 against \$210) and much more even: its coverage by third of the forecast is 0.92, 0.92 and 0.89, against 0.99, 0.98 and 0.76 for the constant-width intervals.

## Exercises

### Exercise 5.1 ⭐ — A confusion matrix by hand (section 5.1.2)

Out of 1,000 customers, 75 are going to leave. The model issues 60 alerts, 45 of which are correct.
1. Complete the confusion matrix.
2. Compute the accuracy, the precision, the recall, the specificity, the $F_1$, the $F_2$ and the Matthews coefficient.
3. Compare the accuracy with that of the "nobody leaves" model.

### Exercise 5.2 ⭐ — $F_\beta$ measures (section 5.1.2)

A model has a precision of 0.8 and a recall of 0.5. Compute $F_1$, $F_2$ and $F_{0.5}$. Missing a churner costs four times as much as a false alarm: which of the three measures is the most consistent with this situation? Why does it not replace a cost calculation?

### Exercise 5.3 ⭐⭐ — The AUC through pairs (section 5.1.4)

Four customers who leave have the scores 0.9, 0.8, 0.55 and 0.4. Five customers who stay have the scores 0.7, 0.5, 0.4, 0.2 and 0.1.
1. How many (churner, stayer) pairs are there?
2. Compute the AUC as the proportion of correctly ordered pairs (a tie counts for half a pair).
3. Give the points $(\mathrm{FPR},\mathrm{TPR})$ of the ROC curve and recover the AUC with trapezoids.

### Exercise 5.4 ⭐⭐ — ROC against precision-recall (section 5.1.5)

A detector has a recall of 0.8 and a false alarm rate of 0.1. Express its precision as a function of the prevalence $\pi$, then compute it for $\pi=10\%$, $1\%$ and $0.1\%$. What happens to the ROC point? What does this imply for the choice between the AUC and the AP?

### Exercise 5.5 ⭐⭐ — The threshold from the costs, and calibration (section 5.1.7)

A campaign costs \$8 per contact, succeeds with probability 0.25 and brings in \$120 per success.
1. What is the theoretical threshold?
2. The model announces probabilities that are **twice too large**. What happens if we apply the threshold of question 1 to these probabilities? Which threshold should we apply? Check on the boosting probabilities (test set).

### Exercise 5.6 ⭐ — Log loss and Brier score (section 5.1.6)

Five predictions $\hat p=(0.9,\ 0.8,\ 0.3,\ 0.6,\ 0.1)$ for the outcomes $y=(1,\ 1,\ 0,\ 1,\ 0)$. Compute the log loss and the Brier score, then the Brier score of the constant model, and the "skill score" of the model.

### Exercise 5.7 ⭐⭐ — The ECE by hand (section 5.2.1)

Four bins of 100 customers: mean predicted probability 0.05, 0.20, 0.50, 0.80; observed churn rates 0.08, 0.15, 0.60, 0.70. Compute the ECE. In which bins is the model optimistic (it underestimates the risk of churn) or pessimistic? Which differences are plausibly due to chance?

### Exercise 5.8 ⭐⭐⭐ — Class weights and the shift of the intercept (section 5.2.6)

Show that if a logistic regression is trained with weights that give each class half of the total weight, the intercept is shifted by $-\ln\frac{\pi}{1-\pi}$ relative to that of an unweighted model, and the slopes are unchanged. Check by simulation.

### Exercise 5.9 ⭐⭐ — Shapley values by hand (section 5.3.5)

Three features A, B, C have the coalition values $v(\varnothing)=0$, $v(A)=10$, $v(B)=20$, $v(C)=0$, $v(AB)=40$, $v(AC)=10$, $v(BC)=20$, $v(ABC)=45$.
1. Compute the Shapley values of A, B and C by listing the six orders of arrival.
2. Check efficiency.
3. Feature C brings nothing on its own: why is it not a "null player"?

### Exercise 5.10 ⭐⭐⭐ — SHAP for a linear model (section 5.3.6)

For $f(x)=\beta_0+\sum_j\beta_jx_j$ and independent features, show that the Shapley value of feature $j$ (in the version "absent features are replaced by their distribution") is $\varphi_j=\beta_j\,(x_j-E[X_j])$. Check on $\beta=(2,-1,0.5)$, $x=(3,0,2)$.

### Exercise 5.11 ⭐⭐ — The fairness criteria (section 5.4.2)

Two groups have the following confusion matrices (TP, FP, FN, TN): group A: (40, 20, 20, 120); group B: (30, 10, 30, 230). For each one, compute the default rate, the alert rate, the recall, the false alarm rate and the precision. Which of the criteria (demographic parity, equal opportunity, predictive parity, equal false alarm rates) are satisfied?

### Exercise 5.12 ⭐⭐⭐ — The impossibility (section 5.4.4)

Prove the identity $\mathrm{FPR}=\dfrac{p}{1-p}\cdot\dfrac{1-\mathrm{PPV}}{\mathrm{PPV}}\cdot(1-\mathrm{FNR})$. Application: two groups have the same precision (0.6) and the same recall (0.5) but prevalences of 30% and 10%. What false alarm rates does this imply? What do you conclude?

### Exercise 5.13 ⭐⭐ — The conformal quantile (section 5.5.2)

Nineteen calibration scores (sorted): 0.02, 0.05, 0.07, 0.09, 0.12, 0.15, 0.18, 0.21, 0.25, 0.29, 0.33, 0.38, 0.41, 0.46, 0.52, 0.58, 0.66, 0.74, 0.91.
1. Compute $\hat q$ for $\alpha=0.10$, then for $\alpha=0.20$.
2. A customer has a probability of churn of 0.30 (score $1-\hat p_y$ for each class). Give their prediction set in both cases.
3. What becomes of $\hat q$ with only 8 scores and $\alpha=0.10$? Interpret.

### Exercise 5.14 ⭐⭐⭐ — The distribution of the coverage (section 5.5.3)

If the scores are continuous, show that, **conditionally on the calibration set**, the coverage of a new score follows a Beta$(k,\,n+1-k)$ distribution as the calibration set varies. Compute its mean and its standard deviation for $n=99$ and $\alpha=0.10$, then check by simulation with uniform scores.

## Solutions

### Solution 5.1

1. TP = 45, FP = 60 − 45 = 15, FN = 75 − 45 = 30, TN = 1,000 − 45 − 15 − 30 = 910.
2. Accuracy $=955/1000=0.955$; precision $=45/60=0.75$; recall $=45/75=0.60$; specificity $=910/925\approx0.984$; $F_1=\dfrac{2\times0.75\times0.6}{1.35}\approx0.667$; $F_2=\dfrac{5\times0.75\times0.6}{4\times0.75+0.6}=0.625$; MCC $=\dfrac{45\times910-15\times30}{\sqrt{60\cdot75\cdot925\cdot940}}\approx0.647$.
3. "Nobody leaves" has an accuracy of $925/1000=0.925$: the model gains only three points of accuracy, although it detects 60% of the churners.


```python
TP, FP, FN, TN = 45, 15, 30, 910
n = TP + FP + FN + TN; P_, R_ = TP / (TP + FP), TP / (TP + FN)
print("accuracy", (TP + TN) / n, "| precision", P_, "| recall", R_, "| specificity", round(TN / (TN + FP), 4), "| majority", (FP + TN) / n)
print("F1", round(2 * P_ * R_ / (P_ + R_), 4), "| F2", round(5 * P_ * R_ / (4 * P_ + R_), 4), "| MCC", round((TP * TN - FP * FN) / math.sqrt((TP + FP) * (TP + FN) * (TN + FP) * (TN + FN)), 4))
```
<!--output-->
```text
accuracy 0.955 | precision 0.75 | recall 0.6 | specificity 0.9838 | majority 0.925
F1 0.6667 | F2 0.625 | MCC 0.6475
```
### Solution 5.2

$F_1=\dfrac{2\times0.8\times0.5}{1.3}\approx0.615$; $F_2=\dfrac{5\times0.8\times0.5}{4\times0.8+0.5}=\dfrac{2}{3.7}\approx0.541$; $F_{0.5}=\dfrac{1.25\times0.8\times0.5}{0.25\times0.8+0.5}=\dfrac{0.5}{0.7}\approx0.714$.

In terms of counts, $F_\beta=\dfrac{(1+\beta^2)\,TP}{(1+\beta^2)\,TP+\beta^2\,FN+FP}$: a missed churner weighs $\beta^2$ times as much as a false alarm. If missing a churner costs four times as much as a false alarm, $\beta=2$ (that is, $\beta^2=4$) is consistent, hence $F_2\approx0.54$. But the $F_\beta$ is a *heuristic* compromise: it ignores the number of true negatives and the actual value of the gains. To decide, compute the expected cost (section 5.1.7).


```python
P_, R_ = 0.8, 0.5
for beta in [1, 2, 0.5]:
    print(f"F{beta} =", round((1 + beta ** 2) * P_ * R_ / (beta ** 2 * P_ + R_), 4))
```
<!--output-->
```text
F1 = 0.6154
F2 = 0.5405
F0.5 = 0.7143
```
### Solution 5.3

1. $4\times5=20$ pairs.
2. Pairs won: 0.9 beats the 5 stayers (5); 0.8 beats all 5 (5); 0.55 beats 0.5, 0.4, 0.2 and 0.1 but not 0.7 (4); 0.4 beats 0.2 and 0.1 (2) and ties with the stayer at 0.4 (0.5). Total $5+5+4+2+0.5=16.5$, hence $\mathrm{AUC}=16.5/20=0.825$.
3. Sweeping the thresholds from top to bottom: $(0,\,0)\to(0,\,0.25)\to(0,\,0.5)$ (after 0.9 and 0.8) $\to(0.2,\,0.5)$ (stayer at 0.7) $\to(0.2,\,0.75)$ (0.55) $\to(0.4,\,0.75)$ (stayer at 0.5) $\to(0.6,\,1)$ (0.4: two tied customers, one from each class) $\to(0.8,\,1)\to(1,\,1)$. Area by trapezoids:
$$0.2\times0.5+0.2\times0.75+0.2\times\tfrac{0.75+1}{2}+0.2\times1+0.2\times1=0.1+0.15+0.175+0.2+0.2=0.825.$$


```python
pos = np.array([0.9, 0.8, 0.55, 0.4]); neg = np.array([0.7, 0.5, 0.4, 0.2, 0.1])
won = (pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum()
print("pairs:", pos.size * neg.size, "| won (tie = 1/2):", won, "| AUC =", won / (pos.size * neg.size))
print("scikit-learn AUC:", M.roc_auc_score([1] * 4 + [0] * 5, np.r_[pos, neg]))
```
<!--output-->
```text
pairs: 20 | won (tie = 1/2): 16.5 | AUC = 0.825
scikit-learn AUC: 0.825
```
### Solution 5.4

The precision is $\dfrac{TP}{TP+FP}=\dfrac{\mathrm{TPR}\cdot\pi}{\mathrm{TPR}\cdot\pi+\mathrm{FPR}\cdot(1-\pi)}$ (dividing by the sample size: there are $\pi n$ positives and $(1-\pi)n$ negatives). With TPR $=0.8$ and FPR $=0.1$:

- $\pi=10\%$: $\dfrac{0.08}{0.08+0.09}=0.471$;
- $\pi=1\%$: $\dfrac{0.008}{0.008+0.099}=0.075$;
- $\pi=0.1\%$: $\dfrac{0.0008}{0.0008+0.0999}=0.0079$.

The ROC point $(0.1,\,0.8)$ has not moved, but fewer than one alert in a hundred is justified at a prevalence of 0.1%. The AUC does not see this phenomenon; the average precision does.


```python
tpr, fpr = 0.8, 0.1
for prev in [0.1, 0.01, 0.001]:
    print(f"prevalence {prev:5.3f}: precision = {tpr * prev / (tpr * prev + fpr * (1 - prev)):.4f}")
```
<!--output-->
```text
prevalence 0.100: precision = 0.4706
prevalence 0.010: precision = 0.0748
prevalence 0.001: precision = 0.0079
```
### Solution 5.5

1. $t^\star=\dfrac{c}{sV}=\dfrac{8}{0.25\times120}=\dfrac{8}{30}\approx0.267$.
2. If the model announces $\hat p=2p$, the customer with true probability $p$ is contacted as soon as $2p\ge0.267$, that is, $p\ge0.133$: we contact too many customers (585 instead of 373 on the test set), many of whom are not profitable. We must apply the **corrected** threshold $2t^\star=0.533$ to the inflated probabilities, which amounts to the same threshold on the true probabilities. Check: the gain is \$3,496 with the original probabilities at the theoretical threshold, **\$3,180** with the doubled probabilities at the same threshold (a loss of \$316), and again **\$3,496** at the corrected threshold.


```python
c_, s_, V_ = 8.0, 0.25, 120.0
t_th = c_ / (s_ * V_); print("theoretical threshold:", round(t_th, 4))
for factor in [1.0, 2.0]:                    # does the model announce the true probability (x1) or twice that (x2)?
    pk = np.clip(p * factor, 0, 1)
    print(f"probabilities x{factor:.0f}: gain at the theoretical threshold ${net_gain(pk, t_th, c_, s_, V_):7.1f} ({int((pk >= t_th).sum())} contacts) | at the corrected threshold {factor * t_th:.3f}: ${net_gain(pk, factor * t_th, c_, s_, V_):7.1f} ({int((pk >= factor * t_th).sum())} contacts)")
```
<!--output-->
```text
theoretical threshold: 0.2667
probabilities x1: gain at the theoretical threshold $ 3496.0 (373 contacts) | at the corrected threshold 0.267: $ 3496.0 (373 contacts)
probabilities x2: gain at the theoretical threshold $ 3180.0 (585 contacts) | at the corrected threshold 0.533: $ 3496.0 (373 contacts)
```
### Solution 5.6

Log loss: $-\ln0.9=0.105$; $-\ln0.8=0.223$; $-\ln0.7=0.357$; $-\ln0.6=0.511$; $-\ln0.9=0.105$; mean $\approx0.260$. Brier: $(0.01+0.04+0.09+0.16+0.01)/5=0.062$. The constant model announces the frequency $0.6$: $(3\times0.16+2\times0.36)/5=0.24$. Skill score: $1-0.062/0.24\approx0.74$.


```python
ph = np.array([0.9, 0.8, 0.3, 0.6, 0.1]); yv = np.array([1, 1, 0, 1, 0])
print("log loss", round(float(-(yv * np.log(ph) + (1 - yv) * np.log(1 - ph)).mean()), 4), "| Brier", round(float(((ph - yv) ** 2).mean()), 4), "| Brier of the constant model", round(float(((yv.mean() - yv) ** 2).mean()), 4))
```
<!--output-->
```text
log loss 0.2603 | Brier 0.062 | Brier of the constant model 0.24
```
### Solution 5.7

$\mathrm{ECE}=\dfrac14(0.03+0.05+0.10+0.10)=0.07$. Bins 1 and 3: the model is **optimistic** (it announces less churn than is observed: 0.05 for 0.08, 0.50 for 0.60); bins 2 and 4: **pessimistic** (0.20 for 0.15, 0.80 for 0.70). With 100 customers per bin, the observed rate fluctuates by $\sqrt{p(1-p)/100}$, that is, 0.022, 0.040, 0.050 and 0.040: the gaps of 0.03 and 0.05 (bins 1 and 2) are worth about 1.2 to 1.4 standard deviations and may be due to chance; the gaps of 0.10 (bins 3 and 4) are worth 2 to 2.5 standard deviations: they are more likely to be real.


```python
bins = np.array([[100, 0.05, 0.08], [100, 0.20, 0.15], [100, 0.50, 0.60], [100, 0.80, 0.70]])
print("ECE =", round(float(np.sum(bins[:, 0] * np.abs(bins[:, 1] - bins[:, 2])) / bins[:, 0].sum()), 4))
```
<!--output-->
```text
ECE = 0.07
```
### Solution 5.8

Let $\pi$ be the true prevalence and $\mathrm{LR}(x)$ the likelihood ratio $P(x\mid Y=1)/P(x\mid Y=0)$. The true *posterior* odds are $\frac{\pi}{1-\pi}\mathrm{LR}(x)$: if the logistic model is correct,
$$\operatorname{logit}P(Y=1\mid x)=\ln\frac{\pi}{1-\pi}+\ln\mathrm{LR}(x)=\beta_0+\beta^\top x.$$
With weights that give half of the total weight to each class, the weighted likelihood is that of a sample where the two classes are equally frequent: the apparent prevalence is $\pi'=\frac12$, and the *posterior* odds learned are $\frac{\pi'}{1-\pi'}\mathrm{LR}(x)=\mathrm{LR}(x)$. The learned logit is therefore
$$\ln\mathrm{LR}(x)=\beta_0+\beta^\top x-\ln\frac{\pi}{1-\pi}:$$
only the intercept is shifted, by $-\ln\frac{\pi}{1-\pi}$ (exactly in a very large sample, and up to estimation error in a finite one). In the simulation (true intercept $-2$, prevalence 0.164), the ordinary model estimates $-2.019$ and the weighted model $-0.389$: the shift is $1.631$, and $-\ln\frac{0.1638}{0.8362}=1.630$; the slopes are the same to within 0.001.


```python
rng = np.random.default_rng(0); n = 60000; xs = rng.normal(size=(n, 2)); b0 = -2.0
truth = 1 / (1 + np.exp(-(b0 + 1.0 * xs[:, 0] - 0.5 * xs[:, 1]))); yy_ = rng.binomial(1, truth)
m_n = LogisticRegression(C=1e6).fit(xs, yy_); m_b = LogisticRegression(C=1e6, class_weight="balanced").fit(xs, yy_)
pi_ = yy_.mean()
print("prevalence", round(pi_, 4), "| intercepts: ordinary", round(float(m_n.intercept_[0]), 3), "weighted", round(float(m_b.intercept_[0]), 3),
      "| gap", round(float(m_b.intercept_[0] - m_n.intercept_[0]), 3), "| -ln(pi/(1-pi)) =", round(float(-np.log(pi_ / (1 - pi_))), 3))
print("slopes: ordinary", np.round(m_n.coef_[0], 3), "weighted", np.round(m_b.coef_[0], 3))
```
<!--output-->
```text
prevalence 0.1638 | intercepts: ordinary -2.019 weighted -0.389 | gap 1.631 | -ln(pi/(1-pi)) = 1.63
slopes: ordinary [ 1.025 -0.516] weighted [ 1.024 -0.515]
```
### Solution 5.9

1. Orders (contributions of A, B, C): ABC: (10, 30, 5); ACB: (10, 35, 0); BAC: (20, 20, 5); BCA: (25, 20, 0); CAB: (10, 35, 0); CBA: (25, 20, 0). (Example, order CAB: $v(C)-v(\varnothing)=0$, then $v(AC)-v(C)=10$, then $v(ABC)-v(AC)=35$.) Means: $\varphi_A=100/6\approx16.67$, $\varphi_B=160/6\approx26.67$, $\varphi_C=10/6\approx1.67$.
2. The sum is $45=v(ABC)-v(\varnothing)$: efficiency holds.
3. C is not a null player because it brings 5 when it arrives after A and B (45 − 40), even though it brings nothing with A alone or with B alone: a **null player** is a player who **never** brings anything, whatever the coalition.


```python
v = {(): 0, ("A",): 10, ("B",): 20, ("C",): 0, ("A", "B"): 40, ("A", "C"): 10, ("B", "C"): 20, ("A", "B", "C"): 45}
val = lambda S: v[tuple(sorted(S))]
phi = {j: 0.0 for j in "ABC"}
for order in itertools.permutations("ABC"):
    taken = []
    for j in order:
        phi[j] += (val(taken + [j]) - val(taken)) / 6; taken.append(j)
print({k: round(x, 4) for k, x in phi.items()}, "| sum", round(sum(phi.values()), 4))
```
<!--output-->
```text
{'A': 16.6667, 'B': 26.6667, 'C': 1.6667} | sum 45.0
```
### Solution 5.10

With independent features, the value of a coalition is
$$v(S)=E\bigl[f(X)\mid X_S=x_S\bigr]=\beta_0+\sum_{j\in S}\beta_jx_j+\sum_{j\notin S}\beta_jE[X_j]$$
(the model is linear, so the expected value splits up). The marginal contribution of $j$ to a coalition $S$ that does not contain it is $v(S\cup\{j\})-v(S)=\beta_j\bigl(x_j-E[X_j]\bigr)$, **whatever $S$**. The weighted mean of equal quantities is that common quantity: $\varphi_j=\beta_j(x_j-E[X_j])$. Numerically, with $\beta=(2,-1,0.5)$ and $x=(3,0,2)$, exact enumeration and the formula give the same three values (4.0128, 0.9944 and 0.5620 on this background of 500 draws), whose sum is $f(x)-E[f(X)]$.


```python
rng = np.random.default_rng(1); beta_ = np.array([2.0, -1.0, 0.5]); background = rng.normal(1.0, 1.0, size=(500, 3)); x0 = np.array([3.0, 0.0, 2.0])
def v(S):
    Z = background.copy(); Z[:, list(S)] = x0[list(S)]; return float((Z @ beta_).mean())
phi = [sum(math.factorial(len(S)) * math.factorial(2 - len(S)) / 6 * (v(S + (j,)) - v(S)) for r in range(3) for S in itertools.combinations([k for k in range(3) if k != j], r)) for j in range(3)]
print("exact Shapley:", np.round(phi, 4), "| beta_j (x_j - mean_j):", np.round(beta_ * (x0 - background.mean(axis=0)), 4))
```
<!--output-->
```text
exact Shapley: [4.0128 0.9944 0.562 ] | beta_j (x_j - mean_j): [4.0128 0.9944 0.562 ]
```
### Solution 5.11

| | Group A | Group B |
|---|---:|---:|
| Default rate | 0.300 | 0.200 |
| Alert rate | 0.300 | 0.133 |
| Recall | 0.667 | 0.500 |
| False alarms | 0.143 | 0.042 |
| Precision | 0.667 | 0.750 |

The gaps are 0.167 for the alert rate (demographic parity), 0.167 for the recall (equal opportunity), 0.101 for the false alarms and 0.083 for the precision: **none of the criteria is satisfied**. We can check the identity of exercise 5.12: for A, $\frac{0.3}{0.7}\cdot\frac{1/3}{2/3}\cdot0.667=0.143$.


```python
groups = {"A": dict(TP=40, FP=20, FN=20, TN=120), "B": dict(TP=30, FP=10, FN=30, TN=230)}
for g, d in groups.items():
    n = sum(d.values()); pos = d["TP"] + d["FN"]
    print(g, "| n", n, "| default", round(pos / n, 3), "| alert", round((d["TP"] + d["FP"]) / n, 3), "| recall", round(d["TP"] / pos, 3),
          "| false alarms", round(d["FP"] / (d["FP"] + d["TN"]), 3), "| precision", round(d["TP"] / (d["TP"] + d["FP"]), 3))
```
<!--output-->
```text
A | n 200 | default 0.3 | alert 0.3 | recall 0.667 | false alarms 0.143 | precision 0.667
B | n 300 | default 0.2 | alert 0.133 | recall 0.5 | false alarms 0.042 | precision 0.75
```
### Solution 5.12

The counts of a group of size $n$ are $TP=(1-\mathrm{FNR})\,p\,n$ and $FP=\mathrm{FPR}\,(1-p)\,n$. The precision is $\mathrm{PPV}=\dfrac{TP}{TP+FP}$, that is, $FP=TP\cdot\dfrac{1-\mathrm{PPV}}{\mathrm{PPV}}$. Substituting:
$$\mathrm{FPR}\,(1-p)\,n=(1-\mathrm{FNR})\,p\,n\cdot\dfrac{1-\mathrm{PPV}}{\mathrm{PPV}},$$
hence the identity. Application: the factor $\dfrac{1-\mathrm{PPV}}{\mathrm{PPV}}(1-\mathrm{FNR})=\dfrac{0.4}{0.6}\times0.5=\dfrac13$ is the same for both groups; what remains is $\mathrm{FPR}=\dfrac{p}{1-p}\cdot\dfrac13$: 0.143 for $p=0.30$ and 0.037 for $p=0.10$. **Two groups with different prevalences cannot have the same precision, the same recall and the same false alarm rate all at once**, except for a perfect classifier.


```python
for name, prev in [("A", 0.30), ("B", 0.10)]:
    fpr = prev / (1 - prev) * (1 - 0.6) / 0.6 * 0.5
    print(f"group {name}: prevalence {prev} -> implied false alarm rate {fpr:.4f}")
```
<!--output-->
```text
group A: prevalence 0.3 -> implied false alarm rate 0.1429
group B: prevalence 0.1 -> implied false alarm rate 0.0370
```
### Solution 5.13

1. $\alpha=0.10$: $k=\lceil20\times0.9\rceil=18$: $\hat q$ is the 18th smallest score, **0.74**. $\alpha=0.20$: $k=\lceil20\times0.8\rceil=16$: $\hat q=0.58$.
2. For $\hat p_{\text{churn}}=0.30$: the score of the class "churn" is $1-0.30=0.70$ and that of "stay" is $0.30$. With $\hat q=0.74$, both are $\le\hat q$: the set is {stay, churn}. With $\hat q=0.58$, only "stay" (0.30) remains: the set is {stay}. A more demanding confidence level (90% instead of 80%) makes the sets larger.
3. With $n=8$ and $\alpha=0.10$: $k=\lceil9\times0.9\rceil=9>8$, so $\hat q=+\infty$ and the set contains **all the classes**: with too little calibration data, the 90% guarantee can be kept only by saying nothing. We need $n\ge\frac{1}{\alpha}-1=9$ for $\hat q$ to be finite (here $n=9$ gives the largest of the first nine scores, 0.25).


```python
scores = np.array([0.02, 0.05, 0.07, 0.09, 0.12, 0.15, 0.18, 0.21, 0.25, 0.29, 0.33, 0.38, 0.41, 0.46, 0.52, 0.58, 0.66, 0.74, 0.91])
for n_, a in [(19, 0.10), (19, 0.20), (9, 0.10), (8, 0.10)]:
    k = math.ceil((n_ + 1) * (1 - a)); print(f"n = {n_:2d}, alpha = {a}: k = {k}", "-> q =", np.sort(scores[:n_])[k - 1] if k <= n_ else "infinite (set = all the classes)")
```
<!--output-->
```text
n = 19, alpha = 0.1: k = 18 -> q = 0.74
n = 19, alpha = 0.2: k = 16 -> q = 0.58
n =  9, alpha = 0.1: k = 9 -> q = 0.25
n =  8, alpha = 0.1: k = 9 -> q = infinite (set = all the classes)
```
### Solution 5.14

If the scores are continuous, the coverage of a new score, conditionally on the calibration set, is $F(\hat q)$, where $F$ is the cumulative distribution function of the scores and $\hat q=S_{(k)}$ is the $k$-th smallest of the $n$ calibration scores. Now $F(S_{(k)})$ is the $k$-th smallest of $n$ uniform variables (by the probability integral transform), which follows a Beta$(k,\,n+1-k)$ distribution. Its mean is $\dfrac{k}{n+1}$ and its variance $\dfrac{k(n+1-k)}{(n+1)^2(n+2)}$. With $n=99$ and $\alpha=0.10$: $k=\lceil100\times0.9\rceil=90$, so the mean is $0.9$ and the standard deviation $\sqrt{\dfrac{90\times10}{100^2\times101}}\approx0.0299$. The simulation (20,000 uniform calibration sets) does give 0.9000 and 0.0299.


```python
rng = np.random.default_rng(0); n, alpha_ = 99, 0.10; k = math.ceil((n + 1) * (1 - alpha_)); cov = []
for _ in range(20000):
    cal = np.sort(rng.random(n)); cov.append(cal[k - 1])               # for U(0,1) scores, the coverage of a calibration set is the k-th smallest score
print("k =", k, "| mean coverage", round(np.mean(cov), 4), "standard deviation", round(np.std(cov), 4), "| Beta(k, n+1-k):", round(k / (n + 1), 4), round(math.sqrt(k * (n + 1 - k) / ((n + 1) ** 2 * (n + 2))), 4))
```
<!--output-->
```text
k = 90 | mean coverage 0.9 standard deviation 0.0299 | Beta(k, n+1-k): 0.9 0.0299
```


> ✅ **What you have practiced.** Computing all the metrics by hand and seeing how they are linked (confusion matrix, AUC, precision-recall, costs, log loss, Brier); calibration, from measuring it to repairing it; interpretability (permutation, SHAP, LIME, exact Shapley values); a fairness audit on a real dataset, with its mathematical and statistical limits; conformal prediction, with its proof and its check by simulation.


---

# Chapter 6: ➕ Anomaly and Fraud Detection — exercises and applications

> 🧭 This workbook chapter goes with chapter 6 of the book (a supplementary chapter). The **applications** go through, step by step and with the full code, what the book only summarizes: measuring a detector under extreme imbalance, distance and density scores, an isolation forest written by hand, the autoencoder and PCA, and sorting the alerts. The **exercises** are solved at the end of the chapter. Data: `data/transactions.csv` (60,000 orders, 0.8% fraud, two types). The chapter is **self-contained**: it reloads its data and redoes the training/test split of the book; but its applications build on one another (a function defined in one application is used in the following ones), so they must be run in order.

## Setup

A first cell loads the libraries and builds the ten features of the book (with the hour encoded on a circle, because 11 p.m. is next to midnight); the next one makes the training/test split (seed 0, stratified on fraud), standardizes, and prepares a reference sample of 10,000 orders for the neighborhood methods.

```python
import sys, warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import average_precision_score, roc_auc_score
sys.path.insert(0, "build"); import style; style.setup()       # figure style of the volume
warnings.filterwarnings("ignore")

t = pd.read_csv("data/transactions.csv")
X = pd.DataFrame({
    "log_amount": np.log(t["amount"]),
    "sin_hour": np.sin(2 * np.pi * t["hour"] / 24), "cos_hour": np.cos(2 * np.pi * t["hour"] / 24),
    "log_distance": np.log1p(t["billing_shipping_distance_km"]), "orders_24h": t["orders_24h"],
    "log_account_age": np.log1p(t["account_age_days"]), "foreign_ip": t["foreign_ip"],
    "unknown_device": 1 - t["known_device"], "log_hours_since": np.log1p(t["hours_since_last_order"]), "items": t["items"]})
print(X.shape, "| frauds:", int(t["fraud"].sum()), "or", round(100 * t["fraud"].mean(), 2), "%")
```
<!--output-->
```text
(60000, 10) | frauds: 486 or 0.81 %
```

```python
(X_train, X_test, y_train, y_test, type_train, type_test, amount_train, amount_test) = train_test_split(
    X, t["fraud"].values, t["fraud_type"].values, t["amount"].values, test_size=0.3, random_state=0, stratify=t["fraud"].values)
scaler = StandardScaler().fit(X_train)
Z_train, Z_test = scaler.transform(X_train), scaler.transform(X_test)
reference = np.random.default_rng(0).choice(len(Z_train), 10000, replace=False)
valid = np.setdiff1d(np.arange(len(Z_train)), reference)           # 32,000 labeled orders, to tune the methods
Z_val, y_val = Z_train[valid], y_train[valid]
budget = int(np.ceil(0.01 * len(y_test)))                          # 180 alerts: 1% of the test set
R = {}
def evaluate(name, score):
    """AUC, AP, precision at the budget, and share of the frauds of each type found among the `budget` alerts."""
    alerts = np.argsort(-score)[:budget]
    R[name] = dict(AUC=roc_auc_score(y_test, score), AP=average_precision_score(y_test, score), precision=y_test[alerts].mean(),
                   recall1=np.isin(np.where(type_test == 1)[0], alerts).mean(), recall2=np.isin(np.where(type_test == 2)[0], alerts).mean())
    return {k: round(float(v), 3) for k, v in R[name].items()}
print("training:", len(y_train), "| validation:", len(y_val), "| test:", len(y_test), "including", int(y_test.sum()), "frauds | budget:", budget)
```
<!--output-->
```text
training: 42000 | validation: 32000 | test: 18000 including 146 frauds | budget: 180
```

## Applications

### Application 6.1 — Measuring a detector under extreme imbalance (section 6.1)

**Context.** The owner has a supervised model and wants to know what it is really worth, and how many alerts it is reasonable to handle each day. **Goal.** Compute by hand the confusion matrix, precision, recall, and the AP, then find the number of alerts that minimizes the cost depending on the price of a check.

**Step 1: a supervised reference model.** A gradient boosting model with class weighting (chapter 2, section 2.4; chapter 4, section 4.3), trained on the training set:

```python
from sklearn.ensemble import HistGradientBoostingClassifier

model = HistGradientBoostingClassifier(class_weight="balanced", max_iter=150, random_state=0).fit(X_train, y_train)
score_gbm = model.predict_proba(X_test)[:, 1]
print(evaluate("Gradient boosting (supervised)", score_gbm))
```
<!--output-->
```text
{'AUC': 0.971, 'AP': 0.646, 'precision': 0.55, 'recall1': 0.716, 'recall2': 0.631}
```

**Step 2: the confusion matrix at several budgets.** For a number $n$ of alerts (the $n$ most suspicious orders), we count the true alerts ($TP$), the false alarms ($FP$), the missed frauds ($FN$), and the normal orders let through ($TN$).

```python
def measures(score, n_alerts):
    alerts = np.argsort(-score)[:n_alerts]
    tp = int(y_test[alerts].sum()); fp = n_alerts - tp; fn = int(y_test.sum()) - tp; tn = len(y_test) - n_alerts - fn
    return dict(alerts=n_alerts, TP=tp, FP=fp, FN=fn, TN=tn, accuracy=(tp + tn) / len(y_test), precision=tp / n_alerts, recall=tp / y_test.sum())

print(pd.DataFrame([measures(score_gbm, n) for n in (50, 100, 180, 300, 500)]).round(3).to_string(index=False))
```
<!--output-->
```text
 alerts  TP  FP  FN    TN  accuracy  precision  recall
     50  47   3  99 17851     0.994       0.94   0.322
    100  71  29  75 17825     0.994       0.71   0.486
    180  99  81  47 17773     0.993       0.55   0.678
    300 108 192  38 17662     0.987       0.36   0.740
    500 120 380  26 17474     0.977       0.24   0.822
```

**Reading the results.** When the budget goes from 50 to 500 alerts, precision collapses (from 94% to 24%) and recall improves (from 32% to 82%), while accuracy hardly moves (from 99.4% to 97.7%): it tells us nothing useful. No measure in the table says on its own how many alerts to handle: for that we need the costs (step 4).

**Step 3: the average precision, recomputed by hand.** If we go through the orders from the most suspicious to the least suspicious, the average precision is the mean of the precisions measured at the ranks where a fraud is found:

```python
order = np.argsort(-score_gbm)
is_fraud = y_test[order] == 1
precision_at_rank = np.cumsum(y_test[order]) / np.arange(1, len(order) + 1)    # precision after n alerts
ap_by_hand = precision_at_rank[is_fraud].mean()                                # mean over the ranks of the frauds
print("AP by hand:", round(float(ap_by_hand), 4), "| scikit-learn:", round(float(average_precision_score(y_test, score_gbm)), 4))
```
<!--output-->
```text
AP by hand: 0.6463 | scikit-learn: 0.6463
```

**Step 4: the optimal number of alerts depends on the cost of a check.** We assume that a missed fraud costs the amount of the order and that a check costs `review` dollars.

```python
def cost_curve(score, review):
    order = np.argsort(-score)
    missed = (y_test * amount_test).sum() - np.cumsum(y_test[order] * amount_test[order])
    return missed + review * np.arange(1, len(order) + 1)

cost_without = (y_test * amount_test).sum()
print(f"cost with no alert at all: ${cost_without:,.0f}")
for review in (1, 4, 10, 25):
    c = cost_curve(score_gbm, review); n_opt = int(c.argmin() + 1)
    print(f"check at ${review:<2d}: optimum at {n_opt:4d} alerts, cost ${c[n_opt - 1]:,.0f}, saving {100 * (1 - c[n_opt - 1] / cost_without):.0f}%")
```
<!--output-->
```text
cost with no alert at all: $14,404
check at $1 : optimum at 1569 alerts, cost $2,853, saving 80%
check at $4 : optimum at  461 alerts, cost $4,453, saving 69%
check at $10: optimum at  175 alerts, cost $6,260, saving 57%
check at $25: optimum at  175 alerts, cost $8,885, saving 38%
```

**Reading the results.** The more expensive the check, the fewer alerts we need, and the smaller the saving compared with having no detector: the optimum goes from 1,569 alerts (check at \$1) to 461 (at \$4), then to 175 alerts for a check at \$10 **and** at \$25 (the same number: beyond the 175th alert, frauds become too rare in the list for the decision to depend on the exact value of the cost within this range). The underlying rule is simple: **an additional alert is worth it as long as (probability that the order is a fraud) × (average amount of a fraud) is greater than the cost of a check** (exercise 6.4).

### Application 6.2 — z-score, Mahalanobis, and masking (sections 6.2.1 and 6.2.2)

**Goal.** Redo the book's calculations on the amounts of one account, compare three ways of combining the z-scores, check the Mahalanobis distance, and measure the effect of **masking** as the contamination increases.

**Step 1: a z-score masked by its own outlier.**

```python
x = np.array([12, 15, 14, 13, 16, 15, 480.])
mad = np.median(np.abs(x - np.median(x)))
print("classical z of 480:", round(float((480 - x.mean()) / x.std(ddof=1)), 2), "| robust z:", round(float((480 - np.median(x)) / (1.4826 * mad)), 1))
print("constant 1.4826: MAD of a standard normal distribution (simulation) =", round(float(np.median(np.abs(np.random.default_rng(0).normal(size=1_000_000)))), 4), "; 1/1.4826 =", round(1 / 1.4826, 4))
```
<!--output-->
```text
classical z of 480: 2.27 | robust z: 313.6
constant 1.4826: MAD of a standard normal distribution (simulation) = 0.6757 ; 1/1.4826 = 0.6745
```

**Step 2: three variants of the z-score on the six continuous variables.** Add up the absolute values of the z-scores; for the robust version, treat the zero MAD in two ways (variable ignored, or fallback to the mean absolute deviation multiplied by 1.2533).

```python
cont = ["log_amount", "log_distance", "orders_24h", "log_account_age", "log_hours_since", "items"]
mu, sd = X_train[cont].mean(), X_train[cont].std()
med = X_train[cont].median(); deviations = (X_train[cont] - med).abs(); mad = deviations.median()
fallback = pd.Series(np.where(mad > 0, 1.4826 * mad, 1.2533 * deviations.mean()), index=cont)
print("variables with zero MAD:", [c for c in cont if mad[c] == 0])
print("classical         ", evaluate("Classical z", ((X_test[cont] - mu) / sd).abs().sum(axis=1).values))
print("robust (MAD)      ", evaluate("Robust z (MAD only)", ((X_test[cont] - med) / (1.4826 * mad).replace(0, np.nan)).abs().fillna(0).sum(axis=1).values))
print("robust (fallback) ", evaluate("Robust z (fallback)", ((X_test[cont] - med) / fallback).abs().sum(axis=1).values))
```
<!--output-->
```text
variables with zero MAD: ['orders_24h']
classical          {'AUC': 0.939, 'AP': 0.433, 'precision': 0.378, 'recall1': 0.457, 'recall2': 0.477}
robust (MAD)       {'AUC': 0.89, 'AP': 0.296, 'precision': 0.317, 'recall1': 0.568, 'recall2': 0.169}
robust (fallback)  {'AUC': 0.93, 'AP': 0.331, 'precision': 0.317, 'recall1': 0.222, 'recall2': 0.6}
```

**Reading the results.** The three variants do not find the same frauds: look at the two values `recall1` and `recall2`. The variant that ignores the variable with zero MAD (the number of orders in the last 24 hours) misses most of the account takeovers (type 2), whose signature is precisely a burst of orders.

**Step 3: the Mahalanobis distance, computed twice.** By hand with the inverse of the covariance matrix, then with `scikit-learn`. The two calculations differ only in the convention for the covariance (`np.cov` divides by $n-1$, `EmpiricalCovariance` by $n$), that is, by a factor $n/(n-1)$ very close to 1:

```python
from sklearn.covariance import EmpiricalCovariance

precision_train = np.linalg.inv(np.cov(Z_train.T))
d2_by_hand = np.einsum("ij,jk,ik->i", Z_test, precision_train, Z_test)
d2_sk = EmpiricalCovariance().fit(Z_train).mahalanobis(Z_test)
print("largest gap between the two calculations:", float(np.abs(d2_by_hand - d2_sk).max()))
print(evaluate("Mahalanobis", d2_by_hand))
```
<!--output-->
```text
largest gap between the two calculations: 0.0038964685454629944
{'AUC': 0.946, 'AP': 0.382, 'precision': 0.311, 'recall1': 0.198, 'recall2': 0.615}
```

**Step 4: masking as a function of the contamination.** We simulate a normal group of 1,000 correlated points ($\rho=0.8$), to which we add contaminating points clustered far from the center, in an increasing proportion. We count the share of contaminating points detected (above the 97.5% quantile of the $\chi^2$ with 2 degrees of freedom) by the classical distance and by the robust distance (MCD).

```python
from scipy.stats import chi2
from sklearn.covariance import MinCovDet

rng = np.random.default_rng(5); rows = []
normals = rng.multivariate_normal([0, 0], [[1, 0.8], [0.8, 1]], 1000)
for rate in (0.02, 0.05, 0.10, 0.20, 0.30):
    n_c = int(1000 * rate / (1 - rate))
    contam = rng.multivariate_normal([4.5, -2.5], 0.25 * np.eye(2), n_c)
    data = np.vstack([normals, contam]); threshold = chi2.ppf(0.975, 2)
    d_c = np.einsum("ij,jk,ik->i", data - data.mean(0), np.linalg.inv(np.cov(data.T)), data - data.mean(0))
    d_r = MinCovDet(random_state=0, support_fraction=0.7).fit(data).mahalanobis(data)
    rows.append(dict(contamination=rate, contaminating_points=n_c, detected_classical=round(float((d_c[1000:] > threshold).mean()), 2), detected_robust=round(float((d_r[1000:] > threshold).mean()), 2)))
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
 contamination  contaminating_points  detected_classical  detected_robust
          0.02                    20                1.00              1.0
          0.05                    52                1.00              1.0
          0.10                   111                0.75              1.0
          0.20                   250                0.00              1.0
          0.30                   428                0.00              1.0
```

**Reading the results.** Up to 5% contamination, the classical distance detects all the contaminating points; at 10%, it detects only 75% of them; at 20% and 30%, **none**: the contaminating group stretches the estimated covariance so much that it masks itself. The robust estimator (MCD, which works on 70% of the points) detects them all, even at 30%. In theory, it cannot tolerate more contamination than the share of points it excludes (here 30%): beyond that, its "clean" subset would itself contain contaminating points.

### Application 6.3 — Nearest neighbors and LOF (sections 6.2.3 and 6.2.4)

**Goal.** Choose the number of neighbors on the validation set, measure the effect of standardization and of the size of the reference sample, write the LOF "by hand" and check it, then tune the LOF.

**Step 1: choose $k$ on the validation set, with and without standardization.** For each $k$, the average precision on the validation set (used to choose) and on the test set (used to judge):

```python
from sklearn.neighbors import NearestNeighbors

def grid_knn(Z_ref, Z_v, Z_t, ks=(1, 5, 10, 30, 100)):
    nn = NearestNeighbors(n_neighbors=max(ks)).fit(Z_ref)
    dv, dt = nn.kneighbors(Z_v)[0], nn.kneighbors(Z_t)[0]
    return pd.DataFrame({"k": ks, "validation AP": [average_precision_score(y_val, dv[:, :k].mean(axis=1)) for k in ks],
                         "test AP": [average_precision_score(y_test, dt[:, :k].mean(axis=1)) for k in ks]}).round(3)

standard = grid_knn(Z_train[reference], Z_val, Z_test)
raw = grid_knn(X_train.values[reference], X_train.values[valid], X_test.values)
k_knn = int(standard.loc[standard["validation AP"].idxmax(), "k"])
print("standardized features\n", standard.to_string(index=False), "\nraw features\n", raw.to_string(index=False), "\nk chosen:", k_knn)
```
<!--output-->
```text
standardized features
   k  validation AP  test AP
  1          0.261    0.303
  5          0.350    0.411
 10          0.382    0.444
 30          0.400    0.460
100          0.399    0.448 
raw features
   k  validation AP  test AP
  1          0.279    0.402
  5          0.355    0.486
 10          0.386    0.503
 30          0.426    0.511
100          0.446    0.508 
k chosen: 30
```

**Reading the results.** The validation set selects $k=30$ (AP of 0.400; $k=100$ gives 0.399) and the test set ranks the settings in the same order. Another result: on the **raw features**, the neighbors do better for every $k$ (0.511 for $k=30$, against 0.460 with standardization). One hypothesis explains this gap: standardization multiplies the two binary features (foreign IP, unknown device), with standard deviations 0.20 and 0.30, by 5 and 3.3, whereas the other features, with standard deviations between 0.56 and 1.22, change much less. Let us check it by standardizing **only** the continuous features:

```python
binary = [list(X.columns).index(c) for c in ("foreign_ip", "unknown_device")]
Z_mixed_train, Z_mixed_test = Z_train.copy(), Z_test.copy()
Z_mixed_train[:, binary] = X_train.values[:, binary]; Z_mixed_test[:, binary] = X_test.values[:, binary]    # binary features left as 0/1
d = NearestNeighbors(n_neighbors=k_knn).fit(Z_mixed_train[reference]).kneighbors(Z_mixed_test)[0].mean(axis=1)
print("test AP, continuous features standardized and binary ones as 0/1:", round(float(average_precision_score(y_test, d)), 3))
```
<!--output-->
```text
test AP, continuous features standardized and binary ones as 0/1: 0.513
```

The result (see the output) is of the same order as that of the raw features: the hypothesis is confirmed. The moral: **mechanically standardizing every column is not always neutral**, especially with rare binary features.

**Step 2: the size of the reference sample.** Comparing each order with a larger sample takes more time; what do we gain?

```python
rng_r = np.random.default_rng(1)
for size in (500, 2000, 5000, 10000, 20000):
    idx = rng_r.choice(len(Z_train), size, replace=False)
    d = NearestNeighbors(n_neighbors=k_knn).fit(Z_train[idx]).kneighbors(Z_test)[0].mean(axis=1)
    print(f"reference of {size:6,d} orders: test AP = {average_precision_score(y_test, d):.3f}")
```
<!--output-->
```text
reference of    500 orders: test AP = 0.370
reference of  2,000 orders: test AP = 0.458
reference of  5,000 orders: test AP = 0.465
reference of 10,000 orders: test AP = 0.468
reference of 20,000 orders: test AP = 0.476
```

**Step 3: the LOF written by hand.** A function that computes the LOF for points of any dimension, with the definitions of section 6.2.4 ($k$-distance, reachability distance, local density), checked against `scikit-learn` on 60 random points.

```python
from sklearn.neighbors import LocalOutlierFactor

def lof_by_hand(P, k):
    D = np.sqrt(((P[:, None, :] - P[None, :, :]) ** 2).sum(axis=2))
    order = np.argsort(D, axis=1)
    neighbors = order[:, 1:k + 1]                                 # the k nearest neighbors (without the point itself)
    kdist = D[np.arange(len(P)), order[:, k]]                     # k-distance of each point
    reach = np.maximum(kdist[neighbors], np.take_along_axis(D, neighbors, axis=1))   # reachability distance to each neighbor
    lrd = 1 / reach.mean(axis=1)                                  # local reachability density
    return lrd[neighbors].mean(axis=1) / lrd

P = np.random.default_rng(2).normal(size=(60, 2))
gap = np.abs(lof_by_hand(P, 5) + LocalOutlierFactor(n_neighbors=5).fit(P).negative_outlier_factor_).max()
print("largest gap with scikit-learn:", float(gap))
```
<!--output-->
```text
largest gap with scikit-learn: 3.012434746096915e-10
```

**Step 4: the LOF on the transactions, tuned on the validation set.**

```python
rows = []
for k in (10, 30, 100, 300):
    lof = LocalOutlierFactor(n_neighbors=k, novelty=True).fit(Z_train[reference])
    rows.append(dict(k=k, AP_validation=average_precision_score(y_val, -lof.score_samples(Z_val)), score_test=-lof.score_samples(Z_test)))
k_lof = max(rows, key=lambda r: r["AP_validation"])["k"]
for r in rows:
    print(f"k = {r['k']:3d}: validation AP {r['AP_validation']:.3f} |", evaluate(f"LOF k={r['k']}", r["score_test"]))
print("k chosen on the validation set:", k_lof)
```
<!--output-->
```text
k =  10: validation AP 0.114 | {'AUC': 0.886, 'AP': 0.113, 'precision': 0.183, 'recall1': 0.309, 'recall2': 0.123}
k =  30: validation AP 0.243 | {'AUC': 0.945, 'AP': 0.306, 'precision': 0.322, 'recall1': 0.432, 'recall2': 0.354}
k = 100: validation AP 0.408 | {'AUC': 0.956, 'AP': 0.471, 'precision': 0.444, 'recall1': 0.58, 'recall2': 0.508}
k = 300: validation AP 0.433 | {'AUC': 0.944, 'AP': 0.492, 'precision': 0.411, 'recall1': 0.519, 'recall2': 0.492}
k chosen on the validation set: 300
```

**Reading the results.** The LOF is **extremely sensitive** to $k$: on the validation set, the average precision goes from 0.114 ($k=10$) to 0.243 ($k=30$), 0.408 ($k=100$), then 0.433 ($k=300$); the test set ranks the settings in the same order (0.113, 0.306, 0.471, 0.492). At $k=300$, the LOF finds 52% of the type 1 frauds and 49% of those of type 2, and its AP beats that of the plain neighbors (0.460). The best $k$ is at the edge of the grid: try $k=500$ or $1{,}000$ (left to the reader) and see whether the curve levels off.

### Application 6.4 — An isolation forest written by hand (section 6.3)

**Goal.** Build isolation trees with a few lines of `numpy`, assemble them into a forest, compute the score $s=2^{-E[h]/c(n)}$, and compare with `scikit-learn`.

**Step 1: an isolation tree.** At each node, we draw a variable at random, then a uniform cut between its minimum and its maximum, until the points are isolated or the maximum height is reached. A node is a quadruple (variable, cut, left child, right child); a leaf is the number of points it contains.

```python
def c_of_n(n):
    return 0.0 if n <= 1 else (1.0 if n == 2 else 2 * (np.log(n - 1) + 0.5772156649) - 2 * (n - 1) / n)

def tree(P, max_height, rng, h=0):
    if h >= max_height or len(P) <= 1:
        return len(P)                                             # leaf: number of points left
    j = rng.integers(P.shape[1]); low, high = P[:, j].min(), P[:, j].max()
    if low == high:
        return len(P)
    cut = rng.uniform(low, high); left = P[:, j] < cut
    return (j, cut, tree(P[left], max_height, rng, h + 1), tree(P[~left], max_height, rng, h + 1))
```

**Step 2: the isolation depth of each point.** For a leaf that still contains $m>1$ points (maximum height reached), we add $c(m)$, the average length expected to finish isolating them.

```python
def depths(node, P, h=0):
    if not isinstance(node, tuple):
        return np.full(len(P), h + c_of_n(node))
    j, cut, l, r = node
    mask = P[:, j] < cut; out = np.empty(len(P))
    out[mask] = depths(l, P[mask], h + 1); out[~mask] = depths(r, P[~mask], h + 1)
    return out

# small test: the 8 values of the book (section 6.3.1)
v = np.array([[2], [3], [3.5], [4], [4.5], [5], [5.5], [30.]]); rng = np.random.default_rng(0)
avg = np.mean([depths(tree(v, 8, rng), v) for _ in range(3000)], axis=0)
print("average cuts:", dict(zip([2, 3, 3.5, 4, 4.5, 5, 5.5, 30], avg.round(2))))
```
<!--output-->
```text
average cuts: {2: np.float64(3.0), 3: np.float64(4.21), 3.5: np.float64(4.68), 4: np.float64(4.77), 4.5: np.float64(4.66), 5: np.float64(4.35), 5.5: np.float64(3.54), 30: np.float64(1.13)}
```

**Step 3: the forest, the score, and the comparison with `scikit-learn`.** 100 trees of 256 points, maximum height $\lceil\log_2 256\rceil=8$.

```python
from scipy.stats import spearmanr
from sklearn.ensemble import IsolationForest

rng = np.random.default_rng(0); psi = 256
forest = [tree(Z_train[rng.choice(len(Z_train), psi, replace=False)], 8, rng) for _ in range(100)]
expected_h = np.mean([depths(a, Z_test) for a in forest], axis=0)
score_by_hand = 2 ** (-expected_h / c_of_n(psi))
score_sk = -IsolationForest(n_estimators=100, max_samples=psi, random_state=0).fit(Z_train).score_samples(Z_test)
print("my forest   :", evaluate("Isolation forest (by hand)", score_by_hand))
print("scikit-learn:", evaluate("Isolation forest (sklearn)", score_sk))
print("rank correlation between the two scores:", round(float(spearmanr(score_by_hand, score_sk)[0]), 3), "| average score of a normal order:", round(float(score_by_hand[y_test == 0].mean()), 3))
```
<!--output-->
```text
my forest   : {'AUC': 0.935, 'AP': 0.325, 'precision': 0.306, 'recall1': 0.111, 'recall2': 0.708}
scikit-learn: {'AUC': 0.924, 'AP': 0.293, 'precision': 0.278, 'recall1': 0.099, 'recall2': 0.646}
rank correlation between the two scores: 0.968 | average score of a normal order: 0.462
```

**Reading the results.** Our forest of 100 trees reaches an average precision of 0.325 and that of `scikit-learn`, also with 100 trees, 0.293: the ranks of the scores are highly correlated (0.968) but not identical, because the two forests draw different variables and cuts. The gap of 0.03 is of the order of the **random noise** of a forest of 100 trees: two forests built in the same way with different seeds do not give exactly the same detector. Both find mostly type 2 (71% and 65%) and little of type 1 (11% and 10%). The average score of a normal order is 0.462, close to the 0.5 that the theory predicts for an average point.

**Step 4: which threshold are we talking about?** By computing the score on the training set (without labels), we get the distribution of the "normal" scores; setting a contamination $c$ means taking the $1-c$ quantile of this distribution as the threshold.

```python
expected_train = np.mean([depths(a, Z_train[:10000]) for a in forest], axis=0)
score_train = 2 ** (-expected_train / c_of_n(psi))
for c in (0.005, 0.0081, 0.02, 0.05):
    threshold = np.quantile(score_train, 1 - c); flag = score_by_hand >= threshold
    print(f"contamination {c:6.4f}: threshold {threshold:.3f}, {flag.sum():5d} alerts, precision {y_test[flag].mean():.3f}, recall {y_test[flag].sum() / y_test.sum():.3f}")
```
<!--output-->
```text
contamination 0.0050: threshold 0.609,   109 alerts, precision 0.413, recall 0.308
contamination 0.0081: threshold 0.598,   158 alerts, precision 0.335, recall 0.363
contamination 0.0200: threshold 0.572,   367 alerts, precision 0.188, recall 0.473
contamination 0.0500: threshold 0.546,   910 alerts, precision 0.103, recall 0.644
```

**Reading the results.** The number of alerts follows the chosen contamination (158 alerts for 0.0081, 367 for 0.02, and 910 for 0.05, out of 18,000 orders). The more alerts we raise, the more recall increases (from 31% to 64%) and the more precision collapses (from 41% to 10%): setting the contamination means choosing a point on this curve, and therefore an alert budget.

### Application 6.5 — Autoencoder and PCA (section 6.4)

**Goal.** Check numerically that a linear autoencoder behaves like a PCA, examine the convergence of a network, test the hypothesis that the instability comes from training that is too short, and reproduce the book's **procedure for choosing on a validation set**.

**Step 1: a linear autoencoder is a one-component PCA.** An `MLPRegressor` with one hidden layer of a single neuron and an identity activation, trained to reconstruct its inputs, computes a linear projection onto a line. Its reconstruction error should therefore look like that of the one-component PCA:

```python
from sklearn.decomposition import PCA
from sklearn.neural_network import MLPRegressor

pca1 = PCA(n_components=1).fit(Z_train)
err_pca = ((Z_test - pca1.inverse_transform(pca1.transform(Z_test))) ** 2).sum(axis=1)
ae_lin = MLPRegressor(hidden_layer_sizes=(1,), activation="identity", max_iter=500, random_state=0).fit(Z_train[reference], Z_train[reference])
err_ae = ((ae_lin.predict(Z_test) - Z_test) ** 2).sum(axis=1)
print("correlation between the two reconstruction errors:", round(float(np.corrcoef(err_pca, err_ae)[0, 1]), 3))
print("PCA (1 component)     :", evaluate("PCA 1 component", err_pca))
print("linear autoencoder    :", evaluate("Linear AE (1 neuron)", err_ae))
```
<!--output-->
```text
correlation between the two reconstruction errors: 1.0
PCA (1 component)     : {'AUC': 0.946, 'AP': 0.391, 'precision': 0.311, 'recall1': 0.198, 'recall2': 0.615}
linear autoencoder    : {'AUC': 0.945, 'AP': 0.386, 'precision': 0.322, 'recall1': 0.198, 'recall2': 0.646}
```

**Reading the results.** The two reconstruction errors have a correlation above 0.999 and give the same average precision (0.39): the linear autoencoder trained by gradient descent recovers PCA, as the Eckart-Young theorem predicts (exercise 6.10).

**Step 2: convergence.** The book trains the networks for only 100 iterations; have they converged? The loss curve and the number of iterations performed give the answer:

```python
ae = MLPRegressor(hidden_layer_sizes=(6, 3, 6), activation="tanh", max_iter=100, random_state=0).fit(Z_train[reference], Z_train[reference])
fig, ax = plt.subplots(figsize=(6.5, 3.4))
ax.plot(ae.loss_curve_, color=style.BLUE); ax.set_yscale("log")
ax.set_xlabel("iteration (epoch)"); ax.set_ylabel("training loss (log scale)")
plt.tight_layout(); plt.savefig("figures/ch06-workbook-loss.png", dpi=200, bbox_inches="tight"); plt.close()
print("iterations performed:", ae.n_iter_, "out of 100 allowed | final loss:", round(float(ae.loss_curve_[-1]), 4), "| 10 iterations earlier:", round(float(ae.loss_curve_[-11]), 4))
```
<!--output-->
```text
iterations performed: 100 out of 100 allowed | final loss: 0.2699 | 10 iterations earlier: 0.271
```

![Training loss of the (6, 3, 6) autoencoder over the iterations, on a logarithmic scale.](figures/ch06-workbook-loss.png)

**Step 3: does the instability come from training that is too short?** For two architectures that are unstable in the book, we compare 100 and 400 iterations, on three seeds. *Note: this examination uses the test set to study a phenomenon, not to choose a setting.*

```python
def ap_ae(h, iters, seed):
    r = MLPRegressor(hidden_layer_sizes=h, activation="tanh", max_iter=iters, random_state=seed).fit(Z_train[reference], Z_train[reference])
    return average_precision_score(y_test, ((r.predict(Z_test) - Z_test) ** 2).sum(axis=1))

for h in ((5,), (16, 8, 16)):
    for iters in (100, 400):
        aps = [ap_ae(h, iters, g) for g in range(3)]
        print(f"{str(h):12s} {iters:3d} iterations: AP by seed {np.round(aps, 3)}, mean {np.mean(aps):.3f}")
```
<!--output-->
```text
(5,)         100 iterations: AP by seed [0.068 0.176 0.109], mean 0.117
(5,)         400 iterations: AP by seed [0.067 0.176 0.109], mean 0.117
(16, 8, 16)  100 iterations: AP by seed [0.135 0.127 0.087], mean 0.116
(16, 8, 16)  400 iterations: AP by seed [0.135 0.127 0.091], mean 0.118
```

**Reading the results.** By the end of the 100 iterations allowed, the loss of the (6, 3, 6) autoencoder is hardly decreasing any more (0.2699 against 0.2710 ten iterations earlier). And allowing 400 iterations for the two worst architectures does **not** change their average precision (0.117 in both cases for (5,); 0.116 then 0.118 for (16, 8, 16)): the instability observed in the book therefore does not come from training that is too short. Each network converges to a solution that depends on its initialization.

**Step 4: choose the architecture on the validation set.** The book's procedure in miniature: three architectures, three seeds, a committee of three networks; we choose on the validation set and judge on the test set.

```python
def committee(h, seeds=(0, 1, 2)):
    sv, st = [], []
    for g in seeds:
        r = MLPRegressor(hidden_layer_sizes=h, activation="tanh", max_iter=100, random_state=g).fit(Z_train[reference], Z_train[reference])
        ev = ((r.predict(Z_val) - Z_val) ** 2).sum(axis=1); et = ((r.predict(Z_test) - Z_test) ** 2).sum(axis=1)
        sv.append((ev - ev.mean()) / ev.std()); st.append((et - ev.mean()) / ev.std())          # scale set on the validation set
    return np.mean(sv, axis=0), np.mean(st, axis=0)

result = {h: committee(h) for h in ((3,), (6, 3, 6), (10, 5, 10))}
for h, (sv, st) in result.items():
    print(f"{str(h):10s} validation AP {average_precision_score(y_val, sv):.3f} | test AP {average_precision_score(y_test, st):.3f}")
choice = max(result, key=lambda h: average_precision_score(y_val, result[h][0]))
print("architecture chosen on the validation set:", choice)
```
<!--output-->
```text
(3,)       validation AP 0.241 | test AP 0.256
(6, 3, 6)  validation AP 0.452 | test AP 0.484
(10, 5, 10) validation AP 0.183 | test AP 0.201
architecture chosen on the validation set: (6, 3, 6)
```

**Reading the results.** The committee of three (6, 3, 6) networks clearly beats the other two architectures, both on the validation set (0.452 against 0.241 and 0.183) and on the test set (0.484 against 0.256 and 0.201): the validation set points to the right architecture.

### Application 6.6 — Sorting the alerts: combining the detectors (section 6.4.5)

**Goal.** Compare what three detectors from different families find, test some combinations, use the unsupervised scores as **features of a supervised model**, and translate the whole thing into dollars.

**Step 1: three detectors, fitted without labels on the reference sample.** The distances to the neighbors, the isolation forest, and a committee of four (6, 3, 6) autoencoders. Since none of them has seen the orders of the validation set, we can compute their scores there without bias.

```python
from sklearn.ensemble import IsolationForest

neighbors = NearestNeighbors(n_neighbors=k_knn).fit(Z_train[reference])    # k_knn: chosen in application 6.3
iso = IsolationForest(n_estimators=200, random_state=0).fit(Z_train[reference])
s_val, s_test = {}, {}
for name, Z, out in (("validation", Z_val, s_val), ("test", Z_test, s_test)):
    out["neighbors"] = neighbors.kneighbors(Z)[0].mean(axis=1)
    out["isolation"] = -iso.score_samples(Z)
sv, st = committee((6, 3, 6), seeds=(0, 1, 2, 3))
s_val["autoencoder"], s_test["autoencoder"] = sv, st
for name in s_test:
    print(f"{name:13s}", evaluate(name, s_test[name]))
```
<!--output-->
```text
neighbors     {'AUC': 0.959, 'AP': 0.46, 'precision': 0.367, 'recall1': 0.259, 'recall2': 0.692}
isolation     {'AUC': 0.935, 'AP': 0.332, 'precision': 0.289, 'recall1': 0.111, 'recall2': 0.662}
autoencoder   {'AUC': 0.962, 'AP': 0.526, 'precision': 0.478, 'recall1': 0.519, 'recall2': 0.677}
```

**Step 2: do they overlap?** If two detectors find the same orders, combining them adds nothing. We measure the overlap of their 180 alerts (Jaccard index: size of the intersection divided by the size of the union):

```python
alerts = {name: set(np.argsort(-s)[:budget]) for name, s in s_test.items()}
for a, b in (("neighbors", "isolation"), ("neighbors", "autoencoder"), ("isolation", "autoencoder")):
    inter = len(alerts[a] & alerts[b])
    print(f"{a:10s} and {b:13s}: {inter:3d} alerts in common, Jaccard = {inter / len(alerts[a] | alerts[b]):.2f}")
```
<!--output-->
```text
neighbors  and isolation    : 133 alerts in common, Jaccard = 0.59
neighbors  and autoencoder  : 119 alerts in common, Jaccard = 0.49
isolation  and autoencoder  :  85 alerts in common, Jaccard = 0.31
```

**Reading the results.** The neighbors and the isolation forest overlap a lot (133 alerts in common out of 180, Jaccard of 0.59): they largely flag the same orders, so combining them will not add much. The isolation forest and the autoencoder overlap much less (85 alerts in common, Jaccard of 0.31): they are more complementary.

**Step 3: some combinations.** The mean rank of two or three detectors, or the maximum of the ranks (an alert as soon as one detector finds the order very suspicious).

```python
from scipy.stats import rankdata
rank = {name: rankdata(s) / len(s) for name, s in s_test.items()}
combos = {"mean rank (3)": sum(rank.values()) / 3, "mean rank (neighbors + autoencoder)": (rank["neighbors"] + rank["autoencoder"]) / 2,
          "maximum rank (3)": np.maximum.reduce(list(rank.values()))}
for name, s in combos.items():
    print(f"{name:38s}", evaluate(name, s))
```
<!--output-->
```text
mean rank (3)                          {'AUC': 0.957, 'AP': 0.435, 'precision': 0.356, 'recall1': 0.259, 'recall2': 0.662}
mean rank (neighbors + autoencoder)    {'AUC': 0.962, 'AP': 0.507, 'precision': 0.439, 'recall1': 0.444, 'recall2': 0.662}
maximum rank (3)                       {'AUC': 0.96, 'AP': 0.497, 'precision': 0.439, 'recall1': 0.407, 'recall2': 0.708}
```

**Reading the results.** No combination beats the autoencoder alone (average precision of 0.526). The best one, the mean rank of the neighbors and the autoencoder (0.507), comes close; the mean of all three (0.435) is dragged down by the isolation forest, which is clearly weaker. Combining only helps if the members are of comparable quality.

**Step 4: the unsupervised scores as features of a supervised model.** We train a gradient boosting model **on the validation set** (32,000 labeled orders, which were used neither to fit the detectors nor to judge them), with the ten features alone, or with the ten features plus the three scores. With only a few hundred frauds, the tuning of the model matters, and we choose it by **5-fold cross-validation on the validation set**, without looking at the test set.

```python
from sklearn.model_selection import StratifiedKFold, cross_val_predict

X_val_df, X_test_df = X_train.iloc[valid].reset_index(drop=True), X_test.reset_index(drop=True)
plus = lambda X_, s: X_.assign(**{f"score_{k}": v for k, v in s.items()})
datasets = {"features alone": (X_val_df, X_test_df), "features + 3 scores": (plus(X_val_df, s_val), plus(X_test_df, s_test))}
settings = {"free depth": {}, "depth 3": dict(max_depth=3, learning_rate=0.05)}
cv = StratifiedKFold(5, shuffle=True, random_state=0); rows = []
for nd, (A, _) in datasets.items():
    for ns, kw in settings.items():
        m = HistGradientBoostingClassifier(class_weight="balanced", max_iter=150, random_state=0, **kw)
        p_cv = cross_val_predict(m, A, y_val, cv=cv, method="predict_proba")[:, 1]
        rows.append(dict(dataset=nd, setting=ns, cross_validated_AP=round(float(average_precision_score(y_val, p_cv)), 3)))
res_cv = pd.DataFrame(rows); print(res_cv.to_string(index=False))
```
<!--output-->
```text
            dataset    setting  cross_validated_AP
     features alone free depth               0.537
     features alone    depth 3               0.595
features + 3 scores free depth               0.426
features + 3 scores    depth 3               0.498
```

```python
best = res_cv.loc[res_cv["cross_validated_AP"].idxmax()]
A, B = datasets[best["dataset"]]
sup_chosen = HistGradientBoostingClassifier(class_weight="balanced", max_iter=150, random_state=0, **settings[best["setting"]]).fit(A, y_val)
score_sup = sup_chosen.predict_proba(B)[:, 1]
print("chosen by cross-validation:", dict(best[["dataset", "setting"]]))
print("on the test set:", evaluate("GBM chosen by cross-validation", score_sup))
```
<!--output-->
```text
chosen by cross-validation: {'dataset': 'features alone', 'setting': 'depth 3'}
on the test set: {'AUC': 0.957, 'AP': 0.655, 'precision': 0.511, 'recall1': 0.654, 'recall2': 0.6}
```

**Reading the results.** Cross-validation is clear: **the three scores do not help** the supervised model (average precision of 0.426 with the scores against 0.537 without, at free depth; 0.498 against 0.595 with trees of depth 3). We therefore keep the features alone with trees of depth 3, which reach 0.655 on the test set, as much as the book's model trained on the 42,000 orders (0.646), although this one has seen only 32,000. Why do the scores add nothing? A plausible explanation, which we have not tested, is that they are functions of the same ten features, which gradient boosting already exploits directly, and that three more features increase the risk of overfitting with only 246 frauds to learn from. Remember the **method** (tune by cross-validation before looking at the test set) more than the result.

**Step 5: in dollars.** For each method, the total cost at the budget of 180 alerts (missed frauds plus \$4 per check), and the saving as a percentage of the cost without a detector:

```python
without = (y_test * amount_test).sum()
line = lambda name, s: f"{name:34s} ${cost_curve(s, 4.0)[budget - 1]:6,.0f}  ({100 * (1 - cost_curve(s, 4.0)[budget - 1] / without):3.0f}% saved)"
for name, s_ in [("gradient boosting (training set)", score_gbm), ("GBM chosen by cross-validation", score_sup),
                 ("neighbors", s_test["neighbors"]), ("isolation forest", s_test["isolation"]), ("autoencoder (committee of 4)", s_test["autoencoder"]),
                 ("mean rank (3)", combos["mean rank (3)"])]:
    print(line(name, s_))
```
<!--output-->
```text
gradient boosting (training set)   $ 5,230  ( 64% saved)
GBM chosen by cross-validation     $ 6,018  ( 58% saved)
neighbors                          $ 8,932  ( 38% saved)
isolation forest                   $10,205  ( 29% saved)
autoencoder (committee of 4)       $ 6,572  ( 54% saved)
mean rank (3)                      $ 8,697  ( 40% saved)
```

## Exercises

### Exercise 6.1 ⭐ — Two detectors, one accuracy (section 6.1.3)

Out of 5,000 orders, 40 of which are fraudulent, detector A never raises an alert; detector B raises 60 alerts, 30 of which are real frauds. Compute the accuracy, precision, recall, and F1 score of each one. What do you notice?

### Exercise 6.2 ⭐ — Average precision by hand (section 6.1.5)

A detector ranks eight orders from the most suspicious to the least suspicious; the labels in this order are: fraud, normal, fraud, normal, normal, fraud, normal, normal (3 frauds out of 8). (a) Give the precision and the recall after 1, 3, and 6 alerts. (b) Compute the average precision (AP) as the mean of the precisions at the ranks of the frauds.

### Exercise 6.3 ⭐⭐ — Base rate and Bayes' theorem (section 6.1.3)

In a shop, 0.5% of the orders are fraudulent. A detector finds 90% of the frauds and raises a false alarm on 2% of the normal orders. (a) What is the probability that an alert is a real fraud? (b) What false alarm rate would be needed for half of the alerts to be correct (with recall unchanged)?

### Exercise 6.4 ⭐⭐ — How many alerts should we handle? (section 6.1.6)

A missed fraud costs \$70 on average; a check costs \$5. On a dataset with 100 frauds, a detector finds 40 of them in its first 100 alerts, 60 in the first 200, 70 in the first 300, 75 in the first 400, and 78 in the first 500. (a) Compute the total cost for each number of alerts. (b) Below what marginal precision does an additional alert stop being worth it? Check it on the blocks of 100 alerts.

### Exercise 6.5 ⭐ — Classical z-score versus robust z-score (section 6.2.1)

The amounts (in \$) of one account are 20, 22, 21, 19, 23, 20, 21, 22, and 95. Compute the z-score of 95 with the mean and the standard deviation, then with the median and the MAD. Which one flags the order?

### Exercise 6.6 ⭐⭐ — Mahalanobis by hand (section 6.2.2)

Two standardized variables have correlation $\rho=0.6$. Compute the squared Mahalanobis distance of the points $A=(1,1)$, $B=(1,-1)$, and $C=(2,0)$, and compare it with their squared Euclidean distance. Which ones exceed the threshold of the $\chi^2$ with 2 degrees of freedom at the 95% level (5.99)?

### Exercise 6.7 ⭐⭐ — LOF on five points (section 6.2.4)

Five points on a line are at positions $0,\ 1,\ 2.2,\ 3.5,\ 9$. With $k=2$, compute for each point its $2$-distance, its neighbors, its local reachability density, then its LOF. Which point is the most abnormal?

### Exercise 6.8 ⭐ — The constant $c(n)$ and the isolation score (section 6.3.2)

For $n=16$ points, compute $c(16)$, then the anomaly score of a point isolated in 3 cuts on average, of another isolated in 6 cuts, and of a point whose average length is $c(16)$. Which ones are considered abnormal (score above 0.5)?

### Exercise 6.9 ⭐⭐ — Contamination and threshold (section 6.3.4)

Out of 1,000 orders, 8 are fraudulent. The contamination of an isolation forest is set to 2%, which raises 20 alerts; 60% of the frauds are found among them. (a) What is the precision? (b) The contamination is now set to 5%: 50 alerts, 85% of the frauds found. Compute the precision. (c) In real life, what should guide the choice of the contamination?

### Exercise 6.10 ⭐⭐⭐ — A linear autoencoder is a PCA (section 6.4.2)

Let $X$ be a centered table with $n$ rows and $p$ columns, with singular value decomposition $X=U\Sigma V^\top$. (a) Show that the rank-$q$ approximation of $X$ in the least squares sense is $XV_qV_q^\top$, where $V_q$ contains the first $q$ columns of $V$, and that the total error is $\sum_{j>q}\sigma_j^2$. (b) Show that the reconstruction error of a row $x_i$ is $\lVert x_i\rVert^2-\lVert V_q^\top x_i\rVert^2$. (c) Check these two results numerically on a simulated table.

### Exercise 6.11 ⭐⭐ — Why limit the bottleneck? (section 6.4.3)

We have 1,000 normal points of two correlated variables ($\rho=0.9$) and 10 anomalies placed against the correlation. We train two linear autoencoders (identity activation): one with a bottleneck of one neuron, one with a bottleneck of two neurons. (a) What do you predict, **in theory**, for the average reconstruction error of the normal points and of the anomalies, in each case? (b) Check by simulation, with two optimizers: the default solver (`adam`, by gradient descent) and the `lbfgs` solver (which solves the problem to high precision). What do you observe?

### Exercise 6.12 ⭐⭐⭐ — One budget, two detectors (section 6.4.5)

With the scores of the neighbors and of the isolation forest from application 6.6, compare three ways of using the 180 alerts of the budget: (a) the top 180 of the neighbors detector; (b) the top 90 of each detector (without duplicates, topping up if needed); (c) the top 180 of the mean of their ranks. Which one finds the most frauds? Explain what this shows about complementarity.

## Solutions

### Solution 6.1

Detector A: $TP=0$, $FP=0$, $FN=40$, $TN=4{,}960$. Accuracy $4{,}960/5{,}000=99.2\%$; precision undefined (no alert); recall $0$.
Detector B: $TP=30$, $FP=30$, $FN=10$, $TN=4{,}930$. Accuracy $(30+4{,}930)/5{,}000=\mathbf{99.2\%}$; precision $30/60=50\%$; recall $30/40=75\%$; $F_1=2\times0.5\times0.75/(0.5+0.75)=0.6$.
**Both detectors have exactly the same accuracy (99.2%)**, although A is useless and B finds three quarters of the frauds. Here accuracy only measures the proportion of normal orders.

### Solution 6.2

(a) Ranks: 1 (fraud), 2 (normal), 3 (fraud), 4 and 5 (normal), 6 (fraud), 7 and 8 (normal).
After 1 alert: 1 real fraud, precision $1/1=1$, recall $1/3$. After 3: 2 frauds, precision $2/3\approx0.667$, recall $2/3$. After 6: 3 frauds, precision $3/6=0.5$, recall $3/3=1$.
(b) The precisions at the ranks of the frauds (1, 3, and 6) are $1$, $2/3$, and $1/2$: $\mathrm{AP}=(1+0.667+0.5)/3\approx\mathbf{0.722}$.

```python
print("AP by hand:", round(float(np.mean([1 / 1, 2 / 3, 3 / 6])), 4))
```
<!--output-->
```text
AP by hand: 0.7222
```

### Solution 6.3

(a) By Bayes' theorem, with $P(F)=0.005$, $P(A\mid F)=0.9$, $P(A\mid\bar F)=0.02$:
$$P(F\mid A)=\frac{0.9\times0.005}{0.9\times0.005+0.02\times0.995}=\frac{0.0045}{0.0244}\approx\mathbf{0.184}.$$
Fewer than two alerts in ten are real frauds.
(b) We want $P(F\mid A)=0.5$, that is, as many true alerts as false ones: $0.0045=0.995\,x$, hence $x\approx0.0045$: a false alarm rate of about **0.45%**, less than a quarter of the initial rate.

```python
p, rec, fpr = 0.005, 0.9, 0.02
print("precision:", round(rec * p / (rec * p + fpr * (1 - p)), 3), "| false alarm rate for 50%:", round(rec * p / (1 - p), 4))
```
<!--output-->
```text
precision: 0.184 | false alarm rate for 50%: 0.0045
```

### Solution 6.4

(a) Cost $=(100-\text{found})\times70+5\,n$:

| Alerts | Frauds found | Missed | Cost of missed frauds (\$) | Cost of checks (\$) | **Total (\$)** |
|---:|---:|---:|---:|---:|---:|
| 100 | 40 | 60 | 4,200 | 500 | **4,700** |
| 200 | 60 | 40 | 2,800 | 1,000 | **3,800** |
| 300 | 70 | 30 | 2,100 | 1,500 | **3,600** |
| 400 | 75 | 25 | 1,750 | 2,000 | **3,750** |
| 500 | 78 | 22 | 1,540 | 2,500 | **4,040** |

The minimum is at **300 alerts** (\$3,600).
(b) An additional alert brings in, on average, $p\times70$ dollars (where $p$ is the probability that it is a real fraud) and costs 5 dollars: it is worth it if $p>5/70\approx\mathbf{7.1\%}$. The blocks: from 200 to 300, 10 more frauds for 100 alerts, $p=10\%>7.1\%$: we go on; from 300 to 400, 5 more frauds, $p=5\%<7.1\%$: we stop. The optimum is indeed at 300.

### Solution 6.5

Mean: $263/9\approx29.2$; standard deviation (with $n-1$): $\approx24.7$; $z=(95-29.2)/24.7\approx\mathbf{2.66}$: **below the threshold of 3**, the order is not flagged (masking). Median: 21; absolute deviations from 21: $1,1,0,2,2,1,0,1,74$, sorted $0,0,1,1,1,1,2,2,74$, with median **1**; $\mathrm{MAD}=1$; $z^{\text{rob}}=(95-21)/(1.4826\times1)\approx\mathbf{49.9}$: the order is flagged without any ambiguity.

```python
x = np.array([20, 22, 21, 19, 23, 20, 21, 22, 95.])
print("classical z:", round(float((95 - x.mean()) / x.std(ddof=1)), 2), "| robust z:", round(float((95 - np.median(x)) / (1.4826 * np.median(np.abs(x - np.median(x))))), 1))
```
<!--output-->
```text
classical z: 2.66 | robust z: 49.9
```

### Solution 6.6

With $\rho=0.6$: $\Sigma^{-1}=\dfrac1{1-0.36}\begin{pmatrix}1&-0.6\\-0.6&1\end{pmatrix}=\dfrac1{0.64}\begin{pmatrix}1&-0.6\\-0.6&1\end{pmatrix}$. For $x=(a,b)$: $d_M^2=\dfrac{a^2-1.2ab+b^2}{0.64}$.
- $A=(1,1)$: $\dfrac{1-1.2+1}{0.64}=\dfrac{0.8}{0.64}=\mathbf{1.25}$ (squared Euclidean distance: 2);
- $B=(1,-1)$: $\dfrac{1+1.2+1}{0.64}=\dfrac{3.2}{0.64}=\mathbf{5.0}$ (squared Euclidean: 2);
- $C=(2,0)$: $\dfrac{4}{0.64}=\mathbf{6.25}$ (squared Euclidean: 4).

Only $C$ exceeds 5.99. $A$ and $B$ are at the same Euclidean distance, but $B$ goes against the positive correlation and its squared Mahalanobis distance is four times that of $A$; $B$ nevertheless stays below the threshold, and $C$, simply further from the center, crosses it.

```python
S = np.array([[1, 0.6], [0.6, 1]])
for p in [(1, 1), (1, -1), (2, 0)]:
    p = np.array(p); print(p, "Euclidean^2 =", float(p @ p), "| Mahalanobis^2 =", round(float(p @ np.linalg.inv(S) @ p), 3))
```
<!--output-->
```text
[1 1] Euclidean^2 = 2.0 | Mahalanobis^2 = 1.25
[ 1 -1] Euclidean^2 = 2.0 | Mahalanobis^2 = 5.0
[2 0] Euclidean^2 = 4.0 | Mahalanobis^2 = 6.25
```

### Solution 6.7

Distances between adjacent points: 1, 1.2, 1.3, and 5.5.

| Point | 2 neighbors | 2-distance | lrd density | LOF |
|---|---|---:|---:|---:|
| 0 | 1 and 2.2 | 2.2 | 0.588 | 0.945 |
| 1 | 0 and 2.2 | 1.2 | 0.571 | 0.988 |
| 2.2 | 1 and 3.5 | 1.3 | 0.541 | 1.015 |
| 3.5 | 2.2 and 1 | 2.5 | 0.526 | 1.056 |
| 9 | 3.5 and 2.2 | 6.8 | 0.163 | **3.281** |

(For example, for point 9, the reachability distances to 3.5 and to 2.2 are $\max\{2.5,\,5.5\}=5.5$ and $\max\{1.3,\,6.8\}=6.8$, with mean 6.15, hence $\mathrm{lrd}=1/6.15\approx0.163$; the neighbors have densities 0.526 and 0.541, and $\mathrm{LOF}=\dfrac{(0.526+0.541)/2}{0.163}\approx3.28$.) **Point 9** is the most abnormal; the other four have a LOF close to 1.

```python
from sklearn.neighbors import LocalOutlierFactor
pts = np.array([0, 1, 2.2, 3.5, 9.0]).reshape(-1, 1)
print("LOF (scikit-learn):", (-LocalOutlierFactor(n_neighbors=2).fit(pts).negative_outlier_factor_).round(3))
```
<!--output-->
```text
LOF (scikit-learn): [0.945 0.988 1.015 1.056 3.281]
```

### Solution 6.8

$c(16)=2\bigl(\ln15+0.5772\bigr)-\dfrac{2\times15}{16}=2\times3.285-1.875\approx\mathbf{4.70}$. Scores: $E[h]=3$: $2^{-3/4.70}\approx\mathbf{0.64}$; $E[h]=6$: $2^{-6/4.70}\approx\mathbf{0.41}$; $E[h]=c(16)$: $2^{-1}=\mathbf{0.5}$. Only the first point (isolated in 3 cuts on average) is considered abnormal (score > 0.5); the second, buried deeper than average, is considered very normal.

```python
c16 = 2 * (np.log(15) + 0.5772156649) - 2 * 15 / 16
print(round(float(c16), 3), [round(float(2 ** (-e / c16)), 3) for e in (3, 6, c16)])
```
<!--output-->
```text
4.696 [0.642, 0.412, 0.5]
```

### Solution 6.9

(a) 8 frauds $\times$ 60% $=4.8$ found among 20 alerts: precision $4.8/20=\mathbf{24\%}$.
(b) 8 frauds $\times$ 85% $=6.8$ found among 50 alerts: precision $6.8/50=\mathbf{13.6\%}$; recall rises from 60% to 85%, but the price is a precision almost cut in half.
(c) The contamination is not a property of the data (we do not know the true proportion of frauds): it is an **operational choice**. It should be guided by the **alert budget** we can handle and by the **cost** of a missed fraud compared with the cost of a check (section 6.1.6), ideally evaluated on a small labeled dataset.

### Solution 6.10

(a) By the Eckart-Young theorem (Volume I, section 1.1.4), the best approximation of rank $\le q$ of $X$ in the Frobenius norm is $X_q=U_q\Sigma_qV_q^\top$, with an error $\lVert X-X_q\rVert_F^2=\sum_{j>q}\sigma_j^2$. Now $XV_q=U_q\Sigma_q$ (since $V^\top V=I$), so $X_q=XV_qV_q^\top$. A linear autoencoder reconstructs $X$ by $XAB$ with $A\in\mathbb R^{p\times q}$ and $B\in\mathbb R^{q\times p}$: $AB$ has rank $\le q$, so $XAB$ does too; the best possible reconstruction is $X_q$, reached for $A=V_q$ and $B=V_q^\top$. The optimal linear autoencoder therefore projects onto the subspace of the first $q$ principal components: this is PCA.
(b) For a row $x_i$, the reconstruction is $\hat x_i=V_qV_q^\top x_i$, the orthogonal projection of $x_i$ onto the subspace spanned by $V_q$. By the Pythagorean theorem, $\lVert x_i\rVert^2=\lVert\hat x_i\rVert^2+\lVert x_i-\hat x_i\rVert^2$, and $\lVert\hat x_i\rVert^2=\lVert V_q^\top x_i\rVert^2$ (because the columns of $V_q$ are orthonormal), hence $\lVert x_i-\hat x_i\rVert^2=\lVert x_i\rVert^2-\lVert V_q^\top x_i\rVert^2$.
(c) Check:

```python
rng = np.random.default_rng(0)
A = rng.normal(size=(5, 5)); M = rng.normal(size=(300, 5)) @ A                 # a table with 5 correlated columns
M = M - M.mean(axis=0); q = 2
U, sig, Vt = np.linalg.svd(M, full_matrices=False); Vq = Vt[:q].T
total_error = ((M - M @ Vq @ Vq.T) ** 2).sum()
print("total error:", round(float(total_error), 4), "| sum of the sigma_j^2 (j > q):", round(float((sig[q:] ** 2).sum()), 4))
by_row = (M ** 2).sum(axis=1) - ((M @ Vq) ** 2).sum(axis=1)
print("largest gap on the error by row:", float(np.abs(by_row - ((M - M @ Vq @ Vq.T) ** 2).sum(axis=1)).max()))
```
<!--output-->
```text
total error: 1162.9741 | sum of the sigma_j^2 (j > q): 1162.9741
largest gap on the error by row: 1.9317880628477724e-14
```

### Solution 6.11

(a) With a bottleneck of **one neuron**, the network can only represent a line, that of the correlation: the normal points, close to this line, have a small error; the anomalies, which go against the correlation, are far from it and have a large error. With **two neurons** for two variables, the bottleneck is no longer a bottleneck: the network can represent the identity and reconstruct **all** the points, anomalies included. In theory, both errors are then **almost zero** and the anomalies are invisible.
(b) Simulation:

```python
from sklearn.neural_network import MLPRegressor
rng = np.random.default_rng(0)
normals = rng.multivariate_normal([0, 0], [[1, 0.9], [0.9, 1]], 1000)
anomalies = np.column_stack([rng.uniform(1.5, 2.5, 10), -rng.uniform(1.5, 2.5, 10)])      # against the correlation: x and y of opposite signs
for solver in ("adam", "lbfgs"):
    for q in (1, 2):
        ae = MLPRegressor(hidden_layer_sizes=(q,), activation="identity", max_iter=2000, random_state=0, solver=solver).fit(normals, normals)
        err = lambda D: ((ae.predict(D) - D) ** 2).sum(axis=1).mean()
        print(f"{solver:5s} bottleneck of {q}: error of the normal points {err(normals):.2e}, error of the anomalies {err(anomalies):.2e}")
```
<!--output-->
```text
adam  bottleneck of 1: error of the normal points 1.01e-01, error of the anomalies 7.58e+00
adam  bottleneck of 2: error of the normal points 1.59e-02, error of the anomalies 1.03e+00
lbfgs bottleneck of 1: error of the normal points 9.61e-02, error of the anomalies 7.30e+00
lbfgs bottleneck of 2: error of the normal points 1.06e-09, error of the anomalies 2.04e-08
```

**Reading the results.** With one neuron, the error of the anomalies is about 75 times that of the normal points, whatever the optimizer (7.6 against 0.10 with `adam`; 7.3 against 0.096 with `lbfgs`): the network is forced to project onto a line. With two neurons and the `lbfgs` solver, the network learns the identity: **both errors are almost zero** (of the order of $10^{-9}$ and $10^{-8}$), and the anomaly is perfectly reconstructed, hence invisible. With `adam`, on the other hand, the optimization stops before it has learned the identity: the error of the anomalies stays high (1.03 against 0.016 for the normal points) and the detector *still works*. A plausible explanation, which we have not tested, is that the direction of low variance (0.1 out of a total of 2) provides a weak gradient and is learned slowly. What is established is that **the effective capacity of a network depends on the optimization as much as on the architecture**: a bottleneck that is too wide can look harmless as long as training is insufficient, and stop being so with a better optimizer. This is one more reason to tune on a validation set.

### Solution 6.12

We reuse the scores `s_test` of application 6.6:

```python
neighbors_s, iso_s = s_test["neighbors"], s_test["isolation"]
def found(indices): return int(y_test[list(indices)].sum())
a = np.argsort(-neighbors_s)[:budget]
half = budget // 2
both = list(np.argsort(-neighbors_s)[:half])
for i in np.argsort(-iso_s):                                  # top up with the forest, without duplicates
    if len(both) >= budget: break
    if i not in both: both.append(i)
c = np.argsort(-(rankdata(neighbors_s) + rankdata(iso_s)))[:budget]
print("(a) top 180 of the neighbors            :", found(a), "frauds out of", int(y_test.sum()))
print("(b) 90 + 90 without duplicates          :", found(both))
print("(c) top 180 of the mean rank            :", found(c))
```
<!--output-->
```text
(a) top 180 of the neighbors            : 66 frauds out of 146
(b) 90 + 90 without duplicates          : 59
(c) top 180 of the mean rank            : 57
```

**Reading the results.** The top 180 alerts of the neighbors find **66** frauds out of 146, the 90 + 90 combination finds 59, and the mean rank 57: **neither combination does better than the best detector alone**. There are two reasons. First, the isolation forest is weaker than the neighbors on these data (AP of 0.33 against 0.46): giving it half of the budget takes away alerts of better quality. Second, the two detectors overlap heavily (133 alerts in common out of 180, Jaccard index of 0.59, application 6.6): the isolation forest brings few orders that the neighbors did not already have in their top 180, and combination (b) replaces ranks 91 to 180 of the neighbors with alerts from the forest, which are of lower quality. Combining requires detectors that are **comparable in quality** and **complementary** (little overlap).


---

# Chapter 7: ➕ Recommender Systems — exercises and applications

> 🧭 This workbook chapter goes with chapter 7 of the book. The **applications** go through, step by step and with the code, what the book only summarized: the interaction matrix, the neighbors, ALS written by hand, the factorization of the ratings, the metrics, cold start, the time split, the feedback loop and the diversity tradeoffs. The **exercises** are worked by hand first, then checked by computation. Data: `interactions.csv` and `products_ml.csv` (simulated shop). Prerequisites: chapter 7 of the book and section 1.1 on splitting the data.

## Setup

A single cell loads the libraries and the files; the applications that follow use them. The **evaluation protocol** (splitting the purchases into training, validation and test sets, computing the metrics) and the simulators come from the script `build/tools_ch07.py`, as in the book.

| Function | Role |
|---|---|
| `load()` | reads the files and returns the interactions, the products and the binary customers × products matrix |
| `split(R, seed)` | removes ~25% of each customer's purchases (test), then ~20% of the rest (validation) |
| `evaluate(S, R_known, target, users, k)` | computes precision, recall, AP, NDCG and hit @k for each customer |
| `summary(df)`, `bootstrap_ci(v)` | means, bootstrap confidence interval |
| `*_scores` | methods of the book (popularity, content, neighbors, SVD, ALS), for comparison |
| `drifting_world()`, `feedback_loop()` | simulators of sections 7.4.3 and 7.4.6 |

```python
import sys
sys.path.insert(0, "build")
import numpy as np
import pandas as pd
import scipy.sparse as sp
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from tools_ch07 import *

inter, prod, R = load()                         # R: binary customers x products matrix (sparse)
d = split(R, seed=7)                            # same sets as in the book
Rt, Rv, users = d["R_train"], d["val"], d["users"]
print(R.shape, int(R.nnz), "| customers evaluated:", len(users), "| training/validation/test purchases:", Rt.nnz, int(Rv.nnz), int(d["test"].nnz))

def mean_ndcg(S):                               # shortcut: mean NDCG@10 on the validation set
    return evaluate(S, Rt, Rv, users)["ndcg"].mean()
```
<!--output-->
```text
(3000, 150) 27687 | customers evaluated: 2365 | training/validation/test purchases: 17177 3987 6523
```

## Applications

### Application 7.1 — The interaction matrix, popularity and content by hand

*Sections 7.1.3 to 7.1.6 of the book.* **Goal**: build the matrix from the purchase file, measure the long tail, write popularity and content-based filtering ourselves, and see what happens when we forget to put the price on the same scale as the categories.

**Step 1: from the "one purchase per row" table to the matrix.**

```python
M = inter.groupby(["customer_id", "product_id"]).size().unstack(fill_value=0)
M = M.reindex(index=range(1, 3001), columns=range(1, 151), fill_value=0)       # customers with no purchase included
print("identical to the sparse matrix:", np.array_equal((M.values > 0).astype(float), R.toarray()))
print("filled cells:", int(R.nnz), "out of", R.shape[0] * R.shape[1], "| density:", round(R.nnz / (R.shape[0] * R.shape[1]), 4))
per_product = np.sort(np.asarray(R.sum(axis=0)).ravel())[::-1]
print("share of the 10 most bought products:", round(per_product[:10].sum() / R.nnz, 3), "| of the top 50:", round(per_product[:50].sum() / R.nnz, 3))
```
<!--output-->
```text
identical to the sparse matrix: True
filled cells: 27687 out of 450000 | density: 0.0615
share of the 10 most bought products: 0.211 | of the top 50: 0.629
```

**Reading.** The "one purchase per row" table and the sparse matrix contain exactly the same information. The 10 most bought products account for 21.1% of the purchases and the top 50 for 62.9%: this is the long tail of the book, seen from another angle.

**Step 2: popularity written by hand.** A simple count of the training purchases.

```python
purchases = np.asarray(Rt.sum(axis=0)).ravel()
top = np.argsort(-purchases)[:10]
print("10 most bought products (id):", top + 1, "| buyers:", purchases[top].astype(int))
print("categories:", "".join(prod.category.values[top]))
r_pop = evaluate(popularity_scores(Rt), Rt, Rv, users)
print("recall@10:", round(r_pop.recall.mean(), 4), "| NDCG@10:", round(r_pop.ndcg.mean(), 4))
print("list for customer", users[0] + 1, ":", np.array(r_pop.recommended.iloc[0]) + 1)
```
<!--output-->
```text
10 most bought products (id): [ 29  48 121  69 116  50  15 137  11  44] | buyers: [652 509 396 390 339 312 290 287 277 271]
categories: CBDCABADAC
recall@10: 0.2409 | NDCG@10: 0.1431
list for customer 1 : [121  69 116  15 137  11  44  10  23  60]
```

**Reading.** The ten most bought products have between 271 and 652 buyers and cover all four categories. The list of the first evaluated customer does not contain products 29, 48 and 50: they have already bought them, and we recommend only what they do not have yet. The recall@10 (24.1%) and the NDCG@10 (0.143) are those of the book.

**Step 3: content, with and without scaling the price.**

```python
def content(R_, scaled_price=True, with_price=True):
    F = pd.get_dummies(prod.category, dtype=float).to_numpy()
    if with_price:
        p = np.log(prod.price.to_numpy()) if scaled_price else prod.price.to_numpy()       # otherwise: raw price in dollars
        p = (p - p.mean()) / p.std() if scaled_price else p
        F = np.hstack([F, p[:, None]])
    n = np.asarray(R_.sum(axis=1)).ravel(); n[n == 0] = 1
    P = (R_ @ F) / n[:, None]                                          # profile: mean of the products bought
    P = P / np.maximum(np.linalg.norm(P, axis=1, keepdims=True), 1e-12)
    return P @ (F / np.linalg.norm(F, axis=1, keepdims=True)).T         # cosine profile / product

print("same scores as the book:", np.allclose(content(Rt), content_scores(Rt, prod)))
print(f"average price of the catalog: ${prod.price.mean():.2f} | price-popularity correlation:", round(np.corrcoef(prod.price, purchases)[0, 1], 3))
for name, S in (("category only", content(Rt, with_price=False)), ("category + standardized price", content(Rt)), ("category + raw price (in dollars)", content(Rt, scaled_price=False))):
    r = evaluate(S, Rt, Rv, users)
    print(f"{name:34s} NDCG@10 = {r.ndcg.mean():.4f} | average price of the recommended products: ${prod.price.values[np.vstack(r.recommended.values)].mean():.1f}")
```
<!--output-->
```text
same scores as the book: True
average price of the catalog: $30.44 | price-popularity correlation: 0.085
category only                      NDCG@10 = 0.0538 | average price of the recommended products: $29.3
category + standardized price      NDCG@10 = 0.0588 | average price of the recommended products: $31.4
category + raw price (in dollars)  NDCG@10 = 0.0658 | average price of the recommended products: $52.8
```

**Reading.** The three variants have similar NDCGs (0.054, 0.059 and 0.066), a long way from popularity (0.143). The surprising result is that the "badly scaled" variant, with the raw price in dollars, gets the **best** score. The explanation can be read in the last column: dominated by the price, the cosine recommends mostly **expensive** products (\$52.8 on average, against \$30.4 for the catalog), and since expensive products are bought very slightly more than the others (price-popularity correlation of 0.085), the score benefits. So this is not a better understanding of tastes but an **indirect popularity effect**. Two lessons: never judge a content model by its score alone, also look at **what it recommends**; and these gaps, of the order of one hundredth and given without a confidence interval, should be read with caution.

**Going further.** Replace the mean of the product vectors with a mean weighted by `purchases` (a column of `interactions.csv`): does the profile change much?

### Application 7.2 — Product and customer neighbors written by hand

*Sections 7.2.2 to 7.2.5 of the book.* **Goal**: recover cosine similarity from the co-purchases, write the neighborhood score with shrinkage, and explore a variant of the similarity.

**Step 1: co-purchases and cosine.**

```python
co = (Rt.T @ Rt).toarray()                     # co[i, j]: number of customers who bought i and j
n = np.diag(co).copy()
S = co / np.sqrt(np.outer(n, n)); np.fill_diagonal(S, 0)
from sklearn.metrics.pairwise import cosine_similarity
S2 = cosine_similarity(Rt.T); np.fill_diagonal(S2, 0)
i, j = np.unravel_index(S.argmax(), S.shape)
print("identical to scikit-learn:", np.allclose(S, S2), "| closest pair:", i + 1, j + 1, "cosine", round(S.max(), 3), "co-purchases", int(co[i, j]))
iu = np.triu_indices(150, 1)
print("co-purchases per pair: median", int(np.median(co[iu])), "| maximum", int(co[iu].max()), "| pairs with fewer than 5 co-purchases:", round((co[iu] < 5).mean(), 3))
```
<!--output-->
```text
identical to scikit-learn: True | closest pair: 29 48 cosine 0.231 co-purchases 133
co-purchases per pair: median 3 | maximum 133 | pairs with fewer than 5 co-purchases: 0.646
```

**Reading.** Our cosine is identical to that of scikit-learn. The closest pair of products is (29, 48), the two most bought products (133 co-purchases), with a cosine of only 0.231. Co-purchases are rare: a median of 3 per pair, and 64.6% of pairs have fewer than 5. This is what makes each similarity noisy on its own, and justifies shrinkage.

**Step 2: the neighborhood score with shrinkage.**

```python
def product_neighbors(R_, k=149, lam=0.0):
    co = (R_.T @ R_).toarray(); n = np.diag(co)
    S = co / np.sqrt(np.outer(n, n))
    if lam > 0:
        S = S * co / (co + lam)                                 # shrinkage n_ij / (n_ij + lambda)
    np.fill_diagonal(S, 0)
    if k < 149:
        threshold = -np.sort(-S, axis=1)[:, k - 1][:, None]; S = np.where(S >= threshold, S, 0)
    return np.asarray(R_ @ S)

print("same scores as the book:", np.allclose(product_neighbors(Rt, 20, 10), item_neighbor_scores(Rt, 20, 10)))
grid = pd.DataFrame({f"k = {k}": {f"λ = {lam}": mean_ndcg(product_neighbors(Rt, k, lam)) for lam in (0, 5, 20, 100)} for k in (5, 10, 50, 149)})
print(grid.round(4).to_string())
```
<!--output-->
```text
same scores as the book: True
          k = 5  k = 10  k = 50  k = 149
λ = 0    0.1406  0.1526  0.1564   0.1584
λ = 5    0.1478  0.1534  0.1560   0.1576
λ = 20   0.1478  0.1534  0.1567   0.1570
λ = 100  0.1477  0.1508  0.1547   0.1547
```

**Reading.** With 5 neighbors, a shrinkage of $\lambda=5$ takes the NDCG from 0.141 to 0.148; with all the neighbors, it brings nothing (0.158 with or without $\lambda=5$), and a strong shrinkage ($\lambda=100$) even loses a little (0.155). A $\lambda$ of 5 to 20 is therefore cheap insurance: it helps when the neighborhood is narrow and costs almost nothing when it is wide.

**Step 3: a variant, the asymmetric cosine.** We replace $\sqrt{n_in_j}$ by $n_i^\alpha n_j^{1-\alpha}$; $\alpha=0.5$ gives back the cosine.

```python
def alpha_neighbors(R_, alpha):
    co = (R_.T @ R_).toarray(); n = np.diag(co)
    S = co / np.outer(n ** alpha, n ** (1 - alpha)); np.fill_diagonal(S, 0)
    return np.asarray(R_ @ S)

print({a: round(float(mean_ndcg(alpha_neighbors(Rt, a))), 4) for a in (0.0, 0.25, 0.5, 0.75, 1.0)})
print("customer neighbors, k = 30, 100, 300, 1000:", [round(float(mean_ndcg(user_neighbor_scores(Rt, k))), 4) for k in (30, 100, 300, 1000)])
```
<!--output-->
```text
{0.0: 0.0333, 0.25: 0.115, 0.5: 0.1584, 0.75: 0.1604, 1.0: 0.1579}
customer neighbors, k = 30, 100, 300, 1000: [0.1337, 0.1587, 0.1646, 0.1567]
```

**Reading.** The asymmetric cosine with $\alpha=0.75$ gets 0.160 against 0.158 for the cosine ($\alpha=0.5$): a gap that the validation set cannot tell from noise; $\alpha=1$ is just as good (0.158). On the other hand, $\alpha=0$ is disastrous (0.033): we then divide by the full number of buyers $n_j$ of the candidate product, which pushes rare products to the top of the list. For customer neighbors, we recover the values of the book: 0.134 ($k=30$), 0.159 (100), **0.165** (300) and 0.157 (1,000).

### Application 7.3 — Implicit ALS written by hand

*Sections 7.3.3 to 7.3.7 of the book.* **Goal**: program alternating least squares with confidence, check that the objective only ever goes down, then explore the effect of the confidence $\alpha$ and of the number of iterations, and look at the learned factors.

**Step 1: the update step, then the loop.**

```python
def als_step(A, F, lam=100.0, alpha=8.0):
    """Factors of the rows of A (sparse, binary), with the factors F of the other side held fixed."""
    k = F.shape[1]; FtF = F.T @ F + lam * np.eye(k)
    X = np.zeros((A.shape[0], k))
    for i in range(A.shape[0]):
        idx = A.indices[A.indptr[i]:A.indptr[i + 1]]                  # products bought by row i
        if len(idx):
            Fi = F[idx]
            X[i] = np.linalg.solve(FtF + alpha * Fi.T @ Fi, (1 + alpha) * Fi.sum(axis=0))
    return X

def objective(U, V, A, lam=100.0, alpha=8.0):
    X = A.toarray(); C = 1 + alpha * X
    return (C * (X - U @ V.T) ** 2).sum() + lam * ((U ** 2).sum() + (V ** 2).sum())
```

```python
rng = np.random.default_rng(0); k = 6
U = 0.1 * rng.standard_normal((Rt.shape[0], k)); V = 0.1 * rng.standard_normal((Rt.shape[1], k))
Rtt = Rt.T.tocsr(); history = []
for it in range(10):
    U = als_step(Rt, V); V = als_step(Rtt, U)
    history.append(objective(U, V, Rt))
print("objective after each iteration:", np.round(history, 0))
print("it only goes down:", bool(np.all(np.diff(history) <= 1e-6)))
print("same scores as the book:", np.allclose(U @ V.T, als_scores(Rt, k=6, lam=100.0, alpha=8.0, n_iter=10, seed=0)))
```
<!--output-->
```text
objective after each iteration: [153830. 130128. 124731. 124472. 124308. 124212. 124156. 124122. 124102.
 124092.]
it only goes down: True
same scores as the book: True
```

**Reading.** The objective goes from 153,830 to 124,092 in ten iterations and **only ever goes down**, as the method guarantees; the first three iterations do most of the work (124,731 at the third). Our scores are identical to those of the book.

**Step 2: the confidence $\alpha$ and the number of iterations.**

```python
print("confidence α:", {a: round(float(mean_ndcg(als_scores(Rt, k=6, lam=100.0, alpha=a, n_iter=10))), 4) for a in (1, 4, 8, 16, 32)})
print("iterations  :", {t: round(float(mean_ndcg(als_scores(Rt, k=6, lam=100.0, alpha=8.0, n_iter=t))), 4) for t in (1, 2, 3, 5, 10, 20)})
```
<!--output-->
```text
confidence α: {1: 0.1397, 4: 0.1402, 8: 0.1681, 16: 0.1636, 32: 0.1529}
iterations  : {1: 0.0991, 2: 0.1431, 3: 0.1494, 5: 0.1575, 10: 0.1681, 20: 0.1685}
```

**Reading.** The confidence $\alpha$ interacts with the regularization. With $\lambda=100$ fixed, $\alpha=8$ is the best (0.168); with $\alpha=1$ or 4, the regularization crushes the factors and the NDCG falls back to around the level of popularity (0.140); with $\alpha=32$, the model gives too much weight to the purchases and overfits (0.153). As for iterations, one is not enough (0.099), two give 0.143, five 0.158, ten 0.168, and twenty bring almost nothing more (0.1685): convergence is reached at around ten.

**Step 3: the neighbors of a product in the factor space.**

```python
Vf = V / np.linalg.norm(V, axis=1, keepdims=True)
sim_lat = Vf @ Vf.T; np.fill_diagonal(sim_lat, -1)
neighbors = np.argsort(-sim_lat[0])[:5]
print("product 1, category", prod.category[0], "| its 5 neighbors:", neighbors + 1, "categories", "".join(prod.category.values[neighbors]))
same = np.mean([(prod.category.values[np.argsort(-sim_lat[i])[:5]] == prod.category[i]).mean() for i in range(150)])
print("share of the 5 nearest neighbors from the same category, on average:", round(same, 3), "| expected by chance:", round(((prod.category.value_counts() / 150) ** 2).sum(), 3))
```
<!--output-->
```text
product 1, category A | its 5 neighbors: [  5 103  31  43  21] categories ABBBB
share of the 5 nearest neighbors from the same category, on average: 0.86 | expected by chance: 0.258
```

**Reading.** In the full space of the six factors, on average **86%** of a product's five nearest neighbors are from its category, against 26% expected by chance: the factors have recovered the organization of the catalog without being given it. Product 1 is an instructive exception (only one of its five neighbors is from category A): the factors reflect the **purchases**, not the labels, and a product may well be bought by the same public as those of another category.

**Going further.** The book treated purchases as a binary signal. Replace the confidence $1+\alpha R_{ui}$ with $1+\alpha\ln(1+n_{ui})$, where $n_{ui}$ is the `purchases` column of the file `interactions.csv` (a third of the purchases involve several units): does the quantity bought improve the NDCG? For this you need to build a sparse confidence matrix and adapt `als_step`.

### Application 7.4 — Factorizing the explicit ratings with SGD

*Sections 7.3.2 and 7.3.3 of the book.* **Goal**: predict the **ratings** (a quarter of the purchases have one) with a model made of biases and factors, learned by stochastic gradient descent, and compare it with baselines. Here the goal is no longer a ranking but a prediction error (RMSE).

**Step 1: training set, test set, baselines.**

```python
ratings = inter.dropna(subset=["rating"])[["customer_id", "product_id", "rating"]].reset_index(drop=True)
mask = np.random.default_rng(4).random(len(ratings)) < 0.8
tr, te = ratings[mask], ratings[~mask]
mu = tr.rating.mean()
rmse = lambda pred: float(np.sqrt(np.mean((te.rating.values - pred) ** 2)))
bi = tr.assign(e=tr.rating - mu).groupby("product_id").e.agg(lambda s: s.sum() / (len(s) + 10))          # shrunken product bias
bu = tr.assign(e=tr.rating - mu - tr.product_id.map(bi)).groupby("customer_id").e.agg(lambda s: s.sum() / (len(s) + 10))
pred_bias = mu + te.product_id.map(bi).fillna(0).values + te.customer_id.map(bu).fillna(0).values
print(len(ratings), "ratings, of which", len(te), "in the test set | mean", round(mu, 3))
print("RMSE of the overall mean:", round(rmse(mu), 3), "| bias model:", round(rmse(pred_bias), 3))
```
<!--output-->
```text
6883 ratings, of which 1384 in the test set | mean 3.996
RMSE of the overall mean: 1.023 | bias model: 0.97
```

**Reading.** We have 6,883 ratings, of which 1,384 are kept for testing. Predicting the overall mean (3.996) gives an RMSE of 1.023; the simple bias model (product and customer, shrunken) brings it down to 0.970, that is, 5% less.

**Step 2: SGD with biases and factors.**

```python
def sgd_mf(k=8, lam=0.05, gamma=0.01, epochs=30, seed=0):
    rng = np.random.default_rng(seed)
    P = 0.1 * rng.standard_normal((3001, k)); Q = 0.1 * rng.standard_normal((151, k)); bu_ = np.zeros(3001); bi_ = np.zeros(151)
    u, i, r = tr.customer_id.values, tr.product_id.values, tr.rating.values
    history = []
    for ep in range(epochs):
        for t in rng.permutation(len(r)):
            a, b = u[t], i[t]
            e = r[t] - (mu + bu_[a] + bi_[b] + P[a] @ Q[b])
            bu_[a] += gamma * (e - lam * bu_[a]); bi_[b] += gamma * (e - lam * bi_[b])
            P[a], Q[b] = P[a] + gamma * (e * Q[b] - lam * P[a]), Q[b] + gamma * (e * P[a] - lam * Q[b])
        pred = np.clip(mu + bu_[te.customer_id.values] + bi_[te.product_id.values] + (P[te.customer_id.values] * Q[te.product_id.values]).sum(axis=1), 1, 5)
        history.append(rmse(pred))
    return history

h = sgd_mf()
print("test RMSE after 1, 5, 10, 20, 30 epochs:", [round(h[e - 1], 3) for e in (1, 5, 10, 20, 30)])
```
<!--output-->
```text
test RMSE after 1, 5, 10, 20, 30 epochs: [0.998, 0.977, 0.971, 0.972, 0.982]
```

**Reading.** The test RMSE goes down from 0.998 (one epoch) to 0.971 (ten epochs), then **goes back up** (0.972 at twenty, 0.982 at thirty): the model starts to learn the noise of the training ratings. This is overfitting, visible on a curve, and the reason why we stop the training based on the validation set (early stopping).

**Step 3: regularization.**

```python
for lam in (0.0, 0.05, 0.2, 0.5):
    h = sgd_mf(lam=lam, epochs=25)
    print(f"λ = {lam:4}: best test RMSE {min(h):.3f} (epoch {int(np.argmin(h)) + 1}) | at epoch 25: {h[-1]:.3f}")
```
<!--output-->
```text
λ =  0.0: best test RMSE 0.971 (epoch 12) | at epoch 25: 0.984
λ = 0.05: best test RMSE 0.970 (epoch 13) | at epoch 25: 0.976
λ =  0.2: best test RMSE 0.968 (epoch 16) | at epoch 25: 0.971
λ =  0.5: best test RMSE 0.970 (epoch 16) | at epoch 25: 0.971
```

**Reading.** Without regularization, the best RMSE is 0.971 (epoch 12), but it then gets worse (0.984 at epoch 25); with $\lambda=0.2$, it reaches 0.968 and **stays** at 0.971. Regularization stabilizes the learning. But the main result is **negative**: the best factorization (0.968) is level with the bias model alone (0.970). With about 5,500 training ratings for 3,000 customers, the factors bring nothing measurable on top of the biases. This is not a failure of the method: on the **purchases**, where we have 27,687 observations against 6,883 ratings (more than four times as many), the factors clearly help.

> ⚠️ **We read the best epoch and compared the values of $\lambda$ on the test set itself**, to keep the exercise short. This slightly flatters the factorization: in a real project, these choices are made on a separate validation set (section 7.4 of the book). Here it only strengthens the conclusion: even with this advantage, the factors do not clearly beat the biases.

### Application 7.5 — The metrics and their confidence intervals, written by hand

*Sections 7.4.1 and 7.4.2 of the book.* **Goal**: write the ranking metrics for one list, check the result on the example of the book, then compare two methods on the **test set** with a paired confidence interval.

**Step 1: the metrics for one list.**

```python
def list_metrics(recommended, relevant, k=10):
    hits = np.isin(recommended[:k], list(relevant)).astype(float)
    ranks = np.arange(1, k + 1)
    n_rel = len(relevant)
    ap = (hits * np.cumsum(hits) / ranks).sum() / min(n_rel, k)
    dcg = (hits / np.log2(ranks + 1)).sum()
    idcg = (1 / np.log2(np.arange(1, min(n_rel, k) + 1) + 1)).sum()
    return hits.sum() / k, hits.sum() / n_rel, ap, dcg / idcg

print("example of the book (precision, recall, AP, NDCG):", np.round(list_metrics(np.array([7, 3, 9, 1, 4]), {3, 1, 12}, k=5), 4))
r = evaluate(popularity_scores(Rt), Rt, Rv, users)
targets = [set(Rv.indices[Rv.indptr[u]:Rv.indptr[u + 1]]) for u in users[:200]]
mm = np.mean([list_metrics(np.array(l), c) for l, c in zip(r.recommended.iloc[:200], targets)], axis=0)
print("mean of our functions over 200 customers:", mm.round(4))
print("mean of evaluate() over the same ones   :", r.iloc[:200][["precision", "recall", "ap", "ndcg"]].mean().values.round(4))
```
<!--output-->
```text
example of the book (precision, recall, AP, NDCG): [0.4    0.6667 0.3333 0.4982]
mean of our functions over 200 customers: [0.0395 0.2492 0.0934 0.1434]
mean of evaluate() over the same ones   : [0.0395 0.2492 0.0934 0.1434]
```

**Reading.** Our functions reproduce the example of the book (precision 0.4, recall 0.667, AP 0.333, NDCG 0.498) and the same mean as `evaluate()` over 200 customers (precision 0.0395, recall 0.2492, AP 0.0934, NDCG 0.1434).

**Step 2: comparison on the test set with a paired confidence interval.** The models are retrained on the training **and** validation sets, with the hyperparameters chosen on the validation set.

```python
Rtv, T = d["R_trainval"], d["test"]
res_als = evaluate(als_scores(Rtv, k=6, lam=100.0, alpha=8.0, n_iter=10), Rtv, T, users)
res_cust = evaluate(user_neighbor_scores(Rtv, 300), Rtv, T, users)
res_pop = evaluate(popularity_scores(Rtv), Rtv, T, users)
def paired_ci(a, b, col="ndcg"):
    delta = a[col].values - b[col].values
    return round(delta.mean(), 4), np.round(bootstrap_ci(delta), 4)
print("ALS − customer neighbors:", [round(float(v), 4) for v in (paired_ci(res_als, res_cust)[0], *paired_ci(res_als, res_cust)[1])], "(gap, lower bound, upper bound)")
print("ALS − popularity        :", [round(float(v), 4) for v in (paired_ci(res_als, res_pop)[0], *paired_ci(res_als, res_pop)[1])])
print("recall@10: ALS", round(res_als.recall.mean(), 3), "| customer neighbors", round(res_cust.recall.mean(), 3), "| popularity", round(res_pop.recall.mean(), 3))
```
<!--output-->
```text
ALS − customer neighbors: [0.0068, 0.0022, 0.011] (gap, lower bound, upper bound)
ALS − popularity        : [0.042, 0.0357, 0.0481]
recall@10: ALS 0.295 | customer neighbors 0.288 | popularity 0.244
```

**Reading.** On the test set, ALS outdoes popularity by 0.042 of NDCG (interval [0.036, 0.048]) and customer neighbors by 0.0068 (interval [0.002, 0.011], which only just excludes zero), as in the book.

**Step 3: the choice of $k$ for the evaluation.**

```python
S_als, S_pop = als_scores(Rtv, k=6, lam=100.0, alpha=8.0, n_iter=10), popularity_scores(Rtv)
for k_eval in (1, 3, 5, 10, 20):
    a = summary(evaluate(S_als, Rtv, T, users, k=k_eval)); p = summary(evaluate(S_pop, Rtv, T, users, k=k_eval))
    print(f"@{k_eval:<3d} recall ALS {a.recall:.3f} vs popularity {p.recall:.3f} | NDCG ALS {a.ndcg:.3f} vs popularity {p.ndcg:.3f}")
```
<!--output-->
```text
@1   recall ALS 0.060 vs popularity 0.047 | NDCG ALS 0.176 vs popularity 0.142
@3   recall ALS 0.132 vs popularity 0.109 | NDCG ALS 0.155 vs popularity 0.124
@5   recall ALS 0.186 vs popularity 0.153 | NDCG ALS 0.171 vs popularity 0.137
@10  recall ALS 0.295 vs popularity 0.244 | NDCG ALS 0.216 vs popularity 0.174
@20  recall ALS 0.437 vs popularity 0.394 | NDCG ALS 0.265 vs popularity 0.225
```

**Reading.** The **relative** advantage of ALS over popularity melts away as the list gets longer: the ratio of the recalls is 1.28 for $k=1$ (0.060 against 0.047), 1.21 for $k=10$ and 1.11 for $k=20$ (0.437 against 0.394). With a long list, every method ends up finding the popular products. The $k$ of the evaluation should therefore reflect the real use (a banner, a display of five, a scrolling page).

### Application 7.6 — Cold start

*Section 7.4.5 of the book.* **Goal**: redo the new-customer experiment with a "fold-in", add a hybrid that mixes popularity and personalization as long as few purchases are known, then explore variants of the content for a new product.

**Step 1: setting up, "cold" customers and models trained without them.**

```python
rng = np.random.default_rng(21)
Rc = R.tocsr(); n_bought = np.asarray(Rc.sum(axis=1)).ravel()
eligible = np.where(n_bought >= 11)[0]
cold = np.sort(rng.choice(eligible, len(eligible) // 4, replace=False))
R_tr = Rc.tolil(); R_tr[cold, :] = 0; R_tr = R_tr.tocsr(); R_tr.eliminate_zeros()
S_it = cosine_columns(R_tr)                                            # similarities between products
U_f, V_f = implicit_als(R_tr, k=6, lam=100.0, alpha=8.0, n_iter=10, seed=0)
pop_tr = popularity_scores(R_tr)[0]
print(len(eligible), "customers with 11 purchases or more;", len(cold), "simulated as new")
```
<!--output-->
```text
1000 customers with 11 purchases or more; 250 simulated as new
```

**Step 2: the curve, with a hybrid.** We mix the normalized scores: $(1-w)\,\text{popularity}+w\,\text{personalized}$, with $w=m/(m+c)$, which grows with the number $m$ of known purchases ($c=3$).

```python
def normalize(S):
    return S / np.maximum(S.max(axis=1, keepdims=True), 1e-12)

def curve(m, rng_loc):
    L_r, C_r, L_c, C_c = [], [], [], []
    S_p, S_i, S_a, S_h = (np.zeros((3000, 150)) for _ in range(4))
    for u in cold:
        items = rng_loc.permutation(Rc.indices[Rc.indptr[u]:Rc.indptr[u + 1]])
        seen, hidden = items[:m], items[m:]
        L_r += [u] * len(seen); C_r += list(seen); L_c += [u] * len(hidden); C_c += list(hidden)
        S_p[u] = pop_tr
        S_i[u] = S_it[seen].sum(axis=0) if m else pop_tr
        S_a[u] = customer_vector(V_f, seen, lam=100.0, alpha=8.0) @ V_f.T if m else pop_tr
        w = m / (m + 3)
        S_h[u] = (1 - w) * normalize(pop_tr[None, :])[0] + w * normalize(S_a[u][None, :])[0]
    A = sp.csr_matrix((np.ones(len(C_r)), (L_r, C_r)), shape=(3000, 150)); B = sp.csr_matrix((np.ones(len(C_c)), (L_c, C_c)), shape=(3000, 150))
    return [evaluate(S, A, B, cold)["recall"].mean() for S in (S_p, S_i, S_a, S_h)]

res = pd.DataFrame({m: curve(m, np.random.default_rng(100 + m)) for m in (0, 1, 2, 3, 5, 8)}, index=["popularity", "product neighbors", "ALS (fold-in)", "hybrid"]).T
print(res.round(3).to_string())
```
<!--output-->
```text
   popularity  product neighbors  ALS (fold-in)  hybrid
0       0.198              0.198          0.198   0.198
1       0.203              0.204          0.212   0.221
2       0.203              0.226          0.232   0.227
3       0.213              0.259          0.259   0.248
5       0.214              0.259          0.268   0.254
8       0.223              0.290          0.285   0.269
```

**Reading.** With no known purchase, the four methods are level (19.8%). With **one** purchase, the hybrid (22.1%) is ahead of ALS (21.2%) and popularity (20.3%); from **two** purchases on, ALS takes the lead again (23.2% against 22.7%), and at eight purchases it is clearly better than the hybrid (28.5% against 26.9%). The weight $w=m/(m+3)$ is too cautious: it is useful only at the very beginning. These figures differ slightly from those of the book (for example 23.2% instead of 24.0% for ALS at two purchases) because the revealed purchases are drawn with other seeds: with 250 customers, gaps of one point are within the noise.

**Step 3: a new product, which content?** The 26 recent products are removed; we rank them for each customer who bought any of them, from their other purchases.

```python
new_p = np.where(prod.is_new.values == 1)[0]; old_p = np.where(prod.is_new.values == 0)[0]
cat = pd.get_dummies(prod.category, dtype=float).to_numpy()
lp = np.log(prod.price.values); price_z = ((lp - lp.mean()) / lp.std())[:, None]
Rn = Rc[:, new_p].toarray() > 0; Ra = Rc[:, old_p]
targets_u = np.where(Rn.sum(axis=1) >= 1)[0]; Y = Rn[targets_u]

def new_product_scores(F):
    n = np.asarray(Ra.sum(axis=1)).ravel(); n[n == 0] = 1
    P = (Ra @ F[old_p]) / n[:, None]
    P = P / np.maximum(np.linalg.norm(P, axis=1, keepdims=True), 1e-12)
    Fn = F[new_p] / np.maximum(np.linalg.norm(F[new_p], axis=1, keepdims=True), 1e-12)
    return (P @ Fn.T)[targets_u]
```

We then measure, for each customer, the **recall@5** among the 26 recent products and the **AUC** (the probability that a product really bought is ranked above one that was not), and compare four sets of features.

```python
def recall_auc(S, Y, k=5):
    rec, auc = [], []
    for s, y in zip(S, Y):
        rec.append(y[np.argsort(-s, kind="stable")[:k]].sum() / y.sum())
        pos, neg = s[y], s[~y]
        auc.append((pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean() if len(neg) else np.nan)
    return round(np.mean(rec), 3), round(np.nanmean(auc), 3)

variants = {"category only": cat, "price only": price_z, "category + price": np.hstack([cat, price_z]), "category × 2 + price": np.hstack([2 * cat, price_z])}
for name, F in variants.items():
    rec_, auc_ = recall_auc(new_product_scores(F), Y)
    print(f"{name:22s} recall@5 = {float(rec_):.3f} | AUC = {float(auc_):.3f}")
print("chance: recall@5 =", round(5 / 26, 3), "| AUC = 0.5")
```
<!--output-->
```text
category only          recall@5 = 0.296 | AUC = 0.617
price only             recall@5 = 0.150 | AUC = 0.493
category + price       recall@5 = 0.290 | AUC = 0.592
category × 2 + price   recall@5 = 0.307 | AUC = 0.613
chance: recall@5 = 0.192 | AUC = 0.5
```

**Reading.** The category alone finds 29.6% of the purchases (AUC of 0.617) against 19.2% for chance. The **price alone** is worthless: 15.0% (AUC of 0.493), below chance, which is consistent with data where the price is not linked to any taste. Giving more weight to the category (30.7%) improves things slightly, by one point that we could not tell from noise.

### Application 7.7 — Random split versus time split

*Section 7.4.3 of the book.* **Goal**: redo the simulation of the book while varying **the number of products whose popularity changes** between the two periods, and measure how much the random split inflates the results.

```python
def inflation(n_moving, seed=11):
    R1, R2 = drifting_world(n_moving=n_moving, seed=seed)
    Rall = ((R1 + R2) > 0).astype(float).tocsr()
    ds = split(Rall, seed=3, test_share=0.25, val_share=0.0001)
    T2 = (R2 - R2.multiply(R1)).tocsr(); T2.eliminate_zeros()
    us2 = np.where(np.asarray(T2.sum(axis=1)).ravel() >= 1)[0]
    out = {}
    for name, f in (("popularity", popularity_scores), ("ALS", lambda X: als_scores(X, k=4, lam=30.0, alpha=8.0, n_iter=8))):
        rand = summary(evaluate(f(ds["R_trainval"]), ds["R_trainval"], ds["test"], ds["users"])).recall
        time_ = summary(evaluate(f(R1.tocsr()), R1.tocsr(), T2, us2)).recall
        out[name] = (rand, time_, rand / time_)
    return out

rows = []
for nb_ in (0, 10, 30, 60):
    o = inflation(nb_)
    rows.append({"products that change": nb_, **{f"{name} {c}": v for name, t in o.items() for c, v in zip(("random", "time", "ratio"), t)}})
print(pd.DataFrame(rows).round(3).to_string(index=False))
```
<!--output-->
```text
 products that change  popularity random  popularity time  popularity ratio  ALS random  ALS time  ALS ratio
                    0              0.288            0.263             1.097       0.355     0.301      1.182
                   10              0.306            0.216             1.417       0.371     0.281      1.318
                   30              0.328            0.221             1.483       0.398     0.260      1.531
                   60              0.353            0.248             1.425       0.412     0.251      1.644
```

**Reading.** Even **without any change** in popularity, the random split gives results that are higher by 10% (popularity, 0.288 against 0.263) to 18% (ALS, 0.355 against 0.301): this gap does not come from the drift but from the very definition of the two protocols (see solution 7.12). When popularity changes, the ratio climbs to between 1.3 and 1.6: 1.42, 1.48 and 1.43 for popularity with 10, 30 and 60 products that change; 1.32, 1.53 and 1.64 for ALS, which is more sensitive from 30 products on. The ratio for popularity is not monotonic: this is a single simulation, to be read as an order of magnitude.

**Going further.** The "random / time" ratio stays above 1 even without any change in popularity: why? (Hint: in the time split, we test only on products that are **new to the customer**; in the random split, a customer may have, in the training set, purchases from the second period.)

### Application 7.8 — The feedback loop

*Section 7.4.6 of the book.* **Goal**: explore the simulator: how much exploration, what display size, which ranking rule?

**Step 1: exploration and ranking rule.**

```python
def final(eps, rate, display=5, seeds=range(4)):
    mean = np.mean([feedback_loop(eps, rate, display=display, seed=s).iloc[-1][["top5_share", "products_bought", "true_correlation", "best_displayed"]].astype(float).values for s in seeds], axis=0)
    return mean

rows = []
for rate in (False, True):
    for eps in (0.0, 0.05, 0.1, 0.2, 0.5):
        m = final(eps, rate)
        rows.append({"ranking": "purchase rate" if rate else "sales", "exploration": eps, "top 5 share": m[0], "products bought": m[1], "correlation": m[2], "best displayed": m[3]})
print(pd.DataFrame(rows).round(2).to_string(index=False))
```
<!--output-->
```text
      ranking  exploration  top 5 share  products bought  correlation  best displayed
        sales         0.00         0.96            48.00         0.78            0.25
        sales         0.05         0.91            55.75         0.80            0.25
        sales         0.10         0.87            59.25         0.80            0.25
        sales         0.20         0.78            60.00         0.81            0.25
        sales         0.50         0.53            60.00         0.84            0.50
purchase rate         0.00         0.79            46.25         0.99            5.00
purchase rate         0.05         0.83            55.75         0.97            4.75
purchase rate         0.10         0.85            59.25         0.94            5.00
purchase rate         0.20         0.82            60.00         0.95            4.50
purchase rate         0.50         0.66            60.00         0.98            5.00
```

**Reading.** With ranking by **sales**, the display almost never contains the right products (0.25 of the 5 best, 0.5 with 50% exploration) and the correlation with real appeal stays between 0.78 and 0.84; exploration, for its part, spreads the purchases (48 products bought in the last round without exploration, 60 with 20%) and makes the concentration fall (from 96% to 53% of the purchases on five products). With ranking by **purchase rate**, the display contains 4.5 to 5 of the 5 best products and the correlation is 0.94 to 0.99, whatever the exploration. Exploration spreads the sales; it is the **ranking rule** that restores a correct reading of tastes.

**Step 2: the size of the display.**

```python
for v in (3, 5, 10):
    for name, (e, t) in {"sales only": (0.0, False), "purchase rate + 20% random": (0.2, True)}.items():
        m = final(e, t, display=v)
        print(f"display of {v:2d} products, {name:27s}: correlation {float(m[2]):.2f} | best products among the top 5 of the ranking {float(m[3]):.2f}")
```
<!--output-->
```text
display of  3 products, sales only                 : correlation 0.88 | best products among the top 5 of the ranking 2.25
display of  3 products, purchase rate + 20% random : correlation 0.96 | best products among the top 5 of the ranking 4.00
display of  5 products, sales only                 : correlation 0.78 | best products among the top 5 of the ranking 0.25
display of  5 products, purchase rate + 20% random : correlation 0.95 | best products among the top 5 of the ranking 4.50
display of 10 products, sales only                 : correlation 0.65 | best products among the top 5 of the ranking 0.75
display of 10 products, purchase rate + 20% random : correlation 0.96 | best products among the top 5 of the ranking 5.00
```

**Reading.** The larger the display, the more biased the reading of the sales: the correlation with real appeal goes from 0.88 (3 products) to 0.78 (5) then 0.65 (10), because more products benefit from the exposure. Ranking by purchase rate, on the other hand, stays at 0.95 or 0.96 and finds the five best products with a display of ten.

### Application 7.9 — Mixing methods, and diversifying

*Section 7.4.4 of the book.* **Goal**: mix popularity and ALS, then reorder the lists to increase the diversity of the categories, and measure what we gain and what we lose.

**Step 1: mixing the scores.**

```python
def coverage(df):
    return len(np.unique(np.vstack(df["recommended"].values))) / 150

S_pop, S_als = normalize(popularity_scores(Rt)), normalize(als_scores(Rt, k=6, lam=100.0, alpha=8.0, n_iter=10))
rows = []
for w in (0.0, 0.25, 0.5, 0.75, 1.0):
    r = evaluate((1 - w) * S_pop + w * S_als, Rt, Rv, users)
    rows.append({"weight of ALS": w, "NDCG@10": r.ndcg.mean(), "recall@10": r.recall.mean(), "coverage": coverage(r)})
print(pd.DataFrame(rows).round(4).to_string(index=False))
```
<!--output-->
```text
 weight of ALS  NDCG@10  recall@10  coverage
          0.00   0.1431     0.2409    0.1400
          0.25   0.1508     0.2551    0.1467
          0.50   0.1571     0.2658    0.2000
          0.75   0.1645     0.2732    0.2533
          1.00   0.1681     0.2761    0.2800
```

**Reading.** The NDCG increases steadily with the weight of ALS (from 0.143 for popularity to 0.168 for ALS alone), and so does the coverage (from 14% to 28%). On this dataset, **no mixture does better than ALS alone**: the hybrid brings nothing. It would be useful if the personalized model were unstable, for example with very little data.

**Step 2: reordering for diversity.** We build each list greedily from the 30 best candidates: at each step, we subtract $\mu$ from the score of a candidate for each product **already chosen from the same category**.

```python
cat_ = prod.category.values
def diversify(S, mu):
    S2 = np.full_like(S, -1.0)
    for u in users:
        cand = list(np.argsort(-np.where(np.asarray(Rt[u].todense()).ravel() > 0, -np.inf, S[u]))[:30])
        chosen = []
        for rank in range(10):
            pen = [S[u, c] - mu * sum(cat_[c] == cat_[x] for x in chosen) for c in cand]
            c = cand.pop(int(np.argmax(pen))); chosen.append(c); S2[u, c] = 100 - rank
    return S2

S_base = 0.5 * S_pop + 0.5 * S_als
rows = []
for mu in (0.0, 0.05, 0.1, 0.2):
    r = evaluate(diversify(S_base, mu), Rt, Rv, users)
    L = np.vstack(r.recommended.values)
    div = np.mean([np.mean([cat_[a] != cat_[b] for ia, a in enumerate(row) for b in row[ia + 1:]]) for row in L])
    rows.append({"penalty μ": mu, "NDCG@10": r.ndcg.mean(), "recall@10": r.recall.mean(), "diversity": div, "coverage": coverage(r)})
print(pd.DataFrame(rows).round(4).to_string(index=False))
```
<!--output-->
```text
 penalty μ  NDCG@10  recall@10  diversity  coverage
      0.00   0.1571     0.2658     0.7879    0.2000
      0.05   0.1556     0.2641     0.8166    0.1933
      0.10   0.1551     0.2627     0.8208    0.2000
      0.20   0.1543     0.2625     0.8221    0.2000
```

**Reading.** Penalizing repeated categories takes the diversity from 0.788 to 0.822 (+0.034) for a loss of 0.003 of NDCG (0.157 to 0.154) and 0.003 of recall: a low cost for a modest gain. The coverage does not move (0.20), because we reorder only the 30 best candidates: to cover more products, we would have to widen the set of candidates.

## Exercises

### Exercise 7.1 ⭐ — Cosine and Jaccard by hand (section 7.1.4)

We go back to the matrix of 5 customers and 6 products of the book (U1: P1, P2, P4; U2: P1, P3, P4; U3: P2, P3, P4, P5; U4: P1, P2, P6; U5: P1, P3, P4, P5). (a) Compute the cosine and the Jaccard index of products P1 and P2. (b) Among products P1 to P5, which pair has the highest cosine? (c) Why is the cosine of P5 and P6 equal to 0, and what would their Pearson correlation be?

### Exercise 7.2 ⭐ — Popularity and content for a small customer (sections 7.1.5 and 7.1.6)

(a) In the same matrix, which products does popularity recommend to customer U4, and in what order? (b) Four products have the features (cat. A, cat. B, price in tens of dollars): P1 $=(1,0,2)$, P2 $=(1,0,3)$, P3 $=(0,1,2.5)$, P4 $=(1,0,2.5)$. A customer bought P1 and P2. Scale the price (centered and standardized over these four products) and recompute the cosines with P3 and P4. What do you notice compared with the book?

### Exercise 7.3 ⭐⭐ — Why store in sparse format (section 7.1.3)

The shop's matrix has 3,000 rows, 150 columns and 27,687 filled cells. (a) How much memory does it take as a dense array of 8-byte floats, and in sparse CSR format (8 bytes per value, 4 per column index, 4 per row pointer)? (b) Same question for a site with 1 million customers and 10,000 products, with 10 purchases per customer on average.

### Exercise 7.4 ⭐ — Product neighbors for U4 (section 7.2.3)

Still on the same matrix: compute by hand the neighborhood score $\hat s_{uj}=\sum_{i\in I_u}\cos(i,j)$ of customer U4 (who bought P1, P2 and P6) for the candidates P3, P4 and P5. What ranking do you get? Is it identical to that of popularity?

### Exercise 7.5 ⭐⭐ — Shrinkage reverses a ranking (section 7.2.4)

Three pairs of products have as (cosine; co-purchases): $a=(0.9\ ;\ 3)$, $b=(0.5\ ;\ 30)$, $c=(0.7\ ;\ 12)$. (a) Rank them before shrinkage. (b) Apply $\operatorname{sim}'=\operatorname{sim}\times n_{ij}/(n_{ij}+\lambda)$ with $\lambda=10$ and rank them again. (c) For what value of $\lambda$ do pairs $b$ and $c$ swap ranks?

### Exercise 7.6 ⭐⭐ — Predicting a rating with the neighbors (section 7.2.2)

With the ratings table of the book (customers $u_1$ to $u_4$, products A to D), predict the rating of $u_1$ for D keeping only the neighbors with a **positive similarity**. Compare with the prediction obtained with the three neighbors (4.43).

### Exercise 7.7 ⭐⭐ — One ALS step by hand (section 7.3.4)

In the $4\times4$ example of section 7.3.4, we found after the product step $q\approx(1.652\ ;\ 0.715\ ;\ 1.724\ ;\ 1.249)$. With $\lambda=1$, recompute by hand the factor of customer 2 (who rated P1 $=4$ and P4 $=1$), then the factor of customer 1 (P1 $=5$, P2 $=3$, P4 $=1$).

### Exercise 7.8 ⭐⭐⭐ — The computing trick of implicit ALS (section 7.3.5)

Let $C_u$ be the diagonal confidence matrix of customer $u$, with coefficients $c_{ui}=1+\alpha R_{ui}$. (a) Show that $Q^\top C_uQ=Q^\top Q+\alpha\,Q_u^\top Q_u$, where $Q_u$ gathers the rows of $Q$ of the products bought by $u$. (b) Compare the number of operations of the direct calculation and of the trick, as a function of the number of products $m$, the number $d_u$ of purchases of the customer and the number of factors $k$.

### Exercise 7.9 ⭐⭐ — One step of stochastic gradient descent (section 7.3.3)

We have $p_u=(0.5\ ;\ 0.2)$, $q_i=(0.4\ ;\ 0.6)$, a rating $r_{ui}=4$, a learning rate $\gamma=0.1$ and $\lambda=0.02$. Compute the error, then the new values of $p_u$ and $q_i$ (using the old values for both updates), and the new prediction. Did the error go down?

### Exercise 7.10 ⭐ — The five metrics for a list of ten (section 7.4.1)

A list of $k=10$ products has relevance $(1,0,0,1,0,0,0,1,0,0)$; the customer had 4 relevant products in all in the test set. Compute precision@10, recall@10, hit@10, AP@10 and NDCG@10.

### Exercise 7.11 ⭐⭐ — When the metrics disagree (section 7.4.1)

A customer has 3 relevant products. List A of 5 products has relevance $(1,0,0,0,0)$; list B has $(0,0,1,1,1)$. For each one, compute precision@5, recall@5, AP@5 and NDCG@5, as well as "is the first product relevant?". Which list is better? For what use would you choose the other one?

### Exercise 7.12 ⭐⭐⭐ — Without drift, is the random split innocent? (sections 7.4.3 and 7.4.6)

(a) With `drifting_world(n_moving=0)`, compare the recall@10 of popularity under a random split and under a time split. Is the ratio equal to 1? (b) Explain in two sentences the mechanism that remains. (c) In the feedback loop, why does "sales + 20% exploration" not change the number of best products on display?

## Solutions

### Solution 7.1

(a) P1 was bought by U1, U2, U4, U5 ($n_1=4$); P2 by U1, U3, U4 ($n_2=3$); both by U1 and U4 ($n_{12}=2$). Cosine: $2/\sqrt{4\times3}=2/\sqrt{12}\approx0.577$; Jaccard: $2/(4+3-2)=0.4$. (b) We compute all the cosines with $n_{ij}/\sqrt{n_in_j}$; the highest is that of **P3 and P4** ($n_3=3$, $n_4=4$, $n_{34}=3$: $3/\sqrt{12}\approx0.866$). (c) P5 and P6 have no buyer in common, so the dot product is zero. The Pearson correlation, which centers the vectors on their mean, is instead $-0.41$: it reads the absence of common purchases as an **opposition** (the two products are never bought together, although each is bought by other customers). Cosine says "no link", correlation says "negative link"; for recommending, "no link" is the useful reading.

```python
M = np.array([[1, 1, 0, 1, 0, 0], [1, 0, 1, 1, 0, 0], [0, 1, 1, 1, 1, 0], [1, 1, 0, 0, 0, 1], [1, 0, 1, 1, 1, 0]], float)
n = M.sum(axis=0); cos = (M.T @ M) / np.sqrt(np.outer(n, n)); np.fill_diagonal(cos, 0)
print("cos(P1,P2) =", cos[0, 1].round(3), "| Jaccard =", (M[:, 0] @ M[:, 1]) / (n[0] + n[1] - M[:, 0] @ M[:, 1]))
i, j = np.unravel_index(cos[:5, :5].argmax(), (5, 5)); print("closest pair among P1..P5:", i + 1, j + 1, cos[i, j].round(3))
print("Pearson correlation P5-P6:", np.corrcoef(M[:, 4], M[:, 5])[0, 1].round(3))
```
<!--output-->
```text
cos(P1,P2) = 0.577 | Jaccard = 0.4
closest pair among P1..P5: 3 4 0.866
Pearson correlation P5-P6: -0.408
```

### Solution 7.2

(a) U4 bought P1, P2, P6; that leaves P3 (3 buyers), P4 (4) and P5 (2). So popularity recommends **P4, then P3, then P5**. (b) Prices in tens of dollars: $(2;\,3;\,2.5;\,2.5)$, mean $2.5$, variance $(0.25+0.25+0+0)/4=0.125$ and standard deviation $\sqrt{0.125}\approx0.354$; standardized prices: $(-1.414;\ +1.414;\ 0;\ 0)$. The vectors become P1 $=(1,0,-1.414)$, P2 $=(1,0,+1.414)$, P3 $=(0,1,0)$, P4 $=(1,0,0)$. Customer profile: $(1,0,0)$. Cosine with P4: $1$; with P3: $0$. **Scaling has restored the hierarchy**: without it, P3 got 0.862 (the price dominated); with it, a product from another category no longer has any resemblance to the profile.

```python
price = np.array([2, 3, 2.5, 2.5]); z = (price - price.mean()) / price.std()
F = np.array([[1, 0, z[0]], [1, 0, z[1]], [0, 1, z[2]], [1, 0, z[3]]]); profile = F[:2].mean(axis=0)
c = lambda a, b: a @ b / (np.linalg.norm(a) * np.linalg.norm(b))
print("standardized prices:", z.round(3), "| profile:", profile.round(3), "| cos P3 =", round(c(profile, F[2]), 3), "| cos P4 =", round(c(profile, F[3]), 3))
```
<!--output-->
```text
standardized prices: [-1.414  1.414  0.     0.   ] | profile: [1. 0. 0.] | cos P3 = 0.0 | cos P4 = 1.0
```

### Solution 7.3

(a) Dense: $3{,}000\times150\times8=3.6$ MB. CSR: $27{,}687\times(8+4)+3{,}001\times4\approx344$ kB, that is, about **10 times less**. (b) Dense: $10^6\times10^4\times8=80$ GB (impossible to keep in memory). Sparse: $10^7$ purchases $\times12$ bytes $\approx124$ MB (with the row pointers), a ratio of **more than 600**. The gain grows with the **sparsity** of the matrix: with 0.1% of the cells filled, we store only what exists.

```python
dense = 3000 * 150 * 8; sparse = 27687 * 12 + 3001 * 4
print("shop: dense", dense / 1e6, "MB | sparse", round(sparse / 1e3), "kB | ratio", round(dense / sparse, 1))
dense2 = 1e6 * 1e4 * 8; sparse2 = 1e6 * 10 * 12 + (1e6 + 1) * 4
print("large site: dense", dense2 / 1e9, "GB | sparse", round(sparse2 / 1e6), "MB | ratio", round(dense2 / sparse2))
```
<!--output-->
```text
shop: dense 3.6 MB | sparse 344 kB | ratio 10.5
large site: dense 80.0 GB | sparse 124 MB | ratio 645
```

### Solution 7.4

U4 bought P1, P2, P6. With the cosines of the book: for **P3**, $\cos(\text{P3},\text{P1})=2/\sqrt{12}=0.577$, $\cos(\text{P3},\text{P2})=1/\sqrt9=0.333$, $\cos(\text{P3},\text{P6})=0$: score $0.911$. For **P4**: $\cos(\text{P4},\text{P1})=3/\sqrt{16}=0.75$, $\cos(\text{P4},\text{P2})=2/\sqrt{12}=0.577$, $\cos(\text{P4},\text{P6})=0$: score $1.327$. For **P5**: $1/\sqrt8=0.354$, $1/\sqrt6=0.408$, $0$: score $0.762$. The ranking is **P4, P3, P5**, identical to that of popularity on this small table (personalization shows only on more varied histories).

```python
S = (M.T @ M) / np.sqrt(np.outer(M.sum(axis=0), M.sum(axis=0))); np.fill_diagonal(S, 0)
sc = M[3] @ S
print("scores of U4 for P3, P4, P5:", sc[[2, 3, 4]].round(3))
```
<!--output-->
```text
scores of U4 for P3, P4, P5: [0.911 1.327 0.762]
```

### Solution 7.5

(a) Before shrinkage: $a\,(0.9)>c\,(0.7)>b\,(0.5)$. (b) With $\lambda=10$: $a'=0.9\times\frac3{13}\approx0.208$; $b'=0.5\times\frac{30}{40}=0.375$; $c'=0.7\times\frac{12}{22}\approx0.382$. New ranking: $c>b>a$: pair $a$, based on 3 co-purchases, goes **from first to last** place. (c) $b$ and $c$ swap ranks when $0.5\,\frac{30}{30+\lambda}=0.7\,\frac{12}{12+\lambda}$, that is, $15(12+\lambda)=8.4(30+\lambda)$, so $6.6\,\lambda=72$ and $\lambda\approx10.9$: for $\lambda<10.9$ it is $c$ that is ahead, beyond that it is $b$ (the more reliable one).

```python
pairs = {"a": (0.9, 3), "b": (0.5, 30), "c": (0.7, 12)}
for lam in (0, 10, 10.909, 20):
    print(f"λ = {lam:6}:", {k: round(s * n / (n + lam), 3) for k, (s, n) in pairs.items()})
```
<!--output-->
```text
λ =      0: {'a': 0.9, 'b': 0.5, 'c': 0.7}
λ =     10: {'a': 0.208, 'b': 0.375, 'c': 0.382}
λ = 10.909: {'a': 0.194, 'b': 0.367, 'c': 0.367}
λ =     20: {'a': 0.117, 'b': 0.3, 'c': 0.262}
```

### Solution 7.6

The neighbors with a positive similarity are $u_2$ ($0.653$, gap $+0.25$) and $u_4$ ($0.816$, gap $+0.5$). Prediction: $4+\dfrac{0.653\times0.25+0.816\times0.5}{0.653+0.816}=4+\dfrac{0.571}{1.469}\approx4.39$, against 4.43 with the neighbor of negative similarity. The difference is small here, but the reasoning is safer: we do not use the fragile assumption "they don't like what I like, so I will like what they hate".

```python
ratings = np.array([[5, 3, 4, np.nan], [4, 2, 5, 4], [2, 5, 1, 2], [5, 4, 4, 5]]); means = np.nanmean(ratings, axis=1); cent = ratings - means[:, None]
sims = np.array([cent[0, :3] @ cent[v, :3] / (np.linalg.norm(cent[0, :3]) * np.linalg.norm(cent[v, :3])) for v in (1, 2, 3)])
gaps = cent[1:, 3]; pos = sims > 0
print("similarities:", sims.round(3), "| prediction (3 neighbors):", round(means[0] + (sims * gaps).sum() / np.abs(sims).sum(), 3), "| (positive neighbors):", round(means[0] + (sims[pos] * gaps[pos]).sum() / sims[pos].sum(), 3))
```
<!--output-->
```text
similarities: [ 0.653 -0.717  0.816] | prediction (3 neighbors): 4.425 | (positive neighbors): 4.389
```

### Solution 7.7

Customer 2: $p_2=\dfrac{4\times1.652+1\times1.249}{1.652^2+1.249^2+1}=\dfrac{7.857}{5.289}\approx1.486$.

Customer 1: $p_1=\dfrac{5\times1.652+3\times0.715+1\times1.249}{1.652^2+0.715^2+1.249^2+1}=\dfrac{11.654}{5.800}\approx2.009$. We recover exactly the values of the second pass in the book.

```python
q = np.array([1.652, 0.715, 1.724, 1.249])
print("customer 2:", round((4 * q[0] + 1 * q[3]) / (q[0] ** 2 + q[3] ** 2 + 1), 3), "| customer 1:", round((5 * q[0] + 3 * q[1] + 1 * q[3]) / (q[0] ** 2 + q[1] ** 2 + q[3] ** 2 + 1), 3))
```
<!--output-->
```text
customer 2: 1.486 | customer 1: 2.009
```

### Solution 7.8

(a) $C_u=I+\alpha\,\operatorname{diag}(R_u)$, where $\operatorname{diag}(R_u)$ is the diagonal matrix of the customer's purchases. So $Q^\top C_uQ=Q^\top Q+\alpha\,Q^\top\operatorname{diag}(R_u)\,Q$. Now $\operatorname{diag}(R_u)$ keeps only the rows of $Q$ that correspond to the products bought: $Q^\top\operatorname{diag}(R_u)Q=Q_u^\top Q_u$. Hence the result. (b) The direct calculation of $Q^\top C_uQ$ costs $O(mk^2)$ for each customer. The trick computes $Q^\top Q$ **once for all** customers ($O(mk^2)$ in total) and adds $\alpha Q_u^\top Q_u$, which costs $O(d_uk^2)$; it remains to solve a $k\times k$ system ($O(k^3)$). The cost per customer goes from $O(mk^2+k^3)$ to $O(d_uk^2+k^3)$: with $m=150$, $d_u\approx9$ and $k=6$, this is a factor of about 17 on the first term, and much more with a large catalog.

```python
rng = np.random.default_rng(0); Q = rng.standard_normal((150, 6)); bought = rng.random(150) < 0.06; alpha = 8.0
direct = Q.T @ np.diag(1 + alpha * bought) @ Q
trick = Q.T @ Q + alpha * Q[bought].T @ Q[bought]
print("identical:", np.allclose(direct, trick), "| products bought:", int(bought.sum()))
```
<!--output-->
```text
identical: True | products bought: 8
```

### Solution 7.9

Prediction: $\hat r=0.5\times0.4+0.2\times0.6=0.32$; error $e=4-0.32=3.68$. Updates (with the old values):

- $p_1=0.5+0.1\,(3.68\times0.4-0.02\times0.5)=0.6462$;
- $p_2=0.2+0.1\,(3.68\times0.6-0.02\times0.2)=0.4204$;
- $q_1=0.4+0.1\,(3.68\times0.5-0.02\times0.4)=0.5832$;
- $q_2=0.6+0.1\,(3.68\times0.2-0.02\times0.6)=0.6724$.

New prediction: $0.6462\times0.5832+0.4204\times0.6724\approx0.660$, that is, an error of $3.34$: **it went down** (from 3.68 to 3.34), as gradient descent intends.

```python
p = np.array([0.5, 0.2]); q = np.array([0.4, 0.6]); r, g, lam = 4.0, 0.1, 0.02
e = r - p @ q; p2 = p + g * (e * q - lam * p); q2 = q + g * (e * p - lam * q)
print("error", round(e, 3), "| p", p2.round(4), "| q", q2.round(4), "| new prediction", round(p2 @ q2, 4), "| new error", round(r - p2 @ q2, 3))
```
<!--output-->
```text
error 3.68 | p [0.6462 0.4204] | q [0.5832 0.6724] | new prediction 0.6595 | new error 3.34
```

### Solution 7.10

Positions of the hits: ranks 1, 4 and 8. Precision@10 $=3/10=0.3$; recall@10 $=3/4=0.75$; hit@10 $=1$. AP@10 $=\dfrac{1/1+2/4+3/8}{\min(4,10)}=\dfrac{1.875}{4}\approx0.469$. DCG $=1+\dfrac1{\log_25}+\dfrac1{\log_29}=1+0.431+0.315=1.746$; IDCG (4 relevant products at ranks 1 to 4) $=1+0.631+0.5+0.431=2.562$; NDCG $\approx0.682$.

```python
print(np.round(list_metrics(np.array([0, 1, 2, 3, 4, 5, 6, 7, 8, 9]), {0, 3, 7, 100}, k=10), 4))
```
<!--output-->
```text
[0.3    0.75   0.4688 0.6817]
```

### Solution 7.11

| | Precision@5 | Recall@5 | AP@5 | NDCG@5 | 1st product relevant? |
|---|---|---|---|---|---|
| List A $(1,0,0,0,0)$ | 0.2 | 0.333 | 0.333 | 0.469 | **yes** |
| List B $(0,0,1,1,1)$ | 0.6 | 1 | 0.478 | 0.618 | no |

List B is better on the four "list" metrics: it finds everything the customer wanted. List A is better only on "is the first product relevant?". If we show only **one** product (a banner), A is preferable; if we show a display of five, B is better. The choice of metric must therefore follow the use.

```python
rg = np.arange(1, 6); idcg = (1 / np.log2(np.arange(1, 4) + 1)).sum()
for name, rel in (("A", [1, 0, 0, 0, 0]), ("B", [0, 0, 1, 1, 1])):
    hits = np.array(rel, float)
    ap = (hits * np.cumsum(hits) / rg).sum() / 3; ndcg = (hits / np.log2(rg + 1)).sum() / idcg
    print(name, "precision", hits.sum() / 5, "| recall", round(hits.sum() / 3, 3), "| AP", round(ap, 3), "| NDCG", round(ndcg, 3))
```
<!--output-->
```text
A precision 0.2 | recall 0.333 | AP 0.333 | NDCG 0.469
B precision 0.6 | recall 1.0 | AP 0.478 | NDCG 0.618
```

### Solution 7.12

(a) **No**: without any change in popularity, the ratio is about **1.10** for popularity (0.288 against 0.263) and **1.18** for ALS (0.355 against 0.301). (b) The two protocols do not ask the same question. In the time split, we test only on products **that the customer had not bought** in the first period: this is a harder task. In the random split, the customer keeps in their training set purchases from the same period as those we hide, and a product bought in both periods can be "found". The drift adds to this gap in definition and takes it from 1.1 to about 1.5. (c) Adding exploration (20% of products drawn at random) uncovers more products (60 products bought in the last round instead of 48), but the number of best products on display stays at 0.25 out of 5: ranking by **sales** still confuses "bought" with "shown", and the products that happened to be displayed more keep an advantage. Only a ranking that divides by the **exposures** (the purchase rate) corrects the reading.

```python
o = inflation(0)
for name, t in o.items():
    print(f"{name:11s} random {float(t[0]):.3f} | time {float(t[1]):.3f} | ratio {float(t[2]):.2f}")
```
<!--output-->
```text
popularity  random 0.288 | time 0.263 | ratio 1.10
ALS         random 0.355 | time 0.301 | ratio 1.18
```


---

# Chapter 8: ➕ Semi-Supervised and Active Learning — exercises and applications

> 🧭 This workbook chapter goes with chapter 8 of the book (semi-supervised and active learning). You will find **eight guided applications**, where you write by hand what the book only showed (learning curves, self-training, label propagation, co-training, the active loop, the committee, sampling bias, cost), then **twelve exercises** with solutions. The data are the two datasets of the book: the **handwritten digits** (real, `load_digits`) and the **customers of the shop** (simulated, `data/customers_ml.csv`).

## Setup

The loading of the two datasets (training pool and test set, standardized features for the customers) is in `build/tools_ch08.py`. The rest, that is, everything interesting, is written here, by hand.

```python
import sys
sys.path.insert(0, "build")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
import tools_ch08 as o                               # load_digits_split, load_churn, draw_labels...

Xp, Xt, yp, yt = o.load_digits_split()               # digits: pool (1,347 images) and test (450)
Xc, Xct, yc, yct = o.load_churn()                    # customers: pool (9,000) and test (3,000)
print("digits", Xp.shape, Xt.shape, "| customers", Xc.shape, Xct.shape, "| churn rate", round(yc.mean(), 3))
```
<!--output-->
```text
digits (1347, 64) (450, 64) | customers (9000, 49) (3000, 49) | churn rate 0.14
```

## Applications

### Application 8.1 — The learning curve by label budget

**Goal.** Build the baseline curve of the book (section 8.1.5) and measure how misleading a single draw is.

**Step 1: a single draw of 10 labels.** Choose 10 images at random, train, measure on the test set.

```python
rng = np.random.default_rng(0)
idx = rng.choice(len(Xp), 10, replace=False)
model = LogisticRegression(max_iter=2000).fit(Xp[idx], yp[idx])
print("classes present among the 10 labels:", len(set(yp[idx])), "out of 10 | accuracy on the test set:", round(model.score(Xt, yt), 3))
```
<!--output-->
```text
classes present among the 10 labels: 8 out of 10 | accuracy on the test set: 0.398
```

**Step 2: repeat the draw.** For each budget, 10 independent draws (seeds 100 to 109). Keep the mean, the standard deviation, the minimum and the maximum.

```python
budgets = [10, 20, 50, 100, 200, 400]
rows = []
for nl in budgets:
    scores = []
    for s in range(10):
        i = np.random.default_rng(100 + s).choice(len(Xp), nl, replace=False)
        scores.append(LogisticRegression(max_iter=2000).fit(Xp[i], yp[i]).score(Xt, yt))
    rows.append((nl, np.mean(scores), np.std(scores), np.min(scores), np.max(scores)))
tab = pd.DataFrame(rows, columns=["labels", "mean", "std", "min", "max"]).round(3)
print(tab.to_string(index=False))
```
<!--output-->
```text
 labels  mean   std   min   max
     10 0.429 0.082 0.331 0.571
     20 0.577 0.056 0.489 0.651
     50 0.782 0.042 0.729 0.844
    100 0.874 0.010 0.856 0.891
    200 0.927 0.008 0.913 0.940
    400 0.947 0.009 0.933 0.960
```

**Step 3: how many draws are needed?** The standard error of the mean of $n$ draws is $\sigma/\sqrt n$. With 10 labels and the standard deviation observed, how many draws are needed to know the mean to within ± 0.01 (one standard error)?

```python
sigma10 = tab.loc[tab["labels"] == 10, "std"].iloc[0]
print("standard deviation with 10 labels:", sigma10, "| standard error of the mean of 10 draws:", round(sigma10 / np.sqrt(10), 3))
print("draws needed for a standard error of 0.01:", int(np.ceil((sigma10 / 0.01) ** 2)))
```
<!--output-->
```text
standard deviation with 10 labels: 0.082 | standard error of the mean of 10 draws: 0.026
draws needed for a standard error of 0.01: 68
```

**Going further.** Redo the curve with another model, for example the 3 nearest neighbors, and compare: does the baseline method change the shape of the curve?

```python
from sklearn.neighbors import KNeighborsClassifier
rows = []
for nl in (10, 20, 50, 100, 200):
    sc_lr, sc_knn = [], []
    for s in range(10):
        i = np.random.default_rng(100 + s).choice(len(Xp), nl, replace=False)
        sc_lr.append(LogisticRegression(max_iter=2000).fit(Xp[i], yp[i]).score(Xt, yt))
        sc_knn.append(KNeighborsClassifier(3).fit(Xp[i], yp[i]).score(Xt, yt))
    rows.append((nl, np.mean(sc_lr), np.mean(sc_knn)))
print(pd.DataFrame(rows, columns=["labels", "logistic", "3 neighbors"]).round(3).to_string(index=False))
```
<!--output-->
```text
 labels  logistic  3 neighbors
     10     0.429        0.312
     20     0.577        0.502
     50     0.782        0.764
    100     0.874        0.866
    200     0.927        0.930
```

### Application 8.2 — Self-training: write the loop, look at the pseudo-labels

**Goal.** Write the algorithm of section 8.2.1 without `SelfTrainingClassifier`, then look, round by round, at **how many** pseudo-labels are added and **what share is correct**.

**Step 1: the loop.** In each round: train on the labeled points, predict the unlabeled ones, add those whose confidence exceeds the threshold. We keep a record of the accuracy of the pseudo-labels, which we can compute because we know the true labels (`yp`): in a real study, this would be impossible.

```python
def self_training(X, y_part, y_true, threshold=0.9, rounds=10):
    y = y_part.copy()
    log = []
    for t in range(1, rounds + 1):
        lab = y != -1
        model = LogisticRegression(max_iter=2000).fit(X[lab], y[lab])
        free = np.where(~lab)[0]
        P = model.predict_proba(X[free])
        sure = P.max(axis=1) >= threshold
        if not sure.any():
            break
        added = free[sure]
        y[added] = model.classes_[P[sure].argmax(axis=1)]
        log.append((t, len(added), (y[added] == y_true[added]).mean()))
    return LogisticRegression(max_iter=2000).fit(X[y != -1], y[y != -1]), log
```

**Step 2: one draw of 50 labels, threshold 0.7.** (At the 0.9 threshold, this draw contains no point that is sure enough: the loop would add nothing. The 0.7 threshold lets us see the mechanism at work.)

```python
rng = np.random.default_rng(100)
idx = rng.choice(len(Xp), 50, replace=False)
y_part = np.full(len(Xp), -1)
y_part[idx] = yp[idx]
auto_model, log = self_training(Xp, y_part, yp, threshold=0.7)
alone = LogisticRegression(max_iter=2000).fit(Xp[idx], yp[idx])
print(pd.DataFrame(log, columns=["round", "pseudo-labels added", "share correct"]).round(3).to_string(index=False))
print("test accuracy: self-training", round(auto_model.score(Xt, yt), 3), "| supervised alone", round(alone.score(Xt, yt), 3))
```
<!--output-->
```text
 round  pseudo-labels added  share correct
     1                  216          1.000
     2                  402          0.978
     3                  234          0.889
     4                  120          0.550
     5                   80          0.338
     6                   43          0.326
     7                   20          0.650
     8                   10          0.800
     9                    9          1.000
    10                    8          0.875
test accuracy: self-training 0.802 | supervised alone 0.831
```

**Step 3: check against scikit-learn, then sweep the threshold over 10 draws.**

```python
from sklearn.semi_supervised import SelfTrainingClassifier
rows = []
for threshold in (0.7, 0.8, 0.9, 0.95):
    mine, sk, ba = [], [], []
    for s in range(10):
        i = np.random.default_rng(100 + s).choice(len(Xp), 50, replace=False)
        yp_ = np.full(len(Xp), -1); yp_[i] = yp[i]
        mine.append(self_training(Xp, yp_, yp, threshold)[0].score(Xt, yt))
        sk.append(SelfTrainingClassifier(LogisticRegression(max_iter=2000), threshold=threshold).fit(Xp, yp_).score(Xt, yt))
        ba.append(LogisticRegression(max_iter=2000).fit(Xp[i], yp[i]).score(Xt, yt))
    rows.append((threshold, np.mean(mine), np.mean(sk), np.mean(ba)))
print(pd.DataFrame(rows, columns=["threshold", "my loop", "scikit-learn", "supervised alone"]).round(3).to_string(index=False))
```
<!--output-->
```text
 threshold  my loop  scikit-learn  supervised alone
      0.70    0.698         0.698             0.782
      0.80    0.593         0.593             0.782
      0.90    0.706         0.706             0.782
      0.95    0.781         0.781             0.782
```

**Reading the results.** The log tells the story in two acts. In the **first two rounds**, the loop adds 216 then 402 pseudo-labels, **100% then 98% correct**: these are the easy cases, very far from the boundary. But from the **fourth round** on, the added points are only 55% correct, then 34% and 33% in rounds 5 and 6: the loop keeps adding points that it misclassifies, and they become training data. The final model (0.802) is **worse** than the supervised model alone (0.831). This is the confirmation bias of section 8.2.2. In the threshold sweep, **my loop and that of scikit-learn give exactly the same accuracies** (0.698, 0.593, 0.706, 0.781) and none of them beats the supervised model alone (0.782 on average): the 0.95 threshold catches up with it only because it adds almost nothing.

### Application 8.3 — Label propagation, from the graph to the closed form

**Goal.** Compute $F^*=(1-\alpha)(I-\alpha S)^{-1}Y$ (section 8.2.4) on a nearest-neighbor graph, check that it agrees with `LabelSpreading`, and **see** why too small a number of neighbors is catastrophic.

**Step 1: the closed form on a neighborhood graph.**

```python
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from sklearn.neighbors import kneighbors_graph

def propagation(X, y_part, k=7, alpha=0.2, n_classes=10):
    W = kneighbors_graph(X, k, mode="connectivity", include_self=False)
    W = ((W + W.T) > 0).astype(float)                       # symmetric graph
    d = np.asarray(W.sum(axis=1)).ravel()
    S = sp.diags(1 / np.sqrt(d)) @ W @ sp.diags(1 / np.sqrt(d))
    Y = np.zeros((len(X), n_classes))
    lab = y_part != -1
    Y[lab, y_part[lab]] = 1
    return spsolve((sp.eye(len(X)) - alpha * S).tocsc(), (1 - alpha) * Y), W
```

**Step 2: compare with scikit-learn.** Same draw of 50 labels as in the previous application.

```python
from sklearn.semi_supervised import LabelSpreading
F, W = propagation(Xp, y_part, k=7, alpha=0.2)
my_class = F.argmax(axis=1)
sk = LabelSpreading(kernel="knn", n_neighbors=7, alpha=0.2, max_iter=200).fit(Xp, y_part)
free = y_part == -1
print("accuracy on the unlabeled points: my solution", round((my_class[free] == yp[free]).mean(), 3),
      "| scikit-learn", round((sk.transduction_[free] == yp[free]).mean(), 3))
print("agreement between the two on the classes:", round((my_class == sk.transduction_).mean(), 3))
```
<!--output-->
```text
accuracy on the unlabeled points: my solution 0.928 | scikit-learn 0.925
agreement between the two on the classes: 0.932
```

**Step 3: is the graph connected?** A graph in several pieces has islands that the labels never reach. We count the connected components, and those that contain **no** label.

```python
from scipy.sparse.csgraph import connected_components
rows = []
for k in (3, 5, 7, 15):
    F_k, W_k = propagation(Xp, y_part, k=k)
    n_comp, comp = connected_components(W_k, directed=False)
    without_label = sum(1 for c in range(n_comp) if not (y_part[comp == c] != -1).any())
    acc = (F_k.argmax(axis=1)[free] == yp[free]).mean()
    rows.append((k, n_comp, without_label, int((~np.isin(comp, np.unique(comp[y_part != -1]))).sum()), acc))
print(pd.DataFrame(rows, columns=["k", "components", "without a label", "points not reached", "accuracy (unlabeled)"]).round(3).to_string(index=False))
```
<!--output-->
```text
 k  components  without a label  points not reached  accuracy (unlabeled)
 3           2                0                   0                 0.915
 5           2                0                   0                 0.922
 7           1                0                   0                 0.928
15           1                0                   0                 0.924
```

**Reading the results.** Our closed form and `LabelSpreading` agree on 93% of the classes and give similar accuracies on the unlabeled points (0.928 against 0.925). The difference comes from the **graph**: ours is symmetrized, that of scikit-learn is not (it also counts each point among its own $k$ neighbors). This changes everything for small $k$: our graph is **connected from $k=7$** (a single component), and even at $k=3$ or $k=5$ it has only two components, **both containing labels** (none without a label, no point left unreached). As a result, with 50 labels, our implementation reaches **0.915 already at $k=3$**. The collapse of `LabelSpreading` at $k=3$ (0.29 with 20 labels, section 8.2.5 of the book) is therefore due to the **directed** graph of scikit-learn, where 86% of the points receive no score, and not to a lack of neighbors in itself. **Lesson: symmetrize the graph**, or take $k\ge7$.

### Application 8.4 — Co-training: an instructive attempt

**Goal.** Test the co-training of section 8.2.3 on two "views" of a digit, the top half and the bottom half of the image, and see that the **assumptions** of the method are not met.

**Step 1: the two views, and what each is worth.** An 8 × 8 image is stored as 64 pixels; the first 32 are the 4 rows at the top, the next 32 those at the bottom. With 100 labels, what is each half worth on its own? And the two together?

```python
view1, view2 = slice(0, 32), slice(32, 64)
rng = np.random.default_rng(100)
idx = rng.choice(len(Xp), 100, replace=False)
a1 = LogisticRegression(max_iter=2000).fit(Xp[idx][:, view1], yp[idx]).score(Xt[:, view1], yt)
a2 = LogisticRegression(max_iter=2000).fit(Xp[idx][:, view2], yp[idx]).score(Xt[:, view2], yt)
a12 = LogisticRegression(max_iter=2000).fit(Xp[idx], yp[idx]).score(Xt, yt)
print("top half alone:", round(a1, 3), "| bottom half alone:", round(a2, 3), "| whole image:", round(a12, 3))
```
<!--output-->
```text
top half alone: 0.72 | bottom half alone: 0.722 | whole image: 0.864
```

**Step 2: the co-training loop.** In each round, each model labels the 10 unlabeled points it is most sure of, and these labels are added to the **shared** set. The final prediction multiplies the probabilities of the two models.

```python
def co_training(X, idx, y, rounds=10, add=10):
    labels = {int(i): int(y[i]) for i in idx}
    for _ in range(rounds):
        for v in (view1, view2):
            L = np.array(sorted(labels))
            m = LogisticRegression(max_iter=2000).fit(X[L][:, v], [labels[i] for i in L])
            U = np.array([i for i in range(len(X)) if i not in labels])
            P = m.predict_proba(X[U][:, v])
            best = np.argsort(-P.max(axis=1))[:add]
            for j in best:
                labels[int(U[j])] = int(m.classes_[P[j].argmax()])
    return labels

labels = co_training(Xp, idx[:30], yp)                # we start from 30 labels only
added = [i for i in labels if i not in set(idx[:30])]
print("pseudo-labels added:", len(added), "| share correct:", round(np.mean([labels[i] == yp[i] for i in added]), 3))
```
<!--output-->
```text
pseudo-labels added: 200 | share correct: 0.305
```

**Step 3: the final effect.**

```python
L = np.array(sorted(labels))
yl = np.array([labels[i] for i in L])
m1 = LogisticRegression(max_iter=2000).fit(Xp[L][:, view1], yl)
m2 = LogisticRegression(max_iter=2000).fit(Xp[L][:, view2], yl)
pred = m1.classes_[(m1.predict_proba(Xt[:, view1]) * m2.predict_proba(Xt[:, view2])).argmax(axis=1)]
base = LogisticRegression(max_iter=2000).fit(Xp[idx[:30]], yp[idx[:30]]).score(Xt, yt)
print("test accuracy: co-training", round((pred == yt).mean(), 3), "| supervised alone with the same 30 labels", round(base, 3))
```
<!--output-->
```text
test accuracy: co-training 0.376 | supervised alone with the same 30 labels 0.671
```

**Reading the results.** Each half of the image, with 100 labels, gives an accuracy of about **0.72**, against **0.86** for the whole image: each view is **informative but insufficient**. With only 30 labels, it is worse: the pseudo-labels added (200) are correct in only **30.5%** of cases, and co-training ends up at **0.376**, against **0.671** for the supervised model alone. Three reasons: (1) no view is **sufficient** on its own; (2) the two views are not **independent given the class**: they describe the same pen stroke, and when one is wrong, the other is often wrong in the same way, instead of correcting it; (3) 200 pseudo-labels that are 30% correct **drown** the 30 true labels. The assumptions of section 8.2.3 are conditions, not details.

### Application 8.5 — When graphs fail: what if we chose the features better?

**Goal.** Take up the diagnostic of section 8.2.6 (homophily) on the customers, and test an idea: build the graph not on the 49 features, but on **six** behavioral features.

**Step 1: homophily by set of features.**

```python
from sklearn.neighbors import NearestNeighbors
c = pd.read_csv("data/customers_ml.csv")
columns = ["recency_days", "orders_12m", "average_satisfaction", "support_tickets_12m", "returns_12m", "promo_share"]
X6 = c[columns].copy()
X6["average_satisfaction"] = X6["average_satisfaction"].fillna(X6["average_satisfaction"].median())
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
A6, B6, a6, b6 = train_test_split(X6.to_numpy(), c["churn_90d"].to_numpy(), test_size=0.25, random_state=0, stratify=c["churn_90d"])
A6 = StandardScaler().fit(A6).transform(A6)

def homophily(X, y, k=7):
    neighbors = NearestNeighbors(n_neighbors=k + 1).fit(X).kneighbors(X, return_distance=False)[:, 1:]
    return (y[neighbors] == y[:, None]).mean(), y[neighbors[y == 1]].mean()

for name, (X_, y_) in {"49 features": (Xc, yc), "6 behavioral features": (A6, a6)}.items():
    h, h1 = homophily(X_, y_)
    print(f"{name:22s} neighbors with the same label: {h:.3f} | among the churners, neighbors who churn: {h1:.3f}")
```
<!--output-->
```text
49 features            neighbors with the same label: 0.805 | among the churners, neighbors who churn: 0.269
6 behavioral features  neighbors with the same label: 0.822 | among the churners, neighbors who churn: 0.358
```

**Step 2: propagation on these two graphs.** Same protocol as in the book (labels drawn in proportion to the churn rate; AUC on the unlabeled customers reached), 6 draws.

```python
from sklearn.semi_supervised import LabelSpreading
from sklearn.metrics import roc_auc_score

def auc_propagation(X, y, nl, seeds=6):
    res = []
    for s in range(seeds):
        e = o.draw_labels(y, nl, np.random.default_rng(10 + s), stratified=True)
        y_p = np.full(len(X), -1); y_p[e] = y[e]
        D = LabelSpreading(kernel="knn", n_neighbors=10, alpha=0.2, max_iter=100).fit(X, y_p).label_distributions_
        z = D.sum(axis=1)
        ok = (y_p == -1) & (z > 0)
        sup = LogisticRegression(max_iter=2000).fit(X[e], y[e]).predict_proba(X[ok])[:, 1]
        res.append((roc_auc_score(y[ok], D[ok, 1] / z[ok]), roc_auc_score(y[ok], sup)))
    return np.mean(res, axis=0)

for nl in (100, 300):
    for name, (X_, y_) in {"49 features": (Xc, yc), "6 features": (A6, a6)}.items():
        p, s_ = auc_propagation(X_, y_, nl)
        print(f"{nl:3d} labels, graph on {name:11s}: AUC propagation {p:.3f} | AUC supervised (same points) {s_:.3f}")
```
<!--output-->
```text
100 labels, graph on 49 features: AUC propagation 0.527 | AUC supervised (same points) 0.727
100 labels, graph on 6 features : AUC propagation 0.646 | AUC supervised (same points) 0.782
300 labels, graph on 49 features: AUC propagation 0.577 | AUC supervised (same points) 0.787
300 labels, graph on 6 features : AUC propagation 0.681 | AUC supervised (same points) 0.810
```

**Reading the results.** With six behavioral features, the graph is a little "cleaner": the share of neighbors with the same label goes from 0.805 to 0.822, and above all, among the customers who churn, the share of neighbors who also churn goes from 0.269 to **0.358** (for a base rate of 0.14). Propagation benefits: its AUC goes from **0.527 to 0.646** (100 labels) and from **0.577 to 0.681** (300). **Choosing the features that matter helps a lot**, but it is not enough: the supervised model, evaluated on the same customers, reaches **0.782** and **0.810**. Here, the class depends on **thresholds** and **interactions** (a recency above a threshold *and* a low satisfaction, for example), which a proximity graph cannot express, whereas a supervised model can.

### Application 8.6 — The active learning loop, written by hand

**Goal.** Write the loop of section 8.3.1 with the margin strategy, and compare it with random drawing on the digits.

**Step 1: the loop.** It starts from `n0` labels drawn at random, then asks for `batch` labels in each round, until the budget is reached.

```python
def loop(X, y, Xtest, ytest, strategy, n0=10, batch=10, budget=100, seed=0):
    rng = np.random.default_rng(seed)
    labeled = list(rng.choice(len(X), n0, replace=False))
    curve = []
    while True:
        m = LogisticRegression(max_iter=1000).fit(X[labeled], y[labeled])
        curve.append((len(labeled), m.score(Xtest, ytest)))
        if len(labeled) >= budget:
            return np.array(curve)
        free = np.setdiff1d(np.arange(len(X)), labeled)
        if strategy == "random":
            chosen = rng.choice(free, batch, replace=False)
        else:
            P = np.zeros((len(free), 10))
            P[:, m.classes_] = m.predict_proba(X[free])        # classes never seen have probability 0
            srt = np.sort(P, axis=1)
            chosen = free[np.argsort(srt[:, -1] - srt[:, -2])[:batch]]   # small margin = strong hesitation
        labeled += [int(i) for i in chosen]
```

**Step 2: ten draws per strategy.**

```python
res = {st: np.array([loop(Xp, yp, Xt, yt, st, seed=s)[:, 1] for s in range(10)]) for st in ("random", "margin")}
budgets = list(range(10, 101, 10))
tab = pd.DataFrame({"labels": budgets, "random": res["random"].mean(axis=0), "margin": res["margin"].mean(axis=0)}).round(3)
print(tab.iloc[[1, 2, 4, 5, 9]].to_string(index=False))
d = res["margin"][:, 5] - res["random"][:, 5]
print("with 60 labels: mean difference", round(d.mean(), 3), "| draws where the margin wins:", int((d > 0).sum()), "out of 10")
```
<!--output-->
```text
 labels  random  margin
     20   0.572   0.584
     30   0.646   0.727
     50   0.786   0.833
     60   0.834   0.874
    100   0.888   0.927
with 60 labels: mean difference 0.04 | draws where the margin wins: 8 out of 10
```

**Going further: the batch size.** Asking for labels **one by one** should be the most efficient, but it is the least practical (one retraining per label). What do we lose with larger batches? (5 draws, budget 100.)

```python
rows = []
for batch in (1, 5, 10, 25):
    r = [loop(Xp, yp, Xt, yt, "margin", batch=batch, budget=100, seed=s)[-1, 1] for s in range(5)]
    rows.append((batch, np.mean(r)))
print(pd.DataFrame(rows, columns=["batch size", "accuracy with 100 labels"]).round(3).to_string(index=False))
```
<!--output-->
```text
 batch size  accuracy with 100 labels
          1                     0.928
          5                     0.928
         10                     0.926
         25                     0.931
```

**Reading the results.** Our loop finds the book's result again: the margin beats random with 30 labels (0.727 against 0.646), with 60 (0.874 against 0.834) and with 100 (0.927 against 0.888). But the **difference with 60 labels is 4 points** (the margin wins in 8 draws out of 10), against 7 points and 10 draws out of 10 in the book: here the initial set is drawn with other seeds, by the same generator as the random choices, so the 10 draws are not the same. The **direction** of the result is stable; its **size** depends on the details of the protocol, hence the value of repeating. As for the batch size, **nothing measurable**: 0.928 (batches of 1 or 5), 0.926 (10), 0.931 (25), differences much smaller than the variability between draws (only 5 draws). At this budget, you can ask for labels in large batches without losing anything.

### Application 8.7 — Committee and density

**Goal.** Write by hand the two criteria of sections 8.3.3 and 8.3.4, then run them in the same loop (`o.active_loop` is the loop of the previous application, with these criteria plugged into it).

**Step 1: the two scores.**

```python
def committee_score(Xl, yl, Xfree, n_members=5, seed=0):
    rng = np.random.default_rng(seed)
    votes = []
    for _ in range(n_members):
        b = rng.choice(len(Xl), len(Xl), replace=True)                    # resampling with replacement
        votes.append(LogisticRegression(max_iter=1000).fit(Xl[b], yl[b]).predict(Xfree))
    votes = np.array(votes)
    freq = np.stack([(votes == k).mean(axis=0) for k in range(10)], axis=1)
    return -(freq * np.log(freq + 1e-12)).sum(axis=1)                      # vote entropy

def density(X, n_ref=400, seed=0):
    ref = X[np.random.default_rng(seed).choice(len(X), n_ref, replace=False)]
    A = X / np.linalg.norm(X, axis=1, keepdims=True); B = ref / np.linalg.norm(ref, axis=1, keepdims=True)
    return (A @ B.T).mean(axis=1)                                          # mean cosine similarity

m = LogisticRegression(max_iter=1000).fit(Xp[:30], yp[:30])
print("maximum disagreement of the committee with 5 models:", round(committee_score(Xp[:30], yp[:30], Xp[30:], 5).max(), 3), "(ln 5 = 1.609)")
print("density: minimum", round(density(Xp).min(), 3), "| median", round(np.median(density(Xp)), 3), "| maximum", round(density(Xp).max(), 3))
```
<!--output-->
```text
maximum disagreement of the committee with 5 models: 1.609 (ln 5 = 1.609)
density: minimum 0.548 | median 0.689 | maximum 0.788
```

**Step 2: the effect of the number of members and of the density exponent.** (5 draws, 10 starting labels, batches of 10, budget 60.)

```python
def accuracy_at_60(strategy, **kw):
    r = []
    for s in range(5):
        idx0 = o.draw_labels(yp, 10, np.random.default_rng(500 + s))
        r.append(o.active_loop(Xp, yp, Xt, yt, strategy, idx0, 10, 60, seed=s, k=10, **kw)[-1, 1])
    return np.mean(r)

rows = [("random", accuracy_at_60("random")), ("margin", accuracy_at_60("margin"))]
for M in (3, 5, 15):
    rows.append((f"committee of {M} models", accuracy_at_60("committee", n_committee=M)))
for beta in (0.0, 1.0, 2.0):
    rows.append((f"entropy × density^{beta:g}", accuracy_at_60("density", beta=beta)))
print(pd.DataFrame(rows, columns=["strategy", "accuracy with 60 labels"]).round(3).to_string(index=False))
```
<!--output-->
```text
              strategy  accuracy with 60 labels
                random                    0.778
                margin                    0.880
 committee of 3 models                    0.828
 committee of 5 models                    0.823
committee of 15 models                    0.860
   entropy × density^0                    0.743
   entropy × density^1                    0.731
   entropy × density^2                    0.712
```

**Reading the results.** With 60 labels (5 draws): random drawing **0.778**, margin **0.880**. The committee is in between: **0.828** with 3 models, **0.823** with 5, **0.860** with 15. More members tend to help (15 against 3 or 5), at a proportional cost and with sampling noise that is not negligible over 5 draws. As for density, the exponent $\beta=0$ comes down to entropy alone (**0.743**, below random); $\beta=1$ gives 0.731 and $\beta=2$ gives 0.712: on the digits, **the more we weight by density, the worse it gets**, which confirms the book's finding (8.3.5).

### Application 8.8 — Sampling bias, cold start and cost

**Goal.** On the customers of the shop, reproduce the bias of section 8.3.6, correct it with a random sample, then put a dollar figure on the whole thing.

**Step 1: the least confidence strategy on the customers.** 5 draws, 40 starting labels, batches of 20, budget 300; the final model of each draw is kept.

```python
results = {}
for st in ("random", "uncertainty"):
    rows = []
    for s in range(5):
        idx0 = o.draw_labels(yc, 40, np.random.default_rng(700 + s), stratified=True)
        curve, labeled = o.active_loop(Xc, yc, Xct, yct, st, idx0, 20, 300, seed=s, k=2, metric="auc", return_labeled=True)
        m = LogisticRegression(max_iter=1000).fit(Xc[labeled], yc[labeled])
        rows.append((curve[-1, 1], yc[labeled].mean(), m.predict_proba(Xct)[:, 1].mean(), m, labeled))
    results[st] = rows
    print(f"{st:12s} AUC {np.mean([l[0] for l in rows]):.3f} | share of churners among the labeled {np.mean([l[1] for l in rows]):.3f} | mean predicted probability {np.mean([l[2] for l in rows]):.3f}")
print("true rate in the test set:", round(yct.mean(), 3))
```
<!--output-->
```text
random       AUC 0.813 | share of churners among the labeled 0.148 | mean predicted probability 0.142
uncertainty  AUC 0.829 | share of churners among the labeled 0.371 | mean predicted probability 0.077
true rate in the test set: 0.14
```

**Step 2: recalibrate with 200 more random labels.** We fit a one-variable logistic regression on the score of the model (Platt scaling).

```python
from sklearn.metrics import brier_score_loss
rows = []
for st, res in results.items():
    be, af, bb, ba = [], [], [], []
    for s, (_, _, _, m, labeled) in enumerate(res):
        free = np.setdiff1d(np.arange(len(Xc)), labeled)
        cal = np.random.default_rng(900 + s).choice(free, 200, replace=False)
        platt = LogisticRegression(C=1e6).fit(m.decision_function(Xc[cal]).reshape(-1, 1), yc[cal])
        p0 = m.predict_proba(Xct)[:, 1]
        p1 = platt.predict_proba(m.decision_function(Xct).reshape(-1, 1))[:, 1]
        be.append(p0.mean()); af.append(p1.mean()); bb.append(brier_score_loss(yct, p0)); ba.append(brier_score_loss(yct, p1))
    rows.append((st, np.mean(be), np.mean(af), np.mean(bb), np.mean(ba)))
print(pd.DataFrame(rows, columns=["strategy", "mean probability before", "after", "Brier before", "after"]).round(4).to_string(index=False))
```
<!--output-->
```text
   strategy  mean probability before  after  Brier before  after
     random                   0.1419 0.1394        0.1078 0.0994
uncertainty                   0.0771 0.1293        0.1079 0.0957
```

**Step 3: the cold start, in number of classes covered.** How many different digits do 10 images drawn at random contain, compared with the 10 medoids of a k-means?

```python
rng = np.random.default_rng(0)
at_random = np.mean([len(set(yp[rng.choice(len(Xp), 10, replace=False)])) for _ in range(1000)])
med = np.mean([len(set(yp[o.init_medoids(Xp, 10, seed=s)])) for s in range(10)])
print("classes covered: random drawing", round(at_random, 2), "| medoids", round(med, 2))
```
<!--output-->
```text
classes covered: random drawing 6.54 | medoids 9.2
```

**Step 4: the cost.** With \$4 per label, 200 calibration labels and savings of $s$ labels thanks to the active strategy, from what savings $s$ is the operation profitable **if you need calibrated probabilities**? And if you only want to rank?

```python
label_cost, calibration_labels = 4.0, 200
print("minimum savings to pay for the calibration:", calibration_labels, "labels ( $", label_cost * calibration_labels, ")")
print("if you only want to rank: any savings are worth taking (no calibration needed)")
```
<!--output-->
```text
minimum savings to pay for the calibration: 200 labels ( $ 800.0 )
if you only want to rank: any savings are worth taking (no calibration needed)
```

**Reading the results.** **Bias.** With 300 labels (5 draws), the AUC is 0.829 for least confidence and 0.813 for random. But the share of churners among the labeled customers is **0.371** (against 0.148 for random) and the mean predicted probability is **0.077** (against 0.142 for random) whereas the true rate is 0.14. **Recalibration.** With only 200 more random labels, the mean probability of the active model climbs back to **0.129** (not quite 0.14: 200 labels are not many; the book uses 300 and reaches 0.141), and its Brier score goes from 0.1079 to **0.0957**, better than that of the recalibrated random model (0.0994). **Cold start.** 10 random images cover 6.5 digits out of 10, 10 medoids cover 9.2. **Cost.** At \$4 per label, calibrating with 200 labels costs \$800: active selection must therefore save *more than 200 labels* to be profitable if you need reliable probabilities; if you only want to rank, calibration is unnecessary and any savings are worth taking.

## Exercises

### Exercise 8.1 ⭐ — One step of hard EM by hand (section 8.1.2)

One feature $x$, two classes A and B. Two labeled points: A at $-1$, B at $+0.4$. Six unlabeled points: $-2.2$, $-1.9$, $-1.5$, $+1.2$, $+1.6$, $+2.1$. (a) Where is the boundary "midway between the two labeled points"? (b) Provisionally label the six points, recompute the centers, then the boundary. (c) Does a second step change anything?

### Exercise 8.2 ⭐⭐ — How many draws? (section 8.1.5)

With 10 labels, the accuracy of a supervised model has a standard deviation of 0.082 from one draw to the next. (a) What is the standard error of the mean of 10 draws? (b) How many draws are needed to know the mean to within ± 0.01 (one standard error)? (c) Why does a **paired** comparison (same labels for both methods) generally require fewer draws?

### Exercise 8.3 ⭐⭐ — Which assumption is at stake? (section 8.1.3)

For each situation, say which of the four assumptions (smoothness, cluster, low density, manifold) is at stake, and whether it is plausible. (a) Classifying product photos as defective or not, with 30 labeled photos and 20,000 unlabeled ones, where the photos of defective products form a visually distinct cluster. (b) Predicting customer churn from 49 features of very different natures. (c) Recognizing hand gestures from sensors: the gestures form continuous trajectories in a high-dimensional space. (d) Separating two populations whose distributions overlap almost entirely.

### Exercise 8.4 ⭐ — Pseudo-labels and expected errors (section 8.2.1)

For five unlabeled points, a model gives the following confidences: $0.97$, $0.93$, $0.91$, $0.88$, $0.55$. (a) With a threshold of $0.9$, which points are pseudo-labeled? (b) If these confidences were true probabilities, how many errors would you expect among the points added? (c) On the digits, at the 0.8 threshold, the share of correct pseudo-labels was 0.73 (book, 8.2.1). What does this say about the calibration of the model?

### Exercise 8.5 ⭐⭐ — Propagation on four nodes (section 8.2.4)

A chain of four nodes $1-2-3-4$ (edges $1$–$2$, $2$–$3$, $3$–$4$, weights 1). Node 1 is labeled A, node 4 is labeled B. With $\alpha=0.5$: (a) compute the degrees and the matrix $S$; (b) compute the first round of the spreading for column A; (c) compute the closed form $F^*$ (by computer) and the classes; (d) explain the result.

### Exercise 8.6 ⭐⭐⭐ — Why propagation converges (section 8.2.4)

Show that the eigenvalues of $S=D^{-1/2}WD^{-1/2}$ have modulus at most 1, then that the recurrence $F^{(t+1)}=\alpha SF^{(t)}+(1-\alpha)Y$ converges to $(1-\alpha)(I-\alpha S)^{-1}Y$ for every $\alpha\in(0,1)$.

### Exercise 8.7 ⭐ — Three criteria, one ranking (section 8.3.2)

Three candidates, three classes: a $=(0.7,\ 0.2,\ 0.1)$, b $=(0.4,\ 0.4,\ 0.2)$, c $=(0.34,\ 0.33,\ 0.33)$. For each one, compute the least confidence, the gap between the two best classes and the entropy, then rank them from most useful to least useful according to each criterion.

### Exercise 8.8 ⭐⭐ — Equivalence with two classes (section 8.3.2)

For **two** classes, with $p=P(1\mid x)$, show that least confidence, the margin and entropy rank the points in the same order.

### Exercise 8.9 ⭐⭐ — Vote entropy (section 8.3.3)

A committee of 7 models votes among 3 classes. Compute the vote entropy for the splits $(7,0,0)$, $(4,2,1)$ and $(3,3,1)$ and rank them.

### Exercise 8.10 ⭐⭐ — A sign test (section 8.3.5)

Over 10 draws, the margin does better than random with 60 labels in all 10 draws (book, 8.3.5). Under the hypothesis "no difference", each draw gives the advantage to one strategy or the other with probability 1/2. What is the probability of such an extreme result (10 out of 10 in one direction or the other)? What do you conclude? What are the limits of this reasoning?

### Exercise 8.11 ⭐⭐⭐ — Correcting sampling bias with the proportions? (section 8.3.6)

A model is trained on a set where the share of positives is $\pi_s$ whereas the true share is $\pi$. (a) If the set was obtained by **oversampling** the positives, independently of the features $x$, show that the odds given by the model must be corrected by a factor $\dfrac{\pi/(1-\pi)}{\pi_s/(1-\pi_s)}$. (b) Check it by simulation on the customers. (c) Apply the same correction to the model trained by **active learning** (least confidence strategy, 400 labels, 38% positives). What do you observe? Explain.

### Exercise 8.12 ⭐⭐ — When is active learning profitable? (section 8.3.8)

Setting up an active loop costs, once, \$1,000 of engineering. Each project then saves 60 labels at \$4 each. (a) How many projects are needed to pay back the investment? (b) Same question if each label costs only \$0.40 and the savings are 50 labels. (c) What other cost must be counted if you need calibrated probabilities?

## Solutions

### Solution 8.1

(a) The boundary is midway between $-1$ and $0.4$: $\dfrac{-1+0.4}{2}=-0.3$.

(b) The three points on the left ($-2.2$, $-1.9$, $-1.5$) are to the left of $-0.3$: provisionally A. The three points on the right are B. New centers: $\bar x_A=\dfrac{-1-2.2-1.9-1.5}{4}=-1.65$ and $\bar x_B=\dfrac{0.4+1.2+1.6+2.1}{4}=1.325$. New boundary: $\dfrac{-1.65+1.325}{2}=-0.1625$.

(c) No point changes sides relative to $-0.1625$: the step is **stable**, the algorithm has converged. The boundary has moved from $-0.3$ to $-0.1625$, that is, closer to the middle of the gap (around $0$ if the classes are symmetric).

```python
a, b = -1.0, 0.4
U = np.array([-2.2, -1.9, -1.5, 1.2, 1.6, 2.1])
f = (a + b) / 2
for t in range(1, 4):
    A = [a] + [u for u in U if u < f]
    B = [b] + [u for u in U if u >= f]
    new_f = (np.mean(A) + np.mean(B)) / 2
    print(f"round {t}: centers", round(np.mean(A), 4), round(np.mean(B), 4), "| boundary", round(new_f, 4))
    f = new_f
```
<!--output-->
```text
round 1: centers -1.65 1.325 | boundary -0.1625
round 2: centers -1.65 1.325 | boundary -0.1625
round 3: centers -1.65 1.325 | boundary -0.1625
```

### Solution 8.2

(a) $0.082/\sqrt{10}\approx0.026$. (b) We want $0.082/\sqrt n\le0.01$, that is, $n\ge(0.082/0.01)^2=67.24$: **68 draws**. (c) When both methods receive the **same labels**, the variability due to the draw affects them both in the same way and **largely cancels out in the difference**: the standard deviation of the *difference* is generally much smaller than that of each accuracy, so fewer draws are enough to detect a gap.

```python
print("standard error for 10 draws:", round(0.082 / np.sqrt(10), 3), "| draws for 0.01:", int(np.ceil((0.082 / 0.01) ** 2)))
```
<!--output-->
```text
standard error for 10 draws: 0.026 | draws for 0.01: 68
```

### Solution 8.3

(a) **Cluster** (and low density): the defects form a distinct cluster, the boundary runs through the gap: plausible, semi-supervised learning has a good chance of helping. (b) **Smoothness**: "two similar customers react in the same way" is **doubtful** when the features are of very different natures and the class depends on thresholds and interactions (book, 8.2.6). Be careful. (c) **Manifold**: continuous trajectories in a large space, the neighborhood graph is suitable: plausible. (d) **None** holds: there is no gap, the shape of $p(x)$ says nothing about the boundary: semi-supervised learning will bring nothing (or may even hurt).

### Solution 8.4

(a) Those with confidence $\ge0.9$: the first three points ($0.97$, $0.93$, $0.91$). (b) If these confidences were exact, the expected errors would be $(1-0.97)+(1-0.93)+(1-0.91)=0.03+0.07+0.09=0.19$ over 3 points, that is, **6.3%**. (c) At the 0.8 threshold, the model announces **at least 80%** confidence on each pseudo-label, so it should be right at least 80% of the time. It is right in only 73% of cases: over the rounds, it has become **too sure of itself** (badly calibrated, section 5.2), which is what feeds the confirmation bias.

### Solution 8.5

(a) Degrees: $d=(1,2,2,1)$. $S_{12}=\dfrac1{\sqrt{1\cdot2}}\approx0.7071$, $S_{23}=\dfrac1{\sqrt{2\cdot2}}=0.5$, $S_{34}=\dfrac1{\sqrt{2\cdot1}}\approx0.7071$. (b) Column A, $F^{(0)}=(1,0,0,0)$: node 1: $0.5\cdot1=0.5$ (the neighborhood term is zero at the start); node 2: $0.5\cdot0.7071\cdot1\approx0.354$; nodes 3 and 4: $0$.

```python
W = np.array([[0, 1, 0, 0], [1, 0, 1, 0], [0, 1, 0, 1], [0, 0, 1, 0]], float)
d = W.sum(axis=1)
S = W / np.sqrt(np.outer(d, d))
Y = np.zeros((4, 2)); Y[0, 0] = 1; Y[3, 1] = 1
al = 0.5
F1 = al * S @ Y + (1 - al) * Y
Fs = (1 - al) * np.linalg.inv(np.eye(4) - al * S) @ Y
print("S =\n", S.round(4)); print("round 1, column A:", F1[:, 0].round(3))
print("F* (A, B):\n", Fs.round(3)); print("classes:", np.array(list("AB"))[Fs.argmax(axis=1)])
```
<!--output-->
```text
S =
 [[0.     0.7071 0.     0.    ]
 [0.7071 0.     0.5    0.    ]
 [0.     0.5    0.     0.7071]
 [0.     0.     0.7071 0.    ]]
round 1, column A: [0.5   0.354 0.    0.   ]
F* (A, B):
 [[0.578 0.022]
 [0.22  0.063]
 [0.063 0.22 ]
 [0.022 0.578]]
classes: ['A' 'A' 'B' 'B']
```

(c) and (d): see the output above. Since the chain is **symmetric**, nodes 2 and 3 mirror each other: node 2, closer to 1, receives A; node 3, closer to 4, receives B; the boundary is exactly in the middle of the edge $2$–$3$.

### Solution 8.6

**Eigenvalues of $S$.** Let $P=D^{-1}W$: its entries are nonnegative and each row sums to 1 (a **stochastic** matrix). If $Pv=\lambda v$ and $i$ is the index of the component of $v$ with the largest modulus, then $|\lambda||v_i|=\bigl|\sum_jP_{ij}v_j\bigr|\le\sum_jP_{ij}|v_j|\le|v_i|$, so $|\lambda|\le1$. Now $S=D^{1/2}PD^{-1/2}$ is **similar** to $P$: same eigenvalues. Since $S$ is symmetric, they are real, so all those of $S$ lie in $[-1,1]$.

**Convergence.** The spectral radius of $\alpha S$ is at most $\alpha<1$, so $(\alpha S)^t\to0$. Unrolling, $F^{(t)}=(\alpha S)^tY+(1-\alpha)\sum_{s=0}^{t-1}(\alpha S)^sY$. The first term tends to 0, and the Neumann series $\sum_s(\alpha S)^s$ converges to $(I-\alpha S)^{-1}$ (because $I-\alpha S$ is invertible, its eigenvalues being $1-\alpha\lambda\ge1-\alpha>0$). Hence $F^{(t)}\to(1-\alpha)(I-\alpha S)^{-1}Y$. A numerical check on the six-node graph of the book:

```python
W6 = np.zeros((6, 6))
for i, j in [(0, 1), (0, 2), (1, 2), (2, 3), (3, 4), (3, 5), (4, 5)]:
    W6[i, j] = W6[j, i] = 1
d6 = W6.sum(axis=1); S6 = W6 / np.sqrt(np.outer(d6, d6))
Y6 = np.zeros((6, 2)); Y6[0, 0] = 1; Y6[5, 1] = 1
F = Y6.copy()
for t in range(60):
    F = 0.5 * S6 @ F + 0.5 * Y6
Fstar = 0.5 * np.linalg.inv(np.eye(6) - 0.5 * S6) @ Y6
print("eigenvalues of S in [-1, 1]:", np.linalg.eigvalsh(S6).round(3))
print("largest gap between the iteration (60 rounds) and the closed form:", float(np.abs(F - Fstar).max()))
```
<!--output-->
```text
eigenvalues of S in [-1, 1]: [-0.629 -0.5   -0.5   -0.167  0.795  1.   ]
largest gap between the iteration (60 rounds) and the closed form: 1.1102230246251565e-16
```

### Solution 8.7

```python
cand = {"a": [0.7, 0.2, 0.1], "b": [0.4, 0.4, 0.2], "c": [0.34, 0.33, 0.33]}
rows = []
for name, p in cand.items():
    p = np.array(p)
    srt = np.sort(p)[::-1]
    rows.append((name, 1 - srt[0], srt[0] - srt[1], -(p * np.log(p)).sum()))
tab = pd.DataFrame(rows, columns=["candidate", "1 - max", "gap", "entropy"]).set_index("candidate")
print(tab.round(4).to_string())
print("ranking by least confidence:", list(tab["1 - max"].sort_values(ascending=False).index))
print("ranking by margin          :", list(tab["gap"].sort_values().index))
print("ranking by entropy         :", list(tab["entropy"].sort_values(ascending=False).index))
```
<!--output-->
```text
           1 - max   gap  entropy
candidate                        
a             0.30  0.50   0.8018
b             0.60  0.00   1.0549
c             0.66  0.01   1.0985
ranking by least confidence: ['c', 'b', 'a']
ranking by margin          : ['b', 'c', 'a']
ranking by entropy         : ['c', 'b', 'a']
```

Candidate b has two classes **exactly** tied (0.4 and 0.4): its margin is zero, so the margin criterion names it as the most uncertain. Candidate c is almost uniform over the three classes: least confidence and entropy put it first. Only the margin ranks them differently.

### Solution 8.8

For two classes, $P(1\mid x)=p$ and $P(0\mid x)=1-p$. Least confidence equals $1-\max(p,1-p)=\tfrac12-\bigl|p-\tfrac12\bigr|$; the margin (gap between the two best) equals $|2p-1|=2\bigl|p-\tfrac12\bigr|$; the entropy $H(p)=-p\ln p-(1-p)\ln(1-p)$ is a function that is **symmetric** around $\tfrac12$ and **decreasing in $|p-\tfrac12|$** (its derivative $\ln\frac{1-p}{p}$ is positive for $p<\tfrac12$). All three are therefore **monotonic** functions of the distance $|p-\tfrac12|$: they rank the points in the same order (the most uncertain being the one whose $p$ is closest to $\tfrac12$).

### Solution 8.9

```python
for votes in [(7, 0, 0), (4, 2, 1), (3, 3, 1)]:
    f = np.array(votes) / 7
    f = f[f > 0]
    print(votes, "vote entropy:", round(float(-(f * np.log(f)).sum()), 4))
```
<!--output-->
```text
(7, 0, 0) vote entropy: -0.0
(4, 2, 1) vote entropy: 0.9557
(3, 3, 1) vote entropy: 1.0042
```

The ranking, from most useful to least useful: $(3,3,1)$ (two classes tied, a third one marginal), then $(4,2,1)$, then $(7,0,0)$ (unanimity: a score of zero, nothing to learn from disagreement).

### Solution 8.10

The probability that all 10 draws give the advantage to the **same** strategy, in one direction or the other, is $2\times(1/2)^{10}=2/1024\approx0.002$: very unlikely if the two strategies were equivalent. We can therefore reject the hypothesis "no difference" with 60 labels on these data. **Limits**: the sign test ignores the **size** of the differences; the 10 draws share the same test set and the same pool, so they are not strictly independent; the result holds for **these** data, this model and this budget, not in general.

```python
from scipy.stats import binom
print("P(10 out of 10 in one direction or the other) =", round(2 * binom.pmf(10, 10, 0.5), 5))
```
<!--output-->
```text
P(10 out of 10 in one direction or the other) = 0.00195
```

### Solution 8.11

(a) If the selection of a point depends **only** on its label $y$ (not on $x$), then $P_s(x\mid y)=P(x\mid y)$ and only the class proportions change. By Bayes, $\dfrac{P_s(1\mid x)}{P_s(0\mid x)}=\dfrac{P(x\mid1)\,\pi_s}{P(x\mid0)\,(1-\pi_s)}$, whereas $\dfrac{P(1\mid x)}{P(0\mid x)}=\dfrac{P(x\mid1)\,\pi}{P(x\mid0)\,(1-\pi)}$. Hence $\text{true odds}=\text{model odds}\times\dfrac{\pi/(1-\pi)}{\pi_s/(1-\pi_s)}$.

(b) and (c): we check it on the customers, first for an oversampling of the positives independent of $x$ (case (a)), then for the set labeled by active learning.

```python
def correct(p, pi_s, pi=0.14):
    odds = p / (1 - p) * (pi / (1 - pi)) / (pi_s / (1 - pi_s))
    return odds / (1 + odds)

res_a, res_b = [], []
for s in range(10):
    rng = np.random.default_rng(1000 + s)
    pos, neg = np.where(yc == 1)[0], np.where(yc == 0)[0]
    e = np.r_[rng.choice(pos, 150, replace=False), rng.choice(neg, 250, replace=False)]      # 37.5% positives, drawn without looking at x
    p = LogisticRegression(max_iter=1000).fit(Xc[e], yc[e]).predict_proba(Xct)[:, 1]
    res_a.append((p.mean(), correct(p, yc[e].mean()).mean()))
    idx0 = o.draw_labels(yc, 40, np.random.default_rng(700 + s), stratified=True)
    _, ea = o.active_loop(Xc, yc, Xct, yct, "uncertainty", idx0, 20, 400, seed=s, k=2, metric="auc", return_labeled=True)
    pa = LogisticRegression(max_iter=1000).fit(Xc[ea], yc[ea]).predict_proba(Xct)[:, 1]
    res_b.append((pa.mean(), correct(pa, yc[ea].mean()).mean(), yc[ea].mean()))
print("random oversampling: mean probability before", round(np.mean([r[0] for r in res_a]), 3), "| after correction", round(np.mean([r[1] for r in res_a]), 3))
print("active learning    : mean probability before", round(np.mean([r[0] for r in res_b]), 3), "| after correction", round(np.mean([r[1] for r in res_b]), 3), "| share of positives", round(np.mean([r[2] for r in res_b]), 3))
print("true rate:", round(yct.mean(), 3))
```
<!--output-->
```text
random oversampling: mean probability before 0.279 | after correction 0.152
active learning    : mean probability before 0.078 | after correction 0.046 | share of positives 0.384
true rate: 0.14
```

**Results.** For a **random oversampling** of the positives (37.5% positives), the raw model **overestimates** the risk (mean probability 0.279) and the correction of question (a) brings it back to **0.152**, close to the true rate of 0.14: the correction works, as expected. For the set labeled by **active learning** (38.4% positives), it is the opposite: the raw model **underestimates** the risk (0.078) and the correction lowers it even more, to **0.046**, further from the truth. The bias of active learning is therefore **not** a simple change of class proportions. The points were chosen according to their **features** $x$ (they are close to the model's boundary), so the assumption of question (a), "selection depends only on $y$", is false; the correction by the proportions does not apply. We have not isolated the exact mechanism of the underestimation with an experiment. The proven remedy is that of the book: **recalibrate on a small random sample**.

### Solution 8.12

(a) Savings of $60\times4=240$ dollars per project: $1{,}000/240\approx4.2$, that is, **5 projects**. (b) Savings of $50\times0.40=20$ dollars per project: $1{,}000/20=50$ projects. (c) If you need **calibrated probabilities**, you must count the additional **random** labels for recalibration (book, 8.3.6: 300 labels, or \$1,200 at \$4 each), which can exceed the savings made on the choice of points; you must also count the cost of **maintaining** the system (retraining, annotation queues).

```python
import math
print("projects to break even (case a):", math.ceil(1000 / (60 * 4)), "| (case b):", math.ceil(1000 / (50 * 0.40)))
```
<!--output-->
```text
projects to break even (case a): 5 | (case b): 50
```


---

# Chapter 9: ➕ Foundations of Reinforcement Learning — exercises and applications

> 🧭 This workbook chapter goes with chapter 9 of the book (a supplementary chapter). It contains six guided **applications**, which rebuild the book's environments step by step (the inventory problem, the four banners, the warehouse corridor), and twelve solved **exercises**. Everything is simulated, with fixed seeds, and the chapter is **self-contained**: it redoes its imports and redefines its functions. Read the applications in order: some of them reuse functions defined earlier.

## Applications

### Setup (run this first)

We start with the book's **inventory problem** (section 9.1.9): five stock levels (0 to 4), an order before opening, a random demand of 0 to 3 customers. The economic parameters are gathered in a dictionary, so that we can vary them.

```python
import numpy as np
import pandas as pd
from scipy import stats

dem = np.array([0.2, 0.4, 0.3, 0.1])        # demand probabilities: 0, 1, 2 or 3 customers
S = 5                                         # possible stocks: 0 to 4

def parameters(fee=4.0, price=3.0, purchase=1.0, holding=0.5, shortage=1.0):
    return dict(fee=fee, price=price, purchase=purchase, holding=holding, shortage=shortage)

def reward(s, a, d, p):
    """The day's reward and tomorrow's stock: stock s, order a, demand d."""
    stock = s + a; sold = min(stock, d); left = stock - sold
    gain = (p["price"] * sold - p["purchase"] * a - p["fee"] * (a > 0)
            - p["holding"] * left - p["shortage"] * max(d - stock, 0))
    return gain, left
```

Two functions: **value iteration** (the exact solution) and the **mean gain** of a policy, measured by simulation.

```python
def value_iteration(p, gamma=0.95, tol=1e-9):
    """Returns V*, Q* and the optimal policy (quantity ordered for each stock)."""
    V = np.zeros(S)
    while True:
        Q = np.full((S, S), -np.inf)
        for s in range(S):
            for a in range(S - s):                       # the stock cannot exceed 4
                Q[s, a] = sum(dem[d] * (lambda r, nx: r + gamma * V[nx])(*reward(s, a, d, p)) for d in range(4))
        Vn = Q.max(1)
        if np.abs(Vn - V).max() < tol: return Vn, Q, Q.argmax(1)
        V = Vn

def mean_gain(policy, p, days=100000, seed=1):
    rng = np.random.default_rng(seed); s = 2; total = 0.0
    for d in rng.choice(4, size=days, p=dem):
        r, s = reward(s, policy[s], d, p); total += r
    return total / days
```

### Application 9.1 — Solve the inventory problem and measure the effect of the fixed fee (section 9.1.9)

**Context.** The owner hesitates about her ordering policy. The book showed that, with a delivery fee of \$4, it is better to **wait for the stockout, then refill**. But what happens if the carrier changes its rates, or if the owner gives less value to the future?

**Step 1: the reference solution.** Let us solve the problem with the book's parameters and check the values.

```python
p0 = parameters()
V, Q, pi = value_iteration(p0)
print("optimal values V*:", V.round(2))
print("optimal policy (quantity to order for a stock of 0 to 4):", pi.tolist())
print("mean gain per day:", round(mean_gain(pi.tolist(), p0), 3))
```
<!--output-->
```text
optimal values V*: [ 2.05  4.14  6.73  8.62 10.05]
optimal policy (quantity to order for a stock of 0 to 4): [4, 0, 0, 0, 0]
mean gain per day: 0.269
```

**Step 2: vary the fixed fee.** For each delivery rate, we recompute the optimal policy and its gain.

```python
rows = []
for fee in [0.0, 1.0, 2.0, 4.0, 6.0]:
    p = parameters(fee=fee)
    _, _, pol = value_iteration(p)
    rows.append({"fixed fee ($)": fee, "policy": pol.tolist(), "mean gain per day ($)": round(mean_gain(pol.tolist(), p), 3)})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
 fixed fee ($)          policy  mean gain per day ($)
           0.0 [2, 1, 0, 0, 0]                  1.900
           1.0 [3, 2, 0, 0, 0]                  1.270
           2.0 [4, 0, 0, 0, 0]                  0.851
           4.0 [4, 0, 0, 0, 0]                  0.269
           6.0 [4, 0, 0, 0, 0]                 -0.313
```

**Reading.** With no delivery fee, the agent orders **little and often**: the policy `[2, 1, 0, 0, 0]` amounts to "top up to 2 items". With a fee of \$1, it goes back up to 3 items as soon as the stock falls to 1 or less (`[3, 2, 0, 0, 0]`). From \$2 on, the policy becomes "wait for the stockout, then refill to 4". The higher the fixed fee, the more it pays to **group** the orders, even if it means accepting stockouts. This is the classic structure of an **(s, S)** policy.

**Step 3: vary the discounting.** The factor $\gamma$ measures the value the owner gives to the future.

```python
for gamma in [0.5, 0.8, 0.9, 0.95, 0.99]:
    _, _, pol = value_iteration(p0, gamma=gamma)
    print(f"gamma = {gamma:4.2f} -> policy {pol.tolist()}")
```
<!--output-->
```text
gamma = 0.50 -> policy [0, 0, 0, 0, 0]
gamma = 0.80 -> policy [4, 0, 0, 0, 0]
gamma = 0.90 -> policy [4, 0, 0, 0, 0]
gamma = 0.95 -> policy [4, 0, 0, 0, 0]
gamma = 0.99 -> policy [4, 0, 0, 0, 0]
```

**Reading.** With $\gamma=0.5$, the agent is **myopic**: it **never orders** (`[0, 0, 0, 0, 0]`), because the \$4 fee is paid right away and its benefit comes later. From $\gamma=0.8$ on, it finds the "wait, then refill" policy again. Too low a discount factor is therefore not a technical detail: it changes the decision.

**Going further.** Change the holding cost (`holding`) and the shortage penalty (`shortage`): from what penalty on does the agent stop accepting stockouts?

### Application 9.2 — The four banners: comparing bandit strategies (section 9.2)

**Context.** The owner has four banners, with unknown conversion rates (4.0, 5.2, 5.8, and 7.0%). We want to compare the A/B test, ε-greedy, UCB, and Thompson over 10,000 visitors, with 200 repetitions to estimate the mean **regret**.

**Step 1: the simulator.** To go fast, the function processes the 200 repetitions **in parallel** (each row of an array is an independent repetition).

```python
P = np.array([0.040, 0.052, 0.058, 0.070])         # true rates: unknown to the algorithms

def play(algo, P=P, T=10000, R=200, seed=900, c=2.0, commit=2000, eps=0.1):
    rng = np.random.default_rng(seed); K = len(P)
    n = np.zeros((R, K)); s = np.zeros((R, K)); regret = np.zeros((R, T)); rr = np.arange(R)
    for t in range(T):
        avg = s / np.maximum(n, 1)                           # observed rates
        if algo == "ab":                                     # rotate equally, then commit once and for all
            if t == commit: choice = np.argmax(avg, axis=1)
            a = np.full(R, t % K) if t < commit else choice
        elif algo == "eps":                                  # ε-greedy
            a = np.where(rng.random(R) < eps, rng.integers(0, K, R), np.argmax(avg + (n == 0) * 1e9, axis=1))
        elif algo == "ucb":                                  # index = observed rate + bonus
            a = np.full(R, t) if t < K else np.argmax(avg + np.sqrt(c * np.log(t + 1) / np.maximum(n, 1)), axis=1)
        else:                                                # Thompson: one draw from each Beta distribution
            a = np.argmax(rng.beta(1 + s, 1 + n - s), axis=1)
        x = rng.random(R) < P[a]; n[rr, a] += 1; s[rr, a] += x
        regret[:, t] = P.max() - P[a]
    return np.cumsum(regret, axis=1), n
```

**Step 2: run the five strategies** (about 40 seconds) and summarize their final regret.

```python
strategies = {"A/B (2,000 visitors)": dict(algo="ab"), "ε-greedy": dict(algo="eps"),
              "UCB1 (c = 2)": dict(algo="ucb", c=2.0), "reduced UCB (c = 0.1)": dict(algo="ucb", c=0.1), "Thompson": dict(algo="ts")}
rows = []
for name, kw in strategies.items():
    cr, n = play(**kw); f = cr[:, -1]
    rows.append({"strategy": name, "mean regret": f.mean().round(1), "std deviation": f.std().round(1),
                 "90th percentile": np.quantile(f, 0.9).round(1), "wrong arm played most (%)": round(100 * float((np.argmax(n, axis=1) != 3).mean()), 1)})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
             strategy  mean regret  std deviation  90th percentile  wrong arm played most (%)
 A/B (2,000 visitors)         63.8           51.2            126.0                       31.5
             ε-greedy         64.6           50.9            138.6                       28.0
         UCB1 (c = 2)        123.4            5.3            130.3                        1.0
reduced UCB (c = 0.1)         56.6           14.6             74.9                        1.0
             Thompson         46.2           23.2             74.1                        7.0
```

**Reading.** You find the book's figures again: Thompson (46.2) has the lowest mean regret, ahead of reduced UCB (56.6); the A/B test (63.8) picks the wrong banner in 31.5% of the repetitions, and its 90th percentile (126.0) is far higher than Thompson's (74.1); UCB1 is the most expensive (123.4) because its bonus is too large for rates of around 5%; reduced to $c=0.1$, it becomes competitive again.

**Step 3: the effect of the gap between the banners.** When the banners are closer together, the problem becomes harder. Let us repeat the experiment with rates of 5.0, 5.5, 6.0, and 6.5% for three strategies (about 20 seconds).

```python
P_close = np.array([0.050, 0.055, 0.060, 0.065])
rows = []
for name, kw in {"A/B (2,000 visitors)": dict(algo="ab"), "reduced UCB (c = 0.1)": dict(algo="ucb", c=0.1), "Thompson": dict(algo="ts")}.items():
    cr, n = play(P=P_close, **kw); f = cr[:, -1]
    rows.append({"strategy": name, "mean regret": f.mean().round(1), "90th percentile": np.quantile(f, 0.9).round(1),
                 "wrong arm played most (%)": round(100 * float((np.argmax(n, axis=1) != 3).mean()), 1)})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
             strategy  mean regret  90th percentile  wrong arm played most (%)
 A/B (2,000 visitors)         49.6             95.0                       56.5
reduced UCB (c = 0.1)         46.5             63.3                       21.0
             Thompson         40.9             61.8                       30.5
```

**Reading.** With banners this close, no strategy can reliably identify the best one in 10,000 visitors: the percentage of repetitions where the wrong banner is played most rises from 1.0 to 21.0% for reduced UCB, from 7.0 to 30.5% for Thompson, and from 31.5 to 56.5% for the A/B test, which is now wrong more often than right. Yet the mean regret does not rise, because confusing 6.0% with 6.5% costs little. Notice above all that **the strategies move closer together**: Thompson remains the lowest (40.9), but it loses only about 9 fewer conversions than the A/B test (49.6), against about 18 in step 2. When the gaps are tiny, there is less to gain from adapting. The strategies are not ranked once and for all; their advantage depends on the gap between the options.

**Going further.** Plot the mean cumulative regret against the number of visitors for each strategy (`cr.mean(0)`), and check that Thompson's gradually slows down.

### Application 9.3 — A contextual bandit based on the arrival channel (section 9.2.8)

**Context.** The best choice depends on the visitor's arrival channel. We compare a Thompson algorithm that is **blind** to the channel with one that holds **one belief per channel**, over 10,000 visitors and 200 repetitions (seed 77).

**Step 1: the rates per channel.** Each row is a channel (Shop, Website, Social), each column a banner.

```python
Pc = np.array([[0.060, 0.040, 0.030, 0.045],       # Shop: banner A is the best
               [0.040, 0.045, 0.070, 0.050],       # Website: banner C
               [0.035, 0.040, 0.045, 0.075]])      # Social: banner D
pc = np.array([0.3, 0.4, 0.3])                      # share of visitors per channel
print("best single banner:", ["A", "B", "C", "D"][int(np.argmax(pc @ Pc))], "| mean rate:", round(float((pc @ Pc).max()), 4))
print("best banner per channel: mean rate", round(float(pc @ Pc.max(1)), 4))
```
<!--output-->
```text
best single banner: D | mean rate: 0.056
best banner per channel: mean rate 0.0685
```

**Step 2: the contextual simulator.** For each visitor, we draw their channel, then the banner according to the belief (global, or specific to the channel).

```python
def play_ctx(mode, T=10000, R=200, seed=77):
    rng = np.random.default_rng(seed); n = np.zeros((R, 3, 4)); s = np.zeros((R, 3, 4)); regret = np.zeros(R); rr = np.arange(R)
    for t in range(T):
        ctx = rng.choice(3, R, p=pc)
        N = n.sum(1) if mode == "blind" else n[rr, ctx]         # global belief or one per channel
        Sc = s.sum(1) if mode == "blind" else s[rr, ctx]
        a = np.argmax(rng.beta(1 + Sc, 1 + N - Sc), axis=1)
        x = rng.random(R) < Pc[ctx, a]
        n[rr, ctx, a] += 1; s[rr, ctx, a] += x
        regret += Pc[ctx].max(1) - Pc[ctx, a]                    # regret relative to the channel's best choice
    return regret

for mode in ("blind", "contextual"):
    r = play_ctx(mode); print(f"{mode:11s} mean regret {r.mean():6.1f}  standard deviation {r.std():5.1f}")
```
<!--output-->
```text
blind       mean regret  164.5  standard deviation  16.0
contextual  mean regret   80.1  standard deviation  20.5
```

**Reading.** The blind Thompson accumulates about 164 conversions of regret, the contextual one about 80: knowing the channel **halves the regret**.

**Going further.** What happens if the three channels have **the same** rates? Does the contextual bandit lose anything compared with the blind one? (Replace `Pc` with three identical rows.)

### Application 9.4 — Q-learning on the inventory problem (section 9.3)

**Context.** The agent does not know the distribution of the demand; it learns its policy by playing 300,000 simulated days. We compare a **constant** learning rate with a **decreasing** one, and set the learned table against the exact solution $Q^*$ of application 9.1.

**Step 1: precompute the rewards and the transitions** (to go fast), then write the learning loop.

```python
REW = [[[reward(s, a, d, p0)[0] for d in range(4)] if a < S - s else None for a in range(S)] for s in range(S)]
NXT = [[[reward(s, a, d, p0)[1] for d in range(4)] if a < S - s else None for a in range(S)] for s in range(S)]
LEG = [list(range(S - s)) for s in range(S)]               # possible orders for each stock
gamma = 0.95
```

```python
def q_learning(steps=300000, seed=5, mode="decreasing", alpha=0.1, k=50, every=5000):
    rng = np.random.default_rng(seed); Qt = [[0.0] * S for _ in range(S)]; N = [[0] * S for _ in range(S)]; s = 2
    dem_t = rng.choice(4, size=steps, p=dem).tolist(); u = rng.random(steps).tolist(); tr = rng.random(steps).tolist()
    times, errors = [], []
    for t in range(steps):
        eps = max(0.05, 1 - t / (0.5 * steps)); L = LEG[s]                # decreasing exploration
        a = L[int(tr[t] * len(L)) % len(L)] if u[t] < eps else max(L, key=Qt[s].__getitem__)
        d = dem_t[t]; r = REW[s][a][d]; nx = NXT[s][a][d]
        N[s][a] += 1; al = alpha if mode == "constant" else 1.0 / (1.0 + N[s][a] / k)
        Qt[s][a] += al * (r + gamma * max(Qt[nx][x] for x in LEG[nx]) - Qt[s][a]); s = nx
        if (t + 1) % every == 0:
            times.append(t + 1); errors.append(max(abs(Qt[x][y] - Q[x, y]) for x in range(S) for y in LEG[x]))
    return np.array(Qt), np.array(times), np.array(errors)
```

**Step 2: learn with the two settings** and compare with the exact solution (`Q` and `pi` come from application 9.1).

```python
for mode in ("constant", "decreasing"):
    Qm, times, err = q_learning(mode=mode); pol = Qm.argmax(1).tolist()
    print(f"{mode:12s} policy {pol} (optimal: {pi.tolist()}) | mean gain {mean_gain(pol, p0):.3f}")
    print("   max error |Q - Q*| after 10,000, 50,000, 150,000, 300,000 steps:", [round(float(err[times == k][0]), 2) for k in (10000, 50000, 150000, 300000)])
```
<!--output-->
```text
constant     policy [4, 0, 0, 0, 0] (optimal: [4, 0, 0, 0, 0]) | mean gain 0.269
   max error |Q - Q*| after 10,000, 50,000, 150,000, 300,000 steps: [0.55, 0.71, 1.22, 0.79]
decreasing   policy [4, 0, 0, 0, 0] (optimal: [4, 0, 0, 0, 0]) | mean gain 0.269
   max error |Q - Q*| after 10,000, 50,000, 150,000, 300,000 steps: [1.02, 0.24, 0.16, 0.25]
```

**Step 3: robustness, with 10 different seeds.**

```python
for mode in ("constant", "decreasing"):
    good, errors = 0, []
    for seed in range(10):
        Qg, _, e = q_learning(seed=100 + seed, mode=mode, every=300000)
        good += Qg.argmax(1).tolist() == pi.tolist(); errors.append(e[-1])
    print(f"{mode:12s} optimal policy found {good}/10 | average maximum error ${np.mean(errors):.2f}")
```
<!--output-->
```text
constant     optimal policy found 8/10 | average maximum error $1.22
decreasing   optimal policy found 10/10 | average maximum error $0.20
```

**Reading.** With a decreasing step, the agent finds the optimal policy every time (10 out of 10) with a value error of about \$0.20, whereas with a constant step the error stays around \$1.20 and the optimal policy is found only 8 times out of 10. **When the value gap between two actions is of the same order as the residual noise**, a constant step can confuse them; a decreasing step ends up damping this noise.

**Going further.** Divide the number of steps by ten (30,000): how many seeds still find the optimal policy? From how many simulated days on is the policy reliable?

### Application 9.5 — SARSA against Q-learning in the warehouse corridor (section 9.3.4)

**Context.** The agent crosses a corridor of $4\times10$ cells, from the start S to the dock G; the bottom row is a danger zone (−100 and back to the start), and each step costs −1. The agent **does not know the map** and learns it by exploring with $\varepsilon=0.1$.

**Step 1: the grid and its rules.**

```python
H, W = 4, 10; start, goal = (3, 0), (3, 9); danger = {(3, c) for c in range(1, 9)}
moves = [(-1, 0), (0, 1), (1, 0), (0, -1)]                 # up, right, down, left

def grid_step(s, a):
    r, c = min(max(s[0] + moves[a][0], 0), H - 1), min(max(s[1] + moves[a][1], 0), W - 1)
    if (r, c) in danger: return start, -100.0, False        # danger zone: back to the start
    return (r, c), -1.0, (r, c) == goal
```

**Step 2: temporal difference learning**, with a single function for both algorithms: the only difference is the **target**.

```python
def td_corridor(algo, episodes=500, seed=3, alpha=0.5, eps=0.1):
    rng = np.random.default_rng(seed); Qg = np.zeros((H, W, 4)); returns = []
    choose = lambda s: int(rng.integers(4)) if rng.random() < eps else int(np.argmax(Qg[s]))
    for _ in range(episodes):
        s = start; a = choose(s); G = 0.0
        for _ in range(500):
            s2, r, done = grid_step(s, a); G += r; a2 = choose(s2)
            target = r + (0.0 if done else (Qg[s2][a2] if algo == "sarsa" else Qg[s2].max()))   # SARSA: a2; Q-learning: the max
            Qg[s][a] += alpha * (target - Qg[s][a]); s, a = s2, a2
            if done: break
        returns.append(G)
    return Qg, np.array(returns)

def greedy_path(Qg):
    s = start; path = [s]
    for _ in range(40):
        s, _, done = grid_step(s, int(np.argmax(Qg[s]))); path.append(s)
        if done: break
    return path
```

**Step 3: compare the two methods** (mean of 10 seeds for the return during learning, one seed for the paths).

```python
for algo in ("sarsa", "q"):
    returns = np.mean([td_corridor(algo, seed=k)[1] for k in range(10)], axis=0)
    path = greedy_path(td_corridor(algo, seed=3)[0])
    print(f"{algo:6s} mean return (last 100 episodes): {returns[-100:].mean():6.1f} | greedy path: {len(path) - 1} steps, highest row: {min(p[0] for p in path)}")
```
<!--output-->
```text
sarsa  mean return (last 100 episodes):  -26.6 | greedy path: 15 steps, highest row: 0
q      mean return (last 100 episodes):  -39.5 | greedy path: 11 steps, highest row: 2
```

**Reading.** You find the book's result again (rows are numbered from the top, starting at 0): SARSA obtains a better return **during** learning (about −27 against −40) because it avoids the edge of the danger zone, while Q-learning learns the shortest path (11 steps), which runs along it.

**Step 4: the effect of exploration.** What becomes of the difference when $\varepsilon$ varies? We compare the return during learning (mean of 5 seeds).

```python
rows = []
for eps in (0.01, 0.1, 0.3):
    row = {"ε": eps}
    for algo in ("sarsa", "q"):
        row[algo] = round(float(np.mean([td_corridor(algo, seed=k, eps=eps)[1][-100:].mean() for k in range(5)])), 1)
    rows.append(row)
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
   ε  sarsa      q
0.01  -14.5  -12.5
0.10  -23.2  -38.1
0.30  -55.1 -124.7
```

**Reading.** The larger $\varepsilon$ is, the more Q-learning **suffers** from walking along the cliff, and the wider the gap with SARSA becomes (−124.7 against −55.1 for $\varepsilon=0.3$). Conversely, for $\varepsilon=0.01$, Q-learning is even **slightly better** (−12.5 against −14.5): its slips are so rare that the short path costs almost nothing. The difference between the two methods comes from exploration, not from any intrinsic superiority of one of them. (This experiment uses 5 seeds, hence the slightly different values from step 3 for $\varepsilon=0.1$.)

### Application 9.6 — A badly specified reward (section 9.4.6)

**Context.** "The agent maximizes what we measure, not what we want." Let us take the inventory problem again and change the **reward**, then evaluate the resulting policies with the **true** measure (profit).

**Step 1: reward = number of items sold** (we forget all the costs), then a reward **with all the costs except the fixed delivery fee**.

```python
p_sales = parameters(fee=0.0, purchase=0.0, holding=0.0, shortage=0.0)     # reward = $3 per item sold
p_no_fee = parameters(fee=0.0)                                             # we only forgot the fixed fee
_, _, pi_sales = value_iteration(p_sales)
_, _, pi_no_fee = value_iteration(p_no_fee)
print("policy if the reward = sales only   :", pi_sales.tolist())
print("policy if we forget the fixed fee   :", pi_no_fee.tolist())
```
<!--output-->
```text
policy if the reward = sales only   : [3, 2, 1, 0, 0]
policy if we forget the fixed fee   : [2, 1, 0, 0, 0]
```

**Step 2: evaluate each policy with the true profit** (`p0`).

```python
for name, pol in [("optimal policy (true reward)", pi), ("reward = sales only", pi_sales), ("fixed fee forgotten", pi_no_fee)]:
    print(f"{name:32s} true mean gain per day ($): {mean_gain(pol.tolist(), p0):6.3f}")
```
<!--output-->
```text
optimal policy (true reward)     true mean gain per day ($):  0.269
reward = sales only              true mean gain per day ($): -1.451
fixed fee forgotten              true mean gain per day ($): -1.302
```

**Reading.** The agent whose reward counts only sales learns to **restock almost every day** up to 3 items (enough to meet all possible demand), because ordering costs it nothing: in reality it loses about \$1.45 per day. Forgetting **only** the fixed fee is enough to turn a gain of \$0.27 into a loss of \$1.30 per day. The algorithm did nothing "wrong": it perfectly optimized the wrong reward.

**Going further.** Add the forgotten costs one by one (purchase, holding, shortage, fixed fee) and follow the true gain of the learned policy: which missing cost does the most damage?

## Exercises

### Exercise 9.1 ⭐ — Discounted return (section 9.1.2)
(a) A sequence of rewards is $2, 0, 5, 1$, then nothing more. Compute the return $G_0$ with $\gamma=0.9$. (b) A constant reward of \$3 per day forever, with $\gamma=0.95$: what is the return? What is the effective horizon?

### Exercise 9.2 ⭐⭐ — Evaluating two policies (section 9.1.5)
In the book's customer life cycle (3 states, $\gamma=0.9$), compute the value of each state for (a) the policy "always wait"; (b) the policy "offer, except to a loyal customer". Which policy is better, and in which states?

### Exercise 9.3 ⭐⭐ — Value iteration by hand (section 9.1.7)
Two states, A and B, $\gamma=0.5$. In A: action *x* gives \$2 and stays in A; action *y* gives \$0 and moves to B. In B: action *x* gives \$1 and moves to A; action *y* gives \$3 and stays in B. Do three value iterations from $V_0=(0,0)$, then find $V^*$ by solving the optimality equations.

### Exercise 9.4 ⭐⭐⭐ — How many iterations? (section 9.1.8)
In the customer life cycle, the error of value iteration after $k$ iterations is exactly $40\times0.9^k$. How many iterations are needed for the error to fall below 0.01? What bound does the Bellman contraction give? Check by calculation.

### Exercise 9.5 ⭐ — Computing a regret (section 9.2.2)
The four banners have rates of 4.0, 5.2, 5.8, and 7.0%. A strategy showed banner A 300 times, B 200 times, C 100 times, and D 400 times. What is its regret?

### Exercise 9.6 ⭐⭐ — The UCB index (section 9.2.5)
At visitor $t=500$, three banners A, B, and C have been shown 100, 150, and 250 times, for 5, 9, and 22 conversions. Compute the UCB1 indices (bonus $\sqrt{2\ln t/n}$) and say which banner is chosen. Same question with a reduced bonus $\sqrt{0.1\ln t/n}$. Comment.

### Exercise 9.7 ⭐⭐ — Thompson by hand (section 9.2.6)
Banner A got 12 conversions in 200 displays, banner B 9 in 100. With a uniform prior, give the posterior distributions and the posterior means, and estimate the probability that B is better than A. How often will Thompson show B?

### Exercise 9.8 ⭐⭐⭐ — A/B test against bandit (sections 9.2.3 and 9.2.9)
Two banners, C (5.8%) and D (7.0%). (a) How many visitors in total does a classic A/B test need (5% risk, 80% power)? (b) If these visitors are split equally, how many conversions do we lose, on average, compared with showing only D? (c) Compare with the mean regret of Thompson over the same number of visitors. (d) What do we lose, in exchange, in terms of inference?

### Exercise 9.9 ⭐ — The temporal difference error (section 9.3.2)
$V(s)=5$; we observe the reward $r=2$ and the next state $s'$ with $V(s')=6$. With $\gamma=0.9$ and $\alpha=0.1$, compute the temporal difference error $\delta$ and the new value of $V(s)$. Was the state better or worse than expected?

### Exercise 9.10 ⭐⭐ — Q-learning or SARSA? (sections 9.3.3 and 9.3.4)
We are in state $s$, we play action $a$, and we observe $r=-1$ and state $s'$. We have $Q(s,a)=4$, and in $s'$: $Q(s',\text{left})=3$, $Q(s',\text{right})=7$. The agent explores and then plays $a'=\text{left}$. With $\gamma=0.9$ and $\alpha=0.5$, compute the update of $Q(s,a)$ (a) by Q-learning; (b) by SARSA. Why do they differ?

### Exercise 9.11 ⭐⭐ — Which learning rates guarantee convergence? (section 9.3.6)
For each of the steps $\alpha_n=1/n$, $1/\sqrt n$, $1/n^{0.7}$, and $0.1$, say whether the Robbins-Monro conditions ($\sum\alpha_n=\infty$, $\sum\alpha_n^2<\infty$) are satisfied. Illustrate with the partial sums up to $n=100{,}000$.

### Exercise 9.12 ⭐⭐⭐ — The curse of dimensionality (sections 9.3.8 and 9.4.1)
(a) Ten items each have a stock from 0 to 20. How many states? (b) If the agent visits one new state per day, how many years would it take to see them all once? (c) How many parameters does the following linear model have?
$$Q_\theta(s,a)=\theta_0+\sum_{j=1}^{10}\theta_j\,\text{stock}_j+\sum_{j=1}^{10}\theta_{10+j}\,\text{order}_j$$
What do we gain, and what do we risk?

## Solutions

### Solution 9.1

(a) $G_0=2+0.9\times0+0.9^2\times5+0.9^3\times1=2+0+4.05+0.729=6.779$. (b) $G=3/(1-0.95)=60$ dollars, with an effective horizon of $1/(1-0.95)=20$ days.

```python
print("(a)", 2 + 0.9 * 0 + 0.9 ** 2 * 5 + 0.9 ** 3 * 1, "| (b)", 3 / (1 - 0.95), "| horizon", 1 / (1 - 0.95))
```
<!--output-->
```text
(a) 6.779000000000001 | (b) 59.99999999999995 | horizon 19.999999999999982
```

### Solution 9.2

We solve the linear system $(I-\gamma P_\pi)V=r_\pi$ (the Bellman expectation equation), where $P_\pi$ is the transition matrix under the policy.

```python
nxt3 = np.array([[0, 1], [1, 2], [2, 2]])                     # next state [state, action] (0 wait, 1 offer)
rew3 = np.array([[0.0, -1.0], [1.0, 0.0], [4.0, 3.0]])        # reward [state, action]
for name, pol in [("always wait", [0, 0, 0]), ("offer except loyal", [1, 1, 0])]:
    P = np.zeros((3, 3)); r = np.zeros(3)
    for s in range(3): P[s, nxt3[s, pol[s]]] = 1; r[s] = rew3[s, pol[s]]
    print(f"{name:20s} V =", np.linalg.solve(np.eye(3) - 0.9 * P, r).round(3))
```
<!--output-->
```text
always wait          V = [ 0. 10. 40.]
offer except loyal   V = [31.4 36.  40. ]
```

(a) "Always wait": $V=(0,\,10,\,40)$ (a regular customer who waits is worth $1/(1-0.9)=10$, a loyal one 40, an occasional one 0). (b) "Offer except loyal": $V=(31.4,\,36,\,40)$. The second is better in the first **two** states (a gain of \$31.40 for the occasional customer, \$26 for the regular one) and equal for the loyal one.

### Solution 9.3

$V_1$: in A, $x$ gives $2+0.5\times0=2$, $y$ gives $0$: max **2**; in B, $x$ gives $1$, $y$ gives $3$: max **3**. $V_1=(2,3)$.

$V_2$: in A, $x$: $2+0.5\times2=3$; $y$: $0+0.5\times3=1.5$: max **3**. In B, $x$: $1+0.5\times2=2$; $y$: $3+0.5\times3=4.5$: max **4.5**. $V_2=(3,\,4.5)$.

$V_3$: in A, $x$: $2+0.5\times3=3.5$; $y$: $0+0.5\times4.5=2.25$: max **3.5**. In B, $x$: $1+0.5\times3=2.5$; $y$: $3+0.5\times4.5=5.25$: max **5.25**. $V_3=(3.5,\,5.25)$.

Optimality: we guess $x$ in A and $y$ in B, so $V^*(A)=2+0.5V^*(A)\Rightarrow V^*(A)=4$ and $V^*(B)=3+0.5V^*(B)\Rightarrow V^*(B)=6$. Check: in A, $y$ would be worth $0+0.5\times6=3<4$; in B, $x$ would be worth $1+0.5\times4=3<6$. The policy "$x$ in A, $y$ in B" is therefore indeed optimal, and $V^*=(4,6)$.

```python
V = np.zeros(2)
for k in range(1, 4):
    V = np.array([max(2 + 0.5 * V[0], 0 + 0.5 * V[1]), max(1 + 0.5 * V[0], 3 + 0.5 * V[1])]); print(f"V_{k} =", V)
```
<!--output-->
```text
V_1 = [2. 3.]
V_2 = [3.  4.5]
V_3 = [3.5  5.25]
```

### Solution 9.4

We need $40\times0.9^k<0.01$, that is, $k>\ln(0.01/40)/\ln(0.9)\approx78.7$: **79 iterations**. The Bellman contraction gives exactly this bound, $\|V_k-V^*\|\le\gamma^k\|V_0-V^*\|$, reached here because the error is dominated by the loyal state.

```python
print("smallest k:", int(np.ceil(np.log(0.01 / 40) / np.log(0.9))))
print("error at k = 78:", round(40 * 0.9 ** 78, 5), "| at k = 79:", round(40 * 0.9 ** 79, 5))
```
<!--output-->
```text
smallest k: 79
error at k = 78: 0.01079 | at k = 79: 0.00971
```

### Solution 9.5

The gaps to the best banner are $\Delta_A=0.030$, $\Delta_B=0.018$, $\Delta_C=0.012$, $\Delta_D=0$. The regret is
$$300\times0.030+200\times0.018+100\times0.012+400\times0=9+3.6+1.2=\mathbf{13.8}$$
lost conversions.

### Solution 9.6

```python
t = 500; n = np.array([100, 150, 250]); conv = np.array([5, 9, 22])
for c in (2.0, 0.1):
    index = conv / n + np.sqrt(c * np.log(t) / n)
    print(f"c = {c:3.1f}: indices {index.round(3)} -> banner chosen: {'ABC'[int(np.argmax(index))]}")
```
<!--output-->
```text
c = 2.0: indices [0.403 0.348 0.311] -> banner chosen: A
c = 0.1: indices [0.129 0.124 0.138] -> banner chosen: C
```

With the classic bonus, the indices are about 0.403, 0.348, and 0.311: we show **A**, the least displayed, despite an observed rate of only 5% (its bonus is the largest). With $c=0.1$, they are about 0.129, 0.124, and 0.138: we show **C**, the best observed (8.8%). The size of the bonus determines the behavior: with a large $c$, we explore the least known banner; with a small $c$, we exploit the best one.

### Solution 9.7

Posterior distributions: A follows $\mathrm{Beta}(13,\,189)$ (mean $13/202\approx0.064$), B follows $\mathrm{Beta}(10,\,92)$ (mean $10/102\approx0.098$).

```python
rng = np.random.default_rng(3)
a = rng.beta(13, 189, 200000); b = rng.beta(10, 92, 200000)
print("posterior means:", round(13 / 202, 4), round(10 / 102, 4), "| P(B > A) =", round(float((b > a).mean()), 3))
```
<!--output-->
```text
posterior means: 0.0644 0.098 | P(B > A) = 0.842
```

We find $P(\text{B better})\approx0.84$: Thompson will show B about **84% of the time** and A 16%. B is probably better, but the uncertainty (only 100 displays) justifies keeping an eye on A.

### Solution 9.8

(a) With $p_1=0.058$, $p_2=0.070$, $\bar p=0.064$: $n=2(1.96+0.84)^2\bar p(1-\bar p)/(p_2-p_1)^2\approx6{,}530$ per banner, that is, about **13,060** visitors in total (13,061 without the intermediate rounding). (b) Half of the visitors see C, which loses $0.012$ conversions per visitor: $6{,}530\times0.012\approx\mathbf{78}$ conversions lost. (c) Let us simulate Thompson over the same number of visitors (200 repetitions):

```python
n_arm = 2 * (stats.norm.ppf(0.975) + stats.norm.ppf(0.8)) ** 2 * 0.064 * 0.936 / 0.012 ** 2
print("visitors per banner:", round(n_arm), "| total:", round(2 * n_arm), "| regret of the A/B test:", round(n_arm * 0.012, 1))
cr, _ = play("ts", P=np.array([0.058, 0.070]), T=int(2 * n_arm), R=200, seed=12)
print("mean regret of Thompson over the same number of visitors:", round(float(cr[:, -1].mean()), 1))
```
<!--output-->
```text
visitors per banner: 6530 | total: 13061 | regret of the A/B test: 78.4
mean regret of Thompson over the same number of visitors: 22.3
```

Thompson loses far fewer conversions: about 22 on average, against 78 for the A/B test. (d) In exchange, it provides **weaker inference**: banner C is shown much less, its rate is estimated less precisely, and the estimation bias of adaptive allocation (section 9.2.9) complicates the formal comparison. If the decision must be **justified** to third parties, the A/B test remains the right tool.

### Solution 9.9

$\delta=r+\gamma V(s')-V(s)=2+0.9\times6-5=2.4$. New value: $V(s)=5+0.1\times2.4=5.24$. $\delta>0$: the state was **better than expected**, so we raise its value (by a tenth of the surprise).

### Solution 9.10

(a) **Q-learning**: target $=r+\gamma\max_{a'}Q(s',a')=-1+0.9\times7=5.3$, so $Q(s,a)\leftarrow4+0.5\times(5.3-4)=4.65$.

(b) **SARSA**: target $=r+\gamma Q(s',a')=-1+0.9\times3=1.7$, so $Q(s,a)\leftarrow4+0.5\times(1.7-4)=2.85$.

They differ because Q-learning assumes that the agent will play **the best move** (right) at the next step, whereas SARSA takes into account the action **actually played** (left, a weaker, exploratory move). This is exactly the source of the difference in caution observed in the corridor.

### Solution 9.11

- $\alpha_n=1/n$: $\sum1/n=\infty$ (harmonic series) and $\sum1/n^2=\pi^2/6<\infty$: **suitable**.
- $\alpha_n=1/\sqrt n$: $\sum\alpha_n=\infty$, but $\sum\alpha_n^2=\sum1/n=\infty$: **not suitable** (the noise does not die out fast enough).
- $\alpha_n=1/n^{0.7}$: $\sum\alpha_n=\infty$ (exponent $<1$) and $\sum\alpha_n^2=\sum n^{-1.4}<\infty$ (exponent $>1$): **suitable**.
- $\alpha_n=0.1$: $\sum\alpha_n=\infty$ but $\sum\alpha_n^2=\infty$: **not suitable**.

```python
steps = {"1/n": lambda k: 1 / k, "1/sqrt(n)": lambda k: k ** -0.5, "1/n^0.7": lambda k: k ** -0.7, "constant 0.1": lambda k: 0.1}
for name, f in steps.items():
    print(f"{name:13s} sum of the steps: {sum(f(k) for k in range(1, 100001)):9.2f} | sum of the squares: {sum(f(k) ** 2 for k in range(1, 100001)):9.4f}")
```
<!--output-->
```text
1/n           sum of the steps:     12.09 | sum of the squares:    1.6449
1/sqrt(n)     sum of the steps:    631.00 | sum of the squares:   12.0901
1/n^0.7       sum of the steps:    102.63 | sum of the squares:    3.0805
constant 0.1  sum of the steps:  10000.00 | sum of the squares: 1000.0000
```

The sum of the squares settles down (1.64 and 3.08) for the steps that are suitable, and keeps growing (12.09 and 1,000) for the others.

### Solution 9.12

(a) $21^{10}=16{,}679{,}880{,}978{,}201$ states, nearly 17 trillion. (b) At one state per day, it would take about $1.67\times10^{13}/365\approx4.6\times10^{10}$ years (46 billion years) to see them all **just once**. (c) The linear model has $1+10+10=21$ parameters. We **gain** the ability to generalize: the experience acquired in a few states informs us about the others. We **risk** a model that is too simple (the true value is not linear: think of the threshold effect in the stock) and the **instability** of the deadly triad (section 9.4.4), since function approximation is combined with bootstrapping and off-policy learning.

```python
print("states:", 21 ** 10, "| years to see everything once:", f"{21 ** 10 / 365:.2e}", "| parameters:", 1 + 10 + 10)
```
<!--output-->
```text
states: 16679880978201 | years to see everything once: 4.57e+10 | parameters: 21
```


---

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
