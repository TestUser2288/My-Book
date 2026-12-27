# The data and the environment of the volume

## The shop's datasets

In Volume II, we followed the shop for ten years, with two thousand customers. To learn to **predict**, we need more data: in this volume, we observe the shop on **December 31, 2025** through twelve thousand customers, sixty thousand online orders and a customer × product purchase matrix. All these datasets are **simulated** (fixed seeds, script `build/shop_data3.py`): you will get exactly the same figures as in the book. A fifth dataset is **real**.

| File | Contents | Rows | Used mainly in |
|---|---|---|---|
| `customers_ml.csv` | one customer per row: purchasing behavior, satisfaction, support, three targets to predict | 12,000 | chapters 1 to 5, and 8 |
| `transactions.csv` | one online order per row, a very small share of which are fraudulent | 60,000 | chapters 4 and 6 |
| `interactions.csv` | the "customer × product" purchases (long format) | 27,687 | chapter 7 |
| `products_ml.csv` | category, price and newness of the 150 products | 150 | chapter 7 |
| `credit_default.csv` | **real dataset**: customers of a bank and payment default | 30,000 | chapter 5 and the workbook project |

Let us load the first one, with the three usual moves (shape, types, missing values):

```python
import pandas as pd
customers = pd.read_csv("data/customers_ml.csv")
print(customers.shape)
```
<!--output-->
```text
(12000, 24)
```

```python hide
import numpy as np
transactions = pd.read_csv("data/transactions.csv")
interactions = pd.read_csv("data/interactions.csv")
products = pd.read_csv("data/products_ml.csv")
credit = pd.read_csv("data/credit_default.csv")
for name, tab in [("customers_ml", customers), ("transactions", transactions), ("interactions", interactions),
                  ("products_ml", products), ("credit_default", credit)]:
    print(f"{name:14s} {tab.shape[0]:6d} rows, {tab.shape[1]:2d} columns, {int(tab.isna().sum().sum()):6d} missing value(s)")
```
<!--output-->
```text
customers_ml    12000 rows, 24 columns,   6426 missing value(s)
transactions    60000 rows, 15 columns,      0 missing value(s)
interactions    27687 rows,  4 columns,  20804 missing value(s)
products_ml       150 rows,  4 columns,      0 missing value(s)
credit_default  30000 rows, 24 columns,      0 missing value(s)
```

The missing values of `customers_ml.csv` and `interactions.csv` are not accidents: they are **intentional**, because real life is full of them, and chapter 4 teaches you how to handle them.

## The customers: `customers_ml.csv`

The file contains an identifier, **19 input features**, **three targets** (what we will want to predict) and one more column, which we will talk about at the end of this section.

| Variable | Type | Meaning |
|---|---|---|
| `age` | quantitative | age of the customer (18 to 78) |
| `city` | categorical, **20 categories** | "City A" to "City T" |
| `acquisition_channel` | categorical | `Shop` (the store), `Website` or `Social` (social media) |
| `device` | categorical, with missing values | `mobile`, `pc` (computer) or `tablet` |
| `tenure_months` | quantitative | how long the customer has been with the shop, in months |
| `orders_12m` | count | orders over the last twelve months |
| `average_order` | quantitative, with missing values | average amount of an order, in \$ (missing if there is no order) |
| `spend_12m` | quantitative ≥ 0 | total spend over twelve months, in \$ |
| `recency_days` | quantitative | days since the last order (365 if there is none) |
| `returns_12m` | count | items returned over twelve months |
| `average_satisfaction` | quantitative (1 to 5), with missing values | average satisfaction rating |
| `support_tickets_12m` | count | requests to customer service |
| `loyalty_program` | binary | 1 if the customer has joined the loyalty program |
| `promos_received_12m` | count | promotions received |
| `promo_share` | proportion | share of the purchases made on promotion |
| `email_open_rate` | proportion | share of the shop's emails that were opened |
| `average_delivery_days` | quantitative, with missing values | average delivery time, in days |
| `preferred_category` | categorical | product category bought most often (A to D) |
| `area_income` | quantitative | income index of the area where the customer lives |

| Target | Type | Meaning |
|---|---|---|
| `churn_90d` | binary | 1 if the customer **placed no order in the following 90 days** ("churn") |
| `spend_6m` | quantitative ≥ 0 | spend, in \$, over the following six months (often zero) |
| `true_segment` | categorical (0 to 3) | latent class used to **generate** the behaviors: it exists only because the data are simulated; we use it only to **check** the unsupervised methods (chapter 3) |

