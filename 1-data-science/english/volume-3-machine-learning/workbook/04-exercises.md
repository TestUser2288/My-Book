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

```python noexec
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
