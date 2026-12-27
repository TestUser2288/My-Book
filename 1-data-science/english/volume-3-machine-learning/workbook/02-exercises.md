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

```python hide
def NUM(key, value):
    print("NUM", key, value)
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

```python hide
NUM("final_loss_gd", hist[-1]); NUM("max_coef_gap", np.abs(th - np.r_[sk.intercept_, sk.coef_[0]]).max())
```
<!--output-->
```text
NUM final_loss_gd 0.3284715741360987
NUM max_coef_gap 0.0023566962615545473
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

```python hide
NUM("loss_rate60", res["rate 60 (too large)"][-1])
```
<!--output-->
```text
NUM loss_rate60 2.1627104112876827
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

```python hide
NUM("n_stable", int((st == 1).sum())); NUM("n_unstable", int(((st > 0) & (st < 1)).sum()))
```
<!--output-->
```text
NUM n_stable 10
NUM n_unstable 24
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

```python hide
depths_auc = [cross_val_score(DecisionTreeClassifier(max_depth=d, min_samples_leaf=5, random_state=0), Xtr_o, ytr, cv=cv5, scoring="roc_auc").mean() for d in depths]
NUM("depth_best_wb", depths[int(np.argmax(depths_auc))]); NUM("auc_best_wb", max(depths_auc))
```
<!--output-->
```text
NUM depth_best_wb 5
NUM auc_best_wb 0.8630064145279306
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

```python hide
NUM("share_oob", float((~in_bag).mean())); NUM("auc_oob_hand", roc_auc_score(yn[~np.isnan(p_oob)], p_oob[~np.isnan(p_oob)]))
NUM("auc_1_tree_hand", roc_auc_score(yte, P_test[0])); NUM("auc_60_trees_hand", roc_auc_score(yte, P_test.mean(0)))
```
<!--output-->
```text
NUM share_oob 0.3685425925925926
NUM auc_oob_hand 0.88525290275287
NUM auc_1_tree_hand 0.8174267954490821
NUM auc_60_trees_hand 0.8961915121127249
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

```python hide
from sklearn.ensemble import HistGradientBoostingClassifier
ref = HistGradientBoostingClassifier(learning_rate=0.1, max_iter=200, max_depth=3, early_stopping=False, random_state=0).fit(Xtr_o, ytr)
NUM("auc_boost_hand", roc_auc_score(yte, F_te)); NUM("auc_boost_sk", roc_auc_score(yte, ref.predict_proba(Xte_o)[:, 1]))
```
<!--output-->
```text
NUM auc_boost_hand 0.8969453626449332
NUM auc_boost_sk 0.9005000188808013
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

```python hide
tab27 = pd.DataFrame(rows); NUM("auc27_min", tab27["test AUC"].min()); NUM("auc27_max", tab27["test AUC"].max())
```
<!--output-->
```text
NUM auc27_min 0.8987
NUM auc27_max 0.9037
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

```python hide
c1, c2 = compare("boosting", "logistic"), compare("boosting", "forest")
NUM("p_bl", c1["p"]); NUM("p_bf", c2["p"]); NUM("d_bl", c1["mean AUC gap"]); NUM("d_bf", c2["mean AUC gap"])
```
<!--output-->
```text
NUM p_bl 0.0
NUM p_bf 0.3392
NUM d_bl 0.0295
NUM d_bf 0.0042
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

```python hide
tab29 = pd.DataFrame(rows); NUM("knn_0", tab29["k-NN AUC"].iloc[0]); NUM("knn_300", tab29["k-NN AUC"].iloc[-1]); NUM("hgb_0", tab29["boosting AUC"].iloc[0]); NUM("hgb_300", tab29["boosting AUC"].iloc[-1])
```
<!--output-->
```text
NUM knn_0 0.8562
NUM knn_300 0.7975
NUM hgb_0 0.9011
NUM hgb_300 0.9024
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

```python hide
(a1, a2), (b1, b2) = auc_tr_te(enc_naive), auc_tr_te(enc_ord)
NUM("n_neighborhoods", len(stat)); NUM("n_per_q", len(q_tr) / len(stat)); NUM("a_naive_tr", a1); NUM("a_naive_te", a2); NUM("a_ord_tr", b1); NUM("a_ord_te", b2)
```
<!--output-->
```text
NUM n_neighborhoods 134
NUM n_per_q 67.16417910447761
NUM a_naive_tr 0.7545
NUM a_naive_te 0.7135
NUM a_ord_tr 0.7019
NUM a_ord_te 0.7135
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

```python hide
NUM("coef_lr2", meta.coef_[0][0]); NUM("coef_boost2", meta.coef_[0][1]); NUM("auc_stack2", roc_auc_score(yte, meta.predict_proba(L(pte))[:, 1])); NUM("auc_boost2", roc_auc_score(yte, pte[:, 1]))
```
<!--output-->
```text
NUM coef_lr2 0.20083597094567018
NUM coef_boost2 0.6808829171630573
NUM auc_stack2 0.9027555838818743
NUM auc_boost2 0.9031608303500132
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

```python hide
NUM("sse9_x1", sse5(r[:1]) + sse5(r[1:])); NUM("sse9_x2", sse5(r[:2]) + sse5(r[2:])); NUM("sse9_x3", sse5(r[:3]) + sse5(r[3:])); NUM("sse9_x4", sse5(r[:4]) + sse5(r[4:]))
NUM("sse_before_25", sse(yr))
```
<!--output-->
```text
NUM sse9_x1 98.75
NUM sse9_x2 76.66666666666666
NUM sse9_x3 10.0
NUM sse9_x4 50.0
NUM sse_before_25 1170.0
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

```python hide
NUM("w_wb", -g.sum() / (h.sum() + lam)); NUM("gain_c1", gain([0, 1, 2])); NUM("gain_c2", gain([0, 1, 5]))
```
<!--output-->
```text
NUM w_wb 0.3170028818443804
NUM gain_c1 0.09979616504574956
NUM gain_c2 0.2385892454446695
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