```python hide
print("customers:", len(customers))
miss = customers.isna().sum()
print("missing values per column:")
print(miss[miss > 0].to_string())
print("missing rate (%):", (100 * miss[miss > 0] / len(customers)).round(1).to_dict())
print()
print("churn_90d: share of 1 =", round(customers["churn_90d"].mean(), 3), "(", int(customers["churn_90d"].sum()), "customers )")
print("spend_6m: share of zeros =", round((customers["spend_6m"] == 0).mean(), 3), "; mean =", round(customers["spend_6m"].mean(), 1),
      "; median =", customers["spend_6m"].median(), "; maximum =", customers["spend_6m"].max())
print("true_segment:", customers["true_segment"].value_counts(normalize=True).sort_index().round(3).to_dict())
print("channel:", customers["acquisition_channel"].value_counts().to_dict())
print("number of cities:", customers["city"].nunique())
print("min/max age:", customers["age"].min(), customers["age"].max())
print("columns:", list(customers.columns[:2]), "...", len(customers.columns))
```
<!--output-->
```text
customers: 12000
missing values per column:
device                   1829
average_order            1630
average_satisfaction     1533
average_delivery_days    1434
missing rate (%): {'device': 15.2, 'average_order': 13.6, 'average_satisfaction': 12.8, 'average_delivery_days': 12.0}

churn_90d: share of 1 = 0.14 ( 1685 customers )
spend_6m: share of zeros = 0.352 ; mean = 84.3 ; median = 42.135 ; maximum = 1473.57
true_segment: {0: 0.384, 1: 0.296, 2: 0.196, 3: 0.124}
channel: {'Website': 4614, 'Social': 3850, 'Shop': 3536}
number of cities: 20
min/max age: 18 78
columns: ['customer_id', 'age'] ... 24
```

A few observations will guide our choice of methods:

- **Churn is a minority event**: about 14% of the customers (1,685 out of 12,000). A prediction that always answered "this customer stays" would be right 86 times out of 100 without understanding anything: this is the problem of imbalanced classes (chapters 4 and 5).
- **Six-month spend is skewed and full of zeros** (a little more than a third of the customers buy nothing): its mean (\$84.30) is twice its median (\$42.10).
- **Four variables have missing values**, from 12.0% (`average_delivery_days`) to 15.2% (`device`). The average order value is missing for the 13.6% of customers who placed no order; satisfaction (12.8% missing) is missing more often among dissatisfied customers: an absence that is itself a piece of information, as we will see in chapter 4.
- **The variable `city` has twenty categories**: a textbook case for encoding categorical variables with many categories (chapter 4).

> ⚠️ **One column must not be used as an input feature.** The file contains a twenty-fourth column, which is neither an identifier, nor an input, nor one of the three targets. The **data dictionary** in the workbook ("How to use this workbook") gives the status of every column, including this one. Understanding why we cannot use it to predict is one of the lessons of chapter 1. There is nothing rare about it: it is one of the most frequent, and most expensive, mistakes in real projects.

## The online orders: `transactions.csv`

Each row is an order placed online; the column `fraud` says whether it was fraudulent.

| Variable | Meaning |
|---|---|
| `amount` | amount of the order, in \$ |
| `hour`, `weekday` | hour (0 to 23) and day (0 to 6) of the order |
| `channel` | `Website` or `Social` |
| `known_device` | 1 if the customer has already used this device |
| `billing_shipping_distance_km` | distance between the billing address and the shipping address |
| `orders_24h` | orders from the same account in the last 24 hours |
| `account_age_days` | age of the account, in days |
| `foreign_ip` | 1 if the IP address does not match the customer's country |
| `payment_method` | card, transfer or e-wallet |
| `hours_since_last_order` | hours since the account's previous order |
| `items` | number of items |
| `fraud` | **target**: 1 if the order is fraudulent |
| `fraud_type` | 0 (none), 1 or 2: **two different ways** to commit fraud (useful for understanding anomaly detectors, chapter 6) |

```python hide
fr = transactions["fraud"]
print("orders:", len(transactions), "; frauds:", int(fr.sum()), "; rate:", round(100 * fr.mean(), 2), "%")
print("fraud types:", transactions["fraud_type"].value_counts().sort_index().to_dict())
print("a rule \"never a fraud\" is right in", round(100 * (1 - fr.mean()), 1), "% of the cases")
print("median amount: legitimate", transactions.loc[fr == 0, "amount"].median(), "; frauds", transactions.loc[fr == 1, "amount"].median())
```
<!--output-->
```text
orders: 60000 ; frauds: 486 ; rate: 0.81 %
fraud types: {0: 59514, 1: 287, 2: 199}
a rule "never a fraud" is right in 99.2 % of the cases
median amount: legitimate 44.785 ; frauds 76.09
```

