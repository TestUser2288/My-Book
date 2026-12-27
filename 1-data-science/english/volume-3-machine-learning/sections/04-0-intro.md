# Chapter 4: Feature Engineering and Imbalanced Data

> "Algorithms do not see your data: they see the numbers you give them."

The previous chapters dealt with the **model**: how to evaluate it (chapter 1), which families to choose from (chapter 2). This chapter looks at what happens **before** the model: the way we **present** the data to the algorithm. The same model, on the same customers, can go from a mediocre result to a very good one depending on how a city is encoded, how a missing value is replaced, or how a rule of common sense is turned into a feature. And it can be spectacularly wrong, while displaying 99% accuracy, when what it has to detect is rare.

## The path of this chapter

- **4.1 Encoding, scaling, transformations**: turn categories, units and missing values into numbers that models can read, **without data leakage**; put everything together in a `Pipeline`.
- **4.2 Creating and selecting features**: build features that express what we know about the business, discover thresholds from the data, spot redundancy and leakage.
- **4.3 Imbalanced classes**: why accuracy misleads, what class weights and resampling really do, and the decisive role of the **decision threshold** and of **costs**.
- ➕ **4.4 Feature selection methods**: filter, wrapper, embedded methods, and the trap of selection bias.
- ➕ **4.5 SMOTE and its variants**: making synthetic examples, and above all knowing when not to.
- **Chapter summary**.

> 🧭 **The common thread of the chapter: the order of operations.** Almost all the serious mistakes of this chapter have the same shape: an operation that *learns something from the data* (a mean, a most frequent category, a threshold, a synthetic sample) is applied **before** the split between training and validation. The validation set then "knows" things about itself, and the performance on display is too good to be true. Remember the rule; we will meet it six times: **everything that is learned is learned on the training set, and only there** (chapter 1, section 1.1).

## The data of the chapter

Two of the shop's files serve as examples (both **simulated**; see the introduction of the volume).

| File | Content | Target | Used for |
|---|---|---|---|
| `customers_ml.csv` | 12,000 customers observed on December 31, 2025: age, city (20 levels), acquisition channel, activity over the last 12 months, satisfaction, support, promotions… | `churn_90d`: the customer places no order in the following 90 days (14% of customers) | encoding, scales, missing values, creating features, selection |
| `transactions.csv` | 60,000 online orders: amount, hour, device, distance between addresses, age of the account… | `fraud`: the order is fraudulent (0.8% of orders) | imbalanced classes, SMOTE |

```python hide
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline

BLUE, ORANGE, AQUA, VIOLET, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#e34948"
MUTED = "#898781"

customers = pd.read_csv("data/customers_ml.csv")
y = customers["churn_90d"]
tr, te = train_test_split(customers.index, test_size=0.25, random_state=0, stratify=y)
ytr, yte = y[tr], y[te]

NUM = ["age", "tenure_months", "orders_12m", "spend_12m", "recency_days", "returns_12m",
       "support_tickets_12m", "loyalty_program", "promos_received_12m", "promo_share",
       "email_open_rate", "average_satisfaction", "average_delivery_days", "average_order"]


def auc_logit(X, **kw):
    """Test AUC of a logistic regression (median imputation + indicators, standardization) on the fixed split."""
    m = make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler(), LogisticRegression(max_iter=3000, **kw))
    m.fit(X.loc[tr], ytr)
    return round(roc_auc_score(yte, m.predict_proba(X.loc[te])[:, 1]), 3)


def auc_gbm(X):
    """Test AUC of a gradient boosting model (missing values handled natively) on the fixed split."""
    m = HistGradientBoostingClassifier(random_state=0, max_iter=100).fit(X.loc[tr], ytr)
    return round(roc_auc_score(yte, m.predict_proba(X.loc[te])[:, 1]), 3)


print(len(customers), "customers;", len(tr), "for training,", len(te), "for the test; share of churners:", round(y.mean(), 3))
print("baseline on the 14 raw numerical features: logistic", auc_logit(customers[NUM]), "| boosting", auc_gbm(customers[NUM]))
```
<!--output-->
```text
12000 customers; 9000 for training, 3000 for the test; share of churners: 0.14
baseline on the 14 raw numerical features: logistic 0.858 | boosting 0.892
```

The training/test split (75% / 25%, stratified on the target, fixed seed) is the same throughout the chapter; it is made **once and for all, before** any learning. On the raw numerical features, a logistic regression reaches an AUC of 0.858 on the test set and gradient boosting 0.892: these are our **starting points**. The sections that follow show what the different ways of preparing the features are worth, or are not worth.

> 📒 **Practice.** Workbook, chapter 4: the workbook chapter opens with a "Setup" section that loads these data and makes this split again.
