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