Out of 60,000 orders, 486 are fraudulent (0.81%), split into 287 frauds of type 1 and 199 of type 2. Here, the rule "no order is fraudulent" is right in 99.2% of the cases: **accuracy** (the proportion of correct answers) is a misleading measure, which motivates part of chapter 5.

## The purchases: `interactions.csv` and `products_ml.csv`

`interactions.csv` is in **long format**: one row for each (customer, product) pair with at least one purchase. The columns are `customer_id`, `product_id`, `purchases` and `rating` (a rating from 1 to 5, given for only about one row in four). `products_ml.csv` describes the 150 products: `category` (A to D), `price` in \$ and `is_new` (1 for recent products).

```python hide
n_cust, n_prod = 3000, 150
print("rows:", len(interactions), "; customers with a purchase:", interactions["customer_id"].nunique(), "out of", n_cust, "; products:", interactions["product_id"].nunique())
print("density of the customers x products matrix:", round(len(interactions) / (n_cust * n_prod), 3))
print("distinct products per customer: mean", round(len(interactions) / n_cust, 1), "; median", int(interactions.groupby("customer_id").size().median()))
print("share of rated rows:", round(interactions["rating"].notna().mean(), 3))
print("products per category:", products["category"].value_counts().sort_index().to_dict(), "; new:", int(products["is_new"].sum()))
```
<!--output-->
```text
rows: 27687 ; customers with a purchase: 2981 out of 3000 ; products: 150
density of the customers x products matrix: 0.062
distinct products per customer: mean 9.2 ; median 8
share of rated rows: 0.249
products per category: {'A': 44, 'B': 44, 'C': 31, 'D': 31} ; new: 26
```

With 3,000 customers and 150 products, only **6.2%** of the cells of the matrix are filled (9.2 different products per customer on average): it is a very **sparse** matrix, which is typical of recommender systems (chapter 7).

## A real dataset: `credit_default.csv`

The shop's data are simulated, which lets us know the truth. So that we do not forget what reality looks like, chapter 5 and the workbook project use a **real, public dataset**: "*Default of Credit Card Clients*".

> 📦 **Source and license.** Dataset published by the data repository of the University of California, Irvine (UCI) and available on OpenML, **CC0 license** (public domain). Reference: I-C. Yeh and C-H. Lien, "The comparisons of data mining techniques for the predictive accuracy of probability of default of credit card clients", *Expert Systems with Applications*, 36(2), 2009. It describes 30,000 credit card holders of a bank in Taiwan in 2005. The amounts are in New Taiwan dollars (NT\$). The file was downloaded once (script `build/download_credit.py`) and is supplied in `data/`: nothing is downloaded when the code runs.

| Variable | Meaning |
|---|---|
| `limit_bal` | amount of credit granted, in NT\$ |
| `sex` | 1 = man, 2 = woman |
| `education` | 1 = graduate school, 2 = university, 3 = high school, 4 = other |
| `marriage` | 1 = married, 2 = single, 3 = other |
| `age` | age, in years |
| `pay_1` to `pay_6` | repayment status, from September (`pay_1`) back to April (`pay_6`): −1 = paid on time, 1 to 9 = number of months late |
| `bill_amt1` to `bill_amt6` | amount of the bill, from September back to April |
| `pay_amt1` to `pay_amt6` | amount paid, from September back to April |
| `default` | **target**: 1 if the customer defaults on the payment the following month |

```python hide
print("customers:", len(credit), "; default rate:", round(credit["default"].mean(), 4), "(", int(credit["default"].sum()), "defaults )")
print("age:", credit["age"].min(), "to", credit["age"].max(), "; median", credit["age"].median())
print("median limit:", credit["limit_bal"].median(), "NT$ ; maximum", credit["limit_bal"].max())
print("share of women:", round((credit["sex"] == 2).mean(), 3))
print("default when pay_1 >= 1:", round(credit.loc[credit["pay_1"] >= 1, "default"].mean(), 3), "against", round(credit.loc[credit["pay_1"] < 1, "default"].mean(), 3))
```
<!--output-->
```text
customers: 30000 ; default rate: 0.2212 ( 6636 defaults )
age: 21 to 79 ; median 34.0
median limit: 140000.0 NT$ ; maximum 1000000
share of women: 0.604
default when pay_1 >= 1: 0.503 against 0.138
```

