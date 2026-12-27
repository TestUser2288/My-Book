## 4.4 ➕ Going further: feature selection methods

> 🧭 **Optional section.** It goes deeper into the feature selection seen in 4.2: the three main families of methods, and above all the trap that makes most selections too optimistic. You can skip it on a first reading.

When a dataset has dozens or thousands of features, we want to keep **a useful subset**: for models that are faster, easier to read, less prone to overfitting. The methods are classified by **the moment** when they step in, relative to the model.

### 4.4.1 Three families of methods

**Filter methods** judge each feature **before** the model, with a statistic that does not depend on it. They are fast and simple, but look at the features **one by one**, so they ignore interactions.

**Wrapper methods** **try out** subsets by training the model and measuring its performance. They take into account the interactions and the chosen model, but they are expensive: each trial is a complete training run.

**Embedded methods** select **during** learning: an $\ell_1$ penalty that sets coefficients to zero, or the importances that a tree computes as it is built. They are the best compromise between cost and quality, with biases of their own.

### 4.4.2 Filters: mutual information and $\chi^2$

The most general filter is **mutual information**. For a feature $X$ and the target $Y$, it measures how much knowing $X$ reduces the uncertainty about $Y$:

$$I(X;Y)=\sum_{x,y}p(x,y)\ln\frac{p(x,y)}{p(x)\,p(y)}.$$

It is zero if and only if $X$ and $Y$ are **independent**, and it captures any dependence, not only linear. Unlike a correlation, it sees a U-shaped relationship or one with a threshold. For two **categorical** variables, the $\chi^2$ test of independence (Volume I, section 3.4.6) plays a similar role: we keep the features whose link with the target is the most significant.

An example worked by hand, with two binary variables and 100 customers, 20 of whom leave. If 50 customers received a promotion and 10 of them leave (as many as in the other half), the promotion brings no information about churn: $I=0$. If instead 18 of the 20 churners come from the "no promotion" group, then knowing that a customer had the promotion greatly changes the probability that they leave: $I>0$.

### 4.4.3 Wrappers: RFE and forward selection

**Recursive feature elimination** (RFE) trains the model with all the features, eliminates the least important one (for example the one with the smallest coefficient in absolute value), and starts again until the desired number remains. **Forward selection** does the opposite: we start from zero features and add, at each step, the one that improves the cross-validated score the most.

For $p$ features, forward selection up to $k$ features requires about $p+(p-1)+\dots$ trials, that is, of the order of $kp$ cross-validations: reasonable for 14 features, prohibitive for 5,000.

### 4.4.4 Embedded methods: $\ell_1$, tree importances, permutation

The **$\ell_1$ penalty** (Lasso, Volume II, section 1.5) sets the coefficients of the least useful features to zero: selection is a side effect of learning. It assumes **standardized** features (4.1.3).

The **impurity importance** of a forest or a tree adds up, for each feature, the reduction in impurity obtained at all the nodes where it is used. It is free, but **biased**: a continuous feature, or one with many levels, offers more possible thresholds, hence more opportunities to reduce the impurity **by chance**, even if it is pure noise.

**Permutation importance** corrects this flaw. We train the model, then measure the drop in performance on a **validation** set when we **shuffle at random** the values of a single feature (which destroys its link with the target while preserving its distribution). The larger the drop, the more the feature matters; a noise feature causes no drop.

#### What do they choose on our customers?

To the 14 numerical features we add **five features of pure noise** (drawn at random, with no link to the target: three continuous and two discrete), and we compare the methods. All the selections are computed on the training set; permutation importance uses a part of the training set put aside as validation.

