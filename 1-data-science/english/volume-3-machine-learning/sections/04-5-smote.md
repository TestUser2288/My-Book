## 4.5 ➕ Going further: SMOTE and its variants

> 🧭 **Optional section.** It presents the best-known resampling method for rare classes and, above all, shows on our data **when it is of no use**. You can skip it on a first reading.

Random oversampling (4.3.3) copies the rare examples. Its flaw is obvious: it makes **exact duplicates**, which the model can learn by heart. The idea of **SMOTE** (*Synthetic Minority Over-sampling TEchnique*, Chawla et al., 2002) is to create examples that are **new but plausible**, by **interpolating** between neighboring rare examples.

### 4.5.1 The idea: interpolating between neighbors

To make a synthetic example, SMOTE proceeds as follows:

1. choose at random an example of the rare class, $x$;
2. find its $k$ nearest neighbors **within the rare class** (by default $k=5$) and choose one of them at random, $x'$;
3. draw a number $\lambda$ at random between 0 and 1, and create the point $x_{\text{new}}=x+\lambda\,(x'-x)$, on the segment that joins $x$ to $x'$.

We repeat until we reach the desired balance. Here is an example worked by hand with a real fraud from our training set and its **nearest neighbor** among the frauds, described by two features (the amount and the age of the account in days):

```python hide
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split, cross_validate, StratifiedKFold, cross_val_score
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from imblearn.pipeline import Pipeline as PipeIB
from imblearn.over_sampling import SMOTE, BorderlineSMOTE, ADASYN, RandomOverSampler
from imblearn.under_sampling import RandomUnderSampler

trans = pd.read_csv("data/transactions.csv")
Xt = pd.get_dummies(trans.drop(columns=["order_id", "fraud", "fraud_type"]), dtype=float)
yt = trans["fraud"]
Xa, Xb, ya, yb = train_test_split(Xt, yt, test_size=0.3, random_state=0, stratify=yt)
from sklearn.neighbors import NearestNeighbors

frauds = Xa[ya == 1][["amount", "account_age_days"]]
scaled = StandardScaler().fit_transform(np.log1p(frauds))                    # the neighbors are searched on the standardized scale
neighbors = NearestNeighbors(n_neighbors=2).fit(scaled).kneighbors(scaled[:1])[1][0]
x1, x2 = frauds.iloc[0].values, frauds.iloc[neighbors[1]].values            # one fraud and its nearest neighbor among the frauds
print("types of the two frauds (1 = new account, 2 = account takeover):", trans.loc[[frauds.index[0], frauds.index[neighbors[1]]], "fraud_type"].tolist())
lam = 0.4
new = x1 + lam * (x2 - x1)
print("fraud 1:", x1.round(1), "| fraud 2:", x2.round(1))
print("synthetic point for lambda = 0.4:", new.round(1))
```
<!--output-->
```text
types of the two frauds (1 = new account, 2 = account takeover): [1, 1]
fraud 1: [72.4  2. ] | fraud 2: [77.4  1. ]
synthetic point for lambda = 0.4: [74.4  1.6]
```

```python hide-code
print("types of the two frauds (1 = new account, 2 = account takeover):", trans.loc[[frauds.index[0], frauds.index[neighbors[1]]], "fraud_type"].tolist())
print("fraud 1:", x1.round(1), "| fraud 2:", x2.round(1))
print("synthetic point for lambda = 0.4:", new.round(1))
```
<!--output-->
```text
types of the two frauds (1 = new account, 2 = account takeover): [1, 1]
fraud 1: [72.4  2. ] | fraud 2: [77.4  1. ]
synthetic point for lambda = 0.4: [74.4  1.6]
```

The first fraud is an order of \$72.40 on an account that is 2 days old; its nearest neighbor among the frauds is an order of \$77.40 on a 1-day-old account (both are frauds of the same type, the "new account"). For $\lambda=0.4$, the synthetic point is $x_1+0.4\,(x_2-x_1)$, that is, an order of about \$74.40 on an account aged 1.6 days: a plausible "cousin" of the two frauds, located 40% of the way from the first to the second.

```python hide
sel = np.r_[np.where(ya.values == 1)[0], np.random.default_rng(0).choice(np.where(ya.values == 0)[0], 1500, replace=False)]
Z = pd.DataFrame({"x": np.log1p(Xa.iloc[sel]["amount"].values), "y": np.log1p(Xa.iloc[sel]["account_age_days"].values)})
zy = ya.iloc[sel].values
Zs, zys = SMOTE(sampling_strategy=0.5, random_state=0).fit_resample(Z, zy)
n_orig = len(Z)
synth = Zs.iloc[n_orig:]
fig, ax = plt.subplots(1, 2, figsize=(10, 3.9), sharex=True, sharey=True)
for a in ax:
    a.scatter(Z["x"][zy == 0], Z["y"][zy == 0], s=6, color=MUTED, alpha=0.4, label="normal orders")
    a.scatter(Z["x"][zy == 1], Z["y"][zy == 1], s=14, color=RED, label="real frauds")
    a.set_xlabel("log(1 + amount)")
ax[0].set_ylabel("log(1 + age of the account)")
ax[0].set_title("Before", fontsize=10)
ax[1].scatter(synth["x"], synth["y"], s=14, color=ORANGE, marker="x", label="synthetic examples (SMOTE)")
ax[1].set_title("After SMOTE: points on the segments between neighboring frauds", fontsize=10)
handles, labels = ax[1].get_legend_handles_labels()
fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False, fontsize=8)
plt.tight_layout(rect=(0, 0.07, 1, 1))
plt.savefig("figures/ch04-smote.png", dpi=200, bbox_inches="tight")
plt.close()
print("real frauds in the figure:", int(zy.sum()), "| synthetic examples created:", len(synth))
```
<!--output-->
```text
real frauds in the figure: 340 | synthetic examples created: 410
```

![Left: frauds (red) and normal orders (gray) in the plane (amount, age of the account) on a logarithmic scale. Right: the synthetic examples created by SMOTE (orange crosses) line up on segments between neighboring frauds and stay in the fraud zone.](figures/ch04-smote.png)

The figure shows the mechanism and its limit. The orange crosses lie **between** neighboring frauds: SMOTE fills the holes in the region of the frauds. The frauds form **two** clear **groups** here (the very recent accounts, at the bottom, and the older accounts mixed with the normal orders, at the top), and since the $k=5$ neighbors of a fraud are almost always in the same group, the synthetic points stay inside each one: the empty space between the two groups is not filled. But the algorithm **assumes that the region of the frauds is compact**: that any point on a segment between two neighbors is a plausible fraud. If a group is small, if $k$ is large or if a segment crosses a zone of normal orders, the synthetic points become false. Finally, notice that the top group is **entirely mixed with the normal orders**: adding synthetic frauds there does not make them any easier to separate.

### 4.5.2 The variants

Several variants correct flaws of the basic algorithm. They are all available in the `imbalanced-learn` library (`imblearn`).

| Variant | Idea | When to consider it |
|---|---|---|
| **Borderline-SMOTE** | creates points only **near the boundary**: from the rare examples most of whose neighbors belong to the normal class | you want to strengthen the zone of uncertainty rather than the core of the class |
| **ADASYN** | creates more points for the **difficult** rare examples (surrounded by normal neighbors), fewer for the easy ones | the classes are strongly mixed |
| **SMOTE-NC** | handles **categorical** features: the category of the synthetic point is the most frequent among the $k$ neighbors | nonnumerical features are mixed with numerical ones |
| **SMOTEN** | variant for features that are **all** categorical | entirely categorical data |

All of them share the same limit: they **invent examples** from existing ones, so they create no new information about the rare class. They only **fill** the region already observed.

### 4.5.3 In a pipeline, and only in the training folds

Like everything that learns from the data, SMOTE must only be applied to the **training** set. The `imbalanced-learn` library provides a `Pipeline` that guarantees it: the resampling step runs **only during `fit`**, never when predicting or evaluating on the validation fold.

```python
from imblearn.pipeline import Pipeline
from imblearn.over_sampling import SMOTE
from sklearn.model_selection import cross_val_score

pipe = Pipeline([("scale", StandardScaler()),
                 ("smote", SMOTE(k_neighbors=5, random_state=0)),
                 ("model", LogisticRegression(max_iter=3000))])
scores = cross_val_score(pipe, Xa, ya, cv=5, scoring="average_precision")
print(f"Cross-validated PR-AUC: {scores.mean():.3f} (± {scores.std():.3f})")
```
<!--output-->
```text
Cross-validated PR-AUC: 0.212 (± 0.021)
```

### 4.5.4 Do we really need to resample? An honest comparison

Let us compare, by 5-fold cross-validation on the 42,000 training orders, the strategies of 4.3 and 4.5 for two models. Each number is the mean over 5 folds, with its standard deviation from one fold to another.

```python hide
cv = StratifiedKFold(5, shuffle=True, random_state=0)


def evaluate(name, model):
    r = cross_validate(model, Xa, ya, cv=cv, scoring={"auc": "roc_auc", "ap": "average_precision"})
    return {"model and treatment": name, "ROC-AUC": f"{r['test_auc'].mean():.3f} (± {r['test_auc'].std():.3f})",
            "PR-AUC": f"{r['test_ap'].mean():.3f} (± {r['test_ap'].std():.3f})", "_ap": r["test_ap"].mean()}


lg = lambda **k: LogisticRegression(max_iter=3000, **k)
gb = lambda **k: HistGradientBoostingClassifier(random_state=0, max_iter=100, **k)
rows = [
    evaluate("logistic, no treatment", PipeIB([("sc", StandardScaler()), ("m", lg())])),
    evaluate("logistic, balanced weights", PipeIB([("sc", StandardScaler()), ("m", lg(class_weight="balanced"))])),
    evaluate("logistic + random oversampling", PipeIB([("sc", StandardScaler()), ("o", RandomOverSampler(random_state=0)), ("m", lg())])),
    evaluate("logistic + SMOTE", PipeIB([("sc", StandardScaler()), ("o", SMOTE(random_state=0)), ("m", lg())])),
    evaluate("logistic + Borderline-SMOTE", PipeIB([("sc", StandardScaler()), ("o", BorderlineSMOTE(random_state=0)), ("m", lg())])),
    evaluate("logistic + ADASYN", PipeIB([("sc", StandardScaler()), ("o", ADASYN(random_state=0)), ("m", lg())])),
    evaluate("boosting, no treatment", PipeIB([("m", gb())])),
    evaluate("boosting, balanced weights", PipeIB([("m", gb(class_weight="balanced"))])),
    evaluate("boosting + SMOTE", PipeIB([("o", SMOTE(random_state=0)), ("m", gb())])),
]
tab_smote = pd.DataFrame(rows).drop(columns="_ap")
print(tab_smote.to_string(index=False))
```
<!--output-->
```text
           model and treatment         ROC-AUC          PR-AUC
        logistic, no treatment 0.907 (± 0.019) 0.280 (± 0.059)
    logistic, balanced weights 0.910 (± 0.018) 0.219 (± 0.041)
logistic + random oversampling 0.911 (± 0.018) 0.218 (± 0.041)
              logistic + SMOTE 0.908 (± 0.020) 0.214 (± 0.039)
   logistic + Borderline-SMOTE 0.907 (± 0.018) 0.195 (± 0.028)
             logistic + ADASYN 0.908 (± 0.020) 0.212 (± 0.038)
        boosting, no treatment 0.950 (± 0.010) 0.575 (± 0.040)
    boosting, balanced weights 0.966 (± 0.013) 0.544 (± 0.072)
              boosting + SMOTE 0.945 (± 0.011) 0.500 (± 0.033)
```

```python hide-code
print(tab_smote.to_string(index=False))
```
<!--output-->
```text
           model and treatment         ROC-AUC          PR-AUC
        logistic, no treatment 0.907 (± 0.019) 0.280 (± 0.059)
    logistic, balanced weights 0.910 (± 0.018) 0.219 (± 0.041)
logistic + random oversampling 0.911 (± 0.018) 0.218 (± 0.041)
              logistic + SMOTE 0.908 (± 0.020) 0.214 (± 0.039)
   logistic + Borderline-SMOTE 0.907 (± 0.018) 0.195 (± 0.028)
             logistic + ADASYN 0.908 (± 0.020) 0.212 (± 0.038)
        boosting, no treatment 0.950 (± 0.010) 0.575 (± 0.040)
    boosting, balanced weights 0.966 (± 0.013) 0.544 (± 0.072)
              boosting + SMOTE 0.945 (± 0.011) 0.500 (± 0.033)
```

Three lessons emerge.

1. **Boosting dominates the logistic regression**, whatever the treatment: PR-AUC of 0.50 to 0.58 against 0.19 to 0.28. The choice of the model weighs far more than that of the treatment.
2. **Resampling does not improve the PR-AUC; it lowers it.** For the logistic regression, from 0.280 (no treatment) to 0.195–0.219 with weights, oversampling, SMOTE or its variants; for boosting, from 0.575 to 0.544 with weights and to 0.500 with SMOTE. The differences between the variants of SMOTE (0.195 to 0.214) are no larger than the standard deviation from one fold to another (0.03 to 0.04): **none of them stands out**.
3. The ROC-AUC does not say the same thing: it stays stable (0.907 to 0.911 for the logistic regression) or rises a little with the weights (0.950 to 0.966 for boosting). Two ranking metrics, two verdicts: a reminder that the **PR-AUC**, focused on the top of the ranking, is the relevant measure when the class is rare.

#### The mistake never to make

What happens if we rebalance **the whole table first**, then run the cross-validation on the result? This is a very common beginner's mistake, because it looks innocent.

```python hide
Xo, yo = RandomOverSampler(random_state=0).fit_resample(Xa, ya)
r_o = cross_validate(gb(), Xo, yo, cv=cv, scoring={"ap": "average_precision"})
Xsm, ysm = SMOTE(random_state=0).fit_resample(Xa, ya)
r_s = cross_validate(gb(), Xsm, ysm, cv=cv, scoring={"ap": "average_precision"})
print(f"boosting, random oversampling BEFORE the cross-validation: PR-AUC {r_o['test_ap'].mean():.3f}")
print(f"boosting, SMOTE BEFORE the cross-validation              : PR-AUC {r_s['test_ap'].mean():.3f}")
```
<!--output-->
```text
boosting, random oversampling BEFORE the cross-validation: PR-AUC 1.000
boosting, SMOTE BEFORE the cross-validation              : PR-AUC 0.999
```

```python hide-code
print(f"boosting, random oversampling BEFORE the cross-validation: PR-AUC {r_o['test_ap'].mean():.3f}")
print(f"boosting, SMOTE BEFORE the cross-validation              : PR-AUC {r_s['test_ap'].mean():.3f}")
```
<!--output-->
```text
boosting, random oversampling BEFORE the cross-validation: PR-AUC 1.000
boosting, SMOTE BEFORE the cross-validation              : PR-AUC 0.999
```

The scores soar to **1.000** (random oversampling) and **0.999** (SMOTE): an almost perfect model on a problem that the same boosting model, evaluated correctly, only solves with a PR-AUC of 0.575. No magic here: with oversampling before the split, the **copies of the same fraud end up on both sides** of the validation; with SMOTE, the synthetic points are interpolations between neighboring frauds, some of which are in the validation fold. The model is evaluated on examples it has, in practice, already seen.

> ⚠️ **Resample inside the pipeline, never before.** The validation set (and the test set) must contain **only real examples, in their real proportion**. It is the only way to know how the model will behave in production, where frauds will be neither duplicated nor synthetic.

### 4.5.5 What should we remember about SMOTE?

For today's models (boosting, forests), our results point the same way as the experience of many practitioners: **SMOTE is rarely better than simply weighting the classes or adjusting the threshold**, and it can degrade the probabilities and the ranking (here, the PR-AUC of boosting goes from 0.575 to 0.500). Its value is clearer for models that learn poorly from very few positives (some neural networks, distance-based models), or when you have **no** way to apply weights. Before using it:

1. **measure** the performance without resampling, with weights, with a threshold chosen from the costs (4.3);
2. if you resample, do it **inside the pipeline**;
3. **recalibrate** the probabilities afterwards (section 5.2), because they are distorted.

> ✅ **Key takeaways (SMOTE).** SMOTE creates rare examples by interpolating between neighbors; its variants (Borderline, ADASYN, SMOTE-NC) change the zone or the type of features. It adds no information, it is sensitive to the shape of the rare class, and on tree-based models it rarely does better than weights or the threshold. **Inside the pipeline, or not at all.**

> 📒 **Practice.** Workbook, chapter 4: application 4.8 (SMOTE and its variants in a pipeline, and the resampling leak); exercises 4.13 and 4.14.