Out of 30,000 customers, 6,636 (22.1%) default. The status of the latest repayment is very informative: 50.3% of the customers who were already late in September default, against 13.8% of the others. This dataset also contains **sensitive attributes** (sex, marital status, age, level of education): this is why we will use it for the optional section on fairness (section 5.4), with all the care that the subject calls for.

## The datasets that ship with scikit-learn

The scikit-learn library also ships with **real, classic** datasets, so they are available offline. The first two are used in a few illustrations; the other two are there for you to practice on:

| Dataset | Contents | Used in |
|---|---|---|
| `load_digits` | 1,797 images, 8 × 8 pixels, of handwritten digits | dimensionality reduction (chapter 3), semi-supervised learning (chapter 8) |
| `load_breast_cancer` | 569 tumors, 30 measurements, benign or malignant | workbook: checking the installation, exercise 4.14 |
| `load_wine` | 178 wines, 13 chemical measurements, 3 grape varieties | to explore on your own (classification) |
| `load_diabetes` | 442 patients, 10 variables, progression of the disease | to explore on your own (regression) |

```python hide
from sklearn import datasets as D
for name in ["load_digits", "load_breast_cancer", "load_wine", "load_diabetes"]:
    d = getattr(D, name)()
    print(f"{name:20s} {d.data.shape[0]:5d} rows, {d.data.shape[1]:3d} variables")
```
<!--output-->
```text
load_digits           1797 rows,  64 variables
load_breast_cancer     569 rows,  30 variables
load_wine              178 rows,  13 variables
load_diabetes          442 rows,  10 variables
```

## The working environment

This volume uses the tools of the earlier volumes, with machine learning libraries on top. Here are the installation commands (not run here: they install packages on *your* machine). The first four packages are **pinned** to the version that produced the outputs of the book.

```bash noexec
python -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install numpy==2.5.3 pandas==3.0.6 scipy==1.18.1 scikit-learn==1.9.1
pip install matplotlib seaborn statsmodels xgboost lightgbm catboost shap lime optuna imbalanced-learn umap-learn
```

| Library | What it does | Chapters |
|---|---|---|
| `scikit-learn` | the central tool: pipelines, cross-validation, models, metrics | all |
| `xgboost`, `lightgbm` | gradient boosting (boosted trees) | 2, 5, project |
| `catboost` | boosting with native handling of categorical variables | 2 (optional) |
| `optuna` | hyperparameter tuning | 1 (optional), project |
| `imbalanced-learn` (`imblearn`) | resampling, SMOTE | 4 |
| `shap`, `lime` | explaining predictions | 5, project |
| `umap-learn` | nonlinear dimensionality reduction | 3 (optional) |
| `statsmodels` | the tool of Volume II, for your own comparisons | none |

One absence is worth pointing out: this volume **uses neither PyTorch nor TensorFlow**. Neural networks appear only in the optional chapters (the autoencoders of chapter 6, the overview in chapter 9): we write them with scikit-learn's `MLPRegressor` or by hand, and the equivalent PyTorch code is shown without being run ("not run").

The outputs in this book were produced with the following versions:

```python hide-code
import platform, importlib
print("Python       :", platform.python_version())
for name, mod in [("numpy", "numpy"), ("pandas", "pandas"), ("scipy", "scipy"), ("scikit-learn", "sklearn"), ("xgboost", "xgboost"),
                  ("lightgbm", "lightgbm"), ("catboost", "catboost"), ("shap", "shap"), ("optuna", "optuna"),
                  ("imbalanced-learn", "imblearn"), ("umap-learn", "umap")]:
    print(f"{name:17s}:", importlib.import_module(mod).__version__)
```
<!--output-->
```text
Python       : 3.13.3
numpy            : 2.5.3
pandas           : 3.0.6
scipy            : 1.18.1
scikit-learn     : 1.9.1
xgboost          : 3.4.1
lightgbm         : 4.7.0
catboost         : 1.2.10
shap             : 0.52.0
optuna           : 5.0.0
imbalanced-learn : 0.14.2
umap-learn       : 0.5.12
```

> ⚠️ **Machine learning results vary slightly more than those of classical statistics.** A boosting model or a random forest relies on random draws (we always fix the seed) and on parallel computations whose order can change from one version to the next. With other versions, it is normal for your figures to differ in the last decimal (an AUC of 0.899 instead of 0.900); if the difference is larger than one point, that is a signal worth looking into. In this volume, no conclusion depends on the last decimal.

> 🧭 **Ready?** In chapter 1, we start with the workflow that makes everything else possible: framing a prediction problem, splitting the data, and understanding why a model is never judged on what it has already seen.