```python hide
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.feature_selection import mutual_info_classif, RFE, SequentialFeatureSelector
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.metrics import roc_auc_score
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline, Pipeline

rng = np.random.default_rng(5)
Xs = customers[NUM].copy()
for k in range(3):
    Xs[f"noise_continuous_{k + 1}"] = rng.normal(size=len(Xs))
for k in range(2):
    Xs[f"noise_discrete_{k + 1}"] = rng.integers(0, 12, len(Xs))
imp = SimpleImputer(strategy="median")
A = pd.DataFrame(imp.fit_transform(Xs.loc[tr]), columns=Xs.columns, index=tr)
B = pd.DataFrame(imp.transform(Xs.loc[te]), columns=Xs.columns, index=te)
sc = StandardScaler().fit(A)
As, Bs = pd.DataFrame(sc.transform(A), columns=A.columns, index=tr), pd.DataFrame(sc.transform(B), columns=B.columns, index=te)
noises = [c for c in Xs.columns if c.startswith("noise")]
K = 8

# 1. filter: mutual information
mi = pd.Series(mutual_info_classif(A, ytr, random_state=0), index=A.columns).sort_values(ascending=False)
sel_mi = list(mi.index[:K])
# 2. wrapper: RFE with logistic regression
rfe = RFE(LogisticRegression(max_iter=3000), n_features_to_select=K).fit(As, ytr)
sel_rfe = list(As.columns[rfe.support_])
# 2 bis. forward selection (3-fold cross-validation)
sfs = SequentialFeatureSelector(LogisticRegression(max_iter=3000), n_features_to_select=K, direction="forward", cv=3, scoring="roc_auc").fit(As, ytr)
sel_sfs = list(As.columns[sfs.get_support()])
# 3. embedded: L1 penalty
l1 = LogisticRegression(penalty="l1", solver="liblinear", C=0.05, max_iter=5000).fit(As, ytr)
coef_l1 = pd.Series(l1.coef_[0], index=As.columns)
sel_l1 = list(coef_l1[coef_l1 != 0].index)
# 3 bis. impurity importance of a forest, then permutation importance (on a validation set put aside)
a_in, a_val, y_in, y_val = train_test_split(A, ytr, test_size=0.3, random_state=0, stratify=ytr)
rf = RandomForestClassifier(n_estimators=150, min_samples_leaf=5, random_state=0, n_jobs=1).fit(a_in, y_in)
imp_imp = pd.Series(rf.feature_importances_, index=A.columns)
perm = permutation_importance(rf, a_val, y_val, scoring="roc_auc", n_repeats=5, random_state=0, n_jobs=1)
imp_perm = pd.Series(perm.importances_mean, index=A.columns)
sel_perm = list(imp_perm.sort_values(ascending=False).index[:K])

print("noise features kept among the", K, "chosen:")
for name, sel in [("mutual information", sel_mi), ("RFE (logistic)", sel_rfe), ("forward selection", sel_sfs),
                  ("L1 penalty (all nonzero)", sel_l1), ("permutation importance", sel_perm)]:
    print(f"  {name:26s} {len(sel):2d} features, including noise: {[v for v in sel if v in noises]}")
print("impurity importance, noise features:", imp_imp[noises].round(4).to_dict())
print("impurity importance, median of the 14 real features:", round(float(imp_imp[NUM].median()), 4))
print("permutation importance, noise features:", imp_perm[noises].round(4).to_dict())
print("permutation importance, recency_days:", round(float(imp_perm["recency_days"]), 4))
```
<!--output-->
```text
noise features kept among the 8 chosen:
  mutual information          8 features, including noise: []
  RFE (logistic)              8 features, including noise: []
  forward selection           8 features, including noise: []
  L1 penalty (all nonzero)   14 features, including noise: ['noise_continuous_1', 'noise_continuous_2', 'noise_discrete_1']
  permutation importance      8 features, including noise: ['noise_continuous_3']
impurity importance, noise features: {'noise_continuous_1': 0.038, 'noise_continuous_2': 0.0382, 'noise_continuous_3': 0.0359, 'noise_discrete_1': 0.021, 'noise_discrete_2': 0.0241}
impurity importance, median of the 14 real features: 0.0435
permutation importance, noise features: {'noise_continuous_1': 0.0003, 'noise_continuous_2': -0.0008, 'noise_continuous_3': 0.001, 'noise_discrete_1': -0.0002, 'noise_discrete_2': -0.0}
permutation importance, recency_days: 0.0459
```

