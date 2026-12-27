# Chapter 1: The Machine Learning Workflow

> "A model that has never been tested on fresh data is not a model: it is a promise."

Volumes I and II taught you to **understand** data: describe, estimate, test, build models that explain. This volume changes the question. We are no longer asking first of all *why* a customer leaves, but **which one** will leave, so that we can act in time: the owner wants a list of a hundred customers to contact this week. This is the territory of **machine learning** (ML): building models whose quality is judged by their ability to **predict cases they have never seen**.

This first chapter is the most important one in the volume, and yet it contains almost no "fashionable algorithm". It teaches the **workflow**, that is, the discipline that separates a useful model from a model that only looks good on paper. The following chapters will supply the models; this one supplies the rules of the game. If you were to read only one chapter of this volume, it should be this one.

## The path through this chapter

- **1.1 Framing the problem and splitting the data**: what are we predicting, from what information, and judged how? Why we set data aside, and the number one trap: **data leakage**.
- **1.2 Cross-validation**: making the most of the data without cheating, and knowing how uncertain the estimate is.
- **1.3 The bias-variance tradeoff and overfitting**: why a model that is too flexible or too rigid fails, with a proper proof.
- **1.4 Baselines and experimental rigor**: beating a simple model, comparing two models with an uncertainty interval, reporting honestly.
- ➕ **1.5 Hyperparameter tuning**: grid search, random search, Bayesian optimization with Optuna, early stopping, and the tuning trap.

> 📒 **Practice.** Each section of this chapter points to applications and exercises in the **workbook** (chapter 1). The book explains; the workbook makes you practice.

## The data of the chapter

Almost the whole chapter relies on a single table: `customers_ml.csv`, **12,000 customers of the shop observed on December 31, 2025**. It is **simulated** (fixed seed), as in the previous volumes: the author knows the truth, which will let us check several times that a method really does what it claims. The question is the owner's: **will this customer place no further order in the next 90 days?** This target is called `churn_90d` (1: the customer has left; 0: they stay).

| Family | Features |
|---|---|
| Profile | `age`, `city` (20 levels), `acquisition_channel` (Shop, Website, Social), `device` (sometimes missing), `tenure_months` |
| Purchasing behavior | `orders_12m`, `average_order` (missing if there is no order), `spend_12m`, `recency_days` (days since the last order), `returns_12m`, `promo_share`, `preferred_category` |
| Relationship | `average_satisfaction` (missing for about 13% of the customers), `support_tickets_12m`, `loyalty_program`, `promos_received_12m`, `email_open_rate`, `average_delivery_days` |
| Context | `area_income` (index of the area where the customer lives) |
| To predict | `churn_90d` |

The table also contains three columns that are **not input features**: `spend_6m` (future spend, used in other chapters), `true_segment` (a hidden class, used to validate the unsupervised methods) and `orders_after_target`, which is a **deliberate trap**. We will defuse it in section 1.1.6: for now, just remember that we will never give it to the model.

```python hide
import sys, time, warnings
import numpy as np
import pandas as pd
warnings.filterwarnings("ignore")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, "build")
import style
from style import BLUE, ORANGE, AQUA, VIOLET, RED, INK2, MUTED
style.setup()
from sklearn.model_selection import (train_test_split, cross_val_score, cross_validate, StratifiedKFold, KFold,
                                     RepeatedStratifiedKFold, GroupKFold, TimeSeriesSplit, ShuffleSplit, learning_curve, validation_curve)
from sklearn.metrics import roc_auc_score, average_precision_score
from sklearn.pipeline import make_pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.dummy import DummyClassifier

df = pd.read_csv("data/customers_ml.csv")
CATEG = ["city", "acquisition_channel", "device", "preferred_category"]
NUM = [c for c in df.columns if c not in CATEG + ["customer_id", "churn_90d", "spend_6m", "true_segment", "orders_after_target"]]
X = df[NUM + CATEG].copy()
for c in CATEG:
    X[c] = X[c].astype("category")
y = df["churn_90d"]

def logit_model(C=1.0):
    prep = ColumnTransformer([("num", make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler()), NUM),
                              ("cat", OneHotEncoder(handle_unknown="ignore"), CATEG)])
    return make_pipeline(prep, LogisticRegression(C=C, max_iter=2000))

def hgb_model(**kw):
    return HistGradientBoostingClassifier(categorical_features="from_dtype", random_state=0, **kw)

X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, stratify=y, random_state=0)
print(X.shape, round(y.mean(), 4), X_tr.shape, X_te.shape, round(y_tr.mean(), 4), round(y_te.mean(), 4))
print("missing values:", X.isna().sum()[X.isna().sum() > 0].to_dict())
```
<!--output-->
```text
(12000, 19) 0.1404 (9000, 19) (3000, 19) 0.1404 0.1403
missing values: {'average_order': 1630, 'average_satisfaction': 1533, 'average_delivery_days': 1434, 'device': 1829}
```

Of the 12,000 customers, **14.0%** have left (about 1,685): the problem is **imbalanced** (we will come back to this in chapter 4), and four features have missing values, for 12% to 15% of the customers depending on the feature (the average order value is missing for 1,630 customers, who placed no order). Throughout the chapter, two deliberately very different models serve as a common thread: a **logistic regression** (the model of Volume II, section 2.2) and a **gradient boosting** model (an ensemble of trees, studied in detail in section 2.4: here we use it as a high-performing black box). They play the part of two "candidates" to be compared rigorously.

> 🧭 **How to read this chapter.** The code that produces the figures and the numbers quoted is **run but hidden**: the book shows only short excerpts when they help you understand. The complete applications, with all their code, are in the **workbook**.
