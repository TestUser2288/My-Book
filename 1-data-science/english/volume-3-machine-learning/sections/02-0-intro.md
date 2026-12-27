# Chapter 2: Supervised Learning

> "All the models in this chapter do the same thing: they learn a rule from examples whose answer is known. They differ only in the **form** of the rule they know how to write."

Chapter 1 set up the workflow: frame the problem, set data aside to judge, validate, beware of overfitting. It is time to meet the **models** themselves. We will climb through them like a ladder: each rung fixes a flaw of the one before.

```python hide
import sys
import warnings

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import style
from style import AQUA, BLUE, ORANGE, RED, VIOLET

style.setup()


def NUM(key, value):
    """Prints a number quoted in the prose: the book's template reads it back from this output."""
    print("NUM", key, value)


from sklearn.metrics import log_loss, roc_auc_score
from sklearn.model_selection import StratifiedKFold, train_test_split

customers = pd.read_csv("data/customers_ml.csv")
y = customers["churn_90d"]
X = customers.drop(columns=["customer_id", "churn_90d", "spend_6m", "true_segment", "orders_after_target"])
cat = ["city", "acquisition_channel", "device", "preferred_category"]
num = [c for c in X.columns if c not in cat]
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=0, stratify=y)

# Three "views" of the same data: raw, pandas categories (boosting), dummies (trees, forests)
def as_categories(df, ref):
    out = df.copy()
    for c in cat:
        out[c] = pd.Categorical(df[c], categories=sorted(ref[c].dropna().unique()))
    return out

Xtr_c, Xte_c = as_categories(Xtr, Xtr), as_categories(Xte, Xtr)
Xtr_o = pd.get_dummies(Xtr, columns=cat, dtype=float)
Xte_o = pd.get_dummies(Xte, columns=cat, dtype=float).reindex(columns=Xtr_o.columns, fill_value=0.0)

NUM("n_total", len(customers))
NUM("n_train", len(Xtr))
NUM("n_test", len(Xte))
NUM("churn_rate", y.mean())
NUM("churn_rate_train", ytr.mean())
NUM("n_features", X.shape[1])
NUM("n_features_one_hot", Xtr_o.shape[1])
NUM("pct_missing_sat", customers["average_satisfaction"].isna().mean())
```
<!--output-->
```text
NUM n_total 12000
NUM n_train 9000
NUM n_test 3000
NUM churn_rate 0.14041666666666666
NUM churn_rate_train 0.14044444444444446
NUM n_features 19
NUM n_features_one_hot 45
NUM pct_missing_sat 0.12775
```

## The path through this chapter

- **2.1 Linear and logistic models**: the simplest model, seen again through the eyes of machine learning: a **loss function**, an algorithm (gradient descent) and a **penalty**.
- **2.2 Decision trees**: "if… then…" rules learned automatically; they capture the **thresholds** and **interactions** that a linear model ignores, but they are unstable.
- **2.3 Random forests**: we average many different trees; the variance collapses.
- **2.4 Gradient boosting**: we build the trees one after another, each correcting the errors of the previous ones. Today, this is the best-performing family on tabular data. XGBoost and LightGBM are its two star implementations.
- ➕ **2.5 SVM, k-nearest neighbors, naive Bayes**: three classic ideas, worth knowing.
- ➕ **2.6 CatBoost, stacking and blending**: going further, and combining models without cheating.

> 💡 **The guiding idea: one problem, several rules.** Throughout the chapter, we ask **the same question** of the **same data**, with the **same split** and the **same measure of success**. Only the model changes. This lets us compare honestly, and see what each family brings (or does not bring).

## The problem that goes with us

The owner wants to know, among her customers, **which ones will stop ordering** in the coming 90 days, so that she can give them special attention (a message, an offer). This is the **churn** problem: predicting a variable with two outcomes, `churn_90d` ∈ {0, 1}, from what we know about the customer today.

The data (described in the introduction to the volume) are a table `customers_ml.csv` of 12,000 customers, with 19 input features: age, city (20 levels), acquisition channel, tenure, number of orders and amount spent over the last 12 months, recency (days since the last order), returns, satisfaction, support tickets, loyalty program, promotions received, email opening, delivery time… Some values are **missing** (13% of the satisfaction scores, for example). About 14% of the customers leave: the problem is **imbalanced** without being extremely so (chapter 4 will deal with harder cases).

In line with chapter 1, we set aside a **test set** (3,000 customers, a quarter of the data, drawn at random while preserving the proportion of churners) that we will use only at the end, to judge. The **training set** has 9,000 customers; when a setting must be chosen, we do it by cross-validation **inside** this set (Volume III, section 1.2).

> ⚠️ **A column not to touch.** The file also contains `orders_after_target`, the number of orders in the **following** three months. The answer shows through it: a model that uses it looks perfect, and will be useless on the day we really predict the future. This is **data leakage** (Volume III, section 1.1). We exclude it, along with the other targets, from all the input features.

## What "learning" means

A supervised model is, at heart, **a function** $f$ that maps a customer $x$ (the vector of their characteristics) to a prediction $f(x)$. To choose $f$, we have $n$ examples $(x_i,y_i)$ and three ingredients:

1. a **family of functions** $\mathcal F$ (lines, trees, sums of trees…): this is what the model *knows how to write*;
2. a **loss** $\ell\bigl(y,f(x)\bigr)$, which measures the cost of an error;
3. an **algorithm** that searches $\mathcal F$ for the function with the smallest average loss on the examples (the minimization of the **empirical risk**): $\hat f=\arg\min_{f\in\mathcal F}\frac1n\sum_i\ell\bigl(y_i,f(x_i)\bigr)$, often with an added penalty that limits complexity.

The following sections vary these three ingredients. Let us keep in mind from the start the lesson of chapter 1: the richer the family $\mathcal F$, the better it fits the training data, and the more it risks learning the noise. **The right model is not the richest one: it is the one whose richness suits the amount of data and the structure of the phenomenon.**

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 to 2.10 and exercises 2.1 to 2.12 go with the sections of this chapter; each section points to its own.