```python hide
def auc_subset(cols):
    m = LogisticRegression(max_iter=3000).fit(As[cols], ytr)
    return roc_auc_score(yte, m.predict_proba(Bs[cols])[:, 1])


rows = [("all the features (14 real + 5 noise)", list(As.columns)), ("mutual information", sel_mi), ("RFE", sel_rfe),
        ("forward selection", sel_sfs), ("L1 penalty", sel_l1), ("permutation (forest)", sel_perm)]
tab_sel = pd.DataFrame({"method": [r[0] for r in rows], "features kept": [len(r[1]) for r in rows],
                        "of which noise": [sum(v in noises for v in r[1]) for r in rows],
                        "test AUC (logistic)": [auc_subset(r[1]) for r in rows]}).round(3)
print(tab_sel.to_string(index=False))
```
<!--output-->
```text
                              method  features kept  of which noise  test AUC (logistic)
all the features (14 real + 5 noise)             19               5                0.857
                  mutual information              8               0                0.855
                                 RFE              8               0                0.857
                   forward selection              8               0                0.858
                          L1 penalty             14               3                0.858
                permutation (forest)              8               1                0.858
```

```python hide-code
def show(title, series):
    print(title)
    print(series.round(4).to_frame().T.to_string(index=False))

print(tab_sel.to_string(index=False))
print()
show("impurity importance (forest), noise features:", imp_imp[noises])
print("impurity importance, median of the 14 real features:", round(float(imp_imp[NUM].median()), 4))
show("permutation importance, noise features:", imp_perm[noises])
```
<!--output-->
```text
                              method  features kept  of which noise  test AUC (logistic)
all the features (14 real + 5 noise)             19               5                0.857
                  mutual information              8               0                0.855
                                 RFE              8               0                0.857
                   forward selection              8               0                0.858
                          L1 penalty             14               3                0.858
                permutation (forest)              8               1                0.858

impurity importance (forest), noise features:
 noise_continuous_1  noise_continuous_2  noise_continuous_3  noise_discrete_1  noise_discrete_2
              0.038              0.0382              0.0359             0.021            0.0241
impurity importance, median of the 14 real features: 0.0435
permutation importance, noise features:
 noise_continuous_1  noise_continuous_2  noise_continuous_3  noise_discrete_1  noise_discrete_2
             0.0003             -0.0008               0.001           -0.0002              -0.0
```

Three methods (mutual information, RFE, forward selection) each keep 8 features out of 19 and **none of the five noise features**. The $\ell_1$ penalty (with $C=0.05$) keeps 14 of them, including **three noise features**: at this level of penalty, it leaves small nonzero coefficients; its result depends on the parameter $C$, to be tuned by cross-validation (chapter 1, section 1.5). The selection by permutation from a forest lets one noise feature (`noise_continuous_3`) into its top eight.

As for performance, **no selection improves the AUC**: from 0.855 to 0.858 for all the subsets, against 0.857 with the 19 features. Here selection therefore does not serve performance but **simplicity**: a model with eight features is as good as a model with nineteen, and easier to explain and maintain.

The contrast is sharper on the **importances**. In the forest, the three **continuous** noise features get an impurity importance of 0.036 to 0.038, almost that of the median real feature (0.0435); permutation importance brings them back to 0.000 ± 0.001, while it gives 0.046 to recency.

> ⚠️ **Impurity importance can reward noise.** The three **continuous** noise features get an impurity importance of 0.036 to 0.038, because they offer many thresholds to try (and the two discrete noise features, with twelve levels, 0.021 to 0.024); permutation importance, measured on a validation set, brings them back close to zero. To decide which features to keep, prefer permutation (section 5.3).

### 4.4.5 The trap: selecting before validating

Here is the most widespread mistake in all of feature selection. You have many features and few customers; you start by **choosing the features most strongly linked to the target on the whole dataset**, then you **evaluate** the model on these features by cross-validation. The result looks excellent. It is false.

To see it, take the extreme case: 150 customers, 500 **entirely random** features, and a target **decided by a coin toss**, hence with no link to the features. No model can do better than chance (AUC of 0.5). We repeat the experiment in two ways, on 40 different datasets.

- **Selection before the cross-validation (wrong)**: we keep the 20 best-ranked features on the 150 customers, then we cross-validate on these 20 columns.
- **Selection inside the cross-validation (right)**: the selection is part of the `Pipeline`, so it is redone at each fold on the training folds only.

