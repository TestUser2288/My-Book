# Chapter 5: Evaluation, Calibration, and Interpretability

> "A model that predicts well is worth nothing until we can say *how well*, *for which decision*, and *why*."

The last four chapters taught you to **build** models: split the data, validate, compare families of algorithms, prepare the features. The essential part remains: knowing what these models are worth once you have them. Three questions, which come back in every project, give this chapter its structure.

1. **Is it good?** But good *for what*? An accuracy of 90% can hide a useless model; an AUC of 0.90 can hide a badly tuned one. Choosing the right measure, and the right decision threshold, is a business decision before it is a statistical one.
2. **Can we trust its probabilities?** When the model announces "30% risk of churn", does the customer really leave about three times out of ten? This is **calibration**, a condition for any decision based on an expected cost.
3. **Why does it say that?** A model that predicts without anyone being able to explain it is hard to fix, hard to defend, and hard to catch when it cheats. This is **interpretability**.

## The path of this chapter

- **5.1 Metrics**: from the confusion matrix to the ROC curve, the precision-recall curve, costs and lift; regression metrics.
- **5.2 Calibration**: the reliability diagram, why some models lie about their probabilities, Platt scaling, isotonic regression, and the effect of class weights.
- **5.3 Interpretability**: permutation importance, partial effects, LIME, and Shapley values with SHAP.
- ➕ **5.4 Fairness, bias and ethics**: measuring the gaps between groups on a **real** credit dataset, and what you cannot have at the same time.
- ➕ **5.5 Conformal prediction**: turning any model into one that announces *sets* or *intervals* with a coverage guarantee.

> 🧭 **How to read this chapter.** Sections 5.1 to 5.3 form the core. Sections 5.4 and 5.5 are optional. The book proves and explains; the code that produces each quoted number runs behind the scenes (see the introduction of the volume), and the exercises and applications are in the workbook.

## The common thread: one problem, three models

The whole chapter relies on the same problem, that of the volume: **predict, for each of the shop's 12,000 customers, whether they will have stopped ordering within the next 90 days** (the variable `churn_90d`, equal to 1 for 14% of the customers). The data are **simulated** (`customers_ml.csv`), so we know what was programmed into them.

Following the rule of chapter 1 (section 1.1), the customers are split once and for all into three sets, **stratified** on the target (each one keeps 14% of churners):

| Set | Customers | Role |
|---|---|---|
| Training | 7,200 | fit the models |
| Calibration (or validation) | 2,400 | set the thresholds, calibrate the probabilities, calibrate the conformal prediction |
| Test | 2,400 | **evaluate once**, at the end, and never use it to decide |

Three models are fitted on the training set, with their default settings (fine-tuning is the subject of section 1.5): a **logistic regression** on standardized features, a **random forest** (150 trees) and a **gradient boosting** model. Here are their scores on the test set, measured with the tools of the next section:

| Model | AUC | Average precision (AP) | Log loss | Brier |
|---|---:|---:|---:|---:|
| Logistic regression | 0.859 | 0.560 | 0.289 | 0.0872 |
| Random forest | 0.888 | 0.624 | 0.269 | 0.0808 |
| Gradient boosting | 0.897 | 0.650 | 0.255 | 0.0758 |

In this table, boosting wins in every column. In practice, we would like to know **by how much** it wins, whether the difference is due to chance, what it changes for the decision, and whether its probabilities are credible: that is precisely what this chapter teaches.

Two more settings will come into play: the **real dataset** `credit_default.csv` (30,000 customers of a bank, 22% of defaults; source: Yeh and Lien, 2009, CC0 license) for fairness in 5.4, and the same shop customers for conformal prediction in 5.5.

> 📒 **Practice.** Workbook, chapter 5: applications and exercises go with the whole chapter; each section below points to its own.

```python hide
import numpy as np
import pandas as pd
import warnings
warnings.filterwarnings("ignore")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn import metrics as M

c = pd.read_csv("data/customers_ml.csv")
excluded = ["churn_90d", "spend_6m", "true_segment", "orders_after_target", "customer_id"]      # targets, latent class, LEAK, identifier
X = pd.get_dummies(c.drop(columns=excluded), columns=["city", "acquisition_channel", "device", "preferred_category"], dtype=float)
X["average_order_missing"] = c["average_order"].isna().astype(float)
X["satisfaction_missing"] = c["average_satisfaction"].isna().astype(float)
y = c["churn_90d"]

# 60% training / 20% calibration (and validation) / 20% test, stratified on the target
Xa, Xte, ya, yte = train_test_split(X, y, test_size=0.2, random_state=0, stratify=y)
Xtr, Xca, ytr, yca = train_test_split(Xa, ya, test_size=0.25, random_state=0, stratify=ya)
med = Xtr.median()                                   # medians computed on the training set ALONE
Xtr, Xca, Xte = Xtr.fillna(med), Xca.fillna(med), Xte.fillna(med)
sc = StandardScaler().fit(Xtr)
lr = LogisticRegression(max_iter=3000).fit(sc.transform(Xtr), ytr)
rf = RandomForestClassifier(150, min_samples_leaf=5, random_state=0, n_jobs=1).fit(Xtr, ytr)
gb = HistGradientBoostingClassifier(random_state=0).fit(Xtr, ytr)
P = {"logistic": lr.predict_proba(sc.transform(Xte))[:, 1], "forest": rf.predict_proba(Xte)[:, 1], "boosting": gb.predict_proba(Xte)[:, 1]}
print("sizes:", len(Xtr), len(Xca), len(Xte), "| prevalence:", round(ytr.mean(), 3), round(yca.mean(), 3), round(yte.mean(), 3))
for k, p in P.items():
    print(f"{k:11s} AUC {M.roc_auc_score(yte, p):.4f}  AP {M.average_precision_score(yte, p):.4f}  log loss {M.log_loss(yte, p):.4f}  Brier {M.brier_score_loss(yte, p):.4f}")
```
<!--output-->
```text
sizes: 7200 2400 2400 | prevalence: 0.14 0.14 0.14
logistic    AUC 0.8593  AP 0.5600  log loss 0.2886  Brier 0.0872
forest      AUC 0.8881  AP 0.6235  log loss 0.2687  Brier 0.0808
boosting    AUC 0.8971  AP 0.6496  log loss 0.2548  Brier 0.0758
```