```python hide
from sklearn.feature_selection import SelectKBest, f_classif

wrong, right = [], []
cv = StratifiedKFold(5, shuffle=True, random_state=0)
for seed in range(40):
    rg = np.random.default_rng(100 + seed)
    Xb = rg.normal(size=(150, 500))
    yb_ = rg.integers(0, 2, 150)
    Xsel = SelectKBest(f_classif, k=20).fit_transform(Xb, yb_)                     # selection on ALL the rows
    wrong.append(cross_val_score(LogisticRegression(max_iter=2000), Xsel, yb_, cv=cv, scoring="roc_auc").mean())
    pipe = Pipeline([("sel", SelectKBest(f_classif, k=20)), ("lr", LogisticRegression(max_iter=2000))])
    right.append(cross_val_score(pipe, Xb, yb_, cv=cv, scoring="roc_auc").mean())
wrong, right = np.array(wrong), np.array(right)
print(f"selection BEFORE the cross-validation: mean AUC {wrong.mean():.3f} (min {wrong.min():.3f}, max {wrong.max():.3f})")
print(f"selection INSIDE the cross-validation: mean AUC {right.mean():.3f} (min {right.min():.3f}, max {right.max():.3f})")

fig, ax = plt.subplots(figsize=(6.0, 3.6))
ax.hist(wrong, bins=14, color=RED, alpha=0.85, label="selection before the validation (wrong)")
ax.hist(right, bins=14, color=BLUE, alpha=0.85, label="selection inside the validation (right)")
ax.axvline(0.5, ymax=0.76, color="#0b0b0b", lw=1, ls=":")      # stops below the legend
ax.set_ylim(0, 9)
ax.set_xlabel("cross-validated AUC")
ax.set_ylabel("number of simulated datasets (out of 40)")
ax.set_title("Random target: no model should exceed 0.5", fontsize=10)
ax.legend(frameon=False, fontsize=8, loc="upper left")
plt.tight_layout()
plt.savefig("figures/ch04-selection-bias.png", dpi=200, bbox_inches="tight")
plt.close()
```
<!--output-->
```text
selection BEFORE the cross-validation: mean AUC 0.831 (min 0.762, max 0.909)
selection INSIDE the cross-validation: mean AUC 0.510 (min 0.351, max 0.663)
```

```python hide-code
print(f"selection BEFORE the cross-validation: mean AUC {wrong.mean():.3f} (min {wrong.min():.3f}, max {wrong.max():.3f})")
print(f"selection INSIDE the cross-validation: mean AUC {right.mean():.3f} (min {right.min():.3f}, max {right.max():.3f})")
```
<!--output-->
```text
selection BEFORE the cross-validation: mean AUC 0.831 (min 0.762, max 0.909)
selection INSIDE the cross-validation: mean AUC 0.510 (min 0.351, max 0.663)
```

![Distribution of the cross-validated AUC over 40 simulated datasets where the target is pure chance: selecting features before the validation gives a deceptively high AUC, selecting them inside the validation stays around 0.5.](figures/ch04-selection-bias.png)

The contrast is total. When we select first, **all** the simulated datasets give an AUC well above 0.5 (from 0.76 to 0.91, mean 0.83) for data with no information at all; when we select inside the validation, we honestly find chance level again (mean 0.51, from 0.35 to 0.66 depending on the dataset, which is also a reminder that a single AUC on 150 customers is very noisy). Why? Among 500 random features, there are always 20 that, **by luck**, resemble the target on these 150 customers; the selection chose them *by looking at the labels of all the customers, including those of the validation folds*. The validation fold is no longer untouched: the information about its labels was used to choose the columns.

> ⚠️ **Absolute rule.** Any operation that **looks at the target** (feature selection, choice of thresholds, target encoding, tuning) must be **inside** the validated pipeline, redone fold by fold. And once the final model is chosen, the test set must be used only **once**, at the end.

> ✅ **Key takeaways (selection).** Filter: fast, blind to interactions. Wrapper: faithful to the model, but expensive. Embedded: a good compromise. Prefer **permutation importance** to impurity importance. And put the selection **inside the pipeline**: otherwise the cross-validation is distorted.

> 📒 **Practice.** Workbook, chapter 4: application 4.7 (comparing filter, wrapper and embedded methods, and reproducing the selection trap); exercise 4.12.
